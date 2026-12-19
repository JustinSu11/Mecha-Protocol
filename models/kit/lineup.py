"""Renders parts next to each other without names, for question 7 of the critique:

blender --background --factory-startup --python models/kit/lineup.py -- <seed> <out folder> <part ID or .glb file> ...

Writes <out>/lineup.jpg and <out>/lineup-key.txt. Every part is the same gray, and the seed decides the order. A part that has
no script here can join as a .glb file.
"""

import importlib
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.build import HIGH, WIDE, look_from, pixels, srgb, stage  # noqa: E402

GRAY = "#8d9299"


def load(name):
    if name.endswith(".glb"):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(name))
        return [o for o in bpy.data.objects if o not in before]
    return importlib.import_module(f"parts.{name}").build().finish()[0]


def main():
    seed, out, *names = sys.argv[sys.argv.index("--") + 1 :]
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    random.Random(int(seed)).shuffle(names)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, cam = stage()
    scene.render.resolution_x, scene.render.resolution_y = WIDE // 2, HIGH // 2
    gray = bpy.data.materials.new("gray")
    gray.use_nodes = True
    node = gray.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = srgb(GRAY)
    node.inputs["Metallic"].default_value, node.inputs["Roughness"].default_value = 0.55, 0.48
    w, h = WIDE // 2, HIGH // 2
    page = np.ones((len(names) * h, w * 2, 4), np.float32)
    for row, name in enumerate(names):
        objects = load(name)
        meshes = [o for o in objects if o.type == "MESH"]
        bpy.context.view_layer.update()
        corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        size = [2 * max(abs(c[i]) for c in corners) for i in range(3)]
        for o in meshes:
            o.data.materials.clear()
            o.data.materials.append(gray)
        for column, direction in enumerate(((1.0, 0.95, 0.55), (-1.0, 0.95, 0.35))):
            look_from(cam, direction, size)
            scene.render.filepath = os.path.join(out, f"lineup-{row}-{column}.png")
            bpy.ops.render.render(write_still=True)
            y = (len(names) - 1 - row) * h
            page[y : y + h, column * w : (column + 1) * w] = pixels(scene.render.filepath)
        for o in objects:
            bpy.data.objects.remove(o)
    # Counted from the top, so the picture needs no numbers on it.
    with open(os.path.join(out, "lineup-key.txt"), "w", encoding="utf-8") as key:
        key.writelines(f"Row {row + 1}: {name}\n" for row, name in enumerate(names))
    image = bpy.data.images.new("lineup", w * 2, len(names) * h)
    page[:, :, 3] = 1
    image.pixels.foreach_set(page.ravel())
    image.filepath_raw, image.file_format = os.path.join(out, "lineup.jpg"), "JPEG"
    image.save()


main()
