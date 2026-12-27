"""Packs the hand-painted sample for Fit.luau: pack.py <folder with handpaint.py's and ground.py's output> <out.rbxmx>"""
import sys, math, pathlib, base64, numpy as np, zstandard
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage
SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); HERE = pathlib.Path(__file__).parent; PAGE, GAP, L = 1024, 4, 199000
WIND = -0.36; TILE, M = 160, 1024
def packed(raw): t = base64.b64encode(zstandard.ZstdCompressor(level=12).compress(raw)).decode(); return [t[i:i + L] for i in range(0, len(t), L)]
def pixels(a): return packed(np.dstack([a & 0xFC, np.full(a.shape[:2], 255, np.uint8)]).tobytes())
def shape(p, n, uv, tri):
    """Corners that are the same in everything count once. Blender's x, y, z are Roblox's x, -z, y."""
    p, n = p[:, [0, 2, 1]] * [1, 1, -1], n[:, [0, 2, 1]] * [1, 1, -1]; q = np.c_[p, n, uv].astype("<f4"); known, at = np.unique(np.round(q, 4), axis=0, return_inverse=True); tri = at.ravel()[tri]
    assert len(known) < 20000 and len(tri) < 20000, (len(known), len(tri)); return packed(np.array([len(known), len(tri)], "<u4").tobytes() + known.astype("<f4").tobytes() + tri.astype("<u2").tobytes())
def model(name):
    """The planes of a painted model, laid anew into pages of 1,024, because an EditableImage can't be larger."""
    z = np.load(SRC / f"{name}.npz"); im = np.asarray(Image.open(SRC / f"{name}.png").convert("RGB")); want = {"tank": 1024, "stone1": 512, "stone2": 512, "stone3": 512}.get(name)
    v, t, n, region = z["v"][z["t"]], z["t"], z["n"], z["region"]; uv = z["uv"].astype("f8").copy(); uv[..., 1] = 1 - uv[..., 1]
    if want: small = np.asarray(Image.fromarray(im).resize((want, want), Image.LANCZOS)); return [(name, want, pixels(small), shape(v.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2), np.arange(len(t) * 3).reshape(-1, 3)))]
    uv *= len(im); boxes = {}
    for r in np.unique(region): q = uv[region == r].reshape(-1, 2); boxes[r] = (np.floor(q.min(0)).astype(int) - GAP, np.ceil(q.max(0)).astype(int) + GAP)
    pages, spot = [], {}
    for r in sorted(boxes, key=lambda r: -(boxes[r][1] - boxes[r][0])[1]):
        w, h = boxes[r][1] - boxes[r][0]; k = min(1, (PAGE - 1) / max(w, h)); w, h = int(math.ceil(w * k)), int(math.ceil(h * k))
        for i, shelves in enumerate(pages):
            row = next((s for s in shelves if s[1] >= h and s[2] + w <= PAGE), None)
            if row is None and (sum(s[1] for s in shelves) + h) <= PAGE: row = [sum(s[1] for s in shelves), h, 0]; shelves.append(row)
            if row is not None: break
        else: row = [0, h, 0]; pages.append([row]); i = len(pages) - 1
        spot[r] = (i, row[2], row[0], k); row[2] += w
    out = []
    for i in range(len(pages)):
        a = np.zeros((PAGE, PAGE, 3), np.uint8); mine = np.zeros(len(t), bool); new = uv.copy()
        for r, (page, x, y, k) in spot.items():
            if page != i: continue
            lo, hi = boxes[r]; ys, xs = np.clip(np.arange(lo[1], hi[1]), 0, len(im) - 1), np.clip(np.arange(lo[0], hi[0]), 0, len(im) - 1); cut = im[np.ix_(ys, xs)]
            if k < 1: cut = np.asarray(Image.fromarray(cut).resize((int(math.ceil(cut.shape[1] * k)), int(math.ceil(cut.shape[0] * k))), Image.LANCZOS))
            cut = cut[:PAGE - y, :PAGE - x]; a[y:y + cut.shape[0], x:x + cut.shape[1]] = cut; f = region == r; mine |= f; new[f] = (uv[f] - lo) * k + [x, y]
        f = np.nonzero(mine)[0]; out.append((f"{name}_{i}", PAGE, pixels(a), shape(v[f].reshape(-1, 3), n[f].reshape(-1, 3), new[f].reshape(-1, 2) / PAGE, np.arange(len(f) * 3).reshape(-1, 3))))
    return out
def bare(x, y): return 10 * np.sin(x / 210 + 1) * np.cos(y / 260) + 5 * np.sin(x / 90 + y / 130) + np.clip((y - 60) / 200, 0, 1) ** 2 * 46
DRIFT = np.load(SRC / "drift.npy"); height = lambda x, y: bare(x, y) + ndimage.map_coordinates(DRIFT, [np.clip(y + 900 - .5, 0, 1499), np.clip(x + 1000 - .5, 0, 1999)], order=1)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
NEAR = (-480, 480, -480, 240)
def ground(job):
    """A piece of the ground, x0, y0, wide, deep, step in studs: the tiling pictures mixed as the map of places says, as the terrain's materials would be."""
    name, x0, y0, wide, deep, step = job; tiles = [lin(np.asarray(Image.open(SRC / f"tile{i}.png").convert("RGB"), "f4") / 255) for i in range(4)]; where = np.asarray(Image.open(SRC / "where.png").convert("RGB"), "f4")[::-1] / 255
    xs, ys = x0 + (np.arange(PAGE) + .5) * wide / PAGE, y0 + deep - (np.arange(PAGE) + .5) * deep / PAGE; w = [ndimage.map_coordinates(where[..., k], np.meshgrid(np.clip((ys + 900) * 2 - .5, 0, 2999), np.clip((xs + 1000) * 2 - .5, 0, 3999), indexing="ij"), order=1) for k in range(3)]; w.append(np.clip(1 - sum(w), 0, 1)); color = np.zeros((PAGE, PAGE, 3), "f4")
    much = max(1, round(wide / PAGE * M / TILE))
    for k in range(4):
        t = ndimage.uniform_filter(tiles[k], (much, much, 1), mode="wrap"); px = np.meshgrid((-(ys / TILE) * M - .5) % M, ((xs / TILE) * M - .5) % M, indexing="ij"); color += w[k][..., None] * np.dstack([ndimage.map_coordinates(t[..., c], px, order=1, mode="grid-wrap") for c in range(3)])
    gx, gy = np.meshgrid(np.linspace(x0, x0 + wide, round(wide / step) + 1), np.linspace(y0, y0 + deep, round(deep / step) + 1)); z = height(gx, gy); slope = lambda dx, dy: (height(gx + dx, gy + dy) - height(gx - dx, gy - dy)) / 4; n = np.dstack([-slope(2, 0), -slope(0, 2), np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    if step > 6: z = z - 2.5 * ((gx > NEAR[0] - 1) & (gx < NEAR[1] + 1) & (gy > NEAR[2] - 1) & (gy < NEAR[3] + 1))
    m = gx.shape[1]; i = (np.arange(gx.shape[0] - 1)[:, None] * m + np.arange(m - 1)).ravel(); tri = np.r_[np.c_[i, i + 1, i + m + 1], np.c_[i, i + m + 1, i + m]]
    return [(name, PAGE, pixels(np.uint8(np.clip(enc(color), 0, 1) * 255 + .5)), shape(np.c_[gx.ravel(), gy.ravel(), z.ravel()], n.reshape(-1, 3), np.c_[(gx.ravel() - x0) / wide, 1 - (gy.ravel() - y0) / deep], tri))]
def run(job): return job[0] if isinstance(job, tuple) else job, (ground(job) if isinstance(job, tuple) else model(job))
def item(kind, name, children="", source=None, value=None):
    props = f'<string name="Name">{name}</string>' + (f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>' if source is not None else "") + (f'<string name="Value"><![CDATA[{value}]]></string>' if value is not None else ""); return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'
if __name__ == "__main__":
    jobs = ["FaceSteps", "FaceTall", "FaceWide", "tank", "stone1", "stone2", "stone3"] + [(f"near{a}{b}", NEAR[0] + a * 240, NEAR[2] + b * 240, 240, 240, 5) for a in range(4) for b in range(3)] + [(f"wide{a}{b}", -1000 + a * 1000, -900 + b * 750, 1000, 750, 12.5) for a in range(2) for b in range(2)]
    stage = np.load(SRC / "stand2.npy", allow_pickle=True).item(); lua = lambda a: "{ " + ", ".join(f'"{q}"' if isinstance(q, str) else f"{float(q):.4f}" for q in a) + " }"; body, models = "", {}
    with Pool(3) as pool:
        for name, pieces in pool.imap(run, jobs):
            models[name] = [q[0] for q in pieces]
            for piece, size, image, mesh in pieces:
                for kind, t in (("image", image), ("mesh", mesh), ("size", packed(np.array([size], "<u2").tobytes()))): body += item("Folder", f"{kind}_{piece}", "".join(item("StringValue", str(i + 1), value=q) for i, q in enumerate(t)))
    things = [(k, x, float((height if k.startswith("stone") else bare)(np.array([x]), np.array([y]))[0]) - sunk, -y, turn, size) for k, x, y, turn, size, sunk in stage["things"]] + [(q[0], 0, 0, 0, 0, 1) for q in jobs if isinstance(q, tuple)]
    mx, my, mt = stage["mech"]; views = {k: [float(q) for q in line.split()] for k, line in (("far", "-150 -480 120 20 120 110 68"), ("rock", "40 -20 75 -120 170 85 62"), ("tank", "80 -170 60 195 -35 28 50"), ("foot", "60 0 40 -90 165 12 60"))}
    plan = "return {\n\tsun = " + lua((-math.sin(math.radians(38)), -math.cos(math.radians(38)))) + ",\n\tmech = " + lua((mx, float(height(np.array([mx]), np.array([my]))[0]), -my, mt)) + ",\n\tviews = {\n" + "".join(f"\t\t{k} = {lua((v[0], v[2], -v[1], v[3], v[5], -v[4], v[6]))},\n" for k, v in views.items()) + "\t},\n\tmodels = {\n" + "".join(f"\t\t{k} = {lua(v)},\n" for k, v in models.items()) + "\t},\n\tthings = {\n" + "".join(f"\t\t{lua(q)},\n" for q in things) + "\t},\n}\n"
    body = item("Script", "Main", source=(HERE / "Fit.luau").read_text()) + item("ModuleScript", "Plan", source=plan) + body
    OUT.write_text(f'<roblox version="4">{item("Folder", "MechaPaintFit", body)}</roblox>'); print(round(OUT.stat().st_size / 1e6, 1), "MB,", sum(map(len, models.values())), "meshes,", len(things), "things,", {k: len(v) for k, v in models.items() if len(v) > 1})
