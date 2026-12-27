"""Packs the painted look of one map for Paint.luau: pack.py <folder of paint.py's pictures> <tiles> <looks.json> <plugin.rbxmx> <shapes.json>..."""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "paint-fit"))
import numpy as np
from multiprocessing import Pool
from PIL import Image
PAGE, GAP = 1024, 4; SRC, TILES, LOOK, OUT, *LISTS = map(pathlib.Path, sys.argv[1:]); sys.argv = ["pack.py", str(SRC), str(OUT)]
import importlib.util
code = (pathlib.Path(__file__).parent.parent / "paint-fit/pack.py").read_text().split("DRIFT =")[0]; exec(compile(code.replace("SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])", "pass"), "pack", "exec"), globals())
exact = shape
def shape(v, n, uv, f): return exact(np.round(v * 64) / 64, np.round(n * 128) / 128, np.round(uv * 8192) / 8192, f)  # round numbers pack much smaller
def item(kind, name, children="", source=None, value=None):
    props = f'<string name="Name">{name}</string>' + (f'<ProtectedString name="Source"><![CDATA[{source}]]></ProtectedString>' if source is not None else "") + (f'<string name="Value"><![CDATA[{value}]]></string>' if value is not None else ""); return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'
def stack(name):
    """The hills of cars share one picture, Cars, and are cut into meshes of at most 7,500 triangles (20,000 corners)."""
    z = np.load(SRC / f"{name}.npz"); v, n, uv = z["v"][z["t"]], z["n"], z["uv"].astype("f8").copy(); uv[..., 1] = 1 - uv[..., 1]; order = np.argsort(v.mean(1)[:, 0]); out = []
    for i in range(0, len(order), 7500): f = order[i:i + 7500]; out.append((f"{name}_{i // 7500}", PAGE, None, shape(v[f].reshape(-1, 3), n[f].reshape(-1, 3), uv[f].reshape(-1, 2), np.arange(len(f) * 3).reshape(-1, 3))))
    return out
def pages(name):
    """The planes of a painted rock on pages of 1,024 (the most that an EditableImage can have), each page a mesh of at most 2,048 studs."""
    if name.startswith("CarHill"): return stack(name)
    z = np.load(SRC / f"{name}.npz"); im = Image.open(SRC / f"{name}.png").convert("RGB"); im = np.asarray(im.resize((1536, 1536), Image.LANCZOS) if name.startswith("LostMech") and im.width > 1536 else im); n0 = len(im); v, t, n, region = z["v"][z["t"]], z["t"], z["n"], z["region"]; uv = z["uv"].astype("f8").copy(); uv[..., 1] = 1 - uv[..., 1]
    if n0 <= PAGE: return [(name, n0, pixels(im), shape(v.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2), np.arange(len(t) * 3).reshape(-1, 3)))]
    uv *= n0; side = v.mean(1)[:, 0] > v.reshape(-1, 3)[:, 0].mean() if np.ptp(v.reshape(-1, 3), axis=0).max() > 2000 else np.zeros(len(t), bool); boxes, count = {}, np.bincount(region)
    for r in np.unique(region): q = uv[region == r].reshape(-1, 2); boxes[r] = (np.floor(q.min(0)).astype(int) - GAP, np.ceil(q.max(0)).astype(int) + GAP, bool(side[region == r].mean() > .5))
    sheets, spot = [], {}
    for r in sorted(boxes, key=lambda r: -(boxes[r][1] - boxes[r][0])[1]):
        w, h = boxes[r][1] - boxes[r][0]; k = min(1, (PAGE - 1) / max(w, h)); w, h = int(math.ceil(w * k)), int(math.ceil(h * k))
        for i, (half, load, shelves) in enumerate(sheets):
            if half != boxes[r][2] or load[0] + count[r] > 18000: continue
            row = next((s for s in shelves if s[1] >= h and s[2] + w <= PAGE), None)
            if row is None and sum(s[1] for s in shelves) + h <= PAGE: row = [sum(s[1] for s in shelves), h, 0]; shelves.append(row)
            if row is not None: break
        else: row = [0, h, 0]; sheets.append((boxes[r][2], [0], [row])); i = len(sheets) - 1
        spot[r] = (i, row[2], row[0], k); row[2] += w; sheets[i][1][0] += count[r]
    out = []
    for i in range(len(sheets)):
        a = np.zeros((PAGE, PAGE, 3), np.uint8); mine = np.zeros(len(t), bool); new = uv.copy()
        for r, (page, x, y, k) in spot.items():
            if page != i: continue
            lo, hi, _ = boxes[r]; cut = im[np.ix_(np.clip(np.arange(lo[1], hi[1]), 0, n0 - 1), np.clip(np.arange(lo[0], hi[0]), 0, n0 - 1))]
            if k < 1: cut = np.asarray(Image.fromarray(cut).resize((int(math.ceil(cut.shape[1] * k)), int(math.ceil(cut.shape[0] * k))), Image.LANCZOS))
            cut = cut[:PAGE - y, :PAGE - x]; a[y:y + cut.shape[0], x:x + cut.shape[1]] = cut; f = region == r; mine |= f; new[f] = (uv[f] - lo) * k + [x, y]
        f = np.nonzero(mine)[0]; out.append((f"{name}_{i}", PAGE, pixels(a), shape(v[f].reshape(-1, 3), n[f].reshape(-1, 3), new[f].reshape(-1, 2) / PAGE, np.arange(len(f) * 3).reshape(-1, 3))))
    return out
def tile(name): im = np.asarray((Image.open(SRC / "Cars.png").resize((PAGE, PAGE), Image.LANCZOS) if name == "Cars" else Image.open(TILES / f"{name}.png")).convert("RGB")); return name, 1024, pixels(im), None
if __name__ == "__main__":
    look = json.loads(LOOK.read_text()); about = {}
    for p in LISTS: about |= json.loads(p.read_text())
    names = [n for n in about if (SRC / f"{n}.npz").exists()]; body, lines = "", ""; used = sorted({q["tile"] for q in look["ground"].values() if "tile" in q}) + ["Cars"] * any(n.startswith("CarHill") for n in names)
    with Pool(4) as pool: done = dict(zip(names, pool.map(pages, names, chunksize=1))); made = pool.map(tile, used)
    for piece, size, image, mesh in [q for n in names for q in done[n]] + made:
        for kind, t in (("image", image), ("mesh", mesh)):
            if t: body += item("Folder", f"{kind}_{piece}", "".join(item("StringValue", str(i + 1), value=q) for i, q in enumerate(t)))
    vec = lambda q: f"Vector3.new({q[0]:.3f}, {q[1]:.3f}, {q[2]:.3f})"
    for n in names:
        first, _, _, _, size, middle = about[n]["parts"][0]; lines += f'\t\t{n} = {{ mesh = "{first}", size = {vec(size)}, middle = {vec(middle)}, names = {{ ' + ", ".join(f'["{q[0]}"] = true' for q in about[n]["parts"]) + " }, pages = { " + ", ".join(f'{{ "{q[0]}", {q[1]}{"" if q[2] else ', "Cars"'} }}' for q in done[n]) + " } },\n"
    ground = "".join(f'\t\t{k} = {{ color = "{q["color"]}"' + (f', tile = "{q["tile"]}", studs = {q["studs"]}' if "tile" in q else "") + " },\n" for k, q in look["ground"].items()); recolor = "".join(f'\t\t["{a.lower()}"] = "{b}",\n' for a, b in look["colors"].items())
    plan = f'return {{\n\trubble = "{look["rubble"]}",\n\tcolors = {{\n{recolor}\t}},\n\tground = {{\n{ground}\t}},\n\tmodels = {{\n{lines}\t}},\n}}\n'
    body = item("Script", "Main", source=(pathlib.Path(__file__).parent / "Paint.luau").read_text()) + item("ModuleScript", "Plan", source=plan) + body
    OUT.write_text(f'<roblox version="4">{item("Folder", "MechaMapPaint", body)}</roblox>'); print(round(OUT.stat().st_size / 1e6, 1), "MB,", {n: len(q) for n, q in done.items()})
