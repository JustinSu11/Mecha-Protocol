"""Warlord track, "Warpath". A war beast that runs: a bronze boar head (like a Celtic carnyx war horn) leads it, every link is a
claw, a heart of green fire beats in a rib cage in the open middle, and black feather standards stream behind. Beastmaster set.
y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#1f6b42",
    Secondary="#b9702a",
    Gold="#ecb53c",
    Hardware="#1f1d1c",
    Detail="#a9a498",
    Red="#a8241c",
    Ivory="#eee2c2",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Secondary", "Ivory", "Red"))],
    "Secondary.Jaw": [("jaw", None)],
    "Accent": [("main", ("Gold",))],
    "Hardware": [("main", ("Hardware", "Detail"))],
    "Glow": [("main", ("Glow",))],
    "Glow.Heart": [("heart", None)],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None)],
    "Detail.Roller1": [("roller1", None)],
    "Detail.Roller2": [("roller2", None)],
    "Detail.Roller3": [("roller3", None)],
}
GLOW = "#8ee63c"
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.6, 39, 6.207, 15.6, -2.59
ROAD_R, ROAD_Y = 2.4, 6.7
ROAD_Z = ZC - R + 0.6 + ROAD_R
HEART = (0.0, 0.0, 0.05)
# the head is drawn small and then made bigger from the neck on
NECK = Vector((0, 11.4, 5.2))
GROW = Matrix.Translation((0, 9.6, 5.2)) @ Matrix.Diagonal((1.2, 1.2, 1.12, 1)) @ Matrix.Translation(-NECK)
# the hinge of the lower jaw, before and after that
JAW = Vector((0.0, 14.6, 5.9))
HINGE = tuple(GROW @ JAW)


def side(p, ch, x, out, pts, depth, chamfer=0.12):
    """A plate in the y, z plane whose back is at x and which grows towards `out` (1 or -1)."""
    flipped = [(y * out, z) for y, z in pts]
    if out < 0:
        flipped.reverse()
    p.slab(ch, frame((x, 0, 0), (0, out, 0), (0, 0, 1)), flipped, depth, chamfer)


def xs(p, ch, x0, x1, y, z, prof, sides=28):
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.15):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    xs(p, ch, x0, x1, y, z, prof, sides)


def cyl(p, ch, x0, x1, y, z, r, sides=20, c=0.12):
    t = min(0.45, c / abs(x1 - x0))
    xs(p, ch, x0, x1, y, z, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def hexes(p, x, out, y, z, r, n, size, turn=0.0, ch="Detail"):
    for i in range(n):
        a = TAU * i / n + turn
        c = (y + math.sin(a) * r, z + math.cos(a) * r)
        xs(p, ch, x, x + out * size * 1.2, c[0], c[1], [(0, size), (0.7, size), (1, size * 0.7)], 6)


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def link(q):
    """An iron link with two hooked talons that claw the ground and a low spine between them."""
    h = PITCH / 2
    prism(
        q, "Hardware", -5.0, 5.0, [(-h + 0.3, -0.05), (h - 0.3, -0.05), (h - 0.06, 0.2), (h - 0.3, 0.5), (-h + 0.3, 0.5), (-h + 0.06, 0.2)]
    )
    for x in (-3.7, 3.7):  # the talon: broad at the root, its point swept forward
        rings = [
            [(x + dx * w, y + yy, z) for dx, yy in ((-1, -0.55 * k), (1, -0.55 * k), (1, 0.45 * k), (-1, 0.45 * k))]
            for z, y, w, k in ((0.45, -0.15, 0.95, 1.3), (0.85, 0.0, 0.7, 0.9), (1.2, 0.5, 0.14, 0.28))
        ]
        q.loft("Hardware", FLAT, rings[:2])
        q.loft("Ivory", FLAT, rings[1:])
    prism(q, "Gold", -2.2, 2.2, [(-0.45, 0.45), (0.45, 0.45), (0.15, 0.82), (-0.15, 0.82)])
    for x in (-2.2, 2.2):  # the chain rails
        rail = [(-h + 0.25, -0.55), (h - 0.25, -0.55), (h - 0.05, -0.3), (h - 0.05, 0.0), (-h + 0.05, 0.0), (-h + 0.05, -0.3)]
        prism(q, "Hardware", x - 0.35, x + 0.35, rail)
    cyl(q, "Hardware", -5.15, 5.15, h, -0.16, 0.27, 8, 0.07)
    for x in (-5.0, 5.0):
        spun(q, "Hardware", (x * 0.96, -0.15, 0.2), (x * 1.04, -0.15, 0.2), [(0, 0.42), (0.6, 0.4), (1, 0.18)], 6)


def beast_wheel(q, teeth):
    """A war chariot wheel: a bronze felloe studded with gold, five curved fang spokes and a boss with a horned cap."""
    rim(q, "Secondary", -3.4, 3.4, 4.45, 5.3, sides=40)
    for s in (-1, 1):
        rim(q, "Hardware", s * 3.1, s * 3.75, 4.85, 5.6, sides=40, c=0.12)
        rim(q, "Gold", s * 3.2, s * 3.6, 4.15, 4.65, sides=40, c=0.1)
        hexes(q, s * 3.72, s, 0, 0, 5.2, 15, 0.27, 0.1, "Gold")
        for i in range(5):
            a = TAU * i / 5
            rings = []
            for k in range(7):
                t = k / 6
                r, an = 1.3 + 3.1 * t, a + 0.85 * t * t
                w = 0.95 * (1 - t) + 0.28
                d, n = Vector((0, math.sin(an), math.cos(an))), Vector((0, math.cos(an), -math.sin(an)))
                rings.append(
                    [tuple(d * r + n * u + Vector((s * x, 0, 0))) for u, x in ((-w, 2.3), (w, 2.3), (w * 0.5, 3.25), (-w * 0.5, 3.25))]
                )
            q.loft("Primary", FLAT, rings)
            d = Vector((0, math.sin(a + 0.2), math.cos(a + 0.2)))
            pipe(
                q,
                "Ivory",
                [Vector((s * 3.3, 0, 0)) + d * 1.7, Vector((s * 3.4, 0, 0)) + Vector((0, math.sin(a + 0.55), math.cos(a + 0.55))) * 3.2],
                lambda t: 0.22 * (1 - t) + 0.05,
                6,
                1,
            )
        xs(q, "Secondary", s * 2.2, s * 4.0, 0, 0, [(0, 1.95), (0.6, 1.9), (0.8, 1.55), (1, 1.45)], 24)
        xs(q, "Hardware", s * 3.9, s * 4.45, 0, 0, [(0, 1.3), (0.6, 1.2), (1, 0.9)], 24)
        hexes(q, s * 3.95, s, 0, 0, 1.6, 8, 0.2, ch="Gold")
        xs(q, "Gold", s * 4.4, s * 5.35, 0, 0, [(0, 0.75), (0.35, 0.65), (0.7, 0.3), (1, 0.06)], 14)
        if teeth:
            for i in range(round(TAU * R / PITCH)):
                a = TAU * i / round(TAU * R / PITCH)
                d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
                pts = [d * 5.45 - t * 0.5, d * (R - 0.08) - t * 0.14, d * (R - 0.08) + t * 0.14, d * 5.45 + t * 0.5]
                q.loft("Detail", FLAT, [[tuple(v + Vector((s * x, 0, 0))) for v in pts] for x in (3.2, 3.65)])
    cyl(q, "Hardware", -2.4, 2.4, 0, 0, 1.5)


def road(q):
    for s in (-1, 1):
        cyl(q, "Hardware", s * 1.7, s * 3.0, 0, 0, ROAD_R, 28, 0.22)
        rim(q, "Secondary", s * 2.9, s * 3.4, 1.35, 1.95, sides=28, c=0.1)
        xs(q, "Gold", s * 2.9, s * 4.1, 0, 0, [(0, 1.0), (0.45, 0.9), (0.7, 0.45), (1, 0.15)], 12)
        for i in range(4):
            a = TAU * i / 4 + 0.4
            d, t = Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))
            pts = [d * 0.8 - t * 0.28, d * 2.2 + t * 0.35, d * 0.8 + t * 0.28]
            q.loft("Ivory", FLAT, [[tuple(v + Vector((s * x, 0, 0))) for v in pts] for x in (3.15, 3.45)])
    cyl(q, "Detail", -1.8, 1.8, 0, 0, 1.1)


def chassis(p):
    """The two bronze beams from hub to hub, bowed under the heart, with their claw clamps."""
    for s in (-1, 1):
        beam = [
            (-Y0, ZC + 0.9),
            (-10.0, -1.8),
            (-6.5, -3.5),
            (6.5, -3.5),
            (10.0, -1.8),
            (Y0, ZC + 0.9),
            (Y0, ZC - 0.9),
            (10.2, -4.3),
            (6.6, -5.0),
            (-6.6, -5.0),
            (-10.2, -4.3),
            (-Y0, ZC - 0.9),
        ]
        prism(p, "Secondary", s * 4.35, s * 5.2, beam)
        way = [
            (s * 5.25, y, z)
            for y, z in ((-Y0 + 1.6, ZC), (-10.0, -2.9), (-6.3, -4.2), (0, -4.3), (6.3, -4.2), (10.0, -2.9), (Y0 - 1.6, ZC))
        ]
        pipe(p, "Gold", way, 0.3, 8, 4)
        for _, y, z in way[1:-1]:
            hexes(p, s * 5.45, s, y, z, 0.01, 1, 0.4)
        for y in (-ROAD_Y, ROAD_Y):
            cyl(p, "Primary", s * 4.0, s * 5.6, y, ROAD_Z + 0.2, 0.95, 16)
            hexes(p, s * 5.55, s, y, ROAD_Z + 0.2, 0.55, 5, 0.17, ch="Gold")
        for y in (-Y0, Y0):
            cyl(p, "Detail", s * 3.6, s * 5.2, y, ZC, 0.55, 10)
        # curved tusk braces from the beam up to the armor
        for y, lean in ((-9.4, -0.8), (9.4, 0.8)):
            pipe(
                p,
                "Ivory",
                [(s * 5.0, y, -2.6), (s * 6.3, y + lean * 0.3, -0.6), (s * 6.45, y + lean, 2.0), (s * 5.9, y + lean * 1.4, 4.6)],
                lambda t: 0.62 - 0.25 * t,
                10,
                4,
            )
            for z, x, yy in ((-2.2, 5.3, 0.05), (3.8, 6.15, 1.25)):
                spun(p, "Gold", (s * x, y + lean * yy, z - 0.3), (s * x, y + lean * yy, z + 0.3), [(0, 0.68), (0.5, 0.8), (1, 0.6)], 12)
    for y in (-10.0, 10.0):
        cyl(p, "Hardware", -4.4, 4.4, y, -2.6, 0.7, 14)


def ribcage(p, b):
    """The cage around the heart: six pairs of bone ribs from a spine, a keel below, and vein pipes into both ends."""
    for i, y in enumerate((-3.5, -2.1, -0.7, 0.7, 2.1, 3.5)):
        k = 1 - (y / 6.2) ** 2
        for s in (-1, 1):
            rib = [
                (s * 0.3, y, 2.9),
                (s * 2.9 * k, y, 2.45),
                (s * 3.75 * k, y * 1.04, 0.3),
                (s * 3.0 * k, y * 1.08, -2.1),
                (s * 0.5, y * 1.1, -3.05),
            ]
            pipe(p, "Ivory", rib, lambda t: 0.3 - 0.11 * t, 8, 4)
    for z, r in ((2.95, 0.5), (-3.1, 0.55)):
        pipe(p, "Secondary", [(0, -4.6, z * 0.75), (0, -2.0, z), (0, 2.0, z), (0, 4.6, z * 0.75)], r, 10, 4)
    for s in (-1, 1):  # the collars where the ends are held, and the veins to the wheels
        spun(p, "Secondary", (0, s * 3.9, 0.05), (0, s * 5.0, 0.05), [(0, 1.9), (0.3, 2.35), (0.7, 2.2), (1, 1.5)], 20)
        spun(p, "Gold", (0, s * 4.9, 0.05), (0, s * 5.4, 0.05), [(0, 1.65), (1, 1.35)], 20)
        for x, z in ((-2.8, 1.0), (2.8, -0.8)):
            pipe(p, "Red", [(x * 0.4, s * 5.0, z), (x, s * 6.6, z * 1.2), (x * 1.3, s * 8.2, -0.6), (x * 1.5, s * 10.0, -2.5)], 0.38, 8, 4)
        for x in (-1, 1):
            pipe(
                p,
                "Hardware",
                [(x * 1.0, s * 5.0, 0.6), (x * 1.4, s * 7.4, 1.8), (x * 1.2, s * 9.0, -0.2), (x * 1.0, s * 10.0, -2.4)],
                0.45,
                8,
                4,
            )
    # the burning heart itself: two lobes and a root, which breathe in the game
    q = b.node("heart", HEART, soft=0)
    spun(
        q,
        "Glow",
        (0, -3.1, -0.15),
        (0, 3.2, 0.2),
        [(0, 0.35), (0.12, 1.55), (0.33, 2.35), (0.52, 1.9), (0.7, 2.2), (0.88, 1.35), (1, 0.3)],
        24,
    )
    for a in range(5):
        t = TAU * a / 5 + 0.4
        way = [
            (math.cos(t + u) * r, y, math.sin(t + u) * r)
            for u, r, y in ((0, 1.0, -2.7), (0.3, 2.45, -1.2), (0.7, 2.05, 0.3), (1.1, 2.3, 1.4), (1.4, 0.9, 2.8))
        ]
        pipe(q, "Hardware", way, 0.16, 6, 4)


def armor(p):
    """The lamellar armor over the belt: a deck, a row of green scales with gold rims along each flank, and scale plates on top."""
    deck = [(-17.0, 4.95), (11.0, 4.95), (14.0, 5.0), (13.6, 5.7), (-16.6, 5.7)]
    prism(p, "Hardware", -5.6, 5.6, deck)
    for s in (-1, 1):
        for i in range(10):  # hanging scales, pointed down, each over the last
            y = -15.6 + i * 3.05
            f = frame((s * (5.55 + 0.04 * (i % 2)), y, 6.0), (0, -s, 0), (0, 0, -1))
            scale(p, "Primary", f, 2.95, 3.5 if i % 3 != 1 else 2.9, 0.42, "Gold")
            hexes(p, s * 5.95, s, y, 5.35, 0.01, 1, 0.26, ch="Gold")
        pipe(p, "Secondary", [(s * 5.85, -17.2, 5.9), (s * 5.85, 12.8, 5.9)], 0.42, 10, 1)
        for i in range(6):  # scales on the deck, tips to the back
            y = 9.4 - i * 4.4
            f = frame((s * 3.9, y + 2.0, 5.75 + 0.06 * (i % 2)), (s, 0, 0), (0, -1, 0))
            if (f.to_3x3() @ Vector(Z)).z < 0:
                f = frame((s * 3.9, y + 2.0, 5.75 + 0.06 * (i % 2)), (-s, 0, 0), (0, -1, 0))
            scale(p, "Primary" if i % 2 else "Secondary", f, 3.0, 4.6, 0.4, "Gold")
    # the mounting plate on a yoke of two bronze horns at each side
    p.loft("Secondary", FLAT, [poly_at(z, box(-4.2 + d, -7.0 + d, 4.2 - d, 3.0 - d, 1.2)) for z, d in ((5.7, 0), (6.5, 0), (6.9, 0.5))])
    spun(p, "Hardware", (0, -2.0, 6.8), (0, -2.0, 9.0), [(0, 3.0), (0.25, 2.3), (0.75, 2.3), (1, 3.1)], 12)
    p.loft(
        "Hardware",
        FLAT,
        [poly_at(z, box(-5.6 + d, -8.0 + d, 5.6 - d, 4.0 - d, 1.8)) for z, d in ((8.85, 0.25), (9.15, 0), (9.75, 0), (10.0, 0.25))],
    )
    for s in (-1, 1):
        for y, lean in ((-6.0, -2.6), (2.0, 2.6)):
            pipe(
                p,
                "Gold",
                [(s * 3.6, y + lean, 5.9), (s * 5.2, y + lean * 0.6, 7.0), (s * 5.4, y + lean * 0.1, 8.3), (s * 4.6, y - lean * 0.2, 9.2)],
                lambda t: 0.75 - 0.3 * t,
                10,
                4,
            )
        spun(p, "Secondary", (s * 2.2, -2.0, 7.9), (s * 3.3, -2.0, 7.9), [(0, 1.25), (0.5, 1.4), (1, 1.1)], 14)
        spun(p, "Glow", (s * 3.2, -2.0, 7.9), (s * 3.5, -2.0, 7.9), [(0, 0.85), (1, 0.45)], 6)


def head(p, b):
    with p.placed(GROW):
        skull(p)
    j = b.node("jaw", HINGE, soft=0)
    with j.placed(Matrix.Diagonal((1.2, 1.2, 1.12, 1))):
        jaw(j)


def skull(p):
    """The bone boar at the front: skull, snout, tusks, ears, a mane of blades and burning eyes."""

    def ring_at(y, w, lo, hi, c=0.35):
        return [(x, y, z) for x, z in box(-w, lo, w, hi, min(w, (hi - lo) / 2) * c * 1.6)]

    p.loft(
        "Ivory",
        FLAT,
        [
            ring_at(*v)
            for v in ((11.4, 2.3, 5.2, 7.9), (13.4, 3.0, 5.5, 8.9), (16.0, 2.7, 6.1, 9.0), (18.0, 1.65, 6.1, 8.0), (21.6, 1.3, 6.2, 7.5))
        ],
    )
    # the snout disc with its two nostrils
    spun(p, "Secondary", (0, 21.4, 6.85), (0, 22.6, 6.95), [(0, 1.3), (0.4, 1.65), (0.8, 1.6), (1, 1.3)], 16)
    for s in (-1, 1):
        rim_at = (s * 0.6, 22.55, 6.95)
        spun(p, "Gold", rim_at, (rim_at[0], 22.95, 6.95), [(0, 0.55), (0.6, 0.55), (1, 0.42)], 12)
        spun(p, "Glow", (rim_at[0], 22.9, 6.95), (rim_at[0], 23.02, 6.95), [(0, 0.3), (1, 0.25)], 10)
        # ridges down the nose and the armor on the cheek
        pipe(
            p,
            "Gold",
            [(s * 0.9, 21.4, 7.55), (s * 1.2, 18.0, 8.05), (s * 2.0, 16.4, 8.95), (s * 2.3, 13.6, 8.95), (s * 1.6, 11.6, 8.0)],
            0.24,
            8,
            4,
        )
        for i, (y, z, w) in enumerate(((14.4, 6.9, 2.3), (12.4, 6.7, 2.0))):
            x = 2.9 - 0.12 * i
            f = frame((s * x, y + 1.0, z), (0, 0, -s), (0, -1, 0))
            if (f.to_3x3() @ Vector(Z)).x * s < 0:
                f = frame((s * x, y + 1.0, z), (0, 0, s), (0, -1, 0))
            scale(p, "Primary", f, w, 3.0, 0.4, "Gold")
        # the eye under a heavy brow
        spun(p, "Hardware", (s * 2.0, 16.4, 7.85), (s * 2.85, 16.55, 7.9), [(0, 1.0), (0.7, 0.95), (1, 0.75)], 14)
        spun(p, "Glow", (s * 2.8, 16.55, 7.9), (s * 3.05, 16.6, 7.9), [(0, 0.6), (0.6, 0.45), (1, 0.15)], 12)
        pipe(p, "Primary", [(s * 2.5, 18.0, 7.9), (s * 3.05, 16.8, 8.75), (s * 3.0, 15.2, 9.0)], lambda t: 0.3 + 0.2 * t, 8, 4)
        # tusks: out of the lip, forward, up and back
        tusk = [(s * 1.4, 18.4, 6.0), (s * 3.2, 20.6, 5.2), (s * 4.6, 22.6, 6.3), (s * 4.9, 22.9, 8.2), (s * 4.3, 21.8, 9.7)]
        pipe(p, "Ivory", tusk, lambda t: 0.85 * (1 - t) ** 0.8 + 0.05, 10, 5)
        spun(p, "Gold", (s * 1.6, 18.7, 5.9), (s * 2.3, 19.55, 5.55), [(0, 1.0), (0.5, 1.12), (1, 0.9)], 12)
        # small second tusk
        pipe(p, "Ivory", [(s * 1.2, 20.6, 6.4), (s * 2.1, 21.8, 6.3), (s * 2.5, 22.3, 7.5)], lambda t: 0.4 * (1 - t) + 0.04, 8, 4)
        # ears like blades, swept back
        pipe(p, "Ivory", [(s * 2.2, 13.8, 8.5), (s * 3.3, 12.6, 9.2), (s * 4.0, 10.4, 9.55)], lambda t: 0.75 * (1 - t) + 0.05, 6, 4)
        pipe(p, "Red", [(s * 2.5, 13.7, 8.8), (s * 3.4, 12.6, 9.4), (s * 3.9, 11.0, 9.65)], lambda t: 0.3 * (1 - t) + 0.02, 6, 4)
    for i in range(6):  # the mane
        y = 16.8 - i * 1.15
        prism(p, "Red" if i % 2 else "Gold", -0.22, 0.22, [(y, 8.7), (y - 1.0, 8.7), (y - 2.1, 9.9 - 0.04 * i), (y - 0.5, 9.45)])
    # the neck: bronze bands where the head joins the deck
    for y, w in ((11.6, 2.75), (10.4, 2.5)):
        p.loft("Gold" if y > 11 else "Primary", FLAT, [ring_at(yy, w, 5.0, 8.1 if y > 11 else 7.4) for yy in (y - 0.45, y + 0.45)])
    # the upper teeth
    for s in (-1, 1):
        for i in range(5):
            y = 17.4 + i * 0.9
            spun(p, "Ivory", (s * (1.35 - i * 0.07), y, 6.25), (s * (1.4 - i * 0.07), y + 0.1, 5.55), [(0, 0.26), (1, 0.03)], 8)
    # the glow deep in the throat
    spun(p, "Glow", (0, 14.6, 5.85), (0, 17.6, 5.75), [(0, 0.9), (1, 0.45)], 12)


def jaw(j):
    """The lower jaw, which breathes. Built around its hinge."""

    def jaw_ring(y, w, lo, hi):
        return [(x, y - JAW.y, z - JAW.z) for x, z in box(-w, lo, w, hi, (hi - lo) * 0.3)]

    j.loft("Ivory", FLAT, [jaw_ring(*v) for v in ((14.4, 2.1, 4.95, 5.85), (17.0, 1.7, 4.7, 5.4), (21.2, 1.0, 4.9, 5.45))])
    for s in (-1, 1):
        pipe(j, "Gold", [(s * 2.15, 0.0, -0.3), (s * 1.8, 2.4, -0.65), (s * 1.05, 6.6, -0.45), (0, 7.1, -0.45)], 0.22, 8, 3)
        cyl(j, "Hardware", s * 1.9, s * 2.75, 0, 0, 0.62, 12)
        hexes(j, s * 2.72, s, 0, 0, 0.01, 1, 0.35, ch="Gold")
        for i in range(4):
            y = 3.3 + i * 0.95
            spun(j, "Ivory", (s * (1.3 - i * 0.1), y, -0.55), (s * (1.33 - i * 0.1), y + 0.05, 0.2), [(0, 0.24), (1, 0.03)], 8)


def standards(p, b):
    """Two feather standards at the back: a gold staff on each side with a fan of long black feathers that stream behind."""
    for s in (-1, 1):
        root = Vector((s * 4.4, -15.2, 5.8))
        pipe(p, "Gold", [(s * 4.4, -14.8, 5.0), tuple(root + Vector((s * 0.2, -0.5, 1.6)))], 0.45, 10, 1)
        spun(p, "Secondary", (s * 4.4, -15.0, 5.5), (s * 4.55, -15.4, 6.9), [(0, 1.0), (0.4, 1.15), (1, 0.7)], 14)
        hub = root + Vector((s * 0.2, -0.6, 1.5))
        for i, (up, lean, length) in enumerate(((2.4, 0.9, 6.0), (1.35, 0.55, 8.0), (0.15, 0.35, 8.6), (-1.1, 0.5, 7.4), (-2.2, 0.8, 5.6))):
            tip = Vector((hub.x + s * lean, max(-23.5, hub.y - length), hub.z + up))
            mid = hub.lerp(tip, 0.5) + Vector((s * 0.15, 0, 0.55))
            pts = [hub, hub.lerp(mid, 0.6), mid, mid.lerp(tip, 0.6), tip]
            p.bent("Hardware" if i % 2 == 0 else "Primary", pts, [0.45, 1.25, 1.45, 1.05, 0.12], 0.2, (0, 0, 1))
            pipe(p, "Ivory", [v + Vector((s * 0.14, 0, 0)) for v in pts], lambda t: 0.13 * (1 - t) + 0.03, 6, 3)
        spun(p, "Gold", hub + Vector((-s * 0.5, 0, 0)), hub + Vector((s * 0.8, 0, 0)), [(0, 0.8), (0.6, 0.9), (1, 0.6)], 12)
        spun(p, "Glow", hub + Vector((s * 0.75, 0, 0)), hub + Vector((s * 0.95, 0, 0)), [(0, 0.45), (1, 0.2)], 6)
    b.spots["plumes"] = [[s * 5.0, -19.5, 8.0] for s in (-1, 1)]
    # the tail plate between them, with a war drum of fuel
    cyl(p, "Red", -3.3, 3.3, -13.6, 7.0, 1.35, 24, 0.3)
    for x in (-2.4, 0, 2.4):
        rim(p, "Gold", x - 0.22, x + 0.22, 1.25, 1.5, -13.6, 7.0, 24, 0.05)


def build():
    b = Remake("WarlordTrack", (14, 48, 20), PAINTS, MESHES)
    p = b.main
    chassis(p)
    ribcage(p, b)
    armor(p)
    head(p, b)
    standards(p, b)
    belt(b, LINKS, link)
    wheels = [
        ("roller0", lambda q: beast_wheel(q, True), (0, -Y0, ZC), R),
        ("roller1", lambda q: beast_wheel(q, False), (0, Y0, ZC), R),
        ("roller2", road, (0, -ROAD_Y, ROAD_Z), ROAD_R),
        ("roller3", road, (0, ROAD_Y, ROAD_Z), ROAD_R),
    ]
    for name, make, at, _ in wheels:
        make(b.node(name, at, soft=0))
    chips(p, 80, 3, "Primary", 1.1)
    chips(p, 60, 4, "Secondary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [[name, r] for name, _, _, r in wheels]
    b.spots["heart"] = list(HEART)
    b.spots["mouth"] = list(GROW @ Vector((0, 21.8, 5.8)))
    b.spots["eyes"] = [list(GROW @ Vector((s * 3.1, 16.6, 7.9))) for s in (-1, 1)]
    b.shine = dict(
        Primary=(0.4, 0.34),
        Secondary=(0.8, 0.34),
        Gold=(0.9, 0.28),
        Hardware=(0.65, 0.4),
        Detail=(0.85, 0.3),
        Red=(0.3, 0.4),
        Ivory=(0.05, 0.45),
    )
    return b
