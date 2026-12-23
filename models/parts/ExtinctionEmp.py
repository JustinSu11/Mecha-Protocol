"""ExtinctionEmp, "DeadAir". Extinction EMP, "DeadAir", Ice Age. The cooler of a quantum computer, gold discs and rods, frozen over. Its outer shell has burst into plates that float. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#22324f", Secondary="#8494ae", Accent="#a8741f", Hardware="#1a1e29", Detail="#d5dbe6", Gold="#d8a038", Copper="#d9873f", Ivory="#eef6ff", Foam="#a8dcff")
MESHES = {
    "Primary.HaloA": [("plate*", ("Primary", "Hardware", "Secondary")), ("chip*", ("Primary",)), ("slit*", None)],
    "Detail.HaloA": [("plate*", ("Accent", "Gold", "Detail", "Ivory", "Foam", "Copper")), ("chip*", ("Accent", "Detail", "Ivory", "Foam"))],
    "Primary": [("*", ("Primary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock", "Secondary", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#b4e2ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def cold(point, facing):
    """The heart of ice: each face its own blue, pale in the middle. The light strips on the rims are calmer."""
    if point.z < 3.8:
        return (0.55, 0.75, 1.0)
    face_ = 0.5 + 0.5 * noise.noise(facing * 2.3 + point * 0.25)
    core = max(0.0, 1 - math.hypot(point.x, point.y) / 1.9)
    k = min(1.0, max(0.0, (face_ - 0.35) * 2.2 + core * 0.45))
    return (0.04 + 0.66 * k, 0.2 + 0.7 * k, 0.6 + 0.4 * k)


SHADES = {"Glow": cold}


def build():
    b = Remake("ExtinctionEmp", (14, 14, 14), PAINTS, MESHES); p = b.main; p.bevel = 0
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); D = math.radians
    def fr(a, r, z=0, u=0): e, t = P2(a, 1), P2(a + math.pi / 2, 1); return face(e * r + t * u + Vector((0, 0, z)), t, Vector(Z), e)
    def zt(q, ch, prof, n=48, o=0): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    def zs(q, ch, prof, n=48, o=0): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof])
    rr = random.Random(31)
    def rv(): return Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized()
    def needle(q, ch, a, d, L, r): # a crystal: six flat sides and a point
        a, d = Vector(a), Vector(d).normalized(); spun(q, ch, a, a + d * L, [(0, r * .6), (.3, r), (1, .012)], 6)
    # ---- the foot: the vacuum flange it hangs from
    zs(p, "Hardware", [(-7, 4.9), (-6.75, 5.4), (-6.3, 5.4), (-6.1, 4.9)], 8, D(22.5))
    for i in range(8): stripes(p, fr(D(45 * i), 5.0, -6.52), 2.6, .34, 4, "Secondary", "Hardware"); p.bolt(frame(P2(D(45 * i + 22.5), 4.9, -6.14), X, Y), 0, 0, 0, .25)
    zs(p, "Hardware", [(-6.15, 4.3), (-5.85, 4.55), (-5.6, 4.3)], 48)
    zt(p, "Primary", [(-5.62, 3.4), (-5.62, 4.2), (-5.4, 4.2), (-5.4, 3.4)], 48)
    for i in range(20): p.bolt(frame(P2(D(18 * i + 9), 3.85, -5.4), X, Y), 0, 0, 0, .15)
    # the neck that carries the first disc on the flange
    zs(p, "Hardware", [(-5.65, 3.2), (-5.4, 2.9), (-4.85, 3.1)], 32); zt(p, "Gold", [(-5.3, 2.85), (-5.3, 3.15), (-5.1, 3.15), (-5.1, 2.85)], 40)
    for i in range(12): p.slab("Secondary", fr(D(30 * i), 3.05, -5.15), box(-.2, -.42, .2, .42, .08), .3, .05); p.bolt(fr(D(30 * i), 3.36, -5.15), 0, 0, 0, .11)
    # ---- five gold discs, each smaller and colder than the one before
    DISCS = [(-4.9, 5.15, .5), (-2.6, 4.35, .42), (-.3, 3.55, .38), (1.85, 2.75, .34), (3.75, 1.95, .34)]
    for k, (z, R, h) in enumerate(DISCS):
        zt(p, "Accent", [(z, .5), (z, R - .14), (z + .1, R), (z + h - .1, R), (z + h, R - .14), (z + h, .5)], 56)
        zt(p, "Gold", [(z + h - .02, R - .5), (z + h - .02, R - .24), (z + h + .1, R - .28), (z + h + .1, R - .46)], 56)
        zt(p, "Hardware", [(z + h - .02, R * .34), (z + h - .02, R * .68), (z + h + .06, R * .65), (z + h + .06, R * .37)], 40)
        for i in range(int(R * 3)): p.slab("Secondary", fr(TAU * i / int(R * 3), R * .51, 0) if False else frame(P2(TAU * i / int(R * 3), R * .51, z + h + .05), P2(TAU * i / int(R * 3), 1), P2(TAU * i / int(R * 3) + math.pi / 2, 1)), box(-R * .09, -.08, R * .09, .08), .08, .02)
        n = int(R * 4.5)
        for i in range(n):
            a = TAU * i / n + .1 * k; p.rivet(frame(P2(a, R - .37, z + h + .08), X, Y), 0, 0, 0, .12)
            if i % 3 == 1: spun(p, "Hardware", P2(a + .1, R * .72, z + h - .05), P2(a + .1, R * .72, z + h + .08), [(0, .22), (1, .2)], 8)
        g = b.node(f"rim{k}", (0, 0, 0), None, 0); zt(g, "Glow", [(z + h * .3, R - .05), (z + h * .3, R + .07), (z + h * .7, R + .07), (z + h * .7, R - .05)], 56)
        for i in range(int(R * 2.2)): # notches that hold the light strip
            a = TAU * i / int(R * 2.2) + .3 * k; p.slab("Accent", fr(a, R - .06, z + h / 2), box(-.16, -h / 2, .16, h / 2, .04), .22, .04)
        # frost on the rim: feathers of needles
        for i in range(int(R * 1.5)):
            a = rr.random() * TAU
            for j in range(rr.randint(2, 3)):
                a2 = a + rr.uniform(-.09, .09); needle(p, "Ivory" if rr.random() < .7 else "Foam", P2(a2, R - .05, z + rr.uniform(0, h * .4)), P2(a2, 1, rr.uniform(-1.1, -.15)), rr.uniform(.25, .85), rr.uniform(.06, .12))
            for j in range(3): p_ = P2(a + rr.uniform(-.14, .14), R - rr.uniform(.05, .5), z + h); shard(p, "Ivory", lambda bm, at=p_: bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rr.uniform(.13, .27), matrix=Matrix.Translation(at)), [(p_ + Vector((0, 0, .09)), Vector((0, 0, 1)))])
    # ---- the rods that carry each disc, with collars and nuts
    for k in range(4):
        (z0, R0, h0), (z1, R1, h1) = DISCS[k], DISCS[k + 1]; r = min(R0, R1) * .84
        for i in range(4 if k < 3 else 3):
            a = D(90 * i + 45 + 20 * k) if k < 3 else D(120 * i + 30); c0, c1 = P2(a, r, z0 + h0), P2(a, r, z1)
            spun(p, "Detail", c0, c1, [(0, .17), (1, .17)], 10)
            for c, s in ((c0, 1), (c1, -1)): spun(p, "Gold", c, c + Vector((0, 0, s * .34)), [(0, .42), (.5, .36), (1, .24)], 12); p.bolt(frame(c - Vector((0, 0, s * (h0 if s > 0 else -h1) * 0)), X, Y if s > 0 else (0, -1, 0)), 0, 0, 0, .0001 + .14)
            spun(p, "Secondary", c0.lerp(c1, .42), c0.lerp(c1, .58), [(0, .2), (.15, .32), (.85, .32), (1, .2)], 12)
    # ---- the lines: bundles of copper coax that run from disc to disc, each with a loop to take up the shrinking, and an attenuator
    for k in range(4):
        (z0, R0, h0), (z1, R1, h1) = DISCS[k], DISCS[k + 1]
        for g_, a0 in enumerate((D(8 + 37 * k), D(128 + 37 * k), D(248 + 37 * k))):
            for j in range(4):
                a = a0 + (j - 1.5) * .42 / (R1 + .2); ro = R1 * .9; za, zb = z0 + h0, z1
                pipe(p, "Copper" if g_ != 1 else "Gold", [P2(a, ro * .92, za), P2(a, ro * .92, za + .35), P2(a, ro + .55 + .14 * (j % 2), za + (zb - za) * .42), P2(a, ro * .86, za + (zb - za) * .66), P2(a, ro * .95, zb - .2), P2(a, ro * .95, zb)], .085, 6, 4)
                m_ = P2(a, ro * .92, za); spun(p, "Gold", m_, m_ + Vector((0, 0, .5)), [(0, .13), (.2, .17), (.8, .17), (1, .12)], 8)
            f = fr(a0, R1 * .9 * .92 - .1, z0 + h0 + .3); p.slab("Hardware", f, box(-.5, -.16, .5, .16, .05), .34, .04); [p.rivet(f, u, 0, .34, .09) for u in (-.36, .36)]
    # ---- in the middle: the pulse tubes, the still, the coil of the heat exchanger, the mixing chamber
    for s in (-1, 1):
        c = Vector((s * 1.55, s * .5, 0)); spun(p, "Secondary", c + Vector((0, 0, -4.4)), c + Vector((0, 0, -2.6)), [(0, .95), (.1, .72), (.9, .72), (1, .95)], 24)
        for z in (-3.95, -3.55, -3.15): spun(p, "Accent", c + Vector((0, 0, z)), c + Vector((0, 0, z + .18)), [(0, .85), (1, .85)], 24)
    spun(p, "Hardware", (0, 0, -4.4), (0, 0, 3.8), [(0, .5), (1, .42)], 16)
    zs(p, "Secondary", [(-2.18, 1.0), (-2.05, 1.65), (-.65, 1.65), (-.3, 1.1)], 24); zt(p, "Accent", [(-1.75, 1.55), (-1.75, 1.8), (-1.5, 1.8), (-1.5, 1.55)], 32); zt(p, "Accent", [(-1.05, 1.55), (-1.05, 1.8), (-.8, 1.8), (-.8, 1.55)], 32)
    for i in range(12): p.rivet(fr(D(30 * i), 1.66, -1.28), 0, 0, 0, .13)
    coil(p, "Copper", (0, 0, .15), (0, 0, 1.8), 1.45, 7, .13, 7, 22); coil(p, "Gold", (0, 0, .15), (0, 0, 1.8), .9, 9, .09, 6, 18)
    zs(p, "Gold", [(2.25, .7), (2.4, 1.15), (3.45, 1.15), (3.7, .8)], 20); zt(p, "Hardware", [(2.7, 1.1), (2.7, 1.3), (3.1, 1.3), (3.1, 1.1)], 20)
    for i in range(10): p.bolt(fr(D(36 * i), 1.3, 2.9), 0, 0, 0, .12)
    # ---- the smallest disc carries a heart of ice
    ic = b.node("ice", (0, 0, 0), None, 0)
    def crystal(q, a, d, L, r):
        a, d = Vector(a), Vector(d).normalized(); spun(q, "Glow", a, a + d * L, [(0, r * .7), (.55, r), (.72, r * .86), (1, .02)], 6)
    crystal(ic, (0, 0, 3.9), (0, 0, 1), 3.0, .98)
    for i in range(6):
        a = D(60 * i + 15); crystal(ic, P2(a, .55, 4.0), P2(a, .55, 1), 2.2 if i % 2 else 1.55, .52 if i % 2 else .42)
    for i in range(9):
        a = D(40 * i); crystal(ic, P2(a, 1.0, 4.0), P2(a, 1.0, .55), rr.uniform(.7, 1.2), .25)
    for i in range(3): # three gold claws keep it
        a = D(120 * i + 75); pipe(p, "Accent", [P2(a, 1.7, 4.0), P2(a, 1.85, 4.4), P2(a, 1.55, 4.75), P2(a, 1.2, 4.9)], lambda t: .24 * (1 - .6 * t), 8, 5); spun(p, "Gold", P2(a, 1.75, 4.0), P2(a, 1.75, 4.45), [(0, .42), (.7, .36), (1, .22)], 12)
    # ---- the burst shell: thick curved plates with torn edges, floating around the cold
    def plate(i, a0, a1, z0, z1, R):
        am, zm = (a0 + a1) / 2, (z0 + z1) / 2; R_ = R; c = P2(am, R, zm); q = b.node(f"plate{i}", tuple(c), None, .05); N = 14
        lo = [z0 + (rr.uniform(-.05, .42) if j not in (0, N) else .55) for j in range(N + 1)]; hi = [z1 - (rr.uniform(-.05, .42) if j not in (0, N) else .55) for j in range(N + 1)]
        Ang = [a0 + (a1 - a0) * j / N for j in range(N + 1)]
        def band(ch, r0, r1, za, zb, js=range(N + 1), c_=.07):
            rings = []
            for j in js:
                e = P2(Ang[j], 1); A, B = za(j), zb(j); rings.append([tuple(e * r + Vector((0, 0, z)) - c) for r, z in ((r0, A + c_), (r0 + c_, A), (r1 - c_, A), (r1, A + c_), (r1, B - c_), (r1 - c_, B), (r0 + c_, B), (r0, B - c_))])
            q.loft(ch, FLAT, rings)
        band("Primary", R - .25, R + .2, lambda j: lo[j], lambda j: hi[j])
        band("Hardware", R - .36, R - .22, lambda j: z0 + .8, lambda j: z1 - .8)
        for j in (3, 7, 11): band("Accent", R - .46, R - .34, lambda j: z0 + 1.0, lambda j: z1 - 1.0, (j - 1, j), .03)
        band("Secondary", R + .16, R + .38, lambda j: z0 + 1.15, lambda j: z1 - 1.15, range(2, N - 1))
        band("Hardware", R + .34, R + .5, lambda j: zm - .34, lambda j: zm + .34, range(3, N - 2), .05)
        for zz in (z0 + .82, z1 - .82): band("Accent", R + .18, R + .34, lambda j: zz - .1, lambda j: zz + .1, range(1, N), .03)
        def at(j, z, off): a = Ang[j]; return face(P2(a, R + off) + Vector((0, 0, z)) - c, P2(a + math.pi / 2, 1), Vector(Z), P2(a, 1))
        for j in range(3, N - 2, 2):
            for z in (z0 + 1.45, z1 - 1.45): q.bolt(at(j, z, .38), 0, 0, 0, .17)
        for j in (2, N - 2): spun(q, "Gold", at(j, zm, .2) @ Vector((0, -.55, .25)), at(j, zm, .2) @ Vector((0, .55, .25)), [(0, .2), (.12, .34), (.88, .34), (1, .2)], 12)
        for j in (5, 7, 9): q.slab("Detail", at(j, zm, .5), box(-.09, -.2, .09, .2), .1, .02)
        g = b.node(f"slit{i}", tuple(c), None, 0)
        rings = [[tuple(P2(Ang[j], r) + Vector((0, 0, z)) - c) for r, z in ((R - .46, zm - .13), (R - .34, zm - .13), (R - .34, zm + .13), (R - .46, zm + .13))] for j in range(2, N - 1)]; g.loft("Glow", FLAT, rings)
        # frost and ice hang on the torn edges
        for j in range(N + 1):
            for z, s in ((lo[j], -1), (hi[j], 1)):
                for k in range(2 if j % 5 in (1, 2) else 0):
                    e = P2(Ang[j] + rr.uniform(-.03, .03), 1); at_ = e * (R + rr.uniform(-.2, .22)) + Vector((0, 0, z - s * .05)) - c
                    needle(q, "Ivory" if k == 0 else "Foam", at_, Vector((e.x * .2, e.y * .2, s)) + rv() * .35, rr.uniform(.3, .9) if s < 0 else rr.uniform(.2, .45), rr.uniform(.08, .17))
        return list(c)
    PL = [(D(101), D(150), -3.8, .2), (D(162), D(208), -.9, 2.9), (D(228), D(275), -3.6, .8), (D(295), D(341), -.2, 3.4), (D(-5), D(40), -4.0, -.4)]
    b.spots["plates"] = [plate(i, *q, 6.3) for i, q in enumerate(PL)]
    # ---- chips of the shell
    for i in range(10):
        a = D(36 * i + 20); c = P2(a, rr.uniform(5.6, 6.5), rr.uniform(-3.0, 5.6)); q = b.node(f"chip{i}", tuple(c), None, .04); s = rr.uniform(.35, .7); o = [(-s, -s * .7), (s * .3, -s), (s, s * .2), (s * .1, s), (-s * .7, s * .4)]
        f = face((0, 0, 0), P2(a + math.pi / 2, 1), Vector(Z), P2(a, 1)); q.slab("Primary", f, o, .34, .08); q.slab("Accent", f @ Matrix.Translation((0, 0, -.1)), [(x * .85, y * .85) for x, y in o], .14, .03); q.rivet(f, 0, 0, .34, .14)
        for j in range(4): needle(q, "Ivory", f @ Vector((*o[j], .1)), f.to_3x3() @ Vector((o[j][0], o[j][1], .2)), rr.uniform(.25, .6), .09)
    b.spots["chips"] = 10
    b.shine = dict(Primary=(.55, .32), Secondary=(.85, .3), Accent=(.93, .36), Hardware=(.6, .42), Detail=(.92, .22), Gold=(.95, .3), Copper=(.95, .28), Ivory=(.05, .45), Foam=(.3, .15))


    return b
