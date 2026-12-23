"""Cataclysm drone, "Evil Eye". A blue glass eye amulet as big as a car, in a bezel of dark iron and gold, held from behind by a golden hand with a green light in its palm. A slim gun sticks out under the pupil. It floats upright, the eye and the muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "Cataclysm"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0, 5.9, -2.3)
PAINTS = dict(
    Primary="#0f2f9e",
    Secondary="#3d414c",
    Accent="#e0a832",
    Hardware="#3d414c",
    Detail="#f3f0e4",
    Ivory="#f3f0e4",
    Foam="#4fb4ee",
    Copper="#c0703a",
    Red="#c8202a",
)
# The pupil looks around in the game. So the white and the light blue of the eye share a mesh, and SHADES paints them apart.
MESHES = {
    "Hardware.HaloA": [("iris", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Detail": [("*", ("Ivory", "Foam", "Detail"))],
    "Accent": [("*", ("Accent", "Copper", "Red", "Gold"))],
    "Hardware": [("*", ("Hardware", "Secondary"))],
    "Glow": [("*", ("Glow",))],
}
# Green by day: a paler or yellower glow turns plain yellow in Roblox.
GLOW = "#7cc83c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _eye(at, _normal):
    r = math.hypot(at.x, at.z)
    if (at.y > 0.1 and r < 2.08) or (0.9 < at.y < 1.6 and 3.1 < r < 4.45) or (at.y < -4 and abs(at.x) < 1.4):
        return (0.34, 0.72, 0.96)  # the light blue of the iris and the drops of glass
    return 1.0


SHADES = {
    "Detail": _eye,
    "Hardware.HaloA": lambda at, _normal: 0.08,  # the pupil is black
    # Calm behind, so that the eye is what a player sees.
    "Glow": lambda at, _normal: 1.0 if at.y > -1 else 0.72,
}


def build():

    b = Remake("CataclysmDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    V3 = Vector
    rr = random.Random(7)
    I = Matrix()

    def radial(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def tang(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    def at(a, y, r):
        return radial(a) * r + yv(y)

    def loopy(q, ch, y, r, th, n=72, sides=6):
        q.loop(ch, [at(TAU * k / n, y, r) for k in range(n)], th, sides)

    # ---- the glass: four rings that swell towards the pupil, each a little off round as blown glass is
    def glass(q, ch, r0, r1, back, edge, crown, n=64):
        prof = [(back, r0), (back, r1), (edge, r1)]
        for i in range(1, 8):
            u = i / 8
            prof.append(
                (
                    edge + (crown - edge) * math.sin(math.pi * min(1, u * 1.15) * 0.5 + 0) ** 0.8 * (1 - 0.25 * max(0, u - 0.6) / 0.4),
                    r1 - (r1 - r0) * u,
                )
            )
        prof.append((edge + 0.25, r0))
        tube(q, ch, prof, n, I)

    def drop(q, ch, a, y, r, w, L, th=0.14):
        """A raised teardrop of glass or gold lying on a ring, pointing round it."""
        t = tang(a)
        e = radial(a)
        f = face(at(a, y, r), t, e, yv(1))
        q.slab(
            ch,
            f,
            [(-L * 0.5, 0), (-L * 0.2, -w * 0.5), (L * 0.15, -w * 0.45), (L * 0.55, 0), (L * 0.15, w * 0.45), (-L * 0.2, w * 0.5)],
            th,
            0.05,
        )

    A = b.node("ringA", (0, 0, 0), None, 0)  # the cobalt
    glass(A, "Primary", 3.12, 4.42, -0.3, 0.55, 1.3)
    for i in range(9):
        a = TAU * i / 9 + 0.1
        drop(A, "Foam" if i % 3 == 0 else "Primary", a, 1.12, 3.76 + 0.12 * math.sin(i * 2.1), 0.44, 1.2)
    for i in range(23):
        a = rr.uniform(0, TAU)
        A.ball("Foam" if i % 3 else "Ivory", tuple(at(a, 1.14 + rr.uniform(-0.05, 0.1), rr.uniform(3.35, 4.2))), rr.uniform(0.06, 0.12), 8)
    loopy(A, "Accent", 1.02, 4.36, 0.085)
    loopy(A, "Accent", 1.42, 3.2, 0.07)
    B = b.node("ringB", (0, 0, 0), None, 0)  # the white
    glass(B, "Ivory", 2.12, 3.0, -0.3, 1.25, 1.88)
    for i in range(7):
        a = TAU * i / 7
        drop(B, "Accent", a, 1.8, 2.56, 0.2, 0.85, 0.1)
        B.ball("Primary", tuple(at(a + TAU / 14, 1.85, 2.5)), 0.12, 8)
    loopy(B, "Accent", 1.92, 2.14, 0.065)
    # ---- the iris and the pupil look around as one
    E = b.node("iris", (0, 0, 0), None, 0)
    glass(E, "Foam", 1.14, 2.02, 0.2, 1.8, 2.4, 56)
    for i in range(16):
        a = TAU * i / 16
        E.bent("Primary", [at(a, 2.1, 1.92), at(a, 2.42, 1.62), at(a, 2.5, 1.26)], [0.12, 0.09, 0.02], 0.05, tang(a), 0.01)
    spun(E, "Hardware", (0, 0.4, 0), (0, 3.15, 0), [(0, 1.1), (0.72, 1.12), (0.86, 1.0), (0.94, 0.7), (0.99, 0.35), (1, 0.02)], 40)
    loopy(E, "Accent", 2.56, 1.16, 0.075, 48)
    E.ball("Ivory", (-0.42, 3.02, 0.48), 0.17, 10)
    E.ball("Ivory", (-0.66, 2.96, 0.18), 0.08, 8)
    loopy(E, "Glow", 2.68, 0.62, 0.045, 40)
    # ---- the light behind the glass: rings of green in the gaps between them
    for y, r, th in ((0.55, 3.06, 0.085), (1.25, 2.07, 0.075), (0.35, 4.52, 0.08)):
        loopy(p, "Glow", y, r, th, 72, 5)
    # ---- the bezel: stepped dark iron, a gold rope, gold petals and bolts
    tube(p, "Secondary", [(-1.5, 3.9), (-1.5, 4.95), (-1.0, 5.2), (0.2, 5.22), (0.75, 4.98), (0.75, 4.55), (0.25, 4.5), (-0.4, 3.9)], 64, I)
    loopy(p, "Accent", 0.78, 4.76, 0.17, 72, 8)
    loopy(p, "Accent", -0.55, 5.22, 0.1, 64)
    for i in range(44):
        a = TAU * i / 44
        p.ball("Accent", tuple(at(a, 0.3, 5.22)), 0.2, 8)
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        f = face(at(a, -1.0, 5.14), tang(a), yv(1), radial(a))
        p.slab("Hardware", f, box(-0.55, -0.34, 0.55, 0.34, 0.16), 0.22, 0.06)
        for s in (1, -1):
            p.bolt(f, s * 0.32, 0, 0.2, 0.11)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        p.bent("Accent", [at(a, 0.72, 4.62), at(a, 0.92, 4.98), at(a, 0.5, 5.45)], [0.62, 0.42, 0.03], 0.14, tang(a), 0.03)
        p.ball("Glow", tuple(at(a, 0.98, 4.96)), 0.11, 8)
    for a in (0, math.pi):
        pts = [at(a + d, -0.35, 5.38) for d in (-0.55, -0.37, -0.18, 0, 0.18, 0.37, 0.55)]
        pipe(p, "Copper", pts, 0.2, 8, 4)
        for d in (-0.56, 0.56):
            fitting(p, at(a + d * 0.9, -0.35, 5.38), tang(a + d) * (1 if d < 0 else -1), 0.14, "Accent")
        pipe(p, "Detail", [at(a + d, -1.2, 5.3) for d in (-0.5, -0.25, 0, 0.25, 0.5)], 0.12, 6, 4)
        gauge(p, face(at(a, 0.18, 5.36), tang(a), yv(1), radial(a)), 0.46)
    # the eyelet on top that an amulet hangs from, with a snapped cord
    loopy_pts = [V3((math.cos(TAU * k / 20) * 0.55, -0.4, 5.45 + math.sin(TAU * k / 20) * 0.42)) for k in range(20)]
    p.loop("Accent", loopy_pts, 0.15, 8)
    spun(p, "Accent", (0, -0.4, 4.95), (0, -0.4, 5.2), [(0, 0.55), (1, 0.34)], 12)

    # ---- six claws that reach over the rim from behind
    def claw(a):
        pts = [at(a, -3.1, 3.3), at(a, -2.4, 5.05), at(a, -0.6, 5.7), at(a, 1.0, 5.55), at(a, 1.55, 4.75)]
        p.bent("Secondary", pts[:3], [0.75, 0.62, 0.55], 0.34, tang(a), 0.08)
        p.bent("Secondary", pts[2:], [0.55, 0.46, 0.06], 0.3, tang(a), 0.07)
        p.horn("Accent", [q_ + radial(a) * 0.2 for q_ in pts[:4]], [0.12, 0.11, 0.09, 0.04], 6)
        for q_ in (pts[1], pts[2], pts[3]):
            spun(p, "Detail", q_ - tang(a) * 0.46, q_ + tang(a) * 0.46, [(0, 0.13), (0.15, 0.24), (0.85, 0.24), (1, 0.13)], 10)
        p.piston(at(a, -3.2, 2.6), at(a, -1.7, 4.9), 0.2)

    for d in (22, 90, 158, 214, 326):
        claw(math.radians(d))
    # ---- the drum behind the glass, with cooling slats
    tube(p, "Hardware", [(-2.1, 0.8), (-2.1, 3.5), (-1.4, 4.1), (-0.3, 4.1), (-0.3, 0.8)], 48, I)
    for i in range(28):
        a = TAU * i / 28
        p.slab("Secondary", face(at(a, -1.85, 3.72), yv(1), tang(a), radial(a)), box(-0.42, -0.14, 0.42, 0.14, 0.06), 0.4, 0.05)
    loopy(p, "Detail", -2.12, 3.45, 0.14, 56)
    # ---- the gun under the pupil: a saddle, a slim ribbed barrel with a jacket, a feed box and a muzzle
    GZ = -2.3
    G = Matrix.Translation((0, 0, GZ)) @ Matrix.Diagonal((1.25, 1.0, 1.25, 1.0))
    p.slab("Secondary", frame((-0.95, 1.2, GZ - 0.2), X, Y), [(0, 0), (1.9, 0), (1.9, 1.4), (1.45, 2.3), (0.45, 2.3), (0, 1.4)], 0.75, 0.16)
    for s in (1, -1):
        p.slab(
            "Accent",
            face((s * 0.95, 2.2, GZ + 0.1), Y, Z, X_(s)),
            [(-0.9, -0.45), (0.7, -0.45), (1.2, 0), (0.7, 0.45), (-0.9, 0.45)],
            0.22,
            0.06,
        )
        for y in (1.6, 2.6):
            p.bolt(face((s * 1.16, y, GZ + 0.1), Y, Z, X_(s)), 0, 0, 0, 0.14)
    tube(p, "Secondary", [(1.6, 0.25), (1.6, 0.62), (3.9, 0.58), (4.0, 0.36), (5.75, 0.3), (5.75, 0.16)], 20, G)
    for k in range(7):
        y = 3.15 + k * 0.3
        tube(
            p, "Detail" if k % 2 == 0 else "Hardware", [(y, 0.4), (y, 0.66 - 0.02 * k), (y + 0.16, 0.66 - 0.02 * k), (y + 0.16, 0.4)], 20, G
        )
    for y, r in ((2.8, 0.78), (5.45, 0.5)):
        tube(p, "Accent", [(y, 0.3), (y, r), (y + 0.1, r + 0.08), (y + 0.3, r + 0.08), (y + 0.4, r), (y + 0.4, 0.3)], 24, G)
    for s in (1, -1):
        pipe(p, "Detail", [(s * 0.6, 2.9, GZ - 0.62), (s * 0.6, 5.6, GZ - 0.4)], 0.15, 6, 1)
        p.bent("Detail", [V3((s * 0.48, 5.6, GZ)), V3((s * 0.72, 5.94, GZ))], [0.36, 0.16], 0.16, Z, 0.02)
    spun(p, "Glow", (0, 5.72, GZ), (0, 5.9, GZ), [(0, 0.3), (1, 0.24)], 12)
    spun(p, "Copper", (-0.8, 1.9, GZ - 0.85), (0.8, 1.9, GZ - 0.85), [(0, 0.3), (0.1, 0.48), (0.9, 0.48), (1, 0.3)], 16)
    for x in (-0.55, 0, 0.55):
        spun(p, "Accent", (x - 0.07, 1.9, GZ - 0.85), (x + 0.07, 1.9, GZ - 0.85), [(0, 0.53), (1, 0.53)], 16)
    for s in (1, -1):
        spun(p, "Secondary", (s * 1.05, 2.5, GZ - 0.2), (s * 2.0, 2.5, GZ - 0.2), [(0, 0.55), (0.15, 0.82), (0.85, 0.82), (1, 0.6)], 20)
        for x in (1.3, 1.72):
            spun(p, "Accent", (s * (x - 0.07), 2.5, GZ - 0.2), (s * (x + 0.07), 2.5, GZ - 0.2), [(0, 0.9), (1, 0.9)], 20)
        spun(p, "Glow", (s * 1.98, 2.5, GZ - 0.2), (s * 2.1, 2.5, GZ - 0.2), [(0, 0.28), (1, 0.2)], 10)
        pipe(
            p,
            "Copper",
            [(s * 1.6, 2.4, GZ - 0.9), (s * 2.6, 1.6, GZ - 1.3), (s * 3.3, 0.2, GZ - 1.6), (s * 3.4, -1.6, GZ - 1.2)],
            0.22,
            8,
            6,
        )
    # ---- the golden hand behind: a palm with a green heart, five jointed fingers
    PY = -3.3

    def palm_outline(k):
        return [
            (x * k, z * k)
            for x, z in ((-1.55, -2.9), (1.55, -2.9), (2.5, -1.2), (2.65, 1.0), (1.8, 1.9), (-1.8, 1.9), (-2.65, 1.0), (-2.5, -1.2))
        ]

    p.slab("Accent", frame((0, PY, 0), X, Z), palm_outline(1.0), 0.62, 0.2)
    p.band(
        "Detail", frame((0, PY - 0.62, 0), -X_(1), Z) if False else frame((0, PY - 0.02, 0), X, Z), palm_outline(1.0), 0.12, 0.34, 0.5, 0.2
    )
    p.slab("Secondary", frame((0, PY - 0.66, 0), X, Z), palm_outline(0.8), 0.12, 0.05)

    def finger(q, pts, w):
        pts = [V3(v) for v in pts]
        for i, (a_, c) in enumerate(zip(pts, pts[1:])):
            d = c - a_
            k = 1 - 0.14 * i
            wide = d.cross(Y).normalized()
            q.bent(
                "Accent", [a_ + d * 0.08, a_ + d * 0.5 - yv(0.14), c - d * 0.06], [w * k, w * k * 1.04, w * k * 0.8], 0.55 * k, wide, 0.12
            )
            q.bent("Secondary", [a_ + d * 0.22 - yv(0.46 * k), c - d * 0.22 - yv(0.42 * k)], [w * k * 0.46, w * k * 0.4], 0.12, wide, 0.03)
            spun(
                q,
                "Detail",
                a_ - wide * w * k * 0.56,
                a_ + wide * w * k * 0.56,
                [(0, 0.18), (0.12, 0.3 * k), (0.88, 0.3 * k), (1, 0.18)],
                10,
            )
        d = (pts[-1] - pts[-2]).normalized()
        spun(q, "Detail", pts[-1] - d * 0.12, pts[-1] + d * 0.5, [(0, 0.26), (0.3, 0.22), (1, 0.02)], 8)
        q.ball("Glow", tuple(pts[-1] - d * 0.5 - yv(0.5)), 0.14, 8)

    finger(p, [(0, PY - 0.2, 1.7), (0, PY - 0.35, 3.25), (0, PY - 0.2, 4.6), (0, PY + 0.3, 5.55)], 1.25)
    for s in (1, -1):
        finger(p, [(s * 1.45, PY - 0.2, 1.65), (s * 1.75, PY - 0.35, 3.0), (s * 2.0, PY - 0.2, 4.25), (s * 2.15, PY + 0.3, 5.05)], 1.1)
        finger(p, [(s * 2.35, PY - 0.2, -0.3), (s * 3.7, PY - 0.5, 0.2), (s * 4.75, PY - 0.35, 1.2), (s * 5.35, PY + 0.1, 2.5)], 1.05)
    # the wrist: cuffs with beads of glass
    p.slab("Secondary", frame((0, PY + 0.1, -3.5), X, Z), box(-1.6, -0.55, 1.6, 0.75, 0.3), 0.9, 0.18)
    for x in (-1.0, 0, 1.0):
        spun(p, "Primary", (x, PY - 0.8, -3.4), (x, PY - 1.05, -3.4), [(0, 0.42), (0.6, 0.36), (1, 0.16)], 16)
        p.ball("Foam", (x, PY - 1.05, -3.4), 0.17, 10)
    for x in (-1.1, 1.1):
        pipe(p, "Accent", [(x, PY - 0.3, -3.9), (x * 1.05, PY - 0.2, -4.7), (x * 0.7, PY, -5.3)], lambda t: 0.24 - 0.16 * t, 6, 5)
    spun(p, "Accent", (0, PY - 0.3, -4.0), (0, PY - 0.3, -5.4), [(0, 0.55), (0.3, 0.4), (0.5, 0.6), (1, 0.02)], 12)
    # the heart of light in the palm: a sun of gold rays, a cage, and a faceted crystal inside
    for i in range(16):
        a = TAU * i / 16
        L = 2.35 if i % 2 == 0 else 1.85
        p.bent("Accent", [at(a, PY - 0.75, 1.15), at(a, PY - 0.92, 1.55), at(a, PY - 0.72, L)], [0.36, 0.3, 0.02], 0.13, tang(a), 0.03)
    loopy(p, "Accent", PY - 0.9, 1.22, 0.16, 40, 8)
    loopy(p, "Detail", PY - 1.45, 0.78, 0.08, 32)
    for i in range(6):
        a = TAU * i / 6 + 0.2
        pipe(p, "Accent", [at(a, PY - 0.75, 1.2), at(a, PY - 1.45, 1.05), at(a, PY - 1.9, 0.6), at(a, PY - 2.05, 0.12)], 0.085, 6, 4)
    spun(p, "Accent", (0, PY - 2.0, 0), (0, PY - 2.4, 0), [(0, 0.26), (0.5, 0.32), (1, 0.02)], 10)
    h = b.node("heart", (0, PY - 1.15, 0), None, 0)
    spun(h, "Glow", (0, -0.75, 0), (0, 0.75, 0), [(0, 0.05), (0.3, 0.62), (0.5, 0.82), (0.7, 0.62), (1, 0.05)], 7)
    # the struts that join the hand to the drum
    for a in (0.75, 2.39, 3.9, 5.52):
        p.piston(at(a, PY, 2.1), at(a, -2.0, 2.8), 0.32)
    # ---- coolant pipes from the palm round to the gun and the drum
    for s in (1, -1):
        braid(
            p,
            [(s * 1.9, PY - 0.7, -1.6), (s * 3.3, PY - 0.6, -2.6), (s * 3.3, -1.4, -3.6), (s * 2.0, 0.4, -3.9), (s * 0.8, 1.9, GZ - 0.85)],
            0.2,
            "Accent",
            "Copper",
        )
        pipe(p, "Copper", [(s * 1.6, PY - 0.75, 1.0), (s * 2.9, PY - 1.0, 1.7), (s * 3.5, -2.5, 2.3), (s * 2.9, -1.7, 2.6)], 0.17, 8, 6)
        gauge(p, face((s * 2.0, PY - 0.72, -0.55), X_(1), Z, (0, -1, 0)), 0.42)
    # ---- four hover vanes on arms: a ring emitter with three blades, pointing out and back
    for a in (math.radians(d) for d in (-38, 218, 142, 38)):
        low = math.sin(a) < 0
        R = 5.3 if low else 5.2
        c = at(a, -3.9 if low else -4.1, R)
        p.horn("Secondary", [at(a, -2.0, 3.0), at(a, -3.4, 4.0), c - radial(a) * 0.55], [0.34, 0.28, 0.22], 8)
        p.piston(at(a, -3.0, 2.2), at(a, -3.9, 4.4), 0.16)
        spun(p, "Secondary", c - yv(0.5), c + yv(0.6), [(0, 0.4), (0.2, 0.72), (0.75, 0.66), (1, 0.3)], 16)
        spun(p, "Accent", c + yv(0.55), c + yv(0.85), [(0, 0.42), (1, 0.14)], 12)
        for dy, rad in ((-0.5, 0.62), (-0.85, 0.5)):
            p.loop(
                "Accent" if dy == -0.5 else "Detail",
                [c + V3((math.cos(TAU * k / 20) * rad, dy, math.sin(TAU * k / 20) * rad)) for k in range(20)],
                0.08,
                6,
            )
        spun(p, "Glow", c - yv(0.62), c - yv(0.5), [(0, 0.34), (1, 0.4)], 14)
        u = radial(a)
        t = tang(a)
        p.bent(
            "Primary",
            [c + yv(0.5) + t * 0.5, c + t * 1.15 - yv(0.6), c + t * 1.35 - yv(1.9)],
            [1.35, 1.0, 0.08],
            0.12,
            (u * 0.9 + t * 0.1),
            0.02,
        )
        pipe(p, "Accent", [c + yv(0.5) + t * 0.5 + u * 0.66, c + t * 1.15 - yv(0.6) + u * 0.5, c + t * 1.35 - yv(1.9)], 0.06, 5, 4)
        p.bent(
            "Primary",
            [c + yv(0.5) - t * 0.5, c - t * 1.15 - yv(0.6), c - t * 1.35 - yv(1.9)],
            [1.35, 1.0, 0.08],
            0.12,
            (u * 0.9 - t * 0.1),
            0.02,
        )
        pipe(p, "Accent", [c + yv(0.5) - t * 0.5 + u * 0.66, c - t * 1.15 - yv(0.6) + u * 0.5, c - t * 1.35 - yv(1.9)], 0.06, 5, 4)
    # ---- what circles it: cobalt glass beads on broken cords
    o = b.node("beads", (0, 0, 0), None, 0)

    def bead_(c, out, r):
        out = V3(out).normalized()
        side = out.cross(Z).normalized()
        o.ball("Primary", tuple(c), r, 14)
        for k, (ch, rad, d) in enumerate((("Ivory", 0.66, 0.80), ("Foam", 0.46, 0.90), ("Hardware", 0.24, 0.99))):
            spun(
                o, ch, c + out * r * (d - 0.2), c + out * r * (d + 0.02 * k), [(0, r * rad), (0.6, r * rad * 0.9), (1, r * rad * 0.55)], 14
            )
        for s in (1, -1):
            spun(o, "Accent", c + side * s * r * 0.82, c + side * s * r * 1.14, [(0, r * 0.46), (0.5, r * 0.38), (1, r * 0.2)], 10)

    def cord(a0, a1, z, R, n, seed):
        d = random.Random(seed)
        P_ = lambda u: V3((math.cos(a0 + (a1 - a0) * u) * R, math.sin(a0 + (a1 - a0) * u) * R, z + 0.35 * math.sin(u * 5 + seed)))
        pipe(o, "Accent", [P_(i / 24) for i in range(25)], 0.055, 5, 1)
        for i in range(n):
            u = (i + 0.5) / n
            c = P_(u)
            bead_(c, V3((c.x, c.y, 0)), 0.62 if i == n // 2 else 0.46)
        for u, s in ((0, -1), (1, 1)):  # the frayed ends
            e = P_(u)
            t = (P_(u + 0.02) - P_(u - 0.02)).normalized() * s
            for k in range(4):
                pipe(
                    o,
                    "Accent",
                    [e, e + t * 0.35 + V3((d.uniform(-0.25, 0.25), d.uniform(-0.25, 0.25), d.uniform(-0.35, 0.2)))],
                    0.028,
                    4,
                    1,
                )

    cord(0.15, 1.95, -4.75, 5.15, 4, 1)
    cord(2.55, 3.95, 3.7, 5.25, 3, 2)
    cord(4.5, 5.9, -4.45, 5.2, 3, 3)
    b.shine = dict(
        Primary=(0.55, 0.1),
        Secondary=(0.85, 0.34),
        Accent=(0.95, 0.24),
        Hardware=(0.3, 0.08),
        Detail=(0.92, 0.25),
        Ivory=(0.15, 0.12),
        Foam=(0.35, 0.1),
        Copper=(0.95, 0.28),
    )
    return b
