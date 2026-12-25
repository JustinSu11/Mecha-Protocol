"""The plain leg in the approved look: a bent, two-legged mech's leg with a thigh, a knee, a shin and a broad foot.

Justin said on 2026-12-22 that the shape is right, and that there have to be many different designs, so they don't look copied and
pasted. So each of the twelve picks its own thigh, knee, shin and foot from below. What they share is the finish of
kit/shell.py and the joints of `LegSkin.SHAPES.Leg`. Where the weight sits is what tells them apart from far away, as with the legs
of Armored Core VI. The front is +Y."""

from mathutils import Matrix, Vector

from kit.kit import Part, box, frame
from kit.shell import GROOVE, KEEL, SECTION, SQUARE, chips, plating, shell

SIZE = (12, 16, 50)
SIDE, FRONT, UP = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, -1.6, 19.4)), Vector((0, 2.6, 1.0)), Vector((0, -2.6, -18.0))
WEAR = [150, 120, 95, 75, 60, 50, 22, 20, 18, 0, 0, 0]


def bar(p, a, b, w, d):
    """A square strut from a to b."""
    a, b = Vector(a), Vector(b)
    p.loft("Hardware", Matrix.Identity(4), [[(q.x + x, q.y + y, q.z) for x, y in box(-w, -d, w, d, 0.3)] for q in (a, b)])


def hub(p, at, half, r, cap="Accent"):
    """A round joint across the leg, with a bolted cap on both ends."""
    for s in (1, -1):
        p.turned("Hardware", at, at + SIDE * (s * half), [(0, r), (0.55, r), (0.6, r * 0.86), (0.72, r * 0.86), (0.76, r * 0.97), (0.95, r * 0.97), (1, r * 0.86), (1, r * 0.57), (0.92, r * 0.5)], 28)
        p.ring_of_bolts(frame(at + SIDE * (s * (half - 0.18)), FRONT * s, UP), r * 0.72, 6, 0.05, 0.22)
        p.turned(cap, at + SIDE * (s * half * 0.84), at + SIDE * (s * (half + 0.02)), [(0, r * 0.46), (0.85, r * 0.46), (1, r * 0.38)], 20)


def v(*points):
    """Points of the leg's side view, front and up."""
    return [Vector((0, y, z)) for y, z in points]


def front(p, channel, points, sizes, start=0.0, end=1.0, section=SECTION, out=FRONT):
    return shell(p, channel, points, sizes, out, start, end, SIDE, section)


def flank(p, channel, points, sizes, section=SECTION, start=0.0, end=1.0):
    """A shell on the outside of both flanks. The points are (away from the middle, front, up)."""
    for s in (1, -1):
        shell(p, channel, [Vector((x * s, y, z)) for x, y, z in points], sizes, SIDE * s, start, end, FRONT, section)


def rods(p, x, top, low, r):
    """A pair of pistons, held at the top by a crossbar."""
    for s in (1, -1):
        p.piston((s * x, *top), (s * x, *low), r)
    bar(p, (0, top[0], top[1] - 0.5), (0, top[0], top[1] + 0.8), x + r + 0.2, r + 0.35)
    ahead = 1 if top[0] < 0 else -1
    bar(p, (0, top[0] + ahead * 1.2, top[1] - 0.4), (0, top[0] + ahead * 1.2, top[1] + 0.7), 0.9, 1.4)


# Thighs. Each one hangs from the same socket.


def socket(p, r=3.1, half=5.5):
    p.turned("Hardware", (0, 0, 25), (0, 0, 22.8), [(0, 4.6), (0.4, 4.6), (0.5, 3.9), (1, 3.6)], 28)
    p.ring_of_bolts(frame((0, 0, 24.1), SIDE, FRONT), 4.1, 8, 0.05, 0.28)
    bar(p, Vector((0, -0.6, 23)), HIP, 2.2, 2.0)
    hub(p, HIP, half, r)
    bar(p, HIP, KNEE, 1.7, 1.5)


def thigh_plate(p, grade):
    """One heavy shell in front, widest near the hip, and a flat plate low on it."""
    socket(p)
    line, sizes = v((0.6, 22.6), (1.7, 17), (2.9, 10.5), (3.5, 5.4)), [(3.3, 1.9), (4.9, 3.5), (4.5, 3.5), (3.0, 2.2)]
    front(p, "Primary", line, sizes)
    front(p, "Secondary", [q + FRONT * 0.4 for q in line], [(a * 0.5, b * 0.95) for a, b in sizes], 0.42, 0.88)
    rods(p, 1.7, (-4.6, 17.0), (-1.6, 4.2), 0.7)


def thigh_box(p, grade):
    """A big square block that carries the weight, and hardly a taper."""
    socket(p, 2.8, 5.0)
    line = v((1.0, 22.4), (1.9, 17), (2.7, 11), (3.2, 5.6))
    front(p, "Primary", line, [(5.2, 4.4), (5.7, 5.0), (5.7, 5.0), (5.0, 4.2)], 0, 0.74, SQUARE)
    front(p, "Secondary", line, [(5.0, 4.0), (5.4, 4.6), (5.4, 4.6), (4.7, 3.8)], 0.77, 1, SQUARE)
    front(p, "Accent", [q + FRONT * 1.0 for q in line], [(1.6, 4.0), (1.7, 4.4), (1.7, 4.4), (1.5, 3.6)], 0.16, 0.5, SQUARE)
    rods(p, 2.6, (-4.4, 17.2), (-2.0, 4.6), 0.9)


def thigh_stack(p, grade):
    """Three short shells over each other, like the slats of a shutter."""
    socket(p)
    for i, (channel, w, h) in enumerate((("Primary", 5.0, 3.4), ("Secondary", 4.4, 3.1), ("Primary", 3.8, 2.8))):
        z = 22.6 - i * 5.7
        y = 1.0 + i * 1.0
        front(p, channel, v((y - 0.6, z), (y + 0.7, z - 3), (y + 1.5, z - 6.6)), [(w * 0.8, h * 0.6), (w, h), (w * 0.94, h * 1.05)])
    rods(p, 1.5, (-4.3, 16.6), (-1.6, 4.4), 0.8)


def thigh_slim(p, grade):
    """A narrow keel in front of an open frame."""
    socket(p, 2.5, 4.4)
    front(p, "Primary", v((1.2, 22.8), (2.6, 17.5), (3.0, 11), (3.4, 5.2)), [(2.0, 1.4), (3.2, 3.6), (2.6, 2.8), (1.5, 1.3)], section=KEEL)
    for s in (1, -1):
        p.horn("Hardware", [(s * 2.4, -2.6, 17.4), (s * 2.9, -2.4, 11.5), (s * 2.2, 0.6, 3.4)], [0.8, 0.65, 0.7], 8)
    flank(p, "Secondary", [(2.7, -1.6, 17.0), (3.3, -1.4, 12.0), (2.8, 0.4, 6.4)], [(0.7, 0.5), (1.3, 0.9), (0.6, 0.5)])
    rods(p, 1.0, (-4.0, 16.4), (-1.4, 4.0), 0.6)


def thigh_skirt(p, grade):
    """Narrow at the hip, and it flares out over the knee."""
    socket(p)
    line = v((0.8, 22.6), (1.5, 17), (2.8, 10.5), (4.3, 4.6))
    front(p, "Primary", line, [(2.8, 1.8), (3.7, 2.6), (4.9, 3.0), (5.7, 2.9)], 0, 1, GROOVE)
    flank(p, "Secondary", [(3.6, -1.8, 16.2), (4.6, -0.6, 10.5), (5.1, 0.6, 5.0)], [(1.2, 0.6), (2.2, 1.0), (2.5, 0.8)])
    rods(p, 1.7, (-4.5, 17.0), (-1.7, 4.4), 0.7)


def thigh_mass(p, grade):
    """A haunch: most of the weight sits high and at the back, and it runs out in a thin end above the knee."""
    socket(p, 2.7, 5.2)
    front(p, "Primary", v((1.4, 23.2), (3.2, 18), (3.4, 11.5), (3.3, 5.4)), [(3.8, 2.4), (5.4, 4.1), (4.0, 3.2), (2.1, 1.7)])
    front(p, "Secondary", v((-2.4, 21.8), (-3.4, 16.4), (-1.6, 9.6)), [(3.0, 1.9), (4.8, 3.5), (2.2, 1.4)], out=-FRONT)
    bar(p, (0, -3.0, 14.0), (0, -1.0, 15.4), 1.6, 1.4)
    rods(p, 1.2, (-3.4, 12.0), (-1.5, 3.6), 0.6)


def thigh_guard(p, grade):
    """A round guard over the hip, and a slim shell below it."""
    socket(p, 2.6, 4.6)
    front(p, "Primary", v((2.6, 13.6), (3.4, 9.2), (3.5, 5.0)), [(3.3, 2.3), (3.6, 2.9), (2.2, 1.7)], section=KEEL)
    flank(p, "Primary", [(3.4, -1.0, 23.4), (4.0, -0.8, 19.8), (3.9, 0.8, 12.4)], [(2.4, 1.0), (4.4, 1.9), (0.5, 0.5)], KEEL)
    front(p, "Secondary", v((1.0, 22.8), (2.5, 19), (3.0, 14.4)), [(2.7, 1.7), (3.4, 2.7), (2.6, 2.0)])
    rods(p, 1.3, (-4.2, 15.6), (-1.5, 4.0), 0.65)


def thigh_yoke(p, grade):
    """Two thick slabs on the flanks, and one big cylinder in front between them."""
    socket(p, 2.6, 4.6)
    flank(p, "Primary", [(3.3, -0.6, 23.0), (3.8, 0.2, 17.0), (3.8, 1.0, 11.0), (3.4, 1.8, 5.2)], [(3.4, 1.7), (4.6, 2.1), (4.2, 2.1), (2.6, 1.5)], SQUARE)
    a, b = Vector((0, 3.2, 21.6)), Vector((0, 4.6, 6.2))
    p.turned("Secondary", a, a.lerp(b, 0.6), [(0, 1.7), (0.06, 2.3), (0.86, 2.3), (0.9, 2.55), (0.98, 2.55), (1, 2.1)], 28)
    p.turned("Hardware", a.lerp(b, 0.56), b, [(0, 1.3), (0.8, 1.3), (0.83, 1.8), (1, 1.6)], 24)
    for y, z in ((2.0, 20.8), (2.8, 7.0)):
        bar(p, (0, y, z - 0.7), (0, y, z + 0.7), 3.6, 1.7)


def thigh_wrap(p, grade):
    """A fortress wall: huge round shells on the flanks that close over a narrow front."""
    socket(p, 2.6, 4.4)
    flank(p, "Primary", [(3.4, 0.4, 23.6), (3.8, 0.8, 18.0), (3.8, 1.2, 11.5), (3.6, 1.6, 4.2)], [(3.4, 1.5), (5.4, 2.4), (5.2, 2.4), (3.4, 1.7)], SQUARE)
    front(p, "Secondary", v((2.6, 22.0), (4.6, 17.0), (5.0, 11.0), (4.4, 5.6)), [(2.2, 1.4), (2.9, 2.2), (2.9, 2.2), (2.0, 1.4)], section=SQUARE)
    rods(p, 1.6, (-4.4, 16.6), (-1.9, 4.6), 0.8)


def thigh_hammer(p, grade):
    """A short, narrow collar, and below it one enormous block that hangs over the knee."""
    socket(p, 2.9, 5.2)
    front(p, "Secondary", v((0.6, 22.8), (1.5, 19.6), (2.0, 16.4)), [(3.0, 2.0), (3.5, 2.7), (3.5, 2.7)])
    front(p, "Primary", v((1.6, 15.8), (2.6, 11.4), (3.2, 5.4)), [(5.0, 4.0), (5.7, 5.0), (5.5, 4.6)], section=SQUARE)
    calf(p, grade, v((-0.4, 13.8), (-0.6, 10.4), (-0.2, 6.4)), [(4.4, 2.2), (4.8, 2.8), (4.2, 2.2)], "Primary", SQUARE)
    rods(p, 1.5, (-4.0, 17.6), (-2.6, 12.4), 0.8)


def thigh_veil(p, grade):
    """Long, smooth leaves that lie over each other, longest in front."""
    socket(p, 2.5, 3.2)
    flank(p, "Secondary", [(3.2, -1.6, 23.0), (4.1, -1.4, 17.5), (4.4, -0.2, 11.0), (3.4, 0.4, 5.4)], [(1.8, 0.7), (3.0, 1.1), (2.6, 1.0), (0.4, 0.3)])
    front(p, "Primary", v((1.4, 23.4), (3.4, 18.0), (4.6, 11.0), (5.4, 2.4)), [(2.6, 1.6), (3.7, 2.9), (3.2, 2.4), (0.4, 0.35)])
    rods(p, 1.1, (-4.0, 16.2), (-1.5, 4.2), 0.6)


def thigh_fork(p, grade):
    """Two thin blades with nothing between them but the bone."""
    socket(p, 2.3, 4.2)
    for s in (1, -1):
        shell(p, "Primary", [Vector((s * 3.1, y, z)) for y, z in ((0.6, 23.4), (3.2, 18.0), (3.0, 11.5), (4.2, 3.0))], [(1.1, 1.2), (1.6, 4.0), (1.3, 2.8), (0.3, 0.5)], FRONT, side=SIDE, section=KEEL)
        p.horn("Hardware", [(s * 2.0, 0.2, 20.4), (s * 3.0, 1.6, 13.0), (s * 2.4, 2.4, 3.0)], [1.0, 0.8, 0.8], 8)
    front(p, "Accent", v((-2.6, 20.4), (-4.4, 14.8), (-5.8, 8.8)), [(1.4, 0.9), (1.6, 1.4), (0.2, 0.25)], section=KEEL, out=-FRONT)
    bar(p, (0, -3.4, 15.4), (0, -0.6, 16.4), 1.0, 1.0)


# Knees and shins, in the piece `Shin`.


def knee_cap(p, w=1.0, h=1.0):
    front(p, "Accent", v((5.0, 1.6 + 3.0 * h), (5.6, 1.6), (4.9, 1.6 - 3.2 * h)), [(1.5 * w, 0.9), (2.7 * w, 1.75), (1.9 * w, 1.0)])


def knee_blade(p, tall=9.6):
    """A blade that stands up in front of the thigh."""
    front(p, "Accent", v((7.3, tall), (6.4, 4.8), (5.5, 0.4), (4.6, -2.6)), [(0.3, 0.3), (1.6, 1.0), (2.5, 1.9), (1.3, 0.8)], section=KEEL)


def knee_block(p):
    """A square guard with a slot in it."""
    front(p, "Accent", v((4.7, 4.4), (5.3, 1.4), (4.8, -1.8)), [(3.7, 1.7), (4.2, 2.2), (3.8, 1.7)], 0, 0.46, SQUARE)
    front(p, "Accent", v((4.7, 4.4), (5.3, 1.4), (4.8, -1.8)), [(3.7, 1.7), (4.2, 2.2), (3.8, 1.7)], 0.56, 1, SQUARE)
    bar(p, (0, 3.8, -1.2), (0, 3.8, 3.8), 3.0, 1.6)


def knee_shields(p):
    """Two shields on the outside, over the joint."""
    flank(p, "Accent", [(4.0, 0.8, 5.8), (4.2, 2.4, 1.4), (4.0, 2.2, -4.6)], [(1.2, 0.8), (3.5, 1.75), (0.9, 0.7)], KEEL)


def knee_beak(p):
    """A hooked beak that hangs over the shin."""
    front(p, "Accent", v((3.6, 5.2), (5.4, 3.2), (6.3, -0.6), (6.1, -4.6)), [(2.4, 1.2), (3.2, 1.9), (1.9, 1.5), (0.25, 0.3)], section=KEEL)


def strut(p, r=2.9, half=4.7, w=1.5):
    hub(p, KNEE, half, r)
    bar(p, KNEE, ANKLE, w, 1.4)


def calf(p, grade, points, sizes, channel=None, section=SECTION):
    front(p, channel or ("Primary" if grade == 1 else "Secondary"), points, sizes, section=section, out=-FRONT)


def fins(p, grade, x, points):
    """The blades of rare legs."""
    if grade >= 7:
        flank(p, "Accent", [(x * k, y, z) for k, (y, z) in zip((0.92, 1.06, 0.9), points)], [(0.8, 0.25), (1.7, 0.42), (0.6, 0.25)])


def shin_flared(p, grade):
    """It swells under the knee and narrows to the ankle, with a calf behind it."""
    strut(p)
    knee_cap(p)
    plating(p, grade, v((3.6, -2.4), (3.0, -6.5), (1.0, -12), (-1.0, -16.6)), [(3.4, 2.2), (5.0, 3.7), (4.5, 3.5), (3.0, 2.5)], FRONT, 0.3, SIDE)
    calf(p, grade, v((-1.0, -1.6), (-2.6, -6.0), (-3.2, -12.5)), [(2.2, 1.2), (3.3, 2.7), (1.9, 1.3)])
    ties(p, (-4.5, -10.0))
    rods(p, 1.5, (-3.4, -11.6), (-4.7, -17.6), 0.5)
    fins(p, grade, 4.7, [(1.5, -2.6), (1.0, -7.5), (-0.6, -14.0)])


def ties(p, heights, back=-3.4):
    """The pins that hold a calf."""
    for z in heights:
        p.turned("Hardware", (0, 0, z), (0, back, z), [(0, 1.0), (0.5, 1.0), (0.6, 1.3), (1, 1.3)], 16)


def shin_jack(p, grade):
    """A thick screw jack: two square sleeves, and the bare ribbed post between them."""
    strut(p, 3.2, 5.2, 1.8)
    knee_block(p)
    post = [(0, 2.6)]
    for i in range(9):
        post += [(0.08 + i * 0.1, 2.5), (0.11 + i * 0.1, 3.0), (0.15 + i * 0.1, 3.0), (0.17 + i * 0.1, 2.5)]
    p.turned("Hardware", (0, 1.4, -7.5), (0, -1.0, -14.5), [*post, (1, 2.6)], 24)
    front(p, "Primary", v((2.4, -2.8), (1.9, -5.4), (1.2, -8.6)), [(4.9, 4.4), (5.4, 4.8), (5.4, 4.8)], section=SQUARE)
    front(p, "Secondary", v((-0.2, -12.4), (-0.7, -14.4), (-1.3, -16.8)), [(5.0, 4.2), (5.2, 4.4), (4.8, 4.0)], section=SQUARE)
    calf(p, grade, v((-0.4, -2.6), (-1.2, -5.6), (-1.6, -8.4)), [(4.4, 2.6), (4.8, 3.2), (4.6, 3.0)], "Primary", SQUARE)
    calf(p, grade, v((-2.0, -12.6), (-2.6, -14.6), (-3.0, -16.8)), [(4.4, 2.4), (4.6, 2.8), (4.2, 2.4)], "Secondary", SQUARE)


def shin_twin(p, grade):
    """Two slim shells side by side, with a lifting cylinder between them."""
    strut(p, 3.3, 5.2, 0.9)
    p.piston((0, 4.4, -1.6), (0, 0.8, -17.6), 1.35, 0.4)
    bar(p, (0, 3.0, -2.4), (0, 3.0, -0.6), 1.6, 1.9)
    bar(p, (0, -0.6, -17.6), (0, -0.6, -16.2), 3.9, 1.9)
    for s in (1, -1):
        line = [Vector((s * 3.6, y, z)) for y, z in ((3.4, -1.8), (3.0, -6.5), (1.2, -12), (-0.8, -16.8))]
        plating(p, grade, line, [(1.3, 1.6), (2.0, 3.6), (1.9, 3.3), (1.4, 2.0)], FRONT, 0.4, SIDE)
        shell(p, "Primary" if grade == 1 else "Secondary", [Vector((s * 3.6, y, z)) for y, z in ((-0.6, -2.4), (-2.2, -7.0), (-3.0, -13.4))], [(1.1, 0.9), (1.7, 2.2), (1.1, 1.2)], -FRONT, side=SIDE)
        for z in (-5.0, -10.0):
            p.turned("Hardware", (s * 3.5, 1.2, z), (s * 3.5, -2.6, z), [(0, 0.8), (0.6, 0.8), (0.7, 1.0), (1, 1.0)], 14)
        p.horn("Hardware", [(s * 3.4, 2.4, -0.2), (s * 3.5, 0.8, -8.0), (s * 3.3, -1.4, -16.4)], [1.0, 1.0, 1.0], 8)


def shin_keel(p, grade):
    """A thin shin with one sharp edge in front, and a bare tendon behind it."""
    strut(p, 2.4, 4.0, 1.2)
    knee_blade(p)
    plating(p, grade, v((3.8, -2.0), (3.4, -6.5), (1.4, -12), (-1.0, -17.0)), [(2.3, 2.2), (3.5, 4.0), (2.6, 3.2), (1.6, 1.6)], FRONT, 0.3, SIDE, KEEL)
    p.horn("Hardware", [(0, -0.6, -1.0), (0, -2.4, -7.0), (0, -4.3, -17.4)], [1.2, 0.8, 0.9], 10)
    calf(p, grade, v((-0.8, -1.6), (-2.2, -4.6), (-2.5, -8.6)), [(1.7, 0.9), (2.5, 2.0), (1.0, 0.7)])
    ties(p, (-4.6,), -2.6)
    fins(p, grade, 3.3, [(1.8, -3.0), (1.2, -7.0), (-0.2, -13.0)])


def shin_bell(p, grade):
    """Slim under the knee, and it widens all the way down over the foot."""
    strut(p, 2.7, 4.4)
    knee_cap(p, 0.85, 1.25)
    plating(p, grade, v((3.8, -2.6), (2.9, -7.5), (1.4, -13), (0.9, -19.4)), [(2.6, 1.9), (3.4, 2.6), (4.6, 3.5), (5.7, 4.6)], FRONT, 0.3, SIDE)
    calf(p, grade, v((-0.6, -2.0), (-1.9, -7.0), (-2.8, -13), (-3.2, -18.8)), [(1.9, 1.1), (2.7, 1.8), (3.8, 2.4), (5.0, 3.3)])
    ties(p, (-5.0, -11.0), -2.8)


def shin_ram(p, grade):
    """A slim front, and one huge cylinder behind it that drives the heel into the ground."""
    strut(p, 3.0, 4.9)
    knee_block(p)
    front(p, "Secondary", v((3.7, -2.4), (3.1, -7), (1.2, -12.5), (-0.6, -16.6)), [(3.6, 2.0), (4.2, 2.8), (3.8, 2.6), (3.0, 1.9)], section=GROOVE)
    a, b = Vector((0, -3.7, -0.4)), Vector((0, -5.0, -17.4))
    m = a.lerp(b, 0.66)
    p.turned("Primary", a, m, [(0, 2.2), (0.06, 2.8), (0.84, 2.8), (0.88, 3.0), (0.97, 3.0), (1, 2.6)], 28)
    p.turned("Hardware", m - (b - a) * 0.03, b, [(0, 1.5), (0.82, 1.5), (0.84, 2.1), (0.96, 2.1), (1, 1.8)], 24)
    for t in (0.1, 0.48):
        q = a.lerp(b, t)
        p.turned("Accent", q, q + (b - a).normalized() * 1.1, [(0, 2.9), (0.15, 3.05), (0.85, 3.05), (1, 2.9)], 28)
    ties(p, (-3.0, -9.0), -3.0)


def shin_hammer(p, grade):
    """A stack of heavy blocks that get wider toward the ground."""
    strut(p, 2.9, 4.8, 1.7)
    knee_beak(p)
    core = v((2.6, -3.2), (1.6, -8), (0.2, -13), (-0.8, -17.2))
    front(p, "Glow" if grade >= 7 else "Hardware", core, [(3.0, 2.2), (3.6, 2.8), (4.2, 3.4), (4.6, 3.8)], section=SQUARE)
    for i in range(3):
        y, z, w = 2.6 - i * 1.4, -3.4 - i * 4.7, 4.0 + i * 0.8
        front(p, "Secondary" if i == 1 else "Primary", v((y, z), (y - 0.5, z - 2), (y - 1.1, z - 4.1)), [(w * 0.92, w * 0.72), (w, w * 0.86), (w * 0.96, w * 0.8)], section=SQUARE)
        calf(p, grade, v((-0.6 - i * 0.7, z), (-1.0 - i * 0.7, z - 2), (-1.4 - i * 0.7, z - 4.1)), [(w * 0.86, w * 0.5), (w * 0.94, w * 0.62), (w * 0.9, w * 0.56)], "Secondary" if i == 1 else "Primary", SQUARE)


def shin_spur(p, grade):
    """A beast's lower leg: a big round calf with a spur at the back, and a slim front."""
    strut(p, 2.8, 4.1)
    knee_shields(p)
    plating(p, grade, v((3.6, -1.8), (3.4, -6), (1.5, -12), (-1.0, -17.0)), [(3.2, 2.2), (4.4, 3.4), (3.4, 2.8), (2.2, 1.9)], FRONT, 0.3, SIDE)
    calf(p, grade, v((-0.2, 0.0), (-2.6, -4.5), (-3.2, -9.5), (-2.8, -14.6)), [(2.6, 1.6), (4.9, 4.0), (3.9, 3.4), (1.6, 1.2)])
    ties(p, (-4.5, -10.0))
    front(p, "Accent", v((-4.6, -10.5), (-6.4, -8.0), (-7.4, -3.4)), [(1.5, 1.0), (1.1, 0.9), (0.2, 0.25)], section=KEEL, out=-FRONT)
    rods(p, 1.1, (-3.4, -13.4), (-4.4, -17.6), 0.45)


def shin_greave(p, grade):
    """One tall flat plate that runs from above the knee down to the foot, like a soldier's greave."""
    strut(p, 2.9, 4.9)
    front(p, "Primary", v((5.2, 6.4), (5.9, 1.6), (4.4, -6.0), (2.0, -13.0), (0.6, -17.6)), [(2.6, 1.0), (3.9, 1.7), (3.7, 1.7), (3.2, 1.5), (3.6, 1.7)], section=SQUARE)
    front(p, "Accent", v((6.5, 5.0), (7.0, 1.8), (6.0, -3.0)), [(1.0, 0.6), (1.5, 0.85), (0.9, 0.6)], section=SQUARE)
    bar(p, (0, 3.6, -0.6), (0, 3.6, 3.4), 2.2, 1.6)
    flank(p, "Secondary", [(3.6, 0.8, -3.4), (4.2, 0.0, -7.6), (3.7, -1.4, -13.6)], [(1.9, 0.7), (2.7, 1.1), (1.8, 0.7)], SQUARE)
    calf(p, grade, v((-1.2, -2.6), (-2.6, -6.6), (-3.2, -12.4)), [(2.4, 1.3), (3.0, 2.0), (2.2, 1.3)])
    ties(p, (-5.0, -10.4))
    bar(p, (0, -0.2, -8.6), (0, -0.4, -6.4), 4.2, 0.9)


def shin_tower(p, grade):
    """As wide as the leg may be, from the knee to the ground."""
    strut(p, 3.0, 4.1, 1.9)
    knee_shields(p)
    plating(p, grade, v((3.8, -2.2), (3.2, -7.5), (1.8, -13), (0.8, -18.4)), [(4.6, 2.8), (5.5, 4.4), (5.7, 4.8), (5.4, 4.6)], FRONT, 0.3, SIDE, SQUARE)
    calf(p, grade, v((-1.2, -2.0), (-2.4, -7.0), (-3.0, -13.0), (-3.2, -18.0)), [(4.0, 2.4), (5.0, 3.8), (5.2, 4.0), (4.8, 3.4)], section=SQUARE)
    ties(p, (-5.0, -11.0), -2.6)


def shin_talon(p, grade):
    """A bird of prey's: a thin keel, and long blades swept back from both sides of the knee."""
    strut(p, 2.6, 4.2, 1.2)
    knee_beak(p)
    plating(p, grade, v((3.8, -2.0), (3.6, -6.0), (1.8, -11.5), (-0.8, -17.0)), [(2.4, 2.0), (3.4, 3.4), (2.6, 2.7), (1.7, 1.6)], FRONT, 0.3, SIDE, KEEL)
    for y, z, k in ((-7.4, 5.6, 1.0), (-7.0, -1.4, 0.8)):
        flank(p, "Accent" if k == 1 else "Secondary", [(3.6, 1.6, z - 7.6), (4.7, -2.4, z - 4.6), (4.9, y, z)], [(0.8 * k, 0.4), (1.9 * k, 0.6), (0.2, 0.2)])
    bar(p, (0, -1.6, -7.0), (0, -1.6, -5.4), 4.6, 0.8)
    p.horn("Hardware", [(0, -0.6, -1.0), (0, -2.4, -7.0), (0, -4.3, -17.4)], [1.6, 1.2, 0.9], 10)


def shin_split(p, grade):
    """Two blades that cross the leg's side view: one in front of the knee, one behind the ankle, and the bare bone between them."""
    strut(p, 2.3, 3.9, 1.0)
    knee_blade(p, 11.0)
    plating(p, grade, v((4.6, -1.6), (4.4, -6.0), (2.6, -11.4), (-0.4, -17.2)), [(1.8, 1.4), (2.7, 2.9), (2.2, 2.6), (0.7, 0.7)], FRONT, 0.3, SIDE, KEEL)
    calf(p, grade, v((-7.2, 2.4), (-5.4, -3.4), (-3.8, -9.6), (-3.6, -16.4)), [(0.2, 0.25), (1.4, 1.5), (2.3, 2.3), (1.3, 1.2)], section=KEEL)
    ties(p, (-7.6, -12.0), -3.6)
    fins(p, grade, 2.7, [(2.4, -3.6), (2.0, -7.4), (0.6, -12.6)])


# Feet. The hub of the ankle is the same on all of them, and only its size changes.


def ankle(p, half=3.5, r=1.9):
    hub(p, ANKLE + UP * -0.9, half, r)


def toe(p, x, ahead, w, low=-23.8, spread=1.1, channel="Primary", section=SECTION):
    """A black toe and the armor over it."""
    p.horn("Hardware", [(x * 0.7, -2.0, -22.4), (x, ahead * 0.45, -23.2), (x * spread, ahead - 0.4, low)], [w * 1.1, w * 0.85, w * 0.55], 6, 0.62)
    front(p, channel, [Vector((x * 0.75, -0.6, -20.6)), Vector((x, ahead * 0.45, -21.9)), Vector((x * spread, ahead, low))], [(w * 0.72, 0.7), (w, 1.25), (w * 0.66, 0.7)], section=section, out=UP)


def heel(p, w=1.9, back=-7.4):
    p.horn("Hardware", [(0, -1.0, -22.4), (0, back * 0.6, -23.0), (0, back + 0.3, -23.8)], [2.6, w, 1.15], 6, 0.75)
    front(p, "Primary", v((-3.6, -20.9), (back * 0.76, -21.9), (back, -23.6)), [(w * 0.88, 0.7), (w * 1.05, 1.2), (w * 0.62, 0.6)], out=UP)


def instep(p, w=1.0):
    front(p, "Accent", v((0.4, -18.4), (2.0, -19.9), (3.4, -21.4)), [(1.6 * w, 0.7), (2.5 * w, 1.1), (1.5 * w, 0.6)], out=FRONT + UP)


def foot_two(p, grade):
    ankle(p)
    for s in (1, -1):
        toe(p, s * 2.35, 7.6, 2.1)
    heel(p)
    instep(p)


def foot_pad(p, grade):
    """A square pad on four short corners, as under a jack."""
    ankle(p, 4.2, 2.3)
    p.turned("Hardware", (0, -1.6, -19.5), (0, -1.0, -22.6), [(0, 2.6), (0.4, 3.0), (0.7, 3.6), (1, 4.0)], 24)
    front(p, "Primary", v((-7.2, -23.0), (-3.6, -22.7), (0.6, -22.7), (6.6, -23.0)), [(4.6, 1.3), (5.7, 1.7), (5.7, 1.7), (4.6, 1.3)], section=SQUARE, out=UP)
    front(p, "Hardware", v((-7.4, -24.2), (0, -24.2), (6.9, -24.2)), [(5.0, 0.9), (5.8, 0.9), (5.0, 0.9)], section=SQUARE, out=UP)
    front(p, "Accent", v((2.4, -21.6), (4.2, -21.7), (6.2, -22.3)), [(2.4, 0.8), (2.6, 1.0), (2.2, 0.7)], section=SQUARE, out=UP)


def foot_boot(p, grade):
    """One closed, broad boot."""
    ankle(p, 3.8, 2.1)
    p.horn("Hardware", [(0, -6.6, -23.7), (0, -1.0, -23.6), (0, 6.9, -23.8)], [3.9, 4.6, 3.7], 8, 0.25, SIDE)
    front(p, "Primary", v((0.2, -19.6), (3.2, -21.2), (7.7, -23.6)), [(3.0, 1.5), (4.7, 2.0), (3.9, 1.0)], out=UP)
    front(p, "Secondary", v((-1.2, -20.2), (-4.4, -21.4), (-7.6, -23.5)), [(3.2, 1.3), (4.0, 1.7), (3.0, 0.9)], out=UP)
    front(p, "Accent", v((3.6, -20.4), (5.6, -21.6), (7.3, -22.9)), [(1.2, 1.4), (1.5, 1.4), (1.0, 0.7)], section=SQUARE, out=UP)


def foot_runner(p, grade):
    """Long, narrow and up on its toes, with a thin high heel."""
    ankle(p, 2.9, 1.6)
    p.horn("Hardware", [(0, -2.4, -20.4), (0, 2.6, -22.8), (0, 7.2, -23.9)], [2.0, 1.7, 0.9], 6, 0.75)
    front(p, "Primary", v((-1.4, -19.6), (2.6, -21.4), (7.8, -23.9)), [(1.7, 1.0), (2.5, 1.7), (0.9, 0.7)], section=KEEL, out=UP)
    p.horn("Hardware", [(0, -3.0, -20.2), (0, -5.4, -21.8), (0, -6.6, -24.5)], [1.4, 0.95, 0.4], 6, 0.8)
    front(p, "Accent", v((-4.0, -19.4), (-6.0, -20.8), (-7.1, -23.4)), [(1.0, 0.6), (1.4, 0.9), (0.3, 0.3)], out=-FRONT + UP)


def foot_claws(p, grade):
    """Three hooked claws, spread wide, and a dewclaw behind."""
    ankle(p, 3.4, 2.0)
    for x, ahead in ((0, 7.7), (3.9, 5.6), (-3.9, 5.6)):
        p.horn("Hardware", [(x * 0.3, -1.6, -21.0), (x * 0.85, ahead * 0.55, -21.4), (x * 1.15, ahead, -24.6)], [1.9, 1.5, 0.35], 6, 0.85)
        front(p, "Primary", [Vector((x * 0.4, 0.4, -19.6)), Vector((x * 0.9, ahead * 0.62, -20.3)), Vector((x * 1.18, ahead * 0.97, -22.6))], [(1.2, 0.6), (1.55, 1.0), (0.4, 0.4)], out=UP + FRONT * 0.4)
    p.horn("Hardware", [(0, -2.4, -20.8), (0, -5.4, -21.4), (0, -7.2, -24.5)], [1.8, 1.3, 0.35], 6, 0.85)
    front(p, "Accent", v((-3.6, -19.7), (-5.8, -20.6), (-7.3, -22.8)), [(1.2, 0.6), (1.4, 0.9), (0.35, 0.35)], out=UP - FRONT * 0.4)


def foot_hoof(p, grade):
    """A heavy hoof, wider at the ground than at the ankle, split in front."""
    ankle(p, 3.6, 2.0)
    p.turned("Hardware", (0, -1.8, -19.4), (0, -0.8, -23.4), [(0, 2.8), (0.5, 3.3), (1, 4.0)], 20)
    for s in (1, -1):
        shell(p, "Primary", [Vector((s * 1.9, 1.0, -19.2)), Vector((s * 2.4, 2.8, -21.6)), Vector((s * 2.8, 4.3, -24.4))], [(1.6, 1.4), (2.2, 2.2), (2.6, 2.8)], FRONT, side=SIDE)
    front(p, "Secondary" if grade < 7 else "Primary", v((-3.0, -19.4), (-3.8, -21.6), (-4.4, -24.4)), [(3.0, 1.2), (3.8, 2.0), (4.6, 2.5)], out=-FRONT)
    front(p, "Hardware", v((-6.0, -24.5), (0, -24.5), (6.0, -24.5)), [(4.4, 0.55), (5.2, 0.55), (4.4, 0.55)], section=SQUARE, out=UP)


# Which ones each grade has. The style says how heavy a leg is, see the part roster in docs/DESIGN.md.
DESIGNS = [
    (thigh_plate, shin_flared, foot_two),  # Patchwork Leg, Walker
    (thigh_box, shin_jack, foot_pad),  # Jack Stand, Hauler
    (thigh_stack, shin_twin, foot_boot),  # Lift Leg, Springer
    (thigh_slim, shin_keel, foot_runner),  # Stomper, Sprinter
    (thigh_skirt, shin_greave, foot_boot),  # Marching Leg, Walker
    (thigh_yoke, shin_ram, foot_hoof),  # Pile Driver, Springer
    (thigh_guard, shin_talon, foot_claws),  # Conqueror Leg, Sprinter
    (thigh_wrap, shin_tower, foot_pad),  # Titan Leg, Hauler
    (thigh_hammer, shin_hammer, foot_hoof),  # Quake Leg, Springer
    (thigh_mass, shin_spur, foot_claws),  # Tyrant Leg, Hauler
    (thigh_veil, shin_bell, foot_two),  # Pilgrim of God, Walker
    (thigh_fork, shin_split, foot_runner),  # Worldstrider, Sprinter
]


def leg(name, grade):
    return build(name, grade, DESIGNS[grade - 1])


def build(name, grade, design):
    p = Part(name, SIZE, 7)
    p.bevel = 0.16
    for piece, shape, share, seed in zip(("Thigh", "Shin", "Foot"), design, (0.3, 0.55, 0.2), (5, 3, 9)):
        with p.piece(piece):
            shape(p, grade)
            chips(p, round(WEAR[grade - 1] * share), seed)
            if grade == 1:
                chips(p, round(WEAR[0] * share * 0.4), seed + 1, "Secondary")
    return p
