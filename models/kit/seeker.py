"""What the seekers share: small guns whose barrel stays on the middle line, and a sensor that looks for a target."""

import math

from mathutils import Matrix

from kit.kit import box
from kit.small import body, pivot
from kit.weapon import collar, cross, right, top, tube

# The frame of each style from the side, as (y, z).
FRAMES = {
    "Seeker": [(-8.7, -2.0), (-7.6, -2.8), (3.6, -2.8), (4.8, -1.8), (4.8, 1.8), (3.6, 2.8), (-7.6, 2.8), (-8.7, 2.0)],
    "Wide eye": [(-8.7, -2.0), (-7.6, -2.8), (3.4, -2.8), (4.4, -2.2), (4.4, 2.2), (3.4, 2.8), (-7.6, 2.8), (-8.7, 2.0)],
    "Swarm": [(-8.7, -2.0), (-7.6, -2.8), (4.2, -2.8), (5.2, -2.2), (5.2, 2.2), (4.2, 2.8), (-7.6, 2.8), (-8.7, 2.0)],
    "Long leash": [(-8.7, -1.7), (-7.6, -2.5), (1.2, -2.5), (3.4, -1.1), (3.4, 1.1), (1.2, 2.5), (-7.6, 2.5), (-8.7, 1.7)],
}
EYE = (2.55, 2.45)  # the sensor beside the barrel: right and up
CELL = 0.82  # the size of one cell of the honeycomb


def cells():
    """The middles of the 19 small muzzles, the middle one first."""
    step = CELL * math.sqrt(3)
    spots = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i + j) <= 2:
                spots.append((step * math.cos(math.pi / 6) * (i + j), step * (0.5 * i - 0.5 * j)))
    return sorted(spots, key=lambda s: round(math.hypot(*s), 3))


def barrel(p, y0, r, bore, sides=24):
    steps = [(y0, r * 1.35), (y0 + 1.2, r * 1.35), (y0 + 1.5, r), (9.8, r), (10, r - 0.08), (10, bore + 0.05), (max(y0, 4), bore)]
    tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=sides)


def base(p, style, left_plate, right_plate, chips=(1, 1)):
    """The frame, the barrel and the sensor. The guns of one style share these two meshes, so add nothing else to Secondary and
    Hardware."""
    p.shared = {"Secondary", "Hardware"}
    pivot(p, left_plate, right_plate, chips)
    body(p, FRAMES[style])
    if style == "Seeker":
        barrel(p, 4.2, 0.85, 0.5)
        for k in range(4):
            collar(p, "Hardware", 6.0 + k * 0.55, 6.3 + k * 0.55, 0.8, 0.8, 0.32, sides=24, chamfer=0.07)
        collar(p, "Hardware", 8.9, 9.7, 0.8, 0.8, 0.35, sides=8)
        # The eye: a hooded tube on an arm. Its lens is each gun's own.
        x, z = EYE
        with p.placed(Matrix.Translation((x, 0, z))):
            steps = [(3.5, 0.85), (3.8, 1.1), (6.4, 1.1), (6.7, 1.28), (8.3, 1.28), (8.5, 1.2), (8.5, 1.0), (7.0, 0.95)]
            tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=26)
        arm = [(0.9, 0.9), (1.5, 0.7), (x + 0.5, z - 0.6), (x - 0.5, z + 0.5), (0.9, 2.3)]
        p.slab("Hardware", cross(4.9), arm, 1.1, 0.12, both=True)
    elif style == "Wide eye":
        barrel(p, 4.2, 0.8, 0.5)
        collar(p, "Hardware", 8.8, 9.7, 0.75, 0.75, 0.4, sides=8)
        steps = [(3.8, 2.0), (4.4, 2.8), (5.6, 3.15), (7.5, 3.25), (7.7, 3.15), (7.7, 2.9), (5.6, 2.8), (4.9, 2.3)]
        tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=40)
        for i in range(8):
            place = Matrix.Rotation(math.pi * (i + 0.5) / 4, 4, "Y") @ top(0)
            p.slab("Hardware", place @ Matrix.Translation((0, 0, 2.9)), box(-0.3, 4.9, 0.3, 7.3, 0.1), 0.55, 0.1)
    elif style == "Swarm":
        hexagon = [(math.cos(math.pi * i / 3 + math.pi / 6) * 3.7, math.sin(math.pi * i / 3 + math.pi / 6) * 3.7) for i in range(6)]
        p.slab("Hardware", cross(7.2), hexagon, 2.4, 0.3, both=True)
        for x, z in cells():
            with p.placed(Matrix.Translation((x, 0, z))):
                steps = [(6.9, CELL - 0.06), (9.7, CELL - 0.06), (10, CELL - 0.2), (10, 0.5), (7.3, 0.46)]
                tube(p, "Hardware", [(y, w, w) for y, w in steps], sides=6)
    else:
        barrel(p, 2.8, 0.62, 0.36)
        collar(p, "Hardware", 3.9, 6.2, 0.58, 0.58, 0.34, sides=8)
        for y in (8.3, 9.1):
            collar(p, "Hardware", y, y + 0.5, 0.55, 0.55, 0.4, sides=20, chamfer=0.1)
        # The antenna: a boom over the barrel, with rods across it that get shorter to the front. They start in front of the side plates.
        p.turned("Hardware", (0, -2.6, 3.35), (0, 9.4, 3.35), [(0, 0.2), (0.02, 0.28), (0.98, 0.28), (1, 0.18)], 10)
        for i in range(4):
            y, long = 4.6 + i * 1.45, 3.5 - i * 0.55
            p.turned("Hardware", (-long, y, 3.35), (long, y, 3.35), [(0, 0.1), (0.02, 0.2), (0.06, 0.2), (0.07, 0.13), (0.45, 0.13), (0.46, 0.36), (0.54, 0.36), (0.55, 0.13), (0.93, 0.13), (0.94, 0.2), (0.98, 0.2), (1, 0.1)], 10)
        for y, low in ((-2.3, 2.3), (4.9, 0.7)):
            p.slab("Hardware", right(-0.25), [(y - 0.55, low), (y + 0.55, low), (y + 0.25, 3.35), (y - 0.25, 3.35)], 0.5, 0.08, both=True)


def lens(p, channel="Accent"):
    """The lens of a plain seeker's eye."""
    x, z = EYE
    p.turned(channel, (x, 6.9, z), (x, 8.2, z), [(0, 1.0), (0.45, 0.98), (0.7, 0.8), (0.88, 0.5), (1, 0.12)], 24)
