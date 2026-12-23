"""Street reverse-joint leg, "Curb Hopper". A lowrider that walks: a candy purple fender with gold pinstripes over the thigh, a
whitewall wire wheel on each side of the knee, two chrome hydraulic rams as the shin with neon tubes beside them, and a chrome
bumper foot. The hydraulic pumps and their battery ride behind the thigh.

The pieces are those of a lowrider's hydraulic kit: a pump made of a motor, a gear block and a chrome tank, cylinders with their
rams, braided hoses and batteries (https://en.wikipedia.org/wiki/Lowrider, https://en.wikipedia.org/wiki/Hydraulic_cylinder),
and wire wheels with whitewalls and a knock-off (https://en.wikipedia.org/wiki/Wire_wheel). The joints are those of
src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(Primary="#8a1cb8", Secondary="#ece7da", Accent="#e8b23a", Hardware="#1f1c24", Detail="#cfd6de", Glow="#27d9ff")
GLOW = "#27d9ff"
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Hardware.Shin": [("shin", ("Hardware",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Glow.Shin": [("shin", ("Glow",))],
    # The two rams with their gold stop nuts: the scene slides them in and out.
    "Accent.Shin": [("ram", None), ("shin", ("Accent",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Hardware.Foot": [("foot", ("Hardware",))],
    "Detail.Foot": [("foot", ("Detail",))],
}
PLAIN = 9000

X_, Y_, Z_ = Vector(X), Vector(Y), Vector(Z)
# The joints: y is forward, so a knee that bends backward is at -y.
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
THIGH, SHIN = KNEE - HIP, ANKLE - KNEE
# Square to each leg piece, toward the front of the mech.
THIGH_FRONT = Vector((0, -THIGH.z, THIGH.y)).normalized()
SHIN_FRONT = Vector((0, -SHIN.z, SHIN.y)).normalized()


def candy(point, _facing):
    """Candy paint: deep in places, with a soft shine that runs along it."""
    wave = noise.noise(Vector((point.x * 0.3, point.y * 0.22 + point.z * 0.1, point.z * 0.18)))
    return min(1.0, max(0.55, 0.84 + 0.5 * wave))


def tube_light(point):
    """Neon: white-blue in bands, deeper between them."""
    way = 0.72 + 0.28 * math.sin(point.z * 1.3)
    return ([[int(c[i : i + 2], 16) / 255 for i in (1, 3, 5)] for c in ("#063a66", "#0f86d8", "#27d9ff", "#b8f6ff")], way)


SHADES = {"Primary": candy, "Glow": lit(GLOW, tube_light)}


def on_thigh(t, ahead=0.0, out=0.0):
    return HIP + THIGH * t + THIGH_FRONT * ahead + X_ * out


def on_shin(t, ahead=0.0, out=0.0):
    return KNEE + SHIN * t + SHIN_FRONT * ahead + X_ * out


def drum(p, at, r, half, caps=True):
    """A dark drum across the leg, with a chrome cap, a gold spinner and six bolts on each side."""
    a, b = at - X_ * half, at + X_ * half
    spun(
        p, "Hardware", a, b, [(0, r * 0.75), (0.06, r), (0.22, r), (0.26, r * 0.82), (0.74, r * 0.82), (0.78, r), (0.94, r), (1, r * 0.75)]
    )
    if not caps:
        return
    for end, s in ((a, -1), (b, 1)):
        spun(p, "Detail", end - X_ * s * 0.1, end + X_ * s * 0.4, [(0, r * 0.7), (0.6, r * 0.66), (1, r * 0.4)])
        spun(p, "Accent", end + X_ * s * 0.35, end + X_ * s * 0.8, [(0, r * 0.3), (0.8, r * 0.3), (1, r * 0.15)], 6)
        for i in range(6):
            t = TAU * i / 6 + 0.3
            c = end + Vector((s * 0.05, math.cos(t) * r * 0.83, math.sin(t) * r * 0.83))
            spun(p, "Detail", c, c + X_ * s * 0.3, [(0, r * 0.09), (1, r * 0.07)], 6)


def flank(p, ch, s, x, outline, thick, chamfer=0.2):
    """A plate on one side, from a list of (y, z)."""
    pts = [(s * y, z) for y, z in outline][::s]
    p.slab(ch, frame((s * x, 0, 0), Y_ * s, Z_), pts, thick, chamfer)


def thigh(p):
    # The mount and the hip.
    p.slab("Hardware", frame((0, 0, 23.8), X, Y), box(-4.8, -4.4, 4.8, 4.4, 1.2), 1.2, 0.3)
    p.slab("Detail", frame((0, 0, 23.4), X, Y), box(-4.1, -3.7, 4.1, 3.7, 1.0), 0.45, 0.12)
    for x in (-3.4, 3.4):
        for y in (-3.0, 3.0):
            spun(p, "Accent", (x, y, 23.5), (x, y, 22.8), [(0, 0.55), (0.6, 0.55), (1, 0.3)], 6)
    drum(p, HIP, 2.6, 4.3)
    # A chrome frame of two tubes on each side, down to the knee.
    for s in (-1, 1):
        for ahead in (-1.7, 1.2):
            pipe(
                p,
                "Detail",
                [
                    on_thigh(0, ahead * 0.4, s * 3.4),
                    on_thigh(0.3, ahead, s * 3.5),
                    on_thigh(0.85, ahead * 0.7, s * 2.9),
                    on_thigh(1, 0, s * 2.9),
                ],
                0.55,
                10,
                4,
            )
    # The dark core between them.
    shell(p, "Hardware", [on_thigh(0.08), on_thigh(0.5), on_thigh(0.93)], [(2.2, 1.4), (2.8, 2.2), (1.8, 1.2)], THIGH_FRONT, 0, 1, X)
    # The fender: a swelling candy shell over the front, with a chrome lip and a hood ornament ridge.
    path = [on_thigh(0.06, 1.6), on_thigh(0.3, 3.3), on_thigh(0.6, 3.4), on_thigh(0.86, 1.8)]
    shell(p, "Primary", path, [(2.4, 0.9), (4.9, 2.4), (4.6, 2.2), (2.6, 0.9)], THIGH_FRONT, 0, 1, X)
    pipe(
        p,
        "Detail",
        [on_thigh(0.12, 3.2), on_thigh(0.3, 5.75), on_thigh(0.55, 5.9), on_thigh(0.8, 4.2)],
        lambda t: 0.16 + 0.42 * math.sin(math.pi * t),
        10,
        6,
    )
    for s in (-1, 1):
        pipe(
            p,
            "Detail",
            [on_thigh(0.06, 1.6, s * 2.4), on_thigh(0.3, 3.2, s * 4.9), on_thigh(0.6, 3.3, s * 4.6), on_thigh(0.86, 1.8, s * 2.6)],
            0.3,
            8,
            6,
        )
        pipe(
            p,
            "Accent",
            [on_thigh(0.14, 4.6, s * 2.0), on_thigh(0.32, 5.25, s * 2.9), on_thigh(0.55, 5.2, s * 2.9), on_thigh(0.78, 3.9, s * 1.7)],
            0.24,
            6,
            6,
        )
        # The side skirt of the fender, painted, with two gold pinstripes that curl.
        skirt = [
            (on_thigh(t, a).y, on_thigh(t, a).z)
            for t, a in ((0.1, -0.8), (0.16, 2.2), (0.5, 3.4), (0.84, 1.8), (0.9, -0.2), (0.55, -1.4), (0.3, -0.4))
        ]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(skirt, skirt[1:] + skirt[:1]))
        flank(p, "Primary", s, 4.0, skirt if area > 0 else skirt[::-1], 0.8, 0.28)
        for a0, lift, r in ((0.9, 1.9, 0.22), (0.2, 0.7, 0.16)):
            line = [
                on_thigh(t, lift * k + a0 * 0.5, s * 4.85)
                for t, k in ((0.2, 0.3), (0.35, 1.0), (0.55, 0.7), (0.7, 1.0), (0.82, 0.4), (0.74, 0.0), (0.68, 0.3))
            ]
            pipe(p, "Accent", line, r, 6, 5)
        p.bolt(frame(on_thigh(0.45, -0.3, s * 4.8), Y_ * s, Z_), 0, 0, 0, 0.6, "Detail")
    # Two pumps behind the thigh: a motor, a gear block and a chrome tank each, standing on a rack.
    for s in (-1, 1):
        a, b = on_thigh(0.16, -3.9, s * 2.0), on_thigh(0.68, -3.9, s * 2.0)
        spun(p, "Detail", a, a.lerp(b, 0.42), [(0, 0.5), (0.08, 1.45), (0.2, 1.65), (0.92, 1.65), (1, 1.4)], 24)
        spun(p, "Accent", a.lerp(b, 0.3), a.lerp(b, 0.38), [(0, 1.7), (0.2, 1.85), (0.8, 1.85), (1, 1.7)], 24)
        spun(p, "Hardware", a.lerp(b, 0.42), a.lerp(b, 0.56), [(0, 1.5), (0.2, 1.7), (0.8, 1.7), (1, 1.5)], 8)
        spun(p, "Detail", a.lerp(b, 0.56), b, [(0, 1.1), (0.08, 1.35), (0.85, 1.35), (0.96, 1.0), (1, 0.4)], 22)
        for k in (0.64, 0.74, 0.84):
            spun(p, "Hardware", a.lerp(b, k), a.lerp(b, k + 0.04), [(0, 1.38), (0.5, 1.55), (1, 1.38)], 20)
        braid(
            p,
            [
                a.lerp(b, 0.5) - THIGH_FRONT * 1.5,
                on_thigh(0.62, -4.4, s * 2.8),
                on_thigh(0.93, -2.6, s * 3.1),
                on_shin(0.1, -2.0, s * 2.6) + Vector((0, 0, 0.6)),
            ],
            0.34,
            "Accent",
            "Hardware",
        )
    for t in (0.22, 0.6):
        pipe(p, "Hardware", [on_thigh(t, -2.4, -3.3), on_thigh(t, -5.1, -2.6), on_thigh(t, -5.1, 2.6), on_thigh(t, -2.4, 3.3)], 0.42, 8, 1)
    # Battery cables, one each side.
    for s, ch in ((1, "Accent"), (-1, "Hardware")):
        pipe(p, ch, [on_thigh(0.14, -3.6, s * 2.0), on_thigh(0.02, -3.4, s * 3.0), on_thigh(0.06, -0.6, s * 3.9)], 0.3, 8, 5)


def wire_wheel(p, s):
    """A small whitewall wire wheel with a three-eared knock-off, on one side of the knee."""
    c = KNEE + X_ * s * 4.6
    f = frame(c, Y_ * s, Z_)
    # Everything of it that lies across the leg is drawn big and then made this much smaller, to stay inside the block.
    k = 0.62

    def small(profile):
        return [(t, r * k) for t, r in profile]

    tube_ = small([(0, 2.9), (0, 3.45), (0.2, 3.8), (0.75, 3.8), (1, 3.45), (1, 2.9), (0.8, 2.75), (0.2, 2.75), (0, 2.9)])
    spun(p, "Hardware", c - X_ * s * 0.55, c + X_ * s * 0.6, tube_, 40)
    wall = small([(0, 2.95), (0, 3.4), (1, 3.3), (1, 3.0), (0, 2.95)])
    spun(p, "Secondary", c + X_ * s * 0.55, c + X_ * s * 0.75, wall, 40)
    rim = small([(0, 2.45), (0, 2.9), (0.6, 2.95), (1, 2.75), (1, 2.5), (0.5, 2.4), (0, 2.45)])
    spun(p, "Detail", c - X_ * s * 0.1, c + X_ * s * 0.85, rim, 40)
    spun(p, "Hardware", c - X_ * s * 0.5, c - X_ * s * 0.1, small([(0, 2.8), (1, 2.6)]), 32)
    for i in range(16):
        a, b = TAU * i / 16, TAU * (i + (2.2 if i % 2 else -2.2)) / 16
        pipe(
            p,
            "Detail",
            [
                f @ Vector((math.cos(a) * 0.8 * k, math.sin(a) * 0.8 * k, 0.75 if i % 2 else 0.35)),
                f @ Vector((math.cos(b) * 2.6 * k, math.sin(b) * 2.6 * k, 0.45)),
            ],
            0.14,
            5,
            1,
        )
    spun(p, "Detail", c + X_ * s * 0.2, c + X_ * s * 1.05, small([(0, 1.05), (0.7, 0.95), (1, 0.6)]), 24)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        pipe(
            p,
            "Accent",
            [f @ Vector((0, 0, 1.05)), f @ Vector((math.cos(a) * 1.55 * k, math.sin(a) * 1.55 * k, 1.0))],
            lambda t: 0.34 - 0.14 * t,
            8,
            1,
        )
    spun(p, "Accent", c + X_ * s * 0.95, c + X_ * s * 1.35, [(0, 0.55), (0.6, 0.5), (1, 0.2)], 18)


def shin(p, ram):
    way = SHIN.normalized()
    drum(p, KNEE, 2.2, 4.6, caps=False)
    for s in (-1, 1):
        wire_wheel(p, s)
    # The upper yoke that both cylinders hang from.
    shell(p, "Primary", [on_shin(0.05), on_shin(0.14), on_shin(0.21)], [(3.4, 2.0), (4.2, 2.6), (3.9, 2.0)], SHIN_FRONT, 0, 1, X)
    pipe(p, "Accent", [on_shin(0.2, 1.7, -3.9), on_shin(0.2, 2.45, 0), on_shin(0.2, 1.7, 3.9)], 0.26, 8, 4)
    for s in (-1, 1):
        x = X_ * s * 2.25
        # The barrel with its gland, ports and two clamps.
        spun(
            p,
            "Detail",
            on_shin(0.19) + x,
            on_shin(0.56) + x,
            [(0, 1.3), (0.06, 1.65), (0.9, 1.65), (0.93, 1.95), (0.99, 1.95), (1, 1.6)],
            28,
        )
        for t in (0.27, 0.47):
            spun(p, "Hardware", on_shin(t) + x, on_shin(t + 0.035) + x, [(0, 1.72), (0.3, 1.92), (0.7, 1.92), (1, 1.72)], 24)
        fitting(p, on_shin(0.5, 1.4, s * 2.6), SHIN_FRONT, 0.34, "Accent", "Hardware")
        braid(
            p,
            [on_shin(0.52, 2.4, s * 2.6), on_shin(0.42, 3.2, s * 3.6), on_shin(0.24, 2.8, s * 3.4), on_shin(0.1, 1.6, s * 2.4)],
            0.28,
            "Accent",
            "Hardware",
        )
        # The ram and its stop nut. Both of its ends stay hidden while it slides.
        spun(ram, "Detail", on_shin(0.47) + x, on_shin(0.93) + x, [(0, 0.95), (1, 0.95)], 22)
        spun(ram, "Accent", on_shin(0.655) + x, on_shin(0.735) + x, [(0, 1.25), (0.2, 1.6), (0.8, 1.6), (1, 1.25)], 6)
        spun(ram, "Accent", on_shin(0.605) + x, on_shin(0.625) + x, [(0, 1.0), (0.5, 1.2), (1, 1.0)], 18)
        # The socket that takes the ram.
        spun(p, "Hardware", on_shin(0.82) + x, on_shin(0.9) + x, [(0, 1.15), (0.15, 1.6), (1, 1.6)], 24)
        # A neon tube on each side, held in chrome ends.
        a, b = on_shin(0.22, -0.3, s * 4.55), on_shin(0.82, -0.3, s * 4.0)
        pipe(p, "Glow", [a, b], 0.5, 12, 1)
        for end, k in ((a, -1), (b, 1)):
            spun(p, "Detail", end - way * k * 0.3, end + way * k * 0.9, [(0, 0.66), (0.7, 0.72), (1, 0.4)], 14)
            pipe(p, "Hardware", [end + way * k * 0.3, end - X_ * s * 2.0], 0.34, 8, 1)
    # The third tube, under the shin.
    a, b = on_shin(0.24, -2.6), on_shin(0.82, -2.4)
    pipe(p, "Glow", [a, b], 0.62, 12, 1)
    for end, k, t in ((a, -1, 0.2), (b, 1, 0.87)):
        spun(p, "Detail", end - way * k * 0.3, end + way * k * 1.0, [(0, 0.8), (0.7, 0.88), (1, 0.5)], 14)
        pipe(p, "Hardware", [end + way * k * 0.4, on_shin(t, -0.5)], 0.45, 8, 1)
    # The lower yoke in candy paint, down to the ankle.
    shell(p, "Primary", [on_shin(0.86), on_shin(0.93), on_shin(1.0)], [(3.9, 1.9), (3.8, 2.2), (2.4, 1.4)], SHIN_FRONT, 0, 1, X)
    pipe(p, "Accent", [on_shin(0.88, 1.6, -3.6), on_shin(0.88, 2.1, 0), on_shin(0.88, 1.6, 3.6)], 0.26, 8, 4)
    for s in (-1, 1):
        p.bolt(frame(on_shin(0.93, 0, s * 3.75), Y_ * s, Z_), 0, 0, 0, 0.55, "Detail")
    drum(p, ANKLE, 1.9, 3.0, caps=False)


def oval(rx, ry, z, y=0.8, n=40):
    """A rounded rectangle, as the plan of a lowrider."""
    out = []
    for i in range(n):
        c, s = math.cos(TAU * i / n), math.sin(TAU * i / n)
        out.append((math.copysign(abs(c) ** 0.5, c) * rx, y + math.copysign(abs(s) ** 0.6, s) * ry, z))
    return out


def foot(p):
    # The ankle: two chrome cheeks with a gold cap, standing in the shoe.
    for s in (-1, 1):
        cheek = [(1.4, -15.6), (2.8, -14.8), (5.4, -15.0), (6.8, -17.0), (7.6, -21.0), (0.0, -21.0), (1.0, -18.4)]
        flank(p, "Detail", s, 3.05, cheek, 0.8, 0.22)
        spun(p, "Hardware", (s * 3.8, ANKLE.y, ANKLE.z), (s * 4.3, ANKLE.y, ANKLE.z), [(0, 1.6), (0.7, 1.6), (1, 1.3)], 20)
        spun(p, "Detail", (s * 4.25, ANKLE.y, ANKLE.z), (s * 4.8, ANKLE.y, ANKLE.z), [(0, 1.0), (0.6, 0.85), (1, 0.4)], 20)
        # A short coil ram from the heel to the ankle.
        spring(p, (s * 3.6, -3.6, -21.3), (s * 3.6, 2.4, -17.0), 0.8, 6, 0.27, "Detail", "Hardware")
    # The candy shoe: low and wide, with a raised hood ridge.
    p.loft(
        "Primary", FLAT, [oval(rx, ry, z) for z, rx, ry in ((-23.3, 5.3, 7.9), (-22.0, 5.45, 8.1), (-21.1, 4.9, 7.4), (-20.4, 3.6, 5.6))]
    )
    p.loft("Primary", FLAT, [oval(1.6, 4.0, -20.6, 3.2), oval(1.2, 3.3, -19.8, 3.4), oval(0.5, 2.4, -19.5, 3.6)])
    pipe(p, "Detail", [(0, 0.6, -19.9), (0, 3.6, -19.25), (0, 6.4, -20.3), (0, 8.1, -21.4)], 0.28, 8, 5)
    for s in (-1, 1):  # pinstripes along both flanks
        pipe(p, "Detail", [(s * 4.5, -5.8, -20.9), (s * 5.05, -1.0, -21.15), (s * 5.05, 4.0, -21.15), (s * 4.0, 7.4, -21.0)], 0.2, 6, 4)
    # The chrome trim, the rubber sole and both bumpers with their overriders.
    p.loft("Detail", FLAT, [oval(rx, ry, z) for z, rx, ry in ((-23.85, 5.5, 8.15), (-23.55, 5.85, 8.5), (-23.25, 5.5, 8.15))])
    p.loft("Hardware", FLAT, [oval(rx, ry, z) for z, rx, ry in ((-25, 5.1, 7.7), (-24.6, 5.5, 8.15), (-23.8, 5.3, 7.95))])
    for way, y in ((1, 9.0), (-1, -7.4)):
        pipe(
            p,
            "Detail",
            [(-5.15, y - way * 1.5, -22.7), (-3.9, y, -22.7), (0, y + way * 0.25, -22.7), (3.9, y, -22.7), (5.15, y - way * 1.5, -22.7)],
            0.8,
            14,
            4,
        )
        for x in (-2.4, 2.4):
            spun(
                p,
                "Detail",
                (x, y + way * 0.15, -24.3),
                (x, y + way * 0.15, -20.9),
                [(0, 0.35), (0.15, 0.75), (0.75, 0.75), (0.92, 0.6), (1, 0.2)],
                16,
            )
    # A grille in front.
    p.slab("Hardware", face((0, 8.55, -21.8), X_, Z_, Y_), box(-1.9, -0.75, 1.9, 0.75, 0.4), 0.3, 0.08)
    for i in range(6):
        x = -1.5 + 0.6 * i
        pipe(p, "Detail", [(x, 8.95, -22.4), (x, 8.95, -21.2)], 0.16, 6, 1)


def build():
    b = Remake("StreetReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.55, 0.16), Secondary=(0.05, 0.4), Accent=(0.75, 0.28), Hardware=(0.3, 0.6), Detail=(0.92, 0.18))
    nodes = {name: b.node(name, soft=0.08) for name in ("thigh", "shin", "foot", "ram")}
    thigh(nodes["thigh"])
    shin(nodes["shin"], nodes["ram"])
    foot(nodes["foot"])
    return b
