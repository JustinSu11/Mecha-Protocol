"""Snowplow: the Junk ram plate. The front of a town's snow truck: two flared blades that meet at a bow, and one lamp that still hangs on."""

from kit.armor import at, lamp, rod, tube
from kit.kit import Part, box
from kit.block import FRONT, on
from kit.ram import carrier, sheet, skin
from kit.blend import scars

GRADE = "Junk"
#         highway orange, rusted frame, worn steel, black rubber, bare scratches
COLORS = ("#c4682c", "#57412f", "#a9a698", "#1c1d1e", "#b9b5a8")


def blade(x, t):
    """Curved from top to bottom, swept back to the sides, and higher at its ends."""
    far = abs(x) / 11.8
    return 3.1 - 3.0 * far + 1.5 * (t - 0.5) ** 2 * 2 - 0.6 * (1 - far), -7.0 + (10.6 + 3.6 * far**1.5) * t


def edge(x, t):
    return blade(x, t)[0] + 0.3, blade(x, t)[1] - 0.7


def build():
    p = Part("JunkRamPlate", (24, 8, 16), seed=81)
    carrier(p)
    p.shared = set()
    with p.group("Black frame"):
        p.slab("Hardware", on(FRONT, -0.9), box(-9.6, -5.4, 9.6, 4.2, 1.0), 1.0, 0.15, both=True)
        for x in (-5.6, 5.6):
            p.slab("Hardware", on(FRONT, -0.3), box(x - 0.5, -5.8, x + 0.5, 3.4, 0.2), 1.1, 0.12)
    with p.group("Two flared blades"):
        for s in (1, -1):
            x0, x1 = sorted((s * 0.12, s * 11.8))
            sheet(p, "Primary", x0, x1, blade, 0.7, 0.0, 1.0, 10, 6)
            # Each blade has one bent stiffener high up, so the big face stays calm.
            y0, y1 = sorted((s * 0.8, s * 11.3))
            sheet(p, "Primary", y0, y1, lambda x, t: (blade(x, t)[0] + 0.28, blade(x, t)[1]), 0.6, 0.78, 0.88, 2, 5)
            for x in (3.4, 8.6):
                scars(p, skin(blade, s * x, 0.4, 0.02), 1.6, 0.9, 5, "Detail")
    with p.group("Cutting edges, worn bright"):
        for s in (1, -1):
            for a, b in ((0.35, 3.8), (4.0, 7.6), (7.8, 11.6)):
                x0, x1 = sorted((s * a, s * b))
                sheet(p, "Accent", x0, x1, edge, 0.9, 0.0, 0.14, 3, 2)
                for x in (a + 0.7, b - 0.7):
                    p.bolt(skin(edge, s * x, 0.09), 0, 0, 0, 0.28)
    with p.group("Bow made from a rail"):
        bow = [(0, blade(0, t)[1], blade(0, t)[0] - 0.02) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        tube(p, "Accent", bow, [0.55, 0.48, 0.5], 8)
    with p.group("Two marker poles"):
        for s in (1, -1):
            x = s * 8.3
            rod(p, "Accent", (x, 2.8, -0.4), (x, 7.8, -0.4), 0.22)
            for y in (6.0, 7.2):
                p.turned("Primary", at(x, y - 0.35, -0.4), at(x, y + 0.35, -0.4), [(0, 0.3), (0.1, 0.4), (0.9, 0.4), (1, 0.3)], 12)
    with p.group("Light bar with one lamp left"):
        p.slab("Secondary", on(FRONT, -0.8), box(-5.4, 4.2, 5.4, 5.3, 0.3), 1.1, 0.2, both=True)
        lamp(p, -3.6, 5.7, 0.1, 1.35, "Secondary", 1.0, "Accent")
        # The other one hangs from its wire.
        p.hose([at(3.2, 5.0, 0.2), at(3.8, 5.2, 1.0), at(4.4, 4.2, 1.6)], 0.16, "Hardware")
        p.turned("Secondary", at(4.3, 4.6, 0.9), at(5.0, 3.6, 2.1), [(0, 0.6), (0.3, 1.1), (0.85, 1.35), (1, 1.2), (1, 1.0), (0.6, 0.7)], 18)
    with p.group("A dent somebody welded shut"):
        p.patch("Secondary", skin(blade, 4.6, 0.52, 0.0), 0, 0, 2.6, 2.2, 0.2, welded=True)
    return p
