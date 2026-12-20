"""Solar Flare: the Cataclysm EMP. A small sun lies on the dome: a disc of hot coal with a bright rim, and flares that loop up from it."""

import math

from kit.block import TOP, on
from kit.blink import wall
from kit.emp import CELLS, base, circle
from kit.kit import Part

GRADE = "Cataclysm"
GLOW = "#ff8a1f"


def build():
    p = Part("CataclysmEmp", (14, 14, 14), seed=1309)
    p.rays = 600
    base(p, "Fast cycle")
    # The disc: a glowing rim and floor, with plates of crust that have cracked apart on it.
    p.turned("Glow", (0, 0, 2.3), (0, 0, 3.15), [(0, 2.0), (0.3, 3.3), (0.6, 3.6), (0.8, 3.55), (1, 3.2), (0.9, 3.0)], 36)
    p.turned("Primary", (0, 0, 1.4), (0, 0, 2.7), [(0, 2.3), (0.4, 2.7), (0.7, 3.2), (1, 3.1)], 28)
    for ring, count, r0, r1 in ((0, 5, 0.0, 1.25), (1, 10, 1.45, 2.85)):
        for i in range(count):
            a0, a1 = math.tau * (i + 0.06) / count, math.tau * (i + 0.94 - 0.1 * p.random.random()) / count
            steps = [a0 + (a1 - a0) * k / 3 for k in range(4)]
            outer = [(math.cos(a) * r1 * p.random.uniform(0.93, 1.0), math.sin(a) * r1 * p.random.uniform(0.93, 1.0)) for a in steps]
            inner = [(math.cos(a) * max(r0, 0.18), math.sin(a) * max(r0, 0.18)) for a in (a1, a0)]
            p.slab("Primary", on(TOP, 2.8), outer + inner, 0.5 + 0.16 * p.random.random(), 0.07)
    # The flares: loops that rise from the rim and fall back.
    for i, (a, reach, high) in enumerate(((0.3, 1.0, 6.5), (1.5, 0.8, 5.4), (2.6, 1.1, 6.7), (3.9, 0.8, 5.2), (5.1, 1.0, 6.2))):
        b = a + 0.75
        m = (a + b) / 2
        r = 3.3 + reach
        spots = [(a, 3.35, 2.9), (a - 0.03, 3.35 + reach * 0.7, 2.9 + (high - 2.9) * 0.6), (m, r, high - 0.2), (b + 0.03, 3.35 + reach * 0.7, 2.9 + (high - 2.9) * 0.6), (b, 3.35, 2.9)]
        p.horn("Accent", [(math.cos(t) * q, math.sin(t) * q, z) for t, q, z in spots], [0.42, 0.34, 0.24, 0.34, 0.42], 8)
        p.horn("Accent", [(math.cos(m) * r, math.sin(m) * r, high - 0.2), (math.cos(m) * (r + 0.5), math.sin(m) * (r + 0.5), min(high + 0.2, 6.9))], [0.22, 0.03], 6)
    # The corona: long and short rays out of the collar, over the capacitors.
    for i in range(16):
        a = math.tau * i / 16
        c, s = math.cos(a), math.sin(a)
        long = 6.9 if i % 2 == 0 else 5.4
        p.horn("Accent" if i % 2 else "Primary", [(c * 2.6, s * 2.6, 1.6), (c * 4.2, s * 4.2, 1.75), (c * long, s * long, 1.35 if i % 2 == 0 else 2.2)], [0.75, 0.62, 0.04], 6, 0.45, (-s, c, 0))
    # Scorched jackets on the capacitors, split open, and claws on the foot between them.
    for i, a in enumerate(CELLS):
        at = wall(a, 5.85, -2.3)
        p.slab("Primary", at, p.chipped([(-0.95, -2.2), (0.95, -2.2), (0.85, 1.7), (0.1, 1.1 + 0.8 * (i % 2)), (-0.85, 2.0)], 1, 0.35), 0.75, 0.2, both=True)
        p.bolt(at, 0, -1.4, 0.75, 0.26)
        b = a + math.pi / 8
        c, s = math.cos(b), math.sin(b)
        p.horn("Accent", [(c * 4.4, s * 4.4, -4.9), (c * 5.95, s * 5.95, -4.5), (c * 6.4, s * 6.4, -2.4), (c * 5.8, s * 5.9, -0.8)], [0.7, 0.62, 0.45, 0.05], 8, 0.8)
    p.band("Accent", on(TOP, 1.1), circle(3.3, 32), 0, 0.7, 0, 0.5)
    return p
