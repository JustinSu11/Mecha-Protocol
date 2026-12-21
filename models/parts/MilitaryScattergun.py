"""Trench Broom: the Military scattergun. A trench: a slotted jacket that narrows to the muzzle, barbed wire wound around it, and
timber planks and sandbags at the back."""

from mathutils import Vector

from kit.blend import FLAT, coil, core, scars, shells, side_mount, slots, spot, tangent, turn
from kit.kit import Part, box
from kit.weapon import collar, cross, front, top, tube

GRADE = "Military"
MUZZLE = (0, 12, 0)
GLOW = "#ffe3a0"
#         olive drab, timber, sandbag canvas, black, bare steel
COLORS = ("#4f5638", "#6d4b30", "#a3936c", "#1a1b19", "#8a8d8b")


def build():
    p = Part("MilitaryScattergun", (12, 24, 10), seed=137)
    with p.group("Black core with the light strip"):
        core(p, -10.8, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.6, -1.1, 0.4))
        p.slab("Accent", top(4.28), box(-0.35, 1.2, 0.35, 2.6, 0.05), 0.12, 0.04)
        scars(p, top(4.31), 1.3, 2.8, 7, "Detail")
    with p.group("Shared weapon mount"):
        side_mount(p, "Detail")
    with p.group("Slotted jacket that narrows"):
        p.turned("Hardware", (0, 3.0, 0), (0, 9.6, 0), [(0, 2.7), (1, 1.9)], 20)
        tube(p, "Primary", [(3.0, 3.6, 3.6), (3.4, 3.9, 3.9), (4.6, 3.8, 3.8), (4.6, 2.6, 2.6)], sides=12)
        tube(p, "Primary", [(9.3, 2.2, 2.2), (9.3, 2.95, 2.95), (11.2, 2.75, 2.75), (12, 2.6, 2.6), (12, 2.15, 2.15), (9.9, 2.1, 2.1)], sides=12)
        for i in range(12):
            a = turn(i + 0.5, 12)
            p.bent("Primary", [spot(a, 3.5, 4.4), spot(a, 3.2, 6.8), spot(a, 2.72, 9.5)], [1.15, 1.0, 0.85], 0.36, tangent(a), 0.08)
        collar(p, "Primary", 6.6, 7.4, 3.1, 3.1, 0.3, sides=12)
        collar(p, "Accent", 10.4, 11.0, 2.75, 2.75, 0.22, sides=12)
        p.slab("Hardware", front(11.3, 0, 2.6), box(-0.25, -0.2, 0.25, 1.0), 0.5, 0.06)
    with p.group("Eight bores"):
        for i in range(8):
            c = spot(turn(i, 8), 1.42, 9.4) if i < 7 else Vector((0, 9.4, 0))
            c = spot(turn(i, 7), 1.42, 9.4) if i < 7 else c
            p.turned("Detail", c, c + Vector((0, 1.9, 0)), [(0, 0.6), (0.9, 0.6), (1, 0.52), (1, 0.38), (0.3, 0.36), (0.3, 0.03)], 12)
    with p.group("Barbed wire"):
        coil(p, "Detail", 4.9, 9.0, 3.95, 3, 0.13)
        for i in range(15):
            a, y = turn(i, 5, 0.3), 4.9 + 4.1 * (i + 0.24) / 15
            c, d, s = spot(a, 3.95, y), spot(a, 1, 0), tangent(a)
            for way in (d + Vector((0, 0.9, 0)) + s * 0.4, d * 0.6 - Vector((0, 0.9, 0)) - s * 0.4):
                p.turned("Detail", c - way.normalized() * 0.5, c + way.normalized() * 0.68, [(0, 0.09), (0.7, 0.09), (1, 0.02)], 5)
            p.turned("Detail", c - s * 0.24, c + s * 0.24, [(0, 0.21), (1, 0.21)], 6)
        for i in range(4):
            a = turn(i, 4, 0.5)
            p.turned("Secondary", spot(a, 2.9, 5.6 if i % 2 else 8.2), spot(a, 4.25, 5.6 if i % 2 else 8.2), [(0, 0.3), (1, 0.26)], 6)
    with p.group("Timber planks"):
        for k in range(4):
            z = 3.55 - k * 2.35
            long = (-10.9, -11.4, -10.6, -11.2)[k]
            for s in (-1, 1):
                x = sorted((s * 2.9, s * 3.75))
                p.loft("Secondary", FLAT, [[(a, y, b) for a, b in box(x[0], z - 1.05, x[1], z + 1.05, 0.18)] for y in (long, -4.9)])
        for y in (-9.7, -6.2):
            for s in (-1, 1):
                x = sorted((s * 3.6, s * 4.3))
                p.loft("Primary", FLAT, [[(a, b, z) for a, b in box(x[0], y - 0.45, x[1], y + 0.45, 0.1)] for z in (-4.7, 4.7)])
    with p.group("Sandbags"):
        for y, z, w in ((-6.6, 3.3, 3.0), (-9.3, 3.3, 3.0), (-6.6, -3.3, 3.0), (-9.3, -3.3, 3.0)):
            rings = []
            for x, k in ((-w, 0.5), (-w + 0.35, 0.86), (-w * 0.45, 1.0), (w * 0.45, 0.96), (w - 0.35, 0.86), (w, 0.5)):
                rings.append([(x, y + a * k, z + b * k) for a, b in box(-1.35, -1.25, 1.35, 1.25, 0.65)])
            p.loft("Accent", FLAT, rings)
        p.slab("Hardware", cross(-10.6), box(-2.2, -2.0, 2.2, 2.0, 0.6), 1.0, 0.2)
        p.slab("Glow", cross(-11.4), box(-1.2, -0.35, 1.2, 0.35, 0.1), 0.25, 0.05)
    return p
