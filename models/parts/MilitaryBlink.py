"""MilitaryBlink, "Quickstep". The gun of an ejection seat: two big three-stage telescoping tubes, part way out, with a dark rocket motor and two big nozzles between them. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(Primary="#66723a", Secondary="#b3a878", Accent="#f2b311", Hardware="#141518", Detail="#c8ccd0", Red="#c8261b", Gold="#c9963c", Ivory="#e6e2d4", Foam="#7c7c46", Copper="#c9733a")
ALL = ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Copper", "Ivory", "Red", "Gold", "Foam", "Void", "Rock")
MESHES = {
    # the inner stages of the two tubes, with the crosshead, the pull loops and their tags, slide up and down
    "Accent.Slide": [("rise", ALL), ("tag*", ALL)],
    # the middle stages slide half as far
    "Detail.LampA": [("mid", ALL)],
    "Primary": [("*", ("Primary", "Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc278"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def burn(point, _facing):
    """Fire behind the slits, in the throat and deep in the nozzles: orange tongues, brighter in places."""
    g = 0.5 + 0.5 * noise.noise(point * 1.6 + noise.noise_vector(point * 0.9))
    hot = min(1, max(0, (g - 0.35) / 0.35))
    return (0.75 + 0.25 * hot, 0.3 + 0.55 * hot, 0.08 + 0.45 * hot)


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
    # the foot and the breech beam that carries both tubes
    zs(p, "Hardware", -7, -6.35, [(0, 5.3), (.3, 5.6), (1, 5.3)], 8); topbolts(p, -6.35, 5.0, 8, .28, TAU / 16); topbolts(p, -6.35, 3.6, 8, .18)
    def plate(q, ch, o, y0, y1, c=.16):
        if sum(o[i - 1][0] * o[i][1] - o[i][0] * o[i - 1][1] for i in range(len(o))) < 0: o = o[::-1]
        n = inset(o, c); q.loft(ch, FLAT, [[(v.x, y0, v.y) for v in n], [(x, y0 + c, z) for x, z in o], [(x, y1 - c, z) for x, z in o], [(v.x, y1, v.y) for v in n]])
    plate(p, "Primary", [(-4.4, -6.4), (4.4, -6.4), (4.4, -5.5), (2.6, -4.7), (-2.6, -4.7), (-4.4, -5.5)], -1.5, 1.5, .2)
    for x in (-1.7, 0, 1.7):
        for sy in (1, -1): p.bolt(FR(x, -5.45, sy * 1.5, sy), 0, 0, 0, .25)
    mid = b.node("mid", (0, 0, .45), None, .05); top = b.node("rise", (0, 0, .9), None, .05)  # half way out: the game slides them both ways
    # ---- the two tubes: three stages each, every one clearly thinner than the one below, with a heavy collar at each step
    for s in (1, -1):
        x = s * 4.55; T = lambda q, ch, z0, z1, prof, n=40: spun(q, ch, (x, 0, z0), (x, 0, z1), prof, n)
        def ringb(q, z, r, n, sz, ch="Detail"):
            for j in range(n): a = TAU * j / n + .3; q.bolt(face(V_(x + math.cos(a) * r, math.sin(a) * r, z), (-math.sin(a), math.cos(a), 0), Z, (math.cos(a), math.sin(a), 0)), 0, 0, 0, sz, ch)
        # outer tube: olive, with bands
        T(p, "Hardware", -6.4, -5.6, [(0, 1.7), (.2, 2.3), (.8, 2.3), (1, 2.05)]); T(p, "Primary", -5.65, -2.0, [(0, 1.95), (1, 1.95)])
        for z in (-5.25, -3.1): T(p, "Hardware", z, z + .4, ring(1.8, 2.14, .4, .08)); ringb(p, z + .2, 2.13, 10, .13)
        T(p, "Ivory", -4.55, -3.55, ring(1.85, 2.02, 1.0, .04)); T(p, "Red", -4.25, -3.85, ring(1.9, 2.06, .4, .03))
        T(p, "Accent", -2.3, -1.6, [(0, 2.0), (.15, 2.4), (.85, 2.4), (1, 2.0)]); T(p, "Hardware", -1.65, -1.45, [(0, 2.1), (1, 1.75)]); ringb(p, -1.95, 2.39, 12, .16, "Hardware")
        # middle stage: bright metal
        T(mid, "Detail", -3.9, 1.5, [(0, 1.45), (1, 1.45)])
        for z in (-1.0, -.55): T(mid, "Hardware", z, z + .18, ring(1.35, 1.52, .18, .04))
        T(mid, "Accent", 1.0, 1.65, [(0, 1.5), (.15, 1.82), (.85, 1.82), (1, 1.5)]); ringb(mid, 1.33, 1.81, 10, .14, "Hardware")
        # inner stage: yellow, banded black
        T(top, "Accent", -1.6, 4.4, [(0, .95), (1, .95)], 32)
        for z in (1.95, 2.6, 3.25): T(top, "Hardware", z, z + .32, ring(.85, 1.02, .32, .04), 32)
        T(top, "Hardware", 3.95, 4.5, [(0, 1.0), (.3, 1.35), (1, 1.35)])
        for sy in (1, -1):
            p.slab("Secondary", FR(x, -2.85, sy * 1.9, sy), box(-.55, -.42, .55, .42, .1), .25, .07)
            for dx in (-.32, .32): p.bolt(FR(x, -2.85, sy * 2.15, sy), dx, 0, 0, .11)
    # ---- the crosshead that joins the tubes, rides on top
    plate(top, "Hardware", [(-5.9, 4.45), (5.9, 4.45), (5.9, 5.0), (5.0, 5.3), (-5.0, 5.3), (-5.9, 5.0)], -.8, .8, .2)
    for sy in (1, -1):
        for i in range(14): xx = -4.6 + i * .66; plate(top, "Accent", [(xx, 4.55), (xx + .34, 4.55), (xx + .72, 5.18), (xx + .38, 5.18)], sy * .83 - .05, sy * .83 + .05, .01)
        for xx in (-5.35, 5.35): top.bolt(FR(xx, 4.85, sy * .8, sy), 0, 0, 0, .26)
    for xx in (-3.0, -1.0, 1.0, 3.0): top.bolt(frame((xx, 0, 5.3), X, Y), 0, 0, 0, .26)
    # ---- the rocket motor between the tubes: a dark case with bands, an injector head and a thin window of fire in front
    zs(p, "Hardware", -2.3, 2.2, [(0, 1.5), (.08, 1.95), (.92, 1.95), (1, 1.6)], 40)
    for z in (-1.75, -.25, 1.3): zs(p, "Primary", z, z + .42, ring(1.8, 2.14, .42, .09), 48); bolts(p, z + .21, 2.13, 14, .11)
    zs(p, "Detail", 2.2, 2.75, [(0, 1.75), (.3, 2.05), (.7, 2.05), (1, 1.6)], 40); bolts(p, 2.45, 2.04, 12, .12)
    zs(p, "Primary", 2.75, 3.45, [(0, 1.55), (.5, 1.35), (1, .7)], 32); topbolts(p, 3.2, .95, 6, .16)
    zs(p, "Gold", 3.4, 3.8, [(0, .6), (1, .5)], 8)
    c = b.node("core", (0, 0, 0), None, 0)
    for sy in (1, -1):
        for xx in (-.6, 0, .6): c.slab("Glow", FR(xx, .63, sy * 1.9, sy), box(-.13, -.6, .13, .6, .1), .14, .03)
        p.band("Detail", FR(0, .63, sy * 1.93, sy), box(-1.0, -.82, 1.0, .82, .25), 0, .2, 0, .24)
    # the throat: a neck under the motor with a ring of fire in it
    zs(p, "Detail", -2.75, -2.3, [(0, 1.3), (1, 1.5)], 32)
    zs(c, "Glow", -3.1, -2.75, [(0, 1.0), (1, 1.0)], 32)
    for i in range(8):
        a = TAU * i / 8; spun(p, "Hardware", P2(a, 1.25, -3.3), P2(a, 1.25, -2.6), [(0, .14), (1, .14)], 8)
    zs(p, "Hardware", -3.75, -3.1, [(0, 1.25), (.3, 1.45), (1, 1.2)], 32)
    zs(p, "Detail", -4.75, -3.7, [(0, .8), (1, .8)], 20)
    # ---- two big nozzles, to the front and the back, canted down
    for i, sy in enumerate((1, -1)):
        d = V_(0, sy * .8, -.6); o = V_(0, sy * .7, -3.1)
        spun(p, "Hardware", o, o + d * 1.5, [(0, 1.0), (.5, 1.0), (1, .72)], 32); spun(p, "Primary", o + d * 1.05, o + d * 1.55, ring(.7, 1.1, .5, .08), 32)
        spun(p, "Hardware", o + d * 1.5, o + d * 3.9, [(0, .75), (.2, .95), (.55, 1.5), (1, 2.05), (1, 1.82), (.45, .95), (0, .5)], 40)
        spun(p, "Gold", o + d * 2.35, o + d * 2.55, ring(1.15, 1.43, .2, .04), 40); spun(p, "Accent", o + d * 3.65, o + d * 3.95, ring(1.9, 2.18, .3, .06), 40)
        g_ = b.node(f"throat{i}", tuple(o + d * 2.2), None, 0); spun(g_, "Glow", V_(0, 0, 0), d * .15, [(0, .85), (1, .75)], 24)
        f = along(o, o + d)
        for j in range(8): t = TAU * j / 8; spun(p, "Detail", f @ V_(math.cos(t) * 1.12, math.sin(t) * 1.12, 1.5), f @ V_(math.cos(t) * 1.98, math.sin(t) * 1.98, 3.65), [(0, .1), (1, .1)], 6)
    # gas lines from the breech up to the injector head
    for k, (a, ch) in enumerate(((.78, "Red"), (math.pi - .78, "Gold"), (math.pi + .78, "Red"), (-.78, "Gold"))):
        braid(p, [P2(a, 2.3, -5.0), P2(a, 2.7, -3.6), P2(a, 2.45, -.5), P2(a, 2.4, 2.2), P2(a, 1.5, 3.1)], .2, ch, "Detail" if k % 2 else "Copper")
        p.slab("Hardware", RF(a, 2.55, .55), box(-.36, -.2, .36, .2, .08), .22, .05)
    # ---- large pull loops in yellow and black on the crosshead, one to the front and one to the back
    def pull(q, pts, r=.34):
        P = pipe(q, "Accent", pts, r, 10, 6); n = len(P)
        for i in range(1, n - 2, 4): pipe(q, "Hardware", [P[i], P[min(i + 2, n - 1)]], r * 1.08, 10, 1)
    for sy in (1, -1):
        pull(top, [V_(-1.1, sy * .8, 4.8), V_(-2.4, sy * 2.6, 5.15), V_(-2.6, sy * 5.0, 5.0), V_(-1.2, sy * 6.4, 4.7), V_(1.2, sy * 6.4, 4.7), V_(2.6, sy * 5.0, 5.0), V_(2.4, sy * 2.6, 5.15), V_(1.1, sy * .8, 4.8)], .46)
        for xx in (-1.0, 1.0): spun(top, "Detail", (xx * 1.1, sy * .65, 4.8), (xx * 1.1, sy * 1.45, 4.92), [(0, .6), (.6, .6), (1, .46)], 12)
        t = b.node(f"tag{sy}", (sy * 1.5, sy * 6.2, 5.2), None, .02); plate(t, "Red", [(-.32, 0), (.32, 0), (.36, -1.9), (0, -2.15), (-.36, -1.9)], -.04, .04, .01)
        for k in range(3): plate(t, "Ivory", [(-.2, -.45 - k * .42), (.2, -.45 - k * .42), (.2, -.62 - k * .42), (-.2, -.62 - k * .42)], -.07, .07, .01)
    # ---- the parachute: a small pack strapped to the back of the motor's head
    p.slab("Foam", face(V_(0, -2.55, 2.35), (-1, 0, 0), Z, (0, -1, 0)), box(-1.15, -.75, 1.15, .75, .35), .8, .22)
    for xx in (-.6, .6): p.slab("Secondary", face(V_(xx, -3.02, 2.35), (-1, 0, 0), Z, (0, -1, 0)), box(-.17, -.9, .17, .9, .05), .2, .04); p.bolt(face(V_(xx, -3.14, 2.85), (-1, 0, 0), Z, (0, -1, 0)), 0, 0, 0, .11)
    p.slab("Red", face(V_(0, -3.05, 2.05), (-1, 0, 0), Z, (0, -1, 0)), box(-.35, -.22, .35, .22, .08), .12, .03)
    gauge(p, face(V_(0, 2.0, 2.45), (-1, 0, 0), Z, (0, 1, 0)), .75, "Gold")
    b.shine = dict(Primary=(.35, .42), Secondary=(.15, .6), Accent=(.35, .34), Detail=(.92, .26), Gold=(.9, .28), Red=(.35, .35), Ivory=(.1, .45), Foam=(.0, .8), Copper=(.95, .3), Hardware=(.6, .4))
    chips(p, 8, 3, "Primary", .6)


    return b
