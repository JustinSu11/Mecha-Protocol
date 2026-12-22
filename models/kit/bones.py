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
