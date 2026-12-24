"""Bridge Rail: a siege railgun built as a bridge of steel, two open trusses that run the whole length to one heavy weight at the far end.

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


def diagonal(j, x, a, b, w=0.44, t=0.45, ch="Secondary"):
    """One flat brace in the plane of a truss, from a = (y, z) to b."""
    a, b = Vector((0, a[0], a[1])), Vector((0, b[0], b[1]))
    u = (b - a).normalized()
    n = Vector((0, -u.z, u.y)) * w / 2
    X_ = Vector((x, 0, 0))
    half = Vector((t / 2, 0, 0))
    j.k.loft(ch, FLAT, [[p + X_ + h + n * k for h, k in ((-half, -1), (half, -1), (half, 1), (-half, 1))] for p in (a, b)])


def truss(j, k, y0, y1, z0, z1, bay, x):
    """The braces and posts of one girder, on both flanks: z0 to z1 is the open height between the chords, k = -1 under the middle."""
    n = max(1, round((y1 - y0) / bay))
    step = (y1 - y0) / n
    for s in (1, -1):
        for i in range(n):
            a, b = y0 + step * i, y0 + step * (i + 1)
            lo, hi = (z0, z1) if i % 2 == 0 else (z1, z0)
            diagonal(j, s * x, (a, k * lo), (b, k * hi))
        for i in range(n + 1):
            y = y0 + step * i
            diagonal(j, s * (x + 0.06), (y, k * (z0 - 0.1)), (y, k * (z1 + 0.1)), 0.42, 0.5, "Primary")
            # a gusset plate with one huge rivet where the braces meet, at every other post
            if i % 2:
                continue
            z = z0 if i % 2 == 0 else z1
            f = j.side(s, x + 0.26, y, k * (z + 0.1))
            j.plate("Primary", f, box(-0.55, -0.4, 0.55, 0.4, 0.22), 0.24, 0.07)
            j.rivet(f, 0, 0, 0.24, 0.3)


def build():
    j = Siege("SiegeRailgun3")

    # ------------- the two girders: an inner and an outer chord each, open braces between
    for k in (1, -1):
        # the rail itself: a black chord, and the bright conductor that looks into the gap
        j.blk("Hardware", -1.45, 1.45, -8.0, 23.0, k * 0.95, k * 1.6, 0.2)
        j.blk("Detail", -0.45, 0.45, -5.0, 22.8, k * 0.65, k * 1.05, 0.08)
        # outer chord, thicker at the root
        for y0, y1, w, z in ((-20.0, -5.0, 1.75, 3.75), (-5.0, 8.0, 1.6, 3.65), (8.0, 21.5, 1.4, 3.5)):
            j.blk("Secondary", -w, w, y0, y1, k * z, k * (z + 0.5), 0.2)
        # slab caps over the outer chord, stepped and riveted
        for y, z, L in ((-1.8, 4.15, 3.2), (13.0, 4.0, 3.4)):
            f = j.top(k, 0, y, z)
            j.plate("Primary", f, box(-L / 2, -1.55, L / 2, 1.55, 0.4), 0.3)
            j.plate("Secondary", f @ Matrix.Translation((0, 0, 0.3)), box(-L / 2 + 0.45, -1.05, L / 2 - 0.45, 1.05, 0.3), 0.26)
            j.rivets(f, [(u, v) for u in (-L / 2 + 0.95, L / 2 - 0.95) for v in (-0.6, 0.6)], 0.56, 0.3)
        for y, z in ((4.6, 4.15), (18.4, 4.0)):
            j.key(j.top(k, 0, y, z), 2.6, 1.5, 0.45)
        truss(j, k, 4.0, 21.2, 1.6, 3.55, 2.85, 1.0)
        truss(j, k, -5.6, 2.4, 1.6, 3.7, 2.7, 1.1)

    # ------------- the breech: girders in slab roofs, two long capacitor cells a side in the open middle
    j.blk("Hardware", -1.5, 1.5, -20.0, -7.4, -1.1, 1.1, 0.3)
    for k in (1, -1):
        truss(j, k, -18.0, -7.4, 1.6, 3.8, 2.65, 1.3)
        for y in (-16.4, -10.4):
            g = j.stack(j.top(k, 0, y, 4.2), 5.2, 4.2, 0.9, 0.2, 0.42, 0.3, lower="Primary", upper="Secondary")
            j.key(g, 1.6, 1.2, 0.2)
    for s in (1, -1):
        for z in (-1.22, 1.22):
            x = s * 2.9
            j.drum("Secondary", (x, -19.0, z), (x, -8.0, z), [(0, 1.2), (1, 1.2)])
            for y in (-18.4, -15.8, -11.2, -8.6):
                j.can("Accent", (x, y - 0.28, z), (x, y + 0.28, z), 1.36)
            j.can("Hardware", (x, -8.1, z), (x, -7.4, z), 0.75)
            j.can("Detail", (x, -7.5, z), (x, -7.0, z), 0.42)
            j.tube([(x, -7.2, z), (s * 2.0, -5.8, z), (s * 0.9, -5.2, z * 0.8)], 0.26)
        # a slab strap over both cells, keyed to the girders
        j.blk("Primary", s * 1.2, s * 4.25, -14.6, -12.4, -2.75, 2.75, 0.5)
        f = j.side(s, 4.25, -13.5, 0)
        j.plate("Secondary", f, box(-0.8, -1.95, 0.8, 1.95, 0.4), 0.32)
        j.rivets(f, [(0, -1.25), (0, 1.25)], 0.32, 0.42)
        j.key(f @ Matrix.Translation((0, 0, 0.3)), 1.4, 0.9, 0.24, "Accent", False)

    # ------------- the heavy weight at the far end: stepped slabs, bands, a keyed back plate
    j.blk("Hardware", -3.3, 3.3, -19.3, -17.8, -3.9, 3.9, 1.2)
    j.blk("Primary", -4.1, 4.1, -23.0, -19.0, -4.5, 4.5, 1.7)
    j.blk("Accent", -4.4, 4.4, -19.9, -19.35, -4.65, 4.65, 1.85)
    j.blk("Secondary", -4.65, 4.65, -22.3, -20.3, -4.74, 4.74, 2.0)
    for s in (1, -1):
        f = j.side(s, 4.65, -21.3, 0)
        j.rivets(f, [(0, -1.9), (0, 1.9)], 0, 0.55)
        j.key(f, 1.6, 2.0, 0.3, "Primary", False)
        for k in (1, -1):
            j.rivet(j.top(k, s * 1.6, -21.3, 4.74), 0, 0, 0, 0.3)
    g = j.stack(j.end(-1, 0, -23.0, 0), 6.6, 7.6, 1.8, 0.24, 0.6, 0.48, lower="Secondary", upper="Primary")
    j.key(g, 2.6, 2.0, 0.34)
    # buttress ribs from the weight to the girders
    for s in (1, -1):
        for k in (1, -1):
            j.buttress((s * 1.6, -17.9, k * 3.2), (s * 1.6, -14.8, k * 3.2), (s, 0, 0), 1.7, 0.6, "Primary")

    # ------------- the yoke and the bearing
    j.blk("Primary", -1.7, 1.7, -2.4, 2.4, -2.6, 2.6, 0.45)
    for k in (1, -1):
        j.blk("Primary", -1.9, 1.9, -1.7, 1.7, k * 2.5, k * 4.25, 0.3)
        g = j.stack(j.top(k, 0, 0, 4.25), 3.6, 3.2, 0.7, 0.18, 0.34, 0.28)
    j.bearing(1.2, 2.3)

    # ------------- two clamps along the bridge: posts across the gap and caps
    for y, z in ((9.6, 4.0), (17.0, 4.0)):
        for s in (1, -1):
            j.blk("Primary", s * 1.2, s * 1.95, y - 0.6, y + 0.6, -z + 0.2, z - 0.2, 0.2)
            j.key(j.side(s, 1.95, y, 0), 1.2, 2.2, 0.36)
            j.blk("Primary", -2.0, 2.0, y - 0.75, y + 0.75, s * (z - 0.5), s * (z + 0.3), 0.25)
            j.rivets(j.top(s, 0, y, z + 0.3), [(0, -1.2), (0, 1.2)], 0, 0.34)

    # ------------- the muzzle: one heavy end frame on each rail, as on the pier of a bridge
    for k in (1, -1):
        j.blk("Primary", -2.2, 2.2, 20.9, 23.0, k * 0.85, k * 4.35, 0.6)
        j.blk("Accent", -2.45, 2.45, 21.5, 22.4, k * 1.3, k * 4.6, 0.5)
        j.blk("Hardware", -1.4, 1.4, 22.95, 23.8, k * 1.0, k * 3.0, 0.35)
        f = j.end(1, 0, 23.0, k * 3.6)
        j.rivets(f, [(-1.2, 0), (1.2, 0)], 0, 0.42, "Detail")
        for s in (1, -1):
            j.rivets(j.side(s, 2.45, 21.95, k * 2.9), [(0, -0.8), (0, 0.8)], -0.02, 0.3, "Detail")

    # ------------- two round hoses along the outside, as handrails, on short stands
    for k in (1, -1):
        j.tube([(0, 4.6, k * 4.2), (0, 5.6, k * 4.5), (0, 8.9, k * 4.5)], 0.22, "Primary", 2.0)
    return j.b
