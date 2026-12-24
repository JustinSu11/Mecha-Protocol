"""Lists what stands on a map for wrecks.luau: python3 pieces.py <map>

Writes <map>/pieces.json, in the same form as wrecks.json: `models` has this map's own landmark and trees, `fixed` has the
place of everything that stands there in every match, with the stadium wall around it, and `rock` is the color of its boulders.
A mesh of a tree has no paint but its own colors, and the `tint` of its place says which one it takes. The scrap walls, rocks
and wrecks come from wrecks.py and are the same on every map. The meshes themselves go into <map>/glb/, for `lune run models`
and the upload.
"""

import json
import sys
from importlib import import_module

import folders
import bpy
from mathutils import Matrix

import flora
import stadium
import wrecks
from looks import LOOKS, hexed, usual

GROW = wrecks.GROW


class Tree:
    """A tree in the form of a wreck, but with a color instead of each paint."""

    def __init__(self, kind, index):
        self.kind, self.index, self.name = kind, index, f"Tree{kind.title()}{index + 1}"
        self.solid, self.spots = [], []

    def objects(self):
        made = {}
        for role, mesh in flora.KINDS[self.kind][self.index]():
            if not mesh.uv_layers:
                mesh.uv_layers.new(name="UVMap")
            thing = bpy.data.objects.new(role, mesh)
            bpy.context.scene.collection.objects.link(thing)
            made[role] = [thing]
        return made


def trees(name):
    """Every tree that a map can have, by the name it has in fixed.json."""
    kind = LOOKS[name]["trees"]
    return {f"Tree:{kind}:{index}": Tree(kind, index) for index in range(len(flora.KINDS[kind]) if kind else 0)}


def main(name):
    run = folders.run(name)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    names = {key: make().name for key, make in wrecks.FIXED.items()}
    listed, count = [], {}
    for key, group, thing in [
        (name, "fixed", import_module(name).landmark()),
        *((key, "tree", tree) for key, tree in trees(name).items()),
    ]:
        names[key] = thing.name
        meshes = list(wrecks.pieces(thing, GROW))
        about = {"group": group, **wrecks.describe(thing, GROW)}
        if group == "tree":
            about["material"] = "Wood"
            colors = flora.tints(thing.kind)
            about["meshes"] = [
                {"name": m[0], "colors": [hexed(tint[m[1]]) for tint in colors], "middle": wrecks.middle(m[2])}
                for m in meshes
            ]
        else:
            about["meshes"] = [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in meshes]
        listed.append(about)
        wrecks.save(run + f"glb/map/{'large' if group == 'fixed' else 'medium'}/{thing.name}.glb", meshes)
        count[thing.name] = (len(meshes), sum(len(m[5]) for m in meshes))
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
            if thing["kind"] == "tree":
                place["tint"] = flora.grove(x, y) % len(flora.tints(LOOKS[name]["trees"])) + 1
            fixed.append(place)
    known = {m["name"] for m in listed} | set(names.values()) | {rock.name for rock in wrecks.boulders()}
    lost = {place["piece"] for place in fixed} - known
    assert not lost, f"nobody makes {lost}"
    fixed += stadium.places()
    with open(run + "pieces.json", "w") as file:
        json.dump(
            {"rock": hexed(usual(name)["rock"], "Rock"), "models": listed, "fixed": fixed},
            file,
            separators=(",", ":"),
        )
    print(name, len(fixed), "things,", ", ".join(f"{k}: {a} meshes, {b} triangles" for k, (a, b) in count.items()))


if __name__ == "__main__":
    main(sys.argv[1])
