"""Builds a part and its sheet: blender --background --factory-startup --python models/kit/build.py -- <part ID> <out folder> [check]

Writes <out>/parts/<ID>.glb, a big picture of each view, and the sheet <out>/<ID>.jpg. Only the sheet belongs in the repo,
in docs/models/. With `check` it skips the pictures. It names every piece that touches nothing: fix those, unless floating is
the idea. Light, camera and paint are the same for every part, so don't change them for one model.
"""

import importlib
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.fine import close_up  # noqa: E402
from kit.grades import LOOKS  # noqa: E402
from kit.kit import ARM, LEG, Part  # noqa: E402
from kit.remake import row  # noqa: E402

VIEWS = {
    "quarter": ((1.0, 0.95, 0.55), False),
    "back": ((1.0, -0.95, 0.45), False),
    "side": ((1, 0, 0), False),
    "left": ((-1.0, 0.95, 0.35), False),
    "front": ((0, 1, 0), False),
    "wire": ((1.0, 0.95, 0.55), True),
}


WIDE, HIGH = 1400, 800
# A mesh with fewer triangles than this keeps them all.
SMALL = 300
# A loose bit smaller than this many studs, such as a rivet, is under two pixels wide from where a player sees another mech.
TINY = 0.6
# The meshes that throw a part's shadow cover this share of its outline together. The others only cost time.
SHADOW = 0.9
# How many pixels a stud is wide at 250 and at 800 studs, on a screen 1080 high with Roblox's usual 70 degree view.
FAR = {distance: 1080 / (2 * distance * math.tan(math.radians(35))) for distance in (250, 800)}


def srgb(code):
    part = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in part] + [1]


def paint(objects, look):
    for o in objects:
        color, material = look[o.name.split(".")[0]]
        m = bpy.data.materials.new(o.name)
        m.use_nodes = True
        node = m.node_tree.nodes["Principled BSDF"]
        node.inputs["Base Color"].default_value = srgb(color)
        node.inputs["Metallic"].default_value = 0.55 if material == "Metal" else 0.0
        node.inputs["Roughness"].default_value = 0.48
        if material == "Neon":
            node.inputs["Emission Color"].default_value = srgb(color)
            node.inputs["Emission Strength"].default_value = 2.2
        o.data.materials.append(m)
        o["channel"], o["material"] = o.name, material


def light(direction, strength, size):
    data = bpy.data.lights.new("sun", "SUN")
    data.energy, data.angle = strength, size
    o = bpy.data.objects.new("sun", data)
    o.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def stage():
    """The light and the camera. They are the same for every picture."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 48, True
    # The graphics card draws the same picture much faster. Without one, the processor does it.
    cards = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL"):
        try:
            cards.compute_device_type = kind
        except TypeError:
            continue
        cards.refresh_devices()
        found = [card for card in cards.devices if card.type == kind]
        if found:
            for card in cards.devices:
                card.use = card.type == kind
            scene.cycles.device = "GPU"
            break
    scene.render.resolution_x, scene.render.resolution_y = WIDE, HIGH
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.36, 0.42, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    scene.world = world
    light((0.7, 0.6, 1), 3.2, 0.1)
    light((0.8, -1, 0.3), 1.2, 0.3)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.type = "ORTHO"
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def look_from(cam, direction, size):
    """Points the camera at the part so that its whole block fits, and returns its right, its up and the width it sees."""
    d = Vector(direction).normalized()
    turn = d.to_track_quat("Z", "Y")
    cam.rotation_euler, cam.location = turn.to_euler(), d * 200
    right, up = turn @ Vector((1, 0, 0)), turn @ Vector((0, 1, 0))
    half = Vector(size) / 2
    wide = 2 * sum(abs(right[i]) * half[i] for i in range(3))
    high = 2 * sum(abs(up[i]) * half[i] for i in range(3))
    cam.data.ortho_scale = max(wide, high * WIDE / HIGH) * 1.08
    return right, up, cam.data.ortho_scale


def render(objects, size, name, out):
    scene, cam = stage()
    text = bpy.data.objects.new("text", bpy.data.curves.new("text", "FONT"))
    white = bpy.data.materials.new("text")
    white.use_nodes = True
    white.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
    white.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1
    text.data.materials.append(white)
    scene.collection.objects.link(text)
    for view, (direction, wire) in VIEWS.items():
        right, up, scale = look_from(cam, direction, size)
        text.data.body, text.data.size = f"{name}  {view}", scale * 0.028
        text.rotation_euler = cam.rotation_euler
        text.location = Vector(direction).normalized() * 100 - right * scale * 0.48 + up * scale * 0.25
        mods = []
        if wire:
            scene.render.engine = "BLENDER_WORKBENCH"
            shading = scene.display.shading
            shading.light, shading.color_type = "FLAT", "SINGLE"
            shading.single_color = (0.9, 0.9, 0.9)
            for o in objects:
                mods.append((o, o.modifiers.new("wire", "WIREFRAME")))
                mods[-1][1].thickness = 0.04
        scene.render.filepath = os.path.join(out, f"{name}-{view}.png")
        bpy.ops.render.render(write_still=True)
        for o, mod in mods:
            o.modifiers.remove(mod)
    text.hide_render = True
    outlines(objects, cam, size, name, out)
    sheet(name, out)


def outlines(objects, cam, size, name, out):
    """The side of the part as a flat black shape, without Detail, as big as it is on a screen."""
    scene = bpy.context.scene
    scene.display.shading.single_color = (0, 0, 0)
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (1, 1, 1)
    scene.render.film_transparent = True
    for o in objects:
        o.hide_render = o.name == "Detail"
    cam.rotation_euler, cam.location = Vector((1, 0, 0)).to_track_quat("Z", "Y").to_euler(), (200, 0, 0)
    for distance, pixels in FAR.items():
        scene.render.resolution_x = round(size[1] * pixels) + 8
        scene.render.resolution_y = round(size[2] * pixels) + 8
        cam.data.ortho_scale = scene.render.resolution_x / pixels
        scene.render.filepath = os.path.join(out, f"{name}-{distance}.png")
        bpy.ops.render.render(write_still=True)


def pixels(path):
    image = bpy.data.images.load(path)
    w, h = image.size
    data = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(h, w, 4)


def sheet(name, out):
    """Puts all views on one picture, with the outlines from 250 and 800 studs below."""
    w, h = WIDE // 2, HIGH // 2
    rows = math.ceil(len(VIEWS) / 2)
    shapes = [pixels(os.path.join(out, f"{name}-{distance}.png")) for distance in FAR]
    foot = max(60, max(len(shape) for shape in shapes) + 20)
    page = np.ones((rows * h + foot, w * 2, 4), np.float32)
    for i, view in enumerate(VIEWS):
        big = pixels(os.path.join(out, f"{name}-{view}.png"))
        small = (big[::2, ::2] + big[1::2, ::2] + big[::2, 1::2] + big[1::2, 1::2]) / 4
        y, x = foot + (rows - 1 - i // 2) * h, (i % 2) * w
        page[y : y + h, x : x + w] = small
    x = 40
    for shape in shapes:
        sh, sw = shape.shape[:2]
        y = (foot - sh) // 2
        page[y : y + sh, x : x + sw, :3] = 1 - shape[:, :, 3:4]
        x += sw + 60
    page[:, :, 3] = 1
    image = bpy.data.images.new("sheet", w * 2, rows * h + foot)
    image.pixels.foreach_set(page.ravel())
    image.filepath_raw, image.file_format = os.path.join(out, f"{name}.jpg"), "JPEG"
    image.save()


def export(out, folder, name):
    os.makedirs(os.path.join(out, folder), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(out, folder, f"{name}.glb"),
        export_format="GLB",
        export_yup=True,
        export_extras=True,
        export_vertex_color="ACTIVE",  # the colors of a mesh, if it has any
    )


def export_both(out, name, objects):
    """An arm, or a weapon with `LEFT = True`, and its mirror image for the left side of a mech."""
    if not Part.is_left:
        export(out, "parts", name)
        if Part.has_text:
            # `main` builds the left one on its own.
            return
    ending = "Full" if name.endswith("Full") else ""
    for last in (False, True):
        for o in objects:
            o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
            o.data.flip_normals()
        if not last:
            export(out, "parts", name.removesuffix(ending) + "Left" + ending)


def without_bits(data):
    """The same mesh without its tiniest loose bits and without what is marked as an ornament. One made of nothing else keeps them.
    What is marked `keep` stays, however small it is, such as the number on a plate."""
    # Only there after bpy, when Blender runs as a Python module.
    import bmesh

    mesh = bmesh.new()
    mesh.from_mesh(data)
    marks = mesh.faces.layers.int.get("ornament")
    extra = [f for f in mesh.faces if marks and f[marks]]
    if len(extra) < len(mesh.faces):
        bmesh.ops.delete(mesh, geom=extra, context="FACES")
    keep = mesh.faces.layers.int.get("keep")
    left, tiny = {v for v in mesh.verts if not (keep and any(f[keep] for f in v.link_faces))}, []
    while left:
        bit, new = set(), [left.pop()]
        while new:
            point = new.pop()
            bit.add(point)
            near = {e.other_vert(point) for e in point.link_edges} & left
            left -= near
            new += near
        if max(max(v.co[i] for v in bit) - min(v.co[i] for v in bit) for i in range(3)) < TINY:
            tiny += bit
    if len(tiny) < len(mesh.verts):
        bmesh.ops.delete(mesh, geom=tiny, context="VERTS")
    made = data.copy()
    mesh.to_mesh(made)
    mesh.free()
    return made


def thinner(objects, limit, rows):
    """Takes the tiniest bits off, then points out of the meshes, until the whole model has about `limit` triangles. Small meshes
    stay as they are. `rows` are the pieces of a belt as in remake.py, which have a plain link of their own."""
    for o in objects:
        # The other meshes still share their data with the whole model.
        o.data = o.data.copy()
        if o.name in rows:
            paint = o.data.materials[0]
            o.data = row(*rows[o.name])
            o.data.materials.append(paint)
    # First of all, or the bars of a painted number would go as tiny bits.
    kept = [(o, aside) for o in objects if o.name not in rows for aside in [set_aside(o)] if aside]
    for o in objects:
        if o.name not in rows:
            o.data = without_bits(o.data)
    limit -= sum(len(p.vertices) - 2 for _, aside in kept for p in aside.data.polygons)
    counts = {o: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objects}
    big = {o: count for o, count in counts.items() if count > SMALL and o.name not in rows}
    share = (limit - sum(counts.values()) + sum(big.values())) / max(1, sum(big.values()))
    for o, count in big.items() if share < 1 else ():
        bpy.context.view_layer.objects.active = o
        own = o.modifiers.new("thinner", "DECIMATE")
        own.ratio = max(share, SMALL / count)
        bpy.ops.object.modifier_apply(modifier=own.name)
        o.data.validate()
        # Flat plates stay flat.
        o.data.set_sharp_from_angle(angle=math.radians(35))
    for o, aside in kept:
        bpy.ops.object.select_all(action="DESELECT")
        aside.select_set(True)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.join()


def set_aside(o):
    """Moves the faces marked `keep` out of a mesh, into an object of their own, so that they are never made coarser."""
    import bmesh

    if "keep" not in o.data.attributes:
        return None
    aside = o.copy()
    aside.data = o.data.copy()
    bpy.context.collection.objects.link(aside)
    for data, wanted in ((o.data, False), (aside.data, True)):
        mesh = bmesh.new()
        mesh.from_mesh(data)
        mark = mesh.faces.layers.int["keep"]
        bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if bool(f[mark]) != wanted], context="FACES")
        mesh.to_mesh(data)
        mesh.free()
    return aside


def outline(o, axis):
    """Which spots of a grid this mesh covers, seen along an axis. Three spots a stud."""
    mesh = o.data
    mesh.calc_loop_triangles()
    points = np.array([v.co for v in mesh.vertices])[np.array([t.vertices for t in mesh.loop_triangles])]
    a, b, c = np.delete(points, axis, 2).transpose(1, 0, 2)
    seen, steps = np.zeros((180, 180), bool), 24
    for i in range(steps + 1):
        for j in range(steps + 1 - i):
            spots = ((a + (b - a) * i / steps + (c - a) * j / steps) * 3 + 90).astype(int).clip(0, 179)
            seen[spots[:, 0], spots[:, 1]] = True
    return seen


def shadows(objects):
    """Picks the few meshes that throw the shadow, for each stiff piece of the part. studio.py passes it on."""
    pieces = {}
    for o in objects:
        name = o.name.split(".")[-1]
        pieces.setdefault(name if name in (*LEG, *ARM) else "", []).append(o)
    for piece in pieces.values():
        seen = {o: np.stack([outline(o, axis) for axis in range(3)]) for o in piece}
        whole, have = np.any(list(seen.values()), axis=0), np.zeros((3, 180, 180), bool)
        for o in piece:
            o["shadow"] = False
        while have.sum() < SHADOW * whole.sum():
            most = max(piece, key=lambda o: (seen[o] & ~have).sum())
            most["shadow"] = True
            have |= seen[most]


def main():
    name, out = sys.argv[sys.argv.index("--") + 1 :][:2]
    build(name, os.path.abspath(out))
    if Part.has_text and has_left(name):
        Part.is_left = True
        build(name, os.path.abspath(out))


def has_left(name):
    return name.endswith("Fist") or getattr(importlib.import_module(f"parts.{name}"), "LEFT", False)


def build(name, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    module = importlib.import_module(f"parts.{name}")
    part = module.build()
    for far in (False, True):
        loose = part.loose(far)
        if loose:
            print("KIT loose pieces", "without Detail:" if far else "in full:", loose)
    objects, removed = part.finish()
    look = LOOKS[module.GRADE]
    if hasattr(module, "COLORS"):
        # A part with a theme of its own brings its own starting colors: Primary, Secondary, Accent, Hardware and Detail.
        channels = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
        look = {**look, **{channel: (color, "Metal") for channel, color in zip(channels, module.COLORS, strict=True)}}
    if hasattr(part, "paints"):
        # A remade part has more colors than channels. Its points say which color goes where, so its paint is worked out from them.
        look = {**look, **{channel: (color, "Metal") for channel, color in part.paints.items()}}
    for channel, material in getattr(module, "MATERIALS", {}).items():
        look = {**look, channel: (look[channel][0], material)}
    if hasattr(module, "GLOW"):
        look = {**look, "Glow": (module.GLOW, "Neon")}
    paint(objects, look)
    # How far one can see through the meshes of a channel, from 0 to 1.
    for o in objects:
        clear = getattr(module, "CLEAR", {}).get(o.name.split(".")[0])
        if clear:
            o["clear"] = clear
    for o in objects:
        # A part can say how much of a channel's paint is left at each point, so that heat fades out or snow lies on top. It gets the point and which way the surface faces.
        shades = getattr(module, "SHADES", {})
        shade = shades.get(o.name) or shades.get(o.name.split(".")[0])
        if shade:
            layer = o.data.color_attributes.get("Color") or o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
            for corner in o.data.loops:
                v = o.data.vertices[corner.vertex_index]
                much = shade(v.co, v.normal)
                layer.data[corner.index].color = (*(much if isinstance(much, tuple) else (much,) * 3), 1)
    low = [min(v.co[i] for o in objects for v in o.data.vertices) for i in range(3)]
    high = [max(v.co[i] for o in objects for v in o.data.vertices) for i in range(3)]
    counts = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objects}
    print("KIT", name, "triangles", sum(counts.values()), counts, "hidden removed", removed)
    print("KIT size", part.size, "low", [round(x, 2) for x in low], "high", [round(x, 2) for x in high])
    # How far a part may stand past each side of its block, for the few where a person approved it.
    past = getattr(module, "STICKS_OUT", (0, 0, 0))
    for i in range(3):
        if low[i] < -part.size[i] / 2 - past[i] - 0.01 or high[i] > part.size[i] / 2 + past[i] + 0.01:
            print("KIT FAIL: leaves its block on axis", "XYZ"[i])
    if hasattr(module, "light"):
        # A showpiece: this is the one with bones, which the game only shows up close. Every mech carries the light one.
        export(out, "parts", f"{name}Full")
        objects = module.light(objects)
        counts = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objects}
        print("KIT", name, "light", sum(counts.values()), counts)
    whole = [o.data for o in objects]
    if hasattr(module, "PLAIN") or hasattr(module, "light"):
        shadows(objects)
    if hasattr(module, "PLAIN"):
        # Every mech carries this one, so a crowd has to stay cheap. The whole model is the one for close up.
        thinner(objects, module.PLAIN, getattr(part, "rows", {}))
        counts = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objects}
        print("KIT", name, "plain", sum(counts.values()), counts)
    save = export_both if has_left(name) else lambda out, name, _objects: export(out, "parts", name)
    save(out, name, objects)
    for o, data in zip(objects, whole, strict=True):
        o.data = data
    if hasattr(module, "PLAIN") and list(LOOKS).index(module.GRADE) < 6:
        # Tiers 1 to 6 have no effects, so the game never shows a second model of them.
        pass
    elif hasattr(module, "PLAIN") or hasattr(module, "FINE"):
        # What each channel looks like close up: its shade, how many triangles it may have, and whether every facet shows.
        for o in objects:
            shades = getattr(module, "FINE", {})
            fine = shades.get(o.name) or shades.get(o.name.split(".")[0])
            if fine:
                close_up(o, *fine)
        counts = {o.name: len(o.data.polygons) for o in objects}
        print("KIT", name, "full", sum(counts.values()), counts)
        save(out, f"{name}Full", objects)
    if "check" not in sys.argv:
        render(objects, part.size, name, out)
    for effect, make in getattr(module, "EFFECTS", {}).items():
        # A model of its own that the game moves around next to the part.
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        objects = make()
        for o in objects:
            o.vertex_groups.clear()
            o.name = o.data.name = o.name.split(".")[0]
        paint(objects, look)
        print("KIT effect", effect, {o.name: len(o.data.polygons) for o in objects})
        export(out, "effects", effect)


if __name__ == "__main__":
    main()
