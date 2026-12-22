"""Two rails that open like pincers and close again at the tips, under a ridge of hooks."""

from kit.railgun import DOWN, UP, Railgun, block, rail
from kit.shell import shell

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f3d2a", "#5a4a34", "#b9a24a", "#17191c", "#4b5056")
GLOW = "#7ddc3c"


def build():
    p = Railgun("WarlordRailgun2", 7, [(-18, 1.2), (-8, 2.2), (4, 2.5), (14, 3.5), (23.4, 1.5)], [(0.8, 0.9), (2.4, 2.0), (2.8, 2.2), (2.3, 1.3), (0.35, 0.4)], [(-10, -1.8), (4, -2.5), (14, -3.5), (23.4, -1.5)], [(1.2, 1.0), (2.7, 2.0), (2.2, 1.3), (0.35, 0.4)])
    p.frame(-20, "hex")
    p.shells()
    with p.group("Conductors"):
        for s in (1, -1):
            rail(p, s, 18.4, "Glow")
            for y in (10.6, 15.6):
                block(p, "Hardware", [(y, 0.8, *sorted((s * 1.4, s * 3.6))), (y + 1.4, 0.8, *sorted((s * 1.4, s * 3.6)))], 0.3)
    with p.group("Hooks"):
        for i in range(5):
            y = -17.0 + i * 4.4
            shell(p, "Accent", [(0, y + 1.6, 1.8 + min(i, 3) * 0.5), (0, y - 0.6, 3.4 + min(i, 3) * 0.35), (0, y - 3.4, 4.0 + min(i, 3) * 0.25)], [(0.8, 0.9), (0.6, 0.7), (0.1, 0.15)], UP, side=(1, 0, 0))
    with p.group("Spurs"):
        for s in (1, -1):
            shell(p, "Secondary", [(s * 1.4, -4, -1.2), (s * 3.0, -12, -1.6), (s * 4.0, -22.6, -3.8)], [(0.9, 1.0), (0.9, 1.4), (0.2, 0.3)], DOWN, side=(1, 0, 0))
    p.pistons()
    p.worn()
    return p
