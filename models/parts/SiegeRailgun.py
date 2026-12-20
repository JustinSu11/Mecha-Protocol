"""Horizon Breach: the Siege railgun. A long rail, stiffened like a bridge, with a counterweight at the back."""

from kit.kit import Part, box
from kit.railgun import RAILS, base, clamp, mantlet, shoe
from kit.weapon import bottom, cross, flank, flip, out, right, top

GRADE = "Siege"


def build():
    p = Part("SiegeRailgun", (10, 48, 10), seed=307)
    half, _ = RAILS["Long rail"]
    base(p, "Long rail", box(-4.7, -4.7, 4.7, 4.7, 1.5), box(-4.7, -4.7, 4.7, 4.7, 1.5))

    # The counterweight: three cast slabs on a frame, each bolted on by itself.
    for y in (-14.0, -16.6, -19.2):
        p.slab("Primary", cross(y), p.chipped(box(-4.3, -4.5, 4.3, 3.0, 1.1), 1), 2.2, 0.38, both=True)
        for x in (-3.3, 3.3):
            for z in (-3.5, 2.0):
                p.bolt(cross(y - 2.2), x, z, 0, 0.36)
    for x in (-4.45, 3.75):
        p.slab("Accent", right(x), [(-21.6, -1.6), (-12.8, -1.6), (-12.8, 0.2), (-21.6, 0.2)], 0.7, 0.14, both=True)
    flank(p, 1.9, box(-13.6, -3.4, -5.2, 2.6, 1.1), 1.3, layer="Primary", chips=1)
    p.armor("Primary", bottom(-2.1), box(-2.0, -13.4, 2.0, 2.0, 0.9), 1.2, chips=1)
    for x in (-1, 1):
        p.slab("Accent", right(x * 3.6 - 0.25), box(-10.6, -1.4, -7.6, 0.6, 0.3), 0.5, 0.08, both=True)
        p.slab("Glow", right(x * 3.85 - 0.2), box(-10.0, -0.7, -8.2, -0.1, 0.1), 0.4, 0.04, both=True)
        for k in range(4):
            p.slab("Accent", right(x * 3.95 - 0.2), box(-9.85 + k * 0.5, -1.0, -9.7 + k * 0.5, 0.2), 0.4, 0.03, both=True)

    mantlet(p, [(-2.6, -4.4), (2.6, -4.4), (3.6, -3.2), (3.6, 3.2), (2.6, 4.4), (-2.6, 4.4), (-3.6, 3.2), (-3.6, -3.2)], chips=1)
    # A truss on the back of each rail: a chord, posts and struts.
    for s in (1, -1):
        chord = [(5.6, 3.9), (17.4, 3.5), (20.6, 2.2), (20.6, 2.7), (17.6, 4.1), (5.6, 4.6)]
        p.slab("Primary", right(-0.9), flip(chord, s), 1.8, 0.16, both=True)
        stops = (6.6, 9.4, 12.2, 15.0, 17.6)
        for a, b in zip(stops, stops[1:]):
            p.slab("Accent", right(-0.4), flip([(a, 2.2), (a + 0.6, 2.2), (b, 3.9), (b - 0.6, 3.9)], s), 0.8, 0.1, both=True)
        for y in stops:
            p.slab("Primary", right(-0.7), flip(box(y - 0.35, 2.2, y + 0.35, 3.9, 0.1), s), 1.4, 0.1, both=True)
        for y in (14.9, 20.2):
            clamp(p, s, y, half, 1.25, 2.35, 0.6)
        shoe(p, s, half, [(21.2, 1.45), (23.2, 1.45), (23.8, 2.0), (23.2, 3.3), (21.6, 3.3), (21.2, 2.8)], 0.8)
        p.slab("Primary", out(s)(2.3 * s), box(-1.9, 21.4, 1.9, 23.3, 0.3), 1.0, 0.18)
    for x in (-1, 1):
        p.hose([(x * 2.4, -13.6, 2.8), (x * 2.6, -9.0, 3.7), (x * 2.2, -5.0, 3.6), (x * 1.8, -1.5, 2.2)], 0.24)
    p.fins("Detail", top(2.15, 0.8), 3.0, 1.2, 3.4, 6)
    return p
