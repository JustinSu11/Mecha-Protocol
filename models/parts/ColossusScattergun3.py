"""An ice breaker bow: a long lower jaw and a short upper one, open to the front."""

from kit.scatter import case, duct, flank, start

GRADE = "Colossus"
MUZZLE = (0, 11.9, 0)
COLORS = ("#8fa3ad", "#2d4456", "#c8603a", "#17191c", "#4b5056")
GLOW = "#5fc8ff"


def build():
    p = start("ColossusScattergun3", 8, [(-11.9, 4.4, -1.8, 3.6), (-9.8, 4.9, -3.4, 4.6), (-2.0, 4.8, -4.6, 4.6), (1.2, 4.4, -4.4, 4.0)], 0.25, clips=False, hold="fork")
    with p.group("Throat"):
        duct(p, "Hardware", [(0.6, 3.6, -3.2, 3.0), (7.4, 4.2, -3.8, 3.6)], 0.6, 4.0, 0.3)
    with p.group("Lower jaw"):
        case(p, "Primary", [(1.0, 4.4, -4.8, -3.2), (7.0, 5.2, -4.95, -3.3), (11.9, 2.6, -4.2, -3.0)], corner=0.3)
        for s in (1, -1):
            p.slab("Primary", flank(s, 4.2, 0, 0), [(s * y, z) for y, z in ((1.0, -3.6), (9.6, -3.6), (6.2, 0.6), (1.0, 1.6))[::s]], 0.95, 0.15)
    with p.group("Upper jaw"):
        case(p, "Secondary", [(0.8, 4.2, 2.6, 4.4), (4.6, 4.7, 2.8, 4.9), (8.6, 3.4, 2.8, 4.0)], corner=0.45)
    with p.group("Teeth"):
        for x in (-2.6, 0, 2.6):
            case(p, "Accent", [(6.0, 0.8, -3.6, -2.6), (11.4 - abs(x) * 0.5, 0.4, -3.4, -2.7)] if x else [(6.0, 0.8, -3.6, -2.5), (11.8, 0.4, -3.4, -2.6)], corner=0.3)
    with p.group("Jaw rams"):
        for s in (1, -1):
            p.piston((s * 4.3, 0.6, 2.4), (s * 4.7, 7.6, -2.6), 0.62)
    with p.group("Stack"):
        p.turned("Hardware", (0, -7.4, 3.9), (0, -7.4, 4.98), [(0, 1.7), (0.6, 1.7), (0.65, 1.95), (1, 1.8), (1, 1.4), (0.3, 1.4), (0.3, 0.03)], 20)
    return p
