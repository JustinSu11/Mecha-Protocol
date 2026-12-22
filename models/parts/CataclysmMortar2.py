"""Second Tremor. A pile driver that shoots: a heavy ram block slides on two rails behind the pipe."""

from kit.scatter import case
from kit.siege import FLOOR, barrel, box, cheeks, coil, frame, hoop, leaning, shell, start, turntable, wear

GRADE = "Cataclysm"
STYLE = "Quick fuse"
COLORS = ("#3a3236", "#8c3a24", "#c79a4a", "#17191c", "#4b5056")
GLOW = "#c8963c"


def build():
    p = start("CataclysmMortar2")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.7, 8)
        p.turned("Glow", (0, 0, FLOOR - 0.1), (0, 0, FLOOR + 0.2), [(0, 5.4), (1, 5.4)], 36)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 15.8, 3.1, 2.15, sides=8, steps=((-15.8, 3.7), (-11.4, 3.2)))
        hoop(p, "Glow", -11.7, -11.2, 3.6, 2.8, sides=8, edge=0.08)
        hoop(p, "Secondary", -3.0, 0.06, 4.1, 2.17, sides=8, edge=0.55)
    with p.group("Rails and ram"), p.placed(leaning(STYLE)):
        for s in (1, -1):
            p.slab("Hardware", frame((s * 3.6 - 0.45, 0, 0), (0, 1, 0), (0, 0, 1)), box(-15.4, 4.2, -2.4, 5.4, 0.3), 0.9, 0.1)
        case(p, "Primary", [(-9.6, 4.6, 3.5, 7.0), (-9.0, 4.9, 3.3, 7.6), (-6.4, 4.9, 3.3, 7.6), (-5.8, 4.6, 3.5, 7.0)], corner=0.25)
        case(p, "Glow", [(-8.0, 4.98, 3.2, 7.68), (-7.5, 4.98, 3.2, 7.68)], corner=0.25)
        for y in (-14.4, -3.2):
            case(p, "Secondary", [(y - 0.6, 4.4, 2.6, 5.8), (y + 0.6, 4.4, 2.6, 5.8)], corner=0.25)
        coil(p, (0, -13.6, 5.2), (0, -9.7, 5.2), 1.1, 0.3, 4)
    with p.group("Cheeks"):
        cheeks(p, STYLE, "Primary", 4.9, [(-6.6, FLOOR - 0.1), (6.6, FLOOR - 0.1), (6.0, -7.0), (3.4, -5.4), (1.6, -0.6), (-1.6, -0.6), (-3.0, -4.0), (-6.4, -6.0)], 1.7, 11.4, 2.2)
    with p.group("Shells"):
        for x in (-2.6, 0, 2.6):
            shell(p, (x, 7.4, FLOOR - 0.1), (x, 7.4, FLOOR + 5.4), 1.15, 9)
    wear(p, 9)
    return p
