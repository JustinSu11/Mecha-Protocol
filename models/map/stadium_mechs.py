"""Renders the mechs that stadium_screens.py puts on the big screens: python3 stadium_mechs.py <folder>

Justin asked for real mechs of the game, no stand-ins. Each file in screen_mechs/ is one of the mechs of the loading screens:
where every part of it sits, by the building rules of the game (problems is empty). The part models are built from
models/parts with the kit, and the body blocks get the patterns of kit/surfaces.py. It needs bpy, numpy and Pillow.

Writes <folder>/<name>.png with a see-through background, and <name>.json: where its barrels end in the picture, so that
muzzle flashes sit on them. What is in <folder> already is kept, so take it out after a mech or a part changed.
"""

import json
import math
import os
import subprocess
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "kit")
# For each mech: the side it is seen from in degrees (0 is its front), and how high the camera is, in its own size.
VIEWS = {"hero": (28, -0.12), "crab": (-30, 0.22), "tank": (38, 0.1), "flyer": (-40, -0.2)}
SURFACE = {"": "Medium", "Heavy": "Heavy", "Light": "Light", "Compact": "Compact"}
BARE = {"Medium": (161, 167, 175), "Heavy": (101, 107, 115), "Light": (217, 221, 225), "Compact": (115, 156, 162)}
# The game's y is up and Blender's z is.
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
FACES = [
    ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    ((0, 0, 1), (1, 0, 0), (0, 1, 0)),
    ((0, 0, -1), (1, 0, 0), (0, 1, 0)),
]


def lin(rgb):
    return [(v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in rgb] + [1]


def layout(name):
    with open(os.path.join(HERE, "screen_mechs", f"{name}.json")) as file:
        return json.load(file)


def build_parts(out):
    """The .glb of every part that the mechs carry, built by the kit. Cubes are made here."""
    ids = {p["id"] for name in VIEWS for p in layout(name)["parts"]} - {"JunkCube"}
    for part in sorted(ids):
        if not os.path.exists(os.path.join(out, "parts", f"{part}.glb")):
            print("building", part, flush=True)
            build = [sys.executable, os.path.join(KIT, "build.py"), "--", part, out, "check"]
            subprocess.run(build, check=True, stdout=subprocess.DEVNULL)
    if not os.path.exists(os.path.join(out, "surfaces", "Medium_color.png")):
        subprocess.run([sys.executable, os.path.join(KIT, "surfaces.py"), os.path.join(out, "surfaces")], check=True)


def block_mat(out, mats, kind, rgb):
    """A body block: the pattern of its kind on metal, times its paint, as a MaterialVariant does it."""
    key = (kind, tuple(rgb))
    if key not in mats:
        m = mats[key] = bpy.data.materials.new(f"block {kind}")
        m.use_nodes = True
        t = m.node_tree
        b = t.nodes["Principled BSDF"]
        pictures = []
        for channel, space in (("color", "sRGB"), ("normal", "Non-Color")):
            node = t.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(os.path.join(out, "surfaces", f"{kind}_{channel}.png"), check_existing=True)
            node.image.colorspace_settings.name = space
            pictures.append(node)
        mix = t.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        t.links.new(pictures[0].outputs[0], mix.inputs[6])
        mix.inputs[7].default_value = lin(rgb)
        t.links.new(mix.outputs[2], b.inputs["Base Color"])
        bump = t.nodes.new("ShaderNodeNormalMap")
        bump.inputs[0].default_value = 0.8
        t.links.new(pictures[1].outputs[0], bump.inputs[1])
        t.links.new(bump.outputs[0], b.inputs["Normal"])
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 0.25, 0.45
    return mats[key]


def paint(mesh, rgb):
    """A copy of a part's mesh with the player's color in place of the material's own."""
    mesh = mesh.copy()
    m = mesh.materials[0].copy()
    mesh.materials.clear()
    mesh.materials.append(m)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    color = b.inputs["Base Color"]
    if color.is_linked:
        for i in color.links[0].from_node.inputs:
            if i.type == "RGBA" and not i.is_linked:
                i.default_value = lin(rgb)
    else:
        color.default_value = lin(rgb)
    if b.inputs["Emission Strength"].default_value > 0:
        b.inputs["Emission Color"].default_value = lin(rgb)
    return mesh


def box_map(mesh):
    """The pattern has one tile for each cell of the grid, 10 studs."""
    uv = mesh.uv_layers.new(name="UVMap")
    for f in mesh.polygons:
        n = [abs(v) for v in f.normal]
        k = n.index(max(n))
        for li in f.loop_indices:
            x, y, z = mesh.vertices[mesh.loops[li].vertex_index].co
            a, b = (y, z) if k == 0 else (x, z) if k == 1 else (x, y)
            uv.data[li].uv = (a / 10, b / 10)


def glb(raw, out, name):
    """[(mesh name, mesh, matrix)] of one part model."""
    if name not in raw:
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(out, "parts", f"{name}.glb"))
        bpy.context.view_layer.update()
        new = [o for o in bpy.data.objects if o not in old]
        raw[name] = [(o.name, o.data, o.matrix_world.copy()) for o in new if o.type == "MESH"]
        for o in new:
            bpy.data.objects.remove(o)
    return raw[name]


def add(mesh, name, matrix=None):
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    if matrix:
        o.matrix_world = matrix
    return o


def put(out, d):
    """Puts a mech into the scene and returns where its barrels end."""
    raw, mats, barrels = {}, {}, []

    def look(p):
        kind = SURFACE[p["id"].split("Junk")[0]]
        return kind, tuple(p["coat"][0] or BARE[kind])

    cubes = {tuple(round((v - 5) / 10) for v in p["p"]): p for p in d["parts"] if p["id"].endswith("JunkCube")}
    groups = {}
    for (x, y, z), p in cubes.items():
        verts, faces = groups.setdefault(look(p), ([], []))
        for n, a, b in FACES:
            if (x + n[0], y + n[1], z + n[2]) in cubes:
                continue
            mid = [(v + 0.5) * 10 + k * 5 for v, k in zip((x, y, z), n)]
            corners = [[mid[k] + (sa * a[k] + sb * b[k]) * 5 for k in range(3)] for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            v0, v1, v2 = (Vector(q) for q in corners[:3])
            if (v1 - v0).cross(v2 - v1).dot(Vector(n)) < 0:  # turn it to face out of the block
                corners.reverse()
            i = len(verts)
            verts.extend((q[0], -q[2], q[1]) for q in corners)
            faces.append((i, i + 1, i + 2, i + 3))
    for (kind, rgb), (verts, faces) in groups.items():
        mesh = bpy.data.meshes.new("cubes")
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(block_mat(out, mats, kind, rgb))
        box_map(mesh)
        add(mesh, "cubes")
    for p in d["parts"]:
        if p in cubes.values():
            continue
        rot = Matrix([[p["r"][k], p["u"][k], p["b"][k], p["p"][k]] for k in range(3)] + [[0, 0, 0, 1]])
        world = C @ rot @ C.inverted()
        if p["kind"] == "Structure":
            for _, mesh, local in glb(raw, out, "Junk" + p["id"].split("Junk")[1]):
                q = mesh.copy()
                q.transform(world @ local)
                q.materials.clear()
                q.materials.append(block_mat(out, mats, *look(p)))
                for u in list(q.uv_layers):
                    q.uv_layers.remove(u)
                box_map(q)
                add(q, p["id"])
            continue
        base = p["id"] + ("Left" if p["roll"] == 180 and p["mirrored"] else "")
        if not os.path.exists(os.path.join(out, "parts", f"{base}.glb")):
            base = p["id"]
        full = base + "Full" if os.path.exists(os.path.join(out, "parts", f"{base}Full.glb")) else base
        spin = Matrix.Rotation(math.radians(-p["roll"]), 4, "Y")  # about the barrel: +y here is the part's front
        air = 0
        if p["settles"]:
            air = max(0, min((spin @ local @ v.co).x for _, mesh, local in glb(raw, out, base) for v in mesh.vertices) + p["size"][0] / 2)
        place = world @ Matrix.Translation((-air, 0, 0)) @ spin
        front = []
        for name, mesh, local in glb(raw, out, full):
            channel = {"Primary": 0, "Secondary": 1, "Accent": 2, "Glow": 3}.get(name.split(".")[0])
            rgb = p["coat"][channel] if channel is not None else None
            add(paint(mesh, rgb) if rgb else mesh, p["id"], place @ local)
            front.extend(place @ local @ v.co for v in mesh.vertices)
        if p["kind"] == "Weapon":
            tip = max((v for v in front), key=lambda v: v.y)
            mouth = [v for v in front if v.y > tip.y - 0.6]
            barrels.append(sum(mouth, Vector()) / len(mouth))
    return barrels


def render(out, name, size=(1500, 1500), samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    d = layout(name)
    barrels = put(out, d)
    low, high = d["low"], d["high"]
    mid = Vector(((low[0] + high[0]) / 2, -(low[2] + high[2]) / 2, (low[1] + high[1]) / 2))
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs[0].default_value, background.inputs[1].default_value = (0.55, 0.68, 0.95, 1), 0.9
    scene.world = world
    # The sun of a show: a warm key from the front, and two hard rims from behind that draw the outline.
    for energy, color, towards in (
        (3.6, (1, 0.95, 0.86), (-0.4, 0.75, 0.6)),
        (5, (0.6, 0.85, 1), (0.9, -0.5, 0.35)),
        (4, (1, 0.6, 0.3), (-0.9, -0.5, 0.2)),
    ):
        light = bpy.data.lights.new("s", "SUN")
        light.energy, light.color, light.angle = energy, color, 0.05
        o = add(light, "s")
        o.rotation_euler = Vector(towards).to_track_quat("Z", "Y").to_euler()
    camera = add(bpy.data.cameras.new("c"), "c")
    scene.camera = camera
    camera.data.angle, camera.data.clip_end = math.radians(28), 20000
    azimuth, rise = VIEWS[name]
    a = math.radians(azimuth)
    far = max(h - l for h, l in zip(high, low)) * 3
    camera.location = mid + Vector((math.sin(a), math.cos(a), rise)) * far
    camera.rotation_euler = (mid - camera.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(c) for o in scene.objects if o.type == "MESH" for c in o.bound_box]
    camera.location, _ = camera.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [v for c in corners for v in c])
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = samples, True, 3
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = os.path.join(out, f"{name}.png")
    bpy.context.view_layer.update()
    ends = [world_to_camera_view(scene, camera, v) for v in barrels]
    with open(os.path.join(out, f"{name}.json"), "w") as file:
        json.dump([[p.x, 1 - p.y] for p in ends], file)
    bpy.ops.render.render(write_still=True)


def main(out, names=tuple(VIEWS)):
    out = os.path.abspath(out)
    missing = [n for n in names if not os.path.exists(os.path.join(out, f"{n}.png"))]
    if missing:
        build_parts(out)
    for name in missing:
        render(out, name)


if __name__ == "__main__":
    main(sys.argv[1])
