"""Street thruster, "Nitro Bottle". A drag racer's nitrous system as a rocket: one blue bottle feeds four solenoids, which spray it
through a lit sight glass into a finned chamber and a tuned bell. The mech is at +y, the flame goes to -y"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#1757d6",
    Secondary="#c9d0d8",
    Accent="#d8251f",
    Hardware="#1d1e22",
    Detail="#b9bec6",
    Copper="#c8713a",
    Red="#e0241c",
    Gold="#f4b221",
    Ivory="#f2ede0",
)
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary", "Ivory"))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#7fd4ff"
PLAIN = 9000


def cold(point, _facing):
    """The sight glass is deep blue, and the bell's lining goes from white deep inside to violet at its lip."""
    if point.y > -4.5:
        return (0.3, 0.2, 0.7) if -3.4 < point.y < -2.0 else (0.45, 0.4, 0.85)
    # violet at the lip, blue on most of the way, white-blue only at the very bottom
    deep = min(1, max(0, (point.y + 9.5) / 2.6))
    stops = ((0.0, (0.13, 0.015, 0.36)), (0.45, (0.06, 0.03, 0.55)), (0.72, (0.03, 0.14, 0.75)), (1.0, (0.7, 0.9, 1.0)))
    for (a, low), (b, high) in zip(stops, stops[1:]):
        if deep <= b:
            return tuple(c + (h - c) * (deep - a) / (b - a) for c, h in zip(low, high))


SHADES = {"Glow": cold}


def radial(a, r, y):
    """A point at an angle around the thrust axis."""
    return across(a)[0] * r + yv(y)


def outward(a, r, y):
    """A plane on a round surface, its x around the axis and its y to the front."""
    e, t = across(a)
    return face(e * r + yv(y), t, yv(1), e)


def build():
    b = Remake("StreetThruster", (12, 20, 12), PAINTS, MESHES)
    p = b.main
    corners = [TAU * i / 4 + TAU / 8 for i in range(4)]

    # The mount: an eight-sided plate against the mech, and a stepped boss the bottle's bottom sits in
    spun(p, "Hardware", yv(10), yv(9.1), [(0, 4.5), (0.15, 4.9), (0.85, 4.9), (1, 4.5)], 8)
    spun(p, "Detail", yv(9.15), yv(8.7), [(0, 3.9), (1, 3.7)], 32)
    spun(p, "Hardware", yv(8.75), yv(7.9), [(0, 3.2), (0.6, 3.5), (1, 3.3)], 32)
    boltring(p, yv(9.1), (1, 0, 0), (0, 0, -1), 4.35, 8, 0.32, TAU / 16)

    # The bottle: a dished bottom, a long body, a round shoulder and the neck that points back
    R = 4.15
    spun(
        p,
        "Primary",
        yv(8.6),
        yv(-0.9),
        [
            (0, 2.4),
            (0.015, 3.4),
            (0.05, 4.0),
            (0.09, R),
            (0.66, R),
            (0.73, R - 0.1),
            (0.80, R - 0.45),
            (0.87, R - 1.15),
            (0.925, R - 2.0),
            (0.95, 1.3),
            (1, 1.2),
        ],
        48,
    )
    # polished rings at the ends of the painted body
    for y in (7.6, 2.05):
        hoop(p, "Detail", y, y + 0.22, R - 0.05, R + 0.1, 0.06, 56)
    # two steel bottle clamps, each with a red lining, a buckle and its screw
    for y in (5.9, 2.9):
        hoop(p, "Secondary", y, y + 0.9, R - 0.05, R + 0.28, 0.1, 56)
        hoop(p, "Hardware", y - 0.16, y + 0.02, R - 0.05, R + 0.15, 0.05, 56)
        hoop(p, "Hardware", y + 0.88, y + 1.06, R - 0.05, R + 0.15, 0.05, 56)
        for a in (math.pi / 2, -math.pi / 2):
            f = outward(a, R + 0.22, y + 0.45)
            p.slab("Hardware", f, box(-0.8, -0.5, 0.8, 0.5, 0.14), 0.4, 0.07)
            p.slab("Red", f, box(-0.22, -0.62, 0.22, 0.62, 0.08), 0.55, 0.06)
            p.bolt(f, -0.52, 0, 0.4, 0.2)
            p.bolt(f, 0.52, 0, 0.4, 0.2)
    # the tube frame that carries the chamber: four black bars with chrome collars, standing off the bottle
    for a in corners:
        pts = [
            radial(a, 3.7, 9.2),
            radial(a, 4.95, 8.0),
            radial(a, 5.05, 2.4),
            radial(a, 4.9, 0.6),
            radial(a, 3.95, -3.0),
            radial(a, 3.45, -5.2),
        ]
        pipe(p, "Hardware", pts, 0.36, 12, 5)
        for y, r in ((8.0, 4.95), (6.35, 5.0), (3.35, 5.03), (0.6, 4.9)):
            spun(p, "Detail", radial(a, r, y - 0.3), radial(a, r, y + 0.3), [(0, 0.42), (0.2, 0.55), (0.8, 0.55), (1, 0.42)], 12)
        for y in (6.35, 3.35):
            spun(p, "Secondary", radial(a, R - 0.1, y), radial(a, 4.9, y), [(0, 0.45), (0.5, 0.3), (1, 0.34)], 10)
    # the rear hoop of the frame, a flat ring with bolts
    hoop(p, "Accent", -5.55, -4.95, 3.0, 3.85, 0.12, 48)
    for i in range(12):
        a = TAU * i / 12 + 0.13
        p.bolt(frame(radial(a, 3.55, -5.55), across(a)[1], across(a)[0]), 0, 0, 0, 0.19)

    # The bottle's own dressing: rating plate, pressure gauge, warning stripes, a racing stripe of bright rivets
    label(p, outward(0.0, R - 0.02, 4.82), 3.2, 1.9, "Ivory", 5, 3)
    label(p, outward(math.pi, R - 0.02, 4.82), 3.0, 1.9, "Gold", 4, 8)
    for a in (0.0, math.pi):
        stripes(p, outward(a, R + 0.02, 7.05), 3.2, 0.62, 6)
        for k in range(9):
            for side in (-1, 1):
                p.rivet(outward(a + side * 0.42, R, 1.95 + k * 0.62), 0, 0, 0, 0.1)
    gauge(p, outward(0.08, R + 0.15, 1.5), 1.1, "Accent", turn=1.1)
    gauge(p, outward(math.pi - 0.08, R + 0.15, 1.5), 0.9, "Gold", turn=2.0)
    # the bottle heater: an orange blanket with its stitched seams and lead, warm round the top and bottom
    for a0 in (math.pi / 2, -math.pi / 2):
        for k in (-1, 1):
            a = a0 + k * 0.22
            pipe(p, "Gold", [radial(a, R + 0.08, 7.5), radial(a, R + 0.08, 2.3)], 0.2, 8, 1)
        for i in range(5):
            y = 2.7 + i * 1.1
            pipe(p, "Red", [radial(a0 + j * 0.055, R + 0.1, y + (0.35 if j % 2 else -0.35)) for j in range(-3, 4)], 0.13, 6, 1)

    # The bottle valve: a brass body on the neck, a red hand wheel and the burst disc
    spun(p, "Gold", yv(-0.75), yv(-1.55), [(0, 1.45), (0.2, 1.7), (0.8, 1.7), (1, 1.5)], 6)
    spun(p, "Detail", yv(-0.55), yv(-0.85), [(0, 1.55), (1, 1.75)], 24)
    for a, kind in ((math.pi / 2, "wheel"), (-math.pi / 2, "disc")):
        e, t = across(a)
        top = 3.35 if kind == "wheel" else 2.35
        spun(p, "Gold", radial(a, 1.3, -1.15), radial(a, top, -1.15), [(0, 0.55), (0.6, 0.5), (0.62, 0.68), (0.8, 0.68), (1, 0.4)], 12)
        if kind == "wheel":
            c = radial(a, top + 0.05, -1.15)
            pipe(p, "Red", [c + (t * math.cos(TAU * i / 24) + yv(1) * math.sin(TAU * i / 24)) * 1.15 for i in range(25)], 0.24, 8, 1)
            for i in range(3):
                d = t * math.cos(TAU * i / 3) + yv(1) * math.sin(TAU * i / 3)
                pipe(p, "Red", [c, c + d * 1.15], 0.15, 8, 1)
            spun(p, "Detail", c - e * 0.2, c + e * 0.4, [(0, 0.34), (0.7, 0.3), (1, 0.12)], 6)

    # The sight glass, the core: nitrous boils inside it, held by six polished rods between two collars
    g = b.node("core", (0, 0, 0))
    spun(g, "Glow", yv(-1.65), yv(-3.7), [(0, 1.7), (0.12, 2.15), (0.88, 2.15), (1, 1.7)], 32)
    for y0, y1 in ((-1.5, -2.0), (-3.35, -3.9)):
        hoop(p, "Detail", y1, y0, 2.05, 2.8, 0.12, 40)
        for i in range(8):
            a = TAU * i / 8
            p.bolt(frame(radial(a, 2.75, (y0 + y1) / 2), across(a)[1], yv(1)), 0, 0, 0, 0.14)
    for i in range(6):
        a = TAU * i / 6 + TAU / 12
        pipe(p, "Detail", [radial(a, 2.5, -1.6), radial(a, 2.5, -3.7)], 0.14, 8, 1)

    # The injector plate and the two solenoids of a wet kit, one for the nitrous and one for the fuel
    spun(p, "Hardware", yv(-3.85), yv(-4.7), [(0, 2.5), (0.2, 3.3), (0.8, 3.3), (1, 3.0)], 32)
    for i, a in enumerate((math.pi / 2, -math.pi / 2)):
        e, t = across(a)
        body = lambda y: e * 3.55 + yv(y)
        spun(p, "Gold", body(-4.5), body(-3.6), [(0, 0.5), (0.3, 0.72), (1, 0.72)], 6)
        spun(p, "Primary" if i else "Red", body(-3.6), body(-1.9), [(0, 0.82), (0.08, 0.95), (0.92, 0.95), (1, 0.8)], 20)
        for y in (-3.15, -2.35):
            hoop(p, "Hardware", y - 0.18, y + 0.18, 0.9, 1.04, 0.05, 20, Matrix.Translation(e * 3.55))
        spun(p, "Detail", body(-1.9), body(-1.45), [(0, 0.55), (0.6, 0.55), (1, 0.3)], 6)
        fitting(p, body(-1.5), yv(1) - e * 0.3, 0.22, "Primary", "Red")
        # the braided feed line from the valve to the solenoid
        braid(
            p,
            [e * 1.6 + yv(-1.0), e * 2.9 + yv(-0.3), e * 3.45 + yv(-0.35), e * 3.8 + yv(-0.8), e * 3.55 + yv(-1.4)],
            0.21,
            "Primary" if i else "Red",
        )
        # the hard line from the solenoid into the chamber
        pipe(p, "Copper", [body(-4.4), e * 3.75 + yv(-5.0), e * 3.45 + yv(-5.9), e * 2.7 + yv(-6.2)], 0.2, 10, 5)
        fitting(p, e * 2.95 + yv(-6.15), -e, 0.2, "Gold", "Detail")

    # two braided lines that sweep from the bottle valve past the glass to the chamber, one on each flank
    for a, col in ((0.42, "Primary"), (math.pi - 0.42, "Red"), (-0.42, "Red"), (math.pi + 0.42, "Primary")):
        e, t = across(a)
        braid(p, [e * 1.5 + yv(-0.8), e * 3.5 + yv(-0.9), e * 4.3 + yv(-2.6), e * 3.9 + yv(-4.3), e * 2.9 + yv(-5.0)], 0.21, "Gold", col)

    # The chamber: black, with a stack of bright cooling fins
    spun(p, "Hardware", yv(-4.6), yv(-6.8), [(0, 2.7), (1, 2.6)], 32)
    for i in range(5):
        y = -4.95 - i * 0.34
        r = 3.1 - abs(i - 2) * 0.1
        hoop(p, "Secondary", y - 0.09, y + 0.09, 2.5, r, 0.04, 40)
    # the throat collar
    hoop(p, "Gold", -7.0, -6.55, 2.3, 2.95, 0.12, 40)

    # The bell: thin steel that flares out, hollow, with stiffening rings and a red lip
    outer = [(-6.8, 2.6), (-7.5, 3.05), (-8.4, 3.85), (-9.2, 4.5), (-10.0, 4.95)]
    inner = [(y, r - 0.3) for y, r in reversed(outer)]
    tube(p, "Detail", outer + [(-10.0, 4.75)] + inner[1:] + [(-6.8, 2.15)], 56)
    for y, r in ((-7.55, 3.1), (-8.75, 4.17)):
        hoop(p, "Hardware", y - 0.14, y + 0.14, r - 0.15, r + 0.2, 0.06, 56)
    hoop(p, "Accent", -10.0, -9.6, 4.75, 5.3, 0.14, 56)
    for i in range(16):  # ribs that run down the outside of the bell
        a = TAU * i / 16
        p.horn("Detail", [radial(a, r + 0.02, y) for y, r in outer[:-1]], [0.11, 0.13, 0.13, 0.11], 6)
        p.rivet(frame(radial(a + 0.2, 5.28, -9.8), across(a + 0.2)[1], yv(1)), 0, 0, 0, 0.14)
    # inside: a lining that glows and a spray plate with its holes
    q = b.node("liner")
    steps = [(-6.9 - 2.6 * k / 6, 2.17 + 2.13 * k / 6) for k in range(7)]  # rings between, for the gradient
    tube(q, "Glow", [(y, r - 0.12) for y, r in steps] + steps[::-1], 48)
    c = b.node("plate", (0, 0, 0))
    spun(c, "Hardware", yv(-6.3), yv(-7.05), [(0, 2.2), (0.6, 2.2), (1, 1.9)], 32)
    spun(c, "Gold", yv(-7.0), yv(-7.55), [(0, 0.75), (0.5, 0.55), (1, 0.12)], 20)
    hot = b.node("hot")
    for i in range(10):
        a = TAU * i / 10
        spun(c, "Detail", radial(a, 1.45, -6.95), radial(a, 1.45, -7.2), [(0, 0.3), (1, 0.24)], 8)
        spun(hot, "Glow", radial(a, 1.45, -7.19), radial(a, 1.45, -7.24), [(0, 0.17), (1, 0.15)], 8)

    # The purge valve: a small chrome trumpet beside the chamber that lets off a white whiff
    a = TAU * 5 / 8
    start, end = radial(a, 3.4, -3.9), radial(a, 5.25, -5.9)
    pipe(p, "Detail", [radial(a, 2.6, -3.8), start, radial(a, 4.7, -4.7), end], 0.24, 10, 5)
    spun(p, "Gold", radial(a, 4.95, -5.45), radial(a, 5.45, -6.35), [(0, 0.3), (0.6, 0.42), (1, 0.55)], 12)
    b.spots["purge"] = list(radial(a, 5.5, -6.5))
    b.spots["way"] = list((radial(a, 0.55, -1)))
    b.shine = dict(
        Primary=(0.4, 0.36),
        Secondary=(0.65, 0.5),
        Accent=(0.4, 0.35),
        Detail=(0.9, 0.24),
        Copper=(0.95, 0.28),
        Red=(0.45, 0.3),
        Gold=(0.9, 0.3),
        Ivory=(0, 0.5),
    )
    chips(p, 40, 3, "Primary", 0.7)
    chips(p, 30, 4, "Accent", 0.7)
    return b
