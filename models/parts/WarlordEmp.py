"""WarlordEmp, "Silencer". Warlord EMP, "Silencer", Night Raid. An open claw of six black blades folded around one big ember that arcs to their tips. The mech is at -z"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#4b35b8", Secondary="#17151f", Accent="#bd8f3c", Hardware="#4a4956", Detail="#b4b2c0", Foam="#2e2468", Rock="#1c0f0c", Copper="#a9692c", Ivory="#d8d0bd", Red="#c81f18")
MESHES = {
    # the ember turns slowly in its claw
    "Glow.HaloA": [("ember", ("Glow",))],
    "Detail.HaloA": [("ember", ("Detail", "Ivory", "Rock", "Hardware", "Secondary", "Foam", "Accent"))],
    "Primary": [("*", ("Primary", "Foam"))],
    "Secondary": [("*", ("Secondary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc050"


def coal(point, _facing):
    """The ember: a dark crust with bright cracks. The slot under it stays violet."""
    if point.z > 3.2:  # the knobs on the blade tips
        return (1.0, 0.75, 0.35)
    if point.z < -3.0:
        return (0.62, 0.45, 1.0)
    s = 0.5 + 0.5 * noise.noise(point * 1.7) + 0.35 * noise.noise(point * 3.9)
    crack = max(0.0, 1.0 - abs(noise.noise(point * 1.9)) * 5.0)
    s = min(1, max(0, (s - 0.25) * 1.2 + crack))
    return (0.55 + 0.45 * s, 0.14 + 0.75 * s * s, 0.55 * s * s * s)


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
    # ---- the room: a floor, an open ceiling ring, six thin rods. Every side is a window
    zs(p, "Hardware", [(-4.15, 4.3), (-3.95, 4.65), (-3.6, 4.65), (-3.45, 4.3)], 6, D(30)); zt(p, "Accent", [(-3.8, 4.55), (-3.8, 4.8), (-3.6, 4.8), (-3.6, 4.55)], 6, D(30))
    zt(p, "Hardware", [(3.3, 3.55), (3.3, 4.25), (3.5, 4.55), (3.75, 4.55), (3.85, 4.25), (3.85, 3.55)], 6, D(30)); zt(p, "Accent", [(3.45, 4.45), (3.45, 4.68), (3.65, 4.68), (3.65, 4.45)], 6, D(30))
    for i, a in enumerate(CORN):
        zc = lambda z, r: P2(a, r, z)
        spun(p, "Hardware", zc(-3.5, 4.3), zc(3.4, 4.3), [(0, .17), (1, .17)], 8)
        for z, h in ((-3.45, .45), (-.45, .3), (2.9, .45)): spun(p, "Accent", zc(z, 4.3), zc(z + h, 4.3), [(0, .2), (.15, .32), (.85, .32), (1, .2)], 10)
        p.bolt(frame(zc(-3.45, 4.15), X, Y), 0, 0, 0, .18); p.bolt(frame(zc(3.85, 4.1), X, Y), 0, 0, 0, .22)
    def pin(f, x, y, z, r=.3): m = f @ Matrix.Translation((x, y, z)); o = m @ Vector((0, 0, 0)); n = (m.to_3x3() @ Vector(Z)).normalized(); spun(p, "Accent", o, o + n * .28, [(0, r * 1.15), (.7, r * 1.15), (1, r)], 14); spun(p, "Detail", o + n * .25, o + n * .5, [(0, r * .6), (1, r * .45)], 6)
    def wedge(c, n, u, v, w, h, d, turn, ch="Foam"):
        c, n, u, v = Vector(c), Vector(n), Vector(u), Vector(v); a1, a2 = (u, v) if turn else (v, u); ww, hh = (w, h) if turn else (h, w)
        base = [c + a1 * (x * ww / 2) + a2 * (y * hh / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mid = [c + n * (d * .28) + a1 * (x * ww / 2) + a2 * (y * hh / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tip = [c + n * d + a1 * (x * ww * .47) + a2 * (y * .07) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p.loft(ch, FLAT, [[tuple(q) for q in r] for r in (base, mid, tip)])
        pipe(p, 'Primary', [tip[0].lerp(tip[3], .5), tip[1].lerp(tip[2], .5)], .055, 5, 1)
    for k in range(12):
        a = D(30 * k + 15); e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        wedge(e * 3.55 + Vector((0, 0, -3.47)), (0, 0, 1), e, t, .9, 1.5, .55, k % 2); wedge(e * 3.75 + Vector((0, 0, 3.32)), (0, 0, -1), e, t, .65, 1.5, .5, (k + 1) % 2)
    # ---- six black blades folded around the ember: long curved fins on the corners, three tall and three short by turns. They are the outline
    def fin(a): return face(P2(a + math.pi / 2, 0), P2(a, 1), Vector(Z), P2(a + math.pi / 2, 1))
    TIPS = []
    BIG = [(3.7, -5.1), (5.5, -4.3), (6.75, -2.2), (7.0, .4), (6.4, 2.9), (5.0, 5.1), (3.4, 6.7), (4.45, 4.3), (5.3, 2.2), (5.6, .1), (5.35, -1.9), (4.45, -3.3), (3.7, -4.0)]
    SMALL = [(3.7, -5.1), (5.4, -4.4), (6.4, -2.5), (6.6, -.4), (6.1, 1.6), (5.1, 3.1), (3.9, 4.5), (4.5, 2.6), (5.1, 1.1), (5.3, -.4), (5.1, -2.0), (4.4, -3.3), (3.7, -4.0)]
    for i, a in enumerate(CORN):
        pts = BIG if i % 2 == 0 else SMALL; f = fin(a); tip = pts[6]; TIPS.append((a, tip))
        p.slab("Secondary", f, pts, .62, .12)
        for s_ in (-1, 1):
            g_ = f @ Matrix.Translation((0, 0, s_ * .34))
            mid = [((pts[k][0] + pts[12 - k][0]) / 2, (pts[k][1] + pts[12 - k][1]) / 2) for k in range(1, 6)]
            pipe(p, "Primary", [g_ @ Vector((x, y, 0)) for x, y in mid], lambda t: .24 * (1 - .65 * t), 8, 4)
            for x, y in mid[::1]: p.rivet(f @ Matrix.Translation((0, 0, s_ * .5)), x + (.3 if y < 0 else .25), y - .45, 0, .1)
        pipe(p, "Accent", [f @ Vector((x, y, 0)) for x, y in pts[1:7]], lambda t: .2 * (1 - .4 * t), 8, 4)
        o = P2(a, pts[0][0] + .35, -4.55); t_ = P2(a + math.pi / 2, 1)
        spun(p, "Accent", o - t_ * .62, o + t_ * .62, [(0, .3), (.15, .48), (.85, .48), (1, .3)], 14); spun(p, "Detail", o - t_ * .75, o + t_ * .75, [(0, .2), (1, .2)], 6)
        c_ = P2(a, tip[0], tip[1]); spun(p, "Accent", c_ + Vector((0, 0, -.55)), c_ + Vector((0, 0, -.1)), [(0, .2), (.5, .36), (1, .24)], 10)
    tn = b.node("tips")
    for a, (r, z) in TIPS: bmesh.ops.create_icosphere(tn.mesh["Glow"], subdivisions=2, radius=.3, matrix=Matrix.Translation(P2(a, r, z)))
    # ---- the free end: a thin ring with short black shutters, wide open over the ember
    for i in range(6):
        a = D(60 * i); f = frame((0, 0, 3.92 + .05 * i), X, Y)
        pt = lambda r, g: (math.cos(a + D(g)) * r, math.sin(a + D(g)) * r)
        o = [pt(4.35, -6), pt(4.4, 20), pt(4.1, 44), pt(3.35, 40), pt(3.1, 18), pt(3.5, 0)]
        p.slab("Secondary", f, o, .18, .06); pipe(p, "Accent", [f @ Vector((*pt(r, g), .18)) for r, g in ((3.5, 0), (3.1, 18), (3.35, 40))], .08, 6, 3); pin(f, *pt(3.9, 6), .18, .24)
    gauge(p, fr(D(60), 4.75, -5.25), .85, "Accent")
    for a in (D(180), D(300)):
        spun(p, "Accent", P2(a, 4.2, -5.25), P2(a, 5.6, -5.25), [(0, .25), (.6, .25), (.62, .65), (.9, .65), (1, .5)], 16)
    for a in (D(0), D(120), D(240)):
        braid(p, [P2(a, 4.35, -5.3), P2(a + .03, 5.5, -5.0), P2(a + D(10), 5.1, -4.0), P2(a + D(16), 4.3, -3.8)], .17, "Accent", "Hardware")
    # ---- the ember: a broken coal held in a brass claw over a burner
    spun(p, "Accent", (0, 0, -3.5), (0, 0, -2.9), [(0, 1.9), (.5, 1.5), (1, 1.8)], 24)
    for i in range(3):
        a = D(120 * i + 30); pipe(p, "Accent", [P2(a, 1.4, -3.1), P2(a, 3.1, -2.4), P2(a, 3.35, -.8), P2(a, 3.0, .2)], lambda t: .18 * (1 - .6 * t), 8, 5)
    m = b.node("ember", (0, 0, -.2), None, .04); rr = random.Random(4); S = []
    for i in range(22):
        y = 1 - 2 * (i + .5) / 22; q = math.sqrt(1 - y * y); g = i * 2.39996; S.append((Vector((math.cos(g) * q, math.sin(g) * q, y)) + Vector((rr.uniform(-.2, .2), rr.uniform(-.2, .2), rr.uniform(-.2, .2)))).normalized())
    from mathutils import noise
    def ball(bm):
        for v in bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)["verts"]: d = v.co.normalized(); v.co = d * (2.9 * (1 + .14 * noise.noise(d * 2.3) + .08 * noise.noise(d * 5)))
    for i, s in enumerate(S):
        planes = []
        for j, o in enumerate(S):
            if i == j or (o - s).length > 1.3: continue
            n = (o - s).normalized(); planes.append(((o + s) / 2 * 2.45 - n * rr.uniform(.1, .24), n))
        shard(m, "Rock", ball, planes)
    bmesh.ops.create_icosphere(m.mesh["Glow"], subdivisions=4, radius=2.65)
    b.shine = dict(Primary=(.4, .34), Secondary=(.6, .32), Accent=(.9, .28), Hardware=(.7, .4), Detail=(.9, .28), Foam=(0, .95), Rock=(.1, .8), Copper=(.95, .25))
    b.spots["tips"] = [[math.cos(a) * r, math.sin(a) * r, z] for a, (r, z) in TIPS]


    return b
