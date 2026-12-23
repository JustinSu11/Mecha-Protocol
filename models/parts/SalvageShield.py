"""SalvageShield, "SatelliteDish". Salvage shield, "Satellite Dish". A big dish patched from smaller ones, a feed horn on three struts, motors and a counterweight behind. +z is away from the mech"""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(Primary="#cfcfc6", Secondary="#8e9aa0", Accent="#e2761b", Hardware="#17191d", Detail="#c6cccf", Copper="#cf7a3e", Red="#c22a1e", Gold="#e9b52e", Ivory="#efe9da", Foam="#23272e")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8ceeff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("SalvageShield", (14, 14, 14), PAINTS, MESHES); p = b.main; rr = random.Random(11)
    V3 = Vector; A = math.radians(46); FQ = 5.6; R = 6.45; C0 = V3((0, -.55, -.15)); M = Matrix.Translation(C0) @ Matrix.Rotation(-A, 4, "X")  # the dish looks forward and away, half way
    def B(q, ch, x0, x1, y0, y1, z0, z1, cut=.18, c=.09): q.slab(ch, frame((0, 0, z0), X, Y), box(x0, y0, x1, y1, cut), z1 - z0, min(c, (z1 - z0) * .4), both=True)
    TP = lambda x, y, z: frame((x, y, z), X, Y)
    FR = lambda x, z, y: frame((x, y, z), (-1, 0, 0), Z)
    BK = lambda x, z, y: frame((x, y, z), X, Z)
    RT = lambda y, z, x: frame((x, y, z), Y, Z)
    LT = lambda y, z, x: frame((x, y, z), (0, -1, 0), Z)
    S = lambda r, a, o=0.0: V3((math.cos(a) * r, math.sin(a) * r, r * r / (4 * FQ) + o))
    def nrm(r, a): return V3((-math.cos(a) * r / (2 * FQ), -math.sin(a) * r / (2 * FQ), 1)).normalized()
    def petal(q, ch, r0, r1, a0, a1, o=0.0, th=.24, na=6, nr=4):
        rings = []
        for i in range(na + 1):
            a = a0 + (a1 - a0) * i / na; rs = [r0 + (r1 - r0) * j / nr for j in range(nr + 1)]
            rings.append([tuple(S(r, a, o)) for r in rs] + [tuple(S(r, a, o - th)) for r in reversed(rs)])
        q.loft(ch, FLAT, rings)
    def arcpipe(q, ch, r, a0, a1, o, th, n=20, sides=8): pipe(q, ch, [S(r, a0 + (a1 - a0) * i / n, o) for i in range(n + 1)], th, sides, 1)
    def onpan(r, a, o=0.0): # a plane that lies on the dish
        n = nrm(r, a); t = V3((-math.sin(a), math.cos(a), 0)); return frame(S(r, a, o), t, n.cross(t))
    with p.placed(M):
        # ---- the mirror: eight inner plates and twelve outer ones, from whatever dishes were there to take
        for i in range(8):
            a0, a1 = TAU * i / 8 + .014, TAU * (i + 1) / 8 - .014; ch = ("Primary", "Primary", "Secondary", "Primary", "Primary", "Primary", "Accent", "Primary")[i]; o = rr.uniform(-.04, .05)
            petal(p, ch, 1.55, 3.8, a0, a1, o)
            for r in (1.9, 3.5):
                for a in (a0 + .1, (a0 + a1) / 2, a1 - .1): p.rivet(onpan(r, a, o), 0, 0, 0, .12)
        OUTER = ("Primary", "Accent", "Primary", None, "Secondary", "Primary", "Primary", "Accent", "Primary", None, "Primary", "Secondary")
        for i in range(12):
            a0, a1 = TAU * i / 12 + .26 + .011, TAU * (i + 1) / 12 + .26 - .011; ch = OUTER[i]; o = rr.uniform(-.06, .08)
            if ch:
                petal(p, ch, 3.86, R, a0, a1, o)
                for r, a in ((4.15, a0 + .06), (4.15, a1 - .06), (6.1, a0 + .05), (6.1, a1 - .05), (6.1, (a0 + a1) / 2), (5.1, a0 + .045), (5.1, a1 - .045)): p.rivet(onpan(r, a, o), 0, 0, 0, .12)
            arcpipe(p, "Accent" if i % 3 == 0 else "Detail", R, a0, a1, o - .08, .24, 8, 8)
        for i in range(12):
            a = TAU * i / 12 + .26; f = onpan(R, a, -.1); p.slab("Hardware", f @ Matrix.Translation((0, 0, -.35)), box(-.3, -.42, .3, .34, .1), .78, .1); p.bolt(f, 0, -.05, .42, .17)
        # seams: thin strips that join the plates
        for i in range(8): a = TAU * i / 8; pipe(p, "Hardware", [S(r, a, .02) for r in (1.6, 2.3, 3.0, 3.8)], .07, 6, 1)
        arcpipe(p, "Detail", 3.83, 0, TAU, .03, .11, 56, 6)
        # the missing plate is a whole small dish, bolted into the gap on three flat irons
        def mini(am, rad, k, bowl, rim):
            cm = S(rad, am, .05); fm = along(cm, cm + nrm(rad, am))
            with p.placed(fm @ Matrix.Scale(k, 4)):
                spun(p, bowl, (0, 0, -.3), (0, 0, .75), [(0, .2), (0, .7), (.25, 1.25), (.75, 1.58), (1, 1.68), (1, 1.52), (.8, 1.38), (.45, .9), (.35, .2), (0, .2)], 32)
                tube(p, "Accent", [(0, 0)], 3) if False else None
                pipe(p, rim, [(math.cos(TAU * i / 32) * 1.66, math.sin(TAU * i / 32) * 1.66, .75) for i in range(33)], .13, 8, 1)
                spun(p, "Hardware", (0, 0, .1), (0, 0, .55), [(0, .42), (1, .34)], 16); spun(p, "Gold", (0, 0, .55), (0, 0, 1.05), [(0, .14), (.7, .14), (.72, .3), (1, .2)], 10)
                for i in range(8): a = TAU * i / 8; p.rivet(TP(math.cos(a) * 1.3, math.sin(a) * 1.3, .62), 0, 0, 0, .1)
                for i in range(3):
                    a = TAU * i / 3 + .5; e = V3((math.cos(a), math.sin(a), 0)); p.bent("Hardware", [e * 1.4 + V3((0, 0, .5)), e * 1.9 + V3((0, 0, .35)), e * 2.25 + V3((0, 0, .05))], [.5, .5, .5], .16, e.cross(V3(Z)), .03); p.bolt(TP(e.x * 2.05, e.y * 2.05, .3), 0, 0, 0, .17)
        mini(TAU * 9.5 / 12 + .26, 5.0, 1.0, "Secondary", "Accent"); mini(TAU * 3.5 / 12 + .26, 5.05, .9, "Accent", "Detail")
        # welded patches, a name from another owner, tape
        for r, a, w, h, ch, t in ((5.2, 1.0, 1.7, 1.2, "Secondary", .3), (2.7, 4.4, 1.3, 1.1, "Accent", -.2), (4.9, 2.75, 1.2, 1.6, "Detail", .15)):
            f = onpan(r, a, .06) @ Matrix.Rotation(t, 4, "Z"); p.patch(ch, f, 0, 0, w, h, 0, False)
        for k, ch in ((0, "Accent"), (1, "Accent")): petal(p, ch, 2.55 + k * .55, 2.85 + k * .55, TAU * .28, TAU * .36, .06, .08, 6, 2)
        label(p, onpan(5.1, 5.55, .07), 1.9, 1.2, "Gold", 3, 4); stripes(p, onpan(5.6, 3.55, .08), 2.4, .65, 6)
        # the hub in the middle: a bolted collar around the wave guide
        spun(p, "Hardware", (0, 0, -.25), (0, 0, .55), [(0, 1.75), (.6, 1.75), (1, 1.5)], 32); hoop(p, "Accent", -.1, .1, .9, 1.45, .06, 32, along((0, 0, .6), (0, 0, 1.6)) if False else Matrix.Translation((0, 0, .58)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        for i in range(10): a = TAU * i / 10; p.bolt(TP(math.cos(a) * 1.6, math.sin(a) * 1.6, .48), 0, 0, 0, .15)
        spun(p, "Copper", (0, 0, .55), (0, 0, 1.25), [(0, .62), (.2, .62), (.25, .45), (.8, .45), (.85, .6), (1, .55)], 20)
        # the backs of the plates are riveted too, with two old plates of their former owners
        for i in range(12):
            if OUTER[i]:
                a0, a1 = TAU * i / 12 + .26, TAU * (i + 1) / 12 + .26
                for r, a in ((4.3, a0 + .07), (4.3, a1 - .07), (5.4, a0 + .06), (5.4, a1 - .06), (6.05, (a0 + a1) / 2)): n = -nrm(r, a); t = V3((-math.sin(a), math.cos(a), 0)); p.rivet(frame(S(r, a, -.3), t, n.cross(t)), 0, 0, 0, .13)
        for i, ch in ((1, "Gold"), (6, "Red"), (10, "Gold")):
            a = TAU * (i + .5) / 12 + .26; n = -nrm(5.1, a); t = V3((-math.sin(a), math.cos(a), 0)); label(p, frame(S(5.1, a, -.34), t, n.cross(t)), 1.6, 1.0, ch, 3, i)
        # ---- behind the mirror: twelve ribs, two ring trusses, braces and a square hub
        for i in range(12):
            a = TAU * i / 12 + .26; t = V3((-math.sin(a), math.cos(a), 0))
            p.bent("Hardware", [S(r, a, -.45) for r in (1.2, 2.4, 3.6, 4.8, 6.2)], [.22] * 5, .5, t, .04)
            pipe(p, "Secondary", [S(1.3, a, -1.75), S(3.9, a, -.7)], .13, 6, 1); pipe(p, "Secondary", [S(2.6, a, -.5), S(2.6, a, -1.3)], .1, 6, 1)
        for r, o, th in ((3.9, -.72, .22), (6.0, -.55, .18), (2.0, -1.65, .2)): arcpipe(p, "Secondary" if r != 3.9 else "Accent", r, 0, TAU, o, th, 48, 8)
        B(p, "Hardware", -1.9, 1.9, -1.9, 1.9, -2.0, -.5, .55); B(p, "Secondary", -1.35, 1.35, -1.35, 1.35, -2.35, -1.95, .35)
        for x in (-1.5, 1.5):
            for y in (-1.5, 1.5): p.bolt(frame((x, y, -2.0), X, (0, -1, 0)), 0, 0, 0, .22)
        p.vent(frame((0, 0, -2.36), X, (0, -1, 0)), 1.9, 1.7, 5)
        # ---- the feed: three struts, a ribbed horn that looks back into the mirror, and its amplifier
        for i, a in enumerate((-math.pi / 2, math.pi / 6, math.pi * 5 / 6)):
            e = V3((math.cos(a), math.sin(a), 0)); a_ = S(5.9, a, .05); c_ = e * .95 + V3((0, 0, 5.15))
            pipe(p, "Secondary", [a_, c_], .2, 10, 1)
            for u in (.02, .33, .66): d = (c_ - a_).normalized(); s_ = a_.lerp(c_, u); spun(p, "Accent" if u < .1 else "Hardware", s_, s_ + d * .45, [(0, .28), (.2, .36), (.8, .36), (1, .28)], 10)
            f = onpan(5.9, a, .02); p.slab("Hardware", f, box(-.55, -.55, .55, .55, .18), .25, .06); [p.bolt(f, x * .34, y * .34, .24, .11) for x in (-1, 1) for y in (-1, 1)]
        spun(p, "Detail", (0, 0, 4.0), (0, 0, 4.75), [(0, 1.02), (.12, 1.05), (.16, .86), (.34, .86), (.38, .9), (.5, .9), (.54, .72), (.7, .72), (.74, .76), (.86, .76), (1, .55)], 28)
        hoop(p, "Hardware", -.14, .14, .7, 1.2, .07, 28, Matrix.Translation((0, 0, 5.1)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        spun(p, "Secondary", (0, 0, 4.7), (0, 0, 5.3), [(0, .55), (1, .55)], 16)
        B(p, "Accent", -.75, .75, -.75, .75, 5.25, 6.15, .25, .12); [B(p, "Detail", -.88, .88, y - .06, y + .06, 5.4, 6.0, .05, .02) for y in (-.45, -.15, .15, .45)]
        spun(p, "Hardware", (0, 0, 6.1), (0, 0, 6.45), [(0, .55), (.6, .55), (1, .42)], 16); [p.bolt(TP(x, y, 6.15), 0, 0, 0, .09) for x in (-.55, .55) for y in (-.55, .55)]
        # the cable runs from the amplifier down one strut and round the rim to the back
        pipe(p, "Hardware", [(-.6, .3, 5.8), (-1.5, 1.0, 5.45), S(3.4, math.pi * 5 / 6, 3.1), S(5.9, math.pi * 5 / 6 + .06, .5), S(6.8, math.pi * 5 / 6 + .1, -.4), S(5.0, math.pi * .9, -1.2), S(2.2, math.pi * .8, -1.9)], .12, 8, 8)
    # ---- the mount: foot plate, a slew ring with teeth, two cheeks, the axle and everything that moves it
    spun(p, "Hardware", (0, -.6, -7.0), (0, -.6, -6.35), [(0, 5.3), (.5, 5.45), (1, 5.15)], 8)
    for i in range(8): a = TAU * (i + .5) / 8; p.bolt(TP(math.cos(a) * 4.55, -.6 + math.sin(a) * 4.55, -6.35), 0, 0, 0, .34)
    spun(p, "Secondary", (0, -.6, -6.35), (0, -.6, -5.85), [(0, 3.95), (1, 3.95)], 48)
    for i in range(44): a = TAU * i / 44; p.slab("Detail", frame((math.cos(a) * 3.9, -.6 + math.sin(a) * 3.9, -6.28), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)), box(0, -.14, .42, .14, .07), .4, .06)
    spun(p, "Accent", (0, -.6, -5.85), (0, -.6, -5.25), [(0, 3.6), (.6, 3.6), (1, 3.3)], 48); spun(p, "Hardware", (0, -.6, -5.3), (0, -.6, -4.9), [(0, 2.9), (1, 2.7)], 32)
    for i in range(16): a = TAU * i / 16; p.bolt(TP(math.cos(a) * 3.05, -.6 + math.sin(a) * 3.05, -5.25), 0, 0, 0, .16)
    AY, AZ = (M @ V3((0, 0, -1.6))).y, (M @ V3((0, 0, -1.6))).z
    for s in (-1, 1):
        f = frame((s * 2.75 - .35, 0, 0), Y, Z); p.slab("Primary", f, [(AY - 2.2, -5.0), (AY + 2.6, -5.0), (AY + 1.0, AZ - .2), (AY + .7, AZ + .9), (AY - .7, AZ + .9), (AY - 1.0, AZ - .2)], .7, .14)
        out = RT if s > 0 else LT
        p.slab("Hardware", out(AY + .25, -3.3, s * 3.1), box(-.75, -.95, .75, .95, .45), .12, .04); p.slab("Accent", out(AY + .25, -4.55, s * 3.1), box(-1.7, -.2, 1.7, .2, .1), .22, .06)
        for y_, z_ in ((-1.6, -4.6), (1.9, -4.6), (-.5, -2.3), (.5, -2.3)): p.bolt(out(AY + y_, z_, s * 3.1), 0, 0, 0, .18)
        spun(p, "Secondary", (s * 2.9, AY, AZ), (s * 3.55, AY, AZ), [(0, 1.05), (.7, 1.05), (1, .8)], 24); spun(p, "Accent", (s * 3.5, AY, AZ), (s * 3.85, AY, AZ), [(0, .5), (.8, .46), (1, .3)], 8)
        for i in range(6): a = TAU * i / 6; p.bolt(out(AY + math.cos(a) * .76, AZ + math.sin(a) * .76, s * 3.55), 0, 0, 0, .12)
    pipe(p, "Detail", [(-2.9, AY, AZ), (2.9, AY, AZ)], .55, 16, 1); pipe(p, "Secondary", [(-2.6, AY + 1.7, -4.3), (2.6, AY + 1.7, -4.3)], .24, 10, 1)
    # the elevation wheel: a toothed quarter wheel on the axle, and the motor that turns it
    def sector(x, r0, r1, a0, a1, ch, th):
        p.slab(ch, frame((x, AY, AZ), Y, Z), [(math.cos(a0 + (a1 - a0) * i / 16) * r1, math.sin(a0 + (a1 - a0) * i / 16) * r1) for i in range(17)] + [(math.cos(a0 + (a1 - a0) * i / 16) * r0, math.sin(a0 + (a1 - a0) * i / 16) * r0) for i in range(16, -1, -1)], th, .06)
    a0, a1 = math.radians(150), math.radians(285); sector(-4.25, 2.75, 3.4, a0, a1, "Gold", .4)
    for i in range(22): a = a0 + (a1 - a0) * (i + .5) / 22; p.slab("Gold", frame((-4.2, AY + math.cos(a) * 3.35, AZ + math.sin(a) * 3.35), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))) if False else LT(AY + math.cos(a) * 3.5, AZ + math.sin(a) * 3.5, -3.9), box(-.14, -.14, .14, .14, .06), .3, .05)
    for k in range(4): a = a0 + (a1 - a0) * (k + .5) / 4; pipe(p, "Hardware", [(-4.05, AY, AZ), (-4.05, AY + math.cos(a) * 2.9, AZ + math.sin(a) * 2.9)], .2, 8, 1)
    a = math.radians(248); gy, gz = AY + math.cos(a) * 4.15, AZ + math.sin(a) * 4.15
    spun(p, "Secondary", (-4.35, gy, gz), (-3.75, gy, gz), [(0, .6), (1, .6)], 14); spun(p, "Hardware", (-3.8, gy, gz), (-1.3, gy, gz), [(0, .5), (.1, .95), (.4, .95), (.45, .78), (.9, .78), (1, .5)], 20)
    for i in range(7): x = -2.8 + i * .2; spun(p, "Detail", (x, gy, gz), (x + .08, gy, gz), [(0, .93), (1, .93)], 20)
    B(p, "Hardware", -3.6, -2.9, gy - .4, gy + .4, -5.3, gz, .12)
    # the jack screw on the other side
    ja, jb = V3((4.15, AY + 2.9, -5.6)), M @ V3((4.15, 2.6, -1.0)); m_ = ja.lerp(jb, .55); d_ = (jb - ja).normalized()
    spun(p, "Accent", ja, m_, [(0, .4), (.05, .62), (.9, .62), (.92, .8), (1, .7)], 16); spun(p, "Detail", m_, jb, [(0, .34), (1, .34)], 12); coil(p, "Hardware", m_, jb - d_ * .4, .36, 12, .07, 5, 10)
    for e_ in (ja, jb): spun(p, "Secondary", e_ - V3((.5, 0, 0)), e_ + V3((.5, 0, 0)), [(0, .34), (.2, .48), (.8, .48), (1, .34)], 12); pipe(p, "Hardware", [e_, V3((2.6, e_.y, e_.z))], .26, 8, 1)
    spun(p, "Hardware", ja + V3((.55, 0, .5)), ja + V3((.55, 0, .5)) + d_ * 1.5, [(0, .34), (.1, .5), (.9, .5), (1, .3)], 14)
    # the counterweight: old brake discs on two arms, behind and below
    CW = V3((0, AY - 3.55, -3.1))
    for s in (-1, 1):
        pipe(p, "Primary", [(s * 2.2, AY, AZ), (s * 2.2, AY - 1.9, AZ - 1.0), (s * 2.2, CW.y, CW.z + .2)], .34, 10, 4)
        pipe(p, "Secondary", [(s * 2.2, AY - .3, AZ + 1.1), (s * 2.2, CW.y + .2, CW.z + 1.2)], .15, 8, 1)
    pipe(p, "Detail", [CW + V3((-3.5, 0, 0)), CW + V3((3.5, 0, 0))], .34, 12, 1)
    for s in (-1, 1):
        for k, (r, ch) in enumerate(((1.75, "Hardware"), (1.75, "Secondary"), (1.5, "Hardware"), (1.25, "Accent"))):
            x = s * (.12 + k * .48); spun(p, ch, CW + V3((x, 0, 0)), CW + V3((x + s * .42, 0, 0)), [(0, r - .14), (.2, r), (.8, r), (1, r - .14)], 24)
        spun(p, "Gold", CW + V3((s * 2.1, 0, 0)), CW + V3((s * 2.55, 0, 0)), [(0, .62), (1, .56)], 6); spun(p, "Secondary", CW + V3((s * 2.55, 0, 0)), CW + V3((s * 3.6, 0, 0)), [(0, .36), (.9, .36), (1, .2)], 10)
        for i in range(6): a = TAU * i / 6; p.bolt((RT if s > 0 else LT)(CW.y + math.cos(a) * .95, CW.z + math.sin(a) * .95, CW.x + s * 1.98), 0, 0, 0, .13)
    B(p, "Red", -1.2, 1.2, AY - 1.9, AY - 1.1, -5.3, -4.3, .2); stripes(p, BK(0, -4.8, AY - 1.92), 2.0, .55, 5)
    # the control box on the front of the turntable, with dials and lamps, and the cables that leave it
    B(p, "Primary", -2.1, 2.1, 1.5, 3.3, -6.35, -3.9, .3, .14); B(p, "Hardware", -2.3, 2.3, 1.6, 3.2, -4.0, -3.7, .25)
    p.slab("Hardware", FR(0, -5.1, 3.3), box(-1.85, -.95, 1.85, .95, .2), .08, .03); gauge(p, FR(1.05, -4.9, 3.42), .58, "Detail"); label(p, FR(-.95, -5.55, 3.38), 1.5, .55, "Gold", 2, 8)
    for i in range(3): spun(p, "Detail", (-1.55 + i * .55, 3.35, -4.75), (-1.55 + i * .55, 3.55, -4.75), [(0, .24), (1, .2)], 12)
    for x in (-1.9, 1.9):
        for z in (-5.95, -4.15): p.bolt(FR(x, z, 3.36), 0, 0, 0, .13)
    for s in (-1, 1): p.vent((RT if s > 0 else LT)(2.4, -5.1, s * 2.1), 1.3, 1.5, 5)
    pipe(p, "Hardware", [(1.6, 2.6, -3.75), (2.4, 2.2, -3.0), (2.0, AY + .8, -2.6), (1.6, AY + .2, AZ - .9)], .18, 8, 8); pipe(p, "Accent", [(-1.6, 2.6, -3.75), (-2.2, 2.3, -3.2), (-1.9, AY + 1.0, -3.4), (-1.0, AY + .3, -5.0)], .15, 8, 8)
    for k in range(3): pipe(p, "Hardware", [(3.6 + math.cos(TAU * i / 20) * (1.0 - k * .08), 1.9 + math.sin(TAU * i / 20) * (1.0 - k * .08), -6.2 + k * .26) for i in range(21)], .14, 6, 1)
    # a whip aerial with a red tip, and a small junk aerial of rods
    spun(p, "Hardware", (-4.0, 2.0, -6.35), (-4.0, 2.0, -5.3), [(0, .55), (.3, .55), (1, .25)], 12); spring(p, (-4.0, 2.0, -5.3), (-4.0, 2.0, -4.3), .26, 5, .07, "Detail"); pipe(p, "Detail", [(-4.0, 2.0, -4.3), (-4.6, 2.4, -.6)], .08, 6, 1); p.ball("Red", (-4.6, 2.4, -.55), .22, 10)
    # lit pieces
    def nd(name, at): return b.node(name, tuple(M @ V3(at)), (-A, 0, 0), .0)
    q = nd("tip", (0, 0, 4.0)); spun(q, "Glow", (0, 0, -.12), (0, 0, .05), [(0, .62), (1, .82)], 24)
    q = nd("eye", (0, 0, 6.45)); spun(q, "Glow", (0, 0, 0), (0, 0, .3), [(0, .38), (.6, .3), (1, .1)], 16)
    q = nd("neck", (0, 0, 5.0)); spun(q, "Glow", (0, 0, -.22), (0, 0, .0), [(0, .68), (1, .68)], 20)
    q = nd("core", (0, 0, 1.25)); spun(q, "Glow", (0, 0, -.05), (0, 0, .3), [(0, .5), (.4, .45), (1, .1)], 20)
    q = b.node("lamps")
    for i, x in enumerate((-.75, -.1, .55)): spun(q, "Glow", (x, 3.34, -5.65 + .0), (x, 3.52, -5.65), [(0, .14), (1, .1)], 8)
    for s in (-1, 1): spun(q, "Glow", (s * 3.86, AY, AZ), (s * 3.95, AY, AZ), [(0, .2), (1, .14)], 8)
    b.spots.update(tilt=A, centre=list(C0), fq=FQ, R=R)
    b.shine = dict(Primary=(.3, .36), Secondary=(.75, .36), Accent=(.35, .38), Detail=(.9, .26), Hardware=(.55, .48), Copper=(.95, .28), Red=(.3, .4), Gold=(.85, .3), Ivory=(.15, .4), Foam=(.2, .6))
    chips(p, 130, 3, "Primary", 1.1); chips(p, 45, 6, "Accent", .8)


    return b
