"""Junk seeker, "Mosquito". A petrol leaf blower turned into a dart gun: volute and fan behind, blower pipe and needle in front, a coil of flighted roofing nails under the pipe, a bug zapper lantern as its eye. The mech is at -x, the muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#f2660f",
    Secondary="#8e989e",
    Accent="#7b3fe0",
    Hardware="#17181b",
    Detail="#cdd4d8",
    Copper="#c87a3a",
    Red="#d0261f",
    Gold="#f3c11c",
    Ivory="#e9ecee",
)
# The fan and the coil of darts turn in the game.
MESHES = meshes({"Detail.LampA": [("fan", None)], "Detail.LampB": [("coil", None)]})
GLOW = "#7a58ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("JunkSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    YC, ZC, RI, TM, HW, PZ = -5.5, -1.0, 1.75, 1.15, 1.2, 1.32
    V3 = Vector

    def yz(a, r, x=0.0):
        return V3((x, YC + math.cos(a) * r, ZC + math.sin(a) * r))

    def T_(y):
        return Matrix.Translation((0, 0, PZ))

    def ang(q):
        return math.pi / 2 + (1 - q) * TAU * 0.93

    def thick(q):
        return 0.3 + (TM - 0.3) * q**0.8

    # ---- the volute: two plastic halves, a seam with screws, and the outlet that turns into a round spigot
    rows = []
    for k in range(49):
        q = k / 48
        a = ang(q)
        ro = RI + thick(q)
        rows.append(
            [
                tuple(yz(a, r, x))
                for r, x in (
                    (RI, -HW),
                    (ro - 0.42, -HW),
                    (ro - 0.12, -HW + 0.14),
                    (ro, -HW + 0.46),
                    (ro, HW - 0.46),
                    (ro - 0.12, HW - 0.14),
                    (ro - 0.42, HW),
                    (RI, HW),
                )
            ]
        )
    p.loft("Primary", F, rows)

    def superring(y, a, c, zc, e, n=28):
        return [
            (
                a * math.copysign(abs(math.cos(TAU * i / n)) ** (2 / e), math.cos(TAU * i / n)),
                y,
                zc + c * math.copysign(abs(math.sin(TAU * i / n)) ** (2 / e), math.sin(TAU * i / n)),
            )
            for i in range(n)
        ]

    p.loft(
        "Primary",
        F,
        [
            superring(YC + d, a, c, PZ, e)
            for d, a, c, e in ((0, HW, TM / 2, 7), (0.6, 1.2, 0.66, 5), (1.6, 1.08, 0.86, 3), (2.5, 0.98, 0.98, 2), (2.9, 0.98, 0.98, 2))
        ],
    )
    pipe(p, "Hardware", [yz(ang(q), RI + thick(q) + 0.02, 0) for q in [i / 40 for i in range(41)]], 0.15, 6, 1)
    for q in (0.06, 0.22, 0.38, 0.54, 0.7, 0.86):
        a = ang(q)
        e = V3((0, math.cos(a), math.sin(a)))
        c = yz(a, RI + thick(q) - 0.1)
        p.slab("Hardware", face(c - X_(0.36), (0, -math.sin(a), math.cos(a)), X, e), box(-0.3, 0, 0.3, 0.72, 0.12), 0.38, 0.06)
        p.bolt(face(c + e * 0.4, (0, -math.sin(a), math.cos(a)), X, e), 0, 0.36, 0, 0.16)
    # molded ribs on the outer face, and a rating plate
    for q in (0.2, 0.32, 0.44, 0.56, 0.68, 0.8, 0.92):
        a = ang(q)
        pipe(p, "Primary", [yz(a, RI + 0.12, HW + 0.01), yz(a, RI + thick(q) - 0.42, HW + 0.01)], 0.09, 6, 1)
    hoop_x = lambda q_, ch, x0, x1, r0, r1, n=40: spun(q_, ch, (x0, YC, ZC), (x1, YC, ZC), ring(r0, r1, abs(x1 - x0), 0.06), n)
    hoop_x(p, "Hardware", HW - 0.25, HW + 0.28, RI - 0.12, RI + 0.16)
    boltring(p, (HW + 0.28, YC, ZC), Y, Z, RI + 0.02, 8, 0.12, 0.2)
    # the back wall with the bearing to the mech
    spun(p, "Hardware", (-HW + 0.1, YC, ZC), (-HW - 0.15, YC, ZC), [(0, RI + 0.1), (1, RI - 0.1)], 40)
    lug(p, (-3.6, YC, ZC), (-HW - 0.1, YC, ZC), 1.55)
    for s in (1, -1):
        p.slab(
            "Hardware",
            frame((-HW - 0.75, YC - 0.3, ZC), Y, Z) if s > 0 else frame((-HW - 0.75, YC - 0.3, ZC), Y, Z),
            box(0, s * 1.2, 0.6, s * 2.3, 0.1) if s > 0 else box(0, -2.3, 0.6, -1.2, 0.1),
            0.6,
            0.08,
        )
    # the intake: curved guard spokes, and the pull starter in the middle
    for i in range(7):
        a = TAU * i / 7 + 0.2
        pipe(p, "Hardware", [yz(a, 0.9, HW + 0.34), yz(a + 0.28, 1.3, HW + 0.42), yz(a + 0.62, RI + 0.05, HW + 0.2)], 0.11, 6, 3)
    pipe(p, "Detail", [yz(TAU * i / 32, 1.33, HW + 0.42) for i in range(33)], 0.05, 5, 1)
    spun(p, "Hardware", (HW + 0.1, YC, ZC), (HW + 0.95, YC, ZC), [(0, 0.98), (0.45, 0.98), (0.52, 0.88), (0.85, 0.8), (1, 0.55)], 24)
    spun(p, "Primary", (HW + 0.92, YC, ZC), (HW + 1.12, YC, ZC), [(0, 0.56), (0.7, 0.52), (1, 0.3)], 20)
    p.bolt(frame((HW + 1.1, YC, ZC), Y, Z), 0, 0, 0, 0.17)
    for i in range(6):
        a = TAU * i / 6
        p.slab(
            "Secondary",
            face(yz(a, 0.68, HW + 0.82), (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a)), X),
            box(-0.08, -0.18, 0.08, 0.2, 0.04),
            0.12,
            0.02,
        )
    # the cord, out of its eye, down to a red T handle that rests in a clip
    pipe(p, "Ivory", [yz(-1.9, 0.8, HW + 0.7), V3((HW + 0.9, YC - 0.7, ZC - 1.2)), V3((HW + 0.75, YC - 1.7, ZC - 1.85))], 0.07, 6, 5)
    spun(
        p,
        "Red",
        (HW + 0.75, YC - 2.35, ZC - 1.65),
        (HW + 0.75, YC - 1.15, ZC - 2.1),
        [(0, 0.2), (0.1, 0.3), (0.35, 0.24), (0.5, 0.34), (0.65, 0.24), (0.9, 0.3), (1, 0.2)],
        10,
    )
    p.slab("Hardware", frame((HW - 0.1, YC - 1.95, ZC - 2.1), Y, Z), box(0, 0, 0.45, 0.45, 0.08), 0.75, 0.06)
    # ---- the fan behind the guard: eleven swept blades on a zinc disc
    fan = b.node("fan", (0, YC, ZC), None, 0.02)
    spun(fan, "Secondary", (-0.75, 0, 0), (-0.45, 0, 0), [(0, 1.62), (1, 1.62)], 32)
    spun(fan, "Accent", (-0.5, 0, 0), (0.85, 0, 0), [(0, 0.75), (0.6, 0.68), (1, 0.35)], 14)
    for i in range(11):
        a = TAU * i / 11
        pts = []
        wd = []
        for k in range(5):
            u = k / 4
            r = 0.6 + 1.04 * u
            an = a + 0.85 * u
            pts.append(V3((0.18, math.cos(an) * r, math.sin(an) * r)))
            wd.append(X_(1))
        fan.bent("Detail", pts, [1.15, 1.25, 1.3, 1.2, 1.05], 0.11, wd, 0.02)
    pipe(fan, "Secondary", [(0.75, math.cos(TAU * i / 36) * 1.62, math.sin(TAU * i / 36) * 1.62) for i in range(37)], 0.09, 6, 1)
    # ---- the little two stroke engine on top of the volute: finned cylinder, head, plug and lead
    ey, ez = -6.9, 1.15
    spun(p, "Secondary", (-0.1, ey, ez), (-0.1, ey - 0.35, ez + 1.9), [(0, 0.85), (1, 0.72)], 20)
    up_ = (V3((0, -0.35, 1.9))).normalized()
    fw = up_.cross(X_(1)).normalized()
    for k in range(6):
        o = V3((-0.1, ey, ez + 0)) + up_ * (0.45 + k * 0.25)
        p.slab(
            "Detail",
            frame(o, X, -fw if X_(1).cross(-fw).dot(up_) > 0 else fw),
            box(-1.2 + k * 0.05, -1.05 + k * 0.05, 1.2 - k * 0.05, 1.05 - k * 0.05, 0.35),
            0.1,
            0.02,
        )
    o = V3((-0.1, ey, ez)) + up_ * 1.95
    spun(p, "Hardware", o, o + up_ * 0.32, [(0, 0.8), (0.7, 0.75), (1, 0.5)], 14)
    spun(p, "Ivory", o + up_ * 0.3, o + up_ * 0.72, [(0, 0.2), (0.3, 0.26), (0.5, 0.18), (0.7, 0.25), (1, 0.16)], 10)
    spun(p, "Red", o + up_ * 0.68, o + up_ * 0.92, [(0, 0.3), (0.8, 0.3), (1, 0.18)], 10)
    pipe(
        p,
        "Red",
        [o + up_ * 0.85, o + up_ * 0.95 + V3((0.5, 0.5, 0)), V3((1.0, -5.5, 3.0)), V3((1.3, -4.4, 2.25)), V3((1.15, -3.9, 1.6))],
        0.11,
        7,
        5,
    )
    # muffler with a guard, and the exhaust stub that puffs
    spun(p, "Hardware", (-1.1, -8.55, 1.5), (1.0, -8.55, 1.5), [(0, 0.55), (0.06, 0.82), (0.94, 0.82), (1, 0.55)], 20)
    for x in (-0.65, -0.05, 0.55):
        spun(p, "Secondary", (x, -8.55, 1.5), (x + 0.2, -8.55, 1.5), ring(0.7, 0.94, 0.2, 0.04), 20)
    pipe(p, "Detail", [(0.45, -8.9, 2.0), (0.6, -9.45, 2.5), (0.65, -9.8, 3.05)], 0.26, 10, 4)
    spun(p, "Hardware", (0.63, -9.7, 2.9), (0.66, -9.95, 3.32), ring(0.2, 0.38, 0.5, 0.05), 12)
    b.spots["exhaust"] = [0.67, -10.0, 3.4]
    pipe(p, "Secondary", [(-0.1, -7.6, 1.7), (-0.2, -8.2, 1.9), (-0.2, -8.4, 1.5)], 0.28, 8, 3)
    # ---- the fuel tank under the back, white so that the level shows, with a black cap and primer bulb
    ty, tz = -7.6, -2.75
    p.slab(
        "Ivory",
        frame((-1.15, ty, tz), Y, Z),
        [(-1.75, -0.75), (-1.3, -1.15), (1.0, -1.15), (1.6, -0.6), (1.3, 0.35), (-0.5, 0.9), (-1.75, 0.55)],
        2.35,
        0.32,
    )
    for x in (-0.75, 0.55):
        p.bent(
            "Hardware",
            [
                V3((x, ty - 1.86, tz + 0.7)),
                V3((x, ty - 1.86, tz - 0.7)),
                V3((x, ty - 1.3, tz - 1.25)),
                V3((x, ty + 1.0, tz - 1.25)),
                V3((x, ty + 1.72, tz - 0.6)),
                V3((x, ty + 1.45, tz + 0.5)),
            ],
            [0.3] * 6,
            0.12,
            X,
            0.02,
        )
    spun(p, "Hardware", (1.1, ty - 0.5, tz - 0.1), (1.6, ty - 0.5, tz - 0.1), [(0, 0.45), (0.3, 0.55), (1, 0.5)], 10)
    spun(p, "Red", (1.55, ty - 0.5, tz - 0.1), (1.75, ty - 0.5, tz - 0.1), [(0, 0.2), (1, 0.14)], 8)
    p.ball("Accent", (1.15, ty + 0.65, tz - 0.25), 0.3, 14)
    pipe(p, "Gold", [(1.1, ty + 0.65, tz - 0.25), (0.6, ty + 1.3, tz + 0.9), (-1.45, -7.3, -0.6), (-1.0, -7.1, 1.6)], 0.11, 6, 5)
    # ---- the pipe: a ribbed elbow, the long orange tube, clamps, a reducer and the needle
    AX = Matrix.Translation((0, 0, PZ))
    for k in range(8):
        y = -2.75 + k * 0.3
        hoop(p, "Hardware", y, y + 0.2, 0.7, 1.14 - (k % 2) * 0.02, 0.08, 28, AX)
    tube(p, "Hardware", [(-2.8, 0.7), (-2.8, 0.92), (-0.2, 0.92), (-0.2, 0.7)], 28, AX)

    def clamp_(y, r):
        hoop(p, "Secondary", y, y + 0.45, r - 0.12, r + 0.15, 0.05, 28, AX)
        p.slab(
            "Secondary", frame((r - 0.02, y + 0.02, PZ - 0.3), X, Z), box(0, 0, 0.42, 0.6, 0.08), -0.4 if False else 0.4, 0.05
        ) if False else None
        for s in (1, -1):
            p.slab("Hardware", frame((-0.34, y + 0.05, PZ + s * (r + 0.2)), X, Y), box(0, 0, 0.68, 0.36, 0.06), 0.22, 0.04)
            p.bolt(face((0, y + 0.23, PZ + s * (r + 0.42)), X, Y, (0, 0, s)), 0, 0, 0, 0.14)

    tube(p, "Primary", [(-0.4, 0.75), (-0.4, 1.04), (5.6, 0.86), (5.6, 0.62)], 32, AX)
    clamp_(-0.45, 1.06)
    clamp_(2.0, 0.98)
    clamp_(5.2, 0.9)
    for a in (0.55, math.pi - 0.55, math.pi + 0.9, TAU - 0.9):  # molded ribs along the tube
        r = lambda y: 1.04 - 0.18 * (y + 0.4) / 6
        pipe(p, "Primary", [(math.cos(a) * r(y), y, PZ + math.sin(a) * r(y)) for y in (0.1, 1.0, 1.9)], 0.09, 6, 1)
        pipe(p, "Primary", [(math.cos(a) * r(y), y, PZ + math.sin(a) * r(y)) for y in (2.6, 3.8, 5.1)], 0.09, 6, 1)
    stripes(p, face((0.9, 3.6, PZ + 0.0), Y, Z, X), 1.9, 0.55, 5, "Ivory", "Hardware")
    label(p, face((0, 3.7, PZ + 0.93), X, Y, Z), 1.0, 1.6, "Gold", 4, 5)
    tube(p, "Hardware", [(5.55, 0.4), (5.55, 0.95), (5.9, 0.95), (6.6, 0.55), (6.6, 0.3)], 24, AX)
    for y, r0, r1 in ((6.6, 0.5, 0.5), (7.0, 0.34, 0.34)):
        hoop(p, "Secondary", y, y + 0.35, 0.2, r0, 0.05, 16, AX)
    tube(p, "Detail", [(6.5, 0.1), (6.5, 0.4), (8.2, 0.38), (8.35, 0.28), (9.6, 0.23), (10.0, 0.05), (9.95, 0.03)], 14, AX)
    for y in (6.95, 7.45):
        hoop(p, "Hardware", y, y + 0.2, 0.2, 0.62, 0.05, 14, AX)
    for y in (7.9, 8.6):
        hoop(p, "Accent", y, y + 0.18, 0.18, 0.4, 0.04, 14, AX)
    for s in (1, -1):
        pipe(p, "Secondary", [(0, 5.75, PZ + s * 0.82), (0, 7.0, PZ + s * 0.62), (0, 8.0, PZ + s * 0.3)], 0.09, 6, 3)
    # ---- the dart coil under the pipe: roofing nails on two wires in a spiral, each with a bright flight
    CX, CY, CZ = 0.1, 0.55, -1.75
    coil_ = b.node("coil", (CX, CY, CZ), None, 0.015)
    N = 27
    for i in range(N):
        u = i / N
        a = i * 0.52
        r = 1.02 + 0.62 * u**1.0
        a = sum(0.40 / (1.02 + 0.62 * k / N) for k in range(i))
        c = V3((math.cos(a) * r, 0, math.sin(a) * r))
        spun(coil_, "Detail", c + yv(-1.3), c + yv(1.85), [(0, 0.1), (0.86, 0.1), (0.87, 0.15), (1, 0.01)], 7)
        spun(coil_, "Secondary", c + yv(-1.45), c + yv(-1.3), [(0, 0.2), (1, 0.2)], 9)
        col = ("Primary", "Accent", "Ivory")[i % 3]
        e = V3((math.cos(a), 0, math.sin(a)))
        t = V3((-math.sin(a), 0, math.cos(a)))
        for d in (e, t):
            coil_.slab(
                col, frame(c + yv(-1.15), Y, d), [(0, -0.08), (0.25, -0.3), (0.95, -0.08), (0.95, 0.08), (0.25, 0.3), (0, 0.08)], 0.06, 0.01
            )
    for y in (-0.1, 0.9):
        pts = []
        for i in range(N * 3 + 1):
            s = i / 3
            a = sum(0.40 / (1.02 + 0.62 * k / N) for k in range(int(s))) + (s - int(s)) * 0.40 / (1.02 + 0.62 * int(s) / N)
            r = 1.02 + 0.62 * s / N
            pts.append((math.cos(a) * r, y, math.sin(a) * r))
        pipe(coil_, "Copper", pts, 0.045, 5, 1)
    spun(coil_, "Accent", (0, -1.7, 0), (0, -1.2, 0), [(0, 0.35), (0.3, 0.55), (1, 0.55)], 12)
    spun(coil_, "Hardware", (0, -1.3, 0), (0, 1.5, 0), [(0, 0.3), (1, 0.3)], 8)
    # its carrier: a black back plate with a rim, a front spider, and the feed chute that leads into the pipe
    spun(p, "Hardware", (CX, CY - 1.95, CZ), (CX, CY - 1.7, CZ), [(0, 1.55), (0.5, 1.95), (1, 1.9)], 32)
    for i in range(3):
        a = TAU * i / 3 - 0.5
        p.bent(
            "Hardware",
            [
                V3((CX, CY + 1.55, CZ)),
                V3((CX + math.cos(a) * 1.0, CY + 1.65, CZ + math.sin(a) * 1.0)),
                V3((CX + math.cos(a) * 1.9, CY + 1.5, CZ + math.sin(a) * 1.9)),
            ],
            [0.34, 0.3, 0.26],
            0.14,
            Y,
            0.02,
        ) if False else pipe(
            p,
            "Secondary",
            [
                (CX, CY + 1.62, CZ),
                (CX + math.cos(a) * 1.0, CY + 1.72, CZ + math.sin(a) * 1.0),
                (CX + math.cos(a) * 1.92, CY + 1.45, CZ + math.sin(a) * 1.92),
                (CX + math.cos(a) * 1.98, CY - 1.75, CZ + math.sin(a) * 1.98),
            ],
            0.11,
            6,
            3,
        )
    spun(p, "Hardware", (CX, CY + 1.55, CZ), (CX, CY + 1.95, CZ), [(0, 0.4), (1, 0.28)], 10)
    pipe(p, "Secondary", [(CX + 0.1, CY + 0.7, CZ + 1.75), (0.3, CY + 1.6, 0.1), (0.05, CY + 2.0, 0.8)], 0.36, 8, 4)
    for s in (1, -1):
        pipe(p, "Hardware", [(s * 0.6, -3.3, ZC + 2.0), (s * 1.0, -2.0, -0.3), (CX + s * 0.7, CY - 1.85, CZ + 1.2)], 0.2, 8, 4)
    pipe(p, "Hardware", [(-0.9, -6.0, -2.9), (-0.9, -3.0, -3.4), (-0.6, CY - 1.85, CZ - 0.9)], 0.24, 8, 4)
    # ---- the eye: a bug zapper lantern beside the muzzle end, on a short turntable. Seen from above, below and the side
    LX, LY, LZ = 2.25, 4.45, 0.55
    pipe(p, "Hardware", [(0.6, 3.0, PZ - 0.7), (1.4, 3.6, LZ - 1.0), (LX, LY, LZ - 2.55)], 0.3, 8, 5)
    pipe(p, "Hardware", [(0.6, 5.2, PZ + 0.6), (1.3, 4.9, LZ + 2.3), (LX, LY, LZ + 2.75)], 0.2, 8, 5)
    spun(p, "Secondary", (LX, LY, LZ - 2.85), (LX, LY, LZ - 2.45), [(0, 0.4), (0.3, 0.75), (1, 0.75)], 16)
    eye = b.node("eye", (LX, LY, LZ), None, 0.02)
    for s in (1, -1):
        spun(eye, "Hardware", (0, 0, s * 1.55), (0, 0, s * 2.1), [(0, 1.55), (0.35, 1.62), (0.55, 1.42), (1, 1.15)], 28)
        spun(eye, "Primary", (0, 0, s * 2.05), (0, 0, s * 2.5), [(0, 1.22), (0.5, 1.0), (1, 0.5)], 28)
        spun(eye, "Secondary", (0, 0, s * 2.45), (0, 0, s * 2.7), [(0, 0.48), (1, 0.34)], 10)
        spun(eye, "Accent", (0, 0, s * 1.5), (0, 0, s * 1.72), ring(1.3, 1.72, 0.22, 0.05), 32)
        boltring(eye, (0, 0, s * 2.12), X, V3((0, s, 0)), 1.28, 6, 0.11)
    for i in range(14):
        a = TAU * i / 14
        pipe(eye, "Detail", [(math.cos(a) * 1.48, math.sin(a) * 1.48, -1.55), (math.cos(a) * 1.48, math.sin(a) * 1.48, 1.55)], 0.045, 5, 1)
    for z in (-0.9, -0.3, 0.3, 0.9):
        pipe(eye, "Detail", [(math.cos(TAU * i / 28) * 1.5, math.sin(TAU * i / 28) * 1.5, z) for i in range(29)], 0.045, 5, 1)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        pipe(eye, "Hardware", [(math.cos(a) * 1.56, math.sin(a) * 1.56, -1.55), (math.cos(a) * 1.56, math.sin(a) * 1.56, 1.55)], 0.12, 6, 1)
    spun(eye, "Hardware", (0, 0, -1.55), (0, 0, 1.55), [(0, 0.36), (1, 0.36)], 12)
    for k in range(9):
        spun(eye, "Copper", (0, 0, -1.15 + k * 0.28), (0, 0, -1.01 + k * 0.28), [(0, 0.46), (1, 0.46)], 12)
    for z in (-1.4, 1.4):
        spun(eye, "Hardware", (0, 0, z - 0.14), (0, 0, z + 0.14), [(0, 0.95), (1, 0.95)], 16)
    for i in range(4):
        a = TAU * i / 4 + 0.2
        spun(
            eye,
            "Glow",
            (math.cos(a) * 0.66, math.sin(a) * 0.7, -1.28),
            (math.cos(a) * 0.7, math.sin(a) * 0.7, 1.28),
            [(0, 0.08), (0.04, 0.15), (0.96, 0.15), (1, 0.08)],
            10,
        )
    # feelers: two wire antennae with bristles, forward from the caps
    for s in (1, -1):
        path = [V3((0.35, 0.9, s * 2.3)), V3((0.75, 2.4, s * 3.0)), V3((1.2, 4.3, s * 2.85))]
        P_ = pipe(eye, "Hardware", path, lambda t: 0.11 - 0.06 * t, 6, 8)
        for k in range(3, len(P_) - 1, 2):
            d = (P_[k + 1] - P_[k - 1]).normalized()
            u = d.cross(X_(1)).normalized()
            v = d.cross(u)
            for w in (u, -u, v, -v):
                pipe(eye, "Accent" if k % 4 else "Detail", [P_[k], P_[k] + w * 0.34 + d * 0.2], 0.025, 4, 1)
        p_ = P_[-1]
        eye.ball("Primary", tuple(p_), 0.16, 10)
    b.spots["eye"] = [LX, LY, LZ]
    b.spots["tip"] = [0, 10.0, PZ]
    b.spots["coil"] = [CX, CY, CZ]
    # the high voltage box and its coiled lead to the lantern
    p.slab("Accent", face((1.0, 1.4, PZ), Y, Z, X), box(-0.7, -0.6, 0.7, 0.6, 0.15), 0.55, 0.1)
    p.slab("Hardware", face((1.55, 1.4, PZ), Y, Z, X), box(-0.5, -0.42, 0.5, 0.42, 0.08), 0.12, 0.03)
    label(p, face((1.65, 1.4, PZ), Y, Z, X), 0.8, 0.55, "Gold", 2, 9)
    coil(p, "Hardware", (1.3, 2.1, PZ + 0.2), (1.6, 3.5, LZ + 2.1), 0.2, 8, 0.07, 5, 10)
    pipe(p, "Red", [(1.2, 0.75, PZ), (1.45, -0.6, PZ + 0.65), (0.9, -2.2, PZ + 1.25), (0.2, -3.8, 2.0), (-0.3, -6.0, 2.3)], 0.11, 6, 5)
    b.shine = dict(
        Primary=(0.15, 0.34),
        Secondary=(0.75, 0.38),
        Accent=(0.25, 0.34),
        Hardware=(0.35, 0.48),
        Detail=(0.9, 0.22),
        Ivory=(0.05, 0.35),
        Copper=(0.95, 0.3),
        Red=(0.2, 0.35),
        Gold=(0.3, 0.45),
    )
    chips(p, 22, 3, "Primary", 0.7)
    b.round = (0, 1, 2)
    return b
