"""Road Grader: the Street ram plate. A solid steel wedge as deep as its block, with warning stripes and two tilt cylinders."""

from kit.kit import Part, box, frame
from kit.ram import carrier, sheet, side, skin

GRADE = "Street"


def blade(x, t):
    # Steep at the bottom like a shovel and curled over at the top.
    return 3.7 - 4.6 * t + 3.5 * t**3, -7.7 + 14.2 * t


def build():
    p = Part("StreetRamPlate", (24, 8, 16), seed=803)
    carrier(p)
    sheet(p, "Primary", -10.9, 10.9, blade, low=0.04, rows=14, back=-1.1)
    # The cutting edge: three bolted blades.
    for x0 in (-10.8, -3.55, 3.7):
        sheet(p, "Accent", x0, x0 + 7.1, lambda x, t: (blade(x, t)[0] + 0.2, blade(x, t)[1]), 1.6, -0.01, 0.13, 3)
        for k in range(4):
            p.bolt(skin(blade, x0 + 7.1 * (k + 0.5) / 4, 0.08, 0.2), 0, 0, 0, 0.32)
    # Warning stripes that lie on the curve.
    for x0 in (-9.4, -6.0, -2.6, 0.8, 4.2, 7.6):
        rings = []
        for k in range(9):
            t = 0.2 + 0.36 * k / 8
            (y, z), x = blade(0, t), x0 + 2.6 * k / 8
            rings.append([(x - 0.75, y - 0.2, z), (x + 0.75, y - 0.2, z), (x + 0.75, y + 0.14, z), (x - 0.75, y + 0.14, z)])
        p.loft("Accent", frame((0, 0, 0), (1, 0, 0), (0, 1, 0)), rings)
    # A frame of heavy plate over the top half.
    for s in (1, -1):
        for x0, x1 in ((0.5, 5.2), (5.8, 10.6)):
            a, b = sorted((s * x0, s * x1))
            sheet(p, "Primary", a, b, lambda x, t: (blade(x, t)[0] + 0.4, blade(x, t)[1]), 0.8, 0.64, 0.93, 6)
            for x in (a + 0.6, b - 0.6):
                for t in (0.68, 0.89):
                    p.rivet(skin(blade, x, t, 0.4), 0, 0, 0, 0.22)
        # Thick cheeks on both ends.
        cheek = [(-1.6, -7.2), (2.6, -7.95), (3.95, -7.95), (3.95, -6.6), (1.9, -1.5), (1.7, 3.0), (2.9, 6.4), (2.2, 7.6), (-0.4, 7.6), (-1.6, 6.2)]
        p.slab("Primary", side(10.6 if s > 0 else -11.75), cheek, 1.15, 0.3, both=True)
        trim = side(11.75)
        for y, z in ((-0.6, 5.8), (-0.6, -5.8), (1.6, -5.4), (0.8, 5.8)):
            face = trim if s > 0 else frame((-11.75, 0, 0), (0, -1, 0), (0, 0, 1))
            p.rivet(face, y * s, z, -0.02, 0.2)
        # The tilt cylinders reach over the top to the cheeks.
        p.turned("Accent", (s * 2.2, -1.6, 6.9), (s * 6.6, -0.2, 6.9), [(0, 0.5), (0.05, 0.82), (0.9, 0.82), (0.93, 0.95), (0.99, 0.95), (1, 0.5)], 16)
        p.turned("Detail", (s * 6.5, -0.23, 6.9), (s * 10.9, 1.1, 6.9), [(0, 0.45), (1, 0.45)], 12)
        p.slab("Primary", frame((s * 2.2, -1.6, 5.6), (1, 0, 0), (0, 1, 0)), box(-0.9, -0.8, 0.9, 0.9, 0.3), 2.3, 0.25, both=True)
    # The top edge is rolled over.
    p.turned("Accent", (-10.9, 2.2, 6.6), (10.9, 2.2, 6.6), [(0, 0.55), (1, 0.55)], 16)
    return p
