"""Doomsday Crate: a reactor containment cask. An oxblood drum with two hot rings and a triangular interlock on its front."""

from kit.crate import feet, front, mirrored
from kit.kit import Part, box

SIZE = (10, 10, 10)
LOOK = ("#642039", "#271c34", "#ff5c35", "#fff799")
# The interlock drops forward around a hinge at its bottom.
OPEN = ("turn", (0, 3.4, -2.1), (1, 0, 0), -100)


def body():
    p = Part("DoomsdayCrate", SIZE, seed=841)
    feet(p, 8.6, 6.4, -5.0, 0.6)
    # The drum is narrow in the waist and bound by two hot rings.
    p.turned("Primary", (-4.3, 0, 0.1), (4.3, 0, 0.1), [(0, 3.3), (0.04, 3.65), (0.96, 3.65), (1, 3.3)], 40)
    for x in (-2.85, 2.85):
        p.turned("Accent", (x - 0.65, 0, 0.1), (x + 0.65, 0, 0.1), [(0, 4.55), (0.15, 4.9), (0.85, 4.9), (1, 4.55)], 40)
    for s in (1, -1):
        p.turned("Secondary", (s * 4.25, 0, 0.1), (s * 4.95, 0, 0.1), [(0, 3.4), (0.5, 3.2), (1, 2.5)], 40)
        p.turned("Hardware", (s * 4.9, 0, 0.1), (s * 4.99, 0, 0.1), [(0, 1.2), (1, 1.0)], 12)
    # The frame the interlock sits in.
    p.slab("Secondary", front(2.9, 0, 0.1), box(-2.1, -2.3, 2.1, 2.3, 0.8), 0.55, 0.15)
    p.slab("Glow", front(3.42, 0, 0.1), box(-1.5, -1.7, 1.5, 1.7, 0.6), 0.06, 0.02)
    return p


def lid():
    p = Part("DoomsdayCrateLid", SIZE, seed=842)
    p.slab("Secondary", front(3.4, 0, 0.1), box(-1.95, -2.1, 1.95, 2.1, 0.75), 0.75, 0.2, both=True)
    p.slab("Accent", front(4.15, 0, 0.1), box(-1.6, -1.7, 1.6, 1.7, 0.6), 0.2, 0.08)
    p.slab("Primary", front(4.35, 0, 0.1), box(-1.3, -1.4, 1.3, 1.4, 0.5), 0.12, 0.05)
    p.slab("Glow", front(4.47, 0, 0.1), mirrored([(0, 1.05), (-1.0, -0.7), (1.0, -0.7)]), 0.25, 0.06)
    return p
