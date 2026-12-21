"""Rustbox: a salvage chest welded together from yard scrap. Bulging oxide hull, roll bars over the lid and one huge hasp."""

from mathutils import Matrix, Vector

from kit.crate import cap, corner, eight, flat, front, grab, pins, side, strap, stripes, tub
from kit.kit import Part, box, frame

SIZE = (13, 9.4, 9.4)
LOOK = ("#a5481f", "#d8b37a", "#f2a51f", "#8fe6ff", "#23272c", "#8d9196")
OPEN = ("turn", (0, -4.05, 0.3), (1, 0, 0), 78)

RIM = eight(5.75, 3.85, 1.4)


def body():
    p = Part("Rustbox", SIZE, seed=11)
    tub(p, "Primary", [(-3.9, eight(5.0, 3.2, 1.2)), (-2.5, RIM), (-0.1, RIM)], 0.75, -1.5)
    p.band("Hardware", flat(), RIM, -0.12, 0.8, -0.55, 0.62)
    # Light: the floor, and a strip below the rim that shows through the seam.
    p.slab("Glow", flat(0, 0, -1.55), eight(4.9, 3.0, 1.0), 0.35, 0.05)
    p.band("Glow", flat(), RIM, 0.3, 0.6, 0.02, 0.26)
    for x in (-3.1, 0, 3.1):
        p.slab("Hardware", flat(x, 0, -1.3), box(-0.22, -3.1, 0.22, 3.1), 0.4, 0.08)
    # Skids.
    for x in (-3.5, 3.5):
        p.slab("Hardware", frame((x - 0.8, 0, -4.7), (0, 1, 0), (0, 0, 1)), [(-3.3, 0), (3.3, 0), (4.0, 0.75), (3.6, 1.15), (-3.6, 1.15), (-4.0, 0.75)], 1.6, 0.14, both=True)
    # Boots on the four corners.
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = corner(sx * 5.05, sy * 3.15, 0)
            p.slab("Hardware", c, [(-1.15, -2.75), (1.15, -2.75), (1.3, -2.2), (1.3, -0.75), (0.85, -0.35), (-0.85, -0.35), (-1.3, -0.75), (-1.3, -2.2)], 0.55, 0.16)
            for z in (-2.3, -1.0):
                p.bolt(c, 0, z, 0.55, 0.26)
            foot = frame((sx * 4.55, sy * 2.7, -3.9), (-sy, sx, 0), (sx * 0.55, sy * 0.55, 1.4))
            p.slab("Hardware", foot, box(-1.0, 0.1, 1.0, 1.5, 0.2), 0.45, 0.12)
    # Front: a bolted cream sheet on the left, louvers and a gauge on the right, hazard paint on the lower skirt.
    p.slab("Secondary", front(3.85, -3.0, -1.55), p.chipped(box(-1.35, -0.85, 1.35, 0.85, 0.2), 2, 0.5), 0.2, 0.07)
    p.rivets(front(3.85, -3.0, -1.55), [Vector(a) for a in box(-1.15, -0.65, 1.15, 0.65)], 0.2, 0.75)
    p.vent(front(3.85, 3.05, -1.55), 2.5, 1.7, 5)
    skirt = frame((0, 3.2, -3.9), (-1, 0, 0), (0, 0.65, 1.4))
    p.slab("Secondary", skirt @ Matrix.Translation((0, 0.75, 0)), box(-3.6, -0.5, 3.6, 0.5, 0.12), 0.12, 0.04)
    stripes(p, "Hardware", skirt @ Matrix.Translation((0, 0.75, 0.12)), 7.0, 0.86, 9)
    # The keeper that the hasp bites into.
    p.slab("Hardware", front(3.85, 0, -1.9), box(-1.5, -1.1, 1.5, 0.9, 0.3), 0.45, 0.14)
    for x in (-1.1, 1.1):
        p.bolt(front(4.3, x, -2.65), 0, 0, 0, 0.24)
    # Sides: handles, a welded patch and a fuel line.
    for x in (-5.75, 5.75):
        grab(p, side(x, 0, -1.15), 3.0, 0.62, 0.2)
        p.patch("Secondary", side(x, 0, -1.95), 0.2, 0, 2.6, 0.9, 0.05, welded=True)
    p.patch("Secondary", frame((0, -3.85, -1.6), (1, 0, 0), (0, 0, 1)), 1.8, 0, 3.0, 1.6, 0.06, welded=True)
    pins(p, 0.3, -4.05, [(-4.4, -2.4), (2.4, 4.4)])
    for x in (-3.4, 3.4):
        p.slab("Hardware", frame((x, -3.85, -0.5), (1, 0, 0), (0, 0, 1)), box(-0.9, -0.9, 0.9, 0.6, 0.2), 0.35, 0.1)
    return p


def lid():
    p = Part("RustboxLid", SIZE, seed=12)
    M = Matrix.Translation
    cap(p, "Primary", [(0.42, RIM), (1.55, RIM), (2.75, eight(4.75, 2.95, 1.0)), (2.95, eight(4.5, 2.7, 0.9))], 0.75, 1.7)
    p.band("Hardware", flat(), RIM, -0.12, 0.8, 0.4, 0.5)
    # Roll bars over the lid.
    path = [(3.85, 0.75), (3.85, 1.58), (2.85, 2.95), (-2.85, 2.95), (-3.85, 1.58), (-3.85, 0.75)]
    for x in (-3.15, 3.15):
        strap(p, "Hardware", x, 1.25, path, 0.42, 0.12)
        strap(p, "Accent", x, 0.62, path, 0.55, 0.08)
        for y in (-2.1, 2.1):
            p.bolt(flat(x, y, 3.5), 0, 0, 0, 0.26)
    # The top sheet between them, riveted on, with one corner torn.
    p.armor("Secondary", flat(0, 0, 2.93), [(-2.3, -2.3), (2.3, -2.3), (2.3, 1.2), (1.3, 2.3), (-2.3, 2.3)], 0.3, None, "Primary", chips=3)
    # Repairs on the slopes, each from another sheet.
    p.patch("Secondary", frame((-0.5, 3.4, 2.15), (-1, 0, 0), (0, -0.9, 1.2)), 1.0, 0, 1.7, 0.95, 0.08)
    for s, turn in ((1, 0.1), (-1, -0.12)):
        p.patch("Secondary" if s > 0 else "Hardware", frame((s * 5.25, 0, 2.15), (0, s, 0), (-s * 1.0, 0, 1.2)), 0.3, 0, 2.6, 1.0, turn)
    grab(p, flat(0, 0, 3.2), 3.0, 1.05, 0.26)
    # The hasp: a cast block over the seam with two status lights.
    h = front(3.85, 0, 0)
    p.slab("Hardware", h, [(-1.75, -0.9), (-1.2, -1.75), (1.2, -1.75), (1.75, -0.9), (1.75, 1.0), (1.3, 1.6), (-1.3, 1.6), (-1.75, 1.0)], 0.62, 0.18)
    p.slab("Accent", h, box(-1.05, -1.35, 1.05, 1.2, 0.35), 0.82, 0.14)
    for x in (-1.4, 1.4):
        p.slab("Glow", h, box(x - 0.17, -0.6, x + 0.17, 0.8, 0.06), 0.72, 0.05)
    c = h @ M((0, 0, 0.8))
    p.turned("Hardware", c @ Vector((0, 0, -0.05)), c @ Vector((0, 0, 0.4)), [(0, 0.85), (0.4, 0.85), (0.5, 0.72), (0.8, 0.72), (1, 0.6)], 24)
    p.slab("Detail", c @ M((0, 0, 0.36)), box(-0.62, -0.14, 0.62, 0.14, 0.05), 0.22, 0.05)
    p.slab("Detail", c @ M((0, 0, 0.36)), box(-0.14, -0.62, 0.14, 0.62, 0.05), 0.2, 0.05)
    pins(p, 0.3, -4.05, [(-2.2, 2.2)])
    p.slab("Hardware", frame((0, -3.85, 1.0), (1, 0, 0), (0, 0, 1)), box(-2.0, -0.55, 2.0, 0.5, 0.2), 0.3, 0.1)
    return p
