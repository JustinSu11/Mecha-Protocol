"""What the small side-mounted tools share, such as seekers and repair beams: 8 wide, 8 high, 20 deep."""

import math

from kit.kit import box
from kit.weapon import cross, left, right

SIDE, INNER, HALF = 4.0, 1.7, 1.5

# The smallest plate around the pivot that still has room for the bolts of the bearing.
PLATE = box(-3.95, -3.95, 3.95, 3.95, 1.6)


def pivot(p, left_plate, right_plate, chips=(1, 1)):
    """The bearing on the left and the clutch on the right. The plates need at least 3.85 studs on every side of the pivot."""
    p.mount(-SIDE, -INNER - 0.35, 3.0)
    p.ring_of_bolts(left(-INNER - 0.67), 3.5, 8, 0, 0.22, turn=0.31)
    p.slab("Primary", left(-INNER), p.chipped(left_plate, chips[0], 0.5), 0.67, 0.2)
    p.slab("Primary", right(INNER), p.chipped(right_plate, chips[1], 0.5), 0.67, 0.2)
    p.clutch(INNER + 0.6, SIDE - 0.25)


def body(p, outline, cap=1.35):
    """The inner frame and the plug at its back end."""
    p.slab("Secondary", right(-HALF), outline, 2 * HALF, 0.25, both=True)
    y = min(y for y, _ in outline) + 0.1
    steps = [(0, cap), (0.2, cap * 1.05), (0.5, cap * 1.05), (0.6, cap * 0.8), (0.9, cap * 0.8), (1, cap * 0.65)]
    p.turned("Hardware", (0, y, 0), (0, -10, 0), steps, 24)
    p.ring_of_bolts(cross(y), 1.72, 4, 0, 0.2, math.pi / 4)
