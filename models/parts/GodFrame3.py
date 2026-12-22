"""Sunrise: half a sun rises on every side, and its rays are plates of cream and gold."""

from kit.hull import SIDES, WHOLE, around, block, fan, panel, sides, worn

GRADE = "God"
COLORS = ("#e0d6bf", "#bd8a30", "#5fa79b", "#17191c", "#4b5056")
GLOW = "#ffc800"


def build():
    p = block("GodFrame3", 11, 8.0)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, 9.95, 8.4, edge=0.9, cut=3.0)
            continue
        for i, ray in enumerate(fan((0, -9), 6.2, (-4, 52, 78, 102, 128, 184))):
            panel(p, "Secondary" if i % 2 else "Primary", side, ray, 9.95, 8.4, seam=0.9, edge=0.9, cut=3.0)
        panel(p, "Glow", side, around((0, -9), 4.9, 16), 9.6, 7.5, seam=0, cut=3.0)
    return worn(p, 11)
