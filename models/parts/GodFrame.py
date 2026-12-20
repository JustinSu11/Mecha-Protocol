"""Halo Frame: the God frame. Marble columns and golden arches around a truss, with a thin hoop of light tilted through it."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, TOP, WALLS, on, skeleton
from kit.kit import Part, box

GRADE = "God"
GLOW = "#fff3cf"


def build():
    p = Part("GodFrame", (20, 20, 20), seed=661)
    skeleton(p)
    # The hoop leans on six struts of the truss. Its plane misses every dock.
    up, u = Vector((1, 1, 1)).normalized(), Vector((1, -1, 0)).normalized()
    v = up.cross(u)
    rings = []
    for i in range(60):
        out = u * math.cos(math.pi * i / 30) + v * math.sin(math.pi * i / 30)
        rings.append([tuple(out * (9.7 + math.cos(math.pi * k / 4) * 0.3) + up * math.sin(math.pi * k / 4) * 0.3) for k in range(8)])
    p.loft("Glow", Matrix.Identity(4), rings, caps=False)
    for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        c = Vector((x * 8.2, y * 8.2, 0))
        shaft = [(0, 1.7), (0.06, 1.7), (0.08, 1.35), (0.5, 1.45), (0.92, 1.3), (0.94, 1.7), (1, 1.7)]
        p.turned("Primary", c + Vector((0, 0, -6.6)), c + Vector((0, 0, 6.6)), shaft, 18)
        for z in (-5.8, 5.0):
            p.turned("Accent", c + Vector((0, 0, z)), c + Vector((0, 0, z + 0.8)), [(0, 1.3), (0.2, 1.75), (0.8, 1.75), (1, 1.3)], 18)
        for k in range(8):
            rib = c + Vector((math.cos(math.pi * k / 4), math.sin(math.pi * k / 4), 0)) * 1.4
            p.turned("Accent", rib + Vector((0, 0, -4.8)), rib + Vector((0, 0, 4.8)), [(0, 0.05), (0.04, 0.16), (0.96, 0.16), (1, 0.05)], 6)
    for face in WALLS:
        for s in (1, -1):
            # An arch over the dock with a keystone, and the same upside down below it.
            arch = [(math.cos(a) * 6.1, s * (math.sin(a) * 6.3 + 0.6), 8.6) for a in (math.pi * i / 8 for i in range(9))]
            p.horn("Primary", [face @ Vector(q) for q in arch], [0.75], 8, 0.8)
            p.horn("Accent", [face @ (Vector(q) + Vector((0, 0, 0.6))) for q in arch], [0.3], 8)
            key = [(-0.9, 6.1), (0.9, 6.1), (1.3, 8.6), (-1.3, 8.6)]
            p.slab("Primary", on(face, 8.3), [(a, b * s) for a, b in key][::s], 1.3, 0.2, both=True)
            p.slab("Primary", on(face, 8.0, 0, s * 6.6), box(-1.3, -1.0, 1.3, 1.0, 0.3), 1.3, 0.2, both=True)
    # Feathers fan out from the docks on the roof and the floor.
    for face in (TOP, BOTTOM):
        for turn in range(4):
            for k, a in enumerate((0.42, 0.785, 1.15)):
                c, s, long = math.cos(a), math.sin(a), 8.6 if k == 1 else 7.6
                q = [(c * 3.4, s * 3.4, 8.5), (c * 5.8, s * 5.8, 9.1), (c * long, s * long, 8.9)]
                side = on(face, 0, turn).to_3x3() @ Vector((-s, c, 0))
                p.horn("Primary" if k == 1 else "Accent", [on(face, 0, turn) @ Vector(w) for w in q], [0.9, 1.0, 0.1], 6, 0.35, side)
    return p
