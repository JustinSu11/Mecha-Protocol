"""Siege repairbeam, "Blacksmith". A forge on its side: two bellows breathe into a firebrick furnace, a crucible of steel, a pouring spout. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#b83c22",
    Secondary="#c58b4a",
    Accent="#d8a038",
    Hardware="#19181b",
    Detail="#7f858c",
    Copper="#8a532a",
    Red="#8c2c1c",
    Gold="#e8b440",
    Rock="#2a2220",
)
MESHES = meshes({"Secondary.LampA": [("bellA", None)], "Secondary.LampB": [("bellB", None)]})
# Fire in solid pieces: coals with a dark crust and bright cracks, liquid steel with dark plates that drift on it.
GLOW = "#99877a"
EMBER = ((0.05, 0.01, 0), (0.5, 0.04, 0), (0.95, 0.24, 0), (1, 0.55, 0.02), (1, 0.85, 0.2))


def forge(at):
    p = Vector(at)
    x, y, z = at
    if y > 6.6:  # the pour
        return (EMBER, 0.7 + 0.45 * noise.noise(p * 2.4) + 0.2)
    if y > 3.4:  # the crucible: liquid steel, hottest in the middle, with darker streaks
        out = math.hypot(y - 5.25, z) / 1.6
        streak = max(0, 1 - abs(noise.noise(p * 2.1 + noise.noise_vector(p * 1.3))) * 5)
        return (EMBER, 0.95 - 0.4 * out - 0.45 * streak + 0.35 * noise.noise(p * 1.7))
    if z > 1.6:  # the grate
        return (EMBER, 0.45 + 0.4 * noise.noise(p * 2.2))
    if x < 0.4:  # the back of the fire room
        flame = noise.noise(Vector((y * 1.7, z * 0.8, 0))) + 0.4 * noise.noise(Vector((y * 3.8, z * 1.7, 3)))
        return (EMBER, 0.6 - 0.22 * z + 0.7 * flame)
    a = noise.noise(p * 2.3)
    if abs(noise.noise(p * 2.9 + Vector((3, 0, 0)))) < 0.07:
        return (EMBER, 0.85)
    return (EMBER, 0.55 + 1.1 * a + 0.2 * max(0, -z))


SHADES = {"Glow": lit(GLOW, forge)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("SiegeRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V_ = Vector
    rr = random.Random(6)

    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=0.08):
        q.slab(ch, frame((0, 0, z0), X, Y), box(x0, y0, x1, y1, min(c, (x1 - x0) * 0.2, (y1 - y0) * 0.2)), z1 - z0, min(c, (z1 - z0) * 0.3))

    def ys(q, ch, y0, y1, prof, n=28, x=0, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), prof, n)

    def xs(q, ch, x0, x1, y, z, prof, n=32):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def xf(q, ch, x, pts, d, c=0.07):
        q.slab(ch, frame((x, 0, 0), Y, Z), pts, d, c)  # a plate facing +x, points (y, z)

    def chain(q, pts, r=0.28, t=0.085, ch="Detail"):
        C = _curve([V_(v) for v in pts], 16)
        L = [0]
        for i in range(1, len(C)):
            L.append(L[-1] + (C[i] - C[i - 1]).length)
        n = int(L[-1] / (r * 1.45))

        def at(d):
            i = max(1, next((i for i, v in enumerate(L) if v >= d), len(C) - 1))
            return C[i - 1].lerp(C[i], (d - L[i - 1]) / max(1e-6, L[i] - L[i - 1])), (C[i] - C[i - 1]).normalized()

        for k in range(n):
            c, d = at((k + 0.5) * L[-1] / n)
            u = d.cross(V_(Z) if abs(d.z) < 0.9 else V_(X)).normalized()
            v = d.cross(u)
            w = u if k % 2 else v
            q.loop(ch, [c + d * math.cos(TAU * i / 10) * r + w * math.sin(TAU * i / 10) * r * 0.62 for i in range(10)], t, 5)

    from kit.kit import _curve

    # ---- the furnace: courses of single firebricks, an arched window on the outer side, angle irons at the edges
    FX0, FX1, FY0, FY1, H = -1.9, 2.3, -2.5, 3.1, 2.3
    WC, WR, SPRING, SILL = 0.3, 1.75, 0.0, -1.35

    def arch(z):
        return WR if z < SPRING else WR * math.sqrt(max(0, 1 - ((z - SPRING) / 1.45) ** 2))

    RH = (H * 2) / 8
    for k in range(8):
        z0, z1 = -H + k * RH + 0.035, -H + (k + 1) * RH - 0.035
        zm = (z0 + z1) / 2
        cuts = [FY0]
        y = FY0 + (0.55 if k % 2 else 1.1)
        while y < FY1 - 0.3:
            cuts.append(y)
            y += 1.12
        cuts.append(FY1)
        spans = [(FY0, FY1)]
        if SILL < zm < SPRING + 1.45:
            w = arch(max(z0, SILL))
            spans = [(FY0, WC - w - 0.02), (WC + w + 0.02, FY1)]
        for s0, s1 in spans:
            for a, c in zip(cuts, cuts[1:]):
                u, v = max(a, s0), min(c, s1)
                if v - u < 0.15:
                    continue
                ch = "Red" if rr.random() < 0.3 else "Primary"
                d = rr.uniform(0, 0.07)
                bx(p, ch, FX1 - 0.6, FX1 + d, u + 0.035, v - 0.035, z0, z1, 0.09)
                bx(p, ch, FX0 - d, FX0 + 0.6, u + 0.035, v - 0.035, z0, z1, 0.09) if s0 == FY0 or True else None
    # end walls, top and bottom courses
    for k in range(8):
        z0, z1 = -H + k * RH + 0.035, -H + (k + 1) * RH - 0.035
        for yy in ((FY0, FY0 + 0.55), (FY1 - 0.55, FY1)):
            x = FX0 + 0.6 + (0 if k % 2 else 0.0)
            while x < FX1 - 0.65:
                bx(
                    p,
                    "Red" if rr.random() < 0.3 else "Primary",
                    x + 0.03,
                    min(x + 1.0, FX1 - 0.6) - 0.03,
                    yy[0] + rr.uniform(-0.04, 0.02),
                    yy[1],
                    z0,
                    z1,
                    0.08,
                )
                x += 1.0
    for s_ in (1, -1):
        for i in range(5):
            y = FY0 + 0.55 + i * 1.15
            for x0, x1 in ((FX0 + 0.6, 0.2), (0.2, FX1 - 0.6)):
                if s_ > 0 and i in (1, 2, 3):
                    continue
                bx(
                    p,
                    "Red" if rr.random() < 0.3 else "Primary",
                    x0 + 0.04,
                    x1 - 0.04,
                    y + 0.035,
                    min(y + 1.15, FY1 - 0.5) - 0.035,
                    min(s_ * H, s_ * (H - 0.5)),
                    max(s_ * H, s_ * (H - 0.5)),
                    0.1,
                )
    # the grate on top: iron bars over the fire
    bx(p, "Hardware", FX0 + 0.55, FX1 - 0.55, -1.45, 2.05, 1.55, 1.65, 0.02)
    for i in range(7):
        y = -1.25 + i * 0.53
        bx(p, "Hardware", FX0 + 0.45, FX1 - 0.45, y, y + 0.2, H - 0.25, H + 0.18, 0.06)
    for x in (FX0 + 0.55, FX1 - 0.55):
        bx(p, "Accent", x - 0.14, x + 0.14, -1.5, 2.1, H - 0.1, H + 0.3, 0.07)
        [p.bolt(frame((x, y, H + 0.3), X, Y), 0, 0, 0, 0.13) for y in (-1.2, 0.3, 1.8)]
    tg = b.node("grate")
    bx(tg, "Glow", FX0 + 0.65, FX1 - 0.65, -1.35, 1.95, 1.68, 1.78, 0.02)
    # the arch of wedge bricks around the window, with a brass keystone, and the sill
    N = 11
    for i in range(N):
        a0, a1 = math.pi * i / N + 0.012, math.pi * (i + 1) / N - 0.012
        pt = lambda a, k: (WC + math.cos(a) * (WR + k), SPRING + math.sin(a) * (1.45 + k))
        xf(
            p,
            "Accent" if i == N // 2 else ("Red" if i % 2 else "Primary"),
            FX1 - 0.1,
            [pt(a0, -0.04), pt(a0, 0.52), pt(a1, 0.52), pt(a1, -0.04)],
            0.5 if i == N // 2 else 0.38,
            0.07,
        )
        am = (a0 + a1) / 2
        q_ = pt(am, 0.25)
        p.bolt(frame((FX1 + (0.4 if i == N // 2 else 0.28), q_[0], q_[1]), Y, Z), 0, 0, 0, 0.12) if i % 2 else None
    for s_ in (1, -1):
        for k in range(2):
            bx(
                p,
                "Red" if k else "Primary",
                FX1 - 0.1,
                FX1 + 0.3,
                WC + s_ * (WR + 0.24) - 0.26,
                WC + s_ * (WR + 0.24) + 0.26,
                SILL + k * 0.68 + 0.03,
                SILL + (k + 1) * 0.68 - 0.02,
                0.07,
            )
    bx(p, "Hardware", FX1 - 0.2, FX1 + 0.62, WC - WR - 0.55, WC + WR + 0.55, SILL - 0.34, SILL, 0.12)
    for i in range(6):
        y = WC - WR - 0.2 + i * 0.78
        p.bolt(frame((FX1 + 0.62, y, SILL - 0.17), Y, Z), 0, 0, 0, 0.12)
    # the fire room: a black back wall and a bed of coals, lumps that glow and lumps of black crust
    bx(p, "Hardware", 0.1, 0.25, WC - WR - 0.1, WC + WR + 0.1, SILL - 0.1, 1.6, 0.02)
    back = b.node("back")
    arch_ = (
        [(WC - WR + 0.06, SILL)]
        + [(WC + math.cos(math.pi - math.pi * i / 14) * (WR - 0.06), SPRING + math.sin(math.pi * i / 14) * 1.38) for i in range(15)]
        + [(WC + WR - 0.06, SILL)]
    )
    back.loft(
        "Glow",
        F,
        [[(0.28 + 0.004 * (10 - k), WC + (y - WC) * k / 10, SILL + (z - SILL) * k / 10) for y, z in arch_] for k in range(10, 0, -1)],
    )
    co = b.node("coals")
    for row, (z, x, n, s) in enumerate(
        (
            (SILL + 0.22, 1.75, 9, 0.34),
            (SILL + 0.25, 1.15, 8, 0.42),
            (SILL + 0.55, 0.7, 7, 0.46),
            (SILL + 0.72, 1.5, 6, 0.3),
            (SILL + 1.0, 0.65, 5, 0.36),
        )
    ):
        for i in range(n):
            y = WC - (WR - 0.4) * (1 - row * 0.09) + i * 2 * (WR - 0.4) * (1 - row * 0.09) / (n - 1) + rr.uniform(-0.12, 0.12)
            dark = rr.random() < (0.42 if x > 1.4 else 0.2)
            co.boulder(
                "Glow",
                (x + rr.uniform(-0.2, 0.2), y, z + rr.uniform(-0.1, 0.12)),
                (s * rr.uniform(0.75, 1.1), s * rr.uniform(0.8, 1.15), s * rr.uniform(0.6, 0.9)),
            ) if not dark else p.boulder("Rock", (x + 0.25, y, z + 0.06), (s * 0.8, s * 0.9, s * 0.65))
    # iron: angle irons on all long edges, two bands, bolt rows
    for x in (FX0, FX1):
        for z in (-H, H):
            sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
            bx(
                p,
                "Hardware",
                min(x + sx * 0.14, x - sx * 0.5),
                max(x + sx * 0.14, x - sx * 0.5),
                FY0 - 0.12,
                FY1 + 0.12,
                min(z + sz * 0.14, z - sz * 0.08),
                max(z + sz * 0.14, z - sz * 0.08),
                0.06,
            )
            bx(
                p,
                "Hardware",
                min(x + sx * 0.14, x - sx * 0.08),
                max(x + sx * 0.14, x - sx * 0.08),
                FY0 - 0.12,
                FY1 + 0.12,
                min(z, z - sz * 0.5),
                max(z, z - sz * 0.5),
                0.06,
            )
            for i in range(8):
                y = FY0 + 0.25 + i * 0.73
                p.bolt(face((x + sx * 0.14, y, z - sz * 0.24), Y, Z, (sx, 0, 0)), 0, 0, 0, 0.12)
    for y in (FY0 + 0.1, FY1 - 0.4):
        for s_ in (1, -1):
            bx(
                p,
                "Accent",
                FX0 - 0.2,
                FX1 + 0.2,
                y,
                y + 0.3,
                min(s_ * (H + 0.02), s_ * (H + 0.26)),
                max(s_ * (H + 0.02), s_ * (H + 0.26)),
                0.07,
            )
        bx(p, "Accent", FX1 + 0.02, FX1 + 0.24, y, y + 0.3, -H, H, 0.07)
        for z in (-1.6, -0.8, 0, 0.8, 1.6):
            p.rivet(face((FX1 + 0.24, y + 0.15, z), Y, Z, X), 0, 0, 0, 0.11)
    lug(p, (-3.6, 0.2, 0), (-1.8, 0.2, 0), 1.7)
    # ---- the bellows above and below: an iron-bound bottom board, four leather folds, a moving top board with a valve and a handle
    OUTL = [
        (-0.55, -2.45),
        (-0.62, -3.3),
        (-1.55, -4.6),
        (-2.35, -6.2),
        (-2.5, -7.6),
        (-2.05, -8.8),
        (-1.0, -9.45),
        (0, -9.6),
        (1.0, -9.45),
        (2.05, -8.8),
        (2.5, -7.6),
        (2.35, -6.2),
        (1.55, -4.6),
        (0.62, -3.3),
        (0.55, -2.45),
    ]
    BX, Z0 = -0.15, 1.05
    hgt = lambda y: 0.5 + 1.55 * min(1, max(0, (-2.45 - y) / 6.6))

    def ringpts(k, f, s_, extra=0.0):
        return [(BX + x * k * 0.84, -6.0 + (y + 6.0) * (1 - (1 - k) * 0.45), s_ * (Z0 + hgt(y) * f + extra)) for x, y in OUTL]

    for s_, name in ((1, "bellA"), (-1, "bellB")):
        p.loft(
            "Hardware",
            F,
            [ringpts(0.97, 0, s_, -0.32), ringpts(1.03, 0, s_, -0.22), ringpts(1.03, 0, s_, -0.02), ringpts(0.97, 0, s_, 0.04)],
        )
        p.loft(
            "Copper", F, [ringpts(1.0, 0, s_, -0.22), ringpts(1.07, 0, s_, -0.16), ringpts(1.07, 0, s_, -0.08), ringpts(1.0, 0, s_, -0.02)]
        )
        n = b.node(name, (0, 0, s_ * Z0), None, 0.03)
        sh = lambda rg: [(x, y, z - s_ * Z0) for x, y, z in rg]
        rings = [ringpts(0.96, 0.02, s_)]
        for i in range(4):
            rings += [ringpts(1.02, (i + 0.5) / 4, s_), ringpts(0.8, (i + 1) / 4, s_)]
        n.loft("Secondary", F, [sh(r) for r in rings])
        for i in range(4):  # a seam of brass tacks on the crest of every fold
            r = sh(ringpts(1.035, (i + 0.5) / 4, s_))
            n.loop("Hardware", r, 0.075, 5)
        n.loft(
            "Copper",
            F,
            [sh(ringpts(0.95, 1, s_)), sh(ringpts(1.04, 1, s_, 0.08)), sh(ringpts(1.04, 1, s_, 0.26)), sh(ringpts(0.96, 1, s_, 0.36))],
        )
        edge = sh(ringpts(0.93, 1, s_, 0.36))
        n.loop("Hardware", edge, 0.17, 6)
        for x, y, z in sh(ringpts(0.93, 1, s_, 0.5)):
            n.bolt(frame((x, y, z - (0.06 if s_ > 0 else -0.06)), X, (0, s_, 0)), 0, 0, 0, 0.13)
        zt = lambda y, e=0: s_ * (hgt(y) + e)  # height of the top board in the node
        # an iron strap down the middle, the leather flap valve, and a turned handle
        n.bent("Accent", [(BX, y, zt(y, 0.42)) for y in (-2.9, -4.5, -5.8)], [0.55, 0.6, 0.7], 0.14, X)
        for k in range(12):
            a = TAU * k / 12
        spun(n, "Hardware", (BX, -7.0, zt(-7.0, 0.2)), (BX, -7.0, zt(-7.0, 0.62)), [(0, 1.05), (0.7, 1.0), (1, 0.85)], 24)
        spun(n, "Accent", (BX, -7.0, zt(-7.0, 0.6)), (BX, -7.0, zt(-7.0, 0.75)), [(0, 0.66), (0.6, 0.6), (1, 0.3)], 24)
        for k in range(8):
            a = TAU * k / 8
            spun(
                n,
                "Detail",
                (BX + math.cos(a) * 0.85, -7.0 + math.sin(a) * 0.85, zt(-7.0, 0.58)),
                (BX + math.cos(a) * 0.85, -7.0 + math.sin(a) * 0.85, zt(-7.0, 0.76)),
                [(0, 0.12), (1, 0.08)],
                8,
            )
        pipe(
            n,
            "Detail",
            [
                (BX - 0.9, -8.9, zt(-8.9, 0.3)),
                (BX - 0.9, -9.55, zt(-8.9, 0.55)),
                (BX + 0.9, -9.55, zt(-8.9, 0.55)),
                (BX + 0.9, -8.9, zt(-8.9, 0.3)),
            ],
            0.17,
            8,
            4,
        )
        ys(n, "Copper", BX - 0.7, BX - 0.69, [(0, 0.01), (1, 0.01)], 6) if False else None
        spun(
            n,
            "Copper",
            (BX - 0.6, -9.55, zt(-8.9, 0.55)),
            (BX + 0.6, -9.55, zt(-8.9, 0.55)),
            [(0, 0.26), (0.1, 0.34), (0.9, 0.34), (1, 0.26)],
            12,
        )
        # the nozzle: a brass tuyere into the furnace
        spun(p, "Accent", (BX, -2.85, s_ * 1.1), (0.3, -1.9, s_ * 0.75), [(0, 0.62), (0.3, 0.55), (0.4, 0.42), (1, 0.36)], 20)
        for k in range(2):
            spun(
                p,
                "Hardware",
                (BX - k * 0.02, -2.75 + k * 0.35, s_ * (1.06 - k * 0.12)),
                (BX - k * 0.02, -2.6 + k * 0.35, s_ * (1.01 - k * 0.12)),
                ring(0.3, 0.72 - k * 0.1, 0.18, 0.04),
                20,
            )
    # ---- between the bellows: an iron spine with the air chest, and the smith's tools strapped to it
    bx(p, "Hardware", -1.3, 0.9, -8.6, -2.3, -0.5, 0.5, 0.18)
    bx(p, "Red", -1.55, -0.5, -5.4, -3.0, -0.65, 0.65, 0.2)
    bx(p, "Hardware", -3.0, -1.2, -0.9, 1.3, -0.6, 0.6, 0.15) if False else None
    # the hammer: a forged head with a cross peen, an ash handle with a leather grip
    q_y = -3.6
    spun(p, "Copper", (2.25, -8.4, 0.28), (2.25, -4.0, 0.28), [(0, 0.26), (0.03, 0.32), (0.3, 0.22), (1, 0.24)], 12)
    for i in range(7):
        ys(p, "Secondary", -8.2 + i * 0.23, -8.04 + i * 0.23, [(0, 0.3), (0.5, 0.37), (1, 0.3)], 12, 2.25, 0.28)
    p.slab(
        "Detail",
        frame((2.25, -3.5, 0.28), Y, Z),
        [(-0.55, -0.8), (0.55, -0.8), (0.55, 0.45), (0.18, 0.9), (-0.18, 0.9), (-0.55, 0.45)],
        0.0001,
        0.00001,
    ) if False else None
    xf(p, "Detail", 2.0, box(-4.05, -0.3, -3.15, 1.3, 0.12), 0.65, 0.1)
    for z0, z1 in ((-0.55, -0.2), (1.2, 1.55)):
        xf(p, "Detail", 1.96, box(-4.2, z0, -3.0, z1, 0.14), 0.75, 0.08)
    xf(p, "Hardware", 2.08, box(-4.08, 0.28, -3.12, 0.62, 0.03), 0.63, 0.04)
    p.bolt(frame((2.72, -3.6, 0.45), Y, Z), 0, 0, 0, 0.17)
    # the tongs: two long arms crossed at a rivet, with round jaws
    for s_ in (1, -1):
        pipe(
            p,
            "Detail",
            [
                (2.2, -8.6, -0.72 + s_ * 0.24),
                (2.25, -7.4, -0.72 + s_ * 0.26),
                (2.25, -5.2, -0.72),
                (2.25, -4.2, -0.72 - s_ * 0.26),
                (2.25, -3.1, -0.72 - s_ * 0.28),
                (2.25, -2.85, -0.72 - s_ * 0.08),
            ],
            0.13,
            8,
            6,
        )
    spun(p, "Accent", (2.05, -5.2, -0.72), (2.55, -5.2, -0.72), [(0, 0.28), (0.5, 0.3), (1, 0.2)], 10)
    for y in (-7.1, -4.55):
        xf(p, "Hardware", 2.5, box(y - 0.22, -1.15, y + 0.22, 0.72, 0.1), 0.22, 0.06)
        bx(p, "Hardware", 0.8, 2.6, y - 0.2, y + 0.2, -0.2, 0.1, 0.05)
        for z in (-0.95, 0.52):
            p.bolt(frame((2.72, y, z), Y, Z), 0, 0, 0, 0.11)
    bx(p, "Hardware", 0.7, 1.75, -8.7, -2.4, -0.95, 0.95, 0.2)
    for z in (-0.98, 0.86):
        bx(p, "Accent", 0.9, 1.95, -8.75, -2.4, z, z + 0.12, 0.04)
    # chains from the handle boards to the furnace
    for s_ in (-1,):
        chain(p, [(2.0, -6.9, s_ * 0.7), (2.3, -6.2, -3.35), (2.1, -3.6, -3.35), (1.3, -1.3, -2.8)], 0.3, 0.09) if s_ < 0 else None
        p.loop(
            "Detail", [(2.0, -6.9 + math.cos(TAU * i / 12) * 0.3, s_ * 0.7 + math.sin(TAU * i / 12) * 0.3) for i in range(12)], 0.1, 6
        ) if s_ < 0 else None
    # ---- the crucible: a black iron pot that opens to the outer side, liquid steel with crust in it
    CY = 5.25
    xs(
        p,
        "Hardware",
        -1.5,
        1.85,
        CY,
        0,
        [(0, 0.7), (0.06, 1.25), (0.3, 1.7), (0.75, 1.95), (0.9, 2.05), (1, 1.95), (1, 1.62), (0.84, 1.5)],
        36,
    )
    for x, r in ((-0.55, 1.66), (0.6, 1.9)):
        xs(p, "Accent", x, x + 0.24, CY, 0, ring(r - 0.2, r + 0.12, 0.24, 0.06), 36)
    for i in range(14):
        a = TAU * i / 14
        p.bolt(frame((1.86, CY + math.cos(a) * 1.82, math.sin(a) * 1.82), Y, Z), 0, 0, 0, 0.13)
    m = b.node("melt", (1.62, CY, 0), None, 0)
    m.loft(
        "Glow",
        F,
        [
            [
                (
                    0.06 + 0.005 * (14 - k) + 0.04 * noise.noise(Vector((i * 0.7, k * 0.9, 0))),
                    math.cos(TAU * i / 48) * 1.58 * k / 14,
                    math.sin(TAU * i / 48) * 1.58 * k / 14,
                )
                for i in range(48)
            ]
            for k in range(14, 0, -1)
        ],
    )
    # plates of dark crust that drift on the steel, with bright seams between them
    for i, (cy_, cz_) in enumerate([(0.05, -0.08)] + [(math.cos(TAU * k / 7) * 0.98, math.sin(TAU * k / 7) * 0.98) for k in range(7)]):
        o = [
            (
                CY + cy_ + 0.16 * math.sin(i * 5.3) + math.cos(TAU * j / 7 + i) * r_,
                cz_ + 0.16 * math.sin(i * 3.7) + math.sin(TAU * j / 7 + i) * r_,
            )
            for j, r_ in enumerate([rr.uniform(0.28, 0.5) for _ in range(7)])
        ]
        xf(p, "Red", 1.74, o, 0.14, 0.03)
    for i in range(20):
        a = rr.uniform(0, TAU)
        r = 1.6
        s = rr.uniform(0.12, 0.28)
        p.boulder("Rock", (1.82, CY + math.cos(a) * r, math.sin(a) * r), (s * 0.6, s, s))
    # the yoke that carries it: two iron arms from the furnace with trunnions above and below
    for s_ in (1, -1):
        p.slab(
            "Hardware",
            frame((-0.45, 0, 0), Y, Z),
            [(FY1, s_ * 1.3), (CY + 0.6, s_ * 2.15), (CY + 0.5, s_ * 2.65), (FY1, s_ * 2.2)][:: (1 if s_ > 0 else -1)],
            0.9,
            0.12,
        )
        spun(p, "Detail", (0, CY, s_ * 1.8), (0, CY, s_ * 2.95), [(0, 0.5), (0.7, 0.5), (0.75, 0.68), (0.9, 0.68), (1, 0.4)], 12)
        spun(p, "Accent", (0, CY, s_ * 2.9), (0, CY, s_ * 3.15), [(0, 0.3), (1, 0.2)], 6)
    # a hand wheel to tip the pot, above
    p.loop("Accent", [(math.cos(TAU * i / 20) * 0.8, CY + math.sin(TAU * i / 20) * 0.8, 3.5) for i in range(20)], 0.14, 8)
    for i in range(4):
        a = TAU * i / 4 + 0.4
        pipe(p, "Accent", [(0, CY, 3.45), (math.cos(a) * 0.78, CY + math.sin(a) * 0.78, 3.5)], 0.09, 6, 1)
    ys(p, "Hardware", 0, 0.01, [(0, 0.01), (1, 0.01)], 6) if False else None
    spun(p, "Hardware", (0, CY, 3.1), (0, CY, 3.6), [(0, 0.2), (1, 0.2)], 8)
    # ---- the pouring spout: an open iron channel with a brass lip, the steel running in it
    path = [(1.25, 6.8, 0.35), (1.2, 7.6, 0.1), (1.15, 8.35, -0.05), (1.12, 8.9, -0.2)]
    p.bent("Hardware", [(x, y, z - 0.3) for x, y, z in path], [1.35, 1.0, 0.72, 0.5], 0.22, X)
    for s_ in (1, -1):
        p.bent(
            "Accent", [(x + s_ * w, y, z - 0.08) for (x, y, z), w in zip(path, (0.64, 0.47, 0.33, 0.22))], [0.18, 0.16, 0.14, 0.11], 0.46, X
        )
    for y, w, z in ((7.15, 1.55, -0.08), (8.3, 0.95, -0.36)):
        bx(p, "Accent", 1.18 - w / 2, 1.18 + w / 2, y, y + 0.26, z - 0.16, z + 0.1, 0.05)
    st = b.node("stream")
    pipe(st, "Glow", [(x, y, z - 0.08) for x, y, z in path] + [(1.12, 9.15, -0.38), (1.12, 9.25, -0.85)], lambda u: 0.31 - 0.17 * u, 10, 6)
    b.spots["tip"] = [1.12, 9.27, -0.95]
    # ---- below: an anvil: waist, face plate and a long horn under the spout
    p.slab(
        "Hardware",
        frame((-1.0, 0, 0), Y, Z),
        [(-0.8, -2.45), (2.9, -2.45), (2.2, -2.9), (2.45, -3.25), (-0.35, -3.25), (-0.1, -2.9)][::-1],
        1.9,
        0.14,
    )
    bx(p, "Detail", -1.2, 1.1, -1.5, 4.4, -3.82, -3.22, 0.16)
    p.horn("Detail", [(-0.05, 4.3, -3.5), (-0.05, 6.2, -3.45), (0.25, 7.8, -3.2), (0.65, 9.2, -2.75)], [0.48, 0.38, 0.23, 0.04], 14)
    spun(p, "Hardware", (-0.05, 4.15, -3.5), (-0.05, 4.55, -3.5), [(0, 0.46), (0.5, 0.5), (1, 0.4)], 14)
    for y in (-0.9, 0.5, 1.9, 3.3):
        p.bolt(face((1.1, y, -3.52), Y, Z, X), 0, 0, 0, 0.15)
    pipe(p, "Hardware", [(-0.5, 3.9, -3.2), (-0.5, 4.9, -2.4), (-0.45, 5.1, -1.8)], 0.2, 8, 4)
    # a brass plate with the smith's rating, and the hammer marks
    label(p, face((FX1 + 0.1, -1.95, -1.82), Y, Z, X), 0.9, 0.7, "Gold", 2, 9)
    chips(p, 10, 3, "Detail", 0.6)
    b.shine = dict(
        Primary=(0.05, 0.75),
        Secondary=(0.05, 0.65),
        Accent=(0.85, 0.3),
        Detail=(0.9, 0.34),
        Red=(0.05, 0.8),
        Copper=(0.2, 0.55),
        Gold=(0.8, 0.3),
        Rock=(0.3, 0.8),
        Hardware=(0.65, 0.45),
    )
    return b
