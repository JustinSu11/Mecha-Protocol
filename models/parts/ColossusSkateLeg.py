"""Colossus skate leg, "Boulder Runner". The leg rolls on a boulder that a glacier ground round. Dark forged iron with ice that has
grown out of its seams: crystals on the thigh around a frozen heart behind bars, on the shin and over the yoke of the boulder.

The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend.

Repaired on 2026-12-24: the boulder is a wheel now, with an iron band with cleats, bolted hubs and real bearings; clusters of cut
crystals took the place of the ice blocks; the thigh wears riveted lames with a piston behind them, and the shin has beams twice
as thick; the hip plate covers the whole top. References: a steam roller by Eric.Ray, landing gear by Travis Wise and glacier ice
by nomad_sw18, all CC BY 2.0."""

from kit.fine import blend, stains
from kit.kit import inset
from kit.remake import *  # noqa: F403
from mathutils.bvhtree import BVHTree

GRADE = "Colossus"
# Hardware is the black of the joints and Detail the bright worn steel of rods and bolts. Both are shades of another paint.
PAINTS = dict(
    Primary="#52bdec",
    Secondary="#3a4654",
    Accent="#6c6f72",
    Hardware="#191c21",
    Detail="#a9b4bd",
    Ivory="#e4f4fb",
)


def of(piece, *colors):
    return [(kind + piece, colors) for kind in ("", "keep", "trim")]


MESHES = {
    "Primary.Thigh": of("thigh", "Primary"),
    "Secondary.Thigh": of("thigh", "Secondary", "Hardware"),
    "Detail.Thigh": of("thigh", "Ivory", "Detail"),
    "Primary.Shin": of("shin", "Primary"),
    "Secondary.Shin": of("shin", "Secondary", "Hardware"),
    "Detail.Shin": of("shin", "Ivory", "Detail"),
    "Primary.Foot": of("foot", "Primary"),
    "Secondary.Foot": of("foot", "Secondary", "Hardware"),
    "Detail.Foot": of("foot", "Ivory", "Detail"),
    "Glow.Thigh": of("thigh", "Glow"),
    "Accent.Wheels1": of("wheels1", "Accent", "Secondary", "Hardware"),
    "Primary.Wheels2": of("wheels2", "Primary"),
}
GLOW = "#6fe8ff"
PLAIN = 10400

V = Vector
KNEE, ANKLE = 4.0, -9.0
# The boulder: how far its cleats reach and the height of its middle.
RADIUS, AXLE = 6.7, -18.28


def heart(point, _facing):
    share = 0.45 + 0.55 * max(0, 1 - math.hypot(point.x / 2.6, (point.z - 14) / 4.2))
    share *= 0.8 + 0.35 * min(1, flicker(point, 1.1))
    return (min(1, share * share * 0.6), min(1, share * 0.95), 1)


SHADES = {"Glow": heart}


def grime(points, _facing, base):
    """The boulder close up: dark patches where meltwater ran over the stone and the iron."""
    return blend(base, base * (0.42, 0.44, 0.5), stains(points, 0.55) * 0.85)


FINE = {"Accent": (grime, 9000)}


# Ice.


def crystal(p, base, tip, r, ch="Primary", sides=6, turn=0.3):
    """A six-sided shard of ice with a pointed end."""
    a, b = V(base), V(tip)
    f = along(a, b)
    long = (b - a).length
    p.loft(ch, FLAT, [[f @ V((x, y, long * u)) for x, y in poly(sides, r * k, turn)] for u, k in ((0, 0.75), (0.25, 1.0), (0.66, 0.7), (1.0, 0.05))])


def inside(q):
    """What would leave the part's room is broken off flat there."""
    return V((max(-5.95, min(5.95, q.x)), max(-7.9, min(7.9, q.y)), min(24.6, q.z)))


def cut_ice(k, m, base, tip, r, dice, sides=5, cracks=0):
    """One cut crystal: a white body that shows at its edges and its slanted end, and a blue pane on each side."""
    base, tip = V(base), V(tip)
    f, long = along(base, tip), (tip - base).length
    turn = dice.uniform(0, TAU)
    way = [turn + TAU * (i + dice.uniform(-0.16, 0.16)) / sides for i in range(sides)]
    reach = [dice.uniform(0.86, 1.1) for _ in way]
    lean = dice.uniform(0, TAU)
    rows = []
    for t, wide in ((0, 0.72), (0.66, 1.0), (1.0, 0.36)):
        ring = []
        for a, much in zip(way, reach):
            # The shoulder and the end are cut at a slant, so no two crystals look the same.
            slant = (0, 0.09, 0.05)[len(rows)] * long * math.cos(a - lean)
            off = V((math.cos(lean), math.sin(lean), 0)) * (-r * 0.25 if t == 1 else 0)
            ring.append(inside(f @ (V((math.cos(a) * r * wide * much, math.sin(a) * r * wide * much, t * long + slant)) + off)))
        rows.append(ring)
    k.loft("Ivory", FLAT, rows)
    middle = (base + tip) / 2
    panes = [(rows[0][i], rows[0][(i + 1) % sides], rows[1][(i + 1) % sides], rows[1][i]) for i in range(sides)]
    ends = [(rows[1][i], rows[1][(i + 1) % sides], rows[2][(i + 1) % sides], rows[2][i]) for i in range(sides)]
    blue = []
    for j, corners in enumerate(panes + ends):
        n = (corners[2] - corners[0]).cross(corners[3] - corners[1])
        if n.length < 0.2:
            continue
        n.normalize()
        at = sum(corners, V()) / 4
        if n.dot(at - middle) < 0:
            n = -n
        # Snow lies on whatever looks up.
        if n.z > (0.72 if j < sides else 0.12):
            continue
        rim = min(0.2, r * 0.16)
        ring = []
        for i, q in enumerate(corners):
            a, b = (corners[i - 1] - q), (corners[(i + 1) % 4] - q)
            ring.append(q + (a.normalized() if a.length > 0.01 else a) * rim + (b.normalized() if b.length > 0.01 else b) * rim)
        size = min((ring[0] - ring[1]).length + (ring[2] - ring[3]).length, (ring[1] - ring[2]).length)
        if size < 0.85:
            continue
        k.loft("Primary", FLAT, [[q - n * 0.12 for q in ring], [q + n * 0.13 for q in ring]])
        blue.append((ring, n, at))
    blue.sort(key=lambda pane: -(pane[0][2] - pane[0][0]).length)
    for ring, n, at in blue[:cracks]:
        start, end = ring[3].lerp(at, 0.2), ring[1].lerp(at, 0.35)
        side = n.cross(end - start).normalized()
        path = [start, start.lerp(end, 0.4) + side * 0.3, start.lerp(end, 0.62) - side * 0.25, end]
        pipe(m, "Ivory", [q + n * 0.14 for q in path], lambda u: 0.1 * (1 - u * 0.7), 4, 1)
        pipe(m, "Ivory", [path[1] + n * 0.14, path[1] + side * 0.7 + (end - start) * 0.12 + n * 0.14], lambda u: 0.07 * (1 - u * 0.6), 4, 1)


def cluster(k, m, seam, tips, seed, small=2):
    """Ice that grows out of one seam in the iron: big, middle and small crystals that fan out from it, on a crust of rime."""
    dice = random.Random(seed)
    seam = V(seam)
    out = sum(((V(tip) - seam).normalized() for tip, _ in tips), V()).normalized()
    for i, (tip, r) in enumerate(tips):
        tip = V(tip)
        foot = seam + (tip - seam - out * (tip - seam).dot(out)) * 0.3
        cut_ice(k, m, foot, tip, r, dice, 5, 2 if r > 1.2 else 0)
    for i in range(small):
        a = TAU * (i + dice.uniform(-0.2, 0.2)) / small
        u = out.orthogonal().normalized()
        w = (out * dice.uniform(0.7, 1.0) + (u * math.cos(a) + out.cross(u) * math.sin(a)) * 1.0).normalized()
        long, r = dice.uniform(2.6, 3.5), dice.uniform(0.5, 0.7)
        f = along(seam, seam + w)
        rings = lambda steps, f=f, long=long, r=r, a=a: [[inside(f @ V((x, y, long * t))) for x, y in poly(4, r * wide, a)] for t, wide in steps]
        k.loft("Primary", FLAT, rings([(0, 0.8), (0.72, 1.0)]))
        k.loft("Ivory", FLAT, rings([(0.72, 1.04), (1.0, 0.12)]))


# Iron.


def nut(p, at, out, r=0.3, ch="Detail", high=0.26, sides=6):
    at, out = V(at), V(out).normalized()
    spun(p, ch, at - out * 0.06, at + out * high, [(0, r), (1, r * 0.8)], sides)


def row_of(k, m, points, normals, r=0.2):
    """A row of rivets. The far model has every third one, and those are simpler."""
    for i, (q, n) in enumerate(zip(points, normals)):
        if i % 3 == 0:
            nut(k, q, n, r * 1.15, "Detail", 0.16, 4)
        spun(m, "Detail", V(q), V(q) + V(n).normalized() * 0.24, [(0, r * 1.12), (0.5, r * 1.05), (1, r * 0.55)], 8)


def bar(p, ch, points, width, thick, wide):
    """A flat iron bar with four edges through points. `wide` is the way its width runs."""
    points, wide = [V(q) for q in points], V(wide)
    rings = []
    for i, q in enumerate(points):
        ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        n = ahead.cross(wide).normalized()
        rings.append([q + wide * u + n * v for u, v in box(-width / 2, -thick / 2, width / 2, thick / 2)])
    p.loft(ch, FLAT, rings)


def walk(path, gap):
    """Points along a path every `gap` or so, with the way ahead there."""
    made = []
    for a, b in zip(path, path[1:]):
        count = max(1, round((b - a).length / gap))
        made += [(a.lerp(b, (i + 0.5) / count), (b - a).normalized()) for i in range(count)]
    return made


def lame(k, m, path, z1, z0, top, bottom, gap=1.35):
    """A plate that runs around the leg along `path`, a list of (x, y). Its lower edge stands off further than its upper one, so it
    covers the next plate, and wears a lip with a row of rivets."""
    path = [V((x, y, 0)) for x, y in path]
    ways = []
    for i in range(len(path)):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        ahead = [w.normalized() for w in ((path[i] - a), (b - path[i])) if w.length > 0.01]
        n = sum((V((w.y, -w.x, 0)) for w in ahead), V()).normalized()
        n = -n
        ways.append(n / max(0.6, n.dot(-V((ahead[0].y, -ahead[0].x, 0)))))
    out = 1 if ways[0].dot(path[0]) > 0 else -1
    ways = [w * out for w in ways]
    ring = lambda shape: [[q + w * r + V((0, 0, z)) for r, z in shape] for q, w in zip(path, ways)]
    k.loft("Secondary", FLAT, ring([(-0.3, z1), (top, z1 - 0.12), (bottom, z0 + 0.7), (bottom, z0 + 0.3), (-0.3, z0 + 0.3)]))
    k.loft("Secondary", FLAT, ring([(-0.3, z0 + 0.78), (bottom + 0.14, z0 + 0.78), (bottom + 0.26, z0 + 0.62), (bottom + 0.26, z0 + 0.1), (bottom + 0.1, z0), (-0.3, z0)]))
    rivets = walk(path, gap)
    looks = [V((w.y, -w.x, 0)) * (1 if V((w.y, -w.x, 0)).dot(q) > 0 else -1) for q, w in rivets]
    row_of(k, m, [q + n * (bottom + 0.25) + V((0, 0, z0 + 0.38)) for (q, _), n in zip(rivets, looks)], looks)


def plate(k, m, f, outline, thick, gap=1.4, edge=0.36, ch="Secondary", chamfer=0.16):
    """A flat plate with a row of rivets along its edge."""
    k.slab(ch, f, outline, thick, chamfer)
    pts = [V((*q, thick)) for q in inset(outline, edge)]
    n = f.to_3x3() @ V(Z)
    spots = [f @ q for q, _ in walk([*pts, pts[0]], gap)]
    row_of(k, m, spots, [n] * len(spots), 0.17)


def band(k, m, z, hx, hy, h=0.9):
    """A forged iron band around the leg, with bolts on its front and sides."""
    ring_ = lambda g, at: poly_at(at, box(-hx - g, -hy - g, hx + g, hy + g, 1.1))
    k.loft("Secondary", FLAT, [ring_(-0.2, z - h / 2), ring_(0.1, z - h / 4), ring_(0.1, z + h / 4), ring_(-0.2, z + h / 2)])
    for s in (-1, 1):
        for x in (-hx * 0.55, hx * 0.55):
            nut(k, (x, s * (hy + 0.1), z), (0, s, 0), 0.36)
        for y in (-hy * 0.45, hy * 0.45):
            nut(m, (s * (hx + 0.1), y, z), (s, 0, 0), 0.36)


def drum(k, m, x, y, z, r, bands=()):
    """A joint: a black drum with rims, iron caps with a bolt, and clamp bands at `bands`."""
    a, b = V((-x, y, z)), V((x, y, z))
    spun(k, "Hardware", a, b, [(0, r * 0.8), (0.05, r * 0.97), (0.95, r * 0.97), (1, r * 0.8)], 12)
    rims = [(0, 0.8), (0.05, 1), (0.16, 1), (0.18, 0.99), (0.82, 0.99), (0.84, 1), (0.95, 1), (1, 0.8)]
    spun(m, "Hardware", a, b, [(t, r * w) for t, w in rims], 28)
    for end, s in ((a, -1), (b, 1)):
        out = V((s, 0, 0))
        spun(k, "Secondary", end - out * 0.1, end + out * 0.25, [(0, r * 0.6), (1, r * 0.52)], 10)
        nut(k, end + out * 0.2, out, r * 0.24, "Detail", 0.2)
        for i in range(8):
            t = TAU * i / 8 + 0.3
            nut(m, end + V((0, math.cos(t) * r * 0.74, math.sin(t) * r * 0.74)) - out * 0.06, out, r * 0.08, "Detail", 0.2)
    for q in bands:
        spun(k, "Secondary", (q - 0.42, y, z), (q + 0.42, y, z), [(0, r * 1.07), (1, r * 1.07)], 12)
        spun(m, "Secondary", (q - 0.45, y, z), (q + 0.45, y, z), [(0, r * 1.02), (0.3, r * 1.12), (0.7, r * 1.12), (1, r * 1.02)], 28)


def ram(k, m, a, b, r, shows=0.45, ears=None):
    """A piston: a black barrel with an iron gland and band, a bright rod with a clamp, and an eye at each end."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    mid = a.lerp(b, 1 - shows)
    n = (mid - a).length
    f = lambda studs: studs / n
    spun(k, "Hardware", a, mid, [(0, r * 0.9), (1 - f(0.9), r * 0.9), (1 - f(0.8), r * 1.14), (1, r * 1.0)], 9)
    spun(m, "Hardware", mid - d * 0.86, mid + d * 0.02, [(0, r * 0.95), (0.1, r * 1.2), (0.75, r * 1.2), (0.85, r * 1.08), (1, r * 0.9)], 20)
    spun(k, "Detail", mid - d * 0.1, b, [(0, r * 0.55), (1, r * 0.55)], 8)
    for p, t in ((k, 0.3), (m, 0.68)):
        q = a.lerp(mid, t)
        spun(p, "Secondary", q - d * 0.32, q + d * 0.32, [(0, r * 1.1), (1, r * 1.1)], 10)
        spun(m, "Secondary", q - d * 0.36, q + d * 0.36, [(0, r * 1.05), (0.25, r * 1.18), (0.75, r * 1.18), (1, r * 1.05)], 20)
    q = mid.lerp(b, 0.5)
    spun(k, "Secondary", q - d * 0.25, q + d * 0.25, [(0, r * 0.85), (1, r * 0.85)], 8)
    for q in (a, b):
        spun(k, "Secondary", q - V(X) * r * 0.95, q + V(X) * r * 0.95, [(0, r), (1, r)], 8)
        spun(m, "Secondary", q - V(X) * r, q + V(X) * r, [(0, r * 0.95), (0.2, r * 1.08), (0.8, r * 1.08), (1, r * 0.95)], 20)
        for s in (-1, 1):
            nut(m, q + V(X) * s * r * 0.95, V(X) * s, r * 0.4, "Detail", 0.18)


def hose(k, m, points, feet, r=0.3):
    """A black hose with an iron nut at both ends and clamps at the points `feet`, each with a foot that stands on the leg."""
    pipe(k, "Hardware", points, r * 0.95, 4, 2)
    path = pipe(m, "Hardware", points, r, 10, 4)
    for a, b in ((path[0], path[2]), (path[-1], path[-3])):
        d = (b - a).normalized()
        spun(k, "Secondary", a - d * 0.1, a + d * 0.6, [(0, r * 1.6), (1, r * 1.45)], 6)
    for i, stand in feet:
        q, d = path[i * 4], (path[i * 4 + 1] - path[i * 4 - 1]).normalized()
        spun(k, "Detail", q - d * 0.18, q + d * 0.18, [(0, r * 1.45), (1, r * 1.45)], 6)
        spun(m, "Secondary", q, V(stand), [(0, r * 0.8), (1, r * 0.9)], 6)


# The pieces.


def thigh(k, m, n):
    # The hip: one plate over the whole top with a lip and bolts, on a drum in two straps.
    top = box(-5.5, -4.9, 5.5, 4.2, 1.4)
    k.slab("Secondary", frame((0, 0, 23.75), X, Y), top, 0.75, 0.2)
    k.band("Secondary", frame((0, 0, 24.5), X, Y), top, 0.22, 0.75, 0, 0.3)
    k.slab("Hardware", frame((0, 0, 24.45), X, Y), box(-3.1, -2.8, 3.1, 2.1, 0.9), 0.32, 0.12)
    spun(k, "Secondary", (0, -0.35, 24.7), (0, -0.35, 24.98), [(0, 1.5), (1, 1.35)], 12)
    for x, y in ((-3.9, 2.6), (0, 2.75), (3.9, 2.6), (-4.1, -0.35), (4.1, -0.35), (-3.9, -3.3), (0, -3.5), (3.9, -3.3)):
        nut(k, (x, y, 24.5), Z, 0.42, "Detail", 0.32)
    for i in range(6):
        nut(m, (math.cos(TAU * i / 6) * 2.35, -0.35 + math.sin(TAU * i / 6) * 1.75, 24.76), Z, 0.2, "Detail", 0.16)
    drum(k, m, 4.5, 0, 22.0, 1.9, (-2.3, 2.3))
    for x in (-2.3, 2.3):
        for s in (-1, 1):
            k.loft("Secondary", FLAT, [[(x + u, s * y, z) for y, z in ((0.9, 22.6), (2.1, 22.6), (2.9, 23.8), (0.9, 23.8))] for u in (-0.42, 0.42)])
    # The black core of the thigh, and the forged bands at both of its ends.
    core = [(-2.9, -2.8), (2.9, -2.8), (3.4, 0), (2.4, 1.6), (-2.4, 1.6), (-3.4, 0)]
    k.loft("Hardware", FLAT, [poly_at(z, [(x * w * 1.25, y * w) for x, y in core]) for z, w in ((6.0, 0.75), (10, 1), (19.5, 1.05), (21, 0.8))])
    band(k, m, 7.2, 3.8, 3.3, 1.1)
    band(k, m, 20.2, 3.9, 3.4, 1.1)
    # Three lames around the front and the left side.
    path = [(2.9, 1.55), (-3.0, 1.55), (-4.35, 0.0), (-3.95, -2.3)]
    for z1, z0 in ((19.7, 15.3), (15.9, 11.3), (11.9, 7.8)):
        lame(k, m, path, z1, z0, 0.3, 0.72)
        # A raised panel with a bolt on the left side of each.
        q = V((-4.62, -1.12, (z1 + z0) / 2 + 0.2))
        f = face(q, V((0.17, 0.985, 0)), V((-0.1, 0, 1)), (-1, 0, 0.1))
        k.slab("Secondary", f, box(-0.85, -1.05, 0.85, 1.05), 0.36, 0.12)
        nut(m, f @ V((0, -0.55, 0.36)), (-1, 0, 0), 0.24)
        nut(m, f @ V((0, 0.55, 0.36)), (-1, 0, 0), 0.24)
    # On the front: a pair of ribs on the upper lame, a vent on the middle one and a hatch on the lower one.
    lean = lambda z, y: face((0, y, z), X, V((0, -0.11, 1)), Y)
    for x in (-1.7, 0, 1.7):
        k.slab("Secondary", lean(17.9, 2.05) @ Matrix.Translation((x, 0, 0)), [(-0.42, -1.5), (0.42, -1.5), (0.3, 1.35), (-0.3, 1.35)], 0.42, 0.12)
        nut(m, lean(17.9, 2.05) @ V((x, -1.0, 0.42)), Y, 0.18)
    f = lean(13.9, 1.98)
    k.slab("Hardware", f, box(-2.1, -1.35, 2.1, 1.35, 0.3), 0.3, 0.08)
    for i in range(4):
        k.loft("Secondary", f, [[(x, -1.02 + 0.62 * i + v, w) for v, w in ((0, 0.2), (0.4, 0.2), (0.14, 0.62))] for x in (-1.75, 1.75)])
    f = lean(9.95, 1.98)
    k.slab("Secondary", f, box(-1.7, -0.95, 1.5, 1.25, 0.35), 0.42, 0.12)
    for x in (-1.25, 1.05):
        nut(k, f @ V((x, 0.15, 0.42)), Y, 0.24)
    k.slab("Hardware", f @ Matrix.Translation((0, 0, 0.4)), box(-0.6, -0.1, 0.4, 0.4, 0.12), 0.24, 0.06)
    # A plate on the back, and the frozen heart in its cage on the right.
    k.slab("Secondary", face((0.9, -2.85, 14.0), X, Z, (0, -1, 0)), box(-2.0, -5.0, 2.4, 4.6, 0.6), 0.45, 0.14)
    crystal(k, (3.2, -1.2, 14), (3.3, -0.9, 18.8), 2.7, "Glow")
    crystal(k, (3.2, -1.2, 14), (3.3, -1.5, 9.2), 2.7, "Glow", 6, 0.8)
    for s in (-1, 1):
        y = lambda v, s=s: -1.2 + s * v
        pipe(k, "Secondary", [(2.8, y(2.2), 8.8), (4.7, y(2.8), 11.2), (5.3, y(2.9), 14), (4.7, y(2.8), 16.8), (2.8, y(2.2), 19.3)], 0.4, 5, 2)
    pipe(k, "Secondary", [(3.2, -1.2, 8.6), (5.4, -1.2, 11.4), (5.7, -1.2, 14), (5.4, -1.2, 16.6), (3.2, -1.2, 19.4)], 0.24, 6, 2)
    for z, s in ((8.8, 1), (19.2, -1)):
        spun(k, "Secondary", (3.1, -1.2, z - 0.6), (3.1, -1.2, z + 0.6), [(0, 2.6), (0.5, 2.85), (1, 2.6)], 14)
        spun(k, "Hardware", (3.1, -1.2, z + s * 0.5), (3.1, -1.2, z + s * 1.0), [(0, 2.1), (1, 1.8)], 10)
        for a in (-1.2, -0.4, 0.4, 1.2):
            nut(k if abs(a) < 1 else m, (3.1 + math.cos(a) * 2.8, -1.2 + math.sin(a) * 2.8, z), (math.cos(a), math.sin(a), 0), 0.24)
    # A piston behind it, between two brackets, and a hose beside it.
    ram(k, m, (1.7, -4.5, 19.2), (1.7, -4.3, 8.0), 0.95, 0.42)
    for z in (19.2, 8.0):
        for x in (0.45, 2.95):
            k.loft("Secondary", FLAT, [[(x + u, y, z + v) for y, v in ((-2.6, -1.1), (-4.5, -0.8), (-5.1, 0.0), (-4.5, 0.8), (-2.6, 1.1))] for u in (-0.25, 0.25)])
    hose(k, m, [(3.6, -3.0, 20.6), (3.4, -4.4, 18.0), (3.35, -4.3, 13.8), (3.3, -4.2, 10.0), (2.9, -2.9, 7.4)], [(1, (3.0, -2.6, 18.0)), (2, (2.9, -2.6, 13.8)), (3, (2.9, -2.6, 10.0))], 0.32)
    # The ice.
    cluster(k, m, (-1.9, -2.4, 20.3), [((-2.4, -7.8, 24.4), 2.05), ((2.6, -7.7, 22.9), 1.6), ((-5.7, -5.6, 22.0), 1.4), ((-1.0, -7.9, 19.4), 1.3)], 3)
    cluster(k, m, (-2.7, -2.3, 14.6), [((-4.4, -7.7, 17.6), 2.0), ((-1.8, -7.8, 14.0), 1.55), ((-5.8, -5.4, 13.2), 1.3)], 8)
    cluster(k, m, (-2.6, -2.4, 9.4), [((-4.0, -7.3, 10.9), 1.75), ((-1.5, -6.9, 8.0), 1.25), ((-5.6, -4.8, 8.0), 1.1)], 11, 1)
    cluster(k, m, (3.3, -2.2, 7.4), [((4.9, -6.4, 8.4), 1.15), ((5.7, -4.0, 6.4), 0.85)], 2, 1)
    # Down to the knee: two iron struts with collars, and the drum.
    for s in (-1, 1):
        pipe(k, "Secondary", [(s * 2.6, -0.6, 7.0), (s * 4.4, -0.3, 5.4), (s * 4.7, 0, KNEE)], 1.15, 7, 2)
        spun(k, "Hardware", (s * 3.0, -0.5, 6.7), (s * 3.6, -0.42, 6.2), [(0, 1.3), (0.5, 1.4), (1, 1.3)], 10)
        pipe(k, "Hardware", [(s * 2.0, 2.4, 6.8), (s * 3.0, 2.5, 5.4), (s * 4.3, 0.6, KNEE + 0.4)], 0.4, 5, 2)
        nut(k, (s * 5.7, -0.05, KNEE + 0.75), (s, 0, 0), 0.5, "Detail", 0.2)
        nut(n, (s * 1.2, 1.7, 6.6), Y, 0.3, "Secondary")
        nut(n, (s * 1.2, -2.0, 6.6), (0, -1, 0), 0.3, "Detail")
    spun(k, "Hardware", (0, -1.8, 7.0), (0, -0.4, KNEE + 1), [(0, 0.9), (1, 0.9)], 8)
    drum(k, m, 4.6, 0, KNEE, 2.1, (-2.0, 2.0))
    nut(n, (0, 0, 25.0 - 0.3), Z, 0.4, "Ivory", 0.1)


def shin(k, m, n):
    side = [(-1.9, 1.3), (1.9, 1.3), (2.45, -1.0), (2.3, -4.4), (1.5, -7.2), (1.3, -9.2), (0.8, -9.9), (-0.8, -9.9), (-1.3, -9.2), (-1.6, -7.2), (-2.5, -4.2), (-2.6, -1.0)]
    upper = [(-1.6, 0.9), (1.6, 0.9), (2.15, -1.1), (2.1, -3.4), (-2.15, -3.4), (-2.3, -1.1)]
    lower = [(-2.15, -3.9), (2.05, -3.9), (1.3, -6.9), (-1.35, -6.9)]
    for s in (-1, 1):
        # The ears that hold the knee drum, and below them a beam twice as thick as before, with two riveted plates.
        k.slab("Secondary", frame((s * 3.0, 0, 0), V(Y) * s, Z), [(s * y, z) for y, z in ((-1.7, 0.2), (1.7, 0.2), (1.7, 4.4), (0.8, 5.8), (-0.8, 5.8), (-1.7, 4.4))][::s], 0.8, 0.22)
        turned = lambda points, s=s: [(s * y, z) for y, z in points][::s]
        k.slab("Hardware", frame((s * 2.5, 0, 0), V(Y) * s, Z), turned(side[::-1]), 2.4, 0.3)
        f = frame((s * 4.85, 0, 0), V(Y) * s, Z)
        plate(k, m, f, turned(upper[::-1]), 0.5)
        plate(k, m, f, turned(lower[::-1]), 0.4)
        k.slab("Hardware", f @ Matrix.Translation((0, 0, 0.46)), box(-0.95, -2.5, 0.95, -0.2, 0.3), 0.2, 0.08)
        nut(k, f @ V((0, -1.35, 0.6)), (s, 0, 0), 0.42, "Detail", 0.2)
        # The front and the back edge of the beam: an iron strip with bolts.
        for w, line in ((1, ((1.95, 0.9), (2.5, -1.0), (2.35, -4.4), (1.6, -7.0))), (-1, ((-1.95, 0.9), (-2.65, -1.0), (-2.55, -4.2), (-1.65, -7.0)))):
            bar(k, "Secondary", [(s * 3.7, y, z) for y, z in line], 1.5, 0.36, X)
            for (y0, z0), (y1, z1) in zip(line, line[1:]):
                nut(m, (s * 3.7, (y0 + y1) / 2 + w * 0.16, (z0 + z1) / 2), (0, w, 0), 0.24)
        # A piston behind each beam.
        ram(k, m, (s * 1.9, -3.5, 0.2), (s * 1.9, -3.0, -7.7), 0.72, 0.45)
        k.loft("Secondary", FLAT, [[(s * 1.9 + u, y, z) for y, z in ((-1.2, 1.4), (-3.4, 1.0), (-4.2, 0.2), (-3.4, -0.5), (-1.2, -0.6))] for u in (-0.4, 0.4)])
        k.loft("Secondary", FLAT, [[(s * 1.9 + u, y, z) for y, z in ((-0.8, -6.9), (-3.0, -7.0), (-3.7, -7.7), (-3.0, -8.3), (-0.8, -8.0))] for u in (-0.4, 0.4)])
        spun(k, "Secondary", (s * 3.3, 0, ANKLE), (s * 5.0, 0, ANKLE), [(0, 1.35), (0.7, 1.35), (1, 1.0)], 14)
    # The post between the beams, with a cross brace behind it and a cover in its middle.
    post = [(-2.2, -1.6), (2.2, -1.6), (2.4, 0.6), (1.4, 1.8), (-1.4, 1.8), (-2.4, 0.6)]
    k.loft("Hardware", FLAT, [poly_at(z, [(x * w, y * w) for x, y in post]) for z, w in ((-7.6, 0.7), (-5, 0.95), (1.0, 1), (2.0, 0.75))])
    for s, y in ((1, -1.95), (-1, -2.3)):
        a, b = V((s * 2.7, y, 0.4)), V((-s * 2.7, y, -6.6))
        across_ = V(Y).cross(b - a).normalized()
        bar(k, "Secondary", [a, b], 0.95, 0.4, across_)
    spun(k, "Hardware", (0, -2.0, -3.1), (0, -2.8, -3.1), [(0, 1.0), (0.7, 1.0), (1, 0.8)], 10)
    nut(k, (0, -2.75, -3.1), (0, -1, 0), 0.45, "Detail", 0.22)
    # The shin guard: two plates, one over the other. Ice breaks out of the seam between them and at its foot.
    plate(k, m, face((0, 2.0, 0), X, Z, Y), box(-2.55, -3.0, 2.55, 2.0, 0.9), 0.75)
    plate(k, m, face((0, 1.8, 0), X, Z, Y), [(-2.4, -3.4), (-1.7, -7.0), (1.7, -7.0), (2.4, -3.4)], 0.6)
    cluster(k, m, (-0.7, 2.3, -2.9), [((-2.3, 6.3, 4.3), 1.95), ((1.5, 6.6, 2.5), 1.45), ((-4.6, 5.0, 0.2), 1.2), ((-0.6, 7.2, -1.9), 1.15)], 21, 2)
    cluster(k, m, (1.9, 2.0, -6.2), [((3.6, 6.2, -2.4), 1.5), ((1.1, 6.6, -5.0), 1.1), ((5.2, 4.2, -4.6), 0.95)], 17, 1)
    drum(k, m, 3.3, 0, ANKLE, 1.7, (-1.5, 1.5))
    for x in (-1, 1):
        nut(n, (x * 1.0, 2.75, 1.4), Y, 0.36, "Detail")
        nut(n, (x * 1.2, -1.6, 0.8), (0, -1, 0), 0.36, "Secondary")


def foot(k, m, n):
    # The ankle block, and the yoke: two forked arms on each side that end in a bolted bearing.
    k.slab("Secondary", frame((0, 0, -11.15), X, Y), box(-4.7, -2.7, 4.7, 2.7, 0.8), 0.9, 0.25)
    band(k, m, -10.7, 3.8, 2.9, 0.8)
    for s in (-1, 1):
        cheek = frame((s * 5.0, 0, 0), V(Y) * s, Z)
        k.slab("Secondary", cheek, [(s * y, z) for y, z in ((-2.7, -11.4), (2.7, -11.4), (1.4, -8.4), (0.7, -7.7), (-0.7, -7.7), (-1.4, -8.4))][::s], 0.6, 0.18)
        spun(k, "Hardware", (s * 5.5, 0, ANKLE), (s * 5.72, 0, ANKLE), [(0, 0.95), (1, 0.85)], 12)
        nut(k, (s * 5.7, 0, ANKLE), (s, 0, 0), 0.5, "Detail", 0.22)
        for y in (-1.8, 1.8):
            nut(m, (s * 5.6, y, -10.9), (s, 0, 0), 0.24)
        for w in (-1, 1):
            arm = [(s * 5.2, w * 2.0, -10.8), (s * 5.3, w * 2.3, -13.6), (s * 5.3, w * 1.9, -16.2), (s * 5.3, w * 0.7, AXLE)]
            k.loft("Secondary", FLAT, [[(x + u, y + v, z) for u, v in box(-0.42, -0.62, 0.42, 0.62)] for x, y, z in arm])
            k.slab("Hardware", face((s * 5.6, w * 2.28, -13.6), Y, Z, (s, 0, 0)), box(-0.8, -0.5, 0.8, 0.5), 0.26, 0.08)
            nut(m, (s * 5.84, w * 2.28, -13.6), (s, 0, 0), 0.24, "Detail", 0.12)
        # A bar ties the two arms together above the bearing.
        k.loft("Secondary", FLAT, [[(s * 5.3 + u, y, -15.4 + v) for u, v in box(-0.3, -0.45, 0.3, 0.45)] for y in (-2.0, 2.0)])
        spun(k, "Secondary", (s * 4.85, 0, AXLE), (s * 5.72, 0, AXLE), [(0, 1.7), (0.6, 1.7), (1, 1.4)], 14)
        spun(k, "Hardware", (s * 5.6, 0, AXLE), (s * 5.86, 0, AXLE), [(0, 0.9), (1, 0.75)], 6)
        for i in range(6):
            a = TAU * (i + 0.5) / 6
            nut(m, (s * 5.7, math.cos(a) * 1.2, AXLE + math.sin(a) * 1.2), (s, 0, 0), 0.2, "Detail", 0.14)
    # An iron hood behind the crown of the boulder that scrapes its cleats, with a rib down its middle.
    around = lambda r, a: (0, -math.cos(math.radians(a)) * r, AXLE + math.sin(math.radians(a)) * r)
    turns = (92, 78, 62, 48)
    k.bent("Secondary", [around(RADIUS + 0.55, a) for a in turns], [6.4, 6.0, 5.4, 4.6], 0.6, X, 0.18)
    for x in (-1.7, 1.7):
        bar(k, "Hardware", [V(around(RADIUS + 0.95, a)) + V((x, 0, 0)) for a in turns[1:]], 0.6, 0.4, X)
        nut(k, V(around(RADIUS + 0.85, 54)) + V((x * 0.45, 0, 0)), V(around(1, 54)) - V((0, 0, AXLE)), 0.28)
    cluster(k, m, (-0.3, -2.6, -11.0), [((-4.2, -7.0, -8.7), 1.45), ((3.6, -6.9, -9.0), 1.35), ((0.1, -7.6, -9.9), 1.1)], 31, 1)
    cluster(k, m, (0.2, 2.6, -11.0), [((3.5, 6.9, -8.8), 1.35), ((-3.7, 6.5, -9.5), 1.15), ((0.3, 7.3, -10.0), 1.0)], 36, 1)
    for x in (-1, 1):
        nut(n, (x * 3.4, 2.7, -10.9), Y, 0.3, "Secondary")
        nut(n, (x * 3.4, -2.75, -10.9), (0, -1, 0), 0.3, "Detail")


def rock_mesh(bm):
    """The boulder itself: rough, with broad flat faces where the glacier ground it."""
    rnd = random.Random(9)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    wide = RADIUS - 0.12
    for v in bm.verts:
        k = 1 + 0.16 * noise.noise(v.co * 1.7) + 0.12 * noise.noise(v.co * 4.1) + rnd.uniform(-0.06, 0.05)
        # Fuller than a ball at its shoulders, so that rock shows on both sides of the band.
        x = v.co.x
        round_ = max(0.02, 1 - x * x) ** 0.5
        full = max(0.02, 1 - abs(x) ** 4) ** 0.5 / round_
        v.co = V((x * 4.85, v.co.y * wide * full, v.co.z * wide * full)) * min(1.0, k)
    for i in range(22):
        w = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        reach = max(v.co.dot(w) for v in bm.verts)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=w * reach * rnd.uniform(0.89, 0.96), plane_no=w, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    # At the back one corner stood out so far that its face looked like a loose sheet. It is ground down too.
    for w, less in (((-0.72, -0.62, 0.3), 0.55), ((-0.7, -0.7, -0.1), 0.5)):
        w = V(w).normalized()
        reach = max(v.co.dot(w) for v in bm.verts)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=w * (reach - less), plane_no=w, clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


# The veins of light on each side of the boulder, from the band to the hub: how far around in degrees (0 is the front, 90 the top) and
# how far on the way to the hub. The branches start at a point of the vein before them.
VEINS = [
    [(27, 0.0), (15, 0.3), (24, 0.55), (10, 1.0)],
    [(15, 0.3), (-6, 0.42), (-14, 0.7)],
    [(-34, 0.0), (-47, 0.28), (-34, 0.6), (-52, 1.0)],
    [(-47, 0.28), (-68, 0.3), (-80, 0.52)],
    [(-34, 0.6), (-16, 0.78)],
    [(-122, 0.0), (-107, 0.3), (-122, 0.62), (-102, 1.0)],
    [(-122, 0.62), (-143, 0.52), (-152, 0.72)],
    [(-196, 0.0), (-183, 0.32), (-196, 0.62), (-176, 1.0)],
    [(-183, 0.32), (-163, 0.24)],
    [(-196, 0.62), (-216, 0.5)],
    [(84, 0.0), (95, 0.22), (86, 0.5)],
]


def boulder(k, m, veins):
    """Built around its axle. Its cracks are full of ice, and an iron band with cleats runs around its middle."""
    shard(k, "Accent", rock_mesh, [])
    bm = bmesh.new()
    rock_mesh(bm)
    tree = BVHTree.FromBMesh(bm)

    def on_rock(q):
        d = V(q).normalized()
        hit, look, _, _ = tree.ray_cast(d * 20, -d)
        return hit, look if look.dot(d) > 0 else -look

    def spot(s, a, t):
        a = math.radians(a)
        r = 6.3 - 3.5 * t
        return V((s * (1.75 + 2.35 * t), math.cos(a) * r, math.sin(a) * r))

    def vein(path, wide):
        """Ice in a crack: a low ridge that follows every facet of the rock, wide at its start and thin at its end."""
        steps = [q for a, b in zip(path, path[1:]) for n in [max(1, round((b - a).length / 0.85))] for q in [a.lerp(b, i / n) for i in range(n)]]
        steps.append(path[-1])
        rows = []
        for i, q in enumerate(steps):
            at, look = on_rock(q)
            ahead = (steps[min(i + 1, len(steps) - 1)] - steps[max(i - 1, 0)]).normalized()
            across_ = look.cross(ahead).normalized() * wide * (1 - 0.4 * i / (len(steps) - 1)) / 2
            rows.append([on_rock(at + across_)[0] - look * 0.08, at + look * 0.24, on_rock(at - across_)[0] - look * 0.08])

        def strip(bm):
            made = [[bm.verts.new(q) for q in row_] for row_ in rows]
            for one, two in zip(made, made[1:]):
                for i in (0, 1):
                    bm.faces.new((one[i], two[i], two[i + 1], one[i + 1]))
            bm.normal_update()
            if sum(f.normal.dot(f.calc_center_median()) for f in bm.faces) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces[:])

        shard(veins, "Primary", strip, [])
        return [row_[1] for row_ in rows]

    ice = []
    for s in (-1, 1):
        for way in VEINS:
            # The other side is turned a little, so that it is no mirror image.
            ice += vein([spot(s, a - 9 * (s < 0), t) for a, t in way], 0.95 if way[0][1] == 0 else 0.76)
        # The hub: a round iron plate with six bolts, in a ring of ice.
        out = V((s, 0, 0))
        spun(k, "Secondary", out * 3.6, out * 4.62, [(0, 2.7), (1, 2.6)], 16)
        spun(m, "Secondary", out * 3.6, out * 4.62, [(0, 2.78), (0.75, 2.78), (1, 2.5)], 28)
        spun(k, "Hardware", out * 4.5, out * 4.8, [(0, 1.75), (1, 1.75)], 12)
        for i in range(6):
            a = TAU * i / 6
            nut(k, out * 4.6 + V((0, math.cos(a), math.sin(a))) * 2.12, out, 0.36, "Accent", 0.22)
    # Slabs that split off but still hang on, so that the boulder is broken and not round.
    # They lie between the veins and never cover one.
    rnd = random.Random(12)
    placed = []
    for i in range(7):
        s = 1 if i % 2 else -1
        spots = [on_rock(spot(s, a, t)) for a in range(0, 360, 6) for t in (0.2, 0.35, 0.5, 0.65) if s > 0 or not 140 < a < 215]
        room = lambda q: min([(q - v).length for v in ice] + [(q - v).length - 1.9 for v in placed])
        at, look = max(spots, key=lambda q: room(q[0]))
        size = min(rnd.uniform(1.2, 1.6), room(at) - 0.2)
        if size < 0.8:
            continue
        placed.append(at)
        shape = [(math.cos(TAU * j / 5) * size * rnd.uniform(0.85, 1.0), math.sin(TAU * j / 5) * size * rnd.uniform(0.7, 0.95)) for j in range(5)]
        f = along(at, at + look)
        k.loft("Accent", f, [[(x * w, y * w, z) for x, y in shape] for z, w in ((-0.5, 1.0), (rnd.uniform(0.24, 0.36), 0.8))])
    bm.free()
    # The band: worn iron, sunk into the rock, with chunky cleats that reach over its edges.
    prof = [(-1.2, 5.5), (-1.2, 6.32), (1.2, 6.32), (1.2, 5.5)]
    sides = 24
    k.loft("Secondary", FLAT, [[(x, math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r) for i in range(sides)] for x, r in prof], caps=False)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        up, on = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
        f = frame(up * 5.95, X, on)
        f = f if (f.to_3x3() @ V(Z)).dot(up) > 0 else frame(up * 5.95, -V(X), on)
        shape = [(-1.85, 0.75), (-1.85, -0.25), (0, -0.85), (1.85, -0.25), (1.85, 0.75), (0, 0.15)]
        k.loft("Hardware", f, [[(u * w, v * w, h) for u, v in shape] for h, w in ((0, 1.0), (RADIUS - 5.95, 0.88))])
    # Ice in the band between the cleats, the same on all four sides, so that the middle of this mesh is on the axle.
    for i in range(4):
        a = TAU * i / 4
        up, on = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
        pipe(veins, "Primary", [up * 6.3 + V(X) * -1.7, up * 6.36 + on * 0.25 - V(X) * 0.6, up * 6.36 - on * 0.2 + V(X) * 0.6, up * 6.3 + V(X) * 1.7], 0.17, 4, 1)


def faceted(node):
    """Every facet of the boulder shows, so that it reads as broken rock."""
    own = node.finish

    def finish():
        made, gone = own()
        for o in made:
            if o.name.startswith("Accent"):
                o.data.set_sharp_from_angle(angle=math.radians(5))
        return made, gone

    node.finish = finish
    return node


def build():
    b = Remake("ColossusSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.25, 0.2), Secondary=(0.6, 0.45), Accent=(0.05, 0.85), Hardware=(0.4, 0.65), Detail=(0.85, 0.3), Ivory=(0.0, 0.8))
    b.round = (1, 2)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        make(b.node(f"keep{name}", soft=0), b.node(f"trim{name}", soft=0, ornament=True), b.node(name, soft=0))
    at = (0, 0, AXLE)
    trim = b.node("trimwheels1", at=at, soft=0, ornament=True)
    boulder(faceted(b.node("keepwheels1", at=at, soft=0)), faceted(trim), b.node("keepwheels2", at=at, soft=0))
    # A mesh with nothing but kept and close-up pieces would keep those for close up, torn to shards, in the far model.
    nut(b.node("wheels1", at=at, soft=0), (4.75, 0, 0), X, 0.5, "Hardware", 0.1)
    return b
