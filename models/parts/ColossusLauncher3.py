"""Frost Wheel: a barrel cut from one block of ice blue steel, with eight grenades lying like the spokes of a wheel on top.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.WarlordLauncher2 import Gun

GRADE = "Colossus"
MUZZLE = (0, 13.9, -2.0)
PAINTS = {
    "Primary": "#98bdd8",
    "Secondary": "#2c5a7c",
    "Accent": "#d9602e",
    "Hardware": "#161a20",
    "Detail": "#e4f2fa",
    "Glow": "#48b4ff",
}
GLOW = "#48b4ff"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9950
V = Vector
Z = -2.0  # the bore
WY = -6.4  # the middle of the wheel
WZ = 4.55  # the height of its grenades
SHORT = 0.86  # the wheel is an oval: shorter along the gun than it is wide, as the feed may not take more of its length
# the shares of a cut block: a square with its corners taken off
CUT = 0.56
Z_UP = Vector((0, 0, 1))


def octagon(y, w, z=Z):
    return [(x * w, y, z + h * w) for x, h in ((-CUT, -1), (CUT, -1), (1, -CUT), (1, CUT), (CUT, 1), (-CUT, 1), (-1, CUT), (-1, -CUT))]


def block(q, ch, y0, y1, w0, w1, c=0.35, z=Z):
    """A piece of the eight-sided barrel block, with cut edges."""
    q.loft(ch, FLAT, [octagon(y0, w0 - c, z), octagon(y0 + c, w0, z), octagon(y1 - c, w1, z), octagon(y1, w1 - c, z)])


def mouth(q, ch, y0, y1, w, hole, c=0.5, z=Z):
    """The same block with a hole through it."""
    rings = [octagon(y0, hole, z), octagon(y0, w - c, z), octagon(y0 + c, w, z), octagon(y1 - c, w, z), octagon(y1, w - c, z), octagon(y1, hole, z)]
    q.loft(ch, FLAT, [*rings, rings[0]], caps=False)


def crystal(g, q, a, b, r, ch="Detail"):
    """A six-sided shard of ice from a to its point at b."""
    spun(q, ch, a, b, [(0, r * 0.7), (0.3, r), (0.62, r * 0.75), (1, 0.06)], 6)


def side(g, deg, y, w, z=Z):
    """A frame on one of the four broad faces of the block."""
    e = g.out(deg)
    return face(e * w + V((0, y, z)), (-e.z, 0, e.x), Y, e)


def slope(g, deg, y, w):
    """A frame on one of the four cut slopes of a block `w` wide, and half the width of that slope."""
    return g.face(deg, w * (1 + CUT) / math.sqrt(2) - 0.05, y), w * (1 - CUT) / math.sqrt(2)


def facets(g, y0, y1, w):
    """The darker steel of the four slopes, so that the block reads as cut."""
    for a in (45, 135, 225, 315):
        f, half = slope(g, a, (y0 + y1) / 2, w)
        long = (y1 - y0) / 2 - 0.4
        g.k.slab("Secondary", f, box(-half + 0.12, -long, half - 0.12, long, 0.2), 0.25, 0.07)


def joint(g, y0, y1):
    """An open joint: a black tube with two ribs and a slit of cold fire, and hoses across it."""
    k, mid = g.k, (y0 + y1) / 2
    g.ring(k, "Hardware", y0 - 0.3, y1 + 0.3, 3.82, 2.8, sides=8, c=0.05)
    for y in (y0 + 0.25, y1 - 0.25):
        g.ring(k, "Hardware", y - 0.14, y + 0.14, 4.05, 3.6, sides=8, c=0.07)
    g.ring(k, "Glow", mid - 0.11, mid + 0.11, 3.92, 3.6, sides=8, c=0.04)
    for a in (22, 112, 202, 292):
        g.rod(k, "Detail", g.at(a, 3.95, y0 - 0.15), g.at(a, 3.95, y1 + 0.15), 0.21, 5)


def bar_of_grille(q, f):
    """One white bar of a grille: an even box with a cut top, so that the far model can keep it as it is."""
    rings = [[tuple(f @ V((x * w, y * h, z))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, h, z in ((0.22, 0.9, 0), (0.22, 0.9, 0.14), (0.17, 0.85, 0.2))]
    q.loft("Detail", FLAT, rings)


def barrel(g):
    k, m, o = g.k, g.m, g.o

    # ---- the mouth: the heaviest block, a crown of ice shards, a deep black bore
    mouth(k, "Primary", 10.2, 13.1, 4.65, 2.95)
    g.ring(k, "Accent", 12.8, 13.55, 3.75, 2.7, sides=8, c=0.18)
    g.ring(k, "Detail", 13.4, 13.95, 3.3, 2.65, sides=8, c=0.14)
    for i in range(8):
        a = 45 * i
        crystal(g, k, g.at(a, 4.0, 12.4), g.at(a, 4.45 if i % 2 == 0 else 4.3, 14.0 if i % 2 == 0 else 13.75), 0.62)
    for a in (0, 90, 180, 270):
        f = side(g, a, 11.55, 4.62)
        m.slab("Secondary", f, box(-1.7, -1.0, 1.7, 1.0, 0.45), 0.3, 0.08)
        m.slab("Detail", f @ Matrix.Translation((0, 0, 0.24)), [(0, -0.75), (0.55, 0), (0, 0.75), (-0.55, 0)], 0.2, 0.06)
        for u in (-1.2, 1.2):
            g.bolt(f @ V((u, 0, 0.3)), g.out(a), 0.28, "Accent")
    facets(g, 10.2, 13.1, 4.65)
    for a in (45, 135, 225, 315):
        # a bolted bracket at the root of each slope
        f, half = slope(g, a, 11.6, 4.65)
        f = f @ Matrix.Translation((0, 0, 0.2))
        k.slab("Hardware", f, box(-half + 0.35, -0.85, half - 0.35, 0.85, 0.3), 0.3, 0.07)
        k.slab("Detail", f @ Matrix.Translation((0, 0, 0.24)), [(0, -0.65), (0.42, 0), (0, 0.65), (-0.42, 0)], 0.22, 0.06)
        for v in (-0.55, 0.55):
            for u in (-0.6, 0.6):
                g.bolt(f @ V((u, v, 0.3)), g.out(a), 0.18, "Accent")
    g.ring(k, "Hardware", -8.6, 13.7, 2.95, 2.68, sides=12, c=0.05, turn=0)
    g.lathe(k, "Hardware", [(3.6, 2.8), (4.1, 2.8)], 12)
    g.round_(g.at(0, 0, 4.0), g.at(0, 0, 9.0), 1.65)

    # ---- one block of ice blue steel, cut by three burning grooves
    for y0, y1, w0, w1 in ((-3.0, 2.4, 4.3, 4.3), (3.45, 6.05, 4.15, 4.1), (7.1, 9.3, 4.1, 4.0)):
        block(k, "Primary", y0, y1, w0, w1)
    facets(g, 3.45, 6.05, 4.12)
    facets(g, 7.1, 9.3, 4.05)
    for y0, y1 in ((2.4, 3.45), (6.05, 7.1), (9.3, 10.2)):
        joint(g, y0, y1)
    for y, w in ((4.75, 4.1), (8.2, 4.05)):
        for a in (0, 90, 180, 270):
            f = side(g, a, y, w - 0.05)
            m.slab("Secondary", f, box(-1.65, -1.05, 1.65, 1.05, 0.5), 0.35, 0.08)
            m.slab("Detail", f @ Matrix.Translation((0, 0, 0.3)), [(0, -0.8), (0.65, 0), (0, 0.8), (-0.65, 0)], 0.25, 0.08)
            o.slab("Glow", f @ Matrix.Translation((0, 0, 0.53)), [(0, -0.35), (0.28, 0), (0, 0.35), (-0.28, 0)], 0.1, 0.02)
            for u in (-1.25, 1.25):
                g.bolt(f @ V((u, 0, 0.35)), g.out(a), 0.26, "Detail")
        # ice that has grown out of the cut corners
        for a in (45, 135, 225, 315):
            base = g.at(a, 3.35, y - 0.2)
            crystal(g, k, base, g.at(a, 5.9, y - 1.6), 0.95)
            crystal(g, m, g.at(a + 9, 3.35, y + 0.55), g.at(a + 14, 5.1, y - 0.2), 0.55)
            crystal(g, m, g.at(a - 9, 3.35, y + 0.3), g.at(a - 15, 4.9, y - 0.8), 0.5)

    # ---- the middle that carries the bearings
    for a in (45, 135, 225, 315):
        f, half = slope(g, a, -0.3, 4.3)
        k.slab("Secondary", f, box(-half + 0.08, -2.4, half - 0.08, 2.4, 0.25), 0.25, 0.07)
        k.slab("Hardware", f @ Matrix.Translation((0, 0, 0.2)), box(-half + 0.34, -2.0, half - 0.34, 2.0, 0.2), 0.16, 0.05)
        for u in (-0.42, 0.42):
            spun(k, "Detail", f @ V((u, -2.15, 0.52)), f @ V((u, 2.15, 0.52)), [(0, 0.26), (1, 0.26)], 5)
        for v in (-1.3, 1.3):
            o.slab("Accent", f @ Matrix.Translation((0, v, 0.3)), box(-half + 0.28, -0.24, half - 0.28, 0.24, 0.07), 0.62, 0.07)
    for s in (-1, 1):
        f = face((s * 4.25, -0.3, -3.55), Y, Z_UP, (s, 0, 0))
        shape = box(-2.35, -0.78, 2.35, 0.78, 0.35)
        k.slab("Secondary", f, shape, 0.45, 0.1)
        k.band("Accent", f, shape, 0.04, 0.3, 0.37, 0.24)
        for u in (-1.45, 0.0, 1.45):
            spun(k, "Detail", f @ V((u, 0, 0.4)), f @ V((u, 0, 0.72)), [(0, 0.27), (1, 0.19)], 6)
    for a in (0, 180):
        f = side(g, a, 0.0, 4.25)
        k.slab("Secondary", face((g.out(a).x * 4.2, 0, -0.6), (0, 1, 0), (0, 0, 1), g.out(a)), box(-2.9, -2.6, 2.4, 2.6, 0.8), 0.45, 0.12)
    g.bearings(4.0)
    for s in (-1, 1):
        # the white ring round each bearing, whole in the far model too: it covers the corner of the blue plate behind it
        spun(k, "Detail", (s * 4.42, 0, 0), (s * 4.78, 0, 0), [(0, 2.7), (1, 2.7)], 14)
    for a in (90, 270):
        g.plate(a, 3.95 if a == 90 else 4.2, -2.6, 2.1, 3.4, "Secondary", 0.45, "Accent")

    # ---- the breech: dark machinery between two clamps
    g.lathe(k, "Hardware", [(-12.2, 3.2), (-3.0, 3.2)], 8, 22.5)
    for y0, y1 in ((-4.3, -2.9), (-8.6, -7.4), (-12.6, -11.3)):
        block(k, "Secondary", y0, y1, 4.15, 4.15, 0.3)
        for a in (45, 135, 225, 315):
            g.bolt(g.at(a, 4.15 * 0.78 * 1.414 + 0.06, (y0 + y1) / 2), g.out(a), 0.34, "Accent")
    for a in (0, 90, 180, 270):
        for y in (-10.0, -5.9):
            f = side(g, a, y, 3.05)
            k.slab("Hardware", f, box(-1.6, -1.15, 1.6, 1.15, 0.35), 0.5, 0.1)
            for u in (-0.9, 0.0, 0.9):
                bar_of_grille(k, f @ Matrix.Translation((u, 0, 0.45)))
    for a in (45, 135, 225, 315):
        g.rod(k, "Detail", g.at(a, 3.6, -11.5), g.at(a, 3.6, -3.8), 0.42)
        for y in (-10.1, -5.9):
            spun(k, "Accent", g.at(a, 3.6, y - 0.3), g.at(a, 3.6, y + 0.3), [(0, 0.67), (1, 0.67)], 6)

    # ---- the back: a shut block with a ring of cold fire and a star of ice
    block(k, "Primary", -13.6, -12.4, 3.75, 3.95, 0.3)
    g.ring(k, "Glow", -13.75, -13.5, 2.65, 1.9, sides=12, c=0.04, turn=0)
    g.lathe(k, "Secondary", [(-13.85, 1.5), (-13.7, 1.75), (-13.4, 1.75)], 10)
    for i in range(6):
        a = 60 * i + 30
        crystal(g, m, g.at(a, 0.2, -13.75), g.at(a, 2.9, -13.8), 0.42)
    g.lathe(m, "Accent", [(-14.0, 0.5), (-13.8, 0.75)], 6)
    for i in range(8):
        g.bolt(g.at(45 * i + 22.5, 3.1, -13.65), (0, -1, 0), 0.28, "Accent")


def wheel(g):
    k, m, o = g.k, g.m, g.o

    def post(q, ch, prof, sides=16):
        rings = [[(math.cos(TAU * i / sides) * r, WY + math.sin(TAU * i / sides) * r * SHORT, z) for i in range(sides)] for z, r in prof]
        q.loft(ch, FLAT, rings)

    def at(a, r, z):
        return V((math.cos(a) * r, WY + math.sin(a) * r * SHORT, z))

    def hoop(q, ch, z0, z1, r0, r1, c=0.12, sides=16):
        prof = [(z0, r0), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0)]
        rings = [[tuple(at(TAU * i / sides, r, z)) for i in range(sides)] for z, r in prof]
        q.loft(ch, FLAT, [*rings, rings[0]], caps=False)

    # the axle and the tray that carries the wheel
    post(k, "Hardware", [(1.5, 2.6), (2.6, 2.3), (3.2, 2.3)], 12)
    post(k, "Secondary", [(2.6, 3.9), (2.85, 4.3), (3.2, 4.3), (3.4, 4.1)])
    post(m, "Accent", [(1.9, 3.0), (2.15, 3.0)], 12)
    hoop(k, "Primary", 3.2, 3.9, 3.6, 4.45)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        d = V((math.cos(a), math.sin(a), 0))
        # a fat grenade: the case outside, the nose in the hub
        for ch, t0, t1, prof in (
            ("Accent", 5.6, 3.3, [(0, 0.95), (0.12, 1.2), (0.22, 1.2), (0.23, 1.02), (0.34, 1.14), (1, 1.14)]),
            ("Hardware", 3.35, 3.0, [(0, 1.2), (1, 1.2)]),
            ("Secondary", 3.05, 1.35, [(0, 1.12), (0.4, 1.0), (0.75, 0.68), (1, 0.25)]),
            ("Detail", 2.75, 2.5, [(0, 1.14), (1, 1.11)]),
        ):
            spun(k, ch, at(a, t0, WZ), at(a, t1, WZ), prof, 10)
        spun(o, "Hardware", at(a, 5.6, WZ), at(a, 5.75, WZ), [(0, 0.45), (1, 0.4)], 10)
        g.bolt(at(a, 5.73, WZ), d, 0.2, "Detail")
        spun(k, "Hardware", at(a, 4.55, WZ), at(a, 5.0, WZ), [(0, 1.22), (1, 1.22)], 10)
        # the spoke between two grenades, and its claw of ice on the rim
        b = a + TAU / 16
        e = V((math.cos(b), math.sin(b), 0))
        f = face(at(b, 3.4, 3.4), (-e.y, e.x, 0), e, (0, 0, 1))
        k.slab("Hardware", f, box(-0.3, -1.7, 0.3, 0.9, 0.12), 1.0, 0.1)
        spun(k, "Secondary", at(b, 4.15, 3.3), at(b, 4.15, 5.0), [(0, 0.62), (0.75, 0.6), (1, 0.4)], 8)
        crystal(g, m, at(b, 4.15, 4.8), at(b, 4.35, 5.8), 0.4)
        g.bolt(at(b, 4.73, 4.0), e, 0.3, "Accent")
        g.bolt(at(a, 4.33, 3.02), d, 0.22, "Accent")
    # the hub: a cold heart half inside its cage, and a crown of ice
    post(k, "Secondary", [(3.3, 1.7), (4.6, 1.55), (5.7, 1.55)], 10)
    post(k, "Glow", [(5.6, 1.3), (6.35, 1.05), (6.7, 0.5)], 10)
    post(k, "Primary", [(5.65, 1.85), (5.9, 1.85), (6.0, 1.6)], 10)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        pts = [at(a, 1.6, 5.7), at(a, 1.4, 6.55), at(a, 0.45, 6.95)]
        pipe(k, "Hardware", pts, 0.24, 6, 1)
    crystal(g, m, V((0, WY, 6.5)), V((0, WY, 7.0)), 0.5)


def tank(g):
    """The coolant drum under the breech, so that the wheel is no hat."""
    k, m, o = g.k, g.m, g.o
    zc, r = -5.55, 1.45
    for x in (-1.75, 1.75):
        spun(k, "Glow", (x, -10.6, zc), (x, -4.4, zc), [(0, r - 0.25), (1, r - 0.25)], 10)
        for y0, y1 in ((-11.2, -10.0), (-8.1, -6.9), (-5.0, -3.8)):
            spun(k, "Primary", (x, y0, zc), (x, y1, zc), [(0, r - 0.25), (0.2, r), (0.8, r), (1, r - 0.25)], 10)
        for y, to in ((-11.2, -11.9), (-3.8, -3.1)):
            spun(k, "Accent", (x, y, zc), (x, to, zc), [(0, 0.9), (0.6, 0.8), (1, 0.45)], 8)
        for y in (-9.0, -6.0):
            spun(k, "Hardware", (x, y - 0.3, zc), (x, y + 0.3, zc), [(0, r + 0.02), (1, r + 0.02)], 10)
    for y in (-10.6, -7.5, -4.4):
        k.loft("Hardware", FLAT, [[(x, yy, z) for x, z in ((-3.3, -5.2), (-3.0, -4.2), (3.0, -4.2), (3.3, -5.2), (0.0, -5.0))] for yy in (y - 0.4, y + 0.4)])
        g.bolt((0, y, -5.35), (0, 0, -1), 0.3, "Accent")


def build():
    g = Gun("ColossusLauncher3", PAINTS, Z)
    barrel(g)
    wheel(g)
    tank(g)
    # One tiny stud of Glow and of Primary on the back, each on its own color. A mesh with nothing but kept and close-up
    # faces would keep the close-up ones, torn to black shards, in the far model. The Glow one brings the Hardware washer.
    g.bolt(g.at(90, 2.3, -13.74), (0, -1, 0), 0.12, "Glow", g.m)
    g.bolt(g.at(0, 3.4, -13.5), (0, -1, 0), 0.12, "Primary", g.m)
    return g.b
