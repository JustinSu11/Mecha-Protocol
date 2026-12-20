"""Arrow Storm: the Siege flak gun. Four short barrels below a quiver of arrows, with the arms of a bow at the front."""

import math

from mathutils import Matrix

from kit.flak import base
from kit.kit import Part, box, frame
from kit.weapon import cross, front, right, top

GRADE = "Siege"


def build():
    p = Part("SiegeFlak", (12, 30, 14), seed=523)
    base(p, "Pom-pom", [(-5.2, -4.2), (-3.8, -5.2), (4.6, -5.2), (5.4, -3.8), (5.4, 4.0), (4.0, 5.2), (-4.6, 5.2), (-5.2, 4.4)], box(-5.2, -5.2, 5.2, 5.2, 1.4), (2, 2))
    # Arrows on both sides, under two straps. The heads reach the barrels.
    for s in (1, -1):
        for k, (x, z) in enumerate(((4.15, 2.7), (5.2, 1.9), (4.4, 0.9), (5.25, -0.1), (4.3, -1.2), (5.2, -2.1))):
            y = -5.9 + (k % 2) * 0.35
            p.turned("Accent", (s * x, -13.8, z), (s * x, y - 0.8, z), [(0, 0.2), (1, 0.2)], 10)
            p.turned("Primary", (s * x, y - 1.2, z), (s * x, y + 0.45, z), [(0, 0.22), (0.2, 0.5), (0.3, 0.48), (1, 0.03)], 4)
            for turn in range(3):
                a = math.pi * 2 * turn / 3 + math.pi / 2
                place = frame((s * x, 0, z), (0, 1, 0), (math.cos(a), 0, math.sin(a)))
                p.slab("Primary", place @ Matrix.Translation((0, 0, -0.05)), [(-14.2, 0.12), (-12.6, 0.12), (-12.1, 0.12), (-12.8, 0.6), (-14.2, 0.6)], 0.1, 0.02, both=True)
        p.slab("Primary", right(s * 3.6 - 0.5), box(-11.4, -3.6, -6.4, 3.6, 0.9), 1.0, 0.2, both=True)
        for y in (-11.0, -8.0):
            strap = [(3.0, -3.1), (5.2, -3.1), (5.9, -2.5), (5.9, 2.6), (5.2, 3.5), (3.0, 3.5)]
            p.slab("Accent", cross(y), [(a * s, b) for a, b in strap[::s]], 0.7, 0.12, both=True)
    # The bow: two laminated arms above and two below, with a string of cable.
    for z in (1, -1):
        arm = [(0, 9.2, z * 1.0), (0, 10.2, z * 3.6), (0, 9.6, z * 5.4), (0, 8.2, z * 6.6)]
        p.horn("Primary", arm, [0.95, 0.85, 0.6, 0.35], 6, 0.6, (0, 1, 0))
        p.horn("Accent", [(a, y + 0.5, b) for a, y, b in arm], [0.5, 0.45, 0.32, 0.2], 6, 0.6, (0, 1, 0))
        p.hose([(0, 8.2, z * 6.5), (0, 6.9, z * 5.4), (0, 5.4, z * 3.6)], 0.13)
    p.slab("Primary", front(8.0), [(-0.85, -3.4), (0.85, -3.4), (1.1, 0), (0.85, 3.4), (-0.85, 3.4), (-1.1, 0)], 1.4, 0.25)
    for s in (1, -1):
        p.slab("Primary", front(8.0, s * 2.2), [(-1.9, -0.8), (1.9, -0.8), (1.9, 0.8), (-1.9, 0.8)], 1.0, 0.2)
        p.slab("Accent", front(9.0, s * 2.4), [(-1.2, -0.3), (1.2, -0.3), (1.2, 0.3), (-1.2, 0.3)], 0.25, 0.07)
    p.slab("Primary", top(4.0), p.chipped(box(-3.1, -2.2, 3.1, 4.8, 1.0), 2), 1.0, 0.25)
    for k in range(3):
        p.slab("Accent", top(4.9), [(-1.4, -1.2 + k * 1.6), (0, -0.2 + k * 1.6), (1.4, -1.2 + k * 1.6), (1.4, -0.5 + k * 1.6), (0, 0.5 + k * 1.6), (-1.4, -0.5 + k * 1.6)], 0.3, 0.07)
    p.slab("Primary", cross(-11.9), p.chipped(box(-3.2, -3.5, 3.2, 3.5, 1.1), 2), 1.2, 0.3, both=True)
    # A small light behind bars below the breech.
    p.slab("Primary", right(-1.6), [(-11.6, -3.9), (-11.0, -5.2), (-7.8, -5.2), (-7.4, -3.9)], 3.2, 0.25, both=True)
    p.caged_glow((-1.2, -9.4, -5.4), (1.2, -9.4, -5.4), 0.55, 8, "Accent")
    return p
