"""Radar Dome: the Military shield. Half a dome of struts, open at the front, around a small radar that scans the field."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, TOP, on
from kit.dish import base, spot
from kit.kit import Part, box, frame

GRADE = "Military"
MIDDLE = Vector((0, 0, -2.0))


def opening(v):
    """The front of the dome stays open, so the radar shows."""
    return v.y > 1.6 and abs(v.x) < 4.6 and v.z < 5.6


def dome():
    """The struts and the triangles between them."""
    points = []
    for h, count, shift in ((0.0, 12, 0.5), (0.52, 12, 0.0), (1.02, 6, 0.25)):
        angles = [2 * math.pi * (i + shift) / count for i in range(count)]
        points.append([MIDDLE + spot(math.cos(h) * 6.5, a, math.sin(h) * 8.4) for a in angles])
    low, high, top = points
    crown = MIDDLE + Vector((0, 0, 8.4))
    bars, plates = [], []
    for i in range(12):
        after = (i + 1) % 12
        bars += [(low[i], low[after]), (high[i], high[after]), (low[i], high[i]), (low[i], high[after])]
        plates += [(low[i - 1], low[i], high[i]), (low[i], high[after], high[i])]
    for i in range(6):
        after = (i + 1) % 6
        bars += [(top[i], top[after]), (top[i], crown)] + [(top[i], high[(2 * i + k) % 12]) for k in (0, 1, 2)]
        plates.append((top[i], top[after], crown))
    return bars, plates, crown


def build():
    p = Part("MilitaryShield", (14, 14, 14), seed=905)
    base(p)
    # The floor of the dome.
    floor = [tuple(spot(6.9, math.pi * (i + 0.5) / 6).xy) for i in range(12)]
    p.slab("Primary", on(TOP, -3.0), floor, 0.9, 0.25, both=True)
    p.band("Accent", on(TOP, -2.1), floor, 0.3, 0.8, 0, 0.35)
    bars, plates, crown = dome()
    ends = {}
    for a, b in bars:
        if not opening((a + b) / 2):
            p.turned("Accent", a, b, [(0, 0.2), (1, 0.2)], 6)
            ends[tuple(a)], ends[tuple(b)] = a, b
    for v in ends.values():
        out = (v - MIDDLE).normalized()
        p.turned("Primary", v - out * 0.3, v + out * 0.35, [(0, 0.35), (0.3, 0.55), (0.75, 0.55), (1, 0.35)], 10)
    # Armor on the back half, with some triangles left open.
    for n, (a, b, c) in enumerate(plates):
        center = (a + b + c) / 3
        if center.y > 1.0 or n % 3 == 1:
            continue
        u, v = b - a, c - a
        at = frame(center, u, v - u * (v.dot(u) / u.dot(u)))
        flat = [at.inverted() @ x for x in (a, b, c)]
        p.slab("Primary", at @ Matrix.Translation((0, 0, -0.2)), [(x.x * 0.97, x.y * 0.97) for x in flat], 0.45, 0.12, both=True)
    # The radar: a curved bar of slats on a turret.
    p.turned("Primary", (0, 0, -2.4), (0, 0, 0.6), [(0, 2.4), (0.25, 2.4), (0.35, 1.5), (0.7, 1.3), (0.75, 1.7), (1, 1.7)], 24)
    for s in (1, -1):
        cheek = [(-1.2, 0.4), (1.2, 0.4), (1.3, 2.6), (-0.4, 2.6)]
        p.slab("Primary", frame((s * 1.1 - 0.3, 0, 0), (0, 1, 0), (0, 0, 1)), cheek, 0.6, 0.15, both=True)
    curve = lambda x: 1.35 + x * x * 0.07
    for k in range(5):
        slat = [(x, curve(x) - 0.25) for x in (-3.8, -2.5, -1.2, 0, 1.2, 2.5, 3.8)]
        slat += [(x, y + 0.5) for x, y in reversed(slat)]
        p.slab("Accent", on(TOP, 0.95 + k * 0.72), slat, 0.42, 0.1, both=True)
    for x in (-3.4, -1.1, 1.1, 3.4):
        p.slab("Primary", on(FRONT, curve(x) - 0.5, 0, -x, 2.5), box(-0.2, -1.85, 0.2, 1.85, 0.08), 0.45, 0.08, both=True)
    p.caged_glow((0, 3.4, 1.7), (0, 3.4, 3.2), 0.5, 8, "Accent")
    for z in (1.4, 3.1):
        p.slab("Accent", on(TOP, z), [(-0.3, 1.1), (0.3, 1.1), (0.7, 4.0), (-0.7, 4.0)], 0.35, 0.08, both=True)
    # A short mast, and crates of field gear on the floor.
    p.turned("Detail", crown - Vector((0, 0, 0.4)), (0, 0, 6.95), [(0, 0.4), (0.5, 0.3), (1, 0.12)], 10)
    for x, y, turn in ((-4.4, -1.2, 0.3), (4.3, -1.6, -0.4)):
        crate = on(TOP, -2.2, 0, x, y) @ Matrix.Rotation(turn, 4, "Z")
        p.slab("Primary", crate, box(-1.0, -1.4, 1.0, 1.4, 0.2), 1.7, 0.18, both=True)
        p.slab("Accent", crate, box(-1.1, -0.2, 1.1, 0.2, 0.05), 1.85, 0.1, both=True)
    return p
