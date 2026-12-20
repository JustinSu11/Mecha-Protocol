"""Last Light: the Extinction railgun. A heavy one with tusks for rails, and the last sun sinks into its breech."""

import math

from kit.kit import Part
from kit.railgun import RAILS, base, mantlet, shoe
from kit.weapon import bottom, cross, flank_slab, top

GRADE = "Extinction"
GLOW = "#ff8a2b"


def build():
    p = Part("ExtinctionRailgun", (10, 48, 10), seed=331)
    half, _ = RAILS["Heavy rail"]
    hull = [(-6.2, -1.6), (-4.4, -4.6), (1.4, -4.9), (4.9, -3.4), (6.4, 0.0), (4.9, 3.4), (1.4, 4.9), (-4.4, 4.6), (-6.2, 1.6)]
    base(p, "Heavy rail", [(-a, b) for a, b in reversed(hull)], hull, chips=(0, 0))

    # The sun, half sunk behind a cracked horizon. Ribs close over it from both sides and don't meet.
    p.ball("Glow", (0, -14.4, 2.4), 2.3, 32)
    turns = [math.pi * 2 * i / 20 for i in range(20)]
    p.band("Primary", top(2.0), [(math.cos(a) * 3.4, -14.4 + math.sin(a) * 4.6) for a in turns], 0, 0.95, 0, 1.1)
    for i in range(6):
        y = -18.4 + i * 1.65
        tip = 1.5 - abs(i - 2.5) * 0.2
        for x in (-1, 1):
            rib = [(x * 4.2, y, -1.2), (x * 4.45, y - 0.1, 1.4), (x * 4.0, y - 0.2, 3.6), (x * tip, y - 0.35, 4.85)]
            p.horn("Accent", rib, [0.5, 0.6, 0.45, 0.05], 6, 0.6, (0, 1, 0))
    for x in (-1, 1):
        beam = [(x * 4.2, -20.4, -1.2), (x * 4.45, -17.0, -1.9), (x * 4.45, -11.0, -1.9), (x * 4.0, -6.4, -1.0)]
        p.horn("Primary", beam, [0.7, 1.0, 1.0, 0.7], 6, 0.5, (0, 0, 1))
    belly = [(-3.6, -19.4), (3.6, -19.4), (4.2, -14.0), (3.2, -7.4), (-3.2, -7.4), (-4.2, -14.0)]
    p.armor("Primary", bottom(-3.8), belly, 0.8)
    p.slab("Primary", cross(-19.8), [(-3.6, -3.6), (3.6, -3.6), (4.2, -1.0), (2.6, 3.1), (-2.6, 3.1), (-4.2, -1.0)], 1.8, 0.4, both=True)
    p.slab("Primary", cross(-6.6), [(-3.4, -4.2), (3.4, -4.2), (4.2, 0), (3.2, 4.0), (-3.2, 4.0), (-4.2, 0)], 1.5, 0.4, both=True)
    for i in range(4):
        y = -5.6 + i * 2.6
        p.horn("Accent", [(0, y, 2.0), (0, y - 0.5, 3.8), (0, y - 1.8, 4.9)], [1.0, 0.7, 0.05], 6, 0.4, (0, 1, 0))

    mantlet(p, [(-2.8, -4.9), (2.8, -4.9), (4.4, -1.8), (4.0, 1.8), (2.6, 4.9), (-2.6, 4.9), (-4.0, 1.8), (-4.4, -1.8)], 6.8, 2.6)
    # Each rail is a jaw without flesh: overlapping plates, and a tusk that curves over the muzzle.
    for s in (1, -1):
        for k in range(4):
            y = 6.6 + k * 3.1
            shoe(p, s, half, [(y, 1.4), (y + 3.0, 1.4), (y + 3.9, 2.8), (y + 2.6, 3.7), (y + 0.2, 4.75 - k * 0.12)], 1.2 - k * 0.18)
            p.horn("Accent", [(0, y + 0.4, 3.9 * s), (0, y + 1.8, 4.5 * s), (0, y + 3.2, 4.85 * s)], [1.5, 0.95, 0.05], 6, 0.35, (1, 0, 0))
        for x in (-1, 1):
            tusk = [(x * 2.5, 17.8, 3.4 * s), (x * 3.5, 19.8, 3.6 * s), (x * 3.4, 22.0, 2.9 * s), (x * 2.3, 23.9, 1.7 * s)]
            p.horn("Accent", tusk, [0.8, 0.8, 0.55, 0.04], 8)
            p.turned("Primary", (x * 2.1, 17.0, 3.2 * s), (x * 2.9, 18.6, 3.5 * s), [(0, 0.9), (0.3, 1.15), (0.75, 1.15), (1, 0.95)], 10)
    flank_slab(p, "Primary", 2.9, [(-7.4, -1.6), (-5.6, -1.6), (-5.6, 1.6), (-7.4, 1.6)], 1.4)
    for x in (-1, 1):
        for z in (-2.2, 2.0):
            p.hose([(x * 3.2, -6.8, z), (x * 4.4, -6.0, z * 1.2), (x * 4.2, -4.4, z * 1.4), (x * 2.8, -3.4, z * 1.4)], 0.28)
    return p
