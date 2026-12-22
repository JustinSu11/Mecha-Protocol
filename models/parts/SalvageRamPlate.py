"""Bull Bar: the Salvage ram plate. The nose of a tanker truck that drove across a continent, behind thick tubes on four shock absorbers."""

from kit.armor import at, lamp, rod, tube
from kit.blend import scars
from kit.block import FRONT, on, shock
from kit.kit import Part, box
from kit.ram import carrier
from mathutils import Matrix

GRADE = "Salvage"
#         truck blue, rust, bright tube, black rubber, dull steel
COLORS = ("#8ba6b5", "#7a452c", "#c2c5c1", "#1b1d1f", "#878c8c")


def build():
    p = Part("SalvageRamPlate", (24, 8, 16), seed=82)
    carrier(p)
    p.shared = set()
    with p.group("Black core with a bare metal strip"):
        p.slab("Hardware", on(FRONT, -0.9), box(-10.4, -5.6, 10.4, 6.4, 0.8), 1.3, 0.15, both=True)
        p.slab("Accent", on(FRONT, 0.35), box(-10.0, -0.85, 10.0, -0.55), 0.2, 0.05)
    with p.group("Upper shell with the grille"):
        for s in (1, -1):
            p.slab("Primary", on(FRONT, -0.4), box(*sorted((s * 4.6, s * 11.4))[:1], -0.3, max(s * 4.6, s * 11.4), 7.0, 0.9), 1.7, 0.45, both=True)
            scars(p, on(FRONT, 1.3, 0, s * 8.0, 5.2), 2.0, 0.6, 5, "Detail")
        p.slab("Primary", on(FRONT, -0.4), box(-4.8, 5.2, 4.8, 7.0, 0.5), 1.6, 0.4, both=True)
        for y in (0.5, 1.8, 3.1, 4.4):
            p.slab("Secondary", on(FRONT, 0.2), box(-4.7, y - 0.36, 4.7, y + 0.36, 0.1), 0.85, 0.15)
    with p.group("Bumper with a dent"):
        dent = [(-11.6, -5.6), (-10.4, -7.2), (3.4, -7.2), (4.8, -6.2), (6.4, -7.2), (10.4, -7.2), (11.6, -5.6), (11.6, -1.2), (-11.6, -1.2)]
        p.slab("Primary", on(FRONT, -0.5), dent, 2.2, 0.5, both=True)
        scars(p, on(FRONT, 1.7, 0, 4.6, -4.6), 1.6, 0.9, 6, "Detail")
    with p.group("Two square lamps in the bumper"):
        for s in (1, -1):
            p.slab("Hardware", on(FRONT, 1.6), box(s * 8.4 - 1.9, -5.2, s * 8.4 + 1.9, -2.4, 0.5), 0.2, 0.06)
            p.slab("Accent", on(FRONT, 1.65), box(s * 8.4 - 1.5, -4.85, s * 8.4 + 1.5, -2.75, 0.4), 0.4, 0.2)
    with p.group("Bull bar of thick tubes"):
        hoop = [(-8.4, -6.6, 1.6), (-8.2, -3.0, 2.9), (-7.4, 3.6, 3.1), (-5.0, 5.6, 3.1), (0, 5.9, 3.15), (5.0, 5.6, 3.1), (7.4, 3.6, 3.1), (8.2, -3.0, 2.9), (8.4, -6.6, 1.6)]
        tube(p, "Accent", hoop, [0.78], 14)
        for y in (-1.0, 2.3):
            rod(p, "Accent", (-7.8, y, 3.0), (7.8, y, 3.0), 0.6, 14, 1.3)
        for x in (-3.0, 3.0):
            rod(p, "Accent", (x, -1.0, 3.0), (x, 5.7, 3.0), 0.5, 14, 1.3)
    with p.group("Four shock absorbers"):
        for s in (1, -1):
            for y in (-2.0, 3.4):
                shock(p, (-s * 5.4, 0.6, y - 0.4), (-s * 7.7, 2.7, y), 0.85, 5)
            # A foot of the bar on the bumper.
            rod(p, "Secondary", (s * 8.4, -6.4, 0.6), (s * 8.4, -6.4, 2.2), 0.85, 14, 1.2)
    with p.group("Number plate on one screw"):
        m = on(FRONT, 1.55, 0, 0.6, -4.3) @ Matrix.Rotation(-0.16, 4, "Z")
        p.slab("Accent", m, box(-2.6, -0.95, 2.6, 0.95, 0.25), 0.35, 0.08, both=True)
        for x, w in ((-1.7, 0.4), (-0.8, 0.3), (0.2, 0.4), (1.1, 0.3), (1.8, 0.25)):
            p.slab("Secondary", m, box(x - w, -0.45, x + w, 0.45, 0.1), 0.43, 0.03)
        p.bolt(m, -2.2, 0.6, 0.35, 0.24)
    with p.group("Horn on the roof edge"):
        for x, long in ((-2.2, 1.0), (2.2, 1.0)):
            p.turned("Accent", at(x, 7.2, -0.6), at(x, 7.2, 2.0), [(0, 0.35), (0.55, 0.3), (0.85, 0.42), (1, 0.62), (1, 0.45), (0.8, 0.25)], 16)
    return p
