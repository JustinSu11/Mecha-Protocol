"""SalvageEmp, "FridgeMagnet". Salvage EMP, "Fridge Magnet". A scrapyard lifting magnet, powered by the insides of fridges. Its pole face looks away from the mech (+z). Mech at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(Rock="#565c6a", Primary="#c01f1a", Secondary="#72d6ae", Accent="#1d5fd0", Hardware="#141416", Detail="#aeb6bc", Copper="#d97a38", Red="#f4640f", Gold="#f6bd16", Ivory="#efeadb", Foam="#232428")
LOOSE = ("Primary", "Accent", "Detail", "Gold", "Red", "Copper", "Ivory", "Hardware", "Foam", "Rock")
MESHES = {
    # the scraps on the pole face float just above it and circle
    "Accent.LampA": [(f"junk{i}", LOOSE) for i in range(8)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Detail", "Ivory", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow.HaloA": [("*", ("Glow",))],
}
GLOW = "#c4e2ff"


def flow(point, _facing):
    """The light of the winding, in bright and deep blue patches. The mesh turns, so it flows around the pole."""
    a = math.atan2(point.y, point.x)
    s = 0.5 + 0.32 * math.sin(3 * a + point.z * 1.4) + 0.4 * noise.noise(point * 1.3)
    s = min(1, max(0, (s - 0.25) / 0.5))
    return (0.16 + 0.84 * s, 0.4 + 0.6 * s, 0.85 + 0.15 * s)


SHADES = {"Glow": flow}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("SalvageEmp", (14, 14, 14), PAINTS, MESHES); p = b.main; rr = random.Random(3)
    ZV = Vector((0, 0, 1))
    E = lambda a: Vector((math.cos(a), math.sin(a), 0))
    T_ = lambda a: Vector((-math.sin(a), math.cos(a), 0))
    def lathe(q, ch, prof, n=48):  # a ring solid from (z, r) points, closed on itself
        q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    def poly(n, r, o=.5): return [(math.cos(TAU * (i + o) / n) * r, math.sin(TAU * (i + o) / n) * r) for i in range(n)]
    XY = lambda z: frame((0, 0, z), X, Y)
    # ---- the foot
    p.slab("Hardware", XY(-7), poly(8, 6.5), .6, .16); p.slab("Primary", XY(-6.45), poly(8, 5.6), .25, .06)
    for i in range(16): p.bolt(XY(-6.25), math.cos(TAU * i / 16) * 5.15, math.sin(TAU * i / 16) * 5.15, 0, .2)
    # ---- four posts of angle iron that carry the magnet, with gussets and holes
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4; e, t = E(a), T_(a); c = e * 5.55
        for s in (-1, 1): p.slab("Hardware", face(c + t * s * .42 - ZV * 3.35, e * 1, ZV, t * s), box(-.55, -3.05, .35, 3.05, .08), .26, .05)
        p.slab("Detail", face(c + e * .35 - ZV * 3.35, t, ZV, e), box(-.6, -3.05, .6, 3.05, .1), .22, .05)
        for k in range(6): p.bolt(face(c + e * .57 - ZV * (5.9 - 1.02 * k), t, ZV, e), 0, 0, 0, .16)
        for z, up in ((-6.3, 1), (-.45, -1)): p.slab("Gold", face(c - t * .18 + ZV * z, -e, ZV * up, t), [(0, 0), (1.7, 0), (.35, 1.5 ), (0, 1.5)], .36, .06)
        p.slab("Hardware", XY(-.55), [tuple((c + e * u + t * v)[:2]) for u, v in ((-.9, -.95), (.6, -.95), (.6, .95), (-.9, .95))], .45, .08)
    # a ring of flat bar ties the posts at the top
    lathe(p, "Hardware", [(-.75, 4.55), (-.75, 4.95), (-.35, 4.95), (-.35, 4.55)], 32)
    # ---- the compressor of a fridge in the middle
    spun(p, "Secondary", -ZV * 5.85, -ZV * 1.5, [(0, 1.9), (.04, 2.5), (.16, 2.8), (.5, 2.85), (.72, 2.7), (.86, 2.25), (.95, 1.5), (1, .5)], 40)
    lathe(p, "Hardware", [(-3.85, 2.78), (-3.85, 3.02), (-3.55, 3.02), (-3.55, 2.78)], 40)  # the welded seam
    for i in range(40): a = TAU * i / 40; p.rivet(frame(E(a) * 3.0 - ZV * 3.7, T_(a), ZV), 0, 0, 0, .1, True)
    spun(p, "Hardware", -ZV * 1.6, -ZV * .5, [(0, 1.1), (.5, 1.2), (1, .9)], 20)
    for i in range(4):
        a = TAU * i / 4; e, t = E(a), T_(a)
        p.slab("Hardware", XY(-5.75), [tuple((e * u + t * v)[:2]) for u, v in ((2.0, -.6), (3.4, -.6), (3.4, .6), (2.0, .6))], .25, .06); spun(p, "Foam", e * 3.0 - ZV * 6.3, e * 3.0 - ZV * 5.7, [(0, .45), (.3, .5), (.5, .34), (.7, .48), (1, .42)], 14); p.bolt(XY(-5.5), e.x * 3.0, e.y * 3.0, 0, .2)
    f = face(E(math.pi / 4) * 2.75 - ZV * 2.9, T_(math.pi / 4), ZV, E(math.pi / 4)); p.slab("Hardware", f, box(-.8, -.75, .8, .75, .2), .55, .1); label(p, f @ Matrix.Translation((0, 0, .55)), 1.2, .95, "Gold", 3, 4)
    for a in (math.pi * .75, math.pi * 1.25, math.pi * 1.75): f = face(E(a) * 2.82 - ZV * 2.8, T_(a), ZV, E(a)); label(p, f, 1.3, 1.0, "Ivory", 3, int(a * 9))
    # drier filter, capillary coil and a thermostat dial stand between the posts
    c = E(math.pi * 1.75) * 4.0
    spun(p, "Copper", c - ZV * 5.6, c - ZV * 3.0, [(0, .18), (.08, .5), (.92, .5), (1, .18)], 16)
    for z in (-5.2, -3.5): spun(p, "Detail", c + ZV * z, c + ZV * (z + .25), [(0, .62), (1, .62)], 16)
    coil(p, "Copper", c - ZV * 3.0, c - ZV * 1.3, .5, 6, .1, 5, 12)
    c = E(math.pi * .75) * 4.0
    spun(p, "Hardware", c - ZV * 6.3, c - ZV * 3.4, [(0, .25), (1, .25)], 8); f = face(c - ZV * 2.7, T_(math.pi * .75), ZV, E(math.pi * .75)); gauge(p, f, .95, "Detail", "Ivory", .4)
    for i, a in enumerate((math.pi * .25, math.pi * 1.25)):
        c = E(a) * 4.0; spun(p, "Hardware", c - ZV * 6.3, c - ZV * 4.6, [(0, .9), (1, .75)], 8); spun(p, "Gold" if i else "Red", c - ZV * 4.6, c - ZV * 3.9, [(0, .55), (.6, .5), (1, .3)], 14); pipe(p, "Foam", [c - ZV * 4.2, c * 1.05 - ZV * 2.0, E(a + .3) * 4.4 - ZV * .9, E(a + .3) * 3.6 + ZV * .2], .2, 8, 5)
    # ---- the back coils of a fridge on two sides: a copper serpentine with wire fins
    for s in (-1, 1):
        pts = []
        for k in range(7):
            z = -5.55 + .72 * k; x0, x1 = (-3.0, 3.0) if k % 2 == 0 else (3.0, -3.0)
            pts += [(x0, s * 5.05, z), (x0 * .5, s * 5.05, z), (x1 * .5, s * 5.05, z), (x1, s * 5.05, z), (x1 * 1.16, s * 5.05, z + .36)]
        pipe(p, "Copper", pts[:-1], .2, 8, 4)
        for i in range(15): x = -2.8 + .4 * i; pipe(p, "Detail", [(x, s * 5.3, -5.9), (x, s * 5.3, -.95)], .055, 5, 1)
        for z in (-5.95, -.95): pipe(p, "Hardware", [(-3.9, s * 5.15, z), (3.9, s * 5.15, z)], .17, 6, 1)
        for x in (-3.9, 3.9): pipe(p, "Hardware", [(x, s * 5.15, -6.4), (x, s * 5.15, -.6)], .2, 6, 1); p.slab("Hardware", XY(-.75), box(x - .3, s * 4.2 - .9, x + .3, s * 4.2 + .9), .3, .05)
        pipe(p, "Copper", [(3.0, s * 5.05, -1.23), (3.3, s * 4.4, -.9), (1.6, s * 2.6, -1.3), (.6, s * 1.1, -1.0)], .2, 8, 5)
    # ---- letter magnets
    STROKE = {"A": [(0, 0, 1, 4), (1, 4, 2, 0), (.45, 1.6, 1.55, 1.6)], "E": [(0, 0, 0, 4), (0, 4, 2, 4), (0, 2, 1.5, 2), (0, 0, 2, 0)], "M": [(0, 0, 0, 4), (0, 4, 1, 1.8), (1, 1.8, 2, 4), (2, 4, 2, 0)], "P": [(0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 2), (2, 2, 0, 2)],
              "7": [(0, 4, 2, 4), (2, 4, .6, 0)], "Z": [(0, 4, 2, 4), (2, 4, 0, 0), (0, 0, 2, 0)], "O": [(0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 0), (2, 0, 0, 0)], "K": [(0, 0, 0, 4), (0, 1.8, 2, 4), (.6, 2.3, 2, 0)]}
    def letter(q, ch, f, c, s=.42):
        for x0, y0, x1, y1 in STROKE[c]:
            a, d = Vector(((x0 - 1) * s, (y0 - 2) * s, 0)), Vector(((x1 - 1) * s, (y1 - 2) * s, 0)); m = (a + d) / 2; u = d - a; L = u.length
            q.slab(ch, f @ Matrix.Translation(m) @ Matrix.Rotation(math.atan2(u.y, u.x), 4, "Z"), box(-L / 2 - s * .36, -s * .36, L / 2 + s * .36, s * .36, s * .16), s * .75 + .002 * x1, .06)
    # ---- two doors cut out of fridges guard the other two sides
    for s, chs, word in ((1, ("Red", "Gold", "Accent"), "ZAP"), (-1, ("Gold", "Primary", "Accent"), "OK7")):
        f = face((s * 5.2, 0, -3.35), Y, ZV, (s, 0, 0))
        p.slab("Foam", f, box(-3.35, -2.85, 3.35, 2.85, .9), .3, .06); p.slab("Secondary", f @ Matrix.Translation((0, 0, .22)), box(-3.55, -3.0, 3.55, 3.0, 1.1), .62, .3)
        p.band("Detail", f @ Matrix.Translation((0, 0, .8)), box(-3.0, -2.45, 3.0, 2.45, .8), .0, .2, 0, .12)
        g = f @ Matrix.Translation((0, 0, .84))
        pipe(p, "Detail", [g @ Vector(v) for v in ((-2.3, 1.95, 0), (-2.2, 1.9, .6), (0, 1.85, .72), (2.2, 1.9, .6), (2.3, 1.95, 0))], .24, 10, 5)
        for x in (-2.3, 2.3): spun(p, "Hardware", g @ Vector((x, 1.95, -.05)), g @ Vector((x, 1.95, .22)), [(0, .45), (1, .4)], 12)
        for k, c in enumerate(word): letter(p, chs[k], g @ Matrix.Translation((-1.75 + 1.75 * k, -.25 + (.25 if k == 1 else -.05 * k), 0)) @ Matrix.Rotation((.22, -.12, .1)[k], 4, "Z"), c, .46)
        for x in (-2.95, 2.95):
            for y in (-2.45, 2.45): p.bolt(g, x, y, -.02, .2)
        label(p, g @ Matrix.Translation((1.7, -1.95, 0)), 1.5, .75, "Ivory", 3, 8 + s)
        spun(p, "Ivory", g @ Vector((-1.9, -1.85, -.02)), g @ Vector((-1.9, -1.85, .25)), [(0, .55), (.6, .5), (1, .4)], 18); spun(p, "Hardware", g @ Vector((-1.9, -1.85, .24)), g @ Vector((-1.9, -1.85, .34)), [(0, .14), (1, .1)], 8)
        for y in (-1.9, 1.3): spun(p, "Hardware", f @ Vector((-3.55, y - .45, .4)), f @ Vector((-3.55, y + .45, .4)), [(0, .28), (1, .28)], 10)
        for y in (-2.4, 2.4): p.slab("Hardware", face((s * 4.2, 0, -3.35 + y), X, Y, ZV) if False else XY(-3.35 + y), box(min(s * 2.5, s * 5.3), -.35, max(s * 2.5, s * 5.3), .35), .3, .05)
    # ---- the lifting magnet: a red steel pot with cooling ribs, its pole face up
    H = 1.45
    with p.placed(Matrix.Translation((0, 0, H))):
        spun(p, "Hardware", -ZV * .55, ZV * .25, [(0, 3.4), (.4, 3.7), (1, 3.6)], 40)
        lathe(p, "Primary", [(0, 1.0), (0, 4.0), (.25, 4.5), (1.45, 6.1), (1.75, 6.3), (2.0, 6.3), (2.0, 1.0)], 56)
        for i in range(32):  # cooling ribs on the shoulder
            a = TAU * (i + .5) / 32; e = E(a); d = Vector((e.x * 1.6, e.y * 1.6, 1.2)).normalized()
            if i % 8 in (3, 4) and False: continue
            p.slab("Primary", face(e * 5.25 + ZV * .82, d, e * -1.2 + ZV * 1.6, T_(a)) @ Matrix.Translation((0, 0, -.14)), [(-1.0, -.1), (.95, -.1), (.8, .48), (-.7, .42)], .28, .05)
        lathe(p, "Detail", [(1.9, 5.7), (1.9, 6.6), (2.1, 6.8), (2.95, 6.8), (3.15, 6.6), (3.15, 5.7)], 56)
        for z in (2.0, 3.05): lathe(p, "Hardware", [(z - .1, 6.62), (z - .1, 6.86), (z + .1, 6.86), (z + .1, 6.62)], 56)
        for i in range(24): a = TAU * (i + .5) / 24; p.bolt(face(E(a) * 6.8 + ZV * 2.52, T_(a), ZV, E(a)), 0, 0, 0, .24)
        lathe(p, "Primary", [(3.1, 5.55), (3.1, 6.55), (3.45, 6.4), (3.45, 5.55)], 56)
        lathe(p, "Detail", [(2.0, 4.85), (2.0, 5.9), (3.7, 5.9), (3.95, 5.65), (3.95, 5.05), (3.7, 4.85)], 56)  # the outer pole
        spun(p, "Detail", ZV * 2.0, ZV * 3.95, [(0, 2.45), (.85, 2.45), (1, 2.2)], 48)  # the middle pole
        spun(p, "Primary", ZV * 3.9, ZV * 4.2, [(0, 1.45), (.6, 1.4), (1, 1.1)], 32); spun(p, "Hardware", ZV * 4.15, ZV * 4.4, [(0, .6), (1, .45)], 6)
        for i in range(6): p.bolt(XY(3.95), math.cos(TAU * i / 6) * 1.95, math.sin(TAU * i / 6) * 1.95, 0, .24)
        for i in range(16): a = TAU * (i + .5) / 16; p.bolt(XY(3.95), math.cos(a) * 5.38, math.sin(a) * 5.38, 0, .2)
        q = b.node("ring", (0, 0, H), None, 0); lathe(q, "Glow", [(2.05, 2.45), (2.05, 4.86), (2.6, 4.86), (2.6, 2.45)], 56)
        for r in (2.9, 3.7, 4.5):  # the winding in the gap, with light between the turns
            lathe(p, "Copper", [(2.55, r - .13), (2.55, r + .13), (2.8, r + .13), (2.92, r + .05), (2.92, r - .05), (2.8, r - .13)], 56)
        for i in range(8):  # brass clamps over the winding
            a = TAU * i / 8; e, t = E(a), T_(a)
            p.slab("Hardware", XY(2.9), [tuple((e * u + t * v)[:2]) for u, v in ((2.3, -.14), (5.0, -.22), (5.0, .22), (2.3, .14))], .4, .06)
            for u in (2.75, 4.65): p.bolt(XY(3.4), e.x * u, e.y * u, 0, .17)
    # between the pot and the frame the field coil is bare: light between the turns, held by six studs
    spun(q, "Glow", (0, 0, -H - .4), (0, 0, -.5), [(0, 3.05), (1, 3.05)], 40)
    for k in range(3): z = -.05 + .6 * k; lathe(p, "Copper", [(z - .08, 3.05), (z - .12, 3.3), (z, 3.42), (z + .12, 3.3), (z + .08, 3.05)], 48)
    for i in range(8):
        c = E(TAU * (i + .5) / 8) * 3.75; spun(p, "Hardware", c - ZV * .4, c + ZV * 1.55, [(0, .28), (1, .28)], 8)
        for z in (-.4, 1.2): spun(p, "Detail", c + ZV * z, c + ZV * (z + .3), [(0, .45), (1, .45)], 6)
    # lugs with shackles and chains to the posts
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4; e, t = E(a), T_(a)
        p.slab("Hardware", face(e * 5.6 + ZV * (1.45 + H) - t * .25, e, ZV, -t), [(-.6, -.55), (.75, -.25), (1.05, .25), (.75, .65), (-.3, .5)], .5, .08)
        A, B_ = e * 6.3 + ZV * (1.55 + H), e * 5.95 - ZV * .7
        n = 6
        for k in range(n):
            c = A.lerp(B_, (k + .5) / n) + e * .25 * math.sin(math.pi * (k + .5) / n); d = (B_ - A).normalized(); w = t if k % 2 else d.cross(t).normalized()
            p.loop("Detail", [c + d * math.cos(TAU * j / 12) * .42 + w * math.sin(TAU * j / 12) * .25 for j in range(12)], .09, 6)
        spun(p, "Gold", A - t * .5, A + t * .5, [(0, .16), (1, .16)], 8); spun(p, "Gold", B_ - t * .6, B_ + t * .6, [(0, .16), (1, .16)], 8)
    # terminal box and the two power cables
    a = math.pi * .5; e, t = E(a), T_(a); f = face(e * 5.35 + ZV * (.7 + H), t, ZV, e); p.slab("Hardware", f, box(-1.2, -.7, 1.2, .8, .2), .8, .12); label(p, f @ Matrix.Translation((0, 0, .8)), 1.6, 1.0, "Gold", 3, 2)
    for s, col in ((-1, "Red"), (1, "Foam")):
        braid(p, [e * 5.7 + t * s * 1.2 + ZV * (.7 + H), e * 5.6 + t * s * 2.3 + ZV * (.2 + H), e * 4.6 + t * s * 2.4 - ZV * 1.3, e * 2.6 + t * s * 1.4 - ZV * 2.0], .24, col)
    # ---- what clings to it
    def junk(i, at, n=(0, 0, 1), turn=0.0):
        q = b.node(f"junk{i}", tuple(Vector(at) + ZV * H), None, .03); n = Vector(n).normalized(); u = Vector((1, 0, 0)) if abs(n.z) > .9 else ZV.cross(n).normalized(); f = frame((0, 0, 0), u, n.cross(u)) @ Matrix.Rotation(turn, 4, "Z"); return q, f
    def bolt_(q, f, s=1.0):
        g = f @ Matrix.Translation((0, 0, .3 * s)); P = lambda x: g @ Vector((x * s, 0, 0))
        spun(q, "Detail", P(-1.0), P(-.55), [(0, .42 * s), (1, .42 * s)], 6); spun(q, "Detail", P(-.6), P(-.45), [(0, .34 * s), (1, .34 * s)], 14)
        spun(q, "Detail", P(-.5), P(1.0), [(0, .19 * s)] + [((k + .5) / 12, (.23 if k % 2 else .17) * s) for k in range(12)] + [(1, .1 * s)], 10)
    def nut(q, f, s=1.0, ch="Gold"):
        q.loft(ch, f, [[(math.cos(TAU * i / 6) * r * s, math.sin(TAU * i / 6) * r * s, z * s) for i in range(6)] for z, r in ((0, .25), (0, .55), (.3, .55), (.3, .25))], False)
    def cap(q, f, ch="Primary", s=1.0):
        m = 28
        ring_ = lambda r, z, k=0: [(math.cos(TAU * i / m) * (r + k * (i % 2)) * s, math.sin(TAU * i / m) * (r + k * (i % 2)) * s, z * s) for i in range(m)]
        q.loft(ch, f, [ring_(.58, .02, .1), ring_(.56, .2, .05), ring_(.48, .3), ring_(.36, .26)]); q.slab("Ivory", f @ Matrix.Translation((0, 0, .24 * s)), [(math.cos(TAU * i / 5 + .3) * .24 * s, math.sin(TAU * i / 5 + .3) * .24 * s) for i in range(5)], .09 * s, .02)
    def spoon(q, f, s=1.0):
        m = 20
        q.loft("Detail", f, [[(1.0 * s + math.cos(TAU * i / m) * .62 * s * k, math.sin(TAU * i / m) * .45 * s * k, z * s) for i in range(m)] for k, z in ((.7, .02), (1.0, .2), (1.0, .28), (.8, .2), (.4, .14))])
        pipe(q, "Detail", [f @ Vector((x * s, y * s, z * s)) for x, y, z in ((.5, 0, .14), (-.2, .02, .28), (-1.2, -.02, .18), (-1.75, 0, .2))], lambda u: s * (.11 + .1 * u * u), 8, 4)
        spun(q, "Detail", f @ Vector((-1.75 * s, 0, .06 * s)), f @ Vector((-1.75 * s, 0, .32 * s)), [(0, .24 * s), (1, .2 * s)], 12)
    q, f = junk(0, (3.9, 1.6, 3.98), turn=1.9); bolt_(q, f, 1.25)
    q, f = junk(1, (-3.5, 2.6, 3.98), turn=.6); spoon(q, f, 1.15)
    q, f = junk(2, (-2.6, -3.9, 3.98), turn=.2); letter(q, "Gold", f, "E", .66)
    q, f = junk(3, (1.3, -4.1, 3.98), turn=-.35); letter(q, "Accent", f, "M", .66)
    q, f = junk(4, (1.0, 3.7, 3.98), turn=.25); letter(q, "Red", f, "A", .68)
    q, f = junk(5, (-4.7, -.7, 3.98), turn=1.2); cap(q, f, "Primary", 1.15); nut(q, f @ Matrix.Translation((1.4, .5, 0)), 1.0)
    q, f = junk(6, (4.0, -2.2, 3.98), turn=.8); cap(q, f, "Accent", 1.05); nut(q, f @ Matrix.Translation((-.6, -1.2, 0)), .8, "Detail")
    q, f = junk(7, (.2, -.2, 4.4), turn=.5); nut(q, f, 1.2, "Detail")
    q, f = junk(8, E(0) * 6.86 + ZV * 2.4, E(0), 1.3); letter(q, "Gold", f, "K", .5)
    q, f = junk(9, E(math.pi * 1.5) * 6.86 + ZV * 2.5, E(math.pi * 1.5), -1.1); spoon(q, f, 1.0)
    q, f = junk(10, E(math.pi) * 6.86 + ZV * 2.55, E(math.pi), .4); cap(q, f, "Gold", 1.2); bolt_(q, f @ Matrix.Translation((.2, -1.3, 0)) , .8)
    # the iron filings that stand in arches from the middle pole to the outer one (the preview's effect draws them)
    q = b.node("filings", (0, 0, 0), None, 0, ornament=True)
    d_ = random.Random(2)
    for i in range(16):
        def at(u, i=i):
            a = i / 16 * TAU + 0.2
            r = 1.65 + 3.8 * u
            return E(a) * r + ZV * (3.95 + H + (0.95 if i % 2 else 1.35) * math.sin(u * math.pi) ** 0.8)
        for k in range(15):
            u = (k + 0.5) / 15
            way = (at(min(1, u + 0.03)) - at(max(0, u - 0.03))).normalized()
            way = (way + Vector((d_.uniform(-0.35, 0.35), d_.uniform(-0.35, 0.35), d_.uniform(-0.35, 0.35)))).normalized()
            c = at(u) + Vector((d_.uniform(-0.12, 0.12), d_.uniform(-0.12, 0.12), d_.uniform(-0.12, 0.12)))
            half = way * (0.22 + 0.14 * d_.random())
            pipe(q, "Rock", [c - half, c + half], 0.11, 3, 1, 0.15)
    b.shine = dict(Primary=(.35, .3), Secondary=(.25, .36), Accent=(.35, .32), Hardware=(.6, .42), Detail=(.88, .32), Copper=(.85, .42), Red=(.3, .34), Gold=(.55, .32), Ivory=(.1, .48), Foam=(.15, .6))
    chips(p, 7, 2, "Detail", .7)


    return b
