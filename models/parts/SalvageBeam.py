"""Mended Axle: the Salvage beam. An open truss of bent rods around an old axle, with a splint, chain and patches over the break."""

import math

from mathutils import Vector

from kit.block import BACK, FRONT, TOP, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "Salvage"


def build():
    p = Part("SalvageBeam", (40, 12, 8), seed=743)
    spine(p)
    # Four long rods in the corners, held by a frame at five places.
    for y in (-4.9, 4.9):
        for z in (-2.9, 2.9):
            p.turned("Primary", (-19.2, y, z), (19.2, y, z), [(0, 0.4), (0.01, 0.6), (0.99, 0.6), (1, 0.4)], 10)
    for x in (-18.4, -9.2, 0, 9.2, 18.4):
        for y in (-4.9, 4.9):
            p.turned("Primary", (x, y, -3.3), (x, y, 3.3), [(0, 0.7), (0.15, 0.85), (0.25, 0.5), (0.75, 0.5), (0.85, 0.85), (1, 0.7)], 10)
        for z in (-2.9, 2.9):
            p.turned("Primary", (x, -4.9, z), (x, 4.9, z), [(0, 0.45), (1, 0.45)], 10)
        # Struts from the frame to the axle.
        for k in range(4):
            a = math.pi * (k + 0.5) / 2
            y, z = math.copysign(4.6, math.cos(a)), math.copysign(2.7, math.sin(a))
            p.turned("Accent", (x, y, z), (x, y * 0.2, z * 0.2), [(0, 0.35), (1, 0.45)], 8)
    # The zigzag of the truss, with one strut that was replaced.
    for y in (-4.9, 4.9):
        for i in range(8):
            x = -18.4 + i * 4.6
            s = 1 if i % 2 else -1
            new = i == 5
            r = 0.55 if new else 0.38
            p.turned("Accent" if new else "Primary", (x, y, -2.9 * s), (x + 4.6, y, 2.9 * s), [(0, r), (1, r)], 8)
    # The splint over the break: two sheets, and three turns of chain.
    for face in (FRONT, BACK):
        p.slab("Primary", on(face, 5.05, 0, -4.6), p.chipped(box(-3.6, -3.3, 3.6, 3.3, 0.7), 3), 0.55, 0.15)
        p.patch("Accent", on(face, 5.55, 0, -4.6), -1.4, 0.8, 2.6, 2.2, 0.2, True)
        p.patch("Accent", on(face, 5.55, 0, -4.6), 1.6, -1.0, 2.2, 2.4, -0.15, False)
    for x in (4.0, 5.1, 6.2):
        for i in range(14):
            a, b = (2 * math.pi * (i + d) / 14 for d in (0.0, 0.9))
            q = [Vector((x + 0.25 * (i % 2), math.cos(t) * 1.95, math.sin(t) * 1.95)) for t in (a, (a + b) / 2, b)]
            p.horn("Accent", q, [0.3, 0.42, 0.3], 6)
    # A plate on the roof where somebody sat to weld it.
    p.slab("Primary", on(TOP, 3.0, 0, 13.6), p.chipped(box(-3.8, -5.0, 3.8, 5.0, 0.8), 3), 0.5, 0.15)
    return p
