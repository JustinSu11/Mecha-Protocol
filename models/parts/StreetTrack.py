"""Street track, "Paver Tread". A road paver on rubber blocks: the hopper with hot asphalt and push rollers in front, the operator's
deck under a canopy in the middle, and behind the belt the screed with its turning auger, a row of blue gas burners under it and a
drum of neon road paint. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#7b35c9",
    Secondary="#352650",
    Gold="#b8ee1c",
    Red="#e8326e",
    Hardware="#26232a",
    Detail="#c6c8d2",
    Ivory="#efeadb",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Red"))],
    "Accent": [("main", ("Gold",))],
    "Hardware": [("main", ("Hardware", "Detail", "Ivory"))],
    "Glow": [("main", ("Glow",))],
    "Accent.LawA": [("auger", None)],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None), ("keeproller0", None)],
    "Detail.Roller1": [("roller1", None), ("keeproller1", None)],
}
GLOW = "#c8c8c8"
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.125, 36, 3.5, 13.6, -5.9
AUGER = (-21.7, -4.7)  # y, z
BLUE = [(0.02, 0.12, 0.75), (0.05, 0.45, 1), (0.55, 0.9, 1)]
LIME = [(0.3, 0.75, 0.0), (0.62, 1, 0.08)]
HOT = [(0.55, 0.04, 0.01), (1, 0.36, 0.03), (1, 0.8, 0.3)]


def lights(at):
    if at.y < -17 and at.z < -6.6:  # the burners: white-blue at the mouth, deep blue at the tips
        return BLUE, (at.z + 9.8) / 3.0
    if at.y > 3 and at.z > 2.5:  # the asphalt
        return HOT, flicker(at, 1.1)
    return LIME, flicker(at, 0.45)


SHADES = {"Glow": lit(GLOW, lights)}


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def block(p, ch, levels, cut=0.5):
    """Outlines stacked up z: (z, half width, back, front)."""
    p.loft(ch, FLAT, [poly_at(z, box(-w, y0, w, y1, cut)) for z, w, y0, y1 in levels])


def cyl(p, ch, a, b, r, sides=18, c=0.14):
    L = (Vector(b) - Vector(a)).length
    t = min(0.4, c / L)
    spun(p, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=32, c=0.12):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def side(s, x, y, z):
    return face((s * x, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0))


def link(q):
    """A rubber block on its steel shoe, with three deep treads and bright pins."""
    h = PITCH / 2
    prism(q, "Hardware", -4.6, 4.6, [(-h + 0.03, -0.3), (h - 0.03, -0.3), (h - 0.03, 0.25), (-h + 0.03, 0.25)])
    for x in (-2.95, 0, 2.95):
        prism(q, "Hardware", x - 1.3, x + 1.3, [(-h + 0.2, 0.2), (h - 0.2, 0.2), (h - 0.5, 0.9), (-h + 0.5, 0.9)])
    for s in (-1, 1):
        prism(q, "Detail", s * 4.6, s * 5.1, [(-h + 0.1, -0.35), (h - 0.1, -0.35), (h - 0.35, 0.45), (-h + 0.35, 0.45)])
        cyl(q, "Gold", (s * 5.0, h, 0.0), (s * 5.45, h, 0.0), 0.3, 8, 0.07)
        prism(q, "Hardware", s * 1.2, s * 1.9, [(-0.5, -0.6), (0.5, -0.6), (0.3, -0.25), (-0.3, -0.25)])


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.6, [(-h + 0.03, -0.3), (h - 0.03, -0.3), (h - 0.03, 0.3), (-h + 0.03, 0.3)])
    slab(q, "Hardware", 4.2, [(-h + 0.3, 0.25), (h - 0.3, 0.25), (h - 0.55, 0.9), (-h + 0.55, 0.9)])
    for s in (-1, 1):
        slab(q, "Detail", 0.25, [(-h + 0.1, -0.35), (h - 0.1, -0.35), (h - 0.35, 0.45), (-h + 0.35, 0.45)], s * 4.85)


def wheel(q, r, deep, spokes):
    """A wheel with a lime rim ring and whole spokes, so that the turning shows."""
    rim(q, "Hardware", -deep + 0.4, deep - 0.4, r - 0.6, r, c=0.05)
    cyl(q, "Hardware", (-deep + 0.3, 0, 0), (deep - 0.3, 0, 0), 0.6, 10)
    for s in (-1, 1):
        rim(q, "Gold", s * (deep - 0.55), s * deep, r - 0.75, r - 0.2)
        for i in range(spokes):
            a = TAU * i / spokes
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pts = [d * 0.5 + t * 0.3, d * (r - 0.65) + t * 0.45, d * (r - 0.65) - t * 0.45, d * 0.5 - t * 0.3]
            q.loft("Detail", FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (s * (deep - 0.5), s * (deep - 0.1))])
            a += math.pi / spokes
            cyl(
                q,
                "Detail",
                (s * (deep - 0.1), math.sin(a) * (r - 0.48), math.cos(a) * (r - 0.48)),
                (s * (deep + 0.15), math.sin(a) * (r - 0.48), math.cos(a) * (r - 0.48)),
                0.16,
                6,
                0.04,
            )
        spun(
            q,
            "Red",
            (s * (deep - 0.2), 0, 0),
            (s * (deep + 0.6), 0, 0),
            [(0, r * 0.34), (0.55, r * 0.31), (0.7, r * 0.2), (1, r * 0.14)],
            16,
        )


def plain_wheel(q, r, deep, spokes):
    rim(q, "Hardware", -deep + 0.5, deep - 0.5, r - 0.6, r, sides=20, c=0.05)
    for s in (-1, 1):
        rim(q, "Gold", s * (deep - 0.6), s * (deep - 0.05), r - 0.75, r - 0.25, sides=18)
        for i in range(spokes):
            a = TAU * i / spokes
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pts = [d * 0.3 + t * 0.34, d * (r - 0.7) + t * 0.45, d * (r - 0.7) - t * 0.45, d * 0.3 - t * 0.34]
            q.loft("Detail", FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (s * (deep - 0.6), s * (deep - 0.2))])
        spun(q, "Red", (s * (deep - 0.5), 0, 0), (s * (deep + 0.5), 0, 0), [(0, r * 0.3), (1, r * 0.2)], 8)


def chassis(p, fine):
    for s in (-1, 1):
        prism(p, "Secondary", s * 1.4, s * 2.3, [(-15.5, -6.6), (-13.5, -4.2), (13.5, -4.2), (15.5, -6.6), (12, -7.0), (-12, -7.0)])
        for y in (-Y0, Y0):
            cyl(p, "Detail", (s * 1.4, y, ZC), (s * 3.0, y, ZC), 0.55, 10)
        # the deck plate over the belt with a lime edge and the neon strip under it
        prism(p, "Primary", s * 1.5, s * 5.9, [(-16.6, -1.75), (11.5, -1.75), (11.5, -0.75), (-16.0, -0.75)])
        prism(p, "Gold", s * 5.5, s * 6.15, [(-16.4, -0.9), (11.6, -0.9), (11.4, -0.55), (-16.2, -0.55)])
        prism(p, "Glow", s * 5.3, s * 5.85, [(-15.5, -2.15), (10.8, -2.15), (10.8, -1.7), (-15.5, -1.7)])
        for y in (-14.5, -7.5, 0, 7.5):
            prism(p, "Hardware", s * 5.0, s * 6.05, [(y - 0.35, -2.3), (y + 0.35, -2.3), (y + 0.35, -1.55), (y - 0.35, -1.55)])
        # the engine house under the deck: a panel with louvres, a hose reel and pipes
        f = side(s, 6.0, -8.6, 1.3)
        block_y = (-13.6, -3.4)
        prism(
            p,
            "Primary",
            s * 3.0,
            s * 5.6,
            [(block_y[0], -0.8), (block_y[1], -0.8), (block_y[1], 2.7), (block_y[0] + 0.9, 3.4), (block_y[0], 2.7)],
        )
        p.slab("Secondary", side(s, 5.6, -10.3, 1.1), box(-2.7, -1.5, 2.7, 1.5, 0.45), 0.3, 0.1)
        for i in range(5):
            p.slab(
                "Gold", side(s, 5.6, -12.1 + i * 0.9, 1.1) @ Matrix.Translation((0, 0, 0.25)), box(-0.22, -1.1, 0.22, 1.1, 0.1), 0.2, 0.05
            )
        for u, v in ((-12.9, -0.3), (-7.7, -0.3), (-12.9, 2.3), (-7.7, 2.3)):
            fine.bolt(side(s, 5.6, u, v), 0, 0, 0.3, 0.22, "Detail")
        rim(p, "Red", s * 5.6, s * 6.2, 1.15, 1.7, -5.3, 1.1, 24)
        for i in range(6):
            a = TAU * i / 6
            pipe(p, "Red", [(s * 5.9, -5.3, 1.1), (s * 5.9, -5.3 + math.sin(a) * 1.4, 1.1 + math.cos(a) * 1.4)], 0.17, 6, 1)
        cyl(p, "Gold", (s * 5.6, -5.3, 1.1), (s * 6.45, -5.3, 1.1), 0.42, 10)
        braid(fine, [(s * 5.9, -5.3, -0.4), (s * 6.3, -3.4, -1.0), (s * 6.0, -1.6, 0.4), (s * 4.6, -0.6, 1.6)], 0.3, "Red")
        # the middle: a fuel tank with straps and filler, and the tow point of the screed arm
        cyl(p, "Detail", (s * 4.3, -2.5, 1.0), (s * 4.3, 4.5, 1.0), 1.75, 24, 0.35)
        for y in (-1.3, 1.0, 3.3):
            spun(p, "Secondary", (s * 4.3, y - 0.3, 1.0), (s * 4.3, y + 0.3, 1.0), [(0, 1.75), (0.3, 1.95), (0.7, 1.95), (1, 1.75)], 24)
        cyl(p, "Red", (s * 4.3, 2.2, 2.6), (s * 4.3, 2.2, 3.3), 0.45, 10)
        gauge(fine, side(s, 6.1, -0.1, 1.2), 0.75, "Gold", turn=1.1)
        # the screed arm: a long lime beam from the tow point back to the screed
        pipe(p, "Gold", [(s * 6.45, 5.4, -1.3), (s * 6.55, -12.0, -2.0), (s * 6.55, -18.0, -3.0), (s * 6.5, -19.6, -3.6)], 0.48, 8, 1)
        cyl(p, "Red", (s * 5.6, 5.4, -1.3), (s * 7.0, 5.4, -1.3), 0.8, 14)
        cyl(p, "Detail", (s * 6.9, 5.4, -1.3), (s * 7.0, 5.4, -1.3), 0.35, 6, 0.02)
        # the ram that lifts the screed
        cyl(p, "Hardware", (s * 6.5, -13.6, 3.0), (s * 6.55, -15.6, 0.4), 0.55, 12)
        cyl(p, "Detail", (s * 6.55, -15.4, 0.6), (s * 6.55, -17.2, -2.4), 0.3, 10)
        cyl(p, "Secondary", (s * 5.4, -13.6, 3.0), (s * 6.9, -13.6, 3.0), 0.5, 10)


def bogies(p):
    """Between the wheels: two walking beams that press the belt down with rubber skids, each on a fat coil spring."""
    low = ZC - R + 0.5
    for s in (-1, 1):
        for y in (-4.6, 4.6):
            prism(p, "Hardware", s * 2.3, s * 4.4, [(y - 3.6, low + 0.7), (y - 2.7, low), (y + 2.7, low), (y + 3.6, low + 0.7)])
            prism(p, "Gold", s * 3.9, s * 4.7, [(y - 3.2, low + 0.6), (y + 3.2, low + 0.6), (y + 1.1, low + 2.5), (y - 1.1, low + 2.5)])
            cyl(p, "Red", (s * 4.4, y, low + 1.8), (s * 5.1, y, low + 1.8), 0.9, 14)
            cyl(p, "Detail", (s * 5.0, y, low + 1.8), (s * 5.3, y, low + 1.8), 0.4, 6, 0.05)
            spring(p, (s * 3.4, y, low + 2.3), (s * 3.4, y, -1.7), 0.85, 3.5, 0.24, "Detail", "Red")


def hopper(p, fine, b):
    """In front: the bin with its wings folded up, heaped with hot asphalt, and the push rollers under its lip."""
    block(p, "Secondary", [(-1.6, 3.4, 5.6, 18.2), (-0.4, 4.0, 5.4, 19.4)])
    for s in (-1, 1):
        # a wing: a sloped wall that leans outward
        rings = [
            [(s * x, y, z) for x, y, z in ((x0, y0, z0), (x0 + 0.55, y0, z0), (x1 + 0.55, y1, z1), (x1, y1, z1))]
            for x0, y0, z0, x1, y1, z1 in ((3.6, 5.4, -0.6, 5.6, 5.8, 3.6), (3.6, 19.4, -0.6, 6.2, 21.4, 4.6))
        ]
        p.loft("Primary", FLAT, rings)
        pipe(p, "Gold", [(s * 5.95, 5.8, 3.75), (s * 6.55, 21.4, 4.75)], 0.34, 8, 1)
        for i, y in enumerate((8.2, 11.8, 15.4, 19.0)):
            z = 3.7 + (y - 5.8) / 15.6 * 1.0
            pipe(p, "Secondary", [(s * 4.35, y - 0.3, -0.5), (s * (6.15 + i * 0.15), y, z - 0.3)], 0.3, 6, 1)
            fine.bolt(side(s, 6.3 + i * 0.15, y, z - 0.55), 0, 0, 0, 0.2, "Detail")
        cyl(p, "Detail", (s * 4.3, 9.0, -1.0), (s * 5.3, 12.6, 1.6), 0.3, 8)
        # push rollers that the truck's wheels lean on
        prism(p, "Hardware", s * 1.6, s * 2.3, [(18.0, -1.6), (22.4, -2.8), (22.4, -1.6), (18.0, -0.2)])
        cyl(p, "Hardware", (s * 0.6, 22.2, -2.3), (s * 5.2, 22.2, -2.3), 1.25, 20, 0.3)
        for x in (1.6, 2.9, 4.2):
            rim(p, "Detail", s * (x - 0.2), s * (x + 0.2), 1.0, 1.36, 22.2, -2.3, 20, 0.06)
        cyl(p, "Red", (s * 5.2, 22.2, -2.3), (s * 5.8, 22.2, -2.3), 0.6, 10)
        # head lamps on the front corners
        cyl(p, "Hardware", (s * 5.6, 20.0, 5.6), (s * 5.6, 21.2, 5.6), 0.85, 16)
        spun(p, "Ivory", (s * 5.6, 21.15, 5.6), (s * 5.6, 21.5, 5.6), [(0, 0.66), (1, 0.3)], 14)
        pipe(p, "Detail", [(s * 5.6, 20.4, 4.3), (s * 5.6, 20.6, 5.0)], 0.25, 6, 1)
    # the end walls
    p.slab(
        "Primary", face((0, 5.6, 1.4), (1, 0, 0), (0, 0, 1), (0, -1, 0)), [(-4.0, -2.0), (4.0, -2.0), (5.5, 2.3), (-5.5, 2.3)], 0.5, 0.12
    )
    p.slab(
        "Primary",
        face((0, 19.6, 0.6), (1, 0, 0), (0, 0.42, 1), (0, 1, -0.42)),
        [(-4.0, -1.3), (4.0, -1.3), (5.0, 1.6), (-5.0, 1.6)],
        0.5,
        0.12,
    )
    stripes(fine, face((0, 5.3, 0.6), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 7.0, 1.1, 8, "Gold")
    # the heap: dark lumps of hot mix with glowing seams between them
    block(p, "Glow", [(0.0, 3.4, 6.6, 18.0), (3.2, 3.6, 7.6, 17.6), (4.7, 1.8, 10.0, 15.4)], 1.2)
    d = random.Random(5)
    for _ in range(70):
        y = d.uniform(7.0, 18.0)
        x = d.uniform(-3.9, 3.9)
        z = 5.3 - abs(x) * 0.35 - abs(y - 12.8) * 0.2 + d.uniform(-0.4, 0.3)
        r = d.uniform(0.55, 1.05)
        spun(
            p,
            "Hardware",
            (x, y - r * 0.6, z - 0.1),
            (x, y + r * 0.6, z + d.uniform(-0.2, 0.4)),
            [(0, r * 0.4), (0.45, r), (1, r * 0.35)],
            5,
        )
    b.spots["heap"] = [0, 12.5, 5.6]


def deck(p, fine, b):
    """The operator's place: a console with wheel and seat, the stack, and the canopy that carries the mech."""
    block(p, "Secondary", [(-0.8, 3.0, -9.0, 5.0), (2.9, 2.8, -8.6, 4.6)])
    # console and seat
    block(p, "Gold", [(2.8, 2.6, 1.2, 4.2), (4.4, 2.4, 2.2, 4.0)], 0.35)
    for x in (-1.5, 0, 1.5):
        gauge(fine, face((x, 1.9, 3.7), (-1, 0, 0), (0, 0.6, 1), (0, -1, 0.6)), 0.55, "Detail", turn=x)
    for s in (-1, 1):
        block(p, "Red", [(2.9, 0.9, -2.6, -0.8), (3.5, 0.9, -2.6, -0.8)], 0.25)
        prism(p, "Red", s * 0.2, s * 1.9, [(-3.0, 3.2), (-2.4, 3.2), (-2.8, 5.6), (-3.4, 5.6)])
        pipe(p, "Detail", [(s * 2.7, 0.8, 2.9), (s * 2.7, 0.3, 5.0)], 0.2, 6, 1)
        spun(p, "Red", (s * 2.7, 0.3, 4.9), (s * 2.7, 0.25, 5.5), [(0, 0.3), (0.5, 0.45), (1, 0.2)], 10)
        # the posts of the canopy
        for y in (-7.4, 3.4):
            cyl(p, "Detail", (s * 3.9, y, 0.5), (s * 4.0, y, 8.6), 0.36, 10)
            cyl(p, "Gold", (s * 3.93, y, 2.2), (s * 3.93, y, 3.0), 0.6, 10)
        pipe(fine, "Detail", [(s * 4.0, -7.4, 5.4), (s * 4.0, -2.0, 8.4)], 0.18, 6, 1)
    # the stack with its heat shield, and the beacon bar
    cyl(p, "Hardware", (0, -10.6, 2.0), (0, -10.6, 8.2), 0.7, 14)
    for z in (3.8, 4.7, 5.6, 6.5):
        cyl(p, "Detail", (0, -10.6, z), (0, -10.6, z + 0.45), 1.05, 16)
    spun(p, "Red", (0, -10.6, 8.1), (0, -10.6, 9.0), [(0, 0.7), (0.3, 1.0), (1, 0.85)], 14)
    b.spots["stack"] = [0, -10.6, 9.1]
    # the canopy
    block(p, "Primary", [(8.3, 6.2, -9.4, 5.4), (8.8, 6.5, -9.8, 5.8), (9.5, 5.6, -8.8, 4.8)], 1.6)
    block(p, "Hardware", [(9.4, 3.6, -5.0, 2.0), (10.0, 3.2, -4.6, 1.6)], 0.8)
    for s in (-1, 1):
        stripes(fine, side(s, 6.45, -2.0, 8.8), 11.5, 0.6, 12, "Gold")
        KEEP = p
        KEEP.slab("Gold", side(s, 6.3, -2.0, 8.8), box(-5.8, -0.32, 5.8, 0.32), 0.14, 0.03)
        for y in (-8.3, 4.3):
            spun(p, "Gold", (s * 4.9, y, 9.3), (s * 4.9, y, 9.95), [(0, 0.55), (0.5, 0.6), (1, 0.2)], 10)


def screed(p, fine, b):
    """Behind the belt: the auger's trough, the heated screed plate, the burners under it and the paint drum over it."""
    y, z = AUGER
    # the screed box in front of the auger, and the screed plate under it
    prism(p, "Primary", -6.3, 6.3, [(-20.1, -6.8), (-19.3, -6.8), (-17.6, -5.0), (-17.6, -3.4), (-19.0, -2.6), (-20.1, -3.0)])
    prism(p, "Hardware", -6.6, 6.6, [(-23.2, -7.3), (-17.6, -7.3), (-18.0, -6.7), (-22.8, -6.7)])
    prism(p, "Detail", -6.7, 6.7, [(-23.4, -7.5), (-23.0, -7.5), (-22.6, -6.6), (-23.0, -6.6)])
    for s in (-1, 1):
        # end plates, with an arm that holds the auger's bearing
        prism(p, "Gold", s * 6.3, s * 7.0, [(-20.8, -7.4), (-17.0, -7.4), (-17.0, -5.0), (-18.6, -2.8), (-20.8, -2.8)])
        prism(p, "Gold", s * 6.45, s * 6.95, [(-22.4, -5.6), (-20.6, -6.6), (-20.6, -3.2), (-22.4, -3.9)])
        cyl(p, "Red", (s * 6.4, y, z), (s * 7.0, y, z), 1.0, 16, 0.1)
        for i in range(6):
            a = TAU * i / 6
            fine.bolt(side(s, 7.0, y + math.sin(a) * 0.7, z + math.cos(a) * 0.7), 0, 0, 0, 0.16, "Detail")
        for u in (-20.0, -17.8):
            fine.bolt(side(s, 7.0, u, -6.7), 0, 0, 0, 0.24, "Detail")
    stripes(fine, face((0, -20.15, -3.6), (-1, 0, 0), (0, 0, 1), (0, -1, 0)), 11.0, 0.8, 12, "Gold")
    # the burners: a gas pipe with nozzles, and a blue flame under each
    for yy in (-18.6, -21.9):
        cyl(p, "Red", (-6.2, yy, -7.55), (6.2, yy, -7.55), 0.3, 8)
    for i in range(7):
        x = -5.4 + i * 1.8
        for yy in (-18.6, -21.9):
            spun(p, "Hardware", (x, yy, -7.5), (x, yy, -8.0), [(0, 0.3), (1, 0.45)], 8)
            spun(p, "Glow", (x, yy, -8.0), (x, yy, -9.75), [(0, 0.42), (0.3, 0.58), (1, 0.04)], 10)
    b.spots["burners"] = [6.2, -20.2, -8.6]
    # the paint drum with its bands, filler, hose and spray head
    cyl(p, "Gold", (-4.6, -18.6, -0.6), (4.6, -18.6, -0.6), 1.9, 28, 0.45)
    for x in (-3.2, 3.2):
        rim_ = [(0, 1.9), (0.3, 2.1), (0.7, 2.1), (1, 1.9)]
        spun(p, "Secondary", (x - 0.35, -18.6, -0.6), (x + 0.35, -18.6, -0.6), rim_, 28)
        prism(p, "Hardware", x - 0.3, x + 0.3, [(-19.4, -3.0), (-17.8, -3.0), (-18.0, -2.0), (-19.2, -2.0)])
    cyl(p, "Red", (1.4, -18.6, 1.2), (1.4, -18.6, 1.9), 0.55, 10)
    for s in (-1, 1):
        cyl(p, "Secondary", (s * 4.55, -18.6, -0.6), (s * 5.0, -18.6, -0.6), 1.2, 18)
        rim(p, "Glow", s * 4.95, s * 5.15, 0.45, 0.95, -18.6, -0.6, 18, 0.05)
        braid(fine, [(s * 5.1, -18.6, -0.6), (s * 5.9, -20.4, -0.4), (s * 4.2, -23.3, -2.4), (s * 3.0, -23.3, -5.6)], 0.26, "Red")
        pipe(p, "Red", [(s * 4.6, -18.8, -0.8), (s * 4.2, -23.3, -2.4), (s * 3.0, -23.3, -5.6)], 0.22, 6, 3)
        spun(p, "Detail", (s * 3.0, -23.3, -5.5), (s * 3.0, -23.45, -6.6), [(0, 0.3), (0.5, 0.35), (1, 0.6)], 10)
    b.spots["paint"] = [3.0, -23.4, -6.9]
    # walkway on top of the trough
    prism(p, "Hardware", -6.2, 6.2, [(-18.0, -2.5), (-16.2, -2.5), (-16.2, -2.0), (-18.0, -2.0)])


def auger(q):
    """The auger: a shaft with a spiral blade, one hand on each side, so that the mix is carried out to the ends."""
    cyl(q, "Detail", (-6.4, 0, 0), (6.4, 0, 0), 0.45, 10)
    for s in (-1, 1):
        n, turns = 40, 2.5
        rings = []
        for i in range(n + 1):
            t = i / n
            a = TAU * turns * t * s
            x = s * (0.5 + 5.4 * t)
            c, sn = math.cos(a), math.sin(a)
            rings.append([(x + dx, sn * r, c * r) for dx, r in ((-0.16, 0.35), (-0.12, 1.6), (0.12, 1.6), (0.16, 0.35))])
        q.loft("Gold", FLAT, rings)
        for x in (1.6, 4.0):
            cyl(q, "Red", (s * x - 0.2, 0, 0), (s * x + 0.2, 0, 0), 0.62, 10, 0.05)


def build():
    b = Remake("StreetTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    fine = b.node("fine", soft=0.02, ornament=True)
    chassis(p, fine)
    bogies(p)
    hopper(p, fine, b)
    deck(p, fine, b)
    screed(p, fine, b)
    auger(b.node("auger", (0, *AUGER), soft=0))
    belt(b, LINKS, link, plain_link)
    wheels = [("roller0", (0, -Y0, ZC), R), ("roller1", (0, Y0, ZC), R)]
    for i, (name, at, r) in enumerate(wheels):
        wheel(b.node(name, at, soft=0, ornament=True), r, 4.1, 6)
        plain_wheel(b.node(f"keep{name}", at, soft=0), r, 4.05, 6)
    chips(fine, 60, 3, "Primary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, r in wheels]
    b.spots["auger"] = [0, *AUGER]
    b.shine = dict(
        Primary=(0.4, 0.3),
        Secondary=(0.5, 0.4),
        Gold=(0.3, 0.32),
        Red=(0.3, 0.35),
        Hardware=(0.4, 0.55),
        Detail=(0.85, 0.3),
        Ivory=(0, 0.3),
    )
    return b
