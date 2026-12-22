"""Doomsday: three plates close around a sick yellow light, like a warning sign."""

from kit.hull import SIDES, WHOLE, block, fan, panel, sides, worn

GRADE = "Cataclysm"
COLORS = ("#3b3d35", "#77734c", "#6e625a", "#17191c", "#4b5056")
GLOW = "#b4dc28"


def build():
    p = block("CataclysmFrame3", 9, 8.9)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, cut=3.0)
            continue
        for i, ray in enumerate(fan((0, -0.6), 4.2, (30, 150, 270, 390))):
            panel(p, "Secondary" if i == 0 else "Primary", side, ray, seam=0.8, cut=3.0)
        panel(p, "Hardware", side, [(0, 1.0), (-1.4, -1.4), (1.4, -1.4)], 9.6, 8, seam=0)
    return worn(p, 9)
