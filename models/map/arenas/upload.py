"""Packs what Roblox needs of all maps for one upload: python3 upload.py <plugin.rbxmx> <folder for the pictures>

Run it when pieces.py and far.py are done for every map in standing.py. The plugin carries every mesh that has no ID in
models/assets.json yet, and ../wreck_upload.py explains how it works. The pictures of the far view go into the folder, and Studio's
own image upload takes them. What every map has in its own shape is called after its map, such as "glacier.FarGround", and
../wreck_assets.luau knows that. The wrecks, the rocks and the stadium are the first arena's and not in here.
"""

import json
import pathlib
import shutil
import sys

import folders
import bpy  # noqa: F401  before wreck_upload, which takes mathutils from it
import numpy as np

import arena_far
import wreck_upload
from looks import LOOKS


def shapes():
    """Every mesh: its name, places, normals, uvs and triangles."""
    done = {}
    for map_ in LOOKS:
        for file in ("meshes.npz", "far/far.npz"):
            kept = np.load(folders.run(map_) + file)
            for name in dict.fromkeys(key.rsplit(".", 1)[0] for key in kept.files):
                shape = [kept[f"{name}.{key}"] for key in arena_far.SHAPE]
                if file.startswith("far"):
                    yield f"{map_}.{name}", *shape
                elif name not in done:
                    done[name] = shape
                    yield name, *shape
                elif not all(a.shape == b.shape and np.allclose(a, b, atol=0.01) for a, b in zip(shape, done[name])):
                    raise ValueError(f"{name} looks different on {map_}")


def main(out, pictures):
    made = list(shapes())
    names = {name for name, *_ in made}
    uploaded = set(json.loads((folders.HERE.parents[1] / "assets.json").read_text()))
    folder = pathlib.Path(pictures)
    folder.mkdir(parents=True, exist_ok=True)
    for map_ in LOOKS:
        with open(folders.run(map_) + "pieces.json") as file:
            listed = json.load(file)
        # The plants are the first arena's, only in other colors.
        own = [model for model in listed["models"] if model["group"] != "plant"]
        needed = {mesh["name"] for model in own for mesh in model["meshes"]}
        # What a map's own version of a place shares with the first arena's is uploaded already (dry_wrecks.py).
        needed -= {mesh["name"] for model in own if model["group"] == "module" for mesh in model["meshes"]} & uploaded
        needed |= {f"{map_}.{far['name']}" for far in listed["far"]}
        assert needed <= names, f"nobody made {needed - names} for {map_}"
        for name, picture in (("FarWrecks", "far_wrecks"), ("FarGroundColor", "far_ground")):
            shutil.copy(f"{folders.run(map_)}far/{picture}.png", folder / f"{map_}.{name}.png")
    listed = wreck_upload.save(out, "MechaMapUpload", made)
    (folder.parent / "names.txt").write_text("\n".join(listed) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
