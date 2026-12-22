"""Microwave: the Junk shield. A burnt kitchen microwave that still hums, and its glass plate spins on top as the antenna."""

import math

from kit.armor import at, rod, strip, tube
from kit.blend import scars
from kit.block import BACK, FRONT, LEFT, RIGHT, TOP, on
from kit.dish import aim, base, spot
from kit.kit import Part, box

GRADE = "Junk"
#         yellowed white, rust, brushed steel, black glass, burn marks
COLORS = ("#c9bfa2", "#7c472c", "#a4a7a3", "#17181a", "#5b4a3c")


def build():
    p = Part("JunkShield", (14, 14, 14), seed=91)
    base(p)
    p.shared = set()
    with p.group("Black core with a bare metal strip"):
        p.slab("Hardware", on(FRONT, -4.6), box(-6.2, -2.7, 6.2, 4.4, 0.5), 9.0, 0.2, both=True)
        for wall in (RIGHT, LEFT):
            p.slab("Accent", on(wall, 6.1, 0, 0.0, -1.35), box(-4.3, -0.16, 4.3, 0.16), 0.2, 0.04)
    with p.group("Lower tray and upper case"):
        p.slab("Primary", on(FRONT, -5.0), box(-6.7, -3.0, 6.7, -1.75, 0.35), 9.7, 0.35, both=True)
        # The case is bent from one sheet, over the top and down both sides.
        case = [(-6.7, -0.95), (-6.7, 3.9), (-5.9, 4.8), (5.9, 4.8), (6.7, 3.9), (6.7, -0.95), (6.0, -0.95), (6.0, 4.1), (-6.0, 4.1), (-6.0, -0.95)]
        p.loft("Primary", FRONT, [[(x, y, z) for x, y in case] for z in (-5.0, 4.3)])
        for wall, x in ((RIGHT, -1.6), (LEFT, 1.6)):
            for k in range(4):
                p.slab("Hardware", on(wall, 6.68, 0, x, 3.2 - k * 0.75), box(-1.9, -0.2, 1.9, 0.2, 0.15), 0.08, 0.02)
            scars(p, on(wall, 6.7, 0, -x * 1.6, 1.4), 1.0, 1.6, 6, "Secondary")
    with p.group("Door with a dark window"):
        p.band("Primary", on(FRONT, 4.4), box(-6.7, -1.0, 3.4, 4.8, 0.5), 0, 1.35, 0, 0.9)
        p.slab("Hardware", on(FRONT, 4.4), box(-5.6, 0.1, 2.3, 3.8, 0.3), 0.35, 0.06)
        for k in range(7):
            p.slab("Accent", on(FRONT, 4.7), box(-4.75 + k * 1.05, 0.45, -4.6 + k * 1.05, 3.45), 0.1, 0.02)
    with p.group("Burnt hole in the window"):
        ring = [(math.cos(a) * r - 2.4, math.sin(a) * r + 1.9) for a, r in ((math.tau * i / 11, 1.5 + 0.35 * (-1) ** i) for i in range(11))]
        p.slab("Detail", on(FRONT, 4.72), ring, 0.16, 0.05)
        p.slab("Accent", on(FRONT, 4.8), [(x * 0.62 - 0.9, y * 0.62 + 0.72) for x, y in ring], 0.14, 0.03)
    with p.group("Handle"):
        tube(p, "Accent", [(2.85, -0.3, 5.0), (2.85, 0.0, 5.9), (2.85, 1.9, 6.15), (2.85, 3.8, 5.9), (2.85, 4.1, 5.0)], [0.38], 12)
    with p.group("Panel with a knob and nine buttons"):
        p.slab("Hardware", on(FRONT, 4.2), box(3.6, -1.0, 6.7, 4.8, 0.4), 0.95, 0.2, both=True)
        p.slab("Accent", on(FRONT, 5.1), box(3.95, 3.5, 6.35, 4.4, 0.1), 0.12, 0.04)
        for i in range(3):
            for k in range(3):
                p.slab("Primary" if (i, k) != (1, 1) else "Secondary", on(FRONT, 5.05), box(3.98 + i * 0.85, 1.2 + k * 0.75, 4.62 + i * 0.85, 1.75 + k * 0.75, 0.1), 0.24, 0.06)
        p.turned("Accent", at(5.15, 0.05, 5.0), at(5.15, 0.05, 5.9), [(0, 0.85), (0.2, 0.85), (0.3, 0.68), (0.9, 0.6), (1, 0.4)], 18)
    with p.group("Glass plate as an antenna"):
        dish = aim((0, 0.6, 5.0), 0.95)
        p.turned("Secondary", (0, -0.6, 4.6), dish.translation, [(0, 1.5), (0.35, 1.4), (0.5, 0.7), (1, 0.6)], 16)
        plate = [(0, 0.7), (0.25, 1.4), (0.55, 2.0), (0.8, 2.3), (1, 2.3), (0.96, 2.1), (0.65, 1.7), (0.5, 0.8), (0.55, 0.2)]
        p.turned("Accent", dish.translation, dish @ spot(0, 0, 0.75), plate, 28)
        for i in range(3):
            a = math.tau * i / 3 + 0.5
            p.horn("Hardware", [dish @ spot(1.8, a, 0.4), dish @ spot(1.0, a, 1.0), dish @ spot(0, 0, 1.4)], [0.13], 6)
        p.turned("Secondary", dish @ spot(0, 0, 1.0), dish @ spot(0, 0, 1.75), [(0, 0.25), (0.3, 0.42), (0.8, 0.42), (1, 0.15)], 12)
    with p.group("Its own cord, tied around the foot"):
        cord = [on(BACK, 5.0) @ spot(2.0, 0.0, 0.0), on(BACK, 6.0) @ spot(3.0, -0.7, 0.0), on(BACK, 5.9) @ spot(4.2, -1.3, 0.0), on(BACK, 4.4) @ spot(4.6, -1.7, 0.0)]
        p.horn("Hardware", cord, [0.22], 8)
        p.slab("Hardware", on(BACK, 4.8), box(1.2, -0.7, 2.8, 0.7, 0.2), 0.7, 0.12)
    return p
