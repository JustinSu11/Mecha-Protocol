"""Ashfall: the Extinction splash launcher. A long tube like the neck of something dead, and a bed of embers under a grate of
ribs on its back."""

from kit.kit import Part, box
from kit.launcher import fat_tube, pivot, spine
from kit.weapon import bottom, cross, flank_slab, flip, out, right, top, tube

GRADE = "Extinction"
GLOW = "#ff5a1f"


def build():
    p = Part("ExtinctionLauncher", (14, 28, 14), seed=251)
    spine(p, [(-11.4, -3.4), (-5.0, -5.0), (4.4, -5.0), (4.4, 4.4), (-5.0, 4.4), (-11.4, 2.0)])
    hull = [(-6.0, -2.2), (-4.0, -5.6), (1.0, -6.4), (5.2, -4.2), (6.6, 0.0), (5.0, 4.4), (1.0, 6.3), (-4.4, 5.4), (-6.2, 2.0)]
    pivot(p, [(-a, b) for a, b in reversed(hull)], hull, chips=(0, 0))
    p.armor("Primary", top(4.2), [(-4.0, -3.8), (4.0, -3.8), (4.2, 0.6), (2.2, 4.4), (-2.2, 4.4), (-4.2, 0.6)], 1.2, layer="Secondary")
    p.armor("Primary", bottom(-4.8), [(-4.0, -4.8), (4.0, -4.8), (4.0, 1.8), (2.0, 4.4), (-2.0, 4.4), (-4.0, 1.8)], 1.1)

    # The neck: seven plated rings that get smaller, then a beak that opens around the muzzle.
    fat_tube(p, "Hardware", 3.6, 14.0, 3.0, 0.6, lip=0.0)
    for i in range(6):
        y, r = 4.0 + i * 1.25, 4.9 - i * 0.22
        tube(p, "Primary", [(y, 2.9, 2.9), (y, r - 0.5, r - 0.5), (y + 0.35, r, r), (y + 1.3, r - 0.75, r - 0.75), (y + 1.3, 2.9, 2.9)], sides=10, caps=False)
        p.horn("Accent", [(0, y + 0.5, r - 0.3), (0, y + 0.2, r + 0.75), (0, y - 0.7, min(6.8, r + 1.75))], [0.9, 0.6, 0.05], 6, 0.35, (0, 1, 0))
        for x in (-1, 1):
            p.horn("Accent", [(x * (r - 0.3), y + 0.5, -0.4), (x * (r + 0.6), y + 0.1, -0.7), (x * min(6.7, r + 1.3), y - 0.8, -1.3)], [0.7, 0.45, 0.05], 6, 0.4, (0, 1, 0))
    for s in (1, -1):
        jaw = [(11.0, 2.2), (13.0, 2.5), (14.0, 1.6), (13.9, 3.4), (12.6, 4.6), (11.0, 4.4)]
        flank_slab(p, "Primary", 1.9, flip(jaw, s), 1.3, 0.3)
        p.slab("Primary", out(s)(2.8 * s), [(-2.4, 11.0), (2.4, 11.0), (2.2, 13.0), (0.7, 13.95), (-0.7, 13.95), (-2.2, 13.0)], 1.5, 0.3)
        p.slab("Accent", out(s)(4.2 * s), [(-1.2, 11.2), (1.2, 11.2), (0.4, 13.6), (-0.4, 13.6)], 0.4, 0.1)
    for x in (-1, 1):
        p.slab("Secondary", right(x * 3.2 - 0.6), [(11.0, -1.8), (12.6, -1.2), (13.4, 0), (12.6, 1.2), (11.0, 1.8)], 1.2, 0.25, both=True)

    # The ember bed on the back half, under seven ribs.
    trough = [(-11.6, -0.2), (-5.2, -0.2), (-5.2, 3.2), (-11.6, 2.6)]
    p.slab("Primary", right(-4.2), trough, 8.4, 0.3, both=True)
    p.slab("Hardware", top(2.6), box(-3.7, -11.2, 3.7, -5.4, 0.6), 0.75, 0.16)
    for i in range(46):
        x, y = p.random.uniform(-3.0, 3.0), p.random.uniform(-10.7, -5.9)
        size = p.random.uniform(0.4, 0.72)
        p.boulder("Glow" if i % 3 else "Hardware", (x, y, 3.45), (size, size, size * 0.8))
    for i in range(6):
        y = -10.9 + i * 1.04
        for x in (-1, 1):
            p.horn("Accent", [(x * 4.3, y, 1.2), (x * 5.0, y - 0.1, 3.2), (x * 3.9, y - 0.2, 5.3), (x * 1.6, y - 0.3, 6.35), (x * 0.1, y - 0.4, 6.0)], [0.42, 0.52, 0.48, 0.4, 0.2], 6, 0.6, (0, 1, 0))
    p.horn("Hardware", [(0, -11.9, 5.4), (0, -9.5, 6.1), (0, -7.0, 6.1), (0, -4.6, 5.6)], [0.45, 0.5, 0.5, 0.45], 8)
    # Below it: claws folded along the belly, and a tail of three vertebrae.
    p.slab("Primary", cross(-5.2), box(-4.0, -4.6, 4.0, 0.4, 1.2), 6.0, 0.4, both=True)
    for x in (-1, 1):
        p.bones("Primary", [(x * 4.4, -4.6, -2.2), (x * 5.8, -8.0, -2.0), (x * 5.4, -11.0, -3.6), (x * 3.8, -13.2, -5.6)], [1.1, 1.0, 0.8, 0.2], "Hardware", 0.7)
    for i in range(3):
        y, r = -11.5 - i * 0.85, 2.6 - i * 0.45
        p.turned("Accent", (0, y - 0.75, -1.2), (0, y + 0.35, -1.2), [(0, r * 0.6), (0.2, r * 0.9), (0.45, r), (0.7, r * 0.95), (1, r * 0.7)], 10)
    return p
