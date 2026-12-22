"""Zero Hour: four long black blades close around a bare barrel and squeeze it into a choke."""

import math

from kit.scatter import ring
from kit.shotgun import bearings, choke, receiver, saddle, start

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0.8)
COLORS = ("#25232c", "#7c1f33", "#8b8a92", "#17191c", "#4b5056")
GLOW = "#ff0a5a"


def build():
    p = start("ForbiddenScattergun")
    z = 0.8
    with p.group("Receiver"):
        receiver(p, 12, [(-11.8, 1.3, -1.0, 2.2), (-9.4, 2.0, -2.4, 3.4), (-3.8, 2.2, -2.6, 3.8), (-2.0, 2.0, -2.0, 3.4)], 0.7)
    with p.group("Barrel"):
        choke(p, "Hardware", -2.4, 11.95, 1.45, 0, z)
        for y in (0.6, 3.0, 5.4):
            ring(p, "Glow", y, y + 0.9, 1.6, 1.2, 0, z, less=0.08)
    with p.group("Blades"):
        for a in (45, 135, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = lambda r, y: (c * r, y, z + s * r)  # noqa: B023, E731
            p.horn("Primary", [at(2.0, -3.4), at(3.1, 0.6), at(2.9, 5.2), at(1.75, 9.4), at(1.15, 11.6)], [0.7, 0.95, 0.85, 0.5, 0.1], 6, 0.45, wide=(c, 0, s))
    with p.group("Bearings"):
        bearings(p, -3.4, 0.4, 2.0)
    with p.group("Shells"):
        saddle(p, 1.95, -10.2, 4, 0.0, 1.4, 12)
    return p
