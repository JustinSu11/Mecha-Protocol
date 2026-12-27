"""Paints the new rock of looks.py onto the rocks themselves: python3 bake_rocks.py <look.json> <painted folder> <rocks.npz,own.npz> <out> [names]

Each rock keeps the shape and the places in the picture that paint.py gave it (paint-map), so pack.py can cut it into pages. New are the
color, the bumps as a normal map, and the shading of the mesh itself instead of that of the painter's planes."""

import json
import math
import os
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

SHADE = 0.55  # how much light is gone in the deepest corner
CREASE = math.cos(math.radians(38))  # where two faces meet at more than this, the edge stays hard
SIZES = dict(CliffBlock=0.2, Boulder=0.9)
DEEP = dict(FaceSteps=50, FaceTall=50, FaceWide=45, FaceSplit=36, FaceLow=28, FaceLedge=8, FaceBank=8)
LARGE = ("Boulder", "Butte", "Fin", "Wall", "Arch", "Face", "NeedlesEye")


def about(name, tables):
    own = next((t[name] for t in tables if name in t), {})
    size = own.get("size") or next((s for k, s in SIZES.items() if name.startswith(k)), 1.0)
    return size, -99 * size if name.startswith("CliffBlock") else DEEP.get(name, 8) * size


def layers(name, low, high, seed):
    """How far up in the endless layers of rock_paint() a rock stands. Without this, all rocks stood on the same pale foot, and a random
    row of three equal layers made one band of 130 studs."""
    rng = np.random.default_rng(seed)
    ends = np.cumsum(rng.choice([9, 13, 18, 26, 38, 52], 400, p=[0.16, 0.2, 0.22, 0.2, 0.14, 0.08])) - 900.0
    tone = rng.integers(0, 3, 401)
    pick, best = np.random.default_rng(sum(map(ord, name))), (1e9, 0)
    for off in pick.uniform(-600, 6500, 600):
        t = tone[np.searchsorted(ends, np.arange(low, high, 1.0) + off)]
        run = np.diff(np.r_[0, np.nonzero(np.diff(t))[0] + 1, len(t)]).max()
        foot = (t[: max(len(t) // 5, 1)] == 2).mean()
        miss = foot + 3 * abs((t == 2).mean() - 0.28) + max(run - 45, 0) / 30
        best = min(best, (miss, off))
    return best[1]


def corners(v, t):
    """The normal of each corner: soft over the rock, hard at its real edges."""
    face = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    unit = face / (np.linalg.norm(face, axis=1, keepdims=True) + 1e-9)
    _, spot = np.unique(np.round(v, 1), axis=0, return_inverse=True)
    at = spot.ravel()[t].ravel()
    who = np.repeat(np.arange(len(t)), 3)
    order = np.argsort(at, kind="stable")
    ends = np.r_[np.nonzero(np.diff(at[order], prepend=-1))[0], len(at)]
    out = np.empty((len(at), 3))
    for a, b in zip(ends[:-1], ends[1:]):
        i = order[a:b]
        near = unit[who[i]] @ unit[who[i]].T > CREASE
        out[i] = near @ face[who[i]]
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9
    return out.reshape(-1, 3, 3), face


def drawn(size, t, uv, *values):
    """Each value of the corners for each point of the picture, rows from the bottom, and which triangle is there."""
    from numba import njit

    @njit(cache=True)
    def fill(q, who, share):
        n = who.shape[0]
        for k in range(len(q)):
            a, b, c = q[k]
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            e = 0.75 / max(1.0, abs(det) ** 0.5)
            x0, x1 = max(int(min(a[0], b[0], c[0])) - 1, 0), min(int(max(a[0], b[0], c[0])) + 2, n)
            y0, y1 = max(int(min(a[1], b[1], c[1])) - 1, 0), min(int(max(a[1], b[1], c[1])) + 2, n)
            for y in range(y0, y1):
                for x in range(x0, x1):
                    px, py = x + 0.5 - a[0], y + 0.5 - a[1]
                    s = (px * (c[1] - a[1]) - py * (c[0] - a[0])) / det
                    u = (py * (b[0] - a[0]) - px * (b[1] - a[1])) / det
                    if s >= -e and u >= -e and s + u <= 1 + e:
                        who[y, x] = k
                        share[y, x, 0], share[y, x, 1], share[y, x, 2] = 1 - s - u, s, u

    who, share = np.full((size, size), -1, "i4"), np.zeros((size, size, 3), "f4")
    fill(uv.astype("f8") * size, who, share)
    on = who >= 0
    return who, on, [np.einsum("ij,ijk->ik", share[on], value[who[on]]).astype("f4") for value in values]


def shaded(v, t, uv, floor, size, reach):
    """How open to the sky each point is, from Blender."""
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    m = bpy.data.meshes.new("m")
    m.from_pydata(v.tolist(), [], t.tolist())
    m.uv_layers.new(name="u").data.foreach_set("uv", uv.reshape(-1).astype("f4"))
    o = bpy.data.objects.new("m", m)
    s.collection.objects.link(o)
    g = bpy.data.meshes.new("g")
    b = 4000
    g.from_pydata([(-b, -b, floor), (b, -b, floor), (b, b, floor), (-b, b, floor)], [], [(0, 1, 2, 3)])
    s.collection.objects.link(bpy.data.objects.new("g", g))
    mat = bpy.data.materials.new("m")
    mat.use_nodes = True
    m.materials.append(mat)
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising = 32, False
    s.render.threads_mode, s.render.threads = "FIXED", 1
    s.world = bpy.data.worlds.new("w")
    s.world.light_settings.distance = reach
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    i = bpy.data.images.new("ao", size, size, float_buffer=True)
    node.image = i
    mat.node_tree.nodes.active = node
    bpy.ops.object.bake(type="AO", margin=4)
    a = np.empty(size * size * 4, "f4")
    i.pixels.foreach_get(a)
    return a.reshape(size, size, 4)[..., 0]


def carved(v, t, uv, region):
    """A boulder with four times the triangles, and ledges and hollows in them. The largest are 420 studs wide, and 3,000 triangles showed as flat
    facets there. A corner moves by its place alone, so the seams stay shut."""
    from looks import vnoise

    edges = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    pairs, at = np.unique(np.sort(edges, 1), axis=0, return_inverse=True)
    ab, bc, ca = at.reshape(3, -1) + len(v)
    v = np.concatenate([v, v[pairs].mean(1)])
    a, b, c = t.T
    t = np.concatenate([np.stack(q, 1) for q in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    A, B, C = uv.transpose(1, 0, 2)
    AB, BC, CA = (A + B) / 2, (B + C) / 2, (C + A) / 2
    uv = np.concatenate([np.stack(q, 1) for q in ((A, AB, CA), (AB, B, BC), (CA, BC, C), (AB, BC, CA))])
    _, spot = np.unique(np.round(v, 1), axis=0, return_inverse=True)
    spot, face = spot.ravel(), np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    normal = np.zeros((spot.max() + 1, 3))
    for i in range(3):
        np.add.at(normal, spot[t[:, i]], face)
    normal = (normal / (np.linalg.norm(normal, axis=1, keepdims=True) + 1e-9))[spot]
    p = np.round(v, 1).astype("f4")
    # Ledges: each layer stands out or lies back, and wears off toward its top. Then dents of two sizes.
    z = p[:, 2] + 9 * vnoise(p, 90, 90, 90, 71)
    ends = np.cumsum(np.random.default_rng(5).uniform(14, 34, 60)) - 500
    layer = np.searchsorted(ends, z)
    out = np.random.default_rng(6).uniform(-6, 6, 61)[layer] + 7 * vnoise(p, 60, 60, 38, 72) + 1.5 * vnoise(p, 22, 22, 16, 73)
    side = np.clip(1.2 - np.abs(normal[:, 2]), 0.25, 1)
    return dict(v=v + normal * (out * side)[:, None], t=t, uv=uv, region=np.tile(region, 4))


def one(job):
    name, look, painted, tables, out = job
    from looks import BASE, enc, hx, rock_paint, vnoise
    from PIL import Image
    from scipy import ndimage as nd

    k = {**BASE, **look}
    z = np.load(f"{painted}/{name}.npz")
    size, floor = about(name, tables)
    if name.startswith("Boulder"):
        z = carved(*[z[key] for key in ("v", "t", "uv", "region")])
    v, t, uv, region = z["v"] * size, z["t"], z["uv"], z["region"]
    n = 2048 if name.startswith(LARGE) else 1024 if not name.startswith("CliffBlock") else 512
    normal, face = corners(v, t)
    turn = np.zeros((region.max() + 1, 3))
    np.add.at(turn, region, face)
    turn /= np.linalg.norm(turn, axis=1, keepdims=True) + 1e-9
    # the ways across and up in the picture, as paint.py laid each plane
    flat = np.abs(turn[:, 2]) > 0.9
    across = np.where(flat[:, None], np.array([1.0, 0, 0]), np.cross([0, 0, 1.0], turn))
    across -= turn * (across * turn).sum(1, keepdims=True)
    across /= np.linalg.norm(across, axis=1, keepdims=True) + 1e-9
    upward = np.cross(turn, across)
    who, on, (p, nn) = drawn(n, t, uv, v[t], normal)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    q = uv.astype("f8") * n
    u, w = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    area = np.abs(u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]).sum()
    texel = float(np.sqrt(np.linalg.norm(face, axis=1).sum() / area))
    f = np.full(len(p), max(texel, 0.35), "f4")
    ones = np.ones(len(p), "f4")
    sand = hx(k["sand"]) * (1 + 0.06 * vnoise(p, 34, 34, 34, 3) + 0.05 * vnoise(p, 5, 5, 5, 4))[:, None]

    up = np.array([0, 0, layers(name, v[:, 2].min(), v[:, 2].max(), k.get("seed", 4))], "f4")

    def at(p):
        return rock_paint(k, p + up, f, nn, sand.copy(), np.maximum(p[:, 2] - floor, 0), np.zeros(len(p), "f4"), ones)

    color, high = at(p)
    step = max(texel, 0.5)
    slopes = []
    for way in (across, upward):
        d = way[region[who[on]]].astype("f4")
        d -= nn * (d * nn).sum(1, keepdims=True)
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        slopes.append((at(p + d * step)[1] - high) / step * k["relief"] * (0.5 if name.startswith("Boulder") else 1))
    a, b = slopes
    much = 1 / np.sqrt(1 + a * a + b * b)
    bumps = np.stack([-a * much, -b * much, np.ones_like(a)], 1)
    bumps /= np.linalg.norm(bumps, axis=1, keepdims=True)
    half = shaded(v, t, uv, floor, n // 2, 60 * min(1, size * 1.5))
    weight = nd.gaussian_filter((on[::2, ::2]).astype("f4"), 1.2)
    half = nd.gaussian_filter(half * on[::2, ::2], 1.2) / np.maximum(weight, 1e-3)
    light = 1 - SHADE * (1 - np.clip(np.kron(half, np.ones((2, 2), "f4"))[on] * 1.08, 0, 1))
    color = np.clip(color * light[:, None], 0, 1)
    pictures = [np.zeros((n, n, 3), "f4"), np.zeros((n, n, 3), "f4")]
    pictures[0][on], pictures[1][on] = enc(color), bumps * 0.5 + 0.5
    _, (iy, ix) = nd.distance_transform_edt(~on, return_indices=True)
    for picture, end in zip(pictures, ("", "-normal")):
        Image.fromarray(np.uint8(picture[iy, ix][::-1] * 255 + 0.5)).save(f"{out}/{name}{end}.png")
    np.savez(f"{out}/{name}.npz", v=z["v"], t=t, uv=uv, n=normal.astype("f4"), region=region)
    return f"{name} {n} {texel:.2f} studs a point, mean {color.mean(0).round(3).tolist()}"


if __name__ == "__main__":
    from round2 import look2

    look_, painted, tables, out, *names = sys.argv[1:]
    look = look2(json.load(open(look_)))
    tables = [json.load(open(t.replace(".npz", ".json"))) for t in tables.split(",")]
    os.makedirs(out, exist_ok=True)
    names = names or [f.stem for f in sorted(pathlib.Path(painted).glob("*.npz"))]
    names.sort(key=lambda n: not n.startswith(LARGE))
    with Pool(4, maxtasksperchild=3) as pool:
        for line in pool.imap_unordered(one, [(n, look, painted, tables, out) for n in names], chunksize=1):
            print(line, flush=True)
