"""Starfall, set Meteor: an iron arm whose fingers are clenched around a meteorite. It is hot in front and trails small rocks.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older arms. Repaired on
2026-12-24: every smooth shell is now a row of overlapping plates like a pauldron, with machinery in the gaps, and the heat of
the fist shows in clear cracks (shoulder of a plate armor, photo by Bryce Edwards, CC BY 2.0)."""

import math
import random
from contextlib import contextmanager

import bmesh
from kit.kit import Part, _curve, box, frame
from kit.remake import pipe
from kit.scratch import between, rock, rock_points, split, wander
from mathutils import Matrix, Vector

GRADE = "Extinction"
COLORS = ("#4f4a47", "#857d74", "#a5672f", "#15161a", "#332c29")
GLOW = "#ff9c84"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 10300

X, Y = (1, 0, 0), (0, 1, 0)
SHOULDER, ELBOW, WRIST = (
    Vector((0, -3, 28)),
    Vector((0, -8.44, 7.72)),
    Vector((0, 0.35, -17.81)),
)


def x_(v):
    return Vector((v, 0, 0))


@contextmanager
def marked(p, name):
    """What is built inside the `with` block gets this mark: `keep` stays as it is in the plain model, `ornament` only shows close up,
    and `inner` faces go away because nobody can see them."""
    start = {channel: len(bm.faces) for channel, bm in p.mesh.items()}
    yield
    for channel, bm in p.mesh.items():
        if len(bm.faces) > start[channel]:
            mark = bm.faces.layers.int.get(name) or bm.faces.layers.int.new(name)
            bm.faces.ensure_lookup_table()
            for face in bm.faces[start[channel] :]:
                face[mark] = 1


def solid(p, channel, rings, inner=(), caps=(True, True)):
    """Joins rings of points. `inner` lists the sides that nobody can see, and `caps` says which ends show."""
    bm = p.mesh[channel]
    mark = bm.faces.layers.int.get("inner") or bm.faces.layers.int.new("inner")
    first = len(bm.faces)
    p.loft(channel, Matrix.Identity(4), rings)
    bm.faces.ensure_lookup_table()
    n = len(rings[0])
    for k in range(len(rings) - 1):
        for side in inner:
            bm.faces[first + k * n + side][mark] = 1
    for end in (0, 1):
        if not caps[end]:
            bm.faces[first + (len(rings) - 1) * n + end][mark] = 1


def skin(p, channel, faces):
    """Loose faces, each with the way it looks. Points at the same place become one."""
    bm = p.mesh[channel]
    look = bm.faces.layers.float_vector.get("out") or bm.faces.layers.float_vector.new("out")
    points = {}
    for face, out in faces:
        corners = []
        for point in face:
            key = tuple(round(c, 3) for c in point)
            if key not in points:
                points[key] = bm.verts.new(point)
            if points[key] not in corners:
                corners.append(points[key])
        if len(corners) > 2 and not bm.faces.get(corners):
            bm.faces.new(corners)[look] = Vector(out).normalized()


def lathe(p, channel, a, b, profile, sides=12, caps=(True, True), turn=0.0):
    """A turned piece, with ends that can stay open where they are covered."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    u = Vector(X) if abs(way.x) < 0.9 else Vector(Y)
    u = (u - way * u.dot(way)).normalized()
    v = way.cross(u)
    rings = []
    for t, r in profile:
        middle = a.lerp(b, t)
        rings.append([middle + (u * math.cos(k) + v * math.sin(k)) * r for k in (math.tau * i / sides + turn for i in range(sides))])
    solid(p, channel, rings, caps=caps)


def stud(p, channel, at, out, r=0.25):
    """A round rivet head."""
    out = Vector(out).normalized()
    lathe(p, channel, at - out * 0.1, at + out * r * 0.8, [(0, r * 1.05), (0.6, r * 0.9), (1, r * 0.5)], 6, (False, True))


def bolt(p, channel, at, out, r=0.4):
    """A hexagon head on a washer."""
    out = Vector(out).normalized()
    lathe(p, channel, at - out * 0.1, at + out * 0.12, [(0, r * 1.35), (1, r * 1.25)], 8, (False, True))
    lathe(p, channel, at + out * 0.1, at + out * r * 0.95, [(0, r), (0.8, r), (1, r * 0.75)], 6, (False, True))


def bar(p, channel, a, b, wide, half, cut=0.2, caps=(True, True)):
    """A square bar from a to b with cut edges. `wide` is the direction of its first half width."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    u = Vector(wide)
    u = (u - way * u.dot(way)).normalized()
    v = way.cross(u)
    ends = half if isinstance(half[0], tuple) else (half, half)
    rings = []
    for middle, (i, k) in zip((a, b), ends, strict=True):
        c = min(cut, i * 0.6, k * 0.6)
        rings.append([middle + u * x + v * y for x, y in box(-i, -k, i, k, c)])
    solid(p, channel, rings, caps=caps)


# A plate cut across: half widths and heights over the line it follows, and where its surface faces there.
SECTION = (
    ((-1, -0.4), (-1, 0)),
    ((-1, 0.6), (-1, 0.4)),
    ((-0.8, 0.86), (-0.4, 1)),
    ((0.8, 0.86), (0.4, 1)),
    ((1, 0.6), (1, 0.4)),
    ((1, -0.4), (1, 0)),
)
LIP = (
    ((-1, -0.36), (-1, 0)),
    ((-1, 0.6), (-1, 0.4)),
    ((-0.8, 0.86), (-0.4, 1)),
    ((0.1, 0.86), (0, 1)),
    ((0.8, 0.86), (0.4, 1)),
    ((1, 0.6), (1, 0.4)),
    ((1, -0.36), (1, 0)),
)


class Shell:
    """The surface of one of the arm's big armor shells, as `shell` in the kit draws it: a curve, and (half width, height) along it."""

    def __init__(self, points, sizes, out, side):
        self.path = _curve([Vector(q) for q in points], 6)
        self.sizes, self.out, self.side = sizes, Vector(out), Vector(side)
        self.long = sum((b - a).length for a, b in zip(self.path, self.path[1:]))

    def middle(self, t):
        x = t * (len(self.path) - 1)
        i = min(max(int(x), 0), len(self.path) - 2)
        return self.path[i].lerp(self.path[i + 1], x - i)

    def size(self, t):
        x = min(max(t, 0), 1) * (len(self.sizes) - 1)
        i = min(int(x), len(self.sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        return [a + (b - a) * f for a, b in zip(self.sizes[i], self.sizes[i + 1])]

    def ridge(self, t):
        ahead = (self.middle(t + 0.02) - self.middle(t - 0.02)).normalized()
        ridge = ahead.cross(self.side).normalized()
        return ridge if ridge.dot(self.out) > 0 else -ridge

    def spot(self, t, where, facing=(0, 1), lift=0.0):
        ridge = self.ridge(t)
        a, b = self.size(t)
        return self.middle(t) + self.side * (where[0] * a + facing[0] * lift) + ridge * (where[1] * b + facing[1] * lift)

    def ring(self, t, lift, section=SECTION):
        return [self.spot(t, where, facing, lift) for where, facing in section]


def lip(p, s, b, way, dice, high, channel):
    """The rolled edge of a plate at share b. Its corner is worn to the bare iron, but not everywhere."""
    one = way / s.long
    lines = []
    corners = LIP if dice.random() < 0.45 else LIP[:3] + LIP[4:]
    for where, facing in corners:
        wide = dice.uniform(0.42, 0.66)
        steps = ((-wide, high - 0.03), (-0.14 - dice.uniform(0, 0.08), high + 0.2), (0.12, high + 0.12), (0.12, high - 0.42))
        lines.append([s.spot(b + one * t, where, facing, lift) for t, lift in steps])
    ahead = (s.middle(b + one) - s.middle(b)).normalized()
    dark, bare = [], []
    for (where, facing), (_, after), m, n in zip(corners, corners[1:], lines, lines[1:]):
        out = s.side * (facing[0] + after[0]) + s.ridge(b) * (facing[1] + after[1])
        dark.append(([m[0], n[0], n[1], m[1]], out.normalized() - ahead * 0.2))
        (bare if dice.random() < 0.72 else dark).append(([m[1], n[1], n[2], m[2]], out.normalized() + ahead * 0.5))
        dark.append(([m[2], n[2], n[3], m[3]], ahead))
    skin(p, channel, dark)
    skin(p, "Secondary", bare)


def lame(p, channel, s, a, b, dice, first=False, last=False, hidden=False):
    """One plate of a row, from share a to b of the shell. Its far edge lies on the next plate, with a rolled lip and a row of
    rivets. b can be smaller than a: then the row runs the other way."""
    way = 1 if b > a else -1
    one = way / s.long  # a stud along the shell
    under, high = -0.26, 0.1
    with marked(p, "keep"):
        rings = [s.ring(a, under), s.ring(b, high)]
        if first:
            rings = [s.ring(a, -0.2), s.ring(a + one * 0.18, 0.0), rings[1]]
        solid(p, channel, rings, inner=(5,) if hidden else (), caps=(first, last))
        lip(p, s, b, way, dice, high, "Primary")
    with marked(p, "ornament"):
        t = b - one * 1.12
        # The plate rises a little toward its edge.
        rise = under + (high - under) * (t - a) / (b - a)
        count = max(2, round(1.44 * s.size(t)[0] / 1.55) + 1)
        for i in range(count):
            u = (-1 + 2 * i / (count - 1)) * 0.72
            stud(p, "Secondary" if channel == "Primary" else "Hardware", s.spot(t, (u, 0.86), (0, 1), rise), s.ridge(t), 0.24)
        for u in (-1, 1):
            stud(p, "Secondary" if channel == "Primary" else "Hardware", s.spot(t, (u, 0.1), (u, 0), rise), s.side * u, 0.2)


def row(p, channel, s, cuts, seed, **more):
    """Plates that overlap from the first cut to the last one."""
    dice = random.Random(seed)
    way = 1 if cuts[-1] > cuts[0] else -1
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        lame(p, channel, s, a - (way * 0.45 / s.long if i else 0), b, dice, first=not i, last=b == cuts[-1], **more)


def ram(p, a, b, r, out=0.42, eyes=X, bands=1):
    """A hydraulic ram: a black barrel with clamps, a bright rod and an eye on a pin at both ends."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    m = a.lerp(b, 1 - out)
    with marked(p, "keep"):
        lathe(p, "Hardware", a, m, [(0, r), (1, r)], 8, (True, False))
        lathe(p, "Primary", m - way * 0.75, m + way * 0.15, [(0, r * 0.98), (0.2, r * 1.28), (1, r * 1.2)], 8, (False, True))
        lathe(p, "Secondary", m, b, [(0, r * 0.52), (1, r * 0.52)], 6, (False, False))
        for end in (a, b):
            q = Vector(eyes).normalized() * r * 1.15
            lathe(p, "Primary", end - q, end + q, [(0, r), (1, r)], 7)
    with marked(p, "ornament"):
        for i in range(bands):
            c = a.lerp(m, (i + 1) / (bands + 1))
            lathe(p, "Primary", c - way * 0.32, c + way * 0.32, [(0, r), (0.2, r * 1.2), (0.8, r * 1.2), (1, r)], 10)
        for end in (a, b):
            for side in (1, -1):
                q = Vector(eyes).normalized() * side
                bolt(p, "Secondary", end + q * r * 1.13, q, r * 0.42)


def hose(p, points, r, clamps, start=True, end=True):
    """A black hose with a clamp every few studs. `clamps` are shares of its length."""
    with marked(p, "keep"):
        path = pipe(p, "Hardware", points, r, 6, 2)
        spots = [Vector(q) for q in path]
        last = len(spots) - 1

        def at(t):
            i = min(int(t * last), last - 1)
            return spots[i].lerp(spots[i + 1], t * last - i), (spots[i + 1] - spots[i]).normalized()

        for t in clamps:
            c, way = at(t)
            lathe(p, "Secondary", c - way * 0.34, c + way * 0.34, [(0, r * 1.45), (1, r * 1.45)], 7)
        for shown, t, turn in ((start, 0, 1), (end, 1, -1)):
            if shown:
                c, way = at(t)
                lathe(p, "Primary", c - way * turn * 0.1, c + way * turn * 0.95, [(0, r * 1.85), (1, r * 1.7)], 6, (False, True))


# The upper arm in its own frame: t runs from the shoulder to the elbow in studs, x out, y to the front.
DOWN = (ELBOW - SHOULDER).normalized()
AHEAD = Vector((0, -DOWN.z, DOWN.y))


def arm(t, x=0.0, y=0.0):
    return SHOULDER + DOWN * t + x_(x) + AHEAD * y


def upper(p):
    s, e = SHOULDER, ELBOW
    # The bearing at the shoulder. Its face toward the mech is a dish, so that its bolts stay behind the rim.
    with marked(p, "keep"):
        hub = [(0, 4.6), (0.08, 5.0), (0.2, 5.0), (0.24, 4.2), (0.72, 4.6), (0.76, 5.6), (0.96, 5.6), (1, 4.8)]
        lathe(p, "Hardware", s + x_(-9), s + x_(7), hub, 16)
        lathe(p, "Accent", s + x_(6.9), s + x_(7.8), [(0, 4.2), (0.5, 4.2), (1, 3.2)], 16, (False, True))
        lathe(p, "Primary", s + x_(-8.8), s + x_(-9.2), [(0, 2.5), (1, 2.3)], 12, (False, True))
        # Two iron clamps around the drum, with a split block that a bolt pulls together.
        for x in (-4.3, -0.9):
            lathe(p, "Primary", s + x_(x - 0.65), s + x_(x + 0.65), [(0, 4.85), (1, 4.85)], 16)
    with marked(p, "ornament"):
        for i in range(10):
            a = math.tau * i / 10
            q = s + Vector((0, math.cos(a), math.sin(a))) * 1.0
            bolt(p, "Secondary", s + Vector((-8.97, math.cos(a) * 3.7, math.sin(a) * 3.7)), (-1, 0, 0), 0.36)
            q = s + Vector((6.9, math.cos(a) * 4.85, math.sin(a) * 4.85))
            lathe(p, "Hardware", q, q + x_(0.6), [(0, 0.4), (0.7, 0.4), (1, 0.26)], 6)
        for x in (-7.0, -6.3):
            lathe(p, "Hardware", s + x_(x - 0.2), s + x_(x + 0.2), [(0, 4.2), (0.3, 5.1), (0.7, 5.1), (1, 4.2)], 24, (False, False))
        for x in (-4.3, -0.9):
            for i in range(12):
                a = math.tau * i / 12 + 0.13
                out = Vector((0, math.cos(a), math.sin(a)))
                stud(p, "Secondary", s + x_(x) + out * 4.84, out, 0.24)
    # The core: a square iron column with ribs, and the plates are bolted to the ribs.
    with marked(p, "keep"):
        bar(p, "Hardware", arm(3.5), arm(19.6), X, ((3.1, 2.9), (2.7, 2.6)), 0.5)
        for t, wide, deep in ((6.4, 3.6, 3.5), (8.9, 3.5, 3.7), (11.4, 3.5, 3.75), (13.9, 3.4, 3.6)):
            bar(p, "Primary", arm(t - 0.35), arm(t + 0.35), X, (wide, deep), 0.5)
        # Brackets carry the ends of the front and the back plates that stand off the core.
        for x in (1.7, -1.7):
            bar(p, "Primary", arm(5.9, x, 3.0), arm(5.9, x, 5.0), X, (0.45, 0.7), 0.15, (False, True))
            bar(p, "Primary", arm(14.6, x, -2.6), arm(14.6, x, -4.4), X, (0.45, 0.7), 0.15, (False, True))
        # The last rib is a yoke that also holds the lower eyes of the rams.
        bar(p, "Primary", arm(15.9), arm(16.9), X, (4.9, 3.0), 0.6)
        bar(p, "Primary", arm(4.2), arm(5.2), X, (5.0, 3.0), 0.6)
    with marked(p, "ornament"):
        for t, wide in ((6.4, 3.6), (8.9, 3.5), (11.4, 3.5), (13.9, 3.4)):
            for x in (1, -1):
                for y in (-1.9, 0, 1.9):
                    stud(p, "Secondary", arm(t, x * wide, y), x_(x), 0.24)
        for t in (7.65, 10.15, 12.65):
            for x in (1, -1):
                # A cooling slot between two ribs.
                bar(p, "Secondary", arm(t, x * 2.85, -1.5), arm(t, x * 2.85, 1.5), X, (0.25, 0.32), 0.1)
    for x in (1, -1):
        ram(p, arm(5.6, x * 4.35, -0.2), arm(16.4, x * 4.35, -0.2), 0.86, 0.4, X, 2)
    # The shoulder guard: plates that run down from its crown, to the front and to the back.
    guard = Shell([(0.6, -9.0, 29.2), (3.9, -3, 33.0), (4.6, 4.8, 28.8)], [(5.4, 2.0), (7.1, 3.1), (6.6, 2.95), (4.8, 1.6)], (0.45, 0.1, 1), (1, -0.1, -0.45))
    dice = random.Random(4)
    for a, b in ((0.86, 1.0), (0.7, 0.88), (0.54, 0.73), (0.17, 0.0), (0.34, 0.15)):
        lame(p, "Primary", guard, a, b, dice, last=b in (0, 1))
    # The crown lies on top of both rows.
    crown(p, guard, 0.31, 0.58, dice)
    side = Shell([(6.6, -2.8, 30.6), (8.0, -4.8, 24.2), (5.7, -7.0, 15.5)], [(4.2, 1.6), (5.4, 2.6), (3.2, 1.5)], X, Y)
    row(p, "Primary", side, (0, 0.24, 0.45, 0.64, 0.82, 1), 11)
    for y in (1, -1):
        plate = [s + Vector((0, y * 4.0, -5.0)), s.lerp(e, 0.5) + Vector((0, y * 4.6, -0.6)), e + Vector((0, y * 3.7, 4.6))]
        plate = Shell(plate, [(3.2, 1.2), (4.2, 1.9), (3.0, 1.1)], (0, y, 0), X)
        row(p, "Secondary", plate, (0, 0.27, 0.52, 0.76, 1), 21 + y)
    with marked(p, "keep"):
        p.slab("Accent", frame((10.6, -8.0, 25.8), Y, (0, 0, 1)), box(0, 0, 6.4, 1.1, 0.25), 0.9, 0.2)
    # Two hoses come out under the front plate and go on over the elbow.
    for x in (1, -1):
        hose(p, [arm(13.6, x * 2.5, 3.4), arm(16.0, x * 2.6, 4.3), arm(18.3, x * 2.3, 4.6), ELBOW + Vector((x * 2.1, 3.7, 1.9))], 0.5, (0.5,), end=False)


def crown(p, s, a, b, dice):
    """The plate on top of a row that runs down to both sides, with a lip at both ends."""
    with marked(p, "keep"):
        solid(p, "Primary", [s.ring(a, 0.12), s.ring((a + b) / 2, 0.16), s.ring(b, 0.12)], caps=(True, True))
        lip(p, s, a, -1, dice, 0.14, "Primary")
        lip(p, s, b, 1, dice, 0.14, "Primary")
    with marked(p, "ornament"):
        for t in (a + 1.12 / s.long, b - 1.12 / s.long):
            for i in range(8):
                stud(p, "Secondary", s.spot(t, (-0.72 + 1.44 * i / 7, 0.86), (0, 1), 0.16), s.ridge(t), 0.24)


# The forearm in its own frame: a share of its length from the elbow to the wrist, x out, y to the front.
ALONG = (WRIST - ELBOW).normalized()
FRONT = Vector((0, -ALONG.z, ALONG.y))


def low(share, x=0.0, y=0.0):
    return ELBOW + ALONG * 27 * share + x_(x) + FRONT * y


def fore(p):
    e, t, d, f = ELBOW, WRIST, ALONG, FRONT
    with marked(p, "keep"):
        hub = [(0, 3.4), (0.05, 3.9), (0.2, 3.9), (0.24, 3.2), (0.76, 3.2), (0.8, 3.9), (0.95, 3.9), (1, 3.4)]
        lathe(p, "Hardware", e + x_(-5.4), e + x_(5.4), hub, 16)
        for s in (1, -1):
            lathe(p, "Accent", e + x_(s * 5.3), e + x_(s * 6.0), [(0, 2.6), (0.6, 2.6), (1, 1.9)], 16, (False, True))
            lathe(p, "Hardware", e + x_(s * 5.9), e + x_(s * 6.5), [(0, 1.1), (0.7, 1.1), (1, 0.8)], 6, (False, True))
            lathe(p, "Primary", e + x_(s * 3.2), e + x_(s * 4.5), [(0, 4.08), (1, 4.08)], 16)
    with marked(p, "ornament"):
        for s in (1, -1):
            for i in range(10):
                a = math.tau * i / 10
                out = Vector((0, math.cos(a), math.sin(a)))
                stud(p, "Secondary", e + x_(s * 3.85) + out * 4.07, out, 0.24)
            lathe(p, "Primary", e + x_(s * 1.45), e + x_(s * 2.25), [(0, 3.2), (0.15, 3.5), (0.85, 3.5), (1, 3.2)], 20, (False, False))
            for i in range(10):
                a = math.tau * i / 10
                out = Vector((0, math.cos(a), math.sin(a)))
                stud(p, "Secondary", e + x_(s * 1.85) + out * 3.5, out, 0.2)
            for i in range(8):
                a = math.tau * i / 8
                stud(p, "Hardware", e + x_(s * 5.72) + Vector((0, math.cos(a), math.sin(a))) * 2.2, x_(s), 0.2)
    with marked(p, "keep"):
        lathe(p, "Hardware", e, t - d, [(0, 3.3), (0.35, 4.2), (0.55, 5.0), (1, 5.2)], 10, (False, False))
    for k, (out, side, x, y, wide) in enumerate(((X, f, 1, 0, 0.98), ((-1, 0, 0), f, -1, 0, 0.92), (f, X, 0, 1, 0.88), (-f, X, 0, -1, 0.9))):
        line = [low(0.16, x * 3.4, y * 3.6), low(0.6, x * 6.2, y * 6.2), low(0.97, x * 6.3, y * 6.2)]
        sizes = [(2.9 * wide, 1.2), (5.0 * wide, 2.5), (5.6 * wide, 2.7), (4.6 * wide, 1.7)]
        s = Shell(line, sizes, out, side)
        channel = "Primary" if x or y > 0 else "Secondary"
        for i, cuts in enumerate(((0, 0.19, 0.365), (0.385, 0.51, 0.63, 0.745), (0.765, 0.88, 1))):
            row(p, channel, s, cuts, 31 + 7 * k + i, hidden=True)
    for x in (1, -1):
        corner = low(0.80, x * 8.4, 0) - f * 3.4 + d * 0.7 * x
        with marked(p, "keep"):
            p.slab("Accent", frame(corner, -d * x, f), box(0, 0, 1.4, 6.8, 0.3), 1.0, 0.2)
    # Machinery in the four gaps between the rows: a ram, and iron straps that hold it to the plates on both sides.
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        o = x_(math.cos(a)) + f * math.sin(a)
        round_ = x_(-math.sin(a)) + f * math.cos(a)
        ram(p, low(0.40) + o * 7.5, low(0.93) + o * 8.0, 0.82, 0.36, round_, 2)
        with marked(p, "keep"):
            for share, r, half in ((0.38, 7.3, 1.5), (0.71, 8.6, 1.7)):
                c = low(share) + o * r
                bar(p, "Primary", c - d * 0.5, c + d * 0.5, round_, (half, 0.62), 0.25)
        with marked(p, "ornament"):
            for share, r, half in ((0.38, 7.3, 1.5), (0.71, 8.6, 1.7)):
                for s in (1, -1):
                    bolt(p, "Secondary", low(share) + o * (r + 0.6) + round_ * s * half * 0.62, o, 0.3)
    # The big ram behind the forearm, from a lug on the elbow to a saddle on the back plates.
    ram(p, low(0.045, 0, -4.9), low(0.375, 0, -8.0), 1.05, 0.4, X, 2)
    with marked(p, "keep"):
        bar(p, "Primary", low(0.045, 0, -2.6), low(0.045, 0, -5.0), X, (0.55, 0.9), 0.3)
        for x in (1, -1):
            bar(p, "Primary", low(0.375, x * 1.6, -5.6), low(0.375, x * 1.6, -8.7), X, (0.32, 0.8), 0.2)
        # Where the hoses of the upper arm meet the elbow, and the hoses that go on into the forearm.
        bar(p, "Primary", e + Vector((-3.0, 3.9, 1.6)), e + Vector((3.0, 3.9, 1.6)), Y, (0.75, 0.6), 0.25)
    for x in (1, -1):
        hose(p, [e + Vector((x * 2.1, 3.9, 1.7)), e + Vector((x * 2.2, 4.5, -0.6)), low(0.12, x * 2.1, 4.6), low(0.2, x * 1.9, 4.2)], 0.5, (0.45,), end=False)
    with marked(p, "keep"):
        lathe(p, "Hardware", low(0.96), low(1.03), [(0, 5.4), (0.2, 6.4), (0.8, 6.4), (1, 5.0)], 16)
        lathe(p, "Glow", low(1.02), low(1.045), [(0, 4.6), (1, 4.4)], 16, (False, True))
    with marked(p, "ornament"):
        for i in range(16):
            a = math.tau * i / 16
            o = x_(math.cos(a)) + f * math.sin(a)
            bolt(p, "Secondary", low(0.995) + o * 6.38, o, 0.3)


def palm():
    """Where the hand stands: x goes across, y to the front of the fist, z out along it."""
    k = math.radians(11)
    turn = Matrix((X, (0, math.cos(k), math.sin(k)), (0, math.sin(k), -math.cos(k)))).transposed().to_4x4()
    return Matrix.Translation(WRIST) @ turn


INSIDE = palm().inverted()


def heat(point):
    """0 at the wrist, 1 at the front of the fist."""
    return between(1.5, 16.5, (INSIDE @ point).z + wander(point, 0.2) * 6 - 3)


def gap(point):
    """Half the width of a crack: a hair at the wrist and wide at the front of the fist."""
    warm = heat(point)
    return (0.09 + 0.29 * warm**1.4) * between(0.05, 0.25, warm)


# The four knuckles in front, where the iron broke off: x of each finger, and how far to the front and out they are.
FINGERS = [-7.0 + i * 4.66 for i in range(4)]


def shade(point, _facing=None):
    """The light in the cracks is dim and red at the wrist and orange at the front, and only the bare knuckles are white-hot."""
    if (INSIDE @ point).z < -1:
        return 0.5, 0.35, 0.25
    away = min((INSIDE @ point - Vector((x, 6.6, 17.2))).length for x in FINGERS)
    much = 0.08 + 0.92 * between(0.12, 0.92, heat(point)) * (1 - 0.36 * between(1.8, 4.2, away))
    # What is dim is also redder.
    return much, much * (0.6 + 0.4 * much), much * (0.4 + 0.6 * much)


SHADES = {"Glow": shade}


def area(face):
    return sum((face[i] - face[0]).cross(face[i + 1] - face[0]).length / 2 for i in range(1, len(face) - 1))


def seeds(faces, apart, dice):
    """Points on a surface that are about this far apart. Each one becomes a scale of the crust."""
    areas = [area(face) for face in faces]
    found = []
    for _ in range(900):
        face = dice.choices(faces, areas)[0]
        i = dice.randrange(1, len(face) - 1)
        u, v = sorted((dice.random(), dice.random()))
        point = face[0] * u + face[i] * (v - u) + face[i + 1] * (1 - v)
        size = apart * dice.uniform(0.6, 1.4)
        if all((point - other).length > (size + around) / 2 for other, around in found):
            found.append((point, size))
    return [point for point, _ in found]


def crust(p, stone, glow, faces, below, inside, scales, wide=gap, open_=()):
    """A surface that broke into scales, with the light on a second surface under it. `faces` and `below` are the same faces on both,
    `inside` gives the point inside that a point looks away from, `wide` says how far the scales are apart, and `open_` are the scales
    that are gone. Returns the broken edges of the scales, down to the light."""
    dice = random.Random(len(faces))
    # Some cracks are deep and some are as thin as a hair, and some scales stand out.
    share = {}
    for i in range(len(scales)):
        for k in range(i):
            share[i, k] = share[k, i] = dice.choice((0.5, 0.8, 1.0, 1.2, 1.4))
    rise = [dice.choice((0, 0, 0.08, 0.16)) for _ in scales]
    cold, hot, walls = [], [], []
    parts = [[] for _ in scales]
    rims = [{} for _ in scales]
    for face, deep in zip(faces, below, strict=True):
        center = sum(face, Vector()) / len(face)
        way = (face[1] - face[0]).cross(face[2] - face[0]).normalized()
        if way.dot(center - inside(center)) < 0:
            way = -way
        if max(wide(point) for point in (*face, center)) < 0.012:
            cold.append((face, way))
            continue
        hot.append((deep, way))
        near = sorted(range(len(scales)), key=lambda i: (scales[i] - center).length)[:12]
        for i in near:
            piece = list(face)
            for k in near:
                if k != i and len(piece) > 2:
                    to = (scales[k] - scales[i]).normalized()
                    edge = (scales[k] + scales[i]) / 2
                    piece = split(piece, [(edge - point).dot(to) - wide(point) * share[i, k] for point in piece])[0]
            if len(piece) > 2 and i not in open_:
                # A scale that stands out does so less where its cracks close.
                piece = [point + (point - inside(point)).normalized() * rise[i] * min(1, wide(point) * 6) for point in piece] if rise[i] else piece
                parts[i].append((piece, way))
                keys = [tuple(round(c, 2) for c in point) for point in piece]
                for m, n, u, v in zip(piece, piece[1:] + piece[:1], keys, keys[1:] + keys[:1]):
                    if (v, u) in rims[i]:
                        del rims[i][v, u]
                    elif (u, v) in rims[i]:
                        del rims[i][u, v]
                    else:
                        rims[i][u, v] = (m, n, way, sum(piece, Vector()) / len(piece))
    # A splinter is no scale.
    whole = [sum(area(piece) for piece, _ in pieces) > 0.9 for pieces in parts]
    cold += [piece for pieces, big in zip(parts, whole) if big for piece in pieces]
    skin(p, stone, cold)
    skin(p, glow, hot)
    for m, n, way, own in (rim for rims_, big in zip(rims, whole) if big for rim in rims_.values()):
        if (m - n).length > 0.05 and max(wide(m), wide(n)) > 0.05:
            out = (n - m).cross(way)
            walls.append(([m, n, n - way * 0.22, m - way * 0.22], out if out.dot((m + n) / 2 - own) > 0 else -out))
    return walls


# A finger piece cut across: a flat back with cut edges.
FINGER = ((-1, -0.8), (-1, 0.5), (-0.7, 0.84), (0.7, 0.84), (1, 0.5), (1, -0.8))


def phalanx(line, sizes, side, core, steps=3, sink=0.2):
    """The faces of one finger piece along a line, those of the light under them, and the point on the line that a point looks away from."""
    path = _curve(line, 4)

    def ring(t, less):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        at = path[i].lerp(path[i + 1], x - i)
        ahead = (path[min(i + 2, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        out = ahead.cross(side).normalized()
        out = out if out.dot(at - core) > 0 else -out
        x = min(max(t, 0), 1) * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        a, b = (u + (v - u) * (x - i) - less for u, v in zip(sizes[i], sizes[i + 1]))
        return [at + side * (u * a) + out * (v * b) for u, v in FINGER]

    def inside(point):
        return min((closest(point, a, b) for a, b in zip(path, path[1:])), key=lambda at: (at - point).length)

    long = sum((b - a).length for a, b in zip(path, path[1:]))
    e = 0.25 / long
    made = []
    for less, shorter in ((0, 0), (sink, sink / long)):
        ways = [(shorter, less + 0.25), *((e + (1 - 2 * e) * i / (steps - 1), less) for i in range(steps)), (1 - shorter, less + 0.25)]
        rings = [ring(t, shrink) for t, shrink in ways]
        faces = [[a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]] for a, b in zip(rings, rings[1:]) for i in range(6)]
        made.append([*faces, rings[0], rings[-1]])
    return made[0], made[1], inside


def closest(point, a, b):
    t = (point - a).dot(b - a) / (b - a).length_squared
    return a.lerp(b, min(max(t, 0), 1))


def hand(p):
    h = palm()
    turn = h.to_3x3()
    out, front = turn @ Vector((0, 0, 1)), turn @ Vector((0, 1, 0))
    dice = random.Random(9)
    core = h @ Vector((0, 0.4, 8.6))
    broken = {"Detail": [], "Primary": [], "Secondary": []}

    def burst(channel, shape, apart, wide=gap, open_=None):
        """One piece of crust. `open_` is a spot where the scale is gone and the light lies bare."""
        scales = seeds(shape[0], apart, dice)
        if open_:
            # The scales around the hole keep away from it.
            scales = [scale for scale in scales if (scale - open_).length > apart * 0.95] + [open_]
        broken[channel] += crust(p, channel, "Glow", *shape, scales, wide, (len(scales) - 1,) if open_ else ())

    with marked(p, "keep"):
        lathe(p, "Hardware", WRIST, WRIST + out * 2.6, [(0, 3.4), (0.3, 4.6), (1, 5.0)], 16, (False, True))
        # The black palm under the plates, so that nobody looks through between them and the rock.
        bar(p, "Hardware", h @ Vector((-6.7, 5.9, 7.6)), h @ Vector((6.7, 5.9, 7.6)), out, (3.4, 1.3), 0.6)
    # The meteorite.
    points, faces = rock_points((9.6, 7.8, 7.6), 4, 3)
    place = h @ Matrix.Translation((0, 0.4, 8.6))
    faces = [[place @ points[i] for i in face] for face in faces]
    below = [[point - (point - core).normalized() * 0.2 for point in face] for face in faces]
    burst("Detail", (faces, below, lambda _point: core), 4.0)
    # The back of the hand: two rows of plates that run toward the knuckles.
    for s in (1, -1):
        back = [h @ Vector(q) for q in ((s * 3.2, 5.0, 1.4), (s * 4.2, 8.6, 5.0), (s * 4.2, 8.9, 9.0))]
        row(p, "Primary", Shell(back, [(2.6, 1.1), (3.9, 1.8), (3.6, 1.3)], front, X), (0, 0.36, 0.7, 1), 61 + s)

    def fresh(point):
        """The backs of the fingers stay dark: their cracks only open right before the knuckles."""
        return gap(point) * between(8.6, 12.0, (INSIDE @ point).z)

    before = None
    for i, x in enumerate(FINGERS):
        line = [
            (1, 8.3, 8.6),
            (1, 8.8, 12.4),
            (0.98, 5.6, 16.0),
            (0.96, -1.2, 16.2),
            (0.92, -6.0, 14.2),
            (0.88, -8.0, 10.0),
            (0.82, -7.2, 6.4),
        ]
        line = [h @ Vector((x * k, y, z)) for k, y, z in line]

        def at(a, t, line=line):
            return line[a].lerp(line[a + 1], t)

        first = Shell([at(0, 0.05), at(0, 0.25), at(0, 0.5)], [(1.85, 1.75), (2.0, 1.85), (2.1, 1.95)], front, X)
        row(p, "Primary", first, (0, 1), 71 + i)
        with marked(p, "keep"):
            pipe(p, "Hardware", [at(0, 0), line[1], at(1, 0.7)], 1.3, 6, 1)
            pin = h @ Vector((x, 7.9, 12.0))
            lathe(p, "Accent", pin - x_(2.14), pin + x_(2.14), [(0, 0.75), (1, 0.75)], 10)
        burst("Primary", phalanx([at(0, 0.44), line[1], at(1, 0.74)], [(1.98, 1.8), (2.02, 1.85), (1.9, 1.75)], Vector(X), core, 4), 3.0, fresh)
        # The knuckle: its scales broke off in front, and it is white-hot there.
        bump = (line[2] - core).normalized()
        tip = line[2] + bump * 0.25
        shape = phalanx([at(1, 0.84), tip, at(2, 0.16)], [(1.85, 1.75), (1.95, 1.8), (1.9, 1.75)], Vector(X), core)
        burst("Primary", shape, 2.2, gap, tip + bump * 1.45)
        burst("Primary", phalanx([at(2, 0.24), at(2, 0.9), at(3, 0.84)], [(1.88, 1.7), (1.94, 1.72), (1.75, 1.55)], Vector(X), core, 4), 3.1)
        burst("Secondary", phalanx([at(4, 0.02), line[5], at(5, 0.9)], [(1.66, 1.45), (1.6, 1.35), (0.9, 0.75)], Vector(X), core), 3.0)
        for a, b in ((at(1, 0.6), at(1, 0.95)), (at(2, 0.1), at(2, 0.32)), (at(3, 0.7), at(4, 0.15))):
            lathe(p, "Glow", a, b, [(0, 1.45), (1, 1.45)], 8, (False, False), math.pi / 8)
        if before:
            # The light between two fingers, a hair at the back of the hand and wide at the knuckles.
            seam = [(line[k].lerp(before[k], 0.5) + (line[k] - core).normalized() * 0.35) for k in range(5)]
            pipe(p, "Glow", [seam[0].lerp(seam[1], 0.35), *seam[1:]], lambda t: 0.35 + 0.65 * min(1, t * 2.5), 5, 2)
        before = line
    thumb = [h @ Vector(q) for q in ((-8.2, 3.0, 3.6), (-10.2, 4.6, 7.4), (-9.6, 3.2, 11.0), (-6.4, 1.0, 13.0))]
    with marked(p, "keep"):
        pipe(p, "Hardware", thumb, 1.2, 6, 1)
    last = [thumb[2].lerp(thumb[3], t) for t in (0.1, 0.6, 1)]
    burst("Secondary", phalanx(last, [(1.7, 1.6), (1.6, 1.5), (0.9, 0.8)], front, core), 2.8)
    for a in range(2):
        b, c = thumb[a].lerp(thumb[a + 1], 0.02), thumb[a].lerp(thumb[a + 1], 0.94)
        plate = Shell(
            [b, b.lerp(c, 0.5), c],
            [(2.0 - 0.2 * a, 1.9), (2.2 - 0.2 * a, 2.1 - 0.2 * a), (1.9 - 0.2 * a, 1.8 - 0.2 * a)],
            (-1, 0, 0),
            (c - b).normalized().cross(X).normalized(),
        )
        row(p, "Secondary", plate, (0, 1), 81 + a)
    with marked(p, "ornament"):
        for channel, walls in broken.items():
            skin(p, channel, walls)


# The small rocks that trail behind the fist, as places in the hand and sizes. Those beside the forearm belong to it.
TRAIL = {
    "Hand": [((9.9, 1.0, 1.6), 1.4)],
    "Fore": [
        ((-9.2, -3.0, -1.5), 1.2),
        ((5.5, -9.2, -2.5), 1.4),
        ((-3.5, 10.2, -4.5), 1.1),
        ((10.4, -2.4, -7.5), 1.0),
        ((2.5, -10.0, -10.5), 0.8),
        ((-6.0, 9.0, -13), 0.75),
        ((9.4, 4.4, -15), 0.65),
    ],
}


def build():
    p = Part("ExtinctionFist", (24, 30, 76), seed=101)
    for i, (piece, make) in enumerate((("Upper", upper), ("Fore", fore), ("Hand", hand))):
        with p.piece(piece):
            make(p)
            for k, (at, big) in enumerate(TRAIL.get(piece, [])):
                place = Matrix.Translation(palm() @ Vector(at)) @ Matrix.Rotation(k * 1.3 + i, 4, (0.3, 0.5, 0.8))
                rock(
                    p,
                    "Detail" if piece == "Hand" else "Hardware",
                    place,
                    (big * 1.15, big, big * 0.8),
                    20 + k,
                )
    hidden = p.trim_hidden

    def trim_hidden():
        for bm in p.mesh.values():
            out, inner = bm.faces.layers.float_vector.get("out"), bm.faces.layers.int.get("inner")
            for face in bm.faces if out else ():
                if face[out].length > 0.5 and face.normal.dot(face[out]) < 0:
                    face.normal_flip()
            if inner:
                bmesh.ops.delete(bm, geom=[face for face in bm.faces if face[inner]], context="FACES")
        gone = hidden()
        for bm in p.mesh.values():
            keep, extra = bm.faces.layers.int.get("keep"), bm.faces.layers.int.get("ornament")
            if keep and extra and all(face[keep] or face[extra] for face in bm.faces):
                # The builder only takes the ornaments off a mesh that has something else besides them and what is kept.
                max((face for face in bm.faces if face[keep]), key=lambda face: face.calc_area())[keep] = 0
        for bm in p.mesh.values():
            for layers in (bm.faces.layers.float_vector, bm.faces.layers.int):
                for name in ("out", "inner"):
                    if layers.get(name):
                        layers.remove(layers[name])
        return gone

    p.trim_hidden = trim_hidden
    # The scales of the crust and the rivets are many small pieces, and looking for loose ones among them takes minutes.
    p.loose = lambda _far: []
    return p
