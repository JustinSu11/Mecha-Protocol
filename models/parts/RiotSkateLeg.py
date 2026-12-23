"""Riot skate leg, "Pursuit Skate": the front end of a police motorcycle used as a leg. The thigh is the bike's fuel tank over a
finned engine, with a pursuit seat, a pannier and a chrome exhaust. The shin is the fork and the police fairing with its
headlamp, smoked windscreen and a red and blue light bar. The foot is the fork's sliders around one fat front wheel with its
fender, drilled brake disc and red caliper light.

Pieces follow a real police motorcycle: a fairing that carries the pursuit lights and windshield, saddleboxes and a telescopic
front fork (https://en.wikipedia.org/wiki/Kawasaki_police_motorcycles). The knee and the ankle turn around the drums at KNEE and
ANKLE, which src/shared/LegSkin.luau also has."""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#e9e7df", Secondary="#1f3a8a", Accent="#d8d5cc", Hardware="#18191c", Detail="#c3c9ce", Ivory="#fff3d0")
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware"))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Detail.Shin": [("shin", ("Detail", "Ivory"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware"))],
    "Detail.Foot": [("foot", ("Detail",))],
    "Accent.Wheels1": [("wheels1", None)],
}
GLOW = "#ffffff"
PLAIN = 9000

KNEE, ANKLE = 4.0, -9.0
AXLE = -18.0
V3 = Vector


def lamps(point, _facing):
    """Red on the right of the mech (+x), blue on the left. The two take turns."""
    return (1.0, 0.07, 0.05) if point.x > 0 else (0.08, 0.3, 1.0)


SHADES = {"Glow": lamps}


def drum(p, z, half, r, y=0.0):
    """A joint across the leg with a bolted chrome cap on each side."""
    lug_profile = [(0, r * 0.75), (0.08, r), (0.22, r), (0.26, r * 0.82), (0.74, r * 0.82), (0.78, r), (0.92, r), (1, r * 0.75)]
    spun(p, "Hardware", (-half, y, z), (half, y, z), lug_profile, 28)
    for s in (-1, 1):
        spun(p, "Detail", (s * (half - 0.1), y, z), (s * (half + 0.4), y, z), [(0, r * 0.66), (0.6, r * 0.66), (1, r * 0.48)], 24)
        spun(p, "Hardware", (s * (half + 0.3), y, z), (s * (half + 0.75), y, z), [(0, r * 0.28), (1, r * 0.2)], 6)
        boltring(p, (s * (half + 0.42), y, z), Y, Z, r * 0.48, 5, 0.2)


def thigh(p):
    # The hip: the bike's steering head, a flanged mount.
    spun(p, "Hardware", (0, 0, 25), (0, 0, 23.8), [(0, 4.6), (0.3, 5.1), (1, 4.8)], 32)
    spun(p, "Detail", (0, 0, 23.9), (0, 0, 22.8), [(0, 4.0), (0.5, 4.0), (1, 3.0)], 32)
    boltring(p, (0, 0, 23.75), X, (0, -1, 0), 4.45, 8, 0.32)
    drum(p, 21.2, 3.6, 2.2)

    # The fuel tank: a fat white teardrop with a blue spine, chrome filler cap and black knee grips.
    shell(p, "Primary", [(0, -3.6, 18.4), (0, 0.6, 19.0), (0, 4.6, 16.4)], [(3.4, 2.6), (5.5, 4.1), (3.8, 2.6)], (0, 0, 1), 0, 1, X)
    pipe(p, "Secondary", [(0, -3.4, 20.8), (0, -0.6, 22.3), (0, 2.4, 21.0), (0, 4.8, 18.4)], 0.95, 12, 5)
    for x in (-0.95, 0.95):
        pipe(p, "Detail", [(x, -3.3, 21.0), (x, -0.6, 22.5), (x, 2.4, 21.2), (x, 4.7, 18.7)], 0.17, 6, 5)
    spun(p, "Detail", (0, 1.4, 21.8), (0, 1.7, 23.0), [(0, 1.35), (0.5, 1.35), (0.55, 1.6), (0.85, 1.6), (1, 1.1)], 24)
    for s in (-1, 1):
        side = frame((s * 4.7, 0.2, 18.4), V3(Y) * s, Z)
        p.slab("Hardware", side, [(-2.4, -1.4), (2.2, -1.1), (2.6, 0.8), (-1.8, 1.3)][::1], 0.85, 0.3)
        for i in range(4):
            pipe(p, "Secondary", [(s * 5.65, -1.6 + i * 1.1, 17.2), (s * 5.65, -1.3 + i * 1.1, 19.0)], 0.2, 6, 1)
    # The pursuit seat behind the tank, stitched in ribs.
    pipe(p, "Hardware", [(0, -3.2, 19.4), (0, -5.4, 18.4), (0, -6.6, 19.6)], 1.7, 14, 5)
    for y in (-3.8, -4.7, -5.6):
        hoop_at = [(math.cos(TAU * i / 16) * 1.8, y, 18.75 + math.sin(TAU * i / 16) * 1.8) for i in range(17)]
        pipe(p, "Secondary", hoop_at, 0.16, 5, 1)

    # The V engine under the tank: a crankcase and two finned cylinders, each with a chrome head.
    spun(p, "Hardware", (-3.0, 0, 10.6), (3.0, 0, 10.6), [(0, 2.2), (0.1, 2.9), (0.9, 2.9), (1, 2.2)], 28)
    for s in (-1, 1):
        spun(p, "Detail", (s * 2.9, 0, 10.6), (s * 3.9, 0, 10.6), [(0, 2.5), (0.5, 2.4), (0.6, 1.7), (1, 1.4)], 28)
        boltring(p, (s * 3.5, 0, 10.6), Y, Z, 2.05, 7, 0.22)
    for lean in (-1, 1):
        a, b = V3((0, lean * 1.0, 11.6)), V3((0, lean * 3.9, 16.4))
        spun(p, "Secondary", a, b, [(0, 1.6), (1, 1.6)], 20)
        for i in range(6):
            t = 0.14 + i * 0.13
            c, d = a.lerp(b, t), (b - a).normalized()
            spun(p, "Detail" if i % 2 else "Hardware", c - d * 0.22, c + d * 0.22, [(0, 2.35), (0.5, 2.6), (1, 2.35)], 24)
        spun(p, "Detail", b, b + (b - a).normalized() * 1.1, [(0, 2.0), (0.5, 2.1), (1, 1.2)], 20)
    # The frame tubes that hold it all, from the hip to the knee.
    for s in (-1, 1):
        pipe(p, "Secondary", [(s * 3.0, 1.4, 21.0), (s * 3.9, 3.4, 15.4), (s * 4.3, 2.0, 8.0), (s * 4.5, 0, KNEE)], 0.62, 12, 6)
        pipe(p, "Secondary", [(s * 3.0, -1.6, 21.0), (s * 3.8, -3.0, 15.0), (s * 4.3, -2.0, 8.2), (s * 4.5, 0, KNEE)], 0.55, 10, 6)
        spun(p, "Detail", (s * 4.2, 0, KNEE), (s * 5.2, 0, KNEE), [(0, 1.5), (0.7, 1.4), (1, 1.0)], 20)
    # White side cowls over the front of the engine, with a blue chevron, cooling slots and bolts.
    for s in (-1, 1):
        side = frame((s * 3.9, 0, 0), V3(Y) * s, Z)
        cowl = [(s * y, z) for y, z in ((1.6, 9.6), (4.6, 10.8), (6.4, 15.6), (5.2, 17.6), (0.8, 16.4))][::s]
        p.slab("Primary", side, cowl, 1.5, 0.45)
        pipe(p, "Secondary", [(s * 5.45, 1.6, 15.2), (s * 5.45, 4.9, 15.0), (s * 5.45, 3.4, 11.2)], 0.55, 8, 1)
        for i in range(3):
            pipe(p, "Hardware", [(s * 5.4, 1.8 + 0.2 * i, 13.8 - i * 0.9), (s * 5.4, 3.4 + 0.1 * i, 13.8 - i * 0.9)], 0.24, 6, 1)
        for y, z in ((2.1, 10.6), (5.3, 15.9), (1.5, 15.8)):
            p.bolt(side, s * y, z, 1.5, 0.34, "Detail")
    # The chrome exhaust sweeps from the front cylinder down and back to a fat muffler, on both sides.
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 1.7, 3.6, 14.6), (s * 3.2, 5.6, 11.2), (s * 4.5, 2.4, 7.8), (s * 4.45, -2.6, 8.4)], 0.6, 12, 6)
        a, b = V3((s * 4.45, -2.6, 8.4)), V3((s * 4.45, -6.8, 10.8))
        spun(p, "Detail", a, b, [(0, 0.6), (0.14, 1.15), (0.88, 1.3), (1, 1.05)], 22)
        for t in (0.3, 0.68):
            d = (b - a).normalized()
            spun(p, "Hardware", a.lerp(b, t) - d * 0.3, a.lerp(b, t) + d * 0.3, [(0, 1.38), (0.5, 1.48), (1, 1.38)], 22)
        spun(p, "Hardware", b, b + (b - a).normalized() * 0.4, [(0, 0.85), (1, 0.8)], 16)
    # The white panniers at the back, with a blue lid, chrome guard rail and latches.
    for s in (-1, 1):
        side = frame((s * 3.0, 0, 0), V3(Y) * s, Z)
        out = [(s * y, z) for y, z in ((-7.6, 12.2), (-4.0, 11.6), (-3.2, 15.8), (-4.4, 17.0), (-7.4, 16.8))][::s]
        p.slab("Primary", side, out, 2.5, 0.55)
        p.slab(
            "Secondary",
            side @ Matrix.Translation((0, 0, 2.35)),
            [(s * y, z) for y, z in ((-7.3, 15.0), (-3.7, 14.8), (-3.6, 15.7), (-4.6, 16.6), (-7.2, 16.4))][::s],
            0.4,
            0.12,
        )
        pipe(p, "Detail", [(s * 5.0, -3.6, 11.4), (s * 5.6, -5.4, 11.2), (s * 5.45, -7.5, 12.4), (s * 4.4, -7.6, 15.2)], 0.3, 8, 4)
        for y in (-6.4, -4.8):
            p.slab("Detail", frame((s * 5.55, y, 14.6), V3(Y) * s, Z), box(-0.35, -0.6, 0.35, 0.6, 0.15), 0.35, 0.1)
    spun(p, "Secondary", (0, 0, 9.2), (0, 0, 5.8), [(0, 1.9), (0.3, 1.4), (1, 1.4)], 16)
    drum(p, KNEE, 3.9, 2.3)


def shin(p):
    # Two chrome fork tubes from the knee to the ankle, with triple clamps.
    for s in (-1, 1):
        spun(p, "Detail", (s * 2.7, 0, KNEE - 0.4), (s * 2.7, 0, ANKLE), [(0, 1.05), (1, 1.05)], 20)
        spun(p, "Hardware", (s * 2.7, 0, KNEE - 0.2), (s * 2.7, 0, -1.6), [(0, 1.3), (0.15, 1.5), (0.85, 1.5), (1, 1.3)], 20)
    for z in (0.8, -6.4):
        p.slab("Hardware", frame((0, 0, z - 0.6), X, Y), box(-4.2, -1.6, 4.2, 1.6, 0.9), 1.2, 0.35)
        for x in (-2.7, 2.7):
            p.bolt(frame((x, 0, z + 0.6), X, Y), 0, 0, 0, 0.55, "Detail")
    spun(p, "Secondary", (0, 0, 2.4), (0, 0, -8.0), [(0, 1.2), (0.5, 1.5), (1, 1.1)], 16)
    # The police fairing: a white nose with a blue belly, wider at the top.
    nose = []
    for z, half, back, front in (
        (-7.4, 2.0, 2.2, 3.6),
        (-5.6, 3.4, 2.0, 5.2),
        (-2.4, 5.2, 1.6, 6.2),
        (0.6, 5.5, 1.6, 6.0),
        (2.0, 4.4, 1.8, 5.0),
    ):
        nose.append(
            [
                (-half, back, z),
                (half, back, z),
                (half * 0.96, back + 1.3, z),
                (half * 0.55, front, z),
                (-half * 0.55, front, z),
                (-half * 0.96, back + 1.3, z),
            ]
        )
    p.loft("Primary", FLAT, nose)
    for s in (-1, 1):
        # A blue flash down each flank with a chrome edge, air vents and a mirror on its stalk.
        side = [(s * 5.05, 2.0, 0.4), (s * 4.4, 3.9, -2.6), (s * 3.3, 4.3, -5.6)]
        pipe(p, "Secondary", side, 0.85, 10, 5)
        pipe(p, "Detail", [V3(q) + V3((s * 0.25, 0.35, 0.85)) for q in side], 0.2, 6, 5)
        for i in range(3):
            pipe(p, "Hardware", [(s * 4.6, 2.4 + 0.25 * i, -3.6 - i * 0.8), (s * 3.4, 4.6 - 0.2 * i, -3.9 - i * 0.8)], 0.24, 6, 1)
        pipe(p, "Hardware", [(s * 4.6, 2.4, 1.2), (s * 5.3, 2.8, 2.4), (s * 5.45, 2.9, 3.0)], 0.28, 8, 3)
        spun(p, "Primary", (s * 5.3, 2.2, 3.2), (s * 5.3, 3.8, 3.2), [(0, 0.35), (0.4, 0.7), (1, 0.65)], 18)
    # The round headlamp in a chrome bezel.
    spun(p, "Detail", (0, 5.4, -2.9), (0, 6.7, -2.9), [(0, 2.3), (0.7, 2.45), (1, 2.1)], 32)
    spun(p, "Hardware", (0, 6.6, -2.9), (0, 6.85, -2.9), [(0, 1.95), (1, 1.85)], 32)
    spun(p, "Ivory", (0, 6.75, -2.9), (0, 7.45, -2.9), [(0, 1.6), (0.5, 1.35), (0.85, 0.8), (1, 0.15)], 28)
    pipe(p, "Primary", [(math.cos(a) * 2.5, 6.5, -2.9 + math.sin(a) * 2.5) for a in [0.25 + 2.64 * i / 10 for i in range(11)]], 0.45, 8, 1)
    # The smoked windscreen with a chrome frame, raked back.
    screen = face((0, 4.0, 4.9), X, (0, -0.42, 1), (0, 1, 0.42))
    outline = [(-3.5, -1.6), (3.5, -1.6), (3.0, 1.2), (1.5, 2.6), (-1.5, 2.6), (-3.0, 1.2)]
    p.slab("Secondary", screen, outline, 0.4, 0.12)
    rim = [screen @ V3((x, y, 0.35)) for x, y in outline + outline[:1]]
    pipe(p, "Detail", rim, 0.24, 6, 1)
    pipe(p, "Detail", [screen @ V3((-1.8, -1.1, 0.5)), screen @ V3((0.4, 1.8, 0.5))], 0.11, 5, 1)
    # The light bar over the headlamp: a chrome base, two red and two blue lenses in ribbed housings, a siren in the middle.
    p.slab("Hardware", frame((0, 4.6, 1.5), X, Y), box(-5.9, -1.3, 5.9, 1.3, 0.6), 0.8, 0.22)
    for s in (-1, 1):
        spun(p, "Glow", (s * 1.2, 5.0, 3.1), (s * 5.4, 5.0, 3.1), [(0, 0.8), (0.08, 1.05), (0.9, 1.05), (1, 0.55)], 20)
        for x in (2.5, 4.0):
            spun(p, "Hardware", (s * (x - 0.13), 5.0, 3.1), (s * (x + 0.13), 5.0, 3.1), [(0, 1.0), (0.5, 1.17), (1, 1.0)], 20)
        spun(p, "Detail", (s * 5.35, 5.0, 3.1), (s * 6.0, 5.0, 3.1), [(0, 1.15), (0.6, 1.1), (1, 0.6)], 20)
    spun(p, "Detail", (0, 4.6, 3.1), (0, 6.3, 3.1), [(0, 0.9), (0.6, 1.0), (1, 1.3)], 20)
    spun(p, "Hardware", (0, 6.15, 3.1), (0, 6.4, 3.1), [(0, 1.1), (1, 0.4)], 20)
    # Behind: a radio box with a whip antenna, and the brake hoses down to the ankle.
    p.slab("Secondary", frame((0, -1.4, -3.0), X, Z), box(-2.2, -2.0, 2.2, 2.2, 0.5), 1.6, 0.35)
    for z in (-3.9, -3.0, -2.1):
        pipe(p, "Detail", [(-1.4, -3.1, z), (1.4, -3.1, z)], 0.2, 6, 1)
    pipe(p, "Hardware", [(1.6, -2.4, -1.0), (2.0, -3.4, 2.2), (2.2, -4.6, 6.0)], 0.17, 6, 3)
    for s in (-1, 1):
        braid(p, [(s * 1.4, -1.4, 0.0), (s * 1.6, -3.0, -3.8), (s * 1.3, -2.2, -7.6)], 0.3, "Hardware", "Hardware")
    drum(p, ANKLE, 2.4, 1.75)


def foot(p):
    # The fork's sliders reach from the ankle down to the axle, outside the drum and the tyre.
    for s in (-1, 1):
        a, b = V3((s * 4.3, 0, ANKLE + 0.9)), V3((s * 4.3, 0.4, AXLE))
        spun(p, "Secondary", a, b, [(0, 0.9), (0.08, 1.35), (0.45, 1.25), (1, 1.05)], 20)
        for t in (0.12, 0.2, 0.28):
            spun(p, "Hardware", a.lerp(b, t - 0.028), a.lerp(b, t + 0.028), [(0, 1.3), (0.5, 1.55), (1, 1.3)], 20)
        spun(p, "Hardware", (s * 3.6, 0.4, AXLE), (s * 5.2, 0.4, AXLE), [(0, 1.5), (0.7, 1.5), (1, 1.1)], 20)
        spun(p, "Detail", (s * 5.0, 0.4, AXLE), (s * 5.8, 0.4, AXLE), [(0, 0.85), (0.6, 0.85), (1, 0.5)], 6)
        # A chrome crash bar in a loop out front, with a foot peg at the back.
        pipe(
            p,
            "Detail",
            [(s * 4.6, 0.8, ANKLE - 0.6), (s * 5.4, 4.6, ANKLE - 2.6), (s * 5.5, 5.4, -15.2), (s * 4.7, 1.2, -16.0)],
            0.42,
            10,
            6,
        )
        pipe(p, "Hardware", [(s * 4.4, -0.6, -15.0), (s * 5.2, -3.4, -16.4), (s * 5.8, -3.6, -16.4)], 0.45, 8, 2)
        spun(p, "Detail", (s * 4.9, -3.6, -16.4), (s * 5.8, -3.6, -16.4), [(0, 0.7), (0.8, 0.7), (1, 0.5)], 12)
    p.slab("Hardware", frame((0, 0, ANKLE - 1.5), X, Y), box(-4.6, -1.4, 4.6, 1.4, 0.7), 0.9, 0.25)

    # The fender: a thick white arc over the tyre, with a blue ridge and chrome lips.
    def arcline(r, x, a0, a1, n=14):
        return [(x, math.sin(a0 + (a1 - a0) * i / n) * r, AXLE + math.cos(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]

    rings = []
    for i in range(17):
        a = -1.75 + 2.9 * i / 16
        rings.append(
            [
                (x, math.sin(a) * r, AXLE + math.cos(a) * r)
                for x, r in ((-3.4, 7.05), (-2.6, 7.65), (0, 7.9), (2.6, 7.65), (3.4, 7.05), (2.4, 7.25), (-2.4, 7.25))
            ]
        )
    p.loft("Primary", FLAT, rings)
    pipe(p, "Secondary", arcline(7.85, 0, -1.7, 1.1), 0.45, 8, 1)
    for x in (-3.35, 3.35):
        pipe(p, "Detail", arcline(7.1, x, -1.75, 1.15), 0.22, 6, 1)
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 3.3, -5.6, AXLE + 4.0), (s * 4.0, -2.5, AXLE + 1.4), (s * 4.3, 0.2, AXLE + 0.4)], 0.22, 6, 1)
    # The brake caliper on the right slider.
    p.slab("Secondary", frame((3.55, -2.6, AXLE + 2.2), Y, Z), box(-1.3, -1.5, 1.3, 1.5, 0.5), 1.1, 0.3)
    for z in (-0.7, 0.7):
        p.bolt(frame((4.65, -2.6, AXLE + 2.2 + z), Y, Z), 0, 0, 0, 0.36, "Detail")


def wheel(p):
    """The fat front wheel, built around its axle: tyre with tread blocks, a chrome rim, five spokes and drilled brake discs."""
    tyre = [
        (0, 5.0),
        (0, 5.9),
        (0.1, 6.4),
        (0.3, 6.65),
        (0.44, 6.7),
        (0.47, 6.45),
        (0.53, 6.45),
        (0.56, 6.7),
        (0.7, 6.65),
        (0.9, 6.4),
        (1, 5.9),
        (1, 5.0),
        (0.8, 4.7),
        (0.2, 4.7),
        (0, 5.0),
    ]
    spun(p, "Hardware", (-3.0, 0, 0), (3.0, 0, 0), tyre, 48)
    for i in range(20):
        a = TAU * i / 20
        for s in (-1, 1):
            pipe(
                p,
                "Hardware",
                [(s * 0.5, math.sin(a) * 6.65, math.cos(a) * 6.65), (s * 2.2, math.sin(a + 0.2) * 6.5, math.cos(a + 0.2) * 6.5)],
                0.3,
                5,
                1,
            )
    for s in (-1, 1):
        ring_ = [(0, 4.2), (0, 5.15), (0.5, 5.3), (1, 4.9), (1, 4.2), (0, 4.2)]
        spun(p, "Detail", (s * 2.5, 0, 0), (s * 3.15, 0, 0), ring_, 40)
        for i in range(5):
            a = TAU * i / 5 + (0.3 if s > 0 else 0)
            d = V3((0, math.sin(a), math.cos(a)))
            pipe(p, "Detail", [V3((s * 2.9, 0, 0)) + d * 1.2, V3((s * 2.75, 0, 0)) + d * 4.6], 0.55, 8, 1)
        # The brake disc: a flat ring with drill holes, held by the hub.
        disc = [(0, 2.3), (0, 3.7), (1, 3.7), (1, 2.3), (0, 2.3)]
        spun(p, "Accent", (s * 3.1, 0, 0), (s * 3.4, 0, 0), disc, 36)
        for i in range(12):
            a = TAU * i / 12
            c = V3((s * 3.35, math.sin(a) * 3.0, math.cos(a) * 3.0))
            spun(p, "Hardware", c, c + V3((s * 0.12, 0, 0)), [(0, 0.3), (1, 0.26)], 10)
        spun(p, "Hardware", (s * 2.6, 0, 0), (s * 3.55, 0, 0), [(0, 1.9), (0.6, 1.8), (1, 1.2)], 24)
        boltring(p, (s * 3.56, 0, 0), Y, Z, 0.9, 5, 0.24)
    spun(p, "Detail", (-3.6, 0, 0), (3.6, 0, 0), [(0, 0.6), (1, 0.6)], 14)


def build():
    b = Remake("RiotSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.1, 0.42), Secondary=(0.4, 0.35), Accent=(0.8, 0.35), Hardware=(0.25, 0.65), Detail=(0.8, 0.4))
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    wheel(b.node("wheels1", at=(0, 0.4, AXLE)))
    return b
