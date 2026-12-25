"""Trench Broom: a pump shotgun with a slim barrel in a pierced heat shield, a tube magazine, two rows of shells and a tapered choke.

References: pump and semi-auto shotguns in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
shell saddle, photo by Mesa Tactical, CC BY (flickr), pierced heat shield, photo by Laineema, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V
from parts.MilitaryLauncher2 import MESHES, PAINTS, Gear

GRADE = "Military"
MUZZLE = (0, 11.9, 1.9)
PLAIN = 9000

Z = 1.9  # the bore
TZ = -1.3  # the tube magazine


def build():
    b = Remake("MilitaryScattergun", (12, 24, 10), PAINTS, MESHES)
    b.main.bevel = 0
    p = b.node("keep", soft=0)
    g = Gear(p, Z)
    up = (0, 0, 1)

    def cross(y, w, lo, hi, c=0.6):
        return [(x, y, z) for x, z in ((-w + c, lo), (w - c, lo), (w, lo + c), (w, hi - c), (w - c, hi), (-w + c, hi), (-w, hi - c), (-w, lo + c))]

    def rod(ch, y0, y1, r, z, sides=12):
        g.lathe(ch, [(y0, r), (y1, r)], sides, 0.0, z)

    def hoop_at(ch, y0, y1, r0, r1, z, c=0.1, sides=12):
        hoop(p, ch, y0, y1, r0, r1, c, sides, Matrix.Translation((0, 0, z)))

    # ---- the slim barrel and a choke that narrows to the mouth
    hoop_at("Hardware", -1.6, 11.4, 0.55, 0.75, Z, 0.05, 14)
    hoop_at("Secondary", 8.7, 9.5, 0.7, 1.2, Z, 0.12, 14)
    # hollow, so that only the black lining and its floor show in the mouth
    tube(p, "Primary", [(9.45, 1.27), (11.4, 1.05), (11.4, 0.72), (9.45, 0.72)], 14, Matrix.Translation((0, 0, Z)))
    g.lathe("Hardware", [(8.9, 0.65), (9.3, 0.65)], 14)
    hoop_at("Accent", 10.2, 10.5, 1.0, 1.25, Z, 0.05, 14)
    tube(p, "Hardware", [(11.35, 1.08), (11.75, 1.06), (11.9, 0.95), (11.9, 0.65), (11.35, 0.65)], 14, Matrix.Translation((0, 0, Z)))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        g.bolt((math.cos(a) * 1.18, 9.1, Z + math.sin(a) * 1.18), (math.cos(a), 0, math.sin(a)), 0.18)

    # ---- the heat shield: a thin eight-sided olive sleeve with real holes over a black inner tube, clamped at both ends
    R = 1.28
    flat, half = R * math.cos(math.pi / 8), R * math.sin(math.pi / 8)
    hoop_at("Hardware", -0.3, 7.6, 0.7, 0.93, Z, 0.04, 14)
    corner = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
    step = 1.4
    for i in range(8):
        a = TAU * i / 8
        n, t = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
        at = lambda u, y, d: n * d + t * u + V(0, y, Z)
        if i == 2:  # the top, under the sight rib
            p.loft("Primary", FLAT, [[at(u, y, flat) for u, y in ((-half, 0.2), (half, 0.2), (half, 7.2), (-half, 7.2))],
                                     [at(u, y, flat - 0.25) for u, y in ((-half, 0.2), (half, 0.2), (half, 7.2), (-half, 7.2))]])
            continue
        odd = i % 2
        for j in range(4 if odd else 5):
            y = 0.9 + j * step + (step / 2 if odd else 0)
            hole = [(math.cos(TAU * k / 8) * 0.36, y + math.sin(TAU * k / 8) * 0.36) for k in range(8)]
            p.loft("Primary", FLAT, [[at(cx * half, y + cy * step / 2, flat) for cx, cy in corner],
                                     [at(u, v, flat) for u, v in hole], [at(u, v, flat - 0.32) for u, v in hole]], False)
        if odd:
            for y0, y1 in ((0.2, 0.9), (6.5, 7.2)):
                p.loft("Primary", FLAT, [[at(u, y, d) for u, y in ((-half, y0), (half, y0), (half, y1), (-half, y1))] for d in (flat - 0.25, flat)])
    for y in (-0.55, 7.2):
        hoop_at("Secondary", y, y + 0.75, 0.9, 1.38, Z, 0.1, 14)
        for x in (-1, 1):
            p.slab("Detail", FR((x * 1.2, y + 0.37, Z), (x, 0, 0), up), box(-0.3, -0.4, 0.3, 0.4, 0.1), 0.35, 0.08)
    # a sight rib on the shield
    p.slab("Secondary", FR((0, 3.7, Z + 1.05), up, (0, 1, 0)), box(-0.35, -3.4, 0.35, 3.4, 0.15), 0.35, 0.08)
    for y in (1.0, 3.7, 6.4):
        p.slab("Detail", FR((0, y, Z + 1.35), up, (0, 1, 0)), box(-0.45, -0.3, 0.45, 0.3, 0.1), 0.25, 0.06)

    # ---- the tube magazine, its end cap and the clamp that ties it to the barrel
    rod("Hardware", -1.6, 9.0, 0.95, TZ)
    hoop_at("Detail", 1.0, 1.35, 0.9, 1.1, TZ, 0.05)
    hoop_at("Secondary", 7.9, 8.8, 0.9, 1.35, TZ, 0.15)
    g.lathe("Secondary", [(8.95, 1.2), (9.6, 1.2), (9.9, 0.8)], 12, 0.0, TZ)
    g.lathe("Accent", [(9.6, 1.28), (9.85, 1.28)], 12, 0.0, TZ)
    g.lathe("Hardware", [(9.85, 0.5), (10.35, 0.5)], 8, 0.0, TZ)
    p.slab("Secondary", FR((0, 8.35, 0.2), (0, 1, 0), up), [(-0.6, -0.95), (0.6, -0.95), (0.6, 1.1), (-0.6, 1.1)], 0.45, 0.1)

    # ---- the pump: a fat ribbed olive grip sleeve that slides on the magazine, with its two action bars
    g.lathe("Primary", [(2.0, 1.1), (2.4, 1.35), (6.9, 1.35), (7.3, 1.1)], 12, 0.0, TZ)
    for i in range(6):
        y = 2.6 + i * 0.75
        hoop_at("Secondary", y, y + 0.42, 1.25, 1.62, TZ, 0.1)
    for x in (-1, 1):
        p.slab("Detail", FR((x * 0.9, 0.4, TZ + 0.55), (x, 0, 0), up), box(-2.0, -0.28, 1.9, 0.28, 0.1), 0.35, 0.08)

    # ---- the trunnion between receiver and barrel, which carries the bearings
    p.loft("Primary", FLAT, [cross(y, w, lo, hi, 0.8) for y, w, lo, hi in ((-2.4, 2.3, -2.5, 3.5), (-1.9, 2.6, -2.7, 3.8), (-0.9, 2.6, -2.7, 3.8), (-0.4, 2.2, -2.3, 3.4))])
    p.slab("Secondary", FR((0, -1.4, 3.75), up, (0, 1, 0)), box(-1.5, -0.8, 1.5, 0.8, 0.25), 0.3, 0.1)
    p.slab("Secondary", FR((0, -1.4, -2.65), (0, 0, -1), (0, 1, 0)), box(-1.5, -0.8, 1.5, 0.8, 0.25), 0.3, 0.1)
    for x in (-1.1, 1.1):
        g.bolt((x, -1.4, 4.05), up, 0.28)
        g.bolt((x, -1.4, -2.95), (0, 0, -1), 0.28)
    g.bearings(half=6.0, inner=2.55, r=2.35, z=0.0)

    # ---- the receiver: a flat-sided steel box
    p.loft("Primary", FLAT, [cross(y, w, lo, hi) for y, w, lo, hi in (
        (-11.95, 1.5, -1.6, 2.4), (-10.9, 2.0, -2.5, 3.4), (-2.9, 2.0, -2.5, 3.4), (-2.3, 1.8, -2.3, 3.2))])
    # its back plate
    p.slab("Secondary", FR((0, -11.6, 0.4), (0, -1, 0), up), box(-1.35, -1.7, 1.35, 1.7, 0.4), 0.4, 0.14)
    for x in (-0.85, 0.85):
        for z in (-0.8, 1.6):
            g.bolt((x, -12.0, z), (0, -1, 0), 0.26)
    g.slots(FR((0, -11.95, 0.4), (0, -1, 0), up), 3, 1.6, 0.7, h=0.32)
    for s in (-1, 1):
        f = FR((s * 2.0, -6.8, 0.45), (s, 0, 0), up)  # u runs along y (times s), v is up
        fy = lambda y: s * (y + 6.8)
        # ejection port with a shell in it, high on the flank
        port = f @ Matrix.Translation((fy(-4.6), 1.85, 0))
        p.slab("Hardware", port, box(-1.5, -0.7, 1.5, 0.7, 0.3), 0.18, 0.05)
        p.slab("Detail", port @ Matrix.Translation((0, 0.85, 0)), box(-1.6, -0.16, 1.6, 0.16, 0.06), 0.34, 0.06)
        spun(p, "Secondary", (s * 2.25, -5.6, 2.25), (s * 2.25, -4.05, 2.25), [(0, 0.34), (0.1, 0.45), (1, 0.45)], 10)
        spun(p, "Detail", (s * 2.25, -4.1, 2.25), (s * 2.25, -3.45, 2.25), [(0, 0.5), (0.65, 0.5), (0.7, 0.6), (1, 0.6)], 14)
        g.number(f @ Matrix.Translation((fy(-8.5), 1.85, 0)), 0.04, 1.0)
        # the shell saddle: a dark carrier, four shells standing in loops, bare metal bases up
        p.slab("Hardware", f @ Matrix.Translation((fy(-6.9), -0.75, 0)), box(-3.6, -1.55, 3.6, 1.55, 0.3), 0.3, 0.08)
        for i in range(4):
            y = -9.45 + i * 1.7
            x = s * 2.95
            spun(p, "Secondary", (x, y, -2.2), (x, y, 0.95), [(0, 0.62), (0.08, 0.7), (1, 0.7)], 14)
            spun(p, "Detail", (x, y, 0.9), (x, y, 1.35), [(0, 0.73), (0.55, 0.73), (0.62, 0.83), (1, 0.83)], 14)
            spun(p, "Accent", (x, y, 1.3), (x, y, 1.52), [(0, 0.36), (1, 0.3)], 8)
            # the loop that holds it
            p.slab("Primary", FR((s * 3.5, y, -0.9), (s, 0, 0), up), box(-0.78, -0.6, 0.78, 0.6, 0.18), 0.38, 0.1)
            g.bolt((s * 3.88, y, -0.9), (s, 0, 0), 0.22)
        p.slab("Secondary", FR((s * 2.85, -6.9, -2.35), up, (0, 1, 0)), box(-0.75, -3.5, 0.75, 3.5, 0.2), 0.35, 0.08)
        for y in (-10.75, -3.05):
            p.slab("Secondary", FR((s * 2.6, y, -0.7), (s, 0, 0), up), box(-0.4, -1.75, 0.4, 1.75, 0.15), 0.9, 0.12)
            for z in (-2.0, 0.6):
                g.bolt((s * 3.5, y, z), (s, 0, 0), 0.24)

    # ---- the rail on top with its ribs, and the loading gate with a lever below
    p.slab("Secondary", FR((0, -6.8, 3.35), up, (0, 1, 0)), box(-1.15, -4.0, 1.15, 4.0, 0.2), 0.4, 0.12)
    for i in range(7):
        p.slab("Hardware", FR((0, -10.1 + i * 1.1, 3.72), up, (0, 1, 0)), box(-0.95, -0.3, 0.95, 0.3), 0.32, 0.08)
    g.eye((0, -2.9, 3.6), up, 0.7)
    p.slab("Secondary", FR((0, -6.8, -2.45), (0, 0, -1), (0, 1, 0)), box(-1.35, -3.9, 1.35, 3.9, 0.4), 0.35, 0.12)
    p.slab("Hardware", FR((0, -5.3, -2.75), (0, 0, -1), (0, 1, 0)), box(-0.85, -1.9, 0.85, 1.9, 0.3), 0.14, 0.04)
    p.slab("Detail", FR((0, -5.5, -2.85), (0, 0, -1), (0, 1, 0)), [(-0.55, -1.6), (0.55, -1.6), (0.35, 1.4), (-0.35, 1.4)], 0.26, 0.08)
    for y in (-10.0, -8.8):
        p.slab("Hardware", FR((0, y, -2.75), (0, 0, -1), (0, 1, 0)), box(-0.9, -0.3, 0.9, 0.3), 0.2, 0.05)
    for x in (-0.95, 0.95):
        for y in (-10.3, -3.4):
            g.bolt((x, y, -2.8), (0, 0, -1), 0.24)
    return b
