"""Writes what Studio needs to put the built models into the game: python models/kit/studio.py <out folder> <jobs folder>

Build the models first (build.py for each part, case.py for the crates) into the same out folder. This writes one
<Name>.json for each part and each crate, and index.json with all their names. Then, in a local copy of the place (never the
shared Team Create place), serve the jobs folder on this computer (python -m http.server 8790 in it) and run
models/kit/studio.luau in Studio, through the Studio MCP or the command bar. No API key is needed: Studio uploads each mesh
from the account that is signed in. studio.luau says what it builds.

Every mesh it uploads prints `MESH <model>.<channel> <asset ID>`. Put those into models/assets.json. A mesh with an ID there
is written without its points, and studio.luau reuses the upload, so anyone can rebuild the models in another copy of the
place without uploading again.

A showpiece can have pictures: TEXTURES in its build script names them by channel (color, bumps and glow, where it has
them), and they are PNG files in <out folder>/textures. Each goes into the jobs as tiles of its pixels, `<picture>_<number>`.
They print `MESH Image.<picture> <asset ID>` and go into assets.json the same way.
"""

import base64
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CRATES = {
    "Rustbox": "Rustbox",
    "Lockbox": "Lockbox",
    "Warden": "WardenCrate",
    "Doomsday": "DoomsdayCrate",
    "Contraband": "ContrabandCrate",
    "Kingpin": "KingpinCrate",
}
TYPES = {5126: "f", 5125: "I", 5123: "H", 5121: "B"}
# The pieces of a leg, as in kit.py. They bend, but they don't roll.
LEG = ("Thigh", "Shin", "Foot")
# A picture travels in squares of this many pixels. A script that carries more in one text is slow to load.
TILE = 256
# Justin allowed pictures on showpieces on 2026-12-22, as long as they are light. The number is Claude's choice.
LARGEST = 512
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read(path):
    with open(path, "rb") as f:
        data = f.read()
    length = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20 : 20 + length])
    binary = data[20 + length + 8 :]

    def accessor(index):
        a = gltf["accessors"][index]
        view = gltf["bufferViews"][a["bufferView"]]
        kind, width = TYPES[a["componentType"]], WIDTH[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        count = a["count"] * width
        values = struct.unpack_from(f"<{count}{kind}", binary, start)
        if a.get("normalized"):
            values = [v / (255 if kind == "B" else 65535) for v in values]
        return [values[i : i + width] for i in range(0, count, width)]

    return gltf, accessor


def srgb_hex(linear):
    out = []
    for c in linear[:3]:
        c = c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        out.append(round(max(0, min(1, c)) * 255))
    return "%02x%02x%02x" % tuple(out)


def listed(values):
    """The different values, and for each value its number in that list, from 0."""
    ids = {}
    numbers = [ids.setdefault(value, len(ids)) for value in values]
    return list(ids), numbers


def meshes_of(path, textured=False):
    """Each mesh of a .glb, with its points moved so its middle is at 0, and where that middle is."""
    gltf, accessor = read(path)
    found = []
    for node in gltf["nodes"]:
        if "mesh" not in node:
            continue
        move = node.get("translation", [0, 0, 0])
        points, normals, faces = [], [], []
        material = None
        joints, weights, uvs, colors = [], [], [], []
        for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
            start = len(points)
            points += [[p[i] + move[i] for i in range(3)] for p in accessor(primitive["attributes"]["POSITION"])]
            normals += accessor(primitive["attributes"]["NORMAL"])
            if "JOINTS_0" in primitive["attributes"]:
                joints += accessor(primitive["attributes"]["JOINTS_0"])
                weights += accessor(primitive["attributes"]["WEIGHTS_0"])
            if "TEXCOORD_0" in primitive["attributes"]:
                uvs += accessor(primitive["attributes"]["TEXCOORD_0"])
            if "COLOR_0" in primitive["attributes"]:
                colors += [srgb_hex(c) for c in accessor(primitive["attributes"]["COLOR_0"])]
            faces += [start + i[0] for i in accessor(primitive["indices"])]
            material = primitive.get("material", material)
        low = [min(p[i] for p in points) for i in range(3)]
        high = [max(p[i] for p in points) for i in range(3)]
        middle = [(a + b) / 2 for a, b in zip(low, high)]
        extras = node.get("extras", {})
        if len(faces) // 3 > 20000:
            raise SystemExit(f"{path}: a mesh is over Roblox's limit of 20,000 triangles")
        # Corners that share a point or a normal share one entry, which keeps the files small.
        point_ids, normal_ids, unique_points, unique_normals, corners = {}, {}, [], [], []
        for i in faces:
            p = tuple(round(points[i][k] - middle[k], 3) for k in range(3))
            n = tuple(round(normals[i][k], 3) for k in range(3))
            if p not in point_ids:
                point_ids[p] = len(unique_points)
                unique_points.append(p)
            if n not in normal_ids:
                normal_ids[n] = len(unique_normals)
                unique_normals.append(n)
            corners += [point_ids[p], normal_ids[n]]
        channel = extras.get("channel", node["name"].split(".")[-1])
        found.append(
            {
                "c": channel,
                "m": extras.get("material", "Metal"),
                "color": srgb_hex(gltf["materials"][material]["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1, 1])),
                "p": [round(x, 4) for x in middle],
                "v": [x for p in unique_points for x in p],
                "n": [x for n in unique_normals for x in n],
                "f": corners,
            }
        )
        if len(colors) == len(points):
            # A color for each corner, as numbers in a list of the different ones.
            found[-1]["k"], found[-1]["kf"] = listed([colors[i] for i in faces])
        if textured and len(uvs) == len(points):
            different, found[-1]["tf"] = listed([tuple(round(x, 4) for x in uvs[i]) for i in faces])
            found[-1]["t"] = [x for uv in different for x in uv]
        if joints:
            found[-1]["bones"], found[-1]["w"] = bones_of(gltf, accessor, node["skin"], middle, faces, corners, joints, weights)
        if "." in channel and channel.split(".")[1] not in LEG:
            # A piece that turns, such as Primary.Wheels1. This is how far across it is from its axle's end.
            found[-1]["roller"] = round(max(high[1] - low[1], high[2] - low[2]), 3)
    return found


def bones_of(gltf, accessor, skin, middle, faces, corners, joints, weights):
    """The bones that move this mesh, as [name, x, y, z] from its middle, and for each of its points the numbers of its bones,
    from 0, each followed by its weight."""
    skin = gltf["skins"][skin]
    found, of_point = [], {}
    for i, corner in zip(faces, corners[::2]):
        if corner in of_point:
            continue
        pairs = []
        for joint, weight in zip(joints[i], weights[i]):
            # A weight can be stored as a whole number.
            weight = weight / 65535 if isinstance(weight, int) else weight
            if weight > 0.005:
                if joint not in found:
                    found.append(joint)
                pairs += [found.index(joint), round(weight, 2)]
        of_point[corner] = pairs
    places = []
    for joint in found:
        node = gltf["nodes"][skin["joints"][joint]]
        places.append([node["name"], *(round(a - b, 4) for a, b in zip(node.get("translation", [0, 0, 0]), middle))])
    return places, [of_point[i] for i in range(len(of_point))]


def to_gltf(v):
    """A position or direction from Blender (Z up) in the coordinates of the .glb and of Roblox (Y up, front -Z)."""
    return [v[0], v[2], -v[1]]


def model(name, meshes, assets):
    for mesh in meshes:
        known = assets.get(f"{name}.{mesh['c']}")
        if known:
            mesh["asset"] = known
            del mesh["v"], mesh["n"], mesh["f"]
            for key in ("w", "k", "kf", "t", "tf"):
                mesh.pop(key, None)
    return {"name": name, "meshes": meshes}


def constants(file, names=("SIZE", "OPEN")):
    """Constants from a build script, read without Blender: SIZE and OPEN of a crate, or MUZZLE of a gun."""
    import ast

    tree = ast.parse(open(os.path.join(HERE, "parts", f"{file}.py")).read())
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            found[node.targets[0].id] = ast.literal_eval(node.value)
    return [found.get(name) for name in names]


def dress(part, textures, shine, effects, folder, jobs, assets):
    """Adds the pictures of a showpiece to its meshes, and writes those that aren't uploaded yet, with the ones of its effects."""
    from PIL import Image

    wanted = list(effects)
    for mesh in part["meshes"]:
        pictures = textures.get(mesh["c"])
        if not pictures:
            continue
        mesh["look"] = {kind: picture for kind, picture in zip(("color", "normal", "glow"), pictures) if picture}
        if mesh["c"] in shine:
            color, strength = shine[mesh["c"]]
            mesh["look"]["tint"], mesh["look"]["strength"] = color, strength
        wanted += filter(None, pictures)
    part["images"] = {}
    for picture in dict.fromkeys(wanted):
        if f"Image.{picture}" in assets:
            part["images"][picture] = {"asset": assets[f"Image.{picture}"]}
            continue
        image = Image.open(os.path.join(folder, f"{picture}.png")).convert("RGBA")
        if max(image.size) > LARGEST:
            raise SystemExit(f"{picture}: a picture of a showpiece is at most {LARGEST} pixels wide and high")
        tiles = 0
        for y in range(0, image.height, TILE):
            for x in range(0, image.width, TILE):
                tile = image.crop((x, y, min(x + TILE, image.width), min(y + TILE, image.height)))
                data = base64.b64encode(tile.tobytes()).decode()
                tiles += 1
                write(jobs, f"{picture}_{tiles}", {"x": x, "y": y, "wide": tile.width, "high": tile.height, "data": data})
        part["images"][picture] = {"wide": image.width, "high": image.height, "tiles": tiles}


def write(folder, name, job):
    with open(os.path.join(folder, f"{name}.json"), "w") as f:
        json.dump(job, f, separators=(",", ":"))


def main():
    out, jobs = sys.argv[1:3]
    os.makedirs(jobs, exist_ok=True)
    path = os.path.join(HERE, "assets.json")
    assets = json.load(open(path)) if os.path.exists(path) else {}
    names = []
    folder = os.path.join(out, "parts")
    for file in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if file.endswith(".glb"):
            name = file[:-4]
            muzzle, textures, shine, effects = constants(name, ("MUZZLE", "TEXTURES", "SHINE", "EFFECTS"))
            part = model(name, meshes_of(os.path.join(folder, file), bool(textures)), assets)
            if textures:
                dress(part, textures, shine or {}, effects or [], os.path.join(out, "textures"), jobs, assets)
            if muzzle:
                part["muzzle"] = to_gltf(muzzle)
            write(jobs, name, {"part": part})
            names.append(name)
    folder = os.path.join(out, "crates")
    for crate, file in CRATES.items():
        body, lid = os.path.join(folder, f"{crate}.glb"), os.path.join(folder, f"{crate}Lid.glb")
        if not os.path.exists(body) or not os.path.exists(lid):
            continue
        size, opening = constants(file)
        bottom = [0, 0, -size[2] / 2]
        kind, *how = opening
        job = {"name": crate}
        if kind == "turn":
            job["hinge"] = to_gltf([h - b for h, b in zip(how[0], bottom)])
            job["axis"], job["angle"] = to_gltf(how[1]), how[2]
        else:
            job["hinge"], job["slide"] = [0, 0, 0], to_gltf(how[0])
        # Not the bare name: the uploads of the first crates, which these replaced, still have those keys in Studio.
        job["body"] = model(f"{crate}Case", meshes_of(body), assets)
        job["lid"] = model(f"{crate}CaseLid", meshes_of(lid), assets)
        write(jobs, file, {"crate": job})
        names.append(file)
    with open(os.path.join(jobs, "index.json"), "w") as f:
        json.dump(names, f)
    print(f"wrote {len(names)} jobs to {jobs}")


if __name__ == "__main__":
    main()
