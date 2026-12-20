"""Skywatch: the Military flak gun. Long thin barrels, a ring sight and a wide rangefinder over the breech."""

from kit.flak import at, base, roof
from kit.kit import Part, box
from kit.weapon import collar, cross, flank, front, left, right, top, tube

GRADE = "Military"


def build():
    p = Part("MilitaryFlak", (12, 30, 14), seed=521)
    left_plate = [(-4.6, -5.1), (4.2, -5.1), (5.3, -3.6), (5.3, 3.2), (3.6, 5.1), (-4.6, 5.1), (-5.4, 4.2), (-5.4, -4.2)]
    base(p, "High angle", left_plate, [(-a, b) for a, b in reversed(left_plate)], (1, 2))
    # The rangefinder: a long tube across the gun, with an eye at each end.
    p.turned("Primary", (-5.2, -7.6, 5.4), (5.2, -7.6, 5.4), [(0, 0.95), (0.12, 0.95), (0.14, 0.75), (0.4, 0.75), (0.42, 1.0), (0.58, 1.0), (0.6, 0.75), (0.86, 0.75), (0.88, 0.95), (1, 0.95)], 22)
    for s in (1, -1):
        p.turned("Accent", (s * 5.1, -7.6, 5.4), (s * 5.85, -7.6, 5.4), [(0, 1.0), (0.2, 1.12), (0.8, 1.12), (1, 0.9)], 22)
        p.turned("Detail", (s * 4.6, -6.75, 5.4), (s * 4.6, -6.3, 5.4), [(0, 0.6), (0.6, 0.6), (1, 0.45)], 18)
        p.slab("Primary", right(s * 2.2 - 0.4), [(-9.2, 3.8), (-6.0, 3.8), (-6.7, 5.4), (-8.5, 5.4)], 0.8, 0.14, both=True)
        p.turned("Accent", (s * 0.75, -8.4, 5.5), (s * 0.75, -9.9, 5.5), [(0, 0.4), (0.6, 0.4), (0.65, 0.55), (1, 0.5)], 16)
    for s in (1, -1):
        with p.placed(at(s * 2.0)):
            collar(p, "Primary", -0.4, 1.4, 0.95, 0.95, 0.75, sides=8, chamfer=0.2)
            collar(p, "Primary", 9.8, 11.2, 0.75, 0.75, 0.55, sides=8, chamfer=0.14)
            p.armor("Primary", out_side(s)(s * 1.15), side_plate(s), 0.5, layer=None)
    p.armor("Primary", top(4.0), box(-3.0, -12.0, 3.0, -9.6, 0.5), 0.7, layer=None)
    roof(p, -5.2, -3.6, 3.0, 0.6, layer=None, rivets=False)
    for x in (-1, 1):
        p.armor("Primary", top(4.0), [(x * 1.95 - 0.95, -1.8), (x * 1.95 + 0.95, -1.8), (x * 1.95 + 0.95, 3.4), (x * 1.95 - 0.95, 3.4)], 0.8, layer=None, chips=1)
    flank(p, 3.0, box(-12.0, -3.5, -6.2, 3.5, 1.0), 1.0, layer="Primary", chips=1)
    for s in (1, -1):
        p.slab("Accent", right(s * 4.5 - 0.4), box(-10.6, -0.9, -7.6, 0.9, 0.3), 0.8, 0.12, both=True)
        p.caged_glow((s * 5.0, -10.2, 0), (s * 5.0, -8.0, 0), 0.55, 8, "Accent")
    p.slab("Primary", front(5.2), p.chipped(box(-3.1, 1.3, 3.1, 3.8, 0.9), 1), 1.0, 0.25)
    p.slab("Primary", front(5.2), p.chipped(box(-3.1, -3.8, 3.1, -1.3, 0.9), 1), 1.0, 0.25)
    p.slab("Primary", cross(-11.9), box(-3.3, -3.4, 3.3, 3.4, 1.1), 1.3, 0.32, both=True)
    for x in (-1, 1):
        p.hose([(x * 2.4, 4.6, -3.2), (x * 2.6, 7.2, -3.0), (x * 2.2, 8.6, -1.6), (x * 2.0, 8.4, -0.8)], 0.22)
    return p


def out_side(s):
    return right if s > 0 else left


def side_plate(s):
    plate = [(2.0, -0.6), (8.2, -0.6), (8.2, 0.6), (2.0, 0.6)]
    return plate if s > 0 else [(-a, b) for a, b in reversed(plate)]
