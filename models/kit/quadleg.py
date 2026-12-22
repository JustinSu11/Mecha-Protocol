"""What every quadruped leg shares: the joints from src/shared/LegSkin.luau, the struts, the shells and the claw foot."""

import math

from mathutils import Vector

from kit.kit import Part, along, box, frame
from kit.shell import CHIPS, chips, plating, shell

SIZE = (26, 18, 44)
# The joints of `QuadLeg` in LegSkin, in Blender's axes.
HIP, KNEE, ANKLE = Vector((-13, 0, 11)), Vector((-1, 0, 15)), Vector((7, 0, -14))
SOLE = -22
UP = (0, 0, 1)
OUT = Vector((1, 0, 0.35))
SHIN = [Vector(q) for q in ((-7.6, 0, 21.2), (-1.2, 0, 18.6), (4.0, 0, 9.0), (6.6, 0, -11.0))]
WIDTHS = [(0.4, 0.5), (2.2, 2.2), (4.0, 3.6), (4.4, 3.9), (3.7, 3.4), (3.1, 3.1)]


def strut(p, a, b, w, d):
    p.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-w, -d, w, d, 0.4)] for z in (0, (b - a).length)])


def thigh(p, grade, hub=True):
    """Call it inside `p.piece("Thigh")`."""
    p.turned("Hardware", HIP, HIP + Vector((2.2, 0, 0)), [(0, 4.2), (0.3, 4.2), (0.4, 3.5), (1, 3.1)], 24)
    p.ring_of_bolts(frame(HIP + Vector((0.55, 0, 0)), (0, 1, 0), UP), 3.75, 8, 0.1, 0.32)
    pin = HIP + Vector((3.4, 0, 0))
    p.joint(pin + Vector((0, -3.7, 0)), pin + Vector((0, 3.7, 0)), 3.0)
    strut(p, pin, KNEE, 1.5, 1.4)
    line = (KNEE - pin).normalized()
    shell(p, "Primary", [pin + line * 1.6 + Vector((0, 0, 1)), pin + line * 6 + Vector((0, 0, 1.9)), KNEE - line * 2.2 + Vector((0, 0, 0.6))], [(3.4, 3.0), (4.1, 3.6), (3.8, 3.3), (2.9, 2.5)], UP)
    for y in (-1.6, 1.6):
        p.piston(pin + Vector((1, y, -2.9)), KNEE + Vector((-2.6, y, -3.4)), 0.75)
    chips(p, CHIPS[grade - 1] // 3, 5)


def knee(p, r=3.4):
    """The black hub on both sides of the knee, with a ring in the accent color."""
    for s in (1, -1):
        def at(y, s=s):
            return KNEE + Vector((0, s * y, 0))

        p.turned("Hardware", at(0), at(5.3), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86)], 28)
        p.turned("Accent", at(5.1), at(5.75), [(0, r * 0.52), (0.7, r * 0.52), (1, r * 0.42)], 20)
        p.turned("Hardware", at(5.5), at(6.0), [(0, r * 0.24), (0.7, r * 0.24), (1, r * 0.17)], 12)
        p.ring_of_bolts(frame(at(5.25), (-s, 0, 0), UP), r * 0.68, 6, 0.05, 0.28)


def shin(p, grade, widths=WIDTHS, points=SHIN):
    """The knee, the frame and the long blade. Call it inside `p.piece("Shin")`. Returns where to build on the blade."""
    knee(p)
    strut(p, KNEE + Vector((0, 0, 2)), ANKLE, 1.6, 1.4)
    for y in (-1.9, 1.9):
        p.piston(KNEE + Vector((-1.8, y, -2.6)), KNEE.lerp(ANKLE, 0.68) + Vector((-2.0, y, 0)), 0.65)
        p.hose([KNEE + Vector((-2.4, y * 1.5, 1.5)), KNEE + Vector((-2.6, y * 1.7, -5)), KNEE.lerp(ANKLE, 0.55) + Vector((-1.6, y * 1.2, 0))], 0.3, "Hardware")
    place = plating(p, grade, points, widths, OUT)
    if grade < 10:
        # A second plate on the calm front, like a seam that was bolted over.
        shell(p, "Primary" if grade == 1 else "Secondary", [Vector(q) + OUT * 0.55 for q in points], [(a * 0.5, b * 0.95) for a, b in widths], OUT, 0.5, 0.7)
    cuff(p)
    return place


def cuff(p):
    p.turned("Accent", (6.6, 0, -10.6), (7, 0, -13.2), [(0, 3.5), (0.1, 3.8), (0.85, 3.8), (1, 3.4)], 8)


def foot(p, grade, toes=(1.05, -1.05, math.pi), reach=4.3):
    """The collar and the claws. Call it inside `p.piece("Foot")`."""
    p.turned("Hardware", (7, 0, -13), (7, 0, -18.6), [(0, 2.9), (0.12, 3.4), (0.3, 3.4), (0.36, 2.8), (0.46, 2.8), (0.52, 3.3), (0.8, 3.1), (1, 2.0)], 20)
    for a in toes:
        o = Vector((math.cos(a), math.sin(a), 0))
        root = Vector((7, 0, -17))
        p.horn("Hardware", [root + o, root + o * reach * 0.8 + Vector((0, 0, -1.6)), root + o * reach + Vector((0, 0, SOLE + 17.25))], [2.0, 1.9, 0.95], 6, 0.85)
        p.horn("Primary", [root + o * 2.0 + Vector((0, 0, 1.5)), root + o * reach + Vector((0, 0, -0.4)), root + o * (reach + 0.4) + Vector((0, 0, -3.4))], [1.3, 1.8, 1.0], 6, 0.75)
    chips(p, CHIPS[grade - 1] // 5, 9)


def new(name, seed=1):
    return Part(name, SIZE, seed)
