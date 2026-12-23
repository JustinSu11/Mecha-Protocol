"""SiegeShield, "Rampart". Siege shield, "Rampart". A star fort made to be bolted on: five iron bastions, stone curtain walls between them, a furnace burning in the keep"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#34343c", Secondary="#6d6870", Accent="#c8953a", Hardware="#141316", Detail="#8f8981", Rock="#665b55", Copper="#c96f34", Red="#8e2c22", Gold="#e0ab3c")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb44c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def furnace(point, _facing):
    """The fire behind the slits: tongues of pale yellow over deep orange."""
    a = noise.noise(Vector((point.x * 1.3, point.y * 1.3, point.z * 0.7)))
    b = noise.noise(point * 2.9)
    hot = min(1, max(0, 0.45 + 1.1 * a + 0.5 * b))
    return (0.23 + 0.2 * hot, 0.18 + 0.4 * hot**2, 0.3 + 0.5 * hot**3)


SHADES = {"Glow": furnace}


def build():
    b = Remake("SiegeShield", (14, 14, 14), PAINTS, MESHES); p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); Zv = Vector((0, 0, 1))
    zt = lambda q, ch, prof, n=40: q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    dice = random.Random(3); NB = 4; A0 = math.pi / 4
    p.bevel = 0
    PLAN = [(3.3, -1.45), (5.6, -2.45), (9.35, 0), (5.6, 2.45), (3.3, 1.45)]
    def W2(a, rr, tt, z=0): return P2(a, rr, z) + P2(a + math.pi / 2, tt)
    def prism(q, ch, a, levels): q.loft(ch, FLAT, [[tuple(W2(a, 5.2 + (r - 5.2) * s + d, t * s * (1 + d * .1), z)) for r, t in PLAN] for z, s, d in levels])
    def wall(A, C, z=0): # a frame on the wall from A to C in plan, looking out
        A, C = Vector((A.x, A.y, 0)), Vector((C.x, C.y, 0)); u = (C - A).normalized(); n = u.cross(Zv); m = (A + C) / 2
        if n.dot(m) < 0: n = -n
        return m + Zv * z, u, n, (C - A).length
    slits = []
    def slit(q, ce, u, n, h=1.5, cross=True): # an arrow loop: a brass surround, a dark slot and the fire behind it
        fr = face(ce, u, Zv, n)
        q.slab("Accent", fr, box(-.42, -h / 2 - .25, .42, h / 2 + .25, .18), .2, .05); q.slab("Hardware", fr @ Matrix.Translation((0, 0, .16)), box(-.24, -h / 2 - .08, .24, h / 2 + .08, .08), .08, .02)
        g.slab("Glow", fr @ Matrix.Translation((0, 0, .2)), box(-.11, -h / 2, .11, h / 2), .08, .01)
        if cross: g.slab("Glow", fr @ Matrix.Translation((0, .12, .2)), box(-.22, -.09, .22, .09), .09, .01)
        for y in (-h / 2 - .1, h / 2 + .1):
            for x in (-.32, .32): q.rivet(fr, x, y, .2, .07)
        slits.append([list(ce + n * .35), list(n), h])
    g = b.node("slits", (0, 0, 0), None, 0)
    def chain(q, A, C, sag, r=.3, w=.085):
        n = max(6, int((C - A).length / (r * 1.45))); pts = [A.lerp(C, i / n) - Zv * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]
        for i in range(n):
            m = (pts[i] + pts[i + 1]) / 2; d = (pts[i + 1] - pts[i]).normalized(); s = d.cross(Zv).normalized() if i % 2 else d.cross(d.cross(Zv)).normalized()
            q.loop("Secondary", [m + d * math.cos(TAU * j / 8) * r + s * math.sin(TAU * j / 8) * r * .55 for j in range(7)], w, 4)
    for k in range(NB):
        a = A0 + TAU * k / NB
        # the bastion: an iron body with a battered foot, a brass cordon, corbels and a parapet
        prism(p, "Hardware", a, [(-6.0, 1.0, .25), (-4.6, 1.0, -.12), (1.4, .97, -.12)])
        prism(p, "Primary", a, [(-6.05, 1.0, .42), (-5.65, 1.0, .42), (-5.3, 1.0, .12)]); prism(p, "Accent", a, [(1.2, .98, .05), (1.35, 1.0, .25), (1.7, 1.0, .25), (1.85, .98, .05)])
        prism(p, "Primary", a, [(2.15, .98, .08), (2.3, 1.0, .18), (3.2, .98, .1)]); prism(p, "Secondary", a, [(3.18, .96, -.1), (3.45, .9, -.2)]); prism(p, "Hardware", a, [(1.8, .9, -.2), (2.2, .9, -.2)])
        pts = [W2(a, r, t) for r, t in PLAN]
        # a brass coping draws the star along the top
        cop = [W2(a, 5.2 + (r - 5.2) * .97 + .1, t * .99, 3.42) for r, t in PLAN]; pipe(p, "Accent", cop, .2, 6, 1); [spun(p, "Accent", c - Zv * .2, c + Zv * .35, [(0, .34), (.6, .34), (1, .18)], 10) for c in cop[1:4]]
        for s_ in range(4): # the talus: three courses of stone that lean against the foot
            m, u, n, L = wall(pts[s_], pts[s_ + 1]); nb = max(2, int(L / 1.1))
            for row, (z, out, hh) in enumerate(((-5.55, .2, .42), (-4.75, .06, .36), (-4.05, -.06, .3))):
                off = .5 if row % 2 else 0
                for i in range(nb + (1 if off else 0)):
                    x0 = max(0, (i - off) * L / nb); x1 = min(L, (i + 1 - off) * L / nb)
                    if x1 - x0 < .25: continue
                    c = m + u * ((x0 + x1) / 2 - L / 2) + Zv * z + n * (out - .2); p.slab("Rock", face(c, u, Zv, n), box(-(x1 - x0) / 2 + .045, -hh, (x1 - x0) / 2 - .045, hh, .08), .34 + dice.uniform(0, .08), .08)
        for s, (A, C) in enumerate(((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[3]), (pts[3], pts[4]))):
            m, u, n, L = wall(A, C); front = s in (1, 2)
            for i in range(int(L / .7)): # corbels under the parapet
                c = m + u * (-L / 2 + .35 + i * (L - .7) / max(1, int(L / .7) - 1)); p.slab("Secondary", face(c + Zv * 2.82 - n * .1, n, Zv, u) if False else face(c - u * .14 + Zv * 2.02 - n * .15, n, Zv, u), [(0, -.3), (.2, -.3), (.55, .22), (0, .22)], .28, .05)
            nm = 2 if front else 1
            for i in range(nm): # merlons with a gap between them
                c = m + u * (0 if nm == 1 else (i - .5) * L * .5); fr = face(c + Zv * 2.75 + n * .05, u, Zv, n); w = L / nm * .36
                p.slab("Secondary", fr, box(-w, -.35, w, .65, .15), .28, .06); p.bolt(fr, 0, .15, .28, .17, "Accent")
            if front:
                for z0, z1 in ((-3.6, -2.35), (-2.15, 1.15)):
                    fr = face(m + Zv * ((z0 + z1) / 2) - n * .14, u, Zv, n); h = (z1 - z0) / 2; w = L / 2 - .2
                    p.slab("Primary", fr, box(-w, -h, w, h, .3), .3, .09)
                    for x in (-w + .2, w - .2):
                        for j in range(int(2 * h / .72)): p.rivet(fr, x, -h + .35 + j * .72, .3, .12)
                    for x in (-.45, .45): p.rivet(fr, x, -h + .2, .3, .11); p.rivet(fr, x, h - .2, .3, .11)
                    for x in (-w * .55, w * .55): p.slab("Secondary", fr @ Matrix.Translation((x, 0, .25)), box(-w * .2, -h * .7, w * .2, h * .7, .15), .16, .04); [p.bolt(fr, x, y * h * .5, .41, .13, "Accent") for y in (-1, 1)]
                slit(p, m + Zv * -.5 + n * .14, u, n, 2.0); slit(p, m + Zv * -2.95 + n * .14, u, n, .6, False)
                p.slab("Accent" if (s + k) % 2 else "Secondary", face(m + Zv * -2.25 + n * .02, u, Zv, n), box(-L / 2 + .12, -.16, L / 2 - .12, .16), .32, .05)
            else:
                fr = face(m + Zv * -1.6 - n * .12, u, Zv, n); p.slab("Secondary", fr, box(-L / 2 + .15, -3.2, L / 2 - .15, 3.2, .2), .2, .06); slit(p, m + Zv * .4 + n * .1, u, n, 1.0, False)
                for j in (-2.6, -1.4, -.2): p.slab("Hardware", fr @ Matrix.Translation((0, j, .18)), box(-L / 2 + .25, -.14, L / 2 - .25, .14), .16, .03); p.bolt(fr, -L / 2 + .4, j, .34, .13); p.bolt(fr, L / 2 - .4, j, .34, .13)
        # the nose: an iron stem with studs, and an anchor ring for the chains
        tip = W2(a, 9.3, 0); spun(p, "Secondary", tip + Zv * -5.6, tip + Zv * 1.2, [(0, .3), (.03, .38), (.97, .38), (1, .3)], 8)
        for j in range(7): p.bolt(along(W2(a, 9.63, 0, -4.9 + j * .93), W2(a, 10.4, 0, -4.9 + j * .93)), 0, 0, 0, .16, "Accent")
        spun(p, "Accent", tip + Zv * .8, tip + Zv * 1.95, [(0, .4), (.2, .55), (.8, .55), (1, .4)], 14)
        # the roof: a trapdoor, a brass lamp pot and a tie strap back to the keep
        top = face(W2(a, 6.0, 0, 3.44), P2(a, 1), P2(a + math.pi / 2, 1), Zv); p.slab("Primary", top, box(-.7, -.75, .7, .75, .25), .2, .05); [p.bolt(top, x, y, .2, .12) for x in (-.45, .45) for y in (-.5, .5)]
        p.loop("Detail", [top @ Vector((.1 + math.cos(TAU * j / 10) * .25, math.sin(TAU * j / 10) * .25, .3)) for j in range(10)], .06, 5)
        p.bent("Hardware", [W2(a, 5.2, 0, 3.4), W2(a, 3.8, 0, 4.05), W2(a, 2.6, 0, 4.2)], [.9, .8, .7], .3, P2(a + math.pi / 2, 1)); p.bolt(frame(W2(a, 3.8, 0, 4.28), X, Y), 0, 0, 0, .2)
        # the curtain wall to the next bastion: stone courses with fire in the joints
        a2 = a + TAU / NB; A, C = W2(a, 4.45, 1.9), W2(a2, 4.45, -1.9); m, u, n, L = wall(A, C); L += .3
        g.slab("Glow", face(m - n * .5 + Zv * -1.6, u, Zv, n), box(-L / 2 + .2, -3.6, L / 2 - .2, 2.6), .1, .02)
        for row in range(8):
            z = -5.5 + row * .9; x = -L / 2; i = 0
            while x < L / 2 - .2:
                w = min(dice.uniform(.8, 1.35) * (.6 if i == 0 and row % 2 else 1), L / 2 - x)
                if not (-1.2 < x + w / 2 < 1.2 and -2.8 < z < .7): p.slab("Rock", face(m + Zv * z + u * (x + w / 2) - n * .45, u, Zv, n), box(-w / 2 + .05, -.4, w / 2 - .05, .4, .1), .5 + dice.uniform(0, .2), .09)
                x += w; i += 1
        p.slab("Accent", face(m + Zv * 1.65 - n * .2, u, Zv, n), box(-L / 2, -.18, L / 2, .18), .55, .08); p.slab("Secondary", face(m + Zv * 2.1 - n * .3, u, Zv, n), box(-L / 2, -.28, L / 2, .28), .5, .1)
        for x in (-L / 2 + .5, 0, L / 2 - .5): p.slab("Secondary", face(m + Zv * 2.55 + u * x - n * .25, u, Zv, n), box(-.32, -.25, .32, .45, .1), .4, .06)
        # the shutter: a brass framed mouth with fire and bars, the iron flap held open by two chains
        mo = face(m + Zv * -1.1 - n * .02, u, Zv, n) @ Matrix.Diagonal((1.28, 1.18, 1, 1))
        g.slab("Glow", mo @ Matrix.Translation((0, 0, -.1)), box(-.8, -1.1, .8, 1.0, .3), .12, .02); p.band("Accent", mo, box(-1.05, -1.35, 1.05, 1.3, .35), 0, .28, .05, .4)
        for x in (-.45, 0, .45): spun(p, "Hardware", mo @ Vector((x, -1.1, .2)), mo @ Vector((x, 1.0, .2)), [(0, .08), (1, .08)], 6)
        spun(p, "Hardware", mo @ Vector((-.8, -.1, .24)), mo @ Vector((.8, -.1, .24)), [(0, .08), (1, .08)], 6)
        hinge = m + Zv * .55 + n * .4; d = (n * .8 - Zv * .6).normalized(); up = (n * .6 + Zv * .8).normalized()
        flap = face(hinge, u, d, up) @ Matrix.Diagonal((1.22, .95, 1, 1)); p.slab("Primary", flap, box(-1.0, .05, 1.0, 1.55, .25), .22, .06)
        for x in (-.62, .62): p.slab("Hardware", flap @ Matrix.Translation((x, 0, .2)), [(-.14, 0), (.14, 0), (.07, 1.3), (-.07, 1.3)], .1, .02); [p.rivet(flap, x, y, .3, .09) for y in (.2, .65, 1.1)]
        spun(p, "Secondary", hinge - u * 1.1, hinge + u * 1.1, [(0, .15), (.08, .2), (.92, .2), (1, .15)], 10)
        for x in (-.92, .92): chain(p, flap @ Vector((x, 1.4, .25)), m + u * x * 1.05 + Zv * 1.6 + n * .3, .03, .19, .055)
        stripes_ = face(m + Zv * -3.2 + n * .1, u, Zv, n); label(p, stripes_, 1.3, .8, "Copper", 3, k)
        # the great chain from nose to nose
        chain(p, W2(a, 5.8, 2.55, 2.4), W2(a2, 5.8, -2.55, 2.4), .5, .36, .11)
    # the keep: a round furnace of riveted iron with mouths, hoops and a grate at the free end
    zt(p, "Hardware", [(-6, 1), (-6, 3.3), (-5.5, 3.4), (-5.5, 1)], 10)
    zt(p, "Primary", [(2.6, 1.8), (2.6, 2.9), (4.3, 2.75), (5.5, 2.4), (5.5, 1.8)], 10)
    for z, r, ch in ((3.0, 3.05, "Accent"), (4.6, 2.85, "Hardware"), (5.45, 2.65, "Accent")):
        zt(p, ch, [(z - .18, r - .5), (z - .18, r), (z - .08, r + .1), (z + .08, r + .1), (z + .18, r), (z + .18, r - .5)]); [p.bolt(face(P2(TAU * i / 20, r + .1, z), P2(TAU * i / 20 + math.pi / 2, 1), Zv, P2(TAU * i / 20, 1)), 0, 0, 0, .1) for i in range(20)]
    for k in range(NB):
        a = A0 + TAU * (k + .5) / NB; e = P2(a, 1); t = P2(a + math.pi / 2, 1); ce = e * 2.8 + Zv * 3.85
        fr = face(ce, t, Zv, e) @ Matrix.Diagonal((1.2, 1.15, 1, 1)); p.slab("Accent", fr, box(-.8, -.6, .8, .55, .3), .24, .06); g.slab("Glow", fr @ Matrix.Translation((0, 0, .16)), box(-.55, -.38, .55, .33, .18), .12, .02)
        for x in (-.28, .02, .3): p.slab("Hardware", fr @ Matrix.Translation((x, 0, .24)), box(-.055, -.45, .055, .4), .14, .02)
        slits.append([list(ce + e * .4), list(e), .9])
        a_ = A0 + TAU * k / NB; e_ = P2(a_, 1); spun(p, "Secondary", e_ * 2.45 + Zv * 4.6, e_ * 2.45 + Zv * 6.4, [(0, .42), (.75, .42), (.76, .55), (1, .55)], 10); spun(p, "Hardware", e_ * 2.45 + Zv * 6.38, e_ * 2.45 + Zv * 6.5, [(0, .36), (1, .36)], 10)
    zt(p, "Secondary", [(5.4, 1.75), (5.4, 2.3), (6.1, 2.25), (6.35, 2.0), (6.1, 1.75)], 32); zt(p, "Accent", [(6.2, 1.72), (6.2, 2.05), (6.45, 2.0), (6.45, 1.75)], 32)
    for i in range(12): p.bolt(frame(P2(TAU * i / 12, 2.15, 6.27), X, Y), 0, 0, 0, .13)
    fire = b.node("fire", (0, 0, 0), None, 0); spun(fire, "Glow", (0, 0, 5.3), (0, 0, 5.95), [(0, 1.76), (.5, 1.65), (.8, 1.2), (1, .4)], 32)
    for x in (-1.15, -.58, 0, .58, 1.15):
        h = (1.75 ** 2 - x * x) ** .5; pipe(p, "Hardware", [(x, -h, 6.1), (x, -h * .6, 6.45), (x, h * .6, 6.45), (x, h, 6.1)], .11, 6, 1)
    pipe(p, "Secondary", [(-1.8, 0, 6.15), (-1.1, 0, 6.66), (1.1, 0, 6.66), (1.8, 0, 6.15)], .17, 8, 1); spun(p, "Accent", (0, 0, 6.6), (0, 0, 6.98), [(0, .42), (.5, .48), (1, .25)], 12)
    # the foot that bolts to the mech
    zt(p, "Hardware", [(-7, .5), (-7, 5.0), (-6.6, 5.4), (-6.0, 5.0), (-6.0, .5)], 10); zt(p, "Accent", [(-6.05, 4.3), (-6.05, 4.7), (-5.82, 4.7), (-5.82, 4.3)], 10)
    for i in range(10): p.bolt(frame(P2(TAU * i / 10, 4.9, -6.15), X, Y), 0, 0, 0, .27)
    b.shine = dict(Primary=(.55, .4), Secondary=(.85, .32), Accent=(.92, .28), Detail=(.8, .36), Rock=(.02, .85), Copper=(.9, .35), Red=(.2, .6))
    chips(p, 16, 5, "Primary", .7)
    b.spots["slits"] = slits


    return b
