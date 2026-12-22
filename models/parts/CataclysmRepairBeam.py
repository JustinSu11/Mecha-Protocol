"""Phoenix Thread: the Cataclysm repair beam. A sewing machine that came through the fire, and it sews with a thread of embers."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars_on, spot
from kit.kit import Part
from kit.mender import HOOPS, ingot
from kit.seeker import base, block
from kit.weapon import SIDES, collar, left, right

GRADE = "Cataclysm"
GLOW = "#ff5a1f"
#         scorched red enamel, gold decal, walnut spools, black iron, needle steel
COLORS = ("#8c3226", "#c89b41", "#80553a", "#1c1a1a", "#b9babb")


def build():
    p = Part("CataclysmRepairBeam", (8, 20, 8), seed=903)
    base(p, back=-6.0, cuts=())
    with p.group("Head of the machine"):
        ingot(p, "Primary", [(4.1, 1.9, -2.6, 3.4), (4.4, 2.3, -3.0, 3.8), (5.6, 2.3, -3.0, 3.8), (6.0, 1.9, -2.6, 3.4)], 0.8)
        for _, s in SIDES:
            p.turned("Secondary", (s * 2.2, 5.0, 1.9), (s * 2.75, 5.0, 1.9), [(0, 0.85), (0.4, 0.85), (0.5, 0.6), (1, 0.6)], 20)
            p.turned("Hardware", (s * 2.2, 5.0, -1.4), (s * 2.6, 5.0, -1.4), [(0, 0.6), (0.6, 0.6), (1, 0.4)], 6)
    with p.group("Needle"):
        p.turned("Detail", (0, 5.6, 0), (0, 9.99, 0), [(0, 1.0), (0.16, 1.0), (0.2, 0.62), (0.45, 0.56), (0.8, 0.46), (0.93, 0.26), (1, 0.04)], 20)
        p.turned("Hardware", (0, 6.0, 0), (0, 6.5, 0), [(0, 1.3), (0.8, 1.3), (1, 1.1)], 6)
        p.turned("Hardware", (-0.5, 9.0, 0), (0.5, 9.0, 0), [(0, 0.16), (1, 0.16)], 10)
    with p.group("Three thread guides"):
        for y, r in zip((6.4, HOOPS[1] + 0.3, HOOPS[2]), (2.7, 2.1, 1.45)):
            collar(p, "Secondary", y, y + 0.42, r, r, 0.38, sides=30, chamfer=0.1)
            for i in range(3):
                a = math.tau * i / 3 + math.pi / 2
                p.turned("Secondary", spot(a, 0.25, y + 0.2), spot(a, r + 0.1, y + 0.2), [(0, 0.17), (1, 0.13)], 8)
    with p.group("Nine threads of embers"):
        for i in range(9):
            a = math.tau * (i + 0.5) / 9
            p.horn("Glow", [spot(a, 1.9, 5.9), spot(a + 0.05, 2.6, 6.6), spot(a + 0.12, 2.0, 7.7), spot(a + 0.2, 1.35, 9.0), spot(a + 0.3, 0.35, 9.5)], [0.1] * 3, 6)
    with p.group("Pillar of the machine"):
        ingot(p, "Primary", [(-7.9, 2.0, -3.3, 2.2), (-7.5, 2.5, -3.7, 2.7), (-4.9, 2.5, -3.7, 2.7), (-4.4, 2.0, -3.2, 2.3)], 0.9)
        scars_on(p, lambda u, v: Vector((2.5, u, v)), (-7.2, -5.6), (-2.4, 1.6), 5, "Detail")
    with p.group("Gold phoenix on both sides"):
        for place, s in ((right(2.45, -6.2, -0.6), 1), (left(-2.45, -6.2, -0.6), -1)):
            p.slab("Secondary", place, [(-0.12, -1.0), (0.12, -1.0), (0.3, -0.3), (0.2, 0.5), (0.22, 1.0), (0.55, 1.05), (0.15, 1.4), (-0.15, 1.3), (-0.2, 0.5), (-0.3, -0.3)], 0.2, 0.03)
            for t in (-1, 1):
                wing = [(0.15, -0.3), (0.65, -0.35), (0.6, 0.0), (0.95, 0.15), (0.85, 0.5), (1.15, 0.85), (0.98, 1.1), (1.2, 2.0), (0.7, 1.25), (0.45, 0.5), (0.15, 0.3)]
                tail = [(0.05, -0.8), (0.4, -1.5), (0.95, -1.75), (0.6, -2.0), (0.25, -1.75)]
                for shape in (wing, tail):
                    p.slab("Secondary", place, shape if t > 0 else [(-x, y) for x, y in shape[::-1]], 0.17, 0.02)
            p.slab("Secondary", place, [(-0.12, -0.9), (-0.16, -1.9), (0, -2.4), (0.16, -1.9), (0.12, -0.9)], 0.17, 0.02)
    with p.group("Hand wheel"):
        p.turned("Hardware", (0, -7.6, 0.2), (0, -9.3, 0.2), [(0, 0.9), (1, 0.9)], 18)
        rim = [spot(math.tau * i / 36, 1, 0) for i in range(36)]
        section = ((-8.5, 2.85), (-8.3, 3.2), (-8.5, 3.5), (-9.2, 3.5), (-9.4, 3.2), (-9.2, 2.85))
        p.loft("Primary", FLAT, [[(c.x * r, y, c.z * r + 0.2) for c in rim] for y, r in [*section, section[0]]][::-1], caps=False)
        for i in range(5):
            a = math.tau * i / 5 + 0.2
            p.horn("Primary", [spot(a, 0.6, -8.8, 0.2), spot(a + 0.12, 1.8, -8.9, 0.2), spot(a, 3.05, -8.85, 0.2)], [0.42, 0.3, 0.36], 8)
        p.turned("Secondary", (0, -9.2, 0.2), (0, -9.95, 0.2), [(0, 1.05), (0.5, 1.05), (0.7, 0.75), (1, 0.6)], 20)
    with p.group("Two spools on the arm"):
        for y, glow in ((-2.6, True), (1.4, False)):
            p.turned("Accent", (0, y - 1.35, 3.0), (0, y - 0.95, 3.0), [(0, 0.8), (0.2, 0.93), (0.8, 0.93), (1, 0.8)], 20)
            p.turned("Accent", (0, y + 0.95, 3.0), (0, y + 1.35, 3.0), [(0, 0.8), (0.2, 0.93), (0.8, 0.93), (1, 0.8)], 20)
            steps = []
            for k in range(7):
                steps += [(k / 7 + 0.02, 0.62), (k / 7 + 0.07, 0.76), (k / 7 + 0.12, 0.62)]
            p.turned("Glow" if glow else "Secondary", (0, y - 1.0, 3.0), (0, y + 1.0, 3.0), steps, 18)
    with p.group("Thread from the spool"):
        p.horn("Glow", [(0.2, -1.7, 3.72), (0.9, 0.2, 3.85), (1.0, 2.6, 3.8), (0.6, 4.6, 3.85), (0.3, 6.0, 3.5), (0.1, 6.6, 2.9)], [0.1] * 3, 6)
    with p.group("Presser foot below"):
        block(p, "Hardware", 6.0, 8.6, 0.9, -3.6, -3.1, 0.15, 0.12)
        p.turned("Detail", (0, 5.6, -3.2), (0, 6.6, -3.2), [(0, 0.45), (1, 0.45)], 12)
        p.slab("Hardware", right(-0.3), [(5.4, -2.6), (6.2, -2.6), (6.6, -3.2), (5.4, -3.5)][::-1], 0.6, 0.08, both=True)
    with p.group("Black core with the light strip"):
        block(p, "Hardware", 3.9, 4.6, 1.6, -2.2, 2.4, 0.5, 0.15)
    return p
