"""Pillar Drum: a wide temple barrel that stands on a huge drum of upright grenades, held together by four fluted pillars.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from parts.WarlordLauncher2 import Gun

GRADE = "Colossus"
MUZZLE = (0, 13.9, 2.6)
PAINTS = {
    "Primary": "#8f846c",
    "Secondary": "#203a66",
    "Accent": "#bd8420",
    "Hardware": "#18181c",
    "Detail": "#8d9096",
    "Glow": "#ffb52e",
}
GLOW = "#ffb52e"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9900
V = Vector
Z = 2.6  # the bore
CY = -7.9  # the middle of the drum


def octa(q, ch, x, y, hx, hy, z0, z1, cut, bev=0.25):
    """A flat eight-cornered slab that lies level, with cut edges."""

    def ring(less, z):
        a, b, c = hx - less, hy - less, cut - less * 0.4
        return [(x + u, y + v, z) for u, v in ((-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c))]

    q.loft(ch, FLAT, [ring(bev, z0), ring(0, z0 + bev), ring(0, z1 - bev), ring(bev, z1)])


def oval(q, ch, hx, hy, z0, z1, bev=0.25, sides=16):
    """The plate of the drum: an oval with cut edges."""

    def ring(less, z):
        return [(math.cos(TAU * i / sides) * (hx - less), CY + math.sin(TAU * i / sides) * (hy - less), z) for i in range(sides)]

    q.loft(ch, FLAT, [ring(bev, z0), ring(0, z0 + bev), ring(0, z1 - bev), ring(bev, z1)] if bev else [ring(0, z0), ring(0, z1)])


def post(q, ch, x, y, prof, sides=12, flute=0.0):
    """Something round that stands up, from (z, r) points. With `flute` every second point lies deeper."""
    rings = []
    for z, r in prof:
        rings.append([(x + math.cos(TAU * i / sides) * r * (1 - flute * (i % 2)), y + math.sin(TAU * i / sides) * r * (1 - flute * (i % 2)), z) for i in range(sides)])
    q.loft(ch, FLAT, rings)


def pillar(g, x, y):
    k, m, o = g.k, g.m, g.o
    octa(k, "Secondary", x, y, 1.45, 1.45, -7.0, -5.7, 0.4)
    post(k, "Accent", x, y, [(-5.75, 1.25), (-5.2, 1.25), (-5.0, 1.0)], 10)
    post(k, "Primary", x, y, [(-5.05, 1.02), (1.6, 0.9)], 16, 0.16)
    post(k, "Accent", x, y, [(1.5, 0.95), (1.9, 1.3), (2.4, 1.35)], 10)
    octa(k, "Secondary", x, y, 1.45, 1.45, 2.35, 3.7, 0.4)
    post(k, "Accent", x, y, [(3.65, 0.9), (4.1, 0.75), (4.5, 0.35)], 8)
    for z in (-2.6, -0.2):
        post(k, "Accent", x, y, [(z - 0.2, 1.2), (z + 0.2, 1.2)], 8)
    s = 1 if x > 0 else -1
    g.bolt((x + s * 1.45, y, 3.05), (s, 0, 0), 0.34, "Accent")
    g.bolt((x + s * 1.45, y, -6.35), (s, 0, 0), 0.3, "Accent")


def drum(g):
    k, m, o = g.k, g.m, g.o
    # the two stone plates, with gold rims
    for z0, z1 in ((-6.6, -5.55), (-1.0, 0.25)):
        oval(k, "Primary", 6.15, 4.95, z0, z1, 0.3)
        oval(k, "Accent", 6.35, 5.12, (z0 + z1) / 2 - 0.18, (z0 + z1) / 2 + 0.18, 0)
    # dark faces inside the drum and under it, so that grenades and pillars stand out
    oval(k, "Hardware", 5.75, 4.55, -1.3, -0.9, 0)
    oval(k, "Hardware", 5.75, 4.55, -5.65, -5.38, 0)
    oval(k, "Hardware", 4.9, 3.9, -6.72, -6.5, 0)
    # the black core of the drum, with ribs between the grenades and one slit of fire
    post(k, "Hardware", 0, CY, [(-5.8, 2.15), (-0.95, 2.15)], 10)
    post(k, "Glow", 0, CY, [(-3.55, 2.27), (-3.15, 2.27)], 10)
    for z in (-4.7, -2.0):
        post(k, "Detail", 0, CY, [(z - 0.2, 2.2), (z - 0.1, 2.4), (z + 0.1, 2.4), (z + 0.2, 2.2)], 10)
    for i in range(8):
        a = TAU * i / 8
        way, across = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        k.slab("Hardware", face(V((0, CY, -3.35)) + way * 2.45, across, (0, 0, 1), way), box(-0.22, -2.1, 0.22, 2.1, 0.08), 0.35, 0.06)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        x, y = math.cos(a) * 4.35, CY + math.sin(a) * 3.35
        post(k, "Accent", x, y, [(-5.8, 1.05), (-5.5, 1.3), (-5.2, 1.3), (-5.15, 1.1), (-4.9, 1.25), (-2.95, 1.25)], 10)
        post(k, "Hardware", x, y, [(-3.0, 1.34), (-2.55, 1.34)], 10)
        post(k, "Secondary", x, y, [(-2.6, 1.23), (-2.0, 1.15), (-1.35, 0.8), (-0.95, 0.3)], 10)
        post(o, "Detail", x, y, [(-4.35, 1.27), (-4.2, 1.34), (-4.05, 1.27)], 20)
        # its base under the drum, and its cap on top
        post(k, "Accent", x, y, [(-6.85, 1.02), (-6.55, 1.02)], 8)
        post(m, "Hardware", x, y, [(-7.0, 0.35), (-6.82, 0.45)], 8)
        if abs(x) > 3.6:
            post(m, "Secondary", x, y, [(0.2, 0.95), (0.5, 0.95), (0.68, 0.7)], 10)
            post(o, "Accent", x, y, [(0.66, 0.4), (0.9, 0.32)], 6)
    # the hub under the drum: a gold wheel with a lapis eye
    post(k, "Accent", 0, CY, [(-6.85, 1.5), (-6.72, 1.85), (-6.55, 1.85)], 12)
    post(m, "Hardware", 0, CY, [(-7.0, 0.6), (-6.82, 0.85)], 6)
    for i in range(8):
        a = TAU * i / 8
        g.bolt((math.cos(a) * 2.35, CY + math.sin(a) * 2.35, -6.62), (0, 0, -1), 0.3, "Accent")
    for x in (-5.2, 5.2):
        for y in (-11.4, -4.4):
            pillar(g, x, y)
        # a tie bar and a rail between the two pillars of a side
        for z in (-6.35, 3.05):
            g.rod(k, "Detail" if z > 0 else "Hardware", (x, -10.8, z), (x, -5.0, z), 0.45)
            for y in (-9.4, -6.4):
                spun(k, "Accent", (x, y - 0.3, z), (x, y + 0.3, z), [(0, 0.7), (1, 0.7)], 6)


def band(g, y0, y1, r, ri, ch="Accent", sides=8, turn=22.5):
    """A ring round the barrel with square edges. It is cheap, so it can stay whole far away."""
    rings = [[tuple(g.at(turn + 360 * i / sides, rr, y)) for i in range(sides)] for y, rr in ((y0, ri), (y0, r), (y1, r), (y1, ri))]
    g.k.loft(ch, FLAT, [*rings, rings[0]], caps=False)


def barrel(g):
    k, m, o = g.k, g.m, g.o

    # ---- the mouth: a wide capital of stone with gold merlons and a deep black bore
    g.ring(k, "Primary", 10.3, 13.3, 4.15, 2.6, c=0.45)
    g.ring(k, "Accent", 13.1, 13.95, 3.65, 2.4, c=0.18)
    g.ring(k, "Hardware", 9.5, 10.4, 3.85, 2.72, c=0.2)
    band(g, -9.0, 13.75, 2.65, 2.35, "Hardware", 12, 0)
    g.lathe(k, "Hardware", [(3.0, 2.45), (3.5, 2.45)], 10)
    g.round_(g.at(0, 0, 3.4), g.at(0, 0, 8.0), 1.4)
    for i in range(8):
        a = 45 * i
        f = g.face(a, 3.8, 11.85)
        k.slab("Secondary", f, box(-1.0, -0.95, 1.0, 0.95, 0.3), 0.28, 0.08)
        m.slab("Accent", f @ Matrix.Translation((0, 0, 0.22)), box(-0.45, -0.55, 0.45, 0.55, 0.3), 0.25, 0.08)
        g.bolt(g.at(a + 22.5, 4.05, 10.8), g.out(a + 22.5), 0.25, "Accent")
        g.bolt(g.at(a + 22.5, 4.05, 12.8), g.out(a + 22.5), 0.25, "Accent")

    # ---- the front barrel: a black tube inside eight stone columns, with one ring of fire
    g.lathe(k, "Hardware", [(2.2, 2.85), (9.6, 2.85)], 10)
    band(g, 7.3, 7.75, 3.0, 2.8, "Glow", 10, 0)
    for i in range(8):
        a = 45 * i + 22.5
        g.rod(k, "Primary", g.at(a, 3.05, 2.2), g.at(a, 3.05, 9.6), 0.68, 8)
        for y in (3.2, 8.6):
            spun(k, "Accent", g.at(a, 3.05, y - 0.25), g.at(a, 3.05, y + 0.25), [(0, 0.86), (1, 0.86)], 6)
    for y in (5.0, 6.1):
        g.ring(k, "Hardware" if y < 5.5 else "Accent", y, y + 0.9, 4.0 if y < 5.5 else 3.85, 2.8, c=0.2)
    for i in range(8):
        g.bolt(g.at(45 * i, 3.75, 5.45), g.out(45 * i), 0.28, "Accent")

    # ---- the saddle that carries the bearings
    g.ring(k, "Hardware", -1.9, 2.3, 3.9, 2.5, c=0.35)
    for y in (-1.8, 1.55):
        band(g, y, y + 0.55, 4.1, 3.4)
    for s in (-1, 1):
        case_ = [(y, s * 3.6) for y in (-2.4, 2.4)]
        k.slab("Primary", face((s * 3.5, 0, 1.3), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(case_[0][0], -2.6, case_[1][0], 2.6, 0.7), 1.0, 0.15)
    g.bearings(3.4)
    for a in (90, 270):
        g.plate(a, 3.55, -1.3, 1.7, 2.9, "Primary", 0.45, "Accent")
    for a in (45, 135, 225, 315):
        f = g.face(a, 3.55, 0.2)
        m.slab("Primary", f, box(-1.1, -1.45, 1.1, 1.45, 0.4), 0.3, 0.08)
        m.slab("Accent", f @ Matrix.Translation((0, 0, 0.25)), box(-0.45, -0.65, 0.45, 0.65, 0.25), 0.22, 0.06)
        for v in (-1.05, 1.05):
            g.bolt(f @ V((0, v, 0.3)), g.out(a), 0.24, "Accent")
    # the yokes that fix each pillar to the barrel
    for y in (-11.4, -4.4):
        for s in (-1, 1):
            octa(k, "Accent", s * 3.9, y, 0.9, 0.85, 2.45, 3.55, 0.3, 0.15)
            g.bolt((s * 3.9, y, 3.55), (0, 0, 1), 0.3, "Accent")

    # ---- the rear barrel: stone plates on the slants, black louvers and hoses between, gold straps round it all
    band(g, -10.0, -1.8, 3.1, 2.5, "Hardware", 10, 0)
    for y0, y1 in ((-9.6, -6.0), (-5.6, -2.0)):
        mid = (y0 + y1) / 2
        g.ring(k, "Hardware", y0, y1, 3.3, 2.9, c=0.2)
        band(g, y0 + 0.3, y0 + 0.75, 3.72, 3.0)
        band(g, y1 - 0.75, y1 - 0.3, 3.72, 3.0)
        for a in (45, 135, 225, 315):
            f = g.face(a, 3.15, mid)
            k.slab("Primary", f, box(-1.15, -1.8, 1.15, 1.8, 0.35), 0.45, 0.1)
            o.slab("Hardware", f @ Matrix.Translation((0, 0, 0.4)), box(-0.35, -0.45, 0.35, 0.45, 0.15), 0.16, 0.05)
            for v in (-0.65, 0.65):
                g.bolt(f @ V((0, v, 0.45)), g.out(a), 0.16, "Accent")
        for a in (0, 90, 180, 270):
            for v in (-0.6, 0.0, 0.6):
                k.slab("Hardware", g.face(a, 3.2, mid + v), box(-0.8, -0.18, 0.8, 0.18, 0.06), 0.35, 0.06)
            for u in (-6, 6):
                g.rod(m, "Detail", g.at(a + u, 3.62, y0 + 0.6), g.at(a + u, 3.62, y1 - 0.6), 0.19)

    # ---- the back: a breech with a ring of fire and a wheel lock
    g.ring(k, "Primary", -13.2, -10.0, 3.9, 1.4, c=0.45)
    band(g, -11.85, -11.3, 4.1, 3.4)
    band(g, -13.65, -13.1, 3.2, 1.4, "Hardware")
    band(g, -13.8, -13.55, 2.5, 1.75, "Glow", 12, 0)
    g.lathe(k, "Accent", [(-14.0, 0.9), (-13.85, 1.4), (-13.1, 1.4)], 10)
    for i in range(4):
        a = 45 + 90 * i
        m.slab("Detail", face(g.at(a, 1.2, -13.74), tuple(g.out(a + 90)), tuple(g.out(a)), (0, -1, 0)), box(-0.26, -0.8, 0.26, 1.6, 0.12), 0.22, 0.06)
    for a in (0, 90, 180, 270):
        for y in (-12.5,):
            o.slab("Hardware", g.face(a, 3.5, y), box(-0.9, -0.32, 0.9, 0.32, 0.07), 0.46, 0.07)
    for i in range(8):
        g.bolt(g.at(45 * i, 2.9, -13.68), (0, -1, 0), 0.26, "Accent")

    # ---- two feed pipes along the upper flanks, clamped every few studs
    for a in (50, 130):
        pts = [g.at(a, 3.4, -9.9), g.at(a, 3.95, -8.6), g.at(a, 3.95, -3.0), g.at(a, 3.4, -1.6)]
        pipe(m, "Detail", pts, 0.32, 6, 1)
        for y in (-7.8, -5.8, -3.8):
            spun(k, "Accent", g.at(a, 3.95, y - 0.22), g.at(a, 3.95, y + 0.22), [(0, 0.52), (1, 0.52)], 6)
    for y in (2.6, 9.3):
        for i in range(24):
            g.bolt(g.at(15 * i + 7.5, 3.6, y), g.out(15 * i + 7.5), 0.17)


def build():
    g = Gun("ColossusLauncher2", PAINTS, Z)
    barrel(g)
    drum(g)
    return g.b
