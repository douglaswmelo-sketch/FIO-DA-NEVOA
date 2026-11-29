"""Sintetiza o ambiente original do bosque para o plano de Vivi."""

import argparse
import wave
from pathlib import Path

import numpy as np
from gerar_trilha import RATE, TAU, filtered_noise, taper, timebase


HERE = Path(__file__).resolve().parent


DURATION = 6.5


def woods(rng):
    t = timebase(DURATION)
    swells = np.interp(t, [0, 1.5, 2.4, 3.8, 5.1, DURATION], [.46, .65, .48, .82, .58, .44])
    air = filtered_noise(rng, DURATION, 95, 425)
    canopy = filtered_noise(rng, DURATION, 410, 1250)
    stereo = np.zeros((len(t), 2))
    for channel in range(2):
        leaves = filtered_noise(rng, DURATION, 850, 3200)
        stereo[:, channel] = swells * (.027 * air + .014 * canopy + .011 * leaves)
    return stereo


def chirp(rng, duration, low, high):
    t = timebase(duration)
    p = t / duration
    curve = np.interp(p, [0, .18, .38, .76, 1], [low, high, high * .97, low * 1.03, low * .86])
    phase = TAU * np.cumsum(curve) / RATE + .23 * np.sin(TAU * 21 * t)
    breath = filtered_noise(rng, duration, 1500, 3900)
    call = np.sin(phase) + .095 * np.sin(2 * phase) + .033 * breath
    return call * taper(t, duration, .035, .06)


def cloth(rng):
    duration = .43
    t = timebase(duration)
    first = np.exp(-((t - .105) / .053) ** 2)
    second = np.exp(-((t - .239) / .074) ** 2)
    folds = filtered_noise(rng, duration, 130, 530)
    nap = filtered_noise(rng, duration, 520, 2200)
    return (.73 * folds * first + .36 * nap * (first + .6 * second)) * taper(t, duration, .027, .08)


def place(mix, sound, start, gain, pan):
    offset = round(start * RATE)
    stereo_gain = gain * np.sqrt((1 + np.array([-pan, pan])) * .5)
    mix[offset:offset + len(sound)] += sound[:, None] * stereo_gain


def compose():
    rng = np.random.default_rng(19206)
    mix = woods(rng)
    for start, duration, low, high, gain, pan in (
        (1.19, .20, 1910, 2680, .048, -.54),
        (1.48, .155, 2200, 2860, .034, -.53),
        (4.65, .235, 1610, 2310, .037, .51),
        (4.97, .125, 2170, 2470, .023, .50),
    ):
        call = chirp(rng, duration, low, high)
        place(mix, call, start, gain, pan)
        place(mix, call, start + .046, gain * .11, -pan * .48)
        place(mix, call, start + .097, gain * .065, pan * .65)
    place(mix, cloth(rng), 2.694, .029, -.26)
    mix *= taper(timebase(DURATION), DURATION, .25, .46)[:, None]
    return mix


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--saida', type=Path, default=HERE / 'ambiente.wav')
    args = cli.parse_args()
    mix = compose()
    pcm = np.rint(mix * 32767).astype('<i2')
    path = args.saida
    with wave.open(str(path), 'wb') as output:
        output.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        output.writeframes(pcm.tobytes())
    with wave.open(str(path), 'rb') as result:
        assert result.getparams()[:4] == (2, 2, RATE, round(DURATION * RATE))
    peak = 20 * np.log10(np.max(np.abs(mix)))
    rms = 20 * np.log10(np.sqrt(np.mean(mix * mix)))
    assert peak < -5
    print(f'{path.name}, {DURATION:.2f} s, estereo, {RATE} Hz, PCM de 16 bits, pico {peak:.1f} dBFS, RMS {rms:.1f} dBFS')


if __name__ == '__main__':
    main()
