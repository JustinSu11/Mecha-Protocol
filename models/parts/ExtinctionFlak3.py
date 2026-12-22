"""Frozen Watch. Shards of ice grow along two long barrels, all pointed forward. A wheel of rounds turns behind them."""

import math

from kit.antiair import barrel, bearings, pipe, receiver, start, wheel

GRADE = "Extinction"
MUZZLE = (0, 14.9, 0)
COLORS = ("#a9c3cf", "#3a5566", "#6f7f86", "#17191c", "#4b5056")
GLOW = "#8cd7ff"


def build():
    p = start("ExtinctionFlak3")
    with p.group("Housing"):
        receiver(p, 10, [(-12.6, 1.8, -2.4, 0.8), (-10.0, 2.7, -2.8, 1.6), (-2.4, 2.9, -2.8, 2.6), (1.2, 2.6, -1.8, 1.8)], 0.5)
    with p.group("Slim barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.74, 1.9, 2.2)
            pipe(p, "Glow", 1.6, 9.8, [(0, 0.94), (1, 0.94)], x, 0, sides=24)
    with p.group("Shards"):
        for s in (1, -1):
            for a0, y, long in ((90, -0.6, 8.6), (45, 0.8, 7.4), (10, -0.4, 10.4), (-30, 1.0, 7.0), (-75, -0.4, 8.4)):
                a = math.radians(a0)
                c, k = math.cos(a), math.sin(a)
                p.horn("Primary", [(s * (1.5 + c * 0.7), y, k * 1.5), (s * (1.6 + c * 1.4), y + long * 0.45, k * 1.75), (s * (1.6 + c * 1.5), y + long, k * 1.8)], [0.7, 0.85, 0.06], 5, 0.8)
    with p.group("Wheel of rounds"):
        wheel(p, -7.4, 2.4, 4.2, 9, 10, 0.8, 0, "Secondary")
    with p.group("Bearings"):
        bearings(p, -1.6, 0, 2.7)
    return p
