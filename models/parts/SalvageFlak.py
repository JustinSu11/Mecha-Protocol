"""Fireworks Stand: the Salvage flak gun. A market stall with a striped awning, on top of two fat barrels."""

from kit.flak import at, base
from kit.kit import Part, box, frame
from kit.weapon import collar, cross, front, right, top

GRADE = "Salvage"


def build():
    p = Part("SalvageFlak", (12, 30, 14), seed=503)
    base(p, "Airburst", box(-5.1, -5.2, 5.1, 5.0, 1.5), [(-5.0, -5.1), (4.8, -5.1), (5.2, -1.0), (4.2, 5.0), (-4.6, 5.2), (-5.2, 1.0)], (2, 3))
    # The awning: strips in turn, each with a round hem.
    for i in range(8):
        x = -5.6 + i * 1.4
        strip = [(x, -8.6), (x + 1.4, -8.6), (x + 1.4, 1.2), (x + 1.2, 1.75), (x + 0.7, 2.0), (x + 0.2, 1.75), (x, 1.2)]
        p.slab("Accent" if i % 2 else "Primary", frame((0, 0, 5.75), (1, 0, 0), (0, 0.997, -0.08)), strip, 0.4 + 0.05 * (i % 2), 0.1)
    for x in (-4.9, 4.9):
        for y, high in ((-7.6, 6.45), (0.4, 5.85)):
            p.turned("Accent", (x * 0.62, y, 3.6), (x, y, high), [(0, 0.34), (0.08, 0.34), (0.1, 0.22), (0.9, 0.22), (0.92, 0.34), (1, 0.34)], 12)
    # Firework tubes stand on the counter, in two bundles.
    p.armor("Primary", top(4.0), box(-3.0, -7.4, 3.0, 3.0, 0.9), 0.5, chips=2)
    for k, (x, y, tall) in enumerate(((-1.7, -5.0, 1.3), (-0.6, -5.6, 1.5), (0.6, -4.8, 1.2), (1.7, -5.5, 1.45), (-1.2, -1.2, 1.0), (0, -0.6, 1.15), (1.2, -1.4, 0.95))):
        p.turned("Accent" if k % 2 else "Primary", (x, y, 4.3), (x, y, 4.5 + tall), [(0, 0.55), (0.1, 0.6), (0.7, 0.6), (0.72, 0.68), (0.78, 0.68), (0.8, 0.5), (1, 0.06)], 16)
    for s in (1, -1):
        with p.placed(at(s * 2.65)):
            collar(p, "Primary", 5.6, 8.4, 1.65, 1.65, 0.5, sides=8, chamfer=0.16)
            collar(p, "Accent", 8.7, 9.3, 1.65, 1.65, 0.4, sides=26)
    p.slab("Primary", front(5.2), p.chipped([(-3.0, -3.4), (3.0, -3.4), (3.0, -1.9), (0.8, -1.4), (0.8, 1.4), (3.0, 1.9), (3.0, 3.6), (-3.0, 3.6), (-3.0, 1.9), (-0.8, 1.4), (-0.8, -1.4), (-3.0, -1.9)], 1), 0.8, 0.14)
    p.slab("Primary", cross(-11.9), p.chipped(box(-3.1, -3.2, 3.1, 3.4, 0.8), 2), 1.2, 0.3, both=True)
    p.patch("Accent", right(3.98, 2.6, -3.2), 0, 0, 1.8, 1.5, 0.2, True)
    p.hose([(2.0, -12.4, 2.2), (2.6, -13.6, 3.4), (2.0, -11.0, 4.6), (1.0, -9.0, 4.0)], 0.28)
    return p
