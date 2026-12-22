"""Four long stones lock around a lamp on every side, so none can slide out."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Siege"
COLORS = ("#7a756a", "#454d58", "#8a2f2a", "#17191c", "#4b5056")
GLOW = "#ffd9a0"


def build():
    p = block("SiegeFrame3", 6, 8.4)
    r, far = 3.0, 12
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Secondary", side, WHOLE, cut=3.2)
            continue
        stones = [[(-far, r), (r, r), (r, far), (-far, far)], [(r, -r), (far, -r), (far, far), (r, far)], [(-r, -far), (far, -far), (far, -r), (-r, -r)], [(-far, -far), (-r, -far), (-r, r), (-far, r)]]
        for i, stone in enumerate(stones):
            panel(p, "Secondary" if i % 2 else "Primary", side, stone, seam=0.6, cut=3.2)
        panel(p, "Hardware", side, [(-r, -r), (r, -r), (r, r), (-r, r)], 9.2, seam=0.6)
        panel(p, "Glow", side, [(-1.9, -0.6), (1.9, -0.6), (1.9, 0.6), (-1.9, 0.6)], 9.4, seam=0)
    return worn(p, 6)
