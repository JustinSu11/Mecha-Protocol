"""Garage Door: the Street plate. Sixteen panels in four rows, painted over by somebody at night. A car backed into one corner."""

from mathutils import Matrix, Vector

from kit.armor import at, backing, rod, strip, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box

GRADE = "Street"
#         garage cream, galvanized rails, spray paint, shadow, bare zinc
COLORS = ("#cfc8b4", "#6b7478", "#d2543c", "#1c1e20", "#9ba1a1")


def build():
    p = Part("StreetPlate", (20, 4, 20), seed=73)
    backing(p, 9.2, 0.6)
    kicked = {(3, 0): (0.24, -0.2, 0.25), (2, 0): (0.1, -0.12, 0.05), (3, 1): (0.13, -0.05, 0.0)}
    with p.group("Sixteen panels"):
        for i in range(4):
            for k in range(4):
                x, y = -6.15 + i * 4.1, -7.05 + k * 4.75
                tilt, lean, out = kicked.get((i, k), (0, 0, 0))
                m = on(FRONT, 0.3 + out, 0, x, y) @ Matrix.Rotation(tilt, 4, "Z") @ Matrix.Rotation(lean, 4, "X")
                p.slab("Primary", m, box(-1.85, -2.15, 1.85, 2.15, 0.25), 0.8, 0.2, both=True)
                p.slab("Primary", m, box(-1.3, -1.5, 1.3, 1.5, 0.2), 0.98, 0.2)
        scars(p, on(FRONT, 1.28, 0, 2.05, -7.1), 1.0, 1.2, 4, "Detail")
        scars(p, on(FRONT, 1.28, 0, -6.15, -7.1), 1.0, 1.2, 4, "Detail")
    with p.group("Bare metal strip between the rows"):
        strip(p, [(-8.2, 0.05), (8.2, 0.05)], 0.3, 0.3, "Secondary")
    with p.group("Two rails"):
        for s in (1, -1):
            x0, x1 = sorted((s * 8.35, s * 9.9))
            p.slab("Secondary", on(FRONT, -0.4), box(x0, -9.8, x1, 9.8, 0.3), 1.7, 0.3, both=True)
            for y in (-8.4, -4.6, 0.0, 4.6, 8.4):
                p.slab("Hardware", on(FRONT, 1.25), box(s * 9.1 - 0.2, y - 0.75, s * 9.1 + 0.2, y + 0.75, 0.15), 0.1, 0.03)
    with p.group("A crown in spray paint"):
        crown = [(-6.2, 0.9), (-6.8, 5.2), (-3.7, 2.6), (-0.6, 6.4), (2.6, 2.6), (5.8, 5.4), (5.2, 0.9)]
        for i, (a, b) in enumerate(zip(crown, crown[1:] + crown[:1])):
            line = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
            wide = FRONT.to_3x3() @ Vector((-line.y, line.x, 0))
            p.bent("Accent", [at(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 1.28 + (i * 3 % 7) * 0.02) for t in (-0.03, 0.5, 1.03)], [0.75, 0.85, 0.75], 0.16, wide, 0.05)
        for x, y in ((-6.8, 5.9), (-0.6, 7.2), (5.8, 6.1)):
            p.turned("Accent", at(x, y, 1.2), at(x, y, 1.42), [(0, 0.75), (0.7, 0.75), (1, 0.65)], 16)
        # It ran before it dried.
        for x, y0, y1 in ((-4.6, 0.7, -1.3), (-1.4, 0.7, -2.5), (0.6, 0.7, -0.9), (3.8, 0.7, -1.9)):
            tube(p, "Accent", [(x, y0, 1.32), (x, (y0 + y1) / 2, 1.34), (x, y1, 1.34)], [0.16, 0.13, 0.22], 8, 0.5, (1, 0, 0))
    with p.group("Handle and lock"):
        p.slab("Secondary", on(FRONT, 0.8), box(-3.3, -5.6, -0.8, -3.8, 0.3), 0.65, 0.08)
        rod(p, "Secondary", (-3.0, -4.7, 1.62), (-1.1, -4.7, 1.62), 0.24)
        p.turned("Secondary", at(-2.05, -8.0, 1.2), at(-2.05, -8.0, 1.7), [(0, 0.75), (0.6, 0.75), (1, 0.55)], 16)
        p.slab("Hardware", on(FRONT, 1.68), box(-2.13, -8.3, -1.97, -7.7), 0.08, 0.02)
    return p
