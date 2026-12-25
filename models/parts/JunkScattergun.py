"""Bucket of Bolts: a sawed-off double barrel, side by side, with two hammers and wire around its wooden front.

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

MUZZLE = (0, 11.9, 1.0)
Z0, XB, RB = 1.0, 1.45, 1.3


def build():
    b = Remake("JunkScattergun", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    KEEP[:] = [b.node("keep", soft=0)]
    k = p
    o = b.node("orn", ornament=True)

    # ---- two barrels side by side, two odd lengths of pipe, open and deep
    for s, ch, lip, end in ((-1, "Hardware", "Secondary", 11.98), (1, "Detail", "Accent", 11.5)):
        x = s * XB
        barrel(KEEP[0], ch, lip, x, Z0, -2.0, end, RB)
    # clamps that hold the pair, each cut from another sheet
    eight = lambda w, lo, hi: [(-w, Z0 - lo + 0.5), (-w + 0.55, Z0 - lo), (-0.55, Z0 - lo), (0, Z0 - lo + 0.45), (0.55, Z0 - lo), (w - 0.55, Z0 - lo), (w, Z0 - lo + 0.5),
                               (w, Z0 + hi - 0.5), (w - 0.55, Z0 + hi), (0.55, Z0 + hi), (0, Z0 + hi - 0.45), (-0.55, Z0 + hi), (-w + 0.55, Z0 + hi), (-w, Z0 + hi - 0.5)]
    for y, ch, w, h in ((6.0, "Secondary", 2.95, 1.55),):
        cross(KEEP[0], ch, y, y + 0.8, eight(w, h, h))
        for x in (-w + 0.6, w - 0.6):
            for z, n in ((Z0 + h, 1), (Z0 - h, -1)):
                head(k, (x, y + 0.4, z), (0, 0, n), 0.3)
        weld(o, [(x, y, Z0 + h + 0.02) for x in (-w + 0.6, -0.8, 0.8, w - 0.6)], 0.2)
    # torn sleeves and wire on the bare lengths
    for x, y, long, ch, a0, turn, seed in ((-XB, 3.4, 1.7, "Primary", 45, 215, 6), (XB, 7.6, 1.7, "Primary", -60, 160, 7), (-XB, -0.4, 3.5, "Accent", 30, 195, 12)):
        wrap = lambda u, v, x=x, y=y, long=long, a0=a0, turn=turn: (x + math.cos(math.radians(a0 + turn * (1 - u))) * 1.52, y + long * v, Z0 + math.sin(math.radians(a0 + turn * (1 - u))) * 1.52)
        torn(KEEP[0], ch, wrap, 9, 3, 0.3, jag=0.45, seed=seed)
    # rust on the yellow wrap over the black barrel, where a mech's own player looks down
    wrap = lambda u, v: (-XB + math.cos(math.radians(225 - 195 * u)) * 1.52, -0.4 + 3.5 * v, Z0 + math.sin(math.radians(225 - 195 * u)) * 1.52)
    rust(KEEP[0], wrap, 0.56, 0.45, 0.17, 0.26, 14, lift=0.2)
    for x, y in ((XB, 0.6), (XB, 3.0), (XB, 4.4), (-XB, 5.15), (-XB, 7.9), (-XB, 9.2), (XB, 9.4)):
        for i in range(3):
            lathe(k, "Detail" if i % 2 else "Hardware", x, Z0, [(y + i * 0.3, RB - 0.1), (y + i * 0.3 + 0.04, 1.55 - i * 0.04), (y + i * 0.3 + 0.24, 1.55), (y + i * 0.3 + 0.28, RB - 0.1)], 12, False)
    # rib on top, with a bead sight and a keel under the pair
    prism(k, "Hardware", -0.42, 0.42, [(-1.5, Z0 + 1.0), (10.6, Z0 + 1.0), (10.6, Z0 + 1.45), (8.0, Z0 + 1.3), (-1.5, Z0 + 1.9)], 0.1)
    for y in (0.4, 2.0, 8.4):
        prism(k, "Detail", -0.62, 0.62, [(y, Z0 + 1.3), (y + 0.45, Z0 + 1.3), (y + 0.45, Z0 + 1.95), (y, Z0 + 1.95)], 0.08)
    head(k, (0, 10.35, Z0 + 1.55), (0, 0, 1), 0.34, "Accent")

    # ---- the wooden front: a split block with finger grooves, held together with wire and a tin patch
    wood = [(-1.4, -3.4), (1.5, -3.2), (5.6, -2.1), (6.2, -1.3), (5.9, -0.35), (-1.4, -0.3)]
    prism(k, "Primary", -2.35, 2.35, wood, 0.45)
    for y, lo in ((-0.3, -3.55), (1.9, -3.4), (3.6, -3.0), (4.9, -2.6)):
        cross(k, "Detail", y, y + 0.36, box(-2.55, lo, 2.55, -0.15, 0.6), 0.08)
        for s in (1, -1):
            pipe(o, "Detail", [(s * 2.55, y + 0.3, -0.9), (s * 3.0, y + 0.7, -1.4), (s * 2.8, y + 0.9, -2.0)], 0.12, 5)
    for s in (1, -1):
        for i in range(3):
            k.slab("Hardware", side(s * 2.3, 0, 0, s), box(*sorted((s * (0.55 + i * 1.6), s * (1.4 + i * 1.6)))[:1], -1.9 + i * 0.2, sorted((s * (0.55 + i * 1.6), s * (1.4 + i * 1.6)))[1], -1.45 + i * 0.2, 0.12), 0.14, 0.03)
    patch(p, "Secondary", plan(0.2, 1.0, -3.45, -1), 3.0, 2.0, 8, 0.2)
    patch(p, "Accent", plan(-0.3, 3.8, -2.95, -1), 2.4, 1.8, 9, -0.25)
    pipe(k, "Hardware", [(0, -2.5, -3.9), (0.3, 2.0, -4.2), (0, 4.6, -3.3), (0, 5.8, -1.8)], 0.36, 6)
    for y, z in ((-0.6, -4.05), (3.0, -4.05), (4.6, -3.35)):
        lathe(k, "Detail", 0.15, z, [(y, 0.55), (y + 0.6, 0.55)], 8)

    # ---- the hinge that breaks the gun open
    spun(k, "Accent", (-3.3, -1.7, -2.3), (3.3, -1.7, -2.3), [(0, 0.8), (0.06, 1.05), (0.16, 1.05), (0.18, 0.8), (0.82, 0.8), (0.84, 1.05), (0.94, 1.05), (1, 0.8)], 14)
    for s in (1, -1):
        head(k, (s * 3.3, -1.7, -2.3), (s, 0, 0), 0.5)
        k.bent("Red", [(s * 2.75, -2.2, -2.2), (s * 2.8, 0.2, -1.6), (s * 2.75, 2.2, -0.6)], [1.1, 0.9, 0.7], 0.3, (0, 0, 1))

    # ---- receiver: a dark breech with other people's plates welded round it
    core = [(-11.3, -2.6), (-10.0, -3.6), (-3.2, -3.6), (-1.0, -2.6), (-1.0, 2.7), (-4.0, 3.0), (-9.5, 2.8), (-11.3, 1.4)]
    prism(k, "Hardware", -2.3, 2.3, core, 0.5)
    for s, c1, c2 in ((1, "Primary", "Secondary"), (-1, "Secondary", "Primary")):
        sheet(p, c1, side(s * 2.45, -2.2, 0.3, s), 2.2, 5.4, 20 + s)
        sheet(p, c2, side(s * 2.45, -9.6, -0.2, s), 3.2, 5.4, 30 + s)
        gap(p, k, o, 2.3, -4.6, -0.1, s, 2.6, 4.2, 1 if s > 0 else 2)
        patch(p, "Accent", side(s * 2.72, -2.4, -2.2, s), 2.4, 1.8, 40 + s, 0.25 * s)
        strap(k, [(s * 2.8, -11.2, 1.0), (s * 3.05, -9.0, 2.5), (s * 3.05, -4.0, 2.6), (s * 2.8, -1.4, 1.9)], 0.75, (0, 0, 1), "Hardware", 0.32)
        rivets(o, [(s * 2.65, y, z) for y, z in ((-1.8, 2.0), (-1.8, -0.4), (-5.2, -2.1), (-9.0, -2.4), (-10.4, -2.0), (-10.4, 1.2))], (s, 0, 0), 0.28)
        weld(o, [(s * 2.7, -1.35, z) for z in (-2.2, -0.8, 0.6, 2.2)], 0.22)
    scars(k, ((2.65, -2.6, 0.9, 1), (2.65, -9.8, -0.8, 1), (2.65, -2.6, 0.9, -1), (2.65, -9.8, -0.8, -1)), 50)
    # shells on both flanks
    shells(p, k, o, 3.45, -10.0, 3, ("Primary", "Secondary", "Primary"), -2.2, 2.0, 1.55)
    bearings(p, k, o, 2.7)
    # top cover and belly plates
    sheet(p, "Accent", plan(0.0, -3.7, 3.15, 1), 4.4, 4.6, 61, [(0.3, 0.6, 0.12)])
    sheet(p, "Primary", plan(0.2, -8.0, 3.05, 1), 3.8, 3.4, 62)
    sheet(p, "Secondary", plan(0.0, -4.0, -3.75, -1), 4.2, 4.4, 63)
    sheet(p, "Accent", plan(-0.2, -8.4, -3.75, -1), 3.8, 3.6, 64, [(0.6, 0.4, 0.12)])
    for z, n in ((3.3, 1), (-3.9, -1)):
        patch(p, "Primary" if n < 0 else "Secondary", plan(0.5 * n, -5.6, z + 0.12 * n, n), 2.6, 2.2, 70 + n, 0.3)
        rivets(o, [(x, y, z) for x in (-1.6, 1.6) for y in (-2.0, -5.0, -9.6)], (0, 0, n), 0.26)
        cross(k, "Detail", -6.9, -6.3, box(-2.45, min(z - 0.5 * n, z + 0.3 * n), 2.45, max(z - 0.5 * n, z + 0.3 * n), 0.2), 0.08)
    # two crooked hammers and their pins
    for s, lean in ((1, 0.0), (-1, 0.45)):
        prism(KEEP[0], "Hardware", *sorted((s * 0.75, s * 1.6)), [(-9.8, 2.6), (-8.0, 2.6), (-8.3, 3.8), (-9.4 - lean, 4.6), (-11.0 - lean, 4.98), (-11.2 - lean, 4.3), (-9.9, 3.7)], 0.2)
        spun(k, "Detail", (s * 0.5, -9.0, 3.2), (s * 1.95, -9.0, 3.2), [(0, 0.55), (1, 0.55)], 10)
        head(k, (s * 1.95, -9.0, 3.2), (s, 0, 0), 0.34, "Accent")
        k.bent("Primary", [(s * 1.2, -8.2, 3.1), (s * 1.3, -6.0, 3.6), (s * 1.1, -4.0, 3.3)], [0.55, 0.5, 0.45], 0.3, (1, 0, 0))
    # back: the two breech ends in a bolted plate
    cross(k, "Red", -11.75, -11.15, [(-2.6, -2.0), (-1.8, -2.9), (2.0, -2.7), (2.6, -1.6), (2.4, 2.0), (1.4, 2.6), (-2.2, 2.3), (-2.7, 1.0)])
    for s in (1, -1):
        lathe(k, "Detail", s * XB * 0.9, Z0 - 0.2, [(-11.86, 0.85), (-11.8, 1.05), (-11.6, 1.05)], 12)
        lathe(KEEP[0], "Accent", s * XB * 0.9, Z0 - 0.2, [(-12.08, 0.38), (-12.04, 0.46), (-11.8, 0.46)], 6)
        head(k, (s * 1.8, -11.75, -1.8), (0, -1, 0), 0.34)
    weld(o, [(x, -11.75, -2.2) for x in (-1.6, -0.4, 0.8, 1.8)], 0.2)
    patch(k, "Secondary", face((0.1, -11.78, -0.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 2.6, 1.3, 81, 0.3)
    strap(k, [(-2.3, -11.8, -1.5), (-0.8, -11.9, -0.2), (0.3, -11.9, 1.7), (2.2, -11.8, 2.2)], 0.6, (1, 0, -1), "Hardware", 0.3)
    for i, (x, y, z, n) in enumerate(((-0.9, -2.9, 3.4, 1), (0.8, -7.6, 3.32, 1), (0.9, -3.0, -4.0, -1), (-0.6, 0.3, -3.5, -1), (-1.0, 4.4, -2.6, -1))):
        rust(k, flat_(plan(x, y, z, n), 1.9, 1.8), 0.5, 0.5, 0.36, 0.32, 90 + i, lift=0.14)
    for i, (x, y, s) in enumerate(((2.36, 0.4, 1), (2.36, 3.0, 1), (2.36, 0.6, -1), (2.36, 2.6, -1))):
        rust(k, flat_(side(s * x, y, -0.9 - 0.2 * (i % 2), s), 1.7, 1.3), 0.5, 0.5, 0.36, 0.3, 96 + i, lift=0.1)
    junk_look(b)
    return b
