"""Stormline: a railgun whose two long rails bow out like a tuning fork, fed by four capacitor cells and an open storm turbine.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#167f8a",
    "Secondary": "#ece6d6",
    "Accent": "#f2811d",
    "Gold": "#ffc23c",
    "Red": "#e0431c",
    "Hardware": "#181a21",
    "Detail": "#b4bac4",
    "Copper": "#d8854a",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold", "Red"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Copper"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#4fc4e0"
PLAIN = 9000

# The rails: how far their inner and outer edge are from the axis along the gun. The fork bows out in the middle.
LINE = [(-4.5, 0.6, 3.1), (3.0, 0.55, 2.7), (8.0, 1.0, 4.4), (12.5, 1.15, 4.7), (17.0, 1.0, 4.0), (20.5, 0.8, 2.85), (23.8, 0.55, 1.55)]


def rail_at(y):
    """The inner edge, the outer edge and how thick the rail is there."""
    for (y0, a0, b0), (y1, a1, b1) in zip(LINE, LINE[1:]):
        if y <= y1:
            t = max(0, (y - y0) / (y1 - y0))
            a, b = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
            return a, b, b - a
    a, b = LINE[-1][1:]
    return a, b, b - a


def V(*a):
    return Vector(a)


def along_y(y=0):
    """A frame whose third axis runs along the gun."""
    return frame((0, y, 0), X, (0, 0, -1))


def on_side(x, y, z, s):
    """A plane on a flank that looks outwards."""
    return frame((x, y, z), (0, s, 0), (0, 0, 1))


def rail(p, small, s):
    """One rail in layers: a copper-toothed conductor at the gap, a dark coil pack with light in it, and broken teal armor outside."""

    def bar(q, ch, y0, y1, wide, lo, hi, x=0.0, section=SQUARE):
        """A bar along the rail, between two shares of its thickness (0 at the gap, 1 outside)."""
        ys = [y0 + (y1 - y0) * i / 5 for i in range(6)]
        pts, sizes = [], []
        for y in ys:
            a, _, t = rail_at(y)
            pts.append((x, y, s * (a + t * (lo + hi) / 2)))
            sizes.append((wide * min(1, 0.4 + t * 0.25), t * (hi - lo) / 2))
        shell(q, ch, pts, sizes, V(0, 0, s), 0, 1, V(1, 0, 0), section)

    bar(p, "Hardware", -4.5, 23.3, 0.95, 0.04, 0.27)
    bar(p, "Glow", 2.6, 22.2, 0.55, 0.25, 0.45)
    bar(p, "Hardware", -3.0, 21.5, 0.55, 0.3, 0.66)
    # Copper teeth toward the gap.
    y = 3.2
    while y < 22.2:
        a = rail_at(y)[0]
        for x in (-0.55, 0.55):
            p.slab("Copper", frame((x - 0.17, y - 0.32, s * (a + 0.22) - 0.18), X, Y), box(0, 0, 0.34, 0.64, 0.08), 0.36, 0.05)
        y += 1.2
    # The coil pack: dark windings and copper rings between the conductor and the armor, open to both flanks.
    y = 3.6
    while y < 21.0:
        a, _, t = rail_at(y)
        wide = min(1.12, 0.45 + t * 0.26)
        for x in (-1, 1):
            p.slab("Detail" if int(y) % 3 else "Copper", frame((x * wide * 0.62 - 0.2, y - 0.24, s * (a + t * 0.46) - t * 0.19), X, Y), box(0, 0, 0.4, 0.48, 0.1), t * 0.38, 0.06)
        y += 1.0
    for x in (-1, 1):
        pts = [(x * min(1.2, 0.5 + rail_at(y)[2] * 0.27), y, s * (rail_at(y)[0] + rail_at(y)[2] * 0.42)) for y in (1.5, 5.5, 9.5, 13.5, 17.5, 21.5)]
        pipe(p, "Gold", pts, 0.16, 8, 4)
    # The armor outside, in heavy pieces with jagged ends and light in the cracks.
    for i, (y0, y1) in enumerate(((2.8, 7.3), (8.1, 12.8), (13.6, 17.0), (17.7, 20.9))):
        bar(p, "Primary", y0, y1, 1.45, 0.58, 0.9, 0, KEEL)
        bar(p, "Primary", y0 + 0.4, y1 - 1.0, 0.85, 0.82, 1.02, 0, KEEL)
        bar(p, "Gold", y0 + 1.0, y1 - 1.5, 0.15, 0.98, 1.08)
        ym = (y0 + y1) / 2
        a, b, t = rail_at(ym)
        wide = 1.45 * min(1, 0.4 + t * 0.25)
        for x in (-1, 1):
            # A side cheek that reaches down over the coil pack, with a bolt at each end.
            cheek = [(y0 + 0.5, s * (a + t * 0.64)), (ym - 0.3, s * (a + t * 0.34)), (ym + 0.5, s * (a + t * 0.4)), (y1 - 0.6, s * (a + t * 0.66))]
            cheek += [(y1 - 0.6, s * (a + t * 0.78)), (y0 + 0.5, s * (a + t * 0.76))]
            if s < 0:
                cheek = cheek[::-1]
            p.slab("Primary", frame((x * wide * 0.82 - 0.17, 0, 0), (0, 1, 0), (0, 0, 1)), cheek, 0.34, 0.08)
            for y in (y0 + 1.0, y1 - 1.0):
                small.bolt(on_side(x * (wide * 0.82 + 0.16), y, s * (rail_at(y)[0] + rail_at(y)[2] * 0.69), x), 0, 0, 0, 0.19)
            a1, _, t1 = rail_at(y1)
            tooth = [(y1 - 0.5, s * (a1 + t1 * 0.6)), (y1 + 0.6, s * (a1 + t1 * 0.72)), (y1 - 0.4, s * (a1 + t1 * 0.92))]
            if s < 0:
                tooth = tooth[::-1]
            p.slab("Primary", frame((x * wide * 0.55 - 0.16, 0, 0), (0, 1, 0), (0, 0, 1)), tooth, 0.32, 0.08)
        if i in (0, 2):
            z = rail_at(y0 + 0.6)[1]
            z2 = min(4.9, rail_at(y0 + 2.6)[1] + 0.1)
            fin = [(y0 + 3.0, s * z2), (y0 + 1.0, s * min(4.9, z + 1.0)), (y0 - 0.5, s * min(4.9, z + 0.85)), (y0 + 0.4, s * (z - 0.35))]
            if s < 0:
                fin = fin[::-1]
            p.slab("Accent", frame((-0.22, 0, 0), (0, 1, 0), (0, 0, 1)), fin, 0.44, 0.1)
    # The tip: a hooked prong with a gold collar and a point of light toward the gap.
    p.horn("Primary", [(0, 20.6, s * 2.5), (0, 22.3, s * 1.75), (0, 23.95, s * 0.85)], [0.75, 0.55, 0.08], 6, 0.8, (1, 0, 0))
    a, b, t = rail_at(21.5)
    for x in (-1, 1):
        p.slab("Gold", on_side(x * 0.62, 21.4, s * (a + t * 0.45), x), box(-0.55, -t * 0.4, 0.55, t * 0.4, 0.25), 0.38, 0.1)
        small.bolt(on_side(x * 1.0, 21.4, s * (a + t * 0.45), x), 0, 0, 0, 0.22)
    spun(p, "Glow", (0, 22.7, s * 0.95), (0, 22.7, s * 0.35), [(0, 0.28), (0.6, 0.2), (1, 0.04)], 10)


def block(q, ch, x0, x1, y0, y1, z0, z1, c=0.08):
    """A closed box with small chamfers on its upright edges: clean and low, for the nodes that the far model keeps."""
    o = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    if not c:
        o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    q.loft(ch, FLAT, [[(x, y, z) for x, y in o] for z in (z0, z1)])


def dial(q, f, r):
    """The kit's gauge with a deeper bezel, so that its floor doesn't lie in the plane of the dial."""
    o, n = f @ Vector((0, 0, 0)), (f.to_3x3() @ Vector(Z)).normalized()
    spun(q, "Gold", o - n * 0.2, o + n * r * 0.55, [(0, r), (0.5, r * 1.08), (0.85, r * 1.08), (1, r * 0.94), (0.99, r * 0.84), (0.72, r * 0.82)], 28)
    spun(q, "Secondary", o, o + n * r * 0.42, [(0, r * 0.84), (1, r * 0.84)], 28)
    for i in range(9):
        a = -0.7 + (math.pi + 1.4) * i / 8
        m = f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * 0.66, 0, r * 0.40))
        q.slab("Hardware", m, box(-r * 0.11, -r * 0.03, r * 0.11, r * 0.03), r * 0.05, 0.005)
    needle = [(-r * 0.2, -r * 0.06), (r * 0.62, -r * 0.015), (r * 0.62, r * 0.015), (-r * 0.2, r * 0.06)]
    q.slab("Red", f @ Matrix.Rotation(0.7, 4, "Z") @ Matrix.Translation((0, 0, r * 0.44)), needle, r * 0.05, 0.005)
    spun(q, "Hardware", o + n * r * 0.42, o + n * r * 0.56, [(0, r * 0.12), (1, r * 0.1)], 10)


def clamp(q, small, y, big):
    """A clamp that holds both rails as one closed frame: a post on each flank, a bar over the top and under the bottom that both
    posts carry, and a tie through each rail."""
    a, b, t = rail_at(y)
    wide = min(1.45, 0.55 + t * 0.3)
    top = min(4.55, b + 0.05)
    half = 0.36 * big
    for x in (-1, 1):
        block(q, "Hardware", *sorted((x * (wide - 0.05), x * (wide + 0.45))), y - half, y + half, -top, top, 0.12)
        block(q, "Detail", *sorted((x * (wide - 0.12), x * (wide + 0.54))), y - half - 0.1, y + half + 0.1, -0.45, 0.45, 0)
    for s in (1, -1):
        block(q, "Hardware", -wide - 0.55, wide + 0.55, y - half - 0.06, y + half + 0.06, *sorted((s * (top - 0.2), s * (top + 0.3))), 0.14)
        block(q, "Primary", -wide + 0.1, wide - 0.1, y - half - 0.14, y + half + 0.14, *sorted((s * (top + 0.14), s * (top + 0.44))), 0.14)
        block(q, "Hardware", -wide, wide, y - 0.28, y + 0.28, *sorted((s * (a + t * 0.36), s * (a + t * 0.66))), 0)
        for x in (-1, 1):
            z = s * (a + t * 0.56)
            spun(q, "Gold", (x * (wide + 0.4), y, z), (x * (wide + 0.82), y, z), [(0, 0.46), (0.6, 0.44), (1, 0.26)], 6)
            small.bolt(on_side(x * (wide + 0.46), y, s * (a + t * 0.1), x), 0, 0, 0, 0.17)


def shoe(q, small, s):
    """The rail armor runs on over the hub, back to its middle: the same teal plates and gold line on a black bed."""

    def bar(ch, pts, sizes, section=None):
        """(y, z) stations with a half width and a half thickness each, as a clean six-sided bar."""
        rings = []
        for (y, z), (w, h) in zip(pts, sizes):
            ring_ = [(-w, -h), (w, -h), (w, h * 0.3), (w * 0.55, h), (-w * 0.55, h), (-w, h * 0.3)]
            rings.append([(x, y, s * (z + v)) for x, v in (ring_ if s > 0 else ring_[::-1])])
        q.loft(ch, FLAT, rings)

    bar("Hardware", [(-0.6, 3.6), (1.2, 3.6), (3.6, 2.3)], [(1.0, 0.3), (1.0, 0.3), (0.8, 0.3)])
    bar("Primary", [(-0.5, 4.1), (1.3, 4.05), (3.4, 2.85)], [(1.45, 0.42), (1.45, 0.45), (1.2, 0.4)])
    bar("Primary", [(-0.1, 4.45), (1.3, 4.45), (2.6, 3.85)], [(0.8, 0.22), (0.85, 0.25), (0.7, 0.22)])
    bar("Gold", [(0.3, 4.72), (1.3, 4.72), (2.3, 4.25)], [(0.18, 0.16), (0.18, 0.16), (0.18, 0.16)])
    block(q, "Gold", -1.6, 1.6, -0.8, -0.3, *sorted((s * 3.4, s * 4.64)), 0)
    for x in (-1, 1):
        for y, z in ((0.3, 4.0), (1.9, 3.75)):
            small.bolt(on_side(x * 1.45, y, s * z, x), 0, 0, 0, 0.18)


def emitter(p):
    """The core of light at the root of the fork, half hidden in two jaws."""
    spun(p, "Glow", yv(3.0), yv(6.4), [(0, 0.5), (0.3, 1.0), (0.6, 0.95), (1, 0.2)], 20)
    spun(p, "Hardware", yv(2.6), yv(3.6), [(0, 1.3), (0.7, 1.2), (1, 0.9)], 20)
    for i in range(4):
        e, t = across(TAU * i / 4)
        p.horn("Gold", [e * 1.1 + yv(3.0), e * 1.35 + yv(5.0), e * 0.45 + yv(6.9)], [0.3, 0.26, 0.06], 6)


def blade(q, ch, pts, widths, thick, wides):
    """A flat blade with a clean rectangular section."""
    rings = []
    for i, c in enumerate(pts):
        along_ = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = wides[i] - along_ * wides[i].dot(along_)
        u.normalize()
        v = along_.cross(u)
        rings.append([tuple(c + u * a * widths[i] / 2 + v * b * thick / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    q.loft(ch, FLAT, rings)


def turbine(p, small, low):
    """The open turbine: two broken hoops, twisted blades around a core of light, and stays."""
    for y in (-21.5, -15.9):
        arc(p, "Hardware", along_y(), 3.55, 4.1, 0, TAU, y - 0.5, y + 0.5, 0.14, 40)
        arc(p, "Glow", along_y(), 4.02, 4.28, 0, TAU, y - 0.22, y + 0.22, 0.05, 40)
        for i in range(6):
            a = TAU * i / 6 + (0.1 if y < -18 else 0.45)
            arc(p, "Primary", along_y(), 4.02, 4.95, a, a + TAU / 6 - 0.17, y - 0.72, y + 0.72, 0.2, 6)
            arc(p, "Gold", along_y(), 4.86, 5.02, a + 0.08, a + TAU / 6 - 0.25, y - 0.2, y + 0.2, 0.07, 5)
            # The frame's angle runs the other way round from the world's.
            for q in (0.16, TAU / 6 - 0.33):
                t = -(a + q)
                e, w = across(t)
                small.bolt(face(e * 4.6 + yv(y + 0.7), w, Y, e), 0, 0, 0, 0.15)
        arc(p, "Accent", along_y(), 3.32, 3.6, 0, TAU, y - 0.3, y + 0.3, 0.1, 32)
    for i in range(11):
        e, t = across(TAU * i / 11)
        pts = [e * 1.3 + t * -0.45 + yv(-20.2), e * 2.6 + yv(-18.7), e * 3.9 + t * 0.55 + yv(-17.1)]
        blade(low, "Secondary", pts, [1.15, 1.45, 1.0], 0.34, [t * 0.8 + yv(0.65), t * 0.55 + yv(0.85), t * 0.35 + yv(1.0)])
        blade(low, "Accent", [e * 1.6 + t * -0.15 + yv(-20.6), e * 3.65 + t * 0.2 + yv(-21.2)], [0.6, 0.6], 0.34, [t * 0.7 + yv(0.7)] * 2)
    # The core of light in a cage, and the two hubs that hold it.
    spun(p, "Glow", yv(-20.3), yv(-16.2), [(0, 1.0), (0.15, 1.35), (0.5, 1.5), (0.85, 1.35), (1, 1.0)], 24)
    for i in range(6):
        e, t = across(TAU * (i + 0.5) / 6)
        p.horn("Hardware", [e * 1.25 + yv(-20.5), e * 1.72 + yv(-18.3), e * 1.25 + yv(-16.0)], [0.2, 0.24, 0.2], 6)
    spun(p, "Gold", yv(-18.95), yv(-18.45), [(0, 1.5), (0.3, 1.82), (0.7, 1.82), (1, 1.5)], 24)
    for y0, y1 in ((-22.0, -20.6), (-17.0, -14.2)):
        spun(p, "Hardware", yv(y0), yv(y1), [(0, 1.3), (0.15, 1.75), (0.85, 1.75), (1, 1.4)], 24)
        spun(p, "Detail", yv(y0 + 0.5), yv(y0 + 0.9), [(0, 1.8), (0.5, 1.95), (1, 1.8)], 24)
    # Stays between the hoops, with a piston beside each.
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        e, t = across(a)
        pts = [e * 4.45 + yv(-21.2), e * 4.65 + yv(-18.7), e * 4.45 + yv(-16.2)]
        shell(p, "Primary", pts, [(0.42, 0.3), (0.55, 0.36), (0.42, 0.3)], e, 0, 1, t, KEEL)
        p.piston(e * 3.9 + t * 0.85 + yv(-21.2), e * 3.9 + t * 0.85 + yv(-16.2), 0.22)
        small.bolt(face(e * 4.95 + yv(-18.7), t, Y, e), 0, 0, 0, 0.2)
    # Behind the turbine: the exhaust cone with its own light and vanes.
    spun(p, "Secondary", yv(-23.1), yv(-21.6), [(0, 1.35), (0.15, 1.9), (0.7, 2.15), (1, 1.7)], 28)
    spun(p, "Gold", yv(-22.5), yv(-22.15), [(0, 2.0), (0.5, 2.3), (1, 2.05)], 28)
    spun(p, "Hardware", yv(-23.9), yv(-22.9), [(0, 1.3), (0.2, 1.65), (0.8, 1.55), (1, 1.2)], 28)
    spun(p, "Glow", yv(-23.98), yv(-23.6), [(0, 0.95), (1, 0.95)], 20)
    spun(p, "Detail", yv(-24.0), yv(-23.5), [(0, 0.2), (0.5, 0.5), (1, 0.5)], 10)
    for i in range(8):
        e, t = across(TAU * (i + 0.5) / 8)
        blade(low, "Accent", [e * 1.9 + yv(-22.0), e * 2.7 + yv(-22.9), e * 3.2 + yv(-23.8)], [0.6, 0.6, 0.6], 0.34, [t] * 3)


def cells(p, small, body):
    """Four capacitor cells around a ribbed spine, with plates between them."""
    spun(p, "Hardware", yv(-15.0), yv(-3.5), [(0, 1.4), (1, 1.4)], 20)
    for y in (-13.6, -11.6, -9.6, -7.6, -5.6):
        spun(p, "Detail", yv(y - 0.2), yv(y + 0.2), [(0, 1.45), (0.5, 1.75), (1, 1.45)], 20)
    for i in range(4):
        e, t = across(TAU * i / 4 + math.pi / 4)
        c = e * 2.95
        for y0 in (-12.9, -7.8):
            spun(body, "Secondary", c + yv(y0), c + yv(y0 + 2.5), [(0, 1.05), (0.12, 1.18), (0.34, 1.18), (0.45, 0.94), (0.56, 1.18), (0.88, 1.18), (1, 1.05)], 12)
        spun(p, "Glow", c + yv(-10.6), c + yv(-7.6), [(0, 0.92), (1, 0.92)], 20)
        for k in range(4):
            u, v = across(TAU * (k + 0.5) / 4)
            p.horn("Hardware", [c + u * 1.05 + yv(-10.5), c + u * 1.05 + yv(-7.7)], [0.15, 0.15], 6)
        spun(p, "Gold", c + yv(-9.35), c + yv(-8.85), [(0, 1.02), (0.3, 1.2), (0.7, 1.2), (1, 1.02)], 20)
        for y0, y1 in ((-13.6, -12.75), (-5.45, -4.1)):
            spun(p, "Hardware", c + yv(y0), c + yv(y1), [(0, 0.8), (0.18, 1.3), (0.8, 1.3), (1, 0.9)], 16)
            spun(p, "Gold", c + yv((y0 + y1) / 2 - 0.16), c + yv((y0 + y1) / 2 + 0.16), [(0, 1.3), (0.5, 1.42), (1, 1.3)], 16)
        spun(p, "Detail", c + yv(-4.2), c + yv(-3.5), [(0, 0.55), (0.6, 0.55), (1, 0.3)], 10)
        braid(p, [c + yv(-3.8), c * 1.12 + yv(-2.6), e * 2.9 + yv(-1.6), e * 1.8 + yv(-0.8)], 0.24, "Gold", "Hardware")
        for y in (-12.2, -6.0):
            p.horn("Hardware", [e * 1.3 + yv(y), e * 2.5 + yv(y)], [0.42, 0.42], 6)
    for a in (math.pi / 2, -math.pi / 2, 0, math.pi):
        e, t = across(a)
        top = abs(e.z) > 0.5
        far = 2.9 if top else 3.1
        # A plate in two broken halves, with light in the crack between them.
        for y0, y1 in ((-13.7, -9.6), (-8.8, -4.0)):
            pts = [e * (far - 0.35) + yv(y0), e * far + yv((y0 + y1) / 2), e * (far - 0.25) + yv(y1)]
            shell(p, "Primary", pts, [(0.9, 0.42), (1.15, 0.55), (0.95, 0.45)], e, 0, 1, t, GROOVE_)
            p.slab("Gold", face(e * (far + 0.14) + yv((y0 + y1) / 2), t, Y, e), [(-0.34, -1.35), (0.34, -1.35), (0.5, 0), (0.34, 1.35), (-0.34, 1.35), (-0.5, 0)], 0.34, 0.08)
            p.vent(face(e * (far + 0.42) + yv((y0 + y1) / 2), t, Y, e), 0.85, 1.8, 3, "Hardware")
            for y in (y0 + 0.5, y1 - 0.5):
                for q in (-0.62, 0.62):
                    small.bolt(face(e * (far + 0.34) + t * q + yv(y), t, Y, e), 0, 0, 0, 0.15)
            p.horn("Hardware", [e * 1.3 + yv((y0 + y1) / 2), e * (far - 0.2) + yv((y0 + y1) / 2)], [0.55, 0.45], 6)
        p.slab("Glow", face(e * (far - 0.55) + yv(-9.2), t, Y, e), [(-0.8, -0.75), (0.2, -0.35), (0.8, -0.75), (0.55, 0.75), (-0.1, 0.3), (-0.8, 0.75)], 0.35, 0.05)
    for s in (1, -1):
        # On both flanks a dial and a pipe.
        dial(small, face((s * 3.75, -9.2, 0), Y, Z, (s, 0, 0)), 0.72)
        path = pipe(p, "Copper", [(s * 2.6, -14.2, -1.1), (s * 3.4, -12.5, -1.15), (s * 3.4, -5.5, -1.15), (s * 2.9, -3.0, -1.4)], 0.22, 8, 4)
        # Dark clips that hold the cable to the breech.
        for y in (-12.3, -9.8, -7.3, -4.8):
            at = min(path, key=lambda c: abs(c.y - y))
            block(body, "Hardware", *sorted((s * 2.6, at.x + s * 0.4)), y - 0.36, y + 0.36, at.z - 0.42, at.z + 0.42, 0.1)
            small.bolt(on_side(at.x + s * 0.4, y, at.z, s), 0, 0, 0, 0.17)


def bearing(q, small, s):
    """The round black bearing on a flank: drum, ivory rim, orange cap and a steel nut, all clean for the far model."""
    out = lambda x: (s * x, 0, 0)
    spun(q, "Secondary", out(2.9), out(3.5), [(0, 2.45), (0.7, 2.5), (1, 2.25)], 16)
    spun(q, "Hardware", out(2.95), out(4.5), [(0, 2.0), (0.6, 2.05), (0.7, 1.7), (0.95, 1.7), (1, 1.5)], 16)
    spun(q, "Accent", out(4.4), out(4.8), [(0, 1.05), (0.7, 1.05), (1, 0.85)], 14)
    spun(q, "Detail", out(4.7), out(5.0), [(0, 0.5), (0.6, 0.5), (1, 0.34)], 6)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        small.bolt(on_side(s * 4.45, math.cos(a) * 1.38, math.sin(a) * 1.38, s), 0, 0, 0, 0.2)


def yoke(p, small, low):
    """The heart: the frame that holds both bearings, and the roots of the rails with their recoil springs."""
    for s in (1, -1):
        out = on_side(s * 2.0, 0, 0, s)
        shape = [(-2.8, -2.1), (-1.8, -3.45), (1.7, -3.45), (2.8, -2.0), (2.8, 2.0), (1.7, 3.45), (-1.8, 3.45), (-2.8, 2.1)]
        if s < 0:
            shape = [(-x, z) for x, z in shape][::-1]
        p.slab("Primary", out, shape, 1.0, 0.25)
        p.band("Gold", out, shape, 0.28, 0.62, 1.0, 0.16)
        for x, z in shape:
            small.bolt(out, x * 0.8, z * 0.8, 1.05, 0.2)
        bearing(low, small, s)
    for s in (1, -1):
        # Top and bottom: a bridge over the rail root with a slot of light.
        for y in (-1.9, 1.6):
            p.slab("Secondary", frame((-2.55, y - 0.6, s * 3.05 - 0.25), X, Y), box(0, 0, 5.1, 1.2, 0.35), 0.5, 0.15)
            for x in (-1.9, 1.9):
                small.bolt(frame((x, y, s * 3.3), X, (0, s, 0)), 0, 0, 0, 0.22)
        for x in (-1.75, 1.75):
            p.turned("Detail", (x, -2.8, s * 2.95), (x, 3.0, s * 2.95), [(0, 0.2), (0.03, 0.42), (0.4, 0.42), (0.43, 0.26), (1, 0.26)], 10)
        # The recoil spring behind the rail shoe, on the plates over the cells.
        spring(p, (0, -7.7, s * 4.15), (0, -1.5, s * 4.15), 0.56, 6, 0.25, "Detail", "Hardware")
        spun(p, "Accent", (0, -1.7, s * 4.15), (0, -0.7, s * 4.15), [(0, 0.78), (0.7, 0.72), (1, 0.4)], 8)
        spun(p, "Accent", (0, -8.4, s * 4.15), (0, -7.5, s * 4.15), [(0, 0.45), (0.4, 0.8), (1, 0.8)], 8)
        for y in (-7.2, -2.0):
            p.slab("Hardware", frame((-0.5, y - 0.3, s * 3.45 - 0.45), X, Y), box(0, 0, 1.0, 0.6, 0.15), 0.9, 0.1)


def prism(q, ch, place, outline, z0, z1):
    q.loft(ch, place, [[(x, y, z) for x, y in outline] for z in (z0, z1)])


def storm(p):
    """Broken pieces of armor that circle the gun in a spiral, with light on their broken side."""
    spots = [(-13.0, 90, 0.85), (-9.5, 2, 0.75), (-6.5, 268, 0.95), (3.2, 52, 0.95), (5.6, 140, 1.1), (10.0, 320, 1.25), (13.4, 128, 1.0), (15.6, 40, 1.15), (18.6, 222, 1.05), (10.6, 58, 0.8), (21.4, 120, 0.75), (7.2, 226, 0.95), (20.2, 318, 0.8)]
    dice = random.Random(9)
    for y, a, size in spots:
        a = math.radians(a)
        e, t = across(a)
        r = 4.4
        f = face(e * (r - 0.15) + yv(y), Y, t, e)
        shape = [(-1.35, -0.25), (-0.5, -0.85), (0.45, -0.55), (1.45, -0.1), (0.6, 0.7), (-0.2, 0.45), (-0.95, 0.75)]
        size *= 1.12
        shape = [(x * size + dice.uniform(-0.1, 0.1), z * size + dice.uniform(-0.08, 0.08)) for x, z in shape]
        if Vector((0, 1, 0)).cross(t).dot(e) < 0:
            shape = [(-x, z) for x, z in shape][::-1]
        prism(p, "Glow", f, [(x * 1.08, z * 1.08) for x, z in shape], -0.24, 0.08)
        p.slab("Primary", f, shape, 0.52, 0.14)
        mark = [(-0.7 * size, 0), (0, -0.34 * size), (0.6 * size, 0), (0, 0.34 * size)]
        prism(p, "Gold" if int(y) % 2 else "Secondary", f, mark, 0.4, 0.74)


GROOVE_ = [(-1, -0.4), (-0.85, 0.7), (-0.4, 0.9), (-0.16, 0.45), (0.16, 0.45), (0.4, 0.9), (0.85, 0.7), (1, -0.4)]


def build():
    b = Remake("CataclysmRailgun", (10, 48, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    for s in (1, -1):
        rail(p, small, s)
    clamps = b.node("keepclamps", soft=0)
    for y, big in ((7.7, 1.05), (13.2, 0.95), (17.35, 0.85)):
        clamp(clamps, small, y, big)
    for s in (1, -1):
        shoe(b.node(f"keepshoe{s + 1}", soft=0), small, s)
    yoke(p, small, b.node("keepyoke", soft=0))
    emitter(p)
    cells(p, small, b.node("keepcells", soft=0))
    turbine(p, small, b.node("keepturbine", soft=0))
    storm(b.node("keepstorm", soft=0))
    return b
