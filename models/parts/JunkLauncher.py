"""Paint Can: a fat dented tube with three round shells in a rack on its back."""

from kit.kit import box
from kit.scatter import band, case, flank, pipe
from kit.splash import cone, jacket, shot, start, tube, wear, yoke

GRADE = "Junk"
MUZZLE = (0, 13.8, -1.6)
COLORS = ("#7d4327", "#46606c", "#c2963a", "#17191c", "#4b5056")


def build():
    p = start("JunkLauncher", 1)
    z = -1.6
    with p.group("Tube"):
        tube(p, "Hardware", -8.0, 13.8, 4.1, 3.4, z)
    with p.group("Jacket"):
        jacket(p, 1, [(-8.6, 4.2, z - 4.2, z + 4.2), (-7.0, 4.8, z - 4.8, z + 4.8), (7.0, 4.8, z - 4.8, z + 4.8), (8.4, 4.5, z - 4.5, z + 4.5)])
    wear(p, 1)
    with p.group("Mouth ring"):
        pipe(p, "Accent", 10.6, 12.8, [(0, 4.2), (0.1, 4.9), (0.45, 4.9), (0.5, 4.6), (0.6, 4.6), (0.65, 4.9), (0.9, 4.9), (1, 4.6), (1, 4.0), (0, 4.0)], z=z, sides=32)
    with p.group("Yoke"):
        yoke(p, 4.6, z)
    with p.group("Blast cone"):
        cone(p, "Hardware", -13.9, -7.6, 4.6, 2.9, z)
        pipe(p, "Secondary", -10.2, -8.6, [(0, 3.2), (0.1, 3.6), (0.9, 3.6), (1, 3.2)], z=z)
    with p.group("Rack"):
        case(p, "Hardware", [(-7.4, 2.3, 2.6, 4.0), (3.8, 2.3, 2.6, 4.0)], corner=0.2)
        for s in (1, -1):
            p.slab("Accent", flank(s, 2.05, -1.8, 4.6), box(-5.5, -0.45, 5.5, 0.45, 0.2), 0.45, 0.08)
        for y in (-7.4, 3.4):
            band(p, y, y + 0.7, 2.5, 2.8, 5.6, "Accent", 0.2)
    with p.group("Round shells"):
        for y in (-5.1, -1.8, 1.5):
            shot(p, 0, y, 5.2, 1.65, 1)
    return p
