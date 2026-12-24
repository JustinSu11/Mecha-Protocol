"""Hands a map's ground to arena_export.py: python3 pack.py <map>

Reads what land.py wrote and writes <map>/land.npz and <map>/looks.json, then the modules for Studio into <map>/studio/.
"""

import json
import sys

import folders
import numpy as np

import arena_export
from looks import LOOKS

# The bright skies in Roblox make every color a good deal lighter, so the ground is this much darker than in the pictures. It is
# what the first arena needed: its sand is (120, 85, 55) in the game and (201, 138, 85) in its pictures.
DARKER = 0.6
# What the ground of each map is made of in Roblox: its main ground, and its second one.
MAIN = {"glacier": "Snow", "fairground": "LeafyGrass", "watch_hill": "LeafyGrass"}
SECOND = {"salt": "Limestone", "ice": "Glacier", "water": "Pavement", "lava": "CrackedLava", "acid": "Pavement"}
# How high water and acid stand, on the map of 6,400 studs. The lava in the middle of its crater is level at this height.
POOL = {"fairground": -8, "slag_works": -11}
LAVA, CRATER = -70, 700


def rgb(code, much=DARKER):
    return np.array([int(code[i : i + 2], 16) for i in (1, 3, 5)]) * much


def looks(name):
    look = LOOKS[name]
    low, high = rgb(look["rock"][0]), rgb(look["rock"][1])
    kinds = [
        (MAIN.get(name, "Sand"), rgb(look["ground"][0])),
        ("Ground", rgb(look["patch"])),
        ("Mud", rgb(look["road"][0])),
        ("Salt", rgb(look["road"][2])),
        ("Rock", low + (high - low) * 0.7),
        ("Slate", low + (high - low) * 0.4),
        ("Basalt", high),
    ]
    out = {}
    if look["second"]:
        kind, color, _, glow = look["second"]
        kinds.append((SECOND[kind], rgb(glow or color, 1 if glow else DARKER)))
        if name in POOL:
            out["pool"] = {"height": POOL[name], "color": [int(v) for v in rgb(color, 0.8)]}
    out["kinds"] = [(material, [int(round(v)) for v in color]) for material, color in kinds]
    return out


def main(name):
    run = folders.run(name)
    ground = np.load(run + "ground.npz")
    height, second = ground["h"].astype(float), ground["look"] > 0
    if name == "caldera":
        axis = np.linspace(-3200, 3200, len(height))
        crater = np.hypot(axis[None, :], axis[:, None]) < CRATER
        height = np.where(second & crater, np.maximum(height, LAVA), height)
    from land import SIDE
    from importlib import import_module

    roads = []
    lines = np.load(run + "lines.npy", allow_pickle=True)
    for number, ((half, _), line) in enumerate(zip(import_module(f"specs.{name}").ROADS, lines)):
        roads.append(np.c_[line[:, :2], np.full(len(line), number), np.full(len(line), half <= SIDE)])
    np.savez(
        run + "land.npz",
        h=height,
        slope=ground["slope"],
        roads=np.concatenate(roads).astype(float),
        pads=np.load(run + "pads.npy"),
        sites=ground["sites"][:, :3],
        **({"second": second} if second.any() else {}),
    )
    with open(run + "looks.json", "w") as file:
        json.dump(looks(name), file, indent=1)
    arena_export.main(run + "land.npz", run + "studio", run + "looks.json")


if __name__ == "__main__":
    main(sys.argv[1])
