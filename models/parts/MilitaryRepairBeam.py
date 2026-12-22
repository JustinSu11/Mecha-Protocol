"""Field Medic: the Military repair beam. A syringe as thick as a leg holds the serum, and the medic's canvas bag hangs behind it."""

import math

from kit.blend import FLAT, scars, spot
from kit.kit import Part, box
from kit.mender import ingot
from kit.seeker import base, block
from kit.weapon import collar, cross, left, right, top

GRADE = "Military"
GLOW = "#ffd257"
#         olive canvas, white enamel, tan webbing, black rubber, steel
COLORS = ("#68694a", "#d2cfc0", "#a68e5c", "#1b1c1b", "#9a9e9d")


def build():
    p = Part("MilitaryRepairBeam", (8, 20, 8), seed=503)
    base(p, scratch="Detail", back=-7.0)
    with p.group("White end caps"):
        p.turned("Secondary", (0, 4.3, 0), (0, 5.2, 0), [(0, 2.4), (0.25, 3.35), (0.8, 3.35), (1, 3.1)], 36)
        p.turned("Secondary", (0, 7.9, 0), (0, 9.1, 0), [(0, 3.1), (0.12, 3.35), (0.45, 3.35), (0.6, 2.4), (1, 1.3)], 36)
        scars(p, right(3.32, 4.8, 0), 0.2, 0.7, 3, "Detail")
    with p.group("Serum in the glass"):
        p.turned("Glow", (0, 5.9, 0), (0, 8.0, 0), [(0, 2.7), (1, 2.7)], 36)
    with p.group("Black piston"):
        p.turned("Hardware", (0, 5.0, 0), (0, 5.95, 0), [(0, 2.6), (0.15, 2.82), (0.4, 2.82), (0.45, 2.6), (0.6, 2.6), (0.65, 2.82), (0.9, 2.82), (1, 2.5)], 36)
    with p.group("Marks on the glass"):
        for i in range(4):
            start = math.tau * i / 4 + 0.32
            for k in range(5):
                y, wide = 6.2 + k * 0.38, 0.95 if k % 2 == 0 else 0.5
                p.bent("Hardware", [spot(start + wide * t / 4, 2.72, y) for t in range(5)], [0.12] * 5, 0.12, (0, 1, 0), 0.02)
    with p.group("Four steel rods"):
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            p.turned("Hardware", spot(a, 3.05, 4.9), spot(a, 3.05, 8.4), [(0, 0.24), (1, 0.24)], 10)
            p.turned("Detail", spot(a, 3.05, 8.4), spot(a, 3.05, 8.75), [(0, 0.38), (0.6, 0.38), (1, 0.26)], 6)
    with p.group("Closed tip"):
        p.turned("Hardware", (0, 9.0, 0), (0, 10, 0), [(0, 1.35), (0.25, 1.35), (0.3, 0.95), (0.6, 0.85), (0.75, 1.0), (1, 0.55)], 20)
        collar(p, "Accent", 9.05, 9.25, 1.33, 1.33, 0.12, sides=20, chamfer=0.04)
    with p.group("Medic's bag"):
        ingot(p, "Primary", [(-9.3, 2.8, -2.7, 2.3), (-8.9, 3.2, -3.1, 2.7), (-5.2, 3.25, -3.2, 2.8), (-4.6, 2.9, -2.8, 2.5)], 0.9)
        p.slab("Primary", top(2.72, -6.95), box(-3.25, -2.15, 3.25, 2.15, 0.7), 0.55, 0.2)
        p.slab("Primary", cross(-9.3), [(-2.9, 2.8), (-2.9, 0.9), (-1.6, -0.3), (1.6, -0.3), (2.9, 0.9), (2.9, 2.8)], 0.45, 0.15)
        scars(p, top(3.28, -6.4), 2.2, 1.0, 4, "Accent")
    with p.group("Two straps with buckles"):
        for x in (-1.7, 1.7):
            p.bent("Accent", [(x, -4.7, 3.42), (x, -8.6, 3.42), (x, -9.7, 3.0), (x, -9.86, 1.0), (x, -9.8, -1.4)], [0.75] * 5, 0.2, (1, 0, 0), 0.05)
            p.slab("Detail", cross(-9.72, x, 0.0), box(-0.6, -0.45, 0.6, 0.45, 0.12), 0.26, 0.04)
        block(p, "Accent", -8.0, -6.0, 0.35, 3.2, 3.9, 0.12, 0.1)
    with p.group("Round badge with a heart"):
        disc = [(math.cos(math.tau * i / 24) * 1.2, -6.95 + math.sin(math.tau * i / 24) * 1.2) for i in range(24)]
        heart = [(0, -0.8), (0.75, 0.0), (0.72, 0.45), (0.36, 0.6), (0, 0.3), (-0.36, 0.6), (-0.72, 0.45), (-0.75, 0.0)]
        for x in (0,):
            p.slab("Secondary", cross(-9.62, x, 0.95), [(a * 0.9, b + 6.95) for a, b in disc], 0.3, 0.04)
            p.slab("Hardware", cross(-9.86, x, 0.98), heart, 0.12, 0.02)
    with p.group("Two canteens"):
        for place, s in ((right(3.0, -6.6, -0.7), 1), (left(-3.0, -6.6, -0.7), -1)):
            p.slab("Primary", place, [(math.cos(math.tau * i / 20) * 1.75, math.sin(math.tau * i / 20) * 1.95) for i in range(20)], 0.95, 0.35)
            p.slab("Accent", place, box(-0.35, -2.0, 0.35, 2.0), 0.99, 0.05)
            p.turned("Hardware", (s * 3.45, -6.6, 1.1), (s * 3.45, -6.6, 1.95), [(0, 0.45), (0.3, 0.45), (0.4, 0.55), (0.9, 0.55), (1, 0.45)], 14)
    with p.group("Drip hose"):
        p.hose([(1.0, -4.8, 3.3), (0.95, -2.5, 3.7), (0.9, 1.5, 3.65), (1.0, 3.9, 3.4), (1.2, 4.7, 2.8)], 0.22, "Hardware")
    with p.group("Black core with the light strip"):
        p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(-2.2, -2.2, 2.2, 2.2, 0.8)] for y in (4.0, 4.6)])
    return p
