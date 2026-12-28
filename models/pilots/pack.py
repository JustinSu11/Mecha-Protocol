"""Packs the pilots that pilots.py wrote, for Roblox.

    python pack.py <folder that pilots.py wrote> <jobs folder> [pilots.luau]

1. Writes the new meshes as jobs for ../kit/plugin.py, which uploads them. All eight pilots share most of their meshes, in PilotShared.
2. Put the MESH lines that the upload prints into ../assets.json and run this again with a third path: it writes build.luau with every piece
   and its ID filled in, ready to run in Studio."""

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "kit"))
import studio  # isort: skip  (it is in the kit)


def packed(folder):
    """The jobs, and for each pilot its colors and pieces: body part, name, mesh, color and place."""
    told = json.load(open(os.path.join(folder, "pieces.json")))
    users, looks = {}, {}
    for name, pilot in told.items():
        path = os.path.join(folder, f"{name}.glb")
        nodes = [node for node in studio.read(path)[0]["nodes"] if "mesh" in node]
        known = {f"{piece['part']}.{piece['piece']}": piece for piece in pilot["pieces"]}
        rows = []
        for node, mesh in zip(nodes, studio.meshes_of(path), strict=True):
            if node["name"].startswith("Body."):
                continue
            piece = known[node["name"]]
            shape = json.dumps([mesh["v"], mesh["n"], mesh["f"], mesh.get("k"), mesh.get("kf")])
            same = hashlib.sha1(shape.encode()).hexdigest()
            mesh["c"] = node["name"].replace(".", "_")
            users.setdefault(same, []).append((name, mesh))
            rows.append([piece["part"], piece["piece"], same, piece["color"], piece["offset"]])
        looks[name] = {key: pilot[key] for key in ("suit", "legs", "skin", "hands", "feet")} | {"pieces": rows}
    jobs, keys = {}, {}
    for same, found in users.items():
        assert len(found) in (1, len(told)), f"only some pilots share {found[0][1]['c']}"
        model, mesh = "PilotShared" if len(found) > 1 else f"Pilot{found[0][0]}", found[0][1]
        jobs.setdefault(model, []).append(mesh)
        keys[same] = f"{model}.{mesh['c']}"
    for look in looks.values():
        for row in look["pieces"]:
            row[2] = keys[row[2]]
    return jobs, looks


def filled(looks, assets):
    rows, used = [], set()
    for name, look in looks.items():
        colors = ", ".join(f'{key} = "{look[key]}"' for key in ("suit", "legs", "skin", "hands", "feet"))
        rows += [f"\t{name} = {{", f"\t\t{colors},", "\t\tpieces = {"]
        for on, piece, mesh, color, (x, y, z) in look["pieces"]:
            used.add(mesh)
            rows.append(f'\t\t\t{{ on = "{on}", name = "{piece}", mesh = "{mesh}", color = "{color}", at = Vector3.new({x}, {y}, {z}) }},')
        rows += ["\t\t},", "\t},"]
    ids = [f'\t["{mesh}"] = {assets[mesh]},' for mesh in sorted(used)]
    source = open(os.path.join(HERE, "build.luau")).read()
    for mark, lines in (("{} --LOOKS", rows), ("{} --IDS", ids)):
        assert source.count(mark) == 1
        source = source.replace(mark, "\n".join(["{", *lines, "}"]))
    return source


def main(folder, out, script=None):
    assets = json.load(open(os.path.join(HERE, "..", "assets.json")))
    jobs, looks = packed(folder)
    os.makedirs(out, exist_ok=True)
    for name, meshes in jobs.items():
        studio.write(out, name, {"part": studio.model(name, meshes, assets)})
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump(list(jobs), f)
    print(sum(map(len, jobs.values())), "meshes for", len(looks), "pilots")
    if script:
        with open(script, "w") as f:
            f.write(filled(looks, assets))


if __name__ == "__main__":
    main(*sys.argv[1:])
