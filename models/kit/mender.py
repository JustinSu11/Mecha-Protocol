"""What the repair beams share. None of them has a barrel: the front is an emitter, so nobody takes it for a gun."""

import math

from mathutils import Matrix

from kit.kit import box
from kit.small import body, pivot
from kit.weapon import collar, right, top, tube

# The frame of each style from the side, as (y, z).
FRAMES = {
    "Repair beam": [(-8.7, -2.0), (-7.6, -2.8), (2.6, -2.8), (4.0, -1.6), (4.0, 1.6), (2.6, 2.8), (-7.6, 2.8), (-8.7, 2.0)],
    "Long beam": [(-8.7, -1.7), (-7.6, -2.5), (1.6, -2.5), (3.6, -1.1), (3.6, 1.1), (1.6, 2.5), (-7.6, 2.5), (-8.7, 1.7)],
    "Surge": [(-8.7, -2.0), (-7.6, -2.8), (3.0, -2.8), (4.2, -2.2), (4.2, 2.2), (3.0, 2.8), (-7.6, 2.8), (-8.7, 2.0)],
    "Pulse": [(-8.7, -2.0), (-7.6, -2.8), (2.0, -2.8), (3.8, -1.3), (3.8, 1.3), (2.0, 2.8), (-7.6, 2.8), (-8.7, 2.0)],
}
TANK = (6.3, 2.75)  # the middle of the round tank, and how big the ball in it can be
HOOPS = (5.2, 7.1, 8.7)  # where the long rod goes through its focusing rings


def coil(p, y0, y1, r, count, core, sides=30):
    """Fat windings around a core, between two flanges."""
    p.turned("Hardware", (0, y0 - 0.3, 0), (0, y1 + 0.3, 0), [(0, core), (1, core)], 20)
    step = (y1 - y0) / count
    for i in range(count):
        a = y0 + step * i
        steps = [(0.04, core), (0.04, r - 0.22), (0.2, r), (0.8, r), (0.96, r - 0.22), (0.96, core)]
        p.turned("Hardware", (0, a, 0), (0, a + step, 0), steps, sides)


def base(p, style, left_plate, right_plate, chips=(1, 1)):
    """The frame and the emitter. The tools of one style share these two meshes, so add nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pivot(p, left_plate, right_plate, chips)
    body(p, FRAMES[style])
    if style == "Repair beam":
        # A coil, and a fork of three prongs that leaves room for a core between them.
        coil(p, 4.0, 6.3, 1.95, 4, 1.2)
        p.turned("Hardware", (0, 6.3, 0), (0, 7.1, 0), [(0, 1.75), (0.2, 2.0), (0.7, 2.0), (1, 1.5)], 28)
        for i in range(3):
            a = math.tau * i / 3 + math.pi / 2
            c, s = math.cos(a), math.sin(a)
            p.horn("Hardware", [(c * 1.5, 6.7, s * 1.5), (c * 2.05, 7.8, s * 2.05), (c * 1.7, 9.2, s * 1.7), (c * 0.75, 9.85, s * 0.75)], [0.45, 0.42, 0.36, 0.16], 8, 0.75, (-s, 0, c))
            p.turned("Hardware", (c * 1.75, 7.6, s * 1.75), (c * 2.35, 7.9, s * 2.35), [(0, 0.3), (0.3, 0.42), (0.7, 0.42), (1, 0.28)], 12)
    elif style == "Long beam":
        p.turned("Hardware", (0, 3.4, 0), (0, 10, 0), [(0, 1.2), (0.12, 1.2), (0.16, 0.8), (0.2, 0.42), (0.9, 0.34), (0.91, 0.55), (0.96, 0.6), (1, 0.3)], 20)
        for k, y in enumerate(HOOPS):
            r = 1.75 - k * 0.3
            collar(p, "Hardware", y, y + 0.42, r, r, 0.4, sides=28, chamfer=0.1)
            for i in range(3):
                a = math.tau * i / 3 + math.pi / 2
                c, s = math.cos(a), math.sin(a)
                p.turned("Hardware", (c * 0.25, y + 0.21, s * 0.25), (c * (r + 0.1), y + 0.21, s * (r + 0.1)), [(0, 0.17), (1, 0.13)], 8)
    elif style == "Surge":
        coil(p, 4.2, 6.8, 3.0, 3, 1.8, 34)
        steps = [(6.8, 1.9), (7.4, 1.9), (8.6, 2.7), (9.7, 3.5), (10, 3.45), (10, 3.1), (8.7, 2.3), (7.8, 1.5)]
        tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=36)
        # A grate of rings and bars inside the trumpet.
        p.turned("Hardware", (0, 7.5, 0), (0, 9.3, 0), [(0, 1.3), (0.4, 0.8), (0.8, 0.7), (1, 0.35)], 20)
        collar(p, "Hardware", 8.9, 9.25, 1.6, 1.6, 0.22, sides=28, chamfer=0.07)
        for i in range(6):
            place = Matrix.Rotation(math.tau * i / 6, 4, "Y") @ right(-0.11)
            p.slab("Hardware", place, [(8.75, 0.4), (9.15, 0.4), (9.5, 3.15), (9.1, 3.0)], 0.22, 0.04, both=True)
    else:
        # Hoops and end caps around a round tank. The ball in it is each part's own.
        y, r = TANK
        for x, w in ((y - 0.25, r + 0.02), (y - 1.75, r * 0.8), (y + 1.35, r * 0.82)):
            collar(p, "Hardware", x, x + 0.5, w - 0.05, w - 0.05, 0.36, sides=34, chamfer=0.1)
        for i in range(4):
            spin = Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi * (i + 0.5) / 2, 4, "Y")
            arc = [math.pi * (0.1 + 0.8 * k / 10) for k in range(11)]
            outline = [(-math.cos(a) * (r + 0.28), math.sin(a) * (r + 0.28)) for a in arc][::-1] + [(-math.cos(a) * (r - 0.12), math.sin(a) * (r - 0.12)) for a in arc]
            p.slab("Hardware", spin @ right(-0.2), outline, 0.4, 0.08, both=True)
        p.turned("Hardware", (0, 3.2, 0), (0, 4.4, 0), [(0, 1.3), (0.4, 1.5), (0.8, 1.5), (1, 1.3)], 24)
        steps = [(8.4, 1.0), (8.6, 1.25), (9.2, 1.25), (9.5, 1.05), (9.8, 1.15), (10, 1.05), (10, 0.75), (9.4, 0.3)]
        tube(p, "Hardware", [(a, w, w) for a, w in steps], sides=26)
        # Three ribs and a solid bead close the nozzle, so that it doesn't read as a muzzle.
        p.turned("Hardware", (0, 9.2, 0), (0, 10, 0), [(0, 0.26), (0.45, 0.36), (0.8, 0.36), (1, 0.16)], 14)
        for i in range(3):
            place = Matrix.Rotation(math.tau * i / 3, 4, "Y") @ right(-0.09)
            p.slab("Hardware", place, [(9.5, 0.15), (9.88, 0.15), (9.88, 0.95), (9.5, 0.95)], 0.18, 0.03, both=True)
        p.slab("Hardware", top(0.9), box(-0.5, 7.9, 0.5, 9.3, 0.15), 0.8, 0.12)


def ball(p, channel, r=TANK[1], low=0.0, high=1.0):
    """What the tank holds. `low` and `high` cut it off below and above."""
    steps = [low + (high - low) * i / 14 for i in range(15)]
    c = TANK[0]
    a, b = (0, c, -r + 2 * r * low), (0, c, -r + 2 * r * high)
    p.turned(channel, a, b, [(i / 14, max(math.sqrt(max(r * r - (r - 2 * r * t) ** 2, 0)), 0.15)) for i, t in enumerate(steps)], 30)
