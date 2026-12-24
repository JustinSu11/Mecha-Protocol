"""Lists what stands on a map for wrecks.luau: python3 pieces.py <map>

Writes <map>/pieces.json, in the same form as wrecks.json: `models` has this map's own landmark and trees, `fixed` has the
place of everything that stands there in every match. The scrap walls, rocks and wrecks come from wrecks.py and are the same
on every map. The meshes themselves go into <map>/glb/, for `lune run models` and the upload.
"""

import json
import sys
from importlib import import_module

import folders
import bpy
from mathutils import Matrix

import flora
import wrecks
from looks import LOOKS

GROW = wrecks.GROW


def tree(kind, index):
    """A tree as one mesh for each of its colors, `GROW` times as large."""
    colors, meshes = flora.COLORS[kind], []
    title = f"Tree{kind.title()}{index + 1}"
    for role, mesh in flora.KINDS[kind][index]():
        if not mesh.uv_layers:
            mesh.uv_layers.new(name="UVMap")
        thing = bpy.data.objects.new(role, mesh)
        bpy.context.scene.collection.objects.link(thing)
        places, *rest = wrecks.triangles(thing)
        places = [tuple(v * GROW for v in p) for p in places]
        meshes.append((f"{title}_{role}", None, places, *rest, colors[role]))
    return title, meshes


def main(name):
    run = folders.run(name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    names = {key: make().name for key, make in wrecks.FIXED.items()}
    landmark = import_module(name).landmark()
    names[name] = landmark.name
    meshes = list(wrecks.pieces(landmark, GROW))
    listed = [{"group": "fixed", **wrecks.describe(landmark, GROW)}]
    listed[0]["meshes"] = [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in meshes]
    wrecks.save(run + f"glb/map/large/{landmark.name}.glb", meshes)
    count = {landmark.name: (len(meshes), sum(len(m[5]) for m in meshes))}
    kind = LOOKS[name]["trees"]
    for index in range(len(flora.KINDS[kind]) if kind else 0):
        title, meshes = tree(kind, index)
        names[f"Tree:{kind}:{index}"] = title
        listed.append({"group": "tree", "name": title, "material": "Wood", "solid": [], "scrap": []})
        listed[-1]["meshes"] = [{"name": m[0], "color": m[6], "middle": wrecks.middle(m[2])} for m in meshes]
        wrecks.save(run + f"glb/map/medium/{title}.glb", [m[:6] for m in meshes])
        count[title] = (len(meshes), sum(len(m[5]) for m in meshes))
    fixed = []
    with open(run + "fixed.json") as file:
        for thing in json.load(file):
            if thing["kind"] == "wreck":
                continue  # the game picks those for each match
            x, y, z, *turn = thing["at"]
            at = Matrix((turn[0:3], turn[3:6], turn[6:9])).to_4x4()
            at.translation = (x, y, z)
            at = wrecks.frame(at)
            place = {
                "piece": names.get(thing["piece"], thing["piece"]),
                "at": [round(v * GROW, 3) for v in at[:3]] + at[3:],
            }
            if "scale" in thing:
                wide, deep, high = thing["scale"]
                place["scale"] = [wide, high, deep]
            fixed.append(place)
    known = {m["name"] for m in listed} | set(names.values()) | {rock.name for rock in wrecks.boulders()}
    lost = {place["piece"] for place in fixed} - known
    assert not lost, f"nobody makes {lost}"
    with open(run + "pieces.json", "w") as file:
        json.dump({"rock": LOOKS[name]["boulder"], "models": listed, "fixed": fixed}, file, separators=(",", ":"))
    print(name, len(fixed), "things,", ", ".join(f"{k}: {a} meshes, {b} triangles" for k, (a, b) in count.items()))


if __name__ == "__main__":
    main(sys.argv[1])
