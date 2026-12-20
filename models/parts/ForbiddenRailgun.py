"""Null Lance: the Forbidden railgun. A plain one, and the gap between its rails is a strip of nothing with a violet edge."""

from kit.kit import Part, box
from kit.railgun import RAILS, base, mantlet, shoe
from kit.weapon import SIDES, bottom, cross, flank, flip, right, top

GRADE = "Forbidden"
GLOW = "#8a2be2"


def build():
    p = Part("ForbiddenRailgun", (10, 48, 10), seed=347)
    half, _ = RAILS["Railgun"]
    shard = [(-6.0, -1.0), (-4.6, -4.8), (0.6, -4.9), (5.2, -3.6), (4.8, 0.4), (5.8, 2.6), (2.6, 4.9), (-3.4, 4.7)]
    base(p, "Railgun", [(-5.6, 2.0), (-4.8, -3.8), (-0.6, -4.9), (4.4, -4.6), (5.8, -0.8), (4.6, 4.6), (-1.8, 4.9)], shard)

    # The strip of nothing: a black sheet in the gap, and a thin edge of light along each rail.
    p.slab("Primary", right(-0.12), [(4.6, -1.2), (21.0, -1.2), (22.6, 0), (21.0, 1.2), (4.6, 1.2)], 0.24, 0.05, both=True)
    for s in (1, -1):
        for x in (-1, 1):
            edge = [(x * 0.95, 5.6, 1.18 * s), (x * 0.95, 14.0, 1.18 * s), (x * 0.9, 22.0, 1.18 * s), (x * 0.5, 23.2, 1.2 * s)]
            p.horn("Glow", edge, [0.12, 0.14, 0.12, 0.03], 8)

    # Plates of slate that overlap towards the back. None has the same length.
    for y0, y1, z, w in ((-20.6, -12.0, 1.4, 2.7), (-13.6, -4.4, 1.0, 2.4)):
        p.armor("Primary", top(2.1), [(-w, y0), (w * 0.7, y0 + 0.9), (w, y1 - 2.0), (0.3, y1), (-w, y1 - 1.0)], z, layer="Primary", chips=1)
        p.armor("Primary", bottom(-2.1), [(-w * 0.8, y0 + 0.6), (w, y0), (w, y1 - 1.4), (-0.4, y1), (-w, y1 - 2.2)], z, chips=1)
    flank(p, 1.9, [(-19.6, -1.6), (-16.8, -3.0), (-8.0, -2.6), (-5.2, -0.4), (-7.0, 2.2), (-17.6, 2.8)], 1.5, layer="Primary", chips=1)
    for x, back, high in ((1, -23.6, 4.8), (-1, -22.4, 4.2)):
        p.horn("Primary", [(x * 3.2, -13.0, 1.2), (x * 4.1, -16.4, 2.2), (x * 4.2, -19.6, 3.4), (x * 3.6, back, high)], [1.0, 1.1, 0.7, 0.05], 6, 0.4)
        p.horn("Primary", [(x * 3.2, -14.0, -1.4), (x * 4.1, -17.0, -2.4), (x * 4.1, -19.4, -3.4), (x * 3.2, back + 0.8, -high)], [0.9, 1.0, 0.6, 0.05], 6, 0.4)
        p.horn("Accent", [(x * 3.8, -12.6, 1.6), (x * 4.6, -16.2, 2.6), (x * 4.5, -19.4, 3.8)], [0.05, 0.2, 0.04], 6)
    p.slab("Primary", cross(-19.8), box(-2.9, -3.0, 2.9, 3.0, 1.2), 1.8, 0.35, both=True)

    mantlet(p, [(-2.0, -4.8), (2.8, -4.5), (3.8, -1.6), (3.4, 2.8), (1.4, 4.8), (-2.8, 4.4), (-3.8, 1.4), (-3.4, -2.8)], 6.2, 2.2)
    # The rails wear blades that lean forward. The upper row reaches further than the lower one.
    for s in (1, -1):
        stops = ((6.0, 12.2, 4.9), (10.4, 17.6, 4.5), (15.4, 23.9, 4.0)) if s > 0 else ((6.0, 14.4, 4.7), (12.6, 21.4, 4.2))
        for y0, y1, high in stops:
            blade = [(y0, 2.8), (y1 - 2.4, 2.8), (y1, 3.1), (y0 + 2.4, high), (y0 + 0.6, high - 0.3)]
            p.slab("Primary", right(-0.85), flip(blade, s), 1.7, 0.3, both=True)
            trim = [(y0 + 1.8, high - 1.05), (y1 - 3.0, 3.0), (y1 - 2.2, 3.1), (y0 + 2.2, high - 0.75)]
            p.slab("Accent", right(-0.95), flip(trim, s), 1.9, 0.04, both=True)
        for y0, y1 in ((6.0, 12.6), (13.4, 18.2)):
            shoe(p, s, half, [(y0, 1.5), (y1 - 1.6, 1.5), (y1, 2.2), (y1 - 1.0, 2.9), (y0 + 0.8, 2.9)], 0.6)
        for side, sign in SIDES:
            claw = [(sign * 1.7, 18.4, 2.2 * s), (sign * 2.5, 20.2, 2.4 * s), (sign * 2.2, 22.2, 1.9 * s), (sign * 1.2, 23.95, 1.5 * s)]
            p.horn("Primary", claw, [0.6, 0.7, 0.45, 0.04], 6, 0.5)
            p.bolt(side(2.15 * sign), 15.4 * sign, 2.2 * s, 0, 0.26)
    for x in (-1, 1):
        p.hose([(x * 2.2, -21.2, -1.6), (x * 3.4, -22.6, -0.6), (x * 3.4, -22.0, 1.2), (x * 2.4, -20.8, 2.4)], 0.24)
    return p
