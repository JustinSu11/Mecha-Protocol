"""Packs every mesh of the hangar for its upload (docs/maps/hangar-look.md).

python bay_upload.py <folder with the .glb files of dock.py> <plugin.rbxmx> writes a Studio plugin that carries the meshes of
bay.py and yard_kit.py, the lift, and the dock's meshes with their picture coordinates from dock_skin.py, as far as they have no ID in
models/assets.json yet. After changing a mesh, take its ID out of there. bay_upload.luau is what the plugin runs: in the game's
place it uploads each mesh once and changes nothing there. The IDs go into models/assets.json, next to those of the pictures of
bay_textures.py, which Studio's own image upload takes.
"""

import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "../kit"))
import bay  # noqa: E402
import dock_skin  # noqa: E402
import yard_kit  # noqa: E402
from plugin import UPLOAD_PLACE, item  # noqa: E402

# One corner is 28 bytes: three floats for its place, three short numbers for its normal and a spare, two floats for its picture.
CORNER = np.dtype([("p", "<f4", 3), ("n", "<i2", 4), ("uv", "<f4", 2)])
LONG = 190000  # Roblox allows 200,000 letters in one value.


def meshes(dock):
    """Every mesh by its name in models/assets.json: points, normals, uvs counted from the top, and triangles."""
    for m in [*{**bay.placed(), **yard_kit.placed()}.values(), *bay.lift()]:
        points, normals, uvs, faces = [], [], [], []
        for face, uv, normal in zip(m.faces, m.uvs, m.normals):
            n = len(points)
            points += [m.points[i] for i in face]
            normals += normal
            uvs += [(u, 1 - v) for u, v in uv]
            faces += [(n, n + k, n + k + 1) for k in range(1, len(face) - 1)]
        yield f"{m.name}.Trim" if m.name.startswith("Lift") else m.name, points, normals, uvs, faces
    for file in sorted(f for f in os.listdir(dock) if f.endswith(".glb")):
        for name, mesh in dock_skin.read(os.path.join(dock, file)).items():
            yield f"{file[:-4]}.{name.split('.')[0]}", *dock_skin.skin(file[:-4], name, *mesh)


def pack(all_):
    """The meshes as one run of bytes, and what is where in it."""
    blob, info = bytearray(), []
    for name, points, normals, uvs, faces in all_:
        points, normals = np.asarray(points, np.float64), np.asarray(normals, np.float64)
        corner = np.zeros(len(points), CORNER)
        corner["p"] = np.round(points - (points.min(0) + points.max(0)) / 2, 3)
        corner["n"][:, :3] = np.round(normals / np.linalg.norm(normals, axis=1, keepdims=True) * 32767)
        corner["uv"] = np.round(uvs, 5)
        corner, back = np.unique(corner.view(f"V{CORNER.itemsize}"), return_inverse=True)
        faces = back.reshape(-1)[np.asarray(faces)].astype("<u2")
        assert len(corner) < 60000 and len(faces) <= 20000 and np.isfinite(points).all(), name
        info.append({"name": name, "at": len(blob), "corners": len(corner), "triangles": len(faces)})
        blob += corner.tobytes() + faces.tobytes() + b"\0" * (-faces.nbytes % 4)
    assert len({i["name"] for i in info}) == len(info)
    return info, bytes(blob)


def letters(blob):
    import zstandard

    text = base64.b64encode(zstandard.ZstdCompressor(level=19).compress(blob)).decode()
    return [text[i : i + LONG] for i in range(0, len(text), LONG)]


def main():
    dock, out = sys.argv[1:3]
    with open(os.path.join(HERE, "../assets.json")) as f:
        known = json.load(f)
    info, blob = pack(m for m in meshes(dock) if m[0] not in known)
    with open(os.path.join(HERE, "bay_upload.luau")) as f:
        source = f.read().replace("local PLACE = 0", f"local PLACE = {UPLOAD_PLACE}")
    texts = [f"return [==[{text}]==]" for text in (json.dumps(info, separators=(",", ":")), *letters(blob))]
    children = item("Script", "Main", source) + "".join(item("ModuleScript", str(i), text) for i, text in enumerate(texts))
    with open(out, "w") as f:
        f.write(f'<roblox version="4">{item("Folder", "MechaBayUpload", children=children)}</roblox>')
    print(len(info), "meshes,", sum(i["triangles"] for i in info), "triangles,", os.path.getsize(out) // 1000, "KB")


if __name__ == "__main__":
    main()
