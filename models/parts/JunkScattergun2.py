"""Boiler Pump: a pump gun made of water pipe, with threaded couplings on the barrel, a tap on each side and a wooden block as the pump.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, flat_, junk_look, patch, rust, strap, torn, weld, wire

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {
    "Primary": [("*", ("Primary", "Red"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 9000
KEEP = []  # the clean low node that the far model keeps as it is: barrels, shells, bearings


# ---- shapes of this gun

def lathe(q, ch, x, z, prof, sides=12, caps=True):
    """A clean turned piece along y: (y, radius) pairs."""
    q.loft(ch, FLAT, [[(x + math.cos(TAU * (i + 0.5) / sides) * r, y, z + math.sin(TAU * (i + 0.5) / sides) * r) for i in range(sides)] for y, r in prof], caps)


def barrel(k, ch, lip, x, z, y0, end, r, sides=12):
    """An open, deep barrel: a thick pipe, a dark bore and a welded collar at the mouth."""
    lathe(k, ch, x, z, [(y0, r), (end, r), (end, r * 0.74), (end - 0.5, r * 0.7), (y0, r * 0.7)], sides, False)
    lathe(k, "Hardware", x, z, [(end - 3.0, r * 0.66), (end - 0.08, r * 0.76), (end - 0.08, r * 0.64), (end - 3.0, r * 0.55)], sides, False)
    lathe(k, "Hardware", x, z, [(end - 3.2, r * 0.66), (end - 2.9, r * 0.66)], 8)
    lathe(k, lip, x, z, [(end - 1.2, r * 0.95), (end - 1.05, r * 1.22), (end - 0.35, r * 1.22), (end - 0.2, r * 0.95)], sides, False)


def side(x, y, z, s):
    """A plane on a flank that looks out: u runs along y, v along z."""
    return face((x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def plan(x, y, z, s):
    """A plane on the top or the underside that looks out: u runs along x, v along y."""
    return face((x, y, z), (1, 0, 0), (0, 1, 0), (0, 0, s))


def prism(q, ch, x0, x1, pts, cham=0.3):
    """An outline in (y, z), drawn across the gun from x0 to x1."""
    q.slab(ch, frame((x0, 0, 0), (0, 1, 0), (0, 0, 1)), pts, x1 - x0, cham, True if x1 - x0 > 2.5 * cham else False)


def cross(q, ch, y0, y1, pts, cham=0.2):
    """An outline in (x, z), from y0 to y1: collars and clamps."""
    q.slab(ch, frame((0, y1, 0), (1, 0, 0), (0, 0, 1)), pts, y1 - y0, cham)


def sheet(q, ch, f, w, h, seed, holes=()):
    torn(q, ch, flat_(f, w, h), 7, 5, 0.34, holes=holes, jag=0.42, seed=seed)


def head(k, at, out, r=0.32, ch="Detail"):
    """A bolt head that the far model keeps."""
    at, out = V(at), V(out).normalized()
    spun(k, ch, at - out * 0.15, at + out * 0.28, [(0, r), (0.75, r), (1, r * 0.65)], 6)


def bearings(p, k, o, x0, r=2.3):
    """The round black bearing on both flanks, on a welded scrap flange."""
    for s, plate_, cap in ((1, "Secondary", "Accent"), (-1, "Accent", "Secondary")):
        f = side(s * x0, 0.0, 0.0, s)
        k.slab(plate_, f, [(-2.6, -1.9), (-1.6, -2.75), (1.9, -2.55), (2.6, -1.1), (2.35, 2.2), (0.5, 2.75), (-2.1, 2.45), (-2.75, 0.8)], 0.55, 0.14)
        for y, z in ((-2.05, -1.8), (1.95, -1.85), (1.8, 1.9), (-1.95, 1.8)):
            head(k, (s * (x0 + 0.55), y, z), (s, 0, 0), 0.34)
        xs = lambda x: (s * x, 0, 0)
        spun(KEEP[0], "Hardware", xs(x0 + 0.4), xs(5.7), [(0, r * 0.92), (0.2, r), (0.45, r), (0.55, r * 0.86), (0.72, r), (0.92, r), (1, r * 0.9)], 14)
        spun(KEEP[0], "Detail", xs(5.55), xs(5.86), [(0, r * 0.66), (1, r * 0.6)], 14)
        spun(KEEP[0], cap, xs(5.8), xs(6.0), [(0, 0.85), (1, 0.7)], 6)
        for i in range(5):  # one bolt of six is missing
            t = TAU * i / 6 + 0.5
            head(o, (s * 5.7, math.cos(t) * r * 0.82, math.sin(t) * r * 0.82), (s, 0, 0), 0.24)
        weld(o, [(s * (x0 + 0.6), math.cos(t / 10 * TAU) * r * 1.05, math.sin(t / 10 * TAU) * r * 1.05) for t in range(11)], 0.2)


def shell(k, x, y, z0, z1, case, r=0.68):
    """A standing shotgun shell: colored case, brass base with its rim on top."""
    at = lambda z: (x, y, z)
    spun(KEEP[0], case, at(z0), at(z1 - 1.0), [(0, r * 0.82), (0.1, r), (1, r)], 10)
    spun(KEEP[0], "Accent", at(z1 - 1.05), at(z1), [(0, r * 1.05), (0.76, r * 1.05), (1, r * 1.17)], 10)


def shells(p, k, o, x, y0, n, cases, z0=-2.1, z1=2.1, step=1.55):
    """A shell saddle on each flank, `x` out from the middle."""
    for s in (1, -1):
        ys = [y0 + step * i for i in range(n)]
        ya, yb = ys[0] - 0.95, ys[-1] + 0.95
        k.slab("Hardware", side(s * (x - 0.85), 0, 0, s), box(*sorted((s * ya, s * yb))[:1], z0 + 0.1, sorted((s * ya, s * yb))[1], z1 - 1.2, 0.35), 0.4, 0.1)
        for i, y in enumerate(ys):
            shell(k, s * x, y, z0 + (0.2 if i == 1 else 0), z1 + (0.25 if i == 1 else 0), cases[i % len(cases)])
        for z, c in ((z0 + 0.75, "Hardware"), (z0 + 1.85, "Detail")):
            prism(k, c, *sorted((s * (x + 0.45), s * (x + 0.9))), [(ya, z - 0.3), (yb, z - 0.18), (yb, z + 0.3), (ya, z + 0.18)], 0.08)
            for y in (ya + 0.3, yb - 0.3):
                head(k, (s * (x + 0.9), y, z), (s, 0, 0), 0.26)
            for y in (ya, yb):
                prism(k, c, *sorted((s * (x - 0.6), s * (x + 0.8))), [(y - 0.2, z - 0.3), (y + 0.2, z - 0.3), (y + 0.2, z + 0.3), (y - 0.2, z + 0.3)], 0.06)


def gap(p, k, o, x, y, z, s, w, h, seed):
    """Where a plate is gone: a dark hole with a spring, a rod and a broken rib in it."""
    f = side(s * x, y, z, s)
    k.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2, 0.4), 0.12, 0.04)
    X_ = x + 0.45
    spun(k, "Detail", (s * X_, y - w / 2 + 0.2, z + 0.55), (s * X_, y + w / 2 - 0.2, z + 0.55), [(0, 0.34), (1, 0.34)], 8)
    for i in range(int(w / 0.75)):
        yy = y - w / 2 + 0.55 + i * 0.7
        spun(k, "Accent" if seed % 2 else "Secondary", (s * X_, yy, z + 0.55), (s * X_, yy + 0.32, z + 0.55), [(0, 0.55), (0.2, 0.66), (0.8, 0.66), (1, 0.55)], 8)
    pipe(o, "Red", [(s * X_, y - w / 2, z - 0.6), (s * (X_ + 0.35), y - 0.4, z - 1.1), (s * X_, y + w / 2, z - 0.7)], 0.3, 6)
    for yy in (y - w / 2 + 0.15, y + w / 2 - 0.15):
        prism(k, "Detail", *sorted((s * x, s * (x + 0.95))), [(yy - 0.25, z - h / 2), (yy + 0.25, z - h / 2), (yy + 0.25, z + h / 2), (yy - 0.25, z + h / 2)], 0.08)
        head(k, (s * (x + 0.95), yy, z - h / 2 + 0.45), (s, 0, 0), 0.24)


def scars(k, spots, seed=3):
    """Rust blotches on flat plates: (x, y, z, s) on a flank."""
    for i, (x, y, z, s) in enumerate(spots):
        rust(k, flat_(side(s * x, y, z, s), 2.0, 1.8), 0.5, 0.5, 0.34, 0.3, seed + i, lift=0.2)


def rivets(o, pts, out, r=0.22):
    for at in pts:
        head(o, at, out, r)

MUZZLE = (0, 11.9, 1.7)
ZB, ZT, RB = 1.7, -1.45, 1.3  # the barrel, the tube under it


def build():
    b = Remake("JunkScattergun2", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    KEEP[:] = [b.node("keep", soft=0)]
    kk, k = KEEP[0], p
    o = b.node("orn", ornament=True)

    def coupling(x, z, y, long, r, ch="Accent"):
        """A threaded pipe coupling: a six-sided nut between two round lips."""
        lathe(kk, ch, x, z, [(y, r * 0.9), (y + 0.16, r), (y + long - 0.16, r), (y + long, r * 0.9)], 8)
        for yy in (y - 0.22, y + long - 0.02):
            lathe(kk, "Detail", x, z, [(yy, r * 0.82), (yy + 0.24, r * 0.82)], 8)

    def threads(x, z, y, n, r):
        for i in range(n):
            lathe(o, "Hardware", x, z, [(y + i * 0.3, r - 0.15), (y + i * 0.3 + 0.08, r + 0.1), (y + i * 0.3 + 0.16, r - 0.15)], 12, False)

    # ---- the barrel: water pipe in three lengths, screwed together
    barrel(kk, "Detail", "Secondary", 0, ZB, -2.0, 11.96, RB)
    coupling(0, ZB, 0.6, 1.25, 1.78, "Accent")
    threads(0, ZB, 2.15, 2, RB)

    def about(y0, ax, az, ch, prof, sides):
        """A collar that sits crooked on the barrel."""
        m = Matrix.Translation((0, y0, ZB)) @ Matrix.Rotation(ax, 4, "X") @ Matrix.Rotation(az, 4, "Z")
        kk.loft(ch, FLAT, [[tuple(m @ V((math.cos(TAU * (i + 0.5) / sides) * r, y, math.sin(TAU * (i + 0.5) / sides) * r))) for i in range(sides)] for y, r in prof], True)

    about(8.9, 0.19, -0.22, "Accent", [(-0.5, 1.55), (-0.36, 1.76), (0.36, 1.76), (0.5, 1.55)], 8)
    about(9.6, 0.19, -0.22, "Detail", [(-0.12, 1.5), (0.14, 1.5)], 8)
    # where a third coupling was lost: wire, wound by hand, with its end left over
    coil(kk, "Detail", (0, 4.75, ZB), (0, 6.55, ZB), 1.45, 4.3, 0.19, 5, 12)
    pipe(kk, "Detail", [(1.45, 6.5, ZB), (1.95, 6.65, ZB + 0.45), (1.6, 6.95, ZB + 0.55)], 0.13, 5)

    def wrap(y, long, r, a0, turn):
        return lambda u, v: (math.cos(math.radians(a0 + turn * (1 - u))) * r, y + long * v, ZB + math.sin(math.radians(a0 + turn * (1 - u))) * r)

    # a torn tin sleeve, and rust on the pipe
    sleeve = wrap(2.65, 1.45, 1.5, -100, 345)
    torn(kk, "Primary", sleeve, 14, 2, 0.26, jag=0.75, seed=8)
    for u, a0 in ((0.62, 0), (0.25, 0)):
        rust(kk, sleeve, u, 0.55, 0.075, 0.34, int(u * 40), lift=0.17)
    for y, a0, seed in ((10.2, 40, 3), (10.0, 190, 4), (7.9, 85, 5), (1.9, 100, 6)):
        rust(kk, wrap(y - 0.6, 1.2, RB, a0 - 50, 100), 0.5, 0.5, 0.33, 0.36, seed, lift=0.09)
    head(p, (0, 10.6, ZB + RB + 0.1), (0, 0, 1), 0.36, "Accent")

    # ---- the tube magazine: a second, thinner pipe with a screwed cap
    lathe(kk, "Hardware", 0, ZT, [(-2.0, 0.98), (9.0, 0.98)], 12)
    coupling(0, ZT, 8.5, 1.2, 1.35, "Secondary")
    lathe(kk, "Detail", 0, ZT, [(9.9, 0.75), (10.5, 0.55)], 6)
    # a strap that ties both pipes together
    cross(p, "Primary", 6.7, 7.5, [(-1.35, ZT - 1.1), (1.35, ZT - 1.1), (1.75, ZT), (0.9, 0.1), (1.75, ZB - 0.3), (1.6, ZB + 1.0), (0.7, ZB + 1.72), (-0.7, ZB + 1.72), (-1.6, ZB + 1.0), (-1.75, ZB - 0.3), (-0.9, 0.1), (-1.75, ZT)])
    for s in (1, -1):
        head(p, (s * 1.75, 7.1, ZT), (s, 0, 0), 0.34)
        head(p, (s * 1.75, 7.1, ZB - 0.3), (s, 0, 0), 0.34)
        # the clamp is tied down to the magazine with wire, because one bolt would not do
        for y0, y1 in ((6.2, 7.9), (7.9, 6.3)):
            pipe(kk, "Detail", [(s * 0.95, y0, ZT - 0.55), (s * 1.93, (y0 + y1) / 2, 0.15), (s * 1.6, y1, ZB - 0.75)], 0.14, 5)
    coil(kk, "Detail", (0, 5.95, ZT), (0, 6.75, ZT), 1.08, 2.5, 0.15, 5, 10)
    coil(kk, "Detail", (0, 7.4, ZT), (0, 8.35, ZT), 1.08, 3, 0.15, 5, 10)

    # ---- the pump: a block of timber, grooved, split and wired back together
    wood = [(0.9, ZT - 1.35), (1.7, ZT - 2.0), (5.7, ZT - 2.0), (6.3, ZT - 1.3), (6.3, ZT + 0.9), (0.9, ZT + 0.9)]
    prism(p, "Primary", -1.95, 1.95, wood, 0.4)
    for y in (1.6, 5.0):
        cross(p, "Hardware", y, y + 0.55, box(-2.08, ZT - 2.1, 2.08, ZT + 0.45, 0.55), 0.08)
        wire(o, (0, y + 0.6, ZT - 0.6), (0, y + 1.0, ZT - 0.6), 1.9, 2, 0.11)
    for s in (1, -1):  # the grain: long splits in the timber
        tin = side(s * 2.08, 3.45 - 0.15 * s, ZT - 0.7, s)
        patch(kk, "Secondary" if s > 0 else "Accent", tin, 2.7, 1.9, 90 + s, 0.16 * s)
        rust(kk, flat_(tin, 2.7, 1.9), 0.62, 0.42, 0.22, 0.26, 93 + s, lift=0.24)
    for s in (1, -1):
        strap(p, [(s * 2.15, 1.2, ZT + 0.6), (s * 2.25, 3.0, ZT + 0.95), (s * 2.25, 4.6, ZT + 0.55), (s * 2.15, 6.0, ZT + 0.75)], 0.6, (0, 0, 1), "Detail", 0.3)
        rivets(p, [(s * 2.3, y, ZT + 0.75) for y in (2.0, 3.8, 5.4)], (s, 0, 0), 0.3)
        # the two action bars that pull the breech
        prism(p, "Detail", *sorted((s * 1.1, s * 1.55)), [(-2.2, ZT + 0.55), (1.2, ZT + 0.55), (1.2, ZT + 1.15), (-2.2, ZT + 1.15)], 0.1)
    patch(p, "Accent", plan(0.1, 3.4, ZT - 2.2, -1), 2.8, 2.2, 5, 0.3)

    # ---- the breech: a boiler box of flat riveted plates
    core = [(-11.4, -2.4), (-10.4, -3.3), (-2.8, -3.3), (-1.7, -2.2), (-1.7, 2.7), (-2.8, 3.3), (-10.4, 3.3), (-11.4, 2.2)]
    prism(k, "Hardware", -2.15, 2.15, core, 0.45)
    for s, c1, c2 in ((1, "Secondary", "Primary"), (-1, "Primary", "Secondary")):
        sheet(p, c1, side(s * 2.3, -9.7, 0.0, s), 3.0, 5.8, 20 + s, [(0.45, 0.3, 0.11)])
        sheet(p, c1, side(s * 2.3, -3.0, 0.4, s), 2.2, 5.0, 22 + s)
        # the gap between them: a water tap screwed straight into the works
        gap(p, k, o, 2.15, -4.4, 1.0, s, 2.4, 2.8, 1 if s > 0 else 2)
        y = -5.2
        spun(kk, "Detail", (s * 2.2, y, -1.9), (s * 4.0, y, -1.9), [(0, 0.85), (0.2, 0.85), (0.25, 0.6), (1, 0.6)], 10)
        spun(kk, "Accent", (s * 3.0, y, -1.9), (s * 3.55, y, -1.9), [(0, 0.95), (1, 0.95)], 6)
        pipe(kk, "Accent", [(s * 3.9, y, -1.9), (s * 4.8, y + 0.2, -1.9), (s * 5.1, y + 0.5, -2.8), (s * 5.1, y + 0.6, -3.5)], 0.5, 6, 2)
        spun(kk, "Detail", (s * 5.1, y + 0.6, -3.3), (s * 5.1, y + 0.6, -3.8), [(0, 0.7), (1, 0.7)], 8)
        spun(p, "Detail", (s * 4.4, y + 0.1, -1.6), (s * 4.4, y + 0.1, -0.6), [(0, 0.3), (1, 0.3)], 6)
        for a in (0, 1):
            prism(kk, "Primary", *sorted((s * (4.4 - (1.0 if a else 0.25)), s * (4.4 + (1.0 if a else 0.25)))),
                  [(y + 0.1 - (0.25 if a else 1.1), -0.75), (y + 0.1 + (0.25 if a else 1.1), -0.75), (y + 0.1 + (0.25 if a else 1.1), -0.3), (y + 0.1 - (0.25 if a else 1.1), -0.3)], 0.1)
        head(kk, (s * 4.4, y + 0.1, -0.3), (0, 0, 1), 0.3)
        strap(p, [(s * 2.6, -11.2, -2.0), (s * 2.95, -9.6, -2.75), (s * 2.95, -3.4, -2.8), (s * 2.6, -1.9, -1.8)], 0.7, (0, 0, 1), "Hardware", 0.32)
        rivets(p, [(s * 2.52, yy, z) for yy, z in ((-10.9, 2.3), (-10.9, -1.0), (-8.5, 2.4), (-2.3, 2.4), (-2.3, -1.6), (-4.0, -1.8))], (s, 0, 0), 0.3)
        patch(p, "Accent" if s > 0 else "Primary", side(s * 2.45, -4.2, -1.3, s), 2.4, 1.7, 80 + s, 0.22 * s)
        weld(o, [(s * 2.55, -1.75, z) for z in (-2.0, -0.6, 0.8, 2.2)], 0.22)
        for i, (yy, z) in enumerate(((-10.0, 1.6), (-9.0, -1.3), (-2.9, 0.8))):
            rust(p, flat_(side(s * 2.5, yy, z, s), 1.8, 1.7), 0.5, 0.5, 0.36, 0.3, 40 + i + s, lift=0.14)
    strap(kk, [(2.5, -7.0, -2.9), (4.55, -6.0, -2.75), (4.55, -5.0, -1.05), (2.5, -3.9, -0.45)], 0.75, (0, 1, 0), "Detail", 0.3)
    for y, z in ((-6.95, -2.85), (-3.95, -0.5)):
        head(kk, (2.75, y, z), (1, 0, 0), 0.36, "Accent")
    shells(p, k, o, 3.35, -10.3, 3, ("Secondary", "Primary", "Primary"), -0.9, 2.9, 1.55)
    bearings(p, k, o, 2.55)
    # pipes: an elbow from the breech into the magazine and one over the top
    pipe(p, "Accent", [(0, -2.2, -2.9), (0, -0.9, -3.1), (0, -0.1, -2.5), (0, 0.1, ZT)], 0.55, 8, 3)
    pipe(p, "Detail", [(1.2, -10.6, 3.2), (1.5, -9.6, 4.0), (1.5, -4.0, 4.0), (1.0, -2.6, 3.0)], 0.42, 6, 3)
    for y in (-8.8, -4.8):
        lathe(p, "Primary", 1.5, 4.0, [(y, 0.62), (y + 0.7, 0.62)], 8)
    # the hand wheel of the tap on top
    spun(kk, "Detail", (-0.5, -7.0, 3.2), (-0.5, -7.0, 4.5), [(0, 0.7), (0.4, 0.7), (0.45, 0.35), (1, 0.35)], 8)
    wheel = [(-0.5 + math.cos(TAU * i / 12) * 1.35, -7.0 + math.sin(TAU * i / 12) * 1.35, 4.55) for i in range(12)]
    pipe(kk, "Primary", wheel + wheel[:1], 0.3, 6, 1)
    for u, v in ((1.35, 0.22), (0.22, 1.35)):
        kk.slab("Primary", plan(-0.5, -7.0, 4.4, 1), box(-u, -v, u, v), 0.3, 0.06)
    head(p, (-0.5, -7.0, 4.7), (0, 0, 1), 0.34, "Accent")

    # ---- covers over and under, patches, the back
    sheet(p, "Primary", plan(-0.5, -3.6, 3.45, 1), 3.2, 3.4, 61, [(0.55, 0.5, 0.12)])
    sheet(p, "Secondary", plan(-0.4, -9.4, 3.45, 1), 3.2, 3.0, 62)
    sheet(p, "Primary", plan(0.0, -4.4, -3.45, -1), 4.0, 4.2, 63)
    sheet(p, "Secondary", plan(0.1, -8.8, -3.45, -1), 3.8, 3.8, 64, [(0.4, 0.6, 0.12)])
    patch(p, "Accent", plan(0.4, -6.4, -3.75, -1), 2.6, 2.2, 70, 0.3)
    rivets(p, [(x, y, -3.6) for x in (-1.6, 1.6) for y in (-3.0, -8.0, -10.2)], (0, 0, -1), 0.3)
    cross(p, "Detail", -7.9, -7.3, box(-2.45, -3.85, 2.45, -2.8, 0.2), 0.1)
    cross(p, "Red", -11.85, -11.25, [(-2.4, -1.9), (-1.6, -2.8), (1.9, -2.6), (2.45, -1.5), (2.25, 2.3), (1.3, 2.9), (-2.0, 2.6), (-2.5, 1.2)])
    lathe(p, "Secondary", 0, 0.1, [(-11.93, 1.35), (-11.85, 1.6), (-11.6, 1.6)], 12)
    lathe(kk, "Accent", 0, 0.1, [(-12.12, 0.56), (-12.08, 0.66), (-11.8, 0.66)], 6)
    for x, z in ((-1.8, -1.9), (1.7, -1.8), (-1.8, 1.8)):
        head(p, (x, -11.85, z), (0, -1, 0), 0.34)
    tin = face((1.3, -11.8, 1.85), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    patch(kk, "Primary", tin, 2.3, 1.7, 31, -0.45)
    rust(kk, flat_(tin, 2.3, 1.7), 0.42, 0.5, 0.2, 0.25, 33, lift=0.22)
    rust(kk, flat_(face((-1.2, -11.85, -1.1), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 1.8, 1.5), 0.5, 0.5, 0.36, 0.34, 34, lift=0.06)
    weld(o, [(x, -11.85, -2.4) for x in (-1.4, -0.2, 0.9, 1.7)], 0.2)
    junk_look(b)
    return b
