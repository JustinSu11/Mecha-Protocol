"""Mastermind: the Siege CPU. A fortress with a chess rook on every corner, and cooling fins and steam pipes between the towers."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, TOP, WALLS, on, quarter, skeleton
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
    for n, face in enumerate(WALLS):
        # Steel below with a furnace slit, fins above.
        for s in (1, -1):
            wall = box(-2.2, -3.5, 2.2, 3.5, 0.7)
            p.armor("Primary", on(face, 7.8, 0, s * 3.9, -5.4), wall, 1.2, chips=1)
            fins = on(face, 7.1, 0, s * 3.9, 5.2)
            p.slab("Primary", fins, box(-2.1, -3.5, 2.1, 3.5, 0.5), 0.7, 0.2, both=True)
            p.fins("Accent", fins @ Matrix.Translation((0, 0, 0.65)), 3.8, 1.9, 6.4, 7, 0.34)
            # A steam pipe between the fins and the armor.
            pipe = [face @ _v(s * 3.0, -0.2, 7.2), face @ _v(s * 4.4, -0.9, 8.6), face @ _v(s * 6.0, -0.9, 8.8), face @ _v(s * 7.4, -0.6, 7.8)]
            p.horn("Accent", pipe, [0.62], 14)
        if n % 2 == 0:
            for s in (1, -1):
                a, b = face @ _v(s * 3.9, -7.0, 9.2), face @ _v(s * 3.9, -3.8, 9.2)
                p.caged_glow(a, b, 0.6, 8, "Accent")
                for z in (-7.3, -3.9):
                    p.slab("Accent", on(face, 8.9, 0, s * 3.9, z), box(-0.8, -0.1, 0.8, 0.5, 0.1), 0.95, 0.1, both=True)
    for turn in range(4):
        # Battlements along the roof.
        edge = on(TOP, 7.9, turn)
        for x in (-3.9, 0, 3.9):
            p.slab("Primary", edge @ Matrix.Translation((x, 8.5, 0)), box(-1.1, -0.9, 1.1, 0.9, 0.3), 1.75, 0.25, both=True)
        p.slab("Primary", edge, box(-5.9, 7.6, 5.9, 9.3, 0.3), 0.9, 0.2, both=True)
        p.armor("Primary", edge, quarter(0.8, 7.0, 1.6, 4.6), 0.9, rivets=False, layer=None)
        p.armor("Primary", on(BOTTOM, 8.3, turn), quarter(0.8, 7.4, 2.4), 1.1)
    # Thick pipes from the core to the towers show between the stones.
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                p.horn("Accent", [(x * 2.0, y * 2.0, z * 1.6), (x * 4.2, y * 4.2, z * 2.6), (x * 7.6, y * 7.6, z * 3.2)], [0.8, 0.7], 12)
    return p


def _v(x, y, z):
    return Vector((x, y, z))
