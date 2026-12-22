"""Four floating rings, each wider than the last, make a bell of light."""

from kit.scatter import around, barrel, pipe, ring, start
from kit.shell import shell

GRADE = "God"
MUZZLE = (0, 11.9, 0)
COLORS = ("#d9e4dc", "#7fae9d", "#b48a35", "#17191c", "#4b5056")
GLOW = "#8dffd0"


def build():
    p = start("GodScattergun3", 11, [(-11.8, 3.0, -1.6, 1.6), (-9.0, 4.4, -2.6, 2.6), (-2.4, 4.6, -4.4, 4.4), (0.8, 3.4, -3.6, 3.6)], 0.5, clips=False, hold="fork")
    with p.group("Bore"):
        barrel(p, 8.0, 2.0, z=0)
        for y in (2.4, 4.6):
            ring(p, "Glow", y, y + 1.0, 2.3, 1.9, 0, 0, less=0.1)
    with p.group("Four rings"):
        for y, long, r in ((1.6, 1.7, 3.3), (4.0, 1.9, 3.8), (6.6, 2.1, 4.35), (9.4, 2.4, 4.95)):
            pipe(p, "Primary", y, y + long, [(0, r - 0.55), (0.12, r - 0.3), (0.88, r), (1, r - 0.25), (1, r - 0.9), (0, r - 1.1)], z=0, sides=36)
    with p.group("Light in the bell"):
        for y, r in ((3.35, 2.75), (5.95, 3.25), (8.75, 3.8)):
            pipe(p, "Glow", y, y + 0.7, [(0, r), (1, r + 0.1), (1, r - 0.3), (0, r - 0.35)], z=0, sides=36)
    with p.group("Gold rods"):
        for a in (45, 135, 225, 315):
            with p.placed(around(a)):
                pipe(p, "Accent", 0.2, 10.8, [(0, 0.4), (1, 0.4)], 0, 2.9, None, 10)
                p.turned("Accent", (0, 10.4, 2.7), (0, 10.4, 4.3), [(0, 0.4), (1, 0.4)], 10)
    with p.group("Back fins"):
        for s in (1, -1):
            shell(p, "Secondary", [(s * 1.8, -4.6, 4.2), (s * 1.9, -8.6, 3.9), (s * 1.6, -11.9, 2.4)], [(0.35, 0.5), (0.5, 0.9), (0.1, 0.3)], (0, 0, 1), side=(1, 0, 0))
    return p
