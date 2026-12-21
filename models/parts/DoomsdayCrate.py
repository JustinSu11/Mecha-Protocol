"""Doomsday Crate: a reactor containment cask. An oxblood drum with two hot rings and a triangular interlock on its front."""

from kit.crate import feet, front, mirrored
from kit.kit import Part, box

SIZE = (10, 10, 10)
LOOK = ("#642039", "#271c34", "#ff5c35", "#fff799")
# The interlock drops forward around a hinge at its bottom.
OPEN = ("turn", (0, 4.12, -2.0), (1, 0, 0), -100)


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
    # The interlock sits ahead of the drum: a seat sunk into it, a lit floor, and a frame round it, so the open door shows
    # one lit recess between the hot bands.
    seat = box(-2.1, -2.3, 2.1, 2.3, 0.8)
    p.slab("Secondary", front(2.6, 0, 0.1), seat, 1.0, 0.15)
    p.slab("Glow", front(3.6, 0, 0.1), box(-1.7, -1.9, 1.7, 1.9, 0.65), 0.06, 0.02)
    p.band("Secondary", front(3.55, 0, 0.1), seat, 0.0, 0.42, 0.0, 0.52)
    return p


def lid():
    p = Part("DoomsdayCrateLid", SIZE, seed=842)
    # The door closes over the frame and the light, and drops forward around its bottom edge.
    p.slab("Secondary", front(4.12, 0, 0.1), box(-2.1, -2.1, 2.1, 2.1, 0.8), 0.45, 0.15, both=True)
    p.slab("Accent", front(4.57, 0, 0.1), box(-1.6, -1.7, 1.6, 1.7, 0.6), 0.15, 0.06)
    p.slab("Primary", front(4.72, 0, 0.1), box(-1.3, -1.4, 1.3, 1.4, 0.5), 0.08, 0.03)
    p.slab("Glow", front(4.8, 0, 0.1), mirrored([(0, 1.05), (-1.0, -0.7), (1.0, -0.7)]), 0.1, 0.03)
    return p
