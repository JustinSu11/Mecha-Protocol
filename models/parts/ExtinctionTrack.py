"""Extinction track, "Extinction March". A woolly mammoth marches on, frozen into a glacier between two belts of black iron: its
domed head and great curled tusks break out in front, pale light stands behind it, ice needles hang still and black armor floats
over its back. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#2b2a36",
    Secondary="#2f7fd0",
    Foam="#bfe6ff",
    Copper="#9a5428",
    Red="#5c2a18",
    Ivory="#f0dfb4",
    Gold="#d9a234",
    Hardware="#1d1b22",
    Rock="#c4ccd6",
)
MESHES = {
    "Primary": [("main", ("Primary", "Hardware", "Rock"))],
    "Secondary": [("main", ("Secondary", "Foam"))],
    "Accent": [("main", ("Copper", "Red"))],
    "Detail": [("main", ("Ivory", "Gold"))],
    "Glow": [("main", ("Glow",))],
    "Primary.LawA": [("armor", None)],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
}
GLOW = "#8ea6b8"
SHADES = {"Glow": lit(GLOW, lambda at: ([(0.05, 0.2, 0.55), (0.2, 0.6, 0.95), (0.85, 0.97, 1)], flicker(at, 0.45)))}
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.4, 40, 4.0, 17.6, -5.2
UP = 2.0  # how high the head is carried


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def oval(p, ch, rings, sides=14):
    """A body of rings (y, z, half width, half height), each a rounded shape across the track."""
    p.loft(
        ch,
        FLAT,
        [[(w * math.cos(TAU * i / sides), y, z + h * math.sin(TAU * i / sides)) for i in range(sides)] for y, z, w, h in rings],
    )


def crystal(p, ch, at, way, long, wide, sides=6, turn=0.0):
    """An ice prism with a slanted point."""
    a, d = Vector(at), Vector(way).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    rings = []
    for q, k in ((0.0, 0.75), (0.15, 1.0), (0.72, 0.85), (1.0, 0.04)):
        rings.append(
            [
                tuple(a + d * long * q + (u * math.cos(TAU * i / sides + turn) + v * math.sin(TAU * i / sides + turn)) * wide * k)
                for i in range(sides)
            ]
        )
    p.loft(ch, FLAT, rings)


def tuft(p, ch, at, way, wide):
    """One lock of shaggy hair: a flat pointed blade that hangs from the hide."""
    a, b = Vector(at), Vector(at) + Vector(way)
    out = Vector((math.copysign(0.3, a.x), 0, 0))
    y = Vector((0, wide, 0))
    p.loft(
        ch,
        FLAT,
        [
            [tuple(a - y), tuple(a + out), tuple(a + y), tuple(a - out)],
            [tuple(a.lerp(b, 0.55) - y * 0.6 + out * 0.6), tuple(a.lerp(b, 0.55) + out * 1.7), tuple(a.lerp(b, 0.55) + y * 0.6 + out * 0.6), tuple(a.lerp(b, 0.55))],
            [tuple(b + Vector((0, -0.06, 0))), tuple(b + out * 0.4), tuple(b + Vector((0, 0.06, 0))), tuple(b)],
        ],
    )


BODY = [(-15.0, -0.8, 0.8, 1.4), (-13.5, -0.3, 2.9, 3.2), (-9.0, 0.6, 3.6, 3.6), (-3.0, 1.2, 4.0, 4.0), (3.0, 2.0, 4.4, 4.9), (7.5, 1.8, 4.1, 4.5), (10.5, 1.6, 2.8, 3.2)]
HEAD = [(8.0, 3.4, 2.6, 3.0), (11.0, 5.7, 3.7, 3.9), (13.5, 5.8, 3.6, 3.9), (15.8, 4.6, 2.8, 3.1), (17.4, 3.2, 1.6, 1.8)]


def at_body(y):
    for (y0, z0, w0, h0), (y1, z1, w1, h1) in zip(BODY, BODY[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t, w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
    return 1.0, 2.0, 2.0


def mammoth(p, b):
    oval(p, "Copper", BODY)
    oval(p, "Copper", HEAD)
    oval(p, "Red", [(10.2, 8.8, 0.9, 0.3), (11.5, 9.0, 2.0, 0.95), (13.2, 9.0, 1.7, 0.9), (14.4, 8.4, 0.6, 0.4)], 10)  # the dome
    dice = random.Random(7)
    hair = b.node("keephair", soft=0)
    for s in (-1, 1):
        for row, (lift, long) in enumerate(((0.55, 2.2), (0.12, 2.6), (-0.3, 3.0), (-0.7, 2.6))):
            y = -13.0 + row * 0.55
            while y < 8.5:
                z, w, h = at_body(y)
                at = (s * w * math.cos(math.asin(lift)) * 0.97, y, z + h * lift)
                tuft(hair, "Red" if (row + int(y)) % 3 == 0 else "Copper", at, (s * 0.35, -0.9, -long * dice.uniform(0.75, 1.15)), 0.85)
                y += 1.75
        # legs that reach down into the ice between the belts
        for y, bend in ((-11.0, -0.8), (5.0, 1.2)):
            pipe(p, "Red", [(s * 2.6, y, -0.5), (s * 3.0, y + bend, -4.6), (s * 2.9, y + bend * 0.5, -8.1)], lambda t: 1.75 - 0.65 * t, 10, 3)
            spun(p, "Copper", (s * 2.9, y + bend * 0.5, -8.9), (s * 2.9, y + bend * 0.5, -7.6), [(0, 1.55), (0.6, 1.45), (1, 1.1)], 10)
            for k in (-0.8, 0.0, 0.8):
                p.ball("Ivory", (s * (2.9 + 1.05), y + bend * 0.5 + k, -8.6), 0.34, 8)
        # the ear, the brow and the cold eye
        f = face((s * 3.75, 10.0, 4.4), (0, s, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Red", f, [(-1.6, -2.2), (0.6, -1.4), (1.4, 1.2), (0.2, 2.3), (-1.5, 1.4)], 0.55, 0.12)
        p.slab("Copper", f @ Matrix.Translation((-0.2, 0.0, 0.45)), [(-0.9, -1.4), (0.4, -0.9), (0.8, 0.8), (-0.1, 1.5), (-0.9, 0.8)], 0.3, 0.08)
        e = face((s * 3.65, 13.6, 6.0), (0, s, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Hardware", e, box(-0.8, -0.55, 0.8, 0.55, 0.4), 0.3, 0.08)
        p.slab("Glow", e @ Matrix.Translation((0, 0, 0.25)), box(-0.42, -0.26, 0.42, 0.26, 0.22), 0.14, 0.04)
        pipe(p, "Red", [(s * 3.45, 12.2, 6.7), (s * 3.95, 13.6, 7.0), (s * 3.4, 15.1, 6.4)], 0.38, 6, 4)
        # the great tusk, curled forward and up, in gilded clamps
        way = [(s * 2.3, 14.0, 2.6), (s * 3.8, 17.0, -0.9), (s * 5.7, 20.6, -0.8), (s * 6.1, 22.6, 2.4), (s * 5.0, 22.2, 6.4), (s * 3.2, 19.8, 7.8)]
        pipe(p, "Ivory", way, lambda t: 1.3 * (1 - t) ** 0.6 + 0.1, 12, 6)
        for a, c, r in ((way[0], way[1], 1.45), (way[2], way[3], 1.15)):
            a, c = Vector(a), Vector(c)
            d = (c - a).normalized()
            m = a.lerp(c, 0.45)
            spun(p, "Gold", tuple(m - d * 0.45), tuple(m + d * 0.45), [(0, r - 0.15), (0.2, r + 0.12), (0.8, r + 0.12), (1, r - 0.15)], 12)
    # the trunk, ringed, curling under between the tusks
    trunk = [(0, 16.2, 3.8), (0, 19.4, 2.2), (0, 20.8, -1.4), (0, 20.2, -4.6), (0, 21.4, -6.0), (0, 22.8, -4.6)]
    pipe(p, "Copper", trunk, lambda t: 1.55 - 1.1 * t, 12, 6)
    for i in range(1, 5):
        a, c = Vector(trunk[i - 1]), Vector(trunk[i])
        d = (c - a).normalized()
        m, r = a.lerp(c, 0.6), 1.55 - 1.1 * (i - 0.4) / 5
        spun(p, "Red", tuple(m - d * 0.2), tuple(m + d * 0.2), [(0, r), (0.5, r + 0.18), (1, r)], 12)


def glacier(p, b):
    """The ice it stands frozen in: a floor between the belts, clusters at the rump and under the chin, and still needles."""
    dice = random.Random(3)
    for y in [-15.0 + 3.0 * i for i in range(11)]:
        for s in (-1, 1):
            crystal(p, "Secondary", (s * 3.6, y + dice.uniform(-1, 1), -8.6), (s * 0.12, dice.uniform(-0.4, 0.4), 1), dice.uniform(2.4, 5.2), dice.uniform(1.0, 1.5), turn=y)
            crystal(p, "Foam", (s * 4.6, y + 1.4, -8.6), (s * 0.3, dice.uniform(-0.3, 0.3), 1), dice.uniform(1.4, 2.8), 0.6, 5)
    prism(p, "Secondary", -3.6, 3.6, [(-16.0, -9.0), (16.0, -9.0), (15.0, -7.2), (-15.0, -7.2)])
    for x, y, z, long, wide, lean in (
        (0, -14.0, -5.0, 11.5, 2.3, -0.55),
        (2.2, -16.0, -6.0, 9.0, 1.6, -0.8),
        (-2.4, -12.5, -6.0, 10.0, 1.7, -0.35),
        (3.6, -9.5, -7.0, 7.5, 1.3, -0.3),
        (-3.8, -17.0, -6.5, 6.5, 1.3, -1.0),
        (0, -9.0, 2.6, 6.0, 1.3, -0.7),
    ):
        crystal(p, "Secondary", (x, y, z), (x * 0.05, lean, 1), long, wide)
        crystal(p, "Foam", (x * 1.3 + 0.6, y - 0.8, z), (x * 0.1, lean * 1.5, 1), long * 0.66, wide * 0.55, 5)
    # the pale light behind it: a ring of cold plates that shows round the outline
    for s in (-1, 1):
        for y0, z0, long, ang in ((-7.0, 3.6, 4.0, -0.5), (-2.0, 4.6, 5.0, -0.2), (3.0, 6.0, 4.0, 0.05)):
            crystal(p, "Glow", (s * 0.8, y0, z0), (s * 0.05, ang, 1), long, 0.9, 6)
        for y in (-12.5, -5.5, 1.5, 8.5):
            crystal(p, "Glow", (s * 4.7, y, -8.4), (s * 0.1, -0.15, 1), 2.7, 0.55, 5)
    for i in range(14):  # needles that hang still in the air
        s = 1 if i % 2 else -1
        y = -21.0 + i * 1.5 + dice.uniform(-0.6, 0.6)
        crystal(p, "Foam" if i % 3 else "Glow", (s * dice.uniform(4.8, 6.3), y, dice.uniform(4.0, 7.6)), (s * 0.1, -0.35, 1 if i % 4 < 2 else -1), dice.uniform(1.3, 2.4), 0.24, 4)


def rails(p, b):
    """The iron frame inside the belts and the mount over the shoulders."""
    for s in (-1, 1):
        prism(p, "Primary", s * 4.4, s * 5.4, [(-Y0, ZC - 1.0), (-Y0 + 2, ZC - 1.9), (Y0 - 2, ZC - 1.9), (Y0, ZC - 1.0), (Y0 - 2, ZC + 0.1), (-Y0 + 2, ZC + 0.1)])
        for y0, y1 in ((-14.0, -5.0), (-4.0, 5.0), (6.0, 14.0)):
            prism(p, "Hardware", s * 5.3, s * 5.7, [(y0, ZC - 1.4), (y1, ZC - 1.4), (y1 - 0.7, ZC - 0.3), (y0 + 0.7, ZC - 0.3)])
            for y in (y0 + 0.8, y1 - 0.8):
                xs = [(s * 5.6, y, ZC - 0.9), (s * 6.1, y, ZC - 0.9)]
                spun(p, "Gold", xs[0], xs[1], [(0, 0.5), (0.5, 0.45), (1, 0.15)], 10)
        for y in (-Y0, Y0):
            spun(p, "Hardware", (s * 3.0, y, ZC), (s * 5.4, y, ZC), [(0, 0.9), (1, 0.9)], 10)
    # a yoke over the back holds the mount
    for y in (-4.5, 3.5):
        for s in (-1, 1):
            pipe(p, "Hardware", [(s * 4.6, y, ZC), (s * 5.0, y, 2.6), (s * 3.2, y * 0.7, 7.4), (s * 1.6, y * 0.5, 8.9)], 0.55, 8, 4)
            spun(p, "Gold", (s * 4.9, y, 1.2), (s * 5.05, y, 2.4), [(0, 0.6), (0.2, 0.82), (0.8, 0.82), (1, 0.6)], 10)
    p.loft("Primary", FLAT, [poly_at(z, box(-3.6 + d, -4.0 + d, 3.6 - d, 4.0 - d, 1.3)) for z, d in ((8.7, 0.35), (9.0, 0), (9.7, 0), (10.0, 0.25))])
    p.loft("Gold", FLAT, [poly_at(z, box(-3.8, -4.2, 3.8, 4.2, 1.4)) for z in (9.15, 9.45)])


def armor(q):
    """Black plates that float over its back and flanks, each with an edge of steel and gilt studs."""
    for s in (-1, 1):
        for y, z, w, h, lean in ((-12.0, 4.0, 6.0, 2.8, 0.2), (-5.0, 6.2, 6.6, 3.0, 0.12), (6.0, 7.9, 5.0, 2.5, -0.1), (-19.6, 1.2, 4.4, 2.6, 0.45)):
            f = face((s * 5.6, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0)) @ Matrix.Rotation(lean * s, 4, "Z")
            shape = [(-w / 2, -h / 2 + 0.6), (-w / 2 + 0.9, -h / 2), (0, -h / 2 + 0.5), (w / 2, -h / 2 - 0.4), (w / 2 - 0.3, h / 2 - 0.5), (w / 2 - 1.6, h / 2), (-w / 2 + 0.4, h / 2 - 0.2)]
            q.slab("Rock", f, shape, 0.35, 0.08)
            q.slab("Primary", f @ Matrix.Translation((0, 0, 0.3)), [(u * 0.88, v * 0.8) for u, v in shape], 0.45, 0.14)
            q.slab("Primary", f @ Matrix.Translation((0, 0.1, 0.65)), [(u * 0.55, v * 0.42) for u, v in shape], 0.35, 0.1)
            for u in (-w * 0.33, w * 0.33):
                q.ball("Gold", tuple((f @ Matrix.Translation((u, -h * 0.18, 0.85))).translation), 0.3, 8)
            q.slab("Gold", f @ Matrix.Translation((0, 0.15, 0.9)), [(-w * 0.2, 0), (0, -0.55), (w * 0.2, 0), (0, 0.55)], 0.2, 0.06)
            q.slab("Gold", f @ Matrix.Translation((0, h * 0.42, 0.55)), box(-w * 0.34, -0.14, w * 0.3, 0.14, 0.1), 0.2, 0.04)


def link(q):
    """An iron shoe with a ridged grouser, a frost cleat in the middle and gilded pins at both ends."""
    h = PITCH / 2
    prism(q, "Hardware", -5.6, 5.6, [(-h + 0.08, -0.45), (h - 0.08, -0.45), (h - 0.12, 0.05), (-h + 0.12, 0.05)])
    for s in (-1, 1):
        prism(q, "Primary", s * 1.7, s * 6.0, [(-h + 0.2, 0.0), (h - 0.2, 0.0), (h - 0.45, 0.45), (-0.1, 0.9), (-h + 0.35, 0.4)])
        prism(q, "Rock", s * 5.9, s * 6.6, [(-h + 0.45, -0.3), (h - 0.45, -0.3), (h - 0.3, 0.15), (0, 0.5), (-h + 0.3, 0.15)])
        spun(q, "Gold", (s * 6.55, 0, -0.05), (s * 6.95, 0, -0.05), [(0, 0.34), (1, 0.16)], 8)
    crystal(q, "Foam", (0, 0, 0), (0, 0.15, 1), 1.2, 0.85, 5)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 5.6, [(-h + 0.08, -0.45), (h - 0.08, -0.45), (h - 0.12, 0.05), (-h + 0.12, 0.05)])
    for s in (-1, 1):
        slab(q, "Primary", 2.2, [(-h + 0.2, 0.0), (h - 0.2, 0.0), (-0.1, 0.9)], s * 3.8)
        slab(q, "Rock", 0.4, [(-h + 0.4, -0.3), (h - 0.4, -0.3), (0, 0.5)], s * 6.2)
    slab(q, "Foam", 0.6, [(-0.6, 0.0), (0.6, 0.0), (0, 1.1)])


def wheel(q):
    """End wheels: a toothed iron ring with six ivory rib spokes round a frozen hub."""
    w = R - 0.5
    for s in (-1, 1):
        rim = [(0, w - 0.1), (0.3, w), (0.7, w), (1, w - 0.1), (1, w - 0.8), (0, w - 0.8), (0, w - 0.1)]
        spun(q, "Primary", (s * 3.6, 0, 0), (s * 5.2, 0, 0), rim, 28)
        spun(q, "Gold", (s * 5.1, 0, 0), (s * 5.45, 0, 0), [(0, w - 0.2), (1, w - 0.45), (1, w - 0.75), (0, w - 0.85), (0, w - 0.2)], 28)
        for i in range(6):
            a = TAU * i / 6
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pipe(q, "Ivory", [Vector((s * 4.6, 0, 0)) + d * 0.9, Vector((s * 5.0, 0, 0)) + d * 2.2 + t * 0.55, Vector((s * 4.6, 0, 0)) + d * (w - 0.6)], lambda k: 0.45 - 0.2 * k, 6, 3)
            q.ball("Rock", (s * 5.3, math.sin(a + 0.52) * (w - 0.45), math.cos(a + 0.52) * (w - 0.45)), 0.3, 8)
        spun(q, "Hardware", (s * 3.6, 0, 0), (s * 5.4, 0, 0), [(0, 1.4), (0.8, 1.35), (1, 1.0)], 12)
        crystal(q, "Foam", (s * 5.3, 0, 0), (s, 0, 0), 1.3, 0.95, 6)


def build():
    b = Remake("ExtinctionTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    mammoth(p, b)
    glacier(p, b)
    rails(p, b)
    armor(b.node("armor", soft=0.05))
    belt(b, LINKS, link, plain_link)
    for name, y in (("roller0", -Y0), ("roller1", Y0)):
        wheel(b.node(name, (0, y, ZC), soft=0))
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [["roller0", R], ["roller1", R]]
    b.shine = dict(
        Primary=(0.6, 0.35),
        Secondary=(0.15, 0.18),
        Foam=(0.1, 0.2),
        Copper=(0.05, 0.7),
        Red=(0.05, 0.75),
        Ivory=(0.05, 0.35),
        Gold=(0.85, 0.35),
        Hardware=(0.6, 0.45),
        Rock=(0.85, 0.3),
    )
    return b
