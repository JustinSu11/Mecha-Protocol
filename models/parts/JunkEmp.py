"""JunkEmp, "CarBattery". Junk EMP, "Car Battery". Four tired batteries strapped around an ignition coil; two jumper clamps hold a bare arc on the free end. Mech at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(Primary="#b3261e", Secondary="#1f5f9e", Accent="#e3a414", Hardware="#141416", Detail="#a7a8ab", Copper="#cf7436", Red="#c81f18", Gold="#f2b51d", Ivory="#e6dfc9", Foam="#2a2b30")
ALL = ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Copper", "Red", "Gold", "Ivory", "Foam", "Void", "Rock")
MESHES = {
    # the two jumper clamps tremble together under the arc
    "Accent.Slide": [("clamp*", ALL)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Detail", "Ivory", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8fe828"


def acid(point, _facing):
    """Acid with darker lanes and pale bubbles, stronger low in the cracks."""
    s = 0.5 + 0.5 * noise.noise(point * 2.8)
    s = min(1, max(0, (s - 0.3) / 0.4))
    b = 1.0 if noise.noise(point * 4.5) > 0.3 else 0.0
    return (0.08 + 0.55 * s * s + 0.35 * b, 0.2 + 0.65 * s + 0.15 * b, 0.05 + 0.2 * s + 0.75 * b)


SHADES = {"Glow": acid}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("JunkEmp", (14, 14, 14), PAINTS, MESHES); p = b.main; rr = random.Random(7)
    ZV = Vector((0, 0, 1))
    def XY(z): return frame((0, 0, z), X, Y)
    def slabz(q, ch, z0, z1, outline, c=.14): q.slab(ch, XY(z0), outline, z1 - z0, c, both=True)
    # ---- the tray it all stands in
    slabz(p, "Hardware", -7, -6.5, [(math.cos(TAU * (i + .5) / 8) * 6.3, math.sin(TAU * (i + .5) / 8) * 6.3) for i in range(8)], .16)
    slabz(p, "Foam", -6.55, -6.15, [(math.cos(TAU * (i + .5) / 8) * 5.7, math.sin(TAU * (i + .5) / 8) * 5.7) for i in range(8)], .1)
    for i in range(8):
        a = TAU * i / 8; e, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        p.bolt(frame(e * 5.55 - ZV * 6.15, X, Y), 0, 0, 0, .22)
        # a lip of angle iron round the tray
        p.slab("Detail" if i % 2 else "Hardware", face(e * 5.62 - ZV * 6.2, t, ZV, e), box(-1.6, -.35, 1.6, .35, .12), .3, .05)
    caps_col = ["Ivory", "Gold", "Ivory", "Red"]
    cols = ["Primary", "Secondary", "Accent", "Foam"]
    term = {}
    for k, a in enumerate((0, math.pi / 2, math.pi, -math.pi / 2)):
        e, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); ch = cols[k]
        P = lambda r, s, z, e=e, t=t: e * r + t * s + ZV * z
        loc = lambda z, e=e, t=t: frame((0, 0, z), e, t)  # outline x is out from the middle, y is along
        top = (.75, -.2, .45, -.65)[k]
        p.slab(ch, loc(-6.2), box(2.85, -2.45, 6.15, 2.45, .4), top + 6.2, .2)
        p.slab("Hardware", loc(-6.2), box(2.8, -2.55, 6.25, 2.55, .45), .55, .12)  # the foot rim of the case
        p.slab(ch, loc(top - .55), box(2.72, -2.58, 6.3, 2.58, .45), .45, .1)      # the sealing lip
        p.slab("Hardware", loc(top - .1), box(2.85, -2.45, 6.15, 2.45, .35), .5, .12)  # the black lid
        p.slab("Hardware", loc(top + .35), box(3.9, -1.9, 5.1, 1.9, .2), .22, .06)
        for j in range(5):  # cell caps with a slot
            c = P(4.5, -1.6 + .8 * j, top + .5)
            if k == 3 and j == 1: spun(p, "Hardware", c, c + ZV * .14, [(0, .28), (1, .26)], 10); continue
            spun(p, caps_col[k], c, c + ZV * .42, [(0, .36), (.35, .36), (.45, .3), (.9, .29), (1, .22)], 10)
            p.slab("Hardware", frame(c + ZV * .4, e, t), box(-.2, -.05, .2, .05), .06, .01)
        for s, pol in ((-1.7, "Red"), (1.7, "Hardware")):  # posts with their clamps
            c = P(5.55, s, top + .4)
            spun(p, pol, c, c + ZV * .16, [(0, .55), (1, .52)], 16); spun(p, "Detail", c + ZV * .1, c + ZV * .85, [(0, .3), (.75, .27), (1, .2)], 12)
            spun(p, "Detail", c + ZV * .28, c + ZV * .6, [(0, .4), (.2, .47), (.8, .47), (1, .4)], 12)
            p.slab("Detail", frame(c + ZV * .3, e, t), box(-.75, -.18, -.2, .18, .06), .28, .04); p.bolt(frame(c + ZV * .58 - e * .55, X, Y), 0, 0, 0, .12)
            term[(k, s)] = c + ZV * .7
        if k in (1, 3):  # a carry handle that stands up, over the caps
            H_ = [P(5.0, -2.2, top + .3), P(5.3, -1.9, top + 1.45), P(5.3, 0, top + 1.75), P(5.3, 1.9, top + 1.45), P(5.0, 2.2, top + .3)]
            pipe(p, "Foam", H_, .2, 8, 5); pipe(p, "Detail", H_[1:4], .34, 6, 5)
            for s in (-2.2, 2.2): p.slab("Detail", loc(top + .3), box(4.6, s - .3, 5.4, s + .3, .1), .4, .06)
        # outer face: ribs, label, warning stripes, a carry strap
        O = lambda s, z, d=0, e=e, t=t: face(e * (6.15 + d) + t * s + ZV * z, t, ZV, e)
        for s in (-2.05, 2.05): p.slab(ch, O(s, -2.75), box(-.2, -3.0, .2, 2.7, .1), .22, .06)
        for s in (-1.35, 1.35):
            for z in (-5.0,): p.slab(ch, O(s, z), box(-.42, -.55, .42, .55, .2), .16, .05)
        if k in (0, 2):
            label(p, O(0, -4.55, .02), 2.0, 1.2, "Ivory", 4, k + 2)
            stripes(p, O(0, -5.7, .03), 3.4, .55, 7)
        else:
            label(p, O(-.55, -5.0, .02), 1.6, 1.5, "Gold", 3, k + 5)
            for i in range(3): p.slab("Hardware", O(1.05, -5.55 + .42 * i, .0), box(-.5, -.12, .5, .12, .08), .16, .03)
        # the crack: a torn hole with glowing acid in it, dark behind, curled flaps at its edge
        q = b.node("acid", (0, 0, 0), None, 0) if k == 0 else acid
        acid = q
        m = 13; d = random.Random(20 + k); pts = []
        for i in range(m):
            g = TAU * i / m; rad = d.uniform(.62, 1.1) if i % 2 else d.uniform(.9, 1.3)
            pts.append((math.cos(g) * rad * 1.25, math.sin(g) * rad * .95))
        W = O(.1, -2.6, -.02)
        p.slab("Hardware", W, [(x * 1.22, y * 1.22) for x, y in pts], .14, .04)
        q.slab("Glow", O(.1, -2.6, .08), pts, .1, .02)
        for i in range(0, m, 2):
            x, y = pts[i]; x2, y2 = pts[(i + 1) % m]
            p.slab(ch, W @ Matrix.Translation((0, 0, .1)), [(x * 1.05, y * 1.05), (x * 1.42, y * 1.42), (x2 * 1.3, y2 * 1.3)], .2 + d.random() * .16, .03)
        for x, L, r_ in ((-.45, 1.5, .17), (.35, .9, .13)):  # acid runs down from it
            pipe(q, "Glow", [W @ Vector((x, -.8, .16)), W @ Vector((x + .06, -.8 - L * .6, .12)), W @ Vector((x, -.8 - L, .12))], lambda u: r_ * (1 - .45 * u), 6, 3); spun(q, "Glow", W @ Vector((x, -.8 - L, .0)), W @ Vector((x, -.8 - L, .26)), [(0, r_ * 1.1), (1, r_ * .6)], 8)
        pts2 = [(-1.5, .25), (-.2, -.05), (1.5, .35)]
        pipe(p, "Hardware", [W @ Vector((x, y, .2)) for x, y in pts2], .09, 6, 1)  # a bar of the inner plates shows across it
        for x in (-.55, .2, .85): pipe(p, "Hardware", [W @ Vector((x, -.75, .15)), W @ Vector((x + .05, .75, .15))], .055, 5, 1)
        for i in (1, 6, 10):  # hairline cracks running away from it
            x, y = pts[i]; pipe(p, "Hardware", [W @ Vector((x * 1.2, y * 1.2, .06)), W @ Vector((x * 1.55 + .2, y * 1.55, .06)), W @ Vector((x * 1.75, y * 1.9 + .2, .05))], lambda u: .07 * (1 - .7 * u), 5, 1)
        # side faces: a moulded rib frame
        for s in (-1, 1):
            S = face(t * s * 2.45 + e * 4.5 - ZV * 2.7, e * -s, ZV, t * s)
            for x in (-1.0, 0, 1.0): p.slab(ch, S, box(x - .18, -2.9, x + .18, 2.3, .08), .14, .04)
    # ---- two ratchet straps hold them together
    def band(q, ch, pts, z0, z1, th):
        n = len(pts); rings = []
        for i in range(n + 1):
            x, y = pts[i % n]; v = Vector((x, y, 0)); o = v.normalized() * th
            rings.append([(x, y, z0), (x + o.x, y + o.y, z0), (x + o.x, y + o.y, z1), (x, y, z1)])
        q.loft(ch, FLAT, rings, caps=False) if False else [q.loft(ch, FLAT, [rings[i], rings[i + 1]]) for i in range(n)]
    R0, H0 = 6.38, 2.55
    loop = [(R0, -H0), (R0, H0), (H0, R0), (-H0, R0), (-R0, H0), (-R0, -H0), (-H0, -R0), (H0, -R0)]
    for z in (-1.35, -4.0):
        band(p, "Gold" if z > -2 else "Red", loop, z - .26, z + .26, .2)
        for x, y in loop:  # steel corner protectors
            v = Vector((x, y, 0)); n = v.normalized(); tn = Vector((-n.y, n.x, 0))
            p.slab("Detail", face(v + n * .12 + ZV * z, tn, ZV, n), box(-.3, -.46, .3, .46, .12), .24, .05); p.rivet(face(v + n * .36 + ZV * z, tn, ZV, n), 0, 0, 0, .13)
        for a in (math.pi / 4, 5 * math.pi / 4):  # the ratchets, on two of the slanted runs
            n = Vector((math.cos(a), math.sin(a), 0)); tn = Vector((-n.y, n.x, 0)); c = n * 6.42 + ZV * z; f = face(c, tn, ZV, n)
            p.slab("Hardware", f, box(-.95, -.42, .95, .42, .12), .3, .06)
            for s in (-.38, .38): p.slab("Detail", f @ Matrix.Translation((0, s, .26)), box(-.75, -.07, .75, .07), .24, .02)
            spun(p, "Detail", c + n * .42 - ZV * .5, c + n * .42 + ZV * .5, [(0, .16), (1, .16)], 8)
            p.slab("Accent", face(c + n * .5 + tn * .35, tn, ZV, n), box(-.1, -.28, 1.0, .28, .1), .18, .05)
    # stitched straps, ribbed cap collars, lid screws and tread on the tray
    for z in (-1.35, -4.0):
        for i in range(8):
            A, C = Vector((*loop[i], z)), Vector((*loop[(i + 1) % 8], z)); d = C - A; n = Vector((d.y, -d.x, 0)).normalized(); n = n if n.dot(A + C) > 0 else -n
            for j in range(int(d.length / .42)):
                for h in (-.13, .13): p.rivet(face(A + d * ((j + .5) / int(d.length / .42)) + n * .2 + ZV * h, d.normalized(), ZV, n), 0, 0, 0, .065)
    for k, a in enumerate((0, math.pi / 2, math.pi, -math.pi / 2)):
        e, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); top = (.75, -.2, .45, -.65)[k]
        for j in range(5):
            c = e * 4.5 + t * (-1.6 + .8 * j) + ZV * (top + .5)
            if not (k == 3 and j == 1): p.loop("Detail", [c + e * math.cos(TAU * i / 14) * .39 + t * math.sin(TAU * i / 14) * .39 + ZV * .08 for i in range(14)], .055, 6)
        for u in (3.15, 5.85):
            for v in (-2.15, -.7, .7, 2.15): p.bolt(frame(e * u + t * v + ZV * (top + .4), X, Y), 0, 0, 0, .11)
        for v in (-1.9, -1.45, -1.0, 1.0, 1.45, 1.9): p.slab("Foam", frame((0, 0, top + .38), e, t), box(3.35, v - .09, 3.75, v + .09, .05), .14, .02)
    for i in range(32):
        a = TAU * (i + .5) / 32; e = Vector((math.cos(a), math.sin(a), 0)); p.slab("Detail", frame(e * 5.0 - ZV * 6.18, e, Vector((-math.sin(a), math.cos(a), 0))), box(-.35, -.09, .35, .09, .05), .12, .02)
    # ---- the four corners between the batteries: two condensers, a meter, a spool of wire
    def corner(a, r=5.0): return Vector((math.cos(a) * r, math.sin(a) * r, 0))
    for a in (math.pi * .25, math.pi * 1.25):  # condensers
        c = corner(a, 4.55)
        spun(p, "Hardware", c - ZV * 6.2, c - ZV * 5.5, [(0, 1.3), (.6, 1.3), (1, 1.1)], 20)
        spun(p, "Detail", c - ZV * 5.6, c - ZV * 1.9, [(0, .98), (.04, 1.1), (.1, 1.0), (.9, 1.0), (.95, 1.12), (1, .9)], 24)
        for z in (-4.9, -2.6): spun(p, "Hardware", c + ZV * z, c + ZV * (z + .34), [(0, 1.02), (.2, 1.18), (.8, 1.18), (1, 1.02)], 24)
        spun(p, "Ivory", c - ZV * 4.3, c - ZV * 2.9, [(0, 1.03), (1, 1.03)], 24)
        spun(p, "Hardware", c - ZV * 1.9, c - ZV * 1.5, [(0, .8), (1, .66)], 18); spun(p, "Copper", c - ZV * 1.55, c - ZV * .7, [(0, .2), (1, .2)], 8); spun(p, "Copper", c - ZV * .9, c - ZV * .65, [(0, .32), (1, .26)], 6)
        pipe(p, "Red", [c - ZV * .7, c * .9 + ZV * 1.2, c * .65 + ZV * 2.9, c.normalized() * 1.5 + ZV * 3.6], .17, 8, 5)
    for a in (math.pi * .75,):  # a voltmeter in a box
        c = corner(a, 4.4); n = c.normalized(); tn = Vector((-n.y, n.x, 0))
        spun(p, "Hardware", c - ZV * 6.2, c - ZV * 3.6, [(0, .5), (1, .5)], 10)
        p.slab("Accent", face(c - n * .2 - ZV * 2.4, tn, ZV, n), box(-1.35, -1.5, 1.35, 1.4, .35), .9, .14)
        gauge(p, face(c + n * .78 - ZV * 2.2, tn, ZV, n), .95, "Detail", "Ivory", 1.1)
        for s in (-.7, 0, .7): spun(p, "Red" if s == 0 else "Detail", c + n * .7 + tn * s - ZV * 3.55, c + n * 1.0 + tn * s - ZV * 3.55, [(0, .2), (1, .17)], 8)
        braid(p, [c - ZV * 1.0, c * .95 + ZV * .9, c * .6 + ZV * 2.4, c.normalized() * 1.5 + ZV * 3.0], .17, "Detail", "Hardware")
    for a in (math.pi * 1.75,):  # a spool of spare copper wire
        c = corner(a, 4.55)
        spun(p, "Hardware", c - ZV * 6.2, c - ZV * 1.0, [(0, .3), (1, .3)], 10)
        for z in (-4.9, -2.0): spun(p, "Foam", c + ZV * z, c + ZV * (z + .35), [(0, 1.25), (.3, 1.38), (.7, 1.38), (1, 1.25)], 20)
        coil(p, "Copper", c - ZV * 4.45, c - ZV * 2.05, .9, 11, .13, 5, 12)
        spun(p, "Copper", c - ZV * 4.5, c - ZV * 2.0, [(0, .8), (1, .8)], 16); p.bolt(frame(c - ZV * .99, X, Y), 0, 0, 0, .34)
        pipe(p, "Copper", [c - ZV * 2.1 + c.normalized() * .9, c * 1.05 - ZV * .6, c * .8 + ZV * 1.3, c.normalized() * 1.5 + ZV * 3.3], .12, 6, 5)
    # ---- the coil in the middle: a can of oil, the winding bare above the batteries, a bakelite tower
    spun(p, "Hardware", -ZV * 6.3, -ZV * 5.6, [(0, 2.6), (1, 2.4)], 32)
    spun(p, "Detail", -ZV * 5.7, ZV * 1.6, [(0, 2.1), (.05, 2.3), (.95, 2.3), (1, 2.1)], 36)
    for z in (-4.5, -1.8, .7): spun(p, "Hardware", ZV * z, ZV * (z + .5), [(0, 2.3), (.2, 2.5), (.8, 2.5), (1, 2.3)], 36)
    spun(p, "Hardware", ZV * 1.55, ZV * 2.0, [(0, 2.35), (.4, 2.4), (1, 2.1)], 36)
    spun(p, "Copper", ZV * 1.9, ZV * 3.5, [(0, 1.45), (1, 1.45)], 32)
    coil(p, "Copper", ZV * 2.05, ZV * 3.4, 1.55, 10, .085, 5, 24)
    for i in range(6):  # cage bars round the winding
        g = TAU * (i + .5) / 6; c = Vector((math.cos(g) * 2.0, math.sin(g) * 2.0, 0))
        spun(p, "Hardware", c + ZV * 1.9, c + ZV * 3.6, [(0, .17), (1, .17)], 8)
        for z in (1.95, 3.4): spun(p, "Detail", c + ZV * z, c + ZV * (z + .22), [(0, .27), (1, .27)], 6)
    spun(p, "Hardware", ZV * 3.45, ZV * 4.05, [(0, 2.15), (.3, 2.3), (.8, 2.25), (1, 1.8)], 36)
    spun(p, "Red", ZV * 4.0, ZV * 4.3, [(0, 1.55), (1, 1.4)], 28)
    spun(p, "Hardware", ZV * 4.25, ZV * 5.0, [(0, 1.0), (.14, 1.1), (.26, .7), (.4, 1.0), (.52, .65), (.68, .85), (.8, .55), (1, .5)], 24)
    spun(p, "Copper", ZV * 4.95, ZV * 5.3, [(0, .34), (.5, .36), (1, .14)], 10)
    for s in (-1, 1):
        c = Vector((0, s * 1.6, 4.0)); spun(p, "Detail", c, c + ZV * .55, [(0, .22), (1, .18)], 8); spun(p, "Detail", c + ZV * .15, c + ZV * .35, [(0, .34), (1, .34)], 6)
    # bus links between neighbouring batteries: short thick cables that loop at the corners
    for (k0, s0), (k1, s1), col in (((0, 1.7), (1, -1.7), "Hardware"), ((1, 1.7), (2, -1.7), "Red"), ((2, 1.7), (3, -1.7), "Hardware")):
        A, C = term[(k0, s0)], term[(k1, s1)]; mid = (A + C) / 2; out = Vector((mid.x, mid.y, 0)).normalized()
        pipe(p, col, [A - ZV * .2, A + ZV * .55 + out * .2, mid + ZV * 1.0 + out * .7, C + ZV * .55 + out * .2, C - ZV * .2], .28, 8, 5)
        for c in (A, C): spun(p, "Detail", c - ZV * .28, c + ZV * .08, [(0, .46), (1, .4)], 10)
    # ---- the two jumper clamps and their cables
    for sgn, col, name, k, s in ((1, "Red", "clampA", 0, -1.7), (-1, "Hardware", "clampB", 2, -1.7)):
        at = Vector((sgn * 2.62, 0, 5.75)); q = b.node(name, tuple(at), None, .04)
        def jaw(v):  # v is +1 for the upper jaw
            o = [(-.35, .06 * v), (.25, .5 * v)]
            for i in range(5): u = .42 + .22 * i; o += [(u, .5 * v), (u + .11, .2 * v)]
            o += [(1.56, .34 * v), (1.66, .62 * v), (1.3, .86 * v), (.2, 1.02 * v), (-.45, .6 * v)]
            o = [(-sgn * x, y) for x, y in o]
            area = sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o)))
            if area < 0: o.reverse()
            for y0, th in ((.72, .34), (-.38, .34)): q.slab("Copper", frame((0, y0, 0), X, Z), o, th, .06)
            q.slab("Copper", frame((0, .4, 0), X, Z), [(-sgn * x, y) for x, y in ([(-.2, .7 * v), (1.3, .62 * v), (1.3, .84 * v), (.2, .98 * v)])][::1 if v * -sgn > 0 else -1], .8, .05)
            # the handle and its rubber sleeve
            a0, a1 = Vector((sgn * .2, 0, .5 * v)), Vector((sgn * 2.3, 0, .95 * v))
            pipe(q, "Detail", [Vector((-sgn * .3, 0, .6 * v)), a0, a1], .22, 8, 4)
            grip = col if col == "Red" else "Foam"
            spun(q, grip, a0.lerp(a1, .25), a1 + (a1 - a0) * .06, [(0, .34), (.08, .5), (.2, .42), (.3, .5), (.42, .42), (.52, .5), (.64, .42), (.9, .46), (1, .3)], 14)
        jaw(1); jaw(-1)
        spun(q, "Detail", (0, -.8, 0), (0, .8, 0), [(0, .2), (.06, .34), (.14, .34), (.16, .18), (.84, .18), (.86, .34), (.94, .34), (1, .2)], 12)
        coil(q, "Hardware", (0, -.34, 0), (0, .34, 0), .45, 4, .09, 5, 14)
        start = term[(k, s)]; end = at + Vector((sgn * 2.3, 0, -.98))
        mid = Vector((sgn * 6.55, -.6 * sgn, 3.8))
        pipe(p, col if col == "Red" else "Foam", [start - ZV * .2, start + ZV * 1.1, mid, end + Vector((sgn * .45, 0, -.1)), end], .4, 10, 7)
        spun(p, "Detail", start - ZV * .3, start + ZV * .5, [(0, .52), (.7, .5), (1, .44)], 12)
        d = Vector((-sgn, 0, .1)).normalized()
        spun(p, "Copper", end + Vector((sgn * .35, 0, -.05)), end - Vector((sgn * .25, 0, -.03)), [(0, .46), (.2, .52), (.8, .52), (1, .42)], 8)
    for a, col in ((math.pi * .25, "Gold"), (math.pi * 1.25, "Red"), (math.pi * .75, "Foam"), (math.pi * 1.75, "Foam")):  # an earth lead from each corner down to the tray, with its lug
        n = corner(a, 1); tn = Vector((-n.y, n.x, 0))
        pipe(p, col, [n * 5.3 - ZV * 2.0 + tn * .7, n * 6.3 - ZV * 2.9 + tn * .9, n * 6.45 - ZV * 5.2 + tn * .5, n * 5.7 - ZV * 6.05], .17, 8, 5)
        spun(p, "Copper", n * 5.7 - ZV * 6.2, n * 5.7 - ZV * 5.9, [(0, .45), (1, .4)], 8); p.bolt(frame(n * 5.7 - ZV * 5.9, X, Y), 0, 0, 0, .18)
    b.shine = dict(Primary=(.3, .38), Secondary=(.3, .38), Accent=(.35, .36), Hardware=(.6, .42), Detail=(.9, .3), Copper=(.92, .3), Red=(.3, .34), Gold=(.4, .34), Ivory=(.1, .5), Foam=(.2, .6))
    chips(p, 16, 3, "Detail", .7)


    return b
