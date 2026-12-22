"""A slim barrel under one long hooked blade that comes down past the muzzle."""

from kit.scatter import barrel, case, ring, start
from kit.shell import shell

GRADE = "Extinction"
MUZZLE = (0, 11.0, -0.8)
COLORS = ("#2e3a36", "#5a6660", "#b9c4b0", "#17191c", "#4b5056")
GLOW = "#4dff9a"


def build():
    p = start("ExtinctionScattergun3", 10, [(-10.6, 2.6, -3.6, 1.4), (-7.6, 3.7, -4.6, 2.6), (-2.0, 4.2, -4.4, 2.2), (1.6, 3.0, -3.4, 1.4)], 0.5, clips=False, hold="fork")
    z = -0.9
    with p.group("Barrel"):
        barrel(p, 11.0, 2.0, z=z)
        for y in (2.4, 4.9, 7.4):
            ring(p, "Glow", y, y + 0.8, 2.3, 1.9, 0, z, less=0.1)
    with p.group("Muzzle"):
        ring(p, "Primary", 8.9, 10.8, 2.75, 1.95, 0, z, 8, 0.3)
    with p.group("Hooked blade"):
        shell(p, "Primary", [(0, -11.6, 0.6), (0, -6.0, 3.8), (0, 2.0, 4.15), (0, 8.4, 3.5), (0, 11.9, 0.9)], [(0.35, 0.4), (1.3, 1.0), (1.5, 0.9), (1.0, 0.9), (0.12, 0.3)], (0, 0, 1), side=(1, 0, 0))
        shell(p, "Accent", [(0, 1.0, 3.75), (0, 8.0, 2.9), (0, 11.4, 0.8)], [(0.4, 0.5), (0.4, 0.5), (0.1, 0.2)], (0, 0, -1), side=(1, 0, 0))
    with p.group("Blade posts"):
        for y in (2.9, 6.6):
            case(p, "Hardware", [(y, 0.7, z + 1.4, 3.9), (y + 1.2, 0.6, z + 1.4, 3.7)], corner=0.3)
    with p.group("Side blades"):
        for s in (1, -1):
            shell(p, "Secondary", [(s * 3.0, -1.0, -3.2), (s * 3.3, 4.0, -3.3), (s * 2.2, 9.4, -2.6)], [(0.7, 0.5), (0.8, 0.6), (0.15, 0.2)], (s, 0, -0.5), side=(0.5, 0, s))
            for y in (0.6, 4.2):
                p.turned("Hardware", (s * 1.2, y, z - 1), (s * 3.1, y, -3.1), [(0, 0.45), (1, 0.45)], 8)
    return p
