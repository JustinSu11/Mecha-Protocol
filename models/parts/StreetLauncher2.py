"""A break-open launcher: a very wide short barrel on a big hinge, with latch arms on both sides."""

from kit.bazooka import hoop, loaded, saddle, start, tray, wear
from kit.kit import frame
from kit.scatter import case, pipe

GRADE = "Street"
MUZZLE = (0, 13.9, 0.6)
COLORS = ("#2f6350", "#d8d2c2", "#d0802a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetLauncher2", 3)
    z = 0.6
    with p.group("Barrel"):
        pipe(p, "Primary", -3.6, 13.6, [(0, 4.0), (0.03, 4.4), (0.5, 4.4), (0.52, 4.1), (0.98, 4.1), (1, 3.9), (1, 3.3), (0.4, 3.3), (0.4, 0.03)], z=z)
        hoop(p, "Secondary", 11.6, 13.95, 4.7, 3.25, z, edge=0.4)
        hoop(p, "Secondary", 5.0, 5.9, 4.6, 3.6, z)
        loaded(p, 3, 11.8, 2.9, z)
        p.slab("Accent", frame((-0.4, 0, z + 3.9), (0, 1, 0), (0, 0, 1)), [(-3.2, 0), (13.4, 0), (13.4, 1.6), (12.6, 1.9), (12.0, 0.8), (-2.6, 0.8)], 0.8, 0.12)
    with p.group("Body"):
        case(p, "Primary", [(-13.2, 2.4, z - 1.8, z + 2.0), (-11.4, 3.8, z - 3.8, z + 3.8), (-5.6, 4.2, z - 4.4, z + 4.4), (-4.0, 4.2, z - 4.4, z + 4.4)], corner=0.55)
        case(p, "Hardware", [(-4.4, 3.9, z - 4.1, z + 4.1), (-3.3, 3.9, z - 4.1, z + 4.1)], corner=0.55)
    wear(p, 3)
    with p.group("Hinge"):
        p.turned("Accent", (-3.8, -2.6, z - 5.0), (3.8, -2.6, z - 5.0), [(0, 1.2), (0.04, 1.5), (0.96, 1.5), (1, 1.2)], 8)
        case(p, "Hardware", [(-5.4, 2.0, z - 6.0, z - 3.6), (1.6, 2.0, z - 5.2, z - 3.6)], corner=0.3)
    with p.group("Latches"):
        for s in (1, -1):
            p.slab("Accent", frame((s * 4.2 - 0.35, 0, z + 2.2), (0, 1, 0), (0, 0, 1)), [(-9.4, 0), (-3.0, 0.4), (-1.6, -0.4), (-1.6, 1.0), (-3.0, 1.6), (-8.8, 1.4)], 0.6, 0.12)
            for y in (-8.4, -5.2):
                p.turned("Hardware", (s * 2.8, y, z + 2.9), (s * 4.75, y, z + 2.9), [(0, 0.5), (0.85, 0.5), (1, 0.35)], 6)
    with p.group("Bearings"):
        saddle(p, 1.2, z, 4.3, 2.4)
    with p.group("Grenades"):
        tray(p, 3, 4.95, (-10.4, -8.2, -6.0), z - 1.6, 1.0, 4.0)
    return p
