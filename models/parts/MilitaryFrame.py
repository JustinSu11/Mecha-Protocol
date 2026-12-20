"""Steel Core: the Military frame. A plain machine block with hatches, vents, lifting eyes and cable ducts."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, FACES, FRONT, TOP, on, quarter, skeleton
from kit.kit import Part, box

GRADE = "Military"


def build():
    p = Part("MilitaryFrame", (20, 20, 20), seed=653)
    skeleton(p)
    for n, face in enumerate(FACES):
        for turn in range(4):
            at = on(face, 8.4, turn)
            p.slab("Primary", on(face, 7.4, turn), quarter(0.3, 8.4, 1.2, 4.4), 1.1, 0.25, both=True)
            if (n + turn) % 4 == 0:
                p.armor("Primary", at, quarter(0.9, 8.7, 2.0, 5.1), 0.95, layer="Primary", chips=1)
            elif (n + turn) % 4 == 2:
                p.armor("Primary", at, quarter(0.9, 8.7, 2.0, 5.1), 0.95, chips=1)
                p.vent(at @ Matrix.Translation((5.8, 5.6, 0.95)) @ Matrix.Rotation(-math.pi / 4, 4, "Z"), 3.0, 2.2, 4, "Accent")
            else:
                # Two cables in a duct, under two clamps.
                p.slab("Primary", at, box(4.9, 1.0, 8.6, 8.6, 0.9), 0.5, 0.15)
                for x in (5.9, 7.5):
                    cable = [(0, 0.35), (0.03, 0.55), (0.97, 0.55), (1, 0.35)]
                    p.turned("Detail", at @ Vector((x, 1.3, 0.75)), at @ Vector((x, 8.2, 0.75)), cable, 12)
                for y in (2.6, 6.6):
                    p.slab("Accent", at, box(5.1, y - 0.35, 8.4, y + 0.35, 0.12), 1.45, 0.14)
    for s in (1, -1):
        # Lifting eyes on the roof, and a lamp behind bars at the front and the back.
        eye = on(TOP, 9.0, 0, s * 8.2)
        p.turned("Accent", eye @ Vector((0, 0, 0)), eye @ Vector((0, 0, 0.95)), [(0, 1.2), (0.4, 1.2), (0.5, 0.9), (1, 0.8), (1, 0.4), (0.5, 0.35)], 18)
        face = FRONT if s > 0 else BACK
        p.caged_glow(face @ Vector((-1.5, 6.6, 8.7)), face @ Vector((1.5, 6.6, 8.7)), 0.6, 8, "Accent")
        for x in (-1.8, 1.5):
            p.slab("Accent", on(face, 8.0, 0, x, 6.6), box(0, -0.8, 0.35, 0.8, 0.08), 1.4, 0.08, both=True)
    return p
