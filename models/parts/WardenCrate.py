"""Warden Crate: a prison sally port. Two porcelain guard towers with amber lamps, and a gate of thick bars in a dark notch."""

from kit.crate import flat, front
from kit.kit import Part, box

SIZE = (12, 9, 10)
LOOK = ("#e4e1cb", "#333b50", "#e6972d", "#ffef99")
# The gate slides up out of the notch.
OPEN = ("slide", (0, 0, 6.5))


def body():
    p = Part("WardenCrate", SIZE, seed=831)
    p.slab("Secondary", flat(0, 0, -5.0), box(-6.0, -4.5, 6.0, 4.5, 0.6), 0.9, 0.25)
    # The dark block between the towers stays lower than their shoulders.
    p.slab("Secondary", flat(0, -0.8, -4.1), box(-2.8, -3.6, 2.8, 3.0, 0.3), 6.6, 0.25)
    for s in (1, -1):
        x = s * 4.35
        p.slab("Primary", flat(x, 0, -4.1), box(-1.55, -4.3, 1.55, 4.3, 0.5), 8.6, 0.35)
        # Porcelain bands, a lamp hood and a lamp on each tower.
        for z in (-2.4, 0.9):
            p.band("Hardware", flat(x, 0, z), box(-1.55, -4.3, 1.55, 4.3, 0.5), -0.08, 0.2, 0, 0.5)
        p.slab("Accent", front(4.3, x, 3.45), box(-1.25, -0.55, 1.25, 0.55, 0.2), 0.12, 0.05)
        p.slab("Glow", front(4.42, x, 3.45), box(-0.8, -0.2, 0.8, 0.2, 0.08), 0.05, 0.02)
        p.slab("Primary", flat(x, 0, 4.5), box(-1.25, -3.8, 1.25, 3.8, 0.4), 0.5, 0.2)
        p.bolt(front(4.3, x - s * 1.05, -3.6), 0, 0, 0, 0.18)
        p.bolt(front(4.3, x - s * 1.05, 2.2), 0, 0, 0, 0.18)
    p.slab("Glow", front(2.2, 0, -0.9), box(-2.2, -3.0, 2.2, 2.7, 0.3), 0.1, 0.04)
    # Rails that the gate runs in.
    for x in (-2.5, 2.5):
        p.slab("Hardware", flat(x, 3.4, -4.1), box(-0.25, -0.35, 0.25, 0.35, 0.08), 6.4, 0.06)
    return p


def lid():
    p = Part("WardenCrateLid", SIZE, seed=832)
    for x in (-1.5, 0, 1.5):
        p.turned("Hardware", (x, 3.4, -4.0), (x, 3.4, 2.2), [(0, 0.5), (0.03, 0.6), (0.97, 0.6), (1, 0.5)], 16)
        for z in (-3.6, 1.8):
            p.turned("Primary", (x, 3.4, z - 0.22), (x, 3.4, z + 0.22), [(0, 0.66), (0.3, 0.75), (0.7, 0.75), (1, 0.66)], 16)
    # The cross bar with its lock.
    p.slab("Accent", front(3.6, 0, -0.6), box(-2.4, -0.5, 2.4, 0.5, 0.25), 0.55, 0.12, both=True)
    p.slab("Secondary", front(4.15, 0, -0.6), box(-0.75, -0.75, 0.75, 0.75, 0.25), 0.18, 0.06)
    p.slab("Glow", front(4.33, 0, -0.6), box(-0.35, -0.45, 0.35, 0.45, 0.12), 0.08, 0.03)
    return p
