"""The pieces of the Blueprint mech look: python models/looks/Blueprint.py <out folder>

Writes <out>/looks/Blueprint.glb with one mesh for each piece, <out>/looks/BlueprintGrid.png with the fine grid for the sides
of the body cubes, and BlueprintBand.png with the light that climbs over them. In LookModels.Blueprint the first picture is a
Texture named Grid, and the second one the texture of a Beam named Band, color 143, 212, 255, LightEmission 1. The colors
of the meshes sit on their points. src/shared/Drawing.luau says where the first ones go on a mech. They are
flat and face +Z in the game, with +Y up and the origin in their middle:
- Line, Thin, Rule: a bar of 10 studs along Z that the game stretches. A Rule belongs to a measurement.
- Digit0 to Digit9, Arrow (its tip is the origin and points to +X), Ring: the measurements.
- Slant: the fine grid for the slanted side of a slope.
The others lie on the ground, seen from above, with the top of the page toward -Z in the game:
- Floor: the empty drawing a mech arrives on. Strip and StripEnd: the paper it folds into, in strips so it can be rolled up.
- Roll: the rolled up paper. Stamp1 and on: SCRAPPED, cut at the edges of the strips.
"""

import math
import os
import struct
import sys
import zlib

import bpy
from mathutils import Matrix, Vector

CELL, SLANT = 10, 10 * math.sqrt(2)
WHITE, PAPER, INK, RED = "#ffffff", "#2763a6", "#a9cbee", "#ff2a1c"
# The sheet is SHEET studs wide and long. The game rolls it up a strip at a time.
SHEET, STRIP = 150, 10
FINE = 2


def linear(color):
    c = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


class Piece:
    """Triangles with a color each, drawn on a page: x is right, y is up, and z comes out of it."""

    def __init__(self):
        self.points, self.faces, self.colors = [], [], []

    def add(self, points, faces, color):
        start = len(self.points)
        self.points += [Vector(p) for p in points]
        self.faces += [tuple(start + i for i in f) for f in faces]
        self.colors += [color] * len(faces)
        return self

    def box(self, x0, y0, x1, y1, color=WHITE, z=0.0):
        return self.add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], color)

    def arc(self, radius, thick, start=0.0, end=math.tau, steps=40, z=0.0):
        points = []
        for i in range(steps + 1):
            a = start + (end - start) * i / steps
            points += [(math.cos(a) * r, math.sin(a) * r, z) for r in (radius - thick / 2, radius + thick / 2)]
        return self.add(points, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(steps)], WHITE)

    def text(self, words, size, color=WHITE, z=0.0):
        """Words with their middle at the origin, `size` studs high."""
        curve = bpy.data.curves.new("Text", "FONT")
        curve.body, curve.size, curve.offset, curve.resolution_u = words, 1, 0.022, 3
        made = bpy.data.objects.new("Text", curve)
        bpy.context.scene.collection.objects.link(made)
        mesh = made.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        low = [min(v.co[i] for v in mesh.vertices) for i in (0, 1)]
        high = [max(v.co[i] for v in mesh.vertices) for i in (0, 1)]
        scale = size / (high[1] - low[1])
        points = [((v.co.x - (low[0] + high[0]) / 2) * scale, (v.co.y - (low[1] + high[1]) / 2) * scale, z) for v in mesh.vertices]
        faces = [tuple(p.vertices) if p.normal.z > 0 else tuple(p.vertices)[::-1] for p in mesh.polygons]
        self.add(points, faces, color)
        bpy.data.objects.remove(made)
        return self

    def turned(self, turn):
        self.points = [turn @ p for p in self.points]
        return self


def bar(wide):
    """Six sides, so that it looks like a drawn line from everywhere."""
    piece = Piece()
    ring = [(math.cos(a) * wide / 2, math.sin(a) * wide / 2) for a in (k * math.tau / 6 for k in range(6))]
    points = [(x, y, z) for z in (-CELL / 2, CELL / 2) for x, y in ring]
    sides = [(k, (k + 1) % 6, (k + 1) % 6 + 6, k + 6) for k in range(6)]
    return piece.add(points, sides + [(5, 4, 3, 2, 1, 0), (6, 7, 8, 9, 10, 11)], WHITE)


def grid(wide, high, fine, thick, color, z=0.0, edges=True):
    piece = Piece()
    for long, other, isUp in ((wide, high, True), (high, wide, False)):
        count = round(long / fine)
        for i in range(0 if edges else 1, count + (1 if edges else 0)):
            at = -long / 2 + long * i / count
            a, b = max(at - thick / 2, -long / 2), min(at + thick / 2, long / 2)
            piece.box(*((a, -other / 2, b, other / 2) if isUp else (-other / 2, a, other / 2, b)), color, z)
    return piece


def border(piece, half, thick, z):
    for a, b, c, d in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)):
        piece.box(a * half - thick / 2, b * half - thick / 2, c * half + thick / 2, d * half + thick / 2, WHITE, z)


def floor():
    piece = grid(SHEET, SHEET, CELL, 0.3, INK, edges=False)
    border(piece, SHEET / 2 - 0.5, 1, 0.02)
    border(piece, SHEET / 2 - 3, 0.5, 0.02)
    return piece


def strip(isEnd):
    """One strip of the paper. The left edge of the sheet is at the left of an end."""
    piece, half = Piece(), SHEET / 2
    piece.box(-STRIP / 2, -half, STRIP / 2, half, PAPER)
    for i in range(1, round(SHEET / CELL)):
        piece.box(-STRIP / 2, -half + i * CELL - 0.15, STRIP / 2, -half + i * CELL + 0.15, INK, 0.05)
    left = -STRIP / 2
    if not isEnd:
        piece.box(left, -half, left + 0.3, half, INK, 0.05)
    for y in (-1, 1):
        for inset, thick in ((0, 1), (2.75, 0.5)):
            a, b = sorted((y * (half - inset), y * (half - inset - thick)))
            piece.box(left + (inset if isEnd else 0), a, STRIP / 2, b, WHITE, 0.1)
    if isEnd:
        piece.box(left, -half, left + 1, half, WHITE, 0.1).box(left + 2.75, -half + 2.75, left + 3.25, half - 2.75, WHITE, 0.1)
    return piece


def roll():
    """Paper wound three times around itself, along y, with a radius of 1."""
    piece, steps, half = Piece(), 60, SHEET / 2
    turns = [(1 - 0.5 * i / steps, 6 * math.pi * i / steps) for i in range(steps + 1)]
    points = [(math.cos(a) * r, y, math.sin(a) * r) for r, a in turns for y in (-half, half)]
    outside = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(steps)]
    piece.add(points, outside, PAPER).add(points, [f[::-1] for f in outside], PAPER)
    for y in (-half + 0.5, half - 0.5):
        rim = [(math.cos(a) * (r + 0.01), y + side, math.sin(a) * (r + 0.01)) for r, a in turns[:21] for side in (-0.5, 0.5)]
        piece.add(rim, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(20)], WHITE)
    return piece


def stamp():
    """SCRAPPED in a frame, a bit crooked, in pieces as wide as the strips."""
    whole = Piece().text("SCRAPPED", 15, RED)
    wide = max(p.x for p in whole.points) + 4
    for half_x, half_y, thick in ((wide, 13, 1.9), (wide - 2.7, 10.4, 0.7)):
        for a, b, c, d in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)):
            t = thick / 2
            whole.box(a * half_x - t, b * half_y - t, c * half_x + t, d * half_y + t, RED)
    whole.turned(Matrix.Rotation(math.radians(8), 3, "Z") @ Matrix.Scale(0.92, 3))
    reach = math.ceil(max(abs(p.x) for p in whole.points) / STRIP)
    import bmesh

    slices = {}
    for i in range(2 * reach):
        middle = (i - reach + 0.5) * STRIP
        mesh = bmesh.new()
        points = [mesh.verts.new(p) for p in whole.points]
        for face in whole.faces:
            mesh.faces.new([points[k] for k in face])
        for x, way in ((middle - STRIP / 2, -1), (middle + STRIP / 2, 1)):
            bmesh.ops.bisect_plane(mesh, geom=mesh.verts[:] + mesh.edges[:] + mesh.faces[:], plane_co=(x, 0, 0), plane_no=(way, 0, 0), clear_outer=True)
        mesh.verts.index_update()
        piece = Piece()
        piece.add([(v.co.x - middle, v.co.y, 0) for v in mesh.verts], [tuple(v.index for v in f.verts) for f in mesh.faces], RED)
        slices[f"Stamp{i + 1}"] = piece
        mesh.free()
    return slices


def ring():
    piece = Piece().arc(4.4, 0.4).arc(3.4, 0.3)
    for i in range(4):
        for a, b in ((0, 1.6), (2.2, 2.7), (3.3, 6.2)):
            cross = Piece().box(a, -0.13, b, 0.13).turned(Matrix.Rotation(i * math.pi / 2, 3, "Z"))
            piece.add(cross.points, cross.faces, WHITE)
    return piece


def build():
    pieces = {"Line": bar(0.55), "Thin": bar(0.3), "Rule": bar(0.3)}
    for digit in range(10):
        pieces[f"Digit{digit}"] = Piece().text(str(digit), 3)
    pieces["Arrow"] = Piece().add([(0, 0, 0), (-2, 0.75, 0), (-2, -0.75, 0)], [(0, 1, 2)], WHITE)
    pieces["Ring"] = ring()
    pieces["Slant"] = grid(CELL, SLANT, FINE, 0.12, INK, edges=False)
    # Those that lie on the ground: the top of the page goes away from the viewer.
    lie = Matrix.Rotation(-math.pi / 2, 3, "X")
    flat = {"Floor": floor(), "Strip": strip(False), "StripEnd": strip(True), "Roll": roll(), **stamp()}
    pieces.update({name: piece.turned(lie) for name, piece in flat.items()})
    return pieces


def mesh_of(name, piece):
    # The game's axes to Blender's, which the export turns back.
    points = [(p.x, -p.z, p.y) for p in piece.points]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], piece.faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for face, color in zip(mesh.polygons, piece.colors):
        for corner in face.loop_indices:
            layer.data[corner].color = linear(color)
    mesh.color_attributes.active_color_index = mesh.color_attributes.render_color_index = 0
    material = bpy.data.materials.get("Ink") or bpy.data.materials.new("Ink")
    material.use_nodes = True
    material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
    mesh.materials.append(material)
    made = bpy.data.objects.new(name, mesh)
    isPaper = name.startswith("Strip") or name == "Roll"
    made["channel"], made["material"] = name, "SmoothPlastic" if isPaper else "Neon"
    bpy.context.scene.collection.objects.link(made)
    return made


def grid_picture(path, size=512):
    """The fine grid of one cube side as a see-through picture. The lines at its edge are left to Line and Thin."""
    step, half = size / (CELL / FINE), 3

    def near(v):
        return abs(v - step * round(v / step)) if 0 < round(v / step) < CELL / FINE else size

    clear = [max(0, min(1, half + 0.5 - near(v + 0.5))) for v in range(size)]
    picture(path, size, (169, 203, 238), lambda x, y: max(clear[x], clear[y]))


def band_picture(path, size=128):
    """The climbing light on a wall: bright in the middle and gone at the upper and lower edge."""

    def bright(y):
        off = abs((y + 0.5) / size * 2 - 1)
        return (0.6 * math.exp(-((off / 0.1) ** 2)) + 0.4 * math.exp(-((off / 0.42) ** 2))) * min(1, (1 - off) * 5)

    picture(path, size, (255, 255, 255), lambda x, y: bright(y))


def picture(path, size, color, solid):
    """A square picture of one color. `solid` says how solid each spot is, from 0 to 1."""
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            rows += bytes((*color, round(255 * solid(x, y))))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    with open(path, "wb") as file:
        header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
        file.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


def main():
    out = os.path.join(os.path.abspath(sys.argv[-1]), "looks")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, piece in build().items():
        made = mesh_of(name, piece)
        triangles = sum(len(p.vertices) - 2 for p in made.data.polygons)
        print("LOOK", name, triangles, "triangles", [round(x, 1) for x in made.dimensions])
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(out, "Blueprint.glb"), export_format="GLB", export_yup=True, export_extras=True, export_vertex_color="ACTIVE"
    )
    grid_picture(os.path.join(out, "BlueprintGrid.png"))
    band_picture(os.path.join(out, "BlueprintBand.png"))


if __name__ == "__main__":
    main()
