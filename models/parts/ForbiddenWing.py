"""Forbidden wing, "Elsewhere". The great window of a cathedral, torn off and flown as a wing: one sweeping arch along the front,
bones of black tracery that fan out from the root, four lancets that hang back like the primaries of a bird, each with a pierced flap in
its point. Behind the tracery lies another world's dusk in layers at different depths: a ringed moon, a floating city with lit windows,
cloud. At the tip the window has broken into shards that hang in order, and their cyan and magenta copies don't quite line up.
A rose window at the root is the lift vent. The mech is at -x."""

from mathutils.geometry import delaunay_2d_cdt

from kit.specials import *  # noqa: F403

GRADE = "Forbidden"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#2b2739", Secondary="#3d2670", Accent="#2fd9ea", Red="#d9248f", Hardware="#0e0c16", Detail="#8f8aa6")
MESHES = {
    "Secondary.HaloA": [("shards", ("Primary", "Secondary", "Accent", "Red", "Hardware", "Detail"))],
    "Glow.HaloA": [("shards", ("Glow",))],
    "Primary": [("*", ("Primary", "Secondary"))],
    "Accent": [("*", ("Accent", "Red"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"  # the colors of the sky are on the points, see SHADES
PLAIN = 11000

V2 = lambda x, y, z=0.0: Vector((x, y, z))

# ---------------------------------------------------------------- the outline, seen from above (x out, y forward)
# The great arch along the front, from the root to the point of the wing.
ARCH = (
    (-27, 6.6),
    (-20, 10.2),
    (-11, 12.0),
    (-2, 12.1),
    (6, 11.1),
    (13, 8.9),
    (19, 5.7),
    (24, 1.6),
    (27.2, -2.8),
    (29.0, -7.6),
    (29.6, -12.6),
)
# The notches between the lancets, and the point of each lancet: they grow toward the tip, and rake outward.
NOTCH = ((-24.0, -3.4), (-13.2, 0.4), (-0.2, 0.2), (13.8, 0.4))
POINT = ((-15.8, -10.2), (-1.8, -12.7), (13.4, -14.4), (29.6, -12.6))
# The bones: curved mullions that fan out from the root and end in the notches.
BONES = (
    ((-19.6, 2.6), (-16.4, 2.8), (-14.0, 1.8), NOTCH[1]),
    ((-19.2, 4.6), (-13.4, 6.2), (-6.0, 5.6), (-1.4, 3.0), NOTCH[2]),
    ((-18.6, 6.8), (-9.0, 8.6), (0.6, 7.6), (8.0, 5.2), (12.4, 2.6), NOTCH[3]),
)


def smooth(rows, n=8):
    return [(v.x, v.y) for v in curve([V2(*a) for a in rows], n)]


ARCH_LINE = smooth(ARCH, 10)


def arch_y(x):
    for a, b in zip(ARCH_LINE, ARCH_LINE[1:]):
        if a[0] <= x <= b[0]:
            return a[1] + (b[1] - a[1]) * (x - a[0]) / max(b[0] - a[0], 1e-6)
    return ARCH_LINE[0][1]


def side(k, right, t0=0.0, t1=1.0, n=12):
    """One side of lancet k, from its notch (t = 0) to its point (t = 1): an ogee, which swells out and then draws in to a sharp point
    like a feather. The last lancet's far side is the arch itself."""
    a = NOTCH[min(k + right, 3)]
    p = POINT[k]
    dy = a[1] - p[1]
    swell = 1.0 if right else -1.0
    # both sides draw in under the notch, so that deep cuts stand between the lancets
    c = (a[0] - swell * 1.7, a[1] - 0.4 * dy)
    d = (p[0] + 0.2 * (a[0] - p[0]) + swell * 1.0, p[1] + 0.42 * dy)
    out = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        out.append(tuple((1 - t) ** 3 * a[j] + 3 * t * (1 - t) ** 2 * c[j] + 3 * t * t * (1 - t) * d[j] + t**3 * p[j] for j in (0, 1)))
    return out


HINGE = 0.58  # where the flaps of the first three lancets begin, along their sides
# Where the whole window ends and the shards begin.
BREAK = ((19.4, 5.3), (20.6, 2.0), (18.2, -0.4), (20.4, -2.4), (17.8, -5.0), (19.8, -7.2))


# ---------------------------------------------------------------- the colors of the other world, on the points
# The sky by how far above the horizon a point is: dusk ink blue, violet, and a thin warm glow where the cloud sea ends.
SKY = (
    (-0.60, (0.012, 0.008, 0.05)),
    (-0.22, (0.07, 0.018, 0.14)),
    (-0.06, (0.22, 0.045, 0.25)),
    (0.04, (0.56, 0.15, 0.34)),
    (0.14, (0.27, 0.06, 0.33)),
    (0.30, (0.125, 0.038, 0.29)),
    (0.60, (0.04, 0.028, 0.19)),
    (1.05, (0.010, 0.012, 0.075)),
)
HORIZON = -4.4
MOON = (8.8, 3.4, 5.0)
# Every layer of the picture lies at a height of its own, and its color is told by that height: (lowest, highest, color).
LAYERS = (
    (-2.75, -2.05, (0.62, 0.45, 0.70)),  # what shows below: moon and stars
    (-1.48, -1.34, (0.75, 0.70, 0.95)),  # stars
    (-1.30, -0.82, (0.52, 0.37, 0.58)),  # the moon
    (-0.81, -0.68, (0.33, 0.19, 0.42)),  # its seas
    (-0.55, -0.20, (0.17, 0.05, 0.27)),  # far cloud
    (0.30, 0.50, (1.15, 0.62, 0.34)),  # lit windows, three layers of the city
    (1.20, 1.45, (1.35, 0.74, 0.36)),
    (1.90, 2.10, (1.40, 0.82, 0.45)),
    (2.15, 2.32, (0.19, 0.055, 0.27)),  # near cloud
    (2.40, 2.60, (0.12, 0.24, 0.48)),  # falling water
    # the city's walls are lit by nothing here, so they glow darkly: daylight would turn painted ones pale
    (-0.17, 0.285, (0.070, 0.032, 0.165)),  # far towers, pale with distance
    (0.52, 1.19, (0.018, 0.011, 0.040)),
    (1.455, 1.89, (0.010, 0.006, 0.022)),  # the nearest houses and crags
    (-5.0, -3.9, (0.85, 0.12, 0.75)),  # the lift jets
    (3.85, 5.0, (0.03, 0.55, 0.80)),  # the lamps in the bosses
)


def sky_color(x, y):
    # toward the tip the horizon drops away, so that the broken panes still hold some of the glow
    low = HORIZON + 0.04 * x - 9.0 * min(1.0, max(0.0, (x - 17) / 5))
    v = (y - low) / max(arch_y(min(max(x, -18), 24)) - low, 8)
    for (a, c), (b, d) in zip(SKY, SKY[1:]):
        if v <= b:
            t = max(0, (v - a) / (b - a))
            return tuple(i + (j - i) * t for i, j in zip(c, d))
    return SKY[-1][1]


def color_at(co):
    """The color that a glowing point should show, in linear light."""
    if (co.x - ROSE[0]) ** 2 + (co.y - ROSE[1]) ** 2 < 23 and abs(co.z) < 2.2:
        return (0.55, 0.06, 0.62)  # the light deep in the rose
    for low, high, color in LAYERS:
        if low <= co.z <= high:
            if low == -1.30:  # the moon is lit from the side of the glow
                k = min(1.0, max(0.0, 0.55 - (co.x - MOON[0]) / 8 - (co.y - MOON[1]) / 7))
                return tuple(a + (b - a) * k for a, b in zip((0.30, 0.20, 0.52), color))
            return color
    dim = 0.5 if co.z < -1.75 else 1.0  # the underside of the pane is deeper in the night
    return tuple(c * dim for c in sky_color(co.x, co.y))


def glow_shade(co, facing):
    """The game shows Neon with much more contrast, so `lit` turns the colors around."""
    shown = tuple(12.92 * c if c <= 0.0031308 else 1.055 * min(c, 1) ** (1 / 2.4) - 0.055 for c in color_at(co))
    return lit(GLOW, lambda _at: ((shown, shown), 0))(co, facing)


SHADES = {"Glow": glow_shade}


# ---------------------------------------------------------------- tools
def plate(q, ch, outline, z0, z1, cut=0.08):
    q.slab(ch, frame((0, 0, z0), X, Y), outline, z1 - z0, min(cut, (z1 - z0) * 0.4), both=True)


def disc(x, y, r, n=24, sy=1.0):
    return [(x + math.cos(TAU * i / n) * r, y + math.sin(TAU * i / n) * r * sy) for i in range(n)]


def within(outline, x, y):
    hit = False
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if (a[1] > y) != (b[1] > y) and x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]):
            hit = not hit
    return hit


def sheet(q, outline, z0, z1, step=1.1):
    """A thin pane of sky inside an outline, full of points so that its colors can run across it."""
    pts = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        n = max(1, int(math.dist(a, b) / step))
        pts += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    edge = len(pts)

    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    y = min(ys) + step / 2
    row_ = 0
    while y < max(ys):
        x = min(xs) + (row_ % 2) * step / 2
        while x < max(xs):
            if within(pts[:edge], x, y) and min((x - a) ** 2 + (y - b) ** 2 for a, b in pts[:edge]) > (step * 0.45) ** 2:
                pts.append((x, y))
            x += step
        y += step * 0.87
        row_ += 1
    verts, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in pts], [], [list(range(edge))], 1, 1e-5)
    bm = q.mesh["Glow"]
    top = [bm.verts.new((v.x, v.y, z1)) for v in verts]
    low = [bm.verts.new((v.x, v.y, z0)) for v in verts]
    seen = {}
    for f in faces:
        f = list(f)
        a, b, c = (verts[i] for i in f)
        if (b - a).cross(c - a) < 0:
            f.reverse()
        bm.faces.new([top[i] for i in f])
        bm.faces.new([low[i] for i in reversed(f)])
        for i, j in zip(f, f[1:] + f[:1]):
            seen[(i, j)] = True
    for i, j in seen:
        if (j, i) not in seen:
            bm.faces.new((top[j], top[i], low[i], low[j]))


def mould(q, path, w, high, z, faces=(1, -1), edge=True, ch="Primary"):
    """A molded stone rib of black iron along a path, on both faces of the window: chamfered steps and a round spine, with a worn
    silver line on each shoulder. `w` is its half width, a number or (at the start, at the end)."""
    w0, w1 = w if isinstance(w, tuple) else (w, w)
    profile = ((-1.0, 0.0), (-1.0, 0.36), (-0.74, 0.44), (-0.66, 0.74), (-0.34, 0.80), (-0.22, 1.0), (0.22, 1.0), (0.34, 0.80), (0.66, 0.74), (0.74, 0.44), (1.0, 0.36), (1.0, 0.0))  # fmt: skip
    m = len(path) - 1
    sides = []
    for i, p in enumerate(path):
        a, b = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, m)])
        t = (b - a).normalized()
        sides.append((Vector(p), Vector((-t.y, t.x)), w0 + (w1 - w0) * i / m))
    for s in faces:
        rings = [
            [(p.x + n.x * u * ww, p.y + n.y * u * ww, s * (z + v * high * (0.55 + 0.45 * ww / max(w0, w1)))) for u, v in profile]
            for p, n, ww in sides
        ]
        q.loft(ch, FLAT, rings if s > 0 else [ring_[::-1] for ring_ in rings])
        if edge:
            for u in (-0.70, 0.70):
                pipe(
                    q,
                    "Detail",
                    [
                        V2(p.x + n.x * u * ww, p.y + n.y * u * ww, s * (z + 0.62 * high * (0.55 + 0.45 * ww / max(w0, w1))))
                        for p, n, ww in sides
                    ],
                    0.13,
                    5,
                    1,
                )


def web(q, path, w, z0, z1, ch="Hardware"):
    """The dark wall between the two faces of a rib."""
    m = len(path) - 1
    rings = []
    for i, p in enumerate(path):
        a, b = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, m)])
        t = (b - a).normalized()
        n = Vector((-t.y, t.x))
        ww = w if not isinstance(w, tuple) else w[0] + (w[1] - w[0]) * i / m
        rings.append([(p[0] + n.x * u * ww, p[1] + n.y * u * ww, v) for u, v in ((-1, z0), (1, z0), (1, z1), (-1, z1))])
    q.loft(ch, FLAT, rings)


def post(q, x, y, r=0.45, z=2.8):
    """A thin column that ties the two faces together through the sky."""
    spun(q, "Hardware", (x, y, -z), (x, y, z), [(0, r), (1, r)], 6)


def boss(q, x, y, r, z=3.3, both=True):
    """A big carved knot where ribs cross, with a cyan light set in it."""
    for s in (1, -1) if both else (1,):
        spun(q, "Primary", (x, y, s * (z - 0.6)), (x, y, s * (z + 0.75)), [(0, r * 0.8), (0.25, r), (0.7, r), (1, r * 0.72)], 16)
        spun(q, "Detail", (x, y, s * (z + 0.6)), (x, y, s * (z + 0.92)), [(0, r * 0.7), (0.7, r * 0.66), (0.8, r * 0.56), (1, r * 0.5)], 16)
        for i in range(8):  # its carved petals
            a = TAU * i / 8
            spun(q, "Primary", (x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, s * (z + 0.3)), (x + math.cos(a) * r * 1.3, y + math.sin(a) * r * 1.3, s * (z + 0.1)), [(0, r * 0.3), (0.6, r * 0.22), (1, r * 0.05)], 6)  # fmt: skip
        spun(q, "Glow", (x, y, s * (z + 0.86)), (x, y, s * (z + 1.3)), [(0, r * 0.46), (0.5, r * 0.4), (1, r * 0.12)], 12)


def finial(q, at, out, long, r, z=2.6):
    """A pinnacle: a knop and a spike that point out of the outline."""
    a = V2(at[0], at[1], 0)
    d = V2(out[0], out[1], 0).normalized()
    spun(q, "Primary", a, a + d * long, [(0, r), (0.3, r * 0.6), (0.38, r * 1.05), (0.52, r * 0.55), (1, 0.06)], 8)
    spun(q, "Detail", a + d * long * 0.24, a + d * long * 0.32, [(0, r * 0.95), (1, r * 0.95)], 8)


def arch_between(a, b, rise, n=9):
    """A pointed arch from a to b that rises `rise` studs to the side of the line between them."""
    a, b = Vector(a), Vector(b)
    t = b - a
    up = Vector((-t.y, t.x)).normalized()
    tip = (a + b) / 2 + up * rise
    out = []
    for p, q_ in ((a, tip), (tip, b)):
        c = (p + q_) / 2 + up * rise * 0.42
        out += [tuple(p.lerp(c, i / n).lerp(c.lerp(q_, i / n), i / n)) for i in range(n + 1)]
    return out


# ---------------------------------------------------------------- the frame and its tracery
def great_arch(q):
    """The flying buttress along the front: thick at the root, its two faces tied by a dark wall with slots."""
    line = [p for p in ARCH_LINE if p[0] <= 19.6]
    web(q, line, (0.8, 0.5), -2.3, 2.3)
    mould(q, line, (1.9, 1.15), 2.1, 2.1, ch="Primary")
    for s in (-1, 1):
        pipe(q, "Red", [V2(x, y - 1.95, s * 2.25) for x, y in line if x >= -19], 0.11, 5, 1)
    # crockets: hooked leaves along the back of the arch, and tall pinnacles where the bones reach it
    for x in (-16.0, -7.5, 1.5, 10.0, 16.6):
        y = arch_y(x)
        n = Vector((-(arch_y(x + 0.5) - arch_y(x - 0.5)), 1.0)).normalized()
        base = Vector((x, y)) + n * 1.2
        t = Vector((n.y, -n.x))
        path = [V2(*base), V2(*(base + n * 1.1 + t * 0.3)), V2(*(base + n * 1.45 + t * 1.2)), V2(*(base + n * 0.95 + t * 1.7))]
        pipe(q, "Primary", path, lambda u: 0.55 - 0.36 * u, 7, 3)
    for x in (-20.0, -12.0, -3.0, 6.0, 13.6):
        y = arch_y(x)
        n = Vector((-(arch_y(x + 0.5) - arch_y(x - 0.5)), 1.0)).normalized()
        finial(q, (x + n.x * 1.3, y + n.y * 1.3), n, min(3.4, (14.9 - y - 1.3) / max(n.y, 0.4)), 0.85)
        spun(q, "Primary", (x, y, -2.6), (x, y, 2.6), [(0, 0.7), (0.1, 1.3), (0.9, 1.3), (1, 0.7)], 10)
        if x in (-20.0, -3.0, 13.6):
            boss(q, x, y, 1.35, 3.35)
    # the arch ends in splinters where the window has broken
    end = line[-1]
    for dx, dy, r, z in ((2.3, -1.3, 0.75, 1.6), (1.4, -2.0, 0.55, -1.2), (2.0, -0.6, 0.45, 0.2)):
        spun(
            q,
            "Primary",
            (end[0] - 0.4, end[1], z),
            (end[0] + dx, end[1] + dy, z * 0.8),
            [(0, r), (0.4, r * 0.7), (0.5, r * 0.95), (1, 0.05)],
            6,
        )


def bones(q):
    """The mullions that fan out from the root like the bones of a wing."""
    for i, rows in enumerate(BONES):
        line = smooth(rows, 6)
        mould(q, line, (0.64 - 0.04 * i, 0.4), 1.1, 2.3, edge=False)
        for s in (-1, 1):  # one worn silver line along its spine
            pipe(q, "Detail", [V2(x, y, s * (3.34 - 0.3 * j / len(line))) for j, (x, y) in enumerate(line)], 0.14, 5, 1)
        for p in (line[0], line[len(line) // 2], line[-1]):
            post(q, *p, 0.4)
        boss(q, *rows[-1], 0.95, 2.9)
    # tracery in the band under the great arch: a row of pointed arches that stand on the last bone
    feet = ((-16.2, 7.3), (-10.4, 8.2), (-4.4, 8.0), (1.4, 7.1), (6.6, 5.6), (10.8, 3.6))
    for a, b in zip(feet, feet[1:]):
        mid = (a[0] + b[0]) / 2 + 0.4
        tip = (mid, arch_y(mid) - 1.4)
        for p in (a, b):
            line = smooth((p, (p[0] * 0.85 + tip[0] * 0.15 + 0.1, p[1] * 0.3 + tip[1] * 0.7), tip), 7)
            mould(q, line, 0.3, 0.55, 2.3, edge=False)
    for x, y in feet[1:-1]:
        pipe(q, "Primary", [V2(x, y, 2.55), V2(x, arch_y(x) - 1.1, 2.7)], 0.24, 6, 1)


def lancets(q):
    """The four windows that hang back like primaries. Each ends in a pierced flap on a hinge rod."""
    for k in range(3):
        left, right = side(k, 0, 0, HINGE), side(k, 1, 0, HINGE)
        for line in (left, right):
            mould(q, line, (0.72, 0.55), 1.15, 1.6)
        post(q, *left[-1], 0.3, 1.7)
        post(q, *right[-1], 0.3, 1.7)
        flap(q, k)
    # the last lancet: the side that is still whole
    low = [p for p in side(3, 0, 0, 1, 40) if p[0] <= 19.9]
    mould(q, low, (0.85, 0.6), 1.15, 1.6)
    post(q, *low[-1], 0.3, 1.7)
    spun(
        q,
        "Primary",
        (low[-1][0], low[-1][1], 1.9),
        (low[-1][0] + 2.0, low[-1][1] - 0.9, 1.4),
        [(0, 0.7), (0.5, 0.45), (0.6, 0.65), (1, 0.05)],
        6,
    )


def flap(q, k):
    """The point of a lancet as a control surface: an open pointed frame with a mullion and a trefoil, hung on a rod."""
    a = side(k, 0, HINGE + 0.07, 1.0, 10)
    b = side(k, 1, HINGE + 0.07, 1.0, 10)
    A, B, P = Vector(a[0]), Vector(b[0]), Vector(POINT[k])
    mid = (A + B) / 2
    for line in (a, b):
        mould(q, line, (0.75, 0.3), 0.85, 0.05)
        web(q, line, 0.3, -0.12, 0.12)
    mould(q, [tuple(A.lerp(B, i / 6)) for i in range(7)], 0.55, 0.7, 0.05, edge=False)
    # tracery in the opening
    C = mid.lerp(P, 0.3)
    r = min((B - A).length * 0.19, 1.5)
    for s in (-1, 1):
        ring_ = [V2(C.x + math.cos(TAU * i / 20) * r, C.y + math.sin(TAU * i / 20) * r, s * 0.45) for i in range(21)]
        pipe(q, "Primary", ring_, 0.36, 7, 1)
        pipe(q, "Red", [v + V2(0, 0, s * 0.3) for v in ring_], 0.11, 5, 1)
    for u in (Vector(a[5]), Vector(b[5])):
        pipe(q, "Primary", [V2(*C), V2(*u)], 0.34, 6, 1)
    pipe(q, "Primary", [V2(*mid), V2(*C.lerp(mid, r / max((C - mid).length, 0.1)))], 0.4, 6, 1)
    pipe(q, "Primary", [V2(*C.lerp(P, r / max((P - C).length, 0.1))), V2(*P)], lambda t: 0.42 - 0.1 * t, 6, 1)
    spun(q, "Accent", (C.x, C.y, -0.7), (C.x, C.y, 0.7), [(0, r * 0.1), (0.2, r * 0.42), (0.8, r * 0.42), (1, r * 0.1)], 6)
    finial(q, tuple(P), (P.x - mid.x, (P.y - mid.y) * 2.2), 14.9 + P.y, 0.6)
    # the hinge rod with its knuckles, a little in front of the flap
    h0, h1 = Vector(side(k, 0, HINGE, HINGE, 1)[0]), Vector(side(k, 1, HINGE, HINGE, 1)[0])
    pipe(q, "Hardware", [V2(*h0), V2(*h1)], 0.42, 8, 1)
    d = (h1 - h0).normalized()
    for u in (0.16, 0.5, 0.84):
        c = h0.lerp(h1, u)
        spun(q, "Primary", V2(*(c - d * 0.55)), V2(*(c + d * 0.55)), [(0, 0.45), (0.2, 0.68), (0.8, 0.68), (1, 0.45)], 10)
    for u in (0.32, 0.68):  # the horns that turn it
        c = h0.lerp(h1, u)
        e = A.lerp(B, u)
        for s in (-1, 1):
            pipe(q, "Hardware", [V2(*c, s * 0.3), V2(*c.lerp(e, 0.5), s * 1.0), V2(*e, s * 0.4)], 0.22, 6, 1)


# ---------------------------------------------------------------- the other world
def cloud(q, x, y, long, high, z0, z1, seed):
    """A long thin bank of cloud: streaks that lie on each other, each drawn out to a point at both ends."""
    r = random.Random(seed)
    for k, (dx, dy, share, thick) in enumerate(((0.0, 0.0, 1.0, 1.0), (-0.16, 0.6, 0.55, 0.7), (0.2, -0.5, 0.6, 0.5))):
        cx, cy, L, h = x + dx * long, y + dy * high, long * share, high * thick
        n = 16
        up = [
            (cx - L / 2 + L * i / n, cy + h * math.sin(math.pi * i / n) ** 1.6 * (0.8 + 0.2 * math.sin(i * 1.3 + seed + r.random())))
            for i in range(n + 1)
        ]
        down = [(cx - L / 2 + L * i / n, cy - 0.25 * h * math.sin(math.pi * i / n) - 0.04) for i in range(n - 1, 0, -1)]
        plate(q, "Glow", up[::-1] + down[::-1], z0 + 0.003 * k, z1 - 0.003 * k, 0.02)


def star(q, x, y, r, z0=-1.45, z1=-1.36):
    k = r * 0.2
    plate(
        q,
        "Glow",
        [(x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k), (x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k)],
        z0,
        z1,
        0.01,
    )


def moon(q):
    x, y, r = MOON
    plate(q, "Glow", disc(x, y, r, 48), -1.28, -0.86, 0.05)
    for dx, dy, k in ((-0.36, 0.30, 0.23), (0.30, -0.06, 0.18), (-0.06, -0.46, 0.14), (0.26, 0.50, 0.11), (-0.55, -0.18, 0.09)):
        plate(q, "Glow", disc(x + dx * r, y + dy * r, k * r, 16, 0.85), -0.84, -0.72, 0.01)
    tilt = -0.30
    for rx, ry, thick, ch in ((1.60, 0.40, 0.24, "Detail"), (1.38, 0.31, 0.10, "Detail"), (1.76, 0.47, 0.08, "Accent")):
        pts = []
        for i in range(57):
            a = TAU * i / 56
            u, v = math.cos(a) * r * rx, math.sin(a) * r * ry
            # behind the moon above, in front of it below
            pts.append(
                V2(x + u * math.cos(tilt) - v * math.sin(tilt), y + u * math.sin(tilt) + v * math.cos(tilt), -1.05 - 0.55 * math.sin(a))
            )
        pipe(q, ch, pts, thick, 6, 1)


def window_light(q, x, y, z, w=0.42, h=0.8):
    plate(q, "Glow", [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h * 0.66), (x, y + h), (x - w / 2, y + h * 0.66)], z, z + 0.14, 0.02)


def tower(q, ch, x, base, high, broad, roof, z0, z1, lamp=None, seed=0, needle=True, slate="Secondary"):
    """A tower of the floating city: a shaft with a string course, a steep roof with a needle, and lit windows."""
    top = base + high
    plate(q, ch, [(x - broad / 2, base), (x + broad / 2, base), (x + broad * 0.44, top), (x - broad * 0.44, top)], z0, z1)
    plate(q, ch, [(x - broad * 0.62, top - 0.15), (x + broad * 0.62, top - 0.15), (x + broad * 0.62, top + 0.3), (x - broad * 0.62, top + 0.3)], z0, z1 + 0.04)  # fmt: skip
    plate(q, slate, [(x - broad * 0.54, top + 0.3), (x + broad * 0.54, top + 0.3), (x + broad * 0.1, top + roof * 0.66), (x, top + roof), (x - broad * 0.1, top + roof * 0.66)], z0 + 0.03, z1 - 0.03)  # fmt: skip
    for dx in (-0.55, 0.55):  # little pinnacles at the eaves
        plate(q, ch, [(x + dx * broad - 0.2, top), (x + dx * broad + 0.2, top), (x + dx * broad, top + roof * 0.5)], z0, z1)
    if needle:
        plate(q, ch, [(x - 0.11, top + roof - 0.3), (x + 0.11, top + roof - 0.3), (x, top + roof + broad * 0.7)], z0 + 0.06, z1 - 0.06)
    if lamp is None:
        return
    r = random.Random(seed)
    cols = (0,) if broad < 1.5 else (-0.22, 0.22)
    y = base + 0.5
    while y + 0.9 < top:
        for c in cols:
            if r.random() < 0.85:
                window_light(q, x + c * broad, y, lamp, 0.36, 0.72)
        y += 1.25


def city(q):
    with q.placed(Matrix.Translation((-5.6, -3.2, 0)) @ Matrix.Diagonal((1.16, 1.16, 1, 1)) @ Matrix.Translation((6.0, 3.6, 0))):
        _city(q)


def _city(q):
    """One great city on a torn rock: a cathedral in the middle, towers in three depths, bridges and falling water."""
    cx, base = -6.0, -3.6
    # far towers, pale with distance
    for i, (dx, high, broad, roof) in enumerate(((-6.0, 3.0, 1.1, 2.0), (-3.4, 4.6, 1.3, 2.6), (-0.6, 6.0, 1.2, 3.0), (2.4, 5.0, 1.4, 2.8), (5.0, 3.2, 1.1, 2.2))):  # fmt: skip
        tower(q, "Glow", cx + dx, base, high, broad, roof, -0.15, 0.28, 0.30, 20 + i)
    # the cathedral: nave, gable, two towers and the great spire
    nave = [(cx - 2.6, base), (cx + 2.6, base), (cx + 2.6, base + 3.6), (cx, base + 6.0), (cx - 2.6, base + 3.6)]
    plate(q, "Glow", nave, 0.56, 1.18)
    for s in (-1, 1):  # the slopes of its roof
        plate(q, "Secondary", [(cx, base + 6.0), (cx + s * 2.9, base + 3.4), (cx + s * 2.6, base + 3.0), (cx, base + 5.4)], 1.1, 1.3)
    tower(q, "Glow", cx, base + 4.6, 2.4, 1.5, 3.6, 0.56, 1.1, 1.22, 2)
    for k, s in enumerate((-1, 1)):
        tower(q, "Glow", cx + s * 2.7, base, 5.3 - 0.5 * k, 1.7, 3.2 - 0.3 * k, 0.6, 1.14, 1.22, 5 + k)
    for dx in (-2.1, -1.2, 1.2, 2.1):
        window_light(q, cx + dx, base + 2.6, 1.22, 0.36, 0.8)
    # its rose window and doors
    for i in range(8):
        a = TAU * i / 8
        plate(q, "Glow", disc(cx + math.cos(a) * 0.78, base + 3.5 + math.sin(a) * 0.78, 0.22, 8), 1.22, 1.34, 0.01)
    plate(q, "Glow", disc(cx, base + 3.5, 0.34, 10), 1.22, 1.34, 0.01)
    for dx in (-1.5, -0.5, 0.5, 1.5):
        window_light(q, cx + dx, base + 1.0, 1.22, 0.42, 1.35)
    # houses and wall towers in front
    for i, (dx, high, broad, roof) in enumerate(((-6.2, 1.6, 1.6, 1.5), (-4.6, 2.6, 1.0, 1.8), (-1.7, 1.2, 1.4, 1.2), (1.3, 1.5, 1.2, 1.3), (4.4, 2.8, 1.2, 2.0), (6.1, 1.4, 1.5, 1.4))):  # fmt: skip
        tower(q, "Glow", cx + dx, base - 0.2, high, broad, roof, 1.49, 1.85, 1.92, 40 + i, needle=i in (1, 4))
    # flying buttresses from the cathedral to its towers
    for s in (-1, 1):
        pipe(q, "Hardware", [V2(cx + s * a, base + b, 0.9) for a, b in ((2.6, 4.7), (1.9, 4.8), (1.2, 5.6))], 0.2, 5, 3)
    # the rock: a flat wall on top, torn teeth below
    rock_ = [(-7.4, 0.3), (-6.4, -1.4), (-4.8, -1.3), (-3.8, -3.6), (-2.7, -2.6), (-1.2, -5.4), (-0.1, -3.7), (1.3, -4.5), (2.5, -2.5), (4.3, -2.9), (5.2, -1.2), (7.5, 0.2), (6.6, 0.5), (-6.6, 0.55)]  # fmt: skip
    plate(q, "Glow", [(cx + a, base + b - 0.05) for a, b in rock_], 0.56, 1.0, 0.05)
    for x0, deep, wide, z in (
        (-4.6, -2.4, 2.6, 1.0),
        (-1.4, -4.2, 2.8, 1.2),
        (2.0, -3.0, 2.4, 1.0),
        (4.4, -1.9, 2.2, 1.15),
    ):  # crags in front
        plate(
            q,
            "Glow",
            [(cx + x0 - wide / 2, base), (cx + x0 - 0.2, base + deep), (cx + x0 + 0.4, base + deep * 0.55), (cx + x0 + wide / 2, base)],
            1.47 + 0.1 * (z - 1.0),
            1.8,
            0.05,
        )
    for x, y, z in ((-2.6, -1.9, 1.92), (-0.9, -2.9, 1.92), (0.4, -1.6, 1.92), (2.3, -1.7, 1.92), (3.2, -0.9, 1.92), (-4.9, -1.0, 1.92)):
        window_light(q, cx + x, base + y, z, 0.34, 0.6)  # windows cut into the rock
    pipe(q, "Detail", [V2(cx + a, base + b, 1.05) for a, b in ((-7.4, 0.35), (-6.6, 0.55), (6.6, 0.5), (7.5, 0.2))], 0.14, 5, 1)
    # water that falls off into the sky
    for x0, wide, long in ((cx - 4.2, 0.42, 3.8), (cx - 3.4, 0.2, 2.8)):
        left = [(x0 - wide / 2 - 0.3 * t * t, base - 0.6 - (long - 0.6) * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        right = [(x + wide * (1 - 0.8 * k / 4), y) for k, (x, y) in enumerate(left)]
        plate(q, "Glow", left + right[::-1], 2.43, 2.56, 0.02)
        post(q, x0, base - 1.2, 0.14, 2.45)
    # a chain bridge out to a watch tower on its own rock
    for h, t in ((0.0, 0.12), (0.6, 0.08)):
        pipe(
            q,
            "Hardware",
            [V2(-12.2 - 4.4 * i / 8, base + h - 0.2 + 1.4 * i / 8 - math.sin(math.pi * i / 8) * 0.9, 0.9) for i in range(9)],
            t,
            5,
            1,
        )


def islet(q, x, y, wide, towers, z0, z1, ch, seed):
    w = wide
    shape = [(x - w / 2, y), (x - w * 0.2, y - w * 0.22), (x - w * 0.07, y - w * 0.55), (x + w * 0.09, y - w * 0.28), (x + w * 0.24, y - w * 0.34), (x + w / 2, y), (x + w * 0.2, y + w * 0.08), (x - w * 0.24, y + w * 0.09)]  # fmt: skip
    plate(q, ch, shape, z0, z1, 0.1)
    for i, (dx, high, broad, roof) in enumerate(towers):
        tower(q, ch, x + dx, y, high, broad, roof, z0, z1, z1 + 0.04 if ch == "Glow" and z0 > 0.5 else 0.30, seed + i)


def sky(q):
    left = [(-19.6, -4.2)]
    outline = left
    for k in range(3):
        a, b = side(k, 0, 0, HINGE), side(k, 1, 0, HINGE)
        outline += a + b[::-1]
    outline += [p for p in side(3, 0, 0, 1, 40) if p[0] <= 19.6 and p[1] < -5.0]
    outline += list(BREAK[::-1])
    outline += [(x, y - 0.4) for x, y in ARCH_LINE[::-1] if -18.4 <= x <= 19.0]
    outline += [(-19.8, 7.6)]
    outline = [p for i, p in enumerate(outline) if i == 0 or math.dist(p, outline[i - 1]) > 0.12]
    sheet(q, outline, -1.9, -1.6)
    moon(q)
    rnd_ = random.Random(11)
    for x, y in (
        (-15.5, 8.4),
        (-11.0, 5.8),
        (-6.2, 10.0),
        (-13.4, 1.6),
        (0.4, 9.4),
        (3.0, -0.4),
        (16.2, 6.2),
        (16.8, -1.6),
        (-1.6, 7.8),
        (-9.0, 8.2),
        (13.6, 8.2),
        (2.2, 4.4),
    ):
        if within(outline, x, y):
            star(q, x, y, rnd_.uniform(0.32, 0.72))
    for _ in range(40):
        x, y = rnd_.uniform(-17, 17), rnd_.uniform(0, 10)
        if y < arch_y(x) - 3 and within(outline, x, y) and math.dist((x, y), MOON[:2]) > MOON[2] + 1:
            plate(q, "Glow", disc(x, y, 0.16, 4), -1.45, -1.36, 0.01)
    # far cloud over the horizon
    for i, (x, y, long, high) in enumerate(((-18.0, -2.4, 5, 0.9), (5.6, -1.4, 11, 1.1), (11.0, -4.4, 6, 0.9), (-4.6, -7.6, 6, 0.8), (13.0, 0.6, 7, 0.55))):  # fmt: skip
        cloud(q, x, y, long, high, -0.52, -0.3, i)
    # far islands behind the city
    islet(q, -15.6, 0.0, 3.6, ((-0.6, 1.7, 0.7, 1.4), (0.7, 1.0, 0.55, 1.0)), -0.1, 0.28, "Glow", 60)
    islet(q, 17.0, -2.4, 2.6, ((0.0, 1.0, 0.6, 1.0),), -0.1, 0.28, "Glow", 63)
    city(q)
    islet(q, -17.6, -3.0, 3.4, ((0.1, 2.0, 0.9, 1.8),), 0.56, 1.18, "Glow", 70)
    islet(q, 8.8, -5.2, 4.4, ((-0.8, 1.5, 0.8, 1.5), (0.7, 2.4, 1.0, 2.0)), 0.6, 1.18, "Glow", 74)
    # near cloud that drifts in front of the city's rock
    cloud(q, -5.6, -6.6, 7.0, 0.8, 2.16, 2.3, 8)
    cloud(q, 7.6, -6.6, 5.0, 0.5, 2.16, 2.3, 9)
    # what holds the near cloud and the islands: glass rods into the pane
    for x, y, z in (
        (-5.6, -6.4, 2.2),
        (7.6, -6.5, 2.2),
        (-5.0, -5.0, 1.0),
        (-17.6, -3.2, 0.8),
        (8.8, -5.4, 0.8),
        (-15.6, 0.0, 0.1),
        (17.0, -2.6, 0.1),
    ):
        spun(q, "Hardware", (x, y, -1.7), (x, y, z), [(0, 0.16), (1, 0.16)], 5)
    # the underside: the same night, with a small moon and a handful of stars
    plate(q, "Glow", disc(MOON[0], MOON[1], 3.6, 40), -2.3, -1.88, 0.05)
    rnd_ = random.Random(23)
    for x, y in (
        (-13, 4),
        (-7, -3),
        (-2, 7),
        (6, -5),
        (15, 2),
        (-6, 8.5),
        (-10, 1),
        (0, 1.5),
        (-4, -7),
        (6, 8),
        (10, -8),
        (-17, 0),
        (2, -2),
        (-18, -5),
        (12, -3),
        (-8, -6),
    ):
        if all(within(outline, x + d, y) and within(outline, x, y + d) for d in (-0.9, 0.9)):
            star(q, x, y, rnd_.uniform(0.3, 0.7), -2.2, -1.88)


# ---------------------------------------------------------------- the root
def zring(q, ch, at, z0, z1, r0, r1, c=0.16, sides=48):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [
            [(at[0] + math.cos(TAU * i / sides) * r, at[1] + math.sin(TAU * i / sides) * r, z) for i in range(sides)]
            for z, r in prof + prof[:1]
        ],
        False,
    )


ROSE = (-22.4, 1.0)


def root(p):
    cx, cy = ROSE
    # a heavy hinge: a foot plate on the mech, fork cheeks, and a pin through five great knuckles
    p.slab("Primary", frame((-30, 0, 0), Y, Z), box(-6.4, -4.4, 7.4, 4.4, 1.6), 1.1, 0.3)
    for y in (-5.0, 6.0):
        for z in (-3.0, 3.0):
            p.bolt(frame((-28.9, y, z), Y, Z), 0, 0, 0, 0.6)
    spun(p, "Hardware", (-28.0, -7.4, 0), (-28.0, 9.0, 0), [(0, 1.0), (1, 1.0)], 14)
    for i, y in enumerate((-6.0, -2.7, 0.6, 3.9, 7.2)):
        r = 1.95 if i % 2 == 0 else 1.7
        ch = "Primary" if i % 2 == 0 else "Hardware"
        spun(p, ch, (-28.0, y - 1.45, 0), (-28.0, y + 1.45, 0), [(0, r * 0.75), (0.12, r), (0.88, r), (1, r * 0.75)], 18)
        for k in (-1, 1):
            spun(p, "Detail", (-28.0, y + k * 0.95, 0), (-28.0, y + k * 1.2, 0), [(0, r * 1.06), (1, r * 1.06)], 18)
        if i % 2 == 0:  # cheeks to the foot plate
            plate(p, "Primary", [(-29.2, y - 1.3), (-27.6, y - 1.1), (-27.6, y + 1.1), (-29.2, y + 1.3)], -2.4, 2.4, 0.3)
        else:  # arms into the rose
            for z in (-1.7, 1.7):
                plate(p, "Primary", [(-28.0, y - 0.8), (-25.6, y - 0.55), (-25.6, y + 0.55), (-28.0, y + 0.8)], z - 0.5, z + 0.5, 0.2)
    for y, d in ((-7.4, -1), (9.0, 1)):
        spun(p, "Accent", (-28.0, y, 0), (-28.0, y + d * 0.8, 0), [(0, 1.2), (0.5, 1.0), (1, 0.3)], 8)
    # the rose window: a duct with stone ribs, light deep inside
    zring(p, "Primary", ROSE, -3.1, 3.1, 4.5, 6.0, 0.4)
    for s in (-1, 1):
        zring(p, "Primary", ROSE, s * 3.0 - 0.45, s * 3.0 + 0.45, 4.9, 5.6, 0.2)
    zring(p, "Detail", ROSE, 3.35, 3.55, 5.65, 5.85, 0.07)
    zring(p, "Primary", ROSE, 3.35, 3.65, 4.6, 4.95, 0.1)
    zring(p, "Red", ROSE, -3.6, -3.3, 5.0, 5.3, 0.08)
    zring(p, "Glow", ROSE, -0.7, 0.3, 1.3, 4.55, 0.05)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        e = lambda r, da=0.0, z=1.7: V2(cx + math.cos(a + da) * r, cy + math.sin(a + da) * r, z)
        for z in (2.3, -2.3):
            pipe(
                p,
                "Primary",
                [e(1.5, 0, z), e(2.9, -0.3, z), e(4.15, -0.17, z), e(4.75, 0, z), e(4.15, 0.17, z), e(2.9, 0.3, z), e(1.5, 0, z)],
                0.33,
                7,
                2,
            )
        pipe(p, "Detail", [e(1.6, 0, 2.6), e(2.9, -0.3, 2.6), e(4.15, -0.17, 2.6), e(4.75, 0, 2.6)], 0.1, 5, 2)
        pipe(p, "Hardware", [e(1.2, 0.39, 1.0), e(4.6, 0.39, 1.0)], 0.24, 6, 1)
    for i in range(16):
        a = TAU * i / 16
        p.bolt(frame((cx + math.cos(a) * 5.25, cy + math.sin(a) * 5.25, 3.45), X, Y), 0, 0, 0, 0.26)
    zring(p, "Primary", ROSE, -2.6, 2.7, 0.0001, 1.65, 0.25, 32)
    zring(p, "Detail", ROSE, 2.65, 2.95, 1.1, 1.4, 0.08, 32)
    spun(p, "Glow", (cx, cy, 2.9), (cx, cy, 4.2), [(0, 0.85), (0.5, 0.7), (1, 0.1)], 6)
    # spandrels that tie the rose into the arch and the first lancet
    for pts in (
        [(-27.0, 5.2), (-24.8, 8.2), (-20.0, 10.4), (-18.0, 10.2), (-18.6, 6.6), (-19.6, 5.6), (-23, 7.0)],
        [(-26.6, -3.4), (-24.6, -5.4), (-19.4, -5.2), (-16.6, -3.2), (-18.2, -0.6), (-19.6, -3.0), (-23, -4.6)],
    ):
        plate(p, "Primary", pts, -1.9, 1.9, 0.5)
        mx = sum(a for a, _ in pts) / len(pts)
        my = sum(b for _, b in pts) / len(pts)
        for s in (-1, 1):
            pipe(p, "Detail", [V2(a + (mx - a) * 0.16, b + (my - b) * 0.16, s * 1.95) for a, b in [*pts, pts[0]]], 0.15, 5, 1)
    boss(p, -19.4, 9.2, 1.2, 2.3)
    boss(p, -18.6, -3.4, 1.2, 2.3)
    # lift jets that hang under two of the notches
    for x, y in (NOTCH[1], NOTCH[2]):
        spun(p, "Hardware", (x, y, -2.4), (x, y, -4.4), [(0, 1.0), (0.3, 1.5), (0.75, 1.3), (1, 1.75)], 20)
        spun(p, "Red", (x, y, -4.1), (x, y, -4.55), [(0, 1.85), (1, 1.8)], 20)
        spun(p, "Glow", (x, y, -4.5), (x, y, -4.66), [(0, 1.3), (1, 1.3)], 18)


# ---------------------------------------------------------------- the shards
# Long slivers that all point the way the wing sweeps: the last window, broken along its flow.
SHARDS = (
    ((19.9, 4.9), (25.2, 0.2), (23.8, -2.9), (21.2, 1.4)),
    ((19.4, -0.6), (23.0, -2.4), (26.4, -9.0), (21.0, -4.8)),
    ((18.4, -5.8), (22.0, -6.6), (26.4, -12.0), (20.0, -8.6)),
    ((25.4, -0.6), (27.8, -4.2), (28.8, -10.2), (25.6, -4.6)),
    ((24.6, -7.0), (27.8, -9.2), (29.6, -13.6), (26.4, -11.0)),
)
# The stretch of the arch that some shards still carry (from x, to x), and of the last lancet's side (from t, to t).
CARRIES = {0: ((20.8, 23.8), None), 2: (None, (0.55, 0.74)), 3: ((25.6, 28.0), None), 4: ((28.6, 29.5), (0.82, 0.99))}
# How high each one hangs.
HANG = (0.5, -0.5, 0.9, -0.2, -0.6)


def shards(q):
    for i, pts in enumerate(SHARDS):
        z = HANG[i]
        sheet(q, list(pts), -1.9, -1.6, 0.8)
        loop = [*pts, pts[0]]
        for a, b in zip(loop, loop[1:]):  # lead that still holds the glass
            pipe(q, "Detail", [V2(*a, -1.55), V2(*b, -1.55)], 0.13, 5, 1)
        # the copies that don't line up: a cyan edge pushed one way and a magenta edge the other
        for ch, dx, dy, lift, edges in (("Accent", -0.42, 0.42, -0.7, (0, 1)), ("Red", 0.42, -0.42, -2.2, (2, 3))):
            for k in edges:
                a, b = loop[k], loop[k + 1]
                pipe(q, ch, [V2(a[0] + dx, a[1] + dy, lift), V2(b[0] + dx, b[1] + dy, lift)], 0.13, 5, 1)
        span, edge = CARRIES.get(i, (None, None))
        if span:
            line = [(x, arch_y(x)) for x in [span[0] + (span[1] - span[0]) * k / 10 for k in range(11)]]
            w = 1.0 - 0.6 * (span[0] - 20) / 10
            mould(q, line, (w, w * 0.55), 1.2, 0.2 + z, faces=(1,))
            mould(q, line, (w, w * 0.55), 0.8, 0.2 - z, faces=(-1,), edge=False)
            post(q, *line[5], 0.22, 1.6)
        if edge:
            line = side(3, 0, *edge, 10)
            mould(q, line, (0.62, 0.4), 0.9, -0.2 + z, faces=(1,))
            post(q, *line[5], 0.2, 1.6)
        if i == 4:
            finial(q, (29.3, -12.6), (0.15, -1.0), 2.3, 0.6)
    # what is left of the world in them
    islet(q, 22.4, -4.0, 2.0, ((-0.1, 0.8, 0.5, 0.9),), -1.0, -0.4, "Hardware", 80)
    for x, y in ((22.0, 1.6), (26.8, -4.4), (21.8, -7.4), (27.8, -10.6)):
        spun(q, "Hardware", (x, y, -1.7), (x, y, -1.5), [(0, 0.1), (1, 0.1)], 4)
        star(q, x, y, 0.45)
    # splinters of glass between them
    for x, y, s_, z in (
        (24.8, 2.4, 0.9, -1.2),
        (28.4, -2.4, 0.7, -1.4),
        (18.9, -2.0, 0.55, -0.6),
        (29.2, -7.4, 0.55, -0.9),
        (23.0, -11.6, 0.8, -1.2),
    ):
        spun(q, "Accent", (x, y, z), (x + s_ * 1.0, y - s_ * 1.4, z + 0.5), [(0, 0.02), (0.35, s_ * 0.3), (1, 0.02)], 4)


def build():
    b = Remake("ForbiddenWing", (60, 30, 10), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    root(p)
    sky(p)
    great_arch(p)
    bones(p)
    lancets(p)
    shards(b.node("shards", soft=0))
    b.spots.update(
        sky=[list(s) for s in SKY],
        layers=[list(s) for s in LAYERS],
        horizon=HORIZON,
        moon=list(MOON),
        arch=[list(a) for a in ARCH_LINE],
        shards=[[list(a) for a in s] for s in SHARDS],
        hang=list(HANG),
        rose=list(ROSE),
        jets=[list(NOTCH[1]), list(NOTCH[2])],
    )
    b.shine = dict(
        Primary=(0.72, 0.38), Secondary=(0.2, 0.7), Accent=(0.5, 0.35), Red=(0.45, 0.4), Detail=(0.85, 0.34), Hardware=(0.35, 0.68)
    )
    return b
