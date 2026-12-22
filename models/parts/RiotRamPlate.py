"""Crowd Breaker: the Riot ram plate. A roadblock on the move: two steel wedges, six forged spikes and three lines of barbed wire."""

import math

from mathutils import Vector

from kit.armor import at, bow, rod, stack, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box
from kit.ram import carrier, spike

GRADE = "Riot"
GLOW = "#ff4a36"
#         barrier gray, rusted posts, galvanized wire, black steel, bare edges
COLORS = ("#7d8a92", "#7a3b2a", "#c3c7c4", "#1a1c1f", "#a8adac")

WIDE, SIDE, NOSE = 11.4, 0.4, 2.5


def face(x, out=0.0):
    """How deep the wedge is at x."""
    return NOSE - (NOSE - SIDE) * max(abs(x) - 1.0, 0) / (WIDE - 1.0) + out


def build():
    p = Part("RiotRamPlate", (24, 8, 16), seed=84)
    carrier(p)
    p.shared = set()
    with p.group("Black core with the light strip"):
        stack(p, "Hardware", [(y, bow(WIDE - 0.7, SIDE - 0.4, NOSE - 0.5)) for y in (-6.2, 6.2)])
        stack(p, "Glow", [(y, bow(WIDE - 0.45, SIDE - 0.25, NOSE - 0.28, back=-0.6)) for y in (-0.18, 0.18)])
    with p.group("Upper and lower wedge"):
        for s in (1, -1):
            low, high = (0.75, 7.0) if s > 0 else (-7.4, -0.75)
            cut = 0.55
            levels = [(low, bow(WIDE - cut, SIDE - cut * 0.5, NOSE - cut * 0.7)), (low + cut, bow(WIDE, SIDE, NOSE)), (high - cut, bow(WIDE, SIDE, NOSE)), (high, bow(WIDE - cut, SIDE - cut * 0.5, NOSE - cut * 0.7))]
            stack(p, "Primary", levels)
    with p.group("Hazard stripes along the bottom"):
        for s in (1, -1):
            for k in range(4):
                x0 = s * (1.9 + k * 2.4)
                q = [(x0, -6.7), (x0 + s * 1.15, -6.7), (x0 + s * 2.0, -5.3), (x0 + s * 0.85, -5.3)]
                ring = [(x, y, face(x) - 0.2) for x, y in q] + [(x, y, face(x, 0.13)) for x, y in q]
                p.loft("Secondary", FRONT, [ring[:4], ring[4:]])
    with p.group("Six forged spikes"):
        for s in (1, -1):
            for x, y, long in ((2.6, 3.6, 2.6), (7.0, 3.6, 3.0), (4.8, -3.2, 2.9)):
                spike(p, (s * x, min(face(x) + long - 0.4, 3.95), y), long, 0.85, "Accent")
    with p.group("Seven bent posts"):
        for x in (-10.4, -7.0, -3.4, 0.0, 3.4, 7.0, 10.4):
            z = face(x)
            p.slab("Secondary", on(FRONT, z - 0.5, 0, x, 0), box(-0.32, 5.4, 0.32, 7.0, 0.1), 1.0, 0.12, both=True)
            tube(p, "Secondary", [(x, 6.5, z - 0.35), (x, 7.1, z - 0.1), (x, 7.5, z + 0.5)], [0.3, 0.26, 0.2], 8)
    with p.group("Three lines of barbed wire"):
        for y, out in ((7.15, 0.4), (6.1, 0.3), (1.6, 0.35)):
            path = []
            for i in range(15):
                x = -10.9 + i * 21.8 / 14
                path.append((x, y - 0.12 * math.sin(i * 1.7), face(x, out)))
            tube(p, "Accent", path, [0.13], 6)
            for i in range(1, 14):
                x, yy, z = path[i]
                for a in (0.6, 2.4):
                    d = Vector((0.25, math.cos(a) * 0.62, math.sin(a) * 0.55))
                    p.turned("Accent", at(*(Vector((x, yy, z)) - d)), at(*(Vector((x, yy, z)) + d)), [(0, 0.02), (0.5, 0.13), (1, 0.02)], 5)
            # The wire is tied to the wedge at both ends and at the nose.
            for x in (-10.9, 0.0, 10.9):
                p.turned("Secondary", at(x, y, face(x, -0.5)), at(x, y, face(x, out + 0.15)), [(0, 0.3), (0.9, 0.3), (1, 0.2)], 10)
    with p.group("Bare scratches"):
        for s in (1, -1):
            for y in (2.2, -2.4):
                slope = Vector((s * (WIDE - 1.0), 0, SIDE - NOSE)).normalized()
                for k in range(4):
                    x = s * p.random.uniform(2.0, 10.0)
                    c = Vector((x, y + p.random.uniform(-0.9, 0.9), face(x, 0.0)))
                    d = slope * p.random.uniform(0.3, 0.7) + Vector((0, p.random.uniform(-0.4, 0.4), 0))
                    p.bent("Detail", [at(*(c - d)), at(*c), at(*(c + d))], [0.05, 0.28, 0.05], 0.09, (0, 0, 1), 0.02)
    return p
