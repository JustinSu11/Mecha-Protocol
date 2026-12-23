"""Colossus track, "Glacier Tread". An orange snow groomer that a glacier has swallowed: blue ice seracs pile up over its back and grow
through the frame, a lit crevasse shows deep inside, icicles hang over the belt and every cleat carries ice teeth. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#e4571c",
    Secondary="#4a9fe0",
    Gold="#f2b01e",
    Hardware="#20252b",
    Detail="#bcc7d0",
    Foam="#eef7fc",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Foam"))],
    "Accent": [("main", ("Gold",))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#9a969a"


def lights(at):
    if at.z > 8.8 or at.y > 19.5:
        return [(1, 0.86, 0.6), (1, 0.95, 0.8)], 1
    if at.y > 4.6:  # the windows of the cab
        return [(0.02, 0.12, 0.2), (0.2, 0.5, 0.66)], (at.z + 0.6 * at.y) * 0.16 % 1
    return [(0.02, 0.1, 0.5), (0.08, 0.42, 1), (0.74, 0.95, 1)], flicker(at, 0.6)


SHADES = {"Glow": lit(GLOW, lights)}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.5, 40, 4.5, 18.2, -4.3
ROAD_R = 3.15
ROAD_Z = ZC - R + 0.55 + ROAD_R
ROAD_YS = (-11.0, -3.7, 3.7, 11.0)
TOP = ZC + R + 1.0  # the outside of the belt's upper run


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def wall(s, x, y, z):
    return face((s * x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def cyl(p, ch, x0, x1, y, z, r, sides=20, c=0.12):
    t = min(0.45, c / abs(x1 - x0))
    xs(p, ch, x0, x1, y, z, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.14):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def hexes(p, x, out, y, z, size, ch="Detail"):
    xs(p, ch, x, x + out * size * 1.2, y, z, [(0, size), (0.7, size), (1, size * 0.7)], 6)


def radial(p, ch, x0, x1, a, r0, r1, w0, w1):
    d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


def serac(p, at, size, seed, lean=(0, 0), tip=0.62, snow=True):
    """A broken block of glacier ice standing at `at`: an uneven many-sided stack with a slanted top and a cap of snow."""
    d = random.Random(seed)
    n = d.choice((5, 6, 7))
    angles = [TAU * (i + d.uniform(-0.22, 0.22)) / n + seed for i in range(n)]
    reach = [d.uniform(0.82, 1.15) for _ in range(n)]
    x, y, z = at
    w, l, h = size
    tilt = (d.uniform(-0.16, 0.16), d.uniform(-0.16, 0.16))

    def ring(t, k):
        out = []
        for a, r in zip(angles, reach):
            dx, dy = math.cos(a) * w * r * k, math.sin(a) * l * r * k
            out.append((x + dx + lean[0] * t, y + dy + lean[1] * t, z + h * t + (dx * tilt[0] + dy * tilt[1]) * t))
        return out

    top = ring(1.0, tip)
    p.loft("Secondary", FLAT, [ring(0, 0.82), ring(0.3, 1.0), ring(0.72, 0.92), top])
    if snow:
        cx, cy, cz = (sum(c) / n for c in zip(*top))
        cap = [(cx + (a - cx) * 1.04, cy + (b - cy) * 1.04, c - 0.05) for a, b, c in top]
        p.loft("Foam", FLAT, [cap, [(cx + (a - cx) * 0.75, cy + (b - cy) * 0.75, c + d.uniform(0.3, 0.55)) for a, b, c in top]])


def icicle(p, at, length, r, seed):
    d = random.Random(seed)
    x, y, z = at
    spun(
        p,
        "Secondary",
        (x, y, z),
        (x + d.uniform(-0.2, 0.2), y + d.uniform(-0.35, 0.2), z - length),
        [(0, r), (0.3, r * 0.6), (0.36, r * 0.7), (0.7, r * 0.3), (1, 0.02)],
        6,
    )


def link(q):
    """A rubber belt section with an aluminium cleat bolted across it, and ice teeth frozen onto the cleat."""
    h = PITCH / 2
    prism(q, "Hardware", -4.95, 4.95, [(-h + 0.06, -0.3), (h - 0.06, -0.3), (h - 0.1, 0.22), (-h + 0.1, 0.22)])
    prism(q, "Detail", -5.3, 5.3, [(-0.62, 0.18), (0.62, 0.18), (0.34, 0.66), (-0.34, 0.66)])
    for x, w, up in ((-4.2, 0.55, 0.75), (-1.55, 0.42, 0.5), (1.55, 0.42, 0.5), (4.2, 0.55, 0.75)):
        rings = [
            [(x + dx * w * k, 0.05 * (1 - k) + dy * 0.34 * k, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for z, k in ((0.62, 1.0), (0.66 + up, 0.12))
        ]
        q.loft("Foam", FLAT, rings)
    for x in (-5.0, -2.8, 0.0, 2.8, 5.0):
        spun(q, "Hardware", (x, 0, 0.62), (x, 0, 0.82), [(0, 0.2), (1, 0.13)], 6)
    for x in (-2.6, 2.6):  # drive lugs inside
        prism(q, "Hardware", x - 0.35, x + 0.35, [(-0.55, -0.28), (0.55, -0.28), (0.25, -0.6), (-0.25, -0.6)])


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.95, [(-h + 0.06, -0.3), (h - 0.06, -0.3), (h - 0.1, 0.22), (-h + 0.1, 0.22)])
    slab(q, "Detail", 5.3, [(-0.62, 0.18), (0.62, 0.18), (0.34, 0.66), (-0.34, 0.66)])
    for x in (-4.2, 4.2):
        root = [(x - 0.55, -0.34, 0.62), (x + 0.55, -0.34, 0.62), (x + 0.55, 0.34, 0.62), (x - 0.55, 0.34, 0.62)]
        q.loft("Foam", FLAT, [root, [(x - 0.07, -0.05, 1.4), (x + 0.07, -0.05, 1.4), (x + 0.07, 0.09, 1.4), (x - 0.07, 0.09, 1.4)]])


def end_wheel(q, teeth):
    w = R - 0.6
    cyl(q, "Hardware", -2.8, 2.8, 0, 0, 1.3)
    for s in (-1, 1):
        rim(q, "Detail", s * 2.9, s * 3.9, w - 0.75, w, sides=36)
        for i in range(6):
            a = TAU * i / 6
            radial(q, "Gold", s * 3.0, s * 3.55, a, 0.8, w - 0.6, 0.35, 0.7)
            hexes(q, s * 3.88, s, math.sin(a + 0.52) * (w - 0.4), math.cos(a + 0.52) * (w - 0.4), 0.22, "Hardware")
        xs(q, "Gold", s * 2.8, s * 4.5, 0, 0, [(0, 1.45), (0.55, 1.35), (0.75, 0.85), (1, 0.55)], 18)
        for i in range(6):
            hexes(q, s * 4.0, s, math.sin(TAU * i / 6) * 1.05, math.cos(TAU * i / 6) * 1.05, 0.18, "Hardware")
        if teeth:
            for i in range(12):
                radial(q, "Detail", s * 3.2, s * 3.7, TAU * i / 12, w - 0.2, R - 0.1, 0.45, 0.16)


def tyre(q):
    """A fat snow groomer road wheel: a treaded rubber tyre on a gold rim with five holes."""
    for s in (-1, 1):
        xs(q, "Hardware", s * 2.4, s * 4.5, 0, 0, [(0, ROAD_R - 0.45), (0.2, ROAD_R), (0.75, ROAD_R), (1, ROAD_R - 0.55)], 36)
        rim(q, "Detail", s * 4.35, s * 4.65, ROAD_R - 1.15, ROAD_R - 0.8, sides=36, c=0.08)
        xs(q, "Gold", s * 4.3, s * 4.75, 0, 0, [(0, ROAD_R - 1.15), (0.6, ROAD_R - 1.25), (1, ROAD_R - 1.7)], 28)
        for i in range(5):
            a = TAU * i / 5 + 0.3
            xs(q, "Hardware", s * 4.6, s * 4.8, math.sin(a) * 1.3, math.cos(a) * 1.3, [(0, 0.4), (1, 0.33)], 10)
            radial(q, "Detail", s * 4.55, s * 4.95, a + TAU / 10, 0.5, 1.75, 0.15, 0.22)
        xs(q, "Detail", s * 4.6, s * 5.5, 0, 0, [(0, 0.8), (0.55, 0.7), (1, 0.25)], 12)
        for i in range(14):
            radial(q, "Hardware", s * 4.48, s * 4.62, TAU * i / 14, ROAD_R - 0.65, ROAD_R - 0.2, 0.16, 0.28)
    cyl(q, "Detail", -2.5, 2.5, 0, 0, 0.55, 10)


def chassis(p):
    """The steel tub inside the belt with the axle arms; ice has grown through it between the wheels."""
    prism(p, "Hardware", -1.5, 1.5, [(-17.5, -4.6), (-15.0, -2.0), (15.0, -2.0), (17.5, -4.6), (14.0, -5.6), (-14.0, -5.6)])
    for y in ROAD_YS:
        cyl(p, "Detail", -3.0, 3.0, y, ROAD_Z, 0.5, 10)
        for s in (-1, 1):
            prism(p, "Primary", s * 1.5, s * 2.2, [(y - 0.7, ROAD_Z), (y + 0.7, ROAD_Z), (y + 2.4, -2.2), (y + 0.6, -2.2)])
    for y in (-Y0, Y0):
        cyl(p, "Detail", -3.0, 3.0, y, ZC, 0.6, 10)
        for s in (-1, 1):
            back = -1 if y < 0 else 1
            arm = [(y - back * 4.0, -3.4), (y, ZC - 0.7), (y + back * 0.6, ZC), (y, ZC + 0.7), (y - back * 4.0, -1.8)]
            prism(p, "Primary", s * 1.5, s * 2.3, arm if back > 0 else arm[::-1])
    # ice that bursts out sideways through the gaps between the wheels
    for i, (y, h, w) in enumerate(((-7.4, 5.0, 1.5), (0.0, 6.2, 1.9), (7.4, 4.2, 1.4))):
        for s in (-1, 1):
            serac(p, (s * 2.6, y + 0.4 * s, -6.6), (w, w * 0.9, h), 31 + i * 2 + s, lean=(s * 2.6, -0.8), tip=0.18, snow=False)
            serac(p, (s * 2.4, y - 1.2, -5.6), (w * 0.6, w * 0.7, h * 0.7), 47 + i * 2 + s, lean=(s * 2.0, -1.6), tip=0.1, snow=False)


def groomer(p, b):
    """What is still free of the ice: the orange deck along the belt, the cab at the front with its windows, lamps and beacon."""
    for s in (-1, 1):  # fenders over the belt
        prism(
            p,
            "Primary",
            s * 3.2,
            s * 6.3,
            [(3.0, TOP + 0.1), (19.0, TOP + 0.1), (22.6, TOP - 1.0), (22.9, TOP - 0.4), (19.4, TOP + 0.95), (3.0, TOP + 0.95)],
        )
        prism(p, "Hardware", s * 6.25, s * 6.75, [(3.0, TOP + 0.25), (19.2, TOP + 0.25), (19.2, TOP + 0.8), (3.0, TOP + 0.8)])
        for y in (5.0, 8.5, 12.0, 15.5):
            hexes(p, s * 6.75, s, y, TOP + 0.52, 0.22)
        stripes(p, wall(s, 6.34, 20.9, TOP + 0.02), 2.2, 0.6, 5, "Gold")
    prism(p, "Hardware", -4.6, 4.6, [(-16.0, TOP), (18.5, TOP), (18.5, TOP + 0.9), (-16.0, TOP + 0.9)])
    # the cab: a sloped nose, a glasshouse of framed panes and a thick roof
    y0, y1, z0 = 5.0, 18.4, TOP + 0.8
    p.loft(
        "Primary",
        FLAT,
        [
            [(x, y, z) for x, y in box(-w, y0, w, f, 0.8)]
            for z, w, f in ((z0, 5.3, y1 + 1.6), (z0 + 1.5, 5.3, y1 + 1.0), (z0 + 2.3, 5.0, y1 - 0.3))
        ],
    )
    zg, zr = z0 + 2.2, 8.3
    p.loft(
        "Hardware", FLAT, [[(x, y, z) for x, y in box(-w, y0 + 0.3, w, f, 0.9)] for z, w, f in ((zg, 4.7, y1 - 0.6), (zr, 3.9, y1 - 2.8))]
    )
    for s in (-1, 1):  # side panes, lit from inside
        for a, c, a2, c2 in ((6.0, 9.4, 6.2, 9.4), (10.2, 14.6, 10.2, 13.6)):
            p.loft(
                "Glow",
                FLAT,
                [
                    [(s * (x + d), a, zg + 0.45), (s * (x + d), c, zg + 0.45), (s * (x2 + d), c2, zr - 0.5), (s * (x2 + d), a2, zr - 0.5)]
                    for d in (-0.1, 0.1)
                    for x, x2 in ((4.66, 3.99),)
                ],
            )
        for y, top_y in ((5.6, 5.8), (9.8, 9.8), (15.2, 13.8)):
            pipe(p, "Primary", [(s * 4.8, y, zg), (s * 4.0, top_y, zr)], 0.34, 8, 1)
        # mirrors on stalks
        pipe(p, "Detail", [(s * 4.8, 15.8, zg + 0.4), (s * 6.3, 17.0, zg + 1.0), (s * 6.3, 17.0, zg + 2.2)], 0.16, 6, 3)
        prism(p, "Primary", s * 5.9, s * 6.8, [(16.8, zg + 1.6), (17.4, zg + 1.6), (17.4, zg + 3.3), (16.8, zg + 3.3)])
    # windscreen with its bar and wipers
    front = [(-4.3, y1 - 0.62, zg + 0.4), (4.3, y1 - 0.62, zg + 0.4), (3.55, y1 - 2.62, zr - 0.4), (-3.55, y1 - 2.62, zr - 0.4)]
    p.loft("Glow", FLAT, [front, [(x, y + 0.16, z) for x, y, z in front]])
    for x, x2 in ((0, 0), (-4.5, -3.75), (4.5, 3.75)):
        pipe(p, "Primary", [(x, y1 - 0.5, zg + 0.1), (x2, y1 - 2.6, zr)], 0.28, 8, 1)
    for x in (-2.4, 2.0):
        pipe(p, "Hardware", [(x, y1 - 0.4, zg + 0.5), (x + 1.5, y1 - 1.35, zg + 2.3)], 0.13, 6, 1)
    p.loft(
        "Primary",
        FLAT,
        [
            [(x, y, z) for x, y in box(-w, y0, w, f, 1.2)]
            for z, w, f in ((zr, 4.4, y1 - 1.8), (zr + 0.55, 4.6, y1 - 1.6), (zr + 1.0, 3.8, y1 - 2.6))
        ],
    )
    for x in (-2.7, -0.9, 0.9, 2.7):  # roof lamps
        y = y1 - 2.0
        spun(p, "Gold", (x, y - 0.6, zr + 1.15), (x, y + 0.5, zr + 1.15), [(0, 0.3), (0.5, 0.7), (1, 0.75)], 14)
        spun(p, "Glow", (x, y + 0.45, zr + 1.15), (x, y + 0.66, zr + 1.15), [(0, 0.58), (1, 0.3)], 12)
    spun(p, "Hardware", (-2.6, 9.0, zr + 0.9), (-2.6, 9.0, zr + 1.2), [(0, 0.8), (1, 0.7)], 12)
    spun(p, "Gold", (-2.6, 9.0, zr + 1.15), (-2.6, 9.0, zr + 1.7), [(0, 0.55), (0.6, 0.5), (1, 0.15)], 14)
    b.spots["beacon"] = [-2.6, 9.0, zr + 1.55]
    b.spots["lamps"] = [[x, y1 - 1.2, zr + 1.15] for x in (-1.8, 1.8)]
    # nose: grille, headlamps, a winch drum
    for k in range(5):
        prism(
            p,
            "Hardware",
            -2.6,
            2.6,
            [
                (y1 + 1.35, z0 + 0.25 + k * 0.27),
                (y1 + 1.75 - k * 0.09, z0 + 0.3 + k * 0.27),
                (y1 + 1.7 - k * 0.09, z0 + 0.4 + k * 0.27),
                (y1 + 1.35, z0 + 0.38 + k * 0.27),
            ],
        )
    for s in (-1, 1):
        spun(p, "Gold", (s * 3.9, y1 + 0.8, z0 + 0.9), (s * 3.9, y1 + 1.8, z0 + 0.9), [(0, 0.5), (0.4, 0.8), (1, 0.85)], 16)
        spun(p, "Glow", (s * 3.9, y1 + 1.75, z0 + 0.9), (s * 3.9, y1 + 1.95, z0 + 0.9), [(0, 0.65), (1, 0.3)], 14)
    cyl(p, "Detail", -3.0, 3.0, y1 + 1.6, TOP - 0.1, 0.55, 14)
    for x in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        cyl(p, "Hardware", x - 0.25, x + 0.25, y1 + 1.6, TOP - 0.1, 0.68, 14)


def glacier(p, b):
    """The ice: seracs that step up from the tail to the mount and spill into the cab's back, with a lit crevasse on each side."""
    base = TOP + 0.5
    # a floor of low ice over the whole back half
    for i, (y, w, h) in enumerate(((-16.5, 4.8, 2.6), (-10.0, 5.0, 2.4), (-3.5, 5.0, 2.2), (2.5, 4.6, 2.4))):
        serac(p, (0, y, base - 0.4), (w, 4.2, h), 3 + i, tip=0.85, snow=False)
    # the tail: an overhanging snout
    serac(p, (0, -17.5, base), (3.6, 4.0, 4.4), 11, lean=(0, -2.4), tip=0.4)
    serac(p, (-3.2, -15.0, base), (2.0, 2.6, 6.0), 12, lean=(-0.6, -1.8), tip=0.45)
    serac(p, (3.4, -13.6, base), (2.2, 2.4, 4.6), 13, lean=(0.5, -1.0), tip=0.5)
    # the two high shoulders, before and behind the crevasse
    for s in (-1, 1):
        serac(p, (s * 3.3, -10.6, base), (2.7, 2.6, 6.7), 20 + s, lean=(-s * 0.4, -0.9), tip=0.6)
        serac(p, (s * 3.4, 2.4, base), (2.5, 2.4, 6.0), 24 + s, lean=(-s * 0.5, 0.9), tip=0.55)
        serac(p, (s * 4.3, 5.2, base), (1.5, 2.0, 3.6), 28 + s, lean=(s * 0.3, 1.2), tip=0.35)
        # the lintel over the crevasse and the sill below it
        serac(p, (s * 3.6, -4.1, base + 5.6), (2.3, 5.0, 1.7), 40 + s, tip=0.8)
        serac(p, (s * 4.2, -4.0, base - 0.3), (1.7, 3.6, 1.3), 44 + s, tip=0.8, snow=False)
        # crystals inside the crevasse, and its light
        for i, (y, h, r) in enumerate(((-6.6, 3.2, 0.9), (-4.6, 5.0, 1.15), (-2.5, 3.8, 0.95), (-0.9, 2.4, 0.65))):
            spun(
                p,
                "Glow",
                (s * 2.9, y, base + 0.5),
                (s * (3.9 + 0.2 * i % 2), y + (i - 1.5) * 0.45, base + 0.7 + h),
                [(0, r * 0.6), (0.3, r), (0.72, r * 0.75), (1, 0.03)],
                6,
            )
        xs(p, "Glow", s * 2.3, s * 2.55, -3.9, base + 3.1, [(0, 3.3), (1, 3.3)], 9)
    serac(p, (0, -8.8, base), (2.8, 2.6, 6.8), 50, tip=0.55)
    serac(p, (0, 0.4, base), (2.6, 2.4, 6.4), 51, tip=0.6)
    # icicles over the belt, from the snout and along the flanks
    d = random.Random(5)
    for s in (-1, 1):
        for y in (-18.2, -17.0, -16.0, -12.6, -11.2, -9.8, -7.2, -1.2, 0.2, 3.6, 4.6):
            x = s * d.uniform(5.5, 6.3)
            L, r = d.choice((0.9, 1.4, 2.0, 3.8, 4.4)), d.uniform(0.34, 0.68)
            spun(p, "Secondary", (s * 4.6, y, base + 0.45), (x, y, base + 0.05), [(0, r * 1.3), (1, r)], 6)
            icicle(p, (x, y, base + 0.25), L, r, int(y * 10) + s)
    for i, x in enumerate((-3.4, -2.0, -0.6, 0.9, 2.3, 3.5)):
        icicle(p, (x, -21.2 + 0.25 * abs(x), base + 2.6), 2.0 + (i * 7) % 4 * 0.6, 0.5, i)
    b.spots["crevasse"] = [[s * 5.0, -3.9, base + 2.6] for s in (-1, 1)]
    b.spots["drips"] = [[s * 6.0, y, base - 2.0] for s in (-1, 1) for y in (-16.4, -9.4, -2.6, 2.6)]
    b.spots["vapor"] = [[s * 4.5, y, base + 1.5] for s in (-1, 1) for y in (-17.0, -4.0, 4.0)]


def mount(p):
    """The mounting plate, held over the ice by two orange booms that come up out of it."""
    p.loft(
        "Hardware",
        FLAT,
        [poly_at(z, box(-5.0 + d, -7.5 + d, 5.0 - d, 3.5 - d, 1.1)) for z, d in ((8.9, 0.25), (9.15, 0), (9.75, 0), (10.0, 0.2))],
    )
    for s in (-1, 1):
        stripes(p, wall(s, 5.02, -2.0, 9.45), 8.4, 0.55, 11, "Gold")
        for y in (-6.0, 2.0):
            pipe(p, "Primary", [(s * 2.0, y, TOP + 1.5), (s * 2.6, y, 6.5), (s * 3.6, y, 9.0)], 0.7, 8, 3)
            spun(p, "Detail", (s * 3.4, y, 8.55), (s * 3.75, y, 9.1), [(0, 0.95), (1, 0.95)], 10)


def build():
    b = Remake("ColossusTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    chassis(p)
    groomer(p, b)
    glacier(p, b)
    mount(p)
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", (0, -Y0, ZC), R), ("roller1", (0, Y0, ZC), R)]
    wheels += [(f"roller{2 + i}", (0, y, ROAD_Z), ROAD_R) for i, y in enumerate(ROAD_YS)]
    end_wheel(b.node("roller0", wheels[0][1], soft=0), True)
    end_wheel(b.node("roller1", wheels[1][1], soft=0), False)
    for name, at, _ in wheels[2:]:
        tyre(b.node(name, at, soft=0))
    chips(p, 80, 3, "Primary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, r in wheels]
    b.shine = dict(
        Primary=(0.3, 0.38),
        Secondary=(0.1, 0.12),
        Gold=(0.6, 0.35),
        Hardware=(0.55, 0.5),
        Detail=(0.85, 0.3),
        Foam=(0, 0.75),
    )
    return b
