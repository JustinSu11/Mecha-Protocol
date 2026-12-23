"""Warlord repairbeam, "Lifeline". A leech doctor's machine: the jar of leeches in a brass cradle, suction cups around the needle. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#8c1f27",
    Secondary="#86642a",
    Accent="#bb8a34",
    Hardware="#161519",
    Detail="#b9bec0",
    Ivory="#e9ddba",
    Copper="#8a5a34",
    Red="#63161d",
)
# The leeches swim in two loose groups. They glow from inside: dark ringed bodies with bright spots before green water.
MESHES = {
    "Glow.LampA": [("leech0", None), ("leech2", None), ("leech4", None)],
    "Glow.LampB": [("leech1", None), ("leech3", None), ("leech5", None)],
    "Primary": [("*", ("Primary", "Red"))],
    "Accent": [("*", ("Accent", "Secondary", "Copper", "Gold", "Ivory"))],
    "Hardware": [("*", ("Hardware", "Detail", "Rock", "Void", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8c9972"


def jar(at):
    p = Vector(at)
    x, y, z = at
    out = math.hypot(x - 0.35, z)
    if -6.4 < y < 1.1 and out < 2.2:  # the leeches
        ring_ = math.sin(y * 9.5)
        if noise.noise(p * 2.6 + Vector((0, 9, 0))) > 0.48:
            return (((0.3, 0.55, 0), (0.75, 1, 0.15)), 0.6)
        return (((0, 0.01, 0), (0.05, 0.13, 0), (0.22, 0.4, 0.02)), 0.4 + 0.35 * ring_ + 0.3 * noise.noise(p * 1.5))
    if -6.4 < y < 1.1 and out < 2.42:  # the water behind them
        w = 0.5 + 0.6 * noise.noise(p * 0.9) + 0.3 * noise.noise(p * 2.4)
        middle = max(0, 1 - abs(y + 2.7) / 4) * max(0, 1 - abs(z) / 3)
        return (((0, 0.1, 0.01), (0.03, 0.34, 0.02), (0.2, 0.66, 0.04)), 0.2 + 0.6 * middle + 0.4 * (w - 0.5))
    if 3.0 < y and out > 1.5:  # the floor of each suction cup
        return (((0, 0.18, 0), (0.1, 0.5, 0.02)), 0.6 + noise.noise(p * 3))
    pulse = 0.5 + 0.5 * math.sin(y * 2.6)
    return (((0, 0.22, 0), (0.22, 0.75, 0.02), (0.62, 1, 0.3)), 0.75 * pulse**2 + 0.3 * noise.noise(p * 4) + 0.15)


SHADES = {"Glow": lit(GLOW, jar)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("WarlordRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    from kit.kit import _curve

    V_ = Vector
    CX = 0.35

    def ys(q, ch, y0, y1, prof, n=28, x=CX, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), prof, n)

    def yr(q, ch, y0, y1, r0, r1, c=0.08, n=32, x=CX, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    P = lambda a, r, y: V_((CX + math.cos(a) * r, y, math.sin(a) * r))

    def chain(q, pts, r=0.3, t=0.09, ch="Hardware"):
        C = _curve([V_(v) for v in pts], 16)
        L = [0]
        for i in range(1, len(C)):
            L.append(L[-1] + (C[i] - C[i - 1]).length)
        n = int(L[-1] / (r * 1.4))
        for k in range(n):
            d = (k + 0.5) * L[-1] / n
            i = max(1, next((i for i, v in enumerate(L) if v >= d), len(C) - 1))
            c = C[i - 1].lerp(C[i], (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1]))
            dv = (C[i] - C[i - 1]).normalized()
            u = dv.cross(V_(Z) if abs(dv.z) < 0.9 else V_(X)).normalized()
            w = u if k % 2 else dv.cross(u)
            q.loop(ch, [c + dv * math.cos(TAU * i / 8) * r + w * math.sin(TAU * i / 8) * r * 0.62 for i in range(8)], t, 4)

    # ---- the jar: glass lying along the part, the water behind the leeches, brass mouths at both ends
    JY0, JY1, JR = -6.3, 1.0, 2.72
    prof = [(0, 1.7), (0.04, 2.4), (0.1, 2.68), (0.18, 2.72), (0.8, 2.72), (0.88, 2.62), (0.95, 2.1), (1, 1.5)]
    w = b.node("water", (CX, 0, 0), None, 0)
    # only the back half of the water, on the mech's side, so that the leeches are seen from outside
    arcs_ = [math.pi * (0.54 + 0.92 * i / 26) for i in range(27)]
    w.loft(
        "Glow",
        F,
        [
            [(math.cos(a) * r, y, math.sin(a) * r) for a in arcs_ for r in (2.38,)]
            + [(math.cos(a) * 2.41, y, math.sin(a) * 2.41) for a in reversed(arcs_)]
            for y in (-5.6 + 5.5 * k / 28 for k in range(29))
        ],
    )
    # the cradle: two iron collars with brass liners and clamp ears, joined by rods above, below and on the mech side
    for y in (-5.7, 0.0):
        yr(p, "Hardware", y - 0.34, y + 0.34, 2.68, 3.12, 0.12, 48)
        yr(p, "Accent", y - 0.48, y - 0.32, 2.6, 3.0, 0.05, 48)
        yr(p, "Accent", y + 0.32, y + 0.48, 2.6, 3.0, 0.05, 48)
        for i in range(16):
            a = TAU * i / 16 + 0.2
            p.bolt(face(P(a, 3.1, y), (-math.sin(a), 0, math.cos(a)), (0, 1, 0), (math.cos(a), 0, math.sin(a))), 0, 0, 0, 0.15)
        for a in (math.pi / 2, -math.pi / 2):
            e = V_((math.cos(a), 0, math.sin(a)))
            for x in (-0.42, 0.42):
                p.slab(
                    "Hardware",
                    face(P(a, 3.05, y) + X_(x), (0, 1, 0), (0, 0, e.z), (1, 0, 0)),
                    [(-0.34, 0), (0.34, 0), (0.24, 0.72), (-0.24, 0.72)],
                    0.26,
                    0.06,
                )
            spun(
                p,
                "Accent",
                P(a, 3.55, y) - X_(0.75),
                P(a, 3.55, y) + X_(0.75),
                [(0, 0.2), (0.06, 0.34), (0.14, 0.2), (0.86, 0.2), (0.94, 0.34), (1, 0.2)],
                8,
            )
    for a in (math.pi / 2 + 0.5, math.pi / 2 - 0.5, -math.pi / 2 + 0.5, -math.pi / 2 - 0.5, math.pi):
        pipe(p, "Accent", [P(a, 3.02, -6.0), P(a, 3.02, 0.3)], 0.17, 8, 1)
        for y in (-4.3, -2.85, -1.4):
            yr(p, "Hardware", y - 0.12, y + 0.12, 0.12, 0.3, 0.03, 10, CX + math.cos(a) * 3.02, math.sin(a) * 3.02)
    # the back of the jar, on the mech's side, is wrapped in dark red leather with brass tacks: the leeches stand out against it
    for k in range(9):
        a0, a1 = math.pi * (0.56 + 0.88 * k / 9), math.pi * (0.56 + 0.88 * (k + 1) / 9)
        am = (a0 + a1) / 2
        p.bent("Red", [P(am, 2.5, y) for y in (-5.5, -2.85, -0.2)], [2.5 * (a1 - a0) + 0.03] * 3, 0.14, (-math.sin(am), 0, math.cos(am)))
    for y in (-4.4, -1.3):
        pipe(p, "Secondary", [P(math.pi * (0.56 + 0.88 * i / 8), 2.34, y) for i in range(9)], 0.11, 6, 2)
    # brass window bars round the water that never cross the outer side
    for a in (math.pi / 2, -math.pi / 2):
        p.bent("Secondary", [P(a, 2.77, y) for y in (-5.3, -2.85, -0.4)], [0.42] * 3, 0.12, X)
    lug(p, (-3.6, -2.85, 0), (-2.45, -2.85, 0), 1.5)
    for y in (-4.1, -1.6):
        p.slab("Hardware", frame((-3.0, y + 0.25, 0), X, Z), box(0, -2.0, 0.55, 2.0, 0.2), 0.5, 0.08)
    p.slab("Hardware", frame((-3.0, -4.3, -0.5), X, Y), box(0, 0, 0.5, 2.9, 0.12), 1.0, 0.08)
    # ---- the leeches: six fat ringed bodies with a sucker at each end, each a piece of its own that swims
    rr = random.Random(7)
    b.spots["leeches"] = []
    for i in range(6):
        a = (0.55, 1.45, -0.75, 2.3, -1.75, -0.05)[i]
        rad = (1.75, 1.5, 1.7, 1.3, 1.5, 0.8)[i]
        y = (-1.9, -3.6, -3.4, -1.7, -1.8, -3.0)[i]
        L = 3.5 + rr.uniform(-0.3, 0.3)
        R = 0.5 + rr.uniform(-0.03, 0.05)
        q = b.node(f"leech{i}", tuple(P(a, rad, y)), None, 0)
        prf = [(0, 0.06)]
        for k in range(1, 30):
            u = k / 30
            env = (math.sin(math.pi * u**1.35)) ** 0.7
            prf.append((u, max(0.09, R * env) * (1.05 if k % 3 else 0.9)))
        prf.append((1, 0.06))
        spun(q, "Glow", yv(-L / 2), yv(L / 2), prf, 12)
        spun(q, "Glow", yv(L / 2 - 0.12), yv(L / 2 + 0.12), [(0, 0.12), (0.6, 0.3), (1, 0.24)], 12)
        spun(q, "Glow", yv(-L / 2 - 0.14), yv(-L / 2 + 0.1), [(0, 0.3), (0.4, 0.36), (1, 0.12)], 12)
        for v in q.mesh["Glow"].verts:  # each body is bent its own way
            v.co.x += 0.3 * math.sin(v.co.y * 1.7 + i * 1.9)
            v.co.z += 0.14 * math.sin(v.co.y * 1.3 + i * 3.1)
        b.spots["leeches"].append([a, rad, y, L])
    # ---- the back: a brass cap with a leather band, a bone turn handle, and bone-handled clamps above and below
    ys(p, "Secondary", -7.5, -6.15, [(0, 1.6), (0.1, 2.25), (0.6, 2.3), (0.7, 2.05), (1, 1.9)], 40)
    yr(p, "Primary", -7.3, -6.75, 2.0, 2.45, 0.1)
    for i in range(18):
        a = TAU * i / 18
        p.rivet(face(P(a, 2.45, -7.02), (-math.sin(a), 0, math.cos(a)), (0, 1, 0), (math.cos(a), 0, math.sin(a))), 0, 0, 0, 0.1)
    ys(p, "Hardware", -8.3, -7.45, [(0, 0.7), (0.2, 1.25), (0.8, 1.35), (1, 1.6)], 8)
    ys(p, "Accent", -9.0, -8.25, [(0, 0.4), (0.3, 0.55), (1, 0.7)], 16)
    q_ = V_((CX, -9.1, 0))
    spun(p, "Hardware", q_ - V_((0, 0, 0.3)), q_ + V_((0, 0, 0.3)), [(0, 0.3), (0.5, 0.45), (1, 0.3)], 12)
    for s_ in (1, -1):
        spun(
            p,
            "Ivory",
            q_ + V_((0, 0, 0.25 * s_)),
            q_ + V_((0, 0, 2.25 * s_)),
            [(0, 0.22), (0.15, 0.34), (0.3, 0.26), (0.55, 0.36), (0.8, 0.25), (0.88, 0.46), (1, 0.3)],
            16,
        )
        spun(p, "Accent", q_ + V_((0, 0, 2.22 * s_)), q_ + V_((0, 0, 2.45 * s_)), [(0, 0.34), (1, 0.16)], 12)
    for s_ in (1, -1):  # a surgeon's clamp: two steel blades on a pivot, bone grips and finger rings, holding the vein
        z = 3.5 * s_
        for k in (1, -1):
            pipe(
                p, "Detail", [(CX + 1.55 + k * 0.05, -5.9, z), (CX + 1.55 - k * 0.25, -6.7, z), (CX + 1.55 + k * 0.45, -7.6, z)], 0.11, 8, 4
            )
            spun(
                p,
                "Ivory",
                (CX + 1.55 + k * 0.42, -7.5, z),
                (CX + 1.55 + k * 0.7, -8.75, z),
                [(0, 0.14), (0.15, 0.27), (0.5, 0.2), (0.85, 0.28), (1, 0.16)],
                12,
            )
            p.loop(
                "Accent",
                [(CX + 1.55 + k * 0.78 + math.cos(TAU * i / 14) * 0.38, -9.12 + math.sin(TAU * i / 14) * 0.42, z) for i in range(14)],
                0.1,
                6,
            )
        spun(p, "Accent", (CX + 1.55, -6.55, z - 0.24), (CX + 1.55, -6.55, z + 0.24), [(0, 0.2), (0.5, 0.26), (1, 0.2)], 10)
        pipe(p, "Hardware", [(CX + 1.3, -6.9, 2.0 * s_), (CX + 1.55, -6.6, z - 0.3 * s_)], 0.16, 8, 1)
    # ---- two glass veins run from the cap to the front, above and below, in brass couplings
    vein = b.node("vein")
    b.spots["veins"] = []
    for s_ in (1, -1):
        pts = [
            (CX + 0.9, -6.7, 2.1 * s_),
            (CX + 1.55, -5.9, 3.5 * s_),
            (CX + 1.6, -3.0, 3.55 * s_),
            (CX + 1.6, -0.2, 3.5 * s_),
            (CX + 1.15, 1.8, 2.8 * s_),
            (CX + 0.7, 2.7, 1.35 * s_),
        ]
        P_ = pipe(vein, "Glow", pts, 0.24, 8, 6)
        b.spots["veins"].append([list(v) for v in pts])
        for y in (-4.6, -3.0, -1.4):
            spun(p, "Accent", (CX + 1.6, y - 0.2, 3.54 * s_), (CX + 1.6, y + 0.2, 3.54 * s_), ring(0.24, 0.4, 0.4, 0.08), 14)
        fitting(p, P_[0], P_[1] - P_[0], 0.24, "Accent", "Hardware")
        fitting(p, P_[-1], P_[-2] - P_[-1], 0.24, "Accent", "Hardware")
    # ---- the neck: a brass mouth, the beast tamer's iron collar with spikes, chain and tags
    ys(p, "Hardware", 0.9, 2.1, [(0, 1.7), (0.3, 1.9), (0.55, 1.5), (0.8, 1.55), (1, 1.3)], 36)
    yr(p, "Primary", 2.05, 2.95, 1.1, 1.75, 0.14)
    yr(p, "Hardware", 2.2, 2.8, 1.6, 2.02, 0.1)
    for i in range(12):
        a = TAU * i / 12
        e = V_((math.cos(a), 0, math.sin(a)))
        c = P(a, 1.98, 2.5)
        spun(p, "Accent", c, c + e * 0.2, [(0, 0.27), (1, 0.24)], 8)
        spun(p, "Detail", c + e * 0.18, c + e * 0.66, [(0, 0.18), (1, 0.02)], 8)
    p.loop("Accent", [(CX + 2.05, 2.5 + math.cos(TAU * i / 12) * 0.34, -0.75 + math.sin(TAU * i / 12) * 0.34) for i in range(12)], 0.11, 6)
    chain(p, [(CX + 2.3, 2.5, -0.9), (CX + 2.9, 2.0, -2.3), (CX + 3.0, 0.8, -3.0), (CX + 2.5, 0.0, -3.45)], 0.27, 0.085, "Detail")
    for k, (dy, dz, turn) in enumerate(((-0.3, -1.9, 0.2), (0.5, -2.15, -0.25))):
        y, z = 2.5 + dy, dz
        p.loop(
            "Detail", [(CX + 2.55, y + math.cos(TAU * i / 10) * 0.2, z + 0.55 + math.sin(TAU * i / 10) * 0.2) for i in range(10)], 0.06, 5
        )
        f = frame((CX + 2.6 + k * 0.1, y, z), Y, Z) @ Matrix.Rotation(turn, 4, "Z")
        o = [(-0.48, -0.75), (0.48, -0.75), (0.58, -0.45), (0.48, 0.45), (0.16, 0.6), (-0.16, 0.6), (-0.48, 0.45), (-0.58, -0.45)]
        p.slab("Accent", f, o, 0.2, 0.05)
        p.band("Hardware", f @ Matrix.Translation((0, 0, 0.19)), [(x * 0.72, v * 0.72) for x, v in o], 0, 0.08, 0, 0.06)
        for j in range(3):
            p.slab(
                "Hardware",
                f @ Matrix.Translation((0, 0.18 - j * 0.28, 0.19)) @ Matrix.Rotation(0.6 - j * 0.4, 4, "Z"),
                box(-0.22, -0.04, 0.22, 0.04),
                0.06,
                0.01,
            )
    # ---- the manifold: a brass distributor with a row of bone-wheeled valves
    ys(p, "Secondary", 2.9, 4.7, [(0, 1.2), (0.1, 1.5), (0.45, 1.55), (0.6, 1.2), (0.85, 1.25), (1, 0.85)], 12)
    yr(p, "Hardware", 4.55, 4.85, 0.5, 1.15, 0.07, 24)
    for a in (0, math.pi / 2, -math.pi / 2):
        e = V_((math.cos(a), 0, math.sin(a)))
        t = V_((-math.sin(a), 0, math.cos(a)))
        c = P(a, 1.4, 3.7)
        spun(p, "Accent", c, c + e * 0.9, [(0, 0.42), (0.5, 0.36), (0.6, 0.5), (0.75, 0.3), (1, 0.26)], 8)
        w_ = c + e * 1.0
        p.loop(
            "Ivory", [w_ + t * math.cos(TAU * i / 16) * 0.66 + V_((0, 1, 0)) * math.sin(TAU * i / 16) * 0.66 for i in range(16)], 0.14, 8
        )
        for k in range(3):
            q2 = TAU * k / 3
            pipe(p, "Ivory", [w_, w_ + t * math.cos(q2) * 0.66 + V_((0, 1, 0)) * math.sin(q2) * 0.66], 0.09, 6, 1)
        spun(p, "Hardware", w_ - e * 0.15, w_ + e * 0.22, [(0, 0.2), (1, 0.14)], 6)
    # ---- the needle: brass collars, a glass length with the green running through it, a long steel point
    ys(p, "Accent", 4.8, 5.6, [(0, 0.9), (0.3, 1.0), (0.5, 0.62), (1, 0.55)], 24)
    ys(vein, "Glow", 5.55, 6.85, [(0, 0.4), (1, 0.4)], 16)
    for k in range(3):
        a = TAU * k / 3
        pipe(p, "Accent", [P(a, 0.52, 5.5), P(a, 0.52, 6.9)], 0.09, 6, 1)
    ys(p, "Accent", 6.8, 7.4, [(0, 0.62), (0.3, 0.72), (1, 0.4)], 20)
    ys(p, "Detail", 7.35, 9.3, [(0, 0.32), (0.2, 0.24), (1, 0.2)], 14)
    for y, r in ((7.7, 0.46), (8.2, 0.36)):
        yr(p, "Accent", y, y + 0.15, 0.18, r, 0.04, 16)
    spun(p, "Detail", (CX, 9.25, 0), (CX, 9.95, 0), [(0, 0.2), (0.45, 0.18), (1, 0.02)], 12)
    b.spots["tip"] = [CX, 9.95, 0]
    # ---- the fan of suction cups on jointed tubes
    b.spots["cups"] = []
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        e = V_((math.cos(a), 0, math.sin(a)))
        j0, j1, j2 = P(a, 1.2, 4.0), P(a, 2.9, 5.0), P(a, 2.75, 6.6 + (0.5 if i % 2 else 0))
        pipe(p, "Hardware", [j0, j0.lerp(j1, 0.5) + e * 0.25, j1], 0.24, 8, 4)
        pipe(p, "Secondary", [j1, j1.lerp(j2, 0.5) + e * 0.2, j2], 0.2, 8, 4)
        for c, r in ((j1, 0.4), (j0.lerp(j1, 0.55) + e * 0.25, 0.3)):
            p.ball("Accent", tuple(c), r, 12)
        for u in (0.35, 0.62):
            c = j1.lerp(j2, u) + e * 0.17
            spun(p, "Primary", c - V_((0, 0.16, 0)), c + V_((0, 0.16, 0)), ring(0.14, 0.31, 0.32, 0.06), 12)
        d = (V_((0, 1, 0)) - e * 0.12).normalized()
        spun(
            p,
            "Secondary",
            j2 - d * 0.15,
            j2 + d * 1.25,
            [(0, 0.24), (0.18, 0.34), (0.24, 0.26), (0.45, 0.36), (0.72, 0.68), (0.9, 0.94), (1, 1.0), (1, 0.8), (0.82, 0.66), (0.55, 0.3)],
            24,
        )
        for u, r in ((0.66, 0.66), (0.86, 0.93)):
            spun(p, "Hardware" if u < 0.8 else "Accent", j2 + d * u, j2 + d * (u + 0.1), ring(r - 0.12, r + 0.06, 0.1, 0.02), 24)
        g2 = j2 + d * 1.2
        p.loop(
            "Red",
            [
                g2
                + V_((1, 0, 0)).cross(d).normalized() * math.sin(TAU * k / 18) * 0.9
                + d.cross(V_((1, 0, 0)).cross(d)).normalized() * math.cos(TAU * k / 18) * 0.9
                for k in range(18)
            ],
            0.13,
            6,
        )
        n_ = b.node(f"cup{i}")
        spun(n_, "Glow", j2 + d * 0.76, j2 + d * 0.86, [(0, 0.5), (0.5, 0.42), (1, 0.14)], 16)
        b.spots["cups"].append(list(j2 + d * 1.05))
    b.shine = dict(
        Primary=(0.05, 0.55),
        Secondary=(0.8, 0.4),
        Accent=(0.88, 0.27),
        Detail=(0.93, 0.25),
        Ivory=(0.05, 0.45),
        Copper=(0.3, 0.5),
        Red=(0.05, 0.6),
        Hardware=(0.65, 0.42),
    )
    chips(p, 10, 3, "Secondary", 0.6)
    return b
