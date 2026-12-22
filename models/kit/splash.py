"""The splash launcher in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md.

Justin asked for "more gunpowder turret esque", with Gundam, Evangelion, Pacific Rim and Star Wars as references. So each one
is a gun turret that throws grenades: an armored breech, a sloped plate where the barrel comes out, a short fat barrel with
recoil cylinders or a muzzle brake, and brass grenades in a belt, a magazine, a cylinder or a drum. The big round bearings on
both sides are what the turret tilts on, so it hangs on a mech and nobody has to hold it.
Each of the twelve has a breech, a barrel and a feed of its own, in its script in models/parts. This file has what they share.

It is 14 wide, 28 long and 14 high, with the pivot at the origin and the muzzle at the front."""

import math

from mathutils import Vector

from kit.kit import Part, box
from kit.scatter import WEAR, case, flank, pipe
from kit.shell import CUTS, chips, state

SIZE = (14, 28, 14)


def grenade(p, a, b, r, grade, sides=20):
    """A fat round from a to b: a brass case with a rim, a band and a blunt nose. The band glows on the rare ones."""
    a, b = Vector(a), Vector(b)
    p.turned("Accent", a, a.lerp(b, 0.56), [(0, r * 0.95), (0.05, r * 1.06), (0.14, r * 1.06), (0.16, r * 0.9), (0.22, r), (1, r)], sides)
    p.turned("Glow" if grade >= 7 else "Hardware", a.lerp(b, 0.55), a.lerp(b, 0.66), [(0, r * 0.93), (1, r * 0.93)], sides)
    p.turned("Secondary", a.lerp(b, 0.65), b, [(0, r), (0.35, r * 0.96), (0.65, r * 0.78), (0.88, r * 0.48), (1, r * 0.2)], sides)


def recoil(p, x, z, y0, y1, r=0.75):
    """A recoil cylinder beside the barrel: a black sleeve and a bright rod."""
    m = y0 + (y1 - y0) * 0.6
    pipe(p, "Hardware", y0, m, [(0, r), (0.9, r), (0.92, r * 1.2), (1, r * 1.2)], x, z, sides=16)
    pipe(p, "Detail", m - 0.2, y1 - 0.5, [(0, r * 0.55), (1, r * 0.55)], x, z, sides=12)
    pipe(p, "Hardware", y1 - 0.9, y1, [(0, r), (0.8, r), (1, r * 0.8)], x, z, sides=6)


def tube(p, channel, y0, y1, r, bore, z=0.0, x=0.0, deep=4.0, lip=0.0, sides=32):
    """An open tube. `lip` makes it wider at the mouth."""
    n = y1 - y0
    at = lambda y: (y - y0) / n  # noqa: E731
    pipe(p, channel, y0, y1, [(0, r), (at(y1 - 3), r), (at(y1 - 0.6), r + lip), (at(y1 - 0.2), r + lip), (1, r + lip - 0.2), (1, bore + lip), (at(y1 - deep), bore), (at(y1 - deep), 0.03)], x, z, sides=sides)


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
