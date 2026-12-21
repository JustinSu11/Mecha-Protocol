"""Shrapnel Storm: the Cataclysm scattergun. An early jet engine that blew up and still runs: eight combustion cans turn around the
barrel as its drum, one of them has burst, and the exhaust petals are torn open around a glowing flame holder."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, box
from kit.scattergun import pivot, spine
from kit.weapon import SIDES, bottom, collar, cross, front, top, tube

GRADE = "Cataclysm"
GLOW = "#ff5a1c"
#         heat-stained casing, bare nickel, red cowling, soot, copper pipe
COLORS = ("#65564a", "#7d8488", "#85291f", "#19181b", "#a87646")

CANS, RING, CAN = 8, 3.58, 1.22
BURST = 1  # the can that blew open


def spot(a, r, y):
    return Vector((math.cos(a) * r, y, math.sin(a) * r))


def tangent(a):
    return Vector((-math.sin(a), 0, math.cos(a)))


def circle(r, y, n):
    return [spot(math.tau * i / n, r, y) for i in range(n)]


def flange(p, a, r, y, size, bolts):
    """The bolted ring where two pieces of a can meet."""
    c = spot(a, r, y)
    p.turned("Secondary", c - Vector((0, 0.17, 0)), c + Vector((0, 0.17, 0)), [(0, size * 0.93), (0.15, size), (0.42, size), (0.5, size * 0.95), (0.58, size), (0.85, size), (1, size * 0.93)], 24)
    for i in range(bolts):
        b = math.tau * i / bolts
        p.rivet(front(y + 0.15, c.x, c.z), math.cos(b) * size * 0.9, math.sin(b) * size * 0.9, 0, 0.085)


def can(p, i):
    a = math.tau * (i + 0.5) / CANS
    at = lambda y: spot(a, RING, y)
    # Neck, body and the black dome with the burner in its middle.
    p.turned("Primary", at(3.0), at(4.35), [(0, 0.72), (0.5, 0.78), (1, 0.98)], 24)
    flange(p, a, RING, 3.2, 0.95, 8)
    flange(p, a, RING, 4.4, CAN + 0.08, 10)
    if i != BURST:
        p.turned("Primary", at(4.4), at(7.35), [(0, CAN - 0.06), (0.36, CAN - 0.06), (0.37, CAN), (0.42, CAN), (0.43, CAN - 0.06), (1, CAN - 0.06)], 28)
        strap = [at(6.55) + Vector((math.cos(x), 0, math.sin(x))) * (CAN - 0.01) for x in [math.tau * k / 20 for k in range(20)]]
        p.loop("Detail", strap, 0.07, 5)
    else:
        # What is left of the burst one: a hot liner full of holes, and strips of casing peeled back from it.
        p.turned("Glow", at(4.4), at(7.4), [(0, 0.8), (1, 0.8)], 20)
        for y in (4.75, 5.25, 5.75, 6.25, 6.75, 7.2):
            p.turned("Hardware", at(y - 0.13), at(y + 0.13), [(0, 0.86), (0.3, 0.93), (0.7, 0.93), (1, 0.86)], 20)
        for k in range(8):
            x = math.tau * k / 8 + a
            d, side = Vector((math.cos(x), 0, math.sin(x))), Vector((-math.sin(x), 0, math.cos(x)))
            p.bent("Hardware", [at(4.4) + d * 0.9, at(7.4) + d * 0.9], [0.2, 0.2], 0.12, side)
            out = d.dot(spot(a, 1, 0))
            if out < 0.2:
                p.bent("Primary", [at(4.4) + d * 1.12, at(7.35) + d * 1.12], [0.95, 0.95], 0.14, side)
                continue
            for y0, way, long in ((4.45, 1, 1.35), (7.3, -1, 1.1)):
                reach = p.random.uniform(0.75, 1.15) * out
                path = [at(y0) + d * 1.12, at(y0 + way * long * 0.45) + d * 1.2, at(y0 + way * long * 0.8) + d * (1.2 + reach * 0.35), at(y0 + way * long) + d * (1.2 + reach * 0.75)]
                path = [Vector((max(min(v.x, 5.7), -5.7), v.y, max(min(v.z, 4.9), -4.9))) for v in path]
                p.bent("Primary", path, [0.95, 0.9, 0.62, 0.12], 0.14, side)
    flange(p, a, RING, 7.45, CAN + 0.08, 10)
    dome = [(math.sin(t) , math.cos(t) * (CAN - 0.05)) for t in [math.pi / 2 * k / 7 for k in range(7)]]
    p.turned("Hardware", at(7.55), at(8.5), dome + [(1, 0.2)], 28)
    p.turned("Detail", at(8.4), at(9.1), [(0, 0.34), (0.25, 0.34), (0.3, 0.22), (0.55, 0.22), (0.6, 0.3), (0.85, 0.3), (1, 0.18)], 12)
    # The pigtail from the burner to the fuel ring.
    s = tangent(a)
    p.horn("Detail", [at(8.85), at(8.95) + s * 0.55, spot(a, RING - 0.45, 8.9) + s * 0.75, spot(a, 2.62, 8.75) + s * 0.3], [0.09], 6)


def build():
    p = Part("CataclysmScattergun", (12, 24, 10), seed=163)
    spine(p, [(-6.0, -3.0), (3.0, -3.2), (3.0, 3.2), (-6.0, 3.0)])

    with p.group("Shared weapon mount and cheeks"):
        torn = [(-4.6, -3.4), (-2.8, -4.7), (2.2, -4.7), (3.0, -3.6), (3.0, 3.2), (1.8, 4.6), (-3.4, 4.6), (-4.6, 3.0)]
        pivot(p, [(-a, b) for a, b in reversed(torn)], torn, chips=(3, 3))
        # The cheeks are doubled at the corners, with a gap between the plates where the shock runs out.
        for side, sign in SIDES:
            for corner in ([(-4.2, 0.9), (-4.2, 2.8), (-3.1, 4.2), (-0.7, 4.2), (-1.0, 3.3), (-3.0, 2.0)], [(1.5, -4.3), (2.65, -3.4), (2.65, -1.2), (1.8, -2.4), (0.6, -3.3), (0.6, -4.3)], [(-4.2, -3.2), (-2.6, -4.3), (-0.6, -4.3), (-1.0, -3.3), (-3.0, -2.0), (-4.2, -1.0)], [(0.8, 3.3), (1.9, 2.4), (2.65, 1.4), (2.65, 3.0), (1.6, 4.2), (0.6, 4.2)]):
                shape = corner if sign > 0 else [(-a, b) for a, b in reversed(corner)]
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1]))
                shape = shape if area > 0 else list(reversed(shape))
                p.slab("Secondary", side(sign * 3.9), shape, 0.42, 0.12)
                p.band("Accent", side(sign * 3.9), shape, 0.14, 0.34, 0.42, 0.08)
                mid = sum((Vector(v) for v in shape), Vector((0, 0))) / len(shape)
                p.rivet(side(sign * 3.9), mid.x, mid.y, 0.42, 0.16)
        for place, plate in ((top(3.0), box(-3.2, -4.4, 3.2, 2.7, 1.0)), (bottom(-3.0), box(-3.2, -4.4, 3.2, 2.7, 1.0))):
            p.armor("Primary", place, plate, 0.9, layer="Primary", chips=3)
        p.patch("Secondary", top(4.2), 0.9, -2.2, 2.2, 1.7, 0.3, welded=True)
        for y in (-0.4, 1.5):
            p.slab("Accent", top(4.15, y), box(-3.0, -0.28, 3.0, 0.28, 0.12), 0.35, 0.08)
            for x in (-2.5, 2.5):
                p.bolt(top(4.45, y), x, 0, 0, 0.2)

    with p.group("Intake cowl, 22 fan blades (one gone, two snapped)"):
        tube(p, "Accent", [(-9.6, 4.35, 4.35), (-11.2, 4.72, 4.72), (-11.8, 4.68, 4.68), (-12, 4.42, 4.42), (-11.75, 4.16, 4.16), (-10.9, 4.06, 4.06), (-9.7, 4.06, 4.06)], 0, sides=56)
        collar(p, "Secondary", -10.0, -9.45, 4.35, 4.35, 0.4, sides=48)
        for i in range(24):
            p.rivet(cross(-10.0), math.cos(math.tau * i / 24) * 4.55, math.sin(math.tau * i / 24) * 4.55, 0, 0.13)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            p.bent("Secondary", [spot(a, 4.5, -10.0), spot(a, 4.78, -10.9), spot(a, 4.78, -11.5)], [0.7, 0.55, 0.4], 0.2, tangent(a))
        for i in range(22):
            if i == 5:
                continue
            a = math.tau * i / 22
            s, back = tangent(a), Vector((0, -1, 0))
            long = {6: 0.45, 13: 0.7}.get(i, 1.0)
            path, wide, widths = [], [], []
            for k in range(5):
                t = k / 4 * long
                twist = 0.45 + 0.75 * t
                path.append(spot(a, 1.15 + 2.85 * t, -10.75 + 0.15 * t))
                wide.append(back * math.cos(twist) + s * math.sin(twist))
                widths.append(1.05 + 0.45 * t if k < 4 or long == 1 else 0.5)
            p.bent("Secondary", path, widths, 0.13, wide, 0.05)
        p.turned("Hardware", (0, -9.6, 0), (0, -11.75, 0), [(0, 1.5), (0.4, 1.45), (0.42, 1.36), (0.62, 1.12), (0.82, 0.72), (0.95, 0.34), (1, 0.1)], 32)
        p.ring_of_bolts(cross(-10.55), 1.2, 8, 0, 0.11)

    with p.group("Compressor, seen through the torn casing"):
        steps = []
        for k in range(5):
            y = k / 5
            steps += [(y, 2.55), (y + 0.02, 3.05), (y + 0.09, 3.05), (y + 0.11, 2.55)]
        p.turned("Hardware", (0, -9.6, 0), (0, -4.6, 0), steps + [(1, 2.55)], 36)
        p.turned("Glow", (0, -6.35, 0), (0, -5.75, 0), [(0, 3.0), (1, 3.0)], 32)
        for row, y in enumerate((-9.0, -8.0, -7.0)):
            for i in range(26):
                a = math.tau * (i + row * 0.5) / 26
                p.bent("Secondary", [spot(a, 2.5, y), spot(a, 3.62, y)], [0.5, 0.5], 0.09, tangent(a) + Vector((0, 1.2, 0)), 0.03)
        collar(p, "Secondary", -5.4, -4.8, 3.3, 3.3, 0.75, sides=40)
        for i in range(20):
            p.rivet(cross(-5.4), math.cos(math.tau * i / 20) * 3.72, math.sin(math.tau * i / 20) * 3.72, 0, 0.13)
        for i in range(10):
            a = math.tau * (i + 0.5) / 10
            wide = lambda r: 2 * r * math.tan(math.pi / 10) * 0.97
            if i in (1, 3, 4):
                # Torn off near the front, and bent outward.
                r = 0.55 if i != 3 else 0.25
                path = [spot(a, 4.2, -9.5), spot(a, 4.18, -8.7), spot(a, 4.3 + r * 0.4, -8.0), spot(a, 4.35 + r, -7.3 - 0.3 * (i % 2))]
                p.bent("Primary", path, [wide(4.2), wide(4.1), wide(4.1) * 0.7, 0.3], 0.2, tangent(a))
                path = [spot(a, 3.8, -5.3), spot(a, 3.95, -5.8), spot(a, 4.3 + r * 0.4, -6.4)]
                p.bent("Primary", path, [wide(3.8), wide(3.8) * 0.75, 0.25], 0.2, tangent(a))
                continue
            p.bent("Primary", [spot(a, 4.2, -9.5), spot(a, 4.12, -8.0), spot(a, 3.85, -5.3)], [wide(4.25), wide(4.15), wide(3.85)], 0.2, tangent(a))
            for y, r in ((-9.1, 4.29), (-8.2, 4.24), (-7.3, 4.11), (-6.4, 4.0)):
                place = Matrix.Translation(spot(a, r - 0.02, y)) @ Vector((0, 0, 1)).rotation_difference(spot(a, 1, 0)).to_matrix().to_4x4()
                p.rivet(place, 0, 0, 0, 0.11)

    with p.group("Eight combustion cans with fuel pipes, one burst"):
        p.turned("Hardware", (0, 2.8, 0), (0, 9.2, 0), [(0, 2.9), (0.06, 2.9), (0.09, 2.2), (0.85, 2.2), (0.88, 2.5), (1, 2.5)], 36)
        for i in range(CANS):
            can(p, i)
        # Cross-tubes from can to can, and the braces that carry them.
        for i in range(CANS):
            a, b = math.tau * (i + 0.5) / CANS, math.tau * (i + 1.5) / CANS
            m = math.tau * (i + 1) / CANS
            p.horn("Detail", [spot(a + 0.3, RING, 5.0), spot(m, RING + 0.35, 5.0), spot(b - 0.3, RING, 5.0)], [0.2], 10)
            p.slab("Secondary", Matrix((tangent(m), (0, 1, 0), spot(m, -1, 0))).transposed().to_4x4() @ Matrix.Translation((0, 0, -2.9)), box(-0.35, 3.2, 0.35, 7.2, 0.15), 0.8, 0.08)

    with p.group("Fuel ring"):
        p.loop("Detail", circle(2.62, 8.75, 40), 0.15, 10)

    with p.group("Flame holder with eight bores, burning behind it"):
        p.turned("Glow", (0, 9.0, 0), (0, 9.4, 0), [(0, 2.45), (0.7, 2.45), (1, 2.3)], 36)
        tube(p, "Glow", [(9.2, 2.43, 2.43), (10.6, 2.45, 2.45), (10.6, 2.38, 2.38), (9.2, 2.36, 2.36)], 0, 36, caps=False)
        for r in (0.85, 2.1):
            tube(p, "Hardware", [(9.4, r - 0.16, r - 0.16), (10.35, r - 0.1, r - 0.1), (10.35, r + 0.1, r + 0.1), (9.4, r + 0.16, r + 0.16)], 0, 36, caps=False)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            p.bent("Hardware", [spot(a, 0.8, 10.2), spot(a, 2.45, 10.2)], [0.3, 0.34], 0.42, tangent(a))
            c = spot(math.tau * i / 8, 1.48, 9.2)
            p.turned("Secondary", c, c + Vector((0, 1.7, 0)), [(0, 0.3), (0.62, 0.3), (0.66, 0.4), (1, 0.38), (1, 0.25), (0.2, 0.23), (0.2, 0.02)], 14)
        p.turned("Secondary", (0, 9.2, 0), (0, 10.7, 0), [(0, 0.55), (0.7, 0.55), (0.78, 0.45), (0.94, 0.38), (1, 0.2)], 24)

    with p.group("Exhaust petals, torn open on one side"):
        tube(p, "Secondary", [(8.9, 2.5, 2.5), (9.4, 2.75, 2.75), (11.3, 2.68, 2.68), (11.4, 2.6, 2.6), (11.3, 2.52, 2.52), (8.9, 2.42, 2.42)], 0, 48, caps=False)
        n = 14
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            w = 2 * 3.0 * math.tan(math.pi / n)
            tear = {0: 0.7, 1: 1.25, 2: 1.45, 3: 0.95, 4: 0.4, 12: 0.35}.get(i, 0)
            lift = 0.06 * (i % 2)
            path = [spot(a, 2.82 + lift, 9.25), spot(a, 3.0 + lift, 10.1), spot(a, 2.98 + lift + tear * 0.45, 11.0), spot(a, 2.72 + lift + tear * 1.35, 11.95 - tear * 0.35)]
            tip = w * (0.86 if not tear else 0.55 - 0.12 * tear)
            p.bent("Primary", path, [w * 0.95, w * 1.04, w * (1.0 - 0.1 * tear), tip], 0.2, tangent(a))
            rib = [v + spot(a, 0.15, 0) for v in path[:3]]
            p.bent("Accent" if i % 2 else "Secondary", rib + [path[2].lerp(path[3], 0.6) + spot(a, 0.14, 0)], [0.36, 0.42, 0.36, 0.2], 0.24, tangent(a), 0.06)
            if i % 2 == 0:
                p.bolt(front(9.2, spot(a, 3.1, 0).x, spot(a, 3.1, 0).z), 0, 0, 0, 0.14)

    with p.group("Four bleed pipes and the gearbox"):
        for s in (1, -1):
            p.hose([(s * 2.5, -5.0, 3.3), (s * 3.0, -4.4, 4.3), (s * 2.7, -2.0, 4.62), (s * 2.7, 1.5, 4.62), (s * 2.2, 3.1, 4.0)], 0.26)
            p.hose([(s * 2.2, -5.2, -3.4), (s * 2.6, -3.8, -4.55), (s * 2.4, 1.6, -4.55), (s * 1.6, 3.2, -4.0)], 0.22)
        p.slab("Hardware", bottom(-3.2, -7.3), box(-1.9, -1.5, 1.9, 1.5, 0.5), 1.6, 0.25)
        p.fins("Hardware", bottom(-4.75, -7.3), 3.0, 0.2, 2.4, 6)
    return p
