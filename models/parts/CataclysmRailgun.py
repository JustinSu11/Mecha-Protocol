"""Stormline: the Cataclysm railgun. A fishing boat that a storm threw ashore. Its planks are torn open at the back, the storm
still glows between the ribs, and two of its spars are the rails."""

from mathutils import Vector

from kit.blend import core, scars, shells, side_mount, slots
from kit.kit import Part, box
from kit.railgun import rails, scope
from kit.weapon import out, right, top

GRADE = "Cataclysm"
MUZZLE = (0, 23.0, 0)
GLOW = "#4fe0ff"
#         peeling teal, bleached wood, peeling red, black tar, wet rope
COLORS = ("#2f6b66", "#a39a88", "#8e3a2c", "#1a1b1c", "#8a7550")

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
    with p.group("Black core with the light strip"):
        core(p, -20.0, 6.4, 1.95)
        p.slab("Glow", right(-1.5), [(-19.0, -2.4), (-6.0, -2.9), (-6.0, 2.2), (-18.0, 2.2)], 3.0, 0.4, both=True)
        p.slab("Hardware", right(-0.5), box(-19.0, -4.5, -6.0, -1.5), 1.0, 0.1, both=True)
    with p.group("Upper and lower shell"):
        shells(p, [(-4.6, 2.25, 3.2), (-4.2, 2.25, 3.6), (4.2, 2.25, 3.6), (5.8, 2.1, 2.8)])
        slots(p, 3.58, (0.4, 1.7), 1.0)
    with p.group("Shared weapon mount"):
        side_mount(p, side=5.0, inner=2.35)
    with p.group("Two long spars"):
        rails(p, "Secondary", [(3.6, 1.2), (23.0, 1.2), (24, 1.5), (23.4, 2.0), (23.9, 2.3), (22.6, 2.5), (3.6, 2.5)], 1.15, y1=22.6)
        for s in (1, -1):
            scars(p, out(s)(2.5 * s, 12), 0.7, 7.0, 7, "Hardware")
    with p.group("Rope and iron on the spars"):
        for s in (1, -1):
            for y in (7.0, 14.0, 20.6):
                hoop = [(-1.3, 1.35), (-1.3, 2.3), (-0.95, 2.66), (0.95, 2.66), (1.3, 2.3), (1.3, 1.35)]
                p.bent("Accent", [Vector((a, y, b * s)) for a, b in hoop], [0.9] * 6, 0.34, (0, 1, 0))
            for k in range(4):
                p.loop("Detail", [(a, 10.0 + k * 0.42 + 0.1 * a, b + 1.97 * s) for a, b in box(-1.27, -0.64, 1.27, 0.64, 0.25)], 0.23, 8)
    with p.group("Torn planks"):
        colors = ("Accent", "Primary", "Primary", "Secondary", "Primary", "Accent")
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
    with p.group("Deck grating"):
        for i in range(10):
            y = -5.9 - 1.42 * i
            w = hull(y, 2.4) - 0.35
            p.slab("Hardware", top(2.15, y), box(-w, -0.42, w, 0.42, 0.1), 0.45, 0.1)
        for x in (-1.1, 0.75):
            p.slab("Hardware", top(2.05, -12.4, x), box(0, -6.8, 0.35, 6.8), 0.4, 0.06)
    with p.group("Keel and stem"):
        p.slab("Hardware", right(-0.5), [(-5.0, -4.9), (-21.8, -4.6), (-23.9, -2.6), (-24.0, 4.9), (-22.8, 4.9), (-22.6, -2.0), (-20.8, -3.6), (-5.0, -3.9)][::-1], 1.0, 0.16, both=True)
        p.slab("Hardware", right(-1.4), [(-23.0, 2.5), (-20.0, 2.5), (-20.0, 3.3), (-23.0, 3.3)], 2.8, 0.1, both=True)
    with p.group("Broken mast"):
        p.turned("Secondary", (0, -16.6, 1.6), (0, -17.0, 4.6), [(0, 0.75), (0.8, 0.62), (0.88, 0.4), (1, 0.12)], 10)
        p.horn("Secondary", [(0.2, -16.9, 4.35), (1.4, -13.4, 4.45), (2.7, -9.8, 4.25)], [0.48, 0.4, 0.2], 10)
        p.slab("Secondary", top(2.4, -13.0), box(-3.4, -1.0, 3.4, 1.0, 0.2), 0.5, 0.1)
        for x in (-0.6, 0.0, 0.6):
            p.horn("Detail", [(x * 0.4, -16.8, 4.2), (x * 3, -19.6, 3.9), (x * 0.8, -22.9, 4.55)], [0.12], 6)
    with p.group("Scope"):
        scope(p, 4.12, y0=-8.4, y1=3.8, channel="Hardware")
        for y in (-3.4, 1.0):
            p.slab("Accent", right(-0.6), [(y - 0.9, 2.9), (y + 0.9, 2.9), (y + 0.45, 3.6), (y + 0.45, 4.6), (y - 0.45, 4.6), (y - 0.45, 3.6)], 1.2, 0.1, both=True)
    return p
