"""Fence Hopper. A slim painted pipe with a slanted clip of shells on its side. The next one slides in by itself."""

from kit.siege import FLOOR, barrel, cheeks, frame, hoop, leaning, shell, spot, start, strut, turntable, wear

GRADE = "Street"
STYLE = "Quick fuse"
COLORS = ("#c23a5a", "#2f7fb0", "#e0b13a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetMortar")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.0, 8)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 15.4, 2.75, 2.15, steps=((-15.4, 3.4), (-9.4, 2.9), (-6.0, 2.7)), sides=32)
        hoop(p, "Accent", -8.0, -7.0, 3.2, 2.4, sides=32, edge=0.2)
        hoop(p, "Hardware", -2.2, 0.06, 3.2, 2.17, sides=32, edge=0.35)
        hoop(p, "Secondary", -15.8, -13.4, 3.9, 2.8, sides=8, edge=0.3)
    with p.group("Slanted clip"), p.placed(leaning(STYLE)):
        for i in range(4):
            x, z = 3.9 + i * 0.35, 1.6 + i * 2.05
            if i < 3:
                shell(p, (x, -13.6, z), (x, -6.6, z), 1.05, 3)
        for y in (-12.0, -8.6):
            p.slab("Hardware", frame((0, y, 0), (1, 0, 0), (0, 0, 1)), [(2.4, -0.6), (5.0, -0.6), (6.2, 6.6), (4.6, 6.8), (3.6, 1.4), (2.4, 1.4)], -0.7, 0.1)
    with p.group("Forks"):
        cheeks(p, STYLE, "Secondary", 4.1, [(-5.4, FLOOR - 0.1), (5.4, FLOOR - 0.1), (4.4, -6.4), (2.0, -0.6), (0.9, 0.4), (-0.7, 0.4), (-1.8, -0.6), (-4.6, -6.4)], 1.0, 11.0, 2.0)
    with p.group("Front leg"):
        strut(p, "Hardware", (0, 7.0, FLOOR), spot(STYLE, 7.4, -2.8), 0.7)
    wear(p, 3)
    return p
