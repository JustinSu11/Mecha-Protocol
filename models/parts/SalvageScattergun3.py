"""A six-sided funnel bolted together from ribbed plates, with a crank box behind it."""

from kit.kit import box
from kit.scatter import around, flank, pipe, start

GRADE = "Salvage"
MUZZLE = (0, 11.8, 0)
COLORS = ("#8f8f88", "#c26a2a", "#2f5c6e", "#17191c", "#4b5056")


def build():
    p = start("SalvageScattergun3", 2, [(-11.9, 3.0, -4.4, 0.0), (-9.6, 3.7, -4.8, 1.8), (-3.4, 4.0, -4.6, 4.6), (0.4, 3.4, -3.4, 3.4)], 0.3, clips=False, hold="round")
    with p.group("Funnel"):
        pipe(p, "Primary", 0.6, 11.8, [(0, 2.4), (0.3, 2.6), (1, 4.9), (1, 4.35), (0.45, 2.2), (0.45, 0.03)], z=0, sides=6)
    with p.group("Ribs"):
        for a in range(0, 360, 60):
            with p.placed(around(a)):
                p.slab("Secondary", flank(1, -0.45, 0, 0), [(3.2, 1.9), (11.8, 3.9), (11.8, 4.95), (6.0, 3.5), (3.2, 2.95)], 0.9, 0.12)
    with p.group("Funnel rings"):
        pipe(p, "Accent", 10.6, 11.3, [(0, 4.75), (0.2, 4.98), (0.8, 4.98), (1, 4.8), (1, 4.5), (0, 4.5)], z=0, sides=6)
    with p.group("Crank"):
        p.turned("Hardware", (2.8, -7.4, 1.2), (5.0, -7.4, 1.2), [(0, 0.8), (1, 0.8)], 14)
        p.slab("Accent", flank(1, 4.6, -7.4, 1.2), box(-0.5, -0.7, 0.5, 3.2, 0.4), 0.55, 0.08)
        p.turned("Hardware", (4.4, -7.4, 3.8), (5.9, -7.4, 3.8), [(0, 0.35), (0.2, 0.55), (1, 0.5)], 12)
        for i in range(3):
            p.turned("Secondary", (-3.0, -8.9 + i * 1.7, 1.6), (-4.6, -8.9 + i * 1.7, 1.6), [(0, 0.7), (0.7, 0.7), (0.72, 0.85), (1, 0.75)], 14)
    return p
