"""Paints one model by hand: the paint comes from the model's own planes, edges, corners and shadows, not from a picture that tiles.
handpaint.py <rock|tank> <out folder> [size]. Writes <kind>.npz (corners, triangles, places in the picture) and <kind>.png."""
import heapq, math, os, sys, time
import numpy as np
from scipy import ndimage
import json
# paint.py <model> <out> <size> <colors.json> <rocks.npz>: one of the maps' rocks in that map's colors
NAME, OUT, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); LOOK = json.load(open(sys.argv[4])); SHAPES = np.load(sys.argv[5]); ABOUT = json.load(open(sys.argv[5].replace(".npz", ".json")))[NAME]
KIND = "rock"; STONE = NAME.startswith("CliffBlock"); FACE = NAME.startswith("Face")
# how deep each piece of a cliff stands in the ground, in the middle over three maps
DEEP = {"FaceSteps": 50, "FaceTall": 50, "FaceWide": 45, "FaceSplit": 36, "FaceLow": 28, "FaceLedge": 8, "FaceBank": 8}
# how large it stands on the maps, so that a brush stroke has the same size on every rock
SIZE = ABOUT.get("size") or (0.2 if STONE else 0.45 if NAME.startswith("Boulder") else 1.0); FLOOR = (-99.0 if STONE else DEEP.get(NAME, 8.0)) * SIZE
for p in ("models/map/arenas", "models/map", "models/kit"): sys.path.insert(0, "/tmp/wt14/" + p)
os.environ["ARENAS_OUT"] = "/tmp/arenas14"; sys.argv = ["x"]
import bpy
T0 = time.time(); say = lambda *a: print(f"{time.time() - T0:5.1f}s", *a, flush=True)
pick = np.random.default_rng(7)
hexed = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
G = 2.5

def stone():
    """A broken stone: a ball cut by a few planes."""
    import bmesh
    r = np.random.default_rng(int(NAME[5:]) + 60); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=1)
    p = np.array([v.co for v in b.verts]); f = [[v.index for v in q.verts] for q in b.faces]
    for _ in range(11):
        n = r.normal(size=3); n /= np.linalg.norm(n); d = r.uniform(0.45, 0.8); over = np.maximum(p @ n - d, 0); p -= over[:, None] * n
    return p * np.array([26, 19, 17]) * r.uniform(0.85, 1.15, 3) + np.array([0, 0, 13.0]), f, np.full(len(f), 0), [hexed("#b28763")]

def rock():
    """The shape with all its layers as one, and where its pale and its dark layers lie: a share for each stud of height."""
    v, f = SHAPES[NAME + ".v"].astype(float) * SIZE, SHAPES[NAME + ".f"]; at = 0; z = v[f][:, :, 2]; big = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    global LAYERS; LAYERS = {}; steps = np.arange(v[:, 2].min() - 5, v[:, 2].max() + 6, 1.0); parts = {}
    for name, _, paint, count, *_ in ABOUT["parts"]: parts.setdefault(paint, []).extend(range(at, at + count)); at += count
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); wall = np.abs(n[:, 2]) < 0.6 * big; total = lambda i: np.histogram(z[i].mean(1), np.r_[steps, steps[-1] + 1], weights=big[i])[0] + 0.0
    every = ndimage.gaussian_filter1d(total(np.nonzero(wall)[0]), 2.0) + 1e-6
    for paint in ("band", "low"):
        i = np.array(parts.get(paint, []), int); i = i[wall[i]] if len(i) else i
        LAYERS[paint] = (steps + 0.5, np.clip((ndimage.gaussian_filter1d(total(i), 2.0) / every - 0.3) / 0.25, 0, 1) if len(i) else steps * 0)
    return v, f.tolist(), np.full(len(f), 0), [hexed(LOOK["rock"])]

WALL = 0
def tank():
    import draw, props; props.runs = props.grimed = props.patches = lambda *a, **k: None
    w = draw.Wreck("tank", 3); props.tank(w); v, f, k, colors, names = [], [], [], [], []
    for (paint, cut), (points, faces, _, _) in w.meshes.items():
        name = "old_teal" if paint == "any" else paint
        if name not in names: names.append(name); colors.append(hexed(draw.PAINT[name]))
        base = len(v); v += [tuple(q) for q in points]; f += [[base + i for i in face] for face in faces]; k += [names.index(name)] * len(faces)
    global WALL; WALL = names.index("old_teal")
    return np.array(v, float) * G, f, np.array(k), colors

V, F, KINDS, COLORS = rock()
# corners that lie on each other are one, or no edge has two sides
_, first, back = np.unique(np.round(V, 1), axis=0, return_index=True, return_inverse=True); V = V[first]; back = back.ravel()
clean = [(list(dict.fromkeys(int(back[i]) for i in f)), k) for f, k in zip(F, KINDS)]; clean = [(f, k) for f, k in clean if len(f) > 2]
# what lies deep in the ground gets no paint
F, KINDS = [f for f, _ in clean], np.array([k for _, k in clean])
def normal(f):
    p = V[f]; n = np.zeros(3)
    for i in range(1, len(f) - 1): n += np.cross(p[i] - p[0], p[i + 1] - p[0]) / 2
    return n
FN = np.array([normal(f) for f in F]); AREA = np.linalg.norm(FN, axis=1) + 1e-9; FN /= AREA[:, None]
say(KIND, len(V), "corners", len(F), "faces, size", np.ptp(V, axis=0).round())

# ---- the planes: faces that look nearly the same way become one plane, the way a painter sees a rock
sides = {}
for i, f in enumerate(F):
    for a, b in zip(f, f[1:] + f[:1]): sides.setdefault((min(a, b), max(a, b)), []).append(i)
ROCK = KIND == "rock"; MOST = 14.0 if STONE else 260.0 if ROCK else 3.0; TURN = 0.95 if ROCK else 0.55
parent = list(range(len(F)))
def root(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
mean, area, near = FN * AREA[:, None], AREA.copy(), [set() for _ in F]
for s in sides.values():
    for a in s:
        for b in s:
            if a != b and KINDS[a] == KINDS[b]: near[a].add(b)
def cost(a, b):
    na, nb = mean[a] / area[a], mean[b] / area[b]; d = np.linalg.norm(na / (np.linalg.norm(na) + 1e-9) - nb / (np.linalg.norm(nb) + 1e-9))
    return (area[a] * area[b] / (area[a] + area[b])) * d * d if d < TURN else 1e9
heap = [(cost(a, b), a, b, 0, 0) for a in range(len(F)) for b in near[a] if a < b]; heapq.heapify(heap); stamp = [0] * len(F)
while heap:
    c, a, b, sa, sb = heapq.heappop(heap)
    if c > MOST: break
    if parent[a] != a or parent[b] != b or stamp[a] != sa or stamp[b] != sb: continue
    parent[b] = a; mean[a] += mean[b]; area[a] += area[b]; stamp[a] += 1; near[a] |= near[b]; near[a] = {root(q) for q in near[a]} - {a}
    for q in near[a]:
        c = cost(a, q)
        if c < MOST: heapq.heappush(heap, (c, a, q, stamp[a], stamp[q]))
LEAST = 6.0 if STONE else 170.0 if ROCK else 0.0
for _ in range(6 if ROCK else 0):
    here = np.array([root(i) for i in range(len(F))]); shared = {}
    for (a, b), q in sides.items():
        for i in q:
            for j in q:
                if here[i] != here[j]: shared.setdefault(here[i], {}).setdefault(here[j], 0.0); shared[here[i]][here[j]] += float(np.linalg.norm(V[a] - V[b]))
    small = [i for i in shared if area[i] < LEAST]
    if not small: break
    for i in sorted(small, key=lambda i: area[i]):
        a = root(i); fits = [(shared[i][j] * (1.2 + (mean[root(j)] / area[root(j)]) @ (mean[a] / area[a])), root(j)) for j in shared[i] if root(j) != a]
        if area[a] < LEAST and fits: b = max(fits)[1]; parent[a] = b; mean[b] += mean[a]; area[b] += area[a]
roots = np.array([root(i) for i in range(len(F))]); ids, REGION = np.unique(roots, return_inverse=True); COUNT = len(ids)
RN = np.array([mean[i] for i in ids]); RN /= np.linalg.norm(RN, axis=1, keepdims=True) + 1e-9; RA = np.array([area[i] for i in ids])
say(COUNT, "planes, the largest", np.sort(RA)[-4:].round())

# ---- the picture: each plane lies upright in it, level lines level, so a stroke's way in the picture is its way on the rock
up = np.array([0, 0, 1.0]); flat = np.abs(RN[:, 2]) > 0.9
across = np.where(flat[:, None], np.array([1.0, 0, 0]), np.cross(up, RN)); across -= RN * (across * RN).sum(1, keepdims=True); across /= np.linalg.norm(across, axis=1, keepdims=True) + 1e-9
upward = np.cross(RN, across)
spots, boxes = [], []
for r in range(COUNT):
    faces = np.nonzero(REGION == r)[0]; corners = np.unique(np.concatenate([F[i] for i in faces])); p = V[corners]
    uv = np.c_[p @ across[r], p @ upward[r]]; low = uv.min(0); spots.append(dict(zip(corners.tolist(), uv - low))); boxes.append(np.ptp(uv, axis=0))
boxes = np.array(boxes); order = np.argsort(-boxes[:, 1])
def shelves(scale, gap=6):
    x = y = gap; row = 0; at = np.zeros((COUNT, 2))
    for r in order:
        w, h = np.ceil(boxes[r] * scale) + gap
        if x + w > N: x = gap; y += row; row = 0
        at[r] = x, y; x += w; row = max(row, h)
        if x > N + w or w > N: return None
    return at if y + row < N else None
low, high = 0.05, 60.0
for _ in range(26):
    mid = (low + high) / 2; low, high = (mid, high) if shelves(mid) is not None else (low, mid)
SCALE = low; AT = shelves(SCALE); say("pixels in a stud", round(SCALE, 2), "filled", round(float((boxes.prod(1) * SCALE ** 2).sum() / N ** 2), 2))

tri, tuv, treg, tkind = [], [], [], []
for i, f in enumerate(F):
    r = REGION[i]; q = [AT[r] + spots[r][c] * SCALE for c in f]
    for k in range(1, len(f) - 1): tri.append((f[0], f[k], f[k + 1])); tuv.append((q[0], q[k], q[k + 1])); treg.append(r); tkind.append(KINDS[i])
tri, tuv, treg, tkind = np.array(tri), np.array(tuv), np.array(treg), np.array(tkind)
VN = np.zeros_like(V)
for k in range(3): np.add.at(VN, tri[:, k], np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]))
VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-9
rid = np.full((N, N), -1, np.int32); pos = np.zeros((N, N, 3), "f4"); nor = np.zeros((N, N, 3), "f4"); kind = np.zeros((N, N), np.int16)
for t, q, r, k in zip(tri, tuv, treg, tkind):
    x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, N)
    yy, xx = np.mgrid[y0:y1, x0:x1]; a, b, c = q; det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
    if abs(det) < 1e-9: continue
    px, py = xx + 0.5 - a[0], yy + 0.5 - a[1]; s = (px * (c[1] - a[1]) - py * (c[0] - a[0])) / det; u = (py * (b[0] - a[0]) - px * (b[1] - a[1])) / det
    e = 0.75 / max(1.0, abs(det) ** 0.5); inside = (s >= -e) & (u >= -e) & (s + u <= 1 + e)
    if not inside.any(): continue
    s, u, yy, xx = s[inside], u[inside], yy[inside], xx[inside]; w = np.c_[1 - s - u, s, u]
    rid[yy, xx] = r; pos[yy, xx] = w @ V[t]; nor[yy, xx] = w @ VN[t]; kind[yy, xx] = k
ON = rid >= 0; say("drawn into the picture", round(float(ON.mean()), 2))

# ---- the light a painter thinks of: from above, with the real shadows under real ledges, and the dirt in real corners
def baked():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; m = bpy.data.meshes.new("m"); m.from_pydata(V.tolist(), [], tri.tolist())
    m.uv_layers.new(name="u").data.foreach_set("uv", (tuv / N).reshape(-1).astype("f4")); m.polygons.foreach_set("use_smooth", [not ROCK] * len(tri)); o = bpy.data.objects.new("m", m); s.collection.objects.link(o)
    g = bpy.data.meshes.new("g"); z = FLOOR; b = 4000; g.from_pydata([(-b, -b, z), (b, -b, z), (b, b, z), (-b, b, z)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new("g", g))
    mat = bpy.data.materials.new("m"); mat.use_nodes = True; m.materials.append(mat); node = mat.node_tree.nodes.new("ShaderNodeTexImage"); half = N // 2
    s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = False; s.cycles.max_bounces = 1; s.world = bpy.data.worlds.new("w"); s.world.light_settings.distance = 26 if ROCK else 9
    l = bpy.data.lights.new("s", "SUN"); l.energy = 3; l.angle = math.radians(70); q = bpy.data.objects.new("s", l); q.rotation_euler = (math.radians(24), 0, 0); s.collection.objects.link(q)
    o.select_set(True); bpy.context.view_layer.objects.active = o; out = []
    for what in ("AO", "DIFFUSE"):
        i = bpy.data.images.new(what, half, half, float_buffer=True); node.image = i; mat.node_tree.nodes.active = node
        bpy.ops.object.bake(type=what, margin=4, **({} if what == "AO" else dict(pass_filter={"DIRECT"})))
        a = np.empty(half * half * 4, "f4"); i.pixels.foreach_get(a); out.append(np.kron(a.reshape(half, half, 4)[..., 0], np.ones((2, 2), "f4"))); say("baked", what)
    return out
AO, TOP = baked()

def noise(p, size, seed, waves=14):
    """Soft noise in the space around the model, so it runs over an edge instead of stopping at it."""
    r = np.random.default_rng(seed); out = np.zeros(p.shape[:-1], "f4")
    for _ in range(waves):
        d = r.normal(size=3); d *= r.uniform(0.6, 1.7) / np.linalg.norm(d) * 2 * np.pi / size; out += np.sin(p @ d.astype("f4") + r.uniform(0, 6.28))
    return out / np.sqrt(waves / 2)
def soft(a, s):
    """Blurs inside of a plane only."""
    w = ndimage.gaussian_filter(ON.astype("f4"), s); return np.where(ON, ndimage.gaussian_filter(np.where(ON, a, 0).astype("f4"), s) / np.maximum(w, 1e-3), 0)
ease = lambda t: (lambda x: x * x * (3 - 2 * x))(np.clip(t, 0, 1))
AO, TOP = soft(AO, 2.0), soft(TOP, 2.0); a, b = np.percentile(TOP[ON], [3, 97]); TOP = np.clip((TOP - a) / (b - a), 0, 1)
HIGH = V[:, 2].max(); h = np.clip((pos[..., 2] - FLOOR) / (HIGH - FLOOR), 0, 1)

# ---- real edges: where two planes meet. Those that stick out catch light, those that go in are dark
hard_out, hard_in, longs = [], [], {}
for (a, b), s in sides.items():
    if len(s) < 2 or a == b: continue
    i, j = s[0], s[1]
    if ROCK and REGION[i] == REGION[j]: continue
    ni, nj = (RN[REGION[i]], RN[REGION[j]]) if ROCK else (FN[i], FN[j]); turn = math.degrees(math.acos(float(np.clip(ni @ nj, -1, 1)))); turn = min(turn, 1.7 * math.degrees(math.acos(float(np.clip(FN[i] @ FN[j], -1, 1))))) if ROCK else turn
    up2 = float((ni + nj)[2])
    if turn < (17 if ROCK and up2 > 0.75 else 27): continue
    ci, cj = V[F[i]].mean(0), V[F[j]].mean(0); sticks = (cj - ci) @ (ni - nj) < 0; strong = min(1.0, max(0.0, (turn - 26) / 38, (turn - 14) / 34 if up2 > 0.75 else 0) if ROCK else (turn - 20) / 45)
    for q in (i, j):
        r = REGION[q]; line = (AT[r] + spots[r][a] * SCALE, AT[r] + spots[r][b] * SCALE, strong, max(0.0, float((ni + nj)[2])))
        key = (min(REGION[i], REGION[j]), max(REGION[i], REGION[j]), sticks); longs[key] = longs.get(key, 0) + np.linalg.norm(V[a] - V[b]) / 2; (hard_out if sticks else hard_in).append((line, key))
def far_from(lines):
    """For each point of the picture how far, in studs, the next such edge of its own plane is, and how strong it is."""
    seed = np.ones((N, N), bool); power = np.zeros((N, N), "f4")
    for p, q, strong, up_ in lines:
        n = int(np.hypot(*(q - p))) + 2; t = np.linspace(0, 1, n)[:, None]; xy = np.clip((p + (q - p) * t).astype(int), 0, N - 1); seed[xy[:, 1], xy[:, 0]] = False
        power[xy[:, 1], xy[:, 0]] = np.maximum(power[xy[:, 1], xy[:, 0]], strong * (0.55 + 0.45 * min(1, up_)))
    if not lines: return np.full((N, N), 1e3, "f4"), power
    d, (iy, ix) = ndimage.distance_transform_edt(seed, return_indices=True); return (d / SCALE).astype("f4"), power[iy, ix]
def whole(lines):
    """A short bit of edge that doesn't belong to a long one gets little light, or it reads as a stray pen stroke."""
    return [(p, q, k * (min(1, longs[key] / 60) ** 1.5 if ROCK and not STONE else 1), u) for (p, q, k, u), key in lines]
hard_out, hard_in = whole(hard_out), whole(hard_in); DOUT, POUT = far_from(hard_out); DIN, PIN = far_from(hard_in); say(len(hard_out) // 2, "edges that stick out,", len(hard_in) // 2, "that go in")

# ---- light and dark, from large to small
tone = pick.uniform(-0.085, 0.085, COUNT)[rid] if ROCK else 0
span = np.zeros((N, N), "f4"); yy = np.arange(N)[:, None]; span = (yy - AT[rid, 1]) / np.maximum(boxes[rid, 1] * SCALE, 1)  # 0 at a plane's lower edge, 1 at its upper
value = (0.50 if ROCK else 0.60) + (0.30 if STONE else 0.42) * (TOP - 0.5) + tone + (0.075 * np.interp(pos[..., 2] + 5 * noise(pos, 60, 33), np.arange(-20, HIGH + 60, 34.0), np.random.default_rng(12).uniform(-1, 1, len(np.arange(-20, HIGH + 60, 34.0)))).astype("f4") if ROCK and not STONE else 0) + ((0.20 if STONE else 0.10) * np.clip(RN[rid][..., 2], -0.6, 1) if ROCK else 0) + 0.15 * (ease(h * 1.15) - 0.5) + (0.12 if ROCK else 0.05) * (span - 0.5) - 0.42 * (1 - np.clip(AO * 1.12, 0, 1)) + (0.03 if ROCK else 0.015) * noise(pos, 120 if ROCK else 40, 1)
over = np.maximum(pos[..., 2] - FLOOR, 0); value = value - (0.05 * np.exp(-over / 42) if ROCK and not STONE else 0); value += (0.58 - value) * (0.15 if ROCK and not STONE else 0.45) * np.exp(-over / (5 if STONE else 26 if ROCK else 5)); value = np.where(ON, np.clip(value, 0.22 if STONE else 0.02, 0.98), 0.5).astype("f4")
SHADES = np.array([(0.24, 0.17, 0.29), (0.43, 0.355, 0.41), (0.60, 0.545, 0.54), (0.76, 0.71, 0.67), (0.91, 0.85, 0.75), (1.0, 0.96, 0.84)])
def ramp(t):
    t = np.clip(t, 0, 1) * (len(SHADES) - 1); i = np.minimum(t.astype(int), len(SHADES) - 2); return SHADES[i] + (SHADES[i + 1] - SHADES[i]) * (t - i)[..., None]

# ---- the brush: each dab lies along its plane and stops at the plane's edge
picture = ramp(soft(value, 6 * SCALE if ROCK else 1.0 * SCALE)).astype("f4")
places = np.argwhere(ON); value = value if ROCK else soft(value, 3.5 * SCALE)
along = np.zeros(COUNT); broad = pick.uniform(0.6, 1.7, COUNT)
if ROCK:
    py_, px_ = np.nonzero(ON); q_ = rid[ON]; cnt = np.maximum(np.bincount(q_, minlength=COUNT), 1); mean = lambda a: np.bincount(q_, a, COUNT) / cnt; mx, my_ = mean(px_), mean(py_); dx, dy = px_ - mx[q_], py_ - my_[q_]
    along = 0.5 * np.arctan2(2 * mean(dx * dy), mean(dx * dx) - mean(dy * dy)); along = np.where(STONE, along, np.where(np.abs(np.sin(along)) > 0.62, np.pi / 2, 0) + np.clip(np.where(np.abs(np.sin(along)) > 0.62, along % np.pi - np.pi / 2, (along + np.pi / 2) % np.pi - np.pi / 2), -0.16, 0.16)) + pick.normal(0, 0.04, COUNT)  # on some planes the brush went down instead of along
def dabs(count, long, wide, jitter, cover):
    m = int(long * (1.7 if ROCK else 1.2)) + 2; gy, gx = np.mgrid[-m:m + 1, -m:m + 1].astype("f4"); hairs = ndimage.gaussian_filter1d(pick.normal(0, 1, (48, 2 * m + 1)), 1.2, axis=1)
    for k, (y, x) in enumerate(places[pick.integers(0, len(places), count)]):
        r = rid[y, x]; n = RN[r]; a = (along[r] if ROCK else 0.06 if abs(n[2]) > 0.6 else 1.55) + pick.normal(0, 0.09 if ROCK else 0.08); z = pick.uniform(0.35, 1.0) ** 1.3 * (broad[r] if ROCK else 1.2)
        if not ROCK and n[2] > 0.6: a = math.atan2(pos[y, x, 1], pos[y, x, 0])
        c, s = math.cos(a), math.sin(a); tip = 1 if k % 2 else -1; u = (gx * c + gy * s) / (long * z); v = ((gy * c - gx * s) / (wide * z) + 0.25 * u * u) * (1 + 0.55 * np.clip(u * tip, 0, 1.4) ** 2)
        y0, y1, x0, x1 = max(y - m, 0), min(y + m + 1, N), max(x - m, 0), min(x + m + 1, N); cut = (slice(y0 - y + m, y1 - y + m), slice(x0 - x + m, x1 - x + m)); u, v = u[cut], v[cut]
        hair = hairs[k % 48][np.clip((v * m * 0.55 + m).astype(int), 0, 2 * m)]
        mask = np.clip((1 - np.maximum(np.abs(u) ** 2.5, np.abs(v) ** 3)) * 4 + hair * 0.6, 0, 1) * (rid[y0:y1, x0:x1] == r) * cover * pick.uniform(0.6, 1)
        color = ramp(np.array(value[y, x] + pick.normal(0, jitter))) * (1 + pick.normal(0, 0.018, 3)); old = picture[y0:y1, x0:x1]; old += (color + hair[..., None] * 0.014 - old) * mask[..., None]
S = SCALE; full = ON.sum() / S ** 2  # studs the brush has to cover
for size, wide, times, jitter in ((22, 8, 2.4, 0.024), (9, 2.6, 0.6, 0.02)) if STONE else ((84, 26, 2.6, 0.018), (44, 8, 0.45, 0.012)) if ROCK else ((22, 5, 2.2, 0.014), (12, 2.6, 1.4, 0.012)):
    count = int(full * times / (size * wide * 0.55 * 2)); dabs(min(count, 60000), size * S / 2, wide * S / 2, jitter, 0.85); say(min(count, 60000), "dabs of", size, "studs")

# ---- cracks start at a corner of the rock and run along or down its plane, then fade
def crack(start, goal, r, wide):
    """From a corner of a plane toward its other side: straight pieces with a few kinks, widest where it starts."""
    way = goal - start; long = np.hypot(*way); side = np.array([-way[1], way[0]]) / (long + 1e-9); knots = np.linspace(0, 1, 8) + np.r_[0, pick.uniform(-0.05, 0.05, 6), 0]; bends = np.r_[0, pick.uniform(-0.085, 0.085, 6), pick.uniform(-0.04, 0.04)] * long; swell = np.r_[1, pick.uniform(0.45, 1.25, 7)]
    for t in np.arange(0, 1, 0.7 / max(long, 1)):
        px, py = start + way * t + side * np.interp(t, knots, bends); ix, iy = int(px), int(py)
        if not (0 <= ix < N and 0 <= iy < N): return
        if rid[iy, ix] != r:
            if t < 0.06: continue
            return
        w = max(0.3, wide * S * (1 - t) ** 1.2 * np.interp(t, knots, swell) * (1 + 0.5 * max(0, 1 - t / 0.07))); q = int(w) + 2; ya, yb, xa, xb = max(iy - q, 0), min(iy + q + 1, N), max(ix - q, 0), min(ix + q + 1, N)
        LINES[ya:yb, xa:xb] = np.maximum(LINES[ya:yb, xa:xb], np.clip(w + 0.5 - np.hypot(np.arange(ya, yb)[:, None] + 0.5 - py, np.arange(xa, xb)[None] + 0.5 - px), 0, 1))
CRACKS = 0.0  # painted cracks looked stuck on to every critic: the gaps of the model itself do it better
LINES = np.zeros((N, N), "f4"); same = np.ones((N, N), bool); same[:, 1:] &= rid[:, 1:] == rid[:, :-1]; same[1:] &= rid[1:] == rid[:-1]; EDGES = ndimage.distance_transform_edt(same & ON)
if ROCK and not STONE:
    meet = {}
    for i, f in enumerate(F):
        for c in f: meet.setdefault(c, set()).add(REGION[i])
    for r in np.nonzero(RA > 1500)[0]:
        corners = [c for c, q in meet.items() if r in q and len(q) >= 3]
        inside = rid == r
        if len(corners) < 2 or h[inside].mean() < 0.16 or RA[r] < 2600 or CRACKS < pick.random(): continue
        for c in pick.choice(corners, 1, replace=False):
            start = AT[r] + spots[r][c] * SCALE; far_ends = sorted(corners, key=lambda e: -np.hypot(*(spots[r][e] - spots[r][c])))[: max(1, len(corners) // 2)]
            goal = AT[r] + spots[r][far_ends[pick.integers(len(far_ends))]] * SCALE; mid = ((start + goal) / 2).astype(int); room = EDGES[min(mid[1], N - 1), min(mid[0], N - 1)] / S
            if room < 7: continue  # it would only run along the plane's own edge
            far_ = 0.97; wide_ = pick.uniform(1.1, 2.3); crack(start, start + (goal - start) * far_, r, wide_)
            if wide_ > 1.5: fork = start + (goal - start) * pick.uniform(0.25, 0.45); turned = (goal - start) @ np.array([[0.77, 0.64], [-0.64, 0.77]]); crack(fork, fork + turned * pick.uniform(0.3, 0.6), r, wide_ * 0.55)
under = np.roll(LINES, -max(1, int(0.9 * S)), 0) * (rid == np.roll(rid, -max(1, int(0.9 * S)), 0))  # the lower lip of a crack catches light
rough = 0.5 + 0.5 * np.clip(noise(pos, 11 if STONE else 60 if ROCK else 12, 5) * 0.8, -1, 1)
lit = (0.25 + 0.75 * TOP) * (0.65 + 0.35 * ease(h / 0.3) if ROCK else 1); DOUT = soft(DOUT, 1.1 if N > 1500 else 0.7); wide = (0.35 + 1.5 * rough ** 2) * soft(POUT, 5) * (0.75 if STONE else 1.0 if ROCK else 0.32) * lit; seen_ = ease(0.55 + 0.75 * noise(pos, 30, 15)) if ROCK and not STONE else 1; wide = wide * (0.25 + 0.75 * seen_); edge = (0.35 + 0.65 * seen_) * np.clip((wide - DOUT) * SCALE + 0.5, 0, 1) * np.clip(wide * SCALE * 1.2, 0, 1)
glow = np.exp(-DOUT / (2.0 if STONE else 9.0 if ROCK else 1.6)) * POUT * 0.16
deep = np.exp(-(DIN / ((0.6 + 3.4 * rough ** 2) if ROCK else 0.35)) ** 1.3) * PIN * ((0.25 + 0.75 * rough) if ROCK else 1); pit = np.exp(-DIN / (9.0 if ROCK else 2.0)) * PIN * 0.45
lay = lambda mask, color: picture.__iadd__((np.array(color, "f4") - picture) * mask[..., None].astype("f4"))
lay(np.clip(glow * (0.4 + 0.6 * TOP), 0, 1), SHADES[4]); lay(np.clip(pit, 0, 1), SHADES[1]); lay(np.clip(LINES * 0.8, 0, 1), SHADES[0]); lay(np.clip((under - LINES) * 0.4, 0, 1), SHADES[4])
lay(np.clip(deep * (0.7 if ROCK else 0.85), 0, 1), (0.36, 0.25, 0.26) if ROCK else SHADES[0])
lay(np.clip(edge * (0.45 + 0.55 * TOP) * (0.95 if ROCK else 0.75), 0, 1), SHADES[5])
if not ROCK:  # the seams of the steel plates: each course of the wall has its own, set off against the one below
    turn_, course = np.arctan2(pos[..., 1], pos[..., 0]) / (2 * np.pi) * 9, np.digitize(pos[..., 2] / HIGH, (0.27, 0.51, 0.76)); far_ = np.hypot(pos[..., 0], pos[..., 1]); wall = (kind == WALL) & (np.abs(nor[..., 2]) < 0.5)
    off = np.abs((turn_ + course * 0.5 + 0.5) % 1 - 0.5) / 9 * 2 * np.pi * far_; lay(wall * ease(1.3 - off / 0.28) * 0.7, SHADES[1]); lay(wall * ease(1.5 - np.abs(off - 0.75) / 0.25) * 0.45, SHADES[5]); up_ = np.abs((pos[..., 2] / 1.9) % 1 - 0.5) * 1.9; dots = ease(1.4 - np.hypot(off - 1.5, up_) / 0.30) * wall; lay(np.roll(dots, -max(1, int(0.3 * S)), 0) * 0.7, SHADES[0]); lay(dots * 0.8, SHADES[5])
    drips = 0.5 * ease((noise(np.dstack([np.cos(turn_ * 2 * np.pi / 9) * far_, np.sin(turn_ * 2 * np.pi / 9) * far_, pos[..., 2] * 0.06]), 5, 31) - 0.5) * 1.6) * wall; lay(np.clip(drips * 0.45, 0, 1), SHADES[2])
say("edges and cracks")

# ---- color: the paint below the light and dark, warm and cool patches, and the ground that climbs up the foot and lies on top
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - 0.055)
base = lin(np.array(COLORS))[kind]; drift = noise(pos, 130 if ROCK else 40, 9)[..., None]; base = base * (1 + drift * np.array([0.10, 0.01, -0.09])); cool = np.exp(-np.maximum(pos[..., 2] - FLOOR, 0) / 55)[..., None] * (0.35 if ROCK and not STONE else 0); base = base * (1 - cool * np.array([0.16, 0.10, -0.06]))
wavy = pos[..., 2] + 2.2 * SIZE * noise(pos, 70 * SIZE, 83) + 0.7 * SIZE * noise(pos, 14 * SIZE, 84)
for paint in ("low", "band"):  # the layers of the rock, level, with the edge of a wide brush
    much = np.interp(wavy, *LAYERS[paint])[..., None] * 0.92; base = base * (1 - much) + lin(hexed(LOOK[paint])) * (1 + drift * np.array([0.06, 0.01, -0.06])) * much
COVER = np.zeros((N, N), "f4")
if LOOK.get("top") and ROCK:  # snow, moss or a meadow lies on what faces up and hangs over the edge in tongues
    high_ = np.full(COUNT, -1e9); np.maximum.at(high_, rid[ON], pos[..., 2][ON]); size_ = np.bincount(rid[ON], minlength=COUNT) / S ** 2; much = LOOK.get("cover", 1.0)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(V.tolist(), [list(map(int, q)) for q in tri]); OPEN = np.zeros(COUNT, "f4")  # nothing lies under an overhang: a ray goes up from the upper edge of each plane
    for r_ in range(COUNT):
        own = np.nonzero(treg == r_)[0]
        if not len(own): continue
        q = V[tri[own]].reshape(-1, 3); far_ = np.array([RN[r_][0], RN[r_][1], 0.0]); best = q[np.argsort(-q[:, 2])[:6]]; OPEN[r_] = np.mean([tree.ray_cast(p_ + far_ * 1.5 * SIZE + [0, 0, 2.0 * SIZE], (0, 0, 1), 60 * SIZE)[0] is None for p_ in best])
    OPEN = ease((OPEN - 0.35) / 0.3)
    lying = ease((RN[rid][..., 2] - 0.60 + 0.16 * noise(pos, 26 * SIZE, 91) - (1 - much) * 0.35) / 0.10 + 0.5); tongue = (10 + 11 * LOOK.get("drip", 1.0) * noise(pos * np.array([1, 1, 0.1], "f4"), 11 * SIZE / LOOK.get("drip", 1.0), 92) + 7 * noise(pos * np.array([1, 1, 0.1], "f4"), 34 * SIZE, 93)) * SIZE * much
    hang = ease((tongue - (high_[rid] - pos[..., 2])) / (2.2 * SIZE) + 0.5) * (RN[rid][..., 2] > -0.2) * ease((size_[rid] / SIZE ** 2 - 250) / 300) * OPEN[rid]; COVER = np.maximum(lying, hang * 0.96) * ease((pos[..., 2] - FLOOR) / (12 * SIZE)); strokes = 1 + LOOK.get("stroke", 0.10) * noise(pos * np.array([1, 1, 0.35], "f4"), 12 * SIZE, 94) + 0.03 * noise(pos, 4 * SIZE, 95); base += (lin(hexed(LOOK["top"])) * (1 + drift * np.array([0.05, 0.05, -0.04])) * strokes[..., None] - base) * COVER[..., None]
    step_ = max(1, int(3.2 * SIZE * S)); same = rid == np.roll(rid, -step_, 0); below = np.clip(soft(np.roll(COVER, -step_, 0) * same, 1.0) - COVER, 0, 1) * (RN[rid][..., 2] < 0.6); base *= (1 - 0.42 * below)[..., None]  # it is thick: a shadow lies under its edge, and the edge itself is lit
    rim_ = max(1, int(1.6 * SIZE * S)); lip = np.clip(COVER - np.roll(COVER, rim_, 0) * (rid == np.roll(rid, rim_, 0)), 0, 1) * COVER * (RN[rid][..., 2] < 0.6); base *= (1 + 0.22 * lip)[..., None]
    picture += (picture * 0.55 + 0.45 * picture[ON].mean(0) * 1.12 - picture) * (COVER * 0.8)[..., None]
EARTH = lin(hexed(LOOK["earth"])); over = np.maximum(pos[..., 2] - FLOOR, 0); foot = np.exp(-over / (3 if STONE else 15 if ROCK else 3.5)); lies = ease((RN[rid][..., 2] - 0.62) / 0.2) * (0.45 + 0.55 * np.exp(-over / 70) if not STONE else 0.5) if ROCK else ease((nor[..., 2] - 0.8) / 0.15)
flat_ = pos * np.array([1, 1, 0.12], 'f4'); ragged = noise(flat_, 9 if STONE else 42 if ROCK else 7, 51) + (0.10 if ROCK and not STONE else 0.45) * noise(flat_, 2.5 if STONE else 7 if ROCK else 1.8, 52); reach = (2.2 if STONE else 13 if ROCK else 2.6) * np.clip(1 + (0.2 if STONE else 0.75 if ROCK else 0.5) * ragged, 0.2, 2.3)
climb = ease((reach - over) / (3.0 if STONE else 4 if ROCK else 0.6) + 0.5); EARTH = EARTH * (1 + 0.16 * (lies * (1 - climb) if ROCK and not STONE else 0 * climb)[..., None] * np.array([0.9, 1.0, 1.35])); dust = (np.clip(np.maximum(climb * 0.6, lies * (0.5 if ROCK else 0.12)), 0, 1) * (1 - COVER))[..., None]; base = base * (1 - dust) + EARTH * dust
if not ROCK:  # bare metal and rust where things rub: along the edges that stick out, in patches
    around = np.arctan2(pos[..., 1], pos[..., 0]); far_ = np.hypot(pos[..., 0], pos[..., 1]); wall = (kind == WALL) & (np.abs(nor[..., 2]) < 0.5); hoops = np.array([0, 0.27, 0.51, 0.76, 0.93]) * HIGH; z_ = pos[..., 2]; rust = np.zeros((N, N), "f4"); wet = np.zeros((N, N), "f4")
    grain = 0.5 + 0.5 * np.clip(noise(pos, 0.9, 61), -1, 1); dirty = [(c, g) for c in range(4) for g in range(9) if pick.random() < (0.7 if 2 < g < 7 else 0.16) * (1.2 if c == 0 else 1)]
    for c, g in dirty:
        top, floor_ = hoops[c + 1] - 0.5, hoops[c] + 0.6; seam = (g + (c + 1) % 2 * 0.5) / 9 * 2 * np.pi
        for _ in range(pick.integers(4, 9)):
            at = seam + pick.choice([-1, 1]) * (1.5 + abs(pick.normal(0, 1.8))) / 29; z0 = top if pick.random() < 0.6 else floor_ + 1.9 * pick.integers(1, 4); long_ = min(pick.uniform(1.5, 7.5), z0 - floor_); w = pick.uniform(0.12, 0.45) * (2.4 if pick.random() < 0.22 else 1)
            d = np.abs((around - at + np.pi) % (2 * np.pi) - np.pi) * far_; t = (z0 - z_) / long_; inside = (t > -0.03) & (t < 1) & wall; run = ease((w * (1 - 0.75 * np.clip(t, 0, 1)) * (0.7 + 0.6 * grain) - d) / 0.22 + 0.5) * inside; rust = np.maximum(rust, run * (1 - 0.55 * np.clip(t, 0, 1)))
            wet = np.maximum(wet, ease(1 - d / (w * 3.2)) * ((t > 0) & (z_ > floor_) & wall) * np.exp(-np.clip(t, 0, 9) * 0.7) * 0.5)
        d = np.abs((around - seam + np.pi) % (2 * np.pi) - np.pi) * far_; rust = np.maximum(rust, ease(((0.5 + 1.3 * grain) * np.exp(-(d / 3.4) ** 2) - (top + 0.5 - z_)) / 0.4) * wall * (z_ < top + 0.5)); worse = c == 0; foot_ = (g + pick.uniform(0, 1)) / 9 * 2 * np.pi; d = np.abs((around - foot_ + np.pi) % (2 * np.pi) - np.pi) * far_; rust = np.maximum(rust, 0.8 * worse * ease(((1.2 + 2.2 * grain) * np.exp(-(d / 6.5) ** 2) - (z_ - floor_ + 0.6)) / 0.7) * wall * (z_ > floor_ - 0.6))
    chips = ease((0.75 - DOUT) / 0.3 + 0.5) * ease((noise(pos, 1.6, 62) - 0.25) * 2.2) * ease((noise(pos, 13, 63) - 0.45) * 2.5) * (POUT > 0.2) * (z_ < 0.97 * HIGH); rust = np.maximum(rust, chips * 0.85); gritty = ease((1.0 + 0.9 * grain - z_) / 0.5) * wall; rust = np.maximum(rust, gritty * 0.6)
    base += (lin(hexed("#9a5128")) - base) * np.clip(rust * 0.9, 0, 1)[..., None]; picture *= (1 - 0.16 * wet)[..., None]
    roof = (nor[..., 2] > 0.6) & (z_ > 0.8 * HIGH) & (kind == WALL); flow = ease(noise(np.dstack([np.cos(around) * 26, np.sin(around) * 26, 0 * around]).astype("f4"), 2.4, 71) * 0.9); out_ = np.clip(far_ / 27, 0, 1); sand = np.clip(ease((out_ - 0.62) / 0.3) * (0.45 + 0.4 * grain) + flow * 0.5 * ease(out_ * 1.4), 0, 0.8) * roof
    base += (EARTH - base) * sand[..., None] * 0.75; picture *= (1 - 0.14 * (flow * roof))[..., None]
picture += (np.array([0.68, 0.64, 0.59], "f4") - picture) * (climb * 0.35)[..., None]
final = np.clip(enc(np.clip(base * lin(picture) * 2.1, 0, 1)), 0, 1)
_, (iy, ix) = ndimage.distance_transform_edt(~ON, return_indices=True); final = final[iy, ix]
from PIL import Image
Image.fromarray((final[::-1] * 255 + 0.5).astype(np.uint8)).save(f"{OUT}/{NAME}.png"); Image.fromarray((np.clip(picture[iy, ix], 0, 1)[::-1] * 255).astype(np.uint8)).save(f"{OUT}/{NAME}-light.png")
# the shading follows the planes too: soft inside of a plane, hard where two planes meet
key = np.c_[tri.ravel(), np.repeat(treg if ROCK else tkind * 0, 3)]; _, spot = np.unique(key, axis=0, return_inverse=True); spot = spot.ravel(); face = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
corner = np.zeros((spot.max() + 1, 3)); np.add.at(corner, spot, np.repeat(face, 3, 0)); corner /= np.linalg.norm(corner, axis=1, keepdims=True) + 1e-9; corner = corner[spot].reshape(-1, 3, 3)
if ROCK: corner = 0.45 * corner + 0.55 * RN[treg][:, None]; corner /= np.linalg.norm(corner, axis=2, keepdims=True)
else:
    face /= np.linalg.norm(face, axis=1, keepdims=True) + 1e-9; hard = (corner * face[:, None]).sum(2) < 0.86; corner = np.where(hard[..., None], face[:, None], corner)
np.savez(f"{OUT}/{NAME}.npz", v=(V / SIZE).astype("f4"), t=tri, uv=(tuv / N).astype("f4"), n=corner.astype("f4"), region=treg); say("done")
