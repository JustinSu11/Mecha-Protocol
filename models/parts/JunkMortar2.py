"""Boiler Shot. An old boiler with a bell mouth that rides on three big car springs."""

import math

from kit.siege import FLOOR, barrel, coil, flare, hoop, leaning, ring, spot, start, stave, turntable, wear

GRADE = "Junk"
STYLE = "Mortar"
COLORS = ("#3f6b78", "#b0452c", "#c2913d", "#17191c", "#6d6a66")


def build():
    p = start("JunkMortar2")
    with p.group("Round foot"):
        turntable(p, "Secondary", 7.4, 8)
    with p.group("Springs"):
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            coil(p, (c * 4.7, s * 4.7 - 0.6, FLOOR - 0.1), (c * 4.3, s * 4.3 - 1.0, -4.2), 1.25, 0.34, 4)
        p.turned("Hardware", (0, -1.0, -4.5), (0, -1.0, -3.4), [(0, 6.0), (0.25, 6.5), (0.75, 6.5), (1, 5.6)], 36)
    with p.group("Boiler"), p.placed(leaning(STYLE)):
        ring(p, "Primary", -13.0, -4.4, [(0, 3.2), (0.1, 4.3), (0.2, 4.7), (0.8, 4.7), (0.92, 4.2), (1, 3.4)], sides=36)
        for y in (-11.4, -5.8):
            hoop(p, "Hardware", y - 0.35, y + 0.35, 4.95, 4.3, edge=0.12)
        stave(p, "Secondary", 215, 275, [(-10.6, 4.95), (-6.6, 4.95)], 0.5)
        barrel(p, "Primary", 5.2, 3.2, 2.6, deep=1.8, y1=-2.4)
    with p.group("Bell mouth"), p.placed(leaning(STYLE)):
        flare(p, "Accent", -2.6, 0.06, 3.3, 4.7, 2.55, 3.9)
    with p.group("Pressure pipe"):
        a, b = spot(STYLE, 11.0, 0.6, 4.4), spot(STYLE, 5.6, 0.6, 3.0)
        p.horn("Hardware", [a, (6.4, a.y + 0.6, a.z + 1.0), (6.4, b.y, b.z - 1.0), b], [0.55, 0.55, 0.55, 0.55], 12)
        p.turned("Accent", (6.2, -0.2, 0.4), (7.3, -0.2, 0.4), [(0, 1.0), (0.7, 1.0), (1, 0.8)], 20)
    wear(p, 1)
    return p
