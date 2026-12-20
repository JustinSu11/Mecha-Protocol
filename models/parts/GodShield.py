"""Sanctuary: the God shield. A rose window that stands free: panes of pale light in marble tracery, between two pinnacles."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.dish import aim, base, spot
from kit.kit import Part, box

GRADE = "God"
GLOW = "#86c5ff"


def build():
    p = Part("GodShield", (14, 14, 14), seed=911)
    base(p)
    p.shared.add("Glow")
    at = aim((0, 0, 1.95))
    circle = lambda r: [tuple(spot(r, 2 * math.pi * i / 48).xy) for i in range(48)]
    # The frame: marble with a golden edge on both sides.
    p.band("Primary", at @ Matrix.Translation((0, 0, -1.1)), circle(4.75), 0, 0.8, 0, 2.2)
    for z in (-1.35, 0.95):
        p.band("Accent", at, circle(4.6), 0, 0.35, z, 0.4)
    petal = [(1.35, -0.22), (2.6, -0.5), (3.35, -0.52), (3.8, -0.26), (3.95, 0), (3.8, 0.26), (3.35, 0.52), (2.6, 0.5), (1.35, 0.22)]
    for i in range(12):
        turn = at @ Matrix.Rotation(math.pi * i / 6, 4, "Z")
        # A pane in its stone frame.
        p.slab("Glow", turn @ Matrix.Translation((0, 0, -0.2)), petal, 0.4, 0.05, both=True)
        p.band("Primary", turn @ Matrix.Translation((0, 0, -0.55)), petal, -0.22, 0.08, 0, 1.1)
        # A golden spoke and a bead between two panes.
        gap = turn @ Matrix.Rotation(math.pi / 12, 4, "Z")
        p.turned("Accent", gap @ Vector((3.6, 0, -0.6)), gap @ Vector((3.6, 0, 0.6)), [(0, 0.2), (0.15, 0.36), (0.85, 0.36), (1, 0.2)], 14)
        p.slab("Accent", gap @ Matrix.Translation((0, 0, -0.35)), [(1.3, -0.11), (3.5, -0.16), (3.5, 0.16), (1.3, 0.11)], 0.7, 0.08, both=True)
    # The middle of the rose.
    p.turned("Primary", at @ Vector((0, 0, -0.8)), at @ Vector((0, 0, 0.8)), [(0, 1.2), (0.15, 1.5), (0.85, 1.5), (1, 1.25), (1, 0.85), (0.75, 0.8)], 32)
    p.turned("Glow", at @ Vector((0, 0, -0.95)), at @ Vector((0, 0, 0.95)), [(0, 0.25), (0.12, 0.7), (0.88, 0.7), (1, 0.25)], 24)
    for i in range(8):
        a = math.pi * (i + 0.5) / 4
        for s in (1, -1):
            p.turned("Accent", at @ spot(1.05, a, s * 0.7), at @ spot(1.05, a, s * 0.95), [(0, 0.17), (0.5, 0.15), (1, 0.05)], 12)
    # Pinnacles on both sides, with flying buttresses to the front and the back.
    for s in (1, -1):
        tower = [(0, 0.95), (0.06, 1.0), (0.1, 0.8), (0.6, 0.7), (0.63, 0.95), (0.68, 0.95), (0.7, 0.7), (1, 0.08)]
        p.turned("Primary", (s * 5.2, 0, -2.9), (s * 5.2, 0, 6.6), tower, 8)
        p.turned("Accent", (s * 5.2, 0, 2.95), (s * 5.2, 0, 3.6), [(0, 0.8), (0.25, 1.1), (0.75, 1.1), (1, 0.8)], 8)
        for y in (1, -1):
            p.horn("Primary", [(s * 4.9, y * 3.6, -2.6), (s * 5.0, y * 2.8, -0.2), (s * 5.1, y * 0.6, 1.4)], [0.7, 0.5, 0.45], 8)
            p.slab("Accent", on(TOP, -3.0, 0, s * 4.9, y * 3.6), box(-0.95, -0.95, 0.95, 0.95, 0.3), 0.55, 0.15, both=True)
    # A foot of three steps.
    for z, x, y in ((-3.1, 6.4, 4.7), (-2.75, 4.8, 3.5), (-2.4, 3.8, 2.4)):
        p.slab("Primary", on(TOP, z), box(-x, -y, x, y, 0.8), 0.55, 0.15, both=True)
    return p
