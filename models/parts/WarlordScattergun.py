"""Rabble Rouser: the Warlord scattergun. An auto with a drum, and a war megaphone for a muzzle: its grille glows yellow."""

import math

from kit.kit import Part, box
from kit.scattergun import drum, pivot, round_bores, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, flank_slab, front, top, tube

GRADE = "Warlord"
GLOW = "#ffd21f"


def build():
    p = Part("WarlordScattergun", (12, 24, 10), seed=151)
    z = 1.35
    spine(p, [(-9.6, -2.4), (-4.0, -3.2), (3.4, -3.2), (3.4, 3.2), (-6.8, 3.2), (-9.6, 2.0)])
    p_left = [(-4.4, -2.6), (-2.6, -4.6), (3.4, -4.6), (5.2, -1.4), (5.2, 1.4), (3.4, 4.6), (-2.6, 4.6), (-4.4, 2.6)]
    pivot(p, p_left, [(-a, b) for a, b in reversed(p_left)], chips=(1, 1))
    p.armor("Primary", top(3.0), [(-3.2, -4.4), (3.2, -4.4), (3.2, 1.2), (1.2, 3.8), (-1.2, 3.8), (-3.2, 1.2)], 1.1, layer="Primary")
    p.armor("Primary", bottom(-3.0), box(-3.2, -4.2, 3.2, 2.0, 1.0), 1.1)

    # The megaphone. It is wide and flat, so that the drum shows under it.
    tube(p, "Primary", [(3.0, 2.2, 2.2), (6.8, 2.2, 2.2), (8.4, 2.9, 2.35), (10.4, 4.3, 2.7), (11.6, 5.15, 2.95), (12, 5.05, 2.85), (12, 4.75, 2.5), (9.4, 3.2, 2.1), (7.6, 1.95, 1.95)], z, sides=40)
    round_bores(p, 8.0, 1.9, z)
    collar(p, "Accent", 11.0, 11.8, 4.9, 2.85, 0.3, z=z, sides=40)
    collar(p, "Accent", 7.3, 8.1, 2.5, 2.25, 0.4, z=z, sides=40)
    # The grille: light under bars that follow the flare.
    tube(p, "Glow", [(8.3, 2.75, 2.25), (8.3, 2.98, 2.42), (9.4, 3.78, 2.63), (11.0, 4.9, 2.92), (11.0, 4.6, 2.7), (9.4, 3.4, 2.4)], z, 40, caps=False)
    for i in range(24):
        a = math.pi * 2 * i / 24
        path = [(math.cos(a) * r, y, math.sin(a) * h + z) for y, r, h in ((8.1, 2.95, 2.45), (9.4, 3.88, 2.72), (11.1, 5.0, 2.98))]
        p.horn("Hardware", path, [0.13, 0.15, 0.15], 8)

    # Five blades stand on the collar like a crown. The middle one is the tallest.
    for i, tall in enumerate((0.8, 1.2, 1.5, 1.2, 0.8)):
        a = math.pi / 2 + (i - 2) * 0.42
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 2.1, 6.7, s * 2.1 + z), (c * 2.9, 6.1, s * 2.75 + z), (c * (2.7 + tall), 4.9, s * (2.1 + tall) + z)], [0.75, 0.6, 0.05], 6, 0.45, (-s, 0, c))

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
