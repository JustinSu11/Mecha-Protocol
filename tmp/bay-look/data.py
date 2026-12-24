"""python data.py <folder with the pictures of bay_textures.py>: packs pieces, pictures and layouts for look.luau. Test only."""
import base64, json, math, os, struct, sys
import numpy as np, zstandard
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../models/map"))
import bay
T, OUT = sys.argv[1], os.path.join(HERE, "data"); SIDE = 1024  # the largest EditableImage
def write(name, raw):
    open(os.path.join(OUT, name + ".txt"), "wb").write(base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)))
flat = {"WallShade", "WallGlass", "FloorLane", "FloorBay", "FloorWalk", "FloorRing", "FloorLine", "FloorTrench", "FloorTrack", "StageLight"}
layouts = {str(k): bay.layout(k) for k in (21, 22, 23)}
used = {p["piece"] for l in layouts.values() for p in l}
blob, list_ = bytearray(), []
for m in bay.pieces():
    if m.name not in used: continue
    low = [min(p[k] for p in m.points) for k in range(3)]; high = [max(p[k] for p in m.points) for k in range(3)]
    mid = [(a + b) / 2 for a, b in zip(low, high)]
    seen, verts, tris = {}, [], []
    for face, uvs, normals in zip(m.faces, m.uvs, m.normals):
        ids = []
        for i, uv, n in zip(face, uvs, normals):
            n = bay.unit(n)
            # Roblox counts v from the top.
            key = tuple(round(c, 5) for c in (*(p - q for p, q in zip(m.points[i], mid)), *n, uv[0], 1 - uv[1]))
            if key not in seen: seen[key] = len(verts); verts.append(key)
            ids.append(seen[key])
        tris += [(ids[0], ids[k], ids[k + 1]) for k in range(1, len(ids) - 1)]
    assert len(verts) < 60000 and len(tris) <= 20000, m.name
    list_.append(dict(name=m.name, sheet=m.sheet, tint=m.tint, at=len(blob), verts=len(verts), tris=len(tris), middle=mid, shadow=m.sheet == "trim" and m.name not in flat))
    blob += np.array(verts, "<f4").tobytes() + np.array(tris, "<u2").tobytes()
write("meshes", bytes(blob)); json.dump(dict(pieces=list_, layouts=layouts), open(os.path.join(OUT, "list.json"), "w"), separators=(",", ":"))
tint = np.array([int(bay_c, 16) / 255 for bay_c in ("e8", "76", "1e")])
for name in ("trim_color", "trim_normal", "trim_rough", "trim_metal", "trim_glow", "floor_color", "floor_normal", "floor_rough", "marks_color", "screens_color"):
    a = Image.open(f"{T}/{name}.png")
    if name == "trim_color":  # the orange baked in: only the real upload uses the tint mask
        c = np.asarray(a, np.float32) / 255; k = c[..., 3:]; a = Image.fromarray(((c[..., :3] * (1 - k + k * tint)) * 255 + .5).astype(np.uint8))
    a = a.convert("RGBA").resize((SIDE, SIDE), Image.LANCZOS); b = np.asarray(a).copy()
    if name != "marks_color": b[..., 3] = 255
    write(name, b.tobytes())
print(len(list_), "pieces", sum(p["tris"] for p in list_), "triangles;", {f: os.path.getsize(os.path.join(OUT, f)) // 1000 for f in sorted(os.listdir(OUT))})
