"""GodBlink, "PillarOfLight". God blink, "Pillar of Light". A column whose stone has come away: the light inside still stands. An attic base on the mech, three broken drums, gold rings, an Ionic capital adrift. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(Primary="#a89d88", Secondary="#0650b8", Accent="#f0c25a", Hardware="#15141a", Detail="#a8782f", Gold="#d99a22", Ivory="#cdc3ab", Copper="#c9863f", Red="#c81f18")
MESHES = {
    "Accent.HaloA": [("ring*", None)],
    "Primary.HaloB": [("drum*", None), ("crumb*", None)],
    "Primary": [("*", ("Primary", "Ivory"))],
    "Secondary": [("*", ("Secondary", "Hardware", "Foam", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#fff0c8"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def beam(point, _facing):
    """The column of light: white streaks that rise through a warm one, with blue between them."""
    a = math.atan2(point.y, point.x)
    s = 0.5 + 0.5 * noise.noise(Vector((math.cos(a) * 2.6, math.sin(a) * 2.6, point.z * 0.45)))
    if s > 0.56:
        return 1.0
    if s < 0.42:
        return (0.45, 0.75, 1.0)
    return (1.0, 0.82, 0.52)


SHADES = {"Glow": beam}


def rock(p, place, center, size, seed, ch="Rock", sub=3):
    """A piece of a meteorite: scooped out by its fall, not round."""
    r = random.Random(seed); dents = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.12, .34), r.uniform(.35, .75)) for _ in range(13)]
    for v in bmesh.ops.create_icosphere(p.mesh[ch], subdivisions=sub, radius=1)["verts"]:
        d = v.co.normalized(); k = 1.0
        for n, deep, wide in dents:
            x = (d - n).length / wide
            if x < 1: k -= deep * (1 - x * x)
        k = min(k, .98); q = [max(-.82, min(.82, d[i] * k * 1.12)) for i in range(3)]; v.co = place @ (Vector(center) + Vector([q[i] * size[i] for i in range(3)]))


def glyph(q, ch, at, rr, w, h, r): # a sign of a few strokes on a grid of 3 x 4 points. `at` turns its x and y into a place
    pts = [(x, y) for x in (0, 1, 2) for y in range(4)]; st = [((1, 0), (1, 3))] if rr.random() < .55 else [((0, 0), (0, 3))]
    for _ in range(rr.choice((2, 2, 3))): a, c = rr.sample(pts, 2); st.append((a, c))
    for a, c in st: q.horn(ch, [at((p[0] - 1) / 2 * w, (p[1] - 1.5) / 3 * h) for p in (a, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), c)], [r, r * 1.15, r * .8], 5)


def build():
    b = Remake("GodBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    rr = random.Random(11); V_ = lambda x, y, z: Vector((x, y, z))
    ER = lambda a, r, z=0: V_(math.cos(a) * r, math.sin(a) * r, z)
    def lathe(q, ch, prof, n=40, o=V_(0, 0, 0), sq=False):
        """A ring around the z axis from (z, r) points."""
        q.loft(ch, FLAT, [[tuple(ER(TAU * i / n + (TAU / n / 2 if sq else 0), r, z) - o) for i in range(n)] for z, r in prof + prof[:1]], False)
    def sector(q, ch, a0, a1, r0, r1, z0, z1, n=10, o=V_(0, 0, 0), jag=0, seed=1, c=.1, flute=0, nz=1):
        """A piece of a hollow drum: flutes outside, broken ends."""
        d = random.Random(seed); levels = [z0, z0 + c] + [z0 + (z1 - z0) * k / nz for k in range(1, nz)] + [z1 - c, z1]
        wob = [(d.uniform(-jag, jag), d.uniform(-jag, jag)) for _ in levels]; wob[1] = wob[0]; wob[-2] = wob[-1]; rings = []
        for li, z in enumerate(levels):
            b0, b1 = a0 + wob[li][0], a1 + wob[li][1]; cut = c if li in (0, len(levels) - 1) else 0; out = []
            for i in range(n + 1):
                a = b0 + (b1 - b0) * i / n; fl = flute * abs(math.sin(a * 10)) ** .7 if flute else 0; out.append(tuple(ER(a, r1 - fl - cut, z) - o))
            out += [tuple(ER(b1 + (b0 - b1) * i / n, r0 + cut, z) - o) for i in range(n + 1)]
            rings.append(out)
        q.loft(ch, FLAT, rings)
    def radial(a, r, z, o=V_(0, 0, 0)): return face(ER(a, r, z) - o, V_(-math.sin(a), math.cos(a), 0), V_(0, 0, 1), ER(a, 1))
    def flatz(a, r, z, o=V_(0, 0, 0), down=False): return face(ER(a, r, z) - o, ER(a, 1), ER(a + math.pi / 2, 1), V_(0, 0, -1 if down else 1))
    def gem(q, f, w, h, o_=0):
        q.slab("Gold", f, [(0, -h * 1.45), (w * 1.5, 0), (0, h * 1.45), (-w * 1.5, 0)], .14, .05); q.slab("Secondary", f @ Matrix.Translation((0, 0, .1)), [(0, -h), (w, 0), (0, h), (-w, 0)], .2, .09)
    # ---- the foot and the attic base
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.2, -5.2, 5.2, 5.2, 1.7), .55, .16)
    for i in range(8): p.bolt(frame(ER(TAU * i / 8 + TAU / 16, 4.9, -6.45), X, Y), 0, 0, 0, .25)
    p.slab("Hardware", frame((0, 0, -6.45), X, Y), box(-4.75, -4.75, 4.75, 4.75, .8), .4, .1)
    p.slab("Primary", frame((0, 0, -6.45), X, Y), box(-4.55, -4.55, 4.55, 4.55, .7), 1.0, .2)
    p.slab("Ivory", frame((0, 0, -5.52), X, Y), box(-4.5, -4.5, 4.5, 4.5, .68), .16, .05); p.band("Gold", frame((0, 0, -5.52), X, Y), box(-4.72, -4.72, 4.72, 4.72, .75), 0, .34, .08, .18)
    p.slab("Gold", frame((0, 0, -6.47), X, Y), box(-4.72, -4.72, 4.72, 4.72, .75), .16, .05)
    for i in range(4): # each face of the plinth: an enamel field with an inscription in gold, gems at the ends
        a = TAU * i / 4; f = radial(a, 4.55, -5.93); p.slab("Gold", f, box(-3.0, -.38, 3.0, .38, .16), .1, .03); p.slab("Secondary", f, box(-2.82, -.28, 2.82, .28, .12), .16, .04)
        for k in range(9): glyph(p, "Gold", lambda x, y, k=k, f=f: f @ Vector((-2.4 + k * .6 + x, y, .19)), rr, .32, .36, .04)
        for x in (-3.5, 3.5): gem(p, f @ Matrix.Translation((x, 0, 0)), .22, .25)
    for i in range(4): # corner claws of dark bronze hold the base, each with a lantern
        a = TAU * i / 4 + TAU / 8; e = ER(a, 1); t = ER(a + math.pi / 2, 1)
        p.slab("Detail", face(e * 4.55, e, V_(0, 0, 1), t) @ Matrix.Translation((0, 0, -.4)), [(-.2, -7.0), (1.5, -7.0), (1.5, -6.3), (.75, -5.9), (.75, -5.1), (.3, -4.7), (-1.0, -4.7), (-1.0, -5.3), (-.2, -5.5)], .8, .12)
        p.bolt(frame(e * 5.55 + V_(0, 0, -6.3), t, e), 0, 0, 0, .28)
        c0 = e * 4.6 + V_(0, 0, -4.75); spun(p, "Gold", c0, c0 + V_(0, 0, .35), [(0, .4), (1, .5)], 8); spun(p, "Gold", c0 + V_(0, 0, 1.3), c0 + V_(0, 0, 1.95), [(0, .55), (.3, .5), (.7, .14), (.85, .24), (1, .05)], 8)
        for k in range(4): w_ = ER(a + TAU * k / 4 + TAU / 8, .4); spun(p, "Gold", c0 + w_ + V_(0, 0, .3), c0 + w_ + V_(0, 0, 1.35), [(0, .07), (1, .07)], 6)
    lathe(p, "Ivory", [(-5.4, 2.0), (-5.4, 3.9), (-5.2, 4.35), (-4.9, 4.45), (-4.6, 4.3), (-4.45, 3.85), (-4.45, 2.0)], 48)
    lathe(p, "Gold", [(-4.5, 3.4), (-4.5, 3.95), (-4.34, 3.95), (-4.34, 3.4)], 48)
    lathe(p, "Secondary", [(-4.36, 3.0), (-4.36, 3.6), (-4.2, 3.42), (-3.98, 3.36), (-3.76, 3.45), (-3.62, 3.62), (-3.62, 3.0)], 48)
    lathe(p, "Gold", [(-3.66, 3.0), (-3.66, 3.78), (-3.5, 3.78), (-3.5, 3.0)], 48)
    lathe(p, "Primary", [(-3.52, 2.1), (-3.52, 3.6), (-3.36, 3.82), (-3.14, 3.82), (-2.98, 3.6), (-2.98, 2.1)], 48)
    for i in range(28): a = TAU * i / 28; p.slab("Gold", radial(a, 3.79, -3.25), box(-.13, -.2, .13, .2, .11), .14, .05)
    # the mouth of the light: a dark bronze collar with teeth and a gold lens ring
    lathe(p, "Hardware", [(-3.0, 1.75), (-3.0, 3.05), (-2.72, 3.05), (-2.55, 2.75), (-2.55, 1.75)], 40)
    lathe(p, "Gold", [(-2.6, 1.72), (-2.6, 2.1), (-2.38, 2.02), (-2.3, 1.82), (-2.3, 1.72)], 40)
    for i in range(16): a = TAU * i / 16; p.slab("Detail", flatz(a, 2.45, -2.56), box(-.18, -.2, .45, .2, .09), .26, .07); p.rivet(flatz(a + TAU / 32, 2.78, -2.62), 0, 0, 0, .13)
    for i in range(4): a = TAU * i / 4; braid(p, [ER(a + .5, 3.3, -5.0), ER(a + .38, 4.6, -4.25), ER(a + .1, 4.45, -3.0), ER(a, 2.95, -2.85)], .17, "Gold", "Hardware")
    # ---- the three drums, each come apart in three pieces around a dark liner that is still on them
    drums = []
    for k, (z0, z1, turn, out, R) in enumerate(((-1.95, -.3, .25, .9, 3.95), (.55, 2.2, 1.35, 1.6, 3.75), (3.05, 4.15, .7, 1.0, 3.45))):
        cuts = [turn + TAU * i / 3 + rr.uniform(-.2, .2) for i in range(3)]
        for i in range(3):
            a0, a1 = cuts[i] + .3, cuts[(i + 1) % 3] + (TAU if i == 2 else 0) - .3; am = (a0 + a1) / 2; off = ER(am, out * rr.uniform(.6, 1.15), rr.uniform(-.14, .14)); o = ER(am, 2.5, (z0 + z1) / 2)
            name = f"drum{k}_{i}"; q = b.node(name, tuple(o + off), soft=0); drums.append([name, am, k])
            sector(q, "Primary", a0, a1, 2.35, R, z0, z1, 36, o, .1, k * 7 + i, .12, 0, 2)
            aa = a0 + .14
            while aa < a1 - .12: # the flutes: rounded ribs with sharp shadows between them
                if abs(aa - am) > .23: spun(q, "Ivory", ER(aa, R - .02, z0 + .24) - o, ER(aa, R - .02, z1 - .24) - o, [(0, .03), (.06, .15), (.94, .15), (1, .03)], 8)
                aa += .1
            for z, sg in ((z0, 1), (z1, -1)): sector(q, "Hardware", a0 + .03, a1 - .03, R - .45, R + .06, z + sg * .22 - .1, z + sg * .22 + .1, 20, o, 0, 1, .04)
            sector(q, "Secondary", a0 + .04, a1 - .04, R - .2, R + .03, z0 + .3, z0 + .55, 20, o, 0, 1, .03)
            sector(q, "Hardware", a0 + .1, a1 - .12, 1.95, 2.4, z0 + .14, z1 - .14, 8, o, .08, k + i, .06)
            for z, sg in ((z0, -1), (z1, 1)):
                sector(q, "Primary", a0 + .04, a1 - .04, R - .55, R + .08, z - .13 + sg * .04, z + .13 + sg * .04, 22, o, .04, k + i, .06)
                sector(q, "Ivory", a0 + .14, a1 - .14, 2.5, R - .55, z + sg * .02 - .08, z + sg * .02 + .08, 10, o, 0, 1, .03)
                for u in (.22, .78): # sockets and bronze pins that once held drum to drum
                    a = a0 + (a1 - a0) * u; c0 = ER(a, (2.5 + R - .5) / 2, z + sg * .08) - o; spun(q, "Detail", c0, c0 + V_(0, 0, sg * .14), [(0, .26), (1, .22)], 8); spun(q, "Gold", c0, c0 + V_(0, 0, sg * .42), [(0, .12), (.8, .12), (1, .07)], 8)
                for u in (.1, .5, .9): a = a0 + (a1 - a0) * u; q.rivet(radial(a, R + .07, z + sg * .04, o), 0, 0, 0, .13, True)
            f = radial(am, R - .04, (z0 + z1) / 2, o); h = (z1 - z0) / 2 - .3; w = .62
            if (i + k) % 3 == 0: # an enamel shield with a sign
                q.slab("Gold", f, box(-w - .14, -h, w + .14, h, .28), .18, .05); q.slab("Secondary", f, box(-w, -h + .14, w, h - .14, .2), .25, .05); glyph(q, "Gold", lambda x, y, f=f: f @ Vector((x, y, .29)), rr, .6, h * 1.1, .07)
            elif (i + k) % 3 == 1: # a butterfly clamp over a crack
                q.slab("Detail", f, [(-.95, -.36), (-.35, -.13), (.35, -.13), (.95, -.36), (.95, .36), (.35, .13), (-.35, .13), (-.95, .36)], .24, .06); [q.bolt(f, x, 0, .24, .13) for x in (-.7, .7)]
            else: gem(q, f, .3, .42); [q.slab("Gold", f @ Matrix.Translation((x, 0, 0)), box(-.07, -h, .07, h, .03), .14, .03) for x in (-.8, .8)]
            for u, sg in ((0, -1), (1, 1)): # bronze straps on the broken faces
                a = a0 + .02 if u == 0 else a1 - .02
                for zz in (z0 + .5, z1 - .5): spun(q, "Detail", ER(a - sg * .06, 2.75, zz) - o, ER(a + sg * .1, 2.75, zz) - o, [(0, .13), (.8, .13), (1, .08)], 8)
        for i in range(2): # crumbs that came off
            q = b.node(f"crumb{k}_{i}", tuple(ER(cuts[i] + rr.uniform(-.1, .1), R + rr.uniform(.4, 1.3), rr.uniform(z0, z1))), soft=0); rock(q, Matrix.Rotation(rr.random() * 6, 4, (1, 1, 0)), (0, 0, 0), (rr.uniform(.3, .55),) * 3, k * 5 + i, "Primary", 1)
    # ---- the capital, lifted off: a collar of beads, four scrolls and a slab with a hole that the light goes through
    c = b.node("capital", (0, 0, 5.5), soft=0); o = V_(0, 0, 5.5)
    lathe(c, "Gold", [(4.55, 2.0), (4.55, 2.9), (4.72, 2.9), (4.72, 2.0)], 40, o)
    lathe(c, "Hardware", [(4.3, 2.0), (4.3, 2.55), (4.58, 2.55), (4.58, 2.0)], 40, o)
    lathe(c, "Primary", [(4.7, 2.0), (4.7, 2.75), (5.05, 2.9), (5.4, 3.5), (5.6, 3.55), (5.6, 2.0)], 40, o)
    for i in range(22): a = TAU * i / 22; spun(c, "Gold", ER(a, 2.95, 5.02) - o, ER(a, 3.45, 5.42) - o, [(0, .05), (.4, .2), (.8, .16), (1, .03)], 8)
    for sg in (1, -1):
        for sx in (1, -1):
            cx, cz = sx * 3.9, 5.05
            def spiral(yy, r0, turns): return [V_(cx + sx * math.cos(math.pi / 2 - u * turns * TAU) * r0 * (1 - .78 * u), yy, cz + math.sin(math.pi / 2 - u * turns * TAU) * r0 * (1 - .78 * u)) - o for u in [j / 40 for j in range(41)]]
            spun(c, "Ivory", V_(cx, sg * 2.1, cz) - o, V_(cx, sg * 2.9, cz) - o, [(0, 1.02), (.9, 1.02), (1, .9)], 28)
            pipe(c, "Gold", spiral(sg * 2.95, 1.0, 2.1), lambda u: .17 * (1 - .5 * u), 8, 1)
            spun(c, "Secondary", V_(cx, sg * 2.85, cz) - o, V_(cx, sg * 3.12, cz) - o, [(0, .26), (.5, .26), (1, .12)], 12)
        c.slab("Primary", frame(V_(0, sg * 2.45, 5.55) - o, X, Z) if sg < 0 else face(V_(0, sg * 2.45, 5.55) - o, V_(1, 0, 0), V_(0, 0, 1), V_(0, 1, 0)), [(-3.9, -.5), (-2.4, -.15), (2.4, -.15), (3.9, -.5), (3.9, .5), (-3.9, .5)], .4, .1)
    for sx in (1, -1): # the rolls along the sides, tied in the middle
        spun(c, "Primary", V_(sx * 3.9, -2.15, 5.05) - o, V_(sx * 3.9, 2.15, 5.05) - o, [(0, .98), (.3, .72), (.5, .66), (.7, .72), (1, .98)], 24)
        for y in (-1.5, -.2, .2, 1.5): r_ = .74 if abs(y) < 1 else .9; spun(c, "Gold", V_(sx * 3.9, y - .11, 5.05) - o, V_(sx * 3.9, y + .11, 5.05) - o, [(0, r_), (.5, r_ + .08), (1, r_)], 24)
    def abacus(q, ch, half, hole, z0, z1, cut):
        n = 48; rings = []
        def edge(a, h): x, y = math.cos(a), math.sin(a); s = h / max(abs(x), abs(y), (abs(x) + abs(y)) / (2 - cut / h)); return (x * s, y * s)
        for z, r, inner in ((z0, half - .12, False), (z0 + .12, half, False), (z1 - .12, half, False), (z1, half - .12, False), (z1, hole, True), (z0, hole, True), (z0, half - .12, False)):
            rings.append([tuple(V_(*((math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r) if inner else edge(TAU * i / n, r)), z) - o) for i in range(n)])
        q.loft(ch, FLAT, rings, False)
    for i in range(4):
        a = TAU * i / 4; f = radial(a, 4.6, 6.22, o); c.slab("Secondary", f, box(-3.1, -.2, 3.1, .2, .08), .1, .03)
    abacus(c, "Primary", 4.55, 1.95, 5.95, 6.5, .9); abacus(c, "Gold", 4.72, 1.95, 6.46, 6.66, .95); abacus(c, "Ivory", 4.2, 2.3, 6.62, 6.9, .8)
    lathe(c, "Gold", [(6.6, 1.9), (6.6, 2.4), (6.95, 2.3), (7.02, 2.0), (7.02, 1.9)], 40, o)
    for i in range(4):
        a = TAU * i / 4; f = radial(a, 4.55, 6.22, o); [gem(c, f @ Matrix.Translation((x, 0, 0)), .13, .15) for x in (-2.4, 0, 2.4)]
        e = ER(a + TAU / 8, 4.4, 6.9) - o; spun(c, "Gold", e, e + V_(0, 0, .2), [(0, .42), (1, .3)], 8); c.bolt(frame(e + V_(0, 0, .2), X, Y), 0, 0, 0, .16)
    # ---- gold rings that turn around the light
    for k, (R, z, tilt, az) in enumerate(((6.35, .1, .16, .4), (5.75, 2.65, -.24, 2.0))):
        q = b.node(f"ring{k}", (0, 0, z), soft=0); o = V_(0, 0, z)
        for i in range(3):
            a0 = az + TAU * i / 3; a1 = a0 + TAU / 3 - .16
            sector(q, "Gold", a0, a1, R - .24, R + .08, z - .14, z + .14, 22, o, 0, 1, .09); sector(q, "Secondary", a0 + .2, a1 - .2, R + .06, R + .2, z - .09, z + .09, 18, o, 0, 1, .03)
            sector(q, "Detail", a0 + .05, a1 - .05, R - .46, R - .3, z - .09, z + .09, 16, o, 0, 1, .03)
            for u in (.07, .93): a = a0 + (a1 - a0) * u; f = radial(a, R - .12, z, o); q.slab("Ivory", f, box(-.34, -.34, .34, .34, .14), .46, .08); gem(q, f @ Matrix.Translation((0, 0, .46)), .14, .2)
            for u in (.5,): a = a0 + (a1 - a0) * u; spun(q, "Gold", ER(a, R - .12, z + .16) - o, ER(a, R - .12, z + .46) - o, [(0, .14), (.5, .18), (1, .07)], 8); spun(q, "Gold", ER(a, R - .12, z - .16) - o, ER(a, R - .12, z - .46) - o, [(0, .14), (.5, .18), (1, .07)], 8)
            a = a1 + .08; q.ball("Gold", ER(a, R - .12, z) - o, .3, 10)
    b.spots["drums"] = drums
    for n_ in b.nodes: n_[1].bevel = 0
    b.shine = dict(Primary=(.02, .6), Ivory=(.02, .62), Secondary=(.1, .3), Accent=(.95, .24), Gold=(.92, .34), Detail=(.85, .36), Hardware=(.7, .42))


    # the light that was inside the column
    col_ = b.node("light", (0, 0, 0), None, 0).mesh["Glow"]
    NH, NA = 60, 20
    rows = [[col_.verts.new((math.cos(TAU * j / NA) * r, math.sin(TAU * j / NA) * r, z)) for j in range(NA)] for z, r in ((-2.5 + 8.6 * i / NH, .62 - .14 * (i / NH)) for i in range(NH + 1))]
    for i in range(NH):
        for j in range(NA):
            col_.faces.new((rows[i][j], rows[i][(j + 1) % NA], rows[i + 1][(j + 1) % NA], rows[i + 1][j]))
    return b
