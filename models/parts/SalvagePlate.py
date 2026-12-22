"""Car Door: the Salvage plate. The door of a family car, with a window frame, a handle and a mirror. It is somebody else's blue."""

from kit.armor import at, backing, rod, tube
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box

GRADE = "Salvage"
#         faded blue, primer red, chrome, black rubber, dull chrome
COLORS = ("#6d8ea3", "#8a4b38", "#c6c9c5", "#1c1e20", "#8f9596")


def build():
    p = Part("SalvagePlate", (20, 4, 20), seed=72)
    backing(p, 9.2, 2.4)
    with p.group("Door panel with a crease"):
        low = [(-9.8, -8.0), (-8.4, -9.8), (6.2, -9.8), (8.8, -7.0), (9.8, -2.4), (9.8, 0.2), (-9.8, 0.2)]
        p.slab("Primary", on(FRONT, -0.4), low, 1.7, 0.45, both=True)
        # Two pressed ribs, and the crease that catches the light.
        p.slab("Primary", on(FRONT, 1.15), [(-9.2, -2.2), (9.1, -2.2), (9.3, -1.0), (-9.2, -1.0)], 0.5, 0.35)
        p.slab("Primary", on(FRONT, 1.15), [(-7.8, -8.0), (5.4, -8.0), (6.8, -6.4), (6.8, -4.0), (-7.8, -4.0)], 0.35, 0.25)
        scars(p, on(FRONT, 1.5, 0, 0, -6.0), 5.8, 1.5, 10, "Detail")
    with p.group("Window frame"):
        frame = [(-9.8, 0.6), (9.6, 0.6), (8.6, 3.4), (4.6, 8.8), (3.0, 9.8), (-8.2, 9.8), (-9.8, 8.2)]
        p.band("Primary", FRONT, frame, 0, 1.25, -0.4, 1.7)
        p.band("Hardware", FRONT, frame, 1.25, 1.65, 0.2, 0.8)
        p.slab("Primary", on(FRONT, -0.3), box(4.0, 0.9, 5.0, 8.6, 0.1), 1.3, 0.2)
    with p.group("What is left of the glass"):
        p.slab("Accent", on(FRONT, 0.4), [(-8.4, 1.6), (3.9, 1.6), (3.9, 2.6), (2.6, 4.6), (1.4, 2.9), (-0.6, 3.6), (-2.6, 2.4), (-4.4, 5.6), (-6.0, 3.8), (-8.4, 7.2)], 0.3, 0.06)
    with p.group("Chrome strip, handle and lock"):
        p.slab("Accent", on(FRONT, 1.3), box(-9.6, -0.6, 9.6, 0.1, 0.2), 0.45, 0.14)
        p.slab("Hardware", on(FRONT, 1.28), box(-8.6, -3.6, -4.2, -2.3, 0.4), 0.3, 0.05)
        tube(p, "Accent", [(-8.2, -2.8, 1.35), (-7.8, -2.7, 1.66), (-5.0, -2.7, 1.66), (-4.6, -2.8, 1.35)], [0.26], 10)
        p.turned("Accent", at(-3.3, -2.9, 1.3), at(-3.3, -2.9, 1.75), [(0, 0.5), (0.7, 0.5), (1, 0.35)], 14)
    with p.group("Mirror with its glass cracked"):
        p.slab("Secondary", on(FRONT, 0.5), [(5.2, 1.5), (9.2, 1.5), (9.6, 2.2), (9.0, 4.0), (5.8, 4.6), (5.0, 3.6)], 1.45, 0.4)
        p.slab("Accent", on(FRONT, 1.8), [(5.7, 2.0), (8.8, 2.0), (9.0, 2.5), (8.5, 3.6), (6.1, 4.0), (5.6, 3.4)], 0.16, 0.05)
        p.slab("Hardware", on(FRONT, 1.9), [(6.4, 2.0), (6.6, 2.0), (7.4, 3.0), (8.6, 3.1), (8.6, 3.2), (7.3, 3.15), (7.0, 3.8), (6.85, 3.8), (7.15, 3.0)], 0.09, 0.01)
    with p.group("Primer patch and rust along the sill"):
        p.slab("Secondary", on(FRONT, 1.45), [(1.2, -7.4), (4.8, -7.6), (6.0, -6.2), (5.6, -4.4), (2.4, -4.5), (0.9, -5.6)], 0.16, 0.06)
        for x, w in ((-7.4, 1.5), (-4.4, 0.9), (2.6, 1.3), (5.0, 0.7)):
            p.slab("Secondary", on(FRONT, 1.2), [(x - w, -9.5), (x + w, -9.5), (x + w * 0.7, -8.8), (x + w * 0.1, -8.3), (x - w * 0.6, -8.8)], 0.16, 0.05)
    with p.group("Two hinges"):
        for y in (-7.0, -3.2):
            p.slab("Hardware", on(FRONT, -0.2), box(8.2, y - 0.8, 9.9, y + 0.8, 0.2), 1.2, 0.2)
            rod(p, "Accent", (9.2, y - 1.0, 1.1), (9.2, y + 1.0, 1.1), 0.36)
    return p
