"""Star Vane: a riot railgun on a round shaft with a star of long cooling vanes, wide jaws at the muzzle and the sight underneath.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.tier_riot import *  # noqa: F403
from parts.RiotRailgun import MESHES, PAINTS, Riot, V

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
PLAIN = 9800

# the outer edge of a rail: it opens into a wide jaw at the muzzle
JAW = [(-5.6, 2.3), (7.0, 2.5), (12.0, 2.7), (16.0, 3.9), (19.0, 4.0), (23.4, 1.7)]


def jaw(y):
    for (a, p), (c, q) in zip(JAW, JAW[1:]):
        if y <= c:
            return p + (q - p) * max(0, y - a) / (c - a)
    return JAW[-1][1]


def radial(a):
    return V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))


def plank(j, ch, a, pts, t0, t1):
    """A flat piece on a plane through the shaft at the angle a: (y, radius) points, from t0 to t1 across."""
    o, n = radial(a)
    j.k.loft(ch, FLAT, [[o * r + n * t + V(0, y, 0) for y, r in pts] for t in (t0, t1)])


def octa(j, ch, y0, y1, r0, r1):
    """A flat eight-sided hoop, with a corner on each vane."""
    j.drum(ch, (0, y0, 0), (0, y1, 0), [(0, r0), (0, r1), (1, r1), (1, r0), (0, r0)], 8)


def build():
    j = Riot("RiotRailgun3")

    # ------------- the shaft, the end cap and the buffer
    j.drum("Primary", (0, -22.0, 0), (0, -5.0, 0), [(0, 1.5), (0.03, 1.8), (0.97, 1.8), (1, 1.5)], 16)
    j.drum("Secondary", (0, -23.0, 0), (0, -21.6, 0), [(0, 1.8), (0.3, 2.25), (0.8, 2.25), (1, 2.0)], 8)
    j.drum("Accent", (0, -23.5, 0), (0, -22.9, 0), [(0, 1.3), (0.4, 1.6), (1, 1.6)], 12)
    j.drum("Hardware", (0, -23.9, 0), (0, -23.4, 0), [(0, 0.8), (1, 1.0)], 12)
    f = j.end(-1, 0, -23.0, 0)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        j.stud(f, math.cos(a) * 1.65, math.sin(a) * 1.65, -0.02, 0.27)

    # ------------- the star of cooling vanes: white, each with a warning edge and bolts
    for i in range(8):
        a = TAU * i / 8
        o, n = radial(a)
        outer = 4.75 if i % 2 == 0 else 4.55
        plank(j, "Secondary", a, [(-22.0, 1.6), (-9.6, 1.6), (-12.0, outer - 0.45), (-21.0, outer - 0.1), (-22.6, 3.4)], -0.27, 0.27)
        # warning paint on the tail end of every second vane only, in two broad bands: the star stays white
        r = lambda y: outer - 0.2 - 0.25 * (y + 20.0) / 8.0
        for y0, y1, ch in ((-20.2, -18.0, "Accent"), (-18.0, -16.4, "Primary")) if i % 2 == 0 else ():
            plank(j, ch, a, [(y0, r(y0) - 0.75), (y1, r(y1) - 0.75), (y1, r(y1) + 0.2), (y0, r(y0) + 0.2)], -0.4, 0.4)
        for m in (1, -1):
            f = face(o * 2.95 + n * m * 0.27, Y, o, n * m)
            u = (f.to_3x3() @ V(1, 0, 0)).y  # a face that looks the other way runs backward
            for y in (-18.0, -14.2, -11.9):
                j.stud(f, u * y, 0, 0, 0.3)
            j.rect("Primary", f, 5.4, 0.6, 0.22, 0.2, (u * -15.4, -0.25, 0))
            j.rect("Detail", f, 0.7, 1.3, 0.24, 0.2, (u * -11.9, 0.85, 0))
    # two hoops hold the vanes: the cage of the grade
    for y in (-20.9, -11.2):
        octa(j, "Hardware", y - 0.35, y + 0.35, 2.35, 2.95)
        for i in range(8):
            a = TAU * i / 8
            o, n = radial(a)
            j.drum("Detail", o * 2.75 + V(0, y - 0.55, 0), o * 2.75 + V(0, y + 0.55, 0), [(0, 0.42), (1, 0.42)], 6)

    # ------------- the capacitor cells: a ring of eight cans in front of the vanes
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        o, n = radial(a)
        c = o * 2.75

        def at(y, c=c):
            return c + V(0, y, 0)

        j.can("Secondary", at(-9.6), at(-5.9), 0.98, 10)
        j.can("Accent", at(-8.7), at(-8.1), 1.08, 10)
        j.can("Detail", at(-7.3), at(-6.9), 1.06, 10)
        j.can("Primary", at(-6.2), at(-5.4), 0.75, 8)
        j.drum("Detail", at(-5.45), at(-5.0), [(0, 0.42), (1, 0.3)], 6)
    j.drum("Hardware", (0, -10.3, 0), (0, -9.4, 0), [(0, 3.2), (0.2, 3.55), (0.8, 3.55), (1, 3.2)], 16)
    j.drum("Detail", (0, -5.3, 0), (0, -4.7, 0), [(0, 2.8), (1, 2.5)], 16)

    # ------------- the yoke and the bearing
    j.blk("Hardware", -1.45, 1.45, -2.3, 2.3, -2.3, 2.3, 0.35)
    j.bearing(1.2, 2.15)
    # white guards on the rails between the cells and the yoke; the air between the rails stays open
    for x in (1, -1):
        for z in (1, -1):
            j.blk("Secondary", x * 0.55, x * 1.2, -4.9, -2.2, z * 1.3, z * 2.45, 0.2)
            f = j.side(x, 1.2, -3.55, z * 1.88)
            for u in (-0.75, 0.75):
                j.stud(f, u, 0, 0, 0.3)

    # ------------- two rails: a black bar, a conductor to the gap, white jaws that open at the muzzle
    for s in (1, -1):
        j.blk("Hardware", -0.65, 0.65, -5.6, 23.0, s * 1.1, s * 2.0, 0.15)
        j.blk("Detail", -0.3, 0.3, -5.0, 23.3, s * 0.9, s * 1.2, 0.08)
        for y0, y1, w in ((-1.9, 2.6, 1.0), (5.0, 8.8, 1.1), (11.4, 22.6, 1.3)):
            ys = [y0] + [y for y, _ in JAW if y0 < y < y1] + [y1]
            j.taper("Secondary", [(y, w * (0.65 if y in (y0, y1) else 1), 1.55, jaw(y) - (0.3 if y in (y0, y1) else 0)) for y in [y0, y0 + 0.5, *ys[1:-1], y1 - 0.5, y1]], 0.3, s)
        for x in (1, -1):
            f = j.side(x, 1.0, 0, 0)
            for y in (-1.0, 1.4):
                j.stud(f, x * y, s * 2.0, 0, 0.27)
            f = j.side(x, 1.1, 0, 0)
            for y in (5.9, 7.9):
                j.stud(f, x * y, s * 2.05, 0, 0.27)
            f = j.side(x, 1.3, 0, 0)
            for y in (12.3, 14.3, 17.4, 19.9):
                j.stud(f, x * y, s * 2.15, 0, 0.28)
            # a dark inlay in the jaw
            u = 1 if x > 0 else -1
            j.plate("Primary", f, [(u * y, s * z) for y, z in ((14.6, 2.55), (19.6, 2.55), (18.4, 3.35), (16.0, 3.35))][:: u * s], 0.22, 0.1)
        # warning edges on the outside of the jaws, and a guard plate further back
        for y0, y1, n, wide in ((-1.6, 1.8, 3, 1.3), (12.4, 15.8, 3, 1.8), (19.4, 22.2, 3, 1.7)):
            a, b = V(0, y0, s * jaw(y0)), V(0, y1, s * jaw(y1))
            u = (b - a).normalized()
            out = V(0, -u.z, u.y)
            out = out if out.z * s > 0 else -out
            j.warn(face((a + b) / 2, u, X, out), (b - a).length, wide, n)
        g = j.top(s, 0, 17.6, jaw(17.6) - 0.02)
        j.rect("Primary", g, 2.0, 2.0, 0.3, 0.35)
        j.row(g, (-0.5, -0.5), (0.5, 0.5), 2, 0.28, 0.26)
        # the tips
        j.taper("Primary", [(22.3, 0.85, 1.0, 1.9), (23.9, 0.45, 1.05, 1.5)], 0.2, s)

    # ------------- three clamps, the first with a ram bar loop
    for y in (3.8, 10.1, 21.0):
        o = jaw(y)
        j.clamp(y, 1.4, o, 1.1 if y < 15 else 1.35, 0.55)

    # ------------- the sight underneath, on two posts from the rail and the yoke
    z = -4.1
    j.drum("Primary", (0, -8.4, z), (0, 9.0, z), [(0, 0.65), (0.03, 0.82), (0.17, 0.82), (0.2, 0.55), (0.76, 0.55), (0.8, 0.82), (1, 0.82)], 12)
    for y, ch, r in ((-7.8, "Accent", 1.0), (-5.6, "Detail", 0.95), (-2.4, "Detail", 0.75), (0.2, "Detail", 0.75), (3.0, "Detail", 0.75), (6.0, "Detail", 0.95), (8.6, "Accent", 1.0)):
        j.can(ch, (0, y - 0.3, z), (0, y + 0.3, z), r, 12)
    j.drum("Detail", (0, 8.9, z), (0, 9.4, z), [(0, 0.6), (1, 0.45)], 10)
    for y, z0 in ((-4.0, -2.3), (4.9, -2.5)):
        j.blk("Hardware", -0.4, 0.4, y - 0.65, y + 0.65, z + 0.4, z0 + 0.3, 0.1)
        j.blk("Secondary", -0.95, 0.95, y - 0.8, y + 0.8, z - 0.95, z + 0.95, 0.35)
        for x in (1, -1):
            j.stud(j.side(x, 0.95, y, z), 0, 0, 0, 0.3)
    return j.b
