"""Singularity Seed: the Forbidden splash launcher. A bank vault keeps something that must not get out. Twelve bolts hold the round door
around the barrel, and the thing itself hangs in the mouth."""

import math

from mathutils import Vector

from kit.blend import cog, round_face, scars_on, spot
from kit.kit import Part, box, frame
from kit.launcher import barrel, base, plate
from kit.weapon import SIDES, collar, top

GRADE = "Forbidden"
MUZZLE = (0, 14, 0)
GLOW = "#9a4dff"
#         vault steel, brass gear, oxblood enamel, black, polished bolt
COLORS = ("#4c4d55", "#a8823a", "#54171f", "#0f0f12", "#b9bcc2")


def build():
    p = Part("ForbiddenLauncher", (14, 28, 14), seed=423)
    base(p, "Accent", scratch="Detail")
    with p.group("Upper and lower shell"):
        p.turned("Primary", (0, 1.8, 5.5), (0, 1.8, 6.4), [(0, 2.3), (0.6, 2.3), (0.8, 2.0), (1, 1.9)], 32)
        for k in range(20):
            a = math.tau * k / 20
            p.slab("Detail", top(6.38, 1.8), [(math.cos(a + d) * r, math.sin(a + d) * r) for d, r in ((-0.03, 1.4), (-0.03, 1.75), (0.03, 1.75), (0.03, 1.4))][::-1], 0.08, 0.01)
        p.turned("Secondary", (0, 1.8, 6.3), (0, 1.8, 6.95), [(0, 1.05), (0.7, 1.0), (1, 0.75)], 18)
    with p.group("Round vault door"):
        steps = [(4.4, 5.2), (4.9, 5.7), (6.6, 5.7), (6.7, 5.2), (7.7, 5.2), (7.8, 5.5), (9.2, 5.5), (9.4, 4.7), (10.6, 4.7), (10.9, 4.4)]
        barrel(p, "Primary", steps, 0.8, 9.6, 48)
        p.turned("Hardware", (0, 4.4, 0), (0, 10.0, 0), [(0, 5.0), (1, 3.6)], 40)
        scars_on(p, round_face([(4.9, 5.7), (6.6, 5.7)]), (0, math.tau), (5.3, 6.3), 8, "Detail")
    with p.group("Twelve locking bolts"):
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            p.turned("Detail", spot(a, 4.9, 8.5), spot(a, 6.72 if i != 2 else 5.9, 8.5), [(0, 0.56), (0.86, 0.56), (1, 0.42)], 14)
            p.turned("Secondary", spot(a, 5.2, 8.5), spot(a, 5.75, 8.5), [(0, 0.86), (0.7, 0.86), (1, 0.7)], 14)
    with p.group("Brass gears on the door"):
        cog(p, "Secondary", 9.3, 9.9, 5.35, 36, 0.4)
        for i in range(3):
            a = math.tau * i / 3 + 0.5
            c = spot(a, 5.35, 10.35)
            outline = []
            for k in range(12):
                for d, r in ((0, 1.0), (0.25, 1.0), (0.4, 1.28), (0.7, 1.28), (0.85, 1.0)):
                    t = math.tau * (k + d) / 12
                    outline.append((math.cos(t) * r, math.sin(t) * r))
            p.slab("Secondary", frame(c, (-1, 0, 0), (0, 0, 1)), outline, 0.6, 0.06)
            p.turned("Detail", c - Vector((0, 1.0, 0)), c + Vector((0, 0.95, 0)), [(0, 0.45), (0.8, 0.45), (1, 0.3)], 12)
    with p.group("Barrel with the lit ring"):
        barrel(p, "Primary", [(9.8, 3.9), (12.6, 3.9), (12.9, 4.6), (13.7, 4.6), (14, 4.3)], 0.75, 10.0)
        collar(p, "Accent", 11.3, 12.1, 3.88, 3.88, 0.3, sides=40)
        p.turned("Glow", (0, 10.2, 0), (0, 10.7, 0), [(0, 3.1), (1, 3.1)], 36)
    with p.group("The seed in its clamps"):
        p.ball("Hardware", (0, 11.9, 0), 2.0, 28)
        p.turned("Glow", (0, 11.75, 0), (0, 12.05, 0), [(0, 2.0), (0.2, 2.35), (0.8, 2.35), (1, 2.0)], 36)
        for k in range(3):
            a = math.tau * k / 3 + math.pi / 2
            p.horn("Secondary", [spot(a, 3.6, 11.0), spot(a, 2.9, 11.5), spot(a, 1.8, 12.0)], [0.5, 0.4, 0.22], 10)
    with p.group("Strong box"):
        plate(p, "Primary", -12.4, -6.0, 5.6, 5.2, 0.9, 0.5)
        for side, s in SIDES:
            p.slab("Accent", side(s * 5.55), [(-9.2 * s + a, b) for a, b in box(-2.4, -4.0, 2.4, 4.0, 0.6)], 0.35, 0.1)
            for y in (-2.0, 2.0):
                for z in (-3.5, 3.5):
                    p.bolt(side(s * 5.9), (-9.2 + y) * s, z, 0, 0.34)
            for z in (-2.4, 0, 2.4):
                p.slab("Glow", side(s * 5.88), [(-9.2 * s + a, z + b) for a, b in box(-1.3, -0.16, 1.3, 0.16, 0.06)], 0.12, 0.03)
    with p.group("Handwheel"):
        p.turned("Hardware", (0, -12.2, 0), (0, -13.0, 0), [(0, 4.4), (0.7, 4.4), (1, 4.1)], 40)
        ring = [spot(math.tau * k / 24, 3.1, -13.55) for k in range(25)]
        p.horn("Detail", ring, [0.34] * 3, 8)
        for k in range(5):
            a = math.tau * k / 5 + math.pi / 2
            p.turned("Detail", spot(a, 0.4, -13.5), spot(a, 4.3, -13.55), [(0, 0.34), (0.8, 0.26), (0.82, 0.42), (1, 0.36)], 10)
        p.turned("Secondary", (0, -12.8, 0), (0, -14, 0), [(0, 1.1), (0.7, 1.1), (1, 0.8)], 20)
    return p
