"""Long Arm. A thick barrel with a ribbed jacket on an open steel frame. Two big pistons in front lift it."""

from kit.siege import FLOOR, barrel, frame, hoop, hub, leaning, piston, shell, spot, start, strut, turntable, wear

GRADE = "Military"
STYLE = "Siege mortar"
COLORS = ("#4e5b62", "#7a7050", "#b8793a", "#17191c", "#4b5056")
GLOW = "#ffd25a"


def build():
    p = start("MilitaryMortar3")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.4, 12)
    with p.group("Barrel"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 14.0, 4.6, 4.05, deep=6, sides=40)
        for i in range(6):
            hoop(p, "Secondary", -10.6 + i * 1.15, -9.8 + i * 1.15, 5.4, 4.4, sides=40, edge=0.2)
        hoop(p, "Hardware", -13.8, -11.2, 5.5, 4.2, sides=8, edge=0.4)
        hoop(p, "Accent", -2.6, 0.06, 5.4, 4.07, sides=40, edge=0.4)
        hoop(p, "Glow", -3.4, -3.0, 4.9, 4.4, sides=40, edge=0.06)
    with p.group("Pistons"):
        for s in (1, -1):
            piston(p, (s * 5.4, 7.6, FLOOR + 1.0), spot(STYLE, 4.2, -3.4, s * 4.4), 1.25, 0.55)
            p.slab("Hardware", frame((s * 5.4 - 1.5, 0, 0), (0, 1, 0), (0, 0, 1)), [(5.4, FLOOR - 0.2), (9.0, FLOOR - 0.2), (8.4, FLOOR + 1.9), (6.6, FLOOR + 1.9)], 3.0, 0.15)
    with p.group("Steel frame"):
        for s in (1, -1):
            hold = spot(STYLE, 12.4, 0, s * 6.0)
            strut(p, "Primary", (s * 6.0, -7.0, FLOOR), hold, 0.9)
            strut(p, "Primary", (s * 6.0, 4.0, FLOOR), hold, 0.9)
        hub(p, STYLE, 12.4, 4.2, 7.9, 1.9)
    with p.group("Shells on the back"), p.placed(leaning(STYLE)):
        for x in (-2.6, 2.6):
            shell(p, (x, -11.4, 6.6), (x, -2.6, 6.6), 1.5, 5)
        for y in (-9.0, -6.0):
            p.slab("Hardware", frame((0, y, 0), (1, 0, 0), (0, 0, 1)), [(-4.4, 4.4), (4.4, 4.4), (4.6, 6.4), (-4.6, 6.4)], -0.9, 0.1)
    wear(p, 5)
    return p
