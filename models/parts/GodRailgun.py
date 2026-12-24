"""Judgment Bolt: two long rails under marble plates that float down in steps, and two pairs of golden wings swept back from the hub.

References from the sheet: the long rifle of Armored Core VI (https://store.steampowered.com/app/1888160/), the long gun of War
Thunder (https://store.steampowered.com/app/236390/) and the recoil springs of HMCS Haida (photo by Robert Linsdell, CC BY)."""

from kit.remake import *  # noqa: F403

GRADE = "God"
MUZZLE = (0, 23.4, 0)
PAINTS = {
    "Primary": "#f2eee2",
    "Secondary": "#a9a290",
    "Accent": "#d59a1e",
    "Gold": "#f4bd38",
    "Hardware": "#181b23",
    "Detail": "#aab2bf",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#3aa8ff"
PLAIN = 10700


def V(*a):
    return Vector(a)


def on_side(x, y, z, s):
    """A plane on a flank that looks outwards: u along the gun (backward on the left), v up."""
    return frame((x, y, z), (0, s, 0), (0, 0, 1))


def block(q, ch, x0, x1, y0, y1, z0, z1, c=0.1):
    """A closed box with small chamfers on its upright edges."""
    o = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    q.loft(ch, FLAT, [[(x, y, z) for x, y in o] for z in (min(z0, z1), max(z0, z1))])


def brick(q, ch, x0, x1, y0, y1, z0, z1):
    """A small closed box with square edges: it costs less than half of a chamfered one, so it stays whole far away."""
    o = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if (x1 < x0) != (y1 < y0):
        o = o[::-1]
    q.loft(ch, FLAT, [[(x, y, z) for x, y in o] for z in (min(z0, z1), max(z0, z1))])


def band(q, ch, at, r, ri, long, sides=8):
    """A ring with square edges around the line along y through `at`."""
    at = Vector(at)
    rings = [[tuple(at + Vector((math.cos(TAU * i / sides) * rr, y, math.sin(TAU * i / sides) * rr))) for i in range(sides)] for y, rr in ((-long / 2, ri), (-long / 2, r), (long / 2, r), (long / 2, ri))]
    q.loft(ch, FLAT, [*rings, rings[0]], caps=False)


def yz(q, ch, x0, x1, pts, c=0.1):
    """A plate that stands along the gun, from x0 to x1, with this (y, z) outline and cut edges."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if area < 0:
        pts = pts[::-1]
    place = frame((min(x0, x1), 0, 0), (0, 1, 0), (0, 0, 1))
    if c > 0.06:
        q.slab(ch, place, pts, abs(x1 - x0), c)
    else:
        q.loft(ch, place, [[(a, b, d) for a, b in pts] for d in (0, abs(x1 - x0))])


def hexbolt(q, place, r):
    """A cheap hexagon head: the kit's bolt with its washer costs five times as much."""
    q.loft("Detail", place, [[(math.cos(TAU * i / 6 + 0.3) * r * k, math.sin(TAU * i / 6 + 0.3) * r * k, h * r) for i in range(6)] for k, h in ((1.1, -0.1), (1.1, 0.6), (0.6, 0.95))])


def stud(q, x, y, z, s, r=0.2):
    """A bolt on a flank."""
    hexbolt(q, on_side(x, y, z, s), r)


def roof(q, x, y, z, s, r=0.2):
    """A bolt on a face that looks up (s = 1) or down."""
    hexbolt(q, frame((x, y, z), X, (0, s, 0)), r)


def rod(q, ch, a, b, r, sides=6):
    spun(q, ch, a, b, [(0, r), (1, r)], sides)


def bearings(q, small):
    """The round black bearing in the middle of both flanks, out to the edge of the block."""
    for s in (1, -1):

        def out(x):
            return (s * x, 0, 0)

        spun(q, "Gold", out(2.3), out(3.6), [(0, 2.2), (0.75, 2.25), (1, 1.95)], 12)
        spun(q, "Hardware", out(3.0), out(4.65), [(0, 1.85), (0.6, 1.9), (0.7, 1.55), (0.95, 1.55), (1, 1.35)], 12)
        spun(q, "Accent", out(4.55), out(4.85), [(0, 1.0), (0.7, 1.0), (1, 0.82)], 12)
        spun(q, "Detail", out(4.8), out(5.0), [(0, 0.5), (0.6, 0.5), (1, 0.34)], 6)
        for i in range(6):
            a = TAU * i / 6 + 0.3
            stud(small, s * 4.55, math.cos(a) * 1.3, math.sin(a) * 1.3, s, 0.19)


def clamp(q, small, y, wide, top, trim="Primary"):
    """One closed frame around both rails: a post on each flank, a bar over the top and under the bottom, and a jewel."""
    for x in (-1, 1):
        brick(q, "Hardware", x * (wide - 0.05), x * (wide + 0.45), y - 0.42, y + 0.42, -top, top)
        block(q, "Gold", x * (wide + 0.35), x * (wide + 0.65), y - 0.56, y + 0.56, -0.5, 0.5, 0.08)
        spun(q, "Glow", (x * (wide + 0.6), y, 0), (x * (wide + 0.82), y, 0), [(0, 0.34), (1, 0.2)], 6)
        for z in (-top + 0.6, top - 0.6):
            stud(small, x * (wide + 0.45), y, z, x, 0.17)
    for s in (1, -1):
        block(q, "Gold", -wide - 0.55, wide + 0.55, y - 0.52, y + 0.52, s * (top - 0.15), s * (top + 0.3), 0.14)
        block(q, trim, -wide + 0.15, wide - 0.15, y - 0.36, y + 0.36, s * (top + 0.2), s * (top + 0.55), 0.14)


def rail(p, q, small, s):
    """One rail: contact teeth at the gap, a black conductor with light in it, marble armor, and marble plates floating over it."""

    def zz(*pts):
        return [(y, s * z) for y, z in pts]

    # The conductor, deeper at its root and thinner to the tip.
    yz(q, "Hardware", -0.7, 0.7, zz((0.2, 0.85), (22.4, 0.85), (23.3, 1.0), (22.4, 1.55), (13, 1.75), (10, 1.95), (0.2, 2.0)), 0.12)
    for x in (-1, 1):
        yz(q, "Glow", x * 0.66, x * 0.82, zz((2.2, 1.12), (21.8, 1.12), (21.8, 1.38), (2.2, 1.38)), 0.04)
    # Teeth toward the gap.
    y = 2.6
    while y < 22.0:
        brick(p, "Detail", -0.55, 0.55, y, y + 0.55, s * 0.68, s * 0.95)
        y += 1.35
    # Straps across the light.
    for y in (4.4, 10.0, 16.0, 21.4):
        for x in (-1, 1):
            brick(p, "Gold", x * 0.68, x * 1.0, y - 0.28, y + 0.28, s * 0.95, s * 1.75)
            stud(small, x * 1.0, y, s * 1.5, x, 0.13)
    # Marble on the rail itself, in pieces.
    for i, (y0, y1, w, h) in enumerate(((1.0, 6.2, 1.15, 2.5), (7.8, 12.2, 1.05, 2.3), (13.8, 18.2, 0.95, 2.1), (19.8, 22.4, 0.85, 1.95))):
        for x in (-1, 1):
            yz(q, "Primary", x * 0.55, x * w, zz((y0, 1.5), (y1 - 0.5, 1.5), (y1, 1.75), (y1 - 0.7, h), (y0 + 0.4, h), (y0, h - 0.4)), 0.0)
            yz(p, "Gold", x * (w - 0.06), x * (w + 0.16), zz((y0 + 0.5, h - 0.34), (y1 - 1.0, h - 0.34), (y1 - 1.2, h - 0.12), (y0 + 0.7, h - 0.12)), 0.04)
            for y in (y0 + 0.6, y1 - 0.9):
                stud(small, x * w, y, s * 1.75, x, 0.16)
        brick(p, "Secondary", -0.56, 0.56, y0 + 0.3, y1 - 0.8, s * 1.6, s * (h - 0.15))
    # The tip: a marble beak with a gold point and light toward the gap.
    for x in (-1, 1):
        yz(q, "Primary", x * 0.25, x * 0.8, zz((21.8, 1.3), (22.8, 0.9), (23.7, 0.92), (22.6, 1.95), (21.8, 2.05)), 0.0)
    yz(q, "Gold", -0.24, 0.24, zz((22.0, 1.7), (23.0, 1.1), (24.0, 0.85), (22.9, 1.9), (22.0, 2.3)), 0.07)
    # The floating plates, each one a step lower than the one behind it.
    steps = ((1.9, 8.2, 1.65, 3.25, 4.75), (9.0, 14.2, 1.45, 2.95, 4.2), (15.0, 19.6, 1.25, 2.7, 3.65), (20.3, 23.2, 0.95, 2.45, 3.1))
    for i, (y0, y1, w, lo, hi) in enumerate(steps):
        mid = (lo + hi) / 2
        for x in (-1, 1):
            yz(q, "Primary", x * 0.3, x * w, zz((y0, lo), (y1 - 0.9, lo), (y1, mid - 0.1), (y1 - 0.3, mid + 0.15), (y1 - 1.1, hi - 0.25), (y0 + 1.0, hi), (y0 - 0.2, hi - 0.05), (y0 + 0.45, mid)), 0.14)
            yz(q, "Gold", x * (w - 0.08), x * (w + 0.18), zz((y0 + 0.5, lo - 0.08), (y1 - 1.0, lo - 0.08), (y1 - 0.4, lo + 0.35), (y1 - 1.15, lo + 0.25), (y0 + 0.6, lo + 0.25)), 0.0)
            # A bolt of lightning inlaid into each plate.
            L = y1 - y0
            zig = ((y0 + L * 0.16, mid + 0.05), (y0 + L * 0.5, mid + 0.42), (y0 + L * 0.46, mid + 0.16), (y0 + L * 0.8, mid + 0.3), (y0 + L * 0.44, mid - 0.12), (y0 + L * 0.5, mid + 0.1))
            yz(q, "Gold", x * (w - 0.08), x * (w + 0.2), zz(*zig), 0.0)
            for y in (y0 + 0.75, y1 - 1.3):
                stud(small, x * w, y, s * (lo + 0.52), x, 0.15)
        brick(q, "Gold", -0.34, 0.34, y0 + 0.2, y1 - 1.0, s * (lo + 0.15), s * (hi - 0.2))
        brick(q, "Hardware", -0.6, 0.6, y0 + 1.2, y1 - 1.6, s * (hi - 0.18), s * (hi + 0.12))
        for k in range(3):
            y = y0 + 1.45 + k * (L - 3.3) / 2
            brick(p, "Gold", -0.7, 0.7, y - 0.14, y + 0.14, s * (hi + 0.02), s * (hi + 0.24))
        # Light that carries the plate over the rail.
        base = (2.45, 2.25, 2.05, 1.9)[i]
        for y in (y0 + 1.1, y1 - 1.5):
            spun(q, "Glow", (0, y, s * (base - 0.1)), (0, y, s * (lo + 0.1)), [(0, 0.3), (1, 0.3)], 4)
    # A floating cheek on each flank beside the root.
    for x in (-1, 1):
        yz(q, "Primary", x * 2.15, x * 2.6, zz((2.4, 1.5), (6.6, 1.5), (8.4, 2.1), (5.6, 2.75), (3.0, 2.75), (2.4, 2.2)), 0.14)
        yz(p, "Gold", x * 2.55, x * 2.78, zz((2.9, 1.72), (6.4, 1.72), (7.4, 2.1), (6.2, 2.05), (4.6, 2.45), (4.7, 2.05), (2.9, 2.0)), 0.04)
        for y in (3.3, 6.0):
            rod(p, "Glow", (x * 1.0, y, s * 2.0), (x * 2.25, y, s * 2.0), 0.18)
            stud(small, x * 2.6, y, s * 2.45, x, 0.17)


def hub(p, q, small):
    """The block that carries the bearings, the roots of the rails and the wings."""
    block(q, "Hardware", -2.6, 2.6, -2.9, 1.3, -2.7, 2.7, 0.5)
    for s in (1, -1):
        for x in (-1, 1):
            yz(q, "Primary", x * 2.5, x * 3.0, [(-3.2, s * 0.7), (-2.4, s * 2.5), (-0.9, s * 3.25), (1.4, s * 2.9), (1.9, s * 0.9), (1.2, s * 0.35), (-2.6, s * 0.35)], 0.14)
            for y, z in ((-1.3, 2.75), (0.8, 2.6), (-2.6, 1.2)):
                stud(small, x * 3.0, y, s * z, x, 0.19)
        # Top and bottom: a gold bridge and a recoil spring.
        block(q, "Gold", -2.9, 2.9, -2.1, -1.0, s * 2.6, s * 3.2, 0.2)
        block(q, "Primary", -1.7, 1.7, -0.7, 1.6, s * 2.6, s * 3.0, 0.2)
        block(p, "Hardware", -0.5, 0.5, -0.4, 1.3, s * 2.95, s * 3.25, 0.1)
        spun(p, "Glow", (0, 0.45, s * 3.2), (0, 0.45, s * 3.45), [(0, 0.34), (1, 0.2)], 6)
        for x in (-2.3, 2.3):
            roof(small, x, -1.55, s * 3.2, s, 0.22)
        for x in (-1.25, 1.25):
            roof(small, x, 1.0, s * 3.0, s, 0.18)
        # The recoil spring: five thick closed rings on a black rod.
        rod(p, "Hardware", (0, -7.8, s * 4.55), (0, -2.0, s * 4.55), 0.2)
        for k in range(5):
            band(p, "Detail", (0, -6.95 + 1.02 * k, s * 4.55), 0.44, 0.15, 0.48, 7)
        for y in (-7.9, -1.9):
            brick(q, "Gold", -0.62, 0.62, y - 0.32, y + 0.32, s * 3.0, s * 4.98)


def cells(p, q, small):
    """Four capacitor cells around a dark spine, in two rows, with marble and gold shields over the top and bottom."""
    spun(q, "Hardware", yv(-19.6), yv(-2.6), [(0, 1.5), (1, 1.5)], 10)
    for y in (-18.4, -11.4, -4.4):
        spun(q, "Gold", yv(y - 0.45), yv(y + 0.45), [(0, 1.7), (0.3, 2.05), (0.7, 2.05), (1, 1.7)], 12)
    for i in range(4):
        e, t = across(TAU * i / 4)
        c = e * 2.55
        for y0, y1 in ((-18.3, -12.0), (-10.8, -4.5)):
            m = (y0 + y1) / 2
            spun(q, "Primary", c + yv(y0 + 0.5), c + yv(m - 0.75), [(0, 1.2), (1, 1.28)], 9)
            spun(q, "Primary", c + yv(m + 0.75), c + yv(y1 - 0.5), [(0, 1.28), (1, 1.2)], 9)
            spun(q, "Glow", c + yv(m - 0.8), c + yv(m + 0.8), [(0, 1.04), (1, 1.04)], 8)
            for k in range(4):
                u, _ = across(TAU * (k + 0.5) / 4)
                rod(small, "Hardware", c + u * 1.14 + yv(m - 0.85), c + u * 1.14 + yv(m + 0.85), 0.17)
            for y in (m - 0.82, m + 0.82):
                spun(q, "Gold", c + yv(y - 0.2), c + yv(y + 0.2), [(0, 1.4), (1, 1.4)], 7)
            for y in (y0 + 0.3, y1 - 0.3):
                spun(q, "Hardware", c + yv(y - 0.35), c + yv(y + 0.35), [(0, 1.38), (1, 1.38)], 7)
            # One gold band on the outer half of each white cell stays on the far model, the other only shows close up.
            near, far = (y0 + 1.35, y1 - 1.35) if y0 > -15 else (y1 - 1.35, y0 + 1.35)
            band(q, "Gold", c + yv(far), 1.4, 1.2, 0.34, 8)
            band(small, "Gold", c + yv(near), 1.4, 1.2, 0.3, 9)
        # Cables from the cells into the hub.
        braid(small, [c + yv(-4.3), c * 1.05 + yv(-3.6), e * 2.0 + yv(-2.8)], 0.3, "Gold", "Hardware")
    # The shields over the upper and lower cells.
    for s in (1, -1):
        for y0, y1 in ((-17.6, -12.6), (-10.2, -5.4)):
            for x in (-1, 1):
                pts = [(y0, s * 3.7), (y0 + 0.8, s * 4.5), (y1 - 1.0, s * 4.5), (y1 + 0.3, s * 3.85), (y1 - 0.7, s * 3.6), (y0 + 0.6, s * 3.6)]
                yz(q, "Primary", x * 0.2, x * 1.25, pts, 0.14)
                yz(q, "Gold", x * 1.15, x * 1.42, [(y0 + 0.5, s * 3.75), (y1 - 0.8, s * 3.75), (y1 - 1.1, s * 4.1), (y0 + 0.9, s * 4.1)], 0.0)
                for y in (y0 + 1.2, y1 - 1.2):
                    roof(small, x * 0.8, y, s * 4.5, s, 0.17)
            block(q, "Gold", -0.26, 0.26, y0 + 0.5, y1 - 0.4, s * 3.5, s * 4.75, 0.08)


def seal(p, q, small):
    """The back: the core of light, half covered by golden claws, on the seal that closes the spine."""
    spun(q, "Hardware", yv(-20.2), yv(-18.6), [(0, 2.3), (0.2, 2.7), (0.8, 2.7), (1, 2.2)], 12)
    spun(q, "Gold", yv(-19.8), yv(-19.0), [(0, 2.75), (0.3, 3.15), (0.7, 3.15), (1, 2.75)], 12)
    spun(q, "Glow", yv(-23.4), yv(-20.0), [(0, 0.5), (0.25, 1.35), (0.6, 1.55), (1, 1.2)], 12)
    spun(q, "Gold", yv(-24.0), yv(-23.1), [(0, 0.3), (0.6, 0.9), (1, 0.75)], 10)
    spun(q, "Gold", yv(-21.9), yv(-21.4), [(0, 1.55), (0.5, 1.85), (1, 1.55)], 12)
    for i in range(4):
        e, t = across(TAU * i / 4 + TAU / 8)
        p.horn("Primary", [e * 2.3 + yv(-19.6), e * 2.35 + yv(-21.8), e * 0.7 + yv(-23.4)], [0.48, 0.4, 0.16], 4)
    for i in range(8):
        e, t = across(TAU * i / 8)
        hexbolt(small, face(e * 2.5 + yv(-18.55), t, e, (0, 1, 0)), 0.2)


def feather(q, ch, e, t, pts, thick, lift=0.0):
    """A flat piece of a wing in the plane of the gun and the way out `e`, from (y, out) points."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if area < 0:
        pts = pts[::-1]
    out = Vector((0, 1, 0)).cross(e)
    pts = [(y, r * 0.82) for y, r in pts]
    place = frame(out * (-thick / 2), (0, 1, 0), e)
    if ch == "Primary":
        q.slab(ch, place, pts, thick, 0.09)
    else:
        q.loft(ch, place, [[(a, b, d) for a, b in pts] for d in (0, thick)])


def wings(p, q, small):
    """Two pairs of golden wings, one at each corner, swept back from the hub."""
    for a in (58, 122, 238, 302):
        e, t = across(math.radians(a))
        # The arm: a marble leading edge from the hub out to the far tip.
        feather(q, "Primary", e, t, [(0.6, 2.9), (-3.0, 4.6), (-9.5, 5.9), (-17.0, 6.7), (-22.0, 7.0), (-16.5, 5.9), (-9.5, 4.9), (-3.6, 3.5), (-1.4, 2.3)], 0.8)
        feather(q, "Hardware", e, t, [(-1.2, 2.4), (-3.4, 2.4), (-4.6, 4.0), (-2.6, 4.0)], 0.6)
        for k, (y, r, long) in enumerate(((-4.2, 4.2, 6.6), (-7.4, 4.9, 7.0), (-10.6, 5.4, 7.0), (-13.8, 5.9, 6.6), (-16.6, 6.2, 5.6))):
            pts = [(y + 1.6, r + 0.1), (y - 1.4, r + 0.25), (y - long, r - 2.0), (y - long + 2.3, r - 2.25), (y - 0.6, r - 1.35)]
            feather(q, "Accent" if k % 2 else "Gold", e, t, pts, 0.34 if k % 2 else 0.5)
            quill = [(y + 0.3, r - 0.35), (y + 0.2, r - 0.7), (y - long + 1.4, r - 1.95), (y - long + 1.5, r - 1.75)]
            feather(q, "Primary", e, t, quill, 0.82)
        feather(q, "Gold", e, t, [(-18.0, 6.4), (-23.4, 6.95), (-21.0, 5.9), (-18.6, 5.6)], 0.5)
        feather(p, "Gold", e, t, [(-1.0, 3.2), (-3.2, 4.3), (-9.4, 5.4), (-15.0, 6.0), (-9.6, 4.95), (-3.6, 3.7)], 1.02)
        for y, r in ((-3.3, 4.0), (-7.0, 5.05), (-11.0, 5.65), (-15.0, 6.1)):
            for k in (-1, 1):
                hexbolt(small, face(e * r * 0.82 + yv(y) + t * k * 0.5, (0, 1, 0), e, t * k), 0.19)
        rod(p, "Hardware", e * 2.0 + yv(-7.0), e * 4.2 + yv(-7.0), 0.36)
        rod(p, "Detail", e * 2.6 + yv(-7.0), e * 3.2 + yv(-7.0), 0.5)


def build():
    b = Remake("GodRailgun", (10, 48, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    small = b.node("small", soft=0, ornament=True)
    for s in (1, -1):
        rail(p, b.node(f"keeprail{s + 1}", soft=0), small, s)
    clamps = b.node("keepclamps", soft=0)
    for y, wide, top in ((7.0, 1.3, 2.7), (14.6, 1.15, 2.4), (19.95, 1.05, 2.1)):
        clamp(clamps, small, y, wide, top)
    q = b.node("keephub", soft=0)
    hub(p, q, small)
    bearings(q, small)
    cells(p, b.node("keepcells", soft=0), small)
    seal(p, b.node("keepseal", soft=0), small)
    wings(p, b.node("keepwings", soft=0), small)
    return b
