"""Street Sweeper: an over and under. Two slim barrels stand on top of each other in a tall, narrow housing."""

from mathutils import Matrix

from kit.scatter import band, case, pipe, start

GRADE = "Street"
MUZZLE = (0, 11.9, 0.65)
COLORS = ("#2f6350", "#c9bf9f", "#d08a2a", "#17191c", "#4b5056")


def build():
    p = start("StreetScattergun", 3, [(-11.9, 2.7, -1.6, 2.6), (-9.6, 3.5, -4.0, 3.4), (-4.0, 3.8, -4.6, 4.8), (0.8, 3.1, -4.2, 4.6)])
    with p.group("Two barrels"):
        for z in (2.65, -1.35):
            pipe(p, "Hardware", 0.5, 9.4, [(0, 1.85), (0.5, 1.8), (1, 1.55)], z=z)
    with p.group("Chokes"):
        for z in (2.65, -1.35):
            pipe(p, "Primary", 8.2, 11.95, [(0, 1.7), (0.03, 2.0), (0.3, 2.0), (0.34, 1.8), (0.42, 1.8), (0.46, 2.0), (0.9, 1.6), (1, 1.45), (1, 1.05), (0.4, 1.15), (0.4, 0.03)], z=z)
    with p.group("Clamps"):
        band(p, 1.2, 2.9, 2.5, -3.9, 5.0, corner=0.8)
        band(p, 6.3, 7.4, 2.15, -3.45, 4.75, corner=0.8)
    with p.group("Rib"):
        case(p, "Secondary", [(0.4, 0.6, 4.2, 4.95), (8.4, 0.5, 4.0, 4.75)], corner=0.3)
    with p.group("Side plates"):
        for s in (1, -1):
            with p.placed(Matrix.Translation((s * 1.95, 0, 0))):
                case(p, "Secondary", [(2.6, 0.45, -0.6, 1.9), (6.6, 0.35, -0.2, 1.5)], corner=0.5)
    return p
