"""Event Horizon: the Forbidden plate. The sun during an eclipse. Black tiles drift around the disc, and the light only gets out at its edge."""

import math

from kit.armor import at, backing, disc
from kit.block import FRONT, on
from kit.kit import Part

GRADE = "Forbidden"
GLOW = "#ff7a2e"
#         charcoal, burnt red, ash, void, hot edge
COLORS = ("#4b4c56", "#6e231c", "#8d8884", "#101114", "#b98a64")

EDGE = 9.6


def tile(r0, r1, a0, a1, gap):
    """A piece of a ring with an even gap around it, cut off at the edge of the block."""
    out = []
    for r, first, last in ((r0 + gap, a0, a1), (r1 - gap, a1, a0)):
        for k in range(4):
            a = first + (last - first) * k / 3
            a += math.copysign(gap / r, (a0 + a1) / 2 - a) if k in (0, 3) else 0
            q = min(r, EDGE / max(abs(math.cos(a)), 0.01), EDGE / max(abs(math.sin(a)), 0.01))
            out.append((math.cos(a) * q, math.sin(a) * q))
    return out


def build():
    p = Part("ForbiddenPlate", (20, 4, 20), seed=77)
    backing(p, 9.4, 1.2)
    with p.group("Black sun"):
        p.turned("Hardware", at(0, 0, 0.2), at(0, 0, 1.7), [(0, 4.6), (0.45, 4.6), (0.7, 4.1), (0.9, 2.6), (1, 0.3)], 48)
    with p.group("Ring of fire, thicker on one side"):
        # Two circles that don't share a middle, like the photo.
        rings = [[], [], [], []]
        for i in range(48):
            a = math.tau * i / 48
            far = 5.25 + 0.4 * max(math.cos(a - 0.9), 0) ** 2
            for ring, r, z in zip(rings, (4.55, far, far, 4.55), (0.35, 0.35, 0.8, 0.95)):
                ring.append((math.cos(a) * r, math.sin(a) * r, z))
        p.loft("Glow", FRONT, [*rings, rings[0]], False)
    with p.group("Bead where the light breaks out"):
        a = 0.9
        p.ball("Glow", at(math.cos(a) * 4.95, math.sin(a) * 4.95, 0.95), 0.85, 16)
    with p.group("Inner ring of twelve tiles"):
        for i in range(12):
            a = math.tau * i / 12
            out = 0.35 if i % 3 == 1 else 0.0
            p.slab("Accent" if i in (2, 7) else "Primary", on(FRONT, 0.1), tile(5.9, 7.9, a, a + math.tau / 12, 0.26), 1.0 + out, 0.22, both=True)
    with p.group("Outer tiles, some of them drifting off"):
        for i in range(16):
            a = math.tau * i / 16
            out = (0.0, 0.45, 0.15, 0.65)[(i * 5) % 4]
            p.slab("Secondary" if i in (1, 6, 11) else "Primary", on(FRONT, -0.5), tile(8.1, 13.9, a, a + math.tau / 16, 0.3), 1.35 + out, 0.25, both=True)
    with p.group("Cracks of light between the tiles"):
        for i in (0, 1, 4, 6, 9, 11, 14):
            a = math.tau * i / 16
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            far = min(12.0, 9.2 / max(abs(u[0]), 0.01), 9.2 / max(abs(u[1]), 0.01))
            line = [(u[0] * r + v[0] * w, u[1] * r + v[1] * w) for r, w in ((7.8, -0.24), (far, -0.1), (far, 0.1), (7.8, 0.24))]
            p.slab("Glow", on(FRONT, 0.3), line, 0.3, 0.03)
    return p
