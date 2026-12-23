"""SiegeEmp, "BellRinger". Bell Ringer, rarity 6: one huge electric alarm bell. A bronze gong in an iron guard ring over its works: two copper electromagnets, an armature and a hammer, behind glass. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#94622c", Secondary="#a8201a", Accent="#dca845", Hardware="#141416", Detail="#9ca1a8", Copper="#d8702f", Ivory="#e8e0cc", Red="#d23a22", Gold="#e8bc55")
ALL = ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Copper", "Ivory", "Red", "Gold", "Foam", "Void", "Rock")
MESHES = {
    # the hammer trembles on the rim of the gong
    "Accent.Slide": [("hammer", ALL)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb454"


def embers(point, _facing):
    """The hot coils and the rim of light: orange with darker patches."""
    s = 0.5 + 0.5 * noise.noise(point * 2.2)
    s = min(1, max(0, (s - 0.3) / 0.4))
    return (0.75 + 0.25 * s, 0.35 + 0.65 * s, 0.15 + 0.6 * s)


SHADES = {"Glow": embers}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("SiegeEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    def zl(q, ch, prof, n=40, o=0.0, caps=True):
        q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof], caps)
    def zr(q, ch, z0, z1, r0, r1, n=48, c=.12, o=0.0):
        pr = [(z0, r0), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0)]; zl(q, ch, pr + pr[:1], n, o, False)
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
    def side(a, r, z): e = P2(a, 1); return face(e * r + Vector((0, 0, z)), P2(a + math.pi / 2, 1), Vector(Z), e)
    def up(x, y, z): return frame((x, y, z), X, Y)
    # ---- foot: an octagon plate of iron, a red drum with brass bands and rivets
    zl(p, "Hardware", [(-7, 5.5), (-6.82, 5.85), (-6.38, 5.85), (-6.2, 5.5)], 8, TAU / 16)
    for i in range(8): p.bolt(FLAT, math.cos(TAU * i / 8) * 5.25, math.sin(TAU * i / 8) * 5.25, -6.25, .28)
    zl(p, "Secondary", [(-6.25, 4.55), (-6.0, 4.8), (-5.25, 4.8), (-5.0, 4.55)], 48)
    for z in (-6.12, -5.2): zr(p, "Accent", z - .09, z + .09, 4.6, 4.93, 48, .05)
    for i in range(32): a = TAU * (i + .5) / 32; p.rivet(side(a, 4.78, -5.66), 0, 0, 0, .12)
    zl(p, "Hardware", [(-5.0, 4.7), (-4.75, 4.7), (-4.68, 4.5)], 48)
    # the floor of the works: slats, a brass rim and screws
    for k in range(-6, 7):
        y = k * .62; w = math.sqrt(max(0, 4.1 ** 2 - y * y))
        p.slab("Hardware", up(0, y, -4.66), box(-w, -.19, w, .19, .1), .2, .05)
    zr(p, "Accent", -4.66, -4.4, 3.95, 4.2, 48, .05)
    for i in range(16): a = TAU * (i + .5) / 16; p.bolt(FLAT, math.cos(a) * 3.65, math.sin(a) * 3.65, -4.5, .15)
    # ---- four iron columns with collars stand between the panes of glass
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; c = P2(a, 4.35)
        spun(p, "Hardware", (c.x, c.y, -4.9), (c.x, c.y, -1.1), [(0, .72), (.08, .72), (.1, .46), (.9, .46), (.92, .72), (1, .72)], 16)
        for z in (-4.5, -1.5): spun(p, "Accent", (c.x, c.y, z - .2), (c.x, c.y, z + .2), [(0, .52), (.25, .66), (.75, .66), (1, .52)], 16)
        spun(p, "Secondary", (c.x, c.y, -3.5), (c.x, c.y, -2.5), [(0, .48), (.15, .58), (.85, .58), (1, .48)], 16)
        for s in (-1, 1): t = P2(a + s * math.pi / 2, 1); p.slab("Detail", face(c + t * .42 + Vector((0, 0, -3.0)), P2(a, 1), Vector(Z), t), box(-.22, -1.55, .22, 1.55, .08), .16, .04); [p.rivet(face(c + t * .58 + Vector((0, 0, z)), P2(a, 1), Vector(Z), t), 0, 0, 0, .09) for z in (-4.3, -3.0, -1.7)]
    # ---- the works: two electromagnets lie side by side on an iron yoke, poles to the front
    for x in (-1.45, 1.45):
        spun(p, "Hardware", (x, -2.9, -3.05), (x, 1.45, -3.05), [(0, .55), (1, .55)], 16)
        for y0, y1 in ((-2.45, -2.1), (.6, .95)): spun(p, "Red", (x, y0, -3.05), (x, y1, -3.05), [(0, 1.15), (.2, 1.34), (.8, 1.34), (1, 1.15)], 32)
        spun(p, "Copper", (x, -2.1, -3.05), (x, .6, -3.05), [(0, .9), (1, .9)], 28); coil(p, "Copper", (x, -2.05, -3.05), (x, .55, -3.05), 1.0, 13, .11, 5, 14)
        spun(p, "Detail", (x, .95, -3.05), (x, 1.5, -3.05), [(0, .75), (.5, .75), (.6, .62), (1, .62)], 24)
        for y in (-2.28, .78): p.bolt(face((x, y, -1.7), Vector(X), Vector(Y), Vector(Z)), 0, 0, 0, .13)
        for y in (-1.45, -.05): spun(p, "Ivory", (x, y - .14, -3.05), (x, y + .14, -3.05), [(0, 1.05), (.2, 1.16), (.8, 1.16), (1, 1.05)], 28)
    p.slab("Detail", face((0, -2.55, -3.05), Vector(X), Vector(Z), Vector((0, -1, 0))), box(-2.6, -1.0, 2.6, 1.0, .35), .5, .1)
    for x in (-2.15, 0, 2.15): p.bolt(face((x, -3.05, -3.05), Vector(X), Vector(Z), Vector((0, -1, 0))), 0, 0, 0, .24)
    p.slab("Hardware", frame((0, 0, -4.7), X, Y), box(-2.4, -2.9, 2.4, 2.4, .5), .4, .08)
    for x in (-1.45, 1.45):
        for y in (-2.0, .5): p.slab("Hardware", face((x, y, -4.0), Vector(X), Vector(Z), Vector((0, 1, 0))), box(-.45, -.45, .45, .2, .1), .3, .06)
    # the contact screw on its bracket, and wires from the coils back to the terminals
    p.slab("Accent", face((2.65, 2.3, -3.3), Vector(Y), Vector(Z), Vector(X)), box(-.35, -1.4, .35, 1.0, .12), .3, .07)
    spun(p, "Detail", (2.95, 2.35, -2.55), (1.1, 2.35, -2.55), [(0, .26), (.2, .26), (.22, .13), (.9, .13), (1, .03)], 8); spun(p, "Gold", (3.0, 2.35, -2.55), (3.35, 2.35, -2.55), [(0, .42), (1, .36)], 6)
    for x, ch in ((-1.45, "Secondary"), (1.45, "Hardware")): pipe(p, ch, [(x, -2.2, -1.75), (x, -2.9, -1.6), (x * .8, -3.6, -2.0), (x * .7, -4.1, -2.9)], .16, 8, 5)
    # the pivot of the hammer
    for x in (-.85, .85): p.slab("Accent", face((x, 2.15, -4.3), Vector(Y), Vector(Z), Vector((1 if x > 0 else -1, 0, 0))), [(-.55, -.45), (.55, -.45), (.4, .35), (-.4, .35)], .28, .06)
    spun(p, "Detail", (-1.3, 2.15, -4.25), (1.3, 2.15, -4.25), [(0, .14), (.05, .26), (.95, .26), (1, .14)], 12)
    # ---- the hammer: an armature of iron before the poles, a spring arm, a heavy head under the rim. It is its own node
    PV_ = Vector((0, 2.15, -4.25)); q = b.node("hammer", tuple(PV_)); L = lambda x, y, z: Vector((x, y, z)) - PV_
    q.slab("Detail", face(L(0, 1.75, -3.05), Vector(X), Vector(Z), Vector((0, 1, 0))), box(-2.2, -.5, 2.2, .5, .2), .42, .09)
    for x in (-1.7, 1.7): q.bolt(face(L(x, 2.17, -3.05), Vector(X), Vector(Z), Vector((0, 1, 0))), 0, 0, 0, .18, "Hardware")
    spun(q, "Hardware", L(-.6, 2.15, -4.25), L(.6, 2.15, -4.25), [(0, .42), (1, .42)], 16)
    pipe(q, "Detail", [L(0, 2.15, -4.25), L(0, 2.45, -3.1), L(0, 2.9, -2.35), L(0, 3.8, -2.15), L(0, 4.6, -1.95), L(0, 5.2, -1.72)], .24, 10, 5)
    coil(q, "Accent", L(0, 3.3, -2.2), L(0, 4.5, -2.0), .42, 5, .09, 5, 12)
    bc = Vector((0, 6.1, -1.75))
    spun(q, "Hardware", L(0, 4.55, -1.6), L(0, 5.3, -1.72), [(0, .4), (.2, .66), (.8, .66), (1, .5)], 8)
    m = bmesh.new(); bmesh.ops.create_icosphere(q.mesh["Gold"], subdivisions=3, radius=1.12, matrix=Matrix.Translation(bc - PV_)); m.free()
    spun(q, "Red", L(0, 6.1, -2.03), L(0, 6.1, -1.47), [(0, 1.08), (.2, 1.2), (.8, 1.2), (1, 1.08)], 28)
    for z in (-2.12, -1.5): spun(q, "Hardware", L(0, 6.1, z), L(0, 6.1, z + .12), [(0, .98), (.5, 1.12), (1, .98)], 28)
    for k in range(7):
        a = math.pi / 2 + (k - 3) * .48; q.rivet(face(bc - PV_ + Vector((math.cos(a) * 1.19, math.sin(a) * 1.19, 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector(Z), Vector((math.cos(a), math.sin(a), 0))), 0, 0, 0, .13)
    # ---- the plate the gong sits on, four spokes and the guard ring, open at the front for the hammer
    zl(p, "Hardware", [(-1.25, 4.2), (-1.05, 4.75), (-.7, 4.75), (-.55, 4.4)], 48)
    zr(p, "Accent", -1.12, -.92, 4.55, 4.92, 48, .05)
    for i in range(24): a = TAU * (i + .5) / 24; p.rivet(side(a, 4.74, -.8), 0, 0, 0, .11)
    arc(p, "Hardware", FLAT, 6.2, 6.68, math.pi / 2 + .4, math.pi / 2 + TAU - .4, -1.05, -.35, .14, 72)
    for s in (1, -1):
        a = math.pi / 2 + s * .42; e = P2(a, 1); spun(p, "Secondary", e * 6.44 + Vector((0, 0, -1.35)), e * 6.44 + Vector((0, 0, -.05)), [(0, .2), (.15, .42), (.85, .42), (1, .2)], 12)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab("Hardware", frame(t * -.3 + e * 0, e, Z) if False else face(t * -.28, e, Vector(Z), t), [(4.4, -1.15), (6.4, -.95), (6.4, -.45), (4.4, -.6)], .56, .1)
        pipe(p, "Hardware", [e * 4.75 + Vector((0, 0, -4.4)), e * 5.6 + Vector((0, 0, -3.2)), e * 6.0 + Vector((0, 0, -1.0))], .24, 8, 4)
        p.slab("Secondary", side(a, 6.52, -.7), box(-.65, -.55, .65, .55, .18), .26, .08)
        for x in (-.35, .35): p.bolt(side(a, 6.72, -.7), x, 0, 0, .17)
    for i in (0, 2, 3): # plates on the ring between the spokes
        a = TAU * i / 4; p.slab("Accent", side(a, 6.63, -.7), box(-.9, -.26, .9, .26, .1), .16, .04)
        for x in (-.65, 0, .65): p.rivet(side(a, 6.63, -.7), x, 0, .16, .11)
    # ---- the gong: a thick bronze dome, turned with raised hoops, a red band with studs, a boss and a great nut
    DOME = [(-.55, 6.3), (-.3, 6.5), (.05, 6.5), (.3, 6.12), (.9, 5.96), (1.75, 5.55), (2.65, 4.8), (3.45, 3.8), (4.05, 2.7), (4.42, 1.6), (4.55, .9)]
    DOME = [(z, r * .93) for z, r in DOME]
    def dr(z):
        for (z0, r0), (z1, r1) in zip(DOME, DOME[1:]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 1.0
    inner = [(z - .42, max(.5, r - .5)) for z, r in reversed(DOME[1:])] + [(-.55, 5.55)]
    zl(p, "Primary", DOME + inner + DOME[:1], 64, 0, False)
    def hoopd(ch, z, w=.14, h=.14, n=64):
        r = dr(z); r2 = dr(z + w); pr = [(z, r - .1), (z - .02, r + h), (z + w, r2 + h), (z + w + .02, r2 - .1)]; zl(p, ch, pr + pr[:1], n, 0, False)
    hoopd("Accent", -.36, .2, .15); hoopd("Accent", .38, .14, .1); hoopd("Hardware", 1.2, .5, .1); hoopd("Accent", 2.3, .12, .12); hoopd("Accent", 3.15, .12, .12); hoopd("Accent", 4.0, .12, .12)
    def ond(a, z, lift=0.0):  # a frame lying on the dome
        e = P2(a, 1); t = P2(a + math.pi / 2, 1); d = (e * (dr(z + .2) - dr(z - .2)) + Vector((0, 0, .4))).normalized(); n = t.cross(d).normalized(); n = n if n.dot(e) > 0 else -n
        return face(e * dr(z) + Vector((0, 0, z)) + n * lift, t, d, n)
    for i in range(30): spun(p, "Gold", *(lambda f: (f @ Vector((0, 0, -.05)), f @ Vector((0, 0, .34))))(ond(TAU * (i + .5) / 30, 1.46)), [(0, .2), (.5, .18), (.85, .11), (1, .03)], 10)
    for i in range(12):
        a = TAU * i / 12 + TAU / 24; f = ond(a, 2.75, .02)
        p.slab("Secondary", f, [(-.55, -.33), (.55, -.33), (.34, .42), (-.34, .42)], .2, .05); p.slab("Gold", f @ Matrix.Translation((0, 0, .16)), [(-.12, .26), (.14, .26), (0, .04), (.16, .04), (-.14, -.3), (-.02, -.04), (-.18, -.04)], .12, .02)
        for x in (-.4, .4): p.rivet(f, x, -.22, .18, .08)
        g2 = ond(a + TAU / 24, 2.75, 0); p.bolt(g2, 0, 0, 0, .17, "Detail")
    for i in range(24): p.rivet(ond(TAU * (i + .5) / 24, .66), 0, 0, 0, .13)
    zl(p, "Hardware", [(4.3, 2.0), (4.7, 1.9), (4.82, 1.65)], 32)
    zl(p, "Secondary", [(4.75, 1.55), (4.95, 1.75), (5.15, 1.55), (5.2, 1.3)], 32)
    for i in range(8): a = TAU * i / 8 + .2; p.bolt(FLAT, math.cos(a) * 1.45, math.sin(a) * 1.45, 4.98, .17)
    zl(p, "Accent", [(5.1, 1.0), (5.25, 1.12), (5.85, 1.12), (6.0, .95)], 6)
    zl(p, "Detail", [(5.95, .75), (6.1, .75), (6.2, .55)], 24); zl(p, "Gold", [(6.15, .5), (6.45, .58), (6.75, .45), (6.95, .15)], 20)
    for i in range(16):
        f = ond(TAU * (i + .5) / 16, 3.57, 0); p.slab("Hardware", f, box(-.14, -.3, .14, .3, .08), .12, .02)
    # the light of the ring runs on a skin just over the gong
    u = b.node("under"); zl(u, "Glow", [(-.72, 5.15), (-.56, 5.55), (-.5, 5.15), (-.72, 5.15)], 64, 0, False)
    hg = b.node("heat")
    for x in (-1.45, 1.45):
        for y in (-.75, -1.45 + .7): pass
        spun(hg, "Glow", (x, 1.5, -3.05), (x, 1.62, -3.05), [(0, .5), (1, .46)], 20)
        for y in (-1.75, -1.1, -.45, .2): spun(hg, "Glow", (x, y, -3.05), (x, y + .1, -3.05), [(0, 1.13), (1, 1.13)], 32)
    # ---- the back: a red terminal box with two brass posts and a rating plate
    p.slab("Secondary", face((0, -4.05, -3.3), Vector(X), Vector(Z), Vector((0, -1, 0))), box(-1.55, -1.15, 1.55, 1.15, .3), .9, .16)
    for x in (-1.25, 1.25):
        for z in (-4.1, -2.5): p.bolt(face((x, -4.95, z), Vector(X), Vector(Z), Vector((0, -1, 0))), 0, 0, 0, .16)
    label(p, face((0, -4.95, -3.55), Vector(X), Vector(Z), Vector((0, -1, 0))), 1.6, .8, "Ivory", 3, 7)
    for x in (-.75, .75):
        spun(p, "Ivory", (x, -4.5, -2.2), (x, -4.5, -1.85), [(0, .42), (.3, .5), (.6, .34), (1, .42)], 16); spun(p, "Gold", (x, -4.5, -1.85), (x, -4.5, -1.35), [(0, .18), (.4, .18), (.45, .3), (.8, .3), (1, .1)], 6)
        pipe(p, "Hardware", [(x, -4.7, -4.3), (x * 1.5, -5.1, -5.0), (x * 2.0, -4.6, -5.5)], .18, 8, 4)
    p.slab("Hardware", face((0, -3.8, -4.55), Vector(X), Vector(Z), Vector((0, -1, 0))), box(-1.8, -.3, 1.8, .3, .1), .5, .08)
    b.spots["dome"] = DOME
    b.shine = dict(Primary=(.82, .4), Secondary=(.3, .33), Accent=(.92, .28), Detail=(.88, .3), Hardware=(.55, .45), Copper=(.92, .3), Ivory=(.05, .4), Red=(.3, .35), Gold=(.95, .24))


    return b
