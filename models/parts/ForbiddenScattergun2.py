"""An upper and a lower beak close around a slit of light, tall and very narrow."""

from kit.scatter import barrel, case, flank, start
from kit.shell import shell

GRADE = "Forbidden"
MUZZLE = (0, 11.6, 0)
COLORS = ("#23282a", "#3c4a44", "#7fae6a", "#17191c", "#4b5056")
GLOW = "#a8ff70"


def build():
    p = start("ForbiddenScattergun2", 12, [(-11.9, 1.6, -4.4, 4.4), (-9.0, 3.0, -4.6, 4.6), (-2.8, 4.0, -3.6, 3.6), (1.0, 2.8, -3.2, 3.2)], 0.5, clips=False, hold="fork")
    with p.group("Bore"):
        barrel(p, 11.4, 1.5, z=0)
        case(p, "Glow", [(1.2, 0.9, -2.4, 2.4), (9.8, 0.6, -1.3, 1.3)], corner=0.3)
    with p.group("Two beaks"):
        for s in (1, -1):
            shell(p, "Primary", [(0, -0.4, s * 2.9), (0, 4.6, s * 3.3), (0, 9.0, s * 2.7), (0, 11.95, s * 1.2)], [(2.5, 1.3), (2.6, 1.5), (1.7, 1.2), (0.2, 0.3)], (0, 0, s), side=(1, 0, 0))
    with p.group("Side bars"):
        for s in (1, -1):
            shell(p, "Secondary", [(s * 2.2, 1.4, 0), (s * 2.9, 5.0, 0), (s * 1.8, 10.2, 0)], [(0.9, 0.5), (0.9, 0.6), (0.2, 0.2)], (s, 0, 0), side=(0, 0, 1))
            p.turned("Accent", (s * 0.8, 5.2, 0), (s * 3.9, 5.2, 0), [(0, 0.5), (0.85, 0.5), (0.88, 0.75), (1, 0.55)], 10)
    with p.group("Back spines"):
        for s in (1, -1):
            for y in (-10.4, -8.2, -6.0):
                p.slab("Accent", flank(1, -0.35, 0, 0), [(y, 3.6), (y + 1.7, 3.6), (y + 0.2, 4.95)] if s > 0 else [(y + 0.2, -4.95), (y + 1.7, -3.6), (y, -3.6)], 0.7, 0.06)
    return p
