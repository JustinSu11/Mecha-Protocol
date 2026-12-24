"""Revolver Rail: an army railgun with six capacitor cells in a round drum behind the hub, like the chambers of a revolver.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V
from parts.MilitaryRailgun import MESHES, PAINTS, Army

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
PLAIN = 9400


def round_along(g, ch, x, z, prof, sides=14):
    """A lathed piece along y from (y, radius) stations."""
    g.k.loft(ch, FLAT, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof])


def build():
    g = Army("MilitaryRailgun2")

    # ---------------- the drum: a dark spindle, six dark olive cells around it and two olive end plates
    round_along(g, "Hardware", 0, 0, [(-22.0, 1.9), (-7.2, 1.9)], 12)
    for i in range(6):
        a = TAU * i / 6
        x, z = math.cos(a) * 3.2, math.sin(a) * 3.2
        round_along(g, "Secondary", x, z, [(-20.6, 1.32), (-7.4, 1.32)])
        # grey end caps, and one thin bone band on each half
        for y0, y1 in ((-20.45, -19.5), (-8.55, -7.55)):
            round_along(g, "Detail", x, z, [(y0, 1.45), (y1, 1.45)])
        for y in (-17.4, -11.0):
            round_along(g, "Accent", x, z, [(y, 1.44), (y + 0.4, 1.44)])
    # the middle plate that holds all six
    round_along(g, "Primary", 0, 0, [(-14.9, 4.4), (-14.55, 4.75), (-13.45, 4.75), (-13.1, 4.4)], 12)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        out = V(math.cos(a), 0, math.sin(a))
        g.slab("Hardware", FR(out * (4.75 * math.cos(math.pi / 12) - 0.05) + V(0, -14.0, 0), out, Y), 1.5, 0.7, 0.24, 0.0, 0.07)
    for i in range(6):
        a = TAU * i / 6
        out = V(math.cos(a), 0, math.sin(a))
        g.bolt(out * 4.73 + V(0, -14.0, 0), out, 0.32)
    for y0, y1, r in ((-22.0, -20.3, 4.65), (-7.7, -6.0, 4.55)):
        round_along(g, "Primary", 0, 0, [(y0, r - 0.45), (y0 + 0.35, r), (y1 - 0.35, r), (y1, r - 0.45)], 12)
        for i in range(6):
            a = TAU * (i + 0.5) / 6
            out = V(math.cos(a), 0, math.sin(a))
            at = FR(out * (r * math.cos(math.pi / 12) - 0.05) + V(0, (y0 + y1) / 2, 0), out, Y)
            if y0 < -10:
                g.latch(at, 0.7)
            else:
                g.slab("Hardware", at, 1.5, 0.9, 0.24, 0.0, 0.07)
                for u in (-0.4, 0.4):
                    g.bolt(at @ Vector((u, 0, 0.24)), out, 0.26)
    # the face of the front plate: bolts over each cell
    for i in range(6):
        a = TAU * i / 6
        g.bolt((math.cos(a) * 3.2, -6.0, math.sin(a) * 3.2), (0, 1, 0), 0.42)
    # tie bars between the cells, clamped on both plates
    for i in (1, 4):
        a = TAU * (i + 0.5) / 6
        out = V(math.cos(a), 0, math.sin(a))
        g.rod("Detail", out * 3.75 + V(0, -20.6, 0), out * 3.75 + V(0, -7.4, 0), 0.34, 6)
        for y in (-19.3, -15.9, -12.5, -9.2):
            g.rod("Secondary", out * 3.75 + V(0, y, 0), out * 3.75 + V(0, y + 0.7, 0), 0.6, 8)

    # ---------------- the back cap
    round_along(g, "Primary", 0, 0, [(-23.9, 2.1), (-23.4, 2.9), (-22.4, 3.0), (-21.9, 2.6)], 12)
    f = FR((0, -23.85, 0), (0, -1, 0), Z)
    g.ribs(f, 2.4, 2.4, 3, "Secondary")
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        g.bolt((math.cos(a) * 1.85, -23.9, math.sin(a) * 1.85), (0, -1, 0), 0.34)
    for s in (1, -1):
        g.hose([(s * 1.0, -23.5, s * 2.2), (s * 1.2, -23.3, s * 3.4), (s * 0.9, -22.2, s * 3.9), (0, -21.0, s * 4.0)], 0.3, 1.6)
    g.eye((0, -22.9, 2.9), (0, 0, 1), 0.65)

    # ---------------- two armored cables from the drum to the hub
    for s in (1, -1):
        g.hose([(s * 2.6, -6.3, 0), (s * 2.7, -4.4, 0), (s * 2.5, -2.0, 0)], 0.48, 1.5)

    # ---------------- the hub: eight sided cheeks and the bearings
    g.block("Hardware", -2.4, 2.4, 2.0, -1.4, 1.4, 0.0, 0.0)
    for s in (1, -1):
        g.k.slab("Primary", FR((s * 1.9, 0, 0), (s, 0, 0), Z), box(-3.4, -3.6, 3.4, 3.6, 2.0), 1.3, 0.25)
        for u, v in ((-2.5, -2.6), (2.5, -2.6), (-2.5, 2.6), (2.5, 2.6)):
            g.bolt((s * 3.2, u, v), (s, 0, 0), 0.34)
    g.bearing(3.1, 2.55)

    # ---------------- the rails: dark olive, tapering to the muzzle, with sloped cheeks
    for s in (1, -1):
        g.block("Hardware", -6.3, 23.0, 1.3, s * 1.25, s * 2.1, 0.0, 0.0)
        for y0, y1, x, top0, top1 in ((-5.7, 4.3, 2.1, 4.0, 3.9), (4.9, 12.4, 1.95, 3.6, 3.15), (13.0, 18.6, 1.75, 3.0, 2.7), (19.2, 21.4, 1.65, 2.55, 2.45)):
            rings = [(y0, x - 0.25, top0 - 0.3), (y0 + 0.35, x, top0), (y1 - 0.35, x, top1), (y1, x - 0.25, top1 - 0.3)]
            g.bar("Secondary", [(y, -w, w, *sorted((s * 1.65, s * h))) for y, w, h in rings], 0.65)
            L, mid, top = y1 - y0, (y0 + y1) / 2, (top0 + top1) / 2
            f = FR((0, mid, s * top), (0, (top0 - top1) / L, s), Y)
            if L > 5:
                g.ribs(f, 2.0, L - 2.0, 4, "Primary")
                g.row(f, -1.1, -L / 2 + 0.7, L / 2 - 0.7, 0.0, 2, 0.26)
                g.row(f, 1.1, -L / 2 + 0.7, L / 2 - 0.7, 0.0, 2, 0.26)
            else:
                g.panel(f, 2.0, L - 0.6, "Primary")
            if L < 6:
                for t in (1, -1):
                    side = FR((t * x, mid, s * (1.65 + top) / 2), (t, 0, 0), Z)
                    g.slab("Hardware", side, L - 1.0, 0.65, 0.14, 0.0, 0.04)
                    for u in (-0.5, 0.5) if L > 3 else (0.0,):
                        g.slab("Detail", side @ Matrix.Translation((u, 0, 0.08)), 0.35, 0.6, 0.16, 0.0, 0.05)
        # sloped olive cheeks on the outer side of each rail
        for t in (1, -1):
            f = FR((t * 1.7, 0, 0), (t, 0, 0), Z)
            pts = [(t * y, s * z) for y, z in ((4.9, 1.45), (11.8, 1.45), (10.4, 3.05), (6.4, 3.7))]
            if t * s < 0:
                pts = pts[::-1]
            g.k.slab("Primary", f, pts, 0.85, 0.18)
            for y, z in ((5.9, 2.0), (10.6, 2.0), (6.6, 3.0)):
                g.bolt((t * 2.55, y, s * z), (t, 0, 0), 0.28)
            if s < 0:
                g.slab("Hardware", FR((t * 2.5, 8.4, s * 2.2), (t, 0, 0), Z), 2.6, 0.7, 0.2, 0.0, 0.05)
        round_along(g, "Accent", 0, s * 2.15, [(18.55, 1.0), (19.25, 1.0)], 14)
    # the number on a dark backing, in the middle of each upper cheek
    for t in (1, -1):
        g.slab("Hardware", FR((t * 2.5, 8.4, 2.4), (t, 0, 0), Z), 2.3, 1.35, 0.22, 0.2, 0.05)
        g.number(FR((t * 2.74, 8.4, 2.4), (t, 0, 0), Z), "05", 0.85, 0.02)
    g.conductors(-1.8, 20.8, 1.2)
    g.clamp(4.6, 1.95, 2.8, "Primary")
    g.clamp(12.7, 1.75, 2.6, "Primary")
    g.clamp(18.9, 1.65, 2.3, "Primary")
    g.tip(21.4, 1.55, 1.2, 2.4)
    return g.b
