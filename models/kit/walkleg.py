"""The plain leg in the approved look: a bent, two-legged mech's leg with a heavy thigh, a flared shin and a broad foot.

It shares the finish of kit/quadleg.py, not its outline. The thigh leans forward to the knee, and the shin leans back to the
ankle. The joints are in `LegSkin.SHAPES.Leg`. The front is +Y."""

from mathutils import Matrix, Vector

from kit.kit import Part, box, frame
from kit.shell import chips, plating, shell

SIZE = (12, 16, 50)
SIDE, FRONT, UP = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.0))
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def bar(p, a, b, w, d):
    """A square strut from a to b."""
    p.loft("Hardware", Matrix.Identity(4), [[(x, q.y + y, q.z) for x, y in box(-w, -d, w, d, 0.3)] for q in (a, b)])


def hub(p, at, half, r, cap="Accent"):
    """A round joint across the leg, with a bolted cap on both ends."""
    for s in (1, -1):
        p.turned("Hardware", at, at + SIDE * (s * half), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.5)], 28)
        p.ring_of_bolts(frame(at + SIDE * (s * (half - 0.18)), FRONT * s, UP), r * 0.72, 6, 0.05, 0.22)
        p.turned(cap, at + SIDE * (s * half * 0.84), at + SIDE * (s * (half + 0.02)), [(0, r * 0.46), (0.85, r * 0.46), (1, r * 0.38)], 20)


def thigh(p, grade, wide):
    p.turned("Hardware", (0, 0, 25), (0, 0, 22.8), [(0, 4.6), (0.4, 4.6), (0.5, 3.9), (1, 3.6)], 28)
    p.ring_of_bolts(frame((0, 0, 24.1), SIDE, FRONT), 4.1, 8, 0.05, 0.28)
    bar(p, Vector((0, -0.6, 23)), HIP, 2.2, 2.0)
    hub(p, HIP, 5.5, 3.1)
    bar(p, HIP, KNEE, 1.7, 1.5)
    # One heavy shell in front of the thigh, widest near the hip, and a flat plate low on it.
    line = [Vector((0, 0.6, 22.6)), Vector((0, 1.7, 17)), Vector((0, 2.9, 10.5)), Vector((0, 3.5, 5.4))]
    sizes = [(3.3 * wide, 1.9), (4.9 * wide, 3.5), (4.5 * wide, 3.5), (3.0 * wide, 2.2)]
    shell(p, "Primary", line, sizes, FRONT, side=SIDE)
    shell(p, "Secondary", [q + FRONT * 0.4 for q in line], [(a * 0.5, b * 0.95) for a, b in sizes], FRONT, 0.42, 0.88, SIDE)
    for x in (-1.7, 1.7):
        p.piston((x, -4.6, 17.0), (x, -1.6, 4.2), 0.7)
    bar(p, Vector((0, -4.4, 16.4)), Vector((0, -4.4, 17.8)), 2.6, 1.1)
    chips(p, round(WEAR[grade - 1] * 0.3), 5)


def shin(p, grade, wide):
    hub(p, KNEE, 4.7, 2.9)
    bar(p, KNEE, ANKLE, 1.5, 1.4)
    # The knee cap is a shell of its own.
    cap = [Vector((0, 5.0, 4.6)), Vector((0, 5.6, 1.6)), Vector((0, 4.9, -1.6))]
    shell(p, "Accent", cap, [(1.5 * wide, 0.9), (2.7 * wide, 1.75), (1.9 * wide, 1.0)], FRONT, side=SIDE)
    # The shin flares under the knee and narrows to the ankle.
    line = [Vector((0, 3.6, -2.4)), Vector((0, 3.0, -6.5)), Vector((0, 1.0, -12)), Vector((0, -1.0, -16.6))]
    sizes = [(3.4 * wide, 2.2), (5.0 * wide, 3.7), (4.5 * wide, 3.5), (3.0 * wide, 2.5)]
    plating(p, grade, line, sizes, FRONT, 0.3, side=SIDE)
    # The calf behind it, and one piston down to the heel.
    calf = [Vector((0, -1.0, -1.6)), Vector((0, -2.6, -6.0)), Vector((0, -3.2, -12.5))]
    shell(p, "Primary" if grade == 1 else "Secondary", calf, [(2.2 * wide, 1.2), (3.3 * wide, 2.7), (1.9 * wide, 1.3)], -FRONT, side=SIDE)
    for z in (-4.5, -10.0):
        p.turned("Hardware", (0, 0, z), (0, -3.4, z), [(0, 1.0), (0.5, 1.0), (0.6, 1.3), (1, 1.3)], 16)
    for x in (-1.5, 1.5):
        p.piston((x, -3.4, -11.0), (x, -4.7, -17.6), 0.5)
    if grade >= 7:
        for s in (1, -1):
            w = s * wide
            shell(p, "Accent", [(w * 4.2, 1.5, -2.6), (w * 5.0, 1.0, -7.5), (w * 4.2, -0.6, -14.0)], [(0.22, 0.8), (0.4, 1.7), (0.22, 0.6)], FRONT, side=SIDE)
    chips(p, round(WEAR[grade - 1] * 0.55), 3)
    if grade == 1:
        chips(p, round(WEAR[0] * 0.25), 4, "Secondary")


def foot(p, grade, wide):
    hub(p, ANKLE + UP * -0.9, 3.5, 1.9)
    # A black sole with two toes and a heel, and an armor shell on each.
    for s in (1, -1):
        x = s * 2.35 * wide
        p.horn("Hardware", [(x * 0.7, -2.0, -22.4), (x, 3.2, -23.2), (x * 1.1, 7.2, -23.8)], [2.3, 1.8, 1.2], 6, 0.62)
        shell(p, "Primary", [Vector((x * 0.75, -0.6, -20.6)), Vector((x, 3.4, -21.9)), Vector((x * 1.1, 7.6, -23.8))], [(1.5 * wide, 0.7), (2.1 * wide, 1.25), (1.4 * wide, 0.7)], UP, side=SIDE)
    p.horn("Hardware", [(0, -1.0, -22.4), (0, -4.4, -23.0), (0, -7.1, -23.8)], [2.6, 1.9, 1.15], 6, 0.75)
    shell(p, "Primary", [Vector((0, -3.6, -20.9)), Vector((0, -5.6, -21.9)), Vector((0, -7.4, -23.6))], [(1.7 * wide, 0.7), (2.0 * wide, 1.2), (1.2 * wide, 0.6)], UP, side=SIDE)
    # The guard over the instep.
    shell(p, "Accent", [Vector((0, 0.4, -18.4)), Vector((0, 2.0, -19.9)), Vector((0, 3.4, -21.4))], [(1.6 * wide, 0.7), (2.5 * wide, 1.1), (1.5 * wide, 0.6)], FRONT + UP, side=SIDE)
    chips(p, round(WEAR[grade - 1] * 0.2), 9)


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
