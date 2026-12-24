"""Four Drainpipes: four short pipes of different lengths in a square, wired together, with a crooked lever that fires them all.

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


def barrel(k, ch, lip, x, z, y0, end, r, sides=12, dents=None):
    """An open, deep barrel: a thick pipe, a dark bore and a welded collar at the mouth. `dents` beats the mouth: {side of 14: (torn back, pushed in)}."""
    deep = end - 0.9 if dents else end - 0.08
    lathe(k, "Hardware", x, z, [(end - 3.0, r * 0.66), (deep, r * 0.72), (deep, r * 0.62), (end - 3.0, r * 0.55)], sides, False)
    lathe(k, "Hardware", x, z, [(end - 3.2, r * 0.66), (end - 2.9, r * 0.66)], 8)
    if not dents:
        lathe(k, ch, x, z, [(y0, r), (end, r), (end, r * 0.74), (end - 0.5, r * 0.7), (y0, r * 0.7)], sides, False)
        lathe(k, lip, x, z, [(end - 1.2, r * 0.95), (end - 1.05, r * 1.22), (end - 0.35, r * 1.22), (end - 0.2, r * 0.95)], sides, False)
        return

    def ring(y, q, torn_, pushed):
        pts = []
        for i in range(14):
            back, push = dents.get(i, (0.0, 0.0))
            a = TAU * i / 14
            rr = r * (q - push * pushed)
            pts.append((x + math.cos(a) * rr, y - back * torn_, z + math.sin(a) * rr))
        return pts

    k.loft(ch, FLAT, [ring(y0, 1.0, 0, 0), ring(end - 1.3, 1.0, 0, 0), ring(end, 1.0, 1, 1), ring(end, 0.74, 1, 1), ring(end - 1.3, 0.7, 0, 0), ring(y0, 0.7, 0, 0)], False)
    # the collar sits right at the mouth, a hand short of it, and took the same blows
    k.loft(lip, FLAT, [ring(end - 1.35, 0.95, 0, 0), ring(end - 1.2, 1.25, 0, 0), ring(end - 0.22, 1.25, 1, 1), ring(end - 0.1, 0.96, 1, 1)], False)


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

MUZZLE = (0, 11.9, 0.4)
Z0, D, RB = 0.4, 1.5, 1.14


def build():
    b = Remake("JunkScattergun3", (12, 24, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    KEEP[:] = [b.node("keep", soft=0)]
    kk, k = KEEP[0], p
    o = b.node("orn", ornament=True)

    def plate4(q, ch, y0, y1, w, cut=0.8, z=Z0):
        cross(q, ch, y0, y1, box(-w, z - w, w, z + w, cut), 0.16)

    # ---- four drainpipes in a square: four paints, four lengths, four mouths
    pipes = ((-D, Z0 + D, 11.96, "Secondary", "Accent"), (D, Z0 + D, 9.3, "Primary", "Detail"),
             (-D, Z0 - D, 10.4, "Detail", "Primary"), (D, Z0 - D, 11.2, "Accent", "Secondary"))
    beaten = {0: {1: (0.35, 0.04), 2: (0.85, 0.2), 3: (0.95, 0.24), 4: (0.3, 0.08), 8: (0.6, 0.0)},
              2: {0: (0.5, 0.1), 1: (0.85, 0.24), 2: (0.4, 0.12), 5: (0.75, 0.0), 6: (0.3, 0.0)},
              3: {2: (0.4, 0.0), 3: (0.9, 0.18), 4: (0.8, 0.22), 10: (0.45, 0.0)}}
    for i, (x, z, end, ch, lip) in enumerate(pipes):
        barrel(kk, ch, lip, x, z, -2.0, end, RB, 10, beaten.get(i))

    def wrap(x, z, y, long, r, a0, turn):
        return lambda u, v: (x + math.cos(math.radians(a0 + turn * (1 - u))) * r, y + long * v, z + math.sin(math.radians(a0 + turn * (1 - u))) * r)

    # behind the first collar: a torn tin sleeve on two pipes, wire wound round the other two
    for i, ch, a0, seed in ((1, "Accent", -110, 21), (2, "Secondary", 60, 22)):
        x, z = pipes[i][:2]
        tin = wrap(x, z, -0.3, 2.3, 1.3, a0, 340)
        torn(kk, ch, tin, 14, 3, 0.22, jag=0.55, seed=seed)
        for u in (0.3, 0.72):
            rust(kk, tin, u, 0.55, 0.08, 0.3, seed + int(u * 10), lift=0.15)
    for i in (0, 3):
        x, z = pipes[i][:2]
        coil(kk, "Detail", (x, -0.2, z), (x, 2.2, z), 1.24, 4.3, 0.17, 5, 12)
        pipe(kk, "Detail", [(x + 1.24, 2.2, z), (x + 1.55, 2.6, z + 0.35), (x + 1.2, 3.1, z + 0.45)], 0.12, 5)
    # rust on every pipe, on the outer side and the top or the underside
    for i, (x, z, end, ch, lip) in enumerate(pipes):
        out = 0 if x > 0 else 180
        up = 90 if z > Z0 else -90
        for j, (y, a) in enumerate(((end - 2.6, up), (end - 2.3, out), (3.7, (out + up) / 2 if x * (z - Z0) > 0 else up))):
            rust(kk, wrap(x, z, y - 0.7, 1.4, RB, a - 50, 100), 0.5, 0.5, 0.34, 0.36, 60 + i * 3 + j, lift=0.09)
    # pipe joints and their screws on the free lengths
    for x, z, y, ch in ((-D, Z0 + D, 5.3, "Primary"), (D, Z0 + D, 6.3, "Secondary"), (-D, Z0 - D, 5.0, "Accent"), (D, Z0 - D, 6.0, "Detail")):
        lathe(p, ch, x, z, [(y, RB), (y + 0.15, 1.32), (y + 0.85, 1.32), (y + 1.0, RB)], 14, False)
        head(p, (x + math.copysign(1.4, x), y + 0.5, z), (math.copysign(1, x), 0, 0), 0.34)
        for i in (0, 1):
            wire(o, (x, y - 1.3 + i * 0.35, z), (x, y - 1.0 + i * 0.35, z), 1.3, 1, 0.11)

    # ---- two square collars of cut plate, and wire round and round
    for y, ch in ((3.0, "Hardware"), (7.4, "Hardware")):
        plate4(kk, ch, y, y + 0.55, 2.75)
        for s in (1, -1):
            head(p, (s * 2.75, y + 0.27, Z0), (s, 0, 0), 0.36)
            head(p, (0, y + 0.27, Z0 + s * 2.75), (0, 0, s), 0.36)
    for i, y in enumerate((8.0,)):
        plate4(p, "Detail", y, y + 0.24, 2.7 - 0.05 * i, 1.0)
    patch(p, "Accent", plan(0.1, 3.3, Z0 + 2.75, 1), 2.6, 1.7, 7, 0.25)
    patch(p, "Primary", side(2.75, 3.3, Z0, 1), 1.7, 2.2, 8, -0.2)
    patch(p, "Secondary", side(-2.75, 3.3, Z0, -1), 1.7, 2.2, 9, 0.2)
    lathe(kk, "Hardware", 0, Z0, [(-2.0, 1.0), (7.5, 1.0)], 8)
    pipe(p, "Hardware", [(0, -2.2, Z0 - 2.9), (0.2, 1.0, Z0 - 3.5), (0, 4.0, Z0 - 3.2), (0, 7.0, Z0 - 2.6), (0, 8.2, Z0 - 1.4)], 0.32, 6)
    for y, z in ((0.0, Z0 - 3.35), (3.2, Z0 - 3.35), (6.2, Z0 - 2.85)):
        lathe(p, "Detail", 0.08, z, [(y, 0.55), (y + 0.6, 0.55)], 8)

    # ---- breech: a square box of scrap, the four pipe ends screwed into it
    core = [(-11.3, -2.2), (-10.2, -3.1), (-2.8, -3.1), (-1.6, -2.3), (-1.6, 3.1), (-2.8, 3.8), (-7.2, 3.8), (-7.9, 3.0), (-10.6, 3.0), (-11.3, 2.4)]
    prism(k, "Hardware", -2.25, 2.25, core, 0.45)
    plate4(kk, "Secondary", -2.0, -1.0, 2.9, 0.9)
    for x in (-2.2, 2.2):
        for z in (Z0 - 2.2, Z0 + 2.2):
            head(p, (x, -1.0, z), (0, 1, 0), 0.4)
    for s, c1, c2 in ((1, "Accent", "Primary"), (-1, "Primary", "Accent")):
        sheet(p, c1, side(s * 2.4, -9.6, 0.4, s), 3.0, 5.8, 20 + s, [(0.5, 0.65, 0.11)])
        sheet(p, c2, side(s * 2.4, -3.0, 0.2, s), 2.0, 5.0, 22 + s)
        gap(p, k, o, 2.25, -5.6, 1.2, s, 3.2, 2.6, 2 if s > 0 else 1)
        strap(p, [(s * 2.7, -11.1, -1.5), (s * 3.05, -9.6, -2.4), (s * 3.05, -3.6, -2.5), (s * 2.7, -1.9, -1.6)], 0.75, (0, 0, 1), "Secondary", 0.32)
        patch(p, "Secondary", side(s * 2.55, -4.6, -1.4, s), 2.8, 1.8, 40 + s, 0.24 * s)
        rivets(p, [(s * 2.62, y, z) for y, z in ((-10.7, 2.5), (-10.7, -0.2), (-8.4, 2.9), (-2.5, 2.3), (-2.5, -1.3), (-7.5, -2.0))], (s, 0, 0), 0.3)
        weld(o, [(s * 2.65, -2.05, z) for z in (-1.8, -0.4, 1.0, 2.4)], 0.22)
        for i, (y, z) in enumerate(((-10.0, 1.8), (-9.0, -1.1), (-3.0, 0.9))):
            rust(p, flat_(side(s * 2.6, y, z, s), 1.8, 1.7), 0.5, 0.5, 0.36, 0.3, 40 + i + s, lift=0.14)
        # the linkage: one rod on each side pulls all four pins
        prism(kk, "Detail", *sorted((s * 2.7, s * 3.15)), [(-11.6, 2.25), (-7.9, 2.5), (-7.9, 3.05), (-11.6, 2.8)], 0.1)
        head(p, (s * 3.15, -8.3, 2.78), (s, 0, 0), 0.42, "Accent")
        head(p, (s * 3.15, -11.2, 2.55), (s, 0, 0), 0.42, "Accent")
    shells(p, k, o, 3.35, -10.0, 3, ("Secondary", "Primary", "Primary"), -2.1, 1.9, 1.55)
    bearings(p, k, o, 2.65)

    # ---- the crooked lever that fires them all, and its cross shaft
    spun(kk, "Accent", (-2.9, -8.0, 3.9), (2.9, -8.0, 3.9), [(0, 0.55), (0.1, 0.7), (0.9, 0.7), (1, 0.55)], 10)
    for s in (1, -1):
        head(p, (s * 2.9, -8.0, 3.9), (s, 0, 0), 0.4)
        prism(p, "Primary", *sorted((s * 1.9, s * 2.4)), [(-8.7, 2.8), (-7.2, 2.8), (-7.6, 4.4), (-8.4, 4.4)], 0.1)
    kk.horn("Hardware", [(0, -7.3, 3.7), (0, -8.0, 4.5), (0.2, -9.4, 4.62), (0.45, -10.9, 4.6)], [0.55, 0.42, 0.34, 0.34], 6)
    spun(kk, "Primary", (0.4, -10.4, 4.6), (0.6, -11.95, 4.58), [(0, 0.34), (0.15, 0.46), (0.85, 0.46), (1, 0.32)], 8)

    # ---- covers over and under
    sheet(p, "Primary", plan(-0.3, -3.2, 3.95, 1), 3.8, 3.0, 61, [(0.5, 0.45, 0.12)])
    sheet(p, "Accent", plan(0.2, -9.45, 3.05, 1), 3.8, 2.0, 62)
    for y, ch in ((-6.7, "Secondary"), (-5.0, "Detail")):
        strap(p, [(-2.7, y - 0.3, 3.2), (-1.5, y, 4.3), (1.5, y + 0.3, 4.3), (2.7, y + 0.5, 3.2)], 0.9, (0, 1, 0), ch, 0.32)
    patch(p, "Secondary", plan(0.5, -3.0, 4.2, 1), 2.0, 1.6, 66, -0.35)
    sheet(p, "Secondary", plan(0.0, -4.3, -3.25, -1), 4.0, 4.0, 63)
    sheet(p, "Accent", plan(0.1, -8.7, -3.25, -1), 3.8, 3.8, 64, [(0.4, 0.6, 0.12)])
    patch(p, "Primary", plan(0.4, -6.4, -3.55, -1), 2.6, 2.2, 70, 0.3)
    rivets(p, [(x, y, -3.4) for x in (-1.6, 1.6) for y in (-3.0, -8.0, -10.2)], (0, 0, -1), 0.3)
    cross(p, "Detail", -7.9, -7.3, box(-2.45, -3.65, 2.45, -2.6, 0.2), 0.1)

    # ---- back: four firing pins in one crooked plate
    cross(p, "Red", -11.8, -11.15, [(-2.5, -1.7), (-1.7, -2.6), (2.0, -2.4), (2.55, -1.3), (2.35, 2.7), (1.4, 3.3), (-2.1, 3.0), (-2.6, 1.6)])
    for i, (x, z) in enumerate(((-1.2, 1.6), (1.2, 1.6), (-1.2, -0.8), (1.2, -0.8))):
        lathe(p, "Detail", x, z + 0.0, [(-11.87, 0.65), (-11.8, 0.85), (-11.6, 0.85)], 10)
        lathe(kk, "Accent" if i % 2 else "Secondary", x, z, [(-12.08, 0.34), (-12.04, 0.42), (-11.8, 0.42)], 6)
    strap(p, [(-2.35, -11.85, 0.12), (-0.7, -11.95, 0.3), (0.7, -11.95, 0.5), (2.3, -11.85, 0.7)], 0.45, (0, 0, 1), "Hardware", 0.3)
    weld(o, [(x, -11.8, -2.2) for x in (-1.4, -0.2, 0.9, 1.7)], 0.2)
    junk_look(b)
    return b
