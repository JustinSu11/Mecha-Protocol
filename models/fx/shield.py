"""The two meshes of a shield's bubble: python models/fx/shield.py <new folder>

- ShieldBall: a smooth ball, for Roblox's ForceField material.
- ShieldTile: one tile of its honeycomb, for the Neon material: faint glass with a soft line around it. The game gives it
  its color.

The ball has a radius of 1 stud, and the corners of the tile are 1 stud from its middle. It writes one
.mesh file each, which a local copy of the place can show, and a folder `jobs` for models/kit/plugin.py, which uploads them.
Put the asset IDs into src/shared/FxMeshes.luau.
"""

import json
import os
import struct
import sys

import numpy as np

# How finely each side of the ball is cut.
SMOOTH = 16
# How thick a tile is in its middle, and how solid it is from its corners to its middle. The line fades out on both sides, so
# it never looks hard.
THICK, SOLID = 0.10, [(1, 0), (0.93, 0.8), (0.74, 0.24), (0, 0.07)]

LONG = (1 + 5**0.5) / 2
CORNERS = [
    (-1, LONG, 0), (1, LONG, 0), (-1, -LONG, 0), (1, -LONG, 0), (0, -1, LONG), (0, 1, LONG),
    (0, -1, -LONG), (0, 1, -LONG), (LONG, 0, -1), (LONG, 0, 1), (-LONG, 0, -1), (-LONG, 0, 1),
]  # fmt: skip
SIDES = [
    (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
    (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
]  # fmt: skip


def unit(v):
    return v / np.linalg.norm(v)


CORNERS = [unit(np.array(c, float)) for c in CORNERS]


class Mesh:
    def __init__(self):
        self.points, self.normals, self.colors, self.faces = [], [], [], []

    def flat(self, points, colors=None, way=None):
        """One flat face that looks `way`, or away from the middle."""
        normal = unit(np.cross(points[1] - points[0], points[2] - points[0]))
        way = sum(points) if way is None else way
        colors = colors or [((255, 255, 255), 255)] * len(points)
        if normal @ way < 0:
            points, colors, normal = points[::-1], colors[::-1], -normal
        first = len(self.points)
        for point, color in zip(points, colors):
            self.points.append(point)
            self.normals.append(normal)
            self.colors.append(color)
        self.faces += [(first, first + i, first + i + 1) for i in range(1, len(points) - 1)]


def spots(side, fine):
    """The corners of the small triangles that one side of the ball is cut into, by their two numbers."""
    a, b, c = (CORNERS[i] for i in side)
    return {
        (i, j): unit(a * (fine - i - j) + b * i + c * j) for i in range(fine + 1) for j in range(fine + 1 - i)
    }


def triangles(fine):
    for i in range(fine):
        for j in range(fine - i):
            yield (i, j), (i + 1, j), (i, j + 1)
            if i + j < fine - 1:
                yield (i + 1, j), (i + 1, j + 1), (i, j + 1)


def ball():
    mesh = Mesh()
    for side in SIDES:
        at, number = spots(side, SMOOTH), {}
        for key, point in at.items():
            number[key] = len(mesh.points)
            mesh.points.append(point)
            mesh.normals.append(point)
            mesh.colors.append(((255, 255, 255), 255))
        for a, b, c in triangles(SMOOTH):
            looks_out = np.cross(at[b] - at[a], at[c] - at[a]) @ at[a] > 0
            mesh.faces.append((number[a], number[b], number[c]) if looks_out else (number[a], number[c], number[b]))
    return mesh


def tile():
    """A corner points up, along y, and its front looks along z. Its color only says how solid each spot is."""
    mesh = Mesh()
    turns = np.radians(np.arange(6) * 60 + 90)

    def ring(far, front):
        return [np.array([np.cos(t) * far, np.sin(t) * far, front * (1 - far)]) for t in turns]

    def color(solid):
        return ((255, 255, 255), round(solid * 255))

    for front in (THICK / 2, -THICK / 2):
        look = np.array([0, 0, front])
        for (far, solid), (near, less) in zip(SOLID, SOLID[1:]):
            outer, inner = ring(far, front), ring(near, front)
            for i in range(6):
                j = (i + 1) % 6
                if near == 0:
                    mesh.flat([look, outer[i], outer[j]], [color(less), color(solid), color(solid)], look)
                else:
                    corners = [outer[i], outer[j], inner[j], inner[i]]
                    mesh.flat(corners, [color(solid)] * 2 + [color(less)] * 2, look)
    return mesh


def write_mesh(path, mesh):
    """Roblox's own mesh file, version 2.00."""
    out = b"version 2.00\n" + struct.pack("<HBBII", 12, 40, 12, len(mesh.points), len(mesh.faces))
    for point, normal, (color, solid) in zip(mesh.points, mesh.normals, mesh.colors):
        out += struct.pack("<8f4b4B", *point, *normal, 0, 0, 0, 0, -127, 127, *color, solid)
    for face in mesh.faces:
        out += struct.pack("<3I", *face)
    with open(path, "wb") as f:
        f.write(out)


def listed(rows):
    """The different rows in a list, and for each row its number in that list."""
    numbers = {}
    return [numbers.setdefault(tuple(row), len(numbers)) for row in rows], list(numbers)


def job(name, mesh):
    """What models/kit/studio.luau uploads, as models/kit/studio.py writes it for a part."""
    spots, points = listed((np.array(mesh.points).round(6) + 0.0).tolist())
    ways, normals = listed((np.array(mesh.normals).round(4) + 0.0).tolist())
    looks, colors = listed(mesh.colors)
    corners = [i for face in mesh.faces for i in face]
    return {
        "c": name,
        "v": [x for point in points for x in point],
        "n": [x for normal in normals for x in normal],
        "f": [x for i in corners for x in (spots[i], ways[i])],
        "k": ["%02x%02x%02x" % color for color, _ in colors],
        "ka": [round(solid / 255, 4) for _, solid in colors],
        "kf": [looks[i] for i in corners],
    }


def main():
    folder = sys.argv[1]
    os.makedirs(os.path.join(folder, "jobs"))
    jobs = []
    for name, mesh in {"ShieldBall": ball(), "ShieldTile": tile()}.items():
        points = np.array(mesh.points)
        low, high = points.min(0), points.max(0)
        assert np.allclose(low, -high, atol=1e-6), f"{name} isn't centered"
        write_mesh(os.path.join(folder, f"{name}.mesh"), mesh)
        jobs.append(job(name, mesh))
        print(f"{name}: {len(mesh.faces)} triangles, {(high - low).round(3)} studs")
    for name, content in {"index": ["Fx"], "Fx": {"part": {"name": "Fx", "meshes": jobs}}}.items():
        with open(os.path.join(folder, "jobs", f"{name}.json"), "w") as f:
            json.dump(content, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
