"""Road Sign: the Junk plate. A stop sign as big as a door that somebody ran over, with the street's name still bolted across it."""

import math

from mathutils import Matrix

from kit.armor import backing, disc
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box

GRADE = "Junk"
#         faded red, rusted steel, chalk white, black iron, bare tin
COLORS = ("#a63a2e", "#5a4436", "#d5cdb8", "#1d1e20", "#a09c92")


def build():
    p = Part("JunkPlate", (20, 4, 20), seed=71)
    backing(p, 9.2, 3.4)
    sign = disc(10.4, 8, turn=math.pi / 8)
    with p.group("Stop sign with a white rim"):
        # The lower right corner is gone, so the outline is cut there.
        cut = sign[:6] + [(3.0, -9.6), (4.4, -7.2), (7.0, -6.4), (9.6, -2.6)]
        p.slab("Primary", on(FRONT, 0.1), cut, 0.95, 0.25, both=True)
        p.band("Accent", FRONT, cut, 0.45, 1.15, 0.95, 0.28)
        scars(p, on(FRONT, 1.05, 0, -4.8, -4.6), 2.0, 2.6, 8, "Detail")
        scars(p, on(FRONT, 1.05, 0, 5.0, -3.0), 1.4, 1.6, 5, "Detail")
    with p.group("Raised hand"):
        palm = [(-2.5, -5.6), (2.0, -5.6), (3.0, -3.0), (3.0, 0.2), (-3.0, 0.2), (-3.0, -3.6)]
        p.slab("Accent", on(FRONT, 0.95), palm, 0.45, 0.14)
        for x, y in ((-2.35, 3.0), (-0.8, 4.1), (0.8, 3.9), (2.35, 2.6)):
            p.slab("Accent", on(FRONT, 0.95), box(x - 0.62, -0.4, x + 0.62, y, 0.4), 0.51, 0.14)
        p.slab("Accent", on(FRONT, 0.95), [(2.6, -3.4), (5.2, -0.6), (5.1, 0.4), (4.2, 0.6), (2.6, -0.8)], 0.4, 0.14)
    with p.group("Torn corner, bent forward"):
        flap = on(FRONT, 0.35, 0, 6.6, -7.7) @ Matrix.Rotation(0.2, 4, "X") @ Matrix.Rotation(0.2, 4, "Y")
        p.slab("Primary", flap, [(-2.6, -1.5), (-1.6, -2.0), (2.6, 2.2), (2.5, 3.6), (0.6, 1.0), (-1.5, 0.3)], 0.8, 0.2, both=True)
    with p.group("Street name on two bolts"):
        bar = on(FRONT, 1.05, 0, 0.3, 7.0) @ Matrix.Rotation(-0.09, 4, "Z")
        name = p.chipped(box(-9.0, -1.25, 8.6, 1.25, 0.5), 2, 0.6)
        p.slab("Secondary", bar, name, 0.6, 0.18, both=True)
        p.band("Accent", bar, box(-9.0, -1.25, 8.6, 1.25, 0.5), 0.2, 0.42, 0.55, 0.16)
        # The letters are only bars. Nobody can read them any more.
        for x, w in ((-6.4, 1.6), (-4.3, 1.0), (-2.6, 1.4), (1.2, 2.2), (3.7, 1.2), (5.6, 1.2)):
            p.slab("Accent", bar, [(x - w / 2, -0.4), (x + w / 2, -0.4), (x + w / 2, 0.4), (x - w / 2, 0.4)], 0.74, 0.06)
        for x in (-8.0, 7.6):
            p.bolt(bar, x, 0, 0.6, 0.4)
    with p.group("Three bullet holes"):
        for x, y, r in ((-6.6, 2.4, 0.95), (6.0, 1.9, 0.7), (-5.9, -1.4, 0.6)):
            spot = on(FRONT, 0.95, 0, x, y)
            p.turned("Detail", spot.translation, spot.translation + FRONT.to_3x3().col[2] * 0.5, [(0, r * 1.6), (0.4, r * 1.45), (1, r * 1.05), (1, r * 0.8), (0.3, r * 0.75)], 14)
            p.turned("Hardware", spot.translation, spot.translation + FRONT.to_3x3().col[2] * 0.35, [(0, r * 0.8), (1, r * 0.72)], 14)
    return p
