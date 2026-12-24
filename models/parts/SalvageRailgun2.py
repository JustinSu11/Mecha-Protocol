"""Twin Cell: two fat round capacitors side by side, feeding two rails that taper to a flat point, built from donor pieces.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import ratchet, strap
from parts.SalvageRailgun import MESHES, PAINTS, Salvage

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
PLAIN = 9800
CX, R = 2.45, 2.36


def build():
    j = Salvage("SalvageRailgun2")
    k = j.k

    # ------------- two round capacitors, each from another machine
    for s, (body, cap, patch) in ((1, ("Accent", "Primary", "Secondary")), (-1, ("Accent", "Secondary", "Primary"))):
        x = s * CX
        j.drum(body, (x, -22.6, 0), (x, -7.0, 0), [(0, R - 0.45), (0.03, R), (0.97, R), (1, R - 0.45)], 16)
        for y in (-20.0, -14.6, -9.4):  # clamp bands
            j.drum("Hardware", (x, y - 0.35, 0), (x, y + 0.35, 0), [(0, R + 0.17), (1, R + 0.17)], 16)
        for y in (-21.6, -7.9):
            j.drum("Ivory", (x, y - 0.25, 0), (x, y + 0.25, 0), [(0, R + 0.12), (1, R + 0.12)], 16)
        # the back: a bolted cap with a terminal
        j.flange((x, -22.75, 0), Y, R - 0.3, 0.4, 8, "Ivory", 14)
        j.drum(cap, (x, -22.9, 0), (x, -23.6, 0), [(0, 1.3), (0.6, 1.3), (1, 0.95)], 14)
        j.drum("Hardware", (x, -23.55, 0), (x, -23.98, 0), [(0, 0.5), (1, 0.4)], 8)
        # the front: a neck into the collar
        j.drum(cap, (x, -7.05, 0), (x, -5.9, 0), [(0, 1.75), (0.6, 1.75), (1, 1.3)], 14)
        # the outer flank: a donor's plate with a name of its own, and a row of cooling fins
        f = j.side(s, CX + R - 0.25, -17.3, 0)
        j.plate(patch, f, 4.4, 2.7, 0.26, 0.6)
        j.studs(f, 3.6, 1.9, 0.24, 0.22)
        j.number(f @ Matrix.Translation((0, 0, 0.26)), "29" if s > 0 else "71", 1.7, "Hardware", 3 if s > 0 else 5)
        for i in range(4):
            y = -13.1 + i * 0.8
            j.blk("Ivory" if s > 0 else "Primary", *sorted((s * (CX + R - 0.3), s * 4.98)), y - 0.18, y + 0.18, -1.35, 1.35, 0.15)
        # top and underside of each drum: a hatch
        for t in (1, -1):
            g = j.top(t, x, -17.3, R - 0.08)
            j.plate(patch if t > 0 else cap, g, 2.3, 3.6, 0.3, 0.5)
            j.studs(g, 1.5, 2.8, 0.3, 0.22)
            g = j.top(t, x, -11.9, R - 0.08)
            j.plate("Ivory" if t * s > 0 else cap, g, 2.0, 2.8, 0.3, 0.5)
            j.studs(g, 1.2, 2.0, 0.3, 0.22)

    # ------------- the cradle: a spine between the drums, saddle plates and two ratchet straps
    j.blk("Hardware", -0.9, 0.9, -22.0, -5.6, -2.1, 2.1, 0.4)
    for t, ch in ((1, "Primary"), (-1, "Secondary")):
        j.blk(ch, -1.0, 1.0, -21.4, -6.2, *sorted((t * 1.9, t * 2.6)), 0.3)
        for y in (-19.6, -14.6, -9.4):
            j.blk("Ivory", -1.5, 1.5, y - 0.6, y + 0.6, *sorted((t * 2.35, t * 2.9)), 0.25)
            for x in (-0.9, 0.9):
                j.stud(j.top(t, x, y, 2.9), 0, 0, 0, 0.24)
    for y, lv in ((-18.4, 1), (-11.0, -1)):
        pts = [(-4.95, y, -1.2), (-4.95, y, 1.2), (-3.7, y, 2.45), (-1.4, y, 2.75), (1.4, y, 2.75), (3.7, y, 2.45), (4.95, y, 1.2),
               (4.95, y, -1.2), (3.7, y, -2.45), (1.4, y, -2.75), (-1.4, y, -2.75), (-3.7, y, -2.45)]  # fmt: skip
        if lv < 0:  # this one goes under the fins' side plates
            pts = [(p[0] * 0.965, p[1], p[2]) for p in pts]
        strap(k, pts, Y, 0.75, 0.2, "Gold")
        ratchet(k, (2.1 * lv, y, 2.85), X, Z, 0.6)

    # ------------- the collar and the axle block, with plates that reach over both drums
    j.blk("Ivory", -4.4, 4.4, -6.1, -4.9, -2.9, 2.9, 1.3)
    for t in (1, -1):
        f = j.end(t, 0, -6.1 if t < 0 else -4.9, 0)
        for x in (-3.4, -1.2, 1.2, 3.4):
            for z in (-2.2, 2.2):
                if t > 0 or abs(x) < 2:
                    j.stud(f, x, z, 0, 0.3)
    j.blk("Hardware", -1.55, 1.55, -1.9, 1.9, -1.25, 1.25, 0.2)
    for t, ch in ((1, "Primary"), (-1, "Accent")):
        j.blk(ch, -2.3, 2.3, -5.1, 2.8, *sorted((t * 3.3, t * 4.0)), 0.6)
        j.adapter(j.top(t, 0, -1.2, 3.97), 3.6, 4.4, 0.3)
        for x in (-1, 1):
            j.blk("Ivory", *sorted((x * 1.5, x * 2.3)), -2.4, 2.4, *sorted((t * 1.0, t * 3.4)), 0.2)
            for y in (-1.6, 1.6):
                j.stud(j.side(x, 2.3, y, t * 2.7), 0, 0, 0, 0.3)
    j.bearing(1.5, 2.3)

    # ------------- two rails that taper to a flat point
    def outer(y):
        return 3.8 + (1.75 - 3.8) * max(0.0, y - 2.0) / 22.0

    def wide(y):
        return 1.9 + (0.9 - 1.9) * max(0.0, y - 2.0) / 22.0

    for t, (accent, mid) in ((1, ("Primary", "Accent")), (-1, ("Primary", "Secondary"))):
        j.taper("Hardware", [(y, wide(y) - 0.45, 1.3, outer(y) - 0.35) for y in (-5.0, 2.0, 22.8)], 0.15, t)
        j.taper("Detail", [(-5.0, 0.55, 0.92, 1.4), (23.0, 0.4, 0.92, 1.35)], 0.1, t)  # contact strip
        for y0, y1, ch in ((2.8, 8.2, "Secondary"), (9.0, 15.4, mid), (16.2, 22.0, "Secondary")):
            # an armor shell on the back of each rail and a keel next to the gap, dark machinery between them
            j.taper(ch, [(y, wide(y) - 0.06, outer(y) - 0.85, outer(y)) for y in (y0, y1)], 0.45, t)
            j.taper(ch, [(y, wide(y) - 0.12, 1.25, 1.72) for y in (y0, y1)], 0.15, t)
            m = (y0 + y1) / 2
            for x in (-1, 1):  # side cheeks that follow the taper, a dark slot in each
                k.loft(accent if x * t > 0 else "Ivory", FLAT, [
                    [(x * u, y, t * z) for u, z in ((wide(y) - 0.5, 1.6), (wide(y) + 0.03, 1.6), (wide(y) + 0.03, outer(y) - 0.7), (wide(y) - 0.5, outer(y) - 0.7))]
                    for y in (y0 + 0.5, y1 - 0.5)
                ])  # fmt: skip
                zm = (1.6 + outer(m) - 0.7) / 2
                j.plate("Hardware", j.side(x, wide(m) + 0.03, m, t * zm), 2.0, max(0.25, (outer(m) - 2.3) * 0.5), 0.07, 0, 0.02)
                for y in (y0 + 1.2, y1 - 1.2):
                    j.stud(j.side(x, wide(y) + 0.01, y, t * (1.6 + outer(y) - 0.7) / 2), 0, 0, 0, 0.23)
            # a ridge with bolts on the back
            slope = Vector((0, y1 - y0, t * (outer(y1) - outer(y0)))).normalized()
            f = frame((0, m, t * outer(m)), X, slope) if t > 0 else frame((0, m, t * outer(m)), X, -slope)
            j.plate("Ivory" if ch != "Secondary" else accent, f, wide(m) * 1.1, 3.0, 0.2, 0.35)
            j.stud(f, 0, -1.0, 0.2, 0.22)
            j.stud(f, 0, 1.0, 0.2, 0.22)
        # the flat point
        j.taper("Accent" if t > 0 else "Primary", [(21.9, wide(22) + 0.2, 1.0, outer(22) + 0.25), (23.2, wide(23) + 0.15, 1.0, outer(23.2) + 0.1)], 0.35, t)
        j.taper("Hardware", [(23.1, 0.7, 1.05, 1.75), (24.0, 0.5, 1.05, 1.4)], 0.15, t)
        for x in (-1, 1):
            j.stud(j.side(x, wide(22.5) + 0.17, 22.5, t * 1.6), 0, 0, 0, 0.24)

    # ------------- three clamps round both rails
    for y, ch in ((6.2, "Primary"), (13.2, "Primary"), (19.6, "Primary")):
        w, h = wide(y), outer(y)
        for x in (-1, 1):
            j.blk(ch, *sorted((x * (w - 0.1), x * (w + 0.6))), y - 0.55, y + 0.55, -h - 0.3, h + 0.3, 0.25)
            for z in (-h * 0.65, h * 0.65):
                j.stud(j.side(x, w + 0.6, y, z), 0, 0, 0, 0.28)
            j.stud(j.side(x, w + 0.6, y, 0), 0, 0, 0, 0.48, "Hardware")
        for t in (1, -1):
            j.blk("Hardware", -w - 0.2, w + 0.2, y - 0.4, y + 0.4, *sorted((t * (h + 0.05), t * (h + 0.6))), 0.2)
            j.stud(j.top(t, 0, y, h + 0.6), 0, 0, 0, 0.26)

    # ------------- a cable from the top and the bottom cradle to the rails
    for s in (1, -1):
        j.cable([(s * 0.5, -7.0, s * 2.7), (s * 1.5, -5.6, s * 4.2), (s * 2.6, -1.6, s * 4.3), (s * 2.5, 2.4, s * 3.7), (s * 0.9, 4.2, s * 2.6)], 0.4)
    return j.b
