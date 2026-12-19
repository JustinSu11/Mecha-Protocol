"""Overwatch: the Military railgun. Repeater style, so short rails and a row of capacitors along the side."""

from kit.kit import Part, bite, box, frame

GRADE = "Military"


def build():
    p = Part("MilitaryRailgun", (10, 48, 10), seed=5)
    right = lambda x, y=0, z=0: frame((x, y, z), (0, 1, 0), (0, 0, 1))
    left = lambda x, y=0, z=0: frame((x, y, z), (0, -1, 0), (0, 0, 1))
    top = lambda z, y=0, x=0: frame((x, y, z), (1, 0, 0), (0, 1, 0))
    bottom = lambda z, y=0, x=0: frame((x, y, z), (-1, 0, 0), (0, 1, 0))
    front = lambda y, x=0, z=0: frame((x, y, z), (-1, 0, 0), (0, 0, 1))

    # Inner frame: one long spine, seen between the armor.
    spine = [(-21.5, -2.4), (3.5, -2.4), (5.5, -1.6), (5.5, 1.6), (3.5, 2.4), (-21.5, 2.4), (-23, 1), (-23, -1)]
    p.slab("Secondary", right(-2.0), spine, 4.0, 0.3, both=True)

    # The bearing on the left that carries the gun.
    p.mount(-5.0, -2.7)
    p.ring_of_bolts(left(-3.02), 4.2, 10, 0, 0.26, turn=0.31)
    p.slab("Primary", left(-2.35), p.chipped(box(-5.0, -4.6, 10.5, 4.6, 2.0), 2), 0.67, 0.27)
    p.patch("Secondary", left(-3.02), 7.4, 1.9, 2.6, 1.7, 0.06)

    # The cheek on the right, with the clutch on the same axis.
    p.slab("Primary", right(2.35), p.chipped(box(-3.1, -4.5, 5.0, 4.5, 1.6), 1), 0.67, 0.27)
    p.clutch(2.95, 4.75)
    for y, z in ((-2.5, 3.2), (-2.5, -3.2), (4.2, 2.6), (4.2, -2.6)):
        p.bolt(right(3.02), y, z, 0, 0.26)

    # Roof and belly armor, in separate plates with a gap that shows the frame.
    for y0, y1 in ((-21, -11.2), (-10.8, 0.2)):
        roof = [(-2.9, y0), (2.9, y0), (2.9, y1 - 1.2), (1.7, y1), (-1.7, y1), (-2.9, y1 - 1.2)]
        roof = bite(roof, 1, 0.5, 2.4, 0.5)
        p.armor("Primary", top(2.3), roof, 1.15, layer="Primary", chips=2)
        p.armor("Primary", bottom(-2.3), roof, 1.15, chips=1)
    p.vent(top(3.75, -16.5), 2.6, 4.6, 6)
    p.fins("Hardware", top(3.75, -5.6), 2.6, 0.75, 5.2, 9)

    # The row of capacitors: five cells in a cage on the right, the part that tells this gun from the others.
    cage = box(-20.3, -0.45, -3.3, 0.45, 0.2)
    for z in (-3.35, 3.35):
        p.slab("Accent", right(1.9, 0, z), cage, 2.7, 0.12)
    for i in range(5):
        y = -18.4 + i * 3.3
        cell = [(0, 1.0), (0.03, 1.35), (0.16, 1.35), (0.18, 1.1), (0.22, 1.1), (0.24, 1.42), (0.42, 1.42), (0.44, 0.95)]
        cell += [(0.56, 0.95), (0.58, 1.42), (0.76, 1.42), (0.78, 1.1), (0.82, 1.1), (0.84, 1.35), (0.97, 1.35), (1, 1.0)]
        p.turned("Hardware", (3.35, y, -2.95), (3.35, y, 2.95), cell, 20)
        p.caged_glow((3.35, y, -0.36), (3.35, y, 0.36), 1.36, 14)
        p.turned("Detail", (3.35, y, 3.8), (3.35, y, 4.35), [(0, 0.7), (0.5, 0.7), (0.6, 0.45), (1, 0.4)], 10)
        for z in (-3.35, 3.35):
            p.bolt(right(4.6, y, z), 0, 0, 0, 0.26)
    for i in range(6):
        y = -20.05 + i * 3.3
        p.slab("Secondary", right(2.0, y), box(-0.22, -3.0, 0.22, 3.0), 2.3, 0.08)
    # One bus hose per cell, from its cap to the roof.
    for i in range(5):
        y = -18.4 + i * 3.3
        p.hose([(3.35, y, 4.3), (3.3, y + 0.2, 4.75), (2.6, y + 0.5, 4.6), (2.2, y + 0.6, 3.7)], 0.16)

    # Breech block at the back.
    back = [(-2.6, -3.6), (2.6, -3.6), (3.4, -2.4), (3.4, 2.4), (2.6, 3.6), (-2.6, 3.6), (-3.4, 2.4), (-3.4, -2.4)]
    p.slab("Primary", frame((0, -20.6, 0), (1, 0, 0), (0, 0, 1)), back, 2.2, 0.35)
    p.turned("Hardware", (0, -22.6, 0), (0, -24, 0), [(0, 2.0), (0.2, 2.1), (0.5, 2.1), (0.6, 1.6), (0.9, 1.6), (1, 1.3)], 24)
    p.patch("Hardware", left(-3.4), 21.7, 0.4, 1.5, 2.4, 0.08, welded=True)
    p.ring_of_bolts(frame((0, -22.8, 0), (1, 0, 0), (0, 0, 1)), 2.75, 8, 0, 0.28)

    # Two short rails. Nothing crosses the gap between them, so the fork shows from far away.
    for s in (1, -1):
        place = right(-1.5)
        rail = [(1, 1.35), (22.6, 1.35), (24, 1.75), (24, 2.35), (22.2, 3.1), (9, 3.4), (6, 4.2), (3.2, 4.2), (2.4, 3.6), (1, 3.6)]
        rail = rail if s > 0 else [(y, -z) for y, z in reversed(rail)]
        p.slab("Secondary", place, rail, 3.0, 0.2, both=True)
        strip = [(4, 1.1 * s), (22.4, 1.1 * s), (22.4, 1.5 * s), (4, 1.5 * s)]
        strip = strip if s > 0 else list(reversed(strip))
        p.slab("Hardware", right(-0.8), strip, 1.6, 0.08, both=True)
        shell = [(-1.9, 6.6), (1.9, 6.6), (1.9, 12.4), (1.4, 13.2), (-1.4, 13.2), (-1.9, 12.4)]
        out = top if s > 0 else bottom
        p.armor("Primary", out(3.3 * s), shell, 0.8, chips=1)
        # The rails heat up, so they carry cooling fins between the yokes and a steel shoe at the muzzle.
        p.fins("Hardware", out(2.95 * s, 17.4), 2.2, 0.75, 3.4, 8)
        shoe = [(20.9, 1.95), (23.2, 1.95), (23.7, 2.2), (22.6, 3.3), (20.9, 3.3)]
        shoe = shoe if s > 0 else [(y, -z) for y, z in reversed(shoe)]
        for x in (-1.85, 1.35):
            p.slab("Primary", right(x), shoe, 0.5, 0.1, both=True)
        for y in (21.5, 22.4):
            p.rivet(right(1.85), y, 2.5 * s, 0)
            p.rivet(left(-1.85), -y, 2.5 * s, 0)
        # Each rail has its own clamps: two jaws beside it and a bridge over its back.
        for y in (14.9, 20.0):
            for side in (right, left):
                f = y if side is right else -y
                jaw = [(f - 0.8, 1.45), (f + 0.8, 1.45), (f + 0.8, 3.3), (f + 0.45, 3.95), (f - 0.45, 3.95), (f - 0.8, 3.3)]
                jaw = jaw if s > 0 else [(u, -z) for u, z in reversed(jaw)]
                place = side(1.45 if side is right else -1.45)
                p.slab("Accent", place, jaw, 0.95, 0.16)
                p.bolt(place, f, 2.65 * s, 0.95, 0.3)
            p.slab("Accent", out(3.0 * s, y), box(-1.6, -0.6, 1.6, 0.6, 0.2), 1.1, 0.16)

    # Recoil cylinders beside the rails.
    for x in (-3.15, 3.15):
        for z in (-2.2, 2.2):
            p.piston((x, 5.2, z), (x, 14.4, z), 0.6)
            p.slab("Hardware", right(x - 0.95 if x > 0 else x - 0.4), box(14.2, z - 0.5, 15.6, z + 0.5, 0.18), 1.35, 0.1, both=True)
    p.slab("Primary", front(4.4), box(-3.9, -3.9, 3.9, 3.9, 1.3), 1.2, 0.25)

    # Power cables along the left side.
    for k in range(3):
        z = -2.9 - k * 0.0 + k * 0.55
        p.hose([(-2.2, -21, z + 1), (-3.0, -18, z), (-3.1, -14, z - 0.2), (-2.3, -10.5, z + 0.3)], 0.2)

    # Small lights.
    for y in (-19.4, -12.2):
        p.turned("Glow", (0, y, 3.7), (0, y, 4.1), [(0, 0.36), (0.6, 0.36), (1, 0.22)], 10)
    return p
