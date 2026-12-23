"""Junk skate leg. A welded scrap boot on two old wheels: torn sheets, crooked patches, wire and bent straps."""

from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary", "Red"))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware"))],
    "Primary.Shin": [("shin", ("Primary", "Red", "Accent"))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Detail.Shin": [("shin", ("Detail", "Hardware"))],
    "Primary.Foot": [("foot", ("Primary", "Red", "Secondary"))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Detail.Foot": [("foot", ("Detail", "Hardware"))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}
PLAIN = 9000

HIP, KNEE, ANKLE = 20.8, 2.0, -14.0
AXLE, REACH, R = -21.2, 4.1, 3.8
DOWN_ = (0, 0, -1)


def drum(p, z, half, r, cap="Accent"):
    lug(p, (-half, 0, z), (half, 0, z), r)
    for s in (-1, 1):
        spun(p, cap, (s * half, 0, z), (s * (half + 0.45), 0, z), [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.62)], 16)
        for i in range(6):
            if i == 4 and s > 0:
                continue  # one bolt is missing
            a = TAU * i / 6 + 0.4 * s
            c = Vector((s * (half + 0.4), math.cos(a) * r * 0.42, z + math.sin(a) * r * 0.42))
            spun(p, "Detail", c, c + Vector((s * 0.45, 0, 0)), [(0, 0.3), (1, 0.24)], 6)


def sheet_front(y0, y1, z0, z1, w0, w1, bow=1.1):
    """A curved sheet facing +y, from the height z0 (v = 0) down to z1."""

    def P(u, v):
        w = w0 + (w1 - w0) * v
        return ((0.5 - u) * w, y0 + (y1 - y0) * v - bow * (2 * u - 1) ** 2 + 0.25 * math.sin(5 * v + 3 * u), z0 + (z1 - z0) * v)

    return P


def sheet_side(s, z0, z1, x0, x1, d0, d1, mid=0.0):
    return lambda u, v: (
        s * (x0 + (x1 - x0) * v + 0.18 * math.sin(4 * u + 5 * v)),
        mid + (u - 0.5) * (d0 + (d1 - d0) * v),
        z0 + (z1 - z0) * v,
    )


def front_frame(P, u, v):
    return face(Vector(P(u, v)) + Vector((0, 0.3, 0)), (1, 0, 0), (0, 0, 1), (0, 1, 0))


def side_frame(s, x, y, z):
    return face((s * x, y, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))


def thigh(b):
    p = b.node("thigh")
    p.slab("Hardware", frame((0, 0, 23.8), (1, 0, 0), (0, 1, 0)), box(-4.6, -4.6, 4.6, 4.6, 1.1), 1.2, 0.2)
    p.slab("Secondary", frame((0, 0, 23.3), (1, 0, 0), (0, 1, 0)), box(-3.9, -4.0, 3.6, 3.8, 0.9), 0.6, 0.12)
    for x, y in ((-4.0, -4.6), (0, -4.7), (4.0, -4.6), (-4.0, 4.6), (4.1, 4.5)):
        p.bolt(face((0, y, 24.2), (1, 0, 0), (0, 0, 1), (0, 1 if y > 0 else -1, 0)), x, 0, 0, 0.34, "Detail")
    drum(p, HIP, 4.3, 2.8)
    for s in (-1, 1):
        f = side_frame(s, 4.8, 0, HIP)
        p.slab("Accent" if s < 0 else "Primary", f, [(-3.0, 3.0), (-1.6, -0.8), (1.4, -1.1), (2.7, 3.0)], 0.55, 0.14)
        for y in (-1.9, 1.8):
            p.bolt(f, y, 2.1, 0.55, 0.3, "Detail")
    wire(p, (-3.9, 0, HIP), (-2.4, 0, HIP), 2.95, 5, 0.16)
    # stout core
    for x in (-1.8, 1.8):
        p.bent("Hardware", [(x, 0, HIP), (x, 0.4 * (x > 0), 11), (x, 0, KNEE)], [2.6, 2.3, 2.4], 2.4, (1, 0, 0), 0.3)
    for z in (16.5, 11.5, 6.5):
        pipe(p, "Detail", [(-3.2, 0.2, z), (3.2, 0.2, z - 0.4)], 0.5, 8)
    front = sheet_front(5.1, 4.6, 19.2, 5.4, 8.4, 6.6, 1.4)
    torn(p, "Primary", front, 14, 16, 0.45, holes=[(0.3, 0.3, 0.14), (0.74, 0.72, 0.11)], jag=0.45, seed=3)
    patch(p, "Secondary", front_frame(front, 0.64, 0.3), 3.8, 4.2, 5, 0.2)
    patch(p, "Accent", front_frame(front, 0.34, 0.72), 3.6, 3.2, 6, -0.26)
    for k, (u, v) in enumerate(((0.2, 0.58), (0.8, 0.12), (0.62, 0.92), (0.12, 0.9))):
        rust(p, front, u, v, 0.12, 0.07, k + 2, lift=0.27)
    for z in (15.5, 8.2):
        strap(p, [(-4.6, 0.3, z), (-3.8, 4.4, z - 0.3), (0, 5.5, z - 0.5), (3.8, 4.4, z - 0.8), (4.6, 0.3, z - 1.0)], 1.1, (0, 0, 1))
    weld(p, [Vector(front(u, 0.03)) + Vector((0, 0.3, 0)) for u in (0.1, 0.35, 0.65, 0.9)], 0.24)
    # a rust plate hangs on one side of the back, the other side is bare
    torn(p, "Primary", sheet_side(-1, 17.5, 7.0, 3.4, 3.2, 4.8, 4.2, -1.2), 8, 11, 0.4, holes=[(0.5, 0.4, 0.16)], jag=0.5, seed=8)
    torn(p, "Secondary", sheet_front(-3.8, -3.4, 17.0, 9.0, 4.6, 4.0, -0.8), 8, 8, 0.4, holes=[(0.4, 0.6, 0.18)], jag=0.55, seed=9)
    # one shock absorber on each side, not a pair
    for s, r, turns in ((-1, 0.85, 8), (1, 1.0, 6)):
        a, c = (s * 4.7, -0.3, 17.8), (s * 4.6, 0.4, 4.6)
        spring(p, (s * 4.67, 0.1, 13.5), (s * 4.63, 0.3, 7.5), r, turns, 0.24, "Detail", None)
        p.piston(a, c, 0.62)
        for q in (a, c):
            pipe(p, "Hardware", [(s * 2.2, 0, q[2]), (s * 4.7, q[1], q[2])], 0.7, 8)
            spun(p, "Detail", (s * 4.6, q[1], q[2]), (s * 5.6, q[1], q[2]), [(0, 0.6), (1, 0.45)], 6)
    braid(p, [(1.0, -1.8, 19), (2.8, -3.8, 14), (0.8, -3.4, 8), (2.2, -2.2, 3.5)], 0.32)
    braid(p, [(-1.4, -1.6, 18), (-0.6, -4.2, 11), (-2.2, -2.4, 5)], 0.28, "Accent")
    drum(p, KNEE, 4.3, 3.0, "Accent")
    for x0, x1, ch in ((-3.0, -1.2, "Primary"), (1.6, 3.0, "Secondary")):
        spun(p, ch, (x0, 0, KNEE), (x1, 0, KNEE), ring(2.6, 3.25, x1 - x0, 0.12), 20)


def shin(b):
    p = b.node("shin")
    # knee guard, a bent scrap cup
    guard = sheet_front(4.9, 4.7, 5.0, -0.8, 5.4, 6.2, 1.5)
    torn(p, "Accent", guard, 10, 7, 0.5, holes=[(0.72, 0.6, 0.13)], jag=0.4, seed=20)
    for u, v in ((0.25, 0.3), (0.75, 0.25), (0.25, 0.78)):
        p.bolt(front_frame(guard, u, v), 0, 0, 0, 0.36, "Detail")
    wire(p, (-3.0, 0, 0.0), (-1.6, 0, 0.0), 3.3, 4, 0.16)
    for s in (-1, 1):
        f = side_frame(s, 4.75, 0, KNEE)
        p.slab("Hardware", f, [(-1.4, 1.4), (1.5, 1.4), (4.2, -1.4), (3.4, -3.4), (-1.3, -4.0)], 0.55, 0.14)
        p.bolt(f, 0.1, -2.4, 0.55, 0.36, "Detail")
        p.bolt(f, 3.0, -1.9, 0.55, 0.36, "Detail")
    p.bent("Hardware", [(0, 0, 0), (0, 0.3, -7), (0, 0, ANKLE)], [4.0, 3.6, 4.4], 2.8, (1, 0, 0), 0.4)
    for z in (-3.6, -10.5):
        pipe(p, "Detail", [(-4.2, 0, z), (4.2, 0, z)], 0.45, 8)
    # the boot: wider toward the bottom
    front = sheet_front(4.0, 5.9, -1.4, -13.0, 6.0, 9.6, 1.5)
    torn(p, "Secondary", front, 14, 14, 0.5, holes=[(0.7, 0.32, 0.13)], jag=0.4, seed=21)
    patch(p, "Accent", front_frame(front, 0.36, 0.66), 4.0, 3.8, 22, 0.24)
    patch(p, "Primary", front_frame(front, 0.42, 0.22), 2.8, 2.4, 23, -0.3)
    for k, (u, v) in enumerate(((0.12, 0.42), (0.82, 0.8), (0.55, 0.45), (0.15, 0.9))):
        rust(p, front, u, v, 0.13, 0.08, k + 30, lift=0.3)
    strap(p, [(-4.8, 0.3, -7.2), (-4.3, 4.3, -7.5), (0, 6.0, -7.7), (4.3, 4.3, -7.9), (4.8, 0.3, -8.1)], 1.0, (0, 0, 1))
    weld(p, [Vector(front(u, 0.96)) + Vector((0, 0.3, 0)) for u in (0.08, 0.35, 0.65, 0.92)], 0.26)
    for s, ch, seed, z0 in ((-1, "Primary", 24, -3.2), (1, "Primary", 25, -7.0)):
        P = sheet_side(s, z0, -13.2, 3.5 if z0 > -5 else 4.0, 4.7, 4.4, 6.2, 0.2)
        torn(p, ch, P, 9, 9, 0.45, holes=[(0.45, 0.45, 0.15)] if s < 0 else [], jag=0.45, seed=seed)
        for u, v in ((0.2, 0.2), (0.8, 0.75)):
            c = Vector(P(u, v))
            spun(p, "Detail", c, c + Vector((s * 0.55, 0, 0)), [(0, 0.45), (1, 0.34)], 6)
    torn(p, "Primary", sheet_front(-3.2, -4.3, -6.0, -12.6, 4.8, 6.4, -0.9), 8, 7, 0.4, jag=0.55, seed=26)
    p.piston((-2.4, -3.0, -1.0), (-2.4, -2.8, -13.6), 0.8)
    p.piston((2.3, -2.6, -2.0), (2.3, -2.4, -13.6), 0.65)
    for x in (-2.4, 2.3):
        for z in (-1.6, -13.4):
            pipe(p, "Detail", [(x, -2.9, z), (x * 0.3, 0, z)], 0.4, 8)
    braid(p, [(0.4, -1.6, -1), (-0.6, -4.0, -4), (0.8, -3.4, -9), (0, -1.8, -12)], 0.3)
    drum(p, ANKLE, 3.3, 2.2, "Primary")
    wire(p, (1.2, 0, ANKLE), (2.7, 0, ANKLE), 2.35, 5, 0.16)


def foot(b):
    p = b.node("foot")
    for s in (-1, 1):
        x = s * 3.45
        f = side_frame(s, 3.45, 0, 0)
        # one side of the forked truck: two bent arms from the ankle down to the axles
        p.slab("Hardware", f, [(-2.2, -12.8), (2.2, -12.8), (2.6, -17.2), (-2.6, -17.2)], 0.6, 0.15)
        for y in (-1, 1):
            p.bent("Hardware", [(x + s * 0.3, y * 1.6, -16.4), (x + s * 0.3, y * REACH, AXLE)], [1.7, 1.3], 0.6, (0, 1, 0), 0.15)
        p.slab(
            "Accent" if s < 0 else "Primary",
            f @ Matrix.Translation((0, 0, 0.55)),
            [(-1.6, -13.4), (1.6, -13.4), (2.2, -17.0), (-0.2, -18.0), (-2.4, -16.4)],
            0.35,
            0.1,
        )
        for y, z in ((-0.9, -14.2), (1.0, -16.2)):
            p.bolt(f, y, z, 0.9, 0.38, "Detail")
        for y in (-REACH, REACH):
            spun(p, "Detail", (x + s * 0.4, y, AXLE), (x + s * 1.35, y, AXLE), [(0, 1.0), (0.5, 0.95), (1, 0.6)], 6)
        weld(p, [(x + s * 0.65, y, z) for y, z in ((-2.4, -17.0), (-0.8, -16.8), (0.8, -17.0), (2.4, -16.8))], 0.22)
    p.slab("Hardware", frame((0, 0, -17.6), (1, 0, 0), (0, 1, 0)), box(-3.3, -1.7, 3.3, 1.7, 0.4), 1.6, 0.25)
    wire(p, (-1.6, 0, -16.8), (1.6, 0, -16.8), 1.95, 6, 0.17)
    pipe(p, "Detail", [(-3.6, 0, -18.4), (3.6, 0, -18.4)], 0.55, 8)
    # two mudguards that do not match
    for y0, ch, seed, a0, a1 in ((REACH, "Primary", 41, 42, 150), (-REACH, "Accent", 43, 34, 132)):

        def guard(u, v, y0=y0, a0=a0, a1=a1):
            a = math.radians(a0 + (a1 - a0) * v)
            r = 4.5 + 0.2 * math.sin(7 * v + 4 * u) - 0.35 * (2 * u - 1) ** 2
            return ((u - 0.5) * 6.4, y0 + math.cos(a) * r, AXLE + math.sin(a) * r)

        torn(p, ch, guard, 8, 14, 0.4, holes=[(0.3, 0.6, 0.12)] if y0 < 0 else [], jag=0.3, seed=seed)
        rust(p, guard, 0.6, 0.35, 0.18, 0.13, seed + 1, lift=0.26)
        for u, v in ((0.2, 0.2), (0.8, 0.75)):
            c = Vector(guard(u, v))
            d = (c - Vector((c.x, y0, AXLE))).normalized()
            spun(p, "Detail", c, c + d * 0.5, [(0, 0.34), (1, 0.26)], 6)
        strap(p, [(-3.7, y0 * 0.8, -18.6), (-3.2, y0, -16.95), (0, y0, -16.5), (3.2, y0, -16.95), (3.7, y0 * 0.8, -18.6)], 0.7, (0, 1, 0))


def wheel(b, name, y, seed):
    p = b.node(name, at=(0, y, AXLE))
    tube_ = FLAT @ Matrix.Rotation(math.pi / 2, 4, "Z")  # the lathe turns round x
    tube(p, "Hardware", [(-2.45, 2.2), (-2.5, 3.2), (-2.0, 3.55), (2.0, 3.55), (2.5, 3.2), (2.45, 2.2)], 28, tube_)
    for i in range(11):
        if i == (4 if seed else 8):
            continue  # a tread block is gone
        a = TAU * i / 11
        out, tan = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        p.slab(
            "Hardware",
            face(out * 3.35, (1, 0, 0), tan, out),
            [(-2.35, -0.75), (0, -0.15), (2.35, -0.75), (2.35, 0.2), (0, 0.75), (-2.35, 0.2)],
            0.45,
            0.12,
        )
    spun(p, "Detail", (-2.0, 0, 0), (2.0, 0, 0), ring(1.9, 2.45, 4.0, 0.15), 24)
    for s in (-1, 1):
        for i in range(5):
            a = TAU * i / 5 + seed + 0.6 * (s > 0)
            d = Vector((0, math.cos(a), math.sin(a)))
            p.bent(
                "Primary" if i % 2 else "Accent",
                [d * 0.4 + Vector((s * 1.9, 0, 0)), d * 2.15 + Vector((s * 2.05, 0, 0))],
                [1.0, 0.75],
                0.55,
                Vector((0, -d.z, d.y)),
                0.12,
            )
            c = d * 1.85 + Vector((s * 2.3, 0, 0))
            spun(p, "Detail", c, c + Vector((s * 0.45, 0, 0)), [(0, 0.3), (1, 0.22)], 6)
        spun(p, "Accent", (s * 1.6, 0, 0), (s * 2.65, 0, 0), [(0, 1.0), (0.7, 0.95), (1, 0.65)], 14)
        a = seed * 2 + s
        p.slab(
            "Secondary",
            side_frame(s, 2.2, math.cos(a) * 1.3, math.sin(a) * 1.3),
            [(-0.8, -0.6), (0.7, -0.8), (0.9, 0.5), (-0.6, 0.8)],
            0.3,
            0.08,
        )


def build():
    b = Remake("JunkSkateLeg", (12, 16, 50), JUNK, MESHES)
    junk_look(b)
    b.round = (1, 2)
    thigh(b)
    shin(b)
    foot(b)
    wheel(b, "wheels1", REACH, 0)
    wheel(b, "wheels2", -REACH, 1)
    return b
