"""War Room: the Military CPU. A globe with its lines and four lamps behind bars, over boards with the arrows of a battle plan."""

import math

from mathutils import Vector

from kit.block import BOTTOM, TOP, WALLS, core, corner, on, skeleton
from kit.kit import Part, box

GRADE = "Military"


def build():
    p = Part("MilitaryCpu", (20, 20, 20), seed=617)
    skeleton(p)
    # The core: the globe of a war room, with its lines, and four lamps behind bars.
    core(p, "Primary", 5.8, sides=32)
    for z in (-3.4, 0, 3.4):
        r = math.sqrt(5.8**2 - z * z)
        p.turned("Accent", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, r - 0.2), (0.2, r + 0.3), (0.8, r + 0.3), (1, r - 0.2)], 32)
    for a, b in (((-0.3, 0, 0), (0.3, 0, 0)), ((0, -0.3, 0), (0, 0.3, 0))):
        p.turned("Accent", a, b, [(0, 5.6), (0.2, 6.1), (0.8, 6.1), (1, 5.6)], 32)
    for x in (1, -1):
        for y in (1, -1):
            p.caged_glow((x * 4.3, y * 4.3, -1.7), (x * 4.3, y * 4.3, 1.7), 0.75, 10, "Accent")
            for z in (1, -1):
                p.turned("Primary", (x * 4.2, y * 4.2, z * 1.6), (x * 4.0, y * 4.0, z * 3.0), [(0, 1.1), (0.5, 1.1), (1, 0.6)], 14)
    for n, face in enumerate(WALLS):
        for turn in range(4):
            p.armor("Primary", on(face, 8.4, turn), corner(), 1.1, chips=(n + turn) % 2)
        # The battle plan: a board below the dock with two arrows.
        p.slab("Primary", on(face, 8.5), box(-4.6, -8.9, 4.6, -6.3, 0.5), 0.9, 0.2, both=True)
        for x in (-2.4, 1.6):
            arrow = [(-1.7, -0.4), (0.2, -0.4), (0.2, -0.9), (1.6, 0), (0.2, 0.9), (0.2, 0.4), (-1.7, 0.4)]
            p.slab("Accent", on(face, 9.35, 0, x, -7.6), arrow, 0.25, 0.06)
    # Hatches on the roof and the floor.
    for turn in range(4):
        p.armor("Primary", on(BOTTOM, 8.4, turn), corner(), 1.0)
        p.armor("Primary", on(TOP, 8.4, turn), corner(3.4), 1.0, chips=turn % 2)
    # The periscope, down at the corner until someone needs it.
    p.turned("Primary", (-6.6, 6.6, 8.8), (-6.6, 6.6, 9.95), [(0, 1.5), (0.3, 1.5), (0.4, 1.15), (0.9, 1.15), (1, 0.95)], 18)
    p.turned("Detail", (-6.6, 7.4, 9.55), (-6.6, 8.0, 9.55), [(0, 0.3), (0.7, 0.3), (1, 0.2)], 12)
    # Cable trunks up the corners.
    for x in (1, -1):
        for y in (1, -1):
            for k in (-0.75, 0.75):
                a, b = Vector((x * 9.05, y * 9.05, -6.4)), Vector((x * 9.05, y * 9.05, 6.4))
                shift = Vector((x * k, -y * k, 0)) * 0.7
                p.turned("Detail", a + shift, b + shift, [(0, 0.3), (1, 0.3)], 10)
            for z in (-5.0, 0.0, 5.0):
                p.slab("Primary", on(TOP, z - 0.5), [(x * u, y * v) for u, v in ((8.2, 9.75), (9.75, 8.2), (8.4, 7.6), (7.6, 8.4))][:: x * y * -1], 1.0, 0.15, both=True)
    return p
