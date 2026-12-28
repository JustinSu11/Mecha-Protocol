"""Last Second: a leg of black glass with blood red edges, a clock stopped five minutes before midnight on the hip and an hourglass for a shin.

The clock on both sides of the hip is a skeleton pocket watch (https://en.wikipedia.org/wiki/Skeleton_watch) that stands where the
Doomsday Clock (https://en.wikipedia.org/wiki/Doomsday_Clock) once stood, its pendulum hangs in the front of the thigh
(https://en.wikipedia.org/wiki/Pendulum_clock), the knee guard is a clock hand, and in the shin the last sand runs out of an hourglass
(https://en.wikipedia.org/wiki/Hourglass). The bent mech leg follows Phantom Brigade (https://store.steampowered.com/app/553540),
MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online (https://store.steampowered.com/app/342200).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.ForbiddenLeg import ANKLE, HIP, KNEE, MESHES, PLAIN, Limb, V, Xv, Yv, Zv, blend, clouds, flank, hex_, middle, tinted  # noqa: F401

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#1b161d",  # black glass
    Secondary="#a30f24",  # blood red enamel
    Accent="#d6b06a",  # gold
    Hardware="#0d0b0e",
    Detail="#857a80",
    Glow="#ffe0d8",
)
GLOW = "#ffe0d8"

# ---------------------------------------------------------------- the light

INK, WINE, BLOOD, RED, EMBER, HOT = (hex_(c) for c in ("#14020a", "#3a0410", "#8c0618", "#e8142a", "#ff4a2c", "#ffd8b8"))
DIAL = V((0, -1.3, 19.1))
TOP, WAIST, END = V((0, 2.1, -1.9)), V((0, 0.7, -9.6)), V((0, -1.9, -17.0))
ABOVE, BELOW = -7.3, -12.6  # where the sand stands in the upper and in the lower glass


def axis(z):
    return TOP.lerp(WAIST, (z - TOP.z) / (WAIST.z - TOP.z)) if z > WAIST.z else WAIST.lerp(END, (z - WAIST.z) / (END.z - WAIST.z))


def sand(at):
    """Dark glass with the last sand in it: hot along its surface, blood red below."""
    n = clouds(at, 0.9, 5.0)
    level = ABOVE if at.z > WAIST.z else BELOW
    if at.z > level:
        return blend([INK, INK, WINE], n)
    deep = level - at.z
    return HOT if deep < 0.045 else blend([EMBER, RED], deep / 0.7) if deep < 0.7 else blend([RED, RED, BLOOD, BLOOD, WINE], (deep - 0.7) / 6 + (n - 0.5) * 0.6)


def ember(at):
    return blend([INK, WINE, BLOOD, BLOOD, RED, EMBER], clouds(at, 0.6, 2.0))


def lamp(c, r):
    """A light that is hot in the middle and black at its edge, seen from the side."""
    c = V(c)
    return lambda at: blend([HOT, EMBER, RED, RED, BLOOD, WINE, INK], V((0, at.y - c.y, at.z - c.z)).length / r)


def front(c, r):
    c = V(c)
    return lambda at: blend([HOT, EMBER, RED, RED, BLOOD, BLOOD, WINE], V((at.x - c.x, 0, at.z - c.z)).length / r)


# ---------------------------------------------------------------- tools of this leg


def cog(g, q, ch, f, c, r, teeth, z0, z1, deep=0.28, turn=0.0):
    """A gear wheel of one piece."""
    line = []
    for i in range(teeth):
        for t, k in ((0.0, r - deep), (0.16, r), (0.42, r), (0.58, r - deep)):
            a = TAU * (i + t) / teeth + turn
            line.append((c[0] + math.cos(a) * k, c[1] + math.sin(a) * k))
    g.prism(q, ch, f, line, z0, z1, False)


def wheel(g, f, c, r, teeth, z, turn=0.0):
    """A gold gear on a black axle, with spokes and a rim close up."""
    cog(g, g.k, "Accent", f, c, r, teeth, z, z + 0.32, turn=turn)
    g.prism(g.k, "Hardware", f, [(c[0] + math.cos(TAU * i / 10) * r * 0.62, c[1] + math.sin(TAU * i / 10) * r * 0.62) for i in range(10)], z + 0.2, z + 0.42, False)
    g.disc(g.k, "Accent", f, c, r * 0.3, z + 0.3, z + 0.62, 6)
    for i in range(5):
        a = TAU * i / 5 + turn
        d, e = V((math.cos(a), math.sin(a))), V((-math.sin(a), math.cos(a)))
        g.prism(g.o, "Accent", f, [V(c) + d * r * k + e * w for k, w in ((0.25, -0.12), (0.66, -0.08), (0.66, 0.08), (0.25, 0.12))], z + 0.36, z + 0.5)
    g.hoop(g.o, "Accent", f, c, r * 0.6, r * 0.68, z + 0.3, z + 0.46, 30)
    g.nut(f, c[0], c[1], z + 0.62, r * 0.13, "Detail")


def reach(place, z):
    """How far along a plate its middle is at this height."""
    a, b = 0.0, 1.0
    down = place(0, 1).z < place(0, 0).z
    for _ in range(24):
        m = (a + b) / 2
        if (place(0, m).z > z) == down:
            a = m
        else:
            b = m
    return a


def flask(g, place, v0, v1, half, tone, levels=(), frame=0.17, knots=()):
    """A window that follows a plate, as wide as `half` says from 0 to 1. The light changes sharply at `levels`."""
    stops = [v0, *knots, *(v for v in place.folds if v0 + 0.04 < v < v1 - 0.04 and all(abs(v - k) > 0.03 for k in knots)), v1]
    stops.sort()
    vs = sorted(stops + [x + d for x in levels for d in (-0.012, 0.012) if v0 < x < v1])
    wide = lambda v: half((v - v0) / (v1 - v0))
    g.count += 1
    with g.tint(tone):
        g.rows(g.k, "Glow", [[place(u * wide(v), v, h) for u, h in ((-1, 0.07), (0, 0.07), (1, 0.07), (1, -0.1), (-1, -0.1))] for v in vs])
        fine = sorted([v0 + (v1 - v0) * i / 22 for i in range(23)] + [x + d for x in levels for d in (-0.003, 0.003) if v0 < x < v1])
        g.rows(g.o, "Glow", [[place((i / 5 - 1) * wide(v), v, 0.12) for i in range(11)] + [place(u * wide(v), v, -0.05) for u in (1, -1)] for v in fine])
    edge = [(wide(v), v) for v in stops]
    line = [place(u, v, 0.08) for u, v in edge] + [place(-u, v, 0.08) for u, v in edge[::-1] if u > 0.03]
    g.rib(line + line[:1], frame)
    return place


def pointed(knots):
    """The width of a window that is pointed at both ends: `knots` are (v, half its width)."""
    a, b = knots[0][0], knots[-1][0]

    def half(t):
        v = a + (b - a) * t
        for (p, x), (q, y) in zip(knots, knots[1:]):
            if v <= q + 1e-6:
                return x + (y - x) * (v - p) / (q - p)
        return knots[-1][1]

    return dict(v0=a, v1=b, half=half, knots=[v for v, _ in knots[1:-1]])


# ---------------------------------------------------------------- thigh


def dial(g, s):
    """The clock. Twelve plates of black glass stand around it, and the last one, from eleven to twelve, burns."""
    f, c, R = flank(s, 4.5), (DIAL.y, DIAL.z), 4.05
    hour = lambda h, r: (c[0] + s * math.sin(TAU * h / 12) * r, c[1] + math.cos(TAU * h / 12) * r)
    # Its case, round, with a point below like the case of a pendulum.
    g.turn("Hardware", (s * 2.7, *c), (s * 4.55, *c), [(0, 2.7), (0.35, 3.7), (0.8, 3.85), (0.8, 4.15)], 18, True)
    g.hoop(g.k, "Secondary", f, c, 2.7, R + 0.12, -0.35, 0.26, 18, False)
    tip = [(-4.75, 17.2), (-3.6, 14.4), (-1.4, 12.4), (0.9, 10.7), (1.7, 13.2), (2.3, 16.6), (0, 18.0)]
    g.tray(f, tip, 0.2, 0.17, rim="Secondary", back=0.3)
    leaf = [(-2.9, 14.75), (-1.2, 13.05), (0.5, 11.7), (1.05, 13.4), (1.35, 14.95), (-0.8, 14.55)]
    g.window(f, leaf, 0.2, ember, 0)
    for y, z in ((-3.7, 15.0), (1.65, 15.6), (0.9, 11.3)):
        g.nut(f, y, z, 0.2, 0.17)
    # The twelve plates.
    for h in range(12):
        line = [hour(h + t, R) for t in (0.07, 0.5, 0.93)] + [hour(h + t, 2.98) for t in (0.91, 0.5, 0.09)]
        if h == 11:
            with g.tint(lambda at: blend([HOT, EMBER, RED, RED], ((at.y - c[0]) ** 2 + (at.z - c[1]) ** 2) ** 0.5 - 2.95)):
                g.prism(g.k, "Glow", f, line, 0.1, 0.52, False)
            g.rim(g.o, f, [V(p).lerp(V(hour(h + 0.5, 3.5)), 0.06) for p in line], 0.4, 0.64, 0.12)
            continue
        g.prism(g.k, "Primary", f, line, 0.1, 0.6, False)
        g.trace(f, [hour(h + 0.2, 3.75), hour(h + 0.5, 3.8), hour(h + 0.8, 3.75)], 0.6, (), 0.07, "Secondary")
        for t in (0.25, 0.75):
            p = hour(h + t, 3.35)
            g.nut(f, p[0], p[1], 0.6, 0.11)
    # The face: light, wheels in front of it, twelve marks, and the hands.
    g.hoop(g.k, "Accent", f, c, 2.62, 3.0, 0.0, 0.74, 16)
    with g.tint(lamp(DIAL, 2.7)):
        g.disc(g.k, "Glow", f, c, 2.7, -0.2, 0.12, 20, 0.45)
        g.net(g.o, "Glow", [[spot_(f, c, r, i, 40, 0.15) for i in range(40)] for r in (2.68, 2.1, 1.5, 0.9, 0.3)], end=True)
    p, q = hour(7.6, 1.15), hour(3.6, 1.45)
    cog(g, g.k, "Accent", f, p, 1.2, 10, 0.1, 0.3)
    g.disc(g.k, "Hardware", f, p, 0.7, 0.2, 0.38, 10)
    cog(g, g.o, "Accent", f, q, 0.95, 12, 0.13, 0.27, 0.16)
    g.disc(g.o, "Hardware", f, q, 0.6, 0.2, 0.33, 20)
    for x in (p, q):
        g.ticks(f, x, 0.12, 0.5, 6, 0.36, 0.05)
        g.nut(f, x[0], x[1], 0.38, 0.15, "Detail")
    for h in range(12):
        d, w = 0.32 if h % 3 else 0.55, 0.09 if h % 3 else 0.15
        a, b = V(hour(h, 2.68 - d)), V(hour(h, 2.68))
        n = (b - a).normalized()
        n = V((-n.y, n.x)) * w
        g.prism(g.k if h % 3 == 0 else g.o, "Accent", f, [a - n, b - n, b + n, a + n], 0.1, 0.42, False)
    g.ticks(f, c, 2.8, 2.97, 60, 0.74, 0.02, 5, "Hardware")
    for h, long, w, z, back in ((11.92, 1.75, 0.3, 0.5, 0.4), (11.0, 2.55, 0.2, 0.68, 0.6)):  # five to midnight
        d = V(hour(h, 1)) - V(c)
        n, o = V((-d.y, d.x)), V(c)
        g.prism(g.k, "Accent", f, [o - d * back - n * w * 0.7, o + d * long * 0.25 - n * w * 0.45, o + d * long * 0.62 - n * w, o + d * long, o + d * long * 0.62 + n * w, o + d * long * 0.25 + n * w * 0.45, o - d * back + n * w * 0.7], z - 0.16, z + 0.06)
    g.disc(g.k, "Accent", f, c, 0.42, 0.3, 0.92, 10)
    g.nut(f, c[0], c[1], 0.92, 0.2, "Secondary")
    # The back of the case.
    g3 = lambda y, z, d: V((s * (3.35 - d), y, z))
    g.hoop(g.o, "Accent", g3, c, 3.0, 3.3, -0.1, 0.3, 32)
    for i in range(12):
        a = TAU * i / 12
        g.nut(g3, c[0] + math.cos(a) * 2.95, c[1] + math.sin(a) * 2.95, 0.35, 0.16)


def spot_(f, c, r, i, n, z):
    return f(c[0] + math.cos(TAU * i / n) * r, c[1] + math.sin(TAU * i / n) * r, z)


def thigh(g):
    g.on("thigh", (0, 1.0, 10.0))
    g.mount()
    g.drum(HIP, 2.4, 3.6, ends=False)
    for s in (-1, 1):
        dial(g, s)
        g.slab(g.k, "Hardware", flank(s, 1.4), [(-3.6, 22.6), (-3.9, 19.4), (-1.6, 17.0), (1.4, 15.6), (2.8, 17.6), (2.2, 22.6)], 0, 1.1, 0.2)
        g.slab(g.k, "Accent", flank(s, 1.4), [(-3.1, 22.3), (-3.2, 21.8), (1.3, 21.8), (1.2, 22.3)], 0.9, 1.3, 0.08)

    # In front, above: the twelve.
    out = V((0, 1, 0.2))
    brow = g.keel([((0, 2.0, 23.0), 2.3, out), ((0, 3.7, 21.4), 3.2, out), ((0, 4.5, 18.4), 3.35, out), ((0, 4.3, 14.9), 2.2, out)], 0.5, 0.05, 0.16, rim="Secondary", spine=None)
    lines = [((-0.56, 0.24), (-0.47, 0.24), (-0.1, 0.62), (-0.19, 0.62)), ((-0.14, 0.24), (-0.09, 0.24), (-0.5, 0.62), (-0.56, 0.62))]
    lines += [((x, 0.24), (x + 0.09, 0.24), (x + 0.09, 0.62), (x, 0.62)) for x in (0.12, 0.41)]
    lines += [((-0.6, v), (0.58, v), (0.58, v + 0.022), (-0.6, v + 0.022)) for v in (0.215, 0.625)]
    for line in lines:
        line = [(-u, v) for u, v in line]  # who looks at the front has +x on the left
        cut = [line] if line[0][0] * line[1][0] > 0 else [(line[0], (0, line[0][1]), (0, line[3][1]), line[3]), ((0, line[0][1]), line[1], line[2], (0, line[2][1]))]
        g.strokes(g.k, "Accent", brow, cut)
    flask(g, brow, tone=ember, frame=0.15, **pointed([(0.69, 0.02), (0.78, 0.46), (0.95, 0.02)]))
    for s in (-1, 1):
        g.studs(brow, [(s * 0.88, 0.12), (s * 0.88, 0.4), (s * 0.88, 0.64), (s * 0.3, 0.1)])
        g.strokes(g.o, "Secondary", brow, [((s * 0.76, v), (s * 0.84, v), (s * 0.84, v + 0.03), (s * 0.76, v + 0.03)) for v in (0.2, 0.26, 0.32, 0.46, 0.52, 0.58)], -0.1, 0.06)
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, 15.0)), box(-2.0, -1.4, 2.0, 3.4, 0.5), 0, 6.2, 0.2)
    g.turn("Accent", HIP - Xv * 0.45, HIP + Xv * 0.45, [(0, 2.2), (0, 2.75), (1, 2.75), (1, 2.2)], 14)
    for i in range(20):  # the great wheel on the hip
        a = TAU * i / 20
        way = Yv * math.cos(a) + Zv * math.sin(a)
        g.o.slab("Accent", face(HIP + way * 2.7, X, way.cross(Xv), way), box(-0.4, -0.2, 0.4, 0.2), 0.35, 0.06)

    # Below: the case of the pendulum. It hangs still, a little to one side.
    out = V((0, 1, 0))
    case = g.keel([((0, 3.7, 13.9), 2.0, out), ((0, 4.9, 12.2), 2.9, out), ((0, 5.25, 8.8), 2.8, out), ((0, 4.6, 5.0), 1.7, out)], 0.5, 0.1, 0.2, rim="Secondary", spine=None)
    flask(g, case, 0.1, 0.88, lambda t: 0.62 - 0.2 * t - 0.42 * max(0, 0.3 - t), front((0.35, 0, 8.6), 4.4))
    g.slab(g.k, "Hardware", middle, [(2.2, 12.9), (4.4, 13.0), (4.95, 11.4), (5.0, 8.8), (4.4, 5.8), (2.9, 5.9)], -1.75, 1.75, 0.2, both=True)
    for s in (-1, 1):
        g.slab(g.k, "Accent", flank(s, 1.75), [(2.75, 7.6), (4.9, 7.9), (4.95, 8.4), (2.7, 8.1)], -0.1, 0.22, 0.06)
        g.slab(g.k, "Accent", flank(s, 1.75), [(2.4, 11.0), (5.0, 11.0), (4.95, 11.5), (2.35, 11.5)], -0.1, 0.22, 0.06)
        for i in range(5):
            g.slab(g.o, "Detail", flank(s, 1.75), [(3.0, 8.75 + i * 0.42), (4.6, 8.75 + i * 0.42), (4.6, 8.97 + i * 0.42), (3.0, 8.97 + i * 0.42)], -0.1, 0.16, 0.04)
    bob, top = (0.13, 0.6), (0, 0.13)
    g.strokes(g.k, "Accent", case, [((top[0] - 0.05, top[1]), (top[0] + 0.05, top[1]), (bob[0] + 0.05, bob[1]), (bob[0] - 0.05, bob[1]))], 0.0, 0.34)
    c = case(*bob, 0.1)
    f = face(c, X, Z, Y)
    g.disc(g.k, "Accent", f, (0, 0), 1.05, 0.0, 0.5, 14)
    g.disc(g.k, "Secondary", f, (0, 0), 0.68, 0.4, 0.68, 12, 0.6)
    g.ticks(f, (0, 0), 0.76, 0.95, 24, 0.52, 0.03, 2, "Hardware")
    g.disc(g.k, "Accent", face(case(0, 0.12, 0.1), X, Z, Y), (0, 0), 0.42, 0, 0.46, 8)
    for s in (-1, 1):
        g.studs(case, [(s * 0.86, 0.1), (s * 0.86, 0.36), (s * 0.84, 0.62), (s * 0.7, 0.9)], 0.17)

    # Inside: two beams, a column of light between them, and the wheels on their outside.
    g.core([(0, 0.2, 15.6), (0, 0.8, 11.5), (0, 1.6, 7.5), (0, 2.2, 4.0)], [1.3, 1.45, 1.3, 1.1], ember, 5, hot=EMBER)
    for s in (-1, 1):
        g.post((s * 1.9, 0.4, 16.4), (s * 2.0, 2.2, 2.2), 0.85, 2, sink=(0.6, 1.75))
        f = flank(s, 2.85)
        wheel(g, f, (1.6, 8.7), 2.0, 12, 0.3)
        wheel(g, f, (0.55, 5.75), 1.25, 8, 0.45, 0.2)
        cog(g, g.o, "Accent", f, (0.4, 12.0), 1.6, 10, 0.1, 0.4, turn=0.1)
        for y, z in ((1.6, 8.7), (0.55, 5.75)):
            g.turn("Hardware", (s * 1.6, y, z), (s * 3.25, y, z), [(0, 0.5), (1, 0.5)], 6)
        for z, y in ((12.4, 3.7), (7.0, 3.9)):  # arms that hold the case
            g.post((s * 1.95, 0.9 + (12.4 - z) * 0.14, z), (s * 1.8, y - 0.4, z), 0.5, 0, feet=False)
        g.hose([(s * 2.5, -2.2, 17.6), (s * 3.1, -2.0, 12.0), (s * 2.9, -0.8, 7.6), (s * 2.6, 1.5, 2.7)], 0.3, every=4.0)

    # Behind: the pair of rams on their block.
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, 14.9)), [(-2.3, -5.2), (2.3, -5.2), (2.3, -3.2), (1.4, -1.0), (-1.4, -1.0), (-2.3, -3.2)], 0, 1.7, 0.25)
    g.slab(g.k, "Secondary", face((0, -5.2, 15.75), X, Z, -Yv), box(-1.7, -0.5, 1.7, 0.5, 0.3), -0.1, 0.2, 0.08)
    for i in range(5):
        g.nut(face((0, -5.2, 15.75), X, Z, -Yv), -1.2 + i * 0.6, 0, 0.2, 0.14)
    for s in (-1, 1):
        g.ram((s * 1.35, -4.2, 14.8), (s * 1.35, -1.0, 4.3), 0.72)
    g.lug((0, -1.0, 4.3), 2.4, 0.6)
    for s in (-1, 1):
        g.post((s * 0.7, -1.0, 4.3), (s * 0.7, 1.6, 3.9), 0.5, 0)


# ---------------------------------------------------------------- shin


def hand(g):
    """The knee guard: the hand of a clock, its spear up in front of the thigh."""
    hub = V((0, 5.5, 1.2))
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, 0.0)), box(-1.4, 3.2, 1.4, 5.3, 0.3), 0, 2.6, 0.2)
    g.slab(g.k, "Hardware", middle, [(4.3, 1.6), (5.6, 1.6), (6.0, 4.6), (6.9, 8.6), (6.0, 5.6), (5.0, 3.8)], -0.42, 0.42, 0.15, both=True)
    g.rib([(0, 4.9, 3.4), (0, 5.7, 5.4), (0, 6.35, 7.4)], 0.28)
    out = V((0, 1, -0.12))
    spear = g.keel([((0, 5.55, 1.7), 0.75, out), ((0, 5.8, 3.0), 1.15, out), ((0, 6.15, 4.6), 1.7, out), ((0, 6.7, 7.2), 0.9, out), ((0, 7.2, 10.2), 0.08, out)], 0.4, 0.3, 0.1, rim="Secondary", lip=0.22, spine=None)
    flask(g, spear, tone=front((0, 0, 5.2), 2.6), frame=0.14, **pointed([(0.22, 0.02), (0.5, 0.52), (0.86, 0.02)]))
    tail = g.keel([((0, 5.4, 0.6), 0.6, V((0, 1, 0.1))), ((0, 5.2, -0.9), 1.25, V((0, 1, 0.1))), ((0, 4.85, -2.7), 0.1, V((0, 1, 0.1)))], 0.4, 0.3, 0.1, rim="Secondary", lip=0.2)
    g.studs(tail, [(-0.5, 0.5), (0.5, 0.5)], 0.14)
    f = face(hub, X, Z, Y)
    g.disc(g.k, "Hardware", f, (0, 0), 1.75, -0.4, 0.55, 14)
    g.hoop(g.k, "Accent", f, (0, 0), 1.15, 1.95, 0.3, 0.85, 14)
    g.ticks(f, (0, 0), 1.35, 1.7, 12, 0.85, 0.05, 3, "Hardware")
    g.gear(g.o, "Accent", f, (0, 0), 2.05, 24, 0.35, 0.7, 0.16)
    with g.tint(front(hub, 1.2)):
        g.disc(g.k, "Glow", f, (0, 0), 1.1, 0.4, 1.05, 12, 0.4)
    for s in (-1, 1):
        g.post((s * 2.0, 4.0, 1.4), (s * 1.3, 5.3, 1.2), 0.45, 0)


def petals(g, turn, upper, lower):
    """Two leaves of black glass over the hourglass. In each there is a window in the shape of its half of the glass."""
    d, side = V((math.sin(turn), math.cos(turn), 0)), V((math.cos(turn), -math.sin(turn), 0))
    for rows, half, level in ((upper, lambda t: 0.62 - 0.38 * t, ABOVE), (lower, lambda t: 0.2 + 0.42 * min(1, t * 1.15), BELOW)):
        leaf = g.keel([(axis(z) + d * r, w, (d + Zv * tilt).normalized()) for z, r, w, tilt in rows], 0.45, 0.12, 0.24, rim="Secondary", lip=0.2, side=side, spine=None)
        up = rows is upper
        v0, v1 = (0.12, 0.86) if up else (0.16, 0.88)
        flask(g, leaf, v0, v1, half, sand, (reach(leaf, level),))
        x = reach(leaf, level)
        with g.tint(HOT):
            if up:  # the sand slides to the middle
                g.rib([leaf(0, x + 0.02, 0.12), leaf(0, v1 - 0.02, 0.12)], 0.08)
            else:  # and falls
                g.rib([leaf(0, v0 + 0.02, 0.12), leaf(0, x, 0.12)], 0.1, "Glow")
        dice = random.Random(int(turn * 7) + up)
        with g.tint(HOT):
            for _ in range(16):
                v = dice.uniform(x, v1 - 0.06)
                c = leaf(dice.uniform(-0.8, 0.8) * half((v - v0) / (v1 - v0)), v, 0.1)
                spun(g.o, "Glow", c, c + d * 0.12, [(0, 0.06), (1, 0.05)], 4)
        for s in (-1, 1):
            g.studs(leaf, [(s * 0.86, 0.14 if up else 0.4), (s * 0.86, 0.44 if up else 0.66), (s * 0.84, 0.9)][: 3 if not up else 2], 0.17)
            marks = [(0.3 + 0.045 * i) if up else (0.44 + 0.045 * i) for i in range(8)]
            g.strokes(g.o, "Accent", leaf, [((s * 0.76, v), (s * (0.84 if i % 4 else 0.9), v), (s * (0.84 if i % 4 else 0.9), v + 0.012), (s * 0.76, v + 0.012)) for i, v in enumerate(marks)], -0.1, 0.07)


def shin(g):
    g.on("shin", axis(-14.6))
    g.drum(KNEE, 2.5, 4.3, "Glow", lamp(KNEE, 1.15))
    hand(g)

    # The glass itself, and its sand.
    size = {-2.4: 2.0, -3.6: 2.5, -5.4: 2.45, -7.0: 1.75, -8.4: 0.95, -9.6: 0.6, -10.8: 0.95, -12.2: 1.75, -14.0: 2.4, -15.6: 2.4, -16.4: 2.0}
    knots = sorted(size, reverse=True)

    def bulb(z):
        for a, b in zip(knots, knots[1:]):
            if a >= z >= b:
                return size[a] + (size[b] - size[a]) * (a - z) / (a - b)
        return size[knots[-1]]

    levels = [x + d for x in (ABOVE, BELOW) for d in (0.05, -0.05)]
    with g.tint(sand):
        g.rows(g.k, "Glow", [[axis(z) + V((math.cos(TAU * i / 12), math.sin(TAU * i / 12), 0)) * bulb(z) for i in range(12)] for z in sorted([z for z in knots if z not in (-7.0, -12.2)] + levels, reverse=True)])
        fine = sorted([-2.4 - 14 * i / 34 for i in range(35)] + levels, reverse=True)
        g.net(g.o, "Glow", [[axis(z) + V((math.cos(TAU * i / 36), math.sin(TAU * i / 36), 0)) * (bulb(z) * 1.02 + 0.04) for i in range(36)] for z in fine])

    # Gold rings above, below and around the waist.
    for a, b, r in (((TOP.x, TOP.y, -2.7), (TOP.x, TOP.y, -1.7), 2.85), ((0, -1.7, -16.7), (0, -1.6, -16.0), 2.65)):
        g.turn("Accent", a, b, [(0, r), (0.25, r + 0.15), (0.75, r + 0.15), (1, r)], 16, True, True)
        g.turn("Hardware", V(a) - Zv * 0.18, V(b) + Zv * 0.18, [(0, r * 0.85), (1, r * 0.85)], 14, True, True)
        for i in range(24):
            t = TAU * i / 24
            m = V(a).lerp(V(b), 0.5) + V((math.cos(t), math.sin(t), 0)) * (r + 0.12)
            g.bolt(m, (math.cos(t), math.sin(t), 0), 0.13, "Hardware")
    g.turn("Accent", axis(-9.05), axis(-10.15), [(0, 1.0), (0.2, 1.3), (0.8, 1.3), (1, 1.0)], 12, True, True)
    g.turn("Secondary", axis(-9.4), axis(-9.8), [(0, 1.45), (1, 1.45)], 12, True, True)
    for i in range(16):
        t = TAU * i / 16
        g.bolt(axis(-9.2) + V((math.cos(t), math.sin(t), 0)) * 1.2, (math.cos(t), math.sin(t), 0), 0.1, "Hardware")

    # Three pairs of leaves, held by arms from the rings and the waist.
    long = ([(-1.3, 2.75, 1.6, 0.25), (-3.0, 3.35, 2.3, 0.1), (-5.2, 3.45, 2.3, -0.1), (-7.4, 2.35, 1.4, -0.5), (-9.0, 1.3, 0.55, -0.6)],
            [(-10.2, 1.3, 0.55, 0.6), (-12.0, 2.3, 1.4, 0.5), (-14.4, 3.05, 2.1, 0.1), (-17.4, 2.6, 1.5, -0.2)])
    short = ([(-2.1, 2.9, 1.5, 0.25), (-3.4, 3.25, 2.1, 0.1), (-5.3, 3.35, 2.1, -0.1), (-7.4, 2.3, 1.3, -0.5), (-9.0, 1.3, 0.55, -0.6)],
             [(-10.2, 1.3, 0.55, 0.6), (-12.0, 2.3, 1.3, 0.5), (-14.2, 3.0, 2.0, 0.1), (-16.3, 2.8, 1.6, -0.2)])
    for turn, (upper, lower) in ((0.0, long), (TAU / 3, short), (-TAU / 3, short)):
        petals(g, turn, upper, lower)
        d = V((math.sin(turn), math.cos(turn), 0))
        for z, r in ((-2.3, 3.0), (-9.6, 1.6), (-16.35, 2.9)):
            if z != -9.6:
                g.post(axis(z) + d * 2.0, axis(z) + d * r, 0.55, 0, feet=False)
        g.slab(g.k, "Accent", face(axis(-9.6) + d * 1.15, V((d.y, -d.x, 0)), Z, d), box(-0.62, -0.95, 0.62, 0.95, 0.25), 0, 0.55, 0.12)
        g.bolt(axis(-9.6) + d * 1.7, d, 0.3, "Hardware")

    # The frame: a column on both sides, and behind the ram.
    for s in (-1, 1):
        g.post((s * 2.55, 3.55, -2.3), (s * 2.4, -0.3, -16.3), 0.5, 3, sink=(0.4, 0.4))
        g.hose([(s * 1.1, 1.3, -0.4), (s * 1.2, -1.0, -1.4), (s * 1.5, -2.2, -4.6), (s * 1.3, -2.5, -10.0), (s * 1.2, -4.0, -14.0), (s * 1.0, -3.8, -17.0)], 0.28, far=False)
        g.post(axis(-9.6) + Xv * s * 1.0, V((s * 2.45, 1.6, -9.6)), 0.4, 0)
    g.slab(g.k, "Hardware", Matrix.Translation((0, 2.3, -1.9)), box(-2.4, -1.5, 2.4, 1.5, 0.4), 0, 1.4, 0.1)
    g.slab(g.k, "Hardware", Matrix.Translation((0, -2.1, -17.6)), box(-2.0, -1.2, 2.0, 1.4, 0.4), 0, 1.4, 0.1)
    g.lug((0, -2.5, -3.6), 1.4, 0.65)
    g.post((0, 0.6, -2.4), (0, -2.5, -3.6), 0.6, 0)
    g.ram((0, -2.5, -3.6), (0, -4.7, -16.2), 0.7)
    g.lug((0, -4.7, -16.2), 1.3, 0.55)
    g.post((0, -4.7, -16.2), (0, -3.0, -17.4), 0.55, 0)


# ---------------------------------------------------------------- foot


def claw(g, points, wide, side, out, window=True):
    """A toe: a black hook, a leaf of black glass with a red edge over it, and a gold ring around its knuckle."""
    a, b, c = (V(p) for p in points)
    side, out = V(side).normalized(), V(out).normalized()
    knee = a.lerp(b, 0.62)
    g.spike(g.k, "Hardware", [a, knee, b.lerp(c, 0.45) + V((0, 0, 0.35)), c], [1.35, 1.25, 0.85, 0.16], 6)
    top = [a + out * 0.75, knee + out * 1.05, b + out * 0.95, b.lerp(c, 0.6) + out * 0.75, c.lerp(b, 0.12) + out * 0.3]
    leaf = g.keel([(p, w, out if i < 2 else (out + (b - a).normalized() * (0.25 * i - 0.2)).normalized()) for i, (p, w) in enumerate(zip(top, (wide * 0.7, wide, wide * 0.98, wide * 0.6, 0.08)))], 0.4, 0.3, 0.3, rim="Secondary", lip=0.17, side=side, spine=None)
    if window:
        flask(g, leaf, tone=ember, frame=0.13, **pointed([(0.27, 0.02), (0.44, 0.5), (0.84, 0.02)]))
    for s in (-1, 1):  # chevrons behind the window
        g.strokes(g.k, "Accent", leaf, [((s * 0.08, 0.17), (s * 0.82, 0.08), (s * 0.82, 0.14), (s * 0.08, 0.24))])
        g.studs(leaf, [(s * 0.84, 0.36), (s * 0.8, 0.62)], 0.15)
    m = a.lerp(b, 0.3)
    f = along(m - (b - a).normalized() * 0.3, m + (b - a).normalized() * 0.3)
    return f


def foot(g):
    g.on("foot", (0, 0, -21.6))
    g.drum(ANKLE, 1.95, 3.3, "Glow", lamp(ANKLE, 0.95))
    # The palm, with a small clock on its sole.
    g.turn("Hardware", (0, -0.9, -19.6), (0, -0.9, -23.0), [(0, 1.7), (0.35, 2.5), (0.8, 2.3), (1, 1.7)], 12, True, True)
    g.turn("Accent", (0, -0.9, -21.6), (0, -0.9, -22.1), [(0, 2.5), (0.2, 2.62), (0.8, 2.62), (1, 2.45)], 12)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        g.bolt((math.cos(a) * 2.5, math.sin(a) * 2.5 - 0.9, -21.85), (math.cos(a), math.sin(a), 0), 0.13, "Hardware")
    step = g.keel([((0, -0.3, -19.75), 1.5, (0, 0.2, 1)), ((0, 1.4, -19.95), 2.1, (0, 0.4, 1)), ((0, 2.7, -20.7), 1.3, (0, 0.7, 1))], 0.4, 0.2, 0.2, rim="Secondary", lip=0.17)
    for s in (-1, 1):
        g.studs(step, [(s * 0.6, 0.2), (s * 0.84, 0.5), (s * 0.6, 0.86)], 0.17)
        g.strokes(g.k, "Accent", step, [((s * 0.1, 0.42), (s * 0.66, 0.3), (s * 0.66, 0.38), (s * 0.1, 0.52))])
        g.strokes(g.k, "Secondary", step, [((s * 0.2, 0.62), (s * 0.66, 0.5), (s * 0.66, 0.6), (s * 0.2, 0.74))])
    under = lambda x, y, z: V((x, y - 0.9, -22.95 - z))
    g.hoop(g.k, "Accent", under, (0, 0), 1.2, 1.75, -0.1, 0.25, 14)
    with g.tint(lambda at: blend([HOT, EMBER, RED, BLOOD, WINE], V((at.x, at.y + 0.9)).length / 1.3)):
        g.disc(g.k, "Glow", under, (0, 0), 1.25, -0.1, 0.12, 14, 0.5)
    g.ticks(under, (0, 0), 1.25, 1.65, 12, 0.25, 0.05, 3, "Hardware")
    for x, ahead in ((0, 7.75), (3.75, 5.7), (-3.75, 5.7)):
        a, b, c = V((x * 0.3, 0.2, -21.4)), V((x * 0.95, ahead * 0.66, -21.7)), V((x * 1.2, ahead, -24.95))
        way = (V((b.x, b.y, 0)) - V((a.x, a.y, 0))).normalized()
        claw(g, (a, b, c), 1.35 if x == 0 else 1.25, (way.y, -way.x, 0), V((0, 0, 1)) + way * 0.35)
        m = a.lerp(b, 0.34)
        d = (b - a).normalized()
        g.collar(m, d, 1.62, 0.3, "Accent", 10)
        # A tendon from the palm to the toe.
        with g.close():
            g.post(a + V((way.y, -way.x, 0)) * 0.9 + V((0, 0, -0.5)), b + V((0, 0, -0.55)) - d * 0.2, 0.34, 1)
    # The claw behind.
    claw(g, ((0, -2.2, -21.2), (0, -5.6, -21.7), (0, -7.45, -24.9)), 1.3, Xv, (0, -0.4, 1))
    g.collar(V((0, -3.6, -21.35)), V((0, -1, -0.12)), 1.6, 0.3, "Accent", 10)


def build():
    g = Limb("ForbiddenLeg2", PAINTS, ember)
    g.b.shine["Primary"] = (0.2, 0.42)
    thigh(g)
    shin(g)
    foot(g)
    return g.b


SHADES = {"Glow": tinted(GLOW)}
