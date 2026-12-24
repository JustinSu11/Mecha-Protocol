"""Tribute: three fat barrels side by side in one armored block with ivory tusks, the next three shells standing behind them.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from contextlib import contextmanager

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
COLORS = ("#96231f", "#57535c", "#c99a3e", "#17181b", "#8b8580")
PAINTS = {
    "Primary": "#96231f",
    "Secondary": "#57535c",
    "Ivory": "#e6d9bc",
    "Accent": "#c99a3e",
    "Hardware": "#19181c",
    "Detail": "#8d919b",
    "Void": "#060607",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff782d"
PLAIN = 10500
V = Vector
S, C = math.sin(math.radians(28)), math.cos(math.radians(28))
# The space of a leaning pipe: the mouth is at y = 0, the breech at minus its length, z points to the back of the mortar.
LEAN = Matrix(((1, 0, 0, 0), (0, S, -C, 5.6), (0, C, S, 8.55), (0, 0, 0, 1)))
FLOOR = -8.5


# ---------------------------------------------------------------- shapes that all three Warlord mortars are drawn with
# k is the node the far model keeps as it is, o the ornaments that only show close up.


def at(y, z=0.0, x=0.0):
    """A point in the space of the pipe, in the space of the part."""
    return LEAN @ V((x, y, z))


@contextmanager
def leaning(k, o):
    with k.placed(LEAN), o.placed(LEAN):
        yield


def block(k, ch, x0, x1, y0, y1, z0, z1, c=0.0):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    k.loft(ch, FLAT, [[(x, y, z) for x, y in box(x0, y0, x1, y1, c)] for z in (z0, z1)])


def side(x0, x1, pts):
    """The frame and the outline of a plate on a flank, from (y, z) points. It looks away from x0."""
    s = 1 if x1 > x0 else -1
    q = [(y * s, z) for y, z in pts]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
        q = q[::-1]
    return frame((x0, 0, 0), (0, s, 0), (0, 0, 1)), q


def plate(k, ch, pts, x0, x1, c=0.14):
    f, q = side(x0, x1, pts)
    k.slab(ch, f, q, abs(x1 - x0), c)


def rim(k, ch, pts, x0, x1, wide=0.6, high=0.4):
    """A raised band around the plate from x0 to x1."""
    f, q = side(x0, x1, pts)
    k.band(ch, f, q, 0.1, 0.1 + wide, abs(x1 - x0) - 0.05, high)


def bar(k, ch, a, b, r, sides=6):
    spun(k, ch, a, b, [(0, r), (1, r)], sides)


def drum(k, ch, a, b, r, sides=10, c=0.18):
    long = (V(b) - V(a)).length
    t = min(c / long, 0.3)
    spun(k, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def bolt(o, at_, way, r=0.24, ch="Accent"):
    at_, way = V(at_), V(way).normalized()
    spun(o, ch, at_ - way * 0.08, at_ + way * r * 1.3, [(0, r * 1.3), (0.5, r * 1.15), (1, r * 0.72)], 6)


def ring_of(o, centre, way, radius, n, r=0.22, ch="Accent", turn=0.2):
    centre, way = V(centre), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    for i in range(n):
        a = TAU * i / n + turn
        bolt(o, centre + (u * math.cos(a) + v * math.sin(a)) * radius, way, r, ch)


def hose(k, o, pts, r, ch="Hardware", every=3.0, band="Accent"):
    path = pipe(k, ch, pts, r, 5, 2)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        spun(k, band, e - d * 0.25, e + d * 0.7, [(0, r * 1.8), (1, r * 1.55)], 8)
    gone = 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.4 and (b - path[0]).length > 1.4:
            gone = 0
            d = (b - a).normalized()
            spun(k, "Detail", b - d * 0.3, b + d * 0.3, [(0, r * 1.55), (1, r * 1.55)], 6)


def ram(k, o, a, b, r, at_=0.55):
    """A hydraulic ram: sleeve, bright rod, and an eye in a lug on both ends."""
    a, b = V(a), V(b)
    m = a.lerp(b, at_)
    drum(k, "Hardware", a, m, r, 8, 0.15)
    bar(k, "Detail", a.lerp(b, at_ - 0.05), b, r * 0.62, 8)
    d = (b - a).normalized()
    for t in (a.lerp(b, at_) - d * 0.45,):
        drum(k, "Accent", t - d * 0.3, t + d * 0.3, r * 1.25, 8, 0.1)
    for c in (a, b):
        drum(k, "Secondary", c - V((r * 1.3, 0, 0)), c + V((r * 1.3, 0, 0)), r * 1.05, 8, 0.15)
        for s in (-1, 1):
            bolt(o, c + V((s * r * 1.3, 0, 0)), (s, 0, 0), r * 0.5)


def mouth(k, o, x, neck, hole=1.28, lip=1.74, ch="Accent", sides=12, long=1.1):
    """The thick ring around a bore, drawn in the space of the pipe."""
    with k.placed(Matrix.Translation((x, 0, 0))):
        tube(k, ch, [(-long, neck - 0.1), (-long, lip - 0.22), (-long + 0.22, lip), (-0.22, lip), (0, lip - 0.22), (0, hole + 0.12), (-0.12, hole)], sides)
    ring_of(o, (x, -0.03, 0), (0, 1, 0), (hole + lip) / 2 - 0.02, 8, 0.13, "Hardware", 0.39)


def collar(k, ch, x, y0, y1, r0, r1, sides=10, c=0.14):
    """A ring around a barrel. It is hollow, so the bore stays open."""
    with k.placed(Matrix.Translation((x, 0, 0))):
        tube(k, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], sides)


def barrel(k, o, x, breech, r, hole=1.28, sides=12, deep=6.0, ch="Hardware"):
    """An open pipe with a black bore, drawn in the space of the pipe, up to just under its mouth ring."""
    with k.placed(Matrix.Translation((x, 0, 0))):
        tube(k, "Void", [(-deep - 1.8, 0.05), (-deep - 1.8, r - 0.1), (-0.3, r - 0.1), (-0.3, hole), (-deep, hole)], sides)
    drum(k, ch, (x, breech, 0), (x, -deep - 1.7, 0), r, sides, 0.25)


def turntable(k, o, plates, trim, under="Hardware", n=10, r=7.6, gap=0.1):
    """The ring on the ground: a black disk, a lit seam and armor segments around it."""
    drum(k, under, (0, 0, -9.82), (0, 0, -9.25), r - 0.35, 20, 0.2)
    drum(k, "Hardware", (0, 0, -10), (0, 0, -9.7), 2.4, 10, 0.08)
    drum(k, "Glow", (0, 0, -9.35), (0, 0, -9.05), r - 0.2, 20, 0.04)
    drum(k, "Hardware", (0, 0, -9.15), (0, 0, FLOOR), r - 0.75, 20, 0.15)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        c, s = math.cos(a), math.sin(a)
        u, v = V((c, s, 0)), V((-s, c, 0))
        k.loft(trim if i % 2 else plates, FLAT, [[tuple(u * d + v * w + V((0, 0, z))) for d, w in ((2.0, -0.45), (6.6, -0.9), (6.6, 0.9), (2.0, 0.45))] for z in (-9.95, -9.78)])
    for i in range(n):
        a0, a1 = TAU * (i + gap / 2) / n, TAU * (i + 1 - gap / 2) / n
        turns = [a0, (a0 + a1) / 2, a1]
        outline = [(math.cos(a) * r, math.sin(a) * r) for a in turns] + [(math.cos(a) * (r - 1.9), math.sin(a) * (r - 1.9)) for a in turns[::-1]]
        k.slab(plates, Matrix.Translation((0, 0, -9.1)), outline, 0.85, 0.18)
        m = (a0 + a1) / 2
        c, s = math.cos(m), math.sin(m)
        u = V((-s, c, 0))
        mid = V((c * (r - 0.85), s * (r - 0.85), 0))
        k.loft(trim, FLAT, [[tuple(mid + u * q * 0.8 + V((c, s, 0)) * p + V((0, 0, z))) for q, p in ((-1, -0.35), (1, -0.35), (1, 0.35), (-1, 0.35))] for z in (-8.35, -7.98)])
        # One bolt for each spot, and none where a cheek stands on the ring.
        if abs(mid.x) < 4.8:
            bolt(o, mid + V((0, 0, -7.98)), (0, 0, 1), 0.2, "Detail")
        for a in (a0 + 0.09, a1 - 0.09):
            if abs(math.cos(a)) * (r - 0.5) < 4.8:
                bolt(o, (math.cos(a) * (r - 0.5), math.sin(a) * (r - 0.5), -8.25), (0, 0, 1), 0.2, "Detail")


def bearing(k, o, s, y, z, r, inner, cap="Accent", ring_="Secondary"):
    P = lambda x: (s * x, y, z)
    drum(k, "Hardware", P(inner), P(7.35), r, 12)
    drum(k, ring_, P(7.2), P(7.65), r * 0.78, 12, 0.14)
    drum(k, "Hardware", P(7.55), P(7.8), r * 0.54, 8, 0.08)
    drum(k, cap, P(7.7), P(8.0), r * 0.38, 6, 0.1)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        bolt(k, (s * 7.65, y + math.cos(a) * r * 0.66, z + math.sin(a) * r * 0.66), (s, 0, 0), 0.17)


def horn(k, pts, radii, ch="Ivory", sides=6, bands=(), band="Accent", smooth=3):
    """A tapering curved horn with metal bands at these shares of its way."""
    path = pipe(k, ch, pts, lambda t: radii[0] + (radii[-1] - radii[0]) * t**1.4, sides, smooth)
    for t in bands:
        i = max(1, min(len(path) - 2, round(t * (len(path) - 1))))
        d = (path[i + 1] - path[i - 1]).normalized()
        r = radii[0] + (radii[-1] - radii[0]) * t**1.4
        drum(k, band, path[i] - d * 0.3, path[i] + d * 0.3, r * 1.22, 8, 0.1)
    return path


def made(name, colors=PAINTS):
    b = Remake(name, (16, 20, 20), colors, MESHES)
    b.shine = dict(Primary=(0.45, 0.35), Secondary=(0.6, 0.4), Ivory=(0.0, 0.55), Accent=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    # A small block of each channel inside the ring. Without it, a mesh with nothing but ornaments besides its kept shapes
    # would take them into the far model, torn.
    b.main.bevel = 0
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        block(b.main, ch, i * 0.75 - 2.2, i * 0.75 - 1.6, -0.35, 0.35, -9.75, -9.15)
    return b, b.node("keep", soft=0), b.node("trim", soft=0, ornament=True)


# ---------------------------------------------------------------- Tribute

CHEEK = [(-6.0, -8.7), (6.0, -8.7), (5.4, -6.0), (2.9, -0.4), (1.9, 1.2), (-0.7, 1.2), (-2.0, -0.4), (-5.5, -6.0)]


def cheeks(k, o):
    pivot = at(-10.0)
    for s in (1, -1):
        plate(k, "Secondary", CHEEK, s * 5.75, s * 6.5, 0.16)
        rim(k, "Primary", CHEEK, s * 5.75, s * 6.5, 0.75, 0.42)
        # Small rivets all along the red rim.
        mid = V((0, sum(y for y, _ in CHEEK) / len(CHEEK), sum(z for _, z in CHEEK) / len(CHEEK)))
        for (y0, z0), (y1, z1) in zip(CHEEK, CHEEK[1:] + CHEEK[:1]):
            n = int(math.hypot(y1 - y0, z1 - z0) / 1.1)
            for i in range(1, n):
                q = V((0, y0 + (y1 - y0) * i / n, z0 + (z1 - z0) * i / n))
                q += (mid - q).normalized() * 0.55
                if any(math.hypot(q.y - y * 0.88, q.z - (z * 0.9 - 0.45)) < 1.0 for y, z in CHEEK):
                    continue
                if q.z < -7.8 and any(abs(q.y - f) < 1.0 for f in (-5.0, 0.0, 5.0)):
                    continue
                bolt(o, (s * 6.9, q.y, q.z), (s, 0, 0), 0.14, "Detail")
        # The elevating gear in the middle of the cheek.
        cy, cz = pivot.y, pivot.z
        teeth = []
        for i in range(6):
            for share, rr_ in ((0.0, 3.9), (0.12, 4.55), (0.48, 4.55), (0.6, 3.9)):
                a = math.radians(214 + 92 * (i + share) / 5.6)
                teeth.append((cy + math.cos(a) * rr_, cz + math.sin(a) * rr_))
        teeth += [(cy + math.cos(math.radians(a)) * 3.2, cz + math.sin(math.radians(a)) * 3.2) for a in (306, 288, 262, 238, 216)]
        plate(k, "Detail", teeth, s * 6.4, s * 7.1, 0.1)
        for a in (234, 260, 288):
            bar(k, "Detail", (s * 6.75, cy + math.cos(math.radians(a)) * 1.8, cz + math.sin(math.radians(a)) * 1.8), (s * 6.75, cy + math.cos(math.radians(a)) * 3.4, cz + math.sin(math.radians(a)) * 3.4), 0.34)
        drum(k, "Hardware", (s * 6.3, cy + 0.2, cz - 4.9), (s * 7.25, cy + 0.2, cz - 4.9), 0.95, 10)
        drum(o, "Detail", (s * 7.15, cy + 0.2, cz - 4.9), (s * 7.5, cy + 0.2, cz - 4.9), 0.45, 6, 0.08)
        # Armor layers, a hatch and two braces below it.
        plate(k, "Secondary", [(-4.6, -5.9), (-0.4, -5.9), (-0.4, -4.6), (-3.6, -4.6)], s * 6.4, s * 6.85, 0.12)
        plate(k, "Secondary", [(0.9, -5.9), (4.4, -5.9), (3.4, -4.6), (0.9, -4.6)], s * 6.4, s * 6.85, 0.12)
        for y in (-3.2, -1.3, 1.8, 3.0):
            bolt(o, (s * 6.85, y, -5.25), (s, 0, 0), 0.22)
        block(k, "Hardware", s * 6.4, s * 6.8, -2.9, -0.6, -7.4, -6.1, 0.1)
        block(o, "Secondary", s * 6.7, s * 7.0, -2.6, -0.9, -7.15, -6.35, 0.08)
        block(k, "Hardware", s * 6.4, s * 6.8, 1.2, 3.8, -7.4, -6.1, 0.1)
        for i in range(3):
            block(k, "Glow", s * 6.7, s * 6.92, 1.5 + i * 0.75, 1.95 + i * 0.75, -7.15, -6.35)
        for y, z in CHEEK:
            bolt(k, (s * 6.9, y * 0.88, z * 0.9 - 0.45), (s, 0, 0), 0.26)
        bearing(k, o, s, cy, cz, 2.3, 5.2)
        # A liner on the inner face, under the tube block: red with a gold rim, a vent and rivets.
        liner = [(-4.0, -8.15), (4.6, -8.15), (4.7, -6.6), (3.15, -2.3), (2.3, -2.6), (0.6, -5.75), (-1.8, -4.95), (-3.2, -4.95)]
        plate(k, "Primary", liner, s * 5.8, s * 5.4, 0.12)
        rim(k, "Accent", liner, s * 5.8, s * 5.4, 0.3, 0.22)
        block(k, "Hardware", s * 5.15, s * 5.5, -2.2, 2.2, -7.5, -6.2, 0.1)
        for y in (-1.45, -0.25, 0.95):
            block(k, "Detail", s * 5.0, s * 5.25, y, y + 0.55, -7.3, -6.4)
        bar(k, "Hardware", (s * 5.25, 1.7, -5.7), (s * 5.25, 3.2, -3.3), 0.3, 6)
        for y, z in ((-3.1, -5.55), (-3.1, -7.4), (3.0, -5.7), (3.0, -7.5), (3.55, -4.35), (-1.3, -5.6)):
            bolt(o, (s * 5.4, y, z), (-s, 0, 0), 0.24, "Accent" if z > -6 else "Detail")
        # Feet of the cheek, clamped to the ring.
        for y in (-5.0, 0.0, 5.0):
            block(k, "Hardware", s * 5.3, s * 7.0, y - 0.7, y + 0.7, -8.75, -7.95, 0.2)
    # Cross beams between the cheeks.
    for y, z in ((-4.4, -7.4), (4.4, -7.4)):
        bar(k, "Hardware", (-5.9, y, z), (5.9, y, z), 0.75, 8)
        for x in (-5.35, 5.35):
            drum(k, "Hardware", (x - 0.45, y, z), (x + 0.45, y, z), 0.95, 6, 0.15)
        for x in (-3.0, 3.0):
            drum(o, "Secondary", (x - 0.45, y, z), (x + 0.45, y, z), 0.95, 8, 0.12)


def tubes(k, o):
    with leaning(k, o):
        for x in (-3.5, 0, 3.5):
            barrel(k, o, x, -15.4, 1.62, 1.28, 12, 6.0)
            mouth(k, o, x, 1.62)
            collar(k, "Detail", x, -2.35, -1.75, 1.5, 1.72)
            # Its breech: a cap, a hex knob and a light.
            drum(k, "Secondary", (x, -16.0, 0), (x, -14.9, 0), 1.7, 8, 0.25)
            for y in (-11.3, -6.3):
                collar(o, "Detail", x, y, y + 0.4, 1.55, 1.74, 16, 0.08)
            drum(k, "Glow", (x, -16.2, 0), (x, -15.9, 0), 1.05, 10, 0.04)
            drum(o, "Hardware", (x, -16.8, 0), (x, -16.1, 0), 0.75, 6, 0.15)
        # The armor block: three heavy collars with gaps that show the barrels and the light between them.
        block(k, "Glow", -2.2, -1.3, -14.0, -4.0, -0.5, 0.5)
        block(k, "Glow", 1.3, 2.2, -14.0, -4.0, -0.5, 0.5)
        for y0, y1 in ((-14.6, -12.7), (-9.7, -7.9), (-4.8, -3.0)):
            for z in (-1, 1):
                k.loft("Primary", FLAT, [[(u, y, z * v) for u, v in ((-5.6, 1.42), (5.6, 1.42), (5.6, 1.65), (4.7, 2.3), (-4.7, 2.3), (-5.6, 1.65))] for y in (y0, y1)])
                block(k, "Accent", -4.4, 4.4, y0 + 0.55, y1 - 0.55, z * 2.2, z * 2.55, 0.12)
                for x in (-3.5, -1.75, 1.75, 3.5):
                    bolt(k, (x, (y0 + y1) / 2, z * 2.55), (0, 0, z), 0.24, "Hardware")
            for s in (-1, 1):
                block(k, "Hardware", s * 4.9, s * 5.85, y0 + 0.2, y1 - 0.2, -1.55, 1.55, 0.15)
                for z in (-0.5, 0.5):
                    bolt(k, (s * 5.85, (y0 + y1) / 2, z), (s, 0, 0), 0.22)
        # Front plates between the collars, each with a gold rim and vents.
        for y0, y1 in ((-12.5, -9.9), (-7.7, -5.0)):
            for x in (-1.75, 1.75):
                block(k, "Secondary", x - 1.45, x + 1.45, y0, y1, -2.15, -1.45, 0.3)
                block(k, "Hardware", x - 0.95, x + 0.95, y0 + 0.4, y1 - 0.4, -2.35, -2.05, 0.15)
                for i in range(2):
                    y = y0 + 0.65 + i * 0.75
                    block(k, "Detail", x - 0.75, x + 0.75, y, y + 0.34, -2.55, -2.25)
                for u in (-1.2, 1.2):
                    for y in (y0 + 0.3, y1 - 0.3):
                        bolt(o, (x + u, y, -2.15), (0, 0, -1), 0.17)
        # Side rails with rungs.
        for s in (-1, 1):
            for z in (-1.15, 1.15):
                bar(k, "Accent", (s * 5.25, -14.0, z), (s * 5.25, -3.6, z), 0.26, 4)
            for y in (-11.3, -6.4):
                block(k, "Detail", s * 4.9, s * 5.55, y - 0.2, y + 0.2, -1.3, 1.3)
        # The breech yoke.
        block(k, "Hardware", -4.6, 4.6, -15.2, -14.4, -1.0, 1.0, 0.3)


def shells(k, o):
    """The next three shells, standing in clamps behind the barrels."""
    with leaning(k, o):
        for x in (-3.5, 0, 3.5):
            a, b = V((x, -13.2, 4.6)), V((x, -4.4, 4.6))
            P = lambda t: a.lerp(b, t)
            drum(k, "Hardware", P(0.0), P(0.14), 1.05, 10, 0.15)
            bar(k, "Detail", P(0.1), P(0.3), 0.65, 8)
            spun(k, "Accent", P(0.25), P(0.62), [(0, 0.9), (0.2, 1.5), (1, 1.5)], 10)
            drum(k, "Glow", P(0.61), P(0.67), 1.42, 8, 0.04)
            spun(k, "Primary", P(0.66), b, [(0, 1.5), (0.35, 1.3), (0.7, 0.8), (1, 0.18)], 10)
            drum(k, "Hardware", P(0.42), P(0.49), 1.6, 8, 0.1)
            for i in range(4):
                an = TAU * (i + 0.5) / 4
                u = V((math.cos(an), 0, math.sin(an)))
                w = V((-u.z, 0, u.x)) * 0.14
                pts = [(0.03, 0.5), (0.03, 1.55), (0.14, 1.55), (0.28, 0.7)]
                k.loft("Secondary", FLAT, [[tuple(P(t) + u * rr_ + w * q) for t, rr_ in pts] for q in (-1, 1)])
        # Two clamp bars that carry them, on posts out of the block.
        for y in (-10.6, -6.9):
            block(k, "Secondary", -5.3, 5.3, y - 0.45, y + 0.45, 2.45, 3.15, 0.2)
            for x in (-5.0, -1.75, 1.75, 5.0):
                block(k, "Hardware", x - 0.35, x + 0.35, y - 0.35, y + 0.35, 1.0, 4.5, 0.1)
                drum(o, "Accent", (x, y, 4.35), (x, y, 4.85), 0.45, 6, 0.1)


def tusks(k, o):
    with leaning(k, o):
        for s in (-1, 1):
            drum(k, "Hardware", (s * 4.9, -8.6, -1.6), (s * 6.0, -8.6, -2.2), 1.3, 10, 0.2)
            horn(k, [(s * 5.6, -8.6, -2.1), (s * 6.95, -7.0, -3.6), (s * 7.05, -4.0, -4.3), (s * 6.7, -1.4, -3.9), (s * 5.9, 0.2, -2.8)], [0.9, 0.08], bands=(0.05, 0.4))


def mount(k, o):
    for s in (-1, 1):
        ram(k, o, (s * 2.6, 6.0, -8.0), at(-9.0, -2.4, s * 2.6), 0.72)
        for y in (6.0,):
            block(k, "Secondary", s * 1.5, s * 3.7, y - 0.8, y + 0.8, -8.7, -7.8, 0.25)
        # Hoses from the breech down to the ring.
        hose(k, o, [at(-15.6, 0.8, s * 1.75), (s * 2.0, -5.0, -5.6), (s * 2.2, -5.9, -7.0), (s * 2.6, -5.9, -8.4)], 0.34)
    # The recoil block under the breech.
    ram(k, o, (0, -3.4, -7.9), at(-13.6, -1.8), 0.95)
    block(k, "Secondary", -1.8, 1.8, -4.4, -2.4, -8.7, -7.8, 0.3)


def build():
    b, k, o = made("WarlordMortar")
    turntable(k, o, "Primary", "Accent")
    cheeks(k, o)
    tubes(k, o)
    shells(k, o)
    tusks(k, o)
    mount(k, o)
    return b
