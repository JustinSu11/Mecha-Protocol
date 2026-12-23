"""Salvage skate leg, "Inline Skate". A huge, much repaired plastic inline skate: a teal boot with a padded laced liner, big
ratchet buckles, stickers, tape and cracks, on five large orange wheels that stand by turns left and right of the frame. The shin
is open: a fat spring around a hot core, with a glowing brake shoe behind it that throws sparks. The thigh is a skater's pad.

The pieces are those of a skate: shell, cuff, liner, 45 degree buckle, laces, frame, wheels with bearings, brake
(https://www.inlinewarehouse.com/Anatomy_of_an_Urban_Inline_Skate/catpage-URBANAT.html).
The knee and the ankle turn around the drums at KNEE and ANKLE. No piece reaches across its drum, so the leg can bend."""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#11a39c",
    Secondary="#ff6a13",
    Accent="#ff7d1c",
    Hardware="#1a1b20",
    Detail="#bcc5cb",
    Red="#d5202c",
    Ivory="#efe9d8",
)
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware", "Secondary", "Accent", "Red", "Ivory"))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Detail.Shin": [("shin", ("Detail", "Hardware", "Secondary", "Accent", "Red", "Ivory"))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Detail.Foot": [("foot", ("Detail", "Hardware", "Secondary", "Accent", "Red", "Ivory"))],
    # Every wheel turns on its own axle, so each one needs a mesh of its own.
    **{f"Accent.Wheels{i}": [(f"wheels{i}", None)] for i in range(1, 6)},
}
GLOW = "#ff9a26"
PLAIN = 9000

# The joints, in studs above the middle of the block. src/shared/LegSkin.luau has the same numbers.
KNEE, ANKLE = 3.0, -13.0
# The wheels: radius, height of the axles and where the five of them sit, front to back. They stand by turns left and right
# of the frame, so that each can be far larger than five in one line.
RADIUS, AXLE = 2.3, -22.65
WHEELS = (5.55, 2.775, 0.0, -2.775, -5.55)
ASIDE = 1.75

Y_, X_, Z_ = Vector(Y), Vector(X), Vector(Z)


def hot(point, _facing):
    """The core behind the spring is hottest in its middle."""
    share = max(0.0, 1.0 - abs(point.z + 5.0) / 7.0)
    share = min(1.0, 0.4 + 0.6 * share + 0.3 * (flicker(point, 1.3) - 0.5))
    return (min(1, share * 1.3), share * share * 0.95, share**3 * 0.7)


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
    sticker(p, (2.6, 5.05, 18.8), X, Z, (0, 1, 0), 1.05, "Red")
    tape(p, (-2.2, 5.15, 16.2), (1, 0, 0.55), (-0.55, 0, 1), (0, 1, 0), 2.2, 0.65)
    tape(p, (1.8, 4.6, 7.9), (1, 0, -0.35), (0.35, 0, 1), (0, 1, 0), 1.8, 0.55)
    crack(p, [(-3.6, 4.6, 12.9), (-2.4, 4.75, 12.0), (-2.9, 4.7, 11.2), (-1.8, 4.55, 10.4)])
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


def tape(p, at, right, up, out, w, h):
    """A strip of silver repair tape with ragged ends."""
    f = face(at, right, up, out)
    p.slab(
        "Detail",
        f,
        ccw([(-w, -h), (-w * 0.35, -h * 0.8), (w, -h), (w * 0.86, -h * 0.2), (w, h), (-w * 0.3, h * 0.82), (-w, h), (-w * 0.86, 0.1)]),
        0.2,
        0.04,
    )


def sticker(p, at, right, up, out, r, ch, points=5):
    f = face(at, right, up, out)
    p.slab("Ivory", f, ccw([(math.cos(TAU * i / 12) * r * 1.25, math.sin(TAU * i / 12) * r * 1.25) for i in range(12)]), 0.16, 0.03)
    star = [
        (
            math.sin(TAU * i / (points * 2)) * (r if i % 2 == 0 else r * 0.45),
            math.cos(TAU * i / (points * 2)) * (r if i % 2 == 0 else r * 0.45),
        )
        for i in range(points * 2)
    ]
    p.slab(ch, f @ Matrix.Translation((0, 0, 0.14)), ccw(star), 0.16, 0.02)


def crack(p, points):
    pipe(p, "Hardware", points, 0.13, 5, 1)


def shin(p):
    """An open shin: a fat orange spring around a hot core, a brake shoe behind it, and a low cuff with a big buckle."""
    for s in (-1, 1):
        side(p, "Detail", s * 4.35, s * 5.15, [(-1.4, -2.8), (1.4, -2.8), (1.7, 3.4), (0.8, 4.7), (-0.8, 4.7), (-1.7, 3.4)], 0.2)
        p.bolt(frame((s * 5.15, 0, KNEE), Y_ * s, Z), 0, 0, 0, 0.75, "Hardware")
        # A thin stay down each side to the cuff, so that the spring shows between them.
        side(p, "Detail", s * 4.2, s * 4.8, [(-1.0, -9.2), (1.0, -9.2), (1.0, 1.0), (-1.0, 1.0)], 0.15)
        for z in (-1.6, -4.4, -7.2):
            spun(p, "Hardware", (s * 4.75, 0, z), (s * 5.15, 0, z), [(0, 0.55), (1, 0.4)], 8)
    # The knee pad over the knee: a hard cap with a red star sticker and a taped crack.
    cap = face((0, 3.0, 2.2), X, (0, -0.1, 1), (0, 1, 0))
    p.slab("Primary", cap, [(-3.5, -2.8), (3.5, -2.8), (4.2, 0.0), (3.2, 3.2), (-3.2, 3.2), (-4.2, 0.0)], 1.0, 0.4)
    p.slab(
        "Hardware",
        cap @ Matrix.Translation((0, 0, 0.8)),
        [(-2.6, -2.0), (2.6, -2.0), (3.1, 0.0), (2.4, 2.3), (-2.4, 2.3), (-3.1, 0.0)],
        0.6,
        0.25,
    )
    sticker(p, cap @ Vector((-0.7, 0.2, 1.45)), X, (0, -0.1, 1), (0, 1, 0), 1.25, "Red")
    tape(p, cap @ Vector((1.7, -0.8, 1.5)), (1, 0, 0.6), (-0.6, 0, 1), (0, 1, 0), 1.6, 0.55)
    # The spring and the hot core inside it, between two steel seats.
    for z, t in ((-0.4, 1), (-9.6, -1)):
        spun(p, "Detail", (0, 0, z - 0.5), (0, 0, z + 0.5), [(0, 3.3), (0.3, 3.9), (0.7, 3.9), (1, 3.3)], 24)
    spun(p, "Glow", (0, 0, -9.2), (0, 0, -0.8), [(0, 1.7), (0.15, 2.0), (0.5, 1.6), (0.85, 2.0), (1, 1.7)], 18)
    coil(p, "Secondary", (0, 0, -8.9), (0, 0, -1.1), 3.1, 4.5, 0.6, 8, 20)
    lug(p, (-3.0, 0, KNEE - 1.6), (3.0, 0, KNEE - 1.6), 1.1)
    # The brake behind: an arm from the knee and a glowing shoe in a black holder.
    pipe(p, "Detail", [(0, -1.6, 1.4), (0, -4.6, 0.0), (0, -5.0, -2.6)], 0.6, 8, 3)
    p.slab("Hardware", face((0, -4.6, -4.2), X, Z, (0, -1, 0)), box(-2.0, -1.8, 2.0, 1.8, 0.5), 0.9, 0.2)
    p.slab("Glow", face((0, -5.4, -4.4), X, Z, (0, -1, 0)), box(-1.3, -1.1, 1.3, 1.1, 0.35), 0.6, 0.15)
    for x in (-1.6, 1.6):
        p.bolt(face((x, -5.45, -2.8), X, Z, (0, -1, 0)), 0, 0, 0, 0.35, "Detail")
    # The low cuff with the padded liner standing out of it, and a big ratchet buckle.
    p.loft("Hardware", FLAT, [octagon(-11.0, 3.6, -4.0, 3.2, 1.3), octagon(-9.4, 4.2, -4.6, 3.6, 1.5), octagon(-8.8, 3.6, -4.0, 3.0, 1.3)])
    p.loft("Primary", FLAT, [octagon(-13.2, 3.3, -3.4, 3.2, 1.2), octagon(-12.2, 3.9, -4.4, 3.9, 1.4), octagon(-10.4, 4.5, -4.8, 4.2, 1.6)])
    tooth_strap(p, -11.3, 4.25, 4.3, 0.6)
    for s in (-1, 1):
        side(p, "Primary", s * 3.7, s * 4.55, [(-2.2, -10.6), (2.2, -10.6), (1.9, -13.4), (0.9, -14.4), (-0.9, -14.4), (-1.9, -13.4)], 0.2)
        spun(p, "Detail", (s * 4.5, 0, ANKLE), (s * 5.2, 0, ANKLE), [(0, 1.8), (0.6, 1.8), (1, 1.4)], 24)
        spun(p, "Secondary", (s * 5.15, 0, ANKLE), (s * 5.55, 0, ANKLE), [(0, 0.95), (0.7, 0.95), (1, 0.7)], 16)
        spun(p, "Hardware", (s * 5.5, 0, ANKLE), (s * 5.75, 0, ANKLE), [(0, 0.42), (1, 0.34)], 6)


def shell_cut(y, half, top):
    """A cross cut through the boot, at y."""
    low = -19.6
    mid = (low + top) / 2
    return [
        (-half * 0.82, y, low),
        (half * 0.82, y, low),
        (half, y, low + 0.8),
        (half, y, mid),
        (half * 0.62, y, top),
        (-half * 0.62, y, top),
        (-half, y, mid),
        (-half, y, low + 0.8),
    ]


def foot(p):
    lug(p, (-3.6, 0, ANKLE), (3.6, 0, ANKLE), 1.75)
    cuts = [
        (-7.3, 3.3, -15.4),
        (-5.8, 4.5, -13.8),
        (-2.6, 4.9, -13.5),
        (0.8, 4.9, -14.2),
        (3.2, 4.8, -15.6),
        (5.8, 4.4, -16.8),
        (7.9, 2.8, -18.0),
    ]
    p.loft("Primary", FLAT, [shell_cut(*c) for c in cuts])
    rim = [
        (-3.0, -7.4),
        (3.0, -7.4),
        (4.8, -5.6),
        (5.2, -2.0),
        (5.2, 2.6),
        (4.6, 5.8),
        (2.7, 7.7),
        (-2.7, 7.7),
        (-4.6, 5.8),
        (-5.2, 2.6),
        (-5.2, -2.0),
        (-4.8, -5.6),
    ]
    pipe(p, "Hardware", [(x, y, -19.2) for x, y in rim + rim[:1]], 0.55, 8, 1)
    p.loft("Detail", FLAT, [shell_cut(6.3, 4.45, -16.9), shell_cut(7.99, 2.7, -18.1)])
    # The liner tongue up the instep, black and padded, with thick orange laces criss-cross over it.
    lace = [(-0.2, -13.6), (1.9, -14.5), (4.0, -15.6), (5.9, -16.55)]
    tongue = [(0, y, z) for y, z in lace]
    p.loft("Hardware", FLAT, [[(-2.3, y, z - 0.5), (2.3, y, z - 0.5), (1.9, y, z + 0.4), (-1.9, y, z + 0.4)] for y, z in lace])
    for (ya, za), (yb, zb) in zip(lace, lace[1:]):
        for s in (-1, 1):
            pipe(p, "Secondary", [(s * 2.3, ya, za), (0, (ya + yb) / 2, (za + zb) / 2 + 0.75), (-s * 2.3, yb, zb)], 0.36, 6, 2)
            spun(p, "Detail", (s * 2.4, ya, za - 0.4), (s * 2.4, ya, za + 0.45), [(0, 0.6), (0.7, 0.6), (1, 0.3)], 10)
    for s in (-1, 1):
        # A big 45 degree heel buckle: a fat strap, its anchor disc and a red lever.
        pipe(p, "Hardware", [(s * 4.7, -5.4, -17.6), (s * 5.3, -2.0, -15.8), (s * 4.0, 1.4, -14.2), (0, 2.0, -13.9)], 0.85, 8, 4)
        spun(p, "Detail", (s * 4.4, -5.4, -17.6), (s * 5.5, -5.4, -17.6), [(0, 1.5), (0.6, 1.5), (1, 1.0)], 16)
        spun(p, "Secondary", (s * 5.4, -5.4, -17.6), (s * 5.8, -5.4, -17.6), [(0, 0.7), (1, 0.5)], 8)
        lever = face((s * 5.15, -1.6, -15.7), (0, s, s * 0.5), (0, -0.5, 1), (s, 0, 0))
        p.slab("Red", lever, [(-1.8, -0.8), (1.3, -1.0), (1.9, 0), (1.3, 1.0), (-1.8, 0.8)], 0.55, 0.2)
        p.slab("Detail", lever @ Matrix.Translation((0, 0, 0.5)), box(-1.3, -0.3, 1.0, 0.3, 0.2), 0.3, 0.08)
    out = (1, 0, 0)
    sticker(p, (5.0, 2.4, -17.3), (0, 1, 0), Z, out, 1.2, "Red")
    sticker(p, (-5.0, 3.0, -17.4), (0, -1, 0), Z, (-1, 0, 0), 1.1, "Secondary", 4)
    tape(p, (4.98, -2.4, -17.7), (0, 1, 0.3), (0, -0.3, 1), out, 2.0, 0.7)
    tape(p, (-5.0, -1.6, -17.0), (0, -1, 0.5), (0, 0.5, 1), (-1, 0, 0), 2.1, 0.7)
    for s in (-1, 1):
        x = s * 5.08
        crack(p, [(x, 5.2, -17.3), (x, 4.0, -18.0), (x, 4.3, -18.6), (x, 3.3, -19.0)])
        crack(p, [(x, -3.6, -15.6), (x, -4.0, -16.6), (x, -3.2, -17.3), (x, -3.8, -18.4)])
    pipe(p, "Secondary", [(-1.6, -6.5, -16.0), (-1.3, -7.4, -14.8), (0, -7.45, -14.4), (1.3, -7.4, -14.8), (1.6, -6.5, -16.0)], 0.5, 8, 4)
    # The frame: a deck under the boot and one aluminium spine that holds the five axles.
    p.slab("Detail", frame((0, 0, -20.2), X, Y), box(-2.45, -6.8, 2.45, 7.4, 0.5), 0.7, 0.2)
    side(p, "Detail", -0.55, 0.55, [(-6.6, -23.2), (6.6, -23.2), (7.0, -20.0), (-7.0, -20.0)], 0.15)
    for i, y in enumerate(WHEELS):
        s = 1 if i % 2 == 0 else -1
        spun(p, "Hardware", (-s * 1.0, y, AXLE), (s * 3.15, y, AXLE), [(0, 0.55), (1, 0.45)], 8)
        spun(p, "Detail", (-s * 0.5, y, AXLE), (-s * 0.95, y, AXLE), [(0, 0.75), (1, 0.55)], 6)


def wheel(p):
    """One big skate wheel around its axle: an orange urethane tyre, a black core with five steel spokes."""
    r = RADIUS
    tyre = [(0, r * 0.68), (0, r * 0.86), (0.18, r), (0.82, r), (1, r * 0.86), (1, r * 0.68)]
    spun(p, "Accent", (-1.0, 0, 0), (1.0, 0, 0), tyre, 24)
    spun(p, "Hardware", (-0.8, 0, 0), (0.8, 0, 0), [(0, r * 0.45), (0, r * 0.72), (1, r * 0.72), (1, r * 0.45)], 24)
    for e in (-1, 1):
        for i in range(5):
            place = Matrix.Rotation(TAU * i / 5, 4, "X") @ frame((e * 0.8, 0, 0), Y, Z)
            p.slab("Detail", place, box(-0.22, 0.2, 0.22, r * 0.7), 0.28, 0.05)
        spun(p, "Detail", (e * 0.7, 0, 0), (e * 1.2, 0, 0), [(0, r * 0.3), (0.7, r * 0.28), (1, r * 0.18)], 8)


def build():
    b = Remake("SalvageSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.1, 0.32), Secondary=(0.1, 0.35), Accent=(0.15, 0.4), Hardware=(0.3, 0.65), Detail=(0.85, 0.28))
    # The wheels turn around x, so both of the other axes get the same squeeze.
    b.round = (1, 2)
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    for i, y in enumerate(WHEELS, 1):
        wheel(b.node(f"wheels{i}", at=(ASIDE if i % 2 else -ASIDE, y, AXLE)))
    return b
