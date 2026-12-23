"""Street wheel, "Racing Slick". A soft slick off a drag strip on a beadlock rim, with a drilled carbon brake that glows behind
its spokes and a still caliper that bites it. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Street"
PAINTS = dict(
    Primary="#1b66e0",
    Accent="#ffd21c",
    Hardware="#1b1b1f",
    Detail="#c4c8d0",
    Gold="#e3a21e",
    Red="#de2a1c",
    Ivory="#eeeae0",
)
MESHES = {
    "Detail.Fork": [("main", None)],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Gold", "Red"))],
    "Detail": [("*", ("Detail", "Ivory"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000


def brake_heat(point, _facing):
    """The swept face of the disc: dark red at the rim and the hub, orange and then yellow in the middle, a little uneven."""
    r = math.hypot(point.y, point.z)
    a = math.atan2(point.z, point.y)
    n = noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, r * 0.9)))
    hot = min(1, max(0, 1 - abs(r - 4.3) / 1.35 + 0.12 * n))
    low, mid, high = linear("#3a0503"), linear("#d4380a"), linear("#ffcf2e")
    near, far, t = (low, mid, hot * 2) if hot < 0.5 else (mid, high, hot * 2 - 1)
    return tuple(c + (h - c) * t for c, h in zip(near, far))


SHADES = {"Glow": brake_heat}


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
    """A plane on a face of the wheel, looking out along s: its second axis points away from the axle."""
    return face(W(a, r, x), W(a + math.pi / 2, 1), W(a, 1), Vector((s, 0, 0)))


def build():
    b = Remake("StreetWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    d = random.Random(5)
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    # the slick: a wide flat crown with no tread at all, square soft shoulders and a low fat side wall
    lathe(
        w,
        "Hardware",
        [(-2.4, 7.3), (-3.05, 7.6), (-3.35, 8.6), (-3.45, 9.6), (-3.35, 10.6), (-3.0, 11.12), (-2.4, 11.34), (2.4, 11.34),
         (3.0, 11.12), (3.35, 10.6), (3.45, 9.6), (3.35, 8.6), (3.05, 7.6), (2.4, 7.3), (1.9, 7.55), (-1.9, 7.55)],
        96,
    )  # fmt: skip
    # on the crown: two fine seams, rows of wear holes, the pit crew's painted marks and crumbs of hot rubber
    for x in (-2.25, 2.25):
        pipe(w, "Hardware", [W(TAU * i / 96, 11.34, x) for i in range(97)], 0.09, 6, 1)
    for x in (-0.42, 0.42):  # two racing stripes round the middle, broken where the tire was joined
        for a0 in (0.45, 0.45 + math.pi):
            lathe(w, "Accent", [(x - 0.2, 11.3), (x - 0.17, 11.39), (x + 0.17, 11.39), (x + 0.2, 11.3)], 44, a0, a0 + 2.75)
    for a in (0.2, 0.2 + math.pi):  # a chequered patch where the stripes stop
        for i in range(4):
            for j in range(6):
                if (i + j) % 2 == 0:
                    lathe(
                        w,
                        "Ivory",
                        [(-1.32 + j * 0.44, 11.3), (-1.32 + j * 0.44, 11.39), (-0.92 + j * 0.44, 11.39), (-0.92 + j * 0.44, 11.3)],
                        2,
                        a + i * 0.04 - 0.08,
                        a + i * 0.04 - 0.045,
                    )
    for i in range(18):
        a = TAU * i / 18
        for x in (-1.6, 1.6):
            spun(w, "Detail", W(a + 0.06 * x, 11.2, x), W(a + 0.06 * x, 11.39, x), [(0, 0.24), (0.8, 0.24), (1, 0.17)], 10)
    for i in range(6):  # painted arrows that show which way it rolls
        a = TAU * i / 6 + 0.2
        for x0, x1 in ((-1.9, 0), (1.9, 0)):
            pipe(
                w, "Accent" if i % 2 else "Ivory", [W(a, 11.33, x0), W(a + 0.09, 11.35, (x0 + x1) / 2), W(a + 0.17, 11.33, x1)], 0.14, 6, 4
            )
    for i in range(170):
        a = d.uniform(0, TAU)
        x = d.choice((-1, 1)) * d.uniform(2.35, 3.0)
        r = 11.28 - (abs(x) - 2.35) * 0.3
        w.horn(
            "Hardware",
            [W(a, r, x), W(a + 0.012, r + d.uniform(0.08, 0.2), x + d.uniform(-0.1, 0.1)), W(a + 0.03, r, x)],
            [0.06, d.uniform(0.09, 0.15), 0.05],
            5,
            0.7,
        )
    for s in (1, -1):
        # the wrinkle wall of a drag slick: soft folds that all lean one way
        for i in range(44):
            a = TAU * i / 44
            pipe(
                w,
                "Hardware",
                [W(a, 8.75, s * 3.38), W(a + 0.05, 9.55, s * 3.5), W(a + 0.13, 10.35, s * 3.38), W(a + 0.2, 10.85, s * 3.14)],
                lambda t: 0.06 + 0.13 * math.sin(math.pi * t),
                6,
                3,
            )
        # the compound band: eight yellow segments with a white tick line, so that the speed shows
        for i in range(8):
            a = TAU * i / 8
            lathe(w, "Accent", [(s * 3.2, 7.95), (s * 3.52, 8.05), (s * 3.55, 8.6), (s * 3.32, 8.7)], 9, a + 0.04, a + 0.62)
            for k in range(3):
                w.slab("Ivory", on_side(a + 0.68 + k * 0.034, 8.3, s * 3.3, s), box(-0.09, -0.34, 0.09, 0.34, 0.02), 0.16, 0.03)
        # the beadlock: a polished ring with a bolt every few degrees
        lathe(w, "Detail", [(s * 2.6, 6.55), (s * 3.3, 6.65), (s * 3.45, 6.9), (s * 3.45, 7.55), (s * 3.25, 7.8), (s * 2.6, 7.75)], 80)
        for i in range(24):
            a = TAU * i / 24
            c = W(a, 7.22, s * 3.4)
            spun(w, "Gold", c, c + Vector((s * (0.3 if s > 0 else 0.18), 0, 0)), [(0, 0.29), (0.35, 0.29), (0.4, 0.2), (1, 0.18)], 6)
        # the deep blue dish behind it
        lathe(w, "Primary", [(s * 3.05, 6.7), (s * 2.95, 6.3), (s * 2.3, 5.95), (s * 1.5, 5.9), (s * 1.5, 6.55), (s * 2.6, 6.7)], 80)
        # five pairs of thin spokes, forged, each with a keel
        for i in range(5):
            a = TAU * i / 5 + 0.31
            for k in (-1, 1):
                root = W(a + k * 0.2, 1.9, s * 2.55)
                mid = W(a + k * 0.14, 3.9, s * 2.3)
                tip = W(a + k * 0.27, 6.15, s * 2.45)
                w.horn("Primary", [root, mid, tip], [0.55, 0.36, 0.5], 6, 0.75, W(a + math.pi / 2, 1))
                pipe(
                    w,
                    "Detail",
                    [root + Vector((s * 0.42, 0, 0)), mid + Vector((s * 0.33, 0, 0)), tip + Vector((s * 0.37, 0, 0))],
                    0.09,
                    5,
                    4,
                )
                w.bolt(on_side(a + k * 0.27, 6.05, s * 2.85, s), 0, 0, 0, 0.17)
            w.slab("Primary", on_side(a, 0, s * 2.0, s), [(-0.8, 1.2), (0.8, 1.2), (0.62, 2.9), (0, 3.6), (-0.62, 2.9)], 0.8, 0.18)
            w.bolt(on_side(a, 2.55, s * 2.8, s), 0, 0, 0, 0.2)
        # the centre lock: one huge red nut with notches, a gold collar and the clip that holds it
        spun(w, "Detail", (s * 1.6, 0, 0), (s * 3.05, 0, 0), [(0, 2.35), (0.7, 2.3), (0.75, 2.0), (1, 1.95)], 36)
        spun(w, "Red", (s * 3.0, 0, 0), (s * 3.95, 0, 0), [(0, 1.55), (0.7, 1.55), (1, 1.2)], 10)
        for i in range(10):
            w.slab("Red", on_side(TAU * i / 10, 1.35, s * 3.1, s), box(-0.22, -0.2, 0.22, 0.45, 0.1), 0.5, 0.1)
        spun(w, "Gold", (s * 3.9, 0, 0), (s * 4.3, 0, 0), [(0, 0.75), (0.6, 0.7), (1, 0.45)], 20)
        pipe(w, "Detail", [(s * 4.2, -0.75, 0.3), (s * 4.45, -0.2, 0.55), (s * 4.45, 0.5, -0.1), (s * 4.25, 0.3, -0.75)], 0.09, 6, 5)
    # the brake disc: carbon, drilled in curved rows, hot all over its swept face
    lathe(w, "Hardware", [(-0.42, 2.0), (-0.42, 5.6), (-0.25, 5.8), (0.25, 5.8), (0.42, 5.6), (0.42, 2.0)], 64)
    hot = b.node("disc", (0, 0, 0), None, 0)
    for s in (1, -1):
        lathe(hot, "Glow", [(s * 0.4, 2.85), *((s * 0.52, r) for r in (2.9, 3.5, 4.1, 4.7, 5.2, 5.55)), (s * 0.4, 5.6)], 64)
        for i in range(15):
            for k in range(4):
                a = TAU * i / 15 + k * 0.085
                c = W(a, 3.3 + k * 0.62, s * 0.46)
                spun(w, "Hardware", c, c + Vector((s * 0.14, 0, 0)), [(0, 0.19), (0.7, 0.19), (1, 0.14)], 8)
        lathe(w, "Detail", [(s * 0.3, 2.25), (s * 0.85, 2.3), (s * 0.85, 2.85), (s * 0.3, 2.95)], 48)
        for i in range(10):
            w.bolt(on_side(TAU * i / 10, 2.58, s * 0.84, s), 0, 0, 0, 0.17)
    for i in range(48):  # the cooling vanes that show at the disc's rim
        a = TAU * i / 48
        w.slab(
            "Detail", face(W(a, 5.74), Vector((1, 0, 0)), W(a + math.pi / 2, 1), W(a, 1)), box(-0.34, -0.09, 0.34, 0.09, 0.02), 0.12, 0.02
        )
    caliper(p)
    fork(p)
    b.spots["disc"] = [0.6, 0, 0]
    b.shine = dict(
        Primary=(0.75, 0.26),
        Accent=(0.15, 0.4),
        Hardware=(0.05, 0.62),
        Detail=(0.9, 0.3),
        Gold=(1.0, 0.24),
        Red=(0.5, 0.28),
        Ivory=(0, 0.55),
    )
    return b


def caliper(p):
    """The still caliper over the back of the disc, yellow, with six pistons and its bleed screws."""
    a0, a1 = 1.75, 3.0
    for s in (1, -1):
        lathe(
            p, "Accent", [(s * 0.62, 3.9), (s * 1.0, 3.75), (s * 1.32, 4.1), (s * 1.32, 6.0), (s * 1.05, 6.25), (s * 0.62, 6.2)], 18, a0, a1
        )
        for k in range(3):
            a = a0 + 0.22 + k * 0.4
            c = W(a, 4.9, s * 1.25)
            spun(p, "Detail", c, c + Vector((s * 0.3, 0, 0)), [(0, 0.55), (0.5, 0.55), (0.6, 0.42), (1, 0.34)], 16)
            p.bolt(on_side(a + 0.19, 5.8, s * 1.3, s), 0, 0, 0, 0.17)
        pipe(p, "Red", [W(a0 + 0.1, 6.05, s * 1.2), W(a0 + 0.6, 6.2, s * 1.3), W(a1 - 0.1, 6.05, s * 1.2)], 0.13, 6, 6)
    lathe(p, "Accent", [(-1.05, 5.95), (-0.75, 6.25), (0.75, 6.25), (1.05, 5.95)], 18, a0, a1)
    # its bracket, down to the axle carrier
    for a in (a0 + 0.2, a1 - 0.2):
        p.horn("Hardware", [W(a, 1.3, -1.15), W(a, 3.0, -1.2), W(a, 4.1, -1.05)], [0.42, 0.34, 0.45], 8)


def fork(p):
    """The still arm on the inner side: a racing fork with two gold tubes, a carbon air scoop for the brake and braided lines."""
    # the axle and the machined foot that holds both tubes
    spun(p, "Detail", (-4.7, 0, 0), (-0.6, 0, 0), [(0, 0.8), (0.1, 1.05), (0.25, 1.05), (0.27, 0.8), (1, 0.8)], 24)
    foot = face((-4.45, 0, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0))
    p.slab(
        "Hardware",
        foot,
        [(-3.0, -0.8), (-2.2, -1.7), (2.2, -1.7), (3.0, -0.8), (3.0, 0.9), (1.9, 1.8), (-1.9, 1.8), (-3.0, 0.9)],
        0.42,
        0.14,
    )
    spun(p, "Red", (-4.5, 0, 0), (-4.82, 0, 0), [(0, 1.15), (0.6, 1.15), (1, 0.85)], 8)
    boltring(p, Vector((-4.78, 0, 0)), (0, -1, 0), (0, 0, 1), 1.55, 6, 0.19)
    for y in (-2.05, 2.05):
        x = -4.35
        # the black lower leg with two clamps, the polished slider and the gold tube above it
        spun(p, "Hardware", (x, y, -0.9), (x, y, 3.3), [(0, 0.55), (0.08, 0.78), (0.75, 0.68), (0.78, 0.72), (0.96, 0.72), (1, 0.55)], 20)
        spun(p, "Detail", (x, y, 3.1), (x, y, 5.6), [(0, 0.46), (1, 0.46)], 16)
        spun(p, "Gold", (x, y, 5.4), (x, y, 11.0), [(0, 0.6), (0.04, 0.68), (0.82, 0.68), (0.85, 0.72), (0.97, 0.72), (1, 0.6)], 24)
        for z in (5.75, 8.6):
            spun(p, "Hardware", (x, y, z), (x, y, z + 0.5), [(0, 0.62), (0.3, 0.72), (0.7, 0.72), (1, 0.62)], 20)
        for z in (0.6, 2.4):
            p.bolt(frame((-4.7, y, z), (0, -1, 0), (0, 0, 1)), 0, 0, 0, 0.2)
        spun(p, "Red", (x, y, 11.0), (x, y, 11.45), [(0, 0.5), (0.5, 0.5), (1, 0.3)], 8)
    # the triple clamps that tie the tubes together, and a small steering damper between them
    for z, h in ((7.2, 1.0), (10.0, 0.85)):
        p.slab(
            "Detail",
            frame((-4.35, 0, z), X, Y),
            [(-0.62, -2.9), (0.3, -3.05), (0.6, -1.6), (0.3, 0), (0.6, 1.6), (0.3, 3.05), (-0.62, 2.9)],
            h,
            0.2,
        )
        for y in (-0.85, 0.85):
            p.bolt(face((-4.82, y, z + h / 2), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), 0, 0, 0, 0.2)
    spring(p, (-4.38, 0, 1.6), (-4.38, 0, 7.1), 0.52, 6, 0.17, "Accent", "Detail")
    # the carbon scoop that feeds the brake: a flared mouth in front, a ribbed duct down to the hub
    p.horn("Hardware", [(-4.25, 8.6, 1.0), (-4.3, 6.8, 0.9), (-4.3, 4.6, 0.3), (-4.35, 3.0, -0.2)], [1.45, 1.1, 0.7, 0.55], 8, 0.45, Z)
    p.horn("Primary", [(-4.3, 8.4, 1.0), (-4.3, 8.9, 1.04), (-4.3, 9.3, 1.08)], [1.2, 1.55, 1.45], 8, 0.42, Z)
    for k in range(5):
        y = 4.3 + k * 0.7
        p.slab(
            "Detail",
            face((-4.72 - k * 0.01, y, 0.35 + k * 0.14), (0, -1, 0), (0, 0, 1), (-1, 0, 0)),
            box(-0.14, -0.55, 0.14, 0.55, 0.06),
            0.14,
            0.03,
        )
    # braided brake line from the plate to the caliper, and a second one with red fittings
    braid(
        p,
        [(-4.6, -1.0, 11.2), (-4.75, -2.95, 9.0), (-4.65, -3.2, 5.5), (-3.9, -3.5, 4.0), (-2.2, -3.8, 3.9), (-1.3, -4.3, 3.9)],
        0.19,
        "Red",
    )
    p.hose([(-4.7, 0.9, 11.2), (-4.78, 3.0, 9.6), (-4.75, 3.1, 4.5), (-4.6, 2.1, 1.2)], 0.14, "Red")
    # the mounting plate, milled, with its pockets and bolts
    p.slab("Hardware", frame((0, 0, 11.4), X, Y), box(-4.95, -3.6, 2.4, 3.6, 1.0), 0.6, 0.12)
    for y in (-1.1, 1.1):
        p.slab("Detail", frame((-0.6, y, 12.0 - 0.06), X, Y), box(-2.6, -0.14, 2.2, 0.14, 0.06), 0.06, 0.02)
    for y in (-2.2, 0, 2.2):
        p.slab("Primary", frame((-0.4, y, 11.3), X, Y), box(-1.9, -0.8, 1.9, 0.8, 0.4), 0.2, 0.04)
    for x in (-3.9, 1.6):
        for y in (-2.8, 2.8):
            p.bolt(frame((x, y, 11.45), Y, X), 0, 0, 0, 0.3)
            p.bolt(frame((x, y, 11.35), X, -Vector(Y)), 0, 0, 0, 0.22)
