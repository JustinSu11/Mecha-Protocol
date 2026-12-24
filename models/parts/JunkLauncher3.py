"""Sewer Pipe: a scrapyard bazooka made of a yellow sewer pipe with a bolted double flange as its mouth, so wide that the loaded
grenade shows in it, three grenades lying across the breech and two truck springs that take the kick.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, strap
from parts.JunkLauncher import E, Gun

GRADE = "Junk"
MUZZLE = (0, 13.9, -1.0)
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a"}
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 9000


def build():
    g = Gun("JunkLauncher3", -1.0)
    p, k, z = g.p, g.k, g.z

    # ---- the dark inside of the pipe
    g.lathe("Hardware", [(-5.4, 3.5), (-4.8, 4.05), (3.0, 4.05), (4.6, 3.9)], 14)

    # ---- the sewer pipe: old yellow walls, torn, with one plate gone on top over dark ribs
    for j, (a0, a1) in enumerate(((112, 232), (232, 352), (352, 430))):
        g.sheet("Accent", a0, a1 - 1.5, -4.8, 2.2, 4.42, 60 + j, jag=0.1, cell=2.2)
    for y in (-3.9, -2.4, -0.9):
        g.arc("Detail", [(y - 0.3, 3.95), (y - 0.3, 4.4), (y + 0.3, 4.4), (y + 0.3, 3.95)], 66, 116, 3)
    g.sheet("Accent", 70, 110.5, 0.2, 2.2, 4.42, 64, jag=0.3, cell=1.4)
    for j, a in enumerate((20, 140, 260)):
        g.sheet("Accent", a + 60, a + 178.5, 4.4, 9.4, 4.4, 70 + j, jag=0.08, cell=2.2)

    # ---- torn sheets welded crookedly over the yellow
    for ch, a0, a1, y0, y1, r, seed, holes in (
        ("Primary", 104, 160, -4.4, 0.6, 4.72, 41, ((0.5, 0.55, 0.15),)),
        ("Secondary", 24, 82, -2.2, 1.4, 4.74, 42, ((0.45, 0.5, 0.17),)),
        ("Primary", 16, 60, -4.6, -1.7, 4.7, 43, ()),
        ("Secondary", 282, 336, -3.4, 0.8, 4.72, 44, ((0.5, 0.5, 0.15),)),
        ("Primary", 196, 250, -3.8, 0.4, 4.72, 45, ()),
        ("Primary", 58, 100, 5.8, 9.0, 4.68, 46, ()),
        ("Secondary", 180, 226, 5.2, 8.8, 4.68, 47, ((0.5, 0.5, 0.16),)),
    ):
        g.sheet(ch, a0, a1, y0, y1, r, seed, holes, jag=0.28, cell=1.8, fine=1.2)
        if seed % 2:
            g.weld([g.at(a0 + 5 + 2 * (i % 2), y0 + 0.4 + i * (y1 - y0 - 0.8) / 3, r + 0.16) for i in range(4)], 0.2)
    g.bolt(g.at(150, -3.6, 4.85), E(150), 0.4)
    g.bolt(g.at(32, 0.6, 4.87), E(32), 0.4)

    # ---- the coupling in the middle: a blue band between two dark clamps with bolts
    g.hoop("Secondary", 1.8, 4.6, 4.85, 4.0, 0.3, 16)
    for y in (1.3, 4.5):
        g.hoop("Hardware", y, y + 0.6, 5.05, 4.2, 0.15, 14)
    g.rivets(3.2, 4.85, range(11, 360, 90), 0.42)
    g.seam(-4.7, 4.55, 0, 359, 0.3)
    g.sheet("Primary", 52, 108, 2.0, 4.3, 5.02, 48, jag=0.3, cell=1.6)  # a torn patch and wire on the blue band
    g.sheet("Primary", 232, 276, 2.2, 4.4, 5.02, 49, jag=0.3, cell=1.6)


    # ---- wire wound round the pipe, and bent flat iron over its front half
    g.wire(5.4, 6.0, 4.72, 1, 0.22)
    for a in (105, 345):
        strap(p, [g.at(a, 4.6, 5.0), g.at(a + 3, 6.4, 5.0), g.at(a + 5, 7.8, 4.95), g.at(a + 6, 9.2, 4.6)], 0.9, E(a).cross(V((0, 1, 0))), "Hardware", 0.36)
        g.bolt(g.at(a + 4, 7.1, 5.2), E(a + 4), 0.4, "Accent")

    # ---- the flange: two thick rusty rings, the front one bitten, long bolts right through (one gone, one wrong)
    g.arc("Primary", [(9.0, 3.9), (9.0, 5.25), (9.4, 5.65), (10.8, 5.65), (10.8, 3.9)], n=24, jit=0.12, seed=3, out=lambda a: 0.9 if 5 < a < 35 else 0)
    g.ring("Hardware", [(10.8, 3.7), (10.8, 4.6), (11.6, 4.6), (11.6, 3.7)], 14)
    bite = lambda a: 1.8 if 36 < a < 68 else (0.8 if 25 < a < 80 else 0)
    g.arc("Primary", [(11.6, 3.75), (11.6, 5.65), (13.0, 5.65), (13.4, 5.25), (13.4, 3.75)], n=24, jit=0.1, seed=4, out=bite)
    g.ring("Detail", [(13.28, 3.7), (13.28, 4.25), (13.95, 4.15), (13.95, 3.75)], 14)
    for a in (22, 112, 157, 202, 247, 292, 337):  # the one at 67 is gone
        big = 1.45 if a == 337 else 1.0
        x, h = math.cos(math.radians(a)) * 4.95, z + math.sin(math.radians(a)) * 4.95
        g.lathe("Detail", [(8.6, 0.36), (13.6, 0.36)], 6, x, h, p)
        g.lathe("Hardware", [(8.45, 0.55), (9.05, 0.55)], 6, x, h, p)
        g.lathe("Accent" if a != 337 else "Detail", [(13.35, 0.62 * big), (13.85, 0.62 * big), (13.95, 0.45 * big)], 6, x, h, p)
    for a in (88, 222):  # weld beads across both rings
        g.weld([g.at(a + 2.5 * math.sin(i * 2.4), 9.3 + i * 0.66, 5.68) for i in range(7)], 0.27)
    g.wire(10.9, 11.5, 5.32, 2, 0.17)  # wire in the gap
    for a, ch, y, turn in ((100, "Secondary", 12.2, 0.3), (228, "Accent", 10.2, -0.25)):  # crooked patches over the rim
        g.patch(ch, a, y, 5.72, 2.4, 1.9, turn, int(a))
    g.k.bent("Hardware", [g.at(178, 9.2, 5.7), g.at(180, 10.4, 6.0), g.at(184, 12.2, 5.9), g.at(186, 13.3, 5.6)], [1.0] * 4, 0.34, (0, 0, 1))
    g.bolt(g.at(181, 11.2, 6.1), E(181), 0.4, "Accent")
    for a in (0, 90, 180, 270):  # weld-on ears that hold the flange to the pipe
        n = E(a)
        f = face(g.at(a, 8.0, 4.4), (0, 1, 0), n, V((0, 1, 0)).cross(n))
        p.slab("Secondary", f @ Matrix.Translation((0, 0, -0.25)), [(-1.9, -0.1), (1.1, -0.1), (1.1, 1.2), (0.4, 1.2)], 0.5, 0.1)

    # ---- the bore is so wide that the loaded grenade looks out of it
    g.lathe("Hardware", [(4.6, 3.9), (5.2, 3.9)], 14)
    g.grenade((0, 6.4, z), (0, 13.7, z), 2.7, "Secondary", "Accent", band=False)
    g.ring("Hardware", [(5.2, 3.6), (5.2, 3.82), (13.3, 3.82), (13.3, 3.6)], 14)

    # ---- the breech: a blue sleeve of sheet metal round a dark core, a rusty lid and a knob
    g.lathe("Hardware", [(-11.6, 2.9), (-11.0, 3.35), (-5.2, 3.35)], 14)
    for j, a in enumerate((45, 165, 285)):
        g.sheet("Secondary", a, a + 114, -11.2, -5.6, 3.6, 80 + j, jag=0.14, cell=1.8)
    for ch, a0, a1, seed in (("Primary", 62, 118, 85), ("Accent", 196, 238, 86), ("Primary", 300, 345, 87)):  # torn patches
        g.sheet(ch, a0, a1, -10.4, -6.4, 3.92, seed, jag=0.3, cell=1.8)
    g.hoop("Hardware", -6.1, -4.7, 4.7, 3.2, 0.3, 14)
    g.hoop("Accent", -11.6, -10.6, 4.0, 3.0, 0.25, 14)
    g.rivets(-5.4, 4.65, range(0, 360, 90), 0.4)
    g.lathe("Primary", [(-12.0, 2.6), (-11.5, 3.45)], 14)
    g.lathe("Hardware", [(-13.95, 1.9), (-13.3, 2.0), (-13.15, 1.1), (-12.6, 1.1), (-12.4, 1.7), (-12.0, 1.7)], 12)
    g.ring("Detail", [(-13.1, 1.0), (-13.1, 1.45), (-12.65, 1.45), (-12.65, 1.0)], 12, p)
    for a in (45, 135, 225, 315):
        g.bolt(g.at(a, -12.1, 2.7), (0, -1, 0), 0.4, "Accent")

    g.bearing(4.35, "Detail")

    # ---- two truck springs along the breech, each on a rod between a heel and a lug on the clamp
    sz = z - 1.9
    for s, ch in ((1, "Detail"), (-1, "Detail")):
        x = s * 5.0
        g.lathe("Hardware", [(-12.3, 0.5), (-5.6, 0.5)], 6, x, sz)
        coil(k, ch, (x, -11.6, sz), (x, -6.4, sz), 1.02, 4, 0.34, 4, 8)
        for y0, y1 in ((-12.6, -11.5), (-6.4, -5.3)):
            g.lathe("Primary" if y0 < -9 else "Accent", [(y0, 1.0), (y0 + 0.2, 1.4), (y1 - 0.2, 1.4), (y1, 1.0)], 14, x, sz)
        p.slab("Hardware", face((s * 2.8, -12.05, sz), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-0.6, -0.8, 0.6, 0.8, 0.2), 1.6, 0.15)
        p.slab("Hardware", face((s * 3.4, -5.6, sz), (0, 1, 0), (0, 0, 1), (s, 0, 0)), box(-0.55, -0.8, 0.55, 0.8, 0.2), 1.0, 0.15)
        g.bolt((x + s * 1.4, -12.05, sz), (s, 0, 0), 0.4, "Accent")

    # ---- the feed: three fat grenades lying across the breech in a cradle of bent flat iron
    ys = (-10.4, -8.1, -5.8)
    gz = z + 5.45
    for x in (-1.7, 1.7):
        p.slab("Hardware", frame((x, -8.1, z + 3.2), (1, 0, 0), (0, 1, 0)), box(-0.4, -4.2, 0.4, 4.2, 0.15), 1.0, 0.12)
        for y in (-12.05, -4.15):
            p.bent("Primary", [V((x, y, z + 3.6)), V((x, y, gz + 0.5))], [0.9] * 2, 0.4, (0, 1, 0))
    for i, y in enumerate(ys):
        a, b = (-3.4, y, gz), (3.4, y, gz)
        g.grenade(a, b, 1.2, "Accent" if i != 1 else "Secondary", "Primary", band=False)
    for x in (-1.2, 1.2):
        strap(p, [V((x, -12.05, gz - 0.2)), V((x, -10.4, gz + 1.45)), V((x, -8.1, gz + 1.38)), V((x, -5.8, gz + 1.45)), V((x, -4.15, gz - 0.2))], 0.6, (1, 0, 0), "Hardware", 0.34)
        for y in ys:
            g.bolt((x, y, gz + 1.45), (0, 0, 1), 0.38)

    # ---- underneath: an angle iron along the pipe, and a hose from the breech to the coupling
    strap(p, [g.at(270, -4.6, 4.75), g.at(270, -2.0, 5.15), g.at(268, 0.6, 5.05), g.at(268, 2.0, 5.0)], 1.3, (1, 0, 0), "Primary", 0.4)
    for y in (-2.0, 0.4):  # two thick studs that reach the block's lower face, so it sits flat when mounted on top
        for ch, r0, r1, wide in (("Hardware", 5.2, 5.72, 0.75), ("Accent", 5.66, 6.0, 0.46)):
            spun(p, ch, g.at(270, y, r0), g.at(270, y, r1), [(0, wide), (1, wide * 0.85)], 6)
    pts = [g.at(238, -7.0, 3.6), g.at(236, -5.8, 5.3), g.at(234, -2.0, 5.3), g.at(236, 1.6, 5.0)]
    pipe(p, "Hardware", pts, 0.36, 6, 3)
    g.clamp(-3.6, 0.58, g.at(234, -3.6, 5.34).x, g.at(234, -3.6, 5.34).z, 0.7, "Detail")
    for at, to in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        spun(p, "Accent", at - (to - at).normalized() * 0.08, at + (to - at).normalized() * 0.9, [(0, 0.65), (0.7, 0.65), (1, 0.4)], 6)
    return g.b
