"""WarlordShield, "WarlordsWard". Warlord's Ward, Red Banner. A horo: the silk cape on ribs that caught arrows on a samurai's back. A lacquered cage, silk that breathes, broken arrows. A lantern inside"""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#1a151c", Secondary="#a81430", Accent="#dca23c", Hardware="#141416", Detail="#b9b4bc", Red="#d8243c", Ivory="#d8c49a", Gold="#f0b848")
MESHES = {
    "Primary": [("*", ("Primary", "Hardware", "Void"))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent.HaloA": [("crest", None)],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff8c9c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def shade(point, _facing):
    """Crimson sails that are darker at their edges and folds, and a heart of pink-red layers."""
    r = math.hypot(point.x, point.y)
    if r < 2.3 and abs(point.z) < 2.35:
        layer = int((point.z + 2.45) / 0.7)
        return (0.95, 0.6, 0.75) if layer % 2 else (0.5, 0.06, 0.22)
    fold = 0.75 + 0.25 * math.sin(math.atan2(point.y, point.x) * 22 + point.z)
    glow = max(0, 1 - abs(point.z - 0.8) / 4.5) * (0.8 + 0.4 * noise.noise(point * 0.7))
    return ((0.055 + 0.13 * glow) * fold, (0.002 + 0.012 * glow) * fold, (0.012 + 0.022 * glow) * fold)

SHADES = {"Glow": shade}


def build():
    b = Remake("WarlordShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    E = lambda a: Vector((math.cos(a), math.sin(a), 0)); T_ = lambda a: Vector((-math.sin(a), math.cos(a), 0))
    PZ = [(-4.8, 2.9), (-3.4, 3.65), (-1.4, 4.1), (.9, 4.15), (2.9, 3.8), (4.3, 3.1), (5.2, 2.3)]
    def R(z):
        for (z0, r0), (z1, r1) in zip(PZ, PZ[1:]):
            if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return PZ[-1][1]
    P = lambda a, z, d=0: E(a) * (R(z) + d) + Vector((0, 0, z))
    ZS = [-4.8 + 10 * i / 24 for i in range(25)]
    HALF = math.radians(18.5)
    # eight ribs of black lacquer with a gold spine, gold collars and red cord where the hoops cross
    for k in range(8):
        a = TAU / 4 * (k // 2) + HALF * (1 if k % 2 else -1)
        p.bent("Primary", [P(a, z) for z in ZS], [.72] * 25, .42, T_(a), .1); p.bent("Accent", [P(a, z, .26) for z in ZS], [.2] * 25, .12, T_(a), .03)
        for z in (-2.7, 3.0):
            e = E(a); p.slab("Accent", face(P(a, z, .22), T_(a), Vector(Z), e), box(-.62, -.55, .62, .55, .2), .42, .08)
            for x in (-.38, .38): p.rivet(face(P(a, z, .64), T_(a), Vector(Z), e), x, .28, 0, .12); p.rivet(face(P(a, z, .64), T_(a), Vector(Z), e), x, -.28, 0, .12)
            for dz in (-.85, -.66, .66, .85): pipe(p, "Red", [P(a, z + dz, .3) + T_(a) * .46, P(a, z + dz, .5), P(a, z + dz, .3) - T_(a) * .46], .085, 6, 4)
        for z in (-.5, .35, 1.2): p.rivet(face(P(a, z, .32), T_(a), Vector(Z), E(a)), 0, 0, 0, .15)
        # a claw of gold at each rib's end, on the free side
        pipe(p, "Gold", [P(a, 4.3, .3), P(a, 5.25, .35), P(a, 5.9, -.15), P(a, 6.0, -.7)], lambda t: .3 - .2 * t, 8, 4); spun(p, "Gold", P(a, 4.7, .2), P(a, 5.15, .2), [(0, .34), (.3, .5), (.7, .5), (1, .34)], 12)
    # the silk: four separate banners, each held by its two ribs and filled like a sail, with a wide gap between
    NU, NV = 10, 14
    def S(k, u, v, d=0.0):
        a = TAU / 4 * k + HALF * (2 * u - 1) * (.6 + .65 * math.sin(math.pi * (.08 + .84 * v)) ** 2) + .2 * math.sin(math.pi * v * .9)
        bot = -4.1 + 1.5 * max(0.0, 1 - abs(2 * u - 1) * 1.3); top = 4.5 - .5 * math.sin(math.pi * u)
        z = bot + (top - bot) * v; belly = math.sin(math.pi * u) ** .7 * math.sin(math.pi * v ** 1.7) ** .7; pleat = .06 * math.sin(u * math.pi * 6 + v * 2) * math.sin(math.pi * v)
        flick = 1.5 * max(0.0, .34 - v) ** 2 / .12
        return P(a, max(z, -4.7), .1 + 1.75 * belly + flick + pleat + d)
    for k in range(4):
        q = b.node(f"silk{k}", (0, 0, 0), None, 0); bm = q.mesh["Glow"]
        V_ = [[bm.verts.new(S(k, i / NU, j / NV)) for i in range(NU + 1)] for j in range(NV + 1)]
        for l, h in zip(V_, V_[1:]):
            for i in range(NU): bm.faces.new((l[i], l[i + 1], h[i + 1], h[i]))
        # the silk has an inner side, and its crest is stitched on the outside
        inner = [[bm.verts.new(S(k, i / NU, j / NV, -.09)) for i in range(NU + 1)] for j in range(NV + 1)]
        for l, h in zip(inner, inner[1:]):
            for i in range(NU): bm.faces.new((h[i], h[i + 1], l[i + 1], l[i]))
        def on(mx, my, lift=.3): return S(k, .5 + mx / 4.6, .53 + my / 8.6, lift)
        if k % 2:
            pipe(q, "Ivory", [on(math.cos(TAU * i / 24) * 1.6, math.sin(TAU * i / 24) * 1.6) for i in range(25)], .13, 5, 1)
            for t in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
                cx, cy = math.cos(t) * .72, math.sin(t) * .72
                corners = ((-.5, 0), (0, .44), (.5, 0), (0, -.44), (-.5, 0))
                for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
                    pipe(q, "Ivory", [on(cx + x0, cy + y0, .32), on(cx + x1, cy + y1, .32)], .11, 4, 1)
                pipe(q, "Ivory", [on(cx - .3, cy, .34), on(cx + .3, cy, .34)], .15, 4, 1)
        else:
            for y_ in (.55, -.35):
                pipe(q, "Ivory", [on(-1.7 + .425 * i, y_) for i in range(9)], .2, 5, 1)
        for v in (0.0, 1.0): pipe(q, "Gold" if v else "Ivory", [S(k, i / 14, v, .02) for i in range(15)], .1, 6, 1)
        for u in (0.0, 1.0): pipe(q, "Gold", [S(k, u, j / 14, .02) for j in range(15)], .11, 6, 1)
        for i in range(1, 8): c = S(k, i / 8, 0); pipe(q, "Gold", [c, c + Vector((0, 0, -.35))], .07, 5, 1); spun(q, "Gold", c + Vector((0, 0, -.3)), c + Vector((0, 0, -.85)), [(0, .08), (.3, .2), (1, .12)], 6)
        for u in (0.0, 1.0):
            for v in (.25, .75): c = S(k, u, v, .1); spun(p, "Gold", c - E(TAU / 4 * k) * .1, c + E(TAU / 4 * k) * .3, [(0, .3), (.6, .24), (1, .08)], 8)
    # the heart: thin layers of pink-red glass stacked on a black spindle, with a gold war crest turning on each side of it
    q = b.node("lamp", (0, 0, 0), None, 0)
    for z, r in ((-2.05, .9), (-1.4, 1.5), (-.7, 1.9), (0, 2.1), (.7, 1.9), (1.4, 1.5), (2.05, .9)):
        spun(q, "Glow", (0, 0, z - .23), (0, 0, z + .23), [(0, r * .82), (.3, r), (.7, r), (1, r * .82)], 8)
    for z in (-1.73, -1.05, -.35, .35, 1.05, 1.73): spun(p, "Hardware", (0, 0, z - .1), (0, 0, z + .1), [(0, .8), (1, .8)], 8)
    cr = b.node("crest", (0, 0, 0), None, 0)
    for s_ in (1, -1):
        n = Vector((0, s_, 0)); u = Vector((-s_, 0, 0)); w = Vector((0, 0, 1)); c = n * 2.75
        ring = lambda r, t, d: pipe(cr, "Gold", [c + u * math.cos(TAU * i / 32) * r + w * math.sin(TAU * i / 32) * r + n * d for i in range(33)], t, 8, 1)
        ring(1.75, .22, 0); ring(1.32, .1, .05)
        for i in range(3):
            a = TAU * i / 3 + math.pi / 2; o = c + u * math.cos(a) * .66 + w * math.sin(a) * .66
            cr.slab("Gold", face(o, u, w, n), [(-.6, 0), (0, -.56), (.6, 0), (0, .56)], .3, .1); cr.bolt(face(o + n * .2, u, w, n), 0, 0, 0, .13, "Gold")
        for i in range(3):
            a = TAU * i / 3 - math.pi / 2; d = u * math.cos(a) + w * math.sin(a); pipe(cr, "Gold", [c + d * 1.32, c + d * .05], .09, 6, 1)
        for z in (1.0, -1.0): pipe(cr, "Gold", [c + w * z * 1.75, n * 1.5 + w * z * 2.6, w * z * 2.7], .13, 6, 3)
    for s in (1, -1): spun(p, "Primary", (0, 0, s * 2.25), (0, 0, s * 3.6), [(0, .8), (.2, 1.5), (.45, 1.4), (1, .5)], 8); spun(p, "Gold", (0, 0, s * 2.5), (0, 0, s * 2.78), [(0, 1.4), (.5, 1.7), (1, 1.4)], 16)
    spun(p, "Primary", (0, 0, -5.3), (0, 0, -3.4), [(0, .9), (1, .7)], 12); spun(p, "Primary", (0, 0, 3.4), (0, 0, 5.6), [(0, .6), (1, .6)], 12)
    for z in (-4.5, -3.9, 4.0, 4.6): spun(p, "Gold", (0, 0, z), (0, 0, z + .28), [(0, .8), (.5, .98), (1, .8)], 16)
    # six long war arrows stuck through the silk: the head is inside, the long shaft and the fletching stand far out into the corners
    def arrow(inside, end, fc):
        d = (end - inside).normalized(); L = (end - inside).length; tip = end
        pipe(p, "Ivory", [inside, end], .2, 8, 1)
        u = d.cross(Vector((0, 0, 1))).normalized(); v = d.cross(u)
        for n_ in (v, -v * .5 + u * .87, -v * .5 - u * .87):
            f = frame(tip - d * 2.55, d, n_); p.slab(fc, f, [(0, .12), (.35, .7), (1.75, .95), (2.3, .12)], .1, .02, True)
            p.slab("Hardware", f, [(.75, .2), (1.15, .75), (1.45, .79), (1.1, .2)], .13, .01, True)
        for x, ch in ((2.75, "Gold"), (2.55, "Red"), (.3, "Red"), (.1, "Gold")): spun(p, ch, tip - d * x, tip - d * (x - .2), [(0, .2), (.5, .29), (1, .2)], 8)
        spun(p, "Hardware", tip - d * .12, tip + d * .3, [(0, .22), (.6, .25), (1, .14)], 8)
        m = inside + d * min(1.6, L * .3); spun(p, "Hardware", m - d * .12, m + d * .2, [(0, .42), (.5, .34), (1, .2)], 8)
    for deg, z, end, fc in ((22, 1.0, (6.7, 6.2, 3.4), "Ivory"), (112, -.3, (-6.4, 6.7, -1.8), "Red"), (200, 1.6, (-6.7, -6.0, 5.2), "Ivory"),
            (292, 0, (6.3, -6.7, .4), "Red"), (68, 2.8, (2.5, 6.7, 6.9), "Red"), (158, 2.6, (-6.7, 2.3, 6.8), "Ivory")):
        arrow(P(math.radians(deg), z, .3), Vector(end), fc)
    # the free end: an eight-sided lacquer cap with gold rim and a crest, spokes to the ribs
    spun(p, "Hardware", (0, 0, 5.2), (0, 0, 5.8), [(0, 2.2), (.4, 2.75), (1, 2.6)], 8); spun(p, "Primary", (0, 0, 5.75), (0, 0, 6.3), [(0, 2.45), (.7, 2.3), (1, 1.9)], 8)
    pipe(p, "Gold", [E(TAU * (i + .5) / 8) * 2.5 + Vector((0, 0, 5.85)) for i in range(9)], .16, 8, 1)
    pipe(p, "Gold", [E(TAU * i / 32) * 1.45 + Vector((0, 0, 6.38)) for i in range(33)], .14, 8, 1)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2; c = E(a) * .66; p.slab("Gold", frame(c + Vector((0, 0, 6.25)), E(a + math.pi / 2), -E(a)), [(-.55, 0), (0, -.62), (.55, 0), (0, .62)], .28, .08)
    spun(p, "Gold", (0, 0, 6.2), (0, 0, 7.0), [(0, .3), (.4, .42), (.6, .2), (.8, .28), (1, .06)], 12)
    for k in range(8):
        a = TAU * (k + .5) / 8; p.bent("Primary", [E(a) * r + Vector((0, 0, z)) for r, z in ((2.3, 5.5), (2.9, 5.35), (R(5.0), 5.0))], [.55] * 3, .34, T_(a), .08); p.bolt(frame(E(a) * 2.0 + Vector((0, 0, 6.3)), X, Y), 0, 0, 0, .17, "Gold")
        a2 = TAU * k / 8; p.rivet(frame(E(a2) * 1.95 + Vector((0, 0, 6.3)), X, Y), 0, 0, 0, .13)
    # the top of the stand is not bare: a ribbed lacquer deck with rivets
    for i in range(8):
        a = TAU * i / 8 + TAU / 16; p.slab("Primary", frame(E(a) * 2.2 + Vector((0, 0, -4.82)), E(a), T_(a)), [(-.55, -.45), (.75, -.75), (.75, .75), (-.55, .45)], .3, .08); p.slab("Accent", frame(E(a) * 2.3 + Vector((0, 0, -4.55)), E(a), T_(a)), box(-.45, -.08, .55, .08), .14, .03)
        for r_ in (1.75, 2.75): p.rivet(frame(E(a) * r_ + Vector((0, 0, -4.5)), X, Y), 0, 0, 0, .13)
    # the mounting foot and the lacquer stand, with a skirt of small laced plates as on a suit of armor
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.3), [(0, 4.6), (.3, 5.2), (1, 4.95)], 8)
    for i in range(8): a = TAU * i / 8 + TAU / 16; p.bolt(frame(E(a) * 4.35 + Vector((0, 0, -6.3)), X, Y), 0, 0, 0, .28)
    spun(p, "Primary", (0, 0, -6.35), (0, 0, -5.3), [(0, 3.9), (.6, 3.8), (1, 3.3)], 8); spun(p, "Gold", (0, 0, -5.95), (0, 0, -5.75), [(0, 4.0), (.5, 4.1), (1, 3.95)], 8)
    spun(p, "Primary", (0, 0, -5.35), (0, 0, -4.7), [(0, 2.9), (.7, 3.4), (1, 3.25)], 16); coil(p, "Red", (0, 0, -5.25), (0, 0, -4.65), 3.45, 4, .13, 6, 28)
    for i in range(8):
        a = TAU * i / 8; e, t = E(a), T_(a); c = e * 4.15 + Vector((0, 0, -5.45)); up = (Vector((0, 0, 1)) + e * .55).normalized(); n = (e - Vector((0, 0, .55))).normalized()
        for r, (w, ch) in enumerate(((1.55, "Primary"), (1.45, "Secondary"), (1.3, "Primary"))):
            o = c + up * (r * .5 - .55) + n * (.25 - r * .13) + e * .1; f = face(o, t, up, n)
            p.slab(ch, f, [(-w, -.34), (w, -.34), (w * .93, .34), (-w * .93, .34)], .24, .07)
            for x in (-.62, 0, .62): p.rivet(f, x * w, -.12, .24, .11); pipe(p, "Red" if r != 1 else "Gold", [f @ Vector((x * w - .18, -.3, .26)), f @ Vector((x * w + .18, .5, .2))], .07, 5, 1)
        p.slab("Gold", face(c + up * .95 + n * .15, t, up, n), box(-.5, -.18, .5, .18, .1), .3, .06)
    # arrows that the silk caught: some stuck by the head, with their feathers standing out, some broken off with splinters
    def arrow(a, z, tilt, up, L, broken, side=0.0, fc="Ivory"):
        o = P(a, z, .1); d = (E(a + side) + Vector((0, 0, up)) + T_(a) * tilt).normalized(); tip = o + d * L
        pipe(p, "Ivory", [o - d * 1.1, tip], .17, 8, 1); spun(p, "Hardware", o - d * .05, o + d * .28, [(0, .3), (.4, .24), (1, .13)], 8)
        u = d.cross(Vector(Z)).normalized(); v = d.cross(u)
        if broken:
            for i, (du, l) in enumerate(((u, .65), (v, .4), (-u - v, .5))): spun(p, "Ivory", tip + du.normalized() * .05, tip + d * l + du.normalized() * .14, [(0, .09), (1, .01)], 5)
            spun(p, "Red", tip - d * .7, tip - d * .35, [(0, .17), (1, .17)], 8)
        else:
            for s, n in ((u, v), (-u, v), (v, u)):
                f = frame(tip - d * 1.6, d, s); p.slab(fc, f, [(0, .1), (.15, .42), (1.05, .6), (1.7, .12)], .07, .015, True)
                p.slab("Hardware", f, [(.45, .14), (.75, .5), (.95, .52), (.7, .14)], .09, .01, True)
            for x in (1.42, .02, -.06): spun(p, "Gold" if x > 1 else "Hardware", tip - d * x, tip - d * (x - .14), [(0, .18), (1, .18)], 8)
            spun(p, "Gold", tip - d * .02, tip + d * .2, [(0, .17), (1, .12)], 8)
    for deg, z, tl, up, L, br, fc in ((112, 2.0, -.3, .4, 2.4, False, "Ivory"), (135, -.9, -.15, .2, 3.2, False, "Red"), (340, .8, .3, .35, 1.0, True, "Ivory"), (196, 1.8, -.5, .4, 1.3, True, "Ivory"),
            (315, 2.3, .15, .55, 3.3, False, "Red"), (240, .2, -.3, .25, 2.2, False, "Ivory"), (110, -1.9, .5, -.1, 1.4, True, "Ivory"), (140, 3.3, .1, .6, 2.6, False, "Ivory"), (305, -1.9, -.1, -.2, 2.2, True, "Ivory"), (20, -2.2, -.5, -.1, 1.7, False, "Red")):
        arrow(math.radians(deg), z, tl, up, L - (.45 if deg in (112, 135, 315, 305, 20, 140) else 0), br, 0, fc)
    b.shine = dict(Primary=(.35, .4), Secondary=(.3, .45), Accent=(.9, .32), Gold=(.95, .34), Red=(.2, .5), Ivory=(.05, .5), Detail=(.85, .3))


    return b
