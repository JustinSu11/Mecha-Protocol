"""Colossus skate leg, "Boulder Runner". The leg rolls on a boulder that a glacier ground round. Dark forged iron holds the ice that
has grown over it: an ice mantle with tall shards on the thigh around a frozen heart behind bars, a shield of ice on the shin, and
an iron yoke with ice claws over the boulder.

The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#3fa9de",
    Secondary="#3a4654",
    Accent="#7f858c",
    Hardware="#191c21",
    Detail="#a9b4bd",
    Ivory="#e4f4fb",
)
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware", "Accent"))],
    "Detail.Thigh": [("thigh", ("Detail", "Ivory"))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware", "Accent"))],
    "Detail.Shin": [("shin", ("Detail", "Ivory"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware", "Accent"))],
    "Detail.Foot": [("foot", ("Detail", "Ivory"))],
    "Accent.Wheels1": [("wheels1", None)],
}
GLOW = "#6fe8ff"
PLAIN = 9000

KNEE, ANKLE = 4.0, -9.0
# The boulder: its radius and the height of its middle.
RADIUS, AXLE = 6.5, -18.4


def heart(point, _facing):
    share = 0.45 + 0.55 * max(0, 1 - math.hypot(point.x / 2.6, (point.z - 14) / 4.2))
    share *= 0.8 + 0.35 * min(1, flicker(point, 1.1))
    return (min(1, share * share), min(1, share * 1.15), 1)


SHADES = {"Glow": heart}


def crystal(p, base, tip, r, ch="Primary", cap=True, sides=6, turn=0.3):
    """A six-sided shard of ice with a pointed end, and a white tip."""
    a, b = Vector(base), Vector(tip)
    f = along(a, b)
    long = (b - a).length
    rings = lambda steps: [[f @ Vector((x, y, long * u)) for x, y in poly(sides, r * k, turn)] for u, k in steps]
    if cap:
        p.loft(ch, FLAT, rings([(0, 0.75), (0.22, 1.0), (0.66, 0.78)]))
        p.loft("Ivory", FLAT, rings([(0.66, 0.79), (1.0, 0.05)]))
    else:
        p.loft(ch, FLAT, rings([(0, 0.75), (0.25, 1.0), (0.66, 0.7), (1.0, 0.05)]))


def band(p, z, hx, hy, h=0.9, ch="Secondary"):
    """A forged iron band around the leg, with bolts on its front and sides."""
    ring_ = lambda g, at: poly_at(at, box(-hx - g, -hy - g, hx + g, hy + g, 1.1))
    p.loft(ch, FLAT, [ring_(-0.2, z - h / 2), ring_(0.1, z - h / 4), ring_(0.1, z + h / 4), ring_(-0.2, z + h / 2)])
    for x in (-hx * 0.55, hx * 0.55):
        p.bolt(face((x, hy + 0.1, z), X, Z, Y), 0, 0, 0, 0.42, "Detail")
    for s in (-1, 1):
        for y in (-hy * 0.45, hy * 0.45):
            p.bolt(face((s * (hx + 0.1), y, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.42, "Detail")


def thigh(p):
    p.slab("Secondary", frame((0, 0, 23.0), X, Y), box(-4.2, -3.8, 4.2, 3.8, 1.2), 1.0, 0.25)
    for x in (-3, 3):
        for y in (-2.7, 2.7):
            p.bolt(frame((x, y, 24.0), X, Y), 0, 0, 0, 0.55, "Detail")
    lug(p, (-4.4, 0, 22.0), (4.4, 0, 22.0), 2.0)
    # The iron core of the thigh, behind everything else.
    core = [(-2.9, -2.8), (2.9, -2.8), (3.4, 0), (2.4, 1.6), (-2.4, 1.6), (-3.4, 0)]
    p.loft("Secondary", FLAT, [poly_at(z, [(x * k, y * k) for x, y in core]) for z, k in ((6.0, 0.75), (10, 1), (19.5, 1.05), (21, 0.8))])
    # The frozen heart: a lit crystal in a cage of bars between two iron collars.
    crystal(p, (0, 3.6, 14), (0, 3.8, 18.6), 2.3, "Glow", False)
    crystal(p, (0, 3.6, 14), (0, 3.8, 9.6), 2.3, "Glow", False)
    for s in (-1, 1):
        pipe(p, "Secondary", [(s * 2.0, 2.8, 9.2), (s * 2.9, 5.6, 11.5), (s * 3.1, 6.0, 14), (s * 2.9, 5.6, 16.5), (s * 2.0, 2.8, 18.9)], 0.42, 8, 4)
    pipe(p, "Detail", [(0, 3.0, 9.0), (0, 6.2, 11.8), (0, 6.6, 14), (0, 6.2, 16.2), (0, 3.0, 19.0)], 0.22, 8, 4)
    for z in (9.0, 19.2):
        spun(p, "Secondary", (0, 3.6, z - 0.6), (0, 3.6, z + 0.6), [(0, 2.0), (0.3, 2.6), (0.7, 2.6), (1, 2.0)], 16)
        spun(p, "Detail", (0, 3.6, z - 0.12), (0, 3.6, z + 0.12), [(0, 2.7), (0.5, 2.9), (1, 2.7)], 16)
    band(p, 7.2, 3.8, 3.3, 1.1)
    band(p, 20.2, 3.9, 3.4, 1.1)
    # The ice mantle: tall shards grow up and back over both sides, so the outline is a mountain.
    for s in (-1, 1):
        crystal(p, (s * 3.6, -2.4, 11), (s * 4.9, -5.4, 24.8), 1.9)
        crystal(p, (s * 3.6, -2.2, 9.5), (s * 4.95, -8.0, 18.5), 1.7)
        crystal(p, (s * 3.0, -0.4, 17), (s * 4.6, -1.6, 24.2), 1.1)
        crystal(p, (s * 3.7, -1.0, 9), (s * 5.0, -5.4, 8.0), 1.0)
        # An iron strap holds the roots of the shards.
        p.slab("Secondary", frame((s * 4.7, 0, 0), Vector(Y) * s, Z), [(s * y, z) for y, z in ((-2.6, 9.4), (1.8, 10.4), (2.2, 13.0), (-2.2, 12.6))][::s], 0.7, 0.2)
        for y, z in ((-2.6, 10.8), (-0.6, 11.2)):
            p.bolt(face((s * 5.4, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.5, "Detail")
    for x, top, r in ((-2.0, (-2.6, -6.4, 23.4), 1.2), (0.3, (0.4, -7.4, 21.0), 1.5), (2.2, (3.0, -5.8, 24.2), 1.1)):
        crystal(p, (x, -2.6, 13), top, r)
    # Down to the knee: two iron struts and the drum.
    for s in (-1, 1):
        pipe(p, "Secondary", [(s * 2.6, -0.6, 7.0), (s * 4.4, -0.3, 5.4), (s * 4.7, 0, KNEE)], 0.85, 10, 4)
        pipe(p, "Detail", [(s * 2.0, 2.2, 6.8), (s * 3.0, 2.4, 5.4), (s * 4.3, 0.6, KNEE + 0.4)], 0.4, 8, 4)
    spun(p, "Detail", (0, -1.8, 7.0), (0, -0.4, KNEE + 1), [(0, 0.8), (1, 0.8)], 12)
    lug(p, (-4.6, 0, KNEE), (4.6, 0, KNEE), 2.1)


def shin(p):
    for s in (-1, 1):
        side = frame((s * 3.0, 0, 0), Vector(Y) * s, Z)
        p.slab("Secondary", side, [(s * y, z) for y, z in ((-1.4, 0.2), (1.4, 0.2), (1.7, 4.4), (0.8, 5.8), (-0.8, 5.8), (-1.7, 4.4))][::s], 0.8, 0.22)
        # Two fat iron legs with steel pistons behind them.
        pipe(p, "Secondary", [(s * 3.0, 0.2, 1.8), (s * 3.6, 0.6, -2.5), (s * 3.9, 0, ANKLE)], 1.05, 12, 4)
        pipe(p, "Detail", [(s * 2.2, -1.4, 1.2), (s * 2.7, -3.0, -3.0), (s * 3.2, -0.8, ANKLE + 0.3)], 0.5, 10, 4)
        spun(p, "Secondary", (s * 2.45, -2.3, -0.8), (s * 2.7, -2.9, -3.2), [(0, 0.8), (0.15, 0.95), (0.85, 0.95), (1, 0.8)], 12)
        spun(p, "Hardware", (s * 3.3, 0, ANKLE), (s * 5.0, 0, ANKLE), [(0, 1.3), (0.7, 1.3), (1, 0.9)], 18)
        p.bolt(frame((s * 5.0, 0, ANKLE), Vector(Y) * s, Z), 0, 0, 0, 0.55, "Detail")
    post = [(-2.2, -1.6), (2.2, -1.6), (2.4, 0.6), (1.4, 1.8), (-1.4, 1.8), (-2.4, 0.6)]
    p.loft("Hardware", FLAT, [poly_at(z, [(x * k, y * k) for x, y in post]) for z, k in ((-7.6, 0.7), (-5, 0.95), (1.0, 1), (2.0, 0.75))])
    band(p, -6.2, 2.7, 2.1, 0.8)
    # The shield of ice in front, held by an iron frame with a lit seam down its middle.
    plate = face((0, 2.6, -1.8), X, (0, -0.08, 1), Y)
    for s in (-1, 1):
        outline = [(s * x, z) for x, z in ((0.45, -5.6), (2.6, -3.6), (4.5, 2.2), (4.0, 4.4), (2.5, 3.0), (0.45, 5.0))]
        p.slab("Primary", plate, outline[::s], 1.3, 0.55)
        crystal(p, (s * 1.8, 3.2, 1.6), (s * 3.4, 5.6, 6.0), 0.9)
        crystal(p, (s * 3.6, 2.0, -0.6), (s * 5.1, 2.6, 3.4), 0.8)
        for x, z in ((2.0, -2.6), (3.2, 1.6)):
            p.bolt(plate, s * x, z, 1.3, 0.5, "Detail")
    p.slab("Glow", plate, box(-0.35, -4.8, 0.35, 4.2, 0.2), 0.8, 0.15)
    crystal(p, (0, 3.2, 1.6), (0, 6.4, 6.6), 1.2)
    p.slab("Secondary", plate @ Matrix.Translation((0, -4.9, 0.7)), [(-2.3, -0.3), (0, -1.4), (2.3, -0.3), (2.6, 0.8), (-2.6, 0.8)], 0.9, 0.25)
    for x in (-1.6, 1.6):
        braid(p, [(x * 0.8, -1.8, 1.6), (x * 1.5, -3.6, -1.6), (x * 1.2, -2.8, -5.0), (x * 0.8, -1.5, -7.0)], 0.38, "Hardware", "Hardware")
    lug(p, (-3.3, 0, ANKLE), (3.3, 0, ANKLE), 1.7)


def foot(p):
    top = AXLE + RADIUS  # the crown of the boulder
    # The ankle block and the broad iron deck over the boulder.
    p.slab("Secondary", frame((0, 0, -11.4), X, Y), box(-3.2, -2.4, 3.2, 2.4, 0.8), 0.9, 0.25)
    for s in (-1, 1):
        cheek = frame((s * 5.0, 0, 0), Vector(Y) * s, Z)
        p.slab("Secondary", cheek, [(s * y, z) for y, z in ((-2.6, -11.4), (2.6, -11.4), (1.3, -8.4), (0.6, -7.8), (-0.6, -7.8), (-1.3, -8.4))][::s], 0.6, 0.18)
        p.bolt(frame((s * 5.6, 0, ANKLE), Vector(Y) * s, Z), 0, 0, 0, 0.75, "Detail")
        # The yoke: down both sides of the boulder to its axle.
        arm = face((s * 4.9, 0, 0), Y, Z, (s, 0, 0))
        out = [(y, z) for y, z in ((-2.6, -10.8), (2.6, -10.8), (1.3, -14.6), (1.4, AXLE), (0, AXLE - 1.9), (-1.4, AXLE), (-1.3, -14.6))]
        p.slab("Secondary", arm, out if arm.col[0].y > 0 else [(-y, z) for y, z in out][::-1], 0.9, 0.3)
        spun(p, "Hardware", (s * 4.95, 0, AXLE), (s * 6.0, 0, AXLE), [(0, 2.0), (0.6, 2.0), (1, 1.4)], 24)
        spun(p, "Detail", (s * 5.8, 0, AXLE), (s * 6.0, 0, AXLE), [(0, 0.9), (1, 0.7)], 6)
        for i in range(6):
            a = TAU * i / 6
            p.bolt(face((s * 5.95, math.cos(a) * 1.4, AXLE + math.sin(a) * 1.4), Y, Z, (s, 0, 0)), 0, 0, 0, 0.3, "Detail")
    # Fenders that curve over the boulder, front and back, with ice claws at their ends and icicles under them.
    for e in (-1, 1):
        points, widths = [], []
        for i in range(5):
            a = math.radians(92 - 11 * i) if e > 0 else math.radians(88 + 11 * i)
            points.append((0, math.cos(a) * (RADIUS + 1.0), AXLE + math.sin(a) * (RADIUS + 1.0)))
            widths.append(7.0 - 0.4 * i)
        p.bent("Secondary", points, widths, 0.8, X, 0.25)
        p.bent("Detail", [Vector(q) * 1 + Vector((0, 0, 0.45)) for q in points], [1.8] * 5, 0.45, X, 0.15)
        end = Vector(points[-1])
        for x, r, l in ((-2.2, 1.0, 3.4), (0, 1.35, 4.6), (2.2, 1.0, 3.4)):
            crystal(p, end + Vector((x, -e * 0.6, 0.3)), end + Vector((x * 1.15, e * l * 0.45, -l * 0.8)), r)
        for i, x in enumerate((-2.8, -1.4, 1.3, 2.7)):
            at = Vector(points[2 + i % 2]) + Vector((x, 0, -0.3))
            crystal(p, at, at + Vector((0, e * 0.5, -1.6 - 0.5 * (i % 3))), 0.45, "Ivory", False, 5)
        for s in (-1, 1):
            crystal(p, (s * 3.6, e * 2.4, -11.6), (s * 4.9, e * 5.2, -7.8), 1.05)
    band(p, -11.2, 3.6, 2.8, 0.8)


def boulder(p):
    """Built around its axle. Ground round, with flat scratched faces, stones frozen into it and two iron bands."""
    random.seed(4)

    def make(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts:
            k = 1 + 0.07 * noise.noise(v.co * 2.1) + 0.03 * noise.noise(v.co * 5.3)
            v.co = Vector((v.co.x * 4.9, v.co.y * RADIUS, v.co.z * RADIUS)) * min(1.0, k)

    planes = []
    for i in range(11):
        a = TAU * i / 11
        n = Vector((random.uniform(-0.6, 0.6), math.cos(a), math.sin(a))).normalized()
        planes.append((n * RADIUS * 0.91, n))
    shard(p, "Accent", make, planes)
    for i in range(14):
        a, s = TAU * i / 14 + 0.2, 1 if i % 2 else -1
        c = Vector((s * 4.0, math.cos(a) * 4.1, math.sin(a) * 4.1))
        p.boulder("Hardware" if i % 3 == 0 else "Accent", c, (0.75, 0.95, 0.95))
    for s in (-1, 1):
        hoop(p, "Secondary", -0.5, 0.5, 2.2, 2.9, 0.2, 24, Matrix.Translation((s * 4.5, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
        for i in range(3):  # ice frozen into the grooves, so that turning shows
            a = TAU * i / 3 + s
            d = Vector((0, math.cos(a), math.sin(a)))
            crystal(p, d * 3.0 + Vector((s * 3.8, 0, 0)), d * 5.6 + Vector((s * 3.5, 0, 0)), 0.7, "Ivory", False, 5)
    spun(p, "Hardware", (-4.9, 0, 0), (4.9, 0, 0), [(0, 1.0), (1, 1.0)], 14)


def build():
    b = Remake("ColossusSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.25, 0.2), Secondary=(0.6, 0.45), Accent=(0.05, 0.85), Hardware=(0.4, 0.65), Detail=(0.85, 0.3), Ivory=(0.1, 0.35))
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    boulder(b.node("wheels1", at=(0, 0, AXLE), soft=0))
    return b
