"""Wedge Gun: a shotgun with a low faceted wedge body, one long slim barrel, two tube magazines side by side and a box pump.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY (flickr), pierced heat shield, photo by Laineema, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V
from parts.MilitaryLauncher2 import MESHES, PAINTS, Gear

GRADE = "Military"
MUZZLE = (0, 11.9, 1.6)
PLAIN = 9000

Z = 1.6  # the bore
TZ = -0.95  # the two tube magazines
TX = 1.15
UP = (0, 0, 1)
DOWN = (0, 0, -1)


def cross(y, w, lo, hi, c=0.6):
    """An eight-sided cut through a box at y."""
    return [(x, y, z) for x, z in ((-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c))]


def round_(p, ch, y0, y1, r, x, z, sides=12):
    p.loft(ch, FLAT, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y in (y0, y1)], True)


def build():
    b = Remake("MilitaryScattergun2", (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    p = b.node("keep", soft=0)
    g = Gear(p, Z)

    # ---- the long slim barrel, its sleeves and the faceted muzzle brake
    g.lathe("Hardware", [(0.0, 0.92), (9.8, 0.92)], 14)
    for y in (1.2, 4.6):
        g.ring("Detail", y, y + 0.5, 0.85, 1.22, 0.1, 14)
    g.lathe("Secondary", [(8.0, 1.12), (8.15, 1.3), (9.0, 1.3), (9.15, 1.12)], 12)
    tube(p, "Primary", [(9.5, 0.85), (9.5, 1.3), (9.9, 1.62), (11.4, 1.62), (11.75, 1.35), (11.75, 0.75)], 8, Matrix.Translation((0, 0, Z)))
    tube(p, "Hardware", [(11.7, 1.15), (11.9, 1.05), (11.9, 0.62), (11.0, 0.62), (11.0, 0.9), (11.7, 0.9)], 14, Matrix.Translation((0, 0, Z)))
    g.ring("Accent", 9.55, 9.85, 1.2, 1.55, 0.06, 12)
    c8 = 1.62 * math.cos(math.pi / 8)
    for a in (0, 90, 180, 270):
        n = V(math.cos(math.radians(a + 22.5 * 0)), 0, math.sin(math.radians(a)))
        f = FR(n * c8 + V(0, 10.65, Z), n, (0, 1, 0))
        for v in (-0.38, 0.38):
            p.slab("Hardware", f @ Matrix.Translation((0, v, -0.05)), box(-0.45, -0.22, 0.45, 0.22, 0.12), 0.2, 0.05)
    # the flat rib on posts, with the bead at its end
    p.slab("Secondary", FR((0, 4.6, Z + 1.45), UP, (0, 1, 0)), box(-0.42, -4.1, 0.42, 4.1, 0.15), 0.3, 0.08)
    for y in (0.8, 2.3, 3.8, 5.3, 6.8):
        p.slab("Hardware", FR((0, y, Z + 0.7), UP, (0, 1, 0)), box(-0.3, -0.25, 0.3, 0.25), 0.85, 0.06)
    for y in (1.6, 3.1, 4.6, 6.1, 7.6):
        p.slab("Detail", FR((0, y, Z + 1.7), UP, (0, 1, 0)), box(-0.3, -0.22, 0.3, 0.22, 0.08), 0.18, 0.04)
    spun(p, "Accent", (0, 8.45, Z + 1.2), (0, 8.45, Z + 2.25), [(0, 0.3), (0.75, 0.3), (1, 0.16)], 8)

    # ---- the two tube magazines, side by side, with their caps
    for x in (-TX, TX):
        round_(p, "Hardware", 0.0, 9.3, 0.93, x, TZ, 14)
        round_(p, "Detail", 1.4, 1.85, 1.05, x, TZ, 14)
        g.lathe("Secondary", [(9.2, 1.08), (9.85, 1.08), (10.1, 0.8)], 14, x, TZ)
        g.lathe("Accent", [(9.4, 1.17), (9.65, 1.17)], 14, x, TZ)
        g.lathe("Detail", [(10.05, 0.45), (10.55, 0.45), (10.65, 0.3)], 8, x, TZ)
    # the clamp that ties both tubes to the barrel
    p.loft("Primary", FLAT, [cross(y, 2.35, TZ - 1.2, TZ + 1.15, 0.6) for y in (8.1, 9.0)])
    p.loft("Primary", FLAT, [cross(y, 0.75, 0.0, Z - 0.6, 0.2) for y in (8.15, 8.95)])
    for x in (-1, 1):
        g.bolt((x * 2.35, 8.55, TZ), (x, 0, 0), 0.3)
        g.bolt((x * 1.2, 8.55, TZ - 1.2), DOWN, 0.28)

    # ---- the pump: a flat-sided olive box round both tubes, ribbed, with two action bars
    p.loft("Primary", FLAT, [cross(2.1, 2.05, -2.35, -0.1, 0.55), cross(2.5, 2.4, -2.75, 0.15, 0.7), cross(5.7, 2.4, -2.75, 0.15, 0.7), cross(6.1, 2.05, -2.35, -0.1, 0.55)])
    for i in range(4):
        y = 2.85 + i * 0.78
        for x in (-1, 1):
            p.slab("Secondary", FR((x * 2.35, y, -1.3), (x, 0, 0), UP), box(-0.24, -0.85, 0.24, 0.85, 0.12), 0.35, 0.1)
        p.slab("Secondary", FR((0, y, -2.7), DOWN, (0, 1, 0)), box(-1.55, -0.24, 1.55, 0.24, 0.12), 0.35, 0.1)
    for x in (-1, 1):
        p.slab("Detail", FR((x * 1.95, 0.8, -0.1), (x, 0, 0), UP), box(-1.6, -0.22, 1.6, 0.22, 0.08), 0.32, 0.07)
        g.bolt((x * 2.4, 4.1, -0.45), (x, 0, 0), 0.24)
    # an accent band and a collar on each tube in front of the pump
    for x in (-TX, TX):
        round_(p, "Accent", 6.55, 6.85, 1.03, x, TZ, 14)
        round_(p, "Secondary", 7.2, 7.75, 1.08, x, TZ, 14)

    # ---- the trunnion between wedge and barrel, which carries the bearings
    p.loft("Secondary", FLAT, [cross(y, w, lo, hi, 0.8) for y, w, lo, hi in ((-2.5, 2.3, -2.4, 3.2), (-2.1, 2.6, -2.6, 3.45), (0.3, 2.6, -2.6, 3.0), (1.0, 2.2, -2.2, 2.6))])
    p.slab("Primary", FR((0, -0.9, 3.15), (0, 0.2, 1), (0, 1, 0)), box(-1.5, -1.0, 1.5, 1.0, 0.3), 0.35, 0.1)
    p.slab("Primary", FR((0, -0.9, -2.55), DOWN, (0, 1, 0)), box(-1.5, -1.1, 1.5, 1.1, 0.3), 0.35, 0.1)
    for x in (-1.1, 1.1):
        g.bolt((x, -0.9, 3.5), UP, 0.27)
        g.bolt((x, -0.9, -2.9), DOWN, 0.27)
    g.bearings(half=6.0, inner=2.45, r=2.35, z=0.0)

    # ---- the wedge body: low at the back, rising to the trunnion
    p.loft("Primary", FLAT, [cross(y, w, lo, hi) for y, w, lo, hi in (
        (-11.6, 1.9, -1.9, 0.35), (-11.2, 2.35, -2.45, 0.95), (-6.6, 2.35, -2.55, 3.1), (-3.0, 2.35, -2.55, 3.5), (-2.3, 2.1, -2.3, 3.2))])
    # back plate with four bolts, its slots standing proud of it
    p.slab("Secondary", FR((0, -11.55, -0.75), (0, -1, 0), UP), box(-1.4, -0.9, 1.4, 0.9, 0.3), 0.25, 0.08)
    for x in (-1.08, 1.08):
        for z in (-1.3, -0.2):
            g.bolt((x, -11.8, z), (0, -1, 0), 0.24)
    for z in (-1.05, -0.45):
        p.slab("Hardware", FR((0, -11.75, z), (0, -1, 0), UP), box(-0.75, -0.2, 0.75, 0.2, 0.08), 0.23, 0.04)

    # the sloping face: a ribbed cover between two edge rails
    slope = V(0, 4.6, 2.15).normalized()
    out = V(0, -slope.z, slope.y)
    s0 = V(0, -8.9, 2.03)
    f = FR(s0, out, slope)
    p.slab("Hardware", f, box(-1.55, -2.45, 1.55, 2.45, 0.35), 0.18, 0.05)
    p.slab("Secondary", f, box(-1.35, -2.25, 1.35, 2.25, 0.35), 0.38, 0.12)
    for i in range(4):
        p.slab("Hardware", f @ Matrix.Translation((0, -1.45 + i * 0.7, 0.34)), box(-0.8, -0.2, 0.8, 0.2, 0.08), 0.14, 0.04)
    p.slab("Primary", f @ Matrix.Translation((0, 1.65, 0.3)), box(-0.9, -0.4, 0.9, 0.4, 0.12), 0.22, 0.07)
    for x in (-1, 1):
        for v in (-1.85, 1.85):
            g.bolt(f @ V(x * 1.05, v, 0.38), out, 0.24)
        g.latch(f @ Matrix.Translation((x * 1.75, 0.3, 0.02)), 0.7)

    # the flat top: a ribbed rail and two lifting eyes
    top = FR((0, -4.5, 3.36), (0, -0.11, 1), (0, 1, 0))
    p.slab("Secondary", top, box(-1.15, -1.75, 1.15, 1.75, 0.2), 0.3, 0.1)
    for i in range(4):
        p.slab("Hardware", top @ Matrix.Translation((0, -1.15 + i * 0.77, 0.25)), box(-0.95, -0.22, 0.95, 0.22), 0.28, 0.07)
    for x in (-1.45, 1.45):
        g.eye((x, -3.0, 3.25), UP, 0.6)

    for s in (-1, 1):
        flank = FR((s * 2.35, 0, 0), (s, 0, 0), UP)  # u runs along y (times s), v is up
        at = lambda y, z, h=0.0: flank @ Matrix.Translation((s * y, z, h))
        # ejection port with a shell in it
        p.slab("Hardware", at(-4.85, 1.75), box(-1.35, -0.65, 1.35, 0.65, 0.25), 0.18, 0.05)
        p.slab("Detail", at(-4.85, 2.55), box(-1.45, -0.15, 1.45, 0.15, 0.05), 0.34, 0.06)
        spun(p, "Accent", (s * 2.55, -5.75, 1.75), (s * 2.55, -4.5, 1.75), [(0, 0.42), (1, 0.42)], 10)
        spun(p, "Detail", (s * 2.55, -4.55, 1.75), (s * 2.55, -3.95, 1.75), [(0, 0.47), (1, 0.47)], 10)
        g.number(at(-3.45, 0.2), 0.06, 0.95)
        # three shells lying in open clips that step up the wedge: metal base at the back, bone case forward
        for y, z in ((-10.7, -1.45), (-7.6, -1.45), (-8.6, 0.25)):
            x = s * 2.9
            p.slab("Hardware", at(y + 1.4, z), box(-1.55, -0.82, 1.55, 0.82, 0.25), 0.2, 0.06)
            # a wide rimmed metal base, a bone case closed by a stepped crimp
            spun(p, "Detail", (x, y, z), (x, y + 0.95, z), [(0, 0.82), (0.2, 0.82), (0.24, 0.68), (1, 0.68)], 14)
            spun(p, "Accent", (x, y + 0.92, z), (x, y + 2.8, z), [(0, 0.66), (0.88, 0.66), (1, 0.52)], 14)
            spun(p, "Accent", (x, y + 2.76, z), (x, y + 2.96, z), [(0, 0.42), (1, 0.28)], 8)
            spun(p, "Hardware", (x, y - 0.05, z), (x, y + 0.02, z), [(0, 0.34), (1, 0.34)], 8)
            # the narrow clip over it, on two posts
            p.slab("Secondary", FR((s * 3.5, y + 1.75, z), (s, 0, 0), UP), box(-0.2, -0.86, 0.2, 0.86, 0.1), 0.24, 0.07)
            for dz in (-0.74, 0.74):
                p.slab("Secondary", FR((s * 2.5, y + 1.75, z + dz), (s, 0, 0), UP), box(-0.2, -0.13, 0.2, 0.13), 1.05, 0.04)
                g.bolt((s * 3.74, y + 1.75, z + dz * 0.8), (s, 0, 0), 0.16)
        # a skirt rail under the shells, and the tail lug
        p.slab("Secondary", at(-7.0, -2.3), box(-3.9, -0.2, 3.9, 0.2, 0.1), 0.35, 0.08)

    # ---- underneath: two loading gates, one for each tube, a shell half in one of them
    under = FR((0, -6.2, -2.52), DOWN, (0, 1, 0))
    p.slab("Secondary", under, box(-1.75, -3.3, 1.75, 3.3, 0.4), 0.3, 0.1)
    for x in (-0.75, 0.75):
        p.slab("Hardware", under @ Matrix.Translation((x, 0.5, 0.24)), box(-0.55, -1.9, 0.55, 1.9, 0.25), 0.14, 0.04)
        p.slab("Detail", under @ Matrix.Translation((x, -0.1, 0.34)), [(-0.4, -1.1), (0.4, -1.1), (0.22, 1.1), (-0.22, 1.1)], 0.22, 0.07)
    for x in (-1.3, 1.3):
        for y in (-9.0, -3.4):
            g.bolt((x, y, -2.82), DOWN, 0.24)
    p.slab("Primary", under @ Matrix.Translation((0, -2.35, 0.25)), box(-1.1, -0.45, 1.1, 0.45, 0.15), 0.25, 0.08)
    return b
