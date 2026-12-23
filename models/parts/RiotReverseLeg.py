"""Riot reverse-joint leg, "Barricade Jumper": a bird's leg built from a riot officer's leg armor over gas struts. Orange thigh
guard, knee cup and ridged shin guard with white reflective bands, chrome struts behind them, and a broad splayed riot boot with
steel toe caps. A visor slot under the knee has a light that walks from side to side.

The pieces are a riot kit's thigh protector and hard knee and shin guards (https://danasafetysupply.com/products/15523/view) over
gas springs with a cylinder, a rod and eyes at the ends
(https://www.globalspec.com/learnmore/mechanical_components/shock_vibration_control_products/gas_springs). The joints are those of
src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.remake import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(Primary="#e8641a", Secondary="#343c48", Accent="#ece9df", Hardware="#17181b", Detail="#bfc5cb")
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware"))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Glow.Shin": [("visor", None)],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware"))],
    "Detail.Foot": [("foot", ("Detail",))],
}
GLOW = "#4fb8d8"
PLAIN = 9000


def lens(_point, _facing):
    """The strip itself is dim, so that the light that walks along it shows."""
    return (0.55, 0.62, 0.66)


SHADES = {"Glow": lens}

V3 = Vector
# The joints: y is forward, so a knee that bends backward is at -y.
HIP, KNEE, ANKLE = V3((0, 0, 21.0)), V3((0, -8, 3)), V3((0, 4, -17))


def way(a, b):
    """Down the bone from a to b, and the way out to the front of it."""
    d = (b - a).normalized()
    front = V3((0, -d.z, d.y))
    return d, front if front.y > 0 else -front


def drum(p, at, half, r):
    """A joint across the leg: black drum, a dark cap with a chrome nut and bolts on each side."""
    prof = [(0, r * 0.75), (0.08, r), (0.22, r), (0.26, r * 0.82), (0.74, r * 0.82), (0.78, r), (0.92, r), (1, r * 0.75)]
    spun(p, "Hardware", at - V3((half, 0, 0)), at + V3((half, 0, 0)), prof, 28)
    for s in (-1, 1):
        x = V3((s, 0, 0))
        spun(p, "Secondary", at + x * (half - 0.1), at + x * (half + 0.4), [(0, r * 0.68), (0.6, r * 0.68), (1, r * 0.55)], 24)
        spun(p, "Detail", at + x * (half + 0.35), at + x * (half + 0.85), [(0, r * 0.3), (0.8, r * 0.3), (1, r * 0.2)], 6)
        boltring(p, at + x * (half + 0.42), Y, Z, r * 0.5, 6, 0.2)


def strut(p, a, b, r):
    """A gas strut: a black cylinder from a, a chrome rod out of it to b, with eyes at both ends."""
    a, b = V3(a), V3(b)
    d = (b - a).normalized()
    mid = a.lerp(b, 0.58)
    spun(p, "Hardware", a, mid, [(0, r * 0.7), (0.05, r), (0.95, r), (1, r * 0.85)], 18)
    for t in (0.1, 0.92):
        c = a.lerp(mid, t)
        spun(p, "Detail", c - d * 0.3, c + d * 0.3, [(0, r * 1.05), (0.5, r * 1.22), (1, r * 1.05)], 18)
    spun(p, "Detail", mid - d * 0.2, b, [(0, r * 0.55), (1, r * 0.55)], 14)
    for e in (a, b):
        spun(p, "Secondary", e - V3((r * 1.1, 0, 0)), e + V3((r * 1.1, 0, 0)), [(0, r * 0.7), (0.2, r), (0.8, r), (1, r * 0.7)], 16)
        spun(p, "Detail", e - V3((r * 1.35, 0, 0)), e + V3((r * 1.35, 0, 0)), [(0, r * 0.3), (1, r * 0.3)], 6)


def guard(p, a, b, ts, sizes, lift, color="Primary"):
    """A curved armor plate along the bone, on its front. ts are where it starts and ends."""
    d, front = way(a, b)
    points = [a.lerp(b, ts[0]) + front * lift[0], a.lerp(b, (ts[0] + ts[1]) / 2) + front * lift[1], a.lerp(b, ts[1]) + front * lift[2]]
    return shell(p, color, points, sizes, front, 0, 1, X)


def thigh(p):
    spun(p, "Hardware", (0, 0, 25), (0, 0, 23.7), [(0, 4.6), (0.3, 5.1), (1, 4.8)], 32)
    spun(p, "Detail", (0, 0, 23.8), (0, 0, 22.6), [(0, 4.0), (0.5, 4.0), (1, 3.0)], 32)
    boltring(p, (0, 0, 23.65), X, (0, -1, 0), 4.45, 8, 0.32)
    drum(p, HIP, 3.9, 2.4)
    d, front = way(HIP, KNEE)
    # The bone: a dark box girder from hip to knee.
    shell(
        p,
        "Secondary",
        [HIP.lerp(KNEE, 0.06), HIP.lerp(KNEE, 0.5), HIP.lerp(KNEE, 0.9)],
        [(2.4, 2.0), (2.8, 2.4), (2.0, 1.6)],
        front,
        0,
        1,
        X,
    )
    # The thigh guard: a wide orange plate, two white reflective bands, a raised spine and riveted edges.
    place = guard(p, HIP, KNEE, (0.1, 0.76), [(3.6, 1.0), (5.2, 2.3), (3.8, 1.3)], (2.2, 2.9, 2.0))
    for t, half in ((0.34, 5.25), (0.68, 4.75)):
        guard(
            p,
            HIP,
            KNEE,
            (t - 0.028, t + 0.028),
            [(half, 2.45), (half, 2.45), (half, 2.45)],
            (2.85, 2.9, 2.85) if t < 0.5 else (2.6, 2.55, 2.5),
            "Accent",
        )
    pipe(p, "Secondary", [HIP.lerp(KNEE, t) + front * f for t, f in ((0.14, 3.2), (0.3, 5.0), (0.5, 5.4), (0.66, 4.4))], 0.55, 8, 5)
    for t in (0.18, 0.5, 0.72):
        for s in (-1, 1):
            c = HIP.lerp(KNEE, t) + V3((s * 3.6, 0, 0)) + front * (3.6 if t == 0.5 else 3.1)
            spun(p, "Detail", c, c + front * 0.75, [(0, 0.5), (0.6, 0.45), (1, 0.2)], 10)
    # A gas strut down each side, and hook straps around the back.
    for s in (-1, 1):
        strut(p, HIP + V3((s * 4.7, -0.6, -1.0)), KNEE + V3((s * 4.7, -0.5, 1.6)), 0.85)
    for t in (0.28, 0.62):
        c = HIP.lerp(KNEE, t)
        pipe(
            p,
            "Hardware",
            [
                c + V3((4.0, 0, 0)) + front * 1.4,
                c + V3((2.8, 0, 0)) - front * 2.6,
                c - front * 3.1,
                c - V3((2.8, 0, 0)) + -front * 2.6,
                c - V3((4.0, 0, 0)) + front * 1.4,
            ],
            0.55,
            8,
            5,
        )
        p.slab("Detail", face(c - front * 3.4, X, d, -front), box(-0.9, -0.7, 0.9, 0.7, 0.25), 0.5, 0.15)
    # A battery pack behind, with cooling ribs and two hoses down to the knee.
    pack = face(HIP.lerp(KNEE, 0.45) - front * 2.0, X, d, -front)
    p.slab("Secondary", pack, box(-2.3, -3.4, 2.3, 3.0, 0.7), 1.6, 0.4)
    for y in (-2.4, -1.2, 0.0, 1.2):
        p.slab("Detail", pack @ Matrix.Translation((0, y, 1.45)), box(-1.6, -0.3, 1.6, 0.3, 0.15), 0.45, 0.12)
    for s in (-1, 1):
        braid(
            p,
            [
                HIP.lerp(KNEE, 0.6) - front * 3.0 + V3((s * 1.2, 0, 0)),
                HIP.lerp(KNEE, 0.78) - front * 3.8 + V3((s * 2.0, 0, 0)),
                KNEE + V3((s * 2.2, -0.6, 1.0)),
            ],
            0.33,
            "Hardware",
            "Hardware",
        )


def shin(p, visor):
    drum(p, KNEE, 4.3, 1.9)
    d, front = way(KNEE, ANKLE)
    # The knee cup: a pointed orange cap behind the joint, the way a bird's knee points, with a chrome ridge.
    cup = [KNEE + V3((0, 0.0, 3.6)), KNEE + V3((0, -0.9, 1.2)), KNEE + V3((0, -0.3, -2.8))]
    shell(p, "Primary", cup, [(2.0, 0.5), (3.7, 1.0), (2.5, 0.5)], (0, -1, 0), 0, 1, X)
    pipe(p, "Detail", [q + V3((0, -k, 0)) for q, k in zip(cup, (0.4, 0.95, 0.4))], 0.35, 8, 5)
    # The bone and the shin guard: a broad orange plate with white bands and three ridges.
    shell(
        p,
        "Secondary",
        [KNEE.lerp(ANKLE, 0.04), KNEE.lerp(ANKLE, 0.5), KNEE.lerp(ANKLE, 0.93)],
        [(2.4, 2.0), (2.2, 1.8), (1.7, 1.4)],
        front,
        0,
        1,
        X,
    )
    guard(p, KNEE, ANKLE, (0.27, 0.9), [(5.0, 1.6), (4.6, 2.0), (2.8, 1.1)], (1.8, 2.1, 1.5))
    for t, half, f in ((0.5, 4.95, 2.25), (0.76, 3.95, 2.0)):
        guard(p, KNEE, ANKLE, (t - 0.025, t + 0.025), [(half, 2.0), (half, 2.0), (half, 2.0)], (f, f, f), "Accent")
    for x in (-2.0, 0, 2.0):
        pipe(
            p,
            "Secondary",
            [KNEE.lerp(ANKLE, t) + front * f + V3((x * w, 0, 0)) for t, f, w in ((0.34, 3.5, 1.1), (0.55, 4.0, 1.0), (0.84, 2.8, 0.6))],
            0.4,
            8,
            5,
        )
    for t, x in ((0.33, 3.9), (0.62, 3.8), (0.85, 2.4)):
        for s in (-1, 1):
            c = KNEE.lerp(ANKLE, t) + V3((s * x, 0, 0)) + front * 2.9
            spun(p, "Detail", c, c + front * 0.65, [(0, 0.45), (0.6, 0.4), (1, 0.18)], 10)
    # The visor: a black housing with a chrome brow and a smoked slot across the top of the shin.
    at = KNEE.lerp(ANKLE, 0.2) + front * 2.7
    screen = face(at, X, -d, front)
    p.slab("Hardware", screen, [(-5.4, -1.3), (5.4, -1.3), (5.7, 0.6), (4.6, 1.5), (-4.6, 1.5), (-5.7, 0.6)], 1.5, 0.3)
    for y in (-1.25, 1.35):
        pipe(p, "Detail", [screen @ V3((x, y, 1.45)) for x in (-5.0, 5.0)], 0.3, 8, 1)
    for x in (-5.0, 5.0):
        p.bolt(screen, x, 0.1, 1.5, 0.4, "Detail")
    # The lens strip in the slot, with a brighter cell at each of the five places where the walking light stops.
    spun(
        visor, "Glow", screen @ V3((-4.2, 0.05, 1.5)), screen @ V3((4.2, 0.05, 1.5)), [(0, 0.15), (0.05, 0.36), (0.95, 0.36), (1, 0.15)], 12
    )
    for x in (-3, -1.5, 0, 1.5, 3):
        spun(
            visor,
            "Glow",
            screen @ V3((x - 0.45, 0.05, 1.6)),
            screen @ V3((x + 0.45, 0.05, 1.6)),
            [(0, 0.3), (0.2, 0.55), (0.8, 0.55), (1, 0.3)],
            12,
        )
    # Gas struts behind the shin: the tendons of the bird's leg, to a fork on the ankle.
    for s in (-1, 1):
        strut(p, KNEE + V3((s * 3.0, -0.6, -2.4)), ANKLE + V3((s * 3.0, -2.3, 1.4)), 0.95)
    for t in (0.4, 0.72):
        c = KNEE.lerp(ANKLE, t)
        pipe(
            p,
            "Secondary",
            [c + V3((3.6, 0, 0)), c - front * 2.0 + V3((2.6, 0, 0)), c - front * 2.0 - V3((2.6, 0, 0)), c - V3((3.6, 0, 0))],
            0.5,
            8,
            2,
        )
    braid(
        p,
        [KNEE + V3((1.0, -0.4, -2.4)), KNEE.lerp(ANKLE, 0.45) - front * 3.6 + V3((0.8, 0, 0)), ANKLE + V3((1.0, -2.4, 2.6))],
        0.35,
        "Hardware",
        "Hardware",
    )
    drum(p, ANKLE, 3.0, 1.95)


def foot(p):
    # Forks that hold the ankle drum from outside, down to the boot.
    for s in (-1, 1):
        side = frame((s * 3.5, 0, 0), V3(Y) * s, Z)
        p.slab(
            "Secondary",
            side,
            [(s * y, z) for y, z in ((1.2, -21.2), (7.0, -21.2), (5.7, -16.2), (4.6, -15.4), (3.0, -15.6))][::s],
            0.9,
            0.25,
        )
        spun(p, "Detail", (s * 4.3, 4, -17), (s * 4.95, 4, -17), [(0, 1.0), (1, 0.7)], 8)
    # The instep plate over the boot, orange, with a white band.
    p.loft(
        "Primary",
        FLAT,
        [
            [(x, y, z) for x, y in ((-w, b), (w, b), (w, f), (-w, f))]
            for z, w, b, f in ((-22.2, 4.6, -1.6, 7.6), (-20.8, 3.9, -0.6, 7.0), (-19.6, 2.6, 0.4, 5.6))
        ],
    )
    for y in (1.6, 3.4, 5.2):
        pipe(p, "Detail", [(-4.4, y + 1.0, -21.7), (-2.6, y, -19.5), (2.6, y, -19.5), (4.4, y + 1.0, -21.7)], 0.3, 6, 1)
    # The sole: a thick black plate with two toes spread in front and a spur behind, wide as a riot boot.
    for s in (-1, 1):
        toe = [(0.5, 1.0), (4.8, 0.6), (5.8, 8.2), (4.4, 9.8), (2.4, 9.8), (0.9, 6.0)]
        p.slab("Hardware", frame((0, 0, -25), X, Y), [(s * x, y) for x, y in toe][::s], 2.2, 0.55)
        cap = [(1.9, 6.0), (5.2, 5.8), (5.5, 8.1), (4.3, 9.4), (2.6, 9.4)]
        p.slab("Primary", frame((0, 0, -23.0), X, Y), [(s * x, y) for x, y in cap][::s], 1.1, 0.45)
        for x, y in ((2.6, 6.6), (4.6, 6.6), (3.6, 8.6)):
            p.bolt(frame((0, 0, -21.9), X, Y), s * x, y, 0, 0.45, "Detail")
        for y in (2.4, 4.2):
            pipe(p, "Detail", [(s * 3.6, y, -22.8), (s * 5.5, y, -23.2), (s * 5.6, y, -24.6)], 0.35, 8, 2)
    p.slab("Hardware", frame((0, 0, -25), X, Y), [(-4.6, -2.8), (-1.8, -6.0), (1.8, -6.0), (4.6, -2.8), (4.8, 2.4), (-4.8, 2.4)], 2.2, 0.55)
    p.slab(
        "Secondary", frame((0, 0, -22.9), X, Y), [(-3.8, -2.6), (-1.5, -5.2), (1.5, -5.2), (3.8, -2.6), (4.0, 1.6), (-4.0, 1.6)], 0.8, 0.3
    )
    spun(p, "Secondary", (0, -0.6, -22.4), (0, -0.6, -20.6), [(0, 2.4), (0.6, 2.0), (1, 1.2)], 20)
    strut(p, (0, -4.4, -22.0), (0, 2.0, -17.6), 0.8)
    for x in (-2.4, 0, 2.4):
        spun(p, "Detail", (x, -3.0, -22.2), (x, -3.0, -21.5), [(0, 0.5), (1, 0.25)], 10)


def build():
    b = Remake("RiotReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.2, 0.32), Secondary=(0.55, 0.45), Accent=(0.15, 0.3), Hardware=(0.25, 0.65), Detail=(0.9, 0.22))
    thigh(b.node("thigh"))
    nodes = b.node("shin"), b.node("visor")
    shin(*nodes)
    foot(b.node("foot"))
    return b
