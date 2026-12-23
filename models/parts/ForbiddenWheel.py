"""Forbidden wheel, "Wheel of Endings" (set: Zero Hour). A great clock that rolls. Its rim holds twelve small worlds, one for
each hour, each stopped at its last moment against a crimson sky: a falling tower, a sinking ship, a tree in the wind and nine
more. Inside them an ivory dial, a gear train and a red heart, and two hands that stand just before twelve.

References: the Prague astronomical clock (https://en.wikipedia.org/wiki/Prague_astronomical_clock) and the Doomsday Clock
(https://en.wikipedia.org/wiki/Doomsday_Clock). The axle is x, the holder is on -x and the mech is on top."""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#9c1830",
    Secondary="#4a2c3c",
    Accent="#d9a544",
    Hardware="#120d12",
    Detail="#8b8f99",
    Gold="#f0bd55",
    Ivory="#efe2c4",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Accent.HaloA": [("hands", None)],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary", "Ivory"))],
    "Secondary": [("*", ("Secondary", "Hardware"))],
    "Accent": [("*", ("Accent", "Gold", "Detail"))],
}
GLOW = "#ff3a46"
PLAIN = 9000
HOURS = 12
FLOOR, ROOF = 6.45, 10.0


def sky(point, _facing):
    """A burning horizon under a dark sky in every window, and a heart that is brightest of all."""
    far = math.hypot(point.y, point.z)
    if far < 3:
        return (0.7, 0.9, 1.0)
    up = min(1, max(0, (far - 6.9) / 2.6))
    return (0.25 - 0.17 * up, 0.4 - 0.35 * up, 0.95 - 0.7 * up)


SHADES = {"Glow": sky}


def W(a, r, x=0.0):
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def turned_x(q, ch, prof, n=60):
    """A ring around the axle from (x, r) points."""
    q.loft(ch, FLAT, [[(x, math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r) for i in range(n)] for x, r in prof + prof[:1]], False)


def box2(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


class Window:
    """One small world. u is along the rim, v is up (away from the axle) and d is how far out of the sky it stands."""

    def __init__(self, q, a, side):
        self.q, self.a, self.s = q, a, side
        e, t = W(a, 1), W(a + math.pi / 2, 1)
        self.f = face(W(a, FLOOR, side * 0.45), t, e, Vector((side, 0, 0)))

    def cut(self, ch, pts, d=0.0, deep=0.7):
        self.q.slab(ch, self.f @ Matrix.Translation((0, 0, d)), pts, deep, 0.05)

    def line(self, ch, pts, r, d=0.45, end=1.0):
        pipe(self.q, ch, [self.f @ Vector((u, v, d)) for u, v in pts], lambda t: r * (1 - (1 - end) * t), 6, 2)

    def dot(self, ch, u, v, r, d=0.45):
        c = self.f @ Vector((u, v, d))
        n = self.f.to_3x3() @ Vector((0, 0, 1))
        spun(self.q, ch, c - n * r * 0.6, c + n * r * 0.6, [(0, r * 0.6), (0.5, r), (1, r * 0.5)], 8)


def tower(w):  # a clock tower snapping in two
    w.cut("Hardware", [(-0.9, 0.3), (0.2, 0.3), (0.1, 1.5), (-0.15, 1.25), (-0.4, 1.7), (-0.65, 1.4), (-0.85, 1.6)])
    w.cut("Hardware", [(-0.2, 1.85), (0.45, 1.55), (1.25, 2.7), (0.65, 3.15)])
    w.cut("Primary", [(0.65, 3.15), (1.25, 2.7), (1.45, 3.45)], 0.05)
    w.dot("Ivory", 0.65, 2.4, 0.24, 0.8)
    for u, v in ((-0.6, 0.75), (-0.2, 0.75), (-0.4, 1.15)):
        w.dot("Gold", u, v, 0.11, 0.75)
    for u, v, r in ((0.55, 1.1, 0.22), (0.95, 1.75, 0.15), (0.2, 2.05, 0.12)):
        w.cut("Hardware", [(u - r, v), (u, v - r), (u + r, v + r * 0.3), (u, v + r)], 0.1)


def ship(w):  # a ship going down by the stern
    w.cut("Primary", [(-1.45, 0.35), (-0.7, 0.85), (-0.1, 0.45), (0.6, 0.9), (1.45, 0.45), (1.45, 0.2), (-1.45, 0.2)], 0.4, 0.5)
    w.cut("Hardware", [(-1.0, 0.5), (0.95, 1.45), (0.95, 2.05), (0.55, 1.75), (-0.85, 1.15)])
    for u, v, h in ((-0.35, 1.3, 1.6), (0.35, 1.65, 1.6)):
        w.line("Hardware", [(u, v), (u - h * 0.42, v + h)], 0.09)
        w.cut("Ivory", [(u - 0.1, v + 0.45), (u - 0.55, v + h - 0.15), (u - 1.0, v + h * 0.55)], 0.1, 0.35)


def tree(w):  # a tree bent flat by the wind, its leaves leaving
    w.line("Hardware", [(-0.75, 0.3), (-0.65, 1.3), (-0.2, 2.05), (0.6, 2.45), (1.35, 2.4)], 0.3, 0.45, 0.2)
    w.line("Hardware", [(-0.45, 1.65), (0.2, 1.7), (1.05, 1.65)], 0.12, 0.45, 0.4)
    w.line("Hardware", [(-0.55, 1.45), (-0.3, 2.45), (0.35, 3.05), (1.1, 3.1)], 0.13, 0.45, 0.3)
    for u, v, r in (
        (0.55, 2.8, 0.26),
        (1.2, 2.75, 0.2),
        (1.25, 2.05, 0.22),
        (-0.1, 2.75, 0.2),
        (1.35, 1.2, 0.11),
        (0.6, 1.1, 0.1),
        (1.05, 0.75, 0.09),
    ):
        w.cut("Gold", [(u - r, v - r * 0.3), (u, v - r * 0.6), (u + r * 1.3, v + r * 0.2), (u, v + r * 0.6)], 0.25, 0.35)


def lighthouse(w):  # a lighthouse under a wave taller than itself
    w.cut("Ivory", [(0.35, 0.3), (1.05, 0.3), (0.9, 2.0), (0.5, 2.0)])
    w.cut("Primary", [(0.4, 0.95), (1.0, 0.95), (0.96, 1.4), (0.44, 1.4)], 0.1, 0.7)
    w.cut("Hardware", [(0.38, 2.0), (1.02, 2.0), (0.7, 2.75)])
    w.dot("Gold", 0.7, 2.15, 0.22, 0.75)
    w.cut(
        "Hardware",
        [(-1.5, 0.3), (-0.2, 0.3), (-0.45, 1.2), (-0.35, 2.1), (0.15, 2.65), (0.75, 2.95), (0.55, 3.3), (-0.45, 3.25), (-1.2, 2.45)],
        0.05,
        0.5,
    )
    w.line("Ivory", [(-1.15, 2.4), (-0.45, 3.2), (0.5, 3.25), (0.75, 2.9)], 0.11, 0.6, 0.6)


def bridge(w):  # a bridge with its middle falling out
    for s in (-1, 1):
        w.cut("Hardware", [(s * 1.55, 0.3), (s * 0.95, 0.3), (s * 0.95, 1.6), (s * 1.55, 1.6)])
        w.cut("Hardware", [(s * 1.6, 1.6), (s * 0.55, 1.6), (s * 0.45, 1.9), (s * 1.6, 1.9)], 0.05, 0.8)
        w.line("Gold", [(s * 1.5, 2.9), (s * 1.1, 2.35), (s * 0.6, 1.95)], 0.07)
        w.line("Hardware", [(s * 1.45, 1.8), (s * 1.45, 3.0)], 0.12)
    w.cut("Primary", [(-0.45, 1.05), (0.3, 0.7), (0.4, 0.98), (-0.35, 1.33)], 0.2)
    w.cut("Ivory", [(-0.1, 1.85), (0.3, 2.05), (0.2, 2.3), (-0.2, 2.1)], 0.2)


def volcano(w):  # a mountain blowing its top
    w.cut("Hardware", [(-1.5, 0.3), (1.5, 0.3), (0.45, 2.0), (0.2, 1.75), (-0.05, 2.05), (-0.4, 1.95)])
    for u, v in ((-1.0, 3.05), (0.15, 3.35), (1.05, 2.75)):
        w.line("Gold", [(0, 1.95), (u * 0.45, v * 0.9), (u, v)], 0.13, 0.45, 0.25)
        w.dot("Gold", u, v, 0.17)
    w.line("Primary", [(0.05, 1.9), (0.2, 1.2), (0.0, 0.75), (0.35, 0.35)], 0.13, 0.8)


def candle(w):  # the last candle, guttering
    w.cut("Ivory", [(-0.45, 0.45), (0.45, 0.45), (0.42, 1.95), (0.15, 1.75), (-0.05, 2.05), (-0.42, 1.85)])
    w.cut("Gold", [(-0.95, 0.3), (0.95, 0.3), (0.7, 0.55), (-0.7, 0.55)], 0.1, 0.8)
    w.line("Ivory", [(0.45, 1.6), (0.55, 1.0), (0.6, 0.6)], 0.14, 0.6)
    w.line("Hardware", [(0, 1.9), (0.05, 2.35)], 0.07)
    w.cut("Gold", [(0.05, 2.25), (0.4, 2.55), (0.3, 3.0), (-0.15, 3.35), (-0.05, 2.9), (-0.25, 2.6)], 0.15, 0.5)


def windmill(w):  # a windmill losing a sail
    w.cut("Hardware", [(-0.85, 0.3), (0.55, 0.3), (0.25, 2.0), (-0.15, 2.45), (-0.55, 2.0)])
    for du, dv in ((0.95, 0.75), (-0.95, -0.75), (-0.75, 0.95)):
        u, v = -0.15 + du, 2.1 + dv
        w.line("Gold", [(-0.15, 2.1), (u, v)], 0.07, 0.85)
        w.cut(
            "Ivory",
            [
                (u, v),
                (-0.15 + du * 0.4, 2.1 + dv * 0.4),
                (-0.15 + du * 0.4 - dv * 0.3, 2.1 + dv * 0.4 + du * 0.3),
                (u - dv * 0.3, v + du * 0.3),
            ],
            0.4,
            0.3,
        )
    w.cut("Ivory", [(0.8, 0.7), (1.45, 1.05), (1.3, 1.35), (0.65, 1.0)], 0.3, 0.3)


def meteor(w):  # a house, and the stone a moment above it
    w.cut("Hardware", [(-1.3, 0.3), (0.15, 0.3), (0.15, 1.15), (0.35, 1.15), (-0.58, 1.95), (-1.5, 1.15), (-1.3, 1.15)])
    w.dot("Gold", -0.75, 0.8, 0.17, 0.75)
    w.dot("Gold", -0.3, 0.8, 0.17, 0.75)
    w.dot("Ivory", 0.45, 2.4, 0.48)
    for o in (-0.3, 0.05, 0.38):
        w.line("Gold", [(0.55 + o * 0.6, 2.55 - o * 0.6), (1.1 + o * 0.7, 3.0 - o * 0.5), (1.5 + o * 0.2, 3.35 - o * 0.7)], 0.12, 0.45, 0.2)


def crown(w):  # an empty throne and its crown, falling
    w.cut("Hardware", [(-1.15, 0.3), (0.2, 0.3), (0.2, 1.1), (-0.65, 1.1), (-0.65, 2.55), (-0.9, 3.0), (-1.15, 2.55)])
    w.cut("Gold", [(0.3, 1.35), (1.35, 1.75), (1.15, 2.6), (0.9, 2.15), (0.65, 2.45), (0.5, 1.95), (0.1, 2.15)], 0.2, 0.55)
    w.dot("Primary", 0.75, 1.82, 0.14, 0.85)


def balloon(w):  # a torn balloon coming down
    w.cut(
        "Primary",
        [(-0.35, 1.45), (0.25, 1.55), (0.95, 2.25), (1.0, 2.9), (0.5, 3.35), (0.15, 3.0), (-0.05, 3.3), (-0.65, 3.0), (-0.9, 2.35)],
        0.1,
        0.7,
    )
    w.cut("Ivory", [(-0.05, 1.55), (0.3, 2.2), (0.15, 3.0), (-0.2, 2.3)], 0.2, 0.7)
    for u in (-0.3, 0.25):
        w.line("Hardware", [(u, 1.55), (u * 0.5 - 0.15, 0.9)], 0.05)
    w.cut("Gold", [(-0.55, 0.45), (0.15, 0.55), (0.08, 1.0), (-0.62, 0.9)], 0.15, 0.6)


def hourglass(w):  # the last grain
    w.cut("Gold", box2(-0.95, 0.3, 0.95, 0.6), 0.0, 0.9)
    w.cut("Gold", box2(-0.95, 2.95, 0.95, 3.25), 0.0, 0.9)
    for s in (-1, 1):
        w.line("Ivory", [(s * 0.7, 0.6), (s * 0.65, 1.1), (s * 0.1, 1.75), (s * 0.65, 2.4), (s * 0.7, 2.95)], 0.09)
    w.cut("Gold", [(-0.6, 0.6), (0.6, 0.6), (0, 1.35)], 0.1, 0.5)
    w.dot("Gold", 0, 1.95, 0.13)


WORLDS = (tower, ship, tree, lighthouse, bridge, volcano, candle, windmill, meteor, crown, balloon, hourglass)


def build():
    b = Remake("ForbiddenWheel", (10, 24, 24), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    fine = b.node("fine", (0, 0, 0), None, 0.03, ornament=True)

    # the sky of all twelve windows, and the ground under each
    turned_x(w, "Glow", [(-0.45, FLOOR), (-0.45, ROOF), (0.45, ROOF), (0.45, FLOOR)], 48)
    turned_x(w, "Secondary", [(-2.9, 5.95), (-2.9, FLOOR), (-2.5, 6.75), (2.5, 6.75), (2.9, FLOOR), (2.9, 5.95)], 48)
    # the rim over the windows: crimson enamel between two gold beads
    turned_x(w, "Primary", [(-3.6, ROOF), (-3.6, 10.45), (-3.0, 10.75), (3.0, 10.75), (3.6, 10.45), (3.6, ROOF)])
    for s in (-1, 1):
        pipe(w, "Gold", [W(TAU * i / 48, 10.05, s * 3.55) for i in range(49)], 0.16, 6, 1)
        pipe(fine, "Gold", [W(TAU * i / 48, 6.1, s * 2.95) for i in range(49)], 0.14, 6, 1)
    # sixty minutes of tread, a tall gold one for every hour
    for i in range(60):
        a = TAU * i / 60 + TAU / 24
        t = W(a + math.pi / 2, 1)
        hour = i % 5 == 0
        r = 11.22 if hour else 11.05
        w.slab(
            "Gold" if hour else "Hardware",
            frame(W(a, 10.65, 0), t, Vector(X)),
            [
                (y, x)
                for x, y in (
                    (-3.0 if hour else -2.6, -0.3),
                    (-0.5, -0.42),
                    (0.5, -0.42),
                    (3.0 if hour else 2.6, -0.3),
                    (2.6, 0.2),
                    (0, 0.42),
                    (-2.6, 0.2),
                )
            ],
            r - 10.65,
            0.08,
        )
    # the hour pillars between the windows, each with a pointed gold cap, and an arch over every window
    for i in range(HOURS):
        a = TAU * (i + 0.5) / HOURS + TAU / 24
        for s in (-1, 1):
            f = face(W(a, 0, s * 2.55), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            w.slab("Secondary", f, [(-0.3, 6.2), (0.3, 6.2), (0.42, 10.05), (-0.42, 10.05)], 0.7, 0.1)
            w.slab(
                "Gold",
                f @ Matrix.Translation((0, 0, 0.7)),
                [(0, 6.5), (0.18, 7.3), (0.1, 9.0), (0.45, 9.95), (-0.45, 9.95), (-0.1, 9.0), (-0.18, 7.3)],
                0.25,
                0.06,
            )
            fine.bolt(f @ Matrix.Translation((0, 0, 0.95)), 0, 9.55, 0, 0.17)
            mid = a - math.pi / HOURS
            pipe(
                w,
                "Gold",
                [
                    W(a - 0.04, 8.9, s * 3.2),
                    W(a - 0.13, 9.6, s * 3.25),
                    W(mid, 9.98, s * 3.3),
                    W(a - TAU / HOURS + 0.13, 9.6, s * 3.25),
                    W(a - TAU / HOURS + 0.04, 8.9, s * 3.2),
                ],
                0.13,
                6,
                2,
            )
    for i in range(HOURS):
        a = TAU * i / HOURS + TAU / 24
        for s in (1, -1):
            # the other face shows the world half a day later
            WORLDS[(i + (0 if s > 0 else 6)) % HOURS](Window(w, a, s))
    # the dial: an open ivory ring with twelve hours cut in black, a gear train behind it and the heart
    for s in (1, -1):
        turned_x(w, "Ivory", [(s * 2.2, 4.1), (s * 2.2, 5.95), (s * 2.75, 5.8), (s * 2.75, 4.25)], 48)
        pipe(w, "Gold", [W(TAU * i / 48, 4.05, s * 2.72) for i in range(49)], 0.18, 6, 1)
        for i in range(HOURS):
            a = TAU * i / HOURS
            f = face(W(a, 5.02, s * 2.75), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            twelve = i == 3
            strokes = (-0.34, 0, 0.34) if i % 3 == 0 else (-0.17, 0.17)
            for u in strokes:
                w.slab("Primary" if twelve else "Hardware", f, box2(u - 0.1, -0.58, u + 0.1, 0.58), 0.18, 0.03)
    for x, r, n in ((1.3, 3.75, 24), (-1.3, 3.75, 24)):
        turned_x(w, "Accent", [(x - 0.3, r - 0.75), (x - 0.3, r), (x + 0.3, r), (x + 0.3, r - 0.75)], 40)
        for i in range(n):
            a = TAU * i / n
            w.slab(
                "Accent",
                face(W(a, r, x - 0.25), W(a + math.pi / 2, 1), W(a, 1), Vector((1, 0, 0))),
                [(-0.28, -0.1), (0.28, -0.1), (0.15, 0.4), (-0.15, 0.4)],
                0.5,
                0.05,
            )
        for i in range(6):
            a = TAU * i / 6 + 0.3
            w.horn("Gold", [W(a, 1.5, x), W(a + 0.2, 2.3, x), W(a + 0.12, 3.15, x)], [0.3, 0.2, 0.3], 6, 0.6, W(a + math.pi / 2, 1))
    for i in range(6):
        a = TAU * i / 6
        pipe(w, "Secondary", [W(a, 3.9, 0), W(a, 6.1, 0)], 0.42, 8, 1)
    w.ball("Glow", (0, 0, 0), 1.45, 16)
    for axis in ((X, Y), (X, Z), (Y, Z)):
        u, v = Vector(axis[0]), Vector(axis[1])
        pipe(w, "Hardware", [(u * math.cos(TAU * i / 28) + v * math.sin(TAU * i / 28)) * 1.68 for i in range(29)], 0.16, 6, 1)

    # the two hands, five minutes before twelve
    h = b.node("hands", (0, 0, 0), None, 0.04)
    for s in (1, -1):
        spun(h, "Gold", Vector((s * 2.6, 0, 0)), Vector((s * 4.05, 0, 0)), [(0, 0.9), (0.6, 0.85), (0.8, 0.55), (1, 0.25)], 16)
        for a, long, wide, x in ((math.pi / 2 - TAU / 12 * s, 4.3, 0.5, 3.45), (math.pi / 2 + TAU / 12 * s * 0.4, 5.7, 0.34, 3.75)):
            f = face(W(0, 0, s * x), W(a - math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            h.slab(
                "Gold",
                f,
                [
                    (-wide * 0.6, -1.5),
                    (wide * 0.6, -1.5),
                    (wide, long * 0.62),
                    (wide * 1.9, long * 0.7),
                    (0, long),
                    (-wide * 1.9, long * 0.7),
                    (-wide, long * 0.62),
                ],
                0.24,
                0.07,
            )
            h.slab("Accent", f @ Matrix.Translation((0, -1.7, 0)), [(-0.55, -0.15), (0, -0.65), (0.55, -0.15), (0, 0.45)], 0.24, 0.07)

    # the holder, on -x: an axle cap, a forged arm up the side and the plate under the mech
    spun(p, "Detail", (-2.9, 0, 0), (-4.75, 0, 0), [(0, 1.3), (0.3, 1.9), (0.75, 1.9), (1, 1.2)], 20)
    boltring(p, Vector((-4.75, 0, 0)), Y, Z, 1.2, 8, 0.2)
    for y in (-1.3, 1.3):
        pipe(p, "Hardware", [(-4.3, y * 0.7, 0.3), (-4.45, y * 1.5, 4.5), (-4.5, y * 1.25, 9.3), (-3.6, y, 11.45)], 0.45, 8, 4)
        pipe(p, "Gold", [(-4.85, y * 0.75, 0.8), (-4.95, y * 1.5, 4.5), (-4.95, y * 1.25, 8.8)], 0.14, 6, 4)
    for z in (3.6, 7.2):
        p.slab("Detail", frame((-4.75, 0, z), Y, Z), box2(-2.0, -0.45, 2.0, 0.45), 0.45, 0.1)
    p.slab("Detail", frame((-1.6, 0, 11.4), X, Y), [(-3.3, -2.6), (2.2, -2.6), (3.2, -1.6), (3.2, 1.6), (2.2, 2.6), (-3.3, 2.6)], 0.6, 0.15)
    for x in (-4.2, -1.6, 0.8):
        for y in (-2.0, 2.0):
            p.bolt(frame((0, 0, 12.0), X, Y), x, y, -0.05, 0.25)

    b.shine = dict(
        Primary=(0.35, 0.35),
        Secondary=(0.55, 0.45),
        Accent=(0.7, 0.35),
        Hardware=(0.4, 0.55),
        Detail=(0.7, 0.4),
        Gold=(0.7, 0.28),
        Ivory=(0.05, 0.65),
    )
    return b
