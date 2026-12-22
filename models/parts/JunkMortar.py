"""Stovepipe: a trench mortar from scrap. A patched pipe stands on a round foot, two legs hold it up in front, and its shells stand beside it."""

from kit.bazooka import hoop, tube
from kit.scatter import pipe
from kit.shell import chips
from kit.siege import FLOOR, leaning, liner, shell, spot, start, strut, turntable

GRADE = "Junk"
STYLE = "Mortar"
COLORS = ("#a4532a", "#5f7d8c", "#c9a13b", "#1c1d1f", "#9a9a97")


def build():
    p = start("JunkMortar")
    with p.group("Turntable"):
        turntable(p, bolts=8)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        tube(p, "Primary", -15.8, 0, 3.35, z=0, steps=((-15.8, 3.35), (-10.6, 3.6), (-9.6, 3.35)), hole=2.65, deep=8, sides=32)
        liner(p, -7.8, 2.65)
        hoop(p, "Secondary", -8.6, -5.2, 3.6, 2.9, 0, sides=32)
        hoop(p, "Hardware", -1.6, -0.05, 3.95, 2.62, 0, sides=32, edge=0.3)
    with p.group("Round foot"), p.placed(leaning(STYLE)):
        pipe(p, "Secondary", -16.7, -15.3, [(0, 4.4), (0.3, 5.2), (0.7, 5.2), (1, 3.9)], z=0, sides=32)
        pipe(p, "Hardware", -15.4, -13.8, [(0, 4.3), (0.5, 4.1), (1, 3.4)], z=0, sides=8)
    with p.group("Two legs"):
        with p.placed(leaning(STYLE)):
            hoop(p, "Hardware", -4.6, -2.9, 4.0, 3.0, 0, sides=32)
        for s in (1, -1):
            top = spot(STYLE, 3.75, -3.7, s * 1.9)
            strut(p, "Hardware", top, (s * 5.9, 7.2, FLOOR + 0.3), 0.75)
            p.turned("Accent", (s * 5.9, 7.2, FLOOR - 0.3), (s * 5.9, 7.2, FLOOR + 1.0), [(0, 1.5), (0.5, 1.4), (1, 0.9)], 8)
        strut(p, "Accent", (-4.35, 6.98, -3.1), (4.35, 6.98, -3.1), 0.45)
        p.turned("Hardware", (-1.0, 6.98, -3.1), (1.0, 6.98, -3.1), [(0, 0.9), (0.2, 1.1), (0.8, 1.1), (1, 0.9)], 6)
    with p.group("Shells"):
        for s in (1, -1):
            for y in (2.3, -0.9):
                shell(p, (s * 6.0, y, FLOOR - 0.1), (s * 6.0, y, FLOOR + 7.6), 1.45, 1)
            p.bent("Hardware", [(s * 7.55, -2.7, FLOOR + 3.4), (s * 7.55, 4.1, FLOOR + 3.4)], [0.8, 0.8], 0.35, (0, 0, 1))
            for y in (-2.65, 4.05):
                p.turned("Hardware", (s * 7.0, y, FLOOR - 0.2), (s * 7.4, y, FLOOR + 3.9), [(0, 0.45), (1, 0.4)], 8)
    with p.group("Chips"):
        chips(p, 60, 3, size=0.8)
        chips(p, 20, 4, "Secondary", 0.8)
    return p
