"""Cage Gun: a shotgun whose slim barrel runs inside four leaning guide rods, fed by a shell box that hangs under the receiver.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY (flickr), pierced heat shield, photo by Laineema, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V
from parts.MilitaryLauncher2 import MESHES, PAINTS, Gear
from parts.MilitaryScattergun2 import DOWN, UP, cross

GRADE = "Military"
MUZZLE = (0, 11.9, 1.0)
PLAIN = 9000

Z = 1.0  # the bore
C8 = math.cos(math.pi / 8)


def lean(y):
    """How far the four rods are from the bore at y: they lean in toward the tip."""
    return 2.6 - 1.1 * (y - 0.6) / 9.2


def build():
    b = Remake("MilitaryScattergun3", (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    p = b.node("keep", soft=0)
    g = Gear(p, Z)

    # ---- the bare barrel with its collars and the choke
    g.lathe("Hardware", [(0.6, 0.92), (10.4, 0.92)], 14)
    for y in (2.9, 6.9):
        g.ring("Detail", y, y + 0.5, 0.85, 1.2, 0.1, 14)
    g.lathe("Secondary", [(10.1, 1.0), (10.3, 1.3), (11.1, 1.3), (11.3, 1.1)], 12)
    g.ring("Accent", 10.55, 10.9, 1.2, 1.45, 0.06, 14)
    tube(p, "Hardware", [(11.25, 1.15), (11.75, 1.15), (11.9, 1.0), (11.9, 0.62), (11.0, 0.62), (11.0, 0.9)], 14, Matrix.Translation((0, 0, Z)))

    # ---- the cage: four bright rods that lean in, three faceted hoops with spokes to the barrel
    for a in (45, 135, 225, 315):
        n = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
        at = lambda y: n * lean(y) + V(0, y, Z)
        spun(p, "Detail", at(0.6), at(9.9), [(0, 0.36), (1, 0.36)], 10)
        for y in (2.55, 6.55):
            spun(p, "Secondary", at(y), at(y + 0.8), [(0, 0.46), (0.2, 0.56), (0.8, 0.56), (1, 0.46)], 10)
        spun(p, "Hardware", at(0.85), at(1.35), [(0, 0.62), (1, 0.62)], 8)
        spun(p, "Hardware", at(9.8), at(10.25), [(0, 0.52), (0.6, 0.52), (1, 0.3)], 8)
    for y0, y1 in ((4.5, 5.4), (8.8, 9.7)):
        r = lean((y0 + y1) / 2)
        ro, ri = (r + 0.55) / C8, (r - 0.4) / C8
        g.ring8("Primary", [(y0, ro - 0.2), (y0 + 0.2, ro), (y1 - 0.2, ro), (y1, ro - 0.2)], ri)
        ym = (y0 + y1) / 2
        for a in (0, 90, 180, 270):
            n = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
            side = V(-n.z, 0, n.x)
            f = FR(n * ((0.8 + r) / 2) + V(0, ym, Z), side, (0, 1, 0))
            p.slab("Secondary", FR(n * ((0.75 + r - 0.3) / 2) + V(0, ym, Z), (0, 1, 0), n), box(-0.26, -(r - 1.05) / 2 - 0.05, 0.26, (r - 1.05) / 2 + 0.05), 0.3, 0.06)
            g.bolt(n * (r + 0.55) + V(0, ym, Z), n, 0.24)
        g.ring("Detail", y0 + 0.2, y1 - 0.2, 0.85, 1.15, 0.08, 14)

    # ---- the trunnion that holds the rods and carries the bearings
    p.loft("Secondary", FLAT, [cross(y, w, lo, hi, 0.8) for y, w, lo, hi in ((-2.6, 2.3, -2.4, 3.5), (-2.2, 2.6, -2.6, 3.8), (0.4, 2.6, -2.6, 3.8), (0.95, 2.2, -2.0, 3.4))])
    g.ring8("Primary", [(0.9, 3.05), (1.15, 3.25), (1.5, 3.25), (1.7, 3.05)], 1.9)
    g.ring("Accent", 0.95, 1.4, 1.1, 1.95, 0.08, 14)
    p.slab("Primary", FR((0, -1.0, 3.75), UP, (0, 1, 0)), box(-1.5, -1.1, 1.5, 1.1, 0.3), 0.3, 0.1)
    p.slab("Primary", FR((0, -1.0, -2.55), DOWN, (0, 1, 0)), box(-1.5, -1.1, 1.5, 1.1, 0.3), 0.3, 0.1)
    for x in (-1.1, 1.1):
        g.bolt((x, -1.0, 4.05), UP, 0.27)
        g.bolt((x, -1.0, -2.85), DOWN, 0.27)
    g.bearings(half=6.0, inner=2.45, r=2.35, z=0.0)

    # ---- the receiver: a tall flat-sided steel box with a stepped back
    p.loft("Primary", FLAT, [cross(y, w, lo, hi) for y, w, lo, hi in (
        (-11.9, 1.75, -0.9, 2.7), (-10.8, 2.3, -2.0, 3.5), (-9.6, 2.35, -2.4, 3.7), (-3.0, 2.35, -2.4, 3.7), (-2.4, 2.1, -2.2, 3.4))])
    back = FR((0, -11.7, 0.9), (0, -1, 0), UP)
    p.slab("Secondary", back, box(-1.2, -1.35, 1.2, 1.35, 0.35), 0.3, 0.1)
    for x in (-0.75, 0.75):
        for z in (0.0, 1.8):
            g.bolt((x, -11.82, z), (0, -1, 0), 0.26)
    for z in (0.45, 1.05, 1.65):
        p.slab("Hardware", FR((0, -11.85, z - 0.15), (0, -1, 0), UP), box(-0.45, -0.17, 0.45, 0.17, 0.08), 0.15, 0.04)
    g.eye((0, -10.0, 3.5), UP, 0.65)

    # a ribbed top cover between two latches
    top = FR((0, -6.2, 3.65), UP, (0, 1, 0))
    p.slab("Hardware", top, box(-1.6, -3.0, 1.6, 3.0, 0.35), 0.18, 0.05)
    p.slab("Secondary", top, box(-1.4, -2.8, 1.4, 2.8, 0.35), 0.42, 0.12)
    for i in range(5):
        p.slab("Hardware", top @ Matrix.Translation((0, -1.8 + i * 0.9, 0.38)), box(-0.9, -0.22, 0.9, 0.22, 0.08), 0.14, 0.04)
    for x in (-1, 1):
        g.latch(FR((x * 1.8, -6.2, 3.55), (x * 0.5, 0, 1), (0, 1, 0)), 0.65)

    for s in (-1, 1):
        flank = FR((s * 2.35, 0, 0), (s, 0, 0), UP)  # u runs along y (times s), v is up
        at = lambda y, z, h=0.0: flank @ Matrix.Translation((s * y, z, h))
        # ejection port with a shell in it
        p.slab("Hardware", at(-7.0, 2.25), box(-1.5, -0.7, 1.5, 0.7, 0.25), 0.18, 0.05)
        p.slab("Detail", at(-7.0, 3.08), box(-1.6, -0.15, 1.6, 0.15, 0.05), 0.34, 0.06)
        spun(p, "Accent", (s * 2.55, -8.0, 2.25), (s * 2.55, -6.6, 2.25), [(0, 0.45), (1, 0.45)], 10)
        spun(p, "Detail", (s * 2.55, -6.65, 2.25), (s * 2.55, -5.95, 2.25), [(0, 0.5), (1, 0.5)], 10)
        g.number(at(-3.85, 1.9), 0.06, 1.0)
        # the loading lever: a pivot, a long arm back and down, and a fat knob
        p.slab("Secondary", at(-6.6, -0.1), box(-3.5, -1.3, 3.5, 1.15, 0.45), 0.25, 0.08)
        a, c = V(s * 2.85, -4.0, 0.25), V(s * 2.85, -8.9, -0.7)
        spun(p, "Detail", a, c, [(0, 0.34), (1, 0.34)], 8)
        spun(p, "Hardware", (s * 2.4, -4.0, 0.25), (s * 3.35, -4.0, 0.25), [(0, 0.85), (0.75, 0.85), (1, 0.65)], 12)
        spun(p, "Accent", (s * 3.3, -4.0, 0.25), (s * 3.55, -4.0, 0.25), [(0, 0.36), (1, 0.28)], 8)
        spun(p, "Hardware", (s * 2.4, -8.9, -0.7), (s * 3.55, -8.9, -0.7), [(0, 0.45), (0.45, 0.45), (0.5, 0.72), (0.9, 0.72), (1, 0.55)], 12)
        for y in (-9.6, -3.2):
            for z in (-1.05, 0.7):
                g.bolt((s * 2.62, y, z), (s, 0, 0), 0.22)
        # a clamp band round the back of the receiver
        p.slab("Secondary", at(-10.45, 0.6), box(-0.35, -2.0, 0.35, 2.0, 0.15), 0.3, 0.1)
        for z in (-0.8, 2.1):
            g.bolt((s * 2.66, -10.45, z), (s, 0, 0), 0.24)

    # ---- the shell box hung under the receiver: a core, a floor, end walls, and four shells standing in each open side
    p.loft("Secondary", FLAT, [cross(y, 1.45, -4.45, -2.2, 0.3) for y in (-10.4, -4.4)])
    for y0, y1 in ((-10.75, -10.1), (-4.7, -4.05)):
        p.loft("Primary", FLAT, [cross(y, 2.9, -4.65, -2.2, 0.45) for y in (y0, y1)])
        for x in (-1.9, 1.9):
            g.bolt((x, y0 if y0 < -8 else y1, -3.6), (0, -1 if y0 < -8 else 1, 0), 0.3)
    p.loft("Primary", FLAT, [cross(y, 2.75, -4.75, -4.4, 0.15) for y in (-10.2, -4.6)])
    p.loft("Hardware", FLAT, [cross(y, 2.65, -2.55, -2.2, 0.1) for y in (-10.2, -4.6)])
    for s in (-1, 1):
        for i in range(4):
            x, y = s * 2.3, -9.45 + i * 1.36
            # a tall rimmed metal base, a bone case and its dark crimp
            spun(p, "Detail", (x, y, -4.42), (x, y, -3.5), [(0, 0.68), (0.2, 0.68), (0.24, 0.6), (1, 0.6)], 14)
            spun(p, "Accent", (x, y, -3.53), (x, y, -2.5), [(0, 0.55), (1, 0.55)], 14)
            spun(p, "Hardware", (x, y, -2.85), (x, y, -2.68), [(0, 0.59), (1, 0.59)], 14)
    # the end walls: a latched door behind, a ribbed cover in front
    for y, n in ((-10.75, -1), (-4.05, 1)):
        f = FR((0, y, -3.5), (0, n, 0), UP)
        p.slab("Secondary", f, box(-1.35, -0.95, 1.35, 0.95, 0.3), 0.22, 0.07)
        if n < 0:
            g.latch(f @ Matrix.Translation((0, 0, 0.15)), 0.75)
        else:
            for v in (-0.45, 0.0, 0.45):
                p.slab("Hardware", f @ Matrix.Translation((0, v, 0.18)), box(-0.9, -0.13, 0.9, 0.13, 0.05), 0.12, 0.03)
        for u in (-2.2, 2.2):
            for v in (-0.85, 0.85):
                g.bolt(f @ V(u, v, 0), (0, n, 0), 0.22)
    # flush bolts round the faces of the hoops, and two lifting eyes on the trunnion
    for y, r in ((4.5, lean(4.95)), (9.7, lean(9.25))):
        for a in (0, 90, 180, 270):
            n = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
            g.bolt(n * (r + 0.1) + V(0, y, Z), (0, -1 if y < 5 else 1, 0), 0.22)
    for x in (-1.5, 1.5):
        g.eye((x, -2.0, 3.7), UP, 0.55)
    # underneath: two quick latches and a ribbed plate
    under = FR((0, -7.4, -4.63), DOWN, (0, 1, 0))
    p.slab("Secondary", under, box(-1.6, -2.4, 1.6, 2.4, 0.3), 0.2, 0.07)
    for i in range(4):
        p.slab("Hardware", under @ Matrix.Translation((0, -1.5 + i * 1.0, 0.16)), box(-1.0, -0.22, 1.0, 0.22, 0.08), 0.12, 0.03)
    for x in (-2.15, 2.15):
        g.latch(under @ Matrix.Translation((x, 0, 0.0)), 0.7)
    return b
