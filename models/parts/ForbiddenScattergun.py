"""Zero Hour: four long blades close around a bare red barrel and squeeze it into a choke."""

from kit.kit import box, frame
from kit.scatter import around, pipe, start
from kit.shell import shell

GRADE = "Forbidden"
MUZZLE = (0, 11.6, 0)
COLORS = ("#25232c", "#8b8a92", "#7c1f33", "#17191c", "#4b5056")
GLOW = "#ff0a5a"


def build():
    p = start("ForbiddenScattergun", 12, [(-11.8, 1.8, -1.6, 1.6), (-7.6, 3.6, -3.4, 3.8), (-3.0, 4.6, -4.6, 4.8), (1.0, 3.2, -3.0, 3.2)], 0.75, clips=False)
    with p.group("Barrel"):
        pipe(p, "Glow", 0.6, 9.8, [(0, 2.0), (0.6, 1.8), (1, 1.5)], z=0)
        pipe(p, "Hardware", 9.0, 11.6, [(0, 1.5), (0.05, 1.75), (0.9, 1.6), (1, 1.4), (1, 1.05), (0.4, 1.1), (0.4, 0.03)], z=0)
    with p.group("Black rings"):
        for y, r in ((1.0, 2.7), (4.0, 2.3), (6.8, 2.05)):
            pipe(p, "Hardware", y, y + 1.1, [(0, r - 0.2), (0.15, r), (0.85, r), (1, r - 0.2)], z=0)
    with p.group("Four blades"):
        for a in (45, 135, 225, 315):
            with p.placed(around(a)):
                shell(p, "Primary", [(0, 1.0, 3.6), (0, 6.0, 3.9), (0, 11.9, 2.3)], [(1.5, 0.9), (1.75, 1.1), (0.4, 0.5)], (0, 0, 1), side=(1, 0, 0))
    with p.group("Red clasps"):
        for a in (45, 135, 225, 315):
            with p.placed(around(a)):
                p.slab("Accent", frame((0, 5.6, 1.5), (1, 0, 0), (0, 1, 0)), box(-0.8, -1.1, 0.8, 1.1, 0.3), 2.2, 0.12)
    with p.group("Shell clips"):
        for s in (1, -1):
            for i in range(4):
                y = -6.6 + i * 1.5
                p.turned("Secondary", (s * 3.3, y, 3.1), (s * 4.5, y, 1.0), [(0, 0.45), (0.05, 0.6), (1, 0.6)], 14)
            p.turned("Accent", (s * 4.45, y, 1.1), (s * 4.95, y, 0.2), [(0, 0.65), (0.8, 0.65), (1, 0.5)], 14)
    return p
