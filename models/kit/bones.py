"""Bones for the few showpiece parts that may have them (SHOWPIECES in .lune/meshBudget.luau). Every other part is stiff.

A bone is a name and a place. It isn't turned, and it has no parent, so what it does in the game is a move and a turn about
its own place. `Root` never moves."""

import math

import bmesh
import bpy
import numpy as np

from kit.kit import CREASE

ROOT = "Root"


def color(mesh, colors):
    """Gives each point of a mesh its color."""
    corners = np.zeros(len(mesh.loops), int)
    mesh.loops.foreach_get("vertex_index", corners)
    layer = mesh.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    layer.data.foreach_set("color", np.column_stack([np.asarray(colors)[corners], np.ones(len(corners))]).ravel())


def object_from(channel, points, faces, bones, weights, names, colors=None):
    """A mesh in this channel. bones and weights have up to four entries for each point, names says what each bone is called, and
    colors is how much of the paint is left at each point, if it isn't all."""
    mesh = bpy.data.meshes.new(channel)
    mesh.from_pydata([tuple(p) for p in points], [], [tuple(int(i) for i in f) for f in faces])
    mesh.validate()  # reducing a surface can leave the same triangle twice
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < CREASE
    bm.to_mesh(mesh)
    bm.free()
    color(mesh, np.ones((len(points), 3)) if colors is None else colors)
    made = bpy.data.objects.new(channel, mesh)
    bpy.context.scene.collection.objects.link(made)
    groups = {}
    for point, (own, much) in enumerate(zip(bones, weights)):
        total = {}
        for bone, weight in zip(own, much):
            if weight > 0.01:
                total[names[bone]] = total.get(names[bone], 0) + float(weight)
        for name, weight in total.items():
            group = groups.get(name) or made.vertex_groups.new(name=name)
            groups[name] = group
            group.add([point], weight / sum(total.values()), "REPLACE")
    return made


def join(objects):
    """Joins the objects of each channel into one. What has no bone yet hangs on Root."""
    channels = {}
    for o in objects:
        if not o.vertex_groups:
            o.vertex_groups.new(name=ROOT).add(range(len(o.data.vertices)), 1, "REPLACE")
        channels.setdefault(o.data.name.split(".")[0], []).append(o)
    out = []
    for channel, group in channels.items():
        with bpy.context.temp_override(active_object=group[0], object=group[0], selected_objects=group, selected_editable_objects=group):
            bpy.ops.object.join()
        group[0].name = channel
        out.append(group[0])
    return out


def rig(objects, places):
    """Hangs the objects on bones at these places, given in Blender's axes."""
    data = bpy.data.armatures.new("Bones")
    holder = bpy.data.objects.new("Bones", data)
    bpy.context.scene.collection.objects.link(holder)
    bpy.context.view_layer.objects.active = holder
    bpy.ops.object.mode_set(mode="EDIT")
    for name, at in {ROOT: (0, 0, 0), **places}.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail, bone.roll = at, (at[0], at[1], at[2] + 0.5), math.pi
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in objects:
        o.parent = holder
        o.modifiers.new("Bones", "ARMATURE").object = holder


def lighten(objects, triangles, smallest=None):
    """The same model at rest without its bones, for everywhere but up close. triangles is the most for each channel (0 leaves
    it out), and smallest leaves out the loose pieces of a channel with fewer triangles than that. What hangs on Root stays the foot, and
    the rest gets the mark `scene`, so that the game can turn it (src/shared/Upright.luau)."""
    made = []
    for o in objects:
        channel = o.name
        if not triangles[channel]:
            continue
        o.modifiers.clear()
        o.parent = None
        root = o.vertex_groups.find(ROOT)
        on_foot = [any(g.group == root and g.weight > 0.5 for g in v.groups) for v in o.data.vertices]
        for is_foot in (True, False):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[v for v, foot in zip(bm.verts, on_foot) if foot != is_foot], context="VERTS")
            # Faces with shades of their own don't share their points.
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
            if not is_foot and smallest and channel in smallest:
                left = set(bm.verts)
                while left:
                    piece, todo = set(), [left.pop()]
                    while todo:
                        v = todo.pop()
                        piece.add(v)
                        near = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in left]
                        left.difference_update(near)
                        todo += near
                    if len({f for v in piece for f in v.link_faces}) < smallest[channel]:
                        bmesh.ops.delete(bm, geom=list(piece), context="VERTS")
            if not bm.faces:
                bm.free()
                continue
            mesh = bpy.data.meshes.new(channel)
            bm.to_mesh(mesh)
            bm.free()
            if mesh.color_attributes:
                # Only the active colors get exported.
                mesh.color_attributes.active_color_index = mesh.color_attributes.render_color_index = 0
            for material in o.data.materials:
                mesh.materials.append(material)
            new = bpy.data.objects.new(channel, mesh)
            bpy.context.scene.collection.objects.link(new)
            for key in o.keys():
                new[key] = o[key]
            count = sum(len(p.vertices) - 2 for p in mesh.polygons)
            if not is_foot:
                new["scene"] = 1
                if count > triangles[channel]:
                    less = new.modifiers.new("Less", "DECIMATE")
                    less.ratio = triangles[channel] / count
                    with bpy.context.temp_override(active_object=new, object=new):
                        bpy.ops.object.modifier_apply(modifier=less.name)
            new.data.validate()
            made.append(new)
    for o in objects:
        bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.type == "ARMATURE"]:
        bpy.data.objects.remove(o)
    # The channel comes first, then which piece of it this is.
    for o in made:
        o.name = f"{o.name.split('.')[0]}{'.Scene' if o.get('scene') else ''}"
    return made
