"""SiegeEmp, "BellRinger". Bell Ringer, rarity 6: a flat bronze gong face with a bolted boss over an open room: two tall copper electromagnets arc to the armature of an iron striker that touches the rim. The mech is at -z"""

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
    # ---- foot: an octagon plate of iron, a red deck with brass bands and rivets
    zl(p, "Hardware", [(-7, 5.6), (-6.82, 6.0), (-6.38, 6.0), (-6.2, 5.6)], 8, TAU / 16)
    for i in range(8): p.bolt(FLAT, math.cos(TAU * i / 8) * 5.45, math.sin(TAU * i / 8) * 5.45, -6.25, .28)
    zl(p, "Secondary", [(-6.25, 4.6), (-6.05, 4.95), (-5.7, 4.95), (-5.5, 4.6)], 48)
    zr(p, "Accent", -5.82, -5.64, 4.7, 5.08, 48, .05)
    for i in range(28): p.rivet(side(TAU * (i + .5) / 28, 4.93, -5.98), 0, 0, 0, .11)
    # ---- two tall electromagnets: red flanges, copper windings, iron cores, and pole shoes that reach for each other
    for s in (-1, 1):
        x = 3.7 * s
        spun(p, "Hardware", (x, 0, -5.6), (x, 0, .3), [(0, .8), (1, .8)], 20)
        for z0, z1 in ((-5.55, -4.95), (-.85, -.25)): spun(p, "Red", (x, 0, z0), (x, 0, z1), [(0, 1.85), (.2, 2.1), (.8, 2.1), (1, 1.85)], 36)
        spun(p, "Copper", (x, 0, -4.95), (x, 0, -.85), [(0, 1.45), (1, 1.45)], 32); coil(p, "Copper", (x, 0, -4.88), (x, 0, -.92), 1.6, 15, .14, 6, 20)
        for z in (-3.6, -2.2): spun(p, "Ivory", (x, 0, z - .16), (x, 0, z + .16), [(0, 1.68), (.2, 1.82), (.8, 1.82), (1, 1.68)], 32)
        for i in range(8): a = TAU * (i + .5) / 8; p.bolt(frame((x, 0, -.25), X, Y), math.cos(a) * 1.55, math.sin(a) * 1.55, 0, .17)
        spun(p, "Accent", (x, 0, -.25), (x, 0, .35), [(0, 1.15), (.6, 1.15), (1, .9)], 24)
        p.slab("Hardware", frame((0, 0, .9), X, Y), box(min(s * 2.7, s * 4.55), -.85, max(s * 2.7, s * 4.55), .85, .35), 1.1, .2)
        spun(p, "Detail", (s * 2.8, 0, .9), (s * 2.0, 0, .9), [(0, .7), (.45, .7), (.5, .52), (1, .34)], 20)
        spun(p, "Gold", (s * 3.35, 0, .9), (s * 2.95, 0, .9), [(0, .82), (.2, .9), (.8, .9), (1, .82)], 20)
        for y in (-.4, .4): p.bolt(frame((s * 3.85, y, 1.48), X, Y), 0, 0, 0, .19)
        # leads from the winding down to the deck
        pipe(p, "Secondary" if s < 0 else "Hardware", [(x, -1.55, -.6), (x + s * .3, -2.5, -1.4), (x, -2.6, -4.4), (x * .7, -3.4, -5.6)], .2, 8, 5)
    p.slab("Hardware", frame((0, 0, -5.4), X, Y), box(-3.4, -1.0, 3.4, 1.0, .3), .35, .08)
    for x in (-1.2, 0, 1.2): p.bolt(frame((x, .6, -5.2), X, Y), 0, 0, 0, .2)
    # ---- two iron posts behind carry the gong
    for s in (-1, 1):
        x, y = 3.1 * s, -4.1
        spun(p, "Hardware", (x, y, -5.6), (x, y, 4.95), [(0, .46), (1, .46)], 12)
        for z, h in ((-5.55, .7), (-1.4, .5), (4.1, .8)): spun(p, "Accent", (x, y, z), (x, y, z + h), [(0, .52), (.15, .7), (.85, .7), (1, .52)], 16)
        spun(p, "Secondary", (x, y, -3.6), (x, y, -2.4), [(0, .5), (.15, .64), (.85, .64), (1, .5)], 16)
        pipe(p, "Hardware", [(x, y, -.9), (x * .55, -3.0, 2.0), (0, -.6, 3.4)], .24, 8, 4)
    pipe(p, "Hardware", [(-3.1, -4.1, 2.4), (0, -4.5, 2.4), (3.1, -4.1, 2.4)], .26, 8, 3)
    p.slab("Secondary", face((0, -4.55, -3.6), Vector(X), Vector(Z), Vector((0, -1, 0))), box(-1.7, -1.3, 1.7, 1.3, .3), .8, .14)
    for x in (-1.35, 1.35):
        for z in (-4.55, -2.65): p.bolt(face((x, -5.4, z), Vector(X), Vector(Z), Vector((0, -1, 0))), 0, 0, 0, .16)
    label(p, face((0, -5.38, -3.85), Vector(X), Vector(Z), Vector((0, -1, 0))), 1.6, .8, "Ivory", 3, 7)
    for x in (-.75, .75):
        spun(p, "Ivory", (x, -4.9, -2.3), (x, -4.9, -1.9), [(0, .4), (.3, .48), (.6, .32), (1, .4)], 16); spun(p, "Gold", (x, -4.9, -1.9), (x, -4.9, -1.4), [(0, .17), (.4, .17), (.45, .3), (.8, .3), (1, .1)], 6)
    # ---- the striker: an iron arm pivots behind, carries an armature between the poles and lays its head against the rim
    for x in (-.95, .95): p.slab("Accent", face((x, -2.3, -4.6), Vector(Y), Vector(Z), Vector((1 if x > 0 else -1, 0, 0))), [(-.7, -.65), (.7, -.65), (.45, .45), (-.45, .45)], .32, .07)
    spun(p, "Detail", (-1.45, -2.3, -4.5), (1.45, -2.3, -4.5), [(0, .16), (.05, .3), (.95, .3), (1, .16)], 12)
    PV_ = Vector((0, -2.3, -4.5)); q = b.node("hammer", tuple(PV_)); L = lambda x, y, z: Vector((x, y, z)) - PV_
    spun(q, "Hardware", L(-.75, -2.3, -4.5), L(.75, -2.3, -4.5), [(0, .5), (1, .5)], 16)
    pipe(q, "Hardware", [L(0, -2.3, -4.5), L(0, -1.3, -2.4), L(0, -.1, -.3), L(0, .1, .9), L(0, 1.6, 1.25), L(0, 3.6, .9), L(0, 5.0, .5)], .34, 10, 5)
    q.slab("Hardware", frame(L(0, 0, .9), X, Y), box(-.45, -.55, .45, .55, .18), .8, .14)
    for x in (-.45, .45): spun(q, "Detail", L(x, 0, .9), L(x * .82, 0, .9), [(0, .36), (.6, .36), (1, .24)], 16)
    q.bolt(frame(L(0, 0, 1.38), X, Y), 0, 0, 0, .28, "Detail")
    coil(q, "Accent", L(0, 2.0, 1.2), L(0, 3.4, .95), .55, 5, .11, 5, 12)
    spun(q, "Red", L(0, 4.5, .65), L(0, 5.1, .45), [(0, .45), (.2, .7), (.8, .7), (1, .55)], 8)
    bc = Vector((0, 5.65, .4))
    spun(q, "Hardware", L(0, 5.65, -.6), L(0, 5.65, 1.4), [(0, .55), (.12, .95), (.4, 1.15), (.6, 1.15), (.88, .95), (1, .55)], 28)
    spun(q, "Gold", L(0, 5.65, .15), L(0, 5.65, .65), [(0, 1.14), (.2, 1.24), (.8, 1.24), (1, 1.14)], 28)
    for k in range(5):
        a = math.pi / 2 + (k - 2) * .55; q.rivet(face(bc - PV_ + Vector((math.cos(a) * 1.27, math.sin(a) * 1.27, 0)), Vector((-math.sin(a), math.cos(a), 0)), Vector(Z), Vector((math.cos(a), math.sin(a), 0))), 0, 0, 0, .12)
    # ---- the gong: one shallow bronze face with a rolled rim and a flat bolted boss
    TILT = math.radians(22); TM = Matrix.Translation((0, 0, 3.65)) @ Matrix.Rotation(-TILT, 4, "X") @ Matrix.Translation((0, 0, -3.6))
    n0 = {ch: len(m.verts) for ch, m in p.mesh.items()}
    DOME = [(3.3, 6.3), (3.5, 6.68), (3.95, 6.68), (4.15, 6.3), (4.3, 6.0), (4.75, 5.5), (5.1, 4.6), (5.35, 3.4), (5.5, 2.3), (5.55, 1.0)]
    def dr(z):
        for (z0, r0), (z1, r1) in zip(DOME, DOME[1:]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 1.0
    def dz(r):
        for (z0, r0), (z1, r1) in zip(DOME[3:], DOME[4:]):
            if r1 <= r <= r0: return z0 + (z1 - z0) * (r0 - r) / (r0 - r1)
        return DOME[-1][0]
    inner = [(z - .4, r) for z, r in reversed(DOME[3:])] + [(3.3, 5.9)]
    zl(p, "Primary", DOME + inner + DOME[:1], 72, 0, False)
    zr(p, "Accent", 3.4, 3.78, 6.3, 6.85, 72, .14); zr(p, "Hardware", 3.92, 4.16, 6.2, 6.62, 72, .07)
    for i in range(32): p.rivet(side(TAU * (i + .5) / 32, 6.83, 3.59), 0, 0, 0, .14)
    def ring(ch, r, w, h, n=72): zl(p, ch, [(dz(r + w) - .05, r + w), (dz(r + w) + h, r + w - .06), (dz(r - w) + h, r - w + .06), (dz(r - w) - .05, r - w), (dz(r + w) - .05, r + w)], n, 0, False)
    ring("Accent", 5.75, .16, .14); ring("Secondary", 4.55, .4, .1); ring("Accent", 4.05, .08, .14); ring("Accent", 5.05, .08, .14); ring("Hardware", 3.2, .2, .08); ring("Accent", 2.75, .08, .12)
    def ond(a, r, lift=0.0):  # a frame lying on the gong
        e = P2(a, 1); t = P2(a + math.pi / 2, 1); d = (-e * .4 + Vector((0, 0, (dz(r - .3) - dz(r + .3)) / 1.5))).normalized(); n = t.cross(d).normalized(); n = n if n.z > 0 else -n; d = n.cross(t).normalized()
        return face(e * r + Vector((0, 0, dz(r))) + n * lift, t, d, n)
    for i in range(16): p.bolt(ond(TAU * (i + .5) / 16, 4.55, .12), 0, 0, 0, .2, "Gold")
    for i in range(8):
        a = TAU * i / 8 + TAU / 16; spun(p, "Hardware", *(lambda f: (f @ Vector((0, 0, -.05)), f @ Vector((0, 0, .2))))(ond(a, 3.65)), [(0, .36), (.5, .34), (1, .18)], 12)
    for i in range(40): p.rivet(ond(TAU * (i + .5) / 40, 5.4), 0, 0, 0, .09)
    for i in range(8):  # iron clamps that hold the rim
        a = TAU * i / 8; p.slab("Hardware", ond(a, 5.95, .1), box(-.4, -.55, .4, .45, .14), .28, .08); p.bolt(ond(a, 5.95, .26), 0, 0, 0, .18)
    zl(p, "Hardware", [(5.35, 2.35), (5.75, 2.35), (5.85, 2.2)], 48)
    zl(p, "Gold", [(5.8, 2.1), (6.02, 2.1), (6.12, 1.92)], 48)
    for i in range(10): p.bolt(frame(P2(TAU * i / 10, 1.68, 6.13), X, Y), 0, 0, 0, .21, "Hardware")
    zl(p, "Secondary", [(6.1, 1.22), (6.22, 1.22), (6.28, 1.1)], 40); zl(p, "Accent", [(6.26, .7), (6.4, .7), (6.46, .6)], 8)
    # under the gong: a hub and spokes of iron
    zl(p, "Hardware", [(3.0, 1.0), (3.2, 1.6), (5.1, 1.6)], 24)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16; pipe(p, "Hardware", [P2(a, 1.2, 3.5), P2(a, 3.6, 4.55), P2(a, 6.1, 3.5)], .2, 6, 3)
    zr(p, "Accent", 3.15, 3.35, 5.95, 6.4, 72, .06)
    for ch, m in p.mesh.items():
        for v in list(m.verts)[n0.get(ch, 0):]: v.co = TM @ v.co
    # the light of the ring runs on a skin just over the gong
    u = b.node("under", tuple(TM @ Vector((0, 0, 0))), (-TILT, 0, 0)); zl(u, "Glow", [(3.02, 5.6), (3.2, 5.95), (3.26, 5.6), (3.02, 5.6)], 64, 0, False)
    hg = b.node("heat")
    for s in (-1, 1):
        for z in (-4.35, -2.9, -1.45): spun(hg, "Glow", (3.7 * s, 0, z), (3.7 * s, 0, z + .14), [(0, 1.8), (1, 1.8)], 36)
        spun(hg, "Glow", (s * 2.05, 0, .9), (s * 1.93, 0, .9), [(0, .38), (1, .26)], 16)
    b.spots["dome"] = DOME
    b.shine = dict(Primary=(.82, .4), Secondary=(.3, .33), Accent=(.92, .28), Detail=(.88, .3), Hardware=(.55, .45), Copper=(.92, .3), Ivory=(.05, .4), Red=(.3, .35), Gold=(.95, .24))


    return b
