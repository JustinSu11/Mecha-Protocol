"""GodEmp, "Hush". Hush (GodEmp, Pilgrim): an incense ball. A pierced shell of gold and jade, open in floating pieces, three gimbal rings that keep the bowl level. Mint light. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(Primary="#127856", Secondary="#0a3c36", Accent="#c99732", Hardware="#141416", Detail="#f4d488", Copper="#d8743a", Gold="#efb83e", Ivory="#ddd2b4")
MESHES = {
    "Primary.HaloA": [("petal*", ("Primary", "Secondary", "Hardware", "Void", "Foam")), ("crown", ("Primary", "Secondary", "Hardware", "Void", "Foam")), ("seal*", ("Primary", "Secondary", "Hardware", "Void", "Foam"))],
    "Accent.HaloA": [("petal*", ("Accent", "Gold", "Copper", "Detail", "Ivory", "Red", "Rock")), ("crown", ("Accent", "Gold", "Copper", "Detail", "Ivory", "Red", "Rock")), ("seal*", ("Accent", "Gold", "Copper", "Detail", "Ivory", "Red", "Rock"))],
    "Accent.HaloB": [("ring*", None)],
    "Primary": [("*", ("Primary", "Secondary", "Hardware", "Void", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Detail", "Ivory", "Red", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#c2ffdc"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def incense(at):
    """The mint light: a small pale heart, dark green curls of mist around it, a slow swirl on the bowl."""
    p = Vector(at)
    r = math.hypot(p.x, p.y)
    if p.z > 0.2 and r < 2.3:
        d = (p - Vector((0, 0, 2.05))).length
        if d < 1.45:  # the heart: white-hot, with soft green patches
            steps = ((0.12, 0.85, 0.48), (0.55, 1.0, 0.78), (0.98, 1.0, 0.95))
            return steps, 0.8 + 0.9 * noise.noise(p * 1.7)
        steps = ((0.0, 0.1, 0.06), (0.0, 0.3, 0.17), (0.03, 0.62, 0.34), (0.5, 1.0, 0.75))
        return steps, 0.36 + 0.9 * noise.noise(p * 1.1)
    if r < 2.2:
        a = math.atan2(p.y, p.x) + r * 1.8
        s = 0.5 + 0.5 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, r * 1.6)))
        steps = ((0.0, 0.2, 0.12), (0.04, 0.62, 0.36), (0.6, 1.0, 0.82))
        return steps, (s - 0.35) * 2.4
    return ((0.1, 0.55, 0.34), (0.75, 1.0, 0.86)), 0.8


SHADES = {"Glow": lit(GLOW, incense)}


def build():
    b = Remake("GodEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    C = Vector((0, 0, .1)); R = 5.75; rad = math.radians
    def S(lo, la, r=R): return C + Vector((math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))) * r
    def strap(q, ch, pts, w, th, c=.09):
        "a flat band that lies on the ball: w across, th out"
        rings = []; m = len(pts)
        for i, pt in enumerate(pts):
            t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized(); n = (pt - C).normalized(); n = (n - t * n.dot(t)).normalized(); s = t.cross(n)
            rings.append([tuple(pt + s * x + n * y) for x, y in ((-w/2, -th/2 + c), (-w/2, th/2 - c), (-w/2 + c, th/2), (w/2 - c, th/2), (w/2, th/2 - c), (w/2, -th/2 + c), (w/2 - c, -th/2), (-w/2 + c, -th/2))])
        q.loft(ch, FLAT, rings)
    def radial(lo, la, r=R):
        n = (S(lo, la) - C).normalized(); u = Vector((-math.sin(lo), math.cos(lo), 0)); return frame(C + n * r, u, n.cross(u))
    def flower(q, fr, r, k=8):
        "a jade medallion: gold dish, ivory petals, jade eye"
        o = fr @ Vector((0, 0, 0)); n = (fr.to_3x3() @ Vector((0, 0, 1))).normalized()
        spun(q, "Gold", o - n * .2, o + n * .26, [(0, r * .8), (.4, r), (.75, r), (1, r * .82)], 24); spun(q, "Secondary", o + n * .2, o + n * .34, [(0, r * .76), (1, r * .7)], 24)
        for i in range(k):
            m = fr @ Matrix.Rotation(TAU * i / k, 4, "Z") @ Matrix.Translation((0, 0, .3)); q.slab("Ivory", m, [(r * .16, 0), (r * .42, -r * .17), (r * .70, -r * .09), (r * .76, 0), (r * .70, r * .09), (r * .42, r * .17)], .16, .04); q.rivet(fr @ Matrix.Rotation(TAU * (i + .5) / k, 4, "Z"), r * .88, 0, .25, .1)
        spun(q, "Gold", o + n * .3, o + n * .54, [(0, r * .26), (.6, r * .24), (1, r * .15)], 16); spun(q, "Primary", o + n * .5, o + n * .78, [(0, r * .16), (.5, r * .13), (1, r * .03)], 12)
    def panel(q, lc, h0, h1, la0, la1, r=R, step=.62, fr=.56, medal=1.25):
        "one piece of the pierced shell: a jade frame, a gold lining, a lattice with knots, a medallion"
        H = lambda u: h0 + (h1 - h0) * u ** 2
        at = lambda u, v, rr=r: S(lc + v * H(u), la0 + (la1 - la0) * u, rr)
        edge = lambda k: [at(i / 16, -k) for i in range(17)] + [at(1, -k + 2 * k * i / 10) for i in range(1, 10)] + [at(1 - i / 16, k) for i in range(17)] + [at(0, k - 2 * k * i / 10) for i in range(1, 11)]
        strap(q, "Primary", edge(1), fr, .46); strap(q, "Gold", [C + (x - C) * (1 + .29 / r) for x in edge(1)], .16, .14, .03); strap(q, "Gold", [C + (x - C) * (1 - .05 / r) for x in edge(.80)], .24, .3, .05)
        for i in range(1, 6):
            for v in (-1, 1): q.rivet(radial(lc + v * H(i / 6), la0 + (la1 - la0) * i / 6, r + .27), 0, 0, 0, .13)
        for sg in (1, -1):
            c = -3.0
            while c < 3.0:
                seg = [(u, c + sg * 2.1 * u) for u in [i / 24 for i in range(25)] if abs(c + sg * 2.1 * u) <= .84 and .04 < u < .96]
                if len(seg) > 2: pipe(q, "Gold", [at(u, v, r - .06 + .04 * sg) for u, v in seg[::2] + ([seg[-1]] if len(seg) % 2 == 0 else [])], .11, 4, 1)
                c += step
        for i in range(1, 6):
            for j in (-2, -1, 0, 1, 2):
                u, v = i / 6, j * .34 + (.17 if i % 2 else 0)
                if abs(v) < .75 and (abs(u - .5) > .2 or abs(v) > .42): o = at(u, v, r - .1); spun(q, "Ivory" if (i + j) % 2 else "Primary", o, o + (o - C).normalized() * .34, [(0, .22), (.6, .24), (1, .08)], 8)
        if medal: flower(q, radial(lc, (la0 + la1) / 2 - .02, r + .05), medal)
    def backing(q, lc, h0, h1, la0, la1, r, ch="Secondary"):
        "a dark lacquer sheet behind the piercing, so the gold lace stands out"
        rows = []
        for i in range(9):
            u = i / 8; H = h0 + (h1 - h0) * u ** 2
            rows.append([S(lc + (-1 + j / 4) * H * .94, la0 + (la1 - la0) * u, r) for j in range(9)])
        rings = [[tuple(x) for x in row] + [tuple(C + (x - C) * (1 - .14 / r)) for x in row[::-1]] for row in rows]
        q.loft(ch, FLAT, rings)
    # ---- the lower half: six pierced panels, fixed, held by ribs
    for i in range(6):
        lc = rad(90 + 60 * i); panel(p, lc, rad(19), rad(23), rad(-58), rad(-20), medal=1.0); backing(p, lc, rad(19), rad(23), rad(-58), rad(-20), R - .42, "Hardware")
        lr = lc + rad(30); rib = [S(lr, rad(-72 + 58 * k / 14), R - .12) for k in range(15)]; strap(p, "Accent", rib, .52, .42); strap(p, "Hardware", [C + (x - C) * (1 - .34 / R) for x in rib], .8, .3)
        for k in (2, 7, 12): f = radial(lr, rad(-72 + 58 * k / 14), R + .02); o = f @ Vector((0, 0, 0)); n = (o - C).normalized(); spun(p, "Gold", o, o + n * .24, [(0, .36), (.7, .33), (1, .24)], 12); spun(p, "Primary", o + n * .2, o + n * .48, [(0, .22), (.6, .18), (1, .05)], 10)
    # ---- the lip of the lower half carries the coil that makes it an EMP: eight windings of copper between jade clamps
    LA = rad(-13); RR = R * math.cos(LA) + .12; ZL = C.z + R * math.sin(LA)
    rp = lambda a, r=RR, z=ZL: Vector((math.cos(a) * r, math.sin(a) * r, z))
    pipe(p, "Hardware", [rp(TAU * i / 64) for i in range(49)], .34, 10, 1)
    pipe(p, "Gold", [rp(TAU * i / 64, RR - .1, ZL - .55) for i in range(49)], .17, 8, 1); pipe(p, "Ivory", [rp(TAU * i / 64, RR - .55, ZL + .15) for i in range(49)], .2, 8, 1)
    for k in range(8):
        a0 = TAU * k / 8 + rad(0); pts = []
        n = 13 * 8
        for i in range(n + 1):
            u = i / n; a = a0 + rad(6) + rad(33) * u; th = u * 13 * TAU; e = Vector((math.cos(a), math.sin(a), 0)); pts.append(rp(a) + e * math.cos(th) * .5 + Vector((0, 0, math.sin(th) * .5)))
        pipe(p, "Copper", pts, .12, 4, 1)
        a = a0; e = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0))
        tube_ = [rp(a - rad(4.5) + rad(9) * i / 4) for i in range(5)]; 
        for off, w, ch in ((0, 1.0, "Primary"),):
            fr = face(rp(a) + e * .5, t, Vector(Z), e); p.slab(ch, fr, box(-.5, -.75, .5, .75, .2), .38, .08); p.slab("Gold", fr @ Matrix.Translation((0, 0, .36)), box(-.3, -.5, .3, .5, .15), .14, .04)
            for y in (-.55, .55): p.bolt(fr, 0, y, .4, .15)
            p.slab(ch, frame(rp(a) + Vector((0, 0, .5)), e, t), box(-.55, -.5, .55, .5, .2), .2, .05)
    # pivot posts of the outer gimbal stand on the lip at both sides
    for s in (1, -1):
        spun(p, "Gold", (s * 5.62, 0, ZL), (s * 5.45, 0, C.z + .1), [(0, .5), (.15, .36), (.85, .3), (1, .42)], 14)
        spun(p, "Hardware", (s * 4.85, 0, C.z), (s * 5.85, 0, C.z), [(0, .3), (.3, .34), (.35, .6), (.8, .66), (1, .45)], 16); spun(p, "Primary", (s * 5.8, 0, C.z), (s * 6.15, 0, C.z), [(0, .42), (.6, .34), (1, .12)], 16); boltring(p, (s * 5.82, 0, C.z), Y if s > 0 else (0, -1, 0), Z, .52, 6, .09)
    # ---- the stand: an octagon foot, a coil on a stem, lotus leaves that carry the ball, four jade cells around it
    def zt(q, ch, prof, n=32): spun(q, ch, (0, 0, prof[0][0]), (0, 0, prof[-1][0]), [((z - prof[0][0]) / (prof[-1][0] - prof[0][0]), r) for z, r in prof], n)
    zt(p, "Hardware", [(-7, 4.5), (-6.55, 4.6), (-6.35, 4.2)], 8); zt(p, "Gold", [(-6.4, 3.7), (-6.15, 3.75), (-6.0, 3.3)], 32); zt(p, "Secondary", [(-6.05, 2.6), (-5.8, 2.3), (-5.55, 1.6), (-5.2, 1.5)], 24); zt(p, "Gold", [(-5.75, 1.3), (-5.55, 2.1), (-5.35, 1.3)], 24)
    for i in range(8):
        a = TAU * i / 8; p.bolt(frame(rp(a, 4.0, -6.38), X, Y), 0, 0, 0, .24)
        pts = [rp(a, 1.6, -6.0), rp(a, 3.0, -5.85), rp(a, 3.9, -5.0), rp(a, 4.25, -3.75)]
        p.horn("Primary" if i % 2 == 0 else "Gold", pts, [.45, .75, .5, .07], 8, .45, Vector((-math.sin(a), math.cos(a), 0))); p.horn("Gold" if i % 2 == 0 else "Ivory", [x + Vector((math.cos(a) * .25, math.sin(a) * .25, -.05)) for x in pts], [.14, .2, .16, .05], 6)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; o = rp(a, 4.0, -6.4); up = o + Vector((0, 0, 1.75))
        spun(p, "Primary", o, up, [(0, .62), (.1, .72), (.2, .6), (.8, .6), (.9, .72), (1, .5)], 16)
        for z in (.45, .75, 1.05): spun(p, "Gold", o + Vector((0, 0, z)), o + Vector((0, 0, z + .14)), [(0, .68), (.5, .72), (1, .68)], 16)
        spun(p, "Ivory", up, up + Vector((0, 0, .28)), [(0, .3), (1, .22)], 10); spun(b.node("tips") if i == 0 else tips_, "Glow", up + Vector((0, 0, .25)), up + Vector((0, 0, .6)), [(0, .2), (.6, .18), (1, .05)], 10)
        if i == 0: tips_ = b.nodes[-1][1]
        pipe(p, "Copper", [up + Vector((0, 0, .1)), rp(a, 4.7, -3.9), rp(a, 5.2, -2.6), rp(a, RR - .1, ZL - .4)], .17, 7, 4)
    # ---- three gimbal rings, each a node, horizontal at rest
    for k, (r, piv) in enumerate(((4.55, 0), (3.75, 1), (2.95, 0))):
        q = b.node(f"ring{k}", tuple(C)); O = lambda a, rr, z=0: Vector((math.cos(a) * rr, math.sin(a) * rr, z))
        pr = [(-.3, r - .22), (-.3, r + .12), (-.18, r + .24), (.18, r + .24), (.3, r + .12), (.3, r - .22), (.2, r - .3), (-.2, r - .3)]
        q.loft("Gold", FLAT, [[tuple(O(TAU * i / 64, rr, z)) for i in range(48)] for z, rr in pr + pr[:1]], False)
        for s in (.34, -.34): pipe(q, "Ivory" if k == 1 else "Primary", [O(TAU * i / 64, r, s) for i in range(49)], .09, 6, 1)
        n = 20 - 3 * k
        for i in range(n):
            a = TAU * (i + .5) / n; e = O(a, 1); t = O(a + math.pi / 2, 1); fr = face(e * (r + .22), t, Vector(Z), e)
            if i % 2: q.slab("Primary", fr, [(-.34, 0), (0, -.19), (.34, 0), (0, .19)], .14, .04); q.rivet(fr, 0, 0, .14, .08)
            else: q.rivet(fr, 0, 0, .02, .13)
            q.rivet(frame(e * r + Vector((0, 0, .29)), X, Y), 0, 0, 0, .09)
        for s in (1, -1):
            d = Vector((s, 0, 0)) if piv == 0 else Vector((0, s, 0)); spun(q, "Hardware", d * (r - .05), d * (r + .55), [(0, .26), (.6, .26), (1, .16)], 12)
            spun(q, "Primary", d * (r - .34), d * (r + .34), [(0, .3), (.15, .42), (.85, .42), (1, .3)], 14); spun(q, "Ivory", d * (r - .46), d * (r - .32), [(0, .18), (1, .26)], 10)
    # ---- the bowl, always level
    q = b.node("bowl", tuple(C))
    def bz(ch, prof, n=40): q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof], False)
    bz("Primary", [(-1.75, .3), (-1.65, 1.2), (-1.2, 2.0), (-.55, 2.42), (.05, 2.45)]); bz("Gold", [(.05, 2.45), (.12, 2.68), (.34, 2.68), (.42, 2.5), (.34, 2.18), (-.05, 2.05)]); bz("Secondary", [(-.05, 2.05), (-.8, 1.6), (-1.1, .2)]); bz("Gold", [(-2.05, .5), (-1.9, 1.05), (-1.65, 1.1), (-1.55, .6)], 24)
    for i in range(12):
        a = TAU * i / 12; q.horn("Gold", [Vector((math.cos(a) * r, math.sin(a) * r, z)) for z, r in ((-1.75, .85), (-1.25, 2.08), (-.45, 2.55), (.05, 2.55))], [.1, .14, .12, .08], 6)
        a += TAU / 24; e = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-e.y, e.x, 0)); fr = face(e * 2.34 + Vector((0, 0, -.4)), t, Vector(Z), e); q.slab("Ivory", fr, [(-.22, 0), (0, -.34), (.22, 0), (0, .34)], .14, .04)
        q.horn("Gold", [e * 2.55 + Vector((0, 0, .34)), e * 2.62 + Vector((0, 0, .75)), e * 2.28 + Vector((0, 0, 1.1))], [.16, .12, .04], 6)
    for s in (1, -1): spun(q, "Hardware", (0, s * 2.3, 0), (0, s * 3.05, 0), [(0, .24), (1, .2)], 10)
    spun(q, "Glow", (0, 0, -.1), (0, 0, .2), [(0, 2.08), (.5, 1.9), (1, 1.2)], 40)
    o = b.node("orb", tuple(C + Vector((0, 0, 1.95)))); bmesh.ops.create_icosphere(o.mesh["Glow"], subdivisions=3, radius=1.3)
    # curls of mist wind around the heart, with gaps between them
    rc = random.Random(21)
    for i in range(9):
        n = Vector((rc.gauss(0, 1), rc.gauss(0, 1), rc.gauss(0, 1))).normalized()
        u = n.orthogonal().normalized(); v = n.cross(u); a0 = rc.uniform(0, TAU); sweep = rc.uniform(2.0, 3.4); R_ = 1.65 + 0.45 * i / 8
        pts = [(u * math.cos(a0 + sweep * k / 9) + v * math.sin(a0 + sweep * k / 9)) * (R_ * (1 + 0.12 * math.sin(k * 0.9 + i))) + n * 0.3 * math.sin(k * 0.7) for k in range(10)]
        pipe(o, "Glow", pts, lambda t: 0.02 + 0.12 * math.sin(math.pi * t), 5, 1)
    # ---- the upper half has come away: six petals and a crown medallion, each afloat
    for i in range(6):
        lc = rad(90 + 60 * i); q = b.node(f"petal{i}", tuple(C)); shift = C
        start = {c: len(bm.verts) for c, bm in q.mesh.items()}
        panel(q, lc, rad(13.5), rad(9), rad(25), rad(60), r=R + .1, step=.85, fr=.46, medal=.72); backing(q, lc, rad(13.5), rad(9), rad(25), rad(60), R - .3)
        tip = S(lc, rad(55), R + .2); n = (tip - C).normalized(); q.horn("Gold", [tip, S(lc, rad(61), R + .45), S(lc, rad(65), R + .9)], [.3, .2, .05], 8); spun(q, "Primary", tip, tip + n * .6, [(0, .3), (.6, .26), (1, .06)], 10)
        for s in (-1, 1): q.horn("Gold", [S(lc + s * rad(12), rad(26), R + .2), S(lc + s * rad(18), rad(22), R + .35), S(lc + s * rad(17), rad(30), R + .6)], [.2, .13, .04], 6)
        for c, bm in q.mesh.items():
            for v in list(bm.verts)[start[c]:]: v.co -= C
    q = b.node("crown", tuple(C))
    start = {c: len(bm.verts) for c, bm in q.mesh.items()}
    strap(q, "Primary", [S(TAU * i / 36, rad(69), R + .2) for i in range(37)], .46, .42); strap(q, "Gold", [S(TAU * i / 36, rad(76), R + .2) for i in range(37)], .2, .25)
    for i in range(12):
        a = TAU * i / 12; pipe(q, "Gold", [S(a + .55 * k / 6, rad(69 + 20 * k / 6), R + .15) for k in range(7)], .1, 5, 1); pipe(q, "Gold", [S(a - .55 * k / 6, rad(69 + 20 * k / 6), R + .15) for k in range(7)], .1, 5, 1)
        q.rivet(radial(a, rad(69), R + .42), 0, 0, 0, .13)
        q.horn("Gold" if i % 2 else "Ivory", [S(a, rad(68), R + .25), S(a, rad(62), R + .45)], [.22, .04], 6)
    flower(q, frame(C + Vector((0, 0, R + .2)), X, Y), 1.25, 10)
    for c, bm in q.mesh.items():
        for v in list(bm.verts)[start[c]:]: v.co -= C
    # ---- prayer tablets that circle in the gap
    rr = random.Random(4)
    for i in range(6):
        a_ = rad(90 + 60 * i + 8); q = b.node(f"seal{i}", tuple(S(a_, rad(-30) + rad(5) * (i % 2), 6.55))); q.slab("Gold", frame((0, 0, -.1), X, Z), box(-.55, -.95, .55, .95, .2), .14, .04)
        for s in (1, -1):
            fr = frame((0, -.03 if s > 0 else .03, -.1), (s, 0, 0), Z) if False else frame((0, -s * .12, 0), (s, 0, 0), Z)
            q.slab("Ivory", fr, box(-.4, -.8, .4, .8, .14), .1, .03)
            for j in range(5):  # five level bars that get shorter: a sound that dies away
                w = .27 - .055 * j; q.slab("Secondary", fr @ Matrix.Translation((0, .52 - .26 * j, .09)), box(-w, -.045, w, .045), .06, .012)
        spun(q, "Primary", (0, 0, .95), (0, 0, 1.3), [(0, .2), (.6, .16), (1, .04)], 8); spun(q, "Primary", (0, 0, -.95), (0, 0, -1.25), [(0, .16), (1, .05)], 8)
    for name_, part_, _, _ in b.nodes:
        if name_.startswith("seal"):
            turn_ = Matrix.Rotation(rad(90 + 60 * int(name_[4:]) + 8) + math.pi / 2, 4, "Z")
            for mesh_ in part_.mesh.values():
                bmesh.ops.transform(mesh_, matrix=turn_, verts=mesh_.verts)
    b.spots["C"] = list(C)
    for _, q_, _, _ in b.nodes: q_.bevel = q_.soft = 0
    b.shine = dict(Primary=(.35, .24), Secondary=(.4, .35), Accent=(.9, .3), Detail=(.92, .25), Gold=(.9, .27), Copper=(.9, .28), Ivory=(.1, .42), Hardware=(.6, .45))


    return b
