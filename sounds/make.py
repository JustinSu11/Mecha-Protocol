"""Makes the sounds of the screens: our own, built from nothing, so there is no license to follow.

One family: every sound is struck scrap steel, the same plate hit in different ways, over a low knock for weight.
What tells them apart with your eyes closed is the shape:
  hover    one tiny tick
  press    one short clunk
  open     air rushes in and the pitch climbs into a latch
  close    a latch lets go and the pitch sinks into a thud
  success  two ringing hits, the second one higher
  failure  two dead knocks, the second one lower, and nothing rings

Run `python3 sounds/make.py` (needs numpy and ffmpeg). It writes sounds/<name>.ogg.
"""
import pathlib
import subprocess

import numpy as np

RATE = 44100
HERE = pathlib.Path(__file__).parent
rng = np.random.default_rng(7)
# How the overtones of a steel plate sit above its lowest one. They are not a chord, which is what makes it metal.
PLATE = [1.0, 1.59, 2.14, 2.83, 3.46, 4.27, 5.12]
# Loudest point of each file. The mix is in src/shared/UiSound.luau.
PEAK = 0.8


def silence(seconds):
    return np.zeros(int(RATE * seconds))


def times(seconds):
    return np.arange(int(RATE * seconds)) / RATE


def add(track, sound, at=0.0):
    start = int(RATE * at)
    end = min(len(track), start + len(sound))
    piece = sound[: end - start].copy()
    # Each piece fades out, so none of them ends in a click.
    fade = min(len(piece), int(RATE * 0.006))
    piece[len(piece) - fade :] *= np.linspace(1, 0, fade)
    track[start:end] += piece


def noise(seconds, low, high):
    """Noise between two pitches, cut out in the spectrum."""
    count = int(RATE * seconds)
    spectrum = np.fft.rfft(rng.standard_normal(count))
    pitch = np.fft.rfftfreq(count, 1 / RATE)
    spectrum *= 1 / (1 + (low / np.maximum(pitch, 1)) ** 6) / (1 + (pitch / high) ** 6)
    made = np.fft.irfft(spectrum, count)
    return made / np.abs(made).max()


def plate(pitch, ring, seconds, bright=0.75):
    """A struck plate. `ring` is how long the lowest tone lasts; higher ones die sooner."""
    t = times(seconds)
    made = np.zeros_like(t)
    for at, ratio in enumerate(PLATE):
        for detune in (0.999, 1.0015):
            tone = np.sin(2 * np.pi * pitch * ratio * detune * t + rng.uniform(0, 6.28))
            made += bright**at * tone * np.exp(-t / (ring / ratio**0.7))
    return made / np.abs(made).max()


def knock(high, low, seconds):
    """The weight under a hit: a tone that drops fast. It ends above 130 Hz, because phones play nothing lower."""
    t = times(seconds)
    pitch = low + (high - low) * np.exp(-t / 0.012)
    return np.sin(2 * np.pi * np.cumsum(pitch) / RATE) * np.exp(-t / (seconds / 4))


def tick(seconds, low, high):
    return noise(seconds, low, high) * np.exp(-times(seconds) / (seconds / 5))


def rush(seconds, start, end, rising):
    """Air through a valve whose pitch slides from `start` to `end`."""
    t = times(seconds)
    share = t / seconds
    pitch = start * (end / start) ** share
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    # Noise around a sliding tone, so the ear hears which way it goes.
    air = noise(seconds, 20, 260) * np.sin(phase) + 0.25 * np.sin(phase)
    shape = share**1.6 if rising else (1 - share) ** 1.6
    return air * shape * np.minimum(1, (1 - share) * 25) * np.minimum(1, share * 25)


def hover():
    track = silence(0.06)
    add(track, 0.7 * tick(0.02, 2500, 8000))
    add(track, 0.5 * plate(1900, 0.012, 0.055, 0.5))
    return track


def press():
    track = silence(0.14)
    add(track, 0.5 * tick(0.02, 1200, 6000))
    add(track, 0.9 * knock(420, 180, 0.13))
    add(track, 0.45 * plate(620, 0.03, 0.13))
    return track


def opening():
    track = silence(0.32)
    # Starts with a click of its own, because the press that opens a window doesn't sound (see UiSound.pick).
    add(track, 0.35 * tick(0.015, 1500, 7000))
    add(track, 0.8 * rush(0.15, 350, 1500, True))
    add(track, 0.4 * tick(0.02, 1500, 7000), 0.14)
    add(track, 0.5 * plate(880, 0.06, 0.18), 0.14)
    add(track, 0.4 * knock(300, 150, 0.12), 0.14)
    return track


def closing():
    track = silence(0.3)
    add(track, 0.4 * tick(0.02, 1200, 5000))
    add(track, 0.4 * plate(700, 0.03, 0.1))
    add(track, 0.6 * rush(0.17, 1100, 220, False), 0.01)
    add(track, 0.7 * knock(330, 150, 0.15), 0.15)
    add(track, 0.4 * plate(290, 0.035, 0.14, 0.6), 0.15)
    return track


def success():
    track = silence(0.75)
    # A fifth apart: the ear hears it as going up and arriving.
    for at, pitch, ring in ((0, 587, 0.12), (0.12, 880, 0.24)):
        add(track, 0.35 * tick(0.015, 2000, 8000), at)
        add(track, 0.7 * plate(pitch, ring, 0.75 - at, 0.55), at)
        add(track, 0.45 * knock(260, 110, 0.14), at)
    return track


def failure():
    track = silence(0.36)
    for at, pitch in ((0, 330), (0.14, 220)):
        t = times(0.2)
        # A dull buzz on a plate that is held down, so it can't ring.
        buzz = sum(np.sin(2 * np.pi * pitch * n * t) / n for n in (1, 2, 3, 5)) * np.exp(-t / 0.05)
        add(track, 0.6 * buzz, at)
        add(track, 0.4 * tick(0.03, 400, 1800), at)
        add(track, 0.6 * knock(pitch * 1.3, pitch * 0.6, 0.16), at)
    return track


SOUNDS = {
    "Hover": hover,
    "Press": press,
    "Open": opening,
    "Close": closing,
    "Success": success,
    "Failure": failure,
}


def main():
    for name, make in SOUNDS.items():
        track = make()
        track *= PEAK / np.abs(track).max()
        data = (track * 32767).astype("<i2").tobytes()
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
            + ["-c:a", "libvorbis", "-q:a", "6", "-map_metadata", "-1", str(HERE / f"{name}.ogg")],
            input=data,
            check=True,
        )
        print(f"{name}: {len(track) / RATE:.2f} s")


if __name__ == "__main__":
    main()
