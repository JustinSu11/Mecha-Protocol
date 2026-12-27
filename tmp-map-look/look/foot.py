import bpy, os, numpy as np, sys

G = os.environ.get("LOOK_WORK", "/home/user/work") + "/look/g720/"
from scipy import ndimage as nd

bpy.ops.wm.open_mainfile(filepath=G + "dry_dock.blend")
z = np.load(G + "dry_dock-kinds.npz")
H = z["high"]
n = 1600
R = 8000.0
low = nd.zoom(H, n / H.shape[0], order=1)
F = np.zeros((n, n), bool)
big = np.zeros((n, n), "f4")
names = {"landmark", "loose", "bed", "rock", "top"}
cache = {}
c = 0
dg = bpy.context.evaluated_depsgraph_get()
for inst in dg.object_instances:
    o = inst.object
    if o.type != "MESH":
        continue
    k = o.data.name
    if k not in cache:
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        ok = [i for i, m in enumerate(mats) if m in names]
        if not ok:
            cache[k] = None
        else:
            v = np.empty(len(me.vertices) * 3, "f4")
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            mi = np.empty(len(me.polygons), "i4")
            me.polygons.foreach_get("material_index", mi)
            ls = np.empty(len(me.polygons), "i4")
            me.polygons.foreach_get("loop_start", ls)
            lt = np.empty(len(me.polygons), "i4")
            me.polygons.foreach_get("loop_total", lt)
            vi = np.empty(len(me.loops), "i4")
            me.loops.foreach_get("vertex_index", vi)
            sel = np.isin(mi, ok)
            f = [vi[a : a + 3] for a in ls[sel]]
            f = np.array(f)
            u = np.unique(f)
            cen = v[f].mean(1)
            cache[k] = np.r_[v[u], cen, (v[f[:, 0]] + v[f[:, 1]]) / 2, (v[f[:, 1]] + v[f[:, 2]]) / 2]
    p = cache[k]
    if p is None:
        continue
    M = np.array(inst.matrix_world)
    q = (p @ M[:3, :3].T + M[:3, 3]) * 2.5
    i = ((q[:, 0] + R) / (2 * R) * n).astype(int)
    j = ((q[:, 1] + R) / (2 * R) * n).astype(int)
    g = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    q, i, j = q[g], i[g], j[g]
    near = (q[:, 2] < low[j, i] + 30) & (q[:, 2] > low[j, i] - 60)
    F[j[near], i[near]] = 1
    c += 1
    np.maximum.at(big, (j, i), q[:, 2] - low[j, i])
F = nd.binary_closing(F, iterations=2)
lab, m = nd.label(F)
F &= nd.maximum(big, lab, np.arange(m + 1))[lab] > 25
np.savez_compressed(G + "dry_dock-foot.npz", far=(nd.distance_transform_edt(~F) * 2 * R / n).astype("f4"))
print(c, "rocks", F.mean().round(4))
