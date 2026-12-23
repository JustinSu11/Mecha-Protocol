"""Junk hover stabilizer, "Washing Drum". A washing machine without its cabinet: the tub hangs on two springs in a welded frame and
rests on two dampers, and its drum spins the laundry to keep the mech level. The door looks to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#2a62b8",
    Secondary="#8fd0c2",
    Accent="#c25a1e",
    Hardware="#201e1f",
    Detail="#c3c6c8",
    Red="#d5261f",
    Gold="#f2b21c",
    Ivory="#f1ead9",
    Copper="#d0743a",
    Rock="#8d877c",
    Void="#4b4a52",
)
MESHES = {
    "Detail.HaloA": [("drum*", None)],
    "Secondary": [("*", ("Secondary", "Ivory", "Primary"))],
    "Accent": [("*", ("Accent", "Red", "Gold", "Copper"))],
    "Hardware": [("*", ("Hardware", "Rock", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#a8fbff"
PLAIN = 9000
# The middle of the tub: the drum spins around the y line through it.
MID = Vector((0, 0, -0.25))


def soap(point, _facing):
    """The light behind the drum is white in the middle and turquoise at its rim."""
    r = min(1, math.hypot(point.x, point.z - MID.z) / 3.0)
    return (1 - 0.78 * r, 1 - 0.18 * r, 1)


SHADES = {"Glow": soap}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    """A square bar from a to b with cut edges."""
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def at(a, r, y):
    """A point at angle a and radius r around the drum's axis."""
    return MID + across(a)[0] * r + yv(y)


def cloth(q, ch, a0, a1, r, y0, y1, seed, thick=0.45, fold=0.3, n=22):
    """A piece of laundry that the spin pressed against the drum: a thick sheet bent around the axis, with folds."""
    d = random.Random(seed)
    k1, k2 = d.uniform(0, 6), d.uniform(0, 6)
    rings = []
    for i in range(n + 1):
        t = i / n
        a = a0 + (a1 - a0) * t
        end = 0.45 if i in (0, n) else 1
        outer, inner = [], []
        for j in range(7):
            u = j / 6
            y = y0 + (y1 - y0) * u + 0.22 * math.sin(t * 9 + k1) * (u - 0.5)
            w = fold * (0.55 * math.sin(t * 13 + u * 5 + k1) + 0.45 * math.sin(t * 7 - u * 9 + k2))
            h = thick * end * (0.55 if j in (0, 6) else 1)
            outer.append(tuple(at(a, r + w + h / 2, y)))
            inner.append(tuple(at(a, r + w - h / 2, y)))
        rings.append(outer + inner[::-1])
    q.loft(ch, FLAT, rings)


def sock(q, ch, band, pts, r):
    """A sock: a bent tube with a fat heel and toe, and two stripes."""
    path = pipe(q, ch, pts, lambda t: r * (1 + 0.25 * math.exp(-(((t - 0.55) / 0.12) ** 2)) - 0.12 * t), 10, 6)
    for i, j in ((3, 5), (7, 9)):
        pipe(q, band, path[i : j + 1], r * 1.1, 10, 1)


def build():
    b = Remake("JunkHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    trim = b.node("trim", ornament=True)
    rr = random.Random(7)
    move = Matrix.Translation(MID)
    # the foot: an eight sided mounting plate on rubber pads, with bolts
    p.slab("Hardware", frame((0, 0, -6), X, Y), poly(8, 5.3, TAU / 16), 0.55, 0.14)
    p.slab("Accent", frame((0, 0, -5.55), X, Y), box(-4.9, -3.9, 4.9, 3.9, 0.7), 0.35, 0.1)
    boltring(p, (0, 0, -5.45), X, Y, 4.55, 8, 0.27, TAU / 16)
    # the welded frame: four posts of angle iron, rails at the top and two braces on each side
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 4.95, sy * 3.55
            bar(p, "Accent", (x, y, -5.4), (x, y, 4.35), 0.72)
            bar(p, "Hardware", (x, y, -5.4), (x, y, -4.55), 1.05)
            p.slab(
                "Detail",
                face((x, y + sy * 0.37, 3.9), X, Z, yv(sy)),
                [(-0.35, -0.75), (0.35, -0.75), (0.35, 0.4), (-0.35, 0.4)],
                0.12,
                0.03,
            )
            for z in (3.45, 4.05):
                p.bolt(face((x, y + sy * 0.48, z), X, Z, yv(sy)), 0, 0, 0, 0.17)
            for z in (-3.4, -1.0, 1.4):
                trim.rivet(face((x + sx * 0.36, y, z), Y, Z, (sx, 0, 0)), 0, 0, 0, 0.13)
        bar(p, "Accent", (sx * 4.95, -3.55, 4.4), (sx * 4.95, 3.55, 4.4), 0.7)
        bar(p, "Detail", (sx * 5.02, -3.4, -4.7), (sx * 5.02, 3.4, -1.4), 0.2, 0.42)
        bar(p, "Detail", (sx * 5.14, 3.4, -4.7), (sx * 5.14, -3.4, -1.4), 0.2, 0.42)
        p.bolt(face((sx * 5.24, 0, -3.05), Y, Z, (sx, 0, 0)), 0, 0, 0, 0.3)
    for sy in (-1, 1):
        bar(p, "Accent", (-4.95, sy * 3.55, 4.4), (4.95, sy * 3.55, 4.4), 0.7)
    bar(p, "Accent", (-4.95, 0.1, 4.4), (4.95, 0.1, 4.4), 0.6)
    # the outer tub: two enamel halves with a clamped seam, open at the front
    tube(p, "Secondary", [(-3.0, 3.05), (-3.2, 3.35), (-3.15, 3.85), (-2.75, 4.2), (-0.35, 4.3), (-0.35, 3.55), (-2.7, 3.5)], 48, move)
    tube(p, "Secondary", [(0.35, 4.3), (2.5, 4.2), (3.05, 3.8), (3.2, 2.9), (2.95, 2.8), (2.7, 3.55), (0.35, 3.55)], 48, move)
    hoop(p, "Detail", -0.4, 0.4, 3.9, 4.55, 0.12, 48, move)
    hoop(p, "Hardware", -0.12, 0.12, 4.5, 4.68, 0.05, 48, move)
    for i in range(12):
        a = TAU * i / 12 + 0.13
        e, t = across(a)
        p.slab("Hardware", face(at(a, 4.52, 0), t, yv(1), e), box(-0.28, -0.55, 0.28, 0.55, 0.08), 0.26, 0.05)
        p.bolt(face(at(a, 4.78, 0), t, yv(1), e), 0, 0, 0, 0.17)
    # strengthening ribs pressed into the tub
    for i in range(16):
        a = TAU * i / 16 + 0.06
        for y0, y1 in ((-2.55, -0.55), (0.55, 2.3)):
            bar(p, "Secondary", at(a, 4.24, y0), at(a, 4.24, y1), 0.34, 0.26)
    # the door: the black rubber boot, the chrome ring with its bolts, a hinge and a handle
    hoop(p, "Hardware", -3.75, -3.1, 2.72, 3.42, 0.18, 48, move)
    tube(p, "Hardware", [(-3.55, 2.75), (-3.95, 2.82), (-4.0, 3.02), (-3.7, 3.05)], 48, move)
    tube(p, "Detail", [(-3.7, 3.08), (-4.15, 3.1), (-4.55, 3.35), (-4.5, 3.75), (-4.1, 3.98), (-3.7, 3.9)], 48, move)
    hoop(p, "Accent", -3.75, -3.35, 3.55, 4.08, 0.08, 48, move)
    for i in range(14):
        a = TAU * i / 14 + 0.2
        e, t = across(a)
        p.bolt(face(at(a, 3.72, -4.22), t, -across(a)[0], yv(-1)), 0, 0, 0, 0.16)
    for z in (0.95, -0.95):
        bar(p, "Detail", at(math.pi - z * 0.28, 3.6, -4.25), at(math.pi - z * 0.28, 5.0, -3.9), 0.55, 0.45)
        spun(
            p,
            "Hardware",
            at(math.pi - z * 0.28, 5.0, -3.9) - Vector((0, 0, 0.35)),
            at(math.pi - z * 0.28, 5.0, -3.9) + Vector((0, 0, 0.35)),
            ring(0, 0.34, 0.7, 0.08),
            10,
        )
    f = face(at(0.0, 3.68, -4.4), X, Z, yv(-1))
    p.slab("Red", f, [(-0.35, -1.0), (0.45, -0.75), (0.6, 0.0), (0.45, 0.75), (-0.35, 1.0), (-0.05, 0.0)], 0.5, 0.14)
    # concrete counterweights: a block on top and a half ring under the door, each held by long bolts
    for y, w, h in ((-1.55, 3.3, 1.2), (1.75, 2.9, 0.95)):
        p.slab("Rock", frame((0, y, 4.65), X, yv(1)), box(-w, -1.35, w, 1.35, 0.6), h, 0.22)
        for x in (-w + 0.75, w - 0.75):
            p.bolt(frame((x, y, 4.65 + h - 0.05), X, Y), 0, 0, 0, 0.32)
        p.loop("Hardware", [(-0.55, y, 4.55 + h), (-0.3, y, 5.0 + h), (0.3, y, 5.0 + h), (0.55, y, 4.55 + h)], 0.13, 8)
    arc(
        p,
        "Rock",
        move @ Matrix.Translation((0, -3.45, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"),
        4.1,
        4.72,
        math.pi * 1.17,
        math.pi * 1.83,
        -0.35,
        0.35,
        0.15,
        16,
    )
    for a in (math.pi * 1.25, math.pi * 1.5, math.pi * 1.75):
        e, t = across(a)
        p.bolt(face(at(a, 4.4, -3.82), t, e, yv(-1)), 0, 0, 0, 0.26)
    label(trim, face((0, -2.92, 5.25), X, Z, yv(-1)), 1.9, 0.95, "Gold", 3, 5)
    stripes(trim, face((2.1, -2.92, 5.25), X, Z, yv(-1)), 1.4, 0.7, 4)
    # two red springs carry the tub, two friction dampers hold it from below
    for sx in (-1, 1):
        top, low = Vector((sx * 4.75, -0.0, 4.2)), at(math.pi / 2 - sx * 1.05, 4.45, 0.0)
        low = low + Vector((sx * 0.25, 0, 0.1))
        spring(p, low.lerp(top, 0.05), top, 0.42, 7, 0.14, "Red", None)
        for e in (top, low):
            p.loop("Detail", [e + Vector((math.cos(TAU * k / 8) * 0.28, 0, math.sin(TAU * k / 8) * 0.28)) for k in range(8)], 0.11, 6)
        a, c = Vector((sx * 3.9, -1.9, -5.2)), at(math.pi * 1.5 + sx * 0.62, 4.2, -1.9)
        p.piston(a, c, 0.44, 0.4)
        for e in (a, c):
            spun(p, "Gold", e - yv(0.45), e + yv(0.45), ring(0, 0.36, 0.9, 0.08), 12)
    # behind: the big belt pulley that turns with the drum, the motor below and its belt
    spun(p, "Secondary", yv(2.7), yv(3.05), [(0, 2.95), (0.7, 2.95), (1, 2.7)], 40)  # the closed back of the tub
    w = b.node("drumpulley", MID)
    # a cast iron wheel with a groove for the belt, five bent spokes and a fat hub
    tube(
        w,
        "Void",
        [(3.3, 2.15), (3.3, 2.85), (3.45, 3.0), (3.6, 2.6), (3.75, 3.0), (3.9, 2.85), (3.9, 2.15), (3.75, 2.05), (3.45, 2.05)],
        40,
    )
    spun(w, "Void", yv(3.0), yv(4.05), [(0, 0.85), (0.8, 0.8), (0.9, 0.5), (1, 0.5)], 16)
    for i in range(5):
        pts = [across(TAU * i / 5 + 0.3 + turn)[0] * r + yv(3.6) for r, turn in ((0.6, 0), (1.4, 0.22), (2.2, 0.12))]
        for u, v in zip(pts, pts[1:]):
            bar(w, "Void", u, v, 0.5, 0.3)
    boltring(w, yv(4.05), X, Z, 0.01, 1, 0.3)
    motor = Vector((2.5, 3.3, -4.35))
    spun(
        p,
        "Hardware",
        motor - yv(1.6),
        motor + yv(0.3),
        [(0, 0.75), (0.08, 1.0), (0.3, 1.02), (0.32, 0.8), (0.68, 0.8), (0.7, 1.02), (0.92, 1.0), (1, 0.75)],
        24,
    )
    coil(p, "Copper", motor - yv(1.1), motor - yv(0.2), 0.88, 9, 0.07, 5, 18)
    spun(p, "Detail", motor + yv(0.3), motor + yv(0.75), [(0, 0.42), (0.5, 0.36), (1, 0.48)], 16)
    bar(p, "Accent", (motor.x, 2.0, -5.3), (motor.x, 2.0, -4.4), 1.6, 0.8)
    belt_pts = [
        MID + Vector((-2.68, 3.6, 0.0)),
        MID + Vector((-1.9, 3.6, 1.9)),
        MID + Vector((0.0, 3.6, 2.68)),
        MID + Vector((1.9, 3.6, 1.9)),
        MID + Vector((2.68, 3.6, 0.0)),
        Vector((motor.x + 0.55, 3.6, motor.z)),
        Vector((motor.x, 3.6, motor.z - 0.5)),
        Vector((motor.x - 0.55, 3.6, motor.z)),
    ]
    pipe(p, "Hardware", belt_pts + belt_pts[:1], 0.22, 8, 1)
    # hoses: the corrugated drain under the tub and two water hoses, a red and a blue one
    pipe(
        p,
        "Hardware",
        [at(math.pi * 1.5, 4.1, 1.2), (-1.4, 1.8, -5.0), (-3.6, 2.6, -4.6), (-4.3, 3.9, -3.0), (-3.6, 4.6, -1.0)],
        lambda t: 0.42 + 0.07 * (int(t * 36) % 2),
        10,
        8,
    )
    for x, ch in ((-2.4, "Red"), (-3.4, "Primary")):
        braid(p, [(x, 3.2, 2.2), (x - 0.3, 4.6, 2.9), (x - 0.5, 4.9, 4.2), (x - 0.4, 3.9, 5.1)], 0.24, "Gold", ch)
    # the junk: an old control panel on the front rail with its knob and lamps, a repair plate and tape
    f = face((-2.55, -3.98, 4.3), X, Z, yv(-1))
    p.slab("Ivory", f, box(-1.7, -0.62, 1.7, 0.62, 0.2), 0.3, 0.08)
    spun(p, "Detail", (-3.6, -4.25, 4.3), (-3.6, -4.75, 4.3), [(0, 0.5), (0.3, 0.46), (0.85, 0.42), (1, 0.3)], 14)
    bar(p, "Hardware", (-3.6, -4.78, 4.17), (-3.6, -4.78, 4.7), 0.14)
    for x, ch in ((-2.7, "Red"), (-2.15, "Gold"), (-1.6, "Primary")):
        spun(p, ch, (x, -4.25, 4.3), (x, -4.45, 4.3), [(0, 0.2), (0.7, 0.2), (1, 0.1)], 10)
    gauge(trim, face((3.3, -3.98, 4.4), X, Z, yv(-1)), 0.62, "Accent")
    f = face(at(0.55, 4.28, -1.5), across(0.55)[1], yv(1), across(0.55)[0])
    trim.patch("Accent", f, 0, 0, 1.9, 1.6, 0.14, True)
    f = face(at(2.5, 4.28, 1.4), across(2.5)[1], yv(1), across(2.5)[0])
    trim.patch("Ivory", f, 0, 0, 1.7, 1.4, -0.2)
    # suds that dried on the boot
    for i in range(26):
        a = math.pi * 1.5 + rr.gauss(0, 0.45)
        trim.ball("Ivory", at(a, 3.0 + rr.uniform(-0.05, 0.3), -3.85 - rr.uniform(0, 0.2)), rr.uniform(0.12, 0.32), 10)
    # inside: the steel drum with its holes and three lifters, and the light behind its open back
    d = b.node("drum", MID)
    tube(d, "Detail", [(-3.05, 2.55), (-3.35, 2.6), (-3.3, 2.95), (2.0, 3.0), (2.05, 2.7), (-2.9, 2.72)], 44)
    for i in range(26):
        for k in range(8):
            a = TAU * (i + 0.5 * (k % 2)) / 26
            e, t = across(a)
            spun(d, "Hardware", e * 2.76 + yv(-2.6 + k * 0.62), e * 2.6 + yv(-2.6 + k * 0.62), [(0, 0.15), (1, 0.12)], 6)
    for i in range(3):
        e, t = across(TAU * i / 3 + 0.5)
        d.slab(
            "Detail",
            along(e * 2.7 + yv(-2.8), e * 2.7 + yv(1.9), t),
            [(-0.5, -0.05), (0.5, -0.05), (0.15, 0.75), (-0.15, 0.75)]
            if e.dot(t.cross(yv(1))) > 0
            else [(-0.5, 0.05), (-0.15, -0.75), (0.15, -0.75), (0.5, 0.05)],
            4.7,
            0.12,
        )
    for i in range(3):  # the spider that the drum hangs on, seen against the light
        e, t = across(TAU * i / 3 + math.pi / 2)
        d.slab("Hardware", face(yv(2.0), t, e, yv(-1)), [(-0.55, 0), (0.55, 0), (0.28, 2.75), (-0.28, 2.75)], 0.35, 0.08)
        d.bolt(face(yv(1.65), t, e, yv(-1)), 0, 2.2, 0, 0.22)
    spun(d, "Detail", yv(2.0), yv(1.25), [(0, 0.85), (0.5, 0.8), (0.7, 0.45), (1, 0.3)], 20)
    g = b.node("lit", MID)
    spun(g, "Glow", yv(2.35), yv(2.55), [(0, 2.9), (1, 2.9)], 40)
    # the laundry, flung against the wall of the drum
    c = b.node("drumwash", MID)
    cz = lambda a0, a1, ch, r, y0, y1, seed, **kw: cloth(Wrap(c), ch, a0, a1, r, y0, y1, seed, **kw)

    class Wrap:
        def __init__(self, q):
            self.q = q

        def loft(self, ch, place, rings):
            self.q.loft(ch, Matrix.Translation(-MID), rings)

    cz(3.5, 5.55, "Primary", 2.28, -2.75, -0.5, 1, thick=0.5, fold=0.3)
    cz(4.3, 5.9, "Primary", 2.0, -2.2, -0.9, 2, thick=0.42, fold=0.25)
    cz(0.1, 1.5, "Red", 2.3, -2.9, -0.8, 3, fold=0.3)
    cz(1.9, 3.3, "Gold", 2.35, -2.5, -0.1, 4, fold=0.3)
    cz(5.5, 6.6, "Ivory", 2.25, -2.8, -1.2, 5, fold=0.32)
    cz(2.9, 3.9, "Red", 2.05, -0.9, 1.2, 6, fold=0.25)
    cz(0.9, 2.3, "Primary", 2.3, -0.3, 1.7, 7)
    S = lambda a, r, y: across(a)[0] * r + yv(y)
    sock(c, "Ivory", "Red", [S(1.6, 2.2, -3.0), S(1.95, 1.75, -3.1), S(2.3, 1.7, -3.0), S(2.55, 2.1, -2.8)], 0.36)
    sock(c, "Red", "Gold", [S(5.0, 2.0, -3.05), S(5.45, 1.65, -3.15), S(5.8, 1.85, -2.95), S(5.75, 2.4, -2.7)], 0.34)
    sock(c, "Gold", "Primary", [S(3.4, 1.9, -2.6), S(3.05, 1.5, -2.75), S(2.75, 1.75, -2.7)], 0.3)
    b.shine = dict(
        Primary=(0.0, 0.85),
        Secondary=(0.2, 0.32),
        Accent=(0.35, 0.6),
        Detail=(0.85, 0.45),
        Red=(0.1, 0.55),
        Gold=(0.1, 0.55),
        Ivory=(0.05, 0.6),
        Copper=(0.95, 0.3),
        Rock=(0.0, 0.95),
        Void=(0.8, 0.45),
    )
    b.spots["mid"] = list(MID)
    chips(p, 90, 3, "Secondary", 1.1)
    chips(p, 90, 4, "Accent", 1.0)
    return b
