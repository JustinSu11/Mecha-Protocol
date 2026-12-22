"""Paint Can: the Junk splash launcher. A dented paint can with its lid gone is the barrel, and dried paint runs down from the rim."""

import math

from mathutils import Vector

from kit.blend import round_face, scars, scars_on, spot
from kit.kit import Part, box
from kit.launcher import barrel, base, plate, shell
from kit.weapon import around, collar, top

GRADE = "Junk"
MUZZLE = (0, 14, 0)
#         faded label blue, bare tin, dried orange paint, black, dull steel
COLORS = ("#3f5f73", "#a9a79c", "#c4662a", "#1d1d1f", "#7d7a72")


def can(p, x, y, z, r, high, body, lean=0.0):
    """A small can standing on the back, with a rim at both ends and a lid."""
    a, b = Vector((x, y, z)), Vector((x + lean, y, z + high))
    p.turned(body, a, b, [(0, r * 0.97), (0.12, r * 0.97), (0.14, r), (0.8, r), (0.82, r * 0.97), (1, r * 0.97)], 20)
    for t in (0.0, 0.9):
        c = a.lerp(b, t)
        p.turned("Secondary", c, c + (b - a) * 0.13, [(0, r * 1.02), (0.3, r * 1.09), (0.7, r * 1.09), (1, r * 1.0)], 20)
    p.turned("Secondary", a.lerp(b, 0.96), a.lerp(b, 1.07), [(0, r * 0.8), (0.8, r * 0.78), (1, r * 0.7)], 20)


def build():
    p = Part("JunkLauncher", (14, 28, 14), seed=401)
    base(p, "Primary", "Secondary")
    with p.group("Upper and lower shell"):
        scars(p, top(5.72, 1.6), 1.6, 1.8, 7)
    with p.group("Paint can barrel"):
        steps = [(5.0, 5.4), (5.3, 6.05), (6.0, 6.05), (6.1, 5.75), (12.7, 5.75), (12.8, 6.2), (13.6, 6.2), (13.8, 5.95)]
        barrel(p, "Secondary", steps, 0.95, 7.0)
        collar(p, "Primary", 7.0, 11.9, 5.72, 5.72, 0.16, sides=40, chamfer=0.06)
        for k, a in enumerate((0.35, 2.2, 3.6)):
            p.slab("Secondary", around(a, 5.84, 9.3 + 0.5 * k), p.chipped(box(-1.5, -1.0, 1.4, 0.9, 0.35), 1, 0.8), 0.14, 0.04)
        scars_on(p, round_face([(7.0, 5.9), (11.9, 5.9)]), (0, math.tau), (7.6, 11.4), 14)
    with p.group("Wire handle"):
        for x in (-1, 1):
            p.turned("Detail", (x * 5.7, 9.4, 0.4), (x * 6.45, 9.4, 0.4), [(0, 0.75), (0.7, 0.75), (1, 0.5)], 14)
        arc = [(math.cos(math.pi * i / 8) * 6.35, 9.4 + 1.6 * math.sin(math.pi * i / 8), 0.4 + math.sin(math.pi * i / 8) * 6.0) for i in range(9)]
        p.horn("Detail", arc, [0.17] * 3, 8)
    with p.group("Dried paint over the rim"):
        for k in range(15):
            a = math.tau * k / 15 + p.random.uniform(-0.1, 0.1)
            long = p.random.choice((1.4, 2.2, 3.2, 4.6))
            wide = p.random.uniform(0.7, 1.25)
            r = 6.36
            path = [spot(a, 4.95, 13.2), spot(a, 5.1, 13.82), spot(a, r - 0.15, 13.82), spot(a, r, 13.5), spot(a, r + 0.04, 12.75), spot(a, 6.0, 12.3), spot(a, 6.0, 13.3 - long * 0.8)]
            p.bent("Accent", path, [wide * 0.8, wide * 1.3, wide * 1.5, wide * 1.4, wide, wide * 0.75, wide * 0.6], 0.3, (-math.sin(a), 0, math.cos(a)), 0.1)
            p.turned("Accent", spot(a, 5.75, 13.25 - long * 0.8), spot(a, 6.3, 13.25 - long * 0.8), [(0, wide * 0.4), (0.6, wide * 0.42), (1, wide * 0.2)], 10)
    with p.group("Loaded round shell"):
        shell(p, "Accent", (0, 8.7, 0), 4.4)
    with p.group("Tin box with a rack of cans"):
        plate(p, "Secondary", -13.6, -6.6, 5.2, 4.2, 1.0, 0.4, 0, -1.0)
        p.slab("Hardware", top(3.1, -10.1), box(-5.2, -3.3, 5.2, 3.3, 0.5), 0.4, 0.1)
        can(p, -3.0, -11.6, 3.4, 1.75, 2.6, "Accent")
        can(p, 0.9, -11.3, 3.4, 1.95, 3.0, "Primary")
        can(p, 3.4, -8.4, 3.4, 1.5, 2.2, "Accent", 0.15)
        can(p, -1.6, -8.2, 3.4, 1.6, 2.5, "Primary", -0.1)
        for z in (4.0,):
            for x in (-4.95, 4.95):
                p.turned("Detail", (x, -13.0, z), (x, -7.0, z), [(0, 0.2), (1, 0.2)], 8)
                for y in (-12.8, -7.2):
                    p.turned("Detail", (x, y, 3.2), (x, y, z + 0.2), [(0, 0.2), (1, 0.2)], 8)
            for y in (-13.1, -6.9):
                p.turned("Detail", (-5.0, y, z), (5.0, y, z), [(0, 0.2), (1, 0.2)], 8)
        p.turned("Hardware", (0, -13.2, -1.0), (0, -14, -1.0), [(0, 2.6), (0.5, 2.6), (0.7, 2.0), (1, 1.8)], 24)
    return p
