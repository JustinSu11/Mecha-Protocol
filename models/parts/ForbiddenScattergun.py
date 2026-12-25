"""Zero Hour: a pump shotgun that runs on a stopped clock. Twelve shells are the hours, the hand points down the barrel, and four long
black clock hands close around the bare barrel and squeeze it into a choke.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0.8)
PAINTS = {
    "Primary": "#1c1823",
    "Secondary": "#7a1030",
    "Accent": "#d8a446",
    "Gold": "#f4c96c",
    "Hardware": "#2c2a35",
    "Detail": "#8d8a9c",
    "Void": "#020203",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb4cd"
PLAIN = 10500

V = lambda *a: Vector(a)  # noqa: E731
BZ, TZ = 0.8, -1.45  # the barrel and the tube of the magazine
DY = -6.35  # the middle of the clock


def fire(at, _normal):
    """The light: almost white in the heart of the clock and where the hands squeeze the barrel, deep crimson further out."""
    if at[1] < -11:
        way = math.hypot(at[0], at[2]) / 0.86
    elif at[1] < -1.6:
        way = (math.hypot(at[1] - DY, at[2]) - 0.3) / 0.75 if abs(at[0]) > 1.5 else 1.0
    else:
        way = 0.74 + abs(at[1] - 5.9) / 6
    way = min(1, max(0, way))
    return (1 - 0.12 * way, (1 - way) ** 2.4 + 0.004, (1 - way) ** 1.8 + 0.055)


SHADES = {"Glow": fire}


# Shapes that all three shotguns use.


def side_of(s, x):
    """A plane on a flank that looks out, for (y, z) outlines."""
    return frame((s * x, 0, 0), (0, s, 0), (0, 0, 1))


def deck_of(q, z):
    """A plane on the top (q = 1) or the underside, for (x, y) outlines."""
    return frame((0, 0, q * z), (q, 0, 0), (0, 1, 0))


def end_of(q, y, z=0.0):
    """A plane that looks forward (q = 1) or back, for (x, z) outlines."""
    return frame((0, y, z), (-q, 0, 0), (0, 0, 1))


def turned_right(pts):
    """The outline, counterclockwise."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return list(pts) if area > 0 else list(pts)[::-1]


def on_flank(s, pts):
    return turned_right([(s * y, z) for y, z in pts])


def gilt(k, place, pts, deep, ch="Primary", rim=0.13, lip=0.5, c=0.12, gold="Accent", under=0.0):
    """An armor plate with a thin gold edge: the plate lies on a slightly bigger one of gold, or that one sits around it, `under` over
    its back, so that the back is black too."""
    pts = turned_right(pts)
    if under:
        k.slab(gold, place @ Matrix.Translation((0, 0, under)), inset(pts, -rim), deep * lip, 0.03, both=True)
        k.slab(ch, place, pts, deep, c)
        return
    k.slab(gold, place, inset(pts, -rim), deep * lip, min(0.05, deep * lip * 0.4))
    k.slab(ch, place @ Matrix.Translation((0, 0, 0.06)), pts, deep - 0.06, c)


def raised(k, ch, place, pts, z0, z1, c=0.05):
    k.slab(ch, place @ Matrix.Translation((0, 0, z0)), turned_right(pts), z1 - z0, c)


def block(k, ch, x0, x1, y0, y1, z0, z1, c=0.0):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    k.loft(ch, FLAT, [[(x, y, z) for x, y in box(x0, y0, x1, y1, c)] for z in (z0, z1)])


def rod(k, ch, a, b, r, sides=6, r1=None):
    spun(k, ch, a, b, [(0, r), (1, r if r1 is None else r1)], sides)


def drum(k, ch, a, b, r, sides=12, c=0.14):
    t = min(c / (Vector(b) - Vector(a)).length, 0.3)
    spun(k, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def collar(k, ch, a, b, r, hole, sides=14, c=0.0):
    """A ring from a to b."""
    if c:
        t = min(c / (Vector(b) - Vector(a)).length, 0.3)
        spun(k, ch, a, b, [(0, hole), (0, r - c), (t, r), (1 - t, r), (1, r - c), (1, hole), (0, hole)], sides)
    else:
        spun(k, ch, a, b, [(0, hole), (0, r), (1, r), (1, hole), (0, hole)], sides)


def disc(k, ch, a, b, r, _hole=0, sides=14, c=0.0):
    """The same around something solid, where nobody sees the hole: half the triangles."""
    t = min(c / (Vector(b) - Vector(a)).length, 0.3)
    spun(k, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)] if c else [(0, r), (1, r)], sides)


def bolt(o, at, way, r=0.2, ch="Detail"):
    at, way = Vector(at), Vector(way).normalized()
    spun(o, ch, at - way * 0.06, at + way * r * 1.2, [(0, r * 1.25), (0.5, r * 1.15), (1, r * 0.75)], 6)


def line(o, ch, place, pts, wide=0.07, high=0.06, closed=True):
    """A thin engraved line of metal along an outline on a plate."""
    if closed:
        o.band(ch, place, turned_right(pts), 0, wide, 0, high)
        return
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        n = Vector((-d.y, d.x)) * wide / 2
        o.slab(ch, place @ Matrix.Translation((0, 0, -0.02)), [tuple(a - n - d * wide / 2), tuple(b - n + d * wide / 2), tuple(b + n + d * wide / 2), tuple(a + n - d * wide / 2)], high, 0.015)


def hose(k, o, pts, r, ch="Hardware", band="Accent", every=2.4, sides=6, smooth=3):
    """A hose with a fitting at each end and clamps on the way."""
    path = pipe(k, ch, pts, r, sides, smooth)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        spun(k, band, e - d * 0.1, e + d * 0.5, [(0, r * 1.7), (1, r * 1.5)], 6)
    gone = 0
    for i in range(1, len(path) - 1):
        gone += (path[i] - path[i - 1]).length
        d = (path[i + 1] - path[i - 1]).normalized()
        if gone > every and (path[-1] - path[i]).length > 1.2:
            gone = 0
            spun(k, band, path[i] - d * 0.16, path[i] + d * 0.16, [(0, r * 1.5), (1, r * 1.5)], 6)
    fine = curve([Vector(p) for p in pts], 8)
    for i in range(3, len(fine) - 3, 2):
        d = (fine[i + 1] - fine[i - 1]).normalized()
        spun(o, ch, fine[i] - d * 0.07, fine[i] + d * 0.07, [(0, r * 1.05), (0.5, r * 1.22), (1, r * 1.05)], 10)


def round_shell(k, o, a, b, r, sides=8, case="Secondary", brass="Gold", head=0.42):
    """A shell from its brass head at a to its folded mouth at b. `head` is how much of it is brass."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    spun(k, brass, a, a.lerp(b, head), [(0, r * 1.2), (1, r * 1.0)], sides)
    spun(o, brass, a, a.lerp(b, 0.09), [(0, r * 1.24), (1, r * 1.24)], 12)
    spun(k, case, a.lerp(b, head - 0.02), b, [(0, r * 0.98), (1, r * 0.98)], sides)
    spun(o, "Detail", a - d * 0.07, a + d * 0.05, [(0, r * 0.42), (1, r * 0.5)], 14)
    spun(o, "Hardware", a - d * 0.11, a, [(0, r * 0.18), (1, r * 0.22)], 8)
    for i in range(5):
        t = head + 0.08 + 0.08 * i
        spun(o, case, a.lerp(b, t), a.lerp(b, t + 0.045), [(0, r * 0.98), (0.5, r * 1.07), (1, r * 0.98)], 16)
    spun(o, "Accent", a.lerp(b, head - 0.12), a.lerp(b, head - 0.06), [(0, r * 1.02), (0.5, r * 1.1), (1, r * 1.02)], 16)


def muzzle(k, o, x, z, y0, y1, r, bore, sides=14, ch="Primary", rim="Gold", deep=2.6):
    """The end of a barrel: a thick ring with an open bore, so that one looks deep into black."""
    spun(k, ch, (x, y0, z), (x, y1, z), [(0, r - 0.22), (0.12, r), (0.9, r), (1, r - 0.12), (1, bore), (0.0, bore), (0, r - 0.22)], sides)
    # The inside of the bore: a black sleeve with a black end.
    spun(k, "Void", (x, y1 - 0.06, z), (x, y1 - 0.06 - deep, z), [(0, bore + 0.06), (0, bore), (0.98, bore), (1, 0.02), (1, bore + 0.06), (0, bore + 0.06)], sides)
    collar(k, rim, (x, y1 - 0.5, z), (x, y1 - 0.16, z), r + 0.14, r - 0.05, sides, 0.06)


def bearing(k, o, inner=1.4, rim="Accent"):
    """The round black bearing on both flanks: a shaft, a flange with eight dogs, a race with its steel rollers, and a capped pin that
    reaches the edge of the block."""
    for s in (1, -1):
        P = lambda x: (s * x, 0, 0)  # noqa: E731
        rod(k, "Hardware", P(inner), P(3.6), 1.32, 10)
        disc(k, rim, P(2.75), P(3.05), 1.56, 1.2, 12)
        drum(k, "Primary", P(3.45), P(4.35), 2.3, 14, 0.18)
        disc(k, rim, P(4.25), P(4.5), 2.18, 1.7, 14)
        drum(k, "Primary", P(4.3), P(5.35), 1.9, 14, 0.2)
        disc(k, rim, P(5.25), P(5.5), 1.42, 1.0, 14)
        rod(k, "Hardware", P(5.2), P(5.72), 1.0, 10)
        spun(k, "Gold", P(5.68), P(5.96), [(0, 0.58), (0.6, 0.58), (1, 0.42)], 6)
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            e, t = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
            # dogs that clamp the flange, so it can't be taken for a wheel
            k.slab("Hardware", face(V(s * 4.3, 0, 0) + e * 2.02, t, e, (s, 0, 0)), box(-0.3, -0.42, 0.3, 0.5), 0.42, 0.08)
            bolt(o, V(s * 4.7, 0, 0) + e * 2.1, (s, 0, 0), 0.15, "Accent")
        for i in range(24):
            a = TAU * i / 24
            e = V(0, math.cos(a), math.sin(a))
            rod(o, "Detail", V(s * 5.5, 0, 0) + e * 1.12, V(s * 5.6, 0, 0) + e * 1.12, 0.09, 8)
            rod(o, "Detail", V(s * 3.6, 0, 0) + e * 2.28, V(s * 4.2, 0, 0) + e * 2.28, 0.07, 6)
        for x in (2.0, 2.3, 2.6, 3.2):
            drum(o, "Detail", P(x), P(x + 0.14), 1.42, 20, 0.05)


def rib(k, o, z, y0, y1, posts, wide=0.42, n=8):
    """The slotted rib over a barrel, on posts, with a bead at its end."""
    for y in posts:
        block(k, "Accent", -0.16, 0.16, y - 0.2, y + 0.2, z - 0.55, z + 0.02)
    k.slab("Primary", frame((-wide, y0, z), X, Y), box(0, 0, 2 * wide, y1 - y0, 0.16), 0.24, 0.05)
    step = (y1 - y0 - 0.7) / n
    for i in range(n):
        y = y0 + 0.25 + step * i
        o.slab("Accent", frame((-wide - 0.03, y, z + 0.2), X, Y), box(0, 0, 2 * wide + 0.06, step * 0.4, 0.05), 0.1, 0.03)
    spun(k, "Gold", (0, y1 - 0.3, z + 0.2), (0, y1 - 0.3, z + 0.62), [(0, 0.2), (0.5, 0.24), (1, 0.12)], 8)


def gear(k, ch, place, r, teeth, deep, tooth=0.32, hole=0.0, z=0.0):
    """A toothed wheel on a plane."""
    pts = []
    for i in range(teeth):
        for t, rr in ((0.0, r - tooth), (0.18, r), (0.42, r), (0.6, r - tooth)):
            a = TAU * (i + t) / teeth
            pts.append((math.cos(a) * rr, math.sin(a) * rr))
    place = place @ Matrix.Translation((0, 0, z))
    if not hole:
        k.loft(ch, place, [[(x, y, h) for x, y in pts] for h in (0, deep)])
        return
    inner = [(x / math.hypot(x, y) * hole, y / math.hypot(x, y) * hole) for x, y in pts]
    k.loft(ch, place, [[(x, y, h) for x, y in p] for p, h in ((inner, 0), (pts, 0), (pts, deep), (inner, deep))], caps=False)


def seeds(m, at=(0.0, -6.0, 0.0)):
    """A speck of each mesh deep inside the gun. A mesh made only of ornaments would keep them, crumpled, in the far model."""
    x, y, z = at
    for ch in ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow"):
        block(m, ch, x - 0.1, x + 0.1, y - 0.1, y + 0.1, z - 0.1, z + 0.1)


def nodes(name, paints, meshes):
    """The part, its clean low shapes that both models show, and what only shows close up."""
    b = Remake(name, (12, 24, 10), paints, meshes)
    b.main.bevel = 0
    seeds(b.main)
    return b, b.node("keep", soft=0), b.node("orn", soft=0, ornament=True)


# Zero Hour.


def clock(k, o):
    """The dial on each flank. Black hour plates lie over fire, twelve shells stand around them, and the hand points down the barrel."""

    def at(s, x, r, a):
        return V(s * x, DY + math.cos(a) * r, math.sin(a) * r)

    def polar(*pts):
        return [(DY + math.cos(a) * r, math.sin(a) * r) for r, a in pts]

    for s in (1, -1):
        mid = lambda x: (s * x, DY, 0)  # noqa: E731
        face_ = side_of(s, 0)
        rod(k, "Hardware", mid(1.3), mid(1.95), 3.2, 16)
        spun(k, "Glow", mid(1.9), mid(2.08), [(0, 2.92), (1, 2.92)], 16)
        for i in range(12):
            a = TAU * i / 12
            half = TAU / 24
            lo, hi = half - 0.11 / 1.72, half - 0.11 / 2.72
            wedge = polar((1.72, a - lo), (2.72, a - hi), (2.78, a), (2.72, a + hi), (1.72, a + lo))
            up = 2.48 if i % 3 else 2.62
            raised(k, "Primary", face_, on_flank(s, wedge), 2.0, up, 0.07)
            raised(o, "Accent", face_, inset(on_flank(s, wedge), -0.06), 2.1, up - 0.16, 0.03)
            # the numeral of the hour
            for q in (-1, 0, 1) if i % 3 == 0 else (0,):
                b = a + q * 0.13
                raised(o, "Gold", face_, on_flank(s, polar((2.0, b - 0.035), (2.55, b - 0.028), (2.55, b + 0.028), (2.0, b + 0.035))), up - 0.03, up + 0.05, 0.015)
            # the shell of the hour, in a black clip
            round_shell(k, o, at(s, 2.55, 4.82, a), at(s, 1.98, 2.86, a), 0.5, 8)
        collar(k, "Primary", mid(2.3), mid(2.72), 3.54, 3.18, 16)
        for i in range(12):
            bolt(o, at(s, 2.7, 3.35, TAU * (i + 0.5) / 12), (s, 0, 0), 0.13, "Accent")
        # the heart: fire behind the blades of a shutter
        collar(k, "Accent", mid(2.05), mid(2.72), 1.7, 1.4, 16)
        spun(k, "Glow", mid(2.1), mid(2.5), [(0, 1.42), (0.5, 0.95), (1, 0.3)], 12)
        for i in range(6):
            a = TAU * i / 6
            leaf = polar((1.45, a), (1.45, a + 0.55), (1.45, a + 1.05), (0.66, a + 0.75), (0.8, a + 0.2))
            raised(k, "Hardware", face_, on_flank(s, leaf), 2.36, 2.66, 0.06)
            edge = [at(s, 2.66, r, a + b) for r, b in ((1.4, 0.03), (0.8, 0.22), (0.68, 0.72), (1.4, 1.02))]
            pipe(o, "Gold", edge, 0.035, 5, 1)
        # the hand, and a short one a few minutes behind it
        for a, long, wide, x in ((0.0, 3.55, 0.36, 2.78), (TAU * 10.6 / 12, 1.9, 0.34, 2.98)):
            pts = [(-0.95, -0.2), (-0.6, -0.34), (-0.35, -0.2), (long * 0.5, -0.13), (long * 0.72, -wide), (long, 0), (long * 0.72, wide), (long * 0.5, 0.13), (-0.35, 0.2), (-0.6, 0.34), (-0.95, 0.2)]
            c, q = math.cos(a), math.sin(a)
            hand = [(DY + y * c - z * q, y * q + z * c) for y, z in pts]
            raised(k, "Gold", face_, on_flank(s, hand), x, x + 0.18, 0.05)
        drum(k, "Primary", mid(2.5), mid(3.3), 0.46, 10, 0.08)
        drum(o, "Gold", mid(3.25), mid(3.42), 0.28, 12, 0.05)


def receiver(k, o):
    """The flat-sided box behind the clock: black deck plates with gold edges and windows of fire on the top and the underside."""
    block(k, "Hardware", -1.4, 1.4, -11.3, 0.2, -3.05, 3.05)
    for q in (1, -1):
        for i, (y0, y1) in enumerate(((-11.5, -8.75), (-8.35, -5.35), (-4.95, -1.75))):
            w = 1.28
            gilt(k, deck_of(q, 3.0), box(-w, y0, w, y1, 0.42), 0.72, c=0.16)
            for x in (-0.62, 0.62):
                raised(k, "Glow", deck_of(q, 0), box(x - 0.17, y0 + 0.62, x + 0.17, y1 - 0.62), 3.5, 3.78, 0.03)
                line(o, "Gold", deck_of(q, 3.71), box(x - 0.3, y0 + 0.48, x + 0.3, y1 - 0.48, 0.1), 0.09, 0.07)
                for t in (0.32, 0.5, 0.68):
                    y = y0 + (y1 - y0) * t
                    raised(o, "Hardware", deck_of(q, 0), box(x - 0.24, y - 0.09, x + 0.24, y + 0.09), 3.7, 3.88, 0.03)
            raised(k, "Accent", deck_of(q, 0), box(-0.2, y0 + 0.4, 0.2, y1 - 0.4), 3.62, 3.86, 0.05)
            for y in (y0 + 0.3, y1 - 0.3):
                for x in (-0.7, 0.7):
                    bolt(o, (q * x, y, q * 3.72), (0, 0, q), 0.13)
        # what holds the plates together: dark ribs between them
        for y in (-8.55, -5.15):
            block(k, "Detail", -1.5, 1.5, y - 0.14, y + 0.14, q * 2.9, q * 3.32)
    # The corners of the box, which show outside the dial.
    for s in (1, -1):
        for q in (1, -1):
            back = [(-11.4, q * 0.5), (-11.4, q * 2.95), (-9.6, q * 2.95), (-10.5, q * 1.9), (-10.9, q * 0.5)]
            gilt(k, side_of(s, 1.35), on_flank(s, back), 0.44, rim=0.1, c=0.1)
            for y, z in ((-11.05, 0.9), (-11.05, 2.55), (-10.2, 2.6)):
                bolt(o, (s * 1.79, y, q * z), (s, 0, 0), 0.14)


def back_end(k, o):
    """The back: the wheel of the escapement in front of a round window of fire."""
    f = end_of(-1, -11.3)
    oct_ = [(-1.75, -2.2), (-1.0, -3.1), (1.0, -3.1), (1.75, -2.2), (1.75, 2.2), (1.0, 3.1), (-1.0, 3.1), (-1.75, 2.2)]
    gilt(k, f, oct_, 0.36, c=0.1)
    collar(k, "Hardware", (0, -11.6, 0), (0, -11.8, 0), 1.45, 0.8, 14)
    spun(k, "Glow", (0, -11.6, 0), (0, -11.74, 0), [(0, 0.86), (1, 0.8)], 12)
    gear(k, "Accent", end_of(-1, -11.76), 1.3, 10, 0.2, 0.28, 0.82)
    for i in range(3):
        a = TAU * i / 3 + TAU / 12
        e = V(math.cos(a), 0, math.sin(a))
        rod(k, "Accent", V(0, -11.86, 0) + e * 0.2, V(0, -11.86, 0) + e * 0.95, 0.09, 4)
    drum(k, "Gold", (0, -11.7, 0), (0, -11.98, 0), 0.3, 8, 0.06)
    for q in (1, -1):
        raised(k, "Glow", f, box(-0.75, q * 2.2 - 0.28, 0.75, q * 2.2 + 0.28), 0.34, 0.42, 0.02)
        for x in (-0.5, -0.17, 0.17, 0.5):
            raised(o, "Hardware", f, box(x - 0.09, q * 2.2 - 0.36, x + 0.09, q * 2.2 + 0.36), 0.35, 0.52, 0.03)
        line(o, "Gold", f @ Matrix.Translation((0, 0, 0.35)), box(-0.92, q * 2.2 - 0.44, 0.92, q * 2.2 + 0.44, 0.12), 0.09, 0.07)
        for x in (-1.45, 1.45):
            bolt(o, (x, -11.66, q * 1.9), (0, -1, 0), 0.15)
            bolt(o, (x, -11.66, q * 0.6), (0, -1, 0), 0.15)


BLADES = [(sx, sz) for sx in (1, -1) for sz in (1, -1)]


def blade_path(sx, sz, low):
    """Where a hand runs: from its hinge on the frame out into a bow, then down onto the barrel."""
    e = V(sx, 0, sz).normalized()
    spots = [(-0.5, 3.8, 0.0), (0.7, 5.0, 0.0), (2.2, 5.05, 0.05), (3.7, 3.95, 0.25), (4.9, 2.45, 0.55), (6.0, 1.5, 0.78), (7.7, 1.25, 0.8)]
    if low:
        spots = [(y, r, z * 0.42) for y, r, z in spots]
    path = curve([V(0, y, z) + e * r for y, r, z in spots], 2)
    wide = [0.62, 0.95, 1.12, 0.86, 0.46, 0.36, 0.05]
    high = [0.42, 0.55, 0.55, 0.46, 0.34, 0.28, 0.06]
    return e, path, [q.x for q in curve([V(w, 0, 0) for w in wide], 2)], [q.x for q in curve([V(w, 0, 0) for w in high], 2)]


def blades(k, o):
    for sx, sz in BLADES:
        e, path, wide, high = blade_path(sx, sz, sz < 0)
        t = V(-e.z, 0, e.x)
        k.loft("Primary", FLAT, [[tuple(p + t * w * u + e * h * v) for u, v in ((-1, 0), (-0.34, 1), (0.34, 1), (1, 0), (0.5, -0.5), (-0.5, -0.5))] for p, w, h in zip(path, wide, high)])
        # gold along both edges
        for u in (-1, 1):
            k.loft("Accent", FLAT, [[tuple(p + t * (w * u + a) + e * b) for a, b in ((0.15 * u, -0.02), (-0.1 * u, 0.15), (-0.06 * u, -0.15))] for p, w in zip(path, wide)])
        # a groove of fire along the ridge, between two gold lines
        cut = slice(2, 9)
        k.loft("Glow", FLAT, [[tuple(p + t * a * w + e * (h + b)) for a, b in ((-0.14, -0.06), (0.14, -0.06), (0.14, 0.07), (-0.14, 0.07))] for p, w, h in list(zip(path, wide, high))[cut]])
        fine = curve(path, 3)
        n = len(fine) - 1
        much = lambda table, i: table[min(int(i / n * (len(table) - 1)), len(table) - 2)] * (1 - (i / n * (len(table) - 1)) % 1) + table[min(int(i / n * (len(table) - 1)), len(table) - 2) + 1] * ((i / n * (len(table) - 1)) % 1) if i < n else table[-1]  # noqa: E731,B023
        for u in (-0.24, 0.24):
            pipe(o, "Gold", [fine[i] + t * u * much(wide, i) + e * (much(high, i) + 0.02) for i in range(3, n - 12, 2)], 0.055, 4, 1)
        for u in (-0.68, 0.68):
            pipe(o, "Accent", [fine[i] + t * u * much(wide, i) + e * (much(high, i) * 0.5 + 0.02) for i in range(5, n - 16, 2)], 0.045, 4, 1)
            for i in range(6, n - 14, 6):
                bolt(o, fine[i] + t * u * 1.12 * much(wide, i) + e * (much(high, i) * 0.4), e + t * u * 0.5, 0.09, "Gold")
        # what the squeeze looks like: threads of light from the rings on the barrel to the hands
        for y, r in ((1.88, 1.95), (2.98, 1.75), (3.98, 1.55)):
            i = min(range(n), key=lambda i: abs(fine[i].y - y))
            hub = V(0, y, BZ)
            to = fine[i] - e * much(high, i) * 0.5
            way = (to - hub).normalized()
            for u in (-0.4, 0.4):
                rod(o, "Glow", hub + way * r * 0.9, to + t * u * much(wide, i), 0.05, 4)
        # its inner side: straps across a dark spine
        pipe(o, "Hardware", [fine[i] - e * (much(high, i) * 0.5 + 0.03) for i in range(4, n - 14)], 0.13, 6, 1)
        for i in range(6, n - 15, 3):
            c, w = fine[i] - e * (much(high, i) * 0.5 + 0.01), much(wide, i)
            rod(o, "Accent", c - t * w * 0.5, c + t * w * 0.5, 0.075, 6)
            for u in (-0.5, 0.5):
                bolt(o, c + t * w * u * 0.86, -e, 0.1)
        # the hinge: a black fork on the frame with a gold pin
        root = path[0]
        rod(k, "Gold", root - t * 0.95 - V(0, 0.05, 0), root + t * 0.95 - V(0, 0.05, 0), 0.26, 8)
        for q in (-1, 1):
            c = root + t * q * 0.74 - V(0, 0.05, 0)
            rod(k, "Hardware", c - t * 0.14, c + t * 0.14, 0.52, 8)
        # the ram that pulls it shut
        a, b = V(e.x * 1.75, 0.3, e.z * 1.75), path[6] - e * 0.25
        m = a.lerp(b, 0.55)
        spun(k, "Hardware", a, m, [(0, 0.34), (0.86, 0.34), (0.88, 0.42), (1, 0.42)], 8)
        rod(k, "Detail", m, b, 0.17, 6)
        rod(k, "Accent", b - t * 0.4, b + t * 0.4, 0.22, 6)
        spun(o, "Accent", a.lerp(m, 0.3), a.lerp(m, 0.42), [(0, 0.38), (0.5, 0.42), (1, 0.38)], 14)


def front(k, o):
    """The frame that the hands hinge on, the bare barrel with rings of fire, the yoke, the magazine tube with its pump, and the muzzle."""
    oct_ = [(-2.0, -2.0), (-1.2, -3.1), (1.2, -3.1), (2.0, -2.0), (2.0, 2.0), (1.2, 3.1), (-1.2, 3.1), (-2.0, 2.0)]
    f = end_of(1, -1.35)
    k.slab("Accent", f @ Matrix.Translation((0, 0, 0.3)), turned_right([(x * 1.06, y * 1.04) for x, y in oct_]), 0.3, 0.06, both=True)
    k.slab("Primary", f, turned_right(oct_), 1.75, 0.2, both=True)
    k.slab("Accent", f @ Matrix.Translation((0, 0, 1.15)), turned_right([(x * 1.06, y * 1.04) for x, y in oct_]), 0.3, 0.06, both=True)
    # the barrel: thick before the squeeze, thin after it
    spun(k, "Hardware", (0, 0.3, BZ), (0, 11.0, BZ), [(0, 1.2), (0.45, 1.2), (0.55, 0.92), (1, 0.92)], 14)
    disc(k, "Primary", (0, 0.38, BZ), (0, 1.0, BZ), 1.6, 1.1, 14, 0.12)
    disc(k, "Accent", (0, 1.0, BZ), (0, 1.2, BZ), 1.5, 1.1, 14)
    for y, r in ((1.75, 2.0), (2.85, 1.8), (3.85, 1.6), (4.75, 1.45)):
        disc(k, "Glow", (0, y, BZ), (0, y + 0.26, BZ), r, 1.1, 14)
        collar(o, "Hardware", (0, y - 0.24, BZ), (0, y, BZ), r - 0.16, 1.1, 24, 0.05)
        disc(k, "Accent", (0, y + 0.26, BZ), (0, y + 0.48, BZ), r - 0.14, 1.1, 14)
    rod(k, "Hardware", (0, 0.3, TZ), (0, 10.6, TZ), 0.7, 8)
    for y in (0.4, 2.4, 4.6):
        disc(k, "Accent", (0, y, TZ), (0, y + 0.35, TZ), 0.86, 0.6, 8)
    # the yoke that squeezes the hands onto the barrel
    yoke = [(-0.8, -2.45), (0.8, -2.45), (1.2, -1.6), (1.75, -0.2), (1.75, 1.5), (0.95, 2.4), (-0.95, 2.4), (-1.75, 1.5), (-1.75, -0.2), (-1.2, -1.6)]
    f = end_of(1, 5.75)
    k.slab("Primary", f, turned_right(yoke), 0.95, 0.12, both=True)
    k.slab("Accent", f @ Matrix.Translation((0, 0, 0.3)), inset(turned_right(yoke), -0.12), 0.35, 0.06, both=True)
    for s in (1, -1):
        raised(k, "Glow", side_of(s, 0), on_flank(s, box(5.98, 0.3, 6.48, 1.1)), 1.7, 1.94, 0.04)
        for z in (-0.1, 1.42):
            bolt(o, (s * 1.76, 6.23, z), (s, 0, 0), 0.14, "Gold")
        for x, z in ((0.9, 1.9), (1.35, 0.8), (0.85, -1.7)):
            bolt(o, (s * x, 6.7, z), (0, 1, 0), 0.13)
    # in front of it: a gold band, the pump and the rib
    disc(k, "Accent", (0, 6.75, BZ), (0, 7.0, BZ), 1.16, 0.8, 14)
    disc(k, "Glow", (0, 7.0, BZ), (0, 7.2, BZ), 1.05, 0.8, 14)
    disc(k, "Accent", (0, 8.9, BZ), (0, 9.2, BZ), 1.1, 0.8, 14)
    disc(k, "Glow", (0, 9.2, BZ), (0, 9.4, BZ), 1.02, 0.8, 14)
    prof = [(0, 0.78), (0.04, 0.98)]
    for i in range(3):
        prof += [(0.14 + 0.27 * i, 1.0), (0.25 + 0.27 * i, 1.0), (0.28 + 0.27 * i, 0.82), (0.38 + 0.27 * i, 0.82)]
    spun(k, "Primary", (0, 7.15, TZ), (0, 9.4, TZ), [*prof, (0.93, 1.0), (1, 0.8)], 8)
    for y in (7.1, 9.25):
        disc(k, "Accent", (0, y, TZ), (0, y + 0.22, TZ), 1.05, 0.6, 8)
    spun(k, "Gold", (0, 10.35, TZ), (0, 11.0, TZ), [(0, 0.8), (0.3, 0.84), (0.6, 0.7), (1, 0.4)], 7)
    block(k, "Primary", -0.34, 0.34, 10.35, 10.85, TZ + 0.5, BZ - 0.8)
    rib(k, o, BZ + 1.36, 6.8, 11.45, (7.8, 9.05, 10.4), 0.32, 9)
    muzzle(k, o, 0, BZ, 10.45, 11.9, 1.2, 0.8, 14)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e, t = across(a)
        o.slab("Glow", face(V(0, 10.85, BZ) + e * 1.14, t, Y, e), box(-0.11, -0.24, 0.11, 0.24), 0.09, 0.02)
        line(o, "Gold", face(V(0, 10.85, BZ) + e * 1.18, t, Y, e), box(-0.22, -0.34, 0.22, 0.34, 0.08), 0.07, 0.06)


def build():
    b, k, o = nodes("ForbiddenScattergun", PAINTS, MESHES)
    receiver(k, o)
    clock(k, o)
    back_end(k, o)
    front(k, o)
    blades(k, o)
    bearing(k, o)
    return b
