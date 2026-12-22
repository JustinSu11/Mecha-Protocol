"""Pigeon Chaser. Two slim barrels with bright rings, a round pan of rounds on top and a ring sight in front."""

import math

from kit.antiair import barrel, bearings, cartridge, collars, receiver, ringsight, start, wear

GRADE = "Street"
MUZZLE = (0, 14.9, 0)
COLORS = ("#c23a5a", "#2f7fb0", "#e0b13a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetFlak")
    with p.group("Housing"):
        receiver(p, 3, [(-12.4, 1.8, -1.6, 1.4), (-10.0, 2.6, -2.2, 1.9), (-2.4, 2.8, -2.4, 1.9), (0.8, 2.5, -1.8, 1.5)], 0.4)
    with p.group("Slim barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.68, 2.0, 2.0, tip="Accent")
            collars(p, "Secondary", x, 0, 2.4, 11.0, 7, 1.05, 0.6)
    with p.group("Pan"):
        p.turned("Secondary", (0, -6.6, 1.6), (0, -6.6, 3.0), [(0, 3.2), (0.3, 4.6), (1, 4.7)], 40)
        for i in range(10):
            a = math.tau * (i + 0.5) / 10
            c, s = math.cos(a), math.sin(a)
            cartridge(p, (c * 4.6, -6.6 + s * 4.6, 3.3), (c * 0.7, -6.6 + s * 0.7, 3.3), 0.7, 3, 14)
        p.turned("Accent", (0, -6.6, 2.8), (0, -6.6, 4.5), [(0, 1.4), (0.7, 1.4), (1, 1.0)], 6)
    with p.group("Ring sight"):
        ringsight(p, 0.2, 4.0, 1.7, channel="Hardware")
        p.turned("Hardware", (0, 0.2, 0.8), (0, 0.2, 2.6), [(0, 0.5), (1, 0.35)], 12)
    with p.group("Bearings"):
        bearings(p, -1.6, 0, 2.6)
    wear(p, 3)
    return p
