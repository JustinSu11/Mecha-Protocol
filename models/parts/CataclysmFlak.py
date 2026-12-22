"""Meteor Shower: the Cataclysm flak gun. Lava cooled into six-sided columns around four barrels, and it is still hot between them."""

import math

from kit.blend import FLAT, scars_on, round_face
from kit.flak import at, base, belts, guns
from kit.kit import Part
from kit.weapon import collar

GRADE = "Cataclysm"
STYLE = "Pom-pom"
GLOW = "#ff5a1c"
#         basalt, dark basalt, sulfur ocher, black, ash
COLORS = ("#5b5f63", "#33363a", "#b08a3a", "#141314", "#a8a49b")
R = 0.92


def column(p, channel, x, z, y0, y1, lean=0.0):
    """One six-sided column with a worn end. `lean` tips the face of the end."""
    rings = []
    for y, r, t in ((y0, R * 0.86, 0), (y0 + 0.2, R * 1.01, 0), (y1 - 0.25, R * 1.01, lean), (y1, R * 0.8, lean)):
        rings.append([(x + math.cos(a) * r, y + t * math.sin(a), z + math.sin(a) * r) for a in (math.tau * k / 6 for k in range(6))])
    p.loft(channel, FLAT, rings)


def field(inside):
    """The middles of a honeycomb of columns, as far as `inside` allows."""
    found = []
    for i in range(-5, 6):
        for j in range(-5, 6):
            x, z = i * R * 1.5, (j + 0.5 * (i % 2)) * R * math.sqrt(3)
            if inside(x, z):
                found.append((x, z))
    return found


def build():
    p = Part("CataclysmFlak", (12, 30, 14), seed=617)
    base(p, back=-13.0)
    with p.group("Glowing cracks"):
        p.turned("Glow", (0, 5.0, 0), (0, 7.6, 0), [(0, 4.3), (0.7, 4.2), (1, 3.2)], 24)
        p.turned("Glow", (0, -13.2, 0), (0, -6.4, 0), [(0, 3.6), (0.2, 4.2), (1, 4.3)], 24)
    with p.group("Four rough barrels"):
        places = guns(p, STYLE, ("Hardware", [(6.0, 1.25), (12.6, 1.12), (12.8, 1.4), (14.6, 1.4), (15, 1.2)]), 10.5, 20)
        for x, z in places:
            with p.placed(at(x, z)):
                collar(p, "Accent", 13.2, 13.9, 1.38, 1.38, 0.15, sides=20, chamfer=0.05)
                collar(p, "Glow", 12.2, 12.5, 1.1, 1.1, 0.14, sides=20, chamfer=0.04)
                scars_on(p, round_face([(6, 1.25), (12.6, 1.14)]), (0, math.tau), (10.4, 12.0), 3, "Detail")
    with p.group("Columns around the barrels"):
        free = lambda x, z: math.hypot(x, z) < 5.4 and all(math.hypot(x - a, z - b) > 1.5 for a, b in places)
        for x, z in field(free):
            far = 10.6 - 0.62 * math.hypot(x, z) + p.random.uniform(-1.2, 1.2)
            column(p, "Primary" if p.random.random() < 0.65 else "Secondary", x, z, 4.6, far, p.random.uniform(-0.4, 0.4))
    with p.group("Columns at the back"):
        for x, z in field(lambda x, z: 2.6 < math.hypot(x / 1.02, z) < 5.75 and abs(x) < 5.1):
            back = -14.6 + 0.35 * math.hypot(x, z) + p.random.uniform(0, 1.6)
            column(p, "Primary" if p.random.random() < 0.65 else "Secondary", x, z, max(back, -14.8), -5.9 + p.random.uniform(-0.5, 0.5) + (0.8 if abs(x) < 3 else -0.4))
        for x, z in field(lambda x, z: math.hypot(x, z) <= 2.6):
            column(p, "Secondary", x, z, -14.9 + p.random.uniform(0, 0.9), -12.0)
    with p.group("Stubs on the back"):
        for x, z in field(lambda x, z: abs(x) < 3.0 and abs(z) < 0.9):
            for s in (0,):
                rings = [[(x + math.cos(a) * r, z * 1.8 - 1.0 + math.sin(a) * r, h) for a in (math.tau * k / 6 for k in range(6))] for h, r in ((4.4, R), (5.4 + 0.5 * math.cos(x * 3 + z), R * 0.97), (5.6 + 0.5 * math.cos(x * 3 + z), R * 0.8))]
                p.loft("Primary", FLAT, rings)
    with p.group("Rocks that rolled off"):
        for x, y, z, r in ((4.1, 6.4, -3.9, 0.9), (-4.0, 6.0, -4.0, 1.0), (0.4, 7.0, -5.0, 0.8)):
            p.boulder("Secondary", (x, y, z), (r, r, r * 0.85))
    with p.group("Two belts of rounds"):
        belts(p, "Accent", -11.6, 5.3, 6)
    return p
