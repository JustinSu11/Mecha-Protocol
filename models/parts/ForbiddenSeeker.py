"""Fate: the Forbidden seeker. A gambler's leather cup throws a die that always lands on the same face, and the eye is a die too."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, scars_on, spot
from kit.kit import Part, box, frame
from kit.seeker import EYE, arm, barrel, base
from kit.weapon import cross, top, tube

GRADE = "Forbidden"
GLOW = "#a45cff"
#         oxblood leather, old ivory, dull gold, black, felt green
COLORS = ("#5e1f2a", "#ddd2b8", "#ad8740", "#131116", "#2f5a48")
PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}


def die(p, size, faces, pip=0.17, lens=None):
    """A die with cut corners around the middle of the frame. `faces` gives the pips of its six sides: right, left, front, back, top
    and bottom."""
    h = size / 2
    c = size * 0.13
    rings = [(-h, c), (-h + c, 0), (h - c, 0), (h, c)]
    p.loft("Secondary", FLAT, [[(a, b, z) for a, b in box(-h + d, -h + d, h - d, h - d, c * 1.4)] for z, d in rings])
    sides = (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (-1, 0, 0)))
    for (n, u), count in zip(sides, faces):
        n, u = Vector(n), Vector(u)
        v = n.cross(u)
        r = lens if lens and n.y > 0.5 else size * (pip if count > 1 else pip * 1.6)
        for a, b in PIPS[count]:
            q = (u * a + v * b) * size * 0.27
            p.turned("Glow", q + n * (h - 0.25), q + n * (h + 0.06), [(0, r), (0.8, r), (1, r * 0.8)], 16)
            p.turned("Hardware", q + n * (h - 0.2), q + n * (h + 0.03), [(0, r * 1.22), (1, r * 1.22)], 16)


def build():
    p = Part("ForbiddenSeeker", (8, 20, 8), seed=1302)
    base(p, scratch="Accent", cuts=(), back=-5.0)
    with p.group("Barrel"):
        barrel(p, "Hardware", [(4.3, 1.5), (4.7, 1.5), (4.8, 0.95), (9.0, 0.9), (9.1, 1.1), (9.8, 1.1), (10, 0.95)], 0.5)
    with p.group("Stack of six betting chips"):
        for k in range(6):
            y, r = 5.1 + k * 0.62, 1.62 + (0.06 if k % 2 else -0.04)
            channel = ("Primary", "Hardware", "Accent")[k % 3]
            p.turned(channel, (0, y, 0), (0, y + 0.56, 0), [(0, r - 0.1), (0.2, r), (0.8, r), (1, r - 0.1)], 28)
            for i in range(6):
                a = math.tau * i / 6 + k * 0.31
                q = spot(a, r, y + 0.28)
                p.slab("Secondary", frame(q, (-math.sin(a), 0, math.cos(a)), (0, -1, 0)), box(-0.3, -0.27, 0.3, 0.27), 0.07, 0.02, both=True)
    with p.group("Leather dice cup"):
        steps = [(-4.2, 2.6), (-4.4, 2.95), (-5.2, 3.15), (-7.3, 3.5), (-7.3, 3.1), (-5.2, 2.75)]
        tube(p, "Primary", [(y, r, r) for y, r in steps], sides=40)
        scars_on(p, lambda u, v: spot(u, 3.15 + (-5.2 - v) * 0.165, v), (0.3, 1.0), (-6.9, -5.5), 5, "Accent")
        for i in range(24):
            a = math.tau * i / 24
            p.turned("Secondary", spot(a, 3.13, -4.75), spot(a, 3.22, -5.1), [(0, 0.1), (1, 0.1)], 6)
    with p.group("Gold rims"):
        for y, r in ((-7.35, 3.52), (-4.5, 2.98)):
            tube(p, "Accent", [(y + d, r + e, r + e) for d, e in ((0.3, 0.0), (0.25, 0.24), (-0.25, 0.3), (-0.35, 0.1), (-0.35, -0.42), (0.3, -0.42))], sides=40)
    with p.group("Die that always shows six"):
        turn = Matrix.Rotation(0.5, 4, "Z") @ Matrix.Rotation(0.42, 4, "X") @ Matrix.Rotation(0.3, 4, "Y")
        with p.placed(Matrix.Translation((0, -7.35, 0)) @ turn):
            die(p, 3.35, (3, 4, 1, 6, 5, 2), 0.1)
    with p.group("Die for an eye"):
        x, z = EYE
        with p.placed(Matrix.Translation((x, 6.6, z))):
            die(p, 2.5, (4, 3, 1, 6, 5, 2), 0.1, 0.8)
        arm(p, "Hardware", 5.4, 0.9)
    with p.group("Two cards on the shell"):
        for k, (x, y, turn, lift) in enumerate(((-0.15, -1.3, 0.12, 0.0), (0.12, 1.5, -0.1, 0.0))):
            place = Matrix.Translation((x, y, 3.42 + lift)) @ Matrix.Rotation(turn, 4, "Z")
            p.slab("Secondary", place, box(-1.15, -1.35, 1.15, 1.35, 0.2), 0.22, 0.04)
            up = place @ Matrix.Translation((0, 0, 0.2))
            if k:
                p.slab("Primary", up, [(0, -0.75), (0.62, 0.0), (0, 0.75), (-0.62, 0.0)], 0.08, 0.02)
            else:
                p.slab("Hardware", up, [(0, 0.8), (-0.62, 0.05), (-0.5, -0.35), (-0.12, -0.3), (-0.3, -0.75), (0.3, -0.75), (0.12, -0.3), (0.5, -0.35), (0.62, 0.05)], 0.08, 0.02)
            for s in (-1, 1):
                p.slab("Hardware" if not k else "Primary", up, box(s * 0.85 - 0.12, s * 1.0 - 0.17, s * 0.85 + 0.12, s * 1.0 + 0.17), 0.06, 0.01)
    with p.group("Black core with the light strip"):
        p.slab("Hardware", cross(5.0), box(-1.6, -2.2, 1.6, 2.2, 0.6), 0.7, 0.15, both=True)
        p.slab("Detail", top(-3.5), box(-1.3, -3.0, 1.3, 3.0, 0.3), 0.15, 0.03, both=True)
    return p
