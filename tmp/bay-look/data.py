"""python data.py <folder with the .glb files of dock.py>: packs the meshes without an ID for make.luau, and the IDs of the rest. Test only."""
import base64, json, os, sys
import zstandard
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../models/map"))
import bay_upload
DOCK, OUT = sys.argv[1], os.path.join(HERE, "data")
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
ids = json.load(open(os.path.join(HERE, "../../models/assets.json")))
every = list(bay_upload.meshes(DOCK))
info, blob = bay_upload.pack(m for m in every if m[0] not in ids)
open(os.path.join(OUT, "meshes.txt"), "wb").write(base64.b64encode(zstandard.ZstdCompressor(level=19).compress(blob)))
json.dump(info, open(os.path.join(OUT, "list.json"), "w"), separators=(",", ":"))
known = {k: v for k, v in ids.items() if k in {m[0] for m in every} or k.split(".")[0] in ("BayTrim", "BayFloor", "BayMarks", "BayScreens")}
json.dump(known, open(os.path.join(OUT, "known.json"), "w"), separators=(",", ":"))
print(len(info), "meshes in memory,", len(known), "uploaded")
