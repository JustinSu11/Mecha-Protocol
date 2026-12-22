"""The plain leg in the approved look: the shapes of kit/quadleg.py on a leg that stands straight under the mech.

The game cuts it at the knee, in the middle of the block, and at the ankle, 7 studs over the sole. The front is +Y."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, box, frame
from kit.shell import chips, plating, shell

SIZE = (12, 16, 50)
S = 43 / 60  # the size of the shells of a quadruped leg
SIDE, FRONT, UP = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
KNEE, SOLE = Vector((0, 0, 0)), -25
BLADE = [Vector(q) for q in ((0, 6.5, 14.2), (0, 5.4, 8.2), (0, 4.1, 0.5), (0, 2.6, -8.0), (0, 0.5, -15.4))]
WIDTHS = [(0.35, 0.4), (1.9, 1.7), (3.7, 2.9), (4.25, 3.2), (3.7, 3.0), (3.0, 2.8)]
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def block(p, y0, y1, w, z0, z1, cut=0.3):
    p.loft("Hardware", Matrix.Identity(4), [[(x, y, z) for x, y in box(-w, y0, w, y1, cut)] for z in (z0, z1)])


def thigh(p, grade, wide):
    # The hip: a disc under the mech, and a round joint across it.
    p.turned("Hardware", (0, 0, 25), (0, 0, 22.6), [(0, 4.4), (0.4, 4.4), (0.5, 3.7), (1, 3.4)], 28)
    p.ring_of_bolts(frame((0, 0, 24.0), SIDE, FRONT), 3.9, 8, 0.05, 0.28)
    p.joint((-3.9, 0, 20.4), (3.9, 0, 20.4), 2.2)
    block(p, -1.3, 1.3, 1.5, 0, 23)
    line = [Vector((0, -0.6, 21.0)), Vector((0, -0.4, 13)), Vector((0, -1.0, 3.8))]
    shell(p, "Primary", line, [(2.5 * wide, 2.2), (3.5 * wide, 3.0), (3.2 * wide, 2.7), (2.0 * wide, 1.7)], FRONT, side=SIDE)
    block(p, -4.8, 0, 1.9, 17.4, 18.8)
    for x in (-1.3, 1.3):
        p.piston((x, -4.2, 18.1), (x, -3.2, 2.0), 0.62)
    chips(p, round(WEAR[grade - 1] * 0.25), 5)


def shin(p, grade, wide):
    r = 3.7 * S
    for s in (1, -1):
        p.turned("Hardware", KNEE, KNEE + SIDE * (s * 4.9), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.9, r * 0.54), (0.9, r * 0.22), (1, r * 0.19)], 28)
        p.ring_of_bolts(frame(SIDE * (s * 4.72), FRONT * s, UP), r * 0.7, 6, 0.05, 0.22)
        p.turned("Accent", SIDE * (s * 4.55), SIDE * (s * 4.95), [(0, r * 0.46), (0.7, r * 0.46), (1, r * 0.38)], 20)
    block(p, -1.4, 1.2, 1.35, -18.6, 1.5)
    block(p, -3.0, 0, 1.9, -12.8, -11.6)
    for x in (-1.45, 1.45):
        p.piston((x, -2.0, -1.4), (x, -2.4, -12.2), 0.55)
    p.hose([(2.3, -1.6, 1.0), (2.7, -2.6, -4), (2.0, -2.2, -9), (1.2, -1.2, -13)], 0.26)
    widths = [(a * wide, b) for a, b in WIDTHS]
    plating(p, grade, BLADE, widths, FRONT, 0.35, side=SIDE)
    shell(p, "Primary" if grade == 1 else "Secondary", [q + FRONT * 0.45 for q in BLADE], [(a * 0.5, b * 0.95) for a, b in widths], FRONT, 0.47, 0.70, SIDE)
    if grade >= 7:
        for s in (1, -1):
            w = s * wide
            shell(p, "Accent", [(w * 1.5, 5.2, 11.6), (w * 3.35, 4.2, 4.6), (w * 3.75, 2.9, -6.0)], [(0.25, 1.15), (0.43, 1.85), (0.22, 0.6)], FRONT, side=SIDE)
    p.turned("Accent", (0, 0.2, -14.9), (0, 0, -17.2), [(0, 2.95 * wide), (0.1, 3.2 * wide), (0.85, 3.2 * wide), (1, 2.9 * wide)], 8)
    chips(p, round(WEAR[grade - 1] * 0.6), 3)
    if grade == 1:
        chips(p, round(WEAR[0] * 0.25), 4, "Secondary")


def foot(p, grade, wide):
    p.turned("Hardware", (0, 0, -17.0), (0, 0, -22.0), [(0, 2.6), (0.12, 2.95), (0.3, 2.95), (0.36, 2.5), (0.46, 2.5), (0.52, 2.9), (0.8, 2.7), (1, 1.7)], 20)
    root = Vector((0, 0, -20.6))
    # Two claws in front and one behind, turned so that all three stay in the block.
    for a in (math.radians(58), math.radians(122), math.radians(270)):
        o = Vector((math.cos(a) * wide, math.sin(a), 0))
        end = root + o * 5.0
        p.horn("Hardware", [root + o * 0.7, root + o * 3.6 + Vector((0, 0, -1.4)), Vector((end.x, end.y, SOLE + 0.35))], [1.75, 1.65, 0.8], 6, 0.85)
        p.horn("Primary", [root + o * 1.7 + Vector((0, 0, 1.3)), root + o * 4.7 + Vector((0, 0, -0.3)), root + o * 5.6 + Vector((0, 0, -2.6))], [1.1, 1.45, 0.85], 6, 0.7)
    chips(p, round(WEAR[grade - 1] * 0.15), 9)


def leg(name, grade, wide=1.0):
    """`wide` shows the style: thin for a Sprinter, thick for a Hauler."""
    p = Part(name, SIZE, 7)
    p.bevel = 0.16
    with p.piece("Thigh"):
        thigh(p, grade, wide)
    with p.piece("Shin"):
        shin(p, grade, wide)
    with p.piece("Foot"):
        foot(p, grade, wide)
    return p
