"""Second Beak: an over and under shotgun in the head of a black raven. Two stacked barrels reach out of a tall narrow beak that falls
in one curve to a free hook, green fire burns in the slit between them, and fat shells stand up along the neck like its hackles.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

from mathutils.bvhtree import BVHTree

from kit.kit import inset
from kit.remake import *  # noqa: F403
from parts.ForbiddenScattergun import MESHES, V, bearing, block, bolt, deck_of, disc, drum, end_of, gilt, line, muzzle, nodes, on_flank, raised, rod, round_shell, side_of, turned_right

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0.4)
PAINTS = {
    "Primary": "#131b1b",
    "Secondary": "#2a8a4c",
    "Accent": "#c79f45",
    "Gold": "#ebc667",
    "Hardware": "#28322f",
    "Detail": "#8fa39a",
    "Void": "#020303",
}
GLOW = "#dcffa8"
PLAIN = 10500

MID, REACH, R = 0.4, 2.25, 0.92  # the slit, how far each barrel is from it, and a barrel


def fire(at, _normal):
    """The light: almost white where it burns hottest, deep green around that: the slit has a white middle, the iris a hot rim."""
    if abs(at[0]) > 2.4:
        way = (math.hypot(at[1], at[2]) - 1.6) / 1.1
    elif at[1] < -0.45:
        way = math.hypot(at[0], abs(at[2] - (MID - 0.2)) - 1.5) / 0.5
    elif at[1] < 6 and at[2] - MID > 2.3:  # the eye on the beak
        way = math.hypot((at[1] - EYE[1]) / 1.15, (at[2] - EYE[2]) / 0.5) - 0.1
    elif abs(at[2] - MID) > 0.8:
        way = 0.92
    else:
        way = abs(at[2] - MID) / flame(at[1]) * 1.25 - 0.14 if abs(at[0]) > 0.02 else 0.3
    way = min(1, max(0, way))
    return ((1 - way) ** 1.8 + 0.03, 1 - 0.68 * way, (1 - way) ** 2.2 + 0.01)


SHADES = {"Glow": fire}


# The beak. Each row is a cut through one half: half its width, then the cutting edge, the shoulder and the ridge as (y, distance from
# the slit). The upper half falls in one long curve from the crest at the hinge and runs out under its barrel into a hook that points down
# and back. The lower half ends in a point under its own barrel.
UPPER = (
    (1.75, (-0.5, 1.3), (-0.5, 2.9), (-0.5, 4.2)),
    (1.95, (0.6, 1.36), (0.6, 3.1), (0.6, 4.5)),
    (1.93, (2.0, 1.36), (2.0, 3.1), (2.0, 4.46)),
    (1.84, (3.4, 1.32), (3.4, 3.0), (3.45, 4.26)),
    (1.72, (4.7, 1.27), (4.75, 2.84), (4.9, 3.92)),
    (1.58, (5.9, 1.2), (6.0, 2.62), (6.2, 3.46)),
    (1.44, (6.95, 1.1), (7.15, 2.3), (7.4, 2.92)),
    (1.3, (7.85, 0.94), (8.1, 1.88), (8.45, 2.28)),
    (1.12, (8.55, 0.7), (8.85, 1.36), (9.25, 1.62)),
    (0.86, (9.02, 0.36), (9.35, 0.8), (9.78, 0.95)),
    (0.54, (9.3, -0.02), (9.56, 0.24), (9.95, 0.3)),
    (0.3, (9.42, -0.4), (9.56, -0.26), (9.79, -0.22)),
    (0.04, (9.42, -0.84), (9.44, -0.84), (9.47, -0.83)),
)
LOWER = (
    (1.7, (-0.5, 1.3), (-0.5, 2.75), (-0.5, 3.8)),
    (1.85, (1.0, 1.36), (1.0, 2.95), (1.0, 4.14)),
    (1.8, (2.6, 1.32), (2.6, 2.92), (2.6, 4.08)),
    (1.66, (4.2, 1.26), (4.2, 2.84), (4.2, 3.92)),
    (1.5, (5.6, 1.2), (5.6, 2.72), (5.6, 3.7)),
    (1.36, (6.7, 1.24), (6.7, 2.62), (6.75, 3.5)),
    (1.2, (7.3, 1.8), (7.5, 2.55), (7.7, 3.4)),
    (0.85, (8.0, 2.4), (8.15, 2.75), (8.35, 3.34)),
    (0.08, (8.95, 3.18), (8.97, 3.2), (9.0, 3.32)),
)
# Where the cutting edge bites into the fire: (y, distance from the slit), on top of its own line.
TEETH = {1: ((3.0, None), (4.15, 0.46), (4.45, None), (6.45, 0.46), (6.75, None)), -1: ((3.2, None), (5.2, 0.48), (5.5, None))}


def horn_at(q, u):
    """The cut at row `u`, which may lie between two rows: half the width, the edge, the shoulder and the ridge."""
    rows = UPPER if q > 0 else LOWER
    i = min(int(max(u, 0)), len(rows) - 2)
    t = u - i
    (w0, *a), (w1, *b) = rows[i], rows[i + 1]
    return (w0 + (w1 - w0) * t, *(Vector((*x, 0)).lerp(Vector((*y, 0)), t) for x, y in zip(a, b)))


def row_of(q, y):
    """The row whose cutting edge is at y."""
    rows = UPPER if q > 0 else LOWER
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        if y <= b[1][0]:
            break
    return i + (y - a[1][0]) / (b[1][0] - a[1][0])


def cuts(q):
    """All cuts for the body, with its teeth."""
    made = [(u, None) for u in range(len(UPPER if q > 0 else LOWER))] + [(row_of(q, y), bite) for y, bite in TEETH[q]]
    out = []
    for u, bite in sorted(made, key=lambda x: x[0]):
        w, e, m, t = horn_at(q, u)
        out.append((w, Vector((e.x, bite, 0)) if bite else e, m, t))
    return out


def skin(s, q, u, v, out=0.0):
    """A point on a flank of the beak, `out` over it: v runs from the cutting edge (0) over the shoulder (1) to the ridge (2)."""
    w, e, m, t = horn_at(q, u)
    if v <= 1:
        p, x, way = e.lerp(m, v), w * (1 - 0.02 * v), Vector((1, 0, 0))
    else:
        p, x = m.lerp(t, v - 1), w * (0.98 - 0.78 * (v - 1))
        way = Vector(((t - m).length, (t - m).x * 0.6, 0.78 * w)).normalized()
        if t.x - m.x > 0.15:  # on the bend it also looks forward
            way = Vector((way.x, way.y + 0.35, way.z * 0.7)).normalized()
    return Vector((s * (x + way.x * out), p.x + way.y * out, MID + q * (p.y + way.z * out)))


def strip(k, ch, s, q, us, lo, hi, high, edge=0.1):
    """A long plate that follows the horn. `lo` and `hi` say between which lines it lies at each way along, from 0 to 1."""
    rings = []
    for i, u in enumerate(us):
        t = i / (len(us) - 1)
        a, b = lo(t), hi(t)
        c = min(edge, (b - a) * 0.3)
        rings.append([skin(s, q, u, v, h) for v, h in ((a, -0.06), (a + c, high), (b - c, high), (b, -0.06))])
    k.loft(ch, FLAT, rings)


def seam(k, s, q, us, v, wide, high=0.14, ch="Accent"):
    """A raised gold line along the horn, `wide` studs to each side, thinner toward the tip."""
    rings = []
    for i, u in enumerate(us):
        w = wide * (1 - 0.35 * i / (len(us) - 1))
        a, b = skin(s, q, u, v - 0.02), skin(s, q, u, v + 0.02)
        up = (b - a).normalized() * w
        c = skin(s, q, u, v)
        rings.append([c - up + (skin(s, q, u, v, -0.05) - c), skin(s, q, u, v, high), c + up + (skin(s, q, u, v, -0.05) - c)])
    k.loft(ch, FLAT, rings)


def patch(s, q, u, v):
    """A plane that lies on the horn there, and which way its x runs: 1 for toward the tip."""
    at = skin(s, q, u, v)
    along_ = (skin(s, q, u + 0.3, v) - skin(s, q, u - 0.3, v)).normalized()
    out = (skin(s, q, u, v, 1.0) - at).normalized()
    up = (skin(s, q, u, v + 0.1) - at).normalized()
    up = (up - along_ * up.dot(along_)).normalized()
    f = face(at, along_, up, out)
    return f, 1 if f.col[0].to_3d().dot(along_) > 0 else -1


EYE_U, EYE_V = 2.4, 1.3
EYE = skin(1, 1, EYE_U, EYE_V, 0.3)


def eye(k, o, s):
    """The raven's eye: fire with a white heart in a gold rim, under a heavy brow that falls toward the tip."""
    f, d = patch(s, 1, EYE_U, EYE_V)
    turn = lambda pts: [(d * x, y) for x, y in pts]  # noqa: E731
    almond = [(-1.12, 0.12), (-0.55, 0.44), (0.2, 0.4), (0.8, 0.08), (1.2, -0.3), (0.5, -0.42), (-0.4, -0.36)]
    raised(k, "Accent", f, turn(inset(almond, -0.17)), 0.05, 0.3, 0.06)
    rings = [[(d * x * m, y * m, z) for x, y in almond] for m, z in ((1, 0.2), (0.94, 0.38), (0.36, 0.5))]
    k.loft("Glow", f, rings if d > 0 else [r[::-1] for r in rings])
    brow = [(-1.6, 0.4), (-0.6, 0.56), (0.3, 0.46), (1.0, 0.1), (1.95, -0.56), (1.35, 0.3), (0.45, 0.74), (-0.6, 0.82), (-1.6, 0.68)]
    raised(k, "Gold", f, turn(brow), 0.04, 0.46, 0.05)
    raised(k, "Primary", f, turn([(x + 0.02, y + 0.1) for x, y in inset(brow, 0.05)]), 0.3, 0.58, 0.08)
    for i in range(3):
        bolt(o, f @ Vector((d * (-1.05 + 0.65 * i), 0.7 - 0.03 * i, 0.54)), f.to_3x3() @ Vector((0, 0, 1)), 0.09, "Gold")


def slit(k, s, q, u, v, long, high, lean=0.0):
    """A narrow slit in a plate with the fire behind it, in a gold rim."""
    f, d = patch(s, q, u, v)
    pts = [(-long, -high * 0.6), (-long * 0.2, -high), (long, 0.0), (long * 0.2, high), (-long * 0.9, high * 0.7)]
    pts = [(d * (x + y * lean), y) for x, y in pts]
    for ch, shape, high_ in (("Accent", inset(turned_right(pts), -0.11), 0.26), ("Glow", turned_right(pts), 0.36)):
        k.loft(ch, f, [[(x, y, z) for x, y in shape] for z in (0.05, high_)])


def growth(o, s, q, us, v0, v1):
    """Fine growth lines across a plate, bent toward the tip. Close up only."""
    for i, u in enumerate(us):
        pipe(o, "Hardware", [skin(s, q, u, v0, 0.17), skin(s, q, u + 0.2, (v0 + v1) / 2, 0.18), skin(s, q, u, v1, 0.17)], 0.055, 4, 1)


def beak(k, o):
    for q in (1, -1):
        rows, last = cuts(q), len(UPPER if q > 0 else LOWER) - 1
        put = lambda x, p: (x, p.x, MID + q * p.y)  # noqa: E731,B023
        k.loft("Primary", FLAT, [[put(x * w, p) for x, p in ((1, e), (0.98, m), (0.2, t), (-0.2, t), (-0.98, m), (-1, e))] for w, e, m, t in rows])
        # the band at the hinge
        k.loft("Accent", FLAT, [[put(x * (w + 0.08), p) for x, p in ((1, e), (1, m), (0.22, t + Vector((0, 0.08, 0))), (-0.22, t + Vector((0, 0.08, 0))), (-1, m), (-1, e))]
            for w, e, m, t in (horn_at(q, 0.1), horn_at(q, 0.32))])
        for s in (1, -1):
            # gold along the cutting edge, around every tooth and broad on both sides of the tip
            edge = []
            for w, e, m, _ in rows[1:]:
                over = 0.13 if w > 0.06 else 0.02
                d = (e - m).normalized()
                deep = 0.14 if m.x < 7.5 or q < 0 else 0.24
                w = max(w, 0.1)
                deep = min(deep, max(0.06, (e - m).length * 0.55))
                edge.append([put(s * (w - 0.16), e + d * over), put(s * (w + (0.1 if w > 0.1 else 0.05)), e + d * over), put(s * (w + (0.1 if w > 0.1 else 0.05)), e - d * deep)])
            k.loft("Accent", FLAT, edge)
            # long plates of horn that run from the hinge to the tip, with gold seams between them
            if q > 0:
                us = [0.45, 1, 2, 3, 4, 5, 6, 7, 8, 9]
                strip(k, "Primary", s, q, [*us, 9.7], lambda t: 0.16 + 0.12 * t, lambda t: 0.46 - 0.04 * t, 0.17)
                strip(k, "Primary", s, q, [*us, 10, 10.6], lambda t: 0.56 + 0.02 * t, lambda t: 0.93 - 0.05 * t, 0.17)
                strip(k, "Primary", s, q, [*us, 9.8], lambda t: 1.1 + 0.02 * t, lambda t: 1.84 - 0.1 * t, 0.17)
                seam(k, s, q, [*us, 10, 11, 11.6], 0.51, 0.1)
                seam(k, s, q, [*us, 10, 11, 11.9], 1.0, 0.13, 0.16)
                eye(k, o, s)
                slit(k, s, q, 4.75, 1.4, 0.72, 0.2)  # the nostril
                growth(o, s, q, [1.2 + 0.36 * i for i in range(19)], 0.24, 0.4)
                growth(o, s, q, [2.6 + 0.36 * i for i in range(18)], 0.62, 0.86)
                growth(o, s, q, [3.7, 5.6, 5.95, 6.3, 6.65, 7.0, 7.35, 7.7, 8.05], 1.22, 1.66)
                for i in range(6):
                    u = 1.5 + i
                    bolt(o, skin(s, q, u, 1.0, 0.14), skin(s, q, u, 1.0, 1) - skin(s, q, u, 1.0), 0.1, "Gold")
            else:
                us = [0.45, 1, 2, 3, 4, 5]
                strip(k, "Primary", s, q, [*us, 6, 6.8], lambda t: 0.16, lambda t: 0.93, 0.17)
                strip(k, "Primary", s, q, [*us, 6, 7], lambda t: 1.1, lambda t: 1.84, 0.17)
                seam(k, s, q, [*us, 6, 7, 7.9], 1.0, 0.13, 0.16)
                for i in range(3):  # slits that let the heat out
                    slit(k, s, q, 2.75 + 0.62 * i, 0.56 + 0.01 * i, 0.44 - 0.05 * i, 0.15, -0.8)
                slit(k, s, q, 2.9, 1.42, 1.0, 0.22)
                growth(o, s, q, [0.8 + 0.34 * i for i in range(5)] + [4.6 + 0.3 * i for i in range(6)], 0.26, 0.84)
                growth(o, s, q, [0.8 + 0.34 * i for i in range(17) if i not in (4, 5, 6, 7, 8)], 1.2, 1.74)
                for i in range(6):
                    u = 1.0 + i
                    bolt(o, skin(s, q, u, 1.0, 0.14), skin(s, q, u, 1.0, 1) - skin(s, q, u, 1.0), 0.1, "Gold")
        ridge = []
        for w, _, m, t in rows:
            d = (t - m).normalized()
            wide = min(0.2, max(w, 0.08))
            ridge.append([put(x * wide, t + d * h) for x, h in ((-1, -0.05), (1, -0.05), (0.6, 0.13), (-0.6, 0.13))])
        k.loft("Gold", FLAT, ridge)


# The fire in the slit: at each point along the gun half its width and half its height.
FLAMES = [(-0.4, 1.4, 0.7), (1.4, 1.62, 0.9), (2.7, 1.6, 0.6), (3.6, 1.56, 0.95), (4.4, 1.5, 0.56), (5.3, 1.42, 0.9), (6.1, 1.34, 0.52), (6.9, 1.2, 0.76), (7.6, 0.95, 0.42), (8.35, 0.5, 0.1)]


def flame(y):
    """Half the height of the fire there."""
    for a, b in zip(FLAMES, FLAMES[1:]):
        if y <= b[0]:
            break
    t = min(1, max(0, (y - a[0]) / (b[0] - a[0])))
    return a[2] + (b[2] - a[2]) * t


def tongue(k, o):
    """The fire in the slit, from the eye to the tip of the hook: a white middle, deep green around it, and flames for its outline."""
    half = [(1, 0.14), (0.96, 0.55), (0.8, 1), (0, 1.02), (-0.8, 1), (-0.96, 0.55), (-1, 0.14)]
    k.loft("Glow", FLAT, [[(x * w, y, MID + z * h) for x, z in (*half, *((x, -z) for x, z in reversed(half)))] for y, w, h in FLAMES])


def barrels(k, o):
    for q in (1, -1):
        z = MID + q * REACH
        out = 9.3 if q > 0 else 8.1  # the end of the sleeve that it comes out of
        rod(k, "Hardware", (0, -0.4, z), (0, 11.0, z), R, 14)
        muzzle(k, o, 0, z, 10.75, 11.9, 1.06, 0.76, 14)
        # the sleeve that it comes out of, a gold ring, a ring of fire, and cooling ribs up to the muzzle
        disc(k, "Primary", (0, 6.0 if q > 0 else 6.9, z), (0, out + 0.1, z), 1.06, 0, 14)
        for y in (7.55, 8.35) if q > 0 else (7.45,):
            disc(k, "Accent", (0, y, z), (0, y + 0.15, z), 1.14, 0, 14)
        disc(k, "Accent", (0, out, z), (0, out + 0.24, z), 1.16, 0, 14)
        disc(k, "Glow", (0, out + 0.24, z), (0, out + 0.42, z), 1.0, 0, 14)
        for y in (9.98, 10.34) if q > 0 else (8.72, 9.08, 10.04, 10.36):
            disc(k, "Hardware", (0, y, z), (0, y + 0.22, z), 1.03, 0, 14)
        for i in range(8):
            e, t = across(TAU * (i + 0.5) / 8)
            f = face(V(0, 11.1, z) + e * 1.02, t, Y, e)
            raised(o, "Glow", f, box(-0.1, -0.16, 0.1, 0.16), 0, 0.09, 0.02)
            line(o, "Gold", f @ Matrix.Translation((0, 0, 0.03)), box(-0.18, -0.24, 0.18, 0.24, 0.06), 0.07, 0.06)
            bolt(o, Vector((0, out - 0.4, z)) + e * 1.04, e, 0.12, "Gold")


def feather(k, o, s, y, z, turn, long, wide, x, thick=0.3):
    """A feather of black steel that points back: a gold edge, a gold quill, and barbs that only show close up."""
    c, q = -math.cos(turn), math.sin(turn)
    way = lambda u, v: (y + c * u - q * v, z + q * u + c * v)  # noqa: E731
    shape = [(0, -0.45), (0.3, -0.95), (0.72, -0.85), (1, 0.12), (0.78, 0.72), (0.35, 0.95), (0, 0.5)]
    pts = [way(a * long, b * wide) for a, b in shape]
    f = side_of(s, x)
    gilt(k, f, on_flank(s, pts), thick, rim=0.085, lip=0.3, c=0.07, under=0.09)
    quill = [way(a * long, b * wide) for a, b in ((0, -0.1), (0.94, 0.06), (0.94, 0.12), (0, 0.14))]
    raised(k, "Accent", f, on_flank(s, quill), thick - 0.02, thick + 0.09, 0.025)
    for i in range(6):
        t = 0.1 + 0.115 * i
        for v in (0.68, -0.7):
            reach = min(0.13, 0.9 - t) if v > 0 else min(0.13, 0.93 - t)
            much = v * (1 if t < 0.55 else 0.62 if v > 0 else 0.8)
            a, b = way(t * long, 0), way((t + reach) * long, much * wide)
            line(o, "Hardware", f @ Matrix.Translation((0, 0, thick)), [(s * a[0], a[1]), (s * b[0], b[1])], 0.09, 0.05, closed=False)


def neck(k, o):
    """The flat-sided receiver: a dark box under three rows of feathers."""
    block(k, "Hardware", -1.25, 1.25, -11.0, 0.3, -2.6, 2.95)
    for s in (1, -1):
        for i, (z, turn, long) in enumerate(((2.5, 0.2, 4.45), (1.4, 0.1, 4.75), (0.2, 0.0, 4.85), (-1.0, -0.1, 4.75), (-2.1, -0.2, 4.45))):
            feather(k, o, s, -6.93, z, turn, long, 0.86, 1.48 + 0.14 * (i % 2))
        for i, (z, turn, long) in enumerate(((2.2, 0.12, 3.9), (0.95, 0.07, 4.2), (-0.45, -0.07, 4.2), (-1.8, -0.2, 3.9))):
            feather(k, o, s, -4.6, z, turn, long, 0.86, 1.86 + 0.14 * (i % 2))
        for i, (z, turn, long) in enumerate(((2.15, 0.06, 3.3), (0.95, 0.05, 3.7), (-0.4, -0.05, 3.7), (-1.65, -0.16, 3.3))):
            feather(k, o, s, -2.5, z, turn, long, 0.82, 2.24 + 0.14 * (i % 2))
        # the socket of the eye, with a burning iris behind the bearing
        socket = [(3.5, 0.35), (1.9, 2.3), (0.2, 2.95), (-1.9, 2.55), (-3.3, 1.1), (-3.0, -0.9), (-1.7, -2.3), (0.3, -2.7), (2.0, -1.8)]
        gilt(k, side_of(s, 1.45), on_flank(s, socket), 1.3, rim=0.11, lip=0.2, c=0.2, under=0.72)
        for a, b in zip(turned_right(socket), turned_right(socket)[1:] + turned_right(socket)[:1]):
            a, b = V(s * 1.8, *a), V(s * 1.8, *b)
            way = V(0, (b - a).z, -(b - a).y).normalized()
            for t in (0.2, 0.4, 0.6, 0.8):
                c = a.lerp(b, t)
                o.slab("Hardware", face(c, (b - a).normalized(), (1, 0, 0), way), box(-0.12, -0.3, 0.12, 0.3), 0.07, 0.02)
        P = lambda x: (s * x, 0, 0)  # noqa: E731,B023
        disc(k, "Accent", P(2.7), P(3.02), 2.75, 0, 16)
        spun(k, "Glow", P(3.0), P(3.22), [(0, 2.62), (0.7, 2.62), (1, 1.6)], 16)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            e, t = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
            raised(k, "Hardware", face(V(s * 3.1, 0, 0) + e * 2.3, t, e, (s, 0, 0)), [(-0.16, -0.5), (0.16, -0.5), (0.05, 0.3), (-0.05, 0.3)], 0, 0.22, 0.03)
        for y, z in ((2.7, 0.35), (1.5, 2.1), (-1.5, 2.25), (-2.85, 0.1), (-1.4, -2.05), (1.6, -1.75)):
            bolt(o, (s * 2.72, y, z), (s, 0, 0), 0.14, "Accent")


def hackles(k, o):
    """Five fat shells stand up along the neck, and five below it. They lean back in a black rack."""
    for q in (1, -1):
        z0 = 2.85 if q > 0 else 2.5
        gilt(k, deck_of(q, z0), box(-1.3, -10.95, 1.3, -0.75, 0.4), 0.42, c=0.12)
        for i in range(5):
            y = -2.15 - 1.78 * i
            way = V(0, -0.66, 0.75 * q)
            foot = V(0, y, q * (z0 - 0.1))
            tip = 4.93 if q > 0 else 4.5
            long = (tip - 0.42 - z0 + 0.1) / 0.75
            round_shell(k, o, foot + way * long, foot, 0.62, 10, head=0.34)
            # the cradle: two black cheeks with gold lips and a clip across them
            for s in (1, -1):
                cheek = [(y + 0.75, z0 + 0.3), (y - 0.95, z0 + 0.3), (y - 1.15, z0 + 0.6), (y + 0.3, z0 + 0.84)]
                raised(k, "Primary", frame((0, 0, 0), (0, s, 0), (0, 0, 1)), turned_right([(s * a, q * b) for a, b in cheek]), 0.68, 1.12, 0.08)
                bolt(o, (s * 1.12, y - 0.32, q * (z0 + 0.52)), (s, 0, 0), 0.13, "Accent")
        for s in (1, -1):
            block(k, "Accent", s * 1.14, s * 1.3, -10.4, -1.2, q * (z0 + 0.38), q * (z0 + 0.56))


def breech(k, o):
    """The back: the plugs of both barrels in a black plate, and the hinge that breaks the gun open."""
    f = end_of(-1, -11.05, MID - 0.2)
    plate = [(-0.9, -2.8), (0.9, -2.8), (1.4, -2.1), (1.4, 2.1), (0.9, 2.8), (-0.9, 2.8), (-1.4, 2.1), (-1.4, -2.1)]
    gilt(k, f, plate, 0.36, c=0.1)
    for q in (1, -1):
        z = MID - 0.2 + q * 1.5
        P = lambda y: (0, y, z)  # noqa: E731,B023
        disc(k, "Accent", P(-11.4), P(-11.62), 1.08, 0, 14)
        disc(k, "Hardware", P(-11.55), P(-11.8), 0.88, 0, 12)
        disc(k, "Glow", P(-11.7), P(-11.86), 0.56, 0, 10)
        for i in range(3):
            e, _ = across(TAU * i / 3 + q * math.pi / 2)
            spun(k, "Gold", V(0, -11.78, z) + e * 0.98, V(0, -11.95, z) + e * 0.1, [(0, 0.2), (1, 0.05)], 4)
        for i in range(8):
            e, _ = across(TAU * (i + 0.5) / 8)
            bolt(o, V(0, -11.6, z) + e * 0.97, (0, -1, 0), 0.09)
        for x in (-1.1, 1.1):
            bolt(o, (x, -11.4, MID - 0.2 + q * 2.15), (0, -1, 0), 0.14)
    # the hinge below and the latch above: a black drum across the gun with gold caps
    for z in (-2.95, 3.55):
        drum(k, "Primary", (-1.75, -0.55, z), (1.75, -0.55, z), 0.72, 10, 0.1)
        for s in (1, -1):
            disc(k, "Accent", (s * 1.7, -0.55, z), (s * 1.9, -0.55, z), 0.56, 0, 10)
            bolt(o, (s * 1.9, -0.55, z), (s, 0, 0), 0.26, "Gold")
            disc(k, "Accent", (s * 0.6, -0.55, z), (s * 0.85, -0.55, z), 0.82, 0, 10)


def without_hidden(part):
    """The kit leaves hidden faces of gold and those of more than one square stud alone. With four times the rays they can go too, and
    the far model has their triangles for the beak."""
    trim = part.trim_hidden

    def both():
        gone = trim()
        points, faces = [], []
        for channel, bm in part.mesh.items():
            if channel != "Detail":
                bm.verts.index_update()
                start = len(points)
                points += [v.co.copy() for v in bm.verts]
                faces += [[start + v.index for v in f.verts] for f in bm.faces]
        tree = BVHTree.FromPolygons(points, faces)
        for channel, bm in part.mesh.items():
            hidden = [f for f in bm.faces if channel != "Void" and not part._seen(f, tree, 5000)]
            gone += sum(len(f.verts) - 2 for f in hidden)
            bmesh.ops.delete(bm, geom=hidden, context="FACES")
        return gone

    part.trim_hidden = both


def build():
    b, k, o = nodes("ForbiddenScattergun2", PAINTS, MESHES)
    neck(k, o)
    hackles(k, o)
    breech(k, o)
    barrels(k, o)
    tongue(k, o)
    beak(k, o)
    bearing(k, o)
    for name, part, _, _ in b.nodes:
        if name.startswith("keep"):
            without_hidden(part)
    return b
