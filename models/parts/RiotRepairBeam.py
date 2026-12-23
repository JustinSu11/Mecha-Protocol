"""Riot repairbeam, "First Responder". A defibrillator out of an ambulance: two paddles on jointed arms, the monitor box, light bars above and below, an oxygen bottle. Mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#e9ecef",
    Secondary="#d7e514",
    Accent="#16316b",
    Hardware="#121419",
    Detail="#b9c0c8",
    Red="#d01f1a",
    Gold="#f0a51a",
    Ivory="#f3f4f2",
    Copper="#c9a268",
)
# The two paddles ease apart and close with each heart beat.
MESHES = meshes({"Primary.LampA": [("padT", None)], "Primary.LampB": [("padB", None)]})
GLOW = "#c8c8c8"


def signal_light(co, no):
    """Shares of the glow: red lamps at the back of each light bar, blue at its front, and green-blue for the heart."""
    x, y, z = co
    if abs(z) > 2.4 and y < 1.5:
        return (0.57, 0.09, 0.08) if y < -1.45 else (0.09, 0.17, 0.55)
    return (0.1, 0.55, 0.4)


SHADES = {"Glow": signal_light}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from kit.kit import _curve

    b = Remake("RiotRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main

    def yr(q, ch, y0, y1, r0, r1, c=0.08, n=36):
        spun(q, ch, yv(y0), yv(y1), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def xs(q, ch, x0, x1, y, z, prof, n=24):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def zs(q, ch, x, y, z0, z1, prof, n=24):
        spun(q, ch, (x, y, z0), (x, y, z1), prof, n)

    def side(q, ch, x, y, z, outline, d, c=0.08):
        q.slab(ch, frame((x, y, z), (0, 1, 0), (0, 0, 1)), outline, d, c)  # a plate facing +x

    def top(q, ch, x, y, z, outline, d, c=0.08):
        q.slab(ch, frame((x, y, z), (1, 0, 0), (0, 1, 0)), outline, d, c)  # a plate facing up

    lug(p, (-3.55, -1.2, 0), (-1.5, -1.2, 0), 1.45)
    # ---- the monitor box: a white case in dark blue bumpers, between two armored end frames
    side(p, "Primary", -1.6, -0.9, 0, box(-3.4, -1.95, 3.4, 1.95, 0.55), 3.3, 0.25)
    for y in (-4.45, 2.5):
        p.slab("Accent", frame((0, y + 0.42, 0), (1, 0, 0), (0, 0, 1)), box(-1.85, -2.2, 2.0, 2.2, 0.7), 0.84, 0.2)
        for x in (-1.35, 1.5):
            for s_ in (1, -1):
                p.bolt(frame((x, y, 2.2 * s_), (1, 0, 0), (0, s_, 0)), 0, 0, 0, 0.17)
                p.bolt(frame((2.0, y, 1.65 * s_), (0, 1, 0), (0, 0, 1)), 0, 0, 0, 0.17)
    # the screen on the outer side: a deep bezel, the glass, knobs and keys below it
    p.band("Primary", frame((1.7, -1.0, 0.35), (0, 1, 0), (0, 0, 1)), box(-2.95, -1.55, 2.95, 1.5, 0.4), 0, 0.34, 0, 0.42)
    p.band("Detail", frame((1.7, -1.0, 0.35), (0, 1, 0), (0, 0, 1)), box(-2.7, -1.3, 2.7, 1.25, 0.25), 0, 0.1, 0.4, 0.1)
    sc = b.node("screen")
    side(sc, "Hardware", 1.72, -1.0, 0.35, box(-2.62, -1.22, 2.62, 1.17, 0.2), 0.12, 0.02)
    # the grid of the screen, and the heart trace as a raised line of light
    for k in range(1, 10):
        side(p, "Accent", 1.855, -3.62 + k * 0.524, 0.35, box(-0.015, -1.17, 0.015, 1.12), 0.02, 0.004)
    for k in (-0.8, -0.4, 0.0, 0.4, 0.8):
        side(p, "Accent", 1.855, -1.0, 0.35 + k, box(-2.55, -0.015, 2.55, 0.015), 0.02, 0.004)

    def G(x, m, s):
        return math.exp(-(((x - m) / s) ** 2))

    def ecg(x):
        x %= 1
        return 0.14 * G(x, 0.18, 0.035) - 0.2 * G(x, 0.34, 0.014) + G(x, 0.385, 0.018) - 0.34 * G(x, 0.435, 0.018) + 0.24 * G(x, 0.66, 0.06)

    pipe(p, "Glow", [(1.93, -3.5 + 5.0 * i / 120, -0.03 + 1.2 * ecg(i / 60 + 0.05)) for i in range(121)], 0.085, 5, 1)
    for k in range(4):
        side(p, "Glow", 1.86, -3.2 + k * 0.28, 1.32, box(-0.09, -0.1, 0.09, 0.1, 0.03), 0.05, 0.01)
    for x, z in ((-2.75, 1.68), (2.75, 1.68), (-2.75, -0.95), (2.75, -0.95)):
        p.bolt(frame((2.1, -1.0 + x, z), (0, 1, 0), (0, 0, 1)), 0, 0, 0, 0.12)
    for i, ch in enumerate(("Red", "Gold", "Secondary", "Accent", "Accent")):
        y = -3.45 + i * 0.72
        side(p, "Hardware", 1.7, y, -1.55, box(-0.3, -0.28, 0.3, 0.28, 0.08), 0.14, 0.03)
        side(p, ch, 1.8, y, -1.55, box(-0.23, -0.2, 0.23, 0.2, 0.07), 0.17, 0.05)
    xs(p, "Hardware", 1.7, 2.0, 0.65, -1.5, [(0, 0.55), (1, 0.5)])
    xs(p, "Detail", 1.95, 2.45, 0.65, -1.5, [(0, 0.42), (0.7, 0.4), (1, 0.28)], 12)
    side(p, "Red", 2.45, 0.65, -1.5, box(-0.05, -0.02, 0.05, 0.36), 0.05, 0.01)

    # a heart plate: the sign of this crew
    def heart(s):
        return [
            (
                s * 0.062 * 16 * math.sin(a) ** 3,
                s * 0.062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)),
            )
            for a in [-TAU * i / 28 for i in range(28)]
        ]

    side(p, "Ivory", 1.75, 1.75, -1.45, box(-0.62, -0.55, 0.62, 0.55, 0.2), 0.12, 0.03)
    side(p, "Red", 1.85, 1.75, -1.42, heart(0.5), 0.14, 0.03)
    pipe(
        p,
        "Ivory",
        [(2.02, 1.3, -1.45), (2.02, 1.55, -1.45), (2.02, 1.66, -1.2), (2.02, 1.82, -1.7), (2.02, 1.95, -1.45), (2.02, 2.2, -1.45)],
        0.045,
        5,
        1,
    )
    # hi-vis bands with red chevrons along the upper and lower edge of the case, both sides of the screen
    for z in (1.93, -2.03):
        side(p, "Secondary", 1.62, -0.95, z + 0.05, box(-3.0, -0.2, 3.0, 0.2), 0.16, 0.03)
        for i in range(9):
            y = -3.55 + i * 0.66
            side(p, "Red", 1.75, y, z + 0.05, [(-0.2, -0.2), (0.08, -0.2), (0.3, 0.2), (0.02, 0.2)], 0.07, 0.01)
    # speaker slots and a handle rail on the top and bottom face
    for s_ in (1, -1):
        for k in range(5):
            top(p, "Hardware", 0.0, 1.2 + k * 0.24, s_ * 1.95 - (0.08 if s_ < 0 else 0), box(-1.1, -0.07, 1.1, 0.07, 0.03), 0.09, 0.01)
        pipe(p, "Detail", [(1.25, -4.0, 1.9 * s_), (1.55, -3.4, 2.5 * s_), (1.55, 0.4, 2.5 * s_), (1.25, 1.0, 1.9 * s_)], 0.17, 8, 5)
    # ---- the light bars, one on the top edge and one on the bottom: four domes over turning mirrors
    b.spots["lights"] = []
    for s_, tag in ((1, "T"), (-1, "B")):
        top(p, "Hardware", -0.2, -1.5, s_ * 2.0 - (0.45 if s_ < 0 else 0), box(-0.95, -2.45, 0.95, 2.45, 0.4), 0.45, 0.1)
        for i, y in enumerate((-3.2, -2.05, -0.9, 0.25)):
            col = "R" if i < 2 else "B"
            zs(p, "Detail", -0.2, y, s_ * 2.4, s_ * 2.72, [(0, 0.66), (0.5, 0.68), (1, 0.56)], 24)
            d = b.node(f"dome{tag}{i}")
            zs(d, "Glow", -0.2, y, s_ * 2.68, s_ * 3.42, [(0, 0.53), (0.55, 0.52), (0.85, 0.4), (1, 0.14)], 20)
            for a in (0, math.pi / 2):
                pipe(
                    p,
                    "Detail",
                    [
                        (-0.2 + math.cos(a) * 0.55, y + math.sin(a) * 0.55, s_ * 2.7),
                        (-0.2 + math.cos(a) * 0.48, y + math.sin(a) * 0.48, s_ * 3.2),
                        (-0.2, y, s_ * 3.55),
                        (-0.2 - math.cos(a) * 0.48, y - math.sin(a) * 0.48, s_ * 3.2),
                        (-0.2 - math.cos(a) * 0.55, y - math.sin(a) * 0.55, s_ * 2.7),
                    ],
                    0.055,
                    6,
                    5,
                )
            zs(p, "Hardware", -0.2, y, s_ * 3.5, s_ * 3.68, [(0, 0.2), (1, 0.12)], 8)
            b.spots["lights"].append([-0.2, y, s_ * 3.05, col, tag])
        for y, ch in ((-4.02, "Primary"), (1.07, "Primary")):
            p.slab(ch, frame((-0.2, y + 0.14, s_ * 2.85), (1, 0, 0), (0, 0, 1)), box(-0.68, -0.52, 0.68, 0.52, 0.34), 0.3, 0.07)
            p.bolt(frame((-0.2, y + (0.14 if y > 0 else -0.16), s_ * 2.9), (1, 0, 0), (0, 0, 1 if y < 0 else -1)), 0, 0, 0, 0.18)
        for x in (-0.93, 0.55):
            pipe(p, "Detail", [(x, -4.0, s_ * 2.8), (x, 1.05, s_ * 2.8)], 0.11, 8, 1)
        for i in range(3):
            top(p, "Secondary", -0.2, -2.62 + i * 1.15, s_ * 2.44 - (0.1 if s_ < 0 else 0), box(-0.85, -0.09, 0.85, 0.09, 0.04), 0.1, 0.02)
        # a white shoulder plate over the root of each arm
        p.bent(
            "Primary",
            [Vector((0, 2.55, s_ * 2.35)), Vector((0, 3.5, s_ * 2.3)), Vector((0, 4.15, s_ * 1.9))],
            [2.7, 2.5, 1.9],
            0.26,
            (1, 0, 0),
            0.08,
        )
        p.bent(
            "Red",
            [Vector((0, 2.75, s_ * 2.5)), Vector((0, 3.5, s_ * 2.45)), Vector((0, 4.0, s_ * 2.17))],
            [0.5, 0.5, 0.5],
            0.1,
            (1, 0, 0),
            0.03,
        )
        for x in (-1.0, 1.0):
            p.bolt(frame((x, 3.1, s_ * 2.48), (1, 0, 0), (0, s_, 0)), 0, 0, 0, 0.16)

    # ---- the oxygen bottle behind, strapped with reflective bands, its regulator, gauge and hand wheel at the end
    def ob(y0, y1, prof, ch, n=36):
        spun(p, ch, (0, y0, 0), (0, y1, 0), prof, n)

    ob(-4.7, -5.3, [(0, 1.0), (1, 1.5)], "Ivory")
    ob(-5.3, -8.0, [(0, 1.62), (1, 1.62)], "Accent")
    ob(-8.0, -8.9, [(0, 1.62), (0.35, 1.5), (0.7, 1.1), (1, 0.55)], "Ivory")
    for y in (-5.55, -7.55):
        yr(p, "Secondary", y - 0.18, y + 0.18, 1.5, 1.76, 0.05)
        yr(p, "Red", y - 0.05, y + 0.05, 1.6, 1.79, 0.01)
        for a in (0.45, -0.45):
            p.slab("Hardware", face(E2(a)[0] * 1.72 + yv(y), E2(a)[1], yv(1), E2(a)[0]), box(-0.32, -0.32, 0.32, 0.32, 0.1), 0.2, 0.05)
            p.bolt(face(E2(a)[0] * 1.9 + yv(y), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.14)
    for a in (0.9, -0.9, 2.3, -2.3):
        pipe(p, "Detail", [E2(a)[0] * 1.82 + yv(-8.2), E2(a)[0] * 1.82 + yv(-4.4)], 0.11, 8, 1)
    for k in range(3):
        yr(p, "Detail", -4.72 + k * 0.0, -4.55, 1.4, 1.95, 0.04) if k == 0 else None
    label(p, face((1.63, -6.55, 0), Y, Z, X), 1.4, 1.1, "Ivory", 3, 8)
    ob(-8.85, -9.25, [(0, 0.45), (1, 0.45)], "Copper", 8)
    p.slab("Detail", frame((0, -9.05, 0), (1, 0, 0), (0, 0, 1)), box(-0.65, -0.65, 0.65, 0.65, 0.2), 0.65, 0.1)
    gauge(p, face((0.95, -9.32, 0.0), Y, Z, X), 0.62, "Copper", "Ivory", 1.2)
    zs(p, "Detail", 0, -9.25, 0.6, 1.5, [(0, 0.25), (1, 0.2)], 10)
    zs(p, "Red", 0, -9.25, 1.45, 1.72, [(0, 0.55), (0.3, 0.72), (0.7, 0.72), (1, 0.55)], 10)
    for i in range(5):
        a = TAU * i / 5
        pipe(p, "Red", [(0, -9.25, 1.6), (math.cos(a) * 0.72, -9.25 + math.sin(a) * 0.55, 1.6)], 0.1, 6, 1)
    braid(p, [(0, -9.25, -0.6), (0.1, -9.4, -1.6), (0.5, -8.4, -2.5), (0.9, -6.0, -2.65), (0.9, -4.6, -2.0)], 0.2, "Copper", "Secondary")
    # ---- the front: a dark blue yoke with a charge lamp, and the two arms with their joints
    p.slab("Hardware", frame((0, 3.5, 0), (1, 0, 0), (0, 0, 1)), box(-1.4, -1.7, 1.5, 1.7, 0.6), 0.65, 0.16)
    yr(p, "Detail", 3.45, 3.85, 0.5, 1.05, 0.12, 28)
    yr(p, "Secondary", 3.8, 4.05, 0.55, 0.9, 0.06, 28)
    em = b.node("emitter")
    spun(em, "Glow", yv(3.7), yv(4.25), [(0, 0.56), (0.6, 0.42), (1, 0.1)], 20)
    for i in range(6):
        a = TAU * i / 6
        p.bolt(frame((math.cos(a) * 1.22, 3.5, math.sin(a) * 1.22), (1, 0, 0), (0, 0, 1)), 0, 0, 0, 0.14)
    b.spots["pads"] = []
    for s_, tag in ((1, "T"), (-1, "B")):
        zz = lambda v: v * s_
        J0, J1, J2 = (3.3, zz(1.55)), (5.1, zz(3.3)), (7.7, zz(3.15))
        for x in (-0.62, 0.62):
            for (ya, za), (yb, zb) in ((J0, J1), (J1, J2)):
                d = Vector((0, yb - ya, zb - za)).normalized()
                n_ = Vector((0, -d.z, d.y))
                o = [
                    (Vector((0, ya, za)) - d * 0.35 + n_ * 0.3),
                    (Vector((0, yb, zb)) + d * 0.35 + n_ * 0.24),
                    (Vector((0, yb, zb)) + d * 0.35 - n_ * 0.24),
                    (Vector((0, ya, za)) - d * 0.35 - n_ * 0.3),
                ]
                pts = [(v.y, v.z) for v in o]
                if (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[2][0] - pts[0][0]) < 0:
                    pts = pts[::-1]
                p.slab("Secondary" if (ya, za) == J0 else "Primary", frame((x - 0.15, 0, 0), (0, 1, 0), (0, 0, 1)), pts, 0.3, 0.07)
        for (yy, z), r in ((J0, 0.55), (J1, 0.66), (J2, 0.5)):
            xs(p, "Hardware", -0.95, 0.95, yy, z, [(0, r * 0.7), (0.08, r), (0.92, r), (1, r * 0.7)], 20)
            for x0, x1 in ((0.95, 1.14), (-0.95, -1.14)):
                xs(p, "Red" if r > 0.6 else "Detail", x0, x1, yy, z, [(0, r * 0.62), (1, r * 0.48)], 8)
        p.piston((0, 3.55, zz(0.95)), (0, 4.9, zz(2.95)), 0.3, 0.4)
        # the paddle: it hangs from the last joint and faces the other one
        n_ = b.node("pad" + tag, (0, 7.9, zz(1.95)), None, 0.03)
        w = lambda v: v * s_

        def lay(q, ch, z0, t, o, c=0.08):
            top(q, ch, 0, 0, w(z0) if s_ > 0 else -(z0 + t), o, t, c)

        lay(n_, "Detail", -0.42, 0.26, box(-1.55, -1.5, 1.55, 1.75, 0.75), 0.07)
        lay(n_, "Red", -0.18, 0.5, box(-1.82, -1.75, 1.82, 2.02, 0.9), 0.14)
        lay(n_, "Primary", 0.3, 0.36, box(-1.5, -1.42, 1.5, 1.66, 0.7), 0.12)
        lay(n_, "Secondary", 0.64, 0.14, box(-0.95, -0.9, 0.95, 1.1, 0.45), 0.05)
        for x in (-1.38, 1.38):
            for y in (-1.15, 1.35):
                n_.bolt(frame((x, y, w(0.66)), (1, 0, 0), (0, s_, 0)), 0, 0, 0, 0.14)
        spun(n_, "Gold", (0, 0.95, w(0.7)), (0, 0.95, w(1.02)), [(0, 0.34), (0.6, 0.32), (1, 0.2)], 12)
        spun(n_, "Detail", (0, 0.95, w(0.7)), (0, 0.95, w(0.84)), ring(0.34, 0.48, 0.14, 0.03), 16)
        for k in range(10):
            a = TAU * k / 10
            n_.bolt(frame((math.cos(a) * 1.3, 0.12 + math.sin(a) * 1.3, w(0.66)), (1, 0, 0), (0, s_, 0)), 0, 0, -0.02, 0.08)
        spun(n_, "Hardware", (0, -0.2, w(0.7)), (0, -0.2, w(1.2)), [(0, 0.55), (0.5, 0.5), (1, 0.36)], 16)
        pipe(n_, "Hardware", [(0, -0.2, w(1.0)), (0, -0.2, w(1.3))], 0.3, 10, 1)
        f_ = b.node("face" + tag)
        top(f_, "Glow", 0, 7.9, w(1.95 - 0.47) if s_ > 0 else -(1.95 - 0.42), box(-1.1, -1.0, 1.1, 1.2, 0.5), 0.05, 0.01)
        for x in (-1.55, 1.55):
            pipe(n_, "Detail", [(x, -0.9, w(0.45)), (x * 1.12, 0, w(0.62)), (x, 0.9, w(0.45))], 0.11, 6, 5)
        b.spots["pads"].append([0, 7.9, zz(1.48)])
        # spiral cords from the case to the paddle
        C = _curve(
            [
                Vector(v)
                for v in ((1.45, 2.9, zz(1.5)), (2.3, 3.9, zz(2.3)), (2.35, 5.7, zz(2.9)), (1.4, 7.1, zz(2.85)), (0.5, 7.55, zz(2.7)))
            ],
            24,
        )
        L = [0]
        for i in range(1, len(C)):
            L.append(L[-1] + (C[i] - C[i - 1]).length)
        n = 132
        out = []
        u_ = None
        for k in range(n + 1):
            d = L[-1] * k / n
            i = max(1, next((i for i, v in enumerate(L) if v >= d), len(C) - 1))
            c = C[i - 1].lerp(C[i], (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1]))
            t = (C[i] - C[i - 1]).normalized()
            u = u_ if u_ else Vector(X)
            u = (u - t * u.dot(t)).normalized()
            u_ = u
            v = t.cross(u)
            a = TAU * 11 * k / n
            e = min(1, k / 8, (n - k) / 8)
            out.append(c + (u * math.cos(a) + v * math.sin(a)) * 0.3 * e)
        P_ = pipe(p, "Accent", out, 0.12, 7, 2)
        fitting(p, P_[0], P_[1] - P_[0], 0.15, "Red", "Detail")
    b.shine = dict(
        Primary=(0.2, 0.32),
        Secondary=(0.25, 0.3),
        Accent=(0.45, 0.28),
        Detail=(0.92, 0.28),
        Red=(0.3, 0.3),
        Gold=(0.3, 0.35),
        Ivory=(0.1, 0.35),
        Copper=(0.92, 0.3),
    )
    chips(p, 12, 3, "Accent", 0.6)
    return b
