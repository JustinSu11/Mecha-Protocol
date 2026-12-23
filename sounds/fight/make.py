"""Mixes the railgun, the machine gun and the hit on metal that Justin picked on 2026-12-22, for uploading to Roblox.

The recordings are from the free Sonniss GameAudioGDC bundles. Their license lets a game use them, also a paid one, and needs
no credit, but nobody may pass them on as sounds. This repo is public, so neither the recordings nor the mixes are in it.

Run `python3 sounds/fight/make.py <folder>` (needs numpy, scipy and ffmpeg). It downloads the recordings into the folder and
writes <name>.ogg next to them. The cannon is not here: the game plays it from the Creator Store, layer by layer, as
src/shared/FightSound.luau says.
"""
import pathlib
import subprocess
import sys
import urllib.request

import numpy as np

RATE = 48000
PEAK = 0.89
BUNDLES = "https://ftpmirror.your.org/pub/misc/"
RECORDINGS = {
    "breaker": "sonniss2018/individual/UberDuo%20-%20The%20Cabin%20Audio%20Playset/Switch%2CElectricalPanelBreaker%2COn.wav",
    "zap": "sonniss2016/individual/Digital%20Rain%20Lab%20-%20Lethal%20Energies/CK_Blaster_Shot-226.wav",
    "surge": "sonniss2018/individual/Gamemaster%20Audio%20-%20Magic%20and%20Spell%20Sounds/electric_surge_blast_04.wav",
    "magnet": "sonniss2019/individual/PMSFX%20-%20Obscure%20Frequencies/Electro_Magnetic_One_Shots_61.wav",
    "low_hit": "sonniss2019/individual/344%20Audio%20-%20Low%20Frequency%20Elements/Explosive%20Hit%2010%20Filtered%2C%20Low%20End.wav",
    "arcs": "sonniss2018/individual/Hear%20and%20Now%20Sound%20-%20High%20Voltage%20Electricity%20-%20The%20Essential%20Collection/Arc%20Weld%20Electrical%20Sparks%203.wav",
    "hum": "sonniss2017/individual/SoundMorph%20-%20ENERGY/Energy%20-%20electric_fuse-08.wav",
    "autocannon": "sonniss2016/individual/Fascinated%20Sound%20-%20The%20Gun%20Locker%20SFX%20Pack/Automatic%20Cannon%20-%20MK44%20-%2003%20-%20Single%20Shot%20with%20Report%2003.wav",
    "barrett": "sonniss2016/individual/Pole%20Position%20Production%20-%20Barrett%20M98B%20.338%20Lapua/Barrett_M98B_.338_Lapua_on_gun_DPA4062_clean_Single_shots_x_17.wav",
    "sheet_metal": "sonniss2019/individual/Sound%20Spark%20LLC%20%D4%C7%F4%20Metal%20Hits%2C%20Scrapes%20and%20Squeaks/Metal_Sheets_Sledgehammer_Hit_02.wav",
    "bolt": "sonniss2017/individual/SoundMorph%20-%20MECHANISM/Mechanism%20-%20Source%20-%20Metallic%20Auto%20Gun.wav",
    "plate": "sonniss2017/individual/SoundBits%20-%20The%20Blacksmith/Metal_Plate_Hit_02_06.wav",
    "thump": "sonniss2017/individual/Double%20Trouble%20Audio%20-%20Medieval%20Armor%20and%20Impacts/Plate_Impact_Hard_02.wav",
    "bullet": "sonniss2017/individual/Gamemaster%20Audio%20-%20%20Bullet%20Impact%20Sounds/bullet_impact_metal_heavy_08.wav",
    "plate_ring": "sonniss/individual/Coll%20Anderson%20-%20Metal%20Plate/EFX%20SD%20Metal%20plate%20bang%2001%20B.M.wav",
    "shield": "sonniss2019/individual/2496SoundEffects%20-%20Super%20Heroes%20Sound%20Design/The%20Captain%27s%20Shield%20Metal%20Hit%205.wav",
}


def load(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def filtered(wave, low, high):
    pitches = np.fft.rfftfreq(len(wave) * 2, 1 / RATE)
    keep = np.ones_like(pitches)
    if high:
        keep /= np.sqrt(1 + (pitches / high) ** 8)
    if low:
        keep *= np.sqrt(1 - 1 / (1 + (pitches / low) ** 8))
    return np.fft.irfft(np.fft.rfft(wave, len(wave) * 2) * keep, len(wave) * 2)[: len(wave)]


def take(name, start=None, length=None, speed=1.0, low=0, high=0, hold=None, fade=None, attack=0.001):
    """A piece of a recording, as loud as it gets. It dies away after `hold` seconds. Without `start`, it starts where the
    recording gets loud."""
    wave = load(FOLDER / f"{name}.wav")
    if start is None:
        start = max(0, np.argmax(np.abs(wave) > 0.1 * np.abs(wave).max()) / RATE - 0.002)
    wave = wave[int(round(start * RATE)) :]
    if length:
        wave = wave[: int(length * speed * RATE)]
    wave = np.interp(np.arange(0, len(wave) - 1, speed), np.arange(len(wave)), wave)
    if low or high:
        wave = filtered(wave, low, high)
    wave = wave / np.abs(wave).max()
    seconds = np.arange(len(wave)) / RATE
    wave *= np.minimum(1, seconds / attack)
    if hold is not None:
        wave *= np.exp(-np.maximum(0, seconds - hold) / fade)
    end = min(len(wave), RATE // 100)
    wave[-end:] *= np.linspace(1, 0, end)
    return wave


def mix(name, length, drive, *layers):
    """Layers are (seconds, loudness in dB, wave). Drive pushes them together until they sound like one thing."""
    out = np.zeros(int(length * RATE))
    for at, loudness, wave in layers:
        first = int(at * RATE)
        wave = wave[: len(out) - first]
        out[first : first + len(wave)] += wave * 10 ** (loudness / 20)
    out = np.tanh(out / np.abs(out).max() * drive)
    end = RATE // 20
    out[-end:] *= np.linspace(1, 0, end) ** 2
    out *= PEAK / np.abs(out).max()
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
        + ["-c:a", "libvorbis", "-q:a", "6", FOLDER / f"{name}.ogg"],
        input=out.astype(np.float32).tobytes(),
        check=True,
    )


FOLDER = pathlib.Path(sys.argv[1])
FOLDER.mkdir(parents=True, exist_ok=True)
for name, address in RECORDINGS.items():
    if not (FOLDER / f"{name}.wav").exists():
        urllib.request.urlretrieve(BUNDLES + address, FOLDER / f"{name}.wav")

mix(
    "Railgun",
    1.9,
    1.4,
    (0, 0, take("breaker")),
    (0, 0, take("zap", speed=0.72, hold=0.22, fade=0.12)),
    (0.004, -6, take("surge", 0.2, low=350, hold=0.12, fade=0.12)),
    (0.002, -6, take("magnet", speed=0.8, low=60)),
    (0, -7, take("low_hit", hold=0.15, fade=0.12)),
    (0.02, -4, take("arcs", 0.42, 1.5, low=700, hold=0.35, fade=0.25, attack=0.01)),
    (0.08, -9, take("hum", low=80, high=2500, hold=0.2, fade=0.45, attack=0.02)),
)
# Four different shots, because a machine gun fires 6.7 times a second.
SHOTS = [(3.05, 0.21, 1, 1), (11.04, 1.18, 0.95, 0.97), (23.04, 2.64, 1.05, 1.03), (35.04, 5.39, 0.98, 0.985)]
for index, (thump, bolt, pitch, vary) in enumerate(SHOTS):
    mix(
        f"MachineGun{index + 1}",
        0.34,
        1.6,
        (0, 0, take("autocannon", 0.312, 0.16, speed=pitch, hold=0.03, fade=0.04)),
        (0, -3, take("barrett", thump, 0.25, speed=0.75 * vary, high=220, hold=0.045, fade=0.035)),
        (0.003, -3, take("sheet_metal", speed=1.3 * vary, low=350, high=5000, hold=0.03, fade=0.04)),
        (0.03, -10, take("bolt", bolt, 0.07, low=1200, hold=0.02, fade=0.025)),
        (0.05, -14, take("autocannon", 0.5, 0.3, low=200, hold=0.04, fade=0.05, attack=0.02)),
    )
mix(
    "Hit",
    0.7,
    1.5,
    (0, -3, take("plate", low=70, hold=0.05, fade=0.05)),
    (0, -2, take("sheet_metal", hold=0.08, fade=0.08)),
    (0, -6, take("thump", high=200, hold=0.05, fade=0.04)),
    (0, -1, take("bullet", 0.06, low=900, hold=0.05, fade=0.07)),
    (0.001, -1, take("plate_ring", 0.308, speed=1.1, low=300, high=6000, hold=0.05, fade=0.11)),
    (0.002, -8, take("shield", 0.5, low=400, hold=0.05, fade=0.12)),
)
