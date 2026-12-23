"""Cataclysm wheel, "Ruin Roller", Firestorm. A compactor wheel whose rim has burst: seven ragged blocks of it, with their cleats,
bolts and bent reinforcing rods, hang loose where they were, and a whirl of pink and yellow fire twists between them and the broken hub
and holds them in a circle. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#2f3152",
    Secondary="#b81f55",
    Accent="#f2b21d",
    Hardware="#17141d",
    Detail="#b9bdca",
    Copper="#9a5a3c",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow.LawA": [("flames", None)],
    "Glow": [("*", ("Glow",))],
    "Primary.HaloA": [("blockA*", None)],
    "Primary.HaloB": [("blockB*", None)],
    "Accent": [("*", ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Copper"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000
# The flame blades: so many in each of the two layers, where the layers are along the axle, and how hard they wind.
BLADES, LAYERS, WIND = 4, (1.6, -1.6), 2.0


def blade_angle(k, layer, r):
    """Where the middle of a flame blade is, so far from the axle."""
    return TAU * (k + 0.5 * layer) / BLADES + WIND * math.log(r / 3.0) + 0.4


def fire(point, _facing):
    """Pink melt with yellow spots."""
    n = noise.noise(point * 0.75)
    hot = min(1, max(0, 0.35 + 1.6 * n))
    return tuple(c + (h - c) * hot for c, h in zip(linear("#f03064"), linear("#ff8440")))


def blade_fire(point, _facing):
    """A flame blade: pink, with a yellow leading edge and a yellow root."""
    r = max(3.0, math.hypot(point.y, point.z))
    layer = 0 if point.x > 0 else 1
    a = math.atan2(point.z, point.y)
    off = min((math.remainder(a - blade_angle(k, layer, r), TAU) for k in range(BLADES)), key=abs) * r
    yellow = min(1, max(0, -off * 2.2 - 0.3) + max(0, (4.0 - r) / 1.2))
    return tuple(c + (h - c) * yellow for c, h in zip(linear("#b02450"), linear("#f07040")))


SHADES = {"Glow": fire, "Glow.LawA": blade_fire}


def flames(q):
    """Curved tongues of fire that wind out of the hub into the ring of blocks, in two layers."""
    for layer, x in enumerate(LAYERS):
        for k in range(BLADES):
            rings, steps = [], 18
            for i in range(steps + 1):
                t = i / steps
                r = 3.0 + (6.8 - 0.8 * layer) * t
                a = blade_angle(k, layer, r)
                mid = W(a, r, x)
                along_ = W(blade_angle(k, layer, r + 0.2), r + 0.2, x) - mid
                side_ = Vector((0, -along_.z, along_.y)).normalized()
                wide = 0.08 + 0.55 * math.sin(math.pi * min(1, t * 0.85 + 0.1)) ** 1.4 * (1 - 0.5 * t)
                thick = Vector((0.16 * (1 - 0.6 * t), 0, 0))
                rings.append([tuple(v) for v in (mid + side_ * wide, mid + thick, mid - side_ * wide, mid - thick)])
            q.loft("Glow", FLAT, rings)


# Where each block of the rim is: the angle of its middle and how much of the circle it takes, in degrees.
SPANS = (45, 31, 41, 27, 47, 33, 36)
# How each block hangs crooked: in or out, to a side, turned about its own middle (degrees) and tipped (degrees).
HANG = (
    (-0.1, 0.3, 7, -3),
    (-0.55, -0.35, -9, 6),
    (0.0, -0.2, 5, 2),
    (-0.7, 0.3, 11, -7),
    (-0.15, -0.3, -6, 3),
    (-0.6, 0.35, -11, -5),
    (-0.2, 0.0, 8, 5),
)
GAP = (360 - sum(SPANS)) / len(SPANS)


def W(a, r, x=0):
    """A spot on the wheel: angle around the axle (a quarter turn is up), distance from it, place along it."""
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=72):
    """A ring around the axle from (x, r) points."""
    q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)


def side(a, r, x, s):
    """A plane on a face of the wheel, looking out along s: its first axis runs around, its second away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def broken(q, ch, section, a0, a1, rough, d, n=9):
    """A curved piece of the rim whose two ends are torn: every point of the end rings stops somewhere else."""
    torn = [(d.uniform(-rough, rough), d.uniform(-rough, rough)) for _ in section]
    rings = []
    for k in range(n + 1):
        ring_ = []
        for (x, r), (j0, j1) in zip(section, torn):
            lo, hi = a0 + j0, a1 + j1
            ring_.append(tuple(W(lo + (hi - lo) * k / n, r, x)))
        rings.append(ring_)
    q.loft(ch, FLAT, rings)
    return torn


def cleat(q, a, x, lean, size=1.0):
    """A compactor's tooth: a yellow base welded on, and a chisel of bright steel on it."""
    e, t = W(a, 1), W(a + math.pi / 2, 1)
    at = e * 10.55 + Vector((x, 0, 0))

    def ring_(up, along_, wide, shift=0.0):
        return [
            tuple(at + e * up + t * (u * along_ + shift) + Vector((v * wide + u * lean, 0, 0)))
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]

    q.loft(
        "Accent", FLAT, [ring_(-0.1, 0.72 * size, 0.85 * size), ring_(0.35, 0.68 * size, 0.8 * size), ring_(0.55, 0.52 * size, 0.62 * size)]
    )
    q.loft(
        "Detail",
        FLAT,
        [ring_(0.45, 0.46 * size, 0.55 * size), ring_(0.95, 0.34 * size, 0.5 * size, 0.08), ring_(1.38, 0.09, 0.34 * size, 0.2)],
    )


def block(q, i, mid, span, d):
    """One piece of the burst rim: the casing with its cleats, a molten seam, the bolted rim flange and armor on both sides."""
    a0, a1 = mid - span / 2, mid + span / 2
    broken(
        q,
        "Primary",
        [(-3.1, 9.25), (-3.75, 9.6), (-3.75, 10.4), (-3.1, 10.75), (0, 10.9), (3.1, 10.75), (3.75, 10.4), (3.75, 9.6), (3.1, 9.25)],
        a0,
        a1,
        0.075,
        d,
    )
    # the molten seam where the casing is torn off its rim, and the melt in both broken ends
    broken(q, "Glow", [(-2.9, 8.9), (-3.0, 9.3), (3.0, 9.3), (2.9, 8.9)], a0 + 0.035, a1 - 0.035, 0.03, d)
    broken(q, "Glow", [(-1.7, 9.5), (-1.3, 10.25), (0.4, 10.45), (1.9, 10.0), (1.4, 9.4)], a0 + 0.012, a1 - 0.012, 0.05, d, 6)
    broken(q, "Hardware", [(-2.6, 7.95), (-3.25, 8.3), (-3.25, 9.0), (3.25, 9.0), (3.25, 8.3), (2.6, 7.95)], a0 + 0.05, a1 - 0.05, 0.05, d)
    inner = a1 - a0 - 0.2
    for s in (1, -1):
        # a side plate in the set's pink, edged in yellow, with bolts
        f = lambda a, r, x=3.72: W(a, r, s * x)
        steps = 8
        out = [f(a0 + 0.1 + inner * k / steps, 10.3) for k in range(steps + 1)]
        low = [f(a0 + 0.1 + inner * k / steps, 9.62) for k in range(steps + 1)]
        q.loft(
            "Secondary",
            FLAT,
            [[tuple(p), tuple(p + Vector((s * 0.34, 0, 0))), tuple(r + Vector((s * 0.34, 0, 0))), tuple(r)] for p, r in zip(out, low)],
        )
        for r in (9.56, 10.36):
            pipe(q, "Accent", [W(a0 + 0.08 + (inner + 0.04) * k / steps, r, s * 4.0) for k in range(steps + 1)], 0.11, 6, 1)
        n = max(2, int(inner / 0.14))
        for k in range(n):
            a = a0 + 0.1 + inner * (k + 0.5) / n
            q.bolt(side(a, 9.96, s * 4.02, s), 0, 0, 0, 0.21 if k % 3 else 0.27, "Detail" if k % 3 else "Accent")
        # bolts of the rim flange
        for k in range(max(2, int(inner / 0.17))):
            a = a0 + 0.14 + (inner - 0.08) * k / max(1, int(inner / 0.17) - 1)
            q.bolt(side(a, 8.5, s * 3.22, s), 0, 0, 0, 0.23, "Detail")
        for k in range(max(2, int(inner / 0.2))):  # ribs that brace the flange, between its bolts
            a = a0 + 0.2 + (inner - 0.2) * k / max(1, int(inner / 0.2) - 1)
            q.slab("Primary", side(a, 8.55, s * 3.2, s), [(-0.14, -0.5), (0.14, -0.5), (0.24, 0.42), (-0.24, 0.42)], 0.3, 0.07)
        pipe(q, "Copper", [W(a0 + 0.1 + inner * k / 6, 8.04, s * 2.95) for k in range(7)], 0.14, 6, 1)
    # cleats in two staggered rows, and a wear bar between them
    n = max(2, round(span / 0.27))
    for k in range(n):
        a = a0 + span * (k + 0.5) / n
        cleat(q, a - 0.055, -1.9, -0.15)
        cleat(q, a + 0.055, 1.9, 0.15)
        cleat(q, a + (0.5 * span / n if k < n - 1 else 0), 0.0, 0.0, 0.62) if k < n - 1 else None
    # bent reinforcing rods that stick out of the torn ends
    for end, way in ((a0, -1), (a1, 1)):
        for _ in range(3):
            x, r = d.uniform(-2.4, 2.4), d.uniform(8.4, 10.2)
            reach = d.uniform(0.09, 0.17)
            pts = [
                W(end - way * 0.06, r, x),
                W(end + way * reach * 0.6, r + d.uniform(-0.2, 0.2), x),
                W(end + way * reach, r + d.uniform(-0.9, 0.5), x + d.uniform(-0.6, 0.6)),
            ]
            pipe(q, "Copper", pts, 0.13, 6, 4)


def spoke(q, a, long, d):
    """What is left of a spoke: a flanged beam out of the hub that snapped off."""
    e, t = W(a, 1), W(a + math.pi / 2, 1)
    end = 4.0 + long
    for x, w, th, ch in ((0, 0.45, 0.5, "Primary"), (0.95, 0.85, 0.16, "Primary"), (-0.95, 0.85, 0.16, "Primary")):
        jag = [d.uniform(-0.5, 0.4) for _ in range(4)]
        rings = []
        for r, k in ((3.6, 1.25), (5.0, 0.9), (end, 0.8)):
            rings.append(
                [
                    tuple(e * (r + (j if r == end else 0)) + t * (u * w * k) + Vector((x + v * th, 0, 0)))
                    for (u, v), j in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), jag)
                ]
            )
        q.loft(ch, FLAT, rings)
    spun(q, "Glow", e * (end - 0.75), e * (end - 0.15), [(0, 0.62), (0.6, 0.5), (1, 0.1)], 7)
    for r in (4.55, 5.25):
        for s in (1, -1):
            q.bolt(side(a, r, s * 1.12, s), 0, 0, 0, 0.22, "Accent")


def hub(w, d):
    """The broken hub: a ring with the torn stumps of seven spokes, and in it a three bladed rotor that the fire blows through."""
    lathe(w, "Primary", [(-1.9, 2.8), (-2.3, 3.2), (-2.3, 3.9), (-1.8, 4.3), (1.8, 4.3), (2.3, 3.9), (2.3, 3.2), (1.9, 2.8)])
    for s in (1, -1):
        lathe(w, "Secondary", [(s * 2.25, 3.25), (s * 2.55, 3.3), (s * 2.55, 3.85), (s * 2.25, 3.9)])
        lathe(w, "Accent", [(s * 2.2, 2.75), (s * 2.7, 2.82), (s * 2.7, 3.05), (s * 2.2, 3.12)])
        for i in range(14):
            w.bolt(side(TAU * i / 14, 3.58, s * 2.55, s), 0, 0, 0, 0.23, "Detail")
        for i in range(3):  # the rotor's blades, swept like a whirl
            a = TAU * i / 3 + (0.3 if s > 0 else 0.9)
            pts = [(2.95, 0.0), (2.1, 0.42), (1.35, 0.95), (0.75, 1.75)]
            w.horn(
                "Accent", [W(a + b, r, s * 2.35) for r, b in pts], [0.5, 0.58, 0.45, 0.22], 6, 0.45, Vector((0, -math.sin(a), math.cos(a)))
            )
            pipe(w, "Detail", [W(a + b + 0.16, r, s * 2.55) for r, b in pts], 0.1, 6, 4)
        spun(w, "Hardware", (s * 1.9, 0, 0), (s * 2.7, 0, 0), [(0, 0.95), (0.7, 0.9), (1, 0.7)], 24)
        spun(w, "Glow", (s * 2.6, 0, 0), (s * 3.05, 0, 0), [(0, 0.55), (0.6, 0.45), (1, 0.15)], 16)
        boltring(w, Vector((s * 2.72, 0, 0)), Y, Z, 0.75, 6, 0.14)
    for i, long in enumerate((2.6, 1.5, 3.1, 1.9, 2.4, 1.3, 2.8)):
        spoke(w, TAU * i / 7 + 0.35, long, d)


def build():
    b = Remake("CataclysmWheel", (10, 24, 24), PAINTS, MESHES)
    d = random.Random(9)
    at = 0.33
    for i, span in enumerate(SPANS):
        span = math.radians(span)
        mid = at + span / 2
        q = b.node(f"block{'AB'[i % 2]}{i}", (0, 0, 0), None, 0.05)
        out, over, yaw, tip = HANG[i]
        e = W(mid, 1)
        c = W(mid, 9.4)
        hang = (
            Matrix.Translation(c + e * out + Vector((over, 0, 0)))
            @ Matrix.Rotation(math.radians(yaw), 4, e)
            @ Matrix.Rotation(math.radians(tip), 4, "X")
            @ Matrix.Translation(-c)
        )
        with q.placed(hang):
            block(q, i, mid, span, d)
        at += span + math.radians(GAP)
        # a crumb of the rim that hangs in the gap after it
        c = b.node(f"block{'BA'[i % 2]}chip{i}", (0, 0, 0), None, 0.04)
        a = at - math.radians(GAP) / 2
        r, x = d.uniform(6.9, 7.8), d.uniform(-1.4, 1.4)
        size = d.uniform(0.55, 0.85)
        e, t = W(a, 1), W(a + math.pi / 2, 1)
        pts = [
            e * (r + u * size) + t * (v * size * 1.1) + Vector((x + k * size, 0, 0))
            for k in (-0.8, 0.8)
            for u, v in ((-0.9, -0.5), (0.3, -1), (1, 0.2), (-0.2, 1))
        ]
        c.loft("Primary", FLAT, [[tuple(p + Vector((0, 0, 0))) for p in pts[:4]], [tuple(p + e * d.uniform(-0.3, 0.3)) for p in pts[4:]]])
        spun(
            c,
            "Glow",
            e * (r - size * 0.9) + Vector((x, 0, 0)),
            e * (r - size * 0.2) + Vector((x, 0, 0)),
            [(0, size * 0.35), (1, size * 0.8)],
            6,
        )
        b.spots.setdefault("chips", []).append(i)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    hub(w, d)
    flames(b.node("flames", (0, 0, 0), None, 0))
    fork(b.main)
    b.spots["mids"] = []
    at = 0.33
    for span in SPANS:
        b.spots["mids"].append(at + math.radians(span) / 2)
        at += math.radians(span + GAP)
    b.shine = dict(
        Primary=(0.75, 0.36),
        Secondary=(0.45, 0.28),
        Accent=(0.85, 0.28),
        Hardware=(0.4, 0.55),
        Detail=(0.85, 0.42),
        Copper=(0.9, 0.4),
    )
    return b


def fork(p):
    """The still arm on the inner side: a forged boom on the axle with two coils that tend the fire, and the mounting plate."""
    spun(p, "Hardware", (-4.7, 0, 0), (-2.2, 0, 0), [(0, 1.7), (0.15, 2.1), (0.55, 2.1), (0.6, 1.5), (1, 1.5)], 24)
    lathe(p, "Accent", [(-4.75, 1.35), (-4.98, 1.45), (-4.98, 1.85), (-4.75, 1.95)], 40)
    boltring(p, Vector((-4.75, 0, 0)), (0, -1, 0), (0, 0, 1), 1.05, 8, 0.19)
    spun(p, "Secondary", (-4.7, 0, 0), (-4.99, 0, 0), [(0, 0.7), (1, 0.5)], 8)
    out = lambda pts, x, depth, ch: p.slab(ch, face((x, 0, 0), (0, -1, 0), Z, (-1, 0, 0)), pts, depth, 0.14)
    # the boom: a wide forging that narrows towards the axle, with a pink plate and yellow chevrons on it
    out([(-1.1, 1.2), (1.1, 1.2), (1.6, 6.0), (2.9, 9.4), (2.9, 11.2), (-2.9, 11.2), (-2.9, 9.4), (-1.6, 6.0)], -3.8, 0.7, "Primary")
    out([(-0.7, 2.6), (0.7, 2.6), (1.15, 6.2), (2.1, 9.2), (-2.1, 9.2), (-1.15, 6.2)], -4.45, 0.28, "Secondary")
    for k, z in enumerate((3.6, 5.0, 6.4)):
        w = 0.55 + 0.17 * k
        out([(-w, z), (0, z + 0.55), (w, z), (w, z + 0.45), (0, z + 1.0), (-w, z + 0.45)], -4.7, 0.2, "Accent")
    for y, z in ((-2.3, 10.3), (-0.8, 10.3), (0.8, 10.3), (2.3, 10.3), (-1.55, 8.6), (1.55, 8.6), (-0.7, 2.0), (0.7, 2.0)):
        p.bolt(face((-4.5, y, z), (0, -1, 0), Z, (-1, 0, 0)), 0, 0, 0, 0.23, "Detail")
    for y in (-1, 1):
        # a coil on each side that holds the fire, with its cable
        spun(p, "Hardware", (-4.0, y * 2.6, 4.2), (-4.0, y * 2.9, 8.2), [(0, 0.3), (0.08, 0.55), (0.92, 0.55), (1, 0.3)], 12)
        coil(p, "Copper", (-4.0, y * 2.63, 4.6), (-4.0, y * 2.87, 7.8), 0.62, 8, 0.14, 6, 12)
        spun(p, "Glow", (-4.0, y * 2.57, 3.6), (-4.0, y * 2.6, 4.2), [(0, 0.12), (0.5, 0.42), (1, 0.34)], 12)
        for z, at_ in ((4.2, 2.6), (8.2, 2.9)):
            spun(p, "Accent", (-4.0, y * at_, z - 0.22), (-4.0, y * at_, z + 0.22), [(0, 0.55), (0.3, 0.72), (0.7, 0.72), (1, 0.55)], 14)
            pipe(p, "Detail", [(-4.0, y * at_, z), (-3.7, y * 1.0, z + 0.2)], 0.2, 8, 1)
        braid(p, [(-4.2, y * 2.9, 8.4), (-4.3, y * 3.4, 9.6), (-3.8, y * 2.5, 11.2)], 0.2, "Accent", "Hardware")
    p.slab("Hardware", frame((0, 0, 11.35), X, Y), box(-4.7, -3.6, 2.4, 3.6, 0.9), 0.65, 0.12)
    for x in (-3.6, 1.3):
        for y in (-2.6, 2.6):
            p.bolt(frame((x, y, 11.45), Y, X), 0, 0, 0, 0.3, "Accent")
    stripes(p, face((-4.74, 0, 11.65), (0, -1, 0), Z, (-1, 0, 0)), 5.0, 0.5, 9, "Accent")
