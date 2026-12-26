"""The Needle's Eye: a rock arch eight mechs high over the last harbor of a sea that dried up. A mech has walked right through
the harbor. The arch follows Etretat in France with its needle, https://en.wikipedia.org/wiki/%C3%89tretat, and is as high as
Shipton's Arch in China, 1,200 feet: https://geology.utah.gov/map-pub/survey-notes/what-is-the-biggest-natural-arch-in-the-world/"""

import math

import numpy as np
from nature import Landmark, Rock
from small import *

# Pale warm chalk like at Etretat, so the arch is the only light rock on the map. Beds of ochre run through it, and the salt
# of the lost sea crusts its foot ("salt": None is the map's second ground).
KINDS = {"rock": dict(code="#eabb8c"), "snow": dict(code="#cf8a62"), "salt": None}


def arch(w):
    r = Rock((-350, -160, -40), (430, 160, 380), 3.0, seed=11)
    # The thick foot, the span and the thin foot, then the needle beside it.
    r.limb([(-215, 10, -60, 118), (-222, 6, 120, 100), (-205, 0, 230, 86), (-178, 0, 300, 56)], 30, 0.9)
    r.limb([(-200, 0, 235, 78), (-110, -4, 292, 50), (-20, -8, 306, 40), (66, -6, 286, 38), (132, 0, 226, 38), (166, 4, 140, 42), (182, 6, 40, 52), (192, 8, -60, 84)], 34, 1.25)
    r.limb([(352, 40, -60, 78), (346, 38, 40, 46), (338, 34, 130, 33), (330, 30, 196, 21), (326, 28, 232, 7)], 20, 1.1)
    r.warp(150, 24)
    r.joints(52, 13)
    # Stumps of ledges that broke off, and bites out of the span where blocks came down.
    for x, y, z, far, size in ((-290, -40, 92, -30, 30), (-262, 30, 190, -24, 22), (236, -20, 84, 26, 24), (60, 40, 300, 22, 19)):
        r.limb([(x - far, y, z, size), (x + far, y, z + 6, size * 0.55)], 10, 1.1)
    for x, y, z, size in ((-128, -52, 340, 34), (30, 40, 344, 28), (-268, -86, 140, 30), (212, -56, 150, 24)):
        r.cut(np.sqrt((r.x - x) ** 2 + (r.y - y) ** 2 + (r.z - z) ** 2) - size, 4)
    r.layers((10, 34), 8.5)
    r.veins(95, 0.03, 11, 0.22)  # upright cracks that wander and end
    r.wear(((90, 9.0), (30, 3.0), (11, 1.2)))
    w.stone(r, most=52000)
    # A bed is a skin a little proud of the rock between two heights, which waver.
    height = r.z + (r.noise.rough(r.x / 130, r.y / 130, r.z * 0, 2) - 0.5) * 26 + r.x * 0.03
    for kind, out, beds, most in (("snow", 2.0, ((68, 17), (158, 11), (252, 12)), 16000), ("salt", 3.0, ((-18, 44),), 8000)):
        skin = Rock((-350, -160, -40), (430, 160, 380), 3.0, seed=12)
        band = np.minimum.reduce([np.abs(height - middle) - half for middle, half in beds])
        skin.d = np.maximum(r.d - out, band).astype(np.float32)
        w.stone(skin, kind, most, 0)
    fallen(w)


def fallen(w):
    """Blocks that came off the arch and lie at its feet."""
    pick = np.random.default_rng(17)
    for heap, spots in enumerate(
        (((-385, 50, 30), (-362, 98, 19), (-405, 4, 16)), ((280, 120, 24), (316, 140, 15)), ((452, -10, 22), (478, 26, 14)))
    ):
        low, high = np.min(spots, 0)[:2] - 60, np.max(spots, 0)[:2] + 60
        ground = w.ground_at(float(spots[0][0]), float(spots[0][1]))
        r = Rock((low[0], low[1], ground - 40), (high[0], high[1], ground + 80), 2.5, seed=20 + heap)
        for x, y, size in spots:
            z = w.ground_at(x, y) + size * 0.25
            way = pick.uniform(0, math.tau)
            dx, dy = math.cos(way) * size * 0.6, math.sin(way) * size * 0.6
            r.limb([(x - dx, y - dy, z, size * 0.8), (x + dx, y + dy, z + size * 0.3, size * 0.62)], 3, 0.85)
            for _ in range(5):  # broken faces, or it looks like a potato
                n = pick.normal(size=3)
                n /= np.linalg.norm(n)
                px, py, pz = r.x - x, r.y - y, r.z - z
                flat = size * 0.55 - (px * n[0] + py * n[1] + pz * n[2])
                r.cut(np.maximum(flat, np.sqrt(px**2 + py**2 + pz**2) - size * 1.7), 2)
        r.warp(60, 8)
        r.layers((8, 18), 3.0, (0.3, 0.2))
        r.wear(((34, 3.0), (12, 1.2)))
        w.stone(r, most=3000, solid=14.0)


def harbor(w):
    pick = w.random
    # A street of houses. The mech came through its middle.
    for k in range(9):
        x, y = -152 + k * 19, -214 - k * 3 + (k % 2) * 3
        f = w.at(x, y, -9 + pick.uniform(-4, 4), 14)
        w.put(pick.choice(("house", "cottage", "shop")), f @ FLAT if k in (2, 3, 6) else f, ("red", "slate", "teal")[k % 3])
    for k in range(6):
        x, y = -150 + k * 22, -240 - k * 3
        f = w.at(x, y, -8, 5)
        w.put(("truck", "van", "dumper")[k % 3], f @ FLAT if k in (1, 4) else f, ("ochre", "teal", "red")[k % 3])
    # The pier, with boats that lie on the dry ground on both sides.
    for k in range(8):
        f = w.at(74, -196, 62, 6) @ move(k * 8 - 28)
        w.put("pier", f @ FLAT if k == 4 else f, "bone")
    for x, y, t, name, paint, heel in ((44, -170, 80, "boat", "teal", 14), (62, -146, 50, "boat", "red", -16), (104, -226, 74, "tug", "sage", 12), (122, -196, 40, "boat", "ochre", -13), (136, -170, 95, "tug", "teal", 15)):
        w.put(name, w.at(x, y, t, 5) @ turn(heel, "X") @ move(0, 0, -0.4), paint)
    # Two freighters: one stepped on in the middle, one still whole.
    coaster(w, w.at(-6, -112, 14, 20), "teal", True)
    coaster(w, w.at(96, 74, 116, 16) @ turn(7, "X") @ move(0, 0, -0.8), "red")
    w.put("quay_crane", w.at(40, -218, 20, 6), "ochre")
    w.put("quay_crane", w.at(140, -236, 130, 6) @ move(0, 0, 3.4) @ turn(90, "X"), "ochre")
    for i, (x, y, t) in enumerate(((-64, -160, 10), (-52, -150, 34), (-70, -146, 80), (150, -210, 15), (158, -198, 70), (10, -240, 5))):
        w.put("box", w.at(x, y, t, 6), ("ochre", "teal", "red", "bone")[i % 4])
    w.put("bent_mast", w.at(-92, -176, 200, 2), "red")
    crates(w, w.at(24, -196, 0, 3), 12, 9)
    crates(w, w.at(-30, -188, 0, 3), 12, 10)
    w.tracks([(-150, -330, 0), (-96, -214, 0), (-6, -112, 0), (30, 10, 0), (40, 230, 0)], 20, 11)
    w.tracks([(210, -300, 0), (150, -236, 0), (72, -196, 0), (-36, -232, 0), (-90, -300, 0)], 20, 11)


def quay(w):
    """A slab of the harbor's quay, 8 by 6 meters, with the seam to the next one. It goes far into the ground, so no gap shows
    where the ground falls."""
    w.box("paving", "slab", (7.9, 5.9, 1.9), move(0, 0, -0.6), cut=0.22, bare="b")


def quay_edge(w):
    """The wall of the quay toward the water that is gone: a lip of dark stone with two posts that the boats were tied to."""
    w.box("slate", "calm", (7.9, 1.3, 2.4), move(0, 0, -0.55), (1.0, 0.8), cut=0.28, bare="b")
    for x in (-2.4, 2.4):
        w.box("slate", "steel", (0.55, 0.55, 0.7), move(x, 0, 0.95), (0.8, 0.8), cut=0.12, bare="b")
        w.box("ochre", "steel", (0.8, 0.8, 0.25), move(x, 0, 1.42), (0.75, 0.75), cut=0.08, bare="b")


own(quay, quay_edge)


def landmark():
    w = Landmark("NeedlesEye", "dry_dock", 11)
    arch(w)
    harbor(w)
    return w
