"""JunkRamPlate, "Snowplow". Snowplow (junk ram plate): a city V-plow. Two curved moldboard wings hinge on a centre post, steel cutting edges top and bottom, trip springs and push frame behind. y forward, z up"""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(Primary="#e8a50a", Secondary="#1d1d21", Accent="#737a83", Hardware="#141416", Detail="#8d929a", Red="#b4231c", Ivory="#e6e0cf", Gold="#d9861c", Copper="#a8603a", Foam="#9aa6b4")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb070"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from mathutils import noise
    b = Remake("JunkRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    V_ = Vector; rr = random.Random(7)
    def sv(x): return abs(x) / 11.8
    def ztop(x): return 3.2 + 3.9 * sv(x) ** 1.2
    ZB = -6.8
    def dent(x, z):
        d = .16 * noise.noise(V_((x * .55, z * .55, 2.0)))
        for cx, cz, r, k in ((-7.2, -2.6, 2.2, .5), (-3.6, 1.6, 1.3, .35), (3.2, -3.8, 1.6, .4), (9.6, -1.0, 1.5, .35)): d -= k * max(0, 1 - ((x - cx) ** 2 + (z - cz) ** 2) / r ** 2) ** 2
        return d
    def S(x, v, off=0.0):
        """A point on the face of a wing: x across, v from the bottom (0) to the top (1)."""
        z = ZB + (ztop(x) - ZB) * v; y = 2.8 - 4.0 * sv(x) - 1.55 * math.sin(math.pi * min(1, v / .86)) + 17 * max(0, v - .74) ** 2 + 8 * max(0, .2 - v) ** 2
        return V_((x, y + dent(x, z) + off, z))
    def N(x, v):
        s = 1 if x >= 0 else -1; x = s * max(abs(x), .1); du = S(x + .05, v) - S(x - .05, v); dv = S(x, v + .01) - S(x, v - .01); n = du.cross(dv).normalized()
        return n if n.y > 0 else -n
    def on(x, v, off=0.0):
        o = S(x, v) + N(x, v) * off; up = (S(x, min(1, v + .02)) - S(x, max(0, v - .02))).normalized(); n = N(x, v); right = up.cross(n)
        return face(o, right, up, n)
    def sheet_(ch, xa, xb, lo, hi, off0, off1, nx=24, nv=18, q=None):
        """A skin that follows the face between x = xa..xb, v = lo(t)..hi(t)."""
        rings = []
        for i in range(nx + 1):
            t = i / nx; x = xa + (xb - xa) * t; a, c = (lo(t) if callable(lo) else lo), (hi(t) if callable(hi) else hi); vs = [a + (c - a) * j / nv for j in range(nv + 1)]
            rings.append([tuple(S(x, v, off1)) for v in vs] + [tuple(S(x, v, off0)) for v in reversed(vs)])
        (q or p).loft(ch, FLAT, rings)
    for s in (1, -1):
        # the moldboard: dented yellow skin, two dark stiffeners behind it
        sheet_("Primary", s * .35, s * 11.75, .0, 1.0, -.45, .0, 30, 20)
        # black hazard band on the outer end: slanted bars
        for k, v0 in enumerate((.04, .30, .56, .82)):
            rings = []
            for j in range(13):
                x = 8.3 + 3.45 * j / 12; va = v0 + .10 * j / 12 * 2.2; lo_, hi_ = min(.93, max(.1, va)), min(.93, max(.1, va + .13)); hi_ = max(hi_, lo_ + .004)
                rings.append([tuple(S(s * x, lo_, .09)), tuple(S(s * x, hi_, .09)), tuple(S(s * x, hi_, -.02)), tuple(S(s * x, lo_, -.02))])
            p.loft("Secondary", FLAT, rings)
        # bolted straps down the face
        for x in (2.1, 8.0):
            sheet_("Secondary", s * (x - .28), s * (x + .28), .06, .94, -.02, .18, 3, 18)
            for v in (.11, .24, .38, .52, .66, .79, .9): p.bolt(on(s * x, v, .17), 0, 0, 0, .19)
        # a pressed rib along the middle of the face
        pipe(p, "Primary", [S(s * (.9 + 10.6 * i / 20), .50, .02) for i in range(21)], .2, 8, 2)
        # cutting edges, bottom and top: replaceable steel segments on a black backing, each with three bolts
        for edge, lo, hi, cnt in ((0, -.03, .12, 5), (1, .935, 1.025, 6)):
            sheet_("Hardware", s * .3, s * 11.8, lo - .015, hi + .015, -.5, .14, 30, 4)
            w = 11.2 / cnt
            for i in range(cnt):
                x0 = .5 + w * i + .07; x1 = .5 + w * (i + 1) - .07; wob = rr.uniform(-.012, .012)
                sheet_("Detail" if (i + edge) % 4 != 2 else "Accent", s * x0, s * x1, lo + wob, hi + wob, .1, .42 if edge == 0 else .34, 8, 3)
                for k in (.2, .5, .8): p.bolt(on(s * (x0 + (x1 - x0) * k), (lo + hi) / 2 + wob, .40 if edge == 0 else .32), 0, 0, 0, .2)
        # rubber snow deflector hanging from the top edge, held by a steel strip
        path = [S(s * (.9 + 10.8 * i / 24), 1.0, 0) + V_((0, .05, .2)) for i in range(25)]
        pipe(p, "Secondary", path, .26, 10, 2)
        sheet_("Secondary", s * .7, s * 11.6, .80, .935, .02, .2, 26, 4)
        sheet_("Accent", s * .7, s * 11.6, .80, .835, .18, .34, 26, 2)
        for i in range(10): p.bolt(on(s * (1.2 + 1.1 * i), .818, .32), 0, 0, 0, .18)
        # marker rod at the outer end, with a reflector
        c0 = S(s * 11.3, .93, .15); pipe(p, "Hardware", [c0, c0 + V_((s * .35, .35, .6)), c0 + V_((s * .5, .4, 1.5))], .13, 8, 3); spun(p, "Red", c0 + V_((s * .5, .4, 1.4)), c0 + V_((s * .5, .4, 2.0)), [(0, .2), (.3, .34), (.8, .3), (1, .1)], 10)
        # work lamp on the face, in a hooded housing
        f3 = on(s * 9.6, .70, .2); o3 = f3 @ V_((0, 0, 0)); n3 = V_((s * -.1, 1, 0)).normalized()
        p.slab("Hardware", f3, box(-.5, -.9, .5, .2, .15), .4, .08)
        spun(p, "Secondary", o3 - n3 * .2, o3 + n3 * .7, [(0, .5), (.4, .85), (.8, .95), (1, .9), (.99, .72), (.8, .68)], 20); spun(p, "Detail", o3 + n3 * .62, o3 + n3 * .8, ring(.7, .95, .18, .04), 20); boltring(p, o3 + n3 * .78, (1, 0, 0), (0, 0, 1), .83, 6, .09)
        lm2 = b.node("lamp" + ("R" if s > 0 else "L"), tuple(o3 + n3 * .56)); spun(lm2, "Glow", (0, 0, 0), tuple(n3 * .14), [(0, .66), (1, .5)], 20); [tube(p, "Secondary", [(.2, r_ - .03), (.2, r_ + .03), (.26, r_ + .03), (.26, r_ - .03)], 20, Matrix.Translation(o3 + n3 * .56) @ FLAT) for r_ in (.22, .44)]
        for dx in (-.25, .25): pipe(p, "Hardware", [o3 + n3 * .8 + V_((dx, 0, -.75)), o3 + n3 * .92 + V_((dx, 0, 0)), o3 + n3 * .8 + V_((dx, 0, .75))], .06, 5, 3)
        # tow eye and shackle low on the face, and the trip-edge chain to it
        c1 = S(s * 4.5, .22, .1); spun(p, "Hardware", c1 - V_((0, .3, 0)), c1 + V_((0, .35, 0)), [(0, .75), (.8, .75), (1, .6)], 16); spun(p, "Detail", c1 + V_((-.5, .65, 0)), c1 + V_((.5, .65, 0)), [(0, .2), (1, .2)], 8)
        pipe(p, "Red", [c1 + V_((-.4, .65, 0)), c1 + V_((-.55, .85, -.7)), c1 + V_((0, .95, -1.15)), c1 + V_((.55, .85, -.7)), c1 + V_((.4, .65, 0))], .17, 8, 4)
        # the end of the wing: a thick black end plate, a skid shoe, a marker lamp
        end = [tuple(S(s * 11.75, v, .25)) for v in [j / 12 for j in range(13)]]
        p.loft("Secondary", FLAT, [[(x + s * dx, y + dy, z) for dx, dy, z in ((0, 0, pz), (.28, 0, pz), (.28, -.7, pz), (0, -.7, pz))] for x, y, pz in end for _ in (0,)])
        for v in (.1, .3, .5, .7, .9): c = S(s * 11.75, v, -.3); spun(p, "Detail", c + V_((s * .2, 0, 0)), c + V_((s * .5, 0, 0)), [(0, .2), (.7, .2), (1, .12)], 6)
        c = S(s * 11.2, 0, -.7); spun(p, "Hardware", c + V_((0, 0, .1)), c + V_((0, 0, -.7)), [(0, .55), (.6, .55), (.62, 1.0), (.85, 1.0), (1, .7)], 20); spun(p, "Accent", c + V_((0, 0, -.12)), c + V_((0, 0, -.34)), ring(.5, .78, .22, .05), 20)
        c = V_((s * 11.5, S(s * 11.5, 1.0).y - .6, ztop(11.5) - .1)); spun(p, "Hardware", c, c + V_((0, 0, .5)), [(0, .55), (.8, .55), (1, .45)], 14)
        lm = b.node("marker" + ("R" if s > 0 else "L"), tuple(c + V_((0, 0, .5)))); spun(lm, "Glow", (0, 0, 0), (0, 0, .5), [(0, .34), (.6, .32), (1, .1)], 14)
        for i in range(4): a = TAU * i / 4 + .4; pipe(p, "Detail", [c + V_((math.cos(a) * .44, math.sin(a) * .44, .45)), c + V_((math.cos(a) * .42, math.sin(a) * .42, 1.0)), c + V_((0, 0, 1.12))], .07, 5, 3)
        # ---- behind the wing: ribs, a torsion tube, trip springs, the angle cylinder
        for x in (1.6, 4.4, 7.4, 10.4):
            rings = []
            for j in range(15):
                v = .04 + .9 * j / 14; a = S(s * (x - .22), v, -.4); c = S(s * (x + .22), v, -.4); d = .55 + .5 * math.sin(math.pi * v)
                rings.append([tuple(a), tuple(c), (c.x, c.y - d, c.z), (a.x, a.y - d, a.z)])
            p.loft("Hardware", FLAT, rings)
        for v in (.27, .70):
            pipe(p, "Accent" if v > .5 else "Secondary", [S(s * (.6 + 10.9 * i / 16), v, -1.25) for i in range(17)], .42, 12, 2)
            for x in (3.0, 6.0, 9.0): a = S(s * x, v, -1.25); b_ = S(s * (x + .5), v, -1.25); spun(p, "Hardware", a, a.lerp(b_, 1), ring(.36, .62, (b_ - a).length, .08), 14)
        for x in (3.0, 5.9, 8.8):
            a = S(s * x, .11, -.9) + V_((0, -.15, 0)); c = S(s * x, .11, -.9) + V_((s * -.2, -1.45, 3.1)); spring(p, a, c, .46, 6.5, .14, "Red" if x == 5.9 else "Detail")
            p.slab("Hardware", frame(c + V_((-.4, -.3, 0)), X, Y), box(0, 0, .8, 1.6, .2), .45, .08); p.slab("Hardware", frame(a + V_((-.4, -.6, -.35)), X, Y), box(0, 0, .8, 1.4, .2), .4, .08)
        a = V_((s * 2.2, -3.0, -1.0)); c = S(s * 8.6, .45, -1.5); p.piston(a, c, .62, .42)
        for e in (a, c): spun(p, "Accent", e + V_((0, 0, -.75)), e + V_((0, 0, .75)), [(0, .4), (.1, .6), (.9, .6), (1, .4)], 14); spun(p, "Detail", e + V_((0, 0, -.9)), e + V_((0, 0, .9)), [(0, .2), (1, .2)], 8)
        braid(p, [(s * 1.4, -3.0, .6), (s * 2.6, -3.3, 1.8), (s * 4.0, -2.6, .9), (s * 5.2, c.y - .8, -.2)], .2)
        braid(p, [(s * 1.0, -3.0, -2.6), (s * 2.8, -2.9, -3.8), (s * 4.2, -2.2, -2.4), (s * 4.6, c.y - 1.0, -1.2)], .2, "Gold")
    for s in (1, -1):
        pts = []
        for i in range(27):
            t = i / 26; x = 1.6 + 5.6 * t; pts.append(S(s * x, .775 - .15 * math.sin(math.pi * t), .42))
        for i, (a_, b2) in enumerate(zip(pts, pts[1:])):
            d = (b2 - a_).normalized(); m = (a_ + b2) / 2; u = d.cross(V_((0, 1, 0))).normalized() if i % 2 else V_((0, 1, 0))
            pipe(p, "Detail", [m + d * .2 * math.cos(TAU * k / 8) + u * .12 * math.sin(TAU * k / 8) for k in range(9)], .055, 5, 1)
        for t_ in (0, -1): p.bolt(face(tuple(pts[t_]), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, .3)
    # the centre post: the wings hinge on it, barrel knuckles round a steel pin
    yc = S(0.1, .46).y
    for i, (z0, z1) in enumerate(((-7.0, -5.0), (-4.9, -2.9), (-2.8, -.8), (-.7, 1.3), (1.4, 3.3))):
        zm = (z0 + z1) / 2; v = (zm - ZB) / (ztop(0) - ZB); y = S(.1, min(1, max(0, v))).y + .15
        spun(p, "Accent" if i % 2 else "Secondary", (0, y, z0), (0, y, z1), [(0, .55), (.08, .82), (.92, .82), (1, .55)], 20)
        for x in (-.85, .85): p.slab("Hardware", face((x, y - .1, zm), (1, 0, 0), (0, 0, 1), (0, 1, 0)), box(-.45, -.55, .45, .55, .15), .28, .06); p.bolt(face((x, y + .17, zm), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, .2)
    pipe(p, "Detail", [(0, S(.1, i / 10).y - .1, ZB - .4 + (ztop(0) - ZB + .7) * i / 10) for i in range(11)], .36, 12, 2)
    # snow catcher: the pointed steel nose under the two edges
    p.loft("Accent", FLAT, [[(-1.9, 2.4, z), (-.5, yc + 1.0 + k, z), (.5, yc + 1.0 + k, z), (1.9, 2.4, z), (.9, 1.6, z), (-.9, 1.6, z)] for z, k in ((-7.6, .15), (-7.3, .45), (-5.6, .3), (-5.2, -.2))])
    for x in (-1.2, 1.2): p.bolt(face((x, yc + .45, -6.4), (1, -x * .5, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, .25)
    # ---- the road sign riveted over a hole in the right wing, and two welded patches
    f = on(5.4 * -1, .60, .42)
    tubeF = lambda ch, o, n, prof, sides=36: spun(p, ch, o, o + n, prof, sides)
    o = f @ V_((0, 0, 0)); n = (f.to_3x3() @ V_(Z)).normalized()
    spun(p, "Ivory", o - n * .15, o + n * .2, [(0, 2.3), (.7, 2.3), (1, 2.18)], 40); spun(p, "Red", o + n * .15, o + n * .3, ring(1.62, 2.14, .15, .03), 40); spun(p, "Detail", o - n * .2, o + n * .12, ring(2.25, 2.45, .32, .05), 40)
    for i in range(8): a = TAU * i / 8 + .2; p.bolt(f, math.cos(a) * 1.92, math.sin(a) * 1.92, .28, .17)
    def bar(x0, y0, x1, y1, w=.17):
        d = V_((x1 - x0, y1 - y0)).normalized(); q = V_((-d.y, d.x)) * w
        p.slab("Secondary", f @ Matrix.Translation((0, 0, .18)), [(x0 - q.x, y0 - q.y), (x1 - q.x, y1 - q.y), (x1 + q.x, y1 + q.y), (x0 + q.x, y0 + q.y)], .16, .03)
    # "30": strokes on the sign (seen from the front, +x of the frame is the viewer's right)
    for seg in ((-.95, .85, -.2, .85), (-.2, .85, -.2, -.85), (-.2, -.85, -.95, -.85), (-.85, 0, -.2, 0), (.25, .85, .95, .85), (.95, .85, .95, -.85), (.95, -.85, .25, -.85), (.25, -.85, .25, .85)): bar(*seg)
    for x, v, w_, h_, t in ((-9.0, .30, 2.0, 1.6, .15), (4.4, .72, 2.4, 1.3, -.12), (4.6, .27, 1.5, 1.5, .3)):
        p.patch("Accent", on(x, v, .02), 0, 0, w_, h_, t, welded=(x > 4.5))
    label(p, on(4.5, .26, .24), 1.2, .9, "Gold", 3, 4)
    stripes(p, on(-4.5, .2, .06), 3.6, 1.0, 5, "Ivory", "Red")
    # scratches: bare steel shows where the paint is gone
    for x, v, L, t in ((-8.4, .66, 1.6, .5), (-8.0, .62, 1.0, .5), (3.4, .42, 1.4, -.3), (8.0, .24, 1.1, .2), (-3.0, .38, 1.3, .9), (-2.8, .32, .8, .9), (5.8, .86, 1.2, .1)):
        f2 = on(x, v, .02) @ Matrix.Rotation(t, 4, "Z"); p.slab("Accent", f2, [(-L / 2, 0), (0, -.07), (L / 2, .03), (0, .09)], .05, .01)
    # ---- the push frame and the mount on the mech
    p.slab("Hardware", frame((0, -3.2, -1.4), X, Z), box(-5.6, -4.6, 5.6, 4.2, 1.2), .8, .2)
    p.slab("Secondary", frame((0, -3.0, -1.4), X, Z) @ Matrix.Translation((0, 0, .1)), box(-4.6, -3.7, 4.6, 3.3, 1.0), .25, .06) if False else None
    p.slab("Accent", face((0, -3.95, -3.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-3.6, -1.5, 3.6, 1.5, .5), .2, .06)
    p.vent(face((0, -3.95, 1.0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 5.0, 2.6, 5, "Secondary")
    stripes(p, face((0, -4.15, -3.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 5.6, 1.4, 6, "Gold", "Hardware")
    for x in (-4.6, 4.6):
        for z in (-5.0, -2.2, 2.0): p.bolt(face((x, -3.98, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 0, 0, 0, .42)
    for z in (-4.2, 1.2):
        for s in (1, -1):
            a = V_((s * 3.8, -3.0, z)); c = V_((s * .5, S(.5, (z - ZB) / (ztop(0) - ZB)).y - .7, z))
            pipe(p, "Secondary", [a, c], .58, 4, 1); spun(p, "Accent", a, a.lerp(c, .12), [(0, .85), (1, .72)], 8); spun(p, "Accent", c.lerp(a, .14), c, [(0, .72), (1, .85)], 8)
            pipe(p, "Hardware", [a + V_((0, 0, .55)), c + V_((0, 0, .55))], .1, 5, 1)
        pipe(p, "Accent", [(-3.8, -2.9, z), (3.8, -2.9, z)], .5, 10, 1)
    spun(p, "Hardware", (0, -3.4, -1.5), (0, -.2, -1.5), [(0, 1.5), (.3, 1.5), (.32, 1.1), (.7, 1.1), (.72, 1.35), (1, 1.35)], 20)
    for x in (-2.0, 2.0): spring(p, (x, -3.0, -4.2), (x * .25, .2, 1.0), .42, 7, .13, "Detail")
    gauge(p, face((2.6, -2.35, 2.4), (1, 0, 0), (0, 0, 1), (0, 1, 0)), .8, "Gold")
    p.slab("Hardware", frame((1.8, -3.2, 1.4), X, Z), box(0, 0, 1.6, 1.8, .3), 1.0, .1)
    # the hydraulic pack on top of the frame, behind the beacon
    p.slab("Red", frame((0, -3.0, 3.0), X, Y), box(-2.0, 0, 2.0, 2.2, .5), 1.2, .2)
    for x in (-1.3, 1.3): spun(p, "Secondary", (x, -1.9, 4.1), (x, -1.9, 4.9), [(0, .5), (.7, .55), (.75, .7), (1, .6)], 16); spun(p, "Detail", (x, -1.9, 4.85), (x, -1.9, 5.15), [(0, .22), (1, .18)], 6)
    for x in (-.5, 0, .5): braid(p, [(x, -.9, 3.7), (x * 2, -.1, 3.3), (x * 3, -1.0, 2.0), (x * 3, -2.6, 1.6)], .16, "Gold")
    # the cracked hose that steams: up from the pack, over the back of the left wing
    top = V_((-6.2, S(-6.2, 1).y - .5, ztop(6.2) + .15))
    braid(p, [(-1.9, -2.2, 3.6), (-3.6, -2.6, 5.0), (-5.0, -1.6, 5.6), (top.x + .4, top.y - 1.1, top.z - .5)], .3, "Gold")
    for i in range(7): a = TAU * i / 7; e = V_((math.cos(a) * .3, 0, math.sin(a) * .3)); pipe(p, "Detail", [(-4.9, -1.7, 5.6) + e if False else V_((-4.95, -1.65, 5.6)) + e * .9, V_((-4.95, -1.5, 5.75)) + e * 1.9], .05, 4, 1)
    b.spots["leak"] = [-4.9, -1.5, 5.8]
    _bk = {c_: len(bm.verts) for c_, bm in p.mesh.items()}
    # ---- the beacon in the notch of the V: bracket, turning mirror, amber glass, wire cage
    c = V_((0, 1.35, 4.35)); b.spots["beacon"] = [0, 1.35, 5.85]
    p.slab("Hardware", frame((0, 1.35, 3.6), X, Y), box(-1.9, -1.6, 1.9, 1.6, .6), .5, .12)
    pipe(p, "Hardware", [(0, -2.2, 3.6), (0, -.2, 3.3), (0, 1.0, 3.5)], .45, 10)
    spun(p, "Secondary", c - V_((0, 0, .3)), c + V_((0, 0, .5)), [(0, 1.5), (.5, 1.7), (.8, 1.7), (1, 1.45)], 32); spun(p, "Detail", c + V_((0, 0, .45)), c + V_((0, 0, .68)), ring(1.15, 1.55, .23, .05), 32); boltring(p, c + V_((0, 0, .66)), X, Y, 1.36, 8, .14)
    g = b.node("glass", (0, 1.35, 5.0)); spun(g, "Glow", (0, 0, 0), (0, 0, 1.9), [(0, 1.14), (.55, 1.12), (.75, 1.0), (.9, .7), (1, .2)], 32)
    t = b.node("turner", (0, 1.35, 5.75)); spun(t, "Glow", (0, 0, -.55), (0, 0, .5), [(0, .28), (.5, .42), (1, .28)], 12)
    spun(t, "Detail", (0, 0, -.75), (0, 0, -.55), [(0, .8), (1, .7)], 16)
    t.bent("Detail", [(math.cos(a) * .85, math.sin(a) * .85, 0) for a in [math.pi * (.55 + .9 * i / 8) for i in range(9)]], [1.1] * 9, .12, (0, 0, 1))
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6; e = V_((math.cos(a), math.sin(a), 0)); pipe(p, "Secondary", [c + e * 1.5 + V_((0, 0, .5)), c + e * 1.5 + V_((0, 0, 2.2)), c + e * 1.0 + V_((0, 0, 2.95)), c + e * .35 + V_((0, 0, 3.1))], .12, 6, 4)
    for z, r in ((1.55, 1.52), (2.55, 1.32)): pipe(p, "Secondary", [c + V_((math.cos(TAU * i / 28) * r, math.sin(TAU * i / 28) * r, z)) for i in range(29)], .1, 6, 1)
    spun(p, "Secondary", c + V_((0, 0, 2.95)), c + V_((0, 0, 3.45)), [(0, .55), (.6, .5), (1, .2)], 16)
    Bc = V_((0, 1.35, 4.35))
    def grow(q, start=None, at=None):
        for c_, bm in q.mesh.items():
            bm.verts.ensure_lookup_table()
            for v in (bm.verts[start.get(c_, 0):] if start else bm.verts):
                v.co = Bc + (v.co - Bc) * 1.2 if start else v.co * 1.2
    grow(p, _bk)
    for n_, q_, at_, _ in b.nodes:
        if n_ in ("glass", "turner"):
            grow(q_); at_.xyz = Bc + (at_ - Bc) * 1.2
    b.spots["beacon"] = [0, 1.35, Bc.z + 1.5 * 1.2]
    b.shine = dict(Primary=(.3, .4), Secondary=(.35, .45), Accent=(.88, .36), Detail=(.82, .52), Red=(.3, .38), Ivory=(.1, .45), Gold=(.85, .34), Foam=(.05, .65), Copper=(.9, .35), Hardware=(.6, .5))
    for s in (1, -1):  # packed slush caught above the cutting edge, most near the nose
        for i in range(15):
            x = .9 + 9.5 * rr.random() ** 1.7; v = .142 + .016 * rr.random(); k = (1 - x / 13) * rr.uniform(.6, 1.15)
            o = S(s * x, v, .32); p.boulder("Foam", o - V_((0, 0, .12)), (.9 * k, .36 * k, .27 * k))
    chips(p, 90, 3, "Primary", .9)


    return b
