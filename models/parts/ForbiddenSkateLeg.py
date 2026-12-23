"""Forbidden skate leg, "Forbidden Speed": a racing leg so fast that it runs beside itself.

The real leg is glossy black with pearl white wind-cut shells and chrome: a thigh like a race car's body (nose, sidepod inlets,
louvres, shark fin) with a see-through window on a night city and its race track of light, a blade shin with a turbine in it, and
a broad foot on one hubless wheel whose rim glows. Beside it stand two ghost copies of its big plates and its wheel, blocks of light that one can
see through with a bright edge: magenta slipped to the back left, cyan to the front right. Unreadable glyphs run down the shin.

References: the hubless (centreless) wheel, a toroidal rim carried by rollers at its edge
(https://en.wikipedia.org/wiki/Hubless_wheel), and the sidepod inlets and louvres of a Formula 1 car
(https://racer.com/racerpedia/technical-explainers/what-are-sidepods-for)."""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Forbidden"
# Void is the ghost copies, on the Hardware channel so that they are meshes of their own that one can see through.
PAINTS = dict(
    Primary="#eeeaf4", Secondary="#17151f", Accent="#d9dce6", Hardware="#ffffff", Detail="#c9cfda", Glow="#ffffff", Void="#ffffff"
)
MESHES = {
    "Primary.Thigh": [("thigh*", ("Primary", "Detail"))],
    "Secondary.Thigh": [("thigh*", ("Secondary",))],
    "Hardware.Thigh": [("thigh*", ("Void",))],
    "Glow.Thigh": [("thigh*", ("Glow",))],
    "Primary.Shin": [("shin*", ("Primary", "Detail"))],
    "Secondary.Shin": [("shin*", ("Secondary",))],
    "Glow.Shin": [("shin*", ("Glow",))],
    "Hardware.Shin": [("shin*", ("Void",))],
    "Primary.Foot": [("foot*", ("Primary", "Detail"))],
    "Secondary.Foot": [("foot*", ("Secondary",))],
    "Glow.Foot": [("foot*", ("Glow",))],
    "Hardware.Foot": [("foot*", ("Void",))],
    "Accent.Wheels1": [("wheels1", None)],
}
GLOW = "#ffffff"
MATERIALS = {"Hardware": "Neon"}
CLEAR = {"Hardware": 0.7}
PLAIN = 9000

KNEE, ANKLE = 3.0, -13.0
AXLE, WHEEL = -18.8, 6.2
V3 = Vector
# The colors as they should look. Neon shows them far brighter, so SHADES turns that around.
MAGENTA, CYAN = (1.0, 0.14, 0.74), (0.03, 0.8, 0.68)


def view(point):
    """The two ghost colors by side, the night city in the window, and the dim sky behind it."""
    x, y, z = point
    if 8.0 < z < 16.5 and abs(x) < 3.0:
        if abs(x) < 0.5:  # the sky: violet at the horizon, deep blue on top
            t = min(max((z - 9.0) / 6.0, 0.0), 1.0)
            return (0.42 - 0.34 * t, 0.02, 0.52 - 0.2 * t)
        if z < 9.9:  # the race track
            return CYAN if y > 1.0 else MAGENTA
        pick = int(math.floor(z * 2.3) * 7 + math.floor(y * 2.0) * 3 + (x > 0)) % 5
        return (MAGENTA, CYAN, (1.0, 0.75, 0.25), CYAN, MAGENTA)[pick]
    return MAGENTA if x < 0 else CYAN


def shaded(point, _facing):
    return tuple(linear(coded_neon(view(point))))


def ghostly(point, _facing):
    return tuple(linear(coded_neon(MAGENTA if point[0] < 0 else CYAN)))


SHADES = {"Glow": shaded, "Hardware": ghostly}


def prism(p, ch, outline, x0, x1, bevel=0.35):
    """A solid seen from the side: an outline of (y, z), from x0 to x1, with its edges rounded off."""
    cy = sum(y for y, _ in outline) / len(outline)
    cz = sum(z for _, z in outline) / len(outline)

    def ring_(x, inset):
        out = []
        for y, z in outline:
            d = math.hypot(y - cy, z - cz) or 1.0
            k = max(d - inset, 0.05) / d
            out.append((x, cy + (y - cy) * k, cz + (z - cz) * k))
        return out

    b = min(bevel, (x1 - x0) / 2.5)
    p.loft(
        ch,
        FLAT,
        [ring_(x0, b), ring_(x0 + b * 0.3, b * 0.3), ring_(x0 + b, 0), ring_(x1 - b, 0), ring_(x1 - b * 0.3, b * 0.3), ring_(x1, b)],
    )


def line(p, ch, x, pts, r, sides=6):
    """A straight-edged tube through (y, z) points at one x."""
    pipe(p, ch, [(x, y, z) for y, z in pts], r, sides, 1)


def drum(p, z, half, r, y=0.0, inner=0.0):
    """A joint: a black drum with a pearl collar and a chrome bolted cap on each side."""
    for s in (-1, 1):
        profile = [(0, r * 0.8), (0.1, r), (0.55, r), (0.62, r * 0.82), (0.9, r * 0.82), (1, r * 0.66)]
        spun(p, "Secondary", (s * inner, y, z), (s * half, y, z), profile, 24)
        spun(p, "Primary", (s * (half - 0.35), y, z), (s * (half + 0.25), y, z), [(0, r * 0.66), (0.6, r * 0.64), (1, r * 0.5)], 24)
        spun(p, "Secondary", (s * (half + 0.2), y, z), (s * (half + 0.55), y, z), [(0, r * 0.3), (1, r * 0.2)], 8)
        for i in range(6):
            a = TAU * i / 6
            c = (s * (half + 0.2), y + math.cos(a) * r * 0.45, z + math.sin(a) * r * 0.45)
            spun(p, "Secondary", c, (c[0] + s * 0.18, c[1], c[2]), [(0, 0.17), (1, 0.13)], 6)


def ghost(p, s, outline, wide, dy, dz):
    """One slipped copy of a piece of the leg: a block of light that one can see through, with a bright edge."""
    pts = [(y + dy, z + dz) for y, z in outline]
    prism(p, "Void", pts, *sorted((s * 0.4, s * wide)), 0.3)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        line(p, "Glow", s * wide, [a, b], 0.19)
        spun(p, "Glow", (s * (wide - 0.25), a[0], a[1]), (s * (wide + 0.2), a[0], a[1]), [(0, 0.19), (1, 0.19)], 6)


def ghost_wheel(p, s, wide, dy):
    """The slipped copy of the wheel: a ring of the same light around an open middle, with a bright edge on the outside."""
    z, near, far = AXLE + 0.2, s * 0.6, s * wide
    spun(p, "Void", (near, dy, z), (far, dy, z), [(0, 4.3), (0, 5.8), (0.1, 6.0), (0.93, 6.0), (1, 5.8), (1, 4.3), (0, 4.3)], 40)
    for r, thick in ((5.95, 0.26), (4.3, 0.16)):
        rim = [(far, dy + math.sin(TAU * i / 40) * r, z + math.cos(TAU * i / 40) * r) for i in range(41)]
        pipe(p, "Glow", rim, thick, 6, 1)


THIGH_EDGE = [(-2.8, 19.8), (2.0, 19.8), (5.8, 16.4), (6.6, 11.0), (6.2, 5.4), (3.8, 3.8), (0.0, 6.4), (-3.8, 9.6), (-6.4, 18.0)]
SHIN_EDGE = [(3.0, 1.8), (6.2, -0.8), (3.6, -6.6), (0.8, -11.4), (-1.6, -11.4), (-3.0, -8.0), (-6.4, -5.4), (-4.6, -0.8), (-1.8, 1.6)]


def thigh(p, o):
    # The mounting plate and hip.
    spun(p, "Secondary", (0, 0, 25), (0, 0, 24.0), [(0, 4.6), (0.3, 5.0), (1, 4.7)], 32)
    spun(p, "Detail", (0, 0, 24.1), (0, 0, 23.0), [(0, 4.0), (0.5, 3.9), (1, 2.8)], 32)
    boltring(p, (0, 0, 24.0), X, (0, -1, 0), 4.35, 8, 0.3)
    drum(p, 21.2, 3.4, 2.1)
    spun(p, "Secondary", (0, 0, 23.0), (0, 0, 19.0), [(0, 2.0), (1, 2.2)], 16)

    # The car body, hollow in the middle for the window: deck, floor, nose and spine.
    deck = [(-3.6, 15.6), (-3.0, 19.2), (-1.0, 20.0), (2.0, 19.6), (5.0, 16.8), (4.6, 15.4)]
    floor = [(-2.4, 8.8), (4.8, 8.8), (6.4, 7.4), (5.4, 4.8), (2.2, 4.0), (-0.6, 6.0)]
    nose = [(3.4, 8.6), (6.2, 7.6), (6.8, 11.4), (5.8, 15.2), (4.0, 15.8), (4.0, 14.6), (4.5, 12.0), (4.2, 10.0)]
    spine = [(-3.4, 8.0), (-1.6, 8.6), (-1.0, 9.8), (-1.6, 15.6), (-3.8, 16.0), (-4.2, 12.4)]
    for outline, wide in ((deck, 3.9), (floor, 3.7), (nose, 2.8), (spine, 3.2)):
        prism(p, "Secondary", outline, -wide, wide, 0.9)

    # The pearl white engine cover sweeping over the deck, with a black racing slot down its middle.
    cover = [(-3.2, 18.2), (-2.2, 20.3), (0.6, 20.6), (4.0, 18.6), (5.9, 15.4), (4.4, 16.2), (1.6, 18.4), (-1.4, 18.8)]
    for s in (-1, 1):
        prism(p, "Primary", cover, min(s * 0.45, s * 3.5), max(s * 0.45, s * 3.5), 0.5)
    pipe(p, "Detail", [(0, -2.6, 20.4), (0, 0.4, 20.6), (0, 3.6, 18.6), (0, 5.5, 15.9)], 0.3, 8, 4)
    # The pearl nose blade in front, sharp like a front wing, with two canards.
    prism(p, "Primary", [(5.0, 8.4), (6.6, 9.6), (7.4, 11.8), (6.2, 15.0), (5.4, 15.4), (6.0, 11.8)], -1.5, 1.5, 0.55)
    for z, y in ((9.6, 6.6), (13.6, 6.5)):
        for s in (-1, 1):
            p.loft(
                "Primary",
                FLAT,
                [
                    [(s * 1.2, y - 1.8, z), (s * 1.2, y, z + 0.4), (s * 1.2, y - 0.2, z + 0.7), (s * 1.2, y - 1.8, z + 0.35)],
                    [(s * 4.0, y - 2.4, z - 0.5), (s * 4.0, y - 1.3, z - 0.3), (s * 4.0, y - 1.4, z - 0.1), (s * 4.0, y - 2.4, z - 0.2)],
                ],
            )

    for s in (-1, 1):
        x = lambda v: s * v  # noqa: E731
        lo_hi = lambda a, b: (min(s * a, s * b), max(s * a, s * b))  # noqa: E731
        # The sidepod above the window: a white shell with a dark inlet mouth and slats.
        pod = [(-2.8, 15.8), (3.8, 15.4), (4.8, 16.2), (3.4, 18.0), (-0.8, 18.4), (-3.2, 17.2)]
        prism(p, "Primary", pod, *lo_hi(3.4, 4.7), 0.55)
        prism(p, "Secondary", [(2.2, 15.9), (4.9, 15.8), (4.4, 17.1), (2.6, 17.4)], *lo_hi(4.1, 4.85), 0.18)
        for i in range(3):
            line(p, "Detail", x(4.85), [(2.6 + i * 0.65, 16.1), (2.9 + i * 0.65, 17.1)], 0.13, 5)
        # The white floor skirt below the window, with a chrome strake.
        prism(p, "Primary", [(-1.6, 7.0), (4.6, 7.4), (5.6, 8.5), (-2.6, 8.4)], *lo_hi(3.3, 4.6), 0.4)
        line(p, "Detail", x(4.5), [(-0.4, 5.8), (2.0, 6.4), (5.0, 7.2)], 0.24)
        # The window frame: a chrome rim around the city, with rivets.
        rim = [(-1.5, 9.4), (3.4, 9.2), (4.4, 10.4), (4.3, 14.4), (3.2, 15.3), (-0.8, 15.2), (-1.7, 13.6), (-1.5, 9.4)]
        line(p, "Detail", x(3.6), rim, 0.34, 8)
        for y, z in rim[:-1]:
            spun(p, "Secondary", (x(3.7), y, z), (x(4.15), y, z), [(0, 0.3), (1, 0.22)], 8)
        # Louvres on the rear flank.
        for i in range(5):
            prism(
                p,
                "Detail",
                [(-3.9, 10.0 + i * 1.15), (-2.0, 10.4 + i * 1.15), (-2.0, 10.8 + i * 1.15), (-3.9, 10.5 + i * 1.15)],
                *lo_hi(3.0, 3.6),
                0.1,
            )
        # The nose flank: a small intake and bolts.
        prism(p, "Primary", [(4.6, 9.2), (5.7, 9.4), (5.9, 12.0), (4.9, 11.4)], *lo_hi(2.6, 3.15), 0.2)
        for y, z in ((5.0, 12.8), (5.1, 14.0), (4.6, 8.2)):
            spun(p, "Detail", (x(2.7), y, z), (x(3.1), y, z), [(0, 0.3), (1, 0.2)], 8)
        # Pull rods from the hip to the knee, like a car's suspension.
        pipe(p, "Detail", [(x(3.0), -0.6, 21.0), (x(4.4), -3.4, 16.4), (x(3.9), -2.4, 8.0), (x(3.2), 0, KNEE)], 0.42, 8, 5)

    # The shark fin at the back, white with a chrome edge and black slots, and a smaller one under it.
    fin = [(-3.4, 14.6), (-7.1, 19.8), (-7.6, 19.4), (-6.2, 12.6), (-3.8, 11.0)]
    prism(p, "Primary", fin, -0.5, 0.5, 0.3)
    line(p, "Detail", 0, [(-3.0, 15.2), (-7.1, 20.0), (-7.6, 19.4), (-6.2, 12.6), (-4.0, 10.8)], 0.27)
    for i in range(3):
        for s in (-1, 1):
            line(p, "Secondary", s * 0.55, [(-4.2 - i * 0.5, 13.0 + i * 1.3), (-5.8 - i * 0.55, 15.4 + i * 1.3)], 0.2)
    prism(p, "Secondary", [(-3.0, 8.4), (-6.2, 9.0), (-5.6, 7.4), (-2.4, 6.6)], -0.4, 0.4, 0.2)
    # The knee: pushed forward, with a pearl cap.
    drum(p, KNEE, 3.5, 2.2)
    prism(p, "Secondary", [(0.4, 2.2), (4.4, 1.8), (5.6, 5.0), (2.0, 5.6), (0.0, 4.6)], -1.9, 1.9, 0.6)
    prism(p, "Primary", [(3.6, 0.8), (6.4, 2.0), (7.2, 4.8), (5.6, 6.2), (5.2, 4.4), (4.0, 3.0)], -1.5, 1.5, 0.5)

    city(p, o)
    ghost(p, -1, THIGH_EDGE, 5.4, -1.5, 0.6)
    ghost(p, 1, THIGH_EDGE, 5.4, 1.4, -0.4)


def city(p, o):
    """A night city behind the window: towers that lean back with speed, on both sides of a dim sky, and a race track of light."""
    prism(p, "Glow", [(-1.6, 9.0), (4.3, 9.0), (4.3, 15.5), (-1.6, 15.5)], -0.3, 0.3, 0.1)
    prism(p, "Secondary", [(-2.0, 8.4), (4.6, 8.4), (4.6, 9.3), (-2.0, 9.3)], -3.0, 3.0, 0.2)
    towers = [(-1.0, 2.6, 0.8), (-0.15, 4.4, 0.7), (0.75, 3.2, 0.75), (1.65, 5.3, 0.8), (2.65, 2.4, 0.7), (3.5, 3.8, 0.65)]
    for s in (-1, 1):
        for n, (y, high, wide) in enumerate(towers):
            high = high if s > 0 else towers[(n + 2) % len(towers)][1]
            near = 0.5 + 0.35 * ((n * 2 + (s > 0)) % 3)
            lean = -0.2
            base = [
                (y - wide / 2, 9.2),
                (y + wide / 2, 9.2),
                (y + wide / 2 + lean * high, 9.2 + high),
                (y - wide / 2 + lean * high, 9.2 + high - 0.35),
            ]
            prism(p, "Secondary", base, *sorted((s * 0.3, s * (near + 0.5))), 0.08)
            # Lit windows in rows, and a lamp on the roof.
            z = 10.4
            while z < 9.2 + high - 0.5:
                at = y + lean * (z - 9.2)
                line(o, "Glow", s * (near + 0.55), [(at - wide * 0.3, z), (at + wide * 0.18, z)], 0.13, 4)
                z += 0.62
            line(
                p,
                "Glow",
                s * (near + 0.5),
                [(y + lean * high - wide / 2, 9.2 + high - 0.25), (y + lean * high + wide / 2, 9.2 + high + 0.05)],
                0.14,
                4,
            )
        # The track: a loop with a bridge, running between the towers and the glass.
        track = [
            (s * (2.0 + 0.55 * math.sin(a)), 1.3 + 2.6 * math.cos(a), 9.55 + 0.28 * math.sin(a * 2))
            for a in [TAU * i / 24 for i in range(25)]
        ]
        pipe(p, "Glow", track, 0.2, 5, 1)
        pipe(p, "Glow", [(s * 2.45, -1.4, 10.6), (s * 2.5, 0.4, 9.9), (s * 2.6, 2.4, 9.75), (s * 2.5, 4.0, 10.7)], 0.12, 5, 4)


def shin(p, o):
    drum(p, KNEE - 0.1, 2.5, 1.9)
    # The blade in front: black body with a sharp pearl edge that runs from the knee to the ankle.
    blade = [(0.8, 2.0), (4.8, 0.8), (6.0, -1.6), (4.2, -5.0), (1.4, -10.6), (0.0, -10.8), (1.4, -7.4), (1.5, -2.4), (0.0, 0.6)]
    prism(p, "Secondary", blade, -2.2, 2.2, 0.8)
    edge = [(3.8, 2.0), (6.2, -0.2), (6.8, -2.4), (4.4, -6.4), (1.2, -11.2), (1.6, -8.4), (3.2, -4.2), (3.4, -1.4)]
    prism(p, "Primary", edge, -0.9, 0.9, 0.6)
    for s in (-1, 1):
        # A pearl flank plate on the blade, then a chrome strake, and the black band that carries the glyphs.
        flank = [(1.6, 1.6), (3.3, -0.2), (3.6, -2.2), (2.6, -2.8), (2.2, -0.6)]
        prism(p, "Primary", flank, *sorted((s * 1.9, s * 2.7)), 0.3)
        line(p, "Detail", s * 2.25, [(4.6, -2.8), (3.4, -5.6), (1.5, -9.6)], 0.25)
        prism(p, "Secondary", [(1.2, -2.6), (2.9, -3.0), (1.5, -8.6), (0.5, -8.4)], *sorted((s * 1.9, s * 2.45)), 0.15)
        glyphs(o, s)
    # The rear spar and calf: black, with a white calf fairing that ends in two vanes.
    spar = [(-2.0, 1.4), (-3.8, -0.4), (-4.4, -3.4), (-3.6, -4.2), (-2.2, -1.6), (-0.4, 0.2)]
    prism(p, "Secondary", spar, -2.0, 2.0, 0.7)
    calf = [(-2.6, 2.0), (-5.4, -0.2), (-6.6, -3.6), (-7.6, -6.8), (-4.6, -5.0), (-3.8, -1.6), (-2.0, 0.6)]
    prism(p, "Primary", calf, -1.25, 1.25, 0.55)
    line(p, "Detail", 0, [(-2.8, 2.2), (-5.6, 0.0), (-6.8, -3.4), (-7.7, -6.8)], 0.25)
    prism(p, "Secondary", [(-3.6, -7.4), (-2.6, -8.4), (-0.6, -11.0), (-2.0, -11.2)], -1.3, 1.3, 0.4)
    for s in (-1, 1):
        for i in range(3):
            line(p, "Detail", s * 1.35, [(-4.6 + i * 0.25, -1.6 - i * 0.8), (-2.9 + i * 0.25, -0.6 - i * 0.8)], 0.17)
        # Chrome pistons down the back to the ankle.
        pipe(p, "Detail", [(s * 1.9, -2.6, 0.2), (s * 2.0, -3.2, -3.0), (s * 2.5, -1.2, -11.4)], 0.3, 8, 5)
        spun(p, "Secondary", (s * 1.95, -2.9, -1.4), (s * 2.0, -3.2, -3.4), [(0, 0.45), (0.5, 0.6), (1, 0.45)], 12)
    turbine(p, o)
    # The fork down to the ankle, on both sides of the wheel.
    prism(p, "Secondary", [(-1.8, -10.6), (1.4, -10.0), (1.6, -11.8), (-1.8, -11.9)], -3.2, 3.2, 0.4)
    for s in (-1, 1):
        prism(p, "Primary", [(-1.4, -10.2), (1.2, -9.8), (1.3, -12.8), (0.2, -13.8), (-1.2, -13.0)], *sorted((s * 2.45, s * 3.35)), 0.25)

    # The ghost copies of the shin: cyan stays, magenta is a mesh of its own that drifts.
    ghost(p, 1, SHIN_EDGE, 4.6, 1.8, -0.3)
    ghost(p, -1, SHIN_EDGE, 4.6, -1.6, 0.6)


def glyphs(p, s):
    """Forbidden knowledge: unreadable signs in a column down the shin, made of strokes, arcs and dots."""
    rr = random.Random(31 + s)
    x = s * 2.55
    for i in range(6):
        t = i / 5
        cy, cz = 2.15 - 1.15 * t, -3.3 - 4.7 * t
        spots = [(cy + dy, cz + dz) for dy in (-0.34, 0.0, 0.34) for dz in (-0.3, 0.0, 0.3)]
        for _ in range(3):
            a, b = rr.sample(spots, 2)
            line(p, "Glow", x, [a, b], 0.085, 4)
        dot = rr.choice(spots)
        line(p, "Glow", x, [(dot[0], dot[1] - 0.09), (dot[0], dot[1] + 0.09)], 0.13, 4)


def turbine(p, o):
    """A turbine through the shin: a chrome housing, twisted blades on both faces, a spinner, and a ring of light behind them."""
    c = V3((0, -0.9, -5.8))

    def at(x, a, r):
        return (x, c.y + math.cos(a) * r, c.z + math.sin(a) * r)

    housing = [(0, 2.7), (0, 3.25), (0.12, 3.5), (0.88, 3.5), (1, 3.25), (1, 2.7), (0, 2.7)]
    spun(p, "Secondary", (-1.6, c.y, c.z), (1.6, c.y, c.z), housing, 40)
    for s in (-1, 1):
        spun(p, "Detail", (s * 1.55, c.y, c.z), (s * 2.0, c.y, c.z), [(0, 2.65), (0, 3.1), (1, 2.95), (1, 2.65), (0, 2.65)], 40)
        boltring(p, (s * 1.85, c.y, c.z), Y, Z, 3.25, 10, 0.2)
        pipe(o, "Glow", [at(s * 1.0, TAU * i / 32, 2.55) for i in range(33)], 0.3, 6, 1)
        for i in range(11):
            a = TAU * i / 11
            blade = [
                [at(s * 1.2, a - 0.1, 0.8), at(s * 1.75, a + 0.16, 0.8), at(s * 1.75, a + 0.22, 0.8), at(s * 1.2, a - 0.04, 0.8)],
                [at(s * 1.15, a + 0.16, 2.6), at(s * 1.75, a + 0.56, 2.6), at(s * 1.75, a + 0.62, 2.6), at(s * 1.15, a + 0.22, 2.6)],
            ]
            p.loft("Detail", FLAT, blade)
        spun(p, "Primary", (s * 1.0, c.y, c.z), (s * 2.5, c.y, c.z), [(0, 1.15), (0.55, 1.0), (0.85, 0.6), (1, 0.12)], 24)
        spun(o, "Glow", (s * 2.3, c.y, c.z), (s * 2.65, c.y, c.z), [(0, 0.36), (1, 0.18)], 12)
    # A dark core, so that the ring of light stands out against it.
    spun(p, "Secondary", (-0.3, c.y, c.z), (0.3, c.y, c.z), [(0, 2.75), (1, 2.75)], 40)


def foot(p, o):
    for s in (-1, 1):
        drum(p, ANKLE, 3.75, 1.45, inner=2.45)
        lo_hi = lambda a, b: (min(s * a, s * b), max(s * a, s * b))  # noqa: E731
        # Swing arms from the ankle to the rollers that carry the rim, front and back.
        for y, z in ((4.4, -22.6), (-4.4, -22.6)):
            pipe(
                p,
                "Secondary",
                [(s * 3.0, 0, ANKLE - 0.4), (s * 3.4, y * 0.75, -15.6), (s * 3.3, y * 1.08, -19.4), (s * 3.1, y, z)],
                0.62,
                10,
                5,
            )
            spun(p, "Detail", (s * 2.2, y, z), (s * 3.9, y, z), [(0, 0.95), (0.7, 0.95), (1, 0.6)], 16)
            spun(p, "Secondary", (s * 3.85, y, z), (s * 4.25, y, z), [(0, 0.45), (1, 0.3)], 6)
        # The broad racing skirts: black, with a pearl blade on each, out to the full width.
        front = [(3.0, -21.6), (6.8, -22.2), (7.8, -23.8), (3.8, -23.8)]
        rear = [(-3.2, -21.4), (-6.2, -20.8), (-7.6, -22.2), (-3.6, -23.6)]
        for outline in (front, rear):
            prism(p, "Secondary", outline, *lo_hi(2.8, 5.0), 0.35)
        prism(p, "Primary", [(3.6, -21.8), (6.6, -22.0), (7.6, -23.3), (4.8, -22.6)], *lo_hi(4.7, 5.8), 0.3)
        prism(p, "Primary", [(-3.6, -21.6), (-6.4, -20.6), (-7.8, -20.2), (-6.6, -22.2)], *lo_hi(4.7, 5.8), 0.3)
        line(p, "Detail", s * 5.15, [(3.4, -23.2), (7.2, -23.6)], 0.26)
        line(o, "Glow", s * 5.85, [(4.4, -22.2), (6.8, -22.8)], 0.17)
        line(o, "Glow", s * 5.85, [(-4.4, -21.4), (-7.2, -20.6)], 0.17)
        # A pearl shin guard over the top of the wheel on each side.
        guard = [
            (math.sin(a) * r, AXLE + math.cos(a) * r)
            for r, angles in ((6.55, (-1.1, -0.75, -0.4)), (6.55, (0.4, 0.75, 1.1)))
            for a in angles
        ]
        for part_ in (guard[:3], guard[3:]):
            pipe(p, "Primary", [(s * 2.75, y, z) for y, z in part_], 0.55, 8, 6)
        # The glowing rim: a double ring inside the hubless wheel, which looks the same however the wheel turns.
        for r, thick in ((3.55, 0.3), (2.95, 0.12)):
            pipe(
                o,
                "Glow" if r > 3 else "Glow",
                [(s * 2.3, math.sin(TAU * i / 48) * r, AXLE + math.cos(TAU * i / 48) * r) for i in range(49)],
                thick,
                6,
                1,
            )
        pipe(
            p, "Secondary", [(s * 1.9, math.sin(TAU * i / 48) * 3.55, AXLE + math.cos(TAU * i / 48) * 3.55) for i in range(49)], 0.45, 8, 1
        )
        for i in range(4):  # struts that hold the inner ring to the arms
            a = math.pi / 4 + TAU * i / 4
            pipe(
                p,
                "Secondary",
                [(s * 2.3, math.sin(a) * 3.55, AXLE + math.cos(a) * 3.55), (s * 3.3, math.sin(a) * 4.9, AXLE + math.cos(a) * 4.9)],
                0.22,
                6,
                1,
            )

    ghost_wheel(p, -1, 5.2, -1.95)
    ghost_wheel(p, 1, 5.2, 1.95)


def wheel(p):
    """The hubless wheel, built around its axle: a black tyre with chevron tread and a chrome rim with slots and teeth."""
    r = WHEEL
    tyre = [
        (0, 4.85),
        (0, r - 0.5),
        (0.12, r - 0.14),
        (0.3, r),
        (0.45, r - 0.05),
        (0.48, r - 0.3),
        (0.52, r - 0.3),
        (0.55, r - 0.05),
        (0.7, r),
        (0.88, r - 0.14),
        (1, r - 0.5),
        (1, 4.85),
        (0, 4.85),
    ]
    spun(p, "Secondary", (-1.9, 0, 0), (1.9, 0, 0), tyre, 56)
    for i in range(22):
        a = TAU * i / 22
        for s in (-1, 1):
            pipe(
                p,
                "Secondary",
                [
                    (s * 0.25, math.sin(a) * (r - 0.12), math.cos(a) * (r - 0.12)),
                    (s * 1.6, math.sin(a + 0.17) * (r - 0.2), math.cos(a + 0.17) * (r - 0.2)),
                ],
                0.19,
                5,
                1,
            )
    spun(p, "Detail", (-2.1, 0, 0), (2.1, 0, 0), [(0, 4.05), (0, 4.7), (0.1, 5.0), (0.9, 5.0), (1, 4.7), (1, 4.05), (0, 4.05)], 56)
    for s in (-1, 1):
        for i in range(12):
            a = TAU * i / 12
            d, e = V3((0, math.sin(a), math.cos(a))), V3((0, math.sin(a + 0.28), math.cos(a + 0.28)))
            pipe(p, "Secondary", [V3((s * 2.12, 0, 0)) + d * 4.5, V3((s * 2.12, 0, 0)) + e * 4.55], 0.22, 6, 1)
            pipe(p, "Detail", [V3((s * 1.9, 0, 0)) + d * 5.0, V3((s * 2.05, 0, 0)) + e * 5.55], 0.24, 6, 1)


def build():
    b = Remake("ForbiddenSkateLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.25, 0.25), Secondary=(0.55, 0.18), Accent=(0.85, 0.25), Detail=(0.95, 0.2))
    b.round = (1, 2)
    thigh(b.node("thigh"), b.node("thighfine", ornament=True))
    shin(b.node("shin"), b.node("shinfine", ornament=True))
    foot(b.node("foot"), b.node("footfine", ornament=True))
    wheel(b.node("wheels1", at=(0, 0, AXLE)))
    return b
