"""Sanctuary: the God shield. A white peacock opens its tail, and every eye in it watches with a light of its own."""

import math

from mathutils import Vector

from kit.armor import at, disc, tube
from kit.block import FRONT
from kit.dish import base
from kit.kit import Part, frame

GRADE = "God"
GLOW = "#ffe7a8"
#         white enamel, pale blue shade, gold, dark iron, pale gold
COLORS = ("#efeae0", "#a9b7c2", "#cf9f47", "#1e2024", "#e8d3a0")

ROOT = Vector((0, -1.3, -0.6))


def plume(p, a, long, z, wide, eye):
    """One feather of the tail: a flat vane that widens to its end, a golden quill and an eye."""
    u, v = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0))
    lean = lambda t: z + 0.055 * (t - 3.0) ** 2
    vane = [(0.8, 0.22), (long * 0.45, 0.42), (long * 0.75, wide), (long * 0.92, wide * 0.92), (long, wide * 0.25)]
    path = [ROOT + u * t + Vector((0, 0, lean(t) - ROOT.z)) for t, _ in vane]
    p.bent("Primary", [at(*q) for q in path], [w * 2 for _, w in vane], 0.26, FRONT.to_3x3() @ v, 0.08)
    quill = [ROOT + u * t + Vector((0, 0, lean(t) + 0.16 - ROOT.z)) for t in (1.0, long * 0.4, long * 0.66)]
    tube(p, "Accent", quill, [0.17, 0.12, 0.08], 6)
    c = ROOT + u * long * 0.8 + Vector((0, 0, lean(long * 0.8) + 0.05 - ROOT.z))
    place = frame(at(*c), FRONT.to_3x3() @ -v, FRONT.to_3x3() @ u)
    if (place.to_3x3().col[2]).dot(Vector((0, 1, 0))) < 0:
        place = frame(at(*c), FRONT.to_3x3() @ v, FRONT.to_3x3() @ u)
    p.slab("Accent", place, disc(eye, 14, high=1.35), 0.32, 0.08)
    p.slab("Glow", place, disc(eye * 0.62, 12, 0, eye * 0.12, high=1.25), 0.42, 0.06)


def build():
    p = Part("GodShield", (14, 14, 14), seed=97)
    base(p)
    p.shared = set()
    with p.group("Black core with the light strip"):
        p.turned("Hardware", (0, 0, -3.0), (0, 0, -0.4), [(0, 2.9), (0.3, 2.9), (0.4, 2.4), (0.75, 2.2), (1, 1.4)], 20)
        p.turned("Glow", (0, 0, -1.85), (0, 0, -1.55), [(0, 2.3), (0.2, 2.5), (0.8, 2.5), (1, 2.3)], 24)
    with p.group("Marble step with a golden edge"):
        p.turned("Primary", (0, 0, -3.1), (0, 0, -2.1), [(0, 3.6), (0.2, 3.9), (0.75, 3.9), (1, 3.4)], 28)
        p.turned("Accent", (0, 0, -2.75), (0, 0, -2.5), [(0, 3.85), (0.2, 4.02), (0.8, 4.02), (1, 3.85)], 28)
    with p.group("Eleven long feathers"):
        for i in range(11):
            a = -1.5 + 3.0 * i / 10
            long = min(8.1, 6.75 / max(abs(math.sin(a)), 0.01), 8.1)
            plume(p, a, long, -1.1 + 0.12 * (i % 2), 1.02, 0.62)
    with p.group("Ten short feathers"):
        for i in range(10):
            a = -1.35 + 2.7 * i / 9
            plume(p, a, 5.3, -0.45 + 0.12 * (i % 2), 0.72, 0.42)
    with p.group("Body and breast"):
        rings = []
        for y, w, d, z in ((-2.6, 0.9, 0.9, 0.4), (-1.6, 1.7, 1.6, 0.8), (-0.4, 1.85, 1.8, 1.1), (0.8, 1.35, 1.35, 1.5), (1.8, 0.8, 0.85, 1.9), (2.9, 0.58, 0.6, 2.1)):
            rings.append([(math.cos(t) * w, y, z + math.sin(t) * d) for t in (math.tau * k / 16 for k in range(16))])
        p.loft("Secondary", FRONT, rings)
        for row, (y, z, n) in enumerate(((-1.3, 2.35, 4), (-0.4, 2.85, 5), (0.5, 2.75, 4))):
            for k in range(n):
                x = (k - (n - 1) / 2) * 0.72
                q = [(x, y + 0.6, z - 0.12 - x * x * 0.32), (x, y, z + 0.08 - x * x * 0.32), (x * 1.02, y - 0.65, z - 0.02 - x * x * 0.32)]
                p.bent("Primary", [at(*v) for v in q], [0.55, 0.7, 0.12], 0.16, (1, 0, 0), 0.05)
    with p.group("Head with a crest of five"):
        tube(p, "Secondary", [(0, 2.6, 2.1), (0, 3.4, 2.2), (0, 4.0, 2.55)], [0.58, 0.55, 0.62], 12)
        p.ball("Secondary", at(0, 4.15, 2.65), 0.72, 14)
        tube(p, "Accent", [(0, 4.15, 3.1), (0, 4.05, 3.7), (0, 3.75, 4.1)], [0.36, 0.24, 0.04], 8)
        for s in (1, -1):
            p.ball("Hardware", at(s * 0.58, 4.3, 2.95), 0.17, 8)
        for k in range(5):
            a = -0.7 + 0.35 * k
            tip = (math.sin(a) * 1.35, 4.5 + math.cos(a) * 1.35, 2.35)
            tube(p, "Accent", [(0, 4.5, 2.55), tip], [0.09, 0.07], 6)
            p.ball("Accent", at(*tip), 0.22, 8)
    with p.group("Two folded wings"):
        for s in (1, -1):
            for k in range(3):
                q = [(s * 1.6, 0.7 - k * 0.6, 1.5 - k * 0.1), (s * 2.3, -0.4 - k * 0.6, 0.8), (s * 2.7, -1.7 - k * 0.35, -0.3)]
                p.bent("Primary", [at(*v) for v in q], [0.8, 1.2, 0.3], 0.26, FRONT.to_3x3() @ Vector((0.35 * s, 1, 0.4)), 0.07)
    with p.group("Two golden feet"):
        for s in (1, -1):
            tube(p, "Accent", [(s * 0.7, -1.9, 1.2), (s * 0.85, -2.3, 1.8), (s * 0.9, -2.1, 2.4)], [0.3, 0.22, 0.2], 8)
            for k in (-1, 0, 1):
                tube(p, "Accent", [(s * 0.9, -2.1, 2.3), (s * 0.9 + k * 0.4, -2.05, 2.9), (s * 0.9 + k * 0.55, -2.35, 3.3)], [0.18, 0.15, 0.04], 6)
    return p
