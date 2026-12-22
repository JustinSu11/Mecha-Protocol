"""Grapeshot: four heavy barrels in a square, held by two thick steel plates."""

from kit.scatter import pipe, ring
from kit.shotgun import bar, bearings, bore, clamp, receiver, saddle, start, wear

GRADE = "Siege"
MUZZLE = (0, 11.9, 0.6)
COLORS = ("#56636f", "#9a3328", "#6a5646", "#17191c", "#4b5056")
GLOW = "#ffb445"


def build():
    p = start("SiegeScattergun")
    m, o = 0.6, 1.5
    with p.group("Receiver"):
        receiver(p, 6, [(-11.8, 2.2, -1.8, 2.8), (-9.8, 3.0, -3.0, 4.0), (-3.6, 3.2, -3.0, 4.2), (-1.8, 3.0, -2.6, 3.8)], 0.35)
    wear(p, 6)
    with p.group("Four barrels"):
        for x in (-o, o):
            for z in (m - o, m + o):
                bore(p, "Hardware", -2.4, 11.95, 1.32, x, z)
                ring(p, "Accent", 9.6, 10.4, 1.5, 1.0, x, z, less=0.1)
    with p.group("Plates"):
        for y, t in ((-1.2, 1.2), (4.8, 1.4)):
            clamp(p, y, 3.4, m - 3.3, m + 3.3, "Primary", t, 0.35)
            for x in (-2.75, 2.75):
                for z in (m - 2.4, m + 2.4):
                    pipe(p, "Accent", y + t - 0.1, y + t + 0.35, [(0, 0.4), (0.6, 0.4), (1, 0.28)], x, z, sides=6)
        bar(p, "Primary", 3.1, -0.6, 5.4, m, 1.2, 0.5, 0.1)
        bar(p, "Glow", 3.4, 0.6, 4.2, m, 0.35, 0.15, 0.02)
    with p.group("Bearings"):
        bearings(p, -3.4, 0.4, 2.9)
    with p.group("Shells"):
        saddle(p, 2.95, -10.0, 4, 0.2, 1.4, 6)
    return p
