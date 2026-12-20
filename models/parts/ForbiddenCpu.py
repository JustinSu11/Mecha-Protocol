"""The Unthinkable: the Forbidden CPU. A shell of slate, broken open at one corner, around a cube inside a cube of purple light."""

import math

from mathutils import Matrix, Vector

from kit.block import FACES, FRONT, RIGHT, TOP, corner, on, skeleton
from kit.kit import Part, box

GRADE = "Forbidden"
GLOW = "#8b3dff"


def build():
    p = Part("ForbiddenCpu", (20, 20, 20), seed=631)
    skeleton(p)
    p.shared.add("Glow")
    r = p.random
    # The cube inside a cube: both have the same corners, so the eye can't tell which one is in front.
    corners = [Vector((x, y, z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    inner = Matrix.Rotation(0.35, 3, (1, 1, 0.4))
    for i, a in enumerate(corners):
        p.horn("Glow", [a * 7.2, a * 5.4, inner @ a * 4.0], [0.34, 0.26, 0.3], 8)
        for b in corners[i + 1 :]:
            if (a - b).length < 2.1:
                p.turned("Glow", a * 6.5, b * 6.5, [(0, 0.34), (0.5, 0.24), (1, 0.34)], 8)
                p.turned("Glow", inner @ a * 4.0, inner @ b * 4.0, [(0, 0.3), (0.5, 0.22), (1, 0.3)], 8)
    # The inner one is solid: a block of slate in the middle of the light.
    p.slab("Primary", inner.to_4x4() @ Matrix.Translation((0, 0, -3.8)), box(-3.8, -3.8, 3.8, 3.8, 0.5), 7.6, 0.5, both=True)
    # The shell. The corner at the front, the right and the top is gone.
    gone = {(0, 1), (1, 0), (4, 0)}
    for n, face in enumerate(FACES):
        for turn in range(4):
            if (n, turn) in gone:
                continue
            reach = r.uniform(0.9, 1.9)
            plate = corner(reach + 0.5, 8.8, r.uniform(1.2, 2.4))
            p.slab("Primary", on(face, 7.4, turn), corner(reach, 8.5, 1.2), 1.1, 0.2, both=True)
            if (n + turn) % 3:
                p.slab("Primary", on(face, 8.3, turn), p.chipped(plate, 2), r.uniform(0.9, 1.5), 0.2)
            else:
                p.armor("Primary", on(face, 8.3, turn), plate, 1.1)
    # Splinters stand around the hole and point into it.
    for face, turn in ((FRONT, 1), (RIGHT, 0), (TOP, 0)):
        at = on(face, 7.9, turn)
        for spot, tip in (((8.3, 2.2), (4.6, 3.4)), ((2.2, 8.3), (3.4, 4.6)), ((8.3, 5.6), (5.6, 4.9))):
            a, b = Vector((*spot, 0)), Vector((*tip, 0.4))
            side = Vector((-(b - a).y, (b - a).x, 0)).normalized() * 0.9
            shard = [a - side, b, a + side]
            p.slab("Primary", at, [(v.x, v.y) for v in shard], 0.9, 0.1, both=True)
    # Claws of bone grip every dock.
    for face in FACES:
        for k in range(4):
            a = math.pi / 2 * k + math.pi / 4
            c, s = math.cos(a), math.sin(a)
            claw = [(c * 6.6, s * 6.6, 8.9), (c * 5.4, s * 5.4, 9.4), (c * 4.2, s * 4.2, 9.4), (c * 3.5, s * 3.5, 9.0)]
            p.horn("Accent", [face @ Vector(v) for v in claw], [0.55, 0.5, 0.36, 0.1], 8, 0.8)
    return p
