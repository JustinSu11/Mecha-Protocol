"""Heart of the Mountain: the Colossus repair beam. A geode split in two: crystals grow out of the back, and the heart sits in front."""

import math

from mathutils import Vector

from kit.blend import FLAT, spot
from kit.kit import Part
from kit.mender import coil, crystal, fork, lump
from kit.seeker import base

GRADE = "Colossus"
GLOW = "#ff3d7f"
#         blue rock, white quartz, amethyst, black iron, pale crystal
COLORS = ("#586272", "#d5cfc8", "#71509b", "#1a1a1e", "#a98bd0")


def build():
    p = Part("ColossusRepairBeam", (8, 20, 8), seed=803)
    base(p, high=3.3, back=-6.0)
    with p.group("Coil"):
        coil(p, "Hardware", 4.2, 6.3, 2.3, 3)
    with p.group("Collar of rock"):
        lump(p, "Primary", [(3.9, 2.6), (4.4, 3.5), (5.3, 3.75), (6.0, 3.2), (6.3, 2.5)], 11, 0.16)
    with p.group("Three crystal prongs"):
        fork(p, "Accent", "Primary", 6.4, 2.3, 0.95, 0.62, 9.7)
        for i in range(3):
            a = math.tau * i / 3 + math.pi / 2
            for da, long, r in ((0.35, 1.7, 0.34), (-0.38, 1.3, 0.3)):
                crystal(p, "Accent", spot(a + da, 2.2, 6.5), spot(a + da * 1.2, 2.9, 6.5 + long), r)
    with p.group("The heart, a glowing crystal"):
        p.turned("Glow", (0, 6.6, 0), (0, 9.6, 0), [(0, 0.5), (0.3, 1.15), (0.6, 1.15), (1, 0.05)], 6)
        for i in range(4):
            a = math.tau * i / 4 + 0.3
            crystal(p, "Glow", spot(a, 0.4, 6.8), spot(a, 1.35, 8.3), 0.36)
    with p.group("Broken shell of the geode"):
        n = 13
        turns = [p.random.uniform(-0.1, 0.1) for _ in range(n)]

        def ring(y, r, rough, uneven=0.0):
            return [tuple(spot(math.tau * i / n + turns[i], r * (1 - p.random.uniform(0, rough)), y + p.random.uniform(-uneven, uneven))) for i in range(n)]

        p.loft("Primary", FLAT, [ring(-4.2, 2.2, 0.1), ring(-4.8, 3.3, 0.1), ring(-6.4, 3.95, 0.08), ring(-8.0, 3.8, 0.08), ring(-8.7, 3.5, 0.05, 0.25), ring(-8.6, 2.9, 0.05), ring(-7.2, 2.6, 0.05)][::-1])
    with p.group("Rim of white quartz"):
        for i in range(26):
            a = math.tau * i / 26 + p.random.uniform(-0.05, 0.05)
            r = 3.1 + p.random.uniform(-0.12, 0.12)
            crystal(p, "Secondary", spot(a, r, -8.1), spot(a, r - 0.35, -9.15 - p.random.uniform(0, 0.35)), 0.42, 6)
    with p.group("Crystals inside"):
        p.turned("Accent", (0, -7.0, 0), (0, -7.6, 0), [(0, 2.9), (1, 2.6)], 13)
        for r, count, long in ((0.0, 1, 2.4), (0.95, 6, 2.0), (1.85, 11, 1.5), (2.45, 13, 1.2)):
            for i in range(count):
                a = math.tau * i / count + p.random.uniform(-0.15, 0.15)
                root = spot(a, r, -7.2)
                tip = spot(a, r * 0.72 + 0.05, -7.4 - long * p.random.uniform(0.8, 1.08))
                crystal(p, ("Accent", "Detail", "Accent", "Glow")[(i + int(r)) % 4] if count > 1 else "Glow", root, tip, 0.44 if r else 0.62)
    with p.group("Quartz vein over the roof"):
        p.bent("Secondary", [(-0.9, -4.2, 3.3), (-0.3, -2.0, 3.32), (-0.6, 0.0, 3.32), (0.4, 1.8, 3.32), (0.2, 3.4, 3.3)], [0.5, 0.3, 0.55, 0.3, 0.6], 0.22, (1, 0, 0), 0.05)
        for x, y, h, r in ((-0.6, -0.1, 0.62, 0.3), (-0.15, 0.35, 0.45, 0.22), (0.3, 2.9, 0.6, 0.3), (0.7, 2.5, 0.42, 0.22), (-1.0, -3.4, 0.5, 0.26)):
            crystal(p, "Accent", (x, y, 3.2), Vector((x + 0.12, y - 0.1, 3.3 + h)), r)
    return p
