"""Crowd Breaker: the Riot ram plate. Two rows of forged spikes on riot armor, over a jaw of steel teeth."""

from mathutils import Matrix

from kit.block import FRONT, TOP, on
from kit.kit import Part, box
from kit.ram import carrier, half, spike, wing

GRADE = "Riot"


def build():
    p = Part("RiotRamPlate", (24, 8, 16), seed=804)
    carrier(p)
    for s in (1, -1):
        at = wing(s, (0, 0.0), (11.7, -1.6))
        # A backing plate, and two layers of armor on it.
        p.slab("Primary", at, half(box(0.1, -6.6, 11.6, 7.0, 0.8), s), 0.6, 0.2, both=True)
        for low, high in ((-5.7, 0.4), (0.8, 6.0)):
            p.armor("Primary", at @ Matrix.Translation((0, 0, 0.4)), half(box(0.35, low, 11.3, high, 1.1), s), 0.8)
        # Two rows of spikes. All of them end at the same line.
        for z, xs in ((3.4, (1.9, 5.6, 9.3)), (-2.6, (3.7, 7.5, 10.4))):
            for x in xs:
                y = 0.95 - x * 1.6 / 11.7
                spike(p, (s * x, 3.95, z), 3.95 - y, 0.95)
        # The bumper along the top, with stripes.
        for k in range(4):
            x = s * (1.7 + k * 2.75)
            stripe = [(x - 1.1, 6.4), (x - 0.1, 6.4), (x + 0.9, 7.8), (x - 0.1, 7.8)]
            p.slab("Accent", on(FRONT, 0.75), stripe, 0.35, 0.08)
        # Light behind bars, in the gap between the armor and the jaw.
        b = at.to_3x3().col[0] * (-s)
        start = at.translation + at.to_3x3().col[2] * 1.0 + b * 4.4
        start.z = -6.15
        p.caged_glow(start, start + b * 4.0, 0.5, 8, "Accent")
        for d in (-0.15, 3.85):
            spot = start + b * d
            p.slab("Accent", on(FRONT, spot.y - 1.2, 0, -spot.x - 0.15, -6.15), box(0, -0.8, 0.3, 0.8, 0.08), 1.8, 0.08, both=True)
    p.slab("Primary", on(FRONT, -1.1), box(-11.9, 6.2, 11.9, 7.95, 0.5), 1.9, 0.25, both=True)
    spike(p, (0, 3.95, 0.5), 3.0, 1.35)
    # The jaw.
    p.slab("Primary", on(TOP, -7.9), [(-11.9, -1.3), (11.9, -1.3), (11.9, 0.6), (9.5, 1.5), (-9.5, 1.5), (-11.9, 0.6)], 1.35, 0.25, both=True)
    for i in range(9):
        x = (i - 4) * 2.45
        back = 1.0 if abs(x) < 9.6 else 0.6
        p.slab("Accent", on(TOP, -7.75), [(x - 1.1, back), (x + 1.1, back), (x + 0.8, 2.3), (x + 0.28, 3.95), (x - 0.28, 3.95), (x - 0.8, 2.3)], 1.05, 0.18, both=True)
    return p
