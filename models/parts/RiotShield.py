"""RiotShield, "RiotScreen". Riot shield, "Riot Screen". Six worn police shields stand around a projector drum like the blades of a camera shutter"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#22386e", Secondary="#e6e3da", Accent="#f2b61c", Hardware="#141416", Detail="#b9bfc6", Copper="#c9763a", Red="#c8352c", Ivory="#e9e6da")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#a8dcff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def panes(point, _facing):
    """The clear polycarbonate can't be clear in the game, so it shows deep blue with the lamp's hexagons thrown on it, brightest in
    the middle of its height. The lit edge strips, the lenses and the lamp stay pale."""
    r = math.hypot(point.x, point.y)
    if r < 3.6 or point.z > 5.9 and r < 3.8:
        return (1.0, 1.0, 1.0)
    # The lamp's light is strongest in the middle of each pane's height.
    a = math.atan2(point.y, point.x)
    spot = math.exp(-(((point.z - 0.2) / 3.6) ** 2)) * (0.75 + 0.25 * noise.noise(point * 0.6))
    return (0.09 + 0.09 * spot, 0.09 + 0.1 * spot, 0.14 + 0.16 * spot)


SHADES = {"Glow": panes}


def build():
    b = Remake("RiotShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    zt = lambda q, ch, prof, n=48: q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); Zv = Vector((0, 0, 1))
    W, RC, YAW, R0 = 2.65, 5.6, .55, 5.2
    def S(i):
        a = TAU * i / 6 + .12; e, t = P2(a, 1), P2(a + math.pi / 2, 1); n1 = e * math.cos(YAW) - t * math.sin(YAW); t1 = t * math.cos(YAW) + e * math.sin(YAW); c = e * R0
        def M(u, v, w=0): th = u / RC; lean = .5 * max(0, v - 3.0) ** 2 / 12 - .5 * max(0, -3.5 - v) ** 2 / 4; return c + t1 * (math.sin(th) * RC) + n1 * (w - (1 - math.cos(th)) * RC + lean) + Zv * v
        def N(u): th = u / RC; return n1 * math.cos(th) + t1 * math.sin(th)
        def T(u): th = u / RC; return t1 * math.cos(th) - n1 * math.sin(th)
        return M, N, T
    TOP = lambda u: 6.85 - 2.5 * abs(u / W) ** 3; BOT = lambda u: -5.6 + 1.9 * abs(u / W) ** 3
    def plate(q, ch, M, u0, u1, v0, v1, w0, w1, n=10, nv=6):
        f0 = v0 if callable(v0) else (lambda u: v0); f1 = v1 if callable(v1) else (lambda u: v1); rings = []
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n; a, c = f0(u), f1(u); vs = [a + (c - a) * j / nv for j in range(nv + 1)]
            rings.append([tuple(M(u, v, w0)) for v in vs] + [tuple(M(u, v, w1)) for v in reversed(vs)])
        q.loft(ch, FLAT, rings)
    dice = random.Random(4)
    for i in range(6):
        M, N, T = S(i)
        f = lambda u, v, w=0: face(M(u, v, w), T(u), Zv, N(u))
        # the clear polycarbonate with the throw of the projector on it
        g = b.node(f"glass{i}", (0, 0, 0), None, 0); plate(g, "Glow", M, -W + .2, W - .2, lambda u: BOT(u) + .2, lambda u: TOP(u) - .2, -.07, .07, 12, 18)
        # the throw of the projector: a net of hexagons on the pane, between the bands
        seen = set()
        for row in range(-6, 8):
            for col in range(-3, 4):
                cu, cv = (col + .5 * (row % 2)) * 1.5, row * 1.3
                pts = [(cu + .866 * math.sin(TAU * j / 6), cv + .866 * math.cos(TAU * j / 6)) for j in range(7)]
                for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
                    key = tuple(sorted(((round(u0, 1), round(v0, 1)), (round(u1, 1), round(v1, 1)))))
                    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
                    if key in seen or abs(um) > W - .7 or not (-3.0 < vm < 3.0) or -1.9 < vm < -.4: continue
                    seen.add(key); pipe(p, "Ivory", [M(u0, v0, .11), M(u1, v1, .11)], .05, 4, 1)
        # the rim: a rolled rubber edge with a row of grommets, and a thin steel strip inside it
        out = [M(-W + W * 2 * k / 18, TOP(-W + W * 2 * k / 18)) for k in range(19)] + [M(W, v) for v in (3.4, 1, -1.5, -3)] + [M(W - W * 2 * k / 18, BOT(W - W * 2 * k / 18)) for k in range(19)] + [M(-W, v) for v in (-3, -1.5, 1, 3.4)]
        pipe(p, "Hardware", out + out[:2], .26, 8, 2)
        lamp = b.node(f"edge{i}", (0, 0, 0), None, 0); pipe(lamp, "Glow", [M(W - .42, v, .16) for v in (-4.0, -2, 0, 2, 4.9)], .11, 6, 3)
        for v in (-4.4, -3.3, -2.2, -1.1, 0, 1.1, 2.2, 3.3, 4.4): p.rivet(f(-W + .05, v, .24), 0, 0, 0, .15); p.rivet(f(W - .05, v, .24), 0, 0, 0, .15)
        # armor bands: a painted brow with a white name strip, a waist band, a shin plate
        plate(p, "Primary", M, -W + .15, W - .15, 3.5, lambda u: TOP(u) - .18, .04, .34); plate(p, "Hardware", M, -W + .3, W - .3, 3.3, 3.55, .02, .42)
        plate(p, "Secondary", M, -1.9, 1.9, 4.12, 5.18, .32, .46)
        for k, (x, wd) in enumerate(((-1.5, .45), (-.9, .45), (-.32, .18), (.12, .45), (.72, .45), (1.32, .4))): plate(p, "Hardware", M, x - wd / 2 + .08, x + wd / 2 + .08, 4.32, 4.98 if k != 3 else 4.7, .45, .52, 3, 2)
        plate(p, "Primary", M, -W + .12, W - .12, -1.75, -.55, .04, .32); plate(p, "Accent", M, -W + .14, W - .14, -1.62, -1.45, .3, .4); plate(p, "Accent", M, -W + .14, W - .14, -.85, -.68, .3, .4)
        for x in (-2.1, -1.05, 0, 1.05, 2.1): p.bolt(f(x, -1.15, .34), 0, 0, 0, .19)
        plate(p, "Primary", M, -W + .2, W - .2, lambda u: BOT(u) + .18, -3.35, .04, .34); plate(p, "Secondary", M, -W + .3, W - .3, -3.5, -3.3, .02, .42)
        for k in range(5):
            x = -2.0 + k * .9; rings = [[tuple(M(x - .28 + d, -4.75, w)), tuple(M(x + .22 + d, -4.75, w)), tuple(M(x + .78 + d, -3.75, w)), tuple(M(x + .28 + d, -3.75, w))] for d, w in ((0, .3), (0, .44))]; p.loft("Accent", FLAT, rings)
        # vision slit in a bolted frame
        for v0, v1 in ((1.75, 1.95), (2.75, 2.95)): plate(p, "Hardware", M, -1.35, 1.35, v0, v1, .02, .4)
        for x in (-1.35, 1.1): plate(p, "Hardware", M, x, x + .25, 1.9, 2.8, .02, .4, 2, 3)
        for x in (-1.2, -.4, .4, 1.2):
            for v in (1.85, 2.85): p.rivet(f(x, v, .42), 0, 0, 0, .12)
        hexa = [(math.cos(TAU * j / 6) * .5, math.sin(TAU * j / 6) * .5) for j in range(6)]; p.slab("Accent", f(0, .65, .08), [(x * 1.25, y * 1.25) for x, y in hexa], .2, .05); p.slab("Primary", f(0, .65, .24), [(x * .7, y * .7) for x, y in hexa], .14, .04); p.bolt(f(0, .65, .36), 0, 0, 0, .17)
        # wear: repair straps, patches and a stencilled number
        k = (i * 5) % 3; x = (-.8, .4, -.2)[k]; p.patch("Detail" if k else "Secondary", f(x, -2.55, .1), 0, 0, 1.8, .8, (.3, -.2, .5)[k])
        for _ in range(4):
            x, v = dice.uniform(-2.0, 1.2), dice.uniform(-2.9, 1.2); a = dice.uniform(-.9, .9); pipe(p, "Ivory", [M(x, v, .09), M(x + .7 * math.cos(a), v + .7 * math.sin(a), .09)], .028, 4, 1)
        # inside: the handle on two brackets, the forearm pad and its strap
        for v in (.2, 2.0): plate(p, "Hardware", M, 1.2, 2.0, v - .2, v + .2, -.55, -.05, 3, 2)
        pipe(p, "Hardware", [M(1.6, -.1, -.6), M(1.6, 2.3, -.6)], .24, 8, 1); plate(p, "Hardware", M, -1.7, -.7, -3.2, -1.9, -.42, -.05, 4, 4); pipe(p, "Accent", [M(-2.0, -2.5, -.12), M(-1.6, -2.5, -.62), M(-.7, -2.5, -.62), M(-.3, -2.5, -.12)], .18, 6, 4)
        for v, z in ((3.7, 3.6), (-2.6, -2.8)): # two arms hold each shield off the drum
            a = TAU * i / 6 + .12; e = P2(a, 1); A, Bp = e * 2.7 + Zv * z, M(0, v, -.1); spun(p, "Secondary", A, Bp, [(0, .34), (.55, .34), (.56, .24), (1, .24)], 10); spun(p, "Hardware", A.lerp(Bp, .45), A.lerp(Bp, .62), [(0, .4), (.2, .48), (.8, .48), (1, .4)], 8)
            plate(p, "Hardware", M, -.75, .75, v - .42, v + .42, -.34, .02, 3, 2)
            for x in (-.5, .5): p.bolt(f(x, v, .34 if v > 3 else .02), 0, 0, 0, .17)
    # the drum in the middle: a motor base, a lens ring, a lamp in a turning stencil, a projector head
    zt(p, "Hardware", [(-7, 1), (-7, 4.6), (-6.55, 4.9), (-6.15, 4.6), (-6.15, 1)], 6); zt(p, "Accent", [(-6.18, 3.4), (-6.18, 4.2), (-5.95, 4.2), (-5.95, 3.4)], 6)
    for k in range(6): a = TAU * k / 6 + TAU / 12; p.bolt(frame(P2(a, 3.8, -6.0), X, Y), 0, 0, 0, .26); p.slab("Hardware", face(P2(a, 3.6, -6.3), P2(a + math.pi / 2, 1), P2(a, 1), Zv), box(-.55, 0, .55, 2.1, .25), .5, .1)
    zt(p, "Primary", [(-6.0, 1), (-6.0, 2.9), (-5.7, 3.2), (-4.0, 3.2), (-3.7, 2.9), (-3.7, 1)])
    for k in range(9): zt(p, "Detail", [(-5.55 + k * .19, 3.1), (-5.55 + k * .19, 3.52), (-5.47 + k * .19, 3.52), (-5.47 + k * .19, 3.1)], 34)
    for k in range(3): a = TAU * k / 3 + .65; p.slab("Accent", face(P2(a, 3.2, -4.85), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), box(-.75, -.75, .75, .75, .2), .55, .08); p.bolt(face(P2(a, 3.75, -4.85), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), 0, 0, 0, .25)
    def collar(z, r): zt(p, "Hardware", [(z - .3, 2.15), (z - .3, r), (z - .18, r + .18), (z + .18, r + .18), (z + .3, r), (z + .3, 2.15)]); [p.bolt(frame(P2(TAU * k / 12, r - .3, z + .3), X, Y), 0, 0, 0, .15) for k in range(12)]
    for z in (-3.5, 3.9): collar(z, 2.85)
    for k in range(6):
        a = TAU * k / 6 + .12; e = P2(a, 1); spun(p, "Secondary", e * 2.75 + Zv * -3.4, e * 2.75 + Zv * 3.8, [(0, .22), (1, .22)], 8)
        for z in (-2.7, 3.1): spun(p, "Accent", e * 2.75 + Zv * z, e * 2.75 + Zv * (z + .3), [(0, .3), (.2, .36), (.8, .36), (1, .3)], 8)
        # a lens in a hood looks out between two posts
        o = e * 2.5 + Zv * -2.7; spun(p, "Hardware", o - e * .3, o + e * .8, [(0, .6), (.35, .6), (.4, .75), (1, .8), (.99, .65), (.6, .55)], 16); spun(p, "Accent", o + e * .35, o + e * .55, [(0, .82), (.3, .9), (.7, .9), (1, .82)], 16)
        l = b.node(f"lens{k}", (0, 0, 0), None, 0); spun(l, "Glow", o + e * .45, o + e * .68, [(0, .56), (.6, .46), (1, .18)], 16)
        braid(p, [P2(a + .2, 2.4, -4.0), P2(a + .3, 3.9, -3.2), P2(a + .12, 3.5, -1.6), P2(a, 2.7, -1.0)], .17, "Accent")
    core = b.node("lamp", (0, 0, 0), None, 0); spun(core, "Glow", (0, 0, -3.2), (0, 0, 3.6), [(0, 1.2), (.08, 1.9), (.5, 2.1), (.92, 1.9), (1, 1.2)], 36)
    ro = b.node("rotor", (0, 0, 0), None, 0)
    for z in (-3.05, 3.45): zt(ro, "Hardware", [(z - .15, 2.15), (z - .15, 2.55), (z + .15, 2.55), (z + .15, 2.15)], 36)
    NH = 9
    for row in range(5):
        z = -2.3 + row * 1.25
        for c in range(NH):
            a = TAU * (c + (row % 2) * .5) / NH; cs = [P2(a + math.sin(TAU * j / 6) * .36, 2.35, z + math.cos(TAU * j / 6) * .83) for j in range(7)]
            for u, v in zip(cs[:4], cs[1:4]): pipe(ro, "Hardware", [u, v], .085, 4, 1)
    # the head: an iris of six blades around the main lens, at the free end
    zt(p, "Primary", [(4.2, 1), (4.2, 2.9), (4.6, 3.2), (5.3, 3.2), (5.6, 2.9), (5.6, 1)], 12); zt(p, "Hardware", [(5.5, 1.5), (5.5, 2.75), (5.85, 2.9), (6.1, 2.7), (6.1, 2.3), (5.75, 1.5)])
    for k in range(12): a = TAU * k / 12; p.slab("Hardware", face(P2(a, 3.12, 4.95), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), box(-.55, -.36, .55, .36, .12), .18, .05); p.rivet(face(P2(a, 3.3, 4.95), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), 0, 0, 0, .14)
    top = b.node("lensT", (0, 0, 0), None, 0); spun(top, "Glow", (0, 0, 5.7), (0, 0, 6.15), [(0, 1.6), (.5, 1.35), (1, .5)], 32)
    iris = b.node("iris", (0, 0, 6.3), None, .04)
    for k in range(6):
        a = TAU * k / 6; o = [P2(a, 2.75), P2(a + 1.12, 2.75), P2(a + .95, 1.95), P2(a + 1.55, .95), P2(a + .1, 1.55)]; z = .04 * k
        iris.slab("Accent" if k % 2 else "Secondary", frame((0, 0, z), X, Y), [(v.x, v.y) for v in o], .16, .04); p_ = P2(a + .5, 2.35, z + .15); iris.bolt(frame(p_, X, Y), 0, 0, 0, .17)
    zt(iris, "Hardware", [(-.25, 2.6), (-.25, 3.0), (.35, 3.0), (.35, 2.7)])
    for k in range(18): a = TAU * k / 18; iris.slab("Detail", face(P2(a, 2.95, .03), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), box(-.16, -.25, .16, .25, .06), .2, .04)
    b.shine = dict(Primary=(.35, .38), Secondary=(.25, .42), Accent=(.25, .52), Detail=(.9, .3), Copper=(.9, .3), Ivory=(.3, .5), Red=(.35, .4))
    chips(p, 9, 7, "Primary", .7)


    return b
