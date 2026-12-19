"""What the splash launchers share: 14 wide, 14 high, 28 deep, with a tube thicker and shorter than any cannon's, and round
shells."""

import math

from kit.scattergun import bore
from kit.weapon import breech_cap, cheeks, cross, right, tube

SIDE, INNER = 7.0, 4.0


def pivot(p, left_plate, right_plate, chips=(2, 1)):
    """The plates need at least 5.35 studs on every side of the pivot, for the bolts around the bearing."""
    cheeks(p, left_plate, right_plate, chips, SIDE, INNER, 5.0)


def spine(p, profile, half=INNER - 0.3):
    """The inner frame. It shows in the gaps between the armor. The profile is (y, z)."""
    p.slab("Secondary", right(-half), profile, 2 * half, 0.35, both=True)


def plug(p, y, r, bolts, count=10, z=0.0):
    breech_cap(p, y, r, bolts, count, -14, z)


def fat_tube(p, channel, y0, y1, r, wall, z=0.0, load="Accent", lip=0.25):
    """The barrel, with a loaded shell that shows in its mouth."""
    steps = [(y0, r, r), (y1 - 0.9, r, r), (y1 - 0.6, r + lip, r + lip), (y1 - 0.15, r + lip, r + lip), (y1, r, r)]
    inner, deep = r - wall, (y1 - y0) * 0.9
    tube(p, channel, steps + [(y1, inner + 0.1, inner + 0.1), (y1 - deep, inner, inner)], z, 40)
    shell(p, load, (0, y1 - 0.4 - inner * 1.12, z), inner * 0.95, (0, 1, 0))


def shell(p, channel, center, r, way=(0, 0, 1), band="Hardware"):
    """A round shell: a ball with a belt around it and a fuse on its nose."""
    a = [center[i] - way[i] * r for i in range(3)]
    b = [center[i] + way[i] * r for i in range(3)]
    steps = [math.pi * (i + 0.5) / 14 for i in range(14)]
    p.turned(channel, a, b, [((1 - math.cos(x)) / 2, math.sin(x) * r) for x in steps], 24)
    a = [center[i] - way[i] * r * 0.2 for i in range(3)]
    b = [center[i] + way[i] * r * 0.2 for i in range(3)]
    p.turned(band, a, b, [(0, r * 0.97), (0.15, r * 1.07), (0.85, r * 1.07), (1, r * 0.97)], 24)
    a = [center[i] + way[i] * r * 0.9 for i in range(3)]
    b = [center[i] + way[i] * r * 1.18 for i in range(3)]
    p.turned(band, a, b, [(0, r * 0.42), (0.5, r * 0.42), (0.7, r * 0.3), (1, r * 0.24)], 16)


def cylinder(p, y0, y1, z, r, count, hole, channel="Hardware", trim="Accent", empty=()):
    """A revolving cylinder with deep flutes between its chambers. Returns the centers of the chambers."""
    d, sides = y1 - y0, count * 12
    rings = []
    for y, k in ((y0, 0.86), (y0 + 0.25, 1), (y0 + d * 0.3, 1), (y0 + d * 0.42, 1), (y1 - 0.25, 1), (y1, 0.9)):
        flute = 0.0 if y < y0 + d * 0.35 else 0.13
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            dip = max(0.0, math.cos(a * count)) ** 2 * flute
            ring.append((math.cos(a) * r * (k - dip), y, math.sin(a) * r * (k - dip) + z))
        rings.append(ring)
    p.loft(channel, cross(0) @ cross(0).inverted(), rings)
    centers = []
    for i in range(count):
        a = 2 * math.pi * (i + 0.5) / count
        x, up = math.cos(a) * (r - hole * 1.28), math.sin(a) * (r - hole * 1.28) + z
        centers.append((x, up))
        if i not in empty:
            bore(p, trim, x, y1, up, hole, 0.75)
    return centers
