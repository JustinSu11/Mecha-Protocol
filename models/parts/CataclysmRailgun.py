"""Stormline: the Cataclysm railgun. A long rail that was struck and kept the bolt: a white line runs between the rails and
forks near the muzzle."""

from kit.kit import Part, box
from kit.railgun import RAILS, base, clamp, mantlet, shoe
from kit.weapon import bottom, cross, flank

GRADE = "Cataclysm"
GLOW = "#f2fbff"


def insulator(p, a, b, size=1.0):
    """A stack of disks with a rod through it."""
    stack = [(0, 0.5)]
    for k in range(4):
        stack += [(0.05 + k * 0.17, 0.72), (0.1 + k * 0.17, 0.72), (0.12 + k * 0.17, 0.42), (0.19 + k * 0.17, 0.42)]
    p.turned("Accent", a, b, [(t, r * size) for t, r in stack + [(0.75, 0.3), (1, 0.08)]], 14)


def bolt(p, points, r):
    """A jagged line of light: straight pieces with a sharp corner between them."""
    for a, b in zip(points, points[1:]):
        end = [b[i] + (b[i] - a[i]) * 0.04 for i in range(3)]
        p.turned("Glow", a, end, [(0, r * 0.7), (0.1, r), (0.9, r * 0.85), (1, r * 0.6)], 8)


def build():
    p = Part("CataclysmRailgun", (10, 48, 10), seed=317)
    half, _ = RAILS["Long rail"]
    torn = [(-5.4, -3.2), (-3.4, -4.8), (3.0, -4.7), (5.4, -3.4), (4.7, -0.6), (5.8, 1.4), (4.0, 4.7), (-3.2, 4.8), (-4.7, 2.4), (-5.8, 0.4)]
    base(p, "Long rail", [(-a, b) for a, b in reversed(torn)], torn, chips=(2, 2))

    # The armor split along a crack, so every plate has one jagged edge.
    flank(p, 1.9, [(-12.0, -3.0), (-5.0, -3.4), (-5.0, 2.2), (-8.0, 2.8), (-11.0, 2.2), (-10.2, 0.2)], 1.1, layer="Primary", chips=1)
    flank(p, 1.9, [(-20.0, -2.4), (-13.0, -3.0), (-11.2, 0.0), (-12.0, 2.4), (-18.6, 2.8), (-20.4, 1.0)], 1.5, chips=2)
    p.armor("Primary", bottom(-2.1), [(-2.0, -19.4), (2.0, -18.6), (2.0, -9.6), (0.2, -8.4), (-2.0, -9.8)], 1.1, chips=1)
    p.armor("Primary", bottom(-2.1), [(-2.0, -8.2), (0.2, -7.0), (2.0, -8.0), (2.0, 2.0), (-2.0, 2.0)], 1.1, chips=1)
    for x, y, tall in ((-1.3, -15.8, 2.0), (1.2, -17.4, 2.8), (-0.6, -19.2, 2.4)):
        insulator(p, (x, y, 2.0), (x, y, 2.0 + tall))
    p.slab("Primary", cross(-19.8), p.chipped(box(-3.0, -3.2, 3.0, 2.8, 1.0), 2), 1.8, 0.35, both=True)

    mantlet(p, [(-2.6, -4.6), (1.8, -4.6), (3.7, -3.2), (3.2, 0.2), (3.7, 2.8), (2.0, 4.6), (-2.2, 4.4), (-3.7, 2.9), (-3.4, -0.4), (-3.7, -3.0)])
    # The bolt. It starts in the mantlet and ends on both rails.
    r = p.random
    line = [(0, 4.4, 0)] + [(r.uniform(-0.3, 0.3), 6.2 + i * 1.5, r.uniform(-0.28, 0.28)) for i in range(8)]
    bolt(p, line, 0.2)
    root = line[-1]
    for s, reach in ((1, 22.4), (-1, 21.2)):
        fork = [(0.4 * s, root[1] + 1.2, 0.3 * s), (-0.2 * s, root[1] + 2.2, 0.45 * s), (0.2 * s, reach - 0.8, 0.8 * s), (0, reach, 1.25 * s)]
        bolt(p, [root] + fork, 0.15)
    for i, s in ((2, 1), (4, -1), (6, 1)):
        x, y, z = line[i]
        bolt(p, [(x, y, z), (x + 0.4, y + 0.7, 0.55 * s), (x + 0.1, y + 1.3, 0.7 * s), (x + 0.3, y + 1.9, 1.25 * s)], 0.1)

    # Split sleeves on the rails. Their ends are peeled up, and every clamp has an insulator.
    for s in (1, -1):
        for y in (6.0, 10.6, 14.8):
            for x in (-1, 1):
                lean = 0.4 + r.random() * 0.5
                peel = [(x * 0.9, y, 2.5 * s), (x * 1.3, y + 1.6, 2.9 * s), (x * 1.5, y + 3.0, (3.1 + lean * 0.5) * s), (x * 1.8, y + 3.9, (3.4 + lean) * s)]
                p.horn("Primary", peel, [0.8, 1.1, 0.8, 0.05], 6, 0.35, (1, 0, 0))
        for y in (9.8, 14.0, 18.4):
            clamp(p, s, y, half, 1.25, 2.35, 0.55)
            insulator(p, (0, y, 2.9 * s), (0, y, 4.8 * s), 0.9)
        shoe(p, s, half, [(19.8, 1.5), (22.6, 1.4), (23.9, 1.9), (22.4, 2.6), (23.0, 3.4), (20.6, 2.9)], 0.5)
    for x in (-1, 1):
        p.hose([(x * 1.2, -17.0, 4.0), (x * 2.6, -15.0, 3.6), (x * 2.6, -12.4, 3.5), (x * 1.4, -11.4, 2.2)], 0.2)
    return p
