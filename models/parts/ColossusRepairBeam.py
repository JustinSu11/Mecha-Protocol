"""Colossus repairbeam, "Heart of the Mountain". A boulder cut open around a dripstone cave. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Colossus"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(
    Primary="#2d333c", Secondary="#85826a", Accent="#b57c34", Hardware="#17181c", Detail="#4c525a", Copper="#76563f", Ivory="#b9b69b"
)
MESHES = meshes()
# The drop and the pool are solid: deep teal with slow currents, a bright kernel, rings where the drop lands.
GLOW = "#8c9999"
TEAL = ((0, 0.14, 0.11), (0, 0.45, 0.36), (0.04, 0.82, 0.68), (0.55, 1, 0.92))


def cave(at):
    p = Vector(at)
    x, y, z = at
    d = math.dist(at, (0.95, -0.15, 0.28))
    if d < 1.35 and z > -0.9:  # the drop
        r = max(d, 0.01)
        kernel = max(0, (x - 0.95) / r) ** 3
        vein = max(0, 1 - abs(noise.noise(p * 2.2 + noise.noise_vector(p * 1.5))) * 5)
        return (TEAL, 0.3 + 0.55 * kernel + 0.35 * vein + 0.3 * (1 - abs(x - 0.95) / r) ** 2)
    far = math.hypot(x - 0.9, y + 0.15)
    if z < -1.65 and far < 1.85:  # the pool
        ripple = max(0, math.cos(far * 9)) ** 6
        return (TEAL, 0.22 + 0.5 * ripple + 0.3 * max(0, 1 - far) + 0.2 * noise.noise(p * 2.6))
    if y > 6.7:  # the crystal
        return (TEAL, 0.62 + 0.5 * noise.noise(p * 1.9) + 0.25 * abs(z) - 0.1)
    return (TEAL, 0.62 + 0.45 * math.sin(y * 2.1 + z * 3))


SHADES = {"Glow": lit(GLOW, cave)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from kit.kit import _curve

    b = Remake("ColossusRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    st = b.node("stone", (0, 0, 0), None, 0)
    V_ = Vector
    rr = random.Random(8)
    CAVE0, CAVE1 = -3.5, 2.7

    def smooth(e0, e1, x):
        t = min(1, max(0, (x - e0) / (e1 - e0)))
        return t * t * (3 - 2 * t)

    # the boulder's size at each place along the part: half width, half height
    KEY = [
        (-7.4, 1.6, 1.9),
        (-6.3, 2.8, 3.25),
        (-4.7, 3.55, 3.85),
        (-3.0, 2.8, 3.15),
        (-0.8, 2.95, 3.5),
        (1.6, 2.7, 3.15),
        (3.0, 3.25, 3.4),
        (4.2, 2.3, 2.3),
        (5.5, 1.15, 1.2),
    ]

    def size(y):
        for (a, w0, h0), (c, w1, h1) in zip(KEY, KEY[1:]):
            if y <= c:
                t = max(0, (y - a) / (c - a))
                return w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
        return KEY[-1][1], KEY[-1][2]

    def hig(y, z):  # how high the stone stands here, above or below
        h = (
            size(y)[1]
            + (
                0.42 * math.sin(y * 1.25 + 0.6) + 0.2 * math.sin(y * 3.1)
                if z > 0
                else 0.4 * math.sin(y * 1.05 + 2.9) + 0.22 * math.sin(y * 2.7 + 1)
            )
            - 0.08
        )
        if CAVE0 < y < CAVE1:
            h = max(h, 3.15)
        return min(3.9, h)

    def cave_x(z, y):  # how far the rock still reaches out inside the cave: a ragged lip at the roof and floor, deep in the middle
        az = abs(z)
        d = -2.3 + 3.0 * smooth(2.2, 3.0, az)
        return d + 0.35 * math.sin(y * 2.3 + z * 3.1) + 0.2 * math.sin(y * 5.1 - z)

    def layer(q, ch, z0, z1, grow, seed):
        """One bed of stone, flat on top, its edge broken differently on every bed."""
        d = random.Random(seed)
        zm = (z0 + z1) / 2
        ys_ = [y for y in [-7.4 + i * 0.43 for i in range(31)] if hig(y, zm) > abs(zm) + 0.02]
        if len(ys_) < 3:
            return
        wob = [(d.uniform(-0.42, 0.16), d.uniform(-0.42, 0.16)) for _ in ys_]
        grow += d.uniform(-0.28, 0.12)

        def ring_(s, z):
            right, left = [], []
            for y, (a, c) in zip(ys_, wob):
                w = size(y)[0]
                h = hig(y, zm)
                f = max(0, 1 - (abs(zm) / h) ** 2.6) ** 0.5
                xhi = 0.15 + w * f + grow + a - s
                xlo = -w * f * 0.96 - grow - c + s
                xlo = max(xlo, -3.55)
                inc = smooth(CAVE0 - 0.5, CAVE0 + 0.3, y) * (1 - smooth(CAVE1 - 0.3, CAVE1 + 0.5, y))
                if inc > 0:
                    xhi = xhi * (1 - inc) + min(xhi, cave_x(zm, y) - s) * inc
                xhi = max(xhi, xlo + 0.25)
                xhi = min(xhi, 3.9)
                tilt = 0.2 * math.sin(y * 0.55 + 1.0) + 0.09 * math.sin(y * 1.9)  # the beds run bent through the whole stone
                tilt *= max(0, 1 - (abs(zm) / 3.8) ** 4)
                right.append((xhi, y, z + tilt))
                left.append((xlo, y, z + tilt))
            right[0] = (right[0][0], right[0][1] + s, right[0][2])
            right[-1] = (right[-1][0], right[-1][1] - s, right[-1][2])
            left[0] = (left[0][0], left[0][1] + s, left[0][2])
            left[-1] = (left[-1][0], left[-1][1] - s, left[-1][2])
            return right + left[::-1]

        q.loft(ch, F, [ring_(0.14, z0), ring_(0, z0 + 0.1), ring_(0, z1 - 0.1), ring_(0.14, z1)])

    z = -3.8
    k = 0
    BEDS = (0.9, 0.55, 0.14, 0.7, 0.85, 0.42, 0.16, 0.95, 0.6, 0.7, 0.14, 0.8, 0.5)
    while z < 3.75:
        t = BEDS[k % len(BEDS)]
        pale = t < 0.2
        t = min(t, 3.82 - z)
        if t > 0.12:
            layer(
                st,
                "Secondary" if pale else ("Detail" if t < 0.6 else "Primary"),
                z,
                z + t + 0.015,
                0.09 if pale else (-0.06 if k % 4 == 0 else 0),
                100 + k,
            )
        z += t
        k += 1
    # broken stones that grew onto the outside: they break up the beds
    for i in range(46):
        y = -6.6 + 12.2 * ((i * 0.618) % 1)
        a = (i * 2.4) % TAU
        w = size(y)[0]
        h = hig(y, math.sin(a))
        c = V_((math.cos(a) * w * 0.86 + 0.1, y, math.sin(a) * h * 0.85))
        if (CAVE0 - 0.6 < y < CAVE1 + 0.6 and c.x > -1.6) or (c.x < -2.6):
            continue
        k = rr.uniform(0.45, 0.95)
        c.x = min(c.x, 3.2)
        c.z = max(-3.2, min(3.2, c.z))
        rock(
            st,
            F,
            tuple(c),
            (k * rr.uniform(0.7, 1.0), k * rr.uniform(0.9, 1.5), k * 0.7),
            300 + i,
            "Primary" if rr.random() < 0.7 else "Detail",
            2,
        )

    # ---- dripstone: ringed, pointed, a little bent
    def drip(q, ch, base, tip, r, seed, n=18, sides=12):
        d = random.Random(seed)
        a, c = V_(base), V_(tip)
        L = (c - a).length
        pts = []
        radii = []
        bend = V_((d.uniform(-0.12, 0.12), d.uniform(-0.12, 0.12), 0))
        for i in range(n + 1):
            u = i / n
            pts.append(a.lerp(c, u) + bend * math.sin(u * math.pi))
            radii.append(
                max(0.035, r * ((1 - u) ** 0.85 * 0.9 + 0.1 * (1 - u**6)) * (1 + 0.16 * math.sin(u * 17 + seed)) * (1.25 if i == 0 else 1))
            )
        rings = []
        ax = (c - a).normalized()
        e1 = ax.orthogonal().normalized()
        e2 = ax.cross(e1)
        for i, (m, rad) in enumerate(zip(pts, radii)):
            rings.append(
                [
                    tuple(
                        m
                        + (e1 * math.cos(TAU * j / sides) + e2 * math.sin(TAU * j / sides))
                        * rad
                        * (1 + 0.14 * math.sin(3 * TAU * j / sides + seed))
                    )
                    for j in range(sides)
                ]
            )
        q.loft(ch, F, rings)

    # the teeth: pairs that almost touch, above and below
    PAIRS = [
        (-2.85, 0.1, 0.12, 0.72),
        (-1.75, 0.85, 0.16, 0.6),
        (1.3, 0.75, 0.18, 0.62),
        (2.3, 0.0, 0.1, 0.7),
        (-2.3, 1.45, 0.55, 0.42),
        (1.85, 1.35, 0.7, 0.4),
        (-0.95, -0.35, 1.1, 0.46),
        (0.6, -0.55, 1.3, 0.5),
    ]
    for i, (y, x, gap, r) in enumerate(PAIRS):
        mid = rr.uniform(-0.25, 0.25)
        for s_ in (1, -1):
            top = 2.95
            end = mid * 1 + s_ * gap / 2 + (s_ * rr.uniform(0, 0.3) if gap > 0.4 else 0)
            drip(st, "Secondary", (x - 0.2, y, s_ * top), (x, y + rr.uniform(-0.15, 0.15), end), r, i * 7 + s_)
            st.boulder("Primary", (x - 0.35, y, s_ * 3.0), (r * 1.3, r * 1.2, 0.45))
    for i in range(34):  # small straws along both lips
        y = rr.uniform(CAVE0 + 0.2, CAVE1 - 0.2)
        x = rr.uniform(-1.4, 0.55)
        s_ = 1 if i % 2 else -1
        drip(
            st,
            "Ivory" if i % 3 == 0 else "Secondary",
            (x, y, s_ * 2.75),
            (x, y, s_ * (2.75 - rr.uniform(0.35, 1.1))),
            rr.uniform(0.09, 0.2),
            i,
            6,
            8,
        )
    # the mother tooth: from the roof to just above the heart
    drip(st, "Secondary", (-0.1, -0.15, 3.1), (0.95, -0.15, 1.35), 1.0, 3, 20, 16)
    st.boulder("Primary", (-0.4, -0.15, 3.1), (1.3, 1.4, 0.55))
    for dy, dx, l in ((-0.55, -0.25, 1.6), (0.5, -0.3, 1.45), (0.1, -0.6, 1.25)):
        drip(st, "Ivory", (dx + 0.3, -0.15 + dy, 2.7), (dx + 0.55, -0.15 + dy * 1.15, l), 0.28, int(l * 10), 10, 10)
    b.spots["heart"] = [0.95, -0.15, 0.28]
    b.spots["drip"] = [0.95, -0.15, 1.35]
    # the heart itself: a great drop that gathers under the mother tooth
    hd = b.node("heart", (0.95, -0.15, 0.28), None, 0)
    spun(
        hd,
        "Glow",
        (0, 0, -0.95),
        (0, 0, 1.2),
        [(0, 0.03), (0.03, 0.35), (0.1, 0.66), (0.2, 0.87), (0.33, 0.96), (0.46, 0.93), (0.6, 0.76), (0.74, 0.5), (0.86, 0.3), (1, 0.12)],
        32,
    )

    # ---- the pool: a stepped rimstone basin on the floor
    def rim(cx, cy, z, rx, ry, r, ch, seed, n=36):
        d = random.Random(seed)
        pts = []
        for i in range(n):
            a = TAU * i / n
            k = 1 + 0.09 * math.sin(a * 5 + seed) + 0.06 * math.sin(a * 9)
            pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k, z + 0.08 * math.sin(a * 7 + seed)))
        p.loop(ch, pts, r, 8)

    CX_, CY_ = 0.9, -0.15
    rim(CX_, CY_, -1.75, 1.75, 2.0, 0.24, "Secondary", 1)
    rim(CX_ - 0.12, CY_, -2.1, 2.05, 2.35, 0.26, "Ivory", 2)
    rim(CX_ - 0.3, CY_, -2.45, 2.25, 2.7, 0.3, "Secondary", 3)
    spun(p, "Primary", (CX_ - 0.35, CY_, -3.1), (CX_ - 0.35, CY_, -2.0), [(0, 1.4), (0.6, 1.75), (1, 1.65)], 20)
    pool = b.node("pool", (CX_, CY_, -1.82), None, 0)
    pool.loft(
        "Glow",
        F,
        [
            [(math.cos(TAU * i / 44) * 1.72 * k / 14, math.sin(TAU * i / 44) * 1.72 * k / 14, 0.004 * (14 - k)) for i in range(44)]
            for k in range(14, 0, -1)
        ],
    )
    b.spots["pool"] = [CX_, CY_, -1.76]
    for i in range(22):  # drapery hanging from the rim, down the outside
        a = -1.5 + 3.0 * i / 21
        x = CX_ - 0.3 + math.cos(a) * 2.25
        y = CY_ + math.sin(a) * 2.7
        drip(
            st,
            "Secondary" if i % 2 else "Detail",
            (x, y, -2.4),
            (x - 0.25, y, -2.4 - rr.uniform(0.6, 1.5)),
            rr.uniform(0.18, 0.3),
            i + 40,
            7,
            8,
        )

    # ---- iron bands and bolts, half swallowed by flowstone
    def hoop_xz(y, grow, wide, th, ch):
        w, h = size(y)
        pts = []
        for i in range(40):
            a = TAU * i / 40
            c, s = math.cos(a), math.sin(a)
            pts.append(V_((0.1 + math.copysign(abs(c) ** 0.7, c) * (w + grow), y, math.copysign(abs(s) ** 0.7, s) * min(h + grow, 3.68))))
        for i in range(40):
            if i in (6, 7, 17, 18, 19, 27, 28, 36) or (y > 0 and i in (0, 1, 2, 3, 8, 9, 10, 11, 29, 30, 37, 38, 39)):
                continue
            a, c = pts[i], pts[(i + 1) % 40]
            t = (c - a).normalized()
            n = V_((t.z, 0, -t.x))
            if n.dot((a + c) / 2 - V_((0, y, 0))) < 0:
                n = -n
            f = face((a + c) / 2 - n * th / 2, (0, 1, 0), t, n)
            q_ = box(-wide / 2, -(c - a).length / 2 - 0.05, wide / 2, (c - a).length / 2 + 0.05)
            p.slab(ch, f, q_, th, 0.05)
            if i % 3 == 0:
                p.bolt(face((a + c) / 2 + n * th / 2, (0, 1, 0), t, n), 0, 0, 0, 0.19, "Accent")
        return pts

    BANDS = [hoop_xz(-4.85, 0.05, 0.85, 0.3, "Hardware"), hoop_xz(3.05, 0.06, 0.8, 0.3, "Hardware")]

    def flow(path, r0, r1, ch, seed, sides=12):
        """A tongue of flowstone: smooth, lumpy, thinning to a rounded end."""
        P_ = _curve([V_(v) for v in path], 8)
        n = len(P_) - 1
        pipe(
            st,
            ch,
            P_,
            lambda u: (
                (r0 + (r1 - r0) * u)
                * (1 + 0.2 * math.sin(u * 13 + seed) + 0.1 * math.sin(u * 29))
                * (1 if u < 0.92 else max(0.25, (1 - u) / 0.08))
            ),
            sides,
            1,
        )

    for k, (y, pts) in enumerate(zip((-4.85, 3.05), BANDS)):
        for j in (6, 18, 28, 36):
            a = pts[j]
            n = V_((a.x, 0, a.z)).normalized()
            down = 1 if a.z > 0 else -1
            for m in range(3):
                dy = (m - 1) * 0.34 + rr.uniform(-0.1, 0.1)
                side = rr.choice((-1, 1))
                u = pts[(j + (m - 1) * 2) % 40]
                o = n * 0.05
                flow(
                    [
                        u + V_((0, side * 1.0, 0)) - n * 0.2,
                        u + V_((0, side * 0.4 + dy * 0.3, 0)) + o * 3,
                        u + V_((0, dy * 0.4, -down * 0.2)) + o * 2.5,
                        u + V_((0, -side * 0.15, -down * 0.75)) - o,
                    ],
                    0.36 - 0.07 * abs(m - 1),
                    0.1,
                    "Secondary" if m == 1 else "Detail",
                    j * 3 + m,
                    9,
                )
    # flowstone that pours over the front shoulder and the lips of the cave
    for i in range(11):
        a = TAU * i / 11 + 0.2
        w, h = size(3.4)
        c, s = math.cos(a), math.sin(a)
        flow(
            [
                (0.1 + c * w * 0.3, 5.6, s * h * 0.3),
                (0.1 + c * w * 0.82, 4.3, s * h * 0.82),
                (0.1 + c * w, 3.4 - rr.uniform(0, 1.2), s * h * 0.97),
            ],
            rr.uniform(0.3, 0.46),
            0.13,
            "Secondary" if i % 3 == 0 else ("Primary" if i % 3 == 1 else "Detail"),
            i,
            9,
        )
    for i in range(10):
        s_ = 1 if i % 2 else -1
        y = CAVE0 - 0.2 + (CAVE1 - CAVE0 + 0.4) * ((i // 2) + 0.4 * (i % 2)) / 4.5
        flow(
            [
                (-2.4, y, s_ * 3.65),
                (-0.6, y + rr.uniform(-0.2, 0.2), s_ * 3.6),
                (0.55, y + rr.uniform(-0.2, 0.2), s_ * 3.15),
                (0.45, y, s_ * 2.55),
            ],
            0.36,
            0.2,
            ["Primary", "Detail", "Primary"][i % 3],
            i + 7,
            9,
        )

    # crags: broken peaks that lean back, above and below
    def crag(base, tip, r, seed):
        d = random.Random(seed)
        a, c = V_(base), V_(tip)
        ax = (c - a).normalized()
        e1 = ax.orthogonal().normalized()
        e2 = ax.cross(e1)
        w = [d.uniform(0.7, 1.25) for _ in range(6)]
        st.loft(
            "Primary",
            F,
            [
                [tuple(a.lerp(c, u) + (e1 * math.cos(TAU * j / 6) + e2 * math.sin(TAU * j / 6)) * r * k * w[j]) for j in range(6)]
                for u, k in ((0, 1), (0.45, 0.72), (0.5, 0.56), (1, 0.05))
            ],
        )
        drip(st, "Secondary", tuple(a.lerp(c, 0.72)), tuple(a.lerp(c, 1.02)), r * 0.3, seed, 4, 6)

    for i, (x, y, l, h, r) in enumerate(
        (
            (-0.3, -3.9, 1.7, 3.97, 0.9),
            (1.4, -4.4, 1.4, 3.85, 0.7),
            (-1.5, -5.6, 1.5, 3.7, 0.75),
            (-0.9, -1.3, 1.3, 3.95, 0.65),
            (-1.2, 1.7, 1.2, 3.9, 0.7),
            (1.2, 3.5, 1.2, 3.85, 0.6),
        )
    ):
        for s_ in (1, -1):
            crag((x, y + (0 if s_ > 0 else 0.35), s_ * 2.55), (x + 0.15, y - l + (0 if s_ > 0 else 0.35), s_ * h), r, 500 + i * 2 + s_)
    # the columns at both ends of the cave, where tooth and tooth have met
    for y in (CAVE0 + 0.05, CAVE1 - 0.05):
        for x, r in ((0.9, 0.5), (0.2, 0.42)):
            xx = x if x > 0.5 else x - 0.4
            drip(st, "Secondary", (xx, y, -2.95), (xx + 0.05, y, 0.7), r, int(x * 10) + 5, 14, 12)
            drip(st, "Secondary", (xx, y, 2.95), (xx + 0.05, y, -0.7), r, int(x * 7) + 9, 14, 12)
    # the bearing: a bronze flange set into the back of the rock
    lug(p, (-3.6, -0.6, 0), (-2.5, -0.6, 0), 1.7)

    # ---- the tip: a bronze ring with claws, and teal crystal grown out of the stone
    def yr(ch, y0, y1, r0, r1, c=0.1, n=32):
        spun(p, ch, (0.1, y0, 0), (0.1, y1, 0), ring(r0, r1, y1 - y0, c), n)

    spun(st, "Primary", (0.1, 4.8, 0), (0.1, 6.6, 0), [(0, 1.7), (0.4, 1.15), (1, 0.9)], 9)
    for y, r in ((5.55, 1.15), (5.9, 1.05)):
        spun(p, "Accent", (0.1, y, 0), (0.1, y + 0.2, 0), ring(r - 0.3, r + 0.18, 0.2, 0.05), 24)
    yr("Accent", 6.65, 7.5, 1.25, 2.05, 0.16)
    yr("Hardware", 6.45, 6.75, 0.9, 2.25, 0.08)
    yr("Accent", 7.42, 7.65, 1.45, 1.9, 0.05)
    for i in range(12):
        a = TAU * i / 12
        p.bolt(face((0.1 + math.cos(a) * 1.68, 7.66, math.sin(a) * 1.68), (1, 0, 0), (0, 0, 1), (0, 1, 0)), 0, 0, 0, 0.15)
    for i in range(6):
        a = TAU * i / 6 + 0.5
        e = V_((math.cos(a), 0, math.sin(a)))
        p.horn("Accent", [V_((0.1, 7.2, 0)) + e * 1.9, V_((0.1, 8.4, 0)) + e * 1.8, V_((0.1, 9.1, 0)) + e * 1.05], [0.3, 0.22, 0.05], 8)
    cr = b.node("crystal")

    def shardc(base, tip, r, sides=6):
        a, c = V_(base), V_(tip)
        spun(cr, "Glow", a, c, [(0, r * 0.7), (0.18, r), (0.68, r * 0.82), (1, 0.02)], sides)

    shardc((0.1, 7.0, 0), (0.1, 9.98, 0), 0.72)
    for i in range(6):
        a = TAU * i / 6
        e = V_((math.cos(a), 0, math.sin(a)))
        shardc(V_((0.1, 7.1, 0)) + e * 0.65, V_((0.1, 8.55 + 0.5 * (i % 2), 0)) + e * (1.25 + 0.15 * (i % 2)), 0.36 - 0.06 * (i % 2))
    b.spots["tip"] = [0.1, 9.98, 0]
    # ---- stone pipes behind: hollow columns of different lengths with bronze collars
    PIPES = [
        (0, 0, 0.95, -9.9),
        (1.55, 0.7, 0.62, -9.2),
        (-1.2, 1.5, 0.66, -8.7),
        (0.45, 1.95, 0.5, -8.3),
        (1.6, -0.95, 0.55, -8.6),
        (0.1, -1.95, 0.68, -9.5),
        (-1.55, -1.0, 0.6, -8.9),
        (-1.75, 0.35, 0.5, -9.4),
    ]
    for i, (x, z, r, end) in enumerate(PIPES):
        x += 0.15
        spun(
            p,
            "Primary" if i % 3 else "Detail",
            (x, -6.3, z * 0.9),
            (x, end, z),
            [
                (0, r * 0.9),
                (0.3, r),
                (0.34, r * 1.08),
                (0.4, r * 0.96),
                (0.82, r),
                (0.86, r * 1.14),
                (1, r * 1.12),
                (1, r * 0.66),
                (0.82, r * 0.62),
            ],
            6 if i % 2 else 8,
        )
        spun(p, "Accent", (x, end + 0.75, z), (x, end + 1.05, z), ring(r * 0.9, r * 1.24, 0.3, 0.06), 16)
    spun(p, "Hardware", (0.15, -6.9, 0), (0.15, -7.5, 0), ring(1.9, 2.35, 0.6, 0.12), 28)
    # ---- veins of living teal that run through the beds, on the outer faces
    ve = b.node("vein")

    def vein(pts, r, seed):
        d = random.Random(seed)
        P_ = [V_(pts[0])]
        for a, c in zip(pts, pts[1:]):
            for k in (1, 2, 3):
                u = k / 3
                q_ = V_(a).lerp(V_(c), u)
                P_.append(q_ + V_((0, d.uniform(-0.16, 0.16), d.uniform(-0.16, 0.16))) * (1 if k < 3 else 0))
        pipe(ve, "Glow", P_, lambda u: r * (1 - 0.7 * u), 5, 1)

    def onrock(y, z, out=0.02):
        w, h = size(y)
        f = max(0, 1 - (abs(z) / h) ** 2.6) ** 0.5
        return (0.15 + w * f + out, y, z)

    for k, ys_ in enumerate(((-0.3, -1.6, -2.6), (0.4, 1.3, 2.2), (-0.6, -0.9, -2.0))):  # and into the depth of the cave
        z = (-0.5, 0.6, 1.4)[k]
        vein([(cave_x(z, y) + 0.05, y, z + 0.2 * i) for i, y in enumerate(ys_)], 0.12, k + 9)
    # cracks in the outer beds, where the light of the pool comes through
    for k, way in enumerate((((-4.3, 2.2), (-4.0, 1.1), (-4.4, 0.0), (-4.1, -1.3)), ((3.4, 1.9), (3.7, 0.7), (3.2, -0.4), (3.6, -1.8)))):
        vein([onrock(y, z, 0.12) for y, z in way], 0.11, k + 21)
    b.shine = dict(
        Primary=(0.05, 0.7),
        Secondary=(0.1, 0.34),
        Accent=(0.85, 0.3),
        Detail=(0.05, 0.6),
        Hardware=(0.7, 0.42),
        Ivory=(0.1, 0.2),
        Copper=(0.3, 0.4),
    )
    for _n, _p, _at, _t in b.nodes:  # nothing may stick out of the block, above or below
        for _bm in _p.mesh.values():
            for v in _bm.verts:
                v.co.z = max(-3.9 - _at.z, min(3.9 - _at.z, v.co.z))
    return b
