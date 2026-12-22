"""Vulture's Bane: the Warlord flak gun. A longship carries it: lapped planks, a row of shields, and a curled prow between the barrels."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on
from kit.flak import at, base, cartridge, guns
from kit.kit import Part
from kit.weapon import SIDES, collar

GRADE = "Warlord"
STYLE = "Airburst"
GLOW = "#7dff6a"
#         tarred oak, blood red, hammered gold, black iron, pale oak
COLORS = ("#4a3527", "#8d2226", "#c39a3e", "#19181a", "#b08a5a")


def shield(p, x, y, z, s, color):
    """A round shield with an iron boss."""
    a, b = (x, y, z), (x + s * 0.5, y, z)
    p.turned("Hardware", a, b, [(0, 1.75), (0.6, 1.75), (1, 1.6)], 28)
    p.turned(color, (x + s * 0.3, y, z), (x + s * 0.62, y, z), [(0, 1.5), (0.8, 1.5), (1, 1.4)], 28)
    other = "Accent" if color == "Secondary" else "Secondary"
    for k in range(4):
        t = math.tau * (k + 0.5) / 4
        d = Vector((0, math.cos(t), math.sin(t)))
        c = Vector((x + s * 0.66, y, z))
        p.bent(other, [c + d * 0.45, c + d * 1.42], [0.2, 0.62], 0.1, d.cross(Vector((s, 0, 0))), 0.02)
    p.turned("Hardware", (x + s * 0.5, y, z), (x + s * 1.15, y, z), [(0, 0.6), (0.4, 0.55), (0.8, 0.35), (1, 0.12)], 14)


def build():
    p = Part("WarlordFlak", (12, 30, 14), seed=613)
    base(p, scratch="Detail", back=-9.0)
    with p.group("Hull of lapped planks"):
        ys = [-13.4, -12.2, -10.2, -8.0, -6.0]
        wide = [0.5, 0.75, 0.93, 1.0, 1.0]
        lift = [1.5, 0.7, 0.2, 0.0, 0.0]
        for _, s in SIDES:
            for k, (x0, z0, x1, z1) in enumerate(((0.2, -5.6, 2.2, -4.9), (1.9, -5.0, 3.5, -3.4), (3.2, -3.6, 4.2, -1.6), (3.9, -1.8, 4.5, 0.4), (4.2, 0.2, 4.6, 2.4))):
                rings = []
                for y, w, q in zip(ys, wide, lift):
                    a, b = Vector((s * x0 * w, y, z0 + q * (1 - k * 0.1))), Vector((s * (x1 + 0.12) * w, y, z1 + q * (1 - k * 0.1)))
                    n = Vector((s * 0.35, 0, -0.12))
                    rings.append([tuple(v) for v in (a, b, b + n, a + n)])
                p.loft("Primary", FLAT, rings)
            p.bent("Accent", [(s * 4.75 * w, y, 2.6 + q * 0.6) for y, w, q in zip(ys, wide, lift)], [0.5] * 5, 0.4, (s, 0, 0), 0.1)
        frame = [(0.6, -5.3), (2.1, -4.8), (3.4, -3.4), (4.1, -1.6), (4.5, 0.4), (4.55, 2.3)]
        section = frame + [(-x, z) for x, z in reversed(frame)]
        p.loft("Hardware", FLAT, [[(x, y, z) for x, z in section] for y in (-6.6, -5.9)])
        p.bent("Primary", [(0, y, -5.6 + q) for y, q in zip(ys, lift)], [0.9] * 5, 0.8, (1, 0, 0), 0.15)
    with p.group("Curled stern"):
        path = [(0, -12.6, -4.6), (0, -13.8, -2.4), (0, -14.1, 0.4), (0, -13.8, 3.0), (0, -12.8, 5.2), (0, -11.2, 6.3), (0, -10.0, 5.6), (0, -10.4, 4.4), (0, -11.4, 4.6)]
        p.bent("Primary", path, [1.4, 1.4, 1.3, 1.1, 1.0, 0.95, 0.85, 0.7, 0.4], 1.1, (1, 0, 0), 0.18)
        for y, z in ((-14.1, 0.0), (-13.9, 2.4), (-13.0, 4.8)):
            p.turned("Accent", (0, y - 0.05, z), (0, y + 0.4, z + 0.55), [(0, 0.95), (0.5, 1.0), (1, 0.95)], 8)
        p.turned("Glow", (-0.62, -10.9, 4.95), (0.62, -10.9, 4.95), [(0, 0.3), (0.5, 0.36), (1, 0.3)], 12)
    with p.group("Row of shields"):
        for _, s in SIDES:
            for i, (y, x) in enumerate(((-6.7, 4.6), (-9.5, 4.45), (-12.2, 3.6))):
                shield(p, s * x, y, 2.0 + (0.3 if i == 2 else 0), s, "Secondary" if i % 2 == 0 else "Accent")
    with p.group("Deck with fat rounds"):
        p.loft("Hardware", FLAT, [[(-4.3 * w, y, 1.2), (4.3 * w, y, 1.2), (4.3 * w, y, 1.8), (-4.3 * w, y, 1.8)] for y, w in zip(ys, wide)])
        for x in (-2.1, 0, 2.1):
            cartridge(p, "Accent", x, 2.9, -11.6, -5.4, 0.95)
    with p.group("Two fat barrels"):
        places = guns(p, STYLE, ("Hardware", [(4.8, 1.85), (5.2, 2.0), (6.4, 2.0), (6.6, 1.65), (12.2, 1.65), (12.4, 2.15), (14.6, 2.15), (15, 1.9)]), 11.0, 28)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (6.9, 9.0, 11.1):
                    collar(p, "Accent", y, y + 0.7, 1.63, 1.63, 0.22, sides=28)
                collar(p, "Secondary", 13.0, 14.2, 2.13, 2.13, 0.16, sides=28, chamfer=0.06)
                scars_on(p, round_face([(5.2, 2.02), (6.4, 2.02)]), (0, math.tau), (5.5, 6.2), 5, "Detail")
    with p.group("Serpent prow"):
        neck = [(0, 5.0, -4.2), (0, 8.0, -4.6), (0, 10.2, -3.4), (0, 11.0, -1.0), (0, 10.6, 1.8), (0, 10.4, 3.8), (0, 11.2, 5.4)]
        p.bent("Primary", neck, [1.6, 1.5, 1.35, 1.2, 1.1, 1.15, 1.2], 1.0, (1, 0, 0), 0.2)
        p.loft("Primary", FLAT, [[(-w, y, z0), (w, y, z0), (w * 1.05, y, (z0 + z1) / 2), (w * 0.6, y, z1), (-w * 0.6, y, z1), (-w * 1.05, y, (z0 + z1) / 2)] for y, w, z0, z1 in ((9.9, 0.75, 4.6, 6.3), (11.0, 0.95, 4.5, 6.8), (12.4, 0.8, 5.2, 6.6), (14.0, 0.55, 5.4, 6.2))])
        p.loft("Primary", FLAT, [[(-w, y, z0), (w, y, z0), (w, y, z1), (-w, y, z1)] for y, w, z0, z1 in ((10.4, 0.7, 4.0, 4.7), (12.0, 0.6, 3.9, 4.5), (13.4, 0.35, 4.1, 4.4))])
        for s in (-1, 1):
            p.turned("Glow", (s * 0.7, 11.4, 6.05), (s * 1.12, 11.4, 6.05), [(0, 0.34), (1, 0.24)], 10)
            p.horn("Accent", [(s * 0.6, 10.4, 6.3), (s * 1.0, 9.4, 6.7), (s * 1.1, 8.4, 6.5)], [0.3, 0.24, 0.06], 8)
            for k in range(3):
                p.horn("Detail", [(s * 0.5, 12.2 + 0.55 * k, 5.4), (s * 0.5, 12.3 + 0.55 * k, 4.75)], [0.14, 0.03], 6)
        for y, z in ((10.9, -0.4), (10.7, 1.4), (10.4, 3.2)):
            p.turned("Accent", (0, y, z - 0.25), (0, y, z + 0.25), [(0, 0.86), (0.5, 0.95), (1, 0.86)], 8)
    return p
