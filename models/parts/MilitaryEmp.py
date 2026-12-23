"""MilitaryEmp, "Jammer". Jammer, rarity 5: an army jamming station. A finned amplifier block on shock mounts, spiral antennas on three sides and on a mast, four paddle antennas, a wave screen. The mech is at -z"""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(Primary="#48551f", Secondary="#b09256", Accent="#d9861c", Hardware="#141416", Detail="#868c89", Foam="#3c4440", Copper="#d8823f", Gold="#e6b64a", Red="#c3341c", Ivory="#2c3326")
MESHES = {
    # the light on the spiral antenna on top turns
    "Glow.HaloA": [("sp3", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void", "Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#fff0c8"


def signal(point, _facing):
    """Green on the screen and its lamps, amber on the antennas."""
    if abs(point.x) < 2.5 and point.y > 3.2 and point.z < -0.1:
        return (0.25, 1.0, 0.45)
    return (1.0, 0.68, 0.2)


SHADES = {"Glow": signal}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("MilitaryEmp", (14, 14, 14), PAINTS, MESHES); p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
    FZ = lambda z: frame((0, 0, z), X, Y)
    # ---- foot, four rubber shock mounts, the deck under the block
    p.slab("Hardware", FZ(-7), box(-4.7, -4.7, 4.7, 4.7, 1.5), .65, .14)
    for x in (-1, 1):
        for y in (-1, 1):
            for a in ((3.9, 2.0), (2.0, 3.9)): p.bolt(FLAT, x * a[0], y * a[1], -6.38, .26)
            spun(p, "Detail", (x * 2.9, y * 2.9, -6.4), (x * 2.9, y * 2.9, -6.15), [(0, 1.05), (1, .95)], 20)
            spun(p, "Hardware", (x * 2.9, y * 2.9, -6.2), (x * 2.9, y * 2.9, -5.35), [(0, .7), (.15, .95), (.3, .65), (.45, .92), (.6, .65), (.75, .92), (1, .7)], 20)
            spun(p, "Gold", (x * 2.9, y * 2.9, -5.38), (x * 2.9, y * 2.9, -5.05), [(0, .72), (1, .72)], 6)
    p.slab("Detail", FZ(-5.35), box(-3.75, -3.75, 3.75, 3.75, 1.2), .3, .07)
    # ---- the amplifier block: olive, corners cut off, with a tan band and a deck on top
    p.slab("Primary", FZ(-5.1), box(-3.45, -3.45, 3.45, 3.45, 1.1), 5.7, .2)
    for z in (-5.0, .05): p.slab("Hardware", FZ(z), box(-3.62, -3.62, 3.62, 3.62, 1.15), .36, .08)
    p.slab("Secondary", FZ(.55), box(-3.95, -3.95, 3.95, 3.95, 1.35), .55, .12)
    p.slab("Hardware", FZ(1.08), box(-3.0, -3.0, 3.0, 3.0, 1.1), .16, .04)
    for x in (-1, 1):
        for y in (-1, 1):
            for a in ((3.45, 1.7), (1.7, 3.45)): p.bolt(FLAT, x * a[0], y * a[1], 1.1, .24)
        for k in (-1.0, 0, 1.0): p.rivet(FZ(0), x * 3.65, k * 1.6, 1.12, .12); p.rivet(FZ(0), k * 1.6, x * 3.65, 1.12, .12)
    # ---- cooling fins on the four cut corners, clamped by a bar
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1)
        p.slab("Hardware", face(e * 3.9 + Vector((0, 0, -2.3)), t, Vector(Z), e), box(-.95, -2.5, .95, 2.5, .15), .35, .08)
        for k in range(12):
            z = -4.55 + k * .39
            p.slab("Foam", frame(e * 4.15 + Vector((0, 0, z)), t, e), [(-.98, -.1), (.98, -.1), (.98, .7), (.62, 1.15), (-.62, 1.15), (-.98, .7)], .15, .035)
        p.slab("Primary", face(e * 5.27 + Vector((0, 0, -2.3)), t, Vector(Z), e), box(-.22, -2.55, .22, 2.55, .1), .3, .07)
        for z in (-4.5, -2.3, -.1): p.bolt(face(e * 5.55 + Vector((0, 0, z)), t, Vector(Z), e), 0, 0, 0, .17)
    # ---- a spiral antenna: a bracket, a cup, a bolted rim, a dark board with two copper arms. i numbers its glowing traces
    ants = []
    def spiral(i, c, e, R=2.75, depth=2.55, backed=True):
        c, e = Vector(c), Vector(e).normalized(); u = Vector(Z) if abs(e.z) < .9 else Vector(Y); t = u.cross(e).normalized(); u = e.cross(t)
        at = lambda d: c + e * d
        if backed:
            p.slab("Secondary", frame(at(-.05), t, u), box(-1.9, -2.3, 1.9, 2.3, .6), .35, .08)
            for x in (-1.45, 1.45):
                for y in (-1.85, 1.85): p.bolt(frame(at(.3), t, u), x, y, 0, .2)
        spun(p, "Hardware", at(.2), at(depth - 1.3), [(0, 1.25), (.5, 1.25), (.6, 1.05), (1, 1.05)], 24)
        spun(p, "Primary", at(depth - 1.4), at(depth - .2), [(0, 1.2), (.15, 1.55), (.75, R - .15), (1, R)], 40)
        spun(p, "Hardware", at(depth - .55), at(depth - .35), ring(R - .5, R + .05, .2, .04), 40)
        spun(p, "Primary", at(depth - .25), at(depth + .42), ring(R - .42, R + .18, .67, .14), 40)
        spun(p, "Secondary", at(depth - .2), at(depth + .06), [(0, R - .38), (1, R - .38)], 40)
        spun(p, "Ivory", at(depth), at(depth + .12), [(0, R - .5), (1, R - .5)], 40)
        for k in range(12):
            a = TAU * k / 12 + TAU / 24; q = at(depth + .42) + (t * math.cos(a) + u * math.sin(a)) * (R - .12); p.bolt(frame(q, t, u), 0, 0, 0, .15)
        for k in range(6): # gussets behind the cup
            a = TAU * k / 6 + .25; o = t * math.cos(a) + u * math.sin(a); w = e.cross(o)
            p.slab("Detail", face(c + e * 0 + w * -.09, e, o, w), [(.3, 1.0), (depth - .35, 1.0), (depth - .3, R - .1), (depth - .9, R - .55)], .18, .04)
        g = b.node(f"sp{i}", tuple(at(depth + .24)))
        for arm in (0, 1):
            pts = []; n = 60
            for k in range(n + 1):
                s = k / n; rr_ = .42 + (R - 1.0) * s; a = arm * math.pi + s * TAU * 1.75; pts.append(t * math.cos(a) * rr_ + u * math.sin(a) * rr_)
            pipe(p, "Copper", [at(depth + .14) + q for q in pts], .17, 6, 1)
            pipe(g, "Glow", [q + e * .02 for q in pts], .075, 6, 1)
        spun(p, "Gold", at(depth + .1), at(depth + .55), [(0, .42), (.5, .42), (.55, .28), (1, .2)], 6)
        spun(g, "Glow", e * .32, e * .42, [(0, .13), (1, .1)], 10)
        ants.append([list(at(depth + .45)), list(e), R])
    spiral(0, (3.45, 0, -2.3), (1, 0, 0)); spiral(1, (-3.45, 0, -2.3), (-1, 0, 0)); spiral(2, (0, -3.45, -2.3), (0, -1, 0))
    # ---- the front: the wave screen in a bezel with handles, knobs, switches and sockets under it
    def FY(x, z, d=3.45): return face((x, d, z), Vector(X), Vector(Z), Vector(Y))
    p.slab("Secondary", FY(0, -.95), box(-2.95, -1.75, 2.95, 1.55, .45), .55, .12)
    for x0, y0, x1, y1 in ((-2.6, .92, 2.6, 1.3), (-2.6, -1.5, 2.6, -1.1), (-2.6, -1.1, -2.18, .92), (2.18, -1.1, 2.6, .92)): p.slab("Hardware", FY(0, -.95, 3.9), box(x0, y0, x1, y1, .1), .6, .1)
    for x in (-2.38, 2.38):
        for z in (-2.25, .15): p.bolt(FY(x, z, 4.5), 0, 0, 0, .15)
    p.slab("Hardware", FY(0, -.95, 3.9), box(-2.2, -1.12, 2.2, .95), .12, .02)
    g = b.node("screen", (0, 4.12, -1.04))
    # a calm wave on a dark screen, over a few thin grid lines and a row of level bars
    pipe(g, "Glow", [(-2.1 + 4.2 * k / 48, .02, .08 + .44 * math.sin((-2.1 + 4.2 * k / 48) * 3.3)) for k in range(49)], .085, 4, 1)
    for z_ in (-.5, .65): pipe(g, "Glow", [(-2.15, -.02, z_), (2.15, -.02, z_)], .02, 3, 1)
    for x_ in (-1.45, -.72, 0, .72, 1.45): pipe(g, "Glow", [(x_, -.02, -.95), (x_, -.02, .85)], .02, 3, 1)
    for k in range(17): h_ = .12 + .3 * abs(math.sin(k * 2.3)); pipe(g, "Glow", [(-1.95 + .244 * k, .02, -.95), (-1.95 + .244 * k, .02, -.95 + h_)], .06, 3, 1)
    pipe(p, "Hardware", [(-2.4, 4.4, .42), (-2.4, 5.0, .55), (2.4, 5.0, .55), (2.4, 4.4, .42)], .16, 8, 1) # hood bar over the screen
    p.slab("Primary", frame((-2.7, 3.45, .36), X, (0, 1, -.12)), box(0, 0, 5.4, 1.35, .4), .18, .05)
    p.slab("Primary", FY(0, -3.9), box(-2.9, -1.1, 2.9, 1.1, .4), .45, .1)
    for x, r_ in ((-2.0, .55), (-.6, .4)):
        spun(p, "Hardware", (x, 3.85, -3.6), (x, 4.55, -3.6), [(0, r_), (.2, r_ * 1.05), (1, r_ * .82)], 20); spun(p, "Detail", (x, 4.53, -3.6), (x, 4.62, -3.6), [(0, r_ * .55), (1, r_ * .5)], 16); p.slab("Ivory" if x > 0 else "Gold", FY(x, -3.6 + r_ * .35, 4.6), box(-.06, -.2, .06, .2), .08, .02)
    for x in (.45, 1.05, 1.65):
        spun(p, "Detail", (x, 3.9, -3.45), (x, 4.2, -3.45), [(0, .22), (1, .2)], 6); spun(p, "Red" if x < 1 else "Detail", (x, 4.15, -3.45), (x, 4.65, -3.15), [(0, .09), (1, .15)], 8)
    g = b.node("lamps")
    for x in (.45, 1.05, 1.65): spun(p, "Hardware", (x, 3.9, -4.35), (x, 4.1, -4.35), [(0, .24), (1, .24)], 12); spun(g, "Glow", (x, 4.08, -4.35), (x, 4.24, -4.35), [(0, .16), (.6, .15), (1, .08)], 10)
    for x, z in ((2.35, -3.4), (2.35, -4.45), (-2.2, -4.55), (-1.2, -4.55)): spun(p, "Gold", (x, 3.9, z), (x, 4.45, z), [(0, .36), (.3, .36), (.35, .27), (1, .27)], 8); spun(p, "Hardware", (x, 4.4, z), (x, 4.5, z), [(0, .14), (1, .14)], 8)
    stripes(p, FY(-.45, -4.6, 3.92), 1.0, .42, 4, "Accent", "Hardware")
    # ---- the mast and its spiral antenna on top
    spun(p, "Hardware", (0, 0, 1.1), (0, 0, 1.5), [(0, 1.5), (1, 1.3)], 8)
    spun(p, "Detail", (0, 0, 1.4), (0, 0, 3.0), [(0, .75), (.2, .75), (.22, .55), (.55, .55), (.57, .8), (.72, .8), (.74, .55), (1, .55)], 24)
    for k in range(8): p.bolt(FLAT, math.cos(TAU * k / 8) * 1.1, math.sin(TAU * k / 8) * 1.1, 1.45, .15)
    spiral(3, (0, 0, 2.5), (0, 0, 1), 2.45, 2.0, False)
    # ---- four paddle antennas at the corners: a strut, a tan panel in an olive frame, copper teeth of different widths, a lamp on the tip
    g = b.node("tips"); tips = []
    for i in range(4):
        a = TAU * i / 4 + TAU / 8; e, t = P2(a, 1), P2(a + math.pi / 2, 1); up = (Vector(Z) + e * .16).normalized(); n = t.cross(up).normalized(); n = n if n.dot(e) > 0 else -n
        base = e * 3.7 + Vector((0, 0, 1.1)); c = e * 4.3 + Vector((0, 0, 4.15)); f = face(c, t, up, n)
        p.slab("Hardware", frame(base - Vector((0, 0, .05)), t, e), box(-.8, -.55, .8, .55, .2), .35, .08)
        spun(p, "Detail", base, c - up * 2.0 - n * .15, [(0, .36), (.3, .36), (.32, .26), (1, .24)], 12)
        pipe(p, "Hardware", [base + t * .55 - e * .5, e * 3.2 + t * .5 + Vector((0, 0, 2.6)), c - n * .45 + t * .4], .13, 7, 4)
        out = [(-1.0, -2.3), (1.0, -2.3), (1.45, -1.7), (1.45, 1.7), (1.0, 2.3), (-1.0, 2.3), (-1.45, 1.7), (-1.45, -1.7)]
        p.slab("Secondary", f, out, .4, .1); p.band("Primary", f, out, .06, .36, .4, .2)
        p.slab("Primary", f @ Matrix.Translation((0, 0, -.18)), [(x * .72, y * .8) for x, y in out], .24, .07)
        p.slab("Ivory", f @ Matrix.Translation((0, 0, .36)), [(-1.05, -1.7), (1.05, -1.7), (.55, 1.7), (-.55, 1.7)], .1, .02)
        for x in (-.14, .14): p.slab("Copper", f @ Matrix.Translation((x, 0, .42)), box(-.07, -1.8, .07, 1.8), .14, .02)
        y = -1.55; w = 1.0; k = 0
        while y < 1.6:
            for x, side_ in ((-.14, -1 if k % 2 else 1), (.14, 1 if k % 2 else -1)): p.slab("Copper", f @ Matrix.Translation((x, y + (.11 if x > 0 else -.11), .42)), box(min(0, side_ * w), -.08, max(0, side_ * w), .08), .13, .02)
            y += .2 + .34 * w; w *= .84; k += 1
        for k in range(6):
            for s_ in (1, -1): p.rivet(f, s_ * 1.22, -1.55 + k * .6, .6, .09)
        for y in (-1.95, 1.95): p.bolt(f, 0, y, .4, .2)
        for y in (-.9, .2, 1.3): p.slab("Hardware", f @ Matrix.Translation((0, y, -.3)), box(-.85, -.13, .85, .13, .05), .14, .03)
        spun(p, "Gold", c - n * .2 - up * .9, c - n * .75 - up * .9, [(0, .3), (.5, .3), (.55, .2), (1, .2)], 8)
        spun(p, "Hardware", c + up * 2.2 + n * .2, c + up * 2.6 + n * .2, [(0, .34), (1, .28)], 10); spun(g, "Glow", c + up * 2.58 + n * .2, c + up * 2.9 + n * .2, [(0, .22), (.6, .2), (1, .05)], 10)
        tips.append(list(c + up * 2.75 + n * .2))
        # coax from a socket on the deck
        s_ = P2(a - .42, 3.0, 1.2); spun(p, "Gold", s_, s_ + Vector((0, 0, .4)), [(0, .3), (.6, .3), (.65, .22), (1, .22)], 8)
        pipe(p, "Hardware", [s_ + Vector((0, 0, .3)), s_ + Vector((0, 0, 1.3)) + e * .3, c - n * 1.3 - up * 1.5 - t * .3, c - n * .7 - up * .9], .17, 7, 5)
    # ---- coax loops from the deck down to the side antennas
    for i, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, -1))):
        e = Vector((dx, dy, 0)); t = Vector((-dy, dx, 0))
        for s_ in (1, -1):
            a0 = e * 3.2 + t * s_ * 1.1 + Vector((0, 0, 1.2)); a1 = e * 4.7 + t * s_ * 1.7 + Vector((0, 0, .9)); a2 = e * 4.55 + t * s_ * 1.35 + Vector((0, 0, -.55))
            pipe(p, "Hardware", [a0, a0 + Vector((0, 0, .65)) + e * .5, a1, a2], .2, 8, 5); fitting(p, a0 - Vector((0, 0, .1)), (0, 0, 1), .17, "Gold"); fitting(p, a2, a1 - a2, .17, "Gold")
    label(p, face((1.0, 3.2, 1.25), Vector(X), Vector(Y), Vector(Z)), 1.3, .6, "Gold", 3, 5)
    b.spots["ants"] = ants; b.spots["tips"] = tips
    b.shine = dict(Foam=(.55, .5), Primary=(.3, .42), Secondary=(.3, .45), Accent=(.3, .35), Detail=(.85, .3), Hardware=(.55, .45), Copper=(.95, .3), Gold=(.95, .26), Red=(.3, .35), Ivory=(.3, .5))


    return b
