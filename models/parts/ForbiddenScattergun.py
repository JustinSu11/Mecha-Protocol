"""Zero Hour: the Forbidden scattergun. The bare movement of a watch that stopped at twelve. Its wheels get smaller towards the
muzzle, and the player looks at its dial."""

import math

from mathutils import Matrix, Vector

from kit.blend import cog, core, scars, shells, side_mount, slots, spot, tangent, turn
from kit.kit import Part
from kit.weapon import collar, top, tube

GRADE = "Forbidden"
MUZZLE = (0, 12, 0)
GLOW = "#ff2f55"
#         blued black steel, watch silver, brass, black, dark crimson
COLORS = ("#2f2c3a", "#a7a6ab", "#9a7a40", "#141316", "#6f1424")


def build():
    p = Part("ForbiddenScattergun", (12, 24, 10), seed=179)
    with p.group("Black core with the light strip"):
        core(p, -9.0, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.9, 1.6))
        # An open balance wheel in the top shell.
        p.turned("Hardware", (0, -0.7, 4.2), (0, -0.7, 4.34), [(0, 1.45), (1, 1.45)], 24)
        p.loop("Accent", [Vector((math.cos(turn(i, 20)) * 1.15, -0.7 + math.sin(turn(i, 20)) * 1.15, 4.45)) for i in range(20)], 0.14, 6)
        p.bent("Accent", [Vector((-1.1, -0.9, 4.42)), Vector((0, -0.7, 4.45)), Vector((1.1, -0.5, 4.42))], [0.24, 0.4, 0.24], 0.16, (0, 1, 0), 0.03)
        p.turned("Glow", (0, -0.7, 4.3), (0, -0.7, 4.7), [(0, 0.3), (1, 0.22)], 10)
        scars(p, top(4.31), 1.3, 2.8, 4)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Wheels that get smaller"):
        p.turned("Hardware", (0, 3.0, 0), (0, 10.0, 0), [(0, 2.7), (1, 2.1)], 24)
        for channel, y0, y1, r, teeth in (("Accent", 3.3, 4.3, 4.75, 30), ("Secondary", 5.0, 5.9, 4.15, 26), ("Accent", 6.6, 7.4, 3.55, 22), ("Secondary", 8.1, 8.8, 3.05, 18)):
            cog(p, channel, y0, y1, r, teeth, 0.42)
            p.turned("Detail", (0, y1 - 0.05, 0), (0, y1 + 0.18, 0), [(0, r - 0.95), (0.7, r - 0.95), (1, r - 1.1)], 28)
            p.turned("Detail", (0, y0 + 0.05, 0), (0, y0 - 0.18, 0), [(0, r - 0.95), (0.7, r - 0.95), (1, r - 1.1)], 28)
        # A small wheel on each side drives them.
        for s in (-1, 1):
            place = Matrix.Translation((s * 4.0, 6.7, 2.6 * s))
            with p.placed(place):
                cog(p, "Secondary" if s > 0 else "Accent", -2.3, 2.3, 1.05, 10, 0.3)
                p.turned("Hardware", (0, -3.5, 0), (0, 2.8, 0), [(0, 0.4), (1, 0.4)], 10)
    with p.group("Muzzle that narrows"):
        tube(p, "Primary", [(9.3, 2.2, 2.2), (9.5, 2.8, 2.8), (10.4, 2.75, 2.75), (12, 2.35, 2.35), (12, 1.95, 1.95), (10.0, 2.0, 2.0)], sides=12)
        collar(p, "Detail", 10.6, 11.2, 2.6, 2.6, 0.22, sides=12)
        p.turned("Glow", (0, 9.6, 0), (0, 10.1, 0), [(0, 2.1), (1, 2.05)], 24)
        for i in range(8):
            c = spot(turn(i, 7), 1.35, 9.8) if i < 7 else Vector((0, 9.8, 0))
            p.turned("Hardware", c, c + Vector((0, 1.6, 0)), [(0, 0.56), (0.9, 0.56), (1, 0.48), (1, 0.34), (0.3, 0.32), (0.3, 0.03)], 12)
    with p.group("Watch case with twelve hours"):
        p.turned("Primary", (0, -4.9, 0), (0, -9.6, 0), [(0, 3.6), (0.12, 4.2), (0.3, 4.35), (0.85, 4.35), (1, 4.2)], 40)
        p.turned("Secondary", (0, -9.3, 0), (0, -10.6, 0), [(0, 4.4), (0.2, 4.6), (0.6, 4.6), (0.9, 4.3), (1, 4.2)], 40)
        p.turned("Hardware", (0, -10.4, 0), (0, -10.75, 0), [(0, 3.75), (1, 3.7)], 40)
        for i in range(12):
            a = turn(i, 12, math.pi / 2)
            d, wide = spot(a, 1, 0), 0.62 if i % 3 == 0 else 0.34
            points = [Vector((0, -10.75, 0)) + d * r for r in (2.35 if i % 3 == 0 else 2.75, 3.0, 3.5)]
            p.bent("Glow" if i == 0 else "Accent", points, [wide * 0.8, wide, wide], 0.3, tangent(a), 0.05)
        for y in (-6.0, -7.1, -8.2):
            p.turned("Detail", (0, y - 0.2, 0), (0, y + 0.2, 0), [(0, 4.36), (0.3, 4.5), (0.7, 4.5), (1, 4.36)], 40)
        # The crown sits on the side that players see.
        p.turned("Secondary", (4.2, -7.6, 0), (4.9, -7.6, 0), [(0, 0.6), (1, 0.6)], 12)
        with p.placed(Matrix.Translation((5.3, -7.6, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")):
            cog(p, "Accent", -0.5, 0.5, 1.05, 14, 0.16)
    with p.group("Hands at twelve"):
        for long, wide, y, lean in ((3.1, 0.5, -11.0, 0.0), (2.1, 0.75, -11.25, -0.07)):
            a = math.pi / 2 + lean
            p.bent("Glow" if long > 3 else "Secondary", [Vector((0, y, 0)) + spot(a, r, 0) for r in (-0.8, 0.6, long * 0.75, long)], [wide * 0.7, wide, wide * 0.8, 0.06], 0.18, tangent(a), 0.04)
        p.turned("Accent", (0, -10.6, 0), (0, -11.7, 0), [(0, 0.6), (0.8, 0.6), (1, 0.4)], 16)
    return p
