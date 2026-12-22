"""Midnight Minute. A round clock face of rounds behind two fat black barrels. Red light shows between its teeth."""

import math

from kit.antiair import bearings, cartridge, collars, frame, pipe, receiver, slots, start

GRADE = "Forbidden"
MUZZLE = (0, 14.9, 0)
COLORS = ("#1f2630", "#5a6a86", "#8b8a92", "#17191c", "#4b5056")
GLOW = "#ff0a5a"


def build():
    p = start("ForbiddenFlak2")
    with p.group("Housing"):
        receiver(p, 12, [(-7.0, 2.6, -2.6, 2.6), (-5.0, 3.1, -3.0, 3.0), (-1.4, 3.1, -3.0, 3.0), (1.2, 2.9, -2.2, 2.2)], 0.45)
    with p.group("Fat barrels"):
        for x in (-1.8, 1.8):
            pipe(p, "Hardware", 0.0, 12.0, [(0, 1.3), (1, 1.3)], x, 0, sides=28)
            pipe(p, "Glow", 1.8, 10.4, [(0, 1.42), (1, 1.42)], x, 0, sides=28)
            collars(p, "Primary", x, 0, 1.9, 10.5, 6, 1.68, 1.1, 12)
            slots(p, x, 0, 11.0, 1.4, 12, 2, "Hardware", "Primary")
    with p.group("Clock"):
        points = []
        for i in range(24):
            for k, r in ((0.0, 5.0), (0.5, 5.0), (0.5, 5.7), (1.0, 5.7)):
                a = math.tau * (i + k * 0.98) / 24
                points.append((math.cos(a) * r, math.sin(a) * r))
        p.slab("Primary", frame((0, -8.0, 0), (1, 0, 0), (0, 0, 1)), points, 1.0, 0.0)
        pipe(p, "Glow", -9.3, -8.9, [(0, 4.7), (1, 4.7)], sides=48)
        pipe(p, "Hardware", -10.0, -7.0, [(0, 1.6), (0.3, 2.0), (1, 2.6)], sides=24)
        for i in range(12):
            a = math.tau * i / 12
            c, s = math.cos(a) * 3.7, math.sin(a) * 3.7
            cartridge(p, (c, -14.4, s), (c, -8.8, s), 0.72, 12)
        pipe(p, "Primary", -13.6, -12.6, [(0, 4.2), (0.3, 4.5), (0.7, 4.5), (1, 4.2), (1, 3.0), (0, 3.0), (0, 4.2)], sides=36)
        for angle, long in ((90, 3.2), (210, 2.3)):
            a = math.radians(angle)
            p.turned("Accent", (0, -10.2, 0), (math.cos(a) * long, -10.2, math.sin(a) * long), [(0, 0.35), (0.8, 0.25), (1, 0.1)], 8)
    with p.group("Bearings"):
        bearings(p, -2.6)
    return p
