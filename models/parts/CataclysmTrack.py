"""Cataclysm track, "Earthgrinder". A tunnel boring machine that broke apart and still grinds: its two cutterheads are the end wheels,
with disc cutters, spokes and muck scoops. Between them only the gripper shoes on their rams and the broken rock are left, over a
split core of ocher light, and loose stones hop above it. y is forward, z is up."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#e0921c",
    Red="#a8331f",
    Rock="#565064",
    Hardware="#2a2529",
    Detail="#cfcac2",
    Gold="#f2c53d",
    Copper="#ffb23c",
)
MESHES = {
    "Primary": [("main", ("Primary",))],
    "Secondary": [("main", ("Rock",))],
    "Accent": [("main", ("Red", "Gold"))],
    "Hardware": [("main", ("Hardware", "Detail", "Copper"))],
    "Glow": [("main", ("Glow",))],
    "Secondary.LawA": [("stones", None)],
    "Hardware.Belt": [("link*", None)],
    "Detail.Roller0": [("roller0", None), ("keeproller0", None)],
    "Detail.Roller1": [("roller1", None), ("keeproller1", None)],
}
GLOW = "#c89a40"
PLAIN = 9000

PITCH, LINKS, R, Y0, ZC = 2.57, 42, 6.5, 16.5, -2.7
DEEP = 5.7  # the face of a cutterhead, out to each side


def lights(at):
    # white-gold in the middle of the split, deep orange where it runs out
    heart = 1 - math.hypot(at.y / 11, (at.z + 2.5) / 6)
    return [(0.3, 0.04, 0.01), (0.85, 0.22, 0.01), (1, 0.55, 0.05), (1, 0.8, 0.3)], heart * 0.55 + 0.9 * flicker(at, 0.75) - 0.25


SHADES = {"Glow": lit(GLOW, lights)}


def prism(p, ch, x0, x1, pts):
    p.loft(ch, FLAT, [[(x, y, z) for y, z in pts] for x in (x0, x1)])


def cyl(p, ch, a, b, r, sides=16, c=0.14):
    L = (Vector(b) - Vector(a)).length
    t = min(0.4, c / L)
    spun(p, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)


def rim(p, ch, x0, x1, r0, r1, y=0, z=0, sides=36, c=0.14):
    L = abs(x1 - x0)
    prof = [(0, r1 - c), (c / L, r1), (1 - c / L, r1), (1, r1 - c), (1, r0 + c), (1 - c / L, r0), (c / L, r0), (0, r0 + c)]
    spun(p, ch, (x0, y, z), (x1, y, z), prof, sides)


def rock(p, at, size, seed, cracks=0):
    """A broken stone: a ball cut down by flat breaks. `cracks` puts that many ocher splinters into its sides."""
    d = random.Random(seed)
    at = Vector(at)
    half = Vector(size) / 2

    def make(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * half.x, v.co.y * half.y, v.co.z * half.z)) * d.uniform(0.95, 1.3) + at

    planes = []
    for _ in range(4):
        n = Vector((d.uniform(-1, 1), d.uniform(-1, 1), d.uniform(-1, 1))).normalized()
        planes.append((at + Vector((n.x * half.x, n.y * half.y, n.z * half.z)) * 0.85, n))
    shard(p, "Rock", make, planes)
    for i in range(cracks):
        s = 1 if at.x >= 0 else -1
        y, z = at.y + d.uniform(-0.6, 0.6) * half.y, at.z + d.uniform(-0.6, 0.6) * half.z
        x = at.x + s * half.x * 0.92
        a = d.uniform(0, TAU)
        u, v = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        L = min(half.y, half.z) * d.uniform(0.45, 0.7)
        mid = Vector((x, y, z))
        pts = [mid - u * L, mid + v * L * 0.16, mid + u * L * 0.3 + v * L * 0.24, mid + u * L, mid - v * L * 0.1]
        p.loft("Copper", FLAT, [[tuple(q + Vector((s * w, 0, 0))) for q in pts] for w in (-0.3, 0.22)])


def link(q):
    """A cast rock shoe: two thick grouser bars with bright edges, and an ocher pin at each end."""
    h = PITCH / 2
    prism(q, "Hardware", -4.5, 4.5, [(-h + 0.03, -0.35), (h - 0.03, -0.35), (h - 0.03, 0.3), (-h + 0.03, 0.3)])
    for y in (-0.55, 0.55):
        prism(q, "Hardware", -4.3, 4.3, [(y - 0.45, 0.25), (y + 0.45, 0.25), (y + 0.2, 0.85), (y - 0.2, 0.85)])
        for s in (-1, 1):
            prism(q, "Detail", s * 1.4, s * 4.0, [(y - 0.2, 0.83), (y + 0.2, 0.83), (y + 0.12, 0.95), (y - 0.12, 0.95)])
    for s in (-1, 1):
        prism(q, "Detail", s * 4.5, s * 5.0, [(-h + 0.1, -0.4), (h - 0.1, -0.4), (h - 0.3, 0.5), (-h + 0.3, 0.5)])
        cyl(q, "Gold", (s * 4.9, h, 0), (s * 5.35, h, 0), 0.34, 8, 0.08)


def plain_link(q):
    h = PITCH / 2
    slab(q, "Hardware", 4.5, [(-h + 0.03, -0.35), (h - 0.03, -0.35), (h - 0.03, 0.35), (-h + 0.03, 0.35)])
    slab(q, "Hardware", 4.3, [(-0.9, 0.3), (0.9, 0.3), (0.7, 0.9), (-0.7, 0.9)])
    for s in (-1, 1):
        slab(q, "Detail", 0.25, [(-h + 0.1, -0.4), (h - 0.1, -0.4), (h - 0.3, 0.5), (-h + 0.3, 0.5)], s * 4.75)


def radial(a):
    return Vector((0, math.sin(a), math.cos(a))), Vector((0, math.cos(a), -math.sin(a)))


def bar(p, ch, x0, x1, a, r0, r1, w0, w1):
    d, t = radial(a)
    pts = [d * r0 + t * w0, d * r1 + t * w1, d * r1 - t * w1, d * r0 - t * w0]
    p.loft(ch, FLAT, [[tuple(v + Vector((x, 0, 0))) for v in pts] for x in (x0, x1)])


def disc_cutter(q, s, r, a, size, sides=14):
    """A rolling steel cutter in its saddle, sticking out of the face."""
    d, t = radial(a)
    at = d * r + Vector((s * (DEEP + 0.1), 0, 0))
    for k in (-1, 1):
        cyl(q, "Hardware", at + t * k * 0.3 - Vector((s * 0.5, 0, 0)), at + t * k * 0.62 - Vector((s * 0.5, 0, 0)), size * 0.7, 8, 0.08)
    spun(
        q,
        "Detail",
        at - t * 0.28,
        at + t * 0.28,
        [(0, size * 0.55), (0.3, size * 0.75), (0.5, size), (0.7, size * 0.75), (1, size * 0.55)],
        sides,
    )


def cutterhead(q):
    """A cutterhead on each side: the outer ring with gauge cutters and scoops, six spokes with cutters and dark openings between
    them, and the hub with four center cutters."""
    r = R - 0.55
    rim(q, "Hardware", -DEEP + 0.9, DEEP - 0.9, r - 0.9, R, c=0.05)
    cyl(q, "Hardware", (-DEEP + 0.5, 0, 0), (DEEP - 0.5, 0, 0), 1.3, 12)
    for s in (-1, 1):
        rim(q, "Primary", s * (DEEP - 1.0), s * DEEP, r - 1.05, r)
        spun(q, "Hardware", (s * (DEEP - 1.7), 0, 0), (s * (DEEP - 1.4), 0, 0), [(0, r - 0.9), (1, r - 0.9)], 36)
        for i in range(6):
            a = TAU * i / 6
            bar(q, "Primary", s * (DEEP - 0.9), s * (DEEP - 0.05), a, 1.6, r - 0.9, 0.62, 0.95)
            bar(q, "Red", s * (DEEP - 0.1), s * (DEEP + 0.14), a, 1.9, r - 1.2, 0.3, 0.45)
            for rr, size in ((2.7, 0.72), (4.2, 0.72)):
                disc_cutter(q, s, rr, a, size)
            # a muck scoop at the rim, behind each opening
            b = a + TAU / 12
            bar(q, "Red", s * (DEEP - 0.6), s * (DEEP + 0.4), b, r - 1.6, r - 0.15, 0.55, 1.05)
            for k in (-0.6, 0, 0.6):
                d, t = radial(b)
                at = d * (r - 1.6) + t * k
                spun(q, "Detail", (s * (DEEP + 0.1), at.y, at.z), (s * (DEEP + 0.75), at.y, at.z), [(0, 0.25), (1, 0.05)], 6)
            disc_cutter(q, s, r - 0.45, a + TAU / 12 * 0.5, 0.55, 10)
            disc_cutter(q, s, r - 0.45, a - TAU / 12 * 0.5, 0.55, 10)
        cyl(q, "Red", (s * (DEEP - 0.6), 0, 0), (s * (DEEP + 0.25), 0, 0), 1.75, 6, 0.2)
        rim(q, "Gold", s * (DEEP + 0.2), s * (DEEP + 0.42), 1.05, 1.45, sides=24, c=0.06)
        for i in range(4):
            a = TAU * (i + 0.5) / 4
            d, t = radial(a)
            at = d * 0.6 + Vector((s * (DEEP + 0.35), 0, 0))
            spun(q, "Detail", at - d * 0.18, at + d * 0.18, [(0, 0.3), (0.5, 0.55), (1, 0.3)], 10)


def plain_head(q):
    r = R - 0.6
    rim(q, "Hardware", -DEEP + 0.9, DEEP - 0.9, r - 0.9, R, sides=20, c=0.05)
    for s in (-1, 1):
        rim(q, "Primary", s * (DEEP - 1.0), s * (DEEP - 0.05), r - 1.05, r - 0.05, sides=20)
        spun(q, "Hardware", (s * (DEEP - 1.6), 0, 0), (s * (DEEP - 1.4), 0, 0), [(0, r - 0.9), (1, r - 0.9)], 18)
        for i in range(6):
            a = TAU * i / 6
            bar(q, "Primary", s * (DEEP - 0.9), s * (DEEP - 0.1), a, 1.4, r - 0.9, 0.62, 0.95)
            for rr in (2.7, 4.2):
                bar(q, "Detail", s * (DEEP - 0.2), s * (DEEP + 0.45), a, rr - 0.6, rr + 0.6, 0.3, 0.3)
            bar(q, "Red", s * (DEEP - 0.6), s * (DEEP + 0.3), a + TAU / 12, r - 1.6, r - 0.15, 0.55, 1.05)
        cyl(q, "Red", (s * (DEEP - 0.6), 0, 0), (s * (DEEP + 0.2), 0, 0), 1.7, 6, 0.2)


def core(p, b):
    """The split heart between the heads: a jagged mass of light, with the broken frame and rock around it."""
    for s in (-1, 1):
        prism(
            p,
            "Glow",
            s * 0.5,
            s * 2.6,
            [(-10.2, -3.2), (-6.0, 0.6), (-1.5, -0.4), (3.0, 1.8), (10.2, -1.6), (7.0, -5.8), (2.0, -4.8), (-3.5, -6.8), (-7.5, -5.4)],
        )
    # the keel: broken stones along the bottom, and the top slab that hangs under the mount
    d = random.Random(3)
    for i, y in enumerate((-8.4, -4.6, -0.6, 3.6, 7.8)):
        for s in (-1, 1):
            rock(p, (s * 3.2, y + s * 0.5, -6.3 + d.uniform(-0.25, 0.25)), (3.6, 4.3, 2.4), 20 + i * 2 + s, cracks=1)
    for i, (y, z, h) in enumerate(((-8.0, 2.6, 3.4), (-3.6, 3.6, 3.0), (1.0, 3.1, 3.3), (5.4, 3.9, 2.8), (9.2, 2.3, 3.2))):
        for s in (-1, 1):
            rock(p, (s * 2.9, y + s * 0.7, z + 0.9 + 0.4 * s * (i % 2)), (4.2, 4.8, h + 0.6), 50 + i * 2 + s, cracks=i % 2)
    for s in (-1, 1):  # boulders in front of the light: it shows through the cracks between them
        for i, (y, z, w, h) in enumerate(
            (
                (-7.6, -3.0, 3.4, 3.6),
                (-5.4, 0.6, 3.6, 2.8),
                (-1.6, -5.3, 4.2, 2.2),
                (2.2, 1.0, 4.4, 2.8),
                (6.0, -3.4, 4.0, 3.8),
                (4.0, -5.6, 2.8, 2.0),
                (8.8, -0.4, 2.8, 3.0),
            )
        ):
            rock(p, (s * 3.6, y + s * 0.5, z), (1.9, w, h), 120 + i * 2 + s, cracks=0)
    for s in (-1, 1):  # splinters that lean into the light
        for i, (y, z) in enumerate(((-9.6, -1.0), (-2.0, -5.0), (0.8, 1.0), (9.8, -3.8))):
            rock(p, (s * 4.3, y, z), (1.4, 2.2, 2.6), 80 + i + s * 7)


def machine(p, fine, b):
    """What is left of the machine: the main shaft, the two gripper shoes on their rams, and the mount with its thrust rams."""
    cyl(p, "Hardware", (0, -Y0, ZC), (0, Y0, ZC), 0.9, 12)
    for y in (-Y0, Y0):
        for s in (-1, 1):
            # the arm that holds a cutterhead, inside the belt
            prism(p, "Hardware", s * 1.0, s * 2.6, [(y - 1.4, ZC - 1.2), (y + 1.4, ZC - 1.2), (y + 1.4, ZC + 1.2), (y - 1.4, ZC + 1.2)])
    for s in (-1, 1):
        # the gripper shoe: a curved pad with cleats, pushed out on a fat ram
        rings = []
        for x, inset in ((5.4, 0.0), (6.3, 0.0), (6.8, 0.6)):
            rings.append([(s * x, y, z) for y, z in box(-4.3 + inset, -5.0 + inset, 4.3 - inset, 0.2 - inset, 1.5)])
        p.loft("Primary", FLAT, rings)
        for y in (-2.7, -0.9, 0.9, 2.7):
            prism(p, "Hardware", s * 6.7, s * 7.0, [(y - 0.45, -3.9), (y + 0.15, -3.9), (y + 0.45, -0.9), (y - 0.15, -0.9)])
        for y in (-3.4, 3.4):
            for z in (-4.0, -0.8):
                p.bolt(face((s * 6.8, y, z), (0, s, 0), (0, 0, 1), (s, 0, 0)), 0, 0, 0, 0.34, "Detail")
        cyl(p, "Red", (s * 1.0, 0, -2.4), (s * 4.2, 0, -2.4), 1.7, 20, 0.3)
        cyl(p, "Detail", (s * 4.0, 0, -2.4), (s * 5.6, 0, -2.4), 1.0, 16)
        # thrust rams from the shoe to both heads: a red barrel, a bright rod and gold glands
        for y in (-1, 1):
            a, m, e = Vector((s * 5.6, y * 3.6, -2.4)), Vector((s * 5.45, y * 8.2, -2.55)), Vector((s * 3.0, y * 13.8, -2.7))
            cyl(p, "Red", a, m, 0.85, 14)
            cyl(p, "Gold", m - (m - a) * 0.12, m, 1.05, 14, 0.1)
            cyl(p, "Detail", m, e, 0.45, 10)
            cyl(p, "Hardware", (s * 2.0, y * 13.8, -2.7), (s * 3.7, y * 13.8, -2.7), 0.8, 10)
        braid(fine, [(s * 5.6, -3.0, -0.2), (s * 6.0, -6.0, 1.6), (s * 4.8, -9.5, 0.9), (s * 3.0, -12.0, -0.5)], 0.32, "Red")
        braid(fine, [(s * 5.6, 3.0, -4.6), (s * 6.1, 6.0, -5.2), (s * 4.6, 9.0, -4.0), (s * 3.0, 11.5, -3.4)], 0.28, "Gold")
        # the mount's legs: two struts from the shoe's ram up to the mount plate
        for y in (-4.6, 4.6):
            cyl(p, "Primary", (s * 3.8, y * 0.3, -1.0), (s * 4.6, y, 7.8), 0.6, 10)
            cyl(p, "Hardware", (s * 3.9, y, 7.6), (s * 5.2, y, 7.6), 0.85, 10)
    p.loft(
        "Hardware",
        FLAT,
        [poly_at(z, box(-5.0 + d, -6.0 + d, 5.0 - d, 6.0 - d, 1.3)) for z, d in ((7.9, 0.3), (8.3, 0), (9.6, 0), (10.0, 0.3))],
    )
    for s in (-1, 1):
        f = face((s * 5.0, 0, 8.95), (0, s, 0), (0, 0, 1), (s, 0, 0))
        stripes(fine, f, 9.0, 0.9, 10, "Gold")
        p.slab("Gold", f @ Matrix.Translation((0, 0, -0.05)), box(-4.5, -0.45, 4.5, 0.45), 0.14, 0.02)
        for y in (-4.6, 4.6):
            p.bolt(face((s * 5.1, y, 8.95), (0, s, 0), (0, 0, 1), (s, 0, 0)), 0, 0, 0, 0.3, "Detail")


def stones(q, seed, spots, mid_z):
    d = random.Random(seed)
    for i, (x, y, z, size) in enumerate(spots):
        at = Vector((x, y, z - mid_z))
        rock(q, at, (size * 0.9, size * 1.15, size * d.uniform(0.75, 1.0)), seed * 10 + i)
        # an ocher seam through each stone, so that it shows against the dark
        s = 1 if x >= 0 else -1
        a = d.uniform(-0.7, 0.7)
        u, v = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        mid = at + Vector((s * size * 0.42, 0, 0))
        pts = [mid - u * size * 0.45, mid + v * size * 0.1, mid + u * size * 0.45, mid - v * size * 0.08]
        q.loft("Copper", FLAT, [[tuple(p + Vector((s * w, 0, 0))) for p in pts] for w in (-0.2, 0.14)])


# Spread front and back, so that the group's slow see-saw lifts one end while the other one drops.
STONES = [
    (4.6, -6.6, 6.6, 2.7),
    (-4.0, -2.0, 7.0, 1.6),
    (4.2, 8.6, 6.2, 2.0),
    (-4.8, 6.4, 6.0, 2.6),
    (4.8, 4.0, 6.4, 1.9),
    (-4.6, -7.8, 6.4, 2.3),
    (4.6, -10.4, 5.2, 1.5),
    (-4.4, 10.6, 5.6, 1.6),
]


def build():
    b = Remake("CataclysmTrack", (14, 48, 20), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    fine = b.node("fine", soft=0.02, ornament=True)
    core(p, b)
    machine(p, fine, b)
    stones(b.node("stones", (0, 0, 5.0), soft=0), 1, STONES, 5.0)
    belt(b, LINKS, link, plain_link)
    for i, y in enumerate((-Y0, Y0)):
        cutterhead(b.node(f"roller{i}", (0, y, ZC), soft=0, ornament=True))
        plain_head(b.node(f"keeproller{i}", (0, y, ZC), soft=0))
    chips(fine, 40, 3, "Primary", 1.0)
    b.spots["belt"] = [LINKS, Y0, ZC, R]
    b.spots["wheels"] = [["roller0", R], ["roller1", R]]
    b.shine = dict(
        Primary=(0.4, 0.38),
        Red=(0.35, 0.4),
        Rock=(0.1, 0.85),
        Hardware=(0.55, 0.45),
        Detail=(0.9, 0.28),
        Gold=(0.8, 0.3),
        Copper=(0.2, 0.3),
    )
    return b
