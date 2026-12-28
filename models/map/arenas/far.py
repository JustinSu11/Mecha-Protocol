"""What a weak phone sees of a map from far away: python3 far.py <map>

Hands the map's own colors, landmark and trees to arena_far.py, which explains how it works. Reads the pictures in tex/ and what
pack.py and pieces.py wrote, adds the list `far` to <map>/pieces.json and puts the meshes and their two pictures into
<map>/far/.
"""

import json
import sys

import folders
import bpy  # noqa: F401  before arena_far, which takes mathutils from it
import numpy as np

import arena_far
import flora
from looks import hexed, seen, usual
from pieces import Tree, landmark, regrouped, stones, trees


class Tinted(Tree):
    """A tree whose groups are the colors of one of its tints."""

    def __init__(self, tree, tint):
        super().__init__(tree.kind, tree.index)
        self.tint = tint

    def objects(self):
        return {hexed(self.tint[role]): things for role, things in super().objects().items()}


def main(name):
    run = folders.run(name)
    with open(run + "pieces.json") as file:
        listed = json.load(file)
    with open(run + "looks.json") as file:
        colors = [seen(material, color) for material, color in json.load(file)["kinds"]]
    kinds = {}
    for tree in trees(name).values():
        for number, tint in enumerate(flora.tints(tree.kind), 1):
            kinds[tree.name, number] = lambda tree=tree, tint=tint: Tinted(tree, tint)
    # The landmark's own stone, in the color that its material shows.
    shows = {}
    for kind, (material, code) in stones(name).items():
        color = seen(material, [int(code[i : i + 2], 16) for i in (1, 3, 5)])
        shows[kind] = "#" + "".join(f"{round(v):02x}" for v in color)

    made = arena_far.build(
        np.load(run + "land.npz"),
        listed["fixed"],
        str(folders.OUT / "tex"),
        run + "far",
        colors,
        lambda: regrouped(landmark(name), shows),
        kinds,
        hexed(usual(name)["stone"]),
    )
    arena_far.save(made, listed, run + "pieces.json", run + "far")


if __name__ == "__main__":
    main(sys.argv[1])
