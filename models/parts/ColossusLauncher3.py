"""Eight grenades lie like the spokes of a wheel on top of a barrel cut from one block of ice blue steel."""

from kit.bazooka import hoop, loaded, pan, saddle, start, tube, wear
from kit.scatter import case, pipe

GRADE = "Colossus"
MUZZLE = (0, 13.9, -2.0)
COLORS = ("#8fa3ad", "#2d4456", "#c8603a", "#17191c", "#4b5056")
GLOW = "#6ea5eb"


def build():
    p = start("ColossusLauncher3", 8)
    z = -2.0
    with p.group("Barrel"):
        tube(p, "Hardware", -4.0, 13.4, 3.1, z, hole=2.55, deep=8)
        for y0, y1, w in ((-0.4, 2.8, 4.2), (3.2, 6.4, 4.0), (6.8, 10.0, 3.8)):
            case(p, "Primary", [(y0, w, z - w, z + w * 0.85), (y1, w - 0.15, z - w + 0.15, z + w * 0.85 - 0.12)], corner=0.4)
        pipe(p, "Glow", 0.0, 9.8, [(0, 3.15), (1, 3.15)], z=z)
        hoop(p, "Primary", 10.8, 13.95, 4.3, 2.5, z, sides=8, edge=0.6)
        hoop(p, "Accent", 10.2, 11.0, 3.6, 2.8, z)
        loaded(p, 8, 12.0, 2.3, z)
    with p.group("Body"):
        case(p, "Primary", [(-13.8, 2.6, z - 2.6, z + 1.6), (-12.0, 4.0, z - 4.0, z + 3.0), (-8.4, 4.4, z - 4.4, z + 3.2)], corner=0.3)
        case(p, "Primary", [(-7.9, 4.4, z - 4.4, z + 3.2), (-2.6, 4.2, z - 4.2, z + 3.2)], corner=0.3)
        case(p, "Glow", [(-9.0, 4.0, z - 4.0, z + 2.8), (-7.4, 4.0, z - 4.0, z + 2.8)], corner=0.3)
    wear(p, 8)
    with p.group("Pan"):
        pan(p, -7.0, z + 5.6, 5.9, 8, 8, 1.25)
        p.turned("Hardware", (0, -7.0, z + 2.8), (0, -7.0, z + 4.2), [(0, 2.4), (1, 2.8)], 24)
    with p.group("Bearings"):
        saddle(p, -1.8, z, 3.4, 2.2)
    return p
