"""Street Sweeper: the Street scattergun. A choke, so the barrel gets narrower in steps. Brushes hang under it and a rack
of shells is on the side."""

from kit.kit import Part, box
from kit.scattergun import bores, pivot, spine
from kit.weapon import bottom, breech_cap, collar, cross, right, left, top, tube

GRADE = "Street"


def build():
    p = Part("StreetScattergun", (12, 24, 10), seed=127)
    spine(p, [(-10.4, -2.6), (3.6, -3.2), (3.6, 3.2), (-6.0, 3.2), (-10.4, 1.8)])
    plate = [(-4.6, -3.2), (-3.2, -4.5), (3.2, -4.5), (4.6, -2.6), (4.6, 2.6), (3.2, 4.5), (-3.2, 4.5), (-4.6, 3.2)]
    pivot(p, plate, plate)
    for out, z in ((top, 3.0), (bottom, -3.0)):
        p.armor("Primary", out(z), box(-3.3, -4.2, 3.3, 3.2, 1.0), 1.15, layer="Primary", chips=1)

    # Three steps down to the muzzle.
    tube(p, "Primary", [(3.0, 4.6, 3.6), (5.6, 4.6, 3.6), (6.4, 3.9, 3.0), (8.0, 3.9, 3.0), (8.7, 3.2, 2.45), (11.5, 3.0, 2.3), (12, 2.8, 2.1), (12, 2.35, 1.7, 0.6), (7.5, 2.6, 1.9, 0.6)])
    collar(p, "Accent", 4.3, 5.3, 4.6, 3.6, 0.4)
    collar(p, "Accent", 7.1, 7.9, 3.9, 3.0, 0.38)
    collar(p, "Hardware", 10.5, 11.6, 3.1, 2.35, 0.45)
    bores(p, 7.8, 2.5, 1.8)
    # The brush: two rows of stiff steel bundles under the barrel.
    p.slab("Secondary", bottom(-3.0), box(-2.6, 5.6, 2.6, 11.0, 0.6), 0.6, 0.14)
    for i in range(5):
        for j in range(4):
            x, y = (j - 1.5) * 1.35, 6.2 + i * 1.05
            p.turned("Detail" if (i + j) % 2 else "Hardware", (x, y, -3.4), (x * 1.06, y + 0.25, -4.88), [(0, 0.3), (0.25, 0.3), (0.3, 0.22), (0.8, 0.36), (1, 0.32)], 12)
    # Sight rail with a light cover of fins.
    p.slab("Hardware", top(3.4), box(-0.7, 3.4, 0.7, 10.2, 0.25), 0.7, 0.12)
    p.fins("Hardware", top(4.0, 5.4), 1.9, 0.75, 3.2, 6)
    p.slab("Accent", right(-0.3), [(9.0, 3.8), (10.1, 3.8), (9.8, 4.7), (9.3, 4.7)], 0.6, 0.1, both=True)

    # Six spare shells in clips on the right, two exhausts on the left.
    p.slab("Primary", cross(-4.8), p.chipped(box(-3.5, -3.3, 3.5, 3.3, 1.1), 1), 5.2, 0.3, both=True)
    p.slab("Secondary", right(3.4), box(-10.4, -2.6, -5.1, 2.6, 0.5), 0.6, 0.14)
    shell = [(0, 0.5), (0.03, 0.62), (0.12, 0.62), (0.14, 0.52), (0.35, 0.52), (0.36, 0.56), (0.92, 0.56), (1, 0.42)]
    for i in range(4):
        y = -9.7 + i * 1.3
        p.turned("Accent" if i % 2 else "Hardware", (4.6, y, -2.3), (4.6, y, 2.3), shell, 16)
    for z in (-1.35, 1.1):
        p.slab("Primary", right(4.0), box(-10.5, z - 0.3, -5.0, z + 0.3, 0.12), 1.25, 0.1)
        for i in range(5):
            p.bolt(right(5.25, -10.35 + i * 1.3, z), 0, 0, 0, 0.17)
    p.armor("Primary", left(-3.4), box(5.2, -2.6, 10.2, 2.4, 0.9), 0.9, layer="Primary", chips=1)
    for z in (-1.5, 0.0):
        p.turned("Hardware", (-4.7, -6.2, z), (-4.9, -11.6, z - 0.2), [(0, 0.4), (0.06, 0.6), (0.5, 0.6), (0.55, 0.5), (0.9, 0.5), (0.92, 0.6), (1, 0.6), (1, 0.42), (0.85, 0.4), (0.85, 0.05)], 16)
    p.vent(top(3.3, -7.4), 3.6, 3.4, 5)
    breech_cap(p, -9.8, 1.8, 2.5, 8, -12)
    return p
