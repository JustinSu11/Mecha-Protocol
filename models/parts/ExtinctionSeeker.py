"""Carrion Swarm: the Extinction seeker. A paper wasps' nest hangs on a dead branch. Every cell is a muzzle, and one wasp stayed."""

import math

from mathutils import Matrix

from kit.blend import FLAT, spot
from kit.kit import Part
from kit.seeker import CELL, base, cell, spots
from kit.weapon import SIDES, tube

GRADE = "Extinction"
GLOW = "#ff4a22"
#         gray paper, straw, wasp red, black, dead yellow
COLORS = ("#948b7d", "#c9b68d", "#8e3a20", "#1b1816", "#cf9d2d")


def envelope(p, channel, y0, y1, r0, r1, seed, waves=11, wall=0.3):
    """One torn sheet of the paper around the nest: a bell that opens to y1, with an uneven edge."""

    def ring(y, r, d, torn):
        out = []
        for i in range(44):
            a = math.tau * i / 44
            w = math.sin(a * waves + seed) * 0.5 + math.sin(a * 5 + seed * 2) * 0.5
            out.append((math.cos(a) * (r + d), y + torn * w, math.sin(a) * (r + d)))
        return out

    m = (y0 + y1) / 2
    side = 1 if y1 > y0 else -1
    p.loft(channel, FLAT, [ring(y0, r0, 0, 0), ring(m, (r0 + r1) / 2 + 0.45, 0, 0.05), ring(y1, r1, 0, 0.22), ring(y1, r1, -wall, 0.22), ring(m, (r0 + r1) / 2 + 0.45, -wall, 0.05), ring(y0 + side * 0.3, r0, -wall, 0)][::side])


def build():
    p = Part("ExtinctionSeeker", (8, 20, 8), seed=1102)
    base(p, high=3.1, scratch="Accent", cuts=(), back=-6.5)
    with p.group("Comb with 19 muzzles, eleven lit"):
        for n, (x, z) in enumerate(spots()):
            end = 10.0 if n == 0 else 9.95 - p.random.uniform(0.0, 0.8) - (0.25 if n > 6 else 0)
            cell(p, "Secondary" if n % 5 else "Primary", x, z, end, 6.7, lit=n in (2, 4, 7, 8, 10, 11, 13, 14, 15, 17, 18), bore=0.56)
        hexagon = [spot(math.tau * i / 6 + math.pi / 6, 3.6, 0) for i in range(6)]
        p.loft("Secondary", FLAT, [[(c.x * s, y, c.z * s) for c in hexagon] for y, s in ((5.2, 0.6), (6.4, 0.95), (7.3, 0.95))])
    with p.group("Torn paper around the comb"):
        envelope(p, "Primary", 4.1, 6.0, 1.9, 3.0, 0.4, 9)
        envelope(p, "Primary", 4.9, 7.4, 2.5, 3.5, 1.7, 11)
        envelope(p, "Primary", 5.9, 8.5, 3.1, 3.72, 3.1, 13, 0.24)
    with p.group("Small comb at the back"):
        for n, (x, z) in enumerate(spots()[:7]):
            with p.placed(Matrix.Rotation(math.pi, 4, "Z")):
                with p.placed(Matrix.Translation((0, 0, -1.2))):
                    steps = [(6.4, CELL - 0.06), (9.4, CELL - 0.06), (9.8 - 0.2 * (n % 3), CELL - 0.2), (9.8 - 0.2 * (n % 3), 0.56), (7.6, 0.5)]
                    with p.placed(Matrix.Translation((x, 0, z))):
                        tube(p, "Secondary", [(y, w, w) for y, w in steps], sides=6)
                        if n in (0, 2, 5):
                            p.turned("Glow", (0, 7.5, 0), (0, 8.6, 0), [(0, 0.54), (1, 0.52)], 6)
        with p.placed(Matrix.Translation((0, 0, -1.2))):
            envelope(p, "Primary", -4.2, -6.6, 1.6, 2.5, 0.9, 9, 0.28)
            envelope(p, "Primary", -5.4, -8.6, 1.9, 2.55, 2.2, 11, 0.24)
    with p.group("Dead branch"):
        p.horn("Accent", [(-3.2, -9.5, 1.4), (-1.9, -8.2, 1.7), (0.2, -6.6, 1.5), (1.6, -5.2, 1.8), (3.4, -4.5, 1.0)], [0.6, 0.8, 0.95, 0.75, 0.45], 8)
        p.horn("Accent", [(-1.4, -7.9, 1.7), (-2.8, -6.6, 2.1), (-3.3, -5.0, 1.8)], [0.5, 0.36, 0.14], 6)
        p.horn("Accent", [(1.4, -5.5, 1.7), (2.8, -7.0, 1.6), (3.5, -8.8, 2.0)], [0.45, 0.32, 0.1], 6)
        p.turned("Hardware", (0.2, -6.6, 1.6), (0.1, -5.9, -0.6), [(0, 0.5), (0.5, 0.36), (1, 0.6)], 10)
    with p.group("The last wasp"):
        z = 3.0
        p.horn("Detail", [(0.3, -9.7, z - 0.1), (0.2, -8.6, z + 0.05), (0.1, -7.6, z), (0.05, -7.0, z - 0.1)], [0.08, 0.62, 0.6, 0.18], 12)
        p.horn("Hardware", [(0.3, -9.2, z), (0.15, -8.0, z), (0.05, -6.8, z - 0.1)], [0.2, 0.3, 0.16], 8)
        p.ball("Hardware", (0, -5.05, z + 0.12), 0.48, 12)
        for y in (-8.9, -8.2):
            p.turned("Hardware", (0.23, y - 0.16, z + 0.02), (0.2, y + 0.16, z + 0.03), [(0, 0.6), (0.5, 0.68), (1, 0.66)], 12)
        p.horn("Hardware", [(0.05, -7.1, z - 0.1), (0, -6.3, z + 0.1), (0, -5.5, z)], [0.3, 0.72, 0.4], 12)
        p.ball("Detail", (0, -5.1, z + 0.02), 0.5, 12)
        for _, s in SIDES:
            p.ball("Hardware", (s * 0.36, -4.9, z + 0.14), 0.24, 10)
            p.horn("Hardware", [(s * 0.2, -4.75, z + 0.3), (s * 0.6, -4.2, z + 0.7), (s * 1.0, -3.8, z + 0.6)], [0.08, 0.06, 0.05], 6)
            p.bent("Secondary", [(s * 0.3, -6.1, z + 0.55), (s * 1.3, -7.6, z + 0.75), (s * 1.9, -9.2, z + 0.7)], [0.35, 0.95, 0.4], 0.12, (0.8, 0.5 * s, 0), 0.03)
            for k, (y, out) in enumerate(((-5.7, 1.0), (-6.3, 0.2), (-6.8, -0.7))):
                p.horn("Hardware", [(s * 0.35, y, z - 0.2), (s * 1.1, y + out * 0.5, z + 0.25), (s * 1.5, y + out, z - 1.25)], [0.13, 0.12, 0.08], 6)
    return p
