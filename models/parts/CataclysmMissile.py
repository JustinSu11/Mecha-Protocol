"""Cataclysm missile, "Doomsayer". A piece of a missile field, torn out with its concrete. Six silos stand open around the one big missile, and their lids have come off. y forward, the mech is at -x"""

from kit.remake import linear
from kit.specials import *  # noqa: F403
from mathutils import noise

GRADE = "Cataclysm"
# Where the shots leave: the tip of the big missile in the middle.
MUZZLE = (0, 11.9, 0)
PAINTS = dict(
    Primary="#8f8d82",
    Secondary="#474b45",
    Accent="#e6ae1e",
    Hardware="#17191a",
    Detail="#8b8d86",
    Ivory="#d8d3c0",
    Rock="#77756b",
    Red="#c23a1c",
)
# The six lids float as one piece. The rockets share a mesh with the yellow, so that they stay in the outline from far away.
MESHES = {
    "Primary.HaloA": [("lid*", None), ("keeplid*", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Ivory", "Red"))],
    "Hardware": [("*", ("Hardware", "Rock"))],
    "Detail": [("*", ("Detail", "Secondary"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8a9954"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the silos are from the middle, and where each lid floats and how it is turned.
CELL = 4.15
LIDS = []
# The lids carry more colors than concrete, so the paint of both concrete meshes is as bright as the brightest of them.
TOP = [
    max(shares) for shares in zip(*(linear(PAINTS[color]) for color in ("Primary", "Accent", "Hardware", "Detail", "Rock")), strict=True)
]


def _own(color, much=1.0):
    return tuple(min(1, much * a / b) for a, b in zip(linear(PAINTS[color]), TOP, strict=True))


def _stain(at):
    """Old concrete: soot in soft patches and dark streaks that run along the barrel."""
    patch = 0.5 + 0.9 * noise.noise(at * 0.6) + 0.45 * noise.noise(at * 1.7)
    streak = 0.9 * noise.noise(Vector((at.x * 1.5, at.y * 0.28, at.z * 1.5)))
    return min(1.0, max(0.16, 0.08 + 0.8 * patch + 0.3 * streak))


def _concrete(at, _normal):
    return _own("Primary", _stain(at))


def _lid(at, _normal):
    here = min((back @ at for back in LIDS), key=lambda spot: spot.length)
    x, y, z = here
    far = math.hypot(x, z)
    if (y > 0.61 and far < 0.6) or (-1.3 < y < -0.5 and far < 1.2) or (x > 1.6 and abs(z) < 0.72):
        return _own("Hardware")
    if y > 0.61:
        return _own("Accent", 0.6 + 0.4 * _stain(at * 1.6))
    return _own("Rock" if y < -0.65 else "Primary", _stain(at))


def _light(at):
    """Each silo is brightest around its rocket and dark at its wall. The strokes of the clock are even."""
    steps = [(0.05, 0.12, 0.0), (0.4, 0.8, 0.02), (0.72, 1.0, 0.2)]
    if at.y > 5.75 and math.hypot(at.x, at.z) > 1.8 or at.y < 5.4:
        return steps, 0.8
    spots = [(0, 0)] + [(math.cos(TAU * i / 6) * CELL, math.sin(TAU * i / 6) * CELL) for i in range(6)]
    return steps, 1.25 - 0.75 * min(math.hypot(at.x - x, at.z - z) for x, z in spots)


SHADES = {"Primary": _concrete, "Primary.HaloA": _lid, "Glow": lit(GLOW, _light)}


def build():
    V3 = Vector
    b = Remake("CataclysmMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    h = math.pi / 6
    at = lambda a, r, y: V3((math.cos(a) * r, y, math.sin(a) * r))

    def out(a):
        return V3((math.cos(a), 0, math.sin(a))), V3((-math.sin(a), 0, math.cos(a)))

    def on(a, r, y):
        e, t = out(a)
        return face(e * r + yv(y), t, Y, e)  # u around, v along the barrel, grows outwards

    def hexr(y, r, o=0.0, x=0.0, z=0.0):
        return [(q[0] + x, y, q[1] + z) for q in poly(6, r, o)]

    RING = [TAU * i / 6 for i in range(6)]
    # ---- the block: an iron core with a waist, so that the slabs lie on something
    p.loft(
        "Hardware",
        F,
        [
            hexr(-9.6, 5.0),
            hexr(-9.0, 5.7),
            hexr(-3.1, 5.7),
            hexr(-2.9, 5.2),
            hexr(-2.1, 5.2),
            hexr(-1.9, 5.7),
            hexr(4.9, 6.0),
            hexr(5.4, 5.6),
        ],
    )

    # ---- six silos: a concrete collar with a deep hole, a rocket in it and light around the rocket
    def rocket(q, c, r, y0, y1):
        L = y1 - y0
        yy = lambda k: c + yv(y0 + L * k)
        spun(q, "Ivory", yy(0), yy(0.72), [(0, r * 0.92), (0.04, r), (0.94, r), (1, r * 0.96)], 18)
        spun(
            q,
            "Accent",
            yy(0.72),
            yy(1),
            [(0, r * 0.96), (0.25, r * 0.84), (0.55, r * 0.55), (0.8, r * 0.27), (0.93, r * 0.12), (1, 0.03)],
            18,
        )
        spun(q, "Hardware", yy(0.69), yy(0.73), [(0, r + 0.01), (0.3, r + 0.09), (0.7, r + 0.09), (1, r)], 18)
        spun(q, "Red", yy(0.47), yy(0.53), [(0, r + 0.005), (0.2, r + 0.05), (0.8, r + 0.05), (1, r + 0.005)], 18)

    # The plain model keeps the collars and the lids as they are, or their edges fray.
    collars = b.node("keepcollars", soft=0)
    for i, a in enumerate(RING):
        c = at(a, CELL, 0)
        collars.loft(
            "Primary",
            F,
            [hexr(y, r, h, c.x, c.z) for y, r in ((4.8, 2.3), (7.3, 2.3), (7.75, 2.05), (7.75, 1.72), (7.35, 1.58), (5.2, 1.58))],
        )
        p.loft("Hardware", F, [hexr(y, r, h, c.x, c.z) for y, r in ((6.1, 2.34), (6.15, 2.42), (6.5, 2.42), (6.55, 2.34))], False)
        b.node(f"cell{i}", c + yv(5.6)).turned("Glow", (0, 0, 0), (0, 0.1, 0), [(0, 1.55), (1, 1.5)], 6)
        rocket(p, c, 0.92, 5.5, 9.75)
        for k in range(3):  # guide rails that hold the rocket
            e, t = out(a + math.pi + TAU * k / 3 + math.pi / 3)
            p.slab("Hardware", face(c + e * 0.96 + yv(5.6), t, Y, e), box(-0.1, 0, 0.1, 1.75, 0.04), 0.6, 0.03)
        for k in range(6):  # bolts on the collar
            if k % 2:
                e, t = out(a + TAU * k / 6 + h)
                p.bolt(face(c + e * 1.88 + yv(7.72), e, t, Y), 0, 0, 0, 0.17)
    # ---- the one in the middle is as thick as two and sticks out of the block
    c0 = V3((0, 0, 0))
    collars.loft("Primary", F, [hexr(y, r, h) for y, r in ((4.8, 2.3), (7.9, 2.3), (8.4, 2.05), (8.4, 1.78), (8.0, 1.66), (5.2, 1.66))])
    hoop(p, "Accent", 7.0, 7.45, 1.9, 2.42, 0.08, 6, Matrix.Rotation(h, 4, "Y"))
    b.node("cell6", yv(5.8)).turned("Glow", (0, 0, 0), (0, 0.1, 0), [(0, 1.62), (1, 1.6)], 6)
    rocket(p, c0, 1.22, 5.4, 11.9)
    for k in range(4):
        e, t = out(TAU * k / 4 + math.pi / 4)
        p.slab("Hardware", face(e * 1.24 + yv(5.8), t, Y, e), box(-0.13, 0, 0.13, 2.45, 0.05), 0.34, 0.03)

    # ---- thick slabs of concrete on the sides, with chevrons or the sign of the atom, and an iron corner between them
    def trefoil(q, f, s):
        q.slab("Accent", f, poly(24, 1.5 * s), 0.14, 0.04)
        g = f @ Matrix.Translation((0, 0, 0.14))
        q.slab("Hardware", g, poly(14, 0.27 * s), 0.08, 0.02)
        for k in range(3):
            arc(q, "Hardware", g, 0.45 * s, 1.25 * s, TAU * k / 3 + h, TAU * k / 3 + h + math.pi / 3, -0.02, 0.08, 0.02, 6)

    for i in range(6):
        a = TAU * i / 6 + h
        e, t = out(a)
        for y0, y1, w in ((-9.3, -3.2, 2.55), (-1.8, 4.7, 2.75)):
            L = y1 - y0
            f = on(a, 5.0, y0)
            p.slab(
                "Primary",
                f,
                [(-w + 0.6, 0), (w - 0.5, 0), (w, 0.6), (w, L - 0.7), (w - 0.6, L), (-w + 0.5, L), (-w, L - 0.6), (-w, 0.6)],
                1.3,
                0.28,
            )
            for x in (-1, 1):  # cast steel shoes that clamp the slab
                for v in (0.75, L - 0.75):
                    p.slab(
                        "Secondary",
                        on(a, 6.15, y0) @ Matrix.Translation((x * (w - 0.35), v, 0)),
                        box(-0.42, -0.5, 0.42, 0.5, 0.14),
                        0.32,
                        0.08,
                    )
                    p.bolt(on(a, 6.47, y0), x * (w - 0.35), v, 0, 0.2)
        f = on(a, 6.3, 0)
        if i % 2:
            trefoil(p, f @ Matrix.Translation((0, 1.6, 0)), 1.0)
        else:
            for k in range(3):
                p.slab(
                    "Accent",
                    f,
                    [
                        (-1.75, 0.1 + k * 1.15),
                        (0, 0.1 + k * 1.15 + 1.1),
                        (1.75, 0.1 + k * 1.15),
                        (1.75, 0.1 + k * 1.15 + 0.58),
                        (0, 0.1 + k * 1.15 + 1.68),
                        (-1.75, 0.1 + k * 1.15 + 0.58),
                    ],
                    0.13,
                    0.04,
                )
        if i % 2 == 0:  # a vent with a frame in the rear slab
            p.slab("Hardware", on(a, 6.25, -6.3), box(-1.35, -1.25, 1.35, 1.25, 0.2), 0.22, 0.06)
            for k in range(4):
                p.slab(
                    "Secondary",
                    on(a, 6.42, -6.3) @ Matrix.Translation((0, -0.82 + k * 0.55, 0)) @ Matrix.Rotation(0.5, 4, "X"),
                    box(-1.05, -0.2, 1.05, 0.2, 0.04),
                    0.1,
                    0.03,
                )
        else:  # a hatch with a wheel
            p.slab("Secondary", on(a, 6.25, -6.3), box(-1.3, -1.3, 1.3, 1.3, 0.3), 0.25, 0.08)
            ff = on(a, 6.5, -6.3)
            arc(p, "Accent", ff, 0.72, 0.95, 0, TAU, 0.12, 0.36, 0.06, 18)
            spun(p, "Hardware", ff @ V3((0, 0, 0)), ff @ V3((0, 0, 0.32)), [(0, 0.3), (0.7, 0.3), (1, 0.2)], 10)
            for k in range(3):
                q0 = ff @ V3((0, 0, 0.22))
                q1 = ff @ V3((math.cos(TAU * k / 3) * 0.82, math.sin(TAU * k / 3) * 0.82, 0.22))
                p.horn("Hardware", [q0, q1], [0.09, 0.09], 6)
            for x in (-1, 1):
                for v in (-1, 1):
                    p.bolt(ff, x * 1.05, v * 1.05, 0, 0.13)
        # the strap in the waist, tightened by a turnbuckle
        p.slab("Detail", on(a, 5.0, -2.8), box(-2.7, 0, 2.7, 0.62, 0.1), 0.55, 0.08)
        spun(
            p,
            "Accent" if i % 2 else "Hardware",
            on(a, 5.75, -2.49) @ V3((-0.7, 0, 0)),
            on(a, 5.75, -2.49) @ V3((0.7, 0, 0)),
            [(0, 0.16), (0.12, 0.3), (0.88, 0.3), (1, 0.16)],
            8,
        )
        # iron corners with ribs
        a2 = TAU * i / 6
        e2, t2 = out(a2)
        if i != 3:
            p.horn("Hardware", [e2 * 6.1 + yv(-9.2), e2 * 6.72 + yv(-3), e2 * 6.8 + yv(4.6)], [0.42, 0.52, 0.48], 6)
            for y in (-8.2, -6.4, -4.4, -0.6, 1.4, 3.6):
                p.slab("Secondary", on(a2, 6.5, y - 0.22), box(-0.62, 0, 0.62, 0.44, 0.1), 0.72, 0.08)
            pipe(
                p,
                "Red" if i % 2 else "Detail",
                [
                    at(a2 + 0.13, 6.5, -9.0),
                    at(a2 + 0.13, 7.0, -6.8),
                    at(a2 + 0.13, 7.0, 2.4),
                    at(a2 + 0.12, 6.7, 5.3),
                    at(a2 + 0.1, 6.2, 5.9),
                ],
                0.15,
                8,
                2,
            )
    # ---- the skin of the slabs, fine enough to carry the soot. It has flaked off along its edges
    skin = b.node("keepskin", soft=0)
    dice = random.Random(9)
    for i in range(6):
        for y0, y1, w in ((-9.3, -3.2, 2.55), (-1.8, 4.7, 2.75)):
            f = on(TAU * i / 6 + h, 6.33, y0)
            made = {}
            for u in range(8):
                for v in range(10):
                    edge = 0.16 if u in (0, 7) or v in (0, 9) else 0
                    x, y = (u / 7 * 2 - 1) * (w - 0.55), 0.55 + v / 9 * (y1 - y0 - 1.1)
                    spot = (x + dice.uniform(-edge, edge), y + dice.uniform(-edge, edge), -0.05 if edge else 0)
                    made[u, v] = skin.mesh["Primary"].verts.new(f @ V3(spot))
            for u in range(7):
                for v in range(9):
                    skin.mesh["Primary"].faces.new((made[u, v], made[u + 1, v], made[u + 1, v + 1], made[u, v + 1]))
    # ---- broken concrete at the front with bent rebar
    rr = random.Random(5)
    for i in range(6):
        a = TAU * i / 6 + h
        e, t = out(a)
        rock(p, F, e * 5.55 + yv(5.1), (0.95, 0.9, 0.95), 20 + i, "Primary", 2)
        for k in range(3):
            s = (k - 1) * 0.85
            c1 = e * (5.75 + 0.15 * (k % 2)) + t * s + yv(4.4)
            L = rr.uniform(1.5, 2.6)
            p.horn(
                "Detail",
                [
                    c1,
                    c1 + yv(L * 0.55) + e * 0.1,
                    c1 + yv(L * 0.85) + e * rr.uniform(0.25, 0.6) + t * rr.uniform(-0.4, 0.4),
                    c1 + yv(L) + e * rr.uniform(0.5, 0.85) + t * rr.uniform(-0.7, 0.7),
                ],
                [0.1, 0.1, 0.09, 0.08],
                6,
            )
    # ---- the lids: thick, stepped, with a yellow bar. They breathe in and out in the game
    for i, a in enumerate(RING):
        e, t = out(a)
        tilt = Matrix.Rotation(0.62, 4, V3((math.sin(a), 0, -math.cos(a)))) @ Matrix.Rotation(-a, 4, "Y")
        spot = at(a, CELL + 1.35, 10.35)
        q, plate = (b.node(name, spot, tilt.to_euler(), 0) for name in (f"lid{i}", f"keeplid{i}"))
        LIDS.append((Matrix.Translation(spot) @ tilt).inverted())
        plate.loft(
            "Primary", F, [hexr(y, r, h) for y, r in ((-0.6, 1.4), (-0.46, 1.5), (-0.16, 1.5), (-0.16, 1.92), (0.42, 1.92), (0.6, 1.74))]
        )
        plate.slab("Accent", face((0, 0.56, 0), X, Z, Y), box(-1.5, -0.26, 1.5, 0.26, 0.08), 0.15, 0.04)
        for s in (-1, 1):
            plate.slab("Accent", face((0, 0.56, s * 0.98), X, Z, Y), box(-0.95, -0.16, 0.95, 0.16, 0.05), 0.12, 0.03)
        spun(q, "Hardware", yv(0.55), yv(0.92), [(0, 0.55), (0.55, 0.55), (1, 0.38)], 12)
        spun(q, "Hardware", yv(-0.95), yv(-0.55), [(0, 0.9), (0.4, 1.12), (1, 1.12)], 6)
        spun(q, "Detail", yv(-1.15), yv(-0.9), [(0, 0.3), (0.3, 0.5), (1, 0.5)], 10)
        for s in (-1, 1):
            q.slab("Hardware", face((1.62, -0.1, s * 0.5), Z, Y, X), box(-0.16, -0.35, 0.16, 0.4, 0.06), 0.5, 0.05)  # torn hinges
        for k in range(6):
            q.bolt(face((math.cos(TAU * k / 6) * 1.35, 0.57, math.sin(TAU * k / 6) * 1.35), X, Z, Y), 0, 0, 0, 0.14)
        for k in range(2):  # crumbs that broke off with the lid
            a3 = (1 if k else -1) * 1.0
            rock(q, F, (math.cos(a3) * 1.4, -1.35 - 0.5 * k, math.sin(a3) * 2.0), (0.42 - 0.1 * k, 0.36, 0.38), 60 + i * 2 + k, "Rock", 1)
    # ---- the clock on the front edge: twelve strokes of light
    for i in range(12):
        a = math.pi / 2 - TAU * i / 12
        e, t = out(a)
        r = 6.02 if i % 2 else 5.5
        q = b.node(f"tick{i}")
        q.slab("Glow", on(a, r + 0.72, 5.0 if i % 2 else 4.95), box(-0.16, 0, 0.16, 1.0, 0.05), 0.16, 0.04)
    # ---- behind: six exhausts around the shaft of the hoist, with heat shields and hoses
    spun(p, "Hardware", yv(-12), yv(-9.3), [(0, 2.2), (0.15, 2.9), (0.55, 3.1), (0.66, 5.0), (1, 5.2)], 24)
    hoop(p, "Accent", -11.2, -10.85, 2.6, 3.2, 0.08, 24)
    for i in range(6):
        a = TAU * i / 6 + h
        e, t = out(a)
        c = e * 4.0
        spun(
            p,
            "Detail",
            c + yv(-11.7),
            c + yv(-9.3),
            [(0, 0.72), (0.05, 1.0), (0.18, 0.84), (0.3, 0.72), (0.6, 0.72), (0.7, 0.95), (1, 0.9)],
            14,
        )
        spun(p, "Hardware", c + yv(-11.74), c + yv(-11.3), [(0, 0.7), (0.4, 0.6), (1, 0.3)], 14)
        boltring(p, c + yv(-9.62), X, Z, 0.98, 6, 0.11)
        a = TAU * i / 6
        pipe(p, "Red" if i % 2 else "Detail", [at(a, 3.0, -10.6), at(a, 4.2, -10.9), at(a, 5.2, -10.2), at(a, 5.6, -9.0)], 0.2, 8, 3)
    spun(p, "Secondary", yv(-12), yv(-11.6), [(0, 1.3), (0.4, 1.6), (1, 1.6)], 6)
    # ---- the arm to the mech
    lug(p, (-7.6, -1.8, 0), (-5.6, -1.8, 0), 2.7)
    p.slab("Secondary", face((-5.9, -1.8, 0), Y, Z, (-1, 0, 0)), box(-3.2, -2.4, 3.2, 2.4, 0.8), 0.7, 0.16)
    for y in (-4.4, 0.8):
        for z in (-1.7, 1.7):
            p.bolt(face((-6.6, y, z), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.27)
    chips(p, 40, 3, "Primary", 0.8)
    b.shine = dict(
        Primary=(0.02, 0.92),
        Secondary=(0.6, 0.5),
        Accent=(0.15, 0.6),
        Hardware=(0.6, 0.45),
        Detail=(0.8, 0.4),
        Ivory=(0.1, 0.5),
        Rock=(0.02, 0.95),
        Red=(0.3, 0.4),
    )
    return b
