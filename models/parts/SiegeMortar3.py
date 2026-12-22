"""Stone Thrower. A flat-sided heavy barrel between two long recoil cylinders, in a low armored wedge."""

from kit.scatter import case
from kit.siege import arm, barrel, frame, hoop, hub, leaning, plate, ring, start, wear

GRADE = "Siege"
STYLE = "Quick fuse"
COLORS = ("#4a5240", "#a7793a", "#7c2f28", "#17191c", "#4b5056")
GLOW = "#ffa436"


def build():
    p = start("SiegeMortar3")
    with p.group("Wedge"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -8.9), [(0, 7.0), (0.3, 7.5), (1, 7.5)], 40)
        for s in (1, -1):
            plate(p, "Primary", s * 4.3, [(-7.8, -9.2), (8.2, -9.2), (8.6, -7.6), (4.6, -3.4), (1.0, -2.0), (-4.0, -2.0), (-7.6, -5.0)], 2.6, 0.4)
            plate(p, "Glow", s * 6.8, [(-4.6, -6.0), (4.2, -6.0), (3.8, -5.5), (-4.2, -5.5)], 0.3, 0.04)
            plate(p, "Accent", s * 6.75, [(-6.6, -8.4), (7.2, -8.4), (6.6, -7.2), (-6.4, -7.2)], 0.3, 0.06)
        hub(p, STYLE, 12.4, 2.4, 7.6, 1.7)
        p.slab("Primary", frame((-4.5, 0, 0), (0, 1, 0), (0, 0, 1)), [(5.0, -9.2), (8.2, -9.2), (8.4, -7.8), (5.4, -5.0)], 9.0, 0.2)
    with p.group("Flat barrel"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 14.6, 2.6, 2.15, sides=32)
        case(p, "Primary", [(-14.6, 2.7, -3.0, 3.2), (-9.2, 3.0, -3.1, 3.4)], corner=0.4)
        case(p, "Primary", [(-8.7, 3.0, -3.0, 3.2), (-5.2, 2.9, -2.9, 3.0)], corner=0.4)
        hoop(p, "Secondary", -3.2, 0.06, 3.8, 2.37, sides=8, edge=0.5)
    with p.group("Recoil cylinders"), p.placed(leaning(STYLE)):
        for s in (1, -1):
            ring(p, "Hardware", -12.4, -6.2, [(0, 1.0), (0.06, 1.35), (0.94, 1.35), (1, 1.1)], s * 4.4, 0.6, sides=20)
            ring(p, "Detail", -6.4, -2.6, [(0, 0.7), (1, 0.7)], s * 4.4, 0.6, sides=16)
        case(p, "Secondary", [(-2.9, 5.4, -0.7, 1.9), (-1.8, 5.4, -0.7, 1.9)], corner=0.35)
    with p.group("Next shell"):
        arm(p, (0, -6.4, -9.4), (0, -9.0, -1.6), (0, -5.0, 5.4), 6, 1.7, 7.4)
    wear(p, 6)
    return p
