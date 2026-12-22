"""A round, heavy head of floating stone that narrows to a tail, with fire in every gap."""

from kit.scatter import around, barrel, case, pipe, start
from kit.shell import shell

GRADE = "Extinction"
MUZZLE = (0, 11.5, 0)
COLORS = ("#4a4440", "#8e8377", "#c46a2e", "#17191c", "#4b5056")
GLOW = "#ff8a2a"


def build():
    p = start("ExtinctionScattergun2", 10, [(-11.9, 0.9, -0.9, 0.9), (-8.0, 2.4, -2.4, 2.4), (-3.4, 4.2, -4.2, 4.2), (1.0, 4.4, -4.5, 4.5)], 0.62, clips=False, hold="round")
    with p.group("Barrel"):
        barrel(p, 11.5, 2.5, z=0)
        pipe(p, "Glow", 1.4, 9.4, [(0, 3.4), (0.5, 3.3), (1, 2.7)], z=0)
    with p.group("Stone head"):
        for i in range(5):
            with p.placed(around(72 * i + 18)):
                for a, b, r, w in ((1.8, 5.4, 4.35, 2.35), (5.9, 8.8, 4.2, 2.1), (9.2, 11.3, 3.5, 1.7)):
                    case(p, "Primary" if (i + int(a)) % 3 else "Secondary", [(a, w, r - 1.35, r - 0.1), ((a + b) / 2, w * 1.06, r - 1.35, r + 0.25), (b, w * 0.86, r - 1.5, r - 0.25)], corner=0.5)
    with p.group("Tail fins"):
        for a in (0, 90, 180, 270):
            with p.placed(around(a + 45)):
                shell(p, "Accent", [(0, -11.8, 1.6), (0, -8.2, 3.0), (0, -4.8, 4.4)], [(0.25, 0.3), (0.5, 0.6), (0.4, 0.4)], (0, 0, 1), side=(1, 0, 0))
    return p
