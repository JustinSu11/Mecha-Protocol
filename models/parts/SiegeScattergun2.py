"""Two barrels side by side end in one thick block with teeth, made to push against a wall before it fires."""

from kit.kit import frame
from kit.scatter import pipe, ring
from kit.shotgun import bearings, bore, clamp, receiver, saddle, start, wear

GRADE = "Siege"
MUZZLE = (0, 11.9, 1.1)
COLORS = ("#6d5f45", "#8c3a2c", "#9aa0a0", "#17191c", "#4b5056")
GLOW = "#ffd86b"


def build():
    p = start("SiegeScattergun2")
    z = 1.1
    with p.group("Receiver"):
        receiver(p, 6, [(-11.8, 2.2, -1.4, 2.0), (-10.0, 3.0, -2.4, 3.0), (-4.0, 3.2, -2.6, 3.4), (-2.0, 3.0, -2.0, 3.2)], 0.25)
    wear(p, 6)
    with p.group("Barrels"):
        for x in (-1.6, 1.6):
            bore(p, "Hardware", -2.4, 11.4, 1.35, x, z)
    with p.group("Tooth block"):
        for x in (-1.6, 1.6):
            ring(p, "Primary", 8.6, 11.0, 1.95, 1.25, x, z, 8, 0.2)
        for s in (1, -1):
            for x in (-2.6, -0.9, 0.9, 2.6):
                p.slab("Accent", frame((x - 0.45, 0, z + s * 1.75 - 0.0), (0, 1, 0), (0, 0, s)), [(9.0, -0.5), (10.8, -0.5), (12.0, -0.2), (10.8, 0.35), (9.0, 0.35)], 0.9, 0.1)
    with p.group("Pistons"):
        for x in (-2.0, 2.0):
            pipe(p, "Hardware", -1.8, 4.0, [(0, 0.8), (0.95, 0.8), (1, 0.6)], x, z - 2.5)
            pipe(p, "Detail", 3.6, 8.4, [(0, 0.45), (1, 0.45)], x, z - 2.5)
            pipe(p, "Hardware", 8.0, 9.2, [(0, 0.75), (0.8, 0.75), (1, 0.6)], x, z - 2.4, sides=6)
        clamp(p, 0.8, 3.1, z - 3.3, z + 1.6, "Primary", 1.6, 0.3)
        clamp(p, 5.4, 3.0, z - 3.1, z + 1.5, "Primary", 1.0, 0.3)
    with p.group("Bearings"):
        bearings(p, -3.4, 0.6, 2.9)
    with p.group("Shells"):
        saddle(p, 2.95, -10.0, 4, -0.2, 1.4, 6)
    return p
