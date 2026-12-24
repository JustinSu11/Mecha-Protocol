"""Second Beak: an over and under shotgun in the head of a black raven. Two stacked barrels reach out of a tall narrow beak, green fire
burns in the slit between them, the bearing is the eye, and fat shells stand up along the neck like its hackles.

References from the sheet: the pump and semi-auto shotguns of World of Guns (https://store.steampowered.com/app/262410/), a shell
saddle (photo by Mesa Tactical, CC BY) and a pierced heat shield (photo by Laineema, CC BY)."""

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

MID, REACH, R = 0.4, 1.5, 0.95  # the slit, how far each barrel is from it, and a barrel


def fire(at, _normal):
    """The light: almost white where it burns hottest, deep green around that: the tongue has a hot edge, the iris a hot rim."""
    if abs(at[0]) > 2.4:
        way = (math.hypot(at[1], at[2]) - 1.6) / 1.1
    elif at[1] < -0.45:
        way = math.hypot(at[0], abs(at[2] - MID) - REACH) / 0.5
    elif abs(at[2] - MID) > 0.62:
        way = 0.92
    else:
        way = abs(at[2] - MID) / 0.3
    way = min(1, max(0, way))
    return ((1 - way) ** 1.8 + 0.03, 1 - 0.68 * way, (1 - way) ** 2.2 + 0.01)


SHADES = {"Glow": fire}


# The beak: at each point along the gun half its width, and how far its cutting edge, its shoulder and its ridge are from the slit.
UPPER = [(-0.5, 1.5, 1.45, 2.85, 4.0), (1.2, 1.52, 1.4, 3.05, 4.42), (3.0, 1.45, 1.3, 3.05, 4.4), (4.8, 1.36, 1.3, 2.95, 4.02), (6.2, 1.24, 1.2, 2.65, 3.45), (7.1, 1.14, 0.95, 2.35, 2.95)]
LOWER = [(-0.5, 1.5, 1.45, 2.7, 3.6), (1.2, 1.5, 1.4, 2.8, 3.85), (3.0, 1.42, 1.35, 2.7, 3.6), (4.5, 1.3, 1.4, 2.5, 3.15), (5.6, 1.16, 1.5, 2.35, 2.75)]
# Where it ends: the upper half comes down in a hook on both sides of its barrel. (y, distance) of the edge, the shoulder and the ridge.
HOOK = {1: ((7.95, 0.62), (7.75, 1.9), (7.5, 2.58)), -1: ((6.6, 1.5), (6.45, 2.05), (6.2, 2.5))}


def beak_at(y, q):
    """Width, edge, shoulder and ridge of a half of the beak."""
    table = UPPER if q > 0 else LOWER
    for a, b in zip(table, table[1:]):
        if y <= b[0]:
            break
    t = min(1, max(0, (y - a[0]) / (b[0] - a[0])))
    return tuple(u + (v - u) * t for u, v in zip(a[1:], b[1:]))


def beak_ring(y, q, more=0.0):
    w, lo, mid, top = beak_at(y, q)
    w, lo, mid, top = w + more, lo - more * 0.6, mid + more * 0.4, top + more
    r = 0.2 * w
    return [(x, y, MID + q * h) for x, h in ((w, lo), (w * 0.98, mid), (r, top), (-r, top), (-w * 0.98, mid), (-w, lo))]


def beak(k, o):
    for q in (1, -1):
        ends = [y for y, *_ in (UPPER if q > 0 else LOWER)]
        (ye, he), (ym, hm), (yt, ht) = HOOK[q]
        tip = [(1.02, ye, MID + q * he), (1.0, ym, MID + q * hm), (0.14, yt, MID + q * ht), (-0.14, yt, MID + q * ht), (-1.0, ym, MID + q * hm), (-1.02, ye, MID + q * he)]
        k.loft("Primary", FLAT, [*(beak_ring(y, q) for y in ends), tip])
        # the bands that hold the plates of the horn together
        for y in (-0.35, 2.55, 4.65, 6.3) if q > 0 else (-0.35, 2.55, 4.4):
            k.loft("Accent", FLAT, [beak_ring(y, q, 0.08), beak_ring(y + 0.16, q, 0.08)])
        # gold along the cutting edges and the ridge
        for s in (1, -1):
            rows = []
            for y in ends[1:]:
                w, lo, _, _ = beak_at(y, q)
                rows.append([(s * (w + a), y, MID + q * (lo + b)) for a, b in ((-0.12, -0.12), (0.1, -0.12), (0.1, 0.14))])
            rows.append([(s * (1.02 + a), ye + 0.08, MID + q * (he + b)) for a, b in ((-0.05, -0.14), (0.12, -0.14), (0.12, 0.1))])
            k.loft("Accent", FLAT, rows)
            # teeth that reach into the fire
            for y in (2.95, 3.6, 4.25, 4.9, 5.5, 6.1) if q > 0 else (3.2, 3.9, 4.6, 5.3):
                w, lo, _, _ = beak_at(y, q)
                at = V(s * (w - 0.04), y, MID + q * (lo - 0.05))
                spun(k, "Gold", at, at + V(0, 0.2, -q * 0.62), [(0, 0.2), (1, 0.02)], 4)
            # the nostril: fire behind a gold lid
            y0 = 0 if q > 0 else -0.2
            f = slant(s, q, 3.6 + y0)
            pts = [(-0.62, -0.18), (-0.1, -0.3), (0.62, -0.2), (0.55, 0.08), (-0.05, 0.3), (-0.6, 0.24)]
            raised(k, "Accent", f, inset(pts, -0.14), -0.05, 0.12, 0.04)
            raised(k, "Glow", f, pts, 0.02, 0.17, 0.03)
            raised(k, "Primary", f, [(-0.75, 0.05), (0.0, 0.12), (0.78, 0.02), (0.5, 0.42), (-0.1, 0.56), (-0.78, 0.46)], 0.05, 0.34, 0.08)
            # slots that let the heat out, smaller towards the tip
            for y, size in ((5.15, 0.4), (5.7, 0.34)) if q > 0 else ((5.0, 0.3),):
                f = slant(s, q, y + y0)
                raised(k, "Accent", f, [(-size * 0.7, -size), (size * 0.1, -size), (size * 0.7, size), (-size * 0.1, size)], -0.05, 0.1, 0.03)
                raised(o, "Hardware", f, [(-size * 0.42, -size * 0.72), (size * 0.0, -size * 0.72), (size * 0.42, size * 0.72), (0, size * 0.72)], 0.05, 0.16, 0.02)
            # a second plate on each flat of the horn, with growth lines
            for y0, y1 in ((0.7, 2.35), (2.95, 4.5), (5.0, 6.15), (6.62, 7.45)) if q > 0 else ((0.7, 2.35), (2.95, 4.25), (4.75, 5.85)):
                def at(y, t, out):
                    w, lo, mid, _ = beak_at(y, q)  # noqa: B023
                    return V(s * (w * (1 - 0.02 * t) + out), y, MID + q * (lo + 0.12 + (mid - lo - 0.12) * t))  # noqa: B023

                cut = 0.3 * (y1 - y0)
                plate = ((y0, 0.16), (y1, 0.16), (y1, 0.62), (y1 - cut, 0.94), (y0, 0.94))
                middle = ((y0 + y1) / 2, 0.55)
                k.loft("Primary", FLAT, [[at(a + (middle[0] - a) * m, b + (middle[1] - b) * m, out) for a, b in plate] for m, out in ((0, -0.05), (0, 0.1), (0.12, 0.17))])
                for i in range(4):
                    y = y0 + (y1 - y0) * (0.2 + 0.17 * i)
                    pipe(o, "Hardware", [at(y, 0.28, 0.17), at(y + 0.05, 0.5, 0.17), at(y - 0.03, 0.74, 0.17)], 0.05, 4, 1)
            # engraved lines, rivets along the bands, and scales on the brow
            for t in (0.84,):
                pts3 = []
                for i in range(12):
                    y = 0.2 + (6.6 if q > 0 else 5.2) * i / 11
                    w, lo, mid, top = beak_at(y, q)
                    a, b = V(s * w * 0.99, y, MID + q * mid), V(s * 0.2 * w, y, MID + q * top)
                    out = V(s * (top - mid), 0, q * w * 0.8).normalized()
                    pts3.append(a.lerp(b, t) + out * 0.02)
                pipe(o, "Accent", pts3, 0.05, 4, 1)
            for y in (-0.27, 2.63, 4.73, 6.38) if q > 0 else (-0.27, 2.63, 4.48):
                w, lo, mid, top = beak_at(y, q)
                a, b = V(s * w, y, MID + q * mid), V(s * 0.2 * w, y, MID + q * top)
                bolt(o, a.lerp(b, 0.5) + V(s * 0.06, 0, q * 0.07), (s * (top - mid), 0, q * w * 0.8), 0.13, "Gold")
                bolt(o, V(s * (w + 0.08), y, MID + q * (lo + mid) / 2), (s, 0, 0), 0.13, "Gold")
        ridge = []
        for y, top in [*((y, beak_at(y, q)[3]) for y in ends), (yt + 0.05, ht)]:
            ridge.append([(x, y, MID + q * (top + h)) for x, h in ((-0.16, -0.05), (0.16, -0.05), (0.1, 0.13), (-0.1, 0.13))])
        k.loft("Gold", FLAT, ridge)


def slant(s, q, y):
    """A plane on the slanted cheek of the beak, u forward on the right side."""
    w, lo, mid, top = beak_at(y, q)
    w2, _, mid2, top2 = beak_at(y + 0.6, q)
    a = V(s * w * 0.98, y, MID + q * mid).lerp(V(s * 0.2 * w, y, MID + q * top), 0.4)
    b = V(s * w2 * 0.98, y + 0.6, MID + q * mid2).lerp(V(s * 0.2 * w2, y + 0.6, MID + q * top2), 0.4)
    along_ = (b - a).normalized()
    up = V(-s * 0.8 * w, 0, q * (top - mid)).normalized()
    up = (up - along_ * up.dot(along_)).normalized()
    out = V(s, 0, q * 0.5)
    m = frame(a, along_, up)
    if m.col[2].to_3d().dot(out) < 0:
        # Mirrored, so that it still looks out: the outlines run backward then.
        m = frame(a, -along_, up)
    return m


def tongue(k, o):
    """The fire in the slit: a tongue with a white middle, flames that lick out at both sides, and black clamps across it."""
    spots = [(-0.4, 1.2, 0.5), (1.6, 1.4, 0.48), (3.4, 1.35, 0.42), (6.0, 1.05, 0.34), (8.2, 0.7, 0.24), (9.25, 0.2, 0.1)]
    k.loft("Glow", FLAT, [[(x * w, y, MID + z * h) for x, z in ((1, 0), (0.45, 1), (0, 1.1), (-0.45, 1), (-1, 0), (-0.45, -1), (0, -1.1), (0.45, -1))] for y, w, h in spots])
    for s in (1, -1):
        for i, y in enumerate((3.3, 3.85, 4.35, 5.65, 6.2, 6.7)):
            w = 1.36 - 0.13 * (y - 3.3)
            up = 0.2 if i % 2 else -0.2
            at = V(s * (w - 0.25), y, MID + up * 0.7)
            spun(k, "Glow", at, at + V(s * 0.4, 0.85, up * 1.5), [(0, 0.24), (0.3, 0.19), (1, 0.01)], 4)
        for y in (3.05, 5.35, 7.45):
            raised(k, "Primary", side_of(s, 0), on_flank(s, [(y - 0.2, MID - 0.95), (y + 0.2, MID - 0.95), (y + 0.12, MID), (y + 0.2, MID + 0.95), (y - 0.2, MID + 0.95), (y - 0.28, MID)]), 0.7, 1.3 if y < 7 else 1.12, 0.06)
            for z in (-0.75, 0.75):
                bolt(o, (s * (1.3 if y < 7 else 1.12), y, MID + z), (s, 0, 0), 0.12, "Accent")


def barrels(k, o):
    for q in (1, -1):
        z = MID + q * REACH
        rod(k, "Hardware", (0, -0.4, z), (0, 11.0, z), R, 14)
        muzzle(k, o, 0, z, 10.6, 11.9, 1.13, 0.76, 14)
        disc(k, "Accent", (0, 8.2, z), (0, 8.5, z), 1.1, 0, 14)
        disc(k, "Glow", (0, 8.5, z), (0, 8.7, z), 1.03, 0, 14)
        for y in (3.4, 5.0, 6.6):
            disc(o, "Primary", (0, y, z), (0, y + 0.4, z), 1.05, 0, 20, 0.05)
        for i in range(8):
            e, t = across(TAU * (i + 0.5) / 8)
            f = face(V(0, 10.98, z) + e * 1.09, t, Y, e)
            raised(o, "Glow", f, box(-0.1, -0.2, 0.1, 0.2), 0, 0.09, 0.02)
            line(o, "Gold", f @ Matrix.Translation((0, 0, 0.03)), box(-0.2, -0.3, 0.2, 0.3, 0.08), 0.07, 0.06)
    # the bridge that ties the two together, with a gold claw on each side
    pts = [(-0.7, MID - 2.65), (0.7, MID - 2.65), (1.2, MID - 2.05), (1.2, MID - 0.9), (0.55, MID), (1.2, MID + 0.9), (1.2, MID + 2.05), (0.7, MID + 2.65), (-0.7, MID + 2.65), (-1.2, MID + 2.05), (-1.2, MID + 0.9), (-0.55, MID), (-1.2, MID - 0.9), (-1.2, MID - 2.05)]
    f = end_of(1, 9.3)
    k.slab("Primary", f, turned_right(pts), 0.62, 0.1, both=True)
    k.slab("Accent", f @ Matrix.Translation((0, 0, 0.2)), inset(turned_right(pts), -0.1), 0.22, 0.04, both=True)
    for s in (1, -1):
        for z in (MID - 1.5, MID + 1.5):
            bolt(o, (s * 1.28, 9.61, z), (s, 0, 0), 0.14, "Gold")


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
        z = MID - 0.2 + q * REACH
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


def build():
    b, k, o = nodes("ForbiddenScattergun2", PAINTS, MESHES)
    neck(k, o)
    hackles(k, o)
    breech(k, o)
    barrels(k, o)
    tongue(k, o)
    # Short enough that the last third of the gun is nothing but its two slim barrels.
    short = Matrix.Translation((0, -0.5, 0)) @ Matrix.Diagonal((1, 0.8, 1, 1)) @ Matrix.Translation((0, 0.5, 0))
    with k.placed(short), o.placed(short):
        beak(k, o)
    bearing(k, o)
    return b
