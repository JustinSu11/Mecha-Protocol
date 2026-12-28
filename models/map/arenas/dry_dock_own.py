"""What only Dry Dock has in place of shapes that other maps use: its tank cars and engines, its stacks of cars, and the foot of
talus under the mesas around its stadium (dry_dock_horizon.luau stands it there). pieces.py runs `add` after giants.py.

The tank cars follow a real one: a frame, two bogies, a tank with domed ends and bands on two saddles, a dome with a hatch and
a walkway around it (https://en.wikipedia.org/wiki/Tank_car). Far off, a stack of crushed cars in a breaker's yard is flat
blocks of one color with black gaps between the layers (https://en.wikipedia.org/wiki/Wrecking_yard)."""

import json
import math
import random
import sys

import bpy  # noqa: F401  before bmesh, which comes with it
import bmesh
import folders
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

import arena_far
import giants
import wrecks
from looks import hexed
from props import FLAT, made
from small import move, own, turn

GROW = wrecks.GROW
# The paints of the tank cars, weathered. A car keeps one of them.
COATS = ("rusted", "old_teal", "bone", "ochre", "old_slate", "red", "old_sage")


def along(x=0.0, z=0.0):
    """A frame whose +Z runs along the car, for a tube."""
    return move(x, 0, z) @ turn(90, "Y")


def bogie(w, x):
    """Two axles with four wheels between two side frames."""
    for side in (-1, 1):
        w.box("joint", "machine", (3.3, 0.22, 0.46), move(x, side * 1.3, 0.72), (0.82, 1), cut=0.06)
        for dx in (-0.95, 0.95):
            wheel = move(x + dx, side * 1.05, 0.62) @ turn(-90, "X")
            w.tube("joint", "steel", [(0.62, -0.13), (0.62, 0.13)], wheel, 10, 1, caps="steel")
            w.tube("rusted", "rust", [(0.24, -0.34), (0.24, 0.34)], wheel, 6, 1, caps="steel")
    w.box("joint", "machine", (1.1, 2.4, 0.34), move(x, 0, 0.92))


def frame_of_car(w, long):
    for side in (-1, 1):
        w.box("joint", "steel", (long, 0.3, 0.42), move(0, side * 1.12, 1.33), cut=0.05)
    for end in (-1, 1):
        w.box("joint", "steel", (0.34, 2.7, 0.5), move(end * long / 2, 0, 1.33), cut=0.06)
        w.box("joint", "machine", (0.7, 0.36, 0.3), move(end * (long / 2 + 0.42), 0, 1.25))  # the coupler
        for side in (-1, 1):
            w.tube("rusted", "rust", [(0.16, 0), (0.16, 0.3), (0.3, 0.32), (0.3, 0.45)], move(end * (long / 2 + 0.1), side * 0.9, 1.35) @ turn(end * 90, "Y"), 8, 1, caps="steel")
        bogie(w, end * (long / 2 - 2.5))


def dd_tankcar(w):
    long = 15.0
    frame_of_car(w, long)
    for x in (-4.2, 4.2):  # the saddles
        w.box("joint", "steel", (1.1, 2.3, 0.7), move(x, 0, 1.75), (0.8, 1.1), cut=0.1)
    shell = [(0.45, -7.4), (1.05, -7.17), (1.42, -6.7), (1.55, -6.25), (1.55, 6.25), (1.42, 6.7), (1.05, 7.17), (0.45, 7.4)]
    w.tube("any", "calm", shell, along(0, 3.25), 12, 2, caps="steel")
    for x in (-6.0, -2.8, 2.8, 6.0):
        w.tube("joint", "steel", [(1.56, -0.02), (1.63, 0.0), (1.63, 0.2), (1.56, 0.22)], along(x, 3.25), 12, 1)
    # Years of spills from the hatch, and rust where water stood at the ends.
    for side in (-1, 1):
        for x, wide, high, z in ((0.3, 1.3, 1.5, 3.55), (-0.6, 0.45, 1.0, 2.75), (6.0, 0.7, 0.8, 2.6), (-4.6, 0.9, 0.5, 2.5)):
            out = math.sqrt(max(1.55**2 - (z - 3.25) ** 2, 0.2)) + 0.03
            w.box("rusted", "rust", (wide, 0.06, high * 0.8), move(x * side, side * out, z), (0.55, 1))
    w.tube("any", "calm", [(0.78, 0), (0.78, 0.62), (0.62, 0.8)], move(0, 0, 4.7), 10, 1, caps="steel")
    w.tube("joint", "machine", [(0.5, 0), (0.5, 0.16), (0.3, 0.26)], move(0, 0, 5.5), 10, 1, caps="steel")
    w.box("ochre", "steel", (0.9, 0.12, 0.08), move(0, 0, 5.82))
    for side in (-1, 1):  # the walkway on both sides of the dome, with its rail
        w.box("joint", "steel", (5.4, 0.62, 0.12), move(0, side * 1.08, 4.66))
        for x in (-2.6, -0.9, 0.9, 2.6):
            w.rod("ochre", (x, side * 1.36, 4.7), (x, side * 1.36, 5.75), 0.14)
        w.rod("ochre", (-2.6, side * 1.36, 5.75), (2.6, side * 1.36, 5.75), 0.16)
    for x in (1.7, 2.3):  # a ladder
        w.rod("joint", (x, -1.9, 1.3), (x, -1.45, 4.66), 0.14)
    for k in range(5):
        z = 1.8 + k * 0.6
        y = -1.9 + 0.45 * (z - 1.3) / 3.36
        w.rod("joint", (1.7, y, z), (2.3, y, z), 0.1)


def dd_engine(w):
    long = 17.0
    frame_of_car(w, long)
    w.box("joint", "steel", (long, 2.9, 0.3), move(0, 0, 1.7))
    w.box("any", "calm", (10.6, 2.0, 2.4), move(-2.6, 0, 3.05), (0.95, 0.8), cut=0.25)  # the hood over the engine
    for x in (-6.4, -5.0, -3.6, -2.2):
        for side in (-1, 1):
            w.box("joint", "machine", (1.0, 0.1, 1.3), move(x, side * 1.0, 3.0))
    for x in (-5.6, -3.6):
        w.tube("joint", "machine", [(0.75, 0), (0.75, 0.25), (0.6, 0.34)], move(x, 0, 4.2), 10, 1, caps="steel")
    w.tube("rusted", "rust", [(0.34, 0), (0.34, 0.9), (0.42, 1.0)], move(-0.4, 0, 4.2), 8, 1, caps="steel")
    w.box("any", "calm", (3.6, 2.9, 3.4), move(4.7, 0, 3.55), (0.92, 0.9), cut=0.25)  # the cab
    for side in (-1, 1):
        w.box("joint", "calm", (2.4, 0.1, 1.0), move(4.7, side * 1.4, 4.4))
    w.box("joint", "calm", (0.1, 2.2, 1.0), move(6.45, 0, 4.4))
    w.box("bone", "steel", (4.0, 3.1, 0.22), move(4.7, 0, 5.35), (0.95, 0.9), cut=0.08)
    w.box("any", "calm", (1.6, 2.0, 1.7), move(7.4, 0, 2.7), (0.7, 0.85), cut=0.2)
    w.box("ochre", "hazard", (0.22, 2.7, 0.8), move(8.65, 0, 1.35))
    for side in (-1, 1):
        for x in (-8, -5.5, -3, -0.5, 2):
            w.rod("ochre", (x, side * 1.4, 1.85), (x, side * 1.4, 2.95), 0.14)
        w.rod("ochre", (-8, side * 1.4, 2.95), (2, side * 1.4, 2.95), 0.16)


own(dd_tankcar, dd_engine)
SWAP = {"tankcar": "dd_tankcar", "engine": "dd_engine"}


def strings(cars):
    """The cars that stand in one line, one after the other: each list is one train."""
    left, found = list(range(len(cars))), []
    while left:
        line = [left.pop(0)]
        for k in line:  # grows while it runs
            a, x = cars[k]
            for other in left[:]:
                b, y = cars[other]
                gap = b - a
                if gap.length < 22 and abs(x.dot(y)) > 0.97 and abs(gap.normalized().dot(x)) > 0.97:
                    line.append(other)
                    left.remove(other)
        found.append(sorted(line, key=lambda k: cars[k][0].dot(cars[line[0]][1])))
    return found


def derailed(wreck):
    """Gives a place its new cars. A train of four or more loses one car, so it has a gap, and two or three of it have jumped
    the track: each turned by 20 to 40 degrees, off to one side and leaning."""
    luck = random.Random(wreck.name)
    mine = [i for i, (name, _, _) in enumerate(wreck.props) if name.split("_")[0] in SWAP]
    if not mine:
        return False
    metre = wrecks.METER[0][0]
    cars = []
    for i in mine:
        at = wreck.props[i][1]
        heading = at.to_3x3().col[0].copy()
        heading.z = 0
        cars.append((Vector((at.translation.x, at.translation.y, 0)), heading.normalized()))
    gone = set()
    for line in strings(cars):
        if len(line) >= 4:
            count = len(line)
            gap = count // 2 if count < 7 else count * 2 // 3
            gone.add(mine[line[gap]])
            off = {1, count // 2 - 1} | ({count - 2} if count >= 8 else set())
            way = luck.choice((-1, 1))
            for n, k in enumerate(line):
                i = mine[k]
                name, at, paint = wreck.props[i]
                middle, heading = cars[k]
                if n in off and i not in gone:
                    way = -way
                    aside = Vector((-heading.y, heading.x, 0)) * way * luck.uniform(2.2, 4.5) * metre
                    spin = Matrix.Rotation(math.radians(way * luck.uniform(20, 40)), 4, "Z")
                    about = Matrix.Translation(middle + aside) @ spin @ Matrix.Translation(-middle)
                    wreck.props[i] = (name, about @ at @ Matrix.Rotation(math.radians(-way * luck.uniform(9, 20)), 4, "X"), paint)
    for number, i in enumerate(mine):
        name, at, paint = wreck.props[i]
        kind, *rest = name.split("_")
        coat = "old_ochre" if kind == "engine" else COATS[(number + len(wreck.name)) % len(COATS)]
        wreck.props[i] = (SWAP[kind], at @ FLAT if rest == ["flat"] else at, coat)
    for i in sorted(gone, reverse=True):
        del wreck.props[i]
    return True


# --- the stacks of cars ---------------------------------------------------------------------------------------------------------

# One body color for each car, and what is dark between them.
# Sun-bleached and dusty: in full colors a stack looked like a toy shop.
BODIES = dict(red="#a5473b", ochre="#c68d3a", teal="#3f7d84", bone="#cbbda0", blue="#4b6386", sage="#6d8c6e")
DARK = "#2e2832"
# A crushed car seen from its side: (along, up), both from -1 to 1 and 0 to 1.
BODY = ((-1.0, 0.04), (-1.0, 0.56), (-0.66, 0.64), (-0.46, 1.0), (0.26, 0.98), (0.52, 0.66), (0.97, 0.52), (1.0, 0.04))
GLASS = ((-0.52, 0.66), (-0.4, 0.9), (0.22, 0.89), (0.4, 0.66))
# The layers of a stack in studs of the game: how high a car is, and the dark gap over it.
TALL, GAP = 4.6, 1.8


class Heap:
    def __init__(self):
        self.faces = {color: [] for color in (*BODIES, "dark")}

    def solid(self, color, at, outline, half, narrow=1.0):
        """A closed shape: an outline in (x, z), from -half to half in y."""
        top = max(z for _, z in outline)
        front = [at @ Vector((x, -half * (1 - (1 - narrow) * z / top), z)) for x, z in outline]
        back = [at @ Vector((x, half * (1 - (1 - narrow) * z / top), z)) for x, z in outline]
        n = len(outline)
        faces = [front, back[::-1]] + [[front[(k + 1) % n], front[k], back[k], back[(k + 1) % n]] for k in range(n)]
        # The outline runs clockwise seen from -y, so the faces as listed look inward.
        self.faces[color] += [face[::-1] for face in faces]

    def car(self, at, long, high, wide, color, wheels=True, sides=(-1, 1)):
        half = long / 2
        self.solid(color, at, [(x * half, z * high) for x, z in BODY], wide / 2, 0.86)
        for side in sides:
            out = side * wide * 0.475
            window = [at @ Vector((x * half, out, z * high)) for x, z in GLASS]
            self.faces["dark"].append(window if side < 0 else window[::-1])
            if wheels:
                for axle in (-0.62, 0.64):
                    ring = [
                        at @ Vector((axle * half + 1.3 * math.cos(a), side * (wide / 2 + 0.12), 1.0 + 1.3 * math.sin(a)))
                        for a in (math.tau * k / 6 for k in range(6))
                    ]
                    self.faces["dark"].append(ring if side < 0 else ring[::-1])


def stacks(index, size, sunk, depth, columns):
    """One pile of cars in the form of shared/scrap_cars.py: leaning stacks on the same columns, stretched to the same size."""
    heap, luck = Heap(), random.Random(61 + index)
    r = luck.uniform
    colors = list(BODIES)
    for i, (cx, cy, width, tall, lean) in enumerate(columns):
        root = Matrix.Translation((cx, cy, -3)) @ Matrix.Rotation(math.radians(lean), 4, "Y")
        rows = max(2, round(tall / (TALL + GAP)))
        step = tall / rows
        # Each stack is mostly one paint with a load of a second one in it, or far off it is confetti.
        main, other = luck.sample(colors, 2)
        change = luck.randrange(2, max(3, rows - 3))
        for j in range(rows):
            load = other if change <= j < change + 4 else main
            deep = depth * (1 - 0.3 * j / rows)
            layer = root @ Matrix.Translation((r(-1.6, 1.6), r(-1.6, 1.6), j * step)) @ Matrix.Rotation(math.radians(r(-4, 4)), 4, "Z")
            # The dark inside, set back from the cars, so the gaps between the layers read.
            x = width - 9
            heap.solid("dark", layer, [(-x / 2, 0), (-x / 2, step), (x / 2, step), (x / 2, 0)], deep / 2 - 5)
            for angle, span, across in ((0, width, deep), (180, width, deep), (90, deep - 9, width), (-90, deep - 9, width)):
                count = max(1, round(span / 20))
                long = span / count
                edge = layer @ Matrix.Rotation(math.radians(angle), 4, "Z")
                for b in range(count):
                    color = load if luck.random() < 0.9 else luck.choice(colors)
                    car = edge @ Matrix.Translation(((b + 0.5) * long - span / 2 + r(-0.4, 0.4), -across / 2 + 3.2 + r(-0.7, 0.7), r(-0.2, 0.2)))
                    car = car @ Matrix.Rotation(math.radians(r(-3, 3)), 4, "Y")
                    heap.car(car, long - 1.7, step - GAP, 6.0, color, sides=(-1,))  # the inner side is never seen
        for k in range(1 + i % 2):  # a car that slid on top
            at = root @ Matrix.Translation((r(-4, 4), r(-depth / 4, depth / 4), rows * step - 0.6 + k * 3.4))
            at = at @ Matrix.Rotation(math.radians(r(-30, 30)), 4, "Z") @ Matrix.Rotation(math.radians(r(-18, 18)), 4, "Y")
            heap.car(at, 15, TALL, 7, luck.choice(colors))
    for side in (-1, 1):  # loose cars at the foot
        for k in range(7):
            x = -112 + k * 37 + r(-6, 6)
            at = Matrix.Translation((x, side * (depth / 2 + r(8, 16)), -0.6)) @ Matrix.Rotation(math.radians(r(-60, 60)), 4, "Z")
            heap.car(at, r(14, 16), TALL, 7, luck.choice(colors))
            if k % 3 == index:
                heap.car(at @ Matrix.Translation((0, 0, TALL)) @ Matrix.Rotation(math.radians(r(-20, 20)), 4, "Z"), 13, TALL, 6.4, luck.choice(colors), False)
    points = np.array([p for faces in heap.faces.values() for face in faces for p in face])
    low, high = points.min(0), points.max(0)
    scale = np.array((size[0], size[2], size[1])) / (high - low)
    offset = (low + high) / 2
    offset[2] = low[2] + sunk / scale[2]
    out = {}
    for color, faces in heap.faces.items():
        places, normals, triangles = [], [], []
        for face in faces:
            p = (np.array(face) - offset) * scale
            p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)  # Roblox has y up
            normal = np.zeros(3)
            for a, b in zip(p, np.roll(p, -1, 0)):
                normal += np.cross(a, b)
            normal /= np.linalg.norm(normal) or 1
            n = len(places)
            places += list(p)
            normals += [normal] * len(p)
            corners = [Vector(q) for q in p]
            for three in tessellate_polygon([corners]):
                a, b, c = (p[k] for k in three)
                triangles.append([n + k for k in (three if np.dot(np.cross(b - a, c - a), normal) > 0 else three[::-1])])
        out[color] = (np.array(places), np.array(normals), np.array(triangles))
    return out


# --- the foot of the mesas ------------------------------------------------------------------------------------------------------


def talus(across=2040.0, high=700.0):
    """A cone of fallen rock with gullies down its sides, its middle flat and hidden under the mesa that stands in it."""
    luck = random.Random(9)
    around, rings = 56, ((1.0, 0.0), (0.86, 0.1), (0.72, 0.24), (0.6, 0.42), (0.5, 0.62), (0.42, 0.82), (0.36, 0.95), (0.3, 1.0))
    gully = [1 - 0.1 * (luck.random() < 0.2) - luck.uniform(0, 0.12) for k in range(around)]
    bm = bmesh.new()
    loops = []
    for n, (share, up) in enumerate(rings):
        loop = []
        for k in range(around):
            a = math.tau * k / around
            far = across / 2 * share * (gully[k] if n < 6 else 0.96) * luck.uniform(0.95, 1.03)
            z = high * (up + (luck.uniform(-0.035, 0.035) if 0 < n < 7 else 0)) - high / 2
            loop.append(bm.verts.new((far * math.cos(a), z, -far * math.sin(a))))
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        for k in range(around):
            bm.faces.new((a[k], a[(k + 1) % around], b[(k + 1) % around], b[k]))
    bm.faces.new(loops[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    places, normals, triangles = [], [], []
    for face in bm.faces:
        n = len(places)
        places += [list(v.co) for v in face.verts]
        normals += [list(face.normal)] * 3
        triangles.append([n, n + 1, n + 2])
    bm.free()
    return np.array(places), np.array(normals), np.array(triangles)


# --- all of it ------------------------------------------------------------------------------------------------------------------


def add(name):
    if name != "dry_dock":
        return
    sys.path.insert(0, str(folders.HERE / "shared"))
    import scrap_cars

    run = folders.run(name)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    with np.load(run + "meshes.npz") as file:
        kept = {key: file[key] for key in file.files if not key.startswith(("DockCars", "ScrapCars", "dd_", "HorizonTalus"))}

    def keep(meshes):
        for mesh, _, *shape in meshes:
            kept.update({f"{mesh}.{key}": np.array(values) for key, values in zip(arena_far.SHAPE, shape)})

    new = {}

    def model(about, meshes, listed, size="large", title=None):
        about["meshes"] = listed
        new[about["name"]] = about
        if meshes:
            wrecks.save(run + f"glb/map/{size}/{title or about['name']}.glb", meshes)
            keep(meshes)

    for small_ in ("dd_tankcar", "dd_engine"):
        meshes = list(wrecks.pieces(made(small_), GROW))
        about = {"group": "small", "name": small_, "material": "Metal", "solid": [], "scrap": [], "falls": False}
        model(about, meshes, [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in meshes])
    # The places with trains: their meshes stay the uploaded ones, only the list of what stands there is new.
    swapped = []
    for make in wrecks.MODULES.values():
        wreck = make()
        if derailed(wreck):
            wrecks.off_rocks(wreck)
            listed = [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in wrecks.pieces(wreck, GROW)]
            model({"group": "module", **wrecks.describe(wreck, GROW)}, None, listed)
            swapped.append(wreck.name)
    for index, (kind, (size, sunk, depth, columns)) in enumerate(scrap_cars.PILES.items()):
        title, old = f"DockCars{kind}", f"CarHill{kind}"
        meshes, listed = [], []
        for color, (places, normals, triangles) in stacks(index, size, sunk, depth, columns).items():
            mesh = (f"{title}_{color}", None, *giants.wrapped(places, normals, triangles, giants.CAR_TILE))
            meshes.append(mesh)
            code = DARK if color == "dark" else BODIES[color]
            listed.append({"name": mesh[0], "middle": wrecks.middle(mesh[2]), "material": "SmoothPlastic", "color": hexed(code, "Plastic")})
        model({"group": "hill", "name": old, "material": "Metal", "solid": [], "scrap": []}, meshes, listed, title=title)
    mesh = ("HorizonTalus", None, *giants.wrapped(*talus(), 400))
    model(
        {"group": "rock", "name": "HorizonTalus", "material": "Rock", "solid": [], "scrap": []},
        [mesh],
        [{"name": mesh[0], "middle": wrecks.middle(mesh[2]), "material": "Rock", "color": pieces["colors"]["ground"]}],
        "medium",
    )
    pieces["models"] = [m for m in pieces["models"] if m["name"] not in new] + list(new.values())
    np.savez_compressed(run + "meshes.npz", **kept)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    print(name, "has its own tank cars in", ", ".join(swapped), "and its own stacks of cars")


if __name__ == "__main__":
    add(sys.argv[1])
