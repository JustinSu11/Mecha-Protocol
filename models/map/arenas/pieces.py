"""Lists what stands on a map for wrecks.luau: python3 pieces.py <map>

Writes <map>/pieces.json, in the same form as wrecks.json: `models` has this map's own landmark, trees and small things, `fixed` has the
place of everything that stands there in every match, with the stadium wall around it, and `colors` says which rock, dust and
cut stone the map has. The landmark's own stone has no paint but a material of Roblox and a color, and a tree has one color for
each of its tints: the `tint` of its place says which one it takes. The scrap walls, rocks and wrecks come from wrecks.py and
are the same on every map. The meshes themselves go into <map>/glb/ for `lune run models`, and into <map>/meshes.npz for upload.py.
Needs what pack.py wrote.
"""

import json
import math
import sys
from importlib import import_module

import folders
import bpy
import numpy as np
from mathutils import Matrix

import arena_export
import arena_far
import arena_places
import camps
import dry_wrecks
import dry_dock_own
import edges
import flora
import giants
import lift_rocks
import litter
import low_gaps
import pack
import plants
import rills
import small
import stadium
import tracks
import ways
import wrecks
from looks import GROUND, LOOKS, MEADOW, PLANTS, hexed, mixed, usual
from props import FALLS, made
from rocks import BOULDERS

GROW = wrecks.GROW


class Tree:
    """A tree in the form of a wreck, but with a color instead of each paint."""

    def __init__(self, kind, index):
        self.kind, self.index, self.name = kind, index, f"Tree{kind.title()}{index + 1}"
        self.solid, self.spots, self.props, self.rocks, self.hills = [], [], [], [], []
        self.ground = self.beam = None

    def objects(self):
        made = {}
        for role, mesh in flora.KINDS[self.kind][self.index]():
            if not mesh.uv_layers:
                mesh.uv_layers.new(name="UVMap")
            thing = bpy.data.objects.new(role, mesh)
            bpy.context.scene.collection.objects.link(thing)
            made[role] = [thing]
        return made


def stones(name):
    """What the landmark's own stone is made of in Roblox, by its name: a material and a color."""
    with open(folders.run(name) + "looks.json") as file:
        kinds = json.load(file)["kinds"]
    code = lambda color: "#" + "".join(f"{round(v):02x}" for v in color)
    made = {"rock": next((material, code(color)) for material, color in kinds if material == "Rock")}
    for kind, words in getattr(import_module(name), "KINDS", {}).items():
        if words is None:  # the map's second ground
            made[kind] = (kinds[arena_export.SECOND][0], code(kinds[arena_export.SECOND][1]))
        elif kind in ("rock", "bed") or (name, kind) == (
            "dry_dock",
            "top",
        ):  # rock of another color than the map's, and darker beds in it
            made[kind] = ("Rock", hexed(words["code"], "Rock"))
        elif words.get("glow", 0) > 1:  # what shines on its own is made of Neon, which shows its color as it is
            made[kind] = ("Neon", words["code"])
        else:
            # Tried side by side in Roblox on 2026-12-27: ice and crystals of Glass mirror the sky, of Plastic they look like toys.
            stuff = "Snow" if kind == "snow" else "Glass" if name in ("glacier", "crevasse") else "Plastic"
            made[kind] = (stuff, hexed(words["code"], kind.title()))
    return made


def regrouped(thing, groups):
    """The same landmark or tree, but with some of its paints under another name, or in one mesh with another paint."""
    objects = thing.objects

    def renamed():
        made = {}
        for paint, things in objects().items():
            made.setdefault(groups.get(paint, paint), []).extend(things)
        return made

    thing.objects = renamed
    return thing


def landmark(name):
    module = import_module(name)
    return regrouped(module.landmark(), getattr(module, "SAME", {}))


def trees(name):
    """Every tree that a map can have, by the name it has in fixed.json."""
    kind = LOOKS[name]["trees"]
    return {f"Tree:{kind}:{index}": Tree(kind, index) for index in range(len(flora.KINDS[kind]) if kind else 0)}


def settled(small, at, land):
    """The same small things, but as high over the ground under each of them as they were drawn. wrecks.luau adds the height of the
    ground when it builds them, and a landmark is drawn on its ground already."""
    middle, turn = np.array(at[:3]), np.array(at[3:]).reshape(3, 3)
    x, y, z = turn @ np.array([thing["at"][:3] for thing in small]).T + middle[:, None]
    for thing, over in zip(small, y - arena_places.ground_of(land)(x / GROW, -z / GROW) * GROW):
        thing["at"][1] = round(float(over), 4)


def seat(ground, thing, x, y):
    """How high a boulder stands: a little more than half of it is in the ground, or its round side hangs over the grass. It's
    what `seated` in wrecks.luau does with the ground in the game."""
    low, high = np.array(BOULDERS[thing["piece"]]) * thing["scale"]
    reach = (high - low)[:2] * 0.35
    around = [(x, y)] + [(x + reach[0] * math.cos(a), y + reach[1] * math.sin(a)) for a in np.arange(8) * math.pi / 4]
    return min(float(ground.at(*spot)) for spot in around) - 0.03 * (high - low)[2] - (low + high)[2] / 2


def recolored(name):
    """Gives the kinds of ground the colors that looks.py has now, so a new color doesn't need pack.py."""
    with open(folders.run(name) + "looks.json") as file:
        look = json.load(file)
    look["kinds"] = pack.looks(name)["kinds"]
    with open(folders.run(name) + "looks.json", "w") as file:
        json.dump(look, file, indent=1)


def main(name):
    run, look, stone = folders.run(name), usual(name), stones(name)
    recolored(name)
    giants.stand_in()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    names = {key: make().name for key, make in wrecks.FIXED.items()}
    listed, count, kept = [], {}, {}

    def painted(meshes):
        unknown = {m[1] for m in meshes} - {*wrecks.PAINT, "stone", "any"}
        assert not unknown, f"no paint is called {unknown}"
        listed = [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in meshes]
        # What lies on roofs and trucks here is snow, which in the paint of old plaster looked like sand.
        if name == "glacier":
            for mesh in listed:
                if mesh["paint"] == "chalk":
                    mesh |= {"paint": None, "material": "Snow", "color": hexed("#eef3f7", "Snow")}
        return listed

    def add(about, meshes, size):
        listed.append(about)
        wrecks.save(run + f"glb/map/{size}/{about['name']}.glb", meshes)
        count[about["name"]] = (len(meshes), sum(len(m[5]) for m in meshes))
        for mesh, _, *shape in meshes:
            kept.update({f"{mesh}.{key}": np.array(values) for key, values in zip(arena_far.SHAPE, shape)})

    for key, group, thing in [
        (name, "fixed", landmark(name)),
        *((key, "tree", tree) for key, tree in trees(name).items()),
    ]:
        names[key] = thing.name
        meshes = list(wrecks.pieces(thing, GROW, join=True))
        if group == "tree":
            about = {"group": group, **wrecks.describe(thing, GROW), "material": "Wood"}
            colors = flora.tints(thing.kind)
            if name == "caldera":  # burnt wood here is ash brown, or a bush is a black fork
                colors = [dict(tint, wood="#6e6056", leaf2="#a08a7c") for tint in colors]
            about["meshes"] = []
            for m in meshes:
                # The core of a crystal is Neon, which shows its color as it is.
                shines = thing.kind == "crystal" and m[1] == "snow"
                codes = [tint[m[1]] if shines else hexed(tint[m[1]]) for tint in colors]
                about["meshes"].append(
                    {"name": m[0], "colors": codes, "middle": wrecks.middle(m[2])}
                    | ({"material": "Neon"} if shines else {})
                )
            add(about, meshes, "medium")
            continue
        # A landmark is two models in the same place: the stone, with everything that is solid, and what people built on it. The crust
        # around a lake of lava is a third, because it's wider than one mesh may be and a model has at most 12.
        shore = [m for m in meshes if m[1] == "crust"]
        nature = [m for m in meshes if m[1] in stone and m[1] != "crust"]
        built = [m for m in meshes if m[1] not in stone]
        about = {"group": group, **wrecks.describe(thing, GROW), "material": "Concrete"}
        about["meshes"] = [
            {"name": m[0], "middle": wrecks.middle(m[2])} | dict(zip(("material", "color"), stone[m[1]]))
            for m in nature
        ]
        add(about, nature, "large")
        if shore:
            about = {"group": group, "name": thing.name + "Shore", "material": "Concrete", "solid": [], "scrap": []}
            about["meshes"] = [
                {"name": m[0], "middle": wrecks.middle(m[2])} | dict(zip(("material", "color"), stone[m[1]]))
                for m in shore
            ]
            add(about, shore, "large")
        about = {"group": group, "name": thing.name + "Camp", "material": "Metal", "solid": [], "scrap": []}
        about["meshes"] = painted(built)
        add(about, built, "large")
        own = {name for name, *_ in thing.props if name in small.OWN}
    for stop in camps.stops(name).values():
        listed.append({"group": "stop", **wrecks.describe(stop, GROW), "meshes": []})
        names[stop.name] = stop.name
        own |= {name for name, *_ in stop.props if name in small.OWN}
    # The small things that no other map has. The rest are in wrecks.json.
    for small_ in sorted(own):
        meshes = list(wrecks.pieces(made(small_), GROW))
        about = {
            "group": "small",
            "name": small_,
            "material": "Metal",
            "solid": [],
            "scrap": [],
            "falls": small_ in FALLS,
        }
        about["meshes"] = painted(meshes)
        add(about, meshes, "large")
    # The stones and bits on the open ground (litter.py), the same shapes on several maps, in this map's colors.
    for title, things in litter.carpets(name):
        about = {"group": "litter", "name": title, "material": "Rock", "solid": [], "scrap": []}
        meshes = []
        for thing, _, _ in things:
            places, *rest = wrecks.triangles(thing)
            meshes.append((thing.name.split(".")[0], None, [tuple(v * GROW for v in p) for p in places], *rest))
        about["meshes"] = [
            {"name": m[0], "middle": wrecks.middle(m[2]), "material": material, "color": hexed(color, material)}
            for m, (_, material, color) in zip(meshes, things)
        ]
        add(about, meshes, "medium")
    np.savez_compressed(run + "meshes.npz", **kept)
    # The plants that all maps share, in this map's colors. They come after those of wrecks.json, so these count.
    colors = dict(
        zip((plants.STRAW, *plants.SAGE, plants.WOOD), (PLANTS[name][0], *[PLANTS[name][1]] * 2, PLANTS[name][2]))
    )
    for group, things in plants.plants():
        meshes = [
            {
                "name": thing.name.split(".")[0],
                "middle": wrecks.middle([[v * GROW for v in place] for place in wrecks.triangles(thing)[0]]),
                "material": "Fabric",
                "color": hexed(colors[color], "Fabric"),
            }
            for thing, color in things
        ]
        listed.append(
            {"group": "plant", "name": group, "material": "Grass", "solid": [], "scrap": [], "meshes": meshes}
        )
    # A meadow has a carpet of its own grass: the same clumps in the color of the map's bushes, some of them paler.
    for index, (clump, paler) in enumerate((("Grass1", 0), ("Grass2", 0), ("Grass1", 0.22)) * (name in MEADOW), 1):
        mesh = next(item for item in listed if item["name"] == clump)["meshes"][0]
        color = hexed(mixed(PLANTS[name][1], "#ffffff", paler), "Fabric")
        listed.append(
            {
                "group": "plant",
                "name": f"Meadow{index}",
                "material": "Grass",
                "solid": [],
                "scrap": [],
                "meshes": [mesh | {"color": color}],
            }
        )
    fixed, ground = [], arena_places.Land(run + "land.npz")
    both = []
    for path in ("fixed.json", "open.json"):  # what dress.py and open_ground.py put down
        with open(run + path) as file:
            both.append(giants.settled(run, json.load(file)))
    walls = np.array([thing["at"][:2] for thing in sum(both, []) if thing.get("piece", "").startswith("Face")])
    for placed in both:
        for thing in placed:
            if thing["kind"] == "wreck":
                continue  # the game picks those for each match
            x, y, z, *turn = thing["at"]
            if thing["piece"].startswith("Boulder"):
                z = seat(ground, thing, x, y)
            if thing["piece"].startswith("RoadScrap"):
                around = [float(ground.at(x + dx, y + dy)) for dx in (-20, 0, 20) for dy in (-20, 0, 20)]
                if max(around) - min(around) > 18 or np.hypot(*(walls - (x, y)).T).min() < 36:
                    continue  # scrap doesn't stay on the ledge of a cliff, where it looked glued to the wall
            at = Matrix((turn[0:3], turn[3:6], turn[6:9])).to_4x4()
            at.translation = (x, y, z)
            if thing["piece"] == name:
                solid = [{**box, "frame": at @ box["frame"]} for box in landmark(name).solid]
            at = wrecks.frame(at)
            place = {
                "piece": names.get(thing["piece"], thing["piece"]),
                "at": [round(v * GROW, 3) for v in at[:3]] + at[3:],
            }
            place |= {key: thing[key] for key in ("ground", "set", "bald") if key in thing}
            if thing.get("set") and arena_places.in_shade(ground, x, y, z):
                place["shaded"] = True
            if "scale" in thing:
                wide, deep, high = thing["scale"]
                place["scale"] = [wide, high, deep]
            if thing["kind"] == "tree":
                place["tint"] = flora.grove(x, y) % len(flora.tints(LOOKS[name]["trees"])) + 1
            fixed.append(place)
            if thing["piece"] == name:
                own_models = {m["name"] for m in listed}
                fixed += [
                    {**place, "piece": place["piece"] + part}
                    for part in ("Shore", "Camp")
                    if place["piece"] + part in own_models
                ]
    known = (
        {m["name"] for m in listed}
        | set(names.values())
        | {name for name, _ in tracks.marks()}
        | {wrecks.lift_frame(kind).name for kind in (1, 2, 3)}
    )
    known |= {rock.name for rock in wrecks.boulders() + wrecks.cliff_blocks() + wrecks.scatter()} | set(wrecks.ROCKS)
    lost = {place["piece"] for place in fixed} - known
    assert not lost, f"nobody makes {lost}"
    fixed += stadium.places()
    here = next(place["at"] for place in fixed if place["piece"] == names[name])
    settled(next(item["small"] for item in listed if item["name"] == names[name]), here, ground)
    always, high = [solid, *arena_places.standing(ground, fixed)], arena_places.ground_of(ground)
    blocks, stuck = [], 0
    for boxes in always:
        mine = low_gaps.fillers(boxes, high)
        stuck += low_gaps.left(boxes + mine, high)
        blocks += mine
    if stuck:
        raise ValueError(f"a small mech gets stuck under something on {name}")
    with open(run + "looks.json") as file:
        kinds = ["#" + "".join(f"{v:02x}" for v in color) for _, color in json.load(file)["kinds"]]
    with open(run + "pieces.json", "w") as file:
        json.dump(
            {
                "colors": {
                    # The layers and ledges of a rock have the colors of those in the cliffs of the ground.
                    "rock": hexed(look["loose"], "Rock") if "loose" in GROUND[name] else kinds[arena_export.ROCK],
                    "low": kinds[5],
                    "band": kinds[10],
                    "top": kinds[6],
                    "dust": hexed(look["dust"], "Sand"),
                    "stone": hexed(look["stone"], "Limestone"),
                    "ground": hexed(look["ground"], "Sand"),
                    # Glacier Steps: the floors of the places and what was pressed into them are packed snow, not earth.
                    **({"packed": "#8694ac"} if name == "glacier" else {}),
                },
                "models": listed,
                "fixed": fixed,
                "fillers": [wrecks.filler(block) for block in blocks],
            },
            file,
            separators=(",", ":"),
        )
    # The ground comes last: in the shade at the foot of all of this, it's darker.
    # No footprints of mechs: in every round the critics of three maps took their rows of dark spots for oil (2026-12-27). The ways
    # with their ruts (ways.py) show where everybody walks.

    def box_of(box):
        x, y, z, *turn = wrecks.frame(box["frame"])
        grown = box["frame"].to_scale()[0] * GROW
        return {"size": [box["size"][i] * grown for i in (0, 2, 1)], "at": [x * GROW, y * GROW, z * GROW, *turn]}

    stand = [{"name": str(i), "group": "fixed", "solid": [*map(box_of, boxes)]} for i, boxes in enumerate(always)]
    still = [{"piece": thing["name"], "at": [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1]} for thing in stand]
    stand += [{"name": rock.name, "group": "rock", "solid": []} for rock in wrecks.boulders()]
    still += [place for place in fixed if place["piece"].startswith("Boulder")]
    with open(run + "stand.json", "w") as file:
        json.dump({"models": stand, "fixed": still}, file)
    arena_export.main(run + "land.npz", run + "studio", run + "looks.json", run + "stand.json")
    giants.add(name)
    dry_dock_own.add(name)
    ways.add(name)
    rills.add(name)
    edges.add(name)
    lift_rocks.add(name)
    dry_wrecks.add(name)
    told = ", ".join(f"{k}: {a} meshes, {b} triangles" for k, (a, b) in count.items())
    print(name, len(fixed), "things,", len(blocks), "blocks in low gaps,", told)


if __name__ == "__main__":
    main(sys.argv[1])
