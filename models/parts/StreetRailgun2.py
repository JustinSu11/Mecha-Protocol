"""Long Fingers: a garage-built railgun with two long flat cobalt blades, and five cells fanned out behind like an open hand.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V
from parts.StreetRailgun import MESHES, PAINTS, Street

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
PLAIN = 9800


def build():
    g = Street("StreetRailgun2")

    # ---------------- two flat blades that taper to the muzzle: cobalt covers over a dark core, striped flanks
    def outer(y):  # the outer edge of a blade
        pts = ((-4.5, 4.0), (3.0, 3.9), (12.0, 3.15), (23.4, 1.9))
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if y <= b:
                return u + (v - u) * (y - a) / (b - a)
        return pts[-1][1]

    def half(y):  # its half width
        return 1.75 - (y + 4.5) / 28 * 0.85

    for s in (1, -1):

        def z(a, b):
            return sorted((s * a, s * b))

        g.bar("Hardware", [(y, -half(y) + 0.3, half(y) - 0.3, *z(1.1, outer(y) - 0.3)) for y in (-4.5, 3.0, 12.0, 23.4)])
        for y0, y1 in ((-4.4, 3.6), (4.0, 12.0), (12.5, 20.6)):
            g.bar("Primary", [(y, -half(y), half(y), *z(1.35, outer(y))) for y in (y0, y1)], 0.55)
            mid = (y0 + y1) / 2
            zm = s * (1.35 + outer(mid)) / 2
            tilt = math.atan((outer(y0) - outer(y1)) / (y1 - y0)) / 2
            for t in (1, -1):
                lean = math.atan((half(y0) - half(y1)) / (y1 - y0))
                f = face((t * (half(mid) + 0.02), mid, zm), (-t * math.sin(lean), math.cos(lean), -s * math.sin(tilt)), Z, (t, 0, 0))
                if y0 < 12:
                    g.stripes(f, y1 - y0 - 1.3, 0.26, 0.34, 0.06)
                else:  # the front length: shorter stripes, a ring bolt at each end of them
                    at = lambda y: face((t * (half(y) + 0.02), y, s * (1.35 + outer(y)) / 2), (-t * math.sin(lean), math.cos(lean), -s * math.sin(tilt)), Z, (t, 0, 0))
                    g.stripes(at(16.4), 4.4, 0.26, 0.34, 0.06)
                    for y in (13.45, 19.5):
                        g.hole(at(y), 0, 0, 0.0, 0.25)
        # the bright contact rail on the gap side, and a shoe at the muzzle
        g.blk("Detail", -0.55, 0.55, 2.8, 23.4, *z(0.85, 1.15), 0.1)
        g.bar("Secondary", [(20.9, -1.1, 1.1, *z(1.05, 2.55)), (23.0, -0.95, 0.95, *z(1.05, 2.15))], 0.4)
        g.blk("Hardware", -0.85, 0.85, 23.0, 23.95, *z(1.0, 1.95), 0.25)
        g.blk("Accent", -1.0, 1.0, 22.4, 22.75, *z(0.95, 2.4), 0.2)
        # a polished pipe along the outer edge, in V-bands, with heat tint
        zs = [(-3.8, outer(-3.8) + 0.55), (3.0, outer(3.0) + 0.55), (11.0, outer(11.0) + 0.55)]
        g.pipe([(0, -5.6, s * 3.5)] + [(0, y, s * w) for y, w in zs], 0.55, "Detail", 1, 8)
        for y in (-2.6, 1.4, 5.2, 8.8):
            g.vband((0, y, s * (outer(y) + 0.55)), Y, 0.56, 0.55, (1, 0, 0))
        d = Vector((0, 8, s * (outer(11.0) - outer(3.0)))).normalized()
        g.tip((0, 11.0, s * zs[2][1]), d, 2.6, 0.55)
        # the front length of the outer edge: a vent plate with three slots, a band, then twin stripes to the front clamp
        rise = (outer(20.0) - outer(13.0)) / 7.0

        def lie(y, x=0.0):  # on the sloping outer edge
            return face((x, y, s * outer(y)), X, (0, 1, s * rise), (0, -rise, s))

        f = lie(15.2)
        g.plate("Secondary", f, 1.7, 2.6, 0.26, 0.35)
        for v in (-0.72, 0.0, 0.72):
            g.k.slab("Hardware", f @ Matrix.Translation((0, v, 0.2)), box(-0.55, -0.18, 0.55, 0.18), 0.14, 0.03)
        g.bar("Detail", [(y, -half(y) - 0.14, half(y) + 0.14, *z(outer(y) - 0.45, outer(y) + 0.22)) for y in (17.0, 17.7)], 0.3)
        for x in (-0.32, 0.32):
            g.bar("Secondary", [(y, x - 0.17, x + 0.17, *z(outer(y) - 0.1, outer(y) + 0.16)) for y in (17.95, 20.3)], 0.05)

    # ---------------- three clamps: a white yoke on each flank, a saddle outside each blade
    for y in (3.8, 12.25, 20.75):
        w, h = half(y), outer(y)
        for t in (1, -1):
            f = g.side(t, w + 0.05, y, 0)
            g.plate("Secondary", f, 1.25, 2 * h + 0.2, 0.42, 0.4)
            g.stud(f, 0, 0, 0.42, 0.3)
            for v in (-h + 0.5, h - 0.5):
                g.stud(f, 0, v, 0.42, 0.25)
        for s in (1, -1):
            g.blk("Hardware", -w - 0.3, w + 0.3, y - 0.45, y + 0.45, *sorted((s * (h - 0.1), s * (h + 0.3))), 0.15)

    # ---------------- the yoke at the bearing
    g.blk("Hardware", -1.5, 1.5, -4.5, 2.6, -1.1, 1.1, 0.3)
    g.blk("Detail", -1.65, 1.65, 1.8, 2.7, -1.2, 1.2, 0.3)
    g.bearing(1.4)

    # ---------------- the palm: a heavy block that all five cells grow out of
    g.blk("Hardware", -2.3, 2.3, -11.8, -4.4, -3.6, 3.6, 1.0)
    for y in (-11.9, -5.2):
        g.blk("Gold", -2.55, 2.55, y, y + 0.8, -3.85, 3.85, 1.1)
    g.blk("Detail", -2.45, 2.45, -8.6, -8.0, -3.75, 3.75, 1.05)
    for t in (1, -1):
        f = g.side(t, 2.3, -8.1, 0)
        g.drilled(f, 5.4, 4.4, [(x, v) for x in (-1.6, 0, 1.6) for v in (-1.15, 1.15)], 0.42, "Secondary", 0.32)
        g.stripes(f, 5.0, 0.12, 0.3, 0.32)
    for s in (1, -1):
        f = face((0, -8.1, s * 3.6), Y, X, (0, 0, s))
        g.louvres(f, 3.5, 5.6, 4)
        for x in (-1.9, 1.9):
            g.coilover((x, -11.4, s * 4.3), (x, -4.6, s * 4.3), 0.55, 4, 8, 3)
            for y in (-11.4, -4.6):
                g.blk("Primary", x - 0.4, x + 0.4, y - 0.4, y + 0.4, *sorted((s * 3.3, s * 4.35)), 0.15)

    # ---------------- the open hand: five slim cells fanned out sideways with air between them, the middle one longest
    for i in range(-2, 3):
        a = Vector((i * 0.68, -11.6, 0))
        b = Vector((i * 2.14, -(23.55 - (0, 0.9, 2.9)[abs(i)]), 0))
        d = (b - a).normalized()
        L = (b - a).length
        at = lambda k: a + d * k
        g.rod("Gold", a, at(1.9), 0.5, 8)
        g.collar("Detail", at(0.7), d, 0.72, 0.55)
        g.drum("Secondary", at(1.7), at(L - 1.0), [(0, 0.56), (0.06, 0.7), (0.94, 0.7), (1, 0.56)], 14)
        if abs(i) < 2:
            for k in (4.6, L - 1.75):
                g.drum("Primary", at(k - 0.5), at(k + 0.5), [(0, 0.9), (1, 0.9)], 14)
        else:  # the outer cells sit in two clamps on the bars: cobalt shell, dark core, a white collar before and behind
            for y, inner in ((-18.3, 1.0), (-14.2, 0.8)):  # the rear one is narrow toward its neighbour
                k = (y - a.y) / d.y
                m = along(at(k), at(k + 1))
                side = Vector((-d.y, d.x, 0))  # square to the cell
                for ch, w, h, u, v, cut in (("Hardware", 0.88, 1.02, -0.62, 0.62, 0.35), ("Primary", 1.0, 1.2, -0.42, 0.42, 0.45)):
                    near = min(w, inner - (1.0 - w))
                    lo, hi = (-near, w) if side.x * i > 0 else (-w, near)
                    g.k.loft(ch, FLAT, [[tuple(at(k + j) + side * p + Vector(Z) * q) for p, q in box(lo, -h, hi, h, cut)] for j in (u, v)])
                for j in (-0.82, 0.82):
                    g.drum("Secondary", at(k + j - 0.24), at(k + j + 0.24), [(0, 0.9), (1, 0.9)], 14)
                out = side if side.x * i > 0 else -side
                g.hole(along(at(k), at(k) + out), 0, 0, 1.0, 0.27)
        g.collar("Detail", at((L + 0.9) / 2), d, 0.86, 0.45)
        g.drum("Detail", at(L - 1.1), at(L - 0.45), [(0, 0.84), (0.5, 0.84), (1, 0.55)], 10)
        g.rod("Hardware", at(L - 0.5), at(L - 0.2), 0.45, 8)
        g.rod("Accent", at(L - 0.25), at(L + 0.05), 0.28, 8)

    # ---------------- the two flat bars that hold the fingers, above and below, ending in the outer clamps
    for y, w in ((-18.3, 3.85), (-14.2, 2.45)):
        for s in (1, -1):
            g.blk("Gold", -w, w, y - 0.45, y + 0.45, *sorted((s * 0.85, s * 1.4)), 0.12)
            for i in range(-2, 3):
                x = i * (0.68 + 1.46 * (-11.6 - y) / 11.3)
                g.stud(g.top(s, x, y, 1.4), 0, 0, 0.0, 0.34)
    # the back wall of the palm: a striped cobalt plate above and below the cells, with the port that feeds the middle finger
    for s in (1, -1):
        f = g.end(-1, 0, -11.9, s * 2.45)
        g.plate("Primary", f, 4.0, 1.9, 0.32, 0.5)
        for u in (-1.02, -0.68, 0.68, 1.02):
            g.k.slab("Secondary", f @ Matrix.Translation((u + (0.04 if u > 0 else -0.04), 0, 0.28)), box(-0.12, -0.9, 0.12, 0.9), 0.14, 0.02)
        for u in (-1.6, 1.6):
            for v in (-0.56, 0.56):
                g.stud(f, u, v, 0.3, 0.24)
        g.drum("Detail", (0, -12.1, s * 2.45), (0, -12.75, s * 2.45), [(0, 0.62), (0.6, 0.62), (1, 0.45)], 10)
        g.hose([(0, -12.6, s * 2.45), (0, -13.4, s * 2.45), (0, -15.6, s * 2.2), (0, -18.3, s * 2.05), (0, -19.8, s * 1.4), (0, -20.4, s * 0.7)], 0.3, "Hardware", 2.4)
    return g.b
