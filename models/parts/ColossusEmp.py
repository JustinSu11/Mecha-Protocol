"""ColossusEmp, "Thunderstone". Colossus EMP, "Thunderstone", Thunderhead. A black boulder struck by lightning: glass roots of petrified lightning run through it, a copper winding grips it. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(Primary="#1c5fb8", Secondary="#8e94a6", Accent="#c6d0de", Hardware="#2a2d37", Detail="#c3c8d4", Rock="#353744", Copper="#e08142", Ivory="#e8e4d6", Gold="#e0ab3c", Red="#c81f18")
MESHES = {
    # shards torn off the stone circle its free end
    "Detail.HaloA": [("shard*", ("Rock", "Glow", "Detail", "Hardware"))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void", "Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#a8d8ff"


def storm(at):
    """Storm glass: white-hot only in the heart of the wound, rich blue around it, dark gaps between the branches of light."""
    p = Vector(at)
    bent = p * 0.85 + noise.noise_vector(p * 1.6) * 0.65
    vein = max(0.0, 1.0 - abs(noise.noise(bent)) * 5.0)
    near = max(0.0, 1.0 - (p - Vector((1.5, 2.9, 1.4))).length / 4.4)  # the heart of the wound
    tip = max(0.0, 1.0 - (p - Vector((0, 0, 6.6))).length / 1.5)  # where the spark jumps
    way = 0.2 + 0.55 * vein + 0.75 * near * (0.5 + 0.6 * vein) + 0.35 * tip + 0.6 * noise.noise(p * 0.75)
    steps = ((0.0, 0.02, 0.13), (0.01, 0.13, 0.55), (0.06, 0.4, 1.0), (0.4, 0.74, 1.0), (1.0, 1.0, 1.0))
    return steps, way


SHADES = {"Glow": lit(GLOW, storm)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from mathutils import noise
    b = Remake("ColossusEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); D = math.radians
    def fr(a, r, z=0, u=0): e, t = P2(a, 1), P2(a + math.pi / 2, 1); return face(e * r + t * u + Vector((0, 0, z)), t, Vector(Z), e)
    def zt(q, ch, prof, n=48, o=0): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    def zs(q, ch, prof, n=48, o=0): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof])
    rr = random.Random(12)
    C0 = Vector((0, 0, .55)); RX, RY, RZ = 4.55, 4.35, 4.75
    def rv(): return Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
    # ---- the boulder: broken into blocks along its cracks, each block with flat broken faces
    S = []
    for i in range(24):
        y = 1 - 2 * (i + .5) / 24; q = math.sqrt(1 - y * y); g = i * 2.39996; S.append((Vector((math.cos(g) * q, math.sin(g) * q, y)) + rv() * .22).normalized())
    FACETS = [(rv(), rr.uniform(.80, 1.02)) for _ in range(46)]
    def body(bm):
        for v in bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)["verts"]:
            d = v.co.normalized(); k = 1.06 + .10 * noise.noise(d * 2.2) + .07 * noise.noise(d * 5.3); v.co = Vector((d.x * RX * k, d.y * RY * k, d.z * RZ * k)) + C0
    sc = lambda d: Vector((d.x * RX, d.y * RY, d.z * RZ))
    WIDE = Vector((.45, .85, .25)).normalized()  # the side the strike went in: its crack gapes
    GONE = sorted(range(len(S)), key=lambda i: (S[i] - WIDE).length)[:2]
    for i, s in enumerate(S):
        if i in GONE: continue
        planes = []
        for j, o in enumerate(S):
            if i == j or (o - s).length > 1.25: continue
            m = (o + s) / 2; n = Vector(((o - s).x / RX, (o - s).y / RY, (o - s).z / RZ)).normalized(); w = max(0, 1 - (m.normalized() - WIDE).length / 1.0, .95 - (m.normalized() - Vector((.45, -.85, .2)).normalized()).length / .95)
            planes.append((sc(m) + C0 - n * (rr.uniform(.10, .19) + .30 * w), n))
        for n, k in FACETS:
            if n.dot(s) > .55: planes.append((sc(n * k) + C0, Vector((n.x / RX, n.y / RY, n.z / RZ)).normalized()))
        shard(p, "Rock", body, planes)
    core = b.node("core", (0, 0, 0), None, 0)
    for v in bmesh.ops.create_icosphere(core.mesh["Glow"], subdivisions=4, radius=1)["verts"]: d = v.co.normalized(); v.co = Vector((d.x * RX * .74, d.y * RY * .74, d.z * RZ * .74)) + C0
    # black splinters stand across the open wound, so the light shows only through the gaps between them
    rw = random.Random(31)
    side = WIDE.cross(Vector(Z)).normalized(); up = side.cross(WIDE).normalized()
    for k, (u, v, turn) in enumerate(((-1.5, 0.7, 0.5), (0.3, -0.9, 2.0), (1.6, 0.9, 1.1), (-0.5, -0.1, 2.7), (0.9, 2.0, 0.1), (-1.0, -1.9, 1.6))):
        at = sc((WIDE + side * u / 4.5 + up * v / 4.5).normalized() * 0.93) + C0
        along = side * math.cos(turn) + up * math.sin(turn); across = WIDE.cross(along).normalized(); w = rw.uniform(0.28, 0.4)
        pipe(p, "Rock", [at - along * 1.15, at + across * 0.25 + WIDE * 0.3, at + along * 1.15], lambda t, w=w: w * (1 - 0.75 * abs(2 * t - 1)) + 0.04, 4, 2)
    # loose splinters of rock that still hang in the cracks
    def cube(bm): bmesh.ops.create_cube(bm, size=2)
    for i in range(34):
        d = rv(); at = sc(d * rr.uniform(.97, 1.06)) + C0
        if at.z < -3.0 or abs(at.z - 5.0) < .2: continue
        s_ = rr.uniform(.22, .5)
        def mk(bm, at=at, s_=s_): bmesh.ops.create_cube(bm, size=s_ * 2, matrix=Matrix.Translation(at) @ Matrix.Rotation(rr.random() * 6, 4, rv()))
        shard(p, "Rock", mk, [(at + n * s_ * rr.uniform(.3, .7), n) for n in (rv(), rv(), rv(), rv(), rv())])
    # ---- petrified lightning: knobby tubes of glass that split again and again
    gl = b.node("glass", (0, 0, 0), None, 0)
    def clampv(v): return Vector((max(-6.8, min(6.8, v.x)), max(-6.8, min(6.8, v.y)), max(-5.0, min(6.85, v.z))))
    def root(a, d, L, r, depth, n=6):
        pts = [Vector(a)]; d = Vector(d).normalized()
        for i in range(n): d = (d + rv() * .28).normalized() if i else d; pts.append(clampv(pts[-1] + (d + rv() * (.55 if i % 2 else .2)).normalized() * (L / n)))
        ph = rr.random() * 9; pipe(gl, "Glow", pts, lambda t: r * (1 - (.62 if depth == 2 else .82) * t) * (1 + .28 * math.sin(t * 23 + ph) * math.sin(t * 57 + ph)), 6, 1)
        if depth > 0:
            for k in (2, 4):
                side = d.cross(rv()).normalized(); root(pts[k], (pts[k + 1] - pts[k]).normalized() + side * 1.15, L * rr.uniform(.4, .55), r * (1 - .78 * k / n) * .85, depth - 1, 5)
    for d_, L, r in (((.95, .45, .45), 4.7, .82), ((-.95, .2, .35), 4.6, .78), ((.85, -.55, .15), 4.4, .7), ((-.35, -.95, .3), 4.4, .7), ((-.6, .75, -.05), 4.2, .62), ((.2, .98, -.15), 3.0, .44)):
        d_ = Vector(d_).normalized(); root(sc(d_ * .70) + C0, d_, L, r, 2)
    # a nest of crystal glass stands in the open wound
    for i in range(9):
        d_ = (WIDE + rv() * .34).normalized(); a_ = sc(d_ * .62) + C0; e_ = clampv(sc((d_ + rv() * .25).normalized() * rr.uniform(.95, 1.16)) + C0); pipe(gl, "Glow", [a_, a_.lerp(e_, .55) + rv() * .3, e_], lambda t: .30 * (1 - .9 * t), 6, 1)
    root(sc(Vector((.4, -.85, .25)).normalized() * .72) + C0, (.55, -.8, .3), 3.6, .55, 2)
    # two trunks at the free end that bend toward each other: the spark jumps between their tips
    TIPS = []
    for s_ in (-1, 1):
        pts = [Vector((s_ * 1.3, s_ * .3, 3.9)), Vector((s_ * 2.3, s_ * .55, 5.05)), Vector((s_ * 2.05, s_ * .25, 5.95)), Vector((s_ * 1.55, s_ * .5, 6.3)), Vector((s_ * .95, s_ * .12, 6.55))]
        pipe(gl, "Glow", pts, lambda t: .56 * (1 - .8 * t) * (1 + .2 * math.sin(t * 40)), 7, 3); TIPS.append(list(pts[-1]))
        root(pts[1], (s_ * .9, s_ * .5, .25), 1.6, .24, 1, 5); root(pts[2], (s_ * .3, -s_ * .9, .5), 1.2, .18, 0, 5)
    # runners of glass that creep over the face of the stone
    for i in range(8):
        d = rv() if i > 3 else (WIDE + rv() * .5).normalized(); pts = []; h = d.cross(rv()).normalized()
        for k in range(8):
            d = (d + h * .17 + rv() * .12).normalized(); pts.append(sc(d * 1.015) + C0)
        if min(q.z for q in pts) < -3.2: continue
        pipe(gl, "Glow", pts, lambda t: .13 * (1 - .8 * t) + .02, 5, 2)
    # loose shards of the boulder that the charge holds in the air around the free end
    rs = random.Random(9)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        r = 5.6 + 0.7 * rs.random()
        q = b.node(f"shard{i}", (math.cos(a) * r, math.sin(a) * r, 2.6 + 2.6 * (i % 3) * 0.6 + rs.uniform(-0.3, 0.3)), (rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(0, 6)), 0.04)
        w = rs.uniform(0.5, 0.85)
        o = [(-w, -w * 0.6), (w * 0.3, -w), (w, -w * 0.1), (w * 0.4, w * 0.9), (-w * 0.7, w * 0.5)]
        q.slab("Rock", frame((0, 0, -0.25), X, Y), o, 0.55, 0.14)
    b.spots["tips"] = TIPS
    # ---- the foot: a dark plate with bolts and an earthing ring of copper
    zs(p, "Hardware", [(-7, 5.3), (-6.75, 5.75), (-6.3, 5.75), (-6.05, 5.2)], 8, D(22.5))
    zt(p, "Copper", [(-6.1, 4.3), (-6.1, 4.85), (-5.9, 4.85), (-5.9, 4.3)], 48)
    for i in range(16):
        a = D(22.5 * i + 11); p.bolt(frame(P2(a, 4.57, -5.92), X, Y), 0, 0, 0, .17)
    for i in range(8):
        a = D(45 * i); p.bolt(frame(P2(a + D(22.5), 5.0, -6.08), X, Y), 0, 0, 0, .22); stripes(p, fr(a, 5.33, -6.52), 2.7, .4, 4, "Secondary")
    # the cup under the stone: blue steel, with a ring of heat fins
    zs(p, "Hardware", [(-6.05, 3.5), (-5.0, 3.3), (-4.2, 3.7), (-3.55, 3.9)], 32)
    for i in range(32): p.slab("Secondary", fr(D(11.25 * i), 3.25, -5.0), box(-.12, -.75, .12, .75), .65, .04)
    zt(p, "Primary", [(-4.25, 3.5), (-4.25, 4.15), (-3.95, 4.35), (-3.55, 4.15), (-3.55, 3.5)]); zt(p, "Accent", [(-4.0, 4.2), (-4.0, 4.47), (-3.8, 4.47), (-3.8, 4.2)])
    for i in range(20): p.rivet(fr(D(18 * i + 9), 4.3, -3.75), 0, 0, 0, .13)
    # ---- the copper winding: thick turns around the waist of the stone, held apart by combs
    for k, z in enumerate((-3.0, -2.48, -1.96, -1.44)):
        R_ = [4.82, 5.12, 5.3, 5.36][k]; zt(p, "Copper", [(z - .2, R_ - .14), (z - .2, R_ + .14), (z - .1, R_ + .22), (z + .1, R_ + .22), (z + .2, R_ + .14), (z + .2, R_ - .14)], 56)
    for i in range(12):
        a = D(30 * i + 15); p.slab("Ivory", fr(a, 4.9, -2.22), [(-.2, -1.05), (.2, -1.05), (.2, 1.05), (-.2, 1.05)], .75, .07)
        for z in (-3.0, -2.48, -1.96, -1.44): p.slab("Hardware", fr(a, 5.62, z), box(-.27, -.08, .27, .08), .14, .02)
        p.rivet(fr(a, 5.66, -.95), 0, -.2, 0, .12)
    # ---- four claws of blue steel rise from the foot, through porcelain insulators, and bite into the stone
    for i in range(4):
        a = D(90 * i + 15); e, t = P2(a, 1), P2(a + math.pi / 2, 1); at = lambda r, z, u=0: e * r + t * u + Vector((0, 0, z))
        prof = [(4.5, -6.2), (6.0, -5.2), (6.3, -3.0), (6.1, -1.5), (5.45, -.4), (4.6, .35)]
        for u in (-.45, .45): pipe(p, "Hardware", [at(r - .25, z, u) for r, z in prof], .26, 8, 4)
        for (r0, z0), (r1, z1), w in zip(prof, prof[1:], (1.6, 1.5, 1.4, 1.2, .95)):
            a0, a1 = at(r0, z0), at(r1, z1); d = (a1 - a0).normalized(); n = t.cross(d); n = n if n.dot(e) > 0 else -n; L = (a1 - a0).length; f = face((a0 + a1) / 2 + n * .02, t, d, n)
            p.slab("Primary", f, box(-w / 2, -L * .42, w / 2, L * .42, .25), .34, .09); p.band("Accent", f, box(-w / 2, -L * .42, w / 2, L * .42, .25), .1, .26, .34, .1)
            for sx in (-1, 1):
                for sy in (-1, 1): p.bolt(f, sx * (w / 2 - .42), sy * (L * .42 - .42), .34, .13)
            spun(p, "Secondary", a0 - t * (w / 2 - .1), a0 + t * (w / 2 - .1), [(0, .3), (.1, .4), (.9, .4), (1, .3)], 14)
            for s_ in (-1, 1): spun(p, "Detail", a0 + t * s_ * (w / 2 - .15), a0 + t * s_ * (w / 2 + .12), [(0, .22), (1, .18)], 6)
        tip = at(4.6, .35)
        spun(p, "Secondary", tip - t * .65, tip + t * .65, [(0, .34), (.15, .46), (.85, .46), (1, .34)], 16)
        for u in (-.42, 0, .42): pipe(p, "Accent", [at(4.65, .35, u), at(4.1, .75, u * 1.15), at(3.6, .65, u * 1.25)], lambda q: .24 * (1 - .75 * q), 6, 4)
        # insulator: porcelain sheds between the claw and the winding
        for k in range(4): spun(p, "Ivory", at(5.35 + .22 * k, -.75), at(5.35 + .22 * k + .17, -.75), [(0, .3), (.3, .62 - .03 * k), (1, .35)], 18)
        spun(p, "Copper", at(5.1, -.75), at(6.5, -.75), [(0, .2), (1, .2)], 10); spun(p, "Copper", at(6.35, -.75), at(6.6, -.75), [(0, .36), (1, .3)], 6)
        braid(p, [at(6.55, -.75), at(6.75, -1.5), at(6.4, -2.9, 1.0), at(5.45, -3.0, 1.3)], .17, "Copper", "Hardware")
        braid(p, [at(4.6, -5.95, 1.2), at(5.6, -5.3, 1.45), at(5.2, -4.0, 1.2), at(4.2, -3.8, 1.1)], .2, "Accent", "Copper")
    # ---- between the claws: a gauge, a rating plate, two terminal boxes
    gauge(p, fr(D(60), 4.95, -4.75), .95, "Copper"); label(p, fr(D(240), 4.55, -4.8), 2.2, 1.2, "Accent", 4, 3)
    spun(p, "Hardware", P2(D(60), 3.3, -4.75), P2(D(60), 4.85, -4.75), [(0, .5), (1, .5)], 14)
    spun(p, "Hardware", P2(D(240), 3.3, -4.8), P2(D(240), 4.6, -4.8), [(0, .5), (1, .5)], 14)
    for a in (D(330), D(150)):
        f = fr(a, 3.9, -4.85); p.slab("Primary", f, box(-1.1, -.8, 1.1, .8, .2), .8, .12)
        for u in (-.6, 0, .6): spun(p, "Copper", P2(a, 4.6, -4.55) + P2(a + D(90), u), P2(a, 5.25, -4.55) + P2(a + D(90), u), [(0, .2), (.5, .2), (.55, .13), (1, .11)], 8)
        for u in (-.75, .75): p.bolt(f, u, -.45, .8, .15)
        stripes(p, f @ Matrix.Translation((0, -.3, .8)), 1.0, .5, 3, "Accent")
    b.shine = dict(Primary=(.45, .32), Secondary=(.85, .3), Accent=(.92, .28), Hardware=(.65, .42), Detail=(.9, .26), Rock=(.25, .5), Copper=(.93, .27), Ivory=(.1, .25))


    return b
