"""The three meshes of a shield's bubble: python models/fx/shield.py <new folder>

- ShieldBall: a smooth ball, for Roblox's ForceField material.
- ShieldLines: the lines of the honeycomb on it, as thin strips. Its tiles are those of src/shared/Honeycomb.luau.
- ShieldTile: one tile of glass with a bright edge, for the Neon material. Its colors only say how bright and how solid
  each spot is. The game gives it its color.

All of them fit a bubble with a radius of 1 stud, the tile one with corners 1 stud away. It writes one
.mesh file each, which a local copy of the place can show, and a folder `jobs` for models/kit/plugin.py, which uploads them.
Put the asset IDs into src/shared/FxMeshes.luau.
"""

import json
import os
import struct
import sys

import numpy as np

# The same as FINE in src/shared/Honeycomb.luau, how finely each side of the ball is cut, and how wide a line is, as a
# share of the way from one tile to the next.
FINE, SMOOTH, WIDE = 8, 16, 0.10
# The angle between two corners of a ball made of twenty triangles.
SIDE = 1.10715
# A tile is this thick, its bright edge ends here, and the glass inside it is this bright and this solid at its rim and in
# its middle.
THICK, EDGE, SLOPE = 0.10, 0.86, 0.94
RIM, MIDDLE = ((60, 150, 215), 130), ((18, 52, 120), 70)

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


def lines():
    """A strip between the middles of each two triangles that share a side, seen from outside and from inside."""
    shared = {}
    for side in SIDES:
        at = spots(side, FINE)
        for keys in triangles(FINE):
            corners = [at[key] for key in keys]
            for i in range(3):
                edge = sorted(tuple(c.round(5) + 0.0) for c in (corners[i], corners[(i + 1) % 3]))
                shared.setdefault(tuple(edge), []).append(unit(sum(corners)))
    mesh, half = Mesh(), SIDE / FINE * WIDE / 2
    for one, two in shared.values():
        along, up = unit(two - one), unit(one + two)
        across, longer = unit(np.cross(up, along)) * half, along * half * 0.58
        strip = [one - longer - across, one - longer + across, two + longer + across, two + longer - across]
        mesh.flat(strip, way=up)
        mesh.flat(strip, way=-up)
    return mesh


def tile():
    """A corner points up, along y, and its front looks along z."""
    mesh, white = Mesh(), ((255, 255, 255), 255)
    turns = np.radians(np.arange(6) * 60 + 90)

    def ring(far, high):
        return [np.array([np.cos(t) * far, np.sin(t) * far, high]) for t in turns]

    for front in (THICK / 2, -THICK / 2):
        outer, top, inner = ring(1, 0), ring(SLOPE, front), ring(EDGE, front)
        glass, middle = ring(EDGE, front * 0.7), np.array([0, 0, front * 0.7])
        for i in range(6):
            j, look = (i + 1) % 6, np.array([0, 0, front])
            mesh.flat([outer[i], outer[j], top[j], top[i]], way=look)
            mesh.flat([top[i], top[j], inner[j], inner[i]], [white] * 4, look)
            mesh.flat([middle, glass[i], glass[j]], [MIDDLE, RIM, RIM], look)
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
    for name, mesh in {"ShieldBall": ball(), "ShieldLines": lines(), "ShieldTile": tile()}.items():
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
