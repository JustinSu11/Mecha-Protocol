"""CataclysmRamPlate, "Landslide". Cataclysm ram plate, "Landslide", Earthquake. A mountain side held back by rockfall netting: tilted strata, cable net, rock bolts, orange steel, one seam open"""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(Primary="#f4640c", Secondary="#635c62", Accent="#8b929a", Hardware="#141416", Detail="#c3c6c9", Rock="#e08a1c", Ivory="#f0b045", Copper="#8a4326", Gold="#f7c51e", Red="#c92a1c", Foam="#8a7a70")
MESHES = {
    "Detail.HaloA": [("boulder*", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def molten(point, _facing):
    """The open seam is molten: yellow patches in orange, cooling to the ends. The lamp is pale."""
    if point.z > 2.3 and point.x > 6:
        return (1.0, 0.92, 0.7)
    k = 0.5 + 0.5 * noise.noise(point * 0.9) + 0.6 * noise.noise(point * 2.1)
    k = max(0, min(1, k * (1 - 0.35 * (abs(point.x) / 11) ** 2)))
    return (0.55 + 0.4 * k, 0.12 + 0.46 * k * k, 0.01 + 0.1 * k * k)


SHADES = {"Glow": molten}


def build():
    b = Remake("CataclysmRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(9); V3 = Vector; TI = math.radians(-11)
    BY = lambda x, z=0: 2.5 - 2.4 * (x / 12) ** 2 - .9 * (z / 8) ** 2
    BULGE = lambda x, z: 1.75 * max(0, 1 - (x / 9.6) ** 2) * max(0, 1 - (z / 6.4) ** 2) ** .8  # the belly of the mountain, which the net is stretched over
    E_U = V3((math.cos(TI), 0, -math.sin(TI))); E_W = V3((math.sin(TI), 0, math.cos(TI)))  # along the strata, and across them
    P = lambda u, w, y=0: E_U * u + E_W * w + V3((0, y, 0))
    CLIP = [(V3((10.6, 0, 0)), V3((1, 0, 0))), (V3((-10.6, 0, 0)), V3((-1, 0, 0))), (V3((0, 0, 7.0)), V3((0, 0, 1))), (V3((0, 0, -7.0)), V3((0, 0, -1)))] + [(V3((sx * 10.6, 0, sz * 4.3)), V3((sx * .7, 0, sz * .714)).normalized()) for sx in (1, -1) for sz in (1, -1)]
    def rock_(q, ch, c, s, seed, n=9, cut=.5, ang=TI, clip=True, spread=.05):
        """A block of a stratum: a tilted box with its corners and edges broken off."""
        r = random.Random(seed); c = V3(c); R = Matrix.Rotation(ang + r.uniform(-spread, spread), 3, "Y") @ Matrix.Rotation(r.uniform(-spread, spread), 3, "Z"); planes = []
        for i in range(n):
            d = V3((r.choice((-1, 1)) * r.uniform(.2, 1), r.choice((-.4, 1, 1)) * r.uniform(.2, 1), r.choice((-1, 0, 1)) * r.uniform(.3, 1))).normalized()
            sup = sum(abs(d[k]) * s[k] / 2 for k in range(3)); planes.append((c + R @ d * (sup - r.uniform(.08, cut) * min(s) * .7), R @ d))
        return shard(q, ch, lambda bm: bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ R.to_4x4() @ Matrix.Diagonal((*s, 1))), planes + (CLIP if clip else []))
    # --- the strata: hard dark basalt that sticks out, soft ochre and rust between that has worn back
    LAY_ = [(-9.5, -4.7, "Secondary", .0), (-4.7, -4.0, "Rock", -.05), (-4.0, -2.0, "Secondary", .4), (-2.1, -.55, "Foam", -.05), (-.62, -.3, "Rock", .4),
            (1.2, 1.55, "Rock", .45), (1.45, 2.65, "Foam", .0), (2.55, 4.3, "Secondary", .45), (4.3, 5.0, "Ivory", -.05), (5.0, 9.5, "Secondary", .05)]
    for j, (w0, w1, ch, jut) in enumerate(LAY_):
        u = -12.5 + rr.uniform(0, .5); k = 0
        while u < 12.5:
            L = rr.uniform(2.6, 4.8) if w1 - w0 > 1 else rr.uniform(1.8, 3.6); um = u + L / 2; c = P(um, (w0 + w1) / 2)
            if abs(c.x) < 11.6 and abs(c.z) < 8:
                f = min(3.95, BY(c.x, c.z) + BULGE(c.x, c.z) + jut * 1.3 + rr.uniform(-.45, .3)); t = 3.4
                wob = rr.uniform(-.38, .38) if (-.7 < w1 < 0 or 0 < w0 < 1.2) else rr.uniform(-.17, .17)
                rock_(p, ch, P(um, (w0 + w1) / 2 + wob + rr.uniform(-.06, .06), f - t / 2), (L + .12, t, w1 - w0 + .02), j * 50 + k, 9, .62, TI, True, .07)
                # a second split: a thin slab that has parted from the face
                if w1 - w0 > 1.0 and rr.random() < .6: rock_(p, ch, P(um + rr.uniform(-.3, .3), w0 + (w1 - w0) * rr.uniform(.3, .7), f - .1), (L * rr.uniform(.45, .7), .9, (w1 - w0) * rr.uniform(.5, .8)), j * 50 + k + 900, 10, .8, TI, True, .16)
            u += L; k += 1
    # rubble wedged in the open seam, at its two lips
    for i in range(18):
        u = rr.uniform(-10, 10); w = -.45 + rr.uniform(-.08, .2) if i % 2 else 1.3 - rr.uniform(-.08, .2); c = P(u, w)
        rock_(p, ("Secondary", "Rock", "Ivory")[i % 3], P(u, w, BY(c.x, c.z) + BULGE(c.x, c.z) - rr.uniform(-.1, .6)), (rr.uniform(.5, 1.5), .9, rr.uniform(.3, .75)), 700 + i, 9, .9, TI, True, .5)
    h = b.node("seam", (0, 0, 0)); us = [-10.4 + 2.08 * i for i in range(11)]
    h.loft("Glow", FLAT, [[tuple(P(u, -1.2, BY(u) + BULGE(u, 0) - 1.7)), tuple(P(u, 1.95, BY(u) + BULGE(u, 0) - 1.7)), tuple(P(u, 1.95, BY(u) + BULGE(u, 0) - 2.0)), tuple(P(u, -1.2, BY(u) + BULGE(u, 0) - 2.0))] for u in us])
    b.spots["seam"] = [list(P(u, .45, BY(u) + BULGE(u, 0) - .6)) for u in (-8, -4.8, -1.6, 1.6, 4.8, 8)]
    # --- the net: wire ropes in diamonds, a clamp on every crossing, rock bolts with plates
    NET = lambda x, z: min(4.1, BY(x, z) + max(.95, BULGE(x, z) * 1.02 + .62)); SX, SZ = 4.4, 3.4; drips = []
    for d in (1, -1):
        for k in range(-7, 8):
            c = k * SZ; pts = []
            for i in range(41):
                x = -10.0 + i * .5; z = c + d * x * SZ / SX
                if abs(z) <= min(5.9, 14.3 - abs(x) * .99): pts.append((x, NET(x, z) + .06 * d, z))
            runs = [[]]
            for i in range(81):
                x = -10.0 + i * .25; z = c + d * x * SZ / SX
                torn = abs(x * E_W.x + z * E_W.z - .45) < .95 + .2 * math.sin(x * 2.3 + k) and abs(x) < 6.4
                if abs(z) <= min(5.9, 14.3 - abs(x) * .99) and not torn: runs[-1].append(V3((x, NET(x, z) + .06 * d, z)))
                elif runs[-1]: runs.append([])
            for r_ in runs:
                if len(r_) > 2:
                    pipe(p, "Accent", r_[::2] + ([r_[-1]] if len(r_) % 2 == 0 else []), .09, 6, 1)
                    for e, o in ((r_[0], r_[1]), (r_[-1], r_[-2])):
                        if abs(e.x * E_W.x + e.z * E_W.z - .45) < 1.5 and abs(e.x) < 6.6:
                            dv = (e - o).normalized(); pipe(p, "Accent", [e, e + dv * .25 + V3((0, .22, 0)), e + dv * .2 + V3((rr.uniform(-.2, .2), .5, rr.uniform(-.2, .2)))], .09, 5, 3); spun(p, "Hardware", e - dv * .35, e - dv * .05, [(0, .17), (1, .17)], 8)
    nodes_ = []
    for i in range(-3, 4):
        for k in range(-4, 5):
            x = i * SX; z = k * SZ
            if (i + k) % 2: x = i * SX
            for dx, dz in ((0, 0), (SX / 2, SZ / 2)):
                xx, zz = x + dx, z + dz
                if abs(xx) <= 9.8 and abs(zz) <= min(5.6, 13.8 - abs(xx)) and not (abs(xx * E_W.x + zz * E_W.z - .45) < 1.25 and abs(xx) < 6.4): nodes_.append((xx, zz))
    for n_, (x, z) in enumerate(sorted(set((round(a, 2), round(c, 2)) for a, c in nodes_))):
        y = NET(x, z); spun(p, "Hardware", (x, y - .16, z), (x, y + .2, z), [(0, .15), (.3, .22), (.8, .22), (1, .13)], 8); drips.append([x, y, z])
    anchors = [(-SX * 1.5, SZ * .75), (-SX, -SZ), (-.6, SZ + .2), (SX, SZ), (SX * .5, -SZ * 1.5 + .7), (SX * 1.5, -SZ * .75)]
    for x, z in anchors:
        y = NET(x, z); f = frame((x, y - .05, z), (-1, 0, 0), Z); g_ = f @ Matrix.Rotation(math.pi / 4, 4, "Z")
        p.slab("Primary", g_, box(-.95, -.95, .95, .95, .22), .38, .1); p.slab("Hardware", f, [(math.cos(TAU * i / 8) * .62, math.sin(TAU * i / 8) * .62) for i in range(8)], .5, .06)
        spun(p, "Detail", (x, y + .35, z), (x, y + .8, z), [(0, .45), (.8, .45), (1, .35)], 6); spun(p, "Hardware", (x, y + .75, z), (x, y + .95, z), [(0, .2), (.9, .2), (1, .1)], 10); spun(p, "Gold", (x, y + 1.0, z), (x, y + 1.08, z), [(0, .26), (1, .26)], 10)
        for k in range(4): a = TAU * k / 4; p.rivet(g_, math.cos(a) * .68 + 0, math.sin(a) * .68, .38, .13)
        spun(p, "Hardware", (x, y - 2.2, z), (x, y, z), [(0, .22), (1, .22)], 8)
    b.spots["net"] = drips
    # --- the frame: orange H beams above and below that hit first, posts at the sides, gussets at the corners
    FY_ = lambda x, z: BY(x, z) + 1.35
    def beam_x(z, x0, x1, n=18):
        xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
        for ch, dz0, dz1, dy0, dy1 in (("Primary", -.68, .68, -.05, .42), ("Primary", -.68, .68, -1.55, -1.2), ("Hardware", -.22, .22, -1.2, -.05)):
            p.loft(ch, FLAT, [[(x, FY_(x, z) + dy0, z + dz0 + .08), (x, FY_(x, z) + dy0, z + dz1 - .08), (x, FY_(x, z) + dy0 + .08, z + dz1), (x, FY_(x, z) + dy1 - .08, z + dz1), (x, FY_(x, z) + dy1, z + dz1 - .08), (x, FY_(x, z) + dy1, z + dz0 + .08), (x, FY_(x, z) + dy1 - .08, z + dz0), (x, FY_(x, z) + dy0 + .08, z + dz0)] for x in xs])
    def sfr(x, z, off=0): d = (FY_(x + .05, z) - FY_(x - .05, z)) / .1; return frame((x, FY_(x, z) + off, z), (-1, -d, 0), Z)
    for s in (1, -1):
        z = s * 6.95; beam_x(z, -8.3, 8.3)
        for i in range(8):
            x = -7.7 + 2.2 * i
            for dz in (-.48, .48): p.bolt(sfr(x, z + dz, .42), 0, 0, 0, .15)
            if i < 7: p.slab("Hardware", face((x + 1.1, FY_(x + 1.1, z) - .65, z), X, Z, Y), box(-.14, -.75, .14, .75), .001, .0005) if False else p.slab("Primary", frame((x + 1.1 - .12, 0, z), Y, Z), box(FY_(x + 1.1, z) - 1.2, -.7, FY_(x + 1.1, z) - .06, .7, .1), .24, .05)
        # hardened steel strike heads on the beam, blunt pyramids on bolted bases
        for x in (-6.6, -2.2, 2.2, 6.6):
            f = sfr(x, z, .4); p.slab("Hardware", f, box(-.85, -.6, .85, .6, .18), .28, .07)
            a0 = [(-.68, -.48), (.68, -.48), (.68, .48), (-.68, .48)]; p.loft("Detail", f, [[(u, v, .26) for u, v in a0], [(u * .9, v * .9, .55) for u, v in a0], [(u * .42, v * .42, 1.02) for u, v in a0]])
            for u in (-.82, .82): p.rivet(f, u, 0, .28, .12)
        for x in (-4.4, 0, 4.4): stripes(p, sfr(x, z, .43), 1.9, 1.0, 4, "Gold", "Hardware")
    for s in (1, -1):
        x = s * 10.85; y = BY(x) + .9
        p.slab("Primary", frame((x - .75, y - .15, 0), X, Z), box(0, -6.2, 1.5, 6.2, .1), .5, .12) if False else None
        for ch, a, c, dy0, dy1 in (("Primary", -.72, .72, .15, .6), ("Primary", -.72, .72, -1.35, -.95), ("Hardware", -.24, .24, -.95, .15)):
            p.slab(ch, frame((x + a, 0, 0), Y, Z) if True else None, box(y + dy0, -3.9, y + dy1, 3.9, .08), c - a, .08, both=True)
        for k in range(6): p.bolt(frame((x + .38 * s, y + .6, -3.25 + 1.3 * k), (-1, 0, 0), Z), 0, 0, 0, .15); p.bolt(frame((x - .38 * s, y + .6, -3.25 + 1.3 * k), (-1, 0, 0), Z), 0, 0, 0, .15)
        for z in (-2.3, 2.3):
            f = frame((x, y + .62, z), (-1, 0, 0), Z); p.slab("Hardware", f, box(-.72, -.8, .72, .8, .2), .22, .06); p.turned("Detail", f @ V3((0, -.55, .42)), f @ V3((0, .55, .42)), [(0, .1), (.1, .24), (.9, .24), (1, .1)], 10)
        for sg in (1, -1): # a braced corner: a slanted H strut from the post to the beam, with a bolted gusset at each end
            a_, c_ = V3((s * 10.85, BY(10.85) + 1.3, sg * 3.7)), V3((s * 8.1, BY(8.1) + 1.5, sg * 6.95)); d = (c_ - a_).normalized(); f = face((a_ + c_) / 2, d, V3((0, 1, 0)).cross(d), (0, 1, 0)); L = (c_ - a_).length / 2
            p.slab("Primary", f, box(-L, -.55, L, .55, .1), .4, .1); [p.slab("Primary", f @ Matrix.Translation((0, t, .3)), box(-L, -.12, L, .12), .3, .04) for t in (-.46, .46)]
            stripes(p, f @ Matrix.Translation((0, 0, .42)), 2.0, .62, 4, "Gold", "Hardware")
            for e in (a_, c_):
                g_ = frame(e + V3((0, .25, 0)), (-1, 0, 0), Z); p.slab("Primary", g_, [(math.cos(TAU * i / 8 + .39) * 1.0, math.sin(TAU * i / 8 + .39) * 1.0) for i in range(8)], .35, .08); boltring(p, g_ @ V3((0, 0, .36)), X, Z, .62, 6, .14); p.bolt(g_, 0, 0, .35, .24)
        # the rope that carries the net, with brake rings that take the blow, and turnbuckles
        xx = s * 9.9
        rope = [(xx, NET(xx, z) + .05, z) for z in [-4.0 + .8 * i for i in range(11)]]; pipe(p, "Hardware", rope, .2, 8, 2)
        for z in (-2.2, 2.2):
            y_ = NET(xx, z) + .1; hoop(p, "Red", -.1, .1, .42, .68, .05, 20, Matrix.Translation((xx - s * .1, y_, z))); hoop(p, "Detail", .1, .25, .3, .46, .04, 16, Matrix.Translation((xx - s * .1, y_ - .1, z)))
        y_ = NET(xx, 0) + .1; spun(p, "Detail", (xx, y_, -.75), (xx, y_, .75), [(0, .2), (.08, .36), (.25, .36), (.3, .25), (.7, .25), (.75, .36), (.92, .36), (1, .2)], 10)
    for s in (1, -1):
        z = s * 5.85; pipe(p, "Hardware", [(x, NET(x, z) + .05, z) for x in [-8.0 + 1.6 * i for i in range(11)]], .2, 8, 2)
        for x in (-6.6, 0, 6.6): y_ = NET(x, z) + .1; spun(p, "Detail", (x - .7, y_, z), (x + .7, y_, z), [(0, .2), (.08, .34), (.25, .34), (.3, .23), (.7, .23), (.75, .34), (.92, .34), (1, .2)], 10)
        for x in (-7.6, -3.3, 3.3, 7.6): y_ = NET(x, z); p.slab("Gold", frame((x - .2, y_ - .1, z - .3), X, Z), box(0, 0, .4, .9 if s < 0 else .6, .08) if s > 0 else box(0, -.3, .4, .6, .08), .42, .08)
    # --- a rock fall sign, a slope monitor with its lamp, a rating plate
    f = frame((-7.4, NET(-7.4, -2.6) + .75, -2.6), (-1, -.14, 0), Z); d_ = f @ Matrix.Rotation(math.pi / 4, 4, "Z")
    p.slab("Hardware", d_, box(-1.45, -1.45, 1.45, 1.45, .2), .18, .05); p.slab("Gold", d_ @ Matrix.Translation((0, 0, .15)), box(-1.22, -1.22, 1.22, 1.22, .14), .1, .02)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, .26)), [(.95, -.85), (.95, .85), (-.0, -.85)], .06, .01)
    for u, v, r_ in ((-.25, .45, .26), (-.55, -.05, .2), (-.75, -.55, .3), (-.1, -.25, .14)): p.slab("Hardware", f @ Matrix.Translation((u, v, .26)), [(math.cos(TAU * i / 6 + u) * r_, math.sin(TAU * i / 6 + u) * r_) for i in range(6)], .06, .01)
    for x, z in ((-1.7, 0), (1.7, 0), (0, 1.7), (0, -1.7)): p.rivet(f, x * .9, z * .9, .2, .14)
    f = frame((7.6, NET(7.6, 3.1) + .5, 3.1), (-1, .16, 0), Z); p.slab("Hardware", f, box(-1.35, -1.05, 1.35, 1.05, .2), .55, .1); p.slab("Secondary", f @ Matrix.Translation((0, 0, .5)), box(-1.18, -.88, 1.18, .88, .14), .12, .03)
    gauge(p, f @ Matrix.Translation((-.45, .05, .62)), .55, "Detail", "Ivory", -.5); label(p, f @ Matrix.Translation((.62, -.35, .62)), .95, .6, "Gold", 3, 3)
    spun(p, "Hardware", f @ V3((.6, .25, .5)), f @ V3((.6, .25, .95)), [(0, .42), (.7, .42), (1, .34)], 12); spun(b.node("lamp"), "Glow", f @ V3((.6, .25, .9)), f @ V3((.6, .25, 1.3)), [(0, .3), (.6, .24), (1, .05)], 12)
    braid(p, [f @ V3((-1.1, -.9, .3)), f @ V3((-1.6, -2.2, .7)), f @ V3((-.4, -3.2, .2))], .14, "Gold", "Hardware")
    # pebbles lodged in the net
    for i in range(12):
        x = rr.uniform(-8, 8); z = rr.uniform(-5.4, -3.2); rock_(p, ("Secondary", "Rock", "Ivory", "Foam")[i % 4], (x, BY(x, z) + BULGE(x, z) + .3, z), (rr.uniform(.25, .7), rr.uniform(.3, .55), rr.uniform(.25, .55)), 2000 + i, 10, .9, rr.uniform(0, 3), False, .6)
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
        s_ = (1.85, 1.2, 1.55, .95, 1.7, 1.15, 1.4, .85, 1.05)[i]; at_ = ((-10.5, 3.7, 4.6), (-10.6, 3.4, -4.6), (-5.6, 3.9, 6.7), (2.2, 3.9, 6.9), (10.2, 3.6, 5.2), (10.7, 3.6, -.8), (9.6, 3.7, -5.6), (3.0, 3.7, -6.9), (-4.6, 3.7, -6.6))[i]
        q = b.node(f"boulder{i}", at_, None, .04); r = random.Random(60 + i)
        base = []
        for k in range(26):
            d = V3((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); sq = V3((1.25, 1.0, .8)); d2 = V3([d[m] / sq[m] for m in range(3)]).normalized()
            base.append((V3([d[m] * sq[m] for m in range(3)]) * s_ * r.uniform(.68, 1.0), d2))
        s_ *= .8; base = [(v * .8, d) for v, d in base]
        def make(bm, s_=s_): bmesh.ops.create_cube(bm, size=2.0 * s_)
        n = V3((r.uniform(-.3, .3), r.uniform(-.3, .3), 1)).normalized(); cuts = (-9, -.28 * s_, .08 * s_, 9)
        for k, ch in enumerate(("Secondary", "Rock" if i % 2 else "Ivory", "Foam")):
            extra = ([(n * cuts[k], -n)] if k else []) + ([(n * cuts[k + 1], n)] if k < 2 else [])
            shard(q, ch, make, base + extra)
    b.shine = dict(Primary=(.35, .36), Secondary=(.2, .62), Accent=(.8, .5), Detail=(.85, .34), Hardware=(.6, .5), Rock=(.05, .7), Ivory=(.05, .7), Copper=(.15, .65), Foam=(.15, .6), Gold=(.45, .4), Red=(.4, .4))
    chips(p, 40, 5, "Primary", .7)


    # the few studs that stand furthest forward are pressed in, so the plate is not squeezed flatter than the others
    for mesh in p.mesh.values():
        for v in mesh.verts:
            v.co.y = min(v.co.y, 5.1)
    return b
