"""Bad Dream. Two fat barrels grow out of a bent black shell, and thin claws close over them from behind."""

import math

from kit.antiair import bearings, belt, collars, pipe, receiver, slots, start

GRADE = "Forbidden"
MUZZLE = (0, 14.9, 0)
COLORS = ("#3a1f1c", "#6b6460", "#a5803f", "#17191c", "#4b5056")
GLOW = "#a0f06e"


def build():
    p = start("ForbiddenFlak3")
    with p.group("Housing"):
        receiver(p, 12, [(-14.0, 1.4, -1.4, 2.6), (-10.6, 2.8, -3.0, 3.6), (-3.0, 3.1, -3.2, 3.2), (1.0, 2.9, -2.2, 2.2)], 0.6)
    with p.group("Fat barrels"):
        for x in (-1.8, 1.8):
            pipe(p, "Hardware", 0.0, 12.0, [(0, 1.5), (0.5, 1.3), (1, 1.35)], x, 0, sides=28)
            collars(p, "Glow", x, 0, 3.2, 9.6, 4, 1.46, 0.35)
            slots(p, x, 0, 11.2, 1.4, 12, 3, "Hardware", "Hardware")
    with p.group("Claws"):
        for s in (1, -1):
            for a0, reach in ((78, 9.6), (35, 10.6), (-12, 10.0), (-55, 8.6)):
                a = math.radians(a0)
                c, k = math.cos(a), math.sin(a)
                p.horn("Primary", [(s * (1.8 + c * 0.6), -1.0, k * 2.2), (s * (1.8 + c * 2.4), 2.8, k * 3.4), (s * (1.8 + c * 2.3), 6.6, k * 3.0), (s * (1.8 + c * 1.35), reach, k * 1.35)], [0.7, 0.75, 0.55, 0.15], 6, 0.75)
    with p.group("Hanging rounds"):
        belt(p, [(-4.0, 4.0), (-6.0, 4.9), (-8.2, 5.2), (-10.4, 4.8), (-12.2, 3.6)], 12, 0.8, 6.6)
    with p.group("Bearings"):
        bearings(p, -2.4)
    return p
