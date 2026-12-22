"""Spine of the Mountain: the Colossus railgun. A mountain steam engine on its wheels is the capacitor, and sleepers run along the
thick upper rail like a spine."""

import math

from mathutils import Vector

from kit.kit import Part, box
from kit.railgun import cuff, gun
from kit.shell import CHIPS, chips
from kit.weapon import cross, right, top

GRADE = "Colossus"
MUZZLE = (0, 23.5, 0)
GLOW = "#ffc24d"
#         boiler green, worn rail steel, copper, black, brass
COLORS = ("#2c4438", "#5d646b", "#b5622c", "#141515", "#a07c3c")

SPINE = [(0, -5.6, 2.9), (0, -1, 2.7), (0, 6, 2.4), (0, 14, 2.3), (0, 23.6, 2.05)]
WIDTHS = [(2.4, 2.3), (2.6, 2.4), (2.3, 2.2), (2.1, 2.0), (1.8, 1.6)]
LOW = [(0, -5.4, -2.7), (0, 0, -2.6), (0, 8, -2.35), (0, 22.0, -2.05)]
LOWS = [(2.2, 2.2), (2.5, 2.4), (2.1, 2.1), (1.7, 1.6)]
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
    upper, _ = gun(p, 8, SPINE, WIDTHS, LOW, LOWS, back=-7)
    with p.group("Sleepers"):
        for t in (0.36, 0.45, 0.66, 0.74, 0.9):
            p.slab("Secondary", upper(t), box(-2.7, -0.75, 2.7, 0.75, 0.3), 0.75, 0.16)
    with p.group("Boiler"):
        a, b = -4.9, -22.6
        steps = [(-4.9, 3.4), (-5.2, 3.95), (-18.6, 3.95), (-18.7, 4.2), (-22.3, 4.2), (-22.6, 4.0)]
        p.turned("Primary", (0, a, Z), (0, b, Z), [((y - a) / (b - a), r) for y, r in steps], 36)
        for y in (-7.4, -11.2, -15.0, -18.5):
            p.turned("Glow", (0, y - 0.3, Z), (0, y + 0.3, Z), [(0, 3.9), (0.15, 4.0), (0.85, 4.0), (1, 3.9)], 36)
    with p.group("Smokebox door"):
        p.turned("Hardware", (0, -22.4, Z), (0, -23.4, Z), [(0, 3.5), (0.3, 3.5), (0.5, 3.2), (0.9, 1.6), (1, 0.8)], 32)
        for i in range(10):
            t = math.tau * i / 10
            q = Vector((math.cos(t) * 3.75, -22.4, Z + math.sin(t) * 3.75))
            p.turned("Detail", q, q - Vector((0, 0.5, 0)), [(0, 0.3), (0.8, 0.3), (1, 0.18)], 6)
        for z in (-0.9, 0.9):
            p.slab("Hardware", cross(-22.9, 0, Z + z), box(-3.3, -0.28, 0.6, 0.28, 0.1), 0.45, 0.08)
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
            p.slab("Hardware", right(min(s * 4.45, s * 4.85)), [(-19.6, -3.85), (-7.6, -3.85), (-7.6, -3.15), (-19.6, -3.15)], 0.4, 0.08, both=True)
            for y in (-19.0, -13.6, -8.2):
                p.turned("Detail", (s * 4.2, y, -3.5), (s * 5.0, y, -3.5), [(0, 0.55), (0.8, 0.55), (1, 0.35)], 10)
        p.slab("Glow", top(-4.5, -13.4), box(-1.6, -5.0, 1.6, 5.0, 0.3), 0.3, 0.06, both=True)
    with p.group("Copper bands"):
        cuff(p, 19.8, 1, 2.05, 3.7)
        cuff(p, 18.0, -1, 2.0, 3.75)
    chips(p, CHIPS[7], 5)
    return p
