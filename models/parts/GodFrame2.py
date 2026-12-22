"""Heaven"s Gate: a pair of golden doors in every side, with blue light behind them."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "God"
COLORS = ("#dcd9d0", "#b48a35", "#5fa79b", "#17191c", "#4b5056")
GLOW = "#50beff"


def build():
    p = block("GodFrame2", 11, 8.0)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, 9.95, 8.4, edge=0.9, cut=3.0)
            continue
        for way in (1, -1):
            door = [(0, -8.2), (5.2, -8.2), (5.2, 2.6), (3.4, 5.6), (0, 6.8)]
            wall = [(5.2, -12), (12, -12), (12, 12), (5.2, 2.6)]
            arch = [(5.2, 2.6), (12, 12), (7, 12), (3.4, 5.6)]
            crown = [(0, 6.8), (3.4, 5.6), (7, 12), (0, 12)]
            step = [(0, -12), (5.2, -12), (5.2, -8.2), (0, -8.2)]
            for channel, shape, seam in (("Secondary", door, 0.9), ("Primary", wall, [0, 0, 0.12, 0.9]), ("Primary", arch, [0.12, 0, 0.12, 0.9]), ("Primary", crown, [0.9, 0.12, 0, 0.12]), ("Primary", step, [0, 0.12, 0.9, 0.12])):
                panel(p, channel, side, [(way * x, y) for x, y in shape], 9.5 if channel == "Secondary" else 9.95, 8.4, seam=seam, edge=0.9, cut=3.0)
    return worn(p, 11)
