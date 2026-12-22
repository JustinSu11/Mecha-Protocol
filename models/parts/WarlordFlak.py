"""Vulture's Bane: two fat barrels with slotted brakes under a sharp black hood. Fat rounds climb into it on a belt from behind."""

import math

from kit.antiair import bearings, box, cartridge, case, flank, frame, pipe, receiver, start, wear

GRADE = "Warlord"
MUZZLE = (0, 14.9, 0)
COLORS = ("#7d1f1c", "#2c2a2e", "#b98a35", "#17181b", "#8b8580")
GLOW = "#ff782d"


def build():
    p = start("WarlordFlak")
    with p.group("Housing"):
        receiver(p, 7, [(-12.6, 2.2, -2.6, 1.0), (-9.4, 3.2, -3.6, 2.6), (-2.6, 3.4, -3.4, 3.2), (2.4, 3.1, -2.2, 2.0)], 0.5)
    wear(p, 7)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            pipe(p, "Hardware", 1.0, 11.2, [(0, 1.35), (1, 1.35)], x, 0, sides=32)
            for i in range(4):
                y = 3.2 + i * 1.35
                pipe(p, "Primary", y, y + 1.05, [(0, 1.45), (0.2, 1.62), (0.8, 1.62), (1, 1.45)], x, 0, sides=32)
            pipe(p, "Glow", 3.0, 8.4, [(0, 1.43), (1, 1.43)], x, 0, sides=32)
    with p.group("Slotted brakes"):
        for x in (-1.75, 1.75):
            pipe(p, "Hardware", 10.6, 14.95, [(0, 1.5), (0.08, 1.7), (0.95, 1.7), (1, 1.55), (1, 1.12), (0.2, 1.1), (0.2, 0.03)], x, 0, sides=32)
            for y in (11.6, 13.1):
                pipe(p, "Accent", y - 0.32, y + 0.32, [(0, 1.65), (0.2, 1.84), (0.8, 1.84), (1, 1.65), (0, 1.65)], x, 0, sides=32)
                for s in (1, -1):
                    if s * x > 0:
                        p.slab("Hardware", flank(s, abs(x) + 1.55, y + 0.75, 0), box(-0.32, -0.85, 0.32, 0.85, 0.2), 0.22, 0.04)
    with p.group("Black hood"):
        for s in (1, -1):
            p.slab("Secondary", frame((s * 1.9 - 1.0, 0, 0), (0, 1, 0), (0, 0, 1)), [(-6.6, 2.4), (3.2, 1.4), (7.4, 1.75), (3.0, 3.3), (-2.0, 4.9), (-7.6, 5.3), (-9.6, 5.3), (-8.8, 3.6)], 2.0, 0.35)
        p.slab("Glow", frame((-0.8, 0, 0), (0, 1, 0), (0, 0, 1)), [(-6.0, 2.6), (2.6, 1.6), (2.2, 2.7), (-2.2, 4.2), (-6.8, 4.8)], 1.6, 0.05)
    with p.group("Belt"):
        path = [(-6.6, -4.5), (-8.3, -4.95), (-10.0, -4.9), (-11.6, -4.2), (-12.8, -2.9), (-13.4, -1.3), (-13.3, 0.4), (-12.5, 2.0), (-11.2, 3.2)]
        for y, z in path:
            cartridge(p, (-3.1, y, z), (3.3, y, z), 0.78, 7)
        for x in (-2.2, 0.1):
            p.bent("Hardware", [(x, y, z) for y, z in path], [0.5] * len(path), 0.9, (1, 0, 0), 0.08)
    with p.group("Bearings"):
        bearings(p, -3.0, 0, 3.3)
    return p
