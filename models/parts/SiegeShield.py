"""Rampart: the Siege shield. A tortoise that stands up on its hind legs and shows its shell, and the seams glow like coals."""

import math

from mathutils import Vector

from kit.armor import at, crust, disc, tube
from kit.blend import scars_on
from kit.block import FRONT, on
from kit.dish import base
from kit.kit import Part, box

GRADE = "Siege"
GLOW = "#ff9d3a"
#         dark horn, tortoise skin, bronze, soot, pale scratches
COLORS = ("#5e4a30", "#6f7356", "#a5793c", "#191817", "#c8b48a")

HIGH, WIDE, DEEP = 5.9, 6.2, 4.4


def dome(x, y, out=0.0):
    """The front of the shell above a point of its flat outline."""
    q = min((x / WIDE) ** 2 + ((y - 1.0) / HIGH) ** 2, 0.985)
    return Vector((x, y, 0.8 + (DEEP + out) * (1 - q) ** 0.6))


def scute(p, points, lift=0.35, steps=3):
    """One horn plate: it follows the dome, stands off the glowing layer and rises to a boss in its middle."""
    n = len(points)
    cx, cy = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    outline = []
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        outline += [(x0 + (x1 - x0) * k / steps, y0 + (y1 - y0) * k / steps) for k in range(steps)]
    rings = []
    for k, out in ((0.93, -0.25), (0.93, lift * 0.6), (0.84, lift), (0.55, lift + 0.12), (0.5, lift + 0.32), (0.2, lift + 0.4)):
        rings.append([tuple(dome(cx + (x - cx) * k, cy + (y - cy) * k, out)) for x, y in outline])
    p.loft("Primary", FRONT, rings)


def build():
    p = Part("SiegeShield", (14, 14, 14), seed=96)
    base(p)
    p.shared = set()
    with p.group("Glowing layer under the shell"):
        rings = []
        for k in range(8):
            t = k / 7 * 0.96
            rings.append([tuple(dome(math.cos(a) * WIDE * (0.97 - t * 0.95), 1.0 + math.sin(a) * HIGH * (0.97 - t * 0.95), -0.1)) for a in (math.tau * i / 32 for i in range(32))])
        flat = [(x, y, 0.3) for x, y, _ in rings[0]]
        p.loft("Glow", FRONT, [flat, *rings])
    with p.group("Five plates down the middle"):
        c = [(-1.9, 6.5), (1.9, 6.5), (2.3, 4.9), (-2.3, 4.9)]
        scute(p, [(x, y) for x, y in reversed(c)])
        for y in (3.4, 0.6, -2.2):
            scute(p, [(2.5, y), (1.7, y + 1.4), (-1.7, y + 1.4), (-2.5, y), (-1.7, y - 1.4), (1.7, y - 1.4)])
        scute(p, [(1.7, -3.6), (1.6, -4.4), (-1.6, -4.4), (-1.7, -3.6)][::-1])
    with p.group("Eight plates on the sides"):
        for s in (1, -1):
            for q in ([(2.6, 3.5), (1.9, 4.8), (2.3, 5.9), (4.5, 4.9), (5.7, 2.9)], [(1.8, 2.0), (2.6, 3.3), (5.75, 2.7), (6.05, 0.7), (2.6, 0.6)], [(2.6, 0.4), (6.05, 0.5), (5.7, -1.5), (4.6, -2.9), (2.7, -2.1), (1.8, -0.8)], [(2.75, -2.3), (4.5, -3.1), (3.4, -4.2), (1.85, -4.5), (1.9, -3.4)]):
                pts = [(s * x, y) for x, y in q]
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
                scute(p, pts if area > 0 else pts[::-1])
    with p.group("Battlements around the rim"):
        for i in range(18):
            a = math.tau * (i + 0.5) / 18
            u = Vector((math.cos(a) * WIDE, math.sin(a) * HIGH, 0)).normalized()
            v = Vector((-u.y, u.x, 0))
            m = Vector((math.cos(a) * WIDE * 0.985, 1.0 + math.sin(a) * HIGH * 0.985, 0))
            w = 0.95
            far = min(0.75, (6.95 - abs(m.x)) / max(abs(u.x), 0.05), (6.45 - m.y) / u.y if u.y > 0.05 else 9)
            ring = [m - v * w - u * 0.7, m - v * w * 0.95 + u * far, m + v * w * 0.95 + u * far, m + v * w - u * 0.7]
            back, front = (0.0, 1.35) if i % 2 else (0.0, 1.75)
            p.loft("Accent", FRONT, [[(q.x, q.y, back) for q in ring], [(q.x, q.y, front - 0.2) for q in ring], [((q.x * 0.985), 1.0 + (q.y - 1.0) * 0.985, front) for q in ring]])
    with p.group("Black belly with the pedestal"):
        p.slab("Hardware", on(FRONT, -1.4), [(x, y) for x, y in disc(5.4, 20, 0, 1.0)], 1.7, 0.4, both=True)
        p.turned("Hardware", (0, 0, -3.0), (0, 0, -1.6), [(0, 2.9), (0.4, 2.9), (1, 2.3)], 20)
        p.slab("Hardware", on(FRONT, -1.6), box(-2.2, -2.6, 2.2, 0.0, 0.4), 2.6, 0.3, both=True)
    with p.group("Head that looks over the rim"):
        rings = []
        for z, w, h, y in ((-0.6, 0.9, 0.8, 5.4), (0.6, 1.1, 0.95, 5.75), (1.6, 1.3, 1.05, 5.8), (2.6, 1.15, 0.95, 5.7), (3.4, 0.75, 0.6, 5.55), (3.7, 0.35, 0.3, 5.5)):
            rings.append([(math.cos(a) * w, y + math.sin(a) * h, z) for a in (math.tau * i / 14 for i in range(14))])
        p.loft("Secondary", FRONT, rings)
        for s in (1, -1):
            p.ball("Hardware", at(s * 0.98, 6.0, 2.6), 0.3, 10)
        tube(p, "Hardware", [(-1.0, 5.25, 2.7), (0, 5.2, 3.68), (1.0, 5.25, 2.7)], [0.05, 0.1, 0.05], 6)
    with p.group("Four legs with claws"):
        for s in (1, -1):
            for y0, y1, x1 in ((3.6, 4.4, 6.0), (-1.6, -2.9, 5.0)):
                tube(p, "Secondary", [(s * 3.6, y0, -0.8), (s * 5.2, (y0 + y1) / 2, -0.7), (s * x1, y1, 0.3)], [1.0, 1.05, 0.85], 10)
                for k in (-1, 0, 1):
                    tube(p, "Accent", [(s * x1, y1 + k * 0.5, 0.5), (s * (x1 + 0.25), y1 + k * 0.6, 1.2), (s * (x1 + 0.1), y1 + k * 0.6, 1.8)], [0.28, 0.24, 0.05], 6)
    with p.group("Scratches on the horn"):
        for x, y in ((0, 3.4), (0, 0.6), (0, -2.2), (3.8, 1.9), (-3.8, 1.9), (3.9, -0.6), (-3.8, 3.9)):
            scars_on(p, lambda u, v: at(*dome(u, v, 0.36)), (x - 1.1, x + 1.1), (y - 0.9, y + 0.9), 3, "Detail")
    return p
