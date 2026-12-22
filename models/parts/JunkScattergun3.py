"""Four short pipes of different lengths in a square, wired together, with a crooked lever that fires them all."""

from kit.scatter import ring
from kit.shotgun import bearings, bore, clamp, receiver, saddle, start, wear

GRADE = "Junk"
MUZZLE = (0, 11.9, 0.4)
COLORS = ("#a07b32", "#8a3a2a", "#6b7a80", "#17191c", "#6d6a66")


def build():
    p = start("JunkScattergun3")
    with p.group("Receiver"):
        receiver(p, 1, [(-11.0, 2.0, -1.8, 2.4), (-9.6, 2.7, -2.8, 3.4), (-4.8, 2.9, -2.9, 3.6), (-3.0, 2.7, -2.5, 3.2)], 0.3)
    wear(p, 1, 60)
    with p.group("Four pipes"):
        for x, z, y, c in ((-1.3, 1.7, 11.9, "Detail"), (1.3, 1.7, 10.4, "Hardware"), (-1.3, -0.9, 10.9, "Hardware"), (1.3, -0.9, 11.6, "Detail")):
            bore(p, c, -3.4, y, 1.2, x, z)
            ring(p, "Accent", y - 0.9, y - 0.3, 1.38, 1.0, x, z, less=0.1)
    with p.group("Wire"):
        for y in (0.2, 0.8, 1.4, 4.4, 5.0):
            clamp(p, y, 2.62, -2.2, 3.0, "Hardware", 0.35, 0.6)
        clamp(p, 2.4, 2.75, -2.35, 3.15, "Primary", 1.5, 0.5)
    with p.group("Lever"):
        p.horn("Hardware", [(0, -7.6, 3.2), (0, -7.2, 4.4), (0, -8.6, 4.8), (0, -10.6, 4.6)], [0.5, 0.45, 0.4, 0.5], 8)
        p.turned("Accent", (-0.9, -7.5, 3.5), (0.9, -7.5, 3.5), [(0, 0.5), (0.1, 0.62), (0.9, 0.62), (1, 0.5)], 12)
    with p.group("Bearings"):
        bearings(p, -3.8, 0.3, 2.5)
    with p.group("Shells"):
        saddle(p, 2.65, -10.0, 3, 0.2, 1.5, 1)
    return p
