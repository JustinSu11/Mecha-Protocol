"""Stopped Clock: a railgun made of a clock that stands still. A great black clock wheel with a bite broken out of it stands around the rails, four hooks reach out through the bite to the muzzle, and an hourglass of red light is clamped shut behind it.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from parts.ForbiddenRailgun2 import V, bar, dark, flank, lamp, level, quads, shining, step, stud

GRADE = "Forbidden"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#211720",
    "Secondary": "#523a46",
    "Accent": "#d8a446",
    "Gold": "#f0c468",
    "Hardware": "#131115",
    "Detail": "#a3979c",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
# The brightest light. Darker light is a deeper red.
GLOW = "#ff8a9e"
PLAIN = 9000

NECK, LONG = -12.55, 4.45  # where the hourglass is thinnest, and how far it reaches from there
WHEEL = 6.4  # the middle of the great wheel
# It stands along the gun, so that both flanks and both quarters see its face.
UPRIGHT = Matrix.Translation((0, WHEEL, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")


# ---------------------------------------------------------------- shapes


def lathe(q, ch, y0, y1, prof, sides=14):
    spun(q, ch, yv(y0), yv(y1), prof, sides)


def lame(q, ch, turn, points, a0, a1, n=3):
    """A piece of a ring around the long axis from angle a0 to a1, in degrees. `points` is its cut as (radius, y)."""
    rings = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        rings.append([(math.cos(a) * r, y, math.sin(a) * r) for r, y in points])
    q.loft(ch, turn, rings)


def flat(r0, r1, y0, y1):
    return [(r0, y0), (r1, y0), (r1, y1), (r0, y1)]


def gear(q, ch, y, r, inner, teeth, thick, deep=0.6, phase=0.0):
    """A toothed wheel around the long axis. Its hole is closed by what sits in it."""
    outline = []
    for i in range(teeth):
        for t, k in ((0.0, r - deep), (0.16, r), (0.44, r), (0.6, r - deep)):
            a = TAU * (i + t + phase) / teeth
            outline.append((math.cos(a), math.sin(a), k))
    n, h = len(outline), thick / 2
    points = [(c * (k if out else inner), y + d, s * (k if out else inner)) for out, d in ((0, h), (1, h), (1, -h), (0, -h)) for c, s, k in outline]
    quads(q, ch, FLAT, points, [(b * n + i, b * n + n + i, b * n + n + (i + 1) % n, b * n + (i + 1) % n) for b in range(3) for i in range(n)])


def rim(q, ch, y, out, r0, r1, high, sides=12):
    """A flat gold ring on the face of a wheel that looks along the gun (`out` 1) or back (-1)."""
    a = [(math.cos(TAU * i / sides), math.sin(TAU * i / sides)) for i in range(sides)]
    points = [(c * r, y + d * out, s * r) for r, d in ((r0, -0.1), (r0, high), (r1, high), (r1, -0.1)) for c, s in a]
    faces = [(b * sides + i, b * sides + sides + i, b * sides + sides + (i + 1) % sides, b * sides + (i + 1) % sides) for b in range(3) for i in range(sides)]
    quads(q, ch, FLAT, points, faces if out > 0 else [f[::-1] for f in faces])


def pipe_of(q, ch, a, b, r, sides=10):
    """A round piece between two others, without its ends."""
    f, long = along(a, b), (Vector(b) - Vector(a)).length
    points = [f @ V(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for z in (0, long) for i in range(sides)]
    quads(q, ch, FLAT, points, [(i, (i + 1) % sides, (i + 1) % sides + sides, i + sides) for i in range(sides)])


def spine(points, stations):
    """Points, and the ways along and across, spread evenly over a smooth curve."""
    path = curve([Vector(p) for p in points], 8)
    long = [0.0]
    for a, b in zip(path, path[1:]):
        long.append(long[-1] + (b - a).length)

    def spot(t):
        d = min(max(t, 0), 1) * long[-1]
        for i in range(len(path) - 1):
            if d <= long[i + 1]:
                return path[i].lerp(path[i + 1], (d - long[i]) / max(1e-6, long[i + 1] - long[i]))
        return path[-1]

    return [(spot(t), (spot(t + 0.02) - spot(t - 0.02)).normalized()) for t in stations]


def blade(q, ch, stations, sizes, out, section):
    """A long piece along a curve. `sizes` are half its width and its height at each station, and `out` is where its back looks."""
    rings = []
    for (c, t), (w, h) in zip(stations, sizes):
        up = (out - t * out.dot(t)).normalized()
        side = up.cross(t)
        rings.append([tuple(c + side * x * w + up * z * h) for x, z in section])
    q.loft(ch, FLAT, rings)


def jewel(q, place, r, much=0.72):
    """A round red stone in a gold setting. `place` looks out."""
    o, n = place @ V(0, 0, 0), (place.to_3x3() @ V(0, 0, 1)).normalized()
    spun(q, "Gold", o - n * 0.1, o + n * 0.24, [(0, r), (1, r * 0.9)], 8)
    spun(q, "Glow", o + n * 0.1, o + n * 0.42, [(0, r * 0.7), (1, r * 0.4)], 8)
    for h, k, m in ((0.1, 0.7, 0.7), (0.42, 0.4, 1.0)):
        shining([o + n * h + (place.to_3x3() @ V(math.cos(TAU * a / 8), math.sin(TAU * a / 8), 0)) * r * k for a in range(8)], much * m)


# ---------------------------------------------------------------- the rails and the hooks


CLAMPS = ((12.6, 2.0), (16.7, 2.1), (20.6, 1.9))


def rail(q, small, s):
    """A black conductor with a red line on both flanks. Its back is a ratchet, as in a clock, whose teeth point to the muzzle."""
    points = lambda x0, x1, pts: [[(x, y, s * z) for y, z in (pts if s > 0 else pts[::-1])] for x in (x0, x1)]
    bed = [(-4.3, 0.85), (22.6, 0.85), (23.3, 1.08), (22.4, 1.55), (17, 1.75), (-4.3, 1.75)]
    q.loft("Hardware", FLAT, points(-1.0, 1.0, bed))
    for x in (-1, 1):
        lamp(q, flank(x, 12.6, s * 1.33, x), 17.6, 0.26, -0.05, 0.12, 0.55)
        lamp(q, flank(x, -2.2, s * 1.33, x), 1.6, 0.26, -0.05, 0.12, 0.55)
        q.loft("Gold", FLAT, points(*sorted((x * 0.86, x * 1.16)), [(-3.9, 0.78), (22.4, 0.78), (22.7, 0.98), (-3.9, 0.98)]))
    y = 2.7
    while y < 21.8:
        step(q, "Detail", frame((0, y, s * 0.87), X, (0, -s, 0)), 1.3, 0.8, 0, 0.2, 0.06)
        y += 1.95
    bar(q, "Glow", -0.6, 0.6, 10.2, 20.4, s * 1.6, s * 1.96)
    shining([(x, 10.2 + 10.2 * k / 9, s * 1.88) for x in (-0.6, 0.6) for k in range(10)], 0.58)
    # Caps on its back where no teeth stand.
    for y in (-2.45, 3.7, 9.3):
        f = frame((0, y, s * 1.75), (s, 0, 0), Y)
        step(small, "Secondary", f, 1.5, 1.3, -0.02, 0.18, 0.07)
        step(small, "Gold", f, 0.36, 0.7, 0.1, 0.27, 0.05)
        for x in (-1, 1):
            for v in (-0.85, 0.85):
                stud(small, f, x * 0.72, v, 0, 0.13)
    for y in (10.4, 13.3, 14.65, 17.4, 18.75):
        high = 2.65 - (y - 10) * 0.035
        for ch, w, d in (("Accent", 0.92, 0.0), ("Primary", 0.78, 0.13)):
            tooth = [(y + d * 0.5, 1.87), (y + 1.25 - d * 0.5, 1.87), (y + 1.3 - d * 0.6, high - 0.25 + d), (y + 1.0, high + d), (y + d * 0.5, 2.15 + d)]
            q.loft(ch, FLAT, points(-w, w, tooth))
        for x in (-1, 1):
            stud(small, flank(x * 0.92, y + 0.8, s * 2.2, x), 0, 0, 0, 0.14)


def clamp(q, small, y, r):
    """An eight-sided bezel around both rails, with a red stone on each flank and marks like on the edge of a dial."""
    turn = math.pi / 8
    k = 1 / math.cos(turn)
    for ch, r0, r1, half in (("Accent", r - 0.3, r, 0.52), ("Primary", r - 0.62, r + 0.13, 0.36)):
        rings = [[(math.cos(TAU * i / 8 + turn) * a * k, y + d, math.sin(TAU * i / 8 + turn) * a * k) for i in range(8)] for a, d in ((r0, half), (r1, half), (r1, -half), (r0, -half))]
        q.loft(ch, FLAT, rings, caps=False)
    for x in (-1, 1):
        jewel(q, flank(x * (r + 0.12), y, 0, x), 0.6)
        for z in (-0.86, 0.86):
            stud(small, flank(x * (r + 0.13), y, z, x), 0, 0, 0, 0.14)
        for s in (1, -1):
            bar(small, "Detail", x * 0.9, x * (r - 0.5), y - 0.25, y + 0.25, s * 1.0, s * 1.5)
    for s in (1, -1):
        bar(q, "Hardware", -0.5, 0.5, y - 0.3, y + 0.3, s * 1.8, s * (r - 0.4))
        f = frame((0, y, s * (r + 0.13)), (s, 0, 0), Y)
        step(q, "Secondary", f, 1.3, 0.44, -0.05, 0.16, 0.05)
        for x in (-0.9, 0.9):
            stud(small, f, x * 0.92, 0, 0, 0.13)


KITE = [(-1, 0.0), (0, -0.62), (1, 0.0), (0.34, 0.85), (-0.34, 0.85)]
EDGE = [(-1.13, -0.1), (1.13, -0.1), (1.13, 0.1), (-1.13, 0.1)]
RIDGE = [(-0.22, 0.7), (0.22, 0.7), (0, 1.08)]


def hook_line(x, z):
    """From the fork through the open inside of the great wheel, out through its bite, and to the muzzle."""
    return [(x * 1.75, -6.9, z * 1.6), (x * 1.95, -3.4, z * 1.35), (x * 1.98, 1.0, z * 1.25), (x * 1.98, 6.4, z * 1.2), (x * 1.95, 10.4, z * 1.35), (x * 2.2, 13.6, z * 1.9), (x * 2.15, 17.2, z * 2.2), (x * 1.5, 21.4, z * 1.8), (x * 0.45, 23.95, z * 1.05)]


def hook_size(t):
    table = [(0, 0.44, 0.46), (0.54, 0.44, 0.48), (0.66, 0.8, 0.8), (0.78, 0.98, 1.0), (0.9, 0.64, 0.7), (1, 0.08, 0.1)]
    for (a, w0, h0), (b, w1, h1) in zip(table, table[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return w0 + (w1 - w0) * k, h0 + (h1 - h0) * k
    return table[-1][1:]


def hooks(q, small):
    """The four hooks: black blades with gold edges, in three pieces over a red core, thin where they pass through the wheel."""
    for x in (-1, 1):
        for z in (-1, 1):
            out = V(x, 0, z).normalized()
            line = hook_line(x, z)
            for t0, t1 in ((0.24, 0.32), (0.53, 0.61)):
                stations = spine(line, (t0, t1))
                blade(q, "Glow", stations, [[v * 0.66 for v in hook_size(t)] for t in (t0, t1)], out, [(-1, -0.2), (0, -0.75), (1, -0.2), (0, 0.8)])
                shining([c for c, _ in stations], 0.6)
            for t0, t1, n in ((0.0, 0.265, 2), (0.295, 0.555, 2), (0.585, 1.0, 5)):
                for ch, section, e in (("Primary", KITE, 0), ("Accent", EDGE, 0.006), ("Gold", RIDGE, 0.006)):
                    ts = [t0 + e + (t1 - t0 - 2 * e) * k / n for k in range(n + 1)]
                    blade(q, ch, spine(line, ts), [hook_size(t) for t in ts], out, section)
            # Rivets on both faces of the ridge, and a dark sleeve over each joint.
            for t in (0.04, 0.12, 0.2, 0.33, 0.4, 0.47, 0.61, 0.67, 0.73, 0.83, 0.88):
                (c, along_), = spine(line, [t])
                w, h = hook_size(t)
                up = (out - along_ * out.dot(along_)).normalized()
                side = up.cross(along_)
                for k in (-1, 1):
                    n = (side * k * 0.8 + up * 0.62).normalized()
                    stud(small, face(c + side * k * w * 0.67 + up * h * 0.42, along_, n.cross(along_), n), 0, 0, 0, 0.12)
            # The moon of a clock's hand, where the hook is widest: a gold ring with a red stone in it.
            (c, along_), = spine(line, [0.78])
            up = (out - along_ * out.dot(along_)).normalized()
            f = face(c + up * 1.02, along_, up.cross(along_), up)
            jewel(q, f, 0.72)
            # What holds them: a lug on each clamp.
            for y, r in CLAMPS:
                near = min(spine(line, [k / 60 for k in range(61)]), key=lambda c: abs(c[0].y - y))[0]
                a = V(x, 0, z).normalized() * (r - 0.1) + yv(y)
                q.loft("Hardware", along(a, near), [[(i * 0.36, j * 0.36, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h in (0, (near - a).length)])
                m = a.lerp(near, 0.4)
                d = (near - a).normalized() * 0.14
                spun(small, "Accent", m - d, m + d, [(0, 0.56), (1, 0.56)], 8)


# ---------------------------------------------------------------- the great wheel


INNER, OUTER, HALF = 3.32, 4.42, 1.2  # its rim: from where to where, and half its width
GONE = (0, 1, 2)  # the hours that broke off, counted from the muzzle


def wheel(q, small):
    """The great wheel of a clock. Nine of its twelve hours are left. The bite is where the hooks reach out to the muzzle."""
    turn = UPRIGHT
    at_ = lambda a, r, y=0.0: across(math.radians(a))[0] * r + yv(y)
    half, m = 13.4, (INNER + OUTER) / 2
    left = [i for i in range(12) if i not in GONE]
    for i in left:
        a = 30 * i
        cut_ = [(INNER, -HALF + 0.1), (INNER + 0.1, -HALF), (OUTER - 0.18, -HALF), (OUTER, -HALF + 0.18), (OUTER, HALF - 0.18), (OUTER - 0.18, HALF), (INNER + 0.1, HALF), (INNER, HALF - 0.1)]
        lame(q, "Primary", turn, cut_, a - half, a + half, 2)
        for r0, r1 in ((INNER - 0.08, INNER + 0.07), (OUTER - 0.17, OUTER - 0.03)):
            lame(q, "Accent", turn, flat(r0, r1, -HALF - 0.1, HALF + 0.1), a - half + 0.8, a + half - 0.8, 2)
        # Two teeth for each hour, and its mark on both faces and on the rim.
        for b in (a - 7.5, a + 7.5):
            e, t = across(math.radians(b))
            step(q, "Primary", turn @ face(e * (OUTER - 0.1), Y, t, e), 1.9, 0.82, 0, 0.66, 0.17)
            step(small, "Secondary", turn @ face(e * (OUTER + 0.56), Y, t, e), 1.1, 0.26, -0.05, 0.06, 0.02)
        e, t = across(math.radians(a))
        step(q, "Gold", turn @ face(e * OUTER, Y, t, e), 1.6, 0.26, -0.05, 0.18, 0.05)
        for s in (1, -1):
            for d in (-0.3, 0.3) if i % 3 == 0 else (0,):
                mark = turn @ face(at_(a, m, s * HALF) + t * d, t, e, (0, s, 0))
                step(q, "Gold", mark, 0.44, 0.76, -0.05, 0.14, 0.04)
                lamp(q, mark, 0.27, 0.58, 0.05, 0.26, 0.72)
            for b in (-9.5, 9.5):
                u, v = across(math.radians(a + b))
                stud(small, turn @ face(at_(a + b, m, s * HALF), v, u, (0, s, 0)), 0, 0, 0, 0.15)
    # The light in the seams between the hours, and the dark tongue that joins them.
    for i in left:
        if (i + 1) % 12 in GONE:
            continue
        a = 30 * i + 15
        lame(q, "Glow", turn, flat(INNER + 0.14, OUTER - 0.14, -HALF + 0.26, HALF - 0.26), a - 2.4, a + 2.4, 1)
        shining([turn @ at_(a, r, y) for r in (INNER, OUTER) for y in (-HALF, HALF)], 0.6)
    # Where it broke, one half of the rim reaches farther than the other, and light shows in the wound.
    for a, k in ((75, -1), (345, 1)):
        for y0, y1, far in ((-HALF + 0.12, -0.3, 6.5), (0.25, HALF - 0.12, 3.2)):
            lame(q, "Primary", turn, flat(INNER + 0.1, OUTER - 0.12, y0, y1), *sorted((a + far * k, a - 4 * k)), 1)
        lame(q, "Glow", turn, flat(INNER + 0.2, OUTER - 0.22, -HALF + 0.3, HALF - 0.3), *sorted((a + 1.6 * k, a - 2.6 * k)), 1)
        shining([turn @ at_(a, r, y) for r in (INNER, OUTER) for y in (-HALF, HALF)], 0.85)
    # Spokes hold the rim on the saddle.
    for a in SPOKES:
        e, t = across(math.radians(a))
        for ch, w, y in (("Hardware", 0.74, 0.46), ("Accent", 0.32, 0.58)):
            long, thin = (2.0, 0.9) if a != BROKEN else (1.15 if ch == "Hardware" else 0.95, 1.2)
            q.loft(ch, turn @ along(e * 1.6, e * 4), [[(p * k, d * y, h) for p, d in ((-w / 2, -1), (w / 2, -1), (w / 2, 1), (-w / 2, 1))] for h, k in ((0, 1.5), (long, thin))])
        if a == BROKEN:
            lamp(q, turn @ face(e * 2.75, Y, t, e), 0.5, 0.4, -0.05, 0.22, 0.95)
            continue
        for s in (1, -1):
            stud(small, turn @ face(e * 2.75 + yv(s * 0.56), t, e, (0, s, 0)), 0, 0, 0, 0.13)
        step(q, "Secondary", turn @ face(e * (INNER - 0.06), Y, t, -e), 1.8, 0.95, -0.02, 0.24, 0.08)


# Where its spokes stand. The one that led to the bite is snapped off.
SPOKES, BROKEN = (42, 90, 138, 222, 270, 318), 42


# ---------------------------------------------------------------- the saddle and the fork


def octagon(q, ch, y0, y1, r, inner=None):
    """An eight-sided plate or ring around the long axis."""
    turn, k = math.pi / 8, 1 / math.cos(math.pi / 8)
    ring_ = lambda a, y: [(math.cos(TAU * i / 8 + turn) * a * k, y, math.sin(TAU * i / 8 + turn) * a * k) for i in range(8)]
    if inner is None:
        q.loft(ch, FLAT, [ring_(r, y1), ring_(r, y0)])
    else:
        q.loft(ch, FLAT, [ring_(a, y) for a, y in ((inner, y1), (r, y1), (r, y0), (inner, y0))], caps=False)


def seat(q, small, y0, high=2.28, long=1.25):
    """A black block that both rails run through."""
    for ch, x, z, y in (("Hardware", 1.2, high - 0.18, long), ("Accent", 1.3, high - 0.08, long - 0.25), ("Primary", 1.36, high, long - 0.45)):
        rings = [[(i * a, y0 + y1, j * b) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for a, b, y1 in ((x - 0.25, 1.6, -y), (x, z, -y), (x, z, y), (x - 0.25, 1.6, y))]
        q.loft(ch, FLAT, rings, caps=False)
    for s in (1, -1):
        f = frame((0, y0, s * high), (s, 0, 0), Y)
        step(q, "Secondary", f, 1.5, long * 0.8, -0.02, 0.2, 0.08)
        step(q, "Gold", f, 0.5, 0.5, 0.1, 0.34, 0.06)
        for x in (-1, 1):
            # A lug holds each hook on its way to the muzzle.
            q.loft("Hardware", along((x * 1.2, y0, s * 1.22), (x * 1.98, y0, s * 1.22)), [[(i * 0.4, j * 0.4, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h in (0, 0.7)])
            c, along_ = min(spine(hook_line(x, s), [k / 80 for k in range(81)]), key=lambda c: abs(c[0].y - y0))
            spun(q, "Accent", c - along_ * 0.3, c + along_ * 0.3, [(0, 0.64), (1, 0.64)], 6)
            for y in (-0.34, 0.34):
                stud(small, f, x * 0.58, y, 0.18, 0.11)


def saddle(q, small):
    """The block that carries the bearing on both sides."""
    seat(q, small, 0)
    # A little smaller than it was drawn, so that the hooks stay in sight.
    smaller = Matrix.Diagonal((1, 0.9, 0.9, 1))
    with q.placed(smaller), small.placed(smaller):
        for s in (1, -1):
            dial(q, small, s)


def axle(q, small):
    """The middle of the great wheel: its block on the rails, and a gold boss with a red stone on both sides."""
    seat(q, small, WHEEL, 1.98, 0.95)
    for x in (-1, 1):
        out = lambda d, x=x: (x * d, WHEEL, 0)
        pipe_of(q, "Hardware", out(0), out(2.0), 0.82, 10)
        spun(q, "Accent", out(1.5), out(1.72), [(0, 0.98), (1, 0.98)], 12)
        spun(q, "Primary", out(1.9), out(2.5), [(0, 1.02), (0.6, 1.02), (1, 0.86)], 12)
        jewel(q, flank(x * 2.45, WHEEL, 0, x), 0.62)
        for i in range(6):
            a = TAU * i / 6
            stud(small, flank(x * 2.47, WHEEL + math.cos(a) * 0.74, math.sin(a) * 0.74, x), 0, 0, 0, 0.1)


def fork(q, small):
    """The front of the breech: two black cheeks that grip the roots of the rails, with the small wheels of the clock on them."""
    octagon(q, "Hardware", -7.4, -6.2, 2.36)
    octagon(q, "Accent", -7.0, -6.5, 2.54, 2.36)
    octagon(q, "Primary", -7.15, -6.62, 2.68, 2.3)
    # The mouth between the rails.
    bar(q, "Hardware", -1.15, 1.15, -6.4, -3.6, -1.2, 1.2)
    f = face((0, -3.6, 0), X, Z, Y)
    step(q, "Gold", f, 1.7, 1.3, -0.05, 0.16, 0.06)
    lamp(q, f, 1.2, 0.86, 0.1, 0.24, 0.55)
    lamp(q, f, 0.7, 0.46, 0.1, 0.36, 1.0)
    for s in (1, -1):
        # A lid over the roots of the rails, with a red slit.
        bar(q, "Hardware", -1.05, 1.05, -6.4, -3.5, s * 1.2, s * 1.8)
        f = frame((0, -4.95, s * 1.8), (s, 0, 0), Y)
        step(q, "Accent", f, 2.3, 2.7, -0.1, 0.12, 0.04)
        step(q, "Primary", f, 2.06, 2.46, 0.05, 0.28, 0.1)
        step(small, "Secondary", f, 1.3, 1.7, 0.2, 0.4, 0.08)
        lamp(q, f, 0.34, 1.1, 0.25, 0.5, 0.6)
        for x in (-0.8, 0.8):
            for y in (-0.95, 0, 0.95):
                stud(small, f, x, y, 0.26, 0.13)
    for x in (-1, 1):
        o = [(-6.4, -1.3), (-4.1, -1.3), (-3.0, -0.75), (-3.0, 0.75), (-4.1, 1.3), (-6.4, 1.3)]
        for ch, d, x0, x1 in (("Hardware", 0.14, 1.1, 1.8), ("Accent", 0.0, 1.45, 1.95), ("Primary", 0.13, 1.7, 2.12)):
            shape = [(y + (d if y < -5 else -d if y > -3.5 else 0), z - math.copysign(d, z)) for y, z in o]
            q.loft(ch, flank(0, 0, 0, x), [[(y * x, z, h) for y, z in (shape if x > 0 else shape[::-1])] for h in (x0, x1)])
        train(q, small, x)
    for i in range(8):
        e, t = across(TAU * i / 8)
        stud(small, face(e * 2.66 + yv(-6.88), t, Y, e), 0, 0, 0, 0.17)


def dial(q, small, s):
    """The round black bearing is the clock itself: twelve marks around it, and its two hands stand still just before midnight."""
    out = lambda d: (s * d, 0, 0)
    pipe_of(q, "Hardware", (0, 0, 0), out(1.4), 0.8, 10)
    spun(q, "Hardware", out(1.25), out(2.9), [(0, 1.38), (1, 1.38)], 12)
    spun(q, "Accent", out(1.42), out(1.62), [(0, 1.5), (1, 1.5)], 12)
    spun(q, "Primary", out(2.55), out(3.05), [(0, 1.5), (0.5, 1.92), (1, 1.92)], 12)
    spun(q, "Accent", out(2.98), out(3.2), [(0, 2.02), (1, 2.02)], 12)
    spun(q, "Primary", out(3.1), out(3.42), [(0, 1.92), (1, 1.88)], 12)
    spun(q, "Hardware", out(3.2), out(4.45), [(0, 1.5), (0.9, 1.5), (1, 1.4)], 12)
    spun(q, "Gold", out(4.05), out(4.25), [(0, 1.6), (1, 1.6)], 12)
    pipe_of(q, "Glow", out(3.42), out(3.72), 1.56, 12)
    shining([V(s * 3.6, math.cos(k) * 1.56, math.sin(k) * 1.56) for k in range(6)], 0.6)
    for i in range(12):
        a = TAU * i / 12
        e = V(0, math.cos(a), math.sin(a))
        step(q if i % 3 == 0 else small, "Gold", frame(V(s * 3.42, 0, 0) + e * 1.74, e.cross(V(s, 0, 0)), e), 0.16 if i % 3 else 0.4, 0.26, -0.05, 0.14, 0.03)
    f = flank(s * 4.45, 0, 0, s)
    for a, long, wide, z in ((120, 1.28, 0.13, 0.0), (92, 0.84, 0.17, 0.12)):
        m = f @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation((0, 0, z))
        q.loft("Gold", m, [[(0, -wide * 0.6, k), (long * 0.7, -wide, k), (long, 0, k), (long * 0.7, wide, k), (0, wide * 0.6, k)] for k in (0, 0.16)])
    spun(q, "Accent", out(4.4), out(4.86), [(0, 0.27), (1, 0.22)], 8)
    spun(q, "Glow", out(4.8), out(5.0), [(0, 0.16), (1, 0.1)], 6)
    shining([V(s * 5, 0, 0)], 0.7)
    for i in range(12):
        a = TAU * i / 12
        spot = f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((1.18, 0, 0))
        step(small, "Detail", spot, 0.24, 0.09 if i % 3 else 0.17, -0.02, 0.1, 0.02)


def train(big, small, s):
    """The small wheels that drove the great one, on the cheeks of the fork."""
    base = flank(s * 2.12, 0, 0, s)
    for y, z, r, n, up in ((-5.35, 0.12, 0.86, 7, 0.02), (-4.05, -0.28, 0.55, 6, 0.12)):
        place = base @ Matrix.Translation((y * s, z, up))
        q = big if r > 0.6 else small
        ring_ = []
        for i in range(n):
            for t, k in ((0.0, 0.78), (0.2, 1.0), (0.5, 1.0), (0.7, 0.78)):
                a = TAU * (i + t) / n
                ring_.append((math.cos(a) * r * k, math.sin(a) * r * k))
        m = len(ring_)
        quads(q, "Gold", place, [(a, b, h) for h in (-0.15, 0.2) for a, b in ring_], [tuple(range(m, 2 * m)), *((i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m))])
        spun(q, "Hardware", place @ V(0, 0, 0.15), place @ V(0, 0, 0.36), [(0, r * 0.52), (1, r * 0.46)], 8)
        stud(small, place, 0, 0, 0.36, 0.14)
        for i in range(5):
            a = TAU * i / 5
            stud(small, place, math.cos(a) * r * 0.64, math.sin(a) * r * 0.64, 0.18, 0.07)
    lamp(big, base @ Matrix.Translation((-3.45 * s, 0.4, 0)), 0.3, 0.5, -0.05, 0.12, 0.7)


# ---------------------------------------------------------------- the hourglass


GLASS = [(t, r * 0.68) for t, r in ((0, 2.5), (0.1, 2.9), (0.2, 3.02), (0.3, 2.72), (0.4, 1.75), (0.5, 0.62), (0.6, 1.75), (0.7, 2.72), (0.8, 3.02), (0.9, 2.9), (1, 2.5))]
# Where the four cells stand around it: close to the top and the bottom, so that its flanks are open.
CELLS = [math.radians(a) for a in (58, 122, 238, 302)]


def glass_at(y):
    t = (y - NECK + LONG) / (2 * LONG)
    for (a, r0), (b, r1) in zip(GLASS, GLASS[1:]):
        if t <= b:
            return r0 + (r1 - r0) * max(0, t - a) / (b - a)
    return GLASS[-1][1]


def hourglass(q, small):
    """The core: red light in an hourglass. A black clamp holds its neck shut, so that no time runs through."""
    lathe(q, "Glow", NECK - LONG, NECK + LONG, GLASS, 14)
    for t, r in GLASS:
        y = NECK - LONG + 2 * LONG * t
        shining([across(TAU * k / 14)[0] * r + yv(y) for k in range(14)], 0.5 + 0.35 * math.exp(-(((y - NECK) / 1.6) ** 2)) + (0.12 if t in (0.3, 0.7) else 0))
    for a in CELLS:
        e, _ = across(a)
        pts = [e * (glass_at(NECK + d) + 0.06) + yv(NECK + d) for d in (-4.4, -2.85, -1.9, -0.95, 0.95, 1.9, 2.85, 4.4)]
        pipe(q, "Gold", pts, 0.15, 3, 1)
    # Two gold bands with marks on them around each half.
    for d in (-3.0, 3.0):
        hoop(small, "Gold", NECK + d - 0.1, NECK + d + 0.1, 1.9, 2.14, 0.05, 24)
    lathe(q, "Hardware", NECK - 0.75, NECK + 0.75, [(0, 0.75), (0.25, 0.92), (0.75, 0.92), (1, 0.75)], 8)
    lathe(q, "Accent", NECK - 0.18, NECK + 0.18, [(0, 1.05), (1, 1.05)], 8)
    for a in CELLS:
        e, t = across(a)
        spun(q, "Hardware", e * 0.8 + yv(NECK), e * 2.3 + yv(NECK), [(0, 0.32), (1, 0.32)], 6)
        spun(small, "Accent", e * 1.4 + yv(NECK), e * 1.7 + yv(NECK), [(0, 0.43), (1, 0.43)], 8)


def cells(q, small):
    """Four capacitor cells stand around the hourglass, between the two wheels that carry it."""
    for angle in CELLS:
        e, t = across(angle)
        c = e * 2.4
        a, b, w = NECK - 4.6, NECK + 4.6, 0.39
        for y0, y1 in ((a, a + 1.5), (NECK - 0.75, NECK + 0.75), (b - 1.5, b)):
            spun(q, "Primary", c + yv(y0), c + yv(y1), [(0, w), (1, w)], 8)
            for y in (y0 + 0.3, y1 - 0.3):
                spun(q if 3 < abs(y - NECK) < 4 else small, "Accent", c + yv(y - 0.1), c + yv(y + 0.1), [(0, w * 1.2), (1, w * 1.2)], 8)
        for y0, y1 in ((a + 1.4, NECK - 0.65), (NECK + 0.65, b - 1.4)):
            pipe_of(q, "Glow", c + yv(y0), c + yv(y1), 0.32, 8)
            shining([c + across(TAU * j / 10)[0] * 0.32 + yv(y) for j in range(10) for y in (y0, y1)], 0.5)
            m = (y0 + y1) / 2
            spun(small, "Gold", c + yv(m - 0.1), c + yv(m + 0.1), [(0, 0.42), (1, 0.42)], 12)
        f = face(e * 2.77 + yv(NECK), t, Y, e)
        step(small, "Secondary", f, 0.4, 0.6, -0.3, 0.1, 0.05)
        stud(small, f, 0, 0, 0.08, 0.14)


def wheels(q, small):
    """The two wheels that carry the hourglass."""
    for y in (-7.75, -17.35):
        gear(q, "Primary", y, 2.82, 1.9, 12, 1.0, 0.36)
        for s in (1, -1):
            f = y + s * 0.5
            rim(small if (y < NECK) == (s > 0) else q, "Accent", f, s, 2.26, 2.42, 0.13)
            rim(small, "Secondary", f, s, 1.92, 2.18, 0.1, 24)
            for i in range(12):
                e, t = across(TAU * (i + 0.5) / 12)
                stud(small, face(e * 2.05 + yv(f), t, e, (0, s, 0)), 0, 0, 0.08, 0.11)
        lathe(q, "Hardware", y - 0.45, y + 0.45, [(0, 2.0), (1, 2.0)], 12)
    for y, s in ((-8.25, -1), (-16.85, 1)):
        lathe(small, "Gold", *sorted((y, y + s * 0.34)), [(0, 2.02), (1, 2.02)], 12)


def tail(q, small):
    """Behind the wheels: a small wheel, a seam of light, and the winding crown with its point."""
    lathe(q, "Hardware", -20.9, -17.7, [(0, 1.3), (1, 1.7)], 10)
    gear(q, "Primary", -19.0, 2.35, 1.3, 10, 0.8, 0.4)
    for s in (1, -1):
        rim(small if s > 0 else q, "Accent", -19.0 + s * 0.4, s, 1.72, 1.88, 0.13, 11)
        for i in range(8):
            e, t = across(TAU * i / 8)
            stud(small, face(e * 1.54 + yv(-19.0 + s * 0.4), t, e, (0, s, 0)), 0, 0, 0, 0.11)
    pipe_of(q, "Glow", yv(-20.5), yv(-19.7), 1.5, 11)
    shining([across(TAU * k / 14)[0] * 1.5 + yv(y) for k in range(14) for y in (-20.5, -19.7)], 0.55)
    for i in range(6):
        e, _ = across(TAU * i / 6)
        pipe(small, "Hardware", [e * 1.56 + yv(-19.4), e * 1.56 + yv(-20.7)], 0.17, 4, 1)
    gear(q, "Primary", -21.45, 2.2, 0.9, 10, 1.6, 0.25)
    for y in (-20.6, -22.3):
        lathe(q, "Accent", y - 0.09, y + 0.09, [(0, 2.05), (1, 2.05)], 11)
    lathe(q, "Primary", -23.3, -22.3, [(0, 0.65), (0.5, 1.45), (1, 1.82)], 11)
    lathe(q, "Gold", -24.0, -23.2, [(0, 0.1), (0.7, 0.5), (1, 0.7)], 10)
    lathe(small, "Gold", -22.97, -22.82, [(0, 1.38), (1, 1.56)], 12)
    for i in range(8):
        e, t = across(TAU * i / 8)
        stud(small, face(e * 1.64 + yv(-22.58), t, Y, (e - V(0, 1.1, 0)).normalized()), 0, 0, 0, 0.13)


# ---------------------------------------------------------------- light


def tint(s):
    return s**0.6, s**4.2, s**3.2


def shade(spot, _facing):
    """The color of the light: nearly white at its heart, a deeper red farther out."""
    return tint(level(spot))


def veins(points, _facing, base):
    """Up close the hourglass has slow veins and a hot neck, and all other light is a little uneven."""
    x, y, z = points.T
    d = np.abs(y - NECK)
    r = np.hypot(x, z)
    glass = (d < LONG + 0.05) & (r < 2.26)
    turn = np.stack([x * 0.75 + z * 0.35, y * 0.42, z * 0.75 - x * 0.35], 1)
    flow = np.abs(grain(turn, 1.0) - 0.5)
    s = 0.36 + 0.42 * (1 - between(0.0, 0.16, flow)) + 0.4 * np.exp(-((d / 1.2) ** 2)) + 0.14 * between(0.4, 0.7, grain(points, 0.8))
    s = np.clip(s, 0, 1)
    own = np.stack([s**0.6, s**4.2, s**3.2], 1)
    return np.where(glass[:, None], own, base * (0.86 + 0.14 * between(0.3, 0.6, grain(points, 1.3)))[:, None])


SHADES = {"Glow": shade}
FINE = {"Glow": (veins, 14000)}


def build():
    dark()
    b = Remake("ForbiddenRailgun3", (10, 48, 10), PAINTS, MESHES)
    b.main.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    for s in (1, -1):
        rail(b.node(f"keeprail{s + 1}", soft=0), small, s)
    q = b.node("keepclamps", soft=0)
    for y, r in CLAMPS:
        clamp(q, small, y, r)
    hooks(b.node("keephooks", soft=0), small)
    wheel(b.node("keepwheel", soft=0), small)
    q = b.node("keephub", soft=0)
    saddle(q, small)
    axle(q, small)
    fork(q, small)
    q = b.node("keepglass", soft=0)
    hourglass(q, small)
    cells(b.node("keepcells", soft=0), small)
    wheels(b.node("keepgears", soft=0), small)
    tail(b.node("keeptail", soft=0), small)
    # One small stud of each color that the far model may make coarser. A mesh with nothing but kept pieces and ornaments would
    # keep the ornaments there, torn to shards.
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Hardware")):
        step(b.main, ch, flank(1.0, 13.4 + i * 0.55, 1.65, 1), 0.4, 0.16, -0.1, 0.1)
    for _, part, _, _ in b.nodes:
        part.trim_hidden = lambda: 0
    return b
