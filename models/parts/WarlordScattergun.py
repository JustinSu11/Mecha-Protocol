"""Rabble Rouser: the Warlord scattergun. An auto with a drum, and a war megaphone for a muzzle: its grille glows yellow."""

import math

from kit.kit import Part, box
from kit.scattergun import drum, pivot, round_bores, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, flank_slab, front, top, tube

GRADE = "Warlord"
GLOW = "#ffd21f"


def build():
    p = Part("WarlordScattergun", (12, 24, 10), seed=151)
    z = 0.35
    spine(p, [(-9.6, -2.4), (-4.0, -3.2), (3.4, -3.2), (3.4, 3.2), (-6.8, 3.2), (-9.6, 2.0)])
    p_left = [(-4.4, -2.6), (-2.6, -4.6), (3.4, -4.6), (5.2, -1.4), (5.2, 1.4), (3.4, 4.6), (-2.6, 4.6), (-4.4, 2.6)]
    pivot(p, p_left, [(-a, b) for a, b in reversed(p_left)], chips=(1, 1))
    p.armor("Primary", top(3.0), [(-3.2, -4.4), (3.2, -4.4), (3.2, 1.2), (1.2, 3.8), (-1.2, 3.8), (-3.2, 1.2)], 1.1, layer="Primary")
    p.armor("Primary", bottom(-3.0), box(-3.2, -4.2, 3.2, 2.0, 1.0), 1.1)

    # The megaphone.
    tube(p, "Primary", [(3.0, 2.6, 2.6), (6.8, 2.6, 2.6), (8.4, 3.0, 3.0), (10.4, 3.9, 3.8), (11.6, 4.6, 4.45), (12, 4.5, 4.35), (12, 4.15, 4.0), (9.4, 2.9, 2.85), (7.6, 2.35, 2.3)], z, sides=40)
    round_bores(p, 8.0, 2.3, z)
    collar(p, "Accent", 11.0, 11.8, 4.35, 4.2, 0.3, z=z, sides=40)
    collar(p, "Accent", 7.4, 8.2, 2.75, 2.75, 0.5, z=z, sides=40)
    # The grille: light under bars that follow the flare.
    tube(p, "Glow", [(8.3, 3.05, 3.05), (8.3, 3.2, 3.2), (9.4, 3.72, 3.67), (11.0, 4.43, 4.28), (11.0, 4.2, 4.1), (9.4, 3.4, 3.35)], z, 40, caps=False)
    for i in range(24):
        a = math.pi * 2 * i / 24
        path = [(math.cos(a) * r, y, math.sin(a) * h + z) for y, r, h in ((8.1, 3.2, 3.2), (9.4, 3.82, 3.77), (11.1, 4.5, 4.35))]
        p.horn("Hardware", path, [0.13, 0.15, 0.15], 8)

    # Five blades stand on the collar like a crown. The middle one is the tallest.
    for i, tall in enumerate((0.8, 1.2, 1.5, 1.2, 0.8)):
        a = math.pi / 2 + (i - 2) * 0.42
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 2.5, 6.7, s * 2.5 + z), (c * 3.5, 6.1, s * 3.4 + z), (c * (2.9 + tall), 4.8, s * (2.75 + tall) + z)], [0.75, 0.6, 0.05], 6, 0.45, (-s, 0, c))

    drum(p, 3.7, 8.0, -2.45, 2.4)
    p.ring_of_bolts(front(7.75, 0, -2.45), 1.8, 8, 0, 0.22)
    p.turned("Accent", (0, 7.8, -2.45), (0, 9.0, -2.45), [(0, 1.2), (0.3, 1.2), (0.4, 0.8), (0.7, 0.8), (1, 0.15)], 20)
    flank_slab(p, "Accent", 2.2, [(4.8, -3.2), (6.9, -3.2), (7.3, -1.6), (6.4, 0.6), (5.0, 0.6)], 0.8)

    # Shoulder plates swept back into horns.
    sweep = [(-11.0, 1.0), (-9.4, -2.6), (-4.9, -3.2), (-4.9, 3.2), (-9.0, 3.2)]
    p.slab("Primary", cross(-4.8), box(-3.3, -3.1, 3.3, 3.1, 1.1), 4.9, 0.32, both=True)
    flank(p, 3.2, sweep, 1.2, layer="Secondary")
    for x in (-1, 1):
        p.horn("Accent", [(x * 4.2, -6.6, 1.6), (x * 5.2, -8.4, 2.6), (x * 5.3, -10.4, 3.8), (x * 4.5, -11.7, 4.8)], [0.95, 0.8, 0.5, 0.05], 8)
        p.turned("Hardware", (x * 4.1, -6.2, 1.35), (x * 4.75, -7.4, 2.0), [(0, 0.8), (0.3, 1.1), (0.7, 1.1), (1, 0.9)], 16)
        p.hose([(x * 2.6, -5.0, -3.0), (x * 3.0, -2.4, -4.5), (x * 2.6, 2.4, -4.3), (x * 1.8, 4.2, -3.6)], 0.22)
    p.vent(top(3.1, -7.2), 3.4, 3.0, 5)
    breech_cap(p, -9.6, 1.9, 2.5, 8, -12)
    return p
