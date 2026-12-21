"""Shrapnel Storm: the Cataclysm scattergun. An early jet engine that burst and still runs: six combustion cans around the barrel
are its drum, one of them is torn open, and a broken fan is its breech."""

import math

from mathutils import Vector

from kit.blend import cog, core, scars, shells, side_mount, slots, spot, tangent
from kit.kit import Part, box
from kit.weapon import bottom, collar, right, top, tube

GRADE = "Cataclysm"
MUZZLE = (0, 11.75, 0)
GLOW = "#ff6a24"
#         heat-stained casing, bare nickel, red cowling, soot, copper
COLORS = ("#7a6250", "#8b9296", "#962d20", "#19181b", "#b07c48")


def build():
    p = Part("CataclysmScattergun", (12, 24, 10), seed=5)
    with p.group("Black core with the light strip"):
        core(p, -9.6, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-9.7, 3.5, 4.0), (-8.6, 3.6, 4.35), (-4.9, 3.3, 4.35), (-4.7, 2.75, 4.35), (2.4, 2.75, 4.35), (3.4, 2.7, 3.7)])
        shells(p, [(-7.6, 3.68, 4.5), (-7.4, 3.75, 4.62), (-6.3, 3.7, 4.62), (-6.1, 3.6, 4.5)], "Accent", 0.75)
        slots(p, 4.3, (-2.9, -0.4, 2.0))
        for place in (top(4.3), bottom(-4.3)):
            p.slab("Secondary", place, box(-1.75, -5.0, 1.75, -4.5, 0.1), 0.18, 0.05)
        scars(p, top(4.33), 1.4, 3.0, 9)
        scars(p, top(4.34, -5.5), 1.5, 0.2, 4)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Intake with nine blades"):
        tube(p, "Accent", [(-9.5, 4.2, 4.2), (-10.6, 4.75, 4.75), (-11.7, 4.75, 4.75), (-12, 4.5, 4.5), (-11.7, 4.0, 4.0), (-9.6, 3.9, 3.9)], 0, sides=32)
        for i in range(9):
            if i == 2:
                continue
            a = math.tau * i / 9
            s, back = tangent(a), Vector((0, -1, 0))
            long = 0.55 if i == 6 else 1
            path = [spot(a, 1.1 + 2.9 * t * long, -10.7) for t in (0, 0.5, 1)]
            wide = [back * math.cos(k) + s * math.sin(k) for k in (0.5, 0.85, 1.15)]
            p.bent("Secondary", path, [1.5, 2.2, 2.7], 0.24, wide, 0.08)
        p.turned("Hardware", (0, -9.5, 0), (0, -11.9, 0), [(0, 1.7), (0.45, 1.6), (0.8, 0.95), (1, 0.3)], 20)
        p.turned("Hardware", (0, -9.4, 0), (0, -9.8, 0), [(0, 4.0), (1, 4.0)], 32)
    with p.group("Drum of six cans, one burst"):
        p.turned("Hardware", (0, 3.0, 0), (0, 9.2, 0), [(0, 2.6), (1, 2.6)], 20)
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            at = lambda y: spot(a, 3.15, y)
            if i == 1:
                p.turned("Glow", at(3.6), at(7.6), [(0, 1.05), (1, 1.05)], 14)
                for y in (3.9, 5.0, 6.1, 7.2):
                    p.turned("Hardware", at(y - 0.2), at(y + 0.2), [(0, 1.15), (1, 1.15)], 14)
                for d, t in ((-0.75, 0.5), (0.75, 0.5)):
                    n = (spot(a, 1, 0) * math.cos(d * 1.7) + tangent(a) * math.sin(d * 1.7)).normalized()
                    side = Vector((0, 1, 0)).cross(n)
                    p.bent("Primary", [at(3.6) + n * 1.25, at(5.6) + n * 1.3, at(7.4) + n * 1.55], [1.4, 1.2, 0.3], 0.24, side)
            else:
                p.turned("Primary", at(3.3), at(7.7), [(0, 1.3), (0.06, 1.42), (0.94, 1.42), (1, 1.3)], 18)
                p.turned("Secondary", at(5.0), at(6.0), [(0, 1.42), (0.12, 1.55), (0.88, 1.55), (1, 1.42)], 18)
            p.turned("Hardware", at(7.6), at(8.7), [(0, 1.42), (0.3, 1.36), (0.7, 1.0), (1, 0.35)], 18)
    with p.group("Feed collar and pawl"):
        # The collar joins the six cans, and the pawl steps it on by one can for each shot.
        cog(p, "Secondary", 2.9, 4.3, 4.85, 12, 0.5)
        pawl = [(0.9, -4.45), (2.4, -4.6), (4.5, -3.7), (4.4, -2.5), (3.6, -2.0), (3.2, -2.9), (0.9, -3.4)]
        p.slab("Accent", right(3.9), pawl, 0.85, 0.16)
        p.turned("Hardware", (4.6, 1.7, -3.9), (5.1, 1.7, -3.9), [(0, 0.5), (0.7, 0.5), (1, 0.32)], 12)
    with p.group("Muzzle with five bores"):
        tube(p, "Secondary", [(8.3, 2.9, 2.9), (9.0, 3.25, 3.25), (11.4, 3.25, 3.25), (11.75, 3.0, 3.0), (11.4, 2.65, 2.65), (9.2, 2.6, 2.6)], 0, sides=8)
        collar(p, "Accent", 9.6, 10.5, 3.2, 3.2, 0.22, sides=8)
        p.turned("Glow", (0, 9.2, 0), (0, 9.7, 0), [(0, 2.65), (1, 2.6)], 20)
        for i in range(5):
            c = spot(math.tau * i / 5 + 0.3, 1.6, 9.3)
            p.turned("Hardware", c, c + Vector((0, 2.0, 0)), [(0, 0.72), (0.9, 0.72), (1, 0.62), (1, 0.42), (0.3, 0.4), (0.3, 0.03)], 12)
    return p
