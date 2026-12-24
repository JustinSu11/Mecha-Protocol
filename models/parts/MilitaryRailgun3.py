"""Tray Rail: an army railgun of square blocks that step down to the muzzle, with eight capacitor cells standing in an armored tray.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V
from parts.MilitaryRailgun import MESHES, PAINTS, Army

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
PLAIN = 9400


def build():
    g = Army("MilitaryRailgun3")

    # ---------------- the tray: a dark olive tub with a back wall, a front wall and cooling fins on its flanks
    g.block("Secondary", -23.3, -4.0, 3.5, -3.9, -0.6, 0.8, 0.3)
    g.block("Hardware", -22.6, -4.6, 2.7, -4.6, -3.8, 0.0, 0.0)
    for y in (-20.6, -16.3, -12.0, -7.7):
        f = FR((0, y, -4.6), (0, 0, -1), Y)
        g.panel(f, 4.6, 3.6, "Primary", 0.3)
    for s in (1, -1):
        f = FR((s * 3.5, -13.7, -2.2), (s, 0, 0), Z)
        g.slab("Hardware", f, 15.6, 2.0, 0.16, 0.3, 0.04)
        for i in range(11):
            g.slab("Detail" if i % 2 else "Secondary", f @ Matrix.Translation((-7.0 + i * 1.4, 0, 0.1)), 0.7, 1.7, 0.3, 0.0, 0.08)
        for y in (-21.6, -6.3):
            f = FR((s * 3.5, y, -2.2), (s, 0, 0), Z)
            g.latch(f, 1.0)
    for y0, y1 in ((-23.9, -22.4), (-5.5, -3.7)):
        g.block("Primary", y0, y1, 4.1, -4.3, 0.2, 0.8, 0.25)
        for s in (1, -1):
            for z in (-3.1, -1.1):
                g.bolt((s * 4.1, (y0 + y1) / 2, z), (s, 0, 0), 0.34)
    # the back wall: a ribbed hatch
    f = FR((0, -23.9, -2.1), (0, -1, 0), Z)
    g.ribs(f, 5.4, 2.8, 4, "Secondary")
    g.corners(f, 6.9, 3.2, 0.0, 0.32)
    # the post at the front of the tray that carries the upper rail
    g.block("Secondary", -6.6, -3.8, 2.0, -0.5, 4.2, 0.5, 0.25)
    for s in (1, -1):
        f = FR((s * 2.0, -5.2, 2.3), (s, 0, 0), Z)
        g.panel(f, 2.1, 3.0, "Primary")
    g.eye((0, -5.2, 4.15), (0, 0, 1), 0.7)

    # ---------------- eight cells standing in the tray, in two columns
    for i in range(4):
        y = -20.6 + i * 4.3
        for s in (1, -1):
            x = s * 1.85
            g.drum("Primary", (x, y, -0.8), (x, y, 3.7), [(0, 1.55), (1, 1.55)], 14)
            g.drum("Accent", (x, y, 2.1), (x, y, 2.9), [(0, 1.66), (1, 1.66)], 14)
            g.drum("Hardware", (x, y, -0.65), (x, y, -0.05), [(0, 1.75), (1, 1.75)], 14)
            g.drum("Secondary", (x, y, 3.65), (x, y, 4.3), [(0, 1.4), (1, 1.05)], 14)
            g.drum("Detail", (x, y, 4.25), (x, y, 4.75), [(0, 0.5), (1, 0.42)], 6)
        # the bus bar over each pair
        g.block("Detail", y - 0.25, y + 0.25, 1.9, 4.5, 4.85, 0.0, 0.0)
    # guard bars hold the cells, from wall to wall
    for s in (1, -1):
        g.block("Secondary", -22.8, -4.8, tuple(sorted((s * 3.2, s * 3.95))), 0.85, 1.65, 0.0, 0.0)
        for i in range(4):
            y = -20.6 + i * 4.3
            g.block("Hardware", y - 0.5, y + 0.5, tuple(sorted((s * 3.1, s * 4.1))), 0.7, 1.8, 0.2, 0.1)
            g.bolt((s * 4.1, y, 1.25), (s, 0, 0), 0.3)
        for y in (-22.9, -4.8):
            g.block("Secondary", y - 0.35, y + 0.35, tuple(sorted((s * 3.1, s * 3.9))), -0.3, 1.7, 0.0, 0.0)

    # ---------------- the hub and its bearings
    g.block("Hardware", -4.0, 2.4, 2.0, -1.4, 1.4, 0.0, 0.0)
    for s in (1, -1):
        g.k.slab("Secondary", FR((s * 1.9, -0.4, 0), (s, 0, 0), Z), box(-3.4, -3.5, 3.4, 3.5, 0.7), 1.4, 0.2)
        for u, v in ((-3.0, -2.8), (2.4, -2.8), (-3.0, 2.8), (2.4, 2.8)):
            g.bolt((s * 3.3, u, v), (s, 0, 0), 0.34)
    g.bearing(3.2, 2.5)

    # ---------------- the rails: square olive blocks that step down to the muzzle
    for s in (1, -1):
        g.block("Hardware", -4.2, 23.0, 1.3, s * 1.25, s * 2.2, 0.0, 0.0)
        for n, (y0, y1, x, h) in enumerate(((-3.4, 4.4, 3.3, 4.45), (5.1, 10.5, 2.75, 3.95), (11.2, 16.2, 2.25, 3.45), (16.9, 21.6, 1.8, 2.95))):
            g.block("Primary", y0, y1, x, s * 1.7, s * h, 0.35, 0.25)
            L, mid = y1 - y0, (y0 + y1) / 2
            f = FR((0, mid, s * h), (0, 0, s), Y)
            g.panel(f, 2 * x - 1.3, L - 1.0, "Secondary")
            g.ribs(f @ Matrix.Translation((0, 0, 0.2)), max(1.2, 2 * x - 2.6), L - 2.2, 3, "Primary")
            for t in (1, -1):
                side = FR((t * x, mid, s * (1.7 + h) / 2), (t, 0, 0), Z)
                g.slab("Secondary", side, L - 1.2, h - 2.4, 0.22, 0.0, 0.07)
                for u in (-L * 0.2, L * 0.2):
                    g.slab("Hardware", side @ Matrix.Translation((u, 0, 0.18)), 0.9, max(0.5, h - 3.1), 0.14, 0.0, 0.03)
                for u in (-L / 2 + 0.9, L / 2 - 0.9):
                    g.bolt(side @ Vector((u, 0, 0.22)), (t, 0, 0), 0.26)
    g.number(FR((3.52, 0.5, 3.7), X, Z), "05", 0.9, 0.02)
    g.number(FR((-3.52, 0.5, 3.7), (-1, 0, 0), Z), "05", 0.9, 0.02)
    for s in (1, -1):
        g.block("Accent", 3.0, 3.7, 3.65, s * 1.6, s * 4.55, 0.4, 0.05)
    g.conductors(-1.8, 20.8, 1.2)
    g.clamp(4.75, 2.75, 3.4)
    g.clamp(10.85, 2.25, 3.0)
    g.clamp(16.55, 1.8, 2.65)
    g.tip(21.5, 1.6, 1.2, 2.65)
    return g.b
