"""SalvageBlink, "Slingshot". Slingshot, rarity 2. Three straps cut from truck tires pull from a ring of welded axles to a steel cradle, drawn back by a ratchet winch. The mech is at -z, it shoots towards +z"""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(Primary="#b04a2b", Secondary="#232127", Accent="#f2b324", Hardware="#161518", Detail="#c9c6c1", Gold="#d9a84a", Red="#c4271c", Ivory="#e9e2cf", Copper="#c77a44", Foam="#77727e")
MESHES = {
    "Accent.Slide": [("cradle", None)],
    "Glow.Slide": [("core", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Hardware": [("*", ("Hardware", "Void", "Secondary", "Foam"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock", "Accent", "Gold", "Copper", "Red"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#9cec36"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def heart(point, _facing):
    """The hub in the cradle churns: dark green lanes, bright clouds and thin pale veins. The arrows glow evenly."""
    if point.xy.length > 1.9 or not -2 < point.z < 2:
        return 1.0
    cloud = 0.5 + 0.5 * noise.noise(point * 1.25 + noise.noise_vector(point * 0.8) * 1.4)
    vein = max(0, 1 - abs(noise.noise(point * 1.9)) / 0.12)
    hot = min(1, max(0, (cloud - 0.36) / 0.3))
    return (0.04 + 0.6 * hot**2 + 0.6 * vein, 0.12 + 0.78 * hot**2 + 0.5 * vein, 0.03 + 0.3 * hot**2 + 0.6 * vein)


SHADES = {"Glow": heart}


def build():
    b = Remake("SalvageBlink", (14, 14, 14), PAINTS, MESHES); p = b.main
    V_ = Vector
    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=.14): q.slab(ch, frame((0, 0, z0), (1, 0, 0), (0, 1, 0)), box(x0, y0, x1, y1, c), z1 - z0, min(c, (z1 - z0) / 3, .14), True)
    def disc(q, ch, a, b_, r, n=28, c=.1): a, b_ = V_(a), V_(b_); L = (b_ - a).length; k = min(c / L, .3); spun(q, ch, a, b_, [(0, r - c), (k, r), (1 - k, r), (1, r - c)], n)
    rad = lambda deg: V_((math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0))
    UP = V_((0, 0, 1)); P2 = lambda deg, r, z: rad(deg) * r + UP * z
    RZ, RR, HZ = 5.5, 6.25, -.55
    # ---- foot: an octagon of dark plate, a second plate with a wheel flange, bolts
    oct_ = [(math.cos(math.radians(22.5 + 45 * i)) * 6.6, math.sin(math.radians(22.5 + 45 * i)) * 6.6) for i in range(8)]
    p.slab("Hardware", frame((0, 0, -7), (1, 0, 0), (0, 1, 0)), oct_, .55, .14, True)
    p.slab("Primary", frame((0, 0, -6.5), (1, 0, 0), (0, 1, 0)), [(x * .78, y * .78) for x, y in oct_], .35, .1, True)
    for i in range(8): p.bolt(frame((0, 0, -6.45), (1, 0, 0), (0, 1, 0)), oct_[i][0] * .9, oct_[i][1] * .9, 0, .3)
    boltring(p, (0, 0, -6.15), (1, 0, 0), (0, 1, 0), 4.3, 12, .18, .26)
    # ---- the ring: six truck axles welded end to end
    C = [P2(30 + 60 * i, RR, RZ) for i in range(6)]
    for i in range(6):
        a, c = C[i], C[(i + 1) % 6]; d = (c - a).normalized(); L = (c - a).length; m = (a + c) / 2; out = V_((m.x, m.y, 0)).normalized()
        spun(p, "Primary", a, c, [(0, .5), (.1, .5), (.11, .72), (.16, .72), (.17, .5), (.3, .44), (.7, .44), (.83, .5), (.84, .72), (.89, .72), (.9, .5), (1, .5)], 20)
        for t in (.26, .74):   # spring seats with their U bolts
            q = a.lerp(c, t); p.slab("Hardware", frame(q - UP * .72, d, out), box(-.45, -.62, .45, .62, .12), .28, .06, True)
            for k in (-.28, .28):
                pipe(p, "Detail", [q + d * k - out * .5 - UP * .75, q + d * k - out * .52 + UP * .1, q + d * k + UP * .6, q + d * k + out * .52 + UP * .1, q + d * k + out * .5 - UP * .75], .09, 6, 3)
                for s in (-.5, .5): spun(p, "Gold", q + d * k + out * s - UP * .98, q + d * k + out * s - UP * .72, [(0, .15), (1, .15)], 6)
        for t in (.04, .96):
            q = a.lerp(c, t); bead(p, [q + (out * math.cos(TAU * k / 8) + UP * math.sin(TAU * k / 8)) * .54 for k in range(9)], .08, "Detail", 2)
        if i in (2, 4):   # the differential still sits on two of them
            q = m; spun(p, "Primary", q - d * 1.25, q + d * 1.25, [(0, .46), (.15, .9), (.32, 1.2), (.68, 1.2), (.85, .9), (1, .46)], 24)
            hoop(p, "Hardware", -.14, .14, .8, 1.38, .05, 28, frame(q, out.cross(UP), out) @ Matrix.Identity(4)) if False else None
            disc(p, "Hardware", q + out * .9, q + out * 1.28, .92, 24); boltring(p, q + out * 1.28, d, UP, .7, 10, .11); disc(p, "Accent", q + out * 1.28, q + out * 1.45, .32, 8, .04)
        elif i == 1: label(p, frame(m + out * .5 - UP * .05, d if d.cross(UP).dot(out) > 0 else -d, UP), 1.9, .85, "Ivory", 3, i)
        else: stripes(p, frame(m + out * .45, d if d.cross(UP).dot(out) > 0 else -d, UP), 2.2, .62, 4)
        # corner: a wheel hub with its studs, standing up
        spun(p, "Hardware", a - UP * .75, a + UP * .75, [(0, .78), (.1, .95), (.9, .95), (1, .78)], 24)
        disc(p, "Primary", a + UP * .72, a + UP * 1.0, .82, 24); boltring(p, a + UP * 1.0, (1, 0, 0), (0, 1, 0), .58, 6, .12); disc(p, "Detail", a + UP * .95, a + UP * 1.3, .26, 10, .06)
    # ---- three legs under the bands: two tubes, a truck leaf spring, gussets and braces
    PR = RR * .866
    for i, a in enumerate((0, 180, 270)):
        u = rad(a); t = V_((-u.y, u.x, 0)); top = P2(a, (PR if a != 270 else PR + .15) - .15, RZ - .6); bot = P2(a, 5.0, -6.2)
        spun(p, "Primary", bot, top, [(0, .66), (1, .54)], 20)
        for k in (.05, .3, .56, .93): q = bot.lerp(top, k); spun(p, "Hardware", q, q + (top - bot).normalized() * .4, [(0, .74), (.2, .86), (.8, .86), (1, .74)], 20); boltring(p, q + u * .8, t, UP, .3, 3, .09)
        q = bot.lerp(top, .44); label(p, frame(q - u * .66, -t, UP), 1.0, .7, "Accent", 2, i)
        for k in range(3):   # leaf spring on the outer side
            pts = [bot.lerp(top, s) + u * (.55 + k * .2 + math.sin(math.pi * s) * .55) for s in [.08 + k * .07 + (.84 - k * .14) * j / 10 for j in range(11)]]
            p.bent("Hardware" if k % 2 else "Detail", pts, [.62] * 11, .18, t)
        for k in (.3, .7):
            q = bot.lerp(top, k) + u * (.9 + math.sin(math.pi * k) * .55); p.slab("Accent", frame(q, t, (top - bot).normalized()), box(-.55, -.2, .55, .2, .08), .3, .05, True)
        for e in (top - UP * .1, bot + UP * .2): p.ball("Hardware", e, .55, 12)
        bx(p, "Hardware", bot.x - .9, bot.x + .9, bot.y - .9, bot.y + .9, -6.3, -5.95, .35)
        for dx in (-.55, .55):
            for dy in (-.55, .55): p.bolt(frame((bot.x, bot.y, -5.95), (1, 0, 0), (0, 1, 0)), dx, dy, 0, .15)
    # braces: a low tie between the legs and crossed rods at the back
    feet = [P2(a, 5.0, -5.0) for a in (0, 180, 270)]; heads = [P2(a, 5.2, 2.6) for a in (0, 180, 270)]
    for i in range(3):
        pipe(p, "Primary", [feet[i], feet[(i + 1) % 3]], .24, 10, 1)
        if i:
            for A, B in ((feet[i], heads[(i + 1) % 3]), (feet[(i + 1) % 3], heads[i])):
                pipe(p, "Detail", [A, B], .11, 8, 1); m = A.lerp(B, .5); d = (B - A).normalized(); spun(p, "Gold", m - d * .7, m + d * .7, [(0, .16), (.1, .27), (.9, .27), (1, .16)], 8)
    # ---- the straps: each is its own node, built along its own z, so the game can stretch it
    ends = []
    for i, a in enumerate((30, 150, 270)):
        A = P2(a, RR - .55, RZ + .55); B = P2(a, 2.35, HZ + .9); D = B - A; L = D.length; z = D.normalized(); t = V_((-rad(a).y, rad(a).x, 0)); ny = z.cross(t).normalized()
        if ny.z < 0: t = -t; ny = -ny
        M = Matrix((t, ny, z)).transposed()   # x across, y out of the strap, z along it
        q = b.node("band%d" % i, A, M.to_euler(), .05); ends.append([list(A), list(B)])
        wid = lambda u: 2.9 - 1.35 * math.sin(math.pi * u) ** .7
        q.bent("Secondary", [V_((0, 0, L * j / 16)) for j in range(17)], [wid(j / 16) for j in range(17)], .52, (1, 0, 0), .14)
        n = int(L / .56)
        for j in range(1, n - 1):   # the tread of the truck tire: zigzag blocks in the middle, sipes and lettering at the sides
            z_ = .5 + j * .56; w = wid(z_ / L) / 2
            for side, v in ((1, -1), (-1, 1)):
                f = frame((0, .25 * side, z_), (1, 0, 0), (0, 0, v))
                for s in (-1, 1): q.slab("Foam", f, [(s * .06, -.13), (s * w * .66, .1), (s * w * .66, .36), (s * .06, .13)][::s], .17, .04)
                if j % 2: [q.slab("Hardware", f, box(s * w * .84 - .09, -.2, s * w * .84 + .09, .2), .13, .02) for s in (-1, 1)]
        for z_, w in ((.5, 1.55), (L - .55, 1.45)):
            f = frame((0, .24, z_), (1, 0, 0), (0, 0, -1)); q.slab("Detail", f, box(-w, -.3, w, .3, .1), .24, .05)
            for x in (-w + .25, -.4, .4, w - .25): q.bolt(f, x, 0, .24, .13, "Hardware")
            q.slab("Hardware", frame((0, -.24, z_), (1, 0, 0), (0, 0, 1)), box(-w, -.3, w, .3, .1), .16, .04)
        # shackles at both ends
        for z_ in (0, L):
            disc(q, "Detail", (-1.65, 0, z_), (1.65, 0, z_), .24, 10, .05)
            for x in (-1.67, 1.67): disc(q, "Gold", (x - .1, 0, z_), (x + .1, 0, z_), .36, 6, .04)
        pipe(p, "Hardware", [P2(a, RR, RZ + .7), A], .4, 10, 1)
        for s in (-1, 1):
            f = frame(P2(a, RR - .2, RZ + .2) + V_((-rad(a).y, rad(a).x, 0)) * s * 1.75, rad(a), UP)
            p.slab("Hardware", f @ Matrix.Translation((0, 0, -.12)), [(-.75, -.2), (.3, -.45), (.3, .75), (-.35, .75)], .24, .05)
    # ---- the cradle: a steel cage with a wheel hub in it, the hub glows
    cr = b.node("cradle", (0, 0, HZ))
    for z, r0, r1 in ((1.15, 1.9, 2.4), (-1.3, 1.75, 2.25)):
        hoop(cr, "Accent", -.22, .22, r0, r1, .08, 36, frame((0, 0, z), (1, 0, 0), (0, 0, -1)) @ Matrix.Identity(4)) if False else tube(cr, "Detail", [(z - .2, r0), (z - .2, r1 - .1), (z - .1, r1), (z + .1, r1), (z + .2, r1 - .1), (z + .2, r0)], 36, frame((0, 0, 0), (1, 0, 0), (0, 0, -1)))
        boltring(cr, (0, 0, z + .24), (1, 0, 0), (0, 1, 0), (r0 + r1) / 2, 9, .11, .2)
    for i in range(6):
        a = 60 * i; q = P2(a, 2.12, 0); pipe(cr, "Accent", [q + UP * 1.3, q * 1.1 + UP * -.1, q * .94 + UP * -1.45], .17, 8, 4)
    for a in (30, 150, 270):
        u = rad(a); f = frame(u * 2.3 + UP * .9, u, UP)
        for s in (-.34, .34): cr.slab("Hardware", f @ Matrix.Translation((0, 0, s - .1)), [(-.4, -.45), (.35, -.3), (.5, 0), (.35, .3), (-.4, .45)], .2, .05)
    spun(cr, "Hardware", (0, 0, -2.05), (0, 0, -1.2), [(0, .5), (.3, .9), (.55, 1.85), (1, 1.9)], 28)
    disc(cr, "Detail", (0, 0, -2.4), (0, 0, -2.0), .42, 8)
    boltring(cr, (0, 0, 1.36), (1, 0, 0), (0, 1, 0), 2.14, 8, .12)
    for i in range(5):   # cage bars over the glowing heart
        a = 72 * i + 18; u = rad(a); pipe(cr, "Hardware", [u * 2.0 + UP * 1.3, u * 1.45 + UP * 2.2, u * .35 + UP * 2.55], .11, 7, 4)
    disc(cr, "Gold", (0, 0, 2.45), (0, 0, 2.75), .45, 6, .05)
    co = b.node("core", (0, 0, HZ))
    spun(co, "Glow", (0, 0, -1.2), (0, 0, 2.35), [(0, 1.15), (.15, 1.6), (.4, 1.75), (.65, 1.6), (.82, 1.2), (.95, .65), (1, .1)], 36)
    for z in (-.5, .55): tube(cr, "Hardware", [(z - .07, 1.7), (z - .07, 1.88), (z + .07, 1.88), (z + .07, 1.7)], 32, frame((0, 0, 0), (1, 0, 0), (0, 0, -1)))
    # ---- the release hook and the cable down to the winch
    disc(p, "Hardware", (-.45, 0, -2.75), (.45, 0, -2.75), .55, 16); hoop(p, "Detail", -.1, .1, .3, .48, .03, 14, frame((0, 0, -2.45), (0, 1, 0), (0, 0, 1)))
    pipe(p, "Red", [(.5, 0, -2.75), (1.3, .2, -3.0), (1.9, .35, -2.8)], .16, 8, 3); p.ball("Red", (1.95, .36, -2.78), .32, 10)
    pipe(p, "Detail", [(0, 0, -3.1), (0, .2, -3.7), (0, .95, -4.4)], lambda t: .17 * (1 + .12 * (int(t * 50) % 2)), 8, 6)
    for z in (-2.9, -3.45): spun(p, "Gold", (0, (-2.9 - z) * .35, z + .15), (0, (-2.9 - z) * .35 + .05, z - .15), [(0, .28), (1, .28)], 6)
    # ---- the winch: two yellow cheeks, a drum full of cable, ratchet and pawl, a crank, a motor
    WZ = -4.55
    for x in (-2.35, 2.35):
        f = frame((x - .2, 0, 0), (0, 1, 0), (0, 0, 1)); p.slab("Accent", f, [(-2.1, -6.2), (2.1, -6.2), (2.1, -5.2), (1.35, -3.6), (.7, -3.15), (-.7, -3.15), (-1.35, -3.6), (-2.1, -5.2)], .4, .09, True)
        s = 1 if x > 0 else -1; g_ = frame((x + s * .2, 0, 0), (0, s, 0), (0, 0, 1))
        for y, z in ((-1.7, -5.85), (1.7, -5.85), (0, -3.45), (-1.0, -4.1), (1.0, -4.1)): p.bolt(g_, y, z, 0, .18)
    for y in (-1.75, 1.75): disc(p, "Hardware", (-2.3, y, -5.75), (2.3, y, -5.75), .25, 10)
    dr = b.node("drum", (0, 0, WZ))
    disc(dr, "Hardware", (-2.2, 0, 0), (2.2, 0, 0), .72, 20)
    coil(dr, "Foam", (-1.85, 0, 0), (1.85, 0, 0), .92, 13, .15, 6, 16)
    for x in (-2.0, 2.0): disc(dr, "Primary", (x - .12, 0, 0), (x + .12, 0, 0), 1.3, 28); boltring(dr, (x + (.12 if x < 0 else -.12), 0, 0), (0, 1, 0), (0, 0, 1), 1.12, 6, .1)
    pts = []
    for i in range(14): a = TAU * i / 14; pts += [(math.cos(a) * 1.0, math.sin(a) * 1.0), (math.cos(a + .08) * 1.42, math.sin(a + .08) * 1.42)]
    dr.slab("Detail", frame((2.6, 0, 0), (0, 1, 0), (0, 0, 1)), pts, .34, .05, True)
    disc(dr, "Accent", (2.94, 0, 0), (3.2, 0, 0), .46, 8); disc(dr, "Hardware", (-3.0, 0, 0), (3.3, 0, 0), .24, 8, .03)
    dr.slab("Accent", frame((-3.15, 0, 0), (0, -1, 0), (0, 0, 1)), [(-.35, -.35), (.35, -.35), (.2, 2.0), (-.2, 2.0)], .3, .06, True)
    disc(dr, "Detail", (-3.1, 0, 1.75), (-3.85, 0, 1.75), .16, 8); disc(dr, "Red", (-3.55, 0, 1.75), (-4.45, 0, 1.75), .36, 12)
    p.slab("Red", frame((2.55, 0, 0), (0, 1, 0), (0, 0, 1)), [(1.15, -3.6), (1.95, -3.25), (2.15, -3.65), (1.5, -3.9), (1.2, -4.35), (.95, -4.2)], .4, .07, True); disc(p, "Detail", (2.4, 1.75, -3.6), (3.15, 1.75, -3.6), .22, 6, .03)
    spring(p, (2.75, 1.75, -3.8), (2.75, 1.9, -5.6), .22, 6, .06, "Gold", None)
    # motor behind the winch, tension gauge in front of it
    disc(p, "Hardware", (-1.9, -2.9, -5.1), (1.4, -2.9, -5.1), 1.05, 24)
    for i in range(7): x = -1.5 + i * .4; disc(p, "Primary", (x, -2.9, -5.1), (x + .16, -2.9, -5.1), 1.25, 24, .04)
    disc(p, "Accent", (1.4, -2.9, -5.1), (2.1, -2.9, -5.1), .7, 16); braid(p, [(-1.9, -2.9, -5.0), (-3.0, -3.0, -4.6), (-3.5, -2.2, -5.6), (-3.6, -1.0, -6.2)], .2)
    gauge(p, frame((-1.55, 2.35, -4.95), (-1, 0, 0), (0, .25, 1)), .95, "Accent", "Ivory", .5)
    pipe(p, "Copper", [(-1.55, 2.1, -5.2), (-1.55, 1.6, -5.9), (-2.1, .9, -5.8)], .14, 8, 4)
    pipe(p, "Red", [(3.4, -1.0, -6.2), (3.5, .6, -5.3), (3.0, 2.3, -5.6), (1.5, 3.3, -6.2)], .2, 8, 5)
    bx(p, "Primary", .9, 2.7, 1.9, 3.1, -6.2, -5.1, .25); label(p, frame((1.8, 3.1, -5.65), (-1, 0, 0), (0, 0, 1)), 1.4, .75, "Ivory", 2, 7)
    # ---- lime arrows on the legs that run towards the ring
    for k, z in enumerate((-2.6, -.6, 1.4)):
        ar = b.node("arrow%d" % k, (0, 0, 0))
        for a in (0, 180, 270):
            u = rad(a); t = V_((-u.y, u.x, 0)); top = P2(a, (PR if a != 270 else PR + .15) - .15, RZ - .6); bot = P2(a, 5.0, -6.2); s = (z - bot.z) / (top.z - bot.z); o = bot.lerp(top, s) + u * (1.35 + math.sin(math.pi * s) * .55); up = (top - bot).normalized()
            f = frame(o, t, up)
            ar.slab("Glow", f @ Matrix.Translation((0, 0, .08)), [(-.45, -.28), (0, .1), (.45, -.28), (.45, .02), (0, .4), (-.45, .02)], .14, .02)
            p.slab("Hardware", f @ Matrix.Translation((0, 0, -.14)), [(-.58, -.42), (.58, -.42), (.58, .14), (0, .58), (-.58, .14)], .22, .05); pipe(p, "Hardware", [o, o - u * .7], .14, 6, 1)
    chips(p, 30, 5, "Primary", .5)
    b.shine = dict(Primary=(.45, .46), Secondary=(.05, .42), Accent=(.3, .4), Hardware=(.65, .42), Detail=(.9, .3), Gold=(.9, .28), Red=(.25, .35), Ivory=(.1, .35), Copper=(.9, .3), Foam=(.05, .5))
    b.spots.update(ends=ends, hz=HZ)


    return b
