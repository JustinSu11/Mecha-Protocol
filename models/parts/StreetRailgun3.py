"""Bow Runner: a garage-built railgun whose upper rail runs back in a high striped arch, with five polished tubes hanging under it.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V
from parts.StreetRailgun import MESHES, PAINTS, Street

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
PLAIN = 9800

# The bow: (y, lower face, upper face, half width). It is the upper rail in front and arches high over the tubes behind.
BOW = ((-23.8, -1.2, -0.1, 0.75), (-19.0, 1.3, 3.2, 1.4), (-13.0, 2.6, 4.75, 1.65), (-7.0, 2.7, 4.95, 1.75), (-1.5, 2.1, 4.55, 1.7), (4.0, 1.05, 3.8, 1.55), (13.0, 0.95, 3.0, 1.3), (23.3, 0.95, 2.05, 0.95))


def bow(y):
    for (a, *u), (b, *v) in zip(BOW, BOW[1:]):
        if y <= b:
            break
    k = max(0.0, min(1.0, (y - a) / (b - a)))
    return [p + (q - p) * k for p, q in zip(u, v)]


def build():
    g = Street("StreetRailgun3")

    def along_bow(y0, y1):
        return [y0, *[row[0] for row in BOW if y0 + 0.4 < row[0] < y1 - 0.4], y1]

    def strip(ch, y0, y1, x0, x1, low, high, cut=0.12):
        """A strip that follows the bow. low and high get (lower face, upper face) and say how far up it reaches."""
        g.bar(ch, [(y, x0, x1, low(*bow(y)[:2]), high(*bow(y)[:2])) for y in along_bow(y0, y1)], cut)

    # ---------------- the bow: cobalt covers over a dark core, twin white stripes on top and on both flanks
    g.bar("Hardware", [(y, -w + 0.3, w - 0.3, a + 0.25, b - 0.3) for y, a, b, w in BOW])
    for y0, y1 in ((-22.6, -16.4), (-15.8, -9.2), (-8.6, -2.4), (-1.8, 5.2), (5.8, 12.6), (13.2, 20.6)):
        g.bar("Primary", [(y, -bow(y)[2], bow(y)[2], bow(y)[0], bow(y)[1]) for y in along_bow(y0, y1)], 0.45)
        w = bow((y0 + y1) / 2)[2]
        for s in (1, -1):
            strip("Secondary", y0 + 0.4, y1 - 0.4, *sorted((s * 0.14, s * 0.52)), lambda a, b: b - 0.1, lambda a, b: b + 0.14, 0.06)
            for h in (0.36, 0.66):
                g.bar("Secondary", [(y, *sorted((s * (bow(y)[2] - 0.08), s * (bow(y)[2] + 0.12))), bow(y)[0] + (bow(y)[1] - bow(y)[0]) * h - 0.1,
                                     bow(y)[0] + (bow(y)[1] - bow(y)[0]) * h + 0.1) for y in along_bow(y0 + 0.5, y1 - 0.5)], 0.05)  # fmt: skip
    # chrome bands over the seams of the covers
    for y in (-16.1, -8.9, -2.1, 5.5, 12.9):
        a, b, w = bow(y)
        g.blk("Detail", -w - 0.2, w + 0.2, y - 0.34, y + 0.34, a - 0.18, b + 0.18, 0.5)
        for t in (1, -1):
            g.hole(g.side(t, w + 0.22, y, (a + b) / 2), 0, 0, 0.0, 0.3)
    # the underside of the arch: a dark vented bed with chrome cross ribs in each cover
    for y0, y1 in ((-22.6, -16.4), (-15.8, -9.2), (-8.6, -2.4)):
        w = min(bow(y0 + 0.6)[2], bow(y1 - 0.6)[2])
        strip("Hardware", y0 + 0.7, y1 - 0.7, -w + 0.45, w - 0.45, lambda a, b: a - 0.16, lambda a, b: a + 0.15)
        for i in range(3):
            y = y0 + 1.35 + (y1 - y0 - 2.7) * i / 2
            u = bow(y)[2] - 0.3
            strip("Detail", y - 0.28, y + 0.28, -u, u, lambda a, b: a - 0.42, lambda a, b: a + 0.08)
    # the tail tip
    g.blk("Secondary", -0.95, 0.95, -23.75, -22.5, -1.45, -0.05, 0.35)
    g.rod("Accent", (0, -23.6, -0.75), (0, -23.98, -0.75), 0.4, 8)

    # ---------------- the lower rail, straight: a chrome core in cobalt covers
    low = ((-4.5, -3.6, 1.6), (6.0, -3.3, 1.45), (23.4, -2.05, 0.95))

    def rail(y):
        for (a, u, w), (b, v, x) in zip(low, low[1:]):
            if y <= b:
                break
        k = (y - a) / (b - a)
        return u + (v - u) * k, w + (x - w) * k

    g.bar("Hardware", [(y, -w + 0.25, w - 0.25, z + 0.2, -0.95) for y, z, w in low])
    for y0, y1 in ((-4.3, 2.6), (3.4, 9.4), (10.2, 16.0), (16.8, 20.8)):
        g.bar("Primary", [(y, -rail(y)[1], rail(y)[1], rail(y)[0], -1.15) for y in (y0, y1)], 0.45)
        for t in (1, -1):
            for h in (0.36, 0.66):
                g.bar("Secondary", [(y, *sorted((t * (rail(y)[1] - 0.08), t * (rail(y)[1] + 0.12))), rail(y)[0] + (-1.15 - rail(y)[0]) * h - 0.1,
                                     rail(y)[0] + (-1.15 - rail(y)[0]) * h + 0.1) for y in (y0 + 0.5, y1 - 0.5)], 0.05)  # fmt: skip
    # a polished pipe under the lower rail, in V-bands, heat-tinted at its end
    pts = [(0, -4.6, -4.2), (0, 3.0, -3.95), (0, 12.0, -3.25)]
    g.pipe(pts, 0.5, "Detail", 1, 8)
    for y, z in ((-2.0, -4.12), (2.0, -3.98), (6.4, -3.7), (10.4, -3.37)):
        g.vband((0, y, z), (0, 9, 0.7), 0.51, 0.55, (1, 0, 0))
    g.tip((0, 12.0, -3.25), (0, 9, 0.7), 2.4, 0.5)
    for y, z in ((-3.6, -4.14), (4.4, -3.84), (11.4, -3.3)):
        g.blk("Hardware", -0.35, 0.35, y - 0.35, y + 0.35, z, rail(y)[0] + 0.3, 0.1)
    g.rod("Accent", (0, -4.5, -4.2), (0, -5.2, -4.2), 0.62, 8)

    # ---------------- the contacts that face the gap, and the muzzle shoes
    for s in (1, -1):
        g.blk("Detail", -0.55, 0.55, 2.8, 23.4, *sorted((s * 0.85, s * 1.1)), 0.08)
        g.blk("Secondary", -1.15, 1.15, 20.9, 23.0, *sorted((s * 1.0, s * 2.35)), 0.4)
        g.blk("Hardware", -0.85, 0.85, 23.0, 23.95, *sorted((s * 0.95, s * 1.95)), 0.25)
        g.blk("Accent", -1.3, 1.3, 21.3, 21.7, *sorted((s * 0.9, s * 2.55)), 0.3)

    # ---------------- three clamps: a white yoke on each flank and a saddle on each rail
    for y in (7.6, 13.9, 19.6):
        top, bottom, w = bow(y)[1], rail(y)[0], bow(y)[2]
        for t in (1, -1):
            f = g.side(t, w + 0.14, y, (top + bottom) / 2)
            g.plate("Secondary", f, 1.25, top - bottom + 0.2, 0.42, 0.4)
            g.stud(f, 0, 0, 0.42, 0.3)
            for v in ((top - bottom) / 2 - 0.55, -(top - bottom) / 2 + 0.55):
                g.stud(f, 0, v, 0.42, 0.25)
        g.blk("Hardware", -w - 0.3, w + 0.3, y - 0.45, y + 0.45, top - 0.1, top + 0.32, 0.15)
        g.blk("Hardware", -w - 0.3, w + 0.3, y - 0.45, y + 0.45, bottom - 0.32, bottom + 0.1, 0.15)

    # ---------------- the yoke at the bearing, tying rail and bow together
    g.blk("Hardware", -1.45, 1.45, -4.5, 2.4, -1.15, 1.1, 0.3)
    g.blk("Gold", -1.25, 1.25, -4.4, -1.6, 0.9, 2.6, 0.4)
    g.blk("Detail", -1.65, 1.65, 1.8, 2.7, -1.2, 1.2, 0.3)
    g.bearing(1.3)

    # ---------------- the tube rail that runs back to the tail, and the braces up to the bow
    for t in (1, -1):
        g.pipe([(t * 1.55, -4.2, 0), (t * 1.55, -19.5, 0), (t * 0.55, -23.0, -0.7)], 0.45, "Detail", 1, 8)
        for y in (-17.0, -13.8, -10.6, -7.4):
            g.collar("Gold", (t * 1.55, y, 0), Y, 0.66, 0.5)
        z1 = bow(-11.6)[0]
        g.coilover((t * 1.45, -16.0, 0.3), (t * 1.3, -11.6, z1 + 0.1), 0.78, 4, 10, 4)
        g.blk("Hardware", *sorted((t * 0.7, t * 1.7)), -12.2, -11.0, z1 - 0.2, z1 + 0.35, 0.15)
    for y in (-20.4, -4.9):
        g.blk("Primary", -2.15, 2.15, y - 0.6, y + 0.6, -0.65, 0.65, 0.3)
        for t in (1, -1):
            g.hole(g.side(t, 2.15, y, 0), 0, 0, 0.0, 0.3)

    # ---------------- five polished tubes hanging under it, the middle one longest
    for i, y in enumerate((-18.6, -15.4, -12.2, -9.0, -5.8)):
        end = -(4.3, 4.75, 5.0, 4.75, 4.3)[i]
        g.drum("Hardware", (0, y, 0.55), (0, y, -0.55), [(0, 1.05), (0.3, 1.38), (1, 1.38)], 10)
        g.drum("Detail", (0, y, -0.5), (0, y, end + 0.85), [(0, 1.12), (0.08, 1.25), (1, 1.25)], 14)
        for z in (-1.15, end + 1.35):
            g.drum("Primary", (0, y, z + 0.3), (0, y, z - 0.3), [(0, 1.42), (1, 1.42)], 14)
        g.drum("Accent", (0, y, end + 0.85), (0, y, end + 0.45), [(0, 1.26), (1, 1.26)], 14)
        g.drum("Gold", (0, y, end + 0.45), (0, y, end), [(0, 1.38), (0.5, 1.38), (1, 0.9)], 10)
        for t in (1, -1):
            g.hole(g.side(t, 1.27, y, (end + 0.3) / 2 + 0.05), 0, 0, 0.0, 0.3)
    # the braided lines from tube to tube and on to the lower rail: each end in a round fitting that stands straight on its can
    def fitting(t, x, y, z):
        g.drum("Accent", (t * x, y, z), (t * (x + 0.4), y, z), [(0, 0.44), (1, 0.44)], 10)
        g.drum("Detail", (t * (x + 0.38), y, z), (t * (x + 0.66), y, z), [(0, 0.34), (1, 0.28)], 10)

    for t in (1, -1):
        for y0, z0, y1, z1 in ((-18.6, -3.65, -15.4, -4.1), (-12.2, -4.35, -9.0, -4.1)):
            zm = min(z0, z1) - 0.15
            fitting(t, 1.15, y0, z0)
            fitting(t, 1.15, y1, z1)
            g.pipe([(t * 1.7, y0, z0), (t * 2.25, y0 + 0.5, z0), (t * 2.3, (y0 + y1) / 2, zm), (t * 2.25, y1 - 0.5, z1), (t * 1.7, y1, z1)], 0.24, "Hardware")
            g.collar("Detail", (t * 2.3, (y0 + y1) / 2, zm), Y, 0.4, 0.45)
        fitting(t, 1.15, -5.8, -3.65)
        fitting(t, 1.45, -2.9, -2.3)
        g.pipe([(t * 1.7, -5.8, -3.65), (t * 2.25, -5.3, -3.6), (t * 2.35, -4.0, -2.9), (t * 2.0, -2.9, -2.3)], 0.24, "Hardware")
    return g.b
