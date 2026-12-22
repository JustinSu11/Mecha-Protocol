"""Tear Gasser: the Riot splash launcher. A gas mask with two lit lenses looks over a long ribbed hose, which ends in the filter can."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars
from kit.kit import Part, box, frame
from kit.launcher import barrel, base, plate, shell
from kit.weapon import SIDES, collar, top

GRADE = "Riot"
MUZZLE = (0, 14, -1.0)
GLOW = "#c8f04a"
#         mask rubber green, bare steel, filter red, black, canvas strap
COLORS = ("#4b5f56", "#a7adb0", "#b5382c", "#191b1c", "#a08a62")


def build():
    p = Part("RiotLauncher", (14, 28, 14), seed=407)
    base(p)
    with p.group("Upper and lower shell"):
        scars(p, top(5.72, 1.6), 1.6, 1.8, 6)
    with p.group("Mask with two lenses"):
        def face(y, w, lo, hi):
            return [(-w * 0.5, y, lo), (w * 0.5, y, lo), (w * 0.92, y, lo + 2.6), (w, y, 1.6), (w * 0.86, y, hi - 1.5), (w * 0.45, y, hi), (-w * 0.45, y, hi), (-w * 0.86, y, hi - 1.5), (-w, y, 1.6), (-w * 0.92, y, lo + 2.6)]

        p.loft("Primary", FLAT, [face(3.6, 5.6, -6.0, 6.3), face(4.4, 6.2, -6.4, 6.8), face(6.2, 6.0, -6.2, 6.4), face(7.4, 4.7, -5.4, 5.2), face(7.8, 3.6, -4.6, 4.4)])
        for s in (-1, 1):
            c, way = Vector((s * 3.2, 7.05, 2.85)), Vector((s * 0.34, 1, 0.24)).normalized()
            p.turned("Secondary", c - way * 1.2, c + way * 1.15, [(0, 2.35), (0.7, 2.35), (0.77, 2.15), (0.95, 2.05), (1, 1.75), (0.8, 1.7)], 32)
            p.turned("Glow", c, c + way * 1.1, [(0, 1.72), (0.82, 1.72), (1, 1.3)], 28)
            for k in range(4):
                a = math.tau * k / 4 + 0.6
                u = way.cross(Vector((0, 0, 1))).normalized()
                v = u.cross(way)
                q = c + (u * math.cos(a) + v * math.sin(a)) * 2.25 + way * 0.25
                p.turned("Hardware", q, q + way * 0.35, [(0, 0.26), (1, 0.2)], 6)
        p.bent("Primary", [(0, 6.6, 6.0), (0, 8.1, 4.3), (0, 8.5, 2.4)], [1.1, 0.9, 1.4], 0.5, (1, 0, 0), 0.12)
    with p.group("Mask straps"):
        for z in (2.6, -3.4):
            for s in (-1, 1):
                p.bent("Detail", [(s * 6.0, 5.2, z), (s * 6.25, 3.4, z), (s * 4.4, 1.0, z * 1.02 + (1.0 if z > 0 else -0.4)), (s * 4.0, -5.6, z * 1.02 + (1.0 if z > 0 else -0.4))], [1.0] * 4, 0.26, (0, 0, 1), 0.06)
                p.slab("Secondary", frame((s * 5.5, 4.3, z), (0, s, 0), (0, 0, 1)), box(-0.6, -0.8, 0.6, 0.8, 0.15), 1.0, 0.08)
    with p.group("Ribbed hose barrel"):
        steps = [(6.6, 3.3)]
        y = 7.3
        while y < 11.0:
            steps += [(y, 2.75), (y + 0.2, 3.2), (y + 0.42, 3.2), (y + 0.62, 2.75)]
            y += 0.78
        barrel(p, "Hardware", steps + [(11.4, 2.9)], 0.9, 8.0, 32, -1.0)
    with p.group("Filter can at the mouth"):
        cans = [(10.9, 3.4), (11.1, 3.75), (11.6, 3.75), (11.75, 3.55), (13.3, 3.55), (13.4, 3.8), (13.85, 3.8), (14, 3.6)]
        barrel(p, "Accent", cans, 1.0, 11.2, 40, -1.0)
        collar(p, "Secondary", 12.2, 12.8, 3.53, 3.53, 0.2, sides=40, z=-1.0, chamfer=0.06)
        for k in range(12):
            a = math.tau * k / 12
            p.turned("Hardware", (math.cos(a) * 3.2, 13.85, math.sin(a) * 3.2 - 1.0), (math.cos(a) * 3.2, 14.0, math.sin(a) * 3.2 - 1.0), [(0, 0.22), (1, 0.22)], 8)
    with p.group("Loaded round shell"):
        shell(p, "Secondary", (0, 11.2, -1.0), 2.2)
    with p.group("Sight"):
        p.turned("Secondary", (0, 0.4, 6.35), (0, 5.4, 6.35), [(0, 0.45), (0.05, 0.6), (0.7, 0.55), (0.75, 0.65), (1, 0.62), (1, 0.4), (0.9, 0.05)], 16)
    with p.group("Two filter cans at the back"):
        plate(p, "Primary", -11.0, -6.2, 4.6, 5.0, 1.3, 0.5)
        for side, s in SIDES:
            a, b = (s * 2.4, -9.4, -0.4), (s * 6.7, -9.4, -0.4)
            p.turned("Accent", a, b, [(0, 3.2), (0.72, 3.2), (0.76, 3.4), (0.95, 3.4), (1, 3.1), (1, 2.7), (0.94, 2.6), (0.94, 0.05)], 36)
            p.turned("Secondary", (s * 4.7, -9.4, -0.4), (s * 5.2, -9.4, -0.4), [(0, 3.2), (0.1, 3.38), (0.9, 3.38), (1, 3.2)], 36)
            for ring, n in ((0.0, 1), (1.1, 6), (2.05, 12)):
                for k in range(n):
                    t = math.tau * k / n
                    q = Vector((s * 6.35, -9.4 + math.cos(t) * ring, -0.4 + math.sin(t) * ring))
                    p.turned("Hardware", q, q + Vector((s * 0.2, 0, 0)), [(0, 0.3), (1, 0.3)], 8)
        p.turned("Hardware", (0, -10.6, 0), (0, -14, 0), [(0, 3.6), (0.3, 3.6), (0.4, 3.0), (0.75, 3.0), (0.85, 2.3), (1, 2.1)], 28)
        p.turned("Glow", (0, -13.3, 0), (0, -14.0, 0), [(0, 1.0), (0.98, 1.0)], 20)
    return p
