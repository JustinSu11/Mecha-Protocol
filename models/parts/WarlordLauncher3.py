"""Beast Drums: a thick ribbed bombard with a slanted, tusked mouth between two open drum magazines gripped by ivory claws.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.scatter import case
from parts.WarlordLauncher2 import Gun

GRADE = "Warlord"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#246b35",
    "Secondary": "#e6d8b0",
    "Accent": "#d5a036",
    "Hardware": "#18191b",
    "Detail": "#7b838c",
    "Glow": "#52e612",
}
GLOW = "#52e612"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500
V = Vector
CY = -8.2  # the middle of the drums


def cut(deg, lift=0.0):
    """Where the slanted mouth ends at this angle."""
    return 12.0 + 1.75 * math.sin(math.radians(deg)) + lift


def drum(g, s):
    k, m, o = g.k, g.m, g.o
    way = V((s, 0, 0))

    def at(x, a, r):
        return V((s * x, CY + math.cos(a) * r, math.sin(a) * r))

    def disc(q, ch, prof, sides=14):
        rings = [[tuple(at(x, TAU * i / sides, r)) for i in range(sides)] for x, r in prof]
        q.loft(ch, FLAT, rings)

    def rim(q, ch, x0, x1, r0, r1, c=0.14, sides=18):
        prof = [(x0, r0), (x0, r1 - c), (x0 + c, r1), (x1 - c, r1), (x1, r1 - c), (x1, r0)]
        rings = [[tuple(at(x, TAU * i / sides, r)) for i in range(sides)] for x, r in prof]
        q.loft(ch, FLAT, [*rings, rings[0]], caps=False)

    disc(k, "Primary", [(2.8, 4.55), (3.0, 4.85), (3.65, 4.85), (3.85, 4.5)])
    disc(k, "Hardware", [(3.8, 4.2), (4.15, 4.2)])
    rim(k, "Accent", 3.35, 3.8, 4.4, 4.98, sides=14)
    rim(k, "Primary", 5.35, 6.05, 4.15, 4.9, sides=14)
    rim(k, "Accent", 5.9, 6.25, 4.3, 4.72, 0.08, sides=14)
    disc(k, "Hardware", [(3.9, 1.5), (6.1, 1.5)], 12)
    disc(k, "Accent", [(6.0, 1.75), (6.4, 1.75), (6.6, 1.35)], 12)
    disc(k, "Hardware", [(6.5, 1.2), (6.8, 1.1)], 12)
    # the eye of the beast, half under a brass lid
    disc(k, "Glow", [(6.7, 0.85), (6.95, 0.6)], 12)
    k.loft("Hardware", FLAT, [[tuple(at(x, math.pi / 2 + t, r)) for t, r in ((0, 0.95), (1.57, 0.14), (3.14, 0.95), (4.71, 0.14))] for x in (6.75, 7.0)])
    for i in range(6):
        a = TAU * i / 6 + math.pi / 2
        # a fat grenade, nose out: brass case, black groove and pointed bone nose
        for ch, prof, sides in (
            ("Accent", [(3.9, 1.15), (4.2, 1.3), (6.15, 1.3), (6.3, 1.15)], 10),
            ("Hardware", [(6.25, 1.12), (6.45, 1.12)], 10),
            ("Secondary", [(6.4, 0.92), (6.6, 0.82), (7.0, 0.24)], 10),
        ):
            spun(k, ch, at(prof[0][0], a, 3.0), at(prof[-1][0], a, 3.0), [((x - prof[0][0]) / (prof[-1][0] - prof[0][0]), q) for x, q in prof], sides)
        b = a + TAU / 12
        # a spoke to the rim between two grenades, and a tie bar behind it
        spun(k, "Hardware", at(5.75, b, 1.4), at(5.75, b, 4.35), [(0, 0.42), (1, 0.36)], 6)
        spun(o, "Detail", at(3.6, b, 4.5), at(5.5, b, 4.5), [(0, 0.34), (1, 0.34)], 6)
        spun(o, "Accent", at(4.35, b, 4.5), at(4.75, b, 4.5), [(0, 0.45), (0.2, 0.55), (0.8, 0.55), (1, 0.45)], 16)
        spun(o, "Detail", at(5.75, b, 2.2), at(5.75, b, 2.6), [(0, 0.48), (0.2, 0.55), (0.8, 0.55), (1, 0.48)], 14)
        g.bolt(at(6.3, b, 4.5), way, 0.3)
        g.bolt(at(6.38, b, 1.45), way, 0.18)
        for j in (-0.2, 0.2):
            g.bolt(at(6.12, b + j, 4.55), way, 0.18)
            g.bolt(at(2.8, b + j, 3.9), -way, 0.24)
        # what faces the gun behind: ribs on the back of the drum
        o.slab("Hardware", face(at(2.82, b, 3.3), tuple(at(0, b + math.pi / 2, 1) - at(0, 0, 0)), tuple(at(0, b, 1) - at(0, 0, 0)), -way), box(-0.45, -1.2, 0.45, 1.2, 0.15), 0.3, 0.08)
    # three ivory claws that grip the drum from brass knuckles
    for a in (math.pi / 2 + 0.52, math.pi / 2 + 0.52 + TAU / 3, math.pi / 2 + 0.52 + 2 * TAU / 3):
        spun(k, "Accent", at(3.3, a, 5.0), at(5.0, a, 5.0), [(0, 0.55), (0.2, 0.72), (0.8, 0.72), (1, 0.6)], 8)
        g.horn(k, "Secondary", [at(4.6, a, 5.05), at(5.7, a, 5.3), at(6.55, a, 5.0), at(6.85, a, 4.0)], [0.8, 0.68, 0.45, 0.08])
        spun(o, "Hardware", at(5.3, a, 5.22), at(5.75, a, 5.33), [(0, 0.68), (1, 0.62)], 12)


def beast(g):
    k, m, o = g.k, g.m, g.o

    # ---- the slanted mouth: a thick green sleeve, a brass lip along the cut, and a deep black bore
    def slant(q, ch, prof, sides=16):
        """(y or None for the cut, lift, r), as a ring."""
        rings = []
        for y, lift, r in prof:
            ring = []
            for i in range(sides):
                deg = 360 * i / sides + 11.25
                ring.append(tuple(g.at(deg, r, cut(deg, lift) if y is None else y)))
            rings.append(ring)
        q.loft(ch, FLAT, [*rings, rings[0]], caps=False)

    slant(k, "Primary", [(9.6, 0, 2.9), (9.6, 0, 4.15), (10.0, 0, 4.5), (None, -0.5, 4.5), (None, -0.5, 2.9)])
    slant(k, "Accent", [(None, -0.65, 3.1), (None, -0.65, 4.72), (None, -0.2, 4.72), (None, 0.0, 4.45), (None, 0.0, 3.1)])
    slant(k, "Hardware", [(3.0, 0, 2.6), (3.0, 0, 3.0), (None, -0.2, 3.05), (None, -0.2, 2.9)])
    g.lathe(k, "Hardware", [(5.4, 2.75), (5.9, 2.75)], 14)
    g.round_(g.at(0, 0, 5.8), g.at(0, 0, 9.8), 1.45)
    for i in range(8):
        a = 45 * i + 22.5
        y = cut(a, -0.1)
        g.horn(k, "Secondary", [g.at(a, 3.95, y - 0.2), g.at(a, 3.6, min(y + 0.55, 13.6)), g.at(a, 2.75, min(y + 0.45, 13.75))], [0.48, 0.34, 0.06])
    g.ring(k, "Accent", 9.5, 10.15, 4.75, 3.6, sides=16, c=0.14, turn=11.25)
    for i in range(16):
        g.bolt(g.at(22.5 * i + 11.25, 4.66, 9.82), g.out(22.5 * i + 11.25), 0.22)
        y = cut(22.5 * i, -0.4)
        g.bolt(g.at(22.5 * i, 4.65, y), g.out(22.5 * i), 0.2, "Detail", o)
    for i in range(4):
        a = 90 * i + 45
        top = min(cut(a, 0.6), 13.4)
        # the beast's four great tusks, curving out from brass sockets and forward past the lip
        spun(k, "Hardware", g.at(a, 4.1, 10.55), g.at(a, 5.0, 10.75), [(0, 1.05), (0.6, 0.95), (1, 0.75)], 8)
        g.horn(k, "Secondary", [g.at(a, 4.75, 10.7), g.at(a, 5.85, 11.5), g.at(a, 5.9, top - 0.5), g.at(a, 5.2, top + 0.45)], [0.78, 0.62, 0.38, 0.06])
        spun(k, "Accent", g.at(a, 5.3, 11.05), g.at(a, 5.75, 11.45), [(0, 0.88), (1, 0.8)], 8)
    for i in range(4):
        a = 90 * i
        g.plate(a, 4.05, 10.35, min(cut(a, -0.85), 12.3), 2.3, "Primary", 0.45, "Accent", q=m, hatch=True)

    # ---- the ribbed barrel over a burning core
    g.ring(k, "Glow", 3.0, 9.7, 3.45, 3.1, sides=16, c=0.05, turn=11.25)
    for i in range(4):
        y = 3.45 + i * 1.6
        g.ring(k, "Primary", y, y + 1.0, 4.0, 3.1, sides=16, c=0.24, turn=11.25)
        g.ring(o, "Accent", y + 0.38, y + 0.62, 4.1, 3.8, sides=32, c=0.06, turn=0)
        for j in range(8):
            g.bolt(g.at(45 * j + 22.5, 3.95, y + 0.5), g.out(45 * j + 22.5), 0.25)
    for a in (45, 135, 225, 315):
        g.rod(k, "Hardware", g.at(a, 4.25, 2.6), g.at(a, 4.25, 9.7), 0.42, 8)
        for y in (4.5, 7.7):
            spun(k, "Accent", g.at(a, 4.25, y - 0.24), g.at(a, 4.25, y + 0.24), [(0, 0.62), (1, 0.62)], 6)
            spun(o, "Detail", g.at(a, 4.25, y + 0.6), g.at(a, 4.25, y + 0.85), [(0, 0.5), (0.3, 0.56), (0.7, 0.56), (1, 0.5)], 16)
    for a in (90, 270):
        k.slab("Hardware", g.face(a, 3.75, 6.25), box(-0.7, -3.1, 0.7, 3.1, 0.2), 0.45, 0.1)
        for i in range(4):
            y = 3.95 + i * 1.6
            m.slab("Accent", g.face(a, 4.18, y), box(-0.62, -0.42, 0.62, 0.42, 0.2), 0.26, 0.08)
            g.bolt(g.at(a, 4.44, y), g.out(a), 0.22)

    # ---- the middle that carries the bearings
    g.lathe(k, "Hardware", [(-3.05, 3.75), (3.1, 3.75)], 8, 22.5)
    g.ring(k, "Primary", 2.2, 3.4, 4.5, 3.2, c=0.3)
    g.ring(k, "Primary", -3.3, -2.5, 4.3, 3.2, c=0.25)
    g.ring(o, "Accent", 2.6, 3.0, 4.66, 4.2, sides=8, c=0.08)
    for i in range(8):
        g.bolt(g.at(45 * i, 4.2, 2.45), g.out(45 * i), 0.24)
        g.bolt(g.at(45 * i, 3.98, -2.9), g.out(45 * i), 0.22)
    for a in (90, 270):
        g.plate(a, 3.3, -2.5, 2.2, 3.0, "Primary", 0.65)
    for a in (45, 135, 225, 315):
        f = g.face(a, 3.4, -0.15)
        m.slab("Hardware", f, box(-1.05, -2.3, 1.05, 2.3, 0.35), 0.35, 0.1)
        for i in (-1, 0, 1):
            m.slab("Detail", f @ Matrix.Translation((0, i * 1.3, 0.28)), box(-0.8, -0.32, 0.8, 0.32, 0.1), 0.22, 0.06)
        for i in range(5):
            o.slab("Hardware", f @ Matrix.Translation((0, -1.95 + i * 0.97, 0.3)), box(-0.8, -0.09, 0.8, 0.09, 0.03), 0.3, 0.03)
        for v in (-2.0, 2.0):
            for u in (-0.65, 0.65):
                g.bolt(f @ V((u, v, 0.35)), g.out(a), 0.2)
    g.bearings(3.2)

    # ---- the receiver between the drums: a black core, green war plates above and below
    case(k, "Hardware", [(-13.0, 2.75, -3.3, 3.3), (-3.2, 2.75, -3.3, 3.3)], corner=0.8)
    for s in (-1, 1):
        a = 90 if s > 0 else 270
        for y0, y1 in ((-12.9, -8.55), (-8.05, -3.6)):
            g.plate(a, 3.15, y0, y1, 4.5, "Primary", 0.75, "Accent")
            m.slab("Hardware", g.face(a, 3.85, (y0 + y1) / 2), box(-1.25, -1.2, 1.25, 1.2, 0.5), 0.16, 0.04)
        for y in (-8.3,):
            g.rod(k, "Detail", (-2.6, y, s * 3.55), (2.6, y, s * 3.55), 0.4, 8)
            for x in (-1.3, 1.3):
                spun(o, "Accent", (x - 0.25, y, s * 3.55), (x + 0.25, y, s * 3.55), [(0, 0.55), (1, 0.55)], 14)
        for x in (-1.9, 1.9):
            pts = [(x, -12.6, s * 4.0), (x, -11.0, s * 4.45), (x, -5.4, s * 4.45), (x, -3.4, s * 3.9)]
            pipe(o, "Hardware", pts, 0.28, 8, 3)
            for y in (-10.6, -8.3, -6.0):
                spun(o, "Accent", (x, y - 0.2, s * 4.45), (x, y + 0.2, s * 4.45), [(0, 0.42), (1, 0.42)], 12)

    # ---- the back: a breech block with a burning ring and a wheel lock
    g.ring(k, "Primary", -13.6, -12.6, 4.1, 1.5, c=0.35)
    g.ring(k, "Accent", -13.8, -13.5, 3.45, 2.7, c=0.08)
    g.ring(k, "Glow", -13.7, -13.5, 2.55, 1.8, sides=14, c=0.04, turn=0)
    g.lathe(k, "Hardware", [(-13.8, 1.6), (-13.5, 1.85), (-12.7, 1.85)], 14)
    g.lathe(k, "Accent", [(-14.0, 0.65), (-13.75, 0.8)], 6)
    for i in range(3):
        a = 90 + 120 * i
        m.slab("Detail", face(g.at(a, 1.2, -13.77), tuple(g.out(a + 90)), tuple(g.out(a)), (0, -1, 0)), box(-0.26, -0.8, 0.26, 1.05, 0.12), 0.22, 0.06)
    for i in range(8):
        g.bolt(g.at(45 * i + 22.5, 3.1, -13.84), (0, -1, 0), 0.26)
        g.bolt(g.at(45 * i, 3.68, -13.65), (0, -1, 0), 0.2, "Accent")

    # ---- chains from the collar to the mouth, and fine rivets
    for a in (68, 112, 248, 292):
        g.chain([g.at(a, 4.5, 3.2), g.at(a, 5.2, 6.4), g.at(a, 4.8, 9.7)], ch="Detail")
        for y in (3.0, 9.8):
            spun(o, "Accent", g.at(a, 3.9, y), g.at(a, 4.85, y), [(0, 0.35), (0.7, 0.3), (0.75, 0.45), (1, 0.4)], 8)
    for y in (-2.4, 2.1):
        o.loop("Detail", [g.at(360 * i / 32, 3.85, y) for i in range(32)], 0.14, 6)


def build():
    g = Gun("WarlordLauncher3", PAINTS, 0.0)
    beast(g)
    for s in (-1, 1):
        drum(g, s)
    return g.b
