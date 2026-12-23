"""MilitaryRamPlate, "MinePlow". Military ram plate "Mine Plow": two combs of long curved tines on a shear shaft, a skid shoe between them, a swept moldboard over them and a mine detector coil in the middle. +y front"""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(Primary="#56652f", Secondary="#c49452", Accent="#76803f", Hardware="#141416", Detail="#a4a6a6", Red="#b8321c", Ivory="#e8e0c8", Copper="#c06a32", Foam="#2a2c22", Gold="#e0ab3c")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow.HaloA": [("scan", ("Glow",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def radar(point, _facing):
    """The detector screen is dark green with a bright wedge that goes around with it. The tines and lamps are pale green."""
    dx, dz = point.x, point.z - 1.45
    if math.hypot(dx, dz) < 2.75 and point.y < 3.6:
        behind = (math.atan2(dx, dz) % (2 * math.pi)) / (2 * math.pi)
        k = max(0, 1 - behind * 2.2)
        return (0.04 + 0.5 * k * k, 0.24 + 0.76 * k, 0.07 + 0.45 * k * k)
    return (0.95, 1.0, 0.9) if point.z > 4 else (0.02, 0.3, 0.05)


SHADES = {"Glow": radar}


def build():
    b = Remake("MilitaryRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(11)
    def link(q, a, c, n, r=.34, t=.1, ch="Detail", sag=1.0):
        """A chain that sags from a to c: oval links turned a quarter against each other."""
        a, c = Vector(a), Vector(c); P = lambda u: a.lerp(c, u) + Vector((0, 0, -sag * 4 * u * (1 - u)))
        for i in range(n):
            m = P((i + .5) / n); d = (P((i + 1) / n) - P(i / n)); L = d.length * .72; d.normalize(); s1 = d.cross(Vector(Y)).normalized(); s2 = d.cross(s1); w = s1 if i % 2 else s2
            q.loop(ch, [m + d * math.cos(TAU * k / 10) * L + w * math.sin(TAU * k / 10) * r for k in range(10)], t, 5)
    A = math.radians(16)
    for s in (1, -1):
        D = Vector((s * math.cos(A), -math.sin(A), 0)); N = Vector((s * math.sin(A), math.cos(A), 0)); O = Vector((s * 2.0, 1.25, 0)); P = lambda u, n, z: O + D * u + N * n + Vector((0, 0, z))
        face_ = lambda u, n, z: frame(P(u, n, z), -D * s, Z)  # a plane that looks forward
        # the moldboard: a concave sand-colored blade in three bolted sections, with a rolled lip and stiffening ribs
        prof = lambda z: .65 * ((z - 1.6) / 3.4) ** 2 - .35
        Zs = [-1.5, -.6, .4, 1.6, 2.8, 3.9, 4.8]
        zt = lambda u: 4.8 - 2.0 * max(0, min(1, (u - 2.6) / 7.2)); H = lambda u, z: z if z <= 1.6 else 1.6 + (z - 1.6) * (zt(u) - 1.6) / 3.2
        for u0, u1 in ((0, 3.15), (3.25, 6.55), (6.65, 9.75)):
            p.loft("Secondary", FLAT, [[P(u, prof(H(u, z)), H(u, z)) for z in Zs] + [P(u, prof(H(u, z)) - .55, H(u, z)) for z in reversed(Zs)] for u in (u0, (u0 + u1) / 2, u1)])
            for u in (u0 + .35, u1 - .35):
                for z in (-.9, .6, 1.9, zt(u) - .9): p.bolt(face_(u, prof(z) + .02, z), 0, 0, 0, .19)
        for u in (0.0, 3.2, 6.6, 9.8):
            p.bent("Primary", [P(u, prof(H(u, z)) + .12, H(u, z)) for z in Zs], [.62] * 7, .42, D)
            for z in (-.2, 1.4, H(u, 3.2), H(u, 4.3)): p.rivet(face_(u, prof(z) + .34, z), 0, 0, 0, .15)
        pipe(p, "Primary", [P(u, prof(zt(u)) - .05, zt(u) + .2) for u in (-.1, 2.6, 6.0, 9.9)], .48, 12, 1)
        for u in (1.0, 2.2, 4.3, 5.5, 7.6, 8.8): spun(p, "Hardware", P(u - .22, prof(zt(u)) - .05, zt(u - .22) + .2), P(u + .22, prof(zt(u)) - .05, zt(u + .22) + .2), [(0, .52), (.2, .62), (.8, .62), (1, .52)], 14)
        stripes(p, face_(4.9, prof(2.9) + .06, 2.9), 2.6, .9, 5, "Secondary", "Hardware")
        for i in range(4): # spare track links hung on the outer section as extra armor
            u = 7.2 + i * .68; z = .9; n = prof(z) + .3; p.slab("Hardware", face_(u, n, z), box(-.29, -1.55, .29, 1.55, .14), .4, .09)
            for dz in (-1.0, 0, 1.0): p.slab("Detail", face_(u, n + .36, z + dz), box(-.3, -.16, .3, .16, .06), .2, .05)
            spun(p, "Detail", P(u - .34, n + .15, z + 1.55), P(u + .34, n + .15, z + 1.55), [(0, .16), (1, .16)], 8); spun(p, "Detail", P(u - .34, n + .15, z - 1.55), P(u + .34, n + .15, z - 1.55), [(0, .16), (1, .16)], 8)
        label(p, face_(5.0, prof(.2) + .06, .2), 1.9, .9, "Ivory", 3, 2 + s)
        base = P(8.6, -.1, zt(8.6) + .55); p.slab("Hardware", frame(P(7.6, -.9, zt(8.6) + .25), D * s if s > 0 else -D * s, N), box(0, 0, 1.9, 1.3, .2) if s > 0 else box(-1.9, 0, 0, 1.3, .2), .35, .08)
        for i in range(3):
            o = P(7.95 + i * .65, -.35, zt(8.6) + .5); d = (N * .75 + Vector((s * .25 * (i - 1), 0, .65))).normalized(); spun(p, "Accent", o, o + d * 1.25, [(0, .26), (.15, .32), (.85, .32), (1, .36), (1, .24), (.9, .22)], 12); spun(p, "Hardware", o + d * .4, o + d * .6, [(0, .38), (1, .38)], 10)
        # vision slot: a slatted steel guard in the middle section
        for i in range(5): p.slab("Hardware", face_(3.95 + i * .48, prof(1.3) - .02, 1.3), box(-.14, -.9, .14, .9, .1), .22, .05)
        # the fold-out extension at the outer end
        E_ = lambda u, z: P(9.95 + u, -.35 - u * .55, z)
        p.loft("Primary", FLAT, [[E_(u, z) + N * d for u, z, d in ((0, -1.2, 0), (0, 2.8, 0), (0, 2.8, -.4), (0, -1.2, -.4))], [E_(u, z) + N * d for u, z, d in ((1.0, -.6, 0), (1.0, 1.8, 0), (1.0, 1.8, -.4), (1.0, -.6, -.4))]])
        for z in (-.3, 1.0, 2.3): spun(p, "Hardware", P(9.9, -.1, z - .45), P(9.9, -.1, z + .45), [(0, .26), (.15, .34), (.85, .34), (1, .26)], 10)
        for z in (.1, 1.4): p.bolt(frame(E_(.65, z) + N * .02, -D * s, Z), 0, 0, 0, .18)
        # behind the blade: a ladder of dark beams, the dark structure shows in the gap below
        for z in (-.7, 3.6): pipe(p, "Hardware", [P(.2, -1.3, z), P(9.6, -1.3, z)], .45, 8, 1)
        for u in (1.2, 4.0, 6.8, 9.4):
            pipe(p, "Primary", [P(u, -1.3, -.9), P(u, -1.3, 3.8)], .34, 8, 1); pipe(p, "Hardware", [P(u, -1.25, .9), P(u, -.55, 1.0)], .3, 8, 1)
            for z in (-.7, 3.6): spun(p, "Detail", P(u, -1.3, z), P(u, -1.95, z), [(0, .34), (.6, .34), (1, .22)], 8)
        for u0, u1 in ((1.2, 4.0), (6.8, 9.4)): pipe(p, "Primary", [P(u0, -1.3, -.7), P(u1, -1.3, 3.6)], .22, 6, 1)
        # lift cylinders and push arms to the mech
        p.piston((s * 4.2, -3.2, -2.8), P(2.6, -1.4, 2.2), .72, .42); p.piston((s * 9.0, -3.3, 3.2), P(7.4, -1.6, 1.0), .5, .4)
        pipe(p, "Primary", [(s * 6.0, -3.5, -1.0), P(5.2, -1.5, -.7)], .7, 10, 1)
        for q_ in ((s * 4.2, -3.2, -2.8), (s * 9.0, -3.3, 3.2), (s * 6.0, -3.5, -1.0)): spun(p, "Accent", Vector(q_) - Vector((.55, 0, 0)), Vector(q_) + Vector((.55, 0, 0)), [(0, .65), (.15, .85), (.85, .85), (1, .65)], 14); boltring(p, Vector(q_) + Vector((.58 * s, 0, 0)), Y, Z, .45, 5, .12)
        braid(p, [P(1.0, -1.7, 3.4), (s * 4.6, -2.8, 3.2), (s * 5.6, -3.0, .6), (s * 4.9, -2.9, -1.6)], .24, "Red", "Hardware")
    # the shear shaft that carries the tines, in bearing blocks
    for s in (1, -1):
        pipe(p, "Hardware", [(s * 2.2, 1.3, -1.8), (s * 11.9, -1.4, -1.8)], .62, 14, 1)
        for u in (0, 1):
            x = 2.4 if u == 0 else 11.7; y = 1.25 - (x - 2.0) * math.tan(A); spun(p, "Primary", (x - .35, y, -1.8), (x + .35, y, -1.8), [(0, .85), (.2, 1.05), (.8, 1.05), (1, .85)], 16); spun(p, "Detail", (s * x + s * .35, y, -1.8) if False else (s * (x + .35), y, -1.8), (s * (x + .65), y, -1.8), [(0, .45), (.7, .45), (1, .25)], 8)
    # the tines: a clamp with its two shear rivets, a long curved blade, a hardened shoe, and a strip of light along its front
    tips = []
    for s in (1, -1):
        for i in range(5):
            x = s * (2.85 + i * 2.05); y = 1.25 - (abs(x) - 2.0) * math.tan(A) + .15
            C = [Vector((x, y + dy, z)) for dy, z in ((.1, -1.6), (.9, -2.6), (1.35, -4.1), (1.85, -5.6), (2.5, -6.8), (3.3, -7.7))]
            p.horn("Detail", C, [.75, .9, .82, .66, .48, .16], 6, .42, (0, .8, .6))
            p.horn("Hardware", [C[3].lerp(C[4], .4), C[4], C[4].lerp(C[5], .6), C[5] + Vector((0, .25, -.05))], [.74, .62, .42, .08], 6, .55, (0, .8, .6))
            spun(p, "Primary", (x - .55, y, -1.8), (x + .55, y, -1.8), [(0, .8), (.12, .98), (.88, .98), (1, .8)], 16)
            p.slab("Secondary", frame((x - .42, y + .55, -2.95), X, (0, -.45, 1)), box(0, 0, .84, 1.5, .18), .7, .12)
            for z, r in ((-1.95, .2), (-2.65, .14)): p.bolt(frame((x, y + 1.0 + (z + 1.95) * -.05, z), (-1, 0, 0), Z), 0, 0, 0, r)
            for k in (1, 2, 3): o = C[k] + Vector((s * .0, 0, 0)); [p.rivet(frame(o + Vector((e * .36, 0, 0)), (0, e, 0), Z), 0, 0, 0, .11) for e in (-1, 1)]
            j = len(tips); q = b.node(f"tine{j}")
            for e in (-1, 1): pipe(q, "Glow", [C[k] + Vector((e * .36, .12, .1)) for k in (1, 2, 3, 4)], .1, 6, 4)
            pipe(q, "Glow", [C[k] + Vector((0, .8 * w, .6 * w)) for k, w in ((1, .9), (2, .84), (3, .68), (4, .5))], .085, 6, 4)
            tips.append([x, y + 3.3, -7.7])
    b.spots["tips"] = tips
    # the skid shoe: a turned-up sled that rides the ground, on two parallel links with a spring
    p.bent("Detail", [(0, -1.2, -7.2), (0, .2, -7.75), (0, 2.6, -7.75), (0, 3.9, -7.2), (0, 4.6, -6.2)], [3.0, 3.3, 3.3, 3.0, 2.2], .5, X)
    for s in (1, -1):
        p.bent("Primary", [(s * 1.3, -.6, -7.0), (s * 1.3, .6, -7.25), (s * 1.3, 3.2, -7.2), (s * 1.3, 4.1, -6.3)], [.35, .35, .35, .35], .55, X)
        for y in (.3, 1.6, 2.9): p.rivet(frame((s * 1.55, y, -7.2), (0, s, 0), Z), 0, 0, 0, .15)
        for z0, z1 in ((-2.6, -6.5), (-1.2, -5.0)):
            a, c = Vector((s * 1.15, -1.4, z0)), Vector((s * 1.15, 1.9, z1)); pipe(p, "Hardware", [a, c], .28, 8, 1)
            for o in (a, c): spun(p, "Secondary", o - Vector((.3, 0, 0)), o + Vector((.3, 0, 0)), [(0, .38), (.2, .48), (.8, .48), (1, .38)], 12); p.bolt(frame(o + Vector((s * .32, 0, 0)), (0, s, 0), Z), 0, 0, 0, .18)
        p.slab("Primary", frame((s * 1.15 - .2, 1.7, -7.5), Y, Z), box(0, 0, 1.2, 1.3, .3), .4, .08)
    spring(p, (0, -1.3, -2.4), (0, 1.9, -6.9), .55, 8, .14, "Secondary")
    # the middle post behind the coil
    p.slab("Primary", frame((-1.5, -2.0, -3.0), X, Y), box(0, 0, 3.0, 1.8, .4), 8.2, .25)
    for z in (-2.3, -.9, 4.3):
        p.slab("Hardware", frame((-1.75, -2.15, z), X, Y), box(0, 0, 3.5, 2.1, .4), .45, .1)
        for x in (-1.45, 1.45): p.bolt(frame((x, -.02, z + .22), X, Z) if False else frame((x, -.05, z + .22), (-1, 0, 0), Z), 0, 0, 0, .18)
    for k in range(5): p.slab("Hardware", frame((-1.0, -2.1, .2 + k * .55), X, Z), box(0, 0, 2.0, .25, .08), .22, .04)
    # the detector coil: a ring housing with its copper winding showing in four windows, a scanner face inside
    K = Vector((0, 3.0, 1.45)); T = Matrix.Translation(K) @ Matrix.Rotation(math.radians(-10), 4, "X")
    tube(p, "Primary", [(-.6, 2.55), (-.6, 3.5), (-.3, 3.8), (.25, 3.8), (.55, 3.55), (.55, 3.3), (.2, 3.2), (.2, 2.9), (.6, 2.8), (.6, 2.55)], 56, T)
    hoop(p, "Hardware", -1.1, -.55, 2.3, 3.6, .15, 48, T)
    def rp(a, r, y): return T @ Vector((math.cos(a) * r, y, math.sin(a) * r))
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        pipe(p, "Copper", [rp(a - .42 + .84 * i / 90, 3.25 + .5 * math.cos(i * 1.4), .12 + .5 * math.sin(i * 1.4)) for i in range(91)], .09, 5, 1)
        for e in (-.45, .45): p.bent("Secondary", [rp(a + e, 3.0, .66), rp(a + e, 3.93, .5), rp(a + e, 3.93, -.55), rp(a + e, 3.0, -.7)], [.55] * 4, .22, (-math.sin(a + e), 0, math.cos(a + e))); spun(p, "Detail", rp(a + e, 3.4, .72), rp(a + e, 3.4, .95), [(0, .18), (.6, .18), (1, .1)], 6)
    for k in range(4):
        a = TAU * k / 4; pipe(p, "Hardware", [rp(a, .6, .42), rp(a, 2.65, .45)], .12, 6, 1); spun(p, "Secondary", rp(a, 3.65, -.1), rp(a, 4.15, -.1), [(0, .42), (.5, .42), (1, .26)], 10)
    for i in range(32): a = TAU * (i + .5) / 32; spun(p, "Detail", rp(a, 2.72, .55), rp(a, 2.72, .72), [(0, .11), (1, .07)], 6)
    s_ = b.node("scan")
    for i in range(32):
        for r0, r1 in ((.05, 1.35), (1.35, 2.62)):
            a, c = TAU * i / 32, TAU * (i + 1) / 32
            q_ = [(math.cos(a) * r0, math.sin(a) * r0), (math.cos(a) * r1, math.sin(a) * r1), (math.cos(c) * r1, math.sin(c) * r1), (math.cos(c) * r0, math.sin(c) * r0)]
            s_.loft("Glow", FLAT, [[tuple(T @ Vector((x, y, z))) for x, z in q_] for y in (-.15, .05)])
    spun(p, "Hardware", T @ Vector((0, -.6, 0)), T @ Vector((0, -.2, 0)), [(0, 2.7), (1, 2.7)], 40)
    spun(p, "Primary", T @ Vector((0, 0, 0)), T @ Vector((0, .85, 0)), [(0, .75), (.5, .72), (.55, .55), (.85, .4), (1, .25)], 20); boltring(p, T @ Vector((0, .42, 0)), X, Z, .55, 6, .1)
    b.spots["coil"] = list(K)
    for r_ in (1.25, 1.95): hoop(p, "Hardware", .1, .42, r_ - .09, r_ + .09, .04, 40, T)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8; pipe(p, "Detail", [rp(a, 1.25, .28), rp(a, 2.65, .28)], .055, 5, 1); spun(p, "Secondary", rp(a, 1.95, .15), rp(a, 1.95, .55), [(0, .19), (.6, .19), (1, .1)], 8)
    # the electronics box on top of the post: fins, a lamp pair, a whip antenna
    p.slab("Secondary", frame((-2.1, -2.2, 5.2), X, Y), box(0, 0, 4.2, 2.6, .5), 1.6, .25)
    for i in range(7): p.slab("Hardware", frame((-1.8 + i * .55, -1.9, 6.75), X, Y), box(0, 0, .22, 1.9, .05), .45, .04)
    q_ = b.node("lamps")
    for x in (-1.25, 1.25): spun(p, "Hardware", (x, .2, 5.95), (x, .9, 5.95), [(0, .5), (.7, .62), (1, .55)], 16); spun(q_, "Glow", (x, .8, 5.95), (x, 1.02, 5.95), [(0, .42), (.6, .32), (1, .1)], 14)
    gauge(p, frame((0, .42, 5.95), (-1, 0, 0), Z), .5)
    for x in (-1.9, 1.9):
        for z in (5.45, 6.55): p.bolt(frame((x, .42, z), (-1, 0, 0), Z), 0, 0, 0, .15)
    spun(p, "Hardware", (-2.3, -1.6, 5.4), (-2.3, -1.6, 6.4), [(0, .4), (1, .3)], 10); spring(p, (-2.3, -1.6, 6.3), (-2.3, -1.6, 7.2), .22, 5, .07, "Detail", None); pipe(p, "Detail", [(-2.3, -1.6, 7.1), (-2.45, -1.7, 8.2)], .07, 5, 1)
    braid(p, [(2.0, -1.2, 6.0), (2.9, -.4, 5.2), (2.7, .9, 4.2), (2.4, 2.0, 4.0)], .22, "Red", "Hardware")
    # the lane marker magazine on the right shoulder: four folded flags on stakes in a clamped bin
    p.slab("Primary", frame((6.0, -2.7, 4.6), X, Y), box(0, 0, 3.8, 1.7, .3), 1.5, .15)
    for z in (4.75, 5.65): p.slab("Hardware", frame((5.85, -2.85, z), X, Y), box(0, 0, 4.1, 2.0, .3), .25, .06)
    for i in range(3):
        x = 6.5 + i * 1.15; top = Vector((x, -1.85, 8.0 - .25 * i)); pipe(p, "Detail", [(x, -1.85, 5.8), top], .09, 6, 1); spun(p, "Secondary", top, top + Vector((0, 0, .22)), [(0, .17), (1, .05)], 8)
        q = b.node(f"flag{i}", top - Vector((0, 0, .1))); q.loft("Red" if i != 1 else "Ivory", FLAT, [[(0, d, 0), (1.05, d, -.42), (.95, d, -.55), (0, d, -.95)] for d in (-.05, .05)])
        spun(q, "Hardware", (0, 0, -1.0), (0, 0, .05), [(0, .13), (1, .13)], 8)
    for x in (6.4, 9.4): pipe(p, "Hardware", [(x, -1.6, 4.8), (x, -.9, 2.8)], .22, 6, 1)
    for x in (-9.3, -7.3): pipe(p, "Hardware", [(x, -1.1, 4.7), (x, -.6, 2.8)], .22, 6, 1)
    # the left shoulder: a fuel can in its rack, strapped
    p.slab("Accent", frame((-9.6, -2.6, 4.4), X, Z), box(0, 0, 2.6, 3.0, .5), 1.2, .2) if False else p.slab("Accent", frame((-9.6, -1.6, 4.4), X, Z), box(0, 0, 2.6, 3.0, .5), 1.1, .2)
    pipe(p, "Hardware", [(-9.2, -2.15, 7.35), (-9.2, -2.15, 7.9), (-7.9, -2.15, 7.9), (-7.9, -2.15, 7.35)], .14, 6, 1); spun(p, "Red", (-7.5, -2.15, 7.3), (-7.5, -2.15, 7.85), [(0, .3), (1, .26)], 10)
    for x in (-9.0, -7.6): p.slab("Hardware", frame((x, -1.5, 4.3), X, Z), box(0, 0, .35, 3.2, .1), .2, .05)
    for d in (((-9.3, 4.8), (-7.3, 7.0)), ((-7.3, 4.8), (-9.3, 7.0))): pipe(p, "Primary", [(d[0][0], -1.5, d[0][1]), (d[1][0], -1.5, d[1][1])], .14, 6, 1)
    # chains from the blade ends to the skid, and tow shackles
    for s in (1, -1):
        y = 1.25 - 9.4 * math.tan(A); link(p, (s * 11.55, y + .3, -1.9), (s * 7.4, y + 3.4, -4.6), 9, .3, .1, "Hardware", 1.0); link(p, (s * 1.9, 2.4, -1.9), (s * 1.5, 3.6, -6.9), 9, .28, .1, "Hardware", .2)
    # dress: a bolted cutting edge along the moldboard, ribs on its back, wear plates on the skid
    for s in (1, -1):
        D = Vector((s * math.cos(A), -math.sin(A), 0)); N = Vector((s * math.sin(A), math.cos(A), 0)); P = lambda u, n, z: Vector((s * 2.0, 1.25, 0)) + D * u + N * n + Vector((0, 0, z))
        pipe(p, "Detail", [P(.1, .62, -1.05), P(9.7, .62, -1.05)], .17, 6, 1)
        for u in (2.3, 5.4, 8.1):
            pipe(p, "Accent", [P(u, -.75, -1.0), P(u, -.55, 1.2), P(u, -.6, 2.8)], .3, 6, 2)
            for z in (.0, 1.3, 2.4): p.rivet(frame(P(u, -1.0, z), D * s, Z), 0, 0, 0, .16)
        bead(p, [P(.3, -.75, 1.9), P(4.6, -.75, 1.95), P(9.4, -.7, 1.9)], .13, "Hardware", 2)
    for x in (-1.0, 0, 1.0):
        p.bent("Hardware", [(x, .4, -7.42), (x, 2.6, -7.42), (x, 3.8, -6.9)], [.34] * 3, .2, X)
        for y in (.8, 1.7, 2.5): p.rivet(frame((x, y, -7.32), X, Y), 0, 0, 0, .14)
    # the back frame that joins the mech
    for x in (-5.0, 5.0): p.slab("Hardware", frame((x - .8, -3.45, -5.0), X, Z), box(0, 0, 1.6, 10.2, .4), .55, .16)
    for z in (-4.4, -.9, 3.0): p.slab("Hardware", frame((-9.4, -3.35, z), X, Z), box(0, 0, 18.8, .85, .25), .5, .12)
    for x in (-5.0, 5.0):
        for z in (-3.95, -.45, 3.45): p.bolt(frame((x, -4.0, z), X, Z), 0, 0, 0, .34)
    for x in range(-8, 9, 2):
        for z in (-3.95, 3.45): p.rivet(frame((x + .5, -3.9, z), X, Z), 0, 0, 0, .13)
    for x in (-1.0, 1.0): pipe(p, "Secondary", [(x * 4.4, -3.5, -4.4), (x * 1.0, -2.1, 1.0)], .38, 8, 1)
    pipe(p, "Detail", [(-3.4, -3.7, 1.0), (3.2, -3.7, 1.5)], .17, 8, 1); p.slab("Detail", frame((3.0, -3.55, 1.0), X, Z), [(0, 0), (1.3, .15), (1.4, 1.15), (0, .95)], .25, .05)
    b.shine = dict(Primary=(.35, .42), Secondary=(.3, .45), Accent=(.35, .4), Detail=(.85, .34), Red=(.3, .38), Copper=(.95, .3), Hardware=(.6, .45), Ivory=(.05, .5))
    chips(p, 60, 3, "Primary", .7); chips(p, 45, 8, "Secondary", .7)


    return b
