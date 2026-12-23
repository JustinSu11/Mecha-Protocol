"""ExtinctionRamPlate, "MeteorPlow". Extinction ram plate, "Meteor Plow", Meteor. The heat shield of a ship that falls from orbit: its tiles have come off and float on a white hot front"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#e6dcc2", Secondary="#1c1c24", Accent="#a08f86", Hardware="#131316", Detail="#b9bcc2", Copper="#c77a3c", Gold="#d9a441", Red="#c8321c", Ivory="#efe8d8", Foam="#3a3a44")
TILE = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
MESHES = {
    "Secondary.Slide": [("in*", TILE), ("bit*", TILE)],
    "Secondary.Fork": [("out*", TILE)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock"))],
    "Hardware": [("*", ("Hardware", "Void", "Secondary", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc080"


def fire(point, _facing):
    """White hot where the face hits the air first, then orange, then deep red at the rim, with streaks that run outwards."""
    r = math.hypot(point.x, point.z * 1.25)
    a = math.atan2(point.z, point.x)
    f = noise.noise(Vector((math.cos(a) * 3.2, math.sin(a) * 3.2, r * 0.5))) * 0.3 + noise.noise(point * 0.9) * 0.2
    k = min(1, max(0, 0.96 - r / 10 + f))
    if k > 0.68:
        return (1.0, 0.95 + 0.3 * (k - 0.8), 0.45 + 2.0 * (k - 0.68))
    return (0.22 + 1.15 * min(k, 0.66), 0.01 + 1.35 * max(0, k - 0.3), 0.01 + 0.1 * k)


SHADES = {"Glow": fire}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("ExtinctionRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(10); V3 = Vector
    HY = lambda x, z=0: 2.85 - 4.5 * max(0, (abs(x) - .7) / 11.3) ** 1.08 - 2.1 * (z / 8) ** 2
    ZL = lambda x: 6.9 - 2.5 * max(0, min(1, (abs(x) - 5.2) / 5.6))  # the outline narrows towards the sides  # the face of the carrier: a blunt wedge
    def nrm(x, z): e = .1; return V3((-(HY(x + e, z) - HY(x - e, z)) / (2 * e), 1, -(HY(x, z + e) - HY(x, z - e)) / (2 * e))).normalized()
    def sf(x, z, off=0): # a frame on the face: it looks out along the normal, its y is up
        n = nrm(x, z); u = V3((0, 0, 1)).cross(n).normalized(); v = n.cross(u); return frame(V3((x, HY(x, z), z)) + n * off, u, v)
    def sweep(q, ch, pts_fn, section, n=24, caps=True): q.loft(ch, FLAT, [[tuple(pts_fn(i / n, a, c)) for a, c in section] for i in range(n + 1)], caps)
    # --- the plasma face, and behind it the carrier
    g = b.node("front", (0, 0, 0)); xs = [-10.6 + 21.2 * i / 36 for i in range(37)]
    g.loft("Glow", FLAT, [[(x, HY(x, ZL(x) * w), ZL(x) * w) for x in xs] + [(x, HY(x, ZL(x) * w) - .25, ZL(x) * w) for x in reversed(xs)] for w in [-.94 + 1.88 * j / 12 for j in range(13)]])
    for z in (-5.6, -2.8, 0, 2.8, 5.6):  # formers behind the face
        sweep(p, "Hardware", lambda t, a, c, z=z: (-10.4 + 20.8 * t, HY(-10.4 + 20.8 * t, z) - .3 + a, z + c), ((0, -.22), (0, .22), (-.95, .22), (-.95, -.22)), 30)
        for x in (-8.2, -5.0, -1.7, 1.7, 5.0, 8.2): p.rivet(frame((x, HY(x, z) - .75, z + .23), X, Y), 0, 0, 0, .16)
    for x in (-8.8, -5.4, -1.8, 1.8, 5.4, 8.8): p.slab("Hardware", frame((x - .22, 0, 0), Y, Z), [(-3.0, -ZL(x) + .7), (HY(x, ZL(x)) - .5, -ZL(x) + .7), (HY(x) - .4, 0), (HY(x, ZL(x)) - .5, ZL(x) - .7), (-3.0, ZL(x) - .7)], .44, .08)
    # --- the rim of the shield: burnt titanium, top and bottom leading edges in bolted segments
    for sg in (1, -1):
        for i in range(8):
            x0 = -10.4 + 2.6 * i; x1 = x0 + 2.52; Zr = lambda x, sg=sg: sg * ZL(x)
            sweep(p, "Accent", lambda t, a, c, x0=x0, x1=x1: (x0 + (x1 - x0) * t, HY(x0 + (x1 - x0) * t, ZL(x0 + (x1 - x0) * t)) + a, sg * (ZL(x0 + (x1 - x0) * t) + c)), ((.55, -.3), (.85, .15), (.55, .75), (-.2, 1.0), (-1.3, .95), (-1.3, -.55), (.05, -.6)), 8)
            for x in (x0 + .4, x1 - .4): p.bolt(sf(x, sg * (ZL(x) + .25), .85), 0, 0, 0, .16); p.bolt(frame((x, HY(x, ZL(x)) - .75, sg * (ZL(x) + .95)), X if sg < 0 else (-1, 0, 0), Y), 0, 0, 0, .17)
            sweep(p, "Hardware", lambda t, a, c, x1=x1: (x1 - .03 + .14 * t, HY(x1, ZL(x1)) + a, sg * (ZL(x1) + c)), ((.7, -.4), (1.0, .2), (.65, .85), (-.2, 1.1), (-1.2, 1.05), (-1.2, -.6)), 1)
        pipe(p, "Copper", [(x, -2.55, sg * (ZL(x) + .65)) for x in (-9.4, -5.2, 0, 5.2, 9.4)], .22, 10, 1)
        for x in (-8, -4, 0, 4, 8): spun(p, "Hardware", (x - .22, -2.55, sg * (ZL(x) + .65)), (x + .22, -2.55, sg * (ZL(x) + .65)), [(0, .3), (.2, .38), (.8, .38), (1, .3)], 10)
    # --- the sides: a chine beam, and a pod with four small rocket bells that hold the ship's nose into the fall
    for s in (1, -1):
        x = s * 10.9; y = HY(x)
        p.slab("Accent", frame((x - .45, 0, 0), Y, Z), [(y - 1.4, -5.0), (y + .25, -4.8), (y + .75, -3.8), (y + .75, 3.8), (y + .25, 4.8), (y - 1.4, 5.0)], .9, .2, both=True)
        for k in range(8): p.bolt(frame((x + s * .47, y - .2, -4.2 + 1.2 * k), Y if s > 0 else (0, -1, 0), Z), 0, 0, 0, .17)
        p.slab("Primary", frame((x + (0 if s > 0 else -.65), 0, 0), Y, Z), box(-3.5, -3.2, y - .6, 3.2, .6), .65, .2, both=True)
        f = frame((x + s * .66, -2.15, 0), Y if s > 0 else (0, -1, 0), Z)
        p.slab("Hardware", f, box(-1.0, -3.0, 1.0, 3.0, .3), .1, .03)
        for z in (-2.1, -.7, .7, 2.1):
            c = V3((x + s * .5, -2.0, z)); d = V3((s * .55, .85, z * .09)).normalized(); spun(p, "Hardware", c, c + d * .5, [(0, .55), (1, .45)], 16); spun(p, "Accent", c + d * .4, c + d * 1.25, [(0, .3), (.25, .34), (.7, .42), (1, .52), (1, .43), (.55, .24)], 20); tube(p, "Gold", [(0, .42), (0, .52), (.2, .52), (.2, .42)], 16, along(c + d * .45, c + d) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
        for z in (-3.0, 3.0): stripes(p, frame((x + s * .65, -1.0, z), Y if s > 0 else (0, -1, 0), Z), 1.3, .6, 4, "Red", "Ivory")
        pipe(p, "Detail", [(x + s * .55, -3.3, -4.6), (x + s * .95, -3.0, -3.6), (x + s * .95, -3.0, 3.6), (x + s * .55, -3.3, 4.6)], .16, 8, 3)
        for z, sg in ((-4.7, -1), (4.7, 1)):
            braid(p, [(x, -2.6, sg * 3.2), (x + s * .35, -3.0, sg * 4.2), (x - s * .5, -3.3, sg * 4.9), (x - s * 2.2, -3.0, sg * 5.8)], .22, "Gold", "Hardware")
    # --- the tiles: floating hexagons with a felt pad behind, a raised face, pins and numbers. Near the point of the fall they are torn far apart
    # seeds of the tiles in rows like brickwork, packed closer and more shaken near the point of the fall
    def cut2(P, s_, o, gap): # keeps the side of a polygon that is nearer to s_ than to o, less half the joint
        m = (s_ + o) / 2; d = (o - s_).normalized(); out = []
        for i in range(len(P)):
            a_, c_ = P[i], P[(i + 1) % len(P)]; u, v = (a_ - m).dot(d) + gap, (c_ - m).dot(d) + gap
            if u <= 0: out.append(a_)
            if (u <= 0) != (v <= 0): out.append(a_.lerp(c_, u / (u - v)))
        return out
    seeds = []
    for j in range(-2, 3):
        z = j * 2.55; x = -11.5 + (j % 2) * 1.6
        while x < 11.6:
            near = math.hypot(x, z) < 5; q_ = V3((x + rr.uniform(-.4, .4), z + rr.uniform(-.38, .38), 0)); seeds.append(q_); x += rr.uniform(2.3, 2.8) if near else rr.uniform(3.0, 3.9)
    tiles = []; n = 0
    for i, s_ in enumerate(seeds):
        x, z = s_.x, s_.y
        if abs(x) > 10.3 or abs(z) > ZL(x) - .7: continue
        d = math.hypot(x, z * 1.15)
        if d < 2.0: continue
        P = [V3((-10.3, -6.6, 0)), V3((10.3, -6.6, 0)), V3((10.3, 6.6, 0)), V3((-10.3, 6.6, 0))]; hot = max(0, 1 - d / 8.5)
        for o in seeds:
            if o is not s_ and (o - s_).length < 7.5: P = cut2(P, s_, o, .03 + .24 * hot ** 1.5)
        for sx in (1, -1):
            for sz in (1, -1): # keep inside the outline
                a0, a1 = V3((sx * 5.2, sz * 6.25, 0)), V3((sx * 10.8, sz * 3.75, 0)); no = V3((sx * 2.5, sz * 5.6, 0)).normalized()
                out = []
                for k in range(len(P)):
                    a_, c_ = P[k], P[(k + 1) % len(P)]; u, v = (a_ - a0).dot(no), (c_ - a0).dot(no)
                    if u <= 0: out.append(a_)
                    if (u <= 0) != (v <= 0): out.append(a_.lerp(c_, u / (u - v)))
                P = out
        P = [a_ for k, a_ in enumerate(P) if (a_ - P[k - 1]).length > .22]
        if len(P) < 3: continue
        cen = sum(P, V3()) / len(P); hx = [((a_ - cen).x, (a_ - cen).y) for a_ in P]
        if min(max(a_[0] for a_ in hx) - min(a_[0] for a_ in hx), max(a_[1] for a_ in hx) - min(a_[1] for a_ in hx)) < .8: continue
        k_ = 1 + .09 * hot; xx, zz = cen.x * k_ if abs(cen.x) < 9 else cen.x, cen.y * k_
        nx = nrm(xx, zz); at = V3((xx, HY(xx, zz), zz)) + nx * (.86 + .38 * hot + rr.uniform(-.08, .08))
        q = b.node(f"{'in' if d < 6 else 'out'}{n}", at, None, .04); u = V3((0, 0, 1)).cross(nx).normalized(); v = nx.cross(u)
        peel = rr.random() < .12 and d > 5; tilt = Matrix.Rotation(rr.uniform(-.09, .09) * (.3 + 2.2 * hot) + (.36 if peel else 0) * (-1 if zz > 0 else 1), 4, u) @ Matrix.Rotation(rr.uniform(-.09, .09) * (.3 + 2.2 * hot), 4, v); f = tilt @ frame((0, 0, 0), u, v)
        bone = abs(abs(zz) * 1.05 + abs(xx) * .62 - 6.6) < 1.05
        ch = "Primary" if bone else "Secondary"; sh = lambda t: [(a_ * t, c_ * t) for a_, c_ in hx]
        q.slab(ch, f, hx, .6, .16); q.slab("Gold", f @ Matrix.Translation((0, 0, -.22)), sh(.74), .24, .04); q.slab("Glow", f @ Matrix.Translation((0, 0, -.08)), sh(.93), .1, .02)
        if len(hx) >= 3: q.slab(ch, f @ Matrix.Translation((0, 0, .56)), sh(.74), .14, .05)
        for k in range(len(hx)): 
            if k % 2 == 0: q.rivet(f, hx[k][0] * .8, hx[k][1] * .8, .62, .14)
        mn = min(max(a_[0] for a_ in hx) - min(a_[0] for a_ in hx), max(a_[1] for a_ in hx) - min(a_[1] for a_ in hx)) * .5; dk, lt = ("Hardware", "Accent") if bone else ("Accent", "Foam")
        kind = rr.randrange(5)
        if kind == 0: # a number plate
            for k in range(3): q.slab(dk, f @ Matrix.Translation((-mn * .5, .3 - .3 * k, .69)), box(0, -.06, mn * rr.uniform(.6, 1.0), .06), .05, .01)
        elif kind == 1: # a round plug with its bolts, where the tile is held
            spun(q, "Accent", f @ V3((0, 0, .65)), f @ V3((0, 0, .85)), [(0, mn * .4), (.7, mn * .4), (1, mn * .32)], 16); spun(q, "Hardware", f @ V3((0, 0, .8)), f @ V3((0, 0, .95)), [(0, mn * .2), (1, mn * .16)], 6)
            for k in range(4): q.rivet(f, math.cos(TAU * k / 4 + .7) * mn * .55, math.sin(TAU * k / 4 + .7) * mn * .55, .7, .11)
        elif kind == 2: # a crack filled with gap filler
            ang = rr.uniform(0, 3); pts = [f @ V3((math.cos(ang) * t + rr.uniform(-.18, .18), math.sin(ang) * t + rr.uniform(-.18, .18), .69)) for t in (-mn * .7, -mn * .25, mn * .2, mn * .7)]; pipe(q, "Gold", pts, .07, 5, 1)
        elif kind == 3: # two slots for the lifting tool
            for k in (-.3, .3): q.slab("Hardware", f @ Matrix.Translation((k * mn * 1.3, 0, .67)), box(-.14, -mn * .45, .14, mn * .45, .07), .1, .03); q.slab("Accent", f @ Matrix.Translation((k * mn * 1.3, mn * .55, .67)), box(-.22, -.1, .22, .1, .04), .14, .03)
        else: stripes(q, f @ Matrix.Translation((0, -mn * .2, .72)), mn * 1.3, .42, 4, "Red", "Primary" if bone else "Hardware")
        tiles.append([xx, HY(xx, zz), zz, hot, *nx]); n += 1
    # the nose: a heavy carbon cap above and below, where the fall hits first
    for sg in (1, -1):
        plan = [(-2.4, HY(2.4, 6.9) - .5), (2.4, HY(2.4, 6.9) - .5), (2.2, 3.3), (.7, 4.55), (-.7, 4.55), (-2.2, 3.3)]
        z0 = sg * 6.9 - .9
        p.slab("Foam", frame((0, 0, z0), X, Y), plan, 1.8, .4, both=True)
        for x in (-1.55, 1.55): p.slab("Red", frame((x - .18, 0, z0 - .06), X, Y), box(0, 1.6, .36, 3.2, .06), 1.92, .06)
        p.slab("Accent", frame((0, 0, z0 + .65), X, Y), [(-1.3, 3.0), (1.3, 3.0), (.65, 4.75), (-.65, 4.75)], .5, .15, both=True)
        for x in (-1.7, -.6, .6, 1.7): p.bolt(frame((x, 2.6 - .15 * abs(x), sg * 7.82), (1, 0, 0) if sg > 0 else (-1, 0, 0), Y), 0, 0, 0, .2)
    # the broken bits that are left over the point of the fall
    for i in range(11):
        a = TAU * i / 11 + rr.uniform(-.3, .3); d = rr.uniform(.9, 2.1) if i > 1 else rr.uniform(.2, .6); x, z = math.cos(a) * d, math.sin(a) * d * .85; at = V3((x, HY(x, z) + rr.uniform(.8, 1.7), z)); s_ = rr.uniform(.22, .52)
        q = b.node(f"bit{i}", at, None, .02); pl = []
        for k in range(9): dv = V3((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(); pl.append((dv * s_ * rr.uniform(.45, .9), dv))
        shard(q, "Secondary" if i % 3 else "Primary", lambda bm, s_=s_: bmesh.ops.create_cube(bm, size=s_ * 2.0), pl)
    b.spots["tiles"] = tiles; b.spots["nbits"] = 11
    # --- behind: a separation ring, two gas bottles in straps, ribs, plumbing
    p.slab("Hardware", frame((0, -2.8, 0), X, Z), box(-9.4, -5.8, 9.4, 5.8, 2.2), .5, .15)
    tube(p, "Accent", [(-4.0, 3.6), (-4.0, 4.8), (-3.8, 5.0), (-3.3, 4.9), (-3.3, 3.6)], 48)
    for i in range(16): a = TAU * i / 16; p.bolt(frame((math.cos(a) * 4.3, -4.02, math.sin(a) * 4.3), X, Z), 0, 0, 0, .2)
    for x in (-7.0, 7.0):
        spun(p, "Primary", (x, -3.45, -4.3), (x, -3.45, 4.3), [(0, .12), (.02, .4), (.08, .55), (.92, .55), (.98, .4), (1, .12)], 24)
        for z in (-2.7, 0, 2.7): tube(p, "Gold", [(-.3, .53), (-.3, .66), (.3, .66), (.3, .53)], 24, Matrix.Translation((x, -3.45, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        for z in (-5.0, 5.0): fitting(p, (x, -3.45, z * .84), (0, 0, 1 if z > 0 else -1), .24, "Copper")
        pipe(p, "Copper", [(x, -3.45, 4.9), (x * .85, -3.6, 5.3), (x * .5, -3.6, 4.6), (x * .35, -3.5, 2.8)], .2, 8, 5)
    for x, z in ((-3.6, 0), (3.6, 0), (0, 3.6), (0, -3.6)): p.slab("Detail", frame((x * .5, -3.35, z * .5), X, Z), box(-.28 - abs(x) * .5, -.28 - abs(z) * .5, .28 + abs(x) * .5, .28 + abs(z) * .5, .1), .3, .07)
    spun(p, "Accent", (0, -3.9, 0), (0, -3.2, 0), [(0, 1.1), (.4, 1.5), (1, 1.5)], 28); boltring(p, (0, -3.9, 0), Z, X, .7, 6, .18)
    label(p, frame((-4.0, -3.32, -4.8), X, Z), 2.2, 1.0, "Gold", 3, 9); label(p, frame((4.0, -3.32, 4.8), X, Z), 2.2, 1.0, "Ivory", 3, 2)
    b.shine = dict(Primary=(.1, .45), Secondary=(.35, .42), Accent=(.88, .44), Detail=(.88, .3), Hardware=(.6, .5), Copper=(.92, .3), Gold=(.8, .38), Red=(.3, .45), Ivory=(.1, .5), Foam=(.2, .6))
    chips(p, 30, 7, "Primary", .7)


    return b
