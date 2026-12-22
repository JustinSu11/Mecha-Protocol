"""Decree: near black iron with red light in its seams, a raised tail and a red blade along each side."""

from kit.shell import shell
from kit.railgun import UP, Railgun

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f2b38", "#5a4d6e", "#a8322a", "#17191c", "#55524d")
GLOW = "#e0202e"


def build():
    p = Railgun("WarlordRailgun", 7)
    p.frame()
    p.pistons()
    p.shells()
    p.second_plate()
    with p.group("Side blades"):
        for s in (1, -1):
            shell(p, "Accent", [(s * 1.9, -17.5, 3.4), (s * 3.3, -5, 2.5), (s * 2.9, 9, 1.9)], [(0.25, 0.8), (0.45, 1.6), (0.2, 0.5)], UP, side=(1, 0, 0))
    p.rails()
    p.cuffs()
    p.worn()
    return p
