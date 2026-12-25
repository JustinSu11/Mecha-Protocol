"""The usual color of each kind of ground in a map's pictures: python3 -W ignore average.py <map>

A map is judged by its pictures from scene.py, where noise mixes many colors into each kind of ground. Roblox gives each kind a
single color, so it gets the middle one. Reads what land.py and pack.py wrote and prints the map's line for GROUND in looks.py.
"""

import sys

import numpy as np

sys.argv[2:] = ["air"]
import scene  # reads the map's name from the command line
from looks import coded

import arena_export
import bpy
from scipy import ndimage

# What arena_export.py paints: dust and patches, roads and ruts, and rock. The second ground keeps the color from LOOKS.
KINDS = {"ground": (0, 1), "road": (2, 3), "rock": (4,)}
# So many cells of 4 studs from the edge.
INSIDE = 4
# Rock this steep is bare, in degrees.
CLIFF = 62


def main(name):
    scene.terrain()
    thing = bpy.data.objects["ground"]
    # The color alone, without light and haze.
    tree = thing.data.materials[0].node_tree
    painted = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    bare = tree.nodes.new("ShaderNodeEmission")
    tree.links.new(painted.inputs["Base Color"].links[0].from_socket, bare.inputs[0])
    tree.links.new(bare.outputs[0], next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    layer = thing.data.color_attributes.new("average", "FLOAT_COLOR", "CORNER")
    thing.data.color_attributes.active_color = layer
    bpy.context.view_layer.objects.active = thing
    thing.select_set(True)
    render = bpy.context.scene.render
    render.engine, render.bake.target = "CYCLES", "VERTEX_COLORS"
    bpy.context.scene.cycles.samples = 1
    bpy.ops.object.bake(type="EMIT")

    colors = np.empty(len(layer.data) * 4, np.float32)
    layer.data.foreach_get("color", colors)
    colors = colors.reshape(-1, 4, 4)[:, :, :3].mean(1)
    faces = thing.data.polygons
    middles = np.empty(len(faces) * 3, np.float32)
    faces.foreach_get("center", middles)
    column, row = ((middles.reshape(-1, 3)[:, :2].T + arena_export.RADIUS) // arena_export.CELL).astype(int)
    ground = np.load(scene.folders.run(name) + "land.npz")
    corners = arena_export.middles
    second = corners(ground["second"].astype(float)) >= 0.5 if "second" in ground else None
    kinds = arena_export.paint(corners(ground["h"]), corners(ground["slope"]), ground["roads"], second)
    found = []
    for title, these in KINDS.items():
        # Away from its edges, where the next kind mixes in.
        spots = ndimage.binary_erosion(np.isin(kinds, these), iterations=INSIDE)
        if title == "rock":
            spots &= corners(ground["slope"]) > CLIFF  # on the flatter ones lies grass or snow
        here = spots[row, column]
        if here.any():
            color = np.median(colors[here], axis=0) * 2 ** scene.EXPOSURE.get(name, scene.PLAIN)
            found.append(f'{title}="#{"".join(f"{round(coded(v)):02x}" for v in color)}"')
    print(f'    "{name}": dict({", ".join(found)}),')


if __name__ == "__main__":
    main(sys.argv[1])
