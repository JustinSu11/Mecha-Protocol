"""GodRamPlate, "Judgment". God ram plate, "Judgment": a minting die the size of a wall. Die shoe, guide posts with springs, a clamped die, a broken collar with a reeded inside. The front is +y"""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(Primary="#ebe5d6", Secondary="#2b2a33", Accent="#e2a92f", Hardware="#18161a", Detail="#c3c6cc", Gold="#f2bc3c", Ivory="#f4ecd8", Red="#8a2418", Copper="#b87333")
RING = ("Primary", "Secondary", "Accent", "Gold", "Copper", "Red", "Hardware", "Detail", "Ivory", "Foam", "Rock", "Void")
# The broken collar turns slowly round the die, with its lit slots.
MESHES = {
    "Primary.HaloA": [("collar*", RING)],
    "Glow.HaloA": [("slot*", ("Glow",))],
    "Primary": [("*", ("Primary", "Ivory"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void", "Secondary", "Foam", "Detail", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc868"


def die_face(point, _facing):
    """The face of the die: a small hot middle, rich gold around it, deep orange out at the rim."""
    r = math.hypot(point.x, point.z)
    if r > 5.9:
        return 1.0
    if point.y > 2.75:  # the light behind the relief stays deep, so the scales stand out in front of it
        return (0.6, 0.3, 0.04)
    stops = ((0.0, (1.0, 0.9, 0.55)), (1.7, (1.0, 0.72, 0.3)), (2.6, (0.75, 0.34, 0.05)), (4.2, (0.42, 0.13, 0.01)), (5.9, (0.3, 0.08, 0.006)))
    for (r0, a), (r1, c) in zip(stops, stops[1:]):
        if r <= r1:
            t = (r - r0) / (r1 - r0)
            return tuple(x + (y - x) * t for x, y in zip(a, c))
    return stops[-1][1]


SHADES = {"Glow": die_face}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 11900


def build():
    b = Remake("GodRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    b.round = (0, 2)
    AR = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # (cos r, sin r, y): a ring round the axis of the die
    FR = lambda y: frame((0, y, 0), (-1, 0, 0), Z)  # a plate that faces forward, u = -x, v = z
    P = lambda r, a, y: Vector((math.cos(a) * r, y, math.sin(a) * r))
    D2R = math.pi / 180
    def sector(q, ch, r0, r1, a0, a1, y0, y1, c=.1, n=6): arc(q, ch, AR, r0, r1, a0, a1, y0, y1, c, n)
    # ---- the die shoe: the plate against the mech, dark below, white armor on its corners
    out = [(-8.4, -7.7), (8.4, -7.7), (11.8, -4.6), (11.8, 4.6), (8.4, 7.7), (-8.4, 7.7), (-11.8, 4.6), (-11.8, -4.6)]
    p.slab("Hardware", frame((0, -2.9, 0), X, Z), out, 1.1, .25)
    p.slab("Accent", frame((0, -2.85, 0), (-1, 0, 0), Z), inset(out, .22), .22, .08); p.slab("Hardware", FR(-2.8), inset(out, .5), .3, .08)
    for s in (1, -1):
        for t in (1, -1):
            c = [(s * 4.6, t * 6.0), (s * 7.4, t * 4.0), (s * 8.6, t * 4.0), (s * 11.2, t * 3.4), (s * 11.2, t * 4.4), (s * 8.2, t * 7.2), (s * 4.6, t * 7.2)]
            o = [(-x, z) for x, z in c]; o = o if (s * t) < 0 else o[::-1]
            p.slab("Primary", FR(-2.55), o, .5, .14); p.slab("Accent", FR(-2.1), [(-s * 5.0, t * 6.65), (-s * 7.6, t * 6.65), (-s * 7.9, t * 6.95), (-s * 5.0, t * 6.95)][::(1 if s * t > 0 else -1)], .16, .04)
            for x, z in ((5.2, 6.3), (8.0, 6.7), (10.6, 4.0), (8.0, 4.6)): p.bolt(FR(-2.05), -s * x, t * z, 0, .24, "Detail")
    # ribs and bosses on the back
    for x in (-8.6, -5.8, 5.8, 8.6): p.slab("Hardware", frame((x - .3, -3.9, 0), Y, Z), [(0, -6.6), (.4, -7.0), (1.1, -7.0), (1.1, 7.0), (.4, 7.0), (0, 6.6)], .6, .12)
    p.slab("Hardware", frame((0, -3.0, 0), X, Z), box(-5.2, -5.2, 5.2, 5.2, 1.6), 1.0, .2)
    for x in (-7.2, 7.2):
        for z in (-4.6, 4.6): spun(p, "Detail", (x, -4.0, z), (x, -3.0, z), [(0, .9), (.2, 1.15), (.8, 1.15), (1, .9)], 20); spun(p, "Accent", (x, -4.02, z), (x, -3.7, z), ring(.45, .75, .32, .06), 20)
    for i in range(12): a = TAU * i / 12; p.bolt(frame((0, -3.95, 0), X, Z), math.cos(a) * 3.8, math.sin(a) * 3.8, 0, .28, "Detail")
    tube(p, "Accent", [(-4.0, 2.2), (-4.0, 2.9), (-3.85, 3.0), (-3.6, 2.9), (-3.6, 2.2)], 40)
    # ---- the die itself: a stepped steel cylinder with its flange, neck and shoulder
    tube(p, "Detail", [(-2.6, 1.0), (-2.6, 6.9), (-2.35, 7.15), (-1.55, 7.15), (-1.35, 6.9), (-1.35, 6.0), (-.9, 5.7), (.3, 5.7), (.6, 6.25), (.9, 6.55), (2.3, 6.6), (2.45, 6.35), (2.45, 1.0)], 72)
    hoop(p, "Hardware", -1.0, -.35, 5.4, 5.95, .12, 64); hoop(p, "Accent", -.15, .25, 5.4, 6.0, .1, 64); hoop(p, "Secondary", .45, 1.05, 6.2, 6.68, .08, 72); hoop(p, "Hardware", 1.15, 1.55, 6.3, 6.72, .08, 72); hoop(p, "Accent", 1.75, 2.15, 6.35, 6.82, .1, 72)
    for i in range(24): a = TAU * (i + .5) / 24; spun(p, "Hardware", P(6.55, a, -1.5), P(6.55, a, -1.0), [(0, .30), (.8, .28), (1, .16)], 6)
    for i in range(16): a = TAU * i / 16; p.slab("Hardware", frame(P(5.66, a, -.62), (0, 1, 0), (math.cos(a), 0, math.sin(a))), box(-.1, -.1, 1.1, .16, .04), .3, .05) if False else None
    # four strap clamps that hold the flange down, as die sets are clamped
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4; u = Vector((math.cos(a), 0, math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a)))
        f = frame(u * 7.0 + yv(-1.3), t, u); f = f if (t.cross(u)).y > 0 else frame(u * 7.0 + yv(-1.3), -t, u)
        p.slab("Hardware", f, box(-.95, -.6, .95, 1.6, .3), .7, .14); p.slab("Accent", f @ Matrix.Translation((0, 0, .66)), box(-.5, -.35, .5, 1.3, .2), .2, .05)
        spun(p, "Detail", u * 7.7 + yv(-.55), u * 7.7 + yv(.55), [(0, .22), (1, .22)], 10); spun(p, "Hardware", u * 7.7 + yv(-.45), u * 7.7 + yv(-.1), [(0, .52), (1, .48)], 6); p.bolt(frame(u * 6.95 + yv(-.45), (-1, 0, 0), Z), 0, 0, 0, .24, "Detail")
    # ---- the face: a glow under it, rays of steel and ivory with light between them
    g = b.node("face"); tube(p, "Hardware", [(2.42, .05), (2.42, 5.75), (2.47, 5.75), (2.47, .05)], 48)
    # narrow rays of light with dark between them, short and long by turns
    for i in range(16):
        a = TAU * i / 16 + math.pi / 2 + TAU / 64
        for r0, r1, h0, h1 in ((1.45, 2.7, .085, .062), (2.7, 4.3, .062, .03)):
            g.loft("Glow", FLAT, [[tuple(P(r, a + e * h, y)) for r, e, h in ((r0, -1, h0), (r1, -1, h1), (r1, 1, h1), (r0, 1, h0))] for y in (2.47, 2.56)])
    for r0, r1 in ((1.55, 1.8), (5.62, 5.72)): tube(g, "Glow", [(2.47, r0), (2.47, r1), (2.6, r1), (2.6, r0)], 40)
    N = 32
    for i in range(N):
        a = TAU * i / N + math.pi / 2; w = TAU / N; long = i % 2 == 0
        sector(p, "Secondary" if long else "Hardware", 1.45, 4.3, a - w * (.34 if long else .3), a + w * (.34 if long else .3), 2.4, 2.85 if long else 2.66, .12, 3)
        if long: p.slab("Accent", FR(2.98), [(-math.cos(a) * r - (-math.sin(a)) * h, math.sin(a) * r + math.cos(a) * h) for r, h in ((2.2, -.07), (4.0, -.2), (4.15, 0), (4.0, .2), (2.2, .07))], .14, .04) if False else pipe(p, "Gold", [P(2.0, a, 2.85), P(3.1, a, 2.9), P(4.15, a, 2.85)], lambda t: .03 + .07 * t, 6, 1)
    for i in range(16): a = TAU * i / 16 + math.pi / 16; sector(p, "Secondary", 4.48, 5.62, a - .185, a + .185, 2.4, 2.78, .1, 4)
    hoop(p, "Gold", 2.4, 3.2, 1.05, 1.5, .14, 48); spun(p, "Ivory", yv(2.4), yv(2.9), [(0, 1.0), (.7, .95), (1, .6)], 32)
    # the rim of the die: a thick steel ring, a gold bead and a row of pearls, as on a medal
    tube(p, "Detail", [(2.3, 5.72), (3.45, 5.8), (3.7, 6.0), (3.7, 6.3), (3.45, 6.55), (2.3, 6.6)], 96); hoop(p, "Gold", 3.6, 3.84, 6.02, 6.26, .1, 96)
    for i in range(48):
        a = TAU * (i + .5) / 48
        if i % 12 != 11: sector(p, "Hardware", 6.34, 6.5, a - .018 - .012 * (i % 3), a + .018 + .012 * (i % 3), 3.5, 3.66, .02, 2)
    for i in range(64): a = TAU * i / 64; spun(p, "Gold", P(5.62, a, 2.7), P(5.62, a, 3.12), [(0, .17), (.6, .15), (1, .06)], 8)
    # ---- the relief: the scales, standing in light
    ln = b.node("lines")
    def lit_slab(ch, o, y, d, grow=.17):
        c = Vector((sum(x for x, z in o) / len(o), sum(z for x, z in o) / len(o)))
        ln.slab("Glow", FR(y + .02), [tuple(Vector(q) + (Vector(q) - c).normalized() * grow) for q in o], .14, .02); p.slab(ch, FR(y), o, d, .12)
    def lit_pipe(pts, r, ch="Gold"):
        pipe(p, ch, pts, r, 10, 4); pipe(ln, "Glow", [(x, y - r - .14, z) for x, y, z in pts], r + .02, 6, 4)
    Y1 = 3.1
    lit_slab("Gold", [(-1.9, -4.35), (1.9, -4.35), (1.6, -3.85), (-1.6, -3.85)], Y1, .65); lit_slab("Gold", [(-1.15, -3.75), (1.15, -3.75), (.75, -3.2), (-.75, -3.2)], Y1, .7)
    lit_slab("Gold", [(-.42, -3.15), (.42, -3.15), (.24, 2.6), (-.24, 2.6)], Y1, .6, .1)
    for z, r in ((-3.0, .55), (-1.2, .42), (.6, .4), (2.2, .6)): spun(p, "Ivory", (0, 3.55, z - .14), (0, 3.55, z + .14), [(0, r), (.5, r * 1.15), (1, r)], 16)
    for s in (1, -1):
        lit_pipe([(0, 3.62, 2.25), (s * 1.3, 3.62, 2.62), (s * 2.6, 3.62, 2.35), (s * 3.45, 3.62, 2.05)], .2)
        spun(p, "Ivory", (s * 3.45, 3.3, 2.05), (s * 3.45, 4.0, 2.05), [(0, .34), (.6, .36), (1, .18)], 16)
        for dx in (-1.15, 1.15): pipe(p, "Gold", [(s * 3.45, 3.72, 1.85), (s * 3.45 + dx, 3.72, -.75)], lambda t: .075 + .035 * (int(t * 22) % 2), 6, 6)
        pipe(p, "Gold", [(s * 3.45, 3.72, 1.85), (s * 3.45, 3.62, -.75)], lambda t: .06 + .03 * (int(t * 22) % 2), 6, 6)
        pan = [(s * 3.45 + math.cos(a) * 1.35, -.8 + math.sin(a) * .9) for a in [math.pi + math.pi * i / 10 for i in range(11)]]
        lit_slab("Gold", pan, Y1, .72, .15); p.slab("Ivory", FR(Y1 + .7), [(x, z * 1.0) for x, z in [(s * 3.45 - 1.45, -.86), (s * 3.45 + 1.45, -.86), (s * 3.45 + 1.45, -.66), (s * 3.45 - 1.45, -.66)]], .18, .05)
        for k in (-.55, 0, .55): pipe(p, "Accent", [(s * 3.45 + k * 1.3, 3.84, -.95), (s * 3.45 + k, 3.82, -1.5 + abs(k) * .3)], .07, 6, 1)
        # the laurel that climbs both sides
        stem = [P(5.0, -math.pi / 2 + s * a * D2R, 3.0) for a in (8, 40, 75, 110, 145)]
        pipe(p, "Accent", stem, lambda t: .14 - .08 * t, 8, 6); pipe(ln, "Glow", [(q.x, 2.84, q.z) for q in stem], .22, 6, 6)
        for i in range(11):
            a = -math.pi / 2 + s * (16 + i * 12.5) * D2R; tg = Vector((-math.sin(a), 0, math.cos(a))) * s; nr = Vector((math.cos(a), 0, math.sin(a)))
            for side in (1, -1):
                o = P(5.0, a, 3.02 + .03 * side); d = (tg + nr * side * .55).normalized(); u = Vector((-d.z, 0, d.x)); L = 1.15 - i * .035
                f = frame(o, u, d); f = f if u.cross(d).y > 0 else frame(o, -u, d)
                p.slab("Gold", f, [(0, 0), (.27, L * .35), (.2, L * .7), (0, L), (-.2, L * .7), (-.27, L * .35)], .26, .09)
    # the pointer of the balance and the star above
    lit_slab("Ivory", [(-.16, 2.75), (.16, 2.75), (.34, 3.45), (0, 4.45), (-.34, 3.45)], Y1 + .25, .45, .12)
    for i in range(8):
        a = TAU * i / 8; L = .95 if i % 2 == 0 else .6
        lit_slab("Gold", [(-math.cos(a) * r - (-math.sin(a)) * h, 4.6 + math.sin(a) * r + math.cos(a) * h) for r, h in ((0, -.17), (L, 0), (0, .17))], Y1 + .2, .3, .05) if i not in (6,) else None
    # ---- the collar: eight loose pieces of the ring that holds the blank, white outside, reeded steel inside
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8; h = 18.5 * D2R; q = b.node(f"collar{i}", (0, 0, 0), None, .06); A0, A1 = a - h, a + h
        sector(q, "Detail", 6.98, 7.5, A0 + .03, A1 - .03, 2.15, 4.0, .1, 8)
        for k in range(9): aa = A0 + .08 + (A1 - A0 - .16) * k / 8; spun(q, "Detail", P(7.0, aa, 2.25), P(7.0, aa, 3.9), [(0, .08), (.1, .13), (.9, .13), (1, .08)], 6)
        sector(q, "Primary", 7.55, 8.38, A0, A1, 2.0, 3.85, .24, 8); sector(q, "Hardware", 7.4, 7.65, A0 + .02, A1 - .02, 1.75, 3.6, .06, 8)
        sector(q, "Accent", 8.1, 8.42, A0 + .015, A1 - .015, 3.7, 4.12, .08, 8); sector(q, "Accent", 7.5, 7.68, A0 + .015, A1 - .015, 3.7, 4.05, .05, 8)
        gl = b.node(f"slot{i}"); sector(gl, "Glow", 7.82, 7.96, a - .13, a + .13, 3.7, 3.93, .03, 6)
        for e in (-1, 1):
            c = a + e * .245; q.bolt(frame(P(7.9, c, 3.82), (-1, 0, 0), Z), 0, 0, 0, .2, "Gold")
            sector(q, "Accent", 7.3, 8.5, a + e * h - .035, a + e * h + .035, 2.3, 3.5, .07, 1)
            sector(q, "Hardware", 8.3, 8.45, c - .06, c + .06, 2.3, 3.3, .04, 2)
        sector(q, "Gold", 8.3, 8.48, a - .09, a + .09, 2.45, 3.3, .05, 3)
        for k in (-1, 0, 1): sector(q, "Hardware", 8.42, 8.52, a + k * .045 - .012, a + k * .045 + .012, 2.6, 3.15, .01, 1)
    # ---- the broken halo: a second, thin ring that has burst, three arcs to a side, each with a line of light
    for i, (mid, half, r) in enumerate(((-27, 8.0, 10.55), (0, 14.0, 11.45), (27, 8.0, 10.55), (153, 8.0, 10.55), (180, 14.0, 11.45), (207, 8.0, 10.55))):
        a = mid * D2R; h = half * D2R; q = b.node(f"ray{i}", (0, 0, 0), None, .04)
        sector(q, "Accent", r - .42, r + .42, a - h, a + h, 2.6, 3.15, .14, 10); sector(q, "Primary", r - .24, r + .24, a - h + .035, a + h - .035, 3.1, 3.36, .06, 10)
        gl = b.node(f"rayglow{i}"); sector(gl, "Glow", r - .06, r + .06, a - h + .06, a + h - .06, 3.33, 3.44, .02, 10)
        for e in (-1, 1):
            spun(q, "Gold", P(r, a + e * h, 2.45), P(r, a + e * h, 3.55), [(0, .25), (.3, .55), (.7, .55), (1, .25)], 8); spun(q, "Ivory", P(r, a + e * h, 3.5), P(r, a + e * h, 3.75), [(0, .24), (1, .08)], 8)
        if half > 10:
            for k in (-1, 0, 1): # a tongue of three short points that looks in at the die
                aa = a + k * .1; L = .95 if k == 0 else .6
                q.slab("Gold", FR(2.75), [(-math.cos(aa + .03) * (r - .35), math.sin(aa + .03) * (r - .35)), (-math.cos(aa) * (r - .35 - L), math.sin(aa) * (r - .35 - L)), (-math.cos(aa - .03) * (r - .35), math.sin(aa - .03) * (r - .35))][::1], .3, .05)
    # ---- the sides: guide posts with return springs, and armored cheeks with the press's gauges
    for s in (1, -1):
        for t in (1, -1):
            c = Vector((s * 9.9, 0, t * 5.3))
            spun(p, "Hardware", c + yv(-2.7), c + yv(-1.9), [(0, 1.35), (.6, 1.3), (1, 1.05)], 24); spun(p, "Detail", c + yv(-2.0), c + yv(1.9), [(0, .55), (1, .55)], 20)
            spring(p, c + yv(-1.9), c + yv(.3), .92, 5, .17, "Detail", None); spun(p, "Gold", c + yv(.35), c + yv(1.5), [(0, .9), (.1, 1.08), (.3, 1.08), (.35, .88), (.85, .84), (1, .7)], 24)
            spun(p, "Hardware", c + yv(1.8), c + yv(2.25), [(0, .78), (.7, .76), (1, .5)], 24); p.bolt(frame(c + yv(2.25), (-1, 0, 0), Z), 0, 0, 0, .3, "Detail")
            for k in range(4): aa = TAU * k / 4 + .78; p.bolt(frame(c + Vector((math.cos(aa) * 1.0, -1.95, math.sin(aa) * 1.0)), (-1, 0, 0), Z), 0, 0, 0, .15, "Detail")
        o = box(-1.35, -2.9, 1.35, 2.9, .7); f = FR(-2.6) @ Matrix.Translation((-s * 10.25, 0, 0))
        p.slab("Hardware", f, inset(o, -.14), .8, .12); p.slab("Primary", f @ Matrix.Translation((0, 0, .7)), o, 1.0, .25); p.band("Accent", f @ Matrix.Translation((0, 0, .7)), o, .25, .45, 1.0, .12)
        gauge(p, frame((s * 10.25, -.7, 1.35), (-1, 0, 0), Z), .8, "Gold", "Ivory", .9 if s > 0 else 2.0)
        label(p, FR(-.88) @ Matrix.Translation((-s * 10.25, -.55, 0)), 1.7, .8, "Gold", 3, 5 + s)
        for k in range(3): p.slab("Hardware", FR(-.95) @ Matrix.Translation((-s * 10.25, -1.45 - .34 * k, 0)), box(-.75, -.09, .75, .09, .05), .14, .03)
        for z in (2.45, -2.45):
            for x in (-.75, .75): p.rivet(FR(-.9), -s * 10.25 + x, z, 0, .15, False)
        # oil lines from the cheek into the die
        for t in (1, -1): braid(p, [(s * 10.6, -1.0, t * 2.7), (s * 10.3, .6, t * 3.5), (s * 8.6, .5, t * 3.3), (s * 6.0, -.1, t * 2.1)], .17, "Gold", "Hardware")
        # vents down the outer face
        for k in range(5): p.slab("Hardware", frame((s * 11.62, -1.55, -1.6 + .8 * k), Y, Z) if s > 0 else frame((-11.62, -1.55, -1.6 + .8 * k), (0, -1, 0), Z), box(-.6 if s > 0 else -.6, -.14, .6, .14, .06), .14, .03)
    # seals of red wax with ribbons under them, at the foot of the die shoe
    for s in (1, -1):
        c = Vector((s * 6.3, -1.75, -6.5))
        for k in (-.35, .35): p.slab("Red", FR(-2.0), [(-s * 6.3 + k - .28, -6.6), (-s * 6.3 + k + .28, -6.6), (-s * 6.3 + k * 2.2 + .24, -8.15), (-s * 6.3 + k * 2.2, -7.85), (-s * 6.3 + k * 2.2 - .24, -8.15)], .16, .04)
        spun(p, "Red", c - yv(.35), c + yv(.25), [(0, .95), (.3, 1.05), (.7, .98), (1, .8)], 14); tube(p, "Gold", [(-1.55, .5), (-1.55, .68), (-1.4, .68), (-1.4, .5)], 24, Matrix.Translation((s * 6.3, 0, -6.5))); spun(p, "Gold", c + yv(.2), c + yv(.45), [(0, .3), (1, .15)], 4)
    # a crest plate over the top and under the die with tally marks
    for t in (1, -1):
        f = FR(-2.55) @ Matrix.Translation((0, t * 7.15, 0))
        p.slab("Hardware", f, box(-3.4, -.6, 3.4, .6, .3), .9, .12)
        for k in range(11): p.slab("Gold", f @ Matrix.Translation((-2.75 + .55 * k, 0, .88)), box(-.1, -.36, .1, .36, .04), .14, .03)
        for x in (-3.15, 3.15): p.bolt(f @ Matrix.Translation((x, 0, .9)), 0, 0, 0, .22, "Detail")
    # the back: white plates, a bolted boss, feed lines
    for s_ in (1, -1):
        for t_ in (1, -1):
            o = [(s_ * 2.4, t_ * 5.6), (s_ * 7.9, t_ * 5.6), (s_ * 7.9, t_ * 6.4), (s_ * 7.0, t_ * 7.2), (s_ * 2.4, t_ * 7.2)]; o = o if s_ * t_ < 0 else o[::-1]
            p.slab("Primary", frame((0, -3.75, 0), X, Z), o, .4, .1); p.slab("Accent", frame((0, -3.9, 0), X, Z), box(min(s_ * 3, s_ * 7), min(t_ * 6.0, t_ * 6.25), max(s_ * 3, s_ * 7), max(t_ * 6.0, t_ * 6.25)), .2, .04)
            for x in (3.0, 5.0, 7.0): p.bolt(frame((0, -4.0, 0), X, Z), s_ * x, t_ * 6.75, 0, .2, "Detail")
            braid(p, [(s_ * 2.2, -3.75, t_ * 2.4), (s_ * 4.2, -3.95, t_ * 3.9), (s_ * 6.0, -3.85, t_ * 4.4), (s_ * 7.2, -3.4, t_ * 4.6)], .24, "Gold", "Hardware")
        for k in range(7): p.slab("Detail", frame((s_ * 10.0, -4.0, -1.8 + .6 * k), X, Z), box(-1.1, -.13, 1.1, .13, .06), .2, .04)
        label(p, frame((s_ * 6.9, -3.95, 0), X, Z), 1.8, 1.4, "Gold", 4, 9)
    b.spots["face"] = 3.0
    b.shine = dict(Primary=(.3, .34), Secondary=(.55, .34), Accent=(.92, .27), Detail=(.92, .25), Gold=(.95, .24), Ivory=(.25, .36), Red=(.2, .4), Hardware=(.65, .45), Copper=(.9, .3))


    return b
