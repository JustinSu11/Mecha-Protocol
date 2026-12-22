"""Two saucer drums stand on both sides of a tall barrel shroud, with a bent stack behind each."""

from kit.scatter import barrel, ring, start
from kit.shell import shell

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 0)
COLORS = ("#4d5230", "#2f3330", "#c7b23a", "#17191c", "#4b5056")
GLOW = "#d8ff3a"


def build():
    p = start("CataclysmScattergun3", 9, [(-11.9, 2.4, -4.0, 1.6), (-9.4, 3.2, -4.6, 3.4), (-2.6, 3.6, -4.6, 4.4), (0.6, 2.6, -4.0, 4.2)], 0.35, clips=False, hold="fork")
    with p.group("Barrel"):
        barrel(p, 11.9, 1.9, z=0)
    with p.group("Tall shroud"):
        for up in (1, -1):
            shell(p, "Primary", [(0, 0.2, up * 2.7), (0, 5.4, up * 3.0), (0, 10.4, up * 2.2)], [(1.9, 1.7), (1.8, 1.8), (1.3, 1.0)], (0, 0, up), side=(1, 0, 0))
        ring(p, "Glow", 1.0, 9.4, 2.1, 1.8, 0, 0, less=0.05)
    with p.group("Saucer drums"):
        for s in (1, -1):
            p.turned("Secondary", (s * 2.0, 5.0, 0), (s * 5.2, 5.0, 0), [(0, 2.4), (0.3, 3.5), (0.5, 3.6), (0.65, 3.4), (1, 1.6)], 32)
            p.turned("Glow", (s * 4.05, 5.0, 0), (s * 4.35, 5.0, 0), [(0, 3.0), (0, 3.15), (1, 2.95), (1, 2.6)], 32)
            p.turned("Accent", (s * 4.8, 5.0, 0), (s * 5.8, 5.0, 0), [(0, 1.3), (0.7, 1.3), (1, 1.0)], 6)
    with p.group("Muzzle"):
        ring(p, "Accent", 10.0, 11.3, 2.7, 1.8, 0, 0, 8, 0.3)
    with p.group("Stacks"):
        for s in (1, -1):
            p.hose([(s * 2.0, -4.4, 3.4), (s * 2.4, -6.4, 4.0), (s * 2.6, -9.0, 4.0), (s * 2.8, -11.4, 4.0)], 0.62, "Hardware")
    return p
