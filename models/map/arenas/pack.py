"""Hands a map's ground to arena_export.py: python3 pack.py <map>

Reads what land.py wrote and writes <map>/land.npz and <map>/looks.json, then the modules for Studio into <map>/studio/.
"""

import json
import sys

import folders
import numpy as np

import arena_export
from looks import DARKER, LOOKS, mixed, rgb

# What the ground of each map is made of in Roblox: its main ground, and its second one.
MAIN = {"glacier": "Snow", "fairground": "LeafyGrass", "watch_hill": "LeafyGrass"}
SECOND = {"salt": "Limestone", "ice": "Glacier", "water": "Pavement", "lava": "CrackedLava", "acid": "Pavement"}
# How much of the patches' color is in them. They are larger in the game than in the pictures, so at full strength the ground
# would be blotchy. In the Old Fairground they are grass between the lavender, which has to stay green.
PATCH = {"fairground": 0.75}
# How high water and acid stand, on the map of 6,400 studs. The lava in the middle of its crater is level at this height.
POOL = {"fairground": -8, "slag_works": -11}
LAVA, CRATER = -70, 700


def looks(name):
    look = LOOKS[name]
    low, high = look["rock"][:2]
    kinds = [
        (MAIN.get(name, "Sand"), look["ground"][0], DARKER),
        ("Ground", mixed(look["ground"][0], look["patch"], PATCH.get(name, 0.45)), DARKER),
        ("Mud", look["road"][0], DARKER),
        ("Salt", look["road"][2], DARKER),
        ("Rock", mixed(low, high, 0.7), DARKER),
        ("Slate", mixed(low, high, 0.4), DARKER),
        ("Basalt", high, DARKER),
    ]
    out = {}
    if look["second"]:
        kind, color, _, glow = look["second"]
        kinds.append((SECOND[kind], glow or color, 1 if glow else DARKER))
        if name in POOL:
            out["pool"] = {"height": POOL[name], "color": [int(v) for v in rgb(color, 0.8)]}
    out["kinds"] = [(material, [round(v) for v in rgb(code, much, material)]) for material, code, much in kinds]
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
        sites=ground["sites"],
        **({"second": second} if second.any() else {}),
    )
    with open(run + "looks.json", "w") as file:
        json.dump(looks(name), file, indent=1)
    arena_export.main(run + "land.npz", run + "studio", run + "looks.json")


if __name__ == "__main__":
    main(sys.argv[1])
