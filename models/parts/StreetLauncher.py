"""Party Popper: the Street splash launcher. A wide burst, so its cone opens to the whole width of the block. Streamers hang
out of it, and the pull ring is at the back."""

import math

from kit.kit import Part, box
from kit.launcher import pivot, shell, spine
from kit.weapon import bottom, collar, right, top, tube

GRADE = "Street"


def build():
    p = Part("StreetLauncher", (14, 28, 14), seed=211)
    spine(p, [(-6.0, -3.0), (-5.0, -5.0), (4.4, -5.0), (4.4, 5.0), (-5.0, 5.0), (-6.0, 3.0)])
    oct_ = [(-5.8, -3.6), (-3.8, -6.0), (3.8, -6.0), (5.8, -3.6), (5.8, 3.6), (3.8, 6.0), (-3.8, 6.0), (-5.8, 3.6)]
    pivot(p, oct_, oct_)
    p.armor("Primary", top(4.8), box(-4.2, -4.6, 4.2, 4.0, 1.2), 1.15, layer="Secondary", chips=1)
    p.armor("Primary", bottom(-4.8), box(-4.2, -4.6, 4.2, 4.0, 1.2), 1.15, layer="Primary", chips=1)

    # The cone in four steps. Each step is a shade wider, like a popper made of rolled sheet.
    cone = [(4.0, 4.2, 4.2), (6.2, 4.4, 4.4), (6.4, 4.9, 4.9), (8.6, 5.2, 5.2), (8.8, 5.7, 5.7), (11.0, 6.0, 6.0), (11.2, 6.4, 6.4), (13.5, 6.7, 6.7), (14, 6.5, 6.5)]
    tube(p, "Primary", cone + [(14, 5.9, 5.9), (10.5, 4.7, 4.7), (8.5, 4.2, 4.2)], sides=44)
    for y, r in ((6.1, 4.65), (8.5, 5.45), (10.9, 6.2)):
        collar(p, "Accent", y, y + 0.55, r, r, 0.3, sides=44)
    collar(p, "Hardware", 13.1, 13.7, 6.55, 6.55, 0.3, sides=44)
    # Slanted stripes in raised metal.
    for i in range(9):
        a = math.pi * 2 * i / 9
        path = [(math.cos(a + t * 0.1) * r, y, math.sin(a + t * 0.1) * r) for t, (y, r) in enumerate(((11.5, 6.42), (12.2, 6.52), (12.9, 6.62)))]
        p.horn("Accent", path, [0.3, 0.34, 0.3], 8, 0.5, (-math.sin(a), 0, math.cos(a)))
    shell(p, "Accent", (0, 8.8, 0), 3.7, (0, 1, 0))
    for i in range(5):
        a = math.pi * 2 * (i + 0.5) / 5
        shell(p, "Hardware", (math.cos(a) * 4.0, 10.0, math.sin(a) * 4.0), 0.9, (0, 1, 0), "Accent")
    # Streamers: flat ribbons that curl over the rim.
    for a, turns, way in ((-1.0, 1.6, 1), (-2.2, 1.3, -1), (-1.65, 2.0, 1)):
        c, s = math.cos(a), math.sin(a)
        path = [(c * 5.7, 12.4, s * 5.7), (c * 6.2, 13.6, s * 6.2)]
        for k in range(int(turns * 8)):
            t = k / 8
            path.append((c * 6.1 + way * 0.5 * math.sin(t * 6.283), 13.2 - t * 1.5 + 0.25 * math.cos(t * 6.283), max(-6.5, s * 6.7)))
        p.horn("Detail", path, [0.34], 8, 0.35, (c, 0, s))

    # The tail: bulging shells on the right, and the pull ring.
    p.turned("Primary", (0, -11.6, 0), (0, -4.8, 0), [(0, 2.6), (0.06, 3.2), (0.4, 3.9), (0.45, 4.4), (0.9, 4.8), (1, 4.8)], 40)
    for y, r in ((-9.2, 3.75), (-6.0, 4.7)):
        collar(p, "Accent", y, y + 0.7, r, r, 0.35, sides=40)
    for k in range(3):
        shell(p, "Accent" if k % 2 else "Secondary", (5.0, -10.4 + k * 2.5, 1.0 - k * 0.15), 1.35, (0, 0, 1))
        p.slab("Hardware", right(3.2), box(-10.8 + k * 2.5, -1.4, -10.0 + k * 2.5, -0.2, 0.2), 1.9, 0.1)
    p.slab("Hardware", right(3.0), box(-11.4, -1.9, -4.6, -1.2, 0.2), 3.4, 0.14)
    p.turned("Hardware", (0, -11.4, 0), (0, -12.6, 0), [(0, 1.6), (0.2, 1.75), (0.6, 1.75), (0.7, 1.1), (1, 0.9)], 24)
    ring = [(math.cos(t * math.pi / 8) * 2.1, -13.1 - 0.35 * math.sin(t * math.pi / 8), math.sin(t * math.pi / 8) * 2.1 - 2.3) for t in range(17)]
    p.horn("Accent", ring, [0.42], 12)
    p.turned("Hardware", (0, -12.2, 0), (0, -13.4, -0.3), [(0, 0.6), (0.4, 0.75), (0.8, 0.75), (1, 0.5)], 14)
    p.vent(top(4.05, -7.6), 3.2, 2.2, 4)
    return p
