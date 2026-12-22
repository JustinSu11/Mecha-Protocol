"""One long lower rail curves up past the muzzle, under four overlapping hoods."""

from kit.railgun import DOWN, UP, Railgun, block, rail
from kit.shell import plating, shell

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
COLORS = ("#5c3a24", "#b8ad92", "#8c6a2c", "#17191c", "#4b5056")
GLOW = "#ff782d"


def build():
    p = Railgun("WarlordRailgun3", 7, low=[(-20, -1.4), (-6, -3.0), (8, -3.0), (18, -2.4), (23.8, -1.4)], low_widths=[(0.7, 0.8), (2.6, 2.0), (2.7, 2.1), (2.0, 1.6), (0.5, 0.6)])
    p.frame(-19, "round")
    with p.group("Long lower rail"):
        plating(p, 7, p.low, p.low_widths, DOWN, 0.6, (1, 0, 0))
    with p.group("Four hoods"):
        for i, (y0, y1) in enumerate(((-17.5, -6.0), (-8.0, 3.0), (1.0, 11.0), (9.4, 18.6))):
            shell(p, "Primary" if i % 2 else "Secondary", [(0, y0, 2.0), (0, (y0 + y1) / 2, 2.5), (0, y1, 2.6)], [(1.8 + 0.1 * i, 1.3), (3.0 - i * 0.15, 2.2 - i * 0.1), (3.5 - i * 0.3, 2.6 - i * 0.2)], UP, side=(1, 0, 0))
    with p.group("Light under the hoods"):
        for y in (-6.2, 2.8, 10.8):
            block(p, "Glow", [(y, 2.2, 1.6, 4.1), (y + 0.5, 2.2, 1.6, 4.1)], 0.6)
    with p.group("Upper conductor"):
        for s in (1, -1):
            rail(p, s, 19.4, "Glow")
        block(p, "Hardware", [(17.8, 1.5, 1.2, 3.4), (20.6, 1.2, 1.2, 2.8)], 0.4)
    with p.group("Curved guards"):
        for s in (1, -1):
            shell(p, "Accent", [(s * 2.4, 2, -2.8), (s * 3.6, 12, -2.6), (s * 2.0, 23.6, 0.9)], [(0.5, 0.8), (0.6, 1.0), (0.12, 0.2)], (0, 0, -1), side=(1, 0, 0))
            p.turned("Hardware", (s * 1.2, 7.0, -2.6), (s * 3.2, 7.0, -2.8), [(0, 0.5), (1, 0.5)], 8)
    p.pistons()
    p.worn()
    return p
