"""Stormline: an open turbine sits behind the hub, and the two long rails bow outward like a tuning fork."""

import math

from mathutils import Vector

from kit.shell import shell
from kit.railgun import SCOPE, UP, Railgun, block, round_piece

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
COLORS = ("#24474a", "#4a4c50", "#a8482f", "#17191c", "#4a4542")
GLOW = "#5fe6ff"


def build():
    p = Railgun("CataclysmRailgun", 9, [(-7, 1.9), (3, 3.2), (12, 3.1), (22.8, 1.8)], [(1.6, 1.3), (2.5, 1.8), (2.3, 1.6), (1.5, 1.4), (1.0, 0.9)], [(-7, -1.9), (3, -3.2), (12, -3.1), (22.8, -1.8)], [(1.6, 1.3), (2.5, 1.8), (2.3, 1.6), (1.5, 1.4), (1.0, 0.9)])
    p.frame(-23)
    p.shells()
    p.rails()
    with p.group("Turbine"):
        for y in (-21.5, -15.2):
            hoop = [(math.cos(math.tau * i / 40) * 4.35, y, math.sin(math.tau * i / 40) * 4.35) for i in range(40)]
            p.loop("Primary", hoop, 0.62, 8)
        round_piece(p, "Glow", -20.6, -16.0, [(0, 1.7), (1, 1.7)])
        for i in range(9):
            a = math.tau * i / 9
            for y in (-21.5, -15.2):
                tip = Vector((math.cos(a), 0, math.sin(a)))
                turned = Vector((-math.sin(a), 0, math.cos(a)))
                p.bent("Accent", [tip * 1.2 + Vector((0, y, 0)), tip * 2.7 + Vector((0, y, 0)), tip * 4.2 + Vector((0, y, 0))], [1.5, 1.7, 1.5], 0.24, turned + Vector((0, 0.9, 0)))
    with p.group("Stays"):
        for a in (45, 135, 225, 315):
            x, z = math.cos(math.radians(a)) * 4.3, math.sin(math.radians(a)) * 4.3
            p.horn("Secondary", [(x, -21.8, z), (x, -15, z), (x * 0.85, -9, z * 0.8), (x * 0.5, -4.5, z * 0.65)], [0.55, 0.7, 0.75, 0.6], 6)
    with p.group("Scope"):
        round_piece(p, "Hardware", -9.5, 5.5, SCOPE, z=4.25)
        round_piece(p, p.strip, 4.85, 5.1, [(0, 0.48), (1, 0.48)], z=4.25, sides=16)
        for y in (-7.5, -1.5):
            block(p, "Hardware", [(y, 0.35, 1.2, 4.0), (y + 2, 0.35, 1.2, 4.0)])
    with p.group("Red darts"):
        for s in (1, -1):
            shell(p, "Accent", [(s * 1.6, 3, 3.3), (s * 2.4, 9, 3.1), (s * 1.5, 17, 2.7)], [(0.42, 0.5), (0.5, 1.2), (0.42, 0.5)], UP, side=(1, 0, 0))
    p.worn()
    return p
