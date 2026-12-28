"""Puts the hand-painted models on a map: python3 painted.py <map> [page]

Each rock, dead mech and stack of cars has one picture, painted along its own planes (paint/). This takes the painted shapes from
<folders.OUT>/painted/<map>/ and painted/all/ (name.npz: v, t, uv, n and region, z up, in studs; name.png), cuts them into pages of at
most `page` pixels and 20,000 triangles, and writes them into the map's pieces.json and meshes.npz in the place of the model that has
the same name. A rock of the first arena gets a model of its own here, which wins on this map only. The pages are PNG files in
<map>/painted/, and a mesh's paint is "painted_" and its page.

The upload wants pages of 2,048. Studio's pictures from memory have at most 1,024 pixels, so the test plugin asks for those.
"""

import json
import math
import shutil
import sys

import folders
import numpy as np
from PIL import Image

# Pixels around each plane on its page, so that no color bleeds in from the next one.
GAP = 4
# At most this many triangles in a mesh, with room for what Roblox counts twice.
MOST = 18_000
# The largest side of a mesh, in studs.
WIDE = 2_000
# Pictures that several models share, and that stay whole: the crushed cars are copies of a few painted ones.
SHARED = {"CarHillLow": "Cars", "CarHillWide": "Cars", "CarHillHigh": "Cars"}


def game(values):
    """From z up, as Blender has it, to y up."""
    return np.stack([values[..., 0], values[..., 2], -values[..., 1]], axis=-1)


def mesh(places, normals, uvs):
    """One mesh of loose corners, each three of them a triangle, with equal corners joined."""
    whole = np.concatenate([np.round(places, 3), np.round(normals, 3), np.round(uvs, 5)], axis=-1).reshape(-1, 8)
    corners, back = np.unique(whole, axis=0, return_inverse=True)
    triangles = back.reshape(-1, 3)
    kept = (np.diff(np.sort(triangles, axis=1), axis=1) > 0).all(1)
    return corners[:, :3], corners[:, 3:6], corners[:, 6:], triangles[kept]


def halves(middles):
    """Which half of a model each triangle belongs to, along the longer side, if the model is too wide for one mesh."""
    size = np.ptp(middles, axis=0)
    axis = int(np.argmax(size))
    if size[axis] <= WIDE:
        return np.zeros(len(middles), int)
    return (middles[:, axis] > np.median(middles[:, axis])).astype(int)


def pages(shape, picture, page):
    """The planes of a painted model on pages of `page` pixels: the picture and the mesh of each."""
    v, t, n, uv, region = (shape[key] for key in ("v", "t", "n", "uv", "region"))
    size = len(picture)
    spots = np.stack([uv[..., 0], 1 - uv[..., 1]], axis=-1).astype(float) * size
    if size <= page and len(t) <= MOST:
        return [(picture, mesh(game(v[t]), game(n), uv))]
    side = halves(v[t].mean(1))
    boxes = {}
    for r in np.unique(region):
        own = spots[region == r].reshape(-1, 2)
        low = np.floor(own.min(0)).astype(int) - GAP
        boxes[r] = (low, np.ceil(own.max(0)).astype(int) + GAP, round(side[region == r].mean()))
    count = np.bincount(region)
    sheets, place = [], {}
    for r in sorted(boxes, key=lambda r: -(boxes[r][1] - boxes[r][0])[1]):
        low, high, half = boxes[r]
        share = min(1, (page - 1) / (high - low).max())
        wide, tall = (math.ceil(value * share) for value in high - low)
        for index, sheet in enumerate(sheets):
            if sheet["half"] != half or sheet["load"] + count[r] > MOST:
                continue
            shelf = next((s for s in sheet["shelves"] if s[1] >= tall and s[2] + wide <= page), None)
            used = sum(s[1] for s in sheet["shelves"])
            if shelf is None and used + tall <= page:
                shelf = [used, tall, 0]
                sheet["shelves"].append(shelf)
            if shelf is not None:
                break
        else:
            shelf = [0, tall, 0]
            sheets.append({"half": half, "load": 0, "shelves": [shelf]})
            index = len(sheets) - 1
        place[r] = (index, shelf[2], shelf[0], share)
        shelf[2] += wide
        sheets[index]["load"] += count[r]
    done = []
    for index in range(len(sheets)):
        drawn, mine, moved = np.zeros((page, page, 3), np.uint8), np.zeros(len(t), bool), spots.copy()
        for r, (sheet, x, y, share) in place.items():
            if sheet != index:
                continue
            low, high, _ = boxes[r]
            rows, columns = (np.clip(np.arange(low[k], high[k]), 0, size - 1) for k in (1, 0))
            cut = picture[np.ix_(rows, columns)]
            if share < 1:
                wide, tall = (math.ceil(value * share) for value in high - low)
                cut = np.asarray(Image.fromarray(cut).resize((wide, tall), Image.LANCZOS))
            cut = cut[: page - y, : page - x]
            drawn[y : y + cut.shape[0], x : x + cut.shape[1]] = cut
            faces = region == r
            mine |= faces
            moved[faces] = (spots[faces] - low) * share + [x, y]
        flat = moved[mine] / page
        flat[..., 1] = 1 - flat[..., 1]
        done.append((drawn, mesh(game(v[t[mine]]), game(n[mine]), flat)))
    return done


def stacked(shape):
    """The meshes of a model whose picture is shared and stays whole, cut from one side to the other."""
    v, t, n, uv = (shape[key] for key in ("v", "t", "n", "uv"))
    order = np.argsort(v[t].mean(1)[:, 0])
    parts = [order[start : start + MOST] for start in range(0, len(order), MOST)]
    return [mesh(game(v[t[part]]), game(n[part]), uv[part]) for part in parts]


def add(name, page=2048):
    run = folders.run(name)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    with open(folders.HERE / "shared" / "rock_models.json") as file:
        first = json.load(file)
    with np.load(run + "meshes.npz") as file:
        kept = {key: file[key] for key in file.files if not key.startswith("Painted")}
    out = folders.OUT / name / "painted"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    models = {model["name"]: model for model in pieces["models"]}
    count = 0
    for folder in ("all", name):
        for path in sorted((folders.OUT / "painted" / folder).glob("*.npz")):
            title = path.stem
            if title not in models and title not in first:
                continue
            with np.load(path) as file:
                shape = {key: file[key] for key in file.files}
            parts = []
            if title in SHARED:
                sheet = f"Painted{SHARED[title]}"
                if not (out / f"{sheet}.png").exists():
                    Image.open(path.with_name(f"{SHARED[title]}.png")).convert("RGB").resize((page, page)).save(
                        out / f"{sheet}.png"
                    )
                parts = [(sheet, made) for made in stacked(shape)]
            else:
                picture = np.asarray(Image.open(path.with_suffix(".png")).convert("RGB"))
                for index, (drawn, made) in enumerate(pages(shape, picture, page)):
                    sheet = f"Painted{title}{index + 1}"
                    Image.fromarray(drawn).save(out / f"{sheet}.png")
                    parts.append((sheet, made))
            if title not in models:
                models[title] = {**first[title], "name": title}
                pieces["models"].append(models[title])
            meshes = []
            for index, (sheet, (places, normals, uvs, triangles)) in enumerate(parts):
                own = f"Painted{title}_{index + 1}"
                middle = (places.min(0) + places.max(0)) / 2
                meshes.append(
                    {"name": own, "paint": f"painted_{sheet}", "middle": [round(v, 3) for v in middle.tolist()]}
                )
                for key, values in zip(("places", "normals", "uvs", "triangles"), (places, normals, uvs, triangles)):
                    kept[f"{own}.{key}"] = values.astype("i4" if key == "triangles" else "f4")
            models[title]["meshes"] = meshes
            count += len(meshes)
    np.savez_compressed(run + "meshes.npz", **kept)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    print(name, count, "painted meshes,", len(list(out.glob("*.png"))), "pictures")


if __name__ == "__main__":
    add(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048)
