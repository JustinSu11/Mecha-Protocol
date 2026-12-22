"""Stormline: the Cataclysm railgun. A fishing boat that a storm threw ashore: the hull is torn open at the back, and the storm still
glows between its ribs."""

from mathutils import Vector

from kit.kit import Part, box
from kit.railgun import KEEL, cuff, gun, scope
from kit.shell import CHIPS, chips
from kit.weapon import right, top

GRADE = "Cataclysm"
MUZZLE = (0, 23.0, 0)
GLOW = "#5fe6ff"
#         deep teal, tarred wood, flare red, black tar, wet rope
COLORS = ("#24474a", "#3a3c40", "#a8402c", "#121314", "#8a7550")

SPINE = [(0, -6.4, 2.0), (0, -2, 2.0), (0, 4, 1.95), (0, 12, 1.85), (0, 23.6, 1.6)]
WIDTHS = [(1.6, 1.5), (2.2, 1.8), (1.7, 1.6), (1.25, 1.2), (0.8, 0.75)]
LOW = [(1.1, 1.1), (2.0, 1.9), (1.2, 1.3), (0.8, 0.8)]
LOW_LINE = [(0, -5.4, -2.3), *KEEL[1:]]
BOW, STERN = -23.6, -5.0


def hull(y, z):
    """Half the width of the boat there. It is full at the mount and comes together at the bow."""
    t = (y - STERN) / (BOW - STERN)
    full = 4.1 * (1 - t**2.6) + 0.32
    return max(full * (1 - 0.42 * max(0, -z / 4.6) ** 1.8), 0.3)


def sheer(y):
    """How much higher the planks run towards the bow."""
    return 1.5 * ((y - STERN) / (BOW - STERN)) ** 2


def plank(p, channel, s, z, y0, y1, wide=1.36, n=9):
    pts, ways = [], []
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        h = z + sheer(y)
        pts.append((s * hull(y, h), y, h))
        ways.append(Vector((s * (hull(y, h + 0.5) - hull(y, h - 0.5)), 0, 1)))
    p.bent(channel, pts, [wide] * (n - 1) + [wide * 0.8], 0.42, ways, 0.1)


def build():
    p = Part("CataclysmRailgun", (10, 48, 10), seed=257)
    with p.group("Storm inside the hull"):
        p.slab("Glow", right(-1.5), [(-19.0, -2.4), (-6.0, -2.9), (-6.0, 2.0), (-18.0, 2.0)], 3.0, 0.4, both=True)
        p.slab("Hardware", right(-0.5), box(-19.0, -4.5, -5.0, -1.5), 1.0, 0.1, both=True)
    gun(p, 9, SPINE, WIDTHS, LOW_LINE, LOW, back=-20)
    with p.group("Torn planks"):
        colors = ("Secondary", "Primary", "Primary", "Primary", "Primary", "Accent")
        for s in (1, -1):
            for k, c in enumerate(colors):
                z = -3.75 + 1.32 * k
                if s > 0 and k == 3:
                    # Torn away in the middle, so the ribs and the light show.
                    plank(p, c, s, z, -5.0, -8.4, n=4)
                    plank(p, c, s, z, -17.4, BOW, n=6)
                elif s > 0 and k == 2:
                    plank(p, c, s, z, -5.0, -10.6, n=4)
                    plank(p, c, s, z, -15.6, BOW, n=6)
                elif s < 0 and k == 3:
                    plank(p, c, s, z, -5.0, -12.6, n=5)
                    plank(p, c, s, z, -17.0, BOW, n=6)
                else:
                    plank(p, c, s, z, -5.0, BOW)
            deck = [(s * (hull(y, 3.4 + sheer(y)) - 0.1), y, 3.55 + sheer(y)) for y in (-5.0, -8, -11, -14, -17, -20, BOW)]
            p.bent("Secondary", [(a, b, min(c, 4.7)) for a, b, c in deck], [1.0] * 7, 0.4, (1, 0, 0), 0.1)
    with p.group("Ribs"):
        for y in (-7.0, -9.6, -12.2, -14.8, -17.4):
            for s in (1, -1):
                pts = [Vector((s * max(hull(y, z) - 0.42, 0.4), y, z)) for z in (3.4, 1.8, 0.2, -1.6, -3.2)] + [Vector((0, y, -4.2))]
                p.bent("Hardware", pts, [0.62] * 6, 0.62, (0, 1, 0), 0.1)
    with p.group("Keel and stem"):
        p.slab("Hardware", right(-0.5), [(-5.0, -4.9), (-21.8, -4.6), (-23.9, -2.6), (-24.0, 4.9), (-22.8, 4.9), (-22.6, -2.0), (-20.8, -3.6), (-5.0, -3.9)][::-1], 1.0, 0.16, both=True)
        p.slab("Hardware", right(-1.4), [(-23.0, 2.5), (-20.0, 2.5), (-20.0, 3.3), (-23.0, 3.3)], 2.8, 0.1, both=True)
    with p.group("Broken mast"):
        p.turned("Secondary", (0, -16.6, 1.6), (0, -17.0, 4.6), [(0, 0.75), (0.8, 0.62), (0.88, 0.4), (1, 0.12)], 10)
        p.horn("Secondary", [(0.2, -16.9, 4.35), (1.4, -13.4, 4.45), (2.7, -9.8, 4.25)], [0.48, 0.4, 0.2], 10)
        p.slab("Secondary", top(2.4, -13.0), box(-3.4, -1.0, 3.4, 1.0, 0.2), 0.5, 0.1)
        for x in (-0.6, 0.0, 0.6):
            p.horn("Detail", [(x * 0.4, -16.8, 4.2), (x * 3, -19.6, 3.9), (x * 0.8, -22.9, 4.55)], [0.12], 6)
    with p.group("Red bands"):
        for y, s, half, high in ((19.0, 1, 1.1, 2.65), (16.0, -1, 1.1, 2.7)):
            cuff(p, y, s, half, high)
    with p.group("Scope"):
        scope(p, 4.12, y0=-8.4, y1=3.8, channel="Hardware")
        for y in (-3.4, 1.0):
            p.slab("Hardware", right(-0.6), [(y - 0.9, 2.9), (y + 0.9, 2.9), (y + 0.45, 3.6), (y + 0.45, 4.6), (y - 0.45, 4.6), (y - 0.45, 3.6)], 1.2, 0.1, both=True)
    chips(p, CHIPS[8], 5)
    return p
