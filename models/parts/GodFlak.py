"""Lightkeeper: the God flak gun. A lighthouse stands on its rock behind the barrels, and its lamp never goes out."""

import math

from mathutils import Vector

from kit.blend import round_face, scars_on, spot
from kit.flak import at, base, guns, rack
from kit.kit import Part
from kit.weapon import collar

GRADE = "God"
STYLE = "Flak"
GLOW = "#ffd27a"
#         whitewash, signal red, polished brass, dark iron, granite
COLORS = ("#e2ddcf", "#a5322b", "#c9a045", "#25272b", "#7d7c78")
MID = -10.2


def build():
    p = Part("GodFlak", (12, 30, 14), seed=621)
    base(p, scratch="Accent", back=-8.5)
    with p.group("Tower"):
        steps = [(0, 4.0), (0.05, 4.0), (0.08, 3.75), (0.92, 2.95), (1, 2.95)]
        p.turned("Primary", (0, MID, -5.4), (0, MID, 2.6), steps, 36)
        p.turned("Secondary", (0, MID, -3.2), (0, MID, -0.8), [(0, 3.72), (0.02, 3.74), (0.98, 3.44), (1, 3.4)], 36)
        for a in (0.35, 2.2, 4.4, 5.6):
            d = Vector((math.cos(a), math.sin(a), 0))
            c = Vector((0, MID, 1.1)) + d * 2.95
            p.turned("Hardware", c, c + d * 0.35, [(0, 0.5), (0.8, 0.5), (1, 0.4)], 12)
            p.turned("Glow", c + d * 0.1, c + d * 0.42, [(0, 0.32), (1, 0.28)], 10)
        scars_on(p, lambda u, v: Vector((math.cos(u) * (3.75 - 0.108 * (v + 4.8)), MID + math.sin(u) * (3.75 - 0.108 * (v + 4.8)), v)), (0, math.tau), (-0.6, 2.0), 8, "Detail")
    with p.group("Rock under the tower"):
        for k in range(9):
            a = math.tau * k / 9 + 0.2
            r = p.random.uniform(1.4, 1.9)
            p.boulder("Detail", (math.cos(a) * 3.5, MID + math.sin(a) * 3.0, -5.3), (r, r * 0.85, r * 0.75))
        p.turned("Hardware", (0, MID, -6.7), (0, MID, -5.2), [(0, 3.2), (0.4, 3.8), (1, 3.8)], 24)
    with p.group("Gallery with its railing"):
        p.turned("Secondary", (0, MID, 2.4), (0, MID, 3.2), [(0, 2.95), (0.45, 4.1), (0.95, 4.15), (1, 4.0)], 36)
        for k in range(16):
            a = math.tau * k / 16
            x, y = math.cos(a) * 3.9, MID + math.sin(a) * 3.9
            p.turned("Accent", (x, y, 3.1), (x, y, 4.35), [(0, 0.12), (1, 0.12)], 6)
        for z, r in ((3.75, 0.09), (4.35, 0.15)):
            p.loop("Accent", [(math.cos(math.tau * k / 32) * 3.9, MID + math.sin(math.tau * k / 32) * 3.9, z) for k in range(32)], r, 6)
    with p.group("Burning lens"):
        steps = []
        for k in range(6):
            r = 1.95 - 0.45 * abs(k - 2.5) / 2.5
            steps += [(k / 6 + 0.01, r), (k / 6 + 0.13, r - 0.16)]
        p.turned("Glow", (0, MID, 3.1), (0, MID, 5.5), steps + [(1, 1.3)], 28)
        for k in range(8):
            a = math.tau * k / 8
            p.turned("Accent", (math.cos(a) * 2.3, MID + math.sin(a) * 2.3, 3.1), (math.cos(a) * 2.3, MID + math.sin(a) * 2.3, 5.5), [(0, 0.15), (1, 0.15)], 6)
    with p.group("Red dome"):
        p.turned("Secondary", (0, MID, 5.3), (0, MID, 6.75), [(0, 2.75), (0.12, 2.8), (0.2, 2.5), (0.55, 1.8), (0.85, 0.85), (1, 0.45)], 32)
        p.turned("Accent", (0, MID, 6.55), (0, MID, 7.0), [(0, 0.5), (0.4, 0.55), (0.8, 0.35), (1, 0.12)], 14)
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            d = Vector((math.cos(a), math.sin(a), 0))
            p.bent("Accent", [Vector((0, MID, z)) + d * r for r, z in ((2.75, 5.55), (1.85, 6.15), (0.5, 6.75))], [0.26, 0.24, 0.16], 0.16, (-d.y, d.x, 0), 0.04)
    with p.group("Two banded barrels"):
        places = guns(p, STYLE, ("Primary", [(4.8, 1.75), (5.2, 1.95), (6.3, 1.95), (6.5, 1.6), (12.3, 1.5), (12.6, 1.95), (14.6, 1.95), (15, 1.7)]), 11.0, 32)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (7.0, 10.0):
                    collar(p, "Secondary", y, y + 1.4, 1.54, 1.54, 0.12, sides=32, chamfer=0.05)
                for y in (9.1, 12.0, 14.0):
                    collar(p, "Accent", y, y + 0.4, 1.52 if y < 13 else 1.93, 1.52 if y < 13 else 1.93, 0.2, sides=32)
                scars_on(p, round_face([(12.6, 1.97), (14.6, 1.97)]), (0, math.tau), (12.8, 13.8), 5, "Detail")
                for k in range(8):
                    p.turned("Accent", spot(math.tau * k / 8, 1.9, 5.75), spot(math.tau * k / 8, 2.12, 5.75), [(0, 0.2), (1, 0.12)], 6)
    with p.group("Rack of rounds"):
        rack(p, "Accent", 4.8, -3.6)
    return p
