"""A long bazooka with a round magazine on its left side and a sight on its right."""

from kit.bazooka import around, hoop, saddle, sleeve, start, tube, wear
from kit.scatter import case, pipe

GRADE = "Military"
MUZZLE = (0, 13.9, 0)
COLORS = ("#7a7050", "#4e5b62", "#c7a552", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryLauncher2", 5)
    with p.group("Tube"):
        tube(p, "Hardware", -12.6, 13.9, 2.6, 0, hole=2.1, deep=8)
        sleeve(p, 5, 1.6, 10.0, 3.05, cuts=2)
        sleeve(p, 5, -12.6, -7.4, 3.05, cuts=1)
    with p.group("Mouth"):
        pipe(p, "Primary", 10.6, 13.95, [(0, 2.9), (0.1, 3.1), (0.85, 4.1), (1, 3.9), (1, 3.1), (0, 2.2)], z=0)
        hoop(p, "Accent", 10.2, 10.9, 3.3, 2.4)
        pipe(p, "Secondary", -13.95, -12.0, [(0, 3.2), (0.1, 3.4), (0.8, 3.0), (1, 2.7), (1, 2.0), (0, 2.6)], z=0)
    with p.group("Round magazine"):
        p.turned("Primary", (-2.6, -3.0, 3.6), (2.6, -3.0, 3.6), [(0, 3.0), (0.1, 3.4), (0.9, 3.4), (1, 3.0)], 40)
        for s in (1, -1):
            p.turned("Secondary", (s * 2.5, -3.0, 3.6), (s * 2.9, -3.0, 3.6), [(0, 2.3), (0.7, 2.3), (1, 2.0)], 32)
            for c, h in around(6, 30):
                p.turned("Accent", (s * 2.8, -3.0 + c * 1.45, 3.6 + h * 1.45), (s * 3.15, -3.0 + c * 1.45, 3.6 + h * 1.45), [(0, 0.55), (0.6, 0.55), (1, 0.42)], 16)
        case(p, "Hardware", [(-6.0, 1.9, 1.6, 3.4), (0.0, 1.9, 1.6, 3.4)], corner=0.25)
    wear(p, 5)
    with p.group("Bearings"):
        saddle(p, -3.0, -0.4, 2.6, 4.4)
    with p.group("Sight"):
        case(p, "Hardware", [(-10.6, 0.6, 2.8, 4.4), (-8.6, 0.6, 2.8, 4.4)], corner=0.2)
        pipe(p, "Hardware", -12.4, -7.0, [(0, 0.8), (0.05, 1.0), (0.35, 1.0), (0.4, 0.8), (0.7, 0.8), (0.76, 1.2), (1, 1.2), (1, 0.9), (0.92, 0.9), (0.92, 0.03)], z=4.9, sides=20)
        pipe(p, "Glow", -7.6, -7.4, [(0, 0.88), (1, 0.88)], z=4.9, sides=20)
    return p
