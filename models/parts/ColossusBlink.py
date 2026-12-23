"""ColossusBlink, "SevenLeagueBoot". Colossus blink, "Seven-League Boot", Glacier. A giant's iron-shod boot frozen in glacier ice, the block carried in ice tongs. The toe points +y"""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(Primary="#1f5fae", Secondary="#a4561f", Accent="#b9c6d4", Hardware="#14181f", Detail="#e2e8ee", Rock="#24140d", Foam="#8fd0ff", Ivory="#a9d6f5", Gold="#d9a648")
MESHES = {
    "Detail.HaloA": [("floe*", None)],
    "Glow": [("growth", None), ("*", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Rock"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Foam"))],
    "Hardware": [("*", ("Hardware", "Void"))],
}
GLOW = "#d4efff"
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
    p.loft("Secondary", FLAT, [sec(y, w, t) for y, w, t in ((-3.5, 1.3, -1.6), (-2.9, 1.85, -1.0), (-1.3, 1.7, -.8), (.2, 1.75, -1.15), (1.6, 2.1, -1.95), (3.0, 2.2, -2.45), (4.2, 1.8, -2.6), (5.0, 1.0, -3.15))])
    def oval(z, rx, ry, cy, n=32): return [(math.cos(TAU * i / n) * rx, cy + math.sin(TAU * i / n) * ry, z) for i in range(n)]
    SH = [(-2.4, 1.85, 2.15, -1.55), (-1.2, 1.7, 1.9, -1.65), (.4, 1.9, 2.05, -1.6), (2.2, 2.15, 2.25, -1.55), (3.7, 2.3, 2.4, -1.55)]
    p.loft("Secondary", FLAT, [oval(*s) for s in SH])
    def at_shaft(z, a, o=0.0):
        for i in range(len(SH) - 1):
            if z <= SH[i + 1][0] or i == len(SH) - 2: break
        u = (z - SH[i][0]) / (SH[i + 1][0] - SH[i][0]); rx, ry, cy = (SH[i][k] + (SH[i + 1][k] - SH[i][k]) * u for k in (1, 2, 3)); return V3((math.cos(a) * (rx + o), cy + math.sin(a) * (ry + o), z))
    def around(ch, z, o, w, h, a0=0, a1=TAU, n=40, q=p): sweep(q, ch, [at_shaft(z, a0 + (a1 - a0) * i / n, o) for i in range(n + 1)], Z, w, h, .06)
    # the cuff: a turned-down fold with an iron lip and a fur of frost
    p.loft("Rock", FLAT, [oval(z, rx, ry, -1.55) for z, rx, ry in ((2.8, 2.35, 2.45), (2.95, 2.75, 2.85), (3.9, 2.85, 2.95), (4.15, 2.55, 2.65), (4.0, 2.15, 2.25))])
    p.loft("Hardware", FLAT, [oval(z, rx, rx + .1, -1.55) for z, rx in ((3.95, 2.1), (4.45, 2.2), (4.45, 1.85), (3.2, 1.7))], False)
    around("Accent", 3.0, .72, .14, .16); around("Gold", 3.85, .66, .1, .12)
    for i in range(18): a = TAU * i / 18; o = at_shaft(3.4, a, .68); p.bolt(out(o, (math.cos(a), math.sin(a), 0)), 0, 0, -.03, .17)
    for i in range(30): a = TAU * i / 30; o = at_shaft(4.0, a, .45); p.rivet(out(o, (math.cos(a) * .4, math.sin(a) * .4, 1)), 0, 0, 0, .14)
    # ---- iron: a toe cap, lames over the instep, a heel cup and a shin guard (a sabaton's pieces)
    def band(q, ch, y0, y1, w0, t0, w1, t1, o=.2, n=18):
        def ring_(y, w, t, k): return [(math.cos(math.pi * i / n) * (w + k), y, -3.9 + (t + 3.9 + k) * max(0, math.sin(math.pi * i / n)) ** .65) for i in range(n + 1)]
        q.loft(ch, FLAT, [ring_(y0, w0, t0, o - .12) + ring_(y0, w0, t0, -.05)[::-1], ring_(y0 + .1, w0, t0, o) + ring_(y0 + .1, w0, t0, -.05)[::-1], ring_(y1, w1, t1, o) + ring_(y1, w1, t1, -.05)[::-1]])
        return [V3(x) for x in ring_(y0 + .28, w0, t0, o + .06)]
    for y0, y1, w0, t0, w1, t1 in ((.0, 1.05, 1.75, -1.05, 1.95, -1.6), (.85, 1.9, 1.93, -1.5, 2.17, -2.1), (1.7, 2.75, 2.13, -2.0, 2.22, -2.38), (2.55, 3.55, 2.22, -2.33, 2.1, -2.5)):
        edge = band(p, "Primary", y0, y1, w0, t0, w1, t1, .24); sweep(p, "Accent", [v + V3((0, -.2, 0)) for v in edge], Y, .09, .1, .03)
        for i in (2, 5, 9, 13, 16): v = edge[i]; p.rivet(out(v + V3((0, .08, 0)), (v.x * .7, 0, v.z + 3.9)), 0, 0, 0, .14)
    p.loft("Hardware", FLAT, [sec(y, w, t, -3.95) for y, w, t in ((3.45, 2.42, -2.18), (3.65, 2.42, -2.2), (4.4, 2.05, -2.45), (5.1, 1.35, -2.9), (5.5, .55, -3.5))])
    def toe(y, a, o=.04):
        for (y0, w0, t0), (y1, w1, t1) in zip(TOE, TOE[1:]):
            if y <= y1: break
        u = (y - y0) / (y1 - y0); w, t = w0 + (w1 - w0) * u, t0 + (t1 - t0) * u
        return V3((math.cos(a) * (w + o), y, -3.95 + (t + 3.95 + o) * max(0, math.sin(a)) ** .65))
    TOE = ((3.45, 2.42, -2.18), (3.65, 2.42, -2.2), (4.4, 2.05, -2.45), (5.1, 1.35, -2.9), (5.5, .55, -3.5))
    for y, ch, w_ in ((3.62, "Accent", .15), (4.45, "Primary", .2), (5.05, "Accent", .11)):
        sweep(p, ch, [toe(y, math.pi * i / 20, .08) for i in range(21)], Y, w_, .1, .03)
        for i in range(2, 19, 2): v = toe(y + .28, math.pi * i / 20); p.rivet(out(v, (v.x * .6, .3, v.z + 3.9)), 0, 0, 0, .13)
    for a in (.8, math.pi - .8): sweep(p, "Gold", [toe(3.6 + i * .25, a, .1) for i in range(7)], X, .08, .08, .02)
    sweep(p, "Primary", [(0, 3.5, -2.1), (0, 4.45, -2.4), (0, 5.15, -2.9), (0, 5.55, -3.5)], X, .28, .12, .06)
    for s in (1, -1):
        for x, y, z in ((2.05, 3.8, -3.4), (1.45, 4.75, -3.45), (2.2, 3.7, -2.9)): p.bolt(out((s * x, y, z), (s, .5, .2)), 0, 0, 0, .18)
        # side hinge discs at the ankle, the joint between foot and shin
        lug(p, (s * 1.6, -1.3, -1.9), (s * 2.35, -1.3, -1.9), .78)
        sweep(p, "Primary", [(s * 2.1, -1.3, -1.9), (s * 1.95, .1, -2.3), (s * 2.25, 1.2, -2.9)], (s, 0, 0), lambda u: .1, lambda u: .42 - .12 * u)
        for v in ((s * 2.12, -.1, -2.3), (s * 2.3, .95, -2.8)): p.bolt(out(v, (s, 0, 0)), 0, 0, .05, .18)
    # heel cup
    p.loft("Primary", FLAT, [[(math.cos(math.pi * (1 + i / 16)) * (rx), -1.9 + math.sin(math.pi * (1 + i / 16)) * ry, z) for i in range(17)] + [(math.cos(math.pi * (2 - i / 16)) * (rx - .4), -1.9 + math.sin(math.pi * (2 - i / 16)) * (ry - .4), z) for i in range(17)] for z, rx, ry in ((-4.0, 2.12, 2.05), (-3.8, 2.22, 2.2), (-2.2, 2.2, 2.15), (-1.9, 2.0, 1.95))])
    sweep(p, "Accent", [(math.cos(math.pi * (1 + i / 16)) * 2.2, -1.9 + math.sin(math.pi * (1 + i / 16)) * 2.16, -2.15) for i in range(17)], Z, .14, .1, .04)
    # shin guard down the front of the shaft, with a raised keel, and a counter down the back
    for a0, ch in ((math.pi / 2, "Primary"), (-math.pi / 2, "Primary")):
        rows_ = [(-1.15, .5), (-.5, .62), (.6, .72), (1.8, .82), (2.75, .7)]
        p.loft(ch, FLAT, [[tuple(at_shaft(z, a0 + w * (i / 6 - 1), .34 - .12 * abs(i / 6 - 1) ** 3)) for i in range(13)] + [tuple(at_shaft(z, a0 + w * (1 - i / 6), -.05)) for i in range(13)] for z, w in rows_])
        sweep(p, "Accent", [at_shaft(z, a0, .4) for z, w in rows_], X, .17, .12, .05)
        for e in (-1, 1):
            sweep(p, "Gold", [at_shaft(z, a0 + e * w * .92, .34) for z, w in rows_], X, .09, .08, .02)
            for z, w in ((-.7, .42), (.3, .5), (1.3, .58), (2.3, .55)): a = a0 + e * w; p.bolt(out(at_shaft(z, a, .3), (math.cos(a), math.sin(a), 0)), 0, 0, 0, .15)
    # stitches down both sides of the leather
    for a in (-.05, math.pi + .05, .28, math.pi - .28):
        for i in range(16): z = -.9 + i * .23; o = at_shaft(z, a, .02); p.slab("Gold", out(o, (math.cos(a), math.sin(a), 0)), box(-.16, -.045, .16, .045), .07, .015)
    for i in range(13):
        y = -.6 + i * .34
        for s in (1, -1): p.slab("Gold", out((s * (2.0 + .2 * min(1, max(0, (y - .3) / 2))), y, -3.62), (s, 0, 0)), box(-.11, -.05, .11, .05), .09, .015)
    # ---- three straps with buckles
    def buckle(q, f, w, h, th=.24):
        for bx in (box(-w, h - th, w, h, .07), box(-w, -h, w, -h + th, .07), box(-w, -h + th, -w + th, h - th), box(w - th, -h + th, w, h - th)): q.slab("Accent", f, bx, .26, .06)
        q.slab("Detail", f @ Matrix.Translation((0, 0, .2)), box(-w * .9, -.09, w * .35, .09, .03), .16, .03); spun(q, "Detail", f @ V3((w * .35, -h * .8, .2)), f @ V3((w * .35, h * .8, .2)), [(0, .1), (1, .1)], 8)
    for z, a in ((-.55, .55), (1.15, .35), (2.4, .7)):
        around("Rock", z, .32, .34, .13)
        for k in range(10): an = a + .45 + k * .27; p.rivet(out(at_shaft(z, an, .46), (math.cos(an), math.sin(an), 0)), 0, 0, 0, .09)
        for s in (1,): 
            for an in (a * .3, math.pi - a * .3): buckle(p, out(at_shaft(z, an, .46), (math.cos(an), math.sin(an), 0)), .5, .52)
    # the great ankle buckle whose stone glows, on both flanks of the foot
    for s in (1, -1):
        sweep(p, "Rock", [(s * 1.6, -1.9, -1.45), (s * 2.3, -.7, -1.9), (s * 2.15, .5, -1.55)], (s, 0, 0), .12, .36)
        f = out((s * 2.45, -.55, -2.0), (s, 0, .12)); buckle(p, f, .9, .8, .26)
        g_ = b.node(f"gem{0 if s > 0 else 1}", tuple(f @ V3((0, 0, .26)))); o0 = f @ V3((0, 0, .26)); spun(g_, "Glow", (0, 0, 0), (s * .28, 0, .03), [(0, .44), (.5, .38), (1, .06)], 6); spun(p, "Gold", f @ V3((0, 0, .02)), f @ V3((0, 0, .34)), [(0, .58), (.7, .56), (1, .46), (.9, .42)], 6)
    # ---- the spur: a band round the heel, a neck and an eight-pointed rowel
    sweep(p, "Detail", [(2.28, -1.2, -3.05), (2.4, -2.6, -3.05), (1.7, -3.9, -3.05), (0, -4.35, -3.05), (-1.7, -3.9, -3.05), (-2.4, -2.6, -3.05), (-2.28, -1.2, -3.05)], Z, .2, .15, .05)
    for s in (1, -1): p.bolt(out((s * 2.45, -1.35, -3.05), (s, 0, 0)), 0, 0, .0, .26); p.bolt(out((s * 2.5, -2.65, -3.05), (s, -.2, 0)), 0, 0, .0, .17)
    sweep(p, "Detail", [(0, -4.3, -3.05), (0, -5.1, -2.9), (0, -5.75, -2.6)], X, lambda u: .26 - .08 * u, .2, .06)
    for s in (1, -1): sweep(p, "Detail", [(s * .3, -5.2, -2.88), (s * .3, -6.0, -2.55)], X, .09, .26, .03)
    spun(p, "Gold", (-.55, -5.95, -2.55), (.55, -5.95, -2.55), [(0, .16), (.1, .26), (.9, .26), (1, .16)], 8)
    r = b.node("rowel", (0, -5.95, -2.55)); YZ = frame((-.14, 0, 0), Y, Z)
    r.slab("Glow", YZ, [(math.cos(TAU * i / 16) * (1.4 if i % 2 == 0 else .5), math.sin(TAU * i / 16) * (1.4 if i % 2 == 0 else .5)) for i in range(16)], .28, .05)
    tube(r, "Accent", [(-.2, .28), (-.2, .46), (.2, .46), (.2, .28)], 24, frame((0, 0, 0), (0, 0, 1), (0, 1, 0)))
    # ---- ice tongs: two crossed iron arms with a pivot, eyes to hang them by and points that bite the ice
    for s, y in ((1, .42), (-1, -.42)):
        path = [(s * 2.3, y, 6.3), (s * 1.15, y, 5.65), (0, y, 5.15), (-s * 2.0, y, 4.75), (-s * 4.3, y, 3.85), (-s * 5.75, y, 2.0), (-s * 6.1, y, -.2), (-s * 5.55, y, -1.7), (-s * 4.3, y, -2.0)]
        P = curve([V3(x) for x in path], 6); sweep(p, "Hardware", P, Y, .34, lambda u: .5 - .22 * max(0, u - .8) * 5, .1)
        sweep(p, "Accent", [v + V3((0, s * .34, 0)) for v in P[10:-9]], Y, .07, .17, .02)
        for i in range(14, len(P) - 8, 5): v = P[i] + V3((0, s * .38, 0)); p.bolt(out(v, (0, s, 0)), 0, 0, 0, .17)
        spun(p, "Detail", (-s * 4.45, y, -2.0), (-s * 3.3, y * .8, -2.15), [(0, .34), (.3, .3), (1, .02)], 8); spun(p, "Gold", (-s * 4.7, y, -1.97), (-s * 4.3, y, -2.0), [(0, .5), (1, .46)], 8)
        c0 = V3((s * 2.65, y, 6.55)); p.loop("Hardware", [c0 + V3((math.cos(TAU * i / 16) * .65, 0, math.sin(TAU * i / 16) * .52)) for i in range(16)], .24, 8)
        sweep(p, "Rock", [c0 + V3((-.45, 0, .5)), c0 + V3((0, 0, .55)), c0 + V3((.45, 0, .5))], Y, .34, .14)
        for u in (.3, .52, .72): i = int(u * (len(P) - 1)); t = (P[i + 1] - P[i]).normalized(); sweep(p, "Primary", [P[i] - t * .28, P[i] + t * .28], Y, .47, .64, .1)
    spun(p, "Accent", (0, -1.05, 5.15), (0, 1.05, 5.15), [(0, .3), (.06, .55), (.2, .66), (.8, .66), (.94, .55), (1, .3)], 16)
    for s in (1, -1): p.bolt(out((0, s * 1.05, 5.15), (0, s, 0)), 0, 0, 0, .34)
    # ---- the foot plate and four iron claws that hold the block down
    p.slab("Hardware", frame((0, 0, -7), X, Y), box(-4.6, -5.0, 4.6, 5.4, 1.5), .6, .14); p.slab("Primary", frame((0, 0, -6.45), X, Y), box(-3.5, -3.9, 3.5, 4.3, 1.1), .3, .08); p.slab("Hardware", frame((0, 0, -6.2), X, Y), box(-2.2, -3.2, 2.2, 3.6, .7), .5, .1)
    for x, y in ((3.9, 3.8), (-3.9, 3.8), (3.9, -3.4), (-3.9, -3.4), (4.0, .2), (-4.0, .2), (0, 4.75), (0, -4.35)): p.bolt(frame((x, y, -6.45), X, Y), 0, 0, 0, .28)
    for sx in (1, -1):
        for y in (-3.3, 3.7):
            sweep(p, "Hardware", [(sx * 3.6, y, -6.4), (sx * 4.9, y, -5.5), (sx * 5.0, y, -3.9), (sx * 4.35, y, -3.1)], Y, .55, lambda u: .32 - .14 * u, .1)
            sweep(p, "Accent", [(sx * 5.15, y, -5.3), (sx * 5.27, y, -4.6), (sx * 5.2, y, -4.0)], Y, .3, .1, .03)
            for z in (-5.1, -4.2): p.bolt(out((sx * 5.35, y, z), (sx, 0, 0)), 0, 0, 0, .2)
        sweep(p, "Secondary", [(sx * 4.6, -3.3, -5.7), (sx * 4.75, .2, -5.95), (sx * 4.6, 3.7, -5.7)], Z, .2, .14)
        for i in range(9): o = V3((sx * 5.0, -2.6 + i * .72, -5.95)); t = V3((0, 1, 0)); s_ = V3((0, 0, 1)) if i % 2 else V3((1, 0, 0)); p.loop("Detail", [o + t * (math.cos(TAU * k / 10) * .52) + s_ * (math.sin(TAU * k / 10) * .28) for k in range(10)], .1, 6)
    # ---- the ice: one great see-through block in facets, smaller shards grown onto it, and white crystals that climb everything
    def ice(q, ch, c, size, cuts, seed, rot=0.0, lo=.72, hi=.9):
        r_ = random.Random(seed); c = V3(c)
        def make(bm): bmesh.ops.create_cube(bm, size=2.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*size, 1)))
        planes = []
        for i in range(cuts):
            a = TAU * (i * .618 + r_.uniform(-.04, .04)); up = (-.75, -.15, .25, .55, .95, 1.5)[i % 6] + r_.uniform(-.15, .15)
            n = V3((math.cos(a), math.sin(a), up)).normalized(); reach = math.sqrt(sum((n[k] * size[k]) ** 2 for k in range(3))) * r_.uniform(lo, hi) * 1.12; planes.append((c + n * reach, n))
        shard(q, ch, make, planes)
    # one main mass with a slanted, broken top, and three lumps frozen onto it
    q = b.node("growth", (0, 0, 0), None, .0)
    def crystal(q, ch, at, dr, L, r):
        at, dr = V3(at), V3(dr).normalized(); spun(q, ch, at, at + dr * L, [(0, r * .55), (.12, r), (.68, r * .85), (1, .02)], 6)
    for x, y, z, L_, rx, ry in ((3.8, 4.6, -6.0, 4.2, .12, .15), (-4.0, -3.6, -6.0, 5.2, -.14, -.1), (-3.9, 4.6, -6.0, 3.0, -.18, .2), (4.2, -3.8, -6.0, 3.4, .2, -.16), (4.4, 1.0, -6.0, 2.6, .3, .0), (-4.4, 1.6, -6.0, 3.2, -.25, .1)):
        crystal(q, "Foam", (x, y, z), (rx, ry, 1), L_, .85)
        for k in range(3): crystal(q, "Foam", (x + d.uniform(-.6, .6), y + d.uniform(-.6, .6), z), (rx + d.uniform(-.35, .35), ry + d.uniform(-.35, .35), 1), L_ * d.uniform(.4, .7), .5)
    for x, y, z in ((4.0, 4.9, -6.3), (-4.1, 4.8, -6.3), (4.2, -4.2, -6.3), (-4.2, -4.3, -6.3), (4.6, 1.8, -6.3), (-4.7, -1.2, -6.3), (1.8, 5.8, -6.3), (-1.6, -5.2, -6.3)):
        for k in range(4): dr = V3((x * .07 + d.uniform(-.45, .45), y * .07 + d.uniform(-.45, .45), 1)); crystal(p, "Ivory", (x + d.uniform(-.45, .45), y + d.uniform(-.45, .45), z - .15), dr, d.uniform(.8, 2.4) if k else 2.7, d.uniform(.18, .42))
    # icicles under the cuff and the tong arms
    g_ = next(n_[1] for n_ in b.nodes if n_[0] == "growth")
    for x, y, h_, lean in ((4.6, 2.8, 4.4, .16), (-4.5, 2.2, 5.0, -.14), (4.3, -2.0, 3.0, .2), (-4.4, -2.4, 3.6, -.2), (2.6, 5.2, 3.2, .1), (-2.8, 5.0, 2.6, -.1)):
        crystal(g_, "Foam", (x, y, -6.1), (lean, y * .02, 1), h_, .8)
        for k in range(3): crystal(g_, "Foam", (x + d.uniform(-.7, .7), y + d.uniform(-.7, .7), -6.1), (lean * 2 + d.uniform(-.3, .3), d.uniform(-.3, .3), 1), h_ * d.uniform(.35, .65), .45)
    for i in range(22): a = TAU * i / 22 + .1; o = at_shaft(2.9, a, .66); crystal(p, "Ivory", o, (0, 0, -1), d.uniform(.35, 1.2), d.uniform(.09, .17))
    for s, y in ((1, .42), (-1, -.42)):
        for x, z in ((3.0, 4.0), (3.7, 3.7), (4.6, 3.3), (5.2, 2.6)): crystal(p, "Ivory", (-s * x, y, z), (0, 0, -1), d.uniform(.5, 1.3), .14)
    for i in range(7): a_ = TAU * i / 7 + .4; q = b.node(f"floe{i}", (math.cos(a_) * 6.3, math.sin(a_) * 6.3, -2.6 + (i * 3 % 7) * .95), None, .0); L = d.uniform(.6, 1.2); spun(q, "Foam", (0, 0, -L), (0, 0, L), [(0, .02), (.35, L * .42), (.62, L * .34), (1, .02)], 5)
    b.spots["rowel"] = [0, -5.95, -2.55]; b.spots["gems"] = [[2.95, -.55, -1.98], [-2.95, -.55, -1.98]]
    b.shine = dict(Primary=(.45, .34), Secondary=(.1, .55), Accent=(.92, .26), Detail=(.93, .24), Gold=(.95, .26), Hardware=(.75, .4), Rock=(.1, .6), Ivory=(.3, .2))


    return b
