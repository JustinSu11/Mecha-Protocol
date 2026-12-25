"""Salvage rotor. Two long blades off a transport helicopter and two broad paddles off another one, stacked on one mast over a
truck gearbox that still has its donors' paint. It stands on the mech (-z)."""

from kit.tier_salvage import *  # noqa: F403
from parts.JunkWing import Foil, dome, game, panel, section

GRADE = "Salvage"
MESHES = meshes({"Primary.Fan": [("fan", None), ("keepfan*", None)]})
MESHES.pop("Glow")
PLAIN = 11000

LOW, HIGH = 3.0, 5.6  # the heights of the two pairs of blades
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))

# the long blade: slim, square tip. (x, leading edge y, trailing edge y, middle z, thickness)
LONG = Foil([(9.0, 2.3, -3.0, 0.0, 1.3), (12.0, 3.1, -4.3, 0.0, 1.2), (27.0, 3.1, -4.3, 0.0, 0.8), (29.6, 2.4, -4.3, 0.0, 0.55)])
# the broad blade: a paddle that widens to a round tip
BROAD = Foil(
    [
        (8.0, 2.2, -2.6, 0.0, 1.1),
        (11.0, 3.6, -4.6, 0.0, 1.0),
        (19.0, 4.4, -6.0, 0.0, 0.8),
        (22.0, 3.8, -5.8, 0.0, 0.6),
        (23.6, 1.8, -4.2, 0.0, 0.45),
        (24.2, -0.4, -2.4, 0.0, 0.35),
    ]
)


def post(q, ch, z0, z1, r, sides=32, c=0.16, at=(0, 0)):
    h = z1 - z0
    a = Vector((at[0], at[1], 0))
    spun(q, ch, a + Vector((0, 0, z0)), a + Vector((0, 0, z1)), [(0, r - c), (c / h, r), (1 - c / h, r), (1, r - c)], sides)


def zring(q, ch, z0, z1, r0, r1, c=0.14, sides=40):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def hexnut(q, at, way, r, ch="Detail"):
    at, way = Vector(at), Vector(way).normalized()
    spun(q, "Hardware", at - way * 0.05, at + way * r * 0.35, [(0, r * 1.35), (1, r * 1.3)], 12)
    spun(q, ch, at + way * r * 0.3, at + way * r * 1.15, [(0, r), (0.8, r), (1, r * 0.72)], 6)


def rod(q, a, b, r=0.3, ch="Detail"):
    """A control rod with a rod end screwed on each side."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    spun(q, ch, a, b, [(0, r), (1, r)], 10)
    spun(q, "Hardware", a.lerp(b, 0.4), a.lerp(b, 0.6), [(0, r * 1.2), (0.2, r * 1.7), (0.8, r * 1.7), (1, r * 1.2)], 6)
    for e, k in ((a, 1), (b, -1)):
        u = d.orthogonal().normalized()
        spun(q, "Ivory", e - u * r * 1.5, e + u * r * 1.5, [(0, r * 1.5), (0.2, r * 2.1), (0.8, r * 2.1), (1, r * 1.5)], 14)
        hexnut(q, e + u * r * 1.4, u, r * 1.1)
        spun(q, "Hardware", e + d * k * r * 1.8, e + d * k * r * 4.0, [(0, r * 1.4), (0.8, r * 1.4), (1, r)], 6)


def cuff(q, x0, x1, wide, z, ch):
    """The doubled adapter plates that bolt a donor blade to the new head: bare steel above and below, a strap of its own paint."""
    for s in (1, -1):
        f = frame((0, 0, z + s * 0.62), X, Y if s > 0 else (0, -1, 0))
        out = [(x0, -wide * 0.62), (x1 - 1.4, -wide), (x1, -wide + 1.2), (x1, wide - 1.2), (x1 - 1.4, wide), (x0, wide * 0.62)]
        if s < 0:
            out = [(x, -y) for x, y in out][::-1]
        q.slab("Ivory", f, out, 0.45, 0.12)
        q.slab(ch, f @ Matrix.Translation((0, 0, 0.4)), box(x0 + 0.5, -0.75, x1 - 0.5, 0.75, 0.3), 0.35, 0.1)
        for x in (x0 + 1.0, x1 - 1.0, (x0 + x1) / 2):
            for y in (-wide + 1.15, wide - 1.15):
                if x < x0 + 1.5:
                    y *= 0.6
                hexnut(q, f @ Vector((x, y, 0.45)), (0, 0, s), 0.34)
        for x in (x0 + 1.4, x1 - 1.6):
            hexnut(q, f @ Vector((x, 0, 0.75)), (0, 0, s), 0.3)


def long_blade(q, marks, seed, text):
    z = LOW
    w = LONG
    with q.placed(Matrix.Translation((0, 0, z))):
        section(q, "Primary", w, 9.2, 29.6, 0.0, 0.999, 14, 12)
        section(q, "Ivory", w, 11.0, 29.65, 0.0, 0.14, 12, 6, -0.08)  # steel strip on the leading edge
        section(q, "Secondary", w, 23.6, 29.7, 0.15, 0.999, 4, 10, -0.07)  # the white tip of the donor
        section(q, "Accent", w, 22.2, 23.0, 0.15, 0.999, 2, 10, -0.07)
        # a repair plate off the third machine, bolted over a crack
        panel(q, "Accent", w, 14.0, 17.6, 0.24, 0.86, 1, 0.2, 0.14, 3, 6)
        for x in (14.5, 17.1):
            for u in (0.32, 0.55, 0.78):
                hexnut(q, w.pt(x, u, 1, 0.12), (0, 0, 1), 0.24)
        number(marks, Matrix.Translation((0, 0, z)) @ w.frame(20.4, 0.55, 1, 0.04), text, 2.8, "Secondary", seed, 0.05)
        # rows of new rivets along the spar and the trailing edge, and the seams of the donor's skin
        for x in [12.6 + 1.3 * i for i in range(13)]:
            for u in (0.2, 0.9):
                f = w.frame(x, u, 1, 0.0)
                if round((x - 12.6) / 1.3) % 2 == 0:
                    dome(marks, Matrix.Translation((0, 0, z)) @ f @ Vector((0, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), 0.36)
        for x in (13.2, 18.3, 25.6):
            section(q, "Hardware", w, x, x + 0.14, 0.15, 0.995, 1, 10, -0.035)
        # trim tab
        q.slab("Ivory", frame((18.0, -4.35, -0.05), X, Y), [(0, -0.9), (3.4, -0.9), (3.6, 0.2), (-0.2, 0.2)], 0.16, 0.05)
        for x in (19.0, 20.2):
            hexnut(q, (x, -4.5, 0.1), (0, 0, 1), 0.18)
        # tip cap with its weight studs
        section(q, "Hardware", w, 29.3, 29.95, 0.0, 0.999, 1, 12, -0.14)
    cuff(q, 5.6, 12.6, 3.0, z, "Primary")


def broad_blade(q, marks, seed, text):
    z = HIGH
    w = BROAD
    with q.placed(Matrix.Translation((0, 0, z))):
        section(q, "Secondary", w, 8.2, 24.2, 0.0, 0.999, 20, 12)
        section(q, "Hardware", w, 9.5, 23.8, 0.0, 0.1, 16, 5, -0.08)
        section(q, "Accent", w, 19.2, 24.25, 0.11, 0.999, 8, 10, -0.08)
        section(q, "Primary", w, 17.6, 18.5, 0.11, 0.999, 2, 10, -0.08)
        # ribs that the donor's skin was pressed over
        for x in (12.6, 14.4, 16.2):
            section(q, "Secondary", w, x, x + 0.45, 0.16, 0.9, 1, 8, -0.14)
        for x in (10.8, 13.7, 15.5, 17.2):
            for u in (0.17, 0.9):
                f = w.frame(x, u, 1, 0.0)
                dome(marks, Matrix.Translation((0, 0, z)) @ f @ Vector((0, 0, 0)), f.to_3x3() @ Vector((0, 0, 1)), 0.36, "Ivory")
        for x in [12.0 + 1.25 * i for i in range(6)]:
            q.bolt(w.frame(x, 0.06, 1, 0.02), 0, 0, 0, 0.16, "Detail")
        # a ratchet strap still round the paddle, over a split in its skin
        ring_ = [w.pt(15.3, u, 1, 0.14) for u in (0.0, 0.1, 0.25, 0.45, 0.65, 0.85, 1.0)] + [
            w.pt(15.3, u, -1, 0.14) for u in (0.85, 0.5, 0.2)
        ]
        strap(q, ring_, (1, 0, 0), 0.8)
        ratchet(q, w.pt(15.3, 0.5, 1, 0.3), Y, Z, 0.75)
        number(marks, Matrix.Translation((0, 0, z)) @ w.frame(21.3, 0.5, 1, 0.1), text, 3.0, "Secondary", seed, 0.05)
    cuff(q, 4.8, 11.6, 3.1, z, "Accent")


def build():
    b = Remake("SalvageRotor", (60, 60, 20), PAINT, MESHES)
    look(b, **dict(MAT, Primary=(0.1, 0.62), Secondary=(0.05, 0.66), Accent=(0.12, 0.6), Ivory=(0.75, 0.52), Detail=(0.9, 0.38)))
    p = b.main
    marks = b.node("keep", soft=0)
    p.bevel = 0.05
    # ---- the foot: a bare adapter plate on the cube, and the old bell housing's orange flange on it
    adapter(p, frame((0, 0, -10), X, Y), 10, 10, 0.6, 1.2, 0.36, (4, 4))
    p.slab("Primary", frame((0, 0, -9.45), X, Y), box(-4.0, -4.0, 4.0, 4.0, 1.6), 0.6, 0.15)
    spun(p, "Primary", (0, 0, -9.0), (0, 0, -7.0), [(0, 4.2), (0.25, 4.2), (1, 3.2)], 32)
    flange(p, (0, 0, -6.9), Z, 2.6, 4.0, 0.6, 12)

    # ---- the truck gearbox, standing on end: sea green case, cast ribs, bare covers
    def case(z, hx, hy, c=1.1):
        return [(x, y, z) for x, y in box(-hx, -hy, hx, hy, c)]

    p.loft("Accent", FLAT, [case(-6.8, 3.2, 3.5), case(-6.2, 4.1, 4.4), case(-3.2, 4.1, 4.4), case(-2.5, 3.0, 3.3)])
    for z in (-5.9, -4.95, -4.0):
        p.loft("Accent", FLAT, [case(z, 4.3, 4.6), case(z + 0.34, 4.3, 4.6)])
    for s in (1, -1):  # front and back: power take-off covers
        f = frame((0, s * 4.55, -4.8), (-s, 0, 0), Z)
        adapter(p, f, 5.4, 3.0, 0.4, 0.6, 0.26, (3, 2))
        spun(p, "Hardware", (0, s * 4.85, -4.8), (0, s * 5.6, -4.8), [(0, 1.1), (0.6, 1.1), (1, 0.75)], 20)
        hexnut(p, (0, s * 5.55, -4.8), (0, s, 0), 0.5)
    post(p, "Ivory", -2.55, -1.9, 3.5)
    boltring(p, (0, 0, -1.9), X, Y, 2.9, 12, 0.28)
    post(p, "Primary", -2.2, -1.3, 2.1)
    # doubled brackets, two mismatched struts to each corner of the foot
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        twin_bracket(p, P3(a, 5.9, -9.0), P3(a, 3.0, -2.5), 0.7, P3(a + math.pi / 2, 1), 0.26)

    # ---- the drive: an orange motor out of a forklift on one side, joined by a shaft with two universal joints
    A = lambda x, z=-6.2, y=0: Vector((x, y, z))
    spun(p, "Primary", A(6.6), A(12.0), [(0, 2.0), (0.06, 2.45), (0.94, 2.45), (1, 2.0)], 28)
    for x in (7.5, 8.4, 9.3, 10.2, 11.1):
        spun(p, "Primary", A(x), A(x + 0.3), [(0, 2.45), (0.2, 2.8), (0.8, 2.8), (1, 2.45)], 28)
    spun(p, "Ivory", A(12.0), A(12.9), [(0, 1.9), (0.4, 1.9), (1, 1.2)], 28)
    hexnut(p, A(12.85), (1, 0, 0), 0.65)
    spun(p, "Ivory", A(5.9), A(6.7), [(0, 2.2), (1, 2.2)], 28)
    spun(p, "Detail", A(4.0), A(5.9), [(0, 0.55), (1, 0.55)], 14)
    for x in (4.5, 5.5):
        spun(p, "Hardware", A(x - 0.35), A(x + 0.35), [(0, 0.8), (0.2, 1.05), (0.8, 1.05), (1, 0.8)], 8)
        spun(p, "Detail", A(x, -6.2, -1.25), A(x, -6.2, 1.25), [(0, 0.3), (1, 0.3)], 8)
    p.slab("Hardware", frame((8.5, 0, -9.0), X, Y), box(-2.4, -2.2, 2.4, 2.2, 0.4), 0.9, 0.15)
    p.slab("Ivory", frame((5.0, 0, -9.45), X, Y), box(-2, -1.6, 6.0, 1.6, 0.5), 0.5, 0.1)
    for x in (8.0, 10.6):  # webbing over the motor
        strap(
            p, [A(x, -6.2) + Vector((0, math.cos(t) * 2.9, math.sin(t) * 2.9)) for t in (TAU * i / 14 for i in range(14))], (1, 0, 0), 0.7
        )
    ratchet(p, A(10.6, -3.3), Y, Z, 0.8)

    # ---- a truck's air tank on the other side, white, held by two ratchet straps
    T = lambda y, z=-5.9, x=-8.4: Vector((x, y, z))
    spun(p, "Secondary", T(-5.0), T(5.0), [(0, 1.2), (0.03, 2.3), (0.09, 2.75), (0.91, 2.75), (0.97, 2.3), (1, 1.2)], 28)
    for y in (-4.2, 4.2):
        spun(p, "Ivory", T(y - 0.25), T(y + 0.25), [(0, 2.75), (0.2, 2.9), (0.8, 2.9), (1, 2.75)], 28)
    for y in (-2.3, 2.3):
        strap(p, [T(y) + Vector((math.cos(t) * 2.92, 0, math.sin(t) * 2.92)) for t in (TAU * i / 14 for i in range(14))], (0, 1, 0), 0.85)
        ratchet(p, T(y, -3.0), X, Z, 0.85)
        p.slab("Hardware", frame(T(y, -9.1, -6.2), X, Y), box(-3.4, -0.5, 2.4, 0.5, 0.2), 0.7, 0.1)
    number(marks, frame((-8.4, 0, -3.1), Y, (-1, 0, 0)), "07", 1.6, "Hardware", 5, 0.02)
    braid(p, [T(5.1, -5.6), T(6.4, -4.6, -6.0), Vector((-3.0, 5.4, -3.0)), Vector((-1.4, 3.4, -2.5))], 0.34, "Accent", "Hardware")
    braid(p, [A(12.0, -4.6), Vector((8.6, 3.6, -3.0)), Vector((3.8, 4.6, -2.8)), Vector((1.6, 3.4, -2.6))], 0.3, "Accent", "Hardware")
    braid(p, [T(-5.1, -5.8), T(-6.4, -5.0, -5.0), Vector((-2.0, -5.2, -5.8)), Vector((-1.6, -3.9, -6.4))], 0.34, "Accent", "Hardware")

    # ---- the lower swash plate (a brake disc), on three hydraulic rams
    zring(p, "Ivory", -0.5, 0.05, 1.8, 4.1, 0.1)
    zring(p, "Hardware", -0.3, -0.1, 4.0, 4.35, 0.06)
    for i in range(12):
        a = TAU * i / 12
        post(p, "Hardware", 0.0, 0.1, 0.3, 10, 0.02, (math.cos(a) * 3.3, math.sin(a) * 3.3))
    for i in range(3):
        a = TAU * i / 3 + 0.8
        p.piston(P3(a, 4.3, -3.0), P3(a, 3.5, -0.4), 0.5, 0.45)
        p.slab("Primary", frame(P3(a, 2.6, -3.0), P3(a, 1), Z), box(0, -0.5, 2.1, 0.4, 0.2), 0.7, 0.15, both=True)

    # ======== everything below spins ========
    f = b.node("fan", soft=0)
    fm = b.node("keepfantext", soft=0)
    post(f, "Hardware", -1.4, 8.0, 1.2, 28)
    zring(f, "Primary", 0.2, 0.9, 1.2, 3.8, 0.12)
    boltring(f, (0, 0, 0.92), X, Y, 2.6, 10, 0.22)
    post(f, "Ivory", 1.3, 1.9, 1.9)
    # the lower head, off the transport: an orange yoke along x
    yoke = [(-6.4, -2.0), (-2.6, -2.7), (2.6, -2.7), (6.4, -2.0), (6.4, 2.0), (2.6, 2.7), (-2.6, 2.7), (-6.4, 2.0)]
    f.slab("Primary", frame((0, 0, LOW - 1.75), X, Y), yoke, 0.7, 0.16, both=True)
    f.slab("Primary", frame((0, 0, LOW + 1.05), X, Y), yoke, 0.5, 0.14, both=True)
    post(f, "Accent", LOW - 1.1, LOW + 1.1, 2.3)
    # an adapter between the two heads
    flange(f, (0, 0, (LOW + HIGH) / 2 + 0.25), Z, 1.1, 2.7, 0.6, 8)
    # the upper head, off the other one: a sea green yoke along y
    with f.placed(Matrix.Rotation(math.pi / 2, 4, "Z")):
        f.slab("Accent", frame((0, 0, HIGH - 1.45), X, Y), [(x * 0.9, y * 0.95) for x, y in yoke], 0.5, 0.14, both=True)
        f.slab("Accent", frame((0, 0, HIGH + 1.05), X, Y), [(x * 0.9, y * 0.95) for x, y in yoke], 0.6, 0.16, both=True)
    post(f, "Secondary", HIGH - 1.0, HIGH + 1.0, 2.2)
    for k in (0, 1, 2, 3):  # U bolts hold the second head on top of the first
        a = math.pi / 4 + k * math.pi / 2
        post(f, "Detail", LOW - 2.0, HIGH + 1.9, 0.24, 10, 0.04, (math.cos(a) * 3.0, math.sin(a) * 3.0))
        for z in (LOW - 1.75, HIGH + 1.7):
            hexnut(f, P3(a, 3.0, z), (0, 0, 1 if z > LOW else -1), 0.38)
    post(f, "Ivory", HIGH + 1.6, HIGH + 2.3, 1.9)
    boltring(f, (0, 0, HIGH + 2.3), X, Y, 1.4, 8, 0.22)
    hexnut(f, (0, 0, 8.0), (0, 0, 1), 0.85)
    # the stabilizer bar of the old two blade head, with a weight at each end
    a = math.radians(45)
    for s in (1, -1):
        d = P3(a, s)
        spun(f, "Hardware", d * 1.0 + Vector((0, 0, 7.6)), d * 8.0 + Vector((0, 0, 7.6)), [(0, 0.55), (1, 0.45)], 12)
        spun(
            f,
            "Primary" if s > 0 else "Secondary",
            d * 7.4 + Vector((0, 0, 7.6)),
            d * 10.4 + Vector((0, 0, 7.6)),
            [(0, 0.6), (0.12, 1.1), (0.4, 1.4), (0.8, 1.15), (1, 0.45)],
            20,
        )
        spun(
            f, "Hardware", d * 3.6 + Vector((0, 0, 7.6)), d * 4.4 + Vector((0, 0, 7.6)), [(0, 0.45), (0.2, 0.75), (0.8, 0.75), (1, 0.45)], 8
        )
    spun(f, "Hardware", P3(a, -1.6, 7.6), P3(a, 1.6, 7.6), [(0, 0.6), (0.1, 0.9), (0.9, 0.9), (1, 0.6)], 14)

    for i in range(4):
        ang = TAU * i / 4
        place = Matrix.Rotation(ang, 4, "Z")
        long_ = i % 2 == 0
        z = LOW if long_ else HIGH
        with f.placed(place):
            with fm.placed(place):
                if long_:
                    long_blade(f, fm, 3 + i, "41" if i == 0 else "16")
                else:
                    broad_blade(f, fm, 11 + i, "8" if i == 1 else "3")
            # the grip and its bearing
            spun(
                f,
                "Hardware",
                Vector((3.4, 0, z)),
                Vector((6.6, 0, z)),
                [(0, 1.0), (0.15, 1.3), (0.35, 1.05), (0.65, 1.05), (0.85, 1.35), (1, 1.1)],
                20,
            )
            spun(f, "Ivory", Vector((4.5, 0, z)), Vector((5.1, 0, z)), [(0, 1.1), (0.2, 1.45), (0.8, 1.45), (1, 1.1)], 20)
            # pitch horn to the front, link down to the swash plate
            f.slab("Ivory", frame((0, 0, z - 0.5), X, Y), [(4.4, 0.8), (5.8, 0.8), (4.6, 3.6), (3.6, 3.6)], 0.55, 0.12)
        rod(f, place @ Vector((2.9, 2.0, 0.8)), place @ Vector((4.1, 3.25, z - 0.4)), 0.24)
    balance(b, "fan")
    return game(b, light={"Secondary": 0.5, "Ivory": 0.5, "*": 0.8}, spin=(0, 0))
