"""The Gavel. A square white barrel, cut into blocks that float around a core of light. It rests on four gold corners."""

from kit.blend import FLAT
from kit.siege import barrel, box, hoop, leaning, shell, shine, spot, start, stave

GRADE = "God"
STYLE = "Siege mortar"
COLORS = ("#e4e8ea", "#4a7fb0", "#c19a45", "#22252c", "#8d8a80")
GLOW = "#50beff"


def build():
    p = start("GodMortar3")
    with p.group("Slab"):
        for z0, z1, w in ((-10, -9.1, 5.6), (-8.7, -7.5, 6.4)):
            p.loft("Hardware" if w < 6 else "Primary", FLAT, [[(x, y, z) for x, y in box(-w, -w, w, w, 1.2)] for z in (z0, z1)])
        p.loft("Glow", FLAT, [[(x, y, z) for x, y in box(-5.2, -5.2, 5.2, 5.2, 1.0)] for z in (-9.2, -8.6)])
    with p.group("Core"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 12.4, 4.4, 4.05, deep=6, sides=40)
        shine(p, -11.8, -1.4, 4.6, sides=8)
    with p.group("Floating blocks"), p.placed(leaning(STYLE)):
        for y0, y1, r in ((-12.6, -9.4, 5.1), (-8.8, -5.2, 5.35)):
            for i in range(4):
                stave(p, "Primary", 45 + 90 * i - 38, 45 + 90 * i + 38, [(y0, r), (y0 + 0.4, r + 0.4), (y1 - 0.4, r + 0.4), (y1, r)], 1.0, 2)
        for i in range(4):
            stave(p, "Accent", 90 * i - 5.5, 90 * i + 5.5, [(-12.0, 5.3), (-5.6, 5.6)], 0.7, 1)
    with p.group("Head"), p.placed(leaning(STYLE)):
        hoop(p, "Primary", -4.4, 0.06, 6.3, 4.44, sides=8, edge=0.6)
        hoop(p, "Accent", -2.6, -1.8, 6.5, 5.6, sides=8, edge=0.12)
        hoop(p, "Accent", -0.4, 0.12, 5.0, 4.02, sides=40, edge=0.15)
    with p.group("Gold corners"):
        for sx in (1, -1):
            for sy in (1, -1):
                hold = spot(STYLE, 7.0 if sy > 0 else 9.4, -sy * 3.4, sx * 3.9)
                p.horn("Accent", [(sx * 5.4, sy * 5.4, -7.8), (sx * 5.8, sy * 5.8, -4.6), hold], [1.2, 1.1, 0.7], 6, 0.8)
    with p.group("Next shell"):
        shell(p, (-5.4, 7.6, -5.2), (5.8, 7.6, -5.2), 1.7, 11)
    return p
