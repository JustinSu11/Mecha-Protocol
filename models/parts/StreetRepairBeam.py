"""Street repairbeam, "Body Shop". A car painter's rig: air cap with horns in a ring of infrared lamps, a glass paint cup above and below, regulator and discs behind. Mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#cf0f70",
    Secondary="#0f9d9b",
    Accent="#1d1a24",
    Hardware="#141419",
    Detail="#d3d8dd",
    Red="#d9261f",
    Gold="#e9b321",
    Ivory="#eeeae0",
    Copper="#c98a46",
)
# The rack of sanding discs turns in the game.
MESHES = meshes({"Primary.HaloA": [("discs", None)]})
GLOW = "#ffa0ff"


def paint_light(co, no):
    """Shares of the glow. Magenta paint swirls into blue in the two cups, and the curing lamps are orange."""
    x, y, z = co
    if y > 4.5:
        return (0.34, 0.4, 0.05)
    a, h = math.atan2(x, y - 0.35), abs(z)
    s = 0.5 + 0.5 * math.sin(a * 2 + h * 3.2 + 2.2 * math.sin(a * 3 - h * 2.1) + (1.7 if z > 0 else 4.1))
    s = min(1, max(0, (s - 0.3) * 2.2))
    pink, blue = (0.3, 0.11, 0.17), (0.07, 0.14, 0.3)
    if s > 0.92 and math.sin(a * 7 + h * 6) > 0.5:
        return (0.45, 0.5, 0.45)
    return tuple(blue[i] + (pink[i] - blue[i]) * s for i in range(3))


SHADES = {"Glow": paint_light}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from kit.kit import _curve

    b = Remake("StreetRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main

    def yr(q, ch, y0, y1, r0, r1, c=0.08, n=36):
        spun(q, ch, yv(y0), yv(y1), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def ys(q, ch, y0, y1, prof, n=32):
        spun(q, ch, yv(y0), yv(y1), prof, n)

    def zs(q, ch, x, y, z0, z1, prof, n=32):
        spun(q, ch, (x, y, z0), (x, y, z1), prof, n)

    def xs(q, ch, x0, x1, y, z, prof, n=28):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    P = lambda a, r, y: E2(a)[0] * r + yv(y)
    lug(p, (-3.55, -0.6, 0), (-1.3, -0.6, 0), 1.35)
    # ---- the gun body: a candy magenta casting with chrome collars, from the regulator to the air cap
    ys(p, "Primary", -2.9, 3.6, [(0, 0.9), (0.06, 1.2), (0.2, 1.3), (0.3, 1.05), (0.7, 1.0), (0.82, 1.3), (0.95, 1.3), (1, 1.1)], 36)
    ys(p, "Hardware", 3.6, 4.6, [(0, 1.0), (0.1, 1.45), (0.9, 1.5), (1, 1.2)], 36)
    ys(p, "Primary", 4.6, 7.4, [(0, 1.2), (0.12, 1.45), (0.45, 1.3), (0.7, 1.05), (1, 0.95)], 36)
    for y, r in ((-2.95, 1.35), (2.45, 1.45), (4.5, 1.55), (7.25, 1.2)):
        yr(p, "Detail", y, y + 0.26, r - 0.4, r, 0.07)
    for i in range(8):
        a = TAU * i / 8 + 0.39
        e, t = E2(a)
        p.slab("Detail", face(e * 1.44 + yv(4.1), t, yv(1), e), box(-0.14, -0.36, 0.14, 0.36, 0.06), 0.13, 0.03)
    # keel plates and side cheeks that carry the lines of a custom paint job
    for s_ in (1, -1):
        pass
    for a in (0, math.pi):
        e, t = E2(a)
        p.bent(
            "Accent", [P(a, r, y) for y, r in ((-2.4, 1.33), (-0.8, 1.25), (0.8, 1.25), (2.3, 1.38))], [1.35, 1.0, 1.0, 1.35], 0.22, t, 0.08
        )
        for k, w_ in enumerate((-0.22, 0.22)):
            p.bent(
                "Detail", [P(a, r, y) + t * w_ for y, r in ((-2.3, 1.47), (-0.8, 1.38), (0.8, 1.38), (2.2, 1.52))], [0.1] * 4, 0.06, t, 0.02
            )
        for y in (-1.9, 1.8):
            p.bolt(face(P(a, 1.45, y), t, yv(1), e), 0, 0, 0, 0.15)
    # the air cap: a chrome ring nut, two horns, the fluid tip between them
    ys(p, "Detail", 7.45, 8.45, [(0, 1.0), (0.15, 1.35), (0.8, 1.35), (1, 1.15)], 14)
    for y in (7.75, 8.05):
        yr(p, "Hardware", y, y + 0.1, 1.2, 1.39, 0.02)
    ys(p, "Detail", 8.4, 8.9, [(0, 1.15), (0.6, 1.05), (1, 0.7)], 32)
    ys(p, "Copper", 8.8, 9.45, [(0, 0.55), (0.5, 0.45), (0.55, 0.3), (1, 0.16)], 20)
    yr(p, "Hardware", 8.88, 9.05, 0.55, 0.8, 0.04, 24)
    for s_ in (1, -1):
        pipe(
            p,
            "Detail",
            [(0, 8.3, 0.86 * s_), (0, 9.2, 1.05 * s_), (0, 9.68, 0.82 * s_), (0, 9.82, 0.55 * s_)],
            lambda u: 0.44 - 0.22 * u,
            10,
            6,
        )
        for x in (-0.55, 0.55):
            spun(p, "Hardware", (x, 8.82, 0.28 * s_), (x, 8.98, 0.28 * s_), [(0, 0.13), (1, 0.1)], 8)
    b.spots["tip"] = [0, 9.6, 0]
    # ---- the ring of infrared curing lamps: eight finned cans on a chrome hoop, aimed forward
    yr(p, "Detail", 4.5, 4.85, 2.35, 2.72, 0.1, 48)
    for i in range(4):
        a = TAU * i / 4 + 0.39
        pipe(p, "Hardware", [P(a, 1.2, 4.3), P(a, 2.45, 4.65)], 0.22, 8, 1)
    b.spots["lamps"] = []
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        c = P(a, 2.88, -0.5)
        n_ = b.node(f"lamp{i}")
        ys_ = lambda q, ch, y0, y1, prof, m=20: spun(q, ch, c + yv(y0), c + yv(y1), prof, m)
        ys_(p, "Hardware", 4.6, 5.4, [(0, 0.2), (0.3, 0.42), (1, 0.46)])
        ys_(p, "Secondary", 5.35, 6.05, [(0, 0.42), (0.3, 0.62), (1, 0.66)])
        for k in range(3):
            y = 5.45 + k * 0.19
            spun(p, "Detail", c + yv(y), c + yv(y + 0.08), ring(0.5, 0.76, 0.08, 0.02), 20)
        ys_(p, "Detail", 6.35, 7.0, [(0, 0.64), (0.7, 0.76), (1, 0.78), (1, 0.66), (0.6, 0.6)])
        spun(n_, "Glow", c + yv(6.04), c + yv(6.36), [(0, 0.6), (1, 0.6)], 20)
        spun(n_, "Glow", c + yv(6.62), c + yv(6.78), [(0, 0.63), (0.6, 0.5), (1, 0.16)], 20)
        for k in range(4):
            d = TAU * k / 4
            o = Vector((math.cos(d) * 0.66, 0, math.sin(d) * 0.66))
            pipe(p, "Hardware", [c + o + yv(6.0), c + o + yv(6.4)], 0.075, 6, 1)
        spun(p, "Gold", c + yv(6.9), c + yv(7.02), ring(0.56, 0.72, 0.12, 0.03), 20)
        b.spots["lamps"].append(list(c + yv(6.95)))
    for i in range(8):
        a = TAU * i / 8 + math.pi / 4
        e, t = E2(a)
        pipe(p, "Red", [P(a - 0.2, 2.6, 4.65), P(a, 2.45, 4.25), P(a + 0.2, 2.6, 4.65)], 0.09, 6, 5)
    # ---- the two paint cups: a chrome neck, a glass jar with the paint in it, a cage of three rods and a vented lid
    b.spots["cups"] = []
    for s_, name in ((1, "A"), (-1, "B")):
        y = 0.35
        Z_ = lambda d: d * s_
        zs(p, "Detail", 0, y, Z_(0.8), Z_(1.45), [(0, 0.62), (0.4, 0.62), (0.5, 0.85), (1, 0.9)], 24)
        zs(p, "Hardware", 0, y, Z_(1.4), Z_(1.72), [(0, 1.3), (0.3, 2.04), (1, 2.04)], 36)
        pn = b.node("paint" + name)
        # the paint stands in the jar, with air above it
        zs(pn, "Glow", 0, y, Z_(1.72), Z_(3.2), [(k / 10, 1.78) for k in range(11)] + [(1, 1.0), (1, 0.05)], 48)
        for r_ in (1.74, 3.42):
            zs(p, "Detail", 0, y, Z_(r_ - 0.02), Z_(r_ + 0.08), ring(1.74, 1.95, 0.1, 0.02), 36)
        zs(p, "Detail", 0, y, Z_(3.45), Z_(3.68), [(0, 2.0), (0.5, 2.04), (1, 1.8)], 36)
        zs(p, "Accent", 0, y, Z_(3.66), Z_(3.86), [(0, 1.65), (1, 1.15)], 36)
        zs(p, "Hardware", 0, y, Z_(3.84), Z_(4.0), [(0, 0.55), (1, 0.45)], 8)
        for i in range(10):
            a = TAU * i / 10
            p.bolt(frame((math.cos(a) * 1.82, y + math.sin(a) * 1.82, Z_(3.62)), (1, 0, 0), (0, s_, 0)), 0, 0, 0, 0.1)
        for i in range(4):
            a = TAU * i / 4 + math.pi / 4
            x, yy = math.cos(a) * 2.04, y + math.sin(a) * 2.04
            zs(p, "Detail", x, yy, Z_(1.5), Z_(3.62), [(0, 0.15), (0.08, 0.11), (0.92, 0.11), (1, 0.16)], 8)
        pipe(p, "Detail", [(1.94, y, Z_(1.9)), (1.94, y, Z_(3.3))], 0.06, 6, 1)
        for k in range(5):
            p.slab(
                "Hardware",
                frame((1.94, y - 0.28, Z_(2.0 + k * 0.3) - 0.04), (0, 1, 0), (0, 0, 1)),
                box(0, 0, 0.56 if k % 2 == 0 else 0.34, 0.07),
                0.07,
                0.012,
            )
        zs(p, "Detail", 0, y, Z_(3.82), Z_(3.93), ring(0.85, 1.1, 0.11, 0.03), 28)
        for i in range(6):
            a = TAU * i / 6 + 0.2
            p.slab(
                "Primary",
                frame((0, y, Z_(3.84) - (0 if s_ > 0 else 0.1)), (1, 0, 0), (0, 1, 0)) @ Matrix.Rotation(a, 4, "Z"),
                [(0.45, -0.1), (0.9, -0.14), (0.9, 0.14), (0.45, 0.1)],
                0.1,
                0.02,
            )
            p.bolt(frame((math.cos(a + 0.5) * 1.35, y + math.sin(a + 0.5) * 1.35, Z_(3.78)), (1, 0, 0), (0, s_, 0)), 0, 0, 0, 0.12)
        b.spots["cups"].append([0, y, Z_(2.5)])
        braid(p, [(0.5, 2.1, Z_(1.0)), (1.25, 3.0, Z_(1.65)), (1.0, 4.0, Z_(1.6)), (0.55, 4.5, Z_(1.15))], 0.15, "Detail", "Secondary")
    # ---- the air regulator: a chrome block, two gauges turned outwards, a knob above and a water trap below
    p.slab("Detail", frame((-1.1, -4.35, 0), (0, 1, 0), (0, 0, 1)), box(-1.35, -1.2, 1.35, 1.2, 0.4), 2.1, 0.18)
    for y in (-5.75, -2.98):
        yr(p, "Hardware", y - 0.05, y + 0.15, 0.55, 1.3, 0.05)
    p.slab("Accent", frame((0.95, -4.35, 0), (0, 1, 0), (0, 0, 1)), box(-1.2, -1.05, 1.2, 1.05, 0.35), 0.25, 0.07)
    gauge(p, face((1.45, -4.95, 0.55), Y, Z, X), 0.8, "Detail", "Ivory", 1.7)
    gauge(p, face((1.45, -3.55, -0.55), Y, Z, X), 0.8, "Detail", "Ivory", 0.4)
    for y, z in ((-5.3, -0.7), (-3.4, 0.7)):
        p.bolt(frame((1.2, y, z), Y, Z), 0, 0, 0, 0.18)
    zs(p, "Detail", 0, -4.35, 1.15, 2.0, [(0, 0.6), (0.4, 0.6), (0.5, 0.9), (1, 0.9)], 20)
    zs(p, "Accent", 0, -4.35, 2.0, 2.85, [(0, 0.75), (0.2, 0.95), (0.85, 0.95), (1, 0.7)], 12)
    for i in range(12):
        a = TAU * i / 12
        pipe(
            p,
            "Hardware",
            [(math.cos(a) * 0.96, -4.35 + math.sin(a) * 0.96, 2.15), (math.cos(a) * 0.96, -4.35 + math.sin(a) * 0.96, 2.65)],
            0.08,
            5,
            1,
        )
    zs(p, "Detail", 0, -4.35, 2.82, 3.05, [(0, 0.35), (1, 0.25)], 8)
    zs(p, "Detail", 0, -4.35, -1.15, -1.6, [(0, 0.9), (1, 0.95)], 20)
    tr = b.node("trap")
    zs(tr, "Glow", 0, -4.35, -1.6, -2.7, [(0, 0.7), (0.75, 0.68), (1, 0.45)], 20)
    zs(p, "Hardware", 0, -4.35, -2.68, -2.95, [(0, 0.6), (1, 0.4)], 16)
    zs(p, "Red", 0, -4.35, -2.93, -3.3, [(0, 0.22), (0.5, 0.22), (0.6, 0.32), (1, 0.28)], 6)
    for i in range(3):
        a = TAU * i / 3 + 0.3
        zs(p, "Detail", math.cos(a) * 0.82, -4.35 + math.sin(a) * 0.82, -1.45, -2.8, [(0, 0.08), (1, 0.08)], 6)

    # ---- coiled air hoses, teal, from the sanding rack end to the regulator and on to the gun
    def curly(path, R, turns, r, ph=0.0):
        C = _curve([Vector(v) for v in path], 24)
        L = [0]
        for i in range(1, len(C)):
            L.append(L[-1] + (C[i] - C[i - 1]).length)
        n = int(turns * 12)
        out = []
        u_ = None
        for k in range(n + 1):
            d = L[-1] * k / n
            i = max(1, next((i for i, v in enumerate(L) if v >= d), len(C) - 1))
            c = C[i - 1].lerp(C[i], (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1]))
            t = (C[i] - C[i - 1]).normalized()
            u = u_ if u_ else (Vector(Z) if abs(t.z) < 0.9 else Vector(X))
            u = (u - t * u.dot(t)).normalized()
            u_ = u
            v = t.cross(u)
            a = TAU * turns * k / n + ph
            e = min(1, k / 8, (n - k) / 8)
            out.append(c + (u * math.cos(a) + v * math.sin(a)) * R * e)
        P_ = pipe(p, "Secondary", out, r, 7, 2)
        fitting(p, P_[0], P_[1] - P_[0], r, "Detail", "Hardware")
        fitting(p, P_[-1], P_[-2] - P_[-1], r, "Detail", "Hardware")

    curly([(0.5, -6.8, 1.3), (0.6, -6.6, 2.9), (0.6, -4.6, 3.55), (0.7, -2.6, 3.0), (0.8, -2.0, 1.2)], 0.42, 11, 0.15)
    curly([(0.5, -6.8, -1.3), (0.9, -6.4, -3.0), (1.6, -4.4, -3.3), (1.3, -2.6, -2.8), (0.8, -2.0, -1.2)], 0.42, 11, 0.15, 1.0)
    # ---- the rack of sanding discs on a spindle at the back: each grit its own color, with dust holes
    rk = b.node("discs", (0, -8.2, 0), None, 0.03)
    for k, ch in enumerate(("Primary", "Accent", "Secondary", "Hardware", "Primary")):
        y = -1.45 + k * 0.58
        R_ = 2.55 - 0.08 * abs(k - 2)
        spun(rk, ch, yv(y), yv(y + 0.24), ring(0.55, R_, 0.24, 0.07), 40)
        spun(rk, "Detail", yv(y + 0.24), yv(y + 0.34), ring(0.55, 1.15, 0.1, 0.02), 24)
    for i in range(8):
        a = TAU * i / 8
        e, t = E2(a)
        for r, da in ((1.75, 0), (1.2, 0.39)):
            d = E2(a + da)[0] * r
            spun(rk, "Hardware" if r > 1.5 else "Ivory", d + yv(-1.53), d + yv(-1.42), [(0, 0.2), (1, 0.2)], 10)
        spun(rk, "Ivory", e * 2.15 + yv(-1.52), e * 2.15 + yv(-1.44), [(0, 0.09), (1, 0.09)], 6)
    ys(rk, "Detail", -1.75, 1.55, [(0, 0.28), (0.08, 0.5), (0.12, 0.34), (0.94, 0.34), (1, 0.5)], 16)
    ys(rk, "Red", -1.8, -1.55, [(0, 0.6), (0.6, 0.7), (1, 0.6)], 6)
    ys(p, "Hardware", -6.75, -5.75, [(0, 0.55), (0.3, 0.8), (0.6, 0.6), (1, 1.0)], 24)
    for x in (-1.0,):
        pipe(p, "Detail", [(x, -5.6, 1.0), (x - 0.8, -6.6, 1.8), (x - 1.0, -8.2, 2.8), (x - 0.2, -9.3, 2.85)], 0.16, 8, 6)
        pipe(p, "Detail", [(x, -5.6, -1.0), (x - 0.8, -6.6, -1.8), (x - 1.0, -8.2, -2.8), (x - 0.2, -9.3, -2.85)], 0.16, 8, 6)
    # a rating plate and warning stripes under the body
    label(p, face((0.0, -0.7, -1.32), Y, X, (0, 0, -1)) if False else face((1.55, -0.6, 0), Y, Z, X), 1.6, 0.75, "Gold", 2, 5)
    for y in (-2.55, 2.05):
        yr(p, "Secondary", y, y + 0.28, 1.0, 1.42, 0.06)
    b.round = (0, 2)
    b.shine = dict(
        Primary=(0.65, 0.2),
        Secondary=(0.35, 0.28),
        Accent=(0.8, 0.16),
        Detail=(0.94, 0.24),
        Red=(0.25, 0.35),
        Gold=(0.55, 0.3),
        Ivory=(0.05, 0.4),
        Copper=(0.95, 0.25),
    )
    return b
