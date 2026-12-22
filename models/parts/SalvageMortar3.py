"""Muffler Rack. Three exhaust pipes under pierced heat covers lean in a rack, with a crate of shells behind them."""

import math

from mathutils import Matrix

from kit.scatter import case
from kit.siege import FLOOR, barrel, box, frame, leaning, plate, ring, shell, start, stave, turntable, wear

GRADE = "Salvage"
STYLE = "Carpet"
COLORS = ("#6f7d4a", "#a8502c", "#8d9092", "#17191c", "#6d6a66")


def build():
    p = start("SalvageMortar3")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.5, 8)
    with p.group("Exhaust pipes"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            barrel(p, "Hardware", 15.0, 1.6, 1.42, x=x, sides=28, deep=5.5)
            ring(p, "Secondary", -13.6, -8.4, [(0, 1.6), (0.12, 2.05), (0.88, 2.05), (1, 1.6)], x, 0, sides=28)
            stave_at = Matrix.Translation((x, 0, 0))
            with p.placed(stave_at):
                stave(p, "Accent", 180, 360, [(-7.6, 2.1), (-1.2, 2.1)], 0.3, 10)
                for y in (-6.6, -4.9, -3.2):
                    for a in (225, 270, 315):
                        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                        p.turned("Hardware", (c * 2.0, y, s * 2.0), (c * 2.16, y, s * 2.16), [(0, 0.42), (1, 0.42)], 12)
    with p.group("Rack"):
        for s in (1, -1):
            plate(p, "Primary", s * 5.9, [(-7.0, FLOOR - 0.1), (6.4, FLOOR - 0.1), (6.0, -6.6), (4.6, 3.0), (3.0, 4.0), (-0.8, 3.4), (-1.6, -1.0), (-6.6, -4.2)], 1.0)
        with p.placed(leaning(STYLE)):
            for y in (-7.9, -1.0):
                case(p, "Hardware", [(y - 0.45, 6.2, 1.2, 2.6), (y + 0.45, 6.2, 1.2, 2.6)], corner=0.2)
    with p.group("Crate"):
        p.slab("Secondary", frame((0, -5.2, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), box(-5.4, -2.6, 5.4, 1.4, 0.4), 3.4, 0.2)
        for x in (-3.6, -1.2, 1.2, 3.6):
            shell(p, (x, -5.8, FLOOR + 0.6), (x, -5.8, FLOOR + 7.0), 1.05, 2)
    wear(p, 2)
    return p
