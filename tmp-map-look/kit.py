"""Packs the plugins that show the seven maps in Studio without an upload:

    python3 kit.py shared <the first arena's ArenaLook.rbxmx> <plugin.rbxmx>
    python3 kit.py <map>  first.json.zst <plugin.rbxmx>

The first one has the pieces that all maps share and that are not uploaded as they are now, taken from the first arena's plugin
(tmp-arena-look6 on tmp/arena-look). Each map has its own meshes and its list. first.json.zst is the part of that plugin that a map
needs. Run it in models/map/arenas' own setup, after pack.py and pieces.py. main.luau says what the plugins do.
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
# than TALL is between it and the camera. In `hero` the ground under its four feet, FOOT from its middle each way, differs by
# at most LEVEL.
CLEAR, STEEP, TALL, FOOT, LEVEL = 45, 25, 40, 35, 4
# Sight goes through cubes this wide, in studs of the game, that something standing is in: finer than any rock, and coarse
# enough that the places sampled on a mesh leave no holes. Pieces with these names are rock.
CUBE, ROCKS = 8, re.compile("Cliff|Face|Boulder|Rubble|Bank|[Rr]ock")
# A mech with its guns, in studs of the game: half as wide, and how high.
BODY, HIGHEST = 45, 105
# Half of how wide a mech is, in studs of the game: this far it stays from the solid boxes of a place.
HALF = 45
import folders  # noqa: E402
from draw import PAINT  # noqa: E402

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


def first(path=FIRST):
    """What the first arena's plugin has in it, by name: its scripts, and its long texts in one piece."""
    if path.endswith(".zst"):
        kept = json.loads(zstandard.ZstdDecompressor().decompress(pathlib.Path(path).read_bytes()))
        return kept | {"meshes": first(str(HERE / "MapLook_shared.rbxmx"))["meshes"]}
    found = {}
    named = lambda thing: thing.find("Properties/string[@name='Name']").text
    for thing in xml.etree.ElementTree.parse(path).getroot().find("Item").findall("Item"):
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
    # In Studio a build may keep each frame for longer than in a running game, so that it is done sooner.
    children = children.replace("os.clock() - started > 0.1 then", "os.clock() - started > 0.8 then")
    pathlib.Path(OUT).write_text(f'<roblox version="4">{item("Folder", "MechaMapLook_" + MAP, children)}</roblox>')
    print(MAP, scripts["shapes"].count("name ="), "meshes,", pathlib.Path(OUT).stat().st_size // 1000, "KB")


def pixels(name):
    """A picture of 1024 x 1024 that isn't uploaded yet, as text."""
    picture = Image.open(folders.OUT / f"pictures/{name}.png").convert("RGBA")
    return base64.b64encode(zstandard.ZstdCompressor(level=19).compress(picture.tobytes())).decode()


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
        has[f"sand{number}"] = pixels(f"LiftSand{number}")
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


def cubes(places):
    """The number of the cube that each place of the game is in."""
    x, y, z = (np.floor(places[..., k] / CUBE).astype(np.int64) + 4096 for k in range(3))
    return (x << 26) | (y << 13) | z


def big_one(pieces):
    """The landmark's model."""
    return next(model for model in pieces["models"] if model["group"] == "fixed" and not model["name"].endswith("Camp"))


def tops(pieces, models, shared):
    """How high anything stands over the ground, in studs of the game, on the grid of scene.HIGH: what always stands and the
    wrecks that the pictures roll. `shared` is the first arena's plugin, for the meshes that all maps have. Plants, litter and
    what lies flat are in nobody's way.

    Also for sight: the cubes that the landmark ("mark"), rock ("rock") and all else ("other") are in, places on the landmark,
    and places on what stands of the wreck on each site."""
    high, step = np.zeros_like(scene.HIGH), 2 * scene.R / (len(scene.HIGH) - 1)
    blob = zstandard.ZstdDecompressor().decompress(base64.b64decode(shared["meshes"]))
    about = r'name = "([^"]+)", at = (\d+), corners = (\d+), triangles = (\d+), size = Vector3.new\(([^)]+)\)'
    packed = {found[0]: found[1:] for found in re.findall(about, shared["shapes"])}
    kept, random = np.load(RUN / "meshes.npz"), np.random.default_rng(1)
    models = {model["name"]: model for model in models}
    cache = {}
    filled = {"mark": [], "rock": [], "other": []}
    mark, own, big = [], {}, big_one(pieces)["name"]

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

    def stand(place, at, turn, kind="other", site=None):
        model = models.get(place["piece"])
        if not model or model["group"] in ("plant", "litter", "track", "mark"):
            return
        frame = np.array(place["at"], float)
        here, turned = at + turn @ frame[:3], turn @ frame[3:].reshape(3, 3)
        scale = np.array(place.get("scale", (1, 1, 1)), float)
        if place["piece"].startswith(big):
            kind = "mark"
        elif kind == "other" and ROCKS.search(place["piece"]):
            kind = "rock"
        for mesh in model["meshes"]:
            places = here + (points(mesh["name"]) + mesh["middle"]) * scale @ turned.T
            of = "rock" if kind == "other" and ROCKS.search(mesh["name"]) else kind
            filled[of].append(np.unique(cubes(places)))
            if place["piece"] == big:
                mark.append(places[:: max(len(places) // 200, 1)])
            elif site is not None and of == "other":
                own.setdefault(site, []).append(places[:: max(len(places) // 8, 1)])
            x, y = places[:, 0] / GROW, -places[:, 2] / GROW
            inside = np.maximum(np.abs(x), np.abs(y)) < scene.R
            row, column = (np.round((v[inside] + scene.R) / step).astype(int) for v in (y, x))
            np.maximum.at(high, (row, column), places[inside, 1] - scene.HIGH[row, column])
        for thing in model.get("small", []) + model.get("rocks", []):
            stand(thing, here, turned, kind, site)

    for place in pieces["fixed"]:
        stand(place, np.zeros(3), np.eye(3))
    for site, turned in wrecked():
        x, y = scene.LAND["sites"][site][:2]
        at = x * GROW, scene.HIGH[round((y + scene.R) / step), round((x + scene.R) / step)], -y * GROW
        c, s = math.cos(math.radians(turned[1])), math.sin(math.radians(turned[1]))
        stand({"piece": turned[0], "at": [*at, c, 0, s, 0, 1, 0, -s, 0, c]}, np.zeros(3), np.eye(3), site=site)
    filled = {kind: np.unique(np.concatenate(found or [np.empty(0, np.int64)])) for kind, found in filled.items()}
    return high, filled, np.concatenate(mark), {site: np.concatenate(found) for site, found in own.items()}


def eye_at(x, y, up):
    """A camera over a place of the plan, in studs of the game."""
    return np.array((x, scene.ground(x, y) + up, -y)) * GROW


def frame(turned, tip, wide):
    """Ahead, right and up of a 16:9 camera, the last two as long as to the edge of the picture one stud ahead."""
    a, b = math.radians(turned), math.radians(tip)
    ahead = np.array((math.cos(a) * math.cos(b), math.sin(b), -math.sin(a) * math.cos(b)))
    right = np.cross(ahead, (0, 1, 0)) / math.cos(b)
    half = math.tan(math.radians(wide / 2))
    return ahead, right * half, np.cross(right, ahead) * half * 9 / 16


def on_screen(eye, view, places):
    """Where places are in the picture, -1 to 1 from edge to edge, the middle at 0."""
    ahead, right, over = view
    far = np.maximum((places - eye) @ ahead, 1e-6)
    return (places - eye) @ right / (right @ right) / far, (places - eye) @ over / (over @ over) / far


def sight(eye, places, filled, kinds, short=CUBE * 1.5):
    """Which places the camera sees past the ground and these kinds of things. What is `short` studs before a place does not
    count: that is the thing itself."""
    ways = places - eye
    far = np.linalg.norm(ways, axis=1)
    share = np.arange(0, far.max(), CUBE / 2) / far[:, None]
    spots = eye + ways[:, None] * share[..., None]
    step, last = 2 * scene.R / (len(scene.HIGH) - 1) * GROW, len(scene.HIGH) - 1
    column = np.clip(np.round((spots[..., 0] + scene.R * GROW) / step).astype(int), 0, last)
    row = np.clip(np.round((scene.R * GROW - spots[..., 2]) / step).astype(int), 0, last)
    hit = spots[..., 1] < scene.HIGH[row, column]
    keys = cubes(spots)
    for kind in kinds:
        if len(filled[kind]):
            at = np.minimum(np.searchsorted(filled[kind], keys), len(filled[kind]) - 1)
            hit |= filled[kind][at] == keys
    return ~(hit & (share < 1 - short / far[:, None])).any(1)


def mech_places(x, y, floor=None):
    """Places all over a mech that stands there."""
    floor = scene.ground(x, y) if floor is None else floor
    foot = np.array((x, floor, -y)) * GROW
    return foot + [(a, b, c) for a in (-30, 0, 30) for b in (15, 45, 75, HIGHEST) for c in (-30, 0, 30)]


def whole(eye, view, x, y):
    """Whether a mech that stands there is in the picture from its feet to its head."""
    foot = np.array((x, scene.ground(x, y), -y)) * GROW
    box = foot + [(a, b, c) for a in (-BODY, BODY) for b in (-4, HIGHEST) for c in (-BODY, BODY)]
    across, up = on_screen(eye, view, box)
    return np.abs(across).max() < 0.97 and np.abs(up).max() < 0.97


def level(x, y, turned):
    """Whether the ground under all four feet of a mech is as high."""
    a = math.radians(turned)
    ahead, aside = (
        (math.cos(a) * FOOT / GROW, math.sin(a) * FOOT / GROW),
        (math.sin(a) * FOOT / GROW, -math.cos(a) * FOOT / GROW),
    )
    feet = [(x + i * ahead[0] + j * aside[0], y + i * ahead[1] + j * aside[1]) for i in (-1, 1) for j in (-1, 1)]
    return np.ptp(np.concatenate([disk(scene.HIGH, *spot, 10) for spot in [*feet, (x, y)]])) <= LEVEL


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


def place_shares(eye, view, x, y, things, filled):
    """How much of a place the camera sees, and how much of what is in the middle half of the picture it sees past rock."""
    spots = [(x + a, y + b) for a in range(-100, 101, 25) for b in range(-100, 101, 25)]
    places = np.array([(a * GROW, scene.ground(a, b) * GROW + 12, -b * GROW) for a, b in spots])
    if things is not None:
        places = np.concatenate((places, things[:: max(len(things) // 150, 1)]))
    across, up = on_screen(eye, view, places)
    middle = (np.abs(across) <= 0.5) & (np.abs(up) <= 0.5)
    seen = sight(eye, places, filled, ("rock", "mark"), 40)
    return seen.mean(), seen[middle].mean() if middle.any() else 0.0


def near_rocks(models):
    """Where the big rocks of the ten places stand, as `roll` turns them, on the plan."""
    models, spots = {model["name"]: model for model in models}, []
    for site, (name, turned) in wrecked():
        x, y = scene.LAND["sites"][site][:2]
        c, s = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        for rock in models[name].get("rocks") or []:
            # The long rocks count at both ends and in between.
            long = {"Arch": 270, "Fin": 270, "Wall": 210}.get(rock["piece"], 0) * max(rock.get("scale") or [1])
            for along in (-1, -0.5, 0, 0.5, 1):
                a, b = (rock["at"][k] + rock["at"][3 if k == 0 else 9] * along * long for k in (0, 2))
                spots.append((x + (c * a + s * b) / GROW, y - (c * b - s * a) / GROW))
    return np.array(spots)


def place_spot(high, steep, was, filled, own, wide, models):
    """scene.place_view() as it was, or the nearest like it where the front mech has room and is whole in the picture, and no
    rock stands before the place in the middle of it: a camera, its heading, and how far ahead of it the mech stands."""
    back, up, far = scene.arena_places.CAMERA_BACK, scene.arena_places.CAMERA_UP, scene.PLACE_FROM
    height = footing.raised(scene.H, np.load(RUN / "solids.npy"))
    at = lambda a, x, y: a[round((y + scene.R) / scene.CELL), round((x + scene.R) / scene.CELL)]
    paint = np.isin(scene.PAINT, (scene.arena_export.ROCK, scene.arena_export.SECOND))
    wet = np.pad(paint, ((0, 1), (0, 1)), mode="edge")
    found, rocks = [], near_rocks(models)
    for site, (x, y, *_) in enumerate(scene.LAND["sites"]):
        for turned in range(0, 360, 5):
            for d in (far, far - 40, far + 40, far - 80, far + 80):
                east, north = math.cos(math.radians(turned)), math.sin(math.radians(turned))
                ex, ey = x - d * east, y - d * north
                off = abs((turned - was[2] + 180) % 360 - 180)
                score = math.hypot(ex - was[0], ey - was[1]) / 100 + off / 30 + abs(d - far) / 80
                if math.hypot(ex, ey) <= 2850:
                    found.append((score, ex, ey, turned, x, y, site))
    best = None
    for _, ex, ey, turned, x, y, site in sorted(found):
        east, north = math.cos(math.radians(turned)), math.sin(math.radians(turned))
        # A player's camera never stands with its nose at a rock.
        if (np.hypot(*(rocks - (ex, ey)).T) < 74).any():
            continue
        eye, d = scene.ground(ex, ey) + up, math.hypot(x - ex, y - ey)
        share = np.linspace(0, 0.8, 60)
        line = [at(height, ex + d * s * east, ey + d * s * north) for s in share]
        if (line > eye - (eye - at(scene.H, x, y) - 30) * share).any():
            continue  # something hides the place
        low = lambda a, r, w: at(a, ex + r * math.cos(w), ey + r * math.sin(w))
        fan = [(r, math.radians(turned + w)) for r in range(30, 230, 20) for w in range(-36, 37, 12)]
        if sum(low(height, *spot) - low(scene.H, *spot) > 16 for spot in fan) > 5:
            continue
        lens, view = eye_at(ex, ey, up), frame(turned, -12, wide)
        for ahead in (back, back + 15, back + 30, back + 45):  # farther off where it would be cut at the lower edge
            mech = ex + ahead * east, ey + ahead * north
            if (
                not at(wet, *mech)
                and whole(lens, view, *mech)
                and clear(high, steep, (ex, ey), mech)
                and sight(lens, mech_places(*mech), filled, ("rock", "other", "mark")).mean() >= 0.9
            ):
                break
        else:
            continue
        seen, middle = place_shares(lens, view, x, y, own.get(site), filled)
        if best is None or (middle, seen) > best[0]:
            best = (middle, seen), (ex, ey, turned, ahead)
        if middle >= 0.98 and seen >= 0.6:
            return ex, ey, turned, ahead
    if best is None:
        raise ValueError("no spot for the picture `place`")
    return best[1]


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
    high, filled, mark, own = tops(pieces, models, shared)
    step = 2 * scene.R / (len(scene.HIGH) - 1) * GROW
    steep = np.degrees(np.arctan(np.hypot(*np.gradient(scene.HIGH, step))))
    ground, back, up = scene.ground, scene.arena_places.CAMERA_BACK, scene.arena_places.CAMERA_UP
    wide_open = 2 * math.degrees(math.atan(math.tan(math.radians(35)) * 16 / 9))
    way = lambda turned: (math.cos(math.radians(turned)), math.sin(math.radians(turned)))
    text = ""
    # Danny's agent asked for these on its two maps, because a pilot there may not see where to go.
    more = {"slag_works": (5, 21, 23), "crevasse": (17, 22, 27)}.get(scene.MAP, ())
    for lift in (*range(0, 32, 4), *more):
        (x, y), turned = scene.LAND["pads"][lift][:2], float(scene.LAND["faces"][lift])
        east, north = way(turned)
        text += shown(f"lift{lift}", x - back * east, y - back * north, turned, up, -12, wide_open, [(x, y, turned)])
    x, y, _, was = scene.place_view()
    x, y, turned, ahead = place_spot(high, steep, (x, y, was), filled, own, wide_open, models)
    east, north = way(turned)
    cast = [(x + ahead * east, y + ahead * north, turned)]
    lens, view = eye_at(x, y, up), frame(turned, -12, wide_open)
    boxes = list(solids(pieces, models))
    near = sorted(
        ((a, b) for a in range(-240, 241, 30) for b in range(-300, 301, 30)), key=lambda shift: math.hypot(*shift)
    )
    for d, u, h in ((210, -70, 30), (260, 90, 200), (400, -120, 170)):
        for ahead, aside in near:
            px, py = x + east * (d + ahead) + north * (u + aside), y + north * (d + ahead) - east * (u + aside)
            apart = all(math.hypot(px - mx, py - my) > 2 * HALF / GROW for mx, my, _ in cast)
            if (
                apart
                and abs(ground(px, py) - ground(x, y)) < 90
                and free(boxes, px, py, ground(px, py) * GROW)
                and disk(high, px, py, HALF).max() <= 6  # houses and tanks of the place have no solid boxes
                and whole(lens, view, px, py)
                and sight(lens, mech_places(px, py), filled, ("rock", "mark")).mean() >= 0.7
            ):
                cast.append((px, py, turned + h))
                break
    text += shown("place", x, y, turned, up, -12, wide_open, cast)

    x, y, up, tx, ty, tz = HERO[MAP]
    fov = scene.FOV.get(MAP, 66)
    half = math.tan(math.radians(fov / 2))
    big = big_one(pieces)
    base = next(place["at"][1] for place in pieces["fixed"] if place["piece"] == big["name"])
    kept = np.load(RUN / "meshes.npz")
    tall = max(mesh["middle"][1] + np.ptp(kept[mesh["name"] + ".places"][:, 1]) / 2 for mesh in big["meshes"])
    upper = mark[mark[:, 1] > base + tall / 3]
    upper = upper[np.random.default_rng(1).choice(len(upper), min(len(upper), 200), replace=False)]
    height = footing.raised(scene.H, np.load(RUN / "solids.npy"))
    at = lambda a, b: height[round((b + scene.R) / scene.CELL), round((a + scene.R) / scene.CELL)]
    cx, cy, best, tries = x, y, None, 0
    # Where the landmark is hidden or the mech has no room, the camera takes the nearest spot that will do.
    steps = [(a, b) for a in range(-400, 401, 40) for b in range(-400, 401, 40)]
    for ahead, aside in sorted(steps, key=lambda step: math.hypot(*step)):
        east, north = way(math.degrees(math.atan2(ty - cy, tx - cx)))
        x, y = cx + east * ahead - north * aside, cy + north * ahead + east * aside
        if max(abs(x), abs(y)) > 2900:
            continue
        z, dist = ground(x, y) + up, math.hypot(tx - x, ty - y)
        turned = math.degrees(math.atan2(ty - y, tx - x))
        east, north = way(turned)
        top = math.atan2((base + tall) / GROW - z, dist * 0.9)
        tip = max(math.atan2(tz - z, dist) * 0.5, top - math.atan(half * 9 / 16) * 0.86)
        tip = min(max(math.degrees(tip), -4), 9)
        lens, view = eye_at(x, y, up), frame(turned, tip, fov)
        # Nothing right in front of the camera.
        ways = [
            view[0] + view[1] * a + view[2] * b for a in np.linspace(-0.9, 0.9, 9) for b in np.linspace(-0.6, 0.9, 6)
        ]
        if sight(lens, lens + 250 * np.array(ways), filled, ("rock", "other", "mark"), 0).mean() < 0.95:
            continue
        seen = sight(lens, upper, filled, ("rock", "other")).mean()
        tries += best is not None
        if tries > 60:  # a mech that is far off will do, when no camera this near has one close by
            break
        spots = []
        for d in range(160, 721, 10):
            if d > 440 and spots:  # so far away only where nothing closer shows a mech
                break
            for u in (-0.55, 0.55, -0.48, 0.48, -0.4, 0.4, -0.31, 0.31, -0.22, 0.22, -0.11, 0.11, 0):
                px, py = x + east * d + north * u * half * d, y + north * d - east * u * half * d
                foot, heading = ground(px, py), turned - (16 if u > 0 else -16)
                if at(px, py) < foot + 6 and whole(lens, view, px, py) and level(px, py, heading):
                    spots.append((abs(d - 220) / 160 + abs(abs(u) - 0.52), px, py, heading))
        for spot in sorted(spots):
            px, py = spot[1:3]
            if clear(high, steep, (x, y), (px, py)) and (
                sight(lens, mech_places(px, py), filled, ("rock", "other", "mark")).mean() >= 0.9
            ):
                # The landmark counts first, then a mech that is near enough to be seen well.
                near_by = math.hypot(px - x, py - y) <= 440
                rank = min(seen, 0.85), near_by
                if best is None or rank > best[0]:
                    best = rank, x, y, turned, tip, spot[1:]
                break
        if best is not None and best[0] >= (0.85, True):
            break
    if best is None:
        raise ValueError("no spot for the picture `hero`")
    _, x, y, turned, tip, mech = best
    text += shown("hero", x, y, turned, up, tip, fov, [mech])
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
    # A place that this map has in a version of its own (dry_wrecks.py) comes only once, or the game could pick the shared one.
    places = {model["name"] for model in pieces["models"] if model["group"] == "module"}
    models = [model for model in models if model["group"] != "module" or model["name"] not in places]
    known = {model["name"] for model in models} | {model["name"] for model in pieces["models"]}
    assert used <= known, used - known
    # A map's own place with the name of a shared one takes its stead, or the kit would hold two and clone the first.
    own_places = {model["name"] for model in pieces["models"] if model["group"] == "module"}
    models = [model for model in models if model["name"] not in own_places]
    models = [model for model in models if model["group"] != "edge"] + pieces["models"]
    models += [model for model in base["models"] if model["group"] == "edge"]
    # The cars' colors changed since the first arena's plugin was packed. wrecks.py changes some of the other paints.
    paints = base["paints"] | {name: color for name, color in PAINT.items() if name.startswith("auto_")}
    if MAP == "dry_dock":
        # The mechs of the shared places, such as the Robot Wreck, wear colors as strong as this map's own.
        paints |= {"old_sage": "#B4623A", "old_teal": "#38877C", "old_blue": "#3A6590", "old_ochre": "#BC8730", "old_orange": "#B85B2E"}
    listed = dict(paints=paints, models=models, fixed=pieces["fixed"], far=[], fillers=pieces["fillers"])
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
    if MAP == "dry_dock":
        scripts["dry_dock_horizon"] = (MAPS / "arenas/dry_dock_horizon.luau").read_text()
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
    if MAP == "dry_dock":
        # More haze, so near, middle and far come apart. All skies get this value with the new hangar (draft PR 1253).
        assert "Skies.HAZE = 0.085" in scripts["Skies"]
        scripts["Skies"] = scripts["Skies"].replace("Skies.HAZE = 0.085", "Skies.HAZE = 0.12")
    scripts |= {"shapes": f"return {{\n{''.join(shapes)}}}\n"}
    scripts |= {file.stem: file.read_text() for file in (RUN / "studio").glob("*.luau")}
    texts = {"list": json.dumps(listed, separators=(",", ":")), "ids": json.dumps(ids, separators=(",", ":"))}
    with open(RUN / "looks.json") as file:
        if "crust" in json.load(file).get("pool", {}):
            texts["crust"] = pixels("PoolCrust")
    if (folders.OUT / "pictures/StadiumCrowd2.png").exists():
        texts["crowd"] = pixels("StadiumCrowd2")
    if MAP == "fairground":  # for a trial of its water
        texts["ripples"] = pixels("PoolRipples")
    write(scripts, texts | {"meshes": packed})


if __name__ == "__main__":
    shared() if MAP == "shared" else main()
