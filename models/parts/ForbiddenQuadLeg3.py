"""Blind Eye: a four-legged mech's leg whose shin is one huge eye seen from the side. Black lids with thorns for lashes close around a clouded
eyeball with a slit pupil, and the front lid is sewn shut over the light.

The lids and the stitches follow the closed eyes on the reliquaries of the Metropolitan Museum's medieval hall
(https://www.metmuseum.org/art/collection). The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the
walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ForbiddenQuadLeg import (
    ANKLE, CUT, FRONT, HIP, KNEE, LONG, MESHES, RISE, SHIN, SKY, TIP, WAY, Line, V, Xv, Yv, blend, bone, by, ccw, clouds, hex_, make, moved, number, on, rect,
    shades,
)

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#1c1c2a",  # blue-black steel
    Secondary="#413c68",  # indigo enamel, the inside of the lids
    Accent="#cfb27a",  # pale gold
    Hardware="#0e0e15",
    Detail="#72728a",
    Glow="#eef0ff",
)
GLOW = "#eef0ff"
PLAIN = 10450
SHADES = shades(GLOW)
ABYSS, INDIGO, PERI, FROST, ICE = (hex_(c) for c in ("#150c3a", "#38298c", "#6a62d6", "#a7aeff", "#eef0ff"))
MILK = clouds([INDIGO, PERI, FROST, FROST, ICE], 0.6)

EYE = on(4.6, 4.7)
R = 2.45


def flat(s, y):
    """A frame on the outer side of a plate beside the thigh, and which way its x runs along the bone."""
    f = face(by(0, 0, s * y), WAY, RISE, Yv * s)
    return f, 1 if (f.to_3x3() @ V((1, 0, 0))).dot(WAY) > 0 else -1


def almond(g, f, long, wide, z=0.0, n=8, tone=None, rim=0.22, q=None):
    """An eye-shaped opening: clouded light between two gold lids. It bends with the plate it lies on."""
    q = q or g.k
    xs = [-long / 2 + long * i / n for i in range(n + 1)]
    ws = [max(0.05, wide * (1 - (2 * x / long) ** 2) ** 0.85) for x in xs]
    with g.tint(tone or MILK):
        bm = q.mesh["Glow"]
        rows = [[bm.verts.new(f @ V((x, y * w, z + h))) for y, h in ((-1, 0.12), (0, 0.26), (1, 0.12))] for x, w in zip(xs, ws)]
        for a, b in zip(rows, rows[1:]):
            for j in range(2):
                bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    for s in (-1, 1):
        bm = q.mesh["Accent"]
        prof = ((rim, -0.05), (rim * 0.75, 0.36), (-rim * 0.4, 0.1))
        rows = [[bm.verts.new(f @ V((x * (1 + rim / long), s * (w + d), z + h))) for d, h in prof] for x, w in zip(xs, ws)]
        for a, b in zip(rows, rows[1:]):
            for j in range(2):
                bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))


def pupil(g, f, r, z, slit=0.3, sides=10, tone=None):
    """A gold iris ring around dark light, with a black slit across it that holds one bright line."""
    k = g.k
    spin = lambda q, h: [f @ V((math.cos(TAU * i / sides) * q, math.sin(TAU * i / sides) * q, z + h)) for i in range(sides)]
    g.skin(k, "Accent", [spin(r, -0.2), spin(r * 0.93, 0.36), spin(r * 0.78, 0.1)])
    with g.tint(tone or (lambda at: blend([ABYSS, INDIGO, PERI], 0.45 + noise.noise(at * 1.4)))):
        g.skin(k, "Glow", [spin(r * 0.8, 0.12), spin(r * 0.3, 0.26)], end=True)
    lens = [(0, -r * 0.92), (r * slit, -r * 0.35), (r * slit, r * 0.35), (0, r * 0.92), (-r * slit, r * 0.35), (-r * slit, -r * 0.35)]
    g.prism(k, "Hardware", f, lens, 0.34, z + 0.1)
    with g.tint(ICE):
        g.prism(k, "Glow", f, [(0, -r * 0.6), (r * 0.07, 0), (0, r * 0.6), (-r * 0.07, 0)], 0.12, z + 0.4)


def thorn(g, f, long, base, lean, z=0.0, deep=0.85, sides=5):
    """A lash: a round thorn with a thick root that tapers, bends over and ends in a sharp tip. `deep` is its depth, as a share of its
    base. A small one has four sides and no bend."""
    r = base / 2
    bm = g.k.mesh["Accent"]
    rows = []
    for u, q in ((-0.25, 1.3), (0.2, 0.95), (0.6, 0.48)) if sides > 4 else ((-0.3, 1.35), (0.35, 0.75)):
        x = lean * max(0, u) ** 1.8
        rows.append([bm.verts.new(f @ V((x + math.cos(TAU * i / sides) * r * q, u * long, z + math.sin(TAU * i / sides) * r * q * deep))) for i in range(sides)])
    tip = bm.verts.new(f @ V((lean, long, z)))
    for i in range(sides):
        j = (i + 1) % sides
        for low, top in zip(rows, rows[1:]):
            bm.faces.new((low[i], low[j], top[j], top[i]))
        bm.faces.new((rows[-1][i], rows[-1][j], tip))


def stitch(g, f, w, z=0.0, slant=0.35, q=None):
    """A gold staple across a lid."""
    k = q or g.k
    r = 0.13
    a, b = (-slant, -w), (slant, w)
    d = (V(b) - V(a)).normalized() * r
    n = (-d.y, d.x)
    row = lambda p, h: [f @ V((p[0] - n[0], p[1] - n[1], h)), f @ V((p[0] + n[0], p[1] + n[1], h))]
    k.loft("Accent", FLAT, [[tuple(p) for p in (*row(e, lo), *row(e, lo + 0.26)[::-1])] for e, lo in ((a, z - 0.1), ((0, 0), z + 0.36), (b, z - 0.1))])


# ---------------------------------------------------------------- the lids

# The front lid, from the ankle over the front to a point behind the top.
LID = Line([on(23.4, 2.0), on(19.6, 5.4), on(13.0, 7.9), on(4.3, 8.9), on(-4.4, 7.4), on(-9.8, 3.7), on(-13.6, -0.6)], side=(0, 1, 0), steps=6)
LONG_LID = LID.long
SIDES = [(u * LONG_LID, *row) for u, *row in (
    (0.0, 1.3, 0.8, 0.0), (0.13, 1.9, 1.2, 0.0), (0.29, 2.5, 1.55, 0.0), (0.46, 2.7, 1.7, 0.0), (0.62, 2.45, 1.55, 0.0), (0.76, 1.75, 1.2, 0.0), (0.88, 1.0, 0.8, 0.0), (1.0, 0.06, 0.1, 0.0),
)]


def upper(g):
    """The front lid: a black crescent that is sewn shut over its light, with lashes of gold along both edges."""
    k = g.k
    place = g.hull(LID, SIDES, CUT, thick=0.7, lip=0.18, tip=True)
    mid = 0.45 * LONG_LID
    almond(g, place(mid, 2), 20.0, 0.98, n=9)
    for i in range(6):
        stitch(g, place(mid - 7.0 + 2.8 * i, 2), 1.45, 0.05, 0.45 if i % 2 else -0.45)
    for x in (-11.6, 11.4):
        g.nut(place(mid + x, 2), 0, 0, 0, 0.3)
    for j in (1, 3):
        for i, u in enumerate((0.13, 0.27, 0.42, 0.57, 0.71)):
            f = place(u * LONG_LID, j)
            if i % 2:
                g.window(f, [(-1.9, 0), (-1.3, -0.42), (1.3, -0.42), (1.9, 0), (1.3, 0.42), (-1.3, 0.42)], 0.0, seed=10 * j + i, sparks=3)
            else:
                g.trace(f, [(-2.2, -0.3), (-1.2, 0.3), (1.2, 0.3), (2.2, -0.3)], 0.0)
                g.nut(f, 0, -0.25, 0, 0.22)
        for u in (0.2, 0.345, 0.495, 0.64, 0.785):
            g.nut(place(u * LONG_LID, j), 0, 0, 0, 0.2, "Detail")
    # The lashes, longest in the middle.
    for u, long in ((0.2, 1.1), (0.31, 1.5), (0.42, 1.8), (0.53, 1.8), (0.64, 1.5), (0.74, 1.1)):
        s = u * LONG_LID
        w, h, _ = number(SIDES, s)
        c, d, out, _ = LID.axes(s)
        for y in (-1, 1):
            thorn(g, face(LID(s, h * 0.3, y * (w + 0.02)), d, out, d.cross(out)), long * 1.15, 1.0, 1.4)
    # The enamel inside of the lid, with a seam of light.
    rows = [(u * LONG_LID, q * number(SIDES, u * LONG_LID)[0]) for u, q in ((0.07, 0.6), (0.25, 0.72), (0.45, 0.74), (0.63, 0.72), (0.8, 0.6), (0.9, 0.1))]
    k.loft("Secondary", FLAT, [[tuple(LID(s, n, y * w)) for y, n in ((1, -0.6), (0.6, -1.15), (-0.6, -1.15), (-1, -0.6))] for s, w in rows])
    with g.tint(lambda at: blend([INDIGO, PERI, FROST], 0.5 + noise.noise(at * 0.8))):
        k.loft("Glow", FLAT, [[tuple(LID(s, n, y * w)) for y, n in ((0.32, -1.0), (0, -1.4), (-0.32, -1.0))] for s, w in rows[:5]])
    for u in (0.18, 0.32, 0.5, 0.66, 0.8):
        w = number(SIDES, u * LONG_LID)[0]
        g.k.loft("Accent", FLAT, [[tuple(LID(u * LONG_LID + x, n, y * w)) for y, n in ((0.85, -0.5), (0.5, -1.5), (-0.5, -1.5), (-0.85, -0.5))] for x in (-0.25, 0.25)])


def lower(g, s):
    """One of the two rear lids that bend around the knee, with a row of small eyes."""
    k = g.k
    out = (Yv * s * 0.9 - FRONT * 0.42).normalized()
    line = Line([on(23.4, 1.2, s * 1.6), on(17.6, -0.7, s * 2.7), on(10.5, -2.0, s * 3.35), on(3.0, -2.2, s * 3.6), on(-4.0, -0.4, s * 3.0), on(-9.7, 3.2, s * 1.0)], out=out, steps=6)
    L = line.long
    st = [(0.0, 0.8, 0.6, 0.0), (0.18 * L, 1.35, 0.9, 0.0), (0.4 * L, 1.75, 1.1, 0.0), (0.62 * L, 1.7, 1.05, 0.0), (0.82 * L, 1.1, 0.8, 0.0), (L, 0.08, 0.1, 0.0)]
    place = g.hull(line, st, CUT, thick=0.55, lip=0.16, tip=True)
    for i, u in enumerate((0.2, 0.39, 0.58, 0.75)):
        almond(g, place(u * L, 2), 4.2 if i < 3 else 3.2, 0.5 if i in (1, 2) else 0.38, n=4, rim=0.17)
        g.prism(k, "Hardware", place(u * L, 2), [(0.2, -0.5), (0.2, 0.5), (-0.2, 0.5), (-0.2, -0.5)], 0.36)
    g.window(place(0.885 * L, 2), [(-1.3, 0), (-0.9, -0.2), (0.6, -0.17), (1.3, 0), (0.6, 0.17), (-0.9, 0.2)], 0.0, seed=170 + s, sparks=1)
    for j in (1, 3):
        g.trace(place(0.87 * L, j), [(-1.9, 0), (1.9, 0)], 0.0)
    for u in (0.105, 0.295, 0.485, 0.67, 0.83):
        g.nut(place(u * L, 2), 0, 0, 0, 0.2)
    for j in (1, 3):
        for u in (0.2, 0.39, 0.58):
            g.trace(place(u * L, j), [(-1.9, -0.15), (-1.0, 0.2), (1.0, 0.2), (1.9, -0.15)], 0.0)
    for u, long in ((0.3, 1.0), (0.42, 1.3), (0.54, 1.3), (0.66, 1.0)):
        w, h, _ = number(st, u * L)
        c, d, n, side = line.axes(u * L)
        # They stand on the rear edge.
        e = -1 if side.dot(FRONT) > 0 else 1
        thorn(g, face(line(u * L, 0.25, e * (w - 0.05)), d, side * e, d.cross(side * e)), long * 1.15, 0.85, 0.9)
    return line


def eyeball(g):
    """The blind eye itself: a clouded ball in a black ring, with a gold iris and a slit pupil on both sides."""
    k = g.k
    n = 10
    ring = lambda y, r: [EYE + (FRONT * math.cos(TAU * i / n) + SHIN * math.sin(TAU * i / n)) * r + Yv * y for i in range(n)]

    def veins(at):
        v = V(at) - EYE
        a = math.atan2(v.dot(SHIN), v.dot(FRONT))
        return blend([ABYSS, INDIGO, PERI, FROST, ICE], 0.62 + 0.55 * noise.noise(V((math.cos(a) * 2.6, math.sin(a) * 2.6, v.y * 0.35))) + 0.25 * noise.noise(v * 1.8))

    with g.tint(veins):
        g.skin(k, "Glow", [ring(y * R, r * R) for y, r in ((-0.93, 0.36), (-0.72, 0.69), (-0.42, 0.92), (0.42, 0.92), (0.72, 0.69), (0.93, 0.36))], True, True)
    for s in (-1, 1):
        f = face(EYE + Yv * s * R * 0.76, SHIN, FRONT * -s, Yv * s)
        pupil(g, f, 1.62, 0.12, 0.27, 10)
        for i in range(10):
            a = TAU * (i + 0.5) / 10
            u = FRONT * math.cos(a) + SHIN * math.sin(a)
            g.bolt(EYE + Yv * s * (R * 0.76 + 0.45) + u * 1.45, Yv * s, 0.1, "Hardware")
    # The housing: one whole black ring with a gold band and a gold lip on both faces. The light ends outside of it, in two sockets.
    g.skin(k, "Hardware", [ring(y, r) for y, r in ((-1.3, R - 0.25), (-1.3, R + 0.3), (-0.95, R + 0.5), (0.95, R + 0.5), (1.3, R + 0.3), (1.3, R - 0.25))])
    g.skin(k, "Accent", [ring(y, r) for y, r in ((-0.45, R + 0.42), (-0.25, R + 0.74), (0.25, R + 0.74), (0.45, R + 0.42))])
    for s in (-1, 1):
        g.skin(k, "Accent", [ring(s * y, r) for y, r in ((1.05, R - 0.42), (1.52, R - 0.32), (1.25, R - 0.02))])
    for i in range(n):
        u = FRONT * math.cos(TAU * (i + 0.5) / n) + SHIN * math.sin(TAU * (i + 0.5) / n)
        for s in (-1, 1):
            g.bolt(EYE + u * (R + 0.06) + Yv * s * 1.28, Yv * s, 0.13, "Accent")
    for way, r in ((-SHIN, 1.02), (SHIN, 1.15)):
        a = EYE + way * (R + 0.2)
        g.husk(k, "Hardware", a, a + way * 1.0, [(0, r + 0.42), (1, r + 0.16)], 8)
        g.husk(k, "Accent", a + way * 0.6, a + way * 1.02, [(0, r + 0.2), (0.25, r + 0.5), (1, r + 0.4), (1, r - 0.1)], 8)


def tears(g):
    """The light that runs from the sockets of the eye to both corners like clouded water, with bright veins around it and the gold rings that keep it."""
    k = g.k
    for a, b, long, size in ((EYE - SHIN * (R + 0.9), on(-6.8, 3.2), 5, 0.98), (EYE + SHIN * (R + 0.9), on(20.8, 1.7), 7, 1.12)):
        d = b - a
        f = along(a, b, (0, 1, 0))
        girth = lambda t, size=size: size * (1 - t) ** 0.7 * (1 + 0.14 * math.sin(9 * t)) + 0.05
        rows = [[(math.cos(TAU * j / 5 + 0.3 * i) * girth(i / long), math.sin(TAU * j / 5 + 0.3 * i) * girth(i / long), i / long * d.length) for j in range(5)] for i in range(long + 1)]
        with g.tint(lambda at, a=a, d=d: blend([PERI, FROST, PERI, INDIGO, ABYSS], 0.9 * (at - a).length / d.length + 0.45 * noise.noise(at * 0.8))):
            k.loft("Glow", f, rows)
        with g.tint(ICE):
            for q in (0, math.pi):
                pts = [f @ V((math.cos(0.95 * i + q) * (girth(i / long) + 0.05), math.sin(0.95 * i + q) * (girth(i / long) + 0.05), i / long * d.length)) for i in range(long)]
                pipe(k, "Glow", pts, lambda t: 0.17 - 0.1 * t, 3, 1)
        for t in ((0.52,) if long == 5 else (0.43, 0.65)):
            c, q, w = a.lerp(b, t), girth(t) + 0.3, d.normalized()
            g.husk(k, "Accent", c - w * 0.2, c + w * 0.2, [(0, q - 0.25), (0, q + 0.12), (1, q + 0.12), (1, q - 0.25)], 8)


def struts(g):
    """The black arms between the bone, the ring of the eye and the lids."""
    k = g.k
    ends = lambda t: min(range(200), key=lambda i: abs((LID(LONG_LID * i / 200) - KNEE).dot(SHIN) - t)) * LONG_LID / 200
    for s in (-1, 1):
        for (t, h), to in (((0.4, 1.9), -2.6), ((11.4, 0.8), 11.6)):
            e = LID(ends(to), -0.8, s * 1.75)
            g.bar(on(t, h, s * 1.25), e, 0.44)
        for t, to in ((4.6, 4.6), (13.4, 13.0)):
            g.bar(on(t, -0.2, s * 0.9), on(to, -2.0 if to < 9 else -1.5, s * 3.1), 0.55)
    a, b = on(4.6, 1.0), EYE - FRONT * (R + 0.1)
    k.loft("Hardware", along(a, b, (0, 1, 0)), [[(x * q, y * q, z) for x, y in rect(1.7, 1.5, 0.3)] for z, q in ((0, 1.1), ((b - a).length, 0.75))])
    spun(k, "Accent", a.lerp(b, 0.35), a.lerp(b, 0.7), [(0, 1.05), (1, 0.95)], 6)


def clasp(g):
    """What ties the three lids together above the knee."""
    k = g.k
    s = 0.865 * LONG_LID
    w, h, _ = number(SIDES, s)
    cut = [(1.0, h * 0.75), (0.5, h + 0.2), (-0.5, h + 0.2), (-1.0, h * 0.75), (-1.25, -1.1), (-0.6, -2.0), (0.6, -2.0), (1.25, -1.1)]
    for ch, x, q in (("Hardware", 0.75, 1.0), ("Accent", 0.3, 1.1)):
        k.loft(ch, FLAT, [[tuple(LID(s + e, n * q, y * (w + 0.2) * q)) for y, n in cut] for e in (-x, x)])


def nerve(g):
    """The inside of the bend: the bone with plates on its flanks, the braided nerve of the eye on its back and one ram."""
    k, o = g.k, g.o
    bone(g, on(1.5), on(23.2))
    for s in (-1, 1):
        for i, t in enumerate((7.3, 12.4, 17.5)):
            f = face(on(t, 0.0, s * 1.25), -SHIN, (Yv * s).cross(-SHIN), Yv * s)
            g.trimmed(f, [(-2.1, -0.7), (-1.6, -1.15), (1.6, -1.15), (2.1, -0.7), (2.1, 0.7), (1.6, 1.15), (-1.6, 1.15), (-2.1, 0.7)], 0.45, 0.13, flat=True)
            f = moved(f, 0, 0, 0.45)
            if i == 1:
                g.vent(moved(f, 0, 0, 0, math.pi / 2), 1.3, 2.4, 4)
            else:
                g.window(f, [(-1.3, 0), (-0.8, -0.5), (0.8, -0.5), (1.3, 0), (0.8, 0.5), (-0.8, 0.5)], 0.0, seed=60 + i, sparks=3)
            for x in (-1.6, 1.6):
                g.nut(f, x, 0, 0, 0.17)
    # Gold arrows on its front, between the arms.
    for t in (8.4, 14.6, 16.4, 18.2, 20.0):
        f = face(on(t, 1.35), -SHIN, Yv.cross(SHIN).cross(SHIN), FRONT)
        g.prism(k, "Accent", f, ccw([(-0.7, -0.95), (0.1, -0.95), (0.75, 0), (0.1, 0.95), (-0.7, 0.95), (-0.1, 0)]), 0.3, -0.1)
        for s in (-1, 1):
            g.nut(f, -1.05, s * 0.75, 0, 0.13, "Detail")
    # Two cords that wind around each other.
    for q in (0, math.pi):
        pts = [on(4.2 + 2.5 * i, (-2.0, -1.55, -0.9)[max(0, i - 5)] - 0.42 * math.cos(1.15 * i + q), 0.95 * math.sin(1.15 * i + q)) for i in range(8)]
        g.hose(pts, 0.5, 99, smooth=1)
    for t in (6.2, 10.8, 15.4):
        a, b = on(t - 0.35, -1.85), on(t + 0.35, -1.85)
        g.husk(k, "Accent", a, b, [(0, 1.2), (0, 1.66), (1, 1.66), (1, 1.2)], 8, turn=TAU / 16)
        for s in (-1, 1):
            g.bolt(on(t, -1.85, s * 1.6), Yv * s, 0.26, "Detail")
    for t in (8.5, 13.1, 17.6):
        with g.tint(lambda at: blend([INDIGO, PERI, FROST], 0.5 + noise.noise(at))):
            spun(k, "Glow", on(t - 0.9, -1.9), on(t + 0.9, -1.9), [(0, 0.3), (0.5, 0.85), (1, 0.3)], 5)
    ra, rb = on(3.2, -4.7), on(15.8, -4.9)
    for e in (ra, rb):
        for s in (-1, 1):
            k.slab("Hardware", face(e + Yv * s * 1.2 + FRONT * 1.7, SHIN, FRONT, Yv * s), ccw([(-1.0, 2.6), (1.0, 2.6), (0.85, -1.8), (0.35, -2.4), (-0.35, -2.4), (-0.85, -1.8)]), 0.5, 0.1)
            g.bolt(e + Yv * s * 1.7, Yv * s, 0.5, "Accent", k)
    g.ram(ra, rb, 0.8)


def collar(g):
    """The black ring above the ankle where the lids meet, with four small eyes in it."""
    k = g.k
    n = 8
    ray = lambda a: FRONT * math.cos(a) + Yv * math.sin(a)
    row = lambda t, r, h=1.35: [on(t, h) + ray(TAU * (i + 0.5) / n) * r for i in range(n)]
    g.skin(k, "Primary", [row(24.0, 2.0), row(23.8, 2.9), row(21.4, 3.25), row(21.2, 2.4)], True)
    g.skin(k, "Hardware", [row(25.1, 1.8, 0.4), row(24.5, 2.4, 0.9), row(23.8, 2.5, 1.35)])
    for t, r in ((24.0, 2.95), (21.8, 3.22)):
        g.skin(k, "Accent", [row(t, r - 0.5), row(t, r + 0.14), row(t - 0.55, r + 0.22), row(t - 0.55, r - 0.4)])
    for i in range(n):
        a = TAU * i / n
        out = (ray(a) - SHIN * 0.14).normalized()
        c = on(22.65, 1.35) + ray(a) * 3.08 * math.cos(TAU / 16)
        up = (-SHIN - out * -SHIN.dot(out)).normalized()
        f = face(c, up.cross(out), up, out)
        if i % 2 == 0:
            almond(g, moved(f, 0, 0, -0.03), 1.9, 0.46, n=3, rim=0.16)
            g.prism(k, "Hardware", f, [(0.13, -0.42), (0.13, 0.42), (-0.13, 0.42), (-0.13, -0.42)], 0.32)
        else:
            g.bolt(c, out, 0.45, "Accent", k)


def shin(g):
    g.barrel(KNEE, 2.4, 1.45, 8)
    nerve(g)
    upper(g)
    for s in (-1, 1):
        lower(g, s)
    eyeball(g)
    tears(g)
    struts(g)
    clasp(g)
    collar(g)


# ---------------------------------------------------------------- the thigh


def flank(g, s):
    """The side of the thigh: a slim black plate with one more blind eye, sewn half shut."""
    k = g.k
    f, m = flat(s, 1.95)
    turn = lambda pts: ccw([(a * m, b) for a, b in pts])
    shape = [(1.4, -2.2), (3.4, -2.9), (5.4, -2.7), (8.6, -1.9), (14.6, -1.5), (17.4, -2.3), (20.2, -2.0), (21.6, -0.7), (21.6, 0.9), (20.2, 2.2), (17.4, 2.3), (14.2, 2.6), (8.6, 2.5), (4.6, 1.6), (1.2, 0.7)]
    g.trimmed(f, turn(shape), 0.7, 0.16, c=0.18)
    up = moved(f, 0, 0, 0.68)
    c = moved(up, 10.9 * m, 0.4, 0.0)
    almond(g, c, 7.6, 1.35, n=8, rim=0.26)
    pupil(g, moved(up, 10.9 * m, 0.4, 0.1), 1.0, 0.0, 0.28, 8)
    for x in (-2.7, -1.7, 1.7, 2.7):
        stitch(g, moved(c, x, 0, 0.12), 1.3 if abs(x) < 2 else 1.0, 0.0, 0.3 if x > 0 else -0.3)
    for x, long in ((-2.4, 0.7), (-0.8, 0.9), (0.8, 0.9), (2.4, 0.7)):
        w = 1.35 * (1 - (2 * x / 7.6) ** 2) ** 0.85 + 0.3
        thorn(g, moved(up, 10.9 * m + x * m, 0.4 + w, 0.0), long * 0.9, 0.62, -0.6 * m, 0.12, 0.8, 4)
        thorn(g, moved(up, 10.9 * m + x * m, 0.4 - w, 0.0) @ Matrix.Rotation(math.pi, 4, "X"), long * 0.8, 0.62, -0.5 * m, -0.12, 0.8, 4)
    g.window(up, turn([(5.0, -1.4), (6.3, -1.2), (6.9, -0.2), (6.3, 1.2), (5.0, 0.7), (4.8, -0.4)]), 0.0, seed=130 + s, sparks=3)
    g.window(up, turn([(15.7, -1.0), (16.9, -1.3), (17.6, 0.2), (16.9, 1.6), (15.7, 1.6), (15.3, 0.4)]), 0.0, seed=140 + s, sparks=3)
    g.trace(up, [(7.4 * m, -1.7), (9.0 * m, -1.45), (14.4 * m, -1.1)], 0.0)
    for a, b in ((2.0, 0.2), (7.6, 1.9), (14.6, 2.1), (14.6, -0.9), (5.4, -2.2)):
        g.nut(up, a * m, b, 0.0, 0.17)
    e = by(3.2, -1.0, s * 2.62)
    g.eye(e, s, 1.55, sides=8)
    g.eye(by(LONG, 0, s * 2.62), s, 1.75, sides=8)


def thigh(g):
    k, o = g.k, g.o
    bearing(g)
    g.barrel(by(3.2, -1.0), 2.3, 1.9, 8)
    bone(g, by(2.4), by(LONG - 2.7), 1.5, 1.3)
    for s in (-1, 1):
        flank(g, s)
    # Three black lids over the light on its back, like the scales of a tail, highest in the middle.
    line = Line([by(0, 0.0), by(LONG, 0.0)], side=(0, -1, 0))
    with g.tint(lambda at: blend([ABYSS, INDIGO, PERI, FROST], 0.5 + noise.noise(at * 0.8))):
        k.loft("Glow", FLAT, [[tuple(line(t, n * q, y)) for y, n in ((0, 3.0), (1.9, 1.6), (1.9, 0.2), (-1.9, 0.2), (-1.9, 1.6))] for t, q in ((3.8, 0.8), (10.0, 1.12), (16.6, 0.9))])
    ridge = [(-1.0, -0.35), (-0.9, 0.2), (0.0, 1.0), (0.9, 0.2), (1.0, -0.35)]
    for i, (t0, t1, h0, h1) in enumerate(((3.6, 8.0, 1.3, 2.3), (8.4, 12.6, 2.1, 2.5), (13.0, 17.0, 2.0, 1.5))):
        place = g.hull(line, [(t0, 2.46, 1.9, h0), ((t0 + t1) / 2, 2.52, 2.1, (h0 + h1) / 2 + 0.2), (t1, 2.46, 1.9, h1)], ridge, point=-0.9, back=1.2, thick=0.5)
        mid = (t0 + t1) / 2
        for j in (1, 2):
            f = place(mid, j)
            almond(g, moved(f, 0.1, 0, 0.0), 3.0, 0.55, n=3, rim=0.17)
            g.prism(k, "Hardware", f, [(0.28, -0.5), (0.28, 0.5), (-0.08, 0.5), (-0.08, -0.5)], 0.38)
            g.trace(f, [(-1.5, -0.95), (0, -1.05), (1.5, -0.95)], 0.0)
            for x in (-1.6, 1.7):
                g.nut(f, x, 0.75, 0, 0.16)
        # A thorn on the ridge.
        thorn(g, face(line(mid + 0.4, (h0 + h1) / 2 + 2.1), -WAY, RISE, Yv), (1.6, 1.9, 1.6)[i], 1.25, 1.6, 0.0, 0.8)
    # One ram and two cords below.
    a, b = by(4.4, -4.0), by(LONG - 2.6, -3.7)
    for e in (a, b):
        for s in (-1, 1):
            k.slab("Hardware", face(e + Yv * s * 1.15 + RISE * 1.4, WAY, RISE, Yv * s), ccw([(-1.0, 2.2), (1.0, 2.2), (0.85, -1.5), (0.35, -2.1), (-0.35, -2.1), (-0.85, -1.5)]), 0.5, 0.1)
            g.bolt(e + Yv * s * 1.65, Yv * s, 0.5, "Accent", k)
    g.ram(a, b, 0.82)
    for s in (-1, 1):
        g.hose([by(4.6, -1.6, s * 1.4), by(8.0, -2.5, s * 1.9), by(12.0, -2.4, s * 1.9), by(LONG - 3.6, -1.5, s * 1.4)], 0.34, 3.4, lambda q: by((q - HIP).dot(WAY), -0.8, q.y * 0.4))


def bearing(g):
    """The round black bearing on the mech. In its middle lies the eye that the leg is named for."""
    k, o = g.k, g.o
    ring = lambda x, r, n, q=0.0: [HIP + V((x, math.cos(TAU * i / n + q) * r, math.sin(TAU * i / n + q) * r)) for i in range(n)]
    prof = [(0.55, 1.6), (0.55, 2.9), (0.02, 3.05), (0.02, 3.25), (0.32, 3.35), (0.32, 4.0), (0.02, 4.1), (0.02, 4.5), (1.5, 4.6), (3.0, 3.3)]
    g.skin(k, "Hardware", [ring(x, r, 13) for x, r in prof])
    g.husk(k, "Accent", HIP + Xv * 0.62, HIP + Xv * 1.22, [(0, 4.4), (0, 4.8), (1, 4.8), (1, 4.4)], 13)
    # Lashes on the back of the bearing.
    for i in range(9):
        u = V((0, math.cos(TAU * i / 9), math.sin(TAU * i / 9)))
        way, up = (Xv * 1.5 - u * 1.3).normalized(), (Xv * 1.3 + u * 1.5).normalized()
        g.prism(k, "Accent", face(HIP + Xv * 1.75 + u * 4.28, way, up.cross(way), up), ccw([(-0.2, -0.32), (0.6, -0.26), (1.5, 0), (0.6, 0.26), (-0.2, 0.32)]), 0.22, -0.05)

    def iris(at):
        v = V(at) - HIP
        a = math.atan2(v.y, v.z)
        return blend([ABYSS, INDIGO, PERI, FROST, ICE], v.length / 3.2 + 0.5 * noise.noise(V((math.cos(a) * 2, math.sin(a) * 2, 0))))

    with g.tint(iris):
        g.skin(k, "Glow", [ring(x, r, 12)[::-1] for x, r in ((0.58, 2.95), (0.34, 1.9), (0.22, 0.9))], end=True)
    f = face(HIP + Xv * 0.36, Yv, V((0, 0, -1)), -Xv)
    g.prism(k, "Hardware", f, [(0, -2.5), (0.6, -1.0), (0.6, 1.0), (0, 2.5), (-0.6, 1.0), (-0.6, -1.0)], 0.3)
    with g.tint(ICE):
        g.prism(k, "Glow", f, [(0, -1.5), (0.13, 0), (0, 1.5), (-0.13, 0)], 0.1, 0.23)
    g.skin(k, "Accent", [ring(x, r, 12) for x, r in ((0.5, 3.1), (0.1, 3.05), (0.1, 2.75), (0.5, 2.7))])
    for i in range(12):
        u = V((0, math.cos(TAU * i / 12), math.sin(TAU * i / 12)))
        g.husk(o, "Detail", HIP + Xv * 0.4 + u * 3.65, HIP + Xv * 0.05 + u * 3.65, [(0, 0.34), (1, 0.26)], 6, end=True)
    for i in range(24):
        u = V((0, math.cos(TAU * (i + 0.5) / 24), math.sin(TAU * (i + 0.5) / 24)))
        o.slab("Accent", face(HIP + Xv * 0.92 + u * 4.74, Xv.cross(u), Xv, u), rect(0.5, 0.42, 0.08), 0.2, 0.04)
        if i % 2:
            g.bolt(HIP + Xv * 0.32 + u * 3.65, -Xv, 0.13, "Accent")


# ---------------------------------------------------------------- the foot


def foot(g):
    """A long black needle that comes out of three stepped collars, with rings of light between them."""
    k, o = g.k, g.o
    g.barrel(ANKLE, 1.9, 2.3, 8)
    for s in (-1, 1):
        g.eye(ANKLE + Yv * s * 2.3, s, 1.7, sides=8)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    at = lambda t: ANKLE + d * t
    long = (TIP - ANKLE).length
    n = 8
    row = lambda t, r, c=n, q=0.5: [at(t) + (out * math.cos(TAU * (i + q) / c) + Yv * math.sin(TAU * (i + q) / c)) * r for i in range(c)]
    for i, (t, r, h) in enumerate(((1.1, 2.5, 1.15), (2.75, 2.05, 0.85), (4.05, 1.6, 0.65))):
        g.skin(k, "Primary", [row(t, r * 0.6), row(t + 0.1, r - 0.15), row(t + h, r), row(t + h + 0.05, r * 0.55)])
        g.skin(k, "Accent", [row(t + h - 0.3, r - 0.4), row(t + h - 0.3, r + 0.16), row(t + h + 0.12, r + 0.12), row(t + h + 0.12, r - 0.4)])
        for j in range(n):
            a = TAU * j / n
            u = out * math.cos(a) + Yv * math.sin(a)
            if i == 0 and j % 2 == 0:
                f = face(at(t + 0.45) + u * (r * 0.945 - 0.12), d.cross(u), d, u)
                g.window(moved(f, 0, 0, 0.04), rect(1.0, 0.42, 0.12), 0.0, seed=150 + j, sparks=1)
            else:
                g.bolt(at(t + h * 0.38) + u * (r * 0.92 - 0.06), u, 0.2 - 0.03 * i, "Accent")
    with g.tint(lambda p: blend([ICE, FROST, PERI, INDIGO], (p - at(2.0)).length / 3.4)):
        spun(k, "Glow", at(1.6), at(5.3), [(0, 1.75), (0.55, 1.45), (1, 0.95)], 8)
    # The needle, with gold on its edges.
    m = 4
    shape = [(4.6, 1.15), (5.4, 1.12), (6.6, 0.72), (long, 0.04)]
    k.loft("Primary", FLAT, [[tuple(p) for p in row(t, r, m, 0)] for t, r in shape])
    for j in range(m):
        a = TAU * j / m
        u = out * math.cos(a) + Yv * math.sin(a)
        pipe(k, "Accent", [at(t) + u * (r + 0.01) for t, r in shape[1:]], lambda t: 0.15 - 0.09 * t, 4, 1)
        b = a + TAU / 8
        u = out * math.cos(b) + Yv * math.sin(b)
        c = at(5.95) + u * 0.68
        way = (d - u * 0.3).normalized()
        w = (u - way * u.dot(way)).normalized()
        with g.tint(PERI):
            g.prism(k, "Glow", face(c, way, w.cross(way), w), ccw([(-0.55, -0.22), (0.9, 0), (-0.55, 0.22)]), 0.12, -0.02)


def build():
    SKY[:] = MILK, ICE, ABYSS
    return make("ForbiddenQuadLeg3", PAINTS, MESHES, thigh, shin, foot)
