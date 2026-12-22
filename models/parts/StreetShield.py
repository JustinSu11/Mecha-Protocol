"""Subwoofer: the Street shield. A boom box as wide as the block, with one big speaker in front. The second one is folded onto its back."""

import math

from kit.armor import at, disc, rod, strip, tube
from kit.blend import scars
from kit.block import BACK, FRONT, on
from kit.dish import base
from kit.kit import Part, box

GRADE = "Street"
#         brushed silver, dark plastic, chrome, black plastic, sticker red
COLORS = ("#a9aeb0", "#454a50", "#d4d6d3", "#1a1b1e", "#c04a36")


def speaker(p, place, r):
    """A speaker that looks out of its plane: a chrome ring, the rubber edge, the cone and its cap."""
    z = lambda h: place.translation + place.to_3x3().col[2] * h
    p.band("Accent", place, disc(r * 1.1, 36), 0, r * 0.12, -0.1, 0.55)
    p.turned("Hardware", z(-0.6), z(0.35), [(0, r), (0.9, r * 0.98), (1, r * 0.9), (0.95, r * 0.8), (0.3, r * 0.3)], 36)
    p.turned("Primary", z(-0.5), z(0.2), [(0, r * 0.4), (0.3, r * 0.4), (1, r * 0.8), (0.92, r * 0.8), (0.22, r * 0.3)], 36)
    p.turned("Accent", z(-0.5), z(0.3), [(0, r * 0.32), (0.5, r * 0.3), (0.85, r * 0.18), (1, 0.08)], 24)
    p.ring_of_bolts(place, r * 1.03, 8, 0.4, 0.22, math.pi / 8)


def build():
    p = Part("StreetShield", (14, 14, 14), seed=93)
    base(p)
    p.shared = set()
    with p.group("Black core with a bare metal strip"):
        p.slab("Hardware", on(FRONT, -1.6), box(-6.5, -2.7, 6.5, 4.5, 0.7), 5.0, 0.2, both=True)
        strip(p, [(-1.0, -1.72), (6.0, -1.72)], 0.3, 3.35, "Accent")
    with p.group("Silver case in two shells"):
        p.slab("Primary", on(FRONT, -2.0), box(-6.9, 2.35, 6.9, 5.0, 0.8), 5.9, 0.45, both=True)
        p.slab("Primary", on(FRONT, -2.0), box(-6.9, -3.0, 6.9, -2.0, 0.4), 5.9, 0.35, both=True)
        for s in (1, -1):
            x0, x1 = sorted((s * 6.0, s * 6.9))
            p.slab("Primary", on(FRONT, -1.8), box(x0, -2.3, x1, 2.6, 0.2), 5.4, 0.3, both=True)
        scars(p, on(FRONT, 3.9, 0, 4.6, 4.3), 1.6, 0.3, 5, "Secondary")
    with p.group("One big speaker"):
        speaker(p, on(FRONT, 3.95, 0, -3.0, 0.55), 3.25)
    with p.group("Cassette deck"):
        p.slab("Accent", on(FRONT, 3.2), box(1.0, -1.3, 5.8, 2.0, 0.3), 0.6, 0.15)
        p.slab("Hardware", on(FRONT, 3.7), box(1.4, -0.8, 5.4, 1.6, 0.2), 0.2, 0.05)
        p.slab("Detail", on(FRONT, 3.8), box(1.9, -0.45, 4.9, 1.3, 0.15), 0.25, 0.06)
        for x in (2.7, 4.1):
            p.turned("Accent", at(x, 0.4, 3.9), at(x, 0.4, 4.25), [(0, 0.45), (0.8, 0.45), (1, 0.35), (0.6, 0.2)], 14)
    with p.group("Dial, knobs and six keys"):
        p.slab("Hardware", on(FRONT, 3.75), box(-5.6, 3.0, 1.4, 4.1, 0.2), 0.25, 0.05)
        p.slab("Detail", on(FRONT, 3.95), box(-3.3, 3.05, -3.05, 4.05), 0.12, 0.02)
        for x in (2.6, 4.1, 5.6):
            p.turned("Accent", at(x, 3.4, 3.7), at(x, 3.4, 4.6), [(0, 0.62), (0.8, 0.58), (1, 0.45)], 16)
        for k in range(6):
            p.slab("Detail" if k == 1 else "Accent", on(FRONT, 1.2), box(-4.6 + k * 1.1, 4.8, -3.7 + k * 1.1, 5.35, 0.1), 1.3, 0.12, both=True)
    with p.group("Handle and antenna"):
        tube(p, "Accent", [(-6.1, 4.0, 0.0), (-6.1, 5.8, 0.0), (-5.0, 6.45, 0.0), (5.0, 6.45, 0.0), (6.1, 5.8, 0.0), (6.1, 4.0, 0.0)], [0.36], 12)
        p.turned("Hardware", at(-4.0, 6.45, 0.0), at(4.0, 6.45, 0.0), [(0, 0.4), (0.04, 0.52), (0.96, 0.52), (1, 0.4)], 14)
        rod(p, "Accent", (5.4, 4.8, -1.4), (1.2, 6.8, -1.4), 0.14, 8)
    with p.group("Second speaker, folded onto the back"):
        p.slab("Primary", on(BACK, 2.1), box(-4.3, -2.4, 4.3, 4.6, 1.0), 2.0, 0.4, both=True)
        speaker(p, on(BACK, 4.15, 0, 0, 1.1), 2.75)
        for s in (1, -1):
            rod(p, "Accent", (s * 3.0 - 0.9, 5.0, -2.3), (s * 3.0 + 0.9, 5.0, -2.3), 0.42)
            p.slab("Hardware", on(BACK, 1.6), box(s * 3.0 - 0.7, 3.8, s * 3.0 + 0.7, 4.9, 0.2), 1.0, 0.15, both=True)
    with p.group("Red sticker, half torn off"):
        p.slab("Detail", on(FRONT, 3.88), [(-1.9, -2.75), (2.0, -2.75), (2.4, -2.45), (1.7, -2.3), (2.1, -2.2), (-1.9, -2.2)], 0.1, 0.02)
    return p
