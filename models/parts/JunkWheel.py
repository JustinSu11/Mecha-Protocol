"""Junk wheel, "Bald Tire". A truck tire worn down to its steel cords, patched and bolted back together, on a spoked wheel whose
brake runs hot. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Junk"
PAINTS = dict(
    Primary="#e8a516",
    Secondary="#6d716c",
    Accent="#c4481a",
    Hardware="#201d1d",
    Detail="#a8a49c",
    Copper="#d98a3e",
    Red="#c4481a",
    Gold="#f2b416",
    Ivory="#bfb6a2",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Gold", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Copper"))],
    "Detail": [("*", ("Detail", "Secondary"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000


def embers(point, _facing):
    """The brake lining: dark red patches and bright orange ones, hottest halfway out."""
    r = math.hypot(point.y, point.z)
    a = math.atan2(point.z, point.y)
    n = noise.noise(Vector((math.cos(a) * 3.5, math.sin(a) * 3.5, r * 1.3)))
    hot = min(1, max(0, 0.55 + 1.2 * n + 0.35 * (1 - abs(r - 4.0))))
    return tuple(c + (h - c) * hot for c, h in zip(linear("#60140e"), linear("#ff6428")))


SHADES = {"Glow": embers}


def W(a, r, x=0):
    """A spot on the wheel: angle around the axle (a quarter turn is up), distance from it, place along it."""
    return Vector((x, math.cos(a) * r, math.sin(a) * r))


def lathe(q, ch, prof, n=72, a0=0.0, a1=None):
    """A ring around the axle from (x, r) points, or a piece of one."""
    if a1 is None:
        q.loft(ch, FLAT, [[tuple(W(TAU * i / n, r, x)) for i in range(n)] for x, r in prof + prof[:1]], False)
    else:
        q.loft(ch, FLAT, [[tuple(W(a0 + (a1 - a0) * i / n, r, x)) for x, r in prof] for i in range(n + 1)])


def on_side(a, r, x, s):
    """A plane on the side wall, looking out along s: its second axis points away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def on_tread(a, r, x=0):
    """A plane that lies on the tread, looking away from the axle: its first axis runs along x, the second around the wheel."""
    return face(W(a, r, x), Vector((1, 0, 0)), W(a + math.pi / 2, 1), W(a, 1))


def build():
    b = Remake("JunkWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    d = random.Random(7)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    # the tire: fat sidewalls, rounded shoulders, a crown with the last two grooves almost gone
    lathe(
        w,
        "Hardware",
        [(-2.3, 6.9), (-2.9, 7.3), (-3.3, 8.3), (-3.4, 9.4), (-3.2, 10.3), (-2.7, 10.85), (-2.0, 11.08), (-1.35, 11.13),
         (-1.2, 10.82), (-0.95, 10.82), (-0.8, 11.14), (0.8, 11.14), (0.95, 10.82), (1.2, 10.82), (1.35, 11.13), (2.0, 11.08),
         (2.7, 10.85), (3.2, 10.3), (3.4, 9.4), (3.3, 8.3), (2.9, 7.3), (2.3, 6.9), (1.8, 7.2), (-1.8, 7.2)],
        84,
    )  # fmt: skip
    for s in (1, -1):
        for r, x in ((7.75, 3.12), (10.05, 3.3)):  # raised ribs on the side wall
            pipe(w, "Hardware", [W(TAU * i / 72, r, s * x) for i in range(73)], 0.14, 6, 1)
        # worn stubs of the old lugs around both shoulders, none as high as the next, some torn off
        for i in range(30):
            if (i + (s > 0) * 11) % 13 in (0, 1):
                continue
            a = TAU * (i + (0.5 if s > 0 else 0)) / 30
            h = d.uniform(0.18, 0.55)
            f = face(
                W(a, 10.75, s * 2.75), W(a + math.pi / 2, 1), Vector((-s * 0.75, 0, 0)) + W(a, 0.65), W(a, 0.75) + Vector((s * 0.66, 0, 0))
            )
            w.slab("Hardware", f, [(-0.72, -0.55), (0.72, -0.55), (0.55, 0.62), (-0.55, 0.62)], h, 0.1)
        # what is left of a whitewall: one thin line, worn away here and there
        for a0, a1 in ((0.2, 1.55), (1.75, 3.05), (3.25, 3.75), (4.15, 4.3), (4.75, 6.1)):
            lathe(w, "Ivory", [(s * 3.3, 8.72), (s * 3.45, 8.76), (s * 3.45, 8.96), (s * 3.3, 9.0)], 24, a0, a1)
    # the rubber is worn right through in two places: it wraps over both shoulders and shows the woven steel cords
    crown = [(-3.2, 10.35), (-2.75, 10.95), (-2.0, 11.2), (0, 11.24), (2.0, 11.2), (2.75, 10.95), (3.2, 10.35)]
    at_x = lambda x: next(r0 + (r1 - r0) * (x - x0) / (x1 - x0) for (x0, r0), (x1, r1) in zip(crown, crown[1:]) if x0 <= x <= x1)
    for a0, a1 in ((1.0, 2.05), (4.2, 5.15)):
        lathe(w, "Hardware", crown + [(x, r - 0.3) for x, r in reversed(crown)], 16, a0, a1)
        span = a1 - a0
        for k in range(13):
            x = -2.9 + k * 0.483
            slant = 0.45 if k % 2 else -0.45
            pts = [min(3.15, max(-3.15, x + slant * (i / 8 - 0.5) * 2)) for i in range(9)]
            pipe(
                w,
                "Copper" if k % 3 else "Detail",
                [W(a0 + span * (0.02 + 0.96 * i / 8), at_x(v) + 0.07, v) for i, v in enumerate(pts)],
                0.12,
                5,
                1,
            )
        for k in range(int(span * 9)):
            a = a0 + (k + 0.5) / 9
            pipe(w, "Copper", [W(a, at_x(x) + 0.0, x) for x in (-3.15, -2.6, -1.4, 0, 1.4, 2.6, 3.15)], 0.08, 5, 2)
        for k in range(14):  # torn rubber lips at both ends, and frayed wire ends
            x = -2.8 + k * 0.43
            for e, out in ((a0, 1), (a1, -1)):
                w.horn(
                    "Hardware",
                    [
                        W(e - out * 0.07, at_x(x) - 0.2, x),
                        W(e + out * 0.02, at_x(x) + 0.22, x),
                        W(e + out * d.uniform(0.06, 0.13), at_x(x) + 0.05, x),
                    ],
                    [0.3, 0.28, 0.06],
                    5,
                    0.6,
                )
            if k % 3 == 1:
                w.horn(
                    "Copper",
                    [W(a0 + 0.1, at_x(x), x), W(a0 + 0.02, at_x(x) + 0.5, x + 0.1), W(a0 - 0.08, at_x(x) + 0.45, x + 0.25)],
                    [0.08, 0.07, 0.03],
                    5,
                )
    # repairs: steel boots bolted across the tread, plugs of orange rope, a cut sewn up with wire
    for a, ch in ((0.4, "Accent"), (3.5, "Detail")):
        lathe(
            w,
            ch,
            [
                (-3.05, 10.5),
                (-2.6, 11.12),
                (-1.9, 11.3),
                (1.9, 11.3),
                (2.6, 11.12),
                (3.05, 10.5),
                (2.9, 10.4),
                (2.3, 10.9),
                (-2.3, 10.9),
                (-2.9, 10.4),
            ],
            5,
            a,
            a + 0.27,
        )
        for x in (-1.6, 0, 1.6):
            for e in (0.05, 0.22):
                w.bolt(on_tread(a + e, 11.2, x), 0, 0, 0, 0.14)
        for s in (1, -1):
            f = on_side(a + 0.135, 9.75, s * 3.34, s)
            w.slab(ch, f, box(-1.3, -0.95, 1.3, 1.0, 0.45), 0.28 if s > 0 else 0.16, 0.05)
            if s > 0:
                w.bolt(f, -0.7, 0.3, 0.28, 0.24)
                w.bolt(f, 0.7, 0.3, 0.28, 0.24)
    for a, x in ((1.15, 0.45), (1.32, -0.3), (2.95, 0.2), (5.75, -0.45), (6.1, 0.35)):
        spun(w, "Hardware", W(a, 11.05, x), W(a, 11.22, x), [(0, 0.45), (1, 0.34)], 10)
        w.horn("Accent", [W(a, 11.1, x), W(a + 0.012, 11.45, x + 0.05), W(a + 0.045, 11.52, x + 0.1)], [0.2, 0.19, 0.14], 6)
    for s in (1,):
        cut = [(2.25 + i * 0.09, 9.55 + 0.25 * math.sin(i * 0.9)) for i in range(9)]
        pipe(w, "Hardware", [W(a, r, s * 3.4) for a, r in cut], 0.12, 6, 3)
        for a, r in cut[:-1]:
            w.horn("Detail", [W(a, r - 0.55, s * 3.4), W(a + 0.035, r, s * 3.66), W(a + 0.07, r + 0.55, s * 3.34)], [0.08, 0.09, 0.08], 5)
        # a square of blue-green tarp vulcanized over the worst hole
        f = on_side(4.55, 9.1, s * 3.3, s)
        w.slab("Secondary", f, [(-1.4, -1.15), (1.2, -1.3), (1.45, 1.15), (-1.15, 1.35)], 0.3, 0.1)
        for x, y in ((-1.05, -0.8), (0.95, -0.95), (1.05, 0.85), (-0.85, 1.0), (0, 1.05), (0, -0.95)):
            w.rivet(f, x, y, 0.3, 0.14)
    # the steel rim: a barrel with two lips, and a split lock ring that never sat right
    lathe(
        w,
        "Secondary",
        [
            (-2.75, 7.45),
            (-2.95, 7.1),
            (-2.7, 6.55),
            (-2.2, 6.25),
            (2.2, 6.25),
            (2.7, 6.55),
            (2.95, 7.1),
            (2.75, 7.45),
            (2.35, 7.3),
            (2.1, 6.85),
            (-2.1, 6.85),
            (-2.35, 7.3),
        ],
        72,
    )
    for s in (1, -1):
        lathe(w, "Detail", [(s * 2.85, 6.45), (s * 3.25, 6.55), (s * 3.3, 6.95), (s * 2.9, 7.05)], 40, 0.9 * s, 0.9 * s + 5.9)
        for e in (0.9 * s + 0.02, 0.9 * s + 5.88):
            w.bolt(on_side(e, 6.75, s * 3.22, s), 0, 0, 0, 0.3)
        for i in range(18):
            w.rivet(on_side(TAU * i / 18 + 0.1, 7.22, s * 2.82, s), 0, 0, 0, 0.14)
    # the cast spider on both faces: six rust-red spokes with a rib, each with a wedge clamp that holds the rim
    N = 6
    for s in (1, -1):
        for i in range(N):
            a = TAU * i / N + 0.26
            f = face(W(a, 0, s * 1.55), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            w.slab("Accent", f, [(-1.15, 1.6), (1.15, 1.6), (0.68, 3.6), (1.05, 6.35), (-1.05, 6.35), (-0.68, 3.6)], 0.85, 0.2)
            w.slab(
                "Accent",
                f @ Matrix.Translation((0, 0, 0.8)),
                [(-0.28, 2.2), (0.28, 2.2), (0.18, 3.7), (0.4, 5.4), (-0.4, 5.4), (-0.18, 3.7)],
                0.35,
                0.1,
            )
            c = on_side(a, 6.05, s * 2.35, s)
            w.slab("Detail", c, [(-0.85, -0.55), (0.85, -0.55), (0.55, 0.85), (-0.55, 0.85)], 0.75, 0.18)
            w.bolt(c, 0, 0.1, 0.75, 0.42)
            lip = on_side(a + TAU / 12, 6.55, s * 2.55, s)
            w.bolt(lip, 0, 0, 0, 0.2)
        lathe(w, "Accent", [(s * 1.5, 6.3), (s * 2.3, 6.25), (s * 2.3, 5.8), (s * 1.5, 5.65)], 48)
        # the hub cap: dented, with a ring of nuts and a grease nipple
        spun(
            w,
            "Accent",
            (s * 1.4, 0, 0),
            (s * 3.2, 0, 0),
            [(0, 2.35), (0.45, 2.3), (0.5, 2.05), (0.62, 2.05), (0.65, 1.5), (0.95, 1.4), (1, 1.1)],
            28,
        )
        boltring(w, Vector((s * 2.55, 0, 0)), (0, s, 0), (0, 0, 1), 1.78, 8, 0.22)
        spun(w, "Detail", (s * 3.15, 0, 0), (s * 3.75, 0, 0), [(0, 0.95), (0.3, 0.95), (0.35, 0.7), (0.8, 0.65), (1, 0.35)], 6)
        spun(w, "Detail", (s * 3.3, 0.9, 0.3), (s * 3.7, 0.9, 0.3), [(0, 0.2), (0.5, 0.2), (0.55, 0.12), (1, 0.14)], 8)
    # the brake drum between the two spiders: finned, its lining red hot and in plain view through the spokes
    lathe(w, "Hardware", [(-0.75, 2.0), (-0.75, 5.35), (-0.45, 5.65), (0.45, 5.65), (0.75, 5.35), (0.75, 2.0)], 56)
    for i in range(36):
        a = TAU * i / 36
        w.slab("Hardware", on_tread(a, 5.55), box(-0.65, -0.14, 0.65, 0.14, 0.04), 0.4, 0.05)
    hot = b.node("drum", (0, 0, 0), None, 0)
    for s in (1, -1):
        lathe(hot, "Glow", [(s * 0.74, 3.05), *((s * 0.95, r) for r in (3.1, 3.55, 4.0, 4.5, 4.95)), (s * 0.74, 5.0)], 56)
        for i in range(24):  # cooling vanes across the glow
            a = TAU * i / 24
            f = face(W(a, 0, s * 0.9), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))
            w.slab("Hardware", f, [(-0.13, 3.0), (0.13, 3.0), (0.26, 5.05), (-0.26, 5.05)], 0.28, 0.05)
        lathe(w, "Hardware", [(s * 0.75, 3.9), (s * 1.22, 3.95), (s * 1.22, 4.12), (s * 0.75, 4.17)], 56)
    fork(p)
    b.spots["drum"] = [1.0, 0, 0]
    b.shine = dict(
        Primary=(0.35, 0.5),
        Secondary=(0.55, 0.42),
        Accent=(0.4, 0.5),
        Hardware=(0.15, 0.72),
        Detail=(0.75, 0.48),
        Copper=(0.95, 0.3),
        Gold=(0.5, 0.42),
        Ivory=(0, 0.75),
        Red=(0.3, 0.4),
    )
    chips(p, 110, 2, "Primary", 1.0)
    chips(w, 60, 4, "Accent", 0.9)
    return b


def fork(p):
    """The still arm on the inner side: a yellow forklift tine for a leg, a stack of leaf springs on it and a red coil over."""
    # the axle and its nut
    spun(p, "Detail", (-4.85, 0, 0), (-1.0, 0, 0), [(0, 0.75), (0.08, 1.0), (0.2, 1.0), (0.22, 0.72), (1, 0.72)], 20)
    spun(p, "Hardware", (-4.75, 0, 0), (-3.55, 0, 0), [(0, 1.7), (0.2, 2.1), (0.8, 2.1), (1, 1.7)], 28)
    boltring(p, Vector((-4.75, 0, 0)), (0, -1, 0), (0, 0, 1), 1.55, 6, 0.2)
    # the leg
    leg = [(-4.25, 0, -1.6), (-4.35, 0, 3.0), (-4.4, 0, 7.5), (-4.2, 0, 10.2), (-3.2, 0, 11.5)]
    shell(p, "Primary", leg, [(1.5, 0.55), (1.45, 0.6), (1.4, 0.6), (1.6, 0.6), (1.9, 0.55)], (-1, 0, 0), 0, 1, Y, SQUARE)
    for z, w_ in ((3.4, 1.62), (8.3, 1.62)):  # U-bolted clamps
        p.slab("Hardware", face((-4.75, 0, z), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), box(-w_ - 0.2, -0.42, w_ + 0.2, 0.42, 0.15), 0.14, 0.04)
        for y in (-1.3, 1.3):
            p.bolt(frame((-4.8, y, z), (0, -1, 0), (0, 0, 1)), 0, 0, 0, 0.14)
    # warning stripes painted on a plate, and a rating plate
    stripes(p, face((-4.82, 0, 5.85), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 2.5, 2.9, 4, "Gold", "Hardware")
    # leaf springs: four curved leaves behind the leg
    for k in range(4):
        y = -2.05 - k * 0.34
        pts = [
            (-4.3, y + 0.55, 0.3 + k * 0.7),
            (-4.3, y - 0.15, 4.0 + k * 0.2),
            (-4.3, y - 0.1, 7.2 - k * 0.2),
            (-4.0, y + 0.7, 10.9 - k * 0.75),
        ]
        p.bent(
            "Detail" if k % 2 else "Hardware",
            curve([Vector(q) for q in pts], 5),
            [1.15] * len(curve([Vector(q) for q in pts], 5)),
            0.3,
            (1, 0, 0),
            0.06,
        )
    for z in (3.0, 6.0, 8.6):
        p.slab("Accent", face((-4.82, -2.65, z), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), box(-0.85, -0.3, 0.95, 0.3, 0.1), 0.05, 0.01)
    # the coil over in front, red spring around a steel rod
    spring(p, (-4.4, 2.55, 1.0), (-4.2, 2.75, 9.6), 0.68, 8, 0.17, "Red", "Detail")
    lug(p, (-4.55, 2.55, 0.8), (-3.5, 2.55, 0.8), 0.62)
    lug(p, (-4.55, 2.75, 9.9), (-3.4, 2.75, 9.9), 0.55)
    for y in (0.9, -0.9):
        p.horn("Hardware", [(-4.4, 0, 0.6), (-4.3, y * 2.7, 0.85)], [0.55, 0.42], 8)
    p.hose([(-4.75, 0.3, 11.2), (-4.78, 1.45, 9.0), (-4.76, 1.6, 4.5), (-4.75, 1.0, 1.7), (-3.8, 0.9, 1.4)], 0.16, "Accent")
    # the mounting plate on top, bolted through
    p.slab("Hardware", frame((0, 0, 11.4), X, Y), box(-4.95, -3.4, 2.4, 3.4, 0.9), 0.6, 0.12)
    p.slab("Primary", frame((0, 0, 11.3), X, Y), box(-4.5, -2.8, 1.9, 2.8, 0.7), 0.15, 0.03)
    for x in (-3.9, 1.3):
        for y in (-2.5, 2.5):
            p.bolt(frame((x, y, 11.4), Y, X), 0, 0, 0, 0.3)
            p.bolt(frame((x, y, 11.3), X, -Vector(Y)), 0, 0, 0, 0.22)
