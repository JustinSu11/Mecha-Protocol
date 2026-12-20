"""What the cubes of 20 studs share: the six faces, a dock on each one where the next part goes, and the cage that holds them."""

import math

from mathutils import Matrix, Vector

from kit.kit import frame

# Each face as a plane through the middle of the cube, with its height going out. The sides have up as up.
FRONT = frame((0, 0, 0), (-1, 0, 0), (0, 0, 1))
BACK = frame((0, 0, 0), (1, 0, 0), (0, 0, 1))
RIGHT = frame((0, 0, 0), (0, 1, 0), (0, 0, 1))
LEFT = frame((0, 0, 0), (0, -1, 0), (0, 0, 1))
TOP = frame((0, 0, 0), (1, 0, 0), (0, 1, 0))
BOTTOM = frame((0, 0, 0), (-1, 0, 0), (0, 1, 0))
WALLS = (FRONT, RIGHT, BACK, LEFT)
FACES = (*WALLS, TOP, BOTTOM)


def on(face, z, turn=0, x=0.0, y=0.0):
    """A plane on a face, z studs from the middle. `turn` counts quarter turns around the dock."""
    return face @ Matrix.Rotation(turn * math.pi / 2, 4, "Z") @ Matrix.Translation((x, y, z))


def quarter(low=0.9, high=8.6, cut=1.6, free=4.9):
    """The armor in one corner of a face. It keeps the dock free, and `low` is half of the slit to the next corner."""
    return [(free, low), (high, low), (high, high - cut), (high - cut, high), (low, high), (low, free)]


def corner(reach=4.2, high=8.8, cut=1.4):
    """The armor of a CPU in one corner of a face. The rest of the face stays open, so the core shows around the dock."""
    return [(high, reach), (high, high - cut), (high - cut, high), (reach, high)]


def core(p, channel, radius=6.0, slots=(), wide=0.8, sides=28):
    """The big ball in the middle that makes a CPU a CPU. It shows on every face. `slots` are the heights of grooves around it."""
    heights = [-math.cos(math.pi * i / 14) * radius for i in range(15)]
    heights = [(z, 0) for z in heights if all(abs(z - s) > wide * 0.5 + 0.15 for s in slots)]
    for s in slots:
        heights += [(s - wide / 2, 0), (s - wide / 2 + 0.01, 0.55), (s + wide / 2 - 0.01, 0.55), (s + wide / 2, 0)]
    steps = [((z + radius) / (2 * radius), max(math.sqrt(max(radius**2 - z * z, 0)) - deep, 0.2)) for z, deep in sorted(heights)]
    p.turned(channel, (0, 0, -radius), (0, 0, radius), steps, sides)


def dock(p, face, start=3.0):
    """Where the next part goes: a stem from the middle and a collar that ends at the edge of the block. The flat boss in its
    middle ends there too, because a mount can be narrower than the collar and would float without it."""
    steps = [(start, 1.7), (6.6, 2.3), (7.3, 1.9), (8.0, 1.9), (8.3, 3.1), (8.7, 3.55)]
    steps += [(9.85, 3.55), (10, 3.4), (10, 2.55), (9.45, 2.4), (9.45, 1.85), (9.9, 1.85), (10, 1.75)]
    p.turned("Hardware", face @ Vector((0, 0, start)), face @ Vector((0, 0, 10)), [((z - start) / (10 - start), r) for z, r in steps], 16)
    for i in range(6):
        key = face @ Matrix.Rotation(math.pi * i / 3, 4, "Z") @ Matrix.Translation((2.15, 0, 9.4))
        p.slab("Hardware", key, [(-0.5, -0.3), (0.5, -0.3), (0.5, 0.3), (-0.5, 0.3)], 0.35, 0.08)


def skeleton(p):
    """Six docks on a round vessel, in a cage of twelve beams. It is the same on every CPU and frame, so add nothing
    else to Secondary and Hardware, and call it first."""
    p.shared = {"Secondary", "Hardware"}
    p.ball("Hardware", (0, 0, 0), 3.5, 12)
    for face in FACES:
        dock(p, face)
        for turn in range(4):
            at = on(face, 0, turn)
            p.turned("Secondary", at @ Vector((1.4, 1.4, 7.7)), at @ Vector((7.8, 7.8, 7.9)), [(0, 0.46), (1, 0.46)], 6)
    for turn in range(4):
        for a, b in (((8.2, -8.2, 8.2), (8.2, 8.2, 8.2)), ((8.2, -8.2, -8.2), (8.2, 8.2, -8.2)), ((8.2, 8.2, -8.2), (8.2, 8.2, 8.2))):
            m = Matrix.Rotation(turn * math.pi / 2, 4, "Z")
            p.turned("Secondary", m @ Vector(a), m @ Vector(b), [(0, 0.95), (1, 0.95)], 8)
        for z in (1, -1):
            x, y = (1, 1, -1, -1)[turn], (1, -1, -1, 1)[turn]
            c = Vector((x, y, z))
            p.turned("Secondary", c * 6.9, c * 8.95, [(0, 1.1), (0.3, 1.75), (0.75, 1.75), (1, 0.95)], 12)


def fold(p, channel, place, length, count, reach=1.1, thick=0.55, depth=1.2):
    """A strut that is folded like an accordion along v, so a hit can crush it."""
    step = length / count
    line = [(reach if i % 2 else -reach, -length / 2 + step * i) for i in range(count + 1)]
    p.slab(channel, place, [(x + thick, y) for x, y in line] + [(x - thick, y) for x, y in reversed(line)], depth, 0.1, both=True)


def shock(p, a, b, r=0.8, coils=6):
    """A shock absorber: two cups, a rod between them and a spring around it."""
    a, b = Vector(a), Vector(b)
    edge = 0.2 / (b - a).length
    p.turned("Primary", a, b, [(0, r * 0.5), (1, r * 0.5)], 10)
    for low, high in ((a, a.lerp(b, 0.16)), (b, b.lerp(a, 0.16))):
        p.turned("Primary", low, high, [(0, r * 0.8), (0.15, r * 1.25), (0.8, r * 1.25), (1, r)], 14)
    for i in range(coils):
        t = 0.18 + 0.64 * (i + 0.5) / coils
        p.turned("Accent", a.lerp(b, t - edge), a.lerp(b, t + edge), [(0, r * 0.75), (0.25, r), (0.75, r), (1, r * 0.75)], 14)
