"""ForbiddenEmp, "HeatDeath". Heat Death (ForbiddenEmp, Zero Hour): the last galaxy in a cage of black cooling fins. A clock of twelve heat sinks floats round it. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(Primary="#15131a", Secondary="#30333f", Accent="#7c0a24", Hardware="#0e0e12", Detail="#9298aa", Red="#c0143a", Gold="#e0ab3c", Ivory="#eadfc4")
ALL = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The galaxy turns in its cooler with the loose shards, and the twelve sinks of the clock float.
MESHES = {
    "Glow.HaloA": [("galaxy", ("Glow",)), ("starfield", ("Glow",)), ("shard*", ("Glow",))],
    "Primary.Slide": [("mark*", ALL)],
    "Glow.Slide": [("mark*", ("Glow",))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Primary": [("*", ALL)],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff86a0"


def stars(at):
    """White-hot only in the ring round the dark middle, then pink, rich crimson and deep red at the tips of the arms. The stars
    between the arms are dim dust."""
    point = Vector(at)
    at = point - Vector((0, 0, 0.2))
    r = at.length
    height = at.dot(Vector((0, math.sin(math.radians(50)), math.cos(math.radians(50)))))
    steps = ((0.16, 0.0, 0.04), (0.55, 0.0, 0.12), (1.0, 0.1, 0.3), (1.0, 0.45, 0.6), (1.0, 0.95, 0.92))
    if r < 4.6 and abs(height) < 0.6:
        if height > 0.24:  # the bright stars that stand in front of the arms
            return steps, 0.95
        if height < -0.2:  # dust behind the arms
            return steps, 0.2 + 0.5 * noise.noise(point * 3)
        hot = max(0.0, 1 - max(0.0, r - 0.9) / 2.9)
        return steps, 0.14 + 0.8 * hot ** 1.6 + 0.75 * noise.noise(point * 5.3)
    if point.y < -0.8 and r < 4.5:
        return steps, 0.4
    return ((0.6, 0.0, 0.14), (1.0, 0.3, 0.42)), 0.75


SHADES = {"Glow": lit(GLOW, stars)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("ForbiddenEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    b.round = (1, 2)
    rad = math.radians; C = Vector((0, 0, .2)); TI = rad(50)
    N = Vector((0, math.sin(TI), math.cos(TI))); U = Vector((1, 0, 0)); W = Vector((0, math.cos(TI), -math.sin(TI)))  # the galaxy's plane: N faces front and up, W is "six o'clock"
    def D(a): return -W * math.cos(a) + U * math.sin(a)          # a: clockwise from twelve, seen from the front
    def T(a): return W * math.sin(a) + U * math.cos(a)
    def P(a, r, h=0): return C + D(a) * r + N * h
    def circle(r, h=0, n=64): return [P(TAU * i / n, r, h) for i in range(n + 1)]
    def lathe(q, ch, prof, n=48, o=C, ax=N):
        "rings around the galaxy's own axis, from (height, radius)"
        u = Vector((1, 0, 0)); v = ax.cross(u); q.loft(ch, FLAT, [[tuple(o + ax * h + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * r) for i in range(n)] for h, r in prof], False)
    def wedge(q, ch, a0, a1, r0, r1, h0, h1, o=Vector((0, 0, 0)), ct=.35, n=3):
        "a plate of a ring in the galaxy's plane with cut outer corners"
        outer = [(a0 + (a1 - a0) * i / n, r1 - (ct if i in (0, n) else 0)) for i in range(n + 1)]; inner = [(a1 - (a1 - a0) * i / n, r0) for i in range(n + 1)]
        pts = outer + inner; q.loft(ch, FLAT, [[tuple(P(a, r, h) - o) for a, r in pts] for h in (h0, h1)])
    # ---- the dish behind the galaxy: black, with chrome spokes, so the stars stand on darkness
    lathe(p, "Hardware", [(-1.55, .5), (-1.45, 2.2), (-1.0, 3.6), (-.45, 4.3), (-.2, 4.35), (-.5, 4.75), (-1.25, 4.1), (-1.9, 2.6), (-2.05, .6), (-1.55, .5)], 48)
    for i in range(12):
        a = TAU * i / 12 + rad(15); pipe(p, "Secondary", [P(a, r, h) for r, h in ((.9, -1.45), (2.4, -1.28), (3.6, -.88), (4.3, -.34))], .11, 6, 2)
        pipe(p, "Secondary" if i % 3 else "Accent", [P(a + rad(15), r, h) for r, h in ((2.0, -2.05), (3.3, -1.75), (4.35, -1.18), (4.8, -.52))], .24, 6, 2); p.rivet(frame(P(a + rad(15), 4.45, -1.12), T(a + rad(15)), N.cross(T(a + rad(15)))), 0, 0, 0, .14)
    pipe(p, "Detail", circle(2.3, -1.3), .08, 6, 1)
    # ---- the containment coil round the galaxy: black ring, twelve chrome windings, crimson clamps
    pipe(p, "Primary", circle(4.55), .36, 10, 1); pipe(p, "Detail", circle(4.12, .12, 72), .07, 5, 1); pipe(p, "Secondary", circle(4.95, -.3, 72), .11, 6, 1)
    for k in range(8):
        a0 = TAU * k / 8 + rad(8); n = 80; pts = []
        for i in range(n + 1):
            u = i / n; a = a0 + rad(29) * u; th = u * 11 * TAU; pts.append(P(a, 4.55 + math.cos(th) * .5, math.sin(th) * .5))
        pipe(p, "Secondary", pts, .11, 6, 1)
        a = TAU * k / 8; wedge(p, "Secondary", a - rad(3.6), a + rad(3.6), 3.95, 5.2, -.62, .62, ct=.15, n=1); wedge(p, "Primary", a - rad(2.2), a + rad(2.2), 4.2, 5.0, .62, .8, ct=.1, n=1)
        for r in (4.35, 4.85): p.bolt(frame(P(a, r, .8), U, N.cross(U)), 0, 0, 0, .13)
    # ---- the heat sink on the back: a round cooler on the galaxy's axis, 28 black blades with chrome edges, a crimson fire between them
    A0 = C - N * 2.0; A1 = C - N * 4.7
    spun(p, "Hardware", A0, A1, [(0, 1.5), (1, 1.2)], 24); spun(b.node("heart"), "Glow", C - N * 2.6, C - N * 4.3, [(0, 1.75), (.5, 1.95), (1, 1.7)], 24)
    u_, v_ = Vector((1, 0, 0)), N.cross(Vector((1, 0, 0)))
    for i in range(28):
        a = TAU * i / 28; e = u_ * math.cos(a) + v_ * math.sin(a); t = N.cross(e)
        o = [(1.35, 2.05), (3.35, 2.05), (3.5, 2.5), (3.0, 4.35), (2.6, 4.7), (1.35, 4.7)]
        f = frame(C - t * .07, e, -N) if e.cross(-N).dot(t) > 0 else frame(C + t * .07, e, -N); p.slab("Primary", f, o, .14, .03)
        pipe(p, "Secondary", [C + e * r - N * h for r, h in ((3.4, 2.05), (3.55, 2.5), (3.05, 4.35), (2.65, 4.72))], .09, 5, 1)
    for h, r in ((2.15, 3.55), (3.55, 3.35)): pipe(p, "Accent", [C - N * h + (u_ * math.cos(TAU * i / 56) + v_ * math.sin(TAU * i / 56)) * r for i in range(57)], .17, 8, 1)
    spun(p, "Secondary", C - N * 4.65, C - N * 5.15, [(0, 2.0), (.5, 2.0), (1, 1.6)], 8); spun(p, "Accent", C - N * 5.1, C - N * 5.35, [(0, 1.0), (1, .8)], 24); boltring(p, C - N * 5.15, u_, v_ * -1, 1.45, 8, .18)
    # ---- the foot and its stem
    def zt(q, ch, prof, n=32): spun(q, ch, (0, 0, prof[0][0]), (0, 0, prof[-1][0]), [((z - prof[0][0]) / (prof[-1][0] - prof[0][0]), r) for z, r in prof], n)
    zt(p, "Hardware", [(-7, 4.5), (-6.5, 4.65), (-6.3, 4.2)], 8); zt(p, "Secondary", [(-6.35, 3.6), (-6.1, 3.65), (-5.95, 3.2)], 8); zt(p, "Primary", [(-6.0, 2.6), (-5.5, 2.3), (-5.2, 1.5)], 16); zt(p, "Accent", [(-5.55, 2.45), (-5.4, 2.45), (-5.3, 2.2)], 32)
    for i in range(8): a = TAU * i / 8; p.bolt(frame((math.cos(a) * 4.0, math.sin(a) * 4.0, -6.34), X, Y), 0, 0, 0, .26); p.bolt(frame((math.cos(a + .39) * 3.0, math.sin(a + .39) * 3.0, -5.98), X, Y), 0, 0, 0, .15)
    spun(p, "Primary", (0, -1.0, -5.6), C - N * 3.9, [(0, 1.3), (.5, 1.0), (1, 1.1)], 16)
    for k in range(5): o = Vector((0, -1.0, -5.6)); d = (C - N * 3.9) - o; spun(p, "Secondary", o + d * (.12 + .12 * k), o + d * (.17 + .12 * k), [(0, 1.6), (.5, 1.75), (1, 1.6)], 24)
    # ---- two towers hold the coil at three and nine o'clock: stacks of fins on chrome rods
    for s in (-1, 1):
        x = 5.05 * s
        for dy in (-.75, .75): pipe(p, "Detail", [Vector((3.3 * s, dy * .7, -6.1)), Vector((4.75 * s, dy, -4.9)), Vector((x, dy, -3.8)), Vector((x, dy, -.6))], .2, 8, 4)
        for k in range(9):
            z = -4.6 + .46 * k; w = 1.0 - k * .03 + (.18 if k % 4 == 0 else 0)
            p.slab("Primary", frame((x, 0, z), X, Y), box(-.75 * w, -1.5 * w, .75 * w, 1.5 * w, .35), .17, .04)
            for t in (-1, 1): p.slab("Hardware" if k % 4 else "Accent", frame((x + .7 * w * s, t * .6 * w, z - .02), X, Y), box(-.1, -.42, .1, .42, .04), .21, .03)
        p.slab("Accent", frame((x + .72 * s, 0, -2.75), (0, s, 0), Z), box(-.42, -1.9, .42, 1.9, .18), .24, .05)
        for z in (-4.3, -2.75, -1.2): p.bolt(frame((x + .96 * s, 0, z), (0, s, 0), Z), 0, 0, 0, .18)
        spun(p, "Hardware", (4.6 * s, 0, C.z), (5.75 * s, 0, C.z), [(0, .7), (.2, 1.05), (.8, 1.05), (1, .8)], 24); spun(p, "Accent", (5.7 * s, 0, C.z), (5.95 * s, 0, C.z), [(0, .9), (.6, .82), (1, .6)], 24)
        gauge(p, frame((5.05 * s, 1.62, -2.75), (-1, 0, 0), Z), .66, "Detail", "Secondary", 1.2 + s)
        p.hose([Vector((x, -1.1, -4.0)), Vector((3.9 * s, -3.0, -4.6)), Vector((2.6 * s, -4.0, -3.6)), C - N * 4.4 + Vector((1.7 * s, 0, 0))], .25, "Secondary")
        p.hose([Vector((3.4 * s, 1.0, -6.15)), Vector((3.6 * s, 2.8, -5.0)), Vector((3.0 * s, 2.6, -3.4)), P(rad(180 - 48 * s), 4.9, -.4)], .2, "Accent")
    # ---- the saddle at six o'clock holds the clock on the foot
    for s in (-1, 1): pipe(p, "Primary", [Vector((1.0 * s, 1.8, -6.2)), Vector((1.1 * s, 3.6, -5.9)), P(math.pi - .12 * s, 6.35, -.9), P(math.pi - .12 * s, 6.35, -.45)], .34, 8, 4)
    p.piston(Vector((0, 1.0, -6.0)), P(math.pi, 5.2, -.85), .42, .35)
    # ---- two finned claws rise behind the galaxy: the cage
    for s in (-1, 1):
        path = [Vector((2.0 * s, -2.4, -6.1)), Vector((3.9 * s, -4.8, -4.2)), Vector((4.4 * s, -6.0, -.8)), Vector((3.8 * s, -5.6, 2.8)), Vector((2.6 * s, -4.2, 5.3)), Vector((1.7 * s, -2.9, 6.4))]
        Q = curve(path, 8); m = len(Q) - 1
        pipe(p, "Hardware", path, lambda t: .48 - .3 * t, 10, 8); pipe(p, "Detail", [q + Vector((0, -.5 + .25 * i / 5, 0)) for i, q in enumerate(path)], .1, 6, 6)
        for k in range(2, 19):
            i = int(k / 20 * m); c = Q[i]; t = (Q[i + 1] - Q[i - 1]).normalized(); side = Vector((1, 0, 0)); side = (side - t * side.dot(t)).normalized(); up = t.cross(side)
            if up.dot(c - C) < 0: up, side = -up, -side
            g = 1 - .5 * k / 20; f = frame(c - t * .08, side, up) if side.cross(up).dot(t) > 0 else frame(c + t * .08, side, up)
            p.slab("Primary", f, [(-1.0 * g, -.35), (1.0 * g, -.35), (1.15 * g, .25), (.45 * g, .95 * g), (-.45 * g, .95 * g), (-1.15 * g, .25)], .15, .03)
            if k % 3 == 0: p.slab("Accent", f @ Matrix.Translation((0, 0, -.06)), [(-.4 * g, .5 * g), (.4 * g, .5 * g), (.3 * g, 1.12 * g), (-.3 * g, 1.12 * g)], .27, .04)
            else: p.slab("Secondary", f @ Matrix.Translation((0, 0, .02)), box(-.34 * g, .78 * g, .34 * g, 1.02 * g, .08), .11, .02)
        e = path[-1]; d = (path[-1] - path[-2]).normalized(); spun(p, "Secondary", e, e + d * .55, [(0, .42), (.5, .36), (1, .2)], 12); spun(b.node(f"claw{s + 1}"), "Glow", e + d * .5, e + d * .95, [(0, .2), (.5, .17), (1, .03)], 10)
    # ---- the twelve floating heat sinks of the clock. Each is a node about its own middle
    for i in range(12):
        a = TAU * i / 12; big = i % 3 == 0; o = P(a, 6.5); q = b.node(f"mark{i}", tuple(o))
        if i == 6: o6 = q
        hw = rad(9.6 if big else 7.4); r1 = 7.35 if big else 7.05
        for k, h in enumerate((-.78, -.39, 0, .39)): wedge(q, "Primary", a - hw, a + hw, 5.9, r1 - .09 * abs(k - 1.5), h, h + .2, o, .3)
        wedge(q, "Secondary", a - hw * .34, a + hw * .34, 5.77, 6.1, -.9, .72, o, .08, 1); wedge(q, "Accent" if big else "Secondary", a - hw * .8, a + hw * .8, 6.15, r1 - .45, .59, .8, o, .2); wedge(q, "Detail", a - hw * .55, a + hw * .55, r1 - .42, r1 - .2, .59, .72, o, .05, 2)
        for s in (-1, 1):
            pipe(q, "Secondary", [P(a + s * hw * .9, 6.1, h) - o for h in (-.92, .82)], .14, 8, 1); q.rivet(frame(P(a + s * hw * .5, 6.33, .8) - o, U, N.cross(U)), 0, 0, 0, .12)
        wedge(q, "Glow", a - hw * (.24 if big else .17), a + hw * (.24 if big else .17), 6.25, r1 - .55, .8, .98, o, .08, 1)
        for j in range(3 if big else 1): wedge(q, "Glow", a - hw * .7, a + hw * .7, r1 - .24 - .0, r1 - .08 + .0, -.2 + .39 * (j - (1 if big else 0)), -.19 + .39 * (j - (1 if big else 0)) + .17, o, .04, 2)
    # ---- the last galaxy: two arms of sparks round a hot middle, and dim dust between them
    g = b.node("galaxy", tuple(C), None, 0)
    gr = random.Random(4)

    def spark(a, r, h, size):
        o = P(a, r, h) - C
        e1, e2 = D(a) * size, T(a) * size * .7
        pts = [o + e1, o + e2, o - e1, o - e2, o + N * size * .45, o - N * size * .45]
        bm = g.mesh["Glow"]
        vs = [bm.verts.new(v) for v in pts]
        for k in range(4):
            bm.faces.new((vs[k], vs[(k + 1) % 4], vs[4]))
            bm.faces.new((vs[(k + 1) % 4], vs[k], vs[5]))

    # Each of the two great arms is a bundle of hair-fine threads, with two faint arms between them.
    def spiral(arm, r): return arm + 3.6 * math.log(r / 0.8)
    for arm in (0, math.pi):
        for off, lift, r0, r1, wide in ((0.0, 0.05, 0.8, 3.95, 0.13), (0.42, 0.0, 1.0, 3.6, 0.065), (-0.4, -0.02, 1.15, 3.85, 0.065), (0.8, -0.05, 1.5, 3.3, 0.045), (math.pi / 2, -0.1, 1.2, 3.7, 0.04)):
            line = [P(spiral(arm + off, r0 + (r1 - r0) * i / 18), r0 + (r1 - r0) * i / 18, lift) - C for i in range(19)]
            pipe(g, "Glow", line, lambda t, w=wide: w * (1 - 0.8 * t) + 0.012, 3, 1)
    # A ring of white heat round the dark middle, and red cracks over the ember itself.
    pipe(g, "Glow", [P(TAU * i / 40, 0.86, 0.05) - C for i in range(41)], 0.075, 4, 1)
    for k in range(3):
        way = [Vector((gr.gauss(0, 1), gr.gauss(0, 1), gr.gauss(0, 1))).normalized() for _ in range(2)]
        pipe(g, "Glow", [way[0].lerp(way[1], i / 6).normalized() * 0.6 for i in range(7)], 0.035, 3, 1)
    for bm in (b.node("ember", tuple(C), None, 0).mesh["Hardware"],):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.58)
    # The star dust: many tiny points, thick on the arms and thin between them.
    f = b.node("starfield", tuple(C), None, 0, ornament=True)

    def mote(a, r, h, size):
        o = P(a, r, h) - C
        e1, e2 = D(a) * size, T(a) * size
        vs = [f.mesh["Glow"].verts.new(v) for v in (o + e1 + N * size * 0.5, o - e1 * 0.5 + e2 + N * size * 0.5, o - e1 * 0.5 - e2 + N * size * 0.5, o - N * size * 0.8)]
        for i, j, k in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)):
            f.mesh["Glow"].faces.new((vs[i], vs[j], vs[k]))

    for i in range(720):
        r = 0.95 + 3.0 * gr.random() ** 1.25
        mote(spiral(math.pi * (i % 2), r) + gr.gauss(0, 0.3), r + gr.gauss(0, 0.1), gr.uniform(-0.1, 0.22) * (1.2 - r / 4), gr.uniform(0.03, 0.085) if i % 17 else 0.15)
    for i in range(110):
        r = 1.1 + 3.2 * gr.random() ** 1.1
        mote(spiral(math.pi * (i % 2), r) + gr.gauss(0, 0.5), r, gr.uniform(0.3, 0.42), 0.13 if i % 9 == 0 else gr.uniform(0.05, 0.085))
    for i in range(300):
        mote(gr.uniform(0, TAU), 0.95 + 3.05 * gr.random() ** 0.8, gr.uniform(-0.45, -0.25), gr.uniform(0.035, 0.07))
    # ---- small fittings
    for i in range(12):
        a = TAU * i / 12; q = [n_[1] for n_ in b.nodes if n_[0] == f"mark{i}"][0]; o = P(a, 6.5); hw = rad(9.6 if i % 3 == 0 else 7.4)
        for s in (-1, 1):
            for r, h in ((6.3, .82), (6.8, .82), (6.3, -.95)): fr = frame(P(a + s * hw * .62, r, h) - o, U, N.cross(U) if h > 0 else -N.cross(U)); q.bolt(fr, 0, 0, 0, .1)
            pipe(q, "Detail", [P(a + s * hw * .93, r, -.95) - o for r in (6.05, 6.9)], .055, 6, 1)
            for k in range(3): pipe(q, "Secondary", [P(a + s * hw * (1.0), r, -.49 + .39 * k) - o for r in (6.1, 6.75)], .045, 5, 1)
    for i in range(60):       # the minutes, cut into the rim of the dish
        a = TAU * i / 60; long_ = i % 5 == 0; pipe(p, "Detail" if long_ else "Secondary", [P(a, 3.35 if long_ else 3.55, -.93 if long_ else -.86), P(a, 3.85, -.68)], .07 if long_ else .045, 5, 1)
    for i in range(24):
        a = TAU * i / 24; p.rivet(frame(P(a, 4.6, -.43), U, N.cross(U)), 0, 0, 0, .12)
    for s in (-1, 1):
        for k in range(9):
            z = -4.6 + .46 * k
            for y in (-1.15, 1.15): p.rivet(frame((5.05 * s + .25 * s, y, z + .17), X, Y), 0, 0, 0, .11)
        for y in (-1.0, 1.0): spun(p, "Secondary", (3.6 * s, y * 1.6, -6.35), (3.6 * s, y * 1.6, -5.0), [(0, .45), (.1, .55), (.2, .42), (.8, .42), (.9, .55), (1, .3)], 14); [spun(p, "Accent", (3.6 * s, y * 1.6, z), (3.6 * s, y * 1.6, z + .1), [(0, .5), (.5, .55), (1, .5)], 14) for z in (-5.9, -5.65, -5.4)]
        path = [Vector((2.0 * s, -2.4, -6.1)), Vector((3.9 * s, -4.8, -4.2)), Vector((4.4 * s, -6.0, -.8)), Vector((3.8 * s, -5.6, 2.8)), Vector((2.6 * s, -4.2, 5.3)), Vector((1.7 * s, -2.9, 6.4))]
        pipe(p, "Secondary", [q_ + Vector((.42 * s, 0, 0)) for q_ in path], .12, 7, 6)
        Q = curve(path, 8)
        for k in range(1, 12): c = Q[int(k / 12 * (len(Q) - 1))]; spun(p, "Detail", c + Vector((.3 * s, 0, 0)), c + Vector((.62 * s, 0, 0)), [(0, .2), (.5, .2), (1, .12)], 8)
    label(p, frame((0, 4.45, -6.62), (-1, 0, 0), Z), 2.6, .5, "Detail", 2, 5); stripes(p, frame((0, -4.45, -6.62), X, Z), 2.6, .5, 6, "Accent", "Hardware")
    # ---- shards of fins that have come off
    rr = random.Random(9)
    for i in range(9):
        q = b.node(f"shard{i}", tuple(P(TAU * i / 9 + .3, 5.6 + .5 * (i % 3), 1.3 + .35 * (i % 2)))); w, h = rr.uniform(.35, .7), rr.uniform(.45, .9); o = [(-w, -h * .4), (w * .2, -h), (w, h * .1), (w * .1, h), (-w * .7, h * .5)]
        q.slab("Glow", frame((0, 0, -.1), X, Y), [(x * .6, y * .6) for x, y in o], .2, .03)
    b.spots["C"] = list(C); b.spots["N"] = list(N); b.spots["W"] = list(W)
    for _, q_, _, _ in b.nodes: q_.bevel = q_.soft = 0
    b.shine = dict(Primary=(.45, .48), Secondary=(.8, .6), Accent=(.45, .25), Detail=(.95, .2), Hardware=(.5, .5), Red=(.4, .3))


    return b
