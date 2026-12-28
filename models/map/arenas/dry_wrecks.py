"""The giants and dead mechs that only Dry Dock has: python3 -W ignore dry_wrecks.py dry_dock

pieces.py runs this at its very end. The shapes that all maps share stay as they are. Here they get new names, and:

- **Plates.** Every large face of armor becomes plates of 25 to 50 studs of the game with gaps between them, over dark machinery. Some are
  rusted, some have the second color, and some are torn off: there one sees frames and pipes.
- **The right picture.** `wrapped` in giants.py lays the whole sheet of the wrecks over a dead mech, with its windows, letters and
  hazard stripes, as if it were one tile. In Roblox that looked like panes of glass with the rock behind them. Here each face
  shows one cell of the sheet.
- **A drift.** The ground itself rises 15 to 25 studs where a wreck stands in it, so sand meets steel without a seam.

The solid boxes are those of the shared ones, so every way stays as free as before.

References (critic/SOURCES.txt): the plates of the wing in the sand in Mad Max (mm-02), the plates with worn, bright edges over dark
joints in MechWarrior 5 (mw5-05), the bolted round housings and strong flat colors in Sand Land (sl-01).
"""

import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import folders  # isort: skip
import arena_export
import arena_far
import bmesh
import giants
import low_gaps
import numpy as np
import ways
import wrecks
from draw import METER, Wreck, along, move, turn
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
from scipy import ndimage
from wrecks import GROW

MAP = "dry_dock"
# Faces with these paints are armor. From SMALL by LARGE studs of the game on, one becomes plates of about PLATE studs.
ARMOR = {"orange", "bone", "red", "faded", "ochre", "teal", "slate", "titan", "titan_pale", "sage", "mark_turquoise"}
ARMOR |= {f"old_{paint}" for paint in ("bone", "ochre", "teal", "sage", "slate", "orange", "blue")}
SMALL, LARGE, PLATE = 24, 46, 37
# Faces that meet at less than about 7 degrees are one.
FLAT = 0.9925
# The gap around a plate, how far it can stand out, and how deep the machinery behind a lost one lies, in studs of the game.
GAP, OUT, DEEP = 1.3, (2.4, 3.4, 4.6), 10
# Of all plates, so many are rusted, have the second color, or are gone.
RUSTED, OTHER, GONE = 0.23, 0.13, 0.12
# What each part of a dead mech shows. Its own earth is left out, because the ground rises around it instead.
LOOK = {"void": "machine", "iron": "machine", "steel": "calm", "edge": "calm", "rust": "rust", "scab": "rust", "body": "hull", "trim": "hull"}
WORN = {kind: dict(giants.HUSK, steel="titan_pale", **colors) for kind, colors in giants.WORN.items()}
WORN[2] |= {"body": "red", "trim": "bone"}
WORN[3] |= {"body": "ochre", "trim": "mark_turquoise"}
WORN[4] |= {"body": "mark_turquoise"}
# Nine of the seventeen dead mechs are the fifth kind. These are the same meshes in other paint, so they cost nothing.
REPAINT = {"DryMech5Teal": {"ochre": "mark_turquoise", "slate": "bone"}, "DryMech5Rust": {"ochre": "orange", "slate": "titan_pale"}}
# The places with mechs in them, and a strong color for each mech. In the shared places they are gray-green, gray-blue and tan.
PLACES = {
    "TankFarm": ("tank_farm", "DryTankFarm", 705, ("ochre",)),
    "PowerPlant": ("power_plant", "DryPowerPlant", 770, ("red",)),
    "BuildingSite": ("building_site", "DryBuildingSite", 775, ("ochre",)),
    "Town": ("town", "DryTown", 780, ("orange", "mark_turquoise")),
    "TrainWreck": ("train_wreck", "DryTrainWreck", 785, ("red",)),
    "Quarry": ("quarry", "DryQuarry", 790, ("mark_turquoise",)),
    "ContainerYard": ("container_yard", "DryContainerYard", 795, ("ochre",)),
    "Antennas": ("antennas", "DryAntennas", 800, ("orange",)),
    "RobotWreck": ("robot_wreck", "DryRobotWreck", 740, ("mark_turquoise", "orange", "ochre", "red", "orange", "bone", "mark_turquoise", "ochre")),
}
# The drift: how high it is where it meets the steel and how far it runs out, in studs of the game.
HIGH, RUNS, LOW = 20, 74, 7
# Steel that hangs lower than this over the ground gets sand up to its underside.
HANGS = 46


class Skin:
    """Flat faces by their paint, in studs of the game with y up, each with a place on the sheet for every corner."""

    def __init__(self, seed):
        self.dice, self.faces = random.Random(seed), defaultdict(list)
        self.sheet = Wreck("Sheet", seed, Matrix())

    def part(self, kind, wide, tall):
        return self.sheet._rect(kind, max(wide / GROW, 0.02), max(tall / GROW, 0.02))

    def add(self, paint, points, uvs):
        self.faces[paint].append((np.asarray(points, float), np.asarray(uvs, float)))

    def flat(self, paint, kind, points, across, up):
        """A flat face that shows one cell, or a piece of one."""
        points = np.asarray(points, float)
        u, v = points @ across, points @ up
        wide, tall = max(np.ptp(u), 0.05), max(np.ptp(v), 0.05)
        a, b, c, d = self.part(kind, wide, tall)
        self.add(paint, points, np.c_[a + (c - a) * (u - u.min()) / wide, b + (d - b) * (v - v.min()) / tall])

    def bar(self, paint, kind, p, q, thick, sides=4):
        """A beam or a pipe between two places."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        way = q - p
        long = np.linalg.norm(way)
        if long < 1:
            return
        way /= long
        x = np.cross(way, (0.31, 0.9, 0.27))
        x /= np.linalg.norm(x)
        y = np.cross(way, x)
        ring = [(math.cos(a) * x + math.sin(a) * y) * thick / 2 for a in (math.tau * (k + 0.5) / sides for k in range(sides))]
        for k in range(sides):
            m = (k + 1) % sides
            self.flat(paint, kind, [p + ring[k], p + ring[m], q + ring[m], q + ring[k]], way, np.cross(ring[k] + ring[m], way) / thick)
        self.flat(paint, kind, [q + r for r in ring], x, y)
        self.flat(paint, kind, [p + r for r in ring[::-1]], x, y)

    def meshes(self, name):
        """The meshes as wrecks.save takes them, with at most 20,000 triangles each."""
        made = []
        for paint, faces in self.faces.items():
            places, normals, uvs, list_ = [], [], [], []
            for points, uv in faces:
                normal = newell(points)
                size = np.linalg.norm(normal)
                if size < 1e-4:
                    continue
                n = len(places)
                places += points.tolist()
                normals += [(normal / size).tolist()] * len(points)
                uvs += uv.tolist()
                if len(points) == 3:
                    list_.append([n, n + 1, n + 2])
                    continue
                for a, b, c in tessellate_polygon([[Vector(p) for p in points]]):
                    turned = np.cross(points[b] - points[a], points[c] - points[a]) @ normal
                    if abs(turned) > 1e-6:
                        list_.append([n + a, n + b, n + c] if turned > 0 else [n + a, n + c, n + b])
            count = math.ceil(len(list_) / 19000)
            for k in range(count):
                mine = list_[k * len(list_) // count : (k + 1) * len(list_) // count]
                used = {i: m for m, i in enumerate(dict.fromkeys(i for three in mine for i in three))}
                pick = lambda values: [tuple(values[i]) for i in used]
                title = f"{name}_{paint}" + (str(k + 1) if count > 1 else "")
                made.append((title, paint, pick(places), pick(normals), pick(uvs), [[used[i] for i in three] for three in mine]))
        return made


def newell(points):
    after = np.roll(points, -1, 0)
    return np.cross(points, after).sum(0) / 2


def regions(places, triangles):
    """The triangles in groups that lie in one plane and touch, and which loose part each belongs to."""
    _, same = np.unique(np.round(places, 2), axis=0, return_inverse=True)
    three = same.reshape(-1)[triangles]
    corners = places[triangles]
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    size = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(size, 1e-9)[:, None]
    flat, part = list(range(len(three))), list(range(len(three)))

    def root(list_, i):
        while list_[i] != i:
            list_[i] = list_[list_[i]]
            i = list_[i]
        return i

    edges = defaultdict(list)
    for i, (a, b, c) in enumerate(three.tolist()):
        for edge in ((a, b), (b, c), (c, a)):
            edges[min(edge), max(edge)].append(i)
    for list_ in edges.values():
        for j in list_[1:]:
            i = list_[0]
            part[root(part, i)] = root(part, j)
            if normal[i] @ normal[j] > FLAT:
                flat[root(flat, i)] = root(flat, j)
    groups = defaultdict(list)
    for i in range(len(three)):
        if size[i] > 1e-5:
            groups[root(flat, i)].append(i)
    return [(np.array(list_), root(part, list_[0])) for list_ in groups.values()]


def cuts(dice, long, step):
    """Where a length is cut into parts of about `step` that differ, as shares of it."""
    count = max(1, round(long / step))
    parts = [dice.uniform(0.78, 1.25) for _ in range(count)]
    return [sum(parts[:k]) / sum(parts) for k in range(1, count)]


def cells(dice, corners, across, up, step):
    """A flat region of triangles cut into plates, in rows with shifted joints. Gives the corners of each."""
    mesh = bmesh.new()
    for three in corners:
        mesh.faces.new([mesh.verts.new(p) for p in three])
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts, dist=0.02)
    if len(mesh.faces) > 1:
        bmesh.ops.dissolve_faces(mesh, faces=mesh.faces[:])
    # A ring has no border that is one line, so it stays as it is.
    if len(mesh.faces) != 1 or len({v for f in mesh.faces for v in f.verts}) != len(mesh.faces[:][0].verts):
        mesh.free()
        return []
    whole = sum(np.linalg.norm(np.cross(b - a, c - a)) / 2 for a, b, c in corners)
    if abs(mesh.faces[:][0].calc_area() - whole) > 0.03 * whole:
        mesh.free()
        return []
    points = np.array([v.co for v in mesh.verts])
    low, high = (points @ up).min(), (points @ up).max()

    def cut(faces, way, at):
        geometry = {*faces} | {e for f in faces for e in f.edges} | {v for f in faces for v in f.verts}
        bmesh.ops.bisect_plane(mesh, geom=[*geometry], plane_co=Vector(way * at), plane_no=Vector(way), dist=0.01)

    rows = [low, *(low + (high - low) * t for t in cuts(dice, high - low, step)), high]
    for at in rows[1:-1]:
        cut(mesh.faces[:], up, at)
    for a, b in zip(rows, rows[1:]):
        mine = [f for f in mesh.faces if a < np.array(f.calc_center_median()) @ up < b]
        if not mine:
            continue
        side = np.array([v.co for f in mine for v in f.verts]) @ across
        for t in cuts(dice, np.ptp(side), step * 1.12):
            mine = [f for f in mesh.faces if a < np.array(f.calc_center_median()) @ up < b]
            cut(mine, across, side.min() + np.ptp(side) * t)
    done = [np.array([v.co for v in face.verts]) for face in mesh.faces]
    mesh.free()
    return done


def smaller(points, normal, by):
    """A flat shape with every side moved in, or None if nothing is left of it."""
    after, before = np.roll(points, -1, 0) - points, points - np.roll(points, 1, 0)
    a = np.cross(normal, before / np.maximum(np.linalg.norm(before, axis=1), 1e-6)[:, None])
    b = np.cross(normal, after / np.maximum(np.linalg.norm(after, axis=1), 1e-6)[:, None])
    done = points + (a + b) * (by / np.maximum(1 + (a * b).sum(1), 0.4))[:, None]
    turned = ((np.roll(done, -1, 0) - done) * after).sum(1)
    return done if (turned > 0).all() and newell(done) @ normal > 12 else None


def tidy(points):
    """The same shape without corners on a straight side or on top of each other."""
    points = [p for p, q in zip(points, np.roll(points, -1, 0)) if np.linalg.norm(p - q) > 0.4]
    if len(points) < 3:
        return None
    points, kept = np.array(points), []
    for a, b, c in zip(np.roll(points, 1, 0), points, np.roll(points, -1, 0)):
        if np.linalg.norm(np.cross(b - a, c - b)) > 0.02 * np.linalg.norm(b - a) * np.linalg.norm(c - b):
            kept.append(b)
    return np.array(kept) if len(kept) > 2 else None


def clipped(dice, points):
    """One or two corners of a plate cut off, as on armor."""
    done, sides = [], np.linalg.norm(np.roll(points, -1, 0) - points, axis=1)
    at = {dice.randrange(len(points)) for _ in range(2)} if len(points) == 4 and sides.min() > 17 else ()
    for k, p in enumerate(points):
        if k not in at:
            done.append(p)
            continue
        much = dice.uniform(5, 10)
        for q in (points[k - 1], points[(k + 1) % len(points)]):
            done.append(p + (q - p) * much / np.linalg.norm(q - p))
    return np.array(done)


def wound(skin, paint, points, normal, across, up, high):
    """Where a plate is gone: a torn rim of it that is bent out, and frames and pipes in the dark behind it."""
    dice = skin.dice
    floor = points - normal * DEEP
    skin.flat("slate", "machine", floor, across, up)
    for a, b, c, d in zip(points, np.roll(points, -1, 0), np.roll(floor, -1, 0), floor):
        skin.flat("slate", "steel", [d, c, b, a], b - a, normal)
    middle, u, v = points.mean(0), points @ across, points @ up
    wide, tall = np.ptp(u), np.ptp(v)
    here = lambda x, y, z: middle + across * x * wide + up * y * tall - normal * z
    for x in (-0.22, 0.2) if wide > 26 else (0.0,):
        skin.bar("rusted", "rust", here(x, -0.46, DEEP - 3), here(x, 0.46, DEEP - 3), 5)
    skin.bar("slate", "steel", here(-0.46, 0.04, DEEP - 6), here(0.46, 0.04, DEEP - 6), 4.4)
    for k, color in enumerate(dice.sample(("ochre", "red", "joint", "bone"), 2)):
        y = -0.3 + 0.44 * k + dice.uniform(-0.05, 0.05)
        bend = here(dice.uniform(-0.12, 0.12), y + dice.uniform(-0.16, 0.16), dice.uniform(-3, 2))
        for p, q in ((here(-0.44, y, 5), bend), (bend, here(0.44, y, 5))):
            skin.bar(color, "calm", p, q, 3.0, 5)
    # The rim: teeth of what is left of the plate, along every side of it.
    outer = []
    for p, q in zip(points, np.roll(points, -1, 0)):
        count = max(2, round(np.linalg.norm(q - p) / 8))
        outer += [p + (q - p) * k / count for k in range(count)]
    outer = np.array(outer)
    least, inner = min(wide, tall), []
    for k, p in enumerate(outer):
        way = middle - p
        way /= max(np.linalg.norm(way), 1e-6)
        inner.append(p + way * least * (dice.uniform(0.16, 0.3) if k % 2 else dice.uniform(0.04, 0.12)) + normal * (high + dice.uniform(0, 5)))
    a, b, c, d = skin.part("skin", 40, 40)
    on = lambda p: (a + (c - a) * ((p - middle) @ across / wide + 0.5), b + (d - b) * ((p - middle) @ up / tall + 0.5))
    for k in range(len(outer)):
        m = (k + 1) % len(outer)
        for three in ((outer[k], outer[m], inner[m]), (outer[k], inner[m], inner[k])):
            top = [p + normal * high if p is outer[k] or p is outer[m] else p for p in three]
            top = [outer[k] + normal * high, outer[m] + normal * high, inner[m]] if three[1] is outer[m] else [outer[k] + normal * high, inner[m], inner[k]]
            skin.add(paint, top, [on(p) for p in top])
            under = [p - normal * 1.4 for p in top[::-1]]
            skin.flat("rusted", "rust", under, across, up)
        skin.flat(paint, "skin", [outer[k], outer[m], outer[m] + normal * high, outer[k] + normal * high], outer[m] - outer[k], normal)


def plate(skin, paint, other, points, normal, across, up, can_go):
    """One plate of armor over dark machinery."""
    dice = skin.dice
    skin.flat("slate", "machine", points, across, up)
    shape = tidy(points)
    base = smaller(shape, normal, GAP) if shape is not None else None
    if base is None:
        return
    high, chance = dice.choice(OUT), dice.random()
    area = newell(base) @ normal
    if can_go and chance < GONE and area > 480 and min(np.ptp(base @ across), np.ptp(base @ up)) > 20:
        skin.faces["slate"].pop()  # it would close the hole
        ring = [points[k] for k in range(len(points))]
        skin_ring(skin, ring, base, normal)
        return wound(skin, paint, base, normal, across, up, high)
    kind = "hull"
    if chance > 1 - RUSTED:
        paint, kind = "rusted", dice.choice(("rust", "patched", "calm"))
    elif chance > 1 - RUSTED - OTHER:
        paint, kind = other, dice.choice(("calm", "split"))
    elif chance > 1 - RUSTED - OTHER - 0.06 and area > 600:
        kind = "vents"
    base = clipped(dice, base)
    top = smaller(base, normal, min(high * 0.5, 1.7))
    if top is None:
        return
    # A few hang by their last bolts.
    lift = np.full(len(base), high, float)
    if dice.random() < 0.12:
        side = (top - top.mean(0)) @ (across * dice.uniform(-1, 1) + up)
        lift += np.maximum(side, 0) / max(np.abs(side).max(), 1) * dice.uniform(3, 7)
    top = top + normal * lift[:, None]
    skin.flat(paint, kind, top, across, up)
    for k in range(len(base)):
        m = (k + 1) % len(base)
        skin.flat(paint, "skin", [base[k], base[m], top[m], top[k]], base[m] - base[k], normal)


def skin_ring(skin, outer, inner, normal):
    """The dark strip between the border of a lost plate and its hole."""
    middle = inner.mean(0)
    near = [inner[np.linalg.norm(inner - p, axis=1).argmin()] for p in outer]
    for k in range(len(outer)):
        m = (k + 1) % len(outer)
        points = [outer[k], outer[m], near[m], near[k]] if near[k] is not near[m] else [outer[k], outer[m], near[m]]
        if newell(np.array(points)) @ normal > 0.05:
            skin.flat("slate", "steel", points, outer[m] - outer[k], middle - outer[k])


def dressed(skin, parts, seconds):
    """Every part, as (paint, places, triangles, the kind or the places on the sheet), with plates on its large faces of armor."""
    for paint, places, triangles, look in parts:
        places, triangles = np.asarray(places, float), np.asarray(triangles)
        found = regions(places, triangles)
        around = {}
        for list_, part in found:
            points = places[triangles[list_]].reshape(-1, 3)
            low, high = around.get(part, (points, points))
            around[part] = np.minimum(low.min(0), points.min(0))[None], np.maximum(high.max(0), points.max(0))[None]
        for list_, part in found:
            corners = places[triangles[list_]]
            normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]).sum(0)
            normal /= np.linalg.norm(normal)
            ends = np.concatenate([corners, np.roll(corners, -1, 1)], 2).reshape(-1, 6)
            ways_ = ends[:, 3:] - ends[:, :3]
            across = ways_[np.linalg.norm(ways_, axis=1).argmax()]
            level = np.cross((0, 1, 0), normal)
            if len(corners) > 2 and np.linalg.norm(level) > 0.2:
                across = level
            across = across - normal * (across @ normal)
            across /= np.linalg.norm(across)
            up = np.cross(normal, across)
            flat = corners.reshape(-1, 3)
            wide, tall = np.ptp(flat @ across), np.ptp(flat @ up)
            large = min(wide, tall) >= SMALL and max(wide, tall) >= LARGE
            armored = paint in ARMOR or isinstance(look, str) and look == "machine"
            plates = cells(skin.dice, corners, across, up, PLATE) if armored and large or isinstance(look, str) and max(wide, tall) > LARGE else []
            if armored and large and plates:
                size = np.ptp(np.concatenate(around[part]), 0)
                thick = 1 / max(np.max(np.abs(normal) / np.maximum(size, 1e-3)), 1e-6)
                for points in plates:
                    plate(skin, paint if paint in ARMOR else "slate", seconds.get(paint, "titan_pale"), points, normal, across, up, len(plates) > 2 and thick > 34)
            elif isinstance(look, str):
                if plates:
                    for points in plates:
                        skin.flat(paint, look, points, across, up)
                else:
                    a, b, c, d = skin.part("skin" if look == "hull" else look, wide, tall)
                    u, v = flat @ across, flat @ up
                    uv = np.c_[a + (c - a) * (u - u.min()) / max(wide, 0.05), b + (d - b) * (v - v.min()) / max(tall, 0.05)]
                    for k in range(len(corners)):
                        skin.add(paint, corners[k], uv[k * 3 : k * 3 + 3])
            else:
                for three in triangles[list_]:
                    skin.add(paint, places[three], np.asarray(look)[three])


# --- the pieces -------------------------------------------------------------------------------------------------------------


def dead_mech(kind):
    """One of the five dead mechs that maps 2 to 8 share, in plates."""
    skin, colors = Skin(500 + kind), WORN[kind]
    parts = []
    for mesh, (places, _, triangles) in giants.husk(kind).items():
        role = mesh.split("_")[1]
        if role not in ("soil", "stone"):
            parts.append((colors[role], places, triangles, LOOK[role]))
    dressed(skin, parts, {colors["body"]: colors["trim"], colors["trim"]: colors["body"]})
    return skin.meshes(f"DryMech{kind}")


def of_wreck(wreck, name, seed, seconds):
    """A wreck in the way of wrecks.py, with plates on its large faces. Its round parts keep their soft light."""
    skin, soft, parts = Skin(seed), {}, []
    for _, paint, places, normals, uvs, triangles in wrecks.pieces(wreck, GROW):
        places, normals, uvs, triangles = (np.asarray(v) for v in (places, normals, uvs, triangles))
        if paint not in ARMOR:
            old = soft.setdefault(paint, [np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3), int)])
            n = len(old[0])
            soft[paint] = [np.concatenate(pair) for pair in zip(old, (places, normals, uvs, triangles + n))]
        else:
            parts.append((paint, places, triangles, uvs))
    dressed(skin, parts, seconds)
    made = []
    for mesh in skin.meshes(name):
        paint = mesh[1]
        old = soft.pop(paint, None)
        if old is not None and len(old[3]) + len(mesh[5]) <= 19500:
            n = len(mesh[2])
            both = [[*mesh[k], *map(tuple, old[k - 2].tolist())] for k in (2, 3, 4)]
            mesh = (*mesh[:2], *both, [*mesh[5], *(old[3] + n).tolist()])
        elif old is not None:
            made += shared_out(f"{name}_{paint}Round", paint, old)
        made.append(mesh)
    for paint, old in soft.items():
        made += shared_out(f"{name}_{paint}", paint, old)
    return made


def shared_out(title, paint, mesh):
    places, normals, uvs, triangles = mesh
    count = math.ceil(len(triangles) / 19500)
    order, made = np.argsort(places[triangles[:, 0], 0], kind="stable"), []
    for k in range(count):
        mine = triangles[order[k * len(order) // count : (k + 1) * len(order) // count]]
        used, index = np.unique(mine, return_inverse=True)
        values = [[tuple(row) for row in v[used].tolist()] for v in (places, normals, uvs)]
        made.append((title + (str(k + 1) if count > 1 else ""), paint, *values, index.reshape(-1, 3).tolist()))
    return made


def hand():
    """The giant's hand, reaching out of a forearm as wide as its palm: before, it stood on a stub and looked like a crate."""
    old = wrecks.giant_hand()
    w = Wreck("DryHand", 22, Matrix(), 22)
    paint, pale = "orange", "bone"
    wrist = turn(-7, "Y") @ turn(5, "X")
    wrecks.loft(w, "slate", ("machine",), [(-16, 33, 28, 12), (16, 33, 28, 12), (32, 25, 21, 9), (46, 23, 18, 8)], wrist)
    rings = (((-16, 38, 32, 14), (10, 40, 34, 15), {(4)}), ((8, 36, 30, 13), (30, 31, 26, 11), {(0)}))
    for low, high, gone in rings:
        armor(w, paint if low[0] < 0 else pale, wrist, low, high, gone, 5)
    for x, y in ((-26, -17), (26, -17), (-26, 17), (26, 17)):
        wrecks.piston(w, wrist @ Vector((x, y, 22)), wrist @ Vector((x * 1.08, y * 0.9, 56)), 3.6, 0.42)
    for i in range(7):
        a = math.tau * (i + 0.3) / 7
        p, q = (wrist @ Vector((math.cos(a) * r, math.sin(a) * r * 0.8, z)) for r, z in ((25, 27), (24, 52)))
        bow = wrist @ Vector((math.cos(a) * 33, math.sin(a) * 28, 39))
        wrecks.cable(w, ("red", "joint", "ochre")[i % 3], [p, bow, q], 1.9, 6, 3)
    # The palm swells toward the knuckles. Its front is torn open.
    wrecks.loft(w, "slate", ("machine",), [(44, 32, 17, 8), (60, 36, 20, 9), (92, 35, 17, 8)], wrist)
    for low, high, gone, color in (
        ((44, 36, 21, 10), (67, 41, 25, 12), {4}, paint),
        ((65, 38, 23, 11), (93, 40, 21, 10), {0}, paint),
    ):
        armor(w, color, wrist, low, high, gone, 9)
    w.box(pale, "calm", (76, 9, 11), wrist @ move(0, -23, 88), (0.96, 0.8), cut=1.2)
    for i in range(4):
        at = wrist @ move((i - 1.5) * 21, 0, 95) @ turn(9 * (i - 1.5), "Y")
        finger(w, paint, pale, at, (22 + i * 4, 30, 26), (26, 22, 18), 17, broken=i == 2)
    finger(w, paint, pale, wrist @ move(41, 0, 52) @ turn(52, "Y") @ turn(18, "X"), (0, 26), (27, 23), 19)
    w.base = METER
    wrecks.scaffold(w, move(-26, -30, 0), 9, 6, 2.2)
    w.solid, w.props = old.solid, old.props
    return w


def armor(w, paint, frame, low, high, gone, look):
    """A band of armor around a limb with thick rims, a second layer on its sides, and the sides in `gone` torn open."""
    wrecks.lame(w, paint, frame, low, high, 3.4, gone)
    z, x, y, c = low
    rim = [(z + up, x + more, y + more, c) for up, more in ((-1.6, -1), (-1.6, 2), (4.4, 2), (4.4, -1))]
    wrecks.loft(w, "titan_pale", ("plain",), rim, frame, 0.5)
    for k in range(8):
        here, across, tall = wrecks.flat_side(low, high, k, frame)
        if k in gone:
            wrecks.torn_open(w, paint, here, across, tall, 7, 0.17)
        elif k % 2 == 0:
            if look % 2 or not k % 4:
                wrecks.dressed(w, paint, here, across, tall, look + k // 2)
        else:
            wrecks.studded(w, paint, here, across, tall, look + k // 2)


def finger(w, paint, pale, at, bends, longs, wide, broken=False):
    """A finger out of shells over a dark core, with a round joint before each and a ram on its back."""
    for k, (bend, long) in enumerate(zip(bends, longs)):
        at, thick = at @ turn(bend, "X"), wide * (1, 0.92, 0.82)[k]
        wrecks.housing(w, at @ turn(90), thick * 0.52, thick * 0.6, "slate", pale, "ochre", 0)
        half = thick / 2
        wrecks.loft(w, "slate", ("machine",), [(0, half * 0.6, half * 0.6, 2), (long, half * 0.6, half * 0.6, 2)], at)
        if broken and k == 2:  # its tip is gone: cables hang out of the stump
            for i in range(5):
                p = Vector((math.cos(i * 1.26) * half * 0.4, math.sin(i * 1.26) * half * 0.4, long * 0.9))
                points = [at @ p, at @ (p * 1.4 + Vector((0, 0, 5))), at @ (p * 2 + Vector((0, 0, 5))) + Vector((0, 0, -9 - i % 3 * 4))]
                wrecks.cable(w, ("red", "joint", "ochre")[i % 3], points, 1.1, 5, 3)
            continue
        end = 0.62 if k == len(bends) - 1 else 0.9
        rings = [(long * 0.26, half * 1.04, half * 1.0, half * 0.3), (long * 0.6, half * 1.1, half * 1.06, half * 0.34), (long * 0.94, half * end, half * end, half * 0.24)]
        wrecks.lame(w, paint if k != 1 else pale, at, rings[0], rings[1], 1.6, (), 0.7)
        wrecks.lame(w, paint, at, (long * 0.56, *rings[1][1:]), rings[2], 1.6, (), 0.7)
        w.box("slate", "steel", (half * 1.7, half * 1.7, 3), at @ move(0, 0, long * 0.9), (end, end), cut=0.5)
        w.box(pale, "calm", (thick * 0.6, 3, long * 0.36), at @ move(0, -half * 1.12, long * 0.44), (0.8, 0.8), cut=0.7)
        wrecks.piston(w, at @ Vector((0, half * 1.2, long * 0.1)), at @ Vector((0, half * 1.16, long * 0.86)), 1.7, 0.4, False)
        at = at @ move(0, 0, long)


def limb(w, paint, pale, frame, sizes, gone, look):
    """Two pieces of a leg: bands of armor over a dark frame that overlap like tiles, a housing before each piece, hoses and rams. `gone`
    are the torn sides, as (piece, band, side)."""
    for index, (long, wide, deep) in enumerate(sizes):
        x, y = wide / 2, deep / 2
        body = [(long * t, x * s, y * s, min(x, y) * s * 0.42) for t, s in ((0.1, 0.6), (0.45, 0.8), (0.95, 0.62))]
        wrecks.loft(w, "slate", ("machine",), body, frame)
        wrecks.housing(w, frame, wide * 0.5, deep * 0.62, "slate", "ochre", "bone", 0)
        wrecks.bellows(w, frame @ move(0, 0, wide * 0.4), wide * 0.38, wide * 0.42, long * 0.2, 2, False)
        for number, (t0, t1, s0, s1) in enumerate((wrecks.THIGH, wrecks.SHIN[1:])[index]):
            low, high = ((long * t, x * s, y * s, min(x, y) * s * 0.44) for t, s in ((t0, s0), (t1, s1)))
            torn = {side for i, j, side in gone if (i, j) == (index, number)}
            armor(w, pale if number == 1 and index else paint, frame, low, high, torn, 2 * (look + index * 3 + number))
        for k, side in enumerate((-1, 1, -1, 1)):
            out = deep * (0.56 if k > 1 else -0.56)
            points = [(side * x * 0.5, out * 0.7, -wide * 0.42), (side * x * 0.66, out * 1.35, 0), (side * x * 0.5, out * 0.9, long * 0.3)]
            wrecks.cable(w, ("red", "joint", "ochre", "joint")[k], [frame @ Vector(p) for p in points], 2.0, 5, 3)
        for side in (-1, 1):
            wrecks.piston(w, frame @ Vector((side * x * 1.1, 0, -long * 0.1)), frame @ Vector((side * x * 1.04, 0, long * 0.42)), 3.4, 0.45, False)
        frame = frame @ move(0, 0, long)


def leg():
    """The leg of the same giant, bent at its knee, in bands of turquoise armor over its frame."""
    old = wrecks.giant_leg()
    w = Wreck("DryLeg", 24, Matrix(), 22)
    paint, pale = "mark_turquoise", "bone"
    knee = Vector((-6, 0, 96))
    for foot, sizes, gone, look in (
        (Vector((-84, 0, 2)), ((62, 52, 50), (62, 58, 54)), {(0, 1, 0), (1, 1, 4), (1, 2, 2)}, 1),
        (Vector((74, 6, 8)), ((58, 46, 44), (62, 50, 46)), {(0, 0, 4), (1, 1, 0)}, 4),
    ):
        share = (foot - knee).length / sum(size[0] for size in sizes)
        limb(w, paint, pale, along(knee, foot), tuple((long * share, wide, deep) for long, wide, deep in sizes), gone, look)
    at = Matrix.Translation(knee)
    wrecks.housing(w, at, 31, 36, paint="titan_pale", ring="ochre", mark="red")
    wrecks.guard(w, paint, at @ turn(-90, "Y"), 31, 36, 1)
    # Its foot: a heel, an instep and three toes with their soles in the sand.
    foot = move(80, 7, 24) @ turn(6) @ turn(90) @ turn(90, "X")
    wrecks.loft(w, "slate", ("machine",), [(-6, 20, 18, 6), (30, 27, 17, 6), (48, 27, 13, 5)], foot)
    armor(w, paint, foot, (-10, 24, 24, 9), (16, 29, 22, 9), (), 5)
    armor(w, pale, foot, (13, 27, 20, 8), (38, 32, 16, 7), (), 8)
    for i in (-1, 0, 1):
        toe = foot @ move(i * 21, -3, 42) @ turn(i * 9, "Y")
        wrecks.housing(w, toe @ turn(90), 9, 9, "slate", "bone", "ochre", 0)
        wrecks.lame(w, paint, toe, (6, 9.4, 12, 3), (26, 8, 7, 2.4), 1.8, (), 0.8)
        w.box("slate", "steel", (14, 11, 3), toe @ move(0, 0, 25), cut=0.6)
    for i in range(9):  # torn cables where the hip was
        p, q = Vector((-88, -20 + i * 5, 10 + i % 3 * 5)), Vector((-114 - i % 3 * 8, -26 + i * 6.4, 4))
        wrecks.cable(w, ("red", "joint", "ochre")[i % 3], [p, p.lerp(q, 0.5) + Vector((0, 0, 7)), q], 1.9, 6, 3)
    w.solid, w.props = old.solid, old.props
    return w


GIANTS = {
    "GiantHand": (hand, {"orange": "bone", "bone": "orange"}),
    "GiantLeg": (leg, {"mark_turquoise": "bone", "bone": "mark_turquoise"}),
}


def own_place(place, title, seed, coats):
    """A place of wrecks.py with this map's own mechs in it: what the shared one has, as Roblox has to know it, all of its meshes, and which of them
    are new. The rest has the names of the meshes that all maps share. `coats` has a color for each mech, in the order that the place puts them."""
    whole, drawn, own = {m[0]: m for m in wrecks.pieces(module(place), GROW)}, wrecks.dead_mech, []

    def apart(w, main, second, *rest, **more):
        before = {key: (len(verts), len(faces)) for key, (verts, faces, *_) in w.meshes.items()}
        drawn(w, main, second, *rest, **more)  # it rolls the same dice and has the same solid boxes
        mech, coat = Wreck(title, 5), coats[len(own) % len(coats)]
        paints = {f"old_{second}": "bone", f"old_{main}": coat, f"old_{more.get('third')}": "ochre", "old_slate": "slate"}
        paints[f"old_{main}"] = coat
        for (paint, cut), (verts, faces, uvs, round_) in w.meshes.items():
            n, first = before.get((paint, cut), (0, 0))
            if len(faces) == first:
                continue
            if paint not in ("sand", "stain"):  # it gets a drift instead of its three heaps
                to = mech.meshes.setdefault((paints.get(paint, paint), cut), ([], [], [], []))
                shift = len(to[0]) - n
                to[0].extend(verts[n:])
                to[1].extend(tuple(i + shift for i in face) for face in faces[first:])
                to[2].extend(uvs[first:])
                to[3].extend(round_[first:])
            for list_, start in ((verts, n), (faces, first), (uvs, first), (round_, first)):
                del list_[start:]
        own.append((mech, coat))

    wrecks.dead_mech = apart
    try:
        w = module(place)
    finally:
        wrecks.dead_mech = drawn
    w.meshes = {key: mesh for key, mesh in w.meshes.items() if mesh[1]}
    new = {}
    for index, (mech, coat) in enumerate(own):
        # Plates of the second color: pale on a painted mech, and paint on a pale one.
        here = [(paint, mesh) for _, paint, *mesh in of_wreck(mech, title, seed + index, {coat: "bone", "bone": coat})]
        for paint, mesh in here:
            new.setdefault(paint, []).append(mesh)
        if around := heap(samples([(None, None, *mesh) for _, mesh in here])):
            new.setdefault("sand", []).append(around)
    kept = []
    for name, paint, *mesh in wrecks.pieces(w, GROW):
        old = whole.get(name)
        if old and len(old[2]) == len(mesh[0]) and np.abs(np.subtract(old[2], mesh[0])).max() < 0.01:
            kept.append(old)
        else:
            new.setdefault(paint, []).append(mesh)
    made = []
    for paint, list_ in new.items():
        together = []
        for mesh in sorted(list_, key=lambda mesh: len(mesh[3])):
            if together and len(together[-1][3]) + len(mesh[3]) <= 19500 and len(together[-1][0]) + len(mesh[0]) <= 60000:
                together[-1] = both(together[-1], mesh)
            else:
                together.append(mesh)
        made += [(f"{title}_{paint}{k or ''}", paint, *mesh) for k, mesh in enumerate(together)]
    return {"group": "module", **wrecks.describe(w, GROW)}, kept, made


def module(name):
    """A place as wrecks.py lists it."""
    w = wrecks.MODULES[name]()
    wrecks.off_rocks(w)
    w.solid += low_gaps.fillers(wrecks.shapes(w))
    return w


def both(one, other):
    """Two meshes of (places, normals, places on the sheet, triangles) as one."""
    n = len(one[0])
    return [*([*a, *b] for a, b in zip(one[:3], other[:3])), [*one[3], *([i + n for i in three] for three in other[3])]]


def heap(points, high=15, runs=42, step=8):
    """A drift of sand around steel on level ground, as a mesh: the floor of a place has no ground of its own that could rise."""
    first = points.min(0) - runs - 3 * step
    size = np.ceil((points.max(0) - first + runs + 3 * step) / step).astype(int)
    steel = np.zeros((size[0], size[2]), bool)
    low = points[(points[:, 1] > -2) & (points[:, 1] < high + 4)]
    steel[tuple(((low - first) / step).astype(int)[:, [0, 2]].T)] = True
    steel = ndimage.binary_fill_holes(ndimage.binary_closing(steel))
    parts, _ = ndimage.label(steel)  # plates that lie around on their own get none
    tall = points[(points[:, 1] > 2.2 * high) & (points[:, 1] < 5 * high)]
    if not len(tall):
        return None
    found = parts[tuple(((tall - first) / step).astype(int)[:, [0, 2]].T)]
    count = np.bincount(found, minlength=2)
    body = np.zeros_like(steel)
    body[tuple(((tall - first) / step).astype(int)[:, [0, 2]].T)] = True
    steel = (parts == 1 + count[1:].argmax()) & ndimage.binary_dilation(body, iterations=2)  # the mech itself, not a plate beside it
    away = ndimage.distance_transform_edt(~steel) * step
    ragged = ndimage.gaussian_filter(np.random.default_rng(9).normal(size=steel.shape), 2.5)
    ragged /= np.abs(ragged).max()
    share = np.clip(away / (runs * (1 + 0.35 * ragged)), 0, 1.2)
    rise = high * (1 + 0.3 * ragged) * (0.5 + 0.5 * np.cos(np.minimum(share, 1) * math.pi))
    rise = ndimage.gaussian_filter(rise, 0.6) + 0.9 - 9 * np.clip(share - 0.86, 0, 1)
    inside = share < 1.19
    x, z = np.meshgrid(*(first[k] + (np.arange(size[k]) + 0.5) * step for k in (0, 2)), indexing="ij")
    places = np.stack([x, rise, z], -1)
    slope = np.stack([-np.gradient(rise, step, axis=0), np.ones_like(rise), -np.gradient(rise, step, axis=1)], -1)
    slope /= np.linalg.norm(slope, axis=2, keepdims=True)
    index, triangles = np.arange(rise.size).reshape(rise.shape), []
    for i, k in zip(*np.nonzero(inside[:-1, :-1] & inside[1:, :-1] & inside[:-1, 1:] & inside[1:, 1:])):
        a, b, c, d = index[i, k], index[i + 1, k], index[i + 1, k + 1], index[i, k + 1]
        triangles += [[a, d, c], [a, c, b]]
    used, back = np.unique(triangles, return_inverse=True)
    pick = lambda values: [tuple(row) for row in values.reshape(-1, 3)[used].tolist()]
    return [pick(places), pick(slope), [(0.0, 0.0)] * len(used), back.reshape(-1, 3).tolist()]


# --- the drifts -------------------------------------------------------------------------------------------------------------


def samples(meshes, step=7):
    """Places all over some meshes, about `step` studs apart."""
    found = []
    for _, _, places, _, _, triangles in meshes:
        a, b, c = np.asarray(places, float)[np.asarray(triangles)].transpose(1, 0, 2)
        count = np.maximum(1, np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2 / step**2).astype(int)
        which = np.repeat(np.arange(len(a)), count)
        share = np.random.default_rng(7).random((len(which), 2))
        share = np.where(share.sum(1, keepdims=True) > 1, 1 - share, share)
        found.append(a[which] + share[:, :1] * (b - a)[which] + share[:, 1:] * (c - a)[which])
    return np.concatenate(found)


def belly(bottom, cell):
    """How high the sand has to rise to reach wide steel that hangs less than `HANGS` over it. `bottom` has the lowest steel over each
    cell, in studs over the ground (infinite where there is none)."""
    wide = ndimage.binary_opening(bottom < HANGS, np.ones((3, 3)))  # a cable or a finger may hang
    want = np.where(wide & (bottom > 0), np.minimum(bottom, HANGS) + 5, 0)
    reach = int(HANGS / cell / 0.6) + 2
    row, column = np.mgrid[-reach : reach + 1, -reach : reach + 1]
    slope = -0.6 * cell * np.hypot(row, column)  # sand lies at about 31 degrees
    return np.maximum(ndimage.grey_dilation(want, structure=slope, mode="nearest"), 0)


def drifts(run, spots):
    """Raises the ground around each wreck, and says where: `spots` has the samples of each by its name."""
    height, kind = ways.opened(run)
    side, land = len(height), np.load(run + "land.npz")
    cell, radius = arena_export.CELL, arena_export.RADIUS
    axis = (np.arange(side) + 0.5) * cell - radius
    east, north = np.meshgrid(axis, axis)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    steel, sheets = np.zeros((2, *height.shape), bool)
    bottom = np.full(height.shape, np.inf)
    for place in pieces["fixed"]:
        if place["piece"] not in spots:
            continue
        points = spots[place["piece"]] * place.get("scale", 1) @ np.array(place["at"][3:]).reshape(3, 3).T + place["at"][:3]
        row, column = (np.clip(((v / GROW + radius) / cell).astype(int), 0, side - 1) for v in (-points[:, 2], points[:, 0]))
        over = points[:, 1] - height[row, column]
        low = (over > -60) & (over < HIGH + 4)
        (sheets if place["piece"].startswith("Tree") else steel)[row[low], column[low]] = True
        if place["piece"].startswith("DryMech"):
            np.minimum.at(bottom, (row, column), over)
    steel = ndimage.binary_fill_holes(ndimage.binary_closing(steel, iterations=2))
    steel = ndimage.binary_opening(steel, iterations=1) | steel
    away, near = ndimage.distance_transform_edt(~steel, return_indices=True)
    noise = arena_export.noise(height.shape, 40, 611)  # about -1 to 1
    # The wind comes from the south-west, so behind a wreck the sand runs out further.
    lee = np.clip(((np.arange(side)[None] - near[1]) + (np.arange(side)[:, None] - near[0])) / np.maximum(away, 1) / 1.42, -1, 1)
    runs = RUNS * (1 + 0.28 * lee + 0.2 * np.clip(noise, -1, 1))
    share = np.clip(away * cell * GROW / runs, 0, 1)
    rise = HIGH * (1 + 0.22 * np.clip(noise, -1, 1)) * (0.5 + 0.5 * np.cos(share * math.pi))
    rise = np.maximum(rise, belly(bottom, cell * GROW))
    # The torn hull plates on the open floor are small: a low drift.
    rise = np.maximum(rise, LOW * (0.5 + 0.5 * np.cos(np.clip(ndimage.distance_transform_edt(~sheets) * cell * GROW / 34, 0, 1) * math.pi)))
    free = np.ones(height.shape)
    for x, y in land["pads"]:  # a lift needs level ground
        far = np.maximum(np.abs(east - x), np.abs(north - y)) - arena_export.LIFT - 24
        free = np.minimum(free, np.clip(far / 24, 0, 1))
    for x, y in land["sites"][:, :2]:
        free = np.minimum(free, np.clip((np.hypot(east - x, north - y) - 288) / 24, 0, 1))
    rise = np.round(ndimage.gaussian_filter(rise * free, 0.7) * arena_export.UNIT) / arena_export.UNIT
    loose = np.isin(kind, (ways.DUST, ways.PATCH, arena_export.CRUST, arena_export.GRAVEL, arena_export.PRINT, arena_export.SECOND))
    kind[loose & (rise > 5)] = ways.DUST
    ways.saved(run, height + rise, kind)
    places = np.array([(place["at"][0], -place["at"][2]) for place in pieces["fixed"]]) / GROW
    much = ndimage.map_coordinates(rise, ((places[:, ::-1] + radius) / cell - 0.5).T, order=1, mode="nearest")
    held = tuple(name for name in spots if name.startswith("Tree"))
    light = ("Rubble", "RoadScrap", "Tree", "Scrub", "Brush", "Grass", "Agave", "DeadTree", "Litter")
    for place, up in zip(pieces["fixed"], much):
        if up > 0.05 and place["piece"].startswith(light) and place["piece"] not in held:
            place["at"][1] = round(place["at"][1] + float(up), 3)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    return rise


def lying(run, fixed):
    """The rubble without the pieces that reach out over an edge: their stones hung in the sky."""
    with np.load(run + "ground.npz") as file:
        height = file["h"] * GROW
    step, along, kept = 2 * arena_export.RADIUS / (len(height) - 1) * GROW, np.linspace(-1, 1, 9), []
    for place in fixed:
        if place["piece"].startswith("Rubble"):
            size, turned = np.max(place.get("scale", 1)), np.array(place["at"][3:]).reshape(3, 3)
            # A strip is long, and the other three are round fields.
            flat = [(a * 62, 0) for a in along] if "Strip" in place["piece"] else [(a * 66, b * 66) for a in along for b in along if a * a + b * b <= 1]
            spots = np.array(place["at"][:3]) + np.array([turned[:, 0] * a + turned[:, 2] * b for a, b in flat]) * size
            row, column = (np.clip((v / step + (len(height) - 1) / 2).round().astype(int), 0, len(height) - 1) for v in (-spots[:, 2], spots[:, 0]))
            if (spots[:, 1] - height[row, column]).max() > 14:
                continue
        kept.append(place)
    print(len(fixed) - len(kept), "pieces of rubble hung over an edge")
    return kept


def add(name):
    """Changes the giants and dead mechs of a finished pieces.json for Dry Dock's own. Every other map stays as it is."""
    if name != MAP:
        return
    run = folders.run(name)
    with open(run + "pieces.json") as file:
        pieces = json.load(file)
    if any(model["name"].startswith("DryMech") for model in pieces["models"]):
        raise ValueError("these pieces have the new wrecks already: run pieces.py")
    with np.load(run + "meshes.npz") as file:
        kept = {key: file[key] for key in file.files if not key.startswith("Husk")}
    shared, spots, count = {model["name"]: model for model in pieces["models"]}, {}, {}

    def model(title, about, meshes):
        about = {**about, "name": title, "meshes": [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in meshes]}
        pieces["models"].append(about)
        wrecks.save(run + f"glb/map/large/{title}.glb", meshes)
        for mesh, _, *shape in meshes:
            kept.update({f"{mesh}.{key}": np.array(values) for key, values in zip(arena_far.SHAPE, shape)})
        count[title] = len(meshes), sum(len(m[5]) for m in meshes)
        return about

    names = {}
    for kind in giants.HUSKS:
        old, new = f"LostMech{kind}", f"DryMech{kind}"
        Path(run, f"glb/map/large/Husk{kind}.glb").unlink(missing_ok=True)
        meshes = dead_mech(kind)
        about = model(new, shared[old], meshes)
        names[old], spots[new] = [new], samples(meshes)
        for title, paints in REPAINT.items():
            if title.startswith(new):
                painted = [mesh | {"paint": paints.get(mesh["paint"], mesh["paint"])} for mesh in about["meshes"]]
                pieces["models"].append({**about, "name": title, "meshes": painted})
                names[old].append(title)
                spots[title] = spots[new]
    for old, (make, seconds) in GIANTS.items():
        thing = make()
        meshes = of_wreck(thing, thing.name, 700 + len(old), seconds)
        model(thing.name, {"group": "fixed", **wrecks.describe(thing, GROW)}, meshes)
        names[old], spots[thing.name] = [thing.name], samples(meshes)
    for name_, place in PLACES.items():
        about, old, new = own_place(*place)
        # What stands around stays as dry_dock_own.py left it, with its own tank cars. Two models with one name would be wrong as well: the game
        # clones the first, and that is the shared one with its gray mech.
        if name_ in shared:
            about["small"] = shared[name_]["small"]
        pieces["models"] = [model for model in pieces["models"] if model["name"] != name_]
        model(place[1], about, new)
        pieces["models"][-1]["name"] = name_  # the game picks a place by its name
        pieces["models"][-1]["meshes"] += [{"name": m[0], "paint": m[1], "middle": wrecks.middle(m[2])} for m in old]
    pieces["models"] = [model for model in pieces["models"] if not model["name"].startswith("LostMech")]
    seen = defaultdict(int)
    for place in pieces["fixed"]:
        if place["piece"] in names:
            choice = names[place["piece"]]
            seen[place["piece"]] += 1
            place["piece"] = choice[seen[place["piece"]] % len(choice)]
    pieces["fixed"] = lying(run, pieces["fixed"])
    np.savez_compressed(run + "meshes.npz", **kept)
    with open(run + "pieces.json", "w") as file:
        json.dump(pieces, file, separators=(",", ":"))
    # The ribs of a ship and the torn hull plates (flora.py) lie in low drifts too.
    for title in ("TreeCoral4", "TreeCoral5"):
        shapes = [[kept[f"{mesh['name']}.{key}"] for key in arena_far.SHAPE] for mesh in shared[title]["meshes"]]
        spots[title] = samples([(None, None, *shape) for shape in shapes], 4)
    rise = drifts(run, spots)
    told = ", ".join(f"{k}: {a} meshes, {b} triangles" for k, (a, b) in count.items())
    print(name, f"has its own wrecks in drifts up to {rise.max():.0f} studs high,", told)


if __name__ == "__main__":
    add(sys.argv[1])
