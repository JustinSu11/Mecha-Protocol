"""Cracked Rail: a railgun whose two rails have cracked into slabs that jumped up and down like a fault, with fire in every break.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmRailgun import bearing, blade, block, dial, on_side, prism

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#a83e27",
    "Secondary": "#54505e",
    "Accent": "#d99a2b",
    "Gold": "#d99a2b",
    "Red": "#e0431c",
    "Hardware": "#17181d",
    "Detail": "#c3c6cc",
    "Copper": "#d8854a",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold", "Red"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Copper"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff5a1e"
PLAIN = 9000

HALF = 0.9  # half of the air between the rails
# The slabs of both rails: from where to where, how far both jumped up or down, and how thick.
SLABS = [(4.3, 9.4, 0.8, 2.6), (11.2, 16.4, -0.8, 2.4), (18.2, 23.9, 0.25, 2.0)]


def yz(x):
    """A plane along the gun: its outline is (y, z), and it grows toward +x from `x`."""
    return frame((x, 0, 0), (0, 1, 0), (0, 0, 1))


def plate(q, ch, x0, x1, pts, c=0.14, flip=False):
    q.slab(ch, yz(x0), pts[::-1] if flip else pts, x1 - x0, c)


def rod(q, ch, a, b, r, sides=8):
    spun(q, ch, a, b, [(0, r * 0.8), (0.08, r), (0.92, r), (1, r * 0.8)], sides)


def grille(q, at, w, h):
    """A vent: a plate with three even dark slots that stand proud of it, clean on the far model too."""
    q.slab("Detail", at, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.24, 0.07)
    for k in (-1, 0, 1):
        u, v = w / 2 - 0.22, k * h * 0.29
        prism(q, "Hardware", at, [(-u, v - 0.09), (u, v - 0.09), (u, v + 0.09), (-u, v + 0.09)], 0.12, 0.4)


def chunk(q, ch, c, size, seed):
    """A thick faceted lump of the broken armor."""
    dice = random.Random(seed)
    jit = lambda: dice.uniform(0.7, 1.3)
    rings = []
    for u, k in ((-0.85, 0.62), (-0.4, 1.0), (0.5, 0.9), (0.8, 0.45)):
        dy = dice.uniform(-0.2, 0.2) * size  # no two ends alike
        ring_ = []
        for j in range(4):
            a, r = TAU * j / 4 + seed + u * 0.35, size * 0.82 * k * jit()
            ring_.append(tuple(Vector(c) + Vector((math.cos(a) * r, u * size + dy * math.cos(a), math.sin(a) * r))))
        rings.append(ring_)
    q.loft(ch, FLAT, rings)


def slab_of_rail(low, body, p, small, i, s):
    y0, y1, off, t = SLABS[i]
    zi, zo = off + s * HALF, off + s * (HALF + t)
    flip = s < 0
    at = lambda f: zi + (zo - zi) * f
    ym = (y0 + y1) / 2
    wide = 1.5 - i * 0.15
    if i < 2:
        shape = [(y0, zi), (y1 - 0.6, zi), (y1 + 0.45, at(0.38)), (y1 - 0.2, at(0.58)), (y1 + 0.2, zo), (y0 + 0.8, zo), (y0 - 0.45, at(0.64)), (y0 + 0.45, at(0.38))]
    else:
        shape = [(y0, zi), (23.45, zi), (23.9, at(0.2)), (22.0, at(0.85)), (20.8, zo), (y0 + 0.7, zo), (y0 - 0.45, at(0.64)), (y0 + 0.45, at(0.38))]
    plate(low, "Primary", -wide, wide, shape, 0.22, flip)
    end = y1 if i < 2 else 20.9
    # A second layer of dark stone armor on the outside, broken at its own angle.
    cap = [(y0 + 1.0, zo - s * 0.12), (end - 0.3, zo - s * 0.12), (end - 1.1, zo + s * 0.45), (ym + 0.2, zo + s * 0.45), (ym - 0.3, zo + s * 0.2), (y0 + 1.5, zo + s * 0.45)]
    plate(body, "Secondary", -wide * 0.72, wide * 0.72, cap, 0.1, flip)
    # The steel conductor that looks into the gap, with teeth.
    block(low, "Detail", -wide * 0.55, wide * 0.55, y0 + 0.15, end - 0.7, *sorted((zi - s * 0.2, zi + s * 0.15)), 0)
    y = y0 + 0.7
    while y < end - 1.2:
        block(small, "Copper", -wide * 0.72, wide * 0.72, y, y + 0.4, *sorted((zi - s * 0.05, zi + s * 0.3)), 0.05)
        y += 1.2
    for x in (-1, 1):
        if i == 2:
            continue
        # A dark side plate on each flank: the clamp lug stands on it.
        side = [(y0 + 0.8, at(0.16)), (end - 1.1, at(0.16)), (end - 0.5, at(0.42)), (end - 1.2, at(0.84)), (y0 + 1.5, at(0.84)), (y0 + 0.75, at(0.52))]
        plate(body, "Hardware", *sorted((x * (wide - 0.12), x * (wide + 0.28))), side, 0.1, flip)
        for y in (y0 + 1.25, end - 1.25):
            small.bolt(on_side(x * (wide + 0.24), y, at(0.3), x), 0, 0, 0, 0.24)
    if i == 2:
        tip(low, at, s, wide)
    for y in (y0 + 1.9, end - 1.5):
        for x in (-1, 1):
            small.bolt(frame((x * wide * 0.45, y, zo + s * 0.42), X, (0, s, 0)), 0, 0, 0, 0.2)
    grille(low, face((0, (y0 + end) / 2 + 0.45, zo + s * 0.4), X, (0, s, 0), (0, 0, s)), wide * 0.9, 1.1)


def tip(low, at, s, wide):
    """The nose of a rail: a small vent with two rivets on each flank, and a slate edge plate with a slot of fire over its slope."""
    for x in (-1, 1):
        grille(low, face((x * (wide + 0.05), 21.0, at(0.42)), Y, (0, 0, 1), (x, 0, 0)), 1.3, 0.9)
        for y in (19.95, 22.05):
            low.bolt(on_side(x * (wide + 0.04), y, at(0.42), x), 0, 0, 0, 0.24)
    slope = lambda y: at(0.85) + (at(0.2) - at(0.85)) * (y - 22.0) / 1.9  # the top of the nose
    edge = lambda y0, y1, lo, hi: [(y0, slope(y0) + s * lo), (y1, slope(y1) + s * lo), (y1, slope(y1) + s * hi), (y0, slope(y0) + s * hi)]
    flip = s < 0
    plate(low, "Secondary", -wide * 0.66, wide * 0.66, edge(22.0, 23.6, -0.15, 0.28), 0.08, flip)
    plate(low, "Glow", -0.2, 0.2, edge(22.45, 23.15, 0.15, 0.45), 0.03, flip)
    for x in (-1, 1):
        for y in (22.3, 23.3):
            block(low, "Detail", x * wide * 0.44 - 0.17, x * wide * 0.44 + 0.17, y - 0.17, y + 0.17, *sorted((slope(y) + s * 0.2, slope(y) + s * 0.46)), 0.05)


def breaks(body, small, s):
    """The fire in each break: a jagged bolt from one slab into the next, and a cable that still holds them together."""
    roots = [(3.0, s * 3.25)] + [(y1, off + s * (HALF + t * 0.5)) for y0, y1, off, t in SLABS[:2]]
    for k, ((y, z), (ny, _, off, t)) in enumerate(zip(roots, SLABS)):
        nz = off + s * (HALF + t * 0.5)
        h = t * 0.2
        a, b = y - 0.8, ny + 0.8
        m = (a + b) / 2
        fire = [(a, z - h), (m - 0.15, (z + nz) / 2 - h * 1.5), (m + 0.3, nz - h * 0.6), (b, nz - h), (b, nz + h), (m + 0.15, (z + nz) / 2 + h * 1.3), (m - 0.3, z + h * 0.6), (a, z + h)]
        plate(body, "Glow", -0.6, 0.6, fire, 0.1)
        x = -1 if k % 2 else 1
        pts = [(x * 0.95, y - 1.0, z + s * t * 0.2), (x * 1.75, m, (z + nz) / 2 + s * t * 0.42), (x * 0.95, ny + 1.0, nz + s * t * 0.2)]
        pipe(body, "Hardware", pts, 0.26, 6, 3)
        for at, to in ((pts[0], pts[1]), (pts[2], pts[1])):
            d = (Vector(to) - Vector(at)).normalized()
            spun(small, "Gold", Vector(at) + d * 0.5, Vector(at) + d * 1.0, [(0, 0.38), (0.5, 0.46), (1, 0.36)], 8)

def thrown(q, s):
    """Thick lumps that each break threw out: they hang clear of the slabs, over the break and beside it."""
    spots = [[(-1.95, 3.3, 3.55), (1.85, 4.1, 1.55)], [(0.3, 10.6, 4.25), (1.95, 10.0, 1.2)], [(-0.3, 17.0, 3.0), (-1.95, 17.6, 0.55)]]
    for k, pair in enumerate(spots):
        for j, (x, y, z) in enumerate(pair):
            chunk(q, "Primary", (x, y, s * z), 0.72 - 0.1 * j, 3 * k + j + (s > 0))


def struts(low, body, small, y, i):
    """A shock strut on each flank that joins the two slabs across the air: a lug on each rail, a sleeve and a rod."""
    _, _, off, t = SLABS[i]
    wide = 1.5 - i * 0.15
    za, zb = off - HALF - t * 0.5, off + HALF + t * 0.5
    for x in (-1, 1):
        px = x * (wide + 0.9)
        for z in (za, zb):
            block(body, "Secondary", *sorted((x * (wide + 0.05), x * (wide + 1.0))), y - 0.66, y + 0.66, z - 0.5, z + 0.5, 0.16)
            spun(body, "Detail", (x * (wide + 0.9), y, z), (x * (wide + 1.38), y, z), [(0, 0.44), (0.6, 0.42), (1, 0.26)], 6)
        rod(low, "Detail", (px, y, za + 0.35), (px, y, zb - 0.35), 0.26, 6)
        rod(low, "Hardware", (px, y, za + 0.3), (px, y, off + 0.3), 0.46, 8)
        for z, r in ((za + 0.85, 0.6), (off + 0.2, 0.62)):
            spun(body, "Accent", (px, y, z - 0.18), (px, y, z + 0.18), [(0, r * 0.85), (0.3, r), (0.7, r), (1, r * 0.85)], 8)
        coil(small, "Secondary", (px, y, off + 0.45), (px, y, zb - 0.75), 0.44, 4, 0.12, 6, 10)


def yoke(p, low, ring_, small):
    """The block that holds both bearings, and the roots of the rails that step out around it."""
    block(p, "Hardware", -2.5, 2.5, -3.4, 2.9, -2.3, 2.3, 0.4)
    for s in (1, -1):
        flip = s < 0
        root = [(-4.4, s * 2.15), (2.0, s * 2.15), (3.4, s * 1.9), (3.9, s * 3.0), (3.2, s * 3.6), (3.6, s * 4.45), (-3.0, s * 4.45), (-4.4, s * 3.6)]
        plate(low, "Primary", -1.75, 1.75, root, 0.24, flip)
        cap = [(-2.6, s * 4.3), (2.6, s * 4.3), (1.8, s * 4.9), (0.2, s * 4.9), (-0.2, s * 4.65), (-1.8, s * 4.9)]
        plate(ring_, "Secondary", -1.2, 1.2, cap, 0.12, flip)
        # A seam across the cap and a rivet in each corner, clean on the far model too.
        block(ring_, "Hardware", -1.0, 1.0, -0.18, 0.18, *sorted((s * 4.55, s * 4.92)), 0)
        for x in (-1, 1):
            plate(low, "Hardware", *sorted((x * 1.6, x * 2.1)), [(-2.9, s * 2.5), (1.6, s * 2.5), (2.4, s * 3.2), (1.4, s * 4.0), (-2.9, s * 4.0)], 0.12, flip)
            for y in (-2.2, -0.3, 1.3):
                block(low, "Accent", *sorted((x * 1.95, x * 2.35)), y - 0.3, y + 0.3, *sorted((s * 2.8, s * 3.7)), 0.1)
                small.bolt(on_side(x * 2.35, y, s * 3.25, x), 0, 0, 0, 0.17)
        for y in (-1.3, 1.3):
            for x in (-0.65, 0.65):
                block(ring_, "Detail", x - 0.22, x + 0.22, y - 0.22, y + 0.22, *sorted((s * 4.75, s * 5.0)), 0.06)
    for s in (1, -1):
        side = [(-2.9, -1.5), (-1.9, -2.45), (1.7, -2.45), (2.8, -1.4), (2.8, 1.4), (1.7, 2.45), (-1.9, 2.45), (-2.9, 1.5)]
        plate(low, "Secondary", *sorted((s * 2.35, s * 3.05)), side, 0.2)
        for y, z in side:
            small.bolt(on_side(s * 3.05, y * 0.82, z * 0.82, s), 0, 0, 0, 0.19)
        bearing(ring_, small, s)
    # The mouth of the core between the rails.
    spun(low, "Hardware", yv(2.6), yv(3.9), [(0, 1.5), (0.7, 1.4), (1, 1.0)], 12)
    spun(low, "Glow", yv(3.7), yv(5.6), [(0, 0.72), (0.4, 0.66), (1, 0.12)], 10)
    for x in (-1, 1):
        blade(low, "Detail", [Vector((x * 1.2, 3.2, 0)), Vector((x * 1.35, 4.8, 0)), Vector((x * 0.55, 6.0, 0))], [0.9, 0.8, 0.3], 0.34, [Vector((0, 0, 1))] * 3)


CELLS = (-16.1, -11.2, -6.3)


def cells(p, low, body, small, q):
    """The capacitor bank: two rows of three upright cells on top and two below, ribbed, with a band of fire in each."""
    block(body, "Hardware", -2.3, 2.3, -18.8, -3.5, -1.9, 1.9, 0.3)
    for s in (1, -1):
        for y in CELLS:
            for x in (-1.75, 1.75):
                at = lambda z: (x, y, s * z)
                spun(low, "Secondary", at(1.7), at(4.35), [(0, 1.4), (0.3, 1.62), (0.34, 1.36), (1, 1.36)], 10)
                spun(low, "Glow", at(3.0), at(3.7), [(0, 1.56), (1, 1.56)], 10)
                spun(low, "Detail", at(4.15), at(4.6), [(0, 1.68), (0.7, 1.68), (1, 1.4)], 10)
                spun(body, "Hardware", at(4.5), at(4.85), [(0, 0.85), (1, 0.75)], 10)
                spun(body, "Accent", at(4.75), at(4.99), [(0, 0.45), (1, 0.4)], 6)
                for k in range(4):
                    a = TAU * k / 4 + 0.4
                    c = Vector((x + math.cos(a) * 1.58, y + math.sin(a) * 1.58, 0))
                    rod(small, "Hardware", c + Vector((0, 0, s * 2.9)), c + Vector((0, 0, s * 4.2)), 0.17, 6)
                    small.bolt(frame((x + math.cos(a) * 1.15, y + math.sin(a) * 1.15, s * 4.55), X, (0, s, 0)), 0, 0, 0, 0.17)
            for x in (-1.75, 1.75):
                for z, r in ((2.15, 1.55), (2.55, 1.5), (3.95, 1.5)):
                    hoop_at = face((x, y, s * z), X, (0, 1, 0), (0, 0, 1))
                    arc(small, "Hardware", hoop_at, 1.28, r, 0, TAU, -0.11, 0.11, 0.05, 16)
            # The bus bar that joins each pair.
            block(body, "Accent", -1.45, 1.45, y - 0.3, y + 0.3, *sorted((s * 4.62, s * 4.95)), 0.08)
    # The flanks between the cells: two broken plates with fire in the crack.
    for x in (-1, 1):
        for y0, y1, dz in ((-18.6, -11.8, 0.28), (-10.6, -3.8, -0.28)):
            pl = [(y0, dz - 1.3), (y1 - 0.6, dz - 1.3), (y1 + 0.35, dz - 0.15), (y1 - 0.15, dz + 1.3), (y0 + 0.6, dz + 1.3), (y0 - 0.35, dz + 0.15)]
            plate(body, "Primary", *sorted((x * 2.2, x * 3.55)), pl, 0.2)
            ym = (y0 + y1) / 2
            block(body, "Hardware", *sorted((x * 3.45, x * 3.8)), y0 + 1.0, y1 - 1.2, dz - 0.75, dz + 0.75, 0.16)
            for y in (y0 + 0.55, y1 - 0.75):
                for z in (-0.75, 0.75):
                    small.bolt(on_side(x * 3.52, y, dz + z, x), 0, 0, 0, 0.22)
            grille(q, face((x * 3.8, ym - 0.2, dz), (0, 1, 0), (0, 0, 1), (x, 0, 0)), 2.6, 1.05)
        for z in (-1.55, 1.55):
            path = pipe(small, "Hardware", [(x * 2.6, -18.6, z), (x * 3.4, -15.0, z * 1.05), (x * 3.0, -11.2, z), (x * 3.4, -7.4, z * 1.05), (x * 2.4, -3.4, z)], 0.24, 6, 4)
            for k in (2, 6, 10, 14):
                c, d = path[k], (path[k + 1] - path[k - 1]).normalized()
                spun(small, "Gold", c - d * 0.22, c + d * 0.22, [(0, 0.34), (0.3, 0.4), (0.7, 0.4), (1, 0.34)], 8)
        zig = [(-12.5, -0.9), (-11.3, -0.15), (-10.4, -1.15), (-9.7, -0.45), (-10.5, 0.35), (-10.0, 1.15), (-11.4, 0.55), (-12.4, 1.0), (-11.9, 0.1)]
        plate(body, "Glow", *sorted((x * 2.0, x * 3.2)), zig, 0.08)


def tail(p, low, small, grid):
    """The end of the breech: four broken blocks of armor around a burning core."""
    spun(low, "Hardware", yv(-22.9), yv(-18.4), [(0, 2.2), (0.15, 2.6), (1, 2.5)], 12)
    spun(low, "Glow", yv(-21.2), yv(-20.2), [(0, 2.5), (0.2, 2.85), (0.8, 2.85), (1, 2.5)], 12)
    for i, (dy, far) in enumerate(((0.0, 4.75), (0.5, 4.2), (-0.35, 4.6), (0.3, 4.2))):
        e, t = across(TAU * i / 4 + math.pi / 2)
        f = face(yv(0), Y, t, e)
        o = [(-22.9 + dy, 2.1), (-18.7 + dy, 2.1), (-18.5 + dy, far - 0.8), (-19.6 + dy, far), (-21.0 + dy, far - 0.3), (-22.3 + dy, far), (-23.2 + dy, far - 1.1)]
        rings = []
        for u, k in ((-1.9, 0.82), (-1.45, 1.0), (1.45, 1.0), (1.9, 0.82)):
            rings.append([tuple(yv(y) + t * u + e * (2.1 + (z - 2.1) * k)) for y, z in o])
        low.loft("Primary", FLAT, rings)
        w = face(e * (far - 0.22) + yv(-20.6 + dy), t, Y, e)
        low.slab("Secondary", w, [(-1.0, -0.9), (1.0, -0.9), (1.2, 0.6), (-1.2, 0.6)], 0.4, 0.1)
        p.vent(face(e * (far + 0.2) + yv(-20.8 + dy), t, Y, e), 1.4, 1.1, 3, "Hardware")
        for u in (-0.85, 0.85):
            small.bolt(face(e * (far + 0.14) + t * u + yv(-20.2 + dy), t, Y, e), 0, 0, 0, 0.19)
        a, b = across(TAU * i / 4 + math.pi / 4)
        rod(low, "Detail", a * 2.9 + yv(-22.6), a * 2.9 + yv(-18.3), 0.34)
        for y in (-22.0, -19.0):
            spun(low, "Accent", a * 2.9 + yv(y - 0.22), a * 2.9 + yv(y + 0.22), [(0, 0.4), (0.3, 0.55), (0.7, 0.55), (1, 0.4)], 8)
    spun(low, "Secondary", yv(-23.6), yv(-22.7), [(0, 1.7), (0.4, 2.1), (1, 2.1)], 12)
    # The round grille: ring, fire and three thick bars that stand clear of both, kept whole on the far model.
    spun(grid, "Glow", yv(-23.75), yv(-23.4), [(0, 1.25), (1, 1.25)], 12)
    for z in (-0.62, 0.0, 0.62):
        block(grid, "Hardware", -1.55, 1.55, -24.0, -23.65, z - 0.19, z + 0.19, 0)
    spun(grid, "Detail", yv(-23.65), yv(-23.3), [(0, 1.75), (0.5, 1.9), (1, 1.75)], 14)


def rubble(low):
    """Broken stone that circles the gun, hot on the side where it broke off."""
    spots = [(-13.6, 45, 0.65), (-8.7, 228, 0.65), (4.0, 20, 0.9), (10.2, 160, 1.1), (10.6, 330, 1.2), (17.2, 40, 1.1), (17.4, 215, 1.0), (21.5, 140, 0.8), (7.0, 232, 0.8)]
    dice = random.Random(4)
    for y, a, size in spots:
        e, t = across(math.radians(a))
        f = face(e * 3.95 + yv(y), Y, t, e)
        shape = [(-1.1, -0.3), (-0.4, -0.8), (0.55, -0.6), (1.2, 0.05), (0.45, 0.75), (-0.55, 0.6)]
        shape = [(x * size + dice.uniform(-0.15, 0.15), z * size + dice.uniform(-0.1, 0.1)) for x, z in shape]
        if Vector((0, 1, 0)).cross(t).dot(e) < 0:
            shape = [(-x, z) for x, z in shape][::-1]
        prism(low, "Glow", f, [(x * 0.82, z * 0.82) for x, z in shape], -0.3, 0.06)
        low.slab("Secondary", f, shape, 0.95, 0.36)
        prism(low, "Primary", f @ Matrix.Rotation(0.3, 4, "X"), [(x * 0.5, z * 0.5) for x, z in shape], 0.55, 1.15)


def build():
    b = Remake("CataclysmRailgun2", (10, 48, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    rails = b.node("keeprails", soft=0)
    body = b.node("body", soft=0)
    for s in (1, -1):
        for i in range(len(SLABS)):
            slab_of_rail(rails, body, p, small, i, s)
        breaks(body, small, s)
        thrown(rails, s)
    struts_ = b.node("keepstruts", soft=0)
    for i, y in ((0, 7.0), (1, 13.8), (2, 20.0)):
        struts(struts_, body, small, y, i)
    yoke(p, body, b.node("keepyoke", soft=0), small)
    cells(p, b.node("keepcells", soft=0), body, small, rails)
    tail(p, body, small, b.node("keeptail", soft=0))
    rubble(body)
    return b
