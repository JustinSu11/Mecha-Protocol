"""Lazarus: the Forbidden repair beam. A mummy's coffin with a golden face, and fresh linen that winds itself around the gun."""

import math

from kit.blend import FLAT, spot
from kit.kit import Part, box
from kit.mender import coil
from kit.seeker import base
from kit.weapon import SIDES

GRADE = "Forbidden"
GLOW = "#f3e6c4"
#         old linen, lapis blue, coffin gold, black, dried resin
COLORS = ("#b7a57f", "#2d4674", "#bb8c36", "#151315", "#5b4029")


def nemes(y, w, hi, lo, flare, fold=0.0):
    """The striped head cloth from behind at one place along the gun: round on top, and wide at the shoulders."""
    top = [(math.cos(t) * w, y, 0.6 + math.sin(t) * (hi - 0.6)) for t in (math.pi * k / 10 for k in range(11))]
    return [(w * 0.5, y + fold, lo), (w + flare, y, lo), (w + flare * 0.7, y, lo + 1.6), *top, (-w - flare * 0.7, y, lo + 1.6), (-w - flare, y, lo), (-w * 0.5, y + fold, lo)]


def build():
    p = Part("ForbiddenRepairBeam", (8, 20, 8), seed=1303)
    base(p, "Secondary", scratch="Accent", back=-5.0, cuts=())
    with p.group("Three windings of linen"):
        coil(p, "Primary", 4.2, 6.9, 2.95, 3, 1.8, 34)
        for k in range(2):
            y = 5.1 + k * 0.9
            p.turned("Glow", (0, y - 0.1, 0), (0, y + 0.1, 0), [(0, 2.62), (1, 2.62)], 34)
    with p.group("Mouth of torn linen"):
        n = 40

        def ring(y, r, torn=0.0):
            return [tuple(spot(math.tau * i / n, r, y + torn * math.sin(i * 2.4) * math.sin(i * 0.9))) for i in range(n)]

        p.loft("Primary", FLAT, [ring(6.8, 2.1), ring(7.5, 2.4), ring(8.6, 3.1), ring(9.6, 3.75, 0.2), ring(9.7, 3.4, 0.2), ring(8.6, 2.75), ring(7.7, 1.9)])
    with p.group("Light deep inside"):
        p.turned("Glow", (0, 7.3, 0), (0, 8.1, 0), [(0, 1.9), (0.6, 1.7), (1, 0.9)], 28)
    with p.group("Eight bone fingers"):
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            p.bones("Accent", [spot(a, 1.0, 7.6), spot(a, 1.7, 8.5), spot(a, 2.35, 9.2), spot(a, 1.7, 9.85)], [0.3, 0.28, 0.22, 0.1])
    with p.group("Striped head cloth"):
        bands = [(-4.3, 1.9, 2.6, -3.0, 0.3), (-4.9, 2.4, 3.3, -3.5, 0.6), (-5.5, 2.65, 3.6, -3.7, 0.8), (-6.1, 2.75, 3.75, -3.8, 0.95), (-6.7, 2.75, 3.8, -3.85, 1.0), (-7.3, 2.65, 3.7, -3.8, 1.0), (-7.9, 2.45, 3.45, -3.7, 0.95), (-8.4, 2.2, 3.1, -3.5, 0.9)]
        for k, (a, b) in enumerate(zip(bands, bands[1:])):
            grow = 0.0 if k % 2 else 0.08
            rings = [nemes(y, w + grow, hi + grow, lo, f) for y, w, hi, lo, f in (a, b)]
            p.loft("Accent" if k % 2 else "Secondary", FLAT, rings)
    with p.group("Golden face"):
        rings = []
        for y, w, lo, hi in ((-8.2, 1.75, -1.7, 2.35), (-8.8, 1.7, -1.65, 2.25), (-9.25, 1.35, -1.35, 1.9), (-9.5, 0.75, -0.8, 1.3)):
            m, h = (lo + hi) / 2, (hi - lo) / 2
            rings.append([(math.cos(math.tau * i / 22) * w, y, m + math.sin(math.tau * i / 22) * h * (1.0 if math.sin(math.tau * i / 22) > 0 else 1.05)) for i in range(22)])
        p.loft("Accent", FLAT, rings)
        p.horn("Accent", [(0, -9.3, 1.1), (0, -9.55, 0.4), (0, -9.6, 0.0)], [0.16, 0.24, 0.3], 8)
        p.bent("Secondary", [(-1.75, -8.35, 1.75), (-1.0, -8.95, 2.15), (0, -9.05, 2.3), (1.0, -8.95, 2.15), (1.75, -8.35, 1.75)], [0.5] * 5, 0.3, (0, 0, 1), 0.06)
        p.bent("Hardware", [(-0.5, -9.42, -0.55), (0, -9.56, -0.62), (0.5, -9.42, -0.55)], [0.1, 0.26, 0.1], 0.14, (0, 0, 1), 0.03)
        for _, s in SIDES:
            p.horn("Glow", [(s * 0.32, -9.4, 0.72), (s * 0.68, -9.36, 0.82), (s * 1.08, -9.12, 0.72)], [0.06, 0.2, 0.05], 8)
            p.horn("Hardware", [(s * 0.25, -9.45, 1.1), (s * 0.7, -9.38, 1.28), (s * 1.3, -9.0, 1.05)], [0.07, 0.12, 0.06], 6)
            p.horn("Hardware", [(s * 1.05, -9.12, 0.6), (s * 1.35, -8.95, 0.4), (s * 1.5, -8.75, 0.45)], [0.09, 0.08, 0.04], 6)
    with p.group("Beard and cobra"):
        p.turned("Secondary", (0, -9.1, -1.5), (0, -9.35, -3.6), [(0, 0.34), (0.2, 0.4), (0.8, 0.5), (1, 0.4)], 12)
        p.horn("Accent", [(0, -9.0, 2.2), (0, -9.45, 2.5), (0, -9.25, 3.2), (0, -9.6, 3.45)], [0.2, 0.32, 0.4, 0.12], 8, 0.6, (1, 0, 0))
    with p.group("Linen around the shells"):
        for y, lean in ((-3.0, 0.35), (-0.9, -0.3), (1.0, 0.4), (2.9, -0.25)):
            for z in (3.44, -3.44):
                p.bent("Primary", [(-1.55, y - lean, z - (0.55 if z > 0 else -0.55)), (-0.9, y - lean * 0.6, z), (0.9, y + lean * 0.6, z), (1.55, y + lean, z - (0.55 if z > 0 else -0.55))], [1.05] * 4, 0.24, (0, 1, 0), 0.05)
        p.horn("Primary", [(0.9, 3.0, 3.5), (1.3, 4.0, 3.75), (0.8, 5.0, 3.6), (1.2, 6.0, 3.8)], [0.4, 0.45, 0.35, 0.05], 6, 0.3, (1, 0, 0))
    with p.group("Black core with the light strip"):
        p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(-1.9, -1.9, 1.9, 1.9, 0.6)] for y in (3.9, 4.5)])
    return p
