"""Flare Gun: the Riot flak gun. A traffic signal with four lamps, and every lamp is a barrel. It is always red."""

import math

from kit.blend import FLAT, scars, spot
from kit.flak import at, base, belts, guns
from kit.kit import Part, box
from kit.launcher import plate
from kit.weapon import SIDES, collar, cross, front, top

GRADE = "Riot"
STYLE = "Pom-pom"
GLOW = "#ff5a36"
#         signal yellow, dark green, reflective white, black, zinc
COLORS = ("#d9a21f", "#2f4a3c", "#dcdcd4", "#17181a", "#94989b")


def build():
    p = Part("RiotFlak", (12, 30, 14), seed=607)
    base(p, "Secondary", back=-12.0)
    with p.group("Signal head"):
        plate(p, "Primary", 5.6, 9.2, 4.6, 4.75, 0.7, 0.3)
        for z in (-0.25, 0.25):
            p.slab("Primary", front(9.1), box(-4.4, z * 1.4 - 0.09, 4.4, z * 1.4 + 0.09), 0.25, 0.04)
        for _, s in SIDES:
            for z in (-2.3, 2.3):
                p.slab("Detail", cross(8.2, s * 4.7, z), box(-0.3, -0.7, 0.3, 0.7, 0.12), 1.2, 0.08, both=True)
        scars(p, top(4.78, 7.4), 3.4, 1.0, 8, "Detail")
    with p.group("Black board with a white edge"):
        p.slab("Accent", cross(6.0), box(-5.9, -6.3, 5.9, 6.3, 1.1), 0.35, 0.08)
        p.slab("Hardware", front(5.95), box(-5.4, -5.8, 5.4, 5.8, 0.9), 0.35, 0.08)
    with p.group("Four barrels through the lamps"):
        places = guns(p, STYLE, ("Hardware", [(8.6, 1.15), (13.6, 1.15), (13.8, 1.4), (14.7, 1.4), (15, 1.2)]), 10.5, 24)
        for x, z in places:
            with p.placed(at(x, z)):
                collar(p, "Accent", 12.6, 13.1, 1.12, 1.12, 0.14, sides=24, chamfer=0.05)
    with p.group("Lit lenses"):
        for x, z in places:
            with p.placed(at(x, z)):
                p.turned("Glow", (0, 9.1, 0), (0, 9.7, 0), [(0, 1.72), (0.4, 1.72), (1, 1.3)], 28)
    with p.group("Hoods over the lamps"):
        for x, z in places:
            with p.placed(at(x, z)):
                rings = []
                for y, a0 in ((9.0, -0.75), (10.4, -0.45), (12.2, 0.3)):
                    arc = [a0 + (math.pi - 2 * a0) * k / 14 for k in range(15)]
                    rings.append([tuple(spot(a, 1.98, y)) for a in arc] + [tuple(spot(a, 1.78, y)) for a in reversed(arc)])
                p.loft("Hardware", FLAT, rings)
    with p.group("Switch box"):
        plate(p, "Primary", -14.4, -6.6, 3.6, 3.9, 0.7, 0.35)
        p.slab("Secondary", cross(-14.3), box(-2.7, -3.0, 2.7, 3.0, 0.4), 0.4, 0.1)
        for k in range(4):
            p.slab("Hardware", cross(-14.65, 0, 1.9 - 0.55 * k), box(-1.8, -0.14, 1.8, 0.14, 0.05), 0.12, 0.03)
        p.turned("Glow", (0, -14.5, -1.5), (0, -14.95, -1.5), [(0, 0.7), (0.6, 0.7), (1, 0.45)], 16)
        scars(p, top(3.92, -8.0), 2.2, 0.9, 7, "Detail")
    with p.group("Two belts of flares"):
        belts(p, "Accent", -12.4, 4.6)
    with p.group("Push button for walkers"):
        p.slab("Primary", top(4.6, 1.4), box(-1.1, -1.3, 1.1, 1.3, 0.3), 1.3, 0.2)
        p.turned("Hardware", (0, 1.4, 5.8), (0, 1.4, 6.3), [(0, 0.75), (0.6, 0.75), (1, 0.55)], 18)
        p.turned("Glow", (0, 1.4, 6.2), (0, 1.4, 6.6), [(0, 0.45), (0.6, 0.42), (1, 0.2)], 14)
    return p
