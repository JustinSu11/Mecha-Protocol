"""Hailfire: a fat mortar pipe inside five twisted storm fins, standing over a round intake full of blue light.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from contextlib import contextmanager

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
COLORS = ("#2259c4", "#e4edf4", "#e8ae35", "#181a21", "#98a4b4")
PAINTS = {
    "Primary": "#2259c4",
    "Secondary": "#e4edf4",
    "Accent": "#e8ae35",
    "Hardware": "#1a1c25",
    "Detail": "#98a4b4",
    "Void": "#050608",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#35c4ff"
PLAIN = 10500
V = Vector
S, C = math.sin(math.radians(28)), math.cos(math.radians(28))
# The space of the leaning pipe: the mouth is at y = 0, the breech at minus its length, z points to the back of the mortar.
LEAN = Matrix(((1, 0, 0, 0), (0, S, -C, 5.25), (0, C, S, 8.0), (0, 0, 0, 1)))
FLOOR = -8.5


# ---------------------------------------------------------------- shapes that all three Cataclysm mortars are drawn with
# k is the node the far model keeps as it is, o the ornaments that only show close up.


def at(y, z=0.0, x=0.0):
    return LEAN @ V((x, y, z))


@contextmanager
def leaning(k, o):
    with k.placed(LEAN), o.placed(LEAN):
        yield


def made(name, paints):
    b = Remake(name, (16, 20, 20), paints, MESHES)
    b.shine = dict(Primary=(0.5, 0.35), Secondary=(0.4, 0.4), Accent=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    # One small block of each color inside the foot: without it the far model would take in torn ornaments.
    b.main.bevel = 0
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        block(b.main, ch, i * 0.75 - 2.2, i * 0.75 - 1.6, -0.35, 0.35, -9.75, -9.15)
    return b, b.node("keep", soft=0), b.node("trim", soft=0, ornament=True)


def block(k, ch, x0, x1, y0, y1, z0, z1, c=0.0):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    o = box(x0, y0, x1, y1, c) if c else [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    k.loft(ch, FLAT, [[(x, y, z) for x, y in o] for z in (z0, z1)])


def side(x0, x1, pts):
    """The frame and the outline of a plate on a flank, from (y, z) points. It looks away from x0."""
    s = 1 if x1 > x0 else -1
    q = [(y * s, z) for y, z in pts]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
        q = q[::-1]
    return frame((x0, 0, 0), (0, s, 0), (0, 0, 1)), q


def plate(k, ch, pts, x0, x1, c=0.14):
    f, q = side(x0, x1, pts)
    k.slab(ch, f, q, abs(x1 - x0), c)


def rim(k, ch, pts, x0, x1, wide=0.6, high=0.4):
    f, q = side(x0, x1, pts)
    k.band(ch, f, q, 0.1, 0.1 + wide, abs(x1 - x0) - 0.05, high)


def drum(k, ch, a, b, r, sides=10, c=0.18):
    long = (V(b) - V(a)).length
    t = min(c / long, 0.3)
    spun(k, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def bar(k, ch, a, b, r, sides=6):
    spun(k, ch, a, b, [(0, r), (1, r)], sides)


def bolt(o, at_, way, r=0.22, ch="Accent"):
    at_, way = V(at_), V(way).normalized()
    spun(o, ch, at_ - way * 0.08, at_ + way * r * 1.3, [(0, r * 1.3), (0.5, r * 1.15), (1, r * 0.72)], 6)


def ring_of(o, centre, way, radius, n, r=0.2, ch="Accent", turn=0.2):
    centre, way = V(centre), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    for i in range(n):
        a = TAU * i / n + turn
        bolt(o, centre + (u * math.cos(a) + v * math.sin(a)) * radius, way, r, ch)


def hose(k, o, pts, r, ch="Hardware", every=2.6, band="Accent"):
    path = pipe(k, ch, pts, r, 6, 3)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        spun(k, band, e - d * 0.25, e + d * 0.7, [(0, r * 1.75), (1, r * 1.55)], 8)
    gone = 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.4 and (b - path[0]).length > 1.4:
            gone = 0
            d = (b - a).normalized()
            spun(k, "Detail", b - d * 0.3, b + d * 0.3, [(0, r * 1.5), (1, r * 1.5)], 8)


def ram(k, o, a, b, r, part=0.55, foot=True):
    """A hydraulic ram: sleeve, bright rod, and an eye in a lug on both ends."""
    a, b = V(a), V(b)
    drum(k, "Hardware", a, a.lerp(b, part), r, 8, 0.15)
    bar(k, "Detail", a.lerp(b, part - 0.05), b, r * 0.62, 8)
    d = (b - a).normalized()
    t = a.lerp(b, part) - d * 0.45
    drum(k, "Accent", t - d * 0.3, t + d * 0.3, r * 1.25, 8, 0.1)
    if not foot:
        # Two plain beveled blocks hold the lower end: a base on the ground and a clevis around the sleeve.
        for ch, half, z0, deep in (("Hardware", 0.95, -9.2, 1.2), ("Secondary", 0.72, -8.05, 0.8)):
            k.slab(ch, Matrix.Translation((a.x, a.y, z0)), box(-half, -half, half, half, 0.25), deep, 0.22)
        for s in (-1, 1):
            bolt(o, V((a.x + s * 0.72, a.y, -7.65)), (s, 0, 0), r * 0.45)
    for c in (a, b) if foot else (b,):
        drum(k, "Secondary", c - V((r * 1.3, 0, 0)), c + V((r * 1.3, 0, 0)), r * 1.05, 8, 0.15)
        for s in (-1, 1):
            bolt(o, c + V((s * r * 1.3, 0, 0)), (s, 0, 0), r * 0.45)


def collar(k, ch, y0, y1, r0, r1, sides=12, c=0.14):
    """A hollow ring around the pipe, drawn in the space of the pipe."""
    tube(k, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], sides)


def mouth(k, o, neck, hole, lip, ch, sides=14, long=1.5):
    """The thick ring around the bore."""
    tube(k, ch, [(-long, neck - 0.1), (-long, lip - 0.3), (-long + 0.3, lip), (-0.3, lip), (0, lip - 0.3), (0, hole + 0.14), (-0.14, hole)], sides)
    ring_of(o, (0, -0.03, 0), (0, 1, 0), (hole + lip) / 2 - 0.05, 10, 0.17, "Hardware", 0.3)
    for i in range(10):
        a = TAU * i / 10
        bolt(o, (math.cos(a) * lip, -long / 2, math.sin(a) * lip), (math.cos(a), 0, math.sin(a)), 0.17, "Detail")


def barrel(k, breech, r, hole, sides=14, deep=6.5):
    """An open pipe with a black bore, up to just under its mouth ring."""
    tube(k, "Void", [(-deep - 1.8, 0.05), (-deep - 1.8, r - 0.1), (-0.4, r - 0.1), (-0.4, hole), (-deep, hole)], sides)
    drum(k, "Hardware", (0, breech, 0), (0, -deep - 1.7, 0), r, sides, 0.25)


def bearing(k, o, s, y, z, r, inner, cap="Accent", ring_="Secondary"):
    P = lambda x: (s * x, y, z)
    drum(k, "Hardware", P(inner), P(7.3), r, 14)
    # Clamp bands around the long drum, with a bolt on top and in front.
    for x, ch in ((3.95, ring_), (4.9, cap)):
        drum(k, ch, P(x - 0.22), P(x + 0.22), r + 0.2, 14, 0.08)
        for dy, dz in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            bolt(o, (s * x, y + dy * (r + 0.2), z + dz * (r + 0.2)), (0, dy, dz), 0.18, "Detail")
    drum(k, ring_, P(6.55), P(7.55), r * 0.8, 14, 0.14)
    drum(k, "Hardware", P(7.45), P(7.75), r * 0.56, 10, 0.08)
    drum(k, cap, P(7.65), P(8.0), r * 0.36, 6, 0.1)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        bolt(o, (s * 7.55, y + math.cos(a) * r * 0.67, z + math.sin(a) * r * 0.67), (s, 0, 0), 0.17, "Detail")


def underside(k, o, plates, trim):
    """Feet of armor, ribs and bolts under the foot: seen when the part hangs from a side."""
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        u, w = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.loft(trim if i % 2 else plates, FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((2.9, -0.7), (6.6, -1.7), (6.6, 1.7), (2.9, 0.7))] for z in (-10.0, -9.8)])
        b = TAU * i / 8
        v, q = V((math.cos(b), math.sin(b), 0)), V((-math.sin(b), math.cos(b), 0))
        k.loft("Detail", FLAT, [[tuple(v * d + q * e + V((0, 0, z))) for d, e in ((2.6, -0.25), (6.9, -0.3), (6.9, 0.3), (2.6, 0.25))] for z in (-10.0, -9.78)])
        for d in (3.7, 5.8):
            bolt(o, u * d + V((0, 0, -9.78)), (0, 0, -1), 0.14, "Hardware")
    drum(k, "Detail", (0, 0, -10), (0, 0, -9.8), 2.2, 12, 0.05)


def cheek(k, o, outline, pivot, plates, edge, x0=5.35, x1=6.15):
    """A side plate of the cradle with a raised rim, a lit slot, a vent, a brace and a foot."""
    mid_z = (FLOOR + pivot.z) / 2
    for s in (1, -1):
        plate(k, plates, outline, s * x0, s * x1, 0.18)
        rim(k, edge, outline, s * x0, s * x1, 0.55, 0.34)
        block(k, "Hardware", s * x1 - s * 0.1, s * (x1 + 0.42), -1.9, 1.9, -7.6, -5.9, 0.2)
        block(k, "Glow", s * (x1 + 0.35), s * (x1 + 0.6), -1.5, 1.5, -7.0, -6.5)
        for y in (-1.0, 0.0, 1.0):
            block(k, edge, s * (x1 + 0.35), s * (x1 + 0.72), y - 0.14, y + 0.14, -7.45, -6.05)
        for i in range(3):
            block(k, "Hardware", s * (x1 - 0.05), s * (x1 + 0.3), pivot.y - 0.9 + i * 0.1, pivot.y + 0.9 - i * 0.1, mid_z - 0.6 - i * 0.55, mid_z - 0.3 - i * 0.55)
        for y in (-3.3, 3.3):
            block(k, "Detail", s * (x0 - 0.5), s * (x1 + 0.45), y - 0.9, y + 0.9, FLOOR - 0.1, FLOOR + 0.7, 0.2)
            for u in (x0 - 0.15, x1 + 0.1):
                bolt(o, (s * u, y, FLOOR + 0.7), (0, 0, 1), 0.2)
        for y, z in outline:
            bolt(o, (s * (x1 + 0.3), y * 0.84, z + (mid_z - z) * 0.16), (s, 0, 0), 0.2)
    # A tie between the two plates, low at the back.
    drum(k, "Detail", (-x0 - 0.1, -3.2, -7.2), (x0 + 0.1, -3.2, -7.2), 0.42, 8, 0.1)
    for x in (-3.2, 0, 3.2):
        drum(k, "Accent", (x - 0.25, -3.2, -7.2), (x + 0.25, -3.2, -7.2), 0.62, 8, 0.1)


def lining(k, o, pts, brace, boss, x0=5.35):
    """The inner face of both cheeks: an inset dark panel in a frame, with a cross brace over it. pts are its four (y, z) corners."""
    mid = (sum(y for y, _ in pts) / 4, sum(z for _, z in pts) / 4)
    for s in (1, -1):
        plate(k, "Hardware", pts, s * (x0 + 0.05), s * (x0 - 0.3), 0.1)
        rim(k, brace, pts, s * x0, s * (x0 - 0.3), 0.42, 0.34)
        x = s * (x0 - 0.46)
        ends = [(y + (mid[0] - y) * 0.1, z + (mid[1] - z) * 0.1) for y, z in pts]
        for a, b in ((0, 2), (1, 3)):
            bar(k, brace, (x, *ends[a]), (x, *ends[b]), 0.34, 4)
        drum(k, boss, (s * (x0 - 0.2), *mid), (s * (x0 - 0.98), *mid), 0.85, 8, 0.15)
        for y, z in ends:
            bolt(o, (s * (x0 - 0.62), y, z), (-s, 0, 0), 0.22)


def chunk(k, o, y, a, r, size, dice, plates, mark):
    """A broken piece of armor that circles the pipe, with light on its broken side. Drawn in the space of the pipe."""
    e, t = across(math.radians(a))
    f = face(e * r + yv(y), Y, t, e)
    base = [(-1.3, -0.2), (-0.55, -0.9), (0.5, -0.6), (1.4, -0.05), (0.55, 0.75), (-0.25, 0.45), (-0.9, 0.8)]
    shape = [(x * size + dice.uniform(-0.12, 0.12), z * size + dice.uniform(-0.1, 0.1)) for x, z in base]
    k.loft("Glow", f, [[(x * m, z * m, h) for x, z in shape] for h, m in ((-0.4, 0.75), (0.02, 1.08))])
    k.loft(plates, f, [[(x * m, z * m, h) for x, z in shape] for h, m in ((0.0, 1.0), (0.45, 1.0), (0.72, 0.72))])
    k.loft(mark, f, [[(x, z, h) for x, z in ((-0.6 * size, 0), (0, -0.3 * size), (0.55 * size, 0), (0, 0.3 * size))] for h in (0.65, 0.95)])
    bolt(o, f @ V((-0.7 * size, 0.3 * size, 0.6)), e, 0.14, "Detail")


# ---------------------------------------------------------------- Hailfire


def intake(k, o):
    """A round intake on the ground: a floor of light under curved vanes, inside a ring of armor."""
    drum(k, "Hardware", (0, 0, -9.82), (0, 0, -9.25), 7.2, 24, 0.2)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -8.95), 5.7, 24, 0.04)
    n = 10
    for i in range(n):
        a0, a1 = TAU * (i + 0.05) / n, TAU * (i + 0.95) / n
        turns = [a0, (a0 + a1) / 2, a1]
        outline = [(math.cos(a) * 7.65, math.sin(a) * 7.65) for a in turns] + [(math.cos(a) * 5.55, math.sin(a) * 5.55) for a in turns[::-1]]
        k.slab("Primary", Matrix.Translation((0, 0, -9.35)), outline, 1.25, 0.22)
        m = (a0 + a1) / 2
        u, w = V((math.cos(m), math.sin(m), 0)), V((-math.sin(m), math.cos(m), 0))
        k.loft("Secondary" if i % 2 else "Accent", FLAT, [[tuple(u * d + w * e + V((0, 0, z))) for d, e in ((5.95, -0.75), (7.15, -1.05), (7.15, 1.05), (5.95, 0.75))] for z in (-8.2, -7.85)])
        for e in (-0.5, 0.5):
            bolt(o, u * 6.6 + w * e + V((0, 0, -7.85)), (0, 0, 1), 0.2, "Hardware")
        # A clamp over every gap between two segments.
        v = V((math.cos(TAU * i / n), math.sin(TAU * i / n), 0))
        q = V((-v.y, v.x, 0))
        k.loft("Hardware", FLAT, [[tuple(v * d + q * e + V((0, 0, z))) for d, e in ((5.4, -0.35), (7.75, -0.45), (7.75, 0.45), (5.4, 0.35))] for z in (-8.7, -7.95)])
        bolt(o, v * 7.2 + V((0, 0, -7.95)), (0, 0, 1), 0.2, "Detail")
    # The vanes: swept blades from the hub to the ring.
    for i in range(14):
        a = TAU * i / 14
        pts = [(1.9, 0.0), (3.6, 0.22), (5.65, 0.6)]
        rings = []
        for r, turn in pts:
            b = a + turn
            u, w = V((math.cos(b), math.sin(b), 0)), V((-math.sin(b), math.cos(b), 0))
            half = 0.16 + r * 0.03
            rings.append([tuple(u * r + w * e + V((0, 0, z))) for e, z in ((-half, -9.0), (half, -9.0), (half * 0.4, -8.3), (-half, -8.45))])
        k.loft("Detail", FLAT, rings)
    drum(k, "Hardware", (0, 0, -9.0), (0, 0, -8.0), 2.2, 14, 0.2)
    drum(k, "Secondary", (0, 0, -8.05), (0, 0, -7.4), 1.65, 14, 0.2)
    drum(k, "Glow", (0, 0, -7.45), (0, 0, -7.15), 1.2, 12, 0.05)
    drum(k, "Accent", (0, 0, -7.2), (0, 0, -6.7), 0.75, 8, 0.2)
    ring_of(o, (0, 0, -7.4), (0, 0, 1), 1.45, 8, 0.13, "Hardware")


def fins(k, o):
    """Five broad fins that twist around the pipe like a storm."""
    y0, y1 = -9.1, -1.5
    for i in range(5):
        a0 = TAU * i / 5 + 0.25

        def point(t, r, off=0.0):
            a = a0 + math.radians(125) * t + off / r
            return (math.cos(a) * r, y0 + (y1 - y0) * t, math.sin(a) * r)

        ts = [j / 8 for j in range(9)]
        outer = [3.35 + 2.0 * math.sin(math.pi * min(1, t * 0.9 + 0.04)) ** 0.8 for t in ts]
        k.loft("Primary", FLAT, [[point(t, 2.85, -0.34), point(t, 2.85, 0.34), point(t, R, 0.2), point(t, R, -0.2)] for t, R in zip(ts, outer)])
        # A second layer on the face of the fin and a white edge around its crest.
        for s in (-1, 1):
            rings = [[point(t, 3.45, s * 0.14), point(t, 3.45, s * 0.52), point(t, R - 0.55, s * 0.45), point(t, R - 0.55, s * 0.1)] for t, R in zip(ts[2:7], outer[2:7])]
            k.loft("Hardware", FLAT, [r if s > 0 else r[::-1] for r in rings])
        pipe(k, "Secondary", [point(t, R) for t, R in zip(ts, outer)], 0.34, 5, 1)
        for j in (3, 5):
            for s in (-1, 1):
                p = V(point(ts[j], (3.45 + outer[j] - 0.55) / 2, s * 0.5))
                way = V(point(ts[j], (3.45 + outer[j] - 0.55) / 2, s * 1.5)) - p
                bolt(o, p, way, 0.2)
        # A gold hook at the upper end, and a lit stud at the lower one.
        k.loft("Accent", FLAT, [[point(t, R - 0.5, -0.36), point(t, R - 0.5, 0.36), point(t, R + 0.42, 0.26), point(t, R + 0.42, -0.26)] for t, R in zip(ts[6:8], outer[6:8])])


def pipe_(k, o):
    with leaning(k, o):
        barrel(k, -14.6, 2.65, 2.15)
        mouth(k, o, 2.65, 2.15, 3.2, "Secondary")
        collar(k, "Accent", -2.05, -1.45, 2.5, 3.45, 14)
        # Light through the gaps of the armor on the pipe, held down by black ribs.
        collar(k, "Glow", -9.3, -2.0, 2.45, 2.82, 14, 0.04)
        for i in range(7):
            e, t = across(TAU * i / 7)
            k.loft("Hardware", FLAT, [[tuple(e * r + t * w + yv(y)) for r, w in ((2.6, -0.78), (3.02, -0.58), (3.02, 0.58), (2.6, 0.78))] for y in (-9.3, -2.0)])
            for y in (-8.3, -5.9, -3.2):
                bolt(o, e * 3.02 + yv(y), e, 0.2, "Detail")
        for y in (-7.4, -4.4):
            collar(k, "Hardware", y - 0.28, y + 0.28, 2.5, 3.15, 14, 0.08)
        collar(k, "Primary", -9.6, -8.6, 2.5, 3.45, 14, 0.2)
        # The yoke that turns in the two bearings.
        collar(k, "Hardware", -11.6, -9.5, 2.5, 3.3, 14, 0.2)
        collar(k, "Accent", -10.85, -10.25, 3.1, 3.55, 14, 0.1)
        ring_of(o, (0, -9.6, 0), (0, 1, 0), 3.0, 12, 0.16, "Detail")
        # The breech: a fat drum with cooling ribs, clamps and two hatches.
        drum(k, "Primary", (0, -14.5, 0), (0, -11.5, 0), 3.3, 14, 0.4)
        for y in (-13.7, -12.3):
            collar(k, "Hardware", y - 0.2, y + 0.2, 3.1, 3.52, 14, 0.06)
        collar(k, "Glow", -13.15, -12.85, 3.1, 3.42, 14, 0.03)
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            e, t = across(a)
            k.slab("Secondary", face(e * 3.28 + yv(-13.0), t, Y, e), box(-0.5, -1.2, 0.5, 1.2, 0.25), 0.36, 0.1)
            for y in (-13.85, -12.15):
                bolt(o, e * 3.62 + yv(y), e, 0.18, "Hardware")
        drum(k, "Secondary", (0, -15.35, 0), (0, -14.4, 0), 2.5, 12, 0.3)
        drum(k, "Accent", (0, -15.8, 0), (0, -15.3, 0), 1.2, 8, 0.15)
        ring_of(o, (0, -15.35, 0), (0, -1, 0), 1.9, 8, 0.18, "Hardware")


def cradle(k, o):
    pivot = at(-10.55)
    for s in (1, -1):
        bearing(k, o, s, pivot.y, pivot.z, 2.35, 3.0)
    cheek(k, o, [(-4.6, -8.6), (4.6, -8.6), (3.9, -6.4), (2.3, -1.0), (1.6, 0.4), (-0.9, 0.4), (-1.7, -1.0), (-3.9, -6.4)], pivot, "Primary", "Secondary")
    lining(k, o, [(-3.5, -7.7), (3.5, -7.7), (2.0, -2.9), (-2.3, -2.9)], "Secondary", "Accent")
    for s in (1, -1):
        # Two fat hoses take the light from the intake up to the breech, and a ram holds the pipe from the front.
        hose(k, o, [(s * 3.7, 3.9, -8.4), (s * 4.0, 4.3, -5.6), (s * 3.5, 2.6, -4.2), at(-11.7, -3.1, s * 1.7)], 0.55, "Detail", 2.2)
        drum(k, "Accent", (s * 3.7, 3.9, -9.0), (s * 3.7, 3.9, -7.7), 1.1, 10)
        ram(k, o, (s * 1.6, -5.2, -7.9), at(-12.6, 3.45, s * 1.6), 0.62, foot=False)
    drum(k, "Hardware", (0, 0, -8.2), at(-15.0), 1.3, 12, 0.2)
    for t in (0.3, 0.62):
        a, b = V((0, 0, -8.2)), at(-15.0)
        d = (b - a).normalized()
        drum(k, "Glow" if t > 0.5 else "Accent", a.lerp(b, t) - d * 0.25, a.lerp(b, t) + d * 0.25, 1.65, 12, 0.08)


def hail(k, o):
    dice = random.Random(9)
    with leaning(k, o):
        for y, a, r, size in (
            (-0.9, 12, 5.5, 0.85), (-3.4, 80, 6.3, 0.95), (-1.6, 150, 5.6, 1.0), (-4.6, 205, 6.4, 0.85),
            (-2.6, 262, 5.4, 0.9), (-6.6, 322, 6.3, 1.0), (-7.6, 128, 6.2, 0.75), (-8.2, 30, 6.1, 0.7),
        ):
            chunk(k, o, y, a, r, size, dice, "Secondary" if a % 4 else "Primary", "Primary" if a % 4 else "Accent")


def build():
    b, k, o = made("CataclysmMortar", PAINTS)
    intake(k, o)
    underside(k, o, "Primary", "Secondary")
    pipe_(k, o)
    with leaning(k, o):
        fins(k, o)
    cradle(k, o)
    hail(k, o)
    return b
