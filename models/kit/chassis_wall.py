"""Blender check for D128. Run from the repository root with -- <output folder>."""
import math
import os
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.build import paint, stage
from kit.chassis import build_cell, COLORS, FACES

bpy.ops.wm.read_factory_settings(use_empty=True)
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(out, exist_ok=True)
channels = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
materials = {k: (color, "Metal") for k, color in zip(channels, COLORS)}
templates = {}
# Paired black masks at 16 samples per stud, front and right, with and without fasteners.
import numpy as np
masks = np.ones((860, 688, 4), dtype=np.float32)
for row, shape in enumerate(FACES):
    cell = build_cell(shape)
    objects, _ = cell.finish()
    paint(objects, materials)
    templates[shape] = objects
    # Probe the actual mesh, including channel boundaries. Y in the kit points forward.
    points, faces, far_faces = [], [], []
    for o in objects:
        o.hide_render = True
        base = len(points)
        points.extend(v.co.copy() for v in o.data.vertices)
        surface = [tuple(base + i for i in f.vertices) for f in o.data.polygons]
        faces.extend(surface)
        if not o.name.endswith("Detail"):
            far_faces.extend(surface)
    tree = BVHTree.FromPolygons(points, faces)
    far_tree = BVHTree.FromPolygons(points, far_faces)
    for view in (0, 1):
        for i in range(160):
            for j in range(160):
                x, h = (i + 0.375) / 16 - 5, (j + 0.625) / 16 - 5
                ray = ((-x, 7, h), (0, -1, 0)) if view == 0 else ((7, x, h), (-1, 0, 0))
                near = tree.ray_cast(*ray)[0] is not None
                far = far_tree.ray_cast(*ray)[0] is not None
                assert near == far, (shape, view, i, j)
                for level, visible in enumerate((near, far)):
                    if visible:
                        masks[(4 - row) * 172 + j + 6, (view * 2 + level) * 172 + i + 6, :3] = 0
    for i in range(40):
        for j in range(40):
            x, z = -4.91 + i * 0.25, -4.88 + j * 0.25
            high = {"Cube": 5, "Slope": z, "Corner": min(x, z), "InnerCorner": max(x, z),
                    "Pyramid": 5 - 2 * max(abs(x), abs(z))}[shape]
            hit = tree.ray_cast((x, -z, 7), (0, 0, -1))[0]
            assert hit is not None and high - 0.15 < hit.z < high + 0.002, (shape, x, z, high, hit)
    print("HULL", shape, "1600 heights passed")


sheet = bpy.data.images.new("profiles", width=688, height=860)
sheet.pixels.foreach_set(masks.ravel())
sheet.filepath_raw = os.path.join(out, "outlines.png")
sheet.file_format = "PNG"
sheet.save()


def place(name, x, z, angle=0):
    for o in templates[name]:
        copy = o.copy()
        copy.location = (x, 0, z)
        copy.rotation_euler.z = math.radians(angle)
        copy.hide_render = False
        bpy.context.scene.collection.objects.link(copy)


for column in range(6):
    x = (column - 2.5) * 10
    for row in range(6):
        place("Cube", x, row * 10 - 30)
    cap = ("Corner", "InnerCorner", "Slope", "Slope", "InnerCorner", "Corner")[column]
    place(cap, x, 30, -90 if column >= 4 else 0)
for i, shape in enumerate(FACES):
    place(shape, 52, 28 - 14 * i)
scene, camera = stage()
camera.data.type = "PERSP"
camera.data.sensor_fit = "VERTICAL"
camera.data.angle_y = math.radians(70)
camera.data.clip_end = 600
scene.render.resolution_x, scene.render.resolution_y = 1080, 1080
for distance in (100, 250):
    view = Vector((-0.27, 1, 0.28)).normalized()
    camera.location = Vector((12, 0, 0)) + view * distance
    camera.rotation_euler = view.to_track_quat("Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, f"wall-{distance}.jpg")
    scene.render.image_settings.file_format = "JPEG"
    bpy.ops.render.render(write_still=True)
