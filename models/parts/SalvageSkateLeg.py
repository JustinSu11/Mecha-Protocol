"""Salvage skate leg, "Inline Skate". A leg that is one huge plastic inline skate: a teal hard shell boot with a padded liner,
a hinged ankle cuff with two ratchet buckles, a knee pad, and an aluminium frame with five small truck wheels in one line and a
heel brake that runs hot and throws sparks. The thigh is a skater's shin guard over two salvaged pistons.

The pieces are those of a skate: shell, cuff, liner, cuff and 45 degree buckles, laces, frame, five wheels with bearings, brake
block on its mount (https://www.inlinewarehouse.com/Anatomy_of_an_Urban_Inline_Skate/catpage-URBANAT.html).
The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#11a39c",
    Secondary="#ff6a13",
    Accent="#ff7d1c",
    Hardware="#1a1b20",
    Detail="#bcc5cb",
)
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware", "Secondary", "Accent"))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Detail.Shin": [("shin", ("Detail", "Hardware", "Accent"))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Detail.Foot": [("foot", ("Detail", "Hardware", "Secondary", "Accent"))],
    "Glow.Foot": [("foot", ("Glow",))],
    # Every wheel turns on its own axle, so each one needs a mesh of its own.
    **{f"Accent.Wheels{i}": [(f"wheels{i}", None)] for i in range(1, 6)},
}
GLOW = "#ff9a26"
PLAIN = 9000

# The joints, in studs above the middle of the block. src/shared/LegSkin.luau has the same numbers.
KNEE, ANKLE = 3.0, -13.0
# The wheels: radius, height of the axles and where the five of them sit, front to back.
RADIUS, AXLE = 1.45, -23.5
WHEELS = (6.45, 3.55, 0.65, -2.25, -5.15)

Y_, X_, Z_ = Vector(Y), Vector(X), Vector(Z)


def hot(point, _facing):
    """The brake block is hottest where it drags over the ground."""
    share = max(0.0, min(1.0, (-22.2 - point.z) / 2.4))
    share = min(1.0, 0.35 + 0.75 * share + 0.2 * (flicker(point, 1.3) - 0.5))
    return (min(1, share * 1.2), share * share * 1.1, share**3)


SHADES = {"Glow": hot}


def ccw(points):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(points)[::-1]


def side(p, ch, x0, x1, points, bevel=0.14):
    """A plate seen from the side, from x0 to x1, with a (y, z) outline."""
    p.slab(ch, frame((min(x0, x1), 0, 0), Y, Z), ccw(points), abs(x1 - x0), bevel)


def octagon(z, half, back, front, cut):
    """A level cut through a rounded shell."""
    k = cut
    return [
        (-half + k, back, z),
        (half - k, back, z),
        (half, back + k, z),
        (half, front - k, z),
        (half - k, front, z),
        (-half + k, front, z),
        (-half, front - k, z),
        (-half, back + k, z),
    ]


def tooth_strap(p, z, y, half, out=0.0):
    """A ratchet buckle across the front: a toothed strap, the lever that pulls it, and a screwed anchor on each side."""
    pipe(
        p,
        "Secondary",
        [
            (-half - 0.35, y - 2.6, z),
            (-half, y - 0.7, z),
            (-half * 0.55, y + out, z),
            (half * 0.55, y + out, z),
            (half, y - 0.7, z),
            (half + 0.35, y - 2.6, z),
        ],
        0.62,
        8,
        3,
    )
    for i in range(7):  # the teeth of the ladder
        x = -half * 0.55 + i * 0.36
        p.slab("Hardware", face((x, y + out + 0.5, z), X, Z, (0, 1, 0)), box(-0.1, -0.55, 0.1, 0.55), 0.25, 0.04)
    lever = face((half * 0.3, y + out + 0.55, z), X, Z, (0, 1, 0))
    p.slab("Secondary", lever, [(-1.7, -0.75), (1.0, -1.0), (1.55, 0), (1.0, 1.0), (-1.7, 0.75)], 0.65, 0.2)
    p.slab("Detail", lever @ Matrix.Translation((0, 0, 0.55)), box(-1.2, -0.3, 0.9, 0.3, 0.2), 0.3, 0.08)
    for s in (-1, 1):
        at = Vector((s * (half + 0.45), y - 2.4, z))
        spun(p, "Detail", at - X_ * s * 0.1, at + X_ * s * 0.45, [(0, 0.85), (0.6, 0.85), (1, 0.6)], 14)
        spun(p, "Hardware", at + X_ * s * 0.4, at + X_ * s * 0.62, [(0, 0.4), (1, 0.3)], 6)


def thigh(p):
    # The hip: a steel mounting plate and a fat drum.
    p.slab("Detail", frame((0, 0, 23.9), X, Y), box(-4.6, -4.0, 4.6, 4.0, 1.0), 1.0, 0.25)
    for x in (-3.5, 3.5):
        for y in (-2.9, 2.9):
            p.bolt(frame((x, y, 24.45), X, Y), 0, 0, 0, 0.5, "Hardware")
    lug(p, (-5.0, 0, 21.8), (5.0, 0, 21.8), 2.3)
    # The dark core: a box girder down to the knee.
    p.loft("Hardware", FLAT, [octagon(5.6, 2.0, -2.4, 1.6, 0.6), octagon(20.5, 2.8, -3.0, 2.0, 0.8)])
    # The front guard, a skater's thigh pad of hard plastic, in two overlapping plates with vents and a ridge.
    p.loft(
        "Primary",
        FLAT,
        [
            octagon(12.6, 3.7, 0.6, 3.9, 1.1),
            octagon(14.0, 4.5, 0.4, 4.9, 1.5),
            octagon(18.6, 5.0, 0.2, 5.0, 1.6),
            octagon(20.2, 4.2, 0.0, 3.8, 1.2),
        ],
    )
    p.loft(
        "Primary",
        FLAT,
        [
            octagon(6.2, 2.9, 0.4, 3.0, 0.8),
            octagon(7.2, 3.6, 0.4, 4.0, 1.2),
            octagon(12.0, 4.2, 0.4, 4.5, 1.4),
            octagon(13.4, 3.6, 0.2, 3.6, 1.0),
        ],
    )
    for z, y in ((15.2, 5.0), (16.4, 5.05), (17.6, 5.05)):  # vent slots
        for s in (-1, 1):
            p.slab("Hardware", face((s * 1.9, y - 0.12, z), X, (0, 0, 1), (0, 1, 0)), box(-1.1, -0.28, 1.1, 0.28, 0.25), 0.3, 0.05)
    pipe(p, "Detail", [(0, 4.3, 19.6), (0, 5.2, 18.4), (0, 5.15, 14.2), (0, 4.4, 13.0)], 0.38, 8, 3)
    pipe(p, "Detail", [(0, 3.8, 11.9), (0, 4.65, 10.8), (0, 4.35, 7.6), (0, 3.4, 6.5)], 0.38, 8, 3)
    tooth_strap(p, 9.6, 4.45, 4.15)
    for s in (-1, 1):  # bolted rubbing strips on the flanks of the guard
        side(p, "Hardware", s * 4.75, s * 5.35, [(1.0, 13.8), (3.4, 14.4), (3.6, 18.4), (1.0, 19.2)])
        for z in (14.9, 17.9):
            p.bolt(frame((s * 5.35, 2.3, z), Y_ * s, Z), 0, 0, 0, 0.45, "Detail")
    # The carry loop of the skate, at the back under the hip.
    pipe(p, "Secondary", [(-1.7, -3.0, 20.0), (-1.5, -5.6, 20.4), (0, -6.4, 19.2), (1.5, -5.6, 20.4), (1.7, -3.0, 20.0)], 0.55, 8, 4)
    # Behind: two salvaged pistons from the hip to the knee, and their hoses.
    for s in (-1, 1):
        x = s * 3.3
        a, b, c = Vector((x, -3.0, 20.3)), Vector((x, -3.9, 12.4)), Vector((x * 1.45, -0.3, KNEE + 1.0))
        spun(p, "Detail", a, b, [(0, 0.9), (0.08, 1.35), (0.9, 1.35), (0.93, 1.6), (1, 1.2)], 16)
        pipe(p, "Detail", [b, b.lerp(c, 0.55) + Vector((s * 0.5, -0.8, 0)), c], 0.7, 12, 4)
        spun(p, "Secondary", a.lerp(b, 0.3), a.lerp(b, 0.42), [(0, 1.45), (0.5, 1.6), (1, 1.45)], 16)
        braid(p, [(s * 1.4, -3.0, 19.0), (s * 1.9, -5.0, 15.0), (s * 1.5, -4.0, 8.6), (s * 1.2, -2.2, 6.0)], 0.34, "Hardware", "Hardware")
    # The bracket that holds the knee drum from inside the shin's forks.
    p.loft("Hardware", FLAT, [octagon(KNEE + 0.6, 2.4, -1.6, 1.6, 0.5), octagon(6.4, 2.7, -2.4, 2.0, 0.7)])
    lug(p, (-4.3, 0, KNEE), (4.3, 0, KNEE), 2.4)


def shin(p):
    # Forks that grip the knee drum from outside, and reach down into the cuff.
    for s in (-1, 1):
        side(p, "Detail", s * 4.35, s * 5.15, [(-1.4, -2.8), (1.4, -2.8), (1.7, 3.4), (0.8, 4.7), (-0.8, 4.7), (-1.7, 3.4)], 0.2)
        p.bolt(frame((s * 5.15, 0, KNEE), Y_ * s, Z), 0, 0, 0, 0.75, "Hardware")
    # The padded liner that sticks out of the top of the boot.
    p.loft("Hardware", FLAT, [octagon(-3.0, 3.6, -3.6, 2.8, 1.3), octagon(-0.4, 3.5, -4.0, 2.4, 1.4), octagon(0.4, 2.8, -3.4, 1.8, 1.2)])
    loop = [(math.cos(TAU * i / 16) * 3.3, -0.8 + math.sin(TAU * i / 16) * 3.0, -0.2 - 0.9 * math.sin(TAU * i / 16)) for i in range(17)]
    pipe(p, "Hardware", loop, 0.75, 10, 2)
    # The cuff: a hard shell around the ankle, taller at the back.
    p.loft(
        "Primary",
        FLAT,
        [
            octagon(-11.0, 3.5, -4.6, 3.4, 1.3),
            octagon(-7.6, 3.9, -5.2, 3.3, 1.4),
            octagon(-3.2, 4.45, -5.0, 3.9, 1.6),
            octagon(-1.8, 4.3, -4.8, 3.6, 1.5),
        ],
    )
    p.loft("Hardware", FLAT, [octagon(-2.1, 4.65, -5.2, 4.1, 1.7), octagon(-1.45, 4.55, -5.1, 4.0, 1.7)])
    # The tongue in front, ribbed, and two ratchet buckles over it.
    p.loft("Hardware", FLAT, [octagon(-11.4, 2.2, 2.0, 3.9, 0.7), octagon(-1.0, 2.6, 2.0, 4.3, 0.8)])
    for z in (-2.3, -5.9, -9.6):
        pipe(p, "Detail", [(-1.9, 4.15, z), (0, 4.55, z), (1.9, 4.15, z)], 0.22, 6, 3)
    tooth_strap(p, -4.1, 4.2, 4.1, 0.55)
    tooth_strap(p, -7.9, 3.9, 3.8, 0.55)
    # A spine at the back with three raised ribs, and vents on the flanks.
    side(p, "Primary", -1.3, 1.3, [(-5.0, -11.0), (-4.4, -3.0), (-5.4, -2.4), (-6.0, -5.0), (-6.3, -10.0)], 0.3)
    for z in (-4.6, -6.6, -8.6):
        p.slab("Secondary", face((0, -6.1, z), X, Z, (0, -1, 0)), box(-1.0, -0.4, 1.0, 0.4, 0.25), 0.4, 0.1)
    for s in (-1, 1):
        for i, z in enumerate((-4.4, -5.8, -7.2)):
            side(
                p,
                "Hardware",
                s * 3.9,
                s * (4.4 + 0.1 * (2 - i)),
                [(-3.6, z - 0.35), (-1.0, z + 0.05), (-1.0, z + 0.65), (-3.6, z + 0.25)],
                0.05,
            )
    # The knee pad's hard cap over the knee, with its rivets.
    cap = face((0, 3.1, 2.3), X, (0, -0.1, 1), (0, 1, 0))
    p.slab("Hardware", cap, [(-3.3, -3.6), (3.3, -3.6), (3.9, -0.6), (3.2, 2.9), (-3.2, 2.9), (-3.9, -0.6)], 0.7, 0.25)
    p.slab(
        "Secondary",
        cap @ Matrix.Translation((0, 0, 0.55)),
        [(-2.6, -2.9), (2.6, -2.9), (3.1, -0.5), (2.5, 2.2), (-2.5, 2.2), (-3.1, -0.5)],
        0.85,
        0.4,
    )
    p.slab("Detail", cap @ Matrix.Translation((0, -0.3, 1.3)), box(-1.5, -0.8, 1.5, 0.8, 0.5), 0.35, 0.14)
    for x in (-2.1, 2.1):
        p.bolt(cap, x, 1.3, 1.4, 0.4, "Detail")
        p.bolt(cap, x, -2.0, 1.4, 0.4, "Detail")
    # The cuff's hinge bolts at the ankle: big discs that hold the ankle drum from outside.
    for s in (-1, 1):
        side(p, "Primary", s * 3.7, s * 4.55, [(-2.2, -10.6), (2.2, -10.6), (1.9, -13.4), (0.9, -14.4), (-0.9, -14.4), (-1.9, -13.4)], 0.2)
        spun(p, "Detail", (s * 4.5, 0, ANKLE), (s * 5.2, 0, ANKLE), [(0, 1.8), (0.6, 1.8), (1, 1.4)], 24)
        spun(p, "Secondary", (s * 5.15, 0, ANKLE), (s * 5.55, 0, ANKLE), [(0, 0.95), (0.7, 0.95), (1, 0.7)], 16)
        spun(p, "Hardware", (s * 5.5, 0, ANKLE), (s * 5.75, 0, ANKLE), [(0, 0.42), (1, 0.34)], 6)


def shell_cut(y, half, top):
    """A cross cut through the boot, at y."""
    low = -21.0
    mid = (low + top) / 2
    return [
        (-half * 0.82, y, low),
        (half * 0.82, y, low),
        (half, y, low + 1.0),
        (half, y, mid),
        (half * 0.62, y, top),
        (-half * 0.62, y, top),
        (-half, y, mid),
        (-half, y, low + 1.0),
    ]


def foot(p):
    lug(p, (-3.6, 0, ANKLE), (3.6, 0, ANKLE), 1.75)
    # The boot: heel cup, instep and toe.
    cuts = [
        (-7.2, 3.2, -16.4),
        (-5.8, 4.5, -14.6),
        (-2.6, 5.0, -14.0),
        (0.8, 5.1, -14.8),
        (3.2, 5.0, -16.5),
        (5.8, 4.5, -17.9),
        (7.9, 2.8, -19.2),
    ]
    p.loft("Primary", FLAT, [shell_cut(*c) for c in cuts])
    # The black rubber rim around the sole, and a scuff plate on the toe.
    rim = [
        (-3.0, -7.3),
        (3.0, -7.3),
        (4.8, -5.6),
        (5.2, -2.0),
        (5.2, 2.6),
        (4.6, 5.8),
        (2.7, 7.6),
        (-2.7, 7.6),
        (-4.6, 5.8),
        (-5.2, 2.6),
        (-5.2, -2.0),
        (-4.8, -5.6),
    ]
    pipe(p, "Hardware", [(x, y, -20.5) for x, y in rim + rim[:1]], 0.55, 8, 1)
    p.loft("Detail", FLAT, [shell_cut(6.3, 4.45, -18.0), shell_cut(7.2, 3.75, -18.55), shell_cut(7.99, 2.6, -19.4)])
    # The liner tongue on the instep, laced criss-cross.
    lace = [(0.2, -14.45), (2.2, -15.55), (4.2, -16.9), (5.9, -17.65)]
    for (ya, za), (yb, zb) in zip(lace, lace[1:]):
        for s in (-1, 1):
            pipe(p, "Secondary", [(s * 2.1, ya, za - 0.1), (0, (ya + yb) / 2, (za + zb) / 2 + 0.25), (-s * 2.1, yb, zb - 0.1)], 0.3, 6, 2)
            spun(p, "Detail", (s * 2.3, ya, za - 0.5), (s * 2.3, ya, za + 0.25), [(0, 0.55), (0.7, 0.55), (1, 0.3)], 10)
    # The 45 degree heel buckle that pulls from the ankle over the instep.
    for s in (-1, 1):
        pipe(p, "Secondary", [(s * 4.6, -5.2, -18.2), (s * 5.35, -1.6, -16.6), (s * 3.9, 2.0, -15.0), (0, 2.4, -14.6)], 0.6, 8, 4)
        spun(p, "Detail", (s * 4.4, -5.2, -18.2), (s * 5.3, -5.2, -18.2), [(0, 1.1), (0.6, 1.1), (1, 0.8)], 16)
        spun(p, "Hardware", (s * 5.25, -5.2, -18.2), (s * 5.55, -5.2, -18.2), [(0, 0.5), (1, 0.4)], 6)
    clasp = face((2.0, 2.45, -14.55), X, (0, 1, -0.35), (0, 0.35, 1))
    p.slab("Detail", clasp, box(-1.3, -0.95, 1.3, 0.95, 0.4), 0.6, 0.18)
    p.slab("Secondary", clasp @ Matrix.Translation((-0.3, 0, 0.5)), box(-1.6, -0.55, 0.8, 0.55, 0.3), 0.4, 0.12)
    # The frame: a deck bolted under the boot and two aluminium rails with cut outs, holding the axles.
    p.slab("Detail", frame((0, 0, -21.9), X, Y), box(-2.45, -6.4, 2.45, 7.6, 0.5), 0.95, 0.2)
    for s in (-1, 1):
        # A thin top strip with one finger down to each axle, so that the wheels show between them.
        side(p, "Detail", s * 1.75, s * 2.35, [(-6.6, -22.3), (7.6, -22.3), (7.7, -21.4), (-6.6, -21.4)], 0.14)
        for y in WHEELS:
            side(
                p,
                "Detail",
                s * 1.75,
                s * 2.3,
                [(y - 0.34, AXLE - 0.45), (y + 0.34, AXLE - 0.45), (y + 0.75, -22.1), (y - 0.75, -22.1)],
                0.12,
            )
        side(p, "Hardware", s * 2.3, s * 2.55, [(-6.2, -22.15), (7.3, -22.15), (7.2, -21.65), (-6.1, -21.65)], 0.05)
        for y in WHEELS:
            spun(p, "Hardware", (s * 2.3, y, AXLE), (s * 2.85, y, AXLE), [(0, 0.62), (0.6, 0.62), (1, 0.42)], 6)
        for y in (-5.4, 6.4):  # the screws that hold the frame to the boot
            spun(p, "Detail", (s * 2.3, y, -21.2), (s * 3.1, y, -21.2), [(0, 0.55), (1, 0.4)], 8)
    # The heel brake: a mount that reaches back from the last axle, a black stopper and its hot underside.
    for s in (-1, 1):
        side(p, "Detail", s * 1.85, s * 2.4, [(-5.4, -23.6), (-7.4, -23.2), (-7.6, -21.8), (-5.4, -21.6)], 0.12)
    p.loft("Hardware", FLAT, [octagon(-23.4, 2.6, -8.0, -6.75, 0.35), octagon(-22.0, 2.3, -7.75, -6.7, 0.3)])
    p.loft("Glow", FLAT, [octagon(-24.75, 2.2, -7.7, -6.85, 0.3), octagon(-23.35, 2.55, -7.98, -6.75, 0.35)])


def wheel(p):
    """One small truck wheel around its axle: a lugged black tyre, an orange rim with holes and a steel hub."""
    tyre = [(0, 0.8), (0, 1.16), (0.12, 1.34), (0.3, 1.38), (0.38, 1.22), (0.62, 1.22), (0.7, 1.38), (0.88, 1.34), (1, 1.16), (1, 0.8)]
    spun(p, "Hardware", (-1.5, 0, 0), (1.5, 0, 0), tyre, 24)
    for i in range(10):  # tread lugs, so that rolling shows
        a = TAU * i / 10
        place = Matrix.Rotation(a, 4, "X")
        for s in (-1, 1):
            p.slab("Hardware", place @ frame((s * 0.75, 0, 1.22), X, Y), box(-0.55, -0.24, 0.55, 0.24), 0.23, 0.05)
    for e in (-1, 1):
        spun(p, "Accent", (e * 1.3, 0, 0), (e * 1.64, 0, 0), [(0, 1.14), (0.7, 1.1), (1, 0.85)], 20)
        for i in range(3):
            a = TAU * i / 3
            c = Vector((e * 1.58, math.cos(a) * 0.64, math.sin(a) * 0.64))
            spun(p, "Hardware", c, c + Vector((e * 0.12, 0, 0)), [(0, 0.3), (1, 0.24)], 8)
        spun(p, "Detail", (e * 1.55, 0, 0), (e * 1.72, 0, 0), [(0, 0.26), (1, 0.2)], 6)


def build():
    b = Remake("SalvageSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.1, 0.32), Secondary=(0.1, 0.35), Accent=(0.15, 0.4), Hardware=(0.3, 0.65), Detail=(0.85, 0.28))
    # The wheels turn around x, so both of the other axes get the same squeeze.
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    for i, y in enumerate(WHEELS, 1):
        wheel(b.node(f"wheels{i}", at=(0, y, AXLE)))
    return b
