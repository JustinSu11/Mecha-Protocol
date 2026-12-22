"""The quadruped leg of the row Justin approved on 2026-12-22, see docs/references/mech-look/rarity-row.jpg.

Everything here is built at the size of that row, with the hip at the origin, the foot at x 43 and the ground at z -30. `fit`
then scales it evenly into the block. Never squeeze it into another block, or the long slanted blade turns into a column."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, along, box, frame
from kit.shell import chips, plating, shell

SIZE = (40, 18, 43)
SCALE = 43 / 60  # from the hip to the ground is half the block
FIT = Matrix.Translation((-17.19, 0, 0)) @ Matrix.Scale(SCALE, 4)
HIP, KNEE, ANKLE = Vector((0, 0, 0)), Vector((21, 0, 11)), Vector((41, 0, -19))
OUT = Vector((1, 0, 0.6))
BLADE = [Vector(q) for q in ((12.5, 0, 25.5), (22.5, 0, 18.0), (31.8, 0, 4.0), (41.0, 0, -14.5))]
WIDTHS = [(0.7, 0.9), (3.4, 3.2), (5.3, 5.0), (5.7, 5.2), (4.9, 4.7), (4.3, 4.4)]
CUFF, DOWN = Vector((41.0, 0, -13.5)), Vector((0.36, 0, -1)).normalized()
# Chips of bare metal on the thigh, the shin and the foot, for each grade.
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def new(name, seed=7):
    p = Part(name, SIZE, seed)
    p.bevel = 0.22 * SCALE
    return p


def thigh(p, grade):
    """Call it inside `p.piece("Thigh")`."""
    p.joint((0, -3.6, 0), (0, 3.6, 0), 3.7)
    p.joint((0, 3.6, 0), (0, -4.2, 0), 2.6)
    way = (KNEE - HIP).normalized()
    p.loft("Hardware", along(HIP, KNEE, (0, 1, 0)), [[(a, b, z) for a, b in box(-1.7, -1.5, 1.7, 1.5, 0.5)] for z in (0, (KNEE - HIP).length)])
    line = [HIP + way * 2.6 + Vector((-0.2, 0, 0.8)), HIP + way * 12 + Vector((0, 0, 1.8)), KNEE - way * 3.6 + Vector((0, 0, 0.8))]
    shell(p, "Primary", line, [(4.2, 3.8), (5.2, 4.8), (4.6, 4.4), (3.4, 3.2)], (-0.4, 0, 1))
    for y in (-1.7, 1.7):
        p.piston(HIP + Vector((3.2, y, -3.2)), KNEE + Vector((-1.5, y, -3.4)), 0.85)
    # The bracket under the hip that both pistons hang from.
    p.loft("Hardware", Matrix.Identity(4), [[(3.2 + a, b, z) for a, b in box(-0.8, -0.8, 0.8, 0.8, 0.25)] for z in (-3.6, 1.0)])
    p.turned("Hardware", (3.2, -2.3, -3.2), (3.2, 2.3, -3.2), [(0, 0.5), (0.1, 0.6), (0.9, 0.6), (1, 0.5)], 14)
    chips(p, round(WEAR[grade - 1] * 0.25), 5)


def shin(p, grade):
    """The knee, the frame, the blade and the cuff. Call it inside `p.piece("Shin")`. Returns where to build on the blade."""
    for s in (1, -1):
        p.turned("Hardware", KNEE, KNEE + Vector((0, s * 4.7, 0)), [(0, 3.7), (0.55, 3.7), (0.6, 3.2), (0.72, 3.2), (0.76, 3.6), (0.95, 3.6), (1, 3.2), (1, 2.1), (0.9, 2.0), (0.9, 0.8), (1, 0.7)], 28)
        p.ring_of_bolts(frame(KNEE + Vector((0, s * 4.45, 0)), (-s, 0, 0), (0, 0, 1)), 2.6, 6, 0.1, 0.3)
        p.turned("Accent", KNEE + Vector((0, s * 4.2, 0)), KNEE + Vector((0, s * 4.6, 0)), [(0, 1.7), (0.7, 1.7), (1, 1.4)], 20)
    p.loft("Hardware", along(KNEE, ANKLE, (0, 1, 0)), [[(a * k, b * k, z) for a, b in box(-1.8, -1.6, 1.8, 1.6, 0.5)] for z, k in ((-3, 1), (20, 1), ((ANKLE - KNEE).length, 1.1))])
    for y in (-2.2, 2.2):
        p.piston(KNEE + Vector((-0.5, y, -3.6)), KNEE.lerp(ANKLE, 0.62) + Vector((-3.0, y, -1.8)), 0.75)
    p.hose([KNEE + Vector((-2.5, 3.1, 2.5)), KNEE + Vector((1, 3.5, -5)), KNEE.lerp(ANKLE, 0.4) + Vector((-2.4, 2.6, -2)), KNEE.lerp(ANKLE, 0.7) + Vector((-1.6, 1.8, -1))], 0.36)
    place = plating(p, grade, BLADE, WIDTHS, OUT, 2.0)
    # A second plate on the calm front.
    shell(p, "Primary" if grade == 1 else "Secondary", [q + OUT * 0.62 for q in BLADE], [(a * 0.5, b * 0.95) for a, b in WIDTHS], OUT, 0.47, 0.70)
    if grade >= 7:
        for s in (1, -1):
            shell(p, "Accent", [(17, s * 3.0, 24), (27, s * 5.2, 15), (35, s * 5.0, 1)], [(0.35, 1.6), (0.6, 2.6), (0.3, 0.8)], OUT)
    p.turned("Accent", CUFF, CUFF + DOWN * 3.2, [(0, 4.1), (0.1, 4.45), (0.85, 4.45), (1, 4.0)], 8)
    chips(p, round(WEAR[grade - 1] * 0.6), 3)
    if grade == 1:
        chips(p, round(WEAR[0] * 0.25), 4, "Secondary")
    return place


def foot(p, grade):
    """The collar and the three claws. Call it inside `p.piece("Foot")`."""
    top = CUFF + DOWN * 3.0
    p.turned("Hardware", top, top + DOWN * 6.5, [(0, 3.6), (0.12, 4.1), (0.3, 4.1), (0.36, 3.5), (0.46, 3.5), (0.52, 4.0), (0.8, 3.7), (1, 2.4)], 20)
    root = top + DOWN * 5
    for a in (0, 2.25, -2.25):
        o = Vector((math.cos(a), math.sin(a), 0))
        end = root + o * 5.2
        p.horn("Hardware", [root + o, root + o * 4.2 + Vector((0, 0, -2.2)), Vector((end.x, end.y, -29.86))], [2.4, 2.3, 1.1], 6, 0.85)
        p.horn("Primary", [root + o * 2.4 + Vector((0, 0, 1.8)), root + o * 5.4 + Vector((0, 0, -0.8)), root + o * 6.4 + Vector((0, 0, -4.6))], [1.5, 2.0, 1.2], 6, 0.7)
    chips(p, round(WEAR[grade - 1] * 0.15), 9)


def fit(p):
    """Scales the finished leg into its block. Call it last."""
    for bm in p.mesh.values():
        bm.transform(FIT)
    return p


def leg(name, grade):
    """The plain leg of a grade, as in the row."""
    p = new(name)
    with p.piece("Thigh"):
        thigh(p, grade)
    with p.piece("Shin"):
        shin(p, grade)
    with p.piece("Foot"):
        foot(p, grade)
    return p
