"""StreetShield, "Subwoofer". Street shield, "Subwoofer". One giant car speaker in a chrome basket on a yoke, with its amplifier and two stiffening capacitors. +z is away from the mech"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#e0207a", Secondary="#34313c", Accent="#7b3fe0", Hardware="#141418", Detail="#c4c8d0", Copper="#d8804a", Red="#c4202a", Gold="#e9b02c", Ivory="#efe9e4", Foam="#16151a")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Primary.Slide": [("dust", None)],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#f092ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def neon(point, _facing):
    """The big ring and the vent are violet, the small ring around the dust cap and the lamps are hot pink."""
    a = math.radians(50)
    q = Matrix.Rotation(a, 3, "X") @ (point - Vector((0, 1.55, 0.85)))
    if (math.hypot(q.x, q.y) < 2.6 and -2.6 < q.z < -1.4) or point.z < -5.8:
        return (0.5, 0.28, 0.22)
    return (0.3, 0.36, 1.0)


SHADES = {"Glow": neon}


def build():
    b = Remake("StreetShield", (14, 14, 14), PAINTS, MESHES); p = b.main; rr = random.Random(9)
    V3 = Vector; A = math.radians(50); C0 = V3((0, 1.55, .85)); M = Matrix.Translation(C0) @ Matrix.Rotation(-A, 4, "X")  # it looks forward and away, half way
    def B(q, ch, x0, x1, y0, y1, z0, z1, cut=.18, c=.09): q.slab(ch, frame((0, 0, z0), X, Y), box(x0, y0, x1, y1, cut), z1 - z0, min(c, (z1 - z0) * .4), both=True)
    TP = lambda x, y, z: frame((x, y, z), X, Y)
    FR = lambda x, z, y: frame((x, y, z), (-1, 0, 0), Z)
    BK = lambda x, z, y: frame((x, y, z), X, Z)
    RT = lambda y, z, x: frame((x, y, z), Y, Z)
    LT = lambda y, z, x: frame((x, y, z), (0, -1, 0), Z)
    P2 = lambda a, r, z=0: V3((math.cos(a) * r, math.sin(a) * r, z))
    def lathe(q, ch, prof, n=56): q.loft(ch, FLAT, [[tuple(P2(TAU * i / n, r, z)) for i in range(n)] for z, r in prof + prof[:1]], False)  # a ring from (z, r) points
    def rbolts(q, r, z, n, s=.2, turn=0.0, down=False, ch="Detail"):
        for i in range(n): a = TAU * i / n + turn; q.bolt(frame(P2(a, r, z), X, (0, -1, 0) if down else Y), 0, 0, 0, s, ch)
    def torus(q, ch, R_, r, z, n=72, sides=10): pipe(q, ch, [P2(TAU * i / n, R_, z) for i in range(n + 1)], r, sides, 1)
    with p.placed(M):
        # ---- the basket: a heavy front ring, six cast spokes with ribs, a middle ring, and the seat of the motor
        lathe(p, "Detail", [(-.95, 4.95), (-.95, 5.75), (-.6, 6.2), (-.1, 6.2), (.08, 6.0), (.08, 5.0), (-.35, 4.85)])
        lathe(p, "Primary", [(-.8, 6.1), (-.8, 6.38), (-.65, 6.45), (-.3, 6.45), (-.18, 6.38), (-.18, 6.1)])
        lathe(p, "Hardware", [(.02, 5.72), (.02, 6.05), (.18, 5.98), (.18, 5.78)]); rbolts(p, 5.9, .14, 16, .17, TAU / 32)
        for i in range(6):
            a = TAU * i / 6 + math.pi / 6; e = P2(a, 1); t = P2(a + math.pi / 2, 1); pts = [P2(a, 5.6, -.8), P2(a, 5.35, -1.9), P2(a, 4.3, -3.1), P2(a, 3.0, -4.25)]
            p.bent("Detail", pts, [1.5, 1.05, .9, 1.5], .34, t, .1)
            for s in (-1, 1): p.bent("Detail", [q_ + t * s * (w / 2 - .09) + e * .2 for q_, w in zip(pts, (1.5, 1.05, .9, 1.5))], [.18] * 4, .32, t, .04)
            p.bent("Primary", [q_ + e * .24 for q_ in pts[0:4]], [.34] * 4, .14, t, .03)
            for q_ in (pts[0], pts[3]): n_ = (e * .8 + V3((0, 0, -.6 if q_.z < -2 else .1))).normalized(); p.bolt(face(q_ + e * .26, t, n_.cross(t), n_), .0, 0, 0, .19)
        torus(p, "Detail", 4.45, .2, -3.0, 60, 8)
        lathe(p, "Detail", [(-4.45, 1.9), (-4.45, 3.45), (-4.3, 3.6), (-3.95, 3.5), (-3.85, 3.1), (-4.0, 1.9)])
        # the spider: a corrugated yellow disc, seen between the spokes
        lathe(p, "Gold", [(-3.62 + .14 * (i % 2), 1.55 + i * .16) for i in range(14)] + [(-3.82 + .14 * (i % 2), 1.55 + i * .16) for i in range(13, -1, -1)])
        lathe(p, "Ivory", [(-3.72, 3.55), (-3.72, 3.85), (-3.45, 3.8), (-3.45, 3.55)])
        for i in range(6): a = TAU * i / 6 + math.pi / 6; p.bent("Detail", [P2(a, 3.7, -3.7), P2(a, 3.4, -4.15)], [.7, .9], .24, P2(a + math.pi / 2, 1), .05)
        # the terminals on two sides, with braided leads in to the coil
        for s in (-1, 1):
            a = 0 if s > 0 else math.pi; e = P2(a, 1); t = P2(a + math.pi / 2, 1); f = face(P2(a, 4.75, -2.2), t, V3(Z), e)
            p.slab("Hardware", f, box(-.95, -.75, .95, .75, .2), .45, .1)
            for k, ch in ((-.45, "Red"), (.45, "Foam")):
                o = f @ V3((k, 0, .4)); spun(p, ch, o, o + e * .45, [(0, .34), (.6, .34), (1, .26)], 10); spun(p, "Gold", o + e * .4, o + e * .95, [(0, .14), (.6, .14), (.62, .24), (1, .18)], 10)
                pipe(p, "Copper", [o - e * .4, P2(a + k * .22, 3.7, -2.9), P2(a + k * .3, 2.6, -2.9), P2(a + k * .25, 1.6, -2.75)], .09, 6, 6)
        # the surround: a fat rubber roll, stitched on both edges
        lathe(p, "Foam", [(-.12 + .7 * math.sin(math.pi * i / 10), 5.05 - 1.05 * i / 10) for i in range(11)] + [(-.3 + .55 * math.sin(math.pi * i / 10), 4.0 + 1.05 * i / 10) for i in range(11)], 72)
        for i in range(48): a = TAU * i / 48; p.slab("Primary", frame(P2(a, 4.92, .12), P2(a, 1), P2(a + math.pi / 2, 1)), box(-.09, -.16, .09, .16, .04), .12, .03)
        # the neon tube's clips
        for i in range(8):
            a = TAU * i / 8 + math.pi / 8; f = frame(P2(a, 5.48, .05), P2(a, 1), P2(a + math.pi / 2, 1)); p.slab("Hardware", f, box(-.36, -.24, .36, .24, .08), .58, .08); p.rivet(f, 0, 0, .56, .12)
        # a chrome guard ring on six posts, with two bars
        torus(p, "Detail", 5.95, .2, 1.3, 72, 10)
        for i in range(6):
            a = TAU * i / 6; spun(p, "Detail", P2(a, 5.95, .1), P2(a, 5.95, 1.2), [(0, .25), (1, .2)], 10); spun(p, "Hardware", P2(a, 5.95, 1.0), P2(a, 5.95, 1.6), [(0, .3), (.2, .4), (.8, .4), (1, .3)], 12); spun(p, "Primary", P2(a, 5.95, .1), P2(a, 5.95, .35), [(0, .42), (1, .36)], 10); p.bolt(TP(*P2(a, 5.95, 1.58)), 0, 0, 0, .15)
        # ---- the motor: two ferrite rings between chrome plates, cooling fins around them, through bolts and a vented back
        spun(p, "Hardware", (0, 0, -5.3), (0, 0, -4.45), [(0, 3.45), (.15, 3.7), (.85, 3.7), (1, 3.45)], 48)
        spun(p, "Detail", (0, 0, -5.55), (0, 0, -5.3), [(0, 3.4), (1, 3.4)], 48)
        spun(p, "Hardware", (0, 0, -6.4), (0, 0, -5.55), [(0, 3.45), (.15, 3.7), (.85, 3.7), (1, 3.45)], 48)
        spun(p, "Detail", (0, 0, -6.75), (0, 0, -6.4), [(0, 2.9), (.4, 3.35), (1, 3.35)], 48)
        for i in range(28):
            a = TAU * i / 28; f = frame(P2(a, 3.55, -6.3), P2(a, 1), (0, 0, 1)); p.slab("Secondary" if i % 7 else "Primary", f @ Matrix.Translation((0, 0, -.09)), [(0, 0), (.5, .15), (.62, .55), (.62, 1.45), (.45, 1.8), (0, 1.9)], .18, .03)
        rbolts(p, 2.75, -6.75, 8, .24, down=True)
        spun(p, "Hardware", (0, 0, -7.15), (0, 0, -6.7), [(0, 1.3), (.5, 1.55), (1, 1.55)], 28)
        for i in range(7): x = -.95 + i * .32; h_ = math.sqrt(max(.1, 1.2 ** 2 - x * x)); B(p, "Detail", x - .06, x + .06, -h_, h_, -7.27, -7.1, .02, .02)
        label(p, frame((-1.7, -1.0, -6.76), (0, 1, 0), (1, 0, 0)), 1.6, .9, "Gold", 3, 5)
    # ---- the moving cone: graphite paper with pink ribs, and a chrome dust cap
    q = b.node("cone", tuple(M @ V3((0, 0, 0))), (-A, 0, 0), .0)
    lathe(q, "Secondary", [(-.3, 4.05), (-.75, 3.55), (-1.6, 2.7), (-2.35, 1.7), (-2.55, 1.5), (-2.75, 1.7), (-2.0, 2.75), (-1.1, 3.65), (-.5, 4.15)], 64)
    for r, z, w in ((3.7, -.6, .085), (2.95, -1.27, .07), (2.25, -1.85, .06)): torus(q, "Primary", r, w, z, 64, 6)
    for i in range(12): a = TAU * i / 12; pipe(q, "Foam", [P2(a, 4.0, -.33), P2(a + .12, 2.9, -1.3), P2(a + .2, 1.8, -2.22)], .07, 6, 4)
    lathe(q, "Detail", [(-2.45, 1.7), (-2.3, 1.85), (-2.12, 1.8), (-2.15, 1.55)], 48)
    # the dust cap pumps on its own, in front of the cone
    q = b.node("dust", tuple(M @ V3((0, 0, 0))), (-A, 0, 0), .0)
    spun(q, "Primary", (0, 0, -2.4), (0, 0, -1.05), [(0, 1.56), (.25, 1.48), (.5, 1.25), (.75, .88), (.92, .45), (1, .05)], 40)
    torus(q, "Detail", .62, .09, -1.16, 32, 6); shard_ = [(0, .42), (.36, -.22), (.12, -.14), (0, -.4), (-.12, -.14), (-.36, -.22)]
    q.slab("Detail", TP(0, 0, -1.14), shard_, .14, .03)
    g = b.node("capring", tuple(M @ V3((0, 0, 0))), (-A, 0, 0), 0); torus(g, "Glow", 2.02, .1, -1.98, 56, 6)
    g = b.node("neon"); 
    with g.placed(M): torus(g, "Glow", 5.48, .19, .46, 80, 10)
    g = b.node("vent")
    with g.placed(M): spun(g, "Glow", (0, 0, -7.12), (0, 0, -6.95), [(0, 1.15), (1, 1.15)], 24)
    # ---- the yoke: two pink cheeks with lightening holes, the tilt knobs, and two small tweeters on stalks
    spun(p, "Hardware", (0, -.2, -7.0), (0, -.2, -6.35), [(0, 6.1), (.5, 6.3), (1, 5.95)], 8)
    for i in range(8): a = TAU * (i + .5) / 8 + math.pi / 8; p.bolt(TP(math.cos(a) * 5.35, -.2 + math.sin(a) * 5.35, -6.35), 0, 0, 0, .32)
    PV_ = M @ V3((6.3, 0, -.45)); PY, PZ = PV_.y, PV_.z
    for s in (-1, 1):
        out = RT if s > 0 else LT; side = [(PY - 3.6, -6.35), (PY + 2.6, -6.35), (PY + .95, PZ - .3), (PY + .75, PZ + .75), (PY - .75, PZ + .75), (PY - 1.0, PZ - .3)]
        p.slab("Hardware", frame((s * 6.45 - .28, 0, 0), Y, Z), side, .56, .14)
        p.slab("Primary", frame((s * 6.6 - .1, 0, 0), Y, Z), [(PY - 2.5, -5.6), (PY + 1.5, -5.6), (PY + .3, PZ - 1.9), (PY - .45, PZ - 1.9)], .2, .05)
        X_o = s * 6.73
        p.band("Primary", out(0, 0, X_o) if s > 0 else frame((X_o, 0, 0), (0, -1, 0), Z), side if s > 0 else [(-a, c) for a, c in side][::-1], .15, .38, 0, .12)
        for y_, z_, r_ in ((PY - .55, -4.6, .85), (PY - .2, -2.4, .55)): spun(p, "Hardware", (X_o - s * .05, y_, z_), (X_o + s * .16, y_, z_), [(0, r_), (.5, r_), (1, r_ * .8)], 20); spun(p, "Detail", (X_o, y_, z_), (X_o + s * .22, y_, z_), [(0, r_ * .45), (1, r_ * .35)], 6)
        # on the cheek: a tilt scale round the pivot, a rating plate, warning stripes, rivets and a grab handle
        for i in range(11): a = math.radians(205 + i * 13); p.slab("Gold" if i == 5 else "Detail", out(PY + math.cos(a) * 1.28, PZ + math.sin(a) * 1.28, X_o), box(-.05, -.05, .05, .05), .08, .01) if abs(math.cos(a)) < .8 else None
        label(p, out(PY - .5, -3.5, X_o), 1.5, .8, "Gold", 3, 17 + s); stripes(p, out(PY - .5, -5.55, X_o), 2.4, .55, 6)
        for y_, z_ in ((-2.9, -5.95), (1.95, -5.95), (-1.75, -3.6), (.95, -3.6), (-1.05, -1.3), (.45, -1.3)): p.rivet(out(PY + y_, z_, X_o), 0, 0, 0, .15)
        pipe(p, "Detail", [(X_o, PY + .9, -2.9), (X_o + s * .2, PY + 1.15, -3.3), (X_o + s * .2, PY + 1.75, -4.6), (X_o, PY + 2.05, -5.0)], .14, 8, 4)
        B(p, "Hardware", s * 6.45 - .55, s * 6.45 + .55, PY - 3.3, PY + 2.3, -6.4, -5.75, .2)
        for y_ in (-2.6, -.4, 1.7): p.bolt(TP(s * 6.55, PY + y_, -5.75), 0, 0, 0, .22)
        spun(p, "Detail", (s * 6.0, PY, PZ), (s * 6.9, PY, PZ), [(0, .8), (.7, .8), (1, .7)], 24); spun(p, "Hardware", (s * 6.85, PY, PZ), (s * 7.0, PY, PZ), [(0, .95), (.25, 1.05), (.75, 1.05), (1, .7)], 12); spun(p, "Gold", (s * 6.95, PY, PZ), (s * 7.05, PY, PZ), [(0, .35), (1, .25)], 6)
        # tweeter: a pod with a chrome lip, a gold dome and two guard wires
        c_ = M @ V3((s * 6.05, -3.95, .35)); n = (M.to_3x3() @ V3(Z)).normalized(); u_ = V3((1, 0, 0)); v_ = n.cross(u_)
        pipe(p, "Detail", [(s * 6.55, PY, PZ + .5), (s * 6.6, PY - .7, PZ + 1.8), c_ - n * .9], .26, 10, 5)
        spun(p, "Hardware", c_ - n * 1.3, c_, [(0, .3), (.15, .7), (.6, .95), (1, 1.0)], 24); spun(p, "Primary", c_ - n * .55, c_ - n * .3, [(0, 1.04), (1, 1.06)], 24)
        spun(p, "Detail", c_ - n * .05, c_ + n * .28, [(0, 1.0), (.5, 1.06), (1, .92), (1, .76), (.3, .7)], 28); spun(p, "Gold", c_, c_ + n * .42, [(0, .66), (.4, .55), (.75, .35), (1, .06)], 20)
        for d in (-.32, .32): pipe(p, "Hardware", [c_ + n * .25 + u_ * d - v_ * .8, c_ + n * .55 + u_ * d, c_ + n * .25 + u_ * d + v_ * .8], .06, 6, 4)
    # ---- two stiffening capacitors behind, chrome capped, strapped to the foot
    for s in (-1, 1):
        x, y = s * 4.3, -4.75
        spun(p, "Primary", (x, y, -6.35), (x, y, -2.3), [(0, 1.0), (.08, 1.15), (.92, 1.15), (1, 1.05)], 28)
        for z_ in (-6.1, -2.6): spun(p, "Detail", (x, y, z_ - .25), (x, y, z_ + .25), [(0, 1.14), (.2, 1.27), (.8, 1.27), (1, 1.14)], 28)
        spun(p, "Hardware", (x, y, -2.3), (x, y, -1.95), [(0, .95), (1, .8)], 24); spun(p, "Ivory", (x, y, -5.0), (x, y, -3.7), [(0, 1.165), (1, 1.165)], 28); spun(p, "Hardware", (x, y, -4.45), (x, y, -4.25), [(0, 1.185), (1, 1.185)], 28)
        for d, ch in ((-.45, "Red"), (.45, "Foam")): spun(p, ch, (x + d, y, -2.0), (x + d, y, -1.6), [(0, .28), (1, .24)], 10); spun(p, "Gold", (x + d, y, -1.65), (x + d, y, -1.2), [(0, .13), (.6, .13), (.62, .22), (1, .16)], 8)
        for i in range(10): a = TAU * i / 10; p.rivet(frame((x + math.cos(a) * 1.02, y + math.sin(a) * 1.02, -1.98), X, Y), 0, 0, 0, .08, True)
        braid(p, [(x + .45, y, -1.3), (x + .3 * s, y + .6, -.5), (s * 3.2, -3.4, -1.2), M @ V3((s * 5.4, .2, -2.0))], .17, "Gold"); braid(p, [(x - .45, y, -1.3), (x - .8, y + .2, -.6), (x - s * 1.6, y + 1.3, -3.0), (s * 1.6, -3.4, -6.0)], .17, "Red")
    pipe(p, "Secondary", [(-4.3, -4.75, -5.6), (4.3, -4.75, -5.6)], .3, 10, 1)
    # ---- the cradle under the motor
    for s in (-1, 1): p.slab("Hardware", frame((s * 2.0 - .3, 0, 0), Y, Z), [(-4.0, -6.4), (.2, -6.4), (-.1, -5.0), (-2.9, -5.6)], .6, .1)
    # ---- the amplifier in front, finned on top, with knobs, lamps and fuses
    B(p, "Hardware", -3.5, 3.5, 1.3, 4.7, -6.35, -4.9, .35, .15)
    for i in range(19): x = -2.7 + i * .3; B(p, "Detail", x, x + .13, 1.5, 4.3, -4.95, -4.5, .04, .03)
    for s in (-1, 1):
        B(p, "Primary", min(s * 2.95, s * 3.9), max(s * 2.95, s * 3.9), 1.15, 4.9, -6.35, -4.5, .3, .14)
        for y_ in (1.6, 4.4): p.bolt(TP(s * 3.42, y_, -4.5), 0, 0, 0, .2)
    p.slab("Secondary", FR(0, -5.62, 4.7), box(-2.8, -.62, 2.8, .62, .15), .14, .05)
    for x in (-2.15, -1.25, -.35): spun(p, "Detail", (x, 4.8, -5.65), (x, 5.25, -5.65), [(0, .4), (.7, .36), (1, .28)], 14); B(p, "Primary", x - .04, x + .04, 5.22, 5.3, -5.65, -5.33, .01, .01)
    label(p, FR(1.5, -5.62, 4.84), 1.7, .8, "Gold", 3, 14)
    for s in (-1, 1):
        for z_ in (-6.05, -5.2): p.bolt(FR(s * 2.6, z_, 4.82), 0, 0, 0, .1)
    braid(p, [(-2.6, 1.3, -5.4), (-3.3, .2, -5.6), (-3.9, -1.6, -4.4), M @ V3((-5.3, .4, -2.4))], .22, "Gold", "Primary"); braid(p, [(2.6, 1.3, -5.4), (3.3, .2, -5.6), (3.9, -1.6, -4.4), M @ V3((5.3, .4, -2.4))], .22, "Gold", "Primary")
    g = b.node("lamps")
    for i in range(5): x = .6 + i * .45; spun(g, "Glow", (x, 4.7, -6.18), (x, 4.95, -6.18), [(0, .13), (1, .1)], 8)
    b.spots.update(tilt=A, centre=list(C0))
    b.shine = dict(Primary=(.35, .3), Secondary=(.55, .45), Accent=(.4, .35), Detail=(.9, .36), Hardware=(.5, .42), Copper=(.95, .28), Red=(.3, .4), Gold=(.8, .32), Ivory=(.15, .4), Foam=(0, .62))
    chips(p, 40, 3, "Primary", .7)


    return b
