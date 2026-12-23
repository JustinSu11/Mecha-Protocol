"""StreetEmp, "Blackout". Street EMP, "Blackout". A street transformer: oil tank, radiators, brown glazed bushings to all sides, wrapped in neon sign tubes. Mech at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#14808a", Secondary="#0f5862", Accent="#6a2f16", Hardware="#131418", Detail="#b4b9c0", Copper="#d4773a", Red="#d22a20", Gold="#f4bc1c", Ivory="#ece6d6", Foam="#1d1c22")
UP = [f"neon{i}" for i in range(8)]
MESHES = {
    # the upper ring of neon lengths, with their end caps, circles the tank
    "Glow.HaloA": [(n, ("Glow",)) for n in UP],
    "Hardware.HaloA": [(n, ("Hardware", "Detail", "Foam", "Red")) for n in UP],
    "Primary": [("*", ("Primary", "Secondary", "Foam", "Detail", "Ivory", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#f4ecff"


def neon(point, _facing):
    """Pink and cyan by turns around the two rings, violet in the windows and on the bushings."""
    out = math.hypot(point.x, point.y)
    for j, z in enumerate((2.05, -1.55)):
        if abs(point.z - z) < 0.5 and out > 4.7:
            k = round(math.atan2(point.y, point.x) / (TAU / 8)) % 8
            return (0.1, 0.85, 1.0) if (k + j) % 2 else (1.0, 0.12, 0.6)
    s = 0.5 + 0.5 * noise.noise(point * 2.0)
    s = min(1, max(0, (s - 0.35) / 0.3))
    return (0.55 + 0.45 * s, 0.25 + 0.65 * s, 1.0)


SHADES = {"Glow": neon}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("StreetEmp", (14, 14, 14), PAINTS, MESHES); p = b.main; rr = random.Random(5)
    ZV = Vector((0, 0, 1))
    E = lambda a: Vector((math.cos(a), math.sin(a), 0))
    T_ = lambda a: Vector((-math.sin(a), math.cos(a), 0))
    def octo(a): return [(math.cos(TAU * (i + .5) / 8) * a / math.cos(math.pi / 8), math.sin(TAU * (i + .5) / 8) * a / math.cos(math.pi / 8)) for i in range(8)]
    XY = lambda z: frame((0, 0, z), X, Y)
    def prism(q, ch, z0, z1, a, c=.16): q.slab(ch, XY(z0), octo(a), z1 - z0, c, both=True)
    def FC(a, r, z): return face(E(a) * r + ZV * z, T_(a), ZV, E(a))  # on a face: x along it, y up, z out
    # ---- foot: a bolted plate and two skids
    prism(p, "Hardware", -7, -6.45, 5.7)
    for s in (-1, 1):
        p.slab("Secondary", XY(-6.5), box(-5.6, s * 2.6 - .7, 5.6, s * 2.6 + .7, .3), .45, .1)
        for x in (-4.9, -2.4, 2.4, 4.9): p.bolt(XY(-6.05), x, s * 2.6, 0, .24)
    for i in range(8): a = TAU * i / 8; p.bolt(XY(-6.45), math.cos(a) * 5.15, math.sin(a) * 5.15, 0, .22) if i % 4 else None
    # ---- the tank
    prism(p, "Hardware", -6.2, -5.4, 3.9)
    prism(p, "Primary", -5.5, 2.5, 3.55, .22)
    for z in (-5.25, 2.0): prism(p, "Secondary", z, z + .42, 3.72, .1)
    for i in range(8):  # welded corner seams with rivets
        a = TAU * (i + .5) / 8; c = E(a) * (3.55 / math.cos(math.pi / 8) - .02)
        for k in range(11): p.rivet(frame(c - ZV * (4.6 - .62 * k), T_(a), ZV), 0, 0, 0, .14)
    # the lid on its gasket, bolted all round, with a second plate and lifting eyes
    prism(p, "Foam", 2.45, 2.75, 3.9, .08); prism(p, "Primary", 2.72, 3.3, 4.15, .18); prism(p, "Secondary", 3.25, 3.6, 3.2, .12)
    for i in range(24): a = TAU * (i + .5) / 24; r = 3.9 / math.cos(((a + math.pi / 8) % (math.pi / 4)) - math.pi / 8); p.bolt(XY(3.3), math.cos(a) * r, math.sin(a) * r, 0, .17)
    for a in (0, math.pi):
        c = E(a) * 3.55 + ZV * 3.3; p.loop("Gold", [c + T_(a) * math.cos(TAU * i / 14) * .65 + ZV * (math.sin(TAU * i / 14) * .65 + .35) for i in range(14)], .17, 8); p.slab("Hardware", XY(3.3), [tuple((E(a) * u + T_(a) * v)[:2]) for u, v in ((3.1, -.9), (3.95, -.9), (3.95, .9), (3.1, .9))], .25, .06)
    # ---- the bushings: stacked brown sheds with a copper cap
    tips = []
    def bushing(a, b_, r, n):
        a, b_ = Vector(a), Vector(b_); d = (b_ - a).normalized(); L = (b_ - a).length
        spun(p, "Hardware", a, a + d * .45, [(0, r * 1.25), (.6, r * 1.25), (1, r * .9)], 20)
        f = along(a, a + d)
        for i in range(6): t = TAU * i / 6; p.bolt(f @ Matrix.Translation((math.cos(t) * r * 1.0, math.sin(t) * r * 1.0, .4)), 0, 0, 0, r * .13)
        s0, s1 = .5, L - .75; prof = [(0, r * .55)]
        for i in range(n):
            u = i / n; w = 1 / n; k = 1 - .25 * u
            prof += [(u + w * .12, r * .52 * k), (u + w * .3, r * 1.02 * k), (u + w * .45, r * 1.08 * k), (u + w * .55, r * .98 * k), (u + w * .9, r * .5 * k)]
        prof += [(1, r * .45)]
        spun(p, "Accent", a + d * s0, a + d * s1, prof, 24)
        spun(p, "Detail", a + d * s1, a + d * (s1 + .22), [(0, r * .62), (1, r * .62)], 18)
        spun(p, "Copper", a + d * (s1 + .2), a + d * (L - .15), [(0, r * .46), (.5, r * .5), (1, r * .34)], 18)
        spun(p, "Detail", a + d * (L - .2), a + d * (L + .12), [(0, r * .3), (1, r * .24)], 6)
        q = tipnode; spun(q, "Glow", a + d * (s1 + .24), a + d * (s1 + .38), [(0, r * .66), (1, r * .66)], 18)
        tips.append([round(v, 2) for v in (a + d * (L + .15))])
    tipnode = b.node("tips", (0, 0, 0), None, 0)
    for x, tx in ((-2.3, -.85), (0, 0), (2.3, .85)):
        base = Vector((x, .75, 3.55)); spun(p, "Primary", base - ZV * .1, base + ZV * .35, [(0, 1.2), (1, 1.0)], 24)
        bushing(base + ZV * .3, (x + tx, .75 + (.4 if x == 0 else 0), 6.75 if x == 0 else 6.35), .85, 4)
        if x: pipe(p, "Copper", [(x + tx, .75, 6.0), (x * .7 + tx * .5, -.4, 5.9), (x * .5, -2.0, 5.55)], .12, 6, 5)
    for i in range(4):
        a = TAU * i / 4; p.slab("Secondary", FC(a, 3.45, .35), box(-1.35, -1.3, 1.35, 1.3, .45), .42, .1)
        for x in (-1.05, 1.05):
            for y in (-1.0, 1.0): p.bolt(FC(a, 3.87, .35), x, y, 0, .18)
        bushing(E(a) * 3.8 + ZV * .35, E(a) * 6.75 + ZV * .45, .95, 4)
    # ---- conservator: the oil drum on two brackets at the back of the lid, with its sight glass
    CY, CZ = -2.15, 4.75
    spun(p, "Primary", (-3.0, CY, CZ), (3.0, CY, CZ), [(0, .5), (.03, .9), (.08, 1.05), (.92, 1.05), (.97, .9), (1, .5)], 32)
    for x in (-2.55, -.9, .9, 2.55): spun(p, "Secondary", (x - .14, CY, CZ), (x + .14, CY, CZ), [(0, 1.05), (.2, 1.17), (.8, 1.17), (1, 1.05)], 32)
    for x in (-1.8, 1.8): p.slab("Hardware", frame((x - .2, CY, 3.4), Y, Z), [(-.8, 0), (.8, 0), (.45, .75), (-.45, .75)], .4, .06)
    for s in (-1, 1):
        f = frame((s * 3.0, CY, CZ), (0, s, 0), ZV); spun(p, "Hardware", (s * 2.98, CY, CZ), (s * 3.14, CY, CZ), [(0, .75), (1, .68)], 20)
        if s > 0: gauge(p, frame((3.14, CY, CZ), Y, ZV), .62, "Detail", "Ivory", .9)
        else:
            for i in range(6): p.bolt(f @ Matrix.Translation((math.cos(TAU * i / 6) * .5, math.sin(TAU * i / 6) * .5, .12)), 0, 0, 0, .1)
    pipe(p, "Detail", [(1.2, CY, 3.9), (1.2, -.9, 3.95), (1.2, -.5, 3.5)], .2, 8, 4)
    # ---- radiators on the four slanted faces: fins between two header pipes
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4; e, t = E(a), T_(a)
        for k in range(6):
            o = (k - 2.5) * .46; f = frame(e * 3.45 + t * o - ZV * 1.6, e, ZV)
            p.slab("Secondary" if k % 5 else "Primary", f @ Matrix.Translation((0, 0, -.11)), [(0, -3.0), (1.5, -3.0), (1.85, -2.6), (1.85, 2.6), (1.5, 3.0), (0, 3.0)], .22, .05)
            for z in (-3.6, -1.6, .4): p.rivet(face(e * 5.33 + t * o + ZV * z, t, ZV, e), 0, 0, 0, .09, True)
        for z in (-4.45, 1.25):
            pipe(p, "Primary", [e * 4.85 + t * -1.5 + ZV * z, e * 4.85 + t * 1.5 + ZV * z], .34, 10, 1)
            for s in (-1, 1): spun(p, "Detail", e * 4.85 + t * s * 1.45 + ZV * z, e * 4.85 + t * s * 1.72 + ZV * z, [(0, .44), (1, .38)], 8)
            pipe(p, "Primary", [e * 3.4 + ZV * z, e * 4.85 + ZV * z], .28, 8, 1)
        pipe(p, "Gold", [e * 5.4 + ZV * -4.45, e * 5.4 + ZV * 1.25], .11, 6, 1)
        for z in (-4.45, 1.25): spun(p, "Detail", e * 4.9 + ZV * z, e * 5.45 + ZV * z, [(0, .2), (1, .2)], 8)
    # ---- front and back: a window on the winding
    core = b.node("core", (0, 0, 0), None, 0)
    for a in (math.pi / 2, -math.pi / 2):
        z = -2.75; f = FC(a, 3.5, z)
        p.slab("Hardware", f, box(-1.6, -1.95, 1.6, 1.95, .4), .2, .05)
        core.slab("Glow", f @ Matrix.Translation((0, 0, .18)), box(-1.25, -1.6, 1.25, 1.6, .3), .08, .01)
        p.band("Gold", f, box(-1.65, -2.0, 1.65, 2.0, .45), 0, .42, .15, .75)
        for x in (-.72, 0, .72):
            A, B_ = f @ Vector((x, -1.42, .45)), f @ Vector((x, 1.42, .45)); coil(p, "Copper", A, B_, .26, 11, .07, 5, 10)
            for q_, d_ in ((A, -1), (B_, 1)): spun(p, "Hardware", q_ - ZV * .08, q_ + ZV * .1, [(0, .36), (1, .36)], 10)
        for y in (-.62, .62): pipe(p, "Detail", [f @ Vector((-1.3, y, .86)), f @ Vector((1.3, y, .86))], .085, 6, 1)
        for x in (-1.43, 1.43):
            for y in (-1.3, 0, 1.3): p.bolt(f @ Matrix.Translation((x, y, .9)), 0, 0, 0, .13)
    # the two plain sides: rating plate, oil gauge, drain valve with a red wheel, warning flash
    for s, a in ((1, 0.0), (-1, math.pi)):
        f = FC(a, 3.56, -2.9)
        label(p, f @ Matrix.Translation((-.45, .9, .02)), 1.7, 1.35, "Ivory", 4, 3 + s)
        p.slab("Gold", f @ Matrix.Translation((-.5, -.95, 0)), [(-1.0, -.75), (1.0, -.75), (0, .85)], .14, .03)
        p.slab("Hardware", f @ Matrix.Translation((-.5, -.95, .12)), [(.12, .42), (-.34, -.14), (-.04, -.12), (-.16, -.6), (.34, .06), (.04, .04)], .08, .01)
        p.slab("Detail", f @ Matrix.Translation((1.05, .1, 0)), box(-.28, -1.7, .28, 1.7, .2), .24, .05); spun(p, "Red", f @ Vector((1.05, -1.4, .32)), f @ Vector((1.05, .5, .32)), [(0, .13), (1, .13)], 8)
        for k in range(6): p.slab("Hardware", f @ Matrix.Translation((1.05, -1.2 + .46 * k, .24)), box(-.24, -.04, -.14, .04), .14, .01)
        c = f @ Vector((-.1, -2.0, 0)); n = E(a)
        spun(p, "Detail", c - n * .1, c + n * 1.0, [(0, .36), (.6, .3), (1, .3)], 10); spun(p, "Gold", c + n * .55, c + n * .9, [(0, .42), (1, .42)], 6)
        w = c + n * 1.15; p.loop("Red", [w + T_(a) * math.cos(TAU * i / 16) * .6 + ZV * math.sin(TAU * i / 16) * .6 for i in range(16)], .12, 8)
        for k in range(3): g = TAU * k / 3; pipe(p, "Red", [w - (T_(a) * math.cos(g) + ZV * math.sin(g)) * .02, w + (T_(a) * math.cos(g) + ZV * math.sin(g)) * .6], .07, 6, 1)
        spun(p, "Hardware", w - n * .2, w + n * .18, [(0, .2), (1, .15)], 8)
    # ---- the neon: two rings of glass tube, sixteen lengths, each with its own black end caps, clips and lead
    cols = []; n_ = 0
    def tube_(pts, col):
        nonlocal n_
        q = b.node(f"neon{n_}", (0, 0, 0), None, 0); n_ += 1; cols.append(col); P = pipe(q, "Glow", pts, .2, 8, 3)
        for A, B_ in ((P[0], P[1]), (P[-1], P[-2])):
            d = (A - B_).normalized(); spun(q, "Hardware", A - d * .25, A + d * .2, [(0, .27), (.6, .3), (1, .18)], 10); spun(q, "Detail", A - d * .28, A - d * .2, [(0, .31), (1, .31)], 10)
        return P
    R = 5.55
    for j, z in enumerate((2.05, -1.55)):
        for k in range(8):
            a = TAU * k / 8; arcp = [E(a + u) * R + ZV * z for u in [-.33 + .66 * i / 8 for i in range(9)]]
            tube_(arcp, (k + j) % 2)
            inner = 3.6 if k % 2 == 0 else 4.7
            for u in (-.2, .2):  # stand-off clips
                d = E(a + u); pipe(p, "Hardware", [d * (inner if k % 2 == 0 else 5.2) + ZV * z, d * (R - .14) + ZV * z], .09, 6, 1); spun(p, "Detail", d * (R - .3) + ZV * z, d * (R - .05) + ZV * z, [(0, .2), (1, .3)], 8)
                if k % 2 == 0: p.slab("Hardware", FC(a + 0, 3.56, z), box(u * 5 - .3, -.3, u * 5 + .3, .3, .1), .18, .04)
            d = E(a + .36); pipe(p, "Foam" if k % 3 else "Red", [d * R + ZV * z, E(a + .43) * 5.0 + ZV * (z - .55), E(a + .39) * 3.7 + ZV * (z - .85)], .09, 6, 5)
    b.spots["tips"] = tips; b.spots["cols"] = cols
    b.shine = dict(Primary=(.4, .34), Secondary=(.45, .46), Accent=(.25, .16), Hardware=(.55, .55), Detail=(.9, .3), Copper=(.92, .3), Red=(.3, .34), Gold=(.55, .32), Ivory=(.1, .5), Foam=(.15, .6))
    chips(p, 9, 2, "Detail", .7)


    return b
