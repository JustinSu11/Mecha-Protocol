"""Rustbox: a portable field welder. Low folded steel, a worn cream lid and a carry handle with daylight under it."""

from kit.crate import feet, flat, front
from kit.kit import Part, box

SIZE = (12, 8, 8)
LOOK = ("#bd6338", "#ffd390", "#423732", "#98deff")
# The lid turns up around the hinge at the back of the body.
OPEN = ("turn", (0, -3.55, 0.6), (1, 0, 0), 72)


def body():
    p = Part("Rustbox", SIZE, seed=811)
    feet(p, 11.2, 7.4, -4.0, 0.45)
    p.slab("Primary", flat(0, 0, -3.55), box(-5.8, -3.5, 5.8, 3.5, 0.55), 4.15, 0.3)
    # Folded corners of darker steel, and a riveted front plate.
    for x in (5.35, -5.35):
        for y in (3.1, -3.1):
            p.slab("Hardware", flat(x, y, -3.5), box(-0.6, -0.6, 0.6, 0.6, 0.22), 4.0, 0.12)
    p.armor("Primary", front(3.5), box(-4.6, -3.0, 4.6, 0.1, 0.45), 0.12, trim="Hardware")
    p.vent(front(3.62, -1.6, -1.45), 4.2, 2.2, 4)
    p.slab("Hardware", front(3.62, 2.8, -1.45), box(-1.2, -0.75, 1.2, 0.75, 0.25), 0.15, 0.06)
    p.slab("Glow", front(3.77, 2.8, -1.45), box(-0.85, -0.38, 0.85, 0.38, 0.18), 0.12, 0.05)
    # What is inside glows when the lid comes up.
    p.slab("Glow", flat(0, 0, 0.5), box(-4.9, -2.7, 4.9, 2.7, 0.4), 0.14, 0.05)
    # Hinge knuckles at the back.
    for x in (-3.6, 0, 3.6):
        p.turned("Hardware", (x - 0.8, -3.55, 0.6), (x + 0.8, -3.55, 0.6), [(0, 0.28), (0.12, 0.36), (0.88, 0.36), (1, 0.28)], 12)
    # The bottom halves of the two latches.
    for x in (-4.3, 4.3):
        p.slab("Hardware", front(3.5, x, -0.35), box(-0.55, -0.8, 0.55, 0.8, 0.18), 0.3, 0.08)
        p.bolt(front(3.8, x, -0.6), 0, 0, 0, 0.2)
    return p


def lid():
    p = Part("RustboxLid", SIZE, seed=812)
    p.slab("Secondary", flat(0, 0, 0.6), box(-5.95, -3.7, 5.95, 3.7, 0.6), 1.35, 0.32)
    # The lid's raised center, worn at its edge.
    p.slab("Secondary", flat(0, 0, 1.95), p.chipped(box(-4.6, -2.8, 4.6, 2.8, 0.5), 3), 0.2, 0.08)
    for x in (-4.3, 4.3):
        p.slab("Hardware", front(3.7, x, 1.2), box(-0.5, -0.55, 0.5, 0.55, 0.16), 0.28, 0.08)
    # The handle stands on two brackets and leaves a gap under its grip.
    for x in (-2.7, 2.7):
        p.slab("Hardware", flat(x, 0, 2.1), box(-0.7, -0.55, 0.7, 0.55, 0.18), 0.4, 0.1)
    p.horn("Hardware", [(-2.7, 0, 2.4), (-2.7, 0, 3.15), (-2.2, 0, 3.5), (2.2, 0, 3.5), (2.7, 0, 3.15), (2.7, 0, 2.4)], [0.3], 12)
    p.turned("Primary", (-1.9, 0, 3.5), (1.9, 0, 3.5), [(0, 0.36), (0.06, 0.46), (0.94, 0.46), (1, 0.36)], 16)
    return p
