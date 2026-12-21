"""Aqua Vitae: the God repair beam. A copper pot still: an onion pot over a brick firebox, a swan neck into the worm tub where the spirit glows, and a glowing spirit safe below."""

import math
from mathutils import Matrix, Vector
from kit.kit import Part, box
from kit.mender import TANK, ball, base
from kit.small import PLATE
from kit.weapon import top, bottom, right, left, flank, cross

GRADE = "God"
GLOW = "#86e6a8"
SIZE = (8, 20, 8)

OY, OR = -6.3, 2.35


def build():
    p = Part("GodRepairBeam", SIZE, seed=6601)
    disc = [(math.cos(math.tau * (i + 0.5) / 12) * 3.95, math.sin(math.tau * (i + 0.5) / 12) * 3.95) for i in range(12)]
    base(p, "Pulse", PLATE, disc, (2, 2))
    # Brick firebox: 10 bricks round the pot, none past the sides of the frame.
    for i in range(12):
        if i % 6 == 0:
            continue
        a = math.tau * i / 12
        r = OR - 0.1
        p.slab("Detail", top(-2.35, OY + math.sin(a) * r, math.cos(a) * r), box(-0.5, -0.24, 0.5, 0.24, 0.05), 0.3 if i == 4 else 0.55, 0.05)
    # Onion pot with riveted seam.
    p.turned("Primary", (0, OY, -0.6), (0, OY, 3.6), [(0, 1.6), (0.12, 2.05), (0.35, OR), (0.58, 2.1), (0.75, 1.3), (0.88, 0.62), (1, 0.5)], 30)
    p.turned("Accent", (0, OY, 0.45), (0, OY, 0.75), [(0, OR + 0.02), (0.5, OR + 0.1), (1, OR + 0.0)], 30)
    for i in range(16):
        a = math.tau * i / 16
        p.rivet(top(0.6, OY + math.sin(a) * (OR + 0.05), math.cos(a) * (OR + 0.05)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), 0, 0, 0, 0.09)
    p.turned("Accent", (0, OY, 3.5), (0, OY, 3.85), [(0, 0.55), (0.5, 0.62), (1, 0.45)], 18)
    p.patch("Primary", right(1.95, OY, -0.6), 0, 0, 1.2, 1.0, 0.25, welded=True)
    # Swan neck over the mount.
    p.hose([(0, OY + 0.3, 3.45), (0, OY + 2.0, 3.45), (0, 1.0, 3.35), (0, 3.4, 2.6), (0, 4.6, 2.05)], 0.3, "Primary")
    # Worm tub: the style's round tank holds the spirit, two thirds full, with a copper lid.
    ball(p, "Glow", TANK[1] - 0.15, 0.0, 0.66)
    ball(p, "Primary", TANK[1], 0.86, 1.0)
    # Spirit safe: glass box, brass corner posts.
    p.slab("Glow", bottom(-3.0, 1.2), box(-0.95, -0.85, 0.95, 0.85, 0.08), 0.8, 0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.turned("Accent", (sx * 1.0, 1.2 + sy * 0.9, -2.85), (sx * 1.0, 1.2 + sy * 0.9, -3.92), [(0, 0.09), (1, 0.09)], 6)
    p.band("Accent", bottom(-3.75, 1.2), box(-1.05, -0.95, 1.05, 0.95, 0.08), 0, 0.14, 0, 0.12)
    p.turned("Accent", (0, 1.2, -2.8), (0, 1.2, -3.02), [(0, 0.3), (1, 0.3)], 10)
    # Worn armor: chipped plates, patches, pressure pistons.
    p.armor("Primary", top(2.8), [(-1.4, -3.6), (1.4, -3.6), (1.4, 2.4), (0.8, 3.2), (-0.8, 3.2), (-1.4, 2.4)], 0.35, layer="Accent", chips=2)
    for s in (1, -1):
        p.piston((s * 1.3, -3.0, -2.6), (s * 1.6, 4.6, -1.6), 0.2, 0.35)
    return p
