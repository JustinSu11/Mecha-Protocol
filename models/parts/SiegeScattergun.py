"""Grapeshot: a siege shotgun with four heavy barrels in a square, held by two thick steel plates, behind a slab-armored receiver.

References on the sheet: World of Guns https://store.steampowered.com/app/262410 , shell saddle photo by Mesa Tactical (CC BY),
pierced heat shield photo by Laineema (CC BY). y is forward."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, PAINT

GRADE = "Siege"
MUZZLE = (0, 11.9, 0.6)
PAINTS = dict(PAINT, Gold="#a5854a")
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware")}
MESHES["Detail"] = [("*", ("Detail", "Gold"))]
PLAIN = 9500


def ball(k, ch, a, b, r, sides=12, c=0.14):
    """A drum or collar with chamfered ends."""
    L = (Vector(b) - Vector(a)).length
    e = min(0.3, c / L)
    spun(k, ch, a, b, [(0, r - c), (e, r), (1 - e, r), (1, r - c)], sides)


def rivet(k, at, n, r=0.36, ch="Accent", sides=None):
    """The huge domed rivet of the grade."""
    sides = sides or (8 if r >= 0.4 else 6)
    at, n = Vector(at), Vector(n).normalized()
    prof = [(0, r), (0.55, r * 0.9), (1, r * 0.4)] if r >= 0.48 else [(0, r), (1, r * 0.55)]
    spun(k, ch, at - n * 0.08, at + n * r * 0.95, prof, sides)


def block(k, ch, x, y0, y1, z0, z1, c=0.5, x0=None):
    """A bar along y with cut corners, x to each side."""
    a, b = (-x, x) if x0 is None else (x0, x)
    o = [(a + c, z0), (b - c, z0), (b, z0 + c), (b, z1 - c), (b - c, z1), (a + c, z1), (a, z1 - c), (a, z0 + c)]
    k.loft(ch, FLAT, [[(u, y, v) for u, v in o] for y in (y0, y1)])


def armor(k, fr, w, h, cut=0.8, under="Primary", over="Secondary", spots=True, r=0.34, step=0.45, t=0.5):
    """Slab armor in two layers with stepped edges and huge rivets. fr grows outwards. Returns the height of its face."""
    k.slab(under, fr, box(-w, -h, w, h, cut), t, 0.14)
    k.slab("Hardware", fr @ Matrix.Translation((0, 0, t - 0.04)), box(-w + step * 0.6, -h + step * 0.6, w - step * 0.6, h - step * 0.6, cut * 0.8), 0.2, 0.03)
    k.slab(over, fr @ Matrix.Translation((0, 0, t + 0.12)), box(-w + step, -h + step, w - step, h - step, cut * 0.7), t, 0.14)
    z = 2 * t + 0.12
    n = fr.to_3x3() @ Vector(Z)
    if spots:
        for u in (-1, 1):
            for v in (-1, 1):
                rivet(k, fr @ Vector((u * (w - step - 0.6), v * (h - step - 0.6), z)), n, r)
    return z


def keyblock(k, fr, w, h, d=0.45, ch="Primary"):
    """A dovetail block that locks two pieces, u across the joint, with one rivet."""
    o = [(-w, -h), (-w * 0.4, -h * 0.55), (w * 0.4, -h * 0.55), (w, -h), (w, h), (w * 0.4, h * 0.55), (-w * 0.4, h * 0.55), (-w, h)]
    k.slab(ch, fr, o, d, 0.08)
    rivet(k, fr @ Vector((0, 0, d)), fr.to_3x3() @ Vector(Z), min(0.3, h * 0.45), "Accent", 6)


def shell(k, base, d, L, r, case="Accent"):
    """A shotgun shell: a brass head with a rim, then the colored case with a folded end."""
    b, d = Vector(base), Vector(d).normalized()
    spun(k, "Gold", b, b + d * L * 0.3, [(0, r * 1.16), (0.18, r * 1.16), (0.2, r * 1.02), (1, r * 1.02)], 8)
    spun(k, case, b + d * L * 0.28, b + d * L, [(0, r * 0.94), (0.9, r * 0.94), (1, r * 0.72)], 8)


def saddle(k, x, y0, z, n=4, L=3.5, r=0.62, step=1.45):
    """A shell saddle on both flanks: shells stand in thick iron loops on a plate. x: the plate's face, y0: the first shell."""
    mid, half = y0 + step * (n - 1) / 2, step * n / 2 + 0.25
    for s in (-1, 1):
        for i in range(n):
            shell(k, (s * (x + 0.66), y0 + i * step, z + L / 2), (0, 0, -1), L, r)
        for v in (-0.85, 0.75):
            block(k, "Hardware", s * (x + 1.42), mid - half, mid + half, z + v - 0.32, z + v + 0.32, 0.12, s * (x + 0.8)) if s > 0 else block(
                k, "Hardware", s * (x + 0.8), mid - half, mid + half, z + v - 0.32, z + v + 0.32, 0.12, s * (x + 1.42))
            for y in (mid - half + 0.1, mid + half - 0.1):
                block(k, "Primary", max(s * (x - 0.1), s * (x + 1.5)), y - 0.25, y + 0.25, z + v - 0.45, z + v + 0.45, 0.1, min(s * (x - 0.1), s * (x + 1.5)))


def bearings(k, inner=1.8):
    """The round black joint in the middle of both sides."""
    for s in (-1, 1):
        ball(k, "Hardware", (s * inner, 0, 0), (s * 4.5, 0, 0), 1.4, 12)
        ball(k, "Primary", (s * 3.3, 0, 0), (s * 4.2, 0, 0), 1.8, 14)
        ball(k, "Hardware", (s * 4.05, 0, 0), (s * 5.72, 0, 0), 2.3, 14, 0.25)
        ball(k, "Secondary", (s * 4.5, 0, 0), (s * 5.1, 0, 0), 2.48, 14, 0.1)
        ball(k, "Detail", (s * 5.55, 0, 0), (s * 5.85, 0, 0), 1.3, 14, 0.08)
        ball(k, "Primary", (s * 5.75, 0, 0), (s * 6.0, 0, 0), 0.75, 12, 0.08)
        for i in range(6):
            a = TAU * i / 6
            rivet(k, (s * 5.7, math.cos(a) * 1.78, math.sin(a) * 1.78), (s, 0, 0), 0.3, "Accent", 6)


def bore(k, x, z, r, y=11.9):
    """The black hole in the end of a barrel, inside a steel lip."""
    spun(k, "Detail", (x, y - 0.5, z), (x, y, z), [(0, r), (0.7, r), (1, r * 0.84), (0.95, r * 0.68), (0.2, r * 0.64)], 12)
    spun(k, "Hardware", (x, y - 0.55, z), (x, y - 0.25, z), [(0, r * 0.66), (1, r * 0.64)], 12)


def absorber(k, a, b, R=0.6):
    """A heavy shock absorber without fine wire: sleeve, bright rod, thick spring rings and two eyes."""
    a, b = Vector(a), Vector(b)
    d = b - a
    ball(k, "Primary", a, a + d * 0.42, R, 8)
    spun(k, "Detail", a + d * 0.4, b, [(0, R * 0.5), (1, R * 0.5)], 6)
    for i in range(3):
        spun(k, "Hardware", a + d * (0.48 + i * 0.14), a + d * (0.55 + i * 0.14), [(0, R * 0.95), (1, R * 0.95)], 8)
    for e in (a, b):
        ball(k, "Secondary", e - d.normalized() * 0.3, e + d.normalized() * 0.4, R * 1.15, 8)


def wedge(k, x0, x1, pts, ch="Primary"):
    """A plate seen from the side: a (y, z) outline from x0 to x1."""
    k.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def build():
    b = Remake("SiegeScattergun", (12, 24, 10), PAINTS, MESHES)
    b.shine = dict(**LOOK)
    k = b.node("keep", soft=0)
    m, o = 0.6, 1.45

    # ---- receiver: a dark core, slab armor on every face, locked with key blocks
    block(k, "Hardware", 2.3, -10.7, -1.4, m - 3.2, m + 3.2, 0.8)
    for s in (-1, 1):
        # flanks: a dark bed with a thick rail above and below the shells
        for v in (1, -1):
            fr = face((s * 2.25, -6.5, m + v * 2.75), Y, (0, 0, v), (s, 0, 0))
            armor(k, fr, 4.75, 0.95, 0.35, spots=False, step=0.3, t=0.38)
            for u in (-3.6, 3.6):
                rivet(k, fr @ Vector((u, 0, 0.86)), (s, 0, 0), 0.42)
        keyblock(k, face((s * 2.25, -2.0, m), Y, Z, (s, 0, 0)), 0.75, 1.5, 0.8, "Secondary")
        keyblock(k, face((s * 2.25, -10.9, m), Y, Z, (s, 0, 0)), 0.6, 1.5, 0.8, "Secondary")
    saddle(k, 2.3, -8.65, m, 4)
    # above and below: two stepped slabs with a gap of machinery and a shock absorber pair along them
    for v in (1, -1):
        for yc, half in ((-8.8, 2.5), (-3.55, 1.9)):
            fr = face((0, yc, m + v * 2.9), X, Y, (0, 0, v))
            z = armor(k, fr, 2.6, half, 0.7, r=0.36)
            k.slab("Primary", fr @ Matrix.Translation((0, 0, z - 0.05)), box(-1.0, -0.4, 1.0, 0.4, 0.2), 0.22, 0.06)
        for x in (-1.2, 0, 1.2):
            ball(k, "Detail", (x, -6.4, m + v * 3.1), (x, -5.3, m + v * 3.1), 0.42, 8, 0.08)
        keyblock(k, face((0, -5.9, m + v * 3.25), Y, X, (0, 0, v)), 0.85, 1.9, 0.5, "Primary")
    # the back: a thick breech plate in layers with a buffer
    bk = face((0, -10.6, m), X, Z, (0, -1, 0))
    k.slab("Primary", bk, box(-3.1, -3.5, 3.1, 3.5, 1.1), 0.45, 0.14)
    armor(k, bk @ Matrix.Translation((0, 0, 0.4)), 2.55, 2.9, 0.9, "Secondary", "Primary", r=0.42, t=0.25, step=0.4)
    ball(k, "Hardware", (0, -11.4, m), (0, -11.85, m), 1.25, 10)
    ball(k, "Secondary", (0, -11.55, m), (0, -11.75, m), 1.45, 10, 0.04)
    rivet(k, (0, -11.86, m), (0, -1, 0), 0.22)
    for x in (-1, 1):
        for v in (-1, 1):
            ball(k, "Detail", (x * 2.75, -10.7, m + v * 1.5), (x * 2.75, -11.3, m + v * 1.5), 0.34, 8, 0.06)

    # ---- the four barrels, with keyed bands
    for x in (-o, o):
        for z in (m - o, m + o):
            ball(k, "Hardware", (x, -2.0, z), (x, 11.45, z), 1.15, 12)
            bore(k, x, z, 1.3)
            ball(k, "Primary", (x, 10.5, z), (x, 11.45, z), 1.4, 12)
            ball(k, "Accent", (x, 10.15, z), (x, 10.5, z), 1.32, 10, 0.06)
            for y in (3.4,):
                ball(k, "Primary", (x, y, z), (x, y + 0.7, z), 1.35, 10, 0.12)
    ball(k, "Primary", (0, -1.0, m), (0, 11.1, m), 0.55, 8)
    block(k, "Detail", 0.55, 10.55, 11.35, m - 0.55, m + 0.55, 0.15)

    # ---- the two thick steel plates, in layers, with huge rivets
    for y0, y1 in ((-1.7, 0.3), (6.0, 7.8)):
        block(k, "Secondary", 3.35, y0 + 0.45, y1 - 0.45, m - 3.35, m + 3.35, 1.1)
        block(k, "Primary", 3.0, y0, y0 + 0.55, m - 3.0, m + 3.0, 1.0)
        block(k, "Primary", 3.0, y1 - 0.55, y1, m - 3.0, m + 3.0, 1.0)
        for x in (-1, 1):
            for v in (-1, 1):
                rivet(k, (x * 2.3, y1, m + v * 2.3), (0, 1, 0), 0.42)
                rivet(k, (x * 2.3, y0, m + v * 2.3), (0, -1, 0), 0.42)
        for x in (-1, 1):
            rivet(k, (x * 2.55, y1, m), (0, 1, 0), 0.34, "Detail")
            rivet(k, (0, y1, m + x * 2.55), (0, 1, 0), 0.34, "Detail")
        yc = (y0 + y1) / 2
        for v in (1, -1):
            keyblock(k, face((0, yc, m + v * 3.3), X, Y, (0, 0, v)), 1.3, 0.75, 0.42, "Primary")
            for x in (-1.85, 1.85):
                rivet(k, (x, yc, m + v * 3.35), (0, 0, v), 0.36)
    for s in (-1, 1):
        keyblock(k, face((s * 3.3, 6.9, m), Z, Y, (s, 0, 0)), 1.5, 0.8, 0.5, "Primary")

    # ---- between the plates: shock absorbers above and below, and an armored pump slide on each flank
    for v in (1, -1):
        for x in (-1.45, 1.45):
            absorber(k, (x, 0.5, m + v * 3.0), (x, 5.8, m + v * 3.0), 0.6)
        block(k, "Secondary", 2.3, 2.75, 3.55, m + v * 2.5 - 0.45, m + v * 2.5 + 0.45, 0.2)
    for s in (-1, 1):
        fr = face((s * 2.65, 3.2, m), Y, Z, (s, 0, 0))
        armor(k, fr, 1.8, 1.6, 0.45, spots=False, step=0.35, t=0.38)
        for u in (-0.85, 0.0, 0.85):
            k.slab("Primary", fr @ Matrix.Translation((u, 0, 0.82)), box(-0.25, -1.0, 0.25, 1.0, 0.1), 0.34, 0.08)
        for v in (-0.85, 0.85):
            ball(k, "Detail", (s * 3.0, 0.0, m + v * 1.6), (s * 3.0, 1.6, m + v * 1.6), 0.34, 8, 0.05)
            ball(k, "Hardware", (s * 3.0, 5.0, m + v * 1.6), (s * 3.0, 6.3, m + v * 1.6), 0.44, 8, 0.06)

    bearings(k)
    return b
