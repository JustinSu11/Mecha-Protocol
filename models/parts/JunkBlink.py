"""JunkBlink, "FuseBox". Fuse Box, rarity 1. An old fuse cabinet, door hanging open, half bypassed with a wrench. The mech is at -z, the open face looks +y, the meter is on the back"""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(Primary="#5f8f72", Secondary="#3d5a4c", Accent="#e3b233", Hardware="#141416", Detail="#c3c6ca", Copper="#e08348", Red="#c42a1d", Gold="#e6bb4c", Ivory="#efe9da", Foam="#2f73c4", Rock="#2e2b33")
MESHES = {
    "Detail.HaloA": [("disk", None)],
    "Primary": [("*", ("Primary", "Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc867"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("JunkBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V_ = Vector
    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=.14): q.slab(ch, frame((0, 0, z0), (1, 0, 0), (0, 1, 0)), box(x0, y0, x1, y1, c), z1 - z0, min(c, (z1 - z0) / 3, .14), True)
    FR = lambda x, y, z: frame((x, y, z), (-1, 0, 0), (0, 0, 1)); BK = lambda x, y, z: frame((x, y, z), (1, 0, 0), (0, 0, 1))
    RS = lambda x, y, z: frame((x, y, z), (0, 1, 0), (0, 0, 1)); LS = lambda x, y, z: frame((x, y, z), (0, -1, 0), (0, 0, 1)); TP = lambda x, y, z: frame((x, y, z), (1, 0, 0), (0, 1, 0))
    def disc(q, ch, a, b_, r, n=28, c=.1): a, b_ = V_(a), V_(b_); L = (b_ - a).length; k = min(c / L, .3); spun(q, ch, a, b_, [(0, r - c), (k, r), (1 - k, r), (1, r - c)], n)
    x0, x1, y0, y1, z0, z1 = -5.4, 4.0, -3.2, 1.0, -5.2, 5.4; xm = (x0 + x1) / 2
    # ---- foot: a dark plate with bolts, two angle brackets and a shock spring under the cabinet
    bx(p, "Hardware", -6.2, 5.4, -4.6, 2.6, -7, -6.45, .9); bx(p, "Secondary", -4.8, 3.6, -3.4, 1.4, -6.5, -6.0, .5)
    for x in (-5.4, 4.6):
        for y in (-3.7, -1, 1.7): p.bolt(TP(x, y, -6.45), 0, 0, 0, .3)
    for x in (-4.3, 2.9):
        for y in (-2.6, .5): disc(p, "Hardware", (x, y, -6.1), (x, y, -5.1), .55, 14); coil(p, "Detail", (x, y, -6.0), (x, y, -5.25), .7, 3, .13)
    # ---- the cabinet: back, four walls, a lip around the opening with rivets
    bx(p, "Primary", x0, x1, y0, y0 + .4, z0, z1); bx(p, "Primary", x0, x0 + .42, y0, y1, z0, z1); bx(p, "Primary", x1 - .42, x1, y0, y1, z0, z1)
    bx(p, "Primary", x0, x1, y0, y1, z1 - .42, z1); bx(p, "Primary", x0, x1, y0, y1, z0, z0 + .42)
    for q_ in [(x0 - .15, x0 + .62, z0 - .15, z1 + .15), (x1 - .62, x1 + .15, z0 - .15, z1 + .15), (x0 + .6, x1 - .6, z1 - .62, z1 + .15), (x0 + .6, x1 - .6, z0 - .15, z0 + .62)]:
        bx(p, "Secondary", q_[0], q_[1], y1 - .1, y1 + .28, q_[2], q_[3], .1)
    for i in range(9): z = z0 + .5 + i * (z1 - z0 - 1) / 8; [p.rivet(FR(x, y1 + .28, z), 0, 0, 0, .15) for x in (x0 + .22, x1 - .22)]
    for i in range(1, 7): x = x0 + .2 + i * (x1 - x0 - .4) / 7; [p.rivet(FR(x, y1 + .28, z), 0, 0, 0, .15) for z in (z0 + .22, z1 - .22)]
    # corner irons on the eight corners
    for x in (x0, x1):
        for z in (z0, z1):
            s = 1 if x == x0 else -1; t = 1 if z == z0 else -1
            for y in (y0 - .02,):
                f = BK(x, y, z); p.slab("Hardware", f, [(0, 0), (s * 1.5, 0), (s * 1.5, t * .45), (s * .45, t * 1.5), (0, t * 1.5)] if s * t > 0 else [(0, 0), (0, t * 1.5), (s * .45, t * 1.5), (s * 1.5, t * .45), (s * 1.5, 0)], .2, .05); p.bolt(f, s * .42, t * .42, .2, .17)
    # ---- inside: a slate board with its own screws
    bx(p, "Rock", x0 + .5, x1 - .5, -1.7, -1.3, z0 + .5, z1 - .5, .2)
    for x in (x0 + .9, x1 - .9):
        for z in (z0 + .9, 0, z1 - .9): p.bolt(FR(x, -1.3, z), 0, 0, 0, .18)
    # bus bars: two copper straps down the sides of the board
    for x in (-4.35, 2.95):
        bx(p, "Copper", x - .3, x + .3, -1.35, -.85, z0 + .6, z1 - .6, .1)
        for z in (-4, -2.4, -.9, 1.0, 2.6, 4.1): p.bolt(FR(x, -.85, z), 0, 0, 0, .2); bx(p, "Ivory", x - .48, x + .48, -1.5, -1.2, z - .55, z - .3, .05)
    # ---- top: the big knife switch, pulled half open. Porcelain base, copper jaws, two blades, a red bar handle
    for s in (-1, 1):
        x = xm + s * 1.55; bx(p, "Ivory", x - .85, x + .85, -1.35, -.55, 1.35, 4.75, .28)
        for z in (1.85, 4.2): bx(p, "Copper", x - .55, x + .55, -.6, -.28, z - .35, z + .35, .07); p.bolt(FR(x - s * .3, -.28, z), 0, 0, 0, .17)
        for dx in (-.26, .26): bx(p, "Copper", x + dx - .09, x + dx + .09, -.35, .45, 3.95, 4.45, .03)   # the jaws
        disc(p, "Detail", (x - .45, .0, 1.85), (x + .45, .0, 1.85), .34, 12); bx(p, "Copper", x - .3, x + .3, -.4, .1, 1.6, 2.1, .06)
        a = V_((x, 0, 1.85)); d = V_((0, math.sin(.62), math.cos(.62))); n_ = V_((0, d.z, -d.y))
        p.slab("Copper", frame(a - V_((.08, 0, 0)), d, n_), box(0, -.28, 2.65, .28, .2), .16, .04)
        for k in (.7, 1.7): p.rivet(RS(x + .08, 0, 0), (d * k).y, 1.85 + (d * k).z, 0, .1)
    end = V_((0, 0, 1.85)) + V_((0, math.sin(.62), math.cos(.62))) * 2.65
    disc(p, "Rock", (xm - 1.95, end.y, end.z), (xm + 1.95, end.y, end.z), .24, 12)
    disc(p, "Red", (xm - .95, end.y, end.z), (xm + .95, end.y, end.z), .46, 16, .16)
    for k in (-.5, 0, .5): hoop(p, "Hardware", -.07, .07, .4, .52, .02, 16, along((xm + k, end.y, end.z), (xm + k, end.y, end.z + 1), (0, 1, 0)) if False else frame((xm + k, end.y, end.z), (0, 1, 0), (1, 0, 0)) @ Matrix.Rotation(0, 4, "Z"))
    # ---- middle: the big glass cartridge fuse, the one that still works, in spring clips on a porcelain block
    FZ, FY = -.05, .35
    bx(p, "Ivory", xm - 2.9, xm + 2.9, -1.35, -.8, FZ - 1.0, FZ + 1.0, .3)
    for s in (-1, 1):
        x = xm + s * 2.25
        disc(p, "Gold", (x - .5, FY, FZ), (x + .5, FY, FZ), .86, 28, .14); disc(p, "Copper", (x - .62, FY, FZ), (x - .42, FY, FZ), .95, 28, .05); disc(p, "Copper", (x + .42, FY, FZ), (x + .62, FY, FZ), .95, 28, .05)
        for k in (-1, 1): pipe(p, "Copper", [(x, -.85, FZ + k * .55), (x, -.2, FZ + k * 1.02), (x, FY + .25, FZ + k * 1.0), (x, FY + .8, FZ + k * .72)], .17, 8, 4)
        disc(p, "Detail", (x + s * .5, FY, FZ), (x + s * .92, FY, FZ), .3, 6, .05)
        for k in (-.7, .7): p.bolt(FR(x + k * .8, -.8, FZ + .7 * (1 if k > 0 else -1)), 0, 0, 0, .15)
    gl = b.node("jar", (0, 0, 0))
    for x in (-1.6, 1.6): hoop(p, "Gold", -.09, .09, .72, .86, .03, 24, frame((xm + x, FY, FZ), (0, 0, 1), (1, 0, 0)))
    fu = b.node("fuse", (0, 0, 0)); wire = [(xm - 1.75, FY, FZ)] + [(xm - 1.2 + i * .4, FY + (.18 if i % 2 else -.18), FZ + (.3 if i % 2 else -.3)) for i in range(7)] + [(xm + 1.75, FY, FZ)]
    pipe(fu, "Glow", wire, .11, 8, 1)
    for q_ in wire[1:-1:2]: fu.ball("Glow", q_, .17, 8)
    # ---- below: six plug fuses, screwed into porcelain sockets; one is burnt, one is missing
    for j, z in enumerate((-2.2, -3.95)):
        for i, x in enumerate((xm - 2.0, xm, xm + 2.0)):
            bx(p, "Ivory", x - .85, x + .85, -1.35, -.75, z - .8, z + .8, .35)
            spun(p, "Ivory", (x, -.8, z), (x, -.25, z), [(0, .78), (.8, .74), (1, .6)], 24)
            if (i, j) == (2, 1):
                hoop(p, "Gold", -.25, -.05, .3, .56, .05, 20, frame((x, 0, z), (1, 0, 0), (0, 0, 1))); disc(p, "Hardware", (x, -.3, z), (x, -.2, z), .32, 12, .02); continue
            spun(p, "Gold", (x, -.27, z), (x, .15, z), [(0, .56), (.2, .62), (.35, .54), (.5, .62), (.65, .54), (.8, .62), (1, .58)], 24)
            spun(p, "Ivory" if (i + j) % 3 else "Red", (x, .14, z), (x, .62, z), [(0, .66), (.3, .68), (.75, .6), (1, .44), (.98, .3), (.8, .28)], 24)
            disc(p, "Hardware" if (i, j) == (0, 0) else "Foam", (x, .4, z), (x, .56, z), .3, 16, .03)
            for k in range(10): a = TAU * k / 10; p.rivet(FR(x, .5, z), math.cos(a) * .66, math.sin(a) * .66, -.1, .07, True)
        label(p, FR(xm - 1.0, -1.22, z - .9), .9, .34, "Accent", 1, j)
    # ---- the bypass: a wrench laid across the bus bar and a fuse, tied on with wire
    A, B = V_((-4.4, 1.45, -.95)), V_((1.5, 1.55, -4.0)); d = (B - A).normalized(); up = V_((0, 1, 0)); side = d.cross(up).normalized()
    f = frame(A, d, side); L = (B - A).length
    p.slab("Detail", f, [(.7, -.27), (L - .8, -.36), (L - .8, .36), (.7, .27)], .3, .08, True)
    for o, s, r in ((0, 1, .95), (L, -1, 1.1)):
        pts = [(o + s * math.cos(a) * r, math.sin(a) * r) for a in [math.radians(38 + 284 * i / 16) for i in range(17)]] + [(o + s * math.cos(a) * r * .46, math.sin(a) * r * .46) for a in [math.radians(322 - 284 * i / 10) for i in range(11)]]
        if s < 0: pts = pts[::-1]
        p.slab("Detail", f @ Matrix.Translation((0, 0, -.02)), pts, .36, .09, True)
    for k in (2.0, 2.3): p.slab("Hardware", f, box(k, -.3, k + .1, .3), .36, .02, True)
    for k in (.95, 1.08, 1.21, 1.34, 1.47): c = A + d * k; coil(p, "Copper", c - d * .06, c + d * .06, .42, 1, .07, 6, 14, k * 9)
    pipe(p, "Copper", [A + d * 1.0, (-4.6, .2, -2.3), (-4.35, -.8, -2.5)], .11, 6, 5)
    # ---- the nest of wires: every one starts and ends on a screw
    def w(ch, pts, r=.17):
        P = pipe(p, ch, pts, r, 8, 6)
        for e, i in ((P[0], 1), (P[-1], -2)): t = (P[i] - e).normalized(); spun(p, "Gold", e, e + t * .5, [(0, r * 1.5), (.7, r * 1.5), (1, r * 1.1)], 8)
    w("Red", [(-4.35, -.8, 4.1), (-4.9, .5, 3.0), (-4.6, 1.3, 1.2), (-3.6, .9, .7), (xm - 2.3, .1, 1.1)])
    w("Accent", [(-4.35, -.8, 2.6), (-3.6, .2, 2.3), (-3.9, 1.0, -.4), (-4.7, 1.5, -2.7), (-3.4, 1.1, -3.3), (xm - 2.0, -.3, -2.9)])
    w("Foam", [(2.95, -.8, 4.1), (3.4, .6, 3.0), (2.0, 1.2, 1.6), (2.5, 1.0, .3), (xm + 2.6, .2, -.8), (xm + 2.0, -.4, -1.6)])
    w("Red", [(2.95, -.8, 1.0), (3.6, .8, -.4), (3.2, 1.7, -2.8), (1.8, 1.4, -3.0), (xm + .6, .0, -2.1)])
    w("Hardware", [(2.95, -.8, -2.4), (2.4, .2, -3.1), (1.2, .9, -3.5), (.3, .2, -4.8), (-.9, -.8, -4.8)], .2)
    w("Accent", [(2.95, -.8, -4.0), (2.2, .3, -4.8), (.6, 1.5, -5.0), (-1.6, 2.1, -6.0), (-3.4, 1.6, -5.9), (-4.35, -.6, -4.6)])
    w("Ivory", [(xm, -.6, 1.3), (-2.2, .4, 1.15), (-3.0, .1, -.6), (-2.8, -.6, -1.4)], .13)
    w("Foam", [(2.95, -.8, 2.6), (2.6, .3, 4.6), (.5, .5, 4.9), (-1.0, -.4, 4.9)], .13)
    # tape wraps and a tag on a string
    for c in ((-4.62, 1.45, -2.55), (3.45, 1.5, -1.9)): disc(p, "Hardware", (c[0], c[1], c[2] - .3), (c[0], c[1], c[2] + .3), .27, 10)
    pipe(p, "Detail", [(3.2, 1.75, -2.8), (3.3, 2.0, -3.3)], .05, 5)
    p.slab("Accent", FR(3.3, 2.0, -4.0), [(-.45, -.6), (.45, -.6), (.45, .45), (.15, .75), (-.15, .75), (-.45, .45)], .1, .02); [bx(p, "Hardware", 3.05, 3.55, 2.06, 2.13, -4.4 + k * .3, -4.3 + k * .3, .01) for k in range(3)]
    # ---- the door: hinged on the right edge, swung open and sagging
    hx, hy = x1 + .05, y1 + .2; th = math.radians(125); du = V_((-math.cos(th), math.sin(th), -.035)).normalized(); W = 4.95
    df = frame((hx, hy, 0), du, (0, 0, 1)); nin = (df.to_3x3() @ V_((0, 0, 1)))   # du x z
    outer = -1 if nin.x > 0 else 1   # which side of the door looks away from the cabinet's middle
    def on(s, u, z, h): return frame(V_((hx, hy, z)) + du * u + nin * h, du if s > 0 else -du, (0, 0, 1))
    sag = Matrix.Translation((hx, hy, -3.9)) @ Matrix.Rotation(math.radians(6.5) * (1 if du.cross(V_((0, 0, 1))).dot(nin) < 0 else -1), 4, nin) @ Matrix.Translation((-hx, -hy, 3.9))
    with p.placed(sag):
        p.slab("Primary", df @ Matrix.Translation((0, 0, -.18)), box(.15, z0 + .1, W, z1 - .25, .45), .36, .1, True)
        for s in (1, -1):
            g_ = on(s, W / 2, 0, s * .18)
            p.band("Secondary", g_, box(-W / 2 + .35, z0 + .55, W / 2 - .35, z1 - .7, .4), 0, .45, 0, .16)
            for i in range(6):
                for z in (z0 + .77, z1 - .92): p.rivet(g_, -W / 2 + .9 + i * (W - 1.8) / 5, z, .16, .12)
        g_ = on(1, W / 2, 0, .18)   # the side that faces the board when shut: the circuit card
        p.slab("Ivory", g_, box(-2.2, -.6, 2.2, 3.7, .2), .1, .02)
        for i in range(9): y = -.2 + i * .42; p.slab("Hardware", g_, box(-1.8, y, -1.8 + 1.2 + (i * 7 % 5) * .28, y + .1), .15, .01); p.slab("Red" if i % 3 == 0 else "Foam", g_, box(1.35, y - .04, 1.75, y + .18), .14, .01)
        for x, y in ((-2.0, 3.5), (2.0, 3.5), (-2.0, -.4), (2.0, -.4)): p.bolt(g_, x, y, .1, .13)
        label(p, on(1, W / 2, -2.4, .2), 3.2, 1.3, "Accent", 3, 5)
        for k in (0, 1): p.slab("Hardware", g_, box(-2.0 + k * .9, -4.3, -1.35 + k * .9, -3.6, .2), .25, .05)
        g2 = on(-1, W / 2, 0, -.18)   # outside: a yellow warning sign with a bolt, louvres
        p.slab("Accent", g2, [(-1.9, .6), (1.9, .6), (0, 3.9)], .14, .04)
        p.slab("Hardware", g2 @ Matrix.Translation((0, 0, .12)), [(-.1, 3.1), (.45, 3.1), (.05, 2.1), (.55, 2.1), (-.45, .9), (-.15, 1.85), (-.55, 1.85)], .08, .01)
        p.vent(on(-1, W / 2, -2.3, -.18), 3.6, 2.6, 6, "Secondary")
        disc(p, "Hardware", tuple(V_((hx, hy, -.3)) + du * (W - .55) - nin * .7), tuple(V_((hx, hy, -.3)) + du * (W - .55) + nin * .55), .4, 14); bx_ = V_((hx, hy, -.3)) + du * (W - .55) - nin * .75
        pipe(p, "Detail", [bx_, bx_ - nin * .25 + V_((0, 0, -1.0))], .16, 8)
    for z in (-3.9, .1, 4.1):
        if z > 4: p.slab("Hardware", RS(x1, .2, z), box(-.9, -.5, .5, .1, .2), .14, .04); disc(p, "Detail", (hx, hy, z - .3), (hx + .35, hy + .3, z + .35), .2, 8); continue
        disc(p, "Hardware", (hx, hy, z - .65), (hx, hy, z + .65), .34, 14); disc(p, "Detail", (hx, hy, z + .65), (hx, hy, z + .85), .26, 8); p.slab("Hardware", RS(x1, .2, z), box(-.9, -.5, .9, .5, .2), .14, .04); [p.bolt(RS(x1 + .14, .2 + k, z), 0, 0, 0, .14) for k in (-.55, .2)]
    # ---- the +x side: louvres, a clamp and a conduit that runs round to the back
    p.vent(RS(x1, -1.7, 1.9), 2.4, 3.6, 8, "Secondary"); label(p, RS(x1, -1.7, -1.4), 2.2, 1.3, "Accent", 3, 2)
    # ---- the -x side: the outside lever on its toothed quadrant, a red grip
    p.slab("Secondary", LS(x0, -1.1, .3), box(-1.7, -3.4, 1.7, 3.4, .6), .32, .08); [p.bolt(LS(x0 - .32, -1.1, .3), a, c, 0, .2) for a in (-1.25, 1.25) for c in (-2.9, 2.9)]
    piv = V_((x0 - .55, -1.1, -.3)); disc(p, "Hardware", (x0 - .3, piv.y, piv.z), (x0 - 1.0, piv.y, piv.z), .85, 24); disc(p, "Detail", (x0 - 1.0, piv.y, piv.z), (x0 - 1.25, piv.y, piv.z), .34, 6)
    for i in range(13): a = math.radians(30 + i * 10); m = LS(x0 - .32, piv.y, piv.z) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((1.75, 0, 0)); p.slab("Hardware", m, box(-.2, -.1, .2, .1), .3, .03)
    hd = V_((-.12, .62, .78)).normalized(); e_ = piv + V_((-.35, 0, 0)) + hd * 4.3
    pipe(p, "Detail", [piv + V_((-.35, 0, 0)), e_], .26, 10, 1); disc(p, "Red", tuple(e_ - hd * .2), tuple(e_ + hd * 1.5), .52, 16, .18)
    for k in (.2, .55, .9): hoop(p, "Hardware", -.05, .05, .45, .57, .02, 16, along(tuple(e_ + hd * k), tuple(e_ + hd * (k + 1))) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    stripes(p, LS(x0 - .32, -1.1, -2.4), 2.6, .7, 5)
    # ---- the free end: a conduit head with three porcelain spool insulators and the wires that come in
    bx(p, "Secondary", x0 + .7, x1 - .7, -2.8, .3, z1 - .05, z1 + .35, .5)
    for x in (x0 + 1.1, x1 - 1.1):
        for y in (-2.4, -.1): p.bolt(TP(x, y, z1 + .35), 0, 0, 0, .22)
    for i, x in enumerate((-3.6, -.9, 1.9)):
        bx(p, "Hardware", x - .7, x + .7, -1.9, -.5, z1 + .3, z1 + .55, .2)
        spun(p, "Ivory", (x, -1.2, z1 + .5), (x, -1.2, z1 + 1.65), [(0, .45), (.15, .72), (.32, .72), (.45, .46), (.6, .72), (.78, .72), (1, .4)], 24)
        disc(p, "Detail", (x, -1.2, z1 + 1.6), (x, -1.2, z1 + 1.85), .22, 6)
        pipe(p, ("Red", "Hardware", "Foam")[i], [(x, -1.2, z1 + 1.15), (x + .55, -1.8, z1 + 1.2), (x + .4, -3.3, z1 + .9), (x * .7, -4.2, z1 - .6), (x * .55 - .5, -3.4, z1 - 1.4)], .2, 8, 6)
        hoop(p, "Copper", -.12, .12, .4, .58, .03, 16, frame((x, -1.2, z1 + 1.1), (1, 0, 0), (0, 1, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    p.vent(TP(xm, .42, z1 + .02), 6.2, .9, 2, "Hardware")
    # ---- the back: the electricity meter in its glass, two conduits with couplings, clamps and a rating plate
    M = V_((xm, y0, 1.1))
    disc(p, "Secondary", M, M + V_((0, -.55, 0)), 3.1, 48, .14); boltring(p, M + V_((0, -.55, 0)), (1, 0, 0), (0, 0, 1), 2.75, 10, .2)
    hoop(p, "Detail", -1.15, -.5, 2.05, 2.45, .12, 48, frame(M, (1, 0, 0), (0, 0, 1)) @ Matrix.Rotation(0, 4, "Z")) if False else tube(p, "Detail", [(-.5, 2.05), (-.5, 2.42), (-.95, 2.42), (-1.1, 2.28), (-1.1, 2.05)], 48, Matrix.Translation(M))
    disc(p, "Ivory", M + V_((0, -.55, 0)), M + V_((0, -.68, 0)), 2.1, 40, .02)
    for i in range(5):
        cx = -1.2 + i * .6; f = BK(M.x + cx, y0 - .68, M.z + .75)
        disc(p, "Hardware", (M.x + cx, y0 - .66, M.z + .75), (M.x + cx, y0 - .74, M.z + .75), .27, 14, .01); p.slab("Red", f @ Matrix.Rotation(i * 1.7, 4, "Z") @ Matrix.Translation((0, 0, .07)), [(-.04, -.05), (.22, 0), (-.04, .05)], .03, .003)
    label(p, BK(M.x, y0 - .68, M.z - 1.35), 1.9, .6, "Accent", 2, 9)
    for i in range(20): a = math.radians(-20 + i * 11.5); p.slab("Hardware", BK(M.x, y0 - .68, M.z) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((1.82, 0, 0)), box(-.14, -.035, .14, .035), .04, .003)
    dk = b.node("disk", (M.x, y0 - .95, M.z - .35)); disc(dk, "Detail", (0, -.06, 0), (0, .06, 0), 1.25, 36, .03); dk.slab("Red", frame((0, -.07, 0), (1, 0, 0), (0, 0, 1)), box(.6, -.2, 1.2, .2), .03, .003); disc(dk, "Hardware", (0, -.2, 0), (0, .1, 0), .2, 8, .02)
    for x in (-4.3, 2.9):
        spun(p, "Detail", (x, y0 - .6, z0 - 1.0), (x, y0 - .6, z1 - .8), [(0, .42), (1, .42)], 16)
        for z in (z0 - .9, -3.2, .3, 3.6): disc(p, "Hardware", (x, y0 - .6, z), (x, y0 - .6, z + .5), .62, 8, .08)
        for z in (-2.0, 2.1): bx(p, "Secondary", x - .9, x + .9, y0 - 1.1, y0 - .02, z, z + .45, .12); [p.bolt(BK(x + k, y0 - 1.1, z + .22), 0, 0, 0, .14) for k in (-.66, .66)]
        pipe(p, "Detail", [(x, y0 - .6, z1 - .9), (x, y0 - .55, z1 - .2), (x, y0 + .5, z1 - .1)], .42, 16, 4)
    bx(p, "Hardware", xm - 2.4, xm + 2.4, y0 - .7, y0, -4.5, -2.4, .4); label(p, BK(xm - .7, y0 - .7, -3.45), 2.4, 1.4, "Gold", 4, 3)
    for k in range(3): disc(p, ("Red", "Ivory", "Foam")[k], (xm + .9 + k * .55, y0 - .7, -3.45), (xm + .9 + k * .55, y0 - 1.0, -3.45), .22, 10, .05)
    w("Hardware", [(xm - 1.6, y0 - .4, -4.5), (xm - 1.8, y0 - 1.0, -5.6), (xm - .5, y0 - .9, -6.4)], .3); w("Red", [(xm + 1.4, y0 - .4, -4.5), (xm + 1.9, y0 - 1.1, -5.5), (xm + 2.4, y0 - .2, -6.4)], .24)
    for q_ in (p,):
        chips(q_, 40, 3, "Primary", .5)
    b.shine = dict(Primary=(.35, .42), Secondary=(.4, .45), Accent=(.3, .42), Hardware=(.65, .42), Detail=(.9, .3), Copper=(.9, .3), Gold=(.9, .28), Red=(.25, .35), Ivory=(.05, .28), Foam=(.25, .4), Rock=(.2, .6))
    b.spots.update(jaws=[[xm - 1.55, .1, 4.2], [xm + 1.55, .1, 4.2]], blade=[[xm - 1.55, end.y, end.z], [xm + 1.55, end.y, end.z]], core=[xm, .35, -.05], disk=[M.x, y0 - .95, M.z - .35])


    # The lever and the open door come in a little, so that the part stays in its block.
    for _, part, at, _turn in b.nodes:
        for mesh in part.mesh.values():
            for v in mesh.verts:
                x = v.co.x + at.x
                if abs(x) > 4.5:
                    v.co.x = math.copysign(4.5 + (abs(x) - 4.5) * .82, x) - at.x

    return b
