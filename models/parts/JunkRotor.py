"""Junk rotor. Three blades cut from a road sign, a tin roof and a car door, driven by a car engine through an old rear axle.
It stands on the mech (-z)."""

from kit.tier_junk import *  # noqa: F403
from parts.JunkWing import game

GRADE = "Junk"
MESHES = meshes({"Primary.Fan": [("fan", None), ("keepfan", None)]})
MESHES.pop("Glow")
# How many triangles the model has that every mech carries.
PLAIN = 11000

HIGH = 4.6  # the height of the blades
up = lambda a: V((math.cos(a), math.sin(a), 0))
around = lambda a, r, z=0: V((math.cos(a) * r, math.sin(a) * r, z))


def zring(q, ch, z0, z1, r0, r1, c=0.14, sides=40):
    """A thick ring round the mast."""
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def nut(q, at, way, r, ch="Detail"):
    """A big hexagon nut on a washer."""
    at, way = V(at), V(way).normalized()
    spun(q, "Hardware", at, at + way * r * 0.35, [(0, r * 1.35), (1, r * 1.3)], 14)
    spun(q, ch, at + way * r * 0.3, at + way * r * 1.2, [(0, r), (0.85, r), (1, r * 0.8)], 6)
    spun(q, "Hardware", at + way * r * 1.1, at + way * r * 1.6, [(0, r * 0.42), (1, r * 0.36)], 8)


def link(q, a, b, r=0.3):
    """A rusty control rod with a rod end screwed on each side."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(q, "Red", a, b, [(0, r), (1, r)], 10)
    for e, k in ((a, 1), (b, -1)):
        zring_at = frame(e, d.orthogonal(), d.cross(d.orthogonal()))
        q.loop(
            "Detail", [zring_at @ V((math.cos(TAU * i / 10) * r * 1.9, math.sin(TAU * i / 10) * r * 1.9, 0)) for i in range(10)], r * 0.8, 6
        )
        spun(q, "Hardware", e + d * k * r * 1.9, e + d * k * r * 4.5, [(0, r * 1.5), (0.8, r * 1.5), (1, r * 1.1)], 6)


# ---------------- the blades. Each runs along +x, its front to +y, and its top is z


def skin(x0, x1, front, back, twist, extra=lambda x, v: 0.0):
    """The surface of a blade: u along it, v from the front edge to the back."""

    def P(u, v):
        x = x0 + (x1 - x0) * u
        yf, yb = front(x), back(x)
        y = yf + (yb - yf) * v
        k = twist * (1 - 0.55 * (x - 7) / 22)
        return (x, y, y * k + 0.55 * math.sin(math.pi * min(v * 1.25, 1)) + extra(x, v))

    return P


def spar(q, P, x0, x1, ch="Hardware", r=0.62):
    """The steel pipe that carries a blade, along its front edge, with clamps and a few welds."""
    u_of = lambda x: (x - x0) / (x1 - x0)
    front = lambda x, lift=0.0: V(P(u_of(x), 0.0)) + V((0, -0.1, lift))
    pipe(q, ch, [front(x0 + (x1 - x0 - 1.0) * i / 8) for i in range(9)], r, 12, 2)
    for x in (x0 + 3.2, x0 + 9.0, x0 + 15.2, x1 - 3.4):
        a = front(x)
        spun(q, "Detail", a - V((0.45, 0, 0)), a + V((0.45, 0, 0)), [(0, r + 0.08), (0.2, r + 0.24), (0.8, r + 0.24), (1, r + 0.08)], 12)
        u = u_of(x)
        # a strap from the clamp back over the sheet, bolted down
        pts = [a + V((0, 0, r + 0.15)), V(P(u, 0.2)) + V((0, 0, 0.3)), V(P(u, 0.42)) + V((0, 0, 0.26))]
        q.bent("Hardware", pts, [0.8, 0.8, 0.8], 0.16, (1, 0, 0))
        nut(q, pts[-1], (0, 0, 1), 0.26)
    nut(q, front(x1 - 1.0), (1, 0, 0), 0.45)


def on(P, u, v, lift=0.2):
    """A frame on the top of a blade."""
    at = V(P(u, v))
    tu = V(P(u + 0.01, v)) - V(P(u - 0.01, v))
    tv = V(P(u, v - 0.01)) - V(P(u, v + 0.01))
    n = tu.cross(tv).normalized()
    if n.z < 0:
        n = -n
    tu = (tu - n * tu.dot(n)).normalized()
    return frame(at + n * lift, tu, n.cross(tu))


def sign_blade(q):
    """A yellow road sign with its black arrows, its tip bent up where it hit something."""
    bend = lambda x, v: max(0.0, x - 23.5) ** 2 * 0.085
    P = skin(8.0, 29.5, lambda x: 3.0, lambda x: -4.6 - 0.5 * math.sin((x - 8) / 7) + (2.2 if x > 27 else 0) * (x - 27) / 2.5, 0.16, bend)
    torn(q, "Accent", P, 30, 8, 0.34, holes=[(0.58, 0.7, 0.045), (0.86, 0.36, 0.035)], jag=0.3, seed=31)
    spar(q, P, 8.0, 29.5)
    # a second layer riveted on where the sign was too thin
    torn(q, "Accent", lambda u, v: V(P(0.02 + 0.3 * u, 0.12 + 0.76 * v)) + V((0, 0, 0.36)), 8, 6, 0.26, jag=0.25, seed=32)

    # its black arrows and border, painted along the bends of the sheet
    def paint(map_, nu, nv):
        torn(q, "Hardware", lambda s, t: V(P(*map_(s, t))) + V((0, 0, 0.2)), nu, nv, 0.1, jag=0)

    for u in (0.40, 0.55, 0.70):
        for v0, v1 in ((0.14, 0.52), (0.90, 0.52)):
            paint(lambda s, t, u=u, v0=v0, v1=v1: (u + 0.07 * s + 0.09 * t, v0 + (v1 - v0) * t), 3, 6)
    paint(lambda s, t: (0.34 + 0.52 * s, 0.055 + 0.06 * t), 12, 1)
    paint(lambda s, t: (0.34 + 0.52 * s, 0.915 + 0.055 * t), 12, 1)
    for u, v in ((0.04, 0.18), (0.04, 0.82), (0.17, 0.82), (0.3, 0.18), (0.3, 0.82), (0.45, 0.93), (0.7, 0.93), (0.95, 0.86), (0.93, 0.12)):
        lift = 0.62 if u < 0.32 else 0.2
        nut(q, V(P(u, v)) + V((0, 0, lift)), (0, 0, 1), 0.27)
    patch(q, "Secondary", on(P, 0.77, 0.6, 0.25), 3.0, 2.6, 33, 0.25)
    weld(q, [V(P(0.73 + 0.012 * math.sin(i * 2), i / 5)) + V((0, 0, 0.25)) for i in range(6)], 0.2)


def roof_blade(q):
    """A sheet of rusty corrugated tin roof, two pieces lapped over each other, with a lead weight to make up for being short."""
    wave = lambda x, v: 0.34 * math.sin(v * math.pi * 9)
    P = skin(8.2, 27.4, lambda x: 3.2, lambda x: -5.0 + (0.9 if x > 25.5 else 0), 0.15, wave)
    split = 0.56
    torn(q, "Primary", lambda u, v: P(u * split, v), 12, 36, 0.3, holes=[(0.66, 0.72, 0.06)], jag=0.3, seed=41)
    lapped = lambda u, v: V(P(0.5 + 0.5 * u, 0.02 + 0.93 * v)) + V((0, 0, 0.3))
    torn(q, "Red", lapped, 10, 36, 0.28, holes=[(0.5, 0.55, 0.055)], jag=0.45, seed=42)
    spar(q, P, 8.2, 27.4, "Detail", 0.6)
    for v in (0.17, 0.39, 0.61, 0.83):
        nut(q, V(P(0.52, v)) + V((0, 0, 0.62)), (0, 0, 1), 0.26)
    # two flat bars across it
    for u in (0.3, 0.8):
        pts = [V(P(u, v / 6)) + V((0, 0, 0.75)) for v in range(7)]
        q.bent("Hardware", pts, [1.0] * 7, 0.24, (1, 0, 0))
        for v in (1, 3, 5):
            nut(q, pts[v] + V((0, 0, 0.1)), (0, 0, 1), 0.24)
    # the weight at the tip: an old brake drum slice wired on
    a = V(P(0.97, 0.3))
    spun(q, "Hardware", a + V((0, 0, -0.5)), a + V((0, 0, 1.2)), [(0, 1.1), (0.15, 1.35), (0.85, 1.35), (1, 1.1)], 18)
    nut(q, a + V((0, 0, 1.15)), (0, 0, 1), 0.55)
    wire(q, a + V((-1.6, -0.4, 0.2)), a + V((-0.6, -0.4, 0.2)), 0.5, 4, 0.13)
    patch(q, "Accent", on(P, 0.14, 0.52, 0.55), 3.4, 3.0, 43, -0.2)


def door_blade(q):
    """A strip cut from a blue car door, with its handle and a tail lamp still on it."""
    crease = lambda x, v: 0.5 * math.exp(-(((v - 0.66) / 0.05) ** 2))
    back = lambda x: -4.4 + (1.5 * math.sin((x - 8) / 21.5 * math.pi * 1.0) * -0.55) + (2.6 * max(0, x - 26) / 3.5)
    P = skin(8.0, 29.6, lambda x: 3.0 - 1.2 * max(0, x - 27) / 2.6, back, 0.17, crease)
    torn(q, "Secondary", P, 32, 14, 0.4, jag=0.2, seed=51)
    # its window: dark cracked glass in a rubber seal, slanted like the back of a car window
    sq = lambda a: math.copysign(abs(a) ** 0.45, a)
    edge = [(0.55 + 0.13 * sq(math.cos(t)) - 0.035 * math.sin(t), 0.45 + 0.24 * sq(math.sin(t))) for t in (TAU * i / 32 for i in range(32))]
    torn(q, "Hardware", lambda a, c: V(P(0.43 + 0.24 * a, 0.23 + 0.44 * c)) + V((0, 0, 0.16)), 8, 6, 0.14, jag=0.02, seed=53)
    q.loop("Red", [V(P(u, v)) + V((0, 0, 0.36)) for u, v in edge], 0.4, 8)
    for u, v in ((0.44, 0.3), (0.5, 0.66), (0.66, 0.5), (0.62, 0.25), (0.45, 0.56)):
        pipe(
            q,
            "Detail",
            [V(P(0.56, 0.42)) + V((0, 0, 0.3)), V(P((u + 0.56) / 2 + 0.012, (v + 0.42) / 2)) + V((0, 0, 0.3)), V(P(u, v)) + V((0, 0, 0.3))],
            0.07,
            5,
            1,
        )
    spar(q, P, 8.0, 29.6, "Red", 0.6)
    # the door handle in its dish
    f = on(P, 0.3, 0.5, 0.2)
    q.slab("Hardware", f, box(-1.7, -0.75, 1.7, 0.75, 0.6), 0.22, 0.08)
    pipe(q, "Detail", [f @ V((-1.2, 0, 0.1)), f @ V((-0.9, 0, 0.75)), f @ V((0.9, 0, 0.75)), f @ V((1.2, 0, 0.1))], 0.24, 10, 3)
    spun(q, "Detail", f @ V((2.3, 0, 0)), f @ V((2.3, 0, 0.45)), [(0, 0.42), (0.8, 0.4), (1, 0.28)], 14)
    # the tail lamp at the tip
    f = on(P, 0.93, 0.62, 0.15)
    q.slab("Hardware", f, box(-1.35, -1.15, 1.35, 1.15, 0.5), 0.4, 0.1)
    q.slab("Red", f @ Matrix.Translation((0, 0, 0.3)), box(-1.0, -0.85, 1.0, 0.85, 0.4), 0.55, 0.28)
    for x in (-0.45, 0.45):
        q.slab("Accent", f @ Matrix.Translation((x, 0, 0.82)), box(-0.12, -0.6, 0.12, 0.6), 0.1, 0.03)
    patch(q, "Primary", on(P, 0.75, 0.45, 0.25), 3.4, 2.8, 52, 0.3)
    for u, v in ((0.05, 0.86), (0.2, 0.88), (0.4, 0.92), (0.62, 0.9), (0.82, 0.88), (0.48, 0.2)):
        nut(q, V(P(u, v)) + V((0, 0, 0.22)), (0, 0, 1), 0.24)
    for u, v in ((0.12, 0.3), (0.83, 0.3)):
        rust(q, P, u, v, 0.06, 0.2, int(u * 100), lift=0.27)


def root(q, seed):
    """What holds a blade to the hub: a door hinge to flap on, two thick plates clamped round the pipe, U-bolts and wire."""
    X3 = lambda x, y, z=0: V((x, y, HIGH + z))
    # the arm out of the hub
    q.slab("Hardware", frame(X3(0, 0, -0.3), X, Y), [(1.8, -1.4), (5.6, -1.0), (5.6, 1.0), (1.8, 1.4)], 0.7, 0.16, both=True)
    # the hinge: knuckles on one pin, one loose end sticking out
    for i, y in enumerate((-2.0, -0.75, 0.5, 1.75)):
        spun(q, "Red" if i % 2 else "Detail", X3(6.0, y - 0.55), X3(6.0, y + 0.55), [(0, 0.7), (0.12, 0.85), (0.88, 0.85), (1, 0.7)], 16)
    spun(q, "Hardware", X3(6.0, -3.0), X3(6.0, 3.0), [(0, 0.36), (1, 0.36)], 10)
    nut(q, X3(6.0, 2.5), (0, 1, 0), 0.5)
    pipe(q, "Detail", [X3(6.0, -2.9, -0.5), X3(6.0, -2.9, 0.55), X3(6.5, -2.9, 1.0)], 0.13, 6)
    # clamp plates, a second shorter one on each, out of line with each other
    q.slab(
        "Primary" if seed != 1 else "Secondary",
        frame(X3(0, 0, 0.62), X, Y),
        [(6.5, -2.4), (11.6, -2.0), (12.6, 0.4), (11.4, 2.6), (6.5, 2.2)],
        0.55,
        0.12,
        both=True,
    )
    q.slab(
        "Primary" if seed != 1 else "Secondary",
        frame(X3(0, 0, -0.72), X, Y),
        [(6.6, -2.2), (10.8, -2.4), (11.8, 2.2), (6.6, 2.4)],
        0.55,
        0.12,
        both=True,
    )
    q.slab("Hardware", frame(X3(0, 0, 1.12), X, Y), [(7.0, -1.6), (9.9, -1.9), (10.3, 1.7), (7.1, 1.4)], 0.35, 0.1)
    for x, y in ((7.6, -0.9), (9.4, -1.2), (9.6, 1.0), (7.7, 0.8)):
        nut(q, X3(x, y, 1.42), (0, 0, 1), 0.36)
    for x, y in ((11.2, -0.9), (11.0, 1.4)):
        nut(q, X3(x, y, 1.15), (0, 0, 1), 0.28)
    # U bolts round the whole stack
    for x in (8.4, 10.7):
        pts = [X3(x, 2.85, -1.6), X3(x, 2.95, 0.7), X3(x, 2.3, 1.75), X3(x, 1.7, 0.9)]
        pipe(q, "Detail", pts, 0.19, 8, 3)
        nut(q, pts[0], (0, 0, -1), 0.3)
    wire(q, X3(4.2, 0, -0.3), X3(5.1, 0, -0.3), 1.35, 4, 0.14)
    weld(q, [X3(6.6, -2.3, 0.95), X3(8.2, -2.25, 1.0), X3(9.8, -2.2, 0.95)], 0.2)


def drum(q, ch, a, b, r, sides=28):
    """A closed can with rolled rims."""
    spun(q, ch, a, b, [(0, r * 0.82), (0.04, r), (0.09, r * 1.06), (0.14, r), (0.86, r), (0.91, r * 1.06), (0.96, r), (1, r * 0.82)], sides)


def engine(p):
    """An inline four from a small car, beside the rear axle that it drives."""
    f = frame((7.0, -0.3, -9.2), X, Y)
    p.slab("Hardware", f, box(-2.6, -4.3, 2.6, 4.3, 0.6), 2.3, 0.25)  # crank case
    p.slab("Red", f @ Matrix.Translation((0, 0, 2.2)), box(-2.1, -4.4, 2.1, 4.4, 0.5), 1.7, 0.2)  # block
    p.slab("Detail", f @ Matrix.Translation((0, 0, 3.8)), box(-2.25, -4.5, 2.25, 4.5, 0.4), 0.3, 0.06)  # head gasket
    p.slab("Primary", f @ Matrix.Translation((0, 0, 4.0)), box(-2.0, -4.3, 2.0, 4.3, 0.7), 0.9, 0.2)  # head
    p.slab("Accent", f @ Matrix.Translation((0, 0.2, 4.8)), box(-1.35, -3.7, 1.35, 3.7, 1.0), 1.0, 0.4)  # rocker cover
    for y in (-2.6, 0.0, 2.6):
        nut(p, (7.0, y - 0.1, -3.45), (0, 0, 1), 0.34)
    spun(p, "Hardware", (7.9, 2.6, -3.6), (7.9, 2.6, -2.7), [(0, 0.55), (0.6, 0.55), (0.7, 0.75), (1, 0.7)], 14)  # filler cap
    # exhaust pipes: four of them down into one, ending in a can
    for i, y in enumerate((-3.0, -1.0, 1.0, 3.0)):
        pipe(
            p,
            "Red" if i != 2 else "Detail",
            [(8.9, y, -4.9), (10.8, y, -4.7), (11.5, y + 0.4, -6.0), (11.0, y * 0.45 + 2.0, -7.7)],
            0.52,
            10,
            5,
        )
        spun(p, "Hardware", (8.95, y, -4.9), (9.45, y, -4.9), [(0, 0.85), (1, 0.8)], 10)
    pipe(p, "Red", [(11.0, 0.2, -7.8), (11.0, 4.6, -7.8), (10.6, 6.2, -7.2)], 0.8, 12, 3)
    drum(p, "Primary", (10.4, 6.0, -7.3), (7.2, 7.8, -6.6), 1.35, 20)
    pipe(p, "Hardware", [(7.3, 7.75, -6.65), (5.8, 8.6, -5.0), (6.0, 9.0, -3.0)], 0.62, 10)
    spun(p, "Detail", (5.98, 8.98, -3.2), (6.02, 9.05, -2.5), [(0, 0.72), (0.5, 0.9), (1, 0.85)], 14)
    # air cleaner: a flat can with a wing nut, on a bent neck
    pipe(p, "Hardware", [(5.2, -1.6, -5.0), (3.8, -2.6, -3.9), (4.6, -4.0, -3.0)], 0.65, 12)
    drum(p, "Secondary", (4.8, -4.4, -3.3), (4.8, -4.4, -1.7), 1.9)
    nut(p, (4.8, -4.4, -1.7), (0, 0, 1), 0.45, "Accent")
    # ignition: cap and four leads
    drum(p, "Hardware", (7.4, -4.6, -5.6), (7.4, -5.8, -5.2), 0.8, 14)
    for i, y in enumerate((-2.0, -0.2, 1.6, 3.2)):
        pipe(
            p,
            "Red" if i % 2 else "Accent",
            [(7.3 + 0.15 * i, -5.8, -5.3), (6.4 + 0.4 * i, -5.2, -3.4 + 0.1 * i), (8.3, y, -3.5), (8.5, y, -4.6)],
            0.16,
            6,
            5,
        )
    # front pulley and the belt over to the axle
    for c, r in (((7.0, -5.0, -7.9), 1.25), ((1.7, -5.0, -6.3), 2.0)):
        spun(p, "Detail", (c[0], -4.6, c[2]), (c[0], -5.5, c[2]), [(0, r), (0.3, r * 1.08), (0.5, r * 0.82), (0.7, r * 1.08), (1, r)], 24)
        nut(p, (c[0], -5.45, c[2]), (0, -1, 0), 0.45)
    p.loop(
        "Hardware",
        [
            (7.0, -5.05, -9.2),
            (8.25, -5.05, -7.9),
            (7.2, -5.05, -6.65),
            (2.4, -5.05, -4.35),
            (0.2, -5.05, -5.0),
            (-0.3, -5.05, -6.4),
            (0.9, -5.05, -8.15),
        ],
        0.24,
        6,
    )


def radiator(p):
    """A dented car radiator on the other side, with its fins, two hoses and a fuel can strapped beside it."""
    f = frame((-7.6, -0.6, -5.8), (0, 1, 0), (0, 0, 1))  # its face looks to +x
    p.slab("Hardware", f, box(-3.8, -3.4, 3.8, 3.4, 0.4), 1.2, 0.15, both=True)
    for k, w in ((-1, -0.62), (1, 0.62)):
        g = f @ Matrix.Translation((0, 0, w * 2)) if k > 0 else f @ Matrix.Translation((0, 0, -1.45))
        p.slab("Accent", g @ Matrix.Translation((0, 2.95, 0)), box(-4.0, -0.55, 4.0, 0.55, 0.25), 0.5, 0.1)
        p.slab("Primary", g @ Matrix.Translation((0, -2.95, 0)), box(-4.0, -0.55, 4.0, 0.55, 0.25), 0.5, 0.1)
    for i in range(13):
        y = -3.7 + i * 0.52
        for x in (-8.9, -6.3):
            p.slab("Detail", frame((x, y, -5.8), Y, Z), box(-0.12, -2.45, 0.12, 2.45 - (0.9 if i in (3, 4) else 0), 0.05), 0.12, 0.03)
    nut(p, (-7.6, -3.0, -2.4), (0, 0, 1), 0.5, "Accent")
    pipe(
        p,
        "Hardware",
        [(-7.6, 1.8, -2.6), (-6.4, 2.6, -1.6), (-4.0, 2.2, -2.6), (-2.0, 1.6, -4.0), (1.0, 3.2, -4.0), (5.0, 3.6, -4.6)],
        0.55,
        12,
        5,
    )
    pipe(p, "Hardware", [(-7.6, -2.4, -8.6), (-5.0, -4.0, -9.0), (0.0, -3.6, -9.0), (4.6, -3.0, -8.4)], 0.5, 12, 5)
    # fuel can
    g = frame((-5.6, 6.4, -9.2), (1, 0.18, 0), (-0.18, 1, 0))
    p.slab("Accent", g, box(-2.3, -1.2, 2.3, 1.2, 0.5), 4.4, 0.3)
    for s in (-1, 1):
        h = frame(g @ V((0, s * 1.22, 2.2)), g.to_3x3() @ V((-s, 0, 0)), Z)
        for k in (-1, 1):
            h2 = h @ Matrix.Rotation(k * 0.72, 4, "Z")
            p.slab("Accent", h2, box(-2.2, -0.2, 2.2, 0.2, 0.08), 0.16, 0.05)
    pipe(p, "Hardware", [g @ V((-1.6, 0, 4.3)), g @ V((-1.2, 0, 5.2)), g @ V((0.5, 0, 5.2)), g @ V((0.9, 0, 4.3))], 0.28, 8)
    spun(p, "Red", g @ V((1.6, 0, 4.3)), g @ V((1.9, 0, 5.3)), [(0, 0.55), (0.8, 0.55), (1, 0.42)], 12)
    pipe(p, "Red", [g @ V((1.9, 0, 5.3)), (-3.0, 5.0, -2.4), (2.0, 5.6, -3.0), (5.4, 3.0, -4.2)], 0.2, 8, 5)
    strap(p, [g @ V((-2.6, -1.4, 0.3)), g @ V((0, -1.55, 2.0)), g @ V((2.6, -1.4, 0.3))], 0.7, (0, 0, 1))


def build():
    b = Remake("JunkRotor", (60, 60, 20), JUNK, MESHES)
    junk_look(b)
    p = b.main
    p.bevel = 0.05
    # ---- the foot: a square of angle iron with two scraps of sheet welded over it
    p.slab("Hardware", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 0.6), 0.6, 0.15)
    torn(p, "Secondary", flat_(frame((-2.1, 0.1, -9.25), X, Y), 5.4, 9.6), 7, 10, 0.35, jag=0.35, seed=3)
    torn(p, "Primary", flat_(frame((2.3, -0.2, -9.1), X, Y), 5.2, 9.3), 7, 10, 0.35, jag=0.35, seed=4)
    for x, y in ((-4.2, -4.1), (4.2, -4.2), (-4.1, 4.2), (4.3, 4.0), (-4.3, 0.3)):
        nut(p, (x, y, -8.95), (0, 0, 1), 0.48)
    weld(p, [(0.2, -4.4, -9.0), (0.0, -1.5, -9.0), (0.4, 1.6, -9.0), (0.1, 4.4, -9.0)], 0.24)
    # ---- the rear axle of a truck, standing on its side: its round housing turns the engine's drive upwards
    spun(p, "Primary", (0, 0, -9.0), (0, 0, -3.0), [(0, 1.8), (0.08, 2.7), (0.3, 3.7), (0.5, 3.9), (0.68, 3.5), (0.85, 2.5), (1, 2.1)], 32)
    zring(p, "Hardware", -6.4, -5.7, 3.4, 4.25)
    for i in range(10):
        a = TAU * i / 10 + 0.15
        nut(p, around(a, 3.95, -5.7), (0, 0, 1), 0.26)
    spun(p, "Secondary", (0, 3.2, -6.0), (0, 4.4, -6.0), [(0, 2.7), (0.5, 2.6), (0.8, 2.0), (1, 0.9)], 24)  # its back cover
    boltring(p, (0, 4.12, -6.0), X, Z, 2.05, 8, 0.3)
    # the axle tubes, cut off with a torch: one carries the engine, one the radiator
    for s in (-1, 1):
        spun(
            p,
            "Hardware",
            (s * 3.2, 0, -6.6),
            (s * 5.4, 0, -6.6),
            [(0, 1.45), (0.55, 1.25), (0.6, 1.85), (0.85, 1.85), (0.9, 1.2), (1, 1.2)],
            20,
        )
    drum(p, "Hardware", (0, 0, -3.2), (0, 0, -2.0), 2.45)
    wire(p, (0, 0, -2.9), (0, 0, -1.9), 2.55, 4, 0.17)
    engine(p)
    radiator(p)
    # ---- three braces of different steel up to a bearing round the mast
    for i, (a, ch, r) in enumerate(
        ((math.radians(52), "Accent", 0.62), (math.radians(142), "Secondary", 0.55), (math.radians(258), "Red", 0.7))
    ):
        low, high = around(a, 6.0, -9.0), around(a, 2.3, -0.9)
        if i == 1:  # square tube
            p.bent(ch, [low, high], [1.1, 1.1], 1.0, around(a + math.pi / 2, 1))
        else:
            pipe(p, ch, [low, high], r, 10, 1)
        p.slab("Hardware", frame(low - V((0, 0, 0.8)), up(a), around(a + math.pi / 2, 1)), box(-1.0, -1.0, 1.1, 1.0, 0.3), 0.9, 0.15)
        nut(p, low + V((0, 0, 0.3)), up(a) + V((0, 0, 0.5)), 0.42)
        wire(p, low.lerp(high, 0.45), low.lerp(high, 0.62), r + 0.12, 4.5, 0.13)
        weld(p, [high + around(a + math.pi / 2, k * 0.7) for k in (-1, 0, 1)], 0.26)
    zring(p, "Detail", -1.5, -0.55, 1.5, 2.8)
    for i in range(6):
        nut(p, around(TAU * i / 6 + 0.4, 2.2, -0.55), (0, 0, 1), 0.3)
    # the lower swash plate: a brake disc held by two push rods
    zring(p, "Hardware", -0.45, 0.2, 1.7, 4.0, 0.1)
    zring(p, "Red", -0.25, 0.0, 3.9, 4.2, 0.06)
    for a, x in ((math.radians(200), 0), (math.radians(318), 1)):
        link(p, around(a, 4.6, -5.0 + x), around(a, 3.6, -0.3), 0.32)
        p.slab("Hardware", frame(around(a, 2.6, -5.4 + x), around(a, 1), Z), box(0, -0.4, 2.3, 0.6, 0.2), 0.5, 0.1, both=True)

    # ======== everything below spins ========
    f = b.node("fan", soft=0)
    spun(f, "Hardware", (0, 0, -2.0), (0, 0, 7.4), [(0, 1.3), (0.02, 1.4), (1, 1.3)], 24)
    zring(f, "Detail", 0.35, 0.95, 1.3, 3.9, 0.1)  # the upper swash plate, drilled
    for i in range(12):
        a = TAU * i / 12
        spun(f, "Hardware", around(a, 2.5, 0.9), around(a, 2.5, 1.02), [(0, 0.34), (1, 0.34)], 10)
    spun(f, "Secondary", (0, 0, 1.3), (0, 0, 2.3), [(0, 1.75), (0.2, 2.05), (0.8, 2.05), (1, 1.75)], 18)
    # the hub: a wheel hub with a plate above and below, torch cut
    for z, ch, seed, turn in ((HIGH - 1.5, "Hardware", 5, 0.0), (HIGH + 0.75, "Secondary", 6, 0.12)):
        pts = []
        d = random.Random(seed)
        for i in range(3):
            a = TAU * i / 3 + turn * 0
            for da, r in ((-0.36, 4.9), (0.36, 4.7), (math.pi / 3, 2.9)):
                pts.append((math.cos(a + da) * r * d.uniform(0.94, 1.06), math.sin(a + da) * r * d.uniform(0.94, 1.06)))
        f.slab(ch, frame((0, 0, z), X, Y), pts, 0.7, 0.15)
    drum(f, "Primary", (0, 0, HIGH - 1.0), (0, 0, HIGH + 0.9), 2.7)
    spun(f, "Red", (0, 0, HIGH + 1.4), (0, 0, HIGH + 2.7), [(0, 2.3), (0.25, 2.3), (0.3, 1.8), (0.8, 1.55), (1, 1.2)], 24)
    for i in range(8):
        nut(f, around(TAU * i / 8 + 0.1, 1.85, HIGH + 2.0), (0, 0, 1), 0.34)
    nut(f, (0, 0, HIGH + 2.7), (0, 0, 1), 1.0, "Accent")
    pipe(f, "Detail", [(-1.6, 0.2, HIGH + 3.9), (0, 0, HIGH + 3.8), (1.5, -0.1, HIGH + 3.9), (1.9, -0.5, HIGH + 3.0)], 0.17, 8)
    for i, blade_ in enumerate((sign_blade, roof_blade, door_blade)):
        a = TAU * i / 3 + math.pi / 2
        place = Matrix.Rotation(a, 4, "Z")
        with f.placed(place):
            root(f, i)
            with f.placed(Matrix.Translation((0, 0, HIGH))):
                blade_(f)
            # the pitch horn, a bent bar to the front
            f.bent(
                "Accent" if i == 0 else "Hardware", [V((7.4, 1.6, HIGH - 1.0)), V((6.2, 3.3, HIGH - 1.2))], [1.3, 0.9], 0.55, (1, 0.5, 0)
            )
            nut(f, (6.2, 3.3, HIGH - 0.95), (0, 0, 1), 0.34)
        link(f, place @ V((3.2, 2.0, 0.8)), place @ V((6.2, 3.3, HIGH - 1.4)), 0.3)
        with f.placed(place):
            f.slab("Hardware", frame((0, 0, 0.45), X, Y), [(1.6, 0.6), (3.6, 1.6), (3.6, 2.4), (2.6, 2.4), (1.2, 1.5)], 0.45, 0.1)
    chips(p, 16, 3, "Primary", 0.8)
    balance(b, "fan")
    return game(b, light={"*": 0.8}, spin=(0, 0))
