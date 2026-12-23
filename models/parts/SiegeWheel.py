"""Siege wheel, "Juggernaut Wheel". The iron driving wheel of a steam traction engine, with diagonal strakes on the rim, red spokes
and a great drive gear, and a steam engine hung inside it: the wheel's crank pin drives a slotted yoke that pushes a piston to and
fro in a brass-barred glass cylinder full of lit steam. The axle is x, +x is the outer side, the mech is on top"""

from kit.remake import *  # noqa: F403
from kit.remake import linear

GRADE = "Siege"
PAINTS = dict(
    Primary="#14805c",
    Secondary="#80868e",
    Accent="#d22a1e",
    Hardware="#211f20",
    Detail="#ccd0d4",
    Copper="#d9783a",
    Gold="#eeb032",
    Red="#d22a1e",
    Ivory="#eee8d6",
)
MESHES = {
    # The yoke stands still with the engine: what rolls with the wheel would swing its rods through the frame.
    "Detail.Fork": [("main", None), ("slide", None)],
    # The lit glass and the oil lamp hang on the fork, so that they don't roll with the wheel.
    "Glow.Fork": [("lamp", None), ("oil", None)],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Gold", "Copper"))],
    "Accent": [("*", ("Accent", "Red", "Secondary", "Detail", "Ivory"))],
}
# The points give the glow its color, so the mesh itself is white.
GLOW = "#ffffff"
PLAIN = 9000
# How far the crank pin is from the axle, and where the cylinder lies: along y between two heads, at this x.
CRANK, CYL_X, CYL_Y0, CYL_Y1, CYL_R = 2.2, 3.15, 3.9, 9.2, 1.8


def steam_light(point, _facing):
    """The back of the cylinder: cold white where the steam is thick, deep blue towards the ends."""
    n = noise.noise(Vector((point.y * 0.9, point.z * 1.4, 0.5)))
    mid = abs(point.y - (CYL_Y0 + CYL_Y1) / 2) / 2.6
    hot = min(1, max(0, 0.95 - mid * 0.7 + 0.8 * n))
    return tuple(c + (h - c) * hot for c, h in zip(linear("#0d4a66"), linear("#d4f8ff")))


SHADES = {"Glow": steam_light}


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


def rim(w):
    """The wide iron tyre: two rows of slanted strakes, riveted flanges with a brass line and the T-ring inside."""
    lathe(
        w,
        "Hardware",
        [
            (-3.0, 9.6),
            (-3.3, 9.9),
            (-3.3, 10.75),
            (-3.0, 11.0),
            (3.0, 11.0),
            (3.3, 10.75),
            (3.3, 9.9),
            (3.0, 9.6),
            (2.4, 9.85),
            (-2.4, 9.85),
        ],
        90,
    )
    n = 22
    for s in (1, -1):
        for i in range(n):
            a = TAU * (i + (0 if s > 0 else 0.5)) / n
            rings = []
            for k in range(6):
                t = k / 5
                x, at = s * (0.1 + 3.15 * t), a + 0.27 * t
                top = 11.5 if t < 0.85 else 11.32
                rings.append(
                    [
                        tuple(W(at - 0.052, 10.9, x)),
                        tuple(W(at - 0.036, top, x)),
                        tuple(W(at + 0.036, top, x)),
                        tuple(W(at + 0.052, 10.9, x)),
                    ]
                )
            w.loft("Secondary", FLAT, rings)
            for t in (0.25, 0.7):
                c = W(a + 0.27 * t, 11.48, s * (0.1 + 3.15 * t))
                spun(w, "Detail", c, c + W(a + 0.27 * t, 0.13), [(0, 0.17), (0.6, 0.14), (1, 0.06)], 7)
        lathe(w, "Gold", [(s * 3.28, 10.02), (s * 3.46, 10.08), (s * 3.46, 10.32), (s * 3.28, 10.38)], 90)
        for i in range(44):
            w.rivet(on_side(TAU * i / 44, 10.66, s * 3.3, s), 0, 0, 0, 0.14)
        # the T-ring the spokes are riveted to
        lathe(w, "Accent", [(s * 0.5, 9.1), (s * 1.0, 9.05), (s * 1.1, 9.65), (s * 0.5, 9.75)], 80)


def spokes(w):
    """Sixteen flat red spokes that lean against each other in two planes, riveted at both ends."""
    n = 8
    for s, x, lean in ((1, 0.75, 0.33), (-1, -0.75, -0.33)):
        for i in range(n):
            a = TAU * i / n + (0 if s > 0 else math.pi / n)
            foot, head = W(a, 2.5, x), W(a + lean, 9.3, x)
            d = (head - foot).normalized()
            across_ = Vector((1, 0, 0)).cross(d).normalized()
            w.bent("Accent", [foot, foot.lerp(head, 0.5), head], [1.05, 0.8, 1.15], 0.42, across_, 0.1)
            pipe(
                w, "Gold", [foot.lerp(head, 0.14) + Vector((s * 0.27, 0, 0)), foot.lerp(head, 0.86) + Vector((s * 0.27, 0, 0))], 0.07, 5, 1
            )
            for t in (0.05, 0.93):
                c = foot.lerp(head, t)
                for side_ in (-0.24, 0.24):
                    at = c + across_ * side_ + Vector((s * 0.2, 0, 0))
                    spun(w, "Detail", at, at + Vector((s * 0.2, 0, 0)), [(0, 0.17), (0.6, 0.14), (1, 0.06)], 7)


def hub(w):
    """The hub drum with its brass hoops, and the crank pin that drives the yoke."""
    spun(w, "Hardware", (-1.5, 0, 0), (1.6, 0, 0), [(0, 2.6), (0.1, 3.0), (0.9, 3.0), (1, 2.6)], 40)
    for x in (-1.25, 1.35):
        lathe(w, "Gold", [(x - 0.2, 2.98), (x - 0.14, 3.16), (x + 0.14, 3.16), (x + 0.2, 2.98)], 56)
    spun(w, "Accent", (1.6, 0, 0), (2.5, 0, 0), [(0, 2.9), (0.5, 2.85), (0.8, 2.3), (1, 1.6)], 40)
    boltring(w, Vector((2.2, 0, 0)), (0, 1, 0), (0, 0, 1), 2.55, 12, 0.2)
    pin = W(math.pi / 2, CRANK)
    f = face((2.45, 0, 1.0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    w.slab("Secondary", f, [(-1.3, -1.6), (1.3, -1.6), (0.75, 1.9), (-0.75, 1.9)], 0.5, 0.15)
    # short, so that it turns behind the still yoke
    spun(w, "Detail", pin + Vector((2.7, 0, 0)), pin + Vector((3.1, 0, 0)), [(0, 0.55), (0.75, 0.5), (1, 0.5)], 20)
    spun(w, "Gold", pin + Vector((3.0, 0, 0)), pin + Vector((3.28, 0, 0)), [(0, 0.78), (0.6, 0.78), (1, 0.5)], 6)
    spun(w, "Gold", (2.5, 0, 0), (3.0, 0, 0), [(0, 1.15), (0.5, 1.1), (1, 0.6)], 24)


def drive_gear(w):
    """The great spur gear bolted to the inner side of the wheel."""
    n, r = 44, 7.3
    for i in range(n):
        a = TAU * i / n
        rings = []
        for x in (-2.75, -1.85):
            rings.append(
                [tuple(W(a - 0.05, r, x)), tuple(W(a - 0.028, r + 0.7, x)), tuple(W(a + 0.028, r + 0.7, x)), tuple(W(a + 0.05, r, x))]
            )
        w.loft("Secondary", FLAT, rings)
    lathe(w, "Secondary", [(-2.7, 6.3), (-2.75, 7.35), (-1.9, 7.35), (-1.9, 6.3)], 88)
    lathe(w, "Gold", [(-2.9, 6.55), (-2.9, 6.9), (-2.7, 6.95), (-2.7, 6.5)], 72)
    for i in range(6):
        a = TAU * i / 6 + 0.26
        f = on_side(a, 0, -1.9, -1)
        w.slab("Secondary", f, [(-0.8, 2.7), (0.8, 2.7), (0.45, 6.45), (-0.45, 6.45)], 0.65, 0.16)
        w.bolt(on_side(a, 5.7, -2.55, -1), 0, 0, 0, 0.3)
        w.bolt(on_side(a, 3.5, -2.55, -1), 0, 0, 0, 0.3)
    for i in range(22):
        w.rivet(on_side(TAU * i / 22, 6.72, -2.88, -1), 0, 0, 0, 0.13)


def yoke(q):
    """The slotted yoke, its two rods and the piston: all of it slides along y."""
    x = 3.75
    for y in (-0.75, 0.75):
        q.slab("Detail", face((x - 0.3, y, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), box(-0.24, -3.0, 0.24, 3.0, 0.14), 0.6, 0.12)
    for z in (-3.05, 3.05):
        q.slab("Gold", face((x - 0.38, 0, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), box(-1.15, -0.36, 1.15, 0.36, 0.2), 0.76, 0.14)
        for y in (-0.75, 0.75):
            q.bolt(face((x + 0.38, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 0, 0, 0, 0.22)
    # the crosshead bearing in the middle, over the axle
    spun(q, "Gold", (x - 0.2, 0, 0), (x + 0.75, 0, 0), [(0, 1.35), (0.6, 1.3), (0.75, 0.85), (1, 0.55)], 24)
    for y in (-0.75, 0.75):
        q.slab("Detail", face((x, y * 0.5, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), box(-0.5, -0.45, 0.5, 0.45, 0.15), 0.5, 0.1)
    for d in (1, -1):
        spun(q, "Gold", (CYL_X, d * 0.8, 0), (CYL_X, d * 1.7, 0), [(0, 0.66), (0.7, 0.62), (1, 0.45)], 12)
    mid = (CYL_Y0 + CYL_Y1) / 2
    spun(q, "Detail", (CYL_X, 1.6, 0), (CYL_X, mid, 0), [(0, 0.34), (1, 0.34)], 14)
    spun(q, "Detail", (CYL_X, -1.6, 0), (CYL_X, -5.8, 0), [(0, 0.34), (1, 0.34)], 14)
    # the piston with its two rings
    spun(
        q,
        "Red",
        (CYL_X, mid - 0.38, 0),
        (CYL_X, mid + 0.38, 0),
        [
            (0, 0.9),
            (0.08, 1.18),
            (0.2, 1.18),
            (0.22, 1.05),
            (0.36, 1.05),
            (0.38, 1.18),
            (0.62, 1.18),
            (0.64, 1.05),
            (0.78, 1.05),
            (0.8, 1.18),
            (0.92, 1.18),
            (1, 0.9),
        ],
        32,
    )


def engine(p, lamp):
    """What stands still on the outer side: the barred cylinder, the steam dome behind, two guide rails and the hanger."""
    c = lambda y, z=0.0: Vector((CYL_X, y, z))
    mid = (CYL_Y0 + CYL_Y1) / 2
    # the heads, with their bolts, and eight brass bars between them
    for y, d in ((CYL_Y0, 1), (CYL_Y1, -1)):
        spun(p, "Primary", c(y), c(y + d * 0.75), [(0, CYL_R * 0.8), (0.12, CYL_R + 0.05), (0.75, CYL_R + 0.05), (1, CYL_R - 0.12)], 36)
        lathe_y(p, "Gold", CYL_X, y + d * 0.62, y + d * 0.92, CYL_R - 0.25, CYL_R + 0.08)
        for i in range(10):
            a = TAU * i / 10
            at = c(y + d * 0.02) + Vector((math.cos(a), 0, math.sin(a))) * (CYL_R - 0.28)
            spun(p, "Detail", at, at - Vector((0, d * 0.22, 0)), [(0, 0.15), (1, 0.12)], 6)
    for a, r in ((-104, 0.24), (-40, 0.13), (40, 0.13), (104, 0.24)):
        off = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) * (CYL_R - 0.08)
        pipe(p, "Gold", [c(CYL_Y0 + 0.6) + off, c(CYL_Y1 - 0.6) + off], r, 8, 1)
    way = [c(mid) + Vector((math.cos(a), 0, math.sin(a))) * (CYL_R + 0.03) for a in (math.radians(-105 + 210 * k / 18) for k in range(19))]
    pipe(p, "Gold", way, 0.14, 8, 1)
    # the glass back: curved, lit from the steam
    rings = []
    for k in range(13):
        a = math.radians(105 + 150 * k / 12)
        v = Vector((math.cos(a), 0, math.sin(a))) * (CYL_R - 0.1)
        rings.append([tuple(c(y) + v) for y in (CYL_Y0 + 0.7, *(CYL_Y0 + 0.7 + (CYL_Y1 - CYL_Y0 - 1.4) * j / 8 for j in range(1, 9)))])
    bm = lamp.mesh["Glow"]
    made = [[bm.verts.new(v) for v in ring] for ring in rings]
    for low, high in zip(made, made[1:]):
        for j in range(len(low) - 1):
            bm.faces.new((low[j], low[j + 1], high[j + 1], high[j]))
    # the jacket behind the glass
    for y in (CYL_Y0 + 1.1, mid, CYL_Y1 - 1.1):
        pipe(
            p,
            "Hardware",
            [c(y) + Vector((math.cos(a), 0, math.sin(a))) * (CYL_R + 0.02) for a in (math.radians(100 + 160 * k / 14) for k in range(15))],
            0.22,
            6,
            1,
        )
    # the valve chest on top with its steam pipe, and drain cocks below
    p.slab("Primary", face((CYL_X, mid, CYL_R - 0.1), (0, 1, 0), (1, 0, 0), (0, 0, 1)), box(-1.6, -0.8, 1.6, 0.8, 0.35), 0.95, 0.18)
    for y in (-1.1, 0, 1.1):
        p.bolt(frame((CYL_X, mid + y, CYL_R + 0.85), X, Y), 0, 0, 0, 0.2)
    pipe(
        p,
        "Copper",
        [
            (CYL_X, mid - 1.0, CYL_R + 0.7),
            (CYL_X, mid - 1.6, 3.9),
            (CYL_X + 0.2, 3.0, 4.6),
            (CYL_X + 0.4, -3.0, 4.6),
            (CYL_X, -6.6, 3.4),
            (CYL_X, -6.9, 1.6),
        ],
        0.34,
        10,
        5,
    )
    for y, z in ((mid - 1.45, 3.4), (3.0, 4.6), (-3.0, 4.6)):
        spun(p, "Gold", (CYL_X + 0.1, y - 0.22, z), (CYL_X + 0.1, y + 0.22, z), [(0, 0.52), (1, 0.52)], 8)
    for y in (CYL_Y0 + 0.5, CYL_Y1 - 0.5):
        spun(p, "Gold", (CYL_X, y, -CYL_R), (CYL_X, y, -CYL_R - 0.75), [(0, 0.28), (0.5, 0.2), (0.7, 0.3), (1, 0.14)], 10)
    # the steam dome behind, in green lagging with brass bands, a gauge and a whistle
    spun(p, "Primary", c(-4.5), c(-8.7), [(0, 0.9), (0.07, 1.55), (0.93, 1.55), (1, 1.0)], 32)
    for y in (-5.0, -6.6, -8.2):
        lathe_y(p, "Gold", CYL_X, y - 0.2, y + 0.2, 1.4, 1.68)
    for y in (-5.8, -7.4):
        for i in range(7):
            a = math.radians(-90 + 30 * i)
            p.rivet(frame(c(y) + Vector((math.cos(a), 0, math.sin(a))) * 1.55, (0, 1, 0), (-math.sin(a), 0, math.cos(a))), 0, 0, 0, 0.13)
    spun(p, "Gold", c(-8.6), c(-9.3), [(0, 0.8), (0.5, 0.95), (1, 0.4)], 20)
    gauge(p, frame((CYL_X + 1.45, -6.6, 0), (0, 1, 0), (0, 0, 1)), 0.85, "Gold")
    spun(p, "Gold", (CYL_X, -5.3, 1.5), (CYL_X, -5.3, 3.3), [(0, 0.3), (0.3, 0.24), (0.42, 0.5), (0.7, 0.45), (0.8, 0.2), (1, 0.26)], 12)
    # two guide rails that tie the engine together
    for z in (-3.75, 3.75):
        way = [(CYL_X, -6.6, z * 0.38), (CYL_X, -4.6, z), (CYL_X, 4.0, z), (CYL_X, 4.7, z * 0.38)]
        pipe(p, "Detail", way, 0.3, 10, 1)
        for y in (-3.4, 3.2):
            spun(p, "Gold", (CYL_X, y - 0.3, z), (CYL_X, y + 0.3, z), [(0, 0.48), (1, 0.48)], 12)
    # the hanger from the mounting plate, down the outer side
    for y in (-3.4, 3.2):
        way = [(3.6, y * 0.7, 11.4), (4.45, y * 0.85, 10.0), (4.5, y, 7.0), (4.1, y, 4.0)]
        p.bent("Primary", curve([Vector(v) for v in way], 5), [1.0] * len(curve([Vector(v) for v in way], 5)), 0.55, (0, 1, 0), 0.12)
        p.bolt(face((4.8, y, 7.0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), 0, 0, 0, 0.24)
    p.piston((4.4, -2.6, 9.4), (4.4, 2.5, 6.4), 0.3, 0.45)


def lathe_y(q, ch, x, y0, y1, r0, r1):
    """A band around the cylinder's axis."""
    prof = [(y0, r0), (y0, r1 - 0.05), (y0 + 0.05, r1), (y1 - 0.05, r1), (y1, r1 - 0.05), (y1, r0)]
    q.loft(
        ch, FLAT, [[(x + math.cos(TAU * i / 36) * r, y, math.sin(TAU * i / 36) * r) for i in range(36)] for y, r in prof + prof[:1]], False
    )


def fork(p, oil):
    """The still arm on the inner side: a riveted green arm, a brass oil lamp, a water barrel and the axle box."""
    spun(p, "Detail", (-4.2, 0, 0), (2.0, 0, 0), [(0, 1.0), (1, 1.0)], 20)
    spun(p, "Primary", (-4.85, 0, 0), (-3.0, 0, 0), [(0, 1.7), (0.2, 2.35), (0.8, 2.35), (1, 1.9)], 32)
    boltring(p, Vector((-4.85, 0, 0)), (0, -1, 0), (0, 0, 1), 1.75, 8, 0.24)
    spun(p, "Gold", (-5.0, 0, 0), (-4.8, 0, 0), [(0, 1.1), (1, 0.8)], 6)
    leg = [(-4.25, 0, 1.4), (-4.4, 0, 5.0), (-4.45, 0, 8.4), (-4.2, 0, 10.4), (-3.2, 0, 11.5)]
    shell(p, "Primary", leg, [(2.1, 0.5), (1.5, 0.5), (1.45, 0.5), (1.8, 0.5), (2.4, 0.5)], (-1, 0, 0), 0, 1, Y, SQUARE)
    for y in (-1.0, 1.0):
        for k in range(7):
            p.rivet(frame((-4.72, y, 2.6 + k * 1.1), (0, -1, 0), (0, 0, 1)), 0, 0, 0, 0.14)
    pipe(p, "Gold", [(-4.85, -0.45, 2.4), (-4.9, -0.45, 9.8)], 0.08, 6, 1)
    pipe(p, "Gold", [(-4.85, 0.45, 2.4), (-4.9, 0.45, 9.8)], 0.08, 6, 1)
    # leaf spring over the axle box
    for k in range(4):
        z, w_ = 2.4 + k * 0.34, 3.6 - k * 0.6
        pts = curve([Vector((-4.55, -w_, z + 0.6)), Vector((-4.55, 0, z)), Vector((-4.55, w_, z + 0.6))], 7)
        p.bent("Secondary" if k % 2 else "Hardware", pts, [0.75] * len(pts), 0.28, (1, 0, 0), 0.06)
    # water barrel behind, lamp in front
    spun(p, "Copper", (-4.0, -3.9, 4.3), (-4.0, -3.9, 8.3), [(0, 0.75), (0.1, 0.98), (0.5, 1.05), (0.9, 0.98), (1, 0.75)], 24)
    for z in (4.8, 6.3, 7.8):
        spun(p, "Hardware", (-4.0, -3.9, z - 0.14), (-4.0, -3.9, z + 0.14), [(0, 1.09), (1, 1.09)], 24)
    p.horn("Hardware", [(-4.3, -1.3, 6.3), (-4.1, -3.0, 6.3)], [0.32, 0.32], 8)
    p.slab("Gold", frame((-4.1, 3.5, 5.3), X, Y), box(-0.75, -0.75, 0.75, 0.75, 0.25), 0.35, 0.1)
    oil.slab("Glow", frame((-4.1, 3.5, 5.65), X, Y), box(-0.55, -0.55, 0.55, 0.55, 0.2), 1.3, 0.08)
    for x in (-0.6, 0.6):
        for y in (-0.6, 0.6):
            pipe(p, "Gold", [(-4.1 + x, 3.5 + y, 5.5), (-4.1 + x, 3.5 + y, 7.1)], 0.1, 6, 1)
    spun(p, "Gold", (-4.1, 3.5, 6.95), (-4.1, 3.5, 8.1), [(0, 0.95), (0.2, 0.9), (0.6, 0.35), (0.75, 0.45), (1, 0.2)], 6)
    p.horn("Hardware", [(-4.3, 1.3, 7.6), (-4.1, 2.8, 7.9), (-4.1, 3.5, 8.0)], [0.26, 0.2, 0.18], 8)
    # the mounting plate
    p.slab("Hardware", frame((0, 0, 11.4), X, Y), box(-4.95, -3.6, 4.6, 3.6, 0.9), 0.6, 0.12)
    p.slab("Primary", frame((0, 0, 11.3), X, Y), box(-4.5, -3.0, 4.2, 3.0, 0.7), 0.15, 0.03)
    for x in (-3.9, 0, 3.6):
        for y in (-2.8, 2.8):
            p.bolt(frame((x, y, 11.3), X, -Vector(Y)), 0, 0, 0, 0.24)


def build():
    b = Remake("SiegeWheel", (10, 24, 24), PAINTS, MESHES)
    p = b.main
    w = b.node("wheel", (0, 0, 0), None, 0.05)
    slide = b.node("slide", (0, 0, 0), None, 0.05)
    lamp = b.node("lamp", (0, 0, 0), None, 0)
    rim(w)
    spokes(w)
    hub(w)
    drive_gear(w)
    yoke(slide)
    engine(p, lamp)
    fork(p, b.node("oil", (0, 0, 0), None, 0))
    b.round = (1, 2)
    b.spots["crank"] = [CRANK]
    b.spots["cyl"] = [CYL_X, CYL_Y0, CYL_Y1, CYL_R]
    b.shine = dict(
        Primary=(0.45, 0.4),
        Secondary=(0.75, 0.45),
        Accent=(0.35, 0.42),
        Hardware=(0.3, 0.65),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.3),
        Gold=(0.95, 0.28),
        Red=(0.35, 0.4),
        Ivory=(0, 0.6),
    )
    chips(p, 50, 3, "Primary", 0.8)
    return b
