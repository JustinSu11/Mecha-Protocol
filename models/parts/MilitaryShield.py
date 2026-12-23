"""MilitaryShield, "RadarDome". Military shield, "Radar Dome". A white geodesic radome with a third of its panels taken off: the flat antenna turns inside and lights it"""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(Primary="#e4e1d6", Secondary="#5c6b34", Accent="#d8a328", Hardware="#141517", Detail="#c3c8c2", Copper="#d07c3c", Red="#c8352c", Ivory="#f3f1e8", Gold="#e0ab3c")
MESHES = {
    "Secondary.HaloA": [("ant", None)],
    "Glow.HaloA": [("elements", None), ("scope", None)],
    "Primary": [("*", ("Primary", "Detail", "Ivory", "Rock"))],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8affb4"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("MilitaryShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    zt = lambda q, ch, prof, n=48: q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); Zv = Vector((0, 0, 1))
    C0, R = Vector((0, 0, .25)), 6.05
    # the geodesic net: each face of an icosahedron cut into nine
    g = (1 + 5 ** .5) / 2; V0 = [Vector(v).normalized() for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    FA = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    rot = Matrix.Rotation(math.atan(1 / g), 3, "X"); tris = []
    for f_ in FA:
        A, B, Cc = (rot @ V0[i] for i in f_); n = 3; at = lambda i, j: (A + (B - A) * (i / n) + (Cc - A) * (j / n)).normalized()
        for i in range(n):
            for j in range(n - i):
                tris.append((at(i, j), at(i + 1, j), at(i, j + 1)))
                if i + j < n - 1: tris.append((at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
    tris = [t for t in tris if ((t[0] + t[1] + t[2]) / 3).normalized().z > -.6]
    key = lambda v: (round(v.x, 3), round(v.y, 3), round(v.z, 3)); edges, verts = {}, {}
    for t in tris:
        for i in range(3): a, c = t[i], t[(i + 1) % 3]; edges[tuple(sorted((key(a), key(c))))] = (a, c); verts[key(a)] = a
    P = lambda d, r=R: C0 + d * r
    # the panels. Two big openings and a few single ones are taken off, so the antenna shows from every side
    op = [(Vector((.35, .92, .18)).normalized(), .66), (Vector((-.55, -.8, .2)).normalized(), .72), (Vector((-.9, .3, .3)).normalized(), .87), (Vector((.85, -.35, .35)).normalized(), .87)]
    dice = random.Random(11); kept = 0
    gone = []
    dd = random.Random(11)
    for t in tris:
        m = ((t[0] + t[1] + t[2]) / 3).normalized(); gone.append(any(m.dot(d) > c for d, c in op) or dd.random() < .05)
    used = {tuple(sorted((key(t[i]), key(t[(i + 1) % 3])))) for t, g_ in zip(tris, gone) if not g_ for i in range(3)}
    for k_, (a, c) in edges.items():
        if k_ in used: spun(p, "Hardware", P(a, R - .22), P(c, R - .22), [(0, .16), (1, .16)], 6)
    usedv = {v for e in used for v in e}
    for k_, d in verts.items():
        if k_ in usedv: spun(p, "Detail", P(d, R - .45), P(d, R + .02), [(0, .26), (.3, .42), (.75, .42), (1, .3)], 10); p.bolt(along(P(d, R), P(d, R + 1)), 0, 0, 0, .2, "Hardware")
    for k, t in enumerate(tris):
        m = ((t[0] + t[1] + t[2]) / 3).normalized()
        if gone[k]: continue
        kept += 1; q = dice.random(); ch = "Secondary" if q < .16 else "Primary"
        def ringf(sh, r): return [tuple(P((m + (v - m) * sh).normalized() * (1 if True else 1), r * (1 if sh > .9 else 1))) for v in t]
        flat_ = lambda sh, r: [tuple(C0 + (m * m.dot(t[0]) + (v - m * m.dot(v)) * sh) * r) for v in t]
        p.loft(ch, FLAT, [flat_(.88, R + .06), flat_(.88, R + .34), flat_(.82, R + .44)])
        p.loft("Hardware", FLAT, [flat_(.78, R - .02), flat_(.78, R + .08)])
        liner = p if False else None
        ce = C0 + m * ((R + .44) * m.dot(t[0])); u = (t[1] - t[0]).normalized(); u = (u - m * u.dot(m)).normalized(); v = m.cross(u); fr = face(ce, u, v, m)
        for w in t: s = ce + (C0 + (m * m.dot(t[0]) + (w - m * m.dot(w)) * .62) * (R + .44) - ce); p.rivet(face(s, u, v, m), 0, 0, 0, .12)
        kind = dice.random()
        if kind < .12: # an access hatch with two hinges and a handle
            p.slab("Detail", fr, box(-.55, -.45, .55, .45, .14), .12, .03); p.slab("Hardware", fr @ Matrix.Translation((0, 0, .1)), box(-.3, -.06, .3, .06), .14, .03); [p.slab("Hardware", fr @ Matrix.Translation((x, .45, 0)), box(-.12, -.12, .12, .1), .24, .03) for x in (-.3, .3)]
        elif kind < .2: # a vent
            p.slab("Hardware", fr, box(-.6, -.4, .6, .4, .1), .1, .03); [p.slab("Detail", fr @ Matrix.Translation((0, y, .06)), box(-.48, -.05, .48, .05), .14, .02) for y in (-.22, 0, .22)]
        elif kind < .27: stripes(p, fr, 1.2, .42, 4, "Accent")
        elif kind < .33: label(p, fr, 1.0, .65, "Accent", 3, k)
        elif kind < .38: boltring(p, ce, u, v, .4, 6, .1); spun(p, "Secondary", ce - m * .05, ce + m * .2, [(0, .3), (.5, .3), (1, .18)], 12)
    # the light behind the panels, seen at every seam
    gl = b.node("seams", (0, 0, 0), None, 0)
    for t, g_ in zip(tris, gone):
        if g_: continue
        m = ((t[0] + t[1] + t[2]) / 3).normalized(); h = m.dot(t[0])
        for i in range(3):
            o_ = [C0 + (m * h + (v - m * m.dot(v)) * .99) * (R - .04) for v in (t[i], t[(i + 1) % 3])]; n_ = [C0 + (m * h + (v - m * m.dot(v)) * .8) * (R - .04) for v in (t[(i + 1) % 3], t[i])]
            gl.loft("Glow", FLAT, [[tuple(x) for x in o_ + n_], [tuple(x + m * .05) for x in o_ + n_]])
    # the collar the dome stands in, and the equipment deck under it
    zc = C0.z - R * .62; rc = R * .79
    def collar(z0, z1, ri, ro, ch, n=48): zt(p, ch, [(z0, ri), (z0, ro - .15), (z0 + .15, ro), (z1 - .15, ro), (z1, ro - .15), (z1, ri)], n)
    collar(zc - .35, zc + .35, rc - .9, rc + .5, "Secondary")
    for i in range(30): a = TAU * i / 30; p.bolt(frame(P2(a, rc + .1, zc + .35), X, Y), 0, 0, 0, .17); p.bolt(face(P2(a + .1, rc + .5, zc), P2(a + .1 + math.pi / 2, 1), Zv, P2(a + .1, 1)), 0, 0, 0, .13)
    collar(zc - .7, zc - .35, rc - .9, rc + .05, "Hardware")
    zt(p, "Secondary", [(-6.3, .5), (-6.3, 4.3), (-6.0, 4.6), (zc - .9, 4.6), (zc - .6, 4.3), (zc - .6, .5)], 8)
    zt(p, "Hardware", [(-7, .5), (-7, 5.0), (-6.6, 5.4), (-6.25, 5.0), (-6.25, .5)], 8); zt(p, "Accent", [(-6.28, 4.55), (-6.28, 4.9), (-6.08, 4.9), (-6.08, 4.55)], 8)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16; e, t_ = P2(a, 1), P2(a + math.pi / 2, 1); p.bolt(frame(P2(TAU * i / 8, 4.85, -6.25), X, Y), 0, 0, 0, .28)
        fr = face(e * 4.27 + Zv * ((zc - 6.9) / 2), t_, Zv, e)
        spun(p, "Hardware", P2(TAU * i / 8, 4.55, -6.1), P2(TAU * i / 8, rc + .2, zc - .5), [(0, .28), (.2, .2), (.8, .2), (1, .28)], 8)
        if i % 4 == 0: p.vent(fr, 2.3, 1.0, 4)
        elif i % 4 == 1: p.slab("Primary", fr, box(-1.15, -.55, 1.15, .55, .18), .3, .06); label(p, fr @ Matrix.Translation((-.3, 0, .3)), 1.2, .75, "Accent", 3, i); [spun(p, "Red" if j else "Copper", fr @ Vector((.75, -.22 + .44 * j, .25)), fr @ Vector((.75, -.22 + .44 * j, .55)), [(0, .17), (.6, .17), (1, .08)], 10) for j in (0, 1)]
        elif i % 4 == 2:
            for x in (-.75, 0, .75): spun(p, "Detail", fr @ Vector((x, .1, 0)), fr @ Vector((x, .1, .5)), [(0, .3), (.4, .3), (.45, .22), (1, .22)], 10); braid(p, [fr @ Vector((x, .1, .45)), fr @ Vector((x * 1.1, -.2, 1.0)), fr @ Vector((x * 1.2, -1.0, .35))], .13, "Accent")
        else: stripes(p, fr @ Matrix.Translation((0, 0, .1)), 2.3, .8, 6, "Accent"); [p.bent("Hardware", [fr @ Vector((-.7, y, .1)), fr @ Vector((-.5, y, .55)), fr @ Vector((.5, y, .55)), fr @ Vector((.7, y, .1))], [.18] * 4, .16, (fr.to_3x3() @ Vector((0, 1, 0)))) for y in (.62,)]
    # the bearing: a fixed gear rim and a drive motor
    zt(p, "Hardware", [(zc - .7, .3), (zc - .7, 2.9), (-2.5, 2.9), (-2.3, 2.6), (-2.3, .3)])
    for i in range(36): a = TAU * i / 36; p.slab("Detail", face(P2(a, 2.86, -2.62), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), box(-.14, -.3, .14, .3, .04), .3, .05)
    for i in range(3): a = TAU * i / 3 + .5; spun(p, "Secondary", P2(a, 3.7, zc - .6), P2(a, 3.7, -1.7), [(0, .75), (.1, .85), (.7, .85), (.75, .6), (1, .55)], 16); spun(p, "Accent", P2(a, 3.7, -2.5), P2(a, 3.7, -2.2), [(0, .9), (1, .9)], 16); spun(p, "Detail", P2(a, 3.7, -1.75), P2(a, 3.7, -1.45), [(0, .45), (1, .45)], 8); braid(p, [P2(a, 3.7, -1.5), P2(a + .25, 4.4, -1.6), P2(a + .5, 4.0, zc - .4)], .15, "Red")
    # the antenna turns: a turntable, a yoke, a flat array on a truss with its transmitter boxes on the back
    q = b.node("ant", (0, 0, -2.2), None, .03); o = Vector((0, 0, 2.2))
    def V_(x, y, z): return Vector((x, y, z)) + o
    spun(q, "Secondary", V_(0, 0, -2.3), V_(0, 0, -1.75), [(0, 2.5), (.2, 2.7), (.8, 2.7), (1, 2.45)], 32); [q.bolt(frame(V_(math.cos(TAU * i / 12) * 2.3, math.sin(TAU * i / 12) * 2.3, -1.75), X, Y), 0, 0, 0, .16) for i in range(12)]
    spun(q, "Hardware", V_(0, -.2, -1.8), V_(0, -.2, .4), [(0, 1.2), (.15, .85), (.7, .8), (1, 1.0)], 16)
    for x in (-1, 1): q.slab("Secondary", frame(V_(x * 2.1 - .22, -1.0, -1.8), (0, 1, 0), (0, 0, 1)), [(-1.0, 0), (1.6, 0), (1.3, 1.2), (.7, 2.9), (-.1, 2.9), (-.6, 1.2)], .44, .1); spun(q, "Accent", V_(x * 1.7, -.7, .65), V_(x * 2.75, -.7, .65), [(0, .42), (.6, .42), (.7, .55), (1, .4)], 12)
    spun(q, "Hardware", V_(-2.0, -.7, .65), V_(2.0, -.7, .65), [(0, .3), (1, .3)], 10)
    AW, AH, ay, az = 4.3, 3.0, .7, 1.0
    tilt = Matrix.Translation(V_(0, ay, az)) @ Matrix.Rotation(-.14, 4, "X"); fa = tilt @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((1, 1, 1, 1))
    fa = tilt @ frame((0, 0, 0), (-1, 0, 0), (0, 0, 1))
    q.slab("Secondary", fa, box(-AW, -AH, AW, AH, 1.1), .45, .12); q.band("Accent", fa, box(-AW + .1, -AH + .1, AW - .1, AH - .1, .85), 0, .28, .45, .18); q.slab("Hardware", fa @ Matrix.Translation((0, 0, .4)), box(-AW + .45, -AH + .45, AW - .45, AH - .45, .6), .12, .03)
    for i in range(14): a_ = -AW + .9; q.rivet(fa, -AW + 1.0 + i * (2 * AW - 2.0) / 13, AH - .24, .66, .1); q.rivet(fa, -AW + 1.0 + i * (2 * AW - 2.0) / 13, -AH + .24, .66, .1)
    el = b.node("elements", (0, 0, -2.2), None, 0)
    for r_ in range(7):
        y = -2.05 + r_ * .68; q.slab("Detail", fa @ Matrix.Translation((0, y - .24, .5)), box(-AW + .6, -.045, AW - .6, .045), .14, .02)
        for c_ in range(11):
            x = -3.35 + c_ * .67 + (r_ % 2) * .08; el.slab("Glow", fa @ Matrix.Translation((x, y, .5)), box(-.2, -.075, .2, .075), .12, .02); q.slab("Copper", fa @ Matrix.Translation((x, y + .17, .5)), box(-.22, -.04, .22, .04), .17, .01)
    # the back of the array
    back = tilt @ frame((0, 0, 0), (1, 0, 0), (0, 0, 1))
    for x in (-2.9, -1.45, 0, 1.45, 2.9): q.slab("Hardware", back @ Matrix.Translation((x, 0, 0)), box(-.16, -AH + .25, .16, AH - .25, .06), .62, .06)
    for y in (-1.9, 1.9): spun(q, "Detail", tilt @ Vector((-AW + .3, -.65, y)), tilt @ Vector((AW - .3, -.65, y)), [(0, .2), (1, .2)], 8)
    for x, y, w, h, ch in ((-2.15, .7, 1.2, 1.7, "Primary"), (2.15, .7, 1.2, 1.7, "Primary"), (0, 1.35, 2.3, 1.0, "Accent")):
        f_ = back @ Matrix.Translation((x, y, .45)); q.slab(ch, f_, box(-w / 2, -h / 2, w / 2, h / 2, .15), .6, .1)
        for j in range(4): q.slab("Hardware", f_ @ Matrix.Translation((0, -h * .3 + j * h * .2, .58)), box(-w * .36, -.05, w * .36, .05), .12, .02)
        for sx in (-1, 1):
            for sy in (-1, 1): q.bolt(f_, sx * (w / 2 - .16), sy * (h / 2 - .16), .6, .11)
    # a round scope on the back shows the sweep, and two level strips under it
    sc = b.node("scope", (0, 0, -2.2), None, 0); f_ = back @ Matrix.Translation((0, -.35, .6)); o_ = f_ @ Vector((0, 0, 0)); n_ = (f_.to_3x3() @ Vector((0, 0, 1))).normalized()
    spun(q, "Hardware", o_ - n_ * .3, o_ + n_ * .35, [(0, 1.75), (.8, 1.75), (1, 1.6), (.99, 1.46)], 28); spun(sc, "Glow", o_ + n_ * .2, o_ + n_ * .42, [(0, 1.46), (1, 1.43)], 28); boltring(q, o_ + n_ * .36, f_.to_3x3() @ Vector((1, 0, 0)), f_.to_3x3() @ Vector((0, 1, 0)), 1.6, 10, .09)
    for y_ in (-2.35, -2.75): q.slab("Hardware", back @ Matrix.Translation((0, y_, .5)), box(-1.3, -.17, 1.3, .17, .05), .3, .04); [sc.slab("Glow", back @ Matrix.Translation((-1.0 + j * .34, y_, .8)), box(-.1, -.09, .1, .09), .06, .01) for j in range(7)]
    b.spots["scope"] = list(o_ - Vector((0, 0, 0))); b.spots["su"] = list(f_.to_3x3() @ Vector((1, 0, 0))); b.spots["sv"] = list(f_.to_3x3() @ Vector((0, 1, 0)))
    for x in (-2.15, 2.15): braid(q, [tilt @ Vector((x, -1.0, -.2)), tilt @ Vector((x * .8, -1.6, -1.2)), V_(x * .3, -.9, -1.4)], .2, "Red" if x < 0 else "Accent")
    # a horn feeds the top, a row of lamps and a small interrogator bar stand over the array
    q.slab("Hardware", fa @ Matrix.Translation((0, AH + .33, .1)), box(-2.6, -.2, 2.6, .2, .08), .35, .05)
    for i in range(6): spun(q, "Detail", fa @ Vector((-2.2 + i * .88, AH + .5, .3)), fa @ Vector((-2.2 + i * .88, AH + .5, .75)), [(0, .2), (.5, .2), (1, .1)], 8)
    for x in (-1.8, 1.8): q.slab("Hardware", fa @ Matrix.Translation((x, AH + .1, .1)), box(-.15, -.2, .15, .25), .3, .04)
    core = b.node("core", (0, 0, -2.2), None, 0); spun(core, "Glow", V_(0, 0, -1.75), V_(0, 0, -.95), [(0, 1.4), (.3, 1.6), (.7, 1.6), (1, 1.4)], 24)
    for i in range(8): a = TAU * i / 8; spun(q, "Hardware", V_(math.cos(a) * 1.7, math.sin(a) * 1.7, -1.8), V_(math.cos(a) * 1.7, math.sin(a) * 1.7, -.85), [(0, .14), (1, .14)], 6)
    zt_ = [(math.cos(TAU * i / 32), math.sin(TAU * i / 32)) for i in range(32)]; q.loft("Accent", FLAT, [[tuple(V_(c * r, s * r, z)) for c, s in zt_] for z, r in ((-.95, 1.55), (-.95, 1.95), (-.72, 1.95), (-.72, 1.55), (-.95, 1.55))], False)
    # the cap at the free end: a lamp on a bolted hub
    top = P(Vector((0, 0, 1))); spun(p, "Secondary", top - Zv * .25, top + Zv * .3, [(0, 1.1), (.5, 1.1), (1, .8)], 12); boltring(p, top + Zv * .3, (1, 0, 0), (0, 1, 0), .6, 6, .13)
    lp = b.node("lamp", (0, 0, 0), None, 0); spun(lp, "Glow", top + Zv * .25, top + Zv * .65, [(0, .35), (.6, .3), (1, .1)], 14)
    for i in range(4): a = TAU * i / 4; pipe(p, "Hardware", [top + P2(a, .55, .3), top + P2(a, .55, .7), top + Zv * .8], .07, 5, 3)
    b.shine = dict(Primary=(.2, .42), Secondary=(.35, .45), Accent=(.35, .4), Detail=(.85, .34), Copper=(.95, .28), Ivory=(.1, .45), Red=(.35, .4))
    chips(p, 8, 9, "Secondary", .6)
    b.spots["c0"] = list(C0); b.spots["R"] = R; b.spots["kept"] = kept


    return b
