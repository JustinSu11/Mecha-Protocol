"""Dispersal Order: a riot shotgun with a slotted square jacket on its barrel and two shell drums that hang side by side.

References on the sheet: World of Guns https://store.steampowered.com/app/262410 , shell saddle photo by Mesa Tactical (CC BY),
pierced heat shield photo by Laineema (CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from kit.tier_riot import COL, LOOK, edge, shield

GRADE = "Riot"
MUZZLE = (0, 11.9, 2.0)
PAINTS = dict(COL)
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("*", (c,))] for c in CH}
PLAIN = 9000


def ball(k, ch, a, b, r, sides=12, c=0.12):
    """A drum or collar with chamfered ends."""
    L = (Vector(b) - Vector(a)).length
    e = min(0.3, c / L)
    spun(k, ch, a, b, [(0, r - c), (e, r), (1 - e, r), (1, r - c)], sides)


def bolt(k, at, n, r=0.28, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(k, ch, at - n * 0.08, at + n * r * 0.9, [(0, r), (1, r * 0.8)], 6)


def block(k, ch, x, y0, y1, z0, z1, c=0.4):
    """A bar along y with cut corners, x to each side."""
    o = [(-x + c, z0), (x - c, z0), (x, z0 + c), (x, z1 - c), (x - c, z1), (-x + c, z1), (-x, z1 - c), (-x, z0 + c)]
    k.loft(ch, FLAT, [[(a, y, b) for a, b in o] for y in (y0, y1)])


def bearings(k):
    """The round black joint in the middle of both sides."""
    for s in (-1, 1):
        ball(k, "Hardware", (s * 1.8, 0, 0), (s * 4.3, 0, 0), 1.25, 12)
        ball(k, "Detail", (s * 2.6, 0, 0), (s * 3.3, 0, 0), 1.6, 12)
        ball(k, "Hardware", (s * 4.0, 0, 0), (s * 5.7, 0, 0), 2.25, 14, 0.25)
        ball(k, "Accent", (s * 4.45, 0, 0), (s * 4.95, 0, 0), 2.38, 14, 0.08)
        ball(k, "Detail", (s * 5.55, 0, 0), (s * 5.82, 0, 0), 1.35, 14, 0.08)
        ball(k, "Primary", (s * 5.75, 0, 0), (s * 6.0, 0, 0), 0.8, 14, 0.08)
        for i in range(8):
            a = TAU * i / 8 + 0.39
            bolt(k, (s * 5.68, math.cos(a) * 1.8, math.sin(a) * 1.8), (s, 0, 0), 0.26)


def barrel(k, y0, y1, z, r, every=2.6):
    """A slim dark barrel with collars, so that no stretch of tube is bare."""
    ball(k, "Hardware", (0, y0, z), (0, y1, z), r, 12, 0.1)
    y = y0 + every * 0.6
    while y < y1 - 1.0:
        ball(k, "Detail", (0, y, z), (0, y + 0.4, z), r + 0.22, 12, 0.08)
        y += every


def bore(k, z, r, y=12.0):
    """The black hole in the end of the barrel, inside a steel lip."""
    spun(k, "Detail", (0, y - 0.5, z), (0, y, z), [(0, r), (0.7, r), (1, r * 0.82), (0.95, r * 0.66), (0.2, r * 0.62)], 14)
    spun(k, "Primary", (0, y - 0.55, z), (0, y - 0.2, z), [(0, r * 0.64), (1, r * 0.62)], 14)


def shell(k, base, d, L, r, case="Secondary"):
    """A shotgun shell: brass head with a rim, then the colored case with a folded end."""
    b, d = Vector(base), Vector(d).normalized()
    spun(k, "Accent", b, b + d * L * 0.28, [(0, r * 1.16), (0.18, r * 1.16), (0.2, r * 1.02), (1, r * 1.02)], 8)
    spun(k, case, b + d * L * 0.26, b + d * L, [(0, r * 0.94), (0.9, r * 0.94), (1, r * 0.72)], 8)
    spun(k, "Hardware", b + d * (L - 0.05), b + d * (L + 0.08), [(0, r * 0.4), (1, r * 0.34)], 6)


def tbar(k, pts, r=0.28, band=None):
    """A tube ram bar with a collar on each corner, and a black and yellow sleeve on one span."""
    P = [Vector(p) for p in pts]
    pipe(k, "Hardware", P, r, 6, 1)
    for i in range(1, len(P) - 1):
        d = (P[i + 1] - P[i - 1]).normalized()
        spun(k, "Detail", P[i] - d * r, P[i] + d * r, [(0, r * 1.45), (1, r * 1.45)], 6)
    if band is not None:
        a, c = P[band], P[band + 1]
        for i in range(3):
            ch = "Primary" if i == 1 else "Accent"
            spun(k, ch, a.lerp(c, 0.32 + i * 0.12), a.lerp(c, 0.44 + i * 0.12), [(0, r * 1.5), (1, r * 1.5)], 8)


def guard(k, f, w, h, lift=0.65, n=5):
    """A steel mesh guard on four legs."""
    a, c = w / 2, h / 2

    def T(x, y, q=lift):
        return f @ Vector((x, y, q))

    pipe(k, "Hardware", [T(x, y) for x, y in ((-a, -c), (a, -c), (a, c), (-a, c), (-a, -c))], 0.2, 6, 1)
    for i in range(1, n):
        x = -a + i * w / n
        pipe(k, "Detail", [T(x, -c), T(x, c)], 0.11, 4, 1)
    pipe(k, "Detail", [T(-a, 0, lift + 0.08), T(a, 0, lift + 0.08)], 0.11, 4, 1)
    for x in (-a, a):
        for y in (-c, c):
            spun(k, "Detail", T(x, y, -0.1), T(x, y, lift + 0.3), [(0, 0.34), (1, 0.3)], 6)


def tray(k, f, w, h, lift=0.65, n=6):
    """A steel mesh guard on four legs: every bar runs from one side of the frame to the other."""
    a, c = w / 2, h / 2

    def T(x, y, q=lift):
        return f @ Vector((x, y, q))

    # the frame in the same light steel as the bars, so that the join shows against the black behind it
    pipe(k, "Detail", [T(x, y) for x, y in ((-a, -c), (a, -c), (a, c), (-a, c), (-a, -c))], 0.24, 6, 1)
    for i in range(1, n):
        x = -a + i * w / n
        pipe(k, "Detail", [T(x, -c), T(x, c)], 0.14, 4, 1)
    for y in (-c / 3, c / 3):
        pipe(k, "Detail", [T(-a, y, lift + 0.08), T(a, y, lift + 0.08)], 0.14, 4, 1)
    for x in (-a, a):
        for y in (-c, c):
            spun(k, "Hardware", T(x, y, -0.1), T(x, y, lift + 0.34), [(0, 0.38), (1, 0.34)], 6)


def knuckles(k, f, x, y, w=1.3, r=0.32, z=0.25):
    """A small hinge on a shield's upper edge."""
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = x - w / 2 + w / 3 * i
        spun(k, ch, f @ Vector((a + 0.02, y, z)), f @ Vector((a + w / 3 - 0.02, y, z)), [(0, r), (1, r)], 8)


def plate(k, f, w, h, *rest):
    """The grade's shield plate with lighter hinges."""
    shield(k, f, w, h, *rest)
    for s in (-1, 1):
        knuckles(k, f, s * w * 0.25, h / 2 + 0.3, min(1.5, w * 0.24))


def rear(k, x, z0, z1, y=-11.5):
    """The closed back end: a bolted plate, a recoil buffer and two tube loops."""
    zm = (z0 + z1) / 2
    block(k, "Hardware", x + 0.2, y - 0.1, y + 0.45, z0 - 0.2, z1 + 0.2, 0.5)
    ball(k, "Detail", (0, -11.95, zm), (0, y, zm), 1.15, 12, 0.1)
    ball(k, "Accent", (0, -11.75, zm), (0, -11.55, zm), 1.3, 12, 0.04)
    ball(k, "Primary", (0, -12.0, zm), (0, -11.9, zm), 0.55, 10, 0.03)
    for sx in (-1, 1):
        for zz in (z0 + 0.45, z1 - 0.45):
            bolt(k, (sx * (x - 0.45), y - 0.08, zz), (0, -1, 0), 0.3)


def build():
    b = Remake("RiotScattergun", (12, 24, 10), PAINTS, MESHES)
    b.shine = dict(**LOOK)
    k = b.node("keep", soft=0)
    z = 2.0

    # ---- receiver: a flat-sided black box, hinged white shields on both flanks
    block(k, "Primary", 2.0, -11.2, -2.0, -0.4, 4.1, 0.6)
    for y in (-11.1, -2.4):
        block(k, "Hardware", 2.22, y - 0.3, y + 0.35, -0.6, 4.3, 0.7)
    rear(k, 1.8, -0.2, 3.9)
    for s in (-1, 1):
        fr = face((s * 2.05, -6.75, 1.65), Y, Z, (s, 0, 0))
        plate(k, fr, 7.6, 3.9, "Secondary", "Primary", 0.45, False, True)
        # the slot you feed shells through, and a charging lever
        k.slab("Hardware", fr @ Matrix.Translation((0.3, 0.35, 0.55)), box(-2.1, -0.55, 2.1, 0.55, 0.25), 0.18, 0.05)
        for i in range(3):
            k.slab("Detail", fr @ Matrix.Translation((-0.85 + i * 1.15, 0.35, 0.68)), box(-0.3, -0.34, 0.3, 0.34, 0.1), 0.15, 0.04)
        ball(k, "Accent", (s * 2.5, -3.5, 2.0), (s * 3.45, -3.5, 2.0), 0.42, 10)
    # top: a mesh guard over the loading gate, hex bolts in rows
    top = face((0, -6.8, 4.05), Y, X, Z)
    k.slab("Hardware", top, box(-3.7, -1.45, 3.7, 1.45, 0.4), 0.2, 0.06)
    tray(k, top, 6.0, 2.4)
    for y in (-10.4,):
        for x in (-1.0, 1.0):
            bolt(k, (x, y, 4.1), Z, 0.3)

    # ---- the joint block in the middle and the bearings
    block(k, "Hardware", 2.1, -2.1, 1.6, -1.35, 3.6, 0.8)
    for y in (-1.75, 1.3):
        block(k, "Detail", 2.25, y - 0.18, y + 0.18, -1.5, 3.75, 0.85)
    for s in (-1, 1):
        for i in range(3):
            y = -1.0 + i * 0.75
            k.slab("Primary", face((s * 2.05, y, 2.95), Y, Z, (s, 0, 0)), box(-0.22, -0.55, 0.22, 0.55, 0.08), 0.3, 0.05)
    for y in (-0.9, 0.5):
        ball(k, "Accent", (-1.2, y, 3.55), (1.2, y, 3.55), 0.34, 8)
    bearings(k)

    # ---- barrel inside a square jacket with cooling slots
    barrel(k, -2.0, 11.6, z, 1.2)
    y0, y1 = 1.9, 8.2
    for n, u in (((1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (1, 0, 0))):
        n, u = Vector(n), Vector(u)
        fr = face(Vector((0, (y0 + y1) / 2, z)) + n * 1.6, Y, u, n)
        w = (y1 - y0) / 2
        # a slotted plate: two bolted rails, two ends, a solid middle and two narrow slots each way
        for side in (-1, 1):
            k.slab("Secondary", fr, box(-w, side * 1.5 - 0.45, w, side * 1.5 + 0.45, 0.08), 0.42, 0.1)
            for x in (-2.75, -0.95, 0.95, 2.75):
                bolt(k, fr @ Vector((x, side * 1.55, 0.42)), n, 0.26)
        for x0, x1 in ((-w, -2.45), (-1.82, -1.45), (-0.8, 0.8), (1.45, 1.82), (2.45, w)):
            k.slab("Secondary", fr, box(x0, -1.12, x1, 1.12), 0.36, 0.06)
        edge(k, fr @ Matrix.Translation((0, 0, 0.45)), 1.5, 0.9)
    for y in (y0 - 0.25, y1 + 0.25):
        block(k, "Primary", 2.3, y - 0.4, y + 0.4, z - 2.3, z + 2.3, 0.5)
        block(k, "Accent", 2.38, y - 0.15, y + 0.15, z - 2.38, z + 2.38, 0.52)

    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(k, (sx * 1.65, y1 + 0.65, z + sz * 1.75), Y, 0.3)

    # ---- muzzle: a clamp head with a warning band, two tube ram bars back to the jacket
    ball(k, "Hardware", (0, 9.9, z), (0, 11.6, z), 1.62, 14, 0.2)
    ball(k, "Accent", (0, 10.45, z), (0, 10.95, z), 1.76, 14, 0.06)
    bore(k, z, 1.5)
    for s in (-1, 1):
        # a tube ram from the jacket into a bolted lug on the muzzle ring
        ball(k, "Hardware", (s * 2.0, 8.6, z - 1.2), (s * 2.0, 10.5, z - 1.2), 0.28, 8, 0.05)
        ball(k, "Detail", (s * 2.0, 8.6, z - 1.2), (s * 2.0, 9.2, z - 1.2), 0.45, 8, 0.08)
        k.slab("Primary", face((s * 1.75, 10.2, z - 1.2), X, Z, Y), box(-0.65, -0.55, 0.65, 0.55, 0.15), 0.9, 0.08)
        bolt(k, (s * 2.0, 11.1, z - 1.2), Y, 0.3)

    # ---- two shell drums side by side, six shells each, with a tube bar round the outside
    zd = -2.7
    for s in (-1, 1):
        x = s * 2.0
        ball(k, "Hardware", (x, -9.5, zd), (x, -3.8, zd), 0.85, 12)
        ball(k, "Primary", (x, -9.55, zd), (x, -8.95, zd), 1.9, 14, 0.15)
        ball(k, "Detail", (x, -9.4, zd), (x, -9.1, zd), 1.98, 14, 0.05)
        ball(k, "Primary", (x, -4.45, zd), (x, -3.9, zd), 1.15, 12, 0.12)
        ball(k, "Accent", (x, -3.9, zd), (x, -3.45, zd), 0.75, 6, 0.08)
        ball(k, "Detail", (x, -10.0, zd), (x, -9.5, zd), 0.75, 10, 0.1)
        for i in range(6):
            a = TAU * i / 6 + (0 if s > 0 else math.pi)
            shell(k, (x + math.cos(a) * 1.3, -9.0, zd + math.sin(a) * 1.3), Y, 4.5, 0.52)
        tbar(k, [(s * 1.9, -10.7, -0.3), (s * 4.25, -9.8, zd), (s * 4.25, -4.0, zd), (s * 1.9, -3.0, -0.6)], 0.27)
    # the hanger between them
    block(k, "Hardware", 0.55, -9.6, -3.9, -3.4, -0.3, 0.2)
    for y in (-8.5, -6.8, -5.1):
        block(k, "Detail", 0.72, y - 0.25, y + 0.25, -3.6, -1.0, 0.2)
    return b
