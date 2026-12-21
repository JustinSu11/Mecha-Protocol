"""Builds the crates and their review pictures: blender --background --factory-startup --python models/kit/case.py -- <out folder> [check]

Every crate is a script in models/parts with a body and a lid that moves when it opens. This writes for each one
<out>/crates/<Name>.glb, with its origin at the bottom middle, and <out>/crates/<Name>Lid.glb, with its origin at its hinge.
Without `check` it also renders all crates closed and open in one camera, each crate alone on a clear background, which is
the picture of it that the shop and the rewards show, and each crate open from its side, to see that the lid clears.
"""

import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit.build import look_from, paint, stage  # noqa: E402

CRATES = ("Rustbox", "Lockbox", "WardenCrate", "DoomsdayCrate", "ContrabandCrate", "KingpinCrate")
# Lower than the parts' quarter view, so that light shows under a handle. Danny's agent asked for this in D80.
QUARTER = (0.75, 1.6, 0.42)
SPACING = 16


def colors(look):
    """A crate's own colors: Primary, Secondary, Accent and Glow come from its script, the rest is the kit's dark hardware."""
    dark = "#191f26"
    return {
        "Primary": (look[0], "Metal"),
        "Secondary": (look[1], "Metal"),
        "Accent": (look[2], "Metal"),
        "Glow": (look[3], "Neon"),
        "Hardware": (dark, "Metal"),
        "Detail": (dark, "Metal"),
    }


def opened(module):
    """Where the lid is when the crate is open, as a change of its position."""
    kind, *how = module.OPEN
    if kind == "turn":
        point, axis, degrees = how
        point = Vector(point)
        return Matrix.Translation(point) @ Matrix.Rotation(math.radians(degrees), 4, Vector(axis)) @ Matrix.Translation(-point)
    return Matrix.Translation(Vector(how[0]))


def make(module, name, prefix):
    objects, removed = getattr(module, prefix)().finish()
    paint(objects, colors(module.LOOK))
    for o in objects:
        o.name = f"{name}{'Lid' if prefix == 'lid' else ''}.{o['channel']}"
    return objects, removed


def export(objects, path, shift):
    """Writes objects with `shift` moved to the origin, and leaves them where they were."""
    for o in objects:
        o.data.transform(Matrix.Translation(-Vector(shift)))
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
        # The checker and the game read the channel from the mesh's name.
        o.data.name = o["channel"]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_extras=True, use_selection=True)
    for o in objects:
        o.data.transform(Matrix.Translation(Vector(shift)))


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    out = os.path.abspath(args[0])
    os.makedirs(os.path.join(out, "crates"), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = []
    for n, name in enumerate(CRATES):
        module = importlib.import_module(f"parts.{name}")
        body, removed = make(module, name, "body")
        lid, lid_removed = make(module, name, "lid")
        everything = body + lid
        low = [min(v.co[i] for o in everything for v in o.data.vertices) for i in range(3)]
        high = [max(v.co[i] for o in everything for v in o.data.vertices) for i in range(3)]
        tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in everything}
        print("CASE", name, "triangles", sum(tris.values()), tris, "hidden removed", removed + lid_removed)
        print("CASE size", module.SIZE, "low", [round(x, 2) for x in low], "high", [round(x, 2) for x in high])
        for i in range(3):
            if low[i] < -module.SIZE[i] / 2 - 0.01 or high[i] > module.SIZE[i] / 2 + 0.01:
                print("CASE FAIL:", name, "leaves its block on axis", "XYZ"[i])
        bottom = (0, 0, -module.SIZE[2] / 2)
        # The files are named by the crate's ID in the game, which the model checker knows: Warden, not WardenCrate.
        crate = name.removesuffix("Crate")
        export(body, os.path.join(out, "crates", f"{crate}.glb"), bottom)
        hinge = module.OPEN[1] if module.OPEN[0] == "turn" else bottom
        export(lid, os.path.join(out, "crates", f"{crate}Lid.glb"), hinge)
        built.append((name, module, body, lid, n))
    if "check" in args:
        return
    scene, cam = stage()
    scene.render.film_transparent = True
    # Alone: the picture of each crate, closed, for the shop and the rewards.
    for name, module, body, lid, _ in built:
        others = [o for other in built if other[0] != name for o in other[2] + other[3]]
        for o in others:
            o.hide_render = True
        size = Vector(module.SIZE) * 1.04
        look_from(cam, QUARTER, size)
        cam.location += Vector((0, 0, 0))
        scene.render.resolution_x, scene.render.resolution_y = 720, 480
        scene.render.filepath = os.path.join(out, f"{name}-closed.png")
        bpy.ops.render.render(write_still=True)
        for name2, module2, body2, lid2, _ in built:
            for o in body2 + lid2:
                o.hide_render = False
    # All of them in a row, closed and then open, in one camera.
    for name, module, body, lid, n in built:
        for o in body + lid:
            o.matrix_world = Matrix.Translation(((n - 2.5) * SPACING, 0, 0))
    row = Vector((SPACING * len(built), 12, 12))
    look_from(cam, QUARTER, row)
    scene.render.resolution_x, scene.render.resolution_y = 2400, 700
    scene.render.filepath = os.path.join(out, "crates-closed.png")
    bpy.ops.render.render(write_still=True)
    for name, module, body, lid, n in built:
        for o in lid:
            o.matrix_world = Matrix.Translation(((n - 2.5) * SPACING, 0, 0)) @ opened(module)
    scene.render.filepath = os.path.join(out, "crates-open.png")
    bpy.ops.render.render(write_still=True)
    # Each one open from its right side, alone.
    for name, module, body, lid, n in built:
        for other in built:
            for o in other[2] + other[3]:
                o.hide_render = other[0] != name
        look_from(cam, (1, 0, 0.12), Vector(module.SIZE) * 1.9)
        cam.location += Matrix.Translation(((n - 2.5) * SPACING, 0, 0)).translation
        scene.render.resolution_x, scene.render.resolution_y = 720, 480
        scene.render.filepath = os.path.join(out, f"{name}-open-side.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
