"""The seeker in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md. It is a small gun that looks for
its target by itself, so what makes it a seeker is a big round camera eye in a fork, almost as wide as the gun, that looks past
the barrel. The ideas are a ship's Phalanx gun, whose radar and gun move as one, and the camera ball under a helicopter.

It hangs between two round bearings on the side of a mech. It is 8 wide, 20 long and 8 high, with the pivot at the origin and
the muzzle in front."""

import math

from mathutils import Matrix, Vector

from kit.antiair import cartridge, collars, fin, jacket, pipe, spring, wear
from kit.kit import Part, box, frame
from kit.scatter import case, flank
from kit.shotgun import receiver

SIZE = (8, 20, 8)


def start(name):
    p = Part(name, SIZE, 7)
    p.bevel = 0.1
    return p


def bearings(p, y=-3.0, z=-0.9, inner=1.9):
    """The axle with a round bearing on both sides that bolts to the mech."""
    p.turned("Hardware", (-3.4, y, z), (3.4, y, z), [(0, 0.9), (1, 0.9)], 20)
    for s in (1, -1):
        p.turned("Hardware", (s * inner, y, z), (s * 3.75, y, z), [(0, 1.5), (0.5, 1.5), (0.6, 1.95), (0.94, 1.95), (1, 1.75)], 32)
        p.turned("Accent", (s * 3.65, y, z), (s * 4, y, z), [(0, 1.0), (0.6, 1.0), (1, 0.8)], 6)


def muzzle(p, x, z, y0, y1, r, hole=None, channel="Hardware", sides=24):
    """An open barrel with a thick rim and a black bore."""
    hole = hole or r * 0.66
    pipe(p, channel, y0, y1, [(0, r), (0.8, r), (0.82, r * 1.25), (0.97, r * 1.25), (1, r * 1.12), (1, hole), (0.7, hole), (0.7, 0.03)], x, z, sides=sides)


def ball(p, channel, y, z, r, x=0.0, seam=True, sides=36):
    """The round body of the camera."""
    n = 12
    steps = [(0.5 - math.cos(math.pi * i / n) * 0.5, max(0.03, math.sin(math.pi * i / n) * r)) for i in range(n + 1)]
    p.turned(channel, (x, y - r, z), (x, y + r, z), steps, sides)
    if seam:
        p.turned("Hardware", (x, y - 0.12, z), (x, y + 0.12, z), [(0, r * 1.02), (1, r * 1.02)], sides)


def lens(p, y, z, r, grade, rim="Hardware", x=0.0, long=1.3, glass=None):
    """The front of the eye: a deep rim, rings that step inward, and the glass. `y` is where the glass starts."""
    pipe(p, rim, y - 0.5, y + long, [(0, r * 0.98), (0.3, r * 1.08), (0.92, r * 1.08), (1, r), (1, r * 0.84), (0.45, r * 0.76), (0.45, r * 0.6), (0.25, r * 0.56), (0.25, 0.03)], x, z, sides=36)
    pipe(p, glass or ("Glow" if grade >= 4 else "Accent"), y - 0.2, y + long * 0.42, [(0, r * 0.57), (0.5, r * 0.54), (0.8, r * 0.36), (1, 0.05)], x, z, sides=28)


def fork(p, channel, y, z, x, low, r=0.9, thick=0.55):
    """The two arms that hold the ball by its sides, from `low` up to its middle, with a round bolt."""
    for s in (1, -1):
        p.slab(channel, frame((s * x - thick / 2, 0, 0), (0, 1, 0), (0, 0, 1)), [(y - r * 1.5, low), (y + r * 1.1, low), (y + r, z), (y + r * 0.6, z + r * 0.85), (y - r * 0.6, z + r * 0.85), (y - r, z)], thick, 0.1, both=True)
        p.turned("Accent", (s * (x - 0.7), y, z), (s * (x + 0.5), y, z), [(0, r * 0.45), (0.8, r * 0.55), (1, r * 0.42)], 6)


def cable(p, points, r=0.2, channel="Hardware"):
    p.horn(channel, points, [r, r], 8)


__all__ = [
    "Matrix", "Vector", "ball", "bearings", "box", "cable", "cartridge", "case", "collars", "fin", "flank", "fork", "frame", "jacket",
    "lens", "muzzle", "pipe", "receiver", "spring", "start", "wear",
]
