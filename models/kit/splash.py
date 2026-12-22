"""The splash launcher in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md.

A recoilless gun gives it the outline: one fat tube that is open at both ends, a wide mouth in front and a blast cone at the
back. It throws round shells, so every launcher shows some of them waiting: that and the cone tell it from a shotgun. A black
yoke with a round bearing on both sides holds the tube, so it hangs on a mech.
Each of the twelve has a tube, a mouth and a feed of its own, in its script in models/parts. This file has what they share.

It is 14 wide, 28 long and 14 high, with the pivot at the origin and the muzzle at the front."""

import math

from kit.kit import Part, box
from kit.scatter import WEAR, case, flank, pipe
from kit.shell import CUTS, chips, state

SIZE = (14, 28, 14)


def ball(p, channel, x, y, z, r, sides=20):
    """A round shell."""
    steps = [(0.5 - math.cos(math.pi * i / 10) / 2, max(math.sin(math.pi * i / 10) * r, 0.03)) for i in range(11)]
    p.turned(channel, (x, y - r, z), (x, y + r, z), steps, sides)


def shot(p, x, y, z, r, grade):
    """A shell with a band around it. The band glows on the rare ones."""
    ball(p, "Secondary", x, y, z, r)
    pipe(p, "Glow" if grade >= 7 else "Accent", y - r * 0.16, y + r * 0.16, [(0, r * 0.97), (0.2, r * 1.05), (0.8, r * 1.05), (1, r * 0.97)], x, z, sides=20)


def tube(p, channel, y0, y1, r, bore, z=0.0, x=0.0, deep=4.0, lip=0.0, sides=32):
    """An open tube. `lip` makes it wider at the mouth."""
    n = y1 - y0
    at = lambda y: (y - y0) / n  # noqa: E731
    pipe(p, channel, y0, y1, [(0, r), (at(y1 - 3), r), (at(y1 - 0.6), r + lip), (at(y1 - 0.2), r + lip), (1, r + lip - 0.2), (1, bore + lip), (at(y1 - deep), bore), (at(y1 - deep), 0.03)], x, z, sides=sides)


def cone(p, channel, y0, y1, wide, narrow, z=0.0, x=0.0, light=None):
    """The blast cone at the back. It opens toward the back."""
    pipe(p, channel, y1, y0, [(0, narrow), (0.25, narrow), (0.85, wide), (0.97, wide), (1, wide - 0.2), (1, wide - 0.55), (0.45, narrow * 0.7), (0.45, 0.03)], x, z, sides=28)
    if light:
        n = y1 - y0
        pipe(p, light, y1 - n * 0.4, y1 - n * 0.5, [(0, narrow * 0.6), (1, narrow * 0.6)], x, z, sides=20)


def yoke(p, inner, z=0.0, y=-1.0):
    """The black fork with a round bearing on both sides that hangs the launcher on the mech."""
    for s in (1, -1):
        p.turned("Hardware", (s * inner, y, z), (s * 6.6, y, z), [(0, 2.7), (0.35, 2.7), (0.4, 3.4), (0.94, 3.4), (1, 3.15)], 28)
        p.turned("Accent", (s * 6.4, y, z), (s * 7, y, z), [(0, 1.7), (0.7, 1.7), (1, 1.45)], 6)
        p.slab("Hardware", flank(s, inner - 0.3, y, z - 2.6), box(-2.0, -2.2, 2.0, 2.6, 0.5), 1.4, 0.15)
    case(p, "Hardware", [(y - 2.2, inner + 0.7, z - 5.3, z - 3.6), (y + 2.2, inner + 0.7, z - 5.3, z - 3.6)], corner=0.3)


def jacket(p, grade, body, corner=0.58, inset=0.4):
    """The armor around the tube, cut the way its grade is. The body is a list of (y, half width, low side, high side)."""
    kind = state(grade)
    floats = kind == "floating"
    case(p, "Hardware" if grade < 7 else "Glow", body, 0.015, 0.985, -inset, corner=corner)
    for i, (first, last) in enumerate(CUTS[kind]):
        channel = "Secondary" if kind == "patched" and i == 1 else "Primary"
        case(p, channel, body, first, last, 0.05 if floats else 0, (0.05, 0.1, 0.12, 0.12, 0.1)[i] if floats else 0, corner)


def start(name, grade):
    p = Part(name, SIZE, 11)
    p.bevel = 0.16
    return p


def wear(p, grade):
    if WEAR[grade - 1]:
        with p.group("Chips"):
            chips(p, WEAR[grade - 1], 3, size=0.8)
            if grade == 1:
                chips(p, 20, 4, "Secondary", 0.8)
