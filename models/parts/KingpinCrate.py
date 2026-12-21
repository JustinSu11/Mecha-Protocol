"""Kingpin Crate: a vault whose locking jaws form a crown. Violet enamel, polished gold bevels and one diamond lens."""

from kit.crate import feet, flat, front, mirrored
from kit.kit import Part, box

SIZE = (12, 9, 10)
LOOK = ("#663b9b", "#231f40", "#ffc758", "#fff6c0")
# The lid turns up behind the crown.
OPEN = ("turn", (0, -4.1, -0.4), (1, 0, 0), 70)

CROWN = [(-5.9, -4.0), (5.9, -4.0), (5.9, 3.9), (3.3, 1.5), (0, 4.95), (-3.3, 1.5), (-5.9, 3.9)]


def body():
    p = Part("KingpinCrate", SIZE, seed=861)
    feet(p, 10.4, 7.0, -5.0, 0.5)
    p.slab("Primary", flat(0, 0, -4.6), box(-5.6, -4.0, 5.6, 3.6, 0.5), 4.2, 0.3)
    p.slab("Glow", flat(0, 0, -0.5), box(-4.8, -3.2, 4.8, 2.8, 0.4), 0.14, 0.05)
    # Gold bevels down the back corners, low enough that the lid clears them as it turns.
    for x in (-5.15, 5.15):
        p.slab("Accent", flat(x, -3.55, -4.55), box(-0.45, -0.45, 0.45, 0.45, 0.15), 3.95, 0.08)
    # The rear hinge: knuckles on the body between the corners.
    for x in (-3.0, 3.0):
        p.turned("Hardware", (x - 0.9, -4.1, -0.4), (x + 0.9, -4.1, -0.4), [(0, 0.26), (0.12, 0.34), (0.88, 0.34), (1, 0.26)], 12)
    # The crown: gold jaws with a dark inner plate, a bevelled diamond and the lens in it.
    p.slab("Accent", front(3.6, 0, 0), mirrored(CROWN), 0.45, 0.14)
    p.slab("Secondary", front(4.05, 0, 0), mirrored([(-5.0, -3.3), (5.0, -3.3), (5.0, 2.4), (3.3, 0.6), (0, 3.7), (-3.3, 0.6), (-5.0, 2.4)]), 0.1, 0.04)
    p.slab("Accent", front(4.15, 0, -0.6), mirrored([(0, 2.4), (-1.55, 0), (0, -2.4), (1.55, 0)]), 0.18, 0.06)
    p.slab("Primary", front(4.33, 0, -0.6), mirrored([(0, 1.85), (-1.15, 0), (0, -1.85), (1.15, 0)]), 0.08, 0.03)
    p.slab("Glow", front(4.41, 0, -0.6), mirrored([(0, 1.25), (-0.75, 0), (0, -1.25), (0.75, 0)]), 0.08, 0.03)
    for x in (-4.7, 4.7):
        p.bolt(front(4.15, x, -3.3), 0, 0, 0, 0.22)
    return p


def lid():
    p = Part("KingpinCrateLid", SIZE, seed=862)
    p.slab("Primary", flat(0, 0, -0.4), box(-5.7, -3.9, 5.7, 3.4, 0.55), 1.45, 0.35)
    p.band("Accent", flat(0, 0, -0.4), box(-5.7, -3.9, 5.7, 3.4, 0.55), 0.3, 0.75, 1.45, 0.14)
    # The lid's own knuckle, between the body's two.
    p.turned("Hardware", (-1.9, -4.1, -0.4), (1.9, -4.1, -0.4), [(0, 0.26), (0.06, 0.34), (0.94, 0.34), (1, 0.26)], 12)
    return p
