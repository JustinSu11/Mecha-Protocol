"""Fathom: the God seeker. A copper diving helmet with four lit ports. Its air hose feeds the gun, and a harpoon rides over the barrel."""

import math

from mathutils import Vector

from kit.blend import FLAT, scars_on
from kit.kit import Part, box
from kit.seeker import antenna, barrel, base, block
from kit.weapon import cross

GRADE = "God"
GLOW = "#7fe6ee"
#         copper, canvas suit, brass, dark iron, lead
COLORS = ("#a5653d", "#c8bb98", "#cfa24a", "#1b2024", "#7f8a86")
C, R = Vector((0, -6.5, 0.5)), 3.1


def build():
    p = Part("GodSeeker", (8, 20, 8), seed=1202)
    base(p, "Secondary", scratch="Primary")
    with p.group("Copper bonnet"):
        steps = [math.pi * (i + 0.5) / 12 for i in range(12)]
        p.turned("Primary", C - Vector((0, 0, R)), C + Vector((0, 0, R)), [((1 - math.cos(x)) / 2, math.sin(x) * R) for x in steps], 32)
        scars_on(p, lambda u, v: C + Vector((math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v))) * R, (-1.1, -0.5), (0.2, 0.7), 4, "Secondary")
        scars_on(p, lambda u, v: C + Vector((math.cos(u) * math.cos(v), math.sin(u) * math.cos(v), math.sin(v))) * R, (3.7, 4.2), (0.1, 0.6), 4, "Secondary")
    with p.group("Four ports with bars"):
        for way, r in (((0, -1, 0.12), 1.4), ((1, -0.1, 0.1), 1.2), ((-1, -0.1, 0.1), 1.2), ((0, -0.12, 1), 0.95)):
            w = Vector(way).normalized()
            u = w.cross(Vector((0, 1, 0) if abs(w.z) > 0.8 else (0, 0, 1))).normalized()
            v = u.cross(w)
            far = math.sqrt(R * R - r * r)
            top = min(far + 0.75, 3.25)
            p.turned("Accent", C + w * (far - 0.4), C + w * top, [(0, r * 1.12), (0.5, r * 1.12), (0.55, r * 1.32), (0.9, r * 1.32), (1, r * 1.2), (1, r * 0.9), (0.6, r * 0.86)], 28)
            p.turned("Glow", C + w * (far - 0.3), C + w * (top - 0.25), [(0, r * 0.9), (0.8, r * 0.88), (1, r * 0.7)], 24)
            for k in range(8):
                a = math.tau * (k + 0.5) / 8
                q = C + w * (top - 0.04) + (u * math.cos(a) + v * math.sin(a)) * r * 1.13
                p.turned("Detail", q - w * 0.1, q + w * 0.1, [(0, 0.12), (1, 0.09)], 6)
            for d in (u, v):
                p.turned("Accent", C + w * (top - 0.1) - d * r, C + w * (top - 0.1) + d * r, [(0, 0.12), (1, 0.12)], 8)
    with p.group("Neck ring and breastplate"):
        p.turned("Accent", C + Vector((0, 0, -2.75)), C + Vector((0, 0, -1.85)), [(0, 2.75), (0.25, 3.0), (0.7, 3.0), (1, 2.6)], 32)
        rings = []
        for z, w, l, cut in ((-3.9, 3.7, 2.95, 1.3), (-3.5, 3.9, 3.15, 1.4), (-2.9, 3.6, 2.95, 1.3), (-2.1, 2.9, 2.6, 1.2)):
            rings.append([(a, b - 6.75, z) for a, b in box(-w, -l, w, l, cut)])
        p.loft("Primary", FLAT, rings)
        for k in range(12):
            a = math.tau * (k + 0.5) / 12
            q = Vector((math.cos(a) * 3.15, -6.75 + math.sin(a) * 2.6, -3.0))
            p.turned("Accent", q, q + Vector((0, 0, 0.55)), [(0, 0.3), (0.5, 0.3), (0.55, 0.2), (1, 0.16)], 8)
    with p.group("Air hose"):
        p.hose([(1.3, -5.0, 3.0), (0.95, -3.6, 3.6), (0.9, -1.0, 3.6), (0.95, 2.2, 3.6), (1.0, 4.2, 2.6), (0.8, 5.0, 1.2)], 0.3, "Hardware")
        p.turned("Accent", (1.5, -5.6, 2.9), (1.25, -4.7, 3.4), [(0, 0.55), (0.5, 0.55), (0.6, 0.42), (1, 0.42)], 12)
    with p.group("Brass barrel"):
        steps = [(4.3, 1.5), (4.8, 1.6), (5.4, 1.6), (5.6, 1.05), (6.2, 0.8), (8.8, 0.7), (8.9, 0.95), (9.7, 1.0), (10, 0.9)]
        barrel(p, "Accent", steps, 0.42)
        p.turned("Hardware", (0, 6.6, 0), (0, 7.0, 0), [(0, 0.8), (0.2, 0.98), (0.8, 0.98), (1, 0.8)], 20)
    with p.group("Harpoon with four rods"):
        antenna(p, "Hardware", "Accent", 8.8)
        p.horn("Detail", [(0, 8.6, 3.62), (0, 9.2, 3.62), (0, 10, 3.62)], [0.3, 0.32, 0.03], 6)
        for s in (-1, 1):
            p.horn("Detail", [(s * 0.1, 9.3, 3.62), (s * 0.5, 8.7, 3.62), (s * 0.75, 8.2, 3.62)], [0.16, 0.13, 0.02], 6)
    with p.group("Lead weight and a dive knife"):
        block(p, "Hardware", 4.4, 7.0, 1.5, -3.3, -1.4, 0.4)
        p.bent("Detail", [(0, 6.8, -2.4), (0, 8.6, -2.4), (0, 9.8, -2.2)], [1.1, 1.0, 0.1], 0.3, (0, 0, 1), 0.08)
        p.turned("Accent", (0, 6.7, -2.4), (0, 7.1, -2.4), [(0, 0.8), (1, 0.8)], 12)
    with p.group("Black core with the light strip"):
        p.slab("Hardware", cross(4.9), box(-1.6, -2.4, 1.6, 1.9, 0.6), 0.8, 0.15, both=True)
    return p
