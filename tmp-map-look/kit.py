"""Packs the plugin that shows one of the seven maps in Studio without an upload: python3 kit.py <map> <first arena's list.json> <plugin.rbxmx>

Run it in models/map/arenas' own setup, after pack.py and pieces.py. main.luau says what the plugin does.
"""

import base64
import json
import math
import pathlib
import re
import sys

import numpy as np
import zstandard

HERE = pathlib.Path(__file__).resolve().parent
MAPS = HERE.parent / "models/map"
MAP, FIRST, OUT = sys.argv[1:4]
sys.argv = ["scene.py", MAP, "lifts"]
sys.path[:0] = [str(MAPS / "arenas"), str(MAPS), str(MAPS.parent / "kit")]
import scene  # noqa: E402  it reads the map's name from the command line
import folders  # noqa: E402
import footing  # noqa: E402
import wreck_upload  # noqa: E402
from looks import HERO  # noqa: E402

RUN, GROW, LETTERS = pathlib.Path(folders.run(MAP)), 2.5, 190_000


def item(kind, name, children="", **values):
    props = f'<string name="Name">{name}</string>'
    if "source" in values:
        props += f'<ProtectedString name="Source"><![CDATA[{values["source"]}]]></ProtectedString>'
    if "value" in values:
        props += f'<string name="Value"><![CDATA[{values["value"]}]]></string>'
    return f'<Item class="{kind}"><Properties>{props}</Properties>{children}</Item>'


def long(name, text):
    """Roblox allows 200,000 letters in one value."""
    parts = [text[start : start + LETTERS] for start in range(0, len(text), LETTERS)]
    return item("Folder", name, "".join(item("StringValue", str(i + 1), value=part) for i, part in enumerate(parts)))


def studs(x, y):
    return f"{{ {x * GROW:.1f}, {-y * GROW:.1f} }}"


def shown(name, x, y, turned, up, tip, wide, mechs, high=None):
    cast = ", ".join(f"{{ {mx * GROW:.1f}, {-my * GROW:.1f}, {way:.0f} }}" for mx, my, way in mechs)
    over = f" high = {high * GROW:.0f}," if high else ""
    return (
        f"\t\t{name} = {{ at = {studs(x, y)}, turned = {turned:.1f}, up = {up * GROW:.0f}, tip = {tip:.1f},"
        f" wide = {wide:.1f},{over} mechs = {{ {cast} }} }},\n"
    )


def views(pieces):
    """The cameras of scene.py, with the mechs in them."""
    ground, back, up = scene.ground, scene.arena_places.CAMERA_BACK, scene.arena_places.CAMERA_UP
    wide_open = 2 * math.degrees(math.atan(math.tan(math.radians(35)) * 16 / 9))
    way = lambda turned: (math.cos(math.radians(turned)), math.sin(math.radians(turned)))
    text = ""
    for lift in range(0, 32, 4):
        (x, y), turned = scene.LAND["pads"][lift][:2], float(scene.LAND["faces"][lift])
        east, north = way(turned)
        text += shown(f"lift{lift}", x - back * east, y - back * north, turned, up, -12, wide_open, [(x, y, turned)])
    x, y, _, turned = scene.place_view()
    east, north = way(turned)
    cast = [(x + back * east, y + back * north, turned)]
    for d, u, h in ((210, -70, 30), (260, 90, 200), (400, -120, 170)):
        px, py = x + east * d + north * u, y + north * d - east * u
        if abs(ground(px, py) - ground(x, y)) < 90:
            cast.append((px, py, turned + h))
    text += shown("place", x, y, turned, up, -12, wide_open, cast)

    x, y, up, tx, ty, tz = HERO[MAP]
    fov, z, dist = scene.FOV.get(MAP, 66), ground(x, y) + up, math.hypot(tx - x, ty - y)
    turned, half = math.degrees(math.atan2(ty - y, tx - x)), math.tan(math.radians(scene.FOV.get(MAP, 66) / 2))
    big = next(model for model in pieces["models"] if model["group"] == "fixed" and not model["name"].endswith("Camp"))
    base = next(place["at"][1] for place in pieces["fixed"] if place["piece"] == big["name"])
    kept = np.load(RUN / "meshes.npz")
    tall = max(mesh["middle"][1] + np.ptp(kept[mesh["name"] + ".places"][:, 1]) / 2 for mesh in big["meshes"])
    top = math.atan2((base + tall) / GROW - z, dist * 0.9)
    tip = max(math.atan2(tz - z, dist) * 0.5, top - math.atan(half * 9 / 16) * 0.86)
    tip = min(max(math.degrees(tip), -4), 9)
    height = footing.raised(scene.H, np.load(RUN / "solids.npy"))
    at = lambda a, b: height[round((b + scene.R) / scene.CELL), round((a + scene.R) / scene.CELL)]
    east, north = way(turned)
    spots = []
    for d in range(160, 721, 20):
        for u in (-0.55, 0.55, -0.4, 0.4, -0.22, 0.22):
            px, py = x + east * d + north * u * half * d, y + north * d - east * u * half * d
            foot = ground(px, py)
            line = [
                at(x + (px - x) * t, y + (py - y) * t) - (z + (foot + 20 - z) * t) for t in np.linspace(0.1, 0.9, 30)
            ]
            low = math.degrees(math.atan2(foot - z, d)) > tip - math.degrees(math.atan(half * 9 / 16)) * 0.84
            if max(line) < 0 and low and at(px, py) < foot + 6:
                spots.append((abs(d - 220) / 160 + abs(abs(u) - 0.52), px, py, turned - (16 if u > 0 else -16)))
    text += shown("hero", x, y, turned, up, tip, fov, [min(spots)[1:]] if spots else [])
    cast = [
        (a, b, 60 * k) for k, (a, b) in enumerate(((-1400, -900), (900, -1500), (1500, 500), (-700, 900), (300, -600)))
    ]
    text += shown("air", 0, -2750, 90, 0, -40, 91.5, cast, high=2100)

    rolled = [None] * 10
    sites = np.array(scene.LAND["sites"], float)
    with open(RUN / "fixed.json") as file:
        for piece in json.load(file):
            if piece["kind"] == "wreck":
                a = piece["at"]
                site = int(np.argmin(np.hypot(sites[:, 0] - a[0], sites[:, 1] - a[1])))
                assert rolled[site] is None, f"two wrecks on site {site}"
                name = "".join(word.capitalize() for word in piece["piece"].split("_"))
                rolled[site] = f'\t\t{{ "{name}", {math.degrees(math.atan2(a[6], a[3])):.1f} }},\n'
    return f"return {{\n\tviews = {{\n{text}\t}},\n\troll = {{\n{''.join(rolled)}\t}},\n}}\n"


def main():
    with open(RUN / "pieces.json") as file:
        pieces = json.load(file)
    with open(FIRST) as file:
        first = json.load(file)
    models = [model for model in first["models"] if model["group"] != "edge"] + pieces["models"]
    known = {model["name"] for model in first["models"]} | {model["name"] for model in pieces["models"]}
    used = {place["piece"] for place in pieces["fixed"]}
    models += [model for model in first["models"] if model["group"] == "edge"]
    assert used <= known, used - known
    listed = dict(paints=first["paints"], models=models, fixed=pieces["fixed"], far=[], fillers=pieces["fillers"])
    listed["colors"] = pieces["colors"]

    kept, blob, shapes = np.load(RUN / "meshes.npz"), bytearray(), []
    for name in dict.fromkeys(key.rsplit(".", 1)[0] for key in kept.files):
        shape = [kept[f"{name}.{key}"] for key in ("places", "normals", "uvs", "triangles")]
        raw, corners, triangles = wreck_upload.packed(name, *shape)
        shapes.append(f'\t{{ name = "{name}", at = {len(blob)}, corners = {corners}, triangles = {triangles} }},\n')
        blob += raw
    packed = base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(blob))).decode()

    assets = (MAPS / "wreck_assets.luau").read_text()
    for old, new in (
        ("map: string?)", "map: string?, made)"),
        (
            "for _, mesh in model.meshes do\n",
            "for _, mesh in model.meshes do\n\t\t\tif made[mesh.name] then\n\t\t\t\tmeshes[mesh.name] = made[mesh.name]\n"
            "\t\t\t\tcontinue\n\t\t\tend\n",
        ),
    ):
        assert assets.count(old) == 1, old
        assets = assets.replace(old, new)
    ids = json.dumps(json.loads((MAPS.parent / "assets.json").read_text()), separators=(",", ":"))
    scripts = {
        "arena_ground": (MAPS / "arena_ground.luau").read_text(),
        "wrecks": (MAPS / "wrecks.luau").read_text(),
        "wreck_assets": assets,
        "Skies": (HERE / "Skies.luau").read_text(),
        "views": views(pieces),
        "shapes": f"return {{\n{''.join(shapes)}}}\n",
    }
    for file in (RUN / "studio").glob("*.luau"):
        scripts[file.stem] = file.read_text()
    main_ = (HERE / "main.luau").read_text()
    children = item("Script", "Main", source=main_)
    children += "".join(item("ModuleScript", name, source=source) for name, source in scripts.items())
    children += long("list", json.dumps(listed, separators=(",", ":"))) + long("ids", ids) + long("meshes", packed)
    pathlib.Path(OUT).write_text(f'<roblox version="4">{item("Folder", "MechaMapLook_" + MAP, children)}</roblox>')
    pathlib.Path(OUT).with_suffix(".views.luau").write_text(scripts["views"])
    print(
        MAP, len(shapes), "meshes,", len(packed) // 1000, "KB of meshes,", re.sub(r"\s+", " ", scripts["views"])[:200]
    )


if __name__ == "__main__":
    main()
