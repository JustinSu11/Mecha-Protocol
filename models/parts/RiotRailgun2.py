"""Flat Edge: a tall, narrow riot railgun like the side of a knife, two blade rails in white shields and a big sight on each flank.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.tier_riot import *  # noqa: F403
from parts.RiotRailgun import MESHES, PAINTS, Riot, V

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
PLAIN = 9800

# the outer edge of each blade, (y, how far out)
UPPER = [(-23.5, 1.3), (-18.8, 4.4), (-6.0, 4.4), (6.0, 3.9), (21.8, 2.55), (23.8, 1.4)]
LOWER = [(-20.5, 1.3), (-14.0, 4.4), (8.0, 4.25), (21.0, 2.55), (23.6, 1.4)]


def edge(line, y):
    for (a, p), (c, q) in zip(line, line[1:]):
        if y <= c:
            return p + (q - p) * max(0, y - a) / (c - a)
    return line[-1][1]


def blade(j, ch, s, line, x, y0, y1, inner, out=0.0, cut=0.2):
    """A piece of a blade from y0 to y1: from `inner` out to the knife edge, pulled in by -`out`."""
    ys = [y0] + [y for y, _ in line if y0 < y < y1] + [y1]
    st = [(y, x, inner, max(inner + 0.35, edge(line, y) + out)) for y in ys]
    j.taper(ch, st, cut, s)


def rim(j, s, line, y0, y1, n, wide=1.5, up=0.0):
    """A black and yellow strip that lies on the knife edge between y0 and y1."""
    a, b = V(0, y0, s * (edge(line, y0) + up)), V(0, y1, s * (edge(line, y1) + up))
    u = (b - a).normalized()
    j.warn(face((a + b) / 2, u, (1, 0, 0), V(0, -u.z, u.y) * (1 if V(0, -u.z, u.y).z * s > 0 else -1)), (b - a).length, wide, n)


def build():
    j = Riot("RiotRailgun2")

    # ------------- the two blades: black, the rear third behind the yoke belongs to the breech
    for s, line in ((1, UPPER), (-1, LOWER)):
        blade(j, "Primary", s, line, 1.3, line[0][0], -5.6, 1.05, 0.0, 0.35)
        blade(j, "Primary", s, line, 0.85, -5.6, line[-1][0], 1.05, 0.0, 0.25)
        j.blk("Detail", -0.35, 0.35, -5.2, 22.8, s * 0.9, s * 1.15, 0.08)

    # ------------- the breech between the blades: two rows of round cells that look out on each flank
    j.blk("Hardware", -1.55, 1.55, -20.0, -6.0, -1.4, 1.4, 0.3)
    for s in (1, -1):
        for i in range(4):
            y = -17.6 + i * 3.0
            for z in (-1.4, 1.4):
                j.can("Hardware", (s * 1.2, y, z), (s * 2.5, y, z), 1.38, 10)
                j.can("Accent", (s * 2.45, y, z), (s * 2.8, y, z), 1.22, 10)
                j.can("Primary", (s * 2.75, y, z), (s * 3.15, y, z), 0.85, 8)
                j.drum("Detail", (s * 3.1, y, z), (s * 3.45, y, z), [(0, 0.45), (1, 0.34)], 6)
        # bars of the guard over the cells, on white end posts
        for z in (-2.75, 0.0, 2.75):
            j.blk("Detail" if z == 0 else "Primary", s * 3.3, s * 3.65, -19.6, -7.2, z - 0.18, z + 0.18, 0)
        for y in (-16.1, -13.1, -10.1):
            j.blk("Detail", s * 3.52, s * 3.78, y - 0.14, y + 0.14, -2.75, 2.75, 0)
        for y in (-19.3, -7.15):
            j.blk("Secondary", s * 1.2, s * 3.75, y - 0.45, y + 0.45, -3.0, 3.0, 0.2)
            j.row(j.side(s, 3.75, y, 0), (0, -2.2), (0, 2.2), 3, 0, 0.27)
        # the outer end of each white post: a black slot with steel bars, a warning strip, corner bolts
        for d, y in ((-1, -19.75), (1, -6.7)):
            f = j.end(d, s * 2.5, y, 0)
            j.rect("Primary", f, 1.3, 2.7, 0.22, 0.3, (0, 0.45, 0))
            for h in (-0.25, 0.45, 1.15):
                j.rect("Detail", f, 0.85, 0.32, 0.22, 0.06, (0, h, 0.22))
            j.warn(f @ Matrix.Translation((0, -1.75, 0)), 1.9, 0.75, 3)
            for x in (-0.8, 0.8):
                for h in (-2.6, 2.55):
                    j.stud(f, x, h, 0, 0.26)

        # ------------- white hinged shields on the rear of the blades, above and below the cells
        u = 1 if s > 0 else -1
        for pts in (
            [(-20.6, 2.95), (-6.2, 2.95), (-6.2, 3.95), (-18.4, 3.95)],
            [(-17.4, -2.95), (-6.2, -2.95), (-6.2, -3.95), (-13.7, -3.95)],
        ):
            g = j.side(s, 1.3, 0, 0)
            j.plate("Secondary", g, [(u * y, z) for y, z in pts][::u], 0.42, 0.14)
            zm = (pts[0][1] + pts[2][1]) / 2
            for y in (pts[0][0] + 1.6, -10.0, -7.1):
                j.stud(g, u * y, zm, 0.4, 0.3)
            j.rect("Primary", g, 2.2, 0.55, 0.2, 0.15, (u * -11.5, zm, 0.4))
        # the tail edge of each blade
        g = j.side(s, 1.3, 0, 0)
        j.plate("Secondary", g, [(u * y, z) for y, z in ((-22.2, 1.6), (-20.9, 1.6), (-19.9, 3.0), (-20.7, 3.0))][::u], 0.35, 0.1)
        for y, z in ((-21.5, 2.0), (-18.9, -2.0)):
            j.stud(g, u * y, z, 0.33 if z > 0 else 0.0, 0.32)

    for s, line in ((1, UPPER), (-1, LOWER)):
        a = line[0][0]
        rim(j, s, line, a + 0.6, line[1][0] - 0.5, 3, 2.2)
        rim(j, s, line, line[1][0] + 0.7, -11.6, 3, 2.0)
        for y in (-10.6, -7.6):
            f = j.top(s, 0, y, edge(line, y))
            j.rect("Secondary", f, 2.4, 2.1, 0.32, 0.4)
            j.row(f, (-0.6, -0.6), (0.6, 0.6), 2, 0.3, 0.25)
    j.blk("Hardware", -1.0, 1.0, -22.4, -19.6, -1.2, 1.2, 0.25)
    j.can("Accent", (0, -22.0, 0), (0, -23.2, 0), 1.0, 12)
    j.can("Primary", (0, -23.1, 0), (0, -23.8, 0), 0.65, 10)

    # ------------- the yoke and the bearing
    j.blk("Hardware", -1.45, 1.45, -2.3, 2.3, -2.2, 2.2, 0.35)
    j.bearing(1.2, 2.15)

    # ------------- white shields on the rails, dark ribs in the gaps between them
    for s, line in ((1, UPPER), (-1, LOWER)):
        for y0, y1 in ((-4.9, 2.4), (4.9, 10.4), (13.2, 17.8)):
            blade(j, "Secondary", s, line, 1.12, y0, y1, 1.55, -0.45, 0.18)
            n = max(2, int((y1 - y0) / 2.6))
            for x in (1, -1):
                f = j.side(x, 1.12, 0, 0)
                for i in range(n):
                    y = y0 + 0.8 + (y1 - y0 - 1.6) * i / (n - 1)
                    j.stud(f, x * y, s * 1.95, 0, 0.25)
                    j.stud(f, x * y, s * (edge(line, y) - 0.95), 0, 0.25)
                # a vision slot in each shield
                m = (y0 + y1) / 2
                j.rect("Primary", f, min(3.4, y1 - y0 - 2.4), 0.5, 0.2, 0.12, (x * m, s * (1.55 + edge(line, m) - 0.45) / 2, -0.02))
        rim(j, s, line, -5.0, 1.4, 4, 1.45, 0.0)
        rim(j, s, line, 6.6, 10.2, 3, 1.4, 0.0)
        rim(j, s, line, 14.0, 18.0, 3, 1.3, 0.0)
        for y in (20.9, 22.0):
            blade(j, "Accent" if y < 21.5 else "Detail", s, line, 1.0, y - 0.35, y + 0.35, 1.3, 0.14, 0.15)

    # ------------- three clamps
    for y in (3.6, 11.8, 19.2):
        a, b = edge(UPPER, y), edge(LOWER, y)
        for x in (1, -1):
            j.blk("Hardware", x * 0.8, x * 1.55, y - 0.5, y + 0.5, -b - 0.15, a + 0.15, 0.15)
            f = j.side(x, 1.55, y, 0)
            for z in (-b + 0.55, -1.6, 1.6, a - 0.55)[:: 1 if y < 15 else 3]:
                j.stud(f, 0, z, 0, 0.3)
        for s, line in ((1, UPPER), (-1, LOWER)):
            o = edge(line, y)
            j.blk("Accent", -1.75, 1.75, y - 0.7, y + 0.7, s * (o - 0.05), s * (o + 0.55), 0.2)
            for x in (-1.1, 1.1):
                j.stud(j.top(s, x, y, o + 0.55), 0, 0, 0, 0.28)

    # ------------- a big sight on each flank, above the cells
    for s in (1, -1):
        x, z = s * 2.6, 3.55
        j.drum("Primary", (x, -15.6, z), (x, 3.6, z), [(0, 0.75), (0.02, 1.0), (0.16, 1.0), (0.18, 0.72), (0.76, 0.72), (0.79, 0.92), (1, 0.92)], 12)
        for y, ch, r in ((-15.0, "Accent", 1.15), (-12.7, "Detail", 1.12), (-8.6, "Detail", 0.9), (-6.3, "Accent", 0.9), (-4.0, "Detail", 0.9), (-1.6, "Detail", 0.9), (-10.65, "Detail", 0.9), (1.55, "Accent", 1.12)):
            j.can(ch, (x, y - 0.3, z), (x, y + 0.3, z), r, 12)
        # a square hood over the lens
        j.blk("Secondary", x - 1.1, x + 1.1, 2.6, 6.2, z - 1.15, z + 1.15, 0.45)
        j.can("Accent", (x, 6.1, z), (x, 6.55, z), 0.85, 12)
        j.can("Primary", (x, 6.4, z), (x, 6.7, z), 0.55, 10)
        for y in (3.3, 5.5):
            j.stud(j.side(s, 3.7, y, z), 0, 0, 0, 0.3)
            j.stud(j.top(1, x, y, z + 1.15), 0, 0, 0, 0.3)
        j.drum("Detail", (x, -16.0, z), (x, -15.5, z), [(0, 0.5), (1, 0.6)], 10)
        for y in (-10.6, 1.2):
            j.blk("Hardware", s * 0.8, s * 2.6, y - 0.55, y + 0.55, z - 0.45, z + 0.35, 0.1)
            j.blk("Detail", x - 0.95, x + 0.95, y - 0.4, y + 0.4, z - 1.0, z - 0.55, 0.1)
    return j.b
