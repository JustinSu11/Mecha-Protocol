"""Thunderclap: the God scattergun. Two cupped hands of pale gold light hold the bell, ready to clap. A broken halo floats
behind it."""

import math

from kit.kit import Part
from kit.scattergun import pivot, round_bores, spine
from kit.weapon import bottom, breech_cap, collar, left, right, top, tube

GRADE = "God"
GLOW = "#ffe9a8"


def build():
    p = Part("GodScattergun", (12, 24, 10), seed=173)
    spine(p, [(-8.6, -2.2), (-4.4, -3.2), (3.4, -3.2), (3.4, 3.2), (-4.4, 3.2), (-8.6, 2.2)])
    leaf = [(-5.2, 0.0), (-3.6, -3.4), (-1.0, -4.7), (2.4, -4.2), (4.8, -1.6), (4.8, 1.6), (2.4, 4.2), (-1.0, 4.7), (-3.6, 3.4)]
    pivot(p, [(-a, b) for a, b in reversed(leaf)], leaf, chips=(0, 0))
    arch = [(-2.4, -5.0), (2.4, -5.0), (3.2, -2.0), (2.6, 2.0), (0.9, 4.0), (-0.9, 4.0), (-2.6, 2.0), (-3.2, -2.0)]
    for out, z in ((top, 3.0), (bottom, -3.0)):
        p.armor("Primary", out(z), arch, 1.1, layer="Primary")

    # The bell, fluted like a column on the outside.
    tube(p, "Primary", [(3.0, 2.5, 2.5), (6.2, 2.3, 2.3), (8.4, 2.7, 2.65), (10.2, 3.6, 3.4), (11.5, 4.7, 4.2), (12, 4.8, 4.3), (12, 4.45, 3.95), (10.2, 3.2, 3.0), (8.4, 2.35, 2.3), (7.0, 2.05, 2.05)], sides=40)
    round_bores(p, 7.6, 2.05)
    collar(p, "Accent", 3.2, 4.2, 2.45, 2.45, 0.6, sides=40)
    collar(p, "Accent", 11.35, 11.85, 4.6, 4.1, 0.22, sides=40)
    for i in range(16):
        a = math.pi * 2 * i / 16
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 2.45, 4.3, s * 2.45), (c * 2.35, 6.2, s * 2.35), (c * 2.75, 8.4, s * 2.7), (c * 3.65, 10.2, s * 3.45), (c * 4.6, 11.3, s * 4.1)], [0.1, 0.17, 0.17, 0.15, 0.08], 8)

    # The hands: a wrist cuff, a palm, four fingers and a thumb on each side.
    for x in (-1, 1):
        p.turned("Accent", (x * 4.3, 2.0, 0), (x * 4.5, 3.8, 0), [(0, 1.2), (0.1, 1.45), (0.35, 1.45), (0.42, 1.2), (0.6, 1.2), (0.68, 1.5), (0.95, 1.5), (1, 1.25)], 24)
        palm = [(3.7, -1.2), (6.9, -1.9), (7.3, 0.2), (6.9, 1.95), (5.2, 2.2), (3.7, 1.2)]
        place = right(4.35) if x > 0 else left(-4.35)
        palm = palm if x > 0 else [(-a, b) for a, b in reversed(palm)]
        p.slab("Glow", right(3.9) if x > 0 else left(-3.9), palm, 0.5, 0.1)
        p.armor("Accent", place, palm, 0.7, trim="Primary", rivets=False)
        for up, long in ((1.45, 10.3), (0.5, 11.3), (-0.5, 11.1), (-1.5, 10.0)):
            finger = [(x * 4.6, 6.7, up), (x * 5.0, 8.7, up * 1.4), (x * 5.35, 9.9, up * 1.75), (x * 5.2, long, up * 1.9)]
            p.bones("Accent", finger, [0.52, 0.5, 0.44, 0.2], "Glow", 0.9)
        p.bones("Accent", [(x * 4.5, 5.3, 1.9), (x * 4.0, 6.6, 3.0), (x * 3.4, 8.0, 3.7), (x * 2.9, 9.1, 4.1)], [0.62, 0.56, 0.48, 0.2], "Glow", 0.9)

    # A breech like a reliquary, and the halo in four pieces that touches nothing.
    p.turned("Primary", (0, -9.4, 0), (0, -4.6, 0), [(0, 1.5), (0.1, 2.2), (0.3, 2.9), (0.8, 3.3), (1, 3.3)], 36)
    for i in range(8):
        a = math.pi * 2 * (i + 0.5) / 8
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 3.4, -4.8, s * 3.4), (c * 3.15, -7.4, s * 3.15), (c * 2.3, -9.1, s * 2.3)], [0.2, 0.26, 0.12], 10)
    breech_cap(p, -9.2, 1.3, 1.75, 8, -11.4)
    for k in range(4):
        start = math.pi / 2 * k + 0.16
        arc = [(math.cos(start + t * 0.21) * 4.5, -10.4, math.sin(start + t * 0.21) * 4.5) for t in range(7)]
        p.horn("Accent", arc, [0.08, 0.3, 0.42, 0.45, 0.42, 0.3, 0.08], 12, 0.6)
        a = start + 0.63
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 4.55, -10.6, s * 4.4), (c * 4.75, -11.3, s * 4.6), (c * 4.8, -12, s * 4.7)], [0.5, 0.3, 0.04], 12, 0.5)
    return p
