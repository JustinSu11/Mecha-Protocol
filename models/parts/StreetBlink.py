"""StreetBlink, "Shortcut". Shortcut, rarity 3. A torn out piece of street with an open manhole that leads somewhere. The opening faces a slant, forward and away from the mech, which is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#f26a14", Secondary="#8e8a86", Accent="#f4efe2", Hardware="#19181b", Detail="#77757c", Rock="#56535e", Red="#c92c1c", Gold="#d9a63e", Copper="#a5532f", Ivory="#ece6d6", Foam="#1f8f8a")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#e6c684"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def sheet(b, rows, back):
    """Faces of light between rings of points, each ring inside the one before it. It is a thin shell, with its far side `back`
    from each point, so that the near side looks at the viewer. It is a node of its own, which nothing gets trimmed from."""
    q = b.node("hole", (0, 0, 0), None, 0)
    q.trim_hidden = lambda: 0
    bm = q.mesh["Glow"]
    made = [[bm.verts.new(v) for v in row] for row in rows]
    made += [[bm.verts.new(v + back(v)) for v in row] for row in reversed(rows)]
    for one, two in zip(made, made[1:] + made[:1]):
        n = len(one)
        for i in range(n):
            bm.faces.new((one[i], one[(i + 1) % n], two[(i + 1) % n], two[i]))


def shaft(point, _facing):
    """The hole goes down much further than the part: brick rings get brighter toward a pale green light far below. The arrows
    and the beacon glow evenly."""
    n = Vector((0, math.sin(math.radians(50)), math.cos(math.radians(50))))
    d = point - Vector((0, 1.0, 0.9))
    h = d.dot(n)
    across = d - n * h
    r = across.length
    if r > 3.84 or not -1.5 < h < 0.2:
        return 1.0
    deep = min(1, max(0, (3.8 - r) / 3.2))
    if deep > 0.84:
        swirl = 0.5 + 0.5 * noise.noise(point * 1.5)
        return (0.08 + 0.22 * swirl, 0.42 + 0.3 * swirl, 0.55 + 0.35 * swirl)
    a = math.atan2(across.x, across.dot(n.cross(Vector((1, 0, 0)))))
    row = int(deep * 8)
    mortar = (deep * 8) % 1 < 0.34 or (a * 4.2 + row * 0.5) % 1 < 0.18
    tone = 0.8 + 0.35 * noise.noise(Vector((row * 3.1, int(a * 4.2 + row * 0.5) * 1.7, 0.5)))
    stops = ((0, (0.14, 0.09, 0.06)), (0.4, (0.34, 0.23, 0.12)), (0.68, (0.62, 0.47, 0.22)), (0.83, (0.55, 0.52, 0.32)), (1, (0.2, 0.6, 0.6)))
    for (x0, c0), (x1, c1) in zip(stops, stops[1:]):
        if deep <= x1:
            t = (deep - x0) / (x1 - x0)
            color = [u + (v - u) * t for u, v in zip(c0, c1)]
            break
    dim = (0.2 if mortar else 1.0) * tone
    return tuple(min(1, c * dim) for c in color)


SHADES = {"Glow": shaft}


def build():
    b = Remake("StreetBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V_ = Vector
    rn = random.Random(7)
    S, Cn = math.sin(math.radians(50)), math.cos(math.radians(50)); N = V_((0, S, Cn)); DN = V_((0, Cn, -S)); O = V_((0, 1.0, .9)); UP = V_((0, 0, 1))
    M = frame(O, (1, 0, 0), DN)   # a right, b down the slope, h out of the street
    at = lambda a, b_, h=0: M @ V_((a, b_, h))
    pol = lambda ang, r, h=0: at(math.cos(ang) * r, math.sin(ang) * r, h)
    R = 3.8
    def ringz(q, ch, prof, n=48): q.loft(ch, M, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, h) for i in range(n)] for h, r in prof + prof[:1]], False)
    def sector(q, ch, a0, a1, r0, r1, h0, h1, c=.08, n=4):
        out = [(math.cos(a0 + (a1 - a0) * i / n) * r1, math.sin(a0 + (a1 - a0) * i / n) * r1) for i in range(n + 1)] + [(math.cos(a1 - (a1 - a0) * i / n) * r0, math.sin(a1 - (a1 - a0) * i / n) * r0) for i in range(n + 1)]
        q.slab(ch, M @ Matrix.Translation((0, 0, h0)), out, h1 - h0, c, True)
    def disc(q, ch, a, b_, r, n=28, c=.1): a, b_ = V_(a), V_(b_); L = (b_ - a).length; k = min(c / L, .3); spun(q, ch, a, b_, [(0, r - c), (k, r), (1 - k, r), (1, r - c)], n)
    # ---- the way down: brick rings that get narrow and bright, painted with light
    turn = lambda r, h: [pol(TAU * i / 56, r, h) for i in range(56)]
    sheet(b, [turn(R - .02 - (R - .55) * (i / 30) ** .9, .12 - 1.37 * (i / 30) ** .8) for i in range(31)] + [turn(.05, -1.25)], lambda v: -N * .06)
    for x in (-1.0, 1.0):
        pipe(p, "Accent", [at(x, -R + .15, .2), at(x * .55, -1.1, -.75)], .13, 6, 1)
    for i in range(5):
        t = i / 4.6
        pipe(p, "Accent", [at(-1.0 + .45 * t, -R + .15 + (R - 1.25) * t, .2 - .95 * t), at(1.0 - .45 * t, -R + .15 + (R - 1.25) * t, .2 - .95 * t)], .09, 6, 1)
    # ---- the cast iron frame: a deep ring with a seat, a flange with bolts and a raised pattern
    ringz(p, "Hardware", [(-1.3, R), (.15, R), (.15, R + .32), (.55, R + .38), (.55, R + .95), (.3, R + 1.1), (.3, R + 1.5), (-.1, R + 1.6), (-1.3, R + 1.5)])
    ringz(p, "Detail", [(.1, R - .04), (.24, R - .04), (.24, R + .3), (.1, R + .3)])
    for i in range(36):
        a = TAU * i / 36; sector(p, "Detail", a - .045, a + .045, R + .48, R + .9, .5, .66 if i % 2 else .6, .03, 1)
    for i in range(12): a = TAU * (i + .5) / 12; p.bolt(M, math.cos(a) * (R + 1.3), math.sin(a) * (R + 1.3), .28, .19)
    # ---- the street: slabs of asphalt around the frame, broken at the edge, a second layer of gravel and concrete under it
    NS = 11; angs = [TAU * i / NS + .14 + rn.uniform(-.08, .08) for i in range(NS)]; rads = [rn.uniform(6.2, 6.75) for i in range(NS)]
    for i in range(NS):
        a0, a1 = angs[i], angs[(i + 1) % NS] + (TAU if i == NS - 1 else 0); r0 = R + 1.55; rr1, rr2 = rads[i], rads[(i + 1) % NS]; am = (a0 + a1) / 2
        pl = [(math.cos(a0 + .035) * r0, math.sin(a0 + .035) * r0), (math.cos(a0 + .03) * rr1, math.sin(a0 + .03) * rr1), (math.cos(a0 + (a1 - a0) * .4) * (rr1 + .3), math.sin(a0 + (a1 - a0) * .4) * (rr1 + .3)), (math.cos(am + .08) * (rr1 - .25), math.sin(am + .08) * (rr1 - .25)), (math.cos(a1 - .03) * rr2, math.sin(a1 - .03) * rr2), (math.cos(a1 - .035) * r0, math.sin(a1 - .035) * r0), (math.cos(am) * r0, math.sin(am) * r0)]
        lift = rn.uniform(-.1, .14)
        p.slab("Rock", M @ Matrix.Translation((0, 0, -.6 + lift)), pl, .72, .12, True)
        p.slab("Secondary", M @ Matrix.Translation((0, 0, -1.3)), [(x * .93, y * .93) for x, y in pl], .72, .16, True)
        for k in range(34):   # gravel in the asphalt
            a = rn.uniform(a0 + .1, a1 - .1); r = rn.uniform(r0 + .2, rr1 - .3); q = pol(a, r, .12 + lift)
            p.turned("Detail" if k % 4 == 0 else "Rock", q - N * .06, q + N * rn.uniform(.05, .1), [(0, rn.uniform(.09, .17)), (1, .04)], 5)
        for k in range(3):   # broken lumps at the edge
            a = rn.uniform(a0, a1); q = pol(a, (rr1 + rr2) / 2 - .15, rn.uniform(-1.1, -.3)); p.boulder("Rock" if k else "Secondary", q, (.45, .4, .38))
        if i in (0, 5, 8): sector(p, "Accent", a0 + .08, a1 - .08, R + 1.66, R + 2.25, .1, .24 + lift, .02)   # road paint
        if i in (2, 4, 7, 10): [sector(p, "Gold", a0 + .06, a1 - .06, R + d_, R + d_ + .22, .1, .23 + lift, .02, 3) for d_ in (1.75, 2.15)]
    # ---- ten arrow lamps around the rim, each in an iron housing, pointing into the hole
    for i in range(10):
        a = TAU * i / 10 + .31; f = frame(pol(a, R + 2.15, .25), M.to_3x3() @ V_((-math.sin(a), math.cos(a), 0)), M.to_3x3() @ V_((-math.cos(a), -math.sin(a), 0)))
        if f.to_3x3().col[2].dot(N) < 0: f = frame(pol(a, R + 2.15, .25), -(M.to_3x3() @ V_((-math.sin(a), math.cos(a), 0))), M.to_3x3() @ V_((-math.cos(a), -math.sin(a), 0)))
        p.slab("Hardware", f, [(-.82, -.7), (.82, -.7), (.82, .2), (.2, .92), (-.2, .92), (-.82, .2)], .34, .09)
        for x, y in ((-.6, -.48), (.6, -.48)): p.bolt(f, x, y, .34, .1)
        lm = b.node("lamp%d" % i, (0, 0, 0)); lm.slab("Glow", f @ Matrix.Translation((0, 0, .3)), [(-.55, -.34), (0, -.06), (.55, -.34), (.55, .08), (0, .68), (-.55, .08)], .2, .04)
    # ---- the ladder comes out of the hole: two rails that hook over the upper rim, rungs between them
    for a in (-1.15, 1.15):
        pipe(p, "Primary", [at(a, -2.75, -1.0), at(a, -2.9, .9), at(a, -3.3, 2.1), at(a, -4.15, 2.35), at(a, -4.9, 1.6), at(a, -4.95, .2)], .22, 10, 6)
        for h in (.9, 1.75): q = at(a, -2.9 - (h - .9) * .4, h); spun(p, "Accent", q - N * .2, q + N * .2, [(0, .27), (.2, .32), (.8, .32), (1, .27)], 10)
        disc(p, "Hardware", at(a, -4.95, 0), at(a, -4.95, .55), .48, 10); 
        for k in (-.3, .3): p.bolt(M, a + k, -5.45, .15, .1)
    for h, b_ in ((.25, -2.82), (1.15, -2.98)): pipe(p, "Detail", [at(-1.15, b_, h), at(1.15, b_, h)], .17, 10, 1)
    # ---- the cover, pushed aside: it rests on the rim at a tilt
    CC = at(-1.9, 4.75, 1.1); cu = M.to_3x3() @ V_((1, 0, 0)); cn = (N + cu * -.1 + DN * .12).normalized(); cx = cn.cross(DN).normalized(); cy = cn.cross(cx)
    if cy.dot(DN) < 0: cy = -cy; cx = -cx
    K = frame(CC, cx, cy)
    if K.to_3x3().col[2].dot(N) < 0: K = frame(CC, -cx, cy)
    def kr(ch, prof, n=44): p.loft(ch, K, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, h) for i in range(n)] for h, r in prof], True)
    kr("Hardware", [(-.35, 2.9), (-.25, 3.25), (.25, 3.25), (.35, 3.1)])
    tube(p, "Detail", [(.3, 2.68), (.3, 3.06), (.46, 3.0), (.5, 2.76)], 44, K @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    for ring_, count in ((2.25, 18), (1.62, 12)):
        for i in range(count):
            a = TAU * i / count + ring_; f = K @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((ring_, 0, .33)); p.slab("Detail", f, box(-.23, -.2, .23, .2, .09), .15, .04)
    tube(p, "Primary", [(.33, .98), (.33, 1.2), (.46, 1.16), (.46, 1.02)], 32, K @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    for k, (x, w) in enumerate(((-.55, .26), (-.15, .14), (.22, .2), (.58, .14))): p.slab("Detail", K @ Matrix.Translation((x, 0, .33)), box(-w / 2, -.42, w / 2, .42, .05), .17, .03)
    for s in (-1, 1): p.slab("Rock", K @ Matrix.Translation((0, s * 2.72, .3)), box(-.45, -.15, .45, .15, .14), .09, .02)
    # a pry hook left in one pick hole
    h0 = K @ V_((0, 2.72, .4)); pipe(p, "Red", [h0, h0 + cn * .75, h0 + cn * .9 - cy * .7, h0 + cn * .6 - cy * 1.7], .17, 8, 5); e = h0 + cn * .6 - cy * 1.7; disc(p, "Hardware", e - cx * .65, e + cx * .65, .24, 10)
    # ---- under the street: the brick shaft, going back to the mech
    for c in range(6):
        h = -1.45 - c * .82; nb = 20
        for i in range(nb):
            a0 = TAU * (i + .5 * (c % 2)) / nb; sector(p, "Copper", a0 + .02, a0 + TAU / nb - .02, 3.9, 4.35 + rn.uniform(-.05, .09), h - .72, h, .1, 2)
    ringz(p, "Hardware", [(-6.5, 3.55), (-1.3, 3.55), (-1.3, 3.95), (-6.5, 3.95)], 40)
    for h in (-2.3, -4.75):   # iron bands with a clamp on each side
        ringz(p, "Hardware", [(h - .32, 4.3), (h - .32, 4.62), (h - .2, 4.72), (h + .2, 4.72), (h + .32, 4.62), (h + .32, 4.3)], 40)
        for a in (0, math.pi, -math.pi / 2): 
            for s in (-.1, .1): sector(p, "Detail", a + s - .05, a + s + .05, 4.6, 5.15, h - .26, h + .26, .05, 1)
            pipe(p, "Gold", [pol(a - .16, 4.95, h), pol(a + .16, 4.95, h)], .13, 6, 1)
        for i in range(14): a = TAU * i / 14 + .2; q = pol(a, 4.7, h); d = (pol(a, 6, h) - q).normalized(); spun(p, "Detail", q - d * .05, q + d * .18, [(0, .15), (1, .1)], 6)
    ringz(p, "Secondary", [(-7.0, 1.6), (-7.0, 4.0), (-6.75, 4.55), (-6.35, 4.55), (-6.35, 1.6)], 32)
    disc(p, "Hardware", pol(0, 0, -7.25), pol(0, 0, -6.7), 2.0, 24); boltring(p, pol(0, 0, -7.27), (-1, 0, 0), DN, 1.5, 8, .17); disc(p, "Primary", pol(0, 0, -7.5), pol(0, 0, -7.2), .7, 8)
    for i in range(12):
        a = TAU * i / 12 + .1; sector(p, "Hardware", a - .05, a + .05, 2.1, 4.35, -7.2, -6.9, .06, 1); q = pol(a, 3.95, -7.2); spun(p, "Detail", q, q - N * .22, [(0, .19), (1, .14)], 6)
        b_ = a + TAU / 24; q = pol(b_, 2.75, -7.0); spun(p, "Detail", q, q - N * .2, [(0, .14), (1, .1)], 6)
    ringz(p, "Primary", [(-7.18, 3.1), (-6.95, 3.1), (-6.95, 3.4), (-7.18, 3.4)], 40)
    label(p, frame(pol(math.pi / 2, 3.0, -7.2), (1, 0, 0), M.to_3x3() @ V_((0, -1, 0)) if V_((1, 0, 0)).cross(M.to_3x3() @ V_((0, -1, 0))).dot(N) < 0 else M.to_3x3() @ V_((0, 1, 0))), 1.6, .9, "Gold", 3, 8)
    # pipes along the shaft: a steam pipe with a red hand wheel on one side, cables and a junction box on the other
    def side(a, r, h): return pol(a, r, h)
    sp = [side(.1, 4.2, -.9), side(.15, 5.4, -1.8), side(.18, 5.5, -4.6), side(.3, 4.9, -5.9), side(.5, 3.9, -6.6)]; pipe(p, "Detail", sp, .46, 14, 6)
    for q, d in ((sp[1], (sp[2] - sp[1]).normalized()), (sp[2], (sp[2] - sp[1]).normalized())): spun(p, "Hardware", q - d * .28, q + d * .28, [(0, .6), (.2, .76), (.8, .76), (1, .6)], 16); boltring(p, q + d * .29, d.orthogonal().normalized(), d.cross(d.orthogonal()).normalized(), .62, 6, .08)
    m = sp[1].lerp(sp[2], .5); o = (m - pol(0, 0, -3.2)); o = (o - N * o.dot(N)).normalized(); spun(p, "Gold", m, m + o * 1.1, [(0, .34), (1, .24)], 10); w = m + o * 1.15
    u1 = o.orthogonal().normalized(); v1 = o.cross(u1); p.loop("Red", [w + (u1 * math.cos(TAU * i / 24) + v1 * math.sin(TAU * i / 24)) * 1.05 for i in range(24)], .19, 8)
    for i in range(3): a = TAU * i / 3; pipe(p, "Red", [w, w + (u1 * math.cos(a) + v1 * math.sin(a)) * 1.0], .13, 6, 1)
    p.ball("Hardware", w, .3, 10)
    for k, ch in enumerate(("Primary", "Foam", "Hardware")):
        a = math.pi - .28 + k * .17; pipe(p, ch, [pol(a, 4.1, -.9), pol(a, 5.1, -2.0), pol(a + .03, 5.15, -4.4), pol(a, 4.4, -6.0), pol(a, 3.2, -6.9)], .24, 8, 6)
    jb = pol(math.pi - .1, 5.25, -3.4); o = (pol(math.pi - .1, 6, -3.4) - jb).normalized(); f = frame(jb, N, o.cross(N))
    if f.to_3x3().col[2].dot(o) < 0: f = frame(jb, -N, o.cross(N))
    p.slab("Accent", f @ Matrix.Translation((0, 0, -.3)), box(-1.0, -.85, 1.0, .85, .25), .75, .12, True); label(p, f @ Matrix.Translation((0, 0, .45)), 1.3, .8, "Primary", 2, 4)
    # ---- road works: two striped barrier boards at the sides and a warning lamp
    def board(c0, c1, w, outn):
        d = (c1 - c0); L = d.length; d.normalize(); up = outn.cross(d).normalized(); f = frame((c0 + c1) / 2, d, up)
        if f.to_3x3().col[2].dot(outn) < 0: f = frame((c0 + c1) / 2, -d, up)
        p.slab("Accent", f @ Matrix.Translation((0, 0, -.18)), box(-L / 2, -w / 2, L / 2, w / 2, .15), .36, .07, True); n_ = 5; s = L / n_
        for i in range(n_):
            x = -L / 2 + i * s; p.slab("Primary", f @ Matrix.Translation((0, 0, .1)), [(x + .05, -w / 2 + .1), (x + s * .5, -w / 2 + .1), (min(x + s * .95, L / 2 - .05), w / 2 - .1), (x + s * .5, w / 2 - .1)], .14, .02)
        for x in (-L / 2 + .25, L / 2 - .25): p.bolt(f, x, 0, .18, .16)
    for sx in (-1, 1):
        a, c = at(sx * 6.35, -3.3, .9), at(sx * 6.35, 2.3 if sx > 0 else -.3, .9); board(a, c, 1.15, (N + M.to_3x3() @ V_((sx * .35, 0, 0))).normalized())
        for q in (a.lerp(c, .1), a.lerp(c, .9)): pipe(p, "Hardware", [q - N * .1, q - N * 1.3 - M.to_3x3() @ V_((sx * .7, 0, 0))], .2, 8, 1)
    lp = at(4.7, -4.3, .2); disc(p, "Hardware", lp, lp + N * .7, .85, 20); disc(p, "Gold", lp + N * .7, lp + N * .9, .72, 20)
    for i in range(4): a = TAU * i / 4; d = M.to_3x3() @ V_((math.cos(a), math.sin(a), 0)); pipe(p, "Hardware", [lp + N * .85 + d * .66, lp + N * 1.75 + d * .5, lp + N * 2.05], .08, 6, 4)
    be = b.node("beacon", (0, 0, 0)); spun(be, "Glow", lp + N * .85, lp + N * 1.85, [(0, .52), (.55, .5), (.85, .32), (1, .05)], 20)
    # ---- the foot: a bolted plate, a saddle under the shaft and two struts to the lower lip of the street
    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=.14): q.slab(ch, frame((0, 0, z0), (1, 0, 0), (0, 1, 0)), box(x0, y0, x1, y1, c), z1 - z0, min(c, (z1 - z0) / 3, .14), True)
    bx(p, "Hardware", -5.4, 5.4, -5.0, 3.6, -7, -6.4, 1.3)
    for x in (-4.6, 4.6):
        for y in (-3.9, -.7, 2.5): p.bolt(frame((x, y, -6.4), (1, 0, 0), (0, 1, 0)), 0, 0, 0, .34)
    stripes(p, frame((0, 3.6, -6.7), (-1, 0, 0), (0, 0, 1)), 7.6, .46, 11, "Primary", "Hardware")
    for x in (-2.9, 2.9):
        p.slab("Primary", frame((x - .3, 0, 0), (0, 1, 0), (0, 0, 1)), [(-4.3, -6.45), (2.3, -6.45), (2.3, -5.3), (.6, -3.6), (-.7, -4.7), (-2.6, -5.6), (-4.3, -5.5)], .6, .14, True)
        s = 1 if x > 0 else -1
        for y, z in ((-3.6, -5.9), (-1.6, -5.6), (.4, -5.0), (1.6, -5.9)): p.bolt(frame((x + s * .3, y, z), (0, s, 0), (0, 0, 1)), 0, 0, 0, .2)
        a, c = V_((x * 1.35, 2.7, -6.3)), at(x * .95, 4.6, -1.3); p.piston(a, c, .42, .42) if False else None
        pipe(p, "Detail", [a, c], .34, 12, 1); d = (c - a).normalized(); spun(p, "Hardware", a, a + d * 1.9, [(0, .55), (.9, .55), (1, .4)], 14); disc(p, "Gold", c - d * .5, c, .52, 12)
    b.shine = dict(Primary=(.3, .42), Secondary=(.1, .7), Accent=(.15, .4), Hardware=(.65, .45), Detail=(.85, .36), Rock=(.1, .8), Red=(.25, .35), Gold=(.9, .3), Copper=(.15, .7), Ivory=(.1, .35), Foam=(.3, .4))
    b.spots.update(o=list(O), n=list(N), dn=list(DN), r=R, lamp=list(lp + N * 1.35))


    # What reaches out in front comes in a little, so that the part stays in its block.
    for _, part, at, _turn in b.nodes:
        for mesh in part.mesh.values():
            for v in mesh.verts:
                if v.co.y + at.y > 4:
                    v.co.y = 4 + (v.co.y + at.y - 4) * .84 - at.y

    return b
