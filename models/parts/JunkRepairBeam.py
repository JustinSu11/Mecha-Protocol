"""Junk repairbeam, "Duct Tape". A hot glue gun for mechs: stick, geared feed, glass melt chamber, brass nozzle, two rolls of tape as stock. Mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#f2b314",
    Secondary="#c3c8ce",
    Accent="#e66a14",
    Hardware="#17181b",
    Detail="#aeb3b6",
    Copper="#dca23e",
    Red="#cc2418",
    Gold="#b9874a",
    Ivory="#efe9da",
)
# The two big gears of the feed turn against each other in the game.
MESHES = meshes({"Detail.HaloA": [("gearA", None)], "Accent.HaloB": [("gearB", None)]})
GLOW = "#ff8040"


def melt_light(co, no):
    """Shares of the glow. The glass chamber has pale and deep places, the stick is yellow and the toaster wire is red."""
    x, y, z = co
    if y < -2.5:
        return (0.66, 0.94, 0.9) if z < 0.35 else (0.62, 0.8, 0.9)
    if abs(z) > 1.9:
        return (0.85, 0.6, 0.5)
    if 6.4 < y < 8:
        return (0.8, 0.52, 0.5)
    if 1.5 < y < 4.5:
        if math.hypot(x, z) > 1.41:
            return (1, 1, 1)
        swirl = math.sin(y * 3.1 + math.atan2(z, x) * 2) * 0.6 + math.sin(y * 7.3 - math.atan2(z, x) * 3) * 0.4
        k = min(1, max(0.45, 0.68 + 0.38 * swirl - 0.2 * z / 1.4))
        return (k, k, k)
    return (1, 1, 1)


SHADES = {"Glow": melt_light}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("JunkRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    rr = random.Random(5)

    def xs(q, ch, x0, x1, y, z, prof, n=32):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def xr(q, ch, x0, x1, y, z, r0, r1, c=0.08, n=40):
        xs(q, ch, x0, x1, y, z, ring(r0, r1, x1 - x0, min(c, (x1 - x0) * 0.35, (r1 - r0) * 0.35)), n)

    def yr(q, ch, y0, y1, r0, r1, c=0.08, n=36):
        spun(q, ch, yv(y0), yv(y1), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    P = lambda a, r, y: E2(a)[0] * r + yv(y)  # angle 0 = outer side, pi/2 = up
    # the mount: a bolted bearing on the inner side of the feed box
    lug(p, (-3.6, -1.6, 0), (-1.5, -1.6, 0), 1.55)
    # ---- the glue stick: thick, translucent, sticking far out at the back
    s = b.node("stick")
    spun(s, "Glow", yv(-10.0), yv(-3.0), [(0, 0.55), (0.012, 0.80), (0.03, 0.86), (0.97, 0.86), (1, 0.80)], 24)
    for y in (-9.0, -7.5):
        yr(p, "Hardware", y, y + 0.42, 0.88, 1.18, 0.1)
        boltring(p, yv(y - 0.02), Z, X, 1.04, 4, 0.1, 0.78)
    for a in (2.3, 3.98):
        pipe(p, "Detail", [P(a, 1.3, -9.3), P(a, 1.3, -3.4)], 0.17, 8, 1)
    for a in (2.3, 3.98):
        for y in (-8.8, -7.3):
            pipe(p, "Hardware", [P(a, 1.05, y), P(a, 1.32, y)], 0.17, 6, 1)
    # ---- the frame plate that carries the two tape spindles, on the inner side, with lightening holes
    for s_ in (1, -1):
        p.slab(
            "Hardware",
            frame((-1.75, -5.6, 0), Y, Z),
            [(-1.0, -0.4 * s_), (1.0, -0.4 * s_), (0.75, 2.9 * s_), (-0.75, 2.9 * s_)][::s_],
            0.4,
            0.09,
        )
        for k in (0.95, 1.75):
            xr(p, "Primary", -1.36, -1.2, -5.6, k * s_, 0.12, 0.3, 0.05, 16)
    yr(p, "Hardware", -6.15, -5.05, 0.9, 1.25, 0.12)
    pipe(p, "Hardware", [(-1.55, -5.6, 0.9), (-1.0, -5.6, 0.9)], 0.3, 8, 1)
    pipe(p, "Hardware", [(-1.55, -5.6, -0.9), (-1.0, -5.6, -0.9)], 0.3, 8, 1)

    # ---- the two rolls of tape: wound layers that show on the face, cardboard core, spindle and wing nut
    def roll(name, ch, z, seed):
        q = b.node(name, (0, -5.6, z), None, 0.04)
        R = 1.62
        xr(q, ch, -1.25, 1.35, 0, 0, 0.78, R, 0.16, 48)
        for k, r in enumerate((0.98, 1.17, 1.34, 1.50)):
            xr(q, ch, 1.30, 1.41 + 0.02 * (k % 2), 0, 0, r - 0.045, r + 0.045, 0.03, 48)
            xr(q, ch, -1.31, -1.22, 0, 0, r - 0.045, r + 0.045, 0.03, 40)
        xr(q, "Gold", -1.33, 1.55, 0, 0, 0.56, 0.80, 0.06, 36)
        for i in range(3):
            a = TAU * i / 3 + seed
            q.slab(
                "Hardware" if ch == "Secondary" else "Ivory",
                frame((1.34, 0, 0), Y, Z) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((1.24, 0, 0)),
                box(-0.34, -0.15, 0.34, 0.15, 0.07),
                0.12,
                0.02,
            )
        # hub: a three arm star, spindle and wing nut
        for i in range(3):
            a = TAU * i / 3 + seed + 0.5
            q.slab(
                "Detail",
                frame((1.45, 0, 0), Y, Z) @ Matrix.Rotation(a, 4, "Z"),
                [(0, -0.17), (0.72, -0.12), (0.72, 0.12), (0, 0.17)],
                0.2,
                0.04,
            )
        xs(q, "Hardware", 1.4, 2.0, 0, 0, [(0, 0.36), (0.6, 0.36), (0.65, 0.26), (1, 0.24)], 6)
        for s_ in (1, -1):
            q.slab(
                "Detail",
                frame((1.95, 0, 0), Y, Z) @ Matrix.Rotation(seed * 2 + (0 if s_ > 0 else math.pi), 4, "Z"),
                [(0.1, -0.09), (0.62, -0.2), (0.68, 0.2), (0.1, 0.09)],
                0.22,
                0.05,
            )
        xs(p, "Detail", -1.7, -1.25, -5.6, z, [(0, 0.5), (1, 0.42)], 14)

    roll("rollA", "Secondary", 2.36, 0.4)
    roll("rollB", "Red", -2.36, 1.3)

    # a loose end of each roll runs forward and is stuck onto the housing, with a torn end
    def tape(q, ch, pts, w, wide, torn=True, th=0.07):
        P_ = _curve([Vector(x) for x in pts], 5)
        q.bent(ch, P_, [w] * len(P_), th, wide, 0.02)
        if torn:
            e, d = P_[-1], (P_[-1] - P_[-2]).normalized()
            W = Vector(wide).normalized()
            for i in range(5):
                x = -w / 2 + w * (i + 0.5) / 5
                q.bent(ch, [e + W * x - d * 0.05, e + W * x + d * (0.22 + 0.2 * ((i * 7) % 3) / 2)], [w / 5 * 0.9, 0.04], th * 0.8, W, 0.01)

    from kit.kit import _curve

    tape(p, "Secondary", [(0.3, -5.3, 3.99), (0.3, -4.2, 3.55), (0.3, -3.2, 2.2), (0.3, -2.3, 1.96), (0.3, -1.2, 1.96)], 1.5, X)
    tape(p, "Red", [(-0.1, -5.3, -3.99), (-0.1, -4.2, -3.5), (-0.1, -3.2, -2.1), (-0.1, -2.2, -1.96), (-0.1, -0.9, -1.96)], 1.5, X)
    # ---- the feed box: a cracked yellow housing, with the drive gears open on the outer side
    fb = frame((-1.55, -1.7, 0), Y, Z)
    p.slab("Primary", fb, box(-1.95, -1.85, 1.75, 1.85, 0.5), 2.0, 0.22)
    p.slab("Hardware", frame((0.4, -1.7, 0), Y, Z), box(-1.6, -1.3, 1.5, 1.3, 0.4), 0.3, 0.07)
    for z in (1.8, -1.8):
        p.slab(
            "Hardware",
            frame((-0.55, -1.7, z), X, Y) if z > 0 else frame((-0.55, -1.7, z - 0.2), X, Y),
            box(-0.8, -1.2, 0.8, 1.2, 0.2),
            0.2,
            0.05,
        )
        for x, y in ((-1.1, -2.6), (-1.1, -0.8), (0.05, -2.6), (0.05, -0.8)):
            p.bolt(frame((x, y, z + (0.2 if z > 0 else -0.2)), X if z > 0 else -Vector(X), Y), 0, 0, 0, 0.15)

    def gear(name, y, z, R, n, ph, ch="Detail"):
        q = b.node(name, (1.0, y, z), None, 0.02)
        o = []
        for i in range(n):
            for k, r in ((0.0, R * 0.84), (0.18, R), (0.45, R), (0.64, R * 0.84)):
                a = TAU * (i + k) / n + ph
                o.append((math.cos(a) * r, math.sin(a) * r))
        q.slab(ch, frame((-0.22, 0, 0), Y, Z), o, 0.55, 0.05)
        xr(q, "Hardware", 0.32, 0.48, 0, 0, R * 0.5, R * 0.7, 0.04, 28)
        for i in range(5):
            a = TAU * i / 5
            xr(q, "Hardware", 0.30, 0.37, math.cos(a) * R * 0.36, math.sin(a) * R * 0.36, 0.03, R * 0.13, 0.01, 10)
        xs(q, "Copper", 0.3, 0.75, 0, 0, [(0, R * 0.28), (0.7, R * 0.28), (1, R * 0.18)], 6)

    gear("gearA", -2.1, 0.98, 1.04, 14, 0)
    gear("gearB", -2.1, -0.98, 1.04, 14, math.pi / 14, "Copper")
    # the motor: a small can that drives the upper gear through a pinion, on the outer front corner
    gear("gearC", -0.55, 0.3, 0.62, 8, 0.1, "Accent")
    spun(
        p,
        "Accent",
        (1.35, -0.55, 0.3),
        (2.55, -0.55, 0.3),
        [(0, 0.34), (0.25, 0.34), (0.3, 0.66), (0.36, 0.72), (0.9, 0.72), (0.94, 0.6), (1, 0.5)],
        24,
    )
    for k in (0.5, 0.68, 0.86):
        xr(p, "Hardware", 1.35 + 1.2 * k - 0.04, 1.35 + 1.2 * k + 0.04, -0.55, 0.3, 0.6, 0.8, 0.02, 24)
    xs(p, "Copper", 2.5, 2.8, -0.55, 0.3, [(0, 0.2), (1, 0.12)], 8)
    braid(p, [(2.6, -0.55, 0.55), (2.9, -1.3, 1.5), (2.2, -2.8, 2.1), (0.9, -3.6, 1.55), (0.1, -3.5, 1.2)], 0.15, "Gold", "Hardware")
    # ---- the heater block: cooling fins front and rear, a glass melt chamber between four bolted bars
    yr(p, "Primary", 0.0, 0.75, 0.6, 2.02, 0.2)
    yr(p, "Primary", 4.2, 4.95, 0.6, 2.02, 0.2)
    for y in (0.3, 4.5):
        yr(p, "Hardware", y, y + 0.14, 1.9, 2.1, 0.04)
        boltring(p, yv(0.0 if y < 1 else 4.19), Z if y < 1 else X, X if y < 1 else Z, 1.62, 8, 0.13)
    # yellow cheeks over the front fins, four of them, so the fins show in the gaps
    for i in range(4):
        a = TAU * i / 4
        e, t = E2(a)
        pts = [P(a, r, y) for y, r in ((4.6, 2.08), (5.3, 2.05), (6.0, 1.68), (6.5, 1.3))]
        p.bent("Primary", pts, [1.6, 1.55, 1.15, 0.75], 0.22, t, 0.06)
        for k, (y, r) in enumerate(((5.05, 2.17), (5.75, 1.95))):
            p.bolt(face(P(a, r, y), t, yv(1), e), 0, 0, 0, 0.15)
    for k in range(3):
        y = 0.9 + k * 0.3
        yr(p, "Detail", y, y + 0.14, 0.6, 2.05 - 0.08 * k, 0.04)
    for k in range(5):
        y = 5.05 + k * 0.3
        yr(p, "Detail", y, y + 0.13, 0.4, 1.9 - 0.17 * k, 0.04)
    m = b.node("melt")
    spun(m, "Glow", yv(1.65), yv(4.3), [(k / 18, 1.38) for k in range(19)], 40)
    # bubbles that stick in the melt
    for k in range(16):
        a, y = k * 2.399, 2.05 + 2.0 * ((k * 0.618) % 1)
        m.ball("Glow", (math.cos(a) * 1.36, y, math.sin(a) * 1.36), 0.1 + 0.11 * ((k * 0.291) % 1), 8)
    yr(p, "Copper", 1.68, 1.98, 1.3, 1.62, 0.07)
    yr(p, "Copper", 3.85, 4.17, 1.3, 1.62, 0.07)
    for a in (0.82, -0.82, 2.32, -2.32):
        pipe(p, "Hardware", [P(a, 1.72, 0.5), P(a, 1.72, 4.6)], 0.2, 8, 1)
        for y in (0.02, 4.88):
            p.bolt(face(P(a, 1.55, y), E2(a)[1], E2(a)[0], yv(1 if y > 1 else -1)), 0, 0, 0, 0.19)
    # ---- toaster elements above and below the chamber: a mica card on posts, wound with red hot wire
    t_ = b.node("toast")
    for s_ in (1, -1):
        z = 2.42 * s_
        p.slab("Ivory", frame((0, 2.6, z - 0.07), X, Y), box(-1.05, -1.55, 1.05, 1.55, 0.25), 0.14, 0.03)
        for x in (-0.85, 0.85):
            for y in (1.25, 3.95):
                spun(p, "Detail", (x, y, 1.5 * s_), (x, y, z + 0.2 * s_), [(0, 0.14), (0.85, 0.14), (0.9, 0.24), (1, 0.2)], 8)
        for x in (-1.14, 1.14):
            pipe(p, "Hardware", [(x, 1.1, z), (x, 4.1, z)], 0.12, 6, 1)
        pts = []
        for i in range(10):
            y = 1.4 + i * 0.27
            a, c = (-0.82, 0.82) if i % 2 == 0 else (0.82, -0.82)
            pts += [(a, y, z + 0.17 * s_), (c, y, z + 0.17 * s_)]
        pipe(t_, "Glow", pts, 0.075, 6, 1)
        pipe(p, "Red", [(0.9, 1.1, z), (1.2, 0.6, z - 0.15 * s_), (1.2, -0.1, 1.7 * s_), (0.4, -0.6, 1.55 * s_)], 0.12, 8, 5)
    # ---- the neck: a ceramic insulator wound with a glowing coil, then the brass nozzle
    spun(p, "Hardware", yv(6.45), yv(7.9), [(0, 0.55), (0.06, 0.72), (0.94, 0.68), (1, 0.5)], 24)
    for k in range(4):
        yr(p, "Ivory", 6.72 + k * 0.28, 6.82 + k * 0.28, 0.5, 0.80, 0.02)
    c = b.node("coils")
    coil(c, "Glow", yv(6.66), yv(7.72), 0.9, 5, 0.075, 8, 18)
    for y in (6.42, 7.8):
        yr(p, "Hardware", y, y + 0.22, 0.5, 1.02, 0.06)
    for a in (0.82, -0.82, 2.32, -2.32):
        pipe(p, "Detail", [P(a, 1.55, 4.8), P(a, 1.25, 6.2), P(a, 0.95, 6.5)], 0.1, 6, 4)
    spun(p, "Copper", yv(8.0), yv(8.55), [(0, 0.72), (0.15, 0.86), (0.85, 0.86), (1, 0.7)], 6)
    spun(p, "Copper", yv(8.55), yv(9.9), [(0, 0.62), (0.1, 0.66), (0.2, 0.52), (0.55, 0.46), (0.6, 0.36), (0.95, 0.22), (1, 0.2)], 24)
    for y in (8.68, 8.92):
        yr(p, "Copper", y, y + 0.1, 0.3, 0.66, 0.03)
    tp = b.node("tip")
    spun(tp, "Glow", yv(9.88), yv(9.99), [(0, 0.17), (1, 0.1)], 12)
    # the drop of glue that hangs from the nozzle
    spun(
        tp,
        "Glow",
        (0, 9.62, -0.18),
        (0, 9.62, -0.95),
        [(0, 0.07), (0.3, 0.09), (0.5, 0.2), (0.68, 0.32), (0.82, 0.33), (0.94, 0.24), (1, 0.05)],
        16,
    )
    b.spots["tip"] = [0, 10.0, 0]
    # ---- the cooking thermometer: a long stem into the chamber, the dial turned to the outer side
    spun(p, "Detail", (0.55, 5.0, 1.2), (1.55, 5.35, 2.4), [(0, 0.1), (1, 0.1)], 8)
    spun(p, "Copper", (0.68, 5.06, 1.4), (0.9, 5.16, 1.72), [(0, 0.26), (0.7, 0.26), (1, 0.16)], 6)
    gauge(p, face((1.7, 5.4, 2.55), Y, Z, X), 0.98, "Detail", "Ivory", 1.9)
    # ---- the housing is cracked and held with tape
    for s_ in (1, -1):
        crack = [(0.73, -3.0, 1.25 * s_), (0.73, -2.75, 0.8 * s_), (0.73, -3.0, 0.45 * s_), (0.73, -2.8, 0.05 * s_)]
        pipe(p, "Hardware", crack, 0.06, 5, 1)
    tape(p, "Secondary", [(0.78, -3.55, -0.9), (0.78, -3.0, 0.1), (0.78, -2.45, 1.7), (0.45, -2.3, 1.92)], 0.62, (0, 1, -0.5))
    tape(p, "Red", [(0.80, -3.55, 0.55), (0.80, -2.9, -0.3), (0.80, -2.5, -1.7), (0.45, -2.35, -1.92)], 0.55, (0, 1, 0.75))
    tape(p, "Secondary", [(-1.0, -0.55, 1.93), (0, -0.75, 2.01), (0.62, -0.95, 1.75), (0.66, -1.15, 1.0)], 0.66, Y, False)
    # clamp rings and a rating plate, a red patch of tape around the rear fins
    for k, a0 in enumerate((2.35, -0.75)):
        p.bent("Red" if k else "Secondary", [P(a0 + 1.5 * i / 10, 2.0, 0.38) for i in range(11)], [0.62] * 11, 0.1, Y, 0.02)
    label(p, face((-0.6, 0.05, 2.03), X, Y, Z), 1.3, 0.7, "Ivory", 2, 7)
    # supports between the feed box and the rails, and struts to the heater
    for a in (0.82, 2.32, -0.82, -2.32):
        pipe(p, "Hardware", [P(a, 1.45, -0.1), P(a, 1.7, 0.5)], 0.24, 8, 1)
    yr(p, "Accent", -3.8, -3.3, 0.9, 1.55, 0.12)
    boltring(p, yv(-3.82), Z, X, 1.3, 6, 0.12)
    stripes(p, frame((-0.5, 0.02, -1.95), X, -Vector(Y)), 1.8, 0.5, 5)
    b.round = (1, 2)
    b.shine = dict(
        Primary=(0.2, 0.42),
        Secondary=(0.85, 0.3),
        Accent=(0.3, 0.4),
        Detail=(0.9, 0.26),
        Copper=(0.95, 0.25),
        Red=(0.25, 0.38),
        Gold=(0.05, 0.7),
        Ivory=(0.05, 0.5),
    )
    chips(p, 30, 3, "Primary", 0.7)
    return b
