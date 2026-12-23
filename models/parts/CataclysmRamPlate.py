"""CataclysmRamPlate, "Landslide". Cataclysm ram plate, "Landslide", Earthquake. A crag of tilted rock that bursts out of what was meant to hold it: a jutting nose, a deep glowing seam, torn netting, a few broken orange beams"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(Primary="#f4640c", Secondary="#5a5158", Accent="#8b929a", Hardware="#141416", Detail="#c3c6c9", Rock="#9c5c22", Ivory="#bd8a4a", Copper="#8a4326", Gold="#f7c51e", Red="#c92a1c", Foam="#8f7d6c")
MESHES = {
    "Detail.HaloA": [("boulder*", None)],
    "Primary": [("*", ("Primary", "Gold", "Red"))],
    "Secondary": [("*", ("Secondary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Copper", "Detail"))],
    "Detail": [("*", ("Ivory", "Rock", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"


def molten(point, _facing):
    """Deep in the seam the rock is molten: yellow veins in orange under a dark crust, cooling to the ends. The lamp is pale."""
    if point.z > 2.3 and point.x > 6:
        return (1.0, 0.92, 0.7)
    k = 0.5 + 0.7 * noise.noise(Vector((point.x * 0.7, point.y, point.z * 1.6))) + 0.45 * noise.noise(point * 2.1)
    k = max(0, min(1, k * (1 - 0.3 * (abs(point.x) / 11) ** 2)))
    return (0.3 + 0.7 * k, 0.04 + 0.6 * k * k, 0.0 + 0.12 * k * k * k)


SHADES = {"Glow": molten}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("CataclysmRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(9); V3 = Vector; TI = math.radians(-11)
    BY = lambda x, z=0: 2.5 - 2.4 * (x / 12) ** 2 - .9 * (z / 8) ** 2
    BULGE = lambda x, z: 1.75 * max(0, 1 - (x / 9.6) ** 2) * max(0, 1 - (z / 6.4) ** 2) ** .8  # the belly of the mountain, which the net is stretched over
    E_U = V3((math.cos(TI), 0, -math.sin(TI))); E_W = V3((math.sin(TI), 0, math.cos(TI)))  # along the strata, and across them
    P = lambda u, w, y=0: E_U * u + E_W * w + V3((0, y, 0))
    CLIP = [(V3((12.4, 0, 0)), V3((1, 0, 0))), (V3((-12.4, 0, 0)), V3((-1, 0, 0))), (V3((0, 0, 8.45)), V3((0, 0, 1))), (V3((0, 0, -8.45)), V3((0, 0, -1))), (V3((0, -3.95, 0)), V3((0, -1, 0))), (V3((0, 4.9, 0)), V3((0, 1, 0)))]
    def rock_(q, ch, c, s, seed, n=9, cut=.5, ang=TI, clip=True, spread=.05):
        """A block of a stratum: a tilted box with its corners and edges broken off."""
        r = random.Random(seed); c = V3(c); R = Matrix.Rotation(ang + r.uniform(-spread, spread), 3, "Y") @ Matrix.Rotation(r.uniform(-spread, spread), 3, "Z"); planes = []
        for i in range(n):
            d = V3((r.choice((-1, 1)) * r.uniform(.2, 1), r.choice((-.4, 1, 1)) * r.uniform(.2, 1), r.choice((-1, 0, 1)) * r.uniform(.3, 1))).normalized()
            sup = sum(abs(d[k]) * s[k] / 2 for k in range(3)); planes.append((c + R @ d * (sup - r.uniform(.08, cut) * min(s) * .7), R @ d))
        return shard(q, ch, lambda bm: bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ R.to_4x4() @ Matrix.Diagonal((*s, 1))), planes + (CLIP if clip else []))
    # --- the mountain: one heavy mass of tilted rock, split in two by the seam. It juts far out: the nose is what hits
    WS = lambda u: .35 + .7 * math.sin(u * .55 + .4) + .45 * math.asin(math.sin(u * 1.45)) / 1.57  # the middle of the seam, across the strata
    GAP = lambda u: .55 + .6 * math.exp(-((u + .5) / 6.5) ** 2)                  # its half width at the face
    def FACE(u, w):  # how far the rock reaches forward
        nose = 2.4 * math.exp(-((u + 1.0) / 3.8) ** 2 - ((w - 1.0) / 5.5) ** 2)
        return min(4.6, 2.5 + nose - 3.4 * (abs(u) / 12.2) ** 2.4 - 1.5 * (abs(w) / 8.6) ** 2)
    def knob(ch, u, w, sx, sz, seed, ang=TI, proud=0.0, thick=3.6, spread=.14):
        f = min(4.55, FACE(u, w) + proud); c = P(u, w, f - thick / 2)
        rock_(p, ch, c, (sx, thick, sz), seed, 14, .72, ang, True, spread)
    tops = []
    for side in (1, -1):
        k = 0
        for row, (h, ch) in enumerate(((1.0, "Rock"), (2.9, "Secondary"), (1.1, "Foam"), (2.8, "Secondary"), (1.0, "Ivory"))):
            base = sum((1.0, 2.9, 1.1, 2.8, 1.0)[:row])
            u = -11.6 + rr.uniform(0, .8)
            while u < 11.4:
                L = min(rr.uniform(3.0, 5.6) if h > 2 else rr.uniform(2.0, 3.8), 12.2 - u); um = u + L / 2
                w = WS(um) + side * (GAP(um) + base + h / 2 + .1) + rr.uniform(-.25, .25)
                lim = 8.0 - 2.6 * max(0, (abs(um) - 7.0) / 5.0)
                if abs(w) - h / 2 < lim - .4:
                    hh = min(h, lim - abs(w) + h / 2 + .2)
                    knob(ch, um, w - side * (h - hh) / 2, L + .25, hh + .12, 100 * (side > 0) + 17 * row + k, TI + side * rr.uniform(-.03, .07), rr.uniform(-.45, .3) + (.35 if h > 2 else -.15))
                    if h > 2 and rr.random() < .75:  # a slab that has parted from the face
                        knob("Secondary" if rr.random() < .6 else "Foam", um + rr.uniform(-.6, .6), w + rr.uniform(-.5, .5), L * rr.uniform(.45, .7), hh * rr.uniform(.35, .55), 500 + 100 * (side > 0) + k, TI + rr.uniform(-.1, .1), .55, 1.1, .2)
                u += L; k += 1
        # broken stones at the lip of the seam, stepping down into it
        for i in range(17):
            u = -10.6 + 1.3 * i + rr.uniform(-.3, .3); w = WS(u) + side * (GAP(u) + rr.uniform(-.1, .25)); f = FACE(u, w) - rr.uniform(.3, 2.4)
            rock_(p, ("Secondary", "Rock", "Secondary", "Ivory")[i % 4], P(u, w, f - .7), (rr.uniform(1.0, 1.9), 1.4, rr.uniform(.5, 1.0)), 700 + i + 40 * (side > 0), 10, .85, TI + rr.uniform(-.4, .4), True, .4)
    # the nose: three great slabs stacked into one blunt prow
    for i, (u, w, sx, sz, ch) in enumerate(((-1.3, 3.0, 5.6, 2.5, "Secondary"), (-.6, -2.0, 5.0, 2.4, "Foam"), (2.6, 4.4, 3.6, 1.9, "Secondary"))):
        c = P(u, w, 3.45 - (.4 if i == 2 else 0)); rock_(p, ch, c, (sx, 2.6, sz), 40 + i, 16, .75, TI + (.06 if w > 0 else -.08), True, .12)
    # crags that break the outline above, below and at the ends
    for i, (u, w, y, sx, sz) in enumerate(((-7.4, 6.6, .4, 3.0, 2.4), (-2.0, 7.4, .9, 3.6, 2.2), (4.6, 7.0, .2, 2.6, 2.0), (-5.0, -7.2, .8, 3.4, 2.2), (2.2, -7.4, .4, 2.8, 2.4), (7.8, -6.0, -.3, 2.6, 2.6), (-10.9, -1.8, -.2, 2.4, 3.6), (10.8, 2.6, -.1, 2.6, 3.2), (-10.6, 3.8, -.6, 2.2, 2.4), (10.7, -2.6, -.5, 2.2, 2.6))):
        c = P(u, w, y); c.z = max(-7.3, min(7.3, c.z)); c.x = max(-11.0, min(11.0, c.x))
        rock_(p, ("Secondary", "Foam", "Secondary", "Rock")[i % 4], c, (sx, 2.8, sz), 1500 + i, 13, .8, TI + rr.uniform(-.25, .25), True, .25)
    h = b.node("seam", (0, 0, 0)); us = [-11.0 + 1.1 * i for i in range(21)]
    us = [-11.0 + .44 * i for i in range(51)]
    lips = lambda u, back: [tuple(P(u, WS(u) + (GAP(u) + .5) * (k / 4 - 1), FACE(u, WS(u)) - back)) for k in range(9)]
    h.loft("Glow", FLAT, [lips(u, 3.1) + lips(u, 3.4)[::-1] for u in us])
    b.spots["seam"] = [list(P(u, WS(u), FACE(u, WS(u)) - 1.2)) for u in (-8.4, -5.0, -1.6, 1.8, 5.2, 8.6)]
    # --- what is left of the net: a torn piece over the upper left and a flap at the lower right. It lies on the rock
    from mathutils.bvhtree import BVHTree
    _bm = bmesh.new()
    for _ch in ("Secondary", "Foam", "Rock", "Ivory"):
        _m = bpy.data.meshes.new("t"); p.mesh[_ch].to_mesh(_m); _bm.from_mesh(_m); bpy.data.meshes.remove(_m)
    TREE = BVHTree.FromBMesh(_bm)
    def surf(x, z):
        hit = TREE.ray_cast(V3((x, 9, z)), V3((0, -1, 0))); return hit[0].y if hit[0] else None
    def NET(x, z):
        ys = [surf(x + dx, z + dz) for dx, dz in ((0, 0), (.45, 0), (-.45, 0), (0, .45), (0, -.45))]; ys = [y for y in ys if y is not None]
        return min(4.75, max(ys) + .22) if ys else None
    drips = []
    def cable(pts, r=.11):
        run = []
        for x, z in pts + [(None, None)]:
            y = NET(x, z) if x is not None else None
            if y is None or y < .2:
                if len(run) > 2: pipe(p, "Accent", run, r, 6, 1); spun(p, "Detail", run[0] - V3((0, .2, 0)), run[0] + V3((0, .2, 0)), [(0, .15), (1, .15)], 8)
                run = []
            else: run.append(V3((x, y, z)))
    for x0, x1, z0, z1, d, inside in ((-10.2, -3.0, 1.2, 6.8, 1, lambda x, z: (x + 10) * .45 + (z - 6.8) * 1.0 > -4.4 + .7 * math.sin(x * 2.1)),
                                   (3.4, 10.4, -6.6, -1.4, 1, lambda x, z: (x - 10) * .55 - (z + 6.6) * 1.0 > -4.0 + .7 * math.sin(z * 2.6))):
        for d in (1, -1):
            for k in range(-9, 10):
                c = k * 1.9; pts = []
                for i in range(49):
                    x = x0 + (x1 - x0) * i / 48; z = (z0 + z1) / 2 + c + d * (x - (x0 + x1) / 2) * .8
                    if z0 <= z <= z1 and inside(x, z): pts.append((x, z))
                cable(pts)
                for x, z in pts[6::16]:
                    y = NET(x, z)
                    if y and len(drips) < 30: spun(p, "Hardware", (x, y - .1, z), (x, y + .22, z), [(0, .16), (.3, .19), (1, .12)], 8); drips.append([x, y, z])
    # loose ends of rope that hang torn over the rock
    for pts in ([(-3.4, 6.4), (-2.0, 5.6), (-1.0, 4.3), (-.9, 2.9)], [(3.6, -1.6), (2.4, -2.4), (1.9, -3.8), (2.2, -5.0)], [(-10.0, 1.6), (-9.0, .9), (-8.8, -.4), (-9.4, -1.6)]):
        fine = [(a[0] + (c[0] - a[0]) * i / 6, a[1] + (c[1] - a[1]) * i / 6) for a, c in zip(pts, pts[1:]) for i in range(6)]; cable(fine, .17)
        x, z = fine[-1]; y = NET(x, z)
        if y: spun(p, "Gold", (x, y, z + .35), (x, y, z - .35), [(0, .2), (.2, .34), (.8, .34), (1, .2)], 10)
    b.spots["net"] = drips
    # --- rock bolts with orange bearing plates, driven into the mass
    for x, z in ((-8.6, 4.7), (-5.2, 2.6), (-7.6, -3.6), (-3.4, -5.6), (6.0, 4.6), (8.8, .6), (5.4, -4.6), (8.4, -3.2)):
        y = NET(x, z)
        if not y: continue
        y -= .15; f = frame((x, y - .05, z), (-1, 0, 0), Z); g_ = f @ Matrix.Rotation(math.pi / 4 + x, 4, "Z")
        p.slab("Accent", g_, box(-.82, -.82, .82, .82, .22), .36, .1); p.slab("Hardware", f, [(math.cos(TAU * i / 8) * .54, math.sin(TAU * i / 8) * .54) for i in range(8)], .46, .06)
        spun(p, "Detail", (x, y + .3, z), (x, y + .62, z), [(0, .38), (.8, .38), (1, .28)], 6); spun(p, "Hardware", (x, y + .55, z), (x, y + .8, z), [(0, .18), (.9, .18), (1, .1)], 10)
        for k in range(4): a = TAU * k / 4; p.rivet(g_, math.cos(a) * .6, math.sin(a) * .6, .36, .12)
    # drain pipes that stick out of the rock, with a collar
    for x, z in ((-6.2, -1.9), (3.8, 2.7), (7.4, -1.4), (-2.6, 5.2), (1.2, -4.6)):
        y = surf(x, z)
        if y is None: continue
        y = min(y, 4.1); spun(p, "Accent", (x, y - .8, z), (x, y + .6, z - .12), [(0, .3), (.82, .3), (.83, .44), (1, .44), (1, .24), (.7, .2)], 12); hoop(p, "Hardware", -.14, .14, .3, .55, .05, 12, Matrix.Translation((x, y + .06, z)))
    # --- the few orange beams that are left: torn pieces of an H beam, bent off the rock
    def girder(a, c, roll=0.0):
        a, c = V3(a), V3(c); d = (c - a).normalized(); n = V3((0, 1, 0)); n = (n - d * n.dot(d)).normalized(); f = face((a + c) / 2, d, n.cross(d), n); L = (c - a).length / 2
        p.slab("Primary", f, box(-L, -.72, L, .72, .12), .34, .1); p.slab("Primary", f @ Matrix.Translation((0, 0, -.85)), box(-L, -.72, L, .72, .12), .3, .08); p.slab("Hardware", f @ Matrix.Translation((0, 0, -.6)), box(-L + .2, -.22, L - .2, .22), .65, .03)
        for i in range(int(L * 1.4) + 1):
            x = -L + .45 + i * 1.3
            if x < L - .3:
                for t in (-.48, .48): p.bolt(f, x, t, .34, .15)
        stripes(p, f @ Matrix.Translation((0, 0, .36)), min(2.6, L), .66, 5, "Gold", "Hardware")
        for e in (-L, L):  # the torn ends
            p.slab("Hardware", f @ Matrix.Translation((e, 0, -.1)), [(0, -.72), (.5 if e > 0 else -.5, -.2), (.1 if e > 0 else -.1, .15), (.65 if e > 0 else -.65, .72), (0, .72)][:: 1 if e > 0 else -1], .25, .04)
    girder((-11.2, .7, -5.0), (-4.6, 3.1, -7.3))
    girder((4.2, 2.2, 7.4), (10.9, .5, 5.0))
    girder((10.9, .3, -.6), (10.2, .6, -6.0))
    # --- a rock fall sign and a slope monitor with its lamp
    x, z = -8.0, 1.0; f = frame((x, min(4.3, (NET(x, z) or 2) + .15), z), (-1, -.14, 0), Z); d_ = f @ Matrix.Rotation(math.pi / 4, 4, "Z")
    p.slab("Hardware", d_, box(-1.3, -1.3, 1.3, 1.3, .2), .2, .05); p.slab("Gold", d_ @ Matrix.Translation((0, 0, .17)), box(-1.08, -1.08, 1.08, 1.08, .14), .1, .02)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, .28)), [(.85, -.75), (.85, .75), (-.0, -.75)], .06, .01)
    for u, v, r_ in ((-.22, .4, .23), (-.5, -.05, .18), (-.66, -.5, .26), (-.1, -.22, .13)): p.slab("Hardware", f @ Matrix.Translation((u, v, .28)), [(math.cos(TAU * i / 6 + u) * r_, math.sin(TAU * i / 6 + u) * r_) for i in range(6)], .06, .01)
    x, z = 7.4, 2.9; f = frame((x, min(3.6, (NET(x, z) or 2) - .1), z), (-1, .16, 0), Z); p.slab("Hardware", f, box(-1.2, -.95, 1.2, .95, .2), .5, .1); p.slab("Secondary", f @ Matrix.Translation((0, 0, .45)), box(-1.04, -.8, 1.04, .8, .14), .12, .03)
    gauge(p, f @ Matrix.Translation((-.4, .05, .57)), .5, "Detail", "Ivory", -.5)
    spun(p, "Hardware", f @ V3((.55, .2, .45)), f @ V3((.55, .2, .9)), [(0, .38), (.7, .38), (1, .3)], 12); spun(b.node("lamp"), "Glow", f @ V3((.55, .2, .85)), f @ V3((.55, .2, 1.2)), [(0, .27), (.6, .22), (1, .05)], 12)
    braid(p, [f @ V3((-1.0, -.8, .3)), f @ V3((-1.6, -2.2, .9)), f @ V3((-.4, -3.4, .3))], .14, "Gold", "Hardware")
    # pebbles lodged on ledges
    for i in range(16):
        x = rr.uniform(-10, 10); z = rr.uniform(-6, 6); y = surf(x, z)
        if y: rock_(p, ("Secondary", "Rock", "Ivory", "Foam")[i % 4], (x, min(4.4, y + .12), z), (rr.uniform(.3, .8), rr.uniform(.3, .6), rr.uniform(.25, .6)), 2000 + i, 10, .9, rr.uniform(0, 3), False, .6)
    # --- behind: a frame of plate and ribs, the ends of the bolts, and struts that soak up the blow
    p.slab("Hardware", frame((0, -1.6, 0), X, Z), box(-10.4, -6.6, 10.4, 6.6, 1.6), 1.0, .2)
    p.slab("Secondary", frame((0, -2.85, 0), X, Z), box(-9, -5.4, 9, 5.4, 1.4), .35, .12)
    for z in (-4.4, 4.4): p.slab("Primary", frame((0, -3.4, z), X, Z), box(-9.6, -.55, 9.6, .55, .15), .6, .12); [p.bolt(frame((x, -3.42, z), Z, X), 0, 0, 0, .22) for x in (-8.4, -5.6, -2.8, 0, 2.8, 5.6, 8.4)]
    for x in (-6.8, 0, 6.8):
        p.slab("Detail", frame((x - .3, -3.2, 0), X, Z), box(0, -3.9, .6, 3.9, .08), .35, .08)
    for x in (-3.6, 3.6):
        for z in (-2, 2):
            spun(p, "Hardware", (x, -4.0, z), (x, -2.8, z), [(0, 1.15), (.12, 1.3), (.45, 1.3), (.5, .9), (1, .9)], 24); tube(p, "Gold", [(-3.75, .8), (-3.75, 1.14), (-3.52, 1.16), (-3.52, .8)], 24, Matrix.Translation((x, 0, z))); boltring(p, (x, -4.0, z), Z, X, .62, 6, .16)
    for s in (1, -1): p.piston((s * 9.6, -3.2, -2.9), (s * 9.6, -3.2, 2.9), .55, .4); spring(p, (s * 1.2 * s - .0 + s * 0, -3.35, -.0), (s * 6.0, -3.35, 0), .5, 7, .12, "Detail")
    # --- the loose boulders that circle the plate, each with its own stripes of rock
    for i in range(9):
        s_ = (1.85, 1.2, 1.55, .95, 1.7, 1.15, 1.4, .85, 1.05)[i]; # in the game they hang in front of the rock, round its rim, all inside the block
        spot = ((-10.3, 2.2, 5.6), (-3.6, 3.0, 6.8), (5.6, 2.6, 6.6), (10.6, 2.4, 1.4), (9.8, 2.4, -5.9), (2.6, 3.2, -6.7), (-6.4, 2.8, -6.6), (-10.8, 2.4, -1.6), (-7.0, 3.4, 4.6))[i]
        s_ *= .72
        q = b.node(f"boulder{i}", (spot[0], 3.4, spot[2]), None, .04); r = random.Random(60 + i)
        base = []
        for k in range(26):
            d = V3((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); sq = V3((1.25, 1.0, .8)); d2 = V3([d[m] / sq[m] for m in range(3)]).normalized()
            base.append((V3([d[m] * sq[m] for m in range(3)]) * s_ * r.uniform(.68, 1.0), d2))
        def make(bm, s_=s_): bmesh.ops.create_cube(bm, size=2.0 * s_)
        n = V3((r.uniform(-.3, .3), r.uniform(-.3, .3), 1)).normalized(); cuts = (-9, -.28 * s_, .08 * s_, 9)
        for k, ch in enumerate(("Secondary", "Rock" if i % 2 else "Ivory", "Foam")):
            extra = ([(n * cuts[k], -n)] if k else []) + ([(n * cuts[k + 1], n)] if k < 2 else [])
            shard(q, ch, make, base + extra)
    b.shine = dict(Primary=(.35, .36), Secondary=(.2, .62), Accent=(.8, .5), Detail=(.85, .34), Hardware=(.6, .5), Rock=(.05, .7), Ivory=(.05, .7), Copper=(.15, .65), Foam=(.15, .6), Gold=(.45, .4), Red=(.4, .4))
    chips(p, 40, 5, "Primary", .7)


    return b
