"""Hailfire: the Cataclysm mortar. A car that the hail set on fire: dented panels, bare rims, and burning stones still stuck in it."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, round_face, scars, scars_on, spot
from kit.kit import Part, box
from kit.mortar import DECK, base, bomb, gun, pipe
from kit.weapon import SIDES, collar, front, right, top

GRADE = "Cataclysm"
STYLE = "Quick fuse"
GLOW = "#ff6a1f"
#         burnt rust, blistered paint, ash white, soot black, bare steel
COLORS = ("#83452b", "#4b5258", "#b8b1a4", "#161515", "#8b8884")


def build():
    p = Part("CataclysmMortar", (16, 20, 20), seed=517)
    base(p, STYLE, cheek="Secondary")
    with p.group("Crushed hood"):
        lines = [[(-5.6, -3.0), (-2.6, -2.0), (0, -2.6), (2.8, -1.8), (5.6, -3.2)], [(-5.8, -2.6), (-2.8, -0.9), (0.4, -2.0), (3.0, -0.7), (5.8, -2.9)], [(-5.6, -3.4), (-2.6, -2.7), (0.2, -3.2), (2.6, -2.4), (5.6, -3.6)]]
        p.loft("Primary", FLAT, [[(x, y, z) for x, z in line] + [(x, y, z - 0.5) for x, z in reversed(line)] for y, line in zip((3.4, 6.2, 8.7), lines)])
        p.slab("Primary", right(-5.8), [(3.4, DECK - 0.3), (8.4, DECK - 0.3), (8.4, -3.9), (3.4, -3.2)], 0.5, 0.12)
        p.slab("Primary", right(5.3), [(3.4, DECK - 0.3), (8.4, DECK - 0.3), (8.4, -3.9), (3.4, -3.2)], 0.5, 0.12)
        p.loft("Hardware", FLAT, [[(x, y, z) for x, z in box(-5.2, -5.4, 5.2, -3.6, 0.3)] for y in (3.6, 8.0)])
    with p.group("Grille with one eye left"):
        p.slab("Secondary", front(8.0, 0, -4.6), box(-5.9, -1.15, 5.9, 1.1, 0.4), 0.8, 0.2)
        p.slab("Hardware", front(8.7, 0, -4.6), box(-2.9, -0.8, 2.9, 0.8, 0.2), 0.2, 0.05)
        for k in range(6):
            p.slab("Detail", front(8.8, (k - 2.5) * 0.95, -4.6), box(-0.13, -0.75, 0.13, 0.75, 0.04), 0.22, 0.04)
        for s, c in ((-1, "Glow"), (1, "Hardware")):
            p.turned("Detail", (s * 4.4, 8.6, -4.6), (s * 4.4, 9.2, -4.6), [(0, 0.95), (0.8, 0.95), (1, 0.8), (0.8, 0.65)], 16)
            p.turned(c, (s * 4.4, 8.6, -4.6), (s * 4.4, 9.05, -4.6), [(0, 0.66), (1, 0.6)], 14)
        p.bent("Detail", [(-6.8, 8.4, -7.4), (-3.0, 9.5, -7.2), (0.6, 9.4, -6.7), (4.0, 9.6, -7.6), (6.9, 8.5, -8.3)], [1.2] * 5, 0.45, (0, 0, 1), 0.12)
    with p.group("Bare rims and torn tires"):
        for _, s in SIDES:
            for y in (-5.2, 5.4):
                p.turned("Hardware", (s * 6.2, y, -7.7), (s * 7.9, y, -7.7), [(0, 1.9), (0.12, 2.2), (0.85, 2.2), (1, 1.9), (0.9, 1.6)], 22)
                p.turned("Detail", (s * 7.0, y, -7.7), (s * 7.95, y, -7.7), [(0, 1.62), (0.7, 1.62), (1, 1.5), (0.5, 1.2), (0.6, 0.5), (0.9, 0.4)], 20)
    with p.group("Slim pipe out of the engine"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-14.0, 2.2), (-13.6, 2.75), (-6.4, 2.75), (-6.2, 2.5), (-1.7, 2.5), (-1.5, 3.1), (-0.3, 3.1), (0, 2.85)], "Glow", 32)
        for k in range(5):
            collar(p, "Hardware", -5.9 + k * 0.85, -5.45 + k * 0.85, 2.48, 2.48, 0.42, sides=32)
        scars_on(p, round_face([(-13, 2.77), (-6.4, 2.77)]), (0, math.tau), (-10.5, -6.8), 8, "Accent")
        scars_on(p, round_face([(-1.5, 3.1), (-0.3, 3.1)]), (0, math.tau), (-1.3, -0.5), 6, "Accent")
    with p.group("Cage of the bent roof"), p.placed(pipe(STYLE)):
        for a, w in ((0.75, 0.3), (2.4, -0.25), (4.0, 0.25), (5.45, -0.35)):
            p.horn("Secondary", [spot(a, 2.8, -10.8), spot(a + w * 0.3, 4.4, -8.4), spot(a + w, 4.5, -5.0), spot(a + w * 0.5, 3.9, -2.6), spot(a, 3.05, -1.0)], [0.42, 0.36, 0.42], 6)
    with p.group("Doors torn open"):
        for _, s in SIDES:
            door = [(-8.6, DECK - 0.2), (-4.0, DECK - 0.2), (-3.6, -2.2), (-4.6, 0.6), (-7.4, 0.2), (-8.8, -2.4)]
            p.slab("Secondary", right(s * 5.9 - 0.25), p.chipped(door, 1), 0.5, 0.14)
            p.slab("Hardware", right(s * 6.1 - 0.12 + (0.05 if s > 0 else -0.15)), [(-8.0, -2.3), (-4.4, -2.1), (-5.0, -0.1), (-7.2, -0.3)], 0.3, 0.06)
            scars(p, right(s * 6.17 + (0.02 if s > 0 else 0)) @ Matrix.Translation((-6.2, -3.6, 0)), 1.8, 0.8, 6, "Accent")
    with p.group("Two shells in the rack"):
        for x in (-1.6, 1.6):
            bomb(p, "Primary", (x, -7.3, DECK - 0.2), (x, -7.3, DECK + 4.8), 1.15)
        p.slab("Hardware", top(DECK + 1.44), box(-6.3, -8.7, 6.3, -5.9, 0.6), 0.6, 0.14, both=True)
    with p.group("Two big shells, fins up"):
        for _, s in SIDES:
            x = s * 4.9
            bomb(p, "Primary", (x, -7.1, 9.6), (x, -7.1, -2.4), 1.7, "Accent")
            p.turned("Hardware", (x, -7.1, 0.7), (x, -7.1, 1.7), [(0, 1.75), (0.15, 1.95), (0.85, 1.95), (1, 1.75)], 20)
            p.horn("Hardware", [(s * 3.4, -7.1, DECK + 1.2), (s * 3.1, -7.1, -1.0), (s * 3.4, -7.1, 1.2)], [0.4, 0.4, 0.4], 8)
    with p.group("Burning hailstones"):
        for x, y, z, r in ((-2.4, 6.6, -1.5, 1.15), (3.4, 5.6, -0.9, 0.95), (0.6, 8.0, -2.9, 0.75), (6.6, 1.6, -4.4, 0.9), (-6.4, 0.4, -4.4, 1.0), (-4.6, 4.6, -1.9, 0.7)):
            p.boulder("Glow", (x, y, z), (r, r * 0.95, r * 0.9))
            for k in range(5):
                a = math.tau * k / 5 + x
                d = Vector((math.cos(a), math.sin(a), 0))
                p.bent("Accent", [Vector((x, y, z - r * 0.55)) + d * r * 0.7, Vector((x, y, z - r * 0.3)) + d * r * 1.1, Vector((x, y, z + r * 0.15)) + d * r * 1.35], [r * 0.9, r * 0.7, 0.1], 0.16, (-d.y, d.x, 0), 0.04)
    return p
