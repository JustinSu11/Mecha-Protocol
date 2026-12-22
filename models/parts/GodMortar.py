"""Hammer of Heaven: the God mortar. The forge where the gods work: an anvil in front, the fire below, and the hammer behind the bore."""

import math

from kit.blend import FLAT, round_face, scars_on, spot
from kit.kit import Part, box
from kit.mortar import DECK, base, gun, pipe
from kit.weapon import collar, cross, right, top, front

GRADE = "God"
STYLE = "Siege mortar"
GLOW = "#ffd873"
#         white gold, forge red, bright gold, dark iron, brick
COLORS = ("#ddd6c4", "#9e2f2a", "#cd9d37", "#2a272b", "#a3583d")


def build():
    p = Part("GodMortar", (16, 20, 20), seed=521)
    base(p, STYLE)
    with p.group("Anvil"):
        # The waist and the face of an anvil, with the horn to the right and the step to the left.
        p.loft("Secondary", FLAT, [[(x, y + 6.9, z) for x, y in box(-w, -d, w, d, 0.35)] for z, w, d in ((DECK - 0.2, 3.6, 1.9), (DECK + 0.6, 3.4, 1.8), (DECK + 1.5, 1.9, 1.15), (DECK + 2.4, 2.0, 1.2), (DECK + 3.2, 3.6, 1.7), (DECK + 4.6, 3.8, 1.75), (DECK + 4.8, 3.6, 1.6))])
        p.loft("Secondary", FLAT, [[(x, 6.9 + math.cos(a) * r, DECK + 3.9 + 0.12 * (x - 3.4) + math.sin(a) * r * 0.75) for a in (math.tau * k / 14 for k in range(14))] for x, r in ((3.4, 1.25), (4.8, 1.1), (6.2, 0.75), (7.6, 0.2))])
        p.slab("Secondary", right(-6.0), [(5.7, DECK + 3.2), (8.1, DECK + 3.2), (8.1, DECK + 4.4), (5.7, DECK + 4.4)], 2.6, 0.2)
        p.slab("Accent", top(DECK + 4.72, 6.9), box(-3.3, -1.3, 3.3, 1.3, 0.2), 0.25, 0.08)
    with p.group("Glowing work piece"):
        shoe = [(math.cos(math.radians(d)) * 1.25, 6.9 + math.sin(math.radians(d)) * 0.95, DECK + 5.2) for d in range(-50, 231, 35)]
        p.bent("Glow", shoe, [0.62] * len(shoe), 0.4, [(math.cos(math.radians(d)), math.sin(math.radians(d)), 0) for d in range(-50, 231, 35)], 0.08)
    with p.group("Forge fire in the base"):
        for x in (-5.4, 5.4):
            arch = [(-1.0, -0.55), (1.0, -0.55), (1.0, 0.1), (0.6, 0.55), (-0.6, 0.55), (-1.0, 0.1)]
            p.slab("Accent", front(8.7, x * 0.72, -5.6), [(a * 1.3, b * 1.25) for a, b in arch], 0.35, 0.1)
            p.slab("Glow", front(9.0, x * 0.72, -5.6), arch, 0.15, 0.04)
    with p.group("Bore of hammered gold"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-11.2, 3.6), (-10.6, 5.0), (-6.8, 5.0), (-6.6, 4.8), (-2.2, 4.8), (-2.0, 5.3), (-1.4, 5.75), (-0.3, 5.75), (0, 5.4)], "Accent", 48)
        for y in (-6.4, -2.9):
            collar(p, "Accent", y, y + 0.6, 4.76, 4.76, 0.3, sides=48)
        for k in range(16):
            a = math.tau * k / 16
            p.bent("Accent", [spot(a, 4.86, -5.6), spot(a, 4.98, -4.5), spot(a, 4.86, -3.1)], [0.3, 1.25, 0.2], 0.2, (-math.sin(a), 0, math.cos(a)), 0.05)
        scars_on(p, round_face([(-1.4, 5.75), (-0.3, 5.75)]), (0, math.tau), (-1.2, -0.5), 8, "Secondary")
    with p.group("Light around the mouth"), p.placed(pipe(STYLE)):
        collar(p, "Glow", -1.0, -0.72, 5.72, 5.72, 0.12, sides=48, chamfer=0.03)
    with p.group("The hammer, cocked"):
        p.turned("Secondary", (0, -7.2, DECK), (0, -7.6, 5.2), [(0, 0.95), (0.06, 0.95), (0.1, 0.6), (0.7, 0.55), (1, 0.62)], 14)
        for z in (0.2, 0.8, 1.4):
            p.turned("Accent", (0, -7.38, z), (0, -7.42, z + 0.35), [(0, 0.66), (0.5, 0.78), (1, 0.66)], 14)
        p.loft("Primary", FLAT, [[(x, y - 7.6, z + 6.6) for y, z in box(-r, -r, r, r, r * 0.35)] for x, r in ((-4.9, 1.7), (-4.6, 1.95), (-3.2, 1.95), (-2.9, 1.5), (2.9, 1.5), (3.2, 1.95), (4.6, 1.95), (4.9, 1.7))])
        for s in (-1, 1):
            p.loft("Accent", FLAT, [[(x, y - 7.6, z + 6.6) for y, z in box(-2.08, -2.08, 2.08, 2.08, 0.75)] for x in sorted((s * 3.6, s * 4.1))])
        p.slab("Glow", cross(-6.15, 0, 6.6), [(math.cos(math.tau * k / 16) * (1.1 if k % 2 else 0.45), math.sin(math.tau * k / 16) * (1.1 if k % 2 else 0.45)) for k in range(16)], 0.2, 0.03)
        p.slab("Accent", cross(-6.3, 0, 6.6), box(-1.6, -1.35, 1.6, 1.35, 0.5), 0.3, 0.08)
    with p.group("Bricks of the hearth"):
        for x in (-1, 1):
            for r in range(3):
                for c in range(2):
                    p.slab("Detail", top(DECK - 0.1 + r * 0.95), box(x * 3.6 - 1.75 + c * 1.8 + 0.3 * (r % 2), -7.4, x * 3.6 - 0.2 + c * 1.8 + 0.3 * (r % 2), -5.2, 0.1), 1.0, 0.1)
    return p
