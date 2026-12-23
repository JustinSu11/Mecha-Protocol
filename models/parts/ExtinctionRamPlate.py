"""ExtinctionRamPlate, "MeteorPlow". Extinction ram plate, "Meteor Plow", Meteor. The heat shield of a ship that falls from orbit: a blunt prow of great black tiles that have lifted off a white hot face"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#e6dcc2", Secondary="#1c1c24", Accent="#a08f86", Hardware="#131316", Detail="#b9bcc2", Copper="#c77a3c", Gold="#d9a441", Red="#c8321c", Ivory="#efe8d8", Foam="#3a3a44")
TILE = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
MESHES = {
    "Secondary.Slide": [("in*", TILE)],
    "Secondary.Fork": [("out*", TILE)],
    "Primary": [("*", ("Primary", "Ivory"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Rock"))],
    "Hardware": [("*", ("Hardware", "Void", "Secondary", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc080"


def fire(point, _facing):
    """White hot along the leading edge of the prow, then orange down the slopes, deep red at the sides, with streaks that run back."""
    f = noise.noise(Vector((point.x * 0.35, point.y * 0.35, point.z * 1.7))) * 0.3 + noise.noise(point * 0.9) * 0.18
    k = min(1, max(0, 1.0 - abs(point.x) / 11.5 - abs(point.z) / 40 + f))
    if k > 0.7:
        return (1.0, 0.95 + 0.3 * (k - 0.8), 0.45 + 1.9 * (k - 0.7))
    return (0.28 + 1.1 * min(k, 0.66), 0.01 + 1.35 * max(0, k - 0.3), 0.01 + 0.1 * k)


SHADES = {"Glow": fire}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("ExtinctionRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    rr = random.Random(10); V3 = Vector
    HY = lambda x, z=0: 3.7 - 6.4 * max(0, (abs(x) - 1.4) / 10.2) - 1.1 * (z / 8) ** 2
    ZL = lambda x: 7.0 - 3.3 * max(0, min(1, (abs(x) - 2.2) / 8.8))  # the outline narrows towards the sides  # the face of the carrier: a blunt wedge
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
    # --- the tiles: great black heat tiles in three columns down each slope. Each is swept to an arrow and lies over the next one like a shingle
    tiles = []; n = 0
    ROWS = [(-6.55, -2.35), (-2.0, 2.0), (2.35, 6.55)]
    SWEEP = lambda z: 1.7 * (abs(z) / 6.6)  # the joints run back from the middle: an arrow that points forward
    for s in (1, -1):
        for col, (u0, u1) in enumerate(((1.45, 4.35), (4.45, 7.35), (7.45, 10.2))):
            for row, (z0, z1) in enumerate(ROWS):
                sq = lambda u: min(1.0, (ZL(u) - .15) / 6.55)
                zs = [z0, 0, z1] if row == 1 else [z0, z1]
                front = [(u0 + SWEEP(z) - .55, z * sq(u0 + .8)) for z in zs]; back = [(min(11.0, u1 + SWEEP(z)) - .15, z * sq(u1 + .8)) for z in zs]
                poly = front + back[::-1]
                cu = sum(a for a, c in poly) / len(poly); cz = sum(c for a, c in poly) / len(poly)
                nx = nrm(s * cu, cz); at = V3((s * cu, HY(cu, cz), cz)) + nx * .62
                q = b.node(("in" if cu < 4.4 else "out") + str(n), at, None, .04)
                def pt(a, c, off, shrink=1.0):
                    a2 = cu + (a - cu) * shrink; c2 = cz + (c - cz) * shrink
                    lift = .75 * max(0, min(1, (a2 - u0 - SWEEP(c2) + .55) / (u1 - u0 + .4)))  # the front edge is tucked in, the back edge stands proud
                    return V3((s * a2, HY(a2, c2), c2)) + nrm(s * a2, c2) * (off + .28 + lift) - at
                def layer(ch, o0, o1, sh, bev=.12):
                    q.loft(ch, FLAT, [[tuple(pt(a, c, o0, sh)) for a, c in poly], [tuple(pt(a, c, o1 - bev, sh)) for a, c in poly], [tuple(pt(a, c, o1, sh - .045)) for a, c in poly]])
                layer("Gold", -.3, -.05, .8, .05); layer("Glow", -.1, .0, .93, .03)
                layer("Secondary", .0, .55, 1.0, .16); layer("Secondary", .5, .72, .7, .1)
                for k in range(len(back) - 1):  # bone white only as trim: a lip along the raised back edge
                    pipe(q, "Primary", [pt(back[k][0] - .2, back[k][1] + .12, .64), pt(back[k + 1][0] - .2, back[k + 1][1] - .12, .64)], .15, 6, 1)
                for a, c in poly:
                    a2 = cu + (a - cu) * .82; c2 = cz + (c - cz) * .84; no = nrm(s * a2, c2); uu = V3((0, 0, 1)).cross(no).normalized()
                    q.rivet(frame(pt(a2, c2, .7), uu, no.cross(uu)), 0, 0, 0, .19)
                no = nrm(s * cu, cz); uu = V3((0, 0, 1)).cross(no).normalized(); pc = pt(cu + .25, cz, .66)  # a round plug holds each tile
                spun(q, "Accent", pc, pc + no * .24, [(0, .62), (.6, .62), (1, .44)], 14); spun(q, "Hardware", pc + no * .2, pc + no * .34, [(0, .3), (1, .24)], 6)
                tiles.append([s * cu, HY(cu, cz), cz, max(0, 1 - cu / 11.0), *nx]); n += 1
    # the prow: a blunt nose of three great blocks of black carbon, glowing in the joints between them
    PROW = [(-1.95, 2.2), (-1.95, 3.6), (-1.35, 4.45), (-.5, 4.92), (.5, 4.92), (1.35, 4.45), (1.95, 3.6), (1.95, 2.2)]
    BK = lambda z: 2.2 * (abs(z) / 7) ** 2
    for z0, z1 in ((-7.0, -2.55), (-2.1, 2.1), (2.55, 7.0)):
        zs = [z0, z0 + .45, (z0 + z1) / 2, z1 - .45, z1]
        p.loft("Accent", FLAT, [[(x * k, 2.5 + (y - 2.5) * k - BK(z), z) for x, y in PROW] for z, k in zip(zs, (.84, 1, 1, 1, .84))])
        for sx in (1, -1):
            pipe(p, "Primary", [(sx * 1.92, 3.62 - BK(z), z) for z in zs[1:-1]], .2, 8, 1)  # bone trim down both shoulders
            for z in (z0 + .8, (z0 + z1) / 2, z1 - .8):
                no = V3((sx * .6, .8, 0)); p.rivet(frame((sx * 1.66, 4.0 - BK(z), z), (-no.y, no.x, 0), Z), 0, 0, 0, .22)
    for z0, z1 in ((-6.3, -2.9), (-1.75, 1.75), (2.9, 6.3)):  # the leading edge is white hot
        g.loft("Glow", FLAT, [[(-.3, 4.86 - BK(z), z), (0, 5.02 - BK(z), z), (.3, 4.86 - BK(z), z)] for z in (z0, (z0 + z1) / 2, z1)])
    for z in (-2.32, 2.32):  # hot joints of the prow
        g.loft("Glow", FLAT, [[(x * .9, 2.5 + (y - 2.5) * .9 - .1 - BK(z), z + dz) for x, y in PROW] for dz in (-.24, .24)])
    b.spots["tiles"] = tiles; b.spots["nbits"] = 0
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
    b.shine = dict(Primary=(.1, .45), Secondary=(.35, .42), Accent=(.88, .44), Detail=(.88, .3), Hardware=(.6, .5), Copper=(.92, .3), Gold=(.8, .38), Red=(.3, .45), Ivory=(.1, .5), Foam=(.2, .6))
    chips(p, 30, 7, "Primary", .7)


    return b
