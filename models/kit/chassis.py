"""D128. Recessed, interchangeable face plates on a continuous 10-stud cell."""
import math

import bmesh
from mathutils import Matrix, Vector
from kit.kit import Part

COLORS = ("#617485", "#afac9d", "#a95731", "#29323b", "#e2a34f")
# Bottom and top, each starting at front left. Vertex 8 is the peak.
POINTS = [Vector((x, y, z)) for z in (-5, 5) for x, y in ((-5, 5), (5, 5), (5, -5), (-5, -5))]
POINTS.append(Vector((0, 0, 5)))
FACES = {
    "Cube": ("0123", "0451", "1562", "2673", "3740", "4765"),
    "Slope": ("0123", "162", "2673", "370", "0761"),
    "Corner": ("0123", "162", "263", "061", "036"),
    "InnerCorner": ("0123", "051", "1562", "2673", "370", "065", "076"),
    "Pyramid": ("0123", "081", "182", "283", "380"),
}


class Cell(Part):
    """Trim the buried backs of pressed panels without relaxing the kit's area guard."""

    def trim_hidden(self):
        removed = super().trim_hidden()
        for channel, face in self.backs:
            if face.is_valid:
                removed += len(face.verts) - 2
                bmesh.ops.delete(self.mesh[channel], geom=[face], context="FACES")
        return removed


def build_cell(shape):
    part = Cell("Junk" + shape, (10, 10, 10))
    part.backs = []
    bm = part.mesh["Hardware"]
    outer = {i: bm.verts.new(POINTS[int(i)]) for i in sorted(set("".join(FACES[shape])))}
    panels = []
    for face in FACES[shape]:
        corners = [outer[i] for i in face]
        vs = [v.co.copy() for v in corners]
        middle = sum(vs, Vector()) / len(vs)
        normal = (vs[1] - vs[0]).cross(vs[2] - vs[0]).normalized()
        if normal.dot(middle - Vector((0, 0, -4))) < 0:
            normal.negate()
            corners.reverse()
            vs.reverse()
        square = len(vs) == 4 and max(map(abs, normal)) > 0.999
        inner = [bm.verts.new(middle.lerp(v, 0.955) - normal * 0.06) for v in vs]
        for i, vertex in enumerate(corners):
            bm.faces.new((corners[i - 1], vertex, inner[i], inner[i - 1]))
        bm.faces.new(inner)
        panels.append((vs, middle, normal, square))
    for index, panel in enumerate(panels):
        with part.group("Face " + str(index + 1)):
            face_plate(part, *panel)
    return part


def face_plate(part, vs, middle, normal, square):
    def rim(scale, depth, clip=0.08):
        return [middle.lerp(v.lerp(vs[(i + step) % len(vs)], clip), scale) - normal * depth
                for i, v in enumerate(vs) for step in (-1, 1)]

    def press(channel, *rings):
        part.loft(channel, Matrix.Identity(4), rings)
        faces = part.mesh[channel].faces
        faces.ensure_lookup_table()
        part.backs.append((channel, faces[-2]))
        # The steel top cap sits completely inside the blue-gray plate.
        if channel == "Secondary":
            part.backs.append((channel, faces[-1]))

    press("Secondary", rim(0.94, 0.065), rim(0.94, 0.048), rim(0.90, 0.035))
    press("Primary", rim(0.90, 0.041), rim(0.90, 0.024))
    if square:
        u = (vs[1] - vs[0]).normalized()
        v = normal.cross(u)
        for corner in vs:
            at = middle.lerp(corner, 0.71)
            def hexagon(radius, depth):
                return [at + radius * (u * math.cos(i * math.pi / 3) + v * math.sin(i * math.pi / 3))
                        - normal * depth for i in range(6)]
            press("Detail", hexagon(0.54, 0.027), hexagon(0.35, 0.0))
    else:
        press("Hardware", rim(0.62, 0.03, 0.12), rim(0.62, 0.017, 0.12))
        press("Accent", rim(0.55, 0.022, 0.12), rim(0.55, 0.010, 0.12), rim(0.45, 0.0, 0.12))
