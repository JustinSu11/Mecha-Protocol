"""Pigeon Chaser: the Street flak gun. Long thin barrels and a ring sight, with bird spikes on every ledge and a
weather vane."""

import math

from kit.flak import at, base, roof
from kit.kit import Part, box
from kit.weapon import collar, flank, flank_slab, front, right, top

GRADE = "Street"


def build():
    p = Part("StreetFlak", (12, 30, 14), seed=507)
    eight = [(math.cos(math.pi / 8 + math.pi / 4 * i) * 5.5, math.sin(math.pi / 8 + math.pi / 4 * i) * 5.5) for i in range(8)]
    base(p, "High angle", eight, eight, (1, 1))
    roof(p, -11.4, -4.2, chips=1)
    p.armor("Primary", top(4.0), [(-3.0, -1.8), (-1.2, -1.8), (-1.2, 3.2), (-3.0, 2.2)], 0.7, layer=None)
    p.armor("Primary", top(4.0), [(1.2, -1.8), (3.0, -1.8), (3.0, 2.2), (1.2, 3.2)], 0.7, layer=None)
    r = p.random
    # The spikes, in rows on the roof and on the barrels.
    for x in (-2.6, 2.6):
        for i in range(7):
            y = -10.8 + i * 0.95
            p.horn("Accent", [(x, y, 4.7), (x + r.uniform(-0.25, 0.25), y + 0.2, 5.6), (x * 1.12, y + r.uniform(-0.3, 0.5), 6.6)], [0.16, 0.13, 0.03], 6)
    for s in (1, -1):
        with p.placed(at(s * 2.0)):
            collar(p, "Primary", -0.6, 1.4, 0.95, 0.95, 0.65, sides=8, chamfer=0.16)
            collar(p, "Primary", 9.6, 10.8, 0.75, 0.75, 0.5, sides=22)
            collar(p, "Accent", 11.2, 11.6, 0.75, 0.75, 0.42, sides=22)
            p.slab("Accent", top(1.15), box(-0.3, 2.0, 0.3, 8.2, 0.1), 0.2, 0.05)
            for i in range(6):
                y = 2.6 + i * 1.0
                p.horn("Accent", [(0, y, 1.2), (0.1 * s, y + 0.1, 1.9), (0.3 * s, y + 0.3, 2.6)], [0.13, 0.1, 0.03], 6)
            for i in range(5):
                for a in (0.0, math.pi):
                    p.turned("Detail", (math.cos(a) * 1.0, 2.6 + i * 1.2, 0), (math.cos(a) * 1.27, 2.6 + i * 1.2, 0), [(0, 0.3), (0.6, 0.3), (1, 0.18)], 12)
    # The weather vane at the back: an arrow with a tail and a crossbar.
    p.turned("Accent", (0, -8.0, 4.8), (0, -8.0, 6.2), [(0, 0.5), (0.1, 0.5), (0.2, 0.18), (0.8, 0.18), (0.85, 0.32), (1, 0.28)], 12)
    vane = [(-11.2, 5.7), (-10.4, 6.2), (-11.2, 6.75), (-9.9, 6.75), (-9.4, 6.35), (-6.4, 6.35), (-6.4, 6.8), (-5.0, 6.2), (-6.4, 5.65), (-6.4, 6.05), (-9.4, 6.05), (-9.9, 5.7)]
    p.slab("Primary", right(-0.17), vane[::-1], 0.34, 0.05, both=True)
    flank(p, 3.0, [(-11.6, -2.6), (-10.6, -3.6), (-6.2, -3.6), (-6.2, 3.4), (-10.6, 3.4), (-11.6, 2.4)], 1.1, chips=1)
    flank_slab(p, "Accent", 4.05, [(-10.2, -0.5), (-8.0, -0.5), (-8.0, -1.4), (-6.7, 0), (-8.0, 1.4), (-8.0, 0.5), (-10.2, 0.5)], 0.3, 0.08)
    p.slab("Primary", front(5.2), box(-3.0, 1.3, 3.0, 3.6, 0.8), 0.8, 0.2)
    p.slab("Primary", front(5.2), box(-3.0, -3.6, 3.0, -1.3, 0.8), 0.8, 0.2)
    p.hose([(1.6, -12.6, -2.2), (2.8, -13.4, -3.4), (2.8, -9.6, -4.8), (1.8, -7.0, -4.0)], 0.26)
    p.hose([(-1.6, -12.6, -2.2), (-2.8, -13.4, -3.4), (-2.8, -9.6, -4.8), (-1.8, -7.0, -4.0)], 0.26)
    return p
