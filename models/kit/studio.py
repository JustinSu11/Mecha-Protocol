"""Writes what Studio needs to put the built models into the game: python models/kit/studio.py <out folder> <jobs folder>

Build the models first (build.py for each part, case.py for the crates) into the same out folder. This writes one
<Name>.json for each part and each crate, and index.json with all their names. Then, in a local copy of the place (never the
shared Team Create place), serve the jobs folder on this computer (python -m http.server 8790 in it) and run
models/kit/studio.luau in Studio, through the Studio MCP or the command bar. No API key is needed: Studio uploads each mesh
from the account that is signed in. studio.luau says what it builds.

Every mesh it uploads prints `MESH <model>.<channel> <asset ID>`. Put those into models/assets.json. A mesh with an ID there
is written without its points, and studio.luau reuses the upload, so anyone can rebuild the models in another copy of the
place without uploading again.
"""

import json
import os
import struct
import sys
import zlib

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
ARM = ("Upper", "Fore", "Hand")  # the same for a punching arm
# The pieces that the scene of a part moves, as in kit.py.
LOOSE = ("HaloA", "HaloB", "LawA", "LawB", "LampA", "LampB", "Slide")
# The fan of a hover pad. src/client/Walk.luau spins it.
FAN = "Fan"
# The pieces of a track's belt, as in remake.py. src/client/Walk.luau runs them.
BELT = ("Belt0", "Belt1", "Belt2", "Belt3")
# The piece of a showpiece that the game turns upright, as in bones.py. The rest is its foot.
SCENE = "Scene"
# What holds a wheel. src/shared/Fork.luau keeps it still.
FORK = "Fork"
# What comes after the name of a showpiece for its full model with bones, as in src/shared/Upright.luau.
FULL = "Full"
# The pictures of a look, next to its .glb as <look><picture>.png. studio.luau says what each becomes.
PICTURES = ("Grid", "Band")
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


def meshes_of(path):
    """Each mesh of a .glb, with its points moved so its middle is at 0, and where that middle is."""
    gltf, accessor = read(path)
    found = []
    for node in gltf["nodes"]:
        if "mesh" not in node:
            continue
        move = node.get("translation", [0, 0, 0])
        points, normals, faces = [], [], []
        material = None
        joints, weights, colors = [], [], []
        for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
            start = len(points)
            points += [[p[i] + move[i] for i in range(3)] for p in accessor(primitive["attributes"]["POSITION"])]
            normals += accessor(primitive["attributes"]["NORMAL"])
            if "JOINTS_0" in primitive["attributes"]:
                joints += accessor(primitive["attributes"]["JOINTS_0"])
                weights += accessor(primitive["attributes"]["WEIGHTS_0"])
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
            if any(x != x for x in n):
                # A triangle without an area has no direction, and Roblox refuses the whole mesh for it.
                n = (0.0, 1.0, 0.0)
            if p not in point_ids:
                point_ids[p] = len(unique_points)
                unique_points.append(p)
            if n not in normal_ids:
                normal_ids[n] = len(unique_normals)
                unique_normals.append(n)
            corners += [point_ids[p], normal_ids[n]]
        channel = extras.get("channel", node["name"].split(".")[-1])
        if extras.get("scene"):
            channel += f".{SCENE}"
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
        if not extras.get("shadow", True):
            found[-1]["flat"] = True
        if extras.get("clear"):
            found[-1]["clear"] = extras["clear"]
        if len(colors) == len(points):
            # A color for each corner, as numbers in a list of the different ones.
            found[-1]["k"], found[-1]["kf"] = listed([colors[i] for i in faces])
        if "belt" in extras:
            # Where it turns, from its middle, whether it runs backward, and one link in studs, in radians and on the ground.
            *pivot, back, slide, turn, pitch = extras["belt"]
            pivot = [round(a - b, 4) for a, b in zip(to_gltf(pivot), middle)]
            found[-1]["belt"] = {"at": pivot, "back": back, "slide": round(slide, 4), "turn": round(turn, 5), "pitch": round(pitch, 4)}
        if joints:
            found[-1]["bones"], found[-1]["w"] = bones_of(gltf, accessor, node["skin"], middle, faces, corners, joints, weights)
        if "." in channel and channel.split(".")[1] not in (*LEG, *ARM, *LOOSE, *BELT, SCENE, FORK, FAN):
            # A piece that turns, such as Primary.Wheels1. This is how far across it is from its axle's end.
            found[-1]["roller"] = round(extras.get("roller") or max(high[1] - low[1], high[2] - low[2]), 3)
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


def picture_of(path, piece):
    """A picture of one color, as models/looks/Blueprint.py writes it: how solid its spots are, row by row, as pairs of a
    value and how many spots in a row have it."""
    with open(path, "rb") as f:
        data = f.read()
    at, packed = 8, b""
    while at < len(data):
        length, kind = struct.unpack(">I4s", data[at : at + 8])
        if kind == b"IHDR":
            size = struct.unpack(">I", data[at + 8 : at + 12])[0]
        elif kind == b"IDAT":
            packed += data[at + 8 : at + 8 + length]
        at += length + 12
    rows, wide = zlib.decompress(packed), 1 + 4 * size
    runs = []
    for y in range(size):
        row = rows[y * wide : (y + 1) * wide]
        if row[0] != 0 or row[1:4] * size != b"".join(row[i : i + 3] for i in range(1, wide, 4)):
            raise SystemExit(f"{path}: not a plain picture of one color")
        for solid in row[4::4]:
            if runs and runs[-2] == solid:
                runs[-1] += 1
            else:
                runs += [solid, 1]
    return {"c": piece, "size": size, "color": rows[1:4].hex(), "runs": runs}


def model(name, meshes, assets):
    for mesh in meshes:
        known = assets.get(f"{name}.{mesh['c']}")
        if known:
            mesh["asset"] = known
            del mesh["v"], mesh["n"], mesh["f"]
            for key in ("w", "k", "kf"):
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
            part = model(name, meshes_of(os.path.join(folder, file)), assets)
            [muzzle] = constants(name.removesuffix(FULL).removesuffix("Left"), ("MUZZLE",))
            if muzzle:
                x, y, z = muzzle
                part["muzzle"] = to_gltf((-x if name.removesuffix(FULL).endswith("Left") else x, y, z))
            write(jobs, name, {"part": part})
            names.append(name)
    # Models that the game moves around next to a part. They go into PartModels too.
    folder = os.path.join(out, "effects")
    for file in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if file.endswith(".glb"):
            write(jobs, file[:-4], {"part": model(file[:-4], meshes_of(os.path.join(folder, file)), assets)})
            names.append(file[:-4])
    # The plants and other pieces of the mech looks: every mesh keeps the place it had around its origin.
    folder = os.path.join(out, "looks")
    for file in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if file.endswith(".glb"):
            name = f"{file[:-4]}Look"
            look = model(name, meshes_of(os.path.join(folder, file)), assets)
            look["pictures"] = []
            for piece in PICTURES:
                path = os.path.join(folder, f"{file[:-4]}{piece}.png")
                known = assets.get(f"{name}.{piece}")
                if known:
                    look["pictures"].append({"c": piece, "asset": known})
                elif os.path.exists(path):
                    look["pictures"].append(picture_of(path, piece))
            write(jobs, name, {"look": look})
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
