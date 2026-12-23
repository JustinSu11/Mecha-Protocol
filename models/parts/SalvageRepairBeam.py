"""Salvage repairbeam, "Extension Cord". A cable reel in a steel frame feeds a huge brass plug. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#ff6208",
    Secondary="#97a3ac",
    Accent="#2c323b",
    Hardware="#141519",
    Detail="#c8cdd1",
    Copper="#dca23c",
    Red="#cf251a",
    Gold="#e8b81e",
    Ivory="#eee9dc",
    Foam="#2f9c4c",
)
# The reel turns in the game.
MESHES = meshes({"Primary.HaloA": [("reel", None)]})
GLOW = "#2c84ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from kit.kit import _curve

    b = Remake("SalvageRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V_ = Vector
    CY = -5.55
    R = 3.72

    def xs(q, ch, x0, x1, y, z, prof, n=32):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def xr(q, ch, x0, x1, y, z, r0, r1, c=0.08, n=40):
        xs(q, ch, x0, x1, y, z, ring(r0, r1, x1 - x0, min(c, (x1 - x0) * 0.35, (r1 - r0) * 0.35)), n)

    def yr(q, ch, y0, y1, r0, r1, c=0.08, n=36):
        spun(q, ch, yv(y0), yv(y1), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def ys(q, ch, y0, y1, prof, n=36):
        spun(q, ch, yv(y0), yv(y1), prof, n)

    # ---- the reel (turns slowly): a drum, the wound cord turn by turn, two spoked steel flanges and the crank
    q = b.node("reel", (0, CY, 0), None, 0.03)
    xs(q, "Hardware", -1.75, 2.0, 0, 0, [(0, 1.3), (0.04, 1.55), (0.96, 1.55), (1, 1.3)], 32)
    coil(q, "Primary", (-1.45, 0, 0), (1.54, 0, 0), 3.07, 6, 0.265, 9, 36)
    coil(q, "Primary", (-1.2, 0, 0), (1.36, 0, 0), 2.6, 5, 0.265, 6, 26, 2.0)
    for s_, x in ((-1, -1.55), (1, 1.6)):
        for k, r in enumerate((2.6, 2.1, 1.62)):
            pipe(
                q,
                "Primary",
                [
                    (x + s_ * (0.02 * k), math.cos(TAU * i / 36) * (r - i * 0.013), math.sin(TAU * i / 36) * (r - i * 0.013))
                    for i in range(37)
                ],
                0.255,
                8,
                1,
            )
    for x0 in (-2.15, 1.82):
        xr(q, "Secondary", x0, x0 + 0.34, 0, 0, R - 0.42, R, 0.1, 56)
        xr(q, "Hardware", x0 + 0.09, x0 + 0.25, 0, 0, R - 0.06, R + 0.08, 0.03, 56)
        xr(q, "Secondary", x0, x0 + 0.34, 0, 0, 0.7, 1.25, 0.1, 28)
        for i in range(6):
            a = TAU * i / 6 + 0.2
            m = frame((x0 + 0.04, 0, 0), Y, Z) @ Matrix.Rotation(a, 4, "Z")
            q.slab("Secondary", m, [(1.1, -0.34), (R - 0.3, -0.22), (R - 0.3, 0.22), (1.1, 0.34)], 0.26, 0.07)
            q.slab("Hardware", m @ Matrix.Translation((0, 0, 0.1 if x0 > 0 else -0.04)), box(1.5, -0.07, 2.9, 0.07), 0.2, 0.02)
            for r in (0.98, R - 0.22):
                q.bolt(
                    frame((x0 + (0.34 if x0 > 0 else 0), math.cos(a) * r, math.sin(a) * r), Y if x0 > 0 else -Vector(Y), Z), 0, 0, 0, 0.14
                )
    # crank: a flat arm and a spinning grip
    m = frame((2.72, 0, 0), Y, Z) @ Matrix.Rotation(-0.85, 4, "Z")
    q.slab("Copper", m, [(-0.6, -0.5), (0.5, -0.55), (2.45, -0.3), (2.6, 0), (2.45, 0.3), (0.5, 0.55), (-0.6, 0.5)], 0.36, 0.1)
    xs(q, "Detail", 2.5, 3.15, 0, 0, [(0, 0.66), (0.6, 0.66), (0.65, 0.45), (1, 0.4)], 6)
    g_ = m @ Vector((2.3, 0, 0))
    xs(q, "Hardware", 2.85, 3.95, g_.y, g_.z, [(0, 0.24), (0.08, 0.44), (0.2, 0.36), (0.7, 0.4), (0.85, 0.46), (1, 0.26)], 16)
    xs(q, "Detail", 3.9, 4.0, g_.y, g_.z, [(0, 0.16), (1, 0.12)], 8)
    xr(q, "Gold", -1.9, -1.72, 0, 0, 1.3, 1.75, 0.04, 28)
    # ---- the steel frame: tube loops on both sides from the axle to the roller head
    xs(p, "Hardware", -2.55, 2.5, CY, 0, [(0, 0.42), (1, 0.42)], 14)
    for x in (-2.55, 2.42):
        for s_ in (1, -1):
            pipe(
                p,
                "Detail",
                [(x, CY, 0), (x, CY + 1.6, 2.0 * s_), (x, CY + 3.6, 2.45 * s_), (x, -0.85, 1.9 * s_), (x, -0.2, 1.55 * s_)],
                0.24,
                8,
                6,
            )
            xr(p, "Hardware", x - 0.34, x + 0.34, CY + 3.6, 2.45 * s_, 0.1, 0.42, 0.08, 14)
        xs(p, "Hardware", x - 0.28, x + 0.28, CY, 0, [(0, 0.6), (0.2, 0.85), (0.8, 0.85), (1, 0.6)], 20)
    for s_ in (1, -1):  # cross bars, above and below, with a warning strip
        pipe(p, "Detail", [(-2.55, CY + 3.6, 2.45 * s_), (2.42, CY + 3.6, 2.45 * s_)], 0.22, 8, 1)
        for x in (-1.2, 1.2):
            p.slab("Hardware", frame((x - 0.22, CY + 3.3, 2.45 * s_ - 0.28), X, Y), box(0, 0, 0.44, 0.62, 0.1), 0.56, 0.07)
        stripes(p, frame((-0.95, CY + 3.6, 2.45 * s_ + (0.22 if s_ > 0 else -0.3)), X, Y), 1.9, 0.55, 5)
    # the bearing on the mech: a bolted drum and a plate to the axle
    lug(p, (-3.55, CY + 0.2, 0), (-2.6, CY + 0.2, 0), 1.5)
    # ---- the roller head: the cord runs off the drum between four guide rollers
    for x in (-1.2, 1.2):
        p.slab("Secondary", frame((x - 0.16, -1.45, 0), Y, Z), box(-0.55, -1.7, 1.0, 1.7, 0.4), 0.32, 0.09)
        for z in (1.4, -1.4):
            p.bolt(frame((x + (0.16 if x > 0 else -0.16), -1.0, z), Y if x > 0 else -Vector(Y), Z), 0, 0, 0, 0.18)
    rl = []
    for i, (y, z) in enumerate(((-1.75, 1.08), (-1.75, -1.08), (-0.75, 1.08), (-0.75, -1.08))):
        n_ = b.node(f"roll{i}", (0, y, z), None, 0.02)
        xs(n_, "Hardware", -0.95, 0.95, 0, 0, [(0, 0.5), (0.1, 0.56), (0.25, 0.4), (0.75, 0.4), (0.9, 0.56), (1, 0.5)], 20)
        for x in (-0.95, 0.95):
            xr(n_, "Copper", x - 0.05, x + 0.05, 0, 0, 0.2, 0.44, 0.02, 14)
        xs(p, "Detail", -1.5, 1.5, y, z, [(0, 0.16), (1, 0.16)], 8)
        for x in (-1.5, 1.5):
            xs(p, "Red", x - 0.08, x + 0.08, y, z, [(0, 0.3), (1, 0.22)], 6)
    # ---- the thick cord: off the reel, through the rollers, into the plug
    path = [(0, -3.7, 2.0), (0, -2.95, 0.7), (0, -2.2, 0.05), (0, -1.25, 0), (0, 0.2, 0), (0, 2.0, 0), (0, 3.4, 0), (0, 4.0, 0)]
    C_ = pipe(p, "Primary", path, 0.5, 12, 6)
    b.spots["cord"] = [list(v) for v in C_]
    for y in (0.35, 3.5):
        yr(p, "Hardware", y, y + 0.3, 0.45, 0.7, 0.07, 20)
    # ---- above the cord: a transformer (laminated iron, copper winding, ceramic terminals)
    for k in range(8):
        y = 0.15 + k * 0.3
        p.slab(
            "Secondary" if k % 2 else "Hardware", frame((-1.35, y, 1.1), X, Z), box(0, 0, 2.7, 2.15, 0.28), 0.3, 0.04
        ) if False else p.slab(
            "Secondary" if k % 2 else "Hardware", frame((0, y + 0.24, 2.15), X, Z), box(-1.3, -1.05, 1.3, 1.05, 0.25), 0.24, 0.04
        )
    for s_ in (1, -1):
        for k in range(9):
            y = 0.25 + k * 0.25
            pipe(p, "Copper", [(s_ * 1.3, y, 1.4), (s_ * 1.6, y, 1.75), (s_ * 1.6, y, 2.55), (s_ * 1.3, y, 2.9)], 0.12, 6, 3)
        for y in (0.0, 2.45):
            p.slab("Accent", frame((0, y + 0.22, 2.15), X, Z), box(-1.42, -1.16, 1.42, 1.16, 0.3), 0.22, 0.06)
        for y in (0.22, 2.45):
            p.bolt(frame((s_ * 1.0, y, 3.32), X, Y), 0, 0, 0, 0.16)
    for y in (0.7, 1.9):
        spun(
            p,
            "Ivory",
            (0, y, 3.2),
            (0, y, 3.95),
            [(0, 0.34), (0.15, 0.42), (0.3, 0.26), (0.45, 0.4), (0.6, 0.24), (0.75, 0.34), (1, 0.2)],
            14,
        )
        spun(p, "Copper", (0, y, 3.9), (0, y, 4.0), [(0, 0.18), (1, 0.14)], 8)
    pipe(p, "Red", [(0, 0.7, 3.95), (0.5, -0.3, 3.9), (0.7, -1.4, 3.3), (0.7, -2.3, 2.4)], 0.12, 8, 5)
    for y in (0.3, 2.2):
        p.slab("Hardware", frame((-0.7, y, 0.5), X, Y), box(0, 0, 1.4, 0.45, 0.1), 0.62, 0.07)
    # ---- the breaker: a black box with a red lever in a slot, and a small dial
    p.slab("Hardware", frame((0, 3.55, 0.55), X, Y), box(-1.1, -0.75, 1.1, 0.75, 0.2), 2.0, 0.14)
    p.slab("Secondary", frame((0, 3.55, 2.5), X, Y), box(-0.9, -0.6, 0.9, 0.6, 0.12), 0.18, 0.05)
    for x in (-0.65, 0.65):
        p.bolt(frame((x, 3.55, 2.68), X, Y), 0, 0, 0, 0.13)
    lv = b.node("lever", (0, 3.55, 2.55), None, 0.02)
    pipe(lv, "Detail", [(0, 0, 0), (0, 0.55, 1.0)], 0.17, 8, 1)
    spun(lv, "Red", (0, 0.42, 0.77), (0, 0.72, 1.32), [(0, 0.24), (0.2, 0.38), (0.8, 0.38), (1, 0.2)], 12)
    for x in (-0.3, 0.3):
        p.slab("Hardware", frame((x - 0.07, 3.55, 2.6), Y, Z), box(-0.55, 0, 0.55, 0.45, 0.1), 0.14, 0.03)
    gauge(p, face((1.18, 3.55, 1.65), Y, Z, X), 0.62, "Accent", "Ivory", 0.6)
    # ---- below the cord: the socket strip with its little lamps
    p.slab("Accent", frame((-1.25, 2.2, -2.3), Y, Z), box(-2.35, -0.95, 2.35, 0.95, 0.3), 2.5, 0.2)
    for y in (-0.3, 4.7):
        p.slab("Hardware", frame((-1.35, y, -2.3), Y, Z), box(-0.28, -1.1, 0.28, 1.1, 0.1), 2.7, 0.09)
    lamps = b.node("lamps")
    green = b.node("green")
    for i, y in enumerate((0.75, 2.2, 3.65)):
        for f in (frame((1.25, y, -2.45), Y, Z), frame((0, y, -3.25), X, -Vector(Y))):
            p.slab("Ivory", f, [(math.cos(TAU * k / 14) * 0.6, math.sin(TAU * k / 14) * 0.6) for k in range(14)], 0.2, 0.05)
            for dx in (-0.24, 0.24):
                p.slab("Hardware", f @ Matrix.Translation((dx, 0, 0.14)), box(-0.07, -0.25, 0.07, 0.25), 0.09, 0.01)
        n_ = lamps if i != 1 else green
        spun(n_, "Glow" if i != 1 else "Foam", (1.2, y, -1.55), (1.5, y, -1.55), [(0, 0.24), (0.6, 0.21), (1, 0.1)], 12)
        xr(p, "Detail", 1.2, 1.36, y, -1.55, 0.23, 0.36, 0.04, 14)
        spun(n_, "Glow" if i != 1 else "Foam", (-0.88, y, -3.15), (-0.88, y, -3.5), [(0, 0.22), (0.6, 0.19), (1, 0.09)], 12)
    for y in (0.1, 1.45, 2.95, 4.3):
        p.bolt(frame((1.25, y, -3.0), Y, Z), 0, 0, 0, 0.13)
    for y in (0.4, 2.4):
        p.slab("Hardware", frame((-0.45, y, -1.45), X, Y), box(0, 0, 0.9, 0.5, 0.1), 1.0, 0.07)
    # the earth lead, green with yellow bands, from the strip to the frame
    E_ = pipe(p, "Foam", [(0.4, 4.55, -1.6), (1.2, 5.0, -1.9), (1.9, 3.6, -1.0), (2.2, 1.2, -0.9), (2.45, -0.4, -1.45)], 0.2, 8, 8)
    for k in range(4, len(E_) - 3, 6):
        pipe(p, "Gold", E_[k : k + 3], 0.235, 8, 1)
    braid(p, [(-0.3, 4.3, 2.0), (-1.4, 5.0, 1.8), (-1.6, 5.4, 0.4), (-0.9, 4.9, -0.8), (-0.8, 4.6, -1.7)], 0.16, "Red", "Hardware")
    # ---- the plug: a ribbed boot, a ceramic collar, a fat body with grips and two brass prongs
    ys(
        p,
        "Hardware",
        3.8,
        5.3,
        [
            (0, 0.66),
            (0.1, 0.78),
            (0.16, 0.66),
            (0.28, 0.88),
            (0.34, 0.76),
            (0.46, 1.0),
            (0.52, 0.86),
            (0.66, 1.14),
            (0.72, 1.0),
            (0.86, 1.3),
            (1, 1.3),
        ],
        28,
    )
    ys(p, "Accent", 5.25, 6.45, [(0, 1.3), (0.1, 1.85), (0.3, 2.0), (0.85, 2.0), (1, 1.8)], 36)
    for i in range(10):
        a = TAU * i / 10 + 0.16
        e, t = E2(a)
        p.slab("Hardware", face(e * 1.92 + yv(5.9), t, yv(1), e), box(-0.3, -0.48, 0.3, 0.48, 0.13), 0.24, 0.07)
    for i in range(10):
        a = TAU * (i + 0.5) / 10 + 0.16
        e, t = E2(a)
        p.bolt(face(e * 1.99 + yv(5.9), t, yv(1), e), 0, 0, 0, 0.15)
    yr(p, "Detail", 6.4, 6.68, 1.0, 2.1, 0.09)
    ys(p, "Ivory", 6.62, 7.42, [(0, 1.85), (0.18, 1.95), (0.3, 1.6), (0.48, 1.84), (0.62, 1.5), (0.8, 1.72), (1, 1.5)], 36)
    yr(p, "Copper", 7.38, 7.56, 0.4, 1.55, 0.05)
    for s_ in (1, -1):
        z = 1.0 * s_
        p.slab(
            "Copper",
            frame((0, 0, z - 0.19), X, Y),
            [(-0.62, 7.45), (0.62, 7.45), (0.62, 9.55), (0.4, 9.98), (-0.4, 9.98), (-0.62, 9.55)],
            0.38,
            0.09,
        )
        p.slab(
            "Hardware",
            frame((0, 9.15, z - 0.21), X, Y),
            [(math.cos(TAU * k / 10) * 0.25, math.sin(TAU * k / 10) * 0.25) for k in range(10)],
            0.42,
            0.04,
        )
        p.slab("Detail", frame((0, 0, z - 0.28), X, Y), box(-0.75, 7.5, 0.75, 7.88, 0.1), 0.56, 0.09)
        for x in (-0.55, 0.55):
            p.bolt(frame((x, 7.69, z + 0.28), X, Y), 0, 0, 0, 0.1)
    b.round = (1, 2)
    b.spots["prong"] = [[0, 9.6, 0.8], [0, 9.6, -0.8]]
    for y, r in ((5.33, 1.98), (6.28, 2.02)):
        yr(p, "Copper", y, y + 0.16, 1.6, r + 0.09, 0.05)
    for y in (-0.22, 4.62):
        p.slab("Primary", frame((1.3, y, -2.3), Y, Z), box(-0.14, -0.9, 0.14, 0.9, 0.05), 0.14, 0.03)
    # rating plates and warning signs
    label(p, face((1.62, 1.35, 2.15), Y, Z, X), 1.9, 1.3, "Copper", 3, 4)
    label(p, face((-0.1, 3.0, -3.26), X, Y, (0, 0, -1)), 1.6, 0.5, "Copper", 1, 6)
    for s_ in (1, -1):
        p.slab(
            "Secondary", frame((0, 5.0, 0), X, Z) @ Matrix.Translation((0, 0, 0)), box(-0.01, -0.01, 0.01, 0.01), 0.01, 0.002
        ) if False else None
    b.shine = dict(
        Primary=(0.1, 0.34),
        Secondary=(0.85, 0.34),
        Accent=(0.7, 0.34),
        Detail=(0.92, 0.26),
        Copper=(0.96, 0.22),
        Red=(0.25, 0.38),
        Gold=(0.25, 0.45),
        Ivory=(0.05, 0.28),
        Foam=(0.1, 0.4),
    )
    chips(p, 16, 3, "Accent", 0.7)
    chips(p, 14, 6, "Secondary", 0.6)
    return b
