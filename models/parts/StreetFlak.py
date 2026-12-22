"""Pigeon Chaser: the Street flak gun. The water tank of a city roof stands on the breech, with spikes everywhere a pigeon could sit."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars
from kit.flak import at, base, guns, ring_sight
from kit.kit import Part
from kit.weapon import collar, top

GRADE = "Street"
STYLE = "High angle"
#         weathered boards, roof teal, brick orange, black iron, bare steel
COLORS = ("#8c7458", "#3f6f72", "#b4582f", "#1c1d1f", "#9a9d9e")
MID = -10.2


def build():
    p = Part("StreetFlak", (12, 30, 14), seed=605)
    base(p, "Secondary", "Detail", "Detail", back=-8.0)
    with p.group("Upper and lower shell"):
        scars(p, top(4.72, -4.6), 1.5, 0.5, 4, "Detail")
    with p.group("Two long pipes"):
        places = guns(p, STYLE, ("Accent", [(4.8, 1.2), (5.2, 1.4), (7.0, 1.4), (7.2, 0.95), (13.4, 0.85), (13.6, 1.15), (14.7, 1.15), (15, 1.0)]), 11.0, 20)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (8.4, 10.8, 13.0):
                    collar(p, "Hardware", y, y + 0.4, 0.86, 0.86, 0.22, sides=20)
    with p.group("Bird spikes"):
        for x, z in places:
            with p.placed(at(x, z)):
                p.slab("Hardware", top(0.8), [(-0.25, 7.4), (0.25, 7.4), (0.25, 13.3), (-0.25, 13.3)], 0.25, 0.05)
                for k in range(9):
                    for s in (-1, 1):
                        y = 7.8 + 0.62 * k
                        p.turned("Detail", (0, y, 0.95), (s * 0.75, y + 0.1, 2.7), [(0, 0.09), (1, 0.03)], 5)
    with p.group("Wooden water tank"):
        p.turned("Hardware", (0, MID, -3.0), (0, MID, 3.6), [(0, 3.75), (1, 3.75)], 24)
        n = 22
        for k in range(n):
            a = math.tau * k / n
            d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            c = Vector((0, MID, 0)) + d * 3.95
            low = -3.1 - 0.25 * (k % 3 == 1)
            p.bent("Primary", [c + Vector((0, 0, low)), c + Vector((0, 0, 3.7))], [1.04, 1.04], 0.5, t, 0.09)
        for z in (-2.2, -0.6, 1.0, 2.6):
            p.turned("Hardware", (0, MID, z), (0, MID, z + 0.3), [(0, 4.28), (0.2, 4.4), (0.8, 4.4), (1, 4.28)], 32)
    with p.group("Pointed roof"):
        n = 12
        for k in range(n):
            a0, a1 = math.tau * k / n, math.tau * (k + 1) / n
            rings = []
            for r, z in ((4.6, 3.5), (0.35, 6.3)):
                row = [(math.cos(a) * r, MID + math.sin(a) * r, z) for a in (a0 + 0.012, a1 - 0.012)]
                rings.append(row + [(x, y, q - 0.35) for x, y, q in reversed(row)])
            p.loft("Secondary", FLAT, rings)
            a = Vector((math.cos(a0) * 4.62, MID + math.sin(a0) * 4.62, 3.55))
            p.turned("Accent", a, (math.cos(a0) * 0.3, MID + math.sin(a0) * 0.3, 6.35), [(0, 0.2), (1, 0.12)], 6)
        p.turned("Accent", (0, MID, 5.9), (0, MID, 7.0), [(0, 0.55), (0.5, 0.45), (0.6, 0.2), (1, 0.05)], 12)
    with p.group("Iron legs under the tank"):
        for k in range(4):
            a = math.tau * (k + 0.5) / 4
            t, f = Vector((math.cos(a) * 3.0, MID + math.sin(a) * 3.0, -3.0)), Vector((math.cos(a) * 3.9, MID + math.sin(a) * 3.9, -6.8))
            p.turned("Hardware", f, t, [(0, 0.55), (0.06, 0.55), (0.08, 0.34), (1, 0.34)], 8)
            b = math.tau * (k + 1.5) / 4
            t2, f2 = Vector((math.cos(b) * 3.0, MID + math.sin(b) * 3.0, -3.0)), Vector((math.cos(b) * 3.9, MID + math.sin(b) * 3.9, -6.9))
            for q0, q1 in ((f, t2), (f2, t)):
                p.turned("Hardware", q0.lerp(q1, 0.06), q0.lerp(q1, 0.94), [(0, 0.16), (1, 0.16)], 6)
        p.turned("Hardware", (0, MID, -3.5), (0, MID, -2.9), [(0, 3.4), (1, 3.7)], 24)
    with p.group("Ladder to the hatch"):
        for y in (-0.7, 0.7):
            p.turned("Detail", (4.75, MID + y, -4.4), (4.75, MID + y, 3.6), [(0, 0.14), (1, 0.14)], 6)
            for z in (-2.0, 1.2):
                p.turned("Detail", (4.1, MID + y, z), (4.8, MID + y, z), [(0, 0.12), (1, 0.12)], 6)
        for k in range(8):
            p.turned("Detail", (4.75, MID - 0.75, -4.0 + k), (4.75, MID + 0.75, -4.0 + k), [(0, 0.1), (1, 0.1)], 5)
    with p.group("Ring sight"):
        ring_sight(p, "Accent", 1.6, 5.6, 1.2)
    return p
