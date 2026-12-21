"""Spine of the Mountain: the Colossus railgun. A mountain steam engine: the boiler with its chimney and domes is the capacitor,
and two real railway rails with their sleepers point ahead."""

import math

from mathutils import Vector

from kit.blend import core, scars_on, shells, side_mount, slots
from kit.kit import Part, box
from kit.railgun import conductor
from kit.weapon import cross, out, right, top

GRADE = "Colossus"
MUZZLE = (0, 23.5, 0)
GLOW = "#ffb03a"
#         sooty boiler green, worn rail steel, dull red, black, brass
COLORS = ("#25352e", "#7c7f80", "#6e2a22", "#181919", "#8a6c38")

# Half of a railway rail, as (x, z) with the head at the gap.
RAIL = [(0, 1.25), (1.3, 1.25), (1.5, 1.45), (1.5, 2.0), (1.2, 2.25), (0.45, 2.45), (0.45, 3.3), (0.9, 3.55), (2.2, 3.75), (2.2, 4.1), (0, 4.1)]
Z = -0.55


def wheel(p, x, y, z, r, s):
    a, b = Vector((x, y, z)), Vector((x + s * 0.7, y, z))
    p.turned("Accent", a, b, [(0, r + 0.22), (0.25, r + 0.22), (0.3, r), (0.95, r), (1, r - 0.1), (1, r - 0.4), (0.6, r - 0.45), (0.6, 0.6), (0.9, 0.55), (1, 0.4)], 28)
    for i in range(8):
        t = math.tau * i / 8
        d = Vector((0, math.cos(t), math.sin(t)))
        p.turned("Accent", a + d * 0.4 + Vector((s * 0.5, 0, 0)), a + d * (r - 0.3) + Vector((s * 0.5, 0, 0)), [(0, 0.2), (1, 0.15)], 6)


def build():
    p = Part("ColossusRailgun", (10, 48, 10), seed=251)
    with p.group("Black core with the light strip"):
        core(p, -7.0, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-4.8, 2.25, 4.1), (-4.4, 2.25, 4.45), (4.0, 2.25, 4.45), (5.2, 2.2, 4.1)])
        slots(p, 4.43, (-2.8, -1.5, 1.2, 2.5), 1.1)
    with p.group("Shared weapon mount"):
        side_mount(p, side=5.0, inner=2.35)
    with p.group("Two railway rails"):
        section = RAIL + [(-a, b) for a, b in reversed(RAIL[1:-1])]
        for s in (1, -1):
            o = [(a, b * s) for a, b in section][:: s]
            p.loft("Secondary", cross(0), [[(a, b, -y) for a, b in o] for y in (3.0, 23.6)])
            p.loft("Secondary", cross(0), [[(a * 0.97, b + 0.12 * s, -y) for a, b in o] for y in (23.4, 24.0)])
            conductor(p, s, 1.25, 1.2, y1=23.0)
    with p.group("Sleepers and spikes"):
        for s in (1, -1):
            for y in (7.4, 11.6, 15.8, 20.0):
                p.slab("Hardware", out(s)(3.98 * s, y), p.chipped(box(-3.2, -0.85, 3.2, 0.85, 0.15), 1, 0.4), 0.9, 0.12)
                for x in (-2.0, 2.0):
                    p.slab("Accent", out(s)(3.65 * s, y, x), box(-0.55, -0.5, 0.55, 0.5, 0.1), 0.5, 0.06)
    with p.group("Boiler"):
        a, b = -4.9, -22.6
        steps = [(-4.9, 3.4), (-5.2, 3.95), (-18.6, 3.95), (-18.7, 4.2), (-22.3, 4.2), (-22.6, 4.0)]
        p.turned("Primary", (0, a, Z), (0, b, Z), [((y - a) / (b - a), r) for y, r in steps], 36)
        for y in (-7.4, -11.2, -15.0, -18.5):
            p.turned("Detail", (0, y - 0.3, Z), (0, y + 0.3, Z), [(0, 3.9), (0.15, 4.1), (0.85, 4.1), (1, 3.9)], 36)
        scars_on(p, lambda t, y: Vector((math.sin(t) * 3.95, y, Z + math.cos(t) * 3.95)), (0.5, 1.5), (-17.6, -8.0), 12)
        scars_on(p, lambda t, y: Vector((math.sin(-t) * 3.95, -y, Z + math.cos(t) * 3.95)), (0.5, 1.5), (8.0, 17.6), 8)
    with p.group("Smokebox door"):
        p.turned("Hardware", (0, -22.4, Z), (0, -23.4, Z), [(0, 3.5), (0.3, 3.5), (0.5, 3.2), (0.9, 1.6), (1, 0.8)], 32)
        for i in range(10):
            t = math.tau * i / 10
            q = Vector((math.cos(t) * 3.75, -22.4, Z + math.sin(t) * 3.75))
            p.turned("Detail", q, q - Vector((0, 0.5, 0)), [(0, 0.3), (0.8, 0.3), (1, 0.18)], 6)
        for z in (-0.9, 0.9):
            p.slab("Secondary", cross(-22.9, 0, Z + z), box(-3.3, -0.28, 0.6, 0.28, 0.1), 0.45, 0.08)
        p.turned("Detail", (0, -23.2, Z), (0, -24, Z), [(0, 0.55), (0.5, 0.55), (0.6, 0.9), (0.9, 0.9), (1, 0.6)], 12)
    with p.group("Headlamp"):
        c = Vector((0, -21.6, 4.05))
        p.turned("Detail", c + Vector((0, 1.2, 0)), c - Vector((0, 1.5, 0)), [(0, 0.5), (0.2, 0.85), (0.85, 0.85), (0.9, 0.95), (1, 0.95), (1, 0.75), (0.8, 0.7)], 20)
        p.turned("Glow", c - Vector((0, 0.9, 0)), c - Vector((0, 1.36, 0)), [(0, 0.78), (1, 0.7)], 16)
    with p.group("Chimney and domes"):
        up = lambda y, z: Vector((0, y, z))
        p.turned("Hardware", up(-18.0, 2.9), up(-18.0, 5), [(0, 1.5), (0.35, 1.05), (0.6, 1.0), (0.65, 1.35), (1, 1.45), (1, 1.05), (0.5, 0.8)], 20)
        p.turned("Detail", up(-13.1, 3.0), up(-13.1, 4.95), [(0, 1.75), (0.2, 1.4), (0.6, 1.4), (0.85, 1.0), (1, 0.3)], 24)
        p.turned("Primary", up(-9.2, 3.0), up(-9.2, 4.8), [(0, 1.5), (0.2, 1.15), (0.6, 1.15), (0.85, 0.85), (1, 0.3)], 20)
    with p.group("Driving wheels"):
        for s in (-1, 1):
            x = s * 3.75
            p.slab("Hardware", right(min(s * 2.9, s * 3.8)), [(-21.6, -3.6), (-5.2, -3.6), (-5.2, -1.4), (-21.6, -1.4)], 0.9, 0.1, both=True)
            for y in (-19.0, -13.6, -8.2):
                wheel(p, x, y, -2.45, 2.2, s)
            p.slab("Secondary", right(min(s * 4.45, s * 4.85)), [(-19.6, -3.85), (-7.6, -3.85), (-7.6, -3.15), (-19.6, -3.15)], 0.4, 0.08, both=True)
            for y in (-19.0, -13.6, -8.2):
                p.turned("Detail", (s * 4.2, y, -3.5), (s * 5.0, y, -3.5), [(0, 0.55), (0.8, 0.55), (1, 0.35)], 10)
        p.slab("Glow", top(-4.5, -13.4), box(-1.6, -5.0, 1.6, 5.0, 0.3), 0.3, 0.06, both=True)
    return p
