"""Monta a abertura em cinco planos, a partir do trecho aprovado e dos novos quadros."""

import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np


LOCAL_DEPS = Path(__file__).resolve().parent.parent / 'animacao-vivi/deps'
if LOCAL_DEPS.is_dir():
    sys.path.insert(0, str(LOCAL_DEPS))
import cv2


FPS = 24
WIDTH, HEIGHT = 1600, 900
DESIGN_W, DESIGN_H = 808, 454
APPROVED_FRAMES = 156
SHOTS = (('bosque', 161), ('aula', 192), ('memoria', 125), ('gesto', 158))
FRAME_COUNT = APPROVED_FRAMES + sum(frames for _, frames in SHOTS)


def ease(x):
    x = np.clip(x, 0., 1.)
    return x * x * x * (x * (x * 6 - 15) + 10)


class Plates:
    def __init__(self, folder):
        self.folder = folder
        self.sx, self.sy = WIDTH / DESIGN_W, HEIGHT / DESIGN_H
        x, y = np.meshgrid(np.arange(WIDTH, dtype=np.float32), np.arange(HEIGHT, dtype=np.float32))
        self.x = x / self.sx
        self.y = y / self.sy

    def surface(self, cx, cy, rx, ry):
        return np.exp(-.5 * (((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2))

    def load(self, name):
        return Shot(self, name)


class Shot:
    def __init__(self, plate, name):
        self.plate, self.name = plate, name
        self.x, self.y = plate.x, plate.y
        source = cv2.imread(str(plate.folder / f'{name}.png'), cv2.IMREAD_COLOR)
        if source is None:
            raise FileNotFoundError(f'Quadro ausente: {name}.png')
        self.source = cv2.resize(source, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)
        self.wind_phase = .07 * self.x + .045 * self.y
        self.wind_x = np.sin(self.wind_phase)
        self.wind_y = np.cos(self.wind_phase)
        g = plate.surface
        self.leaves = g(56, 28, 68, 61) + g(719, 30, 100, 50)
        self.light = g(658, 230, 143, 213)
        if name == 'bosque':
            self.smoke = g(367, 152, 12, 28) * ease((181 - self.y) / 23)
            self.water = g(630, 374, 37, 46)
        if name == 'aula':
            self.water = g(388, 415, 158, 32) * ease((self.y - 360) / 26)
            self.heads = (
                (161., 272., g(149, 213, 51, 33)),
                (275., 278., g(277, 218, 43, 31)),
                (556., 248., g(560, 161, 70, 62)),
            )
            self.pupil = g(166, 284, 19, 15)
            self.smoke = g(363, 56, 14, 23) * ease((85 - self.y) / 20)
        if name == 'memoria':
            self.ferns = g(251, 292, 70, 31) + g(656, 264, 74, 27) + g(48, 354, 127, 66)
            self.light = g(548, 293, 167, 135)
        if name == 'gesto':
            self.heads = (
                (230., 276., g(190, 219, 64, 46)),
                (519., 226., g(539, 113, 79, 65)),
            )
            self.arm = g(319, 271, 23, 16) * ease((363 - self.x) / 30)
            self.sleeve = g(287, 295, 30, 25) * ease((335 - self.x) / 35)
            self.vivi = g(377, 268, 25, 22) * ease((self.x - 337) / 25)
            self.body = g(532, 242, 51, 33)

    def camera(self, u):
        progress = float(ease(u))
        camera = {
            'bosque': (1.033, .035, 6.5, -2.0),
            'aula': (1.016, .036, -3.0, 2.5),
            'memoria': (1.026, .025, 4.2, 1.2),
            'gesto': (1.009, .030, 2.9, -1.7),
        }
        base, change, offset_x, offset_y = camera[self.name]
        zoom = base + progress * change
        cx = DESIGN_W / 2
        cy = 120 if self.name == 'gesto' else DESIGN_H / 2
        return (cx + (self.x - cx) / zoom + offset_x * progress,
                cy + (self.y - cy) / zoom + offset_y * progress)

    def rotate_head(self, maps, head, degrees):
        cx, cy, weight = head
        radians = math.radians(degrees)
        cos = math.cos(radians) - 1.
        sin = math.sin(radians)
        x, y = self.x - cx, self.y - cy
        mx, my = maps
        return mx + weight * (cos * x - sin * y), my + weight * (sin * x + cos * y)

    def move(self, u, t):
        mx, my = self.camera(u)
        wind = math.sin(2.08 * t + .4)
        breath = math.sin(2.3 * t + 1.0)
        mx += self.leaves * (wind * 1.31 + breath * self.wind_x * .75)
        my += self.leaves * (breath * .76 + wind * self.wind_y * .33)

        if self.name in {'bosque', 'aula'}:
            mx += self.smoke * (3.7 * math.sin(t * 2.31) - 2.1 * ease(u))
            my += self.smoke * (7 * ease(u) + 2.2 * math.sin(t * 1.9))
            mx += self.water * 1.25 * np.sin(self.wind_phase * 1.18 + t * 3.9)
            my += self.water * 1.8 * np.sin(self.y * .32 - t * 4.6)
        if self.name == 'aula':
            lift = ease((u - .16) / .37) - .65 * ease((u - .66) / .30)
            look = ease((u - .37) / .46)
            mx, my = self.rotate_head((mx, my), self.heads[0], 3.4 * lift + .28 * breath)
            mx, my = self.rotate_head((mx, my), self.heads[1], -1.9 * look + .36 * wind)
            mx, my = self.rotate_head((mx, my), self.heads[2], -2.8 * look + .18 * breath)
            mx -= self.pupil * 2.9 * lift
            my += self.pupil * 2.5 * lift
        if self.name == 'memoria':
            mx += self.ferns * math.sin(t * 2.03) * self.wind_x * 2.13
            my += self.ferns * math.sin(t * 1.9 + .72) * self.wind_y * 1.12
        if self.name == 'gesto':
            reach = ease((u - .18) / .52)
            pause = ease((u - .68) / .18)
            mx, my = self.rotate_head((mx, my), self.heads[0], 2.3 * reach - .46 * pause + .27 * breath)
            mx, my = self.rotate_head((mx, my), self.heads[1], 2.0 * reach - .32 * pause + .22 * wind)
            mx -= self.arm * (7.3 * reach - 1.1 * pause) + self.sleeve * (2.1 * reach)
            my += self.arm * (2.7 * reach - .5 * pause)
            mx += self.vivi * (3.3 * reach - .35 * pause)
            my += self.body * (.57 * breath + .76 * reach)
        return np.asarray(mx * self.plate.sx, dtype=np.float32), np.asarray(my * self.plate.sy, dtype=np.float32)

    def at(self, index, count):
        u, t = index / max(1, count - 1), index / FPS
        mx, my = self.move(u, t)
        frame = cv2.remap(self.source, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        light = .008 * math.sin(1.31 * t) + .020 * ease(u)
        if self.name == 'memoria':
            light *= .58
        b, g, r = cv2.split(frame)
        r = np.uint8(np.clip(r + self.light * light * r, 0, 255))
        g = np.uint8(np.clip(g + self.light * .6 * light * g, 0, 255))
        frame = cv2.merge((b, g, r))
        if self.name == 'gesto':
            # Match the game's dark field transition at the end of the cut.
            fade = ease((u - .939) / .061)
            frame = cv2.convertScaleAbs(frame, alpha=float(1 - fade))
        return frame


def frames_from_approved(approved):
    capture = cv2.VideoCapture(str(approved))
    try:
        if not capture.isOpened() or abs(capture.get(cv2.CAP_PROP_FPS) - FPS) > .01:
            raise ValueError('A prévia aprovada precisa estar em 24 fps.')
        for i in range(APPROVED_FRAMES):
            ok, frame = capture.read()
            if not ok or frame.shape != (HEIGHT, WIDTH, 3):
                raise ValueError(f'Quadro aprovado indisponível ou com tamanho incorreto: {i}.')
            yield frame
        if capture.read()[0]:
            raise ValueError('A prévia aprovada está maior que o tempo definido.')
    finally:
        capture.release()


def encode(ffmpeg, audio, output, plates, approved):
    args = [
        str(ffmpeg), '-hide_banner', '-loglevel', 'warning', '-y', '-f', 'rawvideo',
        '-pixel_format', 'bgr24', '-video_size', f'{WIDTH}x{HEIGHT}', '-framerate', str(FPS), '-i', '-',
        '-i', str(audio), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'medium',
        '-crf', '17', '-vf', 'scale=out_color_matrix=bt709,setsar=1', '-pix_fmt', 'yuv420p',
        '-color_range', 'tv', '-colorspace', 'bt709', '-color_trc', 'bt709', '-color_primaries', 'bt709',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(FRAME_COUNT / FPS),
        '-movflags', '+faststart', '-metadata', 'title=O Fio da Névoa | A Vila ao Amanhecer', str(output),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as writer:
        assert writer.stdin
        for frame in frames_from_approved(approved):
            writer.stdin.write(frame.tobytes())
        print(f'Plano aprovado: {APPROVED_FRAMES} quadros', flush=True)
        for name, count in SHOTS:
            shot = plates.load(name)
            for i in range(count):
                writer.stdin.write(shot.at(i, count).tobytes())
            print(f'{name}: {count} quadros', flush=True)
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError('FFmpeg não gravou o filme.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quadros', type=Path, required=True)
    parser.add_argument('--aprovado', type=Path, required=True)
    parser.add_argument('--audio', type=Path, required=True)
    parser.add_argument('--ffmpeg', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--prova', type=Path)
    args = parser.parse_args()
    cv2.setNumThreads(6)
    plates = Plates(args.quadros)
    if args.prova:
        args.prova.mkdir(parents=True, exist_ok=True)
        for name, count in SHOTS:
            shot = plates.load(name)
            for point in (0, round(count * .46), round(count * .84)):
                frame = cv2.resize(shot.at(point, count), (DESIGN_W, DESIGN_H), interpolation=cv2.INTER_AREA)
                cv2.imwrite(str(args.prova / f'{name}_{point}.jpg'), frame, [cv2.IMWRITE_JPEG_QUALITY, 94])
    else:
        encode(args.ffmpeg, args.audio, args.out, plates, args.aprovado)


if __name__ == '__main__':
    main()
