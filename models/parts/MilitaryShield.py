"""Radar Dome: the Military shield. A white radar ball on its tower. One panel is off, and the antenna turns in the light inside."""

import math

from mathutils import Vector

from kit.armor import at, crust, rod, sphere, tube
from kit.blend import scars_on
from kit.block import FRONT, on
from kit.dish import base
from kit.kit import Part, box

GRADE = "Military"
GLOW = "#ffc65c"
#         weathered white, olive drab, brass, black steel, chipped paint
COLORS = ("#cfcdbf", "#5d6248", "#a8935c", "#1b1d1c", "#8d8a78")

MIDDLE, R = (0, 2.05, 0), 4.6


def shell(a, b, out=0.0):
    return sphere(MIDDLE, R + out, a, b)


def build():
    p = Part("MilitaryShield", (14, 14, 14), seed=95)
    base(p)
    p.shared = set()
    with p.group("Black core of the ball"):
        p.ball("Hardware", at(*MIDDLE), R - 0.35, 28)
    with p.group("Panels of the ball"):
        # Three rows of eight panels and two caps, with a gap between all of them.
        gap = 0.035
        for low, high in ((-0.95, -0.4), (-0.4, 0.4), (0.4, 0.95)):
            for k in range(8):
                a = math.tau * (k - 0.5) / 8
                if k == 0 and low == -0.4:
                    continue
                g = gap / math.cos((low + high) / 2)
                rows = [(low + gap + (high - low - 2 * gap) * i / 4, a + g, a + math.tau / 8 - g) for i in range(5)]
                crust(p, "Primary", shell, rows, 0.22, 4)
        for s in (1, -1):
            rings = [(0.95 + gap, 0.22), (1.15, 0.22), (1.35, 0.22), (1.5, 0.24)]
            p.loft("Primary", FRONT, [[tuple(shell(math.tau * i / 24, s * b, out)) for i in range(24)] for b, out in [(0.95 + gap, -0.2), *rings]])
        for a, b in ((1.1, 0.1), (-0.8, 0.65), (0.8, -0.65), (-1.6, 0.0), (2.4, 0.2)):
            scars_on(p, lambda u, v: at(*shell(u, v, 0.23)), (a - 0.25, a + 0.25), (b - 0.2, b + 0.2), 4, "Detail")
    with p.group("Open panel with the light inside"):
        rows = [(-0.36 + 0.72 * i / 4, -0.36, 0.36) for i in range(5)]
        crust(p, "Glow", lambda a, b, out: shell(a, b, out - 0.3), rows, 0.05, 4)
        edge = [shell(a, b, 0.1) for a, b in ((-0.38, -0.39), (0.0, -0.39), (0.38, -0.39), (0.38, 0.0), (0.38, 0.39), (0.0, 0.39), (-0.38, 0.39), (-0.38, 0.0))]
        for a, b in zip(edge, edge[1:] + edge[:1]):
            p.turned("Accent", at(*a), at(*b), [(0, 0.2), (1, 0.2)], 8)
    with p.group("Small antenna"):
        rod(p, "Hardware", (0, 1.7, 4.0), (0, 1.7, 4.8), 0.3)
        bar = [(-1.35, 1.7, 5.15), (-0.7, 1.7, 4.8), (0, 1.7, 4.7), (0.7, 1.7, 4.8), (1.35, 1.7, 5.15)]
        p.bent("Accent", [at(*v) for v in bar], [0.75, 1.0, 1.05, 1.0, 0.75], 0.2, (0, 0, 1), 0.05)
        tube(p, "Hardware", [(0, 1.25, 4.65), (0, 1.1, 5.5), (0, 1.7, 5.75)], [0.13], 6)
        p.turned("Accent", at(0, 1.7, 5.9), at(0, 1.7, 5.35), [(0, 0.2), (0.5, 0.3), (1, 0.38)], 10)
    with p.group("Olive collar with the light strip"):
        p.turned("Secondary", (0, 0, -3.0), (0, 0, -1.0), [(0, 3.0), (0.2, 3.3), (0.42, 3.3), (0.43, 2.9), (0.57, 2.9), (0.58, 3.7), (0.9, 3.9), (1, 3.6)], 24)
        p.turned("Glow", (0, 0, -2.2), (0, 0, -1.84), [(0, 2.9), (0.2, 3.08), (0.8, 3.08), (1, 2.9)], 24)
    with p.group("Ladder and hatch"):
        for s in (1, -1):
            path = [Vector((math.sin(2.5) * r + s * 0.55 * math.cos(2.5), y, math.cos(2.5) * r - s * 0.55 * math.sin(2.5))) for r, y in ((4.15, -2.7), (4.6, -0.6), (5.1, 1.6), (4.5, 4.4), (3.1, 6.0))]
            tube(p, "Accent", path, [0.15], 8)
            if s > 0:
                right = path
            else:
                for k in range(9):
                    t = k / 8 * 3.98
                    i, f = int(t), t - int(t)
                    p.turned("Accent", at(*right[i].lerp(right[i + 1], f)), at(*path[i].lerp(path[i + 1], f)), [(0, 0.11), (1, 0.11)], 6)
        for r, y in ((4.6, -0.6), (4.5, 4.4)):
            d = Vector((math.sin(2.5), 0, math.cos(2.5)))
            p.turned("Accent", at(*(d * (r - 1.3) + Vector((0, y, 0)))), at(*(d * r + Vector((0, y, 0)))), [(0, 0.14), (1, 0.14)], 6)
    with p.group("Lightning rod"):
        rod(p, "Secondary", (0, 6.5, 0), (0, 6.95, 0), 0.35)
    with p.group("Two boxes on the foot"):
        for s in (1, -1):
            p.slab("Secondary", on(FRONT, -1.0), box(s * 4.5 - 1.1, -5.2, s * 4.5 + 1.1, -2.8, 0.25), 2.0, 0.25, both=True)
            p.slab("Hardware", on(FRONT, 0.98), box(s * 4.5 - 0.7, -4.6, s * 4.5 + 0.7, -3.6, 0.1), 0.1, 0.02)
    return p
