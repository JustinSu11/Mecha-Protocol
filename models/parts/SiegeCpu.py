"""Mastermind: the Siege CPU. A boiler in a fortress, with a chess rook on every corner, battlements and pipes to the towers."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, TOP, WALLS, core, corner, on, skeleton
from kit.kit import Part, box

GRADE = "Siege"


def build():
    p = Part("SiegeCpu", (20, 20, 20), seed=619)
    skeleton(p)
    # A rook on every corner, from the floor to the roof.
    for x in (1, -1):
        for y in (1, -1):
            at = (x * 8.1, y * 8.1)
            rook = [(0, 1.7), (0.04, 1.85), (0.12, 1.85), (0.14, 1.7), (0.17, 1.7), (0.19, 1.85), (0.22, 1.85), (0.26, 1.72), (0.72, 1.6)]
            rook += [(0.76, 1.85), (0.8, 1.85), (0.81, 1.62), (0.84, 1.62), (0.87, 1.85), (0.93, 1.85), (0.93, 1.3), (0.9, 1.2)]
            p.turned("Primary", (*at, -9.8), (*at, 9.8), rook, 24)
            for k in range(5):
                a = 2 * math.pi * k / 5 + 0.3
                tooth = Matrix.Translation((*at, 8.3)) @ Matrix.Rotation(a, 4, "Z")
                p.slab("Primary", tooth, [(1.2, -0.5), (1.72, -0.6), (1.72, 0.6), (1.2, 0.5)], 1.5, 0.12, both=True)
            for z in (-2.6, 1.6):
                p.turned("Accent", (*at, z), (*at, z + 0.8), [(0, 1.5), (0.15, 1.84), (0.85, 1.84), (1, 1.5)], 20)
    # The core: a boiler with riveted belts, and pipes to the towers.
    core(p, "Primary", 5.9, slots=(-2.0, 2.0), sides=32)
    for z in (-3.9, 0, 3.9):
        r = math.sqrt(5.9**2 - z * z)
        p.turned("Accent", (0, 0, z - 0.55), (0, 0, z + 0.55), [(0, r - 0.3), (0.15, r + 0.35), (0.85, r + 0.35), (1, r - 0.3)], 32)
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                p.horn("Accent", [(x * 2.6, y * 2.6, z * 2.0), (x * 5.0, y * 5.0, z * 3.2), (x * 7.6, y * 7.6, z * 4.4)], [0.8, 0.7], 12)
    for n, face in enumerate(WALLS):
        # A low wall of steel between the towers, with a furnace slit at the front and the back.
        wall = box(-6.4, -9.0, 6.4, -5.6, 0.5)
        p.armor("Primary", on(face, 7.9), wall, 1.2, chips=1)
        if n % 2 == 0:
            for s in (1, -1):
                p.caged_glow(face @ Vector((s * 1.2, -7.3, 9.3)), face @ Vector((s * 4.6, -7.3, 9.3)), 0.5, 8, "Accent")
                for x in (1.0, 4.5):
                    p.slab("Accent", on(face, 9.0, 0, s * x - (0.3 if s < 0 else 0), -7.3), box(0, -0.75, 0.3, 0.75, 0.08), 0.85, 0.08, both=True)
    for turn in range(4):
        # Battlements along the roof, and fins under them.
        edge = on(TOP, 7.9, turn)
        for x in (-3.9, 0, 3.9):
            p.slab("Primary", edge @ Matrix.Translation((x, 8.5, 0)), box(-1.1, -0.9, 1.1, 0.9, 0.3), 1.75, 0.25, both=True)
        p.slab("Primary", edge, box(-6.4, 7.4, 6.4, 9.3, 0.3), 0.9, 0.2, both=True)
        p.slab("Primary", on(BOTTOM, 8.3, turn), corner(3.6, 8.8, 2.0), 1.2, 0.25, both=True)
    return p
