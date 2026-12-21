"""Fathom: the God seeker. A brass diving helmet with a porthole eye at the front, side ports and an air hose, on worn and patched armor."""

import math
from mathutils import Matrix, Vector
from kit.kit import Part, box
from kit.seeker import base
from kit.small import PLATE
from kit.weapon import cross, front, top, right, left, flank

GRADE = "God"
GLOW = "#7fe6ee"
SIZE = (8, 20, 8)

HY, HZ, HR = -5.9, 0.9, 2.55


def build():
    p = Part("GodSeeker", SIZE, seed=5501)
    disc = [(math.cos(math.tau * (i + 0.5) / 12) * 3.95, math.sin(math.tau * (i + 0.5) / 12) * 3.95) for i in range(12)]
    base(p, "Long leash", PLATE, disc, (2, 0))
    # Helmet bonnet with seam band.
    prof = [(0, 0.3), (0.08, 0.9)] + [(0.5 + 0.5 * -math.cos(math.pi * t / 10), math.sin(math.pi * t / 10) * HR) for t in range(1, 10)] + [(1, 0.3)]
    p.turned("Primary", (0, HY, HZ - HR), (0, HY, HZ + HR), [(t, max(r, 0.3)) for t, r in prof], 28)
    p.turned("Accent", (0, HY, HZ - 0.12), (0, HY, HZ + 0.12), [(0, HR + 0.02), (0.5, HR + 0.1), (1, HR + 0.02)], 28)
    p.patch("Primary", top(HZ + 2.33, HY, -0.95), 0, 0, 0.9, 0.8, 0.3, welded=True)
    # Corselet flange with 12 bolts.
    z0 = HZ - HR * 0.8
    p.turned("Accent", (0, HY, z0), (0, HY, z0 + 0.6), [(0, 2.2), (0.5, 2.35), (1, 2.1)], 28)
    for i in range(12):
        a = math.tau * i / 12
        if i == 7:
            continue
        p.bolt(top(z0 + 0.6, HY + math.sin(a) * 1.9, math.cos(a) * 1.9), 0, 0, 0, 0.14)
    # Side ports (2): brass rims, glass.
    for s in (1, -1):
        p.turned("Accent", (s * (HR * 0.86), HY, HZ + 0.2), (s * (HR + 0.08), HY, HZ + 0.2), [(0, 0.85), (0.6, 0.9), (1, 0.78)], 20)
        p.turned("Glow", (s * (HR + 0.05), HY, HZ + 0.2), (s * (HR + 0.11), HY, HZ + 0.2), [(0, 0.55), (1, 0.55)], 20)
        for k in range(4):
            a = math.tau * k / 4 + 0.4
            p.bolt(right(s * (HR + 0.08), HY, HZ + 0.2) if s > 0 else left(s * (HR + 0.08), HY, HZ + 0.2), math.cos(a) * 0.72 * s, math.sin(a) * 0.72, 0, 0.08)
    # Top port.
    p.turned("Accent", (0, HY, HZ + HR - 0.15), (0, HY, HZ + HR + 0.3), [(0, 0.6), (0.6, 0.62), (1, 0.45)], 18)
    p.turned("Glow", (0, HY, HZ + HR + 0.29), (0, HY, HZ + HR + 0.34), [(0, 0.36), (1, 0.36)], 18)
    # Air hose with clamps.
    p.hose([(0, HY - HR * 0.7, HZ + 1.2), (0, -9.4, HZ + 0.2), (0, -9.3, -1.8), (0, -8.2, -2.4)], 0.35, "Detail")
    p.hose([(1.2, HY - 1.0, HZ - 1.6), (2.0, -4.0, -2.4), (1.7, -1.0, -2.6)], 0.16, "Detail")
    # Faceplate eye: a porthole on the front of the helmet, glass, 3 guard bars.
    fy = HY + HR * 0.93
    circle = [(math.cos(math.tau * i / 26) * 1.25, math.sin(math.tau * i / 26) * 1.25) for i in range(26)]
    p.band("Accent", cross(fy + 0.3, 0, HZ), circle, 0, 0.42, 0, 0.6)
    p.turned("Glow", (0, fy - 0.2, HZ), (0, fy + 0.05, HZ), [(0, 0.9), (1, 0.9)], 26)
    p.ring_of_bolts(front(fy + 0.3, 0, HZ), 1.05, 8, 0, 0.09)
    for k in (-0.45, 0, 0.45):
        p.turned("Accent", (-1.05, fy + 0.45, HZ + k), (1.05, fy + 0.45, HZ + k), [(0, 0.07), (0.05, 0.1), (0.95, 0.1), (1, 0.07)], 8)
    # A bracket that ties the right side plate to the frame, so it holds when Detail is hidden far away.
    p.slab("Primary", right(0.8), box(-1.4, -2.4, 1.4, -1.5, 0.1), 1.45, 0.1)
    # Worn armor: chipped plates, welded patch, actuators.
    flank(p, 1.5, [(-8.4, -2.6), (-7.4, -2.8), (-3.9, -2.8), (-3.9, -0.6), (-7.4, -0.6), (-8.4, -1.2)], 0.4, "Primary", layer="Accent", chips=2)
    p.armor("Primary", top(2.8), [(-1.4, 0.2), (1.4, 0.2), (1.4, 3.4), (-1.4, 3.4)], 0.4, chips=2)
    for s in (1, -1):
        p.piston((s * 0.9, 1.0, -2.2), (s * 0.3, 7.6, -0.45), 0.18, 0.4)
    return p
