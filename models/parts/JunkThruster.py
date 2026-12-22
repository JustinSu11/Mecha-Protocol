"""Junk thruster, "Water Heater". A gas water heater on its side, burner end backwards. The mech is at +y, the flame goes to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#c9bd9c",
    Secondary="#2a7c85",
    Accent="#a83c18",
    Hardware="#231f1d",
    Detail="#9a968e",
    Copper="#d0743a",
    Red="#c3221c",
    Gold="#f0b41e",
    Ivory="#efe8d6",
    Foam="#e8a838",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold", "Foam"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
# Roblox draws Neon with much more contrast by day, so a glow starts out paler than it should look.
GLOW = "#ff8a4a"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def heat(point, _facing):
    """The lining glows bright deep inside and dark red at its lip."""
    hot = min(1, max(0, (point.y + 9.6) / 2.2))
    return (0.42 + 0.58 * hot, 0.16 + 0.84 * hot, 0.1 + 0.9 * hot**2)


SHADES = {"Glow": heat}


def build():
    b = Remake("JunkThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    rr = random.Random(4)
    R = 4.75
    # the inner tank, black and welded, which shows where the jacket is gone
    spun(p, "Hardware", yv(8.2), yv(-5.6), [(0, 1.6), (0.025, 3.0), (0.07, 3.9), (0.12, 4.2), (0.88, 4.2), (0.95, 3.9), (1, 3.2)], 40)
    for y in (4.9, 0.8, -3.2):
        tube(p, "Detail", [(y - 0.13, 4.1), (y - 0.09, 4.3), (y, 4.36), (y + 0.09, 4.3), (y + 0.13, 4.1)], 40)
    for i in range(46):  # a lengthwise weld that was done by hand
        e, t = across(1.02 + 0.012 * math.sin(i * 2.1))
        p.rivet(frame(e * 4.17 + yv(-4.6 + i * 0.2), yv(1), t), 0, 0, 0, 0.13, True)
    # the sheet metal jacket: three sheets, one from another heater, and a torn opening between them
    A = lambda q, ch, y0, y1, a0, a1, r=R, h=0.3, n=22: arc(q, ch, along(yv(y0), yv(y1)), r - h, r, a0, a1, 0, abs(y1 - y0), 0.06, n)

    def sheet(ch, y0, y1, a0, a1, torn=0, seed=1, n=30):
        """A bent sheet with a rolled lip at both ends. The torn end runs in and out."""
        d = random.Random(seed)
        rings = []
        wob = [d.uniform(-1, 1) for _ in range(n + 1)]
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            e, _ = across(a)
            w = (wob[k] * 0.55 + wob[max(0, k - 1)] * 0.3) * torn
            dent = -0.22 * math.exp(-(((a - (a0 + a1) / 2 - 0.3) / 0.22) ** 2))
            curl = 0.28 * torn * max(0, wob[k])
            r0, r1 = R + dent, R + dent
            ys = [
                (y0 + 0.02, 0.12),
                (y0 + 0.3, 0.16),
                (y0 + 0.42, 0),
                (y1 - 0.42 + w, 0 + curl * 0.3),
                (y1 - 0.3 + w, 0.16 * (1 - torn) + curl),
                (y1 + w, 0.1 * (1 - torn) + curl * 1.7),
            ]
            rings.append([tuple(e * (r1 + o) + yv(y)) for y, o in ys] + [tuple(e * (r1 + o - 0.22) + yv(y)) for y, o in reversed(ys)])
        p.loft(ch, FLAT, rings)

    sheet("Primary", 7.4, 1.7, 1.75, 6.9, 0, 3)
    sheet("Primary", 1.45, -5.2, 2.05, 5.0, 0, 5)
    sheet("Secondary", 1.55, -5.3, 5.08, 7.35, 0, 8)
    sheet("Primary", 7.35, 3.4, 0.72, 1.68, 1, 11, 14)
    # rust-red bands with a clamp that hold it all to the mech
    for y in (6.1, -0.2, -4.6):
        hoop(p, "Accent", y, y + 0.75, R - 0.1, R + 0.22, 0.07, 56)
        for a in (0.15, math.pi + 0.15):
            e, t = across(a)
            f = face(e * (R + 0.15) + yv(y + 0.37), t, yv(1), e)
            p.slab("Hardware", f, box(-0.75, -0.55, 0.75, 0.55, 0.15), 0.5, 0.08)
            p.bolt(f, 0.3, 0, 0.5, 0.24)
            p.bolt(f, -0.35, 0, 0.5, 0.24)
    # a riveted patch, half off, over the old brand plate
    e, t = across(3.6)
    f = face(e * (R - 0.02) + yv(-2.6), t, yv(1), e)
    p.patch("Secondary", f, 0, 0, 2.4, 2.0, 0.12)
    e, t = across(2.6)
    f = face(e * (R - 0.03) + yv(4.3), t, yv(1), e)
    p.patch("Accent", f, 0, 0, 1.9, 1.5, -0.2, True)
    # front: the mounting plate against the mech, with four gussets
    spun(p, "Hardware", yv(10), yv(8.7), [(0, 3.9), (0.12, 4.15), (0.85, 4.15), (1, 3.8)], 8)
    spun(p, "Hardware", yv(9), yv(7.4), [(0, 2.6), (1, 3.4)], 24)
    for i in range(4):
        e, t = across(TAU * i / 4 + 0.4)
        p.slab(
            "Hardware", frame(e * 1.5 + yv(8.8) - t * 0.25, e, yv(-1)), [(0, 0), (2.5, 0), (2.6, 0.5), (2.3, 2.0), (1.0, 2.0)], 0.5, 0.08
        )
        boltring(p, e * 3.45 + yv(8.72), t, e, 0.01, 1, 0.3)
    # the burner end: the flue turned into a nozzle. A skirt with air slots, then a flared cone hammered from sheet
    spun(p, "Hardware", yv(-5.2), yv(-6.4), [(0, 4.3), (0.2, 4.5), (0.7, 4.5), (1, 4.1)], 40)
    for i in range(18):  # air slots around the combustion chamber, one bent out
        a = TAU * i / 18
        e, t = across(a)
        p.slab(
            "Accent" if i % 7 == 3 else "Detail",
            face(e * (4.05 + (0.35 if i == 5 else 0)) + yv(-7.05), t, yv(1), e),
            box(-0.5, -0.75, 0.5, 0.75, 0.15),
            0.38,
            0.08,
        )
    tube(p, "Hardware", [(-6.2, 3.3), (-6.2, 4.12), (-7.9, 4.12), (-7.9, 3.3)], 36)
    tube(
        p,
        "Hardware",
        [
            (-7.7, 3.35),
            (-7.7, 4.45),
            (-7.95, 4.6),
            (-8.25, 4.45),
            (-8.3, 3.95),
            (-10.3, 4.5),
            (-10.65, 4.85),
            (-10.9, 4.8),
            (-10.85, 4.5),
            (-10.3, 4.2),
            (-8.2, 3.6),
            (-8.1, 3.35),
        ],
        44,
    )
    for a in (0.6, 2.9, 4.6):
        e, t = across(a)
        f = face(e * 4.24 + yv(-9.3), t, (yv(-1) * 2.2 + e).normalized(), e)
        p.patch("Secondary" if a > 4 else "Detail", f, 0, 0, 1.5, 1.3, 0.1)
    hoop(p, "Accent", -9.05, -8.75, 3.9, 4.45, 0.08, 44)
    hoop(p, "Accent", -10.95, -10.6, 4.4, 5.0, 0.1, 44)
    for i in range(9):
        e, t = across(TAU * i / 9 + 0.2)
        p.horn("Detail", [e * 4.35 + yv(-8.3), e * 4.45 + yv(-9.4), e * 4.9 + yv(-10.7)], [0.16, 0.2, 0.16], 6)
    # inside: the round burner with its ring of ports, three spider arms and the pilot
    c = b.node("burner", (0, 0, 0))
    spun(c, "Hardware", yv(-6.4), yv(-7.6), [(0, 0.9), (0.5, 1.0), (0.55, 2.3), (0.7, 2.5), (0.9, 2.45), (1, 2.0)], 32)
    spun(c, "Detail", yv(-7.5), yv(-7.9), [(0, 0.8), (0.8, 0.7), (1, 0.3)], 20)
    for i in range(20):
        e, _ = across(TAU * i / 20)
        spun(c, "Detail", e * 2.05 + yv(-7.55), e * 2.05 + yv(-7.82), [(0, 0.19), (1, 0.13)], 8)
    for i in range(3):
        e, _ = across(TAU * i / 3 + 0.3)
        p.horn("Hardware", [e * 1.0 + yv(-6.6), e * 3.6 + yv(-6.5)], [0.3, 0.3], 8)
    g = b.node("hot", (0, 0, 0))
    tube(g, "Glow", [(-7.62, 2.12), (-7.62, 2.28), (-7.72, 2.28), (-7.72, 2.12)], 32)
    # the gas line: a control box with its red knob, and copper pipe to the burner
    e, t = across(0.35)
    f = face(e * (R - 0.2) + yv(-3.0), t, yv(1), e)
    p.slab("Hardware", f, box(-1.25, -1.5, 1.25, 1.5, 0.25), 1.25, 0.14)
    p.slab("Detail", f, box(-0.95, -1.2, 0.95, 0.2, 0.12), 1.36, 0.05)
    o = f @ Vector((0, 0.75, 1.2))
    spun(p, "Accent", o, o + e * 0.7, [(0, 0.62), (0.15, 0.74), (0.8, 0.7), (1, 0.55)], 10)
    p.slab(
        "Primary",
        frame(o + e * 0.68, t, yv(1)) if t.cross(yv(1)).dot(e) > 0 else frame(o + e * 0.68, -t, yv(1)),
        box(-0.09, -0.5, 0.09, 0.5),
        0.1,
        0.02,
    )
    P = lambda a, r, y: across(a)[0] * r + yv(y)
    p.hose(
        [P(0.35, 5.45, -4.4), P(0.36, 5.55, -5.6), P(0.45, 5.3, -6.6), P(0.52, 4.6, -7.2), P(0.55, 3.2, -7.0), P(0.55, 1.6, -6.7)],
        0.27,
        "Accent",
    )
    p.hose([P(0.2, 5.3, -4.4), P(0.12, 5.5, -5.8), P(0.1, 4.9, -6.9), P(0.12, 3.0, -7.6), P(0.1, 2.75, -8.0)], 0.13, "Accent")
    # two water stubs and the relief valve with its lever and its long drip pipe, on the bare side
    for a, y in ((1.12, 6.9), (4.3, 7.9)):
        e, t = across(a)
        spun(
            p,
            "Detail",
            e * 3.6 + yv(y - 0.3),
            e * 5.75 + yv(y - 0.3),
            [(0, 0.52), (0.45, 0.52), (0.47, 0.8), (0.62, 0.8), (0.64, 0.52), (0.9, 0.55), (0.92, 0.68), (1, 0.6)],
            12,
        )
    e, t = across(1.0)
    c0 = e * 4.1 + yv(2.6)
    spun(p, "Accent", c0, c0 + e * 1.35, [(0, 0.7), (0.2, 0.7), (0.25, 0.5), (0.6, 0.62), (1, 0.45)], 6)
    p.slab("Detail", face(c0 + e * 1.35, t, yv(1), e), box(-0.22, -0.2, 0.22, 1.5, 0.1), 0.16, 0.04)
    p.hose(
        [
            c0 + e * 0.75,
            c0 + e * 0.8 - t * 1.0 + yv(-0.2),
            c0 + e * 0.55 - t * 1.25 + yv(-1.6),
            c0 + e * 0.5 - t * 1.2 + yv(-4.2),
            c0 + e * 0.7 - t * 1.0 + yv(-6.2),
        ],
        0.24,
        "Detail",
    )
    b.spots["drip"] = list(c0 + e * 0.75 - t * 0.95 + yv(-6.45))
    b.spots["pilot"] = list(P(0.1, 2.75, -8.0))
    b.shine = dict(
        Primary=(0.15, 0.5),
        Secondary=(0.2, 0.45),
        Accent=(0.35, 0.55),
        Detail=(0.8, 0.35),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.15, 0.5),
        Ivory=(0, 0.5),
        Foam=(0, 0.95),
    )
    # in the torn opening: the copper coil that heats the water, and yellow foam that bulges out at its edge
    S_ = lambda a, y, r=4.5: across(a)[0] * r + yv(y)
    pts = []
    for i in range(9):
        y = 2.6 - i * 0.82
        a, c = (0.86, 1.56) if i % 2 == 0 else (1.56, 0.86)
        pts += [S_(a, y), S_((a + c) / 2, y, 4.62), S_(c, y)]
    pipe(p, "Copper", pts, 0.23, 10, 4)
    d = random.Random(3)
    for a in (0.74, 1.70):
        pipe(
            p,
            "Foam",
            [S_(a + d.uniform(-0.03, 0.03), 3.2 - i * 0.42, 4.72 + d.uniform(-0.08, 0.16)) for i in range(20)],
            lambda t: 0.20 + 0.13 * abs(math.sin(t * 31)) + 0.07 * abs(math.sin(t * 77)),
            8,
            3,
        )
    pipe(
        p,
        "Foam",
        [S_(0.74 + i * 0.07, 3.35 + d.uniform(-0.1, 0.1), 4.7) for i in range(14)],
        lambda t: 0.22 + 0.12 * abs(math.sin(t * 23)),
        8,
        3,
    )
    # two old gas bottles strapped into the corners, each with its own valve, feed the burner
    for n_, (a, ch) in enumerate(((2.36, "Accent"), (5.50, "Accent"), (3.93, "Secondary"))):
        e, t = across(a)
        c0 = e * 6.22
        r = 1.22
        spun(
            p,
            ch,
            c0 + yv(5.6),
            c0 + yv(-2.6),
            [
                (0, 0.35),
                (0.03, 0.8),
                (0.08, 1.08),
                (0.14, r),
                (0.49, r),
                (0.495, r + 0.07),
                (0.51, r + 0.07),
                (0.515, r),
                (0.86, r),
                (0.92, 1.08),
                (0.97, 0.8),
                (1, 0.4),
            ],
            28,
        )
        spun(p, "Detail", c0 + yv(-2.5), c0 + yv(-3.5), [(0, 0.38), (0.5, 0.38), (0.52, 0.28), (1, 0.28)], 12)
        spun(
            p, "Red", c0 + yv(-3.05) + e * 0.2, c0 + yv(-3.05) + e * 0.95, [(0, 0.18), (0.55, 0.18), (0.6, 0.5), (0.8, 0.56), (1, 0.48)], 8
        )
        for y in (3.9, -0.6):
            tube(
                p,
                "Hardware",
                [(y0, r0) for y0, r0 in ((-0.24, r), (-0.24, r + 0.15), (0.24, r + 0.15), (0.24, r))],
                28,
                Matrix.Translation(c0 + yv(y)),
            )
            f = face(c0 + yv(y) - t * (r + 0.1), e, yv(1), -t)
            p.slab("Hardware", f, box(-1.15, -0.24, 0.4, 0.24, 0.06), 0.24, 0.05)
            p.bolt(f, 0.1, 0, 0.22, 0.15)
        label(p, face(c0 + e * (r - 0.03) + yv(2.2), t, yv(1), e), 1.15, 1.7, "Ivory", 4, n_ + 5)
        pipe(
            p,
            "Copper",
            [c0 + yv(-3.4), c0 + yv(-4.4), e * 5.6 + yv(-5.6), e * 4.9 + yv(-6.6), e * 3.6 + yv(-7.1), e * 2.0 + yv(-6.9)],
            0.2,
            10,
            5,
        )
        fitting(p, c0 + yv(-3.45), yv(-1), 0.22, "Gold", "Detail")
    # signs and dials of the old owner: a rating plate, warning stripes and a pressure gauge
    G = lambda a, y, r=R: face(across(a)[0] * r + yv(y), across(a)[1], yv(1), across(a)[0])
    label(p, G(0.12, 4.2, R - 0.03), 2.0, 2.5, "Gold", 6, 2)
    gauge(p, G(-0.35, 1.2, R + 0.15), 0.95, "Accent")
    label(p, G(-0.40, 4.2, R - 0.03), 1.7, 1.5, "Red", 3, 9)
    label(p, G(4.6, 2.0, R - 0.03), 2.2, 1.6, "Gold", 4, 4)
    gauge(p, G(1.95, 0.4, R + 0.1), 0.8, "Copper", turn=1.9)
    label(p, G(2.95, 1.0, R - 0.03), 1.9, 2.4, "Red", 5, 6)
    for a in (-0.05, 1.95, 3.1, 4.35):
        stripes(p, G(a, -4.95 + 0.72, R + 0.20), 2.5, 0.5, 5)
    for a, y in ((-0.62, -2.4), (3.2, -2.4), (4.95, -2.2)):
        p.vent(G(a, y, R - 0.08), 2.0, 2.4, 6)
    for y in (1.57, 7.35):
        bead(p, [across(TAU * i / 40 + 1.9)[0] * (R + 0.05) + yv(y) for i in range(33 if y < 2 else 41)], 0.10, "Detail", 1)
    for i in range(30):
        a = TAU * i / 30
        p.rivet(G(a, 8.0 - 0.95, R + 0.02), 0, 0, 0, 0.12)
        p.rivet(G(a, -5.0 + 0.05, R + 0.02), 0, 0, 0, 0.12) if i % 2 else None
    # the nozzle: eight hammered petals over the cone, burnt at their ends, and a glowing lining
    for i in range(8):
        a = TAU * i / 8 + 0.1
        e, t = across(a)
        o = lambda r, y: e * r + yv(y)
        p.bent(
            ("Accent", "Detail", "Secondary", "Accent", "Primary", "Detail", "Accent", "Detail")[i],
            [o(4.35, -8.35), o(4.55, -9.1), o(4.95, -10.0), o(5.5, -10.75)],
            [2.5, 2.7, 3.0, 2.5],
            0.2,
            t,
            0.06,
        )
        for k in (-0.9, 0.9):
            p.rivet(face(o(4.52, -8.75) + t * k, t, yv(1), e), 0, 0, 0, 0.13)
    q = b.node("liner")
    tube(q, "Glow", [(-8.25, 3.45), (-8.25, 3.55), (-10.6, 4.35), (-10.6, 4.25)], 40)
    chips(p, 150, 3, "Primary", 1.25)
    chips(p, 80, 4, "Secondary", 1.2)
    chips(p, 90, 5, "Accent", 1.0)
    return b
