"""Set Faultline: a column of rock layers, cut by a fault. The two halves slide past each other, and it rolls on two millstones.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect. Each half has a paint
channel of its own, Primary on one side of the fault and Secondary on the other, so that the game can slide them.

Repaired on 2026-12-24: fewer and thicker layers in an iron frame, where each half hangs on ribs of its own, a second crack that
lights up the front, a knee guard, pistons and hoses as on the landing gear of a plane, and a bolted drum at the hip.
References: "Four wheels on one frame" by Panagiotis Liberopoulos and "A stone wheel on an axle with bolted bearings" by David
Jackmanson, both CC BY 2.0."""

import numpy as np

from kit.fine import blend, dirty, stains
from kit.remake import *  # noqa: F403
from kit.scratch import share, wander

GRADE = "Cataclysm"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 10400
SAND = "#b39a78"
STEEL = "#5d6157"
RUST = "#8a5a3c"
CLAY = "#3c3430"
# Void is the black of the joints, and Copper the darker iron of the frame. Both are shades of the Hardware paint.
PAINTS = dict(Primary=SAND, Secondary=SAND, Accent=STEEL, Hardware=STEEL, Copper="#3a3d37", Void="#191a18", Detail=RUST)
GLOW = "#dcff8c"
MATERIALS = {"Primary": "Slate", "Secondary": "Slate", "Detail": "Slate"}


def of(piece, *colors):
    return [(kind + piece, colors) for kind in ("", "keep", "trim")]


MESHES = {
    "Primary.Thigh": of("thigh", "Primary"),
    "Secondary.Thigh": of("thigh", "Secondary"),
    "Accent.Thigh": of("thigh", "Accent"),
    "Hardware.Thigh": of("thigh", "Hardware", "Copper", "Void"),
    "Glow.Thigh": of("thigh", "Glow"),
    "Detail.Thigh": of("thigh", "Detail"),
    "Primary.Shin": of("shin", "Primary"),
    "Secondary.Shin": of("shin", "Secondary"),
    "Hardware.Shin": of("shin", "Hardware", "Copper", "Void", "Accent"),
    "Glow.Shin": of("shin", "Glow"),
    "Glow.Wheels1": of("wheels1", "Glow"),
    "Secondary.Wheels1": of("wheels1", "Secondary"),
    "Glow.Wheels2": of("wheels2", "Glow"),
    "Secondary.Wheels2": of("wheels2", "Secondary"),
    "Hardware.Foot": of("foot", "Hardware", "Copper", "Void", "Accent"),
}

V = Vector
KNEE, ANKLE = V((0, 2.4, 1.0)), V((0, -1.6, -14.6))
AXLES = (-3.94, 3.94)
# How wide the fault stands open in the middle of its slide, and how far the halves have slid. src/shared/CalmScenes.luau has the
# same numbers.
GAP, SLID = 0.39, 0.125
# How far apart the layers lie, so that the iron plates show between them, and how wide the crack in the front is.
SEAM, CRACK = 0.56, 0.8
# Where each layer ends below, and its color, from the top down. The shades below read it.
seams = []


def rock(point, _facing):
    """The color of the layer that this point belongs to, with stains. The millstones are grey."""
    stain = 0.62 + 0.45 * wander(point, 0.7)
    if point.z < -15.5:
        color = "#6f6a62"
        ground = math.hypot(min(abs(point.y - axle) for axle in AXLES), point.z + 20.9)
        stain *= 1 if ground > 1.5 else 0.6
    else:
        color = next((color for low, color in seams if point.z > low), seams[-1][1])
    return tuple(c * min(1, stain) for c in share(color, SAND))


SHADES = {"Primary": rock, "Secondary": rock}


def fine_rock(points, _facing, _base):
    """The layers close up: soot and rust in ragged stains."""
    lows, shares = np.array([low for low, _ in seams]), np.array([share(color, SAND) for _, color in seams])
    which = np.minimum((points[:, 2, None] <= lows).sum(1), len(lows) - 1)
    stone = points[:, 2] < -15.5
    found = np.where(stone[:, None], share("#6f6a62", SAND), shares[which])
    return blend(found, share("#3b2c22", SAND), stains(points, 0.7) * 0.7)


FINE = {
    "Primary": (fine_rock, 12000),
    "Secondary.Thigh": (fine_rock, 12000),
    "Secondary.Shin": (fine_rock, 12000),
    "Secondary.Wheels1": (fine_rock, 7000),
    "Secondary.Wheels2": (fine_rock, 7000),
    "Detail": (dirty(share("#3b2c22", RUST), 0.7, 0.6), 3000),
}


# The rock.


class Column:
    """Flat layers of rock, split by a slanting fault. `at` is where it cuts and `lean` how it slants. `zig` is where the second
    crack runs, which only splits the half in front."""

    def __init__(self, top, bottom, middle, wide, deep, at, lean, taper, zig, layers, seed):
        self.top, self.bottom, self.middle, self.wide, self.deep, self.at, self.lean = top, bottom, middle, wide, deep, at, lean
        self.taper, self.zig, self.layers, self.seed = taper, zig, layers, seed

    def size(self, z):
        return self.taper((self.top - z) / (self.top - self.bottom))

    def fault(self, z):
        return self.middle(z) + self.at + self.lean * (z - (self.top + self.bottom) / 2)

    def crack(self, z):
        t = min(max((self.top - z) / (self.top - self.bottom), 0), 1) * (len(self.zig) - 1)
        i = min(int(t), len(self.zig) - 2)
        return self.zig[i] + (self.zig[i + 1] - self.zig[i]) * (t - i)

    def side(self, z, y):
        """How far the rock reaches to the side here."""
        t = min(abs(y - self.middle(z)) / (self.deep * self.size(z)), 0.99)
        return self.wide * self.size(z) * (1 - t**3) ** (1 / 3)

    def front(self, z, x):
        """How far it reaches forward and back here, counted from its middle."""
        t = min(abs(x) / (self.wide * self.size(z)), 0.99)
        return self.deep * self.size(z) * (1 - t**3) ** (1 / 3)

    def outline(self, z, k=1.0, dice=None, points=12):
        made = []
        for i in range(points):
            a = TAU * i / points
            x, y = math.cos(a), math.sin(a)
            r = (abs(x) ** 3 + abs(y) ** 3) ** (-1 / 3) * self.size(z) * k * (dice.uniform(0.9, 1.05) if dice else 1)
            made.append((x * r * self.wide, self.middle(z) + y * r * self.deep, frozenset(), i))
        return made


def cut(points, keeps, tag):
    """The side of an outline where `keeps` is above 0. The new corners remember which cut made them."""
    made = []
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        u, v = keeps(p[0], p[1]), keeps(q[0], q[1])
        if u > 0:
            made.append(p)
        if u * v < 0:
            t = u / (u - v)
            made.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, (p[2] & q[2]) | {tag}, None))
    return made


def halves(c, z, outline, room=0.32, crack=CRACK / 2):
    """The outline in three pieces: right and left of the front crack, and behind the fault."""
    at, x0 = c.fault(z), c.crack(z)
    ahead = cut(outline, lambda x, y: y - at - 0.22 * x - room, "fault")
    behind = cut(outline, lambda x, y: at + 0.22 * x - y - room, "fault")
    made = [(1, 0, behind, -1)]
    if crack is None:
        return [*made, (0, 0, ahead, 1)]
    for s in (1, -1):
        made.append((0, s, cut(ahead, lambda x, _y, s=s: s * (x - x0) - crack, "crack"), 1))
    return made


def column(k, c):
    dice = random.Random(c.seed)
    long = math.hypot(1, c.lean)
    slide = V((0, c.lean * SLID / long * 0.5 + GAP, SLID / long * 0.5 - c.lean * GAP * 0.3))
    high = (c.top - c.bottom + SEAM) / len(c.layers)
    for i, (main, thin) in enumerate(c.layers):
        z1 = c.top - i * high
        z0 = z1 - high + SEAM
        zm, zs = (z0 + z1) / 2, z0 + (z1 - z0) * dice.uniform(0.28, 0.38)
        shape = c.outline(zm, 1.0, dice)
        # Rows of corners from the bottom up. The thin layer at the foot of each block sits a step further in or out.
        step = 0.93 if i % 2 else 1.05
        rows = [(z0, 0.93 * step), (zs - 0.05, step), (zs + 0.05, 0.99), (z1 - 0.32, 1.02), (z1, 0.93)]
        off = [[dice.uniform(-0.03, 0.03) for _ in shape] for _ in rows]
        # Corners that broke off at the top.
        broken = {j: dice.uniform(0.35, 0.9) for j in range(len(shape)) if dice.random() < 0.36}
        for _half, s, points, way in halves(c, zm, shape):
            if len(points) < 3:
                continue
            rings = []
            for row, (z, wide) in enumerate(rows):
                ring = []
                for x, y, tags, j in points:
                    rough = 1 + (off[row][j] if j is not None else 0)
                    top = row > 2 and j in broken
                    much = wide * rough * (0.95 if top else 1)
                    zz = z - (broken[j] * (1 if row == 4 else 0.75) if top else 0)
                    x, y = x * much, c.middle(zm) + (y - c.middle(zm)) * much
                    if "crack" in tags:
                        x = c.crack(zz) + s * CRACK / 2
                    if "fault" in tags:
                        y = c.fault(zz) + 0.22 * x + way * 0.32
                    ring.append((x, y, zz))
                rings.append(ring)
            k.loft("Primary" if way > 0 else "Secondary", Matrix.Translation(slide * way), rings)
        seams.append((zs, main))
        seams.append((z0 - SEAM / 2, thin))


def plates(k, c, ends):
    """Iron plates between the layers. Each half rests on plates of its own, and the crack in the front runs on over them."""
    high = (c.top - c.bottom + SEAM) / len(c.layers)
    spots = [(c.top - i * high + SEAM / 2, 0.3, 0.965) for i in range(1, len(c.layers))]
    for z, thick, wide in [*spots, *ends]:
        for _, _, points, _ in halves(c, z, c.outline(z, wide), 0.95 if thick < 0.4 else 0.4, None):
            k.loft("Copper", FLAT, [[(x, y, z + side) for x, y, *_ in points] for side in (-thick / 2, thick / 2)])
    return [z for z, _, _ in spots]


def nut(p, at, out, r=0.3, ch="Void", high=0.3):
    at, out = V(at), V(out).normalized()
    spun(p, ch, at - out * 0.1, at + out * high, [(0, r), (1, r * 0.86)], 6)


def rib(k, m, c, x, way, zs, high, reach_=None):
    """An iron rib down the side of one half: a flat bar with a spine, a clamp at each plate, and a bolted foot at both ends.
    `high` is where it meets the joint above, and `reach_` how far out that joint is."""
    foot = c.bottom - 0.3

    def spot(z):
        inside = min(max(z, c.bottom), c.top)
        y0, reach = c.middle(inside), c.deep * c.size(inside) * 0.84
        y = c.fault(inside) + 0.22 * x * c.wide * 0.9 + way * 1.95
        y = min(y, y0 + reach) if way > 0 else max(y, y0 - reach)
        return V((x * (c.side(inside, y) + 0.12), y, z))

    def looks(q):
        return V((q.x / c.wide**2, (q.y - c.middle(q.z)) / c.deep**2 * 1.6, 0)).normalized()

    tip = spot(c.top)
    if reach_:
        tip = V((tip.x, tip.y, 0)).normalized() * reach_
    tip.z = high

    def bar(p, ch, count, wide, thick, lift, cut_):
        path = [tip] + [spot(c.top + 0.15 + (foot - c.top - 0.15) * i / count) for i in range(count + 1)]
        rings = []
        for q in path:
            n = looks(q)
            t = V((-n.y, n.x, 0))
            half, deep = wide / 2, thick / 2
            shape = [(-half, -deep), (half, -deep), (half, deep - cut_), (half - cut_, deep), (cut_ - half, deep), (-half, deep - cut_)] if cut_ else box(-half, -deep, half, deep)
            rings.append([q + n * (lift + v) + t * u for u, v in shape])
        p.loft(ch, FLAT, rings)

    bar(k, "Hardware", 5, 1.14, 0.64, 0, 0)
    bar(m, "Hardware", 10, 1.24, 0.76, 0, 0.18)
    bar(m, "Copper", 10, 0.5, 0.36, 0.42, 0.12)
    pads = [(spot(z), 0.9, 0.42) for z in zs] + [(spot(foot), 1.0, 0.5), (tip, 0.9, 0.4)]
    for q, wide, high in pads:
        n = looks(q)
        f = face(q + n * 0.2, V((-n.y, n.x, 0)), Z, n)
        k.loft("Void", f, [poly_at(v, box(-wide, -high, wide, high)) for v in (0, 0.42)])
        m.slab("Void", f, box(-wide - 0.05, -high - 0.05, wide + 0.05, high + 0.05), 0.46, 0.12)
        for u in (-0.6, 0.6):
            nut(m, f @ V((u, 0, 0.44)), n, 0.23, "Hardware", 0.16)


def ram(k, m, a, b, r, shows=0.5):
    """A landing gear piston: a black barrel with collars, a steel rod, clamps, and an eye at each end."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    mid = a.lerp(b, 1 - shows)
    n = (mid - a).length
    f = lambda studs: studs / n
    spun(k, "Void", a, mid, [(0, r * 0.88), (1 - f(1.1), r * 0.88), (1 - f(1.0), r * 1.16), (1 - f(0.25), r * 1.16), (1, r * 0.8)], 10)
    spun(k, "Hardware", mid - d * 0.1, b, [(0, r * 0.56), (1, r * 0.56)], 8)
    for p, t in ((m, 0.8), (k, 0.45)):
        q = mid.lerp(b, t)
        spun(p, "Copper", q - d * 0.22, q + d * 0.22, [(0, r * 0.8), (0.5, r * 0.9), (1, r * 0.8)], 8)
    q = a.lerp(mid, 0.45)
    spun(k, "Hardware", q - d * 0.3, q + d * 0.3, [(0, r * 1.06), (0.5, r * 1.14), (1, r * 1.06)], 10)
    for q in (a, b):
        spun(k, "Copper", q - V(X) * r * 0.95, q + V(X) * r * 0.95, [(0, r * 0.9), (0.5, r), (1, r * 0.9)], 10)
        for s in (-1, 1):
            nut(m, q + V(X) * s * r * 0.95, V(X) * s, r * 0.42, "Hardware", 0.18)


def hose(k, m, points, feet, r=0.3):
    """A black hose with a nut at both ends and steel clamps on the way, each with a foot at (its point, where it stands)."""
    pipe(k, "Void", points, r * 0.95, 4, 2)
    path = pipe(m, "Void", points, r, 10, 4)
    for a, b in ((path[0], path[2]), (path[-1], path[-3])):
        d = (b - a).normalized()
        spun(k, "Hardware", a - d * 0.1, a + d * 0.6, [(0, r * 1.6), (1, r * 1.45)], 6)
    for i, stand in feet:
        q, d = path[i * 4], (path[i * 4 + 1] - path[i * 4 - 1]).normalized()
        spun(k, "Hardware", q - d * 0.2, q + d * 0.2, [(0, r * 1.5), (1, r * 1.5)], 6)
        spun(m, "Hardware", q, V(stand), [(0, r * 0.7), (1, r * 0.8)], 6)


def drum(k, m, a, b, r):
    """The joint: a black drum with rims, and steel caps with bolts."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    prof = [(0, 0.8), (0.05, 1), (0.18, 1), (0.21, 0.88), (0.79, 0.88), (0.82, 1), (0.95, 1), (1, 0.8)]
    spun(k, "Void", a, b, [(t, r * w) for t, w in prof], 16)
    for end, out in ((a, -d), (b, d)):
        spun(k, "Accent", end - out * 0.1, end + out * 0.25, [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.46)], 12)
        nut(k, end + out * 0.2, out, r * 0.26, "Accent", 0.22)
        f = along(end, end + out)
        for i in range(6):
            t = TAU * i / 6 + 0.3
            nut(m, f @ V((math.cos(t) * r * 0.72, math.sin(t) * r * 0.72, -0.12)), out, r * 0.09, "Accent", 0.28)


# The three pieces.

THIGH = Column(
    19.8, 4.3, lambda z: -0.65 + 1.15 * math.sin((20 - z) / 8), 4.55, 6.2, 0.2, 0.42, lambda u: 0.82 + 0.34 * math.sin(u * 2.7) - 0.12 * u,
    (0.5, 1.0, 0.1, 0.8, -0.5, 0.3, -0.7), ((RUST, SAND), (SAND, STEEL), (RUST, CLAY), (SAND, RUST), (CLAY, SAND), (RUST, STEEL)), 4,
)  # fmt: skip
SHIN = Column(
    -2.45, -12.2, lambda z: 1.4 + 0.16 * (z + 2), 4.0, 5.4, -0.2, -0.46, lambda u: 0.95 + 0.14 * math.sin(u * 3) - 0.2 * u,
    (-0.6, 0.5, -0.4, 0.6, 0.0), ((RUST, CLAY), (SAND, RUST), (CLAY, STEEL), (RUST, SAND)), 9,
)  # fmt: skip


def shine(k, c, r):
    """The light: a core down the middle, and a jagged sheet that stands in the crack of the front half."""
    zs = [c.top + 0.1, (c.top + c.bottom) / 2, c.bottom - 0.1]
    pipe(k, "Glow", [(0, c.middle(z) - 0.1, z) for z in zs], lambda t: r * (0.88 + 0.24 * math.sin(math.pi * t)), 8, 2)
    rings = []
    count = 2 * (len(c.zig) - 1)
    for i in range(count + 1):
        z = c.top - 0.25 + (c.bottom - c.top + 0.5) * i / count
        x, y0 = c.crack(z), c.middle(z)
        near = max(y0, c.fault(z) + 0.8)
        far = max(y0 + c.front(z, x) + GAP - (0.42 if i % 2 else 0.75), near + 0.2)
        rings.append([(x - 0.32, near, z), (x + 0.32, near, z), (x + 0.27, far, z), (x - 0.27, far, z)])
    k.loft("Glow", FLAT, rings)


def thigh(k, m, n):
    c = THIGH
    # The hip: a mount plate with a ring of bolts, a ribbed drum below it, and the flange that the frame hangs from.
    spun(k, "Void", (0, 0, 24.7), (0, 0, 23.75), [(0, 4.3), (0.25, 4.6), (1, 4.6)], 22)
    spun(k, "Hardware", (0, 0, 24.85), (0, 0, 24.5), [(0, 2.1), (1, 2.3)], 14)
    spun(k, "Void", (0, 0, 25.0), (0, 0, 24.7), [(0, 1.1), (1, 1.1)], 6)
    spun(k, "Void", (0, 0, 24.0), (0, 0, 20.5), [(0, 3.3), (1, 2.7)], 12)
    spun(k, "Hardware", (0, 0, 23.0), (0, 0, 22.3), [(0, 3.6), (1, 3.6)], 16)
    spun(k, "Hardware", (0, 0, 21.0), (0, 0, 20.35), [(0, 3.85), (0.4, 4.05), (1, 4.0)], 20)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        w, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        nut(k, w * 3.45 + V((0, 0, 24.7)), Z, 0.36, "Hardware", 0.24)
        nut(m, w * 4.0 + V((0, 0, 20.68)), w, 0.2, "Void", 0.2)
    for i in range(8):  # gussets between the plate and the flange, as wide as the old cone was
        a = TAU * (i + 0.5) / 8
        w, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.slab("Copper", frame(t * 0.2, w, Z), [(2.6, 20.8), (3.75, 20.8), (4.25, 23.9), (2.6, 23.9)], 0.4, 0.08)
    # A plate with a bolt on the clamp band, on all four sides.
    for i in range(4):
        a = TAU * i / 4
        w, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        f = face(w * 3.5 + V((0, 0, 22.65)), t, Z, w)
        k.slab("Void", f, box(-0.66, -0.5, 0.66, 0.5), 0.4, 0.1)
        nut(k, f @ V((0, 0, 0.4)), w, 0.28, "Hardware", 0.2)
    spun(k, "Void", (0, 0, 20.6), (0, 0.9, 12), [(0, 1.4), (1, 1.4)], 10)
    spun(k, "Void", (0, 0.9, 12), KNEE, [(0, 1.4), (1, 1.4)], 10)
    column(k, c)
    shine(k, c, 1.95)
    zs = plates(k, c, [(c.bottom - 0.3, 0.45, 0.94)])
    # The frame: two ribs for each half.
    for x in (-1, 1):
        rib(k, m, c, x, 1, zs, 20.65, 3.85)
        rib(k, m, c, x, -1, zs, 20.65, 3.85)
    # The knee: a drum in two clamp bands that hang from the lowest plates.
    drum(k, m, KNEE - V(X) * 4, KNEE + V(X) * 4, 2.6)
    for x in (-1, 1):
        q = KNEE + V((x * 2.35, 0, 0))
        spun(k, "Hardware", q - V(X) * 0.45, q + V(X) * 0.45, [(0, 2.55), (0.5, 2.74), (1, 2.55)], 16)
        k.slab("Hardware", face((x * 2.35 - 0.45, 0, 0), Y, Z, X), [(0.2, 2.6), (4.6, 2.6), (4.2, 4.1), (-0.6, 4.1)], 0.9, 0.14)
        for y in (0.9, 3.9):
            nut(m, (x * 2.8, y, 3.5), (x, 0, 0), 0.24, "Void", 0.16)
    for i in range(3):
        a = math.radians(-150 + 60 * i)
        w = V((0, math.cos(a), math.sin(a)))
        k.slab("Hardware", face(KNEE + w * 2.15, X, w.cross(V(X)), w), box(-1.5, -0.34, 1.5, 0.34), 0.36, 0.08)
    # Two hoses down the back, from the hip to the knee, clamped to the plates.
    for x in (-1, 1):
        pts, clamps = [(x * 1.5, -3.2, 21.7), (x * 1.6, -5.1, 20.7)], []
        for j, z in enumerate(zs):
            pts.append((x * (1.75 + 0.18 * (j % 2)), c.middle(z) - c.front(z, 1.7) - 0.34, z))
            clamps.append((j + 2, (x * 1.7, c.middle(z) - c.front(z, 1.7) + 0.8, z)))
        pts += [(x * 1.6, -4.4, 3.6), (x * 1.2, 0.6, 2.5)]
        hose(k, m, pts, clamps, 0.3)
    # Chips that broke off hang around the column.
    dice = random.Random(12)
    for i, (a, z) in enumerate(((1.2, 6.9), (1.95, 12.6), (-1.05, 17.2), (-2.1, 7.4), (1.05, 15.4), (-1.95, 14.9))):
        r = dice.uniform(0.6, 1.1)
        chip = [(math.cos(TAU * m_ / 6) * r * dice.uniform(0.7, 1.2), math.sin(TAU * m_ / 6) * r * dice.uniform(0.7, 1.2)) for m_ in range(6)]
        place = Matrix.Translation((math.cos(a) * 5.0, math.sin(a) * 6.6, z)) @ Matrix.Rotation(-a, 4, "Z") @ Matrix.Rotation(0.3 * math.cos(i), 4, "X")
        n.slab("Detail", place, chip, dice.uniform(0.35, 0.7), 0.14)
    for x in (-1, 1):
        nut(n, KNEE + V((x * 4.2, 0, 1.15)), (x, 0, 0), 0.3, "Accent", 0.2)
        nut(n, (x * 2.8, 2.4, 3.55), (x, 0, 0), 0.4, "Void", 0.2)


def shin(k, m, n):
    c = SHIN
    spun(k, "Void", KNEE, (0, 0.4, -7), [(0, 1.3), (1, 1.3)], 10)
    spun(k, "Void", (0, 0.4, -7), ANKLE, [(0, 1.3), (1, 1.3)], 10)
    drum(k, m, ANKLE - V(X) * 3.4, ANKLE + V(X) * 3.4, 1.9)
    column(k, c)
    shine(k, c, 1.6)
    head, sole = c.top + 0.34, c.bottom - 0.32
    zs = plates(k, c, [(head, 0.5, 0.96), (sole, 0.5, 0.96)])
    for x in (-1, 1):
        rib(k, m, c, x, 1, zs, head)
        rib(k, m, c, x, -1, zs, head)
        # A piston behind each side, from an ear on the plate at the knee to one at the ankle.
        a, b = V((x * 4.1, -3.7, head - 0.9)), V((x * 3.3, -4.3, sole + 0.8))
        ram(k, m, a, b, 0.66, 0.46)
        k.slab("Hardware", face((x * 4.1 - 0.3, 0, 0), Y, Z, X), [(-4.2, head - 1.2), (-3.2, head - 1.2), (-0.6, head - 0.2), (-0.6, head + 0.3), (-3.7, head + 0.3), (-4.4, head - 0.4)], 0.6, 0.12)
        k.slab("Hardware", face((x * 3.3 - 0.3, 0, 0), Y, Z, X), [(-4.8, sole + 0.4), (-4.4, sole - 0.25), (-1.4, sole - 0.25), (-1.4, sole + 0.25), (-3.6, sole + 1.2), (-4.6, sole + 1.2)], 0.6, 0.12)
        # A hose down each front corner.
        pts, clamps = [(x * 2.9, 5.0, head + 0.1)], []
        for j, z in enumerate((-3.2, *zs, sole + 0.9)):
            y = c.middle(z) + c.front(z, 2.9) + 0.3
            pts.append((x * 3.05, y, z))
            if z in zs:
                clamps.append((j + 1, (x * 2.4, y - 1.1, z)))
        pts.append((x * 2.0, 2.6, sole - 0.1))
        hose(k, m, pts, clamps, 0.27)
    # The knee guard: a bent plate with a second one on it, on two arms that stand on the shin.
    around = lambda r, a: KNEE + V((0, math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r))
    turns = (-52, -28, -4, 20, 42)
    k.bent("Hardware", [around(3.2, a) for a in turns], [4.4, 6.0, 6.4, 5.6, 3.4], 0.5, X, 0.16)
    k.bent("Copper", [around(3.52, a) for a in (-44, -24, -4, 14, 30)], [2.6, 4.2, 4.6, 3.8, 2.0], 0.36, X, 0.14)
    k.bent("Void", [around(3.76, a) for a in (-30, -14, 2, 16)], [0.9, 1.5, 1.5, 0.7], 0.3, X, 0.12)
    for x in (-1, 1):
        for a, w in ((-40, 2.35), (-16, 2.7), (12, 2.6)):
            way = V((0, math.cos(math.radians(a)), math.sin(math.radians(a))))
            nut(k if a == -16 else m, KNEE + way * 3.4 + V((x * w, 0, 0)), way, 0.26, "Void", 0.24)
        k.slab("Hardware", face((x * 2.7 - 0.35, 0, 0), Y, Z, X), [(4.0, head - 0.1), (5.6, head - 0.1), (5.9, -0.4), (5.5, 0.4), (4.9, -0.6)], 0.7, 0.12)
        nut(n, (x * 3.05, 5.1, -1.3), (x, 0, 0), 0.34, "Void", 0.2)
        nut(n, ANKLE + V((x * 3.6, 0, 0.8)), (x, 0, 0), 0.24, "Accent", 0.2)


def stone(k, m):
    """A millstone with furrows on both faces. The first piece of every furrow glows."""
    grind = [(0, 3.7), (0.08, 3.95), (0.42, 4.05), (0.5, 3.85), (0.58, 4.05), (0.92, 3.95), (1, 3.7)]
    k.turned("Secondary", V(X) * -2.05, V(X) * 2.05, grind, 28)
    up, fore = V(Z), V(Y)
    for s in (1, -1):
        for i in range(8):
            a = TAU * i / 8
            out, along_ = fore * math.cos(a) + up * math.sin(a), up * math.cos(a) - fore * math.sin(a)
            for j in range(3):
                at = out * (1.6 + 0.55 * j) + along_ * (0.35 + 0.5 * j) + V(X) * s * 2.02
                ends = [at, at + out * (1.75 - 0.5 * j) + along_ * 0.1]
                if j == 0:
                    pipe(k, "Glow", ends, lambda t: 0.12 + 0.04 * t, 4, 1)
                else:
                    pipe(m, "Secondary", ends, lambda t: 0.12 + 0.04 * t, 5, 1)


def foot(k, m, n):
    fork = [(-6.2, -20.2), (-5.4, -21.9), (-3.4, -21.9), (-2.4, -20.2), (2.4, -20.2), (3.4, -21.9), (5.4, -21.9), (6.2, -20.2)]
    fork += [(4.8, -17.2), (1.6, -15.4), (0.6, -12.8), (-3.6, -12.8), (-4.6, -15.6)]
    panel = [(-2.6, -18.9), (2.4, -18.9), (3.6, -17.5), (0.9, -16.2), (-3.3, -16.2), (-3.9, -17.4)]
    # The left fork looks the other way, with an ear behind that holds the ankle.
    other = fork[:8] + [(4.8, -17.2), (3.5, -15.9), (3.5, -13.5), (2.8, -12.8), (-3.6, -12.8), (-4.6, -15.6)]
    for s in (1, -1):
        side = frame((s * 2.5, 0, 0), V(Y) * s, Z)
        k.slab("Hardware", side, fork if s > 0 else other, 1.0, 0.25)
        # A second plate on the fork, a rim around the ankle, and bearings with bolted caps for the axles.
        f = side @ Matrix.Translation((0, 0, 0.94))
        k.slab("Copper", f, panel, 0.3, 0.12)
        spun(k, "Hardware", (s * 3.4, ANKLE.y, ANKLE.z), (s * 3.75, ANKLE.y, ANKLE.z), [(0, 1.35), (1, 1.2)], 14)
        for y, z in panel:
            nut(m, (s * 3.7, s * (y * 0.84 - 0.05), -17.6 + (z + 17.6) * 0.7), (s, 0, 0), 0.2, "Void", 0.16)
        for y in AXLES:
            hub = V((s * 3.4, y, -20.9))
            spun(k, "Copper", hub, hub + V(X) * s * 0.4, [(0, 1.45), (1, 1.25)], 14)
            spun(k, "Void", (s * 3.54, y, -20.9), (s * 4.1, y, -20.9), [(0, 0.95), (0.5, 0.95), (0.7, 0.6), (1, 0.5)], 6)
            spun(k, "Void", (0, y, -20.9), (s * 2.4, y, -20.9), [(0, 1.2), (1, 1.2)], 10)
            for a in (0.8, 2.35, 3.9, 5.5):
                nut(m, hub + V((s * 0.3, math.cos(a) * 1.18, math.sin(a) * 1.18)), (s, 0, 0), 0.16, "Hardware", 0.2)
        # The scrapers in front and behind, just off the stone, on brackets that stand on the fork.
        out, down = V((0, s * 0.62, 0.785)).normalized(), V((0, s * 0.785, -0.62)).normalized()
        hub = V((0, s * AXLES[1], -20.9))
        f = face(hub + out * 4.22, X, down, out)
        k.slab("Void", f, box(-3.0, -1.15, 3.0, 1.15, 0.35), 0.6, 0.18)
        for x in (-1, 1):
            nut(n, f @ V((x * 1.6, 0, 0.6)), out, 0.4, "Hardware", 0.24)
            k.loft("Copper", Matrix.Translation((x * 2.72, 0, 0)), [[(u, *(hub + out * r + down * t).yz) for r, t in ((3.0, -1.5), (3.0, 0.6), (4.4, 0.8), (4.4, -0.8))] for u in (-0.32, 0.32)])


def build():
    b = Remake("CataclysmSkateLeg", (12, 16, 50), PAINTS, MESHES)
    seams.clear()
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node(f"keep{name}", soft=0), b.node(f"trim{name}", soft=0, ornament=True), b.node(name, soft=0))
    for i, y in enumerate(AXLES):
        at = (0, y, -20.9)
        stone(b.node(f"keepwheels{i + 1}", at=at, soft=0), b.node(f"trimwheels{i + 1}", at=at, soft=0, ornament=True))
        # One plain furrow, or the far model would keep the ones for close up, torn to shards.
        nut(b.node(f"wheels{i + 1}", at=at, soft=0), (2.0, 0, 2.9), X, 0.16, "Secondary", 0.1)
    return b
