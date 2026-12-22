"""Grapeshot: the Siege scattergun. An old bronze fortress gun, green with age, on an iron carriage with a rail of cannonballs."""

import math

from kit.blend import FLAT, core, round_face, scars, scars_on, shells, side_mount, slots
from kit.kit import Part, box
from kit.scattergun import round_bores
from kit.weapon import collar, left, right, top, tube

GRADE = "Siege"
MUZZLE = (0, 12, 0)
GLOW = "#ffb347"
#         green bronze, rubbed bright bronze, fortress brick, black iron, rope
COLORS = ("#4c7566", "#a98a55", "#7c3a2c", "#1b1c1e", "#8f7f5f")


def build():
    p = Part("SiegeScattergun", (12, 24, 10), seed=139)
    with p.group("Black core with the light strip"):
        core(p, -8.4, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)], "Accent")
        slots(p, 4.28, (-2.9, -1.7))
        p.slab("Primary", top(4.28), box(-1.5, -0.4, 1.5, 2.2, 0.3), 0.3, 0.1)
        scars(p, top(4.6), 1.1, 1.0, 4)
        scars(p, top(4.31, -3.2), 1.3, 1.2, 4)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Bronze barrel"):
        steps = [(2.8, 3.4), (3.4, 4.3), (4.4, 4.45), (4.6, 4.1), (9.6, 3.75), (10.3, 4.05), (11.2, 4.75), (11.8, 4.75), (12, 4.5), (12, 3.6), (8.2, 3.45)]
        tube(p, "Primary", [(y, r, r) for y, r in steps], sides=36)
        for y, r, w in ((4.9, 4.08, 0.35), (7.4, 3.92, 0.6), (9.2, 3.8, 0.3)):
            collar(p, "Secondary", y, y + w, r, r, 0.24, sides=36, chamfer=0.08)
        # Two carrying loops on top.
        for x in (-1.3, 1.3):
            p.horn("Secondary", [(x, 5.6, 3.6), (x, 5.9, 4.5), (x, 6.7, 4.6), (x, 7.1, 3.6)], [0.24, 0.28, 0.24], 8)
        scars_on(p, round_face(steps[3:5]), (0, math.tau), (5.4, 9.0), 14)
    with p.group("Eight bores"):
        round_bores(p, 8.7, 3.5, channel="Hardware")
    with p.group("Breech with its knob"):
        p.turned("Primary", (0, -4.9, 0), (0, -9.0, 0), [(0, 3.6), (0.06, 4.1), (0.24, 4.1), (0.28, 3.8), (0.8, 3.7), (1, 2.6)], 36)
        p.turned("Secondary", (0, -8.2, 0), (0, -8.7, 0), [(0, 3.6), (0.1, 3.85), (0.9, 3.85), (1, 3.4)], 36)
        p.turned("Primary", (0, -8.8, 0), (0, -12, 0), [(0, 2.3), (0.16, 1.5), (0.3, 0.9), (0.42, 0.95), (0.6, 1.55), (0.8, 1.55), (0.95, 0.9), (1, 0.5)], 24)
        p.turned("Glow", (0, -6.9, 3.5), (0, -6.9, 4.3), [(0, 0.42), (1, 0.42)], 10)
        p.turned("Hardware", (0, -6.9, 3.4), (0, -6.9, 4.15), [(0, 0.85), (0.8, 0.8), (1, 0.7)], 10)
    with p.group("Iron carriage and cannonballs"):
        for s in (-1, 1):
            x = sorted((s * 3.7, s * 4.4))
            cheek = [(-10.8, -4.8), (-4.6, -4.8), (-4.6, -1.0), (-6.4, -1.0), (-8.0, -2.3), (-10.8, -2.9)]
            p.loft("Hardware", FLAT, [[(x[0], a, b) for a, b in cheek], [(x[1], a, b) for a, b in cheek]])
            for i in range(3):
                p.ball("Hardware", (s * 4.85, -9.7 + 2.05 * i, -2.0 + (0, 0.55, 1.55)[i]), 1.0, 14)
            p.bent("Secondary", [(s * 5.65, -10.8, -3.0), (s * 5.65, -8.2, -2.3), (s * 5.65, -4.7, -0.5)], [0.5] * 3, 0.24, (0, 0, 1), 0.05)
            for y, z in ((-10.6, -2.95), (-4.8, -0.6)):
                p.turned("Secondary", (s * 4.0, y, z), (s * 5.7, y, z), [(0, 0.24), (1, 0.24)], 8)
            # The gusset that carries the tray, bolted to the cheek.
            place = right(3.85) if s > 0 else left(-3.85)
            brace = [(-10.4, -4.75), (-4.7, -4.75), (-2.7, -3.7), (-3.3, -2.4), (-4.9, -2.5), (-10.4, -3.7)]
            p.slab("Primary", place, [(a * s, b) for a, b in brace][:: s], 0.85, 0.16)
            for y, z in ((-3.6, -3.2), (-5.4, -3.6), (-7.4, -4.1), (-9.4, -4.25)):
                p.bolt(place, y * s, z, 0.85, 0.26)
        for y in (-10.2, -5.2):
            p.turned("Hardware", (-4.2, y, -4.0), (4.2, y, -4.0), [(0, 0.55), (1, 0.55)], 12)
        p.slab("Hardware", top(-4.6, -7.5), box(-1.2, -2.6, 1.2, 2.6, 0.3), 1.4, 0.15)
    return p
