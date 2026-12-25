"""The eight pilots that sit in the rigs of bots: the shared prison outfit, a number and one headpiece each.

    python pilots.py <out folder> <folder with the body meshes> [Name ...]

Writes <Name>.glb for each pilot, with the R15 body as `Body.<BodyPart>` to look at and the new pieces as `<BodyPart>.<Piece>`, and
pieces.json, which says where each piece sits on its body part. Points are where the pilot stands: the middle of the HumanoidRootPart is
0, x is the pilot's right, y is up, and the face looks to -z. Sizes are in studs.

A piece is one mesh in one color, welded to one body part, so nothing crosses a joint. The colors on its points only make that color
darker, where it is dirty or lies deep. So a mesh with two tones, such as a dark boot with light mud on it, has the color of the light one.
An arm or a leg gets its pieces as a C, because the inner side has no room.

What is worn touches the body: its edges go 0.03 to 0.08 studs into it, so that no light shows. Its faces stay 0.02 or more away from it."""

import json
import math
import os
import random
import struct
import sys

import bpy  # isort: skip  (it has to come first: it brings bmesh and mathutils)
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

TAU = math.tau
MOST_MESHES, MOST_TRIANGLES = 14, 6000

# The body, as today's looks wear it: the public mesh, its middle and its size.
BODY = {
    "UpperTorso": ("7430071038", (0, 0.2, 0), (1.943, 1.698, 1.004)),
    "LowerTorso": ("7430071109", (0, -0.8, 0), (1.991, 0.401, 1.004)),
    "LeftUpperArm": ("7430071044", (-1.5, 0.369, 0), (1.001, 1.242, 1.002)),
    "RightUpperArm": ("7430071041", (1.5, 0.369, 0), (1.001, 1.242, 1.002)),
    "LeftLowerArm": ("7430071005", (-1.5, -0.224, 0), (1.001, 1.118, 1.002)),
    "RightLowerArm": ("7430071013", (1.5, -0.224, 0), (1.001, 1.118, 1.002)),
    "LeftHand": ("7430070991", (-1.5, -0.85, 0), (0.984, 0.316, 1.028)),
    "RightHand": ("7430070997", (1.5, -0.85, 0), (0.984, 0.316, 1.028)),
    "LeftUpperLeg": ("7430071065", (-0.5, -1.421, 0), (0.993, 1.363, 0.973)),
    "RightUpperLeg": ("7430071119", (0.5, -1.421, 0), (0.993, 1.363, 0.973)),
    "LeftLowerLeg": ("7430071049", (-0.5, -2.201, 0), (0.993, 1.301, 0.973)),
    "RightLowerLeg": ("7430071105", (0.5, -2.201, 0), (0.993, 1.301, 0.973)),
    "LeftFoot": ("7430071039", (-0.5, -2.85, 0), (1.009, 0.312, 1.001)),
    "RightFoot": ("7430071082", (0.5, -2.85, 0), (1.009, 0.312, 1.001)),
    # Its mesh is not public. This is a box of the right size with a guessed rounding.
    "Head": (None, (0, 1.586, 0), (1.159, 1.182, 1.161)),
}
HEAD_ROUND = 0.36

BOOT, SOLE, GLOVE, DARK, PLATE, STEEL, TAG = "#3B3029", "#6B5F50", "#4A3D33", "#1F2024", "#D6CBB0", "#7E8489", "#3E434A"
# Dried mud, and how much of its color is left on the leather of the boot.
MUD, LEATHER = "#66533F", 0.34
# suit, legs, trim, skin, hands, number
PILOTS = {
    "Echo": ("#9F835A", "#826C4D", "#6F5C3F", "#75432D", "#75432D", "282"),
    "Relay": ("#606C40", "#565C3B", "#434C2D", "#F1C598", "#F1C598", "159"),
    "Silt": ("#B2842D", "#8F6D2D", "#7D5C1F", "#E8AF7E", GLOVE, "730"),
    "Switch": ("#903931", "#773830", "#652822", "#CA895A", "#CA895A", "610"),
    "Frost": ("#387670", "#3A635C", "#27534E", "#E2A888", GLOVE, "040"),
    "Loom": ("#385F8B", "#3A536F", "#274261", "#AC6C41", GLOVE, "977"),
    "Jinx": ("#6A4E8B", "#5D476F", "#4A3761", "#98613E", "#98613E", "013"),
    "Arc": ("#7C8184", "#696A6A", "#575A5C", "#74462E", GLOVE, "546"),
}


def linear(code):
    parts = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def between(x, table):
    """Reads a line through the points (x, y) of a table."""
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[-1][1]


# ---------------------------------------------------------------- shapes


class Piece:
    """One mesh of the game: `part` is the body part that it is welded to."""

    def __init__(self, part, name, color, smooth=52):
        self.part, self.name, self.color, self.smooth = part, name, color, smooth
        self.points, self.faces, self.tints, self.cuts, self.solid = [], [], [], [], None

    def add(self, points, faces, shade=1.0, hidden=(), tints=None):
        """Adds a closed shape. `shade` is how much of the color is left, for all of it or by face as {index: shade}, and
        `tints` says the same for each point. `hidden` faces only close the shape, so that inside and outside are clear, and are taken out at the end."""
        start = len(self.points)
        self.points += [tuple(p) for p in points]
        self.tints += list(tints) if tints else [1.0] * len(points)
        for i, f in enumerate(faces):
            s = shade.get(i, 1.0) if isinstance(shade, dict) else shade
            self.faces.append((tuple(start + k for k in f), s, i in hidden))

    # A path is a list of (point, side, out). A section is a list of (along side, along out), all the way around.
    def sweep(self, path, section, shade=1.0, closed=False, hide=(), caps=(1, 1), deep=None, tint=None):
        rings, count = [], None
        for i, (p, side, out) in enumerate(path):
            points = section(i) if callable(section) else section
            count = len(points)
            rings.append([Vector(p) + Vector(side) * a + Vector(out) * b for a, b in points])
        faces, shades, hidden = [], {}, set()
        spans = len(rings) if closed else len(rings) - 1
        for i in range(spans):
            for j in range(count):
                k, m = (i + 1) % len(rings), (j + 1) % count
                if j in hide:
                    hidden.add(len(faces))
                s = deep(i, j) if deep else 1.0
                shades[len(faces)] = s * shade
                faces.append((i * count + j, i * count + m, k * count + m, k * count + j))
        if not closed:
            for end, wanted in ((0, caps[0]), (len(rings) - 1, caps[1])):
                if not wanted:
                    hidden.add(len(faces))
                shades[len(faces)] = shade
                faces.append(tuple(end * count + j for j in range(count)))
        self.add([p for r in rings for p in r], faces, shades, hidden, [tint(i, j) for i in range(len(rings)) for j in range(count)] if tint else None)

    def stack(self, at, levels, outline, holes=(), shade=1.0, back=False, shades=None, lid=None, tight=1.0, tint=None):
        """Builds up a flat shape: `outline` runs around it counterclockwise with the shape on its left, holes run the other way.
        Each level is (how far the edge moves in, height). `at` puts (u, v, height) in place. `shades` has one number for each step
        and one for the lid. `lid` names the faces of the lid, where it has folds, `tight` is how much of the inset a hole gets, and
        `tint` darkens the points by where they are, (u, v)."""
        points, faces, tone, hidden, tints = [], [], {}, set(), []
        loops = [list(outline)] + [list(h) for h in holes]
        steps = shades or [shade] * len(levels)
        starts = []
        for inset, height in levels:
            row = []
            for loop in loops:
                row.append(len(points))
                flat = moved_in(loop, inset if loop is loops[0] else inset * tight)
                points += [at(u, v, height) for u, v in flat]
                tints += [tint(u, v) if tint else 1.0 for u, v in flat]
            starts.append(row)
        for step in range(len(levels) - 1):
            for n, loop in enumerate(loops):
                a, b, m = starts[step][n], starts[step + 1][n], len(loop)
                for i in range(m):
                    j = (i + 1) % m
                    tone[len(faces)] = steps[step]
                    faces.append((a + i, a + j, b + j, b + i))
        for level, wanted in ((len(levels) - 1, True), (0, back)):
            flat = [[Vector((u, v, 0)) for u, v in moved_in(loop, levels[level][0] * (tight if n else 1))] for n, loop in enumerate(loops)]
            index = [starts[level][n] + i for n, loop in enumerate(loops) for i in range(len(loop))]
            for tri in lid or tessellate_polygon(flat):
                if not wanted:
                    hidden.add(len(faces))
                tone[len(faces)] = steps[-1] if wanted else shade
                faces.append(tuple(index[i] for i in tri))
        self.add(points, faces, tone, hidden, tints)

    def turn(self, at, profile, count, shade=1.0, bottom=False, shades=None, wide=None, spin=0.0):
        """A round piece: `profile` is a list of (radius, height). `wide` may change the radius by the number of the side."""
        points, faces, tone, hidden = [], [], {}, set()
        tip = profile[-1][1] if profile[-1][0] == 0 else None
        profile = profile[:-1] if tip is not None else profile
        for r, h in profile:
            for i in range(count):
                a, k = TAU * (i + spin) / count, wide(i) if wide else 1
                points.append(at(math.cos(a) * r * k, math.sin(a) * r * k, h))
        for s in range(len(profile) - 1):
            for i in range(count):
                j = (i + 1) % count
                tone[len(faces)] = shades[s] if shades else shade
                faces.append((s * count + i, s * count + j, (s + 1) * count + j, (s + 1) * count + i))
        if not bottom:
            hidden.add(len(faces))
        tone[len(faces)] = shade
        faces.append(tuple(range(count)))
        end, last = shades[-1] if shades else shade, (len(profile) - 1) * count
        if tip is None:
            tone[len(faces)] = end
            faces.append(tuple(last + i for i in range(count)))
        else:
            points.append(at(0, 0, tip))
            for i in range(count):
                tone[len(faces)] = end
                faces.append((last + i, last + (i + 1) % count, len(points) - 1))
        self.add(points, faces, tone, hidden)

    def tube(self, points, thick, sides=6, shade=1.0, closed=False, round_ends=True):
        """A bent bar or hose through the points. `thick` is its width, or one width for each point."""
        pts = [Vector(p) for p in points]
        n = len(pts)
        widths = list(thick) if isinstance(thick, (list, tuple)) else [thick] * n
        ways = []
        for i in range(n):
            a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(0, i - 1)], pts[min(n - 1, i + 1)])
            ways.append((b - a).normalized())
        side = ways[0].orthogonal().normalized()
        path = []
        for i in range(n):
            side = (side - ways[i] * side.dot(ways[i])).normalized()
            path.append((pts[i], side, ways[i].cross(side)))
        if round_ends and not closed:
            for end, way in ((0, -1), (-1, 1)):
                p, s, o = path[end]
                w = widths[end]
                tip = (p + ways[end] * way * w * 0.28, s, o)
                if end == 0:
                    path.insert(0, tip)
                    widths.insert(0, w * 0.5)
                else:
                    path.append(tip)
                    widths.append(w * 0.5)
        self.sweep(path, lambda i: [(math.cos(TAU * k / sides) * widths[i] / 2, math.sin(TAU * k / sides) * widths[i] / 2) for k in range(sides)], shade, closed)

    def skin(self, rings, shade=None, lid=0.0, tint=None, lined=False):
        """A shell from its inner lower edge over the outside to the top: `rings` all have the same number of points. `lid` is how much
        higher its middle is than the last ring. With `lined` the first ring gets a flat, dark cover, so nobody sees through the hat from below."""
        count = len(rings[0])
        faces, tone = [], {}
        for i in range(len(rings) - 1):
            for j in range(count):
                k = (j + 1) % count
                tone[len(faces)] = shade(i, j) if shade else 1.0
                faces.append((i * count + j, i * count + k, (i + 1) * count + k, (i + 1) * count + j))
        hidden = set() if lined else {len(faces)}
        tone[len(faces)] = 0.35
        faces.append(tuple(range(count)))
        points, top = [p for r in rings for p in r], (len(rings) - 1) * count
        middle = sum((Vector(p) for p in rings[-1]), Vector()) / count
        points.append(middle + Vector((0, lid, 0)))
        for j in range(count):
            tone[len(faces)] = shade(len(rings) - 1, j) if shade else 1.0
            faces.append((top + j, top + (j + 1) % count, len(points) - 1))
        self.add(points, faces, tone, hidden, [tint(i, j) for i in range(len(rings)) for j in range(count)] + [1.0] if tint else None)

    def sheet(self, rows, thick, shade=1.0, back=0.6, deep=None, tint=None, open_top=False):
        """A piece of cloth: `rows` are lists of (point, way out), from the top down. `thick` is how thick it is, or a function of (row, column)."""
        n, m = len(rows), len(rows[0])
        much = thick if callable(thick) else lambda i, j: thick
        points = [Vector(p) for r in rows for p, _ in r]
        points += [Vector(p) - Vector(o).normalized() * much(i, j) for i, r in enumerate(rows) for j, (p, o) in enumerate(r)]
        faces, tone, hidden = [], {}, set()
        for i in range(n - 1):
            for j in range(m - 1):
                a = i * m + j
                tone[len(faces)] = shade * (deep(i, j) if deep else 1)
                faces.append((a, a + 1, a + m + 1, a + m))
                tone[len(faces)] = shade * back
                faces.append(tuple(n * m + k for k in (a, a + m, a + m + 1, a + 1)))
        rim = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
        for k, (i, j) in enumerate(rim):
            a, b = rim[(k + 1) % len(rim)]
            if open_top and i == a == 0:
                hidden.add(len(faces))
            tone[len(faces)] = shade * 0.85
            faces.append((i * m + j, a * m + b, n * m + a * m + b, n * m + i * m + j))
        shades = [tint(i, j) for i in range(n) for j in range(m)] if tint else [1.0] * (n * m)
        self.add(points, faces, tone, hidden, shades * 2)

    def cut(self, knife):
        """Cuts a groove into everything that the piece has so far."""
        self.solid = self.solid or len(self.faces)
        self.cuts.append(knife)

    def tree(self):
        """What the piece looks like so far, to lay other pieces on it."""
        return BVHTree.FromPolygons([Vector(p) for p in self.points], [f for f, _, hidden in self.faces if not hidden])

    def _raw(self, first=0, last=None):
        made = bmesh.new()
        shade, gone = made.faces.layers.float.new("shade"), made.faces.layers.int.new("gone")
        tint = made.verts.layers.float.new("tint")
        points = []
        for p, t in zip(self.points, self.tints):
            points.append(made.verts.new(blender(p)))
            points[-1][tint] = t
        for f, s, hidden in self.faces[first:last]:
            face = made.faces.new([points[i] for i in f])
            face[shade], face[gone], face.smooth = s, int(hidden), True
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        return made

    def _smooth(self, made):
        """Remembers the shading of the uncut shape: gives back a function from a point and its face to the way out there."""
        solid = made.copy()
        gone = solid.faces.layers.int["gone"]
        bmesh.ops.delete(solid, geom=[f for f in solid.faces if f[gone]], context="FACES")
        bmesh.ops.triangulate(solid, faces=solid.faces)
        mesh = bpy.data.meshes.new("whole")
        solid.to_mesh(mesh)
        solid.free()
        mesh.set_sharp_from_angle(angle=math.radians(self.smooth))
        ways = [[mesh.corner_normals[i].vector.copy() for i in p.loop_indices] for p in mesh.polygons]
        points = [[mesh.vertices[i].co.copy() for i in p.vertices] for p in mesh.polygons]
        tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])

        def way(p, normal):
            for near, n, i, far in sorted(tree.find_nearest_range(p, 0.008), key=lambda q: q[3]):
                if n.dot(normal) > 0.985:
                    a, b, c = points[i]
                    whole = (b - a).cross(c - a).length
                    if whole < 1e-9:
                        continue
                    u, v, w = ((c - b).cross(near - b).length / whole, (a - c).cross(near - c).length / whole, (b - a).cross(near - a).length / whole)
                    return (ways[i][0] * u + ways[i][1] * v + ways[i][2] * w).normalized()
            return None

        return way

    def finish(self):
        # Only the shapes that were there before the first cut get cut.
        made = self._raw(0, self.solid)
        if self.cuts:
            bmesh.ops.triangulate(made, faces=[f for f in made.faces if len(f.verts) < 8])
        smooth = self._smooth(made) if self.cuts else None
        for knife in self.cuts:
            # Grooves: a knife is a Piece of its own, and what it leaves gets its shade.
            whole = []
            for bm in (made, knife._raw()):
                mesh = bpy.data.meshes.new("cut")
                bm.to_mesh(mesh)
                bm.free()
                whole.append(bpy.data.objects.new("cut", mesh))
                bpy.context.scene.collection.objects.link(whole[-1])
            cut = whole[0].modifiers.new("Cut", "BOOLEAN")
            cut.object, cut.operation, cut.solver = whole[1], "DIFFERENCE", "EXACT"
            bpy.context.view_layer.objects.active = whole[0]
            bpy.ops.object.modifier_apply(modifier="Cut")
            made = bmesh.new()
            made.from_mesh(whole[0].data)
            for o in whole:
                bpy.data.objects.remove(o)
            bmesh.ops.dissolve_degenerate(made, dist=0.004, edges=made.edges)
        if self.cuts:
            rest = bpy.data.meshes.new("rest")
            others = self._raw(self.solid)
            others.to_mesh(rest)
            others.free()
            made.from_mesh(rest)
        shade, gone = made.faces.layers.float["shade"], made.faces.layers.int["gone"]
        tint = made.verts.layers.float["tint"]
        bmesh.ops.delete(made, geom=[f for f in made.faces if f[gone]], context="FACES")
        bmesh.ops.triangulate(made, faces=made.faces)
        bmesh.ops.delete(made, geom=[f for f in made.faces if f.calc_area() < 1e-7], context="FACES")
        mesh = bpy.data.meshes.new(f"{self.part}.{self.name}")
        made.faces.index_update()
        shades = [[f[shade] * v[tint] for v in f.verts] for f in made.faces]
        made.to_mesh(mesh)
        made.free()
        for name in ("shade", "gone", "tint"):
            if name in mesh.attributes:
                mesh.attributes.remove(mesh.attributes[name])
        o = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(o)
        mesh.set_sharp_from_angle(angle=math.radians(self.smooth))
        weigh = o.modifiers.new("Weigh", "WEIGHTED_NORMAL")
        weigh.keep_sharp, weigh.mode = True, "FACE_AREA"
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="Weigh")
        if smooth:
            # Next to a groove the surface keeps the shading that it had before the cut.
            ways = []
            for p in mesh.polygons:
                whole = smooth(mesh.vertices[p.vertices[0]].co.lerp(mesh.vertices[p.vertices[1]].co, 0.5).lerp(mesh.vertices[p.vertices[2]].co, 1 / 3), p.normal)
                for i in p.loop_indices:
                    old = mesh.corner_normals[i].vector.copy()
                    ways.append((whole and smooth(mesh.vertices[mesh.loops[i].vertex_index].co, p.normal)) or old)
            mesh.normals_split_custom_set(ways)
        layer = mesh.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for p in mesh.polygons:
            for i, s in zip(p.loop_indices, shades[p.index]):
                layer.data[i].color = (*(max(0.0, min(1.0, s)),) * 3, 1)
        mesh.materials.append(material(mesh.name, self.color))
        return o


def blender(p):
    return (p[0], -p[2], p[1])


def under(tree, p, out, by=0.0, reach=0.6):
    """Goes from outside against `out` until it meets the shape, and `by` deeper. None if there is nothing."""
    out = Vector(out).normalized()
    hit = tree.ray_cast(Vector(p) + out * reach, -out, reach * 2)[0]
    return hit - out * by if hit else None


def material(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*linear(color), 1)
    shader.inputs["Roughness"].default_value = 0.75
    return m


def moved_in(loop, by):
    """Moves each edge of a flat outline to its left, by the same width everywhere."""
    if by == 0:
        return loop
    out, n = [], len(loop)
    for i in range(n):
        (ax, ay), (bx, by_), (cx, cy) = loop[i - 1], loop[i], loop[(i + 1) % n]
        d1, d2 = Vector((bx - ax, by_ - ay)).normalized(), Vector((cx - bx, cy - by_)).normalized()
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        half = n1 + n2
        if half.length < 1e-4:
            half = n1
        half.normalize()
        out.append((bx + half.x * by / max(0.45, half.dot(n1)), by_ + half.y * by / max(0.45, half.dot(n1))))
    return out


def frame(middle, u, v):
    """Puts (u, v, height) at a place: height goes along u x v."""
    m, u, v = Vector(middle), Vector(u).normalized(), Vector(v).normalized()
    w = u.cross(v)
    return lambda a, b, c: m + u * a + v * b + w * c


def cut_box(w, h, cut):
    """The outline of a block with cut corners around 0. `cut` is one width, or one for each corner: lower left, lower right, upper right, upper left."""
    a, b, c, d = cut if isinstance(cut, (list, tuple)) else (cut,) * 4
    x, y = w / 2, h / 2
    out = [(-x + a, -y), (x - b, -y), (x, -y + b), (x, y - c), (x - c, y), (-x + d, y), (-x, y - d), (-x, -y + a)]
    return [p for i, p in enumerate(out) if p != out[i - 1]]


def bolt(piece, middle, out, wide=0.07, high=0.03, sides=6, shade=1.0):
    out = Vector(out).normalized()
    u = out.orthogonal().normalized()
    at = frame(middle, u, out.cross(u))
    r = wide / 2
    piece.turn(at, [(r, -0.015), (r * 0.68, high)], sides, shade=shade)


# ---------------------------------------------------------------- the number


def digit(which, w, h, s, c=0.045):
    """The outline and the holes of a digit in a field of w x h, with strokes of width s."""
    low, high, n = (h - s) / 2, (h + s) / 2, 0.3 * s
    ring = [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)]
    if which == "0":
        return ring, [[(s, s), (s, h - s), (w - s, h - s), (w - s, s)]]
    if which == "1":
        a = w / 2 - 0.25 * s
        b = a + 1.1 * s
        return [(a, 0), (b, 0), (b, h), (a, h), (a - s, h - s), (a - s, h - 1.9 * s), (a, h - 1.4 * s)], []
    two = [(0, 0), (w, 0), (w, s), (s, s), (s, low), (w - c, low), (w, low + c), (w, h - c), (w - c, h), (0, h), (0, h - s), (w - s, h - s), (w - s, high), (c, high), (0, high - c)]
    if which == "2":
        return two, []
    if which == "5":
        # The upper left corner is square, only the bowl has cut corners: otherwise it reads as an S.
        return [(0, 0), (w - c, 0), (w, c), (w, high - c), (w - c, high), (s, high), (s, h - s), (w, h - s), (w, h), (0, h), (0, low), (w - s, low), (w - s, s), (0, s)], []
    if which == "3":
        q = 0.22 * w
        return [(0, 0), (w - c, 0), (w, c), (w, h / 2 - n), (w - n, h / 2), (w, h / 2 + n), (w, h - c), (w - c, h), (0, h), (0, h - s), (w - s, h - s), (w - s, high), (q, high), (q, low), (w - s, low), (w - s, s), (0, s)], []
    if which == "4":
        return [(w - s, 0), (w, 0), (w, h), (w - s, h), (w - s, high), (s, high), (s, h), (0, h), (0, low + c), (c, low), (w - s, low)], []
    six = [(c, 0), (w - c, 0), (w, c), (w, high - c), (w - c, high), (s, high), (s, h - s), (w, h - s), (w, h), (c, h), (0, h - c), (0, c)]
    hole = [(s, s), (s, low), (w - s, low), (w - s, s)]
    if which == "6":
        return six, [hole]
    if which == "9":
        return [(w - u, h - v) for u, v in six], [[(w - u, h - v) for u, v in hole]]
    if which == "7":
        return [(0.24 * w, 0), (0.24 * w + 1.15 * s, 0), (w, h - 1.5 * s), (w, h), (0, h), (0, h - s), (w - 1.1 * s, h - s), (w - 1.1 * s, h - 1.45 * s)], []
    if which == "8":
        side = [(w, c), (w, h / 2 - n), (w - n, h / 2), (w, h / 2 + n), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, h / 2 + n), (n, h / 2), (0, h / 2 - n), (0, c)]
        return [(c, 0), (w - c, 0), *side], [hole, [(s, high), (s, h - s), (w - s, h - s), (w - s, high)]]
    raise SystemExit(f"no digit {which}")


# ---------------------------------------------------------------- the outfit


def cee(sign, edge, off, corner=0.1, ends=0.04, flat=(), rear=(), outer=(0,)):
    """The path around an arm or a leg that is open at the inner side: front, outer side, back. `edge` is |x| of the inner side, the limb is 1 wide
    and 1 deep. `flat` and `rear` add stops on the front and the back, by their distance from the inner side, and `outer` on the outer side, by z.
    Returns (x, z, way out)."""
    r = corner
    x0, x1, z = edge + ends, edge + 1.0 + off, 0.5 + off
    stops = [(x0, -z, 0), *[(edge + f, -z, 0) for f in flat], (x1 - r, -z, 0), (x1 - 0.293 * r, -z + 0.293 * r, 45), (x1, -z + r, 90), *[(x1, q, 90) for q in outer]]
    stops += [(x1, z - r, 90), (x1 - 0.293 * r, z - 0.293 * r, 135), (x1 - r, z, 180), *[(edge + f, z, 180) for f in rear], (x0, z, 180)]
    return [(sign * x, z_, Vector((sign * math.sin(math.radians(a)), 0, -math.cos(math.radians(a))))) for x, z_, a in stops]


def wrap(stops):
    """A path at height 0 along the stops of `cee`, for sections of (height, thickness)."""
    return [((x, 0, z), (0, 1, 0), out) for x, z, out in stops]


def crease(piece, at, a, b, wide, high=0.028, bow=0.0, shade=0.92):
    """A fold in the cloth: a long ridge that runs out to a point at both ends."""
    a, b = Vector(a), Vector(b)
    way = (b - a).normalized()
    left = Vector((-way.y, way.x))
    points = [at(*a, -0.05)]
    for t, w, h in ((0.22, 0.8, 0.85), (0.55, 1.0, 1.0)):
        m = a.lerp(b, t) + left * bow * math.sin(math.pi * t)
        for side, up in ((-0.5, -0.045), (0.12, h * high), (0.5, -0.045)):
            points.append(at(*(m + left * side * wide * w), up))
    points.append(at(*(b + left * bow * 0.3), -0.05))
    n = len(points) - 1
    faces = [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, n, 5), (5, n, 6), (0, 3, 1), (1, 3, 6, 4), (4, 6, n)]
    piece.add(points, faces, shade, hidden={6, 7, 8})


FRONT = frame((0, 0, -0.5225), (-1, 0, 0), (0, 1, 0))  # u runs to the pilot's left, as somebody in front reads it
BACK = frame((0, 0, 0.5225), (1, 0, 0), (0, 1, 0))


def neck(t_x=None, z=None, wide=0.66, n=2.6):
    """A point of the ring around the neck, by x in front (z None) or by z at the side, and the way out there."""
    if z is None:
        z = -((wide**n - abs(t_x) ** n) ** (1 / n))
        x = t_x
    else:
        x = (wide**n - abs(z) ** n) ** (1 / n)
    out = Vector((math.copysign(abs(x) ** (n - 1), x), 0, math.copysign(abs(z) ** (n - 1), z)))
    return Vector((x, 0, z)), out.normalized()


def collar(trim):
    p = Piece("UpperTorso", "Collar", trim)
    # Where the ring runs, where the turned-down cloth ends, which way it looks there, and which way that edge goes into the chest or
    # into the strap under it: two points in front, then over the harness, then low on the back.
    ahead, back, down = (0, 0, 0.08), (0, 0, -0.08), (0, -0.07, 0)
    half = [
        (neck(0.17), (0.150, 0.985, -0.545), (0, 0, -1), ahead),
        (neck(0.27), (0.255, 0.875, -0.548), (0, 0, -1), ahead),
        (neck(0.38), (0.365, 0.765, -0.545), (0, 0, -1), ahead),
        (neck(0.51), (0.505, 0.94, -0.548), (0, 0, -1), ahead),
        (neck(0.565), (0.605, 1.045, -0.545), (0.2, 0, -1), ahead),
        (neck(0.625), (0.735, 1.128, -0.46), (0.8, 0, -1), down),
        (neck(z=0.0), (0.805, 1.142, 0.0), (1, 0, 0), down),
        (neck(0.625), (0.735, 1.128, 0.46), (0.8, 0, 1), down),
        (neck(0.565), (0.605, 1.045, 0.545), (0.2, 0, 1), back),
        (neck(0.34), (0.40, 0.935, 0.545), (0, 0, 1), back),
    ]
    half = [((Vector((b.x, 0, abs(b.z))), Vector((o.x, 0, abs(o.z)))) if i > 6 else (b, o), *q) for i, ((b, o), *q) in enumerate(half)]
    middle = ((Vector((0, 0, 0.66)), Vector((0, 0, 1))), (0, 0.885, 0.543), (0, 0, 1), back)
    flip = lambda q: Vector((-q[0], q[1], q[2]))
    stops = half + [middle] + [((flip(b), flip(o)), flip(d), flip(w), g) for (b, o), d, w, g in reversed(half)]
    rng = random.Random(5)
    points, count = [], 7
    for (b, o), d, w, sinks in stops:
        d, w = Vector(d), Vector(w).normalized()
        lift = rng.uniform(-0.01, 0.01) - 0.02 - (0.035 if b.z < -0.5 else 0)
        crest = b + o * 0.05 + Vector((0, 1.235 + lift, 0))
        over = b + o * 0.108 + Vector((0, 1.195 + lift, 0))
        belly = over.lerp(d, 0.55) + w * 0.028
        # It stands in the shoulders, which are less deep than the head above them.
        foot = Vector((max(-0.62, min(0.62, b.x)), 1.0, max(-0.472, min(0.472, b.z))))
        points += [foot, b + Vector((0, 1.195 + lift, 0)), crest, over, belly, d, d + Vector(sinks)]
    faces, tone, hidden = [], {}, set()
    for i in range(len(stops) - 1):
        for j in range(count):
            if j == count - 1:
                hidden.add(len(faces))
            tone[len(faces)] = (0.62, 0.75, 1, 1, 1, 0.8, 0.5)[j]
            faces.append((i * count + j, i * count + (j + 1) % count, (i + 1) * count + (j + 1) % count, (i + 1) * count + j))
    faces += [tuple(range(count)), tuple((len(stops) - 1) * count + j for j in range(count))]
    p.add(points, faces, tone, hidden)
    # The zip, in two pieces, because the chest strap and its buckle lie between them.
    zipper = [(-0.07, -0.05), (-0.055, 0.03), (-0.014, 0.03), (0, 0.012), (0.014, 0.03), (0.055, 0.03), (0.07, -0.05)]
    tones = (0.85, 1, 0.45, 0.45, 1, 0.85, 1)
    for low, high in ((-0.645, -0.335), (-0.055, 0.99)):
        path = [((0, y, -0.5225), (-1, 0, 0), (0, 0, -1)) for y in (low, high)]
        p.sweep(path, zipper, hide={6}, deep=lambda i, j: tones[j])
    # Dirt: low on the belly, and wider on the back.
    front = [(-0.62, -0.62), (-0.10, -0.62), (-0.13, -0.54), (-0.2, -0.51), (-0.25, -0.42), (-0.31, -0.405), (-0.35, -0.345), (-0.42, -0.335), (-0.46, -0.41), (-0.55, -0.42), (-0.63, -0.53)]
    back = [(-0.62, -0.62), (0.26, -0.62), (0.2, -0.55), (0.09, -0.525), (0.03, -0.45), (-0.06, -0.455), (-0.13, -0.37), (-0.21, -0.345), (-0.28, -0.42), (-0.38, -0.425), (-0.45, -0.36), (-0.53, -0.38), (-0.63, -0.5)]
    for at, line in ((FRONT, front), (BACK, back)):
        p.stack(at, [(0, -0.05), (0.024, 0.026)], line, shades=[0.7, 0.78])
    for at, u, v, r in ((FRONT, -0.17, -0.375, 0.04), (BACK, 0.12, -0.42, 0.045)):
        p.stack(at, [(0, -0.05), (0.014, 0.024)], [(u - r, v - 0.01), (u - 0.2 * r, v - r), (u + 0.9 * r, v - 0.5 * r), (u + r, v + 0.4 * r), (u, v + r)], shades=[0.7, 0.78])
    # Folds, where the straps pull at the cloth. In front u runs to the pilot's left.
    for at, folds in (
        (FRONT, (((0.635, 0.13), (0.10, 0.0), 0.07, 0.045), ((0.635, 0.03), (0.24, -0.055), 0.055, 0.02), ((-0.635, 0.10), (-0.16, -0.03), 0.065, -0.04), ((0.62, -0.39), (0.09, -0.53), 0.08, -0.05), ((0.62, -0.60), (0.22, -0.545), 0.055, 0.03), ((0.605, 0.90), (0.47, 0.745), 0.05, 0.015))),
        (BACK, (((0.62, -0.39), (0.33, -0.47), 0.075, -0.03), ((0.62, -0.60), (0.32, -0.55), 0.05, 0.02), ((0.60, 0.88), (0.15, 0.765), 0.06, -0.03), ((-0.60, 0.83), (-0.28, 0.77), 0.05, 0.02))),
    ):  # fmt: skip
        for a, b, wide, bow in folds:
            crease(p, at, a, b, wide, bow=bow)
    return p


def plate_at(at, lift, bend):
    """Puts a point of a number plate in place: the plate is bent a little, so its ends lie closer to the body."""
    folds = [(-0.7, -bend * 1.5), (-0.36, -bend * 0.4), (0, 0), (0.36, -bend * 0.4), (0.7, -bend * 1.5)]
    return lambda u, v, w: at(u, v, lift + w + between(u, folds))


# middle height, width, height, corner that is torn off and corner that is bent (0 lower left, then counterclockwise)
PLATES = {
    "front": (FRONT, 0.43, 1.10, 0.52, 0.051, (0.275, 0.38, 0.085, 0.077)),
    "back": (BACK, 0.30, 1.24, 0.80, 0.025, (0.335, 0.60, 0.11, 0.055)),
}


def plates():
    p = Piece("UpperTorso", "Plate", PLATE)
    for at, y, w, h, lift, _ in PLATES.values():
        x, t, c = w / 2, h / 2, 0.06
        # Seen from outside: the lower right corner is torn off, the upper left one is bent out along a fold.
        line = [(-x + c, -t), (-0.36, -t), (0, -t), (0.36, -t), (x - 0.115, -t), (x - 0.08, -t + 0.055), (x - 0.04, -t + 0.06), (x, -t + 0.135)]
        line += [(x, t - c), (x - c, t), (0.36, t), (0, t), (-0.36, t), (-x + 0.17, t), (-x + 0.05, t), (-x, t - 0.05), (-x, t - 0.15), (-x, -t + c)]
        lid = [(3, 4, 5, 6, 7, 8, 9, 10), (2, 3, 10, 11), (1, 2, 11, 12), (0, 1, 12, 13, 16, 17), (13, 14, 15, 16)]
        flat = plate_at(at, lift, 0.02)
        out = at(0, 0, 1) - at(0, 0, 0)

        def bent(u, v, high, flat=flat, x=x, t=t, y=y, out=out):
            past = max(0.0, 1 - (u + x) / 0.17 - (t - v) / 0.15)
            return flat(u, v + y, high) + out * past * 0.09

        p.stack(bent, [(0, 0.0), (0, 0.032), (0.016, 0.05)], line, shades=[0.62, 0.85, 1], lid=lid, back=lift > 0.04, tint=lambda u, v, x=x, t=t: 0.70 + 0.30 * min(1, (v + t) / t) - (0.16 if u > x - 0.13 and v < 0 else 0))
    return p


def harness(number):
    p = Piece("UpperTorso", "Dark", DARK)
    strap = [(-0.10, -0.06), (-0.10, 0.026), (-0.078, 0.05), (0.078, 0.05), (0.10, 0.026), (0.10, -0.06)]
    for s in (-1, 1):
        x = s * 0.76
        line = [(-0.605, -0.5235, -1, 0), (0.975, -0.5235, -1, 0.15), (1.052, -0.496, -0.75, 0.66), (1.0755, -0.42, -0.1, 1), (1.0755, 0.42, 0.1, 1), (1.052, 0.496, 0.75, 0.66), (0.975, 0.5235, 1, 0.15), (-0.605, 0.5235, 1, 0)]
        p.sweep([((x, y, z), (1, 0, 0), Vector((0, uy, uz)).normalized()) for y, z, uz, uy in line], strap, hide={5})
        # The lower end is folded back over itself and sewn down, and a loop holds the chest strap.
        for z in (-1, 1):
            at = frame((x, 0, z * 0.572), (z, 0, 0), (0, 1, 0))
            for low, high, w in ((-0.59, -0.43, 0.165), (-0.335, -0.085, 0.24)):
                p.stack(at, [(0, -0.10), (0, 0.008), (0.02, 0.03)], [(-w / 2, low), (w / 2, low), (w / 2, high), (-w / 2, high)])
    # The chest strap, in front and at the back.
    for z in (-1, 1):
        band = [(-0.09, -0.06), (-0.09, 0.024), (-0.07, 0.046), (0.07, 0.046), (0.09, 0.024), (0.09, -0.06)]
        path = [((q, -0.21 + sag, z * 0.5235), (0, 1, 0), (0, 0, z)) for q, sag in ((-0.665, 0.012), (0, -0.008), (0.665, 0.012))]
        p.sweep(path, band, hide={5}, caps=(0, 0))
    for at, y, _, _, lift, (w, h, stroke, gap) in PLATES.values():
        on = plate_at(at, lift + 0.05, 0.02)
        low = y - h / 2 - (0.02 if h < 0.5 else 0.0)
        for i, which in enumerate(number):
            left = (i - 1) * (w + gap) - w / 2
            line, holes = digit(which, w, h, stroke, 0.045 if h < 0.5 else 0.06)
            p.stack(lambda u, v, c, left=left, on=on, low=low: on(u + left, v + low, c), [(0, -0.01), (0.01, 0.025)], line, holes)
    return p


def steel():
    p = Piece("UpperTorso", "Steel", STEEL)
    # The release buckle: eight corners, and a disc that turns.
    at = frame((0, -0.21, -0.573), (-1, 0, 0), (0, 1, 0))
    p.stack(at, [(0, -0.014), (0, 0.055), (0.028, 0.085)], cut_box(0.36, 0.30, 0.085), shades=[0.8, 1, 0.9])
    p.turn(at, [(0.112, 0.08), (0.112, 0.105), (0.09, 0.124), (0.048, 0.124), (0.038, 0.106)], 10, shades=[0.7, 1, 1, 0.45, 0.42])
    for q in (-1, 1):
        # A slider on each front strap: a frame with a bar, and the strap runs over the bar.
        at = frame((q * 0.76, 0.80, -0.572), (-1, 0, 0), (0, 1, 0))
        slot = [(-0.085, 0.014), (-0.085, 0.046), (0.085, 0.046), (0.085, 0.014)]
        p.stack(at, [(0, -0.03), (0.012, 0.036)], cut_box(0.28, 0.17, 0.045), [slot, [(a, b - 0.06) for a, b in slot]], shades=[0.8, 1], tight=0.4)
        # A D-ring on each back strap, on a hinge. The rig hooks in here.
        at = frame((q * 0.76, 0.83, 0.572), (1, 0, 0), (0, 1, 0))
        p.stack(at, [(0, -0.02), (0, 0.028), (0.018, 0.045)], [(-0.12, 0.02), (0.12, 0.02), (0.12, 0.12), (-0.12, 0.12)], shades=[0.7, 1, 1])
        ring = [(-0.125, 0.06, 0.055), (-0.135, -0.05, 0.08), (-0.085, -0.14, 0.105), (0.0, -0.17, 0.115), (0.085, -0.14, 0.105), (0.135, -0.05, 0.08), (0.125, 0.06, 0.055)]
        p.tube([at(*r) for r in ring], 0.05, 4, closed=True)
    # Two bolts hold each number plate, and the zip has a tag.
    for at, y, w, h, lift, _ in PLATES.values():
        on = plate_at(at, lift + 0.05, 0.02)
        for u in (-w / 2 + 0.235, w / 2 - 0.10):
            bolt(p, on(u, y + h / 2 - 0.043, 0), on(u, 0, 1) - on(u, 0, 0))
    at = frame((0, 0.86, -0.55), (-1, 0, 0), (0, 1, 0))
    p.stack(at, [(0, -0.01), (0.012, 0.022)], [(-0.028, -0.085), (0.028, -0.085), (0.042, 0.0), (0.03, 0.05), (-0.03, 0.05), (-0.042, 0.0)])
    return p


def tag():
    """What the yard put on every prisoner: a cuff with a sender, on the left arm."""
    p = Piece("LeftLowerArm", "Tag", TAG)
    path = wrap(cee(-1, 1.0, 0.0225))
    band = [(-0.66, -0.06), (-0.655, 0.05), (-0.635, 0.07), (-0.585, 0.07), (-0.565, 0.05), (-0.415, 0.05), (-0.395, 0.07), (-0.345, 0.07), (-0.325, 0.05), (-0.32, -0.06)]
    tone = (0.75, 1, 1, 0.7, 0.68, 0.7, 1, 1, 0.75, 1)
    p.sweep(path, band, hide={9}, deep=lambda i, j: tone[j])
    # The sender on the outer side, with a dark window, two screws and a stub antenna.
    at = frame((-2.066, -0.49, 0.0), (0, 0, 1), (0, 1, 0))
    window = [(-0.10, -0.045), (-0.10, 0.05), (0.075, 0.05), (0.075, -0.045)]
    p.stack(at, [(0, 0), (0, 0.06), (0.04, 0.102)], cut_box(0.46, 0.27, 0.05), [window], shades=[0.85, 1, 1], tight=0.25)
    p.stack(at, [(-0.01, 0.05), (-0.01, 0.08)], list(reversed(window)), shades=[0.3, 0.3])
    for u in (-0.155, 0.14):
        bolt(p, at(u, 0.0, 0.1), at(0, 0, 1) - at(0, 0, 0), 0.06, 0.02)
    p.turn(frame((-2.115, -0.37, 0.15), (1, 0, 0), (0, 0, -1)), [(0.045, 0), (0.042, 0.05), (0.028, 0.06), (0.024, 0.2), (0.014, 0.215)], 6, shades=[1, 1, 0.8, 1, 1])
    # A plate in front, for the wire that nobody gets to see.
    at = frame((-1.52, -0.49, -0.57), (-1, 0, 0), (0, 1, 0))
    p.stack(at, [(0, -0.01), (0.012, 0.03), (0.04, 0.03), (0.046, 0.014)], cut_box(0.42, 0.18, 0.035), shades=[0.9, 1, 0.5, 0.55])
    return p


def sleeve(trim):
    """The right sleeve, turned up twice and torn in front."""
    p = Piece("RightLowerArm", "Cuff", trim)
    stops = cee(1, 1.0, 0.0225, flat=(0.24, 0.40, 0.465, 0.53, 0.70))
    drop = {2: 0.03, 3: 0.115, 4: 0.02}
    rng = random.Random(11)
    wave = [rng.uniform(-0.016, 0.016) for _ in stops]
    fat = [rng.uniform(-0.008, 0.012) for _ in stops]

    def section(i):
        low, top, f = -0.70 + wave[i], -0.455 + wave[-1 - i] * 0.7 - drop.get(i, 0), fat[i]
        fold = -0.585 + wave[(i * 3) % len(wave)]
        top = max(top, fold + 0.035)
        return [(low + 0.01, -0.06), (low, 0.032), (low + 0.03, 0.06 + f), (fold - 0.02, 0.058 + f), (fold, 0.038), (fold + 0.008, 0.078 + f), (max(top - 0.035, fold + 0.014), 0.084 + f), (top, 0.055), (top - 0.01, -0.07)]

    tone = (0.8, 1, 1, 0.6, 0.55, 1, 1, 0.85, 1)
    p.sweep(wrap(stops), section, hide={8}, deep=lambda i, j: tone[j])
    # Folds above it. In front they stay low, because the elbow bends there.
    side, before = frame((2.022, 0, 0), (0, 0, -1), (0, 1, 0)), frame((0, 0, -0.522), (-1, 0, 0), (0, 1, 0))
    for at, a, b, wide, bow in ((side, (-0.40, -0.20), (0.18, -0.36), 0.075, 0.04), (side, (0.42, -0.24), (0.0, -0.14), 0.06, -0.03), (before, (-1.90, -0.30), (-1.45, -0.42), 0.065, 0.02), (before, (-1.10, -0.40), (-1.38, -0.30), 0.05, -0.02)):
        crease(p, at, a, b, wide, bow=bow)
    return p


# Dried mud over the trousers, as (how far from the inner side, height) in front, (z, height) on the outer side and like the front at the back,
# where it stays low, because the knee bends there. Between the splashes it goes down behind the edge of the boot. Then single drops, on the
# front or the outer side, as (front or not, across, height, size). Then the mud on the boot itself.
SPLASH = {
    "Left": (
        ((0.012, -2.07), (0.08, -2.03), (0.15, -2.06), (0.21, -2.17), (0.27, -2.24), (0.62, -2.24), (0.68, -2.13), (0.76, -2.09), (0.84, -2.00)),
        ((-0.40, -1.98), (-0.33, -2.03), (-0.27, -2.15), (-0.20, -2.22), (-0.10, -2.20), (-0.04, -2.08), (0.05, -2.05), (0.11, -2.13), (0.20, -2.10), (0.27, -2.22), (0.38, -2.24)),
        ((0.84, -2.17), (0.70, -2.24), (0.52, -2.25), (0.46, -2.15), (0.36, -2.13), (0.28, -2.16), (0.20, -2.23), (0.012, -2.21)),
        ((True, 0.80, -1.86, 0.05), (False, 0.10, -1.87, 0.055), (False, -0.18, -2.04, 0.042)),
        ((0.76, -2.66), (0.82, -2.50), (0.90, -2.46)), ((-0.38, -2.44), (-0.30, -2.56), (-0.16, -2.62), (-0.04, -2.55), (0.04, -2.46), (0.13, -2.47), (0.20, -2.57), (0.32, -2.50)), ((0.88, -2.42), (0.78, -2.45), (0.70, -2.58), (0.56, -2.60), (0.46, -2.48), (0.36, -2.50), (0.26, -2.62), (0.012, -2.59)),
    ),
    "Right": (
        ((0.012, -2.17), (0.10, -2.24), (0.20, -2.22), (0.27, -2.12), (0.36, -2.11), (0.44, -2.16), (0.50, -2.24), (0.72, -2.24), (0.84, -2.12)),
        ((-0.40, -2.10), (-0.32, -2.11), (-0.26, -2.02), (-0.16, -1.98), (-0.09, -2.05), (-0.02, -2.18), (0.08, -2.23), (0.17, -2.14), (0.27, -2.07), (0.36, -2.09)),
        ((0.86, -2.14), (0.78, -2.20), (0.64, -2.24), (0.40, -2.25), (0.30, -2.15), (0.20, -2.12), (0.11, -2.15), (0.012, -2.14)),
        ((False, 0.22, -1.90, 0.052), (False, -0.30, -1.86, 0.045), (True, 0.13, -2.02, 0.045)),
        ((0.76, -2.70), (0.84, -2.60), (0.90, -2.52)), ((-0.38, -2.40), (-0.29, -2.39), (-0.22, -2.52), (-0.10, -2.62), (0.06, -2.60), (0.13, -2.49), (0.24, -2.45), (0.33, -2.54)), ((0.88, -2.60), (0.72, -2.61), (0.64, -2.50), (0.52, -2.44), (0.43, -2.49), (0.34, -2.60), (0.16, -2.56), (0.012, -2.47)),
    ),
}


def boot(side):
    sign = -1 if side == "Left" else 1
    p = Piece(f"{side}LowerLeg", "Boot", MUD)
    # Both legs stand together, so the boots end just before the middle.
    near = 0.012
    stops = cee(sign, 0.0, 0.027, ends=near)
    # Thick leather. Its padded edge lies against the leg, and down at the ankle it goes into the rim of the shoe.
    rise = [0, 0, 0.03, 0.06, 0.06, 0.05, 0.02, -0.02, -0.02]
    down = [-2.72, -2.79, -2.845, -2.845, -2.845, -2.845, -2.845, -2.845, -2.845]
    shaft = lambda i: [(down[i], 0), (down[i], 0.016), (-2.70, 0.018), (-2.58, 0.042), (-2.42, 0.046), (-2.325 + rise[i], 0.036), (-2.305 + rise[i], 0.062), (-2.25 + rise[i], 0.068), (-2.215 + rise[i], 0.038), (-2.20 + rise[i], -0.075)]
    tone = (0.6, 0.6, 0.8, 1, 1.05, 0.55, 1.15, 1.2, 1.15, 1)
    p.sweep(wrap(stops), shaft, LEATHER, hide={9}, deep=lambda i, j: tone[j])
    front, outer, rear, drops, low, wide, heel = SPLASH[side]
    rng = random.Random(len(side))
    # The mud lies on the cloth like a crust and runs out at its edge.
    path = wrap(cee(sign, 0.0, 0.0225, corner=0.08, ends=near, flat=[f for f, _ in front[1:-1]], rear=[f for f, _ in rear[1:-1]], outer=[z for z, _ in outer[1:-1]]))
    edge = lambda a, b: (a + b) / 2 - 0.01
    tops = [y for _, y in front] + [edge(front[-1][1], outer[0][1])] + [y for _, y in outer] + [edge(outer[-1][1], rear[0][1])] + [y for _, y in rear]
    fat = [rng.uniform(0.006, 0.016) for _ in tops]
    p.sweep(path, lambda i: [(-2.30, 0.0), (-2.29, fat[i]), (tops[i] - 0.045, fat[i]), (tops[i], -0.06)], hide={0, 3}, deep=lambda i, j: (1, 0.92, 1, 1)[j], tint=lambda i, j: 0.8 if j < 2 else 1.0)
    side_at = frame((sign * 1.0225, 0, 0), (0, 0, -sign), (0, 1, 0))
    front_at = frame((0, 0, -0.5225), (-1, 0, 0), (0, 1, 0))
    for ahead, a, y, r in drops:
        at, u = (front_at, -sign * a) if ahead else (side_at, -sign * a)
        p.stack(at, [(0, -0.05), (0.35 * r, 0.012)], [(u - r, y - 0.2 * r), (u - 0.1 * r, y - 1.1 * r), (u + r, y - 0.4 * r), (u + 0.8 * r, y + 0.7 * r), (u - 0.3 * r, y + 1.2 * r)], shades=[0.92, 1])
    # On the boot it is thicker, with splashes up the shaft.
    path = wrap(cee(sign, 0.0, 0.027, ends=near, flat=[f for f, _ in low], rear=[f for f, _ in heel[1:-1]], outer=[z for z, _ in wide[1:-1]]))[1:]
    del path[len(low)]
    tops = [y for _, y in low] + [edge(low[-1][1], wide[0][1])] + [y for _, y in wide] + [edge(wide[-1][1], heel[0][1])] + [y for _, y in heel]
    on = lambda y: between(y, [(-2.80, 0.018), (-2.70, 0.018), (-2.58, 0.042), (-2.42, 0.046)])
    p.sweep(path, lambda i: [(-2.83, 0.01), (-2.80, 0.036), (tops[i] - 0.05, on(tops[i] - 0.05) + 0.022), (tops[i], on(tops[i]) - 0.025)], hide={0, 3}, tint=lambda i, j: 0.78 if j < 2 else 0.95)
    # Laces over a dark tongue.
    at = frame((sign * 0.5, 0, -0.575), (-1, 0, 0), (0, 1, 0))
    p.stack(at, [(0, -0.03), (0.015, 0.012)], [(-0.11, -2.655), (0.11, -2.655), (0.13, -2.345), (-0.13, -2.345)], shades=[0.14, 0.14])
    for i, y in enumerate((-2.60, -2.50, -2.40)):
        lean = 0.03 if i % 2 else -0.03
        p.tube([at(-0.18, y - lean, -0.012), at(-0.11, y - lean * 0.6, 0.028), at(0.11, y + lean * 0.6, 0.028), at(0.18, y + lean, -0.012)], 0.055, 4, 0.62, round_ends=False)
    if side == "Left":
        # The knee pad: a domed shield with a second plate on it, and a strap around the leg.
        shield = [(-0.13, -2.085), (0.0, -2.115), (0.13, -2.085), (0.27, -1.93), (0.28, -1.75), (0.2, -1.63), (-0.2, -1.63), (-0.28, -1.75), (-0.27, -1.93)]
        at = frame((-0.52, 0, -0.512), (-1, 0, 0), (0, 1, 0))
        p.stack(at, [(-0.01, -0.07), (0, 0.045), (0.055, 0.085), (0.075, 0.073), (0.085, 0.103), (0.11, 0.117)], shield, shades=[k * LEATHER for k in (0.9, 1.15, 0.55, 0.55, 1.3, 1.4)])
        # Behind the knee the strap lies low, because the leg bends there.
        fall = (0, 0, 0, 0.005, 0.02, 0.09, 0.18, 0.22, 0.225, 0.225, 0.225)
        strap = lambda i: [(-1.935 - fall[i], -0.075), (-1.925 - fall[i], -0.05 if i in (0, 10) else 0.022), (-1.855 - fall[i], -0.05 if i in (0, 10) else 0.022), (-1.845 - fall[i], -0.075)]
        p.sweep(wrap(cee(sign, 0.0, 0.012, corner=0.075, ends=near, flat=(0.07,), rear=(0.07,))), strap, LEATHER, hide={3}, deep=lambda i, j: (0.7, 1.1, 1, 1)[j])
    else:
        # A patch over the worn knee, with coarse stitches.
        turn = math.radians(6)
        flat = frame((0.5, -1.855, -0.512), (-1, 0, 0), (0, 1, 0))
        at = lambda u, v, w: flat(u * math.cos(turn) - v * math.sin(turn), u * math.sin(turn) + v * math.cos(turn), w)
        line = [(-0.235, -0.2), (-0.08, -0.215), (0.09, -0.2), (0.235, -0.21), (0.245, -0.05), (0.232, 0.1), (0.24, 0.2), (0.1, 0.212), (-0.1, 0.2), (-0.24, 0.21), (-0.232, 0.03)]
        p.stack(at, [(0, -0.07), (0.014, 0.028), (0.045, 0.028), (0.055, 0.02)], line, shades=[0.35, 0.5, 0.28, 0.45])
        for v, leans in ((-0.205, (0.02, -0.015, 0.03)), (0.205, (-0.02, 0.01, -0.03))):
            for u, lean in zip((-0.15, 0.005, 0.155), leans):
                p.stack(at, [(0, -0.07), (0.012, 0.05)], [(u - lean - 0.024, v - 0.062), (u - lean + 0.024, v - 0.062), (u + lean + 0.024, v + 0.062), (u + lean - 0.024, v + 0.062)], shades=[0.6, 0.95])
    return p


def foot(side):
    sign = -1 if side == "Left" else 1
    p = Piece(f"{side}Foot", "Boot", SOLE)
    stops = cee(sign, 0.0, 0.0265, ends=0.012)
    # The sole stands further out in front and has a deep groove. A rim of the shoe goes up around the boot, so that the ankle can turn in it.
    past = [0.105, 0.105, 0.07, 0.01, 0, 0, 0, 0, 0]
    sole = lambda i: [(-2.955, -0.06), (-3.0, 0.035 + past[i]), (-2.98, 0.056 + past[i]), (-2.928, 0.056 + past[i]), (-2.914, 0.038 + past[i]), (-2.888, 0.05 + past[i]), (-2.81, 0.05), (-2.795, 0.036), (-2.83, -0.05)]
    tone = (0.6, 0.7, 0.8, 0.5, 0.7, 1, 0.9, 0.6, 1)
    p.sweep(wrap(stops), sole, hide={8}, deep=lambda i, j: tone[j])
    # A round toe cap of thick leather. Its upper edge stands off the boot, so that the ankle can turn.
    arches = []
    for z, wide, top in ((-0.582, 0.87, -2.665), (-0.605, 0.87, -2.655), (-0.65, 0.80, -2.70), (-0.675, 0.66, -2.79)):
        low, h, w = -2.885, top + 2.885, wide / 2
        arches.append([Vector((sign * 0.52 + a * w, low + b * h, z - c)) for a, b, c in ((-1, 0, 0), (-0.98, 0.55, 0), (-0.72, 0.93, 0), (-0.25, 1, 0.012), (0.25, 1, 0.012), (0.72, 0.93, 0), (0.98, 0.55, 0), (1, 0, 0))])
    count = len(arches[0])
    faces, tone = [], {}
    for i in range(len(arches) - 1):
        for j in range(count):
            tone[len(faces)] = (0.85, 1, 1)[i]
            faces.append((i * count + j, i * count + (j + 1) % count, (i + 1) * count + (j + 1) % count, (i + 1) * count + j))
    faces += [tuple(range(count)), tuple((len(arches) - 1) * count + j for j in range(count))]
    p.add([q for a in arches for q in a], faces, tone, hidden={i * count + count - 1 for i in range(len(arches) - 1)})
    at = frame((sign * 0.52, 0, 0.522), (1, 0, 0), (0, 1, 0))
    p.stack(at, [(0, 0.035), (0, 0.075), (0.03, 0.10)], [(a, b - 2.895) for a, b in cut_box(0.60, 0.20, (0.02, 0.02, 0.06, 0.06))], shades=[0.7, 0.9, 1])
    return p


def outfit(trim, number):
    return [collar(trim), harness(number), plates(), steel(), tag(), sleeve(trim), boot("Left"), boot("Right"), foot("Left"), foot("Right")]


# ---------------------------------------------------------------- the headpieces


def toward(angle):
    """The way out from the middle of the head: 0 is the face, 90 the pilot's right, 180 the back."""
    a = math.radians(angle)
    return Vector((math.sin(a), 0, -math.cos(a)))


def skull(angle, y, gap):
    """The point that lies `gap` outside of the head, in this direction and at this height."""
    way, core = toward(angle), 0.58 - HEAD_ROUND
    over = max(0.0, abs(y - 1.586) - (0.591 - HEAD_ROUND))
    r = math.sqrt(max(0.0, (HEAD_ROUND + gap) ** 2 - over**2))
    low, high = 0.0, 1.5
    for _ in range(24):
        t = (low + high) / 2
        a, b = max(0, abs(way.x) * t - core), max(0, abs(way.z) * t - core)
        low, high = (t, high) if math.hypot(a, b) < r or (a == 0 and b == 0) else (low, t)
    return way * low + Vector((0, y, 0))


def off_head(p):
    """How far a point is outside of the head."""
    q = [abs(p[0]) - 0.58 + HEAD_ROUND, abs(p[1] - 1.586) - 0.591 + HEAD_ROUND, abs(p[2]) - 0.58 + HEAD_ROUND]
    return Vector([max(0, c) for c in q]).length + min(0, max(q)) - HEAD_ROUND


def egg(angle, side, front, back=None, n=2.4):
    """The point of a rounded ring in this direction: half its width, and how far it goes to the front and to the back."""
    way = toward(angle)
    depth = front if way.z < 0 else (back or front)
    r = (abs(way.x / side) ** n + abs(way.z / depth) ** n) ** (-1 / n)
    return way * r


def to_skull(angle, p, higher, gap=0.03):
    """How far it is from a point of a ring to the head, so that nobody sees a gap from below. It is less than 0."""
    q = skull(angle, p[1] + higher, gap)
    return math.hypot(q.x, q.z) - math.hypot(p[0], p[2])


def spread(count, spin=0.0):
    return [360 * (i + spin) / count for i in range(count)]


def fold(angle):
    """The same direction on the pilot's right, from 0 in front to 180 at the back."""
    a = angle % 360
    return 360 - a if a > 180 else a


def up(p, y):
    return Vector((p[0], y, p[2]))


def rivet(piece, middle, out, wide=0.06, high=0.022, sides=6, shade=1.0):
    """A flat round head, wider than high."""
    out = Vector(out).normalized()
    u = out.orthogonal().normalized()
    piece.turn(frame(middle, u, out.cross(u)), [(wide / 2, -0.012), (wide * 0.36, high)], sides, shade=shade)


def dome_head(piece, middle, out, wide, high, sides=10):
    """A round rivet head, for places that are seen from near."""
    out = Vector(out).normalized()
    u = out.orthogonal().normalized()
    piece.turn(frame(middle, u, out.cross(u)), [(wide / 2, -0.012), (wide * 0.33, high * 0.62), (0, high)], sides)


def over_top(p, line, section, hide=(), shade=1.0, deep=None):
    """A strap or a rib that runs from the front over the top to the back: `line` is a list of points (x, y, z)."""
    pts = [Vector(q) for q in line]
    path = []
    for i, q in enumerate(pts):
        way = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        path.append((q, Vector((1, 0, 0)), Vector((0, way.z, -way.y)).normalized() if way.z >= 0 else Vector((0, -way.z, way.y)).normalized()))
    p.sweep(path, section, shade, hide=hide, deep=deep)


def ear(sign, y, z, x=0.0):
    """A frame on the side of the head that looks outward: u goes to the back on the right side and to the front on the left, v goes up."""
    return frame((sign * x, y, z), (0, 0, -sign), (0, 1, 0))


# ---- Echo: hears everything


def echo():
    hair = Piece("Head", "Hair", "#2C211C", smooth=60)
    stops = [0, 13, 27, 40, 49, 56, 65, 82, 104, 118, 132, 148, 164, 180]
    stops += [360 - a for a in reversed(stops[1:-1])]
    rng = random.Random(2)
    rows = [[] for _ in range(5)]
    for i, a in enumerate(stops):
        f = fold(a)
        low = between(f, [(40, 1.985), (49, 1.74), (65, 1.70), (82, 1.62), (104, 1.56), (118, 1.47), (180, 1.45)]) + rng.uniform(-0.016, 0.016)
        # The neck was cut with a blunt knife.
        low -= 0.045 if f > 125 and i % 2 else 0
        # Shaved close where the cups sit.
        close = 0.3 if 58 < f < 125 else 1.0
        clump = (0.013 if i % 2 else -0.013) * close
        gap = lambda much: 0.036 + (much - 0.036) * close
        rows[0].append(skull(a, low, -0.05))
        # At the temple the edge runs flat onto the skin.
        rows[1].append(skull(a, low + 0.012, 0.016 if f in (40, 49) else gap(0.052)))
        rows[2].append(skull(a, max(1.86, low + 0.07), gap(0.076) + clump))
        rows[3].append(skull(a, 2.09, 0.082 + clump * 1.3))
        rows[4].append(skull(a, 2.225, 0.086 + clump * 0.4))
    # Where the fringe meets the side, the edge has the color of the hair around it, or it looks like a hole.
    temple = (3, 4, len(stops) - 4, len(stops) - 3)
    hair.skin(
        rows, lid=0.03,
        shade=lambda i, j: 1 if i < 2 and j in (3, len(stops) - 4) else (0.6, 0.85, 1, 1, 1)[i],
        tint=lambda i, j: 1 if j % 2 or (i < 2 and j in temple) else (1, 0.8, 0.62, 0.62, 0.8)[i],
    )  # fmt: skip
    # On both sides the fold of this edge runs the same way, from under the fringe to the front of the side.
    (a, b, c, d), tone, _ = hair.faces[3]
    hair.faces[3] = ((a, b, c), tone, False)
    hair.faces.append(((a, c, d), tone, False))

    head, plates, steel = Piece("Head", "Headset", "#24262B"), Piece("Head", "Plates", "#D8942A"), Piece("Head", "Steel", "#A4AAAE")
    # The band lies on the hair, over the rounding of the head, and goes down to the cups.
    line = [(0.66, 1.80, 1, 0), (0.645, 1.90, 1, 0.08)]
    for deg in (22, 36, 50, 64, 78, 90):
        x, y = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        r = HEAD_ROUND + between(deg, [(22, 0.055), (50, 0.075), (90, 0.078)])
        line.append((0.22 + r * x, 1.817 + r * y, x, y))
    line += [(0.11, 2.262, 0.05, 1), (0, 2.267, 0, 1)]
    line += [(-x, y, -a, b) for x, y, a, b in reversed(line[:-1])]
    path = [((x, y, 0.04), (0, 0, 1), Vector((a, b, 0)).normalized()) for x, y, a, b in line]
    top = len(path) // 2
    pad = lambda i: 0.055 + 0.026 * max(0.0, 1 - (abs(i - top) / 6.5) ** 4)
    head.sweep(path, lambda i: [(-0.085, -0.035), (-0.10, 0.03), (-0.072, pad(i)), (0.072, pad(i)), (0.10, 0.03), (0.085, -0.035)], hide={5}, caps=(0, 0), deep=lambda i, j: (0.8, 1, 1, 1, 0.8, 0.6)[j])
    # It broke once: grey tape holds it.
    tape = [(-0.122, -0.03), (-0.126, 0.04), (-0.084, 0.026), (0.084, 0.026), (0.126, 0.04), (0.122, -0.03)]
    lie = lambda i, k: tape[k][1] + (pad(top - 5 + i) if k in (2, 3) else 0)
    steel.sweep(path[top - 5 : top - 2], lambda i: [(tape[k][0] + 0.012 * (i - 1) * (1 if k < 3 else -1), lie(i, k)) for k in range(6)], 0.42, hide={5})
    for s in (-1, 1):
        side = ear(s, 1.655, 0.04)
        cup = lambda u, v, w: side(u * 0.33, v * 0.37, w)
        # Soft pad pressed on the head, waist, shell.
        head.turn(cup, [(0.84, 0.53), (0.97, 0.625), (0.99, 0.675), (0.93, 0.70), (1.0, 0.73), (0.99, 0.787), (0.84, 0.827)], 16, shades=[0.7, 0.8, 0.5, 0.5, 1, 1, 0.9])
        plates.turn(side, [(0.232, 0.815), (0.232, 0.85), (0.205, 0.867), (0.165, 0.867), (0.148, 0.851), (0.092, 0.851), (0.078, 0.882), (0.045, 0.882)], 12, shades=[0.8, 1, 1, 0.75, 0.62, 0.8, 1, 1])
        # The yoke that holds the cup: a strap of steel from under the yellow plate, bent over the edge of the shell and up along the band,
        # with one bolt through both. Its lower side lies in the shell and in the band along its whole width.
        bend = [(0.825, 1.855, 0.088), (0.825, 1.955, 0.088), (0.79, 2.022, 0.084), (0.728, 2.03, 0.066), (0.672, 2.046, 0.054), (0.617, 2.098, 0.062), (0.566, 2.176, 0.044)]
        line, path, deep = [Vector((s * x, y, 0.04)) for x, y, _ in bend], [], (-0.045, -0.045, -0.04, -0.03, -0.045, -0.045, -0.045)
        for i, p in enumerate(line):
            way = line[min(i + 1, 6)] - line[max(i - 1, 0)]
            path.append((p, (0, 0, 1), Vector((s * way.y, -s * way.x, 0)).normalized()))
        steel.sweep(path, lambda i: [(-bend[i][2], deep[i]), (-bend[i][2] + 0.012, 0.024), (bend[i][2] - 0.012, 0.024), (bend[i][2], deep[i])], hide={3}, caps=(0, 1), deep=lambda i, j: (0.75, 1, 0.75, 1)[j])
        p, _, out = path[5]
        rivet(steel, p + out * 0.022, out, 0.085, 0.026, 7, 0.8)
    head.tube([(-0.72, 1.44, -0.10), (-0.75, 1.36, -0.30), (-0.70, 1.31, -0.53), (-0.53, 1.29, -0.69), (-0.35, 1.288, -0.735)], [0.09, 0.075, 0.07, 0.066, 0.06], 6)
    head.tube([(-0.345, 1.288, -0.735), (-0.31, 1.288, -0.738), (-0.20, 1.288, -0.728), (-0.165, 1.288, -0.722)], [0.075, 0.105, 0.105, 0.075], 7, 0.8)
    foot = frame((0.745, 1.93, 0.25), (1, 0, 0), (0, 0, -1))
    steel.turn(foot, [(0.062, -0.03), (0.062, 0.05), (0.04, 0.075), (0.04, 0.15), (0.026, 0.165)], 7, shades=[0.8, 1, 0.75, 1, 1])
    steel.tube([(0.745, 2.07, 0.255), (0.755, 2.42, 0.29), (0.775, 2.76, 0.365)], [0.05, 0.044, 0.036], 5)
    steel.tube([(0.773, 2.735, 0.36), (0.777, 2.785, 0.372)], 0.07, 5)
    # Behind the head a strap joins the cups and carries the radio.
    around = [113, 124, 135, 146, 158, 169]
    around += [180] + [360 - a for a in reversed(around)]
    high = lambda a: between(fold(a), [(113, 1.70), (180, 1.755)])
    head.sweep([(skull(a, high(a), 0.08), (0, 1, 0), toward(a)) for a in around], [(-0.075, -0.06), (-0.062, 0.028), (0.062, 0.028), (0.075, -0.06)], hide={3}, deep=lambda i, j: (0.8, 1, 0.9, 1)[j], caps=(0, 0))
    at = frame((0, 1.755, 0.665), (1, 0, 0), (0, 1, 0))
    slots = [[(-0.135, y - 0.014), (-0.135, y + 0.014), (0.045, y + 0.014), (0.045, y - 0.014)] for y in (0.03, -0.035)]
    head.stack(at, [(0, -0.05), (0, 0.075), (0.028, 0.105)], cut_box(0.42, 0.28, 0.05), slots, shades=[0.85, 1.0, 1.0], tight=0.2)
    head.stack(at, [(0, 0.07), (0, 0.085)], [(-0.15, -0.085), (0.06, -0.085), (0.06, 0.075), (-0.15, 0.075)], shades=[0.25, 0.25])
    plates.turn(frame(at(0.125, 0.03, 0.10), (1, 0, 0), (0, 1, 0)), [(0.042, 0), (0.042, 0.02), (0.024, 0.036)], 7, shades=[0.7, 1, 1])
    for u in (-0.262, 0.262):
        steel.stack(frame(at(u, 0, 0), (1, 0, -u * 0.4), (0, 1, 0)), [(0, -0.04), (0.012, 0.042)], [(-0.032, -0.095), (0.032, -0.095), (0.032, 0.095), (-0.032, 0.095)], shades=[0.8, 1])
    return [hair, head, plates, steel]


# ---- Relay: runs between the crews


def relay():
    cap = Piece("Head", "Cap", "#A8502A")
    # One even curve: 1.95 over the eyes, 1.81 over the ears and 1.62 behind.
    low = lambda a: 1.956 - 0.336 * (0.5 - 0.5 * math.cos(math.pi * (max(0, fold(a) - 40) / 140) ** 0.8))
    # The turned-up edge, with ribs. It is thinner in front, where the goggles sit.
    stops = spread(44)
    path = [(egg(a, 0.68, 0.69), (0, 1, 0), toward(a)) for a in stops]

    def edge(i):
        a, f, groove = stops[i], fold(stops[i]), 0.032 if i % 2 else 0.0
        fat, y = between(f, [(42, 0.04), (60, 0.07)]) - groove, low(a)
        return [(y + 0.02, to_skull(a, up(path[i][0], y), 0.02, -0.05)), (y, 0.02), (y + 0.05, fat), (y + 0.185, fat + 0.004), (y + 0.24, 0.02), (y + 0.215, -0.045)]

    cap.sweep(path, edge, closed=True, hide={5}, deep=lambda i, j: (0.6, 0.9, 1, 0.9, 0.7, 1)[j], tint=lambda i, j: 0.62 if i % 2 else 1)
    count = 22
    rows = []
    for much, high, back in ((0.985, 0.0, 0), (1.0, 0.33, 0.012), (0.93, 0.66, 0.05), (0.74, 0.87, 0.085), (0.40, 0.98, 0.115)):
        row = []
        for i, a in enumerate(spread(count)):
            base = low(a) + 0.20
            rib = 0.03 * (1 - high * 0.6) if i % 2 else 0
            # The cloth hangs over at the back.
            sag = 0.05 * max(0, -math.cos(math.radians(a))) * math.sin(math.pi * high) if high else 0
            q = egg(a, 0.68, 0.69) * (much - rib + sag)
            row.append((q.x, base + (2.545 - base) * high, q.z + back))
        rows.append(row)
    cap.skin(rows, lid=-0.005, tint=lambda i, j: 0.66 if j % 2 else 1, shade=lambda i, j: 0.75 if i == 0 else 1)

    dark, rings, lenses = Piece("Head", "Goggles", "#2B2A2C"), Piece("Head", "Rings", "#9A7B3C"), Piece("Head", "Lenses", "#A8D0C6", smooth=80)
    tilt, wool = math.radians(9), cap.tree()
    for s in (-1, 1):
        flat = frame((s * 0.275, 2.295, -0.70), (-1, 0, -s * 0.22), (0, math.cos(tilt), math.sin(tilt)))
        ahead = flat(0, 0, 1) - flat(0, 0, 0)

        def at(u, v, w, flat=flat, ahead=ahead):
            # The soft edge reaches back into the wool all around.
            if w > 0.03:
                return flat(u, v, w)
            hit = under(wool, flat(u * 0.96, v * 0.96, 0), ahead)
            back = max(-0.30, (hit - flat(u * 0.96, v * 0.96, 0)).dot(ahead)) if hit else -0.30
            return flat(u, v, min(0.03, back + (0.05 if w > 0 else -0.05)))

        dark.turn(at, [(0.235, 0.0), (0.258, 0.022), (0.25, 0.06), (0.205, 0.08), (0.205, 0.145), (0.25, 0.165), (0.25, 0.20), (0.168, 0.207), (0.165, 0.18)], 14, shades=[0.7, 0.9, 0.7, 0.6, 0.8, 1, 1, 0.4, 0.35])
        rings.turn(at, [(0.226, 0.197), (0.226, 0.237), (0.205, 0.257), (0.178, 0.257), (0.164, 0.23)], 16, shades=[0.7, 1, 1, 0.6, 0.4], wide=lambda i: 0.955 if i % 4 == 0 else 1.0)
        lenses.turn(at, [(0.168, 0.231), (0.115, 0.256), (0.0, 0.267)], 14)
    dark.tube([(0.075, 2.29, -0.835), (0.03, 2.325, -0.865), (-0.03, 2.325, -0.865), (-0.075, 2.29, -0.835)], [0.075, 0.09, 0.09, 0.075], 6, 0.85, round_ends=False)
    # One strap, all the way around the cap. It presses into the wool.
    line = [40, 50, 60, 70, 81, 92, 104, 116, 129, 142, 155, 168, 180]
    line += [360 - a for a in reversed(line[:-1])]

    def wool_at(a, y):
        hits = [under(wool, Vector((0, y, 0)) + toward(b) * 0.7, toward(b)) for b in (a - 8, a - 4, a, a + 4, a + 8)]
        far = [math.hypot(h.x, h.z) for h in hits if h]
        return (sum(far) / len(far) + max(far)) / 2

    way = []
    for a in line:
        y = 2.075 + 0.215 * (0.5 + 0.5 * math.cos(math.radians(fold(a))))
        over, below = wool_at(a, y + 0.06), wool_at(a, y - 0.06)
        side = (toward(a) * (over - below) + Vector((0, 0.12, 0))).normalized()
        out = (toward(a) * 0.12 - Vector((0, over - below, 0))).normalized()
        way.append((toward(a) * ((over + below) / 2) + Vector((0, y, 0)), side, out))
    dark.sweep(way, [(-0.08, -0.05), (-0.072, 0.036), (0.072, 0.036), (0.08, -0.05)], hide={3}, caps=(0, 0))
    q, side, out = way[len(way) // 2]
    at = frame(q + out * 0.02, (1, 0, 0), side)
    slot = [(-0.07, 0.02), (-0.07, 0.055), (0.07, 0.055), (0.07, 0.02)]
    rings.stack(at, [(0, -0.03), (0, 0.022), (0.014, 0.036)], cut_box(0.26, 0.21, 0.04), [slot, [(a, b - 0.075) for a, b in slot]], shades=[0.7, 1, 1], tight=0.3)
    return [cap, dark, rings, lenses]


# ---- Silt: digs


def dome(angle, t, side, front, low, top, n=2.3):
    """A hat as a dome: `t` runs from 0 at its lower edge to 1 at the top."""
    a = t * math.pi / 2
    much = math.cos(a) ** 0.82
    return up(egg(angle, side * much, front * much, n=2 + (n - 2) * (1 - t)) if much > 1e-3 else Vector(), low + (top - low) * math.sin(a) ** 0.95)


def on_dome(x, z, side, front, low, top, n=2.3):
    """The point of the dome above (x, z), and the way out there."""

    def high(x, z):
        angle = math.degrees(math.atan2(x, -z))
        a, b = 0.0, 1.0
        want = math.hypot(x, z)
        for _ in range(30):
            t = (a + b) / 2
            q = dome(angle, t, side, front, low, top, n)
            a, b = (t, b) if math.hypot(q.x, q.z) > want else (a, t)
        return dome(angle, a, side, front, low, top, n).y

    e = 0.012
    y = high(x, z)
    out = Vector(((high(x - e, z) - high(x + e, z)) / (2 * e), 1, (high(x, z - e) - high(x, z + e)) / (2 * e))).normalized()
    return Vector((x, y, z)), out


def silt():
    hat, lamp, glass, cloth = Piece("Head", "Hat", "#5A6350"), Piece("Head", "Lamp", "#3A3D40"), Piece("Head", "Glass", "#FFE3A0", smooth=80), Piece("Head", "Cloth", "#8A6A3E")
    # The whole hat tips up at the face. This is the lower side of the brim.
    tip = lambda q: Vector((q[0], q[1] - 0.097 * q[2] / 1.03, q[2]))
    shape = (0.665, 0.675, 2.04, 2.67)
    stops = spread(32)
    rng = random.Random(4)
    dents = ((-62, 0.42, 0.20), (-118, 0.52, 0.22))

    def crown(a, t):
        q = dome(a, t, *shape)
        for angle, at, wide in dents:
            m = dome(angle, at, *shape)
            near = max(0, 1 - (q - m).length / wide)
            q = q - (m - Vector((0, 2.1, 0))).normalized() * 0.095 * near
        return q

    rows = [[] for _ in range(12)]
    for i, a in enumerate(stops):
        bite = 0.17 if i == 13 else 0.0
        wave = rng.uniform(-0.012, 0.012)
        ring = lambda much, y: tip(up(egg(a, much, much + 0.03, n=2.15), y))
        rim = tip(skull(a, 2.0, 0.035)).y + 0.02
        rows[0].append(up(skull(a, rim, -0.06), rim))
        rows[1].append(ring(0.70, 1.972))
        rows[2].append(ring(0.945 - bite, 1.967 + wave))
        rows[3].append(ring(0.985 - bite, 1.958 + wave))
        rows[4].append(ring(1.0 - bite, 1.995 + wave))
        rows[5].append(ring(0.965 - bite, 2.03 + wave))
        rows[6].append(ring(0.90 - bite * 0.6, 2.018 + wave * 0.5))
        rows[7].append(ring(0.725, 2.035))
        for r, t in ((8, 0.10), (9, 0.42), (10, 0.68), (11, 0.88)):
            rows[r].append(tip(crown(a, t)))
    hat.skin(rows, shade=lambda i, j: (0.6, 0.68, 0.75, 0.9, 1, 0.8, 0.85, 0.6, 1, 1, 1, 1)[i], lid=0.022)
    tin = hat.tree()
    for x, first in ((-0.30, -0.44), (0.0, -0.30), (0.30, -0.44)):
        line = []
        for k in range(10):
            z = first + (0.50 - first) * k / 9
            # It follows the tin, also down into a dent.
            q, out = on_dome(x, z, *shape)
            line.append(under(tin, tip(q), out))
        over_top(hat, line, lambda i: [(-0.058, -0.045), (-0.04, 0.05 if 0 < i < 9 else -0.02), (0.04, 0.05 if 0 < i < 9 else -0.02), (0.058, -0.045)], hide={3}, deep=lambda i, j: (0.75, 1, 0.75, 1)[j])
    # The lamp: a round can on a bracket, a cable over the hat and a battery behind.
    at = frame((0, 2.38, -0.80), (-1, 0, 0), (0, 1, 0.05))
    lamp.turn(at, [(0.09, -0.115), (0.165, -0.085), (0.195, -0.04), (0.195, 0.07), (0.218, 0.08), (0.218, 0.125), (0.195, 0.14), (0.152, 0.14), (0.146, 0.105)], 16, shades=[0.8, 0.9, 1, 0.6, 1, 1, 1, 0.45, 0.4], bottom=True)
    glass.turn(at, [(0.149, 0.11), (0.112, 0.135), (0.06, 0.152), (0.0, 0.157)], 14)
    lamp.stack(frame((0, 2.245, -0.675), (-1, 0, 0), (0, 1, 0.22)), [(0, -0.04), (0, 0.03), (0.015, 0.045)], [(-0.21, -0.075), (0.21, -0.075), (0.21, 0.02), (0.13, 0.11), (-0.13, 0.11), (-0.21, 0.02)], shades=[0.8, 1, 0.9])
    for x in (-0.165, 0.165):
        rivet(lamp, (x, 2.215, -0.722), (0, 0.1, -1), 0.07, 0.03, 6)
    cable = [(0.0, 2.565, -0.79), (0.05, 2.655, -0.70), (0.125, 2.672, -0.50)]
    for z in (-0.22, 0.08, 0.36):
        q, out = on_dome(0.145, z, *shape)
        cable.append(tip(q) + out * 0.032)
    q, out = on_dome(0.10, 0.52, *shape)
    cable.append(tip(q) + out * 0.05)
    lamp.tube(cable, 0.05, 5, 0.85)
    q, out = on_dome(0.0, 0.575, *shape)
    side = Vector((1, 0, 0))
    lamp.stack(frame(tip(q), side, out.cross(side)), [(0, -0.05), (0, 0.07), (0.025, 0.105)], [(a, b) for a, b in cut_box(0.30, 0.24, 0.05)], shades=[0.7, 1, 0.9])
    # A cloth over the neck. Its upper edge is tucked into the hat and presses on the head, it hangs in soft folds, and it is torn all around.
    line = [70, 78, 87, 97, 108, 120, 131, 142, 154, 166, 178, 190, 202, 214, 226, 238, 249, 260, 270, 279, 287]
    torn = [1.70, 1.50, 1.56, 1.37, 1.41, 1.32, 1.36, 1.30, 1.38, 1.31, 1.37, 1.30, 1.36, 1.315, 1.38, 1.33, 1.30, 1.39, 1.34, 1.52, 1.66]
    fan = [0.0, 0.008, 0.03, 0.055, 0.02, 0.0, 0.04, 0.065, 0.02, 0.0, 0.045, 0.06, 0.01, 0.0, 0.05, 0.055, 0.01, 0.04, 0.02, 0.006, 0.0]
    n, rows = len(line), []
    for k, t in enumerate((0.0, 0.16, 0.5, 0.82, 1.0)):
        row = []
        for i, a in enumerate(line):
            # The front edges slant back on their way down.
            lean = (9 if i < 3 else 4 if i < 5 else -9 if i > n - 4 else -4 if i > n - 6 else 0) * t
            top = tip((0, 2.055, skull(a, 2.0, 0.05).z)).y
            y = top + (torn[i] - top) * t
            press = between(t, [(0, 0.03), (0.16, 0.05), (0.5, 0.055), (1, 0.06)])
            q = skull(a + lean, max(1.74, y), press + 0.02) + toward(a + lean) * fan[i] * t ** 0.7
            row.append((up(q, y), toward(a + lean) + Vector((0, 0.25 if t < 0.1 else 0, 0))))
        rows.append(row)
    edge = lambda i, j: 0.10 if i == 0 or (j in (0, n - 1) and i < 4) else 0.045
    cloth.sheet(rows, edge, back=0.55, open_top=True, tint=lambda i, j: (0.72 if fan[j] < 0.015 and 0 < j < n - 1 else 1.0) * (0.8 if i == 4 else 1))
    return [hat, lamp, glass, cloth]


# ---- Switch: one switch too many


def chin_strap(piece, sign, start, wide=0.075, end=(0.50, 1.125, -0.41), shade=1.0):
    """From the side of a helmet to under the chin, where the collar hides its end."""
    a, d = Vector(start), Vector(end)
    path = []
    for t in (0, 0.25, 0.5, 0.75, 1.0):
        q = a.lerp(d, t)
        angle = math.degrees(math.atan2(q.x, -q.z))
        p, near = skull(angle, q.y, 0.036), skull(angle, q.y - 0.03, 0.036)
        out = Vector((p.x, 0, p.z)).normalized() + Vector((0, (near - p).length * -1.2 if q.y < 1.35 else 0, 0))
        path.append((p, out.normalized()))
    line = []
    for i, (p, out) in enumerate(path):
        way = (path[min(4, i + 1)][0] - path[max(0, i - 1)][0]).normalized()
        flip = lambda v: Vector((sign * v.x, v.y, v.z))
        line.append((flip(p), flip(way.cross(out).normalized()), flip(out)))
    h = wide / 2
    piece.sweep(line, [(-h, -0.075), (-h * 0.8, 0.018), (h * 0.8, 0.018), (h, -0.075)], shade, hide={3})
    return line


def switch():
    pot, base = Piece("Head", "Helmet", "#5B5F63"), Piece("Head", "Base", "#2A2B2E")
    blades, grip = Piece("Head", "Blades", "#B9743A"), Piece("Head", "Grip", "#E0B23A", smooth=70)
    slope = lambda q, y: y - 0.06 * (1 + q[2] / 0.72)
    shape = (0.70, 0.72, 2.06, 2.51)
    dent = Vector((-0.40, 2.44, 0.10))
    stops = spread(26)
    rows = [[] for _ in range(6)]
    for a in stops:
        q = egg(a, 0.70, 0.72)
        rows[0].append(up(skull(a, slope(q, 2.03), -0.06), slope(q, 2.02)))
        rows[1].append(up(q * 0.985, slope(q, 2.0)))
        for r, t in ((2, 0.06), (3, 0.38), (4, 0.64), (5, 0.86)):
            p = dome(a, t, *shape)
            near = max(0, 1 - (p - dent).length / 0.24)
            rows[r].append(p + Vector((0.6, -0.8, 0)) * 0.10 * near)
    pot.skin(rows, lid=0.01, shade=lambda i, j: (0.5, 0.8, 1, 1, 1, 1)[i])
    steel = pot.tree()
    # The weld where the two halves meet: a row of beads, from behind the band in front to behind the band at the back.
    line = [dome(0, t, *shape) for t in (0.0, 0.16, 0.30, 0.44, 0.58, 0.72, 0.86)] + [Vector((0, 2.522, 0))]
    line += [Vector((0, q.y, -q.z)) for q in reversed(line[:-1])]
    over_top(pot, line, lambda i: [(-0.05 + 0.012 * (i % 2), -0.03), (-0.018, 0.042 - 0.018 * (i % 2)), (0.018, 0.042 - 0.018 * (i % 2)), (0.05 - 0.012 * (i % 2), -0.03)], hide={3}, deep=lambda i, j: 0.95 if i % 2 else 0.8)
    # The band with its rivets.
    ring = spread(26, 0.5)
    pot.sweep([(up(egg(a, 0.70, 0.72), slope(egg(a, 0.70, 0.72), 2.10)), (0, 1, 0), toward(a)) for a in ring], [(-0.088, -0.03), (-0.074, 0.044), (0.074, 0.044), (0.088, -0.03)], closed=True, hide={3}, deep=lambda i, j: (0.6, 1, 0.9, 1)[j])
    for a in spread(12, 0.5):
        q = egg(a, 0.70, 0.72)
        dome_head(pot, up(q + toward(a) * 0.04, slope(q, 2.10)), toward(a), 0.09, 0.032)
    # Sheet steel over the ears and the neck, cut away in front, where its edge touches the cheek.
    guard = [66, 78, 92, 108, 124, 142, 160, 180]
    guard += [360 - a for a in reversed(guard[:-1])]
    lows = [(66, 1.72), (78, 1.53), (108, 1.52), (124, 1.56), (180, 1.60)]
    path = [(egg(a, 0.655, 0.655, n=2.8), (0, 1, 0), toward(a)) for a in guard]

    def plate(i):
        low, top, q = between(fold(guard[i]), lows), slope(path[i][0], 2.06), path[i][0]
        inside = to_skull(guard[i], up(q, 1.75), 0, -0.05) if i in (0, len(guard) - 1) else 0
        return [(top, inside), (low, inside), (low - 0.012, 0.03), (low + 0.02, 0.05), (top, 0.035)]

    pot.sweep(path, plate, hide={4}, deep=lambda i, j: (0.5, 0.6, 0.8, 0.88, 1)[j])
    # A patch on the front left, held by four rivets.
    def on(u, v, w):
        q, out = on_dome(-0.33 - u * 0.96 + v * 0.05, -0.40 + v * 0.78 + u * 0.1, *shape)
        return (under(steel, q, out) or q) + out * w
    pot.stack(on, [(0, -0.04), (0, 0.028), (0.014, 0.04)], [(-0.145, -0.105), (0, -0.11), (0.15, -0.095), (0.14, 0), (0.145, 0.11), (0, 0.10), (-0.14, 0.10), (-0.15, 0)], shades=[0.6, 0.95, 0.88])
    for u, v in ((-0.105, -0.07), (0.105, -0.065), (0.10, 0.072), (-0.10, 0.068)):
        dome_head(pot, on(u, v, 0.038), on(u, v, 1) - on(u, v, 0), 0.066, 0.026)
    # The knife switch: a foot with two pairs of jaws, two copper blades and a cross grip. It leans to the pilot's right, and it is turned
    # around its own axis, so that the crossbar shows its length to the front and to the back.
    lean, spin = math.radians(25), math.radians(120)
    way, across, z = Vector((math.sin(lean), math.cos(lean), 0)), Vector((math.cos(lean), -math.sin(lean), 0)), Vector((0, 0, 1))
    along, across = z * math.cos(spin) + across * math.sin(spin), across * math.cos(spin) - z * math.sin(spin)
    foot = Vector((0.45, 2.42, 0.0))
    base.stack(frame(foot, along, across), [(0, -0.14), (0, 0.05), (0.03, 0.085)], cut_box(0.50, 0.44, 0.135), shades=[0.8, 1, 0.9])
    for d in (-0.105, 0.105):
        for k in (-1, 1):
            at = frame(foot + way * 0.075 + along * (d + k * 0.043), across, way)
            base.stack(at, [(0.006, -0.016), (0, 0), (0.006, 0.016)], [(-0.10, 0), (0.10, 0), (0.085, 0.11), (0.05, 0.145), (-0.05, 0.145), (-0.085, 0.11)], back=True)
        at = frame(foot + along * (d - 0.025), across, way)
        blades.stack(at, [(0.012, 0), (0, 0.012), (0, 0.038), (0.012, 0.05)], [(-0.08, 0.085), (0.08, 0.085), (0.08, 0.60), (0.05, 0.67), (-0.05, 0.67), (-0.08, 0.60)], back=True, shades=[0.8, 0.8, 0.8, 1])
    q = foot + way * 0.42
    blades.tube([q - along * 0.15, q + along * 0.15], 0.06, 6, 0.75, round_ends=False)
    top = foot + way * 0.685
    grip.tube([top + along * d for d in (-0.27, -0.235, -0.13, 0.0, 0.13, 0.235, 0.27)], [0.115, 0.18, 0.165, 0.135, 0.165, 0.18, 0.115], 10, round_ends=False)
    for d in (-0.185, 0.185):
        grip.turn(frame(top + along * d, way.cross(along), way), [(0.098, -0.018), (0.098, 0.018)], 10, 0.62, bottom=True)
    for s in (-1, 1):
        chin_strap(base, s, (0.66, 1.60, -0.17))
    return [pot, base, blades, grip]


# ---- Frost: from the cold yard


def lock(piece, root, middle, tip, out, wide, fat, dark=0.6):
    """One lock of fur, closed on all sides: a flat back from the root over its broadest place to the tip, and a ridge there, `fat` high.
    The root and the back lie in the fur below it, so there is never a slit between the two."""
    a, m, b, out = Vector(root), Vector(middle), Vector(tip), Vector(out).normalized()
    side = (b - a).cross(out).normalized() * wide / 2
    points = [a - side * 0.8, a + side * 0.8, m - side, m + out * fat, m + side * 0.92, b]
    piece.add(points, [(0, 3, 2), (0, 1, 3), (1, 4, 3), (2, 3, 5), (3, 4, 5), (0, 2, 5, 4, 1)], {5: 0.7}, tints=[dark, dark, 0.76, 0.88, 0.72, 1.0])


def frost():
    shell, fur, ice, badge = Piece("Head", "Shell", "#5A4132"), Piece("Head", "Fur", "#CDBFA6", smooth=80), Piece("Head", "Ice", "#BFE6EE"), Piece("Head", "Badge", "#7E8489")
    shape = (0.655, 0.665, 2.02, 2.665)
    rng = random.Random(12)
    stops = spread(24)
    rows = [[] for _ in range(6)]
    for a in stops:
        low = between(fold(a), [(60, 2.0), (75, 2.06), (110, 2.06), (125, 1.92)])
        # Soft leather in four panels, which sink in between the seams.
        puff = 0.02 * abs(math.sin(math.radians(2 * a)))
        rows[0].append(up(skull(a, low + 0.02, -0.06), low + 0.02))
        rows[1].append(up(egg(a, 0.655, 0.665), low))
        for r, t in ((2, 0.10), (3, 0.40), (4, 0.66), (5, 0.87)):
            q = dome(a, t, *shape)
            rows[r].append(q + toward(a) * puff * (1 if r < 5 else 0.3) + Vector((0, 0.03 * math.sin(4 * math.radians(a)) * (r == 3), 0)))
    shell.skin(rows, lid=0.012, shade=lambda i, j: (0.5, 0.8, 1, 1, 1, 1)[i])
    # Two seams cross on the top. Their ends lie under the fur and under the flaps.
    seam = [(-0.036, -0.03), (-0.02, 0.044), (0.02, 0.044), (0.036, -0.03)]
    half = [0.02, 0.13, 0.36, 0.60, 0.82]
    line = [dome(0, t, *shape) for t in half[1:]] + [dome(0, 1.0, *shape)] + [dome(180, t, *shape) for t in reversed(half)]
    over_top(shell, line, seam, hide={3}, deep=lambda i, j: (0.7, 0.9, 0.7, 1)[j])
    path = []
    for q in [dome(90, t, *shape) for t in half[1:]] + [dome(90, 1.0, *shape)] + [dome(270, t, *shape) for t in reversed(half[1:])]:
        path.append((q, Vector((0, 0, 1)), Vector((q.x * 0.9, (q.y - 2.02) * 1.05, 0)).normalized()))
    shell.sweep(path, seam, hide={3}, deep=lambda i, j: (0.7, 0.9, 0.7, 1)[j])

    def body(angles, outline):
        """The dense fur that the locks lie on: `outline` gives (height, how far out) at an angle, from the lower inner edge around the outside."""
        last = len(angles) - 1
        # The ends get low and sink into the hat or the flap.
        end = lambda i, y, r, rows: (rows[0][0] * 0.35 + rows[-2][0] * 0.65 + (y - rows[-2][0]) * 0.5, min(r, rows[0][1] + 0.01)) if i in (0, last) else (y, r)
        fur.sweep([(Vector(), (0, 1, 0), toward(a)) for a in angles], lambda i: [end(i, y, r, outline(angles[i])) for y, r in outline(angles[i])], 0.72, hide={len(outline(0)) - 1}, caps=(0, 0))

    def grow(angles, lies, y0, y1, wide, fat, free=0.0, lean=7, sink=0.035):
        """A row of locks from the height `y0` to `y1`. `lies(angle, height)` is how far out the fur below them is, and `free` how much
        further out the tip ends."""
        gap = abs(angles[1] - angles[0])
        for k, a in enumerate(angles):
            a += rng.uniform(-0.2, 0.2) * gap
            to = a + rng.uniform(-0.4, 1.0) * lean * (1 if k % 3 else -1) * 0.7
            top, low = y0(a) if callable(y0) else y0, y1(a) if callable(y1) else y1
            low = top + (low - top) * rng.uniform(0.86, 1.14)
            half, there = top + (low - top) * 0.5, a + (to - a) * 0.5
            at = lambda b, y, more: toward(b) * (lies(b, y) + more) + Vector((0, y, 0))
            lock(fur, at(a, top, -sink), at(there, half, -0.006), at(to, low, free), toward(a), wide * rng.uniform(0.88, 1.25), fat * rng.uniform(0.85, 1.2))

    row = lambda first, last, n, shift=0.0: [first + (last - first) * (k + shift) / (n - 1) for k in range(n - (1 if shift else 0))]
    # The roll over the forehead bends around the crown and ends beside it.
    crown = lambda a: math.hypot(*(lambda q: (q.x, q.z))(egg(a, 0.655, 0.665)))
    thick = lambda a: 1.0 - 0.45 * (abs((a + 180) % 360 - 180) / 60) ** 3
    front = [(2.02, 0.07), (2.08, 0.125), (2.17, 0.15), (2.27, 0.135), (2.34, 0.085), (2.375, 0.02)]
    over = lambda a, y: crown(a) + between(y, front) * thick(a)
    body([-64, -55, -41, -27, -13, 0, 13, 27, 41, 55, 64], lambda a: [(2.065, crown(a) - 0.07), *[(y, over(a, y)) for y in (2.03, 2.08, 2.17, 2.27, 2.34)], (2.375, crown(a) - 0.05), (2.30, crown(a) - 0.12)])
    grow(row(-58, 58, 13), over, 2.23, lambda a: 2.465 - 0.05 * (a / 57) ** 2, 0.19, 0.05, 0.04)
    grow(row(-56, 56, 12), over, 2.36, 2.115, 0.19, 0.05, 0.035)
    grow(row(-59, 59, 13), over, 2.215, 1.985, 0.18, 0.05, 0.02, 5)
    # The fur at the neck lies against the head and hangs down. It is thin where it meets the flaps, so that their leather lies further out.
    head = lambda a, gap: math.hypot(*(lambda q: (q.x, q.z))(skull(a, 1.8, gap)))
    fat_ = lambda a: between(fold(a), [(104, 0.40), (116, 0.55), (136, 1.0)])
    nape = lambda a, y: head(a, between(y, [(1.56, 0.075), (1.66, 0.125), (1.78, 0.15), (1.93, 0.145), (2.05, 0.09)]) * fat_(a))
    body([100, 112, 125, 138, 152, 166, 180, 194, 208, 222, 235, 248, 260], lambda a: [(1.58, head(a, -0.06)), *[(y, nape(a, y)) for y in (1.58, 1.66, 1.78, 1.93, 2.05)], (2.08, crown(a) - 0.05)])
    grow(row(113, 247, 14), nape, 2.085, 1.83, 0.19, 0.048, 0.03)
    grow(row(113, 247, 14, 0.5), nape, 1.945, 1.68, 0.19, 0.048, 0.03)
    grow(row(112, 248, 15), nape, 1.80, 1.52, 0.18, 0.048, 0.012, 5)
    # The flaps over the ears hang straight down: fur on the head, leather flat on the fur.
    # Each has a closed body of fur that goes 0.035 into the head, and the locks lie on it. The leather lies over all of it.
    for s in (-1, 1):
        at = lambda u, y, x: Vector((s * x, y, u))
        slab = [(-0.19, 2.11), (-0.265, 2.03), (-0.285, 1.90), (-0.28, 1.72), (-0.21, 1.57), (-0.10, 1.49), (0.03, 1.47), (0.15, 1.52), (0.25, 1.64), (0.285, 1.80), (0.265, 2.03), (0.19, 2.11)]
        fur.stack(lambda u, v, w: at(u, v, w), [(0, 0.545), (0, 0.635), (0.07, 0.695)], slab, shades=[0.78, 0.78, 0.72])
        # Locks that hang down the front edge and look ahead: across the thickness of the flap.
        for y, u, v, x, long in ((2.05, -0.275, -0.29, 0.635, 0.21), (1.90, -0.28, -0.29, 0.625, 0.22), (1.755, -0.275, -0.265, 0.635, 0.21), (1.645, -0.225, -0.165, 0.615, 0.20)):
            lock(fur, at(u + 0.04, y, x), at((u + v) / 2, y - long * 0.48, x + 0.005), at(v, y - long, x + rng.uniform(-0.02, 0.02)), (0.12 * s, 0, -1), 0.125, 0.04)
        # Locks all around, from under the leather over the edge.
        ring = [(-0.265, 1.98, -1, -0.7), (-0.275, 1.85, -1, -0.75), (-0.27, 1.72, -1, -0.9), (-0.215, 1.60, -0.75, -1), (-0.125, 1.52, -0.4, -1), (-0.03, 1.485, -0.05, -1), (0.07, 1.50, 0.15, -1), (0.16, 1.55, 0.5, -1), (0.235, 1.65, 0.8, -0.9), (0.275, 1.79, 1, -0.7)]
        for u, y, du, dy in ring:
            way = Vector((du + rng.uniform(-0.2, 0.2), dy + rng.uniform(-0.15, 0.15))).normalized()
            free = rng.uniform(0.075, 0.115)
            put = lambda t, x: at(u + way.x * t, y + way.y * t, x)
            # On the front edge they lie flatter, so that the leather makes one clean line beside them.
            flat = 0.018 if du == -1 else 0
            lock(fur, put(-0.13, 0.65), put(-0.03, 0.672 - flat), put(free, 0.612), (s, 0, 0.25 * du), rng.uniform(0.17, 0.20), 0.052 - flat * 0.5)
        leather = [(-0.185, 2.20), (-0.20, 1.88), (-0.14, 1.70), (0.0, 1.615), (0.14, 1.70), (0.20, 1.88), (0.185, 2.20)]
        tilt = lambda u, v, w: at(u * s, v, between(v, [(1.6, 0.722), (2.06, 0.71), (2.20, 0.66)]) + w)
        shell.stack(tilt, [(0, -0.05), (0, 0.02), (0.022, 0.045)], leather, shades=[0.6, 0.9, 1], lid=[(0, 1, 5, 6), (1, 2, 3, 4, 5)])
        for u in (-0.10, 0.10):
            rivet(shell, tilt(u, 2.05, 0.035), (s, 0.1, 0), 0.075, 0.02, 6, 0.62)
        # Ice on the locks.
        for u, y, x, long_ in ((-0.13, 1.475, 0.645, 0.19), (0.05, 1.46, 0.645, 0.16)):
            icicle(ice, (s * x, y, u), long_)
        icicle(ice, (s * 0.60, 2.03, -0.50), 0.21)
    icicle(ice, (0.17, 1.60, 0.735), 0.19)
    flat = frame((0, 2.215, -0.868), (-1, 0, 0), (0, 1, 0.12))
    bent = lambda u, v, w: flat(u, v, w - 0.35 * u * u + 0.10 * max(0, v - 0.05))
    badge.turn(bent, [(0.13, -0.05), (0.13, 0.012), (0.115, 0.026), (0.088, 0.026), (0.078, 0.014)], 10, shades=[0.7, 1, 1, 0.7, 0.85], spin=0.5)
    return [shell, fur, ice, badge]


def icicle(piece, top, long):
    piece.turn(frame(top, (1, 0, 0), (0, 0, 1)), [(0.04, -0.03), (0.026, long * 0.45), (0.0, long)], 5, shades=[1, 0.92, 0.92])


# ---- Loom: mends


def loom():
    wrap, band = Piece("Head", "Wrap", "#B8842C", smooth=50), Piece("Head", "Band", "#7C2F22", smooth=50)
    needle, thread = Piece("Head", "Needle", "#A4AAAE"), Piece("Head", "Thread", "#D6CBB0")
    # The bulb, along a line from its lower edge (t 0) to the top (t 1).
    profile = [(0.0, 0.93, 0.0), (0.14, 0.985, 0.13), (0.30, 1.0, 0.33), (0.48, 0.955, 0.56), (0.64, 0.83, 0.75), (0.80, 0.58, 0.90), (0.92, 0.28, 0.98), (1.0, 0.0, 1.0)]
    edge = lambda a: between(fold(a), [(0, 2.02), (30, 2.02), (90, 1.86), (150, 1.71), (180, 1.70)])

    def bulb(a, t, more=0.0):
        wide, high = between(t, [(p[0], p[1]) for p in profile]), between(t, [(p[0], p[2]) for p in profile])
        low = edge(a)
        q = egg(a, 0.70, 0.735, n=2.2) * wide
        out = (toward(a) * max(0.02, between(t, [(0, 1), (0.3, 1), (0.55, 0.75), (0.8, 0.45), (1.0, 0.0)])) + Vector((0, between(t, [(0, -0.2), (0.3, 0.1), (0.55, 0.6), (0.8, 0.9), (1, 1)]), 0))).normalized()
        p = Vector((q.x, low + (2.80 - low) * high, q.z + 0.06 * high)) + out * more
        return p + toward(a) * max(0, 0.042 - off_head(p)) * 1.3

    # All lengths of cloth have their corners in the same directions, so that one always lies clearly on the other.
    stops = spread(18)
    wrap.skin([[bulb(a, t) for a in stops] for t in (0.10, 0.36, 0.62, 0.88)], shade=lambda i, j: 0.45, lid=0.03)
    # Three folded lengths lean one way and lie below, three lean the other way and lie on top of them.
    below, above = (0.09, 35), (0.10, 215)
    for (tilt, turn), middle, wide, low, high in (
        (below, 0.27, 0.225, -0.07, 0.034), (below, 0.50, 0.215, -0.07, 0.034), (below, 0.735, 0.20, -0.07, 0.034),
        (above, 0.385, 0.165, -0.06, 0.088), (above, 0.625, 0.16, -0.06, 0.088), (above, 0.86, 0.17, -0.06, 0.082),
    ):  # fmt: skip
        points, faces, tone = [], [], {}
        for a in stops:
            m = middle + tilt * (1 - 0.5 * max(0, middle - 0.6)) * math.cos(math.radians(a - turn))
            for d, o in ((-0.5, low), (-0.44, high - 0.008), (0.02, high - 0.026), (0.36, high), (0.5, low)):
                points.append(bulb(a, min(0.985, max(0.0, m + d * wide)), o))
        for k in range(len(stops)):
            n = (k + 1) % len(stops)
            for j in range(5):
                tone[len(faces)] = (0.62, 1.0, 0.86, 0.72, 1)[j] * (0.86 if middle in (0.27, 0.50, 0.735) else 1.0)
                faces.append((k * 5 + j, k * 5 + (j + 1) % 5, n * 5 + (j + 1) % 5, n * 5 + j))
        wrap.add(points, faces, tone, hidden={i for i in range(len(faces)) if i % 5 == 4})
    # A twisted band around the lower edge: a roll with slanted folds that lie on each other.
    ring = spread(22)
    middle = lambda a: up(egg(a, 0.70, 0.735, n=2.3) * 0.985, edge(a) + 0.085)
    band.sweep([(middle(a), (0, 1, 0), toward(a)) for a in ring], lambda i: [(-0.10, to_skull(ring[i], middle(ring[i]), -0.10, -0.05)), (-0.095, 0.04), (0.10, 0.045), (0.115, -0.03)], closed=True, hide={3}, deep=lambda i, j: (0.6, 0.7, 0.7, 1)[j])
    for a in spread(15, 0.5):
        rows = []
        for v, lean, wide, fat in ((-0.098, -8.5, 9.0, 0.03), (0.0, 0.0, 12.0, 0.082), (0.112, 9.0, 9.0, 0.03)):
            for d, o in ((-1.0, -0.005), (0.3, fat), (1.0, 0.012)):
                rows.append(middle(a + lean + d * wide) + toward(a + lean + d * wide) * (o + 0.012) + Vector((0, v, 0)))
        band.add(rows, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7), (0, 2, 1), (6, 7, 8), (0, 3, 6, 8, 5, 2)], {4: 0.7}, hidden={6}, tints=[0.62, 0.95, 0.7, 0.62, 1.0, 0.72, 0.62, 0.95, 0.7])
    # The knot on the pilot's left: a tight middle, and two loops of cloth that stand open.
    knot = Vector((-0.795, 2.09, -0.02))
    side = frame(knot, (0, 0, 1), (0, 1, 0))
    ribbon = lambda pts, across, wide, thick, shade: band.sweep(
        [(p, across, ((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).cross(Vector(across))).normalized()) for i, p in enumerate(pts)],
        lambda i: [(-wide[i] / 2, -thick / 2), (wide[i] / 2, -thick / 2), (wide[i] / 2, thick / 2), (-wide[i] / 2, thick / 2)], shade, deep=lambda i, j: (0.62, 0.9, 1.0, 0.9)[j])  # fmt: skip
    for angle, long, tip in ((112, 0.31, 0.12), (12, 0.27, 0.10)):
        c, d = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        pts = [side(c * r, d * r, h) for r, h in ((0.02, 0.0), (0.45 * long, -0.045), (0.85 * long, -0.03), (long, 0.045), (0.88 * long, tip), (0.45 * long, tip + 0.005), (0.02, 0.055))]
        # An even curve through these points, with most of its corners where the loop turns.
        broad = (0.09, 0.17, 0.20, 0.20, 0.20, 0.17, 0.09)
        curve, wide = [], []
        for u in (0, 1, 1.7, 2.3, 2.7, 3.1, 3.6, 4.2, 5, 6):
            i = min(5, int(u))
            t, (p0, p1, p2, p3) = u - i, (pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(6, i + 2)])
            curve.append((p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t * t + (p1 * 3 - p0 - p2 * 3 + p3) * t**3) / 2)
            wide.append(broad[i] + (broad[i + 1] - broad[i]) * t)
        ribbon(curve, (side(-d, c, 0) - side(0, 0, 0)).normalized(), wide, 0.034, 0.95)
    lump = [(-0.075, -0.10), (0.06, -0.115), (0.115, -0.03), (0.095, 0.085), (-0.03, 0.105), (-0.11, 0.045)]
    band.stack(side, [(0, -0.06), (-0.012, 0.045), (0.02, 0.09), (0.05, 0.10)], lump, shades=[0.75, 0.95, 1, 1])
    band.stack(lambda u, v, w: side(u, v, w), [(0, 0.06), (0.012, 0.112)], [(-0.035, -0.115), (0.02, -0.12), (0.05, 0.105), (-0.005, 0.11)], shades=[0.6, 0.85])
    # One tail hangs down in front of the shoulder. Its broad side looks ahead, with a fold along it and a torn end.
    turn = math.radians(18)
    broad, ahead = Vector((-math.cos(turn), 0, math.sin(turn))), Vector((-math.sin(turn), 0, -math.cos(turn)))
    tail = [((-0.80, 2.03, -0.045), 0.13), ((-0.80, 1.87, -0.085), 0.21), ((-0.785, 1.68, -0.07), 0.245), ((-0.80, 1.50, -0.095), 0.25)]
    rows = []
    for k, (q, wide) in enumerate(tail):
        rows.append([(Vector(q) + broad * wide * u + ahead * o * (0.6 if k == 0 else 1), ahead) for u, o in ((-0.5, 0.0), (-0.12, 0.03), (0.02, -0.018), (0.5, 0.022))])
    end, drop = rows[-1], (0.07, 0.19, 0.075, 0.13)
    rows.append([(p - Vector((0, d, 0)), o) for (p, o), d in zip(end, drop)])
    band.sheet(rows, 0.036, 1.0, back=0.85, tint=lambda i, j: (0.95, 1.0, 0.55, 0.95)[j])
    # The needle goes through the top of the wrap from side to side: a long point, a broad eye, and a thread that runs back into the cloth.
    a, b = Vector((1.06, 2.33, -0.06)), Vector((-0.60, 3.17, -0.06))
    way = (b - a).normalized()
    needle.tube([a, a.lerp(b, 0.13), a.lerp(b, 0.86)], [0.012, 0.088, 0.10], 6, round_ends=False)
    at = frame(b - way * 0.09 + Vector((0, 0, 0.032)), way.cross(Vector((0, 0, 1))) * -1, way)
    eye = [(0.044, -0.075), (0.052, 0.0), (0.042, 0.075), (0, 0.095), (-0.042, 0.075), (-0.052, 0.0), (-0.044, -0.075)]
    needle.stack(at, [(0.014, -0.064), (0, -0.048), (0, -0.016), (0.014, 0.0)], [(-0.045, -0.19), (0.045, -0.19), (0.115, -0.07), (0.12, 0.06), (0.065, 0.165), (-0.065, 0.165), (-0.12, 0.06), (-0.115, -0.07)], [eye], shades=[1, 1, 1, 1], back=True, tight=0.4)
    coil = [(0.055, -0.085)]
    for i in range(4):
        coil += [(0.10, -0.062 + i * 0.042), (0.076, -0.041 + i * 0.042)]
    coil.append((0.05, 0.10))
    thread.turn(frame(a.lerp(b, 0.755), Vector((0, 0, 1)), way.cross(Vector((0, 0, 1)))), coil, 7, shades=[0.8] + [0.95, 0.7] * 4 + [0.8], bottom=True)
    cloth = wrap.tree()
    on = lambda x, y, by: under(cloth, (x, y, -0.6), (0, 0, -1), by)
    hole, end = at(0, 0.0, -0.032), on(-0.30, 2.62, -0.05)
    hang = [hole.lerp(end, t) + Vector((0.09 * math.sin(math.pi * t) - 0.03, 0, 0)) + Vector((0, -0.10, -0.07)) * math.sin(math.pi * t) for t in (0.12, 0.4, 0.7)]
    thread.tube([hole + Vector((0.02, 0.05, 0.05)), hole + Vector((-0.02, -0.01, -0.055)), *hang, end, on(-0.27, 2.56, 0.05)], 0.038, 4, 0.95, round_ends=False)
    # Three stitches where the cloth was torn.
    for x in (-0.17, -0.055, 0.06):
        p, q = on(x - 0.022, 2.515, -0.018), on(x + 0.022, 2.585, -0.018)
        thread.tube([p + Vector((-0.004, 0, 0.07)), p, q, q + Vector((0.004, -0.01, 0.07))], 0.038, 4, 0.95, round_ends=False)
    return [wrap, band, needle, thread]


# ---- Jinx: number thirteen


def spanner():
    """The outline of an open spanner that stands on its foot, 0.9 high."""
    return [(-0.075, -0.05), (-0.04, -0.09), (0.04, -0.09), (0.075, -0.05), (0.078, 0.08), (0.068, 0.42), (0.10, 0.52), (0.205, 0.60), (0.205, 0.78), (0.125, 0.845), (0.088, 0.80), (0.078, 0.66), (0.04, 0.625), (-0.04, 0.625), (-0.078, 0.66), (-0.082, 0.79), (-0.13, 0.82), (-0.205, 0.74), (-0.205, 0.60), (-0.10, 0.52), (-0.068, 0.42), (-0.078, 0.08)]


def jinx():
    # The color of the chipped edges. The shell itself is darker.
    helmet, horns = Piece("Head", "Helmet", "#565365", smooth=56), Piece("Head", "Horns", "#92989C")
    staples, strap = Piece("Head", "Staples", "#D8CBAE"), Piece("Head", "Strap", BOOT)
    paint, bare = 0.27, 0.62
    shape = (0.75, 0.76, 2.0, 2.54)
    low = lambda a: between(fold(a), [(46.5, 2.005), (51, 1.80), (56, 1.60), (62, 1.44), (70, 1.37), (110, 1.36), (140, 1.40), (180, 1.44)])
    half = [0, 12, 24, 35, 46.5, 51, 56, 62, 70, 84, 100, 116, 134, 150, 165, 180]
    stops = half + [360 - a for a in reversed(half[1:-1])]
    rows, rim = [[] for _ in range(7)], []
    for a in stops:
        y = low(a)
        full = egg(a, 0.75, 0.76)
        tuck = 1 - 0.05 * max(0, (1.75 - y) / 0.4)
        rows[0].append(up(skull(a, max(1.40, y), -0.06), y + 0.02))
        rows[1].append(up(full * 0.985 * tuck, y))
        rows[2].append(up(full * (tuck + 1) / 2, y + (2.02 - y) * 0.45))
        for r, t in ((3, 0.05), (4, 0.36), (5, 0.62), (6, 0.85)):
            rows[r].append(dome(a, t, *shape, n=2.4))
        rim.append(up(full * tuck * 1.005, y + 0.01))
    helmet.skin(rows, lid=0.045, shade=lambda i, j: paint * (0.5, 0.9, 1, 1, 1, 1, 1)[i])
    shell = helmet.tree()
    # The crack, from the opening to the top: chipped paint on both sides of a dark gap.
    crack = [(-0.185, -0.80), (-0.27, -0.70), (-0.13, -0.62), (-0.27, -0.50), (-0.10, -0.37), (-0.21, -0.22), (-0.09, -0.05)]
    helmet.cut(groove(crack, shape, shell, 0.12, 0.016, 1.0))
    helmet.cut(groove(crack, shape, shell, 0.08, 0.07, 0.02, sharp=True))
    # The rolled rim runs around the face and along the whole lower edge, a little proud of the shell.
    path = []
    for i, p in enumerate(rim):
        ahead = (rim[(i + 1) % len(rim)] - rim[i - 1]).normalized()
        out = toward(stops[i])
        side = out.cross(ahead).normalized()
        path.append((p, side, ahead.cross(side).normalized()))
    turn = 1 if path[0][1].y > 0 else -1
    helmet.sweep(path, [(turn * 0.040, 0.022), (turn * 0.008, 0.042), (-turn * 0.032, 0.026), (-turn * 0.036, -0.022), (0, -0.042)], closed=True, shade=bare, deep=lambda i, j: (0.8, 1, 0.75, 0.6, 1)[j])
    # Four staples hold it, spread over its whole length.
    for k, t, turn in ((0, 0.75, 10), (2, 0.35, -16), (3, 0.75, 12), (5, 0.45, -14)):
        (ax, az), (bx, bz) = crack[k], crack[k + 1]
        q, out = on_dome(ax + (bx - ax) * t, max(-0.745, az + (bz - az) * t), *shape, n=2.4)
        side = (Vector((math.cos(math.radians(turn)), 0, math.sin(math.radians(turn)))) - out * out.x).normalized()
        cross = out.cross(side).normalized()
        path = [(q + side * d + out * h, cross, (out + side * (0.6 if d > 0 else -0.6)).normalized()) for d, h in ((-0.125, -0.05), (-0.115, 0.012), (0.115, 0.012), (0.125, -0.05))]
        staples.sweep(path, [(-0.028, -0.012), (-0.021, 0.03), (0.021, 0.03), (0.028, -0.012)], shade=1.0)
    # Thirteen strokes on the back, painted by hand: five, five and three.
    rng = random.Random(13)

    def stroke(a, b, wide=0.036):
        way = Vector((b[0] - a[0], b[1] - a[1])).normalized() * wide / 2
        line = [(a[0] + way.y, a[1] - way.x), (b[0] + way.y * 0.8, b[1] - way.x * 0.8), (b[0] - way.y * 0.8, b[1] + way.x * 0.8), (a[0] - way.y, a[1] + way.x)]
        staples.stack(lambda u, v, w: under(shell, (u, v, 0.7), (0, 0, 1), -w), [(0, -0.03), (0.006, 0.029)], line, shades=[0.8, 0.93])

    for left, base, count in ((-0.40, 2.03, 5), (0.06, 2.05, 5), (-0.17, 1.73, 3)):
        for i in range(min(count, 4)):
            u = left + i * 0.085
            stroke((u + rng.uniform(-0.01, 0.01), base + rng.uniform(-0.015, 0.015)), (u + rng.uniform(-0.02, 0.02), base + 0.21 + rng.uniform(-0.02, 0.02)))
        if count == 5:
            staples.stack(lambda u, v, w: under(shell, (u, v, 0.7), (0, 0, 1), -w), [(0, -0.03), (0.006, 0.052)], [(left - 0.055, base + 0.03), (left + 0.31, base + 0.155), (left + 0.30, base + 0.19), (left - 0.065, base + 0.065)], shades=[0.7, 1.0])
    # Two spanners for horns. The left one hangs a little further out.
    for s, lean in ((1, 21), (-1, 26)):
        foot = Vector((s * 0.735, 2.20, -0.02))
        up_, face = Vector((s * math.sin(math.radians(lean)), math.cos(math.radians(lean)), 0)), Vector((s * 0.42, 0, -1)).normalized()
        side = up_.cross(face).normalized()
        face = side.cross(up_).normalized()
        at = frame(foot + face * -0.045, side, up_)
        out = at(0, 0, 1) - at(0, 0, 0)
        horns.stack(lambda u, v, w: at(u, v + 0.02, w), [(0.016, 0), (0, 0.018), (0, 0.072), (0.016, 0.09)], spanner(), shades=[0.85, 0.85, 0.85, 1], back=True)
        boss = frame(foot - out * 0.09, side, up_)
        horns.turn(boss, [(0.115, 0), (0.115, 0.046)], 8, 0.7, bottom=True)
        bolt(horns, at(0, 0.02, 0.09), out, 0.11, 0.045, 6, 0.8)
        horns.turn(ear(s, 2.18, -0.02, 0.635), [(0.13, 0), (0.115, 0.055), (0.07, 0.075)], 8, 0.6)
    for s in (-1, 1):
        line = chin_strap(strap, s, (0.64, 1.44, -0.22), 0.085)
        if s > 0:
            q, across, out = line[1]
            at = frame(q + out * 0.022 + (line[2][0] - q) * 0.45, across, out.cross(across))
            strap.stack(at, [(0, -0.03), (0.01, 0.026)], cut_box(0.15, 0.13, 0.02), [[(-0.04, -0.03), (-0.04, 0.03), (0.04, 0.03), (0.04, -0.03)]], shades=[0.9, 1], tight=0.3)
    return [helmet, horns, staples, strap]


def groove(line, shape, tree, wide, deep, shade, sharp=False):
    """A knife along a zigzag over a dome. It lies on the faces of the shell, and it gets narrow at its end. A sharp one leaves no floor that could shine."""
    knife = Piece("Head", "cut", "#000000")
    points = []
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        points += [(ax, az), ((ax + bx) / 2, (az + bz) / 2)]
    points.append(line[-1])
    path = []
    for i, (x, z) in enumerate(points):
        if z < -0.735:
            # Below the edge of the dome the shell stands upright.
            q, out = up(egg(math.degrees(math.atan2(x, 0.75)), *shape[:2]), 2.0 if i == 0 else 2.05), toward(math.degrees(math.atan2(x, 0.75)))
        else:
            q, out = on_dome(x, z, *shape, n=2.4)
        q = under(tree, q, out) or q
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        way = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        path.append((q, way.cross(out).normalized(), out))
    last = len(points) - 1
    much = lambda i: between(last - i, [(0, 0.15), (2, 0.8), (3, 1.0)])
    if sharp:
        half = lambda i: wide / 2 * much(i) * (deep + 0.05) / deep
        knife.sweep(path, lambda i: [(0, -deep), (half(i), 0.05), (-half(i), 0.05)], shade)
        return knife
    knife.sweep(path, lambda i: [(-wide / 2 * much(i) * 0.8, -deep), (wide / 2 * much(i) * 0.8, -deep), (wide / 2 * much(i) * 1.1, 0.05), (-wide / 2 * much(i) * 1.1, 0.05)], shade)
    return knife


# ---- Arc: welds


def arc():
    # The mask has the color of the bare metal at its worn edges, the straps have the color of the cap under them. Both are darker elsewhere.
    mask, front = Piece("Head", "Mask", "#6A6E77", smooth=40), Piece("Head", "Frame", "#B65A22")
    window, straps = Piece("Head", "Window", "#5CC6DE"), Piece("Head", "Straps", "#75563A")
    paint, belt = 0.235, 0.30
    # Three upright lines on each side: beside the window, at the corner and at the ear. Rows from the chin to the forehead.
    beside = [(0.36, 1.24, -0.80), (0.42, 1.44, -0.875), (0.445, 1.70, -0.92), (0.43, 2.0, -0.87), (0.40, 2.22, -0.75), (0.36, 2.42, -0.55)]
    corner = [(0.595, 1.33, -0.565), (0.67, 1.48, -0.55), (0.69, 1.70, -0.54), (0.685, 1.98, -0.515), (0.63, 2.19, -0.44), (0.545, 2.35, -0.33)]
    # The sides come in a little to the back. If they ran straight, a face seen from ahead would lie on its edge and flash.
    behind = [(0.668, 1.53, -0.14), (0.668, 1.60, -0.06), (0.668, 1.74, -0.05), (0.668, 1.95, -0.05), (0.655, 2.09, -0.07), (0.625, 2.19, -0.13)]
    rows = []
    for (a, b, c) in zip(beside, corner, behind):
        a, b, c = Vector(a), Vector(b), Vector(c)
        m = Vector((0, a.y, a.z - 0.012))
        right = [m.lerp(a, 0.90), a.lerp(b, 0.16), a.lerp(b, 0.88), b.lerp(c, 0.10), c]
        rows.append([Vector((-q.x, q.y, q.z)) for q in reversed(right)] + right)
    wide, tall = len(rows[0]), len(rows)
    inner = []
    for row in rows:
        inner.append([Vector((q.x * (1 - 0.055 / max(0.3, math.hypot(q.x, q.z))), q.y, q.z * (1 - 0.055 / max(0.3, math.hypot(q.x, q.z))))) for q in row])
    points = [q for r in rows for q in r] + [q for r in inner for q in r]
    faces, tone = [], {}
    back = wide * tall
    for i in range(tall - 1):
        for j in range(wide - 1):
            tone[len(faces)] = paint
            faces.append((i * wide + j, i * wide + j + 1, (i + 1) * wide + j + 1, (i + 1) * wide + j))
            tone[len(faces)] = paint * 0.5
            faces.append((back + i * wide + j, back + (i + 1) * wide + j, back + (i + 1) * wide + j + 1, back + i * wide + j + 1))
    around = [(0, j) for j in range(wide)] + [(i, wide - 1) for i in range(1, tall)] + [(tall - 1, j) for j in range(wide - 2, -1, -1)] + [(i, 0) for i in range(tall - 2, 0, -1)]
    for k, (i, j) in enumerate(around):
        a, b = around[(k + 1) % len(around)]
        tone[len(faces)] = paint * 1.5
        faces.append((i * wide + j, a * wide + b, back + a * wide + b, back + i * wide + j))
    mask.add(points, faces, tone)
    shell = mask.tree()

    def face(u, v, w):
        """A point on the front of the mask, u to the pilot's left."""
        z = between(v, [(q[1], q[2] - 0.012) for q in beside])
        t = 0.02
        lean = (between(v + t, [(q[1], q[2]) for q in beside]) - between(v - t, [(q[1], q[2]) for q in beside])) / (2 * t)
        n = Vector((0, lean, -1)).normalized()
        return Vector((-u, v, z)) + n * w

    # A raised plate on the forehead, and two slots to breathe through.
    mask.stack(face, [(0, -0.01), (0, 0.022), (0.016, 0.038)], [(-0.21, 2.075), (0.21, 2.075), (0.255, 2.14), (0.255, 2.215), (0.19, 2.36), (-0.19, 2.36), (-0.255, 2.215), (-0.255, 2.14)], shades=[paint * 0.8, 0.62, paint * 1.15])
    for y in (1.395, 1.315):
        w = 0.25 if y > 1.35 else 0.21
        slot = [(-w + 0.03, y - 0.014), (-w + 0.03, y + 0.014), (w - 0.03, y + 0.014), (w - 0.03, y - 0.014)]
        mask.stack(face, [(0, -0.01), (0.006, 0.026)], [(-w, y - 0.03), (w, y - 0.03), (w + 0.01, y), (w, y + 0.03), (-w, y + 0.03), (-w - 0.01, y)], [slot], shades=[0.35, 0.42], tight=0.3)
        mask.stack(face, [(0, -0.005), (0, 0.021)], list(reversed(slot)), shades=[0.04, 0.04])
    # Wear: drops of weld that burned in, and scratches down to the metal.
    for x, y, r in ((-0.52, 1.44, 0.034), (-0.46, 1.36, 0.026), (0.30, 2.10, 0.03), (0.53, 2.06, 0.036), (0.47, 2.16, 0.024), (-0.36, 2.12, 0.026), (0.60, 1.50, 0.028)):
        way = Vector((x * 0.9, 0, -1)).normalized()
        q = under(shell, (x, y, -0.7), way)
        if q:
            rivet(mask, q, way, r * 2, r * 0.8, 5, 0.75)
    raised = lambda u, v, w: face(u, v, 0.038 + w)
    side_on = lambda u, v, w: (lambda way: under(shell, (u, v, -0.6), way) + way * w)(Vector((u * 0.8, 0.45, -1)).normalized())
    for lay, a, b, wide in ((raised, (-0.13, 2.31), (0.12, 2.17), 0.032), (raised, (-0.02, 2.31), (0.15, 2.215), 0.026), (side_on, (-0.36, 2.29), (-0.52, 2.03), 0.034), (side_on, (-0.43, 2.27), (-0.53, 2.11), 0.026)):
        a, b = Vector(a), Vector(b)
        across = Vector((-(b - a).y, (b - a).x)).normalized() * wide / 2
        mask.stack(lay, [(0, -0.02), (0.004, 0.02)], [tuple(a), tuple(a.lerp(b, 0.4) + across), tuple(b), tuple(a.lerp(b, 0.6) - across)], shades=[0.6, 0.9])
    # The window in its frame, with a hinge above it.
    at = frame((0, 1.70, -0.90), (-1, 0, 0), (0, 1, 0))
    hole = [(-0.375, -0.18), (-0.42, -0.135), (-0.42, 0.135), (-0.375, 0.18), (0.375, 0.18), (0.42, 0.135), (0.42, -0.135), (0.375, -0.18)]
    front.stack(at, [(0, -0.03), (0, 0.055), (0.02, 0.08)], cut_box(1.02, 0.54, 0.085), [hole], shades=[0.7, 0.9, 1], tight=0.5)
    window.stack(at, [(-0.012, 0.0), (-0.012, 0.03), (0.06, 0.048)], list(reversed(hole)), shades=[0.8, 0.9, 1])
    for u in (-0.435, 0.435):
        for v in (-0.205, 0.205):
            rivet(front, at(u, v, 0.078), (0, 0, -1), 0.075, 0.028, 5, 0.75)
    front.tube([at(-0.40, 0.29, 0.025), at(0.40, 0.29, 0.025)], 0.085, 6, 0.85)
    for u in (-0.24, 0.24):
        front.tube([at(u - 0.07, 0.29, 0.025), at(u + 0.07, 0.29, 0.025)], 0.112, 6, 1.0, round_ends=False)
    # The knobs that tighten the straps.
    notch = lambda i: 0.86 if i % 2 else 1.0
    for s in (-1, 1):
        front.turn(ear(s, 1.86, -0.015), [(0.10, 0.62), (0.19, 0.725), (0.19, 0.80), (0.15, 0.835), (0.07, 0.835), (0.06, 0.81)], 12, shades=[0.55, 0.9, 1, 1, 0.6, 0.65], wide=notch)
    knob = frame((0, 1.86, 0.712), (1, 0, 0), (0, 1, 0))
    front.turn(knob, [(0.14, -0.01), (0.14, 0.055), (0.11, 0.085), (0.05, 0.085)], 12, shades=[0.8, 1, 1, 0.65], wide=notch)
    # A leather cap under the straps: four panels, a sewn edge, and a flap that keeps the sparks off the neck.
    stops = [0, 24, 41, 57, 76, 92, 104, 116, 128, 139, 151, 165, 180]
    stops += [360 - a for a in reversed(stops[1:-1])]
    rng = random.Random(6)
    seams = (128, 180)
    low = lambda a: between(fold(a), [(45, 1.95), (78, 1.66), (104, 1.62), (116, 1.40), (138, 1.345), (180, 1.33)]) + rng.uniform(-0.012, 0.012)
    rows = [[] for _ in range(6)]
    for a in stops:
        y = low(a)
        puff = -0.012 if round(fold(a)) in seams else 0.0
        flare = 0.03 if fold(a) > 110 else 0.0
        rows[0].append(skull(a, y + 0.015, -0.05))
        # The edge is turned in and lies on the skin.
        rows[1].append(skull(a, y, 0.012))
        rows[2].append(up(skull(a, max(1.55, y), 0.042 + flare * 0.8), y + 0.055))
        rows[3].append(skull(a, max(1.72, y + 0.06), 0.06 + puff))
        rows[4].append(skull(a, 2.03, 0.07 + puff))
        rows[5].append(skull(a, 2.205, 0.078 + puff * 0.7))
    straps.skin(rows, lid=0.018, shade=lambda i, j: (0.4, 0.62, 1, 1, 1, 1)[i], tint=lambda i, j: 0.55 if round(fold(stops[j])) in seams else (0.72 if i == 2 else 1.0))
    leather = [(-0.10, -0.06), (-0.092, 0.03), (-0.066, 0.042), (0.066, 0.042), (0.092, 0.03), (0.10, -0.06)]
    # The straps: one around the back of the head, one over the top, and a piece that joins them. They press on the cap.
    line = [84, 98, 112, 122, 130, 138, 146, 156, 168, 180]
    line += [360 - a for a in reversed(line[:-1])]
    path = [(skull(a, 1.86, 0.055), (0, 1, 0), toward(a)) for a in line]
    straps.sweep(path, leather, belt, hide={5}, deep=lambda i, j: (0.7, 0.85, 1, 0.85, 0.7, 1)[j])
    over = [(0, 2.36, -0.555), (0, 2.262, -0.38)]
    for deg in (62, 80, 90, 100, 118, 136, 156, 180):
        a = math.radians(deg)
        z, y = -math.cos(a), math.sin(a)
        r = HEAD_ROUND + 0.056
        over.append(Vector((0, 1.817 + r * y, (0.22 if z > 0.0 else -0.22 if z < 0 else 0) + r * z)))
    over_top(straps, over, [(-0.09, -0.06), (-0.083, 0.03), (-0.06, 0.042), (0.06, 0.042), (0.083, 0.03), (0.09, -0.06)], hide={5}, shade=belt, deep=lambda i, j: (0.7, 0.85, 1, 0.85, 0.7, 1)[j])
    at = frame((0, 1.88, 0.672), (1, 0, 0), (0, 1, 0))
    straps.stack(at, [(0, -0.04), (0, 0.016), (0.018, 0.032)], [(-0.24, -0.11), (0.24, -0.11), (0.24, 0.085), (0.125, 0.12), (0.115, 0.20), (-0.115, 0.20), (-0.125, 0.12), (-0.24, 0.085)], shades=[belt * 0.8, belt * 1.1, belt * 1.25])
    for u in (-0.19, 0.19):
        rivet(straps, at(u, -0.015, 0.03), (0, 0, 1), 0.075, 0.02, 6, 0.8)
    # Coarse stitches where the flap is sewn on.
    cap = straps.tree()
    hem = [116, 128, 139, 150, 165, 180]
    hem += [360 - a for a in reversed(hem[:-1])]
    edge = lambda a: under(cap, up(toward(a) * 0.7, 1.60), toward(a))
    straps.sweep([(edge(a), (0, 1, 0), toward(a)) for a in hem], [(-0.022, -0.03), (-0.012, 0.018), (0.012, 0.018), (0.022, -0.03)], belt * 0.8, hide={3}, caps=(0, 0))
    for a in (122, 136, 150, 166, 194, 210, 224, 238):
        straps.stack(frame(edge(a), Vector((0, 1, 0)).cross(toward(a)), (0.05, 1, 0)), [(0, -0.04), (0.006, 0.034)], [(-0.017, -0.062), (0.017, -0.062), (0.017, 0.062), (-0.017, 0.062)], shades=[0.45, 0.5])
    return [mask, front, window, straps]


HEADS = {"Echo": echo, "Relay": relay, "Silt": silt, "Switch": switch, "Frost": frost, "Loom": loom, "Jinx": jinx, "Arc": arc}




# ---------------------------------------------------------------- the body, only to look at


def rounded(size, r, steps=5):
    """A box with round edges, as points and faces."""
    half = [s / 2 - r for s in size]
    points, faces, index = [], [], {}

    def point(d):
        key = tuple(round(c, 5) for c in d)
        if key not in index:
            n = Vector(d)
            core = Vector([max(-h, min(h, c * (h + r))) for h, c in zip(half, n)])
            way = Vector([c * (h + r) for h, c in zip(half, n)]) - core
            index[key] = len(points)
            points.append(core + (way.normalized() * r if way.length > 1e-6 else way))
        return index[key]

    marks = []
    for h in half:
        edge = h / (h + r)
        curve = [math.tan(math.pi / 4 * i / steps) for i in range(1, steps + 1)]
        marks.append([-edge - (1 - edge) * c for c in reversed(curve)] + [-edge, edge] + [edge + (1 - edge) * c for c in curve])
    for axis in range(3):
        a, b = (axis + 1) % 3, (axis + 2) % 3
        for sign in (-1, 1):
            for i in range(len(marks[a]) - 1):
                for j in range(len(marks[b]) - 1):
                    corners = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        d = [0, 0, 0]
                        d[axis], d[a], d[b] = sign, marks[a][i + di], marks[b][j + dj]
                        corners.append(point(d))
                    faces.append(corners if sign > 0 else corners[::-1])
    return points, faces


def public_mesh(path, size):
    """Reads a mesh of Roblox (version 2) and gives it the size that it has on the pilot."""
    raw = open(path, "rb").read()
    at = raw.index(b"\n") + 1
    head, wide = struct.unpack_from("<HB", raw, at)
    count, triangles = struct.unpack_from("<II", raw, at + 4)
    at += head
    points = [struct.unpack_from("<3f", raw, at + i * wide) for i in range(count)]
    at += count * wide
    faces = [struct.unpack_from("<3I", raw, at + i * 12) for i in range(triangles)]
    low, high = [min(p[i] for p in points) for i in range(3)], [max(p[i] for p in points) for i in range(3)]
    return [[(p[i] - (low[i] + high[i]) / 2) * size[i] / (high[i] - low[i]) for i in range(3)] for p in points], faces


def body(folder, colors):
    suit, legs, _, skin, hands, _ = colors
    for part, (mesh, middle, size) in BODY.items():
        points, faces = public_mesh(os.path.join(folder, mesh), size) if mesh else rounded(size, HEAD_ROUND)
        made = bmesh.new()
        verts = [made.verts.new(blender([a + b for a, b in zip(p, middle)])) for p in points]
        for f in faces:
            if len({*f}) == 3 or len(f) == 4:
                try:
                    made.faces.new([verts[i] for i in f]).smooth = True
                except ValueError:
                    pass
        bmesh.ops.remove_doubles(made, verts=made.verts, dist=0.0005)
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        data = bpy.data.meshes.new(f"Body.{part}")
        made.to_mesh(data)
        made.free()
        data.set_sharp_from_angle(angle=math.radians(30))
        o = bpy.data.objects.new(data.name, data)
        bpy.context.scene.collection.objects.link(o)
        color = {"Head": skin}.get(part) or (hands if "Hand" in part else BOOT if "Foot" in part else legs if "Leg" in part else suit)
        data.materials.append(material(data.name, color))
        o["reference"] = True


# ---------------------------------------------------------------- all of it


def main(out, folder, names):
    os.makedirs(out, exist_ok=True)
    listed = os.path.join(out, "pieces.json")
    told = json.load(open(listed)) if os.path.exists(listed) else {}
    for name in names or PILOTS:
        suit, legs, trim, skin, hands, number = PILOTS[name]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        pieces = outfit(trim, number) + HEADS.get(name, list)()
        rows, total = [], 0
        for piece in pieces:
            o = piece.finish()
            at = [(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices]
            low, high = [min(p[i] for p in at) for i in range(3)], [max(p[i] for p in at) for i in range(3)]
            middle = BODY[piece.part][1]
            row = {
                "part": piece.part, "piece": piece.name, "color": piece.color, "triangles": len(o.data.polygons),
                "size": [round(b - a, 4) for a, b in zip(low, high)],
                "offset": [round((a + b) / 2 - m, 4) for a, b, m in zip(low, high, middle)],
            }  # fmt: skip
            o["part"], o["offset"] = piece.part, row["offset"]
            rows.append(row)
            total += row["triangles"]
        body(folder, PILOTS[name])
        told[name] = {"suit": suit, "legs": legs, "skin": skin, "hands": hands, "feet": BOOT, "number": number, "triangles": total, "pieces": rows}
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, f"{name}.glb"), export_format="GLB", export_yup=True, export_extras=True, export_vertex_color="ACTIVE")
        verdict = "ok" if len(rows) <= MOST_MESHES and total <= MOST_TRIANGLES else "TOO MUCH"
        print("PILOT", name, "meshes", len(rows), "triangles", total, verdict, {f"{r['part']}.{r['piece']}": r["triangles"] for r in rows})
    with open(listed, "w") as f:
        json.dump(told, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
