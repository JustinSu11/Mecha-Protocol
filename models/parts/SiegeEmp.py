"""Bell Ringer: the Siege EMP. The dome is a bell in a heavy yoke, with a wheel for the rope and two hammers that are drawn back."""

import math

from mathutils import Matrix

from kit.block import FRONT, RIGHT, TOP, on
from kit.blink import wall
from kit.emp import CELLS, base, circle
from kit.kit import Part, box

GRADE = "Siege"


def build():
    p = Part("SiegeEmp", (14, 14, 14), seed=1306)
    base(p, "Fast cycle")
    # The bell over the dome: a flared lip, bands and a crown.
    steps = [(0, 3.25), (0, 3.75), (0.06, 3.95), (0.12, 3.75), (0.2, 3.4), (0.24, 3.5), (0.28, 3.5), (0.32, 3.25), (0.6, 2.75), (0.63, 2.9), (0.68, 2.9), (0.71, 2.6), (0.86, 2.0), (0.95, 1.1), (1, 0.8)]
    p.turned("Primary", (0, 0, -0.2), (0, 0, 4.3), steps, 36)
    for z, r in ((0.95, 3.47), (2.8, 2.88)):
        p.band("Accent", on(TOP, z - 0.14), circle(r + 0.12, 36), 0, 0.3, 0, 0.28)
    for i in range(8):
        at = wall(math.tau * (i + 0.5) / 8, 3.0, 1.85)
        p.slab("Accent", at, [(-0.3, -0.55), (0.3, -0.55), (0.42, 0.1), (0, 0.6), (-0.42, 0.1)], 0.3, 0.06)
    # The yoke: two A-frames on the left and the right, and the beam that the bell hangs from.
    for s in (1, -1):
        for y in (1, -1):
            leg = on(RIGHT, s * 3.95 - 0.45)
            shape = [(y * 4.4, -5.0), (y * 2.9, -5.0), (y * 0.35, 4.0), (y * 0.35, 5.9), (y * 1.2, 5.9)]
            p.slab("Primary", leg, shape if y < 0 else shape[::-1], 0.9, 0.2, both=True)
        p.slab("Primary", on(RIGHT, s * 3.95 - 0.55), box(-1.4, 4.2, 1.4, 6.4, 0.5), 1.1, 0.2, both=True)
        p.slab("Accent", on(RIGHT, s * 3.95 - 0.5), box(-2.4, -1.6, 2.4, -0.9, 0.15), 1.0, 0.12, both=True)
        end = s * 4.4
        p.turned("Accent", (end, 0, 5.3), (end + s * 0.5, 0, 5.3), [(0, 0.8), (0.7, 0.8), (1, 0.55)], 14)
    p.slab("Primary", on(FRONT, -0.75), [(-4.6, 4.7), (-1.6, 4.5), (-1.0, 3.9), (1.0, 3.9), (1.6, 4.5), (4.6, 4.7), (4.6, 5.9), (1.8, 6.5), (-1.8, 6.5), (-4.6, 5.9)], 1.5, 0.25, both=True)
    for x in (-2.8, 0, 2.8):
        p.slab("Accent", on(RIGHT, x - 0.35), box(-0.95, 4.3, 0.95, 6.75, 0.25), 0.7, 0.1, both=True)
    # The wheel for the rope on the right, outside the yoke.
    hub = on(RIGHT, 5.0, 0, 0, 4.0)
    p.band("Accent", hub, circle(2.5, 28), 0, 0.5, 0, 0.6)
    for k in range(3):
        p.slab("Accent", hub @ Matrix.Rotation(math.pi * k / 3, 4, "Z"), box(-0.2, -2.3, 0.2, 2.3), 0.5, 0.08, both=True)
    p.turned("Primary", (4.6, 0, 4.0), (6.0, 0, 4.0), [(0, 0.6), (0.6, 0.6), (0.7, 0.75), (1, 0.6)], 14)
    p.hose([(5.3, 2.5, 4.0), (5.3, 2.6, 0.6), (5.2, 2.9, -2.4), (5.0, 3.4, -4.3)], 0.2, "Detail", 8)
    # The hammers, in front and behind, on arms that stand on the foot.
    for s in (1, -1):
        p.turned("Accent", (-0.8, s * 5.4, -3.6), (0.8, s * 5.4, -3.6), [(0, 0.55), (0.1, 0.7), (0.9, 0.7), (1, 0.55)], 14)
        p.slab("Primary", on(RIGHT, -0.65), [(s * 4.4, -5.2), (s * 6.2, -5.2), (s * 6.0, -3.4), (s * 4.8, -3.4)][::s], 1.3, 0.2, both=True)
        p.horn("Accent", [(0, s * 5.4, -3.6), (0, s * 6.0, -1.4), (0, s * 5.9, 1.2)], [0.42, 0.34, 0.36], 8)
        p.turned("Primary", (0, s * 6.8, 1.5), (0, s * 4.3, 1.1), [(0, 0.75), (0.08, 0.95), (0.3, 0.95), (0.36, 0.7), (0.64, 0.7), (0.7, 1.0), (0.94, 1.0), (1, 0.8)], 12)
    # A hot terminal on the four capacitors next to the hammers, behind bars.
    for i, a in enumerate(CELLS):
        c, s = math.cos(a) * 5.0, math.sin(a) * 5.0
        if i in (1, 2, 5, 6):
            p.caged_glow((c, s, 1.0), (c, s, 2.2), 0.5, 6, "Accent")
            p.turned("Primary", (c, s, 2.1), (c, s, 2.5), [(0, 0.75), (0.5, 0.7), (1, 0.3)], 12)
            at = wall(a, 5.95, -2.2)
            p.slab("Primary", at, box(-0.75, -1.5, 0.75, 1.5, 0.3), 0.6, 0.18, both=True)
            p.bolt(at, 0, 0.9, 0.6, 0.24)
            p.bolt(at, 0, -0.9, 0.6, 0.24)
    return p
