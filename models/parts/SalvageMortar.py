"""Trash Chute: the Salvage mortar. Three pipes in a dumpster with its lid thrown open."""

from mathutils import Matrix

from kit.kit import Part, box, frame
from kit.mortar import TUBES, base, deck, pipe, rod
from kit.weapon import around, bottom, cross, front, right, top, tube

GRADE = "Salvage"


def build():
    p = Part("SalvageMortar", (16, 20, 20), seed=409)
    base(p, "Carpet", [(-5.0, -7.0), (5.0, -7.0), (4.4, -2.0), (3.5, 2.4), (2.0, 3.6), (-2.0, 3.6), (-3.5, 2.4), (-4.4, -2.0)], 2)
    with p.placed(pipe("Carpet")):
        # The dumpster: a ribbed box around the pipes, wider at the mouth.
        walls = [(-6.2, 5.3, 2.0), (-5.8, 5.6, 2.3), (-1.4, 6.4, 2.9), (-1.0, 6.7, 3.1), (-0.5, 6.7, 3.1), (-0.3, 6.4, 2.9), (-0.3, 6.0, 2.5), (-5.6, 5.2, 1.9)]
        tube(p, "Primary", [(y, w, h, 0.7) for y, w, h in walls], caps=False)
        for z in (-1.75, 1.75):
            p.slab("Primary", cross(-6.0), box(-5.35, z - 0.35, 5.35, z + 0.35, 0.1), 0.5, 0.08, both=True)
        for x in (-4.6, -1.6, 1.6, 4.6):
            for side, z in ((top, 2.3), (bottom, -2.3)):
                p.slab("Accent", side(z, 0, x), [(-0.3, -5.6), (0.3, -5.6), (0.3, -1.5), (-0.3, -1.5)], 0.75, 0.12)
        # The lid hangs open on two hinges behind the mouth.
        p.slab("Primary", frame((0, -0.9, 3.2), (1, 0, 0), (0, -0.82, 0.57)), p.chipped(box(-5.9, 0.2, 5.9, 4.6, 0.7), 2), 0.5, 0.18)
        for x in (-3.6, 3.6):
            p.turned("Accent", (x - 0.8, -0.9, 3.35), (x + 0.8, -0.9, 3.35), [(0, 0.4), (0.1, 0.55), (0.9, 0.55), (1, 0.4)], 14)
        for x in TUBES:
            p.turned("Detail", (x, -14.6, 0), (x, -13.6, 0), [(0, 1.0), (0.2, 1.35), (0.8, 1.35), (1, 1.0)], 18)
    deck(p, chips=2)
    # Bags and scrap on the deck, held by a strap.
    for x, y, size in ((-3.6, -7.2, (1.9, 1.5, 1.7)), (0.2, -7.4, (1.7, 1.4, 2.2)), (3.7, -7.2, (2.0, 1.5, 1.5))):
        p.boulder("Accent", (x, y, -5.4), size)
    p.hose([(-5.6, -6.2, -6.4), (-3.4, -6.4, -3.6), (0.2, -6.6, -3.2), (3.6, -6.4, -3.8), (5.6, -6.2, -6.4)], 0.24)
    for x in (-3.4, 3.4):
        rod(p, (x, 7.2, -6.6), (x, 5.4, 1.6), 0.6, channel="Accent")
        p.slab("Accent", right(x - 0.6), [(6.2, -6.7), (8.2, -6.7), (7.7, -5.4), (6.7, -5.4)], 1.2, 0.12, both=True)
    p.vent(front(9.0, 0, 0) @ _at(0, -7.75), 4.0, 0.9, 2, "Accent")
    return p


def _at(x, y, z=0.0):
    return Matrix.Translation((x, y, z))
