"""What the railguns share. Every gap between two rails stays at least 2.2 studs high, also between the clamps."""

from kit.kit import box, frame


def right(x, y=0, z=0):
    return frame((x, y, z), (0, 1, 0), (0, 0, 1))


def left(x, y=0, z=0):
    """Counts backwards: a point 3 studs in front is at -3."""
    return frame((x, y, z), (0, -1, 0), (0, 0, 1))


def top(z, y=0, x=0):
    return frame((x, y, z), (1, 0, 0), (0, 1, 0))


def bottom(z, y=0, x=0):
    return frame((x, y, z), (-1, 0, 0), (0, 1, 0))


def cross(y, x=0, z=0):
    """A cross-section, seen from behind. The piece grows towards the back."""
    return frame((x, y, z), (1, 0, 0), (0, 0, 1))


def front(y, x=0, z=0):
    """The same from the front. The piece grows towards the muzzle."""
    return frame((x, y, z), (-1, 0, 0), (0, 0, 1))


def flip(points, s):
    """The same outline for the upper rail (1) or the lower one (-1)."""
    return points if s > 0 else [(a, -b) for a, b in reversed(points)]


def out(s):
    return top if s > 0 else bottom


def cheeks(p, left_plate, right_plate, chips=(2, 1)):
    """The bearing on the left, the clutch on the right, and the plate around each."""
    p.mount(-5.0, -2.7)
    p.ring_of_bolts(left(-3.02), 4.2, 10, 0, 0.26, turn=0.31)
    p.slab("Primary", left(-2.35), p.chipped(left_plate, chips[0]), 0.67, 0.27)
    p.slab("Primary", right(2.35), p.chipped(right_plate, chips[1]), 0.67, 0.27)
    p.clutch(2.95, 4.75)


def clamp(p, s, y, half, low, high, long=0.8, channel="Accent"):
    """Two jaws beside one rail and a bridge over its back. It never reaches the other rail."""
    for side, sign in ((right, 1), (left, -1)):
        f, place = y * sign, side((half - 0.05) * sign)
        jaw = [(f - long, low), (f + long, low), (f + long, high + 0.1), (f + long * 0.55, high + 0.7)]
        jaw += [(f - long * 0.55, high + 0.7), (f - long, high + 0.1)]
        p.slab(channel, place, flip(jaw, s), 0.9, 0.16)
        p.bolt(place, f, (low + high) / 2 * s, 0.9, 0.3)
    p.slab(channel, out(s)((high - 0.1) * s, y), box(-half - 0.1, -long * 0.75, half + 0.1, long * 0.75, 0.2), 0.85, 0.16)


def breech_cap(p, y, r, bolts, count=8):
    """The stepped plug at the back end, inside a ring of bolts."""
    steps = [(0, r), (0.2, r * 1.05), (0.5, r * 1.05), (0.6, r * 0.8), (0.9, r * 0.8), (1, r * 0.65)]
    p.turned("Hardware", (0, y, 0), (0, -24, 0), steps, 24)
    p.ring_of_bolts(cross(y), bolts, count, 0, 0.28)
