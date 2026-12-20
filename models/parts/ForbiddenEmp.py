"""Heat Death: the Forbidden EMP. The tower still glows at its foot and is cold at the top, inside orbits that have stopped and broken."""

import math

from mathutils import Matrix, Vector

from kit.block import TOP, on
from kit.blink import wall
from kit.emp import base
from kit.kit import Part

GRADE = "Forbidden"
GLOW = "#a3200f"


def orbit(p, channel, r, tilt, turn, start, end, wire, z=0.6):
    """A part of a ring around the middle, with broken ends."""
    spin = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
    n = max(int((end - start) / 12), 4)
    path = [spin @ Vector((math.cos(math.radians(start + (end - start) * i / n)) * r, math.sin(math.radians(start + (end - start) * i / n)) * r, 0)) for i in range(n + 1)]
    p.horn(channel, path, [wire * 0.35] + [wire] * (n - 1) + [wire * 0.35], 8)
    return path


def build():
    p = Part("ForbiddenEmp", (14, 14, 14), seed=1312)
    base(p, "Long jam")
    # The heat between the windings: thick at the foot, a thread halfway, and nothing above that.
    for k, w in enumerate((0.42, 0.36, 0.28, 0.2, 0.12)):
        z, r = -3.43 + k * 1.02, 3.0 - k * 0.17
        out = r - 0.02 - k * 0.1
        p.turned("Glow", (0, 0, z - 0.17), (0, 0, z + 0.17), [(0, r - 0.8), (0, out - 0.1), (0.5 - w * 0.5, out), (0.5 + w * 0.5, out), (1, out - 0.1), (1, r - 0.8)], 28)
    for i in range(6):
        a = math.tau * (i + 0.2) / 6
        c, s = math.cos(a), math.sin(a)
        p.horn("Glow", [(c * 3.0, s * 3.0, -4.35), (c * 3.9, s * 3.9, -4.32), (c * 4.5 - s * 0.5, s * 4.5 + c * 0.5, -4.45)], [0.22, 0.18, 0.05], 6)
    # Charred slabs that lean outward around the foot. The gaps between them show the glow.
    for i in range(7):
        a = math.tau * (i + 0.5) / 7
        at = wall(a, 4.75, -3.2) @ Matrix.Rotation(-0.16, 4, "X")
        high = (2.6, 1.3, 2.0, 0.9, 2.9, 1.5, 2.2)[i]
        shape = p.chipped([(-1.55, -2.0), (1.55, -2.0), (1.3, high * 0.5), (0.3, high), (-1.1, high * 0.7)], 2, 0.5)
        p.slab("Primary", at, shape, 0.9, 0.2, both=True)
        p.slab("Accent", at @ Matrix.Translation((0, -1.2, 0)), [(-1.3, -0.14), (1.3, -0.14), (1.3, 0.14), (-1.3, 0.14)], 1.05, 0.06)
    # Two stopped orbits, held by arms of bone, each with a dead world on it.
    first = orbit(p, "Accent", 5.6, 0.32, 0.4, 0, 325, 0.34, 1.4)
    second = orbit(p, "Accent", 4.7, -0.42, 1.9, 20, 310, 0.28, 2.4)
    for path, at, r in ((first, 7, 0.95), (first, 17, 0.6), (second, 9, 0.75)):
        x = path[at]
        rings = []
        for j in range(7):
            t = math.pi * (j + 0.5) / 7
            rings.append([(x.x + math.cos(math.tau * i / 9) * r * math.sin(t) * p.random.uniform(0.85, 1.05), x.y + math.sin(math.tau * i / 9) * r * math.sin(t) * p.random.uniform(0.85, 1.05), x.z - math.cos(t) * r) for i in range(9)])
        p.loft("Primary", Matrix.Identity(4), rings)
    for path, picks, z in ((first, (2, 12, 21), -0.6), (second, (3, 15), 1.5)):
        for k in picks:
            q = path[k]
            flat = Vector((q.x, q.y, 0)).normalized()
            p.horn("Accent", [flat * 2.1 + Vector((0, 0, z)), flat * 3.6 + Vector((0, 0, (z + q.z) / 2 - 0.3)), q], [0.32, 0.26, 0.2], 8)
    # A crown of dead coals and broken slate on top.
    for i in range(5):
        a = math.tau * i / 5
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 2.5, s * 2.5, 5.6), (c * 2.9, s * 2.9, 6.3), (c * 2.3, s * 2.3, 6.9)], [0.95, 0.85, 0.1], 6, 0.5, (-s, c, 0))
    p.slab("Primary", on(TOP, 6.2), p.chipped([(-1.3, -0.9), (0.2, -1.4), (1.4, -0.4), (1.0, 1.1), (-0.6, 1.3)], 1, 0.4), 0.6, 0.18, both=True)
    return p
