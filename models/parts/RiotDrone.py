"""Riot drone, "News Chopper". A news and police air unit. Two counter-turning rotors in one wide duct over a camera ball. y forward, z up"""

from kit.specials import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#15408f",
    Secondary="#e9edf3",
    Accent="#d52b24",
    Hardware="#13151a",
    Detail="#aeb6bf",
    Foam="#0b1830",
    Gold="#e9b127",
    Copper="#c8743a",
    Red="#b51e1a",
    Ivory="#f6f8fb",
)
MESHES = meshes({"Hardware.Fan": [("rot*", None)], "Secondary.HaloA": [("dish", None)]})


def blue(co, _no):
    """The light bars on the duct are deep blue, and the searchlight and the eye stay white."""
    return (0.05, 0.12, 1.0) if co.z > -0.5 else (1.0, 1.0, 1.0)


SHADES = {"Glow": blue}
GLOW = "#a6b8ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("RiotDrone", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    V3 = lambda *a: Vector(a)

    def line(q, ch, pts, r, sm=4, sides=6):
        return pipe(q, ch, pts, r, sides, sm)

    def knot(q, ch, c, r, n=8):
        c = Vector(c)
        spun(
            q, ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.25), (0.2, r * 0.8), (0.5, r), (0.8, r * 0.8), (1, r * 0.25)], n
        )

    def ztube(q, ch, prof, n=96, c=(0, 0, 0)):
        q.loft(
            ch,
            F,
            [
                [(c[0] + math.cos(TAU * i / n) * r, c[1] + math.sin(TAU * i / n) * r, c[2] + z) for i in range(n)]
                for z, r in prof + prof[:1]
            ],
            False,
        )

    def zarc(q, ch, r0, r1, z0, z1, a0, a1, n=6, cc=0.05):
        arc(q, ch, F, r0, r1, a0, a1, z0, z1, cc, n)

    def rad(a, r, z=0):
        return V3(math.cos(a) * r, math.sin(a) * r, z)

    def screw(at, nrm, u, r=0.1, q=None):
        (q or p).bolt(face(at, u, Vector(nrm).cross(Vector(u)), nrm), 0, 0, 0, r)

    D = math.radians
    RO, RI, Z0, Z1 = 5.72, 4.95, 1.35, 3.35
    # ---- the duct: a deep airfoil ring, white lip, black liner, red pin stripe
    ztube(
        p,
        "Primary",
        [
            (Z0 + 0.18, RI + 0.14),
            (Z0, RI + 0.42),
            (Z0 + 0.12, RO - 0.12),
            (Z0 + 0.4, RO),
            (Z1 - 0.5, RO),
            (Z1 - 0.3, RO - 0.08),
            (Z1 - 0.32, RI + 0.25),
        ],
    )
    ztube(
        p,
        "Secondary",
        [
            (Z1 - 0.36, RI + 0.18),
            (Z1 - 0.34, RO - 0.02),
            (Z1 - 0.12, RO - 0.14),
            (Z1, RO - 0.42),
            (Z1 - 0.02, RI + 0.16),
            (Z1 - 0.2, RI + 0.02),
        ],
    )
    ztube(
        p,
        "Hardware",
        [(Z1 - 0.2, RI), (Z1 - 0.45, RI - 0.04), (Z0 + 0.4, RI + 0.02), (Z0 + 0.16, RI + 0.16), (Z0 + 0.3, RI + 0.3), (Z1 - 0.3, RI + 0.3)],
        80,
    )
    ztube(p, "Accent", [(Z1 - 0.66, RO - 0.03), (Z1 - 0.66, RO + 0.06), (Z1 - 0.52, RO + 0.06), (Z1 - 0.52, RO - 0.03)])
    ztube(p, "Detail", [(Z0 + 0.2, RO - 0.06), (Z0 + 0.26, RO + 0.07), (Z0 + 0.4, RO + 0.07), (Z0 + 0.44, RO - 0.02)])
    # police checker band round the foot of the ring
    for i in range(48):
        a0, a1 = TAU * i / 48, TAU * (i + 1) / 48
        for j in (0, 1):
            zarc(
                p,
                "Secondary" if (i + j) % 2 == 0 else "Foam",
                RO - 0.04,
                RO + 0.05,
                Z0 + 0.46 + j * 0.26,
                Z0 + 0.72 + j * 0.26,
                a0,
                a1,
                2,
                0.01,
            )
    # panel breaks with clamps and bolts
    for k in range(8):
        a = TAU * k / 8 + D(22.5)
        e = rad(a, 1)
        zarc(p, "Hardware", RO - 0.12, RO + 0.11, Z0 + 0.34, Z1 - 0.42, a - D(1.3), a + D(1.3), 2)
        zarc(p, "Detail", RI + 0.12, RO - 0.1, Z1 - 0.08, Z1 + 0.1, a - D(2.6), a + D(2.6), 2)
        for r in (RI + 0.26, RO - 0.3):
            screw(rad(a, r, Z1 + 0.09), Z, X, 0.11)
        for z in (Z0 + 0.6, Z1 - 0.75):
            screw(e * (RO + 0.11) + V3(0, 0, z), e, V3(-e.y, e.x, 0), 0.09)
    # raised letters on the ring
    GL = dict(
        N=[(0, 0, 0, 2), (0, 2, 1, 0), (1, 0, 1, 2)],
        E=[(0, 0, 0, 2), (0, 2, 1, 2), (0, 1, 0.8, 1), (0, 0, 1, 0)],
        W=[(0, 2, 0.2, 0), (0.2, 0, 0.5, 1.3), (0.5, 1.3, 0.8, 0), (0.8, 0, 1, 2)],
        S=[(1, 2, 0, 2), (0, 2, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)],
        P=[(0, 0, 0, 2), (0, 2, 1, 2), (1, 2, 1, 1), (1, 1, 0, 1)],
        O=[(0, 0, 0, 2), (0, 2, 1, 2), (1, 2, 1, 0), (1, 0, 0, 0)],
        L=[(0, 2, 0, 0), (0, 0, 1, 0)],
        I=[(0.5, 0, 0.5, 2)],
        C=[(1, 2, 0, 2), (0, 2, 0, 0), (0, 0, 1, 0)],
    )

    def word(text, mid, w=0.56, h=0.34, gap=0.3):
        W = len(text) * w + (len(text) - 1) * gap
        s0 = -W / 2
        for i, ch in enumerate(text):
            for x0, y0, x1, y1 in GL[ch]:
                x0 = 0.5 if ch == "I" else x0
                x1 = 0.5 if ch == "I" else x1
                pts = []
                for k in range(5):
                    t = k / 4
                    u = s0 + i * (w + gap) + (x0 + (x1 - x0) * t) * w
                    a = mid + u / (RO + 0.1)
                    pts.append(rad(a, RO + 0.08, Z0 + 1.06 + (y0 + (y1 - y0) * t) * h))
                line(p, "Ivory", pts, 0.075, 1, 6)

    word("NEWS", D(0), 0.68)
    word("POLICE", D(180), 0.56, 0.34, 0.24)
    # vents and louvres on the outer wall, between the words
    for mid in (D(52), D(128), D(232), D(308)):
        for k in range(6):
            a = mid + (k - 2.5) * D(2.6)
            zarc(p, "Hardware", RO - 0.06, RO + 0.07, Z0 + 1.02, Z0 + 1.7, a - D(0.55), a + D(0.55), 1, 0.02)
        zarc(p, "Detail", RO - 0.06, RO + 0.1, Z0 + 0.94, Z0 + 1.02, mid - D(8.4), mid + D(8.4), 6, 0.02)
        zarc(p, "Detail", RO - 0.06, RO + 0.1, Z0 + 1.7, Z0 + 1.78, mid - D(8.4), mid + D(8.4), 6, 0.02)
    # lamps of the light bars: blue on one side, red on the other, on top of the ring
    for side, name in ((1, "barB"), (-1, "barR")):
        g = b.node(name, (0, 0, 0), None, 0.02)
        mid = D(0) if side > 0 else D(180)
        zarc(p, "Hardware", RI + 0.2, RO - 0.12, Z1 - 0.02, Z1 + 0.2, mid - D(24), mid + D(24), 10)
        for k in range(6):
            a = mid + (k - 2.5) * D(7.6)
            zarc(g, "Glow" if side > 0 else "Red", RI + 0.3, RO - 0.24, Z1 + 0.18, Z1 + 0.48, a - D(3.1), a + D(3.1), 3, 0.1)
            zarc(p, "Detail", RI + 0.26, RO - 0.2, Z1 + 0.18, Z1 + 0.24, a + D(3.2), a + D(4.4), 1, 0.02)
        for a in (mid - D(25), mid + D(25)):
            zarc(p, "Detail", RI + 0.2, RO - 0.12, Z1 - 0.02, Z1 + 0.5, a - D(1.2), a + D(1.2), 1)
    # ---- six stators under the rotors carry the ring, with their wires
    for k in range(6):
        a = TAU * k / 6 + D(30)
        e = rad(a, 1)
        t = V3(-e.y, e.x, 0)
        p.bent(
            "Secondary",
            [e * 1.3 + V3(0, 0, 1.45), e * 3.0 + V3(0, 0, 1.55), e * (RI + 0.25) + V3(0, 0, 1.62)],
            [0.72, 0.52, 0.6],
            0.2,
            t + V3(0, 0, 0.35),
            0.05,
        )
        line(
            p,
            "Hardware",
            [e * 1.6 + t * 0.25 + V3(0, 0, 1.3), e * 3.1 + t * 0.34 + V3(0, 0, 1.36), e * (RI + 0.1) + t * 0.2 + V3(0, 0, 1.48)],
            0.08,
        )
        line(
            p,
            "Accent" if k % 2 else "Gold",
            [e * 1.6 - t * 0.25 + V3(0, 0, 1.3), e * 3.1 - t * 0.32 + V3(0, 0, 1.4), e * (RI + 0.1) - t * 0.2 + V3(0, 0, 1.48)],
            0.06,
        )
        zarc(p, "Detail", RI - 0.04, RI + 0.34, 1.4, 1.95, a - D(3), a + D(3), 2)
    # ---- the hub: two motors back to back, the mast, and the two rotors
    spun(p, "Hardware", (0, 0, 1.2), (0, 0, 1.95), [(0, 1.3), (0.2, 1.45), (0.8, 1.45), (1, 1.1)], 32)
    boltring(p, (0, 0, 1.95), X, Y, 1.0, 8, 0.1)
    spun(p, "Detail", (0, 0, 1.9), (0, 0, 3.55), [(0, 0.34), (1, 0.3)], 14)
    for k in range(5):
        spun(p, "Copper", (0, 0, 2.3 + k * 0.11), (0, 0, 2.36 + k * 0.11), [(0, 0.62), (1, 0.62)], 20)

    def rotor(name, z, s, ph):
        q = b.node(name, (0, 0, z), None, 0.01)
        spun(q, "Hardware", (0, 0, -0.2), (0, 0, 0.22), [(0, 0.65), (0.2, 0.92), (0.8, 0.92), (1, 0.7)], 24)
        boltring(q, (0, 0, 0.22), X, Y, 0.66, 6, 0.08)
        for k in range(4):
            a = TAU * k / 4 + ph
            e = rad(a, 1)
            t = V3(-e.y, e.x, 0) * s
            q.slab("Detail", frame(e * 0.75 + V3(0, 0, -0.1), e, V3(-e.y, e.x, 0)), box(0, -0.17, 0.75, 0.17, 0.05), 0.2, 0.04)
            rs = [1.35, 2.2, 3.3, 4.3, 4.82]
            q.bent(
                "Hardware",
                [e * r for r in rs],
                [0.5, 0.92, 0.86, 0.66, 0.46],
                0.09,
                [t * 0.95 + V3(0, 0, 0.3 - 0.04 * i) for i in range(5)],
                0.02,
            )
            q.bent(
                "Ivory", [e * r + V3(0, 0, 0.004) for r in (4.25, 4.55, 4.82)], [0.66, 0.57, 0.46], 0.13, t * 0.95 + V3(0, 0, 0.15), 0.02
            )
            q.bent("Gold", [e * r for r in (4.0, 4.12)], [0.72, 0.7], 0.13, t * 0.95 + V3(0, 0, 0.16), 0.02)

    rotor("rotA", 2.12, 1, D(20))
    rotor("rotB", 2.95, -1, D(65))
    spun(p, "Secondary", (0, 0, 3.3), (0, 0, 3.95), [(0, 0.7), (0.3, 0.9), (0.7, 0.72), (1, 0.4)], 28)
    spun(p, "Hardware", (0, 0, 3.9), (0, 0, 4.15), [(0, 0.4), (1, 0.36)], 16)
    spun(b.node("tally", (0, 0, 4.12), None, 0), "Red", (0, 0, 0), (0, 0, 0.48), [(0, 0.3), (0.5, 0.3), (0.8, 0.2), (1, 0.03)], 16)
    for k in range(4):
        e = rad(TAU * k / 4 + 0.4, 0.33)
        line(p, "Detail", [e + V3(0, 0, 4.1), e * 1.05 + V3(0, 0, 4.55), V3(0, 0, 4.72)], 0.04, 2, 4)
    for s in (-1, 1):
        line(p, "Hardware", [(s * 0.6, -0.3, 3.55), (s * 1.0, -0.6, 4.5), (s * 1.1, -0.75, 5.3)], 0.05, 3)
        knot(p, "Accent", (s * 1.1, -0.75, 5.35), 0.15)

    # ---- the body under the hub: an eight-sided avionics box with louvres, batteries and cooling fins
    def oct_(r, z, sq=1.0):
        return [(math.cos(TAU * i / 8 + D(22.5)) * r, math.sin(TAU * i / 8 + D(22.5)) * r * sq, z) for i in range(8)]

    p.loft("Primary", F, [oct_(1.3, 0.05), oct_(1.95, 0.3), oct_(2.15, 0.75), oct_(2.15, 1.05), oct_(1.6, 1.4)])
    for z, r in ((0.3, 2.02), (1.08, 2.2)):
        p.loft("Secondary", F, [oct_(r - 0.12, z - 0.08), oct_(r, z - 0.03), oct_(r, z + 0.08), oct_(r - 0.12, z + 0.13)])
    for k in range(8):
        a = TAU * k / 8
        e = rad(a, 1)
        t = V3(-e.y, e.x, 0)
        f = face(e * 2.0 + V3(0, 0, 0.7), t, Z, e)
        if k in (1, 3, 5, 7):
            p.vent(f @ Matrix.Translation((0, 0, -0.02)), 1.1, 0.56, 4)
        else:
            p.slab("Hardware", f, box(-0.6, -0.27, 0.6, 0.27, 0.08), 0.12, 0.03)
            [
                p.slab("Detail", f @ Matrix.Translation((-0.4 + j * 0.2, 0, 0.1)), box(-0.04, -0.2, 0.04, 0.2, 0.01), 0.1, 0.01)
                for j in range(5)
            ]
        screw(rad(a + D(22.5), 2.17, 0.7), rad(a + D(22.5), 1), V3(-math.sin(a + D(22.5)), math.cos(a + D(22.5)), 0), 0.09)
    for x in (-1.0, 1.0):
        p.slab("Secondary", frame((x, -2.45, 0.75), X, Z), box(-0.6, -0.5, 0.6, 0.5, 0.14), 0.7, 0.1)
        p.slab("Accent", frame((x, -2.5, 0.75), X, Z), box(-0.62, -0.1, 0.62, 0.1, 0.02), 0.08, 0.02)
        line(p, "Accent", [(x, -1.8, 1.2), (x * 1.3, -1.6, 1.55), (x * 0.7, -1.1, 1.45)], 0.08)
    # front: the second tally and a small white sensor head
    p.slab("Hardware", frame((0, 1.95, 0.72), X, Z), box(-0.55, -0.3, 0.55, 0.3, 0.14), 0.3, 0.06) if False else None
    p.slab("Hardware", face((0, 2.0, 0.72), X, Z, (0, 1, 0)), box(-0.62, -0.32, 0.62, 0.32, 0.14), 0.26, 0.05)
    spun(b.node("tallyF", (0, 2.24, 0.72), None, 0), "Red", (0, 0, 0), (0, 0.22, 0), [(0, 0.24), (0.6, 0.19), (1, 0.04)], 14)
    for s in (-1, 1):
        spun(p, "Detail", (s * 0.38, 2.22, 0.72), (s * 0.38, 2.4, 0.72), [(0, 0.1), (1, 0.08)], 8)
    # pan bearing
    spun(p, "Detail", (0, 0, -0.22), (0, 0, 0.1), [(0, 1.35), (1, 1.5)], 32)
    for k in range(24):
        knot(p, "Gold", rad(TAU * k / 24, 1.52, -0.04), 0.1, 6)
    # ---- the gimbal: a fork that turns, and the camera ball that nods inside it
    BZ, R = -2.55, 2.3
    yk = b.node("yoke", (0, 0, BZ), None, 0.05)
    Y0 = -BZ
    spun(yk, "Hardware", (0, 0, Y0 - 0.5), (0, 0, Y0 - 0.22), [(0, 1.0), (0.3, 1.45), (1, 1.4)], 32)
    for s in (-1, 1):
        yk.bent(
            "Secondary",
            [(s * 0.7, -0.3, Y0 - 0.34), (s * 1.9, -0.3, Y0 - 0.5), (s * 2.55, -0.15, 1.35), (s * 2.66, 0, 0)],
            [1.3, 1.15, 0.9, 1.15],
            0.34,
            V3(0, 1, 0),
            0.09,
        )
        spun(yk, "Hardware", (s * 2.3, 0, 0), (s * 3.02, 0, 0), [(0, 0.9), (0.6, 0.95), (0.7, 0.8), (1, 0.72)], 24)
        spun(yk, "Accent", (s * 2.95, 0, 0), (s * 3.12, 0, 0), [(0, 0.5), (1, 0.42)], 20)
        boltring(yk, (s * 3.02, 0, 0), Y, Z, 0.66, 6, 0.09)
        line(
            yk, "Hardware", [(s * 0.9, -1.0, Y0 - 0.4), (s * 2.3, -0.95, Y0 - 0.85), (s * 2.95, -0.55, 1.0), (s * 2.85, -0.35, 0.3)], 0.1, 5
        )
    ball = b.node("ball", (0, 0, BZ), None, 0.04)

    def yball(q, ch, y0, y1, k=1.0, n=56, m=12):
        prof = []
        for i in range(m + 1):
            y = y0 + (y1 - y0) * i / m
            prof.append((y, max(0.05, math.sqrt(max(0, R * R - y * y)) * k)))
        q.loft(ch, F, [[(math.cos(TAU * j / n) * r, y, math.sin(TAU * j / n) * r) for j in range(n)] for y, r in prof])

    FY = 1.55
    yball(ball, "Primary", -R, FY)
    yball(ball, "Secondary", -R - 0.03, -1.25, 1.035, 48, 6)
    for y, ch, w in ((-1.22, "Hardware", 0.12), (-0.4, "Detail", 0.07), (0.75, "Accent", 0.09), (FY - 0.12, "Detail", 0.12)):
        r = math.sqrt(R * R - y * y) + 0.03
        tube(ball, ch, [(y - w, r - 0.12), (y - w * 0.6, r + 0.05), (y + w * 0.6, r + 0.05), (y + w, r - 0.12)], 56)
    for k in range(12):
        a = TAU * k / 12 + 0.26
        y = -0.82
        r = math.sqrt(R * R - y * y)
        screw(
            V3(math.cos(a) * r, y, math.sin(a) * r),
            (math.cos(a) * r, y, math.sin(a) * r),
            Vector((-math.sin(a), 0, math.cos(a))),
            0.09,
            ball,
        )
    # top service hatch and fins behind
    for k in range(6):
        y = -1.95 + k * 0.04
        ball.slab("Detail", frame((-0.85 + k * 0.34, -1.0, 0), X, Y), box(-0.07, -0.75, 0.07, 0.5, 0.02), 0.02, 0.005) if False else None
    for k in range(5):
        x = -0.8 + k * 0.4
        ball.bent(
            "Hardware",
            [
                (x, math.cos(a_) * -(R + 0.12), math.sin(a_) * (R + 0.12) * math.sqrt(max(0, 1 - (x / R) ** 2)))
                for a_ in (-0.55, -0.28, 0, 0.28, 0.55)
            ],
            [0.14] * 5,
            0.22,
            V3(1, 0, 0),
            0.03,
        )

    # hatches, a cooling grille under the belly and data plates, so no side of the ball is bare
    def onball(d, lift=0.0):
        d = V3(*d).normalized()
        return d, d * (R + lift), d.orthogonal().normalized()

    for d, r, ch in (
        ((0, -0.1, -1), 0.66, "Hardware"),
        ((0.62, 0.12, -0.75), 0.36, "Secondary"),
        ((-0.62, 0.12, -0.75), 0.36, "Secondary"),
        ((0.7, 0.2, 0.66), 0.34, "Detail"),
        ((-0.7, 0.2, 0.66), 0.34, "Detail"),
        ((0, -0.8, -0.6), 0.42, "Detail"),
    ):
        n, at, u = onball(d)
        spun(ball, ch, at - n * 0.18, at + n * 0.12, [(0, r), (0.6, r), (1, r * 0.84)], 24)
        boltring(ball, at + n * 0.12, u, n.cross(u), r * 0.66, 6, 0.065)
        if ch == "Hardware":
            for k in range(-3, 4):
                ball.slab(
                    "Detail",
                    face(at + n * 0.1 + u * (k * 0.15), n.cross(u), u, n),
                    box(
                        -math.sqrt(max(0.01, 0.42 - (k * 0.15) ** 2)) * 0.72,
                        -0.04,
                        math.sqrt(max(0.01, 0.42 - (k * 0.15) ** 2)) * 0.72,
                        0.04,
                        0.01,
                    ),
                    0.09,
                    0.015,
                )
    for sx in (-1, 1):
        n, at, u = onball((sx * 0.8, 0.15, -0.55), 0.01)
        t_ = V3(0, 1, 0) - n * n.y
        t_.normalize()
        f_ = face(at - n * 0.05, t_, n.cross(t_), n)
        label(ball, f_, 0.8, 0.48, "Ivory" if sx > 0 else "Gold", 3, 11 + sx)
        for k in range(4):
            n2, at2, u2 = onball((sx * 0.82, -0.22 - k * 0.09, 0.5 - k * 0.02))
            t2 = V3(0, 0, 1) - n2 * n2.z
            t2.normalize()
            ball.slab("Hardware", face(at2 - n2 * 0.04, t2, n2.cross(t2), n2), box(-0.3, -0.05, 0.3, 0.05, 0.02), 0.1, 0.015)
    # the face: a black glass plate with four eyes under hoods
    FR = math.sqrt(R * R - FY * FY)
    spun(ball, "Foam", (0, FY - 0.05, 0), (0, FY + 0.14, 0), [(0, FR - 0.02), (1, FR - 0.12)], 48)
    tube(ball, "Secondary", [(FY - 0.02, FR - 0.1), (FY - 0.02, FR + 0.12), (FY + 0.26, FR + 0.02), (FY + 0.26, FR - 0.14)], 56)
    for k in range(10):
        a = TAU * k / 10
        screw((math.cos(a) * (FR - 0.02), FY + 0.26, math.sin(a) * (FR - 0.02)), (0, 1, 0), (1, 0, 0), 0.075, ball)
    iris = b.node("iris", (0, 0, BZ), None, 0)

    def lens(x, z, r, L, ring_="Detail", glow=0.34):
        at = lambda y: (x, FY + y, z)
        o = Matrix.Translation((x, 0, z))
        spun(ball, "Hardware", at(0.1), at(L * 0.55), [(0, r * 1.12), (0.6, r * 1.1), (0.65, r), (1, r)], 32)
        tube(ball, "Hardware", [(FY + L * 0.5, r * 0.8), (FY + L * 0.5, r * 0.98), (FY + L, r * 1.06), (FY + L, r * 0.92)], 32, o)
        tube(
            ball, ring_, [(FY + L * 0.42, r * 0.98), (FY + L * 0.42, r * 1.14), (FY + L * 0.54, r * 1.14), (FY + L * 0.54, r * 0.98)], 32, o
        )
        for k in range(20):
            a = TAU * k / 20
            ball.slab(
                "Secondary" if k % 5 == 0 else "Detail",
                face(
                    (x + math.cos(a) * r * 1.0, FY + L * 0.72, z + math.sin(a) * r * 1.0),
                    (-math.sin(a), 0, math.cos(a)),
                    Y,
                    (math.cos(a), 0, math.sin(a)),
                ),
                box(-r * 0.06, -L * 0.09, r * 0.06, L * 0.09, 0.01),
                0.05,
                0.01,
            )
        spun(ball, "Foam", at(L * 0.5), at(L * 0.78), [(0, r * 0.84), (0.5, r * 0.66), (1, r * 0.3)], 32)
        tube(
            iris,
            "Glow",
            [(FY + L * 0.72, r * glow), (FY + L * 0.72, r * (glow + 0.1)), (FY + L * 0.8, r * (glow + 0.1)), (FY + L * 0.8, r * glow)],
            24,
            o,
        )
        spun(iris, "Glow", at(L * 0.74), at(L * 0.84), [(0, r * 0.13), (1, r * 0.04)], 12)

    lens(-0.45, 0.35, 0.92, 1.25, "Accent")
    lens(0.95, 0.55, 0.5, 0.95, "Gold")
    lens(0.8, -0.75, 0.46, 0.8, "Detail")
    ball.slab("Hardware", face((-0.55, FY + 0.1, -1.05), X, Z, (0, 1, 0)), box(-0.55, -0.34, 0.55, 0.34, 0.12), 0.42, 0.06)
    ball.slab("Foam", face((-0.55, FY + 0.5, -1.05), X, Z, (0, 1, 0)), box(-0.4, -0.22, 0.4, 0.22, 0.08), 0.08, 0.02)
    for x, z in ((0.1, -0.3), (1.45, -0.1)):
        spun(ball, "Detail", (x, FY + 0.1, z), (x, FY + 0.42, z), [(0, 0.17), (1, 0.14)], 12)
        spun(ball, "Accent", (x, FY + 0.4, z), (x, FY + 0.47, z), [(0, 0.1), (1, 0.07)], 10)
    # a rain visor over the big eye
    ball.bent(
        "Secondary",
        [(-0.45 + math.cos(a) * 1.16, FY + 1.05, 0.35 + math.sin(a) * 1.16) for a in [D(25 + i * 16.25) for i in range(9)]],
        [0.7] * 9,
        0.09,
        V3(0, 1, 0),
        0.02,
    )
    # ---- the gun on the right: slim, on its own pylon beside the camera
    GX, GZ = 4.15, -0.45
    p.bent(
        "Hardware",
        [(1.9, -0.4, 0.55), (3.2, -0.4, 0.55), (4.15, -0.4, 0.3), (4.15, -0.4, -0.15)],
        [0.9, 0.8, 0.7, 0.7],
        0.34,
        V3(0, 1, 0),
        0.08,
    )
    p.piston((2.3, -0.4, 0.1), (3.85, -0.9, -0.45), 0.18)
    p.slab(
        "Secondary",
        frame((GX, -1.75, GZ), X, Z) @ Matrix.Rotation(math.pi, 4, "X") if False else face((GX, -0.9, GZ), X, Z, (0, 1, 0)),
        box(-0.4, -0.42, 0.4, 0.38, 0.14),
        2.4,
        0.1,
    )
    for y in (-0.8, 0.35, 1.35):
        p.slab("Hardware", face((GX, y, GZ), X, Z, (0, 1, 0)), box(-0.48, -0.5, 0.48, 0.46, 0.18), 0.24, 0.05)
    spun(p, "Hardware", (GX, 1.5, GZ), (GX, 5.55, GZ), [(0, 0.2), (1, 0.18)], 12)
    spun(p, "Primary", (GX, 1.5, GZ), (GX, 3.6, GZ), [(0, 0.42), (0.05, 0.46), (0.1, 0.36), (0.9, 0.34), (0.94, 0.44), (1, 0.38)], 16)
    for k in range(5):
        y = 1.85 + k * 0.32
        tube(p, "Detail", [(y, 0.3), (y, 0.4), (y + 0.1, 0.4), (y + 0.1, 0.3)], 14, Matrix.Translation((GX, 0, GZ)))
    spun(p, "Detail", (GX, 5.2, GZ), (GX, 5.85, GZ), [(0, 0.2), (0.1, 0.32), (0.9, 0.32), (1, 0.24)], 12)
    spun(p, "Hardware", (GX, 5.8, GZ), (GX, 5.9, GZ), [(0, 0.13), (1, 0.12)], 8)
    for y in (5.35, 5.55):
        p.slab("Hardware", face((GX, y, GZ), X, Z, (0, 1, 0)), box(-0.35, -0.07, 0.35, 0.07, 0.02), 0.1, 0.02)
    line(p, "Detail", [(GX, 2.3, GZ + 0.4), (GX, 3.0, GZ + 0.7), (GX, 4.9, GZ + 0.4), (GX, 5.2, GZ + 0.25)], 0.07)
    # its magazine drum and feed
    spun(p, "Primary", (GX + 0.42, -0.2, GZ - 0.5), (GX - 0.42, -0.2, GZ - 0.5), [(0, 0.4), (0.15, 0.56), (0.85, 0.56), (1, 0.4)], 24)
    boltring(p, (GX + 0.42, -0.2, GZ - 0.5), Y, Z, 0.36, 6, 0.07)
    label(p, face((GX + 0.41, 0.85, GZ), Y, Z, (1, 0, 0)), 0.8, 0.45, "Gold", 3, 2)
    stripes(p, face((GX + 0.41, -0.2, GZ + 0.12), Y, Z, (1, 0, 0)), 0.9, 0.28, 4)
    # ---- the searchlight on the left: its pylon stays, the lamp can sweeps
    SX, SY, SZ = -4.05, 0.2, -1.1
    p.bent(
        "Hardware",
        [(-1.9, -0.4, 0.55), (-3.2, -0.4, 0.55), (-4.05, -0.2, 0.35), (-4.05, 0.1, -0.05)],
        [0.9, 0.8, 0.6, 0.5],
        0.32,
        V3(0, 1, 0),
        0.08,
    )
    spun(p, "Detail", (SX, SY, 0.1), (SX, SY, -0.25), [(0, 0.55), (1, 0.5)], 16)
    lm = b.node("search", (SX, SY, SZ), None, 0.03)
    for s in (-1, 1):
        lm.bent("Hardware", [(s * 0.2, 0, 0.95), (s * 0.95, 0, 0.75), (s * 1.08, 0, 0)], [0.4, 0.36, 0.45], 0.16, V3(0, 1, 0), 0.04)
        spun(lm, "Gold", (s * 0.95, 0, 0), (s * 1.22, 0, 0), [(0, 0.3), (1, 0.24)], 12)
    spun(lm, "Secondary", (0, -1.05, 0), (0, 0.85, 0), [(0, 0.35), (0.08, 0.62), (0.45, 0.82), (0.8, 0.98), (1, 1.0)], 32)
    for k in range(5):
        y = -0.75 + k * 0.17
        tube(lm, "Hardware", [(y, 0.6), (y, 0.96), (y + 0.07, 0.96), (y + 0.07, 0.6)], 24)
    tube(lm, "Hardware", [(0.8, 0.82), (0.8, 1.12), (1.15, 1.1), (1.15, 0.86)], 32)
    boltring(lm, (0, 1.15, 0), X, Z, 0.99, 8, 0.07)
    for k in (-1, 0, 1):
        lm.slab(
            "Hardware",
            face((k * 0.42, 1.12, 0), X, Z, (0, 1, 0)),
            box(-0.04, -0.85 + abs(k) * 0.12, 0.04, 0.85 - abs(k) * 0.12),
            0.07,
            0.01,
        )
    face_ = b.node("lampface", (SX, SY, SZ), None, 0)
    spun(face_, "Glow", (0, 0.82, 0), (0, 1.04, 0), [(0, 0.84), (0.6, 0.6), (1, 0.15)], 32)
    b.spots["search"] = [SX, SY, SZ]
    # ---- the satellite dish at the back
    DY, DZ_ = -4.15, -0.15
    p.bent("Hardware", [(0, -1.8, 0.4), (0, -3.0, 0.5), (0, -3.6, 0.2), (0, -3.75, -0.15)], [0.7, 0.5, 0.45, 0.5], 0.26, V3(1, 0, 0), 0.06)
    for s in (-1, 1):
        line(p, "Detail", [(s * 2.4, -4.4, 1.5), (s * 1.1, -3.9, 0.6), (s * 0.35, -3.6, 0.2)], 0.1, 4)
    dh = b.node("dish", (0, DY, DZ_), None, 0.02)
    spun(dh, "Detail", (0, 0.55, 0), (0, 0.15, 0), [(0, 0.45), (1, 0.4)], 14)
    tube(
        dh,
        "Secondary",
        [(0.2, 0.1), (0.18, 0.45), (0.02, 0.85), (-0.3, 1.3), (-0.42, 1.36), (-0.38, 1.22), (-0.1, 0.8), (0.05, 0.4), (0.06, 0.1)],
        36,
    )
    tube(dh, "Accent", [(-0.4, 1.28), (-0.46, 1.4), (-0.34, 1.43), (-0.28, 1.34)], 36)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        line(dh, "Hardware", [(math.cos(a) * 1.22, -0.36, math.sin(a) * 1.22), (0, -1.05, 0)], 0.05, 1, 5)
    spun(dh, "Gold", (0, -1.2, 0), (0, -0.9, 0), [(0, 0.1), (0.3, 0.24), (0.8, 0.2), (1, 0.08)], 12)
    spun(dh, "Hardware", (0, 0.05, 0), (0, -0.25, 0), [(0, 0.3), (1, 0.1)], 12)
    b.spots["dish"] = [0, DY, DZ_]
    # blue and red strobes low on the body
    for s, name in ((1, "lowB"), (-1, "lowR")):
        g = b.node(name, (s * 1.55, 1.55, 0.12), None, 0.02)
        g.slab("Glow" if s > 0 else "Red", face((0, 0, 0), (1, -s, 0), Z, (s, 1, 0)), box(-0.55, -0.14, 0.55, 0.14, 0.08), 0.26, 0.06)
        p.slab("Hardware", face((s * 1.48, 1.48, 0.12), (1, -s, 0), Z, (s, 1, 0)), box(-0.66, -0.22, 0.66, 0.22, 0.08), 0.16, 0.04)
    b.spots["ball"] = [0, 0, BZ]
    b.shine = dict(
        Primary=(0.45, 0.28),
        Secondary=(0.3, 0.3),
        Accent=(0.35, 0.3),
        Hardware=(0.55, 0.4),
        Detail=(0.9, 0.28),
        Foam=(0.95, 0.07),
        Gold=(0.95, 0.26),
        Copper=(0.95, 0.3),
        Red=(0.3, 0.3),
        Ivory=(0.2, 0.35),
    )
    chips(p, 14, 3, "Primary", 0.5)
    return b
