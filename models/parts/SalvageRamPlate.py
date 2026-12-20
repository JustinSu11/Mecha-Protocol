"""Bull Bar: the Salvage ram plate. Thick bent tubes from a truck on four big shock absorbers, with a winch and a crooked number plate."""

from mathutils import Matrix, Vector

from kit.block import FRONT, on, shock
from kit.kit import Part, box
from kit.ram import carrier

GRADE = "Salvage"


def build():
    p = Part("SalvageRamPlate", (24, 8, 16), seed=802)
    carrier(p)
    # The shock absorbers that give the style away.
    for s in (1, -1):
        for z in (4.9, -4.0):
            shock(p, (s * 3.0, -1.9, z * 0.95), (s * 9.6, 1.5, z), 1.15, 7)
    # Two big hoops, one in the other, bent back at the sides.
    for z, reach in ((6.9, 10.6), (1.6, 10.8), (-3.4, 10.8)):
        tube = [(-reach, -0.4, z - 0.4), (-reach + 0.6, 1.8, z), (-6.5, 2.9, z), (0, 3.1, z), (6.5, 2.9, z), (reach - 0.6, 1.8, z), (reach, -0.4, z - 0.4)]
        p.horn("Accent", tube, [0.8], 16)
        for s in (1, -1):
            p.turned("Primary", (s * reach, -1.1, z - 0.5), (s * reach, -0.2, z - 0.4), [(0, 0.6), (0.1, 1.05), (0.6, 1.05), (0.75, 0.9), (1, 0.8)], 16)
        for x in (-6.4, 6.4):
            p.turned("Primary", (x - 0.7, 2.9, z), (x + 0.7, 2.9, z), [(0, 0.85), (0.1, 1.05), (0.9, 1.05), (1, 0.85)], 16)
    for s in (1, -1):
        p.horn("Accent", [(s * 6.4, 2.9, 6.9), (s * 6.4, 3.0, 1.6), (s * 6.4, 2.9, -3.4), (s * 6.3, 2.4, -6.6)], [0.75], 16)
        p.horn("Accent", [(s * 9.9, 1.6, 6.8), (s * 11.0, 1.2, 4.0), (s * 10.9, 1.3, 1.6), (s * 11.0, 1.2, -1.2), (s * 10.6, 1.5, -3.4)], [0.65], 14)
    # The nose hoop in the middle, with a grille in it.
    p.horn("Accent", [(-3.6, 2.9, -3.4), (-3.5, 3.1, 3.0), (-2.4, 3.1, 5.6), (0, 3.1, 6.3), (2.4, 3.1, 5.6), (3.5, 3.1, 3.0), (3.6, 2.9, -3.4)], [0.7], 14)
    for x in (-2.1, -0.7, 0.7, 2.1):
        p.slab("Primary", on(FRONT, 2.5, 0, x), box(-0.3, 1.4, 0.3, 6.4 - abs(x) * 0.5, 0.12), 0.6, 0.12, both=True)
    # The skid plate, with lightening holes pressed into it.
    skid = [(-10.4, -5.6), (-7.2, -7.9), (7.2, -7.9), (10.4, -5.6), (10.4, -3.7), (-10.4, -3.7)]
    p.slab("Primary", on(FRONT, 1.4), p.chipped(skid, 2), 0.9, 0.25, both=True)
    for x in (-8.3, -4.5, 4.5, 8.3):
        hole = Vector((x, 2.25, -5.6))
        p.turned("Accent", hole, hole + Vector((0, 0.5, 0)), [(0, 1.0), (0.6, 1.0), (1, 0.85), (1, 0.6), (0.2, 0.5)], 18)
    # The winch: a drum of cable between two cheeks, and the hook.
    for x in (-3.0, 2.4):
        p.slab("Primary", on(FRONT, 1.2, 0, -x - 0.3, -1.0), box(-0.35, -1.5, 0.35, 1.5, 0.15), 2.6, 0.2, both=True)
    cable = [(0, 1.0)]
    for i in range(9):
        cable += [((i + 0.1) / 9, 0.95), ((i + 0.5) / 9, 1.15), ((i + 0.9) / 9, 0.95)]
    p.turned("Detail", (-2.7, 2.6, -1.0), (2.5, 2.6, -1.0), cable, 16)
    p.hose([(0.9, 3.5, -1.2), (1.0, 3.6, -3.0), (1.1, 3.1, -4.8)], 0.2, "Accent")
    p.horn("Accent", [(1.1, 3.0, -4.6), (1.1, 3.3, -5.6), (0.6, 3.3, -6.5), (-0.4, 3.2, -6.4), (-0.6, 3.1, -5.6)], [0.4, 0.45, 0.45, 0.35, 0.15], 10)
    # The number plate hangs on one screw.
    at = on(FRONT, 2.25, 0, -2.6, -5.9) @ Matrix.Rotation(-0.3, 4, "Z")
    p.slab("Primary", at, box(-1.9, -0.95, 1.9, 0.95, 0.2), 0.4, 0.08, both=True)
    p.band("Accent", at, box(-1.9, -0.95, 1.9, 0.95, 0.2), 0.12, 0.3, 0.4, 0.1)
    p.bolt(at, -1.35, 0.5, 0.4, 0.22)
    return p
