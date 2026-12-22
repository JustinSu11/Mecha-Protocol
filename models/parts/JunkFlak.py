"""Bottle Rocket: the Junk flak gun. Two glass bottles dug out of a tip are the barrels, and a bottle crate holds the rounds."""

import math

from kit.blend import FLAT, round_face, scars, scars_on
from kit.flak import at, base, guns
from kit.kit import Part, box
from kit.weapon import SIDES, collar, cross, top

GRADE = "Junk"
STYLE = "Flak"
#         crate red, bottle green, amber glass, black, tin
COLORS = ("#8f3a2c", "#4f8068", "#b06a22", "#1c1b1a", "#b3aa94")


def bottle(p, channel, x, y, z, high):
    """A small bottle that stands in the crate, with a cap."""
    p.turned(channel, (x, y, z), (x, y, z + high), [(0, 0.9), (0.04, 1.05), (0.5, 1.05), (0.68, 0.5), (0.9, 0.42), (0.91, 0.5), (1, 0.48)], 16)
    p.turned("Detail", (x, y, z + high * 0.92), (x, y, z + high + 0.12), [(0, 0.62), (0.7, 0.6), (1, 0.45)], 12)


def build():
    p = Part("JunkFlak", (12, 30, 14), seed=601)
    base(p, strip="Detail", scratch="Detail", back=-13.0)
    with p.group("Two bottles for barrels"):
        glass = [(5.0, 1.7), (5.3, 2.05), (10.2, 2.05), (11.0, 1.85), (12.2, 1.25), (13.8, 1.15), (13.9, 1.42), (14.5, 1.42), (14.6, 1.25), (15, 1.2)]
        places = guns(p, STYLE, lambda i: (("Secondary", "Accent")[i], glass), 11.0, 28)
    with p.group("Paper labels"):
        for x, z in places:
            with p.placed(at(x, z)):
                collar(p, "Primary", 6.6, 9.4, 2.03, 2.03, 0.1, sides=28, chamfer=0.03)
                collar(p, "Detail", 7.1, 7.5, 2.1, 2.1, 0.1, sides=28, chamfer=0.03)
                collar(p, "Detail", 8.5, 8.9, 2.1, 2.1, 0.1, sides=28, chamfer=0.03)
                scars_on(p, round_face([(6.6, 2.13), (9.4, 2.13)]), (0, math.tau), (7.7, 8.3), 4, "Detail")
    with p.group("Wire that ties them down"):
        for y in (6.1, 9.8):
            p.slab("Hardware", cross(y), [(-3.6, 1.95), (3.6, 1.95), (4.35, 0.9), (4.35, -0.9), (3.6, -1.95), (-3.6, -1.95), (-4.35, -0.9), (-4.35, 0.9)], 0.35, 0.1, both=True)
            p.turned("Hardware", (0, y - 0.15, 1.9), (0.5, y - 0.15, 3.2), [(0, 0.3), (0.5, 0.22), (1, 0.1)], 8)
    with p.group("Wooden bottle crate"):
        for _, s in SIDES:
            for z in (-3.7, -1.2, 1.3):
                p.loft("Primary", FLAT, [[(x, y, q) for x, q in box(min(s * 4.6, s * 5.2), z, max(s * 4.6, s * 5.2), z + 1.9, 0.12)] for y in (-14.4, -6.4)])
        for y in (-14.7, -6.5):
            for z in (-3.7, -1.2, 1.3):
                p.slab("Primary", cross(y + 0.5), box(-5.0, z, 5.0, z + 1.9, 0.12), 0.6, 0.1)
        for x in (-4.5, 4.5):
            for y in (-14.0, -6.9):
                p.slab("Detail", top(-4.0, y, x), box(-0.45, -0.45, 0.45, 0.45, 0.1), 7.6, 0.08)
        p.slab("Hardware", top(-4.2), box(-4.7, -14.2, 4.7, -6.6, 0.2), 4.6, 0.1)
        scars(p, cross(-14.72, 0, 2.2), 3.4, 0.5, 8, "Detail")
    with p.group("Rounds in bottles"):
        for i, x in enumerate((-2.9, 0, 2.9)):
            for k, y in enumerate((-12.4, -8.6)):
                bottle(p, ("Secondary", "Accent")[(i + k) % 2], x, y, 0.2, 5.6 + 0.8 * ((i + 2 * k) % 2))
    return p
