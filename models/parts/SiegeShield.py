"""SiegeShield, "Rampart". Siege shield, "Rampart". A five-pointed bulwark: low armored bastions radiate round a furnace, an iron shutter closes its mouth, field panes stand from tip to tip"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#9c2e1c", Secondary="#8d8a92", Accent="#c8953a", Hardware="#141316", Detail="#8f8981", Rock="#665b55", Copper="#c96f34", Red="#c8352c")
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
PLAIN = 9000


def shade(point, _facing):
    """The fire is tongues of pale yellow over deep orange. The pane over the shutter is a bright rail with a net of light."""
    if point.z > 5.4:
        r = math.hypot(point.x, point.y)
        return (1.0, 0.45, 0.4) if r > 3.0 else (0.8, 0.32, 0.22)
    a = noise.noise(Vector((point.x * 1.1, point.y * 1.1, point.z * 0.7)))
    b = noise.noise(point * 2.6)
    hot = min(1, max(0, 0.45 + 1.1 * a + 0.5 * b))
    return (0.3 + 0.7 * hot, 0.16 + 0.55 * hot**2, 0.15 + 0.45 * hot**3)

SHADES = {"Glow": shade}


def build():
    b = Remake("SiegeShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); Zv = Vector((0, 0, 1))
    zt = lambda q, ch, prof, n=40: q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    p.bevel = 0
    AZ = [math.pi / 2 + TAU * k / 5 for k in range(5)]
    def W2(a, rr, tt, z=0): return P2(a, rr, z) + P2(a + math.pi / 2, tt)
    PLAN = [(2.7, -1.25), (3.7, -1.45), (6.95, -.28), (6.95, .28), (3.7, 1.45), (2.7, 1.25)]
    TZ = lambda r: 3.25 - (r - 2.7) * .24
    def slab3(q, ch, a, plan, z0, z1):
        q.loft(ch, FLAT, [[tuple(W2(a, r, t, z0(r))) for r, t in plan], [tuple(W2(a, r, t, z1(r))) for r, t in plan]])
    def inset_(k, d=0): return [(4.1 + (r - 4.9) * k + d, t * k) for r, t in PLAN]
    slits = []
    def chain(q, A, C, sag, r=.3, w=.085):
        n = max(6, int((C - A).length / (r * 1.45))); pts = [A.lerp(C, i / n) - Zv * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]
        for i in range(n):
            m = (pts[i] + pts[i + 1]) / 2; d = (pts[i + 1] - pts[i]).normalized(); s = d.cross(Zv).normalized() if i % 2 else d.cross(d.cross(Zv)).normalized()
            q.loop("Secondary", [m + d * math.cos(TAU * j / 8) * r + s * math.sin(TAU * j / 8) * r * .55 for j in range(7)], w, 4)
    g = b.node("slits", (0, 0, 0), None, 0)
    for k, a in enumerate(AZ):
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        # the bastion, in layers: a dark core, the red glacis plate on top with a gap under it, a steel skirt below
        slab3(p, "Hardware", a, inset_(.8), lambda r: -1.6 + (r - 2.7) * .1, lambda r: TZ(r) - .75)
        slab3(p, "Primary", a, inset_(1.0), lambda r: TZ(r) - .45, lambda r: TZ(r) + .1)
        slab3(p, "Primary", a, inset_(.72), lambda r: TZ(r) + .1, lambda r: TZ(r) + .42)
        slab3(p, "Secondary", a, inset_(.96), lambda r: -2.15 + (r - 2.7) * .14, lambda r: -1.35 + (r - 2.7) * .14)
        edge = [W2(a, r, tt, TZ(r) + .12) for r, tt in inset_(.99)]
        pipe(p, "Accent", edge, .19, 8, 1)
        for i in (1, 4): spun(p, "Accent", edge[i] - Zv * .35, edge[i] + Zv * .4, [(0, .36), (.6, .36), (1, .2)], 10)
        for A_, C_ in zip(edge, edge[1:]):
            for j in range(1, 4):
                c = A_.lerp(C_, j / 4); c2 = c - e * 0.0
                p.rivet(frame(Vector((c.x * .93 + e.x * .33, c.y * .93 + e.y * .33, c.z + .02)), X, Y), 0, 0, 0, .14)
        spun(p, "Accent", W2(a, 6.6, 0, .3), W2(a, 7.25, 0, .3), [(0, .7), (.4, .6), (1, .12)], 4)
        # the outer faces: steel cheek plates with bolts, a light slot between them that leaks the fire
        for sd in (1, -1):
            A_, C_ = W2(a, 3.7, 1.33 * sd), W2(a, 6.8, .27 * sd); u = (C_ - A_).normalized(); n = u.cross(Zv)
            if n.dot(t * sd) < 0: n = -n
            for f0, f1 in ((.04, .47), (.53, .94)):
                c = A_.lerp(C_, (f0 + f1) / 2); w = (C_ - A_).length * (f1 - f0) / 2
                fr = face(c + Zv * .25 + n * -.12, u, Zv, n); p.slab("Primary", fr, box(-w, -1.35, w, 1.35 - (f0 > .5) * .45, .16), .34, .07); p.slab("Secondary", fr @ Matrix.Translation((0, .15 - (f0 > .5) * .2, .3)), box(-w + .08, -.14, w - .08, .14), .14, .03)
                for x in (-w + .24, w - .24): p.bolt(fr, x, -.9, .34, .15, "Accent"); p.bolt(fr, x, .75 - (f0 > .5) * .4, .34, .15, "Accent")
        # on the glacis: a vent with its ribs, a brass plate and a strap back to the furnace
        top = lambda r, tt=0: W2(a, r, tt, TZ(r) + .44); sl = (top(5.6) - top(4.0)).normalized(); nn = sl.cross(t).normalized()
        if nn.z < 0: nn = -nn
        fr = face(top(4.35), t, -sl, nn); p.slab("Hardware", fr, box(-.75, -.7, .75, .7, .2), .14, .04); g.slab("Glow", fr @ Matrix.Translation((0, 0, .1)), box(-.6, -.55, .6, .55, .1), .08, .01)
        for j in (-.45, -.15, .15, .45): p.slab("Secondary", fr @ Matrix.Translation((0, j, .16)), box(-.72, -.08, .72, .08), .14, .03)
        for x in (-.72, .72):
            for y in (-.62, .62): p.bolt(fr, x, y, .14, .12, "Accent")
        fr2 = face(top(6.2), t, -sl, nn); p.slab("Accent", fr2, [(-.55, .3), (0, -.55), (.55, .3)], .14, .03); p.bolt(fr2, 0, .02, .14, .17)
        # underneath: a ram strut from the foot to the bastion
        A_, C_ = P2(a, 3.2, -5.4), W2(a, 5.2, 0, -1.5); spun(p, "Secondary", A_, C_, [(0, .3), (1, .3)], 10); spun(p, "Primary", A_.lerp(C_, .1), A_.lerp(C_, .58), [(0, .4), (.1, .5), (.9, .5), (1, .4)], 12)
        for c in (A_, C_): spun(p, "Hardware", c - t * .55, c + t * .55, [(0, .42), (.15, .52), (.85, .52), (1, .42)], 12)
        braid(p, [P2(a + .45, 3.0, -4.6), P2(a + .3, 4.6, -4.2), W2(a, 4.4, 1.0, -1.7)], .2, "Copper")
        # the field emitter near the tip
        o = P2(a + TAU / 10, 4.0, 3.7)
        spun(p, "Hardware", o, o + Zv * .7, [(0, .62), (.6, .62), (1, .42)], 8); spun(p, "Secondary", o + Zv * .6, Vector((o.x, o.y, 5.2)), [(0, .34), (1, .22)], 10)
        for z in (3.3, 4.2): spun(p, "Accent", Vector((o.x, o.y, z)), Vector((o.x, o.y, z + .34)), [(0, .34), (.3, .5), (.7, .5), (1, .34)], 12)
        spun(p, "Primary", Vector((o.x, o.y, 4.9)), Vector((o.x, o.y, 5.4)), [(0, .34), (.4, .52), (1, .4)], 10)
        spun(g, "Glow", Vector((o.x, o.y, 5.4)), Vector((o.x, o.y, 5.9)), [(0, .34), (.6, .26), (1, .06)], 12)
        # between two bastions: a fire mouth in the side of the furnace
        am = a + TAU / 10; em, tm = P2(am, 1), P2(am + math.pi / 2, 1)
        fr = face(em * 3.3 + Zv * -.9, tm, Zv, em); p.slab("Accent", fr, box(-1.0, -1.35, 1.0, 1.35, .35), .3, .08); p.slab("Hardware", fr @ Matrix.Translation((0, 0, .25)), box(-.75, -1.1, .75, 1.1, .2), .08, .02)
        g.slab("Glow", fr @ Matrix.Translation((0, 0, .3)), box(-.62, -.95, .62, .95, .18), .08, .01)
        for x in (-.32, 0, .32): p.slab("Hardware", fr @ Matrix.Translation((x, 0, .4)), box(-.07, -1.1, .07, 1.1), .16, .03)
        for x in (-.85, .85):
            for y in (-1.15, 0, 1.15): p.bolt(fr, x, y, .3, .12)
        slits.append([list(em * 3.9 + Zv * -.9), list(em), 1.6])
    # the furnace: a low riveted iron pot, its mouth at the free end
    zt(p, "Hardware", [(-6, .5), (-6, 3.1), (2.0, 3.2), (2.0, .5)], 40)
    def hp(ch, z0, z1, r0, r1, n=40, nb=0):
        zt(p, ch, [(z0, r0), (z0, r1 - .14), (z0 + .14, r1), (z1 - .14, r1), (z1, r1 - .14), (z1, r0)], n)
        for i in range(nb): aa = TAU * i / nb; p.bolt(face(P2(aa, r1, (z0 + z1) / 2), P2(aa + math.pi / 2, 1), Zv, P2(aa, 1)), 0, 0, 0, .14)
    hp("Secondary", -5.2, -4.5, 3.0, 3.6, 40, 20); hp("Accent", -3.2, -2.85, 3.0, 3.5); hp("Secondary", 1.2, 2.0, 3.0, 3.65, 40, 20)
    hp("Secondary", 2.0, 3.5, 3.05, 3.7, 10); hp("Accent", 3.45, 3.9, 3.05, 3.75, 40, 0); hp("Hardware", 3.9, 4.15, 3.1, 3.6)
    for i in range(20): aa = TAU * i / 20; p.bolt(frame(P2(aa, 3.62, 3.9), X, Y), 0, 0, 0, .15)
    for i in range(10): aa = TAU * i / 10; p.bolt(face(P2(aa, 3.62, 2.75), P2(aa + math.pi / 2, 1), Zv, P2(aa, 1)), 0, 0, 0, .25, "Accent")
    fire = b.node("fire", (0, 0, 0), None, 0); spun(fire, "Glow", (0, 0, 2.6), (0, 0, 3.7), [(0, 3.02), (.45, 2.8), (.75, 1.9), (1, .5)], 36)
    # the iron shutter: two slotted leaves that draw apart and close again, the fire behind them
    RS = 3.05
    for nm, sd in (("leafA", 1), ("leafB", -1)):
        q = b.node(nm, (0, 0, 0), None, .03)
        for y0, y1 in ((.14, .72), (1.14, 1.72), (2.14, 2.72)):
            pts = []
            xa, xb = math.sqrt(RS * RS - y0 * y0), math.sqrt(RS * RS - y1 * y1)
            q.slab("Hardware", frame((0, 0, 4.28), X, Y), [(-xa, sd * y0), (xa, sd * y0), (xb, sd * y1), (-xb, sd * y1)][::sd], .34, .1)
            for x in (-xb + .35, xb - .35, -.55, .55): q.rivet(frame((x, sd * (y0 + y1) / 2, 4.63), X, Y), 0, 0, 0, .12)
        for x in (-1.55, 1.55): q.slab("Secondary", frame((x, sd * 1.5, 4.6), X, Y), box(-.24, -1.35, .24, 1.35, .1), .22, .06); [q.bolt(frame((x, sd * yy, 4.82), X, Y), 0, 0, 0, .14, "Accent") for yy in (.45, 1.5, 2.55)]
        pipe(q, "Accent", [(-.8, sd * .5, 4.6), (-.6, sd * .5, 5.15), (.6, sd * .5, 5.15), (.8, sd * .5, 4.6)], .14, 8, 1)
    # the guides the leaves run in
    for x in (-3.3, 3.3):
        p.slab("Secondary", frame((x, 0, 4.0), X, Y), box(-.32, -2.3, .32, 2.3, .15), .55, .1)
        for y in (-1.9, -.65, .65, 1.9): p.bolt(frame((x, y, 4.55), X, Y), 0, 0, 0, .18, "Accent")
    # the clear shield pane over the shutter: its rail and a net of thin lines, all the rest is open
    corners = [P2(math.pi / 2 + math.pi / 5 + TAU * k / 5, 4.0, 5.7) for k in range(5)]
    for A_, C_ in zip(corners, corners[1:] + corners[:1]): pipe(p, "Glow", [A_, C_], .13, 6, 1)
    def inside(x, y): return all(math.cos(math.pi / 2 + TAU * k / 5) * x + math.sin(math.pi / 2 + TAU * k / 5) * y < 3.05 for k in range(5))
    seen = set()
    for row in range(-4, 5):
        for col in range(-4, 5):
            cx, cy = (col + .5 * (row % 2)) * 1.56, row * 1.35
            pts = [(cx + .9 * math.sin(TAU * j / 6), cy + .9 * math.cos(TAU * j / 6)) for j in range(7)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                key = tuple(sorted(((round(x0, 1), round(y0, 1)), (round(x1, 1), round(y1, 1)))))
                if key in seen or not (inside(x0, y0) and inside(x1, y1)): continue
                seen.add(key); pipe(p, "Glow", [(x0, y0, 5.7), (x1, y1, 5.7)], .035, 4, 1)
    # the foot that bolts to the mech
    zt(p, "Hardware", [(-7, .5), (-7, 5.0), (-6.6, 5.4), (-6.0, 5.0), (-6.0, .5)], 10); zt(p, "Accent", [(-6.05, 4.3), (-6.05, 4.7), (-5.82, 4.7), (-5.82, 4.3)], 10)
    for i in range(10): p.bolt(frame(P2(TAU * i / 10, 4.9, -6.15), X, Y), 0, 0, 0, .27)
    b.shine = dict(Primary=(.35, .42), Secondary=(.85, .32), Accent=(.92, .28), Detail=(.8, .36), Copper=(.9, .35), Red=(.2, .6))
    chips(p, 16, 5, "Primary", .7)
    b.spots["slits"] = slits


    return b
