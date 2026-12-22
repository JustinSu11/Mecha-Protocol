"""Howitzer: a siege mortar. A huge short barrel tilts between two steel cheeks, two recoil cylinders lie on its back, and the next shell waits in front."""

from kit.bazooka import hoop, tube
from kit.scatter import pipe
from kit.shell import chips
from kit.siege import FLOOR, box, frame, leaning, liner, plate, shell, spot, start, turntable

GRADE = "Military"
STYLE = "Siege mortar"
COLORS = ("#5d6640", "#b9b49f", "#c08a2c", "#1c1e20", "#8b8f90")
GLOW = "#ffd25a"


def build():
    p = start("MilitaryMortar")
    with p.group("Turntable"):
        turntable(p)
    with p.group("Barrel"), p.placed(leaning(STYLE)):
        tube(p, "Primary", -13.4, 0, 5.1, z=0, steps=((-13.4, 4.6), (-12.8, 5.1), (-4.6, 4.75)), hole=4.05, deep=6.2, sides=44)
        liner(p, -6.0, 4.05)
        hoop(p, "Hardware", -9.8, -5.0, 5.45, 4.5, 0, sides=44)
        hoop(p, "Primary", -2.3, 0, 5.6, 4.02, 0, sides=44, edge=0.45)
        hoop(p, "Secondary", -3.4, -2.8, 5.0, 4.5, 0, sides=44, edge=0.12)
        pipe(p, "Hardware", -14.4, -13.0, [(0, 2.6), (0.4, 3.6), (1, 4.2)], z=0, sides=8)
    with p.group("Cheeks"):
        for s in (1, -1):
            x = s * 5.75
            plate(p, "Primary", x, [(-6.6, FLOOR - 0.1), (6.6, FLOOR - 0.1), (6.2, -6.2), (3.0, 0.4), (1.9, 1.9), (-0.6, 1.9), (-1.7, 0.6), (-5.9, -6.0)], 1.25)
            plate(p, "Hardware", s * 6.9, [(-4.0, -7.6), (3.9, -7.6), (3.6, -6.4), (1.5, -2.6), (-0.4, -2.6), (-3.6, -6.4)], 0.35, 0.1)
            plate(p, "Glow", s * 6.95, [(-1.6, -6.8), (1.6, -6.8), (1.6, -6.4), (-1.6, -6.4)], 0.5, 0.05)
            at = spot(STYLE, 7.4)
            p.turned("Hardware", (s * 5.0, at.y, at.z), (s * 7.6, at.y, at.z), [(0, 2.5), (0.7, 2.5), (0.95, 2.4), (1, 2.1)], 28)
            p.turned("Accent", (s * 7.4, at.y, at.z), (s * 7.95, at.y, at.z), [(0, 1.3), (0.6, 1.3), (1, 1.05)], 6)
    with p.group("Recoil cylinders"), p.placed(leaning(STYLE)):
        for x in (-2.1, 2.1):
            pipe(p, "Hardware", -12.4, -4.4, [(0, 0.9), (0.05, 1.2), (0.95, 1.2), (1, 0.95)], x, 5.9, sides=20)
            pipe(p, "Detail", -4.6, -1.4, [(0, 0.6), (1, 0.6)], x, 5.9, sides=16)
            pipe(p, "Hardware", -2.0, -0.8, [(0, 1.0), (0.8, 1.0), (1, 0.8)], x, 5.9, sides=6)
        for y in (-11.4, -6.8):
            p.slab("Primary", frame((0, y, 0), (1, 0, 0), (0, 0, 1)), [(-3.8, 4.0), (3.8, 4.0), (3.9, 6.6), (3.2, 7.4), (-3.2, 7.4), (-3.9, 6.6)], -1.3, 0.0)
    with p.group("Next shell"):
        shell(p, (-5.9, 7.6, -6.0), (6.2, 7.6, -6.0), 1.9, 5)
        for x in (-1.6, 2.6):
            p.slab("Hardware", frame((x, 7.6, 0), (0, 1, 0), (0, 0, 1)), [(-2.0, FLOOR - 0.6), (2.0, FLOOR - 0.6), (2.3, -6.0), (1.7, -6.0), (0.9, -7.3), (-0.9, -7.3), (-1.7, -6.0), (-2.3, -6.0)], 0.8, 0.1)
        p.slab("Hardware", frame((0, 6.3, FLOOR - 0.75), (1, 0, 0), (0, 1, 0)), box(-4.2, -2.0, 4.2, 3.2, 0.8), 0.6, 0.1)
    with p.group("Chips"):
        chips(p, 26, 3, size=0.8)
    return p
