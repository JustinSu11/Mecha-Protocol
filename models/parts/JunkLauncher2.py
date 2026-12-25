"""Oil Drums: a scrapyard bazooka of three old oil drums welded end to end, with a fat yellow mouth ring and three grenades
standing in a scrap rack on each side.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

import math

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, flat_, strap, torn
from parts.JunkLauncher import E, Gun

GRADE = "Junk"
MUZZLE = (0, 13.9, 0.8)
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a"}
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9000


def blot(g, a, y, r, w, h):
    """A ragged rust blot bent round the tube, w studs round and h studs along."""
    bm = g.p.mesh["Primary"]
    o = bm.verts.new(g.at(a, y, r + 0.06))
    rim = []
    for i, k in enumerate((1.0, 0.6, 0.95, 1.1, 0.65, 0.9, 1.05, 0.55, 1.0, 0.8)):
        t = i / 10 * math.tau
        rim.append(bm.verts.new(g.at(a + math.degrees(math.cos(t) * w * k / r), y + math.sin(t) * h * k, r)))
    for i in range(10):
        f = bm.faces.new([o, rim[i], rim[(i + 1) % 10]])
        f.normal_update()
        if f.normal.dot(o.co - V((0, o.co.y, g.z))) < 0:
            f.normal_flip()


def build():
    g = Gun("JunkLauncher2", 0.8)
    p, k, z = g.p, g.k, g.z

    # ---- the dark inside of the drums, open at the mouth
    g.lathe("Hardware", [(-12.4, 3.3), (-12.0, 3.4), (5.0, 3.25), (5.4, 2.6)], 14)

    # ---- three drums: torn walls, a rim at each end, one plate gone from the outer two, broken ribs
    drums = ((-12.6, -4.6, "Secondary", 3.9), (-3.8, 3.6, "Primary", 3.8), (4.4, 11.6, "Secondary", 3.7))
    gone = {0: (60, 120), 2: (95, 150)}  # where a plate is missing
    for i, (y0, y1, ch, r) in enumerate(drums):
        a0, a1 = gone.get(i, (75, 75))
        wide = (360 - (a1 - a0)) / 3
        for j in range(3):
            a = a1 + wide * j
            g.sheet(ch, a, a + wide - 1.5, y0 + 0.3, y1 - 0.3, r, 40 + i * 3 + j, holes=[(0.55, 0.5, 0.12)] if j == 1 else (), jag=0.2, cell=2.6, fine=1.45)
        if i in gone:  # dark ribs in the gap
            for t in (0.25, 0.5, 0.75):
                y = y0 + (y1 - y0) * t
                g.arc("Detail", [(y - 0.28, 3.2), (y - 0.28, r), (y + 0.28, r), (y + 0.28, 3.2)], a0 - 4, a1 + 4, 4)
        third = (y1 - y0) / 3
        for n, y in enumerate((y0 + third, y0 + 2 * third)):
            start = a1 + 25 + 140 * n
            g.arc(ch, [(y - 0.32, r - 0.2), (y - 0.3, r + 0.42), (y + 0.3, r + 0.42), (y + 0.32, r - 0.2)], start, start + 270 - (a1 - a0), 10, 0.1, n)
        for y in (y0, y1 - 0.6):
            if y < y1 - 1 or i == 2:
                g.hoop("Hardware" if i != 1 else "Accent", y, y + 0.6, r + 0.42, r - 0.5, 0.15, 12 if i != 1 else 14)
            else:
                g.arc("Hardware" if i != 1 else "Accent", [(y, r - 0.5), (y, r + 0.42), (y + 0.6, r + 0.42), (y + 0.6, r - 0.5)], 0, 360, 12 if i != 1 else 14)

    # ---- torn sheets welded crookedly over the ribs, top, bottom and between
    for ch, a0, a1, y0, y1, r, seed, holes in (
        ("Primary", 20, 82, -11.6, -6.4, 4.52, 51, ((0.45, 0.55, 0.15),)),
        ("Accent", 125, 180, -10.4, -5.4, 4.54, 52, ()),
        ("Primary", 242, 310, -11.4, -6.0, 4.52, 53, ((0.6, 0.4, 0.14),)),
        ("Secondary", 58, 122, -2.8, 2.0, 4.42, 54, ((0.5, 0.45, 0.15),)),
        ("Accent", 250, 305, -2.2, 2.8, 4.44, 55, ()),
        ("Primary", 30, 88, 5.0, 10.4, 4.32, 56, ((0.5, 0.6, 0.15),)),
        ("Accent", 152, 205, 6.0, 10.8, 4.34, 57, ()),
        ("Primary", 245, 318, 5.4, 10.0, 4.32, 58, ((0.4, 0.5, 0.14),)),
        ("Accent", 334, 374, 5.4, 8.8, 4.3, 59, ()),
    ):
        if seed == 57:  # the front yellow sheet is torn open over dark ribs
            g.sheet(ch, a0, a1, y0, y1, r, seed, ((0.5, 0.5, 0.17),), jag=0.55, cell=1.3, fine=0.95)
            g.arc("Hardware", [(y0 + 0.9, 3.7), (y0 + 0.9, 4.03), (y1 - 0.9, 4.03), (y1 - 0.9, 3.7)], a0 + 9, a1 - 9, 3)
            for y in (y0 + 1.85, y1 - 1.85):
                g.arc("Detail", [(y - 0.2, 3.95), (y - 0.2, 4.25), (y + 0.2, 4.25), (y + 0.2, 3.95)], a0 + 9, a1 - 9, 3)
        else:
            g.sheet(ch, a0, a1, y0, y1, r, seed, holes, jag=0.6 if seed == 52 else 0.26, cell=2.0, fine=1.25)
        if seed == 52:  # the back one has a big rust blot
            blot(g, (a0 + a1) / 2 + 3, (y0 + y1) / 2 - 0.2, r + 0.5, 1.45, 1.75)
        if seed in (52, 57):  # bolts at three corners
            for a, y in ((a0 + 11, y0 + 0.9), (a1 - 11, y0 + 1.0), (a1 - 12, y1 - 0.9)):
                g.bolt(g.at(a, y, r + 0.3), E(a), 0.36, "Hardware")
        g.weld([g.at(a0 + 5 + 2 * (i % 2), y0 + 0.5 + i * (y1 - y0 - 1) / 3, r + 0.16) for i in range(4)], 0.2)

    # ---- the fat uneven weld beads that join the drums, over a collar, and wire round the front joint
    for y, r in ((-4.2, 3.75), (4.0, 3.65)):
        g.hoop("Hardware", y - 0.55, y + 0.55, r - 0.45, 3.0, 0.15, 12)
        g.seam(y, r - 0.18, 0, 360 - 1, 0.42) if y < 0 else None
    g.wire(3.35, 4.65, 4.42, 2, 0.2)

    for a, y, r in ((100, -7.6, 4.0), (138, 8.6, 3.8)):  # bungs: a screw cap on a collar
        spun(p, "Hardware", g.at(a, y, r - 0.6), g.at(a, y, r + 0.25), [(0, 0.95), (0.6, 0.95), (1, 0.8)], 10)
        spun(p, "Accent", g.at(a, y, r + 0.2), g.at(a, y, r + 0.65), [(0, 0.6), (0.6, 0.6), (1, 0.4)], 6)
    g.rivets(-11.9, 4.1, (80, 200, 320))
    g.rivets(10.9, 3.9, (100, 260))

    # ---- angle irons welded over the joints, top and bottom
    for a, ch, joint in ((90, "Hardware", ((-4.2, 3.75),)), (270, "Hardware", ((4.0, 3.65),)), (200, "Detail", ((4.0, 3.65),))):
        for y, r in joint:
            strap(p, [g.at(a, y - 2.5, r + 0.45), g.at(a, y - 1.0, r + 0.55), g.at(a + 3, y + 1.0, r + 0.52), g.at(a + 4, y + 2.5, r + 0.35)], 1.1, E(a).cross(V((0, 1, 0))), ch, 0.36)
            for t in (-1.0,):
                g.bolt(g.at(a + 1.5 + t * 1.5, y + t, r + 0.7), E(a), 0.36, "Accent")

    # ---- an old hose from the middle drum to the front one
    pts = [g.at(48, -2.2, 3.7), g.at(52, -0.8, 4.7), g.at(60, 2.4, 4.85), g.at(58, 5.6, 4.6), g.at(52, 6.8, 3.6)]
    pipe(p, "Hardware", pts, 0.34, 6, 3)
    for at, to in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        spun(p, "Detail", at, at + (to - at).normalized() * 0.8, [(0, 0.65), (0.7, 0.65), (1, 0.4)], 6)
    g.clamp(1.2, 0.55, g.at(57, 1.2, 4.83).x, g.at(57, 1.2, 4.83).z, 0.7, "Detail")

    # ---- the mouth: a dented iron ring with torn collars of three colors, one piece gone, a strap over the rim
    g.arc("Hardware", [(11.3, 3.2), (11.3, 3.95), (11.8, 4.2), (13.3, 4.2), (13.7, 3.95), (13.7, 3.1), (13.3, 3.0), (13.3, 3.2)], n=14, jit=0.18, seed=9)
    g.ring("Hardware", [(13.4, 3.05), (13.4, 3.1), (5.2, 2.75), (5.2, 2.6), (13.0, 2.8)], 14)
    for ch, a0, a1, y0, lift, seed in (("Accent", 62, 205, 11.2, 0.0, 61), ("Primary", 198, 292, 11.5, 0.16, 62), ("Accent", 284, 380, 11.1, 0.04, 63)):
        g.shell(ch, a0, a1, [(y0, 4.3 + lift), (12.4, 4.45 + lift), (13.7, 4.3 + lift)], seed, jag=0.22, cell=1.35)
    for ch, a0, a1, seed in (("Accent", 75, 170, 1), ("Primary", 205, 262, 2), ("Accent", 300, 372, 3)):  # what is left of the ring's face
        g.arc(ch, [(13.45, 3.1), (13.5, 4.3), (13.95, 4.05), (13.9, 3.15)], a0, a1, 4, 0.3, seed)
    g.rivets(12.3, 4.62, (135, 230, 320), 0.42)
    g.k.bent("Detail", [g.at(132, 10.7, 4.0), g.at(130, 11.6, 4.85), g.at(127, 13.5, 4.75), g.at(125, 13.8, 3.5)], [1.0] * 4, 0.34, E(130).cross(V((0, 1, 0))))
    g.bolt(g.at(129, 12.4, 4.95), E(129), 0.45)

    # ---- the back: a drum lid with a hub, a bent cross of flat iron and two caps
    g.lathe("Primary", [(-12.9, 3.5), (-12.3, 3.9)], 14)
    g.ring("Accent", [(-13.15, 2.9), (-13.15, 3.55), (-12.8, 3.55), (-12.8, 2.9)], 14, p)
    g.lathe("Hardware", [(-13.95, 1.0), (-13.6, 1.5), (-13.2, 1.5), (-13.0, 1.2), (-12.8, 1.9)], 12)
    for a, ch in ((35, "Hardware"), (145, "Detail"), (215, "Hardware"), (325, "Detail")):
        p.bent(ch, [g.at(a, -13.5, 1.2), g.at(a, -13.3, 3.0), g.at(a, -12.4, 4.4), g.at(a, -11.2, 4.35)], [0.9] * 4, 0.34, V((0, 1, 0)).cross(E(a)))
        g.bolt(g.at(a, -13.4, 2.7), (0, -1, 0))
    for a in (90, 270):
        spun(p, "Accent", g.at(a, -12.8, 2.4), g.at(a, -13.6, 2.4), [(0, 0.8), (0.6, 0.8), (1, 0.55)], 6)

    g.bearing(4.0)

    # ---- on each side a scrap rack that hangs below the drums, with three fat grenades standing in it
    ys = (-10.9, -8.5, -6.1)
    for s in (1, -1):
        own = "Primary" if s > 0 else "Accent"
        other = "Accent" if s > 0 else "Primary"
        for y in ys:
            g.grenade((s * 5.45, y, z - 6.8), (s * 5.45, y, z - 0.2), 1.14, "Accent", "Primary", band=False)
        # the back plate from the drum down, the holed tray below, a bent rail in front of the grenades
        for y in (-11.3, -5.7):  # two hanger irons, and two braces that cross between them
            p.slab("Hardware", face((s * 3.5, y, z - 2.3), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-0.45, -5.0, 0.45, 3.9, 0.15), 0.6, 0.1)
        for h, t, ch in ((-5.9, 1.3, "Detail"), (-3.9, -1.3, "Hardware")):
            p.bent(ch, [V((s * 3.85, -11.3, z + h - t / 2)), V((s * 3.85, -5.7, z + h + t / 2))], [0.6] * 2, 0.3, (0, 0, 1))
        torn(p, own, flat_(frame((s * 5.2, -8.5, z - 7.1), (1, 0, 0), (0, 1, 0)), 3.4, 7.8), 3, 6, 0.55, holes=[(0.55, 0.36, 0.11)], jag=0.2, seed=64 + s)
        for y in (-10.2, -6.3):  # cross ribs under the tray
            p.slab("Hardware", frame((s * 5.0, y, z - 7.75), (1, 0, 0), (0, 1, 0)), box(-1.8, -0.35, 1.8, 0.35, 0.1), 0.45, 0.1)
        p.slab(other, frame((s * 5.4, -8.3, z - 7.62), (1, 0.25, 0), (-0.25, 1, 0)), box(-1.2, -1.1, 1.2, 1.1, 0.2), 0.3, 0.08)
        g.bolt((s * 4.6, -8.9, z - 7.7), (0, 0, -1), 0.34)
        for y, h in ((-12.35, 0.0), (-4.65, 0.2)):
            p.bent("Hardware", [V((s * 3.6, y, z + 1.4 + h)), V((s * 5.6, y, z + 0.5 + h)), V((s * 6.55, y, z - 2.6)), V((s * 6.4, y, z - 7.2))], [0.75] * 4, 0.4, (0, 1, 0))
        strap(p, [V((s * 6.55, -12.5, z - 3.9)), V((s * 6.75, -9.7, z - 4.2)), V((s * 6.7, -7.0, z - 3.8)), V((s * 6.55, -4.5, z - 4.0))], 0.95, (0, 0, 1), "Hardware", 0.34)
        for y in ys:
            g.bolt((s * 6.85, y, z - 4.0), (s, 0, 0), 0.36, "Accent")
        g.bolt((s * 6.6, -8.5, z - 6.95), (s, 0, 0), 0.34)
    return g.b
