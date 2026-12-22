"""Three Banners. Three barrels under long red blades that point at the sky. The middle one stands higher."""

from kit.scatter import case
from kit.siege import FLOOR, barrel, frame, hoop, hub, leaning, shine, spot, start, turntable, wear

GRADE = "Warlord"
STYLE = "Carpet"
COLORS = ("#4a1f2a", "#b7a68c", "#a5803f", "#17191c", "#4b5056")
GLOW = "#ff4fa0"


def build():
    p = start("WarlordMortar2")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.5, 12)
    with p.group("Three barrels"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            barrel(p, "Hardware", 14.4, 1.75, 1.42, x=x, sides=28, deep=5.5)
            hoop(p, "Accent", -1.4, 0.06, 2.1, 1.44, 0, x, 28, 0.25)
            shine(p, -9.0, -8.2, 1.85, x, sides=28)
    with p.group("Blades"), p.placed(leaning(STYLE)):
        for x, top in ((-5.6, -0.6), (-1.75, 0.6), (1.75, 0.6), (5.6, -0.6)):
            p.slab("Primary", frame((x - 0.45, 0, 0), (0, 1, 0), (0, 0, 1)), [(-14.6, -2.2), (-11.0, -3.4), (-4.4, -3.0), (top, -0.4), (top - 1.8, 0.6), (-6.0, 2.6), (-13.4, 2.8), (-15.2, 1.0)], 0.9, 0.2)
        case(p, "Primary", [(-14.6, 5.2, -2.6, 2.4), (-10.0, 5.5, -2.9, 2.6)], corner=0.4)
        case(p, "Glow", [(-9.8, 5.3, -2.3, 2.2), (-9.4, 5.3, -2.3, 2.2)], corner=0.4)
        case(p, "Secondary", [(-13.4, 2.4, -3.3, -2.4), (-10.6, 2.9, -3.5, -2.4)], corner=0.3)
    with p.group("Stand"):
        for s in (1, -1):
            p.horn("Secondary", [(s * 5.8, 5.6, FLOOR), (s * 7.0, 4.6, -4.4), spot(STYLE, 9.4, 0, s * 6.0)], [1.5, 1.2, 0.9], 6, 0.75)
            p.horn("Secondary", [(s * 5.8, -5.8, FLOOR), (s * 7.0, -5.2, -4.4), spot(STYLE, 9.8, 0, s * 6.0)], [1.5, 1.2, 0.9], 6, 0.75)
        hub(p, STYLE, 9.6, 5.2, 7.95, 1.8)
    wear(p, 7)
    return p
