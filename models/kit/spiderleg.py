"""The two spider legs in the approved look. Justin saw both on 2026-12-22 and wants both in the game.

`hooked` is closest to the legs of Mech Revolution's mechs: a short thigh to one knee, and one long curved blade that rises above
the knee and drops far outside. `high` is a tall, thin arch: a long thigh blade that overhangs a high knee, and one scythe below it.
Both stand on a black ankle and a single point, in a block 30 studs out, 12 deep and 40 high, with the hip halfway up."""

from mathutils import Matrix, Vector

from kit.kit import Part, along, box, frame
from kit.shell import chips, plating, shell

SIZE = (30, 12, 40)
HIP = Vector((-12.8, 0, 0))
HOOKED_KNEE, HOOKED_ANKLE, HOOKED_TIP = Vector((-1.0, 0, 6.6)), Vector((12.0, 0, -13.2)), Vector((14.0, 0, -20))
OUT = Vector((1, 0, 0.5))
HOOKED_BLADE = [Vector(q) for q in ((-6.6, 0, 18.6), (0.4, 0, 13.0), (6.6, 0, 2.8), (12.0, 0, -11.0))]
HOOKED_WIDTHS = [(0.25, 0.35), (2.1, 2.0), (3.7, 3.5), (3.9, 3.6), (3.2, 3.0), (2.4, 2.4)]
HIGH_KNEE, HIGH_ANKLE, HIGH_TIP = Vector((1.5, 0, 13.6)), Vector((11.2, 0, -6.5)), Vector((14.2, 0, -20))
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def strut(p, a, b, w, k=1.0):
    p.loft("Hardware", along(a, b, (0, 1, 0)), [[(x * s, y * s, z) for x, y in box(-w, -w, w, w, 0.3)] for z, s in ((0, 1), ((b - a).length, k))])


def hub(p, at, half, r):
    for s in (1, -1):
        p.turned("Hardware", at, at + Vector((0, s * half, 0)), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.5)], 28)
        p.ring_of_bolts(frame(at + Vector((0, s * (half - 0.16), 0)), (-s, 0, 0), (0, 0, 1)), r * 0.72, 6, 0.05, 0.2)
        p.turned("Accent", at + Vector((0, s * half * 0.84, 0)), at + Vector((0, s * (half + 0.02), 0)), [(0, r * 0.45), (0.7, r * 0.45), (1, r * 0.37)], 20)


def bracket(p, x, z):
    """Holds both pistons under the hip. `x` and `z` are where they start, seen from the hip."""
    p.loft("Hardware", Matrix.Translation(HIP), [[(x + a, b, h) for a, b in box(-0.6, -0.6, 0.6, 0.6, 0.2)] for h in (z - 0.3, 0.8)])
    p.turned("Hardware", HIP + Vector((x, -1.6, z)), HIP + Vector((x, 1.6, z)), [(0, 0.35), (0.1, 0.42), (0.9, 0.42), (1, 0.35)], 14)


def hooked_thigh(p, grade):
    p.joint(HIP + Vector((0, -2.6, 0)), HIP + Vector((0, 2.6, 0)), 2.0)
    way = (HOOKED_KNEE - HIP).normalized()
    up = Vector((-way.z, 0, way.x))
    strut(p, HIP, HOOKED_KNEE, 1.05)
    # The thigh is a shell too, arched over its top.
    shell(p, "Primary", [HIP + way * 1.4 + up * 0.6, HIP + way * 7 + up * 1.9, HOOKED_KNEE - way * 2.2 + up * 0.7], [(2.2, 1.9), (3.4, 3.4), (3.0, 2.9), (1.8, 1.4)], up)
    for y in (-1.1, 1.1):
        p.piston(HIP + Vector((1.6, y, -1.7)), HOOKED_KNEE + Vector((-0.6, y, -2.0)), 0.5)
    bracket(p, 1.6, -1.7)
    chips(p, round(WEAR[grade - 1] * 0.2), 5)


def hooked_shin(p, grade):
    hub(p, HOOKED_KNEE, 3.3, 2.35)
    strut(p, HOOKED_KNEE, HOOKED_ANKLE, 1.1, 0.95)
    for y in (-1.4, 1.4):
        p.piston(HOOKED_KNEE + Vector((-0.4, y, -2.3)), HOOKED_KNEE.lerp(HOOKED_ANKLE, 0.66) + Vector((-1.7, y, -1.1)), 0.45)
    plating(p, grade, HOOKED_BLADE, HOOKED_WIDTHS, OUT, 1.1)
    shell(p, "Primary" if grade == 1 else "Secondary", [q + OUT * 0.35 for q in HOOKED_BLADE], [(a * 0.42, b * 0.96) for a, b in HOOKED_WIDTHS], OUT, 0.5, 0.78)
    if grade >= 7:
        for s in (1, -1):
            shell(p, "Accent", [(-2.6, s * 2.1, 16.0), (4.0, s * 4.0, 8.6), (8.0, s * 3.9, -1.0)], [(0.2, 0.8), (0.36, 1.6), (0.2, 0.5)], OUT)
    chips(p, round(WEAR[grade - 1] * 0.5), 3)
    if grade == 1:
        chips(p, round(WEAR[0] * 0.2), 4, "Secondary")


def hooked_foot(p, grade):
    """A black ankle between two colored plates, and one point."""
    hub(p, HOOKED_ANKLE, 2.2, 1.9)
    for s in (1, -1):
        shell(p, "Accent", [HOOKED_ANKLE + Vector((-0.4, s * 2.3, 2.2)), HOOKED_ANKLE + Vector((0.4, s * 2.6, -0.6)), HOOKED_ANKLE + Vector((1.2, s * 1.7, -3.6))], [(0.9, 0.35), (1.6, 0.55), (0.5, 0.25)], (0, s, 0), side=(1, 0, 0))
    p.horn("Hardware", [HOOKED_ANKLE + Vector((0.2, 0, -0.6)), HOOKED_ANKLE.lerp(HOOKED_TIP, 0.55), HOOKED_TIP + Vector((-0.1, 0, 0.12))], [1.9, 1.5, 0.35], 6, 0.85)
    shell(p, "Primary", [HOOKED_ANKLE + Vector((1.5, 0, 0.6)), HOOKED_ANKLE + Vector((2.0, 0, -2.0)), HOOKED_ANKLE + Vector((2.1, 0, -5.4))], [(1.1, 0.5), (1.6, 0.9), (0.35, 0.3)], OUT)
    chips(p, round(WEAR[grade - 1] * 0.1), 9)


def high_thigh(p, grade):
    p.joint(HIP + Vector((0, -2.6, 0)), HIP + Vector((0, 2.6, 0)), 2.0)
    way = (HIGH_KNEE - HIP).normalized()
    up = Vector((-way.z, 0, way.x))
    strut(p, HIP, HIGH_KNEE, 1.0)
    line = [HIP + way * 1.2 + up * 1.0, HIP + way * 9 + up * 2.6, HIP + way * 17 + up * 2.7, HIGH_KNEE + Vector((5.2, 0, 3.4))]
    plating(p, grade, line, [(1.7, 1.4), (2.9, 2.5), (2.9, 2.4), (2.2, 1.8), (0.25, 0.3)], up, 0.9)
    for y in (-1.1, 1.1):
        p.piston(HIP + Vector((2.0, y, -1.5)), HIGH_KNEE + Vector((-2.6, y, -4.6)), 0.5)
    bracket(p, 2.0, -1.5)
    chips(p, round(WEAR[grade - 1] * 0.35), 5)


def high_shin(p, grade):
    hub(p, HIGH_KNEE, 3.0, 2.0)
    strut(p, HIGH_KNEE, HIGH_ANKLE, 0.95, 0.85)
    out = Vector((1, 0, 0.45))
    line = [HIGH_KNEE + Vector((2.6, 0, -1.6)), Vector((8.4, 0, 4.5)), Vector((11.6, 0, -2.0)), Vector((12.9, 0, -8.0))]
    sizes = [(1.0, 0.8), (2.3, 2.1), (2.4, 2.1), (1.7, 1.6)]
    shell(p, "Secondary" if grade == 1 else "Primary", line, sizes, out)
    for y in (-1.2, 1.2):
        p.piston(HIGH_KNEE + Vector((-0.6, y, -1.7)), HIGH_KNEE.lerp(HIGH_ANKLE, 0.72) + Vector((-0.8, y * 0.8, -0.4)), 0.4)
    if grade >= 7:
        for s in (1, -1):
            shell(p, "Accent", [(6.0, s * 1.9, 9.4), (9.6, s * 2.8, 2.6), (11.8, s * 2.2, -4.5)], [(0.2, 0.5), (0.32, 1.1), (0.2, 0.4)], out)
    chips(p, round(WEAR[grade - 1] * 0.3), 3)


def high_foot(p, grade):
    hub(p, HIGH_ANKLE, 2.0, 1.6)
    for s in (1, -1):
        shell(p, "Accent", [HIGH_ANKLE + Vector((0, s * 2.0, 1.8)), HIGH_ANKLE + Vector((0.6, s * 2.2, -1.0)), HIGH_ANKLE + Vector((1.3, s * 1.2, -4.6))], [(0.7, 0.3), (1.3, 0.5), (0.4, 0.25)], (0, s, 0), side=(1, 0, 0))
    p.horn("Hardware", [HIGH_ANKLE + Vector((0.2, 0, -0.6)), Vector((13.2, 0, -13.5)), HIGH_TIP + Vector((0, 0, 0.12))], [1.6, 1.15, 0.2], 6, 0.8)
    shell(p, "Primary", [HIGH_ANKLE + Vector((1.5, 0, 0)), Vector((13.8, 0, -11.5)), Vector((14.4, 0, -16.8))], [(1.0, 0.5), (1.2, 0.8), (0.2, 0.2)], (1, 0, 0.3))
    chips(p, round(WEAR[grade - 1] * 0.1), 9)


def hooked(name, grade):
    return _leg(name, grade, 0.14, hooked_thigh, hooked_shin, hooked_foot)


def high(name, grade):
    return _leg(name, grade, 0.12, high_thigh, high_shin, high_foot)


def _leg(name, grade, bevel, thigh, shin, foot):
    p = Part(name, SIZE, 7)
    p.bevel = bevel
    for piece, build in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(piece):
            build(p, grade)
    return p
