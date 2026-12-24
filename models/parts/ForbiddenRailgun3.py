"""Stopped Clock: a railgun made of a clock that stands still. A broken black wheel hangs around its rails, four hooks reach through it to the muzzle, and an hourglass of red light is clamped shut behind the hub.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from parts.ForbiddenRailgun2 import V, bar, beam, dark, flank, lamp, level, quads, shining, step, stud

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

NECK, LONG = -11.2, 4.75  # where the hourglass is thinnest, and how far it reaches from there
WHEEL, TILT = 9.0, -26  # where the broken wheel stands, and how far it was knocked out of line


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


def rim(q, ch, y, out, r0, r1, high, sides=16):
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


CLAMPS = ((4.4, 2.45), (12.9, 2.4), (18.2, 2.1))


def rail(q, small, s):
    """A black conductor with a red line on both flanks. Its back is a ratchet, as in a clock, whose teeth point to the muzzle."""
    points = lambda x0, x1, pts: [[(x, y, s * z) for y, z in (pts if s > 0 else pts[::-1])] for x in (x0, x1)]
    bed = [(-2.0, 0.9), (22.6, 0.9), (23.3, 1.12), (22.4, 1.6), (17, 1.85), (-2.0, 1.85)]
    q.loft("Hardware", FLAT, points(-1.0, 1.0, bed))
    for x in (-1, 1):
        lamp(q, flank(x, 12.0, s * 1.38, x), 19.0, 0.26, -0.05, 0.12, 0.55)
        q.loft("Gold", FLAT, points(*sorted((x * 0.86, x * 1.16)), [(2.0, 0.84), (22.4, 0.84), (22.7, 1.04), (2.0, 1.04)]))
    y = 2.7
    while y < 21.8:
        step(q, "Detail", frame((0, y, s * 0.92), X, (0, -s, 0)), 1.3, 0.8, 0, 0.2, 0.06)
        y += 1.95
    bar(q, "Glow", -0.6, 0.6, 2.2, 21.2, s * 1.7, s * 2.02)
    shining([(x, 2.2 + 19 * k / 9, s * 1.95) for x in (-0.6, 0.6) for k in range(10)], 0.58)
    y = 2.2
    while y < 21.0:
        if all(abs(y + 0.9 - c) > 1.2 for c, _ in CLAMPS):
            high = 2.95 - max(0, y - 6) * 0.045
            for ch, w, d in (("Accent", 0.92, 0.0), ("Primary", 0.78, 0.13)):
                tooth = [(y + d * 0.5, 1.95), (y + 1.7 - d * 0.5, 1.95), (y + 1.75 - d * 0.6, high - 0.25 + d), (y + 1.35, high + d), (y + d * 0.5, 2.25 + d)]
                q.loft(ch, FLAT, points(-w, w, tooth))
            for x in (-1, 1):
                stud(small, flank(x * 0.92, y + 1.15, s * 2.3, x), 0, 0, 0, 0.14)
        y += 1.95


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
    return [(x * 2.55, -4.0, z * 2.65), (x * 2.5, 0.6, z * 2.6), (x * 1.95, 5.4, z * 2.0), (x * 1.78, 9.4, z * 1.85), (x * 2.35, 14.4, z * 2.65), (x * 1.8, 19.8, z * 2.45), (x * 0.5, 23.95, z * 1.1)]


def hook_size(t):
    table = [(0, 0.95, 0.95), (0.16, 1.05, 1.1), (0.36, 0.7, 0.72), (0.5, 0.64, 0.7), (0.68, 1.1, 1.15), (0.86, 0.72, 0.8), (1, 0.08, 0.1)]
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
            for t in (0.05, 0.12, 0.2, 0.34, 0.5, 0.63, 0.7, 0.77, 0.84):
                (c, along_), = spine(line, [t])
                w, h = hook_size(t)
                up = (out - along_ * out.dot(along_)).normalized()
                side = up.cross(along_)
                for k in (-1, 1):
                    n = (side * k * 0.8 + up * 0.62).normalized()
                    stud(small, face(c + side * k * w * 0.67 + up * h * 0.42, along_, n.cross(along_), n), 0, 0, 0, 0.12)
            # The moon of a clock's hand, where the hook is widest: a gold ring with a red stone in it.
            (c, along_), = spine(line, [0.675])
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


# ---------------------------------------------------------------- the broken wheel


def wheel(q, small):
    """The wheel of a clock with its twelve hours, knocked out of line. In two places an hour is gone and the next one hangs loose."""
    turn = Matrix.Translation((0, WHEEL, 0)) @ Matrix.Rotation(math.radians(TILT), 4, "Z")
    at_ = lambda a, r, y=0.0: across(math.radians(a))[0] * r + yv(y)
    half, gone, loose = 13.3, (1, 7), (2, 8)
    for i in range(12):
        a, place = 15 + 30 * i, turn
        if i in gone:
            continue
        if i in loose:
            # It came off, and hangs in front of its gap on a beam of light.
            m = Matrix.Translation(at_(a, 3.9))
            place = turn @ Matrix.Translation(at_(a, -0.45, 1.5)) @ m @ Matrix.Rotation(math.radians(-13), 4, "Y") @ Matrix.Rotation(math.radians(9), 4, "Z") @ m.inverted()
            beam(q, turn @ at_(a + 17, 3.8, 0.3), place @ at_(a + 9, 3.8, -0.2), 0.3, 0.7, 0.5)
        lame(q, "Primary", place, [(3.3, -0.95), (4.2, -0.95), (4.38, -0.77), (4.38, 0.77), (4.2, 0.95), (3.3, 0.95)], a - half, a + half, 2)
        for r0, r1 in ((3.22, 3.46), (4.12, 4.29)):
            lame(q, "Accent", place, flat(r0, r1, -1.05, 1.05), a - half + 0.8, a + half - 0.8, 2)
        # Two teeth for each hour, and its mark on both faces and on the rim.
        for b in (a - 8.2, a + 8.2):
            e, t = across(math.radians(b))
            step(q, "Primary", place @ face(e * 4.3, Y, t, e), 1.5, 0.84, 0, 0.66, 0.17)
        e, t = across(math.radians(a))
        step(q, "Gold", place @ face(e * 4.34, Y, t, e), 1.5, 0.3, -0.05, 0.2, 0.05)
        for s in (1, -1):
            step(q, "Gold", place @ face(at_(a, 3.79, s * 0.95), t, e, (0, s, 0)), 0.36 if i % 3 else 0.8, 0.5, -0.05, 0.18, 0.05)
            for b in (-8.5, 8.5):
                u, v = across(math.radians(a + b))
                stud(small, place @ face(at_(a + b, 3.79, s * 0.95), v, u, (0, s, 0)), 0, 0, 0, 0.14)
    # The light in the seams between the hours.
    for i in (0, 4, 5, 6, 10, 11):
        lame(q, "Glow", turn, flat(3.5, 4.22, -0.7, 0.7), 30 * i - 3, 30 * i + 3, 1)
        shining([turn @ at_(30 * i, r, y) for r in (3.5, 4.22) for y in (-0.7, 0.7)], 0.55)
    # Where it broke, half of the rim reaches farther than the other half, and the light shows in the step.
    for a, k in ((30, -1), (90, 1), (210, -1), (270, 1)):
        lame(q, "Primary", turn, flat(3.38, 4.26, -0.87, -0.12), *sorted((a + 3 * k, a - 5 * k)), 1)
        lame(q, "Glow", turn, flat(3.5, 4.14, -0.2, 0.7), *sorted((a + 3 * k, a - 1 * k)), 1)
        shining([turn @ at_(a, r, y) for r in (3.5, 4.14) for y in (-0.2, 0.7)], 0.68)
    # A sleeve around each hook carries it, and a spoke reaches from there to the rim. Two spokes lost their hour.
    for x in (-1, 1):
        for z in (-1, 1):
            e = V(x, 0, z).normalized()
            y = (turn @ (e * 2.6)).y
            c, along_ = min(spine(hook_line(x, z), [k / 80 for k in range(81)]), key=lambda c: abs(c[0].y - y))
            spun(q, "Hardware", c - along_ * 0.55, c + along_ * 0.55, [(0, 0.95), (1, 0.95)], 6)
            spun(q, "Accent", c - along_ * 0.16, c + along_ * 0.16, [(0, 1.08), (1, 1.08)], 6)
            a = math.degrees(math.atan2(z, x))
            lame(q, "Hardware", turn, flat(2.7, 3.35 if x != z else 3.6, -0.42, 0.42), a - 9, a + 9, 1)


# ---------------------------------------------------------------- the hub


def hub(q, small):
    o = [(-2.7, -1.5), (-1.7, -2.5), (1.7, -2.5), (2.7, -1.5), (2.7, 1.5), (1.7, 2.5), (-1.7, 2.5), (-2.7, 1.5)]
    q.loft("Hardware", frame((0, 0, 0), X, (0, 0, -1)), [[(x, z, y) for x, z in o] for y in (-4.9, 1.75)])
    # The mouth between the rails.
    lathe(q, "Gold", 1.5, 1.85, [(0, 1.1), (1, 1.0)], 10)
    lathe(q, "Glow", 1.6, 2.1, [(0, 0.78), (0.4, 0.74), (1, 0.3)], 10)
    shining([yv(2.1), *(across(k)[0] * 0.76 + yv(1.8) for k in range(6))], 0.85)
    for x in (-1, 1):
        f = face((x * 1.85, 1.75, 0), X, Z, Y)
        step(q, "Secondary", f, 1.3, 2.3, -0.05, 0.2, 0.1)
        for z in (-0.8, 0.8):
            stud(small, f, 0, z, 0.18, 0.16)
        step(small, "Hardware", f, 0.8, 0.7, 0.1, 0.34, 0.08)
        step(small, "Glow", f, 0.4, 0.34, 0.3, 0.42)
        shining([f @ V(0, 0, 0.4)], 0.6)
    # Black lames over the top and under the bottom, each with a gold edge and a second plate with a red slit.
    for a in (90, 270):
        for y0, y1, r0, r1, half in ((-4.5, -1.75, 4.65, 4.45, 31), (-1.45, 1.4, 4.1, 3.4, 29)):
            for ch, grow, up, deep in (("Accent", 0.1, -0.12, 0.36), ("Primary", 0.0, 0.0, 0.75)):
                pts = [(r0 - deep, y0 - grow), (r0 + up, y0 - grow), (r1 + up, y1 + grow), (r1 - deep, y1 + grow)]
                lame(q, ch, FLAT, pts, a - half - grow * 14, a + half + grow * 14, 3)
            m = 0.3
            lame(q, "Accent", FLAT, [(r0 - 0.3, y0 + m), (r0 + 0.1, y0 + m), (r1 + 0.1, y1 - m), (r1 - 0.3, y1 - m)], a - half * 0.66, a + half * 0.66, 2)
            m = 0.42
            lame(q, "Secondary", FLAT, [(r0 - 0.3, y0 + m), (r0 + 0.2, y0 + m), (r1 + 0.2, y1 - m), (r1 - 0.3, y1 - m)], a - half * 0.6, a + half * 0.6, 2)
            # The slit follows the slope of the plate under it.
            drop = (r0 - r1) * (0.8 - m) / (y1 - y0 - 2 * m)
            ra, rb, m = r0 - drop, r1 + drop, 0.8
            lame(q, "Glow", FLAT, [(ra, y0 + m), (ra + 0.32, y0 + m), (rb + 0.32, y1 - m), (rb, y1 - m)], a - 3.4, a + 3.4, 1)
            shining([across(math.radians(a))[0] * r0 + yv(y) for y in (y0 + m, y1 - m)], 0.6)
            for b in (-half * 0.84, half * 0.84):
                e, t = across(math.radians(a + b))
                for y, r in ((y0 + 0.4, r0), (y1 - 0.4, r1)):
                    stud(small, face(e * (r - 0.02) + yv(y), t, Y, e), 0, 0, 0, 0.17)
    for s in (1, -1):
        dial(q, small, s)
        train(q, small, s)


def dial(q, small, s):
    """The round black bearing is the clock itself: twelve marks around it, and its two hands stand still just before midnight."""
    out = lambda d: (s * d, 0, 0)
    pipe_of(q, "Primary", out(2.5), out(3.0), 1.9, 16)
    spun(q, "Accent", out(2.98), out(3.2), [(0, 2.02), (1, 2.02)], 16)
    spun(q, "Primary", out(3.1), out(3.42), [(0, 1.92), (1, 1.88)], 16)
    spun(q, "Hardware", out(3.2), out(4.45), [(0, 1.5), (0.9, 1.5), (1, 1.4)], 16)
    spun(q, "Gold", out(4.05), out(4.25), [(0, 1.6), (1, 1.6)], 16)
    pipe_of(q, "Glow", out(3.42), out(3.72), 1.56, 16)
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


def train(q, small, s):
    """Behind the dial: the wheels that drove it, on a black plate with a gold edge."""
    base = flank(s * 2.7, 0, 0, s)
    o = [(-4.75, -1.35), (-1.6, -1.35), (-1.6, 1.35), (-4.75, 1.35)]
    for ch, d, z in (("Accent", 0.0, 0.16), ("Primary", 0.12, 0.3)):
        shape = [((y + (d if y < -3 else 0)) * s, k - math.copysign(d, k)) for y, k in o]
        q.loft(ch, base, [[(a, b, h) for a, b in (shape if s > 0 else shape[::-1])] for h in (-0.1, z)])
    for y, z, r, n, up in ((-3.55, 0.28, 0.98, 7, 0.3), (-2.55, -0.72, 0.52, 6, 0.44)):
        place = base @ Matrix.Translation((y * s, z, up))
        ring_ = []
        for i in range(n):
            for t, k in ((0.0, 0.78), (0.2, 1.0), (0.5, 1.0), (0.7, 0.78)):
                a = TAU * (i + t) / n
                ring_.append((math.cos(a) * r * k, math.sin(a) * r * k))
        m = len(ring_)
        quads(q, "Gold", place, [(a, b, h) for h in (-0.05, 0.2) for a, b in ring_], [tuple(range(m, 2 * m)), *((i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m))])
        spun(q, "Hardware", place @ V(0, 0, 0.15), place @ V(0, 0, 0.36), [(0, r * 0.52), (1, r * 0.46)], 8)
        stud(small, place, 0, 0, 0.36, 0.16)
        for i in range(5):
            a = TAU * i / 5
            stud(small, place, math.cos(a) * r * 0.64, math.sin(a) * r * 0.64, 0.18, 0.07)
    for y in (-4.3, -3.9, -3.5):
        step(q if y == -3.9 else small, "Glow", base @ Matrix.Translation((y * s, -0.98, 0.3)), 0.2, 0.42, -0.05, 0.1)
        shining([base @ V(y * s, -0.98, 0.4)], 0.6)


# ---------------------------------------------------------------- the hourglass


GLASS = [(0, 2.5), (0.1, 2.9), (0.2, 3.02), (0.3, 2.72), (0.4, 1.75), (0.5, 0.62), (0.6, 1.75), (0.7, 2.72), (0.8, 3.02), (0.9, 2.9), (1, 2.5)]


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
    for i in range(6):
        e, _ = across(TAU * (i + 0.5) / 6)
        pts = [e * (glass_at(NECK + d) + 0.1) + yv(NECK + d) for d in (-4.4, -2.85, -1.9, -0.95, 0.95, 1.9, 2.85, 4.4)]
        pipe(q, "Gold", pts, 0.18, 3, 1)
    # Two gold bands with marks on them around each half.
    for d in (-3.0, 3.0):
        hoop(small, "Gold", NECK + d - 0.16, NECK + d + 0.16, 2.9, 3.17, 0.05, 24)
    lathe(q, "Hardware", NECK - 0.75, NECK + 0.75, [(0, 0.95), (0.25, 1.12), (0.75, 1.12), (1, 0.95)], 8)
    lathe(q, "Accent", NECK - 0.18, NECK + 0.18, [(0, 1.26), (1, 1.26)], 8)
    for i in range(4):
        e, t = across(TAU * (i + 0.5) / 4)
        spun(q, "Hardware", e * 1.2 + yv(NECK), e * 3.6 + yv(NECK), [(0, 0.4), (1, 0.4)], 6)
        spun(small, "Accent", e * 1.95 + yv(NECK), e * 2.3 + yv(NECK), [(0, 0.52), (1, 0.52)], 8)


def cells(q, small):
    """Four capacitor cells stand around the hourglass, between the two wheels that carry it."""
    for i in range(4):
        e, t = across(TAU * (i + 0.5) / 4)
        c = e * 4.05
        a, b, w = NECK - 4.85, NECK + 4.85, 0.86
        for y0, y1 in ((a, a + 1.8), (NECK - 0.85, NECK + 0.85), (b - 1.8, b)):
            spun(q, "Primary", c + yv(y0), c + yv(y1), [(0, w), (1, w)], 10)
            for y in (y0 + 0.3, y1 - 0.3):
                spun(q if 3 < abs(y - NECK) < 4 else small, "Accent", c + yv(y - 0.1), c + yv(y + 0.1), [(0, w * 1.12), (1, w * 1.12)], 10)
        for y0, y1 in ((a + 1.7, NECK - 0.75), (NECK + 0.75, b - 1.7)):
            pipe_of(q, "Glow", c + yv(y0), c + yv(y1), 0.7)
            shining([c + across(TAU * j / 10)[0] * 0.7 + yv(y) for j in range(10) for y in (y0, y1)], 0.5)
            for k in range(4):
                u, _ = across(TAU * k / 4)
                pipe(small, "Hardware", [c + u * 0.78 + yv(y0 - 0.1), c + u * 0.78 + yv(y1 + 0.1)], 0.12, 4, 1)
            m = (y0 + y1) / 2
            spun(small, "Gold", c + yv(m - 0.1), c + yv(m + 0.1), [(0, 0.82), (1, 0.82)], 12)
        f = face(e * 4.88 + yv(NECK), t, Y, e)
        step(small, "Secondary", f, 0.6, 0.7, -0.4, 0.1, 0.05)
        stud(small, f, 0, 0, 0.08, 0.14)


def wheels(q, small):
    """The two wheels that carry the hourglass."""
    for y in (-5.65, -16.75):
        gear(q, "Primary", y, 4.95, 3.3, 14, 1.15, 0.62)
        for s in (1, -1):
            f = y + s * 0.575
            rim(small if (y < NECK) == (s > 0) else q, "Accent", f, s, 3.98, 4.2, 0.13)
            rim(small, "Secondary", f, s, 3.42, 3.82, 0.1, 24)
            for i in range(12):
                e, t = across(TAU * (i + 0.5) / 12)
                stud(small, face(e * 3.62 + yv(f), t, e, (0, s, 0)), 0, 0, 0.08, 0.15)
        lathe(q, "Hardware", y - 0.45, y + 0.45, [(0, 3.4), (1, 3.4)], 12)
    for y, s in ((-6.3, -1), (-16.1, 1)):
        pipe_of(q, "Hardware", yv(y + s * 0.8), yv(y), 2.85, 14)
        lathe(q, "Gold", *sorted((y + s * 0.4, y + s * 0.62)), [(0, 3.0), (1, 3.0)], 12)


def tail(q, small):
    """Behind the wheels: a small wheel, a seam of light, and the winding crown with its point."""
    lathe(q, "Hardware", -20.6, -16.9, [(0, 1.7), (1, 2.2)], 10)
    gear(q, "Primary", -18.35, 3.5, 1.9, 12, 0.95, 0.6)
    for s in (1, -1):
        rim(small if s > 0 else q, "Accent", -18.35 + s * 0.475, s, 2.45, 2.66, 0.13, 14)
        for i in range(8):
            e, t = across(TAU * i / 8)
            stud(small, face(e * 2.15 + yv(-18.35 + s * 0.475), t, e, (0, s, 0)), 0, 0, 0, 0.14)
    pipe_of(q, "Glow", yv(-20.2), yv(-19.3), 1.98, 14)
    shining([across(TAU * k / 14)[0] * 1.98 + yv(y) for k in range(14) for y in (-20.2, -19.3)], 0.55)
    for i in range(6):
        e, _ = across(TAU * i / 6)
        pipe(small, "Hardware", [e * 2.05 + yv(-18.9), e * 2.05 + yv(-20.4)], 0.2, 4, 1)
    gear(q, "Primary", -21.3, 2.75, 1.2, 10, 1.7, 0.3)
    for y in (-20.4, -22.2):
        lathe(q, "Accent", y - 0.09, y + 0.09, [(0, 2.58), (1, 2.58)], 14)
    lathe(q, "Primary", -23.3, -22.2, [(0, 0.8), (0.5, 1.85), (1, 2.3)], 14)
    lathe(q, "Gold", -24.0, -23.2, [(0, 0.12), (0.7, 0.62), (1, 0.85)], 10)
    lathe(q, "Gold", -22.95, -22.8, [(0, 1.76), (1, 1.97)], 12)
    for i in range(8):
        e, t = across(TAU * i / 8)
        stud(small, face(e * 2.08 + yv(-22.52), t, Y, (e - V(0, 1.1, 0)).normalized()), 0, 0, 0, 0.15)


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
    glass = (d < LONG + 0.05) & (r < 3.1)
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
    hub(b.node("keephub", soft=0), small)
    q = b.node("keepglass", soft=0)
    hourglass(q, small)
    cells(b.node("keepcells", soft=0), small)
    wheels(b.node("keepgears", soft=0), small)
    tail(b.node("keeptail", soft=0), small)
    # One small stud of each color that the far model may make coarser. A mesh with nothing but kept pieces and ornaments would
    # keep the ornaments there, torn to shards.
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Hardware")):
        step(b.main, ch, flank(1.0, 6.0 + i * 0.9, 1.7, 1), 0.7, 0.2, -0.1, 0.1)
    for _, part, _, _ in b.nodes:
        part.trim_hidden = lambda: 0
    return b
