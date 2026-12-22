"""Skyfall: the Colossus mortar. An observatory on a mountain top: the dome is slit open, and what looks out of it is no telescope."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on, spot
from kit.kit import Part, box, frame
from kit.mortar import DECK, base, gun, pipe
from kit.weapon import collar, cross, top, front

GRADE = "Colossus"
STYLE = "Mortar"
GLOW = "#6cc8ff"
#         white dome, weathered zinc, copper brown, black, gray steel
COLORS = ("#d3d6d4", "#66788a", "#96572f", "#1a1c1f", "#8c9296")

R = 6.35
C = Vector((0, -0.6, -3.0))


def build():
    p = Part("ColossusMortar", (16, 20, 20), seed=515)
    base(p, STYLE, "Secondary", cheek="Secondary", wall=[(-3.2, DECK - 0.4), (3.2, DECK - 0.4), (2.9, 1.8), (1.7, 3.0), (-1.7, 3.0), (-2.9, 1.8)])
    with p.group("Round drum of the building"):
        p.turned("Primary", (0, -0.6, DECK - 0.3), (0, -0.6, -2.9), [(0, 6.9), (0.12, 6.9), (0.16, 6.6), (0.72, 6.6), (0.76, 6.9), (1, 6.9)], 48)
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            d = Vector((math.cos(a), math.sin(a), 0))
            place = frame(Vector((0, -0.6, -4.1)) + d * 6.5, (-d.y, d.x, 0), (0, 0, 1))
            p.slab("Glow" if i % 3 == 2 else "Hardware", place, box(-0.5, -0.45, 0.5, 0.45, 0.1), 0.22, 0.05)
    with p.group("Dome, slit open to the front"):
        # The slit runs from the front over the top. The dome is built from gores on both sides of it.
        gores = 9
        for s in (-1, 1):
            for g in range(gores):
                a0, a1 = math.radians(20 + 160 * g / gores), math.radians(20 + 160 * (g + 1) / gores)
                rings = []
                for k in range(8):
                    e = math.radians(2 + 80 * k / 7)
                    rows = []
                    for r in (R, R - 0.5):
                        for a in ((a0, (a0 + a1) / 2, a1) if r == R else (a1, (a0 + a1) / 2, a0)):
                            q = Vector((s * math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * r
                            if abs(q.x) < 3.7 and q.y > -3.4:
                                q.x = s * 3.7
                                q.z = min(q.z, math.sqrt(max(r * r - q.x**2 - min(q.y, 5) ** 2, 0.2)))
                            rows.append(tuple(C + q))
                    rings.append(rows)
                p.loft("Primary", FLAT, rings)
    with p.group("Ribs of the dome"):
        for s in (-1, 1):
            for a in (56, 92, 128, 164):
                a = math.radians(a)
                path = [C + Vector((s * math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * (R + 0.08) for e in (math.radians(2 + 11 * k) for k in range(6))]
                p.bent("Secondary", path, [0.5, 0.5, 0.48, 0.45, 0.4, 0.35], 0.3, Vector((s * math.cos(a), -math.sin(a), 0)), 0.08)
        p.turned("Secondary", C - Vector((0, 0, 0.3)), C + Vector((0, 0, 0.5)), [(0, R + 0.3), (0.2, R + 0.55), (0.8, R + 0.55), (1, R + 0.1)], 48)
    with p.group("Shutter rails and light"):
        for s in (-1, 1):
            path = [C + Vector((s * 3.75, math.cos(e) * 5.2, math.sin(e) * 5.3)) for e in (math.radians(4 + 21 * k) for k in range(7))]
            p.bent("Accent", path, [0.9] * 7, 0.5, (1, 0, 0), 0.12)
            p.bent("Glow", [q + Vector((-s * 0.62, 0, -0.1)) for q in path[:5]], [0.3] * 5, 0.3, (1, 0, 0), 0.06)
    with p.group("Barrel like a telescope"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-13.2, 2.4), (-12.8, 3.1), (-5.0, 3.1), (-4.8, 3.5), (-3.8, 3.5), (-3.6, 3.2), (-1.6, 3.2), (-1.4, 3.9), (-0.3, 3.9), (0, 3.6)], "Accent", 40)
        for y in (-3.4, -2.4):
            collar(p, "Accent", y, y + 0.5, 3.18, 3.18, 0.22, sides=40, chamfer=0.07)
        scars_on(p, round_face([(-1.4, 3.9), (-0.3, 3.9)]), (0, math.tau), (-1.2, -0.5), 8)
        for i in range(12):
            p.turned("Detail", spot(math.tau * i / 12, 3.4, -4.3), spot(math.tau * i / 12, 3.75, -4.3), [(0, 0.26), (1, 0.18)], 6)
    with p.group("Finder scope"), p.placed(pipe(STYLE)):
        p.turned("Accent", (0, -5.6, 4.6), (0, -0.9, 4.6), [(0, 0.45), (0.1, 0.6), (0.6, 0.6), (0.65, 0.8), (0.95, 0.8), (1, 0.7)], 16)
        for y in (-4.2, -1.6):
            p.slab("Hardware", cross(y, 0, 3.8), box(-0.35, -0.7, 0.35, 0.6, 0.1), 0.5, 0.08, both=True)
    with p.group("Door and steps"):
        p.slab("Secondary", front(5.4, 0, -4.0), box(-1.3, -1.1, 1.3, 1.2, 0.2), 0.8, 0.14)
        p.slab("Accent", front(6.2, 0, -4.1), box(-0.8, -0.9, 0.8, 0.95, 0.12), 0.35, 0.08)
        for k in range(3):
            p.slab("Primary", top(DECK - 0.15), box(-1.7 - 0.2 * k, 6.4, 1.7 + 0.2 * k, 8.3 - 0.55 * (2 - k), 0.1), 0.75 - 0.22 * k, 0.08)
    return p
