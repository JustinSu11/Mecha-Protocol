"""The free chassis shapes and rods. They stand next to plain cubes, which the game draws as bare metal blocks, so each shape is one
clean mesh in the same gray. Every shape fills a 10-stud cell and is highest at its back right. A curve follows a quarter circle, so
two shapes side by side always meet: docs/models/shapes.md says where each one is solid."""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from kit.kit import Part

GRAY = ("#828287", "#828287", "#828287", "#33363a", "#828287")
R = 5.0
BASE = Vector((R, -R, -R))  # the corner every shape grows from: back, right and bottom
FAR = Vector((-R, R, R))  # the corner across from it
STEPS = 12  # flat pieces in a quarter circle


def _object(build):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("shape")
    bm.to_mesh(mesh)
    bm.free()
    made = bpy.data.objects.new("shape", mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


def _cell():
    return _object(lambda bm: bmesh.ops.create_cube(bm, size=2 * R))


def _ball(middle, radius):
    """A ball whose rings line up with the sides of the cell."""
    around = Matrix.Translation(middle)
    return _object(lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=4 * STEPS, v_segments=2 * STEPS, radius=radius, matrix=around))


def _cone():
    """Its tip is above the base corner, and its foot reaches the two sides across."""
    around = Matrix.Translation(BASE + Vector((0, 0, R)))
    return _object(lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=4 * STEPS, radius1=2 * R, radius2=0, depth=2 * R, matrix=around))


def _roller(middle):
    """A round bar that lies from left to right."""
    turned = Matrix.Translation(middle) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    return _object(lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=4 * STEPS, radius1=2 * R, radius2=2 * R, depth=4 * R, matrix=turned))


def _corner(at):
    """A pyramid with three square edges of a cell's length that meet at one corner of the cell."""

    def build(bm):
        tip = bm.verts.new(at)
        ends = [bm.verts.new([(-at[k] if k == i else at[k]) for k in range(3)]) for i in range(3)]
        for a, b, c in ((tip, ends[0], ends[1]), (tip, ends[1], ends[2]), (tip, ends[2], ends[0]), ends):
            bm.faces.new((a, b, c))

    return _object(build)


def _over(*tops):
    """A straight-sided shape from the cell's floor up to these points."""

    def build(bm):
        floor = [(x, y, -R) for x in (-R, R) for y in (-R, R)]
        points = [bm.verts.new(at) for at in floor + list(tops)]
        bmesh.ops.convex_hull(bm, input=points)

    return _object(build)


def _combined(first, second, how):
    cut = first.modifiers.new("cut", "BOOLEAN")
    cut.object, cut.operation, cut.solver = second, how, "EXACT"
    return bpy.data.meshes.new_from_object(first.evaluated_get(bpy.context.evaluated_depsgraph_get()))


SHAPES = {
    "Slope": lambda: _over((-R, -R, R), (R, -R, R)).data,
    "Corner": lambda: _over((R, -R, R)).data,
    "InnerCorner": lambda: _combined(_over((-R, -R, R), (R, -R, R)), _over((R, -R, R), (R, R, R)), "UNION"),
    "Pyramid": lambda: _over((0, 0, R)).data,
    "Point": lambda: _combined(_cell(), _corner(BASE), "INTERSECT"),
    "CutCorner": lambda: _combined(_cell(), _corner(FAR), "DIFFERENCE"),
    "RoundSlope": lambda: _combined(_cell(), _roller((0, -R, -R)), "INTERSECT"),
    "RoundCorner": lambda: _combined(_cell(), _ball(BASE, 2 * R), "INTERSECT"),
    "RoundInner": lambda: _combined(_cell(), _ball(BASE, 2 * R * math.sqrt(2)), "INTERSECT"),
    "HollowSlope": lambda: _combined(_cell(), _roller((0, R, R)), "DIFFERENCE"),
    "HollowCorner": lambda: _combined(_cell(), _ball(FAR, 2 * R * math.sqrt(2)), "DIFFERENCE"),
    "HollowInner": lambda: _combined(_cell(), _ball(FAR, 2 * R), "DIFFERENCE"),
    "Cone": lambda: _combined(_cell(), _cone(), "INTERSECT"),
}


def shape(name):
    before = set(bpy.data.objects)
    part = Part("Junk" + name, (2 * R,) * 3)
    part.keeps = 0
    bm = part.mesh["Primary"]
    bm.from_mesh(SHAPES[name]())
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.01)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
    for made in set(bpy.data.objects) - before:
        bpy.data.objects.remove(made)
    return part


COLLAR = [(0, 1.7), (0.15, 2.0), (0.8, 2.0), (1, 1.45)]


def rod(name, cells):
    """A round bar with a dark collar at each end, where it holds."""
    part = Part("Junk" + name, (4, 4, 10 * cells))
    end = 5.0 * cells
    part.turned("Primary", (0, 0, 0.9 - end), (0, 0, end - 0.9), [(0, 1.2), (1, 1.2)], 12)
    for way in (1, -1):
        part.turned("Hardware", (0, 0, way * end), (0, 0, way * (end - 1.2)), COLLAR, 12)
    return part


def elbow():
    part = Part("JunkRodElbow", (2 * R,) * 3)
    turn = [math.pi / 2 * i / 2 for i in range(3)]
    path = [Vector((0, -4.1 + 4.1 * math.cos(a), -4.1 + 4.1 * math.sin(a))) for a in turn]
    part.horn("Primary", path, [1.2], 12)
    part.turned("Hardware", (0, 0, -R), (0, 0, 1.2 - R), COLLAR, 12)
    part.turned("Hardware", (0, -R, 0), (0, 1.2 - R, 0), COLLAR, 12)
    return part


def hub():
    part = Part("JunkRodHub", (2 * R,) * 3)
    part.ball("Primary", (0, 0, 0), 2.6, 16)
    for axis in range(3):
        for way in (1, -1):
            out = Vector([way if i == axis else 0 for i in range(3)])
            part.turned("Primary", out, out * 4.1, [(0, 1.2), (1, 1.2)], 12)
            part.turned("Hardware", out * R, out * (R - 1.2), COLLAR, 12)
    return part
