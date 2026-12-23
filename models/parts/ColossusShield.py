"""ColossusShield, "MountainHeart". Mountain Heart, Living Mountain. A boulder split in two and full of crystals, held by iron clamps with moss-green bronze. y is forward (the split opens that way), z is up"""

from mathutils.kdtree import KDTree

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(Primary="#3f4a5c", Secondary="#0d3538", Accent="#5f9474", Hardware="#1c1e23", Detail="#aab2b6", Rock="#5f6b7a", Gold="#c39a52", Ivory="#e6dcc0", Foam="#63bfae")
MESHES = {
    "Primary": [("*", ("Primary", "Rock"))],
    "Secondary": [("*", ("Secondary", "Foam", "Detail", "Ivory"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow.HaloA": [("float*", None)],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8cfff0"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


# Every crystal corner, with how far it is from root to tip: the colour runs from deep green up to a pale tip.
CUT = []
STEPS = [(0.0, 0.10, 0.07), (0.0, 0.30, 0.21), (0.01, 0.56, 0.43), (0.10, 0.84, 0.68), (0.36, 0.98, 0.84), (0.92, 1.0, 0.98)]


def crystals(point, facing):
    """Cut stones: every facet has its own corners, so it has one light or dark side of its own; deep green at the root."""
    at = Vector((point.x / 0.973, point.y / 0.982, point.z))
    tip = 0.6
    if CUT:
        if not TREE:
            tree = KDTree(len(CUT))
            for i, (co, _) in enumerate(CUT):
                tree.insert(co, i)
            tree.balance()
            TREE.append(tree)
        _, i, far = TREE[0].find(at)
        if far < 0.3:
            tip = CUT[i][1]
    side = facing.dot(Vector((-0.55, 0.62, 0.56)).normalized())
    face = 0.72 if side > 0.6 else 0.42 if side > 0.15 else 0.15 if side > -0.35 else 0.0
    heart = max(0, 1 - (at - Vector((0, 0.8, -1.6))).length / 3.0)
    way = face * (0.4 + 0.6 * tip) + 0.32 * tip**2 + 0.45 * heart * tip
    return lit(GLOW, lambda _: (STEPS, way))(point, facing)


TREE = []
SHADES = {"Glow": crystals}


def build():
    b = Remake("ColossusShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    rr = random.Random(11); V3 = Vector; th = math.radians(16); DA, DB = 4.0, 5.9
    NC = 8; cr = [b.node(f"cr{i}", (0, 0, 0), None, 0) for i in range(NC)]
    def crystal(q, base, d, r, L, tip=.3):
        """A six-sided prism with a pointed end."""
        d = V3(d).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); base = V3(base); t0 = rr.uniform(0, 1); off = u * rr.uniform(-.25, .25) * r + v * rr.uniform(-.25, .25) * r
        ring_ = lambda h, rad, o=V3((0, 0, 0)): [tuple(base + d * h + o + (u * math.cos(TAU * i / 6 + t0) + v * math.sin(TAU * i / 6 + t0)) * rad * (1 if i % 2 else .86)) for i in range(6)]
        low, mid, end = ring_(-.3, r * .8), ring_(L * (1 - tip), r), ring_(L, r * .04, off)
        bm = q.mesh["Glow"]
        for i in range(6):
            j = (i + 1) % 6
            for face in ((low[i], low[j], mid[j], mid[i]), (mid[i], mid[j], end[j], end[i])):
                vs = [bm.verts.new(c) for c in face]
                bm.faces.new(vs)
                for c in face:
                    h = (V3(c) - base).dot(d)
                    CUT.append((V3(c), min(1, max(0, h / L))))
    def cluster(base, n_, spread, count, R, Lm, group, seed_off=0):
        """A bunch of crystals in many sizes, leaning out from one spot."""
        n_ = V3(n_).normalized(); u = n_.orthogonal().normalized(); v = n_.cross(u); base = V3(base)
        for i in range(count):
            k = 0 if i == 0 else math.sqrt((i + .5) / count); a = i * 2.4 + seed_off; off = (u * math.cos(a) + v * math.sin(a)) * k
            d = n_ + off * spread + V3((rr.uniform(-.12, .12), rr.uniform(-.12, .12), rr.uniform(-.12, .12)))
            s = (1.0 - .6 * k) * rr.uniform(.75, 1.15); crystal(cr[(group + (i % 3 == 2)) % NC], base + off * R * 2.2 - n_ * .2, d, R * s + .06, Lm * s * rr.uniform(.8, 1.15) + .25)
    for side, s in enumerate((1, -1)):
        A = V3((s * math.cos(th), -math.sin(th), 0)); U = V3((0, 0, 1)).cross(A).normalized(); W = V3((0, 0, 1)); C = V3((s * 2.1, 0, 0))
        if U.y < 0: U = -U  # U always points to the front
        at = lambda d, r, a: C + A * d + U * math.cos(a) * r + W * math.sin(a) * r
        N = 26; jag = [1 + .055 * math.sin(i * 1.3 + s) + rr.uniform(-.085, .06) for i in range(N)]; J = lambda i: jag[i % N]
        ang = [TAU * i / N for i in range(N)]
        def ringpts(d, r, k=1.0, dj=0.0): return [tuple(at(d + rr.uniform(-dj, dj), r * (1 + (J(i) - 1) * k), a)) for i, a in enumerate(ang)]
        # the shell of rock: rough outside, banded on the broken face, a hollow lined with dark agate inside
        outer = [(0, DB), (.9, DB * 1.0), (1.9, DB * .91), (2.8, DB * .75), (3.5, DB * .53), (DA, 1.5)]
        p.loft("Primary", FLAT, [ringpts(d, r * rr.uniform(.99, 1.0), 1, .22 if d else 0) for d, r in outer] + [ringpts(DA + .05, .25, 1), ringpts(DA - .35, .12, 1)] + [ringpts(min(d, DA - .45), r - .4, 1) for d, r in outer[::-1]], False)
        bands = [("Rock", DB, 5.25, 0), ("Ivory", 5.25, 4.95, -.07), ("Secondary", 4.95, 4.6, .02), ("Gold", 4.6, 4.45, -.1), ("Hardware", 4.45, 4.22, 0), ("Ivory", 4.22, 4.1, -.14), ("Secondary", 4.1, 3.75, -.02)]
        wob = lambda r0, a, i: r0 * (1 + (J(i) - 1) * (1 if r0 > 5 else .9)) + (.13 * math.sin(a * 5 + r0 * 4 + s) + .07 * math.sin(a * 11 + r0 * 9) if 3.9 < r0 < 5.1 else 0)
        for ch, r0, r1, dz in bands:
            p.loft(ch, FLAT, [[tuple(at(d_, wob(r_, a, i) + o_, a)) for i, a in enumerate(ang)] for d_, r_, o_ in ((.25, r0, 0), (dz, r0, -.03), (dz, r1, .03), (.25, r1, 0))], False)
        cav = ((.1, 3.8), (1.0, 3.6), (2.0, 2.9), (2.7, 1.8), (3.0, .3)); p.loft("Secondary", FLAT, [ringpts(d, r, .7) for d, r in cav] + [ringpts(d + .25, r + .25, .7) for d, r in cav[::-1]], False)
        # broken blocks of rock all over the back, in layers
        holes = [at(DA, 0, 0), at(2.2, 4.9, math.radians(62)), at(2.0, 5.0, math.radians(232 if s > 0 else 215))]
        for ring_i, (d, r, cnt) in enumerate(((1.0, 5.75, 14), (2.35, 5.0, 12), (3.35, 3.55, 8), (3.95, 1.8, 5))):
            for i in range(cnt):
                a = TAU * (i + .5 * (ring_i % 2)) / cnt + rr.uniform(-.1, .1); o = at(d, r - .1, a); n_ = (A * (d / DA ** 1.6 * 1.6) + (o - C - A * d).normalized() * (r / DB)).normalized()
                if min((o - h).length for h in holes) < 1.55: continue
                u = n_.orthogonal().normalized(); v = n_.cross(u); w = rr.uniform(.85, 1.3) * (1 if cnt > 6 else .9); h = rr.uniform(.35, .62); M = Matrix((u, v, n_)).transposed().to_4x4(); M.translation = o
                pl = [(o + n_ * h * .7, (n_ + u * rr.uniform(-.25, .25) + v * rr.uniform(-.25, .25)).normalized())]
                for j in range(5): t = u * math.cos(TAU * j / 5 + i) + v * math.sin(TAU * j / 5 + i); pl.append((o + t * w * rr.uniform(.72, .95), (t + n_ * rr.uniform(-.1, .5)).normalized()))
                shard(p, "Rock" if rr.random() < .65 else "Primary", lambda bm, M=M, w=w, h=h: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1, matrix=M @ Matrix.Diagonal((w * 1.15, w * 1.15, h * 1.3, 1))), pl)
                if rr.random() < .3 and (o.z > 1.5): # moss on the upper stones
                    for j in range(4): m = o + n_ * h * .68 + u * rr.uniform(-.5, .5) + v * rr.uniform(-.5, .5); bmesh.ops.create_icosphere(p.mesh["Accent"], subdivisions=1, radius=1, matrix=Matrix.Translation(m) @ Matrix.Diagonal((rr.uniform(.18, .38), rr.uniform(.18, .38), rr.uniform(.1, .18), 1)))
        # crystals: the cavity is full, and they have broken out through the back in three places
        for i in range(10):
            a = TAU * i / 10 + rr.uniform(-.15, .15); o = at(.75, 3.5, a); inward = (C + A * -1.6 - o).normalized()
            cluster(o, inward, .45, 2, .62, rr.uniform(1.3, 2.6), side * 4 + (i * 4 // 10), i)
        for i in range(6):
            a = TAU * i / 6 + .3; o = at(2.15, 2.4, a); cluster(o, (C + A * -.4 - o).normalized(), .45, 2, .7, 2.2, side * 4 + (i * 4 // 6), i)
        cluster(at(2.6, 0, 0), -A, .7, 6, .85, 2.9, side * 4 + 1)
        for j, h in enumerate(holes):
            n_ = (h - (C + A * .6)).normalized(); cluster(h - n_ * (1.1 if j == 0 else .7), n_, .7, 8 if j == 0 else 6, .5 if j == 0 else .4, .8 if j == 0 else 1.1, side * 4 + 2 + (j % 2), j)
            u = n_.orthogonal().normalized(); v = n_.cross(u); rad = 1.45 if j == 0 else 1.15
            pipe(p, "Gold", [h + (u * math.cos(TAU * i / 20) + v * math.sin(TAU * i / 20)) * rad * (1 + .06 * (i % 3 == 0)) - n_ * .05 for i in range(21)], .17, 7, 1)
            for i in range(10): a = TAU * i / 10; o = h + (u * math.cos(a) + v * math.sin(a)) * (rad + .12); crystal(cr[(side * 4 + 3) % NC], o - n_ * .2, n_ + (o - h) * .4, .13, rr.uniform(.35, .8))
        for d_, a_, Rk, Lk in ((2.5, 68, .55, 1.7), (2.4, 128, .42, 1.4), (2.6, 295, .45, 1.4)):
            a_ = math.radians(a_ if s > 0 else 180 - a_ if a_ < 200 else 540 - a_); e_ = U * math.cos(a_) + W * math.sin(a_); n_ = (e_ * .8 + A * .6).normalized(); h = at(d_, 4.55, a_)
            cluster(h, n_, .55, 6, Rk, Lk, side * 4 + 2, int(d_ * 10))
            for i in range(5): a = TAU * i / 5 + a_; u = n_.orthogonal().normalized(); v = n_.cross(u); o = h + (u * math.cos(a) + v * math.sin(a)) * 1.05; M = Matrix((u, v, n_)).transposed().to_4x4(); M.translation = o; shard(p, "Rock", lambda bm, M=M: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1, matrix=M @ Matrix.Diagonal((.65, .65, .75, 1))), [(o + n_ * .4, (n_ + (o - h) * .3).normalized()), (o + u * .45, u), (o - v * .45, -v)])
        # the iron clamp: a band around each half, bronze armour on iron, with bolts
        for i in range(8):
            a0 = TAU * i / 8 + .05; a1 = TAU * (i + 1) / 8 - .05; M = Matrix((U, W, A)).transposed().to_4x4(); M.translation = C
            if M.determinant() < 0: M = Matrix((U, -W, A)).transposed().to_4x4(); M.translation = C
            arc(p, "Hardware", M, 5.85, 6.35, a0 - .07, a1 + .07, .75, 1.95, .12, 8); arc(p, "Accent", M, 6.25, 6.65, a0, a1, .9, 1.8, .14, 8, .8)
            arc(p, "Gold", M, 6.55, 6.76, a0 + .12, a1 - .12, 1.22, 1.48, .05, 6)
            for a in (a0 + .09, a1 - .09): e = (M.to_3x3() @ V3((math.cos(a), math.sin(a), 0))).normalized(); o = C + A * 1.35 + e * 6.62; p.bolt(frame(o, A, e.cross(A)), 0, 0, 0, .24)
        # clips that bite over the broken rim, and straps from the band to the collar on the back
        for k, a in enumerate((38, 92, 148, 212, 328)):
            a = math.radians(a); e = U * math.cos(a) + W * math.sin(a); t = e.cross(A).normalized(); K = lambda d, r: C + A * d + e * r
            p.bent("Hardware", [K(1.2, 6.2), K(.2, 6.3), K(-.35, 6.0), K(-.4, 5.0), K(-.15, 4.7)], [1.05, 1.0, .95, .8, .6], .36, t, .09)
            p.bent("Accent", [K(.9, 6.45), K(.1, 6.55), K(-.52, 6.1), K(-.56, 5.25)], [.55, .55, .5, .4], .18, t, .05)
            for d, r in ((-.6, 5.95), (-.6, 5.3)): p.bolt(frame(K(d, r), t, e) if frame(K(d, r), t, e).to_3x3().col[2].dot(-A) > 0 else frame(K(d, r), e, t), 0, 0, 0, .2)
        for a in (90, 188, 350):
            a = math.radians(a); e = U * math.cos(a) + W * math.sin(a); t = e.cross(A).normalized(); K = lambda d, r: C + A * d + e * r
            p.bent("Accent", [K(1.8, 6.2), K(2.8, 5.45), K(3.7, 4.0), K(4.35, 2.3), K(4.3, 1.45)], [.9, .8, .7, .65, .6], .26, t, .08); p.bent("Hardware", [K(1.8, 6.0), K(2.8, 5.25), K(3.7, 3.8), K(4.25, 2.2)], [1.2, 1.1, 1.0, .9], .2, t, .05)
            for d, r in ((2.6, 5.75), (3.55, 4.4), (4.3, 2.7)): o = K(d, r); n_ = (e * r / 6 + A * d / 4).normalized(); p.rivet(frame(o, t, n_.cross(t)), 0, 0, 0, .2)
    # the hinge at the back that the halves turn on, and a tie rod with a turnbuckle over the top
    for x in (-1.9, 1.9): p.bent("Hardware", [V3((x * 1.7, -5.7, 0)), V3((x * .9, -6.3, 0)), V3((0, -6.45, 0))], [2.6, 2.4, 2.2], .45, Z, .12)
    for i, z in enumerate((-2.2, -1.1, 0, 1.1, 2.2)): spun(p, "Accent" if i % 2 else "Hardware", (0, -6.45, z - .53), (0, -6.45, z + .53), [(0, .5), (.12, .68), (.88, .68), (1, .5)], 14)
    spun(p, "Gold", (0, -6.45, -3.1), (0, -6.45, 3.1), [(0, .2), (.04, .42), (.08, .3), (.92, .3), (.96, .42), (1, .2)], 12)
    for y, z in ((-2.6, 5.7), (-3.4, -5.0)):
        for s in (1, -1):
            spun(p, "Gold", (s * 2.9, y, z), (s * .9, y, z), [(0, .2), (1, .2)], 10); spun(p, "Hardware", (s * 3.2, y, z - .1), (s * 2.6, y, z), [(0, .55), (.6, .5), (1, .25)], 10)
            for k in range(3): spun(p, "Hardware", (s * (1.2 + .35 * k), y, z), (s * (1.4 + .35 * k), y, z), [(0, .3), (.5, .34), (1, .3)], 6)
        spun(p, "Accent", (-.95, y, z), (.95, y, z), [(0, .3), (.15, .48), (.85, .48), (1, .3)], 8)
    # the foot, and two iron claws that carry each half
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.35), [(0, 4.5), (.3, 5.0), (1, 4.7)], 8); spun(p, "Accent", (0, 0, -6.4), (0, 0, -5.9), [(0, 3.9), (.6, 3.8), (1, 3.4)], 8); spun(p, "Hardware", (0, 0, -5.95), (0, 0, -5.3), [(0, 2.7), (1, 2.2)], 16)
    for i in range(8): a = TAU * i / 8 + TAU / 16; p.bolt(frame((math.cos(a) * 4.25, math.sin(a) * 4.25, -6.35), X, Y), 0, 0, 0, .28)
    for s in (1, -1):
        for y in (-3.0, 3.0):
            pts = [V3((s * 1.2, y * .5, -5.7)), V3((s * 3.0, y * .9, -6.0)), V3((s * 4.6, y * 1.15, -5.0)), V3((s * 5.5, y * 1.2, -3.2))]
            p.bent("Hardware", pts, [1.3, 1.2, 1.05, .8], .55, Y, .14); p.bent("Accent", [q_ + V3((s * .2, 0, -.3)) for q_ in pts[1:]], [.7, .65, .45], .2, Y, .05)
            for q_ in pts[1:3]: p.bolt(frame(q_ + V3((0, .66 if y > 0 else -.66, 0)), X, Z) if y < 0 else frame(q_ + V3((0, .66, 0)), Z, X), 0, 0, 0, .22)
            p.piston((s * 1.0, y * .9, -5.6), (s * 3.3, y * 1.35, -4.0), .36, .4)
    # the heart: tall crystals that grow up from the foot between the halves
    cluster((0, .6, -5.2), (0, .08, 1), .55, 7, 1.45, 8.2, 0, 1.3); cluster((0, 2.6, -5.1), (0, .55, 1), .8, 4, .7, 3.0, 3); cluster((0, -1.8, -5.0), (0, -.45, 1), .6, 4, .75, 3.6, 6)
    spun(p, "Gold", (0, .5, -5.55), (0, .5, -5.0), [(0, 2.3), (.5, 2.45), (1, 2.1)], 12)
    # loose crystals that float in the split
    for i, (x, y, z, r, L) in enumerate(((0, 1.2, 4.0, .5, 1.9), (.6, 3.8, 2.4, .3, 1.1), (-.9, -1.0, 5.3, .28, 1.0), (-.5, 4.9, -.4, .24, .9), (.9, -3.6, 3.6, .25, .95))):
        q = b.node(f"float{i}", (x, y, z), None, 0); crystal(q, (0, 0, -L * .2), (rr.uniform(-.3, .3), rr.uniform(-.2, .2), 1), r, L * .7); crystal(q, (0, 0, -L * .2), (0, 0, -1), r * .98, L * .4)
    b.shine = dict(Primary=(.2, .72), Rock=(.25, .6), Accent=(.75, .42), Gold=(.92, .34), Secondary=(.45, .28), Ivory=(.15, .4), Foam=(.4, .3), Detail=(.85, .3), Hardware=(.7, .42))


    return b
