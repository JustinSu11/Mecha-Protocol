"""Starfall, set Meteor: an iron arm whose fingers are clenched around a meteorite. It is hot in front and trails small rocks.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older arms."""

import math

from kit.kit import Part, box, frame
from kit.scratch import between, burn, glowing_rock, merge, rock, wander
from kit.shell import SQUARE, shell
from mathutils import Matrix, Vector

GRADE = "Extinction"
COLORS = ("#4f4a47", "#857d74", "#a5672f", "#15161a", "#332c29")
GLOW = "#ff9c84"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000

X, Y = (1, 0, 0), (0, 1, 0)
SHOULDER, ELBOW, WRIST = (
    Vector((0, -3, 28)),
    Vector((0, -8.44, 7.72)),
    Vector((0, 0.35, -17.81)),
)


def x_(v):
    return Vector((v, 0, 0))


def upper(p):
    s, e = SHOULDER, ELBOW
    hub = [
        (0, 4.6),
        (0.08, 5.0),
        (0.2, 5.0),
        (0.24, 4.0),
        (0.72, 4.6),
        (0.76, 5.6),
        (0.96, 5.6),
        (1, 4.8),
    ]
    p.turned("Hardware", s + x_(-9), s + x_(7), hub, 36)
    p.turned("Accent", s + x_(7), s + x_(7.8), [(0, 4.2), (0.5, 4.2), (1, 3.2)], 36)
    for i in range(10):
        a = math.tau * i / 10
        q = s + Vector((6.9, math.cos(a) * 4.85, math.sin(a) * 4.85))
        p.turned("Hardware", q, q + x_(0.6), [(0, 0.4), (0.7, 0.4), (1, 0.26)], 6)
    p.horn("Hardware", [s, s.lerp(e, 0.5) + Vector((0, -0.6, 0)), e], [4.2, 3.6, 3.4], 14)
    guard = [(0.6, -9.0, 29.2), (3.9, -3, 33.0), (4.6, 4.8, 28.8)]
    for a, c in ((0, 0.3), (0.325, 0.63), (0.655, 1)):
        shell(
            p,
            "Primary",
            guard,
            [(5.4, 2.0), (7.4, 3.2), (6.8, 3.0), (4.8, 1.6)],
            (0.45, 0.1, 1),
            a,
            c,
            (1, -0.1, -0.45),
            SQUARE,
        )
    side = [(6.6, -2.8, 30.6), (8.0, -4.8, 24.2), (5.7, -7.0, 15.5)]
    for a, c in ((0, 0.46), (0.49, 1)):
        shell(p, "Primary", side, [(4.2, 1.6), (5.4, 2.6), (3.2, 1.5)], X, a, c, Y, SQUARE)
    for y in (1, -1):
        plate = [
            s + Vector((0, y * 4.0, -5.0)),
            s.lerp(e, 0.5) + Vector((0, y * 4.6, -0.6)),
            e + Vector((0, y * 3.7, 4.6)),
        ]
        shell(
            p,
            "Secondary",
            plate,
            [(3.2, 1.2), (4.2, 1.9), (3.0, 1.1)],
            (0, y, 0),
            0,
            1,
            X,
        )
    p.slab(
        "Accent",
        frame((10.6, -8.0, 25.8), Y, (0, 0, 1)),
        box(0, 0, 6.4, 1.1, 0.25),
        0.9,
        0.2,
    )


def fore(p):
    e, t = ELBOW, WRIST
    d = (t - e).normalized()
    f = Vector((0, -d.z, d.y))

    def at(share, x, y):
        return e + d * 27 * share + x_(x) + f * y

    hub = [
        (0, 3.4),
        (0.05, 3.9),
        (0.2, 3.9),
        (0.24, 3.2),
        (0.76, 3.2),
        (0.8, 3.9),
        (0.95, 3.9),
        (1, 3.4),
    ]
    p.turned("Hardware", e + x_(-5.4), e + x_(5.4), hub, 32)
    for s in (1, -1):
        p.turned(
            "Accent",
            e + x_(s * 5.3),
            e + x_(s * 6.0),
            [(0, 2.6), (0.6, 2.6), (1, 1.9)],
            32,
        )
        p.turned(
            "Hardware",
            e + x_(s * 5.9),
            e + x_(s * 6.5),
            [(0, 1.1), (0.7, 1.1), (1, 0.8)],
            6,
        )
    p.horn("Hardware", [e, e.lerp(t, 0.55), t - d], [3.3, 5.0, 5.2], 16)
    for out, across, x, y, wide in (
        (X, f, 1, 0, 1.0),
        ((-1, 0, 0), f, -1, 0, 0.92),
        (f, X, 0, 1, 1.0),
        (-f, X, 0, -1, 1.0),
    ):
        line = [
            at(0.16, x * 3.4, y * 3.6),
            at(0.6, x * 6.2, y * 6.2),
            at(0.97, x * 6.3, y * 6.2),
        ]
        sizes = [
            (2.9 * wide, 1.2),
            (5.0 * wide, 2.5),
            (5.6 * wide, 2.7),
            (4.6 * wide, 1.7),
        ]
        for a, c in ((0, 0.36), (0.385, 0.74), (0.765, 1)):
            shell(
                p,
                "Primary" if x or y > 0 else "Secondary",
                line,
                sizes,
                out,
                a,
                c,
                across,
                SQUARE,
            )
    for x in (1, -1):
        corner = at(0.80, x * 8.4, 0) - f * 3.4 + d * 0.7 * x
        p.slab("Accent", frame(corner, -d * x, f), box(0, 0, 1.4, 6.8, 0.3), 1.0, 0.2)
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        o = x_(math.cos(a)) + f * math.sin(a)
        p.piston(at(0.34, 0, 0) + o * 5.2, at(0.98, 0, 0) + o * 7.3, 0.85, 0.3)
    p.turned(
        "Hardware",
        at(0.96, 0, 0),
        at(1.03, 0, 0),
        [(0, 5.4), (0.2, 6.4), (0.8, 6.4), (1, 5.0)],
        32,
    )
    p.turned("Glow", at(1.02, 0, 0), at(1.045, 0, 0), [(0, 4.6), (1, 4.4)], 32)


def palm():
    """Where the hand stands: x goes across, y to the front of the fist, z out along it."""
    k = math.radians(11)
    turn = Matrix((X, (0, math.cos(k), math.sin(k)), (0, math.sin(k), -math.cos(k)))).transposed().to_4x4()
    return Matrix.Translation(WRIST) @ turn


INSIDE = palm().inverted()


def heat(point):
    """0 at the wrist, 1 at the front of the fist."""
    return between(1.5, 16.5, (INSIDE @ point).z + wander(point, 0.2) * 6 - 3)


def cracks(point):
    """Cracks that get wider toward the front of the fist, until almost all of it glows."""
    warm = heat(point)
    wide = (0.02 + 0.03 * warm + 0.12 * warm**4) * between(0, 0.12, warm) - 0.004
    way = wander(point, 0.42) - 0.5
    return wide - way, wide + way


def shade(point, _facing=None):
    """The cracks are dim at the wrist and brightest in the middle of the front."""
    if (INSIDE @ point).z < -1:
        return 0.5, 0.35, 0.25
    deep = max(0, min(cracks(point))) / (0.03 + 0.12 * heat(point) ** 3)
    much = 0.06 + 0.94 * between(0.08, 0.92, heat(point)) * between(-0.4, 0.7, deep)
    # What is dim is also redder.
    return much, much * (0.6 + 0.4 * much), much * (0.4 + 0.6 * much)


SHADES = {"Glow": shade}


def hand(p):
    h = palm()
    out, front = h.to_3x3() @ Vector((0, 0, 1)), h.to_3x3() @ Vector((0, 1, 0))
    p.turned("Hardware", WRIST, WRIST + out * 2.6, [(0, 3.4), (0.3, 4.6), (1, 5.0)], 28)

    glowing_rock(
        p,
        "Detail",
        "Glow",
        h @ Matrix.Translation((0, 0.4, 8.6)),
        (9.6, 7.8, 7.6),
        4,
        4,
        cracks,
    )
    for s in (1, -1):
        back = [h @ Vector(q) for q in ((s * 3.2, 5.0, 1.4), (s * 4.2, 8.6, 5.0), (s * 4.2, 8.9, 9.0))]
        shell(
            p,
            "Primary",
            back,
            [(2.6, 1.1), (3.9, 1.8), (3.6, 1.3)],
            front,
            0,
            1,
            X,
            SQUARE,
        )
    wide = [1.75, 2.05, 2.0, 1.9, 1.75, 1.5, 0.5]
    for i in range(4):
        x = -7.0 + i * 4.66
        line = [
            (1, 8.3, 8.6),
            (1, 8.8, 12.4),
            (0.98, 5.6, 16.0),
            (0.96, -1.2, 16.2),
            (0.92, -6.0, 14.2),
            (0.88, -8.0, 10.0),
            (0.82, -7.2, 6.4),
        ]
        line = [h @ Vector((x * k, y, z)) for k, y, z in line]
        for a in range(0, 6, 2):
            b, c, d = line[a : a + 3]
            sizes = [wide[a] * 0.92, wide[a + 1] * 1.05, wide[a + 2] * 0.94]
            p.horn(
                "Secondary" if a else "Primary",
                [b.lerp(c, 0.22), c, d.lerp(c, 0.22)],
                sizes,
                8,
                0.82,
                X,
            )
        for a in (2, 4):
            p.turned(
                "Hardware",
                line[a] - x_(1.75),
                line[a] + x_(1.75),
                [(0, 1.0), (0.1, 1.35), (0.9, 1.35), (1, 1.0)],
                16,
            )
        knuckle = [(0, 0.9), (0.08, 1.3), (0.92, 1.3), (1, 0.9)]
        p.turned(
            "Accent",
            h @ Vector((x - 1.9, 7.9, 13.6)),
            h @ Vector((x + 1.9, 7.9, 13.6)),
            knuckle,
            16,
        )
    thumb = [
        h @ Vector(q)
        for q in (
            (-8.2, 3.0, 3.6),
            (-10.2, 4.6, 7.4),
            (-9.6, 3.2, 11.0),
            (-6.4, 1.0, 13.0),
        )
    ]
    for a in range(3):
        b, c = thumb[a], thumb[a + 1]
        p.horn(
            "Secondary",
            [b.lerp(c, 0.06), b.lerp(c, 0.5), b.lerp(c, 0.92)],
            [2.1 - 0.3 * a, 2.2 - 0.3 * a, 1.7 - 0.35 * a],
            8,
            0.85,
            X,
        )
    burn(
        p,
        ("Primary", "Secondary", "Accent", "Hardware"),
        "Glow",
        cracks,
        lambda point: heat(point) > 0.02,
        1.0,
    )


# The small rocks that trail behind the fist, as places in the hand and sizes. Those beside the forearm belong to it.
TRAIL = {
    "Hand": [((9.9, 1.0, 1.6), 1.4)],
    "Fore": [
        ((-9.2, -3.0, -1.5), 1.2),
        ((5.5, -9.2, -2.5), 1.4),
        ((-3.5, 10.2, -4.5), 1.1),
        ((10.4, -2.4, -7.5), 1.0),
        ((2.5, -10.0, -10.5), 0.8),
        ((-6.0, 9.0, -13), 0.75),
        ((9.4, 4.4, -15), 0.65),
    ],
}


def build():
    p = Part("ExtinctionFist", (24, 30, 76), seed=101)
    p.bevel = 0.07
    for i, (piece, make) in enumerate((("Upper", upper), ("Fore", fore), ("Hand", hand))):
        with p.piece(piece):
            make(p)
            for k, (at, big) in enumerate(TRAIL.get(piece, [])):
                place = Matrix.Translation(palm() @ Vector(at)) @ Matrix.Rotation(k * 1.3 + i, 4, (0.3, 0.5, 0.8))
                rock(
                    p,
                    "Detail" if piece == "Hand" else "Hardware",
                    place,
                    (big * 1.15, big, big * 0.8),
                    20 + k,
                )
            if piece == "Fore":
                # An arm has at most 15 meshes.
                merge(p, "Detail", "Hardware")
    return p
