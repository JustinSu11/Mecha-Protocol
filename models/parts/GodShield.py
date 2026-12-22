"""Sanctuary, set Heaven's Gate: a round gate that stands open around a small sun, with two gold rings floating over it.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older shields."""

import math

from mathutils import Vector

from kit.kit import Part, frame
from kit.scratch import arc, rim, wander

GRADE = "God"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 7500
COLORS = ("#ddd8cc", "#8d867a", "#b98a2e", "#17191c", "#6b5b34")
# Roblox draws Neon with much more contrast by day, so a warm gold starts out pink.
GLOW = "#ff9676"

TAU = math.tau
Z = Vector((0, 0, 1))


def around(a):
    """The directions out and along the ring at this angle."""
    return Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))


def shade(point, _facing):
    """The iron foot has the paint of the leaves, but almost black."""
    return 0.06 if point.z < -3.28 and point.length > 3.4 or point.z < -4.6 else 0.45 + 0.55 * min(1, max(0, (point.z + 3.4) / 0.7))


def glow(point, _facing):
    """The sun is brightest in the middle, and the light in the gaps of the gate fades toward the rim."""
    r = math.hypot(point.x, point.y)
    if r < 2.2:
        spots = min(1, max(0, (wander(point, 1.5) - 0.36) / 0.3))
        return 0.38 + 0.62 * spots
    return max(0.25, 0.85 - 0.22 * (r - 4.2))


def ring_paint(point, _facing):
    """The rings are stone with gold between it. The gold is a share of the stone's paint, so a ring stays one mesh."""
    r = math.hypot(point.x, point.y)
    big = point.z < -1.3
    middle, wide = (5.55, 0.7) if big else (3.2, 0.5)
    stone = r > middle - wide * 0.12 and abs(point.z - (-1.7 if big else -0.9)) > 0.15 or r > middle + wide / 2 + 0.03
    return 1.0 if stone else (0.62, 0.36, 0.05)


SHADES = {"Secondary": shade, "Glow": glow, "Primary.HaloA": ring_paint, "Primary.HaloB": ring_paint}


def gate(p):
    """Eight blocks of stone, low at the rim and high at the throat, with light in the gaps between them."""
    half = TAU / 16 - 0.06
    for i in range(8):
        a = TAU * i / 8
        out, along = around(a)
        rings = []
        for k in range(9):
            q = a - half + 2 * half * k / 8
            e = 0.1 if k in (0, 8) else 0
            outline = [(6.75 - e, -5.0 + e), (6.8 - e, -4.2 - e), (6.35 - e, -3.6 - e), (5.75, -3.45 - e)]
            outline += [(5.45, -2.9 - e), (4.5, -2.35 - e), (4.05 + e, -2.6 - e), (4.0 + e, -4.9 + e)]
            rings.append([(math.cos(q) * r, math.sin(q) * r, z) for r, z in outline])
        p.loft("Primary", frame((0, 0, 0), (1, 0, 0), (0, 1, 0)), rings)
        gap, _ = around(a + TAU / 16)
        p.horn("Glow", [gap * 4.4 - Z * 3.1, gap * 5.5 - Z * 3.55, gap * 6.4 - Z * 4.25], [0.2] * 3, 6)
        plate = [(-0.95, 0), (0.95, 0), (0.55, 0.42), (-0.55, 0.42)]
        p.slab("Accent", frame(out * 6.0 - Z * 3.62, along, -out), plate, 0.3, 0.08)
        ray = [(-0.34, 0), (0.34, 0), (0.24, 0.5), (0, 0.95), (-0.24, 0.5)]
        p.slab("Accent", frame(out * 5.05 - Z * 2.72, along, -out), ray, 0.32, 0.07)
        # A keystone floats over each gap.
        side = Vector((-gap.y, gap.x, 0))
        tilt = (gap * 0.85 - Z * 0.52).normalized()
        key = [(0, 0.16), (0.9, 0), (1.15, 0.42), (0.9, 0.84), (0, 0.68)]
        p.slab("Accent", frame(gap * 6.05 - Z * 3.75 - side * 0.42, tilt, side), key, 0.5, 0.1)


def iris(p):
    """Twelve leaves, open around the sun."""
    for i in range(12):
        a = TAU * i / 12
        points, wide = [], []
        for k in range(6):
            q = k / 5
            out, _ = around(a + q * 0.8)
            points.append(out * (3.6 - q) - Z * (2.75 + 0.55 * q))
            wide.append(out - Z * 0.4)
        p.bent("Secondary", points, [1.4, 1.5, 1.35, 1.1, 0.7, 0.25], 0.14, wide)


def halo(p, r, z, count, wide):
    for i in range(count):
        a = TAU * i / count
        half = TAU / count / 2
        out, along = around(a)
        arc(p, "Primary", r - wide / 2, r + wide / 2, a - half * 0.93, a + half * 0.93, z - 0.14, z + 0.14, 0.08, 4)
        arc(p, "Primary", r - wide * 0.1, r + wide / 2 + 0.1, a - half * 0.5, a + half * 0.5, z - 0.24, z + 0.24, 0.1, 3)
        tooth = [(-0.24, 0), (0.24, 0), (0, 0.75)]
        p.slab("Primary", frame(out * (r - wide / 2 + 0.08) + Z * (z - 0.1), along, -out), tooth, 0.2, 0.05, both=True)


def build():
    p = Part("GodShield", (14, 14, 14), seed=61)
    p.bevel = 0.06
    p.turned("Secondary", (0, 0, -7), (0, 0, -5.0), [(0, 6.2), (0.3, 6.2), (0.42, 5.5), (1, 5.2)], 40)
    arc(p, "Secondary", 3.0, 5.6, 0, TAU, -5.2, -3.3, 0.3, 48)
    p.turned("Secondary", (0, 0, -5.2), (0, 0, -4.9), [(0, 3.4), (1, 3.2)], 32)
    p.turned("Accent", (0, 0, -5.9), (0, 0, -5.3), rim(5.3, 5.85, 0.6, 0.15), 40)
    for i in range(16):
        out, _ = around(TAU * i / 16)
        p.turned("Accent", out * 5.85 - Z * 6.45, out * 5.85 - Z * 6.1, [(0, 0.2), (0.7, 0.2), (1, 0.13)], 6)
    gate(p)
    arc(p, "Accent", 3.45, 4.15, 0, TAU, -3.1, -2.2, 0.22, 48)
    iris(p)
    p.ball("Glow", (0, 0, -3.3), 1.9, 48)
    # The rings turn against each other in the game, so each is a mesh of its own.
    with p.piece("HaloA"):
        halo(p, 5.55, -1.7, 8, 0.7)
    with p.piece("HaloB"):
        halo(p, 3.2, -0.9, 6, 0.5)
    return p
