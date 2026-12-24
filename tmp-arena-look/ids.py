"""Takes the IDs of the upload: python3 ids.py <ids.txt> <models/assets.json>. Adds them there and writes ids.json here."""
import json, os, sys
found = {}
for line in open(sys.argv[1]):
    if line.strip():
        kind, name, number = line.split()
        assert name not in found and number.isdigit(), line
        found[name] = int(number)
here = os.path.dirname(os.path.abspath(__file__))
listed = json.load(open(os.path.join(here, "list.json")))
need = {mesh["name"] for model in listed["models"] for mesh in model["meshes"]} | {far["name"] for far in listed["far"]}
need |= {far["picture"] for far in listed["far"]} | {"WreckColor", "WreckNormal", "WreckRough", "WreckMetal", "StadiumCrowd", "StadiumScreen"}
assert need == set(found), (need - set(found), set(found) - need)
assert len(set(found.values())) == len(found), "one ID twice"
known = json.load(open(sys.argv[2]))
assert not set(found) & set(known), set(found) & set(known)
known.update(found)
with open(sys.argv[2], "w") as file:
    file.write(json.dumps(dict(sorted(known.items())), indent=1) + "\n")
json.dump(found, open(os.path.join(here, "ids.json"), "w"), separators=(",", ":"))
print(len(found), "IDs")
