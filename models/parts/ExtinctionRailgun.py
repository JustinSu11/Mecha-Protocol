"""Last Light: a bone and stone railgun whose upper rail arches like an animal's spine, with black fangs closing on the muzzle.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#cbb98e",  # old bone
    "Secondary": "#554c44",  # dark stone
    "Accent": "#a8792c",  # worn bronze
    "Hardware": "#17181c",
    "Detail": "#8d929b",
}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")}
GLOW = "#ff7a30"
PLAIN = 9000
V = Vector
A = 0.8  # half the air gap between the rails


# ---------------------------------------------------------------- shapes that all three railguns are drawn with
# k is the node the far model keeps as it is, o the ornaments that only show close up.


def block(k, ch, x0, x1, y0, y1, z0, z1, c=0.0):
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
    long = (V(b) - V(a)).length
    t = min(c / long, 0.3)
    spun(k, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def bolt(o, at, way, r=0.2, ch="Detail"):
    at, way = V(at), V(way).normalized()
    spun(o, ch, at - way * 0.06, at + way * r * 1.25, [(0, r * 1.25), (0.55, r * 1.1), (1, r * 0.72)], 6)


def hose(k, o, pts, r, ch="Hardware", every=2.95, band="Accent"):
    path = pipe(k, ch, pts, r, 4, 2)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        spun(k, band, e - d * 0.15, e + d * 0.7, [(0, r * 1.75), (1, r * 1.6)], 6)
    gone = 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.4:
            gone = 0
            d = (b - a).normalized()
            spun(k, "Detail", b - d * 0.28, b + d * 0.28, [(0, r * 1.55), (1, r * 1.55)], 6)
    for i in range(2, len(path) - 2, 2):
        d = (path[i + 1] - path[i - 1]).normalized()
        spun(o, "Detail", path[i] - d * 0.1, path[i] + d * 0.1, [(0, r * 1.2), (1, r * 1.2)], 8)


def spring(k, o, a, b, r, n, ch="Detail", core="Hardware"):
    a, b = V(a), V(b)
    d = b - a
    rod(k, core, a, b, r * 0.62, 6)
    prof, step = [(0.03, r * 0.6)], 0.94 / n
    for i in range(n):
        t = 0.03 + step * i
        prof += [(t + step * 0.2, r), (t + step * 0.55, r), (t + step * 0.75, r * 0.6)]
    spun(k, ch, a, b, prof + [(0.97, r * 0.6)], 6)
    for e in (a, b - d.normalized() * 0.55):
        drum(k, "Hardware", e, e + d.normalized() * 0.55, r * 1.2, 8, 0.12)


def conductor(k, o, s, y0, y1, shoe="Accent", light=True, a=A, lift=lambda y: 0.0, far=None):
    """The inner face of a rail: a black conductor bar with shoes toward the gap, and a line of light above it. `lift` bends it."""
    ys = [y0] + [y for y in (-1.0, 2.0, 5.0, 8.0, 11.0, 14.0, 17.0) if y0 + 1 < y < y1 - 3.5] + [y1 - 3.0, y1]
    bar(k, "Hardware", [(y, 0, s * (a + lift(y) + (0.4 if y == y1 else 0.42)), 0.45 if y == y1 else 1.02, 0.3 if y == y1 else 0.42) for y in ys])
    y = y0 + 6.6
    i = 0
    while y < y1 - 2.6:
        # With a `far` node, every third rung goes into it, so the far model keeps a ladder on the rail.
        node, w, l = (far, 0.7, 0.65) if far and i % 3 == 0 else (o, 0.5, 0.45)
        block(node, "Detail", -w, w, y, y + l, s * (a + lift(y) - 0.1), s * (a + lift(y) + 0.2))
        y += 1.15
        i += 1
    y = y0 + 6.9
    while y < y1 - 3.4:
        z = a + lift(y + 0.45)
        for x in (-1, 1):
            block(k, shoe, x * 0.86, x * 1.28, y, y + 0.9, s * (z + 0.14), s * (z + 0.72))
            bolt(o, (x * 1.28, y + 0.45, s * (z + 0.43)), (x, 0, 0), 0.15)
        y += 3.6
    if light:
        bar(k, "Glow", [(y, 0, s * (a + lift(y) + 0.92), 0.82, 0.16) for y in [y0 + 4.0] + [v for v in ys if y0 + 5 < v < y1 - 4] + [y1 - 3.2]], [(-1, -1), (1, -1), (1, 1), (-1, 1)])


def bearing(k, o, s, inner, rim="Secondary", cap="Accent"):
    """The round black bearing on a flank: it reaches the edge of the block."""
    P = lambda x: (s * x, 0, 0)
    drum(k, "Hardware", P(inner), P(3.9), 1.45, 10)
    drum(k, rim, P(3.7), P(4.3), 1.95, 14, 0.2)
    drum(k, "Hardware", P(4.1), P(4.74), 1.65, 14, 0.2)
    drum(k, cap, P(4.62), P(4.9), 0.9, 10, 0.12)
    spun(k, "Detail", P(4.82), P(5.0), [(0, 0.5), (1, 0.36)], 6)
    for i in range(8):
        t = TAU * i / 8 + 0.2
        bolt(o, (s * 4.72, math.cos(t) * 1.27, math.sin(t) * 1.27), (s, 0, 0), 0.18)
        bolt(o, (s * 4.3, math.cos(t + 0.39) * 1.79, math.sin(t + 0.39) * 1.79), (s, 0, 0), 0.11, "Accent")


def hub(k, o, shell_ch="Primary", side_ch="Secondary", trim="Accent", a=A, split=None):
    """The frame that holds both bearings. The air gap runs through it: an upper and a lower half that only the axle joins."""
    for s in (-1, 1):
        block(k, "Hardware", -1.9, 1.9, -4.9, 2.0, s * a, s * 3.0, 0.3)
        shell = ((-4.7, 2.95, 1.9), (-3.8, 3.1, 2.3), (0.8, 3.1, 2.3), (2.5, 2.75, 1.6))
        parts = [shell]
        if split is not None and s < 0:
            parts = [shell[:2] + ((split - 0.25, 3.1, 2.3),), ((split + 0.25, 3.1, 2.3),) + shell[2:]]
        for part in parts:
            bar(k, shell_ch, [(y, 0, s * z, w, 0.45) for y, z, w in part])
        block(k, trim, -2.42, 2.42, -0.2, 0.3, s * 2.8, s * 3.45)
        for x in (-1.2, 1.2):
            for y in (-3.0, 1.0):
                bolt(o, (x, y, s * 3.55), (0, 0, s), 0.2)
        for x in (-1, 1):
            plate(k, side_ch, [(-4.5, s * (a + 0.15)), (-2.3, s * (a + 0.15)), (-1.5, s * 1.3), (1.5, s * 1.3), (2.2, s * (a + 0.2)), (2.4, s * 2.2), (1.3, s * 2.95), (-3.6, s * 2.95), (-4.5, s * 2.2)], x * 1.8, x * 2.55)
            block(k, trim, x * 2.4, x * 2.85, -3.9, -2.4, s * (a + 0.45), s * (a + 1.35), 0.1)
            for y, z in ((-3.9, 2.45), (1.3, 2.3), (-1.0, 2.5)):
                bolt(o, (x * 2.55, y, s * z), (x, 0, 0), 0.2)
    for x in (-1, 1):
        bearing(k, o, x, 1.8, side_ch if side_ch != "Hardware" else "Detail", trim)
    drum(k, "Detail", (-2.0, 0, 0), (2.0, 0, 0), 0.62, 10, 0.1)


def cell(k, o, x, z, y0, y1, case="Secondary", band="Accent", r=1.3, sides=9):
    """A capacitor cell: a ribbed can with a window of light, end caps with bolts and a terminal."""
    c = lambda y: (x, y, z)
    drum(k, case, c(y0 + 0.7), c(y1 - 0.7), r, sides)
    mid = (y0 + y1) / 2
    drum(k, "Glow", c(mid - 0.75), c(mid + 0.75), r + 0.06, sides, 0.05)
    out = V((x, 0, z)).normalized()
    u = V((-out.z, 0, out.x))
    for t in (-0.55, 0.55):
        d = (out + u * t).normalized() * (r + 0.1)
        rod(k, "Hardware", V(c(mid - 1.0)) + d, V(c(mid + 1.0)) + d, 0.2, 4)
    for y in (mid - 1.35, mid + 1.35):
        drum(k, band, c(y - 0.35), c(y + 0.35), r + 0.22, sides, 0.12)
    for ya, yb in ((y0, y0 + 0.9), (y1 - 0.9, y1)):
        drum(k, "Hardware", c(ya), c(yb), r + 0.14, 7, 0.25)
    for y in (y0 + 1.5, mid - 2.3, mid + 2.3, y1 - 1.5):
        drum(o, "Detail", c(y - 0.1), c(y + 0.1), r + 0.1, 20, 0.04)
    for i in range(8):
        t = TAU * i / 8
        for y in (mid - 1.35, mid + 1.35):
            w = V((math.cos(t), 0, math.sin(t)))
            bolt(o, V(c(y)) + w * (r + 0.2), w, 0.13)


def fang(k, ch, pts, radii, sides=6):
    """A curved tooth with few rings: it thins from its root to its point through these radii."""

    def r(t):
        x = t * (len(radii) - 1)
        i = min(int(x), len(radii) - 2)
        return radii[i] + (radii[i + 1] - radii[i]) * (x - i)

    pipe(k, ch, [V(q) for q in pts], r, sides, 2)


def studs(q, spots, way, r=0.2):
    for at, ch in zip(spots, ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Glow")):
        bolt(q, at, way, r, ch)


def made(name, paints, shine=None):
    b = Remake(name, (10, 48, 10), paints, MESHES)
    b.shine = shine or dict(Primary=(0.05, 0.6), Secondary=(0.25, 0.6), Accent=(0.85, 0.35), Hardware=(0.5, 0.4), Detail=(0.85, 0.35))
    return b, b.node("keep", soft=0), b.node("trim", ornament=True)


# ---------------------------------------------------------------- Last Light

# The line of the animal's back over the upper rail, and of its belly under the lower one.
SPINE = [(-21.0, 2.6), (-15.0, 3.8), (-9.0, 3.9), (-3.0, 3.15), (1.0, 3.7), (7.5, 4.98), (11.5, 4.75), (15.0, 3.6), (18.5, 2.4), (22.0, 1.8)]


def hump(y):
    """How far the upper rail itself bends up: the gap opens wider under the back."""
    return 0.6 * math.sin(math.pi * (y - 1.0) / 19.0) ** 2 if 1.0 < y < 20.0 else 0.0


def back(y):
    for (y0, z0), (y1, z1) in zip(SPINE, SPINE[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * max(0, (y - y0) / (y1 - y0))
    return SPINE[-1][1]


def vertebra(k, o, y0, y1, w, spike=True):
    """One bone of the back: a saddle that floats over the rail, a flange down each side, a dark ridge and a thorn that leans back."""
    z0, z1 = back(y0), back(y1)
    k.loft("Primary", FLAT, [[(x, y, z + dz) for x, dz in ((-ww, -0.7), (-ww * 0.95, -0.22), (-ww * 0.45, 0.12), (ww * 0.45, 0.12), (ww * 0.95, -0.22), (ww, -0.7), (ww * 0.55, -0.55), (-ww * 0.55, -0.55))]
                             for y, z, ww in ((y0, z0 - 0.1, w * 0.72), (y0 + 0.7, back(y0 + 0.7), w), (y1, z1 - 0.28, w * 0.86))])
    ym = (y0 + y1) / 2
    zm = back(ym)
    for x in (-1, 1):
        plate(k, "Primary", [(y0 + 0.5, zm - 0.4), (y1 - 0.4, z1 - 0.6), (ym + 0.4, zm - 1.25), (ym - 0.6, zm - 1.15)], x * (w - 0.34), x * (w + 0.14), 0.12)
        bolt(o, (x * (w + 0.14), ym - 0.1, zm - 0.95), (x, 0, 0), 0.24, "Accent")
        plate(k, "Secondary", [(y0 + 0.9, zm - 0.45), (ym + 0.6, zm - 0.55), (ym, zm - 0.85)], x * (w + 0.04), x * (w + 0.32), 0.06)
    bar(k, "Secondary", [(y, 0, back(y) + 0.14, ww, 0.2) for y, ww in ((y0 + 0.5, 0.28), (y0 + 1.1, 0.46), (y1 - 0.6, 0.3))])
    if spike:
        top = min(4.98, zm + 1.2)
        plate(k, "Hardware", [(ym - 0.3, zm + 0.15), (ym + 0.9, zm + 0.15), (y0 - 0.1, top)], -0.22, 0.22, 0.08)
    for x in (-0.62, 0.62):
        bolt(o, (x * w, y1 - 0.8, back(y1 - 0.8) + 0.08), (0, 0, 1), 0.17, "Detail")


def upper(k, o):
    conductor(k, o, 1, -4.9, 23.2, lift=hump, far=k)
    # The beam of the rail stays straight. The back arches over it on bronze ribs.
    bar(k, "Secondary", [(y, 0, z + hump(y), w, h) for y, z, w, h in [(-4.6, 1.95, 0.9, 0.36)] + [(v, 1.95, 0.88, 0.35) for v in (1.0, 4.5, 8.0, 10.5, 13.0, 16.0)] + [(19.0, 1.9, 0.85, 0.34), (22.4, 1.5, 0.4, 0.22)]])
    for y in (-0.4, 4.4, 9.2, 14.0):
        top, low = back(y + 0.8) - 0.55, 2.1 + hump(y)
        for x in (-1, 1):
            pipe(k, "Accent", [(x * 0.7, y - 0.2, low), (x * 1.5, y + 0.4, (low + top) / 2 + 0.15), (x * 0.8, y + 0.8, top)], 0.3, 5, 2)
            drum(k, "Hardware", (x * 0.55, y - 0.2, low + 0.05), (x * 1.15, y - 0.2, low + 0.05), 0.48, 6, 0.1)
    for x in (-1, 1):
        pipe(k, "Glow", [(x * 0.42, -1.0, 2.6), (x * 0.42, 5.0, 3.4), (x * 0.42, 9.0, 3.5), (x * 0.42, 13.0, 3.0), (x * 0.42, 17.0, 2.2)], 0.2, 4, 1)
    for y0, y1, w in ((-2.4, 2.2, 1.9), (2.5, 7.0, 1.85), (7.3, 11.6, 1.75), (11.9, 15.9, 1.6), (16.2, 19.4, 1.4)):
        vertebra(k, o, y0, y1, w)


def lower(k, o):
    conductor(k, o, -1, -4.9, 23.2, far=k)
    bar(k, "Secondary", [(y, 0, z, w, h) for y, z, w, h in ((-4.6, -2.15, 1.15, 0.45), (13.0, -2.05, 1.05, 0.42), (19.0, -1.95, 0.9, 0.34), (22.4, -1.55, 0.45, 0.22))])
    for y0, y1, d, w in ((2.6, 7.6, 2.9, 1.5), (8.2, 13.0, 2.75, 1.38), (13.6, 17.6, 2.55, 1.25)):
        bar(k, "Secondary", [(y, 0, -z, ww, 0.3) for y, z, ww in ((y0, d - 0.4, w * 0.6), (y0 + 0.8, d, w), (y1, d - 0.35, w * 0.8))])
        bar(k, "Primary", [(y, 0, -z, ww, 0.24) for y, z, ww in ((y0 + 0.6, d + 0.25, 0.5), (y0 + 1.3, d + 0.42, w * 0.7), (y1 - 0.5, d + 0.08, 0.45))])
        for x in (-1, 1):
            plate(k, "Primary", [(y0 + 0.3, -(d - 0.55)), (y0 + 1.3, -1.75), (y1 - 1.6, -1.75), (y1 - 0.2, -(d - 0.7)), (y1 - 1.0, -(d - 0.1)), (y0 + 0.9, -(d + 0.05))], x * (w * 0.82), x * (w + 0.3))
            block(k, "Accent", x * (w + 0.12), x * (w + 0.45), y0 + 1.5, y1 - 1.7, -1.9, -2.3, 0.08)
            for y in (y0 + 1.1, y1 - 1.2):
                bolt(o, (x * (w + 0.3), y, -(d - 0.55)), (x, 0, 0), 0.22, "Accent")
        # A tooth of the belly that hangs back.
        plate(k, "Hardware", [(y1 - 1.7, -(d + 0.1)), (y1 - 0.5, -d + 0.1), (y1 - 2.3, -(d + 0.95))], -0.2, 0.2, 0.06)
    # Dark links that fill the joints between the bones of the belly, so no pale sliver shows through them.
    for y in (7.9, 13.3, 18.1):
        block(k, "Hardware", -0.95, 0.95, y - 0.55, y + 0.55, -1.7, -2.45)


def clamp(k, o, y, top, bot):
    for x in (-1, 1):
        block(k, "Hardware", x * 1.28, x * 1.9, y - 0.42, y + 0.42, -bot, top, 0.14)
        block(k, "Accent", x * 1.7, x * 2.2, y - 0.55, y + 0.55, -1.2, 1.2, 0.16)
        for z in (-0.65, 0.65):
            bolt(o, (x * 2.2, y, z), (x, 0, 0), 0.22)
        for z in (top - 0.45, -bot + 0.45):
            bolt(o, (x * 1.9, y, z), (x, 0, 0), 0.3)
    for z in (top, -bot):
        block(k, "Hardware", -1.9, 1.9, y - 0.46, y + 0.46, z - 0.3, z + 0.3)


def muzzle(k, o):
    """Black fangs that close in on the muzzle from above, below and both sides, out of a collar on each rail."""
    for s in (1, -1):
        bar(k, "Accent", [(y, 0, s * 1.95, w, h) for y, w, h in ((18.6, 1.3, 0.7), (19.1, 1.55, 0.9), (20.0, 1.55, 0.9), (20.5, 1.2, 0.65))])
        for x in (-1.0, 1.0):
            bolt(o, (x, 19.55, s * 2.85), (0, 0, s), 0.2)
        fang(k, "Hardware", [(0, 18.9, s * 2.6), (0, 21.3, s * 3.55), (0, 23.2, s * 2.75), (0, 23.9, s * 0.65)], [0.95, 0.8, 0.5, 0.05])
        for x in (-1, 1):
            fang(k, "Hardware", [(x * 1.35, 19.9, s * 1.95), (x * 2.3, 21.6, s * 1.75), (x * 0.9, 23.85, s * 0.9)], [0.45, 0.32, 0.04], 5)
            fang(k, "Primary", [(x * 1.3, 17.4, s * 1.5), (x * 2.1, 18.7, s * 1.3), (x * 1.9, 20.2, s * 0.65)], [0.4, 0.28, 0.04], 4)


def belly(k, o):
    """The bone plate under the hub, broken up like the plates of the back: a brown strip, one split across and raised edges."""
    for y0, y1 in ((-4.2, -2.1), (-1.15, 1.8)):
        bar(k, "Secondary", [(y, 0, -3.6, w, 0.18) for y, w in ((y0, 0.42), (y0 + 0.5, 0.72), (y1, 0.5))])
        for x in (-1, 1):
            block(k, "Primary", x * 1.62, x * 2.18, y0 - 0.1, y1 - 0.45, -3.35, -3.82, 0.18)
            bolt(o, (x * 1.9, (y0 + y1) / 2 - 0.2, -3.82), (0, 0, -1), 0.18, "Accent")


def breech(k, o):
    # The hot heart, half covered by the cells, the ribs and the plates around it.
    bar(k, "Glow", [(y, 0, 0, r, r) for y, r in ((-18.0, 1.2), (-16.0, 2.0), (-7.0, 2.0), (-4.8, 1.3))])
    for x in (-1, 1):
        for s in (-1, 1):
            cell(k, o, x * 2.3, s * 1.95, -16.6, -4.9, sides=8)
    for y in (-16.9, -11.4, -5.6):
        # A rib cage of bronze around the cells.
        way = [(2.0, 3.75), (3.5, 2.95), (4.0, 1.0), (4.0, -1.0), (3.5, -2.95), (2.0, -3.75)]
        for x in (-1, 1):
            pipe(k, "Accent", [(x * u, y, w) for u, w in way], 0.36, 4, 1)
            drum(k, "Hardware", (x * 3.7, y, 0), (x * 4.4, y, 0), 0.6, 8, 0.12)
            bolt(o, (x * 4.4, y, 0), (x, 0, 0), 0.24)
        for s in (-1, 1):
            block(k, "Hardware", -2.2, 2.2, y - 0.3, y + 0.3, s * 3.45, s * 3.95)
    for x in (-1, 1):
        # Bone plates that float off each flank, with stone leaves over them.
        for y0, y1 in ((-16.2, -12.0), (-10.8, -6.2)):
            plate(k, "Primary", [(y0, 0.35), (y0 + 0.8, -0.95), (y1 - 0.9, -0.8), (y1, 0.0), (y1 - 0.6, 1.0), (y0 + 1.0, 1.15)], x * 4.05, x * 4.62)
            plate(k, "Secondary", [(y0 + 0.9, 0.2), (y1 - 1.2, -0.45), (y1 - 0.6, 0.25), (y0 + 1.6, 0.65)], x * 4.55, x * 4.86, 0.08)
            for y, z in ((y0 + 0.75, 0.15), (y1 - 0.8, 0.55)):
                bolt(o, (x * 4.62, y, z), (x, 0, 0), 0.22, "Accent")
        hose(k, o, [(x * 2.9, -16.4, -0.3), (x * 3.7, -13.8, -1.7), (x * 3.7, -8.0, -1.8), (x * 2.5, -4.6, -1.5)], 0.28)
    # The belly: stone plates with a recoil spring behind them.
    spring(k, o, (0, -15.6, -3.5), (0, -5.0, -3.5), 0.62, 5)
    for y0, y1 in ((-16.6, -12.4), (-11.0, -5.6)):
        for x in (-1, 1):
            bar(k, "Secondary", [(y, x * 2.05, -z, w, 0.45) for y, z, w in ((y0, 3.75, 0.7), (y0 + 0.8, 4.0, 1.1), (y1, 3.7, 0.85))])
            block(k, "Primary", x * 1.5, x * 2.6, y0 + 1.0, y1 - 1.0, -4.3, -4.72)
            for y in (y0 + 0.6, y1 - 0.6):
                block(k, "Accent", x * 0.9, x * 3.15, y - 0.2, y + 0.2, -3.6, -4.55)
                bolt(o, (x * 2.05, y, -4.55), (0, 0, -1), 0.2)
    # The back of the animal starts over the breech.
    for y0, y1, w in ((-20.2, -15.4, 2.0), (-15.0, -9.0, 2.5), (-8.6, -2.7, 2.3)):
        vertebra(k, o, y0, y1, w)
        for x in (-1, 1):
            rod(k, "Detail", (x * 1.3, (y0 + y1) / 2, 2.8), (x * 1.3, (y0 + y1) / 2, back((y0 + y1) / 2) - 0.5), 0.34, 6)
            plate(k, "Secondary", [(y0 + 0.6, back(y0) - 1.0), (y1 - 0.5, back(y1) - 1.2), (y1 - 1.4, back(y1) - 2.0), (y0 + 1.2, back(y0) - 1.7)], x * (w * 0.7), x * (w * 0.7 + 0.5), 0.1)


def tail(k, o):
    bar(k, "Secondary", [(y, 0, 0, w, h) for y, w, h in ((-20.2, 2.0, 1.9), (-19.4, 3.0, 2.6), (-17.6, 3.1, 2.75), (-16.4, 2.4, 2.3))])
    drum(k, "Hardware", (0, -21.3, 0), (0, -20.0, 0), 2.1, 12)
    drum(k, "Accent", (0, -21.8, 0), (0, -21.1, 0), 1.7, 12)
    drum(k, "Glow", (0, -22.15, 0), (0, -21.7, 0), 0.9, 10, 0.05)
    for i in range(6):
        t = TAU * i / 6
        u, w = math.cos(t), math.sin(t)
        fang(k, "Hardware", [(u * 1.5, -20.9, w * 1.5), (u * 1.65, -22.3, w * 1.65), (u * 0.75, -23.4, w * 0.75)], [0.42, 0.3, 0.05], 4)
    for x in (-1, 1):
        plate(k, "Primary", [(-20.0, -1.5), (-17.4, -1.9), (-16.8, -0.6), (-17.3, 1.4), (-19.6, 1.7), (-20.5, 0.2)], x * 2.95, x * 3.55)
        for i in range(3):
            block(k, "Hardware", x * 3.45, x * 3.75, -19.5 + i * 0.75, -19.1 + i * 0.75, -0.95, 0.95)
        for y, z in ((-17.7, -1.2), (-17.9, 0.9)):
            bolt(o, (x * 3.55, y, z), (x, 0, 0), 0.24, "Accent")
    # The tail itself: bone joints that curl up off the back and end in a black sting.
    pts = [(-18.0, 2.3), (-20.2, 2.55), (-21.9, 3.0), (-23.0, 3.7)]
    for (y0, z0), (y1, z1), w in zip(pts, pts[1:], (1.35, 1.05, 0.78)):
        bar(k, "Primary", [(y1 + 0.2, 0, z1, w * 0.55, w * 0.45), ((y0 + y1) / 2, 0, (z0 + z1) / 2 + 0.1, w, w * 0.75), (y0, 0, z0, w * 0.8, w * 0.6)])
        drum(k, "Hardware", (-w * 0.9, y1 + 0.2, z1), (w * 0.9, y1 + 0.2, z1), w * 0.42, 8, 0.1)
    fang(k, "Hardware", [(0, -22.8, 3.6), (0, -23.7, 4.3), (0, -23.3, 4.95)], [0.5, 0.3, 0.04], 6)
    # A keel under the tail.
    bar(k, "Primary", [(y, 0, z, w, h) for y, z, w, h in ((-23.2, -3.9, 0.12, 0.12), (-20.6, -3.45, 1.1, 0.55), (-17.0, -3.2, 1.7, 0.65), (-16.0, -3.0, 1.2, 0.45))])
    for y in (-19.6, -17.8):
        block(k, "Accent", -1.75, 1.75, y - 0.25, y + 0.25, -2.4, -3.5, 0.1)


def build():
    b, k, o = made("ExtinctionRailgun", PAINTS)
    upper(k, o)
    lower(k, o)
    for y, top, bot in ((6.6, 2.35 + hump(6.6), 2.55), (11.8, 2.35 + hump(11.8), 2.45), (17.2, 2.2 + hump(17.2), 2.3)):
        clamp(k, o, y, top, bot)
    hub(k, o, split=-1.6)
    belly(k, o)
    breech(k, o)
    tail(k, o)
    muzzle(k, o)
    # The far model needs one piece of each color in the main mesh: specks on the hub, too small to see.
    studs(b.main, [(0.95 + 0.11 * i, -0.8, -3.55) for i in range(6)], (0, 0, -1), 0.05)
    return b
