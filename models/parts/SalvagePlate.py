"""Car Door: the Salvage plate. A door from a wreck, with ribs, drilled holes, a handle and tape over the window."""

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part, box
from kit.panel import bracket

GRADE = "Salvage"


def build():
    p = Part("SalvagePlate", (20, 4, 20), seed=701)
    bracket(p)
    # The sheet below, and the window frame above it with a slanted post.
    sheet = [(-9.8, -8.4), (-8.4, -9.8), (8.6, -9.8), (9.8, -8.6), (9.8, 1.6), (-9.8, 1.6)]
    p.slab("Primary", on(FRONT, -0.6), p.chipped(sheet, 3), 1.3, 0.3, both=True)
    window = [(-9.8, 1.2), (9.8, 1.2), (9.8, 8.6), (8.6, 9.8), (-4.6, 9.8), (-9.8, 4.2)]
    p.band("Primary", FRONT, window, 0, 1.2, -0.6, 1.5)
    p.band("Accent", FRONT, window, 1.05, 1.35, 0.1, 0.9)
    # Pressed ribs, with holes that were drilled to save weight.
    for y in (-8.0, -5.6, -3.2):
        p.slab("Primary", on(FRONT, 0.6, 0, 0, y), box(-8.6, -0.55, 8.6, 0.55, 0.3), 0.65, 0.28)
    for x in (-6.9, -2.3, 2.3, 6.9):
        for y in (-6.8, -4.4):
            at = on(FRONT, 0.6, 0, x, y)
            p.turned("Detail", at.translation, at @ Vector((0, 0, 0.45)), [(0, 0.75), (0.6, 0.75), (1, 0.62), (1, 0.45), (0.2, 0.42)], 14)
    p.slab("Accent", on(FRONT, 0.65, 0, 0, -0.9), box(-9.3, -0.4, 9.3, 0.4, 0.15), 0.5, 0.16)
    # The handle and the lock.
    p.slab("Accent", on(FRONT, 0.65, 0, 6.2, 0.55), box(-1.9, -0.5, 1.9, 0.5, 0.25), 0.4, 0.12)
    p.horn("Accent", [FRONT @ Vector(v) for v in ((4.6, 0.55, 0.9), (5.2, 0.55, 1.6), (7.2, 0.55, 1.6), (7.8, 0.55, 0.9))], [0.32], 10)
    # Boards and tape where the glass was.
    for y, turn in ((3.6, 0.1), (6.9, -0.16)):
        board = on(FRONT, 0.4, 0, 1.2, y) @ Matrix.Rotation(turn, 4, "Z")
        p.slab("Primary", board, p.chipped(box(-8.2, -0.85, 8.2, 0.85, 0.15), 2), 0.7, 0.15, both=True)
        for x in (-7.2, 7.2):
            p.bolt(board, x, 0, 0.7, 0.3)
    # The mirror, folded in.
    p.horn("Primary", [FRONT @ Vector(v) for v in ((-8.6, 2.0, 0.6), (-8.3, 2.9, 1.1), (-7.4, 3.6, 1.2))], [0.4, 0.5, 0.5], 8)
    p.slab("Primary", on(FRONT, 0.85, 0, -6.4, 4.0), box(-1.5, -1.0, 1.5, 1.0, 0.4), 1.0, 0.25, both=True)
    p.patch("Accent", on(FRONT, 1.2), -4.6, -5.6, 3.0, 2.4, 0.15, True)
    return p
