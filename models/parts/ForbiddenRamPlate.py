"""Continent Splitter: the Forbidden ram plate. Two halves of a map in slate, with a glowing sea, torn apart on four shock absorbers."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, on, shock
from kit.kit import Part, inset
from kit.ram import carrier, half, wing

GRADE = "Forbidden"
GLOW = "#22d3b8"


def cells(points, outline):
    """Splits an outline into one piece for each point: the part that is closer to it than to the others."""
    for a in points:
        piece = [Vector(v) for v in outline]
        for b in points:
            if b is a:
                continue
            mid, way = (a + b) / 2, b - a
            kept = []
            for v, w in zip(piece, piece[1:] + piece[:1]):
                dv, dw = (v - mid).dot(way), (w - mid).dot(way)
                if dv <= 0:
                    kept.append(v)
                if dv * dw < 0:
                    kept.append(v.lerp(w, dv / (dv - dw)))
            piece = kept
        yield piece


def build():
    p = Part("ForbiddenRamPlate", (24, 8, 16), seed=812)
    carrier(p)
    p.shared.add("Glow")
    r = p.random
    for s in (1, -1):
        at = wing(s, (0.9, 1.7), (11.5, -0.2))
        # The two halves slid past each other.
        slip = 0.5 * s
        edge = [(0.0, -7.3 + slip), (9.6, -7.3 + slip * 0.6), (10.7, -5.6), (10.5, 5.4), (9.2, 7.1 + slip), (0.7, 7.3 + slip), (0.1, 3.0), (0.8, 0.4), (0.0, -3.2)]
        p.slab("Primary", at, half(edge, s), 0.9, 0.2, both=True)
        up = at @ Matrix.Translation((0, 0, 0.7))
        p.slab("Glow", up, half([tuple(v) for v in inset(edge, 0.35)], s), 0.35, 0.05)
        # The land.
        spots = []
        for i in range(3):
            for k in range(4):
                spots.append(Vector((1.9 + i * 3.5 + r.uniform(-0.9, 0.9), -5.5 + k * 3.7 + (i % 2) * 1.2 + r.uniform(-0.8, 0.8))))
        for n, piece in enumerate(cells(spots, edge)):
            if n == (6 if s > 0 else 5):
                # Open sea, with a row of islands.
                mid = sum(piece, Vector((0, 0))) / len(piece)
                for x, y, size in ((-1.0, 0.3, 0.6), (0.0, -0.2, 0.4), (0.6, -0.9, 0.5)):
                    isle = [(mid.x + x + math.cos(a) * size * r.uniform(0.7, 1.1), mid.y + y + math.sin(a) * size * r.uniform(0.7, 1.1)) for a in (math.pi * i / 4 for i in range(8))]
                    p.slab("Primary", up, half(isle, s), 0.8, 0.06)
                continue
            # Corners that are close together would fold over.
            piece = [v for i, v in enumerate(piece) if (v - piece[i - 1]).length > 0.9]
            shore = inset(piece, r.uniform(0.12, 0.45))
            area = sum(a.x * b.y - b.x * a.y for a, b in zip(shore, shore[1:] + shore[:1])) / 2
            if area < 2.5:
                continue
            # A coast: every edge gets bays and capes.
            coast = []
            for a, b in zip(shore, shore[1:] + shore[:1]):
                count = max(round((b - a).length / 1.1), 1)
                out = Vector(((b - a).y, -(b - a).x))
                for i in range(count):
                    bay = 0 if i == 0 else r.uniform(-0.38, 0.04)
                    coast.append(a.lerp(b, i / count) + out.normalized() * bay)
            high = r.uniform(0.75, 1.15)
            p.slab("Primary", up, half([tuple(v) for v in coast], s), high, 0.05)
            if area > 7:
                # A mountain range on the bigger pieces.
                mid = sum(coast, Vector((0, 0))) / len(coast)
                ridge = [mid + (v - mid) * 0.5 for v in shore]
                p.slab("Primary", up, half([tuple(v) for v in ridge], s), high + 0.4, 0.2)
        for z in (5.0, -4.8):
            shock(p, (s * 3.0, -1.9, z * 0.95), (s * 9.2, -0.75, z), 0.9, 8)
    # The fault between the halves, with claws of bone that tear it open.
    p.slab("Primary", on(FRONT, -1.2), [(-1.3, -6.9), (1.3, -6.9), (1.5, 0), (1.3, 6.9), (-1.3, 6.9), (-1.5, 0)], 1.6, 0.2, both=True)
    fault = [(-0.5, -6.6), (0.5, -6.6), (0.75, -2.2), (0.3, 0.6), (0.7, 3.2), (0.4, 6.6), (-0.5, 6.6), (-0.3, 3.2), (-0.7, 0.6), (-0.2, -2.2)]
    p.slab("Glow", on(FRONT, 0.2), fault, 0.6, 0.06)
    for z in (-5.4, -1.8, 1.8, 5.4):
        for s in (1, -1):
            claw = [(s * 3.8, 2.5, z + 0.5), (s * 2.6, 3.4, z + 0.2), (s * 1.2, 3.3, z), (s * 0.35, 1.9, z - 0.1)]
            p.horn("Accent", claw, [0.5, 0.55, 0.42, 0.1], 10, 0.8)
    # Horns of bone at the four corners.
    for s in (1, -1):
        for z in (1, -1):
            horn = [(s * 9.8, 0.4, z * 5.9), (s * 11.1, 0.9, z * 6.2), (s * 11.5, 2.2, z * 6.6), (s * 11.3, 3.7, z * 7.3)]
            p.horn("Accent", horn, [0.75, 0.7, 0.45, 0.08], 10, 0.85)
    return p
