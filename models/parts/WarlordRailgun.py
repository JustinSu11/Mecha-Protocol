"""Decree: a near black iron railgun with red light in its seams, a raised tail and a red war blade along each side.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#35303f",  # near black iron
    "Secondary": "#77717f",
    "Ivory": "#e6d9bc",
    "Accent": "#b4261e",
    "Red": "#b4261e",
    "Gold": "#d8a23e",
    "Hardware": "#141519",
    "Detail": "#9298a3",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#e0202e"
PLAIN = 9000
V = Vector


# ---------------------------------------------------------------- shapes that all three railguns are drawn with
# k is the node the far model keeps as it is, o the ornaments that only show close up.


def block(k, ch, x0, x1, y0, y1, z0, z1, c=0.0):
    """A box. With c its upright edges are cut."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    pts = box(x0, y0, x1, y1, c)
    k.loft(ch, FLAT, [[(x, y, z) for x, y in pts] for z in (z0, z1)])


def plate(k, ch, pts, x0, x1, c=0.14):
    """A flank plate with a (y, z) outline, from x0 (inner) to x1 (outer face, chamfered)."""
    s = 1 if x1 > x0 else -1
    q = [(y * s, z) for y, z in pts]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
        q = q[::-1]
    k.slab(ch, frame((x0, 0, 0), (0, s, 0), (0, 0, 1)), q, abs(x1 - x0), c)


OCT = [(-1, -0.55), (-0.55, -1), (0.55, -1), (1, -0.55), (1, 0.55), (0.55, 1), (-0.55, 1), (-1, 0.55)]


def bar(k, ch, stations, section=OCT):
    """A bar along y. Stations are (y, x, z, half width, half height)."""
    k.loft(ch, FLAT, [[(x + u * w, y, z + v * h) for u, v in section] for y, x, z, w, h in stations])


def rod(k, ch, a, b, r, sides=6):
    spun(k, ch, a, b, [(0, r), (1, r)], sides)


def drum(k, ch, a, b, r, sides=10, c=0.18):
    """A drum with cut rims."""
    long = (V(b) - V(a)).length
    t = min(c / long, 0.3)
    spun(k, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def bolt(o, at, way, r=0.2, ch="Detail"):
    at, way = V(at), V(way).normalized()
    # A hexagon head that spreads into its washer: cheap, so that the meshes stay under their limit.
    spun(o, ch, at - way * 0.06, at + way * r * 1.25, [(0, r * 1.25), (0.55, r * 1.1), (1, r * 0.72)], 6)


def hose(k, o, pts, r, ch="Hardware", every=2.9, band="Gold", sides=5, smooth=3):
    """A hose with a fitting at each end and clamps along it."""
    path = pipe(k, ch, pts, r, sides, smooth)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        spun(k, band, e - d * 0.15, e + d * 0.75, [(0, r * 1.75), (1, r * 1.6)], 6)
    gone = 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.4:
            gone = 0
            d = (b - a).normalized()
            spun(k, "Detail", b - d * 0.28, b + d * 0.28, [(0, r * 1.55), (1, r * 1.55)], 6)
    for i in range(2, len(path) - 2, 2):
        d = (path[i + 1] - path[i - 1]).normalized()
        spun(o, "Hardware", path[i] - d * 0.1, path[i] + d * 0.1, [(0, r * 1.2), (1, r * 1.2)], 8)


def ribs(k, o, a, b, r, n, ch="Detail", core="Hardware"):
    """A recoil spring: a ribbed sleeve on a rod, with a collar at each end."""
    a, b = V(a), V(b)
    d = b - a
    rod(k, core, a, b, r * 0.62, 6)
    prof = [(0.03, r * 0.6)]
    step = 0.94 / n
    for i in range(n):
        t = 0.03 + step * i
        prof += [(t + step * 0.2, r), (t + step * 0.55, r), (t + step * 0.75, r * 0.6)]
    spun(k, ch, a, b, prof + [(0.97, r * 0.6)], 6)
    for e in (a, b - d.normalized() * 0.55):
        drum(k, "Hardware", e, e + d.normalized() * 0.55, r * 1.2, 8, 0.12)


def vent(o, at, way, long, wide, n=4, ch="Hardware"):
    """Slats on a flat face: `way` is out, the slats lie across y."""
    at, way = V(at), V(way).normalized()
    u = V(Y).cross(way).normalized()
    for i in range(n):
        y = -long / 2 + long * (i + 0.5) / n
        pts = [at + V((0, y, 0)) + u * s * wide / 2 + way * 0.08 for s in (-1, 1)]
        rod(o, ch, pts[0], pts[1], long / n * 0.28, 6)


def bearing(k, o, s, inner, rim="Secondary", cap="Accent", z=0.0):
    """The round black bearing on a flank: it reaches the edge of the block."""
    P = lambda x: (s * x, 0, z)
    drum(k, "Hardware", P(inner), P(3.75), 1.75, 10)
    drum(k, rim, P(3.55), P(4.25), 2.35, 14, 0.2)
    drum(k, "Hardware", P(4.05), P(4.72), 1.95, 14, 0.2)
    drum(k, cap, P(4.6), P(4.9), 1.05, 10, 0.12)
    spun(k, "Gold", P(4.8), P(5.0), [(0, 0.55), (1, 0.42)], 6)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        bolt(o, (s * 4.72, math.cos(a) * 1.5, z + math.sin(a) * 1.5), (s, 0, 0), 0.2)
        bolt(o, (s * 4.25, math.cos(a + 0.39) * 2.12, z + math.sin(a + 0.39) * 2.12), (s, 0, 0), 0.14, "Gold")


def made(name, paints=PAINTS):
    b = Remake(name, (10, 48, 10), paints, MESHES)
    b.shine = dict(Primary=(0.55, 0.4), Secondary=(0.6, 0.4), Ivory=(0.0, 0.55), Accent=(0.45, 0.35), Red=(0.45, 0.35), Gold=(0.85, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    return b, b.node("keep", soft=0), b.node("trim", ornament=True)


def studs(q, spots, way):
    """One tiny stud of each color in the node `q`, which is neither kept nor an ornament. A mesh with nothing but kept and
    close-up faces would keep the close-up ones, torn to shards, in the far model."""
    for at, ch in zip(spots, ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        bolt(q, at, way, 0.2, ch)


# ---------------------------------------------------------------- Decree

A = 0.75  # half the air gap
RAIL = [(-3.0, 4.3), (6.0, 4.25), (13.0, 3.85), (18.0, 3.5), (21.5, 2.85), (23.9, 1.15)]


def outer(y):
    for (y0, b0), (y1, b1) in zip(RAIL, RAIL[1:]):
        if y <= y1:
            return b0 + (b1 - b0) * max(0, (y - y0) / (y1 - y0))
    return RAIL[-1][1]


def inner(y):
    return A if y < 21 else A - (y - 21) * 0.09


def rail(k, o, s):
    Z_ = lambda v: s * v
    # The conductor at the gap, with its brass shoes, and the dark beam behind it.
    bar(k, "Hardware", [(y, 0, Z_(inner(y) + 0.38), w, 0.38) for y, w in ((-3, 1.15), (20, 1.1), (23.3, 0.45))])
    bar(k, "Hardware", [(y, 0, Z_((inner(y) + outer(y)) / 2), w, max(0.2, (outer(y) - inner(y)) / 2 - 0.35)) for y, w in ((-3, 0.85), (19, 0.8), (22.8, 0.4))])
    for y in (4.2, 6.4, 10.4, 12.2, 16.4, 18.2):
        for x in (-1, 1):
            block(o, "Secondary", x * 0.9, x * 1.34, y, y + 1.0, Z_(A + 0.14), Z_(A + 0.7))
        for x in (-1, 1):
            bolt(o, (x * 1.34, y + 0.5, Z_(A + 0.42)), (x, 0, 0), 0.15)
    for y in range(3, 21):
        block(o, "Detail", -0.5, 0.5, y + 0.2, y + 0.5, Z_(A - 0.08), Z_(A + 0.2))
    segs = ((1.8, 7.5), (8.7, 13.7), (14.9, 19.2), (20.2, 22.6))
    for i, (y0, y1) in enumerate(segs):
        b0, b1, ym = outer(y0), outer(y1), (y0 + y1) / 2
        w = (1.5, 1.42, 1.34, 1.05)[i]
        # The roof of the rail and the ridge on it.
        bar(k, "Primary", [(y, 0, Z_((inner(y) + 1.15 + outer(y)) / 2), ww, max(0.25, (outer(y) - inner(y) - 1.15) / 2)) for y, ww in ((y0, w * 0.85), (y0 + 0.5, w), (y1, w * 0.92))])
        bar(k, "Secondary", [(y, 0, Z_(outer(y) + 0.08), ww, 0.26) for y, ww in ((y0 + 0.5, 0.45), (y0 + 1.1, 0.7), (y1 - 0.9, 0.62), (y1 - 0.2, 0.3))])
        for x in (-1, 1):
            # A cheek with a saw cut at the back, and a brass lip on its lower edge.
            zi = inner(ym) + 0.95
            pts = [(y0 + 0.15, zi + 0.35), (y0 + 1.1, zi), (y1 - 0.5, zi), (y1 + 0.35, zi + 0.55), (y1 - 0.5, b1 - 0.35), (y0 + 1.0, b0 - 0.3), (y0 + 0.2, b0 - 0.75)]
            if i == 3:
                pts = [(y0 + 0.15, zi + 0.3), (y0 + 1.1, zi), (y1 - 0.5, zi), (y1 - 0.3, zi + 0.4), (y0 + 1.0, outer(y0 + 1.0) - 0.3), (y0 + 0.2, b0 - 0.6)]
            plate(k, "Primary", [(y, Z_(z)) for y, z in pts], x * w * 0.8, x * (w + 0.28))
            if i in (0, 2):
                block(k, "Gold", x * (w + 0.1), x * (w + 0.46), y0 + 1.1, y1 - 0.6, Z_(zi - 0.14), Z_(zi + 0.2))
            if y1 - y0 > 3:
                zc = (zi + min(b0, b1)) / 2 + 0.1
                plate(k, "Secondary", [(y0 + 1.3, Z_(zc - 0.3)), (y1 - 1.7, Z_(zc - 0.3)), (y1 - 1.1, Z_(zc + 0.34)), (y0 + 1.7, Z_(zc + 0.34))], x * (w + 0.2), x * (w + 0.52), 0.1)
                block(k, "Glow", x * (w + 0.4), x * (w + 0.62), y0 + 2.0, y1 - 1.9, Z_(zc - 0.08), Z_(zc + 0.14))
                for y in (y0 + 1.7, y1 - 1.7):
                    bolt(o, (x * (w + 0.52), y, Z_(zc + 0.02)), (x, 0, 0), 0.16)
            for y, z in ((y0 + 0.8, b0 - 0.75), (y1 - 0.7, b1 - 0.75), (ym, zi + 0.32)) if i < 3 else ((y0 + 0.9, zi + 0.45),):
                bolt(o, (x * (w + 0.28), y, Z_(z)), (x, 0, 0), 0.18)
        for y in (y0 + 1.6, y1 - 1.3) if i < 3 else ():
            for x in (-0.95, 0.95):
                bolt(o, (x, y, Z_(outer(y) - 0.02)), (0, 0, s), 0.18)
        if i < 3:
            # Three louvers that lie on the ridge and climb down with it.
            ridge = [(y, outer(y) + 0.34) for y in (y0 + 0.5, y0 + 1.1, y1 - 0.9, y1 - 0.2)]

            def top(y):
                for (ya, za), (yb, zb) in zip(ridge, ridge[1:]):
                    if y <= yb:
                        return za + (zb - za) * (y - ya) / (yb - ya)
                return ridge[-1][1]

            for y in (ym - 0.55, ym, ym + 0.55):
                o.loft("Hardware", FLAT, [[(x, v, Z_(top(v) + h)) for x, h in ((-0.46, -0.16), (0.46, -0.16), (0.36, 0.14), (-0.36, 0.14))] for v in (y - 0.15, y + 0.15)])
    # Red light in the seams between the pieces.
    for y in (8.1, 14.3, 19.7):
        h = outer(y) - 0.45
        block(k, "Glow", -1.12, 1.12, y - 0.62, y + 0.62, Z_(inner(y) + 0.8), Z_(h))
    # The point of the rail.
    k.loft("Red", FLAT, [[(-w, y, Z_(z0)), (w, y, Z_(z0)), (w, y, Z_(z1)), (0, y, Z_(z1 + 0.3)), (-w, y, Z_(z1))] for y, w, z0, z1 in ((22.3, 1.0, inner(22.3) + 0.1, outer(22.3) - 0.2), (24.0, 0.12, 0.62, 0.85))])


def clamp(k, o, y):
    top = outer(y) - 0.3
    for x in (-1, 1):
        block(k, "Hardware", x * 1.45, x * 2.05, y - 0.42, y + 0.42, -top, top, 0.14)
        block(k, "Secondary", x * 1.75, x * 2.22, y - 0.55, y + 0.55, -1.0, 1.0, 0.16)
        for z in (-0.55, 0.55):
            bolt(o, (x * 2.22, y, z), (x, 0, 0), 0.2)
        for s in (-1, 1):
            bolt(o, (x * 2.05, y, s * (top - 0.55)), (x, 0, 0), 0.34, "Gold")
    for s in (-1, 1):
        block(k, "Hardware", -2.05, 2.05, y - 0.46, y + 0.46, s * (top - 0.35), s * (top + 0.4), 0.14)
        block(k, "Accent", -1.0, 1.0, y - 0.56, y + 0.56, s * (top + 0.25), s * (top + 0.62), 0.18)
        for x in (-1.55, 1.55):
            bolt(o, (x, y, s * (top + 0.4)), (0, 0, s), 0.2)


def yoke(k, o):
    block(k, "Hardware", -1.9, 1.9, -4.6, 2.3, -3.3, 3.3, 0.4)
    for s in (-1, 1):
        bar(k, "Primary", [(y, 0, s * z, w, 0.5) for y, z, w in ((-4.4, 3.45, 2.0), (-3.4, 3.65, 2.35), (1.0, 3.65, 2.35), (2.4, 3.35, 1.7))])
        bar(k, "Secondary", [(y, 0, s * 4.2, w, 0.22) for y, w in ((-3.2, 0.9), (-2.6, 1.3), (0.2, 1.3), (1.2, 0.7))])
        block(k, "Gold", -2.46, 2.46, 0.3, 0.8, s * 3.3, s * 4.02)
        for x in (-1.0, 1.0):
            for y in (-2.4, -0.4):
                bolt(o, (x, y, s * 4.42), (0, 0, s), 0.22)
    for x in (-1, 1):
        plate(k, "Secondary", [(-4.3, -2.7), (1.3, -2.7), (2.5, -1.4), (2.5, 1.4), (1.3, 2.7), (-4.3, 2.7)], x * 1.8, x * 2.65)
        for y, z in ((-3.7, 2.1), (-3.7, -2.1), (1.2, 2.1), (1.2, -2.1), (-3.7, 0)):
            bolt(o, (x * 2.65, y, z), (x, 0, 0), 0.22, "Gold")
        block(k, "Primary", x * 2.55, x * 2.95, -4.0, -2.6, -1.5, 1.5, 0.14)
        for z in (-0.8, 0, 0.8):
            block(k, "Glow", x * 2.85, x * 3.05, -3.7, -2.9, z - 0.18, z + 0.18)
        bearing(k, o, x, 2.4)


def cells(k, o):
    bar(k, "Hardware", [(y, 0, 0, 1.3, 2.0) for y in (-17.0, -4.2)])
    for x in (-1, 1):
        for s in (-1, 1):
            c = lambda y: (x * 2.35, y, s * 1.85)
            drum(k, "Secondary", c(-16.4), c(-5.2), 1.3, 9)
            drum(k, "Glow", c(-11.6), c(-10.2), 1.36, 10, 0.05)
            for i in range(4):
                u, w = across(TAU * (i + 0.5) / 4)
                rod(o, "Hardware", V(c(-11.8)) + u * 1.36, V(c(-10.0)) + u * 1.36, 0.19, 4)
            for y in (-14.9, -12.1, -9.7, -7.0):
                gold = y in (-12.1, -9.7)
                drum(k if gold else o, "Gold" if gold else "Hardware", c(y - 0.35), c(y + 0.35), 1.52, 9, 0.12)
            for y0, y1 in ((-17.2, -16.0), (-5.6, -4.3)):
                drum(k, "Hardware", c(y0), c(y1), 1.45, 8, 0.25)
            for y in (-15.7, -13.5, -8.35, -6.2):
                drum(o, "Detail", c(y - 0.12), c(y + 0.12), 1.42, 24, 0.05)
            for i in range(10):
                a = TAU * i / 10
                for y in (-14.9, -7.0):
                    bolt(o, V(c(y)) + V((math.cos(a) * 1.5, 0, math.sin(a) * 1.5)), (math.cos(a), 0, math.sin(a)), 0.14)
        # Between the cells of a flank: a bus bar with its posts.
        block(k, "Primary", x * 2.6, x * 3.2, -15.6, -6.2, -0.45, 0.45, 0.12)
        for y in (-14.6, -12.2, -9.6, -7.2):
            block(k, "Detail", x * 3.05, x * 3.45, y - 0.4, y + 0.4, -0.62, 0.62, 0.1)
            bolt(o, (x * 3.45, y, 0), (x, 0, 0), 0.2, "Gold")
        hose(k, o, [(x * 3.1, -15.6, -0.6), (x * 3.9, -13.0, -1.3), (x * 3.8, -6.5, -1.2), (x * 2.6, -3.6, -1.6)], 0.26, "Accent")
    # Over and under the cells: an armored cradle with a recoil spring along its spine.
    for s in (-1, 1):
        ribs(k, o, (0, -15.0, s * 3.55), (0, -4.0, s * 3.55), 0.68, 6)
        for y in (-15.4, -10.0, -4.6):
            block(k, "Primary", -1.25, 1.25, y - 0.45, y + 0.45, s * 1.6, s * 3.3, 0.2)
            block(k, "Secondary", -0.9, 0.9, y - 0.55, y + 0.55, s * 2.95, s * 3.4)
        for y0, y1 in ((-15.7, -11.9), (-9.7, -4.5)):
            for x in (-1, 1):
                bar(k, "Primary", [(y, x * 2.15, s * 3.7, w, 0.55) for y, w in ((y0, 0.8), (y0 + 0.5, 1.1), (y1 - 0.5, 1.1), (y1, 0.8))])
                block(k, "Secondary", x * 1.45, x * 2.85, y0 + 0.45, y1 - 0.45, s * 4.15, s * 4.45)
                for y in (y0 + 0.75, y1 - 0.75):
                    block(k, "Gold", x * 0.98, x * 3.32, y - 0.2, y + 0.2, s * 3.4, s * 4.36)
                    bolt(o, (x * 2.15, y, s * 4.36), (0, 0, s), 0.2)
                block(k, "Glow", x * 1.95, x * 2.35, (y0 + y1) / 2 - 0.8, (y0 + y1) / 2 + 0.8, s * 4.3, s * 4.62)


def side_blade(k, o, x):
    """The red war blade: one long curved edge on three brackets."""
    st = [(-13.5, 2.7, 2.8), (-10.5, 2.3, 3.6), (-5.0, 2.3, 3.8), (0.0, 2.55, 3.75), (6.0, 2.35, 3.5), (11.0, 2.05, 3.0), (15.5, 2.2, 2.3)]
    ins = [3.6, 3.85, 3.8, 3.7, 2.95, 2.45, 1.95]
    rings = []
    for (y, lo, hi), xx in zip(st, ins):
        zm = lo + (hi - lo) * 0.4
        rings.append([(x * (xx - 0.25), y, lo), (x * (xx + 0.25), y, lo), (x * (xx + 0.55), y, zm), (x * (xx + 0.2), y, hi), (x * (xx - 0.25), y, hi)])
    k.loft("Red", FLAT, rings)
    pipe(k, "Gold", [(x * (xx + 0.05), y, hi + 0.04) for (y, lo, hi), xx in zip(st, ins)], 0.2, 5, 1)
    pipe(k, "Gold", [(x * (xx + 0.12), y, lo - 0.02) for (y, lo, hi), xx in zip(st, ins)], 0.17, 4, 1)
    # Its back barbs: two hooks under the blade that point to the rear.
    for y, z, xx in ((-8.0, 2.4, 3.85), (3.0, 2.5, 3.45)):
        plate(k, "Red", [(y, z), (y + 2.2, z + 0.1), (y - 0.9, z - 1.0)], x * (xx - 0.2), x * (xx + 0.25), 0.1)
    # Studded straps across the blade, and the arms that hold it to the machine.
    for y, z, half, xx, root in ((-10.0, 2.95, 0.72, 3.82, (2.4, 2.4)), (-5.0, 3.05, 0.82, 3.77, (2.2, 2.6)), (5.0, 2.94, 0.66, 3.1, (1.6, 2.6)), (11.5, 2.52, 0.55, 2.4, (1.4, 2.2))):
        block(k, "Primary", x * (xx + 0.3), x * (xx + 0.82), y - 0.42, y + 0.42, z - half, z + half, 0.1)
        for d in (-half * 0.5, half * 0.5):
            bolt(o, (x * (xx + 0.82), y, z + d), (x, 0, 0), 0.17, "Gold")
        block(k, "Hardware", x * root[0], x * (xx + 0.1), y - 0.35, y + 0.35, root[1] - 0.35, root[1] + 0.35)
    def on_face(y, f, out):
        """A point on the upper face of the blade: f goes from its ridge (0) to its top edge (1)."""
        for (a, ia), (b_, ib) in zip(zip(st, ins), zip(st[1:], ins[1:])):
            if y <= b_[0]:
                t = (y - a[0]) / (b_[0] - a[0])
                lo, hi, xx = (a[1] + (b_[1] - a[1]) * t, a[2] + (b_[2] - a[2]) * t, ia + (ib - ia) * t)
                zm = lo + (hi - lo) * 0.4
                return (x * (xx + 0.55 - 0.35 * f + out), y, zm + (hi - zm) * f)

    for y0 in (-8.0, -2.4, 7.0):
        for i in range(3):
            y = y0 + i * 0.6
            o.loft("Hardware", FLAT, [[on_face(y + v, f, h) for v, h in ((0, -0.05), (0.24, -0.05), (0.24, 0.09), (0, 0.09))] for v, f, y in ((0, 0.1, y), (0.3, 0.68, y))])


def tail(k, o):
    """The back of the breech and the raised tail."""
    bar(k, "Primary", [(y, 0, 0, w, h) for y, w, h in ((-21.6, 2.4, 1.7), (-20.8, 3.3, 2.25), (-18.0, 3.45, 2.4), (-16.6, 2.9, 2.3))])
    drum(k, "Hardware", (0, -22.6, 0), (0, -21.3, 0), 2.35, 12)
    drum(k, "Gold", (0, -23.1, 0), (0, -22.4, 0), 1.9, 12)
    drum(k, "Hardware", (0, -23.6, 0), (0, -23.0, 0), 1.45, 12)
    drum(k, "Glow", (0, -23.8, 0), (0, -23.5, 0), 0.85, 10, 0.05)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        rod(k, "Detail", (math.cos(a) * 2.1, -23.0, math.sin(a) * 2.1), (math.cos(a) * 2.1, -21.4, math.sin(a) * 2.1), 0.26, 5)
        bolt(o, (math.cos(a) * 1.15, -23.6, math.sin(a) * 1.15), (0, -1, 0), 0.16)
    for x in (-1, 1):
        plate(k, "Secondary", [(-20.9, -1.6), (-17.9, -1.8), (-17.0, -0.8), (-17.0, 0.8), (-17.9, 1.8), (-20.9, 1.6)], x * 3.3, x * 3.8)
        for i in range(3):
            y = -20.4 + i * 1.05
            block(k, "Glow", x * 3.68, x * 3.92, y, y + 0.42, -1.3, 1.3)
        for y in (-20.6, -17.8):
            for z in (-1.3, 1.3):
                bolt(o, (x * 3.8, y, z), (x, 0, 0), 0.24, "Gold")
    for s in (-1, 1):
        block(k, "Gold", -2.3, 2.3, -17.5, -16.9, s * 1.8, s * 2.55)
    bar(k, "Primary", [(y, 0, z, w, h) for y, z, w, h in ((-21.0, -2.9, 1.6, 0.9), (-20.2, -3.1, 2.4, 1.3), (-17.2, -3.1, 2.4, 1.3), (-16.4, -2.7, 1.7, 0.8))])
    block(k, "Secondary", -1.3, 1.3, -20.0, -17.4, -4.65, -4.2, 0.3)
    for y in (-19.5, -18.7, -17.9):
        block(k, "Hardware", -1.0, 1.0, y - 0.18, y + 0.18, -4.82, -4.5, 0.05)
    for x in (-1, 1):
        block(k, "Gold", x * 1.9, x * 2.55, -19.9, -17.5, -3.35, -2.85, 0.1)
        for y in (-19.4, -18.0):
            bolt(o, (x * 2.55, y, -3.1), (x, 0, 0), 0.22)
    # The tail: a neck that climbs off the back, and overlapping iron plates that end in a red point high up.
    way = [(-13.0, 2.7), (-16.8, 3.2), (-20.3, 4.1), (-23.95, 4.95)]
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(way, way[1:])):
        w = (1.8, 1.55, 1.2)[i]
        last = i == 2
        bar(k, "Red" if last else "Primary", [(y1 - (0 if last else 0.3), 0, z1 - (0.0 if last else 0.25), 0.1 if last else w * 0.8, 0.1 if last else 0.6), (y1 + 1.0, 0, z1 - 0.5, w * 0.95, 0.8), (y0, 0, z0 - 0.2, w, 0.55)])
        block(k, "Gold", -w - 0.14, w + 0.14, y0 - 0.6, y0 - 0.1, z0 - 0.8, z0 + 0.48)
        # A red edge along each side of the plate, with a brass lip under it.
        for x in (-1, 1):
            plate(k, "Red", [(y1 + 0.2, z1 - 0.9), (y0 - 0.7, z0 - 0.6), (y0 - 0.7, z0 + 0.1), (y1 + 1.0, z1 + 0.1)], x * (w * 0.85), x * (w + 0.24), 0.1)
            rod(k, "Gold", (x * (w + 0.15), y1 + 0.3, z1 - 0.95), (x * (w + 0.15), y0 - 0.7, z0 - 0.65), 0.18, 4)
            bolt(o, (x * (w + 0.24), y0 - 1.6, (z0 + z1) / 2 - 0.25), (x, 0, 0), 0.2, "Gold")
        # A swept fin on its back.
        if not last:
            plate(k, "Red", [(y0 - 0.5, z0 + 0.1), (y1 + 0.6, z1), (y1 - 0.9, z1 + 0.95), (y1 + 0.9, z1 + 0.7)], -0.24, 0.24, 0.08)
    for y, z in ((-18.0, 2.9), (-21.0, 3.6)):
        for x in (-0.8, 0.8):
            rod(k, "Hardware", (x, y + 0.6, 2.2), (x, y, z), 0.34, 6)
            drum(k, "Detail", (x - 0.3, y, z - 0.25), (x + 0.3, y, z - 0.25), 0.45, 8, 0.1)
    for x in (-1, 1):
        hose(k, o, [(x * 2.4, -19.6, 2.1), (x * 2.7, -17.4, 2.9), (x * 2.3, -15.4, 2.9), (x * 1.3, -14.4, 2.4)], 0.24)
    # A short spur under the tail.
    bar(k, "Primary", [(-23.6, 0, -4.55, 0.1, 0.1), (-21.4, 0, -3.8, 0.7, 0.5), (-20.0, 0, -3.3, 0.9, 0.45)])


def build():
    b, k, o = made("WarlordRailgun")
    for s in (1, -1):
        rail(k, o, s)
    for y in (8.1, 14.3, 19.7):
        clamp(k, o, y)
    yoke(k, o)
    cells(k, o)
    for x in (-1, 1):
        side_blade(k, o, x)
    tail(k, o)
    studs(b.main, [(-1.0 + 0.4 * i, -1.6, -4.42) for i in range(6)], (0, 0, -1))
    return b
