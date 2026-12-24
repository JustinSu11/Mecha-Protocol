"""Telescope Rail: a siege railgun of two round rails that step thinner like telescopes, a thick keyed ring at every step, a sight on a tall mast.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.tier_siege import *  # noqa: F403
from parts.SiegeRailgun import Siege

GRADE = "Siege"
MUZZLE = (0, 23.4, 0)
PAINTS = dict(PAINT)
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("*", (c,))] for c in CH}
PLAIN = 9800
# The height of a rail's middle.
Z = 1.9


def ring(j, y, z, r, w=1.3, keys=True):
    """A thick ring around a rail: a dark core, two grey lips, an oxblood band, and keyed blocks on the two flanks and outside."""
    s = 1 if z > 0 else -1
    j.drum("Primary", (0, y - w / 2, z), (0, y + w / 2, z), [(0, r - 0.25), (0.18, r), (0.82, r), (1, r - 0.25)])
    for e in (-1, 1):
        a = y + e * (w / 2 - 0.05)
        j.drum("Secondary", (0, a - 0.22, z), (0, a + 0.22, z), [(0, r + 0.1), (1, r + 0.1)], 14)
    if keys:
        for x in (-1, 1):
            j.key(j.side(x, r - 0.08, y, z), w * 0.95, min(1.5, r * 1.1), 0.36, "Accent", False)
        j.key(j.top(s, 0, y, abs(z) + r - 0.08), w * 0.95, min(1.4, r), 0.36, "Secondary", False)


def build():
    j = Siege("SiegeRailgun2")

    # ------------- two round rails in four steps, each step with a sleeve halfway
    for s in (1, -1):
        z = s * Z
        for y0, y1, r in ((-21.6, -4.0, 1.4), (-4.0, 6.0, 1.22), (6.0, 15.0, 1.02), (15.0, 23.0, 0.8)):
            j.drum("Primary" if r > 1.3 or r == 1.02 else "Secondary", (0, y0, z), (0, y1, z), [(0, r), (1, r)])
        for y, r in ((1.0, 1.22), (10.5, 1.02), (18.8, 0.8)):
            j.can("Accent", (0, y - 0.3, z), (0, y + 0.3, z), r + 0.24)
            j.can("Hardware", (0, y - 1.7, z), (0, y - 1.3, z), r + 0.14)
        # the conductor that looks into the gap
        j.blk("Detail", -0.35, 0.35, -4.0, 22.0, s * (Z - 1.27), s * (Z - 0.75), 0.1)
        for y, r, w, keys in ((-5.2, 1.78, 1.7, True), (6.2, 1.62, 1.5, True), (15.0, 1.42, 1.3, True)):
            ring(j, y, z, r, w, keys)
        # the muzzle: a fat ring, a black mouth and a lip
        ring(j, 22.4, z, 1.36, 1.6, False)
        j.can("Hardware", (0, 23.1, z), (0, 23.75, z), 0.95)
        j.can("Accent", (0, 23.6, z), (0, 23.9, z), 0.62)
        for x in (-1, 1):
            j.rivet(j.side(x, 1.3, 22.4, z), 0, 0, 0, 0.36, "Detail")
        # slab saddles over the outside of the rails, stepped and riveted
        for y0, y1, r in ((0.0, 3.6, 1.22), (9.0, 12.6, 1.02)):
            j.blk("Hardware", -0.6, 0.6, y0 + 0.3, y1 - 0.3, s * (Z + r - 0.35), s * (Z + r + 0.2), 0.1)
            g = j.top(s, 0, (y0 + y1) / 2, Z + r + 0.05)
            j.stack(g, y1 - y0, 1.9, 0.5, 0.25, 0.3, 0, lower="Secondary", upper="Primary")
            j.rivets(g, [(-(y1 - y0) / 2 + 0.7, 0), ((y1 - y0) / 2 - 0.7, 0)], 0.5, 0.34)

    # ------------- clamps that join the rails across the gap, with a shock absorber between two of them
    for y, w, h in ((6.2, 1.4, 1.1), (15.0, 1.2, 1.2)):
        j.blk("Primary", -1.15, 1.15, y - w / 2, y + w / 2, -h, h, 0.3)
        for x in (-1, 1):
            f = j.side(x, 1.15, y, 0)
            j.key(f, w * 0.9, 1.3, 0.3, "Secondary")
    for x in (-0.75, 0.75):
        j.absorber((x, 6.6, 0), (x, 14.6, 0), 0.42, 3)

    # ------------- the breech: slab armor between and around the rear tubes, three round capacitor cells on each flank
    j.blk("Hardware", -2.2, 2.2, -19.8, -5.6, -1.6, 1.6, 0.4)
    for s in (1, -1):
        for y in (-17.6, -13.7, -9.8):
            j.can("Secondary", (s * 2.0, y, 0), (s * 3.9, y, 0), 1.75)
            j.can("Accent", (s * 3.5, y, 0), (s * 4.2, y, 0), 1.45)
            j.can("Hardware", (s * 4.1, y, 0), (s * 4.55, y, 0), 0.95)
            f = j.side(s, 4.55, y, 0)
            j.rivet(f, 0, 0, 0, 0.46, "Detail")
        # the lintels that hold the cells, with stepped edges
        for k in (1, -1):
            j.blk("Primary", s * 1.6, s * 4.0, -19.8, -7.4, k * 1.45, k * 2.3, 0.3)
            f = j.side(s, 4.0, -13.6, k * 1.88)
            j.plate("Secondary", f, box(-5.8, -0.36, 5.8, 0.36, 0.2), 0.34)
            j.rivets(f, [(x, 0) for x in (-4.4, 4.4)], 0.34, 0.28)
        for y in (-15.65, -11.75):
            j.key(j.side(s, 3.0, y, 0), 0.9, 2.6, 0.6, "Primary", False)
            j.rivet(j.side(s, 3.6, y, 0), 0, 0, 0, 0.34)
    for k in (1, -1):
        # slab roof and floor over the rear tubes
        j.blk("Primary", -2.4, 2.4, -18.6, -8.0, k * 2.9, k * 3.45, 0.2)
        for y in (-16.0, -10.6):
            g = j.stack(j.top(k, 0, y, 3.45), 4.6, 4.4, 0.9, 0.22, 0.4, 0.34)
            j.key(g, 1.7, 1.1, 0.25)
        for x in (-2.1, 2.1):
            for y in (-18.0, -8.6):
                j.blk("Hardware", x - 0.3, x + 0.3, y - 0.45, y + 0.45, k * 1.7, k * 3.0, 0.1)

    # ------------- the butt: a heavy stepped plate and two buffers
    j.blk("Primary", -3.0, 3.0, -21.8, -19.6, -3.6, 3.6, 1.2)
    g = j.stack(j.end(-1, 0, -21.8, 0), 5.2, 6.4, 1.5, 0.28, 0.5, 0.42, lower="Secondary", upper="Primary")
    j.key(g, 2.2, 1.8, 0.45)
    for z in (-Z, Z):
        j.drum("Hardware", (0, -22.3, z), (0, -23.0, z), [(0, 0.6), (1, 0.6)])
        j.can("Accent", (0, -22.9, z), (0, -23.9, z), 0.95)

    # ------------- the yoke and the bearing
    j.blk("Primary", -1.6, 1.6, -2.4, 2.4, -2.8, 2.8, 0.5)
    j.bearing(1.2, 2.3)
    for k in (1, -1):
        j.blk("Secondary", -1.9, 1.9, -1.8, 1.8, k * 2.7, k * 3.35, 0.3)
        f = j.top(k, 0, 0, 3.35)
        j.rivets(f, [(-1.1, -1.1), (1.1, 1.1)], 0, 0.42)
        for s in (1, -1):
            j.buttress((s * 1.6, 2.0, k * 1.9), (s * 1.6, 4.4, k * 1.9), (s, 0, 0), 1.6, 0.6, "Secondary")

    # ------------- the sight on its tall mast, braced, looking out over the thinner steps
    j.blk("Hardware", -0.42, 0.42, 5.7, 6.7, 3.0, 4.3, 0.15)
    j.blk("Detail", -0.8, 0.8, 5.5, 6.9, 3.45, 3.8, 0.1)
    j.tube([(0, 2.0, 3.0), (0, 5.8, 3.95)], 0.24, "Primary", 2.0)
    j.blk("Primary", -0.65, 0.65, 4.4, 8.8, 4.0, 4.98, 0.3)
    j.can("Secondary", (0, 8.6, 4.46), (0, 10.8, 4.46), 0.52)
    j.can("Accent", (0, 10.2, 4.46), (0, 11.0, 4.46), 0.64)
    j.can("Hardware", (0, 10.9, 4.46), (0, 11.15, 4.46), 0.36)
    j.can("Hardware", (0, 3.4, 4.46), (0, 4.6, 4.46), 0.46)
    for x in (-1, 1):
        j.key(j.side(x, 0.65, 6.6, 4.46), 1.6, 0.75, 0.2, "Accent", False)

    # ------------- under the breech, against the weight of the sight: two hoses and their saddle
    for x in (-1.3, 1.3):
        j.tube([(x, -19.8, -3.6), (x, -18.0, -4.45), (x, -9.0, -4.45), (x, -6.0, -3.0)], 0.38)
    for y in (-16.4, -10.6):
        j.blk("Detail", -1.9, 1.9, y - 0.4, y + 0.4, -4.75, -4.15, 0.15)
        j.blk("Hardware", -0.5, 0.5, y - 0.35, y + 0.35, -4.3, -3.3, 0.1)
    return j.b
