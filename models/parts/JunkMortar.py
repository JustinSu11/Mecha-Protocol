"""Stovepipe: the Junk mortar. Sheets of stove pipe that don't match, strapped over each other, with the stove in front."""

from kit.kit import Part, box
from kit.mortar import DECK, base, pipe
from kit.weapon import around, collar, front, top, tube

GRADE = "Junk"


def build():
    p = Part("JunkMortar", (16, 20, 20), seed=401)
    base(p, "Mortar", [(-5.4, -6.9), (5.0, -7.1), (4.4, -1.2), (3.4, 3.2), (-2.9, 3.6), (-3.7, 0.2)], 2)
    with p.placed(pipe("Mortar")):
        for y0, y1, thick in ((-12.4, -9.4, 0.5), (-9.2, -4.7, 0.8), (-2.6, -1.3, 0.55)):
            collar(p, "Primary", y0, y1, 3.35, 3.35, thick, sides=30)
            collar(p, "Accent", y1 - 0.55, y1 - 0.15, 3.35, 3.35, thick + 0.22, sides=30)
        # The last sheet is bent open, and a piece of it is missing.
        rim = [(-1.4, 3.5), (-0.5, 4.1), (-0.02, 4.75), (-0.02, 4.45), (-0.6, 3.75), (-1.4, 3.3)]
        tube(p, "Primary", [(y, w, w * 0.97) for y, w in rim], sides=11, caps=False)
        for a, y, welded in ((1.2, -7.0, False), (2.5, -10.8, True), (5.4, -6.6, True), (3.9, -7.4, False)):
            p.patch("Accent", around(a, 4.05 if y > -9 else 3.75, y), 0, 0, 2.2, 1.7, p.random.uniform(-0.2, 0.2), welded)
    # The stove, with a door of bars.
    p.slab("Primary", front(4.6), box(-1.65, -7.3, 1.65, -2.9, 0.5), 2.6, 0.25)
    p.vent(front(7.2, 0, -5.0), 2.6, 2.6, 4, "Accent")
    for z in (-6.0, -4.0):
        p.turned("Accent", (1.75, 7.35, z - 0.4), (1.75, 7.35, z + 0.4), [(0, 0.2), (0.1, 0.28), (0.9, 0.28), (1, 0.2)], 12)
    # A flue leaves the back of the base and bends into the pipe.
    flue = [(-5.0, -7.0, -7.4), (-5.0, -7.0, -3.0), (-5.0, -7.0, 0.4), (-4.4, -6.0, 2.4), (-3.0, -3.6, 2.6), (-1.6, -1.2, 1.6)]
    p.horn("Primary", flue, [1.15], 18)
    for z in (-6.6, -3.4, -0.4):
        p.turned("Accent", (-5.0, -7.0, z - 0.3), (-5.0, -7.0, z + 0.3), [(0, 1.2), (0.15, 1.45), (0.85, 1.45), (1, 1.2)], 18)
    p.armor("Primary", top(DECK - 0.05), [(-2.8, -8.9), (4.4, -8.9), (6.0, -6.8), (6.0, -5.6), (-2.8, -5.6)], 0.8, chips=1)
    for x, tall in ((1.2, 3.4), (3.6, 2.7)):
        p.turned("Accent", (x, -7.2, -6.5), (x, -7.2, -6.5 + tall), [(0, 1.0), (0.06, 1.1), (0.3, 1.1), (0.33, 1.02), (0.62, 1.02), (0.65, 1.1), (0.94, 1.1), (1, 0.95)], 20)
    p.hose([(5.9, -5.8, -6.6), (6.4, -3.6, -4.0), (5.4, -3.2, -1.6), (3.2, -2.4, 0.0)], 0.28)
    return p
