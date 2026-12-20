"""Field Medic: the Military repair beam. A tank on a drip, with a rolled stretcher on the roof and bottles strapped to the sides."""

import math

from kit.kit import Part, box
from kit.mender import ball, base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, collar, cross, flank_slab, front, top

GRADE = "Military"


def build():
    p = Part("MilitaryRepairBeam", (8, 20, 8), seed=1105)
    base(p, "Pulse", PLATE, PLATE)
    ball(p, "Primary")
    # The stretcher: two poles with a roll of cloth between them, and straps.
    p.slab("Primary", top(2.8), box(-1.8, -8.6, 1.8, 2.0, 0.5), 0.3, 0.1)
    p.turned("Primary", (0, -8.8, 3.3), (0, 2.6, 3.3), [(0, 0.45), (0.01, 0.62), (0.99, 0.62), (1, 0.45)], 16)
    for s in (1, -1):
        p.turned("Accent", (s * 0.95, -9.8, 3.35), (s * 0.95, 3.8, 3.35), [(0, 0.2), (0.01, 0.3), (0.1, 0.3), (0.11, 0.2), (0.89, 0.2), (0.9, 0.3), (0.99, 0.3), (1, 0.2)], 12)
    for y in (-7.2, -3.0, 1.2):
        strap = [(-1.45, -0.2), (1.45, -0.2), (1.3, 0.8), (0.9, 0.98), (-0.9, 0.98), (-1.3, 0.8)]
        p.slab("Accent", cross(y + 0.25, 0, 3.0), strap, 0.5, 0.08, both=True)
        p.slab("Detail", top(3.9, y - 0.25), box(-0.35, -0.2, 0.35, 0.2, 0.05), 0.08, 0.03)
    # Bottles in a rack on both sides of the breech.
    flank_slab(p, "Primary", 1.45, box(-9.2, -3.3, -4.2, -2.1, 0.3), 2.3, 0.2)
    flank_slab(p, "Primary", 1.45, box(-9.2, -2.6, -4.2, 2.4, 0.4), 0.5, 0.15)
    for side, sign in SIDES:
        for k in range(3):
            y = -8.25 + k * 1.55
            x = sign * 2.75
            steps = [(0, 0.55), (0.05, 0.68), (0.62, 0.68), (0.74, 0.32), (0.8, 0.32), (0.81, 0.42), (0.97, 0.42), (1, 0.3)]
            p.turned("Accent" if k == 1 else "Primary", (x, y, -2.2), (x, y, 2.3), steps, 18)
        p.slab("Accent", side(3.2 * sign), box(min(-9.0 * sign, -4.4 * sign), -0.7, max(-9.0 * sign, -4.4 * sign), -0.2, 0.1), 0.4, 0.08)
        for y in (-9.0, -4.4):
            p.slab("Accent", side(1.8 * sign), box(y * sign - 0.22, -0.75, y * sign + 0.22, -0.15, 0.05), 1.75, 0.08)
    # The drip: hoses from the bottles along the frame into the tank.
    for s in (1, -1):
        p.hose([(s * 2.75, -5.15, 2.2), (s * 1.9, -3.2, 3.3), (s * 1.6, 1.0, 3.2), (s * 1.6, 4.4, 2.9), (s * 1.2, 5.3, 2.5)], 0.16, "Detail", 10)
    # A gauge on the right of the tank, and a lamp behind bars under it.
    collar(p, "Accent", 7.75, 8.2, 2.15, 2.15, 0.3, sides=30)
    p.slab("Primary", bottom(-2.8), box(-1.7, -8.4, 1.7, 1.8, 0.5), 0.8, 0.2)
    p.slab("Primary", bottom(-2.4), box(-1.1, 4.6, 1.1, 7.8, 0.4), 0.75, 0.2)
    p.caged_glow((-0.8, 6.2, -3.4), (0.8, 6.2, -3.4), 0.45, 8, "Accent")
    for i in range(8):
        a = math.pi * 2 * i / 8
        p.bolt(front(8.2), math.cos(a) * 2.3, math.sin(a) * 2.3, 0, 0.16)
    return p
