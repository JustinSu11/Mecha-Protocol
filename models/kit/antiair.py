"""The flak gun in the look Justin approved on 2026-12-22, see docs/references/mech-look/README.md. What makes people see an
anti-aircraft gun and not a launcher or a shotgun is in docs/models/flak.md:

- two or four barrels side by side, with a cone at every mouth that hides the flash
- a fat spring around each barrel that takes the kick
- pointed rounds on top, in clips or drums, because it fires fast
- a big ring sight, to lead a target that flies

It hangs between two round bearings on the side of a mech. It is 12 wide, 30 long and 14 high, with the pivot at the origin
and the muzzles in front."""

import math

from kit.kit import Part, box, frame
from kit.scatter import WEAR, case, flank, pipe
from kit.shell import chips
from kit.shotgun import receiver

SIZE = (12, 30, 14)


def start(name):
    p = Part(name, SIZE, 7)
    p.bevel = 0.14
    return p


def bearings(p, y=-2.0, z=0.0, inner=3.2):
    """The axle with a round bearing on both sides that bolts to the mech."""
    p.turned("Hardware", (-5.2, y, z), (5.2, y, z), [(0, 1.5), (1, 1.5)], 20)
    for s in (1, -1):
        p.turned("Hardware", (s * inner, y, z), (s * 4.7, y, z), [(0, 2.5), (0.7, 2.5), (1, 2.0)], 24)
        p.turned("Hardware", (s * 4.4, y, z), (s * 5.75, y, z), [(0, 2.3), (0.15, 2.8), (0.9, 2.8), (1, 2.55)], 32)
        p.turned("Accent", (s * 5.6, y, z), (s * 6, y, z), [(0, 1.5), (0.6, 1.5), (1, 1.25)], 6)


def barrel(p, x, z, y0, y1, r, cone=1.8, long=2.6, channel="Hardware", tip="Hardware"):
    """An open barrel that ends in a cone. `cone` is how much wider its mouth is."""
    pipe(p, channel, y0, y1 - long + 0.3, [(0, r), (1, r)], x, z, sides=28)
    m = y1 - long
    big, hole = r * cone, r * 0.7
    pipe(p, tip, m, y1, [(0, r * 1.02), (0.05, r * 1.25), (0.16, r * 1.25), (0.2, r * 1.08), (0.92, big), (1, big), (1, big * 0.84), (0.3, hole), (0.3, 0.03)], x, z, sides=28)


def spring(p, x, z, y0, y1, r, turns=8, thick=0.3, channel="Detail"):
    """A coil around a barrel, between two collars."""
    points = []
    for i in range(turns * 4 + 1):
        a = math.tau * i / 4
        points.append((x + math.cos(a) * r, y0 + 0.4 + (y1 - y0 - 0.8) * i / (turns * 4), z + math.sin(a) * r))
    p.horn(channel, points, [thick] * 2, 6)
    for a, b in ((y0 - 0.3, y0 + 0.5), (y1 - 0.5, y1 + 0.3)):
        pipe(p, "Hardware", a, b, [(0, r + 0.3), (0.2, r + 0.5), (0.8, r + 0.5), (1, r + 0.3)], x, z, sides=28)


def cartridge(p, a, b, r, grade, sides=16):
    """A pointed round from a to b: a brass case with a neck, and a tip with a band."""
    p.turned("Accent", a, b, [(0, r * 0.95), (0.03, r * 1.1), (0.07, r * 1.1), (0.09, r * 0.9), (0.12, r), (0.5, r), (0.58, r * 0.74), (0.62, r * 0.74)], sides)
    p.turned("Glow" if grade >= 7 else "Hardware", a, b, [(0.61, r * 0.76), (0.67, r * 0.76)], sides)
    p.turned("Secondary", a, b, [(0.66, r * 0.72), (0.76, r * 0.66), (0.9, r * 0.36), (1, r * 0.1)], sides)


def clip(p, x, y, z, count, grade, r=0.62, long=6.2, step=1.25, channel="Hardware"):
    """Rounds that lie on top of each other in a feed, with their tips to the front."""
    high = count * step
    for s in (1, -1):
        p.slab(channel, frame((x + s * (r + 0.12) - 0.14, 0, 0), (0, 1, 0), (0, 0, 1)), [(y - long * 0.5, z - 0.6), (y - long * 0.02, z - 0.6), (y - long * 0.08, z + high - 0.7), (y - long * 0.4, z + high - 0.7)], 0.28, 0.06)
    p.slab(channel, frame((x - r - 0.2, y - long * 0.53, 0), (1, 0, 0), (0, 0, 1)), box(0, z - 0.6, 2 * r + 0.4, z + high - 0.9, 0.1), 0.35, 0.05)
    for i in range(count):
        cartridge(p, (x, y - long / 2, z + step * i + 0.2), (x, y + long / 2, z + step * i + 0.2), r, grade)


def ringsight(p, y, z, r, spokes=4, channel="Accent", x=0.0):
    """The web of rings that an anti-aircraft gunner leads a target with, on a post."""
    for size, thick in ((r, 0.17), (r * 0.62, 0.12), (r * 0.26, 0.12)):
        p.loop(channel, [(x + math.cos(math.tau * i / 32) * size, y, z + math.sin(math.tau * i / 32) * size) for i in range(32)], thick, 8)
    for i in range(spokes):
        a = math.tau * (i + 0.5) / spokes
        p.turned(channel, (x + math.cos(a) * r * 0.26, y, z + math.sin(a) * r * 0.26), (x + math.cos(a) * r, y, z + math.sin(a) * r), [(0, 0.09), (1, 0.09)], 8)


def wear(p, grade):
    if WEAR[grade - 1]:
        with p.group("Chips"):
            chips(p, WEAR[grade - 1], 3, size=0.7)
            if grade == 1:
                chips(p, 20, 4, "Secondary", 0.7)


__all__ = ["barrel", "bearings", "box", "case", "cartridge", "clip", "flank", "frame", "pipe", "receiver", "ringsight", "spring", "start", "wear"]
