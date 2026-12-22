"""The mech shotgun in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md. It shares the finish with
the legs. A tank gives it the back: a square armored housing bolted to the mech, and a thick collar where the barrel comes out. A
shotgun gives it the front: one or two very fat barrels, a tube, a pump or a drum, and shells in a rack. It has no stock, sights
or anything else that a hand would need, because Justin said the version with a stock looked like it had to be held.
Each of the twelve has a housing, a front and a feed of its own, in its script in models/parts. This file has what they share.

It is 12 wide, 24 long and 10 high, with the pivot at the origin and the muzzle at the front."""

import math

<<<<<<< HEAD
from mathutils import Matrix, Vector
=======
from mathutils import Matrix
>>>>>>> e4f6765925e5208d16c95f5b0362e71e8251f361

from kit.kit import Part, box, frame
from kit.shell import CUTS, chips, state

SIZE = (12, 24, 10)
FLAT = Matrix.Identity(4)
BORE = 1.2  # how high the barrel sits
# Chips of bare metal, for each grade.
WEAR = [80, 60, 45, 34, 26, 20, 12, 10, 8, 0, 0, 0]


def ring8(w, low, high, y, corner=0.55):
    """A flat-sided shape with four cut corners, across the gun."""
    c = min(w, (high - low) / 2) * corner
    return [(c - w, y, low), (w - c, y, low), (w, y, low + c), (w, y, high - c), (w - c, y, high), (c - w, y, high), (-w, y, high - c), (-w, y, low + c)]


def case(p, channel, stations, start=0.0, end=1.0, grow=0.0, lift=0.0, corner=0.55):
    """A piece of a housing between two shares of its length. `grow` makes it bigger all around, and `corner` is how much of
    each corner is cut off: a little makes a box, a lot makes something round."""
    y0, y1 = stations[0][0], stations[-1][0]
    first, last = y0 + (y1 - y0) * start, y0 + (y1 - y0) * end

    def at(y):
        for a, b in zip(stations, stations[1:]):
            if y <= b[0] + 1e-6:
                t = (y - a[0]) / (b[0] - a[0])
                return [m + (n - m) * t for m, n in zip(a[1:], b[1:])]

    inside = [s[0] for s in stations if first + 0.35 < s[0] < last - 0.35]
    rings = []
    for y, less in [(first, 0.2), (first + 0.2, 0), *((y, 0) for y in inside), (last - 0.2, 0), (last, 0.2)]:
        w, low, high = at(y)
        rings.append(ring8(w + grow - less, low - grow + less + lift, high + grow - less + lift, y, corner))
    p.loft(channel, FLAT, rings)


def pipe(p, channel, y0, y1, steps, x=0.0, z=BORE, x1=None, sides=24):
    """Something round along the gun. Steps are (share of the length, radius)."""
    p.turned(channel, (x, y0, z), (x if x1 is None else x1, y1, z), steps, sides)


def barrel(p, y1, r, x=0.0, x1=None, z=BORE, channel="Hardware", floor=0.82):
    """One open barrel with a big bore. `floor` is where the bore ends, as a share of the length: put it in front of anything
    solid around the barrel, or that shows through the bore."""
    pipe(p, channel, 1.0, y1, [(0, r), (0.985, r), (1, r - 0.15), (1, r * 0.76), (0.985, r * 0.72), (floor, r * 0.72), (floor, 0.03)], x, z, x1)


<<<<<<< HEAD
def mount(p, kind="plate"):
    """What bolts the gun to the mech, on both sides: a big plate with four bolts, a round bearing, or a fork with two pins."""
    for s in (1, -1):
        if kind == "round":
            p.turned("Hardware", (s * 3.4, -1.6, 0), (s * 5.75, -1.6, 0), [(0, 2.8), (0.45, 2.8), (0.5, 3.4), (0.93, 3.4), (1, 3.15)], 28)
            p.turned("Accent", (s * 5.6, -1.6, 0), (s * 6, -1.6, 0), [(0, 1.8), (0.6, 1.8), (1, 1.5)], 6)
            continue
        side = frame((s * 3.6, -1.6, 0), (0, s, 0), (0, 0, 1))
        p.slab("Hardware", side, box(-2.6, -2.5, 2.6, 2.5, 0.9), 1.5, 0.15)
        if kind == "fork":
            for z in (-1.7, 1.7):
                side = frame((s * 4.8, -1.6, z), (0, s, 0), (0, 0, 1))
                p.slab("Hardware", side, box(-3.6, -1.25, 3.6, 1.25, 0.6), 0.95, 0.18)
                for y in (-2.4, 2.4):
                    p.turned("Accent", (s * 5.65, -1.6 + y, z), (s * 6, -1.6 + y, z), [(0, 0.55), (0.6, 0.55), (1, 0.42)], 12)
            continue
=======
def mount(p):
    """The big plate on both sides that bolts the gun to the mech."""
    for s in (1, -1):
        side = frame((s * 3.6, -1.6, 0), (0, s, 0), (0, 0, 1))
        p.slab("Hardware", side, box(-2.6, -2.5, 2.6, 2.5, 0.9), 1.5, 0.15)
>>>>>>> e4f6765925e5208d16c95f5b0362e71e8251f361
        side = frame((s * 5.0, -1.6, 0), (0, s, 0), (0, 0, 1))
        p.slab("Hardware", side, box(-3.1, -3.0, 3.1, 3.0, 1.1), 0.8, 0.18)
        for y, z in ((-2.1, -2.0), (-2.1, 2.0), (2.1, -2.0), (2.1, 2.0)):
            p.turned("Accent", (s * 5.7, -1.6 + y, z), (s * 6, -1.6 + y, z), [(0, 0.42), (0.6, 0.42), (1, 0.3)], 6)


def rack(p, w, grade):
    """Three shells in a clip on both sides of the housing, behind the mount."""
    for s in (1, -1):
        for i in range(3):
            y = -9.7 + i * 1.75
            p.turned("Secondary", (s * (w - 0.15), y, -1.7), (s * (w - 0.15), y, 1.75), [(0, 0.6), (0.04, 0.72), (1, 0.72)], 14)
            p.turned("Accent", (s * (w - 0.15), y, 1.7), (s * (w - 0.15), y, 2.7), [(0, 0.76), (0.7, 0.76), (0.72, 0.88), (0.95, 0.88), (1, 0.8)], 14)
        p.slab("Hardware", frame((s * (w - 0.3), -7.95, -0.2), (0, s, 0), (0, 0, 1)), box(-2.75, -0.45, 2.75, 0.45, 0.2), 1.25, 0.12)
        if grade >= 4:
            p.slab("Glow", frame((s * (w + 0.7), -7.95, -0.2), (0, s, 0), (0, 0, 1)), box(-2.3, -0.15, 2.3, 0.15), 0.35, 0.03)


def forend(p, channel, y0, y1, w, low, high, ribs=0):
    """The grip under the barrel. With ribs it is a pump."""
    if not ribs:
        return case(p, channel, [(y0, w, low, high), (y1, w * 0.86, low + 0.35, high)])
    step = (y1 - y0) / (ribs + 0.5)
    rings = [ring8(w - 0.25, low + 0.25, high - 0.25, y0)]
    for i in range(ribs + 1):
        a = y0 + i * step
        for y, less in ((a + 0.08, 0), (a + step * 0.5 - 0.08, 0), (a + step * 0.5 + 0.02, 0.3), (a + step - 0.02, 0.3)):
            if y < y1:
                rings.append(ring8(w - less, low + less, high - less, y))
    rings.append(ring8(w - 0.25, low + 0.25, high - 0.25, y1))
    p.loft(channel, FLAT, rings)


def shield(p, channel, y0, y1, r, z):
    """Half a pipe over the barrel with rows of holes."""
    arc = [math.radians(a) for a in range(-8, 189, 14)]
    outline = [(math.cos(a) * r, math.sin(a) * r) for a in arc] + [(math.cos(a) * (r - 0.5), math.sin(a) * (r - 0.5)) for a in reversed(arc)]
    p.loft(channel, FLAT, [[(x, y, up + z) for x, up in outline] for y in (y0, y1)])
    for i in range(3):
        y = y0 + (y1 - y0) * (i + 0.5) / 3
        for a in (90, 35, 145):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.slab("Hardware", frame((c * (r - 0.06), y, s * (r - 0.06) + z), (0, 1, 0), (-s, 0, c)), box(-0.6, -0.34, 0.6, 0.34, 0.25), 0.12, 0.03)


def duct(p, channel, stations, wall=0.5, deep=3.0, corner=0.4):
    """An open mouth with flat sides. Stations are (y, half width, low side, high side)."""
    rings = [ring8(w, low, high, y, corner) for y, w, low, high in stations]
    y, w, low, high = stations[-1]
    rings += [ring8(w - wall, low + wall, high - wall, y + 0.05, corner)]
    y0, w0, low0, high0 = stations[-2]
    t = min(deep / (y - y0), 1)
    rings += [ring8(w + (w0 - w) * t - wall, low + (low0 - low) * t + wall, high + (high0 - high) * t - wall, y - deep, corner)]
    p.loft(channel, FLAT, rings)


<<<<<<< HEAD
def drum(p, channel, a, b, r, cap="Accent", grooves=2, sides=28):
    """A drum magazine from a to b, with a bolt in the middle of both ends."""
    steps = [(0, r * 0.62), (0.03, r * 0.9), (0.08, r)]
    for i in range(grooves):
        t = 0.08 + 0.84 * (i + 1) / (grooves + 1)
        steps += [(t - 0.05, r), (t - 0.03, r * 0.9), (t + 0.03, r * 0.9), (t + 0.05, r)]
    p.turned(channel, a, b, [*steps, (0.92, r), (0.97, r * 0.9), (1, r * 0.62)], sides)
    a, b = Vector(a), Vector(b)
    out = (b - a).normalized() * 0.4
    p.turned(cap, a + out / 2, a - out, [(0, r * 0.42), (0.7, r * 0.42), (1, r * 0.34)], 6)
    p.turned(cap, b - out / 2, b + out, [(0, r * 0.42), (0.7, r * 0.42), (1, r * 0.34)], 6)


def ring(p, channel, y0, y1, r, hole, x=0.0, z=BORE, sides=28, less=0.25):
    """A round collar with a hole, so it never closes a barrel that runs through it."""
    n = min(less / (y1 - y0), 0.4)
    pipe(p, channel, y0, y1, [(0, r - less), (n, r), (1 - n, r), (1, r - less), (1, hole), (0, hole)], x, z, sides=sides)


=======
>>>>>>> e4f6765925e5208d16c95f5b0362e71e8251f361
def band(p, y0, y1, w, low, high, channel="Accent", corner=0.55):
    """A flat-sided collar around everything inside it."""
    case(p, channel, [(y0, w, low, high), (y1, w, low, high)], corner=corner)


<<<<<<< HEAD
def start(name, grade, body, corner=0.55, clips=True, hold="plate"):
=======
def start(name, grade, body, corner=0.55, clips=True):
>>>>>>> e4f6765925e5208d16c95f5b0362e71e8251f361
    """The back of a shotgun: black frame, mount and an armored housing cut the way its grade is. The housing is a list of
    (y, half width, low side, high side) from the back to the collar."""
    p = Part(name, SIZE, 7)
    p.bevel = 0.16
    kind = state(grade)
    floats = kind == "floating"
    with p.group("Frame"):
        case(p, "Hardware" if grade < 7 else "Glow", body, 0.015, 0.985, -0.4, corner=corner)
        y, w, low, high = body[-1]
        band(p, y - 1.5, y + 0.6, w - 0.5, low + 0.4, high - 0.4, "Hardware", corner)
        band(p, -12, -11, 2.3, -1.4, 1.4, "Hardware")
    with p.group("Mount"):
<<<<<<< HEAD
        mount(p, hold)
=======
        mount(p)
>>>>>>> e4f6765925e5208d16c95f5b0362e71e8251f361
    with p.group("Housing"):
        for i, (first, last) in enumerate(CUTS[kind]):
            channel = "Secondary" if kind == "patched" and i == 1 else "Primary"
            case(p, channel, body, first, last, 0.05 if floats else 0, (0.05, 0.1, 0.12, 0.12, 0.1)[i] if floats else 0, corner)
    if WEAR[grade - 1]:
        with p.group("Chips"):
            chips(p, WEAR[grade - 1], 3, size=0.75)
            if grade == 1:
                chips(p, 20, 4, "Secondary", 0.75)
    if clips:
        with p.group("Shell rack"):
            rack(p, body[1][1] - 0.1, grade)
    return p


def around(angle, z=0.0):
    """Turns what is built inside `with p.placed(...)` around a line along the gun, in degrees."""
    return Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(angle), 4, "Y")


def flank(s, x, y, z):
    """A plane on the right (1) or left (-1) side of the gun: u is forward on the right, and v is up."""
    return frame((s * x, y, z), (0, s, 0), (0, 0, 1))


def roof(x, y, z):
    """A plane that faces left, for a strap over the housing: u is forward and v is up."""
    return frame((x, y, z), (0, 1, 0), (0, 0, 1))
