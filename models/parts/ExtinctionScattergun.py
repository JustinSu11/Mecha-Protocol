"""Bone Rain: the Extinction scattergun. A jaw around eight bores, with rows of faintly lit teeth, on a neck of vertebrae."""

from kit.kit import Part
from kit.scattergun import bores, pivot, spine
from kit.weapon import bottom, cross, flank_slab, flip, out, top, tube

GRADE = "Extinction"
GLOW = "#f3efdc"


def build():
    p = Part("ExtinctionScattergun", (12, 24, 10), seed=167)
    spine(p, [(-6.6, -2.6), (3.8, -3.0), (3.8, 3.0), (-6.6, 2.6)])
    skull = [(-4.8, -1.6), (-3.0, -4.4), (1.8, -4.6), (4.6, -3.0), (5.2, 0.0), (4.4, 3.0), (1.2, 4.6), (-3.4, 4.2), (-5.0, 1.8)]
    pivot(p, skull, [(-a, b) for a, b in reversed(skull)], chips=(0, 0))
    p.armor("Primary", top(2.9), [(-3.0, -4.6), (3.0, -4.6), (3.2, 0.4), (1.6, 3.8), (-1.6, 3.8), (-3.2, 0.4)], 1.1, layer="Secondary")
    p.armor("Primary", bottom(-2.9), [(-3.0, -4.4), (3.0, -4.4), (3.0, 1.6), (1.4, 3.6), (-1.4, 3.6), (-3.0, 1.6)], 1.1)

    tube(p, "Secondary", [(3.2, 3.4, 2.7), (6.4, 3.9, 2.8), (8.6, 4.3, 2.9), (8.6, 3.8, 2.4), (6.0, 3.4, 2.1)])
    bores(p, 7.0, 3.5, 2.25, channel="Hardware")
    # Two jaws of bolted plates. The upper one reaches further and hooks down at the tip.
    for s in (1, -1):
        long = 0.0 if s > 0 else -0.9
        side = [(3.0, 1.0), (5.6, 2.0), (9.6, 2.3), (11.5 + long, 1.2), (11.9 + long, 2.2), (11.2 + long, 3.6), (8.6, 4.4), (5.4, 4.5), (3.0, 3.4)]
        ridge = [(5.4, 3.0), (8.6, 3.2), (10.4 + long, 2.9), (8.6, 3.9), (5.4, 4.0)]
        snout = [(-4.0, 2.2), (-2.6, 1.9), (0, 1.5), (2.6, 1.9), (4.0, 2.2), (3.3, 3.5), (1.6, 4.0), (-1.6, 4.0), (-3.3, 3.5)]
        flank_slab(p, "Primary", 3.75, flip(side, s), 1.25, 0.3)
        flank_slab(p, "Secondary", 4.95, flip(ridge, s), 0.35, 0.12)
        p.slab("Primary", cross(11.7 + long), flip(snout, s), 1.5, 0.3, both=True)
        p.slab("Primary", out(s)(3.0 * s), [(-3.9, 4.2), (3.9, 4.2), (3.9, 9.4), (2.4, 11.0 + long), (-2.4, 11.0 + long), (-3.9, 9.4)], 1.1, 0.3)
        p.armor("Accent", out(s)(4.0 * s), [(-1.2, 4.6), (1.2, 4.6), (1.5, 7.0), (0.6, 10.2 + long), (-0.6, 10.2 + long), (-1.5, 7.0)], 0.5, trim="Hardware")
        p.slab("Hardware", out(s)(2.1 * s), [(-4.2, 5.4), (4.2, 5.4), (4.2, 9.6), (3.2, 11.2 + long), (-3.2, 11.2 + long), (-4.2, 9.6)], 0.8, 0.12)
        for x in (-1, 1):
            row = ((4.15, 6.2, 0.8), (4.2, 7.3, 1.1), (4.2, 8.4, 1.35), (4.0, 9.6, 1.6), (3.1, 10.75 + long, 1.5), (1.9, 11.1 + long, 1.15), (0.7, 11.2 + long, 0.9))
            for tx, ty, size in row:
                tooth = [(x * tx, ty, s * 2.5), (x * tx * 0.99, ty + 0.1, s * (2.3 - size * 0.45)), (x * tx * 0.94, ty - 0.12, s * (2.3 - size))]
                p.horn("Glow", tooth, [0.5, 0.38, 0.03], 6, 0.8)
    for x in (-1, 1):
        p.joint((x * 3.4, 3.4, 0), (x * 5.0, 3.4, 0), 1.25)
        p.piston((x * 5.0, 3.6, -0.9), (x * 5.3, 8.0, -2.4), 0.45)
        p.piston((x * 5.0, 3.6, 0.9), (x * 5.3, 8.0, 2.4), 0.45)

    # Neck: vertebrae that get smaller to the back, with ribs that fold around a dark chest.
    p.turned("Hardware", (0, -11.6, 0), (0, -4.4, 0), [(0, 0.9), (0.05, 1.2), (0.5, 1.7), (1, 2.2)], 28)
    for i in range(6):
        y, r = -5.2 - i * 0.98, 2.5 - i * 0.2
        p.turned("Accent", (0, y - 0.42, 0), (0, y + 0.42, 0), [(0, r * 0.75), (0.15, r * 0.95), (0.4, r), (0.6, r), (0.85, r * 0.95), (1, r * 0.75)], 24)
        p.horn("Accent", [(0, y, r * 0.8), (0, y - 0.35, r + 0.9), (0, y - 1.1, min(r + 2.1 - i * 0.1, 4.8))], [0.75, 0.55, 0.05], 6, 0.4, (0, 1, 0))
        for x in (-1, 1):
            p.horn("Primary", [(x * r * 0.8, y, 0.6), (x * (r + 1.5), y - 0.4, 0.9), (x * (r + 1.9), y - 0.9, -1.2), (x * (r + 0.6), y - 1.2, -3.0), (x * 0.7, y - 1.3, -3.6 + i * 0.12)], [0.5, 0.62, 0.58, 0.45, 0.06], 6, 0.5, (0, 1, 0))
    p.turned("Hardware", (0, -10.9, 0), (0, -12, 0), [(0, 1.1), (0.3, 1.25), (0.6, 1.25), (0.75, 0.9), (1, 0.7)], 20)
    return p
