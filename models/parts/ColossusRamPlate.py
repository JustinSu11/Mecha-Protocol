"""ColossusRamPlate, "Avalanche". Colossus ram plate, "Avalanche", Glacier. An icebreaker's bow that froze over: one pointed steel stem in front, glacier ice bursting out past the ribs on both sides"""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(Primary="#e6edf2", Secondary="#17294a", Accent="#c9713a", Hardware="#14161c", Detail="#56657a", Copper="#c9713a", Rock="#062f8c", Ivory="#1466c8", Foam="#f2f8ff", Gold="#e0ab3c", Red="#c81f18")
MESHES = {
    "Hardware.HaloA": [("floes", None)],
    "Primary": [("*", ("Primary", "Detail", "Foam"))],
    "Secondary": [("*", ("Secondary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"


def depth(point, _facing):
    """The crevasses beside the stem are a deep ice blue with darker lanes and a few brighter veins. The portholes are warm."""
    if abs(point.x) > 8:
        return (1.0, 0.7, 0.32)
    k = 0.5 + 0.8 * noise.noise(Vector((point.x * 1.3, point.y, point.z * 0.55))) + 0.3 * noise.noise(point * 2.2)
    k = max(0, min(1, k))
    return (0.0 + 0.1 * k * k, 0.08 + 0.45 * k * k, 0.42 + 0.58 * k)


SHADES = {"Glow": depth}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("ColossusRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(8); V3 = Vector
    BY = lambda x, z=0: 1.7 - 4.0 * (min(12, abs(x)) / 12) - .5 * (z / 8) ** 2
    def sf(x, z, off=0): # a frame that lies on the hull and looks out: local y is up
        d = (BY(x + .05, z) - BY(x - .05, z)) / .1; return frame((x, BY(x, z) + off, z), (-1, -d, 0), Z)
    ZL = lambda x: 6.5 - 1.9 * max(0, min(1, (abs(x) - 7.6) / 4.2))
    def patch(q, ch, x0, x1, z0, z1, off=0.0, th=.45, n=8):
        R = []; Z0, Z1 = z0, z1
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; t = ZL(x) / 7.2; z0, z1 = (Z0 * t if abs(Z0) > 3.4 else Z0), (Z1 * t if abs(Z1) > 3.4 else Z1); k = lambda z, o: (x, BY(x, z) + off + o, z)
            R.append([k(z0, -th), k(z0, -.1), k(z0 + .12, 0), k((z0 + z1) / 2, 0), k(z1 - .12, 0), k(z1, -.1), k(z1, -th), k((z0 + z1) / 2, -th)])
        q.loft(ch, FLAT, R)
    def rivrow(q, x0, x1, z, off, n, r=.14, z1=None):
        for i in range(n): k = (i + .5) / n; x = x0 + (x1 - x0) * k; q.rivet(sf(x, z if z1 is None else z + (z1 - z) * k, off), 0, 0, 0, r)
    # --- the hull wings: dark backing, then strakes with gaps, the navy ice belt thickest
    for s in (1, -1):
        X0, X1 = sorted((s * 6.2, s * 11.9))
        patch(p, "Hardware", X0, X1, -6.9, 6.9, -.75, .5, 14)
        for z0, z1, ch, off in ((3.55, 6.7, "Primary", 0), (-2.55, 3.3, "Secondary", .22), (-6.7, -2.8, "Primary", 0)):
            for a, c in ((6.45, 8.9), (9.1, 11.75)):
                u0, u1 = sorted((s * a, s * c)); patch(p, ch, u0, u1, z0, z1, off, .55)
                for z in (z0 + .36, z1 - .36):
                    for k in range(5): x_ = u0 + .3 + (u1 - u0 - .6) * k / 4; p.rivet(sf(x_, z * ZL(x_) / 7.2 if abs(z) > 3.4 else z, off + .02), 0, 0, 0, .15)
                for x in (u0 + .3, u1 - .3): [p.rivet(sf(x, (z0 + .36 + (z1 - z0 - .72) * k / 5) * (ZL(x) / 7.2), off + .02), 0, 0, 0, .13) for k in range(1, 5)] if z1 - z0 > 3.5 else None
        # rubbing strakes: copper half round bars that edge the ice belt
        for z in (3.42, -2.68): pipe(p, "Copper", [(s * x, BY(x, z) + .28, z) for x in (6.2, 7.6, 9, 10.4, 11.9)], .27, 10)
        # stubs of the frames show between the strakes
        for a in (7.6, 9.0, 10.4): p.slab("Secondary", sf(s * a, 0, -.45), box(-.18, -ZL(a) + .5, .18, ZL(a) - .5, .05), .34, .05)
        # hawse with the anchor in it, on the ice belt
        f = sf(s * 9.55, 1.1, .2); hoop(p, "Detail", 0, .5, .95, 1.55, .14, 32, f @ Matrix.Rotation(-math.pi / 2, 4, "X")); hoop(p, "Hardware", -.1, .15, 0, 1.0, .05, 24, f @ Matrix.Rotation(-math.pi / 2, 4, "X"))
        boltring(p, f @ V3((0, 0, .45)), f.to_3x3() @ V3(X), f.to_3x3() @ V3((0, 1, 0)), 1.28, 10, .14)
        a_ = f @ Matrix.Translation((0, 0, .55))
        p.slab("Primary", a_, box(-.25, -2.9, .25, .3, .1), .45, .1); p.slab("Primary", a_, [(-1.45, -2.3), (-.9, -2.55), (0, -3.05), (.9, -2.55), (1.45, -2.3), (1.5, -2.75), (.55, -3.55), (-.55, -3.55), (-1.5, -2.75)], .5, .12)
        hoop(p, "Primary", -.12, .12, .28, .5, .05, 16, a_ @ Matrix.Translation((0, .55, .25)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
        # a lit porthole with a copper rim and storm bars
        f = sf(s * 10.45, -4.7, .02); at = f @ Matrix.Rotation(-math.pi / 2, 4, "X"); hoop(p, "Copper", 0, .4, .7, 1.12, .12, 28, at); boltring(p, f @ V3((0, 0, .42)), f.to_3x3() @ V3(X), f.to_3x3() @ V3((0, 1, 0)), .91, 8, .11)
        spun(b.node("port" + str(s > 0), (0, 0, 0)), "Glow", f @ V3((0, 0, .02)), f @ V3((0, 0, .14)), [(0, .74), (1, .72)], 24)
        for k in (-.24, .24): p.slab("Hardware", f @ Matrix.Translation((k, 0, .16)), box(-.06, -.72, .06, .72), .12, .02)
        label(p, sf(s * 7.7, -4.6, .06), 1.9, 1.15, "Gold", 3, 4 + s)
        # draft marks and a hazard strip
        for k in range(5): p.slab("Secondary", sf(s * 7.55, 4.15 + k * .46, .03), box(-.34 if k % 2 else -.55, -.09, .2, .09), .1, .02)
        # de icing: a fat copper steam line along the outer edge, lagged joints, a valve wheel and a gauge
        x = s * 11.55; pipe(p, "Copper", [(s * 9.4, -2.4, 7.4), (x, BY(x) + .35, 4.9), (x, BY(x) + .75, 2.0), (x, BY(x) + .75, -2.0), (x, BY(x) + .35, -4.9), (s * 9.4, -2.4, -7.4)], .34, 12, 6)
        for z in (-4.4, -1.6, 1.6, 4.4): c = V3((x, BY(x) + .68 - .06 * abs(z) ** 1.2 * .5, z)); spun(p, "Hardware", c - V3((0, 0, .25)), c + V3((0, 0, .25)), [(0, .42), (.15, .52), (.85, .52), (1, .42)], 14)
        c = V3((x, BY(x) + 1.15, 0)); hoop(p, "Secondary", -.1, .12, .42, .62, .06, 20, Matrix.Translation(c + yv(.3))); spun(p, "Detail", c - yv(.4), c + yv(.45), [(0, .25), (.7, .2), (1, .2)], 10)
        for k in range(3): a = TAU * k / 3; pipe(p, "Secondary", [c + yv(.3), c + V3((math.cos(a) * .55, .3, math.sin(a) * .55))], .07, 6, 1)
        gauge(p, frame((s * 7.6, BY(7.6) + .45, -.4) if False else (s * 7.55, BY(7.55, 2) + .42, 2.1), (-1, s * .28, 0), Z), .72, "Copper", "Ivory", .6 * s)
        braid(p, [(s * 7.55, BY(7.55) + .5, 1.3), (s * 7.9, BY(7.9) + 1.2, .2), (s * 8.5, BY(8.5) + .9, -1.2), (s * 10.9, BY(10.9) + .9, -1.7)], .17, "Copper", "Hardware")
        # deck edge: rail on stanchions above and below, bollards at the corners
        for zz in (6.8, -6.8):
            sg = 1 if zz > 0 else -1; pipe(p, "Detail", [(s * x_, BY(x_) - .2, sg * (ZL(x_) + .65)) for x_ in (6.4, 8, 9.6, 11.3)], .13, 8)
            for x_ in (6.5, 8.1, 9.7, 11.2): spun(p, "Detail", (s * x_, BY(x_) - .2, sg * (ZL(x_) - .4)), (s * x_, BY(x_) - .2, sg * (ZL(x_) + .65)), [(0, .2), (.15, .1), (1, .1)], 8)
            for x_ in (8.9, 10.4): spun(p, "Secondary", (s * x_, BY(x_) - 1.3, sg * (ZL(x_) - .4)), (s * x_, BY(x_) - 1.3, sg * (ZL(x_) + .75)), [(0, .42), (.6, .34), (.72, .55), (.9, .55), (1, .3)], 14)
        patch(p, "Secondary", X0, X1, 6.45, 6.95, .15, 1.2, 14); patch(p, "Secondary", X0, X1, -6.95, -6.45, .15, 1.2, 14)
        # the torn frame at the edge of the cliff: a heavy riveted flange, and brackets that bite into the ice
        x = s * 6.25; p.slab("Secondary", sf(x, 0, -.2), box(-.42, -5.0, .42, 5.0, .2), .95, .16)
        for k in range(9): p.bolt(sf(x, -4.4 + 1.1 * k, .75), 0, 0, 0, .17)
        for z in (): p.slab("Copper", frame((0, 0, z - .3), X, Y), [(s * 6.4, BY(6.4) + .2), (s * 6.4, BY(6.4) + 1.3), (s * 5.2, BY(5) + 1.0), (s * 4.3, BY(4.3) + .25), (s * 4.9, BY(5) - .1)][:: 1 if s < 0 else -1], .6, .12); p.bolt(sf(s * 5.9, z, 1.0), 0, 0, 0, .22)
    # --- the stem: one thick pointed steel blade from keel to deck, far ahead of both sides
    TIP = lambda z: 4.75 - .4 * abs(z + 1.2) - .012 * abs(z + 1.2) ** 2 * 0
    ZS = [-7.9, -7.4, -6.2, -4.6, -2.8, -1.5, -1.2, -.9, .6, 2.4, 4.2, 5.8, 6.9, 7.5]
    W_ = lambda z: 2.5 - 1.5 * (abs(z + 1.2) / 9.1) ** 2.2
    def stemring(z, a):  # a point on the blade's side: a = 0 at the back shoulder, 1 at the tip
        y0 = min(BY(2.4, z) - .4, TIP(z) - 1.3); return (W_(z) * (1 - a) ** 1.8 + .2, y0 + (TIP(z) - .35 - y0) * a, z)
    p.loft("Detail", FLAT, [[(-W_(z) * .8, -2.0, z), (W_(z) * .8, -2.0, z), stemring(z, 0), stemring(z, .5), stemring(z, 1), (0, TIP(z), z), (-.16, TIP(z) - .35, z), (-stemring(z, .5)[0], stemring(z, .5)[1], z), (-stemring(z, 0)[0], stemring(z, 0)[1], z)] for z in ZS])
    # the stem bar: a thick wedge of ground steel that runs out to a sharp edge
    p.loft("Primary", FLAT, [[(-.72, TIP(z) - 1.25, z), (-.5, TIP(z) - .5, z), (0, TIP(z) + .24, z), (.5, TIP(z) - .5, z), (.72, TIP(z) - 1.25, z), (0, TIP(z) - 1.0, z)] for z in ZS])
    for s in (1, -1):  # ground bright faces along the edge, so the point shows from any side
        p.loft("Primary", FLAT, [[tuple(V3((s * stemring(z, a)[0] + s * o, stemring(z, a)[1], z))) for a, o in ((.62, .1), (.72, .12), (.72, -.1), (.62, -.1))] for z in ZS])
    def onblade(s, z, a, off=.0):
        c = V3(stemring(z, a)); d = V3(stemring(z, 1)) - V3(stemring(z, 0)); n = V3((s * d.y, -d.x, 0)).normalized(); c.x *= s
        return c + n * off, n
    for z0 in (-6.4, -1.5, 3.9):  # navy strap bands round the blade, riveted
        pipe(p, "Secondary", [(-W_(z0) - .12, stemring(z0, 0)[1], z0), (0, TIP(z0) + .16, z0), (W_(z0) + .12, stemring(z0, 0)[1], z0)], .27, 6, 1)
        for s in (1, -1):
            for a in (.1, .28, .46, .64):
                at, n = onblade(s, z0, a, .36); p.rivet(face(at, n, Z, n) if False else frame(at, Vector((0, 0, 1)).cross(n).normalized(), n.cross(Vector((0, 0, 1)).cross(n).normalized())), 0, 0, 0, .17)
    for s in (1, -1):
        for z0, z1 in ((-5.4, -2.6), (-.4, 2.8), (5.0, 6.6)):  # bolted cheek plates between the bands
            for zz in (z0, z1):
                for a in (.2, .5, .8):
                    at, n = onblade(s, zz, a, .05); u = Vector((0, 0, 1)).cross(n).normalized(); p.bolt(frame(at, u, n.cross(u)), 0, 0, 0, .15)
            for zz in (z0 - .1, z1 + .1): pipe(p, "Hardware", [onblade(s, zz, a, .02)[0] for a in (.08, .5, .9)], .09, 6, 1)
    for sg in (1, -1):
        z = -7.9 if sg < 0 else 7.5
        spun(p, "Copper", (0, 1.4, z - .25 * sg), (0, 1.4, z + .35 * sg), [(0, .8), (.6, .8), (1, .5)], 20); boltring(p, (0, 1.4, z + .35 * sg), X, Y, .52, 6, .1)

    # --- the glacier: five strata of broken blocks, with one deep crevasse down the middle
    def block(q, ch, c, s, seed, n=13, cut=.7, tilt=.16):
        r = random.Random(seed); c = V3(c); R = (Matrix.Rotation(r.uniform(-tilt, tilt), 3, "Y") @ Matrix.Rotation(r.uniform(-tilt, tilt), 3, "Z") @ Matrix.Rotation(r.uniform(-tilt, tilt) * .6, 3, "X")); planes = []
        for i in range(n):
            d = V3((r.choice((-1, 1)) * r.uniform(.2, 1), r.choice((-.3, 1, 1)) * r.uniform(.25, 1), r.choice((-1, 0, 1)) * r.uniform(.25, 1))).normalized()
            sup = sum(abs(d[k]) * s[k] / 2 for k in range(3)); planes.append((c + R @ d * (sup - r.uniform(.1, cut) * min(s) * .7), R @ d))
        return shard(q, ch, lambda bm: bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ R.to_4x4() @ Matrix.Diagonal((*s, 1))), planes)
    # the cliff: columns of different heights, broken crosswise, stepping forward towards the crevasse. Seracs stick out of the top
    ledges = []; seam = []
    gxz = lambda z: 2.95 + .3 * math.sin(z * .8 + .7) + .12 * math.sin(z * 2.1)
    for s in (1, -1):
        for z in (-4.2, -1.4, 1.4, 4.0): seam.append([s * gxz(z), z, .6])
    def spike(ch, base, tip, r, seed):
        """A big sharp crystal of ice: a broken six sided shaft that ends in a point."""
        q_ = random.Random(seed); a, c = V3(base), V3(tip); d = (c - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
        rad = [q_.uniform(.65, 1.25) for i in range(6)]
        ring = lambda t, k: [tuple(a.lerp(c, t) + (u * math.cos(TAU * i / 6) + v * math.sin(TAU * i / 6)) * r * k * rad[i]) for i in range(6)]
        p.loft(ch, FLAT, [ring(0, .8), ring(.38, 1.0), ring(.66, .62), ring(1, .02)])
    for s in (1, -1):
        for col, (xa, xb) in enumerate(((3.35, 4.9), (4.75, 6.5))):
            z = -5.9 + col * .5; k = 0; top = 5.9 - col * .3
            while z < top - .5:
                h = min(rr.uniform(1.8, 3.2), top - z); h = top - z if top - z - h < .9 else h; zm = z + h / 2; seed = col * 60 + k * 4 + (s > 0) * 700
                x0 = max(xa, gxz(zm) + .35) if col == 0 else xa; w = xb - x0; xm = s * (x0 + w / 2)
                fy = BY(xm, zm) + rr.uniform(-.1, .65)
                block(p, "Rock", (xm, fy - 1.5, zm), (w + .25, 3.0, h + .1), seed)
                if rr.random() < .55: block(p, "Ivory", (xm + rr.uniform(-.3, .3), fy - .3, zm + rr.uniform(-.4, .4)), (w * rr.uniform(.45, .7), 1.0, h * rr.uniform(.4, .7)), seed + 1, 11, .9, .3)
                z += h; k += 1
                if rr.random() < .45:
                    block(p, "Foam", (xm, fy - .55, z), (w * rr.uniform(.7, .95), 1.4, rr.uniform(.22, .38)), seed + 3, 12, .9, .08); ledges.append([xm, fy + .2, z + .1, w])
                    for i in range(rr.randrange(2, 5)): ix = xm + rr.uniform(-.4, .4) * w; L = rr.uniform(.5, 1.6); c = V3((ix, fy - rr.uniform(.0, .25), z - .1)); spun(p, "Ivory", c, c - V3((0, -.04, L)), [(0, .19), (.35, .11), (1, .012)], 6)
        # the big blocks that burst out past the ribs: (base x, z) -> (tip x, y ahead of the hull, z)
        for i, (bx, bz, tx, ty, tz, r) in enumerate(((3.9, 4.6, 3.3, 1.2, 8.5, 1.05), (5.2, 4.4, 6.4, 1.0, 8.3, 1.25), (5.9, 3.4, 8.2, 1.5, 6.6, .85),
                (4.0, -4.6, 3.6, 1.6, -8.5, 1.1), (5.4, -4.2, 7.0, 1.1, -8.2, 1.2), (5.8, -2.6, 8.4, 2.0, -4.6, .9),
                (4.8, 1.0, 7.6, 1.8, 2.8, 1.05), (4.4, -1.2, 6.2, 1.9, -3.0, .95), (4.2, 3.0, 5.0, 2.0, 5.8, .8), (5.9, 0, 8.6, 1.4, -.8, .8), (3.8, -3.4, 4.6, 1.8, -6.0, .7))):
            ch = ("Rock", "Ivory", "Rock")[i % 3]; y0 = BY(bx, bz) - .6; end = (s * tx, BY(tx, tz) + ty, tz)
            spike(ch, (s * bx, y0, bz), end, r, i * 7 + (s > 0))
            spike("Ivory" if ch == "Rock" else "Rock", (s * (bx + .5), y0, bz - .4), V3((s * bx, y0, bz)).lerp(V3(end), .62) + V3((s * r * .9, .1, 0)), r * .5, i * 7 + 3)
    # loose ice at the lips of the crevasse
    for i in range(14):
        zm = rr.uniform(-5, 5); s = rr.choice((-1, 1)); x = s * (gxz(zm) + .45); block(p, "Ivory" if i % 3 else "Rock", (x, BY(x, zm) + rr.uniform(0, .5), zm), (rr.uniform(.3, .7), rr.uniform(.5, 1.0), rr.uniform(.6, 1.6)), 900 + i, 8, .8, .5)
    # loose floes that hang in front of the ice and bob
    floes = b.node("floes", (0, 0, 0))
    for i, (x, z, sc) in enumerate(((-4.4, 6.0, .7), (6.6, 4.6, .65), (-7.4, -2.0, .55), (4.2, -5.6, .8), (-3.6, -4.8, .5), (7.0, -.6, .5))):
        block(floes, "Ivory" if i % 2 else "Rock", (x, BY(x) + 2.4, z), (sc * 1.5, sc * 1.1, sc * 2.3), 1300 + i, 8, .8, .5)
    # the light across the depth, fine enough to carry its shades in the game

    h = b.node("heart", (0, 0, 0))
    for s in (1, -1):
        g = [(s * x, BY(x) - 1.45) for x in [2.2 + .41 * i for i in range(11)]]
        h.loft("Glow", FLAT, [[(x, y - .15, z) for x, y in g] + [(x, y - .45, z) for x, y in reversed(g)] for z in [-6.0 + .58 * i for i in range(21)]])
    b.spots["ledges"] = ledges; b.spots["seam"] = [[gx, BY(gx, z) - .3, z, gap] for gx, z, gap in seam]
    # --- behind: the backing frame, stringers, frames, buffers, steam drum
    p.slab("Hardware", frame((0, -2.2, 0), X, Z), box(-9.8, -6.6, 9.8, 6.6, 1.6), .9, .2)
    p.slab("Secondary", frame((0, -3.05, 0), X, Z), box(-8.6, -5.6, 8.6, 5.6, 1.4), .5, .15)
    for z in (-4.6, -1.6, 1.6, 4.6): p.slab("Detail", frame((0, -3.55, z), X, Z), box(-8.0, -.24, 8.0, .24, .1), .3, .06); [p.bolt(frame((x, -3.56, z), Z, X), 0, 0, 0, .16) for x in (-7.2, -5, -2.8, 2.8, 5, 7.2)]
    for x in (-6.2, 6.2):
        for z in (-3.1, 3.1): spun(p, "Hardware", (x, -4.0, z), (x, -3.0, z), [(0, 1.3), (.1, 1.45), (.5, 1.45), (.55, 1.0), (1, 1.0)], 24); tube(p, "Copper", [(-3.75, .9), (-3.75, 1.28), (-3.5, 1.3), (-3.5, .9)], 24, Matrix.Translation((x, 0, z)))
    spun(p, "Copper", (-3.6, -3.4, 0), (3.6, -3.4, 0), [(0, .2), (.05, .75), (.95, .75), (1, .2)], 20)
    for x in (-2.4, 0, 2.4): spun(p, "Hardware", (x - .2, -3.4, 0), (x + .2, -3.4, 0), [(0, .8), (.2, .9), (.8, .9), (1, .8)], 20)
    for s in (1, -1):
        for z in (-3.1, 3.1):
            boltring(p, (s * 6.2, -4.0, z), X, Z, 1.15, 8, .13)
        pipe(p, "Copper", [(s * 3.5, -3.4, 0), (s * 4.6, -3.7, 0), (s * 4.8, -3.7, 2.4), (s * 5.6, -3.4, 5.9)], .3, 10, 5); fitting(p, (s * 3.6, -3.45, 0), (s, -.25, 0), .3, "Copper")
        f = frame((s * 9.1, -2.7, 0), (-1, 0, 0), Z); p.vent(f, 1.3, 6.4, 9, "Secondary")
        for z in (-4.9, 4.9): gauge(p, frame((s * 2.6, -3.6, z * .63), X, Z), .62, "Copper", "Ivory", z * .2)
        p.slab("Secondary", frame((s * 7.6, -3.15, 0), X, Z), box(-.3, -5.2, .3, 5.2, .1), .5, .08); [p.bolt(frame((s * 7.6, -3.66, z), X, Z), 0, 0, 0, .16) for z in (-4.4, -2.2, 0, 2.2, 4.4)]
    label(p, frame((0, -3.62, 3.1), X, Z), 2.6, 1.2, "Gold", 3, 12); stripes(p, frame((0, -3.62, -3.1), X, Z), 5.0, .7, 8, "Primary", "Secondary")
    b.shine = dict(Primary=(.3, .36), Secondary=(.45, .38), Accent=(.9, .3), Copper=(.92, .3), Detail=(.88, .3), Hardware=(.6, .5), Rock=(.25, .16), Ivory=(.15, .2), Foam=(.0, .75), Gold=(.9, .3))
    chips(p, 30, 3, "Primary", .6)


    return b
