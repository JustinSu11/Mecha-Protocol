"""Warlord drone, "War Hawk". A nine cylinder radial engine that kept flying. y forward"""

from kit.specials import *  # noqa: F403

GRADE = "Warlord"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 3.2, -5.0)
PAINTS = dict(
    Primary="#47512c",
    Secondary="#41453f",
    Accent="#c29436",
    Hardware="#141514",
    Detail="#a5a49c",
    Ivory="#e6dbb8",
    Foam="#e6dbb8",
    Red="#9e140f",
    Gold="#efb519",
    Copper="#b87438",
)
# The propeller has a mesh of its own, so that the game can turn it.
MESHES = {
    "Accent.Fan": [("prop", None), ("keepprop", None)],
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory", "Foam"))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware", "Rock", "Void", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#6cae52"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("WarlordDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V_ = Vector
    rr = random.Random(5)
    p.bevel = 0
    E = lambda a: V_((math.cos(a), 0, math.sin(a)))
    T_ = lambda a: V_((-math.sin(a), 0, math.cos(a)))
    Yv = V_((0, 1, 0))
    P = lambda a, r, y: E(a) * r + V_((0, y, 0))
    CY = -1.15
    AC = [math.pi / 2 + TAU * i / 9 for i in range(9)]
    # ---- crankcase: a drum in two halves with a bolted seam, and the nose case in front
    spun(p, "Primary", yv(-2.5), yv(0.1), [(0, 1.45), (0.08, 1.75), (0.92, 1.75), (1, 1.45)], 18)
    for y in (-2.35, -1.15, -0.05):
        spun(p, "Secondary", yv(y - 0.09), yv(y + 0.09), ring(1.5, 1.92, 0.18, 0.04), 36)
    boltring(p, yv(-0.0 + 0.05), X, Z, 1.62, 18, 0.11, 0, "Accent")
    spun(p, "Secondary", yv(0.1), yv(1.9), [(0, 1.6), (0.3, 1.5), (0.7, 1.0), (1, 0.82)], 24)
    spun(p, "Accent", yv(1.85), yv(2.15), ring(0.55, 0.98, 0.3, 0.06), 24)
    spun(p, "Detail", yv(1.9), yv(3.6), [(0, 0.42), (1, 0.38)], 14)
    boltring(p, yv(0.45), X, Z, 1.43, 9, 0.12, TAU / 18, "Accent")
    for i in range(9):
        a = AC[i] + TAU / 18
        p.bent("Secondary", [P(a, 1.45, 0.35), P(a, 1.05, 1.5)], [0.18, 0.14], 0.34, T_(a), 0.03)
    # the ignition ring and its red leads
    p.loop("Hardware", [P(TAU * i / 36, 1.72, 0.5) for i in range(36)], 0.2, 8)

    # ---- nine cylinders
    FIRES = []

    def cyl(i):
        a = AC[i]
        e, t = E(a), T_(a)
        at = lambda r, y=CY, s=0: e * r + V_((0, y, 0)) + t * s
        spun(p, "Hardware", at(1.6), at(3.55), [(0, 0.78), (0.1, 0.78), (0.12, 0.6), (1, 0.6)], 16)
        spun(p, "Accent", at(1.68), at(1.9), ring(0.55, 0.9, 0.22, 0.04), 16)
        for k in range(8):
            r = 2.02 + k * 0.19
            w = 0.9 + 0.025 * k
            spun(p, "Secondary", at(r), at(r + 0.075), [(0, w - 0.05), (0.5, w), (1, w - 0.05)], 20)
        # head: a deeper set of fins, cut square at the front and back
        spun(p, "Hardware", at(3.55), at(4.35), [(0, 0.72), (1, 0.66)], 12)
        for k in range(5):
            r = 3.58 + k * 0.17
            w = 1.07 - 0.03 * k
            p.slab(
                "Primary",
                frame(at(r), t, Yv) if t.cross(Yv).dot(e) > 0 else frame(at(r), -t, Yv),
                box(-w, -w * 0.94, w, w * 0.94, 0.42),
                0.075,
                0.02,
            )
        spun(p, "Secondary", at(4.4), at(4.68), [(0, 0.7), (0.5, 0.66), (1, 0.4)], 12)
        for s in (1, -1):  # rocker boxes with covers
            y = CY + s * 0.5
            spun(p, "Accent", at(4.3, y, -0.5), at(4.3, y, 0.5), [(0, 0.18), (0.12, 0.3), (0.88, 0.3), (1, 0.18)], 10)
            p.bolt(frame(at(4.62, y), t, Yv) if t.cross(Yv).dot(e) > 0 else frame(at(4.62, y), -t, Yv), 0, 0, -0.05, 0.14)
        # pushrod tubes from the nose case to the front rocker
        for s in (0.3, -0.3):
            pipe(p, "Detail", [at(1.55, 0.3, s), at(4.25, CY + 0.68, s * 1.25)], 0.095, 6, 1)
            spun(p, "Hardware", at(1.55, 0.3, s), at(1.95, 0.12, s * 1.04), [(0, 0.17), (1, 0.15)], 8)
        pipe(p, "Red", [P(a - 0.2, 1.72, 0.5), at(2.3, 0.25, -0.5), at(3.3, -0.3, -0.72), at(3.85, CY + 0.5, -0.9)], 0.07, 5, 4)
        spun(p, "Ivory", at(3.85, CY + 0.45, -0.82), at(3.85, CY + 0.8, -1.02), [(0, 0.13), (0.5, 0.15), (1, 0.09)], 8)
        # exhaust stub: out of the back of the head, curving down the airstream, slotted so the fire shows
        q0 = at(3.45, CY - 0.7, 0.35)
        q1 = at(3.75, CY - 1.3, 0.55)
        q2 = at(3.8, CY - 2.0, 0.6)
        q3 = at(3.75, -4.0, 0.6)
        pipe(p, "Copper", [q0, q1, q2], 0.3, 9, 4)
        d = (q3 - q2).normalized()
        spun(p, "Hardware", q2 - d * 0.1, q2 + d * 0.3, ring(0.2, 0.44, 0.4, 0.05), 12)
        spun(p, "Hardware", q3 - d * 0.15, q3 + d * 0.35, ring(0.3, 0.46, 0.5, 0.07), 12)
        side = d.orthogonal().normalized()
        up = d.cross(side)
        for k in range(6):
            u = TAU * k / 6 + 0.3
            off = (side * math.cos(u) + up * math.sin(u)) * 0.37
            pipe(p, "Hardware", [q2 + off, q3 + off], 0.07, 4, 1)
        g = b.node("fire%d" % i)
        FIRES.append(g)
        spun(g, "Glow", q2 + d * 0.2, q3 + d * 0.05, [(0, 0.24), (0.5, 0.29), (1, 0.27)], 10)
        for s in (1, -1):
            spun(g, "Glow", at(1.97, CY, 0), at(2.0, CY, 0), [(0, 0.01), (1, 0.01)], 3) if False else None
        spun(g, "Glow", at(3.5), at(3.57), ring(0.6, 0.86, 0.07, 0.01), 20)
        b.spots.setdefault("stubs", []).append([list(q3 + d * 0.35), list(d)])

    for i in range(9):
        cyl(i)
    # ---- the cowling
    CW = [(-0.15, 4.72), (0.35, 4.98), (1.6, 4.98), (2.35, 4.72), (2.75, 4.38)]

    def rc(y):
        for (y0, r0), (y1, r1) in zip(CW, CW[1:]):
            if y <= y1:
                return r0 + (r1 - r0) * max(0, (y - y0) / (y1 - y0))
        return CW[-1][1]

    tube(p, "Primary", [(y, r) for y, r in CW] + [(2.95, 4.2), (2.75, 4.02), (2.3, 4.25), (-0.15, 4.5)], 54)
    tube(p, "Accent", [(2.68, 4.3), (2.82, 4.52), (3.04, 4.3), (2.9, 4.08)], 54)
    S = lambda a, y, o=0.0: P(a, rc(y) + o, y)

    def surf(ch, a0f, a1f, y0, y1, o, th=0.1, ny=8, na=6):
        """A raised patch on the cowling between two lines of angle, each a function of y."""
        rings = []
        for k in range(ny + 1):
            y = y0 + (y1 - y0) * k / ny
            a0, a1 = a0f(y), a1f(y)
            A = [a0 + (a1 - a0) * j / na for j in range(na + 1)]
            rings.append([tuple(S(a, y, o)) for a in A] + [tuple(S(a, y, o - th)) for a in reversed(A)])
        p.loft(ch, F, rings)

    # The model that every mech carries keeps the teeth and the eyes whole.
    face_ = b.node("keep", soft=0)

    def tooth(a_base, y0, y1, a_tip, ytip, h=0.26):
        b0, b1, tip = (a_base(y0), y0), (a_base(y1), y1), (a_tip, ytip)
        lo = [S(a, y, 0.08) for a, y in (b0, b1, tip)]
        hi = [S(b0[0], b0[1], h), S(b1[0], b1[1], h), S(tip[0], tip[1], h + 0.08)]
        mid = sum(hi, V_()) / 3
        hi2 = [x.lerp(mid, 0.22) + x.normalized() * 0.06 for x in hi]
        face_.loft("Foam", F, [[tuple(v) for v in lo], [tuple(v) for v in hi], [tuple(v) for v in hi2]])

    D = math.pi / 180
    for s in (1, -1):  # one jaw on each flank, the corner of the mouth to the rear
        C = lambda y: -24 * D - 4 * D * (y - 0.2)
        H = lambda y: (3 + 31 * ((y - 0.2) / 2.55) ** 0.8) * D
        mir = (lambda a: a) if s > 0 else (lambda a: math.pi - a)
        up = lambda y, mir=mir: mir(C(y) + H(y))
        lo = lambda y, mir=mir: mir(C(y) - H(y))
        surf("Red", lo, up, 0.2, 2.72, 0.1, 0.14, 10, 8)
        surf("Hardware", lambda y, mir=mir: mir(C(y) - H(y) * 0.42), lambda y, mir=mir: mir(C(y) + H(y) * 0.42), 0.5, 2.75, 0.14, 0.1, 8, 4)
        for ln, ch, r in ((up, "Ivory", 0.09), (lo, "Ivory", 0.09)):
            pipe(p, ch, [S(ln(0.2 + 2.55 * k / 12), 0.2 + 2.55 * k / 12, 0.17) for k in range(13)], r, 5, 1)
        for k in range(6):
            y0 = 0.55 + k * 0.37
            y1 = y0 + 0.36
            ym = y0 + 0.2
            big = 1.0 if k not in (4,) else 1.3
            tooth(up, y0, y1, mir(C(ym) + H(ym) * (1 - 0.82 * big)), ym + 0.05)
            tooth(lo, y0 + 0.17, min(2.74, y1 + 0.17), mir(C(ym + 0.17) - H(ym + 0.17) * (1 - 0.78)), min(2.74, ym + 0.2))
        # the eye: white, a red rim, a gold iris with a slit, a heavy brow
        f = face(S(mir(27 * D), 1.55, 0.06), T_(mir(27 * D)), Yv, E(mir(27 * D)))
        M = lambda pts, k=1.0: [S(mir((27 + z) * D), 1.55 + y, k) for y, z in pts]

        def eyeplate(ch, pts, h):
            face_.loft(ch, F, [[tuple(v) for v in M(pts, 0.03)], [tuple(v) for v in M(pts, h)]])

        eyeplate("Red", [(-0.85, -1), (-0.2, -8), (0.7, -6), (0.98, 4), (0.2, 8), (-0.6, 5)], 0.13)
        eyeplate("Ivory", [(-0.65, 0), (-0.15, -5.6), (0.55, -4.2), (0.75, 3), (0.15, 5.6), (-0.4, 3.4)], 0.19)
        eyeplate("Gold", [(0.0, -3.8), (0.45, -2.2), (0.45, 2.2), (0.0, 3.8), (-0.3, 2), (-0.3, -2)], 0.24)
        eyeplate("Hardware", [(0.12, -3), (0.26, 0), (0.12, 3), (-0.02, 0)], 0.28)
        eyeplate("Hardware", [(-1.0, 3), (-0.9, 7), (1.05, 12), (1.15, 8)], 0.34)
        # panel seams, hatches and rivets on the back of the cowling
    for k in range(9):
        a = AC[k] + TAU / 18
        if not (-70 < ((a / D + 180) % 360 - 180) < 40 or 140 < (a / D) % 360 < 250):
            pipe(p, "Hardware", [S(a, y, 0.03) for y, r in CW], 0.08, 4, 1)
            for y in (0.5, 1.0, 1.5, 2.0):
                for da in (-0.05, 0.05):
                    spun(p, "Accent", S(a + da, y, -0.02), S(a + da, y, 0.09), [(0, 0.09), (1, 0.05)], 6)
    for a in (60 * D, 120 * D, 90 * D):
        f = face(S(a, 1.1, 0.02), T_(a), Yv, E(a))
        if a == 90 * D:
            stripes(p, f, 1.5, 0.6, 5)
        else:
            p.vent(f, 1.15, 1.15, 5)
    for a in (-90 * D, -112 * D, -68 * D):
        p.vent(face(S(a, 1.2, 0.01), T_(a), Yv, E(a)), 1.2, 1.5, 6)
    for y in (0.05, 2.3):
        p.loop("Secondary", [S(TAU * i / 54, y, 0.05) for i in range(54)], 0.1, 6)

    # the jaws round the front opening: red gums, fangs above and below
    def gum(a0, a1, n=24):
        A = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
        pipe(p, "Red", [P(a * D, 4.22, 2.9) for a in A], 0.24, 7, 1)

    gum(188, 352)
    gum(48, 132)
    for k in range(13):
        a = (196 + k * 12.3) * D
        L = 1.5 if k in (2, 10) else (0.95 if k % 2 == 0 else 0.72)
        e = E(a)
        c0 = P(a, 4.2, 2.96)
        p.horn("Ivory", [c0, c0 - e * L * 0.55 + V_((0, 0.2, 0)), c0 - e * L + V_((0, 0.16, 0))], [0.27, 0.16, 0.02], 6)
    for k in range(7):
        a = (57 + k * 11) * D
        L = 1.0 if k in (1, 5) else 0.5
        e = E(a)
        c0 = P(a, 4.2, 2.96)
        p.horn("Ivory", [c0, c0 - e * L * 0.55 + V_((0, 0.16, 0)), c0 - e * L + V_((0, 0.14, 0))], [0.2, 0.12, 0.02], 6)
    # ---- the beast collar: a black iron band with spikes, brass studs and hanging chains
    tube(p, "Hardware", [(-0.62, 4.62), (-0.62, 5.08), (-0.45, 5.2), (0.05, 5.2), (0.2, 5.04), (0.2, 4.8), (-0.3, 4.62)], 54)
    for y in (-0.55, 0.12):
        p.loop("Accent", [P(TAU * i / 54, 5.14, y) for i in range(54)], 0.09, 6)
    for i in range(12):
        a = TAU * i / 12 + TAU / 24
        e = E(a)
        c0 = P(a, 5.12, -0.2)
        spun(p, "Accent", c0, c0 + e * 0.22, [(0, 0.42), (1, 0.36)], 10)
        spun(p, "Detail", c0 + e * 0.2, c0 + e * 0.92, [(0, 0.29), (0.35, 0.2), (1, 0.012)], 8)
        for da in (-0.13, 0.13):
            q = P(a + da, 5.16, -0.2)
            spun(p, "Accent", q, q + E(a + da) * 0.16, [(0, 0.15), (1, 0.07)], 8)

    # the chains only show close up, so the teeth keep their triangles on the model every mech carries
    links = b.node("links", ornament=True)

    def chain(pts, r=0.27):
        path = [V_(x) for x in pts]
        n = len(path)
        for k in range(n - 1):
            u = path[k + 1] - path[k]
            mid = (path[k] + path[k + 1]) / 2
            u.normalize()
            v = u.orthogonal().normalized() if k % 2 == 0 else u.cross(u.orthogonal()).normalized()
            links.loop(
                "Detail", [mid + u * math.cos(TAU * i / 10) * r + v * math.sin(TAU * i / 10) * r * 0.62 for i in range(10)], 0.075, 5
            )

    for a0, a1, sag in ((200, 250, 0.75), (250, 290, 0.5), (290, 340, 0.75)):
        A, B = P(a0 * D, 5.2, -0.2), P(a1 * D, 5.2, -0.2)
        n = 9
        chain(
            [
                A.lerp(B, k / n)
                + V_((0, -0.1, 0))
                + (A.lerp(B, k / n)).normalized() * 0.0
                + V_((0, 0, -sag * math.sin(math.pi * k / n)))
                + V_(((A.lerp(B, k / n)).x * 0.06 * math.sin(math.pi * k / n), 0, (A.lerp(B, k / n)).z * 0.08 * math.sin(math.pi * k / n)))
                for k in range(n + 1)
            ],
            0.25,
        )
    # ---- the back: accessory case, carburettor, magnetos, oil tank and a tail fin
    spun(p, "Secondary", yv(-3.6), yv(-2.5), [(0, 1.3), (0.15, 1.62), (0.85, 1.62), (1, 1.4)], 9)
    boltring(p, yv(-3.62), X, Z, 1.2, 9, 0.13, 0, "Accent")
    spun(p, "Primary", yv(-5.1), yv(-3.6), [(0, 0.45), (0.2, 0.95), (0.55, 1.1), (1, 1.1)], 20)
    spun(p, "Accent", yv(-5.45), yv(-5.05), [(0, 0.25), (0.5, 0.55), (1, 0.5)], 14)
    for y in (-4.55, -4.0):
        spun(p, "Hardware", yv(y - 0.09), yv(y + 0.09), ring(1.0, 1.22, 0.18, 0.04), 24)
    for s in (1, -1):
        spun(p, "Hardware", (s * 0.95, -3.3, 1.05), (s * 0.95, -4.6, 1.05), [(0, 0.42), (0.6, 0.5), (0.65, 0.36), (1, 0.3)], 12)
        spun(p, "Red", (s * 0.95, -4.55, 1.05), (s * 0.95, -4.85, 1.05), [(0, 0.26), (1, 0.16)], 10)
        pipe(
            p,
            "Red",
            [(s * 0.95, -4.8, 1.05), (s * 1.4, -4.3, 1.7), (s * 1.1, -2.4, 2.0), (s * 0.9, -0.6, 1.9), (s * 0.9, 0.4, 1.55)],
            0.09,
            6,
            4,
        )
        pipe(p, "Copper", [(s * 0.6, -4.6, -0.7), (s * 1.3, -4.4, -1.5), (s * 1.4, -2.9, -1.9), (s * 0.9, -2.0, -1.6)], 0.15, 7, 4)
    spun(p, "Accent", (-0.95, -3.9, -1.55), (0.95, -3.9, -1.55), [(0, 0.35), (0.12, 0.62), (0.88, 0.62), (1, 0.35)], 14)
    for x in (-0.5, 0.5):
        spun(p, "Hardware", (x - 0.09, -3.9, -1.55), (x + 0.09, -3.9, -1.55), ring(0.55, 0.7, 0.18, 0.03), 14)
    # ---- the engine and cowl drawn in toward the shaft, so wings, propeller and gun stand clear of the drum
    K = 0.72
    for q_ in [p, face_] + FIRES + [links]:
        for bm in q_.mesh.values():
            for v in bm.verts:
                v.co.x *= K
                v.co.z *= K
    for st in b.spots["stubs"]:
        st[0] = [st[0][0] * K, st[0][1], st[0][2] * K]
    # ---- tail: a tall fin with a red flash, and two tailplanes
    p.slab("Primary", frame((0.14, -3.0, 0.9), (0, -1, 0), (0, 0, 1)), [(0, 0), (2.2, 0), (2.45, 4.3), (1.45, 4.3)], 0.28, 0.08)
    for x in (0.2, -0.14):
        p.slab("Red", frame((x, -3.0, 0.9), (0, -1, 0), (0, 0, 1)), [(1.25, 3.2), (2.35, 3.2), (2.4, 4.0), (1.55, 4.0)], 0.06, 0.01)
    pipe(p, "Accent", [(0, -3.0, 0.95), (0, -4.45, 5.2)], 0.15, 7, 1)
    for s in (1, -1):
        p.bent("Primary", [(s * 0.8, -4.2, -0.2), (s * 2.6, -4.5, 0.1), (s * 4.0, -4.9, 0.45)], [1.3, 0.95, 0.5], 0.26, Yv)
        p.bent("Red", [(s * 3.3, -4.7, 0.29), (s * 4.05, -4.91, 0.48)], [0.68, 0.5], 0.3, Yv)
    # ---- hawk wings: a steep V from behind the cowl, the chord pitched so they show from ahead, ending in spread feather fingers
    TILT = 0.6
    for s in (1, -1):

        def ws(x, y0, y1, th, z):
            zz = lambda y: z + (y + 1.6) * TILT
            return [
                (x * s, y0, zz(y0)),
                (x * s, y0 - 0.5, zz(y0 - 0.5) + th),
                (x * s, y1 + 0.6, zz(y1 + 0.6) + th * 0.6),
                (x * s, y1, zz(y1)),
                (x * s, y1 + 0.6, zz(y1 + 0.6) - th * 0.6),
                (x * s, y0 - 0.5, zz(y0 - 0.5) - th),
            ]

        p.loft("Primary", F, [ws(0.9, 0.15, -3.3, 0.55, 0.2), ws(3.2, 0.2, -3.4, 0.46, 1.75), ws(4.6, -0.4, -3.45, 0.34, 2.7)])
        pipe(p, "Accent", [(s * 1.0, 0.17, 1.26), (s * 3.2, 0.22, 2.84), (s * 4.6, -0.38, 3.43), (s * 5.6, -1.1, 4.3)], 0.2, 7, 1)
        for k, (y, dz, w) in enumerate(((-1.0, 0.5, 0.85), (-1.75, 0.2, 0.85), (-2.5, -0.1, 0.8), (-3.15, -0.4, 0.7))):
            zb = (y + 1.6) * TILT
            wd = V_((0, 1, TILT))
            p.bent(
                "Primary" if k % 2 == 0 else "Secondary",
                [(s * 4.3, y, 2.5 + zb), (s * 5.1, y - 0.2, 3.1 + zb + dz * 0.6), (s * 5.82, y - 0.6, 3.55 + zb + 1.7 * dz)],
                [w, w * 0.85, 0.24],
                0.3,
                wd,
            )
            p.bent(
                "Gold",
                [(s * 5.45, y - 0.39, 3.32 + zb + 1.25 * dz), (s * 5.85, y - 0.62, 3.57 + zb + 1.72 * dz)],
                [w * 0.6, 0.24],
                0.34,
                wd,
            )
        stripes(p, frame((s * 2.6 - 0.4, -1.6, 1.86), (1, 0, s * 0.66), (0, 1, TILT)), 0.9, 1.3, 4)
        n_ = b.node("tip" + ("R" if s > 0 else "L"), (s * 5.78, -1.1, 4.15))
        n_.ball("Gold" if s > 0 else "Red", (0, 0, 0), 0.17, 8)
        b.spots["muzzle" + ("R" if s > 0 else "L")] = [0, 3.2, -5.0]
    # ---- one thick gun slung under the belly on two struts
    GZ = -5.0
    for y in (-2.6, -0.7):
        for s in (1, -1):
            p.bent("Secondary", [(s * 0.55, y, GZ + 0.4), (s * 0.95, y, -3.0), (s * 0.6, y, -1.0)], [0.26, 0.2, 0.22], 0.24, Yv)
        spun(p, "Accent", (0, y - 0.2, GZ), (0, y + 0.2, GZ), ring(0.65, 0.92, 0.4, 0.06), 16)
    spun(p, "Hardware", (0, -4.3, GZ), (0, -0.3, GZ), [(0, 0.4), (0.1, 0.76), (0.9, 0.76), (1, 0.55)], 8)
    spun(p, "Primary", (0, -3.3, GZ), (0, -1.5, GZ), [(0, 0.76), (0.1, 0.84), (0.9, 0.84), (1, 0.76)], 8)
    spun(p, "Detail", (0, -0.3, GZ), (0, 1.6, GZ), [(0, 0.56), (1, 0.5)], 16)
    for k in range(6):
        spun(p, "Hardware", (0, -0.1 + k * 0.28, GZ), (0, 0.04 + k * 0.28, GZ), ring(0.48, 0.66, 0.14, 0.03), 16)
    spun(p, "Hardware", (0, 1.6, GZ), (0, 2.45, GZ), [(0, 0.34), (1, 0.34)], 12)
    spun(p, "Accent", (0, 1.55, GZ), (0, 1.8, GZ), ring(0.3, 0.55, 0.25, 0.05), 14)
    spun(
        p,
        "Detail",
        (0, 2.35, GZ),
        (0, 3.2, GZ),
        [(0, 0.4), (0.15, 0.66), (0.35, 0.46), (0.5, 0.66), (0.7, 0.46), (0.85, 0.68), (1, 0.56)],
        14,
    )
    spun(p, "Hardware", (0, 3.18, GZ), (0, 3.24, GZ), [(0, 0.34), (1, 0.3)], 12)
    spun(p, "Secondary", (0.7, -2.4, GZ), (1.85, -2.4, GZ), [(0, 0.6), (0.1, 0.82), (0.9, 0.82), (1, 0.55)], 16)
    spun(p, "Accent", (1.82, -2.4, GZ), (2.0, -2.4, GZ), [(0, 0.34), (1, 0.24)], 10)
    for k in range(5):
        at_ = V_((1.2, -2.4 + 0.34 * k, GZ + 0.85 - 0.07 * k * k * 0.5))
        spun(p, "Accent", at_ + V_((-0.3, 0, 0)), at_ + V_((0.25, 0, 0)), [(0, 0.13), (1, 0.13)], 7)
        spun(p, "Copper", at_ + V_((0.25, 0, 0)), at_ + V_((0.5, 0, 0)), [(0, 0.11), (1, 0.02)], 7)
    # ---- the propeller and its spiked spinner
    q = b.node("prop", (0, 3.55, 0), None, 0.03)
    spun(q, "Hardware", (0, -0.45, 0), (0, 0.35, 0), [(0, 0.9), (0.3, 1.15), (0.8, 1.15), (1, 1.05)], 24)
    for i in range(3):
        a = math.pi / 2 + TAU * i / 3
        u, t = E(a), T_(a)
        spun(q, "Detail", u * 0.9, u * 1.75, [(0, 0.42), (0.3, 0.42), (0.35, 0.3), (1, 0.26)], 10)
        spun(q, "Accent", u * 1.55, u * 1.8, ring(0.24, 0.46, 0.25, 0.04), 10)
        W_ = lambda tw: t * math.cos(tw) + Yv * math.sin(tw)
        q.bent(
            "Hardware", [u * 1.7, u * 2.6, u * 3.7, u * 4.7], [0.55, 1.3, 1.42, 1.18], 0.16, [W_(0.85), W_(0.62), W_(0.45), W_(0.34)], 0.05
        )
        q.bent("Gold", [u * 4.7, u * 5.25], [1.19, 0.98], 0.17, [W_(0.34), W_(0.3)], 0.05)
        q.bent("Ivory", [u * 5.25, u * 5.36], [0.98, 0.9], 0.18, W_(0.29), 0.05)
        q.bent("Gold", [u * 5.36, u * 5.68], [0.9, 0.45], 0.17, W_(0.28), 0.05)
        q.bent(
            "Accent",
            [u * 1.9 + W_(0.8) * 0.34, u * 2.6 + W_(0.62) * 0.66, u * 3.7 + W_(0.45) * 0.71, u * 4.7 + W_(0.34) * 0.59],
            [0.12] * 4,
            0.22,
            [W_(0.85), W_(0.62), W_(0.45), W_(0.34)],
            0.02,
        )
    spun(q, "Accent", (0, 0.3, 0), (0, 0.55, 0), ring(0.6, 1.16, 0.25, 0.05), 24)
    spun(q, "Red", (0, 0.5, 0), (0, 1.75, 0), [(0, 1.02), (0.25, 0.94), (0.6, 0.68), (0.85, 0.4), (1, 0.26)], 24)
    spun(q, "Ivory", (0, 0.9, 0), (0, 1.12, 0), ring(0.6, 0.93, 0.22, 0.04), 24)
    spun(q, "Detail", (0, 1.7, 0), (0, 2.45, 0), [(0, 0.3), (0.15, 0.24), (1, 0.012)], 10)
    for i in range(6):
        a = TAU * i / 6
        u = E(a)
        d = (u * 0.8 + Yv * 0.6).normalized()
        c0 = u * 0.84 + V_((0, 0.95, 0))
        spun(q, "Accent", c0 - d * 0.05, c0 + d * 0.18, [(0, 0.2), (1, 0.17)], 8)
        spun(q, "Detail", c0 + d * 0.15, c0 + d * 0.72, [(0, 0.14), (1, 0.008)], 7)
    for bm in q.mesh.values():
        for v in bm.verts:
            r = math.hypot(v.co.x, v.co.z)
            if r > 1e-4:
                k_ = (r * 0.85 if r <= 1.7 else 1.445 + (r - 1.7) * 1.124) / r
                v.co.x *= k_
                v.co.z *= k_
    balance(b, "prop", "y")
    b.shine = dict(
        Primary=(0.45, 0.46),
        Secondary=(0.7, 0.42),
        Accent=(0.9, 0.32),
        Hardware=(0.75, 0.4),
        Detail=(0.9, 0.32),
        Ivory=(0.05, 0.5),
        Red=(0.2, 0.36),
        Gold=(0.3, 0.4),
        Copper=(0.9, 0.36),
    )
    chips(p, 40, 3, "Primary", 0.7)
    return b
