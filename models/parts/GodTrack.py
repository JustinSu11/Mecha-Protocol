"""God track, "Pilgrimage". A temple that walks: its links are marble steps, four openwork prayer wheels turn around lamps of mint
light inside the belt, and two tiered roofs with upturned eaves, lanterns and prayer flags ride on top. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#a3202f",
    Secondary="#ddd2bc",
    Red="#d2452c",
    Gold="#dc9c28",
    Copper="#d9823c",
    Hardware="#2a2028",
    Detail="#c9c2b4",
)
MESHES = {
    "Primary": [("main", ("Primary", "Red"))],
    "Secondary": [("main", ("Secondary",))],
    "Accent": [("main", ("Gold", "Copper"))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#8a9a93"
SHADES = {"Glow": lit(GLOW, lambda at: ([(0.03, 0.46, 0.34), (0.2, 0.88, 0.66), (0.78, 1, 0.88)], flicker(at, 0.75)))}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.5, 40, 4.2, 18.8, -4.6
DRUMS = (-10.4, -3.5, 3.5, 10.4)
DRUM_R = 2.75
LOW, HIGH = ZC - R + 0.55, ZC + R - 0.55  # the inside of the belt


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def turned(p, ch, x, y, z0, z1, prof, sides=28):
    spun(p, ch, (x, y, z0), (x, y, z1), prof, sides)


def disc(p, ch, x, y, z0, z1, r, sides=28, c=0.12):
    t = min(0.45, c / (z1 - z0))
    turned(p, ch, x, y, z0, z1, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.14):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def radial(p, ch, x0, x1, a, r0, r1, w0, w1):
    d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


def petals(p, ch, x, y, z, r0, r1, n, up, turn=0.0):
    """A ring of lotus petals around a vertical axis, opening upwards (up=1) or downwards (-1)."""
    for i in range(n):
        a = TAU * i / n + turn
        d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        w = math.pi * r0 / n * 1.15
        rings = []
        for q, k in ((0.0, 0.75), (0.45, 1.0), (0.8, 0.6), (1.0, 0.05)):
            c = Vector((x, y, z + up * q * (r1 - r0))) + d * (r0 + (r1 - r0) * q * q)
            rings.append([tuple(c + t * w * k * s + d * o) for s, o in ((-1, 0), (0, 0.22 * k + 0.03), (1, 0), (0, -0.12))])
        p.loft(ch, FLAT, rings)


def link(q):
    """A marble step with a gold nosing along its leading edge, on a dark iron shoe."""
    h = PITCH / 2
    prism(q, "Hardware", -4.6, 4.6, [(-h + 0.1, -0.5), (h - 0.1, -0.5), (h - 0.1, 0.0), (-h + 0.1, 0.0)])
    prism(
        q,
        "Secondary",
        -5.2,
        5.2,
        [(-h + 0.14, -0.05), (h - 0.3, -0.05), (h - 0.14, 0.2), (h - 0.2, 0.68), (-h + 0.3, 0.68), (-h + 0.14, 0.45)],
    )
    cyl = [(0, 0.12), (0.01, 0.2), (0.99, 0.2), (1, 0.12)]
    spun(q, "Gold", (-5.3, h - 0.28, 0.62), (5.3, h - 0.28, 0.62), cyl, 8)
    for s in (-1, 1):
        prism(
            q,
            "Gold",
            s * 5.15,
            s * 5.55,
            [(-h + 0.35, -0.2), (h - 0.35, -0.2), (h - 0.15, 0.2), (h - 0.35, 0.55), (-h + 0.35, 0.55), (-h + 0.15, 0.2)],
        )
    for x in (-2.6, 0.0, 2.6):  # a carved lotus on the riser
        spun(q, "Gold", (x, -0.1, 0.66), (x, -0.1, 0.8), [(0, 0.46), (1, 0.28)], 8)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.6, [(-h + 0.1, -0.5), (h - 0.1, -0.5), (h - 0.1, 0.0), (-h + 0.1, 0.0)])
    slab(q, "Secondary", 5.2, [(-h + 0.14, -0.05), (h - 0.3, -0.05), (h - 0.2, 0.68), (-h + 0.3, 0.68)])
    slab(q, "Gold", 5.3, [(h - 0.48, 0.45), (h - 0.08, 0.45), (h - 0.08, 0.82), (h - 0.48, 0.82)])
    for s in (-1, 1):
        slab(q, "Gold", 0.2, [(-h + 0.2, -0.2), (h - 0.2, -0.2), (h - 0.3, 0.55), (-h + 0.3, 0.55)], s * 5.35)


def lotus_wheel(q):
    """The end wheels: a gilded wheel of eight spokes with a lotus boss, the same on both faces."""
    w = R - 0.55
    for s in (-1, 1):
        rim(q, "Gold", s * 3.0, s * 4.3, w - 0.75, w, sides=40)
        rim(q, "Copper", s * 3.2, s * 4.5, w - 0.6, w - 0.3, sides=40, c=0.08)
        for i in range(8):
            a = TAU * i / 8
            radial(q, "Gold", s * 3.4, s * 3.95, a, 0.9, w - 0.6, 0.16, 0.16)
            radial(q, "Copper", s * 3.45, s * 4.15, a, 1.6, 2.4, 0.36, 0.14)
            xs(
                q,
                "Secondary",
                s * 4.2,
                s * 4.65,
                math.sin(a + TAU / 16) * (w - 0.4),
                math.cos(a + TAU / 16) * (w - 0.4),
                [(0, 0.24), (1, 0.1)],
                8,
            )
        rim(q, "Copper", s * 3.45, s * 4.0, 1.9, 2.2, sides=32, c=0.08)
        xs(q, "Secondary", s * 3.2, s * 4.6, 0, 0, [(0, 1.35), (0.7, 1.25), (1, 0.9)], 16)
        xs(q, "Gold", s * 4.55, s * 5.4, 0, 0, [(0, 0.75), (0.5, 0.65), (1, 0.12)], 12)
    xs(q, "Hardware", -3.2, 3.2, 0, 0, [(0, 0.7), (1, 0.7)], 10)


def prayer_wheel(q):
    """An openwork mani drum: lotus caps top and bottom, eight mantra staves with gaps between them, and gilt bands."""
    h = (HIGH - LOW) / 2 - 0.45
    for z0, z1 in ((-h, -h + 0.55), (h - 0.55, h)):
        rim_prof = [
            (0, DRUM_R - 0.15),
            (0.3, DRUM_R),
            (0.7, DRUM_R),
            (1, DRUM_R - 0.15),
            (1, DRUM_R - 0.8),
            (0, DRUM_R - 0.8),
            (0, DRUM_R - 0.15),
        ]
        turned(q, "Gold", 0, 0, z0, z1, rim_prof, 32)
    for z in (-h, h):
        k = 1 if z > 0 else -1
        for i in range(4):  # spokes of the cap, to the axle
            a = TAU * i / 4 + 0.4
            d, t = Vector((math.cos(a), math.sin(a), 0)) * (DRUM_R - 0.6), Vector((-math.sin(a), math.cos(a), 0)) * 0.22
            q.loft("Copper", FLAT, [[tuple(v + Vector((0, 0, z - k * 0.3 + dz))) for v in (t, d + t, d - t, -t)] for dz in (-0.12, 0.12)])
        petals(q, "Gold", 0, 0, z - k * 0.1, 0.5, 1.4, 8, k)
    for i in range(8):  # the staves, each with its raised syllable
        a = TAU * i / 8
        d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        q.loft(
            "Red" if i % 2 else "Copper",
            FLAT,
            [
                [
                    tuple(d * r + t * w + Vector((0, 0, z)))
                    for r, w in ((DRUM_R - 0.45, -0.62), (DRUM_R - 0.08, -0.5), (DRUM_R - 0.08, 0.5), (DRUM_R - 0.45, 0.62))
                ]
                for z in (-h + 0.45, h - 0.45)
            ],
        )
        f = face(d * (DRUM_R - 0.1), t, (0, 0, 1), d)
        dice = random.Random(i)
        for k, v in enumerate((-1.7, -0.3, 1.1)):
            q.slab("Gold", f @ Matrix.Translation((0, v + 0.62, 0)), box(-0.4, -0.1, 0.4, 0.1), 0.16, 0.03)
            pts = [(dice.uniform(-0.34, 0.34), v + dice.uniform(-0.45, 0.5)) for _ in range(3)]
            pipe(q, "Gold", [f @ Vector((x, y, 0.08)) for x, y in [(pts[0][0], v + 0.55), *pts]], 0.09, 5, 3)
    for z in (-h * 0.55, h * 0.55):
        turned(
            q,
            "Gold",
            0,
            0,
            z - 0.14,
            z + 0.14,
            [(0, DRUM_R - 0.12), (0.5, DRUM_R + 0.06), (1, DRUM_R - 0.12), (1, DRUM_R - 0.35), (0, DRUM_R - 0.35), (0, DRUM_R - 0.12)],
            32,
        )


def drum_house(p, b):
    """Inside the belt: the two marble rails the drums stand between, the lamp in each drum, and slim pillars."""
    for y in DRUMS:
        disc(p, "Secondary", 0, y, LOW - 0.25, LOW + 0.45, 2.3, 24)
        disc(p, "Secondary", 0, y, HIGH - 0.45, HIGH + 0.25, 2.3, 24)
        turned(p, "Gold", 0, y, LOW, HIGH, [(0, 0.32), (1, 0.32)], 8)
        mid = (LOW + HIGH) / 2
        turned(
            p,
            "Glow",
            0,
            y,
            mid - 2.3,
            mid + 2.3,
            [(0, 0.35), (0.12, 1.15), (0.35, 1.6), (0.55, 1.35), (0.8, 0.9), (0.92, 0.5), (1, 0.1)],
            20,
        )
        for z in (mid - 1.5, mid + 1.5):
            disc(p, "Gold", 0, y, z - 0.1, z + 0.1, 1.55, 20, 0.05)
    for z0, z1 in ((LOW - 0.35, LOW + 0.15), (HIGH - 0.15, HIGH + 0.35)):
        p.loft("Hardware", FLAT, [poly_at(z, box(-2.0, -Y0, 2.0, Y0, 0.8)) for z in (z0, z1)])
    for y in (-14.2, -6.95, 0.0, 6.95, 14.2):
        turned(p, "Red", 0, y, LOW, HIGH, [(0, 0.8), (0.06, 0.55), (0.94, 0.55), (1, 0.8)], 10)
        for z in (LOW + 1.2, HIGH - 1.2):
            disc(p, "Gold", 0, y, z - 0.18, z + 0.18, 0.72, 10)
    for y in (-Y0, Y0):
        xs(p, "Detail", -3.1, 3.1, y, ZC, [(0, 0.5), (1, 0.5)], 10)


def lantern(p, x, y, top, size=1.0):
    """A paper lantern on a cord, in gold caps, with a tassel."""
    z = top - 0.7 * size
    pipe(p, "Hardware", [(x, y, top + 0.2), (x, y, z)], 0.09, 5, 1)
    turned(p, "Gold", x, y, z - 0.25 * size, z + 0.05, [(0, 0.62 * size), (1, 0.3 * size)], 8)
    turned(
        p,
        "Glow",
        x,
        y,
        z - 1.55 * size,
        z - 0.22 * size,
        [(0, 0.45 * size), (0.2, 0.68 * size), (0.5, 0.76 * size), (0.8, 0.68 * size), (1, 0.45 * size)],
        12,
    )
    for i in range(6):
        a = TAU * i / 6
        d = Vector((math.cos(a), math.sin(a), 0))
        pipe(
            p,
            "Red",
            [Vector((x, y, z - q * size)) + d * r * size for q, r in ((0.25, 0.5), (0.6, 0.76), (0.9, 0.82), (1.2, 0.76), (1.55, 0.5))],
            0.08,
            5,
            2,
        )
    turned(p, "Gold", x, y, z - 1.85 * size, z - 1.5 * size, [(0, 0.3 * size), (1, 0.56 * size)], 8)
    turned(p, "Red", x, y, z - 2.6 * size, z - 1.8 * size, [(0, 0.05), (0.3, 0.22 * size), (1, 0.1)], 6)


def roof(p, half, width, eave, ridge, lift, curl=1.0):
    """A tiled roof whose eaves sweep up towards both ends, with gilt ribs, ridge and curled corners."""

    def up(y):
        return lift * abs(y / half) ** 3.2

    def section(y):
        e, t = eave + up(y), ridge + up(y) * 0.55
        k = 1 - 0.06 * abs(y / half) ** 2
        return [(width * k, e), (width * 0.66, e + (t - e) * 0.22), (width * 0.36, e + (t - e) * 0.55), (0.9, t)]

    def ring_at(y):
        top = section(y)
        pts = [(-x, z) for x, z in top] + [(x, z) for x, z in reversed(top)]
        under = [(x, z - 0.42) for x, z in reversed(pts)]
        return [(x, y, z) for x, z in pts + under]

    ys = [-half + 2 * half * i / 24 for i in range(25)]
    p.loft("Primary", FLAT, [ring_at(y) for y in ys])
    n = int(half * 2 / 1.7)
    for i in range(n + 1):  # tile ribs
        y = -half + 0.25 + (2 * half - 0.5) * i / n
        top = section(y)
        for s in (-1, 1):
            pipe(p, "Red", [(s * x, y, z + 0.08) for x, z in top], 0.24, 6, 3)
            turned(p, "Gold", s * top[0][0], y, top[0][1] - 0.55, top[0][1] + 0.22, [(0, 0.08), (0.4, 0.3), (1, 0.24)], 8)
    for s in (-1, 1):
        pipe(p, "Gold", [(s * section(y)[0][0], y, section(y)[0][1] - 0.12) for y in ys], 0.27, 8, 1)
    pipe(p, "Gold", [(0, y, ridge + up(y) * 0.55 + 0.15) for y in ys], 0.45, 8, 1)
    for e in (-1, 1):
        y, z = e * half, eave + lift
        for s in (-1, 1):  # the curled corner with a pearl in it
            way = [
                (s * width * 0.9, y - e * 2.2, z - lift * 0.3),
                (s * width * 0.96, y - e * 0.2, z + 0.1),
                (s * width * 0.98, y + e * 1.3, z + 1.0),
                (s * width * 0.97, y + e * 1.2, z + 2.0),
                (s * width * 0.96, y + e * 0.4, z + 2.1),
            ]
            pipe(p, "Gold", way, lambda t: 0.52 - 0.34 * t, 8, 5)
            p.ball("Glow", (s * width * 0.96, y + e * 0.55, z + 1.35 * curl), 0.45 * curl, 10)
        crest = ridge + lift * 0.55
        pipe(
            p,
            "Gold",
            [
                (0, y - e * 1.2, crest),
                (0, y + e * 0.5, crest + 0.5 * curl),
                (0, y + e * 0.9, crest + 1.6 * curl),
                (0, y - e * 0.1, crest + 2.0 * curl),
            ],
            lambda t: 0.7 - 0.45 * t,
            8,
            5,
        )
        p.loft(
            "Secondary",
            FLAT,
            [
                [
                    (x, yy, h)
                    for x, h in ((-0.9, ridge + lift * 0.55 - 0.1), (0.9, ridge + lift * 0.55 - 0.1), (0, ridge + lift * 0.55 - 1.6))
                ]
                for yy in (y - e * 0.45, y - e * 0.1)
            ],
        )


def temple(p, b):
    """The terrace on the belt, its colonnade and balustrade, the two roofs and everything that hangs from them."""
    base = ZC + R + 0.95
    p.loft(
        "Secondary",
        FLAT,
        [
            poly_at(z, box(-4.4 - d, -17.5 - d, 4.4 + d, 17.5 + d, 1.2))
            for z, d in ((base, 0.2), (base + 0.3, 0.5), (base + 0.6, 0.1), (base + 0.95, 0.35))
        ],
    )
    floor = base + 0.95
    for s in (-1, 1):
        for y in (-16.0, -8.0, 0.0, 8.0, 16.0):
            turned(p, "Red", s * 4.0, y, floor, 4.6, [(0, 0.72), (0.08, 0.52), (0.92, 0.46), (1, 0.72)], 14)
            disc(p, "Secondary", s * 4.0, y, floor - 0.1, floor + 0.4, 0.95, 14)
            disc(p, "Gold", s * 4.0, y, floor + 0.55, floor + 0.85, 0.66, 14)
            turned(p, "Gold", s * 4.0, y, 3.85, 4.7, [(0, 0.55), (0.5, 0.95), (0.55, 0.8), (1, 1.15)], 8)
        for y0, y1 in ((-16.0, -8.0), (-8.0, 0.0), (0.0, 8.0), (8.0, 16.0)):  # balustrade and the arch under the eave
            pipe(p, "Gold", [(s * 4.45, y0, floor + 1.25), (s * 4.45, y1, floor + 1.25)], 0.2, 6, 1)
            for k in range(1, 6):
                y = y0 + (y1 - y0) * k / 6
                turned(
                    p,
                    "Red" if k != 3 else "Gold",
                    s * 4.45,
                    y,
                    floor - 0.05,
                    floor + 1.2,
                    [(0, 0.22), (0.3, 0.26), (0.7, 0.13), (1, 0.2)],
                    8,
                )
            m = (y0 + y1) / 2
            pipe(
                p,
                "Gold",
                [
                    (s * 4.0, y0 + 0.4, 3.2),
                    (s * 4.0, y0 + 1.8, 4.1),
                    (s * 4.0, m, 4.45),
                    (s * 4.0, y1 - 1.8, 4.1),
                    (s * 4.0, y1 - 0.4, 3.2),
                ],
                0.19,
                6,
                3,
            )
            lantern(p, s * 5.5, m, 4.35, 0.92)
            pipe(p, "Hardware", [(s * 4.0, m, 4.4), (s * 5.6, m, 4.55)], 0.16, 6, 1)
    # the shrine in the middle: a golden seat with a mint flame in an arch
    for y in (-12.0, -4.0, 4.0, 12.0):
        disc(p, "Gold", 0, y, floor - 0.05, floor + 0.55, 1.5, 16)
        petals(p, "Secondary", 0, y, floor + 0.5, 0.9, 1.7, 10, 1)
        turned(p, "Glow", 0, y, floor + 0.55, floor + 2.6, [(0, 0.4), (0.25, 0.85), (0.6, 0.45), (1, 0.03)], 12)
    p.loft("Hardware", FLAT, [poly_at(z, box(-3.6, -18.5, 3.6, 18.5, 1.0)) for z in (4.45, 4.85)])
    roof(p, 19.8, 6.4, 4.75, 6.4, 1.5)
    # the upper storey
    p.loft("Secondary", FLAT, [poly_at(z, box(-2.6, -8.6, 2.6, 8.6, 0.7)) for z in (5.9, 6.6)])
    for s in (-1, 1):
        for y in (-7.8, -2.6, 2.6, 7.8):
            turned(p, "Red", s * 2.5, y, 6.4, 7.6, [(0, 0.45), (0.2, 0.34), (0.8, 0.34), (1, 0.5)], 10)
        for y in (-5.2, 0.0, 5.2):
            f = face((s * 2.3, y, 7.0), (0, s, 0), (0, 0, 1), (s, 0, 0))
            p.slab("Glow", f, box(-1.6, -0.45, 1.6, 0.45, 0.3), 0.14, 0.03)
            for k in (-0.8, 0.0, 0.8):
                p.slab("Gold", f @ Matrix.Translation((k, 0, 0.1)), box(-0.09, -0.5, 0.09, 0.5), 0.14, 0.02)
    roof(p, 10.6, 4.9, 6.95, 8.0, 0.7, curl=0.65)
    # the finial and the mount on top of it
    disc(p, "Secondary", 0, 0, 8.3, 8.95, 2.4, 20)
    petals(p, "Gold", 0, 0, 8.55, 2.2, 3.3, 14, 1)
    p.loft(
        "Gold",
        FLAT,
        [poly_at(z, box(-4.4 + d, -4.4 + d, 4.4 - d, 4.4 - d, 1.6)) for z, d in ((9.25, 0.4), (9.45, 0), (9.85, 0), (10.0, 0.2))],
    )
    disc(p, "Hardware", 0, 0, 8.9, 9.35, 1.8, 16)
    disc(p, "Copper", 0, 0, 9.95, 9.99, 1.0, 16, 0.02)
    for s in (-1, 1):
        for y in (-3.0, 3.0):
            disc(p, "Hardware", s * 3.0, y, 9.9, 9.99, 0.55, 8, 0.02)
        f = face((s * 4.42, 0, 9.65), (0, s, 0), (0, 0, 1), (s, 0, 0))
        for k in (-2.1, -0.7, 0.7, 2.1):
            p.slab("Glow", f @ Matrix.Translation((k, 0, -0.02)), box(-0.4, -0.12, 0.4, 0.12, 0.08), 0.1, 0.02)
    # prayer flags from the crown down to the roof's corners
    colors = ("Secondary", "Red", "Gold", "Secondary", "Copper")
    for s in (-1, 1):
        for e in (-1, 1):
            a, c = Vector((s * 3.6, e * 4.2, 9.4)), Vector((s * 6.1, e * 19.6, 7.9))
            line = [a.lerp(c, t) + Vector((0, 0, -2.0 * math.sin(math.pi * t))) for t in [i / 12 for i in range(13)]]
            pipe(p, "Hardware", line, 0.08, 4, 1)
            for i in range(1, 12):
                m = line[i]
                way = (line[i + 1] - line[i - 1]).normalized()
                p.loft(
                    colors[i % 5],
                    FLAT,
                    [
                        [tuple(m + way * u + Vector((dx, 0, v))) for u, v in ((-0.55, 0), (0.55, 0), (0.45, -1.15), (-0.45, -1.15))]
                        for dx in (-0.05, 0.05)
                    ],
                )
    # incense burners at both ends of the terrace
    for y in (-20.6, 20.6):
        k = 1 if y > 0 else -1
        p.loft(
            "Hardware", FLAT, [[(x, yy, z) for x, z in box(-1.4, base - 0.2, 1.4, base + 0.3, 0.1)] for yy in (y - k * 3.4, y + k * 0.6)]
        )
        turned(p, "Copper", 0, y, base + 0.2, base + 2.1, [(0, 0.7), (0.15, 0.45), (0.35, 1.25), (0.7, 1.35), (0.85, 1.05), (1, 1.2)], 18)
        turned(p, "Glow", 0, y, base + 1.95, base + 2.15, [(0, 0.85), (1, 0.6)], 14)
        for s in (-1, 1):
            pipe(p, "Gold", [(s * 1.1, y, base + 1.2), (s * 1.9, y, base + 1.8), (s * 1.3, y, base + 2.4)], 0.18, 6, 4)
    b.spots["incense"] = [[0, y, base + 2.2] for y in (-20.6, 20.6)]
    b.spots["lanterns"] = [[s * 5.5, m, 2.9] for s in (-1, 1) for m in (-12.0, -4.0, 4.0, 12.0)]
    b.spots["shrine"] = [[0, y, floor + 1.4] for y in (-12.0, -4.0, 4.0, 12.0)]


def build():
    b = Remake("GodTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    drum_house(p, b)
    temple(p, b)
    belt(b, LINKS, link, plain_link)
    for name, y in (("roller0", -Y0), ("roller1", Y0)):
        lotus_wheel(b.node(name, (0, y, ZC), soft=0))
    for i, y in enumerate(DRUMS):
        prayer_wheel(b.node(f"prayer{i}", (0, y, (LOW + HIGH) / 2), soft=0))
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [["roller0", R], ["roller1", R]]
    b.spots["drums"] = [[0, y, (LOW + HIGH) / 2] for y in DRUMS]
    b.shine = dict(
        Primary=(0.25, 0.3),
        Secondary=(0.05, 0.3),
        Red=(0.3, 0.3),
        Gold=(0.85, 0.4),
        Copper=(0.9, 0.3),
        Hardware=(0.6, 0.45),
        Detail=(0.8, 0.35),
    )
    return b
