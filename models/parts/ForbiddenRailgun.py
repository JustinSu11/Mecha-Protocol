"""Null Lance: the Forbidden railgun. An armillary sphere, the old model of the heavens, with a hole of nothing where the earth
should be. Its pointer runs forward as the two blades of the lance."""

import math

from mathutils import Matrix, Vector

from kit.blend import core, shells, side_mount, slots
from kit.kit import Part, box
from kit.railgun import rails
from kit.weapon import SIDES, flip, out, right

GRADE = "Forbidden"
MUZZLE = (0, 23.0, 0)
GLOW = "#a14dff"
#         night iron, blackened silver, old brass, black, blood red
COLORS = ("#2a2833", "#85848c", "#94763a", "#0e0d10", "#7a1f2b")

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
    with p.group("Black core with the light strip"):
        core(p, -12.6, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-11.8, 1.6, 2.0), (-10.6, 2.0, 2.6), (-5.4, 2.25, 3.9), (3.8, 2.25, 4.2), (6.4, 1.9, 3.0)])
        slots(p, 4.07, (0.6, 1.9), 1.0)
    with p.group("Shared weapon mount"):
        side_mount(p, side=5.0, inner=2.35)
    with p.group("Two blades of the lance"):
        rails(p, "Secondary", [(3.6, 1.25), (22.6, 1.25), (24, 1.5), (18.8, 3.3), (8.0, 3.9), (3.6, 3.9)], 1.0, y1=21.8)
        for s in (1, -1):
            for side, sg in SIDES:
                for i in range(12):
                    y, long = 9.6 + 0.8 * i, (0.85 if i % 3 == 0 else 0.45)
                    p.slab("Hardware", side(0.98 * sg), flip([(a * sg, b) for a, b in box(y - 0.08, 1.9, y + 0.08, 1.9 + long)][:: sg], s), 0.09, 0.02)
    with p.group("Dark cheeks of the blades"):
        for s in (1, -1):
            for x in (-1.75, 0.95):
                p.slab("Primary", right(x), flip([(4.4, 1.5), (8.2, 1.5), (10.4, 2.4), (13.0, 3.0), (9.0, 4.5), (4.4, 4.5)], s), 0.8, 0.18, both=True)
            p.slab("Accent", out(s)(3.8 * s, 6.8), box(-1.5, -0.6, 1.5, 0.6, 0.2), 0.75, 0.12)
    tilt = math.radians(23.4)
    pole = Vector((0, math.sin(tilt), math.cos(tilt)))
    with p.group("Rings of the sphere"):
        hoop(p, "Accent", (1, 0, 0), 4.92, 0.8)
        hoop(p, "Secondary", (0, 1, 0), 4.56, 0.6)
        hoop(p, "Accent", pole, 4.5, 1.1)
        hoop(p, "Secondary", (0.62, 0.55, 0.56), 4.15, 0.5)
        hoop(p, "Secondary", (-0.62, 0.55, 0.56), 4.15, 0.5)
        m = Matrix.Translation(C) @ Matrix.Rotation(-tilt, 4, "X")
        for i in range(24):
            q = m @ Matrix.Rotation(math.tau * i / 24, 4, "Z") @ Matrix.Translation((4.47, 0, 0))
            p.slab("Hardware", q, box(-0.02, -0.07, 0.1, 0.07), 0.45 if i % 2 else 0.3, 0.02)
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
