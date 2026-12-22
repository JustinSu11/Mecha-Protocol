"""Icarus. The armor of two fat barrels has torn open and floats away from the burning tubes inside."""

from kit.antiair import bearings, collars, fin, frame, pipe, receiver, sidesaddle, slots, start

GRADE = "Forbidden"
MUZZLE = (0, 14.9, 0)
COLORS = ("#25232c", "#4a3a6a", "#8b8a92", "#17191c", "#4b5056")
GLOW = "#aa1e14"


def build():
    p = start("ForbiddenFlak")
    with p.group("Housing"):
        receiver(p, 12, [(-13.6, 1.8, -2.0, 2.0), (-10.8, 2.9, -3.0, 3.0), (-2.6, 3.1, -3.0, 3.2), (1.0, 2.9, -2.2, 2.2)], 0.5)
    with p.group("Burning barrels"):
        for x in (-1.8, 1.8):
            pipe(p, "Glow", 0.0, 10.9, [(0, 1.15), (1, 1.15)], x, 0, sides=28)
            slots(p, x, 0, 11.0, 1.4, 12, 2)
            collars(p, "Hardware", x, 0, 2.0, 10.8, 3, 1.4, 0.7)
    with p.group("Torn armor"):
        for s in (1, -1):
            for up in (1, -1):
                for y, long, out in ((3.0, 3.4, 0.0), (6.9, 3.2, 0.5)):
                    p.slab("Primary", frame((s * (2.0 + out), y - 1.0, up * (1.9 + out * 0.8)), (0, 1, 0), (s * 0.7, 0, -up * 0.7)), [(0, -1.3), (long, -0.8), (long - 0.6, 1.3), (0.4, 1.6)], (0.7 if s * up > 0 else -0.7), 0.16, both=True)
    with p.group("Broken wings"):
        fin(p, "Secondary", 2.3, [(-5.0, 2.4), (0.0, 2.6), (-3.0, 4.2), (-6.0, 6.6), (-12.4, 5.8), (-8.4, 4.6), (-12.0, 3.4), (-8.0, 2.8)], 0.7, 0.2)
    with p.group("Rounds"):
        sidesaddle(p, 2.8, (-9.6, -8.0, -6.4), -0.2, 12, 0.7, 5.6)
    with p.group("Bearings"):
        bearings(p)
    return p
