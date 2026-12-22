"""Null Lance: the Forbidden railgun. An armillary sphere, the old model of the heavens, with a hole of nothing where the earth should be.
The plates of the lance float away from its light."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part
from kit.railgun import KEEL, gun
from kit.shell import shell

GRADE = "Forbidden"
MUZZLE = (0, 23.0, 0)
GLOW = "#c79bff"
#         night iron, blackened silver, blood red, black, old brass
COLORS = ("#25232c", "#8b8a92", "#7c1f33", "#0e0d10", "#a58a4a")

SPINE = [(0, -11.6, 2.4), (0, -6, 2.7), (0, 1, 2.5), (0, 10, 2.2), (0, 23.8, 1.5)]
WIDTHS = [(1.3, 1.1), (2.4, 2.1), (2.4, 2.1), (1.6, 1.8), (0.45, 0.5)]
LOW_LINE = [*KEEL[:3], (0, 22.6, -1.5)]
LOW = [(1.2, 1.2), (2.3, 2.1), (1.6, 1.8), (0.45, 0.5)]

C = Vector((0, -19.05, 0))


def hoop(p, channel, axis, r, wide, thick=0.36, n=48):
    """A flat ring around the middle of the sphere. Its width runs along the axis."""
    axis = Vector(axis).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    m = Matrix((u, v, axis)).transposed().to_4x4()
    m.translation = C
    c = 0.07
    shape = [(r - thick, -wide / 2), (r - c, -wide / 2), (r, -wide / 2 + c), (r, wide / 2 - c), (r - c, wide / 2), (r - thick, wide / 2)]
    p.loft(channel, m, [[(math.cos(math.tau * i / n) * a, math.sin(math.tau * i / n) * a, b) for i in range(n)] for a, b in shape], caps=False)


def build():
    p = Part("ForbiddenRailgun", (10, 48, 10), seed=271)
    gun(p, 12, SPINE, WIDTHS, LOW_LINE, LOW, back=-13)
    with p.group("Four scythe blades"):
        for s in (1, -1):
            for k in (1, -1):
                shell(p, "Accent", [(s * 2.9, -1.0, k * 3.6), (s * 3.3, 5.0, k * 3.3), (s * 2.0, 16.4, k * 2.3)], [(0.5, 0.4), (0.95, 0.6), (0.12, 0.25)], (s, 0, k * 0.3), side=(0, 0, 1))
                p.turned("Hardware", (s * 1.2, 1.6, k * 2.0), (s * 3.0, 1.6, k * 3.4), [(0, 0.45), (1, 0.45)], 10)
    tilt = math.radians(23.4)
    pole = Vector((0, math.sin(tilt), math.cos(tilt)))
    with p.group("Rings of the sphere"):
        hoop(p, "Accent", (1, 0, 0), 4.92, 0.8)
        hoop(p, "Secondary", (0, 1, 0), 4.56, 0.6)
        hoop(p, "Accent", pole, 4.5, 1.1)
        hoop(p, "Secondary", (0.62, 0.55, 0.56), 4.15, 0.5)
        hoop(p, "Secondary", (-0.62, 0.55, 0.56), 4.15, 0.5)
    with p.group("Axis of the sphere"):
        p.turned("Detail", C - pole * 4.6, C + pole * 4.6, [(0, 0.12), (0.03, 0.28), (0.97, 0.28), (1, 0.12)], 10)
        p.turned("Accent", (0, -13.6, 0), (0, -12.2, 0), [(0, 1.2), (0.3, 1.9), (0.9, 2.2), (1, 1.9)], 20)
        p.turned("Accent", (0, -14.6, 0), (0, -13.4, 0), [(0, 0.7), (1, 0.9)], 12)
    with p.group("Hole of nothing"):
        p.ball("Hardware", C, 2.15, 28)
        k = Vector((0.25, 0.5, 0.82)).normalized()
        u = k.orthogonal().normalized()
        hoop(p, "Glow", k, 2.75, 0.24, 0.75)
        for a in range(3):
            d = u * math.cos(math.tau * a / 3) + k.cross(u) * math.sin(math.tau * a / 3)
            p.turned("Hardware", C + d * 2.0, C + d * 4.45, [(0, 0.16), (1, 0.16)], 8)
    with p.group("Fork that holds the sphere"):
        for s in (1, -1):
            p.bent("Primary", [(s * 2.0, -8.0, 0), (s * 3.0, -11.6, 0), (s * 4.35, -15.0, 0), (s * 4.72, -19.05, 0)], [3.0, 2.2, 1.5, 1.5], 0.56, (0, 0, 1), 0.14)
            p.turned("Detail", (s * 4.2, -19.05, 0), (s * 5.0, -19.05, 0), [(0, 0.75), (0.7, 0.75), (1, 0.45)], 12)
    return p
