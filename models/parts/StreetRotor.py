"""Street rotor. Three broad racing blades with swept tips on a chromed V8 gearbox: cobalt rocker covers with the twin stripe,
polished side pipes with V-bands and heat tint, coil-overs as blade dampers. It stands on the mech (-z)."""

from kit.tier_street import *  # noqa: F403
from parts.JunkWing import Foil, game, section

GRADE = "Street"
MESHES = meshes({"Primary.Fan": [("fan", None), ("keepfan*", None)]})
MESHES.pop("Glow")
PLAIN = 12000

HIGH = 4.4  # the height of the blades
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))

# a racing blade: broad, its tip swept back in a crescent. (x, leading edge y, trailing edge y, middle z, thickness)
WING = Foil(
    [
        (9.0, 2.0, -2.4, 0.0, 1.3),
        (11.6, 3.7, -4.8, 0.0, 1.2),
        (19.0, 4.5, -5.0, 0.0, 0.9),
        (23.6, 4.2, -5.4, 0.0, 0.75),
        (26.4, 2.9, -6.2, 0.0, 0.6),
        (28.4, 0.6, -7.0, 0.0, 0.45),
        (29.6, -2.6, -7.2, 0.0, 0.32),
    ]
)


def post(q, ch, z0, z1, r, sides=32, c=0.16, at=(0, 0)):
    h = z1 - z0
    a = Vector((at[0], at[1], 0))
    spun(q, ch, a + Vector((0, 0, z0)), a + Vector((0, 0, z1)), [(0, r - c), (c / h, r), (1 - c / h, r), (1, r - c)], sides)


def zring(q, ch, z0, z1, r0, r1, c=0.14, sides=40):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def rod(q, a, b, r=0.26):
    """A chrome control rod with red rod ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    spun(q, "Accent", a, b, [(0, r), (1, r)], 10)
    spun(q, "Detail", a.lerp(b, 0.42), a.lerp(b, 0.58), [(0, r), (0.2, r * 1.6), (0.8, r * 1.6), (1, r)], 6)
    for e, k in ((a, 1), (b, -1)):
        u = d.orthogonal().normalized()
        spun(q, "Red", e - u * r * 1.4, e + u * r * 1.4, [(0, r * 1.5), (0.2, r * 2.0), (0.8, r * 2.0), (1, r * 1.5)], 14)
        flush(q, e + u * r * 1.45, u, r)
        spun(q, "Hardware", e + d * k * r * 1.8, e + d * k * r * 3.6, [(0, r * 1.35), (0.8, r * 1.35), (1, r)], 6)


def blade(q, stripes_):
    z = HIGH
    w = WING
    with q.placed(Matrix.Translation((0, 0, z))):
        section(q, "Primary", w, 9.2, 29.6, 0.0, 0.999, 24, 14)
        section(q, "Accent", w, 11.4, 29.6, 0.0, 0.12, 22, 6, -0.09)  # chrome leading edge
        section(q, "Accent", w, 28.9, 29.95, 0.0, 0.999, 2, 12, -0.12)  # chrome tip
        # the flush bolt line along the trailing edge
        for i in range(12):
            x = 12.4 + i * 1.38
            flush(q, w.pt(x, 0.88, 1, 0.0), (0, 0, 1), 0.2)
        # drilled lightening holes in the root
        for x, u, r in ((12.9, 0.3, 0.75), (12.9, 0.68, 0.75), (15.2, 0.78, 0.55)):
            c = w.pt(x, u, 1, -0.05)
            spun(
                q,
                "Accent",
                c - Vector((0, 0, 0.1)),
                c + Vector((0, 0, 0.16)),
                [(0, r * 1.3), (1, r * 1.12), (1, r * 0.85), (0, r * 0.7)],
                18,
            )
            spun(q, "Hardware", c - Vector((0, 0, 0.1)), c + Vector((0, 0, 0.05)), [(0, r * 0.86), (1, r * 0.86)], 18)
        # a row of vent louvres in the wide of the blade
        for i in range(5):
            f_ = w.frame(17.2 + i * 1.15, 0.76, 1, -0.02)
            q.slab("Hardware", f_, box(-0.36, -1.25 + i * 0.05, 0.2, 1.25 - i * 0.05, 0.16), 0.1, 0.03)
            q.slab("Accent", f_ @ Matrix.Translation((0.3, 0, 0)), box(-0.18, -1.3, 0.14, 1.3, 0.1), 0.24, 0.07)
        # a chrome pinstripe in front of the twin stripe
        section(q, "Accent", w, 13.0, 28.4, 0.2, 0.235, 20, 3, -0.06)
        # a cobalt number roundel on white near the tip
        c = w.pt(23.6, 0.74, 1, 0.0)
        spun(stripes_, "Secondary", c + Vector((0, 0, z - 0.1)), c + Vector((0, 0, z + 0.14)), [(0, 1.45), (1, 1.35)], 28)
    # the twin racing stripe, from root to tip
    with stripes_.placed(Matrix.Translation((0, 0, z))):
        for u0, u1 in ((0.3, 0.41), (0.47, 0.58)):
            section(stripes_, "Secondary", w, 15.6, 29.0, u0, u1, 18, 4, -0.075)
        number_at = WING.frame(23.6, 0.74, 1, 0.17)
        for i, dx in enumerate((-0.45, 0.45)):
            stripes_.slab("Primary", number_at @ Matrix.Translation((dx, 0, 0)), box(-0.2, -0.85, 0.2, 0.85, 0.08), 0.1, 0.02)


def build():
    b = Remake("StreetRotor", (60, 60, 20), STREET, MESHES)
    look(
        b,
        Primary=(0.25, 0.48),
        Secondary=(0.0, 0.7),
        Accent=(0.9, 0.46),
        Hardware=(0.65, 0.42),
        Detail=(0.85, 0.45),
        Copper=(0.9, 0.42),
        Red=(0.5, 0.3),
        Foam=(0.7, 0.25),
        Ivory=(0.1, 0.35),
    )
    p = b.main
    whole = b.node("keep", soft=0)
    p.bevel = 0.05
    # ---- the foot: a dark plate, a cobalt face with flush bolts, a chrome ring
    p.slab("Hardware", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.3), 0.6, 0.14)
    p.slab("Primary", frame((0, 0, -9.45), X, Y), box(-4.4, -4.4, 4.4, 4.4, 1.2), 0.5, 0.12)
    for x, y in ((-3.6, -3.6), (3.6, -3.6), (-3.6, 3.6), (3.6, 3.6), (0, 3.7), (0, -3.7)):
        flush(p, (x, y, -8.95), (0, 0, 1), 0.34)
    post(p, "Accent", -9.0, -8.3, 3.2)
    # ---- the middle of the engine: crankcase and the chromed gear housing that carries the mast
    p.slab("Detail", frame((0, 0, -8.5), X, Y), box(-3.4, -6.0, 3.4, 6.0, 1.4), 2.2, 0.4)
    spun(
        p,
        "Accent",
        (0, 0, -6.6),
        (0, 0, -1.6),
        [(0, 3.0), (0.1, 3.3), (0.35, 3.3), (0.4, 2.7), (0.75, 2.5), (0.8, 3.0), (0.95, 3.0), (1, 2.3)],
        40,
    )
    for i in range(14):
        a = TAU * i / 14
        flush(p, (math.cos(a) * 2.6, math.sin(a) * 2.6, -1.6), (0, 0, 1), 0.2)
    # ---- the two cylinder banks, leaning out in a V, with cobalt rocker covers
    for s in (1, -1):
        bank = Matrix.Translation((s * 4.5, 0, -5.7)) @ Matrix.Rotation(s * math.radians(38), 4, "Y")
        with p.placed(bank):
            with whole.placed(bank):
                p.slab("Hardware", frame((0, 0, -2.0), X, Y), box(-1.7, -5.9, 1.7, 5.9, 0.6), 2.4, 0.3)
                for z in (-1.3, -0.65, 0.0):  # cooling ribs
                    p.slab("Detail", frame((0, 0, z), X, Y), box(-1.95, -6.15, 1.95, 6.15, 0.7), 0.28, 0.08)
                p.slab("Accent", frame((0, 0, 0.45), X, Y), box(-2.15, -6.3, 2.15, 6.3, 0.8), 0.45, 0.12)
                p.slab("Primary", frame((0, 0, 0.85), X, Y), box(-1.85, -5.9, 1.85, 5.9, 1.2), 1.5, 0.55)
                for x in (-0.62, 0.62):  # the twin stripe
                    whole.slab("Secondary", frame((x, 0, 2.3), X, Y), box(-0.38, -5.3, 0.38, 5.3, 0.15), 0.14, 0.04)
                for y in (-4.7, -1.6, 1.6, 4.7):
                    for x in (-1.45, 1.45):
                        flush(p, (x, y, 2.05), (x * 0.3, 0, 1), 0.27)
                for y in (-3.1, 3.1):  # filler caps
                    spun(p, "Accent", (0, y, 2.3), (0, y, 3.1), [(0, 0.85), (0.6, 0.85), (0.65, 1.0), (1, 0.85)], 16)
                    spun(p, "Red", (0, y, 3.05), (0, y, 3.3), [(0, 0.5), (1, 0.4)], 12)
                for y in (-4.4, -1.5, 1.5, 4.4):  # plugs and their red leads
                    spun(p, "Ivory", (-s * 1.7, y, -0.2), (-s * 2.5, y, 0.2), [(0, 0.35), (0.6, 0.35), (1, 0.22)], 10)
                    pipe(p, "Red", [(-s * 2.45, y, 0.18), (-s * 2.8, y * 0.85, 1.3), (-s * 1.8, y * 0.7, 2.0)], 0.17, 6, 4)
        # exhaust: four primaries out of the bank and down into one fat polished pipe
        for y in (-4.4, -1.5, 1.5, 4.4):
            a = bank @ Vector((s * 1.65, y, -0.55))
            m = Vector((s * 8.7, y - 0.5, -6.4))
            c = Vector((s * 8.1, y - 2.0, -8.3))
            pipe(p, "Accent", [a, a.lerp(m, 0.6), m, c], 0.5, 12, 6)
            spun(p, "Detail", a - Vector((s * 0.1, 0, 0)), a + (m - a).normalized() * 0.4, [(0, 0.85), (1, 0.75)], 8)
        spun(p, "Accent", (s * 8.1, 4.0, -8.3), (s * 8.1, -9.0, -8.3), [(0, 0.4), (0.05, 1.05), (0.2, 1.3), (1, 1.3)], 28)
        vband(p, (s * 8.1, -7.6, -8.3), (0, -1, 0), 1.3)
        pipetip(p, (s * 8.1, -8.9, -8.3), (s * 0.12, -1, 0.02), 7.0, 1.25)
        for y in (2.0, -5.0):  # hangers
            p.slab(
                "Hardware", frame((s * 5.0, y, -8.4), X, Y), box(-2.2 if s > 0 else -2.0, -0.4, 2.0 if s > 0 else 2.2, 0.4, 0.15), 0.55, 0.1
            )
    # ---- front of the engine: pulleys with a belt, a water neck with its hoses
    pulleys = (((0, -7.8), 2.0), ((-3.6, -5.6), 1.15), ((3.6, -5.6), 1.15))
    for (x, z), r in pulleys:
        spun(p, "Accent", (x, 6.0, z), (x, 7.2, z), [(0, r), (0.2, r * 1.08), (0.45, r * 0.8), (0.7, r * 1.08), (1, r * 0.96)], 28)
        spun(p, "Primary", (x, 7.15, z), (x, 7.5, z), [(0, r * 0.6), (1, r * 0.4)], 16)
        flush(p, (x, 7.5, z), (0, 1, 0), 0.34)
    p.loop(
        "Hardware",
        [
            (0, 6.6, -9.95),
            (1.6, 6.6, -9.3),
            (4.4, 6.6, -6.4),
            (4.8, 6.6, -5.0),
            (3.6, 6.6, -4.4),
            (-3.6, 6.6, -4.4),
            (-4.8, 6.6, -5.0),
            (-4.4, 6.6, -6.4),
            (-1.6, 6.6, -9.3),
        ],
        0.26,
        6,
    )
    # velocity stacks in the valley, front and back
    for s in (1, -1):
        for x in (-1.35, 1.35):
            at = Vector((x, s * 4.6, -6.5))
            top = Vector((x * 1.35, s * 5.5, -2.0))
            d = top - at
            spun(p, "Accent", at, top, [(0, 0.75), (0.6, 0.7), (0.85, 0.85), (1, 1.2)], 20)
            spun(p, "Hardware", top - d * 0.1, top + d * 0.005, [(0, 0.95), (1, 0.95)], 20)
            vband(p, at + d * 0.3, d, 0.74)
        anline(p, [(s * 1.6, -5.6, -7.0), (s * 3.4, -7.4, -6.0), (s * 2.6, -6.6, -3.6), (s * 1.4, -3.0, -3.0)], 0.32)

    # ---- the lower swash plate, chrome, on two chrome rams
    zring(p, "Accent", -0.6, 0.05, 1.7, 3.9, 0.14)
    zring(p, "Primary", -0.45, -0.15, 3.8, 4.15, 0.08)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        p.piston(P3(a, 3.6, -2.8), P3(a, 3.4, -0.5), 0.42, 0.45)
        p.slab("Hardware", frame(P3(a, 1.8, -2.9), P3(a, 1), Z), box(0, -0.45, 2.4, 0.35, 0.2), 0.6, 0.12, both=True)

    # ======== everything below spins ========
    f = b.node("fan", soft=0)
    ft = b.node("keepfantext", soft=0)
    post(f, "Accent", -1.6, 7.0, 1.15)
    zring(f, "Accent", 0.2, 0.85, 1.15, 3.6, 0.14)
    boltring(f, (0, 0, 0.88), X, Y, 2.5, 9, 0.2, 0.0, "Hardware")

    def star(r0, r1, wide):
        out = []
        for i in range(3):
            a = TAU * i / 3 + math.pi / 2
            for da, r in ((-wide / r1, r1), (wide / r1, r1), (TAU / 6, r0)):
                out.append((math.cos(a + da) * r, math.sin(a + da) * r))
        return out

    f.slab("Primary", frame((0, 0, HIGH - 1.75), X, Y), star(3.3, 6.6, 1.7), 0.6, 0.18, both=True)
    post(f, "Accent", HIGH - 1.2, HIGH + 1.0, 2.7)
    f.slab("Primary", frame((0, 0, HIGH + 1.0), X, Y), star(3.3, 6.6, 1.7), 0.65, 0.2, both=True)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        for r, da in ((5.6, -0.2), (5.6, 0.2)):
            flush(f, P3(a + da, r, HIGH + 1.68), (0, 0, 1), 0.4)
        # white stripes on the arms of the hub
        for off in (-0.45, 0.45):
            side = P3(a + math.pi / 2, off)
            ft.slab(
                "Secondary",
                frame(side + Vector((0, 0, HIGH + 1.62)), P3(a, 1), P3(a + math.pi / 2, 1)),
                box(2.9, -0.27, 5.0, 0.27, 0.1),
                0.14,
                0.03,
            )
    # the chrome spinner with a cobalt cap
    spun(f, "Accent", (0, 0, HIGH + 1.6), (0, 0, HIGH + 4.2), [(0, 3.0), (0.1, 3.05), (0.35, 2.75), (0.62, 2.05), (0.8, 1.4)], 40)
    spun(f, "Primary", (0, 0, HIGH + 3.65), (0, 0, HIGH + 5.0), [(0, 1.55), (0.35, 1.3), (0.7, 0.8), (1, 0.1)], 32)
    for i in range(12):
        a = TAU * i / 12
        flush(f, P3(a, 2.95, HIGH + 2.05), P3(a, 1, 0.45), 0.18)

    for i in range(3):
        ang = TAU * i / 3 + math.pi / 2
        place = Matrix.Rotation(ang, 4, "Z")
        tilt = Matrix.Translation((0, 0, HIGH)) @ Matrix.Rotation(math.radians(5), 4, "X") @ Matrix.Translation((0, 0, -HIGH))
        with f.placed(place @ tilt):
            with ft.placed(place @ tilt):
                blade(f, ft)
        with f.placed(place):
            z = HIGH
            # the polished sleeve, V-banded to the blade
            spun(f, "Accent", (4.0, 0, z), (9.6, 0, z), [(0, 1.3), (0.2, 1.15), (0.8, 1.15), (1, 1.3)], 24)
            vband(f, (6.0, 0, z), (1, 0, 0), 1.2)
            vband(f, (8.6, 0, z), (1, 0, 0), 1.2)
            # the cobalt cuff over the blade root, drilled
            out = [(9.2, -1.8), (13.4, -2.3), (14.8, -1.0), (14.8, 1.0), (13.4, 2.3), (9.2, 1.8)]
            drilled(f, frame((0, 0, z + 0.55), X, Y), out, [(10.5, 0.0), (12.6, 0.0)], 0.55, "Primary", 0.5)
            f.slab("Primary", frame((0, 0, z - 1.0), X, Y), out, 0.45, 0.12, both=True)
            for x, y in ((9.9, -1.3), (9.9, 1.3), (12.0, -1.6), (12.0, 1.6), (13.9, -0.9), (13.9, 0.9)):
                flush(f, (x, y, z + 1.05), (0, 0, 1), 0.27)
            # pitch horn to the front, its rod down to the swash plate, and the coil-over that damps the blade
            f.slab("Detail", frame((0, 0, z - 0.6), X, Y), [(6.4, 0.8), (7.8, 0.8), (6.0, 3.6), (5.0, 3.6)], 0.6, 0.14)
            coilover(f, (2.6, -4.0, z - 0.1), (10.4, -2.7, z - 0.2), 0.75)
            f.slab("Primary", frame((0, 0, z - 0.75), X, Y), [(1.0, -4.4), (3.3, -4.4), (3.6, -1.0), (1.0, -1.0)], 0.6, 0.14)
        rod(f, place @ Vector((2.9, 1.9, 0.75)), place @ Vector((5.5, 3.25, HIGH - 0.5)), 0.26)
    balance(b, "fan")
    return game(b, light={"Primary": 0.5, "Accent": 0.45, "Secondary": 0.45, "Ivory": 0.45, "Detail": 0.7}, spin=(0, 0))
