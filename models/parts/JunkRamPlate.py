"""Snowplow: the Junk ram plate. A bent plow blade out of four sheets that don't match, with a road sign over the worst hole."""

import math

from mathutils import Matrix

from kit.kit import Part, box
from kit.ram import carrier, sheet, side, skin

GRADE = "Junk"


def blade(x, t):
    return 3.45 - 0.33 * abs(x) + 1.3 * ((t - 0.55) / 0.55) ** 2 - 1.3, -7.5 + 13.8 * t


def build():
    p = Part("JunkRamPlate", (24, 8, 16), seed=801)
    carrier(p)
    for x0, x1, low, high, off in ((-11.8, -6.3, 0.0, 0.92, -0.12), (-6.5, -0.1, 0.02, 1.0, 0.0), (0.1, 5.6, 0.0, 0.97, 0.0), (5.4, 11.8, 0.04, 1.0, -0.14)):
        sheet(p, "Primary", x0, x1, lambda x, t, off=off: (blade(x, t)[0] + off, blade(x, t)[1]), 0.45, low, high)
        # A cutting edge in pieces, and a bent pipe along the top.
        sheet(p, "Accent", x0 + 0.15, x1 - 0.15, lambda x, t: (blade(x, t)[0] + 0.22, blade(x, t)[1] - 0.3), 0.8, 0.0, 0.14, 3)
        for k in range(4):
            p.bolt(skin(blade, x0 + (x1 - x0) * (k + 0.5) / 4, 0.08, 0.1), 0, 0, 0, 0.3)
    for s in (1, -1):
        lip = [(s * x, blade(x, 1)[0] - 0.2, blade(x, 1)[1] + d) for x, d in ((0.0, 0.1), (4.0, 0.25), (8.0, -0.15), (11.4, 0.0))]
        p.horn("Accent", lip, [0.42], 12)
        # A strap over the seam between two sheets.
        x0, x1 = sorted((s * 5.1, s * 6.4))
        sheet(p, "Primary", x0, x1, lambda x, t: (blade(x, t)[0] + 0.28, blade(x, t)[1]), 0.6, 0.17, 0.9)
        for t in (0.22, 0.4, 0.58, 0.76, 0.86):
            p.bolt(skin(blade, s * 5.75, t, 0.22), 0, 0, 0, 0.26)
        # Ribs of angle iron behind the sheets.
        for x in (3.4, 7.0, 10.6):
            line = [blade(x, t) for t in (0.05, 0.25, 0.5, 0.75, 0.95)]
            rib = [(y - 0.3, z) for y, z in line] + [(y - 1.5, z) for y, z in reversed(line)]
            p.slab("Accent", side(s * x - 0.2), [(max(y, -2.3), z) for y, z in rib], 0.4, 0.08, both=True)
        # A marker pole on each end, so the driver knows how wide it is.
        p.turned("Accent", (s * 11.3, -0.75, 3.6), (s * 11.3, -0.75, 7.9), [(0, 0.3), (0.72, 0.3), (0.74, 0.5), (0.9, 0.5), (1, 0.25)], 12)
    # The bow: a piece of rail.
    bow = [(0, blade(0, t)[0] - 0.05, blade(0, t)[1]) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    p.horn("Accent", bow, [0.5, 0.42, 0.42, 0.42, 0.5], 8)
    # The road sign, and patches.
    at = skin(blade, -3.0, 0.62, 0.02) @ Matrix.Rotation(0.22, 4, "Z")
    sign = [(math.cos(math.pi * (i + 0.5) / 4) * 3.1, math.sin(math.pi * (i + 0.5) / 4) * 3.1) for i in range(8)]
    p.slab("Primary", at, sign, 0.5, 0.1, both=True)
    p.band("Accent", at, sign, 0.25, 0.55, 0.5, 0.12)
    p.slab("Accent", at @ Matrix.Translation((0, 0, 0.45)), box(-1.8, -0.45, 1.8, 0.45, 0.1), 0.2, 0.05)
    for y in (2.3, -2.3):
        p.bolt(at, 0, y, 0.5, 0.26)
    p.patch("Accent", skin(blade, 9.0, 0.62, -0.18), 0, 0, 3.0, 2.4, 0.3)
    p.patch("Primary", skin(blade, 3.0, 0.36, 0.06), 0, 0, 2.2, 2.6, -0.15, welded=True)
    p.patch("Primary", skin(blade, -9.4, 0.34, -0.18), 0, 0, 2.2, 1.8, 0.1)
    return p
