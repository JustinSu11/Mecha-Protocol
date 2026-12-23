"""SiegeShield, "Rampart". Siege shield, "Rampart". A star fort: six low pointed bastions in two thin tiers reach to the edge of the block from a slim furnace, its light between them"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#a8301c", Secondary="#8d8a92", Accent="#d09c3c", Hardware="#141316", Detail="#8f8981", Rock="#665b55", Copper="#c96f34", Red="#c8352c")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Detail", "Ivory", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware.Slide": [("leafA", None), ("leafB", None)],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb44c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def shade(point, _facing):
    """The furnace is tongues of pale yellow over deep orange, the gaps in the bastions a darker orange that dies toward
    the points, and the pane over the shutter a rail with a fine net."""
    r = math.hypot(point.x, point.y)
    if point.z > 4.4:
        return (1.0, 0.45, 0.4) if r > 2.6 else (0.75, 0.3, 0.2)
    a = noise.noise(Vector((point.x * 1.3, point.y * 1.3, point.z * 0.7)))
    b = noise.noise(point * 2.6)
    if r > 1.95:
        hot = min(1, max(0, 0.75 - 0.13 * (r - 2.0) + 0.8 * a))
        return (0.45 + 0.45 * hot, 0.1 + 0.3 * hot, 0.1 + 0.1 * hot)
    # a white-hot heart between the two tiers, deep red spots and a dark rim toward the foot and the mouth
    mid = max(0.0, 1 - abs(point.z + 0.6) / 4.2)
    hot = min(1, max(0, 0.05 + 0.6 * mid + 1.8 * a + 0.7 * b))
    return (0.55 + 0.45 * hot, 0.11 + 0.72 * hot**2, 0.08 + 0.45 * hot**3)


SHADES = {"Glow": shade}


def build():
    b = Remake("SiegeShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); Zv = Vector((0, 0, 1))
    zt = lambda q, ch, prof, n=40: q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    p.bevel = 0
    def W2(a, rr, tt, z=0): return P2(a, rr, z) + P2(a + math.pi / 2, tt)
    def slab3(q, ch, a, plan, z0, z1):
        q.loft(ch, FLAT, [[tuple(W2(a, r, t, z0(r))) for r, t in plan], [tuple(W2(a, r, t, z1(r))) for r, t in plan]])
    PLAN = [(1.6, -1.05), (3.2, -2.3), (3.9, -2.05), (7.05, -.09), (7.05, .09), (3.9, 2.05), (3.2, 2.3), (1.6, 1.05)]
    def inset_(k, kt=None): return [(3.6 + (r - 3.6) * k, t * (kt or k)) for r, t in PLAN]
    H = lambda r: max(.3, 1.35 - (r - 1.7) * .2)
    g = b.node("slits", (0, 0, 0), None, 0)
    LOW, HIGH_ = -2.75, 1.65
    for k in range(6):
        a = math.pi / 2 + TAU * k / 6; zc = HIGH_ if k % 2 else LOW; e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        top = lambda r: zc + H(r); bot = lambda r: zc - H(r)
        # two thin jaws of armor with the fire in the gap between them
        slab3(p, "Primary", a, PLAN, lambda r: max(top(r) - .72, zc - .02), lambda r: top(r))
        slab3(p, "Primary", a, inset_(.66, .6), lambda r: top(r), lambda r: top(r) + .3)
        slab3(p, "Secondary", a, inset_(.96), lambda r: bot(r), lambda r: min(bot(r) + .6, zc - .08))
        slab3(p, "Hardware", a, inset_(.86, .55), lambda r: bot(r) + .15, lambda r: top(r) - .15)
        slab3(g, "Glow", a, inset_(.82, .8), lambda r: zc - .2 * H(r) - .03, lambda r: zc + .2 * H(r) + .03)
        for sd in (1, -1):
            for r, hw in ((2.45, 1.55), (3.5, 2.22), (4.7, 1.66), (5.75, 1.0)):
                c = W2(a, r, sd * hw, zc); u = (W2(a, 7.0, sd * .07) - W2(a, 4.0, sd * 1.65)).normalized()
                spun(p, "Hardware", c - Zv * (H(r) - .2), c + Zv * (H(r) - .2), [(0, .3), (.2, .2), (.8, .2), (1, .3)], 6)
            # brass lip and merlons along both walls of the bastion
            edge = [W2(a, r, sd * tt, top(r) - .02) for r, tt in ((1.8, 1.1), (3.3, 2.3), (4.1, 2.05), (6.85, .15))]
            pipe(p, "Accent", edge, .14, 8, 0)
            A_, C_ = edge[2], edge[3]; u = (C_ - A_).normalized(); n = u.cross(Zv).normalized()
            for f in (.08, .34, .6):
                c = A_.lerp(C_, f) - n * (n.dot(t * sd)) * .3 + Zv * .2; fr = face(c, u, n.cross(u), Zv if n.cross(u).cross(u).z else Zv)
                spun(p, "Secondary", c - Zv * .15, c + Zv * .45, [(0, .32), (.7, .26), (1, .14)], 4)
            for r, hw in ((2.5, 1.35), (3.4, 1.95), (4.4, 1.5), (5.4, .95)): p.rivet(frame(W2(a, r, sd * hw, top(r) + .02), X, Y), 0, 0, 0, .14)
        top2 = lambda r, tt=0: W2(a, r, tt, top(r) + .3); sl = (top2(5.0) - top2(2.4)).normalized(); nn = sl.cross(t).normalized()
        if nn.z < 0: nn = -nn
        for sd in (1, -1):
            dk = [(2.3, .78 * sd), (3.35, 1.55 * sd), (4.5, 1.3 * sd), (4.5, .78 * sd)]
            slab3(p, "Secondary", a, dk[::sd], lambda r: top(r) + .02, lambda r: top(r) + .2)
        # an arrow slit burning on the deck, a brass shield plate and the ridge to the point
        fr = face(top2(3.35), t, -sl, nn); p.slab("Hardware", fr, box(-.62, -.75, .62, .75, .2), .14, .04)
        g.slab("Glow", fr @ Matrix.Translation((0, 0, .1)), box(-.14, -.58, .14, .58, .05), .08, .01); g.slab("Glow", fr @ Matrix.Translation((0, .14, .1)), box(-.4, -.11, .4, .11, .04), .08, .01)
        for x in (-.45, .45):
            for y in (-.58, .58): p.bolt(fr, x, y, .12, .12, "Accent")
        fr2 = face(W2(a, 4.6, 0, top(4.6) + .3), t, -sl, nn); p.slab("Accent", fr2, [(-.55, .4), (0, -.6), (.55, .4)], .18, .04); p.bolt(fr2, 0, .08, .16, .18)
        pipe(p, "Secondary", [W2(a, 5.0, 0, top(5.0) + .2), W2(a, 6.4, 0, top(6.4) + .1)], .17, 8, 1)
        spun(p, "Accent", W2(a, 6.2, 0, zc), W2(a, 7.15, 0, zc), [(0, .46), (.35, .4), (1, .05)], 4)
        spun(p, "Hardware", W2(a, 1.7, 0, top(1.7) + .1), W2(a, 2.45, 0, top(2.45) + .1), [(0, .45), (.3, .55), (.7, .55), (1, .4)], 8)
        # the strut under it
        A_, C_ = (P2(a, 2.3, -5.9), W2(a, 4.3, 0, zc - H(4.3))) if not k % 2 else (P2(a, 2.0, -.35), W2(a, 3.8, 0, zc - H(3.8)))
        spun(p, "Secondary", A_, C_, [(0, .2), (1, .2)], 10); spun(p, "Primary", A_.lerp(C_, .12), A_.lerp(C_, .6), [(0, .25), (.1, .36), (.9, .36), (1, .25)], 10)
        for c in (A_, C_): spun(p, "Hardware", c - t * .38, c + t * .38, [(0, .28), (.15, .36), (.85, .36), (1, .28)], 10)
    # the slim furnace: a column of fire in an iron cage
    def hp(ch, z0, z1, r0, r1, n=36, nb=0):
        zt(p, ch, [(z0, r0), (z0, r1 - .12), (z0 + .12, r1), (z1 - .12, r1), (z1, r1 - .12), (z1, r0)], n)
        for i in range(nb): aa = TAU * i / nb; p.bolt(face(P2(aa, r1, (z0 + z1) / 2), P2(aa + math.pi / 2, 1), Zv, P2(aa, 1)), 0, 0, 0, .12, "Accent")
    zt(p, "Hardware", [(-6.2, .4), (-6.2, 1.3), (3.0, 1.3), (3.0, .4)], 36)
    fire = b.node("fire", (0, 0, 0), None, 0); spun(fire, "Glow", (0, 0, -4.6), (0, 0, 3.0), [(i / 20, 1.65 + .14 * math.sin(i * 1.1)) for i in range(21)], 24)
    for i in range(6):
        aa = math.pi / 2 + TAU * i / 6 + TAU / 12
        pipe(p, "Hardware", [P2(aa, 1.75, -4.4), P2(aa, 2.1, -.5), P2(aa, 1.8, 3.0)], .17, 8, 1)
    hp("Secondary", -4.9, -4.3, 1.3, 2.2, 36, 12); hp("Accent", -.72, -.34, 1.6, 2.3, 36, 12); hp("Secondary", 2.7, 3.45, 1.3, 2.35, 36, 12); hp("Accent", 3.45, 3.75, 1.9, 2.4)
    for k in range(3):
        a = math.pi / 2 + TAU * k / 3
        braid(p, [P2(a + .25, 2.6, -6.0), P2(a + .2, 3.3, -5.0), P2(a + .1, 1.9, -4.4)], .2, "Copper")
    # the iron shutter: two slotted leaves that draw apart and close again, the fire behind them
    RS = 2.0
    for nm, sd in (("leafA", 1), ("leafB", -1)):
        q = b.node(nm, (0, 0, 0), None, .03)
        for y0, y1 in ((.14, .66), (.98, 1.5)):
            xa, xb = math.sqrt(RS * RS - y0 * y0), math.sqrt(RS * RS - y1 * y1)
            q.slab("Hardware", frame((0, 0, 3.88), X, Y), [(-xa, sd * y0), (xa, sd * y0), (xb, sd * y1), (-xb, sd * y1)][::sd], .3, .08)
            for x in (-xb + .3, xb - .3): q.rivet(frame((x, sd * (y0 + y1) / 2, 4.2), X, Y), 0, 0, 0, .1)
        for x in (-.9, .9): q.slab("Secondary", frame((x, sd * .85, 4.18), X, Y), box(-.17, -.8, .17, .8, .08), .18, .05); [q.bolt(frame((x, sd * yy, 4.36), X, Y), 0, 0, 0, .11, "Accent") for yy in (.3, 1.35)]
        pipe(q, "Accent", [(-.5, sd * .4, 4.2), (-.4, sd * .4, 4.65), (.4, sd * .4, 4.65), (.5, sd * .4, 4.2)], .11, 8, 1)
    fire2 = b.node("mouth", (0, 0, 0), None, 0); spun(fire2, "Glow", (0, 0, 3.4), (0, 0, 3.8), [(0, 1.9), (.6, 1.5), (1, .4)], 24)
    # the three emitters of the pane, on the upper bastions
    for k in (1, 3, 5):
        o = P2(math.pi / 2 + TAU * k / 6, 3.1, HIGH_ + H(3.1) + .2)
        spun(p, "Hardware", o, o + Zv * .5, [(0, .46), (.6, .46), (1, .3)], 8); spun(p, "Secondary", o + Zv * .4, Vector((o.x, o.y, 4.6)), [(0, .22), (1, .16)], 8)
        spun(p, "Accent", Vector((o.x, o.y, 4.15)), Vector((o.x, o.y, 4.55)), [(0, .2), (.3, .36), (.7, .36), (1, .24)], 10)
        spun(g, "Glow", Vector((o.x, o.y, 4.55)), Vector((o.x, o.y, 4.95)), [(0, .24), (.6, .18), (1, .04)], 10)
    # the clear pane over the shutter: its rail and a fine net, all the rest is open
    corners = [P2(math.pi / 2 + TAU * k / 6, 3.1, 4.75) for k in range(6)]
    for A_, C_ in zip(corners, corners[1:] + corners[:1]): pipe(p, "Glow", [A_, C_], .1, 6, 1)
    seen = set()
    for row in range(-3, 4):
        for col in range(-3, 4):
            cx, cy = (col + .5 * (row % 2)) * 1.56, row * 1.35
            pts = [(cx + .9 * math.sin(TAU * j / 6), cy + .9 * math.cos(TAU * j / 6)) for j in range(7)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                key = tuple(sorted(((round(x0, 1), round(y0, 1)), (round(x1, 1), round(y1, 1)))))
                if key in seen or not all(math.hypot(x, y) < 2.55 for x, y in ((x0, y0), (x1, y1))): continue
                seen.add(key); pipe(p, "Glow", [(x0, y0, 4.75), (x1, y1, 4.75)], .028, 4, 1)
    # the foot that bolts to the mech
    zt(p, "Hardware", [(-7, .5), (-7, 3.3), (-6.6, 3.7), (-6.1, 3.2), (-6.1, .5)], 6); zt(p, "Accent", [(-6.15, 2.6), (-6.15, 2.95), (-5.92, 2.95), (-5.92, 2.6)], 12)
    for i in range(6): p.bolt(frame(P2(TAU * i / 6, 3.2, -6.15), X, Y), 0, 0, 0, .25)
    b.shine = dict(Primary=(.35, .42), Secondary=(.85, .32), Accent=(.92, .28), Detail=(.8, .36), Copper=(.9, .35), Red=(.2, .6))
    chips(p, 16, 5, "Primary", .7)


    return b
