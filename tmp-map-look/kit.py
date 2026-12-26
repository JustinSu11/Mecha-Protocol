"""Packs the plugins that show the seven maps in Studio without an upload:

    python3 kit.py shared <the first arena's ArenaLook.rbxmx> <plugin.rbxmx>
    python3 kit.py <map>  <the first arena's ArenaLook.rbxmx> <plugin.rbxmx>

The first one has the pieces that all maps share and that are not uploaded as they are now, taken from the first arena's plugin
(tmp-arena-look4 on tmp/arena-look). Each map has its own meshes and its list. Run it in models/map/arenas' own setup, after pack.py
and pieces.py. main.luau says what the plugins do.
"""

import base64
import json
import math
import pathlib
import re
import sys
import xml.etree.ElementTree

import numpy as np
import zstandard

HERE = pathlib.Path(__file__).resolve().parent
MAPS = HERE.parent / "models/map"
MAP, FIRST, OUT = sys.argv[1:4]
sys.path[:0] = [str(MAPS / "arenas"), str(MAPS), str(MAPS.parent / "kit")]
GROW, LETTERS = 2.5, 190_000
if MAP != "shared":
    sys.argv = ["scene.py", MAP, "lifts"]
    import scene  # noqa: E402  it reads the map's name from the command line
    import folders  # noqa: E402
    import footing  # noqa: E402
    from looks import HERO  # noqa: E402

    RUN = pathlib.Path(folders.run(MAP))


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


def small(name, places, normals, uvs, triangles):
    """The bytes of a mesh around its own middle, each kind of number on its own, so they pack well: places and picture places as
    steps of 1 / 65,535 of their range, normals in three small numbers. And what main.luau needs to read them. The same as in the
    first arena's plugin."""
    low, high = places.min(0).astype(float), places.max(0).astype(float)
    a, b = uvs.min(0), uvs.max(0)
    steps = lambda values, start, end: np.round((values - start) / np.maximum(end - start, 1e-6) * 65535).astype("<u2")
    down = lambda values: np.c_[values[:, 0], 1 - values[:, 1]]
    a, b = np.array([a[0], 1 - b[1]]), np.array([b[0], 1 - a[1]])
    turned = np.round(normals / np.linalg.norm(normals, axis=1, keepdims=True) * 127).astype("i1")
    whole = np.c_[steps(places, low, high).astype(int), steps(down(uvs), a, b), turned]
    corners, back = np.unique(whole, axis=0, return_inverse=True)
    list_ = back.reshape(-1)[triangles].astype("<u2")
    assert len(corners) < 60_000 and len(list_) <= 20_000 and (high - low).max() <= 2048, name
    raw = b"".join(corners[:, k].astype("<u2").tobytes() for k in range(5))
    raw += list_.T.astype("<u2").tobytes()
    raw += b"".join(corners[:, k].astype("i1").tobytes() for k in range(5, 8))
    size, wide = high - low, b - a
    about = f"size = Vector3.new({size[0]:.4f}, {size[1]:.4f}, {size[2]:.4f})"
    about += f", uv = {{ {a[0]:.6f}, {a[1]:.6f}, {wide[0]:.6f}, {wide[1]:.6f} }}"
    return raw + b"\0" * (-len(raw) % 4), f"corners = {len(corners)}, triangles = {len(list_)}, {about}"


def first():
    """What the first arena's plugin has in it, by name: its scripts, and its long texts in one piece."""
    found = {}
    named = lambda thing: thing.find("Properties/string[@name='Name']").text
    for thing in xml.etree.ElementTree.parse(FIRST).getroot().find("Item").findall("Item"):
        if thing.get("class") == "Folder":
            parts = sorted(thing.findall("Item"), key=lambda part: int(named(part)))
            found[named(thing)] = "".join(part.find("Properties/string[@name='Value']").text for part in parts)
        else:
            found[named(thing)] = thing.find("Properties/ProtectedString[@name='Source']").text
    return found


def write(scripts, texts):
    children = item("Script", "Main", source=(HERE / "main.luau").read_text())
    children += "".join(item("ModuleScript", name, source=source) for name, source in scripts.items())
    children += "".join(long(name, text) for name, text in texts.items())
    pathlib.Path(OUT).write_text(f'<roblox version="4">{item("Folder", "MechaMapLook_" + MAP, children)}</roblox>')
    print(MAP, scripts["shapes"].count("name ="), "meshes,", pathlib.Path(OUT).stat().st_size // 1000, "KB")


def shared():
    """Everything of the first arena that isn't uploaded as it is now, but not what only stands there."""
    has = first()
    # The lights and name signs as they are in the game now.
    lights = (MAPS.parents[1] / "src/client/SiteBeams.luau").read_text()
    rules = 'ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SiteBeams")'
    assert rules in lights
    beams = {"BeamsClient": lights.replace(rules, "script.Parent.BeamsRules")}
    beams["BeamsRules"] = (MAPS.parents[1] / "src/shared/SiteBeams.luau").read_text()
    write(
        {"shapes": has["shapes"], **beams},
        {name: has[name] for name in ("meshes", "screen1", "screen2", "screen3", "screen4", "crowd")},
    )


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
    for d in range(160, 1301, 20):
        if d > 720 and spots:  # so far away only where nothing closer shows a mech
            break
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
    has = first()
    waiting = set(re.findall(r'name = "([^"]+)"', has["shapes"]))
    base, used = json.loads(has["list"]), {place["piece"] for place in pieces["fixed"]}
    # The landmarks and big wrecks that only other maps have stay out.
    models = [model for model in base["models"] if model["group"] != "fixed" or model["name"] in used]
    known = {model["name"] for model in models} | {model["name"] for model in pieces["models"]}
    assert used <= known, used - known
    models = [model for model in models if model["group"] != "edge"] + pieces["models"]
    models += [model for model in base["models"] if model["group"] == "edge"]
    listed = dict(paints=base["paints"], models=models, fixed=pieces["fixed"], far=[], fillers=pieces["fillers"])
    listed["colors"] = pieces["colors"]

    kept, blob, shapes = np.load(RUN / "meshes.npz"), bytearray(), []
    own = list(dict.fromkeys(key.rsplit(".", 1)[0] for key in kept.files))
    for name in own:
        raw, about = small(name, *[kept[f"{name}.{key}"] for key in ("places", "normals", "uvs", "triangles")])
        shapes.append(f'\t{{ name = "{name}", at = {len(blob)}, {about} }},\n')
        blob += raw
    packed = base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(blob))).decode()
    ids = json.loads((MAPS.parent / "assets.json").read_text())
    lost = {mesh["name"] for model in models for mesh in model["meshes"]} - set(own) - waiting - set(ids)
    assert not lost and not waiting & set(own), (lost, waiting & set(own))

    scripts = {name: (MAPS / f"{name}.luau").read_text() for name in ("arena_ground", "wrecks", "lift_plates")}
    scripts["wreck_assets"] = has["wreck_assets"]
    grower = (MAPS.parents[1] / "src/client/GroundCover.luau").read_text()
    rules = 'ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GroundCover")'
    assert rules in grower
    scripts["CoverClient"] = grower.replace(rules, "script.Parent.CoverRules")
    scripts["CoverRules"] = (MAPS.parents[1] / "src/shared/GroundCover.luau").read_text()
    scripts |= {"Skies": (MAPS.parents[1] / "src/shared/Skies.luau").read_text(), "views": views(pieces)}
    scripts |= {"shapes": f"return {{\n{''.join(shapes)}}}\n"}
    scripts |= {file.stem: file.read_text() for file in (RUN / "studio").glob("*.luau")}
    texts = {"list": json.dumps(listed, separators=(",", ":")), "ids": json.dumps(ids, separators=(",", ":"))}
    write(scripts, texts | {"meshes": packed})


if __name__ == "__main__":
    shared() if MAP == "shared" else main()
