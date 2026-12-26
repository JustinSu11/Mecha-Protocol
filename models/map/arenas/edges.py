"""What maps 2 to 8 have at their edges on top of the first arena's pieces: buttresses, pipes, lamps and damage on the wall under
the stands, and a bank of earth around each lift.

Six of seven critics on 2026-12-26 called that wall flat orange panels and the lifts loose tiles on the ground. The Mechyard is
approved and uploaded, so its wall and frames stay as they are, and these are pieces of their own that stand in front of them. All
seven maps share their shapes.

    python3 edges.py <map>

puts them into the map's pieces.json, meshes.npz and glb/. pieces.py does it at its end, and doing it twice changes nothing.

References, for the ideas only:
  arena walls that keep their detail along the edges and light a wall at even steps
  https://80.lv/articles/key-factors-in-environment-design-of-lawbreakers/
  tall concrete walls that live from light and shade between their slabs
  https://www.dezeen.com/2018/10/04/raaaf-atelier-de-lyon-deltawerk-monument-dutch-delta-works/
"""

import base64
import itertools
import json
import math
import random
import sys
from pathlib import Path

import folders
import bpy  # noqa: F401  mathutils comes with it
import numpy as np
import zstandard
from mathutils import Matrix, Vector

import arena_export
import arena_far
import stadium
import wrecks
from looks import shown_as
from wrecks import GROW, Wreck, frame, move, turn

# The wall's front, in the frame of a segment: how deep it is at a height (lower_wall in stadium.py).
TOP = 106.0
LEAN = lambda z: 0.0 if z <= 16 else (z - 16) / 90 * 6
# Where the gates end. What hangs lower than their yellow edge stays outside of it.
GATES = 106.0
DRESSES = 3


def fin(w, x, wide, deep, high, lamp=True):
    """A buttress of steel plates: two thick cheeks with a sunken middle, a foot with hazard stripes and a hood with a lamp."""
    slope = [(0.0, 1.0), (0.16, 0.96), (0.62, 0.62), (0.9, 0.42), (1.0, 0.36)]
    out = lambda z: LEAN(z) - deep * np.interp(z / high, *zip(*slope))
    for s in (-1, 1):
        for (a, _), (b, _) in itertools.pairwise(slope):
            z0, z1 = a * high, b * high
            y0, y1, back = out(z0), out(z1), 4.0
            x0, x1 = sorted((x + s * wide * 0.26, x + s * wide * 0.5))
            front = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]
            w.face("slate", "armor", front, 0.0)
            for side, flip in ((x1, False), (x0, True)):
                points = [(side, y0, z0), (side, back + LEAN(z0), z0), (side, back + LEAN(z1), z1), (side, y1, z1)]
                w.face("slate", "steel", points[::-1] if flip else points, 0.0)
    # The middle lies back in the shade, with rungs up to the lamp.
    for (a, _), (b, _) in itertools.pairwise(slope):
        z0, z1 = a * high, b * high
        y0, y1 = (LEAN(z) + (out(z) - LEAN(z)) * 0.55 for z in (z0, z1))
        half = wide * 0.27
        w.face("dark", "steel", [(x - half, y0, z0), (x + half, y0, z0), (x + half, y1, z1), (x - half, y1, z1)], 0.0)
    for k in range(int(high // 7)):
        z = 14 + k * 7
        if z < high * 0.86:
            y = LEAN(z) + (out(z) - LEAN(z)) * 0.72
            w.bar("ochre", "calm", (x - wide * 0.26, y, z), (x + wide * 0.26, y, z), 1.3)
    # The foot is wider than the rest, and mechs scratch it.
    w.box("curb", "steel", (wide * 1.22, deep * 1.16, 9), move(x, -deep * 0.44, 4.5), (0.93, 0.93), cut=0.6, bare="b")
    w.box("ochre", "hazard", (wide * 1.12, 1.0, 5), move(x, out(12) - 0.4, 13), cut=0.2)
    # The hood: a slanted cap, and under it a lamp that shines down the front.
    y = out(high)
    w.box("ochre", "calm", (wide * 1.18, 11, 5), move(x, y + 2.0, high + 1.5) @ turn(-9, "X"), (0.94, 0.8), cut=0.7)
    w.box("slate", "steel", (wide * 0.8, 7, 4.5), move(x, y - 2.0, high - 3.0), (1.1, 1.1), cut=0.4)
    if lamp:
        w.box("light", "calm", (wide * 0.62, 4.6, 0.8), move(x, y - 2.6, high - 5.6), cut=0.0)


def pipes(w, x0, x1, heights, down=None):
    """Pipes along the wall from x0 to x1, held by clamps. With `down` they bend there and run into the ground."""
    for k, (z, thick) in enumerate(heights):
        y = LEAN(z) - 2.2 - thick
        end = x1 if down is None else down + (k - 1) * 5.4 * (1 if x0 < down else -1)
        along_x = move((x0 + end) / 2, y, z) @ turn(90, "Y")
        half = abs(end - x0) / 2
        w.tube("rusted" if k == 1 else "sage", "calm", [(thick, -half), (thick, half)], along_x, panels=2, faces=4)
        for n in range(1, max(2, int(half * 2 // 26))):  # flanges
            at = min(x0, end) + n * 26
            if at < max(x0, end) - 4:
                w.tube(
                    "curb",
                    "steel",
                    [(thick * 1.35, -1), (thick * 1.35, 1)],
                    move(at, y, z) @ turn(90, "Y"),
                    panels=2,
                    faces=4,
                    caps="steel",
                )
        if down is not None:
            w.tube("rusted" if k == 1 else "sage", "calm", [(thick, 0), (thick, z)], move(end, y, 0), panels=2, faces=4)
            w.box("curb", "steel", (thick * 3.2,) * 3, move(end, y, z), cut=0.8)
            for at in (z * 0.35, z * 0.72):
                w.tube(
                    "curb",
                    "steel",
                    [(thick * 1.35, at - 1), (thick * 1.35, at + 1)],
                    move(end, y, 0),
                    panels=2,
                    faces=4,
                    caps="steel",
                )
    low, high = min(z for z, _ in heights), max(z for z, _ in heights)
    for n in range(int(abs((down or x1) - x0) // 38) + 1):  # what holds them
        at = min(x0, down or x1) + 8 + n * 38
        w.bar("slate", "steel", (at, LEAN(low) - 0.8, low - 5), (at, LEAN(high) - 0.8, high + 4), 3.4, 2.0)


def ledge(w, a, b):
    """A walk along the top of the wall. Its shadow lies on the plates, and the lamps under it make a row across the arena."""
    y, z = LEAN(TOP), TOP - 2.5
    w.box("slate", "steel", (b - a, 11, 2.2), move((a + b) / 2, y - 5.5, z), cut=0.4)
    w.box("ochre", "calm", (b - a, 1.0, 3.4), move((a + b) / 2, y - 11.2, z + 0.2), cut=0.2)
    count = max(2, round((b - a) / 30))
    for k in range(count):
        x = a + (k + 0.5) * (b - a) / count
        w.bar("slate", "steel", (x, y - 9.6, z - 1), (x, y - 0.6, z - 10), 1.6)
        if k % 2 == 0:
            w.box("curb", "steel", (9, 4, 1.8), move(x + 6, y - 7.5, z - 2.0), cut=0.3)
            w.box("light", "calm", (7, 2.6, 0.6), move(x + 6, y - 7.5, z - 3.2), cut=0.0)
    for up in (3.2, 6.0):
        w.rod("bone", (a, y - 11, z + up), (b, y - 11, z + up), 0.6)
    for k in range(count + 1):
        x = a + k * (b - a) / count
        w.rod("bone", (x, y - 11, z), (x, y - 11, z + 6.2), 0.6)


def torn(w, x, z, wide, tall):
    """A hole that a shot tore into the wall: the dark behind it with bent beams in it, and short leaves of the plate around its
    ragged rim, rusty on their torn side."""
    dice, count = w.random, 11
    y = lambda q: LEAN(q) - 1.35
    rim = []
    for k in range(count):
        a = 2 * math.pi * k / count + dice.uniform(-0.16, 0.16)
        r = dice.uniform(0.86, 1.06) if k % 2 else dice.uniform(0.66, 0.84)
        rim.append((x + math.cos(a) * wide / 2 * r, z + math.sin(a) * tall / 2 * r))
    n = len(rim)
    # The rim, then the hole a little smaller, so the plate shows its thickness.
    w.flat("hole", [(px, y(pz) - 0.1, pz) for px, pz in rim], [tuple(range(n - 1, -1, -1))])
    for at, lean in ((-0.24, 6), (0.2, -9)):
        px = x + at * wide
        w.bar(
            "old_slate", "steel", (px, y(z) - 0.5, z - tall * 0.3), (px + lean * 0.4, y(z) - 0.9, z + tall * 0.3), 2.0
        )
    for k, ((xa, za), (xb, zb)) in enumerate(itertools.pairwise([*rim, rim[0]])):
        if k % 4 == 3:
            continue
        long, bent = dice.uniform(0.1, 0.24), dice.uniform(1.5, 4.0)
        tip = [(px + (px - x) * long, y(pz) - bent, pz + (pz - z) * long) for px, pz in ((xa, za), (xb, zb))]
        toward = lambda p, q, t: tuple(u + (v - u) * t for u, v in zip(p, q))
        ends = toward(tip[0], tip[1], dice.uniform(0.15, 0.45)), toward(tip[1], tip[0], dice.uniform(0.15, 0.4))
        leaf = [(xa, y(za), za), (xb, y(zb), zb), ends[1], ends[0]]
        w.face("rusted", "rust", leaf, 0.0)
        w.face("red", "calm", leaf[::-1], 0.0)


def patch(w, x, z, wide, tall, tilt):
    """A plate that was welded over a hole, with bolts along its edges."""
    here = move(x, LEAN(z) - 2.0, z) @ turn(-3.8, "X") @ turn(tilt, "Y")
    w.box(w.random.choice(("old_slate", "sage", "rusted")), "patched", (wide, 1.8, tall), here, cut=0.5)
    for s in (-1, 1):
        w.box("curb", "steel", (2.2, 1.0, tall * 0.94), here @ move(s * (wide / 2 - 2.4), -1.2, 0), cut=0.2)
        w.box("curb", "steel", (wide * 0.9, 1.0, 2.2), here @ move(0, -1.3, s * (tall / 2 - 2.4)), cut=0.2)


def gouge(w, x, z, long, tilt):
    """What claws or a falling mech scratched into the plates: three marks beside each other, down to the bare steel."""
    for k in range(3):
        a = math.radians(tilt + w.random.uniform(-4, 4))
        cx, cz, half = x + (k - 1) * 7, z + w.random.uniform(-5, 5), long / 2 * w.random.uniform(0.7, 1)
        p, q = ((cx + s * half * math.cos(a), cz + s * half * math.sin(a)) for s in (-1, 1))
        n = (-math.sin(a) * 1.3, math.cos(a) * 1.3)
        y = lambda v: LEAN(v) - 1.5
        corners = [p, (cx + n[0], cz + n[1]), q, (cx - n[0], cz - n[1])]
        w.face("curb", "steel", [(u, y(v), v) for u, v in corners][::-1], 0.0)


def wall_dress(kind):
    """What stands in front of one segment of the wall. There are three, so that no two beside each other are the same."""
    w = Wreck(f"StadiumFins{kind}", 60 + kind, Matrix(), 16)
    joint = -stadium.hw(0)
    fin(w, joint, 26, 17, 100)
    w.block((17, 17, 104), move(joint, 0, 50) @ turn(45))
    side = -1 if kind == 2 else 1
    if kind != 3:
        fin(w, side * 156, 17, 11, 92)
        w.block((11, 11, 96), move(side * 156, 0, 46) @ turn(45))
    ledge(w, joint + 15, -58)
    ledge(w, 58, -joint - 15)
    if kind == 1:
        pipes(w, joint + 13, None, ((88, 2.6), (80, 1.9), (73, 1.5)), down=-118)
        patch(w, -160, 40, 34, 26, 3)
        gouge(w, 128, 52, 34, 62)
    elif kind == 2:
        pipes(w, 114, -joint - 13, ((86, 1.7), (79, 2.5)))
        torn(w, 176, 48, 30, 25)
        patch(w, -124, 62, 22, 30, -4)
    else:
        pipes(w, -joint - 13, None, ((90, 2.2), (82, 2.2), (75, 1.4)), down=122)
        torn(w, -142, 56, 36, 28)
        gouge(w, 176, 38, 40, 118)
        for x in (-178, -166):  # a box for the wires, and its cable down to the ground
            w.box("teal", "machine", (9, 5, 15), move(x, LEAN(30) - 3, 30), cut=0.6)
        w.bar("curb", "steel", (-172, -1.6, 0), (-172, LEAN(24) - 1.6, 24), 2.4)
    return w


BANKS = 2
# The outer edge of the lift's frame in studs of the game (lift_frame in wrecks.py), and how far a bank reaches from there.
CURB, REACH = 200.0, 58.0


def bank(kind):
    """Earth that the wind and the feet of the mechs piled up against a lift. It leans on the curb all around, hides most of the broken
    slabs there and runs out into the ground in tongues, so the frame sits in the arena. Drawn in studs of the game, as the frame."""
    w = Wreck(f"LiftBank{kind}", 80 + kind, Matrix.Scale(1 / GROW, 4), 12)
    dice = random.Random(500 + kind)
    # Around the frame: along each side, and in a quarter of a circle around each corner.
    around = []
    for side in range(4):
        here = turn(side * 90)
        for x in np.linspace(-CURB, CURB, 34)[:-1]:
            around.append((here @ Vector((x, -CURB, 0)), here.to_3x3() @ Vector((0, -1, 0))))
        for a in np.linspace(0, 90, 7)[:-1]:
            way = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
            around.append((here @ Vector((CURB, -CURB, 0)), here.to_3x3() @ way))
    n = len(around)
    turned = np.arange(n) / n * 2 * math.pi
    wave = lambda counts: sum(np.sin(turned * c + dice.uniform(0, 6.28)) / (1 + i * 0.5) for i, c in enumerate(counts))
    wide = np.clip(0.62 + 0.2 * wave((3, 7, 13, 22)), 0.16, 1) * REACH
    high = np.clip(3.3 + 0.7 * wave((2, 5, 11)), 1.6, 4.6)
    steps = np.array([-3.5, 0, 4, 9, 15, 22, 30, 39, 49, REACH + 4])
    points = []
    for (at, way), reach, top in zip(around, wide, high):
        for far in steps:
            t = far / reach
            up = top * (1 - t * t) if t >= 0 else top - 0.6
            up += 0.35 * math.sin(at.x * 0.11 + far * 0.3 + kind) * math.sin(at.y * 0.09 - far * 0.21)
            p = at + way * far
            points.append((p.x, p.y, max(up, -3.5)))
    m, faces = len(steps), []
    for i in range(n):
        for j in range(m - 1):
            four = (i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j)
            if max(points[v][2] for v in four) > -0.8:
                faces.append(four)
    w.flat("earth", points, faces, True)
    return w


def walls():
    """Where the wall's dress stands, for `fixed` in pieces.json: one in front of each segment, turned with it."""
    order = (1, 2, 3, 1, 3, 2)
    for i, (_, matrix) in enumerate(stadium.ring()):
        x, y, z, *turned = frame(matrix)
        yield {"piece": f"StadiumFins{order[i % 6]}", "at": [round(v * GROW, 3) for v in (x, y, z)] + turned}


# The kinds that aren't loose ground: rock and its layers, shadows and footprints.
NOT_EARTH = (
    *(arena_export.ROCK, arena_export.DARK, 6, 10),
    *(arena_export.SHADE, arena_export.DARKEST, arena_export.PRINT, arena_export.CALM, arena_export.CALM_TOP),
)
# The same for a second ground: the floor under acid or lava, and frozen lakes.
NOT_BANKS = ("Pavement", "Ice", "Glacier")


def ground_at(run, kinds):
    """Which kind of ground lies around a place of the map, as arena_export.py wrote it for Roblox: the most common one between 215
    and 290 studs away."""
    parts = sorted(Path(run, "studio").glob("Data*.luau"), key=lambda path: int(path.stem[4:]))
    text = "".join(path.read_text().split('"')[1] for path in parts)
    raw = np.frombuffer(zstandard.ZstdDecompressor().decompress(base64.b64decode(text)), np.uint8)
    side = math.isqrt(len(raw) // 3)
    kind = raw[-side * side :].reshape(side, side)
    never = [*NOT_EARTH, *(code for code, (material, _) in enumerate(kinds) if material in NOT_BANKS)]
    axis = ((np.arange(side) + 0.5) * arena_export.CELL - arena_export.RADIUS) * GROW

    def most(x, z):
        far = np.hypot(axis[None, :] - x, axis[:, None] + z)
        around = kind[(far > 215) & (far < 290)]
        around = around[~np.isin(around, never)]
        return int(np.bincount(around).argmax()) if len(around) else arena_export.DUST

    return most


def add(name):
    run = folders.run(name)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    with open(run + "looks.json") as file:
        kinds = json.load(file)["kinds"]
    with np.load(run + "meshes.npz") as file:
        kept = {key: file[key] for key in file.files}
    mine = lambda title: title.startswith(("StadiumFins", "LiftBank"))
    pieces["models"] = [model for model in pieces["models"] if not mine(model["name"])]
    pieces["fixed"] = [place for place in pieces["fixed"] if not mine(place["piece"])]

    # Each lift's bank has the color of the ground that lies around that lift.
    most, colors, banks = ground_at(run, kinds), [], []
    for index, place in enumerate(p for p in pieces["fixed"] if p["piece"].startswith("LiftFrame")):
        material, color = kinds[most(place["at"][0], place["at"][2])]
        # A part shows a little paler than the ground in the same color (measured in Roblox on 2026-12-26, lift_frame in wrecks.py).
        code = "#" + "".join(f"{round(v * 0.88):02x}" for v in shown_as(material, "Sand", color))
        if code not in colors:
            colors.append(code)
        banks.append({"piece": f"LiftBank{index % BANKS + 1}", "at": place["at"], "tint": colors.index(code) + 1})
    pieces["fixed"] += [*walls(), *banks]

    own = {
        "earth": {"material": "Sand", "colors": colors},
        "hole": {"material": "SmoothPlastic", "color": "#1b1613"},
        # The lamps are a little weaker than those of the lifts, or a row of white dots runs around the arena.
        "light": {"paint": "light", "material": "Neon", "color": "#d8cba8"},
    }
    for thing in [wall_dress(kind) for kind in range(1, DRESSES + 1)] + [bank(kind) for kind in range(1, BANKS + 1)]:
        meshes = list(wrecks.pieces(thing, GROW, join=True))
        assert len(meshes) <= 12, thing.name
        # What is too low to be seen from afar comes and goes with the player, as the lifts' frames do.
        group = "mark" if thing.name.startswith("LiftBank") else "fixed"
        about = {"group": group, **wrecks.describe(thing, GROW)}
        about["meshes"] = [
            {"name": m[0], "middle": wrecks.middle(m[2]), **own.get(m[1], {"paint": m[1]})} for m in meshes
        ]
        pieces["models"].append(about)
        wrecks.save(run + f"glb/map/large/{thing.name}.glb", meshes)
        for mesh, _, *shape in meshes:
            kept.update({f"{mesh}.{key}": np.array(values) for key, values in zip(arena_far.SHAPE, shape)})
        print(thing.name, len(meshes), "meshes,", sum(len(m[5]) for m in meshes), "triangles")
    np.savez_compressed(run + "meshes.npz", **kept)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    print(name, "banks in", colors)


if __name__ == "__main__":
    add(sys.argv[1])
