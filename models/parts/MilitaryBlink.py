"""MilitaryBlink, "Quickstep". Military blink, "Quickstep". The gun of an ejection seat: a rocket catapult between telescoping tubes, the parachute packed on its head. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(Primary="#66723a", Secondary="#b3a878", Accent="#f2b311", Hardware="#141518", Detail="#c8ccd0", Red="#c8261b", Gold="#c9963c", Ivory="#e6e2d4", Foam="#7c7c46", Copper="#c9733a")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc278"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def burn(point, _facing):
    """The chamber is full of churning fire: dark smoke, orange tongues and a white heart. The nozzle throats glow evenly."""
    if point.xy.length > 2.3 or not -2.1 < point.z < 1.6:
        return 1.0
    p = Vector((point.x, point.y, point.z * .7))
    g = 0.5 + 0.5 * noise.noise(p * 1.1 + noise.noise_vector(p * .9) * 1.6)
    g = 0.65 * g + 0.35 * (0.5 + 0.5 * noise.noise(p * 2.7))
    hot = min(1, max(0, (g - 0.4) / 0.22))
    heart = max(0, 1 - abs(point.z + .3) / 1.4) * hot
    return (0.45 + 0.55 * hot, 0.14 + 0.55 * hot + 0.3 * heart, 0.03 + 0.2 * hot + 0.55 * heart)


SHADES = {"Glow": burn}


def build():
    b = Remake("MilitaryBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V_ = lambda x, y, z: Vector((x, y, z)); P2 = lambda a, r, z=0: V_(math.cos(a) * r, math.sin(a) * r, z)
    zs = lambda q, ch, z0, z1, prof, n=40: spun(q, ch, (0, 0, z0), (0, 0, z1), prof, n)
    FR = lambda x, z, y, s=1: frame((x, y, z), (-s, 0, 0), (0, 0, 1))
    RF = lambda a, r, z: face(P2(a, r, z), (-math.sin(a), math.cos(a), 0), Z, (math.cos(a), math.sin(a), 0))
    def bolts(q, z, r, n, s=.2, turn=0.0): 
        for i in range(n): q.bolt(RF(TAU * i / n + turn, r, z), 0, 0, 0, s)
    def topbolts(q, z, r, n, s=.22, turn=0.0):
        for i in range(n): q.bolt(frame(P2(TAU * i / n + turn, r, z), X, Y), 0, 0, 0, s)
    def hazard(q, z0, z1, r, n=18, tw=.35):
        zs(q, "Accent", z0, z1, ring(r - .3, r, z1 - z0, .05), 48)
        for i in range(n):
            a = TAU * i / n; w = TAU / n * .5
            q.loft("Hardware", FLAT, [[tuple(P2(a, r + d, z0 + .06)), tuple(P2(a + w, r + d, z0 + .06)), tuple(P2(a + w + tw, r + d, z1 - .06)), tuple(P2(a + tw, r + d, z1 - .06))] for d in (-.02, .06)])
    # the foot
    zs(p, "Hardware", -7, -6.35, [(0, 5.3), (.3, 5.6), (1, 5.3)], 8); zs(p, "Primary", -6.4, -5.9, [(0, 4.7), (.5, 4.7), (1, 4.3)], 8); topbolts(p, -6.35, 5.0, 8, .28, TAU / 16); topbolts(p, -5.9, 3.9, 8, .2)
    # the breech: the block that the gun is fired from
    zs(p, "Hardware", -5.95, -4.6, [(0, 3.1), (.2, 3.4), (.8, 3.4), (1, 3.0)], 40); hazard(p, -5.55, -4.95, 3.5)
    zs(p, "Detail", -4.65, -4.3, ring(1.5, 3.2, .35, .08)); bolts(p, -4.47, 3.2, 12, .14)
    # the rocket motor with four canted nozzles
    zs(p, "Primary", -4.35, -2.5, [(0, 2.4), (.1, 2.65), (.9, 2.65), (1, 2.4)])
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; d = V_(math.cos(a) * .82, math.sin(a) * .82, -.57).normalized(); o = P2(a, 2.3, -3.0)
        spun(p, "Hardware", o, o + d * 1.0, [(0, 1.0), (.6, 1.0), (1, .62)], 28); spun(p, "Detail", o + d * .8, o + d * 1.25, ring(.55, .9, .45, .08), 28)
        spun(p, "Gold", o + d * 1.2, o + d * 2.5, [(0, .62), (.25, .7), (1, 1.18), (1, 1.0), (.3, .5), (0, .45)], 28); spun(p, "Red", o + d * 2.38, o + d * 2.62, ring(1.02, 1.28, .24, .05), 28)
        spun(p, "Hardware", o + d * 1.2, o + d * 1.4, [(0, .5), (1, .5)], 20)
        g_ = b.node(f"throat{i}", tuple(o + d * 1.5), None, 0); spun(g_, "Glow", V_(0, 0, 0), d * .15, [(0, .55), (1, .5)], 20)
        f = along(o, o + d)
        for j in range(6): t = TAU * j / 6; spun(p, "Detail", f @ V_(math.cos(t) * .82, math.sin(t) * .82, .75), f @ V_(math.cos(t) * .82, math.sin(t) * .82, 1.45), [(0, .14), (1, .12)], 6)
    # the combustion chamber, open behind a cage of tie rods: this is what you look into
    zs(p, "Detail", -2.55, -2.05, [(0, 2.9), (.3, 3.2), (.7, 3.2), (1, 2.8)], 48); bolts(p, -2.3, 3.2, 16, .13, .2)
    c = b.node("core", (0, 0, 0), None, 0); zs(c, "Glow", -2.05, 1.55, [(0, 1.7), (.1, 2.05), (.5, 2.2), (.9, 2.05), (1, 1.7)], 40)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12; spun(p, "Detail", P2(a, 2.75, -2.1), P2(a, 2.75, 1.6), [(0, .2), (1, .2)], 10)
        for z in (-2.1, 1.25): spun(p, "Hardware", P2(a, 2.75, z), P2(a, 2.75, z + .4), [(0, .38), (1, .34)], 6)
    for z in (-.9, .4): zs(p, "Hardware", z - .14, z + .14, ring(2.4, 2.85, .28, .06), 48); bolts(p, z, 2.83, 12, .09, TAU / 24)
    zs(p, "Detail", 1.55, 2.05, [(0, 2.8), (.3, 3.2), (.7, 3.2), (1, 2.9)], 48); bolts(p, 1.8, 3.2, 16, .13)
    zs(p, "Primary", 2.05, 3.0, [(0, 2.9), (.15, 3.1), (.8, 3.0), (1, 2.3)]); hazard(p, 2.25, 2.7, 3.16, 20)
    topbolts(p, 2.96, 2.0, 10, .18); zs(p, "Hardware", 3.0, 3.35, [(0, 1.7), (1, 1.6)], 24)
    # the two catapult tubes beside it: outer tube fixed, the inner stages ride in it
    top = b.node("rise", (0, 0, 0), None, .05)
    zs(top, "Detail", 1.6, 4.3, [(0, 1.05), (1, 1.05)], 32)  # centre ram
    zs(top, "Hardware", 3.55, 3.95, ring(1.0, 1.4, .4, .08), 32)
    for s in (1, -1):
        x = s * 5.0; T = lambda q, ch, z0, z1, prof, n=32: spun(q, ch, (x, 0, z0), (x, 0, z1), prof, n)
        ringb = lambda q, z, r, n, sz: [q.bolt(face(V_(x + math.cos(TAU * j / n) * r, math.sin(TAU * j / n) * r, z), (-math.sin(TAU * j / n), math.cos(TAU * j / n), 0), Z, (math.cos(TAU * j / n), math.sin(TAU * j / n), 0)), 0, 0, 0, sz) for j in range(n)]
        T(p, "Hardware", -6.1, -5.2, [(0, 1.2), (.2, 1.7), (.8, 1.7), (1, 1.45)]); T(p, "Primary", -5.25, -2.0, [(0, 1.45), (1, 1.45)])
        for z in (-4.9, -2.75): T(p, "Hardware", z, z + .42, ring(1.3, 1.68, .42, .09)); ringb(p, z + .21, 1.67, 8, .12)
        T(p, "Ivory", -4.1, -3.35, ring(1.35, 1.52, .75, .04)); T(p, "Red", -3.9, -3.55, ring(1.4, 1.56, .35, .03))
        T(p, "Gold", -2.05, -1.35, [(0, 1.5), (.2, 1.75), (.8, 1.75), (1, 1.35)]); ringb(p, -1.7, 1.74, 8, .14)
        T(p, "Detail", -1.4, 1.15, [(0, 1.08), (1, 1.08)]); T(p, "Secondary", -.55, -.05, ring(1.0, 1.16, .5, .04)); T(p, "Hardware", .95, 1.65, [(0, 1.2), (.3, 1.42), (.7, 1.42), (1, .95)]); ringb(p, 1.3, 1.4, 8, .1)
        T(top, "Detail", -1.0, 4.2, [(0, .68), (1, .68)], 24)
        for z in (2.35, 3.0): T(top, "Hardware", z, z + .2, ring(.6, .84, .2, .05))
        T(top, "Accent", 3.65, 4.35, [(0, .85), (.3, 1.2), (1, 1.2)])
        # clamps to the body, at two heights
        for z in (-5.0, -1.75): p.slab("Hardware", frame((s * 2.3, -.55, z - .35), X if s > 0 else (-1, 0, 0), Y) if False else frame((s * 3.1 - .8, -.6, z - .3), X, Y), box(0, 0, 1.6, 1.2, .2), .65, .1)
        pipe(top, "Hardware", [V_(x, 0, 4.6), V_(x + s * .9, 0, 4.4), V_(x + s * 1.0, 0, 3.2)], .2, 8)
    # the crosshead that joins the three rams
    def plate(q, ch, o, y0, y1, c=.16):
        if sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) < 0: o = o[::-1]
        n = inset(o, c); q.loft(ch, FLAT, [[(v.x, y0, v.y) for v in n], [(x, y0 + c, z) for x, z in o], [(x, y1 - c, z) for x, z in o], [(v.x, y1, v.y) for v in n]])
    plate(top, "Hardware", [(-6.1, 4.3), (-4.0, 4.3), (-2.6, 3.9), (2.6, 3.9), (4.0, 4.3), (6.1, 4.3), (6.1, 4.9), (5.0, 5.2), (-5.0, 5.2), (-6.1, 4.9)], -1.35, 1.35, .2)
    for s in (1, -1):
        plate(top, "Accent", [(-4.3, 4.42), (4.3, 4.42), (4.3, 5.05), (-4.3, 5.05)], s * 1.33 - .06, s * 1.33 + .06, .03)
        for i in range(12): x = -4.0 + i * .7; plate(top, "Hardware", [(x, 4.42), (x + .35, 4.42), (x + .75, 5.05), (x + .4, 5.05)], s * 1.4 - .03, s * 1.4 + .03, .01)
        for x in (-5.45, 5.45): top.bolt(FR(x, 4.7, s * 1.35, s), 0, 0, 0, .28)
    # the packed parachute: a soft olive pack, four closing flaps, webbing and a red cover over the drogue
    def pill(q, ch, rows, n=48, e=4.0): # rounded rectangle rings: (z, half x, half y)
        rings = []
        for z, hx, hy in rows:
            rings.append([(math.copysign(abs(math.cos(TAU * i / n)) ** (2 / e), math.cos(TAU * i / n)) * hx, math.copysign(abs(math.sin(TAU * i / n)) ** (2 / e), math.sin(TAU * i / n)) * hy, z) for i in range(n)])
        q.loft(ch, FLAT, rings)
    pill(top, "Hardware", [(5.15, 3.5, 2.7), (5.45, 3.7, 2.9)]); pill(top, "Foam", [(5.35, 3.3, 2.6), (5.6, 3.95, 3.25), (5.95, 4.1, 3.4), (6.15, 3.85, 3.15), (6.35, 4.0, 3.3), (6.7, 3.7, 2.95), (6.95, 2.9, 2.2)], 64, 3.4)
    for z, hx, hy in ((5.75, 4.12, 3.42), (6.45, 4.02, 3.32)): pipe(top, "Secondary", [V_(math.copysign(abs(math.cos(TAU * i / 48)) ** .59, math.cos(TAU * i / 48)) * hx, math.copysign(abs(math.sin(TAU * i / 48)) ** .59, math.sin(TAU * i / 48)) * hy, z) for i in range(49)], .09, 6, 1)
    for s in (1, -1): # risers down to the shackles on the crosshead
        for y in (-.9, .9):
            top.bent("Secondary", [V_(s * 3.6, y, 6.7), V_(s * 4.6, y, 6.0), V_(s * 4.7, y, 5.35)], [.55] * 3, .14, Y, .03)
            top.loop("Detail", [V_(s * 4.7 + math.cos(TAU * j / 14) * .34, y, 5.3 + math.sin(TAU * j / 14) * .34) for j in range(14)], .11, 8)
    for x in (-2.5, 2.5): # webbing over the pack
        pts = [V_(x, -2.9, 5.2), V_(x, -3.45, 5.9), V_(x, -2.9, 6.8), V_(x, -1.5, 7.1), V_(x, 1.5, 7.1), V_(x, 2.9, 6.8), V_(x, 3.45, 5.9), V_(x, 2.9, 5.2)]; top.bent("Secondary", pts, [1.0] * 8, .2, X, .05)
        for y in (-.33, .33): top.bent("Hardware", [q + V_(y, 0, 0) + V_(0, 0, .0) + (q - V_(q.x, 0, 5.6)).normalized() * .12 for q in pts], [.08] * 8, .05, X, .01)
        for sy in (1, -1): top.slab("Detail", FR(x, 6.05, sy * 3.4, sy), box(-.62, -.34, .62, .34, .12), .2, .05); top.slab("Hardware", FR(x, 6.05, sy * 3.58, sy), box(-.35, -.14, .35, .14, .05), .08, .02)
    for sy in (1, -1):
        top.slab("Red", frame((0, sy * .12, 6.9), X, Y), [(-1.5, 0), (1.5, 0), (1.0, sy * 1.9), (-1.0, sy * 1.9)][::sy], .22, .07)
        for x in (-.55, .55): spun(top, "Detail", (x, sy * 1.45, 7.08), (x, sy * 1.45, 7.38), [(0, .2), (.5, .13), (1, .05)], 10)
    top.loop("Accent", [V_(math.cos(TAU * j / 20) * .55, math.sin(TAU * j / 20) * .3, 7.22) for j in range(20)], .13, 8)
    for s in (1, -1): label(top, face(V_(s * 4.05, 0, 6.0), (0, 1, 0), Z, (s, 0, 0)), 1.4, .6, "Ivory", 2, 4 + s)
    # the pull loops: thick bars with yellow and black bands
    def pull(q, pts, r=.34):
        P = pipe(q, "Accent", pts, r, 10, 6); n = len(P)
        for i in range(1, n - 2, 4): pipe(q, "Hardware", [P[i], P[min(i + 2, n - 1)]], r * 1.07, 10, 1)
    for s in (1, -1): # the firing handle in front and behind, on the breech
        pull(p, [V_(-1.2, s * 3.1, -4.7), V_(-1.9, s * 4.6, -4.7), V_(-1.3, s * 5.6, -5.0), V_(0, s * 5.85, -5.1), V_(1.3, s * 5.6, -5.0), V_(1.9, s * 4.6, -4.7), V_(1.2, s * 3.1, -4.7)])
        for x in (-1.2, 1.2): spun(p, "Hardware", (x, s * 2.7, -4.7), (x, s * 3.55, -4.7), [(0, .55), (.6, .55), (1, .45)], 10)
    # gas lines from the breech up past the chamber to the upper head
    for k, (a, ch) in enumerate(((.62, "Red"), (math.pi - .62, "Gold"), (math.pi + .62, "Red"), (-.62, "Gold"))):
        braid(p, [P2(a, 3.0, -5.0), P2(a, 4.1, -4.2), P2(a + .02, 4.0, -.6), P2(a, 3.8, 1.6), P2(a, 2.8, 2.4)], .22, ch, "Detail" if k % 2 else "Copper")
        for z in (-1.3, 1.0): p.slab("Hardware", RF(a, 4.2, z), box(-.42, -.22, .42, .22, .08), .22, .05)
    # initiators with red safety covers and their remove-before-flight tags
    for s in (1, -1):
        y = s * 3.6
        spun(p, "Secondary", (s * 1.0, y, 1.35), (s * 1.0, y, 3.3), [(0, .35), (.08, .55), (.85, .55), (1, .35)], 20); spun(p, "Red", (s * 1.0, y, 3.2), (s * 1.0, y, 3.75), [(0, .68), (.6, .68), (1, .4)], 8)
        for z in (1.8, 2.7): spun(p, "Hardware", (s * 1.0, y, z), (s * 1.0, y, z + .28), ring(.45, .68, .28, .06), 20); p.slab("Hardware", frame((s * 1.0 - .3, s * 2.8 - .45, z), X, Y), box(0, 0, .6, .9, .1), .28, .05)
        p.loop("Detail", [V_(s * 1.0 + .55 + math.cos(TAU * j / 16) * .36, y + s * .35, 2.3 + math.sin(TAU * j / 16) * .36) for j in range(16)], .08, 6)
        t = b.node(f"tag{s}", (s * 1.55, y + s * .45, 2.0), None, .02); plate(t, "Red", [(-.35, 0), (.35, 0), (.4, -2.3), (0, -2.6), (-.4, -2.3)], -.04, .04, .01)
        for k in range(4): plate(t, "Ivory", [(-.22, -.5 - k * .42), (.22, -.5 - k * .42), (.22, -.68 - k * .42), (-.22, -.68 - k * .42)], -.07, .07, .01)
    gauge(p, FR(0, 2.45, 3.4, 1), .85, "Gold"); label(p, FR(0, 2.45, 3.18, -1), 2.2, .75, "Ivory", 2, 7)
    b.shine = dict(Primary=(.35, .42), Secondary=(.15, .6), Accent=(.35, .34), Detail=(.92, .26), Gold=(.9, .28), Red=(.35, .35), Ivory=(.1, .45), Foam=(.0, .8), Copper=(.95, .3), Hardware=(.6, .4))
    chips(p, 8, 3, "Primary", .6)


    # The pack on the head comes down a little, so that it stays in its block.
    for _, part, at, _turn in b.nodes:
        for mesh in part.mesh.values():
            for v in mesh.verts:
                if v.co.z + at.z > 5:
                    v.co.z = 5 + (v.co.z + at.z - 5) * .8 - at.z

    return b
