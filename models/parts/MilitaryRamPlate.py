"""Mine Plow: the Military ram plate. Two blades with tines that dig, a gap for the lane between them, and four big shock absorbers."""

from kit.block import FRONT, on, shock
from kit.kit import Part, box
from kit.ram import carrier, sheet, side, skin

GRADE = "Military"


def blade(x, t):
    return 3.2 - 0.2 * abs(x) + 1.1 * ((t - 0.5) / 0.5) ** 2 - 1.0, -4.6 + 11.6 * t


def build():
    p = Part("MilitaryRamPlate", (24, 8, 16), seed=805)
    carrier(p)
    for s in (1, -1):
        a, b = sorted((s * 1.9, s * 11.7))
        sheet(p, "Primary", a, b, blade, 0.55)
        # A frame of flat steel around each blade.
        for t0, t1 in ((0.0, 0.1), (0.88, 1.0)):
            sheet(p, "Accent", a + 0.1, b - 0.1, lambda x, t: (blade(x, t)[0] + 0.2, blade(x, t)[1]), 0.5, t0, t1, 3)
        for x0, x1 in ((1.95, 2.75), (10.9, 11.65)):
            c, d = sorted((s * x0, s * x1))
            sheet(p, "Primary", c, d, lambda x, t: (blade(x, t)[0] + 0.28, blade(x, t)[1]), 0.6, 0.1, 0.88, 8)
        for k in range(6):
            x = s * (2.6 + k * 1.75)
            for t in (0.05, 0.94):
                p.rivet(skin(blade, x, t, 0.2), 0, 0, 0, 0.2)
        # The tines: flat fingers that comb the ground.
        for k in range(5):
            x = s * (2.8 + k * 2.1)
            y = blade(x, 0)[0]
            tine = [(y - 0.9, -3.2), (y + 0.15, -3.2), (y + 0.1, -5.2), (y + 0.55, -6.6), (min(y + 1.6, 3.9), -7.5), (min(y + 1.4, 3.7), -7.9), (y + 0.4, -7.9), (y - 0.7, -6.6), (y - 1.1, -5.0)]
            p.slab("Accent", side(x - 0.45), tine[::-1], 0.9, 0.2, both=True)
            p.slab("Primary", on(FRONT, y - 0.2, 0, -x, -4.2), box(-0.7, -0.75, 0.7, 0.75, 0.2), 0.75, 0.18, both=True)
            p.bolt(on(FRONT, y + 0.55, 0, -x, -4.2), 0, 0, 0, 0.3)
        # The shock absorbers.
        for z in (5.0, -2.6):
            shock(p, (s * 2.8, -1.9, z * 0.95), (s * 9.4, -0.55, z), 0.9, 8)
        # Marks for mines that it found, and a rod that shows the edge of the lane.
        for k in range(4 if s > 0 else 2):
            p.slab("Accent", skin(blade, s * (5.0 + k * 0.95), 0.55, -0.08), [(-0.4, -1.2), (0.0, -1.2), (0.4, 1.2), (0.0, 1.2)], 0.25, 0.06)
        p.turned("Accent", (s * 11.2, 0.6, 3.0), (s * 11.2, 0.6, 7.95), [(0, 0.35), (0.7, 0.3), (0.72, 0.55), (0.9, 0.55), (1, 0.2)], 12)
    # The middle: a beam that joins the blades, a lamp and the chain that drags over the lane.
    p.slab("Primary", on(FRONT, -1.2), box(-3.0, -2.8, 3.0, 5.6, 0.8), 1.9, 0.3, both=True)
    p.caged_glow((0, 1.5, 1.6), (0, 1.5, 4.6), 0.75, 10, "Accent")
    for z in (1.3, 4.5):
        p.slab("Accent", on(FRONT, 0.5, 0, 0, z), box(-1.2, -0.1, 1.2, 0.4, 0.1), 1.7, 0.12, both=True)
    for k in range(6):
        z = -2.0 - k * 0.95
        links = box(-0.55, -0.75, 0.55, 0.75, 0.3) if k % 2 == 0 else box(-0.2, -0.75, 0.2, 0.75, 0.1)
        p.slab("Accent", on(FRONT, 0.55 if k % 2 == 0 else 0.3, 0, 0, z), links, 0.4 if k % 2 == 0 else 0.95, 0.1, both=True)
    return p
