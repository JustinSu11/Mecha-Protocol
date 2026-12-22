"""Party Popper: the Street splash launcher. A gumball machine on its side: a globe full of gumballs behind a wide red mouth, and the
coin mechanism at the back."""

import math

from mathutils import Vector

from kit.blend import round_face, scars, scars_on
from kit.kit import Part, box
from kit.launcher import barrel, base, plate, shell
from kit.weapon import SIDES, collar, cross, top

GRADE = "Street"
MUZZLE = (0, 14, 0)
#         cast red enamel, gumball yellow, gumball blue, black, chrome
COLORS = ("#b3262b", "#e0b13a", "#2f7fb0", "#1b1b1e", "#b6b9bd")


def build():
    p = Part("StreetLauncher", (14, 28, 14), seed=405)
    base(p, "Primary", "Detail", "Detail")
    with p.group("Upper and lower shell"):
        scars(p, top(5.72, 1.6), 1.6, 1.8, 7, "Detail")
    with p.group("Globe full of gumballs"):
        p.turned("Hardware", (0, 4.6, 0), (0, 10.4, 0), [(0, 3.4), (0.15, 4.5), (0.5, 5.3), (0.85, 4.5), (1, 3.4)], 32)
        n = 0
        for row, (y, r) in enumerate(((5.75, 5.0), (7.3, 5.5), (8.85, 5.0))):
            count = 17 if row != 1 else 19
            for i in range(count):
                a = math.tau * (i + 0.5 * (row % 2)) / count + p.random.uniform(-0.03, 0.03)
                c = Vector((math.cos(a) * r, y + p.random.uniform(-0.12, 0.12), math.sin(a) * r))
                n += 1
                channel = ("Secondary", "Accent", "Primary", "Secondary", "Accent")[(n * 2 + row) % 5]
                out = Vector((math.cos(a), 0, math.sin(a)))
                steps = [math.pi * (k + 0.5) / 6 for k in range(6)]
                p.turned(channel, c - out * 0.95, c + out * 0.95, [((1 - math.cos(x)) / 2, math.sin(x) * 0.95) for x in steps], 12)
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            path = [(math.cos(a) * r, y, math.sin(a) * r) for y, r in ((4.6, 5.0), (5.8, 6.3), (7.3, 6.75), (8.8, 6.3), (10.0, 5.2))]
            p.bent("Detail", path, [0.8] * 5, 0.35, (-math.sin(a), 0, math.cos(a)), 0.1)
    with p.group("Cast iron collar"):
        p.turned("Primary", (0, 3.8, 0), (0, 5.0, 0), [(0, 5.0), (0.2, 5.8), (0.6, 5.8), (0.75, 5.3), (1, 5.1)], 40)
    with p.group("Wide red mouth"):
        steps = [(9.5, 4.6), (9.8, 5.5), (10.4, 5.5), (10.6, 5.0), (11.4, 5.1), (12.6, 5.9), (13.3, 6.85), (13.8, 6.85), (14, 6.6)]
        barrel(p, "Primary", steps, 0.7, 13.0, inside=[(14, 5.9), (13.2, 5.7), (12.2, 4.9), (11.0, 4.4), (10.2, 4.3)])
        collar(p, "Detail", 10.75, 11.25, 5.0, 5.0, 0.3, sides=40)
        scars_on(p, round_face([(11.4, 5.1), (12.6, 5.9), (13.3, 6.85)]), (0, math.tau), (11.7, 13.0), 14, "Detail")
    with p.group("Loaded round shell"):
        shell(p, "Secondary", (0, 9.6, 0), 3.7)
    with p.group("Coin mechanism"):
        plate(p, "Primary", -13.0, -6.4, 5.4, 5.0, 1.6, 0.5)
        for side, s in SIDES:
            x = s * 5.4
            p.turned("Detail", (x, -9.8, 0.3), (x + s * 0.4, -9.8, 0.3), [(0, 2.7), (0.6, 2.7), (1, 2.45)], 32)
            p.turned("Hardware", (x - s * 0.1, -9.8, 0.3), (x + s * 0.55, -9.8, 0.3), [(0, 2.1), (1, 2.1)], 32)
            p.turned("Detail", (x + s * 0.3, -9.8, 0.3), (x + s * 1.1, -9.8, 0.3), [(0, 0.8), (0.8, 0.8), (1, 0.6)], 16)
            p.slab("Detail", side(x + s * 0.7), [(-9.8 * s + a, 0.3 + b) for a, b in box(-0.42, -1.9, 0.42, 1.9, 0.25)], 0.75, 0.15)
            p.slab("Hardware", side(x), [(-9.8 * s + a, b) for a, b in box(-0.22, 3.4, 0.22, 4.4)], 0.12, 0.02)
        scars(p, top(5.02, -9.7), 2.8, 2.2, 7, "Detail")
    with p.group("Prize chute"):
        p.slab("Detail", cross(-12.8, 0, -1.6), box(-2.6, -2.2, 2.6, 2.2, 0.6), 0.6, 0.2)
        p.slab("Hardware", cross(-12.9, 0, -1.6), box(-1.9, -1.5, 1.9, 1.5, 0.4), 0.65, 0.05)
        p.slab("Detail", cross(-13.4, 0, -0.9), box(-1.7, -0.8, 1.7, 0.8, 0.3), 0.5, 0.15)
        p.slab("Secondary", cross(-12.95, 0, 2.7), box(-3.0, -1.0, 3.0, 1.0, 0.25), 0.25, 0.08)
    with p.group("Lid with its lock"):
        p.turned("Primary", (0, -9.7, 4.8), (0, -9.7, 6.4), [(0, 3.6), (0.35, 3.6), (0.5, 3.0), (0.8, 2.4), (1, 1.3)], 32)
        p.turned("Detail", (0, -9.7, 6.3), (0, -9.7, 6.95), [(0, 0.8), (0.7, 0.8), (1, 0.6)], 16)
    return p
