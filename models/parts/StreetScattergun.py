"""Street Sweeper: a garage-built over and under shotgun, two barrels that get narrower in two clear steps under a drilled comb.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY, pierced heat shield, photo by Laineema, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_street import STREET, V, look3

GRADE = "Street"
PAINTS = dict(STREET)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Copper", "Red", "Foam"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 9000
MUZZLE = (0, 11.9, 0.9)


# ---- shapes that the three Street shotguns share

def start(name):
    b = Remake(name, (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    return b, b.node("keep", soft=0)


def lathe(q, ch, x, z, prof, sides=12, caps=True):
    """A clean turned piece along y: (y, radius) pairs."""
    q.loft(ch, FLAT, [[(x + math.cos(TAU * (i + 0.5) / sides) * r, y, z + math.sin(TAU * (i + 0.5) / sides) * r) for i in range(sides)] for y, r in prof], caps)


def collar(q, ch, x, z, y0, y1, r, sides=12, c=0.14):
    lathe(q, ch, x, z, [(y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c)], sides)


def bolt(q, at, out, r=0.24, ch="Accent"):
    """A flush bolt: a chrome washer with a dark socket."""
    at, out = V(*at), V(*out).normalized()
    spun(q, ch, at - out * 0.1, at + out * 0.16, [(0, r), (1, r * 0.82)], 5)
    if r > 0.3:
        spun(q, "Hardware", at + out * 0.12, at + out * 0.31, [(0, r * 0.45), (1, r * 0.4)], 4)


def plate(q, ch, s, x, th, pts, cham=0.12):
    """A plate on a flank: its inner face at x out from the middle, its outline in (y, z), counterclockwise."""
    loc = [(s * y, z) for y, z in pts]
    q.slab(ch, face((s * x, 0, 0), (0, s, 0), (0, 0, 1), (s, 0, 0)), loc if s > 0 else loc[::-1], th, cham)


def deck(q, ch, s, z, th, pts, cham=0.12):
    """A plate on the top (s = 1) or the underside (-1): its inner face at z, its outline in (x, y), counterclockwise."""
    loc = [(x, s * y) for x, y in pts]
    q.slab(ch, frame((0, 0, z), (1, 0, 0), (0, s, 0)), loc if s > 0 else loc[::-1], th, cham)


def prism(q, ch, x0, x1, pts, cham=0.2):
    """An outline in (y, z), drawn across the gun from x0 to x1."""
    q.slab(ch, frame((x0, 0, 0), (0, 1, 0), (0, 0, 1)), pts, x1 - x0, cham, x1 - x0 > 2.5 * cham)


def cross(q, ch, y0, y1, pts, cham=0.14):
    """An outline in (x, z), from y0 to y1: collars, clamps and end caps."""
    q.slab(ch, frame((0, y1, 0), (1, 0, 0), (0, 0, 1)), pts, y1 - y0, cham, y1 - y0 > 2.5 * cham)


def rect(a0, b0, a1, b1, c=0.3):
    return box(a0, b0, a1, b1, c)


def hole(q, at, out, r=0.34):
    """A drilled hole: a chrome dimple ring with a dark floor."""
    at, n = V(*at), V(*out).normalized()
    spun(q, "Accent", at - n * 0.1, at + n * 0.14, [(0, r * 1.35), (1, r * 1.1)], 6)
    spun(q, "Hardware", at + n * 0.1, at + n * 0.19, [(0, r * 0.85), (1, r * 0.82)], 6)


def vband(q, y, x, z, r, sides=12, w=0.55):
    """V-band clamp around a tube along y: the band and its T-bolt."""
    lathe(q, "Detail", x, z, [(y - w / 2, r + 0.02), (y - w * 0.2, r + 0.26), (y + w * 0.2, r + 0.26), (y + w / 2, r + 0.02)], sides)
    side = 1 if x >= 0 else -1
    a = V(x + side * (r + 0.3), y, z)
    spun(q, "Accent", a - V(0, 0, 0.45), a + V(0, 0, 0.45), [(0, 0.2), (1, 0.2)], 6)


def pipetip(q, x, z, y0, way, r, long=1.6):
    """The end of a polished pipe: bronze and violet heat tint, a rolled chrome lip and a dark mouth."""
    ys = lambda d: y0 + way * d
    spun(q, "Copper", (x, ys(0), z), (x, ys(long * 0.36), z), [(0, r * 1.04), (1, r * 1.04)], 10)
    spun(q, "Foam", (x, ys(long * 0.36), z), (x, ys(long * 0.58), z), [(0, r * 1.02), (1, r * 1.02)], 10)
    spun(q, "Accent", (x, ys(long * 0.58), z), (x, ys(long), z), [(0, r), (0.4, r * 1.25), (0.85, r * 1.25), (1, r * 1.05)], 10)
    spun(q, "Hardware", (x, ys(long - 0.3), z), (x, ys(long + 0.06), z), [(0, r * 0.76), (1, r * 0.76)], 10)


def coilover(q, a, b, R=0.6, per=9):
    """Coil-over damper: dark body, chrome rod, white spring, red adjusters, eyes on both ends."""
    a, b = V(*a), V(*b)
    d = (b - a).normalized()
    L = (b - a).length
    spun(q, "Hardware", a, a + d * L * 0.55, [(0, R * 0.62), (1, R * 0.62)], 10)
    spun(q, "Accent", a + d * L * 0.5, b, [(0, R * 0.36), (1, R * 0.36)], 8)
    coil(q, "Secondary", a + d * L * 0.14, b - d * L * 0.14, R, max(4, int(L * 0.72 / (R * 1.05))), R * 0.24, 4, 7)
    for e, ch in ((a + d * L * 0.11, "Red"), (b - d * L * 0.11, "Red")):
        spun(q, ch, e - d * 0.18, e + d * 0.18, [(0, R * 0.95), (0.3, R * 1.25), (0.7, R * 1.25), (1, R * 0.95)], 12)
    u = d.orthogonal().normalized()
    u = V(1, 0, 0) if abs(d.x) < 0.5 else u
    for e in (a, b):
        spun(q, "Detail", e - u * R * 0.8, e + u * R * 0.8, [(0, R * 0.45), (0.2, R * 0.7), (0.8, R * 0.7), (1, R * 0.45)], 10)
        spun(q, "Hardware", e - u * R * 0.95, e + u * R * 0.95, [(0, R * 0.28), (1, R * 0.28)], 6)


def shell(q, base, way, long=3.8, r=0.66, case="Red"):
    """A shotgun shell: a brass head with its rim, a colored case and a folded dark end."""
    a = V(*base)
    b = a + V(*way).normalized() * long
    spun(q, "Copper", a, b, [(0, r * 0.9), (0.02, r * 1.14), (0.09, r * 1.14), (0.1, r * 1.02), (0.34, r * 1.02)], 8)
    spun(q, case, a, b, [(0.33, r * 0.94), (0.93, r * 0.94), (1, r * 0.72)], 8)
    spun(q, "Hardware", a, b, [(0.96, r * 0.5), (1.03, r * 0.42)], 6)


def saddle(q, s, x, y0, n, z0, long=3.8, pitch=1.42, up=1, r=0.66):
    """Shells standing in a carrier on a flank, held by two straps."""
    y1 = y0 + pitch * (n - 1)
    plate(q, "Hardware", s, x, 0.35, rect(y0 - 0.85, z0 + 0.1, y1 + 0.85, z0 + long - 0.1, 0.35), 0.08)
    for i in range(n):
        shell(q, (s * (x + 0.35 + r * 0.86), y0 + pitch * i, z0 if up > 0 else z0 + long), (0, 0, up), long, r)
    for z in (z0 + long * 0.45, z0 + long * 0.77):
        plate(q, "Hardware", s, x + 0.35 + r * 1.65, 0.28, rect(y0 - 0.75, z - 0.24, y1 + 0.75, z + 0.24, 0.12), 0.05)
        bolt(q, (s * (x + 0.63 + r * 1.65), y0 - 0.55, z), (s, 0, 0), 0.22)


def louvres(q, s, x, y0, y1, z0, z1, n, ch="Primary"):
    """A vented cover on a flank, with upright slots."""
    plate(q, ch, s, x, 0.28, rect(y0, z0, y1, z1, 0.35), 0.08)
    step = (y1 - y0 - 0.5) / n
    for i in range(n):
        y = y0 + 0.25 + step * (i + 0.5)
        plate(q, "Hardware", s, x + 0.24, 0.2, rect(y - step * 0.34, z0 + 0.35, y, z1 - 0.35, 0.08), 0.02)
        plate(q, "Accent", s, x + 0.24, 0.34, rect(y + 0.02, z0 + 0.35, y + step * 0.24, z1 - 0.35, 0.06), 0.02)


def deck_louvres(q, s, z, x, y0, y1, n, stripes=True, ch="Primary"):
    """A vented cover on the top or the underside, slots across, with the twin white stripe beside them."""
    deck(q, ch, s, z, 0.3, rect(-x, y0, x, y1, 0.45), 0.1)
    step = (y1 - y0 - 0.6) / n
    w = x - (0.85 if stripes else 0.35)
    for i in range(n):
        y = y0 + 0.3 + step * (i + 0.5)
        deck(q, "Hardware", s, z + s * 0.26, 0.2, rect(-w, y - step * 0.36, w, y, 0.08), 0.02)
        deck(q, ch, s, z + s * 0.26, 0.38, rect(-w, y + 0.02, w, y + step * 0.3, 0.06), 0.02)
    if stripes:
        for u in (-1, 1):
            deck(q, "Secondary", s, z + s * 0.28, 0.18, rect(min(u * (x - 0.68), u * (x - 0.46)), y0 + 0.2, max(u * (x - 0.68), u * (x - 0.46)), y1 - 0.2, 0.05), 0.02)
            for y in (y0 + 0.45, y1 - 0.45):
                bolt(q, (u * (x - 0.22), y, z + s * 0.32), (0, 0, s), 0.18)


def port(q, x, z, r):
    """A plain black bore in the rear door (its face at y = -11.62): a dark rim round a sunken floor."""
    lathe(q, "Hardware", x, z, [(-11.78, r * 0.64), (-12.0, r * 0.7), (-12.0, r * 0.95), (-11.58, r)], 12, False)
    lathe(q, "Hardware", x, z, [(-11.8, r * 0.67), (-11.58, r * 0.67)], 12)


def bearings(q, x0, y=0.0, z=0.0, r=2.2):
    """The round black bearing on both flanks: a cobalt flange, a V-band and a chrome hub in a ring of bolts."""
    for s in (1, -1):
        xs = lambda x: (s * x, y, z)
        spun(q, "Primary", xs(x0 - 0.1), xs(x0 + 0.65), [(0, r + 0.3), (0.65, r + 0.3), (1, r + 0.05)], 14)
        spun(q, "Hardware", xs(x0 + 0.5), xs(5.72), [(0, r * 0.8), (0.3, r * 0.8), (0.32, r * 0.68), (0.45, r * 0.68), (0.47, r), (0.92, r), (1, r * 0.9)], 12)
        mid = x0 + 0.5 + (5.72 - x0 - 0.5) * 0.38
        half = (5.72 - x0 - 0.5) * 0.085
        spun(q, "Accent", xs(mid - half), xs(mid + half), [(0, r + 0.03), (0.2, r + 0.18), (0.8, r + 0.18), (1, r + 0.03)], 12)
        spun(q, "Accent", xs(5.6), xs(5.86), [(0, r * 0.62), (1, r * 0.56)], 12)
        spun(q, "Hardware", xs(5.8), xs(5.93), [(0, r * 0.4), (1, r * 0.38)], 12)
        spun(q, "Detail", xs(5.84), xs(6.0), [(0, 0.55), (1, 0.45)], 6)
        for i in range(5):
            t = TAU * i / 5 + 0.3
            bolt(q, (s * 5.7, y + math.cos(t) * r * 0.8, z + math.sin(t) * r * 0.8), (s, 0, 0), 0.22)


# ---- the Street Sweeper itself

def build():
    b, k = start("StreetScattergun")
    zt, zl = 2.2, -0.4

    # ---- receiver: a dark core between flat cobalt sides
    prism(k, "Hardware", -1.55, 1.55, [(-11.4, -2.0), (-10.6, -2.7), (-2.6, -2.7), (-1.6, -2.0), (-1.6, 2.8), (-2.6, 3.35), (-10.2, 3.35), (-11.4, 2.4)], 0.3)
    for s in (1, -1):
        plate(k, "Primary", s, 1.5, 0.6, [(-11.3, -1.7), (-10.4, -2.45), (-2.7, -2.45), (-1.9, -1.8), (-1.9, 2.55), (-2.8, 3.15), (-10.1, 3.15), (-11.3, 2.2)], 0.18)
        for z in (2.15, 2.62):
            plate(k, "Secondary", s, 2.05, 0.22, rect(-9.9, z, -2.3, z + 0.27, 0.08), 0.03)
        saddle(k, s, 2.05, -8.9, 4, -2.05, 3.8)
        # the end cheek, drilled
        for y, z in ((-10.55, 0.9), (-10.55, -0.4)):
            hole(k, (s * 2.1, y, z), (s, 0, 0), 0.34)
        for y, z in ((-10.6, 2.3), (-10.5, -1.75), (-2.45, 2.4)):
            bolt(k, (s * 2.1, y, z), (s, 0, 0), 0.24)
    # top and underside: louvred covers
    deck_louvres(k, 1, 3.3, 1.55, -9.4, -2.9, 4)
    deck_louvres(k, -1, -2.65, 1.45, -9.4, -3.2, 3)
    # the break lever on top, on its pivot
    pipe(k, "Accent", [(0, -8.6, 3.7), (0, -9.5, 4.25), (0, -10.6, 4.3), (0, -11.7, 3.75)], 0.33, 6, 3)
    collar(k, "Detail", 0, 3.75, -9.1, -8.5, 0.55, 8)
    spun(k, "Red", (-0.55, -11.7, 3.75), (0.55, -11.7, 3.75), [(0, 0.3), (0.2, 0.42), (0.8, 0.42), (1, 0.3)], 8)
    prism(k, "Detail", -0.55, 0.55, [(-9.6, 3.35), (-8.0, 3.35), (-8.4, 4.0), (-9.2, 4.0)], 0.12)

    # ---- breech: a cobalt door in a chrome frame, a hub and two locking pins
    cross(k, "Accent", -11.45, -11.1, rect(-2.0, -2.0, 2.0, 2.6, 0.9))
    cross(k, "Primary", -11.62, -11.3, rect(-1.55, -1.55, 1.55, 2.15, 0.7), 0.08)
    port(k, 0, 0.3, 0.95)
    for x in (-1.0, 1.0):
        for z in (-0.9, 1.5):
            bolt(k, (x, -11.62, z), (0, -1, 0), 0.24)

    # ---- polished side pipes from the hinge to the back, with V-bands and heat tint
    for s in (1, -1):
        pipe(k, "Accent", [(s * 1.3, -2.2, -2.2), (s * 2.3, -3.1, -3.2), (s * 2.45, -4.4, -3.25), (s * 2.45, -10.0, -3.25)], 0.52, 8, 3)
        for y in (-4.7, -7.4):
            vband(k, y, s * 2.45, -3.25, 0.52, 10)
            prism(k, "Hardware", *sorted((s * 1.4, s * 2.35)), [(y - 0.3, -3.0), (y + 0.3, -3.0), (y + 0.3, -2.0), (y - 0.3, -2.0)], 0.08)
        pipetip(k, s * 2.45, -3.25, -9.9, -1, 0.56, 1.85)

    # ---- the hinge the barrels break on
    spun(k, "Hardware", (-2.15, -1.9, -2.55), (2.15, -1.9, -2.55), [(0, 0.8), (1, 0.8)], 12)
    for s in (1, -1):
        spun(k, "Accent", (s * 2.05, -1.9, -2.55), (s * 2.55, -1.9, -2.55), [(0, 1.0), (0.6, 1.0), (1, 0.8)], 12)
        bolt(k, (s * 2.55, -1.9, -2.55), (s, 0, 0), 0.4, "Detail")

    # ---- two barrels that step down twice
    for z in (zt, zl):
        collar(k, "Detail", 0, z, -1.75, -1.1, 1.5, 12)
        collar(k, "Primary", 0, z, -1.4, 4.5, 1.36, 12)
        for y in (2.55, 3.15):
            collar(k, "Secondary", 0, z, y, y + 0.3, 1.5, 12, 0.06)
        for s in (1, -1):
            hole(k, (s * 1.25, 1.55 if z == zt else 1.55, z + 0.0), (s, 0, 0), 0.34)
        lathe(k, "Accent", 0, z, [(4.4, 1.04), (8.5, 1.04)], 12)
        lathe(k, "Accent", 0, z, [(8.4, 0.76), (11.3, 0.76)], 12)
        collar(k, "Copper", 0, z, 9.7, 10.35, 0.86, 12, 0.04)
        collar(k, "Foam", 0, z, 10.35, 10.7, 0.85, 12, 0.04)
        lathe(k, "Accent", 0, z, [(11.0, 0.72), (11.15, 0.92), (11.85, 0.92), (11.95, 0.82), (11.95, 0.58), (11.5, 0.56)], 12, False)
        lathe(k, "Hardware", 0, z, [(11.0, 0.62), (11.9, 0.62)], 10)
    # clamps that join them, figure eight
    for y0, y1, r, ch in ((4.2, 5.0, 1.35, "Detail"), (6.5, 7.0, 1.16, "Hardware"), (8.15, 8.9, 1.14, "Detail")):
        w = r * 0.62
        cross(k, ch, y0, y1, [(-w, zl - r - 0.1), (w, zl - r - 0.1), (r + 0.1, zl - w), (r + 0.1, zl + w), (w * 1.15, 0.9), (r + 0.1, zt - w), (r + 0.1, zt + w), (w, zt + r + 0.1), (-w, zt + r + 0.1), (-r - 0.1, zt + w), (-r - 0.1, zt - w), (-w * 1.15, 0.9), (-r - 0.1, zl + w), (-r - 0.1, zl - w)])
        for s in (1, -1):
            for z in ((zl, zt) if ch == "Detail" else ()):
                bolt(k, (s * (r + 0.1), (y0 + y1) / 2, z), (s, 0, 0), 0.24)

    # ---- the comb: a drilled cobalt rail on posts, with the twin stripe
    prism(k, "Primary", -0.55, 0.55, [(-1.5, 3.95), (8.6, 3.95), (9.3, 4.3), (8.9, 4.62), (-0.5, 4.62), (-1.5, 4.2)], 0.14)
    for x in (-0.3, 0.3):
        prism(k, "Secondary", x - 0.12, x + 0.12, [(-0.3, 4.55), (8.5, 4.55), (8.4, 4.8), (-0.2, 4.8)], 0.03)
    for y in (-0.9, 1.7, 4.6, 6.75, 8.5):
        prism(k, "Hardware", -0.36, 0.36, [(y - 0.3, 3.2), (y + 0.3, 3.2), (y + 0.3, 4.1), (y - 0.3, 4.1)], 0.07)
    for y in (0.4, 3.0, 5.7):
        for s in (1, -1):
            hole(k, (s * 0.52, y, 4.28), (s, 0, 0), 0.2)
    spun(k, "Red", (0, 8.9, 4.4), (0, 9.7, 4.4), [(0, 0.24), (0.6, 0.3), (1, 0.16)], 8)

    # ---- under the barrels: a louvred forearm and a coil-over that takes the kick
    prism(k, "Hardware", -1.0, 1.0, [(-1.5, -2.9), (4.3, -2.9), (4.3, -1.2), (-1.5, -1.2)], 0.15)
    for s in (1, -1):
        plate(k, "Primary", s, 0.85, 0.6, [(-1.2, -2.75), (3.6, -2.75), (4.5, -1.95), (4.5, -1.15), (-1.2, -1.15)], 0.18)
        for i in range(4):
            y = -0.55 + i * 1.0
            plate(k, "Hardware", s, 1.4, 0.18, rect(y, -2.4, y + 0.45, -1.5, 0.14), 0.03)
        bolt(k, (s * 1.45, -0.9, -1.95), (s, 0, 0), 0.22)
        bolt(k, (s * 1.45, 3.8, -1.9), (s, 0, 0), 0.22)
    coilover(k, (0, -0.7, -3.85), (0, 8.5, -3.55), 0.62)
    prism(k, "Detail", -0.4, 0.4, [(-1.2, -3.9), (-0.2, -3.9), (-0.2, -2.8), (-1.6, -2.6)], 0.1)
    prism(k, "Detail", -0.4, 0.4, [(8.15, -3.6), (8.85, -3.6), (8.85, -1.6), (8.15, -1.6)], 0.1)

    # ---- the cheeks that carry the bearings
    for s in (1, -1):
        plate(k, "Primary", s, 1.25, 0.75, [(-2.5, -2.0), (0.9, -2.0), (2.1, -0.9), (2.1, 1.9), (1.2, 2.8), (-2.5, 2.8)], 0.18)
        for y, z in ((1.6, 1.85), (-2.05, 2.35)):
            bolt(k, (s * 2.0, y, z), (s, 0, 0), 0.24)
    bearings(k, 1.95, 0.0, 0.2, 2.15)
    look3(b)
    return b
