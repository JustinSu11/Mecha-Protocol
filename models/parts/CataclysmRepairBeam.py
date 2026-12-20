"""Phoenix Thread: the Cataclysm repair beam. Threads of ember are strung between the rings of the rod, and burnt feathers fan out behind."""

import math

from mathutils import Vector

from kit.kit import Part, box
from kit.mender import HOOPS, base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, cross, flank, right, top

GRADE = "Cataclysm"
GLOW = "#ff5a1f"


def build():
    p = Part("CataclysmRepairBeam", (8, 20, 8), seed=1109)
    base(p, "Long beam", PLATE, PLATE, (2, 2))
    # Nine threads from the collar over the rings to the tip. They cross, like the strings of a loom.
    for i in range(9):
        a = math.tau * i / 9
        spots = []
        for k, (y, r) in enumerate(((4.1, 1.5), (HOOPS[0] + 0.2, 2.0), (HOOPS[1] + 0.2, 1.7), (HOOPS[2] + 0.2, 1.4), (9.75, 0.35))):
            spots.append(Vector((math.cos(a + k * 0.5) * r, y, math.sin(a + k * 0.5) * r)))
        for q, s in zip(spots, spots[1:]):
            p.turned("Glow", q, s, [(0, 0.1), (1, 0.1)], 6)
        p.turned("Accent", spots[0] - Vector((0, 0.5, 0)), spots[0] + Vector((0, 0.15, 0)), [(0, 0.16), (0.3, 0.24), (0.8, 0.24), (1, 0.14)], 10)
    p.turned("Primary", (0, 3.0, 0), (0, 4.0, 0), [(0, 2.0), (0.3, 2.2), (0.7, 2.2), (1, 1.8)], 9)
    # The tail: feathers with burnt, broken ends, in two layers on each side.
    for s in (1, -1):
        for k in range(6):
            t = k / 5
            z0, z1 = 1.6 - t * 3.2, 3.6 - t * 7.2
            out = 2.7 + 0.8 * math.sin(math.pi * t)
            root, tip = Vector((s * 1.7, -3.6, z0)), Vector((s * out, -9.2 + 0.5 * (k % 2), z1))
            middle = root.lerp(tip, 0.5) + Vector((s * 0.5, 0, 0))
            p.horn("Primary", [root, middle, tip], [0.45, 0.72, 0.2], 6, 0.35, (0, 0.2, 1))
            p.horn("Accent", [root + Vector((s * 0.25, 0, 0)), middle + Vector((s * 0.22, 0, 0)), tip + Vector((s * 0.06, 0.3, 0))], [0.14, 0.11, 0.04], 6)
    # The neck and the head of the bird on the roof, looking along the rod.
    p.horn("Primary", [(0, -5.6, 2.7), (0, -2.4, 3.1), (0, 0.6, 3.0), (0, 2.2, 3.15)], [0.6, 0.75, 0.6, 0.65], 6, 0.9, (0, 0, 1))
    p.horn("Accent", [(0, 2.0, 3.2), (0, 3.4, 3.2), (0, 4.5, 2.6)], [0.5, 0.38, 0.05], 6, 0.75, (0, 0, 1))
    for s in (1, -1):
        p.ball("Glow", (s * 0.52, 2.3, 3.4), 0.17, 10)
        for k in range(3):
            p.horn("Accent", [(s * 0.3, 1.6 - k * 0.7, 3.4), (s * 0.6, 0.6 - k * 0.8, 3.8), (s * 0.9, -0.7 - k * 0.9, 3.75)], [0.2, 0.17, 0.03], 6)
    # Torn plates on the body, with a claw in front below.
    p.slab("Primary", bottom(-2.5), p.chipped(box(-1.8, -8.4, 1.8, 2.8, 0.6), 3, 0.6), 0.8, 0.2)
    for k in range(3):
        x = (k - 1) * 1.1
        p.horn("Accent", [(x * 0.7, 2.2, -3.1), (x, 4.4, -3.5), (x * 1.2, 6.2, -2.6)], [0.42, 0.36, 0.04], 6)
    flank(p, 1.45, [(-8.8, -1.5), (-7.6, -2.6), (-4.3, -2.4), (-4.3, 2.2), (-6.6, 2.5), (-8.8, 1.4)], 0.6, rivets=False)
    p.slab("Primary", cross(-8.4), p.chipped(box(-2.0, -2.2, 2.0, 2.2, 0.8), 1, 0.5), 0.5, 0.15, both=True)
    for side, sign in SIDES:
        p.slab("Primary", side(1.45 * sign), box(3.0 * sign - 0.6, -1.0, 3.0 * sign + 0.6, 1.0, 0.2), 0.5, 0.12)
    p.slab("Primary", right(-0.4), [(-9.4, 2.3), (-5.4, 2.4), (-5.4, 2.9), (-8.6, 3.7)], 0.8, 0.15, both=True)
    p.slab("Primary", top(2.5), box(-1.7, -8.2, 1.7, 1.8, 0.5), 0.3, 0.1)
    return p
