"""Judgment Bolt: the God railgun. A church organ: rows of gold pipes that rise to the middle are the capacitors, and four long
trumpet pipes in two pairs are the rails."""

import math

from mathutils import Vector

from kit.blend import core, scars, shells, side_mount
from kit.kit import Part, box
from kit.railgun import conductor
from kit.weapon import SIDES, cross, flip, left, out, right, top

GRADE = "God"
MUZZLE = (0, 23.0, 0)
GLOW = "#ffe9b0"
#         old white marble, tarnished gold, walnut, black, brass
COLORS = ("#cbc5b6", "#b08a3c", "#5a3a26", "#1a1a1c", "#8f7440")

# How high each pipe reaches, from the front to the back.
PIPES = (2.3, 3.0, 3.7, 4.4, 3.7, 3.0, 2.3)


def pipe(p, x, y, height, s):
    """A standing pipe with its foot, its mouth and the flat lip above that."""
    r = 0.95
    p.turned("Secondary", (x, y, -4.0), (x, y, height), [(0, 0.3), (0.14 * 5 / (height + 4), 0.62), (1.9 / (height + 4), r), (0.985, r), (0.985, r * 1.12), (1, r * 1.12), (1, r * 0.8), (0.95, r * 0.78)], 18)
    face = right(x + 0.86) if s > 0 else left(x - 0.86)
    at = y * s
    p.slab("Hardware", face, box(at - 0.42, -1.95, at + 0.42, -1.4, 0.06), 0.14, 0.03)
    p.slab("Detail", face, [(at - 0.55, -1.4), (at + 0.55, -1.4), (at + 0.5, -0.9), (at, 0.1), (at - 0.5, -0.9)], 0.17, 0.04)
    for a in (-0.62, 0.5):
        p.slab("Detail", face, box(at + a, -2.1, at + a + 0.12, -1.2), 0.42, 0.03)


def build():
    p = Part("GodRailgun", (10, 48, 10), seed=269)
    with p.group("Black core with the light strip"):
        core(p, -21.0, 6.4, 1.95)
    with p.group("Upper and lower shell"):
        shells(p, [(-4.6, 2.25, 3.9), (-4.2, 2.25, 4.3), (4.0, 2.25, 4.3), (6.0, 2.1, 3.7)])
        star = []
        for i in range(16):
            a, r = math.tau * i / 16, (1.35 if i % 4 == 0 else 0.95 if i % 2 == 0 else 0.42)
            star.append((math.cos(a) * r, math.sin(a) * r))
        p.slab("Secondary", top(4.28, 0.4), star, 0.22, 0.04)
        scars(p, top(4.3), 1.0, 3.4, 5, "Hardware")
    with p.group("Shared weapon mount"):
        side_mount(p, "Hardware", side=5.0, inner=2.35)
    with p.group("Four trumpet pipes"):
        for s in (1, -1):
            for x in (-1.05, 1.05):
                p.turned("Secondary", (x, 4.4, 2.45 * s), (x * 1.25, 23.97, 2.62 * s), [(0, 0.78), (0.7, 0.86), (0.72, 1.02), (0.76, 1.02), (0.78, 0.86), (0.9, 0.98), (0.97, 1.28), (1, 1.36), (1, 1.12), (0.9, 0.7)], 20)
            conductor(p, s, 1.35, 0.8, y1=20.0)
            p.slab("Hardware", right(-0.5), flip(box(5.0, 1.45, 20.0, 2.6), s), 1.0, 0.05, both=True)
    with p.group("Marble bands"):
        for s in (1, -1):
            for y in (8.2, 14.0):
                hoop = [(-2.0, 1.55), (-2.05, 2.9), (-1.5, 3.55), (1.5, 3.55), (2.05, 2.9), (2.0, 1.55)]
                p.bent("Primary", [Vector((a, y, b * s)) for a, b in hoop], [1.5] * 6, 0.4, (0, 1, 0), 0.12)
                p.slab("Hardware", right(-1.7), flip(box(y - 0.4, 2.3, y + 0.4, 3.4), s), 3.4, 0.05, both=True)
                p.slab("Secondary", out(s)(3.72 * s, y), [(-0.7, 0), (0, -0.5), (0.7, 0), (0, 0.5)], 0.18, 0.04)
    with p.group("Rows of organ pipes"):
        for s in (1, -1):
            for i, h in enumerate(PIPES):
                pipe(p, s * 3.45, -6.1 - 2.12 * i, h, s)
    with p.group("Walnut case"):
        roof = [(-20.6, 1.6), (-4.8, 1.6), (-4.8, 2.5), (-7.6, 3.4), (-10.2, 4.3), (-12.5, 4.85), (-14.8, 4.3), (-17.4, 3.4), (-20.6, 2.5)]
        p.slab("Accent", right(-1.9), roof, 3.8, 0.25, both=True)
        p.slab("Accent", right(-3.6), box(-20.6, -4.6, -4.8, -3.7, 0.2), 7.2, 0.18, both=True)
        p.slab("Accent", right(-1.9), box(-20.6, -4.0, -4.8, -1.6), 3.8, 0.1, both=True)
        for x in (-3.55, 2.35):
            p.slab("Primary", right(x), box(-20.8, 0.5, -4.7, 1.05, 0.1), 1.2, 0.1, both=True)
        for side, s in SIDES:
            p.slab("Glow", side(1.88 * s), [(a * s, b) for a, b in box(-19.6, -3.2, -5.6, -2.2)][:: s], 0.12, 0.03)
    with p.group("Marble end with the rose window"):
        o = box(-4.6, -4.7, 4.6, 4.7, 1.6)
        p.slab("Primary", cross(-20.6), o, 2.4, 0.35, both=True)
        p.band("Secondary", cross(-20.6), o, 0.45, 0.85, 2.4, 0.14)
        p.turned("Glow", (0, -22.9, 0), (0, -23.15, 0), [(0, 2.7), (1, 2.7)], 28)
        p.turned("Secondary", (0, -22.9, 0), (0, -23.7, 0), [(0, 3.2), (0.6, 3.2), (1, 3.0), (1, 2.6), (0.2, 2.6)], 32)
        for i in range(8):
            a = math.tau * i / 8
            d = Vector((math.cos(a), 0, math.sin(a)))
            p.turned("Secondary", d * 0.5 + Vector((0, -23.25, 0)), d * 2.8 + Vector((0, -23.25, 0)), [(0, 0.2), (1, 0.2)], 8)
        p.turned("Secondary", (0, -22.9, 0), (0, -24, 0), [(0, 0.85), (0.6, 0.85), (1, 0.5)], 16)
    return p
