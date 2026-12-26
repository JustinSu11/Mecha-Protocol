"""Packs the plugins that show the seven maps in Studio without an upload:

    python3 kit.py shared <the first arena's ArenaLook.rbxmx> <plugin.rbxmx>
    python3 kit.py <map>  <the first arena's ArenaLook.rbxmx> <plugin.rbxmx>

The first one has the pieces that all maps share and that are not uploaded as they are now, taken from the first arena's plugin
(tmp-arena-look5 on tmp/arena-look). Each map has its own meshes and its list. Run it in models/map/arenas' own setup, after pack.py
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
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
MAPS = HERE.parent / "models/map"
MAP, FIRST, OUT = sys.argv[1:4]
sys.path[:0] = [str(MAPS / "arenas"), str(MAPS), str(MAPS.parent / "kit")]
GROW, LETTERS = 2.5, 190_000
# What isn't uploaded yet and comes from memory (`screens`, `cars` and `plates` in main.luau), as the first arena's plugin names it.
PICTURES = (*(f"screen{i}" for i in range(1, 5)), "crowd", "cars_color", "cars_normal", "plate", "sand1", "sand2")
# Around the front mech of a picture, in studs of the game: nothing stands and no ground is steep this close. Nothing higher
# than TALL is between it and the camera, and in `hero` the ground under its feet is level.
CLEAR, STEEP, TALL, FEET, LEVEL = 45, 25, 40, 30, 4
# Half of how wide a mech is, in studs of the game: this far it stays from the solid boxes of a place.
HALF = 45
import folders  # noqa: E402

if MAP != "shared":
    sys.argv = ["scene.py", MAP, "lifts"]
    import scene  # noqa: E402  it reads the map's name from the command line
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
    # Rounding can put two corners of a sliver on the same spot, and Roblox refuses such a triangle.
    list_ = list_[(list_[:, 0] != list_[:, 1]) & (list_[:, 1] != list_[:, 2]) & (list_[:, 0] != list_[:, 2])]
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
    # The sand on the lifts takes each map's own color now, so its pictures are gray (lift_plate.py).
    for number in (1, 2):
        picture = Image.open(folders.OUT / f"pictures/LiftSand{number}.png").convert("RGBA")
        packed = zstandard.ZstdCompressor(level=19).compress(picture.tobytes())
        has[f"sand{number}"] = base64.b64encode(packed).decode()
    write(
        {"shapes": has["shapes"], **beams},
        {name: has[name] for name in ("meshes", *PICTURES)},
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


def tops(pieces, models, shared):
    """How high anything stands over the ground, in studs of the game, on the grid of scene.HIGH: what always stands and the
    wrecks that the pictures roll. `shared` is the first arena's plugin, for the meshes that all maps have. Plants, litter and
    what lies flat are in nobody's way."""
    high, step = np.zeros_like(scene.HIGH), 2 * scene.R / (len(scene.HIGH) - 1)
    blob = zstandard.ZstdDecompressor().decompress(base64.b64decode(shared["meshes"]))
    about = r'name = "([^"]+)", at = (\d+), corners = (\d+), triangles = (\d+), size = Vector3.new\(([^)]+)\)'
    packed = {found[0]: found[1:] for found in re.findall(about, shared["shapes"])}
    kept, random = np.load(RUN / "meshes.npz"), np.random.default_rng(1)
    models = {model["name"]: model for model in models}
    cache = {}

    def points(name):
        """Places all over one mesh, around its middle."""
        if name not in cache:
            if name + ".places" in kept:
                corners = kept[name + ".places"].astype(float)
                corners -= (corners.min(0) + corners.max(0)) / 2
                list_ = kept[name + ".triangles"].reshape(-1, 3)
            elif name not in packed:  # uploaded already, so no plugin has it: a small thing, as a box of its usual size
                corners = np.array([(x, y, z) for x in (-15, 15) for y in (-10, 10) for z in (-15, 15)], float)
                list_ = np.array([(2, 3, 7), (2, 7, 6)])
            else:  # as small() packed it
                at, count, faces, size = packed[name]
                at, count, faces = int(at), int(count), int(faces)
                steps = np.frombuffer(blob, "<u2", count * 3, at).reshape(3, count).T
                corners = (steps / 65535 - 0.5) * np.array(size.split(","), float)
                list_ = np.frombuffer(blob, "<u2", faces * 3, at + count * 10).reshape(3, faces).T
            a, b, c = (corners[list_[:, k]] for k in range(3))
            count = (np.linalg.norm(np.cross(b - a, c - a), axis=1) / 16).astype(int) + 3
            u, v = random.random((2, count.sum()))
            u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
            a, b, c = (np.repeat(corner, count, 0) for corner in (a, b, c))
            cache[name] = a + (b - a) * u[:, None] + (c - a) * v[:, None]
        return cache[name]

    def stand(place, at, turn):
        model = models.get(place["piece"])
        if not model or model["group"] in ("plant", "litter", "track", "mark"):
            return
        frame = np.array(place["at"], float)
        here, turned = at + turn @ frame[:3], turn @ frame[3:].reshape(3, 3)
        scale = np.array(place.get("scale", (1, 1, 1)), float)
        for mesh in model["meshes"]:
            places = here + (points(mesh["name"]) + mesh["middle"]) * scale @ turned.T
            x, y = places[:, 0] / GROW, -places[:, 2] / GROW
            inside = np.maximum(np.abs(x), np.abs(y)) < scene.R
            row, column = (np.round((v[inside] + scene.R) / step).astype(int) for v in (y, x))
            np.maximum.at(high, (row, column), places[inside, 1] - scene.HIGH[row, column])
        for thing in model.get("small", []) + model.get("rocks", []):
            stand(thing, here, turned)

    for place in pieces["fixed"]:
        stand(place, np.zeros(3), np.eye(3))
    for site, turned in wrecked():
        x, y = scene.LAND["sites"][site][:2]
        at = x * GROW, scene.HIGH[round((y + scene.R) / step), round((x + scene.R) / step)], -y * GROW
        c, s = math.cos(math.radians(turned[1])), math.sin(math.radians(turned[1]))
        stand({"piece": turned[0], "at": [*at, c, 0, s, 0, 1, 0, -s, 0, c]}, np.zeros(3), np.eye(3))
    return high


def wrecked():
    """The wreck on each site, as the number of the site, its name and how it is turned."""
    sites = np.array(scene.LAND["sites"], float)
    with open(RUN / "fixed.json") as file:
        for piece in json.load(file):
            if piece["kind"] == "wreck":
                a = piece["at"]
                site = int(np.argmin(np.hypot(sites[:, 0] - a[0], sites[:, 1] - a[1])))
                name = "".join(word.capitalize() for word in piece["piece"].split("_"))
                yield site, (name, math.degrees(math.atan2(a[6], a[3])))


def disk(values, x, y, far):
    """The values within `far` studs of the game of a place of the plan."""
    step = 2 * scene.R / (len(values) - 1)
    column, row, cells = round((x + scene.R) / step), round((y + scene.R) / step), int(far / GROW / step)
    b, a = np.mgrid[-cells : cells + 1, -cells : cells + 1]
    near = a * a + b * b <= (far / GROW / step) ** 2
    rows, columns = (np.clip(v[near] + at, 0, len(values) - 1) for v, at in ((b, row), (a, column)))
    return values[rows, columns]


def clear(high, steep, eye, mech):
    """Whether the front mech has room where it stands, and the camera sees it."""
    if disk(high, *mech, CLEAR).max() > 6 or disk(steep, *mech, CLEAR).max() > STEEP:
        return False
    way = [(eye[0] + (mech[0] - eye[0]) * t, eye[1] + (mech[1] - eye[1]) * t) for t in np.linspace(0, 0.85, 30)]
    return all(disk(high, *spot, 20).max() <= TALL for spot in way)


def place_spot(high, steep, was):
    """scene.place_view() as it was, or the nearest like it where the mech has room: a camera and its heading."""
    back, up, far = scene.arena_places.CAMERA_BACK, scene.arena_places.CAMERA_UP, scene.PLACE_FROM
    height = footing.raised(scene.H, np.load(RUN / "solids.npy"))
    at = lambda a, x, y: a[round((y + scene.R) / scene.CELL), round((x + scene.R) / scene.CELL)]
    paint = np.isin(scene.PAINT, (scene.arena_export.ROCK, scene.arena_export.SECOND))
    wet = np.pad(paint, ((0, 1), (0, 1)), mode="edge")
    found = []
    for x, y, *_ in scene.LAND["sites"]:
        for turned in range(0, 360, 5):
            for d in (far, far - 40, far + 40, far - 80, far + 80):
                east, north = math.cos(math.radians(turned)), math.sin(math.radians(turned))
                ex, ey = x - d * east, y - d * north
                off = abs((turned - was[2] + 180) % 360 - 180)
                score = math.hypot(ex - was[0], ey - was[1]) / 100 + off / 30 + abs(d - far) / 80
                if math.hypot(ex, ey) <= 2850:
                    found.append((score, ex, ey, turned, x, y))
    for _, ex, ey, turned, x, y in sorted(found):
        east, north = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        eye, d = scene.ground(ex, ey) + up, math.hypot(x - ex, y - ey)
        share = np.linspace(0, 0.8, 60)
        line = [at(height, ex + d * s * east, ey + d * s * north) for s in share]
        if (line > eye - (eye - at(scene.H, x, y) - 30) * share).any():
            continue  # something hides the place
        low = lambda a, r, w: at(a, ex + r * math.cos(w), ey + r * math.sin(w))
        fan = [(r, math.radians(turned + w)) for r in range(30, 230, 20) for w in range(-36, 37, 12)]
        if sum(low(height, *spot) - low(scene.H, *spot) > 16 for spot in fan) > 5:
            continue
        mech = ex + back * east, ey + back * north
        if not at(wet, *mech) and clear(high, steep, (ex, ey), mech):
            return ex, ey, turned
    raise ValueError("no spot for the picture `place`")


def solids(pieces, models):
    """The solid boxes of what stands on the map, in studs of the game: those of the places that always stand and of the wreck on
    each site, as `roll` turns it."""
    models, step = {model["name"]: model for model in models}, 2 * scene.R / (len(scene.HIGH) - 1)
    stood = [
        (place["piece"], np.array(place["at"][:3], float), np.array(place["at"][3:], float).reshape(3, 3))
        for place in pieces["fixed"]
    ]
    for site, (name, turned) in wrecked():
        x, y = scene.LAND["sites"][site][:2]
        at = np.array((x * GROW, scene.HIGH[round((y + scene.R) / step), round((x + scene.R) / step)], -y * GROW))
        c, s = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        stood.append((name, at, np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))))
    for name, at, turn in stood:
        for box in models.get(name, {}).get("solid") or []:
            frame = np.array(box["at"], float)
            yield at + turn @ frame[:3], turn @ frame[3:].reshape(3, 3), np.array(box["size"], float) / 2


def free(boxes, x, y, floor):
    """Whether a mech at a place of the plan, on ground this high in studs of the game, is clear of all the boxes."""
    for middle, turn, half in boxes:
        away = np.array((x * GROW, middle[1], -y * GROW)) - middle
        aside = np.maximum(np.abs(turn.T @ away) - half, 0)
        top = middle[1] + np.abs(turn[1]) @ half
        if top > floor + 6 and math.hypot(aside[0], aside[2]) < HALF:
            return False
    return True


def views(pieces, models, shared):
    """The cameras of scene.py, with the mechs in them."""
    high = tops(pieces, models, shared)
    step = 2 * scene.R / (len(scene.HIGH) - 1) * GROW
    steep = np.degrees(np.arctan(np.hypot(*np.gradient(scene.HIGH, step))))
    ground, back, up = scene.ground, scene.arena_places.CAMERA_BACK, scene.arena_places.CAMERA_UP
    wide_open = 2 * math.degrees(math.atan(math.tan(math.radians(35)) * 16 / 9))
    way = lambda turned: (math.cos(math.radians(turned)), math.sin(math.radians(turned)))
    text = ""
    for lift in range(0, 32, 4):
        (x, y), turned = scene.LAND["pads"][lift][:2], float(scene.LAND["faces"][lift])
        east, north = way(turned)
        text += shown(f"lift{lift}", x - back * east, y - back * north, turned, up, -12, wide_open, [(x, y, turned)])
    x, y, _, was = scene.place_view()
    before = studs(x + back * way(was)[0], y + back * way(was)[1])
    x, y, turned = place_spot(high, steep, (x, y, was))
    east, north = way(turned)
    print(MAP, "place: mech was at", before, "and is at", studs(x + back * east, y + back * north))
    cast = [(x + back * east, y + back * north, turned)]
    boxes = list(solids(pieces, models))
    near = sorted(
        ((a, b) for a in range(-120, 121, 30) for b in range(-150, 151, 30)), key=lambda shift: math.hypot(*shift)
    )
    for d, u, h in ((210, -70, 30), (260, 90, 200), (400, -120, 170)):
        for ahead, aside in near:
            px, py = x + east * (d + ahead) + north * (u + aside), y + north * (d + ahead) - east * (u + aside)
            apart = all(math.hypot(px - mx, py - my) > 2 * HALF / GROW for mx, my, _ in cast)
            if apart and abs(ground(px, py) - ground(x, y)) < 90 and free(boxes, px, py, ground(px, py) * GROW):
                cast.append((px, py, turned + h))
                break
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
    spots, old, cx, cy = [], [], x, y
    # Where the mech has room nowhere in the view, the camera steps ahead or to the side, as little as it can.
    steps = [(a, b) for a in range(-200, 321, 40) for b in range(-200, 201, 40)]
    for ahead, aside in sorted(steps, key=lambda step: math.hypot(*step)):
        x, y = cx + east * ahead - north * aside, cy + north * ahead + east * aside
        z = ground(x, y) + up
        for d in range(160, 1301, 10):
            if d > 720 and spots:  # so far away only where nothing closer shows a mech
                break
            for u in (-0.55, 0.55, -0.48, 0.48, -0.4, 0.4, -0.31, 0.31, -0.22, 0.22, -0.11, 0.11, 0):
                px, py = x + east * d + north * u * half * d, y + north * d - east * u * half * d
                foot = ground(px, py)
                line = [
                    at(x + (px - x) * t, y + (py - y) * t) - (z + (foot + 20 - z) * t)
                    for t in np.linspace(0.1, 0.9, 30)
                ]
                low = math.degrees(math.atan2(foot - z, d)) > tip - math.degrees(math.atan(half * 9 / 16)) * 0.84
                if max(line) < 0 and low and at(px, py) < foot + 6:
                    spot = abs(d - 220) / 160 + abs(abs(u) - 0.52), px, py, turned - (16 if u > 0 else -16)
                    # What was chosen before: from fewer places, without the room.
                    if not (ahead or aside) and d % 20 == 0 and abs(u) in (0.55, 0.4, 0.22) and (d <= 720 or not old):
                        old.append(spot)
                    level = np.ptp(disk(scene.HIGH, px, py, FEET)) <= LEVEL
                    if level and clear(high, steep, (x, y), (px, py)):
                        spots.append(spot)
        if spots:
            break
    print(MAP, "hero: mech was at", studs(*min(old)[1:3]) if old else None, end=" ")
    print("and is at", studs(*min(spots)[1:3]) if spots else None)
    text += shown("hero", x, y, turned, up, tip, fov, [min(spots)[1:]] if spots else [])
    cast = [
        (a, b, 60 * k) for k, (a, b) in enumerate(((-1400, -900), (900, -1500), (1500, 500), (-700, 900), (300, -600)))
    ]
    text += shown("air", 0, -2750, 90, 0, -40, 91.5, cast, high=2100)

    rolled = [None] * 10
    for site, (name, turned) in wrecked():
        assert rolled[site] is None, f"two wrecks on site {site}"
        rolled[site] = f'\t\t{{ "{name}", {turned:.1f} }},\n'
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
    for name in ("WreckCars", "WreckCarsNormal"):  # any picture that is there does until main.luau puts in the new ones
        ids.setdefault(name, ids["StadiumCrowd"])
    lost = {mesh["name"] for model in models for mesh in model["meshes"]} - set(own) - waiting - set(ids)
    assert not lost and not waiting & set(own), (lost, waiting & set(own))

    scripts = {name: (MAPS / f"{name}.luau").read_text() for name in ("arena_ground", "wrecks", "lift_plates")}
    scripts["wreck_assets"] = has["wreck_assets"]
    grower = (MAPS.parents[1] / "src/client/GroundCover.luau").read_text()
    rules = 'ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GroundCover")'
    assert rules in grower
    scripts["CoverClient"] = grower.replace(rules, "script.Parent.CoverRules")
    scripts["CoverRules"] = (MAPS.parents[1] / "src/shared/GroundCover.luau").read_text()
    scripts |= {
        **{
            name: (MAPS.parents[1] / f"src/shared/{name}.luau").read_text()
            for name in ("Skies", "FarShadow", "Footprint", "FxImages")
        },
        "views": views(pieces, models, has),
    }
    scripts |= {"shapes": f"return {{\n{''.join(shapes)}}}\n"}
    scripts |= {file.stem: file.read_text() for file in (RUN / "studio").glob("*.luau")}
    texts = {"list": json.dumps(listed, separators=(",", ":")), "ids": json.dumps(ids, separators=(",", ":"))}
    write(scripts, texts | {"meshes": packed})


if __name__ == "__main__":
    shared() if MAP == "shared" else main()
