"""Siege skate leg, "Breach Runner". The thigh is a small locomotive boiler with brass bands and a safety valve. The knee carries
a connecting rod. The shin ends in a red buffer beam with two great sprung buffers and a coupling hook, under a headlamp. The foot
is a two-axle railway bogie: flanged red wheels, green side frames, axle boxes and leaf springs.

The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.remake import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(Primary="#1f7452", Secondary="#3c4248", Accent="#cf2a1c", Hardware="#17181a", Detail="#d6c08a")
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware", "Accent"))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary", "Accent"))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware", "Detail"))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}
GLOW = "#ff9a24"
PLAIN = 9000

KNEE, ANKLE = 2.0, -13.0
RADIUS, AXLE, REACH = 3.5, -21.4, 4.0
Y_ = Vector(Y)


def lamp(point, _facing):
    share = 1 - min(1, math.hypot(point.x, point.z + 2.6) / 2.4)
    return (1, 0.55 + 0.45 * share, 0.18 + 0.7 * share)


SHADES = {"Glow": lamp}


def upright(p, ch, z0, z1, r, prof=None, sides=32):
    spun(p, ch, (0, 0, z0), (0, 0, z1), prof or [(0, r * 0.9), (0.06, r), (0.94, r), (1, r * 0.9)], sides)


def thigh(p):
    # The mounting saddle on top.
    p.slab("Secondary", frame((0, 0, 23.9), X, Y), box(-4.8, -4.4, 4.8, 4.4, 1.2), 1.1, 0.25)
    for x in (-3.8, 3.8):
        for y in (-3.3, 3.3):
            p.bolt(frame((x, y, 25.0), X, Y), 0, 0, 0, 0.45, "Detail")
    upright(p, "Hardware", 22.4, 24.0, 3.2)
    # The boiler, standing on end, with smokebox door rings and brass bands.
    upright(p, "Primary", 8.2, 22.6, 4.5, [(0, 3.4), (0.06, 4.3), (0.1, 4.5), (0.9, 4.5), (0.94, 4.2), (1, 3.3)], 40)
    for z in (9.8, 14.0, 18.2, 21.2):
        upright(p, "Detail", z - 0.3, z + 0.3, 4.85, sides=40)
        for i in range(12):
            a = TAU * i / 12 + 0.26
            c = Vector((math.cos(a) * 4.5, math.sin(a) * 4.5, z + 0.75))
            d = Vector((math.cos(a), math.sin(a), 0))
            spun(p, "Secondary", c - d * 0.1, c + d * 0.28, [(0, 0.27), (1, 0.18)], 6)
    # A round smokebox door on the front, with its wheel to open it and two hinge straps.
    door = (0, 4.2, 16.1)
    spun(p, "Secondary", door, (0, 5.4, 16.1), [(0, 3.0), (0.4, 3.0), (0.7, 2.5), (1, 1.2)], 36)
    boltring(p, (0, 5.05, 16.1), X, Z, 2.6, 10, 0.26)
    spun(p, "Detail", (0, 5.3, 16.1), (0, 6.3, 16.1), [(0, 0.55), (0.6, 0.4), (1, 0.55)], 12)
    pipe(p, "Detail", [(math.cos(TAU * i / 20) * 1.25, 6.1, 16.1 + math.sin(TAU * i / 20) * 1.25) for i in range(21)], 0.2, 8, 1)
    for i in range(4):
        a = TAU * i / 4 + 0.78
        pipe(p, "Detail", [(0, 6.1, 16.1), (math.cos(a) * 1.25, 6.1, 16.1 + math.sin(a) * 1.25)], 0.13, 6, 1)
    # Safety valves and a whistle on the back shoulder.
    for x in (-2.2, 2.2):
        spun(p, "Detail", (x, -4.0, 18.5), (x, -5.6, 21.6), [(0, 0.55), (0.6, 0.45), (0.7, 0.8), (0.85, 0.8), (1, 0.3)], 14)
    # The smokestack behind the boiler, with its flared cap.
    spun(p, "Secondary", (0, -4.8, 14.0), (0, -5.6, 23.0), [(0, 0.9), (0.08, 1.25), (0.75, 1.15), (0.85, 1.9), (0.95, 1.9), (1, 1.3)], 24)
    for z, y in ((15.0, -4.9), (19.0, -5.25)):
        spun(p, "Detail", (0, y, z), (0, y - 0.04, z + 0.5), [(0, 1.4), (0.5, 1.55), (1, 1.4)], 24)
    # Water tanks on both sides, red edged, with a filler cap.
    for s in (-1, 1):
        side = frame((s * 4.2, 0, 0), Y_ * s, Z)
        tank = [(s * y, z) for y, z in ((-3.2, 9.2), (3.0, 9.2), (3.6, 10.4), (3.6, 17.6), (2.4, 19.0), (-3.2, 19.0))][::s]
        p.slab("Primary", side, tank, 1.5, 0.3)
        p.slab("Secondary", side @ Matrix.Translation((0, 0, 1.4)), box(-2.4, 10.4, 2.4, 17.4, 0.7), 0.3, 0.1)
        p.slab("Primary", side @ Matrix.Translation((0, 0, 1.6)), box(-1.7, 11.1, 1.7, 16.7, 0.5), 0.25, 0.08)
        for y in (-2.0, 2.0):
            for z in (10.9, 13.9, 16.9):
                p.bolt(side, y, z, 1.75, 0.24, "Detail")
        pipe(p, "Detail", [(s * 5.3, -2.8, 9.4), (s * 5.4, -3.8, 7.4), (s * 4.0, -3.4, 4.2), (s * 2.6, -2.0, KNEE + 1.2)], 0.38, 10, 4)
    # The firebox under the boiler and the two frame plates down to the knee.
    p.slab("Secondary", frame((0, 0, 6.8), X, Y), box(-3.6, -3.2, 3.6, 3.4, 0.9), 1.5, 0.3)
    for s in (-1, 1):
        side = frame((s * 3.9, 0, 0), Y_ * s, Z)
        p.slab("Secondary", side, [(s * y, z) for y, z in ((-1.9, 0.4), (1.9, 0.4), (3.0, 7.4), (-3.0, 7.4))][::s], 0.9, 0.25)
        for z in (4.2, 6.2):
            p.bolt(side, 0, z, 0.95, 0.4, "Detail")
    upright(p, "Hardware", 3.6, 7.0, 2.0)
    lug(p, (-4.8, 0, KNEE), (4.8, 0, KNEE), 2.3)


def shin(p):
    for s in (-1, 1):  # the forks around the knee drum
        side = frame((s * 4.9, 0, 0), Y_ * s, Z)
        p.slab("Secondary", side, [(s * y, z) for y, z in ((-1.3, -2.6), (1.3, -2.6), (1.6, 1.6), (0, 2.9), (-1.6, 1.6))][::s], 0.6, 0.18)
        spun(p, "Detail", (s * 5.4, 0, KNEE), (s * 5.95, 0, KNEE), [(0, 0.8), (1, 0.55)], 8)
        # The connecting rod from the knee to the ankle, with a round brass end at each.
        x = s * 5.35
        p.slab(
            "Detail",
            frame((s * 4.9, 0, 0), Y_ * s, Z),
            [(s * y, z) for y, z in ((-0.5, -12.0), (0.5, -12.0), (0.75, -2.2), (-0.75, -2.2))][::s],
            0.55,
            0.15,
        )
        spun(p, "Secondary", (s * 4.2, 0, ANKLE), (s * 5.6, 0, ANKLE), [(0, 1.5), (0.75, 1.5), (1, 1.0)], 18)
        p.bolt(frame((s * 5.6, 0, ANKLE), Y_ * s, Z), 0, 0, 0, 0.55, "Detail")
    # The armored body of the shin, tapering down, with a hood over the lamp.
    post = [(-3.4, -2.8), (3.4, -2.8), (4.1, 0.0), (2.6, 2.6), (-2.6, 2.6), (-4.1, 0.0)]
    p.loft(
        "Primary",
        FLAT,
        [poly_at(z, [(x * k, y * k) for x, y in post]) for z, k in ((-11.4, 0.65), (-7.0, 0.95), (-1.6, 1.15), (-0.4, 0.9))],
    )
    for z, k in ((-5.0, 0.98), (-9.6, 0.7)):
        p.loft("Hardware", FLAT, [poly_at(z + d, [(x * k * 1.07, y * k * 1.1) for x, y in post]) for d in (-0.35, 0.35)])
    # The headlamp.
    spun(p, "Secondary", (0, 2.3, -2.6), (0, 4.5, -2.6), [(0, 1.9), (0.5, 2.2), (0.85, 2.45), (1, 2.3)], 32)
    spun(p, "Glow", (0, 4.3, -2.6), (0, 4.8, -2.6), [(0, 1.85), (0.6, 1.5), (1, 0.7)], 32)
    pipe(p, "Detail", [(math.cos(TAU * i / 24) * 2.3, 4.55, -2.6 + math.sin(TAU * i / 24) * 2.3) for i in range(25)], 0.24, 8, 1)
    for a in (-0.9, 0.9):
        pipe(p, "Hardware", [(a, 4.95, -4.4), (a, 4.95, -0.8)], 0.11, 6, 1)
    # The buffer beam: a red plank with a brass edge, two sprung buffers and a coupling hook with its chain.
    beam = face((0, 2.6, -8.0), X, Z, (0, 1, 0))
    p.slab("Accent", beam, box(-6.0, -1.9, 6.0, 1.7, 0.5), 1.4, 0.3)
    p.slab("Secondary", beam @ Matrix.Translation((0, 0, -0.5)), box(-4.6, -2.3, 4.6, 2.1, 0.5), 0.7, 0.15)
    for x in (-5.3, -2.2, -1.2, 1.2, 2.2, 5.3):
        for z in (-1.15, 0.95):
            p.bolt(beam, x, z, 1.4, 0.25, "Detail")
    for s in (-1, 1):
        x = s * 3.8
        spun(p, "Hardware", (x, 3.9, -8.1), (x, 5.3, -8.1), [(0, 1.45), (0.3, 1.45), (0.4, 1.1), (1, 1.05)], 24)
        for k in range(4):  # the coil of the spring
            y = 4.55 + 0.42 * k
            spun(p, "Detail", (x, y, -8.1), (x, y + 0.24, -8.1), [(0, 1.0), (0.5, 1.3), (1, 1.0)], 20)
        spun(p, "Secondary", (x, 5.3, -8.1), (x, 6.6, -8.1), [(0, 0.7), (1, 0.7)], 16)
        spun(p, "Detail", (x, 6.5, -8.1), (x, 7.6, -8.1), [(0, 0.9), (0.4, 2.0), (0.75, 2.05), (1, 1.5)], 32)
    pipe(p, "Hardware", [(0, 3.9, -7.6), (0, 5.4, -7.6), (0, 5.9, -8.4), (0, 5.3, -9.0), (0, 4.8, -8.6)], 0.45, 10, 5)
    for i in range(4):
        c = Vector((0, 4.8 + 0.12 * i, -9.4 - 0.75 * i))
        u, v = (Vector(X), Vector(Z)) if i % 2 else (Vector(Y), Vector(Z))
        pipe(p, "Detail", [c + u * math.cos(TAU * k / 12) * 0.32 + v * math.sin(TAU * k / 12) * 0.55 for k in range(13)], 0.13, 6, 1)
    # Sand boxes low on both sides with their pipes, and a steam cylinder at the back.
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 2.6, -2.4, -2.0), (s * 3.4, -4.6, -4.4), (s * 3.2, -3.6, -9.0), (s * 1.6, -1.8, -11.6)], 0.4, 10, 4)
    spun(p, "Secondary", (0, -3.6, -1.8), (0, -3.6, -9.0), [(0, 1.0), (0.08, 1.8), (0.85, 1.8), (1, 1.2)], 24)
    for z in (-3.0, -7.4):
        spun(p, "Detail", (0, -3.6, z), (0, -3.6, z - 0.5), [(0, 1.9), (0.5, 2.05), (1, 1.9)], 24)
    lug(p, (-4.2, 0, ANKLE), (4.2, 0, ANKLE), 1.7)


def foot(p):
    # The bolster over the two axles and its pivot.
    spun(p, "Secondary", (0, 0, -14.6), (0, 0, -16.4), [(0, 1.8), (0.4, 2.0), (0.5, 3.0), (1, 3.2)], 28)
    p.slab("Secondary", frame((0, 0, -17.2), X, Y), box(-5.0, -2.2, 5.0, 2.2, 0.6), 1.0, 0.25)
    for s in (-1, 1):
        side = frame((s * 5.0, 0, 0), Y_ * s, Z)
        rim = [(-7.9, -18.4), (-6.6, -16.6), (-2.8, -16.6), (-1.8, -15.6), (1.8, -15.6), (2.8, -16.6), (6.6, -16.6), (7.9, -18.4)]
        rim += [(6.4, -18.6), (2.6, -18.4), (1.4, -19.8), (-1.4, -19.8), (-2.6, -18.4), (-6.4, -18.6)]
        p.slab("Primary", side, rim[::-1], 0.75, 0.22)
        for y in (-REACH, REACH):
            # The leaf spring over the axle box.
            for k in range(3):
                half = 3.0 - 0.7 * k
                pipe(
                    p,
                    "Detail",
                    [(s * 5.95, y - half, -18.3 - 0.0 * k), (s * 5.95, y, -19.0 - 0.42 * k), (s * 5.95, y + half, -18.3)],
                    0.2,
                    8,
                    5,
                )
            p.slab("Accent", side @ Matrix.Translation((s * 0, 0, 0.3)), box(y - 1.25, AXLE - 1.2, y + 1.25, AXLE + 1.2, 0.45), 0.65, 0.18)
            spun(p, "Detail", (s * 5.8, y, AXLE), (s * 6.0, y, AXLE), [(0, 0.8), (1, 0.6)], 8)
        for y in (-5.4, -2.6, 0, 2.6, 5.4):
            p.bolt(side, y, -17.4 if y else -16.8, 0.75, 0.32, "Detail")
        # A rail guard at each end, and a brake shoe between the wheels.
        for e in (-1, 1):
            pipe(p, "Secondary", [(s * 4.6, e * 7.0, -17.8), (s * 4.0, e * 7.7, -20.6), (s * 3.4, e * 7.8, -23.4)], 0.32, 8, 3)
        p.slab("Secondary", frame((s * 3.3, 0, 0), Y_ * s, Z), box(-0.55, -22.4, 0.55, -19.4, 0.3), 0.8, 0.15)
    for y in (-6.6, 6.6):
        spun(p, "Secondary", (-5.0, y, -17.4), (5.0, y, -17.4), [(0, 0.55), (1, 0.55)], 14)


def wheels(p):
    """A railway wheelset: two flanged wheels on a thick axle, built around the axle."""
    for s in (-1, 1):
        x0, x1 = s * 3.0, s * 4.8
        # The flange is the larger lip on the inner side.
        prof = [
            (0, 2.9),
            (0.02, 3.95),
            (0.16, 3.95),
            (0.26, 3.5),
            (0.9, 3.38),
            (1, 3.05),
            (1, 2.55),
            (0.72, 2.4),
            (0.72, 1.3),
            (0.9, 1.1),
            (1, 0.8),
        ]
        spun(p, "Accent", (x0, 0, 0), (x1, 0, 0), prof, 40)
        for i in range(8):
            a = TAU * i / 8
            u = Vector((0, math.cos(a), math.sin(a)))
            pipe(p, "Accent", [Vector((s * 4.45, 0, 0)) + u * 0.9, Vector((s * 4.55, 0, 0)) + u * 2.6], 0.3, 8, 1)
        spun(p, "Accent", (s * 4.4, 0, 0), (s * 5.1, 0, 0), [(0, 1.1), (0.6, 1.0), (1, 0.6)], 16)
    spun(p, "Hardware", (-3.1, 0, 0), (3.1, 0, 0), [(0, 0.95), (0.15, 0.7), (0.85, 0.7), (1, 0.95)], 16)


def build():
    b = Remake("SiegeSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.25, 0.35), Secondary=(0.6, 0.45), Accent=(0.2, 0.35), Hardware=(0.3, 0.7), Detail=(0.85, 0.28))
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    wheels(b.node("wheels1", at=(0, REACH, AXLE)))
    wheels(b.node("wheels2", at=(0, -REACH, AXLE)))
    return b
