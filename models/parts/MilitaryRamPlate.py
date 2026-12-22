"""Mine Plow: the Military ram plate. The blade of an engineer tank in desert paint: two shares, ten tines and a clear lane in the middle."""

from kit.armor import at, lamp, rod, tube
from kit.blend import scars
from kit.block import FRONT, on, shock
from kit.kit import Part, box
from kit.ram import carrier, sheet, skin

GRADE = "Military"
GLOW = "#ffcf7a"
#         desert sand, dark sand, worn steel, black rubber, bare steel
COLORS = ("#bfa677", "#7c6a48", "#8d8f8a", "#1c1c1a", "#b9b7ad")


def share(x, t):
    """Each share sweeps outward and rolls over at the top."""
    far = (abs(x) - 1.6) / 10.2
    return 2.1 - 1.6 * far + 1.6 * (t - 0.45) ** 2 * 2, -4.6 + (9.4 + 1.6 * far) * t


def build():
    p = Part("MilitaryRamPlate", (24, 8, 16), seed=85)
    carrier(p)
    p.shared = set()
    with p.group("Black core"):
        p.slab("Hardware", on(FRONT, -0.9), box(-10.0, -4.4, 10.0, 5.0, 0.8), 1.1, 0.15, both=True)
    with p.group("Two shares"):
        for s in (1, -1):
            x0, x1 = sorted((s * 1.7, s * 11.8))
            sheet(p, "Primary", x0, x1, share, 0.75, 0.0, 1.0, 10, 5)
            for x in (4.0, 8.4):
                scars(p, skin(share, s * x, 0.3, 0.02), 1.6, 1.0, 6, "Detail")
    with p.group("Light strip over the shares"):
        for s in (1, -1):
            x0, x1 = sorted((s * 2.6, s * 11.0))
            sheet(p, "Glow", x0, x1, lambda x, t: (share(x, t)[0] + 0.16, share(x, t)[1]), 0.4, 0.8, 0.84, 1, 4)
    with p.group("Ten tines that dig"):
        for s in (1, -1):
            for i in range(5):
                x = s * (2.5 + i * 2.1)
                y, z = share(x, 0.0)
                tine = [(x, z + 0.9, y - 0.1), (x, z + 0.2, y + 0.15), (x, z - 1.5, y + 0.3), (x, z - 2.9, y + 0.75)]
                p.bent("Accent", [at(*v) for v in tine], [0.95, 0.9, 0.75, 0.2], 0.65, (1, 0, 0), 0.12)
                p.bolt(skin(share, x, 0.13, 0.25), 0, 0, 0, 0.3, "Secondary")
    with p.group("Middle post with a lamp"):
        p.slab("Secondary", on(FRONT, -0.4), box(-1.35, -4.4, 1.35, 6.4, 0.5), 2.0, 0.35, both=True)
        lamp(p, 0, 4.5, 1.5, 1.0, "Hardware", 0.9)
        # The sign of a bridge layer is only a triangle here.
        p.slab("Accent", on(FRONT, 1.6), [(-0.9, 0.6), (0.9, 0.6), (0, 2.3)], 0.2, 0.06)
    with p.group("Four shock absorbers"):
        for s in (1, -1):
            for y, z in ((6.3, 0.9), (-3.2, 0.9)):
                shock(p, (-s * 1.2, z - 0.4, y - 0.2), (-s * 6.8, z + (0.2 if y > 0 else -0.4), y + 0.3), 0.8, 7)
    with p.group("Upper beam and tow cable"):
        p.slab("Secondary", on(FRONT, -0.7), box(-10.8, 5.0, 10.8, 5.9, 0.3), 1.2, 0.25, both=True)
        cable = [(-9.6, 5.8, 0.6), (-8.0, 7.0, 0.5), (-4.2, 7.4, 0.5), (0, 7.0, 0.9), (4.2, 7.4, 0.5), (8.0, 7.0, 0.5), (9.6, 5.8, 0.6)]
        tube(p, "Hardware", cable, [0.34], 10)
        for x in (-6.2, 0, 6.2):
            p.slab("Primary", on(FRONT, -0.1), box(x - 0.45, 5.4, x + 0.45, 7.75, 0.2), 1.3, 0.2, both=True)
    return p
