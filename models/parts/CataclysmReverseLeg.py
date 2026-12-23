"""Tremor Talon: a leg that measures the earthquake it makes. The thigh is a great drum seismograph in a blue-green cage: cream paper
with inked waves, three writing needles, brass gears and a weight on a spring. The shin is a cracked spine of dark steel with a glowing
core, and the broken plates of its armor stand off it, all leaning the same way. Three rock claws press into a split slab.

The pieces are those of a drum seismograph: a mass on a spring, pens on arms and a turning drum with paper around it
(https://en.wikipedia.org/wiki/Seismometer, and the Wiechert instrument,
https://collection.sciencemuseumgroup.org.uk/objects/co53984). Earthquake set: ocher-gold."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#d58a30",
    Secondary="#444a55",
    Accent="#10948f",
    Hardware="#18171c",
    Detail="#c3c7cc",
    Gold="#eda24c",
    Ivory="#efe2bd",
    Rock="#75584a",
    Red="#c03a24",
    Glow="#ff8a1c",
)
GLOW = "#ff8a1c"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware", "Red"))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail", "Gold", "Ivory"))],
    # The loose plates of the shin move as one.
    "Primary.Shin": [("loose", ("Primary", "Rock"))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware", "Primary", "Rock"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail", "Gold"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware", "Rock", "Detail", "Gold"))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Glow.Foot": [("foot", ("Glow",))],
}


def magma(at):
    """Molten rock: thin bright veins between dark crust."""
    vein = 1 - min(1, abs(noise.noise(Vector(at) * 0.7)) * 2.4)
    heat = vein * 0.85 + 0.25 * noise.noise(Vector(at) * 0.33 + Vector((3, 1, 7)))
    return [(0.45, 0.08, 0.0), (1.0, 0.38, 0.0), (1.0, 0.72, 0.08), (1.0, 1.0, 0.65)], heat + 0.14


SHADES = {"Glow.Shin": lit(GLOW, magma), "Glow.Foot": lit(GLOW, magma)}

Xv, Yv, Zv = Vector(X), Vector(Y), Vector(Z)
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
# The recording drum: its middle, radius and half width.
DRUM, R, HALF = Vector((0, -2.6, 12.4)), 4.6, 4.1
# Turns something built around the y axis so that it lies around x.
ACROSS = Matrix.Rotation(-math.pi / 2, 4, "Z")


def around(x, a, r):
    """A point on a circle around the drum's axle. a = 0 looks forward, a quarter turn looks up."""
    return DRUM + Vector((x, math.cos(a) * r, math.sin(a) * r))


def gear(p, at, s, r, teeth, ch="Gold"):
    """A brass cog that lies flat against a side, with spokes and a hub."""
    f = face(at, Yv * s, Zv, Xv * s)
    out = []
    for i in range(teeth):
        for k, q in ((0.0, 0.84), (0.18, 1.0), (0.48, 1.0), (0.66, 0.84)):
            a = TAU * (i + k) / teeth
            out.append((math.cos(a) * r * q, math.sin(a) * r * q))
    p.slab(ch, f, out, 0.45, 0.08)
    p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.35)), poly(20, r * 0.62), 0.16, 0.03)
    for i in range(5):
        p.slab(ch, f @ Matrix.Rotation(TAU * i / 5, 4, "Z") @ Matrix.Translation((0, 0, 0.45)), box(0, -r * 0.09, r * 0.7, r * 0.09), 0.2, 0.04)
    p.bolt(f, 0, 0, 0.6, r * 0.22, "Detail")


def drum(p):
    """The paper drum with its ink traces, its brass ends and its axle."""
    spun(p, "Ivory", DRUM - Xv * HALF, DRUM + Xv * HALF, [(0, R - 0.25), (0.02, R), (0.98, R), (1, R - 0.25)], 48)
    for s in (-1, 1):
        a = DRUM + Xv * s * (HALF - 0.1)
        spun(p, "Gold", a, a + Xv * s * 0.75, [(0, R + 0.35), (0.6, R + 0.35), (0.75, R + 0.1), (1, R - 0.4)], 48)
        spun(p, "Hardware", a + Xv * s * 0.6, a + Xv * s * 1.0, [(0, R * 0.6), (1, R * 0.55)], 32)
        spun(p, "Gold", a + Xv * s * 0.9, a + Xv * s * 1.6, [(0, 1.5), (0.5, 1.5), (0.7, 1.1), (1, 0.9)], 24)
        boltring(p, a + Xv * s * 0.95, Yv, Zv * s, R * 0.52, 10, 0.26, 0.2, "Gold")
        gauge(p, face(a + Xv * s * 0.9, Yv * s, Zv, Xv * s), 2.0, "Gold", "Ivory", 0.9 + s * 0.5)
    # The waves: calm ones, and two where the ground shook.
    dice = random.Random(9)
    for i, x in enumerate((-3.3, -2.2, -1.1, 0.0, 1.1, 2.2, 3.3)):
        loud = {1: 0.7, 3: 0.95, 5: 0.6}.get(i, 0.14)
        mid = dice.uniform(-0.2, 0.7)
        pts = []
        for k in range(201):
            a = -math.pi + TAU * k / 200
            burst = math.exp(-(((a - mid) / 0.55) ** 2))
            wig = math.sin(k * 1.55 + i) * (0.05 + loud * burst)
            pts.append(around(x + wig, a, R + 0.02))
        pipe(p, "Hardware", pts, 0.14, 4, 1)


def needles(p):
    """Three writing needles on arms, from a brass bar in front of the drum."""
    bar_y, bar_z = DRUM.y + R + 2.0, DRUM.z - 3.4
    spun(p, "Gold", (-5.2, bar_y, bar_z), (5.2, bar_y, bar_z), [(0, 0.3), (0.04, 0.55), (0.96, 0.55), (1, 0.3)], 16)
    for x, a in ((-2.2, 0.35), (0.0, -0.05), (2.2, 0.2)):
        root = Vector((x, bar_y, bar_z))
        tip = around(x, a, R + 0.2)
        spun(p, "Accent", root - Xv * 0.55, root + Xv * 0.55, [(0, 0.7), (0.15, 0.95), (0.85, 0.95), (1, 0.7)], 16)
        mid = root.lerp(tip, 0.45) + Vector((0, 0.9, 0.6))
        pipe(p, "Detail", [root, mid, tip], lambda t: 0.34 - 0.22 * t, 8, 6)
        spun(p, "Red", tip.lerp(mid, 0.16), tip, [(0, 0.34), (0.5, 0.26), (1, 0.05)], 10)
        spun(p, "Hardware", mid - Xv * 0.45, mid + Xv * 0.45, [(0, 0.3), (0.3, 0.45), (0.7, 0.45), (1, 0.3)], 10)


def weight(p):
    """The heavy brass mass that stays still while the leg shakes, on its spring in front of the thigh."""
    top = Vector((0, 6.1, 22.2))
    bob = Vector((0, 6.4, 17.6))
    pipe(p, "Accent", [(0, 0.8, 22.0), (0, 3.6, 23.2), top], 0.6, 10, 5)
    spun(p, "Hardware", top + Zv * 0.55, top - Zv * 0.3, [(0, 0.7), (0.3, 1.0), (1, 0.8)], 16)
    spring(p, top - Zv * 0.1, bob + Zv * 1.3, 0.85, 6, 0.2, "Detail", None)
    spun(
        p,
        "Gold",
        bob + Zv * 1.5,
        bob - Zv * 2.3,
        [(0, 0.5), (0.08, 1.0), (0.2, 1.9), (0.3, 2.2), (0.72, 2.2), (0.82, 1.8), (0.93, 0.8), (1, 0.2)],
        32,
    )
    for z in (0.45, -0.75):
        spun(p, "Hardware", bob + Zv * z, bob + Zv * (z - 0.3), [(0, 2.2), (0.2, 2.35), (0.8, 2.35), (1, 2.2)], 32)
    # A guide fork under it, held by the cage.
    for s in (-1, 1):
        pipe(p, "Accent", [(s * 4.6, 0.8, 16.2), (s * 3.4, 4.6, 14.9), (s * 0.9, 6.4, 14.9)], 0.38, 8, 4)
    spun(p, "Detail", bob - Zv * 3.1, bob - Zv * 2.2, [(0, 1.2), (0.6, 1.2), (1, 0.6)], 20)


def thigh(p):
    # The mounting plate and the hip drum.
    p.slab("Primary", frame((0, 0, 23.5), Xv, Yv), box(-5.0, -4.2, 5.0, 4.2, 1.3), 1.4, 0.3)
    p.slab("Hardware", frame((0, 0, 23.0), Xv, Yv), box(-4.2, -3.4, 4.2, 3.4, 0.9), 0.6, 0.12)
    for x in (-4.0, 4.0):
        for y in (-3.1, 3.1):
            p.bolt(frame((x, y, 24.7), Xv, Yv), 0, 0, 0, 0.42, "Detail")
    lug(p, HIP - Xv * 4.6, HIP + Xv * 4.6, 2.5)
    drum(p)
    needles(p)
    weight(p)
    for s in (-1, 1):
        x = s * 5.25
        # The cage: a ring around each end of the drum with three spokes, struts up to the hip and forks down to the knee.
        hoop(p, "Accent", -0.45, 0.45, R - 0.15, R + 1.05, 0.2, 48, Matrix.Translation(DRUM + Xv * x) @ ACROSS)
        for a in (math.radians(95), math.radians(215), math.radians(330)):
            pipe(p, "Accent", [DRUM + Xv * (x + s * 0.2), around(x + s * 0.2, a, R + 0.3)], 0.36, 8, 1)
        for k in range(10):
            c = around(x + s * 0.42, TAU * k / 10 + 0.15, R + 0.5)
            p.bolt(face(c, Yv * s, Zv, Xv * s), 0, 0, 0, 0.27, "Detail")
        p.horn("Accent", [(s * 4.0, 0.2, 21.0), (s * 4.9, -1.0, 19.0), around(x, math.radians(75), R + 0.7)], [0.95, 0.8, 0.95], 6)
        low = around(x, math.radians(250), R + 0.5)
        p.horn("Accent", [low, (s * 4.4, -6.3, 5.8), (s * 3.9, KNEE.y, KNEE.z + 0.4)], [1.1, 0.95, 1.25], 6)
        gear(p, (s * 4.95, -6.0, 6.4), s, 2.0, 12)
        gear(p, (s * 4.85, -3.3, 7.3), s, 1.2, 9, "Detail")
        label(p, face((s * 5.5, DRUM.y + 2.6, DRUM.z - 3.0), Yv * s, Zv, Xv * s), 1.6, 1.0, "Gold", 3, 4 + s)
    # Brass frame rails across the drum, where the glass of the case would sit.
    for a, r in ((math.radians(62), R + 0.75), (math.radians(285), R + 0.7)):
        spun(p, "Gold", around(-5.3, a, r), around(5.3, a, r), [(0, 0.3), (0.03, 0.45), (0.97, 0.45), (1, 0.3)], 12)
        for x in (-3.9, 3.9):
            spun(p, "Hardware", around(x - 0.35, a, r), around(x + 0.35, a, r), [(0, 0.6), (0.2, 0.72), (0.8, 0.72), (1, 0.6)], 12)
    # The ocher hood over the back of the drum, in three broken lengths.
    hood = Matrix.Translation(DRUM) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for a0, a1 in ((104, 136), (150, 188), (204, 232)):
        arc(p, "Primary", hood, R + 0.55, R + 1.4, math.radians(a0), math.radians(a1), -1.7, 1.7, 0.35, 6, 0.9)
        arc(p, "Accent", hood, R + 1.45, R + 1.75, math.radians(a0 + 6), math.radians(a1 - 6), -0.55, 0.55, 0.1, 5, 0.8)
        for x in (-1.2, 1.2):
            c = around(x, math.radians((a0 + a1) / 2), R + 1.5)
            n = (c - DRUM - Xv * x).normalized()
            p.bolt(face(c, Xv, n.cross(Xv), n), 0, 0, 0, 0.38, "Detail")
    # The knee, and the bone behind the drum that carries it.
    pipe(p, "Secondary", [HIP, (0, -6.6, 19.0), (0, -8.3, 13.0), (0, -8.0, 7.0), KNEE], 1.0, 10, 5)
    lug(p, KNEE - Xv * 4.7, KNEE + Xv * 4.7, 2.2)
    braid(p, [(1.2, 0.4, 21.6), (1.3, -6.0, 20.0), (1.0, -9.2, 13), (1.6, -9.0, 5.0)], 0.3, "Gold", "Hardware")


# The shin: from the knee to the ankle, and the way out of its front.
DOWNWAY = (ANKLE - KNEE).normalized()
FRONT = Vector((0, -DOWNWAY.z, DOWNWAY.y))


def on(t, x=0.0, front=0.0):
    return KNEE.lerp(ANKLE, t) + Xv * x + FRONT * front


# The radius of the molten core along its way.
CORE = [(0.1, 1.2), (0.22, 2.15), (0.42, 1.75), (0.6, 2.45), (0.78, 1.85), (0.9, 1.2)]


def crust(p):
    """Cooled rock that has cracked over the core: uneven patches with bright seams between them."""
    dice = random.Random(21)
    for row in range(6):
        t = 0.19 + 0.125 * row
        for k in range(8):
            if dice.random() < 0.18:
                continue
            a = TAU * (k + 0.5 * (row % 2) + dice.uniform(-0.15, 0.15)) / 8
            u = t + dice.uniform(-0.025, 0.025)
            r = next((r0 + (r1 - r0) * (u - t0) / (t1 - t0) for (t0, r0), (t1, r1) in zip(CORE, CORE[1:]) if t0 <= u <= t1), 1.3)
            out = FRONT * math.cos(a) + Xv * math.sin(a)
            place = frame(on(u) + out * (r - 0.12), out.cross(DOWNWAY).normalized(), DOWNWAY)
            w, h = r * 0.33, 1.22
            o = [(x * w * dice.uniform(0.75, 1.1), y * h * dice.uniform(0.75, 1.15)) for x, y in ((-1, -0.6), (0.1, -1), (1, -0.5), (0.85, 0.7), (-0.2, 1), (-1, 0.5))]
            if (place.to_3x3() @ Vector(Z)).dot(out) < 0:
                place = frame(on(u) + out * (r - 0.12), -out.cross(DOWNWAY).normalized(), DOWNWAY)
            p.slab("Rock" if k % 3 else "Hardware", place, o, 0.42, 0.14)


def shin(p):
    # The molten core, fat in the middle.
    spun(p, "Glow", on(0.1), on(0.9), [((t - 0.1) / 0.8, r) for t, r in CORE], 28)
    crust(p)
    # The spine behind it: seven vertebrae, each with a spur to the back, and two rails.
    for i in range(7):
        t = 0.1 + 0.125 * i
        a, b = on(t - 0.032, 0, -2.4), on(t + 0.032, 0, -2.4)
        spun(p, "Secondary", a, b, [(0, 0.6), (0.2, 1.15), (0.8, 1.05), (1, 0.55)], 8)
        p.horn("Secondary", [on(t, 0, -2.9), on(t + 0.01, 0, -3.8), on(t + 0.07, 0, -4.2)], [0.8, 0.5, 0.12], 6)
        spun(p, "Gold", on(t + 0.05, 0, -1.9), on(t + 0.075, 0, -1.9), [(0, 0.8), (0.5, 1.0), (1, 0.8)], 12)
    for s in (-1, 1):
        pipe(p, "Secondary", [on(0.0, s * 2.3, -0.6), on(0.5, s * 2.6, -1.9), on(1.0, s * 2.1, -0.4)], 0.42, 10, 6)
    # Three blue-green collars that hold the core together.
    for t, r in ((0.11, 2.1), (0.45, 2.25), (0.89, 2.05)):
        a, b = on(t - 0.035), on(t + 0.035)
        spun(p, "Accent", a, b, [(0, r - 0.3), (0.2, r), (0.8, r), (1, r - 0.3)], 16)
        for x in (-1.2, 1.2):
            p.bolt(face(on(t, x, r - 0.05), Xv, DOWNWAY * -1, FRONT), 0, 0, 0, 0.32, "Detail")
        pipe(p, "Secondary", [on(t, -2.3, -0.8), on(t, 0, -1.8), on(t, 2.3, -0.8)], 0.45, 8, 1)
    for e, k in ((0.0, 1), (1.0, -1)):
        spun(p, "Hardware", on(e), on(e + 0.11 * k), [(0, 1.6), (0.5, 2.2), (0.8, 2.0), (1, 1.3)], 20)
    braid(p, [on(0.02, 2.2, -1.4), on(0.3, 3.0, -2.6), on(0.7, 2.9, -2.4), on(0.98, 1.9, -1.2)], 0.28, "Gold", "Hardware")


# The broken plates: (share of the way, side x, out to the front, width, length, yaw around the shin).
SHELL = [
    (0.19, -0.9, 3.7, 3.6, 6.2, -14),
    (0.30, 2.4, 3.0, 2.4, 4.4, 36),
    (0.50, 1.0, 4.2, 4.0, 6.4, 8),
    (0.62, -2.3, 3.2, 2.6, 4.6, -38),
    (0.79, 0.2, 3.9, 3.8, 5.0, -3),
    (0.23, -3.7, 0.2, 3.4, 4.8, -90),
    (0.60, -4.0, -0.1, 3.8, 5.4, -90),
    (0.34, 3.8, 0.0, 3.6, 5.2, 90),
    (0.72, 3.8, 0.3, 3.4, 4.6, 90),
]


def plates(p, loose):
    """The shattered shell. Every plate stands off on its own stay and leans the same way: its upper end further out."""
    dice = random.Random(4)
    for i, (t, x, f, w, h, yaw) in enumerate(SHELL):
        a = math.radians(yaw)
        out = (FRONT * math.cos(a) + Xv * math.sin(a)).normalized()
        up = -DOWNWAY
        lean = math.radians(17)
        up2 = (up * math.cos(lean) + out * math.sin(lean)).normalized()
        out2 = (out * math.cos(lean) - up * math.sin(lean)).normalized()
        right = up2.cross(out2).normalized()
        at = on(t, x, f)
        place = frame(at, right, up2)
        j = lambda: dice.uniform(-0.16, 0.16)
        o = [
            (-w * (0.3 + j()), -h * 0.5),
            (w * (0.18 + j()), -h * 0.38),
            (w * 0.5, -h * (0.2 + j())),
            (w * (0.44 + j() * 0.3), h * (0.3 + j())),
            (w * 0.1, h * 0.34),
            (-w * (0.16 + j()), h * 0.5),
            (-w * 0.5, h * (0.18 + j())),
            (-w * (0.46 + j() * 0.3), -h * 0.24),
        ]
        loose.slab("Rock", place @ Matrix.Translation((0, 0, -0.55)), [(u * 1.07, v * 1.05) for u, v in o], 0.6, 0.14)
        face_ = "Rock" if i in (1, 3, 6) else "Primary"
        loose.slab(face_, place, o, 0.6, 0.2)
        # A raised keel and a snapped edge of rock, so no face is bare.
        loose.slab("Primary", place @ Matrix.Translation((0, 0, 0.5)), [(-w * 0.14, -h * 0.34), (w * 0.14, -h * 0.26), (w * 0.08, h * 0.28), (-w * 0.1, h * 0.36)], 0.38, 0.12)
        loose.slab("Rock", place @ Matrix.Translation((w * 0.2, -h * 0.08, 0.5)), [(0, -h * 0.14), (w * 0.2, -h * 0.02), (w * 0.06, h * 0.2)], 0.3, 0.08)
        for v in (-h * 0.28, h * 0.22):
            loose.bolt(place, -w * 0.28, v, 0.6, 0.26, "Rock")
        # The stay that holds it, with a cup on the plate. It belongs to the spine and stays put.
        root = on(t, x * 0.3, 0.0) if abs(yaw) < 60 else on(t, x * 0.45, 0.0)
        end = at - out2 * 0.45
        pipe(p, "Detail", [root, end], 0.26, 8, 1)
        spun(p, "Hardware", end - out2 * 0.5, end + out2 * 0.2, [(0, 0.4), (0.5, 0.75), (1, 0.7)], 12)


# Where each claw goes: its knuckle, its bend and its tip.
CLAWS = [
    ((0.0, 5.2, -18.2), (0.0, 8.6, -19.2), (0.0, 9.4, -23.2)),
    ((-2.4, 4.6, -18.4), (-3.9, 6.4, -19.4), (-4.1, 7.8, -23.2)),
    ((2.4, 4.6, -18.4), (3.9, 6.4, -19.4), (4.1, 7.8, -23.2)),
]


def claw(p, a, b, c, wide):
    a, b, c = Vector(a), Vector(b), Vector(c)
    p.horn("Secondary", [a, b, c], [1.2 * wide, 1.0 * wide, 0.7 * wide], 8)
    # Two broken armor plates over it, then the point of dark rock.
    p.horn("Primary", [a + Zv * 0.7, a.lerp(b, 0.55) + Zv * 0.95, a.lerp(b, 0.92) + Zv * 0.9], [1.25 * wide, 1.55 * wide, 1.1 * wide], 6, 0.75)
    p.horn("Primary", [b + Zv * 0.8 + (c - b) * 0.06, b.lerp(c, 0.42) + Yv * 0.45, b.lerp(c, 0.7) + Yv * 0.3], [1.3 * wide, 1.3 * wide, 0.75 * wide], 6, 0.75)
    p.horn("Rock", [b.lerp(c, 0.55), b.lerp(c, 0.82) + Yv * 0.2, c + Vector((0, 0.1, -0.9))], [1.05 * wide, 0.75 * wide, 0.12], 6)
    spun(p, "Accent", b - Xv * 1.45 * wide, b + Xv * 1.45 * wide, [(0, 0.5), (0.12, 0.8), (0.88, 0.8), (1, 0.5)], 14)
    for s in (-1, 1):
        p.bolt(face(b + Xv * s * 1.45 * wide, Yv * s, Zv, Xv * s), 0, 0, 0, 0.4, "Detail")


def foot(p):
    lug(p, ANKLE - Xv * 4.3, ANKLE + Xv * 4.3, 1.9)
    # The block of the foot under the ankle.
    p.loft(
        "Primary",
        FLAT,
        [
            poly_at(-21.0, [(-2.8, 2.2), (2.8, 2.2), (3.4, 4.6), (2.4, 6.6), (-2.4, 6.6), (-3.4, 4.6)]),
            poly_at(-18.6, [(-3.7, 1.4), (3.7, 1.4), (4.3, 4.6), (2.9, 7.2), (-2.9, 7.2), (-4.3, 4.6)]),
            poly_at(-16.9, [(-2.4, 2.4), (2.4, 2.4), (2.8, 4.4), (1.8, 6.0), (-1.8, 6.0), (-2.8, 4.4)]),
        ],
    )
    for a, b, c in CLAWS:
        claw(p, a, b, c, 1.3 if a[0] == 0 else 1.1)
    # The back spur.
    claw(p, (0, 1.8, -18.6), (0, -2.4, -20.0), (0, -6.0, -23.0), 1.2)
    for s in (-1, 1):
        p.piston((s * 3.3, 0.6, -15.2), (s * 3.4, 6.4, -20.2), 0.5, 0.4)
        spun(p, "Accent", (s * 3.0, 3.6, -20.0), (s * 4.5, 3.6, -20.0), [(0, 1.1), (0.6, 1.1), (1, 0.7)], 16)
    # The split slab, and the light under it: broken stones with gaps between them.
    p.slab("Glow", frame((0, 2.0, -24.75), Xv, Yv), [(-4.9, -5.6), (3.8, -6.6), (5.3, 1.0), (4.4, 6.8), (-3.0, 7.4), (-5.4, 2.0)], 0.45, 0.08)
    stones = [
        [(-6.0, -3.0), (-2.4, -2.2), (-1.8, 1.6), (-3.2, 3.4), (-6.0, 2.6)],
        [(-5.6, 3.4), (-3.0, 4.2), (-0.8, 3.2), (-0.4, 9.0), (-4.6, 8.4)],
        [(0.2, 3.4), (2.6, 4.4), (5.9, 3.8), (5.0, 9.4), (0.4, 9.8)],
        [(2.2, -1.6), (6.0, -2.4), (5.9, 2.8), (2.8, 3.4), (1.6, 1.4)],
        [(-4.8, -8.6), (-0.6, -9.6), (-0.3, -4.0), (-2.6, -3.0), (-5.6, -4.0)],
        [(0.4, -9.2), (4.6, -8.0), (5.6, -3.4), (2.0, -2.5), (0.5, -4.2)],
        [(-1.2, -2.1), (0.0, -3.1), (1.4, -1.8), (0.8, 1.8), (-0.9, 2.2)],
    ]
    for i, o in enumerate(stones):
        high = 0.95 + 0.25 * (i % 3)
        p.slab("Rock", frame((0, 0, -25.0), Xv, Yv), o, high, 0.28)
        cx, cy = sum(u for u, _ in o) / len(o), sum(v for _, v in o) / len(o)
        p.slab("Secondary", frame((0, 0, -25.0 + high - 0.1), Xv, Yv), [(cx + (u - cx) * 0.45, cy + (v - cy) * 0.45) for u, v in o], 0.3, 0.1)


def build():
    b = Remake("CataclysmReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.45, 0.4),
        Secondary=(0.7, 0.4),
        Accent=(0.35, 0.35),
        Hardware=(0.4, 0.5),
        Detail=(0.9, 0.25),
        Gold=(0.9, 0.28),
        Ivory=(0.0, 0.6),
        Rock=(0.05, 0.8),
    )
    thigh(b.node("thigh"))
    spine = b.node("shin")
    plates(spine, b.node("loose"))
    shin(spine)
    foot(b.node("foot"))
    return b
