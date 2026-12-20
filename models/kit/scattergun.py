"""What the scatterguns share: 12 wide, 10 high, 24 deep, with eight bores that show inside the open mouth."""

import math

from kit.kit import box
from kit.weapon import cheeks, cross, right

SIDE, INNER = 6.0, 3.3


def pivot(p, left_plate, right_plate, chips=(2, 1)):
    cheeks(p, left_plate, right_plate, chips, SIDE, INNER)


def spine(p, profile=None):
    """The inner frame. It shows in the gaps between the armor. The profile is (y, z)."""
    p.slab("Secondary", right(-INNER + 0.3), profile or SPINE, 2 * INNER - 0.6, 0.3, both=True)


# The frame of most scatterguns. Those that use it share one mesh.
SPINE = [(-8.6, -2.2), (-4.4, -3.2), (3.4, -3.2), (3.4, 3.2), (-4.4, 3.2), (-8.6, 2.2)]


def bores(p, y, w, h, z=0.0, channel="Accent"):
    """The plate at the back of the mouth, with one open bore for each of the eight pellets."""
    p.slab("Hardware", cross(y, 0, z), box(-w, -h, w, h, 0.4), 0.8, 0.12)
    r = min(w / 4.6, h / 2.3)
    for i in range(4):
        for j in range(2):
            bore(p, channel, (i - 1.5) * w / 2.15, y, z + (j - 0.5) * h * 0.98, r)


def bore(p, channel, x, y, z, r, length=1.8):
    steps = [(0, r), (0.75, r), (0.8, r * 1.15), (1, r * 1.1), (1, r * 0.72), (0.15, r * 0.66), (0.15, 0.02)]
    p.turned(channel, (x, y - 0.3, z), (x, y - 0.3 + length, z), steps, 16)


def round_bores(p, y, r, z=0.0, channel="Accent"):
    """The same for a round mouth: seven bores around one."""
    p.turned("Hardware", (0, y - 0.8, z), (0, y, z), [(0, r), (0.85, r), (1, r * 0.96)], 32)
    bore(p, channel, 0, y, z, r * 0.3)
    for i in range(7):
        a = 2 * math.pi * i / 7 + math.pi / 2
        bore(p, channel, math.cos(a) * r * 0.68, y, z + math.sin(a) * r * 0.68, r * 0.28)


def drum(p, y0, y1, z, r, ribs=8):
    """A drum magazine under the barrel, seen as a wheel from the front and as a ribbed can from the side."""
    d = y1 - y0
    steps = [(0, r * 0.7), (0.25 / d, r * 0.78), (0.3 / d, r * 0.94), (0.6 / d, r)]
    at = 0.9
    while at < d - 1.2:
        steps += [(at / d, r), ((at + 0.12) / d, r * 0.93), ((at + 0.42) / d, r * 0.93), ((at + 0.54) / d, r)]
        at += 1.15
    steps += [(1 - 0.6 / d, r), (1 - 0.3 / d, r * 0.94), (1 - 0.25 / d, r * 0.78), (1, r * 0.7)]
    p.turned("Hardware", (0, y0, z), (0, y1, z), steps, 32)
    p.ring_of_bolts(cross(y0 + 0.25, 0, z), r * 0.84, ribs, 0, 0.24)
