"""Magma Pipe. Cracked rock plates stand open around a pipe full of fire, on a low round crater."""

from kit.siege import barrel, hoop, hub, leaning, plate, shine, start, staves, wear

GRADE = "Colossus"
STYLE = "Mortar"
COLORS = ("#6a5c3a", "#33404d", "#d0a03c", "#17191c", "#4b5056")
GLOW = "#ff5a1e"


def build():
    p = start("ColossusMortar2")
    with p.group("Crater"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -8.6), [(0, 7.0), (0.2, 7.5), (1, 7.5)], 32)
        p.turned("Primary", (0, 0, -9.2), (0, 0, -4.6), [(0, 7.8), (0.25, 7.8), (0.8, 6.4), (1, 5.6), (1, 4.6), (0.5, 4.6)], 9)
        p.turned("Glow", (0, 0, -7.0), (0, 0, -5.4), [(0, 4.9), (1, 4.9)], 28)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 13.6, 3.0, 2.6, deep=6)
        shine(p, -11.6, -2.0, 3.25, sides=36)
        hoop(p, "Hardware", -2.2, 0.06, 3.7, 2.62, sides=32, edge=0.3)
    with p.group("Cracked plates"), p.placed(leaning(STYLE)):
        staves(p, "Primary", 5, 58, [(-12.6, 4.3), (-9.0, 4.7), (-7.0, 4.6)], 1.5, 90)
        staves(p, "Primary", 5, 50, [(-6.4, 4.5), (-4.0, 4.7), (-1.4, 5.3), (-0.5, 5.5)], 1.6, 54)
        staves(p, "Accent", 5, 20, [(-4.6, 4.95), (-3.0, 5.2)], 0.4, 54)
    with p.group("Bearing"):
        hub(p, STYLE, 9.4, 4.0, 7.9, 2.3)
        for s in (1, -1):
            plate(p, "Secondary", s * 5.9, [(-4.4, -7.4), (4.6, -7.4), (2.4, 0.2), (1.2, 1.2), (-0.6, 1.2), (-1.8, 0.2)], 1.0)
    wear(p, 8)
    return p
