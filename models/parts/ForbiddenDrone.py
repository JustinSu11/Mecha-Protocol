"""Forbidden drone, "Familiar". (Nightmare set): a lantern with a cat of black smoke asleep in it, hung in a great black crescent moon. y forward, floats upright"""

from kit.specials import *  # noqa: F403

GRADE = "Forbidden"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.95, -4.05)
PAINTS = dict(Primary="#1b1f2b", Secondary="#040506", Accent="#3c4354", Hardware="#0d0e12", Detail="#cfdbe4")
# The cat's tail sways in the game. The cat keeps a black mesh of its own, so the two dark irons share one.
MESHES = {
    "Secondary.HaloA": [("tail", None)],
    "Primary": [("*", ("Primary", "Hardware"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8cdc6e"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _green(at):
    deep, green, pale = (0.02, 0.2, 0.08), (0.16, 0.74, 0.18), (0.62, 1.0, 0.44)
    if math.hypot(at.x, at.y - 0.2) > 2.55 and math.hypot(at.x, at.y - 0.2) < 3.05 and -2.4 < at.z < 2.25:
        # A pane: brightest low in the middle of the lantern, where the cat lies in front of it, and dim under the roof.
        return [deep, green, pale], 0.86 - 0.22 * abs(at.z + 1.0)
    return [deep, green, pale], 0.82


SHADES = {"Glow": lit(GLOW, _green)}


def build():

    b = Remake("ForbiddenDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    _nd = b.node

    def _flat(*a, **k):
        q_ = _nd(*a, **k)
        q_.bevel = 0
        return q_

    b.node = _flat
    V_ = Vector
    rr = random.Random(12)
    C0 = V_((0, 0.2, 0))
    TURN = Matrix.Rotation(math.radians(20), 4, "Z")

    def M(x, y, z):
        return TURN @ V_((x, y, z))  # the moon stands a little turned, so it shows from the front too

    def chain(q, a, c, r=0.2, ch="Detail", sag=0.0):
        a, c = V_(a), V_(c)
        n = max(2, int((c - a).length / (r * 1.45)))
        d = (c - a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        for i in range(n):
            at = a.lerp(c, (i + 0.5) / n) + V_((0, 0, -sag * math.sin(math.pi * (i + 0.5) / n)))
            w = u if i % 2 else v
            q.loop(ch, [at + d * math.cos(t) * r * 1.05 + w * math.sin(t) * r * 0.68 for t in (TAU * k / 9 for k in range(9))], r * 0.24, 4)

    def star(q, ch, c, r, depth=None):
        c = V_(c)
        for i, d in enumerate(((0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0))):
            L = r * (1.0 if i < 4 else 0.5)
            d = V_(d)
            spun(q, ch, c, c + d * (L * (1.25 if i == 1 else 1)), [(0, r * 0.26), (0.25, r * 0.13), (1, 0.004)], 4)
        for sy in (1, -1):
            for sz in (1, -1):
                spun(q, ch, c, c + V_((0, sy, sz)).normalized() * r * 0.48, [(0, r * 0.16), (1, 0.004)], 4)
        q.ball(ch, tuple(c), r * 0.23, 8)

    # ---- the crescent: dark iron, two circles that cross, thick in the back and thin at the horns
    RO, RI, Y1 = 5.75, 4.95, 1.45
    yh = (RO**2 - RI**2 + Y1**2) / (2 * Y1)
    zh = math.sqrt(RO**2 - yh**2)
    a_o = math.atan2(zh, yh)
    a_i = math.atan2(zh, yh - Y1)
    N = 56

    def outer(u):
        a = a_o + (TAU - 2 * a_o) * u
        return (math.cos(a) * RO, math.sin(a) * RO)

    def inner(u):
        a = a_i + (TAU - 2 * a_i) * u
        return (Y1 + math.cos(a) * RI, math.sin(a) * RI)

    def thick(u):
        return 0.14 + 0.74 * math.sin(math.pi * u) ** 0.7

    def mpt(u, f, x):
        o, i = outer(u), inner(u)
        return M(x, C0.y + o[0] + (i[0] - o[0]) * f, o[1] + (i[1] - o[1]) * f)

    rings = []
    for k in range(N + 1):
        u = k / N
        T = thick(u)
        rings.append(
            [
                tuple(mpt(u, f, s * T * g))
                for s, f, g in (
                    (1, 0.02, 0.55),
                    (1, 0.16, 1),
                    (1, 0.5, 0.82),
                    (1, 0.84, 1),
                    (1, 0.98, 0.55),
                    (-1, 0.98, 0.55),
                    (-1, 0.84, 1),
                    (-1, 0.5, 0.82),
                    (-1, 0.16, 1),
                    (-1, 0.02, 0.55),
                )
            ]
        )
    p.loft("Primary", F, rings)
    for s in (1, -1):  # silver edges, and a band of riveted plates between them
        for f, r in ((0.02, 0.15), (0.98, 0.12)):
            pipe(
                p,
                "Detail",
                [mpt(k / N, f, s * thick(k / N) * 0.66) for k in range(N + 1)],
                lambda u, r=r: r * (0.45 + 0.55 * math.sin(math.pi * u) ** 0.5),
                6,
                1,
            )
        for f in (0.17, 0.83):
            pipe(p, "Accent", [mpt(0.03 + 0.94 * k / 40, f, s * (thick(0.03 + 0.94 * k / 40) + 0.02)) for k in range(41)], 0.06, 5, 1)
        for k in range(1, 24):
            u = k / 24
            p.ball("Detail", tuple(mpt(u, 0.09 if k % 2 else 0.91, s * thick(u) * 0.92)), 0.11, 6)
        # craters: a raised rim and a dark floor, big and small
        for u, f, R_ in (
            (0.5, 0.5, 0.62),
            (0.34, 0.38, 0.42),
            (0.4, 0.7, 0.24),
            (0.63, 0.62, 0.48),
            (0.71, 0.36, 0.26),
            (0.23, 0.57, 0.3),
            (0.81, 0.52, 0.27),
            (0.14, 0.5, 0.17),
            (0.89, 0.47, 0.13),
            (0.55, 0.24, 0.18),
            (0.45, 0.24, 0.13),
        ):
            c = mpt(u, f, s * thick(u) * 0.8)
            n = M(s, 0, 0)
            spun(p, "Accent", c, c + n * 0.26, [(0, R_ * 1.25), (0.6, R_ * 1.05), (1, R_ * 0.9), (1, R_ * 0.7), (0.55, R_ * 0.62)], 18)
            spun(p, "Secondary", c, c + n * 0.15, [(0, R_ * 0.68), (0.6, R_ * 0.66), (1, R_ * 0.3)], 14)
    # light in the deepest craters, so that the back of the moon is not plain
    for u, f, r in ((0.5, 0.5, 0.3), (0.34, 0.38, 0.2), (0.63, 0.62, 0.23), (0.23, 0.57, 0.15), (0.81, 0.52, 0.13)):
        for s in (1, -1):
            c = mpt(u, f, s * thick(u) * 0.8)
            spun(p, "Glow", c + M(s, 0, 0) * 0.1, c + M(s, 0, 0) * 0.19, [(0, r), (1, r * 0.5)], 10)
    # horn caps and the back boss
    for u in (0, 1):
        c = mpt(u, 0.5, 0)
        d = (c - mpt(0.035 if u == 0 else 0.965, 0.5, 0)).normalized()
        spun(p, "Detail", c - d * 0.35, c + d * 0.55, [(0, 0.3), (0.3, 0.36), (0.45, 0.2), (0.7, 0.24), (1, 0.02)], 12)
    # moonlight: a thin line of pale green inside the curve
    for s in (1, -1):
        pipe(
            b.main,
            "Glow",
            [mpt(0.06 + 0.88 * k / 40, 1.03, s * thick(0.06 + 0.88 * k / 40) * 0.3) for k in range(41)],
            lambda u: 0.03 + 0.05 * math.sin(math.pi * u),
            5,
            1,
        )
    b.spots["moon"] = [list(mpt(k / 16, 0.5, 0)) for k in range(17)]
    # ---- the octagonal lantern
    R = 3.05
    Z0, Z1 = -2.45, 2.25

    def oc(i, r=R, z=0.0):
        a = TAU * (i + 0.5) / 8
        return C0 + V_((math.cos(a) * r, math.sin(a) * r, z))

    def octa(q, ch, z0, z1, r0, r1, hole=None):
        if hole is None:
            q.loft(ch, F, [[tuple(oc(i, r, z)) for i in range(8)] for z, r in ((z0, r0), (z1, r1))])
        else:
            q.loft(
                ch, F, [[tuple(oc(i, r, z)) for i in range(8)] for z, r in ((z0, hole), (z0, r0), (z1, r1), (z1, hole), (z0, hole))], False
            )

    def rail(z, r, th, ch):
        pipe(p, ch, [oc(i, r, z) for i in range(9)], th, 6, 1)

    octa(p, "Hardware", Z0 - 0.3, Z0, R + 0.25, R + 0.12)
    rail(Z0, R + 0.16, 0.09, "Detail")
    octa(p, "Primary", Z0 - 0.75, Z0 - 0.3, R - 0.55, R + 0.25)
    octa(p, "Hardware", Z0 - 1.05, Z0 - 0.75, 1.1, R - 0.55)
    rail(Z0 - 0.75, R - 0.52, 0.07, "Detail")
    octa(p, "Hardware", Z1, Z1 + 0.32, R + 0.12, R + 0.3, R - 0.4)
    rail(Z1 + 0.32, R + 0.3, 0.09, "Detail")
    rail(Z1, R + 0.12, 0.07, "Detail")
    for i in range(8):
        pipe(p, "Hardware", [oc(i, R, Z0), oc(i, R, Z1)], 0.15, 6, 1)
        for z in (Z0 + 0.12, Z1 - 0.12):
            p.ball("Detail", tuple(oc(i, R + 0.06, z)), 0.2, 8)
        spun(p, "Detail", oc(i, R + 0.12, Z1 + 0.3), oc(i, R + 0.2, Z1 + 1.0), [(0, 0.14), (0.3, 0.09), (0.55, 0.15), (1, 0.01)], 8)
        # a pointed arch at the head of every pane
        a, c = oc(i, R, Z1), oc(i + 1, R, Z1)
        m = (a + c) / 2
        pipe(p, "Accent", [a + V_((0, 0, -1.0)), a.lerp(c, 0.2) + V_((0, 0, -0.42)), m + V_((0, 0, -0.14))], 0.07, 5, 4)
        pipe(p, "Accent", [c + V_((0, 0, -1.0)), c.lerp(a, 0.2) + V_((0, 0, -0.42)), m + V_((0, 0, -0.14))], 0.07, 5, 4)
    # the roof: eight curved leaves of black iron with silver ribs, a little crown and the ring it hangs by
    octa(p, "Primary", Z1 + 0.3, Z1 + 0.75, R - 0.1, R - 0.75)
    octa(p, "Hardware", Z1 + 0.72, Z1 + 1.35, R - 0.9, 1.05)
    octa(p, "Primary", Z1 + 1.33, Z1 + 1.6, 1.25, 1.1)
    for i in range(8):
        pipe(
            p,
            "Detail",
            [
                oc(i, R - 0.06, Z1 + 0.34),
                oc(i, R - 0.72, Z1 + 0.78),
                oc(i, R - 0.9, Z1 + 0.76),
                oc(i, 1.08, Z1 + 1.36),
                oc(i, 0.6, Z1 + 1.66),
            ],
            0.075,
            5,
            1,
        )
    spun(p, "Detail", C0 + V_((0, 0, Z1 + 1.55)), C0 + V_((0, 0, Z1 + 2.15)), [(0, 0.7), (0.3, 0.34), (0.6, 0.46), (1, 0.18)], 12)
    p.loop("Detail", [C0 + V_((math.cos(t) * 0.36, 0, Z1 + 2.35 + math.sin(t) * 0.36)) for t in (TAU * k / 16 for k in range(16))], 0.09, 6)
    top = mpt(0.0, 0, 0)
    hang = M(0, C0.y - 0.1, math.sqrt(RI**2 - (C0.y - 0.1 - C0.y - Y1) ** 2) if False else 4.95)
    chain(p, C0 + V_((0, 0, Z1 + 2.7)), hang, 0.22)
    for s in (1, -1):
        chain(p, oc(1 if s > 0 else 2, R - 0.3, Z1 + 0.65), hang + V_((0, 0, 0.1)), 0.15, "Accent")
    spun(p, "Detail", hang + V_((0, 0, -0.25)), hang + V_((0, 0, 0.3)), [(0, 0.2), (0.4, 0.42), (1, 0.5)], 10)
    # ---- the floor inside: a cushion of dark iron with a ring of pale light under it
    octa(p, "Accent", Z0, Z0 + 0.14, R - 0.3, R - 0.4)
    pipe(p, "Glow", [oc(i, R - 0.5, Z0 + 0.18) for i in range(9)], 0.08, 6, 1)
    # ---- the little door on the front right pane, standing open
    a, c = oc(0, R, 0), oc(1, R, 0)
    t = (c - a).normalized()
    n = ((a + c) / 2 - C0).normalized()
    h0, h1 = Z0 + 0.08, Z0 + 1.55
    door_at = (a + c) / 2
    for z in (h1,):
        pipe(p, "Detail", [a + V_((0, 0, z)), c + V_((0, 0, z))], 0.08, 6, 1)
    hinge = c + V_((0, 0, 0))
    d_ = (-t * 0.2 + n * 1.0).normalized()
    W = (c - a).length - 0.3
    for pts in ([(0, h0), (0, h1 - 0.1), (W * 0.5, h1 + 0.25), (W, h1 - 0.1), (W, h0), (0, h0)],):
        pipe(p, "Detail", [hinge + d_ * x + V_((0, 0, z)) for x, z in pts], 0.09, 6, 1)
    for x in (W * 0.33, W * 0.66):
        pipe(p, "Hardware", [hinge + d_ * x + V_((0, 0, h0)), hinge + d_ * x + V_((0, 0, h1 + 0.1))], 0.05, 5, 1)
    for z in (h0 + 0.3, h1 - 0.35):
        spun(p, "Detail", hinge + V_((0, 0, z - 0.14)), hinge + V_((0, 0, z + 0.14)), [(0, 0.14), (0.5, 0.17), (1, 0.14)], 8)
    p.ball("Detail", tuple(hinge + d_ * (W - 0.18) + V_((0, 0, h0 + 0.75))), 0.14, 8)
    # ---- the cat of black smoke, asleep, curled: one smooth body, a head on its paws, two ears
    FZ = Z0 + 0.12
    cat = b.node("cat", (0, 0.2, FZ), None, 0)

    def K(x, y, z):
        return V_((x, y - 0.2, z))  # in the cat's own space: y as in the part, z from the floor

    def blob(q, ch, c, rx, ry, rz, m=14, n=20, flat=None):
        c = V_(c)
        rings = []
        for j in range(1, m):
            a = -math.pi / 2 + math.pi * j / m
            pts = []
            for i in range(n):
                t = TAU * i / n
                v = c + V_((math.cos(a) * math.cos(t) * rx, math.cos(a) * math.sin(t) * ry, math.sin(a) * rz))
                if flat is not None:
                    v.z = max(v.z, flat)
                pts.append(tuple(v))
            rings.append(pts)
        q.loft(ch, F, rings)

    # body: a long mound that rises to the back and the haunch
    prof = [
        (-2.3, 0.25, 0.3),
        (-2.1, 0.8, 0.95),
        (-1.6, 1.18, 1.62),
        (-1.0, 1.3, 1.95),
        (-0.3, 1.25, 1.9),
        (0.35, 1.08, 1.55),
        (0.9, 0.85, 1.2),
        (1.35, 0.55, 0.8),
        (1.6, 0.2, 0.3),
    ]
    P_ = _curve([V_(v) for v in prof], 3) if False else None
    from kit.kit import _curve

    rings = []
    for v in _curve([V_(v) for v in prof], 4):
        y, w, h = -2.3 + (v.x + 2.3) * 0.76, v.y, v.z
        rings.append(
            [
                tuple(K(-0.15 + math.cos(t) * w, y, max(0, h * 0.5 + math.sin(t) * h * 0.5 * (1.0))))
                for t in (TAU * i / 24 for i in range(24))
            ]
        )
    cat.loft("Secondary", F, rings)
    blob(cat, "Secondary", K(0.6, -1.4, 0.72), 0.72, 0.9, 0.82, flat=0)  # the haunch
    HD = K(0.6, 0.42, 1.14)
    blob(cat, "Secondary", HD, 0.88, 0.98, 0.84, 16, 24)  # the head
    blob(cat, "Secondary", HD + V_((0.62, 0, -0.3)), 0.4, 0.46, 0.3)  # muzzle
    blob(cat, "Secondary", HD + V_((0.96, 0, -0.24)), 0.1, 0.14, 0.08, 6, 8)  # nose
    for s in (1, -1):
        base = HD + V_((-0.05, s * 0.55, 0.55))
        tipv = base + V_((0.06, s * 0.34, 0.98))
        rings = []
        for j in range(7):
            u = j / 6
            c = base.lerp(tipv, u) + V_((0, s * 0.06 * math.sin(u * math.pi), 0))
            w = 0.46 * (1 - u) ** 0.85 + 0.02
            th = 0.24 * (1 - u) + 0.015
            rings.append([tuple(c + V_((math.cos(t) * th, math.sin(t) * w, 0))) for t in (TAU * i / 12 for i in range(12))])
        cat.loft("Secondary", F, rings)
        blob(cat, "Secondary", K(1.0, 0.86 + s * 0.36, 0.2), 0.5, 0.3, 0.2, 8, 12, 0)  # paws
        for k in range(3):
            pipe(
                cat,
                "Detail",
                [
                    HD + V_((0.9, s * 0.3, -0.3 - k * 0.1)),
                    HD + V_((1.02, s * 0.75, -0.28 - k * 0.17)),
                    HD + V_((0.85, s * 1.2, -0.33 - k * 0.28)),
                ],
                lambda u: 0.018 - 0.012 * u,
                3,
                4,
            )
    # the tail: round the front of the body, along the floor, to the door
    pipe(
        cat,
        "Secondary",
        [
            K(-0.3, -2.15, 0.5),
            K(0.7, -2.05, 0.3),
            K(1.45, -1.2, 0.27),
            K(1.6, -0.1, 0.26),
            K(1.75, 0.9, 0.26),
            K(1.82, 1.7, 0.28),
            K(door_at.x, door_at.y, 0.32),
        ],
        lambda u: 0.36 - 0.08 * u,
        10,
        5,
    )
    door = door_at + V_((0, 0, FZ + 0.32))
    tl = b.node("tail", tuple(door), None, 0)
    b.spots["door"] = list(door)
    path = [
        V_((-0.06, -0.06, 0)),
        n * 0.65 + V_((0, 0, -0.05)),
        n * 1.15 + V_((0, 0, -0.4)),
        n * 1.25 + V_((0, 0, -0.95)),
        n * 1.1 + t * 0.15 + V_((0, 0, -1.4)),
        n * 1.3 + t * 0.5 + V_((0, 0, -1.6)),
        n * 1.65 + t * 0.7 + V_((0, 0, -1.4)),
    ]
    P2 = pipe(tl, "Secondary", path, lambda u: 0.27 + 0.09 * math.sin(u * 3.14) - 0.25 * u**2, 10, 6)
    b.spots["tail"] = [list(door + q_) for q_ in P2]
    # eyes: two almonds that open now and then
    ec = HD + V_((0.855, 0, 0.1))
    eyes = b.node("eyes", tuple(ec + V_((0, 0.2, FZ))), None, 0)
    for s in (1, -1):
        o = V_((0, s * 0.36, 0))
        f = face(tuple(o), Y, Z, X)
        eyes.slab("Glow", f, [(-0.29, 0), (-0.14, -0.16), (0.11, -0.17), (0.3, 0.03), (0.11, 0.18), (-0.14, 0.16)], 0.07, 0.02)
        eyes.slab("Secondary", face(tuple(o + V_((0.07, 0, 0))), Y, Z, X), [(-0.045, 0), (0, -0.12), (0.045, 0), (0, 0.12)], 0.03, 0.008)
    b.spots["cat"] = [0, 0.2, FZ + 1.0]
    b.spots["head"] = list(HD + V_((0, 0.2, FZ)))
    b.spots["eyes"] = list(ec + V_((0, 0.2, FZ)))
    # smoky panes: faint solid glass, one for every side but the door's
    gl = b.node("glass", (0, 0, 0), None, 0)
    # Only the panes on the mech's side and behind are lit, and the front is open, so that the cat stands dark against them.
    # Each pane has rows, so that its light can change from the floor to the roof.
    for i in (2, 3, 4, 5):
        z_lo = h1 if i == 0 else Z0 + 0.1
        rows = [z_lo + (Z1 - 0.05 - z_lo) * j / 5 for j in range(6)]
        for z0, z1 in zip(rows, rows[1:]):
            gl.loft(
                "Glow",
                F,
                [
                    [tuple(oc(i, r, z0)), tuple(oc(i + 1, r, z0)), tuple(oc(i + 1, r, z1)), tuple(oc(i, r, z1))]
                    for r in (R - 0.06, R - 0.11)
                ],
            )
    # ---- the foot: a slim silver gun that points forward
    G = -4.05

    def ys(q, ch, y0, y1, prof, n=14):
        spun(q, ch, (0, y0, G), (0, y1, G), prof, n)

    spun(p, "Hardware", C0 + V_((0, 0, Z0 - 1.0)), C0 + V_((0, 0, G + 0.2)), [(0, 0.9), (0.4, 0.5), (0.7, 0.55), (1, 0.8)], 10)
    ys(p, "Detail", -3.1, -2.3, [(0, 0.05), (0.3, 0.3), (0.6, 0.24), (1, 0.48)])
    ys(p, "Primary", -2.35, 1.75, [(0, 0.46), (0.06, 0.6), (0.94, 0.6), (1, 0.46)], 8)
    for y in (-2.2, -0.35, 1.5):
        spun(p, "Detail", (0, y, G), (0, y + 0.22, G), ring(0.45, 0.7, 0.22, 0.05), 16)
    for s in (1, -1):
        p.slab("Hardware", face((s * 0.56, -1.1, G), Y, Z, (s, 0, 0)), box(-0.55, -0.2, 0.55, 0.2, 0.1), 0.1, 0.03)
        p.slab("Hardware", face((s * 0.56, 0.6, G), Y, Z, (s, 0, 0)), box(-0.55, -0.2, 0.55, 0.2, 0.1), 0.1, 0.03)
    pipe(p, "Glow", [(0, -1.9, G - 0.62), (0, 1.3, G - 0.62)], 0.06, 5, 1)
    ys(p, "Detail", 1.7, 5.2, [(0, 0.42), (0.06, 0.27), (0.9, 0.2), (1, 0.28)])
    for i in range(6):
        y = 2.1 + i * 0.34
        spun(p, "Hardware", (0, y, G), (0, y + 0.16, G), ring(0.19, 0.42 - i * 0.016, 0.16, 0.03), 14)
    ys(p, "Primary", 4.45, 5.0, [(0, 0.24), (0.2, 0.38), (0.8, 0.36), (1, 0.26)], 8)
    ys(p, "Detail", 5.15, 5.95, [(0, 0.24), (0.3, 0.36), (0.55, 0.22), (0.8, 0.3), (1, 0.17)])
    # the sickle sight and a crescent guard under the barrel
    pipe(p, "Detail", [(0, 3.9, G + 0.25), (0, 4.0, G + 0.75), (0, 4.45, G + 0.85)], lambda u: 0.09 - 0.07 * u, 6, 4)
    b.spots["muzzle"] = [0, 6.0, G]
    # ---- chains with star weights from the moon, and small stars that hang around it
    b.spots["stars"] = []
    for k, (u, L) in enumerate(((0.36, 1.5), (0.5, 0.9), (0.64, 1.7))):
        s0 = mpt(u, 0.02, 0)
        out = s0 - M(0, C0.y, 0)
        out.x = 0
        hangp = s0 + V_((0, -0.1, -L * 0.6)) if u > 0.45 else s0 + V_((0, -0.55, -L * 0.7))
        hangp.z = max(hangp.z, -5.0)
        chain(p, s0, hangp, 0.15, "Accent")
        star(p, "Detail", hangp + V_((0, 0, -0.38)), 0.55)
        b.spots["stars"].append(list(hangp + V_((0, 0, -0.38))))
        p.ball("Glow", tuple(hangp + V_((0, 0, -0.38))), 0.15, 6)
    sn = b.node("stars", (0, 0, 0), None, 0)
    for x, y, z, r in (
        (2.6, 4.6, 2.6, 0.55),
        (-2.9, 3.9, 3.0, 0.42),
        (3.9, -2.6, 3.9, 0.36),
        (-3.8, -3.2, 2.1, 0.5),
        (4.6, 1.4, -1.0, 0.3),
        (-4.7, 0.6, 0.4, 0.34),
        (2.4, -4.4, -3.7, 0.42),
        (-2.2, -4.0, -4.3, 0.3),
        (1.9, 3.9, 4.8, 0.3),
        (4.2, 3.6, -3.0, 0.4),
        (-4.0, 3.2, -2.4, 0.46),
    ):
        star(sn, "Detail", (x, y, z), r)
        sn.ball("Glow", (x, y, z), r * 0.3, 6)
        b.spots["stars"].append([x, y, z])
        pipe(sn, "Accent", [(x, y, z + r * 0.9), (x, y, z + r * 2.4)], 0.018, 3, 1)
    b.shine = dict(Primary=(0.85, 0.34), Secondary=(0.0, 0.95), Accent=(0.85, 0.3), Detail=(0.96, 0.2), Hardware=(0.8, 0.38))
    return b
