"""Puts the IDs of both uploads together: python3 ids.py <ids.txt of the first arena> <ids.txt of the maps>. Writes ids.json here."""
import json, os, sys
found = {}
for path in sys.argv[1:]:
    for line in open(path):
        if line.strip():
            kind, name, number = line.split()
            assert name not in found and number.isdigit(), line
            found[name] = int(number)
assert len(set(found.values())) == len(found), "one ID twice"
here = os.path.dirname(os.path.abspath(__file__))
pictures = {"WreckColor", "WreckNormal", "WreckRough", "WreckMetal", "StadiumCrowd", "StadiumScreen"}
for map_ in sorted(os.listdir(here)):
    path = os.path.join(here, map_, "list.json")
    if os.path.isfile(path):
        listed = json.load(open(path))
        need = {mesh["name"] for model in listed["models"] for mesh in model["meshes"]} | pictures
        need |= {f"{map_}.{far[key]}" for far in listed["far"] for key in ("name", "picture")}
        assert need <= set(found), (map_, sorted(need - set(found))[:10])
json.dump(found, open(os.path.join(here, "ids.json"), "w"), separators=(",", ":"))
print(len(found), "IDs")
