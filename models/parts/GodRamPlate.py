"""Judgment: the God ram plate. A sword for a bow, and a pair of scales across two white wedges. One pan always hangs lower."""

import math

from kit.armor import at, bow, stack, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box
from kit.ram import carrier

GRADE = "God"
GLOW = "#ffe39a"
#         white marble, red lacquer, gold, dark iron, pale gold
COLORS = ("#ece7da", "#7d2a28", "#cda04a", "#1d1e21", "#e7cf96")

WIDE, SIDE, NOSE = 11.6, 0.2, 2.5


def face(x, out=0.0):
    return NOSE - (NOSE - SIDE) * max(abs(x) - 1.0, 0) / (WIDE - 1.0) + out


def pan(p, s, x, y):
    """One pan on three chains, from the end of the beam."""
    z = face(x, 1.15)
    rim = 2.0
    p.turned("Accent", at(x, y, z), at(x, y - 1.0, z), [(0, rim * 0.86), (0, rim), (0.15, rim), (0.55, rim * 0.72), (0.9, rim * 0.25), (1, 0.12)], 24)
    p.turned("Detail", at(x, y + 0.02, z), at(x, y - 0.55, z), [(0, rim * 0.86), (0.5, rim * 0.6), (1, rim * 0.1)], 24)
    return z


def build():
    p = Part("GodRamPlate", (24, 8, 16), seed=87)
    carrier(p)
    p.shared = set()
    with p.group("Black core with the light strip"):
        stack(p, "Hardware", [(y, bow(WIDE - 0.7, SIDE - 0.4, NOSE - 0.5)) for y in (-6.6, 6.6)])
        stack(p, "Glow", [(y, bow(WIDE - 0.4, SIDE - 0.22, NOSE - 0.25, back=-0.6)) for y in (-3.05, -2.7)])
    with p.group("Upper and lower wedge of marble"):
        for low, high in ((-2.2, 7.4), (-7.6, -3.5)):
            cut = 0.6
            tips = bow(WIDE - cut, SIDE - cut * 0.5, NOSE - cut * 0.7)
            stack(p, "Primary", [(low, tips), (low + cut, bow(WIDE, SIDE, NOSE)), (high - cut, bow(WIDE, SIDE, NOSE)), (high, tips)])
        for s in (1, -1):
            # A thin golden line along the top edge of each half.
            q = [(s * 2.0, 6.2), (s * 11.0, 6.2), (s * 11.0, 6.55), (s * 2.0, 6.55)]
            p.loft("Accent", FRONT, [[(x, y, face(x, -0.2)) for x, y in q], [(x, y, face(x, 0.1)) for x, y in q]])
    with p.group("Sword at the bow"):
        blade = lambda w, d, y: [(-w, y, NOSE - 0.3), (0, y, NOSE - 0.6), (w, y, NOSE - 0.3), (w * 0.35, y, NOSE + d * 0.75), (0, y, NOSE + d), (-w * 0.35, y, NOSE + d * 0.75)]
        p.loft("Accent", FRONT, [blade(0.1, 0.1, -7.9), blade(1.0, 1.3, -6.3), blade(1.15, 1.4, 2.6)])
        # The groove in the blade glows.
        p.slab("Glow", on(FRONT, NOSE + 1.2), box(-0.14, -5.2, 0.14, 1.6), 0.24, 0.03)
        # The guard is the beam's pivot, and the grip stands above it.
        p.turned("Secondary", at(0, 3.4, NOSE + 0.35), at(0, 6.4, NOSE + 0.35), [(0, 0.62), (0.2, 0.55), (0.5, 0.68), (0.8, 0.55), (1, 0.6)], 14)
        for k in range(4):
            y = 3.9 + k * 0.62
            p.turned("Accent", at(0, y - 0.09, NOSE + 0.35), at(0, y + 0.09, NOSE + 0.35), [(0, 0.66), (0.3, 0.75), (0.7, 0.75), (1, 0.66)], 14)
        p.turned("Accent", at(0, 6.3, NOSE + 0.35), at(0, 7.9, NOSE + 0.35), [(0, 0.6), (0.2, 1.0), (0.55, 1.05), (0.85, 0.7), (1, 0.2)], 16)
        p.turned("Accent", at(0, 3.0, NOSE - 0.4), at(0, 3.0, NOSE + 1.4), [(0, 1.25), (0.8, 1.25), (0.95, 1.05), (1, 0.6)], 20)
    with p.group("Beam of the scales"):
        beam = [(-9.4, 4.0), (-7.0, 5.0), (-3.2, 3.6), (0, 3.1), (3.2, 2.9), (7.0, 3.6), (9.4, 2.2)]
        tube(p, "Secondary", [(x, y, face(x, 0.7)) for x, y in beam], [0.35, 0.55, 0.7, 0.75, 0.7, 0.55, 0.35], 10)
        for x, y in (beam[0], beam[-1]):
            p.ball("Accent", at(x, y, face(x, 0.75)), 0.65, 14)
            p.turned("Accent", at(x, y, face(x, -0.3)), at(x, y, face(x, 0.7)), [(0, 0.35), (1, 0.3)], 10)
    with p.group("Two pans on chains"):
        for s, x, top, y in ((-1, -9.4, 4.0, -0.3), (1, 9.4, 2.2, -4.9)):
            z = pan(p, s, x, y)
            for a in (0.5, 2.6, 4.7):
                foot = (x + math.cos(a) * 1.85, y, z + math.sin(a) * 1.85)
                tube(p, "Accent", [(x, top, face(x, 0.8)), tuple((u + v) / 2 for u, v in zip((x, top, face(x, 0.8)), foot)), foot], [0.13], 6)
            # A bracket keeps the pan at the wedge.
            p.turned("Accent", at(x, y - 0.4, face(x, -0.4)), at(x, y - 0.4, z), [(0, 0.4), (1, 0.4)], 10)
    with p.group("Two seals of red lacquer"):
        for s in (1, -1):
            c = s * 5.4
            p.turned("Secondary", at(c, -5.6, face(c, -0.5)), at(c, -5.6, face(c, 0.3)), [(0, 1.3), (0.7, 1.3), (1, 1.05)], 20)
            p.turned("Accent", at(c, -5.6, face(c, 0.0)), at(c, -5.6, face(c, 0.5)), [(0, 0.8), (0.7, 0.75), (1, 0.3)], 8)
    return p
