"""Contraband Crate: an armored courier pod. A swept teal shell with one heavy diagonal strap and a glowing seal on its seam."""

from mathutils import Matrix

from kit.crate import feet, flat, front
from kit.kit import Part

SIZE = (12, 9, 8)
LOOK = ("#269a9c", "#0e2640", "#9effe6", "#e5ffff")
# The top shell turns back around a hinge behind the seam.
OPEN = ("turn", (0, -3.9, 0), (1, 0, 0), 70)

LOW = [(-3.9, 0.0), (3.9, 0.0), (3.9, -1.4), (2.6, -3.9), (-2.6, -3.9), (-3.9, -1.4)]
HIGH = [(3.9, 0.0), (-3.9, 0.0), (-3.9, 1.4), (-2.6, 3.6), (2.6, 3.6), (3.9, 1.4)]


def shell(p, channel, section):
    # Swept: the ends narrow, so the pod tapers at its corners.
    rings = []
    for x, k in ((-5.95, 0.72), (-5.2, 0.96), (5.2, 0.96), (5.95, 0.72)):
        rings.append([(x, y * k, z * k) for y, z in section])
    p.loft(channel, Matrix.Identity(4), rings)
    # A raised rib near each end, bolted through, so the shell reads as plates and not one smooth pod.
    for x in (-4.4, 4.4):
        rib = [[(x + w, y * k, z * (k if z > 0 else 1)) for y, z in section] for w, k in ((-0.35, 1.0), (-0.25, 1.05), (0.25, 1.05), (0.35, 1.0))]
        p.loft("Secondary", Matrix.Identity(4), rib)
        for y, z in [(y, z) for y, z in section[2:] if z > -2]:
            p.bolt(Matrix.Translation((x, y * 1.02, z * (1.02 if z > 0 else 1))) @ Matrix.Rotation(1.5708, 4, "Y"), 0, 0, 0, 0.2)


def strap(p, path, x0, x1, width=1.4):
    """Half of the one heavy strap. It lies on the shell along `path`, a list of (y, z) on the section, and runs from
    x0 at the seam to x1, so the whole strap crosses the front diagonally from the upper left to the lower right."""
    points = []
    for (ay, az), (by, bz) in zip(path, path[1:]):
        points += [(ay + (by - ay) * t / 4, az + (bz - az) * t / 4) for t in range(4)]
    points.append(path[-1])
    lengths = [0.0]
    for (ay, az), (by, bz) in zip(points, points[1:]):
        lengths.append(lengths[-1] + ((by - ay) ** 2 + (bz - az) ** 2) ** 0.5)
    rings = []
    for (y, z), done in zip(points, lengths):
        x = x0 + (x1 - x0) * done / lengths[-1]
        rings.append([(x - width / 2, y * 0.95, z * 0.95), (x + width / 2, y * 0.95, z * 0.95),
                      (x + width / 2, y * 1.03, max(z * 1.03, -3.98)), (x - width / 2, y * 1.03, max(z * 1.03, -3.98))])  # fmt: skip
    p.loft("Secondary", Matrix.Identity(4), rings)


def body():
    p = Part("ContrabandCrate", SIZE, seed=851)
    shell(p, "Primary", LOW)
    # The lower half of the strap runs from the seam down to the lower right bevel, and skids.
    strap(p, [(3.9, 0.0), (3.9, -1.4), (2.6, -3.9)], 0.0, -3.6)
    feet(p, 9.6, 5.6, -4.0, 0.4)
    p.slab("Glow", flat(0, 0, -0.08), [(-4.6, -3.0), (4.6, -3.0), (4.6, 3.0), (-4.6, 3.0)], 0.1, 0.04)
    return p


def lid():
    p = Part("ContrabandCrateLid", SIZE, seed=852)
    shell(p, "Primary", HIGH)
    # The seal glows along the seam, cut by one dark strap and its lock.
    p.slab("Glow", front(3.74, 0, 0.0), [(-4.7, -0.12), (4.7, -0.12), (4.7, 0.12), (-4.7, 0.12)], 0.14, 0.03)
    # The upper half runs from the seam up to the upper left shoulder. The lock is small, so the strap still reads.
    strap(p, [(3.9, 0.0), (3.9, 1.4), (2.6, 3.6)], 0.0, 3.6)
    p.turned("Accent", (0, 3.8, 0.0), (0, 4.3, 0.0), [(0, 0.55), (0.6, 0.55), (1, 0.4)], 6)
    p.turned("Glow", (0, 4.28, 0.0), (0, 4.36, 0.0), [(0, 0.26), (1, 0.2)], 6)
    return p
