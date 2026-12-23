"""ColossusBlink, "SevenLeagueBoot". Colossus blink, "Seven-League Boot", Glacier. A giant's brown leather boot with a black iron toe cap, heel and sole, a great silver buckle and a lit spur, carried in ice tongs. A thin shell of blue ice holds the sole and heel. The toe points +y"""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(Primary="#96501c", Secondary="#20232b", Accent="#cdd4dc", Hardware="#14181f", Detail="#e2e8ee", Rock="#4c240e", Foam="#1c66c8", Ivory="#8cc4f2", Gold="#d9a648")
MESHES = {
    # chips of ice circle the foot of the boot
    "Detail.HaloA": [("floe*", None)],
    "Detail": [("ice", None), ("lumps", None), ("growth", None), ("*", ("Ivory", "Foam"))],
    "Primary": [("*", ("Primary", "Rock"))],
    "Secondary": [("*", ("Secondary", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff9a38"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def ice(point, facing):
    """Crystals that look like ice: deep blue low down, pale at the points, each facet a little different. The stones are bright."""
    if abs(point.x) < 3.2 and point.z > -4.2:
        return 1.0
    k = 0.5 + 0.5 * noise.noise(facing * 1.9 + point * 0.2)
    k = min(1.0, max(0.0, (k - 0.3) * 1.5 + (point.z + 5.5) * 0.13))
    return (0.02 + 0.3 * k * k, 0.14 + 0.5 * k, 0.45 + 0.5 * k)


SHADES = {"Glow": ice}


def build():
    b = Remake("ColossusBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V3 = Vector; d = random.Random(11)
    def sweep(q, ch, pts, side, w, h, c=.12):
        P = [V3(x) for x in pts]; side = V3(side); rings = []; m = len(P) - 1
        for i, a in enumerate(P):
            t = (P[min(i + 1, m)] - P[max(i - 1, 0)]).normalized(); s = (side - t * side.dot(t)).normalized(); n = t.cross(s); ww, hh = (w(i / m) if callable(w) else w), (h(i / m) if callable(h) else h); cc = min(c, ww * .45, hh * .45)
            rings.append([tuple(a + s * u + n * v) for u, v in ((-ww + cc, -hh), (ww - cc, -hh), (ww, -hh + cc), (ww, hh - cc), (ww - cc, hh), (-ww + cc, hh), (-ww, hh - cc), (-ww, -hh + cc))])
        q.loft(ch, FLAT, rings)
    def out(at, n, up=(0, 0, 1)):
        """A plane at a point that looks along n."""
        n = V3(n).normalized(); up = V3(up); up = (up - n * up.dot(n)); up = up.normalized() if up.length > .01 else V3(Y); return frame(at, up.cross(n), up)
    ROT = math.radians(-65); RZ = Matrix.Rotation(ROT, 4, "Z"); n0 = {ch: len(m.verts) for ch, m in p.mesh.items()}  # the boot is turned so its side faces the front
    # ---- the sole: an iron-shod welt, a leather midsole and a tread, drawn from above
    def foot(k=1.0, dy=0): return [(x * k, y + dy) for x, y in ((-1.5, -3.55), (-.7, -3.95), (.7, -3.95), (1.5, -3.55), (2.0, -2.2), (1.75, -.3), (2.3, 1.9), (2.35, 3.6), (1.75, 4.75), (.7, 5.35), (-.7, 5.35), (-1.75, 4.75), (-2.35, 3.6), (-2.3, 1.9), (-1.75, -.3), (-2.0, -2.2))]
    p.slab("Hardware", frame((0, 0, -4.75), X, Y), foot(1.14), .42, .1); p.slab("Rock", frame((0, 0, -4.38), X, Y), foot(1.05), .3, .08); p.slab("Accent", frame((0, 0, -4.12), X, Y), foot(1.1), .16, .04)
    for i, (x, y) in enumerate(foot(1.1)): p.bolt(out((x * 1.02, y, -4.55), (x, (y - .7) * .45, 0)), 0, 0, -.06, .2)
    P = foot(1.1)
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        for u in (.3, .7): x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; p.rivet(frame((x * .99, y, -3.97), X, Y), 0, 0, 0, .11)
    # heel: a block and a horseshoe; tread cleats under toe and heel
    p.slab("Rock", frame((0, 0, -5.5), X, Y), [(-1.6, -3.5), (-.7, -3.9), (.7, -3.9), (1.6, -3.5), (1.9, -2.1), (1.75, -1.3), (-1.75, -1.3), (-1.9, -2.1)], .75, .12)
    sweep(p, "Hardware", [(1.95, -1.4, -5.45), (2.05, -2.5, -5.45), (1.7, -3.55, -5.45), (.8, -4.05, -5.45), (-.8, -4.05, -5.45), (-1.7, -3.55, -5.45), (-2.05, -2.5, -5.45), (-1.95, -1.4, -5.45)], Z, .25, .22, .06)
    for x, y in ((1.95, -1.7), (2.0, -2.8), (1.3, -3.9), (0, -4.2), (-1.3, -3.9), (-2.0, -2.8), (-1.95, -1.7)): p.bolt(out((x, y, -5.45), (x, y + 2.3, 0)), 0, 0, .18, .16)
    p.slab("Hardware", frame((0, 0, -5.45), X, Y), [(-2.0, 1.2), (2.0, 1.2), (2.2, 3.6), (1.2, 4.9), (-1.2, 4.9), (-2.2, 3.6)], .72, .14)
    for x in (-2.0, 2.0):
        for y in (1.7, 2.6, 3.5): spun(p, "Accent", (x, y, -5.1), (x * 1.22, y, -5.1), [(0, .3), (.6, .26), (1, .1)], 6)
    # ---- the leather: the foot and the shaft, lofted
    def sec(y, w, top, base=-4.0, n=22):
        return [(w * math.cos(TAU * i / n), y, base + (top - base) * max(0, math.sin(TAU * i / n)) ** .65 if math.sin(TAU * i / n) > 0 else base + .12 * math.sin(TAU * i / n)) for i in range(n)]
    p.loft("Primary", FLAT, [sec(y, w, t) for y, w, t in ((-3.5, 1.3, -1.6), (-2.9, 1.85, -1.0), (-1.3, 1.7, -.8), (.2, 1.75, -1.15), (1.6, 2.1, -1.95), (3.0, 2.2, -2.45), (4.2, 1.8, -2.6), (5.0, 1.0, -3.15))])
    def oval(z, rx, ry, cy, n=32): return [(math.cos(TAU * i / n) * rx, cy + math.sin(TAU * i / n) * ry, z) for i in range(n)]
    SH = [(-2.4, 1.85, 2.15, -1.55), (-1.2, 1.7, 1.9, -1.65), (.4, 1.9, 2.05, -1.6), (2.2, 2.15, 2.25, -1.55), (3.7, 2.3, 2.4, -1.55)]
    p.loft("Primary", FLAT, [oval(*s) for s in SH])
    def at_shaft(z, a, o=0.0):
        for i in range(len(SH) - 1):
            if z <= SH[i + 1][0] or i == len(SH) - 2: break
        u = (z - SH[i][0]) / (SH[i + 1][0] - SH[i][0]); rx, ry, cy = (SH[i][k] + (SH[i + 1][k] - SH[i][k]) * u for k in (1, 2, 3)); return V3((math.cos(a) * (rx + o), cy + math.sin(a) * (ry + o), z))
    def around(ch, z, o, w, h, a0=0, a1=TAU, n=40, q=p): sweep(q, ch, [at_shaft(z, a0 + (a1 - a0) * i / n, o) for i in range(n + 1)], Z, w, h, .06)
    # the cuff: a turned-down fold with an iron lip and a fur of frost
    p.loft("Rock", FLAT, [oval(z, rx, ry, -1.55) for z, rx, ry in ((2.8, 2.35, 2.45), (2.95, 2.75, 2.85), (3.9, 2.85, 2.95), (4.15, 2.55, 2.65), (4.0, 2.15, 2.25))])
    p.loft("Hardware", FLAT, [oval(z, rx, rx + .1, -1.55) for z, rx in ((3.95, 2.1), (4.45, 2.2), (4.45, 1.85), (3.2, 1.7))], False)
    around("Gold", 2.98, .68, .07, .08)
    for i in range(8): a = TAU * (i + .5) / 8; o = at_shaft(3.42, a, .68); p.bolt(out(o, (math.cos(a), math.sin(a), 0)), 0, 0, -.03, .21, "Accent")
    for e in (-1, 1): sweep(p, "Rock", [at_shaft(z, 0 if e > 0 else math.pi, o) for z, o in ((3.9, .1), (4.7, .1), (5.0, -.15), (4.6, -.4), (4.0, -.4))], Y, .42, .11, .04)
    # ---- iron: a great black toe cap with a riveted lip, the leather bare behind it
    TOE = ((3.1, 2.42, -2.22), (3.4, 2.46, -2.2), (3.65, 2.48, -2.18), (4.4, 2.12, -2.4), (5.1, 1.45, -2.85), (5.6, .6, -3.45))
    p.loft("Secondary", FLAT, [sec(y, w, t, -3.95) for y, w, t in TOE])
    def toe(y, a, o=.04):
        for (y0, w0, t0), (y1, w1, t1) in zip(TOE, TOE[1:]):
            if y <= y1: break
        u = (y - y0) / (y1 - y0); w, t = w0 + (w1 - w0) * u, t0 + (t1 - t0) * u
        return V3((math.cos(a) * (w + o), y, -3.95 + (t + 3.95 + o) * max(0, math.sin(a)) ** .65))
    for y, ch, w_ in ((3.25, "Accent", .2), (4.6, "Hardware", .14)):
        sweep(p, ch, [toe(y, math.pi * i / 20, .08) for i in range(21)], Y, w_, .12, .03)
        for i in range(2, 19, 2): v = toe(y + .3, math.pi * i / 20); p.rivet(out(v, (v.x * .6, .3, v.z + 3.9)), 0, 0, 0, .14)
    sweep(p, "Accent", [(0, 3.3, -2.1), (0, 4.4, -2.3), (0, 5.15, -2.85), (0, 5.65, -3.45)], X, .2, .12, .05)
    for s in (1, -1):
        for x, y, z in ((2.1, 3.8, -3.4), (1.5, 4.75, -3.45), (2.2, 3.7, -2.9)): p.bolt(out((s * x, y, z), (s, .5, .2)), 0, 0, 0, .2)
    # heel cup
    p.loft("Secondary", FLAT, [[(math.cos(math.pi * (1 + i / 16)) * (rx), -1.9 + math.sin(math.pi * (1 + i / 16)) * ry, z) for i in range(17)] + [(math.cos(math.pi * (2 - i / 16)) * (rx - .4), -1.9 + math.sin(math.pi * (2 - i / 16)) * (ry - .4), z) for i in range(17)] for z, rx, ry in ((-4.0, 2.12, 2.05), (-3.8, 2.26, 2.25), (-2.0, 2.24, 2.2), (-1.7, 2.0, 1.95))])
    sweep(p, "Accent", [(math.cos(math.pi * (1 + i / 16)) * 2.25, -1.9 + math.sin(math.pi * (1 + i / 16)) * 2.21, -1.95) for i in range(17)], Z, .16, .1, .04)
    for i in range(1, 16, 2): a = math.pi * (1 + i / 16); p.rivet(out((math.cos(a) * 2.26, -1.9 + math.sin(a) * 2.24, -2.6), (math.cos(a), math.sin(a), 0)), 0, 0, 0, .16)
    # a seam of welted leather down the front of the shaft and the back
    for a0 in (math.pi / 2, -math.pi / 2):
        sweep(p, "Rock", [at_shaft(z, a0, .04) for z in (-1.3, -.4, .6, 1.8, 2.8)], X, .34, .1, .04)
        for e in (-1, 1):
            for i in range(14): z = -1.1 + i * .28; a = a0 + e * .3; p.slab("Gold", out(at_shaft(z, a, .03), (math.cos(a), math.sin(a), 0)), box(-.045, -.1, .045, .1), .08, .015)
    # stitches down both sides of the leather
    for a in (-.05, math.pi + .05, .28, math.pi - .28):
        for i in range(16): z = -.9 + i * .23; o = at_shaft(z, a, .02); p.slab("Gold", out(o, (math.cos(a), math.sin(a), 0)), box(-.16, -.045, .16, .045), .07, .015)
    for i in range(13):
        y = -.6 + i * .34
        for s in (1, -1): p.slab("Gold", out((s * (2.0 + .2 * min(1, max(0, (y - .3) / 2))), y, -3.62), (s, 0, 0)), box(-.11, -.05, .11, .05), .09, .015)
    # ---- two straps with silver buckles: a great one across the front of the ankle, a smaller one under the cuff
    def buckle(q, f, w, h, th=.24):
        for bx in (box(-w, h - th, w, h, .1), box(-w, -h, w, -h + th, .1), box(-w, -h + th, -w + th, h - th), box(w - th, -h + th, w, h - th)): q.slab("Accent", f, bx, .34, .09)
        q.slab("Accent", f @ Matrix.Translation((0, 0, .26)), box(-w * .95, -.14, w * .4, .14, .05), .22, .05); spun(q, "Detail", f @ V3((w * .4, -h * .8, .26)), f @ V3((w * .4, h * .8, .26)), [(0, .14), (1, .14)], 8)
    for z, w_ in ((-.55, .62), (1.75, .36)):
        around("Rock", z, .2, w_, .18)
        for k in range(8): an = TAU * (k + .5) / 8; p.rivet(out(at_shaft(z, an, .4), (math.cos(an), math.sin(an), 0)), 0, 0, 0, .1)
    buckle(p, out(at_shaft(-.45, math.pi / 2, .55), (0, 1, .25)), 1.55, 1.15, .36)
    for s in (1, -1): an = math.pi / 2 - s * 1.35; buckle(p, out(at_shaft(1.75, an, .46), (math.cos(an), math.sin(an), 0)), .55, .6)
    # a great buckle on both flanks of the foot, with a warm stone
    for s in (1, -1):
        sweep(p, "Rock", [(s * 1.75, -1.9, -1.4), (s * 2.35, -.7, -1.95), (s * 2.1, .7, -1.45)], (s, 0, 0), .16, .5)
        f = out((s * 2.5, -.55, -1.95), (s, 0, .2)); buckle(p, f, 1.15, 1.0, .32)
        g_ = b.node(f"gem{0 if s > 0 else 1}", tuple(RZ @ (f @ V3((0, 0, .3)))), (0, 0, ROT)); spun(g_, "Glow", (0, 0, 0), (s * .28, 0, .05), [(0, .36), (.5, .3), (1, .05)], 6); spun(p, "Gold", f @ V3((0, 0, .02)), f @ V3((0, 0, .36)), [(0, .5), (.7, .48), (1, .38), (.9, .34)], 6)
    # ---- the spur: a band round the heel, a neck and an eight-pointed rowel
    sweep(p, "Detail", [(2.28, -1.2, -3.05), (2.4, -2.6, -3.05), (1.7, -3.9, -3.05), (0, -4.35, -3.05), (-1.7, -3.9, -3.05), (-2.4, -2.6, -3.05), (-2.28, -1.2, -3.05)], Z, .2, .15, .05)
    for s in (1, -1): p.bolt(out((s * 2.45, -1.35, -3.05), (s, 0, 0)), 0, 0, .0, .26); p.bolt(out((s * 2.5, -2.65, -3.05), (s, -.2, 0)), 0, 0, .0, .17)
    sweep(p, "Detail", [(0, -4.3, -3.05), (0, -5.1, -2.9), (0, -5.75, -2.6)], X, lambda u: .26 - .08 * u, .2, .06)
    for s in (1, -1): sweep(p, "Detail", [(s * .3, -5.2, -2.88), (s * .3, -6.0, -2.55)], X, .09, .26, .03)
    spun(p, "Gold", (-.55, -5.95, -2.55), (.55, -5.95, -2.55), [(0, .16), (.1, .26), (.9, .26), (1, .16)], 8)
    r = b.node("rowel", tuple(RZ @ V3((0, -5.95, -2.55))), (0, 0, ROT)); YZ = frame((-.14, 0, 0), Y, Z)
    r.slab("Glow", YZ, [(math.cos(TAU * i / 16) * (1.55 if i % 2 == 0 else .55), math.sin(TAU * i / 16) * (1.55 if i % 2 == 0 else .55)) for i in range(16)], .28, .05)
    tube(r, "Accent", [(-.2, .28), (-.2, .46), (.2, .46), (.2, .28)], 24, frame((0, 0, 0), (0, 0, 1), (0, 1, 0)))
    for ch, m in p.mesh.items():
        for v in list(m.verts)[n0.get(ch, 0):]: v.co = RZ @ v.co
    # ---- ice tongs: two crossed iron arms with a pivot, eyes to hang them by and points that bite the ice
    for s, y in ((1, .42), (-1, -.42)):
        path = [(x_ * 1.04 if abs(x_) > 3 else x_, y_, z_) for x_, y_, z_ in [(s * 2.3, y, 6.3), (s * 1.15, y, 5.65), (0, y, 5.15), (-s * 2.0, y, 4.75), (-s * 4.3, y, 3.85), (-s * 5.75, y, 2.0), (-s * 6.1, y, -.2), (-s * 5.55, y, -1.7), (-s * 4.3, y, -2.0)]]
        P = curve([V3(x) for x in path], 6); sweep(p, "Hardware", P, Y, .34, lambda u: .5 - .22 * max(0, u - .8) * 5, .1)
        sweep(p, "Accent", [v + V3((0, s * .34, 0)) for v in P[10:-9]], Y, .07, .17, .02)
        for i in range(14, len(P) - 8, 5): v = P[i] + V3((0, s * .38, 0)); p.bolt(out(v, (0, s, 0)), 0, 0, 0, .17)
        spun(p, "Detail", (-s * 4.45, y, -2.0), (-s * 3.3, y * .8, -2.15), [(0, .34), (.3, .3), (1, .02)], 8); spun(p, "Gold", (-s * 4.7, y, -1.97), (-s * 4.3, y, -2.0), [(0, .5), (1, .46)], 8)
        c0 = V3((s * 2.65, y, 6.55)); p.loop("Hardware", [c0 + V3((math.cos(TAU * i / 16) * .65, 0, math.sin(TAU * i / 16) * .52)) for i in range(16)], .24, 8)
        sweep(p, "Rock", [c0 + V3((-.45, 0, .5)), c0 + V3((0, 0, .55)), c0 + V3((.45, 0, .5))], Y, .34, .14)
        for u in (.3, .52, .72): i = int(u * (len(P) - 1)); t = (P[i + 1] - P[i]).normalized(); sweep(p, "Secondary", [P[i] - t * .28, P[i] + t * .28], Y, .47, .64, .1)
    spun(p, "Accent", (0, -1.05, 5.15), (0, 1.05, 5.15), [(0, .3), (.06, .55), (.2, .66), (.8, .66), (.94, .55), (1, .3)], 16)
    for s in (1, -1): p.bolt(out((0, s * 1.05, 5.15), (0, s, 0)), 0, 0, 0, .34)
    # ---- the foot plate and four iron claws that hold the block down
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-5.7, -4.3, 5.7, 4.3, 1.6), .6, .14); p.slab("Secondary", frame((0, 0, -6.45), X, Y), box(-4.5, -3.3, 4.5, 3.3, 1.1), .3, .08); p.slab("Hardware", frame((0, 0, -6.2), X, Y), box(-3.2, -2.4, 3.2, 2.4, .7), .5, .1)
    for x, y in ((4.95, 3.55), (-4.95, 3.55), (4.95, -3.55), (-4.95, -3.55), (5.05, 0), (-5.05, 0), (0, 3.75), (0, -3.75)): p.bolt(frame((x, y, -6.45), X, Y), 0, 0, 0, .28)
    for sx in (1, -1):
        for y in (-2.7, 2.7):
            sweep(p, "Hardware", [(sx * 4.9, y, -6.4), (sx * 5.8, y, -5.8), (sx * 5.9, y, -5.0), (sx * 5.4, y, -4.5)], Y, .55, lambda u: .32 - .14 * u, .1)
            sweep(p, "Accent", [(sx * 6.05, y, -5.9), (sx * 6.13, y, -5.45), (sx * 6.08, y, -5.05)], Y, .3, .1, .03)
    # ---- the ice: a thin shell of deep blue facets round the sole and up the back of the heel; toe, cuff and buckles stay bare
    def ice(q, ch, c, size, cuts, seed, rot=0.0, lo=.72, hi=.9):
        r_ = random.Random(seed); c = V3(c)
        def make(bm): bmesh.ops.create_cube(bm, size=2.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*size, 1)))
        planes = []
        for i in range(cuts):
            a = TAU * (i * .618 + r_.uniform(-.04, .04)); up = (-.75, -.15, .25, .55, .95, 1.5)[i % 6] + r_.uniform(-.15, .15)
            n = V3((math.cos(a), math.sin(a), up)).normalized(); reach = math.sqrt(sum((n[k] * size[k]) ** 2 for k in range(3))) * r_.uniform(lo, hi) * 1.12; planes.append((c + n * reach, n))
        shard(q, ch, make, planes)
    q = b.node("ice", (0, 0, 0), (0, 0, ROT), .0)
    for i, (x, y, z, sx_, sy_, sz_) in enumerate(((2.45, -2.6, -4.75, .8, 1.3, 1.0), (-2.45, -2.6, -4.75, .8, 1.3, 1.0), (2.4, -.4, -4.95, .75, 1.3, .8), (-2.4, -.4, -4.95, .75, 1.3, .8), (2.75, 1.9, -4.85, .75, 1.4, .9), (-2.75, 1.9, -4.85, .75, 1.4, .9), (2.3, 4.2, -5.2, .9, 1.0, .7), (-2.3, 4.2, -5.2, .9, 1.0, .7), (0, 5.3, -5.6, 1.6, .9, .55), (0, -4.45, -4.3, 2.0, .75, 1.7))): ice(q, "Foam", (x, y, z), (sx_ * .85, sy_, sz_ * .8), 14, 4 + i, lo=.82, hi=.98)
    q = b.node("lumps", (0, 0, 0), (0, 0, ROT), .0); ice(q, "Foam", (.4, -4.3, -2.2), (1.35, .55, 1.7), 14, 31, lo=.82, hi=.98)
    q = b.node("growth", (0, 0, 0), None, .0)
    def crystal(q, ch, at, dr, L, r):
        at, dr = V3(at), V3(dr).normalized(); spun(q, ch, at, at + dr * L, [(0, r * .55), (.12, r), (.68, r * .85), (1, .02)], 6)
    for x, y, z, L_, rx, ry in ((4.6, 3.3, -6.3, 1.9, .2, .2), (-5.0, -2.6, -6.3, 2.4, -.2, -.14), (-4.6, 3.2, -6.3, 1.5, -.2, .2), (5.0, -2.9, -6.3, 1.8, .2, -.2), (-1.8, -3.5, -6.0, 1.8, -.05, -.2), (1.6, 3.5, -6.0, 1.4, .05, .2)):
        crystal(q, "Foam", (x, y, z), (rx, ry, 1), L_, .5)
        for k in range(3): crystal(q, "Foam", (x + d.uniform(-.5, .5), y + d.uniform(-.5, .5), z), (rx + d.uniform(-.35, .35), ry + d.uniform(-.35, .35), 1), L_ * d.uniform(.4, .7), .3)
    for x, y, z in ((5.0, 3.6, -6.3), (-5.0, 3.6, -6.3), (5.0, -3.6, -6.3), (-5.0, -3.6, -6.3)):
        for k in range(3): dr = V3((x * .07 + d.uniform(-.45, .45), y * .07 + d.uniform(-.45, .45), 1)); crystal(p, "Ivory", (x + d.uniform(-.45, .45), y + d.uniform(-.45, .45), z - .15), dr, d.uniform(.5, 1.3), d.uniform(.16, .3))
    # a few icicles under the sole welt and the tong arms
    for s, y in ((1, .42), (-1, -.42)):
        for x, z in ((4.1, 3.7), (5.0, 3.3), (5.7, 2.6)): crystal(p, "Ivory", (-s * x, y, z), (0, 0, -1), d.uniform(.4, 1.0), .12)
    for i in range(7): q = b.node(f"floe{i}", (math.cos(TAU * i / 7) * 6.4, -math.sin(TAU * i / 7) * 6.4, -4.4 + 3 * ((i * .618) % 1)), None, .0); L = d.uniform(.35, .7); spun(q, "Foam", (0, 0, -L), (0, 0, L), [(0, .02), (.35, L * .42), (.62, L * .34), (1, .02)], 5)
    b.spots["rowel"] = list(RZ @ V3((0, -5.95, -2.55))); b.spots["gems"] = [list(RZ @ V3((3.0, -.55, -1.9))), list(RZ @ V3((-3.0, -.55, -1.9)))]
    b.shine = dict(Primary=(.05, .68), Secondary=(.75, .36), Accent=(.92, .26), Detail=(.93, .24), Gold=(.95, .26), Hardware=(.75, .4), Rock=(.1, .6), Ivory=(.3, .2))


    return b
