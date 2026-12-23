"""RiotEmp, "StunBaton". Stun Baton, rarity 4: the business end of a giant riot baton. Foot, ribbed grip, a capacitor bank behind four windows, a yellow collar and a crown of four electrodes. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#34363e", Secondary="#f4b40c", Accent="#878e98", Hardware="#141416", Detail="#9aa2ad", Red="#c3271c", Copper="#d8823f", Ivory="#e9e4d8", Gold="#d2a648")
MESHES = {
    # the light that stands in the eight capacitors rises and falls
    "Glow.LampA": [(f"cap{i}", ("Glow",)) for i in range(8)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red", "Detail", "Ivory", "Rock"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8fd2ff"


def charge(point, _facing):
    """Blue charge with paler clouds in it."""
    s = 0.5 + 0.5 * noise.noise(point * 1.4) + 0.3 * noise.noise(point * 3.1)
    s = min(1, max(0, (s - 0.3) / 0.45))
    return (0.04 + 0.45 * s * s, 0.22 + 0.5 * s, 0.82 + 0.18 * s)


SHADES = {"Glow": charge}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("RiotEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    def zl(q, ch, prof, n=40, o=0.0, caps=True):
        q.loft(ch, FLAT, [[(math.cos(TAU * i / n + o) * r, math.sin(TAU * i / n + o) * r, z) for i in range(n)] for z, r in prof], caps)
    def zr(q, ch, z0, z1, r0, r1, n=40, c=.14, o=0.0):
        pr = [(z0, r0), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0)]; zl(q, ch, pr + pr[:1], n, o, False)
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
    def side(a, r, z): e = P2(a, 1); return face(e * r + Vector((0, 0, z)), P2(a + math.pi / 2, 1), Vector(Z), e)
    # ---- foot: an octagon plate with bolts, a second plate and a lip
    zl(p, "Hardware", [(-7, 5.3), (-6.85, 5.6), (-6.3, 5.6), (-6.15, 5.3)], 8, TAU / 16)
    zl(p, "Detail", [(-6.2, 4.6), (-5.95, 4.6), (-5.85, 4.4)], 32)
    zl(p, "Hardware", [(-5.9, 3.9), (-5.45, 3.9), (-5.3, 3.3)], 32)
    for i in range(8): p.bolt(FLAT, math.cos(TAU * i / 8) * 5.0, math.sin(TAU * i / 8) * 5.0, -6.17, .27)
    # ---- grip: a dark core with fat rubber rings and two steel bands
    zl(p, "Hardware", [(-5.8, 2.9), (-3.0, 2.9)], 32)
    for k, z in enumerate((-5.25, -4.62, -3.99)):
        zr(p, "Primary", z, z + .46, 2.8, 3.75, 36, .18)
    zr(p, "Detail", -5.55, -5.33, 2.8, 3.55, 36, .05); zr(p, "Detail", -3.45, -3.1, 2.8, 3.6, 36, .08)
    for i in range(4): # gussets from the foot to the bank, with a bolt at both ends
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1); f = face(t * -.3, e, Vector(Z), t)
        p.slab("Secondary", f, [(3.5, -6.15), (5.15, -6.15), (5.15, -5.6), (4.75, -3.4), (4.75, -3.0), (3.6, -3.0), (3.6, -5.6)], .6, .12)
        for x, z in ((4.55, -5.7), (4.2, -3.45)): p.bolt(face(t * .3 + e * x + Vector((0, 0, z)), e, Vector(Z), t), 0, 0, 0, .2); p.bolt(face(t * -.3 + e * x + Vector((0, 0, z)), e, Vector(Z), -t), 0, 0, 0, .2)
    # ---- the capacitor bank: two octagon flanges, four heavy corner posts, four windows
    for z0, z1 in ((-3.45, -2.8), (.5, 1.05)):
        zl(p, "Primary", [(z0, 5.0), (z0 + .14, 5.35), (z1 - .14, 5.35), (z1, 5.0)], 8, TAU / 16)
        for i in range(16): p.rivet(side(TAU * (i + .5) / 16, 4.96 if i % 2 else 4.96, (z0 + z1) / 2), 0, 0, 0, .12)
    zl(p, "Hardware", [(-2.85, 1.5), (.55, 1.5)], 24)
    for z in (-2.3, -1.5, -.7, .1): zr(p, "Copper", z, z + .24, 1.4, 1.8, 28, .06)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab("Hardware", side(a, 2.0, -1.15), box(-.55, -1.75, .55, 1.75, .1), 2.5, .1)
        p.slab("Primary", side(a, 4.45, -1.15), box(-1.05, -1.95, 1.05, 1.95, .3), .75, .14)
        for z in (-2.55, -1.85, -.45, .25): p.slab("Hardware", side(a, 5.15, z), box(-.9, -.13, .9, .13, .08), .26, .06)
        p.slab("Secondary", side(a, 5.15, -1.15), box(-.72, -.38, .72, .38, .12), .3, .07)
        for x in (-.45, .45): p.bolt(side(a, 5.45, -1.15), x, 0, 0, .17)
    for i in range(4): # windows: a white frame with a gap behind it, bolts in the corners and a brass plate under it
        a = TAU * i / 4; f = side(a, 4.35, -1.15)
        for x0, y0, x1, y1 in ((-1.9, 1.42, 1.9, 1.72), (-1.9, -1.72, 1.9, -1.42), (-1.9, -1.42, -1.62, 1.42), (1.62, -1.42, 1.9, 1.42)): p.slab("Accent", f, box(x0, y0, x1, y1, .08), .5, .09)
        for x in (-1.7, 1.7):
            for y in (-1.5, -.5, .5, 1.5): p.bolt(f, x * 1.03, y * 1.04, .5, .12)
        for x in (): p.slab("Hardware", f @ Matrix.Translation((x, 0, -.35)), box(-.1, -1.35, .1, 1.35), .3, .04)
    # eight capacitors, two behind each window: a clear tube between steel caps, filling with light
    caps = []
    for i in range(8):
        a = TAU * (i // 2) / 4 + (-1 if i % 2 == 0 else 1) * .215; c = P2(a, 3.45); x, y = c.x, c.y
        for z0, z1 in ((-2.85, -2.4), (.1, .55)): spun(p, "Detail", (x, y, z0), (x, y, z1), [(0, .5), (.15, .64), (.85, .64), (1, .5)], 16)
        spun(p, "Copper", (x, y, .5), (x, y, .75), [(0, .24), (1, .2)], 6)
        for k in range(3): u = P2(a + math.pi + (k - 1) * .9, .66); spun(p, "Hardware", (x + u.x, y + u.y, -2.45), (x + u.x, y + u.y, .15), [(0, .06), (1, .06)], 6)
        spun(p, "Red", (x, y, -.02), (x, y, .12), [(0, .58), (.2, .7), (.8, .7), (1, .58)], 16)
        q = b.node(f"cap{i}", (x, y, -2.4)); q.turned("Glow", (0, 0, 0), (0, 0, 1), [(0, .66), (1.7, .66)], 16); caps.append([x, y, -2.4])
    # ---- the yellow collar with warning stripes
    zl(p, "Hardware", [(.9, 4.6), (1.25, 4.6)], 8, TAU / 16)
    zl(p, "Secondary", [(1.15, 5.55), (1.4, 5.95), (2.4, 5.95), (2.65, 5.55), (2.65, 4.5)], 8, TAU / 16)
    for i in range(8):
        a = TAU * i / 8; f = side(a, 5.48, 1.9)
        if i % 2: stripes(p, f @ Matrix.Translation((0, 0, .02)), 3.3, .95, 6, "Secondary", "Hardware")
        else:
            p.slab("Hardware", f, box(-1.35, -.55, 1.35, .55, .18), .22, .06)
            for x in (-.95, .95): p.bolt(f, x, 0, .2, .22)
            p.slab("Detail", f, box(-.45, -.3, .45, .3, .1), .34, .06); p.slab("Red", f @ Matrix.Translation((0, 0, .3)), [(-.16, .2), (.14, .04), (0, .02), (.16, -.2), (-.14, -.03), (0, -.01)], .1, .02)
        for x in (-1.9, 1.9): p.rivet(f, x, .5, 0, .11); p.rivet(f, x, -.5, 0, .11)
    # ---- the head: a ribbed black neck and a steel end flange
    zl(p, "Hardware", [(2.6, 3.3), (3.2, 3.3)], 32)
    for i in range(20):
        a = TAU * (i + .5) / 20; p.slab("Primary", side(a, 3.2, 2.95), box(-.28, -.32, .28, .32, .08), 1.0, .1)
    zr(p, "Detail", 3.2, 3.65, 1.0, 4.9, 48, .12); zl(p, "Hardware", [(3.3, 4.3), (3.75, 4.3), (3.85, 4.1)], 48)
    for i in range(16):
        a = TAU * (i + .5) / 16
        if i % 4 in (1, 2): p.bolt(FLAT, math.cos(a) * 3.85, math.sin(a) * 3.85, 3.83, .2)
    # ---- four electrodes: a white ribbed insulator, a brass nut and a blunt steel tip that leans out
    tips = []
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1); cg = b.node(f"tipglow{i}"); lo = P2(a, 2.95, 3.75); d = (e * .25 + Vector((0, 0, 1))).normalized(); at = lambda s: lo + d * s
        spun(p, "Hardware", at(-.1), at(.3), [(0, 1.35), (1, 1.2)], 20)
        spun(p, "Ivory", at(.25), at(1.1), [(0, .7), (.12, 1.12), (.3, 1.12), (.42, .7), (.55, 1.0), (.73, 1.0), (.85, .66), (1, .66)], 24)
        spun(p, "Gold", at(1.08), at(1.5), [(0, .82), (.2, 1.02), (.8, 1.02), (1, .82)], 6)
        spun(p, "Detail", at(1.45), at(3.7), [(0, .66), (.5, .62), (.52, .9), (.6, 1.0), (.82, 1.0), (.92, .84), (.98, .55), (1, .25)], 24)
        for s_ in (1.7, 2.02): spun(p, "Copper", at(s_), at(s_ + .16), [(0, .62), (.3, .8), (.7, .8), (1, .62)], 24)
        spun(p, "Hardware", at(2.3), at(2.45), [(0, .75), (.5, .92), (1, .75)], 24); spun(p, "Hardware", at(2.72), at(2.87), [(0, .75), (.5, .92), (1, .75)], 24); spun(cg, "Glow", at(2.45), at(2.72), [(0, .7), (1, .7)], 24)
        spun(p, "Hardware", at(3.12), at(3.24), [(0, .92), (.5, 1.04), (1, .9)], 24)
        spun(p, "Copper", at(3.62), at(3.82), [(0, .46), (.6, .42), (1, .28)], 6)
        tips.append([list(at(1.8) - e * .65), list(at(3.25) - e * .9)])
        p.hose([P2(a + .34, 1.6, 3.8), P2(a + .2, 2.2, 4.55), lo + Vector((0, 0, .85)) + t * .75 - e * .1], .22, "Red")
    b.spots["tips"] = tips; b.spots["caps"] = caps
    spun(p, "Hardware", (0, 0, 3.7), (0, 0, 4.3), [(0, 1.5), (.6, 1.45), (1, 1.1)], 8)
    cg = b.node("coreglow"); ng = b.node("neckglow")
    for k in range(4):
        z = 4.3 + k * .46; spun(p, "Ivory", (0, 0, z), (0, 0, z + .2), [(0, .7), (.3, 1.0 - k * .07), (.7, 1.0 - k * .07), (1, .7)], 24); spun(cg, "Glow", (0, 0, z + .2), (0, 0, z + .46), [(0, .68 - k * .05), (1, .68 - k * .05)], 24)
    spun(p, "Copper", (0, 0, 6.14), (0, 0, 6.55), [(0, .62), (.4, .66), (.75, .48), (1, .12)], 20)
    for i in range(4): a = TAU * i / 4; u = P2(a, .9); pipe(p, "Detail", [(u.x, u.y, 4.1), (u.x, u.y, 6.0), (u.x * .5, u.y * .5, 6.45)], .08, 6, 2)
    zl(ng, "Glow", [(2.66, 3.38), (3.18, 3.38), (3.18, 3.34), (2.66, 3.34)], 40, 0, False)
    # ---- things on the four posts: two gauges, a safety switch and a rating plate; thick cables from the collar down to the grip
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        for s, ch in ((-1, "Red"), (1, "Secondary")):
            pts = [P2(a + s * .1, 4.9, 1.1), P2(a + s * .2, 5.85, .5), P2(a + s * .25, 5.9, -1.2), P2(a + s * .2, 5.3, -3.1), P2(a + s * .12, 3.9, -4.3)]
            pipe(p, "Hardware" if s < 0 else "Primary", pts, .26, 8, 5); fitting(p, pts[0] + e * .25, pts[1] - pts[0], .2, ch); fitting(p, pts[-1], pts[-2] - pts[-1], .2, ch)
    gauge(p, side(TAU / 8, 5.55, -.1), .66, "Detail"); gauge(p, side(TAU * 5 / 8, 5.55, -.1), .66, "Detail", "Ivory", 2.0)
    for a in (TAU * 3 / 8, TAU * 7 / 8):
        f = side(a, 5.4, 0); p.slab("Secondary", f, box(-.7, -.55, .7, .55, .14), .45, .08); spun(p, "Red", f @ Vector((0, 0, .4)), f @ Vector((0, .35, 1.15)), [(0, .2), (.75, .18), (1, .3)], 10)
        for x in (-.45, .45): p.bolt(f, x, -.25, .45, .12)
        label(p, side(a, 5.2, -2.2), 1.4, .75, "Gold", 3, int(a * 9))
    b.shine = dict(Primary=(.15, .55), Secondary=(.35, .34), Accent=(.3, .35), Detail=(.9, .27), Hardware=(.6, .45), Red=(.3, .35), Copper=(.95, .3), Ivory=(.05, .3), Gold=(.95, .28))


    return b
