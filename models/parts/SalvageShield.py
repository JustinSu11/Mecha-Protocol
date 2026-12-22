"""Satellite Dish: the Salvage shield. A big dish from a roof. One of its six leaves is gone, and a tin can does the listening."""

import math

from kit.blend import scars_on
from kit.block import TOP, on
from kit.dish import aim, base, leaf, rib, spot
from kit.kit import Part, box

GRADE = "Salvage"
#         weathered white, rust, bare aluminum, black iron, tin
COLORS = ("#c9c6ba", "#8a4d2c", "#a3a8a6", "#1c1d1f", "#b9b39c")


def bowl(r):
    return 0.06 * r * r


def build():
    p = Part("SalvageShield", (14, 14, 14), seed=92)
    base(p)
    p.shared = set()
    place = aim((0, -0.2, 1.2), 0.42)
    with p.group("Black pedestal with a bare metal strip"):
        p.turned("Hardware", (0, -1.6, -3.0), (0, -1.6, -0.6), [(0, 2.6), (0.25, 2.6), (0.35, 1.9), (1, 1.7)], 18)
        p.turned("Accent", (0, -1.6, -1.75), (0, -1.6, -1.5), [(0, 1.98), (0.3, 2.08), (0.7, 2.08), (1, 1.98)], 24)
    with p.group("Turning head with two arms"):
        p.slab("Secondary", on(TOP, -0.9), box(-2.0, -3.2, 2.0, -0.7, 0.5), 1.3, 0.3, both=True)
        for s in (1, -1):
            p.turned("Secondary", (s * 1.6, -2.2, -0.2), place @ spot(2.4, math.pi / 2 - s * 1.05, 0.1), [(0, 0.55), (1, 0.4)], 10)
        p.turned("Hardware", place @ spot(0, 0, -1.8), place @ spot(0, 0, 0.35), [(0, 1.0), (0.2, 1.5), (0.6, 1.6), (0.8, 2.0), (1, 2.0)], 20)
    with p.group("Five leaves of the dish"):
        for i in range(6):
            if i == 1:
                continue
            a0 = math.tau * i / 6 + 0.02
            leaf(p, "Accent" if i == 4 else "Primary", place, 1.2, 5.1, a0, a0 + math.tau / 6 - 0.04, bowl, 0.4, 5, 7)
        for i, count in ((0, 6), (2, 5), (3, 7), (5, 5)):
            a = math.tau * (i + 0.5) / 6
            scars_on(p, lambda u, v: place @ spot(v, u, bowl(v) + 0.02), (a - 0.35, a + 0.35), (2.4, 4.4), count, "Secondary")
    with p.group("Six ribs and a rim"):
        for i in range(6):
            rib(p, "Secondary", place, math.tau * i / 6, 1.0, 5.15, bowl, 0.4, 0.12, 0.85)
        for i in range(6):
            a0 = math.tau * i / 6
            if i == 1:
                # What holds the gap open is one bent wire.
                p.horn("Secondary", [place @ spot(5.15, a0, bowl(5.15)), place @ spot(4.8, a0 + 0.5, bowl(5.15) + 0.5), place @ spot(5.15, a0 + math.tau / 6, bowl(5.15))], [0.16], 6)
                continue
            path = [place @ spot(5.2, a0 + math.tau / 6 * k / 6, bowl(5.15)) for k in range(7)]
            p.horn("Secondary", path, [0.26], 8)
    with p.group("Tin can on three legs"):
        for i in (0, 2, 4):
            a = math.tau * i / 6
            p.horn("Hardware", [place @ spot(4.0, a, bowl(4.0)), place @ spot(2.2, a, 2.8), place @ spot(0.5, a, 4.6)], [0.17], 8)
        can = [(0, 0.8), (0.05, 0.95), (0.12, 0.95), (0.16, 0.85), (0.3, 0.85), (0.33, 0.92), (0.38, 0.85), (0.6, 0.85), (0.63, 0.92), (0.68, 0.85), (0.86, 0.85), (0.9, 0.95), (1, 0.95), (1, 0.75), (0.5, 0.7)]
        p.turned("Accent", place @ spot(0, 0, 5.8), place @ spot(0, 0, 3.9), can, 18)
        p.turned("Secondary", place @ spot(0, 0, 5.1), place @ spot(0, 0, 4.6), [(0, 0.88), (0, 0.98), (1, 0.98), (1, 0.88)], 18)
    with p.group("Cable down the back"):
        p.horn("Hardware", [place @ spot(0.9, -math.pi / 2, -1.2), (1.0, -3.9, -0.4), (1.6, -4.4, -2.6), (1.5, -3.2, -4.4)], [0.22], 8)
    return p
