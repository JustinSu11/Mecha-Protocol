"""SalvageRamPlate, "BullBar". Bull Bar (salvage ram plate): fat chrome tubes bent around a radiator, a winch with cable and hook, four rally lamps, skid plates above and below. y forward, z up"""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(Primary="#8c2e1f", Secondary="#201e21", Accent="#9aa3ad", Hardware="#141416", Detail="#b9bdc3", Copper="#b0713f", Gold="#c99a45", Red="#c8231a", Ivory="#e4dcc6")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Detail.HaloA": [("fan", None)],
    "Secondary": [("*", ("Secondary", "Foam", "Hardware", "Void"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def lit(point, _facing):
    """The four lamps are white hot in the middle and amber at the rim. The radiator behind the fan glows a dark orange."""
    x, z = abs(point.x), abs(point.z)
    if x > 6.5 and abs(z - 2.4) < 2.2:
        r = min(1, math.hypot(x - 8.6, z - 2.42) / 1.6)
        return (1.0, 0.95 - 0.33 * r, 0.82 - 0.62 * r)
    if x > 9.8:
        return (1.0, 0.25, 0.1)
    return (0.85, 0.34, 0.08)


SHADES = {"Glow": lit}


def build():
    b = Remake("SalvageRamPlate", (24, 8, 16), PAINTS, MESHES); p = b.main
    V_ = Vector
    def bend(pts, rad=1.6, n=8, step=.9):
        """A tube path: straight runs with round bends, as a pipe bender makes them."""
        P = [V_(q) for q in pts]; out = [P[0]]
        for i in range(1, len(P) - 1):
            a, m, c = P[i - 1], P[i], P[i + 1]; r = min(rad, (m - a).length * .48, (c - m).length * .48); s = m + (a - m).normalized() * r; e = m + (c - m).normalized() * r
            out += [s] + [s.lerp(m, t).lerp(m.lerp(e, t), t) for t in [k / n for k in range(1, n)]] + [e]
        out.append(P[-1]); return out
    def tubeP(pts, r, ch="Accent", rad=1.8, sides=20, q=None): P = bend(pts, rad); pipe(q or p, ch, P, r, sides, 1); return P
    def collar(at, d, r, w=.55, ch="Secondary", ear=None):
        """A clamp around a tube: a split band with a bolted ear."""
        at, d = V_(at), V_(d).normalized(); spun(p, ch, at - d * w, at + d * w, [(0, r * 1.06), (.08, r * 1.28), (.3, r * 1.28), (.36, r * 1.16), (.64, r * 1.16), (.7, r * 1.28), (.92, r * 1.28), (1, r * 1.06)], 14)
        e = V_(ear or (0, 1, 0)); e = (e - d * e.dot(d)).normalized(); f = face(at + e * r * 1.15, d, e.cross(d), e); p.slab(ch, f, box(-w * .7, -.35, w * .7, .35, .1), .35, .07); p.bolt(f, 0, 0, .35, .22)
    def flange(at, d, r):
        """A tube end welded on a bolted plate."""
        at, d = V_(at), V_(d).normalized(); spun(p, "Secondary", at, at + d * .45, [(0, r * 1.7), (.8, r * 1.7), (1, r * 1.55)], 14); spun(p, "Accent", at + d * .4, at + d * .75, [(0, r * 1.2), (.6, r * 1.12), (1, r * 1.02)], 14); f = along(at + d * .45, at + d * 2)
        for i in range(6): a = TAU * i / 6; p.bolt(f, math.cos(a) * r * 1.4, math.sin(a) * r * 1.4, -.05, r * .2)
    F_ = lambda y, x=0, z=0: face((x, y, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))  # a plane that looks forward
    # ---- the bull bar itself
    for zz, sg in ((5.0, 1), (-5.0, -1)):
        tubeP([(-11.0, -3.7, zz * .72), (-11.0, -.2, zz * .9), (-7.6, 3.5, zz), (7.6, 3.5, zz), (11.0, -.2, zz * .9), (11.0, -3.7, zz * .72)], .72, "Accent", 2.6, 16)
        for s in (1, -1):
            flange((s * 11.0, -4.0, zz * .72), (0, 1, 0), .72); collar((s * 2.6, 3.5, zz), X, .72, .45, ear=(0, 1, 0)); collar((s * 11.0, -1.9, zz * .8), (0, 1, .1), .72, .4, ear=(s, 0, 0))
    for s in (1, -1):
        tubeP([(s * 6.0, -2.6, 7.0), (s * 6.0, 1.9, 6.7), (s * 6.0, 3.8, 4.0), (s * 6.0, 3.8, -4.0), (s * 6.0, 1.9, -6.7), (s * 6.0, -2.6, -7.0)], .66, "Accent", 2.2, 16)
        flange((s * 6.0, -3.1, 7.0), (0, 1, 0), .66); flange((s * 6.0, -3.1, -7.0), (0, 1, 0), .66)
        for zz in (5.0, -5.0): collar((s * 6.0, 3.55, zz), Z, .66, .75, ear=(0, 1, 0))
        for zz in (1.6, -1.6): collar((s * 6.0, 3.8, zz), Z, .66, .3, "Primary", (s, 0, 0))
        tubeP([(s * 11.0, -1.6, 4.4), (s * 11.3, .4, 2.6), (s * 11.3, .4, -2.6), (s * 11.0, -1.6, -4.4)], .42, "Accent", 1.4, 16)
        pipe(p, "Secondary", [(s * 6.0, 2.2, 0), (s * 11.1, .3, 0)], .42, 12, 1); collar((s * 6.6, 1.97, 0), (s * 5.1, -1.9, 0), .42, .3)
    # ---- four rally lamps on brackets
    def lamp(i, x, z):
        c = V_((x, 2.0, z)); R = 1.95
        spun(p, "Accent", c + yv(-2.0), c + yv(.55), [(0, .25), (.06, .8), (.2, 1.35), (.42, 1.75), (.7, 1.92), (.9, R), (.93, R * 1.06), (1, R * 1.06)], 24)
        spun(p, "Secondary", c + yv(.45), c + yv(1.05), ring(R * .86, R * 1.09, .6, .1), 24); boltring(p, c + yv(1.02), (1, 0, 0), (0, 0, 1), R * .98, 8, .13)
        spun(p, "Gold", c + yv(.4), c + yv(.6), ring(R * .72, R * .9, .2, .04), 24)
        g = b.node(f"lens{i}", tuple(c + yv(.5))); spun(g, "Glow", (0, 0, 0), (0, .5, 0), [(0, R * .86), (.45, R * .72), (.8, R * .46), (1, .06)], 24)
        for dx in (-.62, 0, .62): h = math.sqrt(R * R - dx * dx) * .98; pipe(p, "Secondary", [c + V_((dx, .95, -h)), c + V_((dx, 1.45, -h * .45)), c + V_((dx, 1.55, 0)), c + V_((dx, 1.45, h * .45)), c + V_((dx, .95, h))], .085, 5, 2)
        pipe(p, "Secondary", [c + V_((-R, 1.0, 0)), c + V_((-R * .4, 1.62, 0)), c + V_((R * .4, 1.62, 0)), c + V_((R, 1.0, 0))], .085, 5, 2)
        for sx in (-1, 1): e = c + V_((sx * R * 1.04, -.2, 0)); spun(p, "Detail", e, e + V_((sx * .3, 0, 0)), [(0, .34), (.6, .34), (1, .2)], 6); pipe(p, "Secondary", [e + V_((sx * .12, 0, 0)), c + V_((sx * R * 1.04, -2.2, 0))], .17, 8, 1)
        pipe(p, "Secondary", [c + V_((-R * 1.04, -2.2, 0)), c + V_((R * 1.04, -2.2, 0))], .24, 8, 1); spun(p, "Hardware", c + yv(-3.6), c + yv(-2.1), [(0, .7), (.2, .5), (.8, .4), (1, .55)], 14)
        pipe(p, "Secondary", [tuple(c + yv(-1.9)), (x * .97, -.9, z - 1.0 * (1 if z > 0 else -1)), (x * .82, -1.4, z * .25), (x * .7, -2.4, z * .2)], .2, 6, 4)
    for i, (x, z) in enumerate(((-8.7, 2.45), (8.7, 2.45), (-8.7, -2.45), (8.7, -2.45))): lamp(i, x, z)
    b.spots["lamps"] = [[x, 3.1, z] for x, z in ((-8.7, 2.45), (8.7, 2.45), (-8.7, -2.45), (8.7, -2.45))]
    # ---- the radiator: tanks in oxide red, copper core, a shroud with the fan, the grille bars in front
    FZ = 1.15
    for z0, z1 in ((4.0, 5.9), (-3.4, -2.0)):
        p.slab("Primary", F_(-2.9, 0, 0), box(-5.3, z0, 5.3, z1, .45), 2.2, .3)
        for i in range(9): p.rivet(F_(-.7), -4.4 + 1.1 * i, (z0 + z1) / 2 + (.55 if z0 > 0 else -.4), 0, .15)
    for s in (1, -1):
        p.slab("Primary", F_(-2.9), box(s * 4.55 - .75, -2.3, s * 4.55 + .75, 4.3, .3), 2.1, .25)
        for i in range(5): p.bolt(F_(-.8), s * 4.75, -1.6 + 1.35 * i, 0, .22)
    for i in range(16): x = -3.9 + .52 * i; p.slab("Copper", F_(-2.9, x), box(-.045, -2.2, .045, 4.2), .35 + .08 * (i % 2), .01)
    for j in range(3): z = -.9 + 2.0 * j; p.slab("Copper", F_(-2.9), box(-3.9, z - .1, 3.9, z + .1), .55, .02)
    heat = b.node("heat", (0, -2.85, FZ)); heat.slab("Glow", F_(0), box(-3.95, -3.3, 3.95, 3.1, .3), .08, .01)
    spun(p, "Secondary", (0, -2.2, FZ), (0, -.3, FZ), ring(3.15, 3.55, 1.9, .12), 48); spun(p, "Accent", (0, -.4, FZ), (0, -.05, FZ), ring(3.2, 3.62, .35, .06), 48); boltring(p, V_((0, -.05, FZ)), (1, 0, 0), (0, 0, 1), 3.4, 12, .17)
    for a in (.7, 2.45, 3.85, 5.6): pipe(p, "Hardware", [(0, -1.95, FZ), (math.cos(a) * 3.3, -1.95, FZ + math.sin(a) * 3.3)], .2, 8, 1)
    spun(p, "Hardware", (0, -2.4, FZ), (0, -1.5, FZ), [(0, .9), (.7, .9), (1, .6)], 20)
    fan = b.node("fan", (0, -1.0, FZ))
    spun(fan, "Secondary", (0, -.45, 0), (0, .45, 0), [(0, .95), (.7, 1.0), (1, .8)], 24); spun(fan, "Red", (0, .42, 0), (0, .75, 0), [(0, .55), (.6, .45), (1, .15)], 16); boltring(fan, V_((0, .45, 0)), (1, 0, 0), (0, 0, 1), .72, 6, .11)
    for i in range(7):
        a = TAU * i / 7; e = V_((math.cos(a), 0, math.sin(a))); t = V_((-math.sin(a), 0, math.cos(a))); w = [(t * math.cos(.5) + V_((0, 1, 0)) * math.sin(.5)) for _ in range(5)]
        fan.bent("Accent", [e * r + t * (.25 * ((r - 1) / 2) ** 2) for r in (.85, 1.4, 2.0, 2.6, 3.0)], [.7, 1.15, 1.45, 1.55, 1.15], .09, w)
    for x in (-3.55, -2.35, 2.35, 3.55):  # grille bars: two pairs at the sides, the fan shows between them
        pipe(p, "Accent", [(x, .25, -2.2), (x, .65, -.5), (x, .65, 2.6), (x, .25, 4.3)], .17, 10, 3)
        for z in (-2.1, 4.2): spun(p, "Secondary", (x, -.7, z), (x, .35, z), [(0, .34), (.7, .34), (.8, .26), (1, .26)], 10)
    for z in (FZ + 2.3, FZ - 2.3): pipe(p, "Secondary", [(-4.6, .0, z), (-2.4, .8, z), (2.4, .8, z), (4.6, .0, z)], .14, 8, 1)
    # filler cap, temperature gauge, the two thick hoses
    spun(p, "Gold", (1.9, -1.8, 5.8), (1.9, -1.8, 6.5), [(0, .55), (.5, .55), (.55, .85), (.85, .85), (1, .55)], 16); [p.slab("Gold", frame((1.9, -1.8, 6.35), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)), box(.6, -.16, 1.15, .16, .08), .2, .04) for a in (0, math.pi)]
    gauge(p, F_(-.55, -1.6, 5.0), .85, "Accent")
    label(p, F_(-.68, 2.0, 4.85), 2.0, 1.0, "Gold", 3, 9)
    for s, z0, z1 in ((1, 4.9, 1.0), (-1, -2.7, -.6)):
        path = [(s * 5.0, -2.0, z0), (s * 6.6, -1.6, z0 * .9), (s * 7.2, -2.2, z1 + .8), (s * 6.6, -3.6, z1)]
        pipe(p, "Secondary", path, .62, 12, 4)
        for t_, q_ in ((path[0], path[1]), (path[3], path[2])):
            d = (V_(q_) - V_(t_)).normalized(); spun(p, "Detail", V_(t_) + d * .3, V_(t_) + d * .7, ring(.55, .78, .4, .06), 16); spun(p, "Primary", V_(t_) - d * .3, V_(t_) + d * .25, [(0, .9), (.8, .9), (1, .7)], 14)
    # ---- the winch below the fan: drum with cable, motor, gearbox, fairlead, hook
    WZ = -4.0; WY = 2.0
    p.slab("Secondary", frame((0, -1.0, WZ - 1.55), X, Y), box(-4.6, 0, 4.6, 3.6, .5), .45, .12)
    for s in (1, -1):
        p.slab("Hardware", face((s * 2.35, WY, WZ - .1), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-1.4, -1.35, 1.4, 1.35, .6), .45, .1)
        boltring(p, V_((s * 2.8, WY, WZ - .1)), (0, 1, 0), (0, 0, 1), 1.0, 4, .2, .79)
    spun(p, "Secondary", (2.75, WY, WZ), (5.0, WY, WZ), [(0, 1.15), (.1, 1.25), (.2, 1.05), (.28, 1.22), (.36, 1.05), (.44, 1.22), (.52, 1.05), (.6, 1.22), (.68, 1.05), (.8, 1.2), (.95, 1.15), (1, .7)], 24)
    spun(p, "Primary", (-2.75, WY, WZ), (-4.9, WY, WZ), [(0, 1.3), (.55, 1.3), (.6, 1.05), (.9, 1.0), (1, .6)], 8); spun(p, "Red", (-4.85, WY, WZ), (-5.25, WY, WZ), [(0, .4), (1, .3)], 6)
    spun(p, "Hardware", (-2.2, WY, WZ), (2.2, WY, WZ), [(0, .7), (1, .7)], 20)
    for x in (-2.15, 2.15): spun(p, "Red", (x - .17, WY, WZ), (x + .17, WY, WZ), [(0, 1.15), (.15, 1.35), (.85, 1.35), (1, 1.15)], 24)
    coil(p, "Detail", (-1.95, WY, WZ), (1.95, WY, WZ), .84, 14, .15, 5, 11)
    pipe(p, "Accent", [(-3.6, WY - .2, WZ + 1.35), (-2.4, WY, WZ + 1.55), (2.4, WY, WZ + 1.55), (3.6, WY - .2, WZ + 1.35)], .26, 10, 1)
    # fairlead: a plate with four rollers in front of the drum
    p.band("Secondary", F_(3.55, 0, -4.15), box(-2.6, -1.0, 2.6, 1.0, .5), 0, .5, 0, .5)
    for z in (-3.55, -4.75): spun(p, "Accent", (-1.7, 3.9, z), (1.7, 3.9, z), [(0, .2), (.05, .34), (.5, .27), (.95, .34), (1, .2)], 14)
    for x in (-1.85, 1.85): spun(p, "Accent", (x, 3.9, -4.9), (x, 3.9, -3.4), [(0, .2), (.05, .3), (.95, .3), (1, .2)], 12)
    for x in (-2.3, 2.3):
        for z in (-3.45, -4.85): p.bolt(F_(4.05), x, z, 0, .2)
        pipe(p, "Secondary", [(x, 3.6, -4.1), (x, 2.0, -4.6), (x, .6, -5.2)], .25, 8, 2)
    pipe(p, "Detail", [(.3, WY + .85, -4.0), (.1, 3.6, -4.1), (0, 4.35, -4.2), (0, 4.5, -4.75)], .16, 8, 3)
    # thimble, swivel, safety hook
    spun(p, "Gold", (0, 4.45, -4.6), (0, 4.45, -5.25), [(0, .22), (.2, .36), (.8, .36), (1, .22)], 10)
    pipe(p, "Red", [(0, 4.45, -5.15), (0, 4.45, -5.7), (.55, 4.45, -6.05), (.65, 4.45, -6.7), (.1, 4.45, -7.1), (-.5, 4.45, -6.85), (-.55, 4.45, -6.35)], lambda t: .34 * (1 - .55 * max(0, t - .6) / .4), 10, 5)
    pipe(p, "Accent", [(-.55, 4.5, -6.35), (.35, 4.5, -5.75)], .09, 6, 1)
    # ---- skid plates above and below, pressed with ribs and slots
    for sg in (1, -1):
        a, c = V_((0, -3.3, sg * 7.55)), V_((0, 3.0, sg * 5.75)); v = (c - a).normalized(); n = V_((0, -v.z, v.y)) if sg > 0 else V_((0, v.z, -v.y)); n = n if n.z * sg > 0 else -n
        f = face(a, (1, 0, 0), v, n); L = (c - a).length; outline = [(-5.2, 0), (5.2, 0), (5.2, L - 1.4), (3.8, L), (-3.8, L), (-5.2, L - 1.4)]
        outline = [(x, y) for x, y in outline]
        if (f.to_3x3() @ V_(Y)).dot(v) < 0: outline = [(x, -y) for x, y in outline][::-1]; sy = -1
        else: sy = 1
        p.slab("Primary", f @ Matrix.Translation((0, 0, -.35)), outline, .4, .12)
        for x in (-3.4, -1.15, 1.15, 3.4): p.slab("Accent", f @ Matrix.Translation((x, sy * L * .5, 0)), box(-.28, -L * .38, .28, L * .38, .2), .32, .1)
        for x in (-2.28, 0, 2.28):
            for k in range(4): p.slab("Hardware", f @ Matrix.Translation((x, sy * (1.4 + k * 1.25), 0)), box(-.6, -.22, .6, .22, .2), .14, .04)
        for x in (-4.6, 4.6):
            for t_ in (.12, .45, .78): p.bolt(f, x, sy * L * t_, .0, .28)
        pipe(p, "Secondary", [(-5.3, 3.0, sg * 5.75), (5.3, 3.0, sg * 5.75)], .26, 10, 1)
    # ---- side fenders in oxide red behind the lamps, with vents and amber markers
    for s in (1, -1):
        p.slab("Primary", F_(-2.7), [(x, z) for x, z in box(min(s * 6.5, s * 11.0), -4.7, max(s * 6.5, s * 11.0), 4.7, 1.3)], .55, .18)
        for z in (-4.0, 4.0):
            for x in (7.1, 8.5, 10.2): p.bolt(F_(-2.15), s * x, z, 0, .24)
        p.vent(F_(-2.15, s * 8.7, 0), 3.0, 1.5, 4, "Secondary")
        lm = b.node("mark" + ("R" if s > 0 else "L"), (s * 10.9, -.7, 0)); spun(lm, "Glow", (0, 0, 0), (s * .5, .5, 0), [(0, .42), (.6, .4), (1, .1)], 12)
        spun(p, "Accent", (s * 10.5, -1.1, 0), (s * 11.0, -.6, 0), [(0, .6), (.8, .6), (1, .48)], 14)
        # tow shackles
        for z in (-6.2,):
            p.slab("Secondary", F_(1.6, s * 8.2, z + .5), box(-.6, -.6, .6, .6, .2), .7, .1); pipe(p, "Red", [(s * 8.2 - .55, 2.4, z + .3), (s * 8.2 - .75, 3.1, z - .4), (s * 8.2, 3.3, z - 1.0), (s * 8.2 + .75, 3.1, z - .4), (s * 8.2 + .55, 2.4, z + .3)], .24, 10, 4); spun(p, "Gold", (s * 8.2 - .9, 2.4, z + .35), (s * 8.2 + .9, 2.4, z + .35), [(0, .22), (1, .22)], 8)
            pipe(p, "Secondary", [(s * 8.2, 1.7, z + .5), (s * 8.2, .1, z + .7), (s * 6.0, -.2, z + .9)], .3, 8, 1)
    # a number plate wired to the lower tube, crooked, and a patch welded over the upper tank
    pl = face((-3.9, 4.45, -5.15), (1, 0, .09), (-.09, 0, 1), (0, 1, 0)); p.slab("Ivory", pl, box(-1.55, -.75, 1.55, .75, .15), .14, .03); p.band("Secondary", pl, box(-1.55, -.75, 1.55, .75, .15), .05, .2, .14, .06)
    for i, w_ in enumerate((.3, .3, .12, .3, .3)): p.slab("Secondary", pl @ Matrix.Translation((-.95 + i * .48, 0, .13)), box(-w_ / 2, -.38, w_ / 2, .38, .05), .07, .01)
    for x in (-1.2, 1.2): pipe(p, "Detail", [pl @ V_((x, .5, .2)), (-3.9 + x, 4.3, -4.3), (-3.9 + x, 3.6, -4.2)], .07, 5, 3)
    p.patch("Accent", F_(-.7), -2.6, -2.7, 1.9, 1.0, .12, welded=True)
    # ---- the frame on the mech
    for x in (-5.0, 5.0): p.slab("Secondary", F_(-3.6, x), box(-.65, -7.2, .65, 7.2, .3), .8, .14)
    for z in (-6.0, 0, 5.9): pipe(p, "Hardware", [(-10.6, -3.25, z), (10.6, -3.25, z)], .42, 8, 1)
    p.slab("Hardware", F_(-4.0), box(-6.2, -5.2, 6.2, 5.4, 1.2), .5, .14)
    bk = face((0, -4.0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    p.slab("Primary", bk, box(-4.4, -3.6, 4.4, 3.8, 1.0), .14, .05)
    p.vent(face((0, -4.12, 1.4), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 5.4, 3.0, 6, "Secondary")
    stripes(p, face((0, -4.16, -2.2), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 6.0, 1.3, 7, "Gold", "Hardware")
    for x in (-3.8, -1.3, 1.3, 3.8):
        for z in (-3.0, 3.25): p.bolt(bk, x, z, .1, .3)
    for x in (-5.3, 5.3):
        for z in (-4.4, -1.6, 1.6, 4.4): p.bolt(bk, x, z, 0, .36)
    for s in (1, -1):
        braid(p, [(s * 3.6, -4.1, -3.2), (s * 4.8, -4.2, -5.8), (s * 7.6, -3.6, -5.2), (s * 8.4, -2.8, -3.6)], .25, "Gold")
        for z in (-2.45, 2.45): p.slab("Secondary", face((s * 8.7, -2.72, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)), box(-1.3, -1.3, 1.3, 1.3, .4), .25, .08); boltring(p, V_((s * 8.7, -2.98, z)), (1, 0, 0), (0, 0, 1), 1.0, 4, .24, .79)
    b.shine = dict(Primary=(.35, .4), Secondary=(.4, .42), Accent=(.95, .27), Detail=(.9, .3), Copper=(.9, .35), Gold=(.9, .3), Red=(.35, .35), Ivory=(.1, .45), Hardware=(.6, .5))
    chips(p, 30, 3, "Primary", .7)


    return b
