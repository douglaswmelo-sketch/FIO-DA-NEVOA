"""Compõe e sintetiza a trilha original da abertura de O Fio da Névoa."""

from pathlib import Path
import wave

import numpy as np


RATE = 48_000
DURATION = 33
TAU = 2.0 * np.pi


def timebase(seconds: float) -> np.ndarray:
    return np.arange(round(seconds * RATE), dtype=np.float64) / RATE


def note_frequency(note: int) -> float:
    return 440.0 * 2.0 ** ((note - 69) / 12.0)


def taper(t: np.ndarray, seconds: float, attack: float, release: float) -> np.ndarray:
    enter = np.sin(0.5 * np.pi * np.minimum(t / attack, 1.0)) ** 2
    leave = np.sin(0.5 * np.pi * np.clip((seconds - t) / release, 0.0, 1.0)) ** 2
    return enter * leave


def struck(note: int, seconds: float, *, glass: bool = False) -> np.ndarray:
    """Tecla de madeira ou sininho obtido por soma de parciais amortecidos."""
    t = timebase(seconds)
    phase = TAU * note_frequency(note) * t
    partials = ((1.0, .76, 1.05), (2.006, .19, .57), (2.762, .08, .32), (5.34, .035, .083)) if glass else (
        (1.0, .78, .82), (2.0, .24, .46), (3.002, .08, .23), (4.008, .035, .14)
    )
    tone = sum(level * np.sin(phase * harmonic) * np.exp(-t / decay) for harmonic, level, decay in partials)
    return tone * taper(t, seconds, .009 if glass else .014, .25)


def bow(note: int, seconds: float, color: float = 0.0) -> np.ndarray:
    """Duas cordas ligeiramente desencontradas, com ataque de arco lento."""
    t = timebase(seconds)
    root = TAU * note_frequency(note) * t
    vibrato = .11 * np.sin(TAU * 4.7 * t) * np.minimum(t / 1.2, 1.0)
    hue = min(max(color, 0.0), 1.0)
    signal = (.68 * np.sin(root + vibrato) + .33 * np.sin(root * 1.0018 - vibrato * .7)
              + (.10 + .05 * hue) * np.sin(2.0 * root + vibrato)
              + (.04 + .04 * hue) * np.sin(3.0 * root - vibrato))
    swell = .70 + .30 * np.sin(np.pi * t / seconds) ** 2
    return signal * swell * taper(t, seconds, min(1.1, seconds * .35), min(1.35, seconds * .4))


def filtered_noise(rng, seconds: float, lo: float, hi: float) -> np.ndarray:
    samples = round(seconds * RATE)
    frequencies = np.fft.rfftfreq(samples, 1.0 / RATE)
    source = np.fft.rfft(rng.standard_normal(samples))
    highpass = 1.0 - np.exp(-(frequencies / lo) ** 2)
    lowpass = np.exp(-(frequencies / hi) ** 2)
    result = np.fft.irfft(source * highpass * lowpass, n=samples)
    return result / np.sqrt(np.mean(result ** 2))


def step_sound(rng, heft: float) -> np.ndarray:
    seconds = .32
    t = timebase(seconds)
    heel = filtered_noise(rng, seconds, 45.0, 155.0) * np.exp(-t / .044)
    leaf = filtered_noise(rng, seconds, 600.0, 3100.0) * np.exp(-t / .057)
    edge = filtered_noise(rng, seconds, 1000.0, 4200.0)
    rustle = np.exp(-((t - .10) / .035) ** 2) + .38 * np.exp(-((t - .173) / .034) ** 2)
    return (heft * .57 * heel + .25 * leaf + .12 * edge * rustle) * taper(t, seconds, .006, .09)


def breeze(rng, seconds: float) -> np.ndarray:
    t = timebase(seconds)
    points = np.arange(0.0, seconds + 2.3, 2.3)
    gusts = np.interp(t, points, rng.uniform(.37, .96, len(points)))
    leaf = filtered_noise(rng, seconds, 320.0, 1600.0)
    wind = filtered_noise(rng, seconds, 92.0, 340.0)
    return (.72 * wind + .19 * leaf) * gusts * taper(t, seconds, .6, 1.1)


def dawn_bird(seconds: float, frequency: float) -> np.ndarray:
    t = timebase(seconds)
    sweep = frequency * (1.0 - .21 * t / seconds + .13 * np.sin(np.pi * t / seconds))
    phase = TAU * np.cumsum(sweep) / RATE
    return (np.sin(phase) + .16 * np.sin(2 * phase)) * taper(t, seconds, .022, .08)


class Mix:
    def __init__(self) -> None:
        self.dry = np.zeros((DURATION * RATE, 2), dtype=np.float64)
        self.room = np.zeros_like(self.dry)

    def place(self, at: float, sound: np.ndarray, gain: float, pan: float = 0.0, room: float = .16) -> None:
        start = round(at * RATE)
        stop = min(start + len(sound), len(self.dry))
        stereo = (gain * sound[:stop - start, None]) * np.sqrt(np.array([(1 - pan) / 2, (1 + pan) / 2]))
        self.dry[start:stop] += stereo
        self.room[start:stop] += room * stereo

    def finish(self) -> np.ndarray:
        samples = self.dry.copy()
        # Reflexões curtas e difusas, com troca de canal para abrir o espaço da clareira.
        for i, (delay, gain) in enumerate(((.027, .21), (.043, .16), (.079, .15), (.128, .13),
                                           (.191, .10), (.273, .08), (.381, .06), (.53, .04), (.71, .02))):
            offset = round(delay * RATE)
            spill = self.room[:-offset]
            samples[offset:] += gain * (spill[:, ::-1] if i % 2 == 0 else spill)
        fade = round(.33 * RATE)
        samples[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
        return samples * (10 ** (-2.5 / 20) / np.max(np.abs(samples)))


def compose() -> np.ndarray:
    rng = np.random.default_rng(19169)
    mix = Mix()
    mix.place(0, breeze(rng, 33), .024, -.16, .04)
    mix.place(0, breeze(rng, 33), .018, .22, .04)

    for at, pan, heft in ((.91, -.19, .86), (1.66, -.13, .94), (2.53, -.09, 1.02), (3.34, -.03, .86),
                           (4.24, .02, .94), (5.08, .06, .84), (5.93, .12, .79), (6.62, .16, .66)):
        mix.place(at, step_sound(rng, heft), .078, pan, .09)
    mix.place(1.96, struck(89, .5, glass=True), .022, -.20, .19)
    mix.place(5.47, struck(84, .7, glass=True), .020, .12, .22)

    # De noite, as cordas deixam sol e ré quase vazios até a aula.
    for at, note, hold, gain, pan in ((1.0, 43, 6.8, .073, -.15), (3.5, 50, 4.3, .043, .17),
                                      (5.5, 55, 3.8, .042, .13), (6.8, 58, 3.6, .036, -.19),
                                      (9.4, 48, 4.5, .059, -.17), (10.5, 55, 4.1, .035, .18),
                                      (13.0, 50, 3.8, .070, -.15), (14.2, 57, 2.9, .036, .13)):
        mix.place(at, bow(note, hold), gain, pan, .22)

    lesson = ((7.39, 79, 1.61, .156), (8.17, 82, 1.35, .119), (8.92, 77, 1.12, .106),
              (10.21, 74, 1.38, .138), (11.04, 75, 1.28, .122), (11.72, 79, 1.60, .120),
              (13.10, 77, 1.41, .143), (13.87, 74, 1.46, .114), (14.55, 70, 1.1, .104),
              (15.63, 72, 1.32, .111), (16.22, 69, 1.15, .090))
    for i, (at, note, hold, gain) in enumerate(lesson):
        mix.place(at, struck(note, hold, glass=i % 3 != 2), gain, (-.08 if i % 2 else .14), .28)
    mix.place(17.20, struck(50, 1.7), .041, -.16, .20)

    # A pausa dos túmulos deixa só o vento antes do gesto de cuidado.
    for at, note, hold, gain, pan in ((20.25, 51, 4.55, .077, -.20), (20.95, 58, 4.2, .052, .14),
                                      (23.45, 48, 3.65, .065, -.17), (24.15, 55, 3.0, .050, .11)):
        mix.place(at, bow(note, hold, .4), gain, pan, .25)
    for at, note, hold, gain in ((20.45, 70, 2.2, .129), (21.30, 74, 1.8, .126), (22.31, 72, 1.5, .094),
                                 (23.40, 67, 1.7, .120), (24.08, 70, 1.78, .120), (25.02, 69, 2.0, .108)):
        mix.place(at, struck(note, hold), gain, -.08, .26)
    mix.place(23.20, step_sound(rng, .38), .023, .22, .07)

    # A terça maior aparece apenas no amanhecer, com o mesmo sol da abertura.
    for at, note, hold, gain, pan in ((26.96, 43, 6.0, .112, -.17), (27.31, 50, 5.5, .087, .17),
                                      (27.66, 55, 5.1, .068, -.19), (28.05, 59, 4.75, .061, .22),
                                      (28.37, 64, 4.45, .046, -.11)):
        mix.place(at, bow(note, hold, .7), gain, pan, .29)
    for at, note, hold, gain in ((27.11, 74, 2.2, .105), (27.85, 79, 2.05, .116), (28.55, 83, 2.0, .104),
                                 (29.40, 81, 2.5, .079), (30.38, 76, 2.4, .074), (31.14, 79, 1.6, .058)):
        mix.place(at, struck(note, hold), gain, .11, .29)
    for at, hz, pan in ((27.42, 1830, -.52), (27.75, 2040, -.48), (30.38, 1570, .49)):
        mix.place(at, dawn_bird(.24, hz), .031, pan, .25)
    return mix.finish()


def main() -> None:
    score = compose()
    output = Path(__file__).with_name("trilha.wav")
    pcm = np.rint(np.clip(score, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(output), "wb") as result:
        result.setnchannels(2)
        result.setsampwidth(2)
        result.setframerate(RATE)
        result.writeframes(pcm.tobytes())
    with wave.open(str(output), "rb") as result:
        assert result.getnframes() == RATE * DURATION
        assert result.getframerate() == RATE and result.getnchannels() == 2
    peak = 20 * np.log10(np.max(np.abs(score)))
    rms = 20 * np.log10(np.sqrt(np.mean(score ** 2)))
    print(f"{output.name} · {DURATION:.2f}s · {RATE} Hz · estéreo · pico {peak:.2f} dBFS · RMS {rms:.2f} dBFS")


if __name__ == "__main__":
    main()
