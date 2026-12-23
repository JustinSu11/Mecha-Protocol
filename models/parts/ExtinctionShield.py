"""ExtinctionShield, "AmberShell". Amber Shell (Fossil, 10). A turtle's carapace in loose scutes around a ball of amber with an ammonite in it. Spine of bone below and behind. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#5a2a10", Secondary="#c9b080", Accent="#8a5a26", Hardware="#161519", Detail="#a8a49c", Ivory="#e8d4a0", Gold="#c98a2c")
ALL = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The scutes of the back rise and sink, and the toothed rim turns slowly round the amber.
ALL = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The scutes of the back rise and sink, and the toothed rim turns slowly round the amber.
MESHES = {
    "Primary.Slide": [("apex", ALL), ("costal*", ALL), ("knob*", ALL)],
    "Primary.HaloA": [("rim*", ALL)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam", "Ivory", "Detail", "Rock"))],
    "Hardware": [("*", ("Hardware", "Void", "Accent", "Gold", "Copper", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc060"


def amber(point, _facing):
    """The ball of amber with the ammonite in it, painted where the gaps between the scutes are: a coil of pale chambers with
    dark seams. Roblox draws neon with a lot of contrast, so the amber around it is painted much darker than it looks."""
    out = Vector((math.cos(math.radians(53)), math.sin(math.radians(53)), 0))
    deep = point.dot(out)
    u = point.dot(Vector((-out.y, out.x, 0))) * (1 if deep > 0 else -1)
    r = math.hypot(u, point.z)
    cloud = 0.5 + 0.5 * noise.noise(point * 1.1 + noise.noise_vector(point * 0.7))
    if abs(deep) > 1.0 and r < 3.0:
        if r < 0.45:
            return (1.0, 1.0, 1.0)
        turn = (math.atan2(point.z, u) / math.tau - r / 0.95) % 1
        if turn < 0.34 or r > 2.75:
            return (0.09, 0.05, 0.05)
        if 0.5 + 0.5 * math.sin(math.atan2(point.z, u) * 15 + r * 4) > 0.8:
            return (0.3, 0.25, 0.2)
        warm = max(0, 1 - r / 3)
        return (0.75 + 0.25 * warm, 0.6 + 0.4 * warm, 0.3 + 0.6 * warm)
    k = 0.6 * cloud + 0.4 * (0.5 + 0.5 * noise.noise(point * 2.8))
    return (0.14 + 0.28 * k * k, 0.09 + 0.2 * k * k, 0.12)


SHADES = {"Glow": amber}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12000


def build():
    b = Remake("ExtinctionShield", (14, 14, 14), PAINTS, MESHES); p = b.main; p.bevel = 0; rr = random.Random(10)
    D = math.radians; AZ = lambda a, el=0.0: Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
    def basis(n):
        u = Vector(Z).cross(n); u = Vector(X) if u.length < .01 else u.normalized(); return u, n.cross(u)
    def sub(poly, k=4): return [tuple(Vector(poly[i]).lerp(Vector(poly[(i + 1) % len(poly)]), j / k)) for i in range(len(poly)) for j in range(k)]
    def patch(q, ch, n, poly, R, rings, k=3, rot=None):
        """A plate that lies on a ball: poly in studs on the plane that touches it, rings of (share of the outline, radius)."""
        u, w = basis(n) if rot is None else rot; o = sub(poly, k); c = sum((Vector(x) for x in o), Vector((0, 0))) / len(o)
        q.loft(ch, FLAT, [[tuple((n * R + u * (c.x + (x - c.x) * s) + w * (c.y + (y - c.y) * s)).normalized() * r) for x, y in o] for s, r in rings])
    def scute(q, n, poly, R, th=.55):
        """A horn plate over a bone plate, with the growth rings of a turtle's scute and a bolt at its corners."""
        patch(q, "Hardware", n, [(x * 1.19, y * 1.17) for x, y in poly], R - .42, [(.96, R - .46), (1, R - .34), (1, R - .2), (.9, R - .14)])
        patch(q, "Secondary", n, [(x * 1.14, y * 1.12) for x, y in poly], R - .3, [(.96, R - .34), (1, R - .2), (1, R + .06), (.9, R + .12)])
        t = R + th; patch(q, "Primary", n, poly, R, [(.97, R), (1, R + .12), (1, t - .14), (.95, t), (.80, t), (.77, t - .16), (.74, t + .1), (.56, t + .12), (.53, t - .04), (.50, t + .2), (.31, t + .24), (.28, t + .1), (.25, t + .34), (.08, t + .4)])
        u, w = basis(n)
        for x, y in poly:
            d = (n * R + u * x * .87 + w * y * .87).normalized(); a, c_ = basis(d); spun(q, "Hardware", d * (t - .08), d * (t + .12), [(0, .24), (.7, .22), (1, .12)], 8); spun(q, "Detail", d * (t + .1), d * (t + .22), [(0, .12), (1, .07)], 6)
        # keel: the ridge that runs down an old turtle's back
        pipe(q, "Accent", [(n * R + w * y).normalized() * (t + h) for y, h in ((-1.7, .12), (-.9, .42), (0, .55), (.9, .42), (1.7, .12))], lambda s: .1 + .17 * math.sin(s * math.pi), 7, 3)
    def strap(q, n, t, up, half):
        """A black iron band over a scute with a hooked claw at both ends."""
        u, w = basis(n); ax = w if up else u
        pts = [(n * t + ax * y).normalized() * (t + .42 - .1 * (abs(y) / half) ** 4) for y in [half * (i / 6 - 1) for i in range(13)]]
        cross = n.cross(ax).normalized()
        q.bent("Hardware", pts, [.55] * 13, .26, cross, .07)
        for i in (1, 4, 8, 11): d = pts[i].normalized(); spun(q, "Detail", d * (t + .5), d * (t + .66), [(0, .14), (1, .08)], 6)
        for e, i in ((pts[0], 1), (pts[-1], -2)): q.horn("Hardware", [e, e + (e - pts[i]).normalized() * .45 - e.normalized() * .25, e + (e - pts[i]).normalized() * .35 - e.normalized() * 1.0], [.3, .26, .07], 6, .8)
    # the apex scute and four great costal scutes, each its own piece that floats
    b.spots["plates"] = []
    def plate(name, n): q = b.node(name, (0, 0, 0), None, .05); b.spots["plates"].append([name, list(n)]); return q
    q = plate("apex", Vector(Z)); scute(q, Vector(Z), [(math.cos(TAU * i / 6 + D(8)) * 2.55, math.sin(TAU * i / 6 + D(8)) * 2.55) for i in range(6)], 5.6, .5); strap(q, Vector(Z), 5.95, False, 2.6); strap(q, Vector(Z), 5.97, True, 2.6)
    for k in range(4):
        a = D(8 + 90 * k); n = AZ(a, D(20)); q = plate(f"costal{k}", n); scute(q, n, [(-1.55, -2.35), (1.55, -2.35), (2.35, -.5), (1.6, 2.5), (-1.6, 2.5), (-2.35, -.5)], 5.6, .6); strap(q, n, 6.05, False, 2.55)
        # small vertebral plate between a costal and the apex
        n2 = AZ(a + D(45), D(52)); q2 = plate(f"knob{k}", n2); patch(q2, "Primary", n2, [(-.95, -.2), (0, -1.15), (.95, -.2), (.6, .9), (-.6, .9)], 5.5, [(.97, 5.5), (1, 5.65), (1, 5.95), (.9, 6.05), (.6, 6.05), (.55, 5.95), (.5, 6.2), (.2, 6.35)], 3)
    # twenty marginal scutes make the toothed rim; bone underneath, horn on top, a tooth that points down and out
    for i in range(12):
        a = D(8) + TAU * i / 12; n = AZ(a, D(-25)); q = plate(f"rim{i}", n)
        poly = [(-1.15, -.3), (-.45, -.7), (.35, -1.9), (.7, -.8), (1.22, -.55), (1.05, .65), (0, 1.0), (-1.05, .65)]
        patch(q, "Hardware", n, [(x * 1.1, y * 1.14 - .1) for x, y in poly], 5.7, [(.93, 5.65), (1, 5.8), (1, 6.1), (.9, 6.15)], 2)
        patch(q, "Primary", n, poly, 6.05, [(.97, 6.05), (1, 6.15), (1, 6.43), (.92, 6.55), (.66, 6.57), (.62, 6.45), (.56, 6.67), (.2, 6.77)], 2)
        u, w = basis(n); q.horn("Ivory", [(n * 6.2 + w * y + u * x).normalized() * r for x, y, r in ((0, -.45, 6.5), (.22, -1.2, 6.55), (.38, -2.1, 6.3))], [.36, .28, .04], 6, .7, u)
        d = (n * 6.05 + w * .4).normalized(); spun(q, "Hardware", d * 6.45, d * 6.83, [(0, .26), (.6, .24), (1, .1)], 8); spun(q, "Gold", d * 6.65, d * 6.9, [(0, .12), (1, .08)], 6)
    # the ammonite: a coil of chambers with ribs, seen from the front and from the back
    AN = AZ(D(53)); AT = Vector(Z).cross(AN).normalized(); am = b.node("amm", (0, 0, 0), None, .0); TURNS = 2.6; Rm = 2.55; kk = .30
    def sp(s): # s 0..1 from the middle to the mouth
        th = (s - 1) * TAU * TURNS; r = Rm * math.exp(kk * th * .55) ; ang = th + D(-65); return AT * (math.cos(ang) * r) + Vector(Z) * (math.sin(ang) * r), r
    pts = [sp(i / 260)[0] for i in range(261)]
    pipe(am, "Ivory", pts, lambda s: max(.1, sp(s)[1] * .34) * (1 + .17 * max(0, math.sin((s - 1) * TAU * TURNS * 17)) ** .5), 14, 1)
    pipe(am, "Gold", pts, lambda s: max(.05, sp(s)[1] * .09), 6, 1) if False else None
    for off in (1, -1): # the keel of the coil and the dark seam between the whorls, on both faces
        pipe(am, "Gold", [sp(i / 200)[0] + AN * off * max(.1, sp(i / 200)[1] * .36) for i in range(201)], lambda s: .025 + .07 * s, 6, 1)
    e0, r0 = sp(1.0); spun(am, "Gold", e0 - (e0 - sp(.985)[0]).normalized() * .05, e0 + (e0 - sp(.985)[0]).normalized() * .22, [(0, r0 * .42), (.6, r0 * .44), (1, r0 * .34)], 16)
    # the amber ball and its inside, drawn by the effect
    for nm, r in (("skin", 4.0),):
        q = b.node(nm, (0, 0, 0), None, .0); bmesh.ops.create_icosphere(q.mesh["Glow"], subdivisions=5, radius=r)
    b.nodes = [n for n in b.nodes if n[0] != "amm"]  # the ammonite is painted on the amber
    # the mount: a black foot with bolts, and vertebrae stacked into the neck
    spun(p, "Hardware", (0, 0, -7), (0, 0, -6.3), [(0, 4.5), (.6, 4.7), (1, 4.3)], 8); spun(p, "Accent", (0, 0, -6.4), (0, 0, -6.1), [(0, 3.5), (.5, 3.6), (1, 3.35)], 40)
    for i in range(16): p.bolt(frame((*(AZ(TAU * i / 16 + D(8)).xy * 3.95), -6.3), X, Y), 0, 0, 0, .22)
    for i in range(24):
        a = TAU * i / 24; d = AZ(a); p.slab("Hardware", face(d * 2.75 + Vector((0, 0, -6.1)), Vector((-d.y, d.x, 0)), d, Vector(Z)), box(-.2, -.6, .2, .6, .08), .22, .04)
    for i in range(12):
        d = AZ(TAU * i / 12 + D(23)); p.horn("Secondary", [d * 4.45 + Vector((0, 0, -6.6)), d * 5.0 + Vector((0, 0, -6.2)), d * 4.75 + Vector((0, 0, -5.55))], [.36, .28, .06], 6, .6)
    def vertebra(q, at, out, along_, r):
        """One bone of a spine: a waisted drum, a spine that points out, two wings and a dark disc."""
        at, out, al = Vector(at), Vector(out).normalized(), Vector(along_).normalized(); side = al.cross(out).normalized()
        spun(q, "Secondary", at - al * r * .5, at + al * r * .5, [(0, r * .8), (.12, r), (.3, r * .74), (.7, r * .74), (.88, r), (1, r * .8)], 18)
        spun(q, "Hardware", at + al * r * .48, at + al * r * .72, [(0, r * .66), (1, r * .66)], 14)
        q.horn("Secondary", [at + out * r * .6, at + out * r * 1.35 - al * r * .15, at + out * r * 1.85 - al * r * .5], [r * .36, r * .26, r * .14], 6, .5, al)
        for s in (1, -1): q.horn("Secondary", [at + side * s * r * .6, at + side * s * r * 1.3 + out * r * .2, at + side * s * r * 1.65 + out * r * .1 - al * r * .2], [r * .3, r * .2, r * .13], 6, .6, al)
    for i in range(3): vertebra(p, (0, 0, -5.75 + i * .66), AZ(D(233)), Z, 1.45 - i * .08)
    # the backbone climbs behind the ball to the apex
    back = D(233); R_s = 4.55
    for i in range(11):
        el = D(-58 + i * 13.2); d = AZ(back, el); tg = Vector((-math.cos(back) * math.sin(el), -math.sin(back) * math.sin(el), math.cos(el))); vertebra(p, d * R_s, d, tg, .66 - abs(i - 4) * .025)
    pipe(p, "Gold", [AZ(back, D(a)) * 4.25 for a in range(-60, 86, 12)], .17, 8, 2)
    # ribs that hug the amber, flat bone with a horn cap; two beside the spine
    def rib(a, top, r=4.3, w=.42, twist=0.0):
        pts = [AZ(a + D(twist) * k, D(-55 + (top + 55) * k)) * (r + .08 * math.sin(k * 3.1)) for k in [i / 8 for i in range(9)]]
        p.horn("Secondary", pts, [w, w * 1.05, w * .8, w * .34], 8, .55); 
        for k in (2, 5): d = pts[k].normalized(); spun(p, "Hardware", d * (r - .2), d * (r + .42), [(0, .34), (.7, .34), (1, .2)], 8); spun(p, "Gold", d * (r + .4), d * (r + .52), [(0, .15), (1, .1)], 6)
        e = pts[-1]; spun(p, "Gold", e - (e - pts[-2]).normalized() * .4, e + (e - pts[-2]).normalized() * .3, [(0, w * .55), (.5, w * .6), (1, w * .2)], 10)
    for k in range(4): rib(D(8 + 90 * k), 62)
    for s in (1, -1): rib(back + D(24 * s), 20, 4.35, .3, 10 * s); rib(D(53 + 40 * s), -8, 4.25, .34, -6 * s)
    # the iron ring under the ball, its claws, and four emitters that hold the scutes up
    def zt(q, ch, prof, n=56): q.loft(ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)
    zt(p, "Hardware", [(-4.35, 2.2), (-4.35, 3.35), (-4.1, 3.6), (-3.55, 3.6), (-3.3, 3.35), (-3.3, 2.2)]); zt(p, "Accent", [(-3.95, 3.55), (-3.95, 3.74), (-3.7, 3.74), (-3.7, 3.55)])
    for i in range(12):
        a = D(8) + TAU * i / 12; d = AZ(a); p.slab("Detail", face(d * 3.6 + Vector((0, 0, -3.83)), Vector((-d.y, d.x, 0)), Vector(Z), d), box(-.42, -.2, .42, .2, .08), .2, .04)
        p.horn("Hardware", [AZ(a, D(-60)) * 4.3, AZ(a, D(-46)) * 4.6, AZ(a, D(-31)) * 4.45, AZ(a, D(-22)) * 4.1], [.34, .34, .24, .08], 6, .55)
    b.spots["emit"] = []
    for k in range(4):
        a = D(8 + 90 * k); d = AZ(a); top = d * 5.0 + Vector((0, 0, -3.2)); p.horn("Hardware", [d * 3.3 + Vector((0, 0, -4.2)), d * 4.6 + Vector((0, 0, -4.15)), top], [.55, .48, .4], 8, .8)
        n = AZ(a, D(2)); spun(p, "Accent", top - n * .1, top + n * .55, [(0, .62), (.5, .68), (.8, .5), (.95, .44)], 14); lm = b.node(f"lens{k}", (0, 0, 0), None, 0); spun(lm, "Glow", top + n * .5, top + n * .75, [(0, .34), (.6, .26), (1, .06)], 12)
        b.spots["emit"].append(list(top + n * .7))
        boltring(p, d * 4.55 + Vector((0, 0, -3.7)), Vector((-d.y, d.x, 0)), d, .34, 4, .13)
        p.hose([d * 2.6 + Vector((0, 0, -6.0)), AZ(a + D(14)) * 4.4 + Vector((0, 0, -5.6)), AZ(a + D(8)) * 4.7 + Vector((0, 0, -4.3)), top - n * .2], .22, "Hardware")
        for f_ in (d * 2.6 + Vector((0, 0, -6.0)), top - n * .45): spun(p, "Gold", f_ - Vector((0, 0, .14)), f_ + Vector((0, 0, .18)), [(0, .34), (.5, .38), (1, .3)], 10)
    # the plastron: bone plates under the ball, between the neck and the rim
    for k in range(8):
        a = D(30.5 + 45 * k); n = AZ(a, D(-47)); patch(p, "Secondary", n, [(-1.1, -.9), (1.1, -.9), (1.45, .5), (.6, 1.2), (-.6, 1.2), (-1.45, .5)], 5.35, [(.95, 5.3), (1, 5.45), (1, 5.65), (.9, 5.75), (.7, 5.75), (.66, 5.66), (.6, 5.82), (.2, 5.9)], 3)
        d = n; spun(p, "Hardware", d * 4.0, d * 5.4, [(0, .3), (.8, .24), (1, .34)], 8); spun(p, "Hardware", d * 5.72, d * 6.02, [(0, .3), (.7, .28), (1, .16)], 8)
    b.shine = dict(Primary=(.35, .28), Secondary=(.1, .55), Accent=(.75, .34), Hardware=(.6, .4), Detail=(.85, .3), Ivory=(.15, .42), Gold=(.9, .26))


    return b
