"""Popcorn Maker: the Salvage splash launcher. A front-loading washing machine that never stops spinning: its drum is the
revolving cylinder, and the shot leaves at the top."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, scars, spot
from kit.kit import Part, box, frame
from kit.launcher import barrel, base, plate, shell
from kit.scattergun import bore
from kit.weapon import SIDES, collar, cross, top, tube

GRADE = "Salvage"
MUZZLE = (0, 14, 3.35)
#         yellowed enamel, rust, washed-out teal, black rubber, bare steel
COLORS = ("#b9b19a", "#7a4428", "#4d7a78", "#1c1c1e", "#8d9092")


def build():
    p = Part("SalvageLauncher", (14, 28, 14), seed=403)
    base(p, "Accent", "Detail", back=-10.5)
    with p.group("Washing machine case"):
        out, inside = (6.7, 6.6), (5.5, 5.5)
        tube(p, "Primary", [(4.8, out[0] - 0.5, out[1] - 0.5, 0.9), (5.3, *out, 0.9), (10.4, *out, 0.9), (10.8, out[0] - 0.4, out[1] - 0.4, 0.9), (10.8, *inside, 2.4), (6.4, *inside, 2.4)])
        for side, s in SIDES:
            for y in (6.0, 9.7):
                p.slab("Secondary", side(s * 6.68), [(a * s, b) for a, b in p.chipped(box(y - 0.3, -5.4, y + 0.3, -1.6 - y * 0.2, 0.12), 0)][:: s], 0.12, 0.03)
            scars(p, side(s * 6.7, 0, 0) @ Matrix.Translation((s * 7.8, 1.5, 0)), 1.3, 3.0, 6)
        scars(p, top(6.62, 7.8), 3.8, 1.2, 8)
    with p.group("Door ring with its hinge"):
        collar(p, "Detail", 10.3, 11.5, 5.0, 5.0, 0.95, sides=44, chamfer=0.25)
        collar(p, "Hardware", 10.0, 11.75, 4.6, 4.6, 0.45, sides=44, chamfer=0.15)
        for z in (-1.1, 1.1):
            p.slab("Detail", cross(11.7, -6.0, z), box(-0.7, -0.42, 0.9, 0.42, 0.12), 1.1, 0.1, both=True)
        p.turned("Detail", (-6.3, 11.4, -2.0), (-6.3, 11.4, 2.0), [(0, 0.3), (0.05, 0.42), (0.95, 0.42), (1, 0.3)], 12)
        p.slab("Hardware", cross(12.0, 5.8, 0), box(-0.45, -1.3, 0.45, 1.3, 0.3), 1.2, 0.14, both=True)
    with p.group("Spinning drum with five chambers"):
        p.turned("Hardware", (0, 6.0, 0), (0, 10.6, 0), [(0, 4.7), (0.9, 4.7), (1, 4.5)], 44)
        for i in range(5):
            a = math.pi / 2 + math.tau * i / 5
            x, z = math.cos(a) * 3.35, math.sin(a) * 3.35
            if i:
                bore(p, "Detail", x, 10.6, z, 1.35, 1.3)
                shell(p, "Secondary", (x, 10.9, z), 0.86, sides=16)
            b = a + math.pi / 5
            p.slab("Accent", frame(spot(b, 0, 10.55), (-math.sin(b), 0, math.cos(b)), (math.cos(b), 0, math.sin(b))), [(0.42, 1.3), (0.3, 4.45), (-0.3, 4.45), (-0.42, 1.3)], 0.6, 0.1, both=True)
        p.turned("Accent", (0, 10.4, 0), (0, 11.5, 0), [(0, 1.5), (0.5, 1.5), (0.8, 1.1), (1, 0.7)], 20)
    with p.group("Short barrel at the top chamber"):
        barrel(p, "Hardware", [(10.2, 1.9), (13.0, 1.9), (13.1, 2.2), (13.8, 2.2), (14, 2.05)], 0.6, 11.0, 28, 3.35)
        collar(p, "Secondary", 11.8, 12.4, 1.88, 1.88, 0.26, sides=28, z=3.35)
        shell(p, "Accent", (0, 12.0, 3.35), 1.15, sides=18)
    with p.group("Control panel"):
        side = [(-13.0, 3.6), (-6.4, 3.6), (-6.4, 6.9), (-8.0, 6.9), (-13.0, 5.0)]
        p.loft("Primary", FLAT, [[(x, a, b) for a, b in side] for x in (-5.0, 5.0)])
        slope = frame((0, -10.5, 5.95), (1, 0, 0), (0, 5.0, 1.9))
        p.slab("Hardware", slope, box(-4.6, -2.2, 4.6, 2.2, 0.4), 0.16, 0.05)
        for x, r in ((-3.2, 0.85), (-1.0, 0.6), (0.7, 0.6)):
            at, up = slope @ Vector((x, 0.3, 0.1)), slope.to_3x3() @ Vector((0, 0, 1))
            p.turned("Detail", at, at + up * 0.62, [(0, r), (0.3, r), (0.4, r * 0.8), (0.9, r * 0.75), (1, r * 0.6)], 16)
        p.slab("Accent", slope, box(1.9, -1.2, 4.1, 1.4, 0.2), 0.35, 0.08)
    with p.group("Pump box with two hoses"):
        plate(p, "Primary", -13.2, -6.6, 5.0, 4.2, 0.7, 0.35, 0, -0.5)
        p.turned("Hardware", (0, -13.0, -1.0), (0, -14, -1.0), [(0, 2.8), (0.5, 2.8), (0.7, 2.1), (1, 1.9)], 24)
        for side, s in SIDES:
            p.horn("Hardware", [(s * 4.6, -12.0, -3.0), (s * 5.9, -10.8, -3.4), (s * 5.9, -7.4, -4.8), (s * 5.3, -1.0, -5.9), (s * 5.2, 5.2, -5.6)], [0.5] * 3, 10)
            for q in ((-11.4, -3.2), (-9.0, -4.0)):
                p.turned("Accent", (s * 5.75, q[0] - 0.3, q[1]), (s * 5.75, q[0] + 0.3, q[1] - 0.15), [(0, 0.72), (1, 0.72)], 12)
            scars(p, side(s * 5.0) @ Matrix.Translation((s * -10, 1.0, 0)), 2.2, 1.6, 6)
    return p
