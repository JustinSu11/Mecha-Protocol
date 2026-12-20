"""Bottle Rocket: the Junk flak gun. Two barrels of patched pipe, with bottle rockets strapped to both sides."""

from kit.flak import at, base
from kit.kit import Part, box
from kit.weapon import collar, cross, flank, front, right, top, tube

GRADE = "Junk"


def build():
    p = Part("JunkFlak", (12, 30, 14), seed=501)
    base(p, "Flak", [(-5.0, -4.8), (4.4, -5.2), (5.3, -2.0), (4.9, 4.4), (-1.0, 5.3), (-5.3, 4.6)], [(-5.2, -4.4), (-1.2, -5.3), (5.0, -4.7), (5.2, 4.0), (2.4, 5.2), (-4.8, 4.9)], (3, 2))
    for s in (1, -1):
        with p.placed(at(s * 2.3)):
            collar(p, "Primary", 4.2, 6.1, 1.2, 1.2, 0.62 if s > 0 else 0.5, sides=22)
            collar(p, "Primary", 10.0, 11.3, 1.15, 1.15, 0.48 if s > 0 else 0.62, sides=22)
            collar(p, "Accent", 5.2, 5.6, 1.2, 1.2, 0.8, sides=22)
        p.patch("Accent", top(1.75, 5.2, s * 2.3), 0, 0, 1.5, 1.2, 0.15 * s, s > 0)
        # A rocket: a stick, a paper tube with two bands and a pointed cap.
        for z, y in ((1.5, -5.6), (-1.5, -6.4)):
            x = s * 4.55
            p.turned("Primary", (x, y - 4.4, z), (x, y, z), [(0, 0.95), (0.03, 1.05), (0.97, 1.05), (1, 0.95)], 20)
            p.turned("Accent", (x, y - 0.1, z), (x, y + 0.5, z), [(0, 1.25), (0.15, 1.3), (0.5, 0.95), (1, 0.1)], 20)
            for k in (3.7, 1.0):
                p.turned("Accent", (x, y - k, z), (x, y - k + 0.45, z), [(0, 1.05), (0.1, 1.16), (0.9, 1.16), (1, 1.05)], 20)
            p.turned("Accent", (x, y - 4.4, z), (x, y - 5.0, z), [(0, 0.6), (0.5, 0.5), (1, 0.75)], 16)
            p.slab("Accent", right(x + s * 0.95 - 0.16), [(y - 8.0, z - 0.16), (y - 0.8, z - 0.16), (y - 0.8, z + 0.16), (y - 8.0, z + 0.16)], 0.32, 0.05, both=True)
    flank(p, 3.0, p.chipped([(-11.8, -3.4), (-5.6, -3.7), (-5.6, 3.5), (-11.4, 3.2)], 2), 0.7, layer=None)
    p.armor("Primary", top(4.0), [(-3.0, -4.4), (2.8, -4.2), (3.0, 1.6), (1.2, 3.0), (-2.8, 2.6)], 0.8, chips=2)
    p.patch("Accent", top(4.75, -0.6, 0.6), 0, 0, 2.4, 1.8, -0.18, True)
    p.slab("Primary", front(5.2), p.chipped(box(-3.1, 1.7, 3.1, 3.6, 0.5), 1), 0.8, 0.2)
    p.slab("Primary", cross(-11.9), p.chipped(box(-3.2, -3.3, 3.2, 3.3, 0.9), 2), 1.3, 0.3, both=True)
    p.hose([(2.2, -12.4, -2.0), (3.6, -13.2, -3.2), (3.4, -9.0, -4.6), (2.4, -5.6, -4.0)], 0.28)
    p.hose([(-1.6, 5.0, 3.0), (-1.8, 6.4, 2.6), (-2.3, 6.6, 1.5)], 0.22)
    return p
