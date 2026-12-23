"""RiotShield, "RiotScreen". Riot shield, "Riot Screen". Six worn police shields stand around a projector drum like the blades of a camera shutter"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#22386e", Secondary="#e6e3da", Accent="#f2b61c", Hardware="#141416", Detail="#b9bfc6", Copper="#c9763a", Red="#c8352c", Ivory="#e9e6da")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Detail", "Ivory", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware.HaloA": [("rotor", None)],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#b4e2ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def shade(point, _facing):
    """The panes are smoked dark blue with the hexagon net bright on them. The drum, its slotted head and the lens carry the light."""
    r = math.hypot(point.x, point.y)
    if point.z > 6.1 and r < 2.4:
        ring = 0.5 + 0.5 * math.sin(r * 8.5)
        if r < 0.9:
            return (0.8, 0.95, 1.0)
        return (0.25, 0.6, 1.0) if ring > 0.55 else (0.02, 0.08, 0.35)
    if r < 2.75:
        if point.z > 3.75:
            return (0.22, 0.5, 1.0) if abs(math.sin(point.z * 7)) > 0.6 else (0.02, 0.09, 0.45)
        band = 0.5 + 0.5 * math.sin(point.z * 3.6 + 2 * noise.noise(point * 1.6))
        return (0.45, 0.75, 1.0) if band > 0.75 else (0.03, 0.12 + 0.18 * band, 0.6)
    # Which shield, and how far out of its curved face this point is: the net of hexagons lies just above the pane.
    i = round((math.atan2(point.y, point.x) - 0.12) / (TAU / 6))
    a = TAU * i / 6 + 0.12
    e = Vector((math.cos(a), math.sin(a), 0))
    t = Vector((-math.sin(a), math.cos(a), 0))
    n1 = e * math.cos(0.55) - t * math.sin(0.55)
    t1 = t * math.cos(0.55) + e * math.sin(0.55)
    d = point - e * 5.2
    x, y, v = d.dot(t1), d.dot(n1), point.z
    lean = 0.5 * max(0, v - 3.0) ** 2 / 12 - 0.5 * max(0, -3.5 - v) ** 2 / 4
    w = math.hypot(x, y + 5.6 - lean) - 5.6
    if abs(x) > 1.9 and w > 0.09:
        return (0.6, 0.8, 1.0)
    if w > 0.085:
        return (0.06, 0.24, 0.65)
    return (0.006, 0.02, 0.09)

SHADES = {"Glow": shade}


def build():
    b = Remake("RiotShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    zt = lambda q, ch, prof, n=48: q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); Zv = Vector((0, 0, 1))
    W, RC, YAW, R0 = 2.45, 5.6, .55, 5.2
    def S(i):
        a = TAU * i / 6 + .12; e, t = P2(a, 1), P2(a + math.pi / 2, 1); n1 = e * math.cos(YAW) - t * math.sin(YAW); t1 = t * math.cos(YAW) + e * math.sin(YAW); c = e * R0
        def M(u, v, w=0): th = u / RC; lean = .5 * max(0, v - 3.0) ** 2 / 12 - .5 * max(0, -3.5 - v) ** 2 / 4; return c + t1 * (math.sin(th) * RC) + n1 * (w - (1 - math.cos(th)) * RC + lean) + Zv * v
        def N(u): th = u / RC; return n1 * math.cos(th) + t1 * math.sin(th)
        def T(u): th = u / RC; return t1 * math.cos(th) - n1 * math.sin(th)
        return M, N, T
    TOP = lambda u: 3.7 - 1.7 * abs(u / W) ** 3; BOT = lambda u: -5.7 + 1.5 * abs(u / W) ** 3
    def plate(q, ch, M, u0, u1, v0, v1, w0, w1, n=10, nv=6):
        f0 = v0 if callable(v0) else (lambda u: v0); f1 = v1 if callable(v1) else (lambda u: v1); rings = []
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n; a, c = f0(u), f1(u); vs = [a + (c - a) * j / nv for j in range(nv + 1)]
            rings.append([tuple(M(u, v, w0)) for v in vs] + [tuple(M(u, v, w1)) for v in reversed(vs)])
        q.loft(ch, FLAT, rings)
    for i in range(6):
        M, N, T = S(i)
        f = lambda u, v, w=0: face(M(u, v, w), T(u), Zv, N(u))
        # the smoked polycarbonate
        g = b.node(f"glass{i}", (0, 0, 0), None, 0); plate(g, "Glow", M, -W + .2, W - .2, lambda u: BOT(u) + .2, lambda u: TOP(u) - .2, -.07, .07, 16, 12)
        # the net of hexagons on the pane
        seen = set()
        for row in range(-6, 6):
            for col in range(-3, 4):
                cu, cv = (col + .5 * (row % 2)) * 1.25, row * 1.08
                pts = [(cu + .72 * math.sin(TAU * j / 6), cv + .72 * math.cos(TAU * j / 6)) for j in range(7)]
                for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
                    key = tuple(sorted(((round(u0, 1), round(v0, 1)), (round(u1, 1), round(v1, 1)))))
                    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
                    if key in seen or abs(um) > W - .65 or not (-4.0 < vm < 1.75) or -3.3 < vm < -2.3 or .5 < vm < 1.55 and abs(um) < 1.3: continue
                    seen.add(key); pipe(p, "Glow", [M(u0, v0, .12), M(u1, v1, .12)], .055, 4, 1)
        # the rim: a rolled rubber edge with a row of grommets
        out = [M(-W + W * 2 * k / 18, TOP(-W + W * 2 * k / 18)) for k in range(19)] + [M(W, v) for v in (.8, -1.2, -3.2)] + [M(W - W * 2 * k / 18, BOT(W - W * 2 * k / 18)) for k in range(19)] + [M(-W, v) for v in (-3.2, -1.2, .8)]
        pipe(p, "Hardware", out + out[:2], .28, 8, 2)
        lamp = b.node(f"edge{i}", (0, 0, 0), None, 0); pipe(lamp, "Glow", [M(W - .4, v, .16) for v in (-2.2, -.6, .6, 1.8)], .09, 6, 3)
        for v in (-4.2, -3.0, -1.8, -.6, .6, 1.8): p.rivet(f(-W + .05, v, .26), 0, 0, 0, .15); p.rivet(f(W - .05, v, .26), 0, 0, 0, .15)
        # a painted brow with a white name strip
        plate(p, "Primary", M, -W + .15, W - .15, 1.9, lambda u: TOP(u) - .18, .04, .34); plate(p, "Hardware", M, -W + .3, W - .3, 1.72, 1.95, .02, .42)
        plate(p, "Secondary", M, -1.75, 1.75, 2.2, 3.2, .32, .46)
        for x, wd, h in ((-1.35, .4, 3.0), (-.8, .4, 3.0), (-.28, .18, 3.0), (.12, .4, 2.75), (.68, .4, 3.0), (1.22, .36, 3.0)): plate(p, "Hardware", M, x - wd / 2 + .08, x + wd / 2 + .08, 2.4, h, .45, .52, 3, 2)
        # a waist band and the shin plate with its stripes
        plate(p, "Primary", M, -W + .12, W - .12, -3.3, -2.3, .04, .32); plate(p, "Accent", M, -W + .14, W - .14, -2.48, -2.32, .3, .4)
        for x in (-1.8, -.6, .6, 1.8): p.bolt(f(x, -2.9, .34), 0, 0, 0, .18)
        plate(p, "Primary", M, -W + .2, W - .2, lambda u: BOT(u) + .18, -4.0, .04, .34); plate(p, "Secondary", M, -W + .3, W - .3, -4.14, -3.96, .02, .42)
        for k in range(5):
            x = -2.0 + k * .9; rings = [[tuple(M(x - .25 + d, -5.0, w)), tuple(M(x + .22 + d, -5.0, w)), tuple(M(x + .68 + d, -4.2, w)), tuple(M(x + .21 + d, -4.2, w))] for d, w in ((0, .3), (0, .44))]; p.loft("Accent", FLAT, rings)
        # a bolted vision slit under the brow
        for v0, v1 in ((.55, .75), (1.3, 1.5)): plate(p, "Hardware", M, -1.3, 1.3, v0, v1, .02, .36)
        for x in (-1.3, 1.08): plate(p, "Hardware", M, x, x + .22, .7, 1.35, .02, .36, 2, 3)
        for x in (-1.15, 1.15):
            for v in (.65, 1.4): p.rivet(f(x, v, .38), 0, 0, 0, .12)
        for v, z in ((1.0, 1.0), (-2.8, -2.9)): # two arms hold each shield off the drum
            a = TAU * i / 6 + .12; e = P2(a, 1); A, Bp = e * 2.6 + Zv * z, M(0, v, -.1); spun(p, "Secondary", A, Bp, [(0, .34), (.55, .34), (.56, .24), (1, .24)], 10); spun(p, "Hardware", A.lerp(Bp, .45), A.lerp(Bp, .62), [(0, .4), (.2, .48), (.8, .48), (1, .4)], 8)
            plate(p, "Hardware", M, -.6, .6, v - .35, v + .35, -.34, .02, 3, 2)
    # the drum in the middle: motor base, a solid blue lamp with a turning cage, and at the free end a slotted head under a domed lens
    zt(p, "Hardware", [(-7, 1), (-7, 4.6), (-6.55, 4.9), (-6.15, 4.6), (-6.15, 1)], 6); zt(p, "Accent", [(-6.18, 3.4), (-6.18, 4.2), (-5.95, 4.2), (-5.95, 3.4)], 6)
    for k in range(6): a = TAU * k / 6 + TAU / 12; p.bolt(frame(P2(a, 3.8, -6.0), X, Y), 0, 0, 0, .26); p.slab("Hardware", face(P2(a, 3.6, -6.3), P2(a + math.pi / 2, 1), P2(a, 1), Zv), box(-.55, 0, .55, 2.1, .25), .5, .1)
    zt(p, "Primary", [(-6.0, 1), (-6.0, 2.9), (-5.7, 3.2), (-4.3, 3.2), (-4.0, 2.9), (-4.0, 1)])
    for k in range(5): zt(p, "Hardware", [(-5.55 + k * .24, 3.1), (-5.55 + k * .24, 3.52), (-5.45 + k * .24, 3.52), (-5.45 + k * .24, 3.1)], 34)
    def collar(z, r, hh, ch="Hardware", n=12): zt(p, ch, [(z - hh, 2.0), (z - hh, r), (z - hh + .15, r + .18), (z + hh - .15, r + .18), (z + hh, r), (z + hh, 2.0)]); [p.bolt(frame(P2(TAU * k / n, r - .3, z + hh), X, Y), 0, 0, 0, .17) for k in range(n)]
    collar(-3.85, 2.8, .25); collar(3.55, 3.15, .35); zt(p, "Accent", [(3.36, 3.3), (3.36, 3.46), (3.74, 3.46), (3.74, 3.3)])
    core = b.node("lamp", (0, 0, 0), None, 0); spun(core, "Glow", (0, 0, -3.65), (0, 0, 3.25), [(0, 1.9), (.06, 2.25), (.5, 2.4), (.94, 2.25), (1, 1.9)], 36)
    zt(p, "Hardware", [(-.35, 2.2), (-.35, 2.68), (.05, 2.68), (.05, 2.2)], 36)
    for k in range(6):
        a = TAU * k / 6 + .12 + TAU / 12; spun(p, "Secondary", P2(a, 2.62, -3.65), P2(a, 2.62, 3.25), [(0, .2), (1, .2)], 8)
    # the slotted head: the lamp inside, six broad vanes turning round it
    hl = b.node("head", (0, 0, 0), None, 0); spun(hl, "Glow", (0, 0, 3.85), (0, 0, 5.75), [(0, 2.45), (.5, 2.6), (1, 2.45)], 36)
    ro = b.node("rotor", (0, 0, 0), None, 0)
    for k in range(6):
        a = TAU * k / 6; arc = [a - .24 + .08 * j for j in range(7)]
        ro.loft("Hardware", FLAT, [[tuple(P2(t, 2.68, 3.95)), tuple(P2(t, 3.08, 3.95)), tuple(P2(t, 3.08, 5.65)), tuple(P2(t, 2.68, 5.65))] for t in arc])
        ro.loft("Accent", FLAT, [[tuple(P2(t, 3.06, 4.65)), tuple(P2(t, 3.22, 4.65)), tuple(P2(t, 3.22, 4.95)), tuple(P2(t, 3.06, 4.95))] for t in arc])
        for z in (4.22, 5.38): ro.bolt(face(P2(a, 3.1, z), P2(a + math.pi / 2, 1), Zv, P2(a, 1)), 0, 0, 0, .18)
    collar(5.95, 3.05, .24, "Primary", 6)
    zt(p, "Detail", [(6.15, 2.25), (6.15, 2.62), (6.42, 2.62), (6.5, 2.4), (6.3, 2.25)])
    top = b.node("lensT", (0, 0, 0), None, 0); spun(top, "Glow", (0, 0, 6.15), (0, 0, 6.95), [(0, 2.28), (.3, 2.12), (.55, 1.75), (.78, 1.25), (.93, .68), (1, .15)], 36)
    for k in range(3):
        a = TAU * k / 3 + .5; pipe(p, "Hardware", [P2(a, 2.55, 6.35), P2(a, 1.95, 6.7), P2(a, 1.05, 6.86)], .14, 6, 3)
    zt(p, "Hardware", [(6.76, .7), (6.76, 1.05), (6.95, 1.05), (7.0, .9), (6.95, .7)], 24)
    b.shine = dict(Primary=(.35, .38), Secondary=(.25, .42), Accent=(.25, .52), Detail=(.9, .3), Copper=(.9, .3), Ivory=(.3, .5), Red=(.35, .4))
    chips(p, 9, 7, "Primary", .7)


    return b
