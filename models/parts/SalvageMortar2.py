"""Organ Grinder. Three pipes in one thick yoke. A big gear on the side cranks them up."""

import math

from kit.scatter import case
from kit.siege import FLOOR, barrel, box, frame, hoop, leaning, plate, shell, spot, start, turntable, wear

GRADE = "Salvage"
STYLE = "Carpet"
COLORS = ("#4d7a78", "#b9552e", "#c2a04a", "#17191c", "#6d6a66")


def build():
    p = start("SalvageMortar2")
    with p.group("Turntable"):
        turntable(p, "Hardware", 7.4, 8)
    with p.group("Three pipes"), p.placed(leaning(STYLE)):
        for i, x in enumerate((-3.5, 0, 3.5)):
            barrel(p, "Primary", 14.6, 1.65, 1.42, x=x, sides=28, deep=5.5)
            hoop(p, "Secondary", -1.4, 0.06, 2.15, 1.44, 0, x, 28, 0.3)
            for k in range(4):
                hoop(p, "Primary", -5.4 + k * 0.9, -4.9 + k * 0.9, 2.0, 1.5, 0, x, 28, 0.12)
    with p.group("Yoke"), p.placed(leaning(STYLE)):
        case(p, "Secondary", [(-9.6, 5.6, -2.7, 2.7), (-9.0, 5.8, -3.0, 3.0), (-6.8, 5.8, -3.0, 3.0), (-6.2, 5.6, -2.7, 2.7)], corner=0.4)
        case(p, "Secondary", [(-15.2, 5.2, -2.3, 2.3), (-13.4, 5.4, -2.5, 2.5)], corner=0.4)
        for x in (-1.75, 1.75):
            p.slab("Hardware", frame((x - 0.4, 0, 0), (0, 1, 0), (0, 0, 1)), box(-13.6, 1.6, -9.2, 2.6, 0.2), 0.8, 0.1)
    with p.group("Gear"):
        at = spot(STYLE, 8.0)
        for s in (1, -1):
            points = []
            for i in range(32):
                a = math.tau * i / 32
                r = 3.3 if i % 4 in (0, 1) else 2.7
                points.append((at.y + math.cos(a) * r, at.z + math.sin(a) * r))
            p.slab("Accent", frame((s * 6.3 - 0.45, 0, 0), (0, 1, 0), (0, 0, 1)), points, 0.9, 0.12)
            plate(p, "Primary", s * 6.8, [(-4.6, FLOOR - 0.1), (4.8, FLOOR - 0.1), (at.y + 1.4, at.z + 0.8), (at.y - 1.4, at.z + 0.8)], 0.8)
            p.turned("Hardware", (s * 5.0, at.y, at.z), (s * 7.95, at.y, at.z), [(0, 1.3), (0.8, 1.3), (1, 1.0)], 20)
    with p.group("Shells"):
        for x in (-3.5, 0, 3.5):
            shell(p, (x, 6.9, FLOOR - 0.1), (x, 6.9, FLOOR + 5.0), 1.2, 2)
    wear(p, 2)
    return p
