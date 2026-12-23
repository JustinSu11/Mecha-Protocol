"""Salvage hover stabilizer, "Flywheel". The cast iron flywheel of a punch press keeps the mech level: it turns in two bearings on a
short thick collar, a flat leather belt drives it over two idler rollers, brass drip oilers feed the bearings, and a carbide lamp
behind it shines through its five curved spokes. The open side looks to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#c4281c",
    Secondary="#1f6f66",
    Accent="#9a5a28",
    Hardware="#1f1d1e",
    Detail="#77726e",
    Red="#e23a22",
    Gold="#e9aa2c",
    Ivory="#efe6cc",
    Copper="#c9653a",
)
MESHES = {
    "Primary.HaloA": [("wheel", None)],
    "Detail.HaloA": [("tyre*", None)],
    "Secondary": [("*", ("Secondary", "Primary", "Red"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Ivory"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd488"
PLAIN = 9000
# The middle of the flywheel: it turns around the y line through it.
MID = Vector((0, 0, 0.45))


def carbide(point, _facing):
    """The reflector of the lamp: white at the flame, deep amber at its rim, with the rings of the mirror."""
    r = min(1, math.hypot(point.x, point.z - MID.z) / 3.2)
    ring_ = 1 if int(r * 7) % 2 == 0 else 0.78
    return (ring_, (1 - 0.5 * r) * ring_, (0.85 - 0.75 * r) * ring_)


SHADES = {"Glow": carbide}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def at(a, r, y=0.0):
    """A point at angle a and radius r around the axle."""
    return MID + Vector((math.cos(a) * r, y, math.sin(a) * r))


def build():
    b = Remake("SalvageHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    trim = b.node("trim", ornament=True)
    move = Matrix.Translation(MID)

    # the collar: a bolted plate, then a short thick neck with a steel band
    p.slab("Hardware", frame((0, 0, -6), X, Y), poly(8, 4.9, TAU / 16), 0.5, 0.14)
    boltring(p, (0, 0, -5.5), X, Y, 4.05, 8, 0.3, TAU / 16)
    p.slab("Secondary", frame((0, 0, -5.52), X, Y), box(-3.2, -3.7, 3.2, 3.7, 1.1), 0.75, 0.22)
    p.slab("Hardware", frame((0, 0, -4.85), X, Y), box(-2.7, -3.2, 2.7, 3.2, 0.9), 0.2, 0.06)
    for sx in (-1, 1):
        stripes(trim, face((sx * 3.22, 0, -5.15), Y, Z, (sx, 0, 0)), 3.6, 0.45, 8)

    # the front bearing: an open A of two cast legs, so that the spokes show between them
    for sx in (-1, 1):
        p.bent("Secondary", [(sx * 2.9, -2.45, -5.2), (sx * 1.5, -2.45, -2.4), (sx * 0.55, -2.45, -0.2)], [1.25, 0.95, 1.0], 0.75, Y, 0.18)
        p.bolt(face((sx * 2.65, -2.85, -4.65), X, Z, yv(-1)), 0, 0, 0, 0.32)
    bar(p, "Secondary", (-1.6, -2.45, -2.6), (1.6, -2.45, -2.6), 0.5, 0.7)
    # the back one: a broad cast web
    f = face((0, 2.25, 0), X, Z, Y)
    p.slab("Secondary", f, [(-2.9, -5.2), (2.9, -5.2), (1.2, 0.2), (0.9, 1.3), (-0.9, 1.3), (-1.2, 0.2)], 0.6, 0.18)
    for sy, y in ((-1, -2.45), (1, 2.55)):
        # the pillow block with its cap, two studs and a brass drip oiler with a glass of oil
        spun(p, "Secondary", MID + yv(y - 0.55), MID + yv(y + 0.55), ring(0, 1.35, 1.1, 0.18), 24)
        spun(p, "Gold", MID + yv(y + sy * 0.5), MID + yv(y + sy * 0.8), ring(0.55, 1.0, 0.3, 0.08), 24)
        boltring(p, MID + yv(y + sy * 0.57), X if sy < 0 else Z, Z if sy < 0 else X, 1.12, 4, 0.2, math.pi / 4)
        base = MID + Vector((0, y, 1.3))
        spun(p, "Gold", base, base + Vector((0, 0, 0.3)), ring(0, 0.32, 0.3, 0.06), 12)
        spun(p, "Ivory", base + Vector((0, 0, 0.3)), base + Vector((0, 0, 0.95)), ring(0, 0.42, 0.65, 0.1), 14)
        spun(p, "Gold", base + Vector((0, 0, 0.93)), base + Vector((0, 0, 1.3)), [(0, 0.48), (0.5, 0.48), (0.6, 0.2), (1, 0.14)], 14)

    # the axle and its end, with a square key
    spun(p, "Hardware", MID + yv(-3.3), MID + yv(3.1), ring(0, 0.55, 6.4, 0.1), 16)
    spun(p, "Detail", MID + yv(-3.55), MID + yv(-3.2), ring(0, 0.4, 0.35, 0.08), 12)
    bar(p, "Gold", MID + Vector((0, -3.7, 0)), MID + Vector((0, -3.5, 0)), 0.32)

    # the clutch: a pull rod up the front leg to a wedge at the bearing, and a lever with a red knob
    bar(p, "Detail", (3.3, -3.0, -4.6), (1.5, -3.0, -0.6), 0.24)
    spun(p, "Hardware", (1.75, -3.0, -1.15), (1.05, -3.0, 0.4), ring(0, 0.34, 1.7, 0.08), 10)
    spring(p, (3.1, -3.0, -4.15), (2.35, -3.0, -2.5), 0.4, 6, 0.1, "Gold", None)
    bar(p, "Detail", (3.3, -3.0, -4.7), (5.0, -3.0, -2.6), 0.3)
    p.ball("Red", (5.05, -3.0, -2.5), 0.55, 14)

    # the flywheel: five curved spokes with a raised rib, a fat keyed hub and the red flanks of the rim
    w = b.node("wheel", MID)
    for i in range(5):
        a = TAU * i / 5 + 0.6
        pts = [at(a + turn, r) - MID for r, turn in ((0.9, 0.0), (1.9, 0.22), (3.0, 0.26), (4.1, 0.1))]
        w.bent("Primary", pts, [1.3, 0.85, 0.75, 1.15], 0.8, Y, 0.22)
        for s in (-1, 1):
            w.bent("Red", [q + yv(s * 0.45) for q in pts], [0.34, 0.26, 0.24, 0.3], 0.18, Y, 0.05)
    spun(w, "Primary", yv(-1.35), yv(1.35), [(0, 0.95), (0.15, 1.35), (0.85, 1.35), (1, 0.95)], 24)
    for s in (-1, 1):
        boltring(w, yv(s * 1.33), X if s < 0 else Z, Z if s < 0 else X, 0.95, 5, 0.14)
    tube(w, "Primary", [(-1.15, 3.8), (-1.2, 4.0), (-1.2, 4.55), (1.2, 4.55), (1.2, 4.0), (1.15, 3.8), (0.35, 3.72), (-0.35, 3.72)], 48)
    t = b.node("tyre", MID)
    tube(
        t,
        "Detail",
        [(-1.4, 4.45), (-1.45, 4.85), (-1.15, 5.05), (0.0, 5.12), (1.15, 5.05), (1.45, 4.85), (1.4, 4.45), (1.15, 4.4), (-1.15, 4.4)],
        48,
    )
    # the bright machined lips of the rim, and the oil groove between the bolts
    for s in (-1, 1):
        tube(t, "Gold", [(s * 1.38, 5.0), (s * 1.22, 5.1), (s * 1.16, 5.06), (s * 1.34, 4.96)], 48)
        tube(t, "Hardware", [(s * 1.44, 4.56), (s * 1.52, 4.54), (s * 1.52, 4.62), (s * 1.44, 4.64)], 48)
        for i in range(15):
            a = TAU * i / 15
            t.bolt(face(at(a, 4.78, s * 1.42) - MID, across(a)[1], across(a)[0], yv(s)), 0, 0, 0, 0.17, "Hardware")
        # two balance weights that someone bolted on
        for a in (1.0 + s, 1.0 + s + math.pi):
            f = face(at(a, 4.15, s * 1.2) - MID, across(a)[1], across(a)[0], yv(s))
            t.slab("Gold" if a < 3 else "Hardware", f, box(-0.75, -0.38, 0.75, 0.38, 0.18), 0.38, 0.08)
            for x in (-0.4, 0.4):
                t.bolt(f, x, 0, 0.36, 0.16)

    # the flat leather belt over the back half of the rim, down to an idler roller on each side
    lie = move @ Matrix.Rotation(math.pi / 2, 4, "X")
    arc(p, "Accent", lie, 5.14, 5.36, math.radians(-12), math.radians(192), -1.3, -0.15, 0.08, 30)
    for sx in (-1, 1):
        a = math.radians(-12 if sx > 0 else 192)
        top, low = at(a, 5.25, 0.72), Vector((sx * 5.2, 0.72, -4.45))
        p.bent(
            "Accent", [top + Vector((0, 0, 0.15)), top.lerp(low, 0.5) + Vector((sx * 0.08, 0, 0)), low], [1.15, 1.15, 1.15], 0.22, Y, 0.06
        )
        c = Vector((sx * 4.65, 0.72, -4.5))
        spun(p, "Hardware", c - yv(0.75), c + yv(0.75), [(0, 0.75), (0.15, 0.62), (0.85, 0.62), (1, 0.75)], 16)
        spun(p, "Gold", c - yv(0.95), c + yv(0.95), ring(0, 0.28, 1.9, 0.06), 10)
        for sy in (-1, 1):
            bar(p, "Secondary", (sx * 2.9, c.y + sy * 0.92, -5.0), (c.x, c.y + sy * 0.92, -4.5), 0.6, 0.22)
    # the belt is laced together where it broke
    for k in range(3):
        for da in (-0.05, 0.05):
            a = math.radians(58) + da
            p.bolt(face(at(a, 5.34, 0.35 + k * 0.37), across(a)[1], yv(1), across(a)[0]), 0, 0, 0, 0.11)

    # the carbide lamp: a mirror in a brass hoop behind the spokes, its flame, and the gas tank with its water valve
    g = b.node("lit")
    spun(g, "Glow", MID + yv(2.0), MID + yv(2.16), [(0, 3.05), (1, 3.05)], 40)
    hoop(p, "Gold", 1.75, 2.45, 3.0, 3.4, 0.16, 40, move)
    tube(p, "Hardware", [(2.15, 3.05), (2.45, 3.15), (3.05, 2.0), (3.15, 1.2), (2.85, 1.2), (2.2, 2.7)], 32, move)
    for i in range(8):
        a = TAU * i / 8 + 0.3
        p.bolt(face(at(a, 3.2, 1.74), across(a)[1], across(a)[0], yv(-1)), 0, 0, 0, 0.14)
    for i in range(10):
        e, _ = across(TAU * i / 10)
        p.bent(
            "Secondary",
            [MID + e * 3.2 + yv(2.45), MID + e * 2.6 + yv(2.95), MID + e * 1.5 + yv(3.3)],
            [0.4, 0.34, 0.3],
            0.24,
            across(TAU * i / 10)[1],
            0.06,
        )
    spun(p, "Gold", MID + yv(3.0), MID + yv(5.3), [(0, 1.5), (0.1, 1.8), (0.2, 1.55), (0.75, 1.55), (0.83, 1.8), (0.92, 1.7), (1, 0.9)], 28)
    for y in (3.75, 4.35):
        hoop(p, "Copper", y, y + 0.22, 1.4, 1.72, 0.06, 28, move)
    spun(p, "Copper", MID + Vector((0, 4.3, 1.45)), MID + Vector((0, 4.3, 2.1)), [(0, 0.4), (0.6, 0.4), (0.7, 0.55), (1, 0.5)], 8)
    bar(p, "Hardware", MID + Vector((-0.7, 4.3, 2.15)), MID + Vector((0.7, 4.3, 2.15)), 0.22)
    gauge(p, face(MID + yv(5.3), X, Z, Y), 0.8, "Gold")
    for sx in (-1, 1):
        pipe(
            p,
            "Copper",
            [MID + Vector((sx * 1.3, 4.6, -0.8)), (sx * 2.2, 4.6, -2.6), (sx * 2.0, 3.6, -4.6), (sx * 1.6, 3.0, -5.1)],
            0.2,
            8,
            5,
        )
        fitting(p, (sx * 1.6, 3.0, -5.3), Z, 0.22, "Gold")

    b.shine = dict(
        Primary=(0.25, 0.42),
        Secondary=(0.3, 0.5),
        Accent=(0.05, 0.75),
        Detail=(0.8, 0.45),
        Gold=(0.8, 0.34),
        Ivory=(0.1, 0.25),
        Copper=(0.95, 0.3),
        Red=(0.2, 0.45),
    )
    b.spots["mid"] = list(MID)
    chips(p, 55, 3, "Secondary", 1.0)
    chips(w, 35, 4, "Primary", 0.8)
    return b
