"""The mesh that keeps far mechs in sight on weak phones: python models/fx/far_box.py <new folder>

FarBox is a cube of 1 stud with a speck in two far corners. Roblox leaves out what is too far away, measured to the box around a
mesh, and the camera is always inside of this one, as with the backdrop of the arena (models/map/arena_far.py). It writes a .mesh
file, which a local copy of the place can show, and a folder `jobs` for models/kit/plugin.py, which uploads it. Put the asset ID
into src/client/FarMechs.luau. The sizes are those of src/shared/FarShape.luau.
"""

import itertools
import json
import os
import sys

import numpy as np

from shield import Mesh, job, write_mesh

CUBE, SPECK = 1, 1020
# How wide a speck is. It grows with the box that the mesh is stretched to, up to a third of a stud on a mech of 330 studs.
TINY = 0.001


def far_box():
    mesh = Mesh()
    for axis, side in itertools.product(range(3), (-1, 1)):
        way = np.zeros(3)
        way[axis] = side
        across, up = np.roll(abs(way), 1), np.roll(abs(way), 2)
        mesh.flat([(way + a * across + b * up) * CUBE / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], way=way)
    for side in (-1, 1):
        corner = np.full(3, side * float(SPECK))
        inward = -side * TINY
        mesh.flat([corner, corner + (inward, 0, 0), corner + (0, inward, 0)])
    return mesh


def main():
    folder = sys.argv[1]
    os.makedirs(os.path.join(folder, "jobs"))
    mesh = far_box()
    points = np.array(mesh.points)
    assert np.allclose(points.min(0), -points.max(0)), "FarBox isn't centered"
    write_mesh(os.path.join(folder, "FarBox.mesh"), mesh)
    print(f"FarBox: {len(mesh.faces)} triangles, {np.ptp(points, axis=0)} studs")
    for name, content in {"index": ["Fx"], "Fx": {"part": {"name": "Fx", "meshes": [job("FarBox", mesh)]}}}.items():
        with open(os.path.join(folder, "jobs", f"{name}.json"), "w") as f:
            json.dump(content, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
