"""python data.py <folder with the pictures of bay_textures.py> <folder with the .glb files of dock.py>: packs pictures and meshes
for make.luau. Test only."""
import base64, json, os, sys
import numpy as np, zstandard
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../models/map"))
import bay_upload
T, DOCK, OUT = sys.argv[1], sys.argv[2], os.path.join(HERE, "data"); SIDE = 1024  # the largest EditableImage
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
def write(name, raw):
    open(os.path.join(OUT, name + ".txt"), "wb").write(base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)))
info, blob = bay_upload.pack(bay_upload.meshes(DOCK))
write("meshes", blob); json.dump(info, open(os.path.join(OUT, "list.json"), "w"), separators=(",", ":"))
for name in ("trim_color", "trim_normal", "trim_rough", "trim_metal", "trim_glow", "floor_color", "floor_normal", "floor_rough", "marks_color", "screens_color"):
    a = Image.open(f"{T}/{name}.png")
    # Color and alpha get smaller apart from each other, so no color fades where the alpha is 0.
    if a.mode == "RGBA": a = Image.merge("RGBA", [c.resize((SIDE, SIDE), Image.LANCZOS) for c in a.split()])
    else: a = a.convert("RGB").resize((SIDE, SIDE), Image.LANCZOS).convert("RGBA")
    write(name, np.asarray(a).tobytes())
print(len(info), "meshes", sum(p["triangles"] for p in info), "triangles;", {f: os.path.getsize(os.path.join(OUT, f)) // 1000 for f in sorted(os.listdir(OUT))})
