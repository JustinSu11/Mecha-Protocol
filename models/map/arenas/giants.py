"""The dead mechs and the stacks of cars of maps 2 to 8, in the places of the first arena's.

    python3 -W ignore giants.py <map>

shared/husks.py and shared/scrap_cars.py make them. The first arena keeps its own ones, so nothing is renamed: a map's pieces.json has
models with the names of the first arena's (`LostMech1`, `CarHillLow`, `ScrapHeap`), and the ones of the map win, as its plants do.
pieces.py does it at its end, and doing it twice changes nothing.

The dead mechs lie differently than the old ones, so they have solid shapes of their own. `stand_in` puts those into wrecks.FIXED too, for
everything that asks whether a mech gets past them. A stack of cars keeps the shapes of the old one.
"""

import functools
import json
import os
import struct
import subprocess
import sys

import folders  # isort: skip
import arena_export
import arena_far
import numpy as np
import wrecks
from mathutils import Matrix
from scipy import ndimage
from wrecks import GROW

HUSKS = range(1, 6)
# Which paint of the first arena each color of theirs gets. Those have a picture with rust, dirt and scratches, and bare metal below.
HUSK = {
    "void": "dark",
    "iron": "joint",
    "steel": "titan",
    "edge": "bone",
    "rust": "rusted",
    "scab": "rusted",
    "soil": "sand",
    "stone": "stone",
}
WORN = {
    1: {"body": "orange", "trim": "bone"},
    2: {"body": "bone", "trim": "red"},
    3: {"body": "faded", "trim": "ochre"},
    4: {"body": "teal", "trim": "bone"},
    5: {"body": "ochre", "trim": "slate"},
}
CARS = {
    "B34D34": "orange",
    "F6B534": "ochre",
    "618A8F": "faded",
    "F4EEE0": "bone",
    "596D82": "blue",
    "874034": "red",
    "638172": "sage",
    "182530": "dark",
    "22303A": "dark",
    "191B1E": "joint",
    "242223": "joint",
    "868073": "titan_pale",
}
# So many studs one tile of the paint's picture covers, as on the first arena's wrecks. On a car, a tile is about three cars long.
TILE, CAR_TILE = 137, 40
# The solid shapes of a dead mech: how large the cells are that they are made of, how many boxes there are at most, and how high
# over the ground a part may hang and still be solid down to it. Under an arm that hangs higher a mech passes.
STEP, BOXES, HANGS = 12, 18, 84
# The boxes of one mech all stand the same way round: the one of these, in degrees, that fits it best.
WAYS = range(0, 90, 15)
# A box may stick out of the mech by this share of what it covers.
EMPTY = 1.3
# How many cells of ground, times how far they are from the old mech's in studs of the plan, a new one may take that another kind wouldn't.
# Cells where a mech has little room beside it count five times.
OTHER, LITTLE = 8000, 90
# A dead mech of The Caldera stood where the new and wider one made two ways half as long again, in 36 of 40 matches. A hundred studs
# further on nothing gets longer: the place it had, and the one it has now with its height.
# On Watch Hill one closed the way out of a lift together with the trees and stones around it.
MOVED = {(-1514, -663): (-1415, -762, 3.6), (1891, 1358): (1951, 1462, -0.3)}
# Two stacks of cars stand where the old heap was: which, how far from its middle, and how far they are turned.
HEAP = (("CarHillHigh", -66, 12, 8), ("CarHillLow", 96, -34, -24))


def made(script, name):
    """The .glb of one of the shared models. Its script runs if it is newer."""
    path = folders.OUT / "shared" / "map" / "large" / f"{name}.glb"
    source = folders.HERE / "shared" / script
    if not path.exists() or path.stat().st_mtime < source.stat().st_mtime:
        subprocess.run([sys.executable, source, "--", folders.OUT / "shared"], check=True, capture_output=True)
    return path


def read(path):
    """The meshes of a .glb by their names: places, normals and triangles. It has them in studs, y up, as the game does."""
    raw = path.read_bytes()
    size = struct.unpack("<I", raw[12:16])[0]
    about, data = json.loads(raw[20 : 20 + size]), raw[28 + size :]

    def values(index):
        item = about["accessors"][index]
        view = about["bufferViews"][item["bufferView"]]
        kind = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[item["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[item["type"]]
        start = view.get("byteOffset", 0) + item.get("byteOffset", 0)
        return np.frombuffer(data, kind, item["count"] * wide, start).reshape(-1, wide)

    assert all({*node} <= {"mesh", "name"} for node in about["nodes"]), f"{path.name} has nodes that move its meshes"
    found = {}
    for node in about["nodes"]:
        (part,) = about["meshes"][node["mesh"]]["primitives"]
        own = part["attributes"]
        triangles = values(part["indices"]).reshape(-1, 3).astype(int)
        found[node["name"]] = (values(own["POSITION"]), values(own["NORMAL"]), triangles)
    return found


def wrapped(places, normals, triangles, tile):
    """The same mesh with a picture laid on it from the side that each triangle faces, in tiles of so many studs."""
    corners = places[triangles]
    axis = np.abs(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])).argmax(1)
    keys, index = np.unique(triangles * 3 + axis[:, None], return_inverse=True)
    old, side = keys // 3, keys % 3
    p = places[old]
    flat = np.choose(side[:, None], [p[:, [2, 1]], p[:, [0, 2]], p[:, [0, 1]]])
    return p.tolist(), normals[old].tolist(), (flat * (1, -1) / tile).tolist(), index.reshape(-1, 3).tolist()


@functools.cache
def husk(kind):
    """The meshes of a dead mech in the middle of the ground that the old one lay on."""
    old = np.concatenate([np.array(mesh[2]) for mesh in wrecks.pieces(wrecks.lost_mech(kind), GROW)])
    own = read(made("husks.py", f"Husk{kind}"))
    box = np.concatenate([places for places, _, _ in own.values()])
    move = ((old.min(0) + old.max(0)) - (box.min(0) + box.max(0))) / 2 * (1, 0, 1)
    return {name: (places + move, normals, triangles) for name, (places, normals, triangles) in own.items()}


def columns(meshes, way):
    """How high a mech is solid over each cell of the ground around it, and where the first cell is. The cells are turned by `way`."""
    spots, cos, sin = [], np.cos(np.radians(way)), np.sin(np.radians(way))
    for places, _, triangles in meshes:
        a, b, c = (places[triangles[:, k]] for k in range(3))
        count = np.maximum(2, np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2 / 9).astype(int)
        which = np.repeat(np.arange(len(triangles)), count)
        share = np.random.default_rng(1).random((len(which), 2))
        share = np.where(share.sum(1, keepdims=True) > 1, 1 - share, share)
        spots.append(a[which] + share[:, :1] * (b - a)[which] + share[:, 1:] * (c - a)[which])
    spots = np.concatenate(spots)
    spots = spots[spots[:, 1] > 0] @ np.array([[cos, 0, -sin], [0, 1, 0], [sin, 0, cos]])
    first = np.floor(spots.min(0) / STEP).astype(int) * (1, 0, 1)
    cells = np.floor(spots / STEP).astype(int) - first
    full = np.zeros(cells.max(0) + 1, bool)
    full[tuple(cells.T)] = True
    high = np.zeros((full.shape[0], full.shape[2]), int)
    for x, z in np.ndindex(high.shape):
        found = np.flatnonzero(full[x, :, z])
        if len(found) and found[0] * STEP < HANGS:
            high[x, z] = found[-1] + 1
    return high, first


def boxes(high, first):
    """At most BOXES boxes from the ground up that cover these columns: again and again the one that covers most of what is left. First
    comes the share of the columns that they cover."""
    left, found = high.copy(), []
    wide = len(high)
    for _ in range(BOXES):
        best = (0, None)
        for level in np.unique(left[left > 0]):
            # What such a box would cover, less what of it is empty, summed up so that every rectangle is four look-ups.
            worth = np.minimum(left, level) - EMPTY * np.maximum(level - np.maximum(high, 0), 0)
            total = np.pad(worth.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
            for x0 in range(wide):
                strip = total[x0 + 1 :] - total[x0]
                gain = np.triu(strip[:, None, :] - strip[:, :, None])
                x1, z0, z1 = np.unravel_index(gain.argmax(), gain.shape)
                if gain[x1, z0, z1] > best[0]:
                    best = (gain[x1, z0, z1], (x0, x0 + x1 + 1, z0, z1, level))
        # What is smaller than a car is no cover, and a mech walks through it.
        if best[1] is None or best[0] < 30:
            break
        x0, x1, z0, z1, level = best[1]
        found.append(best[1])
        cut = left[x0:x1, z0:z1]
        cut[cut <= level] = 0
    under, share = 20, 1 - left.sum() / high.sum()
    return share, [
        {
            "size": ((x1 - x0) * STEP, (z1 - z0) * STEP, level * STEP + under),
            "middle": (
                (x0 + x1) / 2 * STEP + first[0] * STEP,
                (z0 + z1) / 2 * STEP + first[2] * STEP,
                (level * STEP - under) / 2,
            ),
        }
        for x0, x1, z0, z1, level in found
    ]


@functools.cache
def solid(kind):
    """The solid shapes of a dead mech, as those of a wreck: z up, y north, in studs of the plan."""
    kept = folders.OUT / "shared" / f"solid{kind}.json"
    source = made("husks.py", f"Husk{kind}")
    if not kept.exists() or kept.stat().st_mtime < max(source.stat().st_mtime, os.stat(__file__).st_mtime):
        fits = [(*boxes(*columns(husk(kind).values(), way)), way) for way in WAYS]
        _, best, way = max(fits, key=lambda fit: fit[0])
        kept.write_text(json.dumps({"way": way, "boxes": best}, default=float))
    fit = json.loads(kept.read_text())
    return [
        {
            "shape": "Block",
            "size": [v / GROW for v in box["size"]],
            "frame": wrecks.turn(-fit["way"])
            @ Matrix.Translation((box["middle"][0] / GROW, -box["middle"][1] / GROW, box["middle"][2] / GROW)),
        }
        for box in fit["boxes"]
    ]


def dead_mech(kind):
    """A new dead mech in the form of the first arena's wrecks."""
    mech, paints = wrecks.Wreck(f"LostMech{kind}", 60 + kind), HUSK | WORN[kind]
    mech.solid = solid(kind)
    for index, (mesh, (places, _, triangles)) in enumerate(husk(kind).items()):
        points = (places[:, [0, 2, 1]] * (1, -1, 1) / GROW).tolist()
        flat = [((0, 0),) * 3] * len(triangles)
        mech.meshes[paints[mesh.split("_")[1]], index * 1e-9] = (points, triangles.tolist(), flat, [])
    return mech


def stand_in():
    """From here on, the dead mechs of wrecks.FIXED are the new ones."""
    wrecks.FIXED.update({f"lost_mech_{kind}": functools.partial(dead_mech, kind) for kind in HUSKS})


@functools.cache
def footprint(kind, is_new):
    """Where a dead mech keeps others from walking, as places on the ground around its middle, 4 studs of the plan apart."""
    kept = folders.OUT / "shared" / f"old{kind}.json"
    if is_new:
        solids = solid(kind)
    elif kept.exists():
        solids = [{**box, "frame": Matrix(box["frame"])} for box in json.loads(kept.read_text())]
    else:
        solids = [{"size": [*box["size"]], "frame": box["frame"]} for box in wrecks.lost_mech(kind).solid]
        kept.write_text(json.dumps([{**box, "frame": [[*row] for row in box["frame"]]} for box in solids]))
    spots = []
    for box in solids:
        across = [np.linspace(-size / 2, size / 2, max(2, int(size / 3) + 1)) for size in box["size"]]
        spots.append(
            np.array(np.meshgrid(*across)).reshape(3, -1).T @ np.array(box["frame"])[:3, :3].T
            + box["frame"].translation
        )
    return np.unique(np.round(np.concatenate(spots)[:, :2] / arena_export.CELL), axis=0) * arena_export.CELL


def settled(run, things):
    """The things of fixed.json or open.json with each dead mech turned, or changed for another one, so that it fills the ground of the old
    one there as well as it can. The ways around that were wide enough for every mech, and next to a cliff they were not wider."""
    land, cell, radius = np.load(run + "land.npz"), arena_export.CELL, arena_export.RADIUS
    slope = np.hypot(*np.gradient(ndimage.gaussian_filter(land["h"], 1), cell))
    shut = slope > 0.8
    side = len(shut)
    cells = lambda spots: tuple(np.clip(((spots[:, k] + radius) / cell).astype(int), 0, side - 1) for k in (1, 0))
    axis = (np.arange(-30, 31)) * cell
    disk = np.array(np.meshgrid(axis, axis)).reshape(2, -1).T
    for x, y, r, _ in np.load(run + "solids.npy"):
        shut[cells(disk[np.hypot(*disk.T) <= r] + (x, y))] = True
    room = ndimage.distance_transform_edt(~shut) * cell
    done = []
    for thing in things:
        if not str(thing.get("piece")).startswith("lost_mech_"):
            done.append(thing)
            continue
        at, kind = thing["at"], int(thing["piece"][-1])
        at = [*MOVED.get((round(at[0]), round(at[1])), at[:3]), *at[3:]]
        frame = Matrix((at[3:6], at[6:9], at[9:12]))
        place = lambda spots, turn, frame=frame, at=at: spots @ np.array(frame @ turn.to_3x3())[:2, :2].T + at[:2]
        old = np.zeros_like(shut)
        old[cells(place(footprint(kind, False), wrecks.turn(0)))] = True
        far = ndimage.distance_transform_edt(~old) * cell
        fits = []
        for other in HUSKS:
            for angle in range(0, 360, 30):
                rows = cells(place(footprint(other, True), wrecks.turn(angle)))
                over = np.maximum(far[rows] - cell, 0)
                fits.append(
                    ((over * np.where(room[rows] < LITTLE, 5, 1)).sum() + OTHER * (other != kind), other, angle)
                )
        _, other, angle = min(fits)
        turned = frame @ wrecks.turn(angle).to_3x3()
        done.append(
            {**thing, "piece": f"lost_mech_{other}", "at": [*at[:3], *(round(v, 4) for row in turned for v in row)]}
        )
    return done


def add(name):
    run = folders.run(name)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    with np.load(run + "meshes.npz") as file:
        kept = {key: file[key] for key in file.files if not key.startswith(("Husk", "ScrapCars"))}
    own = {f"LostMech{kind}" for kind in HUSKS} | {*wrecks.HILLS, "ScrapHeap"}
    pieces["models"] = [model for model in pieces["models"] if model["name"] not in own]

    def model(title, about, meshes, tile):
        meshes = [(mesh, paint, *wrapped(*shape, tile)) for mesh, paint, shape in meshes]
        about["meshes"] = [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in meshes]
        pieces["models"].append(about)
        wrecks.save(run + f"glb/map/large/{title}.glb", meshes)
        for mesh, _, *shape in meshes:
            kept.update({f"{mesh}.{key}": np.array(values) for key, values in zip(arena_far.SHAPE, shape)})

    for kind in HUSKS:
        paints = HUSK | WORN[kind]
        meshes = [(mesh, paints[mesh.split("_")[1]], shape) for mesh, shape in husk(kind).items()]
        model(f"Husk{kind}", {"group": "fixed", **wrecks.describe(dead_mech(kind), GROW)}, meshes, TILE)
    for old in wrecks.HILLS:
        new = old.replace("CarHill", "ScrapCars")
        # The same color has the same name in all three of them.
        own = {mesh.removeprefix("Salvage"): shape for mesh, shape in read(made("scrap_cars.py", new)).items()}
        meshes = [(f"{new}_{color}", CARS[color], shape) for color, shape in own.items()]
        about = {"group": "hill", "name": old, "material": "Metal", "solid": [], "scrap": []}
        model(new, about, meshes, CAR_TILE)

    # The heap is two of the stacks, with their solid shapes, and the machines beside it stay.
    heap = wrecks.scrap_heap()
    about = {"group": "fixed", **wrecks.describe(heap, GROW), "meshes": [], "solid": []}
    for old, x, z, turned in HEAP:
        at = Matrix.Translation((x / GROW, -z / GROW, 0)) @ wrecks.turn(turned)
        stack = wrecks.Wreck("Stack", 1)
        stack.solid = [{**box, "frame": at @ box["frame"]} for box in wrecks.car_hill(old).solid]
        about["solid"] += wrecks.describe(stack, GROW)["solid"]
        frame = wrecks.frame(at)
        about["rocks"].append({"piece": old, "at": [round(v * GROW, 3) for v in frame[:3]] + frame[3:]})
    pieces["models"].append(about)
    np.savez_compressed(run + "meshes.npz", **kept)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    print(name, "has the new dead mechs and stacks of cars")


if __name__ == "__main__":
    add(sys.argv[1])
