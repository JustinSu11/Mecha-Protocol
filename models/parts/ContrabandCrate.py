"""Contraband Crate: an armored courier pod. A swept teal shell with one heavy diagonal strap and a glowing seal on its seam."""

from mathutils import Matrix

from kit.crate import feet, flat, front, mirrored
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


def body():
    p = Part("ContrabandCrate", SIZE, seed=851)
    shell(p, "Primary", LOW)
    # The lower half of the strap, and skids.
    p.slab("Secondary", front(3.7, 0, 0), mirrored([(-0.2, -0.05), (1.3, -0.05), (2.8, -1.25), (1.3, -1.25)]), 0.35, 0.08)
    feet(p, 9.6, 5.6, -4.0, 0.4)
    p.slab("Glow", flat(0, 0, -0.08), [(-4.6, -3.0), (4.6, -3.0), (4.6, 3.0), (-4.6, 3.0)], 0.1, 0.04)
    return p


def lid():
    p = Part("ContrabandCrateLid", SIZE, seed=852)
    shell(p, "Primary", HIGH)
    # The seal glows along the seam, cut by one dark strap and its lock.
    p.slab("Glow", front(3.74, 0, 0.0), [(-4.7, -0.12), (4.7, -0.12), (4.7, 0.12), (-4.7, 0.12)], 0.14, 0.03)
    p.slab("Secondary", front(3.7, 0, 0), mirrored([(-0.3, 0.05), (1.2, 0.05), (-0.3, 1.25), (-1.8, 1.25)]), 0.35, 0.08)
    p.turned("Accent", (0, 3.7, 0.0), (0, 4.4, 0.0), [(0, 0.85), (0.6, 0.85), (1, 0.6)], 6)
    p.turned("Glow", (0, 4.4, 0.0), (0, 4.5, 0.0), [(0, 0.4), (1, 0.3)], 6)
    return p
