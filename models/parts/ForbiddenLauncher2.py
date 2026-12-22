"""Two heavy jaws of black armor hold one giant grenade, ready to spit it out."""

from kit.bazooka import hoop, loaded, saddle, start, tray
from kit.kit import frame
from kit.scatter import case, pipe

GRADE = "Forbidden"
MUZZLE = (0, 13.9, 0)
COLORS = ("#23282a", "#5f8f4a", "#3c4a44", "#17191c", "#4b5056")
GLOW = "#a0f06e"


def build():
    p = start("ForbiddenLauncher2", 12)
    with p.group("Throat"):
        pipe(p, "Hardware", -6.0, 7.4, [(0, 3.4), (0.7, 4.0), (1, 4.2), (1, 3.6), (0.5, 3.4), (0.5, 0.03)], z=0)
        hoop(p, "Glow", 6.8, 7.5, 4.3, 3.7, edge=0.05)
        hoop(p, "Primary", 0.8, 3.4, 4.8, 3.6, sides=8, edge=0.5)
        hoop(p, "Hardware", 7.3, 11.6, 4.4, 3.1, edge=0.5)
        loaded(p, 12, 10.2, 2.9, 0, 7.5)
    with p.group("Jaws"):
        for s in (1, -1):
            for x, w in ((0, 3.0), (3.3, 2.2), (-3.3, 2.2)):
                drop = 0.0 if x == 0 else 1.1
                path = [(x * k, y, s * (h - drop)) for y, h, k in ((-3.0, 4.6, 0.9), (2.0, 5.8, 1.0), (7.0, 6.1, 1.05), (11.0, 5.3, 1.0), (13.7, 3.7, 0.85))]
                p.bent("Primary", path, [w * 0.8, w * 1.05, w, w * 0.8, 0.3], 0.9, (1, 0, 0), 0.18)
            p.slab("Glow", frame((-0.3, 0, s * 5.2), (0, 1, 0), (0, 0, s)), [(-1.0, -0.6), (9.0, -0.6), (9.0, 0.0), (-1.0, 0.0)], 0.6, 0.05)
    with p.group("Body"):
        for y0, y1, w in ((-13.6, -11.4, 2.8), (-10.9, -8.0, 3.8), (-7.5, -4.0, 4.4)):
            case(p, "Primary", [(y0, w - 0.4, -w + 0.3, w - 0.3), (y1, w, -w - 0.2, w + 0.2)], corner=0.4)
        case(p, "Glow", [(-13.2, 2.0, -2.0, 2.0), (-4.4, 3.6, -3.7, 3.7)], corner=0.4)
        pipe(p, "Accent", -13.95, -13.2, [(0, 1.0), (0.4, 1.5), (1, 1.5)], z=0, sides=6)
    with p.group("Bearings"):
        saddle(p, -1.4, 0, 3.9, 2.4)
    with p.group("Grenades"):
        tray(p, 12, 5.3, (-10.4, -8.0, -5.6), -0.4, 1.05, 4.6)
    return p
