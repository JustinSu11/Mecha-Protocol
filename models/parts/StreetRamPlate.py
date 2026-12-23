"""StreetRamPlate, "RoadGrader". Road Grader (street ram plate): a grader's curved moldboard on its big toothed turning ring, ripper teeth along both edges, hydraulic cylinders. The edges are ground hot. y forward, z up"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#3f9fd6", Secondary="#262c35", Accent="#8f98a3", Hardware="#141416", Detail="#9097a0", Gold="#f07a14", Ivory="#e8e4d8", Red="#c22a1c", Copper="#b0713f")
MESHES = {
    "Detail.HaloA": [("pinion", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def heat(point, _facing):
    """Ground edges and tooth points are hot, in uneven patches. The lamps are pale and the ring lamps amber."""
    if abs(point.z) > 2.9 and point.y > 1.0 and abs(point.x) < 11.6:
        k = 0.5 + 0.5 * noise.noise(point * 1.1)
        return (0.95, 0.07 + 0.22 * k * k, 0.0)
    if point.y > 2.0:
        return (0.95, 0.78, 0.5)
    return (0.5, 0.13, 0.01)


SHADES = {"Glow": heat}


def build():
    b = Remake("StreetRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    V_ = Vector; rr = random.Random(5)
    HZ = 4.0; YAW = .045
    def S(x, v, off=0.0):
        """A point on the face of the blade: x along it, v from the bottom (0) to the top (1)."""
        return V_((x, 2.25 - 1.75 * math.sin(math.pi * v) + YAW * x + off, -HZ + 2 * HZ * v))
    def N(x, v):
        du = S(x + .05, v) - S(x - .05, v); dv = S(x, v + .01) - S(x, v - .01); n = du.cross(dv).normalized(); return n if n.y > 0 else -n
    def on(x, v, off=0.0):
        n = N(x, v); up = (S(x, min(1, v + .02)) - S(x, max(0, v - .02))).normalized(); return face(S(x, v) + n * off, up.cross(n), up, n)
    def skin(ch, x0, x1, v0, v1, off0, off1, nv=14, q=None):
        """A piece that follows the face."""
        vs = [v0 + (v1 - v0) * j / nv for j in range(nv + 1)]
        (q or p).loft(ch, FLAT, [[tuple(S(x, v, off1)) for v in vs] + [tuple(S(x, v, off0)) for v in reversed(vs)] for x in (x0, (x0 + x1) / 2, x1)])
    def XF(y, x=0, z=0): return face((x, y, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    # ---- the moldboard: blue skin, a dark backbone behind, a lip of polished steel on both edges
    skin("Primary", -11.4, 11.4, .06, .94, -.5, 0, 24)
    for v in (.22, .5, .78):
        a, c = S(-11.3, v, -.95), S(11.3, v, -.95); pipe(p, "Secondary", [a, c], .55 if v == .5 else .42, 8, 1)
    for x in (-9.6, -5.8, -2.0, 2.0, 5.8, 9.6):
        rings = []
        for j in range(13):
            v = .08 + .84 * j / 12; a = S(x - .24, v, -.45); c = S(x + .24, v, -.45); d = .5 + .45 * math.sin(math.pi * v)
            rings.append([tuple(a), tuple(c), (c.x, c.y - d, c.z), (a.x, a.y - d, a.z)])
        p.loft("Hardware", FLAT, rings)
    for sg, v0, v1 in ((-1, 0, .13), (1, .87, 1.0)):
        skin("Secondary", -11.55, 11.55, v0, v1, -.55, .16, 4)
        for i in range(8):  # the cutting edge in bolted sections
            x0 = -11.4 + 2.85 * i + .06; x1 = x0 + 2.73; skin("Accent", x0, x1, v0 + (.0 if sg < 0 else .015), v1 - (.015 if sg < 0 else 0), .14, .4, 3)
            for k in (.22, .5, .78): p.bolt(on(x0 + 2.73 * k, (v0 + v1) / 2, .38), 0, 0, 0, .2)
    # the glowing ground edge itself, a strip along the top and the bottom
    e = b.node("edge")
    for sg, v in ((-1, 0.0), (1, 1.0)):
        for i in range(8):
            x0 = -11.4 + 2.85 * i + .12; x1 = x0 + 2.61; a, c = S(x0, v, .06), S(x1, v, .06); w = V_((0, 0, sg * .3))
            e.loft("Glow", FLAT, [[(q.x, q.y - .42, q.z - w.z * .2), (q.x, q.y + .42, q.z - w.z * .2), (q.x, q.y + .2, q.z + w.z), (q.x, q.y - .2, q.z + w.z)] for q in (a, c)])
    # ---- ripper teeth: a bolted pocket, a locking pin, a short straight tooth with a hot point
    tips = b.node("tips"); b.spots["tips"] = []
    def taper(q, ch, a, d, L, w0, h0, w1, h1):
        d = V_(d).normalized(); u = V_((1, 0, 0)); v = d.cross(u).normalized(); rings = []
        for t, w, h in ((0, w0, h0), (L, w1, h1)):
            c = V_(a) + d * t; rings.append([tuple(c + u * x * w + v * y * h) for x, y in ((-.5, -.3), (-.3, -.5), (.3, -.5), (.5, -.3), (.5, .3), (.3, .5), (-.3, .5), (-.5, .3))])
        q.loft(ch, FLAT, rings)
    for sg, v in ((-1, .05), (1, .95)):
        for i in range(6):
            x = -9.25 + 3.7 * i; root = S(x, v, .35); d = V_((0, .7, sg * .72)).normalized()
            taper(p, "Secondary", root - d * .6, d, 1.25, 1.75, 1.2, 1.45, 1.0)
            for s_ in (-1, 1):
                spun(p, "Detail", root + d * .2 + V_((s_ * .68, 0, 0)), root + d * .2 + V_((s_ * .98, 0, 0)), [(0, .3), (.7, .3), (1, .18)], 8)
                p.bolt(on(x + s_ * 1.22, v, .36), 0, 0, 0, .22)
            taper(p, "Detail", root + d * .62, d, .34, 1.52, 1.08, 1.46, 1.02); p.bolt(face(root + d * .1 + d.cross(V_(X)).normalized() * (.6 if d.cross(V_(X)).y > 0 else -.6), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, .28)
            taper(p, "Accent", root + d * .9, d, 1.15, 1.3, .8, .88, .42)
            taper(tips, "Glow", root + d * 2.03, d, .65, .88, .42, .5, .09)
            b.spots["tips"].append(list(root + d * 2.7))
    # ---- end bits: thick plates that close the blade, with warning stripes and a lamp each
    for s in (1, -1):
        pts = [S(s * 11.4, v, .55) for v in [j / 10 for j in range(11)]]
        p.loft("Secondary", FLAT, [[(s * x, q.y, q.z), (s * x, q.y - 1.9, q.z)] + [] for q in pts for x in ()] or [[(s * 11.35, q.y, q.z), (s * 12.05, q.y, q.z), (s * 12.05, q.y - 1.7, q.z), (s * 11.35, q.y - 1.7, q.z)] for q in pts])
        for v in (.08, .3, .7, .92):
            q = S(s * 11.4, v, -.35); spun(p, "Detail", (s * 12.0, q.y, q.z), (s * 12.35, q.y, q.z), [(0, .34), (.7, .34), (1, .22)], 6)
        # warning stripes on the outer face of the blade: orange slants
        for k, v0 in enumerate((.17, .50)):
            rings = []
            for j in range(11):
                x = 7.1 + 4.15 * j / 10; lo_ = v0 + .24 * j / 10; hi_ = lo_ + .16
                rings.append([tuple(S(s * x, lo_, .09)), tuple(S(s * x, hi_, .09)), tuple(S(s * x, hi_, -.03)), tuple(S(s * x, lo_, -.03))])
            p.loft("Gold", FLAT, rings)
            for x in (7.55, 10.8): p.bolt(on(s * x, v0 + .24 * (x - 7.1) / 4.15 + .08, .08), 0, 0, 0, .16)
        # a strap with bolts, a pressed wear rib, a lifting eye
        skin("Secondary", s * 6.15, s * 6.75, .13, .87, -.02, .2, 10)
        for v in (.2, .32, .44, .56, .68, .8): p.bolt(on(s * 6.45, v, .19), 0, 0, 0, .2)
        # work lamp in a hooded can on a stalk over the blade
        c = V_((s * 6.4, S(s * 6.4, .76).y + .35, 2.3)); p.slab("Hardware", on(s * 6.45, .75, .15), box(-.75, -.95, .75, .95, .3), .35, .08)
        spun(p, "Secondary", c - yv(.2), c + yv(.95), [(0, .5), (.35, .95), (.75, 1.08), (1, 1.02), (.99, .84), (.82, .8)], 24); spun(p, "Gold", c + yv(.8), c + yv(1.05), ring(.82, 1.12, .25, .05), 24); boltring(p, c + yv(1.02), (1, 0, 0), (0, 0, 1), .97, 6, .1)
        lm = b.node("lamp" + ("R" if s > 0 else "L"), tuple(c + yv(.72))); spun(lm, "Glow", (0, 0, 0), (0, .2, 0), [(0, .82), (.5, .6), (1, .1)], 20)
        for dz in (-.3, .3): pipe(p, "Secondary", [c + V_((-.98, 1.05, dz)), c + V_((0, 1.3, dz)), c + V_((.98, 1.05, dz))], .08, 5, 3)
    # ---- the middle of the face: the pivot boss with its bolted flange
    cm = S(0, .5, 0)
    spun(p, "Secondary", cm - yv(.1), cm + yv(.6), [(0, 2.45), (.6, 2.45), (1, 2.25)], 40); spun(p, "Gold", cm + yv(.45), cm + yv(.82), ring(1.65, 2.15, .37, .08), 40); boltring(p, cm + yv(.6), (1, 0, 0), (0, 0, 1), 1.35, 10, .2); boltring(p, cm + yv(.6), (1, 0, 0), (0, 0, 1), 2.32, 16, .12)
    spun(p, "Accent", cm + yv(.5), cm + yv(1.35), [(0, 1.0), (.35, 1.0), (.4, .8), (.8, .75), (1, .45)], 24); spun(p, "Hardware", cm + yv(1.25), cm + yv(1.55), [(0, .42), (.8, .4), (1, .25)], 6)
    # plates and marks on the face
    label(p, on(-3.9, .62, .02), 2.0, 1.35, "Ivory", 4, 3); label(p, on(3.8, .33, .02), 1.6, 1.1, "Gold", 3, 8)
    stripes(p, on(3.9, .7, .05), 2.8, .95, 4, "Gold", "Hardware"); stripes(p, on(-3.9, .28, .05), 2.8, .95, 4, "Gold", "Hardware")
    p.patch("Accent", on(-4.3, .45, .02), 0, 0, 1.5, 1.0, .25, welded=True); p.patch("Secondary", on(4.5, .52, .02), 0, 0, 1.1, 1.4, -.15)
    for x, v, L, t in ((-2.9, .42, 1.3, 1.0), (-3.3, .5, .9, 1.0), (2.9, .55, 1.4, 1.1), (5.0, .22, .9, .4), (-5.2, .72, 1.0, .9)):
        p.slab("Accent", on(x, v, .02) @ Matrix.Rotation(t, 4, "Z"), [(-L / 2, 0), (0, -.07), (L / 2, .02), (0, .09)], .05, .01)
    for v in (.185, .815):
        skin("Secondary", -6.1, 6.1, v - .028, v + .028, -.02, .17, 3)
        for i in range(12): p.bolt(on(-5.6 + 1.02 * i, v, .16), 0, 0, 0, .18)
    for s in (1, -1):
        pipe(p, "Secondary", [S(s * x, v_, .2) for x, v_ in ((1.9, .6), (3.0, .59), (4.2, .66), (5.4, .76))], .12, 8, 5)
        for x, v_ in ((1.9, .62), (5.4, .76)): p.bolt(on(s * x, v_, .2), 0, 0, 0, .26)
    # ---- the turning ring: a big toothed circle behind the blade, its top and bottom show past the edges
    _rk = {c_: len(bm.verts) for c_, bm in p.mesh.items()}
    RY = -1.9
    def circ(q, ch, r0, r1, y0, y1, n=72, c=.12): tube(q, ch, [(y0, r0 + c), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0 + c), (y1 - c, r0), (y0 + c, r0)], n)
    circ(p, "Secondary", 5.35, 7.15, -2.55, -1.35, 72)
    for i in range(52):
        a = TAU * i / 52; er = V_((math.cos(a), 0, math.sin(a))); et = V_((-math.sin(a), 0, math.cos(a))); f = face(er * 7.0 + yv(-2.45), et, er, yv(1))
        p.slab("Detail", f, [(-.3, 0), (.3, 0), (.19, .75), (-.19, .75)] if (f.to_3x3() @ V_(Y)).dot(er) > 0 else [(-.19, -.75), (.19, -.75), (.3, 0), (-.3, 0)], 1.0, .1)
    for i in range(12):
        a0 = TAU * i / 12 + .03; a1 = TAU * (i + 1) / 12 - .03
        for ch, r0, r1, y0, y1 in (("Primary", 5.6, 6.9, -1.4, -1.0),):
            rings = []
            for j in range(7):
                a = a0 + (a1 - a0) * j / 6; er = V_((math.cos(a), 0, math.sin(a)))
                rings.append([tuple(er * r0 + yv(y0)), tuple(er * r1 + yv(y0)), tuple(er * (r1 - .12) + yv(y1)), tuple(er * (r0 + .12) + yv(y1))])
            p.loft(ch, FLAT, rings)
        for a in (a0 + .06, a1 - .06): p.bolt(XF(-1.02), math.cos(a) * 6.25, math.sin(a) * 6.25, 0, .24)
        am = (a0 + a1) / 2
        for r_, ch in ((6.25, "Hardware"),):
            er = V_((math.cos(am), 0, math.sin(am))); et = V_((-math.sin(am), 0, math.cos(am))); f = face(er * 6.25 + yv(-1.04), et, er, yv(1)); pass
    lamps = b.node("ringlamps")
    for i in range(24):
        a = TAU * (i + .5) / 24
        if i % 2: a0, a1 = a - .075, a + .075
        else: a0, a1 = a - .075, a + .075
        a0, a1 = a - .085, a + .085
        rings = []
        for j in range(4):
            t = a0 + (a1 - a0) * j / 3; er = V_((math.cos(t), 0, math.sin(t))); rings.append([tuple(er * 5.92 + yv(-1.05)), tuple(er * 6.62 + yv(-1.05)), tuple(er * 6.5 + yv(-.45)), tuple(er * 6.04 + yv(-.45))])
        lamps.loft("Glow", FLAT, rings)
    circ(p, "Detail", 7.0, 7.2, -1.5, -1.15, 72, .05); circ(p, "Hardware", 5.1, 5.5, -2.7, -1.2, 56)
    def widen(q, start, k):
        for c_, bm in q.mesh.items():
            bm.verts.ensure_lookup_table()
            for v in bm.verts[start.get(c_, 0):]: v.co.x *= k; v.co.z *= k
    widen(p, _rk, 1.09); widen(lamps, {}, 1.09)
    # the drive on top of the ring and the hoses to it
    c = V_((-2.6, 0, 6.6)); spun(p, "Secondary", c + yv(-1.3), c + yv(.3), [(0, 1.15), (.7, 1.25), (1, 1.0)], 20); spun(p, "Gold", c + yv(.2), c + yv(.8), [(0, .85), (.7, .8), (1, .5)], 16); spun(p, "Detail", c + yv(.7), c + yv(1.05), [(0, .35), (1, .25)], 6); boltring(p, c + yv(.3), (1, 0, 0), (0, 0, 1), .98, 6, .14)
    braid(p, [(-3.4, -.6, 6.9), (-4.8, -1.2, 7.4), (-6.0, -2.6, 6.2), (-5.4, -3.4, 4.2)], .24, "Gold"); braid(p, [(-1.8, -.6, 6.9), (-.6, -1.6, 7.6), (1.2, -2.8, 7.0), (1.8, -3.4, 4.8)], .24, "Gold")
    pn = b.node("pinion", (-2.6, 1.0, 6.6))
    spun(pn, "Detail", (0, -.22, 0), (0, .22, 0), [(0, 1.0), (.2, 1.12), (.8, 1.12), (1, 1.0)], 28)
    for i in range(12):
        a = TAU * i / 12; er = V_((math.cos(a), 0, math.sin(a))); et = V_((-math.sin(a), 0, math.cos(a)))
        pn.loft("Detail", FLAT, [[tuple(er * r_ + et * w_ + yv(y_)) for r_, w_ in ((1.05, -.24), (1.5, -.13), (1.5, .13), (1.05, .24))] for y_ in (-.2, .2)])
    spun(pn, "Gold", (0, .2, 0), (0, .42, 0), [(0, .72), (.6, .7), (1, .55)], 20); spun(pn, "Secondary", (0, .4, 0), (0, .66, 0), [(0, .3), (1, .22)], 6); boltring(pn, V_((0, .42, 0)), (1, 0, 0), (0, 0, 1), .5, 5, .1)
    # swing lock and grease block on the top, plates on the bottom of the ring
    p.slab("Red", XF(-1.05, 2.4, 6.3), box(-.9, -.55, .9, .55, .25), .7, .14); [p.bolt(XF(-.35), 2.4 + x, 6.3, 0, .2) for x in (-.5, .5)]
    for x in (-2.4, 0, 2.4): p.slab("Gold", XF(-1.0, x, -6.7), box(-.7, -.45, .7, .45, .2), .45, .1); p.bolt(XF(-.55), x, -6.7, 0, .24)
    # ---- hydraulics: lift cylinders over the top, angle cylinders under the bottom, all pinned in clevises
    def pin(at, r=.5, w=.8):
        at = V_(at); spun(p, "Accent", at - V_((w, 0, 0)), at + V_((w, 0, 0)), [(0, r * .7), (.1, r), (.9, r), (1, r * .7)], 14); spun(p, "Detail", at - V_((w + .2, 0, 0)), at + V_((w + .2, 0, 0)), [(0, r * .35), (1, r * .35)], 6)
        for s in (-1, 1): p.slab("Secondary", face(at + V_((s * w * .6, 0, 0)), (0, 1, 0), (0, 0, 1), (1, 0, 0)), box(-.6, -.6, .6, .6, .3), .2, .05)
    for s in (1, -1):
        a = V_((s * 9.2, -3.2, 7.0)); c = V_((s * 9.2, S(9.2 * s, .86).y - 1.5, 3.3)); p.piston(a, c, .72, .45); pin(a); pin(c)
        p.slab("Hardware", XF(c.y - .2, c.x, c.z), box(-.5, -.5, .5, .5, .1), 1.3, .08); pipe(p, "Hardware", [a, (s * 9.2, -3.6, 4.6)], .5, 8, 1)
        a = V_((s * 3.4, -3.2, -6.6)); c = V_((s * 9.4, S(9.4 * s, .14).y - 1.5, -3.2)); p.piston(a, c, .68, .45); pin(a); pin(c)
        p.slab("Hardware", XF(c.y - .2, c.x, c.z), box(-.5, -.5, .5, .5, .1), 1.3, .08)
        braid(p, [(s * 8.4, -3.3, 6.4), (s * 7.0, -3.6, 5.4), (s * 7.6, -3.4, 3.0), (s * 6.0, -3.5, 1.0)], .22, "Gold")
        braid(p, [(s * 4.2, -3.3, -6.0), (s * 6.6, -3.6, -4.8), (s * 7.2, -3.6, -2.0), (s * 5.6, -3.5, -.8)], .22, "Gold")
    # ---- the drawbar and the mount on the mech
    for z0 in (-4.6, 4.6):
        for s in (1, -1): pipe(p, "Primary", [(s * 9.0, -3.4, z0 * .75), (s * 2.0, -2.4, z0 * .55)], .62, 4, 1); pipe(p, "Primary", [(s * 4.6, -3.2, z0), (s * 1.2, -2.0, z0 * .4)], .5, 4, 1)
    p.slab("Secondary", XF(-4.0), box(-7.0, -4.2, 7.0, 4.2, 1.4), .8, .2)
    p.slab("Primary", face((0, -4.0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-5.4, -3.0, 5.4, 3.0, 1.0), .15, .05)
    bk = face((0, -4.15, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); p.vent(face((0, -4.16, .8), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 5.6, 2.6, 5, "Secondary"); stripes(p, face((0, -4.18, -1.8), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 6.4, 1.2, 7, "Gold", "Hardware")
    for x in (-6.2, -4.6, 4.6, 6.2):
        for z in (-3.4, 0, 3.4): p.bolt(bk, x, z, -.1 if abs(x) > 5 else .02, .32)
    spun(p, "Accent", (0, -3.3, 0), (0, -.3, 0), [(0, 2.0), (.25, 2.0), (.3, 1.4), (1, 1.4)], 24)
    for x in (-7.8, 7.8): spun(p, "Hardware", (x, -4.0, 0), (x, -.8, 0), [(0, 1.1), (.2, .7), (1, .7)], 14)
    for x in (-9.0, 9.0):
        p.slab("Secondary", XF(-3.9, x), box(-.8, -4.4, .8, 4.4, .35), .7, .12)
        for z in (-3.6, 3.6): p.bolt(XF(-3.2), x, z, 0, .3)
    b.shine = dict(Primary=(.25, .55), Secondary=(.45, .42), Accent=(.8, .55), Detail=(.9, .3), Gold=(.35, .38), Ivory=(.1, .45), Red=(.35, .35), Copper=(.9, .35), Hardware=(.6, .5))
    chips(p, 40, 3, "Primary", .7)


    return b
