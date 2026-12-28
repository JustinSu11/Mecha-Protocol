"""Lays the dock's pieces on the trim sheet of bay_textures.py (docs/maps/hangar-look.md).

python dock_skin.py <folder with the .glb files of dock.py> <out folder> writes the same files with new picture coordinates.
Shapes, names and sizes stay as dock.py made them. A flat face takes a material by its channel and its width: wide ones get
armor plates with seams and bolts, narrow ones the face of a beam, and small ones plain paint.
"""

import json
import math
import os
import random
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bay_textures import N, PX, ROWS  # noqa: E402

# Widest faces first: from which width in studs a face takes which row. The last one is for everything smaller.
DARK = [(9, "graphite"), (4.2, "beam"), (0, "plain graphite")]
LIGHTER = [(0, "edge")]
STEEL = [(0, "steel")]
ORANGE = [(9, "orange"), (0, "plain orange")]
BLACK = [(0, "dark")]
DECK = [(3, "grate"), (0, "plain graphite")]
CHANNELS = {
    "Primary": DARK,
    "Secondary": DECK,
    "Accent": ORANGE,
    "Hardware": LIGHTER,
    "Detail": STEEL,
    "Glow": [(0, "cool")],
    "DockFrame Secondary": ORANGE,
    "DockFrame Hardware": [(7, "beam"), (0, "edge")],
    "DockFrame Glow": [(0, "warm")],
    "DockDecks Glow": [(0, "warm")],
    "DockSpine Secondary": BLACK,
    "DockSpine Detail": BLACK,
    "DockDesk Primary": [(0, "plain graphite")],
    "DockDesk Secondary": BLACK,
    "DockProps Primary": [(0, "steel")],
    "DockProps Secondary": ORANGE,
    "DockProps Detail": BLACK,
    "DockFloor Hardware": STEEL,
}
# These lie on the floor and take the floor's picture, tinted.
FLOOR = {"DockFloor Primary": "#5b5f63", "DockFloor Secondary": "#7b8084"}


def read(path):
    """The meshes of a .glb by node name: points, normals and triangles."""
    raw = open(path, "rb").read()
    size = struct.unpack("<I", raw[12:16])[0]
    info, data, made = json.loads(raw[20 : 20 + size]), raw[28 + size :], {}

    def numbers(index):
        a = info["accessors"][index]
        view = info["bufferViews"][a["bufferView"]]
        kind = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "<u1"}[a["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        return np.frombuffer(data, kind, a["count"] * wide, view.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, wide)

    for node in info["nodes"]:
        if "mesh" in node:
            assert not {"translation", "rotation", "scale", "matrix"} & set(node), f"{path}: {node['name']} is moved"
            for p in info["meshes"][node["mesh"]]["primitives"]:
                made[node["name"]] = (numbers(p["attributes"]["POSITION"]), numbers(p["attributes"]["NORMAL"]), numbers(p["indices"]).reshape(-1, 3).astype(np.int64))
    return made


def write(path, meshes):
    """meshes: name to points, normals, uvs (counted from the top, as in glTF) and triangles."""
    data, views, accessors, nodes, list_ = b"", [], [], [], []

    def put(a, kind, code, target, bounds=False):
        nonlocal data
        a = np.ascontiguousarray(a)
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": a.nbytes, "target": target})
        more = {"min": a.min(0).tolist(), "max": a.max(0).tolist()} if bounds else {}
        accessors.append({"bufferView": len(views) - 1, "componentType": code, "count": a.size if kind == "SCALAR" else len(a), "type": kind, **more})
        data += a.tobytes() + b"\0" * (-a.nbytes % 4)
        return len(accessors) - 1

    for name, (points, normals, uvs, faces) in meshes.items():
        attributes = {"POSITION": put(points.astype("<f4"), "VEC3", 5126, 34962, True), "NORMAL": put(normals.astype("<f4"), "VEC3", 5126, 34962), "TEXCOORD_0": put(uvs.astype("<f4"), "VEC2", 5126, 34962)}
        list_.append({"name": name, "primitives": [{"attributes": attributes, "indices": put(faces.astype("<u4").reshape(-1), "SCALAR", 5125, 34963)}]})
        nodes.append({"name": name, "mesh": len(list_) - 1})
    info = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": list_, "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(data)}]}
    head = json.dumps(info, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(data)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(data), b"BIN\0") + data)


def flats(points, faces):
    """Triangles that share an edge and lie in one plane, as lists."""
    corner = {}
    weld = np.array([corner.setdefault(p, len(corner)) for p in map(tuple, np.round(points, 3))])
    a, b, c = (points[faces[:, k]].astype(np.float64) for k in range(3))
    out = np.cross(b - a, c - a)
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
    edges, root = {}, list(range(len(faces)))

    def top(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for t, (i, j, k) in enumerate(weld[faces]):
        for e in ((i, j), (j, k), (k, i)):
            e = (min(e), max(e))
            other = edges.setdefault(e, t)
            if other != t and out[other] @ out[t] > 0.9995:
                root[top(t)] = top(other)
    made = {}
    for t in range(len(faces)):
        made.setdefault(top(t), []).append(t)
    return [(ids, out[ids[0]]) for ids in made.values()]


def channel(piece, name):
    """A channel cut into several meshes is called Detail.001, Detail2 and so on."""
    name = name.split(".")[0].rstrip("0123456789")
    key = f"{piece} {name}"
    return key if key in CHANNELS or key in FLOOR else name


def skin(piece, name, points, normals, faces):
    """New points, normals, uvs and faces. Every flat face gets corners of its own."""
    key, pick = channel(piece, name), random.Random(f"{piece}{name}")
    if key in FLOOR:
        return points, normals, points[:, [0, 2]] / 128, faces
    source, uvs, made = [], [], []
    for ids, out in flats(points, faces):
        used, back = np.unique(faces[ids], return_inverse=True)
        at = points[used].astype(np.float64)
        # Along the longest edge that lies on the outline, so panels follow the beam they are on.
        best = max(((at[q] - at[p]) for t in back.reshape(-1, 3) for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))), key=lambda d: abs(d @ d) * (1.02 if max(abs(d)) ** 2 > 0.98 * (d @ d) else 1))
        along = best / max(np.linalg.norm(best), 1e-9)
        if along[np.argmax(np.abs(along))] < 0:
            along = -along
        up = np.cross(out, along)
        s, t = at @ along, at @ up
        long, high = np.ptp(s), np.ptp(t)
        if high > long:
            s, t, up, long, high = t, -s, -along, high, long
        # The picture's top is up on a wall, so its words can be read.
        if up[1] < -0.1:
            s, t = -s, -t
        # The board with the bay's number takes no words of its own.
        row = "plain graphite" if piece == "DockSpine" and high > 40 else next(r for least, r in CHANNELS[key] if high >= least)
        a, b = ROWS[row]
        a, b = a + 5, b - 5
        plain = b - a < 40
        scale = max(high * PX / (b - a), 1.0) if not plain else max(high * PX / (b - a), 1.0)
        # A wide face shows a whole row, so no plate is cut along its middle.
        if row in ("graphite", "orange", "beam"):
            scale = high * PX / (b - a)
        middle = (a + b) / 2
        u0 = pick.random()
        # As in bay.py: a short piece of a lamp keeps clear of the dark gaps between two lamps.
        wide = long * PX / scale
        if row in ("cool", "warm") and wide < 220:
            u0 = (int(u0 * 8) * 256 + 18 + u0 * 8 % 1 * (220 - wide)) / N
        source += used.tolist()
        uvs += list(zip(u0 + (s - s.min()) * PX / scale / N, (middle - (t - (t.min() + t.max()) / 2) * PX / scale) / N))
        made.append(back.reshape(-1, 3) + len(source) - len(used))
    return points[source], normals[source], np.array(uvs), np.concatenate(made)


def main():
    folder, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    total = 0
    for file in sorted(f for f in os.listdir(folder) if f.endswith(".glb")):
        piece = file[:-4]
        meshes = {name: skin(piece, name, *mesh) for name, mesh in read(os.path.join(folder, file)).items()}
        total += sum(len(m[3]) for m in meshes.values())
        assert all(np.isfinite(m[2]).all() and len(m[0]) < 60000 and len(m[3]) <= 20000 for m in meshes.values()), piece
        write(os.path.join(out, file), meshes)
        print(f"{piece:12} {len(meshes)} meshes, {sum(len(m[0]) for m in meshes.values()):6} corners, {sum(len(m[3]) for m in meshes.values()):6} triangles")
    print(total, "triangles")


if __name__ == "__main__":
    main()
