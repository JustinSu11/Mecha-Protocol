"""Closes the gap below the head of the pillar beside the arch in Dry Dock's far view: python3 pillar.py <far.npz> <new far.npz>

Runs after dry_far.py. The simpler rock of the far view lost its neck, so weak phones saw sky there. A ring of eight sides fills
the neck, well inside the real rock, which hides it from close up.
"""

import json
import pathlib
import sys

GIVEN = sys.argv[1:]
sys.argv[1:] = ["dry_dock"]  # some of what make brings in takes the name of the map from here

import make
import numpy as np

import folders  # after make, which knows where it is

HERE = pathlib.Path(__file__).parent
NAME, SCALE = "FarLandmarks", 9
LEVELS = 372, 400, 420, 440, 472  # studs, from the body up into the head
INSIDE = 0.88  # of the way from the middle of the neck to its surface
SIDES = 8


def neck():
    """The real pillar around its neck, in studs of the arena."""
    fixed = json.loads((HERE / "list.json").read_text())["fixed"]
    at = next(place["at"] for place in fixed if place["piece"] == "NeedlesEye")
    meshes = np.load(pathlib.Path(folders.run(make.MAP)) / "meshes.npz")
    parts = [meshes[key] for key in meshes.files if key.startswith("NeedlesEye") and key.endswith(".places")]
    points = np.concatenate(parts) @ np.reshape(at[3:12], (3, 3)).T + at[:3]
    return points[(np.abs(points[:, 0] - 840) < 120) & (np.abs(points[:, 2] - 245) < 120) & (np.abs(points[:, 1] - 425) < 80)]


def ring(points, level):
    near = points[np.abs(points[:, 1] - level) < 9][:, [0, 2]]
    middle = (near.min(0) + near.max(0)) / 2
    away = near - middle
    turn = (np.arctan2(away[:, 1], away[:, 0]) / (2 * np.pi) * SIDES).round().astype(int) % SIDES
    far = np.linalg.norm(away, axis=1)
    size = [np.median(far[turn == k]) * INSIDE for k in range(SIDES)]
    angle = np.arange(SIDES) * 2 * np.pi / SIDES
    return np.stack([middle[0] + size * np.cos(angle), np.full(SIDES, level), middle[1] + size * np.sin(angle)], 1)


def plug():
    points = neck()
    rings = [ring(points, level) for level in LEVELS]
    result = []
    for low, high in zip(rings, rings[1:]):
        for k in range(SIDES):
            j = (k + 1) % SIDES
            result += [(low[k], high[k], high[j]), (low[k], high[j], low[j])]
    return np.array(result)


def main(old, new):
    far = dict(np.load(old))
    places, uvs = far[f"{NAME}.places"], far[f"{NAME}.uvs"]
    corners = plug()
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    # Each new face takes one color, that of the face of the old rock nearest to it.
    known = (places * SCALE)[far[f"{NAME}.triangles"]].mean(1)
    seen = uvs[far[f"{NAME}.triangles"]].mean(1)
    near = [np.argmin(np.linalg.norm(known - face.mean(0), axis=1)) for face in corners]
    first = len(places)
    far[f"{NAME}.places"] = np.concatenate([places, corners.reshape(-1, 3) / SCALE]).astype(places.dtype)
    far[f"{NAME}.normals"] = np.concatenate([far[f"{NAME}.normals"], np.repeat(normals, 3, 0)])
    far[f"{NAME}.uvs"] = np.concatenate([uvs, np.repeat(seen[near], 3, 0)])
    added = np.arange(first, first + len(corners) * 3).reshape(-1, 3)
    far[f"{NAME}.triangles"] = np.concatenate([far[f"{NAME}.triangles"], added])
    np.savez(new, **far)
    print(len(corners), "triangles close the neck")


if __name__ == "__main__":
    main(*GIVEN)
