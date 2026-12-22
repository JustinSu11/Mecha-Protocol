"""An eight-sided barrel that grows toward the front. Four grenades lie across its roof."""

from kit.bazooka import hoop, loaded, roof, saddle, start, wear
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "Street"
MUZZLE = (0, 13.9, -1.4)
COLORS = ("#d0a02c", "#5d4a72", "#a8372a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetLauncher3", 3)
    z = -1.4
    with p.group("Barrel"):
        pipe(p, "Primary", -5.0, 13.4, [(0, 3.0), (0.02, 3.3), (0.62, 4.3), (0.63, 4.0), (0.98, 4.7), (1, 4.5), (1, 3.7), (0.5, 3.3), (0.5, 0.03)], z=z, sides=8)
        hoop(p, "Secondary", 6.0, 7.2, 4.8, 3.6, z, sides=8, edge=0.3)
        hoop(p, "Secondary", 12.4, 13.95, 5.2, 3.65, z, sides=8, edge=0.4)
        loaded(p, 3, 11.6, 2.9, z)
    with p.group("Body"):
        case(p, "Secondary", [(-13.4, 2.0, z - 2.2, z + 1.8), (-11.8, 3.3, z - 3.4, z + 3.2), (-5.4, 3.7, z - 3.6, z + 3.6), (-3.8, 3.4, z - 3.4, z + 3.4)], corner=0.35)
        pipe(p, "Hardware", -13.95, -12.8, [(0, 1.4), (0.3, 1.8), (1, 1.8)], z=z, sides=8)
        p.slab("Accent", frame((-3.72, 0, z - 0.4), (0, 1, 0), (0, 0, 1)), box(-10.6, -0.5, -5.8, 0.5, 0.2), 7.44, 0.1)
    wear(p, 3)
    with p.group("Bearings"):
        saddle(p, -1.6, z, 3.5, 2.8, 8)
    with p.group("Grenades"):
        roof(p, 3, (-11.0, -8.7, -6.4, -4.1), z + 5.0, 1.1, 6.4)
    return p
