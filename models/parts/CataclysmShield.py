"""CataclysmShield, "Stormwall". Stormwall, Hurricane. The eye of a storm: two rings of curved steel vanes, one inside the other, turning against each other around a calm middle with a barometer. y is forward, the rings turn around y"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(Primary="#155c66", Secondary="#e3eaec", Accent="#c89a48", Hardware="#131a1f", Detail="#a9b6bc", Ivory="#efe6cf", Red="#d8442c", Copper="#c87846", Gold="#e0ab3c")
ALL = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The two rings of vanes turn against each other, and the torn roof metal goes round with the outer one.
MESHES = {
    "Secondary.HaloA": [("outer", ALL), ("scrap*", ALL)],
    "Accent.HaloB": [("inner", ALL)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Ivory", "Detail", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8cf4e8"


def storm(point, _facing):
    """The dial in the eye: a storm seen from above, with two arms and a calm middle. The drum behind it flickers."""
    r = math.hypot(point.x, point.z) / 2.27
    a = math.atan2(point.z, point.x)
    cloud = noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, r * 5 + point.y * 0.3)))
    if abs(point.y) < 3.0:
        k = 0.25 + 0.6 * max(0, cloud + 0.2)
        return (0.1 + 0.6 * k * k, 0.3 + 0.7 * k, 0.3 + 0.7 * k)
    arm = 0.5 + 0.5 * math.sin(a * 2 + math.log(r + 0.03) * 6.5 + cloud * 2.5)
    k = max(0.08, arm**2 * min(1, max(0, (1.05 - r) * 2.5)) * (1 if r > 0.22 else 0))
    if abs(r - 0.28) < 0.07:
        k = 0.85
    if r < 0.09:
        k = 1
    return (0.02 + 0.7 * k**4, 0.08 + 0.85 * k**2.4, 0.1 + 0.8 * k**2.4)


SHADES = {"Glow": storm}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("CataclysmShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    b.round = (0, 2)
    V3 = Vector; E = lambda a: V3((math.cos(a), 0, math.sin(a))); Tn = lambda a: V3((-math.sin(a), 0, math.cos(a))); Yv = lambda y: V3((0, y, 0)); rr = random.Random(9)
    P = lambda a, r, y=0.0: E(a) * r + Yv(y)
    def yring(q, ch, y0, y1, r0, r1, c=.14, sides=48): hoop(q, ch, y0, y1, r0, r1, c, sides)
    def seg(q, ch, a0, a1, r0, r1, y0, y1, c=.14, n=8, ends=1.0):
        arc(q, ch, Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4(), r0, r1, a0, a1, y0, y1, c, n, ends)
    # ---- the casing: two ribbed armour rings, front and back, held apart by tie bars
    for s in (1, -1):
        yring(p, "Hardware", *sorted((s * 3.85, s * 4.45)), 5.85, 6.55)
        for i in range(10):
            a0 = TAU * i / 10 + .05; a1 = TAU * (i + 1) / 10 - .05; white = i % 5 == 2
            seg(p, "Secondary" if white else "Primary", a0, a1, 6.0, 6.95, *sorted((s * 4.3, s * 5.05)), .2)
            seg(p, "Primary" if white else "Secondary", a0 + .2, a1 - .2, 6.38, 6.62, *sorted((s * 4.95, s * 5.22)), .06)
            for a in (a0 + .08, a1 - .08): p.bolt(frame(P(a, 6.47, s * 5.05), (s, 0, 0), Z), 0, 0, 0, .16)
            for a in (a0 + .28, (a0 + a1) / 2, a1 - .28): p.rivet(frame(P(a, 6.16, s * 5.05), (s, 0, 0), Z), 0, 0, 0, .11); p.rivet(frame(P(a, 6.82, s * 5.05), (s, 0, 0), Z), 0, 0, 0, .11)
        yring(p, "Accent", *sorted((s * 3.7, s * 3.95)), 5.9, 6.15)
    for i in range(10):
        a = TAU * i / 10
        spun(p, "Detail", P(a, 6.45, -4.3), P(a, 6.45, 4.3), [(0, .22), (1, .22)], 10)
        for y in (-4.1, 4.1): spun(p, "Hardware", P(a, 6.45, y - .25), P(a, 6.45, y + .25), [(0, .34), (.3, .42), (.7, .42), (1, .34)], 8)
        spun(p, "Accent", P(a, 6.45, -1.4), P(a, 6.45, 1.4), [(0, .25), (.08, .42), (.3, .34), (.7, .34), (.92, .42), (1, .25)], 12); [spun(p, "Hardware", P(a, 6.45, y_ - .12), P(a, 6.45, y_ + .12), [(0, .42), (.5, .52), (1, .42)], 10) for y_ in (-.8, -.4, 0, .4, .8)]
    # ---- the vanes: curved like the arms of a storm. Each ring is one moving piece
    def vane(q, a0, r0, r1, sweep, w, th, n=9, edge="Secondary"):
        def at(k):
            r = r0 + (r1 - r0) * k; a = a0 + sweep * k ** 1.15; return P(a, r)
        def ring_(k, y0, y1, t):
            c = at(k); d = (at(min(1, k + .02)) - at(max(0, k - .02))).normalized(); m = V3((-d.z, 0, d.x))
            return [tuple(c + m * u + Yv(y)) for u, y in ((-t, y0 + .12), (-t * .4, y0), (t * .4, y0), (t, y0 + .12), (t, y1 - .12), (t * .4, y1), (-t * .4, y1), (-t, y1 - .12))]
        q.loft("Primary", FLAT, [ring_(i / n, -w, w, th * (1 - .35 * i / n)) for i in range(n + 1)])
        for s in (1, -1):  # a white leading edge, a brass spine and rivets
            q.loft(edge, FLAT, [ring_(i / n, *sorted((s * (w - .08), s * (w + .16))), th * .8) for i in range(n + 1)])
        for y in (-w * .38, w * .38):
            q.loft("Accent", FLAT, [ring_(.08 + .84 * i / n, y - .16, y + .16, th * 1.45) for i in range(n + 1)])
        for k in (.25, .7):
            c = at(k); d = (at(k + .02) - at(k - .02)).normalized(); m = V3((-d.z, 0, d.x))
            for y in (-w * .72, 0, w * .72):
                for s in (1, -1): q.rivet(frame(c + m * s * th * .8 + Yv(y), d, V3((0, 1, 0)) if d.cross(V3((0, 1, 0))).dot(m * s) > 0 else V3((0, -1, 0))), 0, 0, 0, .095)
    O = b.node("outer", (0, 0, 0), None, 0); I = b.node("inner", (0, 0, 0), None, 0)
    for i in range(13): a = TAU * i / 13; vane(O, a, 4.45, 5.62, .62, 3.3, .2)
    for y0 in (-3.5, 2.95): yring(O, "Accent", y0, y0 + .55, 5.52, 5.8, .1); 
    for y0 in (-3.2, 2.75): yring(O, "Hardware", y0, y0 + .45, 4.25, 4.52, .08)
    for i in range(36): a = TAU * i / 36; O.slab("Detail", frame(P(a, 5.66, 3.5), Tn(a), E(a)) if Tn(a).cross(E(a)).y > 0 else frame(P(a, 5.66, 3.5), E(a), Tn(a)), box(-.14, -.14, .14, .14, .06), .2, .04)
    for i in range(9): a = TAU * i / 9 + .2; vane(I, a, 3.9, 2.95, .7, 2.55, .19, edge="Accent")
    for y0 in (-2.75, 2.25): yring(I, "Secondary", y0, y0 + .5, 3.84, 4.1, .1); yring(I, "Accent", y0 + .08, y0 + .42, 2.8, 3.04, .08)
    for i in range(18): a = TAU * i / 18; I.rivet(frame(P(a, 3.97, 2.75), (1, 0, 0), Z), 0, 0, 0, .14); I.rivet(frame(P(a, 3.97, -2.75), (-1, 0, 0), Z), 0, 0, 0, .14)
    # ---- the barometer in the eye: a brass drum with a dial on both faces
    spun(p, "Hardware", Yv(-3.4), Yv(3.4), [(0, 1.7), (.06, 2.05), (.94, 2.05), (1, 1.7)], 40)
    for y in (-2.6, -1.6, -.25, 1.1, 2.1): spun(p, "Accent", Yv(y), Yv(y + .5), [(0, 2.0), (.3, 2.2), (.7, 2.2), (1, 2.0)], 40)
    eye = b.node("eye", (0, 0, 0), None, 0)
    for y in (-.95, .95): spun(eye, "Glow", Yv(y - .28), Yv(y + .28), [(0, 2.08), (1, 2.08)], 40)
    for i in range(16): a = TAU * i / 16; spun(p, "Hardware", P(a, 2.14, -1.25), P(a, 2.14, -.65), [(0, .1), (1, .1)], 6); spun(p, "Hardware", P(a, 2.14, .65), P(a, 2.14, 1.25), [(0, .1), (1, .1)], 6)
    dial = b.node("dial", (0, 0, 0), None, 0); glass = b.node("glass", (0, 0, 0), None, 0)
    for s in (1, -1):
        spun(p, "Accent", Yv(s * 3.2), Yv(s * 4.55), [(0, 2.05), (.3, 2.45), (.7, 2.72), (.92, 2.62), (1, 2.42), (.98, 2.28), (.55, 2.25)], 48)
        [spun(dial, "Glow", Yv(s * (3.8 + 0.03 * j)), Yv(s * 3.95), [(0, 2.27 - 0.19 * j), (1, 2.27 - 0.19 * j)], 48) for j in range(12)]
        u = (s * -1, 0, 0); f = frame(Yv(s * 4.0), u, Z)
        for i in range(33):
            a = math.radians(225 - 270 * i / 32); long_ = i % 4 == 0; m = f @ Matrix.Rotation(a, 4, "Z"); p.slab("Hardware" if i < 25 else "Red", m @ Matrix.Translation((1.9, 0, -.02)), box(-.24 if long_ else -.12, -.035 if long_ else -.02, .17, .035 if long_ else .02), .08, .01)
        for i in range(8): a = TAU * i / 8 + .39; p.bolt(frame(P(a, 2.5, s * 4.5), (s, 0, 0), Z), 0, 0, 0, .13, "Detail")
        pass
        q = b.node(f"needle{(1 - s) // 2}", (0, s * 4.15, 0), None, 0); g_ = frame((0, 0, 0), u, Z)
        q.slab("Red", g_, [(-.16, -.3), (.16, -.3), (.07, 1.0), (0, 1.9), (-.07, 1.0)], .1, .02, True); q.slab("Hardware", g_, [(-.1, -.95), (.1, -.95), (.14, -.3), (-.14, -.3)], .1, .02, True)
        spun(q, "Accent", (0, -.14, 0), (0, .18, 0), [(0, .3), (.7, .28), (1, .12)], 16)
    # ---- three arms from each casing ring hold the barometer, with a copper pipe along each
    for s in (1, -1):
        for a in (math.radians(90), math.radians(216), math.radians(324)):
            p.bent("Hardware", [P(a, 6.3, s * 4.85), P(a, 4.4, s * 4.75), P(a, 2.3, s * 4.35)], [1.0, .62, .9], .4, Tn(a), .1)
            p.bent("Secondary", [P(a, 6.0, s * 5.1), P(a, 4.4, s * 5.02), P(a, 2.8, s * 4.75)], [.4, .28, .34], .16, Tn(a), .04)
            pipe(p, "Copper", [P(a, 6.2, s * 4.8) + Tn(a) * .75, P(a, 4.6, s * 4.85) + Tn(a) * .55, P(a, 3.0, s * 4.5) + Tn(a) * .5, P(a, 2.25, s * 3.9) + Tn(a) * .45], .11, 7, 4)
            for r in (3.2, 5.3): p.bolt(frame(P(a, r, s * (5.07 if r > 5 else 4.9)), (s, 0, 0), Z), 0, 0, 0, .18, "Accent")
            spun(p, "Accent", P(a, 6.45, s * 4.7), P(a, 6.45, s * 5.45), [(0, .55), (.6, .5), (.8, .3), (1, .18)], 12)
    # ---- the foot, a saddle under the rings, and a yoke arm up each side to a drive motor
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.5), [(0, 4.3), (.4, 4.8), (1, 4.5)], 8)
    for i in range(8): a = TAU * i / 8 + TAU / 16; p.bolt(frame((math.cos(a) * 3.95, math.sin(a) * 3.95, -6.5), X, Y), 0, 0, 0, .28)
    p.slab("Primary", frame((0, 0, -6.55), X, Y), box(-3.4, -4.1, 3.4, 4.1, .8), .5, .14)
    for s in (1, -1):
        f = frame((0, s * 4.55, -5.5), (-s, 0, 0), Z); p.slab("Primary", f, [(-3.6, -.7), (3.6, -.7), (3.0, .55), (-3.0, .55)], .6, .14); stripes(p, f @ Matrix.Translation((0, -.1, .62)), 3.6, .62, 6, "Accent", "Hardware")
        for x in (-2.7, 2.7): p.bolt(f, x, -.3, .6, .24)
        gauge(p, frame((s * 2.55, 5.4, -4.9), (-1, 0, 0), Z) if s > 0 else frame((s * 2.55, -5.4, -4.9), X, Z), .62, "Accent", "Ivory", .9 * s); spun(p, "Hardware", (s * 2.55, s * 4.6, -4.9), (s * 2.55, s * 5.4, -4.9), [(0, .35), (1, .35)], 10)
    for s in (1, -1):
        pts = [V3((s * 3.0, 0, -6.2)), V3((s * 5.3, 0, -5.4)), V3((s * 6.7, 0, -3.2)), V3((s * 7.05, 0, -.4))]
        p.bent("Primary", pts, [3.2, 2.6, 2.0, 1.8], .55, Y, .16); p.bent("Hardware", [q + V3((-s * .45, 0, .2)) for q in pts], [2.0, 1.7, 1.4, 1.2], .4, Y, .08); p.bent("Secondary", [q + V3((s * .2, 0, -.14)) for q in pts[1:]], [.7, .65, .6], .18, Y, .05)
        for y in (-.75, .75):
            for q in (pts[1], pts[2]): o = q + V3((s * .42, y, -.2)); p.bolt(frame(o, Y, Z) if s > 0 else frame(o, Z, Y), 0, 0, 0, .2)
        # the motor: a finned drum on the arm's end, with a cap
        spun(p, "Hardware", (s * 6.45, 0, 0), (s * 7.25, 0, 0), [(0, 1.15), (.1, 1.4), (.85, 1.4), (1, 1.2)], 24)
        for k in range(4): x = 6.62 + .16 * k; spun(p, "Detail", (s * x, 0, 0), (s * (x + .08), 0, 0), [(0, 1.56), (1, 1.56)], 24)
        spun(p, "Accent", (s * 7.1, 0, 0), (s * 7.34, 0, 0), [(0, .9), (.5, .85), (1, .5)], 16); boltring(p, (s * 7.08, 0, 0), (0, s, 0), Z, .68, 6, .11)
        for y in (-1.4, 1.4): braid(p, [(s * 6.7, y * .7, -.9), (s * 6.8, y * 1.5, -2.6), (s * 5.4, y * 1.7, -4.4), (s * 3.2, y * 1.6, -5.9)], .2, "Accent", "Hardware")
    # ---- the free end: a saddle with a rating plate and two valves, low and flat
    p.slab("Hardware", frame((0, 0, 6.35), X, Y), box(-1.9, -4.3, 1.9, 4.3, .5), .4, .1); label(p, frame((0, 0, 6.76), X, Y), 2.4, 1.5, "Accent", 4, 3)
    for y in (-3.0, 3.0): spun(p, "Secondary", (0, y, 6.7), (0, y, 7.05), [(0, .75), (.6, .7), (1, .4)], 16); boltring(p, (0, y, 6.9), X, Y, .52, 6, .1)
    b.shine = dict(Primary=(.42, .34), Secondary=(.3, .36), Accent=(.9, .28), Detail=(.85, .3), Copper=(.92, .3), Ivory=(.05, .5), Red=(.2, .45), Hardware=(.65, .42))
    # ---- loose: scraps of roof metal that the storm carries round
    NS = 9
    for i in range(NS):
        turn_ = TAU * i / NS + 0.35; q = b.node(f"scrap{i}", (math.cos(turn_) * (5.35 + 0.25 * (i % 2)), (5.6 if i % 3 else -5.6), math.sin(turn_) * (5.35 + 0.25 * (i % 2))), (0, -turn_ - math.pi / 2, 0), 0); w = rr.uniform(.9, 1.4); h = rr.uniform(.65, 1.05); m = 18; bend = rr.uniform(.3, .8); ch = ("Secondary", "Red", "Detail", "Red", "Primary")[i % 5]; torn = [rr.uniform(.62, 1.1) for _ in range(5)]
        tz = lambda k: torn[0] + (torn[1] - torn[0]) * k / 6 if k < 6 else torn[1] + (torn[2] - torn[1]) * (k - 6) / 6 if k < 12 else torn[2] + (torn[3] - torn[2]) * (k - 12) / 6
        wave = lambda k: .085 * math.sin(k * math.pi / 2) + bend * (k / m - .5) ** 2 * 1.6
        q.loft(ch, FLAT, [[(-w + 2 * w * k / m, wave(k) - .045, -h * tz((k + 7) % m)), (-w + 2 * w * k / m, wave(k) + .045, -h * tz((k + 7) % m)), (-w + 2 * w * k / m, wave(k) + .045, h * tz(k)), (-w + 2 * w * k / m, wave(k) - .045, h * tz(k))] for k in range(m + 1)])
        for k in (3, 9, 15): q.rivet(frame((-w + 2 * w * k / m, wave(k) + .06, rr.uniform(-.35, .35)), (-1, 0, 0), Z), 0, 0, 0, .095)
    b.spots["scraps"] = NS


    return b
