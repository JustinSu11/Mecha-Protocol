"""Junk skate leg, "Shopping Cart". The thigh is a supermarket cart's wire basket, with its red push handle, child seat flap and
coin lock, over a welded dark tub. The shin is the cart's frame with a red bumper over the knee and a lit price sign hung in front.
The foot is the bottom tray on four swivel casters.

The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#c4271f",
    Secondary="#47545b",
    Accent="#f2b417",
    Hardware="#1c1b1b",
    Detail="#b9c0c2",
)
# The dark drums and tyres share a mesh with a paint channel and are only a darker shade of it.
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary", "Hardware"))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware"))],
    "Detail.Foot": [("foot", ("Detail",))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}
GLOW = "#ffc23a"
PLAIN = 9000

# The joints, in studs above the middle of the block. src/shared/LegSkin.luau has the same numbers.
KNEE, ANKLE = 2.0, -14.0
# The casters: the radius of a tyre, the height of the axles and how far in front of and behind the middle they sit.
RADIUS, AXLE, REACH = 3.6, -21.4, 3.85

# The basket, from its rim down to its floor: height, half width, back, front.
TOP, FLOOR = (19.6, 5.5, -5.6, 6.9), (7.2, 3.7, -3.6, 3.9)


def price(point, _facing):
    """The sign is brightest in the middle, and uneven like an old lamp."""
    share = 0.55 + 0.45 * max(0, 1 - math.hypot(point.x / 3.6, (point.z + 6.4) / 3.2))
    share *= 0.85 + 0.3 * min(1, flicker(point, 0.9))
    return (min(1, share * 1.1), min(1, share), share * 0.8)


SHADES = {"Glow": price}


def basket(u, out=0.0):
    """The four corners of the basket, `u` of the way from the floor to the rim, and `out` studs bigger."""
    z, half, back, front = (a + (b - a) * u for a, b in zip(FLOOR, TOP))
    return [
        Vector((-half - out, back - out, z)),
        Vector((half + out, back - out, z)),
        Vector((half + out, front + out, z)),
        Vector((-half - out, front + out, z)),
    ]


def rail(p, ch, a, b, r, sides=8):
    """A straight bar with a swelling where it is welded on at each end."""
    pipe(p, ch, [a, b], lambda t: r * (1.35 if t < 0.01 or t > 0.99 else 1), sides, 1)


def loop(p, ch, corners, r, sides=8):
    """A bar all the way around, with round corners."""
    points = []
    for i, c in enumerate(corners):
        before, after = corners[i - 1], corners[(i + 1) % 4]
        a, b = c + (before - c).normalized() * 0.9, c + (after - c).normalized() * 0.9
        points += [a, a.lerp(c, 0.55), b.lerp(c, 0.55), b]
    pipe(p, ch, points + [points[0]], r, sides, 1)


def thigh(p):
    # The hip: a steel top plate like a caster's, and a fat drum under it.
    p.slab("Secondary", frame((0, 0, 24.1), X, Y), box(-4.4, -3.6, 4.4, 3.6, 0.8), 0.9, 0.2)
    for x in (-3.4, 3.4):
        for y in (-2.6, 2.6):
            p.bolt(frame((x, y, 24.5), X, Y), 0, 0, 0, 0.5, "Detail")
    lug(p, (-4.6, 0, 22.2), (4.6, 0, 22.2), 2.1)
    spun(p, "Hardware", (0, 0, 22), (0, 0, 18), [(0, 2.4), (0.2, 2.9), (0.8, 2.9), (1, 2.4)], 24)

    # The welded tub inside the basket, so the wires have something dark behind them.
    inner = [basket(u, -0.75) for u in (0.04, 0.5, 0.93)]
    p.loft("Secondary", FLAT, inner)
    for u in (0.3, 0.68):  # two welded straps around the tub
        p.loft("Hardware", FLAT, [basket(u - 0.035, -0.55), basket(u + 0.035, -0.55)])

    # The wire basket: a thick rim, two thinner hoops, the floor frame, and upright wires all round.
    loop(p, "Detail", basket(1.0), 0.55, 10)
    loop(p, "Detail", basket(0.66), 0.27)
    loop(p, "Detail", basket(0.33), 0.27)
    loop(p, "Detail", basket(0.0), 0.45, 10)
    low, high = basket(0.0), basket(1.0)
    for side, count in ((0, 5), (1, 6), (2, 5), (3, 6)):
        for i in range(count):
            t = (i + 0.5) / count
            a, b = low[side].lerp(low[(side + 1) % 4], t), high[side].lerp(high[(side + 1) % 4], t)
            rail(p, "Detail", a, b, 0.24, 6)
    for i in range(4):
        rail(p, "Detail", low[i], high[i], 0.42)

    # A red advertising board clipped to the front wires, with a dark field and two clamps over the hoop.
    front = [basket(u, 0.35) for u in (0.14, 0.62)]
    foot_, head = front[0][3].lerp(front[0][2], 0.5), front[1][3].lerp(front[1][2], 0.5)
    lean = (head - foot_).normalized()
    board = face(foot_.lerp(head, 0.5), X, lean, (0, 1, 0))
    p.slab("Primary", board, [(-2.7, -3.0), (2.7, -3.0), (3.7, 2.7), (-3.7, 2.7)], 0.6, 0.18)
    p.slab("Secondary", board @ Matrix.Translation((0, 0, 0.5)), box(-2.4, -1.9, 2.4, 1.4, 0.6), 0.3, 0.08)
    for z in (-1.1, -0.15, 0.8):
        rail(p, "Detail", board @ Vector((-1.8, z, 0.85)), board @ Vector((1.8, z, 0.85)), 0.22, 6)
    for x in (-2.4, 2.4):
        p.slab("Hardware", board @ Matrix.Translation((x, 2.9, 0.3)), box(-0.45, -0.8, 0.45, 0.8, 0.2), 0.6, 0.12)
        p.bolt(board, x * 0.9, -2.4, 0.6, 0.38, "Detail")

    # Red corner guards on the two front corners of the rim.
    for s in (-1, 1):
        corner = basket(1.0)[2 if s > 0 else 3] - Vector((s * 0.45, 0, 0))
        pipe(
            p,
            "Primary",
            [
                corner + Vector((0, -2.6, 0)),
                corner + Vector((-s * 0.15, -0.6, 0)),
                corner + Vector((-s * 0.9, 0.05, 0)),
                corner + Vector((-s * 2.8, 0.1, 0)),
            ],
            0.95,
            12,
            4,
        )

    # The push handle: two arms reach back from the rim and carry the red grip.
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 5.2, -5.4, 19.6), (s * 5.0, -6.6, 20.4), (s * 4.9, -7.0, 21.6)], 0.45, 10, 4)
        spun(p, "Primary", (s * 3.9, -7.0, 21.6), (s * 6.0, -7.0, 21.6), [(0, 0.8), (0.3, 1.0), (0.85, 1.0), (1, 0.7)][::1], 18)
    rail(p, "Detail", (-4.2, -7.0, 21.6), (4.2, -7.0, 21.6), 0.45, 10)
    spun(p, "Primary", (-3.3, -7.0, 21.6), (3.3, -7.0, 21.6), [(0, 0.55), (0.04, 0.95), (0.96, 0.95), (1, 0.55)], 20)
    for x in (-2.0, 0, 2.0):  # grip rings
        spun(p, "Hardware", (x - 0.15, -7.0, 21.6), (x + 0.15, -7.0, 21.6), [(0, 0.9), (0.5, 1.03), (1, 0.9)], 20)

    # The coin lock under the handle, with its slot and a little chain that hangs down.
    p.slab("Secondary", frame((2.6, -6.75, 20.0), X, Z), box(-0.9, -0.85, 0.9, 0.85, 0.3), 0.8, 0.18)
    p.slab("Hardware", frame((2.6, -7.2, 20.1), X, Z), box(-0.14, -0.45, 0.14, 0.45), 0.2, 0.03)
    for i in range(6):
        c = Vector((3.2 + 0.1 * i, -7.0, 18.9 - 0.62 * i))
        pipe(
            p,
            "Detail",
            [
                c
                + Vector(
                    (
                        math.cos(a) * 0.22 * (i % 2),
                        math.sin(a) * 0.22 * (1 - i % 2),
                        math.sin(a) * 0.4 * (i % 2) + math.cos(a) * 0.4 * (1 - i % 2),
                    )
                )
                for a in [TAU * k / 8 for k in range(9)]
            ],
            0.09,
            5,
            1,
        )

    # The child seat flap folded up on the back, red plastic with two leg holes.
    lean = Vector((0, TOP[2] - FLOOR[2], TOP[0] - FLOOR[0])).normalized()
    mid = Vector((0, -5.2, 15.0))
    back = face(mid, X, lean, (0, -1, 0))
    p.slab("Primary", back, box(-3.9, -3.2, 3.9, 3.3, 0.9), 0.6, 0.18)
    out = (back.to_3x3() @ Vector(Z)).normalized()
    for s in (-1, 1):
        hole = face(mid + out * 0.5 + Vector((s * 1.75, 0, 0)) - lean * 0.7, X, lean, out)
        p.slab("Hardware", hole, box(-1.15, -1.6, 1.15, 1.3, 0.8), 0.22, 0.05)
    for x in (-3.0, 0, 3.0):
        p.bolt(back, x, 2.4, 0.55, 0.36, "Detail")
    pipe(
        p,
        "Hardware",
        [mid + out * 0.8 + Vector((-3.6, 0, 1.5)), mid + out * 1.0 + Vector((0, 0, 1.2)), mid + out * 0.8 + Vector((3.6, 0, 1.5))],
        0.2,
        8,
        4,
    )

    # Under the basket: its floor plate, the two frame tubes down to the knee, and a gas strut between them.
    p.loft(
        "Secondary",
        FLAT,
        [
            poly_at(6.2, [(-3.3, -3.2), (3.3, -3.2), (3.3, 3.4), (-3.3, 3.4)]),
            poly_at(7.3, [(-3.9, -3.8), (3.9, -3.8), (3.9, 4.1), (-3.9, 4.1)]),
        ],
    )
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 3.0, 2.4, 6.6), (s * 4.5, 1.9, 4.9), (s * 5.15, 0.4, 3.0), (s * 5.15, 0, KNEE)], 0.55, 10, 4)
        pipe(p, "Detail", [(s * 3.0, -2.4, 6.6), (s * 4.5, -1.9, 4.9), (s * 5.15, -0.4, 3.0), (s * 5.15, 0, KNEE)], 0.55, 10, 4)
        spun(p, "Hardware", (s * 4.6, 0, KNEE), (s * 5.35, 0, KNEE), [(0, 1.5), (0.7, 1.5), (1, 1.1)], 20)
        p.bolt(frame((s * 5.35, 0, KNEE), Y_ * s, Z), 0, 0, 0, 0.6, "Detail")
    spun(p, "Secondary", (0, 0, 6.4), (0, 0, 4.0), [(0, 1.7), (0.15, 2.0), (0.85, 2.0), (1, 1.5)], 20)
    spun(p, "Detail", (0, 0, 4.2), (0, 0, KNEE + 0.8), [(0, 0.9), (1, 0.9)], 14)
    # Two hoses run from under the basket to the knee, and clamps hold the tubes.
    for s in (-1, 1):
        braid(
            p, [(s * 1.6, -2.8, 6.2), (s * 3.2, -3.6, 4.8), (s * 2.6, -2.4, 3.0), (s * 2.0, -1.4, KNEE + 1.0)], 0.34, "Hardware", "Hardware"
        )
        for y in (-1.7, 1.7):
            spun(p, "Secondary", (s * 4.6, y, 4.4), (s * 4.95, y * 0.93, 5.5), [(0, 0.8), (0.5, 0.92), (1, 0.8)], 12)
    # The knee drum. The shin turns around it.
    lug(p, (-4.6, 0, KNEE), (4.6, 0, KNEE), 2.35)


def shin(p):
    # Forks that hold the knee drum from outside, inside the thigh's tubes.
    for s in (-1, 1):
        side = frame((s * 3.3, 0, 0), Y_ * s, Z)
        p.slab(
            "Secondary",
            side,
            [(s * y, z) for y, z in ((-1.3, -3.4), (1.3, -3.4), (1.6, 1.4), (0.8, 2.9), (-0.8, 2.9), (-1.6, 1.4))][::s],
            0.75,
            0.2,
        )
        spun(p, "Detail", (s * 3.5, 0, KNEE), (s * 4.0, 0, KNEE), [(0, 0.9), (1, 0.7)], 8)
    # The dark core of the shin: a welded post with ribs.
    post = [(-2.6, -2.0), (2.6, -2.0), (2.9, 0.4), (1.9, 1.9), (-1.9, 1.9), (-2.9, 0.4)]
    p.loft(
        "Secondary",
        FLAT,
        [
            poly_at(-11.6, [(x * 0.75, y * 0.85) for x, y in post]),
            poly_at(-7.0, [(x * 0.95, y) for x, y in post]),
            poly_at(-1.4, post),
            poly_at(-0.5, [(x * 0.8, y * 0.75) for x, y in post]),
        ],
    )
    for z in (-2.6, -10.2):
        p.loft(
            "Hardware",
            FLAT,
            [poly_at(z - 0.3, [(x * 1.08, y * 1.14) for x, y in post]), poly_at(z + 0.3, [(x * 1.08, y * 1.14) for x, y in post])],
        )

    # The cart's frame: two fat tubes down the sides to the ankle, with cross bars and the low rack at the back.
    for s in (-1, 1):
        pipe(p, "Detail", [(s * 3.5, 0.6, -1.6), (s * 4.3, 2.0, -4.6), (s * 4.3, -0.6, -10.6), (s * 3.9, 0, ANKLE)], 0.62, 12, 5)
        pipe(p, "Detail", [(s * 3.2, -1.2, -2.0), (s * 3.6, -3.6, -5.6), (s * 3.6, -2.6, -10.8), (s * 3.8, -0.2, -12.4)], 0.4, 8, 5)
        spun(p, "Hardware", (s * 3.3, 0, ANKLE), (s * 4.7, 0, ANKLE), [(0, 1.2), (0.7, 1.2), (1, 0.85)], 18)
        p.bolt(frame((s * 4.7, 0, ANKLE), Y_ * s, Z), 0, 0, 0, 0.5, "Detail")
    for z, y in ((-5.6, -3.6), (-8.4, -3.2)):
        rail(p, "Detail", (-3.6, y, z), (3.6, y, z), 0.3)
    for x in (-1.8, 0, 1.8):
        rail(p, "Detail", (x, -3.6, -5.6), (x, -2.75, -10.4), 0.2, 6)
    # Bolted guards down both sides of the shin, cut from the cart's red side bumpers, with a steel trim.
    for s in (-1, 1):
        side = frame((s * 4.7, 0, 0), Y_ * s, Z)
        guard = [(s * y, z) for y, z in ((-1.7, -10.6), (1.0, -11.0), (2.6, -6.0), (1.9, -2.4), (-1.4, -2.0), (-2.6, -6.2))][::s]
        p.slab("Primary", side, guard, 0.75, 0.28)
        p.slab(
            "Secondary",
            side @ Matrix.Translation((0, 0, 0.6)),
            [(s * y, z) for y, z in ((-0.9, -9.4), (0.5, -9.6), (1.5, -5.8), (0.9, -3.6), (-0.7, -3.4), (-1.5, -6.2))][::s],
            0.3,
            0.08,
        )
        for z in (-8.6, -6.6, -4.6):
            rail(p, "Detail", (s * 5.55, -0.8, z), (s * 5.55, 0.7, z), 0.24, 6)
    # A hose from the knee to the ankle.
    braid(p, [(1.2, -2.0, -1.2), (2.2, -3.2, -3.4), (1.6, -2.4, -9.0), (0.8, -1.7, -11.2)], 0.32, "Hardware", "Hardware")

    # The red plastic bumper over the knee, with a chrome strip and two screws.
    knee = face((0, 3.0, -0.9), X, (0, -0.18, 1), (0, 1, 0))
    p.slab("Primary", knee, [(-3.6, -1.7), (3.6, -1.7), (4.0, 0.3), (2.7, 2.2), (-2.7, 2.2), (-4.0, 0.3)], 1.0, 0.35)
    p.slab("Primary", knee @ Matrix.Translation((0, 0, 0.9)), box(-2.6, -0.9, 2.6, 0.9, 0.5), 0.45, 0.16)
    for x in (-3.1, 3.1):
        p.bolt(knee, x, -0.6, 0.9, 0.45, "Detail")

    # The price sign, hung in front on two rings: a yellow star-edged card, a lit face and black figures.
    at = Vector((0, 4.8, -6.5))
    card = face(at, X, Z, (0, 1, 0))
    star = [(math.cos(TAU * i / 32) * (5.0 if i % 2 else 5.8), math.sin(TAU * i / 32) * (3.8 if i % 2 else 4.45)) for i in range(32)]
    p.slab("Accent", card, star, 0.7, 0.15)
    p.slab("Glow", face(at + Y_ * 0.55, X, Z, (0, 1, 0)), box(-4.0, -2.75, 4.0, 2.75, 0.8), 0.3, 0.06)
    loop(p, "Hardware", [at + Vector((x, 0.9, z)) for x, z in ((-4.1, -2.85), (4.1, -2.85), (4.1, 2.85), (-4.1, 2.85))], 0.24, 6)
    for x in (-2.6, 2.6):
        pipe(p, "Detail", [at + Vector((x, 0.0, 3.8)), at + Vector((x, -0.4, 4.4)), Vector((x, 2.6, -1.9))], 0.2, 8, 4)

    # "99" in seven-segment bars, and a small raised "c". The front is seen from +y, so left is +x.
    def bar(x0, z0, x1, z1):
        p.slab(
            "Hardware",
            face(at + Vector((0, 0.95, 0)), -Vector(X), Z, (0, 1, 0)),
            box(x0 * 1.15, z0 * 1.2, x1 * 1.15, z1 * 1.2, 0.1),
            0.22,
            0.04,
        )

    for left in (-2.9, -0.7):
        bar(left, 1.25, left + 1.7, 1.7)
        bar(left, -0.2, left + 1.7, 0.25)
        bar(left, -1.7, left + 1.7, -1.25)
        bar(left, 0.0, left + 0.45, 1.7)
        bar(left + 1.25, -1.7, left + 1.7, 1.7)
    for x0, z0, x1, z1 in ((1.7, 1.25, 2.9, 1.65), (1.7, 0.1, 2.9, 0.5), (1.7, 0.1, 2.1, 1.65)):
        bar(x0, z0, x1, z1)

    # The ankle drum. The foot turns around it.
    lug(p, (-3.3, 0, ANKLE), (3.3, 0, ANKLE), 1.7)


def foot(p):
    deck = [(-4.3, -7.25), (4.3, -7.25), (5.2, -5.8), (5.2, 5.8), (4.0, 7.25), (-4.0, 7.25), (-5.2, 5.8), (-5.2, -5.8)]
    p.slab("Secondary", frame((0, 0, -16.45), X, Y), deck, 0.8, 0.22)
    # The bumper around the bottom tray.
    pipe(p, "Primary", [(x * 1.02, y * 1.02, -16.1) for x, y in deck + deck[:1]], 0.55, 10, 1)
    for x in (-3.3, -1.1, 1.1, 3.3):  # the wires of the tray
        for a, b in ((-6.8, -2.6), (2.6, 6.8)):
            rail(p, "Detail", (x, a, -15.55), (x, b, -15.55), 0.22, 6)
    for y in (-6.8, -2.6, 2.6, 6.8):
        rail(p, "Detail", (-4.3, y, -15.55), (4.3, y, -15.55), 0.3)
    # The ankle block: two cheeks that hold the drum from outside, and a bridge between them.
    p.slab("Secondary", frame((0, 0, -15.3), X, Y), box(-3.6, -2.3, 3.6, 2.3, 0.7), 0.9, 0.2)
    for s in (-1, 1):
        cheek = frame((s * 5.0, 0, 0), Y_ * s, Z)
        p.slab(
            "Secondary",
            cheek,
            [(s * y, z) for y, z in ((-2.3, -16.0), (2.3, -16.0), (1.2, -13.4), (0.6, -12.9), (-0.6, -12.9), (-1.2, -13.4))][::s],
            0.6,
            0.18,
        )
        spun(p, "Detail", (s * 5.2, 0, ANKLE), (s * 5.75, 0, ANKLE), [(0, 0.7), (1, 0.55)], 6)
    # The four casters: a swivel bearing ahead of each axle, and two fork blades that trail back down to it.
    for y in (REACH, -REACH):
        for s in (-1, 1):
            x = s * 3.3
            top = Vector((x, y + 0.9, -16.8))
            spun(p, "Hardware", top + Vector((0, 0, 0.1)), top - Vector((0, 0, 0.55)), [(0, 1.25), (0.5, 1.45), (1, 1.15)], 20)
            spun(p, "Detail", top - Vector((0, 0, 0.12)), top - Vector((0, 0, 0.34)), [(0, 1.5), (0.5, 1.6), (1, 1.5)], 20)
            for k in (-1, 1):
                blade = frame((x + k * 1.2, 0, 0), Y, Z)
                p.slab(
                    "Detail",
                    blade,
                    [(y - 0.9, AXLE), (y - 0.5, AXLE - 0.9), (y + 0.7, AXLE - 0.6), (y + 1.9, -17.2), (y + 0.2, -17.2)],
                    0.36,
                    0.1,
                )
                spun(p, "Hardware", (x + k * 1.3, y, AXLE), (x + k * 1.75, y, AXLE), [(0, 0.75), (1, 0.55)], 6)


def wheels(p):
    """A pair of casters on one axle, built around it."""
    for s in (-1, 1):
        x = s * 3.3
        tyre = [
            (0, 2.3),
            (0, 3.15),
            (0.14, 3.48),
            (0.34, 3.6),
            (0.43, 3.36),
            (0.57, 3.36),
            (0.66, 3.6),
            (0.86, 3.48),
            (1, 3.15),
            (1, 2.3),
            (0.8, 2.0),
            (0.2, 2.0),
            (0, 2.3),
        ]
        spun(p, "Hardware", (x - 0.95, 0, 0), (x + 0.95, 0, 0), tyre, 36)
        spun(p, "Accent", (x - 0.8, 0, 0), (x + 0.8, 0, 0), [(0, 1.9), (0.08, 2.4), (0.2, 2.2), (0.8, 2.2), (0.92, 2.4), (1, 1.9)], 28)
        for e in (-1, 1):
            for i in range(5):  # holes in the hub, so that turning shows
                a = TAU * i / 5
                c = Vector((x + e * 0.72, math.cos(a) * 1.35, math.sin(a) * 1.35))
                spun(p, "Hardware", c, c + Vector((e * 0.2, 0, 0)), [(0, 0.48), (1, 0.4)], 10)
    spun(p, "Hardware", (-3.3, 0, 0), (3.3, 0, 0), [(0, 0.55), (1, 0.55)], 12)


Y_ = Vector(Y)


def build():
    b = Remake("JunkSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.1, 0.4), Secondary=(0.45, 0.55), Accent=(0.15, 0.45), Hardware=(0.3, 0.7), Detail=(0.85, 0.28))
    # The wheels turn around x, so both of the other axes get the same squeeze.
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    wheels(b.node("wheels1", at=(0, REACH, AXLE)))
    wheels(b.node("wheels2", at=(0, -REACH, AXLE)))
    return b
