"""Wall Hopper: the Siege mortar. The corner tower of a sandstone fort with battlements, and a ladder with hooks up the pipe."""

import math

from kit.blend import FLAT, round_face, scars_on, spot
from kit.kit import Part, box, frame
from kit.mortar import DECK, base, gun, pipe, shells
from kit.weapon import collar, front

GRADE = "Siege"
STYLE = "Quick fuse"
GLOW = "#ffa436"
#         red sandstone, pale stone, dark timber, black iron, bare iron
COLORS = ("#9c4f3a", "#c9b18d", "#5f4128", "#1b1b1c", "#7f8285")


def build():
    p = Part("SiegeMortar", (16, 20, 20), seed=511)
    base(p, STYLE, cheek="Secondary")
    with p.group("Curtain wall with battlements"):
        for y in (7.4,):
            p.loft("Primary", FLAT, [[(x, a + y, z) for x, a in box(-w, -0.95 - d, w, 0.95 + d, 0.2)] for z, w, d in ((DECK - 0.3, 6.6, 0.35), (-2.2, 6.4, 0.1), (-2.2, 6.6, 0.3), (-1.5, 6.6, 0.3))])
            for i in range(5):
                x = (i - 2) * 2.9
                p.loft("Primary", FLAT, [[(x + a, y + b, z) for a, b in box(-0.95 + d, -0.95 + d, 0.95 - d, 0.95 - d, 0.15)] for z, d in ((-1.6, 0), (-0.1, 0), (-0.1, -0.15), (0.2, -0.15), (0.45, 0.1))])
            for i in range(4):
                x = (i - 1.5) * 2.9
                arch = [(-0.34, -4.3), (0.34, -4.3), (0.34, -3.0), (0, -2.6), (-0.34, -3.0)]
                p.slab("Glow", front(y + 1.1, 0, 0), [(x + a, b) for a, b in arch], 0.18, 0.04)
    with p.group("Pale stone blocks"):
        for x, z, w in ((-5.2, -4.4, 0.9), (5.0, -3.0, 0.8), (-2.9, -2.9, 0.6), (2.9, -4.4, 0.7), (0.1, -3.3, 0.8), (-5.6, -2.7, 0.6)):
            p.slab("Secondary", front(8.45, x, z), p.chipped(box(-w, -0.36, w, 0.36, 0.08), 0), 0.2, 0.06)
    with p.group("Stone pipe with a battlement"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-14.0, 2.3), (-13.6, 2.8), (-2.6, 2.7), (-2.2, 3.3), (-1.3, 3.3), (-1.2, 3.0), (-0.7, 3.0)], "Accent", 32)
        for k in range(8):
            a0 = math.tau * k / 8
            rings = []
            for y, d in ((-1.35, 0), (-0.1, 0), (0, 0.06)):
                rings.append([tuple(spot(a0 + t * 0.48, r, y)) for t, r in ((d, 2.25 + d), (0.5, 2.25 + d), (1 - d, 2.25 + d), (1 - d, 3.35 - d), (0.5, 3.4 - d), (d, 3.35 - d))])
            p.loft("Primary", FLAT, rings)
        for y in (-10.4, -6.2):
            collar(p, "Secondary", y, y + 0.9, 2.72, 2.72, 0.32, sides=32)
        scars_on(p, round_face([(-13.6, 2.82), (-2.6, 2.74)]), (0, math.tau), (-9.4, -2.9), 10)
    with p.group("Scaling ladder with hooks"), p.placed(pipe(STYLE)):
        for x in (-1.35, 1.35):
            p.turned("Accent", (x, -12.8, 3.75), (x, -0.6, 3.75), [(0, 0.34), (0.5, 0.3), (1, 0.32)], 8)
            p.horn("Hardware", [(x, -1.4, 3.8), (x, -0.4, 4.0), (x, 0.1, 3.4), (x, -0.5, 2.9)], [0.3, 0.28, 0.12], 8)
            for y in (-12.2, -6.8):
                p.turned("Hardware", (x, y, 2.0), (x, y, 3.9), [(0, 0.24), (1, 0.24)], 8)
        for k in range(8):
            p.turned("Accent", (-1.6, -12.0 + 1.4 * k, 3.75), (1.6, -12.0 + 1.4 * k, 3.75), [(0, 0.24), (1, 0.24)], 7)
    with p.group("Four finned shells"):
        shells(p, STYLE, "Accent")
    with p.group("Two round corner towers"):
        for s in (-1, 1):
            c = (s * 5.75, 6.8)
            p.turned("Primary", (*c, -9.0), (*c, 0.6), [(0, 1.5), (0.4, 1.4), (0.82, 1.35), (0.84, 1.6), (0.93, 1.6), (0.93, 1.15), (0.88, 1.1)], 20)
            for k in range(6):
                a = math.tau * k / 6
                d = (math.cos(a), math.sin(a), 0)
                p.slab("Primary", frame((c[0] + d[0] * 1.08, c[1] + d[1] * 1.08, 0.0), (-d[1], d[0], 0), (0, 0, 1)), box(-0.36, -0.4, 0.36, 0.95, 0.06), 0.45, 0.06)
    return p
