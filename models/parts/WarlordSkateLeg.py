"""Warlord skate leg, "Blitz Skate" (Night Raid). A night hussar's leg: an indigo cuisse with gold frogging and a sabretache, a
tall black skating boot laced in gold with a crescent on the knee cop, and under the sole, for a skate blade, a whole cavalry
saber: hilt and knuckle bow behind the heel, the curved blade running forward, its edge glowing indigo.

The knee and the ankle turn around the drums at KNEE and ANKLE. No plate reaches across its drum, so the leg can bend: the hoses of
the thigh end on the knee drum, and the rods of the foot slide into the barrels on the calf.

Repaired on 2026-12-24: the cuisse is five lames with gold edges and rivets now, with a framed slot on its back that shows the
rams inside; the boot got a stitched seam, straps with buckles, an ankle guard and pistons; hoses run behind the knee. References:
armor by virtusincertus and a saber by Scott Calleja, both CC BY 2.0."""

from kit.kit import inset
from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(Primary="#1b1c28", Secondary="#3b33b0", Accent="#e0a82e", Hardware="#101015", Detail="#d3d9e4")


def of(piece, *colors):
    return [(kind + piece, colors) for kind in ("", "keep", "trim")]


MESHES = {
    "Primary.Thigh": of("thigh", "Primary", "Hardware"),
    "Secondary.Thigh": of("thigh", "Secondary"),
    "Accent.Thigh": of("thigh", "Accent", "Detail"),
    "Primary.Shin": of("shin", "Primary", "Hardware"),
    "Secondary.Shin": of("shin", "Secondary"),
    "Accent.Shin": of("shin", "Accent", "Detail"),
    "Glow.Shin": of("shin", "Glow"),
    "Primary.Foot": of("foot", "Primary", "Hardware", "Secondary"),
    "Accent.Foot": of("foot", "Accent"),
    "Detail.Foot": of("foot", "Detail"),
    "Glow.Foot": of("foot", "Glow"),
}
GLOW = "#6a58ff"
PLAIN = 10400

V = Vector
KNEE, ANKLE = 2.5, -13.0
Y_ = Vector(Y)


def night(point, _facing):
    """Indigo that runs white-hot toward the point of the saber."""
    hot = max(0, (point.y + 2) / 10) * (0.6 + 0.4 * min(1, flicker(point, 0.7)))
    return (0.36 + 0.5 * hot, 0.28 + 0.55 * hot, 1)


SHADES = {"Glow": night}

# Small pieces. `k` is what the far model keeps, `m` is only there close up.


def nut(p, at, out, r=0.3, ch="Detail", high=0.26, sides=6):
    at, out = V(at), V(out).normalized()
    spun(p, ch, at - out * 0.06, at + out * high, [(0, r), (1, r * 0.8)], sides)


def rivet(k, m, at, out, r=0.2, ch="Accent", far=True):
    """A round rivet. The far model has some of them, and those are simpler."""
    at, out = V(at), V(out).normalized()
    if far:
        nut(k, at, out, r, ch, 0.13, 5)
    spun(m, ch, at - out * 0.04, at + out * 0.2, [(0, r * 1.12), (0.45, r * 1.05), (1, r * 0.5)], 9)


def button(k, m, at, out, r=0.45, high=0.45, ch="Detail"):
    at, out = V(at), V(out).normalized()
    spun(k, ch, at - out * high, at + out * high * 0.95, [(0, r), (0.55, r), (1, r * 0.3)], 7)
    spun(m, ch, at - out * high, at + out * high, [(0, r * 1.1), (0.55, r * 1.1), (0.7, r * 0.95), (0.9, r * 0.6), (1, r * 0.25)], 14)


def cord(k, m, ch, points, r, sides=8, smooth=4, far=(4, 2)):
    """A round cord: with four edges in the far model, round close up."""
    small = (lambda t: r(t) * 0.93) if callable(r) else r * 0.93
    pipe(k, ch, points, small, *far)
    return pipe(m, ch, points, r, sides, smooth)


def bar(p, ch, points, width, thick, wide):
    """A flat bar with four edges through points. `wide` is the way its width runs."""
    points, wide = [V(q) for q in points], V(wide)
    rings = []
    for i, q in enumerate(points):
        ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        n = ahead.cross(wide).normalized()
        rings.append([q + wide * u + n * v for u, v in box(-width / 2, -thick / 2, width / 2, thick / 2)])
    p.loft(ch, FLAT, rings)


def rim(p, ch, f, inner, outer, low, high, c=0.12, lip=None):
    """A square frame: `inner` and `outer` are half its width and height, `low` and `high` where it starts and ends along the frame.
    With `lip` its inside ends there, higher than its outside."""
    at = lambda size, d, z: [(x, y, z) for x, y in box(-size[0] - d, -size[1] - d, size[0] + d, size[1] + d)]
    p.loft(ch, f, [at(outer, 0, low), at(outer, 0, high - c), at(outer, -c, high), at(inner, c, high), at(inner, 0, high - c), at(inner, 0, low if lip is None else lip)], caps=False)


def ram(k, m, a, mid, b, r, ch="Hardware"):
    """A piston: a black barrel from a to mid with gold bands, and a bright rod to b."""
    a, mid, b = V(a), V(mid), V(b)
    d = (mid - a).normalized()
    spun(k, ch, a, mid, [(0, r * 0.94), (1, r * 0.94)], 9)
    spun(m, ch, a, mid, [(0, r * 0.85), (0.04, r), (0.96, r), (1, r * 0.85)], 18)
    for q, wide in ((a.lerp(mid, 0.16), 0.16), (mid - d * 0.2, 0.26)):
        spun(k, "Accent", q - d * wide, q + d * wide, [(0, r * 1.12), (1, r * 1.12)], 9)
        spun(m, "Accent", q - d * (wide + 0.03), q + d * (wide + 0.03), [(0, r * 1.05), (0.2, r * 1.24), (0.8, r * 1.24), (1, r * 1.05)], 18)
    spun(k, "Detail", mid - d * 0.1, b, [(0, r * 0.5), (1, r * 0.5)], 7)
    spun(m, "Detail", mid - d * 0.1, b, [(0, r * 0.53), (1, r * 0.53)], 14)


def hose(k, m, points, clamps, r=0.36):
    """A black hose with a gold nut at both ends and steel clamps, each with a foot at `stand`."""
    path = cord(k, m, "Hardware", points, r, 10, 4)
    for a, b in ((path[0], path[2]), (path[-1], path[-3])):
        d = (b - a).normalized()
        spun(k, "Accent", a - d * 0.1, a + d * 0.55, [(0, r * 1.5), (1, r * 1.35)], 6)
        spun(m, "Accent", a + d * 0.5, a + d * 0.8, [(0, r * 1.25), (0.6, r * 1.25), (1, r * 1.05)], 14)
    for i, stand in clamps:
        q, d = path[i], (path[i + 1] - path[i - 1]).normalized()
        spun(k, "Detail", q - d * 0.2, q + d * 0.2, [(0, r * 1.3), (1, r * 1.3)], 7)
        spun(m, "Detail", q - d * 0.24, q + d * 0.24, [(0, r * 1.2), (0.25, r * 1.4), (0.75, r * 1.4), (1, r * 1.2)], 14)
        spun(k, "Accent", q, V(stand), [(0, r * 0.7), (1, r * 0.8)], 6)


def joint(k, m, x, z, r):
    """The drum of a joint."""
    spun(k, "Hardware", (-x, 0, z), (x, 0, z), [(0, r * 0.66), (0.04, r * 0.94), (0.2, r * 0.95), (0.23, r * 0.82), (0.77, r * 0.82), (0.8, r * 0.95), (0.96, r * 0.94), (1, r * 0.66)], 14)
    for s in (-1, 1):
        spun(k, "Accent", (s * x, 0, z), (s * (x + 0.23), 0, z), [(0, r * 0.52), (1, r * 0.46)], 10)
    lug(m, (-x, 0, z), (x, 0, z), r)


# The thigh and the boot are both six-sided. This is their outline, as (x, y), from the rear left corner around to the right.
CUISSE = [(-3.2, -3.4), (3.2, -3.4), (4.6, -0.6), (3.4, 3.4), (-3.4, 3.4), (-4.6, -0.6)]
BOOT = [(-2.6, -2.8), (2.6, -2.8), (3.7, -0.4), (2.5, 2.6), (-2.5, 2.6), (-3.7, -0.4)]
# How wide the boot is at each height.
SHAFT = ((-11.6, 0.75), (-9.0, 0.86), (-4.4, 1.34), (-1.2, 1.25), (-0.4, 0.9))


def boot_at(z):
    for (z0, k0), (z1, k1) in zip(SHAFT, SHAFT[1:]):
        if z <= z1:
            return k0 + (k1 - k0) * (z - z0) / (z1 - z0)
    return SHAFT[-1][1]


def around(z, pts, size, cut=0.3, gap=None):
    """The outline at one height with its corners cut off. `gap` = (edge, half its width, y of its floor) leaves a slot in one edge."""
    pts = [V((x * size, y * size, z)) for x, y in pts]
    ring_ = []
    for i, q in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        ring_ += [q + (a - q).normalized() * cut, q + (b - q).normalized() * cut]
        if gap and gap[0] == i:
            side = 1 if b.x > q.x else -1
            _, half, floor = gap
            ring_ += [V((-side * half, q.y, z)), V((-side * half, floor, z)), V((side * half, floor, z)), V((side * half, q.y, z))]
    return ring_


def lame(k, m, pts, low, high, gap=None, lip=0.32, rivets=(), far=()):
    """One lame, from its lower edge `low` to its upper one `high`, both as (height, size). It wears a thin gold edge and a row of
    rivets at `rivets`, a list of (edge, how far along it). The far model has those in `far`."""
    (z0, s0), (z1, s1) = low, high
    size = lambda z: s0 + (s1 - s0) * (z - z0) / (z1 - z0)
    k.loft("Secondary", FLAT, [around(z0, pts, s0, gap=gap), around(z1, pts, s1, gap=gap)])
    ring_ = lambda z, more: around(z, pts, size(z) + more, gap=gap)
    k.loft("Accent", FLAT, [ring_(z0 - 0.07, 0.0), ring_(z0 + 0.03, 0.028), ring_(z0 + lip - 0.08, 0.028), ring_(z0 + lip, -0.004)])
    for spot in rivets:
        edge, t = spot
        z = z0 + lip + 0.38
        a, b = (V((*pts[i % 6], 0)) * size(z) for i in (edge, edge + 1))
        q = a.lerp(b, t)
        q.z = z
        out = V(((b - a).y, -(b - a).x, 0)).normalized()
        rivet(k, m, q, out + V((0, 0, (s0 - s1) * -2.5 / (z1 - z0))), 0.19, far=spot in far)


# The five lames of the cuisse, from the top: (height, size) of the lower edge and of the upper one.
LAMES = [((20.4, 1.2), (22.0, 0.8)), ((18.0, 1.262), (20.9, 1.1)), ((15.5, 1.1), (18.4, 1.18)), ((13.0, 1.03), (15.9, 0.96)), ((10.6, 0.93), (13.4, 0.9))]


def cuisse_at(z):
    """How wide the outside of the cuisse is at a height."""
    (z0, s0), (z1, s1) = next(both for both in LAMES if z >= both[0][0])
    return s0 + (s1 - s0) * (z - z0) / (z1 - z0)


def thigh(k, m, n):
    k.slab("Primary", frame((0, 0, 23.8), X, Y), box(-4.4, -4.0, 4.4, 4.0, 1.4), 1.2, 0.3)
    k.slab("Accent", frame((0, 0, 23.3), X, Y), box(-4.7, -4.3, 4.7, 4.3, 1.5), 0.45, 0.14)
    spun(k, "Hardware", (0, 0, 23.4), (0, 0, 21.4), [(0, 2.45), (1, 2.5)], 14)
    spun(m, "Hardware", (0, 0, 23.4), (0, 0, 21.4), [(0, 2.6), (0.4, 2.6), (0.45, 2.95), (0.6, 2.95), (0.65, 2.6), (1, 2.6)], 32)
    # The cuisse: five lames that overlap downward and swell at the top. The slot in the back goes through two of them.
    slot = (0, 1.85, -2.3)
    for i, (low, high) in enumerate(LAMES):
        cut = slot if i in (2, 3) else None
        back = [(0, 0.07), (0, 0.93)] if cut else [(0, t) for t in (0.08, 0.29, 0.5, 0.71, 0.92)]
        front = [(3, t) for t in (0.08, 0.92)] + ([(3, 0.36), (3, 0.64)] if i == 0 else [])
        sides = [(e, t) for e in (1, 5) for t in (0.25, 0.75)] + [(e, t) for e in (2, 4) for t in (0.2, 0.5, 0.8)] if i < 3 else [(2, 0.8), (4, 0.2), (1, 0.25), (5, 0.75)]
        lame(k, m, CUISSE, low, high, cut, rivets=back + front + sides, far=back[::2] + front[:2] + [(1, 0.25), (5, 0.75), (2, 0.5), (4, 0.5)])
    k.loft("Accent", FLAT, [around(z, CUISSE, s) for z, s in ((21.5, 0.9), (21.6, 0.955), (21.8, 0.9), (21.86, 0.8))])
    k.loft("Primary", FLAT, [around(z, CUISSE, s, 0.25) for z, s in ((5.6, 0.62), (8.0, 0.8), (10.8, 0.82))])
    # The slot: a dark tray in a gold frame, with two rams and a stack of springs at work inside.
    f = face((0, -4.1, 15.5), X, (0, -0.07, 1), (0, -1, 0))
    rim(k, "Accent", f, (1.6, 1.97), (2.15, 2.52), -1.0, 0.12, lip=-0.25)
    rim(k, "Hardware", f, (1.72, 2.09), (1.95, 2.32), -1.75, -0.4, 0.05)
    k.slab("Hardware", f @ Matrix.Translation((0, 0, -1.95)), box(-1.84, -2.2, 1.84, 2.2), 0.3, 0.05)
    at = lambda x, z, w: f @ V((x, z, w))
    for s in (-1, 1):
        ram(k, m, at(s * 0.98, -1.9 * s, -0.95), at(s * 0.98, 0.35 * s, -0.95), at(s * 0.98, 1.95 * s, -0.95), 0.44, "Primary")
        for z in (-1.7, 1.7):
            for spots, y in ((k, 2.25), (m, 0.85)):
                nut(spots, at(s * 1.88, math.copysign(y, z), 0.1), f.to_3x3() @ V(Z), 0.2, "Detail", 0.16)
    spun(k, "Detail", at(0, -1.95, -1.1), at(0, 1.95, -1.1), [(0, 0.15), (1, 0.15)], 6)
    for z in (-1.3, -0.65, 0, 0.65, 1.3):
        spun(k, "Detail", at(0, z - 0.12, -1.1), at(0, z + 0.12, -1.1), [(0, 0.38), (1, 0.38)], 8)
        spun(m, "Detail", at(0, z - 0.17, -1.1), at(0, z + 0.17, -1.1), [(0, 0.34), (0.3, 0.46), (0.7, 0.46), (1, 0.34)], 16)
    # Hussar frogging: gold cords across the front, each ending in a button.
    for i, z in enumerate((19.45, 16.95, 14.4, 12.0)):
        half = 3.1 - 0.25 * i
        y = 3.4 * cuisse_at(z) + 0.16
        path = [(-half, y - 0.1, z + 0.4), (-half * 0.5, y, z - 0.2), (0, y + 0.1, z + 0.2), (half * 0.5, y, z - 0.2), (half, y - 0.1, z + 0.4)]
        cord(k, m, "Accent", path, 0.24)
        for x in (-half, 0, half):
            button(k, m, (x, y - 0.2, z + 0.35), Y)
    # The sabretache, a hussar's flat satchel, hung on each side by two straps.
    for s in (-1, 1):
        side = frame((s * 4.5, 0, 0), Y_ * s, Z)
        shape = [(-2.6, 14.6), (-3.0, 9.4), (-1.6, 8.6), (0, 6.6), (1.6, 8.6), (3.0, 9.4), (2.6, 14.6)]
        k.slab("Accent", side, shape, 0.6, 0.18)
        k.slab("Secondary", side @ Matrix.Translation((0, 0, 0.5)), inset_pts(shape, 0.55), 0.45, 0.14)
        # A gold star on it.
        star = [(math.cos(TAU * i / 8) * r, 11.4 + math.sin(TAU * i / 8) * r) for i, r in enumerate((1.6, 0.42) * 4)]
        k.loft("Accent", side, [[(y, z, 0.85) for y, z in star], [(y, z, 1.0) for y, z in star], [(y * 0.08, 11.4 + (z - 11.4) * 0.08, 1.36) for y, z in star]])
        for y in (-1.8, 1.8):
            wide = 4.6 * cuisse_at(18.1) - (0.62 if y > 0 else 0.42)
            path = [(s * 5.0, y, 14.2), (s * 5.35, y, 16.0), (s * (wide + 0.32), y * 0.98, 18.1), (s * (wide - 0.1), y * 0.94, 19.8)]
            bar(k, "Primary", path, 0.62, 0.26, Y)
            nut(k, (s * (wide + 0.0), y * 0.94, 19.45), (s, 0.0, 0.2), 0.34, "Accent", 0.3)
            nut(k, (s * 5.1, y, 14.0), (s, 0, 0), 0.4, "Detail", 0.36)
            m.bolt(side, y * s, 14.0, 0.62, 0.36, "Detail")
    for s in (-1, 1):  # frame down to the knee
        side = frame((s * 3.6, 0, 0), Y_ * s, Z)
        k.slab("Primary", side, [(s * y, z) for y, z in ((-1.7, 1.2), (1.7, 1.2), (2.6, 6.6), (-2.6, 6.6))][::s], 1.0, 0.28)
        nut(k, (s * 4.6, 0, 5.0), (s, 0, 0), 0.45, "Detail", 0.36)
        m.bolt(side, 0, 5.0, 1.05, 0.45, "Detail")
        for y in (-1.7, 1.7):
            nut(n, (s * 4.6, y, 5.9), (s, 0, 0), 0.26, "Accent", 0.2)
        nut(n, (s * 1.0, -2.1, 5.9), (0, -1, 0), 0.2, "Hardware", 0.2)
    spun(k, "Hardware", (0, 0, 6.2), (0, 0, 3.8), [(0, 2.1), (0.5, 1.5), (1, 1.5)], 12)
    spun(m, "Hardware", (0, 0, 6.2), (0, 0, 3.8), [(0, 2.2), (0.5, 1.6), (1, 1.6)], 24)
    joint(k, m, 4.8, KNEE, 2.2)
    # Hoses behind the knee, from the black of the thigh to the drum they feed.
    for s in (-1, 1):
        path = [(s * 1.9, -2.3, 9.7), (s * 2.1, -3.3, 8.9), (s * 2.3, -3.45, 7.0), (s * 2.35, -3.3, 5.0), (s * 2.35, -2.5, 3.6), (s * 2.35, -1.5, 3.2)]
        hose(k, m, path, [(7, (s * 2.0, -2.0, 7.4)), (12, (s * 2.2, -1.5, 5.0))])
    # A ribbed plate between them, and a wider one in front.
    for s, wide in ((-1, 1.0), (1, 1.9)):
        k.slab("Hardware", face((0, s * 2.6, 8.3), X, (0, s * 0.24, 1), (0, s, 0)), box(-wide, -1.9, wide, 1.9, 0.35), 0.3, 0.1)
        for z in (-1.1, 0, 1.1):
            y = s * (2.98 + z * 0.24)
            bar(k, "Accent", [(-wide + 0.25, y, 8.3 + z), (wide - 0.25, y, 8.3 + z)], 0.3, 0.2, Z)


def shin(k, m, n):
    for s in (-1, 1):
        side = frame((s * 4.9, 0, 0), Y_ * s, Z)
        k.slab("Accent", side, [(s * y, z) for y, z in ((-1.2, -2.2), (1.2, -2.2), (1.6, 2.0), (0, 3.7), (-1.6, 2.0))][::s], 0.6, 0.18)
        spun(k, "Detail", (s * 5.4, 0, KNEE), (s * 5.95, 0, KNEE), [(0, 0.8), (1, 0.5)], 8)
        spun(k, "Primary", (s * 3.6, 0, ANKLE), (s * 4.85, 0, ANKLE), [(0, 1.44), (0.75, 1.44), (1, 0.9)], 12)
        spun(m, "Primary", (s * 3.6, 0, ANKLE), (s * 4.9, 0, ANKLE), [(0, 1.5), (0.4, 1.5), (0.45, 1.38), (0.55, 1.38), (0.6, 1.5), (0.8, 1.5), (1, 1.0)], 24)
        nut(k, (s * 4.86, 0, ANKLE), (s, 0, 0), 0.6, "Detail", 0.4)
        m.bolt(frame((s * 4.9, 0, ANKLE), Y_ * s, Z), 0, 0, 0, 0.55, "Detail")
        nut(k, (s * 5.45, 0, -1.4), (s, 0, 0), 0.32, "Detail", 0.26)
    k.loft("Primary", FLAT, [around(z, BOOT, s) for z, s in SHAFT])
    # The turned-down cuff of the boot, indigo with gold rims.
    k.loft("Secondary", FLAT, [around(z, BOOT, s) for z, s in ((-2.7, 1.33), (-0.8, 1.38))])
    for z, s in ((-2.75, 1.36), (-0.8, 1.42)):
        k.loft("Accent", FLAT, [around(z - 0.27, BOOT, s - 0.02), around(z - 0.15, BOOT, s), around(z + 0.15, BOOT, s), around(z + 0.27, BOOT, s - 0.02)])
    # Laces in gold, crossing between steel hooks up the front.
    front = lambda z: 2.6 * boot_at(z)
    rows = (-10.7, -9.0, -7.2, -5.4)
    for z0, z1 in zip(rows, rows[1:]):
        for s in (-1, 1):
            a, b = (s * 1.5, front(z0) + 0.2, z0), (-s * 1.5, front(z1) + (0.2 if s > 0 else 0.34), z1)
            pipe(k, "Accent", [a, b], 0.2, 4, 1)
            pipe(m, "Accent", [a, b], 0.22, 10, 1)
    for z in rows:
        for x in (-1.6, 1.6):
            button(k, m, (x, front(z) + 0.1, z), Y, 0.45, 0.4)
    # Two straps around the boot that end beside the laces, each with a buckle on both sides.
    open_ = (3, 2.05, 1.0)
    for z in (-6.3, -9.4):
        size = lambda at: boot_at(at) + 0.085
        k.loft("Secondary", FLAT, [around(z - 0.42, BOOT, size(z - 0.42), gap=open_), around(z + 0.42, BOOT, size(z + 0.42), gap=open_)])
        for s in (-1, 1):
            a, b = V((s * 3.7, -0.4, 0)) * size(z), V((s * 2.5, 2.6, 0)) * size(z)
            t = (b - a).normalized()
            q = a.lerp(b, 0.56)
            q.z = z
            f = face(q, t, (0, 0, 1), (abs(t.y) * s, 0.38, 0))
            f = face(q, t, (-f.col[2][0] * -0.15, -f.col[2][1] * -0.15, 1), f.col[2].to_3d())
            rim(k, "Detail", f, (0.42, 0.42), (0.72, 0.72), -0.12, 0.26, 0.08)
            bar(k, "Accent", [f @ V((-0.62, 0, 0.2)), f @ V((0.62, 0, 0.24))], 0.18, 0.2, f.col[1].to_3d())
            for far in (0.95, 1.3):
                nut(m, f @ V((-far, 0, 0)), f.col[2].to_3d(), 0.12, "Accent", 0.08, 8)
    # The seam up the back: a black welt that is stitched in gold.
    back = lambda z, more: V((0, -2.8 * boot_at(z) - more, z))
    bar(k, "Hardware", [back(z, 0.02) for z in (-3.9, -4.5, -9.0, -11.0)], 1.3, 0.3, X)
    for z in (-4.1, -5.05, -6.95, -7.95, -9.95):
        for p, s in ((k, 1), (m, -1)):
            bar(p, "Accent", [back(z, 0.24) + V((-0.46 * s, 0, 0)), back(z - 0.62, 0.24) + V((0.46 * s, 0, 0))], 0.17, 0.17, V((0.8 * s, 0, 0.6)))
    # Pistons on both sides of the seam. Their rods are on the foot.
    for s in (-1, 1):
        x = s * 1.42
        ram(k, m, (x, -3.35, -7.0), (x, -3.35, -11.2), (x, -3.35, -11.5), 0.4)
        k.slab("Primary", face((x, -2.6, -6.9), X, Z, (0, -1, 0)), box(-0.62, -0.7, 0.62, 0.6, 0.2), 1.1, 0.15)
        nut(k, (x + s * 0.6, -3.3, -6.95), (s, 0, 0), 0.32, "Detail", 0.24)
    # The ankle guard: a flared collar, and a plate on each side that comes down over the drum.
    guard = lambda z, more: around(z, BOOT, 0.8 + (-10.3 - z) * 0.045 + more, 0.25)
    k.loft("Primary", FLAT, [guard(-11.75, 0.04), guard(-10.5, 0.06), guard(-10.35, 0.0)])
    k.loft("Accent", FLAT, [guard(-11.9, 0.03), guard(-11.8, 0.07), guard(-11.5, 0.08), guard(-11.4, 0.04)])
    for s in (-1, 1):
        side = frame((s * 3.0, 0, 0), Y_ * s, Z)
        shape = [(-1.5, -12.6), (1.5, -12.6), (2.0, -11.0), (1.1, -9.9), (-1.1, -9.9), (-2.0, -11.0)]
        k.slab("Accent", side, shape, 0.62, 0.14)
        k.slab("Primary", side @ Matrix.Translation((0, 0, 0.5)), inset_pts(shape, 0.3), 0.3, 0.1)
        for y in (-0.8, 0.8):
            rivet(k, m, (s * 3.8, y, -10.75), (s, 0, 0), 0.2, "Detail")
    # The knee cop: a pointed plate with a gold rim, and a crescent moon with an indigo stone. Two arms hold it.
    cop = face((0, 4.0, 0.2), X, Z, (0, 1, 0))
    shape = [(-3.6, 0.0), (-2.0, -2.6), (0, -3.6), (2.0, -2.6), (3.6, 0.0), (2.4, 2.2), (0, 3.6), (-2.4, 2.2)]
    k.slab("Accent", cop, shape, 0.7, 0.2)
    k.slab("Primary", cop @ Matrix.Translation((0, 0, 0.55)), inset_pts(shape, 0.55), 0.55, 0.2)
    moon = [(math.cos(a) * 2.0, 5.35, 0.2 + math.sin(a) * 2.0) for a in [math.radians(40 + 28 * i) for i in range(11)]]
    cord(k, m, "Accent", moon, lambda t: 0.08 + 0.55 * math.sin(math.pi * t), 12, 2, (5, 1))
    spun(k, "Glow", (0.2, 5.1, 0.2), (0.2, 5.75, 0.2), [(0, 0.95), (0.5, 0.8), (1, 0.3)], 8)
    for s in (-1, 1):
        bar(k, "Hardware", [(s * 1.3, 2.4, -0.5), (s * 1.3, 3.4, 0.3), (s * 1.3, 4.1, 0.9)], 0.6, 0.4, X)
        for x, z in ((2.65, 0.2), (1.55, -2.15)):
            rivet(k, m, (s * x, 5.08, z), Y, 0.18, "Detail", far=x > 2)
    # The night raider's cloak: long swept plates that flare out behind and beside the calf.
    for s in (-1, 1):
        for i, (top, far) in enumerate(((-1.6, -7.8), (-4.4, -6.9), (-7.2, -5.6))):
            lean = Vector((s * 0.33, -0.94, 0.0)).normalized()
            root = Vector((s * (3.3 - 0.25 * i), -0.6, top))
            fin = frame(root, lean, Z)
            reach = -far - 2.0 + 1.2
            k.slab("Secondary" if i != 1 else "Accent", fin, [(0, 0.2), (reach, 2.0), (reach - 2.0, -0.6), (0, -2.6)], 0.5, 0.15)
            edge = [root + V((0, 0, 0.2)), root + V((0, 0, 2.0)) + lean * reach]
            pipe(k, "Accent" if i != 1 else "Secondary", edge, 0.2, 4, 1)
            pipe(m, "Accent" if i != 1 else "Secondary", edge, 0.22, 10, 1)
            # Two quills on each plate, on its outside and its inside, and the bolt that holds it.
            for z0, z1 in ((-0.7, 1.05), (-1.6, 0.15)):
                quill = [fin @ V((0.9, z0 + 0.25, 0.25)), fin @ V((reach - 1.8, z1 - 0.45, 0.25))]
                bar(m, "Accent" if i != 1 else "Secondary", quill, 0.13, 0.64, fin.col[1].to_3d())
    joint(k, m, 3.6, ANKLE, 1.7)
    # Hoses that run on from the knee, over the cuff and down beside the seam.
    for s in (-1, 1):
        path = [(s * 2.1, -1.7, -0.5), (s * 2.2, -2.6, 0.35), (s * 2.3, -4.0, 0.0), (s * 2.3, -4.45, -1.6), (s * 2.2, -4.35, -3.6), (s * 1.9, -3.05, -5.3)]
        hose(k, m, path, [(13, (s * 2.2, -3.6, -2.2))], 0.34)
        nut(n, (s * 3.0, -1.2, -0.42), Z, 0.3, "Detail", 0.2)
        nut(n, (s * 1.2, -1.6, -0.42), Z, 0.3, "Hardware", 0.2)
        nut(n, (s * 4.4, -1.0, -2.2), (s, 0, 0), 0.2, "Secondary", 0.1)


def inset_pts(shape, d):
    return [(v.x, v.y) for v in inset(shape, d)]


# The saber's blade: (y, height of its back, height of its edge). It curves up to the point, as a sabre and a skate both do.
BLADE = [
    (-4.6, -21.0, -24.2),
    (-2.0, -21.3, -24.7),
    (1.0, -21.4, -24.9),
    (3.6, -20.9, -24.6),
    (5.6, -19.8, -23.5),
    (7.0, -18.3, -21.6),
    (8.0, -16.2, -17.4),
]


def foot(k, m, n):
    spun(k, "Primary", (0, 0, -14.4), (0, 0, -16.2), [(0, 1.52), (1, 2.5)], 14)
    spun(m, "Primary", (0, 0, -14.4), (0, 0, -16.2), [(0, 1.6), (0.3, 1.9), (0.36, 2.15), (1, 2.6)], 28)
    # The foot of the boot: heel counter, instep and a rounded toe, on a layered sole.
    cut = lambda w, z, y: [(-w, y, -17.6), (w, y, -17.6), (w, y, z - 0.7), (w * 0.6, y, z), (-w * 0.6, y, z), (-w, y, z - 0.7)]
    last = ((2.6, -15.6, -5.4), (3.4, -14.8, -3.8), (3.6, -14.8, 0.6), (3.5, -16.0, 3.4), (2.9, -16.4, 5.6), (1.4, -16.9, 6.9))
    k.loft("Primary", FLAT, [cut(*row) for row in last])
    sole = [(-2.8, -5.8), (2.8, -5.8), (4.0, -3.6), (4.0, 3.6), (2.6, 6.4), (0, 7.4), (-2.6, 6.4), (-4.0, 3.6), (-4.0, -3.6)]
    k.slab("Accent", frame((0, 0, -18.0), X, Y), sole, 0.5, 0.15)
    for s in (-1, 1):
        cord(k, m, "Accent", [(s * 3.5, -4.2, -16.0), (s * 3.75, 0.4, -15.8), (s * 3.5, 4.0, -16.8), (s * 2.0, 6.4, -17.3)], 0.22)
        for y in (-2.6, 0.2, 3.0):
            nut(k, (s * 3.4, y, -16.8), (s, 0, 0), 0.45, "Detail", 0.5)
            spun(m, "Detail", (s * 3.3, y, -16.8), (s * 4.0, y, -16.8), [(0, 0.52), (0.5, 0.52), (0.7, 0.45), (1, 0.2)], 14)
        # The rods of the pistons on the calf, on a clevis on the heel.
        x = s * 1.42
        k.slab("Primary", face((x, -3.35, -15.6), X, Y, Z), box(-0.62, -0.7, 0.62, 0.7, 0.2), 1.25, 0.15)
        spun(k, "Detail", (x, -3.35, -14.8), (x, -3.35, -10.2), [(0, 0.24), (1, 0.24)], 7)
        spun(m, "Detail", (x, -3.35, -14.8), (x, -3.35, -10.2), [(0, 0.26), (1, 0.26)], 14)
        spun(k, "Accent", (x, -3.35, -14.45), (x, -3.35, -13.95), [(0, 0.42), (1, 0.36)], 7)
        nut(k, (x + s * 0.6, -3.35, -14.66), (s, 0, 0), 0.26, "Detail", 0.2)
        # Stitches along the heel.
        for i in range(3):
            z = -16.0 - 0.45 * i
            bar(m, "Accent", [(s * 0.55, -5.42, z), (s * 0.12, -5.42, z - 0.25)], 0.14, 0.14, V((0.5 * s, 0, 0.86)))
    k.slab("Hardware", face((0, -5.3, -16.6), X, Z, (0, -1, 0)), [(-1.5, -0.95), (1.5, -0.95), (1.9, 0.0), (0.8, 0.85), (-0.8, 0.85), (-1.9, 0.0)], 0.3, 0.1)
    for x in (-1.2, 1.2):
        nut(k, (x, -5.6, -16.75), (0, -1, 0), 0.24, "Detail", 0.18)
    # Two stanchions that clamp the back of the saber, as the plates of a skate hold its runner.
    for y in (-3.0, 3.0):
        k.slab("Detail", frame((-1.0, 0, 0), Y, Z), [(y - 0.7, -21.6), (y + 0.7, -21.6), (y + 1.7, -18.0), (y - 1.7, -18.0)], 2.0, 0.3)
        for s in (-1, 1):
            nut(k, (s * 1.0, y, -19.4), (s, 0, 0), 0.62, "Accent", 0.45)
            m.bolt(frame((s * 1.0, 0, 0), Y_ * s, Z), y * s, -19.4, 0, 0.55, "Accent")
    # The blade, broad enough to show from the front, with a fuller, a bright ridge and a glowing edge.
    k.loft(
        "Detail",
        FLAT,
        [
            [(-0.45, y, top), (0.45, y, top), (0.95, y, top - 0.55), (0.3, y, low), (-0.3, y, low), (-0.95, y, top - 0.55)]
            for y, top, low in BLADE
        ],
    )
    for s in (-1, 1):
        cord(k, m, "Primary", [(s * 0.82, y, top - 0.95) for y, top, _low in BLADE[:-2]], 0.22)
        cord(k, m, "Glow", [(s * 0.7, y, low + (top - low) * 0.2) for y, top, low in BLADE], lambda t: 0.3 * (1 - 0.6 * t))
    cord(k, m, "Glow", [(0, y, low) for y, _top, low in BLADE], lambda t: 0.28 * (1 - 0.5 * t))
    # The hilt behind the heel: guard, wrapped grip, pommel, knuckle bow and sword knot.
    k.slab(
        "Accent",
        face((0, -5.0, -22.9), X, Z, (0, 1, 0)),
        [(-1.5, -2.0), (1.5, -2.0), (2.4, 0), (1.5, 2.0), (-1.5, 2.0), (-2.4, 0)],
        0.7,
        0.22,
    )
    grip = V((0, -2.1, 1.2))
    spun(k, "Primary", (0, -5.1, -22.8), (0, -7.2, -21.6), [(0, 0.88), (1, 0.74)], 9)
    spun(m, "Primary", (0, -5.1, -22.8), (0, -7.2, -21.6), [(0, 0.95), (0.5, 0.85), (1, 0.8)], 18)
    for i in range(4):
        a = V((0, -5.1, -22.8)) + grip * (0.14 + 0.22 * i)
        spun(k, "Accent", a, a + V((0, -0.2, 0.114)), [(0, 1.0), (1, 1.0)], 9)
        spun(m, "Accent", a, a + V((0, -0.2, 0.114)), [(0, 0.88), (0.5, 1.06), (1, 0.88)], 18)
    spun(k, "Accent", (0, -7.1, -21.65), (0, -7.95, -21.15), [(0, 0.85), (0.4, 1.08), (1, 0.4)], 9)
    spun(m, "Accent", (0, -7.1, -21.65), (0, -7.95, -21.15), [(0, 0.9), (0.4, 1.15), (0.7, 1.0), (1, 0.45)], 18)
    cord(k, m, "Accent", [(0, -5.0, -24.6), (0, -6.6, -24.6), (0, -7.8, -23.0), (0, -7.6, -21.4)], 0.34, 10, 5, (5, 2))
    for x in (-0.6, 0, 0.6):
        cord(k, m, "Secondary", [(0, -7.5, -21.6), (x * 1.6, -7.8, -22.8), (x * 2.2, -7.7, -24.4)], lambda t: 0.16 + 0.22 * t, 8, 4)
    # A mesh with nothing but kept and close-up pieces would keep those for close up, torn to shards, in the far model.
    for s in (-1, 1):
        nut(n, (s * 2.6, 0, -15.1), Z, 0.3, "Primary", 0.2)
        nut(n, (s * 1.9, -5.0, -17.5), Z, 0.3, "Accent", 0.2)
        nut(n, (s * 1.0, 3.0, -18.55), (s, 0, 0), 0.26, "Detail", 0.2)


def build():
    b = Remake("WarlordSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.45, 0.3), Secondary=(0.5, 0.35), Accent=(0.9, 0.28), Hardware=(0.3, 0.6), Detail=(0.95, 0.2))
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node(f"keep{name}", soft=0), b.node(f"trim{name}", soft=0, ornament=True), b.node(name, soft=0))
    return b
