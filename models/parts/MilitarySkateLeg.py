"""Rapid Response: a skating leg that is the main landing gear of a cargo plane. A fat oleo strut with its drag brace and retract
jack is the thigh, the chrome piston with its torque links, two landing lights and a louvred calf is the shin, and a bogie with two
tires in line is the foot.

Made from scratch together with its effect. The pieces are those of landing gear: cylinder and piston of an oleo strut
(https://en.wikipedia.org/wiki/Oleo_Strut), side brace, retract jack, lock link and trailing arm
(https://navyflightmanuals.tpub.com/1278BK1_wch7/Figure-1-Main-Landing-Gear-Mlg-Major-Components-273.htm).
The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum."""

from kit.remake import *  # noqa: F403

GRADE = "Military"
# Olive drab, hazard yellow, black rubber, bright steel and the blue of a taxiway lamp.
PAINTS = dict(Primary="#5f7a34", Accent="#f0b01c", Hardware="#1b1c1e", Detail="#c3cbd1", Glow="#46b8ff", Red="#c4321f", Ivory="#c3cbb8")
GLOW = "#46b8ff"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware", "Red", "Ivory"))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Detail.Shin": [("shin", ("Detail", "Hardware"))],
    "Glow.Shin": [("shin", ("Glow",))],
    # The yellow yoke with the torque links rides on the piston: the scene slides it.
    "Accent.Shin": [("yoke", None), ("shin", ("Accent",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Detail.Foot": [("foot", ("Detail", "Hardware", "Accent"))],
    "Glow.Foot": [("foot", ("Glow",))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}
KNEE, ANKLE = 2.0, -13.0
# The tires: radius, height of the axles and how far in front of and behind the middle they sit.
RADIUS, AXLE, REACH = 3.85, -21.15, 4.0

Xv, Yv, Zv = Vector(X), Vector(Y), Vector(Z)


def plate(p, ch, s, x, points, depth=0.7, chamfer=0.2):
    """A plate that stands along the leg on one side (s), `x` from the middle, with this (y, z) outline, counterclockwise."""
    if s > 0:
        place = frame((x, 0, 0), Yv, Zv)
    else:
        place = frame((-x, 0, 0), -Yv, Zv)
        points = [(-y, z) for y, z in points][::-1]
    p.slab(ch, place, points, depth, chamfer)
    return place


def pin(p, at, r, half, ch="Accent"):
    """A joint pin across the leg with a collar and a nut on each end."""
    at = Vector(at)
    spun(p, "Hardware", at - Xv * half, at + Xv * half, [(0, r * 0.7), (0.06, r), (0.94, r), (1, r * 0.7)], 16)
    for s in (-1, 1):
        e = at + Xv * s * half
        spun(p, ch, e - Xv * s * 0.1, e + Xv * s * 0.3, [(0, r * 0.8), (0.7, r * 0.8), (1, r * 0.6)], 14)
        spun(p, "Detail", e + Xv * s * 0.25, e + Xv * s * 0.6, [(0, r * 0.38), (1, r * 0.3)], 6)


def collar(p, ch, z, r, long, sides=32, y=0.0):
    spun(p, ch, (0, y, z - long / 2), (0, y, z + long / 2), [(0, r * 0.9), (0.15, r), (0.85, r), (1, r * 0.9)], sides)


def jack(p, a, b, r, ch="Primary"):
    """A hydraulic jack: a painted barrel, a bright rod and an eye on each end."""
    a, b = Vector(a), Vector(b)
    mid = a.lerp(b, 0.55)
    d = (b - a).normalized()
    spun(p, ch, a, mid, [(0, r * 0.7), (0.05, r), (0.86, r), (0.9, r * 1.3), (0.99, r * 1.3), (1, r * 0.7)], 20)
    spun(p, "Detail", mid, b, [(0, r * 0.55), (1, r * 0.55)], 14)
    for e, k in ((a, 1), (b, -1)):
        spun(p, "Hardware", e - d * k * 0.45, e + d * k * 0.75, [(0, r * 0.6), (0.3, r * 1.05), (0.8, r * 1.0), (1, r * 0.7)], 14)
        pin(p, e, r * 0.6, r * 1.35)


def thigh(p):
    # The trunnion: the beam that the gear swings on, under its mounting plate.
    p.slab("Primary", frame((0, 0, 23.4), Xv, Yv), box(-5.3, -4.2, 5.3, 4.2, 1.2), 1.05, 0.25)
    for x in (-4.2, -1.6, 1.6, 4.2):
        for y in (-3.2, 3.2):
            p.bolt(frame((x, y, 24.45), Xv, Yv), 0, 0, 0, 0.45, "Detail")
    lug(p, (-5.4, 0, 21.8), (5.4, 0, 21.8), 2.1)
    # The outer cylinder of the oleo strut, with its gland collars.
    spun(
        p,
        "Primary",
        (0, 0, 22),
        (0, 0, 5.4),
        [(0, 2.9), (0.08, 3.1), (0.14, 2.55), (0.62, 2.55), (0.68, 2.95), (0.92, 2.95), (1, 2.3)],
        36,
    )
    for z, r in ((19.6, 3.35), (11.2, 2.95), (7.0, 3.3)):
        collar(p, "Detail", z, r, 0.7)
        for i in range(10):
            a = TAU * i / 10 + 0.2
            c = Vector((math.cos(a) * r, math.sin(a) * r, z))
            spun(p, "Hardware", c, c + Vector((math.cos(a), math.sin(a), 0)) * 0.35, [(0, 0.27), (1, 0.22)], 6)
    collar(p, "Accent", 9.3, 3.15, 1.7)
    for i in range(8):  # black bars on the yellow band
        a = TAU * i / 8
        c = Vector((math.cos(a) * 3.12, math.sin(a) * 3.12, 8.7))
        pipe(p, "Hardware", [c, c + Vector((-math.sin(a) * 0.55, math.cos(a) * 0.55, 1.2))], 0.3, 6, 1)
    # The two gear doors: one armored panel on each flank, ribbed, with a hazard board and a rating plate.
    for s in (-1, 1):
        door = [(-3.3, 10.0), (-1.2, 8.3), (2.2, 8.3), (3.9, 11.5), (3.9, 18.6), (2.0, 20.6), (-3.3, 20.6), (-4.3, 17.5), (-4.3, 12.5)]
        f = plate(p, "Primary", s, 4.25, door, 0.75, 0.25)
        for y, z in ((-3.5, 11.4), (3.2, 11.8), (3.2, 18.0), (-3.5, 19.6), (0, 19.8), (0.2, 9.1)):
            p.bolt(f, s * y, z, 0.75, 0.34, "Detail")
        stripes(p, face((s * 5.05, -0.1, 17.6), Yv, Zv, Xv * s), 5.6, 1.7, 5, "Accent", "Hardware")
        for z in (15.3, 14.1, 12.9):  # pressed stiffening ribs
            pipe(p, "Detail", [(s * 5.0, -3.2, z), (s * 5.0, 2.8, z)], 0.27, 8, 1)
        label(p, face((s * 5.02, -0.4, 10.6), Yv * s, Zv, Xv * s), 3.2, 1.7, "Detail", 3, 4 + s)
        for z in (19.0, 11.0):  # hinge arms to the strut
            pipe(p, "Hardware", [(s * 4.3, -1.2, z), (s * 2.2, -0.8, z)], 0.55, 10, 1)
    # The drag brace in front: two links that meet at a lock joint.
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 2.0, 4.6, 22.2), (s * 1.5, 6.4, 14.6)], 0.62, 12, 1)
        pipe(p, "Primary", [(s * 1.5, 6.4, 14.6), (s * 1.6, 2.9, 7.2)], 0.75, 12, 1)
        pipe(p, "Hardware", [(s * 1.9, 0.5, 22.4), (s * 2.0, 4.6, 22.2)], 0.6, 10, 1)
    pin(p, (0, 6.4, 14.6), 0.95, 2.2)
    pin(p, (0, 4.6, 22.2), 0.7, 2.5, "Detail")
    pin(p, (0, 2.9, 7.2), 0.8, 2.2, "Detail")
    pipe(p, "Hardware", [(-1.6, 5.6, 17.6), (1.6, 5.6, 17.6)], 0.4, 8, 1)
    # The retract jack behind, a nitrogen bottle beside it and two braided hoses.
    jack(p, (0, -5.6, 21.4), (0, -3.6, 7.6), 1.25, "Accent")
    pipe(p, "Hardware", [(0, -0.5, 7.4), (0, -3.6, 7.6)], 0.7, 10, 1)
    pipe(p, "Hardware", [(0, -2.0, 21.8), (0, -5.6, 21.4)], 0.7, 10, 1)
    for s in (-1, 1):
        braid(p, [(s * 2.4, -2.2, 20.6), (s * 3.3, -4.6, 17), (s * 2.9, -4.3, 11), (s * 2.3, -1.9, 6.4)], 0.32, "Hardware", "Hardware")
    gauge(p, face((2.0, 2.3, 17.2), (0.75, -0.66, 0), Zv, (0.66, 0.75, 0)), 1.1, "Accent")
    # The forks down to the knee drum.
    for s in (-1, 1):
        f = plate(
            p, "Primary", s, 2.8, [(-1.6, KNEE - 0.2), (1.6, KNEE - 0.2), (2.4, 4.6), (1.9, 7.2), (-1.9, 7.2), (-2.4, 4.6)], 1.0, 0.25
        )
        p.bolt(f, s * 1.0, 5.6, 1.0, 0.4, "Detail")
        p.bolt(f, -s * 1.0, 5.6, 1.0, 0.4, "Detail")
    lug(p, (-4.4, 0, KNEE), (4.4, 0, KNEE), 2.3)


def landing_light(p, at, r):
    """A landing light that looks forward: a drum, a chrome bezel with screws, ringed lens and a guard bar."""
    at = Vector(at)
    spun(p, "Hardware", at - Yv * 2.0, at, [(0, r * 0.45), (0.15, r * 0.8), (0.6, r * 1.02), (1, r * 1.05)], 28)
    spun(p, "Detail", at - Yv * 0.15, at + Yv * 0.75, [(0, r * 1.18), (0.6, r * 1.2), (1, r * 1.05), (0.98, r * 0.86), (0.2, r * 0.82)], 32)
    spun(p, "Glow", at, at + Yv * 0.45, [(0, r * 0.84), (0.6, r * 0.7), (1, r * 0.5), (1.02, r * 0.1)], 28)
    spun(p, "Glow", at + Yv * 0.4, at + Yv * 0.85, [(0, r * 0.3), (0.7, r * 0.24), (1, r * 0.08)], 20)
    hoop(p, "Hardware", 0.42, 0.66, r * 0.46, r * 0.6, 0.06, 28, Matrix.Translation(at))
    for i in range(8):
        a = TAU * i / 8 + 0.4
        c = at + Vector((math.cos(a) * r * 1.03, 0.7, math.sin(a) * r * 1.03))
        spun(p, "Hardware", c, c + Yv * 0.2, [(0, 0.17), (1, 0.13)], 6)
    for w, up in ((Xv, Zv), (Zv, Xv)):  # a crossed wire guard
        for o in (-0.36, 0.36):
            c = at + up * o * r + Yv * 1.05
            pipe(
                p, "Hardware", [c - w * r * 0.95 - Yv * 0.35, c - w * r * 0.45, c + w * r * 0.45, c + w * r * 0.95 - Yv * 0.35], 0.13, 6, 3
            )


def shin(p, yoke):
    # The knee clevis inside the thigh's forks, and the bright piston of the strut.
    for s in (-1, 1):
        plate(p, "Primary", s, 1.75, [(-1.4, -3.6), (1.4, -3.6), (1.7, 0.6), (1.0, 2.6), (-1.0, 2.6), (-1.7, 0.6)][:], 0.75, 0.2)
    spun(p, "Primary", (0, 0, -2.0), (0, 0, -5.0), [(0, 2.1), (0.2, 2.7), (0.8, 2.7), (1, 2.0)], 32)
    spun(p, "Detail", (0, 0, -4.6), (0, 0, -11.6), [(0, 1.9), (1, 1.9)], 24)
    collar(p, "Hardware", -5.3, 1.9, 0.6)
    spun(p, "Primary", (0, 0, -10.6), (0, 0, -12.2), [(0, 2.0), (0.3, 2.45), (0.8, 2.3), (1, 1.6)], 28)
    collar(p, "Detail", -11.0, 2.55, 0.45)
    # The two landing lights in front of the knee, on a bar.
    pipe(p, "Primary", [(-3.6, 1.6, -3.6), (3.6, 1.6, -3.6)], 0.9, 14, 1)
    at = Vector((0, 4.4, -3.7))
    landing_light(p, at, 3.0)
    pipe(p, "Hardware", [(0, 1.6, -3.7), (0, 2.6, -3.7)], 1.3, 12, 1)
    # A hood over the lamp, so it looks like a lamp and not a face.
    with p.placed(Matrix.Translation(at)):
        arc(p, "Primary", Matrix.Rotation(math.pi / 2, 4, "X"), 3.5, 4.0, math.radians(25), math.radians(155), -1.1, 1.2, 0.15, 12, 0.6)
    for s in (-1, 1):
        pipe(p, "Detail", [at + Vector((s * 3.4, -0.4, 1.3)), at + Vector((s * 3.3, -2.8, 0.2))], 0.35, 8, 1)
        braid(p, [(s * 2.6, 2.2, -4.6), (s * 3.3, 1.0, -6.8), (s * 2.2, 1.4, -9.6), (s * 1.3, 1.6, -11)], 0.27, "Hardware", "Hardware")
    # The calf: a louvred fairing on each side behind the piston.
    for s in (-1, 1):
        calf = [(-6.8, -8.4), (-5.0, -11.8), (-1.6, -10.8), (0.4, -6.6), (-0.6, -1.6), (-4.2, -0.9), (-7.2, -4.0)]
        f = plate(p, "Primary", s, 3.4, calf, 1.05, 0.3)
        for k, z in enumerate((-3.9, -5.4, -6.9, -8.4)):
            pipe(p, "Hardware", [(s * 4.45, -5.6 + 0.1 * k, z - 0.35), (s * 4.45, -2.4 + 0.1 * k, z + 0.35)], 0.42, 8, 1)
        for y, z in ((-5.2, -3.6), (-2.2, -2.9), (-4.4, -10.2), (-1.8, -9.2)):
            p.bolt(f, s * y, z, 1.05, 0.34, "Detail")
        pipe(p, "Detail", [(s * 2.9, -3.0, -3.4), (s * 1.2, -0.8, -3.4)], 0.55, 10, 1)
    # The shin guard: a ridged plate in front of the piston, under the lights.
    guard = face((0, 2.9, -8.6), X, (0, 0, 1), (0, 1, 0))
    p.slab("Primary", guard, [(-2.0, -3.4), (2.0, -3.4), (3.2, -1.0), (3.0, 2.0), (-3.0, 2.0), (-3.2, -1.0)], 0.9, 0.3)
    p.slab("Hardware", guard @ Matrix.Translation((0, 0, 0.8)), box(-1.5, -2.2, 1.5, 0.6, 0.4), 0.25, 0.06)
    for y in (-1.6, -0.8, 0.0):
        pipe(p, "Detail", [guard @ Vector((-1.2, y, 1.15)), guard @ Vector((1.2, y, 1.15))], 0.2, 6, 1)
    for x in (-2.4, 2.4):
        p.bolt(guard, x, 1.1, 0.9, 0.36, "Detail")
    pipe(p, "Hardware", [(0, 0.8, -8.6), (0, 3.0, -8.6)], 0.7, 8, 1)
    # The yoke that slides on the piston, with the torque links: two forks that meet in a point behind.
    spun(yoke, "Accent", (0, 0, -8.0), (0, 0, -9.9), [(0, 1.9), (0.15, 2.35), (0.85, 2.35), (1, 1.9)], 32)
    for s in (-1, 1):
        for z0, z1 in ((-5.6, -7.9), (-10.2, -7.9)):
            pipe(yoke, "Accent", [(s * 1.7, -1.3, z0), (s * 0.85, -6.4, z1)], lambda t: 0.62 - 0.12 * t, 10, 1)
        pipe(yoke, "Accent", [(s * 1.6, 0, -8.9), (s * 2.9, 0.2, -8.9)], 0.7, 12, 1)
    for y, z, h in ((-1.3, -5.6, 2.1), (-6.4, -7.9, 1.5), (-1.3, -10.2, 2.1)):
        pipe(yoke, "Accent", [(-h, y, z), (h, y, z)], 0.55, 10, 1)
    lug(p, (-3.6, 0, ANKLE), (3.6, 0, ANKLE), 1.75)


def foot(p):
    # The ankle block and the bogie beam that carries both axles.
    for s in (-1, 1):
        cheek = [(-2.2, -16.4), (2.2, -16.4), (1.6, -13.4), (0.7, -12.4), (-0.7, -12.4), (-1.6, -13.4)]
        plate(p, "Primary", s, 3.65, cheek, 0.8, 0.2)
        beam = [
            (-6.0, -22.4),
            (-3.4, -22.4),
            (-1.6, -19.0),
            (1.6, -19.0),
            (3.4, -22.4),
            (6.0, -22.4),
            (6.0, -20.0),
            (3.2, -16.6),
            (1.8, -15.4),
            (-1.8, -15.4),
            (-3.2, -16.6),
            (-6.0, -20.0),
        ]
        f = plate(p, "Primary", s, 3.55, beam, 1.25, 0.3)
        for y, z in ((-1.9, -17.2), (1.9, -17.2), (0, -16.3)):
            p.bolt(f, s * y, z, 1.25, 0.4, "Detail")
        for y in (-REACH, REACH):  # axle caps
            a = Vector((s * 4.7, y, AXLE))
            spun(p, "Detail", a, a + Xv * s * 0.6, [(0, 1.55), (0.5, 1.55), (1, 1.15)], 24)
            spun(p, "Accent", a + Xv * s * 0.55, a + Xv * s * 1.0, [(0, 0.8), (0.7, 0.75), (1, 0.45)], 16)
            boltring(p, a + Xv * s * 0.55, Yv, Zv * s, 1.12, 6, 0.18, 0.3, "Hardware")
        # A runway lamp on the beam, and a brake hose to each axle.
        lamp = Vector((s * 5.0, 0, -18.1))
        spun(p, "Hardware", lamp - Xv * s * 0.3, lamp + Xv * s * 0.45, [(0, 1.3), (0.7, 1.3), (1, 1.05)], 20)
        spun(p, "Glow", lamp + Xv * s * 0.4, lamp + Xv * s * 0.95, [(0, 0.92), (0.5, 0.75), (1, 0.2)], 20)
        hoop(
            p,
            "Detail",
            -0.1,
            0.1,
            0.95,
            1.2,
            0.05,
            20,
            along(lamp + Xv * s * 0.5, lamp + Xv * s * 1.5) @ Matrix.Rotation(math.pi / 2, 4, "X"),
        )
        for y in (-REACH, REACH):
            braid(p, [(s * 4.2, y * 0.25, -15.6), (s * 5.4, y * 0.7, -17.3), (s * 5.1, y * 0.95, -19.8)], 0.24, "Hardware", "Hardware")
    pipe(p, "Detail", [(-3.6, 0, -16.6), (3.6, 0, -16.6)], 0.9, 14, 1)
    # A mud guard over each tire.
    for y in (-REACH, REACH):
        k = 1 if y > 0 else -1
        arch = []
        for i in range(9):
            a = math.radians(38 + 92 * i / 8)
            arch.append((y - k * math.cos(a) * (RADIUS + 0.55), AXLE + math.sin(a) * (RADIUS + 0.55)))
        rings = []
        for yy, zz in arch:
            r = Vector((0, yy - y, zz - AXLE)).normalized()
            rings.append([tuple(Vector((x, yy, zz)) + r * h) for x, h in ((-2.9, 0), (2.9, 0), (2.7, 0.55), (-2.7, 0.55))])
        p.loft("Primary", FLAT, rings)
        for yy, zz in (arch[1], arch[4], arch[7]):
            r = Vector((0, yy - y, zz - AXLE)).normalized()
            pipe(p, "Detail", [Vector((-2.8, yy, zz)) + r * 0.55, Vector((2.8, yy, zz)) + r * 0.55], 0.22, 6, 1)


def wheel(p):
    """One fat aircraft tire on a split hub, built around its axle."""
    tyre = [
        (0, 2.2),
        (0, 2.9),
        (0.1, 3.5),
        (0.22, 3.8),
        (0.3, 3.85),
        (0.33, 3.62),
        (0.37, 3.85),
        (0.48, 3.85),
        (0.5, 3.62),
        (0.52, 3.85),
        (0.63, 3.85),
        (0.67, 3.62),
        (0.7, 3.85),
        (0.78, 3.8),
        (0.9, 3.5),
        (1, 2.9),
        (1, 2.2),
        (0.8, 1.9),
        (0.2, 1.9),
        (0, 2.2),
    ]
    spun(p, "Hardware", (-2.4, 0, 0), (2.4, 0, 0), tyre, 36)
    spun(p, "Accent", (-2.25, 0, 0), (2.25, 0, 0), [(0, 1.9), (0.05, 2.35), (0.12, 2.0), (0.88, 2.0), (0.95, 2.35), (1, 1.9)], 28)
    for e in (-1, 1):
        for i in range(6):
            a = TAU * i / 6
            c = Vector((e * 2.0, math.cos(a) * 1.3, math.sin(a) * 1.3))
            spun(p, "Hardware", c, c + Xv * e * 0.25, [(0, 0.4), (1, 0.32)], 10)
    spun(p, "Detail", (-3.6, 0, 0), (3.6, 0, 0), [(0, 0.8), (1, 0.8)], 14)


def build():
    b = Remake("MilitarySkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.3, 0.45), Accent=(0.3, 0.4), Hardware=(0.25, 0.7), Detail=(0.9, 0.25))
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"), b.node("yoke"))
    foot(b.node("foot"))
    wheel(b.node("wheels1", at=(0, REACH, AXLE)))
    wheel(b.node("wheels2", at=(0, -REACH, AXLE)))
    return b
