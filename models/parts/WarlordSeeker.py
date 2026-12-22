"""Bounty Hunter: the Warlord seeker. A giant revolver with its hammer back, a wanted poster nailed on top, and a lantern for an eye."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, scars_on, spot
from kit.kit import Part, box
from kit.seeker import EYE, arm, barrel, base, block
from kit.weapon import cross, right, top

GRADE = "Warlord"
GLOW = "#ff8a30"
#         blued steel, walnut, old paper, black iron, brass
COLORS = ("#56606b", "#6b3b20", "#cdb88a", "#17181a", "#b98f42")
R = 3.45  # the cylinder with the rounds


def build():
    p = Part("WarlordSeeker", (8, 20, 8), seed=702)
    base(p, scratch="Detail", cuts=())
    with p.group("Heavy barrel with a front sight"):
        barrel(p, "Primary", [(4.3, 1.7), (4.8, 1.7), (5.2, 1.3), (9.7, 1.3), (10, 1.15)], 0.55)
        block(p, "Primary", 4.4, 9.8, 0.42, 0.9, 1.75, 0.12, 0.1)
        block(p, "Primary", 4.4, 8.8, 0.5, -2.3, -0.9, 0.2, 0.15)
        p.slab("Hardware", right(-0.16), [(8.3, 1.65), (9.7, 1.65), (9.6, 2.5), (9.1, 2.5)], 0.32, 0.05, both=True)
        p.turned("Hardware", (0, 4.6, -1.7), (0, 9.4, -1.7), [(0, 0.36), (0.94, 0.36), (1, 0.22)], 12)
    with p.group("Cylinder for six rounds"):
        outline = []
        for i in range(6):
            for k in range(8):
                a = math.tau * (i + k / 8) / 6
                d = abs(k / 8 - 0.5)
                outline.append((a, R - (0.75 * math.cos(d / 0.25 * math.pi / 2) if d < 0.25 else 0)))
        plain = [(a, R) for a, _ in outline]
        rings = [(-8.9, plain, -0.2), (-8.7, plain, 0), (-7.0, plain, 0), (-6.8, outline, 0), (-4.6, outline, 0), (-4.35, outline, -0.25)]
        p.loft("Primary", FLAT, [[tuple(spot(a, r + d, y)) for a, r in o] for y, o, d in rings])
        scars_on(p, lambda u, v: spot(u, R, v), (0.2, 0.9), (-8.4, -7.2), 4, "Detail")
    with p.group("Six brass rounds"):
        for i in range(6):
            c = spot(math.tau * (i + 0.5) / 6, 2.25, 0)
            p.turned("Detail", c + Vector((0, -8.6, 0)), c + Vector((0, -9.25, 0)), [(0, 0.88), (0.6, 0.88), (0.8, 0.78), (1, 0.7)], 20)
            p.turned("Secondary", c + Vector((0, -8.6, 0)), c + Vector((0, -9.32, 0)), [(0, 0.3), (1, 0.26)], 12)
    with p.group("Frame over the cylinder"):
        for lo, hi in ((3.3, 3.95), (-3.95, -3.3)):
            block(p, "Hardware", -9.6, -3.9, 0.85, lo, hi, 0.15, 0.12)
        block(p, "Hardware", -9.75, -9.0, 0.7, -3.8, 3.8, 0.2, 0.12)
    with p.group("Hammer, pulled back"):
        p.slab("Primary", right(-0.35), [(-9.3, 1.3), (-8.9, 2.4), (-9.2, 3.0), (-9.1, 3.8), (-9.85, 3.92), (-9.7, 3.0), (-9.95, 2.2), (-9.8, 1.2)], 0.7, 0.1, both=True)
    with p.group("Walnut grip"):
        p.slab("Secondary", right(-1.0), [(-9.95, -2.0), (-9.9, -3.9), (-8.8, -3.9), (-9.2, 0.6), (-9.75, 0.6)], 2.0, 0.25, both=True)
        p.turned("Detail", (0.95, -9.45, -1.6), (1.15, -9.45, -1.6), [(0, 0.32), (1, 0.26)], 12)
        p.turned("Detail", (-0.95, -9.45, -1.6), (-1.15, -9.45, -1.6), [(0, 0.32), (1, 0.26)], 12)
    with p.group("Wanted poster with a burning edge"):
        paper = [(-1.35, -2.9), (1.4, -2.9), (1.4, 0.6), (1.2, 1.0), (1.4, 1.5), (1.4, 3.2), (-0.9, 3.2), (-1.4, 2.7), (-1.4, -1.4), (-1.15, -1.8), (-1.4, -2.2)]
        p.slab("Accent", top(3.4), paper, 0.28, 0.04)
        for a, b in zip(paper, paper[1:] + paper[:1]):
            p.turned("Glow", (a[0], a[1], 3.55), (b[0], b[1], 3.55), [(0, 0.09), (0.5, 0.13), (1, 0.09)], 6)
        face = top(3.66)
        for i in range(6):
            p.slab("Hardware", face, box(-1.05 + i * 0.36, 2.15, -0.79 + i * 0.36, 2.75), 0.1, 0.02, both=True)
        p.slab("Hardware", face, [(0.75 * math.cos(math.tau * i / 14), 0.7 + 0.8 * math.sin(math.tau * i / 14)) for i in range(14)], 0.1, 0.02, both=True)
        p.slab("Hardware", face, box(-0.42, -0.45, 0.42, 0.3, 0.1), 0.1, 0.02, both=True)
        for s in (-1, 1):
            p.slab("Accent", top(3.74), [(s * 0.32 + 0.2 * math.cos(math.tau * i / 8), 0.65 + 0.2 * math.sin(math.tau * i / 8)) for i in range(8)], 0.06, 0.01, both=True)
        for y, w in ((-1.1, 1.0), (-1.7, 0.7), (-2.3, 0.9)):
            p.slab("Hardware", face, box(-w, y - 0.13, w, y + 0.13), 0.1, 0.02, both=True)
        for x, y in ((-1.05, 2.45), (1.15, 2.95)):
            p.turned("Detail", (x, y, 3.6), (x, y, 3.88), [(0, 0.2), (0.6, 0.2), (1, 0.08)], 8)
    with p.group("Lantern for an eye"):
        x, y, z = EYE[0] + 0.15, 6.4, 0.0
        with p.placed(Matrix.Translation((x, y, z))):
            p.turned("Hardware", (0, 0, -0.5), (0, 0, 0.75), [(0, 1.15), (0.15, 1.2), (0.55, 1.05), (0.7, 0.7), (1, 0.72)], 20)
            p.turned("Glow", (0, 0, 0.7), (0, 0, 2.4), [(0, 0.62), (0.35, 0.92), (0.6, 0.86), (1, 0.55)], 20)
            p.turned("Hardware", (0, 0, 2.35), (0, 0, 3.8), [(0, 0.62), (0.1, 0.9), (0.3, 0.9), (0.42, 0.5), (0.8, 0.5), (0.85, 0.66), (1, 0.6)], 16)
            for s in (-1, 1):
                p.horn("Hardware", [(0, s * 0.95, 0.2), (0, s * 1.3, 1.3), (0, s * 1.15, 2.5), (0, s * 0.5, 3.3)], [0.15] * 3, 8)
                p.horn("Hardware", [(s * 0.95, 0, 0.3), (s * 1.02, 0, 1.5), (s * 0.8, 0, 2.5)], [0.09] * 3, 6)
        arm(p, "Hardware", 5.6, 1.0)
    with p.group("Belt with rounds underneath"):
        p.slab("Secondary", Matrix.Rotation(math.pi, 4, "Y") @ top(3.4), box(-1.45, -3.2, 1.45, 3.2, 0.2), 0.2, 0.05)
        for k in range(7):
            y = -2.7 + k * 0.9
            p.turned("Detail", (-1.1, y, -3.66), (1.3, y, -3.66), [(0, 0.29), (0.06, 0.32), (0.62, 0.32), (0.7, 0.24), (0.9, 0.18), (1, 0.05)], 10)
    with p.group("Black core with the light strip"):
        p.slab("Hardware", cross(5.0), box(-1.6, -2.4, 1.6, 2.2, 0.6), 0.7, 0.15, both=True)
    return p
