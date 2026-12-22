"""Long Shadow: the Colossus seeker. A giant sundial: the barrel is the pointer inside a stone half ring, and a blade stands on the
dial at the back."""

import math

from mathutils import Vector

from kit.blend import scars, spot
from kit.kit import Part, box
from kit.seeker import antenna, barrel, base, block
from kit.weapon import SIDES, cross, right, top

GRADE = "Colossus"
GLOW = "#ffb347"
#         pale limestone, blue slate, bronze, black, green copper
COLORS = ("#b5a98f", "#566169", "#93703a", "#1a1a1c", "#6d9484")
DIAL = -6.85


def build():
    p = Part("ColossusSeeker", (8, 20, 8), seed=802)
    base(p, high=3.2)
    with p.group("Long barrel with a lit edge"):
        barrel(p, "Hardware", [(4.3, 1.1), (5.0, 1.1), (5.3, 0.7), (8.9, 0.62), (9.0, 0.82), (9.8, 0.82), (10, 0.7)], 0.38)
        for _, s in SIDES:
            p.bent("Glow", [(s * 0.66, 5.3, 0), (s * 0.63, 7.0, 0), (s * 0.6, 8.9, 0)], [0.4, 0.28, 0.14], 0.16, (0, 0, 1), 0.03)
    with p.group("Half ring of stone"):
        arc = [math.radians(d) for d in range(158, 383, 9)]
        p.bent("Primary", [spot(a, 3.45, 7.0) for a in arc], [3.2] * len(arc), 0.55, (0, 1, 0), 0.12)
    with p.group("Bronze edges with hour marks"):
        for y in (5.5, 8.5):
            p.bent("Accent", [spot(a, 3.6, y) for a in arc], [0.45] * len(arc), 0.7, (0, 1, 0), 0.08)
        for k in range(13):
            a = math.radians(180 + k * 15)
            long = 1.15 if k % 3 == 0 else 0.6
            p.turned("Hardware", spot(a, 3.16, 7.0 - long), spot(a, 3.16, 7.0 + long), [(0, 0.09), (0.1, 0.14), (0.9, 0.14), (1, 0.09)], 6)
    with p.group("Three arms that hold the ring"):
        for d in (200, 270, 340):
            a = math.radians(d)
            p.horn("Secondary", [spot(a, 1.0, 4.6), spot(a, 2.4, 5.0), spot(a, 3.4, 6.0)], [0.62, 0.55, 0.42], 6)
    with p.group("Antenna"):
        antenna(p, "Accent", "Accent", 9.6)
    with p.group("Stone foot in three courses"):
        for k, (z0, z1, w) in enumerate(((-3.7, -2.0, 3.6), (-2.0, -0.2, 3.2), (-0.2, 1.7, 3.45))):
            block(p, "Secondary" if k == 1 else "Primary", -9.9 + k * 0.15, -4.35, w, z0 + 0.05, z1, 0.3, 0.25)
        for _, s in SIDES:
            scars(p, right(s * 3.6, -7.0, -2.85) if s > 0 else right(-3.6, -7.0, -2.85), 1.6, 0.4, 4, "Secondary")
    with p.group("Round dial"):
        p.turned("Primary", (0, DIAL, 1.6), (0, DIAL, 2.35), [(0, 2.7), (0.3, 3.02), (0.8, 3.02), (1, 2.85)], 32)
        ring = [(math.cos(math.tau * i / 32) * 2.75, math.sin(math.tau * i / 32) * 2.75) for i in range(32)]
        p.band("Accent", top(2.3, DIAL), ring, 0, 0.35, 0, 0.16)
        for k in range(11):
            a = math.radians(-60 - 30 + k * 30)
            d = Vector((math.cos(a), math.sin(a), 0))
            c = Vector((0, DIAL, 2.38))
            p.turned("Hardware", c + d * 1.5, c + d * 2.3, [(0, 0.1), (1, 0.14)], 6)
    with p.group("Bronze blade with a glowing edge"):
        p.slab("Accent", right(-0.22), [(-9.1, 2.3), (-4.75, 2.3), (-4.75, 3.85), (-5.2, 3.85)], 0.44, 0.06, both=True)
        p.turned("Glow", (0, -8.9, 2.42), (0, -5.1, 3.82), [(0, 0.12), (0.5, 0.17), (1, 0.12)], 8)
    with p.group("Copper that ran down the stone"):
        for x, w, z in ((-2.2, 0.5, 0.2), (-1.3, 0.3, 0.8), (0.9, 0.42, -0.6), (1.9, 0.3, 0.5)):
            p.bent("Detail", [(x, -9.55, 1.6), (x + 0.05, -9.66, z + 0.5), (x, -9.72, z - 0.4)], [w, w * 1.1, w * 0.4], 0.3, (1, 0, 0), 0.04)
    with p.group("Black core with the light strip"):
        p.slab("Hardware", cross(4.9), box(-1.7, -1.7, 1.7, 1.9, 0.6), 0.8, 0.15, both=True)
    return p
