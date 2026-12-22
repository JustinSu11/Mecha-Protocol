"""Floating Temple: white plates hang in the air around a bright core, and a ring of small golden columns circles the shin."""

import math

from mathutils import Vector

from kit import quadleg
from kit.shell import FLAT, shell

GRADE = "God"
COLORS = ("#e9e6dd", "#cfc9bb", "#d9a441", "#1c2026", "#f4d98a")
GLOW = "#6fe3ff"


def column(p, x, y, low, high):
    """A fluted column with a stepped foot and head."""
    rings = []
    for z, r in ((low, 0.62), (low + 0.35, 0.62), (low + 0.4, 0.46), (high - 0.4, 0.38), (high - 0.35, 0.62), (high, 0.66)):
        flutes = 16
        rings.append([(x + math.cos(math.tau * k / flutes) * r * (1 if k % 2 else 0.84), y + math.sin(math.tau * k / flutes) * r * (1 if k % 2 else 0.84), z) for k in range(flutes)])
    p.loft("Accent", FLAT, rings)


def build():
    p = quadleg.new("GodQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 11)
    with p.piece("Shin"):
        quadleg.shin(p, 11, [(a * 0.94, b * 0.86) for a, b in quadleg.WIDTHS], [q + Vector((-0.6, 0, -0.6)) for q in quadleg.SHIN])
        for s in (1, -1):
            shell(p, "Accent", [(-6.2, s * 2.8, 20.6), (1.6, s * 4.9, 14.4), (6.2, s * 4.6, 5.0)], [(0.3, 1.4), (0.5, 2.2), (0.22, 0.6)], quadleg.OUT)
        # The lantern: two round steps with nine columns between them, and the light inside.
        for low, high, r in ((-11.0, -10.2, 4.3), (-10.2, -9.7, 3.95), (-5.2, -4.7, 3.95), (-4.7, -3.9, 4.3)):
            p.turned("Accent" if r > 4 else "Secondary", (7, 0, low), (7, 0, high), [(0, r - 0.15), (0.2, r), (0.8, r), (1, r - 0.15)], 36)
        p.turned("Glow", (7, 0, -9.8), (7, 0, -5.1), [(0, 2.9), (1, 2.9)], 24)
        for i in range(9):
            a = math.tau * (i + 0.5) / 9
            column(p, 7 + math.cos(a) * 3.6, math.sin(a) * 3.6, -9.8, -5.1)
    with p.piece("Foot"):
        quadleg.foot(p, 11)
        # The jet of a Floater under the sole.
        p.turned("Hardware", (7, 0, -18.2), (7, 0, -20.6), [(0, 1.9), (0.5, 1.7), (1, 2.3), (1, 1.9), (0.5, 1.3)], 20)
        p.turned("Glow", (7, 0, -19.0), (7, 0, -20.2), [(0, 1.3), (1, 1.75)], 16)
    return p
