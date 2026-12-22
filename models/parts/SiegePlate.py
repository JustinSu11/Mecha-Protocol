"""Blast Door: the Siege plate. A castle gate in four layers: an arch of stone, torchlight, oak boards and the iron portcullis."""

import math

from kit.armor import at, backing, rod
from kit.blend import scars
from kit.block import FRONT, on
from kit.kit import Part, box

GRADE = "Siege"
GLOW = "#ff9a3c"
#         castle stone, old oak, wrought iron, soot, pale chips
COLORS = ("#8f8778", "#6a4529", "#4b4e50", "#1c1b1a", "#c2b9a6")

SPRING, REACH = 1.6, 6.6


def arch(r, a):
    return math.cos(a) * r, SPRING + math.sin(a) * r


def build():
    p = Part("SiegePlate", (20, 4, 20), seed=75)
    backing(p, 9.4, 1.0)
    with p.group("Arch of big stones"):
        # The jambs, three stones on each side.
        for s in (1, -1):
            for y0, y1, w, out in ((-9.8, -6.3, 9.8, 0.0), (-6.1, -2.4, 9.5, 0.12), (-2.2, 1.5, 9.8, -0.05)):
                x0, x1 = sorted((s * REACH, s * w))
                p.slab("Primary", on(FRONT, -0.6), p.chipped(box(x0, y0, x1, y1, 0.3), 1, 0.5), 2.0 + out, 0.35, both=True)
        # Seven stones around the top reach the edge of the block, and the middle one stands out.
        for i in range(7):
            a0, a1 = math.pi * i / 7 + 0.012, math.pi * (i + 1) / 7 - 0.012
            am = (a0 + a1) / 2
            far = lambda a: min(9.8 / max(abs(math.cos(a)), 0.01), (9.8 - SPRING) / max(abs(math.sin(a)), 0.01), 11.6)
            ring = [arch(REACH, a0), arch(far(a0), a0), arch(far(am), am), arch(far(a1), a1), arch(REACH, a1), arch(REACH, am)]
            p.slab("Primary", on(FRONT, -0.6), ring, 2.35 if i == 3 else 1.95 + 0.12 * (i % 2), 0.3, both=True)
        for s in (1, -1):
            scars(p, on(FRONT, 1.4, 0, s * 8.1, -8.0), 0.9, 1.2, 4, "Detail")
    with p.group("Torchlight behind the boards"):
        p.slab("Glow", on(FRONT, 0.32), box(-6.2, -9.0, 6.2, 5.6, 1.6), 0.12, 0.03)
    with p.group("Six oak boards"):
        for i in range(6):
            x = -5.4 + i * 2.16
            top = SPRING + math.sqrt(max(6.5**2 - (abs(x) + 0.6) ** 2, 0))
            low = -9.6 + (0.5 if i in (1, 4) else 0)
            p.slab("Secondary", on(FRONT, 0.2), p.chipped(box(x - 0.97, low, x + 0.97, top, 0.25), 1, 0.5), 0.75 + 0.08 * (i % 3), 0.18, both=True)
    with p.group("Portcullis"):
        for i in range(4):
            x = -4.8 + i * 3.2
            top = SPRING + math.sqrt(6.9**2 - x * x)
            p.slab("Accent", on(FRONT, 1.0), [(x, -9.8), (x + 0.5, -8.3), (x + 0.5, top), (x - 0.5, top), (x - 0.5, -8.3)], 0.75, 0.22)
        for y in (-6.0, -1.6, 2.8):
            p.slab("Accent", on(FRONT, 0.95), box(-6.7, y - 0.45, 6.7, y + 0.45, 0.1), 0.55, 0.16)
            for i in range(4):
                p.turned("Accent", at(-4.8 + i * 3.2, y, 1.6), at(-4.8 + i * 3.2, y, 1.94), [(0, 0.62), (0.4, 0.55), (1, 0.15)], 8)
    with p.group("Chain that lifts it"):
        for s in (1, -1):
            for k in range(4):
                c = (s * 7.4, 5.6 - k * 1.25, 1.45)
                flat = k % 2
                ring = [(c[0] + math.cos(t) * (0.2 if flat else 0.45), c[1] + math.sin(t) * 0.8, c[2] + (math.cos(t) * 0.36 if flat else 0)) for t in (math.tau * n / 12 for n in range(12))]
                p.loop("Accent", [at(*v) for v in ring], 0.15, 6)
            rod(p, "Accent", (s * 7.4, 6.4, 0.9), (s * 7.4, 6.4, 1.9), 0.42)
    return p
