"""A barrel that broke into long splinters. Red fire holds it together, and the splinters spread at the mouth."""

import random

from kit.bazooka import around, hoop, loaded, roof, saddle, start
from kit.scatter import case, pipe

GRADE = "Forbidden"
MUZZLE = (0, 13.9, -0.6)
COLORS = ("#3a1f1c", "#6b6460", "#a5803f", "#17191c", "#4b5056")
GLOW = "#aa1e14"


def build():
    p = start("ForbiddenLauncher3", 12)
    z = -0.6
    with p.group("Fire"):
        pipe(p, "Glow", -5.0, 9.0, [(0, 3.1), (0.6, 3.5), (1, 3.7), (1, 3.3), (0.45, 3.2), (0.45, 0.03)], z=z)
        for y in (1.4, 5.0, 8.4):
            hoop(p, "Hardware", y, y + 0.9, 3.9, 3.2, z, edge=0.2)
        loaded(p, 12, 11.2, 2.9, z)
    with p.group("Splinters"):
        dice = random.Random(8)
        for i, (c, s) in enumerate(around(9, 10)):
            a, b = dice.uniform(-6.4, -4.8), dice.uniform(11.6, 13.9)
            path = [(c * r, a + (b - a) * t, z + s * r) for t, r in ((0, 3.8), (0.35, 4.3), (0.7, 4.7), (1, 5.8 if i % 2 else 5.1))]
            p.bent("Secondary" if i % 4 == 1 else "Primary", path, [1.6, 2.5, 2.6, 0.5], 0.8, (-s, 0, c), 0.14)
    with p.group("Body"):
        for y0, y1, w in ((-13.4, -11.2, 3.2), (-10.6, -8.2, 3.8), (-7.6, -5.2, 4.1)):
            case(p, "Primary", [(y0, w - 0.3, z - w, z + w - 0.6), (y1, w, z - w - 0.2, z + w - 0.4)], corner=0.25)
        case(p, "Glow", [(-13.0, 2.5, z - 2.7, z + 2.2), (-5.4, 3.4, z - 3.5, z + 2.9)], corner=0.25)
        pipe(p, "Accent", -13.95, -13.0, [(0, 1.2), (0.4, 1.7), (1, 1.7)], z=z, sides=6)
    with p.group("Bearings"):
        saddle(p, -1.6, z, 4.0, 2.4)
    with p.group("Grenades"):
        roof(p, 12, (-12.0, -9.5, -7.0), z + 5.1, 1.2, 7.0)
    return p
