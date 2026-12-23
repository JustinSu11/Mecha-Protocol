"""WarlordEmp, "Silencer". Warlord EMP, "Silencer", Night Raid. A dark lantern: black blades folded around a room lined with foam wedges, one ember in the middle. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#4b35b8", Secondary="#24222e", Accent="#bd8f3c", Hardware="#4a4956", Detail="#b4b2c0", Foam="#2e2468", Rock="#1c0f0c", Copper="#a9692c", Ivory="#d8d0bd", Gold="#e0ab3c", Red="#c81f18")
MESHES = {
    # the ember turns slowly in its lantern
    "Glow.HaloA": [("ember", ("Glow",))],
    "Detail.HaloA": [("ember", ("Detail", "Ivory", "Rock", "Hardware", "Secondary", "Foam", "Accent"))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void", "Detail", "Ivory", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc050"


def coal(point, _facing):
    """The ember: a dark crust with bright cracks. The slot under the lantern stays violet."""
    if point.z < -3.0:
        return (0.62, 0.45, 1.0)
    s = 0.5 + 0.5 * noise.noise(point * 1.7) + 0.35 * noise.noise(point * 3.9)
    crack = max(0.0, 1.0 - abs(noise.noise(point * 1.9)) * 5.0)
    s = min(1, max(0, (s - 0.45) * 1.3 + crack))
    return (0.3 + 0.7 * s, 0.03 + 0.8 * s * s, 0.6 * s * s * s)


SHADES = {"Glow": coal}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("WarlordEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z)); D = math.radians
    def fr(a, r, z=0, u=0): e, t = P2(a, 1), P2(a + math.pi / 2, 1); return face(e * r + t * u + Vector((0, 0, z)), t, Vector(Z), e)
    def zt(q, ch, prof, n=48, o=0): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    def zs(q, ch, prof, n=48, o=0): q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof])
    WALLS, WINS, CORN = [D(0), D(120), D(240)], [D(60), D(180), D(300)], [D(60 * i + 30) for i in range(6)]
    # ---- mounting foot: a dark plate with bolts
    zs(p, "Hardware", [(-7, 4.9), (-6.75, 5.25), (-6.35, 5.25), (-6.15, 4.8)], 8, D(22.5))
    for i in range(8):
        a = D(45 * i); p.bolt(frame(P2(a, 4.75, -6.2), X, Y), 0, 0, 0, .27)
        p.slab("Secondary", fr(a, 4.82, -6.55), box(-1.0, -.22, 1.0, .22, .1), .16, .05)
    # ---- the font of the lantern: an indigo tank with brass bands, and a brass choke coil around its neck
    zs(p, "Primary", [(-6.2, 3.3), (-5.9, 4.15), (-5.1, 4.3), (-4.7, 3.7), (-4.5, 3.2)], 32)
    zt(p, "Accent", [(-6.15, 3.6), (-6.15, 4.3), (-5.95, 4.45), (-5.75, 4.15), (-5.75, 3.6)]); zt(p, "Accent", [(-4.75, 3.0), (-4.75, 3.95), (-4.55, 4.05), (-4.4, 3.8), (-4.4, 3.0)])
    coil(p, "Copper", (0, 0, -5.72), (0, 0, -4.82), 4.55, 5, .15, 7, 40)
    for i in range(6):
        a = D(60 * i); p.slab("Hardware", fr(a, 4.45, -5.27), box(-.28, -.72, .28, .72, .1), .42, .07); p.bolt(fr(a, 4.87, -5.27), 0, .42, 0, .15); p.bolt(fr(a, 4.87, -5.27), 0, -.42, 0, .15)
    # a slot of light under the room
    u_ = b.node("slot", (0, 0, 0), None, 0); zt(u_, "Glow", [(-4.45, 2.9), (-4.45, 3.55), (-4.12, 3.55), (-4.12, 2.9)])
    for i in range(12): p.slab("Hardware", fr(D(30 * i + 15), 3.45, -4.28), box(-.16, -.3, .16, .3), .34, .04)
    # ---- the room: a floor, a ceiling with a round opening, six posts
    zs(p, "Hardware", [(-4.15, 4.6), (-3.95, 5.0), (-3.55, 5.0), (-3.4, 4.6)], 6, D(30)); zt(p, "Accent", [(-3.75, 4.9), (-3.75, 5.12), (-3.55, 5.12), (-3.55, 4.9)], 6, D(30))
    zt(p, "Hardware", [(3.0, 2.5), (3.0, 4.6), (3.2, 5.05), (3.6, 5.05), (3.75, 4.6), (3.75, 2.5)], 6, D(30)); zt(p, "Accent", [(3.3, 4.95), (3.3, 5.17), (3.5, 5.17), (3.5, 4.95)], 6, D(30))
    for i, a in enumerate(CORN):
        zc = lambda z, r: P2(a, r, z)
        spun(p, "Hardware", zc(-3.5, 4.78), zc(3.1, 4.78), [(0, .36), (1, .36)], 10)
        for z, h in ((-3.4, .7), (-.55, .5), (2.4, .7)): spun(p, "Accent", zc(z, 4.78), zc(z + h, 4.78), [(0, .4), (.15, .55), (.85, .55), (1, .4)], 14)
        p.slab("Secondary", fr(a, 5.0, -2.0), box(-.3, -.85, .3, .85, .12), .32, .07); p.slab("Secondary", fr(a, 5.0, 1.2), box(-.3, -.85, .3, .85, .12), .32, .07)
        for z in (-2.5, -1.5, .7, 1.7): p.rivet(fr(a, 5.32, z), 0, 0, 0, .14)
        p.bolt(fr(a, 5.3, -.3), 0, 0, 0, .2); p.bolt(frame(zc(-3.4, 4.62), X, Y), 0, 0, 0, .2); p.bolt(frame(zc(3.75, 4.5), X, Y), 0, 0, 0, .24)
    # ---- foam wedges: each one a ridge, lying or standing by turns, as in a silent room
    def wedge(c, n, u, v, w, h, d, turn, ch="Foam"):
        c, n, u, v = Vector(c), Vector(n), Vector(u), Vector(v); a1, a2 = (u, v) if turn else (v, u); ww, hh = (w, h) if turn else (h, w)
        base = [c + a1 * (x * ww / 2) + a2 * (y * hh / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mid = [c + n * (d * .28) + a1 * (x * ww / 2) + a2 * (y * hh / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tip = [c + n * d + a1 * (x * ww * .47) + a2 * (y * .07) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p.loft(ch, FLAT, [[tuple(q) for q in r] for r in (base, mid, tip)])
        pipe(p, 'Primary', [tip[0].lerp(tip[3], .5), tip[1].lerp(tip[2], .5)], .055, 5, 1)
    for a in WALLS:
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab("Hardware", fr(a, 4.0, -.2), box(-2.35, -3.3, 2.35, 3.3, .2), .4, .08)
        for i in range(3):
            for j in range(5): wedge(e * 4.0 + t * (-1.36 + 1.36 * i) + Vector((0, 0, -2.75 + 1.27 * j)), -e, t, Vector(Z), 1.28, 1.2, 1.35, (i + j) % 2)
    for k in range(12):
        a = D(30 * k + 15); e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        wedge(e * 3.45 + Vector((0, 0, -3.42)), (0, 0, 1), e, t, 1.15, 1.6, .85, k % 2); wedge(e * 3.5 + Vector((0, 0, 3.02)), (0, 0, -1), e, t, 1.1, 1.6, .75, (k + 1) % 2)
    # ---- the walls outside: an indigo plate, and three black blades that lie over each other on it
    def blade(f, pts, depth, rim="Accent", ch="Secondary"):
        p.slab(ch, f, pts, depth, .1); n = len(pts)
        pipe(p, rim, [f @ Vector((x, y, depth * .55)) for x, y in pts[:n // 2 + 1]], .1, 6, 2)
    def pin(f, x, y, z, r=.3): m = f @ Matrix.Translation((x, y, z)); o = m @ Vector((0, 0, 0)); n = (m.to_3x3() @ Vector(Z)).normalized(); spun(p, "Accent", o, o + n * .28, [(0, r * 1.15), (.7, r * 1.15), (1, r)], 14); spun(p, "Detail", o + n * .25, o + n * .5, [(0, r * .6), (1, r * .45)], 6)
    for a in WALLS:
        f = fr(a, 4.4, -.2)
        p.armor("Primary", f, box(-2.3, -3.15, 2.3, 3.15, .9), .25, None, "Accent", True)
        for j, y0 in enumerate((-2.55, -.75, 1.05)):
            o = [(-2.25, y0 + .1), (-.9, y0 - .45), (.8, y0 - .35), (2.3, y0 + .55), (2.3, y0 + 1.0), (.9, y0 + .75), (-.6, y0 + 1.0), (-2.25, y0 + 1.5)]
            blade(f @ Matrix.Translation((0, 0, .3 + .14 * j)), o, .28); pin(f, -1.85, y0 + .7, .58 + .14 * j, .32)
            p.rivet(f, .5, y0 + .25, .58 + .14 * j, .11); p.rivet(f, 1.5, y0 + .6, .58 + .14 * j, .11)
        label(p, f @ Matrix.Translation((.9, 2.55, .42)), 1.5, .8, "Accent", 3, 7)
    # ---- the windows: a brass frame, and two curved blades from the sides that leave an eye-shaped opening
    for k, a in enumerate(WINS):
        f = fr(a, 4.35, -.2)
        p.band("Accent", f, box(-2.3, -3.15, 2.3, 3.15, .8), 0, .34, 0, .3); p.rivets(f, inset(box(-2.3, -3.15, 2.3, 3.15, .8), .17), .3, .9)
        for s in (-1, 1):
            g_ = f @ Matrix.Diagonal((s, 1, 1, 1)) if False else f
            arc_ = [(s * (1.65 + .45 * (abs(y) / 3.0) ** 2), y) for y in (-2.85, -2.1, -1.2, 0, 1.2, 2.1, 2.85)]
            o = arc_ + [(s * 2.25, 2.5), (s * 2.25, -2.5)]
            if s > 0: o = o[::-1]
            p.slab("Secondary", f @ Matrix.Translation((0, 0, .12)), o, .3, .08)
            pipe(p, "Primary", [f @ Vector((x, y, .42)) for x, y in arc_], .13, 7, 3)
            pin(f, s * 2.02, -1.9, .4, .24); pin(f, s * 2.02, 1.9, .4, .24)
            p.slab("Hardware", f @ Matrix.Translation((s * 2.05, 0, .4)), box(-.24, -.8, .24, .8, .1), .22, .05)
            for y in (-.45, 0, .45): p.slab("Detail", f @ Matrix.Translation((s * 2.05, y, .6)), box(-.3, -.07, .3, .07), .12, .02)
        for y in (-2.75, 2.75): pipe(p, "Hardware", [f @ Vector((-1.9, y, .05)), f @ Vector((1.9, y, .05))], .16, 8, 1)
    # ---- the free end: six black blades closed like a shutter, over them the tiered cap of a lantern with an open middle
    zt(p, "Hardware", [(3.7, 4.2), (3.7, 4.95), (4.0, 5.1), (4.15, 4.7), (4.15, 4.2)])
    for i in range(24): p.rivet(frame(P2(D(15 * i + 7), 4.85, 4.1), X, Y), 0, 0, 0, .13)
    for i in range(6):
        a = D(60 * i); z = 4.05 + .11 * i; f = frame((0, 0, z), X, Y)
        pt = lambda r, g: (math.cos(a + D(g)) * r, math.sin(a + D(g)) * r)
        o = [pt(5.0, -8), pt(5.05, 18), pt(4.9, 46), pt(3.6, 70), pt(2.35, 84), pt(2.3, 58), pt(3.0, 34), pt(3.7, 4)]
        p.slab("Secondary", f, o, .22, .07); pipe(p, "Accent", [f @ Vector((*pt(r, g), .22)) for r, g in ((3.72, 4), (3.0, 34), (2.3, 58), (2.35, 84))], .09, 6, 3)
        pipe(p, "Primary", [f @ Vector((*pt(r, g), .2)) for r, g in ((4.5, 6), (4.15, 34), (3.2, 62))], .17, 7, 3)
        pin(f, *pt(4.55, 2), .2, .28)
    for i in range(6):
        a = D(60 * i + 40); pipe(p, "Hardware", [P2(a, 4.2, 4.2), P2(a, 3.6, 5.15), P2(a, 2.95, 5.45)], .19, 8, 4)
    zt(p, "Primary", [(5.25, 2.35), (5.2, 3.35), (5.38, 3.45), (5.95, 2.75), (5.95, 2.35)], 36); zt(p, "Accent", [(5.15, 2.9), (5.15, 3.5), (5.33, 3.58), (5.42, 3.4), (5.3, 2.9)], 36)
    for i in range(6): a = D(60 * i + 10); spun(p, "Hardware", P2(a, 2.45, 5.8), P2(a, 2.3, 6.45), [(0, .2), (1, .17)], 8)
    zt(p, "Secondary", [(6.35, 1.75), (6.3, 2.65), (6.45, 2.75), (6.95, 2.15), (6.95, 1.75)], 36); zt(p, "Accent", [(6.85, 1.65), (6.85, 2.15), (7.05, 2.15), (7.1, 1.9), (7.05, 1.65)], 36)
    for i in range(18): a = D(20 * i); p.rivet(frame(P2(a, 3.02, 5.7), P2(a + math.pi / 2, 1), Vector((-math.cos(a) * .7, -math.sin(a) * .7, .7))), 0, 0, 0, .12)
    # ---- two folding handles, a wick wheel with a gauge, and leads from the coil up into the posts
    for a in (D(0), D(120)):
        e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        for s in (-1, 1): spun(p, "Accent", e * 5.0 + t * (s * .25) + Vector((0, 0, .1)), e * 5.0 + t * (s * .85) + Vector((0, 0, .1)), [(0, .34), (1, .34)], 12)
        pipe(p, "Hardware", [e * 5.05 + t * .8 + Vector((0, 0, .1)), e * 5.9 + t * .85 + Vector((0, 0, -.5)), e * 6.2 + t * .5 + Vector((0, 0, -2.0)), e * 6.2 - t * .5 + Vector((0, 0, -2.0)), e * 5.9 - t * .85 + Vector((0, 0, -.5)), e * 5.05 - t * .8 + Vector((0, 0, .1))], .2, 8, 4)
        spun(p, "Secondary", e * 6.2 - t * .65 + Vector((0, 0, -2.0)), e * 6.2 + t * .65 + Vector((0, 0, -2.0)), [(0, .3), (.1, .42), (.9, .42), (1, .3)], 14)
    gauge(p, fr(D(60), 4.75, -5.25), .85, "Accent")
    for a in (D(180), D(300)):
        spun(p, "Accent", P2(a, 4.2, -5.25), P2(a, 5.9, -5.25), [(0, .25), (.6, .25), (.62, .7), (.9, .7), (1, .55)], 16)
        for i in range(10): c = P2(a, 5.6, -5.25); t = P2(a + math.pi / 2, 1); o = c + t * math.cos(TAU * i / 10) * .7 + Vector((0, 0, math.sin(TAU * i / 10) * .7)); spun(p, "Detail", o - P2(a, .22), o + P2(a, .22), [(0, .11), (1, .11)], 6)
    for a in (D(15), D(105), D(255)):
        braid(p, [P2(a, 4.35, -5.3), P2(a + .03, 5.9, -5.0), P2(a + D(12), 5.7, -3.7), P2(a + D(15), 4.7, -3.75)], .17, "Accent", "Hardware")
    # ---- the ember: a broken coal held in a brass claw over a burner
    spun(p, "Accent", (0, 0, -3.5), (0, 0, -2.0), [(0, 1.5), (.25, 1.3), (.3, .55), (.8, .5), (.85, .95), (1, 1.1)], 24)
    for i in range(4):
        a = D(90 * i + 45); pipe(p, "Accent", [P2(a, .7, -2.4), P2(a, 2.4, -2.0), P2(a, 2.45, -.4), P2(a, 1.9, .35)], lambda t: .2 * (1 - .6 * t), 8, 5)
    m = b.node("ember", (0, 0, -.35), None, .03); rr = random.Random(4); S = []
    for i in range(22):
        y = 1 - 2 * (i + .5) / 22; q = math.sqrt(1 - y * y); g = i * 2.39996; S.append((Vector((math.cos(g) * q, math.sin(g) * q, y)) + Vector((rr.uniform(-.2, .2), rr.uniform(-.2, .2), rr.uniform(-.2, .2)))).normalized())
    from mathutils import noise
    def ball(bm):
        for v in bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)["verts"]: d = v.co.normalized(); v.co = d * (1.95 * (1 + .14 * noise.noise(d * 2.3) + .08 * noise.noise(d * 5)))
    for i, s in enumerate(S):
        planes = []
        for j, o in enumerate(S):
            if i == j or (o - s).length > 1.3: continue
            n = (o - s).normalized(); planes.append(((o + s) / 2 * 1.65 - n * rr.uniform(.07, .17), n))
        shard(m, "Rock", ball, planes)
    bmesh.ops.create_icosphere(m.mesh["Glow"], subdivisions=4, radius=1.78)
    b.shine = dict(Primary=(.4, .34), Secondary=(.6, .32), Accent=(.9, .28), Hardware=(.7, .4), Detail=(.9, .28), Foam=(0, .95), Rock=(.1, .8), Copper=(.95, .25))


    return b
