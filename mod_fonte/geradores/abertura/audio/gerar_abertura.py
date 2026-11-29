"""Compõe o ambiente e a trilha de 33 segundos da abertura da Vila dos Magos."""

import argparse
from pathlib import Path
import sys
import wave

import numpy as np


HERE = Path(__file__).resolve().parent
PREFIX_SECONDS = 6.5
DURATION = 33.0


def original_prefix(path, rate):
    with wave.open(str(path), 'rb') as source:
        format = source.getparams()[:4]
        expected = (2, 2, rate, round(PREFIX_SECONDS * rate))
        if format != expected:
            raise ValueError(f'A abertura esperava {expected}, recebeu {format}.')
        raw = source.readframes(format[3])
    approved = np.frombuffer(raw, '<i2').reshape(-1, 2)
    # A prévia aprovada multiplicou o ambiente por 1,65 antes da codificação AAC.
    return np.rint(approved.astype(np.float64) * 1.65).astype('<i2')


def flute(synthesis, rng, note, seconds):
    t = synthesis.timebase(seconds)
    root = synthesis.TAU * synthesis.note_frequency(note) * t
    bend = -.29 * np.exp(-t / .082)
    vibrato = .124 * np.sin(synthesis.TAU * 4.55 * t) * np.minimum(t / .88, 1.)
    phase = root + vibrato + bend
    air = synthesis.filtered_noise(rng, seconds, 800.0, 2700.0)
    ring = .87 * np.sin(phase) + .087 * np.sin(2 * phase + .14) + .028 * np.sin(3 * phase)
    breath = .054 * air * (.32 + .68 * np.exp(-((t - .075) / .10) ** 2))
    phrase = .81 + .19 * np.sin(np.pi * t / seconds)
    return (ring * phrase + breath) * synthesis.taper(t, seconds, .114, .23)


def pond(synthesis, rng, seconds):
    t = synthesis.timebase(seconds)
    running = synthesis.filtered_noise(rng, seconds, 280.0, 1380.0)
    splash = synthesis.filtered_noise(rng, seconds, 1050.0, 3350.0)
    quiver = .60 + .19 * np.sin(synthesis.TAU * 3.6 * t) + .13 * np.sin(synthesis.TAU * 5.01 * t)
    return (.54 * quiver * running + .26 * splash) * synthesis.taper(t, seconds, .72, .86)


def compose(synthesis, ambience, prefix):
    rng = np.random.default_rng(20261129)
    rate = synthesis.RATE
    mix = np.zeros((round(DURATION * rate), 2), dtype=np.float64)
    reflections = np.zeros_like(mix)

    def place(at, sound, gain, pan=0.0, space=.12):
        start = round(at * rate)
        end = min(start + len(sound), len(mix))
        lr = np.sqrt((1 + np.array([-pan, pan])) * .5)
        event = sound[:end - start, None] * gain * lr
        mix[start:end] += event
        reflections[start:end] += space * event

    wait = DURATION - PREFIX_SECONDS
    place(PREFIX_SECONDS, synthesis.breeze(rng, wait), .031, -.32, .035)
    place(PREFIX_SECONDS, synthesis.breeze(rng, wait), .020, .31, .031)
    place(13.14, pond(synthesis, rng, 8.4), .044, .33, .10)
    place(13.25, pond(synthesis, rng, 8.0), .019, -.44, .10)
    place(29.31, ambience.cloth(rng), .023, -.28, .07)

    for at, length, low, high, gain, pan in (
        (7.45, .19, 1850, 2590, .041, -.58), (7.73, .145, 2010, 2720, .030, -.49),
        (10.17, .20, 1685, 2195, .027, .64), (17.44, .18, 1715, 2380, .024, -.43),
        (27.41, .19, 1720, 2440, .032, .54), (27.72, .14, 2080, 2730, .023, .55),
    ):
        place(at, ambience.chirp(rng, length, low, high), gain, pan, .19)

    # Pedais e quintas mantêm espaço para a respiração e os sons da vila.
    for at, note, hold, gain, pan in (
        (7.06, 43, 5.5, .038, -.19), (7.68, 50, 4.9, .029, .20),
        (10.51, 58, 3.3, .021, .16), (11.7, 48, 5.8, .039, -.09),
        (13.08, 55, 4.1, .027, .16), (14.25, 62, 4.4, .018, -.14),
        (17.14, 46, 4.7, .033, -.17), (17.62, 53, 3.95, .022, .19),
        (20.63, 50, 4.25, .030, -.14), (22.07, 57, 3.8, .017, .14),
        (25.97, 43, 7.05, .045, -.18), (26.68, 50, 6.2, .028, .17),
        (28.14, 57, 4.85, .024, .21), (29.63, 59, 3.4, .021, -.17),
    ):
        place(at, synthesis.bow(note, hold, .27), gain, pan, .25)

    # Uma frase curta se abre com o bosque e reaparece mais grave junto aos túmulos.
    for at, note, hold, gain in (
        (8.78, 79, .84, .076), (9.65, 77, .68, .062), (10.35, 74, 1.35, .067),
        (12.14, 72, .94, .052), (13.12, 74, 1.28, .062), (14.73, 77, .78, .065),
        (15.57, 79, .84, .069), (16.52, 81, 1.16, .066), (17.90, 77, 1.18, .063),
        (19.35, 74, 1.54, .057), (22.63, 67, 1.62, .036), (24.49, 69, 1.23, .035),
        (26.69, 74, .91, .059), (27.82, 79, 1.15, .072), (29.17, 81, .83, .064),
        (30.04, 83, 1.34, .060), (31.65, 79, 1.36, .044),
    ):
        place(at, flute(synthesis, rng, note, hold), gain, -.09, .28)

    # A madeira acompanha os passos da cena. O sino quase toca à distância.
    for at, note, hold, gain, pan, bell in (
        (8.20, 55, 1.62, .047, -.22, False), (10.31, 62, 1.44, .045, .22, False),
        (11.61, 65, 1.94, .038, .07, True), (13.24, 67, 1.84, .056, -.25, True),
        (14.54, 74, 1.45, .048, .21, False), (16.41, 69, 1.73, .052, -.15, False),
        (17.91, 65, 1.52, .048, .22, False), (19.24, 62, 1.75, .038, -.17, False),
        (21.22, 57, 1.60, .024, -.21, False), (24.12, 62, 1.62, .025, .19, False),
        (26.60, 62, 1.84, .051, .11, False), (27.69, 67, 2.12, .051, -.17, True),
        (29.02, 71, 1.61, .048, .22, False), (30.13, 74, 1.93, .048, -.10, False),
        (31.64, 67, 1.36, .033, .04, False),
    ):
        place(at, synthesis.struck(note, hold, glass=bell), gain, pan, .22)

    for index, (time, gain) in enumerate(((.043, .34), (.083, .25), (.138, .22), (.21, .14),
                                           (.32, .10), (.48, .072), (.67, .043), (.82, .024))):
        delay = round(time * rate)
        reply = reflections[:-delay, ::-1] if index % 2 == 0 else reflections[:-delay]
        mix[delay:] += gain * reply

    tail_frames = round(.22 * rate)
    mix[-tail_frames:] *= np.cos(np.linspace(0, np.pi / 2, tail_frames))[:, None] ** 2
    if np.max(np.abs(mix)) > .6:
        raise ValueError('A trilha ultrapassou a margem de pico do mix.')
    pcm = np.rint(mix * 32767).astype('<i2')
    pcm[:len(prefix)] = prefix
    return pcm


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--ambiente', type=Path, default=HERE / 'ambiente.wav')
    cli.add_argument('--sintese', type=Path, default=HERE)
    cli.add_argument('--saida', type=Path, default=HERE / 'abertura.wav')
    args = cli.parse_args()

    sys.path[:0] = [str(args.sintese.resolve()), str(args.ambiente.resolve().parent)]
    import gerar_ambiente
    import gerar_trilha

    rate = gerar_trilha.RATE
    prefix = original_prefix(args.ambiente, rate)
    pcm = compose(gerar_trilha, gerar_ambiente, prefix)
    with wave.open(str(args.saida), 'wb') as result:
        result.setparams((2, 2, rate, 0, 'NONE', 'não comprimido'))
        result.writeframes(pcm.tobytes())

    with wave.open(str(args.saida), 'rb') as result:
        assert result.getparams()[:4] == (2, 2, rate, round(DURATION * rate))
        assert result.readframes(len(prefix)) == prefix.tobytes()

    normalized = pcm.astype(np.float64) / 32767
    peak = 20 * np.log10(np.max(np.abs(normalized)))
    rms = 20 * np.log10(np.sqrt(np.mean(normalized * normalized)))
    print(f'{args.saida.name} | {DURATION:.2f}s | WAV estéreo PCM16 {rate} Hz | pico {peak:.1f} dBFS | RMS {rms:.1f} dBFS')


if __name__ == '__main__':
    main()
