"""ForbiddenBlink, "Elsewhere". Forbidden blink, "Elsewhere". A cracked ball of black armor with a night sea inside it, held in four claws. The sea itself is drawn by the effect. The mech is at -z"""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Forbidden"
PAINTS = dict(Primary="#0a0812", Secondary="#151522", Accent="#c99a45", Hardware="#08080c", Detail="#8b91a8", Gold="#f2c25c", Copper="#7a3f86", Ivory="#d8d2e6")
MESHES = {
    "Primary.HaloA": [("shard*", ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Gold", "Copper", "Ivory", "Foam", "Red", "Rock", "Void"))],
    "Glow.HaloA": [("shard*", ("Glow",))],
    "Primary.HaloB": [("halo", ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Gold", "Copper", "Ivory", "Foam", "Red", "Rock", "Void")), ("halo", ("Glow",)), ("bit*", ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Gold", "Copper", "Ivory", "Foam", "Red", "Rock", "Void"))],
    "Primary": [("*", ("Primary", "Secondary", "Hardware", "Void", "Detail", "Ivory", "Rock", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#eef6ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


# Where the moon hangs on the sky at the back, and where the lighthouse stands.
MOON = Vector((0.3, -0.92, 0.24)).normalized() * 4.4
SEA = -2.0


def swell(x, y):
    """How high the sea is over its middle."""
    bend = noise.noise(Vector((x * 0.7, y * 0.7, 0.0))) * 2.5
    return 0.13 * math.sin(y * 3.4 + x * 0.8 + bend) + 0.05 * math.sin(x * 4.1 - y * 1.7)


def mix_(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return tuple(i + (j - i) * t for i, j in zip(a, b))


def view(at, normal):
    """The colors inside the capsule, as they look by day: a dim sky at the back, the moon, the sea, the rock and the lighthouse."""
    x, y, z = at
    r, wide = at.length, math.hypot(x, y)
    if r > 5.0:
        if z < -4.6 or wide > 6.0:
            return (1.0, 0.75, 0.3)
        return (1.0, 0.16, 0.75) if x > 0 else (0.1, 0.85, 1.0)
    if r < 4.62 and (at - MOON).length < 0.66:
        return mix_((0.95, 0.95, 1.0), (0.6, 0.62, 0.85), noise.noise(at * 3.1) * 1.6)
    if r > 4.66 and y < 0 and z > SEA - 0.1:
        h = (z - SEA) / 5.6
        glow_ = max(0.0, 1 - (at - MOON).length / 2.1) * 0.22
        low, mid, top = (0.34, 0.5, 0.66), (0.3, 0.14, 0.48), (0.05, 0.04, 0.2)
        c = mix_(low, mid, h / 0.3) if h < 0.3 else mix_(mid, top, (h - 0.3) / 0.5)
        return tuple(i + glow_ for i in c)
    if r > 4.5 and y < 0 and z > 0.4:
        return (0.95, 0.95, 1.0)  # a star
    lamp = math.hypot(x, y)
    if z > 1.54 and lamp < 0.76:
        if z < 2.41:
            return (1.0, 0.82, 0.34)
        return mix_((0.3, 0.02, 0.06), (0.75, 0.07, 0.09), 0.4 - normal.x * 0.6 - normal.y * 0.3)
    if z > -1.25 and lamp < 0.86:
        lit_ = 0.72 - 0.28 * normal.x
        red = int((z + 1.25) / 0.54) % 2 == 1
        return tuple(i * lit_ for i in ((0.95, 0.07, 0.1) if red else (0.92, 0.88, 0.98)))
    if z > -1.75 and math.hypot(x - 1.5, y - 0.15) < 0.75:
        if normal.z > 0.35:
            return (0.55, 0.06, 0.1)
        return (1.0, 0.75, 0.25) if z < -0.85 and abs(x - 1.5) < 0.2 else (0.78, 0.72, 0.9)
    if z > SEA - 0.05 and math.hypot(x / 2.35, y / 1.8) < 1.12:
        up = max(0.0, normal.z) * 0.8 - normal.x * 0.2 + noise.noise(at * 2.4) * 0.5
        return mix_((0.05, 0.03, 0.09), (0.36, 0.26, 0.46), up)
    crest = (z - SEA - swell(x, y)) if z > SEA + 0.35 else z - SEA
    c = mix_((0.03, 0.12, 0.3), (0.16, 0.54, 0.7), (crest + 0.08) / 0.22)
    # the moon lies on the water, and foam goes around the rock
    way = Vector((MOON.x, MOON.y, 0)).normalized()
    along = x * way.x + y * way.y
    aside = abs(x * way.y - y * way.x)
    if along > 1.4 and aside < 0.25 + along * 0.12 and crest > 0.05:
        c = (0.6, 0.72, 0.95)
    if 1.1 < math.hypot(x / 2.35, y / 1.8) < 1.3 and crest > 0.0:
        c = (0.55, 0.75, 0.85)
    return c


SHADES = {"Glow": lambda at, normal: tuple(min(1, a / b) for a, b in zip(linear(coded_neon(view(at, normal))), linear(GLOW)))}


def build():
    b = Remake("ForbiddenBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    rr = random.Random(12); V_ = lambda x, y, z: Vector((x, y, z))
    ER = lambda a, r, z=0: V_(math.cos(a) * r, math.sin(a) * r, z)
    DIR = lambda az, el: V_(math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
    D = math.radians
    # ---- the shell: cells of a ball, with cracks between them. The four cells that would face sideways are gone: those are the windows
    seeds = [(DIR(D(a), D(3)), .34, False, "win") for a in (45, 135, 225, 315)] + [(DIR(D(45), D(56)), .0, True, "up"), (DIR(D(135), D(56)), .0, True, "up"), (DIR(D(225), D(56)), .0, True, "up"), (DIR(D(315), D(56)), .0, True, "up"), (V_(0, 0, 1), .06, False, "top")]
    seeds += [(DIR(D(90 * k), D(2)), .03, True, "side") for k in range(4)] + [(DIR(D(90 * k), D(42)), .0, True, "up") for k in range(4)] + [(DIR(D(90 * k), D(-40)), 0, False, "low") for k in range(4)] + [(DIR(D(45 + 90 * k), D(-52)), 0, False, "low") for k in range(4)] + [(V_(0, 0, -1), 0, False, "low")]
    ico = bmesh.new(); bmesh.ops.create_icosphere(ico, subdivisions=5, radius=1); cells = {}
    from mathutils import noise
    for f in ico.faces:
        d = f.calc_center_median().normalized(); d = (d + V_(noise.noise(d * 3.3), noise.noise(d * 3.3 + V_(5, 2, 1)), noise.noise(d * 3.3 + V_(1, 7, 3))) * .13).normalized()
        best = min(range(len(seeds)), key=lambda i: d.angle(seeds[i][0]) - seeds[i][1]); cells.setdefault(best, []).append([v.co.normalized() for v in f.verts])
    def cell(q, ch, faces, c, r0, r1, o, shrink=.05, edge=None, er=.1, ech="Detail"):
        """A thick piece of a ball made of the triangles of one cell."""
        key = lambda v: (round(v.x, 4), round(v.y, 4), round(v.z, 4)); E = {}
        for t in faces:
            for i in range(3):
                k = frozenset((key(t[i]), key(t[(i + 1) % 3]))); E.setdefault(k, []).append((t[i], t[(i + 1) % 3]))
        rim = [v[0] for v in E.values() if len(v) == 1]; nxt = {key(a): (a, c_) for a, c_ in rim}; loops = []; used = set()
        for a, _ in rim:
            if key(a) in used: continue
            L = [a]; used.add(key(a)); k = key(a)
            while True:
                a_, c_ = nxt[k]; k = key(c_)
                if k in used or k not in nxt: break
                used.add(k); L.append(c_)
            loops.append(L)
        loop = max(loops, key=len)
        for _ in range(3): loop = [((loop[i - 1] + loop[i] * 2 + loop[(i + 1) % len(loop)]) / 4).normalized() for i in range(len(loop))]
        loop = [v.lerp(c, shrink).normalized() for v in loop]; loop = loop[::2]; n = len(loop); rings = []
        for k_, r in ((1.0, r0), (1.0, r1 - .1), (.965, r1), (.66, r1 + .02), (.33, r1 + .03), (.02, r1 + .035)):
            rings.append([tuple(c.lerp(v, k_).normalized() * r - o) for v in loop])
        inner = [[tuple(c.lerp(v, k_).normalized() * r0 - o) for v in loop] for k_ in (.02, .33, .66)]
        q.loft(ch, FLAT, inner + rings)
        if edge: pipe(q, ech, [v * edge - o for v in loop + loop[:2]], er, 6, 1)
        return loop
    shards = []
    for i, faces in sorted(cells.items()):
        s, w, keep, kind = seeds[i]
        if kind in ("win", "top", "side"): continue
        c = sum((sum(t, Vector()) / 3 for t in faces), Vector()).normalized()
        if kind != "low":
            name = f"shard{len(shards)}"; o = c * 5.3; q = b.node(name, tuple(o), soft=0); shards.append([name, list(c)])
        else: q = p; o = V_(0, 0, 0)
        loop = cell(q, "Primary", faces, c, 4.98, 5.34, o, .06, edge=5.36, er=.12, ech="Detail")
        pipe(q, "Glow", [v.lerp(c, .09).normalized() * 5.4 - o for v in loop + loop[:2]], .03, 5, 1)
        pipe(q, "Hardware", [v.lerp(c, .03).normalized() * 4.95 - o for v in loop + loop[:2]], .14, 6, 1)
        inn = cell(q, "Secondary", faces, c, 5.34, 5.56, o, .42)
        pipe(q, "Gold", [c.lerp(v, .93).normalized() * 5.58 - o for v in inn + inn[:2]], .055, 5, 1)
        for k, v in enumerate(loop):
            if k % 3 == 0: u = v.lerp(c, .22).normalized(); e = u.orthogonal().normalized(); q.rivet(frame(u * 5.35 - o, e, u.cross(e)), 0, 0, 0, .13, True)
        # something with a job in the middle of each plate
        e = c.cross(V_(0, 0, 1)).normalized(); up = e.cross(c).normalized(); f = frame(c * 5.55 - o, e, up); k = len(shards) % 3 if q is not p else 3
        if k == 0: # a warm porthole like a lighthouse lens
            spun(q, "Accent", c * 5.5 - o, c * 5.9 - o, [(0, .66), (.6, .66), (1, .52), (.9, .4)], 20); q.turned("Glow", c * 5.74 - o, c * 5.86 - o, [(0, .36), (1, .26)], 14); [q.bolt(f, math.cos(a) * .82, math.sin(a) * .82, 0, .12) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
            for a in (0, math.pi / 2): pipe(q, "Accent", [f @ Vector((math.cos(a) * t_, math.sin(a) * t_, .34 if abs(t_) < .3 else .3)) for t_ in (-.5, -.2, .2, .5)], .05, 5, 1)
        elif k == 1: # vanes
            q.slab("Hardware", f, box(-.66, -.55, .66, .55, .18), .12, .03)
            for y in (-.33, -.11, .11, .33): q.slab("Detail", f @ Matrix.Translation((0, y, .08)) @ Matrix.Rotation(.6, 4, "X"), box(-.52, -.08, .52, .08), .08, .02)
        else: # a four pointed seal
            q.slab("Accent", f, [(0, -.85), (.2, -.2), (.85, 0), (.2, .2), (0, .85), (-.2, .2), (-.85, 0), (-.2, -.2)], .14, .04); spun(q, "Copper", c * 5.6 - o, c * 5.82 - o, [(0, .28), (.5, .24), (1, .1)], 12)
    # a second, outer armor of bent ribs, cracked in two, above the claws: it follows the ball and leaves the windows free
    for k in range(4):
        az = TAU * k / 4; t = ER(az + math.pi / 2, 1)
        for j, (e0, e1, w0, w1) in enumerate(((D(2), D(30), .5, .95), (D(37), D(68), .9, .14))):
            em = (e0 + e1) / 2; c = DIR(az, em); name = f"fin{k}_{j}"; o = c * 6.3; q = b.node(name, tuple(o), soft=0); shards.append([name, list(c)])
            def band(ch, r0, r1, u0, u1, ww, side=0.0, n=14, ch_=.08):
                rings = []
                for i in range(n + 1):
                    u = u0 + (u1 - u0) * i / n; el = e0 + (e1 - e0) * u; w = (w0 + (w1 - w0) * u) * ww; mid = side * (w0 + (w1 - w0) * u); d = DIR(az, el); cc = min(ch_, w * .5)
                    rings.append([tuple(d * r + t * x - o) for x, r in ((mid - w + cc, r0), (mid + w - cc, r0), (mid + w, r0 + cc), (mid + w, r1 - cc), (mid + w - cc, r1), (mid - w + cc, r1), (mid - w, r1 - cc), (mid - w, r0 + cc))])
                q.loft(ch, FLAT, rings)
            band("Primary", 6.12, 6.46, 0, 1, 1.0); band("Secondary", 6.44, 6.66, .1, .9, .5); band("Gold", 6.64, 6.72, .14, .86, .09)
            for sd in (-1, 1): band("Glow", 6.24, 6.34, .03, .97, .07, sd * 1.04, 14, .02); band("Detail", 6.4, 6.56, .02, .98, .1, sd * .8, 14, .03)
            for u in (.08, .92): band("Accent" if j else "Detail", 6.06, 6.76, u - .04, u + .04, 1.12, 0, 2)
            for u in (.3, .5, .7):
                d = DIR(az, e0 + (e1 - e0) * u); x = (w0 + (w1 - w0) * u) * .66
                for sd in (-1, 1): q.rivet(frame(d * 6.46 + t * x * sd - o, t, d.cross(t)), 0, 0, 0, .1, True)
            if j == 0: d = DIR(az, em); spun(q, "Accent", d * 6.6 - o, d * 6.92 - o, [(0, .46), (.7, .44), (1, .32)], 16); q.turned("Glow", d * 6.86 - o, d * 6.98 - o, [(0, .23), (1, .14)], 12)
    b.spots["shards"] = shards
    # ---- four claws from the mech hold it at the corners, so the windows stay free
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-4.6, -4.6, 4.6, 4.6, 1.9), .5, .15)
    p.slab("Secondary", frame((0, 0, -6.55), X, Y), box(-3.9, -3.9, 3.9, 3.9, 1.6), .3, .08)
    for i in range(4): a = TAU * i / 4; p.bolt(frame(ER(a, 3.95, -6.5), X, Y), 0, 0, 0, .3); f = face(ER(a, 4.52, -6.75), V_(-math.sin(a), math.cos(a), 0), V_(0, 0, 1), ER(a, 1)); label(p, f, 1.8, .38, "Gold", 2, i)
    spun(p, "Primary", (0, 0, -6.3), (0, 0, -5.35), [(0, 3.0), (.3, 3.0), (.7, 2.0), (1, 2.3)], 8); spun(p, "Gold", (0, 0, -5.98), (0, 0, -5.82), [(0, 2.9), (.5, 3.02), (1, 2.6)], 8)
    for k in range(4):
        a = TAU * k / 4; e = ER(a, 1); t = ER(a + math.pi / 2, 1); Q_ = lambda r, z, s=0: e * r + V_(0, 0, z) + t * s
        path = [(3.0, -6.25), (4.5, -5.7), (5.5, -4.5), (5.85, -3.1), (5.65, -1.9)]
        p.horn("Primary", [Q_(r, z) for r, z in path], [.95, .9, .75, .6, .42], 6, .75, t)
        p.horn("Secondary", [Q_(r + .42, z - .14) for r, z in path[:-1]], [.55, .52, .42, .3], 6, .6, t)
        pipe(p, "Gold", [Q_(r + .72, z - .2) for r, z in path], .09, 6, 4)
        for s_ in (.78, -.78):
            pipe(p, "Detail", [Q_(3.4, -5.9, s_), Q_(4.8, -5.1, s_), Q_(5.6, -3.6, s_)], .16, 8, 4)
            pipe(p, "Glow", [Q_(3.2, -6.2, s_ * .55), Q_(5.3, -5.45, s_ * .95), Q_(5.9, -3.8, s_ * .85), Q_(5.75, -2.4, s_ * .5)], .06, 5, 4)
        for r, z, w in ((4.55, -5.7, 1.0), (5.7, -3.9, .82)):
            c_ = Q_(r, z); tn = V_(0, 0, 1); spun(p, "Accent", c_ - t * w * 1.05, c_ + t * w * 1.05, [(0, .28), (.1, .42), (.9, .42), (1, .28)], 10); spun(p, "Detail", c_ - t * w * 1.25, c_ + t * w * 1.25, [(0, .14), (1, .14)], 8)
        pad = Q_(5.45, -1.85); p.turned("Accent", pad + e * .45, pad - e * .25, [(0, .45), (.3, .72), (.7, .72), (1, .55)], 8); p.bolt(frame(pad + e * .46, t, V_(0, 0, 1)), 0, 0, 0, .25)
        p.horn("Primary", [Q_(5.65, -1.9), Q_(5.95, -1.0), Q_(5.7, -.1)], [.4, .28, .06], 6, .7, t)  # the tip of the claw
        spun(p, "Hardware", Q_(3.4, -6.5), Q_(3.4, -5.55), [(0, .75), (.6, .75), (1, .5)], 10)
    # ---- a broken ring of armor turns around it
    h = b.node("halo", (0, 0, -3.25), None, 0)
    for i in range(8):
        a0, a1 = TAU * i / 8 + .07, TAU * (i + 1) / 8 - .07; am = (a0 + a1) / 2
        arc(h, "Primary", FLAT, 6.75, 7.4, a0, a1, -.34, .34, .16, 14, .55); arc(h, "Secondary", FLAT, 6.9, 7.2, a0 + .12, a1 - .12, -.5, .5, .1, 10, .7); arc(h, "Detail", FLAT, 6.98, 7.1, a0 + .14, a1 - .14, -.57, .57, .03, 10, .5); arc(h, "Gold", FLAT, 7.37, 7.47, a0 + .06, a1 - .06, -.08, .08, .03, 14, .5); arc(h, "Glow", FLAT, 6.68, 6.8, a0 + .08, a1 - .08, -.14, .14, .03, 14, .4)
        for u in (.3, .5, .7):
            for s_ in (1, -1): arc(h, "Secondary", FLAT, 7.2, 7.42, a0 + (a1 - a0) * u - .028, a0 + (a1 - a0) * u + .028, .2 * s_ - .12, .2 * s_ + .12, .04, 2)
        for u in (.14, .86):
            a = a0 + (a1 - a0) * u; arc(h, "Detail", FLAT, 6.72, 7.45, a - .035, a + .035, -.56, .56, .1, 2)
            for s_ in (1, -1): h.bolt(frame(ER(a, 7.05, s_ * .56), (1, 0, 0), (0, s_, 0)), 0, 0, 0, .14)
        e = ER(am, 1)
        if i % 2 == 0: # a blade that points outward
            for s_ in (1, -1): h.slab("Secondary" if s_ > 0 else "Primary", frame(ER(am, 7.1, .12 * s_ - .12), e, ER(am + math.pi / 2, 1)), [(0, -.7), (.3, -.45), (.7, 0), (.3, .2), (0, .7)], .24, .06)
        else:
            spun(h, "Accent", ER(am, 7.1), ER(am, 7.45), [(0, .42), (.6, .42), (1, .26)], 8); h.turned("Glow", ER(am, 7.38), ER(am, 7.55), [(0, .2), (1, .1)], 8)
    # ---- loose splinters of the shell
    for i in range(18):
        a_ = TAU * i / 18; q = b.node(f"bit{i}", (math.cos(a_) * 5.6, math.sin(a_) * 5.6, (3.8 + i % 4 if i % 3 else -1.8 - i % 2 * 2) ), None, 0); w = rr.uniform(.3, .6); L = w * (rr.uniform(2.2, 3.2) if i < 7 else 1.0); o_ = [(-L, -w * .2), (-w * .2, -w * .8), (L, w * .1), (w * .3, w * .7), (-w * .8, w * .4)]
        q.slab("Primary", frame((0, 0, 0), X, Y), o_, .2, .05); q.slab("Glow", frame((0, 0, .07), X, Y), [(x * 1.1, y * 1.1) for x, y in o_], .05, .01); q.slab("Secondary", frame((0, 0, .19), X, Y), [(x * .55, y * .55) for x, y in o_], .08, .02)
    bmesh.ops.scale(h.mesh["Glow"], vec=(.92,) * 3, verts=h.mesh["Glow"].verts)
    for mesh_ in h.mesh.values():
        if mesh_ is not h.mesh["Glow"]:
            bmesh.ops.scale(mesh_, vec=(.92,) * 3, verts=mesh_.verts)
    b.spots["bits"] = 18
    for n_ in b.nodes: n_[1].bevel = 0
    b.shine = dict(Primary=(.18, .3), Secondary=(.4, .55), Accent=(.95, .28), Gold=(.95, .22), Detail=(.92, .25), Hardware=(.3, .7), Copper=(.8, .3))


    # the other place, built small: a sea, a rock with the lighthouse and a house, and the dusk sky with its moon at the back
    s_ = b.node("sea", (0, 0, 0), None, 0); UP = V_(0, 0, 1)
    def sheet(rows, part=s_):
        """Faces between rows of points. Their front is to the left of a walk along a row, seen with the next row ahead."""
        g = part.mesh["Glow"]; made = [[g.verts.new(pt) for pt in row] for row in rows]
        for i in range(len(made) - 1):
            for j in range(len(made[i]) - 1):
                g.faces.new((made[i][j], made[i + 1][j], made[i + 1][j + 1], made[i][j + 1]))
    # the sea, with real swell
    rows = []
    for i in range(1, 25):
        rad = 4.6 * i / 24; fade = 1.0 if i < 24 else 0.0
        rows.append([(math.cos(a) * rad, math.sin(a) * rad, SEA + swell(math.cos(a) * rad, math.sin(a) * rad) * fade) for a in (TAU * j / 72 for j in range(73))])
    sheet(rows)
    # the sky: only the back half. Every face of it looks in, so that from behind one sees through it
    sky = b.node("sky", (0, 0, 0), None, 0); closed = sky.finish

    def looking_in():
        made, gone = closed()
        for o in made:
            for f in o.data.polygons:
                if f.normal.dot(f.center) > 0: f.flip()
            o.data.update()
        return made, gone

    sky.finish = looking_in
    # the moon and the stars hang just inside it, in a node of their own, so the sky doesn't count as covering them
    lights = b.node("lights", (0, 0, 0), None, 0); shut = lights.finish
    rows = []
    top = math.asin(3.6 / 4.75); low = math.asin(SEA / 4.75)
    for i in range(17):
        el = low + (top - low) * i / 16
        half = D(74) - D(30) * (i / 16) ** 2
        rows.append([tuple(DIR(D(-90) - half + 2 * half * j / 36, el) * 4.75) for j in range(37)])
    sheet(rows, sky)
    inward = -MOON.normalized(); side_ = inward.cross(UP).normalized(); over = side_.cross(inward)
    g = lights.mesh["Glow"]; ring_ = [g.verts.new(MOON + side_ * math.cos(TAU * j / 24) * .55 + over * math.sin(TAU * j / 24) * .55) for j in range(24)]
    g.faces.new(ring_)
    for az, el in ((-60, 30), (-75, 14), (-98, 38), (-112, 24), (-84, 46), (-128, 12), (-52, 8), (-104, 8)):
        at = DIR(D(az), D(el)) * 4.6; u = -at.normalized(); e = u.cross(UP).normalized(); n_ = e.cross(u)
        star = [g.verts.new(at + d * l) for d, l in ((e, .09), (n_, .15), (-e, .09), (-n_, .15))]; g.faces.new(star)
    def lit_in():
        made, gone = shut()
        for o in made:
            for f in o.data.polygons:
                if f.normal.dot(f.center) > 0: f.flip()
            o.data.update()
        return made, gone

    lights.finish = lit_in
    # the rock
    def rock(at, sx, sy, sz, seed):
        g = s_.mesh["Glow"]; made = bmesh.ops.create_icosphere(g, subdivisions=3, radius=1)["verts"]
        for v in made:
            d = v.co.normalized(); k = 1 + noise.noise(d * 2.1 + V_(seed, 0, 0)) * .55 + noise.noise(d * 5 + V_(0, seed, 0)) * .2
            v.co = V_(at[0] + d.x * sx * k, at[1] + d.y * sy * k, at[2] + max(-.15, d.z) * sz * k)
    rock((0, 0, SEA), 1.95, 1.45, 1.0, 3.0); rock((1.5, .2, SEA), 1.05, .9, .65, 7.0); rock((-1.65, -.3, SEA), 1.0, .8, .8, 11.0); rock((-2.7, .6, SEA), .42, .36, .6, 5.0); rock((.4, 1.55, SEA), .5, .42, .45, 2.0)
    # the tower: red and white rings that get thinner, a gallery, the lamp and a red roof
    def ring(q, ch, z0, z1, r0, r1, n=18): spun(q, ch, V_(0, 0, z0), V_(0, 0, z1), [(0, r0), (1, r1)], n)
    for i in range(5):
        z0 = -1.25 + .54 * i; ring(s_, "Glow", z0 + .012, z0 + .528, .82 - .066 * i, .82 - .066 * (i + 1))
    ring(p, "Primary", -1.45, -1.18, 1.0, .9); ring(p, "Accent", 1.43, 1.61, .66, .74)
    ring(s_, "Glow", 1.63, 2.35, .48, .48, 12)
    for i in range(6):
        e = ER(TAU * i / 6, .5); spun(p, "Primary", e + V_(0, 0, 1.6), e + V_(0, 0, 2.39), [(0, .055), (1, .055)], 5)
    ring(p, "Accent", 2.35, 2.45, .72, .68); ring(s_, "Glow", 2.47, 3.15, .7, .08); spun(p, "Accent", V_(0, 0, 3.1), V_(0, 0, 3.55), [(0, .08), (.5, .15), (1, .02)], 8)
    # the keeper's house, with a lit window toward the front and toward the mech's side
    def box_(c, hx, hy, z0, z1, roof):
        s_.loft("Glow", FLAT, [[(c[0] + x * hx, c[1] + y * hy, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (z0, z1)])
        s_.loft("Glow", FLAT, [[(c[0] + x * hx * 1.15, c[1] + y * hy * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, z in ((1.2, z1 + .01), (.06, z1 + roof))])
    box_((1.5, .15), .5, .36, -1.5, -.82, .44)
    for y_ in (.53, -.23): s_.loft("Glow", FLAT, [[(1.5 + x, .15 + (y_ - .15) + d, z) for x, z in ((-.14, -1.36), (.14, -1.36), (.14, -1.06), (-.14, -1.06))] for d in (-.02, .02)])
    return b
