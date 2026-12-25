"""Forbidden rotor, "Deathwatch Lantern". A wrought-iron lantern hangs open round a pale green ghost flame, with a drowned town at the
flame's feet. Under it turns a rotor whose four blades are the wings of a death's-head hawkmoth forged in black iron and dusty
bronze: two long forewings and two broad yellow hindwings, opposite each other. It stands on the mech (-z)."""

from kit.specials import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(Primary="#2a303c", Secondary="#76552f", Accent="#b98b34", Hardware="#14161b", Detail="#8d968a")
# Two groups move: the painted rotor and its own lights. The lantern and its town stand still.
MESHES = {
    "Primary.Fan": [
        ("fan", ("Primary", "Secondary", "Accent", "Hardware", "Detail")),
        ("keepfan", None),
        ("keepwing", ("Primary", "Secondary", "Accent", "Hardware", "Detail")),
        ("keepkeepwing", None),
    ],
    "Glow.Fan": [("fan", ("Glow",)), ("keepwing", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Accent"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#a0f06e"
PLAIN = 12000


def ghost_at(co):
    """The colors of the ghost light at each point, from the deepest to the palest, and which of them this point has."""
    steps = ((0.0, 0.2, 0.07), (0.06, 0.55, 0.12), (0.4, 0.92, 0.26), (0.82, 1.0, 0.68))
    if co.z < -0.5 or math.hypot(co.x, co.y) > 9:
        return steps, 0.8  # the eye spots on the wings, and the lights on the rotor and the gearbox
    if co.z < 0.7:
        return steps, 0.28  # still water
    if math.hypot(co.x, co.y) < 2.8 and co.z < 8:
        # The flame: a pale heart low down, green above it, and dark tips, with streaks that twist upward.
        height = (co.z - 1.4) / 6.2
        return steps, 1.0 - 1.05 * height + 0.45 * noise.noise(Vector((co.x, co.y, co.z * 0.45)) * 1.4)
    # The windows of the town burn warmer than the fire, so that they stay readable in front of it.
    return ((1.0, 0.9, 0.5), (1.0, 0.93, 0.58)), 0.0


SHADES = {"Glow": lit(GLOW, ghost_at)}

P3 = lambda a, r, z=0.0: Vector((math.cos(a) * r, math.sin(a) * r, z))
ZB = -2.1  # the height of the blades
ROOT = 8.4
WIDE = 1.24  # how much wider the lantern and its town are than drawn


def zring(q, ch, z0, z1, r0, r1, c=0.14, sides=48):
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def table(rows, x):
    if x <= rows[0][0]:
        return rows[0][1]
    for a, b in zip(rows, rows[1:]):
        if x <= b[0]:
            return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return rows[-1][1]


# ---------------------------------------------------------------- the two moth wings
# Leading and trailing edge of each wing as (distance from the hub, how far forward).
FORE = dict(
    lead=((8.4, 1.6), (11, 2.9), (15, 4.0), (20, 5.0), (25, 5.9), (28, 6.1), (29.9, 5.4)),
    trail=((8.4, -1.6), (10, -2.9), (13, -4.4), (18, -6.9), (21.5, -8.6), (23, -8.8), (24.6, -6.6), (27, -2.6), (29, 1.6), (29.9, 5.0)),
    far=29.9,
)
HIND = dict(
    lead=((8.4, 1.8), (10.5, 3.9), (14, 5.3), (18, 5.4), (21, 4.1), (22.8, 1.8), (23.4, -0.6)),
    trail=((8.4, -1.8), (10, -4.4), (12, -7.6), (14.5, -9.4), (18, -8.9), (20.8, -6.6), (22.6, -3.8), (23.4, -1.2)),
    far=23.4,
)


def edges(w, r):
    return table(w["lead"], r), table(w["trail"], r)


def surf(w, r, u, lift=0.0):
    """A point on top of a wing: u runs from the leading edge (0) to the trailing edge (1)."""
    le, te = edges(w, r)
    camber = 0.85 * math.sin(math.pi * min(1, u * 0.85 + 0.12)) - 0.35 * u
    return Vector((r, le + (te - le) * u, ZB + camber * (1 - 0.35 * (r - ROOT) / (w["far"] - ROOT)) + lift))


def sheet(q, ch, w, f0, f1, s0, s1, lo, hi, n=8, m=3, gap=0.0):
    """A plate that follows the wing: between the veins f0(r) and f1(r), from r = s0 to s1, from height lo to hi."""
    rings = []
    for i in range(n + 1):
        r = s0 + (s1 - s0) * i / n
        le, te = edges(w, r)
        wide = max(le - te, 0.01)
        a, b = f0(r) + gap / wide, f1(r) - gap / wide
        if b - a < 0.01:
            a = b = (a + b) / 2
            b += 0.01
        us = [a + (b - a) * j / m for j in range(m + 1)]
        rings.append([tuple(surf(w, r, u, hi)) for u in us] + [tuple(surf(w, r, u, lo)) for u in reversed(us)])
    q.loft(ch, FLAT, rings)


def vein(end_r, end_u):
    """u of a vein at r: they all start in the middle of the root and fan out."""

    def u(r):
        k = max(0.0, min(1.0, (r - ROOT) / (end_r - ROOT)))
        return 0.5 + (end_u - 0.5) * (1 - (1 - k) ** 1.7)

    return u


def line(w, u, r0, r1, lift, n=14):
    return [surf(w, r0 + (r1 - r0) * i / n, u(r0 + (r1 - r0) * i / n), lift) for i in range(n + 1)]


def arc_across(w, r0, bend, wave, lift, n=18, u0=0.04, u1=0.96):
    """A wavy line from the front of the wing to its back, around r0."""
    out = []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        r = r0 + bend * math.sin(math.pi * u) + wave * (1 if i % 2 else -1)
        le, te = edges(w, r)
        out.append(surf(w, min(r, w["far"] - 0.3), u, lift))
    return out


def eye(q, w, r, u, size):
    """An eye spot: iron and bronze rings round a green light with a dark slit."""
    c = surf(w, r, u, 0.35)
    for ch, z, rad, h in (("Hardware", 0.0, 1.0, 0.45), ("Accent", 0.25, 0.83, 0.34), ("Hardware", 0.4, 0.66, 0.3)):
        spun(
            q, ch, c + Vector((0, 0, z)), c + Vector((0, 0, z + h)), [(0, rad * size), (1, rad * size * 0.9)], 16
        )
    spun(q, "Glow", c + Vector((0, 0, 0.6)), c + Vector((0, 0, 0.86)), [(0, 0.53 * size), (1, 0.34 * size)], 16)
    pupil = c + Vector((-0.05 * size, -0.03 * size, 0.76))
    spun(q, "Hardware", pupil, pupil + Vector((0, 0, 0.2)), [(0, 0.27 * size), (1, 0.21 * size)], 10)
    glint = c + Vector((0.07 * size, 0.09 * size, 0.94))
    spun(q, "Glow", glint, glint + Vector((0, 0, 0.1)), [(0, 0.085 * size), (1, 0.05 * size)], 8)
    for i in range(8):
        a = TAU * i / 8
        p = c + P3(a, size * 0.91, 0.55)
        spun(q, "Detail", p, p + Vector((0, 0, 0.22)), [(0, 0.17), (1, 0.12)], 6)


def margin(q, w, ch, side, lift, r, r0=None):
    pts = [surf(w, (r0 or ROOT) + (w["far"] - (r0 or ROOT)) * i / 10, side, lift) for i in range(11)]
    pipe(q, ch, pts, r, 5, 1)


def scallops(q, w, ch, points):
    """Pointed lobes along the outer edge of a wing, one at the end of each vein."""
    for (r0, u0), (r1, u1) in zip(points, points[1:]):
        a, b = surf(w, r0, u0, 0.05), surf(w, r1, u1, 0.05)
        along_ = b - a
        out = Vector((-along_.y, along_.x, 0)).normalized()
        if out.dot(a.lerp(b, 0.5) - Vector((14, 0, ZB))) < 0:
            out = -out
        tip = a.lerp(b, 0.62) + out * min(1.7, along_.length * 0.5)
        q.loft(ch, FLAT, [[tuple(v + Vector((0, 0, z))) for v in (a, a.lerp(tip, 0.6), tip, b)] for z in (-0.28, 0.06)])


def forewing(q, flat):
    """`flat` takes the plates, the spar and the eye, which every mech shows whole. Thinned out, they fell into shards."""
    w = FORE
    lead, trail = (lambda r: 0.0), (lambda r: 1.0)
    sheet(flat, "Hardware", w, lead, trail, ROOT, w["far"] - 0.05, -0.45, 0.02, 10, 6)
    ends = ((29.6, 0.2), (28.6, 0.5), (27.0, 0.74), (25.2, 0.9), (22.6, 0.98), (18.0, 1.0))
    veins = [lead] + [vein(*e) for e in ends] + [trail]
    # the cells between the veins: bronze at the shoulder, black iron in the middle, a bronze band and a dusky hem. The joints
    # sit at the same share of every cell's length, so that the bands run round the wing as they do on the moth
    for i, (a, b) in enumerate(zip(veins, veins[1:])):
        stop = min(w["far"] - 0.4, (ends[max(0, i - 1)][0] + ends[min(i, len(ends) - 1)][0]) / 2 + 0.3)
        if i == len(veins) - 2:
            stop = 19.0
        long = stop - 9.4
        cuts = [9.4 + long * k for k in (0, 0.22, 0.55, 0.8, 1)]
        for k, ch in enumerate(("Secondary" if i % 2 else "Primary", "Primary", "Secondary", "Primary")):
            s0, s1 = cuts[k] + 0.14, cuts[k + 1] - 0.14
            if s1 - s0 > 0.6:
                sheet(flat, ch, w, a, b, s0, s1, -0.02, 0.34 + 0.08 * (k % 2), 3, 1, 0.22)
                if k == 2:  # a small raised scale in the bronze band
                    mid = lambda r, a=a, b=b: (a(r) + b(r)) / 2 - 0.02
                    hi = lambda r, a=a, b=b: (a(r) + b(r)) / 2 + 0.035
                    sheet(flat, "Accent", w, mid, hi, s0 + 0.4, s1 - 0.4, 0.25, 0.58, 2, 1)
    for e, v in zip(ends, veins[1:-1]):
        pipe(flat, "Hardware", line(w, v, 9.0, e[0], 0.4, 8), lambda t: 0.42 - 0.22 * t, 4, 1)
    # the two pale wavy bands of the moth
    pipe(flat, "Detail", arc_across(w, 21.6, 1.7, 0.0, 0.62, 10, 0.06, 0.93), 0.3, 4, 1)
    pipe(flat, "Detail", arc_across(w, 12.0, 1.0, 0.0, 0.62, 8, 0.08, 0.92), 0.24, 4, 1)
    pipe(q, "Glow", arc_across(w, 24.0, 1.6, 0.0, 0.5, 18, 0.14, 0.82), 0.14, 6, 2)
    # the heavy front spar with its clamps
    pipe(flat, "Primary", [surf(w, ROOT - 0.6 + (w["far"] - ROOT + 0.4) * i / 10, 0.03, 0.05) for i in range(11)], lambda t: 0.85 - 0.6 * t, 6, 1)
    pipe(q, "Detail", [surf(w, ROOT + (w["far"] - ROOT - 0.8) * i / 30, 0.11, 0.42) for i in range(31)], lambda t: 0.2 - 0.1 * t, 6, 1)
    for r in (11.5, 15.5, 19.5, 23.5, 27.0):
        c = surf(w, r, 0.035, 0.05)
        rad = 0.95 - 0.6 * (r - ROOT) / (w["far"] - ROOT)
        spun(
            q, "Accent", c - Vector((0.28, 0, 0)), c + Vector((0.28, 0, 0)), [(0, rad), (0.2, rad * 1.14), (0.8, rad * 1.14), (1, rad)], 14
        )
    margin(flat, w, "Secondary", 0.99, 0.12, 0.27)
    scallops(
        flat, w, "Secondary", ((29.6, 0.6), (28.0, 0.99), (26.4, 0.99), (24.8, 0.99), (23.0, 0.99), (21.0, 0.99), (18.6, 0.99), (16.2, 0.99))
    )
    for r, u in ((29.0, 0.7), (27.4, 0.86), (25.6, 0.9), (23.6, 0.92)):  # pale dots in the hem
        c = surf(w, r - 0.5, u - 0.06, 0.3)
        spun(q, "Glow", c, c + Vector((0, 0, 0.28)), [(0, 0.34), (1, 0.22)], 10)
    eye(flat, w, 19.0, 0.38, 2.9)


def hindwing(q, flat):
    w = HIND
    lead, trail = (lambda r: 0.0), (lambda r: 1.0)
    sheet(flat, "Hardware", w, lead, trail, ROOT, w["far"] - 0.05, -0.4, 0.02, 9, 8)
    ends = ((22.6, 0.2), (23.0, 0.45), (22.4, 0.68), (20.8, 0.86), (18.0, 0.97), (14.6, 1.0))
    veins = [lead] + [vein(*e) for e in ends] + [trail]
    # dusty yellow with two black bands that run smoothly round the outer edge, as on the living moth
    reach = ((0.0, 22.4), (0.2, 22.4), (0.45, 22.8), (0.68, 22.0), (0.86, 20.2), (0.97, 17.2), (1.0, 14.2))
    for k0, k1, ch, high in (
        (0.1, 0.4, "Accent", 0.3),
        (0.4, 0.57, "Primary", 0.4),
        (0.57, 0.72, "Accent", 0.34),
        (0.72, 0.9, "Primary", 0.42),
        (0.9, 1.0, "Secondary", 0.36),
    ):
        rings = []
        for j in range(10):
            u = 0.04 + 0.92 * j / 9
            end = table(reach, u)
            r0, r1 = (ROOT + 0.6 + (end - ROOT - 0.6) * k for k in (k0, k1))
            rs = [r0 + 0.05 + (r1 - r0 - 0.1) * i for i in range(2)]
            rings.append([tuple(surf(w, r, u, high)) for r in rs] + [tuple(surf(w, r, u, -0.02)) for r in reversed(rs)])
        flat.loft(ch, FLAT, rings)
    for e, v in list(zip(ends, veins[1:-1]))[1::2]:
        pipe(flat, "Hardware", line(w, v, 9.0, e[0] - 0.6, 0.5, 8), lambda t: 0.26 - 0.14 * t, 4, 1)
    pipe(flat, "Primary", [surf(w, ROOT - 0.6 + (w["far"] - ROOT + 0.5) * i / 10, 0.03, 0.05) for i in range(11)], lambda t: 0.8 - 0.55 * t, 6, 1)
    for r in (11.5, 15.5, 19.5):
        c = surf(w, r, 0.035, 0.05)
        rad = 0.9 - 0.5 * (r - ROOT) / (w["far"] - ROOT)
        spun(
            q, "Accent", c - Vector((0.28, 0, 0)), c + Vector((0.28, 0, 0)), [(0, rad), (0.2, rad * 1.14), (0.8, rad * 1.14), (1, rad)], 14
        )
    margin(flat, w, "Primary", 0.985, 0.2, 0.34)
    scallops(
        flat, w, "Secondary", ((22.6, 0.25), (23.1, 0.9), (22.0, 0.99), (20.4, 0.99), (18.4, 0.99), (16.2, 0.99), (14.0, 0.99), (11.8, 0.99))
    )
    eye(flat, w, 17.0, 0.62, 2.0)


def grip(q):
    """The root of a blade, along +x: flap hinge, rubber bearing, pitch sleeve, two cheek plates and the pitch horn."""
    spun(q, "Hardware", (2.6, 0, ZB), (8.6, 0, ZB), [(0, 0.85), (1, 0.85)], 18)
    lug(q, Vector((4.4, -1.5, ZB)), Vector((4.4, 1.5, ZB)), 0.8)
    for x in (5.5, 6.05, 6.6):
        spun(q, "Detail", (x, 0, ZB), (x + 0.36, 0, ZB), [(0, 1.05), (0.3, 1.3), (0.7, 1.3), (1, 1.05)], 20)
    spun(q, "Secondary", (7.1, 0, ZB), (8.7, 0, ZB), [(0, 1.15), (0.2, 1.45), (0.8, 1.45), (1, 1.2)], 20)
    for s, h in ((1, 0.95), (-1, -1.4)):
        q.slab(
            "Primary",
            frame((0, 0, ZB + h), X, Y),
            [(6.9, -1.2), (9.4, -2.1), (11.6, -0.8), (11.6, 0.8), (9.4, 2.0), (6.9, 1.2)],
            0.45,
            0.14,
            both=True,
        )
        for x, y in ((9.3, -1.25), (9.3, 1.25), (10.7, 0)):
            q.bolt(frame((x, y, ZB + h + 0.45), X, Y), 0, 0, 0, 0.27)
    q.slab("Primary", frame((0, 0, ZB - 0.3), X, Y), [(6.9, 1.0), (8.4, 1.0), (7.4, 2.9), (6.5, 2.7)], 0.5, 0.12)


# ---------------------------------------------------------------- the drowned town
def house(p, x, y, yaw, wide, deep, high, lean=0.0, lit=((0, 0),)):
    m = Matrix.Translation((x, y, 0.35)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(lean, 4, "X")
    w, d = wide / 2, deep / 2
    p.loft("Detail", m, [[(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)] for z in (0, high)])
    ridge = high + wide * 0.62
    p.loft(
        "Secondary",
        m,
        [[(-w - 0.18, s * (d + 0.14), high - 0.06), (0, s * (d + 0.14), ridge), (w + 0.18, s * (d + 0.14), high - 0.06)] for s in (-1, 1)],
    )
    p.loft(
        "Hardware",
        m,
        [
            [(0.2, -0.2, high), (0.55, -0.2, high), (0.55, 0.2, high), (0.2, 0.2, high)],
            [(0.2, -0.2, ridge + 0.3), (0.55, -0.2, ridge + 0.3), (0.55, 0.2, ridge + 0.3), (0.2, 0.2, ridge + 0.3)],
        ],
    )
    for dx, dz in lit:  # lit windows, on the front and the back
        for s in (-1, 1):
            cx, cz = dx * wide * 0.25, high * 0.5 + dz * high * 0.25
            p.loft(
                "Glow",
                m,
                [
                    [
                        (cx - 0.21, s * (d + k), cz - 0.3),
                        (cx + 0.21, s * (d + k), cz - 0.3),
                        (cx + 0.21, s * (d + k), cz + 0.18),
                        (cx, s * (d + k), cz + 0.4),
                        (cx - 0.21, s * (d + k), cz + 0.18),
                    ]
                    for k in (-0.05, 0.07)
                ],
            )


def town(p):
    for x, y, yaw, wide, deep, high, lean, lit in (
        (-3.6, -2.7, 0.55, 1.5, 1.6, 1.25, 0.0, ((0, 0),)),
        (-1.3, -4.2, 0.15, 1.3, 1.3, 0.9, -0.12, ((0, 0),)),
        (1.4, -4.0, -0.25, 1.7, 1.4, 1.35, 0.0, ((-1, 0), (1, 0))),
        (3.8, -2.4, -0.7, 1.4, 1.5, 1.7, 0.1, ((0, 1), (0, -1))),
        (4.6, 0.9, -1.35, 1.5, 1.5, 1.2, -0.08, ((0, 0),)),
        (-4.7, 0.6, 1.3, 1.4, 1.6, 1.8, 0.06, ((0, 1), (0, -1))),
        (-3.0, 3.4, -0.7, 1.7, 1.6, 2.1, 0.0, ((-1, 1), (1, -1))),
        (3.2, 3.3, 0.6, 1.6, 1.7, 2.5, -0.05, ((0, 1), (0, -1))),
    ):
        house(p, x, y, yaw, wide, deep, high, lean, lit)
    # the church behind the flame, its tower leaning a little
    house(p, 0.9, 3.9, 0.0, 1.8, 2.0, 2.2, 0, ((0, 0),))
    m = Matrix.Translation((-0.8, 3.7, 0.35)) @ Matrix.Rotation(0.07, 4, "Y")
    p.loft("Detail", m, [[(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)] for z, w in ((0, 0.85), (3.9, 0.75))])
    p.loft("Primary", m, [[(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)] for z, w in ((3.9, 0.98), (4.2, 0.98))])
    p.loft("Secondary", m, [[(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)] for z, w in ((4.2, 0.8), (6.3, 0.05))])
    for s in (-1, 1):
        p.loft(
            "Glow", m, [[(a, s * k, b) for a, b in ((-0.24, 2.6), (0.24, 2.6), (0.24, 3.2), (0, 3.5), (-0.24, 3.2))] for k in (0.7, 0.86)]
        )
    # a broken bridge
    pts = [Vector((-2.6 + 1.3 * i, -1.9 - 0.25 * math.sin(i), 0.45 + 0.75 * math.sin(math.pi * i / 4.6))) for i in range(4)]
    p.bent("Detail", pts, [0.8, 0.8, 0.8, 0.7], 0.3, (0, 1, 0))
    for v in pts[1:]:
        spun(p, "Detail", (v.x, v.y, 0.3), (v.x, v.y, v.z), [(0, 0.34), (1, 0.24)], 6)
    # still water: broken rings of light between the houses
    for r, a0, a1 in ((2.3, 3.6, 5.7), (5.5, 4.0, 5.0), (5.6, 5.4, 6.5), (2.6, 0.1, 1.2), (2.5, 2.2, 3.1), (5.4, 1.7, 2.6)):
        pipe(p, "Glow", [P3(a0 + (a1 - a0) * i / 10, r, 0.45) for i in range(11)], lambda t: 0.03 + 0.08 * math.sin(math.pi * t), 5, 1)


# ---------------------------------------------------------------- the lantern
RIB = ((6.35, 0.0), (7.25, 1.3), (7.5, 3.0), (7.05, 4.8), (5.4, 6.4), (3.5, 7.5), (2.8, 8.2))


def lantern(p):
    # its floor: a dished iron tray with a bronze lip, the pool inside
    spun(p, "Primary", (0, 0, -1.35), (0, 0, 0.3), [(0, 1.8), (0.25, 4.6), (0.7, 6.5), (1, 6.75)], 48)
    zring(p, "Secondary", 0.15, 0.75, 6.2, 6.95, 0.14)
    zring(p, "Hardware", 0.2, 0.34, 0.4, 6.3, 0.04)
    for i in range(24):
        a = TAU * i / 24
        spun(p, "Detail", P3(a, 6.9, 0.45), P3(a, 7.2, 0.45), [(0, 0.28), (0.6, 0.25), (1, 0.14)], 8)
    for i in range(6):
        a = TAU * i / 6
        e, side = P3(a, 1), P3(a + math.pi / 2, 1)
        pts = [e * r + Vector((0, 0, z)) for r, z in RIB]
        p.bent("Primary", pts, [1.1, 1.05, 0.95, 0.9, 0.85, 0.8, 0.8], 0.6, side)
        pipe(p, "Secondary", [e * (r + 0.38) + Vector((0, 0, z)) for r, z in RIB], lambda t: 0.22 - 0.08 * t, 7, 3)
        # an outward scroll at the shoulder and at the foot
        for r0, z0, k, flip in ((7.6, 3.9, 0.95, 1),):
            curl = [
                e * (r0 + math.sin(t) * k * (1 - t / 9)) + Vector((0, 0, z0 + flip * (math.cos(t) - 1) * k * (1 - t / 9)))
                for t in (j * 0.55 for j in range(10))
            ]
            pipe(p, "Primary", curl, lambda t: 0.3 - 0.18 * t, 7, 2)
        for r, z in ((7.5, 3.0), (5.6, 6.4)):
            spun(
                p,
                "Accent",
                e * (r - 0.55) + Vector((0, 0, z)),
                e * (r + 0.55) + Vector((0, 0, z)),
                [(0, 0.3), (0.3, 0.55), (0.7, 0.55), (1, 0.3)],
                12,
            )
        # the pointed arch to the next rib, with its cusps
        b = a + TAU / 6
        arch = [
            P3(a + (b - a) * k / 12, 7.1 - 1.2 * (1 - abs(k / 6 - 1)) ** 1.5, 4.8 + 1.9 * (1 - abs(k / 6 - 1)) ** 0.6) for k in range(13)
        ]
        pipe(p, "Primary", arch, 0.27, 7, 1)
        tip = arch[6]
        spun(p, "Accent", tip, tip + Vector((0, 0, 1.0)), [(0, 0.34), (0.35, 0.42), (1, 0.04)], 10)
    # the hood that floats on the rib ends, and the ring it would hang by
    six = lambda rad, z, turn=0.0: [tuple(P3(TAU * i / 6 + turn, rad, z)) for i in range(6)]
    p.loft("Primary", FLAT, [six(r, z) for r, z in ((3.1, 8.05), (3.6, 8.3), (3.2, 8.55), (1.8, 9.05), (1.0, 9.15), (0.7, 9.4))])
    zring(p, "Secondary", 7.8, 8.15, 2.6, 3.45, 0.1, 6)
    for i in range(6):
        a = TAU * i / 6
        pipe(p, "Secondary", [P3(a, 3.6, 8.34), P3(a, 2.6, 8.88), P3(a, 1.0, 9.22)], 0.2, 7, 2)
        spun(p, "Glow", P3(a + TAU / 12, 2.5, 8.5), P3(a + TAU / 12, 2.3, 8.98), [(0, 0.34), (1, 0.2)], 8)
    pipe(p, "Secondary", [Vector((math.cos(TAU * i / 20) * 1.05, 0, 9.55 + math.sin(TAU * i / 20) * 0.45)) for i in range(21)], 0.22, 8, 1)
    # the flame: three twisting tongues and a small bright heart, rising from a bronze bowl
    spun(p, "Secondary", (0, 0, 0.3), (0, 0, 1.5), [(0, 1.5), (0.3, 0.8), (0.7, 1.0), (1, 1.55)], 24)
    spun(p, "Glow", (0, 0, 1.35), (0, 0, 2.6), [(0, 1.25), (0.35, 1.3), (0.7, 0.85), (1, 0.2)], 24)
    for i, (h, turn) in enumerate(((8.0, 1.0), (6.6, 3.1), (5.6, 5.2))):
        pts = []
        for j in range(12):
            t = j / 11
            rad = (0.55 + 0.6 * math.sin(math.pi * t)) * (1 - 0.55 * t)
            pts.append(P3(turn + t * 3.4, rad, 1.9 + (h - 1.9) * t))
        pipe(p, "Glow", pts, lambda t: (0.6 - 0.1 * i) * (1 - t) ** 0.8 + 0.04, 8, 2)


def skull(p):
    """The death's head of the moth, a badge on the gearbox."""
    f = frame((0, -4.05, -7.1), X, Z)  # looks to -y
    p.slab("Secondary", f, [(-2.1, -0.6), (-1.5, -1.6), (1.5, -1.6), (2.1, -0.6), (1.9, 1.5), (0, 2.2), (-1.9, 1.5)], 0.5, 0.14)
    head = [
        (-1.35, 0.6),
        (-1.0, 1.45),
        (0, 1.75),
        (1.0, 1.45),
        (1.35, 0.6),
        (0.95, -0.2),
        (0.62, -0.3),
        (0.55, -1.15),
        (-0.55, -1.15),
        (-0.62, -0.3),
        (-0.95, -0.2),
    ]
    p.slab("Detail", f @ Matrix.Translation((0, 0, 0.45)), head, 0.45, 0.18)
    for s in (-1, 1):
        p.slab(
            "Hardware",
            f @ Matrix.Translation((s * 0.56, 0.52, 0.84)),
            [(-0.36 * 1, -0.24), (0.3, -0.34), (0.42, 0.24), (-0.3, 0.34)],
            0.14,
            0.03,
        )
        spun(p, "Glow", f @ Vector((s * 0.56, 0.52, 0.9)), f @ Vector((s * 0.56, 0.52, 1.08)), [(0, 0.19), (1, 0.1)], 10)
    p.slab("Hardware", f @ Matrix.Translation((0, -0.05, 0.84)), [(0, 0.22), (-0.18, -0.16), (0.18, -0.16)], 0.14, 0.03)
    for x in (-0.3, 0, 0.3):
        p.slab("Hardware", f @ Matrix.Translation((x, -0.82, 0.84)), box(-0.05, -0.3, 0.05, 0.3), 0.12, 0.02)


def build():
    b = Remake("ForbiddenRotor", (60, 60, 20), PAINTS, MESHES)
    p = b.main
    p.bevel = 0.05
    # ---- the foot, on the 10 stud cube
    p.slab("Primary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.6), 0.8, 0.22)
    p.slab("Hardware", frame((0, 0, -9.3), X, Y), box(-4.5, -4.5, 4.5, 4.5, 1.4), 0.45, 0.1)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y:
                p.bolt(frame((x * 4.0, y * 4.0, -9.2), X, Y), 0, 0, 0, 0.42)
    # ---- the gearbox, buttressed like a tower
    spun(p, "Primary", (0, 0, -9.2), (0, 0, -5.4), [(0, 4.3), (0.15, 3.9), (0.75, 3.6), (1, 2.6)], 8)
    zring(p, "Secondary", -8.95, -8.5, 3.6, 4.45, 0.12, 8)
    zring(p, "Secondary", -6.3, -5.9, 3.0, 3.9, 0.12, 8)
    for i in range(6):
        a = TAU * i / 6
        side = P3(a + math.pi / 2, 1)
        p.bent("Hardware", [P3(a, 5.0, -8.9), P3(a, 4.6, -7.4), P3(a, 3.2, -5.6), P3(a, 2.0, -5.0)], [1.1, 0.95, 0.8, 0.6], 0.6, side)
        pipe(p, "Secondary", [P3(a, 5.3, -8.7), P3(a, 4.95, -7.4), P3(a, 3.45, -5.4)], 0.18, 6, 3)
        spun(p, "Detail", P3(a, 4.9, -9.2), P3(a, 4.9, -8.3), [(0, 0.55), (0.6, 0.45), (1, 0.15)], 10)
    skull(p)
    # ---- the mast and the lower swash plate on three jacks
    spun(p, "Detail", (0, 0, -5.4), (0, 0, -1.3), [(0, 1.25), (1, 1.25)], 24)
    zring(p, "Primary", -4.75, -4.15, 1.3, 3.7, 0.18)
    zring(p, "Detail", -4.55, -4.35, 3.6, 3.9, 0.06)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        p.piston(P3(a, 4.3, -8.0), P3(a, 3.3, -4.6), 0.42, 0.4)
    town_node = b.node("keeptown", soft=0)  # the little town: its lit windows have to stay readable
    with p.placed(Matrix.Diagonal((WIDE, WIDE, 1, 1))):
        lantern(p)
        with town_node.placed(Matrix.Diagonal((WIDE, WIDE, 1, 1))):
            town(town_node)

    # ======== what spins ========
    f = b.node("fan", soft=0)
    zring(f, "Secondary", -3.95, -3.4, 1.35, 3.6, 0.14)  # the upper swash plate
    zring(f, "Hardware", -3.4, -1.3, 1.3, 2.1, 0.12, 32)
    zring(f, "Primary", -3.0, -1.35, 2.0, 4.0, 0.3, 40)  # the head
    zring(f, "Secondary", -1.5, -1.15, 2.6, 3.7, 0.1, 40)
    for i in range(12):
        f.bolt(frame(P3(TAU * i / 12, 3.2, -1.2), X, Y), 0, 0, 0, 0.3)
    flat = b.node("keepwing", soft=0)  # the wings themselves, whole on every mech
    for i, make in enumerate((forewing, hindwing, forewing, hindwing)):
        a = math.pi / 2 * i
        turn = Matrix.Rotation(a, 4, "Z")
        with f.placed(turn), flat.placed(turn):
            grip(f)
            make(f, flat)
        low, high = turn @ Vector((3.1, 1.9, -3.6)), turn @ Vector((7.0, 2.7, ZB - 0.1))
        spun(f, "Detail", low, high, [(0, 0.28), (1, 0.28)], 10)
        for v in (low, high):
            lug(f, v - Vector((0, 0, 0.4)), v + Vector((0, 0, 0.4)), 0.42)
        f.piston(turn @ Vector((2.9, -2.4, ZB - 0.2)), turn @ Vector((7.9, -2.0, ZB - 0.2)), 0.42, 0.45)
    balance(b, "keepwing")
    b.spots["wings"] = [[30, 5], [22.8, -8.8], [23.4, -1], [14.5, -9.4]]
    b.shine = dict(Primary=(0.7, 0.4), Secondary=(0.6, 0.55), Accent=(0.5, 0.6), Detail=(0.5, 0.55), Hardware=(0.6, 0.45))
    return b
