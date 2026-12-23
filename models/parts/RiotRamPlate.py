"""RiotRamPlate, "CrowdBreaker". Riot ram plate "Crowd Breaker": the wedge of a police water cannon truck. A steel keel, two swept wings of clear shield over steel mesh, two monitors on the deck, a pump and a pressure drum behind. +y front"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#17244a", Secondary="#b4bccb", Accent="#2a62c8", Hardware="#15161a", Detail="#8e97a4", Red="#c4161c", Copper="#b8773c", Gold="#d8a838", Ivory="#eadfc4")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def beacons(point, _facing):
    """The upper light bars are police blue and the lower ones red."""
    if point.z > 0:
        return (0.06, 0.16, 0.85)
    return (0.85, 0.04, 0.07)


SHADES = {"Glow": beacons}


def build():
    b = Remake("RiotRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(5); A = math.radians(23); L = 10.35
    def W(s): # the plane of one wing: x runs out along it, y is up, z is out of its front
        m = Matrix(((s * math.cos(A), 0, s * math.sin(A), s * 1.75), (-math.sin(A), 0, math.cos(A), 1.25), (0, 1, 0, 0), (0, 0, 0, 1))); return m
    def S(M, x0, y0, x1, y1, z0, z1, ch, cut=.12, c=.08, q=None): (q or p).slab(ch, M @ Matrix.Translation((0, 0, z0)), box(x0, y0, x1, y1, cut), z1 - z0, c)
    bars = {}
    TOP = lambda x: 6.0 - 2.3 * x / L
    BOT = lambda x: -4.75 + .35 * x / L
    def Q(M, pts, z0, z1, ch, c=.1, q=None): (q or p).slab(ch, M @ Matrix.Translation((0, 0, z0)), pts, z1 - z0, c)
    def strip(M, x0, x1, fy, h, z0, z1, ch, c=.1): Q(M, [(x0, fy(x0)), (x1, fy(x1)), (x1, fy(x1) + h), (x0, fy(x0) + h)], z0, z1, ch, c)
    for s in (1, -1):
        M = W(s); P = lambda x, y, z: M @ Vector((x, y, z))
        # rails top and bottom: dark blue box girders with a white spine, a few red reflectors
        for fy in (lambda x: TOP(x) - 1.3, BOT):
            strip(M, 0, L, fy, 1.3, -1.0, .75, "Primary", .18); strip(M, .5, L - .5, lambda x: fy(x) + .42, .46, .7, .98, "Secondary", .08)
            for i in range(4): x = 1.35 + i * 2.55; y = fy(x) + .65; S(M, x - .62, y - .46, x + .62, y + .46, .86, 1.05, "Detail", .18, .06); S(M, x - .42, y - .28, x + .42, y + .28, 1.0, 1.2, "Red", .1, .05); p.rivet(M, x - .52, y, 1.05, .08); p.rivet(M, x + .52, y, 1.05, .08); p.bolt(M, x + 1.25, fy(x + 1.25) + .65, .98, .2)
        # posts: at the inner end, in the middle and outside
        for x0, x1, z1 in ((0, .75, .75), (4.95, 5.85, 1.1), (L - .85, L + .15, 1.05)):
            y0, y1 = BOT(x0) + 1.1, TOP(x1) - 1.1; S(M, x0, y0, x1, y1, -.9, z1, "Primary", .18, .14); S(M, x0 + .28, y0 + .5, x1 - .28, y1 - .5, z1 - .05, z1 + .16, "Detail", .08, .05)
            for k in range(5): p.bolt(M, (x0 + x1) / 2, y0 + .8 + k * (y1 - y0 - 1.6) / 4, z1 + .16, .17)
        # the clear shield: thick panes in two fields, held by steel clamps
        for x0, x1 in ((.7, 5.02), (5.78, L - .8)):
            for x in (x0 + .25, x1 - .25):
                for y in (BOT(x) + 2.5, TOP(x) - 2.5): S(M, x - .42, y - .55, x + .42, y + .55, .55, .98, "Detail", .16, .08); p.bolt(M, x, y, .98, .22)
        # mesh of steel wire right behind the glass
        for d in (1, -1):
            for i in range(-12, 24):
                c = i * 1.15 - 2; xs = [.6 + k * (L - 1.3) / 40 for k in range(41)]
                ok = [x for x in xs if BOT(x) + 1.3 < -3.7 + (x - c) * d < TOP(x) - 1.3]
                if len(ok) > 1: pipe(p, "Hardware", [P(x, -3.7 + (x - c) * d, .12 + d * .03) for x in (ok[0], ok[-1])], .065, 4, 1)
        # light bars behind the mesh: two red-framed boxes, each with five lenses in a mirrored cup
        for j, (yc, kind) in enumerate(((1.65, "blue"), (-1.95, "red"))):
            S(M, .9, yc - 1.2, L - 1.05, yc + 1.2, -1.55, -.75, "Hardware", .35, .2); S(M, .8, yc + 1.15, L - .95, yc + 1.5, -1.5, -.05, "Red" if kind == "red" else "Accent", .08, .08); S(M, .8, yc - 1.5, L - .95, yc - 1.15, -1.5, -.05, "Red" if kind == "red" else "Accent", .08, .08)
            q = b.node(f"{kind}{'R' if s > 0 else 'L'}")
            for i in range(5):
                x = 1.8 + i * 1.64; a, c = P(x, yc, -.8), P(x, yc, -.3)
                spun(p, "Detail", a, c, [(0, .62), (.4, .9), (1, .98), (1, .84), (.45, .68)], 16); spun(q, "Glow", a, P(x, yc, -.1), [(0, .72), (.55, .66), (.85, .46), (1, .18)], 14)
                for k in range(3): pipe(p, "Hardware", [P(x - .8 + .8 * k, yc - .95, -.12), P(x - .8 + .8 * k, yc, .0), P(x - .8 + .8 * k, yc + .95, -.12)], .06, 4, 3) if (i + k) % 2 == 0 else None
        # the belt between the two bars: armor with vent slats and a label
        S(M, .75, -.75, 4.95, .45, -.7, .5, "Primary", .3, .12); S(M, 5.85, -.75, L - .85, .45, -.7, .5, "Primary", .3, .12)
        for i in range(7): S(M, 1.35 + i * .46, -.6, 1.62 + i * .46, .3, .48, .68, "Hardware", .04, .02)
        stripes(p, M @ Matrix.Translation((7.85, -.15, .5)), 3.3, 1.0, 6, "Secondary", "Red"); label(p, M @ Matrix.Translation((5.4, -.15, 1.26)), .62, 1.1, "Gold", 4, 3)
        S(M, L + .1, BOT(L) - .1, L + .75, TOP(L) - .1, -.9, .55, "Hardware", .2, .2)
        for k in range(5): y = BOT(L) + .5 + k * 1.75; S(M, L + .18, y, L + .68, y + 1.05, .5, .8, "Detail" if k % 2 else "Red", .1, .06)
        strip(M, .1, L, lambda x: TOP(x) - .05, .42, -1.35, .95, "Secondary", .12)
        for i in range(6): x = 1.0 + i * 1.7; p.bolt(M @ Matrix.Translation((x, TOP(x) + .37, .35)) @ Matrix.Rotation(-math.pi / 2, 4, "X"), 0, 0, 0, .18)
        # the plow blade: a curled steel moldboard under the wing, swept back, with bolted cutting shoes and warning paint
        B = math.radians(19); D = Vector((s * math.cos(B), -math.sin(B), 0)); N = Vector((s * math.sin(B), math.cos(B), 0)); O = Vector((0, 4.45, 0)); Pl = lambda u, n, z: O + D * u + N * n + Vector((0, 0, z))
        sec = [(0, -7.55), (.15, -7.2), (-.35, -6.35), (-.3, -5.6), (.15, -5.05), (-.1, -4.8), (-.75, -5.0), (-1.25, -5.6), (-1.3, -7.4), (-.7, -7.7)]
        p.loft("Detail", FLAT, [[Pl(u, n, z) for n, z in sec] for u in (.6, 11.7)])
        for i in range(6):
            u = .9 + i * 1.8; p.loft("Hardware", FLAT, [[Pl(v, n, z) for n, z in ((.05, -8.0), (.45, -7.85), (.4, -7.3), (-.1, -7.2), (-.7, -7.5), (-.6, -8.0))] for v in (u, u + 1.62)])
            for v in (u + .4, u + 1.2): p.bolt(frame(Pl(v, .42, -7.55), D if s < 0 else -D, Z), 0, 0, 0, .2)
            p.loft("Secondary" if i % 2 == 0 else "Red", FLAT, [[Pl(v + dz * .7, n, z) for n, z, dz in ((-.3, -6.55, 0), (-.18, -6.55, 0), (-.13, -5.55, 1), (-.25, -5.55, 1))] for v in (u + .1, u + 1.0)])
        for i in range(12): p.rivet(frame(Pl(1.0 + i * .95, .14, -5.0), D if s < 0 else -D, Z), 0, 0, 0, .12)
        p.loft("Primary", FLAT, [[Pl(u, n, z) for n, z in ((-1.6, -7.9), (.55, -8.0), (.45, -4.7), (-1.6, -4.5))] for u in (11.55, 12.15)])
        for z in (-7.2, -5.3): p.bolt(frame(Pl(12.15, -.4, z), N * -s, Z), 0, 0, 0, .28)
        for u in (3.0, 8.4): pipe(p, "Hardware", [Pl(u, -1.2, -6.0), P(u * .95, -4.0, -1.6)], .38, 8, 1); spun(p, "Red", Pl(u, -1.45, -6.0), Pl(u, -.95, -6.0), [(0, .6), (1, .6)], 10)
        # behind the wing: a ladder frame with cross braces
        for y in (-3.8, -.2, 3.0): pipe(p, "Hardware", [P(.4, y, -1.25), P(L - .2, y, -1.25)], .38, 8, 1)
        for x0, x1 in ((.6, 5.3), (5.3, L - .4)):
            for y0, y1 in ((-3.7, -.3), (-.1, 2.9)): pipe(p, "Primary", [P(x0, y0, -1.45), P(x1, y1, -1.45)], .22, 6, 1); pipe(p, "Primary", [P(x0, y1, -1.45), P(x1, y0, -1.45)], .22, 6, 1); S(M, (x0 + x1) / 2 - .5, (y0 + y1) / 2 - .5, (x0 + x1) / 2 + .5, (y0 + y1) / 2 + .5, -1.7, -1.2, "Detail", .2, .08); p.bolt(M @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, -1.7)) @ Matrix.Rotation(math.pi, 4, "X"), 0, 0, 0, .25)
        for x in (.45, 5.4, L - .35): pipe(p, "Hardware", [P(x, BOT(x) + .5, -1.2), P(x, TOP(x) - .5, -1.2)], .34, 8, 1)
        # the monitor: a turntable, a yoke, an elbow of thick pipe and a tapered nozzle that sweeps
        at = Vector((s * 5.7, -.6, 5.2))
        spun(p, "Hardware", at + Vector((0, 0, .1)), at + Vector((0, 0, .6)), [(0, 1.5), (.7, 1.5), (1, 1.3)], 28); spun(p, "Red", at + Vector((0, 0, .5)), at + Vector((0, 0, .95)), [(0, 1.0), (.3, 1.15), (.8, 1.1), (1, .85)], 24); boltring(p, at + Vector((0, 0, .6)), X, Y, 1.28, 10, .13)
        n = b.node(f"noz{'R' if s > 0 else 'L'}", at + Vector((0, 0, 1.55)))
        for e in (-1, 1): n.slab("Primary", frame((e * .82 - .14, -.55, -.75), Y, Z), box(0, 0, 1.1, 1.35, .35), .28, .07); spun(n, "Detail", (e * .9, 0, 0), (e * 1.2, 0, 0), [(0, .34), (.7, .34), (1, .22)], 8)
        spun(n, "Secondary", (-.72, 0, 0), (.72, 0, 0), [(0, .5), (.15, .72), (.85, .72), (1, .5)], 20)
        spun(n, "Secondary", (0, -.2, 0), (0, 1.9, -.14), [(0, .66), (.1, .72), (.8, .6), (1, .55)], 24); hoop(n, "Hardware", .7, 1.05, .5, .86, .08, 24); hoop(n, "Red", 1.6, 1.95, .4, .78, .08, 24, Matrix.Translation((0, 0, -.12)))
        spun(n, "Detail", (0, 1.85, -.14), (0, 3.35, -.3), [(0, .55), (.6, .42), (.62, .5), (.8, .48), (.82, .36), (1, .33)], 24); spun(n, "Copper", (0, 3.25, -.29), (0, 3.95, -.36), [(0, .36), (.1, .58), (.8, .56), (1, .42), (1, .25), (.6, .22)], 24)
        for i in range(8): a = TAU * i / 8; n.slab("Hardware", frame((math.cos(a) * .55, 3.35, -.3 + math.sin(a) * .55), Y, (-math.sin(a), 0, math.cos(a))), box(0, -.09, .55, .09, .03), .12, .02)
        pipe(n, "Hardware", [(0, -.5, .5), (0, .1, 1.0), (0, 1.2, .72)], .1, 6, 4); n.ball("Red", (0, -.5, .55), .2, 10)
        b.spots[f"tip{'R' if s > 0 else 'L'}"] = [at.x, at.y + 3.95, at.z + 1.55 - .36]
        # hose from the drum behind up to the monitor
        braid(p, [(s * 2.6, -2.5, 3.0), (s * 4.6, -2.9, 5.0), (s * 6.4, -2.0, 6.7), (s * 6.0, -.6, 7.1), (s * 6.0, .1, 7.15)], .34, "Red", "Hardware")
        # push arms to the mech, with hydraulic cylinders
        for z in (-4.6, 2.6):
            p.piston((s * 8.0, -3.4, z), (s * 8.3, -1.35, z), .62, .4); spun(p, "Primary", (s * 8.0, -3.95, z), (s * 8.0, -3.1, z), [(0, 1.05), (.7, 1.05), (1, .8)], 18); boltring(p, (s * 8.0, -3.1, z), X, Z, .82, 6, .15)
        pipe(p, "Secondary", [(s * 3.8, -3.6, -5.2), (s * 9.0, -2.0, -1.0)], .3, 8, 1)
    # the keel: a wedge from top to bottom. Dark core, blue cheeks with white chevrons, a nose of bolted steel shoes
    N = lambda z: 5.0 - 2.0 * max(0, min(1, (z + 4.5) / 10.5))
    def vee(q, ch, z0, z1, hw, y0, y1, nose=.3, c=.15):
        ring_ = lambda z, k: [(-hw + k, y0, z), (-hw + k, y1 - k + N(z) - 5.0, z), (-nose + k * .3, N(z) - .3 - k, z), (nose - k * .3, N(z) - .3 - k, z), (hw - k, y1 - k + N(z) - 5.0, z), (hw - k, y0, z)]
        q.loft(ch, FLAT, [ring_(z0, c), ring_(z0 + c, 0), ring_(z1 - c, 0), ring_(z1, c)])
    vee(p, "Hardware", -7.6, 6.3, 1.9, -1.6, 2.9, .3)
    for z0, z1 in ((-7.1, -4.0), (-3.6, -.5), (-.1, 3.0), (3.4, 6.0)): vee(p, "Primary", z0, z1, 2.4, -.2, 2.95, .45)
    for s in (1, -1):
        a, c = Vector((s * 2.4, 2.95, 0)), Vector((s * .45, 4.7, 0)); u = (c - a).normalized(); nr = Vector((s * abs(u.y), abs(u.x), 0)).normalized(); Y_ = lambda z: Vector((0, N(z) - 5.0, z))
        for z0 in (-3.2, .1, 3.3):
            z1 = z0 + 1.2; q0, q1 = a + u * .25 + Y_(z0) + nr * .06, a.lerp(c, .85) + Y_(z1) + nr * .06; p.bent("Secondary", [q0, q1], [.85, .85], .18, Z)
            for q_ in (q0.lerp(q1, .13), q0.lerp(q1, .87)): spun(p, "Hardware", q_, q_ + nr * .24, [(0, .2), (.6, .2), (1, .1)], 8)
        for k in range(10): z = -6.8 + k * 1.33; o = a.lerp(c, .1) + Y_(z) + nr * .04; spun(p, "Detail", o, o + nr * .2, [(0, .18), (.7, .16), (1, .05)], 8)
    for k in range(7):
        z = -7.5 + k * 1.95; p.loft("Detail", FLAT, [[(-.85, N(zz) - .75, zz), (-.22, N(zz) - d, zz), (.22, N(zz) - d, zz), (.85, N(zz) - .75, zz), (0, N(zz) - 1.1, zz)] for zz, d in ((z, .18), (z + .14, 0), (z + 1.6, 0), (z + 1.74, .18))])
        for e in (-1, 1): o = Vector((e * .55, N(z + .87) - .35, z + .87)); n_ = Vector((e * .5, .72, 0)).normalized(); spun(p, "Detail", o - n_ * .05, o + n_ * .22, [(0, .17), (.6, .15), (1, .05)], 8)
    for s in (1, -1):
        pts = [Vector((s * 2.45, 1.7, -3.0)), Vector((s * 3.0, 2.25, -2.6)), Vector((s * 3.0, 2.25, 4.2)), Vector((s * 2.45, 1.7, 4.6))]; pipe(p, "Detail", pts, .18, 8, 2)
        u = Vector((s * math.cos(math.radians(19)), -math.sin(math.radians(19)), 0)); n = Vector((s * math.sin(math.radians(19)), math.cos(math.radians(19)), 0))
        for k in (2.0, 9.6):
            o = Vector((0, 4.45, -5.45)) + u * k + n * .05; spun(p, "Hardware", o - n * .2, o + n * .25, [(0, .42), (1, .36)], 12); pipe(p, "Red", [o + n * .2 + Vector((0, 0, .1)) + u * .3, o + n * .45 + u * .42 - Vector((0, 0, .3)), o + n * .4 - Vector((0, 0, .75)), o + n * .45 - u * .42 - Vector((0, 0, .3)), o + n * .2 + Vector((0, 0, .1)) - u * .3], .13, 8, 3)
    # keel crown: a siren drum under the deck, and a foot below
    p.slab("Secondary", frame((0, 0, 6.3), X, Y), [(-2.7, -2.4), (2.7, -2.4), (2.7, 1.0), (.7, 3.0), (-.7, 3.0), (-2.7, 1.0)], .5, .14)
    for i in range(5): hoop(p, "Detail" if i % 2 else "Hardware", 1.4 + i * .28, 1.66 + i * .28, .2, .55 + i * .14, .06, 20, Matrix.Translation((0, 0, 7.3)))
    spun(p, "Red", (0, -.3, 7.3), (0, 1.45, 7.3), [(0, .5), (.15, .72), (.85, .72), (1, .5)], 16); p.slab("Hardware", frame((-.5, -.2, 6.6), X, Y), box(0, 0, 1, 1.5, .2), .4, .1)
    p.slab("Hardware", frame((0, 0, -8.0), X, Y), [(-2.5, -1.0), (2.5, -1.0), (2.5, 2.0), (.5, 4.5), (-.5, 4.5), (-2.5, 2.0)], .55, .15)
    # the pressure drum behind the keel, strapped down, with end caps, a gauge and a pump
    spun(p, "Secondary", (-4.4, -2.5, 1.6), (4.4, -2.5, 1.6), [(0, .8), (.04, 1.35), (.09, 1.55), (.91, 1.55), (.96, 1.35), (1, .8)], 36)
    for x in (-3.3, -1.1, 1.1, 3.3):
        spun(p, "Hardware", (x - .22, -2.5, 1.6), (x + .22, -2.5, 1.6), [(0, 1.62), (.2, 1.72), (.8, 1.72), (1, 1.62)], 36)
        for a in (2.2, 3.14, 4.1): p.rivet(frame((x, -2.5 + math.cos(a) * 1.72, 1.6 + math.sin(a) * 1.72), X, Vector((0, -math.sin(a), math.cos(a)))), 0, 0, 0, .14)
    for x, s in ((-4.4, -1), (4.4, 1)): spun(p, "Red", (x, -2.5, 1.6), (x + s * .4, -2.5, 1.6), [(0, .75), (.6, .75), (1, .4)], 12); boltring(p, (x + s * .1, -2.5, 1.6), Y, Z, 1.05, 8, .14)
    gauge(p, frame((0, -4.0, 2.2), X, Z), .75)
    p.slab("Primary", frame((-2.2, -2.0, -4.6), X, Z), box(0, 0, 4.4, 3.6, .6), 1.6, .2)
    for i in range(6): p.slab("Hardware", frame((-1.6 + i * .6, -3.55, -4.2), X, Z), box(0, 0, .25, 2.2, .08), .25, .04)
    spun(p, "Detail", (-3.4, -2.6, -2.8), (-2.2, -2.6, -2.8), [(0, .7), (.3, 1.0), (.7, 1.0), (1, .9)], 20); spun(p, "Copper", (2.2, -2.6, -2.8), (3.6, -2.6, -2.8), [(0, .9), (.6, .9), (1, .5)], 20)
    for x in (-1.3, 1.3): braid(p, [(x, -2.9, -1.1), (x * 1.6, -3.4, -.4), (x * 1.3, -2.8, .4)], .3, "Red", "Hardware")
    # the back plate that joins the mech
    for x in (-3.4, 3.4): p.slab("Hardware", frame((x - .7, -3.45, -6.4), X, Z), box(0, 0, 1.4, 11.4, .4), .55, .16)
    for z in (-5.9, -.5, 3.9): p.slab("Hardware", frame((-4.1, -3.4, z), X, Z), box(0, 0, 8.2, .9, .25), .5, .12)
    for x in (-3.4, 3.4):
        for z in (-5.4, -.05, 4.35): p.bolt(frame((x, -4.0, z), X, Z), 0, 0, 0, .3); 
    for x in (-1.7, 1.7):
        for z in (-5.5, 4.3): pipe(p, "Secondary", [(x * 2, -3.6, z), (x * .5, -1.0, z * .8)], .34, 8, 1)
    b.shine = dict(Primary=(.4, .34), Secondary=(.35, .36), Accent=(.45, .3), Detail=(.85, .44), Red=(.35, .32), Copper=(.95, .3), Gold=(.95, .24), Hardware=(.6, .45))
    chips(p, 30, 4, "Primary", .7); chips(p, 30, 9, "Secondary", .6)


    return b
