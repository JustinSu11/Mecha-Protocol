"""Empty Sky: the Extinction flak gun. The skeleton of a snake is wound around the breech and still looks up along the barrels."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars, scars_on
from kit.flak import at, base, guns, ring_sight
from kit.kit import Part
from kit.weapon import SIDES, collar, top

GRADE = "Extinction"
STYLE = "High angle"
GLOW = "#c8a2ff"
#         slate, dark moss, bone, black, old bone
COLORS = ("#4b5560", "#47513f", "#d8cba9", "#161719", "#a3916b")


def build():
    p = Part("ExtinctionFlak", (12, 30, 14), seed=619)
    base(p, scratch="Detail", back=-14.4)
    with p.group("Upper and lower shell"):
        scars(p, top(4.72, 1.4), 1.8, 1.4, 6, "Detail")
    with p.group("Drum under the coils"):
        p.turned("Secondary", (0, -14.6, 0), (0, -6.0, 0), [(0, 2.9), (0.05, 3.6), (0.94, 3.6), (1, 3.2)], 28)
        for y in (-14.75,):
            p.turned("Glow", (0, y, 0), (0, y + 0.3, 0), [(0, 1.5), (1, 1.6)], 20)
    # The spine: two and a half turns around the drum, then over the top to the front.
    path = []
    turns, steps = 2.6, 78
    for i in range(steps + 1):
        t = i / steps
        a = math.radians(-120) + math.tau * turns * t
        path.append(Vector((math.cos(a) * 4.75, -13.9 + 7.0 * t, math.sin(a) * 4.75)))
    end = path[-1]
    for k in range(1, 15):
        t = k / 14
        q = Vector((end.x * (1 - t) + 0.9 * math.sin(math.tau * t) * 1.2, end.y + (6.4 - end.y) * t, end.z * (1 - t) + 5.55 * t + 1.1 * math.sin(math.pi * t) * (1 - t)))
        q.z = max(q.z, 5.2) if t > 0.25 else q.z
        if q.y > 4.0:  # the neck bends down, so the ring sight stands free above it
            q.z = 5.2 - (q.y - 4.0) * 0.92
        path.append(q)
    with p.group("Spine of the snake"):
        out = [Vector((q.x, 0, q.z)).normalized() for q in path]
        p.bent("Accent", path, [min(0.6, 0.15 + i / 30) for i in range(len(path))], 0.5, out, 0.1)
        for i in range(2, len(path) - 1):
            way = (path[i + 1] - path[i - 1]).normalized()
            size = min(1.0, 0.35 + i / 30)
            p.turned("Accent", path[i] - way * 0.24, path[i] + way * 0.24, [(0, 0.42 * size), (0.3, 0.62 * size), (1, 0.4 * size)], 6)
    with p.group("Ribs"):
        for i in range(5, len(path) - 2):
            way = (path[i + 1] - path[i - 1]).normalized()
            y = path[i].y
            out = Vector((path[i].x, 0, path[i].z)).normalized() if i <= steps else Vector((0, 0, 1))
            side = way.cross(out).normalized()
            size = min(1.0, 0.4 + i / 30) * (1 if y < 4 else 0.75)
            for s in (-1, 1):
                a = path[i] + side * s * 0.3 * size
                p.bent("Detail" if i % 3 else "Accent", [a, a + side * s * 0.65 * size + out * 0.12, a + side * s * 0.98 * size - out * 0.6 * size, a + side * s * 0.7 * size - out * 1.15 * size], [0.3, 0.28, 0.24, 0.08], 0.2, way, 0.03)
    with p.group("Skull with its jaw open"):
        c = path[-1]
        head = ((c.y - 0.4, 0.55, -0.35, 0.45), (c.y + 0.8, 1.25, -0.4, 0.75), (c.y + 2.0, 1.2, -0.3, 0.75), (c.y + 3.4, 0.8, -0.2, 0.5), (c.y + 4.4, 0.42, -0.15, 0.25))
        p.loft("Accent", FLAT, [[(-w, y, c.z + a), (w, y, c.z + a), (w * 1.02, y, c.z + (a + b) / 2), (w * 0.5, y, c.z + b), (-w * 0.5, y, c.z + b), (-w * 1.02, y, c.z + (a + b) / 2)] for y, w, a, b in head])
        for _, s in SIDES:
            p.turned("Hardware", (s * 0.75, c.y + 1.9, c.z + 0.3), (s * 1.25, c.y + 1.95, c.z + 0.34), [(0, 0.5), (1, 0.46)], 12)
            p.turned("Glow", (s * 0.8, c.y + 1.9, c.z + 0.3), (s * 1.32, c.y + 1.95, c.z + 0.34), [(0, 0.26), (1, 0.18)], 10)
            p.bent("Accent", [(s * 0.95, c.y + 0.6, c.z - 0.1), (s * 0.9, c.y + 1.6, c.z - 1.15), (s * 0.6, c.y + 3.0, c.z - 1.55), (s * 0.15, c.y + 4.1, c.z - 1.6)], [0.5, 0.42, 0.36, 0.26], 0.3, (0, 0.6, 1), 0.06)
            p.horn("Accent", [(s * 0.5, c.y + 3.9, c.z - 0.1), (s * 0.52, c.y + 4.1, c.z - 0.7), (s * 0.5, c.y + 3.8, c.z - 1.15)], [0.17, 0.12, 0.02], 7)
    with p.group("Two long thin barrels"):
        places = guns(p, STYLE, ("Primary", [(4.8, 1.3), (5.2, 1.5), (6.0, 1.5), (6.3, 0.9), (13.6, 0.82), (13.8, 1.15), (14.6, 1.15), (15, 0.9)]), 11.0, 20)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (8.0, 9.8, 11.6):
                    collar(p, "Accent", y, y + 0.55, 0.8, 0.8, 0.32, sides=20, chamfer=0.1)
                scars_on(p, round_face([(5.2, 1.52), (6.0, 1.52)]), (0, math.tau), (5.3, 5.9), 4, "Detail")
    with p.group("Ring sight"):
        ring_sight(p, "Detail", 6.0, 5.52, 1.33)
    return p
