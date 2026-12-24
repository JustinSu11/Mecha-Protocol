"""The small things that people left around a landmark, in meters, each whole and stepped on. They are what makes a mech look
huge: Justin asked on 2026-12-24 that ships and rigs look like something a mech would crush. So nothing here is higher than a
normal mech's hip (17 m) but thin masts, everything stands in groups, and much of it is flat, with the footprint beside it.

Films do the same: the sets of Pacific Rim have streets full of cars, cranes and scaffolds around the feet of a 76 m robot
(https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx).
"""

import math

from mathutils import Matrix, Vector

from wrecks import CARS, X, Z, car, container, door, hut, lamp, move, rail, stair, turn

PRESSED = Matrix.Diagonal((1.12, 1.16, 0.2, 1))  # what a foot leaves of a car, a truck or a hut


def windows(w, paint, frame, long, floors, floor=3.0):
    """A house wall along X that faces -Y, with a window every 4 m on each floor, from the sheet's picture of a facade."""
    bays = max(1, round(long / 4))
    for i in range(0, bays, 3):
        n = min(3, bays - i)
        for k in range(floors):
            a, row = w.random.randrange(4 - n), w.random.randrange(3)
            x0, x1 = (i / bays - 0.5) * long, ((i + n) / bays - 0.5) * long
            points = [frame @ Vector(p) for p in ((x0, 0, k * floor), (x1, 0, k * floor), (x1, 0, (k + 1) * floor), (x0, 0, (k + 1) * floor))]
            u, v = a / 3 * 0.976 + 0.012, row / 3 * 0.976 + 0.012
            w.piece(paint, points, (u / 4, (2 + v) / 4, (u + n / 3 * 0.976) / 4, (2 + v + 0.325) / 4))


def house(w, frame, long=12, wide=8, floors=2, paint="bone", roof="red"):
    """A house with a gable roof, a chimney and a door."""
    high = floors * 3.0
    for side in (0, 1):
        windows(w, paint, frame @ turn(180 * side) @ move(0, -wide / 2), long, floors)
        windows(w, paint, frame @ turn(90 + 180 * side) @ move(0, -long / 2), wide, floors)
    rise = wide * 0.42
    w.box(paint, "concrete", (long, wide, rise), frame @ move(0, 0, high + rise / 2), (1, 0.03), bare="b")
    for side in (-1, 1):
        a = math.atan2(rise, wide / 2)
        out = frame @ move(0, side * wide / 4, high + rise / 2 + 0.2) @ turn(-side * math.degrees(a), "X")
        w.box(roof, "ribbed", (long + 1, wide / 2 / math.cos(a) + 0.8, 0.25), out)
    w.box("bone", "concrete", (0.9, 0.9, 2.6), frame @ move(long * 0.28, wide * 0.18, high + rise * 0.8), bare="b")
    door(w, frame @ move(long * 0.18, -wide / 2) @ turn(-90), "slate", 1.2, 2.2)


def flat_house(w, frame, long=12, wide=8, paint="bone", roof="red"):
    """What a mech leaves of that house: the roof in pieces on a heap, with a few stumps of wall."""
    r = w.random
    w.box(paint, "slab", (long * 1.12, wide * 1.2, 0.9), frame @ move(0, 0, 0.35), (0.86, 0.82), bare="b")
    for i in range(3):
        for side in (-1, 1):
            at = frame @ move((i - 1) * long * 0.36 + r.uniform(-0.6, 0.6), side * wide * 0.3, 1.1 + r.uniform(0, 0.5))
            at = at @ turn(r.uniform(-14, 14)) @ turn(-side * r.uniform(4, 16), "X") @ turn(r.uniform(-8, 8), "Y")
            w.box(roof, "ribbed", (long * 0.36, wide * 0.52, 0.25), at)
    for i in range(5):
        x, y = r.choice((-1, 1)) * long * r.uniform(0.3, 0.52), r.choice((-1, 1)) * wide * r.uniform(0.3, 0.55)
        w.box(paint, "concrete", (r.uniform(1.2, 2.6), 0.35, r.uniform(1.4, 3.2)), frame @ move(x, y, 1) @ turn(r.uniform(0, 180)) @ turn(r.uniform(-25, 25), "X"))
    for i in range(6):
        p = Vector((r.uniform(-0.5, 0.5) * long, r.uniform(-0.6, 0.6) * wide, 0.8))
        w.bar("slate", "steel", frame @ p, frame @ (p + Vector((r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(0.6, 2)))), 0.22)


def hull(w, frame, long, wide, high, first=0.0, last=1.0, paint="teal", below="red", steps=0):
    """A ship's hull on its keel, its bow at +X. `first` and `last` are the piece of it that is left, from 0 to 1."""

    def side(t, a):
        half = wide / 2 * (1 - max(0, (t - 0.66) / 0.34) ** 2.2) * (1 - 0.3 * max(0, (0.12 - t) / 0.12) ** 2) + wide * 0.015
        up = high * (1 + 0.42 * max(0, (t - 0.6) / 0.4) ** 1.8 + 0.12 * max(0, (0.25 - t) / 0.25) ** 2)
        rake = long * 0.07 * max(0, (t - 0.8) / 0.2) * a**1.3
        return Vector((long * (t - 0.5) + rake, half * min(1, (a * 2.4) ** 0.55), up * a))

    steps = steps or max(6, round((last - first) * 14))
    spots = [first + (last - first) * i / steps for i in range(steps + 1)]
    for flip in (1, -1):
        grid = [[frame @ Vector((p.x, p.y * flip, p.z)) for p in (side(t, j / 4) for j in range(5))] for t in spots]
        for low, top, color, kind in ((0, 2, below, "old"), (2, 4, paint, "calm")):
            rows = [row[low : top + 1] for row in (grid if flip < 0 else grid[::-1])]
            w.surface(color, kind, rows, (3, 2))
    thick = high * 0.1
    for p, q in ((side(a, 1), side(b, 1)) for a, b in zip(spots, spots[1:])):
        corners = ((p.x, -p.y, p.z - thick), (q.x, -q.y, q.z - thick), (q.x, q.y, q.z - thick), (p.x, p.y, p.z - thick))
        w.face("bone", "old", [frame @ Vector(v) for v in corners])
        for flip in (-1, 1):  # the rubbing strake along the edge of the deck
            w.bar("bone", "steel", frame @ Vector((p.x, p.y * flip, p.z)), frame @ Vector((q.x, q.y * flip, q.z)), high * 0.05)
    for t, way in ((first, -1), (last, 1)):
        if 0.01 < t < 0.99:  # torn open: its frames and floors show
            at = side(t, 1)
            w.box("slate", "machine", (0.4, at.y * 1.9, at.z * 0.86), frame @ move(at.x - way * 0.8, 0, at.z * 0.47))
            for k in range(3):
                out = w.random.uniform(0.6, 2.6)
                w.box(below, "rust", (out, at.y * w.random.uniform(1.2, 1.8), 0.2), frame @ move(at.x - way * 0.8 + way * out / 2, 0, (k + 0.7) * at.z / 3.4) @ turn(way * w.random.uniform(-6, 16), "Y"))
            for k in range(5):
                y = (k - 2) / 2 * at.y * 0.9
                w.bar(below, "steel", frame @ Vector((at.x - way * 0.3, y, 0.6)), frame @ Vector((at.x + way * w.random.uniform(-0.2, 1.2), y * 1.05, at.z * w.random.uniform(0.7, 1))), 0.25)
    return side


def boat(w, frame, long=16, paint="teal", cabin="bone"):
    """A fishing boat with a wheelhouse, a mast and a gallows for its net."""
    wide, high = long * 0.3, long * 0.17
    hull(w, frame, long, wide, high, 0, 1, paint, "red", 7)
    x, deck = -long * 0.16, high * 0.95
    w.box(cabin, "calm", (long * 0.24, wide * 0.6, long * 0.15), frame @ move(x, 0, deck + long * 0.075), (0.92, 0.92), bare="b")
    w.box("slate", "machine", (long * 0.245, wide * 0.62, long * 0.045), frame @ move(x, 0, deck + long * 0.105), bare="tb")
    w.box(cabin, "calm", (long * 0.28, wide * 0.7, 0.2), frame @ move(x, 0, deck + long * 0.155))
    top = deck + long * 0.5
    w.bar("slate", "steel", frame @ Vector((long * 0.06, 0, deck)), frame @ Vector((long * 0.06, 0, top)), 0.24)
    w.bar("slate", "steel", frame @ Vector((long * 0.06, 0, deck + long * 0.1)), frame @ Vector((long * 0.36, 0, deck + long * 0.36)), 0.16)
    for q in ((long * 0.47, 0, high * 1.4), (x, 0, deck + long * 0.16)):
        w.rod("slate", frame @ Vector((long * 0.06, 0, top)), frame @ Vector(q), 0.08)
    for side in (-1, 1):
        w.bar(cabin, "steel", frame @ Vector((-long * 0.42, side * wide * 0.34, deck)), frame @ Vector((-long * 0.44, side * wide * 0.26, deck + long * 0.2)), 0.2)
    w.bar(cabin, "steel", frame @ Vector((-long * 0.44, -wide * 0.27, deck + long * 0.2)), frame @ Vector((-long * 0.44, wide * 0.27, deck + long * 0.2)), 0.2)


def coaster(w, frame, long=56, paint="teal", broken=None):
    """A small freighter with its bridge at the stern: 15 m from keel to bridge. `broken` is where a mech stepped on it."""
    wide, high = long * 0.17, long * 0.11

    def part(f, first, last):
        side = hull(w, f, long, wide, high, first, last, paint)
        if first < 0.1:
            x, deck = long * (0.12 - 0.5), high * 1.0
            for k, (a, b) in enumerate(((9, 0.86), (7, 0.74), (6, 0.9))):
                w.box("bone", "calm", (a, wide * b, 2.6), f @ move(x, 0, deck + 1.3 + k * 2.6), bare="b", cut=0.05)
                w.box("slate", "machine", (a + 0.08, wide * b + 0.08, 0.8), f @ move(x, 0, deck + 1.7 + k * 2.6), bare="tb")
            w.box(paint, "calm", (2.6, 2, 3.4), f @ move(x - 2, 0, deck + 9.2), (0.9, 0.9), bare="b")
            w.bar("slate", "steel", f @ Vector((x + 1.6, 0, deck + 7.8)), f @ Vector((x + 1.6, 0, deck + 13)), 0.22)
        for t in (0.36, 0.56):  # hatches
            if first < t - 0.08 and t + 0.08 < last:
                w.box("slate", "ribbed", (long * 0.15, wide * 0.66, 1.1), f @ move(long * (t - 0.5), 0, high + 0.2), bare="b")
        for t in (0.47, 0.72):  # derricks for its freight
            if first < t < last:
                at = Vector((long * (t - 0.5), 0, high * 0.9))
                w.bar("ochre", "steel", f @ at, f @ (at + Z * 8), 0.4)
                w.bar("ochre", "steel", f @ (at + Z * 1.2), f @ (at + Vector((long * 0.12, 0, 6))), 0.24)
                w.rod("slate", f @ (at + Z * 8), f @ (at + Vector((long * 0.12, 0, 6))), 0.09)
        rail(w, "bone", [(side(t, 1).x, side(t, 1).y * s, side(t, 1).z) for s in (1,) for t in (max(first, 0.02), min(last, 0.94))], f, 4, bars=1)

    if broken is None:
        part(frame, 0, 1)
        return
    x = long * (broken - 0.5)
    part(frame @ move(x - 2.4, 0, -high * 0.72) @ turn(11, "Y") @ turn(5) @ move(-x, 0, 0), 0, broken - 0.06)
    part(frame @ move(x + 2.4, 0, -high * 0.72) @ turn(-13, "Y") @ turn(-9) @ move(-x, 0, 0), broken + 0.06, 1)
    for k in range(5):  # between them its bottom, stepped flat
        out = Matrix.Translation((x + w.random.uniform(-3, 3), (k - 2) * wide * 0.3, 0.4 + k % 2 * 0.3))
        w.box("red", "rust", (w.random.uniform(5, 8), wide * 0.4, 0.3), frame @ out @ turn(w.random.uniform(-30, 30)) @ turn(w.random.uniform(-7, 7), "X"))


def lattice(w, paint, frame, low, high, foot, head, tall, step=2.6, thick=0.22):
    """A piece of a drill tower between two heights: four legs that lean in, with braces."""
    half = lambda z: (foot + (head - foot) * z / tall) / 2
    count = max(1, round((high - low) / step))
    zs = [low + (high - low) * i / count for i in range(count + 1)]
    corner = lambda k, z: frame @ Vector(((1, 1, -1, -1)[k] * half(z), (-1, 1, 1, -1)[k] * half(z), z))
    for k in range(4):
        w.bar(paint, "steel", corner(k, low), corner(k, high), thick * 1.5)
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            w.bar(paint, "steel", corner(k, b), corner((k + 1) % 4, b), thick)
            p, q = (k, (k + 1) % 4) if (i + k) % 2 else ((k + 1) % 4, k)
            w.bar(paint, "steel", corner(p, a), corner(q, b), thick * 0.8)


def derrick(w, frame, tall=17.0, paint="rust", kicked=None):
    """A drill tower on its floor, with pipes standing in it and a shed for the engine. `kicked` is how far over its top hangs."""
    w.box("slate", "steel", (9, 9, 0.5), frame @ move(0, 0, 3))
    for x in (-4, 4):
        for y in (-4, 4):
            w.bar("slate", "steel", frame @ Vector((x, y, -0.5)), frame @ Vector((x, y, 3)), 0.5)
    rail(w, "ochre", [(4.4, -4.4, 3.2), (4.4, 4.4, 3.2), (-4.4, 4.4, 3.2), (-4.4, -4.4, 3.2)], frame, 3, bars=1)
    stair(w, "ochre", (9.4, -2.6, 0), (4.6, -2.6, 3.2), frame, 1.2)
    w.box("bone", "calm", (6.4, 4, 3), frame @ move(-8.6, 0.6, 1.5), (0.96, 0.92), bare="b")
    door(w, frame @ move(-8.4, -1.4) @ turn(-90), "slate")
    up = frame @ move(0, 0, 3.2)
    rest = tall - 3.2
    bend = rest if kicked is None else rest * 0.3
    lattice(w, paint, up, 0, bend, 6.4, 1.8, rest)
    top = up
    if kicked is not None:
        top = up @ move(2.6, 0, bend) @ turn(kicked, "Y") @ move(-2.6, 0, -bend)
        lattice(w, paint, top, bend + 0.2, rest, 6.4, 1.8, rest)
    w.box("ochre", "hazard", (2.6, 2.6, 0.9), top @ move(0, 0, rest + 0.4), (0.8, 0.8))
    for k in range(4):
        w.rod("slate", up @ Vector((-1 + k * 0.5, 1.6, 0)), up @ Vector((-0.6 + k * 0.3, 1.0, bend * 0.96)), 0.22)
    for k in range(7):  # pipes beside it
        w.rod("slate", frame @ Vector((-6, 6 + k * 0.4, 0.5 + k % 2 * 0.3)), frame @ Vector((6, 6 + k * 0.4, 0.5 + k % 2 * 0.3)), 0.3)


def tank(w, frame, radius=4.0, high=7.0, paint="bone", pressed=False):
    """A tank of 350 cubic meters. A pressed one is folded like a can."""
    if pressed:
        rings = [(radius * (1.02 + 0.13 * (k % 2)) * (1 + 0.03 * k), -0.2 + k * 0.42) for k in range(5)]
        w.tube(paint, "old", rings, frame @ turn(5, "X"), 6, 4, caps="old")
        return
    w.tube(paint, "calm", [(radius, -0.4), (radius, high)], frame, 6, 4)
    w.tube(paint, "old", [(radius * 1.03, high), (radius * 0.5, high + 0.7), (0.3, high + 0.95)], frame, 6, 4)
    for x in (0, 0.9):
        w.rod("ochre", frame @ Vector((radius + 0.25, x, 0)), frame @ Vector((radius + 0.25, x, high + 1)), 0.1)
    for k in range(int(high / 0.8)):
        w.rod("ochre", frame @ Vector((radius + 0.25, 0, 0.5 + k * 0.8)), frame @ Vector((radius + 0.25, 0.9, 0.5 + k * 0.8)), 0.07)


def truck(w, frame, paint="ochre", load="box"):
    """A truck of 9 m with six wheels. It carries a "box", a "tank" or "earth"."""
    w.box("slate", "machine", (8.6, 1.5, 0.5), frame @ move(0, 0, 1.0))
    w.box(paint, "calm", (2.1, 2.4, 1.5), frame @ move(3.3, 0, 1.75), bare="b")
    w.box(paint, "calm", (1.8, 2.3, 0.95), frame @ move(3.15, 0, 2.95), (0.8, 0.9), bare="b")
    w.box("slate", "machine", (1.86, 2.34, 0.6), frame @ move(3.2, 0, 2.86), (0.86, 0.94), bare="tb")
    if load == "tank":
        w.tube("bone", "calm", [(1.15, -3), (1.25, -2.8), (1.25, 2.8), (1.15, 3)], frame @ move(-1.2, 0, 2.5) @ turn(90, "Y"), 3, 4, caps="steel")
    elif load == "earth":
        w.box(paint, "old", (5.6, 2.4, 1.5), frame @ move(-1.3, 0, 2.1), (1.06, 1.1), bare="b")
        w.box("slate", "machine", (5.2, 2.2, 0.8), frame @ move(-1.3, 0, 3.0), (0.5, 0.4), bare="b")
    else:
        w.box("bone", "ribbed", (5.8, 2.45, 2.6), frame @ move(-1.3, 0, 2.6), bare="b")
    for x in (3.1, -1.9, -3.2):
        for y in (-1.05, 1.05):
            w.tube("slate", "machine", [(0.52, -0.2), (0.52, 0.2)], frame @ move(x, y, 0.52) @ turn(90, "X"), 2, 4, caps="machine")


def dock_crane(w, frame, paint="ochre", fallen=False):
    """A harbor crane on four legs, 15 m to the tip of its arm. A `fallen` one was kicked onto its side."""
    f = frame @ move(0, -5, 2.4) @ turn(82, "X") if fallen else frame
    for x in (-2.6, 2.6):
        for y in (-2.6, 2.6):
            w.bar(paint, "calm", f @ Vector((x, y, 0)), f @ Vector((x * 0.7, y * 0.7, 6)), 0.5)
        w.bar(paint, "steel", f @ Vector((x, -2.6, 0.5)), f @ Vector((x, 2.6, 0.5)), 0.4)
    w.box(paint, "calm", (4.6, 4.6, 0.6), f @ move(0, 0, 6.2))
    w.box("slate", "calm", (5, 2.8, 2.6), f @ move(-1, 0, 7.8), (0.94, 0.94), cut=0.08)
    w.box("bone", "machine", (1.6, 1.4, 1.8), f @ move(2.1, -1.2, 7.5))
    w.truss(paint, f @ Vector((1, 0.4, 8.4)), f @ Vector((11, 0.4, 14.5)), 0.9, 1.8, 0.12)
    w.bar("slate", "steel", f @ Vector((-2, 0.4, 9)), f @ Vector((-1, 0.4, 13)), 0.25)
    for p, q in (((-1, 0.4, 13), (11, 0.4, 14.6)), ((-1, 0.4, 13), (-3.2, 0.4, 9)), ((11, 0.4, 14.4), (11, 0.4, 7))):
        w.rod("slate", f @ Vector(p), f @ Vector(q), 0.1)


def jetty(w, frame, long=40, wide=4.0, high=2.6, gap=None):
    """A pier of planks on posts along X. At `gap`, from 0 to 1, a mech walked through it."""
    count = round(long / 4)
    for i in range(count):
        t = (i + 0.5) / count
        near = 1 if gap is None else abs(t - gap) * long / 9
        sink = max(0.0, 1 - near) if near < 1 else 0.0
        at = frame @ move((t - 0.5) * long, 0, high * (1 - sink * 0.9)) @ turn(w.random.uniform(-24, 24) * sink) @ turn(w.random.uniform(-14, 14) * sink, "X")
        w.box("bone", "steel", (3.9, wide, 0.28), at)
        if not sink:
            for y in (-1, 1):
                p = Vector(((t - 0.5) * long, y * wide * 0.44, 0))
                w.bar("slate", "steel", frame @ (p - Z), frame @ (p + Z * (high + (0.9 if i % 2 else 0))), 0.34)


def mast(w, frame, high=26.0, paint="red", bent=None):
    """A thin radio mast with its wires. `bent` is how far over its upper half hangs."""
    cut = high if bent is None else high * 0.4
    w.truss(paint, frame @ Vector((0, 0, -0.5)), frame @ Vector((0, 0, cut)), 0.7, 1.6, 0.09)
    top = frame @ move(0, 0, cut) @ turn(bent or 0, "Y")
    if bent is not None:
        w.truss(paint, top @ Vector((0, 0, 0)), top @ Vector((0, 0, high - cut)), 0.7, 1.6, 0.09)
    for k in range(3):
        a = k * 2.094
        w.rod("slate", frame @ Vector((0, 0, cut * 0.95)), frame @ Vector((math.cos(a) * cut * 0.5, math.sin(a) * cut * 0.5, 0)), 0.06)


def crates(w, frame, count=8, spread=6.0):
    """Barrels and boxes that lie around."""
    r = w.random
    for _ in range(count):
        at = frame @ move(r.uniform(-spread, spread), r.uniform(-spread, spread)) @ turn(r.uniform(0, 180))
        if r.random() < 0.5:
            w.box(r.choice(("ochre", "rust", "sage")), "old", (1.3, 1.1, 1.0), at @ move(0, 0, 0.45), bare="b")
        else:
            w.tube(r.choice(("teal", "red", "ochre")), "calm", [(0.36, 0), (0.36, 1.0)], at, 1, 6, caps="steel")
