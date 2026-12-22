"""Mixes the sounds of the screens from recordings of real metal, locks and switches.

The recordings are in sounds/recordings/, with who made them in its README. All are CC0, so the mixes are ours to use.

What the mixes copy from shipped games is their shape, never their audio. Measured on the menu sounds of Helldivers 2,
Beyond All Reason and Space Station 14:
  - a deep thump and a sharp click together, and little in the middle
  - two or three hits 30 to 60 ms apart, the way a real switch goes in and then catches
  - noise like a real object makes, never one clean note
  - pointing at something is a dry tick of about 25 ms

Run `python3 sounds/make.py` (needs numpy and ffmpeg). It writes sounds/<name>.ogg.
"""
import pathlib
import subprocess

import numpy as np

RATE = 44100
HERE = pathlib.Path(__file__).parent
# Loudest point of each file. The mix is in src/shared/UiSound.luau.
PEAK = 0.85


def take(name, pitch=1.0, start=0.0, length=None, low=0, high=RATE):
    """A piece of a recording: played faster or slower, cut, and kept between two frequencies."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", HERE / "recordings" / f"{name}.flac", "-f", "f32le", "-ac", "1", "-"],
        capture_output=True,
        check=True,
    ).stdout
    wave = np.frombuffer(raw, np.float32).astype(float)
    # Start where the sound starts, so a button answers at once. `start` counts from there.
    wave = wave[np.argmax(np.abs(wave) > 0.1 * np.abs(wave).max()) + int(start * RATE) :]
    wave = np.interp(np.arange(0, len(wave) - 1, pitch), np.arange(len(wave)), wave)
    if length:
        wave = wave[: int(length * RATE)]
    # Soft filter edges, so nothing rings that didn't ring in the recording.
    pitches = np.fft.rfftfreq(len(wave) * 2, 1 / RATE)
    keep = 1 / (1 + (pitches / high) ** 6)
    if low:
        keep *= 1 - 1 / (1 + (pitches / low) ** 6)
    wave = np.fft.irfft(np.fft.rfft(wave, len(wave) * 2) * keep)[: len(wave)]
    wave[:20] *= np.linspace(0, 1, 20)
    fade = len(wave) // 3
    wave[-fade:] *= np.linspace(1, 0, fade) ** 2
    return wave / np.abs(wave).max()


def mix(length, drive, *layers):
    """Layers are (seconds, loudness, wave). Drive pushes them together until they sound like one heavy thing."""
    out = np.zeros(int(length * RATE))
    for at, loudness, wave in layers:
        first = int(at * RATE)
        wave = wave[: len(out) - first]
        out[first : first + len(wave)] += loudness * wave
    out = np.tanh(out / np.abs(out).max() * drive)
    fade = int(min(0.12, length / 3) * RATE)
    out[-fade:] *= np.linspace(1, 0, fade) ** 2
    return out / np.abs(out).max() * PEAK


SOUNDS = {
    # The tick of a small switch, nothing else.
    "Hover": mix(0.045, 1.2, (0, 1, take("switch_tick", length=0.02, low=900)), (0, 0.4, take("switch_small", length=0.03))),
    # A big metal button: the switch clicks, then the button bottoms out.
    "Press": mix(
        0.22,
        1.6,
        (0.000, 0.70, take("switch_sharp", low=1500)),
        (0.035, 1.00, take("button_big", pitch=0.95, length=0.2)),
        (0.035, 0.70, take("plate_light", length=0.16, high=250)),
        (0.038, 0.55, take("switch_small", length=0.04, low=2500)),
    ),
    # A hatch: the bolt slides back, catches, and the plate swings up and rings.
    "Open": mix(
        0.48,
        1.5,
        (0.000, 0.60, take("bolt_open", length=0.12, low=250)),
        (0.060, 0.40, take("winch", length=0.12, low=900)),
        (0.130, 1.00, take("button_big2", pitch=1.25)),
        (0.130, 0.80, take("iron_mid", pitch=1.35, start=0.01, length=0.3, high=900)),
        (0.130, 0.50, take("switch_sharp", low=2500)),
        (0.140, 0.35, take("iron_ring", pitch=0.9, start=0.015, length=0.3, low=400)),
    ),
    # The same hatch dropping shut: the heavy hit comes first and is lower, then the bolt goes home.
    "Close": mix(
        0.42,
        1.6,
        (0.000, 0.50, take("switch_low", length=0.05, low=800)),
        (0.035, 1.00, take("iron_mid", pitch=0.8, start=0.01, length=0.3, high=900)),
        (0.035, 1.00, take("button_big", pitch=0.75, length=0.3)),
        (0.035, 0.45, take("switch_sharp", pitch=0.8, low=2000)),
        (0.150, 0.45, take("bolt_shut", start=0.08, length=0.12, pitch=0.9, low=700)),
    ),
    # Loaded and locked: three ratchet teeth, a heavy lock, then two real metal rings, the second one higher.
    "Success": mix(
        0.75,
        1.4,
        (0.000, 0.40, take("switch_small", pitch=0.90, length=0.04, low=900)),
        (0.050, 0.45, take("switch_small", pitch=1.00, length=0.04, low=900)),
        (0.100, 0.50, take("switch_small", pitch=1.12, length=0.04, low=900)),
        (0.150, 0.80, take("iron_mid", start=0.01, length=0.35, high=900)),
        (0.150, 0.80, take("button_big", length=0.25)),
        (0.155, 0.65, take("iron_ring", start=0.04, length=0.45, low=500)),
        (0.300, 0.40, take("button_big2", pitch=1.3, length=0.15, low=300)),
        (0.300, 0.85, take("iron_ring", start=0.04, length=0.34, pitch=1.335, low=500)),
    ),
    # A locked door: the handle rattles against the bolt and nothing opens. The second knock is lower.
    "Failure": mix(
        0.42,
        1.6,
        (0.000, 1.00, take("locked_handle", start=0.16, length=0.12)),
        (0.000, 0.40, take("switch_sharp", low=2000)),
        (0.000, 0.60, take("plate_heavy", length=0.1, high=250)),
        (0.140, 1.00, take("locked_handle", start=0.16, length=0.22, pitch=0.82)),
        (0.140, 0.35, take("switch_sharp", pitch=0.8, low=2000)),
        (0.140, 0.80, take("plate_heavy", length=0.2, pitch=0.8, high=250)),
    ),
}

if __name__ == "__main__":
    for name, wave in SOUNDS.items():
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-",
             "-c:a", "libvorbis", "-q:a", "7", HERE / f"{name}.ogg"],
            input=wave.astype(np.float32).tobytes(),
            check=True,
        )
        print(f"{name}: {len(wave) / RATE:.2f} s")
