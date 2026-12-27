"""hidden.py: which faces of a thing can anybody see? A face stays when one of its rays gets out into the open."""
import math, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector


def seen(v, faces, floor=None, count=40, reach=1500.0):
    v = np.asarray(v, float); tree = BVHTree.FromPolygons(v.tolist(), [list(map(int, f)) for f in faces]); k = np.arange(count) + 0.5
    up, turn = 1 - k / count, math.pi * (1 + 5 ** 0.5) * k; flat = np.sqrt(1 - up ** 2); rays = np.c_[np.cos(turn) * flat, np.sin(turn) * flat, up]; out = np.zeros(len(faces), bool); cast = tree.ray_cast
    for i, f in enumerate(faces):
        p = v[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 else sum(np.cross(p[j] - p[0], p[j + 1] - p[0]) for j in range(1, len(p) - 1)); big = np.linalg.norm(n)
        if big < 1e-9: continue
        n /= big; a = np.cross(n, [0, 0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0, 0]); a /= np.linalg.norm(a); d = rays @ np.array([a, np.cross(n, a), n]); mid = p.mean(0); done = False
        for q in [mid, *(mid * 0.25 + p * 0.75)]:
            if floor is not None and q[2] < floor - 1: continue
            o = Vector(q + n * 0.03)
            for r in d:
                if floor is not None and r[2] < 0 and r[2] * 400 + q[2] < floor: continue
                if cast(o, Vector(r), reach)[0] is None: done = True; break
            if done: break
        out[i] = done
    return out


def looked_at(v, tri, step=0.6, least=2, low=0.0):
    """The faces that somebody outside can see: rays on a grid from 20 sides, level, from above and steeply from above. Faces deep in a slit drop out too."""
    v = np.asarray(v, float); tree = BVHTree.FromPolygons(v.tolist(), np.asarray(tri).tolist()); hits = np.zeros(len(tri), int); mid = (v.min(0) + v.max(0)) / 2; big = np.linalg.norm(np.ptp(v, axis=0)); cast = tree.ray_cast
    for k, high in [(k, 4) for k in range(12)] + [(k + .5, 28) for k in range(0, 12, 2)] + [(k, 60) for k in (1, 7)]:
        a, e = math.tau * k / 12, math.radians(high); look = -np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); right = np.array([-math.sin(a), math.cos(a), 0]); up = np.cross(right, look) * -1
        up = up if up[2] > 0 else -up; q = v - mid; w, h = np.abs(q @ right).max(), np.abs(q @ up).max(); d = Vector(look); start = mid - look * big
        xs, ys = np.arange(-w, w, step), np.arange(-h, h, step)
        for y in ys:
            row = start + up * y
            for p in (row + xs[:, None] * right).tolist():
                i = cast(p, d, big * 2)[2]
                if i is not None: hits[i] += 1
    return hits >= least
