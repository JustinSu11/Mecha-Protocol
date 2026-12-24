"""The eight pilots that sit in the rigs of bots: the shared prison outfit, a number and one headpiece each.

    python pilots.py <out folder> <folder with the body meshes> [Name ...]

Writes <Name>.glb for each pilot, with the R15 body as `Body.<BodyPart>` to look at and the new pieces as `<BodyPart>.<Piece>`, and
pieces.json, which says where each piece sits on its body part. Points are where the pilot stands: the middle of the HumanoidRootPart is
0, x is the pilot's right, y is up, and the face looks to -z. Sizes are in studs.

A piece is one mesh in one color, welded to one body part, so nothing crosses a joint. The colors on its points only make that color
darker, where it is dirty or lies deep. An arm or a leg gets its pieces as a C, because the inner side has no room."""

import json
import math
import os
import random
import struct
import sys

import bpy  # isort: skip  (it has to come first: it brings bmesh and mathutils)
import bmesh
from mathutils import Vector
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
        self.points, self.faces, self.tints, self.cuts = [], [], [], []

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

    def _raw(self):
        made = bmesh.new()
        shade, gone = made.faces.layers.float.new("shade"), made.faces.layers.int.new("gone")
        tint = made.verts.layers.float.new("tint")
        points = []
        for p, t in zip(self.points, self.tints):
            points.append(made.verts.new(blender(p)))
            points[-1][tint] = t
        for f, s, hidden in self.faces:
            face = made.faces.new([points[i] for i in f])
            face[shade], face[gone], face.smooth = s, int(hidden), True
        bmesh.ops.recalc_face_normals(made, faces=made.faces)
        return made

    def finish(self):
        made = self._raw()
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
        layer = mesh.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for p in mesh.polygons:
            for i, s in zip(p.loop_indices, shades[p.index]):
                layer.data[i].color = (*(max(0.0, min(1.0, s)),) * 3, 1)
        mesh.materials.append(material(mesh.name, self.color))
        return o


def blender(p):
    return (p[0], -p[2], p[1])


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
    piece.turn(at, [(r, -0.012), (r * 0.9, high * 0.6), (r * 0.5, high)], sides, shade=shade)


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
        return [(w - u, v) for u, v in reversed(two)], []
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


def cee(sign, edge, off, corner=0.1, ends=0.04, flat=(), rear=()):
    """The path around an arm or a leg that is open at the inner side: front, outer side, back. `edge` is |x| of the inner side, the limb is 1 wide
    and 1 deep. `flat` and `rear` add stops on the front and the back, by their distance from the inner side. Returns (x, z, way out)."""
    r = corner
    x0, x1, z = edge + ends, edge + 1.0 + off, 0.5 + off
    stops = [(x0, -z, 0), *[(edge + f, -z, 0) for f in flat], (x1 - r, -z, 0), (x1 - 0.293 * r, -z + 0.293 * r, 45), (x1, -z + r, 90), (x1, 0, 90)]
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
    points = [at(*a, 0.0)]
    for t, w, h in ((0.22, 0.8, 0.85), (0.55, 1.0, 1.0)):
        m = a.lerp(b, t) + left * bow * math.sin(math.pi * t)
        for side, up in ((-0.5, 0.0), (0.12, h), (0.5, 0.0)):
            points.append(at(*(m + left * side * wide * w), up * high))
    points.append(at(*(b + left * bow * 0.3), 0.0))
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
    # Where the ring runs, and where the turned-down cloth ends: two points in front, then over the harness, then low on the back.
    half = [
        (neck(0.19), (0.165, 0.995, -0.548), (0, 0, -1)),
        (neck(0.28), (0.262, 0.885, -0.548), (0, 0, -1)),
        (neck(0.38), (0.365, 0.77, -0.548), (0, 0, -1)),
        (neck(0.51), (0.50, 0.95, -0.555), (0, 0, -1)),
        (neck(0.565), (0.585, 1.06, -0.558), (0.2, 0, -1)),
        (neck(0.625), (0.70, 1.155, -0.47), (0.8, 0, -1)),
        (neck(z=0.0), (0.785, 1.155, 0.0), (1, 0, 0)),
        (neck(0.625), (0.70, 1.155, 0.47), (0.8, 0, 1)),
        (neck(0.565), (0.59, 1.055, 0.572), (0.2, 0, 1)),
        (neck(0.34), (0.40, 0.945, 0.572), (0, 0, 1)),
    ]
    half = [((Vector((b.x, 0, abs(b.z))), Vector((o.x, 0, abs(o.z)))) if i > 6 else (b, o), d, w) for i, ((b, o), d, w) in enumerate(half)]
    middle = ((Vector((0, 0, 0.66)), Vector((0, 0, 1))), (0, 0.89, 0.566), (0, 0, 1))
    flip = lambda q: Vector((-q[0], q[1], q[2]))
    stops = half + [middle] + [((flip(b), flip(o)), flip(d), flip(w)) for (b, o), d, w in reversed(half)]
    rng = random.Random(5)
    points, count = [], 7
    for (b, o), d, w in stops:
        d, w = Vector(d), Vector(w).normalized()
        lift = rng.uniform(-0.01, 0.01) - 0.02 - (0.035 if b.z < -0.5 else 0)
        crest = b + o * 0.05 + Vector((0, 1.235 + lift, 0))
        over = b + o * 0.108 + Vector((0, 1.195 + lift, 0))
        belly = over.lerp(d, 0.55) + w * 0.028
        inner = d - w * 0.024 + Vector((0, 0.012, 0))
        points += [b + Vector((0, 1.145 if d.y > 1.1 else 1.095, 0)), b + Vector((0, 1.195 + lift, 0)), crest, over, belly, d, inner]
    faces, tone = [], {}
    for i in range(len(stops) - 1):
        for j in range(count):
            tone[len(faces)] = (0.55, 0.7, 1, 1, 1, 0.75, 0.5)[j]
            faces.append((i * count + j, i * count + (j + 1) % count, (i + 1) * count + (j + 1) % count, (i + 1) * count + j))
    faces += [tuple(range(count)), tuple((len(stops) - 1) * count + j for j in range(count))]
    p.add(points, faces, tone)
    # The zip, in two pieces, because the chest strap and its buckle lie between them.
    zipper = [(-0.07, 0), (-0.055, 0.03), (-0.014, 0.03), (0, 0.012), (0.014, 0.03), (0.055, 0.03), (0.07, 0)]
    tones = (0.85, 1, 0.45, 0.45, 1, 0.85, 1)
    for low, high in ((-0.645, -0.335), (-0.055, 0.99)):
        path = [((0, y, -0.5225), (-1, 0, 0), (0, 0, -1)) for y in (low, high)]
        p.sweep(path, zipper, hide={6}, deep=lambda i, j: tones[j])
    # Dirt: low on the belly, and wider on the back.
    front = [(-0.62, -0.62), (-0.10, -0.62), (-0.13, -0.54), (-0.2, -0.51), (-0.25, -0.42), (-0.31, -0.405), (-0.35, -0.345), (-0.42, -0.335), (-0.46, -0.41), (-0.55, -0.42), (-0.63, -0.53)]
    back = [(-0.62, -0.62), (0.26, -0.62), (0.2, -0.55), (0.09, -0.525), (0.03, -0.45), (-0.06, -0.455), (-0.13, -0.37), (-0.21, -0.345), (-0.28, -0.42), (-0.38, -0.425), (-0.45, -0.36), (-0.53, -0.38), (-0.63, -0.5)]
    for at, line in ((FRONT, front), (BACK, back)):
        p.stack(at, [(0, 0), (0.022, 0.026)], line, shades=[0.7, 0.78])
    for at, u, v, r in ((FRONT, -0.17, -0.375, 0.04), (BACK, 0.12, -0.42, 0.045)):
        p.stack(at, [(0, 0), (0.014, 0.024)], [(u - r, v - 0.01), (u - 0.2 * r, v - r), (u + 0.9 * r, v - 0.5 * r), (u + r, v + 0.4 * r), (u, v + r)], shades=[0.7, 0.78])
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
    "front": (FRONT, 0.43, 1.10, 0.52, 0.063, (0.275, 0.38, 0.085, 0.077)),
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

        p.stack(bent, [(0, 0.0), (0, 0.032), (0.016, 0.05)], line, shades=[0.62, 0.85, 1], lid=lid, back=lift > 0.05, tint=lambda u, v, x=x, t=t: 0.70 + 0.30 * min(1, (v + t) / t) - (0.16 if u > x - 0.13 and v < 0 else 0))
    return p


def harness(number):
    p = Piece("UpperTorso", "Dark", DARK)
    strap = [(-0.10, 0), (-0.10, 0.026), (-0.078, 0.05), (0.078, 0.05), (0.10, 0.026), (0.10, 0)]
    for s in (-1, 1):
        x = s * 0.76
        line = [(-0.605, -0.5235, -1, 0), (0.975, -0.5235, -1, 0.15), (1.052, -0.496, -0.75, 0.66), (1.0755, -0.42, -0.1, 1), (1.0755, 0.42, 0.1, 1), (1.052, 0.496, 0.75, 0.66), (0.975, 0.5235, 1, 0.15), (-0.605, 0.5235, 1, 0)]
        p.sweep([((x, y, z), (1, 0, 0), Vector((0, uy, uz)).normalized()) for y, z, uz, uy in line], strap, hide={5})
        # The lower end is folded back over itself and sewn down, and a loop holds the chest strap.
        for z in (-1, 1):
            at = frame((x, 0, z * 0.572), (z, 0, 0), (0, 1, 0))
            for low, high, w in ((-0.59, -0.43, 0.165), (-0.335, -0.085, 0.24)):
                p.stack(at, [(0, -0.045), (0, 0.008), (0.02, 0.03)], [(-w / 2, low), (w / 2, low), (w / 2, high), (-w / 2, high)])
    # The chest strap, in front and at the back.
    for z in (-1, 1):
        band = [(-0.09, 0), (-0.09, 0.024), (-0.07, 0.046), (0.07, 0.046), (0.09, 0.024), (0.09, 0)]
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
    band = [(-0.66, 0), (-0.655, 0.05), (-0.635, 0.07), (-0.585, 0.07), (-0.565, 0.05), (-0.415, 0.05), (-0.395, 0.07), (-0.345, 0.07), (-0.325, 0.05), (-0.32, 0)]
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
        return [(low + 0.01, 0), (low, 0.032), (low + 0.03, 0.06 + f), (fold - 0.02, 0.058 + f), (fold, 0.038), (fold + 0.008, 0.078 + f), (max(top - 0.035, fold + 0.014), 0.084 + f), (top, 0.055), (top - 0.008, 0)]

    tone = (0.8, 1, 1, 0.6, 0.55, 1, 1, 0.85, 1)
    p.sweep(wrap(stops), section, hide={8}, deep=lambda i, j: tone[j])
    # Folds above it. In front they stay low, because the elbow bends there.
    side, before = frame((2.022, 0, 0), (0, 0, -1), (0, 1, 0)), frame((0, 0, -0.522), (-1, 0, 0), (0, 1, 0))
    for at, a, b, wide, bow in ((side, (-0.40, -0.20), (0.18, -0.36), 0.075, 0.04), (side, (0.42, -0.24), (0.0, -0.14), 0.06, -0.03), (before, (-1.90, -0.30), (-1.45, -0.42), 0.065, 0.02), (before, (-1.10, -0.40), (-1.38, -0.30), 0.05, -0.02)):
        crease(p, at, a, b, wide, bow=bow)
    return p


# Dried mud, as (how far from the inner side, height) in front, at the outer side and at the back. At the back it stays low, because the knee bends there.
MUD = {
    "Left": (((0.04, -2.05), (0.12, -2.02), (0.2, -2.12), (0.38, -2.15), (0.62, -2.15), (0.74, -2.06), (0.83, -2.01)), (-2.12, -2.10, -2.15, -2.13, -2.17), ((0.7, -2.18), (0.6, -2.205), (0.42, -2.175), (0.32, -2.18), (0.2, -2.21), (0.04, -2.18))),
    "Right": (((0.04, -2.14), (0.18, -2.10), (0.3, -2.15), (0.5, -2.12), (0.66, -2.15), (0.78, -2.03), (0.86, -2.04)), (-2.13, -2.0, -2.03, -2.11, -2.15), ((0.76, -2.17), (0.62, -2.12), (0.5, -2.13), (0.34, -2.19), (0.16, -2.12), (0.04, -2.14))),
}


def boot(side):
    sign = -1 if side == "Left" else 1
    p = Piece(f"{side}LowerLeg", "Boot", BOOT)
    stops = cee(sign, 0.0, 0.027)
    # Thick leather with a padded edge. Down at the ankle it goes into the rim of the shoe.
    rise = [0, 0, 0.03, 0.06, 0.06, 0.05, 0.02, -0.02, -0.02]
    down = [-2.72, -2.79, -2.845, -2.845, -2.845, -2.845, -2.845, -2.845, -2.845]
    shaft = lambda i: [(down[i], 0), (down[i], 0.016), (-2.70, 0.02), (-2.60, 0.052), (-2.44, 0.062), (-2.315 + rise[i], 0.056), (-2.29 + rise[i], 0.09), (-2.225 + rise[i], 0.09), (-2.205 + rise[i], 0)]
    tone = (0.6, 0.6, 0.75, 0.9, 0.85, 0.55, 1, 0.85, 1)
    p.sweep(wrap(stops), shaft, hide={8}, deep=lambda i, j: tone[j])
    front, corner, rear = MUD[side]
    path = wrap(cee(sign, 0.0, 0.0225, corner=0.08, flat=[f for f, _ in front[1:-1]], rear=[f for f, _ in rear[1:-1]]))
    tops = [y for _, y in front] + list(corner) + [y for _, y in rear]
    p.sweep(path, lambda i: [(-2.24, 0), (-2.24, 0.03), (tops[i] - 0.03, 0.03), (tops[i], 0)], 0.88, hide={3})
    # Laces over a dark tongue.
    at = frame((sign * 0.5, 0, -0.578), (-1, 0, 0), (0, 1, 0))
    p.stack(at, [(0, -0.03), (0.015, 0.012)], [(-0.11, -2.655), (0.11, -2.655), (0.13, -2.34), (-0.13, -2.34)], shades=[0.45, 0.5])
    for i, y in enumerate((-2.60, -2.50, -2.40)):
        lean = 0.03 if i % 2 else -0.03
        p.tube([at(-0.18, y - lean, -0.005), at(-0.11, y - lean * 0.6, 0.032), at(0.11, y + lean * 0.6, 0.032), at(0.18, y + lean, -0.005)], 0.055, 4, round_ends=False)
    if side == "Left":
        # The knee pad: a domed shield with a second plate on it, and a strap around the leg.
        shield = [(-0.13, -2.085), (0.0, -2.115), (0.13, -2.085), (0.27, -1.93), (0.28, -1.75), (0.2, -1.63), (-0.2, -1.63), (-0.28, -1.75), (-0.27, -1.93)]
        at = frame((-0.52, 0, -0.512), (-1, 0, 0), (0, 1, 0))
        p.stack(at, [(0.01, 0.045), (0, 0.075), (0.055, 0.12), (0.075, 0.108), (0.085, 0.138), (0.11, 0.152)], shield, shades=[0.7, 1, 0.5, 0.5, 1, 1])
        # Behind the knee the strap lies low, because the leg bends there.
        fall = (0, 0, 0.005, 0.02, 0.09, 0.18, 0.22, 0.24, 0.24)
        p.sweep(wrap(cee(sign, 0.0, 0.0225)), lambda i: [(-1.93 - fall[i], 0), (-1.92 - fall[i], 0.03), (-1.86 - fall[i], 0.03), (-1.85 - fall[i], 0)], 0.75, hide={3})
    else:
        # A patch over the worn knee, with coarse stitches.
        turn = math.radians(6)
        flat = frame((0.5, -1.855, -0.512), (-1, 0, 0), (0, 1, 0))
        at = lambda u, v, w: flat(u * math.cos(turn) - v * math.sin(turn), u * math.sin(turn) + v * math.cos(turn), w)
        line = [(-0.235, -0.2), (-0.08, -0.215), (0.09, -0.2), (0.235, -0.21), (0.245, -0.05), (0.232, 0.1), (0.24, 0.2), (0.1, 0.212), (-0.1, 0.2), (-0.24, 0.21), (-0.232, 0.03)]
        p.stack(at, [(0, 0.004), (0.014, 0.036), (0.045, 0.036), (0.055, 0.03)], line, shades=[0.75, 1, 0.6, 0.85])
        for v, leans in ((-0.205, (0.02, -0.015, 0.03)), (0.205, (-0.02, 0.01, -0.03))):
            for u, lean in zip((-0.15, 0.005, 0.155), leans):
                p.stack(at, [(0, 0.014), (0.012, 0.058)], [(u - lean - 0.024, v - 0.062), (u - lean + 0.024, v - 0.062), (u + lean + 0.024, v + 0.062), (u + lean - 0.024, v + 0.062)], shades=[0.6, 1])
    return p


def foot(side):
    sign = -1 if side == "Left" else 1
    p = Piece(f"{side}Foot", "Boot", SOLE)
    stops = cee(sign, 0.0, 0.0265)
    # The sole stands further out in front and has a deep groove. A rim of the shoe goes up around the boot, so that the ankle can turn in it.
    past = [0.105, 0.105, 0.07, 0.01, 0, 0, 0, 0, 0]
    sole = lambda i: [(-3.0, 0), (-3.0, 0.035 + past[i]), (-2.98, 0.056 + past[i]), (-2.928, 0.056 + past[i]), (-2.914, 0.038 + past[i]), (-2.888, 0.05 + past[i]), (-2.81, 0.05), (-2.795, 0.036), (-2.81, 0.026)]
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


def rivet(piece, middle, out, wide=0.06, high=0.028, sides=5, shade=1.0):
    out = Vector(out).normalized()
    u = out.orthogonal().normalized()
    piece.turn(frame(middle, u, out.cross(u)), [(wide / 2, -0.008), (wide * 0.27, high)], sides, shade=shade)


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
    stops = [0, 13, 27, 41.5, 44, 53, 64, 82, 104, 118, 132, 148, 164, 180]
    stops += [360 - a for a in reversed(stops[1:-1])]
    rng = random.Random(2)
    rows = [[] for _ in range(6)]
    for i, a in enumerate(stops):
        f = fold(a)
        low = between(f, [(41.5, 1.985), (44, 1.73), (64, 1.70), (82, 1.62), (104, 1.56), (118, 1.47), (180, 1.45)]) + rng.uniform(-0.016, 0.016)
        # Shaved close where the cups sit.
        close = 0.3 if 58 < f < 125 else 1.0
        clump = (0.013 if i % 2 else -0.013) * close
        gap = lambda much: 0.036 + (much - 0.036) * close
        rows[0].append(skull(a, low + 0.01, 0.036))
        rows[1].append(skull(a, low, gap(0.052)))
        rows[2].append(skull(a, max(1.86, low + 0.07), gap(0.076) + clump))
        rows[3].append(skull(a, 2.09, 0.082 + clump * 1.3))
        rows[4].append(skull(a, 2.21, 0.088 + clump * 0.6))
        rows[5].append(skull(a, 2.25, 0.085))
    hair.skin(rows, shade=lambda i, j: (0.6, 0.85, 1, 1, 1, 1)[i], lid=0.012, tint=lambda i, j: 1 if j % 2 else (1, 0.8, 0.62, 0.62, 0.7, 0.9)[i])

    head = Piece("Head", "Headset", "#24262B")
    arch = [(0.70, 1.84)] + [(0.22 + 0.48 * math.cos(math.radians(a)), 1.82 + 0.485 * math.sin(math.radians(a))) for a in (14, 34, 54, 74)]
    arch = arch + [(0, 2.312)] + [(-x, y) for x, y in reversed(arch)]
    path = []
    for i, (x, y) in enumerate(arch):
        a, b = Vector(arch[max(0, i - 1)]), Vector(arch[min(len(arch) - 1, i + 1)])
        way = (b - a).normalized()
        path.append(((x, y, 0.04), (0, 0, 1), (way.y, -way.x, 0)))
    pad = [0, 0, 0.004, 0.014, 0.022, 0.024, 0.022, 0.014, 0.004, 0, 0]
    head.sweep(path, lambda i: [(-0.085, 0), (-0.10, 0.03), (-0.075, 0.06 + pad[i]), (0.075, 0.06 + pad[i]), (0.10, 0.03), (0.085, 0)], deep=lambda i, j: (0.8, 1, 1, 1, 0.8, 0.6)[j])
    plates, steel = Piece("Head", "Plates", "#D8942A"), Piece("Head", "Steel", "#A4AAAE")
    for s in (-1, 1):
        side = ear(s, 1.655, 0.04)
        cup = lambda u, v, w: side(u * 0.33, v * 0.37, w)
        # Soft pad, waist, shell.
        head.turn(cup, [(0.80, 0.638), (0.97, 0.665), (0.99, 0.715), (0.86, 0.742), (0.86, 0.765), (1.0, 0.775), (0.99, 0.832), (0.84, 0.872)], 16, shades=[0.7, 0.8, 0.7, 0.45, 0.5, 1, 1, 0.9])
        plates.turn(side, [(0.232, 0.862), (0.232, 0.895), (0.205, 0.912), (0.165, 0.912), (0.148, 0.89), (0.092, 0.89), (0.078, 0.925), (0.045, 0.925)], 12, shades=[0.8, 1, 1, 0.75, 0.62, 0.8, 1, 1])
        # The yoke that holds the cup, with one bolt.
        at = frame((s * 0.833, 2.02, 0.04), (0, 0, -s), (-s * 0.36, 1, 0))
        steel.stack(at, [(0, -0.022), (0, 0.012), (0.018, 0.028)], [(-0.05, -0.115), (0.05, -0.115), (0.062, -0.02), (0.09, 0.02), (0.09, 0.125), (-0.09, 0.125), (-0.09, 0.02), (-0.062, -0.02)], shades=[0.7, 1, 1], back=True)
        bolt(steel, at(0, 0.055, 0.028), at(0, 0, 1) - at(0, 0, 0), 0.085, 0.032)
    head.tube([(-0.775, 1.44, -0.10), (-0.79, 1.36, -0.30), (-0.72, 1.31, -0.53), (-0.53, 1.29, -0.69), (-0.35, 1.288, -0.735)], [0.09, 0.075, 0.07, 0.066, 0.06], 6)
    head.tube([(-0.345, 1.288, -0.735), (-0.31, 1.288, -0.738), (-0.20, 1.288, -0.728), (-0.165, 1.288, -0.722)], [0.075, 0.105, 0.105, 0.075], 7, 0.8)
    foot = frame((0.755, 1.945, 0.25), (1, 0, 0), (0, 0, -1))
    steel.turn(foot, [(0.062, -0.03), (0.062, 0.05), (0.04, 0.075), (0.04, 0.15), (0.026, 0.165)], 8, shades=[0.8, 1, 0.75, 1, 1])
    steel.tube([(0.755, 2.09, 0.255), (0.76, 2.42, 0.29), (0.775, 2.76, 0.365)], [0.05, 0.044, 0.036], 5)
    steel.tube([(0.773, 2.735, 0.36), (0.777, 2.785, 0.372)], 0.07, 5)
    return [hair, head, plates, steel]


# ---- Relay: runs between the crews


def relay():
    cap = Piece("Head", "Cap", "#A8502A")
    lows = [(0, 1.955), (40, 1.95), (90, 1.80), (180, 1.62)]
    low = lambda a: between(fold(a), lows)
    # The turned-up edge, with ribs. It is thinner in front, where the goggles sit.
    stops = spread(44)
    path = [(egg(a, 0.68, 0.69), (0, 1, 0), toward(a)) for a in stops]

    def edge(i):
        a, f, groove = stops[i], fold(stops[i]), 0.032 if i % 2 else 0.0
        fat, y = between(f, [(42, 0.04), (60, 0.07)]) - groove, low(a)
        return [(y + 0.015, to_skull(a, up(path[i][0], y), 0)), (y, 0.02), (y + 0.05, fat), (y + 0.185, fat + 0.004), (y + 0.24, 0.02), (y + 0.225, -0.022)]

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
    tilt = math.radians(9)
    for s in (-1, 1):
        flat = frame((s * 0.272, 2.295, -0.762), (-1, 0, -s * 0.16), (0, math.cos(tilt), math.sin(tilt)))
        # The soft edge reaches back to the cap, which slopes away behind its upper half.
        at = lambda u, v, w: flat(u, v, w - (max(0.0, v + 0.05) * 0.5 if w <= 0 else 0))
        dark.turn(at, [(0.232, 0.0), (0.255, 0.022), (0.25, 0.05), (0.205, 0.075), (0.205, 0.165), (0.238, 0.19), (0.238, 0.225), (0.168, 0.232), (0.165, 0.205)], 14, shades=[0.7, 0.9, 0.7, 0.6, 0.8, 1, 1, 0.4, 0.35], bottom=True)
        rings.turn(at, [(0.226, 0.222), (0.226, 0.262), (0.205, 0.282), (0.178, 0.282), (0.164, 0.255)], 16, shades=[0.7, 1, 1, 0.6, 0.4], wide=lambda i: 0.955 if i % 4 == 0 else 1.0)
        lenses.turn(at, [(0.168, 0.256), (0.115, 0.281), (0.0, 0.292)], 14)
    dark.tube([(0.075, 2.29, -0.93), (0.03, 2.325, -0.955), (-0.03, 2.325, -0.955), (-0.075, 2.29, -0.93)], [0.075, 0.09, 0.09, 0.075], 6, 0.85, round_ends=False)
    # One strap, all the way around the cap.
    line = [43, 52, 64, 78, 94, 112, 130, 148, 164, 180]
    line += [360 - a for a in reversed(line[:-1])]
    way = []
    for a in line:
        f = fold(a)
        y = between(f, [(43, 2.29), (64, 2.255), (94, 2.19), (180, 2.075)])
        q = egg(a, 0.68, 0.69) * (1.0 + 0.05 * max(0, -math.cos(math.radians(a)))) + toward(a) * between(f, [(43, 0.09), (55, 0.045), (70, 0.022)])
        way.append(((q.x, y, q.z + 0.012), (0, 1, 0), toward(a)))
    ends = [((s * 0.50, 2.30, -0.86), (0, 1, 0), Vector((s, 0, -0.1)).normalized()) for s in (1, -1)]
    way = [ends[0], *way, ends[1]]
    dark.sweep(way, [(-0.08, 0), (-0.075, 0.034), (0.075, 0.034), (0.08, 0)], hide={3})
    q = egg(180, 0.68, 0.69).z * 1.05 + 0.012
    at = frame((0, 2.075, q + 0.022), (1, 0, 0), (0, 1, 0))
    slot = [(-0.07, 0.02), (-0.07, 0.055), (0.07, 0.055), (0.07, 0.02)]
    rings.stack(at, [(0, -0.01), (0, 0.022), (0.014, 0.036)], cut_box(0.26, 0.21, 0.04), [slot, [(a, b - 0.075) for a, b in slot]], shades=[0.7, 1, 1], tight=0.3)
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
            q = q - (m - Vector((0, 2.1, 0))).normalized() * 0.085 * near
        return q

    rows, liner = [[] for _ in range(12)], []
    for i, a in enumerate(stops):
        bite = 0.17 if i == 13 else 0.0
        wave = rng.uniform(-0.012, 0.012)
        ring = lambda much, y: tip(up(egg(a, much, much + 0.03, n=2.15), y))
        rim = tip(skull(a, 2.0, 0.035)).y + 0.05
        liner.append(up(skull(a, 2.0, 0.035), 2.212))
        rows[0].append(up(skull(a, rim, 0.032), rim))
        rows[1].append(ring(0.70, 1.972))
        rows[2].append(ring(0.945 - bite, 1.967 + wave))
        rows[3].append(ring(0.985 - bite, 1.958 + wave))
        rows[4].append(ring(1.0 - bite, 1.995 + wave))
        rows[5].append(ring(0.965 - bite, 2.03 + wave))
        rows[6].append(ring(0.90 - bite * 0.6, 2.018 + wave * 0.5))
        rows[7].append(ring(0.725, 2.035))
        for r, t in ((8, 0.10), (9, 0.42), (10, 0.68), (11, 0.88)):
            rows[r].append(tip(crown(a, t)))
    hat.skin([liner] + rows, shade=lambda i, j: (0.35, 0.6, 0.68, 0.75, 0.9, 1, 0.8, 0.85, 0.6, 1, 1, 1, 1)[i], lid=0.022, lined=True)
    for x, first in ((-0.30, -0.44), (0.0, -0.30), (0.30, -0.44)):
        line = []
        for k in range(8):
            z = first + (0.50 - first) * k / 7
            q, _ = on_dome(x, z, *shape)
            line.append(tip(q))
        over_top(hat, line, lambda i: [(-0.058, -0.03), (-0.04, 0.05 if 0 < i < 7 else -0.005), (0.04, 0.05 if 0 < i < 7 else -0.005), (0.058, -0.03)], hide={3}, deep=lambda i, j: (0.75, 1, 0.75, 1)[j])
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
    # A cloth over the neck, with soft folds and a torn edge.
    line = [78, 90, 102, 114, 126, 138, 150, 162, 173, 184, 195, 207, 219, 231, 243, 256, 269, 282]
    torn = [1.42, 1.36, 1.40, 1.32, 1.38, 1.34, 1.30, 1.37, 1.31, 1.35, 1.30, 1.36, 1.38, 1.315, 1.36, 1.33, 1.40, 1.43]
    fan = [0.0, 0.03, 0.055, 0.03, 0.0, 0.035, 0.06, 0.02, 0.0, 0.04, 0.05, 0.01, 0.0, 0.045, 0.05, 0.01, 0.03, 0.0]
    path = [(egg(a, 0.645, 0.645, n=2.7), (0, 1, 0), toward(a)) for a in line]

    def hang(i):
        top = tip((0, 1.952, path[i][0].z)).y
        return [(top, 0.004), (torn[i], 0.012 + fan[i]), (torn[i] + 0.012, 0.05 + fan[i]), ((top + torn[i]) / 2, 0.052 + fan[i] * 0.95), (top, 0.05)]

    cloth.sweep(path, hang, hide={4}, deep=lambda i, j: (0.5, 0.7, 0.9, 1, 1)[j], tint=lambda i, j: 0.74 if fan[i] < 0.015 and j in (2, 3) else 1)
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
    piece.sweep(line, [(-h, 0), (-h * 0.8, 0.028), (h * 0.8, 0.028), (h, 0)], shade)
    return line


def switch():
    pot, base = Piece("Head", "Helmet", "#5B5F63"), Piece("Head", "Base", "#2A2B2E")
    blades, grip = Piece("Head", "Blades", "#B9743A"), Piece("Head", "Grip", "#E0B23A", smooth=70)
    slope = lambda q, y: y - 0.06 * (1 + q[2] / 0.72)
    shape = (0.70, 0.72, 2.06, 2.51)
    dent = Vector((-0.40, 2.44, 0.10))
    stops = spread(26)
    rows, liner = [[] for _ in range(6)], []
    for a in stops:
        q = egg(a, 0.70, 0.72)
        liner.append(up(skull(a, 2.0, 0.035), 2.212))
        rows[0].append(up(skull(a, slope(q, 2.03), 0.035), slope(q, 2.02)))
        rows[1].append(up(q * 0.985, slope(q, 2.0)))
        for r, t in ((2, 0.06), (3, 0.38), (4, 0.64), (5, 0.86)):
            p = dome(a, t, *shape)
            near = max(0, 1 - (p - dent).length / 0.24)
            rows[r].append(p + Vector((0.6, -0.8, 0)) * 0.10 * near)
    pot.skin([liner] + rows, lid=0.01, shade=lambda i, j: (0.35, 0.5, 0.8, 1, 1, 1, 1)[i], lined=True)
    # The band with its rivets.
    ring = spread(26, 0.5)
    pot.sweep([(up(egg(a, 0.70, 0.72), slope(egg(a, 0.70, 0.72), 2.10)), (0, 1, 0), toward(a)) for a in ring], [(-0.085, 0.0), (-0.072, 0.036), (0.072, 0.036), (0.085, 0.0)], closed=True, hide={3}, deep=lambda i, j: (0.6, 1, 0.9, 1)[j])
    for a in spread(11, 0.5):
        q = egg(a, 0.70, 0.72)
        rivet(pot, up(q + toward(a) * 0.036, slope(q, 2.10)), toward(a), 0.072, 0.03)
    # The weld where the two halves meet: a row of beads.
    line = [on_dome(0, z, *shape)[0] for z in (-0.68, -0.60, -0.50, -0.39, -0.27, -0.14, 0.0, 0.14, 0.27, 0.39, 0.50, 0.60, 0.68)]
    over_top(pot, line, lambda i: [(-0.05 + 0.012 * (i % 2), -0.02), (-0.018, 0.042 - 0.018 * (i % 2)), (0.018, 0.042 - 0.018 * (i % 2)), (0.05 - 0.012 * (i % 2), -0.02)], hide={3}, deep=lambda i, j: 0.95 if i % 2 else 0.8)
    # Sheet steel over the ears and the neck, cut away in front.
    guard = [66, 78, 92, 108, 124, 142, 160, 180]
    guard += [360 - a for a in reversed(guard[:-1])]
    lows = [(66, 1.72), (78, 1.53), (108, 1.52), (124, 1.56), (180, 1.60)]
    path = [(egg(a, 0.655, 0.655, n=2.8), (0, 1, 0), toward(a)) for a in guard]
    pot.sweep(path, lambda i: [(slope(path[i][0], 2.06), 0), (between(fold(guard[i]), lows), 0.0), (between(fold(guard[i]), lows) - 0.012, 0.03), (between(fold(guard[i]), lows) + 0.02, 0.05), (slope(path[i][0], 2.06), 0.035)], hide={4}, deep=lambda i, j: (0.5, 0.6, 0.8, 0.88, 1)[j])
    # A patch on the front left, held by four rivets.
    def on(u, v, w):
        q, out = on_dome(-0.33 - u * 0.96 + v * 0.05, -0.40 + v * 0.78 + u * 0.1, *shape)
        return q + out * w
    pot.stack(on, [(0, -0.01), (0, 0.03), (0.014, 0.042)], [(-0.145, -0.105), (0, -0.11), (0.15, -0.095), (0.14, 0), (0.145, 0.11), (0, 0.10), (-0.14, 0.10), (-0.15, 0)], shades=[0.6, 0.95, 0.88])
    for u, v in ((-0.105, -0.07), (0.105, -0.065), (0.10, 0.072), (-0.10, 0.068)):
        rivet(pot, on(u, v, 0.038), on(u, v, 1) - on(u, v, 0), 0.05, 0.026)
    # The knife switch: a foot with two pairs of jaws, two copper blades and a cross grip. It leans to the pilot's right.
    lean = math.radians(25)
    way, across = Vector((math.sin(lean), math.cos(lean), 0)), Vector((math.cos(lean), -math.sin(lean), 0))
    foot = Vector((0.45, 2.42, 0.0))
    base.stack(frame(foot, (0, 0, 1), across), [(0, -0.11), (0, 0.05), (0.03, 0.085)], cut_box(0.50, 0.46, 0.075), shades=[0.8, 1, 0.9])
    for z in (-0.105, 0.105):
        for k in (-1, 1):
            at = frame(foot + way * 0.075 + Vector((0, 0, z + k * 0.043)), across, way)
            base.stack(at, [(0.006, -0.016), (0, 0), (0.006, 0.016)], [(-0.10, 0), (0.10, 0), (0.085, 0.11), (0.05, 0.145), (-0.05, 0.145), (-0.085, 0.11)], back=True)
        at = frame(foot + way * 0.0 + Vector((0, 0, z - 0.025)), across, way)
        blades.stack(at, [(0.012, 0), (0, 0.012), (0, 0.038), (0.012, 0.05)], [(-0.08, 0.085), (0.08, 0.085), (0.08, 0.60), (0.05, 0.67), (-0.05, 0.67), (-0.08, 0.60)], back=True, shades=[0.8, 0.8, 0.8, 1])
    q = foot + way * 0.42
    blades.tube([q + Vector((0, 0, -0.15)), q + Vector((0, 0, 0.15))], 0.06, 6, 0.75, round_ends=False)
    top = foot + way * 0.685
    grip.tube([top + Vector((0, 0, z)) for z in (-0.27, -0.235, -0.13, 0.0, 0.13, 0.235, 0.27)], [0.115, 0.18, 0.165, 0.135, 0.165, 0.18, 0.115], 10, round_ends=False)
    for z in (-0.185, 0.185):
        grip.turn(frame(top + Vector((0, 0, z)), way.cross(Vector((0, 0, 1))), way), [(0.098, -0.018), (0.098, 0.018)], 10, 0.62, bottom=True)
    for s in (-1, 1):
        chin_strap(base, s, (0.66, 1.60, -0.17))
    return [pot, base, blades, grip]


# ---- Frost: from the cold yard


def fur_roll(piece, path, low, high, thick, tufts, depth=(1.0, 0.72), down=False):
    """A fat roll of fur along a path of (point, side, out). `tufts` says how far each lock sticks out at the ragged edge."""
    rng = random.Random(len(path))
    sway = [rng.uniform(-0.018, 0.018) for _ in path]
    n = len(path)

    def section(i):
        t, fat = tufts[i], thick * (1.0 if i % 2 else depth[1]) * (0.82 if i in (0, n - 1) else 1) + sway[i]
        lo, hi = low(i) if callable(low) else low, high(i) if callable(high) else high
        if down:
            return [(hi, 0.02), (lo + 0.06, 0.0), (lo - t, fat * 0.42), (lo + 0.10, fat * 0.92), ((lo + hi) / 2 + 0.05, fat), (hi - 0.04, fat * 0.75)]
        return [(hi - 0.03, 0.0), (lo + 0.03, 0.02), (lo + sway[i] * 0.8, fat * 0.45), (lo + 0.09, fat * 0.9), ((lo + hi) / 2 + 0.03, fat), (hi - 0.05, fat * 0.8), (hi + t, fat * 0.42)]

    count = len(section(0))
    piece.sweep(path, section, hide={0}, deep=lambda i, j: 1.0, tint=lambda i, j: 1.0 if i % 2 else (0.74 if 2 <= j < count - 1 else 0.85))


def frost():
    shell, fur, ice, badge = Piece("Head", "Shell", "#5A4132"), Piece("Head", "Fur", "#CDBFA6", smooth=48), Piece("Head", "Ice", "#BFE6EE"), Piece("Head", "Badge", "#7E8489")
    shape = (0.655, 0.665, 2.02, 2.665)
    stops = spread(24)
    rows = [[], [], [], [], [], []]
    for a in stops:
        f = fold(a)
        low = between(f, [(60, 2.0), (75, 2.06), (110, 2.06), (125, 1.92)])
        # Soft leather in four panels, which sink in between the seams.
        puff = 0.02 * abs(math.sin(math.radians(2 * a)))
        rows[0].append(up(skull(a, low + 0.02, 0.04), low + 0.02))
        rows[1].append(up(egg(a, 0.655, 0.665), low))
        for r, t in ((2, 0.10), (3, 0.40), (4, 0.66), (5, 0.87)):
            q = dome(a, t, *shape)
            rows[r].append(q + toward(a) * puff * (1 if r < 5 else 0.3) + Vector((0, 0.03 * math.sin(4 * math.radians(a)) * (r == 3), 0)))
    shell.skin(rows, lid=0.012, shade=lambda i, j: (0.5, 0.8, 1, 1, 1, 1)[i])
    seam = [(-0.036, -0.02), (-0.02, 0.044), (0.02, 0.044), (0.036, -0.02)]
    ends = (-0.62, -0.52, -0.36, -0.16, 0.0, 0.16, 0.36, 0.52, 0.62)
    over_top(shell, [on_dome(0, z, *shape)[0] for z in ends], seam, hide={3}, deep=lambda i, j: (0.7, 0.9, 0.7, 1)[j])
    path = []
    for x in ends:
        q, out = on_dome(x, 0, *shape)
        path.append((q, Vector((0, 0, 1)), out))
    shell.sweep(path, seam, hide={3}, deep=lambda i, j: (0.7, 0.9, 0.7, 1)[j])
    # The flap over the forehead.
    n = 21
    loose = random.Random(9)
    angles = [-56 + 112 * (i + (loose.uniform(-0.38, 0.38) if 0 < i < n - 1 else 0)) / (n - 1) for i in range(n)]
    tall = [0.0, 0.035, -0.02, 0.07, 0.03, 0.0, 0.055, 0.085, 0.01, 0.045, -0.01, 0.07, 0.04, 0.0, 0.03, 0.09, 0.0, 0.05, 0.02, 0.06, 0.0]
    fur_roll(fur, [(egg(a, 0.665, 0.675), (0, 1, 0), toward(a)) for a in angles], lambda i: 2.02, lambda i: 2.41 - 0.05 * abs(angles[i] / 56) ** 2, 0.215, tall)
    # The roll at the back.
    n = 19
    behind = [122 + 116 * (i + (loose.uniform(-0.38, 0.38) if 0 < i < n - 1 else 0)) / (n - 1) for i in range(n)]
    long = [0.0, 0.04, -0.01, 0.06, 0.03, 0.0, 0.05, 0.07, 0.0, 0.035, -0.01, 0.065, 0.02, 0.0, 0.04, 0.06, -0.01, 0.04, 0.0]
    fur_roll(fur, [(egg(a, 0.638, 0.638, n=2.8), (0, 1, 0), toward(a)) for a in behind], lambda i: 1.62, lambda i: 2.03, 0.19, long, down=True)
    # The flaps over the ears: fur inside, leather outside. They swing out by 8 degrees and end in three locks.
    out8 = math.radians(8)
    line = [(-0.30, 0.0), (-0.33, -0.16), (-0.27, -0.27), (-0.31, -0.42), (-0.23, -0.52), (-0.21, -0.69), (-0.10, -0.56), (-0.01, -0.72), (0.08, -0.565), (0.19, -0.67), (0.225, -0.51), (0.31, -0.44), (0.27, -0.29), (0.33, -0.17), (0.30, 0.0)]
    for s in (-1, 1):
        at = frame((s * 0.67, 2.115, 0.0), (0, 0, -s), (-s * math.sin(out8), math.cos(out8), 0))
        wave = lambda u, v, w: at(u, v, w + (0.025 * math.sin(u * 21) if w > 0.03 else 0))
        fur.stack(wave, [(0.05, 0.0), (0, 0.05), (0.012, 0.15), (0.06, 0.205)], line, shades=[0.7, 0.92, 1, 0.9], back=True)
        shell.stack(at, [(0, 0.17), (0, 0.235), (0.02, 0.262)], [(-0.20, 0.03), (-0.205, -0.33), (-0.13, -0.47), (0.0, -0.555), (0.13, -0.47), (0.205, -0.33), (0.20, 0.03)], shades=[0.6, 0.9, 1])
        # A leather hinge from the hat down to the flap.
        bend = [(0.60, 2.30), (0.715, 2.305), (0.83, 2.235), (0.895, 2.125), (0.925, 1.99)]
        path = []
        for i, (x, y) in enumerate(bend):
            way = (Vector(bend[min(i + 1, 4)]) - Vector(bend[max(i - 1, 0)])).normalized()
            path.append(((s * x, y, 0.0), (0, 0, 1), (s * -way.y, way.x, 0)))
        span = (0.17, 0.19, 0.215, 0.225, 0.215)
        shell.sweep(path, lambda i: [(-span[i], 0), (-span[i] + 0.012, 0.035), (span[i] - 0.012, 0.035), (span[i], 0)], deep=lambda i, j: (0.7, 1, 0.7, 0.5)[j])
        # Ice on the locks.
        for u, v, long_ in ((-0.21, -0.66, 0.15), (-0.01, -0.69, 0.13)):
            q = at(u, v, 0.09)
            icicle(ice, q, long_)
        icicle(ice, (s * 0.555, 2.045, -0.545), 0.20)
    icicle(ice, (0.17, 1.575, 0.735), 0.19)
    flat = frame((0, 2.225, -0.902), (-1, 0, 0), (0, 1, 0.12))
    bent = lambda u, v, w: flat(u, v, w - 0.35 * u * u + 0.10 * max(0, v - 0.05))
    badge.turn(bent, [(0.13, -0.03), (0.13, 0.012), (0.115, 0.026), (0.088, 0.026), (0.078, 0.014)], 10, shades=[0.7, 1, 1, 0.7, 0.85], spin=0.5)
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

    stops = spread(16)
    wrap.skin([[up(skull(a, edge(a) + 0.03, 0.045), edge(a) + 0.03) for a in stops]] + [[bulb(a, t) for a in stops] for t in (0.0, 0.3, 0.56, 0.78, 0.92)], shade=lambda i, j: 0.5, lid=0.02)
    # Six folded lengths of cloth that cross each other. Each is a ring that leans another way.
    for middle, tilt, turn, wide in ((0.30, 0.035, 40, 0.215), (0.40, 0.085, 205, 0.205), (0.50, 0.095, 310, 0.20), (0.61, 0.11, 130, 0.19), (0.72, 0.11, 250, 0.18), (0.85, 0.09, 20, 0.17)):
        ring = spread(20 if middle < 0.6 else 16)
        points, faces, tone = [], [], {}
        lift = 0.012 * math.sin(turn)
        for k, a in enumerate(ring):
            m = middle + tilt * math.cos(math.radians(a - turn)) + 0.012 * math.sin(math.radians(3 * a + turn))
            for d, o in ((-0.5, -0.03), (-0.38, 0.052), (0.05, 0.028), (0.34, 0.06), (0.5, -0.03)):
                points.append(bulb(a, min(0.985, max(0.0, m + d * wide)), o + lift + 0.012))
        for k in range(len(ring)):
            for j in range(5):
                tone[len(faces)] = (0.72, 1.0, 0.86, 0.75, 1)[j]
                faces.append((k * 5 + j, k * 5 + (j + 1) % 5, ((k + 1) % len(ring)) * 5 + (j + 1) % 5, ((k + 1) % len(ring)) * 5 + j))
        wrap.add(points, faces, tone, hidden={i for i in range(len(faces)) if i % 5 == 4})
    # A twisted band around the lower edge.
    ring = spread(30)
    path = [(up(egg(a, 0.70, 0.735, n=2.3) * 0.985, edge(a) + 0.075), (0, 1, 0), toward(a)) for a in ring]
    twist = lambda i: ((i % 5) / 5) * 0.15 - 0.06
    band.sweep(path, lambda i: [(-0.10, to_skull(ring[i], path[i][0], -0.10)), (-0.095, 0.045), (twist(i) - 0.012, 0.085), (twist(i) + 0.03, 0.055), (0.095, 0.06), (0.115, -0.03)], closed=True, hide={5}, deep=lambda i, j: (0.7, 1, 0.55, 0.95, 0.7, 1)[j])
    # The knot on the left: a hard middle, three loops and a torn tail.
    knot = Vector((-0.80, 2.10, 0.0))
    side = frame(knot, (0, 0, 1), (0, 1, 0))
    band.turn(side, [(0.05, -0.07), (0.095, 0.0), (0.10, 0.06), (0.055, 0.105)], 7, shades=[0.8, 1, 0.85, 0.85], wide=lambda i: 1.12 if i % 2 else 0.9)
    for angle, long in ((58, 0.235), (168, 0.225), (-48, 0.20)):
        c, d = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        loop = [(0.04, 0.02, 0.06), (0.12, 0.055, 0.15), (long - 0.03, 0.045, 0.19), (long + 0.03, 0.02, 0.10)]
        band.tube([side(c * r, d * r, h) for r, h, _ in loop], [w for _, _, w in loop], 7, 0.92, round_ends=False)
    tail = [((-0.80, 2.06, 0.02), 0.13, 0.0), ((-0.83, 1.88, 0.05), 0.20, 0.02), ((-0.805, 1.68, 0.075), 0.235, -0.012), ((-0.83, 1.50, 0.09), 0.25, 0.015)]
    path = [(q, (0, 0, 1), Vector((-1, 0.1, 0)).normalized()) for q, _, _ in tail]
    band.sweep(path, lambda i: [(-tail[i][1] / 2, 0), (-tail[i][1] / 2 + 0.012, 0.045), (tail[i][2], 0.03 if i else 0.05), (tail[i][1] / 2 - 0.012, 0.05), (tail[i][1] / 2, 0)], deep=lambda i, j: (0.8, 1, 0.82, 0.8, 0.6)[j], caps=(1, 0))
    at = frame((-0.83, 1.50, 0.09), (0, 0, 1), (0, 1, 0))
    band.stack(at, [(0, -0.002), (0, 0.022), (0.01, 0.045)], [(-0.125, 0.01), (-0.12, -0.10), (-0.075, -0.155), (-0.04, -0.075), (0.0, -0.18), (0.045, -0.09), (0.09, -0.13), (0.125, 0.01)], shades=[0.8, 1, 0.92], back=True)
    # The needle goes through the top of the wrap, with a coil of thread at its eye.
    a, b = Vector((0.90, 2.39, 0.05)), Vector((-0.42, 3.08, 0.05))
    way = (b - a).normalized()
    needle.tube([a, a.lerp(b, 0.10), a.lerp(b, 0.86)], [0.012, 0.074, 0.082], 6, round_ends=False)
    at = frame(b - way * 0.09 + Vector((0, 0, 0.027)), way.cross(Vector((0, 0, 1))) * -1, way)
    eye = [(0.028, -0.055), (0.036, 0.0), (0.028, 0.05), (0, 0.065), (-0.028, 0.05), (-0.036, 0.0), (-0.028, -0.055)]
    needle.stack(at, [(0.012, -0.054), (0, -0.042), (0, -0.012), (0.012, 0.0)], [(-0.03, -0.12), (0.03, -0.12), (0.085, -0.03), (0.085, 0.05), (0.045, 0.115), (-0.045, 0.115), (-0.085, 0.05), (-0.085, -0.03)], [eye], shades=[1, 1, 1, 1], back=True, tight=0.4)
    coil = [(0.05, -0.095)]
    for i in range(5):
        coil += [(0.088, -0.075 + i * 0.036), (0.066, -0.057 + i * 0.036)]
    coil.append((0.05, 0.105))
    thread.turn(frame(a.lerp(b, 0.80), Vector((0, 0, 1)), way.cross(Vector((0, 0, 1)))), coil, 8, shades=[0.8] + [0.95, 0.7] * 5 + [0.8], bottom=True)
    return [wrap, band, needle, thread]


# ---- Jinx: number thirteen


def spanner():
    """The outline of an open spanner that stands on its foot, 0.9 high."""
    return [(-0.075, -0.05), (-0.04, -0.09), (0.04, -0.09), (0.075, -0.05), (0.078, 0.08), (0.068, 0.42), (0.10, 0.52), (0.205, 0.60), (0.205, 0.78), (0.125, 0.845), (0.088, 0.80), (0.078, 0.66), (0.04, 0.625), (-0.04, 0.625), (-0.078, 0.66), (-0.082, 0.79), (-0.13, 0.82), (-0.205, 0.74), (-0.205, 0.60), (-0.10, 0.52), (-0.068, 0.42), (-0.078, 0.08)]


def jinx():
    helmet, horns = Piece("Head", "Helmet", "#2C2A35", smooth=56), Piece("Head", "Horns", "#92989C")
    staples, strap = Piece("Head", "Staples", "#D8CBAE"), Piece("Head", "Strap", BOOT)
    shape = (0.75, 0.76, 2.0, 2.54)
    low = lambda a: between(fold(a), [(46.5, 2.005), (51, 1.80), (56, 1.60), (62, 1.44), (70, 1.37), (110, 1.36), (140, 1.40), (180, 1.44)])
    half = [0, 12, 24, 35, 46.5, 51, 56, 62, 70, 84, 100, 116, 134, 150, 165, 180]
    stops = half + [360 - a for a in reversed(half[1:-1])]
    rows, liner = [[] for _ in range(7)], []
    for a in stops:
        y = low(a)
        full = egg(a, 0.75, 0.76)
        tuck = 1 - 0.05 * max(0, (1.75 - y) / 0.4)
        liner.append(up(skull(a, 1.9, 0.045), 2.215))
        rows[0].append(up(skull(a, max(1.40, y), 0.042), y + 0.02))
        rows[1].append(up(full * 0.985 * tuck, y))
        rows[2].append(up(full * (tuck + 1) / 2, y + (2.02 - y) * 0.45))
        for r, t in ((3, 0.05), (4, 0.36), (5, 0.62), (6, 0.85)):
            rows[r].append(dome(a, t, *shape, n=2.4))
    helmet.skin([liner] + rows, lid=0.045, shade=lambda i, j: (0.35, 0.45, 0.85, 1, 1, 1, 1, 1)[i], lined=True)
    # The rolled rim around the face.
    rim = [116, 100, 84, 70, 62, 56, 51, 46.5, 35, 22, 8]
    rim += [360 - a for a in reversed(rim)]
    helmet.tube([up(egg(a, 0.75, 0.76) * (0.955 - 0.05 * max(0, (1.75 - low(a)) / 0.4)), low(a) + 0.005) for a in rim], 0.075, 6, 0.8)
    # The crack, from the opening to the top, and a groove across the back.
    crack = [(-0.185, -0.80), (-0.25, -0.70), (-0.14, -0.62), (-0.235, -0.52), (-0.11, -0.40), (-0.18, -0.29), (-0.10, -0.16)]
    helmet.cuts.append(groove(crack, shape, 0.05, 0.045))
    back = Piece("Head", "cut", "#000000")
    path = []
    for x in (-0.42, -0.21, 0.0, 0.21, 0.42):
        y0 = 2.36
        a, b = 0.2, 0.9
        for _ in range(30):
            z = (a + b) / 2
            a, b = (z, b) if on_dome(x, z, *shape, n=2.4)[0].y > y0 else (a, z)
        q, out = on_dome(x, a, *shape, n=2.4)
        path.append((q, out.cross(Vector((1, 0, 0))).normalized(), out))
    back.sweep(path, [(-0.022, -0.045), (0.022, -0.045), (0.03, 0.05), (-0.03, 0.05)], 0.3)
    helmet.cuts.append(back)
    for (ax, az), (bx, bz), turn in zip(crack[1:5], crack[2:6], (12, -14, 8, -20)):
        q, out = on_dome((ax + bx) / 2, (az + bz) / 2, *shape, n=2.4)
        side = (Vector((math.cos(math.radians(turn)), 0, math.sin(math.radians(turn)))) - out * out.x).normalized()
        cross = out.cross(side).normalized()
        path = [(q + side * d + out * h, cross, (out + side * (0.6 if d > 0 else -0.6)).normalized()) for d, h in ((-0.115, -0.035), (-0.105, 0.012), (0.105, 0.012), (0.115, -0.035))]
        staples.sweep(path, [(-0.026, -0.012), (-0.02, 0.03), (0.02, 0.03), (0.026, -0.012)], shade=1.0)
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
            at = frame(q + out * 0.03 + (line[2][0] - q) * 0.45, across, out.cross(across))
            strap.stack(at, [(0, -0.012), (0.01, 0.026)], cut_box(0.15, 0.13, 0.02), [[(-0.04, -0.03), (-0.04, 0.03), (0.04, 0.03), (0.04, -0.03)]], shades=[0.9, 1], tight=0.3)
    return [helmet, horns, staples, strap]


def groove(line, shape, wide, deep):
    """A knife along a zigzag over a dome."""
    knife = Piece("Head", "cut", "#000000")
    path = []
    for i, (x, z) in enumerate(line):
        q, out = on_dome(x, max(-0.735, z), *shape, n=2.4)
        if z < -0.735:
            q = q + Vector((0, -0.10, z + 0.735))
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        way = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        path.append((q, way.cross(out).normalized(), out))
    ends = {0: 1.0, len(line) - 1: 0.25}
    knife.sweep(path, lambda i: [(-wide / 2 * ends.get(i, 1) * 0.6, -deep), (wide / 2 * ends.get(i, 1) * 0.6, -deep), (wide / 2 * ends.get(i, 1) * 1.2, 0.05), (-wide / 2 * ends.get(i, 1) * 1.2, 0.05)], 0.25)
    return knife


# ---- Arc: welds


def arc():
    mask, front = Piece("Head", "Mask", "#34373E", smooth=40), Piece("Head", "Frame", "#B65A22")
    window, straps = Piece("Head", "Window", "#5CC6DE"), Piece("Head", "Straps", BOOT)
    # Three upright lines on each side: beside the window, at the corner and at the ear. Rows from the chin to the forehead.
    beside = [(0.36, 1.24, -0.80), (0.42, 1.44, -0.875), (0.445, 1.70, -0.92), (0.43, 2.0, -0.87), (0.40, 2.22, -0.75), (0.36, 2.42, -0.55)]
    corner = [(0.595, 1.33, -0.565), (0.67, 1.48, -0.55), (0.69, 1.70, -0.54), (0.685, 1.98, -0.515), (0.63, 2.19, -0.44), (0.545, 2.35, -0.33)]
    behind = [(0.695, 1.53, -0.14), (0.695, 1.60, -0.06), (0.695, 1.74, -0.05), (0.695, 1.95, -0.05), (0.68, 2.09, -0.07), (0.65, 2.19, -0.13)]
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
            faces.append((i * wide + j, i * wide + j + 1, (i + 1) * wide + j + 1, (i + 1) * wide + j))
            tone[len(faces)] = 0.45
            faces.append((back + i * wide + j, back + (i + 1) * wide + j, back + (i + 1) * wide + j + 1, back + i * wide + j + 1))
    around = [(0, j) for j in range(wide)] + [(i, wide - 1) for i in range(1, tall)] + [(tall - 1, j) for j in range(wide - 2, -1, -1)] + [(i, 0) for i in range(tall - 2, 0, -1)]
    for k, (i, j) in enumerate(around):
        a, b = around[(k + 1) % len(around)]
        faces.append((i * wide + j, a * wide + b, back + a * wide + b, back + i * wide + j))
    mask.add(points, faces, tone)

    def face(u, v, w):
        """A point on the front of the mask, u to the pilot's left."""
        z = between(v, [(q[1], q[2] - 0.012) for q in beside])
        t = 0.02
        lean = (between(v + t, [(q[1], q[2]) for q in beside]) - between(v - t, [(q[1], q[2]) for q in beside])) / (2 * t)
        n = Vector((0, lean, -1)).normalized()
        return Vector((-u, v, z)) + n * w

    # A raised plate on the forehead, and two slots to breathe through.
    mask.stack(face, [(0, -0.01), (0, 0.022), (0.016, 0.038)], [(-0.21, 2.075), (0.21, 2.075), (0.255, 2.14), (0.255, 2.215), (0.19, 2.36), (-0.19, 2.36), (-0.255, 2.215), (-0.255, 2.14)], shades=[0.7, 1, 1])
    for y in (1.395, 1.315):
        w = 0.25 if y > 1.35 else 0.21
        slot = [(-w + 0.03, y - 0.014), (-w + 0.03, y + 0.014), (w - 0.03, y + 0.014), (w - 0.03, y - 0.014)]
        mask.stack(face, [(0, -0.01), (0.006, 0.026)], [(-w, y - 0.03), (w, y - 0.03), (w + 0.01, y), (w, y + 0.03), (-w, y + 0.03), (-w - 0.01, y)], [slot], shades=[0.9, 1], tight=0.3)
        mask.stack(face, [(0, -0.005), (0, 0.006)], list(reversed(slot)), shades=[0.2, 0.2])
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
        front.turn(ear(s, 1.86, -0.015), [(0.10, 0.69), (0.19, 0.725), (0.19, 0.80), (0.15, 0.835), (0.07, 0.835), (0.06, 0.81)], 12, shades=[0.55, 0.9, 1, 1, 0.6, 0.65], wide=notch)
    knob = frame((0, 1.86, 0.70), (1, 0, 0), (0, 1, 0))
    front.turn(knob, [(0.14, -0.01), (0.14, 0.055), (0.11, 0.085), (0.05, 0.085)], 12, shades=[0.8, 1, 1, 0.65], wide=notch)
    # The straps: one around the back of the head, one over the top, and a piece that joins them.
    line = [84, 96, 110, 124, 137, 150, 165, 180]
    line += [360 - a for a in reversed(line[:-1])]
    leather = [(-0.10, 0), (-0.092, 0.036), (-0.066, 0.046), (0.066, 0.046), (0.092, 0.036), (0.10, 0)]
    path = [(skull(a, 1.80, 0.036) + Vector((0, 0.06, 0)), (0, 1, 0), toward(a)) for a in line]
    straps.sweep(path, leather, hide={5}, deep=lambda i, j: (0.7, 0.75, 1, 0.75, 0.7, 1)[j])
    over = [(0, 2.36, -0.555), (0, 2.262, -0.38)]
    for deg in (62, 80, 90, 100, 118, 136, 156, 180):
        a = math.radians(deg)
        z, y = -math.cos(a), math.sin(a)
        q = Vector((0, 1.817 + (HEAD_ROUND + 0.03) * y, (0.22 if z > 0.0 else -0.22 if z < 0 else 0) + (HEAD_ROUND + 0.03) * z))
        over.append(q)
    over_top(straps, over, [(-0.09, 0), (-0.083, 0.036), (-0.06, 0.046), (0.06, 0.046), (0.083, 0.036), (0.09, 0)], hide={5}, deep=lambda i, j: (0.7, 0.75, 1, 0.75, 0.7, 1)[j])
    at = frame((0, 1.88, 0.655), (1, 0, 0), (0, 1, 0))
    straps.stack(at, [(0, -0.03), (0, 0.016), (0.018, 0.032)], [(-0.24, -0.11), (0.24, -0.11), (0.24, 0.085), (0.125, 0.12), (0.115, 0.20), (-0.115, 0.20), (-0.125, 0.12), (-0.24, 0.085)], shades=[0.7, 0.8, 0.88])
    for u in (-0.19, 0.19):
        rivet(straps, at(u, -0.015, 0.03), (0, 0, 1), 0.07, 0.025, 6, 1.0)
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
