"""Packs the plugin that shows the reworked first arena in Studio without an upload:

    python3 kit.py <folder with the models of wrecks.py> <wrecks.json> <folder of arena_export.py> <changed.json> <repo> <plugin.rbxmx>
                   <folder with screen1.png to screen4.png, crowd.png, cars_color.png, cars_normal.png, plate.png, sand1.png and sand2.png>

changed.json has the names of the meshes that are not uploaded as they are now. main.luau says what the plugin does.
"""

import base64
import json
import pathlib
import sys

import numpy as np
import zstandard
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
MODELS, LISTED, LAND, CHANGED, REPO, OUT, SCREENS = map(pathlib.Path, sys.argv[1:8])
MAPS = REPO / "models/map"
sys.path[:0] = [str(HERE)]
import glb  # noqa: E402

LETTERS = 190_000


def small(name, places, normals, uvs, triangles):
    """The bytes of a mesh around its own middle, each kind of number on its own, so they pack well: places and picture places as
    steps of 1 / 65,535 of their range, normals in three small numbers. And what main.luau needs to read them."""
    low, high = places.min(0).astype(float), places.max(0).astype(float)
    a, b = uvs.min(0), uvs.max(0)
    steps = lambda values, start, end: np.round((values - start) / np.maximum(end - start, 1e-6) * 65535).astype("<u2")
    down = lambda values: np.c_[values[:, 0], 1 - values[:, 1]]
    a, b = np.array([a[0], 1 - b[1]]), np.array([b[0], 1 - a[1]])
    turned = np.round(normals / np.linalg.norm(normals, axis=1, keepdims=True) * 127).astype("i1")
    whole = np.c_[steps(places, low, high).astype(int), steps(down(uvs), a, b), turned]
    corners, back = np.unique(whole, axis=0, return_inverse=True)
    list_ = back.reshape(-1)[triangles].astype("<u2")
    # Rounding can put two corners of a sliver on the same spot, and Roblox refuses such a triangle.
    list_ = list_[(list_[:, 0] != list_[:, 1]) & (list_[:, 1] != list_[:, 2]) & (list_[:, 0] != list_[:, 2])]
    assert len(corners) < 60_000 and len(list_) <= 20_000 and (high - low).max() <= 2048, name
    raw = b"".join(corners[:, k].astype("<u2").tobytes() for k in range(5))
    raw += list_.T.astype("<u2").tobytes()
    raw += b"".join(corners[:, k].astype("i1").tobytes() for k in range(5, 8))
    size, wide = high - low, b - a
    about = (
        f"size = Vector3.new({size[0]:.4f}, {size[1]:.4f}, {size[2]:.4f}), uv = {{ {a[0]:.6f}, {a[1]:.6f}, {wide[0]:.6f}, {wide[1]:.6f} }}"
    )
    return raw + b"\0" * (-len(raw) % 4), f"corners = {len(corners)}, triangles = {len(list_)}, {about}"


def item(kind, name, children="", **values):
    props = f'<string name="Name">{name}</string>'
    if "source" in values:
        assert "]]>" not in values["source"], name
        props += f'<ProtectedString name="Source"><![CDATA[{values["source"]}]]></ProtectedString>'
    if "value" in values:
        props += f'<string name="Value"><![CDATA[{values["value"]}]]></string>'
    return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'


def long(name, text):
    """Roblox allows 200,000 letters in one value."""
    parts = [text[start : start + LETTERS] for start in range(0, len(text), LETTERS)]
    return item("Folder", name, "".join(item("StringValue", str(i + 1), value=part) for i, part in enumerate(parts)))


def swapped(path, *pairs):
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (path.name, old, text.count(old))
        text = text.replace(old, new)
    return text


def main():
    listed = json.loads(LISTED.read_text())
    listed["far"] = []
    changed = json.loads(CHANGED.read_text())
    kept, blob, shapes = glb.every(str(MODELS)), bytearray(), []
    ids = json.loads((REPO / "models/assets.json").read_text())
    for name in changed:
        raw, about = small(name, *kept[name])
        shapes.append(f'\t{{ name = "{name}", at = {len(blob)}, {about} }},\n')
        blob += raw
        ids.pop(name, None)
    # These pictures have no ID before their upload. main.luau puts them in from memory (`cars`, `plates`), so any picture that is
    # there does until then.
    for name in ("WreckCars", "WreckCarsNormal", "LiftSand1", "LiftSand2"):
        ids.setdefault(name, ids["StadiumCrowd"])
    missing = [mesh["name"] for model in listed["models"] for mesh in model["meshes"] if mesh["name"] not in ids]
    assert set(missing) == set(changed), set(missing) ^ set(changed)
    pack = lambda raw: base64.b64encode(zstandard.ZstdCompressor(level=19, threads=-1).compress(raw)).decode()
    packed = pack(bytes(blob))
    pictures = ""
    for name in ("screen1", "screen2", "screen3", "screen4", "crowd", "cars_color", "cars_normal", "plate", "sand1", "sand2"):
        picture = Image.open(SCREENS / f"{name}.png").convert("RGBA")
        if name in ("plate", "sand1", "sand2"):  # twice as large in the game
            picture = picture.resize((1024, 1024), Image.LANCZOS)
        assert picture.size == (1024, 1024)  # the most Roblox takes from memory
        pictures += long(name, pack(picture.tobytes()))
    shared = 'ReplicatedStorage:WaitForChild("Shared"):WaitForChild'
    scripts = {
        "arena_ground": (MAPS / "arena_ground.luau").read_text(),
        "wrecks": (MAPS / "wrecks.luau").read_text(),
        "lift_plates": (MAPS / "lift_plates.luau").read_text(),
        "wreck_assets": swapped(
            MAPS / "wreck_assets.luau",
            ("map: string?)", "map: string?, made)"),
            (
                "for _, mesh in model.meshes do\n",
                "for _, mesh in model.meshes do\n\t\t\tif made[mesh.name] then\n\t\t\t\tmeshes[mesh.name] = made[mesh.name]\n"
                "\t\t\t\tcontinue\n\t\t\tend\n",
            ),
        ),
        "Skies": (REPO / "src/shared/Skies.luau").read_text(),
        "FarShadow": (REPO / "src/shared/FarShadow.luau").read_text(),
        "Footprint": (REPO / "src/shared/Footprint.luau").read_text(),
        "FxImages": (REPO / "src/shared/FxImages.luau").read_text(),
        "CoverRules": (REPO / "src/shared/GroundCover.luau").read_text(),
        "BeamsRules": (REPO / "src/shared/SiteBeams.luau").read_text(),
        "CoverClient": swapped(REPO / "src/client/GroundCover.luau", (f'{shared}("GroundCover")', "script.Parent.CoverRules")),
        "BeamsClient": swapped(REPO / "src/client/SiteBeams.luau", (f'{shared}("SiteBeams")', "script.Parent.BeamsRules")),
        "shapes": f"return {{\n{''.join(shapes)}}}\n",
        **{file.stem: file.read_text() for file in (HERE / "critic.luau", HERE / "tries.luau")},
        **{file.stem: file.read_text() for file in LAND.glob("*.luau")},
    }
    children = item("Script", "Main", source=(HERE / "main.luau").read_text())
    children += "".join(item("ModuleScript", name, source=source) for name, source in scripts.items())
    children += long("list", json.dumps(listed, separators=(",", ":"))) + long("ids", json.dumps(ids, separators=(",", ":")))
    children += long("meshes", packed) + pictures
    OUT.write_text(f'<roblox version="4">{item("Folder", "MechaArenaLook", children)}</roblox>')
    OUT.with_suffix(".blob").write_bytes(bytes(blob))
    print(len(shapes), "meshes,", len(packed) // 1000, "KB of meshes,", OUT.stat().st_size // 1000, "KB in all")


if __name__ == "__main__":
    main()
