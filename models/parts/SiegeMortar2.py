"""Belfry. Four thin steel towers around the pipe hold two rows of shells, which drop in one after the other."""

from kit.siege import FLOOR, barrel, box, frame, hoop, leaning, shell, spot, start, strut, turntable, wear

GRADE = "Siege"
STYLE = "Quick fuse"
COLORS = ("#56636f", "#9a3328", "#b0a48a", "#17191c", "#4b5056")
GLOW = "#ffa436"


def build():
    p = start("SiegeMortar2")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.6, 12)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 15.6, 2.8, 2.15, sides=32)
        hoop(p, "Primary", -14.8, -10.2, 3.7, 2.6, sides=10, edge=0.35)
        hoop(p, "Primary", -9.6, -6.6, 3.5, 2.6, sides=10, edge=0.35)
        hoop(p, "Secondary", -2.8, 0.06, 3.8, 2.3, sides=10, edge=0.45)
        hoop(p, "Glow", -3.5, -3.1, 3.2, 2.6, sides=32, edge=0.06)
    with p.group("Magazines"), p.placed(leaning(STYLE)):
        for s in (1, -1):
            for z in (-1.6, 0.9, 3.4):
                shell(p, (s * 5.1, -14.4, z), (s * 5.1, -6.6, z), 1.15, 6)
            for y in (-12.6, -8.8):
                p.slab("Secondary", frame((s * 5.1, y, 0), (1, 0, 0), (0, 0, 1)), box(-1.5, -3.0, 1.5, 4.9, 0.5), -0.9, 0.12)
    with p.group("Feet"):
        for s in (1, -1):
            strut(p, "Hardware", (s * 5.2, 6.0, FLOOR), spot(STYLE, 9.0, -2.6, s * 3.0), 0.95)
            p.turned("Accent", (s * 5.2, 6.0, FLOOR - 0.2), (s * 5.2, 6.0, FLOOR + 1.0), [(0, 1.7), (0.5, 1.6), (1, 1.1)], 8)
        p.slab("Hardware", frame((-3.4, 0, 0), (0, 1, 0), (0, 0, 1)), [(-6.8, FLOOR - 0.1), (1.6, FLOOR - 0.1), (0.2, -6.2), (-2.2, -5.0), (-6.0, -6.0)], 6.8, 0.3)
    wear(p, 6)
    return p
