"""Military drone, "Wingman". A small stealth loyal wingman that hovers on two tilting ducted fans. y forward"""

from kit.specials import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#556528",
    Secondary="#81947c",
    Accent="#ee7412",
    Hardware="#15171a",
    Detail="#c6cacc",
    Gold="#f3c017",
    Red="#c4271d",
    Ivory="#e8e6dc",
    Copper="#c9833f",
    Foam="#3e4a34",
    Rock="#3fe07c",
)
MESHES = meshes(
    {"Primary.HaloA": [("podR", None), ("fanR", None), ("navR", None)], "Primary.HaloB": [("podL", None), ("fanL", None), ("navL", None)]}
)
GLOW = "#5c92ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("MilitaryDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V_ = Vector

    def plate(q, ch, pts, lift=0.12, gap=0.06, up=None, screws=False):
        """A raised panel on a facet: the gap around it is the panel line."""
        P = [V_(x) for x in pts]
        c = sum(P, V_()) / len(P)
        n = (P[2] - P[0]).cross(P[-1] - P[1]).normalized()
        if up is not None and n.dot(V_(up)) < 0:
            n = -n
            P = P[::-1]

        def pull(d, h):
            return [tuple(x + (c - x).normalized() * d + n * h) for x in P]

        q.loft(ch, F, [pull(gap, -0.08), pull(gap, lift * 0.55), pull(gap + lift * 0.7, lift)])
        if screws:
            for x in P:
                s = x + (c - x) * min(0.45, 0.34 / max(0.01, (c - x).length)) + n * lift
                spun(q, "Hardware", s, s + n * 0.05, [(0, 0.075), (1, 0.06)], 6)

    # ---- the body: six facets a station, a chine all the way round
    STA = [
        (-4.7, 0.95, 0.55, 0.55, 0.15),
        (-3.0, 1.45, 1.0, 0.9, 0),
        (-0.6, 1.6, 1.15, 1.0, 0),
        (1.8, 1.45, 1.1, 0.95, 0),
        (3.6, 1.15, 0.9, 0.85, -0.05),
        (5.1, 0.6, 0.42, 0.5, -0.2),
        (5.85, 0.12, 0.08, 0.1, -0.3),
    ]

    def sec(y, w, t, bt, z):
        return [
            V_((w, y, z)),
            V_((w * 0.52, y, z + t)),
            V_((-w * 0.52, y, z + t)),
            V_((-w, y, z)),
            V_((-w * 0.58, y, z - bt)),
            V_((w * 0.58, y, z - bt)),
        ]

    R = [sec(*s) for s in STA]
    p.loft("Hardware", F, [[tuple(v) for v in r] for r in R])
    COL = [
        ["Secondary", "Primary", "Secondary", "Foam", "Secondary", "Foam"],
        ["Primary", "Secondary", "Primary", "Secondary", "Primary", "Secondary"],
        ["Secondary", "Primary", "Secondary", "Foam", "Secondary", "Foam"],
        ["Primary", "Secondary", "Primary", "Secondary", "Primary", "Secondary"],
        ["Secondary", "Primary", "Secondary", "Foam", "Secondary", "Foam"],
        ["Accent"] * 6,
    ]
    for k in range(6):
        A, B = R[k], R[k + 1]
        mid = V_((0, (STA[k][0] + STA[k + 1][0]) / 2, STA[k][4]))
        for i in range(6):
            j = (i + 1) % 6
            quad = [A[i], A[j], B[j], B[i]]
            c = sum(quad, V_()) / 4
            if k == 5:
                plate(p, "Accent", quad, 0.09, 0.03, c - mid)
                continue
            if i in (1,) and k in (1, 2, 3):  # the back is split down the middle
                m0 = (A[i] + A[j]) / 2
                m1 = (B[i] + B[j]) / 2
                plate(p, COL[k][i], [A[i], m0, m1, B[i]], 0.12, 0.05, c - mid, True)
                plate(p, "Foam" if k == 2 else COL[k][i], [m0, A[j], B[j], m1], 0.12, 0.05, c - mid, True)
            else:
                plate(p, COL[k][i], quad, 0.12, 0.055, c - mid, k < 4)
    # the chine: a steel edge along the widest line, both sides
    for s in (1, -1):
        pipe(p, "Detail", [(s * (w + 0.02), y, z) for y, w, t, bt, z in STA], 0.085, 5, 1)

    # ---- dorsal intake: a faceted hood with a dark mouth, lip and splitter
    def intake_ring(y, w, h, z0):
        return [(w, y, z0), (w * 0.72, y, z0 + h), (-w * 0.72, y, z0 + h), (-w, y, z0)]

    p.loft(
        "Hardware",
        F,
        [
            intake_ring(2.0, 0.95, 0.95, 1.02),
            intake_ring(0.3, 1.05, 1.18, 1.0),
            intake_ring(-1.8, 0.8, 0.8, 0.95),
            intake_ring(-3.2, 0.4, 0.2, 0.85),
        ],
    )
    H = [(2.0, 0.95, 0.95, 1.02), (0.3, 1.05, 1.18, 1.0), (-1.8, 0.8, 0.8, 0.95), (-3.2, 0.4, 0.2, 0.85)]
    for k in range(3):
        A = [V_(v) for v in intake_ring(*H[k])]
        B = [V_(v) for v in intake_ring(*H[k + 1])]
        for i, ch in enumerate(("Primary", "Secondary" if k != 1 else "Foam", "Primary")):
            plate(p, ch, [A[i], A[i + 1], B[i + 1], B[i]], 0.11, 0.05, (0, 0, 1) if i == 1 else (1 - i, 0, 0.4), True)
    lip = [V_(v) for v in intake_ring(2.1, 1.0, 1.0, 1.02)]
    inner = [V_(v) for v in intake_ring(2.1, 0.72, 0.72, 1.14)]
    for i in range(4):
        j = (i + 1) % 4
        plate(p, "Accent" if i == 1 else "Hardware", [lip[i], lip[j], inner[j], inner[i]], 0.16, 0.0, (0, 1, 0))
    for x in (-0.42, 0, 0.42):
        p.slab("Hardware", frame((x, 2.06, 1.14), (1, 0, 0), (0, 0, 1)), box(-0.035, 0, 0.035, 0.7), 0.1, 0.01)
    # blade aerials and a beacon on the spine
    for y, h in ((-0.6, 1.0), (-2.2, 0.7)):
        p.slab(
            "Hardware",
            frame((-0.06, y, 1.9 if y > -1 else 1.6), (0, 1, 0), (0, 0, 1)),
            [(-0.45, 0), (0.4, 0), (-0.15, h), (-0.45, h)],
            0.12,
            0.03,
        )
    spun(p, "Detail", (0, 0.55, 2.15), (0, 0.55, 2.35), [(0, 0.24), (1, 0.2)], 10)
    g = b.node("beacon", (0, 0.55, 2.45))
    g.ball("Red", (0, 0, 0), 0.17, 10)

    # ---- V-tail
    def fin(s):
        root_f, root_r = V_((s * 0.75, -2.7, 0.72)), V_((s * 0.72, -4.9, 0.66))
        tip_f, tip_r = V_((s * 3.15, -5.0, 4.3)), V_((s * 3.15, -5.95, 4.3))
        n = (tip_f - root_f).cross(root_r - root_f).normalized()
        if n.x * s < 0:
            n = -n
        P = lambda u, v: root_f.lerp(root_r, v).lerp(tip_f.lerp(tip_r, v), u)
        quad = lambda u0, u1, v0, v1: [P(u0, v0), P(u0, v1), P(u1, v1), P(u1, v0)]
        p.loft("Hardware", F, [[tuple(x + n * o) for x in quad(0, 1, 0, 1)] for o in (0.09, -0.09)])
        for side in (1, -1):
            lift = lambda ch, u0, u1, v0, v1, gap=0.04: plate(
                p, ch, [x + n * side * 0.09 for x in quad(u0, u1, v0, v1)], 0.08, gap, n * side, ch != "Gold"
            )
            lift("Primary" if side > 0 else "Secondary", 0.02, 0.38, 0.02, 0.68)
            lift("Secondary" if side > 0 else "Primary", 0.40, 0.70, 0.02, 0.68)
            lift("Foam", 0.02, 0.70, 0.71, 0.98)
            lift("Accent", 0.73, 0.99, 0.02, 0.98)
            lift("Gold", 0.46, 0.60, 0.08, 0.62, 0.0)
            for i in range(3):
                v = 0.12 + i * 0.17
                plate(
                    p,
                    "Hardware",
                    [x + n * side * 0.17 for x in (P(0.46, v), P(0.46, v + 0.07), P(0.60, v + 0.12), P(0.60, v + 0.05))],
                    0.03,
                    0,
                    n * side,
                )
        pipe(p, "Detail", [P(0, 0), P(1, 0)], 0.1, 6, 1)
        pipe(p, "Detail", [P(1, -0.02), P(1, 1.02)], 0.12, 8, 1)
        for u in (0.2, 0.55):
            spun(p, "Detail", P(u, 0.69) - n * 0.2, P(u, 0.69) + n * 0.2, [(0, 0.12), (1, 0.12)], 8)
        p.slab(
            "Hardware",
            frame((s * 0.95, -3.9, 0.75), (0, 1, 0), (s * 0.55, 0, 0.83))
            if s > 0
            else frame((s * 0.95, -3.9, 0.75), (0, -1, 0), (s * 0.55, 0, 0.83)),
            box(-1.0, -0.2, 1.0, 0.35, 0.15),
            0.22,
            0.06,
        )
        n_ = b.node("navT%s" % ("R" if s > 0 else "L"), tuple(P(1.01, 1.0)))
        n_.ball("Rock" if s > 0 else "Red", (0, 0, 0), 0.16, 8)

    fin(1)
    fin(-1)
    # ---- the tail nozzle: a flat slot with petals
    p.slab("Hardware", frame((0, -4.6, 0.15), (1, 0, 0), (0, 0, 1)), box(-1.0, -0.55, 1.0, 0.55, 0.25), 0.7, 0.1)
    for s in (1, -1):
        p.slab("Detail", frame((0, -5.25, 0.15 + s * 0.5), (1, 0, 0), (0, 0, 1)), box(-0.9, -0.09, 0.9, 0.09), 0.75, 0.03)
        for i in range(4):
            x = -0.66 + 0.44 * i
            p.bent(
                "Detail" if i % 2 else "Copper",
                [(x, -5.0, 0.15 + s * 0.58), (x, -5.55, 0.15 + s * 0.5), (x, -5.95, 0.15 + s * 0.3)],
                [0.38, 0.36, 0.28],
                0.08,
                (1, 0, 0),
                0.02,
            )
        p.bolt(frame((s * 1.0, -4.95, 0.15), (0, 1, 0) if s > 0 else (0, -1, 0), (0, 0, 1)), 0, 0, 0.02, 0.18)
    g = b.node("jet", (0, -5.2, 0.15))
    g.slab("Glow", frame((0, 0, 0), (1, 0, 0), (0, 0, 1)), box(-0.75, -0.28, 0.75, 0.28, 0.1), 0.12, 0.03)
    for x in (-0.4, 0, 0.4):
        p.slab("Hardware", frame((x, -5.3, 0.15), (1, 0, 0), (0, 0, 1)), box(-0.05, -0.34, 0.05, 0.34), 0.12, 0.01)
    # ---- wings, short, out to the fans
    FX_, FY, FZ, RD = 4.22, -0.35, -0.05, 1.74
    for s in (1, -1):

        def wsec(x, y0, y1, t, z=0):
            return [
                (x * s, y0, z),
                (x * s, y0 - 0.35, z + t),
                (x * s, y1 + 0.45, z + t),
                (x * s, y1, z),
                (x * s, y1 + 0.45, z - t),
                (x * s, y0 - 0.35, z - t),
            ]

        p.loft("Hardware", F, [wsec(1.2, 1.55, -2.3, 0.26), wsec(2.6, 0.75, -1.6, 0.2)])
        for sz in (1, -1):
            a = lambda x, y, x_: V_((x * s, y, sz * (0.26 - (x - 1.2) / 1.4 * 0.06)))
            plate(p, "Secondary", [a(1.45, 1.1, 0), a(2.52, 0.42, 0), a(2.52, -0.35, 0), a(1.45, -0.35, 0)], 0.09, 0.02, (0, 0, sz), True)
            plate(
                p,
                "Foam" if sz < 0 else "Primary",
                [a(1.45, -0.4, 0), a(2.52, -0.4, 0), a(2.52, -1.3, 0), a(1.45, -1.85, 0)],
                0.09,
                0.02,
                (0, 0, sz),
                True,
            )
        pipe(p, "Accent", [(s * 1.25, 1.55, 0), (s * 2.6, 0.75, 0)], 0.12, 8, 1)
        # the tilt bearing
        spun(p, "Detail", (s * 2.2, FY, FZ), (s * 2.75, FY, FZ), [(0, 0.5), (0.15, 0.62), (0.8, 0.62), (1, 0.5)], 14)
        boltring(p, V_((s * 2.45, FY, FZ)) + V_((0, 0, 0)), (0, 1, 0), (0, 0, 1), 0.45, 1, 0.01) if False else None
        # ---- missile on a pylon under the wing
        mx, mz = s * 1.95, -1.15
        p.slab(
            "Hardware", frame((mx - 0.09, -0.3, -0.2), (0, 1, 0), (0, 0, -1)), [(-1.1, 0), (1.0, 0), (0.6, 0.75), (-0.8, 0.75)], 0.18, 0.04
        )
        p.slab("Detail", frame((mx, -0.4, -0.92), (1, 0, 0), (0, 1, 0)), box(-0.17, -1.2, 0.17, 1.2, 0.06), 0.14, 0.03)
        spun(p, "Ivory", (mx, -2.1, mz), (mx, 1.45, mz), [(0, 0.22), (0.04, 0.3), (1, 0.3)], 14)
        spun(p, "Hardware", (mx, 1.45, mz), (mx, 1.75, mz), [(0, 0.31), (1, 0.31)], 14)
        spun(p, "Accent", (mx, 1.75, mz), (mx, 2.45, mz), [(0, 0.29), (0.5, 0.2), (0.85, 0.1), (1, 0.03)], 14)
        for y, ch in ((0.75, "Gold"), (-0.9, "Red")):
            spun(p, ch, (mx, y, mz), (mx, y + 0.24, mz), ring(0.26, 0.34, 0.24, 0.04), 14)
        for i in range(4):
            e, t = E2(TAU * i / 4 + 0.785)
            for y0, ln, ht in ((-2.05, 0.8, 0.5), (0.55, 0.55, 0.3)):
                f = frame(V_((mx, y0, mz)) + e * 0.24 - t * 0.035, e, (0, 1, 0))
                if e.cross(V_((0, 1, 0))).dot(t) < 0:
                    f = frame(V_((mx, y0, mz)) + e * 0.24 + t * 0.035, e, (0, 1, 0))
                p.slab("Hardware" if y0 < 0 else "Detail", f, [(0, 0), (ht, 0), (ht, ln * 0.55), (0, ln)], 0.07, 0.015)
        spun(p, "Hardware", (mx, -2.25, mz), (mx, -2.1, mz), [(0, 0.17), (1, 0.22)], 10)

    # ---- the tilting ducted fans
    def pod(s, tag):
        q = b.node("pod" + tag, (s * FX_, FY, FZ), None, 0.04)
        Zc = lambda z: (0, 0, z)
        spun(q, "Primary", Zc(-0.55), Zc(0.55), ring(1.42, RD, 1.1, 0.14), 24)
        spun(q, "Detail", Zc(0.5), Zc(0.8), [(0, 1.45), (0, 1.66), (0.5, 1.72), (1, 1.6), (1, 1.47), (0.5, 1.4), (0, 1.45)], 36)
        spun(q, "Hardware", Zc(-0.82), Zc(-0.52), [(0, 1.42), (0, 1.55), (0.5, 1.66), (1, 1.68), (1, 1.42), (0, 1.42)], 36)
        spun(q, "Accent", Zc(0.14), Zc(0.4), ring(RD - 0.1, RD + 0.07, 0.26, 0.04), 36)
        spun(q, "Hardware", Zc(-0.3), Zc(-0.2), ring(RD - 0.1, RD + 0.04, 0.1, 0.02), 36)
        for i in range(12):
            a = TAU * i / 12 + 0.13
            e = V_((math.cos(a), math.sin(a), 0))
            t = V_((-e.y, e.x, 0))
            spun(q, "Hardware", e * 1.56 + V_((0, 0, 0.76)), e * 1.56 + V_((0, 0, 0.86)), [(0, 0.09), (1, 0.07)], 6)
            if i % 3 == 0:  # cooling slots
                for k in range(3):
                    q.slab(
                        "Hardware",
                        face(e * (RD - 0.02) + V_((0, 0, -0.14 - k * 0.13 + 0.0)), t, (0, 0, 1), e),
                        box(-0.3, -0.04, 0.3, 0.04),
                        0.07,
                        0.01,
                    )
            elif i % 3 == 1:
                q.slab(
                    "Secondary", face(e * (RD - 0.05) + V_((0, 0, -0.1)), t, (0, 0, 1), e), box(-0.36, -0.42, 0.36, 0.2, 0.08), 0.14, 0.03
                )
                [
                    q.rivet(face(e * (RD + 0.09) + V_((0, 0, -0.1)), t, (0, 0, 1), e), dx, dz, 0, 0.07, True)
                    for dx in (-0.24, 0.24)
                    for dz in (-0.3, 0.08)
                ]
        for i in range(6):  # yellow ticks of the warning band on the outer face
            a = (0 if s > 0 else math.pi) - 0.42 + 0.17 * i
            e = V_((math.cos(a), math.sin(a), 0))
            t = V_((-e.y, e.x, 0))
            q.slab(
                "Gold",
                face(e * (RD - 0.01) + V_((0, 0, -0.42)), t, (0, 0, 1), e),
                [(-0.09, -0.09), (0.03, -0.09), (0.1, 0.09), (-0.02, 0.09)],
                0.06,
                0.01,
            )
        for i in range(3):  # stators hold the motor
            a = TAU * i / 3 + 1.6
            e = V_((math.cos(a), math.sin(a), 0))
            q.bent(
                "Hardware",
                [e * 0.4 + V_((0, 0, -0.38)), e * 1.47 + V_((0, 0, -0.38))],
                [0.34, 0.34],
                0.1,
                (e.y * 0.7, -e.x * 0.7, 0.7),
                0.03,
            )
        spun(q, "Secondary", Zc(-0.75), Zc(-0.2), [(0, 0.2), (0.15, 0.46), (0.8, 0.52), (1, 0.42)], 16)
        spun(q, "Copper", Zc(-0.62), Zc(-0.48), ring(0.4, 0.55, 0.14, 0.03), 16)
        for dz, ch in ((-0.92, "Detail"),):  # two vanes under the exit that steer the air
            for yy in (-0.55, 0.55):
                q.bent("Detail", [(-1.45, yy, dz), (1.45, yy, dz)], [0.42, 0.42], 0.06, (0, 0.35, 1), 0.02)
        for i in range(8):
            a = TAU * i / 8 + 0.4
            e = V_((math.cos(a), math.sin(a), 0))
            t = V_((-e.y, e.x, 0))
            q.slab(
                "Secondary" if i % 2 else "Accent",
                face(e * 1.6 + V_((0, 0, -0.68)), t, (0, 0, 1), e),
                box(-0.24, -0.2, 0.24, 0.14, 0.06),
                0.16,
                0.03,
            )
            q.piston(tuple(e * 1.55 + V_((0, 0, -0.5))), tuple(e * 1.62 + t * 0.42 + V_((0, 0, -0.05))), 0.07, 0.4) if i % 2 == 0 else None
        # tip light and tilt horn
        o = V_((s * (RD - 0.05), 0, 0))
        spun(q, "Hardware", o, o + V_((s * 0.2, 0, 0)), [(0, 0.34), (1, 0.26)], 10)
        spun(q, "Hardware", (-s * 1.6, 0, 0), (-s * 2.0, 0, 0), [(0, 0.45), (1, 0.36)], 12)
        n_ = b.node("nav" + tag, (s * (FX_ + RD - 0.0 + 0.08), FY, FZ))
        n_.ball("Rock" if s > 0 else "Red", (0, 0, 0), 0.17, 10)
        gl = b.node("ring" + tag, (s * FX_, FY, FZ))
        spun(gl, "Glow", (0, 0, -0.86), (0, 0, -0.74), ring(1.3, 1.45, 0.12, 0.02), 36)
        fan = b.node("fan" + tag, (s * FX_, FY, FZ + 0.2), None, 0.02)
        spun(fan, "Hardware", (0, 0, -0.25), (0, 0, 0.2), [(0, 0.46), (1, 0.46)], 16)
        spun(fan, "Accent", (0, 0, 0.2), (0, 0, 0.72), [(0, 0.44), (0.4, 0.34), (0.8, 0.18), (1, 0.03)], 16)
        for i in range(7):
            a = TAU * i / 7
            pts = []
            wd = []
            for k, (r, tw) in enumerate(((0.4, 0.75), (0.85, 0.55), (1.36, 0.34))):
                aa = a + 0.28 * k * s
                e = V_((math.cos(aa), math.sin(aa), 0))
                t = V_((-e.y, e.x, 0))
                pts.append(e * r)
                wd.append(t * s * math.cos(tw) + V_((0, 0, math.sin(tw))))
            fan.bent("Detail", pts, [0.46, 0.58, 0.46], 0.07, wd, 0.02)

    pod(1, "R")
    pod(-1, "L")
    # ---- gear bay, doors open
    p.slab("Hardware", frame((0, -1.6, -0.86), (0, 1, 0), (1, 0, 0)), box(-1.55, -0.72, 1.55, 0.72, 0.15), 0.32, 0.05)
    for x in (-0.5, 0, 0.5):
        pipe(p, "Copper" if x else "Red", [(x, -3.0, -1.18), (x + 0.12, -2.1, -1.26), (x - 0.1, -1.0, -1.2), (x, -0.2, -1.18)], 0.075, 6, 3)
    for y in (-2.7, -1.5, -0.4):
        p.slab("Detail", frame((0, y, -1.14), (0, 1, 0), (1, 0, 0)), box(-0.07, -0.72, 0.07, 0.72), 0.1, 0.02)
    p.piston((0, -2.5, -1.2), (0, -1.5, -2.3), 0.2, 0.5)
    p.piston((0, -0.6, -1.2), (0, -1.45, -2.0), 0.13, 0.5)
    spun(p, "Hardware", (-0.42, -1.5, -2.45), (0.42, -1.5, -2.45), [(0, 0.34), (0.12, 0.52), (0.88, 0.52), (1, 0.34)], 16)
    spun(p, "Detail", (-0.48, -1.5, -2.45), (0.48, -1.5, -2.45), [(0, 0.2), (1, 0.2)], 8)
    for s in (1, -1):
        hinge = V_((s * 0.86, -1.6, -1.02))
        d = V_((s * 0.42, 0, -0.91)).normalized()
        tip = hinge + d * 1.6
        f = lambda o: frame(hinge + V_((s * o, 0, 0)), (0, 1, 0), d)
        quad = lambda o: [hinge + V_((0, -1.45, 0)), hinge + V_((0, 1.45, 0)), tip + V_((0, 1.05, 0)), tip + V_((0, -1.05, 0))]
        nn = V_((s * 0.91, 0, 0.42))
        p.loft("Hardware", F, [[tuple(x + nn * o) for x in quad(0)] for o in (0.07, -0.07)])
        plate(p, "Secondary", [x + nn * 0.07 for x in quad(0)], 0.07, 0.12, nn, True)
        plate(p, "Foam", [x - nn * 0.07 for x in quad(0)], 0.05, 0.2, -nn, True)
        pipe(p, "Gold", [tip + V_((0, -1.05, 0)), tip + V_((0, 1.05, 0))], 0.09, 8, 1)
        pipe(p, "Detail", [hinge + V_((0, -1.45, 0)), hinge + V_((0, 1.45, 0))], 0.13, 8, 1)
        for y in (-1.0, 0, 1.0):
            spun(p, "Hardware", hinge + V_((0, y - 0.2, 0)), hinge + V_((0, y + 0.2, 0)), [(0, 0.19), (1, 0.19)], 8)
        p.piston((s * 0.3, -0.9, -1.15), tuple(hinge + d * 0.9 + V_((0, 0.7, 0)) - nn * 0.12), 0.1, 0.45)
    # ---- chin: sensor window with its eye
    EY, EZ = 5.0, -0.92
    spun(p, "Secondary", (0, 3.2, -0.92), (0, 4.6, EZ), [(0, 0.75), (0.3, 0.95), (0.85, 0.98), (1, 0.92)], 8)
    spun(p, "Accent", (0, 4.35, EZ), (0, 4.6, EZ), ring(0.9, 1.06, 0.25, 0.05), 8)
    spun(p, "Hardware", (0, 4.55, EZ), (0, EY + 0.2, EZ), ring(0.66, 0.94, 0.65, 0.08), 8)
    spun(p, "Detail", (0, EY + 0.14, EZ), (0, EY + 0.3, EZ), ring(0.68, 0.82, 0.16, 0.03), 8)
    spun(p, "Hardware", (0, 4.55, EZ), (0, 4.65, EZ), [(0, 0.72), (1, 0.72)], 16)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        c = V_((math.cos(a) * 0.83, EY + 0.2, EZ + math.sin(a) * 0.83))
        spun(p, "Gold", c, c + V_((0, 0.08, 0)), [(0, 0.065), (1, 0.05)], 6)
    eye = b.node("eye", (0, EY - 0.1, EZ))
    eye.turned("Detail", (0, -0.12, 0), (0, 0.1, 0), [(0, 0.46), (0.6, 0.46), (1, 0.38)], 16)
    eye.turned("Glow", (0, 0.08, 0), (0, 0.28, 0), [(0, 0.33), (0.6, 0.27), (1, 0.1)], 16)
    eye.turned("Hardware", (0, 0.25, 0), (0, 0.32, 0), [(0, 0.12), (1, 0.08)], 10)
    # ---- twin gun pod under the chin
    p.slab("Hardware", frame((-0.3, 2.2, -0.9), (0, 1, 0), (0, 0, -1)), [(-1.0, 0), (1.1, 0), (0.8, 0.85), (-0.7, 0.85)], 0.6, 0.1)

    def gsec(y, w, h):
        z = -2.32
        return [
            (w, y, z - h * 0.4),
            (w, y, z + h * 0.4),
            (w * 0.6, y, z + h),
            (-w * 0.6, y, z + h),
            (-w, y, z + h * 0.4),
            (-w, y, z - h * 0.4),
            (-w * 0.6, y, z - h),
            (w * 0.6, y, z - h),
        ]

    p.loft("Hardware", F, [gsec(0.2, 0.4, 0.25), gsec(0.8, 0.85, 0.5), gsec(3.0, 0.85, 0.5), gsec(3.5, 0.7, 0.4)])
    for y0, y1, ch in ((0.85, 1.65, "Primary"), (1.75, 2.35, "Gold"), (2.45, 2.95, "Primary")):
        p.loft(ch, F, [gsec(y0, 0.92, 0.56), gsec(y1, 0.92, 0.56)])
    for i in range(3):
        p.slab(
            "Hardware",
            frame((0, 1.84 + i * 0.19, -1.75), (1, 0, 0), (0, 1, 0)),
            [(-0.6, -0.04), (0.6, 0.04), (0.6, 0.13), (-0.6, 0.05)],
            0.05,
            0.01,
        )
    for s in (1, -1):
        x = s * 0.46
        z = -2.37
        spun(p, "Detail", (x, 3.3, z), (x, 3.9, z), [(0, 0.34), (0.3, 0.34), (0.35, 0.27), (1, 0.27)], 14)
        spun(p, "Hardware", (x, 3.9, z), (x, 5.15, z), [(0, 0.24), (1, 0.24)], 14)
        for i in range(5):
            y = 4.0 + i * 0.23
            spun(p, "Detail", (x, y, z), (x, y + 0.1, z), ring(0.2, 0.3, 0.1, 0.02), 14)
        spun(p, "Detail", (x, 5.1, z), (x, 5.55, z), [(0, 0.13), (1, 0.13)], 10)
        spun(
            p,
            "Hardware",
            (x, 5.5, z),
            (x, 5.98, z),
            [(0, 0.2), (0.2, 0.25), (0.4, 0.17), (0.55, 0.25), (0.75, 0.17), (0.9, 0.25), (1, 0.22)],
            10,
        )
        for y in (1.0, 2.6):
            p.bolt(frame((s * 0.93, y, -2.32), (0, s, 0), (0, 0, 1)), 0, 0, 0, 0.15)
        p.hose([(s * 0.6, 0.9, -1.7), (s * 1.05, 0.5, -1.4), (s * 0.95, 0.2, -0.95)], 0.14, "Detail")
    # ---- markings: hatches, stripes, a rating plate, a rescue arrow
    for s in (1, -1):
        n_ = V_((s * 1.0, 0, -0.0)).normalized()
        up = V_((-s * 0.7, 0, 1.0)).normalized()
        out_ = V_((s * 1.0, 0, 0.7)).normalized()
        ctr = lambda y, k: V_((s * (1.55 - k * 0.72), y, k * 1.1)) + out_ * 0.14
        stripes(p, face(ctr(1.0, 0.5), (0, 1, 0), up, out_), 1.5, 0.34, 6)
        label(p, face(ctr(2.55, 0.5), (0, 1, 0), up, out_), 0.9, 0.5, "Ivory", 3, 4 + s)
        label(p, face(ctr(-1.6, 0.55), (0, 1, 0), up, out_), 1.2, 0.55, "Gold", 2, 9 + s)
        p.vent(face(ctr(-2.9, 0.45) - out_ * 0.06, (0, 1, 0), up, out_), 1.1, 0.6, 4)
        plate(p, "Red", [ctr(3.75, 0.62), ctr(3.75, 0.25), ctr(4.35, 0.42), ctr(4.36, 0.43)], 0.06, 0, out_)
        pipe(p, "Detail", [(s * 1.1, 3.9, -0.62), (s * 1.6, 3.5, -0.5), (s * 1.75, 2.6, -0.45)], 0.09, 6, 3)
    b.shine = dict(
        Primary=(0.3, 0.5),
        Secondary=(0.3, 0.48),
        Accent=(0.3, 0.42),
        Detail=(0.85, 0.38),
        Gold=(0.3, 0.42),
        Ivory=(0.1, 0.45),
        Copper=(0.9, 0.3),
        Foam=(0.3, 0.55),
        Red=(0.2, 0.4),
        Hardware=(0.6, 0.45),
    )
    chips(p, 30, 3, "Primary", 0.7)
    chips(p, 20, 4, "Secondary", 0.6)
    return b
