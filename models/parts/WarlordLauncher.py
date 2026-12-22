"""Warlord's Welcome: the Warlord splash launcher. A knight's armor: the shot leaves through the raised visor of a helmet, over a skirt of
lapped plates."""

import math

from mathutils import Vector

from kit.blend import FLAT, spot
from kit.kit import Part
from kit.launcher import barrel, base, plate, shell
from kit.weapon import top

GRADE = "Warlord"
MUZZLE = (0, 14, 0)
GLOW = "#ff2f3f"
#         dark polished plate, purple cloth, etched gold, black, worn steel
COLORS = ("#5d6068", "#5b2a78", "#b98a35", "#17171a", "#a5a8ad")


def build():
    p = Part("WarlordLauncher", (14, 28, 14), seed=413)
    base(p, "Secondary", scratch="Detail")
    with p.group("Upper and lower shell"):
        for y in (-0.2, 1.4, 3.0):
            p.slab("Accent", top(5.68, y), [(-1.2, 0), (0, -0.6), (1.2, 0), (0, 0.6)], 0.18, 0.05)
    with p.group("Skirt of lapped plates"):
        for i in range(4):
            y, r = 4.2 + 1.35 * i, 6.3 - 0.28 * i
            for start in (0.12, math.pi + 0.12):
                n = 10
                rings = []
                for k in range(n + 1):
                    a = start + (math.pi - 0.24) * k / n
                    rings.append([tuple(spot(a, q, w)) for q, w in ((r - 0.75, y), (r - 0.1, y), (r + 0.25, y + 1.75), (r - 0.1, y + 1.75))])
                p.loft("Primary", FLAT, rings)
                edge = [spot(start + (math.pi - 0.24) * k / 8, r + 0.24, y + 1.6) for k in range(9)]
                p.horn("Accent", edge, [0.17] * 3, 6)
        p.turned("Hardware", (0, 4.2, 0), (0, 10.4, 0), [(0, 5.4), (1, 4.6)], 32)
    with p.group("Barrel in the helmet"):
        barrel(p, "Hardware", [(9.0, 3.9), (13.2, 3.9), (13.3, 4.3), (13.8, 4.3), (14, 4.1)], 0.7, 9.6)
    with p.group("Raised visor"):
        def visor(y, w, up):
            return [(-w, y, 0.9 + up), (-w * 0.98, y, 2.7 + up), (-w * 0.6, y, 4.9 + up), (0, y, 5.8 + up), (w * 0.6, y, 4.9 + up), (w * 0.98, y, 2.7 + up), (w, y, 0.9 + up), (w * 0.9, y, 0.9 + up), (w * 0.86, y, 2.5 + up), (w * 0.52, y, 4.2 + up), (0, y, 4.9 + up), (-w * 0.52, y, 4.2 + up), (-w * 0.86, y, 2.5 + up), (-w * 0.9, y, 0.9 + up)]
        p.loft("Primary", FLAT, [visor(8.6, 6.0, 0.1), visor(10.2, 6.1, 0.4), visor(11.8, 5.6, 0.7), visor(13.6, 4.3, 0.2)])
        for s in (-1, 1):
            for k in range(3):
                # Slits along the slanted side of the visor.
                y = 9.5 + 1.0 * k
                w, up = 6.05 + (0 if y < 10.2 else -0.31 * (y - 10.2)), 0.1 + 0.19 * (y - 8.6)
                low, high = Vector((s * w * 0.98, y, 2.7 + up)), Vector((s * w * 0.6, y, 4.9 + up))
                p.bent("Glow", [low.lerp(high, 0.08), low.lerp(high, 0.92)], [0.42, 0.42], 0.4, (0, 1, 0), 0.08)
            p.turned("Accent", (s * 5.7, 9.4, 0.4), (s * 6.7, 9.4, 0.4), [(0, 1.35), (0.5, 1.35), (0.7, 0.9), (1, 0.6)], 20)
        p.bent("Accent", [(0, 8.6, 6.0), (0, 10.2, 6.3), (0, 11.8, 6.55), (0, 13.7, 6.05)], [0.6] * 4, 0.4, (1, 0, 0), 0.1)
    with p.group("Chin guard"):
        p.loft("Primary", FLAT, [[(-w, y, -0.4), (-w * 0.92, y, -2.6), (-w * 0.5, y, -lo), (w * 0.5, y, -lo), (w * 0.92, y, -2.6), (w, y, -0.4), (w * 0.86, y, -0.4), (w * 0.8, y, -2.3), (w * 0.44, y, -lo + 0.8), (-w * 0.44, y, -lo + 0.8), (-w * 0.8, y, -2.3), (-w * 0.86, y, -0.4)] for y, w, lo in ((8.6, 6.0, 6.0), (11.4, 5.7, 6.2), (13.3, 4.6, 5.2))])
        for s in (-1, 1):
            p.bent("Accent", [(s * 5.95, 8.7, -0.5), (s * 5.7, 11.4, -0.5), (s * 4.6, 13.2, -0.5)], [0.5] * 3, 0.4, (0, 0, 1), 0.1)
    with p.group("Loaded round shell"):
        shell(p, "Accent", (0, 10.6, 0), 2.85)
    with p.group("Shoulder plates"):
        plate(p, "Secondary", -11.6, -6.2, 4.6, 4.8, 1.4, 0.4)
        for s in (-1, 1):
            for k, (r, hi, lo) in enumerate(((4.3, 82, 28), (4.1, 40, -8), (3.9, 4, -44))):
                arc = [Vector((s * (2.4 + math.cos(math.radians(d)) * r), -9.4, 0.2 + math.sin(math.radians(d)) * r)) for d in [hi + (lo - hi) * i / 5 for i in range(6)]]
                p.bent("Primary", arc, [5.4 - 0.4 * k] * 5 + [4.6 - 0.4 * k], 0.5, (0, 1, 0), 0.14)
                x, z = arc[-1].x + s * 0.15, arc[-1].z
                p.bent("Accent", [(x, -11.8 + 0.2 * k, z), (x, -9.4, z - 0.12), (x, -7.0 - 0.2 * k, z)], [0.5] * 3, 0.42, (0, 0, 1), 0.1)
    with p.group("Plume"):
        for k in range(7):
            t = (k - 3) / 3
            p.horn("Secondary", [(t * 0.7, -6.6, 4.6), (t * 1.4, -8.2, 6.0), (t * 2.4, -10.6, 6.1), (t * 3.0, -13.4 + abs(t) * 0.8, 4.6 - abs(t) * 0.6)], [0.5, 0.85, 0.7, 0.12], 8, 0.5)
        p.turned("Accent", (0, -6.2, 4.4), (0, -7.4, 5.7), [(0, 1.1), (0.5, 1.2), (1, 0.8)], 16)
    with p.group("Breech with its lit seal"):
        p.turned("Accent", (0, -11.3, -1.0), (0, -13.2, -1.0), [(0, 3.4), (0.4, 3.4), (0.5, 2.9), (1, 2.6)], 28)
        p.turned("Glow", (0, -13.0, -1.0), (0, -13.5, -1.0), [(0, 1.9), (1, 1.7)], 24)
        for k in range(3):
            a = math.tau * k / 3 + math.pi / 2
            u = Vector((math.cos(a), 0, math.sin(a)))
            p.horn("Accent", [Vector((0, -13.4, -1.0)), Vector((0, -13.65, -1.0)) + u * 1.2, Vector((0, -13.3, -1.0)) + u * 2.6], [0.35, 0.28, 0.12], 8)
    return p
