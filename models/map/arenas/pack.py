"""Hands a map's ground to arena_export.py: python3 pack.py <map>

Reads what land.py and dress.py wrote. Fills the open ground (open_ground.py), and writes <map>/land.npz and <map>/looks.json, then
the modules for Studio into <map>/studio/.
"""

import json
import sys

import folders
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import arena_export
import lava
import open_ground
from looks import (
    CRATER,
    CRUST,
    LEDGES,
    LEVEL,
    LOOKS,
    MEADOW,
    MEASURED,
    mixed,
    own_kinds,
    rgb,
    seen,
    shaded,
    shown_as,
    usual,
)

# What the ground of each map is made of in Roblox: its main ground, and its second one.
MAIN = {"glacier": "Snow", "fairground": "LeafyGrass", "watch_hill": "LeafyGrass"}
# Under a pool lies only its floor. Salt lies on slopes, too, where Roblox draws Pavement as hard cubes.
SECOND = {"salt": "Snow", "ice": "Ice"} | dict.fromkeys(("water", "lava", "acid"), "Pavement")


def cracked(ice):
    """The ice without its cracks and snowdrifts, where the snow of the ground shows. Plain ice looks like plastic from far away."""
    axis = np.linspace(-3200, 3200, len(ice))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(ice.shape, size, seed)
    spots = np.c_[(x + noise(90, 31) * 22).ravel(), (y + noise(90, 32) * 22).ravel()]
    lines = np.zeros(ice.shape, bool)
    # Between the plates of ice: long cracks that are wide, and short ones that come and go.
    for plate, wide, some in ((270, 5, -9), (110, 4.2, 0.75)):
        steps = np.arange(-3300, 3300, plate)
        middles = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2)
        middles = middles + np.random.default_rng(plate).uniform(-0.45, 0.45, middles.shape) * plate
        near = cKDTree(middles).query(spots, k=2, workers=-1)[0].reshape(*ice.shape, 2)
        lines |= (near[..., 1] - near[..., 0] < wide) & (noise(240, plate) > some)
    # The snow lies ragged over the shore, and the wind drew it out across the lake in long streaks. A sheet of one color with a
    # smooth edge looks like a swimming pool.
    inside = ndimage.distance_transform_edt(ice) * (axis[1] - axis[0])
    ragged = inside > 8 + noise(130, 37) * 30 + noise(40, 38) * 16
    across = x * 0.42 + y * 0.91 + noise(460, 39) * 100 + noise(120, 40) * 26
    streaks = (np.sin(across / 31) + noise(70, 48) * 0.45 > 0.7) & (noise(260, 49) + noise(90, 50) * 0.4 > 0.12)
    drifts = noise(330, 33) + noise(80, 34) * 0.4 > 0.62
    return ice & ragged & ~lines & ~streaks & ~drifts


def drifted(salt):
    """The salt as a crust of plates, as on a dried lake: whole in the middle with thin ridges of sand between them, and toward
    its rim the gaps open and more and more plates are missing, so it thins out into the sand. A white sheet with one edge looks
    like paint (https://en.wikipedia.org/wiki/Salt_pan_(geology))."""
    axis = np.linspace(-3200, 3200, len(salt))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(salt.shape, size, seed)
    inside = ndimage.distance_transform_edt(salt) * (axis[1] - axis[0])
    share = np.clip((inside + noise(150, 41) * 40 + noise(45, 42) * 12 - 12) / 150, 0, 1)
    spots = np.c_[(x + noise(70, 43) * 12).ravel(), (y + noise(70, 44) * 12).ravel()]
    steps = np.arange(-3300, 3300, 58)
    middles = np.stack(np.meshgrid(steps, steps), -1).reshape(-1, 2)
    middles = middles + np.random.default_rng(45).uniform(-24, 24, middles.shape)
    near, which = cKDTree(middles).query(spots, k=2, workers=-1)
    near = near.reshape(*salt.shape, 2)
    there = np.random.default_rng(46).random(len(middles))[which[:, 0]].reshape(salt.shape) < share**0.8
    gap = near[..., 1] - near[..., 0]
    ridges = (gap < 3 + 15 * (1 - share)) & ((noise(240, 47) > -0.4) | (share < 0.8))
    return salt & there & ~ridges


def lying(name, look, height, slope):
    """Where the second ground of a map lies: only as high as it reaches, so no hill is made of water."""
    kind = (LOOKS[name]["second"] or [None])[0]
    if not kind:
        return look
    if kind in ("water", "acid"):
        return ndimage.binary_dilation(look, iterations=8) & (height < LEVEL[name] + 1)
    if kind == "lava":
        axis = np.linspace(-3200, 3200, len(height))
        crater = np.hypot(axis[None, :], axis[:, None]) < CRATER
        return look & crater & (height < LEVEL[name] + 4)
    return look & (height < LEVEL[name] + 3) & (slope < 28)


def brimming(height, pool):
    """Acid either fills its bed or isn't there. A hollow that the surface hardly covers lay like a lime sticker on the ground,
    with a pale rim around it, so it is filled in. The others are dug out to one depth, or the glass over them has many colors."""
    level = LEVEL["slag_works"]
    wet = height < level - 0.3
    spots, count = ndimage.label(wet)
    shallow = np.zeros(count + 1, bool)
    shallow[1:] = ndimage.minimum(height, spots, range(1, count + 1)) > level - 2
    filled = ndimage.binary_dilation(shallow[spots], iterations=6) & (height < level + 1.2)
    height = np.where(filled, level + 1.2, height)
    wet = pool & (height < level - 0.3)
    return np.where(wet, np.minimum(height, level - 3), height), wet


def meadows(land):
    """Where the grass of the chalk hills grows darker: in the hollows and in a few broad sweeps with ragged rims, never on a
    road, a lift, a wreck's place or the trodden ground of a stop. Grass of one color all over looks like a golf course."""
    height = land["h"]
    axis = np.linspace(-3200, 3200, len(height))
    x, y = np.meshgrid(axis, axis)
    noise = lambda size, seed: arena_export.noise(height.shape, size, seed)
    hollow = np.clip((ndimage.gaussian_filter(height, 40) - height) / 12, -1, 1)
    dark = noise(330, 81) + noise(100, 82) * 0.45 + noise(30, 83) * 0.2 + hollow * 0.9 > 0.55
    points = np.c_[x.ravel(), y.ravel()]
    off = cKDTree(land["roads"][:, :2]).query(points, workers=-1)[0].reshape(height.shape)
    dark &= off > 125 + noise(60, 84) * 25 + noise(20, 85) * 10
    for places, far in ((land["pads"], 190), (land["sites"][:, :2], 310), (land["yards"][:, :2], 120)):
        if len(places):
            near = cKDTree(places).query(points, workers=-1)[0].reshape(height.shape)
            dark &= near > far + noise(50, 86) * 25
    return dark


def in_shade(out):
    """Adds the shade at the foot of large things to the kinds of ground: the open ground, two small steps darker, and the road,
    one step darker. And how much darker than the open ground each kind is, for paint() in arena_export.py. Larger steps showed the
    cells of the ground as stairs in Roblox. The shade needs a material that no other kind here has and that Roblox draws smooth.
    There are only two, so a map that has one of them already gets one step."""
    ground, road, used = out["kinds"][0], out["kinds"][arena_export.ROAD], {material for material, _ in out["kinds"]}
    free = [material for material in ("Snow", "LeafyGrass") if material not in used]
    steps = [(free[0], 0.92), (free[1], 0.84)] if len(free) == 2 else [(free[0], 0.89)] * 2
    for (material, color), (dark, much) in zip((ground, ground, road), (*steps, ("Asphalt", 0.86))):
        # The first arena's pictures lie on it.
        out["kinds"].append((dark, [round(v * much) for v in shown_as(material, "Sand", color)]))
    bright = [sum(np.multiply(seen(material, color), (0.3, 0.59, 0.11))) for material, color in out["kinds"][:11]]
    out["darkness"] = [round(1 - float(v / bright[0]), 3) for v in bright]
    out["darkness"] += [round(1 - much, 3) for _, much in steps] + [round(1 - 0.86 * float(bright[2] / bright[0]), 3)]


def looks(name):
    look, found = LOOKS[name], usual(name)
    ground, road, rock = found["ground"], found["road"], found["rock"]
    main = MAIN.get(name, "Sand"), ground
    # From loose ground over trodden earth to the road in small, even steps, because Roblox draws a hard border between two kinds.
    # On the grass the earth begins at once.
    step = lambda share: mixed(ground, road, share)
    # In the order of arena_ground.luau.
    kinds = [
        main,
        ("Ground", step(0.6 if name in MEADOW else 0.35)),
        ("Mud", road),
        # What many mechs drove on is paler.
        ("Salt", step(0.8 if name in MEADOW else 0.7)),
        ("Rock", rock),
        ("Slate", shaded(rock, 0.86)),
        # What the wind leaves on a ledge makes it a little paler. It lies in layers in the wall, too, where a pale one looks like paint.
        ("Basalt", mixed(rock, LEDGES[name], 0.55) if name in LEDGES else mixed(shaded(rock, 1.22), ground, 0.15)),
        main,
        ("Grass" if name in MEADOW else "Sandstone", mixed(shaded(ground, 1.06), *CRUST[name])),
        ("Cobblestone", mixed(ground, rock, 0.55)),
    ]
    kinds.append(("Limestone", found["band"]))
    # The id in src/shared/Maps.luau, such as DryDock.
    out = {"id": name.title().replace("_", "")}
    if look["second"]:
        kind, color, _, glow = look["second"]
        kinds[arena_export.SECOND] = SECOND[kind], color
        if kind in ("water", "acid"):
            # Glass is clear up close and a mirror from far, with a dead straight border between the two. Acid glows.
            raw, material = (
                ([143, 212, 44], "Neon") if kind == "acid" else ([round(v) for v in rgb(color)], "SmoothPlastic")
            )
            out["pool"] = {"height": LEVEL[name], "color": raw, "material": material}
        if kind == "lava":  # its tiles are known when the ponds are dug
            out["pool"] = {"height": LEVEL[name], "color": lava.COLOR, "hot": lava.HOT, "material": "Neon"}
    for index, kind in own_kinds(name).items():
        kinds[index] = kind
    # Salt is Snow with a picture of the first arena on it.
    drawn = lambda material: "Sand" if (name, material) == ("dry_dock", "Snow") else material
    right = MEASURED.get(name, {})
    out["kinds"] = [
        (material, right.get(material) or [round(v) for v in rgb(code, drawn(material))]) for material, code in kinds
    ]
    in_shade(out)
    return out


def blunt(height, slope):
    """The land without rock that is thinner than 40 studs of the game, and how steep it is. Such rock stands up like a blade, as
    arena_land.py knows."""
    disc = np.hypot(*np.mgrid[-2:3, -2:3]) < 2.3
    lower = np.minimum(height, ndimage.grey_opening(height, footprint=disc) + 1.5)
    return lower, np.where(
        lower < height, np.degrees(np.arctan(np.hypot(*np.gradient(lower, open_ground.CELL)))), slope
    )


def main(name):
    run = folders.run(name)
    ground = np.load(run + "ground.npz")
    height, second = ground["h"].astype(float), ground["look"] > 0
    second = lying(name, second, height, ground["slope"])
    if name == "slag_works":
        height, second = brimming(height, second)
    if name == "caldera":
        height, melt = lava.lake(height, second)
    if name == "glacier":
        second = cracked(second)
    if name == "dry_dock":
        second = drifted(second)
    height, slope = blunt(height, ground["slope"])
    pads = np.load(run + "pads.npy")
    from land import SIDE
    from importlib import import_module

    roads = []
    lines = np.load(run + "lines.npy", allow_pickle=True)
    for number, ((half, _), line) in enumerate(zip(import_module(f"specs.{name}").ROADS, lines)):
        roads.append(np.c_[line[:, :2], np.full(len(line), number), np.full(len(line), half <= SIDE)])
    look = looks(name)
    with open(run + "looks.json", "w") as file:
        json.dump(look, file, indent=1)
    land = dict(
        h=height,
        slope=slope,
        road=ground["road"],
        roads=np.concatenate(roads).astype(float),
        pads=pads,
        sites=ground["sites"],
        # What the wind left against the lifts has the color of the drifts there (usual() in looks.py).
        # On the chalk hills the grass grows up to the lifts: with a ring of bare track around each, every start was a brown yard.
        blown=arena_export.ROAD
        if usual(name)["dust"] == usual(name)["road"] and name != "watch_hill"
        else arena_export.DUST,
        # Old Fairground's meadow is lavender in rows (lavender.py).
        **({"meadow": True} if name == "fairground" else {}),
        **({"second": second} if second.any() else {}),
        **(
            {"shore": open_ground.bank(second)}
            if (LOOKS[name]["second"] or [None])[0] in ("water", "acid", "lava")
            else {}
        ),
    )
    if name == "caldera":
        land["melt"], land["pools"] = melt, np.array(lava.pools_of_the_lake(second), float)
    land = open_ground.fill(name, land, look["kinds"])
    if name == "caldera":
        look["pool"]["tiles"] = lava.tiles(land)
        with open(run + "looks.json", "w") as file:
            json.dump(look, file, indent=1)
    if name == "watch_hill":  # after what lies and grows there, which would keep off a second ground
        land["second"] = meadows(land)
        np.savez(run + "land.npz", **land)


if __name__ == "__main__":
    main(sys.argv[1])
