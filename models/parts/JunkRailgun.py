"""Rebar Rifle: the Junk railgun. Two broken concrete beams are the rails, and their bare rebar sticks out at the muzzle. Behind
the pivot only the cage of rebar is left."""

from mathutils import Vector

from kit.blend import FLAT, core, scars, side_mount
from kit.kit import Part, box
from kit.railgun import conductor
from kit.weapon import SIDES, cross, out

GRADE = "Junk"
MUZZLE = (0, 21.0, 0)
#         dirty concrete, orange rust, old yellow paint, black iron, tie wire
COLORS = ("#8b867b", "#96481f", "#b08a2e", "#1d1d1e", "#6d5a4a")


def rebar(p, points, r=0.32, step=0.62):
    """A bar with ribs around it."""
    path = [Vector(q) for q in points]
    p.horn("Secondary", path, [r], 8)
    for a, b in zip(path, path[1:]):
        d = b - a
        n = int(d.length / step)
        for i in range(n):
            c = a + d * ((i + 0.5) / n)
            p.turned("Secondary", c - d.normalized() * 0.09, c + d.normalized() * 0.09, [(0, r * 0.95), (0.5, r * 1.28), (1, r * 0.95)], 8)


def broken(p, outline, y0, y1, back=False):
    """A concrete beam whose end broke off. The outline is its cross-section as (x, z)."""
    rings = [[(a, y0, b) for a, b in outline], [(a, y1 - 1.4, b) for a, b in outline]]
    mid = sum((Vector(q) for q in outline), Vector((0, 0))) / len(outline)
    for shrink, far in ((0.97, 0.4), (0.62, 0.9), (0.2, 0.6)):
        ring = []
        for a, b in outline:
            q = mid + (Vector((a, b)) - mid) * shrink
            ring.append((q.x, y1 - 1.4 + far + p.random.uniform(-0.55, 0.55), q.y))
        rings.append(ring)
    if back:
        rings = [[(-a, 2 * y0 - y, b) for a, y, b in ring] for ring in rings]
    p.loft("Primary", FLAT, rings)


def many(outline, n=3):
    """The same outline with more points on each edge, so that a broken end gets more teeth."""
    pts = []
    for (a, b), (c, d) in zip(outline, outline[1:] + outline[:1]):
        pts += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    return pts


def build():
    p = Part("JunkRailgun", (10, 48, 10), seed=211)
    with p.group("Black core"):
        core(p, -17.6, 6.4, 1.95, strip="Secondary")
    with p.group("Shared weapon mount"):
        side_mount(p, side=5.0, inner=2.35)
    with p.group("Broken concrete beams"):
        for s in (1, -1):
            o = [(-1.9, 1.35), (1.9, 1.35), (1.9, 3.7), (1.5, 4.1), (-1.5, 4.1), (-1.9, 3.7)]
            if s < 0:
                o = [(a, -b) for a, b in reversed(o)]
            broken(p, many(o), 3.2, 18.6 if s > 0 else 20.4)
            conductor(p, s, 1.35, 1.2, "Secondary", 5.0, 16.6)
            scars(p, out(s)(4.1 * s, 11.0), 1.0, 5.0, 5, "Hardware")
    with p.group("Bare rebar"):
        ends = {(-1, 1): (23.6, 0.35), (1, 1): (22.0, 0.1), (-1, -1): (22.6, -0.1), (1, -1): (24.0, 0.0)}
        for (x, s), (y, lean) in ends.items():
            z = 2.75 * s
            rebar(p, [(x, 16.5, z), (x, 20.4, z), (x * 1.15, y - 0.2, z + lean * s)])
    with p.group("Yellow clamps"):
        for s in (1, -1):
            for y in (7.6, 12.6):
                hoop = [(-2.05, 1.9), (-2.05, 3.8), (-1.55, 4.3), (1.55, 4.3), (2.05, 3.8), (2.05, 1.9)]
                p.bent("Accent", [Vector((a, y, b * s)) for a, b in hoop], [1.0] * 6, 0.36, (0, 1, 0))
                for side, sign in SIDES:
                    p.bolt(side(2.2 * sign), y * sign, 2.6 * s, 0, 0.32)
    with p.group("Rebar cage"):
        for x in (-2.7, 2.7):
            for z in (-3.1, 3.1):
                rebar(p, [(x, -20.2, z), (x, -3.2, z)])
            rebar(p, [(x, -20.2, 0.9), (x, -3.2, 0.9)], 0.26)
        for y in (-17.0, -14.0, -11.0, -8.0):
            p.loop("Secondary", [(a, y + 0.1 * b, b) for a, b in box(-3.05, -3.45, 3.05, 3.45, 0.7)], 0.24, 8)
        for y in (-15.4, -9.4):
            for x in (-2.4, 2.4):
                p.turned("Hardware", (x * 0.6, y, 2.0), (x * 1.05, y, 3.1), [(0, 0.3), (1, 0.3)], 8)
                p.turned("Hardware", (x * 0.6, y, -2.0), (x * 1.05, y, -3.1), [(0, 0.3), (1, 0.3)], 8)
    with p.group("Concrete block"):
        o = many(box(-3.7, -4.4, 3.7, 4.4, 0.9))
        broken(p, o, -18.0, -13.4, back=True)
        scars(p, out(1)(4.4, -20.0), 2.4, 0.9, 5, "Hardware")
        for x, z, y in ((-2.3, 2.9, -23.8), (2.3, 2.9, -22.9), (-2.3, -2.9, -23.2), (2.3, -2.9, -24.0)):
            rebar(p, [(x, -20.5, z), (x, y + 0.1, z)])
        for a in range(2):
            p.bent("Accent", [cross(-20.1) @ Vector((x, z, 0)) for x, z in ((3.75, -1.2 + 2.2 * a), (3.75, 0.0 + 2.2 * a))], [0.9, 0.9], 0.3, (0, 1, 0))
    return p
