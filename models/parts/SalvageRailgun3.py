"""Lattice Rail: one finned drum of a capacitor with a heavy lid, behind two slim lattice rails, built from donor pieces.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import ratchet, strap
from parts.SalvageRailgun import MESHES, PAINTS, Salvage

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
PLAIN = 9800


def build():
    j = Salvage("SalvageRailgun3")
    k = j.k

    # ------------- the drum: a dark core with fat white cooling fins off a truck compressor
    j.drum("Hardware", (0, -21.4, 0), (0, -6.8, 0), [(0, 3.05), (1, 3.05)], 16)
    for i in range(6):
        y = -20.2 + i * 2.35
        j.drum("Secondary", (0, y - 0.55, 0), (0, y + 0.55, 0), [(0, 4.1), (0.22, 4.45), (0.78, 4.45), (1, 4.1)], 16)
    for a in (45, 135, 225, 315):  # tie rods through the fins, a nut at each end
        x, z = math.cos(math.radians(a)) * 4.35, math.sin(math.radians(a)) * 4.35
        ch = "Primary" if a in (45, 225) else "Accent"
        j.rod(ch, (x, -21.4, z), (x, -6.4, z), 0.36, 6)
        for y in (-20.2, -15.5, -10.8, -8.45):
            j.drum("Ivory", (x, y - 0.3, z), (x, y + 0.3, z), [(0, 0.55), (1, 0.55)], 6)
    # a saddle plate on each flank and one on top and bottom, each from another machine
    for s, ch, mark in ((1, "Accent", "52"), (-1, "Primary", "36")):
        f = j.side(s, 4.3, -14.6, 0)
        j.plate(ch, f, 8.4, 3.2, 0.3, 0.7)
        j.studs(f, 7.6, 2.4, 0.3, 0.22)
        for u in (-3.0, 3.0):
            j.adapter(f @ Matrix.Translation((u, 0, 0.28)), 1.5, 2.6, 0.14)
        j.plate("Secondary", f @ Matrix.Translation((0, 0, 0.28)), 3.2, 2.3, 0.1, 0.3, 0.03)
        j.number(f @ Matrix.Translation((0, 0, 0.36)), mark, 1.7, "Hardware", 4)
    for t, ch in ((1, "Primary"), (-1, "Accent")):  # a terminal box on top and underneath, strapped between two fins
        j.blk("Hardware", -0.9, 0.9, -17.0, -11.8, *sorted((t * 2.9, t * 4.3)), 0.3)
        j.blk(ch, -1.5, 1.5, -16.6, -12.2, *sorted((t * 4.2, t * 4.75)), 0.25)
        g = j.top(t, 0, -14.4, 4.72)
        j.studs(g, 2.3, 3.6, 0, 0.22)
        for y in (-0.9, 0.9):
            j.drum("Ivory", (0, -14.4 + y, t * 4.7), (0, -14.4 + y, t * 5.0), [(0, 0.55), (1, 0.45)], 6)
    # ------------- the heavy lid at the back
    j.drum("Primary", (0, -23.2, 0), (0, -21.2, 0), [(0, 4.3), (0.25, 4.95), (0.8, 4.95), (1, 4.5)], 16)
    j.drum("Hardware", (0, -22.5, 0), (0, -22.05, 0), [(0, 5.0), (1, 5.0)], 16)
    j.flange((0, -23.35, 0), Y, 3.3, 0.4, 10, "Ivory", 16)
    j.drum("Accent", (0, -23.4, 0), (0, -23.85, 0), [(0, 2.0), (0.7, 2.0), (1, 1.7)], 14)
    j.drum("Hardware", (0, -23.8, 0), (0, -23.98, 0), [(0, 0.8), (1, 0.7)], 8)
    f = j.end(-1, 0, -23.7, 0)
    for i in range(6):
        a = TAU * i / 6
        j.stud(f, math.cos(a) * 1.35, math.sin(a) * 1.35, 0, 0.22)
    for z in (-4.0, 4.0):
        j.blk("Ivory", -1.0, 1.0, -23.8, -22.6, z - 0.5, z + 0.5, 0.25)
        for x in (-0.55, 0.55):
            j.stud(f, x, z, 0, 0.24)
    for x in (-4.0, 4.0):
        j.blk("Primary", x - 0.5, x + 0.5, -23.8, -22.6, -1.0, 1.0, 0.25)
        j.stud(f, x * (1 if f.to_3x3()[0][0] > 0 else -1), 0, 0, 0.3)
    # two ratchet straps over the outer fins
    for y, lv in ((-17.85, 1), (-8.45, -1)):
        pts = [(math.cos(TAU * (i + 0.5) / 12) * 4.58, y, math.sin(TAU * (i + 0.5) / 12) * 4.58) for i in range(12)]
        strap(k, pts, Y, 0.7, 0.18, "Gold")
        ratchet(k, (1.7 * lv, y, 4.3), X, Z, 0.45)
    # ------------- the collar where the rails leave the drum
    j.drum("Accent", (0, -7.3, 0), (0, -5.7, 0), [(0, 4.2), (0.25, 4.75), (0.75, 4.75), (1, 4.3)], 16)
    j.blk("Ivory", -3.1, 3.1, -5.95, -4.9, -4.4, 4.4, 1.3)
    f = j.end(1, 0, -4.9, 0)
    for x in (-2.2, 2.2):
        for z in (-3.3, -1.1, 1.1, 3.3):
            j.stud(f, x, z, 0, 0.3)

    # ------------- the axle block: holds both rails and the bearing
    j.blk("Hardware", -1.55, 1.55, -1.9, 1.9, -1.25, 1.25, 0.2)
    for t, ch in ((1, "Secondary"), (-1, "Primary")):
        j.blk(ch, -2.0, 2.0, -5.0, 2.7, *sorted((t * 3.55, t * 4.35)), 0.5)
        j.adapter(j.top(t, 0, -1.2, 4.32), 3.2, 3.8, 0.3)
        for x in (-1, 1):
            j.blk("Ivory", *sorted((x * 1.4, x * 2.1)), -2.4, 2.4, *sorted((t * 1.0, t * 3.7)), 0.2)
            for y in (-1.6, 1.6):
                j.stud(j.side(x, 2.1, y, t * 2.8), 0, 0, 0, 0.3)
    j.bearing(1.5, 2.3)

    # ------------- two slim lattice rails: two chords and a zigzag between them on both faces
    for t, (chord, brace) in ((1, ("Accent", "Primary")), (-1, ("Accent", "Primary"))):
        z = lambda a, b: sorted((t * a, t * b))
        j.blk("Hardware", -0.85, 0.85, -5.0, 23.0, *z(1.2, 1.75), 0.15)
        j.blk("Detail", -0.55, 0.55, -5.0, 23.0, *z(0.92, 1.25), 0.1)  # contact strip
        for y0, y1, ch in ((-5.0, 8.5, chord), (8.8, 16.3, "Secondary"), (16.6, 22.6, chord)):
            j.blk(ch, -1.2, 1.2, y0, y1, *z(3.45, 4.2), 0.25)
        y, i = 2.6, 0
        while y < 21.5:
            y1 = y + 2.35
            z0, z1 = (1.6, 3.6) if i % 2 == 0 else (3.6, 1.6)
            for x in (-0.85, 0.85):
                k.bent(brace, [(x, y, t * z0), (x, y1, t * z1)], [0.6, 0.6], 0.34, (0, -t * (z1 - z0), y1 - y), 0)
            # a gusset with a bolt at every node on the outer chord
            node = y1 if i % 2 == 0 else y
            for x in (-1, 1):
                j.stud(j.side(x, 1.18, node, t * 3.82), 0, 0, 0, 0.27)
                j.plate("Ivory", j.side(x, 1.0, node, t * 3.2), 1.0, 0.8, 0.18, 0.25)
            y, i = y1, i + 1
        for y in (8.65, 16.45):  # bolted splices
            j.blk("Ivory", -1.4, 1.4, y - 0.4, y + 0.4, *z(3.35, 4.4), 0.2)
            for x in (-0.8, 0.8):
                j.stud(j.top(t, x, y, 4.4), 0, 0, 0, 0.22)
        # the tip
        j.blk("Secondary", -1.5, 1.5, 22.1, 23.5, *z(1.0, 4.5), 0.5)
        j.blk("Primary", -1.15, 1.15, 23.4, 24.0, *z(1.2, 4.1), 0.35)
        for x in (-1, 1):
            for zz in (1.8, 3.7):
                j.stud(j.side(x, 1.48, 22.8, t * zz), 0, 0, 0, 0.24)

    # ------------- three clamps round both rails
    for y in (5.6, 12.6, 19.3):
        for x in (-1, 1):
            j.blk("Secondary", *sorted((x * 1.15, x * 1.85)), y - 0.5, y + 0.5, -4.5, 4.5, 0.25)
            for zz in (-3.8, -1.4, 1.4, 3.8):
                j.stud(j.side(x, 1.85, y, zz), 0, 0, 0, 0.26)
            j.stud(j.side(x, 1.85, y, 0), 0, 0, 0, 0.46, "Hardware")
        for t in (1, -1):
            j.blk("Hardware", -1.5, 1.5, y - 0.35, y + 0.35, *sorted((t * 4.25, t * 4.85)), 0.2)

    # ------------- power cables from the collar to the roots of the rails
    for s in (1, -1):
        j.cable([(s * 2.4, -5.3, s * 2.4), (s * 2.7, -3.4, s * 3.0), (s * 2.6, 0.0, s * 3.1), (s * 2.3, 2.4, s * 2.8), (s * 0.7, 4.0, s * 2.3)], 0.42)
    return j.b
