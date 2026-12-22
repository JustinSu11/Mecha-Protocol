"""Five broken rings float around a burning rod, and every ring is tighter than the one before."""

import math

from kit.scatter import FLAT, around, pipe, start

GRADE = "Forbidden"
MUZZLE = (0, 11.9, 0)
COLORS = ("#3a1f1c", "#6b6460", "#c93a22", "#17191c", "#4b5056")
GLOW = "#ff5030"


def build():
    p = start("ForbiddenScattergun3", 12, [(-11.6, 3.4, -3.4, 3.4), (-9.6, 4.4, -4.4, 4.4), (-3.0, 4.6, -4.6, 4.6), (0.4, 4.3, -4.3, 4.3)], 0.35, clips=False, hold="round")
    with p.group("Burning rod"):
        pipe(p, "Glow", 0.2, 9.6, [(0, 2.4), (0.5, 1.9), (1, 1.5)], z=0)
        pipe(p, "Hardware", 9.0, 11.9, [(0, 1.5), (0.06, 1.8), (0.9, 1.7), (1, 1.5), (1, 1.05), (0.4, 1.1), (0.4, 0.03)], z=0)
    with p.group("Broken rings"):
        for n, (y, r) in enumerate(((0.9, 4.7), (3.0, 4.2), (5.0, 3.65), (6.9, 3.1), (8.7, 2.6))):
            for i in range(3):
                start_at, wide = 120 * i + 37 * n, 98 - (i * 17 + n * 11) % 30
                arc = [math.radians(start_at + wide * k / 7) for k in range(8)]
                outline = [(math.cos(a) * r, math.sin(a) * r) for a in arc] + [(math.cos(a) * (r - 0.75), math.sin(a) * (r - 0.75)) for a in reversed(arc)]
                p.loft("Primary" if (i + n) % 4 else "Secondary", FLAT, [[(x, y + d, up) for x, up in outline] for d in (0, 1.5)])
    with p.group("Red clamps"):
        for a in (90, 210, 330):
            with p.placed(around(a)):
                p.turned("Accent", (0, 0.2, 2.9), (0, 9.6, 1.55), [(0, 0.45), (1, 0.3)], 8)
    return p
