"""Horizon Breach: the Siege railgun. A trebuchet: long steel shells hang on an axle between two oak A-frames, with a crate of
glowing rocks as the counterweight."""

from mathutils import Vector

from kit.kit import Part, box
from kit.railgun import KEEL, cuff, gun, scope
from kit.shell import CHIPS, chips
from kit.weapon import bottom, cross, right, top

GRADE = "Siege"
MUZZLE = (0, 23.0, 0)
GLOW = "#ffb445"
#         forged steel, tarred oak, banner red, black, rock
COLORS = ("#56636f", "#6b4a2b", "#a83226", "#1a1918", "#77746c")

SPINE = [(0, -16.2, 2.0), (0, -6, 2.0), (0, 4, 1.95), (0, 12, 1.85), (0, 23.6, 1.6)]
WIDTHS = [(1.6, 1.5), (2.2, 1.8), (1.7, 1.6), (1.25, 1.2), (0.8, 0.75)]
LOW = [(1.1, 1.1), (2.0, 1.9), (1.2, 1.3), (0.8, 0.8)]


def timber(p, a, b, w, h, up=(0, 0, 1), channel="Secondary"):
    """A squared beam from a to b with a dark end grain."""
    a, b = Vector(a), Vector(b)
    p.bent(channel, [a, a.lerp(b, 0.5), b], [w] * 3, h, Vector(up).cross(b - a), 0.16)


def build():
    p = Part("SiegeRailgun", (10, 48, 10), seed=239)
    gun(p, 6, SPINE, WIDTHS, KEEL, LOW, back=-17.5)
    with p.group("A-frames and axle"):
        for x in (-3.3, 3.3):
            for y0, y1 in ((-15.4, -11.4), (-5.6, -9.6)):
                timber(p, (x, y0, -4.3), (x, y1, 3.0), 1.2, 1.4, (1, 0, 0))
            timber(p, (x, -16.6, -4.2), (x, -4.4, -4.2), 1.2, 1.2, (1, 0, 0))
        p.turned("Hardware", (-4.6, -10.5, 1.6), (4.6, -10.5, 1.6), [(0, 0.8), (0.03, 1.2), (0.12, 1.2), (0.12, 0.7), (0.88, 0.7), (0.88, 1.2), (0.97, 1.2), (1, 0.8)], 16)
        for y in (-14.6, -6.4):
            timber(p, (-3.6, y, -3.5), (3.6, y, -3.5), 0.9, 1.0, (0, 1, 0))
    with p.group("Counterweight crate"):
        for x in (-3.9, 3.3):
            for i in range(4):
                p.slab("Secondary", right(x), (box(-23.7, -4.3 + i * 1.9, -17.0, -2.6 + i * 1.9, 0.12)), 0.6, 0.1, both=True)
        for y in (-17.0, -23.3):
            for i in range(4):
                p.slab("Secondary", cross(y), box(-3.6, -4.25 + i * 1.9, 3.6, -2.65 + i * 1.9, 0.12), 0.6, 0.1, both=True)
        p.slab("Hardware", bottom(-4.0, -20.3), box(-3.5, -3.1, 3.5, 3.1), 0.5, 0.1)
        p.slab("Hardware", top(-3.5, -20.3), box(-3.4, -3.0, 3.4, 3.0), 5.2, 0.1)
    with p.group("Crate irons"):
        for x in (-3.55, 3.55):
            for y in (-23.3, -17.3):
                p.slab("Hardware", top(-4.6, y, x), box(-0.62, -0.62, 0.62, 0.62, 0.1), 8.0, 0.1)
    with p.group("Rocks"):
        for x, y, r in ((-1.9, -18.7, 1.5), (1.6, -18.9, 1.7), (-0.1, -20.2, 1.6), (-1.8, -21.7, 1.6), (1.8, -21.6, 1.5)):
            p.boulder("Detail", (x, y, 2.2), (r, r * 0.95, r * 0.9))
        p.turned("Glow", (0, -20.3, 1.6), (0, -20.3, 1.8), [(0, 2.7), (1, 2.7)], 12)
    with p.group("Red bands"):
        for y, s, half, high in ((19.0, 1, 1.1, 2.65), (16.0, -1, 1.1, 2.7)):
            cuff(p, y, s, half, high)
    with p.group("Spyglass scope"):
        scope(p, 4.1, y0=-9.6, y1=2.6, channel="Hardware")
        for y in (-6.4, -0.6):
            p.slab("Hardware", right(-0.6), [(y - 0.9, 2.9), (y + 0.9, 2.9), (y + 0.45, 3.5), (y + 0.45, 4.6), (y - 0.45, 4.6), (y - 0.45, 3.5)], 1.2, 0.1, both=True)
    chips(p, CHIPS[5], 5)
    return p
