"""python data.py <folder with the pictures of bay_textures.py> <folder with the .glb files of dock.py>: packs pieces, pictures
and layouts for look.luau. Test only."""
import base64, json, os, sys
import numpy as np, zstandard
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../models/map"))
import bay, dock_skin
T, DOCK, OUT = sys.argv[1], sys.argv[2], os.path.join(HERE, "data"); SIDE = 1024  # the largest EditableImage
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
def write(name, raw):
    open(os.path.join(OUT, name + ".txt"), "wb").write(base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)))
layouts = {str(k): bay.layout(k) for k in (21, 22, 23)}
used = {p["piece"] for l in layouts.values() for p in l}
blob, list_ = bytearray(), []
# A corner is 24 bytes: three floats for its place, three signed bytes for its normal and one spare, two floats for its picture.
CORNER = np.dtype([("p", "<f4", 3), ("n", "i1", 4), ("uv", "<f4", 2)])
def put(name, points, normals, uvs, tris, **more):
    points, normals = np.asarray(points, np.float64), np.asarray(normals, np.float64)
    low, high = points.min(0), points.max(0); mid = (low + high) / 2
    c = np.zeros(len(points), CORNER)
    c["p"] = np.round(points - mid, 3); c["n"][:, :3] = np.round(normals / np.linalg.norm(normals, axis=1, keepdims=True) * 127); c["uv"] = np.round(uvs, 5)
    c, back = np.unique(c.view("V24"), return_inverse=True); tris = back.reshape(-1)[np.asarray(tris)].astype("<u2")
    assert len(c) < 60000 and len(tris) <= 20000, name
    list_.append(dict(name=name, at=len(blob), verts=len(c), tris=len(tris), middle=mid.tolist(), **more))
    blob.extend(c.tobytes() + tris.tobytes() + b"\0" * (-(len(tris) * 6) % 4))
RIDE = [m.name for m in bay.lift()]
for m in {m.name: m for m in bay.pieces() + bay.joined(0) + bay.joined(1) + bay.lift()}.values():
    if m.name not in used and m.name not in RIDE: continue
    points, normals, uvs, tris = [], [], [], []
    for face, uv, normal in zip(m.faces, m.uvs, m.normals):
        n = len(points); points += [m.points[i] for i in face]; normals += normal; uvs += [(u, 1 - v) for u, v in uv]  # Roblox counts v from the top
        tris += [(n, n + k, n + k + 1) for k in range(1, len(face) - 1)]
    put(m.name + ".Trim" if m.name in RIDE else m.name, points, normals, uvs, tris, sheet="dock" if m.name in RIDE else "machine" if m.sheet == "trim" and m.tint else m.sheet, tint=m.tint)
for file in sorted(os.listdir(DOCK)):
    for name, mesh in dock_skin.read(os.path.join(DOCK, file)).items():
        put(f"{file[:-4]}.{name.split('.')[0]}", *dock_skin.skin(file[:-4], name, *mesh), sheet="dock")
write("meshes", bytes(blob)); json.dump(dict(pieces=list_, layouts=layouts), open(os.path.join(OUT, "list.json"), "w"), separators=(",", ":"))
hex_ = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
for name in ("trim_color", "machine_color", "trim_normal", "trim_rough", "trim_metal", "trim_glow", "floor_color", "floor_normal", "floor_rough", "marks_color", "screens_color"):
    a = Image.open(f"{T}/{name.replace('machine', 'trim')}.png"); tint = hex_(bay.MACHINE[1:] if name == "machine_color" else "e8761e")
    if name.endswith(("trim_color", "machine_color")):  # the orange baked in: only the real upload uses the tint mask
        c = np.asarray(a, np.float32) / 255; k = c[..., 3:]; a = Image.fromarray(((c[..., :3] * (1 - k + k * tint)) * 255 + .5).astype(np.uint8))
    a = a.convert("RGBA").resize((SIDE, SIDE), Image.LANCZOS); b = np.asarray(a).copy()
    if name != "marks_color": b[..., 3] = 255
    write(name, b.tobytes())
print(len(list_), "meshes", sum(p["tris"] for p in list_), "triangles;", {f: os.path.getsize(os.path.join(OUT, f)) // 1000 for f in sorted(os.listdir(OUT))})
