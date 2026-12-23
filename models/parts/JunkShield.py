"""JunkShield, "Microwave". Junk shield, "Microwave". A gutted microwave oven in a roll cage, turned into a field generator: its magnetron, transformer and coils hang out on top. +z is away from the mech"""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(Primary="#d8c590", Secondary="#8f9497", Accent="#c22d1f", Hardware="#17171a", Detail="#c3c6c6", Copper="#d8763a", Red="#b8261c", Gold="#e8b23a", Ivory="#efe9da", Foam="#2b3a30")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Foam"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd468"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def oven(point, _facing):
    """The oven is brightest around the plasma ball and dim amber in its corners, the clock is red, the ball has pale clouds."""
    a = math.radians(22)
    off = point - Vector((0, 0.2, -0.75))
    q = Matrix.Rotation(-a, 3, "X") @ off
    if q.x < -2.7 and q.z > 2.0 and q.y > 4.0:
        return (1.0, 0.36, 0.3)
    if q.y > 3.9:
        return (1.0, 0.9, 0.8)
    d = (point - (Vector((0, 0.2, -0.75)) + Matrix.Rotation(a, 3, "X") @ Vector((1.5, 2.0, 0.2)))).length
    if d < 1.45:
        c = noise.noise(point * 2.1)
        return (1.0, 0.98, 0.95) if c > 0.08 else (1.0, 0.84, 0.5) if c > -0.2 else (0.86, 0.6, 0.3)
    k = min(1, max(0, 1.25 - d / 4.4)) ** 2
    return (0.17 + 0.2 * k, 0.14 + 0.24 * k, 0.25 + 0.3 * k)


SHADES = {"Glow": oven}


def build():
    b = Remake("JunkShield", (14, 14, 14), PAINTS, MESHES); p = b.main; rr = random.Random(5)
    V3 = Vector; Y_ = Vector((0, 1, 0)); A = math.radians(22); C0 = V3((0, .2, -.75)); M = Matrix.Translation(C0) @ Matrix.Rotation(A, 4, "X")  # the oven leans back, so its door looks forward and up
    def B(q, ch, x0, x1, y0, y1, z0, z1, cut=.18, c=.09): q.slab(ch, frame((0, 0, z0), X, Y), box(x0, y0, x1, y1, cut), z1 - z0, min(c, (z1 - z0) * .4), both=True)
    FR = lambda x, z, y: frame((x, y, z), (-1, 0, 0), Z)
    BK = lambda x, z, y: frame((x, y, z), X, Z)
    TP = lambda x, y, z: frame((x, y, z), X, Y)
    RT = lambda y, z, x: frame((x, y, z), Y, Z)
    LT = lambda y, z, x: frame((x, y, z), (0, -1, 0), Z)
    def screws(f, w, h, r=.16):
        for i in (-1, 1):
            for j in (-1, 1): p.bolt(f, i * w, j * h, 0, r)
    with p.placed(M):
        # ---- the case: separate enamel sheets over a dark frame, with gaps at the edges
        B(p, "Primary", -5.3, 5.3, -3.9, -3.5, -3.45, 3.55, .5); B(p, "Primary", -5.4, 5.4, -3.6, 3.8, -3.9, -3.3, .3)
        for s in (-1, 1): p.slab("Primary", (RT if s > 0 else LT)(0, 0, s * 5.02), box(-3.4, -3.45, 3.55, 3.4, .55), .4, .12)
        for x in (-5.15, 5.15):
            for y in (-3.65, 3.55):
                pipe(p, "Hardware", [(x, y, -3.6), (x, y, 3.65)], .32, 8, 1)
                for z in (-3.6, 3.65): p.ball("Detail", (x, y, z), .34, 8)
        for z in (-3.6, 3.65):
            for x in (-5.15, 5.15): pipe(p, "Hardware", [(x, -3.65, z), (x, 3.55, z)], .26, 8, 1)
            pipe(p, "Hardware", [(-5.15, -3.65, z), (5.15, -3.65, z)], .26, 8, 1)
        # the cooking chamber: walls, floor and ceiling
        B(p, "Secondary", -2.35, -1.95, -2.7, 3.8, -3.3, 3.3, .1); B(p, "Secondary", 4.55, 5.0, -2.7, 3.8, -3.3, 3.3, .1); B(p, "Secondary", -1.95, 4.55, -2.9, -2.6, -3.3, 3.3, .1)
        B(p, "Secondary", -5.1, 5.0, -3.5, 3.8, 3.1, 3.5, .2); B(p, "Secondary", -1.95, 4.55, -2.6, 3.8, -3.3, -2.75, .1)
        # front lip of the chamber, with the latch hooks
        for z0, z1 in ((-3.55, -2.75), (2.85, 3.6)): B(p, "Primary", -2.4, 5.35, 3.55, 4.0, z0, z1, .2)
        B(p, "Primary", 4.6, 5.35, 3.55, 4.0, -2.8, 2.9, .15); B(p, "Primary", -2.45, -1.9, 3.55, 4.0, -2.8, 2.9, .15)
        # ---- the door: a red frame around a mesh window
        for x0, x1, z0, z1 in ((-2.15, 5.15, 2.25, 3.35), (-2.15, 5.15, -3.3, -2.2), (-2.15, -1.15, -2.3, 2.35), (4.15, 5.15, -2.3, 2.35)): B(p, "Accent", x0, x1, 4.0, 4.6, z0, z1, .22, .14)
        for x0, x1, z0, z1 in ((-1.3, 4.3, 2.08, 2.3), (-1.3, 4.3, -2.25, -2.03), (-1.3, -1.08, -2.1, 2.15), (4.08, 4.3, -2.1, 2.15)): B(p, "Detail", x0, x1, 4.35, 4.72, z0, z1, .05, .04)
        for i in range(5): x = -.3 + i * .9; pipe(p, "Hardware", [(x, 4.3, -2.15), (x, 4.3, 2.2)], .055, 5, 1)
        for i in range(4): z = -1.2 + i * .85; pipe(p, "Hardware", [(-1.2, 4.3, z), (4.2, 4.3, z)], .055, 5, 1)
        for x in (-1.65, .1, 1.5, 2.9, 4.65):
            for z in (2.8, -2.75): p.bolt(FR(x, z, 4.6), 0, 0, 0, .17)
        for x in (-1.65, 4.65):
            for z in (-.9, .9): p.bolt(FR(x, z, 4.6), 0, 0, 0, .15)
        # the handle: a chrome tube on two brackets, wrapped in tape
        pipe(p, "Detail", [(-1.6, 4.5, 2.0), (-1.6, 5.35, 1.7), (-1.6, 5.4, -1.7), (-1.6, 4.5, -2.0)], .27, 10, 6)
        for z in (-.55, -.25, .05, .35, .65): spun(p, "Hardware", (-1.6, 5.39, z), (-1.6, 5.39, z + .24), [(0, .3), (.2, .36), (.8, .36), (1, .3)], 10)
        for z in (-2.0, 2.0): B(p, "Hardware", -2.05, -1.15, 4.5, 4.85, z - .35, z + .35, .1)
        # hinges on the far edge, one of them replaced by a gate hinge
        for z in (-2.3, 2.3): spun(p, "Detail", (5.4, 4.15, z - .55), (5.4, 4.15, z + .55), [(0, .2), (.05, .34), (.3, .34), (.33, .27), (.66, .27), (.69, .34), (.95, .34), (1, .2)], 12); B(p, "Secondary", 4.55, 5.35, 4.55, 4.75, z - .45, z + .45, .1); p.bolt(FR(4.85, z, 4.75), 0, 0, 0, .15)
        # tape over a crack, and a warning plate
        p.bent("Detail", [(1.9, 4.66, 3.25), (2.3, 4.68, 2.7), (2.7, 4.66, 2.2)], [.6, .6, .6], .06, (1, 0, .8))
        stripes(p, FR(1.5, -3.0, 4.66), 2.6, .5, 6); label(p, FR(3.6, -2.75, 4.62), 1.2, .65, "Gold", 2, 3)
        # ---- the control panel: clock, keys and the big knob
        B(p, "Hardware", -5.2, -2.4, 3.3, 3.8, -3.4, 3.4, .25); B(p, "Primary", -5.05, -2.55, 3.8, 4.3, -3.25, 3.3, .35, .14)
        B(p, "Hardware", -4.8, -2.8, 4.25, 4.45, 1.85, 2.95, .15); p.band("Detail", FR(-3.8, 2.4, 4.3), box(-1.12, -.66, 1.12, .66, .2), 0, .14, 0, .28)
        for r in range(4):
            for c_ in range(3): x = -4.45 + c_ * .65; z = 1.25 - r * .6; p.slab("Accent" if (r, c_) == (3, 2) else "Ivory", FR(x, z, 4.3), box(-.25, -.2, .25, .2, .08), .2, .06)
        spun(p, "Detail", (-3.8, 4.25, -2.0), (-3.8, 4.55, -2.0), [(0, 1.05), (.6, 1.05), (1, .9)], 24); spun(p, "Accent", (-3.8, 4.5, -2.0), (-3.8, 5.15, -2.0), [(0, .82), (.7, .72), (1, .55)], 14); B(p, "Ivory", -3.88, -3.72, 5.12, 5.24, -2.0, -1.35, .03, .02)
        for i in range(9): a = -.6 + (math.pi + 1.2) * i / 8; p.rivet(FR(-3.8 - math.cos(a) * 1.22, -2.0 + math.sin(a) * 1.22, 4.3), 0, 0, 0, .09, True)
        for x in (-4.75, -2.85):
            for z in (-3.0, 3.05): p.bolt(FR(x, z, 4.3), 0, 0, 0, .13)
        # ---- the sides
        p.vent(RT(-1.6, -.4, 5.42), 2.6, 3.6, 8); label(p, RT(1.6, 1.5, 5.42), 2.2, 1.4, "Gold", 4, 8); p.patch("Secondary", RT(1.7, -1.6, 5.42), 0, 0, 2.3, 1.9, .14); p.patch("Detail", RT(-.2, 2.6, 5.42), 0, 0, 1.4, .9, -.25)
        gauge(p, LT(-1.5, 1.3, -5.6), 1.15, "Detail"); p.vent(LT(1.7, 1.6, -5.42), 2.4, 2.2, 5); label(p, LT(1.8, -1.6, -5.42), 1.9, 1.6, "Red", 4, 4)
        B(p, "Secondary", -5.95, -5.35, -.2, 2.9, -3.0, -1.2, .1); [spun(p, "Gold", (-5.9, -2.45 + y_, -1.9), (-6.25, -2.45 + y_, -1.9), [(0, .26), (.7, .26), (1, .16)], 8) for y_ in (2.9, 3.7, 4.5)]
        # wires from the terminal box up to the dial and the coil, and a fuse holder beside it
        for z_, ch in ((-.0, "Red"), (.0, "Hardware")): pass
        pipe(p, "Red", [(-5.9, 2.3, -1.3), (-6.1, 2.6, -.3), (-5.9, 2.2, .6), (-5.6, 1.6, 1.2)], .14, 8, 6); pipe(p, "Hardware", [(-5.9, .2, -1.3), (-6.15, -.6, -.4), (-6.05, -1.4, .9), (-5.75, -2.0, 2.4)], .17, 8, 6); pipe(p, "Gold", [(-5.9, 1.2, -1.3), (-6.05, .6, -.5), (-5.6, -.6, -.2), (-5.5, -1.8, .2)], .11, 8, 6)
        spun(p, "Ivory", (-5.75, -2.6, -2.2), (-5.75, -.9, -2.2), [(0, .3), (.1, .42), (.9, .42), (1, .3)], 12)
        for y in (-2.6, -1.15): spun(p, "Detail", (-5.75, y, -2.2), (-5.75, y + .25, -2.2), [(0, .5), (1, .5)], 12); B(p, "Hardware", -5.75, -5.3, y, y + .25, -2.45, -1.95, .05)
        for s in (-1, 1):
            for y in (-2.9, -.9, 1.1, 2.9):
                for z in (-3.05, 3.0): p.rivet((RT if s > 0 else LT)(s * y, z, s * 5.42), 0, 0, 0, .14)
        # ---- the back: the cooling fan in its round grille, the mains cable coiled on two hooks
        spun(p, "Hardware", (2.2, -3.9, .2), (2.2, -4.25, .2), [(0, 2.35), (.7, 2.35), (1, 2.15)], 32)
        for i in range(3): a = TAU * i / 3; p.ball("Detail", (2.2 + math.cos(a) * 2.2, -4.25, .2 + math.sin(a) * 2.2), .16, 8)
        for r in (.7, 1.3, 1.9): pipe(p, "Detail", [(2.2 + math.cos(TAU * i / 28) * r, -4.85, .2 + math.sin(TAU * i / 28) * r) for i in range(29)], .09, 6, 1)
        for i in range(4): a = TAU * i / 4 + .78; pipe(p, "Detail", [(2.2, -4.9, .2), (2.2 + math.cos(a) * 2.0, -4.85, .2 + math.sin(a) * 2.0), (2.2 + math.cos(a) * 2.4, -4.1, .2 + math.sin(a) * 2.4)], .11, 6, 1)
        spun(p, "Accent", (2.2, -4.8, .2), (2.2, -5.1, .2), [(0, .55), (1, .4)], 16)
        for k in range(4): pipe(p, "Hardware", [(-2.6 + math.cos(TAU * i / 24) * (1.5 - k * .09), -4.15 - k * .17, -.3 + math.sin(TAU * i / 24) * (1.9 - k * .1)) for i in range(25)], .19, 6, 1)
        for z in (1.6, -2.2): B(p, "Detail", -3.0, -2.2, -5.0, -3.8, z - .2, z + .2, .08)
        pipe(p, "Hardware", [(-1.1, -4.3, -.5), (-.5, -4.6, -2.2), (-1.3, -4.3, -3.1)], .19, 8, 6); B(p, "Ivory", -2.1, -1.15, -4.65, -4.0, -3.45, -2.75, .12); [spun(p, "Gold", (-2.05, -4.32 + d, -3.1), (-2.6, -4.32 + d, -3.1), [(0, .09), (1, .09)], 6) for d in (-.17, .17)]
        label(p, BK(-2.6, 2.6, -3.9), 2.4, 1.0, "Gold", 3, 11); stripes(p, BK(1.8, -2.85, -3.92), 3.4, .6, 7)
        for x in (-4.6, -.4, 4.6):
            for z in (-3.0, 3.05): p.bolt(BK(x, z, -3.9), 0, 0, 0, .18)
        # ---- on top, where the lid is gone: the deck with the oven's insides
        B(p, "Hardware", -5.0, 5.0, -3.4, 3.4, 3.45, 3.75, .5)
        for x0, x1, y0, y1 in ((-5.25, 5.25, 3.0, 3.75), (-5.25, 5.25, -3.85, -3.15), (-5.25, -4.55, -3.2, 3.05), (4.55, 5.25, -3.2, 3.05)): B(p, "Primary", x0, x1, y0, y1, 3.5, 3.95, .15)
        for i in range(9): x = -4.4 + i * 1.1; p.rivet(TP(x, 3.38, 3.95), 0, 0, 0, .13); p.rivet(TP(x, -3.5, 3.95), 0, 0, 0, .13)
        # the transformer: a stack of iron sheets with two windings of wire
        for i in range(9):
            x = -4.35 + i * .27
            for y0, y1, z0, z1 in ((-2.6, -1.9, 3.75, 6.0), (1.0, 1.7, 3.75, 6.0), (-1.9, 1.0, 5.5, 6.0), (-1.9, 1.0, 3.75, 4.15), (-.75, -.15, 4.15, 5.5)): B(p, "Secondary" if i % 2 else "Detail", x, x + .22, y0, y1, z0, z1, .06, .03)
        for y0, y1, ch in ((-1.85, -.8, "Copper"), (-.1, .95, "Copper")):
            for k in range(6):
                y = y0 + .09 + k * (y1 - y0 - .18) / 5; pipe(p, ch, [(-4.55, y, 4.2), (-4.55, y, 5.45), (-4.2, y, 5.62), (-2.2, y, 5.62), (-1.85, y, 5.45), (-1.85, y, 4.2)], .1, 6, 4)
            B(p, "Foam", -4.5, -1.9, y0 - .05, y1 + .05, 4.15, 5.45, .25)
        for y in (-2.25, 1.35):
            B(p, "Accent", -4.75, -1.7, y - .2, y + .2, 6.0, 6.25, .08); p.bolt(TP(-4.5, y, 6.25), 0, 0, 0, .15); p.bolt(TP(-1.95, y, 6.25), 0, 0, 0, .15)
        # the magnetron: a steel yoke, a stack of thin fins, and the ceramic nose with its antenna
        B(p, "Secondary", -.95, 1.95, -1.5, 1.5, 3.75, 4.15, .2)
        for s in (-1.45, 1.45): B(p, "Detail", .5 + s - .12, .5 + s + .12, -1.2, 1.2, 4.1, 5.7, .08)
        for i in range(10): z = 4.22 + i * .15; spun(p, "Detail", (.5, 0, z), (.5, 0, z + .06), [(0, 1.2), (1, 1.2)], 24)
        spun(p, "Hardware", (.5, 0, 4.1), (.5, 0, 5.7), [(0, .7), (1, .7)], 16); B(p, "Secondary", -1.05, 2.05, -1.25, 1.25, 5.65, 5.9, .25)
        spun(p, "Ivory", (.5, 0, 5.9), (.5, 0, 6.5), [(0, .72), (.3, .72), (.35, .55), (.55, .55), (.6, .68), (.8, .68), (1, .5)], 20); spun(p, "Copper", (.5, 0, 6.5), (.5, 0, 6.9), [(0, .42), (.6, .42), (.8, .26), (1, .2)], 16)
        for x in (-.75, 1.75):
            for y in (-.95, .95): p.bolt(TP(x, y, 5.9), 0, 0, 0, .16)
        B(p, "Hardware", -.2, 1.2, -1.9, -1.45, 4.2, 5.1, .1); [spun(p, "Gold", (x, -1.85, 4.65), (x, -2.25, 4.65), [(0, .16), (1, .14)], 8) for x in (.15, .85)]
        # the wave guide: a zinc duct from the magnetron down into the chamber
        B(p, "Detail", 2.0, 3.4, -.85, .85, 3.75, 4.7, .15); [B(p, "Secondary", x, x + .16, -1.0, 1.0, 3.75, 4.85, .2) for x in (2.05, 3.2)]
        for x in (2.55, 2.95):
            for y in (-.6, 0, .6): p.rivet(TP(x, y, 4.7), 0, 0, 0, .1)
        # the capacitor, in a strap
        spun(p, "Detail", (3.6, -2.2, 4.45), (3.6, .1, 4.45), [(0, .55), (.05, .78), (.95, .78), (.97, .68), (1, .68)], 20); label(p, TP(3.6, -1.0, 5.2), .9, 1.2, "Accent", 3, 2)
        for y in (-1.85, -.3): pipe(p, "Hardware", [(2.6, y, 3.8), (2.75, y, 4.9), (3.6, y, 5.28), (4.45, y, 4.9), (4.6, y, 3.8)], .13, 6, 3)
        for x in (3.3, 3.9): spun(p, "Gold", (x, .1, 4.5), (x, .5, 4.5), [(0, .16), (1, .12)], 8)
        # a relay board
        B(p, "Foam", 2.0, 4.5, 1.25, 2.95, 3.75, 3.95, .1)
        for x, y, w, h_, c_ in ((2.3, 1.6, .5, .5, "Accent"), (3.0, 1.55, .9, .7, "Hardware"), (3.1, 2.4, .5, .5, "Gold"), (2.35, 2.35, .45, .55, "Ivory")): B(p, c_, x, x + w, y, y + h_ * .8, 3.95, 4.55, .08)
        for i in range(3): spun(p, "Secondary", (4.15, 1.6 + i * .5, 3.95), (4.15, 1.6 + i * .5, 4.6), [(0, .2), (.9, .2), (1, .12)], 10)
        # the wires
        pipe(p, "Red", [(-1.85, -.8, 5.3), (-1.1, -1.9, 5.7), (-.2, -2.2, 4.9), (.15, -2.2, 4.65)], .13, 8, 6); pipe(p, "Red", [(.85, -2.2, 4.65), (2.0, -2.5, 5.3), (3.3, .5, 5.1), (3.3, .45, 4.5)], .13, 8, 6)
        pipe(p, "Gold", [(-2.9, 1.05, 5.0), (-2.0, 2.6, 5.5), (.3, 2.3, 4.4), (2.2, 2.0, 4.3)], .11, 8, 6); pipe(p, "Hardware", [(3.9, .45, 4.5), (4.6, 1.0, 5.0), (5.6, .5, 4.3), (5.75, .2, 2.0), (5.4, .4, .9)], .15, 8, 6)
        # copper coil that spills over the side of the case, wound on a ceramic core
        spun(p, "Ivory", (-5.75, -2.6, 3.0), (-5.75, 1.0, 3.0), [(0, .35), (.04, .55), (.96, .55), (1, .35)], 14); coil(p, "Copper", (-5.75, -2.35, 3.0), (-5.75, .75, 3.0), .66, 11, .12, 6, 12)
        for y in (-2.6, .95): B(p, "Hardware", -5.95, -5.2, y - .2, y + .2, 2.4, 3.5, .1); p.bolt(LT(y, 3.0, -5.95), 0, 0, 0, .15)
        pipe(p, "Copper", [(-5.75, .75, 3.65), (-5.4, 1.8, 4.6), (-4.4, 1.9, 5.2), (-3.6, 1.0, 5.0)], .12, 6, 6); pipe(p, "Copper", [(-5.75, -2.35, 3.65), (-5.5, -3.2, 4.4), (-4.2, -2.9, 4.6), (-3.6, -1.9, 4.6)], .12, 6, 6)
        # ---- the roll cage of bent pipe, with welded clamps
        for y in (-2.3, 2.5):
            pipe(p, "Accent", [(-6.15, y, -4.2), (-6.3, y, -2), (-6.3, y, 3.2), (-5.8, y, 5.6), (-4.4, y, 6.55), (0, y, 6.75), (4.4, y, 6.55), (5.8, y, 5.6), (6.3, y, 3.2), (6.3, y, -2), (6.15, y, -4.2)], .32, 10, 4)
            for s in (-1, 1):
                for z in (-2.4, 1.0):
                    B(p, "Hardware", min(s * 5.3, s * 6.7), max(s * 5.3, s * 6.7), y - .45, y + .45, z - .4, z + .4, .12); p.bolt((RT if s > 0 else LT)(y, z, s * 6.7), 0, 0, 0, .2)
        for x, z in ((-6.25, 4.3), (6.25, 4.3), (-6.3, -.7), (6.3, -.7)):
            pipe(p, "Accent", [(x, -2.3, z), (x, 2.5, z)], .26, 8, 1)
            for y in (-2.3, 2.5): spun(p, "Secondary", (x, y - .45, z), (x, y + .45, z), [(0, .36), (.2, .46), (.8, .46), (1, .36)], 10)
    # ---- the foot: a dark plate on the mech, two wedge cheeks that hold the oven at its slant, and four sprung mounts
    B(p, "Hardware", -6.0, 6.0, -5.0, 4.6, -7.0, -6.35, 1.2); B(p, "Hardware", -5.3, 5.3, -4.3, 3.9, -6.35, -6.05, .9)
    for i in range(13): x = -4.8 + i * .8; B(p, "Secondary", x, x + .3, 3.15, 3.8, -6.05, -5.9, .08, .03)
    # between the cheeks: the old battery that keeps the field up when the engine stops
    B(p, "Foam", -2.9, .9, .5, 3.0, -6.05, -4.45, .25, .12); B(p, "Hardware", -3.0, 1.0, .4, 3.1, -4.5, -4.2, .25); label(p, frame((-1.0, 3.02, -5.3), (-1, 0, 0), Z), 2.6, 1.1, "Gold", 3, 21)
    for x, ch in ((-2.3, "Accent"), (.3, "Hardware")): spun(p, "Gold", (x, 2.2, -4.25), (x, 2.2, -3.75), [(0, .36), (.5, .34), (.55, .22), (1, .2)], 10); pipe(p, ch, [(x, 2.2, -3.85), (x * 1.3, 3.2, -3.9), (x * 1.6 + .6, 3.6, -4.9), (x * 1.5 + 1.2, 2.2, -5.95), (x * 1.4 + 1.6, .2, -5.8)], .2, 8, 6)
    for x in (-1.9, -.1): B(p, "Detail", x - .16, x + .16, .3, 3.2, -4.2, -4.02, .06, .04)
    spun(p, "Secondary", (2.0, 2.0, -6.05), (2.0, 2.0, -4.6), [(0, .8), (.1, .9), (.9, .9), (1, .7)], 20); spun(p, "Accent", (2.0, 2.0, -4.62), (2.0, 2.0, -4.3), [(0, .45), (1, .35)], 10); coil(p, "Copper", (3.55, 1.7, -5.95), (3.55, 1.7, -4.7), .55, 6, .13, 6, 14); spun(p, "Ivory", (3.55, 1.7, -6.05), (3.55, 1.7, -4.55), [(0, .35), (1, .35)], 10)
    under = lambda y: (M @ V3((0, 0, -3.9))).z + (y - (M @ V3((0, 0, -3.9))).y) * math.tan(A) + .15
    for x in (-3.9, 3.9):
        f = frame((x - .3, 0, 0), Y, Z); p.slab("Hardware", f, [(-3.6, -6.2), (3.0, -6.2), (3.0, under(3.0)), (-3.6, max(under(-3.6), -6.0))], .6, .12)
        s = 1 if x > 0 else -1
        for y in (-2.4, 0, 2.0): p.bolt((RT if s > 0 else LT)(y, (under(y) - 6.2) / 2, x + s * .3), 0, 0, 0, .2)
        B(p, "Accent", x - .55, x + .55, -3.4, 2.8, -6.2, -5.75, .2)
    pipe(p, "Secondary", [(-3.9, -.4, -5.2), (3.9, -.4, -5.2)], .3, 10, 1); pipe(p, "Secondary", [(-3.9, 1.6, -4.7), (3.9, 1.6, -4.7)], .22, 8, 1)
    for x in (-5.45, 5.45):
        for y in (-3.6, 3.2): spring(p, (x, y, -6.35), (x, y, -4.9), .48, 4.5, .13, "Detail"); spun(p, "Accent", (x, y, -4.95), (x, y, -4.55), [(0, .72), (.7, .72), (1, .5)], 12); p.bolt(TP(x, y, -4.55), 0, 0, 0, .2)
        pipe(p, "Accent", [(x, -3.6, -4.75), (x * 1.04, -1.5, -4.0), M @ V3((x * 1.1, -2.3, -3.6))], .24, 8, 4)
    for x in (-4.6, -2.0, 2.0, 4.6):
        p.bolt(TP(x, -4.55, -6.35), 0, 0, 0, .3); p.bolt(TP(x, 4.2, -6.35), 0, 0, 0, .3)
    # ---- the lit pieces
    def nd(name, at, soft=.0): return b.node(name, tuple(M @ V3(at)), (A, 0, 0), soft)
    q = b.node("liner", (0, 0, 0)); 
    with q.placed(M):
        bmesh.ops.create_grid(q.mesh["Glow"], x_segments=18, y_segments=16, size=1.0, matrix=M @ Matrix.Translation((1.3, -2.55, .17)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Diagonal((3.23, 2.9, 1.0, 1.0))); q.slab("Glow", TP(0, 0, -2.74), box(-1.93, -2.55, 4.53, 3.6), .04, .01)
        for x0 in (-1.93, 4.49): B(q, "Glow", x0, x0 + .04, -2.55, 3.7, -2.73, 3.06, 0, .005)
        B(q, "Glow", -1.93, 4.53, -2.55, 3.6, 3.04, 3.08, 0, .005)
    q = b.node("fan", tuple(M @ V3((2.2, -4.42, .2))), (A, 0, 0), .0)
    for i in range(7):
        a = TAU * i / 7; e = V3((math.cos(a), 0, math.sin(a))); t = V3((-math.sin(a), 0, math.cos(a)))
        q.bent("Secondary", [e * .35, e * 1.1, e * 1.9], [.7, 1.0, 1.2], .07, [t + Y_ * .5, t + Y_ * .4, t + Y_ * .3], .02)
    # the turning glass plate with a little coil on it: that is where the field is born
    t_ = nd("plate", (1.45, 1.05, -2.45)); spun(t_, "Detail", (0, 0, 0), (0, 0, .25), [(0, 2.35), (.3, 2.7), (.8, 2.75), (1, 2.6), (1, 2.3), (.7, 2.2)], 36)
    spun(t_, "Ivory", (0, 0, .2), (0, 0, .8), [(0, 1.0), (.5, .85), (.6, .6), (1, .55)], 20); coil(t_, "Copper", (0, 0, .7), (0, 0, 2.0), 1.3, 3.5, .15, 8, 20)
    for i in range(8): a = TAU * i / 8; t_.slab("Hardware", TP(math.cos(a) * 2.45, math.sin(a) * 2.45, .2), box(-.17, -.17, .17, .17, .05), .15, .03)
    for i in range(3): a = TAU * i / 3; pipe(t_, "Copper", [(math.cos(a) * 1.05, math.sin(a) * 1.05, .7), (math.cos(a) * 1.8, math.sin(a) * 1.8, .45), (math.cos(a) * 2.1, math.sin(a) * 2.1, .25)], .09, 6, 4)
    # the ball of plasma that hangs over the coil
    q = b.node("ball", (0, 0, 0))
    bmesh.ops.create_icosphere(q.mesh["Glow"], subdivisions=4, radius=1.25, matrix=Matrix.Translation(M @ V3((1.5, 2.0, .2))))
    # the clock: seven-segment digits, one of which flickers
    SEG = {"a": (0, .34, 1), "g": (0, 0, 1), "d": (0, -.34, 1), "f": (.14, .17, 0), "b": (-.14, .17, 0), "e": (.14, -.17, 0), "c": (-.14, -.17, 0)}
    def digit(q, x, z, s):
        for k in s:
            dx, dz, h = SEG[k]; q.slab("Glow", FR(x + dx, z + dz, 4.47), box(-.11, -.035, .11, .035) if h else box(-.035, -.13, .035, .13), .05, .012)
    q = b.node("digits", (0, 0, 0))
    with q.placed(M):
        digit(q, -3.15, 2.4, "abdeg"); digit(q, -3.65, 2.4, "abcdef")
        for z in (2.25, 2.55): q.slab("Glow", FR(-3.98, z, 4.47), box(-.045, -.045, .045, .045), .05, .01)
        digit(q, -4.3, 2.4, "bc")
    q = b.node("digit", (0, 0, 0))
    with q.placed(M): digit(q, -4.62, 2.4, "bc")
    q = b.node("lamps", (0, 0, 0))
    with q.placed(M):
        for i, x in enumerate((-4.5, -3.95, -3.4)): spun(q, "Glow", (x, 4.28, -3.02), (x, 4.45, -3.02), [(0, .15), (1, .1)], 8)
        spun(q, "Glow", (3.9, 2.55, 4.55), (3.9, 2.55, 4.72), [(0, .14), (1, .1)], 8)
    b.spots.update(tilt=A, centre=list(C0), core=list(M @ V3((1.5, 2.0, .2))), nose=list(M @ V3((.5, 0, 6.9))), clip=[list(M @ V3((-1.85, -.8, 5.3)))])
    b.shine = dict(Primary=(.25, .38), Secondary=(.75, .42), Accent=(.3, .36), Detail=(.9, .28), Hardware=(.55, .5), Copper=(.95, .28), Red=(.3, .4), Gold=(.7, .34), Ivory=(.15, .4), Foam=(.2, .6))
    chips(p, 90, 3, "Primary", 1.0); chips(p, 30, 6, "Accent", .7)


    return b
