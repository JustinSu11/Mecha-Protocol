"""Arrow Storm: the Siege flak gun. A great crossbow stands upright between four barrels, and its bolts wait in quivers."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on
from kit.flak import at, base, belts, guns
from kit.kit import Part, box
from kit.launcher import plate
from kit.weapon import SIDES, collar, cross, right, top

GRADE = "Siege"
STYLE = "Pom-pom"
GLOW = "#ffb03a"
#         walnut, carved ivory, blackened green, black iron, worn steel
COLORS = ("#6a4528", "#d6c8a4", "#3f5141", "#1a1a1b", "#8f9294")


def build():
    p = Part("SiegeFlak", (12, 30, 14), seed=611)
    base(p, back=-12.0)
    with p.group("Steel bow"):
        for s in (1, -1):
            limb = [(0, 9.6, s * 0.2), (0, 9.5, s * 2.4), (0, 8.4, s * 4.6), (0, 6.4, s * 6.1), (0, 5.2, s * 6.6)]
            p.bent("Detail", limb, [1.5, 1.45, 1.25, 1.0, 0.7], 0.85, (0, 1, 0.3 * s), 0.18)
            p.turned("Hardware", (-0.6, 5.2, s * 6.35), (0.6, 5.2, s * 6.35), [(0, 0.5), (1, 0.5)], 12)
        for z in (-1.0, 1.0):
            p.slab("Accent", cross(9.6, 0, z), box(-0.85, -0.4, 0.85, 0.4, 0.15), 1.7, 0.12, both=True)
    with p.group("Drawn string"):
        for s in (1, -1):
            p.turned("Secondary", (0, 5.2, s * 6.35), (0, -8.6, s * 5.0), [(0, 0.2), (1, 0.2)], 8)
            p.slab("Hardware", cross(-8.6, 0, s * 4.6), box(-0.55, -0.75, 0.55, 0.75, 0.2), 1.2, 0.12, both=True)
    with p.group("Walnut stock"):
        p.slab("Primary", right(-0.75), [(4.6, -1.2), (12.2, -0.7), (13.4, -0.2), (13.4, 0.6), (12.4, 0.9), (4.6, 1.2)], 1.5, 0.25, both=True)
        p.slab("Secondary", top(0.95), box(-0.35, 5.0, 0.35, 8.8, 0.1), 0.35, 0.08)
        ring = [(math.cos(math.tau * k / 16) * 0.75, 13.5 + math.sin(math.tau * k / 16) * 0.9, 0.2) for k in range(17)]
        p.horn("Hardware", ring, [0.2] * 3, 8)
    with p.group("Four barrels"):
        places = guns(p, STYLE, ("Hardware", [(4.8, 1.25), (6.6, 1.25), (6.8, 1.05), (13.4, 1.0), (13.6, 1.3), (14.7, 1.3), (15, 1.1)]), 10.5, 20)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (7.6, 11.4):
                    collar(p, "Secondary", y, y + 0.7, 1.0, 1.0, 0.2, sides=20)
                scars_on(p, round_face([(6.8, 1.06), (13.4, 1.01)]), (0, math.tau), (8.6, 11.0), 3, "Detail")
    with p.group("Frame that holds them"):
        plate(p, "Primary", 4.9, 6.4, 3.9, 4.0, 1.0, 0.25)
        for z in (-3.6, 3.6):
            p.slab("Secondary", cross(6.55, 0, z), box(-2.2, -0.22, 2.2, 0.22, 0.08), 0.3, 0.06, both=True)
    with p.group("Carved butt with ivory"):
        plate(p, "Primary", -14.6, -6.4, 3.5, 3.9, 1.1, 0.4)
        for side, s in SIDES:
            for y in (-13.0, -10.6, -8.2):
                q = [(y * s + a, b) for a, b in ((-0.85, 0), (0, -1.6), (0.85, 0), (0, 1.6))]
                p.slab("Secondary", side(s * 3.45), q, 0.25, 0.08)
        p.slab("Accent", cross(-14.4), box(-2.5, -2.9, 2.5, 2.9, 0.8), 0.6, 0.2)
        p.slab("Glow", cross(-14.8), box(-0.35, -1.6, 0.35, 1.6, 0.3), 0.2, 0.05)
    with p.group("Bundles of bolts on top"):
        for x in (-2.0, 2.0):
            for i, (a, b) in enumerate(((-0.75, 0), (0.75, 0), (0, 0.95))):
                c = (x + a, 4.4 + b)
                p.turned("Primary", (c[0], -10.6, c[1]), (c[0], -1.6, c[1]), [(0, 0.24), (1, 0.24)], 8)
                p.turned("Detail", (c[0], -1.8, c[1]), (c[0], 0.6, c[1]), [(0, 0.3), (0.1, 0.52), (0.35, 0.42), (1, 0.03)], 4)
                for k in range(3):
                    f = math.tau * k / 3 + math.pi / 2
                    d = Vector((math.cos(f), 0, math.sin(f)))
                    o = Vector((c[0], 0, c[1]))
                    n = d.cross(Vector((0, 1, 0))) * 0.05
                    fin = [o + d * 0.15 + Vector((0, -10.4, 0)), o + d * 0.62 + Vector((0, -10.7, 0)), o + d * 0.62 + Vector((0, -9.3, 0)), o + d * 0.15 + Vector((0, -8.4, 0))]
                    p.loft("Secondary", FLAT, [[tuple(q - n) for q in fin], [tuple(q + n) for q in fin]])
            for y in (-7.4, -4.2):
                p.slab("Accent", cross(y, x, 4.7), box(-1.3, -0.85, 1.3, 1.3, 0.55), 0.8, 0.12, both=True)
    with p.group("Two belts of rounds"):
        belts(p, "Accent", -12.6, 4.5, 6)
    return p
