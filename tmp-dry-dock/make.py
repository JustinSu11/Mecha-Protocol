"""Packs Dry Dock for the game: python3 make.py <look.json> <packed map> <baked rocks> <ground tiles> <out folder>
Set ARENAS_OUT to the build, and run dry_far.py first. Writes into the folder:

- MechaDryDock.rbxmx, a plugin with every mesh that has no ID yet, and pictures/: both for JOB-upload.md
- rocks.json, sizes.json and land/: what make.luau packs into the builder of the place, once the IDs are there
"""

import json
import pathlib
import re
import shutil
import sys

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
MODELS = HERE.parent / "models/map"
TRIAL = HERE.parent / "tmp-map-look"
sys.path[:0] = [str(TRIAL / "look"), str(TRIAL / "new-look")]
import pack_new  # noqa: E402
from grade import AFTER, grade  # noqa: E402
from looks import BASE, enc, hx, lin  # noqa: E402
from round2 import look2  # noqa: E402

# models/map/arenas has another looks.py, which its own scripts have to find.
del sys.modules["looks"], sys.path[:2]
sys.path[:0] = [str(MODELS), str(MODELS / "arenas")]
import folders  # noqa: E402
import bpy  # noqa: E402, F401  before arena_far

import arena_far  # noqa: E402

# Seen on the real terrain in Studio on 12-27 and matched to the pictures that Justin accepted (arena-maps/to-8/shots15): the pictures of these
# grounds had to be brighter, because a material's color can't go over white. The colors of the materials are measured, not worked out.
BRIGHT, BRIGHTER = ("sand", "salt", "rim", "gravel", "dry"), np.array([2.2, 2.8, 2.8])
MEASURED = json.loads((pathlib.Path(__file__).parent / "ground-colors.json").read_text())
MAP, MOST, WIDEST = "dry_dock", 19000, 2000


def split(name, places, normals, uvs):
    """A rock as meshes of at most MOST triangles, cut across its longest side. Corners are three for each triangle.
    "Baked", because wreck_assets.luau would take "dry_dock.Boulder1" for the old Boulder1, which stays as the solid shape."""
    count = int(np.ceil(max(len(places) / MOST, np.ptp(places.reshape(-1, 3), axis=0).max() / WIDEST)))
    long = np.ptp(places.reshape(-1, 3), axis=0).argmax()
    order = np.argsort(places.mean(1)[:, long], kind="stable")
    for index in range(count):
        mine = order[index * len(order) // count : (index + 1) * len(order) // count]
        p, n, u = (a[mine].reshape(-1, a.shape[-1]) for a in (places, normals, uvs))
        yield f"{MAP}.Baked{name}" + (str(index + 1) if count > 1 else ""), p, n, u, np.arange(len(p)).reshape(-1, 3)


def rocks(folder, about):
    """The meshes of the new rocks, and where each goes in the one that it takes the place of."""
    made, listed = [], {}
    for file in sorted(pathlib.Path(folder).glob("*.npz")):
        name, z = file.stem, np.load(file)
        turn = lambda a: a[..., [0, 2, 1]] * [1, 1, -1]  # noqa: E731  Blender's x, y, z are Roblox's x, -z, y
        pieces = []
        for piece in split(name, turn(z["v"][z["t"]]), turn(z["n"]), z["uv"].astype(float)):
            low, high = piece[1].min(0), piece[1].max(0)
            pieces.append(dict(name=piece[0], middle=((low + high) / 2).round(3).tolist()))
            made.append(piece)
        first, _, _, _, size, middle = about[name]["parts"][0]
        listed[name] = dict(mesh=first, size=size, middle=middle, names=[q[0] for q in about[name]["parts"]], pieces=pieces)
    return made, listed


def ground(tiles, folder, look):
    """The pictures of the ground, and the color of each material, as pack_new.py works it out for the sheets of the trial. There a picture
    lies on plastic. On the terrain, the light of a color grows with its square, and UNDER_SAND is what today's sand picture needs."""
    means = {}
    for name in sorted({tile for tile, _ in pack_new.GROUND.values()} | {"cliff"}):
        color, normal = (Image.open(f"{tiles}/{name}{end}.png").convert("RGB") for end in ("", "-normal"))
        if name != "cliff":
            color = pack_new.graded(color, "ground", pack_new.SALT.get(name, 1))
        light = lin(np.asarray(color) / 255) * (BRIGHTER if name in BRIGHT else 1)
        Image.fromarray(np.round(enc(np.clip(light, 0, 1)) * 255).astype("u1")).save(folder / f"{MAP}.Ground{name.title()}Color.png")
        normal.save(folder / f"{MAP}.Ground{name.title()}Normal.png")
        means[name] = lin(np.asarray(color) / 255).reshape(-1, 3).mean(0)
    rock = [hx(h) for h in look["rock"]]
    soft = np.mean(rock, 0) + 0.5 * (np.array(rock) - np.mean(rock, 0))
    shows = {m: (t, np.ones(3) * c) for m, (t, c) in pack_new.GROUND.items()}
    shows |= {m: ("cliff", np.minimum(grade(pack_new.GRADE["rock"], soft[i]) / 0.72, 1)) for m, i in pack_new.CLIFFS.items()}
    old = lin(np.asarray(Image.open(pack_new.MEANS / "GroundSandColor.png").convert("RGB")) / 255).reshape(-1, 3).mean(0)
    pictures, colors, seen = {}, {}, {}
    for material, (tile, by) in shows.items():
        paint = np.clip(pack_new.UNDER_SAND * np.sqrt(by * old / means["sand"]), 0, 1)
        colors[material] = np.round(enc(paint) * 255).astype(int).tolist()
        seen[material] = means[tile] * by
        pictures[material] = dict(tile=f"{MAP}.Ground{tile.title()}", studs=pack_new.STUDS, level=tile == "cliff")
    stone = grade(pack_new.GRADE["rock"], np.mean(rock, 0) * 0.85) / (hx(pack_new.TODAY["rock"]) * pack_new.ROCK_TEXTURE)
    sand = means["sand"] / AFTER["ground"] / pack_new.TODAY_SAND
    return pictures, colors, seen, stone.tolist(), sand.tolist()


def kinds_of(plugin):
    """The modules with the ground of the packed map (new_map.py), and the kind of each cell from the south."""
    text = pathlib.Path(plugin).read_text()
    parts = {int(n): part for n, part in re.findall(r'<string name="Name">Data(\d+)</string>.*?return "([^"]*)"', text, re.S)}
    raw = pack_new.zstandard.ZstdDecompressor().decompress(pack_new.base64.b64decode("".join(parts[i + 1] for i in range(len(parts)))))
    side = round((len(raw) / 3) ** 0.5)
    return parts, np.frombuffer(raw, "u1")[2 * side * side :].reshape(side, side)


def materials(run):
    """The material of each kind of ground, in the order of arena_ground.luau."""
    return re.findall(r"material = Enum\.Material\.(\w+)", (run / "studio/Map.luau").read_text())


def main(look, plugin, baked, tiles, out):
    import wreck_upload  # its own path to the kit hides that of dry_far.py

    out, run = pathlib.Path(out), pathlib.Path(folders.run(MAP))
    folder = out / "pictures"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    look = {**BASE, **look2(json.loads(pathlib.Path(look).read_text()))}
    pictures, colors, seen, stone, sand = ground(tiles, folder, look)
    about = {}
    for path in (run.parents[1] / "rocks.json", run.parents[1] / "own/dry_dock.json"):
        about |= json.loads(path.read_text())
    made, listed = rocks(baked, about)
    for name in listed:
        pack_new.graded(Image.open(f"{baked}/{name}.png").convert("RGB"), "rock").save(folder / f"{MAP}.{name}Color.png")
        shutil.copy(f"{baked}/{name}-normal.png", folder / f"{MAP}.{name}Normal.png")
    shutil.copy(run / "far/far_wrecks.png", folder / f"{MAP}.FarWrecks.png")
    shutil.copy(run / "far/far_ground.png", folder / f"{MAP}.FarGroundColor.png")
    shutil.copy(folders.OUT / "pictures/StadiumCrowd2.png", folder / "StadiumCrowd2.png")

    # The map's own meshes. One whose name is uploaded already has to have the size of the uploaded one, or it needs a name of its own.
    # An uploaded one whose size nobody kept counts as another shape.
    old = json.loads((out / "uploaded-sizes.json").read_text())
    known = json.loads((MODELS.parent / "assets.json").read_text())
    for file, before in (("meshes.npz", ""), ("far/far.npz", f"{MAP}.")):
        kept = np.load(run / file)
        for name in dict.fromkeys(key.rsplit(".", 1)[0] for key in kept.files):
            made.append((before + name, *(kept[f"{name}.{key}"] for key in arena_far.SHAPE)))
    sizes = {name: np.ptp(np.asarray(places, float), axis=0).round(3).tolist() for name, places, *_ in made}
    changed = [name for name in sizes if name in known and (name not in old or np.abs(np.subtract(old[name], sizes[name])).max() > 0.05)]
    # Those get a name of this map, which wreck_assets.luau looks for first.
    made = [(f"{MAP}.{name}" if name in changed else name, *rest) for name, *rest in made]
    sizes = {f"{MAP}.{name}" if name in changed else name: size for name, size in sizes.items()}
    print(len(changed), "with a name of this map:", " ".join(changed))
    # kit.py worked out the list and the first places of the trial.
    trial = pathlib.Path(plugin).read_text()
    trial_list = trial[trial.index('<string name="Name">list</string>') :]
    listed_pieces = json.loads("".join(re.findall(r"<!\[CDATA\[(.*?)\]\]>", trial_list[: trial_list.index("</Item></Item>")], re.S)))
    listed_pieces["far"] = json.loads((run / "pieces.json").read_text())["far"]
    (out / "list.json").write_text(json.dumps(listed_pieces, separators=(",", ":")))
    roll = re.findall(r'\{ "(\w+)", (-?[\d.]+) \}', trial[trial.index("\troll = {") :][:900])[:10]
    (out / "roll.json").write_text(json.dumps([[name, float(turn)] for name, turn in roll]))
    names = wreck_upload.save(str(out / "MechaDryDock.rbxmx"), "MechaDryDockUpload", made)
    (out / "names.txt").write_text("\n".join(names) + "\n")

    land = out / "land"
    shutil.rmtree(land, ignore_errors=True)
    land.mkdir()
    parts, _ = kinds_of(plugin)
    for number, part in parts.items():
        (land / f"Data{number}.luau").write_text(f'return "{part}"\n')
    text = (run / "studio/Map.luau").read_text()

    def painted(found):
        color = MEASURED.get(found[1], colors.get(found[1]))
        return found[0] if color is None else f"material = Enum.Material.{found[1]}, color = Color3.fromRGB({', '.join(map(str, color))})"

    text = re.sub(r"material = Enum\.Material\.(\w+), color = Color3\.fromRGB\([^)]*\)", painted, text)
    shown = "".join(
        f'\t\t{m} = {{ tile = "{p["tile"]}", studs = {p["studs"]}, level = {str(bool(p["level"])).lower()} }},\n' for m, p in sorted(pictures.items())
    )
    assert text.rstrip().endswith("}")
    text = text.rstrip()[:-1] + f"\tsmooth = true,\n\t-- make.luau puts the IDs in.\n\tpictures = {{\n{shown}\t}},\n}}\n"
    (land / "Map.luau").write_text(text)
    (out / "rocks.json").write_text(json.dumps(dict(models=listed, stone=stone, sand=sand), separators=(",", ":")))
    (out / "sizes.json").write_text(json.dumps(sizes, separators=(",", ":")))
    count = len(list(folder.glob("*.png")))
    print(len(names), "meshes and", count, "pictures to upload,", sum(len(m[4]) for m in made if m[0] in set(names)), "triangles")
    print("ground colors", colors)


if __name__ == "__main__":
    main(*sys.argv[1:])
