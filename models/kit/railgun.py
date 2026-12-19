"""What the railguns share. Every gap between two rails stays at least 2.2 studs high, also between the clamps."""

from kit.kit import box
from kit.weapon import SIDES, flip, out


def clamp(p, s, y, half, low, high, long=0.8, channel="Accent"):
    """Two jaws beside one rail and a bridge over its back. It never reaches the other rail."""
    for side, sign in SIDES:
        f, place = y * sign, side((half - 0.05) * sign)
        jaw = [(f - long, low), (f + long, low), (f + long, high + 0.1), (f + long * 0.55, high + 0.7)]
        jaw += [(f - long * 0.55, high + 0.7), (f - long, high + 0.1)]
        p.slab(channel, place, flip(jaw, s), 0.9, 0.16)
        p.bolt(place, f, (low + high) / 2 * s, 0.9, 0.3)
    p.slab(channel, out(s)((high - 0.1) * s, y), box(-half - 0.1, -long * 0.75, half + 0.1, long * 0.75, 0.2), 0.85, 0.16)
