"""ExtinctionBlink, "VanishingPoint". Extinction blink, "Vanishing Point". Two mirrors facing each other: frames within frames from both ends to a middle where the corridor never ends. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#e4eef8", Secondary="#1f3552", Accent="#c6d0da", Hardware="#10141b", Detail="#97abc0", Foam="#6fc4f4", Copper="#c9824e", Gold="#3f9ad8", Ivory="#eef4fa", Red="#c81f18")
MESHES = {
    "Primary.HaloA": [("out*", ("Primary", "Secondary", "Hardware", "Void"))],
    "Accent.HaloA": [("out*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock", "Foam"))],
    "Glow.HaloA": [("out*", ("Glow",))],
    "Primary": [("*", ("Primary", "Secondary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#c8eaff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def corridor(point, facing):
    """The corridor: bright frames between dark ones, closer together toward the white point in the middle."""
    if abs(point.y) < 0.55 and math.hypot(point.x, point.z) < 3.5:
        r = max(abs(point.x), abs(point.z), (abs(point.x) + abs(point.z)) * 0.7071)
        deep = max(0.0, 1 - r / 3.05)
        if r < 0.4:
            return 1.0
        ring = (-math.log(r / 3.05) * 4.2) % 1.0
        side = 0.75 + 0.25 * math.cos(math.atan2(point.z, point.x) * 8)
        if ring < 0.34:
            k = (0.55 + 0.45 * deep) * side
            return (0.65 * k, 0.88 * k, k)
        return (0.02 + 0.3 * deep * deep, 0.1 + 0.45 * deep * deep, 0.22 + 0.6 * deep * deep)
    return (0.6, 0.85, 1.0)


SHADES = {"Glow": corridor}


def build():
    b = Remake("ExtinctionBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    rr = random.Random(10); K = math.tan(TAU / 16)
    V_ = lambda x, y, z: Vector((x, y, z))
    ET = lambda i: (V_(math.cos(TAU * i / 8), 0, math.sin(TAU * i / 8)), V_(-math.sin(TAU * i / 8), 0, math.cos(TAU * i / 8)))
    def trap(i, si, so, g): # an eighth of an octagon in (x, z), counterclockwise, with a gap at both ends
        e, t = ET(i); P = [e * si - t * (si * K - g), e * so - t * (so * K - g), e * so + t * (so * K - g), e * si + t * (si * K - g)]; return [(v.x, v.z) for v in P]
    def plate(q, ch, pts, y, th, d, c=.1, o=V_(0, 0, 0)): # from y, th thick, towards d (+1 front, -1 back)
        if d < 0: q.slab(ch, frame(V_(0, y, 0) - o, X, Z), pts, th, c)
        else: q.slab(ch, frame(V_(0, y, 0) - o, Z, X), [(z, x) for x, z in reversed(pts)], th, c)
    def crystal(q, at, d, L, r, ch="Foam"):
        at, d = Vector(at), Vector(d).normalized(); q.turned(ch, at - d * .15, at + d * L, [(0, r * .75), (.25, r), (.68, r * .7), (1, .02)], 6)
    def nobev(): pass
    def segment(q, i, y, si, so, dp, strip, o=V_(0, 0, 0), sq=None, frost=0, gap=.14, paint="Primary", trim="Accent"):
        e, t = ET(i); sq = sq or q; w = so - si; L = 2 * si * K
        plate(q, "Secondary", trap(i, si, so, gap), y - dp / 2, dp, 1, .16, o)
        for d in (1, -1):
            f0 = y + d * dp / 2
            plate(q, "Hardware", trap(i, si + .10, so - .10, gap + .22), f0 - d * .02, .12, d, .03, o)
            plate(q, paint, trap(i, si + w * .34, so - .06, gap + .06), f0 + d * .06, .24, d, .09, o)  # the frost armor, on the outer edge
            plate(q, trim, trap(i, si + w * .10, si + w * .24, gap + .34), f0 + d * .06, .14, d, .04, o)
            for s_ in (-1, 1):
                c = e * (si + w * .66) + t * s_ * ((si + w * .66) * K - gap - .42) + V_(0, f0 + d * .3, 0) - o
                q.rivet(frame(c, X, Z) if d < 0 else frame(c, Z, X), 0, 0, 0, .19, True)
            c = e * (si + w * .67) + V_(0, f0 + d * .28, 0) - o; f = frame(c, t, -e if (t.cross(-e)).y * d > 0 else e)
            if i % 2: [q.slab("Hardware", f @ Matrix.Translation((x, 0, 0)), box(-.07, -w * .17, .07, w * .17), .12, .02) for x in (-.54, -.27, 0, .27, .54)]
            else: q.slab("Secondary", f, box(-L * .17, -w * .15, L * .17, w * .15, .12), .14, .04); [q.rivet(f, x, 0, .14, .09) for x in (-L * .11, 0, L * .11)]
        # the rim outside: a spine, ribs and a cold line
        f = face(e * so + V_(0, y, 0) - o, t, Vector(Y), e); Lo = 2 * so * K - 2 * gap; kind = (i + (y > 0) + int(so)) % 4
        q.slab("Hardware", f, box(-Lo * .36, -dp * .3, Lo * .36, dp * .3, .1), .14, .04)
        for x in (-.4, .4): q.slab("Accent", f @ Matrix.Translation((Lo * x, 0, 0)), box(-.16, -dp * .46, .16, dp * .46, .06), .3, .06)
        at = lambda x, yy_, z: f @ Vector((x, yy_, z))
        if kind == 0: # a lens that looks down the corridor
            spun(q, "Accent", at(0, 0, .05), at(0, 0, .5), [(0, .46), (.6, .48), (1, .4), (.95, .3)], 16); sq.turned("Glow", at(0, 0, .3), at(0, 0, .46), [(0, .27), (1, .2)], 12)
            for x in (-.22, .22): pipe(q, "Copper", [at(x * Lo * 1.6, -.2, .12), at(x * Lo, -.2, .34), at(x * Lo * .45, -.05, .26)], .08, 6)
        elif kind == 1: # cooling fins
            for k in range(5): q.slab("Detail", f @ Matrix.Translation((Lo * (-.24 + .12 * k), 0, .1)), box(-.07, -dp * .4, .07, dp * .4), .36, .03)
        elif kind == 2: # a cold line with its two fittings
            pipe(q, "Copper", [at(-Lo * .3, -.18, .14), at(-Lo * .2, -.18, .42), at(0, .18, .46), at(Lo * .2, -.18, .42), at(Lo * .3, -.18, .14)], .13, 8)
            for x in (-.3, .3): spun(q, "Hardware", at(Lo * x, -.18, .06), at(Lo * x, -.18, .3), [(0, .24), (1, .2)], 8)
        else: # a hatch with a hand grip
            q.slab("Primary", f @ Matrix.Translation((0, 0, .1)), box(-Lo * .26, -dp * .26, Lo * .26, dp * .26, .16), .18, .05)
            pipe(q, "Accent", [at(-Lo * .14, 0, .24), at(-Lo * .12, 0, .52), at(Lo * .12, 0, .52), at(Lo * .14, 0, .24)], .07, 6, 1)
        fi = face(e * si + V_(0, y, 0) - o, t, Vector(Y), -e); Li = 2 * si * K - 2 * gap
        q.slab("Hardware", fi, box(-Li * .44, -dp * .34, Li * .44, dp * .34, .08), .08, .02)
        sq.slab(strip, fi, box(-Li * .38, -.13, Li * .38, .13, .06), .17, .03)
        for x in (-.4, .4): q.slab("Accent", fi @ Matrix.Translation((Li * x, 0, 0)), box(-.12, -dp * .46, .12, dp * .46, .04), .24, .05)
        for k in range(frost):
            s_ = rr.choice((-1, 1)); base = e * (so - .15) + t * s_ * (so * K - gap - .5) + V_(0, y + rr.uniform(-.35, .35), 0) - o
            crystal(q, base, e * rr.uniform(.4, 1) + t * s_ * rr.uniform(-.1, .8) + V_(0, rr.uniform(-.7, .7), 0), rr.uniform(.6, 1.15), rr.uniform(.2, .34))
        if frost: # icicles on the inner edge
            for k in range(3): crystal(q, e * (si + .06) + t * rr.uniform(-.38, .38) * L + V_(0, y + rr.choice((-1, 1)) * dp * .36, 0) - o, -e + t * rr.uniform(-.1, .1), rr.uniform(.3, .75), .09)
    def clamp_(q, i, y, si, so, dp, o=V_(0, 0, 0)): # an iron strap over a corner of a frame
        a = TAU * i / 8 + TAU / 16; e = V_(math.cos(a), 0, math.sin(a)); t = V_(-math.sin(a), 0, math.cos(a)); R = (si + so) / 2 / math.cos(TAU / 16); w = (so - si) / math.cos(TAU / 16)
        f = face(e * R + V_(0, y, 0), e, t, V_(0, 1, 0)); 
        for d in (1, -1):
            ff = face(e * R + V_(0, y + d * (dp / 2 + .2), 0) - o, e, t, V_(0, d, 0)); q.slab("Accent", ff, box(-w * .56, -.3, w * .56, .3, .12), .22, .06)
            for x in (-w * .34, w * .34): q.rivet(ff, x, 0, .22, .17, True)
        q.slab("Hardware", face(e * (so / math.cos(TAU / 16) - .12) + V_(0, y, 0) - o, t, V_(0, 1, 0), e), box(-.34, -dp * .6, .34, dp * .6, .1), .3, .06)
    FR = [(1.4, 2.95, 4.05, 1.0), (3.5, 3.95, 5.2, 1.0), (5.8, 4.95, 6.35, 1.15)]  # y, inner, outer, depth
    for ring_, (yy, si, so, dp) in enumerate(FR[:2]):
        lam = b.node(f"lam{ring_}")
        for y in (yy, -yy):
            for i in range(8):
                segment(p, i, y, si, so, dp, "Glow", sq=lam, paint=("Gold", "Secondary")[ring_], trim=("Accent", "Accent")[ring_], frost=(3 if ring_ == 1 and i in (0, 3, 4) and (i + (y > 0)) % 2 else 0))
                clamp_(p, i, y, si, so, dp)
    # the outer frame has come apart: eight pieces at each end drift off the corridor. The lowest stays on the mech
    float_ = []
    yy, si, so, dp = FR[2]
    for s_, y in enumerate((yy, -yy)):
        for i in range(8):
            e, t = ET(i)
            if True:
                o = e * ((si + so) / 2) + V_(0, y, 0); q = b.node(f"out{s_}_{i}", tuple(o)); sq = q; float_.append([q and f"out{s_}_{i}", e.x, e.z, s_])
            segment(q, i, y, si, so, dp, "Glow", o=o, sq=sq, frost=(4 if i in (1, 4) and s_ == 0 or i in (3, 0) and s_ == 1 else 1 if i in (2, 5) else 0), gap=.3)
    b.spots["float"] = float_
    for n_ in b.nodes: n_[1].bevel = 0
    # the middle: the housing of the endless mirror
    def octring(q, ch, y0, y1, r0, r1, c=.14, sides=8):
        k = 1 / math.cos(TAU / 16); q.loft(ch, FLAT, [[(math.cos(TAU * i / 8 + TAU / 16) * r * k, y, math.sin(TAU * i / 8 + TAU / 16) * r * k) for i in range(8)] for y, r in ((y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0), (y0, r0))], False)
    octring(p, "Hardware", -.6, .6, 2.95, 3.75)
    for y in (-.55, .35): octring(p, "Accent", y, y + .2, 2.93, 3.2, .06)
    octring(p, "Copper", -.18, .18, 3.7, 3.98, .08)
    for i in range(8):
        e, t = ET(i); f = face(e * 3.75, t, V_(0, 1, 0), e); p.slab("Secondary", f, box(-.95, -.5, .95, .5, .2), .34, .08); [p.bolt(f, x, 0, .34, .2) for x in (-.55, .55)]; p.slab("Detail", f @ Matrix.Translation((0, 0, .34)), box(-.2, -.3, .2, .3, .08), .16, .05)
    # rods tie frame to frame along the corners, with a collar in the middle
    for s_ in (1, -1):
        for i in range(8):
            a = TAU * i / 8 + TAU / 16; e = V_(math.cos(a), 0, math.sin(a))
            for (y0, r0), (y1, r1) in (((.4 * s_, 3.6), (1.6 * s_, 3.85)), ((1.7 * s_, 3.75), (3.4 * s_, 4.95))):
                u, v = e * r0 + V_(0, y0, 0), e * r1 + V_(0, y1, 0); spun(p, "Detail", u, v, [(0, .15), (1, .15)], 10)
                for k in (.36, .56): spun(p, "Hardware", u.lerp(v, k), u.lerp(v, k + .08), [(0, .24), (.5, .28), (1, .24)], 10)
    # the foot: a bolted plate, a keel that carries the frames, and two bottles of coolant
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-4.4, -5.6, 4.4, 5.6, 1.5), .6, .16)
    p.slab("Secondary", frame((0, 0, -6.45), X, Y), box(-2.2, -6.2, 2.2, 6.2, .8), .5, .14)
    for x in (-3.7, 3.7):
        for y in (-4.4, -1.5, 1.5, 4.4): p.bolt(frame((x, y, -6.4), X, Y), 0, 0, 0, .28)
    for y, top, w in ((0, -3.6, 1.7), (1.4, -3.9, 1.3), (-1.4, -3.9, 1.3), (3.5, -5.0, 1.5), (-3.5, -5.0, 1.5)):
        p.slab("Hardware", frame((0, y + .34, -6.1), X, Z), [(-w - .5, 0), (w + .5, 0), (w, top + 6.1), (-w, top + 6.1)], .68, .12)
        for d in (1, -1):
            f = frame((0, y - d * .34, -5.9), X, Z) if d > 0 else frame((0, y + .34, -5.9), Z, X)
            if abs(y) > 2: p.bolt(frame((-.8, y + d * .34, -5.75), Z, X) if d > 0 else frame((-.8, y - .34, -5.75), X, Z), 0, 0, 0, .2); p.bolt(frame((.8, y + .34, -5.75), Z, X) if d > 0 else frame((.8, y - .34, -5.75), X, Z), 0, 0, 0, .2)
    tk = b.node("tanks")
    for x in (-3.3, 3.3):
        spun(p, "Secondary", (x, -3.6, -5.55), (x, 3.6, -5.55), [(0, .25), (.05, .7), (.1, .82), (.9, .82), (.95, .7), (1, .25)], 24)
        for y in (-3.0, -.62, .62, 3.0): hoop(p, "Copper", y - .09, y + .09, .76, .9, .04, 24, Matrix.Translation((x, 0, -5.55)))
        for y in (-2.4, 0, 2.4): hoop(p, "Accent", y - .2, y + .2, .76, .97, .06, 24, along((x, 0, -5.55), (x, 1, -5.55)) @ Matrix.Identity(4) if False else Matrix.Translation((x, 0, -5.55))); p.slab("Hardware", frame((x * .82, y, -6.3), Y, Z) if False else frame((x, y, -6.45), X, Y), box(-.5, -.34, .5, .34, .1), .4, .06)
        for y in (-1.2, 1.2):
            s_ = 1 if x > 0 else -1; tk.slab("Glow", face((x + s_ * .78, y, -5.55), Vector(Y), Vector(Z), V_(s_, 0, 0)), box(-.55, -.16, .55, .16, .1), .1, .03)
            p.slab("Hardware", face((x + s_ * .74, y, -5.55), Vector(Y), Vector(Z), V_(s_, 0, 0)), box(-.75, -.34, .75, .34, .14), .09, .03)
        s_ = 1 if x > 0 else -1
        gauge(p, frame((x, 3.95, -5.4), V_(-1, 0, 0), Z), .55); gauge(p, frame((x, -3.95, -5.4), X, Z), .55, turn=1.9)
        braid(p, [(x, 2.0, -4.8), (x * 1.3, 2.3, -3.6), (x * 1.34, 1.6, -2.0), (x * 1.04, .2, -1.6)], .2, "Accent", "Hardware")
        braid(p, [(x, -2.0, -4.8), (x * 1.34, -2.6, -3.4), (x * 1.38, -1.6, -1.0), (x * 1.12, -.2, .4)], .2, "Accent", "Hardware")
    # frost: crusts on the foot and the middle ring
    for k in range(30):
        x, y = rr.uniform(-4.2, 4.2), rr.choice((-1, 1)) * rr.uniform(4.4, 5.5)
        if rr.random() < .5: x, y = rr.choice((-1, 1)) * rr.uniform(3.8, 4.3), rr.uniform(-5.2, 5.2)
        crystal(p, (x, y, -6.45), (rr.uniform(-.6, .6), rr.uniform(-.6, .6), 1), rr.uniform(.25, .9), rr.uniform(.12, .24))
    for i in (0, 2, 3, 5, 7):
        e, t = ET(i)
        for k in range(3): crystal(p, e * 4.0 + t * rr.uniform(-1.1, 1.1) + V_(0, rr.uniform(-.3, .3), 0), e + t * rr.uniform(-.7, .7) + V_(0, rr.uniform(-.7, .7), 0), rr.uniform(.35, .95), rr.uniform(.1, .2))
    def growth(at, d, n, L, spread, q=p):
        d = Vector(d).normalized()
        for k in range(n):
            j = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))); l = L * (1 if k == 0 else rr.uniform(.35, .75))
            crystal(q, Vector(at) + j * spread * .5, d + j * (0 if k == 0 else .75), l, l * rr.uniform(.17, .23))
    growth((-4.3, 3.0, -5.9), (-.8, .4, .5), 9, 3.0, .9); growth((4.3, -3.2, -5.9), (.7, -.5, .7), 9, 3.4, .9); growth((-4.2, -4.6, -5.9), (-.4, -.6, .5), 6, 2.0, .7); growth((3.9, 4.8, -5.9), (.5, .5, .4), 5, 1.6, .5)
    for i_, n_ in ((3, 7), (0, 5)):
        a = TAU * i_ / 8 + TAU / 16; e = V_(math.cos(a), 0, math.sin(a))
        for yy_ in ((1.5, -3.4) if i_ == 3 else (-1.6, 3.4)): growth(e * (4.1 if abs(yy_) < 2 else 5.0) + V_(0, yy_, 0), e + V_(0, yy_ * .12, 0), n_, 2.1, .5)
    b.shine = dict(Primary=(.3, .38), Secondary=(.55, .34), Accent=(.92, .26), Detail=(.85, .3), Foam=(.35, .12), Gold=(.55, .28), Copper=(.9, .3))


    # the endless mirror: frames that get smaller and smaller until they are one point of light, on both faces
    hole_ = b.node("hole", (0, 0, 0), None, 0).mesh["Glow"]
    NR, NA = 44, 8
    for side in (1, -1):
        rows = []
        for i in range(NR + 1):
            r = 3.05 * (1 - i / NR) + .02
            rows.append([hole_.verts.new((math.cos(TAU * j / NA + TAU / 16) * r / math.cos(TAU / 16), side * (.2 + .25 * (i / NR)), math.sin(TAU * j / NA + TAU / 16) * r / math.cos(TAU / 16))) for j in range(NA)])
        for i in range(NR):
            for j in range(NA):
                q_ = [rows[i][j], rows[i + 1][j], rows[i + 1][(j + 1) % NA], rows[i][(j + 1) % NA]]
                hole_.faces.new(q_ if side > 0 else q_[::-1])
    return b
