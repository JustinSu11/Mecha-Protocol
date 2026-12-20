"""Untouchable: the Forbidden shield. A flawless silver lens that nothing has ever scratched, held by claws in a ring of broken slate."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.dish import aim, base, spot
from kit.kit import Part

GRADE = "Forbidden"
GLOW = "#8f99ad"


def build():
    p = Part("ForbiddenShield", (14, 14, 14), seed=912)
    base(p)
    p.shared.add("Glow")
    r = p.random
    at = aim((0, 0.4, 0.95), 0.12)
    # The lens: one smooth curve on both sides. It is the only smooth thing on the part.
    lens = [(0.5 - 0.5 * math.cos(math.pi * i / 16), max(3.5 * math.sin(math.pi * i / 16) ** 0.75, 0.05)) for i in range(17)]
    p.turned("Glow", at @ Vector((0, 0, -1.1)), at @ Vector((0, 0, 1.3)), lens, 56)
    # A broken ring of slate. It is open at one side.
    start = 1.35
    for i in range(9):
        a = 2 * math.pi * i / 11 + start
        wide, far = r.uniform(0.2, 0.25), r.uniform(4.9, 5.3)
        ends = ((4.0, a - wide), (far, a - wide * 1.05), (far + 0.25, a), (far - 0.3, a + wide), (4.0, a + wide))
        place = at @ Matrix.Translation((0, 0, -0.9 + r.uniform(-0.2, 0.2)))
        p.slab("Primary", place, [tuple(spot(q, d).xy) for q, d in ends], r.uniform(1.5, 2.0), 0.25, both=True)
    p.horn("Primary", [at @ spot(4.6, 2 * math.pi * i / 22 + start - 0.15, -0.8) for i in range(18)], [0.3, 0.5, 0.5, 0.5, 0.3], 8)
    # Claws of bone stop just short of the lens on the front, and grip its edge from behind.
    for i in range(5):
        a = 2 * math.pi * (i * 2 + 0.5) / 11 + start
        p.horn("Accent", [at @ spot(*v) for v in ((5.1, a, -0.6), (5.2, a, 0.9), (4.3, a, 1.9), (3.0, a, 1.35))], [0.55, 0.6, 0.42, 0.06], 10, 0.85)
        p.horn("Accent", [at @ spot(*v) for v in ((4.6, a, -0.9), (4.0, a, -1.2), (2.9, a, -0.75))], [0.45, 0.4, 0.15], 10)
    # Two pieces of the ring broke off. Bone holds them.
    for turn, far in ((9.1, 5.9), (10.2, 5.9)):
        a = 2 * math.pi * turn / 11 + start
        piece = [tuple(spot(q, d).xy) for q, d in ((4.9, a - 0.14), (far, a - 0.12), (far + 0.1, a + 0.1), (5.1, a + 0.15))]
        p.slab("Primary", at @ Matrix.Translation((0, 0, -0.6)), piece, 1.2, 0.2, both=True)
        near = a - 0.55 if turn < 10 else a + 0.5
        p.horn("Accent", [at @ spot(4.6, near, -0.6), at @ spot(5.0, (a + near) / 2, -0.6), at @ spot(5.4, a, -0.2)], [0.3, 0.25, 0.2], 8)
    # The arms: two curved horns of slate from the base, with thorns, and a spine of bone behind.
    for s in (1, -1):
        p.horn("Primary", [(s * 1.6, -1.0, -3.0), (s * 4.4, -1.6, -2.6), (s * 5.8, -1.0, -0.6), (s * 5.2, -0.4, 1.4)], [1.2, 1.1, 0.8, 0.5], 6)
        for x, z in ((3.6, -2.6), (5.2, -1.7), (5.7, -0.3)):
            p.horn("Accent", [(s * x, -1.4, z), (s * (x + 0.4), -2.4, z + 0.3), (s * (x + 0.3), -3.4, z + 1.2)], [0.45, 0.35, 0.05], 8)
    p.horn("Accent", [(0, -2.2, -2.9), (0, -3.0, -0.8), (0, -1.9, 1.0), at @ spot(4.6, math.pi * 1.5, -0.8)], [0.7, 0.6, 0.5, 0.4], 10)
    # Shards of slate around the collar.
    for i in range(7):
        shard = on(TOP, -3.2) @ Matrix.Rotation(2 * math.pi * i / 7, 4, "Z")
        p.slab("Primary", shard, [(1.8, -1.2), (4.6, -0.9), (5.0, 0.2), (4.2, 1.1), (1.8, 1.2)], r.uniform(0.8, 1.2), 0.25, both=True)
    return p
