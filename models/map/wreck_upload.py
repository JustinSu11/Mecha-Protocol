"""Packs the meshes of the arena's wrecks, rocks, wall and far backdrop for their upload.

    python3 wreck_upload.py <plugin.rbxmx> <far.npz>

writes a Studio plugin that carries every mesh of wrecks.py, stadium.py and arena_far.py that has no ID in
models/assets.json yet. After changing a mesh, take its ID out of there. wreck_upload.luau is what the plugin runs: in the
game's place it uploads each mesh once and changes nothing there. The IDs go into models/assets.json, next to those of the
pictures, which Studio's own image upload takes: WreckColor, WreckNormal, WreckRough and WreckMetal of wreck_textures.py,
WreckCars and WreckCarsNormal, which are its cars_color.png and cars_normal.png,
StadiumCrowd of stadium_textures.py, StadiumScreen1 to StadiumScreen4 of stadium_screens.py, LiftPlate, LiftSand1
and LiftSand2 of lift_plate.py, and FarWrecks and FarGroundColor of arena_far.py. The pictures of ground_textures.py go into arena_ground.luau instead.
wreck_assets.luau reads them.
"""

import base64
import json
import os
import sys

import bpy
import numpy as np
import zstandard

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../kit")]
import arena_far  # noqa: E402
import stadium  # noqa: E402
import wrecks  # noqa: E402
from plugin import UPLOAD_PLACE, item  # noqa: E402

# One corner is 24 bytes: three floats for its place, three small numbers for its normal and a spare, two floats for its
# place in the picture.
CORNER = np.dtype([("place", "<f4", 3), ("normal", "i1", 4), ("uv", "<f4", 2)])
# Roblox takes at most this many corners and triangles in one mesh, and this many studs along each side.
CORNERS, TRIANGLES, STUDS = 60_000, 20_000, 2_048
# Roblox allows 200,000 letters in one script.
LETTERS = 190_000


def packed(name, places, normals, uvs, triangles):
    """The bytes of a mesh around its own middle, and how many corners and triangles they hold."""
    places, normals, uvs = (np.array(values, float) for values in (places, normals, uvs))
    low, high = places.min(0), places.max(0)
    corners = np.zeros(len(places), CORNER)
    corners["place"] = np.round(places - (low + high) / 2, 3)
    corners["normal"][:, :3] = np.round(normals / np.linalg.norm(normals, axis=1, keepdims=True) * 127)
    corners["uv"] = np.c_[uvs[:, 0], 1 - uvs[:, 1]]
    corners, back = np.unique(corners.view(f"V{CORNER.itemsize}"), return_inverse=True)
    triangles = back.reshape(-1)[np.array(triangles)].astype("<u2")
    if len(corners) >= CORNERS or len(triangles) > TRIANGLES or (high - low).max() > STUDS:
        raise ValueError(f"{name} is too much for one mesh in Roblox")
    raw = corners.tobytes() + triangles.tobytes()
    return raw + b"\0" * (-len(raw) % 4), len(corners), len(triangles)


def shapes(far):
    """Every mesh that the arena needs: its name, places, normals, uvs and triangles."""
    for group in (wrecks.build(), stadium.build()):
        for _, meshes in group:
            for name, _, *shape in meshes:
                yield name, *shape
    kept = np.load(far)
    for name in dict.fromkeys(key.split(".")[0] for key in kept.files):
        yield name, *(kept[f"{name}.{key}"].tolist() for key in arena_far.SHAPE)


def main(out, far):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    save(out, "MechaWreckUpload", shapes(far))


def save(out, plugin, shapes):
    """Writes the plugin with every mesh that has no ID yet."""
    with open(os.path.join(HERE, "../assets.json")) as file:
        known = json.load(file)
    blob, listed = bytearray(), []
    for name, *shape in shapes:
        if name in known:
            continue
        raw, corners, triangles = packed(name, *shape)
        listed.append({"name": name, "at": len(blob), "corners": corners, "triangles": triangles})
        blob += raw
    text = base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(blob))).decode()
    parts = [json.dumps(listed, separators=(",", ":"))]
    parts += [text[start : start + LETTERS] for start in range(0, len(text), LETTERS)]
    with open(os.path.join(HERE, "wreck_upload.luau")) as file:
        source = file.read().replace("local PLACE = 0", f"local PLACE = {UPLOAD_PLACE}")
    children = item("Script", "Main", source)
    children += "".join(item("ModuleScript", str(index), f"return [==[{part}]==]") for index, part in enumerate(parts))
    with open(out, "w") as file:
        file.write(f'<roblox version="4">{item("Folder", plugin, children=children)}</roblox>')
    print(len(listed), "meshes,", sum(mesh["triangles"] for mesh in listed), "triangles")
    return [mesh["name"] for mesh in listed]


if __name__ == "__main__":
    main(*sys.argv[1:])
