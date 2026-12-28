"""The edges that the Blueprint look draws on parts: python models/looks/edges.py

Builds every part and writes src/shared/PartEdgesLegs.luau, PartEdgesGuns.luau and PartEdgesOther.luau, because Studio takes at
most 200,000 letters in one script: for each mesh that gets painted, its longest edges that can be seen best from outside. The
game draws each one with a stretched bar, so a new part needs no upload for this. Run it again after a model changes or a part
is added. It takes the names of parts to draw only those, and keeps the lines of all others.
"""

import importlib
import math
import os
import re
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
CHANNELS = ("Primary", "Secondary", "Accent")
# The body's own shapes get their lines from src/shared/Drawing.luau, and these are no parts.
SKIP = ("Cube", "Slope", "Frame", "Corner", "Inner", "Round", "Rod", "Elbow", "Hub", "Cone", "Point", "Pyramid")
SKIP += ("Crate", "Rustbox", "Lockbox")
FILES = ("PartEdgesLegs", "PartEdgesGuns", "PartEdgesOther")
GUNS = ("Cannon", "Flak", "Launcher", "MachineGun", "Mortar", "Railgun", "Scattergun")
# The most edges of one part, the shortest one in studs, and how sharp it has to be.
MOST, SHORTEST, SHARP = 48, 1.1, math.radians(20)
# A curve may be off by this much, and two edges side by side need this much room, both in studs.
BEND, ROOM = 0.2, 0.8
# Numbers are counted in steps of this many studs, and written as two letters each.
STEP, LETTERS, FIRST = 0.05, 90, 35


def runs(edges):
    """Edges joined into runs of points that go on without a corner."""
    beside = {}
    for a, b in edges:
        beside.setdefault(a, []).append(b)
        beside.setdefault(b, []).append(a)
    left = {frozenset(e) for e in edges}

    def onward(before, at):
        way = (at - before).normalized()
        found = [p for p in beside[at] if frozenset((at, p)) in left and way.dot((p - at).normalized()) > 0.8]
        return max(found, key=lambda p: way.dot((p - at).normalized())) if found else None

    while left:
        a, b = tuple(max(left, key=lambda e: ((lambda p, q: (p - q).length)(*e), sorted(map(tuple, e)))))
        left.discard(frozenset((a, b)))
        run = [a, b]
        for _ in range(2):
            while (point := onward(run[-2], run[-1])) is not None:
                left.discard(frozenset((run[-1], point)))
                run.append(point)
            run.reverse()
        yield run


def straightened(points):
    """The run with as few points as it takes to stay within BEND of it."""
    a, b = points[0], points[-1]
    way = b - a

    def off(p):
        share = max(0, min(1, (p - a).dot(way) / way.length_squared)) if way.length > 1e-6 else 0
        return (p - a - way * share).length

    far = max(range(len(points)), key=lambda i: off(points[i]))
    if len(points) < 3 or off(points[far]) <= BEND:
        return [a, b]
    return straightened(points[: far + 1])[:-1] + straightened(points[far:])


def edges_of(name):
    import bpy  # first, it brings the others
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    bpy.ops.wm.read_factory_settings(use_empty=True)
    module = importlib.import_module(f"parts.{name}")
    if hasattr(module, "light") and file_of(name) == "PartEdgesOther":
        # A showpiece has a scene of its own that moves, so it stays without lines. Guns and legs always have some.
        return name, 0, {}
    objects, _ = module.build().finish()
    if hasattr(module, "light"):
        # The model that every mech carries. Some take over the paint that build.py puts on first.
        for made in objects:
            made.data.materials.append(bpy.data.materials.new("Paint"))
            made["channel"] = made["material"] = ""
        objects = module.light(objects)
    points, faces, found = [], [], []
    for made in objects:
        start = len(points)
        points += [made.matrix_world @ v.co for v in made.data.vertices]
        faces += [[start + i for i in p.vertices] for p in made.data.polygons]
    tree = BVHTree.FromPolygons(points, faces)
    around = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z]

    def free(p):
        """From how many ways someone sees a bar here. It is 0.15 studs thick to each side."""
        return sum(tree.ray_cast(p + way * 0.18, way)[0] is None for way in around)

    def seen(p):
        return free(p) >= 4

    def open_part(a, b):
        """The longest stretch of an edge that isn't covered."""
        count = max(2, round((b - a).length / 0.4))
        best, start = (0, 0), None
        for i in range(count + 2):
            if i <= count and seen(a.lerp(b, i / count)):
                start = i if start is None else start
            elif start is not None:
                best, start = max(best, (i - 1 - start, start)), None
        return a.lerp(b, best[1] / count), a.lerp(b, (best[0] + best[1]) / count)

    for made in objects:
        if made.name.split(".")[0] not in CHANNELS:
            continue
        mesh = bmesh.new()
        mesh.from_mesh(made.data)
        mesh.transform(made.matrix_world)
        bmesh.ops.remove_doubles(mesh, verts=mesh.verts[:], dist=0.002)
        low = [min(v.co[i] for v in mesh.verts) for i in range(3)]
        high = [max(v.co[i] for v in mesh.verts) for i in range(3)]
        middle = Vector([(a + b) / 2 for a, b in zip(low, high)])
        sharp = [e for e in mesh.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > SHARP and e.calc_length() > 0.05]
        for run in runs([tuple(v.co.copy().freeze() for v in e.verts) for e in sharp]):
            run = straightened(run)
            whole = sum((b - a).length for a, b in zip(run, run[1:]))
            for a, b in zip(run, run[1:]):
                a, b = open_part(a, b) if (b - a).length >= SHORTEST else (a, a)
                if (b - a).length >= SHORTEST:
                    shown = sum(free(a.lerp(b, share)) for share in (0.1, 0.5, 0.9)) / 3 / len(around)
                    found.append((min(whole, 2 * (b - a).length) * shown, a, b, made.name, middle))
        mesh.free()
    found.sort(key=lambda e: (-round(e[0], 2), tuple(e[1]), tuple(e[2])))
    # The thigh, the shin and the foot of a leg each get as many as fits their size, so none stays bare.
    boxes = {}
    for made in objects:
        piece = made.name.partition(".")[2]
        corners = [made.matrix_world @ v.co for v in made.data.vertices]
        low, high = boxes.get(piece, (corners[0], corners[0]))
        low = Vector([min(low[i], *(c[i] for c in corners)) for i in range(3)])
        high = Vector([max(high[i], *(c[i] for c in corners)) for i in range(3)])
        boxes[piece] = (low, high)
    whole = sum((high - low).length for low, high in boxes.values())
    room = {piece: round(MOST * (high - low).length / whole) for piece, (low, high) in boxes.items()}
    kept = []
    for _, a, b, mesh, middle in found:
        piece = mesh.partition(".")[2]
        if room[piece] == 0:
            continue
        way, spots = (b - a).normalized(), [a.lerp(b, s) for s in (0.15, 0.5, 0.85)]

        def close(p):
            for c, d, *_ in kept:
                other = d - c
                share = max(0, min(1, (p - c).dot(other) / other.length_squared))
                if (p - c - other * share).length < ROOM and abs(way.dot(other.normalized())) > 0.85:
                    return True
            return False

        if sum(map(close, spots)) < 2:
            room[piece] -= 1
            kept.append((a, b, mesh, middle))
    meshes = {}
    for a, b, mesh, middle in kept:
        for p in (a - middle, b - middle):
            # The game's axes.
            for x in (p.x, p.z, -p.y):
                whole = round(x / STEP) + LETTERS * LETTERS // 2
                meshes[mesh] = meshes.get(mesh, "") + "".join(chr(FIRST + n) for n in divmod(whole, LETTERS))
    return name, len(kept), meshes


def main():
    files = sorted(f[:-3] for f in os.listdir(os.path.join(HERE, "parts")) if f.endswith(".py") and f != "__init__.py")
    files = [f for f in files if not f.rstrip("23").endswith(SKIP)]
    made = {name: meshes for file in FILES for name, meshes in read(file).items()} if sys.argv[1:] else {}
    with Pool(maxtasksperchild=8) as pool:
        for name, count, meshes in pool.imap(edges_of, sys.argv[1:] or files):
            print("EDGES", name, count, {mesh: len(text) // 12 for mesh, text in meshes.items()}, flush=True)
            made[name] = meshes
    for file in FILES:
        write(file, [part for part in sorted(made.items()) if file_of(part[0]) == file])


def file_of(name):
    kind = name.rstrip("23")
    return "PartEdgesLegs" if kind.endswith("Leg") else "PartEdgesGuns" if kind.endswith(GUNS) else "PartEdgesOther"


def path_of(file):
    return os.path.join(os.path.dirname(HERE), "src", "shared", f"{file}.luau")


def read(file):
    """The lines that a file has now."""
    made = {}
    for line in open(path_of(file)):
        if part := re.fullmatch(r"\t(\w+) = \{\n", line):
            meshes = made[part[1]] = {}
        elif mesh := re.fullmatch(r'\t\t(?:\["(.+?)"\]|(\w+)) = "(.*)",\n', line):
            meshes[mesh[1] or mesh[2]] = mesh[3].replace("\\\\", "\\")
    return made


def write(file, made):
    lines = [
        "--!strict",
        "-- Made by models/looks/edges.py, don't edit it. The edges that the Blueprint look draws on each mesh of a part.",
        "-- src/shared/Drawing.luau reads them.",
        f"local {file}: {{ [string]: {{ [string]: string }} }} = {{",
    ]
    for name, meshes in made:
        if meshes:
            lines.append(f"\t{name} = {{")
            for mesh in sorted(meshes):
                # No other letter needs escaping.
                text = meshes[mesh].replace("\\", "\\\\")
                key = f'["{mesh}"]' if "." in mesh else mesh
                lines.append(f'\t\t{key} = "{text}",')
            lines.append("\t},")
    lines += ["}", "", f"return {file}", ""]
    with open(path_of(file), "w") as out:
        out.write("\n".join(lines))


if __name__ == "__main__":
    main()
