"""Models the wrecks of the arena: python wrecks.py -- <out folder>

Every wreck is a function that adds pieces to a Wreck. Sizes are studs, z is up, and the middle of the ground under the
wreck is the origin. They stand in the game GROW times as large, so a mech of 100 studs is 40 here, and a pilot is 2.

What people build has the size it has in real life, so a mech is clearly too big for its stairs, doors and railings. Justin
asked for that on 2026-12-24. These wrecks are drawn in meters, with METER as their base: a pilot is 1.75 meters tall, and a
mech 35. Where the sizes come from is in docs/maps/arena-scale.md.

The faces lie on the cells of one picture sheet (wreck_textures.py): a plate shows a whole cell, a long or small face a
piece of one. So one set of pictures dresses all wrecks, and each has the paint of its own meshes. `solid` boxes are what
mechs and shots touch.
"""

import itertools
import json
import math
import os
import random
import sys

import bpy  # before bmesh, which it brings along
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wreck_textures import CELLS

# A cell shows 12 meters, so its bolts are as big as a fist and its letters as tall as a pilot. Larger faces get several.
SPAN = 14
# From this share of a cell on, a face shows all of one, unless it is this much longer than wide.
WHOLE, LONG = 0.6, 2.7
# Kinds that always show a whole cell, or a window would be cut in half.
FITTED = {"facade", "doors", "cars"}
# Kinds of faces that pick from several cells. Calm ones come up more often, so a busy one stands out.
KINDS = {
    "armor": ["calm"] * 6 + ["split"] * 3 + ["patched", "vents", "code"],
    "shell": ["calm"] * 12 + ["split"] * 4 + ["patched"] * 2,
    "plain": ["calm"],
    "old": ["patched", "calm", "rust", "split"],
    "wall": ["concrete"] * 24 + ["slab"],
    "lining": ["concrete"] * 40 + ["slab"],
    "skin": ["calm"],
    "ribbed": ["sheet"],
    "front": ["facade"] * 22 + ["slab"],
}
# Cells without letters on them can be shown the other way around.
MIRRORED = {"calm", "split", "sheet", "patched", "vents", "rust", "steel", "concrete", "slab"}
# These cells stand out, so each comes once in so many faces. Another one takes their place in between.
RARE = {"code": ("split", 24), "slab": ("concrete", 16)}
PAINT = {
    "bone": "#B4AD9C",
    "ochre": "#C98F2A",
    "red": "#8E3B28",
    "teal": "#3E7074",
    "sage": "#8A9A8C",
    "slate": "#66717A",
    "orange": "#C4602A",
}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# From meters to the studs of this file: a pilot of 1.75 meters is 5 studs tall in the game, which is 2.5 times as large.
METER = Matrix.Scale(5 / 1.75 / 2.5, 4)


def move(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def turn(degrees, axis="Z"):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def along(p, q):
    """A frame at p whose Z points at q."""
    return Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("Z", "Y").to_matrix().to_4x4()


class Wreck:
    def __init__(self, name, seed=1, base=METER, span=SPAN):
        self.name, self.random = name, random.Random(seed)
        self.meshes = {}  # (paint, how wide its edges are cut): points, faces, uvs and which faces are round
        self.solid = []
        self.spots = []
        self.base, self.span = base, span
        self.trim = 1.0  # makes the cut edges of a scaled piece smaller
        self.quiet = {}  # for each busy cell, how many faces still can't show it again
        self.coarse = 1.0  # makes the plates of armor() larger, so there are fewer

    def _mesh(self, paint, cut):
        return self.meshes.setdefault((paint, round(cut * self.trim, 2)), ([], [], [], []))

    def _rect(self, kind, wide, tall):
        """The part of the sheet for a face, as left, bottom, right and top from 0 to 1."""
        names = KINDS.get(kind, [kind])
        if kind in ("ribbed", "corrugated") and wide > tall * 3:  # one of the four containers in the cell
            column, row = CELLS["corrugated"]
            side = self.random.choice((2, 3)) if kind == "ribbed" else self.random.choice((0, 1, 2, 2, 3, 3))
            a, c = 0.004, 0.996
            if side > 1 and self.random.random() < 0.5:  # those without letters
                a, c = c, a
            return (column + a) / 4, (3 - row + (3 - side) / 4 + 0.004) / 4, (column + c) / 4, (3 - row + (4 - side) / 4 - 0.004) / 4
        if kind in ("ribbed", "corrugated"):  # another piece of the sheet each time, or its rust repeats on every one
            column, row = CELLS["sheet"]
            w, h = min(0.72, wide / self.span * 0.72), min(0.72, tall / self.span * 0.72)
            a, b = self.random.randrange(int((1 - w) * 24)) / 24, self.random.uniform(0.01, 0.99 - h)
            c, d = a + w, b + h
            if self.random.random() < 0.5:
                a, c = c, a
            return (column + a) / 4, (3 - row + b) / 4, (column + c) / 4, (3 - row + d) / 4
        whole = min(wide, tall) >= WHOLE * self.span and max(wide, tall) / min(wide, tall) <= LONG and kind != "skin"
        name = self.random.choice(names) if whole or kind == "front" else names[0]
        self.quiet = {key: left - 1 for key, left in self.quiet.items() if left > 1}
        again = name in self.quiet  # the same letters or the same hole twice, side by side, look like a mistake
        if name in RARE:
            calm, self.quiet[name] = RARE[name]
            name = calm if again else name
        column, row = CELLS[name]
        a, b, c, d = 0.012, 0.012, 0.988, 0.988
        if kind == "skin":  # plates around a middle: each takes another corner of the cell, or their rust makes a flower
            a, b = self.random.uniform(0.04, 0.5), self.random.uniform(0.04, 0.5)
            c, d = a + 0.44, b + 0.44
        elif not whole and name not in FITTED:
            w, h = min(wide / self.span, 0.9), min(tall / self.span, 0.9)
            a, b = self.random.uniform(0.05, 0.95 - w), self.random.uniform(0.05, 0.95 - h)
            c, d = a + w, b + h
        if name in MIRRORED and not again and self.random.random() < 0.5:
            a, c = c, a
        return (column + a) / 4, (3 - row + b) / 4, (column + c) / 4, (3 - row + d) / 4

    def _parts(self, length, thin):
        """How many cells lie side by side along an edge. Beams and rails stretch a single one."""
        return 1 if thin < 5 else max(1, round(length / self.span + 0.2))

    def face(self, paint, kind, points, cut=0.0):
        """A flat face of four points, from the lower left one on, as seen from outside."""
        p = [self.base @ Vector(q) for q in points]
        wide = ((p[1] - p[0]).length + (p[2] - p[3]).length) / 2
        tall = ((p[3] - p[0]).length + (p[2] - p[1]).length) / 2
        if wide < 0.01 or tall < 0.01:
            return
        across, up = self._parts(wide, min(wide, tall)), self._parts(tall, min(wide, tall))
        at = lambda u, v: p[0].lerp(p[1], u).lerp(p[3].lerp(p[2], u), v)
        verts, faces, uvs, round_ = self._mesh(paint, cut)
        n = len(verts)
        verts.extend(at(i / across, j / up) for j in range(up + 1) for i in range(across + 1))
        for j in range(up):
            for i in range(across):
                a, b, c, d = self._rect(kind, wide / across, tall / up)
                m = n + j * (across + 1) + i
                faces.append((m, m + 1, m + across + 2, m + across + 1))
                uvs.append(((a, b), (c, b), (c, d), (a, d)))
                round_.append(False)

    def piece(self, paint, points, part):
        """A flat face of four points that shows `part` of the sheet: left, bottom, right and top from 0 to 1."""
        verts, faces, uvs, round_ = self._mesh(paint, 0.0)
        n, (a, b, c, d) = len(verts), part
        verts.extend(self.base @ Vector(q) for q in points)
        faces.append((n, n + 1, n + 2, n + 3))
        uvs.append(((a, b), (c, b), (c, d), (a, d)))
        round_.append(False)

    def box(self, paint, kind, size, frame=Matrix(), taper=(1, 1), shift=(0, 0), cut=0.0, sides=None, ends=None, bare=""):
        """A box on its middle. `taper` is how wide its top is, `sides` another kind for its narrow faces and `ends` one for
        those along X. `bare` leaves out faces that nobody can see: "b" is the bottom and "t" the top."""
        frame = self.base @ frame
        grown = frame.to_scale()[0]
        x, y, z = (v * grown for v in size)
        middle = sorted((x, y, z))[1]
        counts = [self._parts(v, middle) for v in (x, y, z)]
        verts, faces, uvs, round_ = self._mesh(paint, cut)
        made = {}

        def corner(i, j, k):
            """The number of a point of the box. Faces share those on its edges, so that they can be cut."""
            key = (i, j, k)
            if key not in made:
                u, v, t = i / counts[0] - 0.5, j / counts[1] - 0.5, k / counts[2]
                made[key] = len(verts)
                verts.append(
                    frame
                    @ Vector(
                        (
                            u * size[0] * (1 + (taper[0] - 1) * t) + shift[0] * t,
                            v * size[1] * (1 + (taper[1] - 1) * t) + shift[1] * t,
                            (t - 0.5) * size[2],
                        )
                    )
                )
            return made[key]

        nx, ny, nz = counts
        widest = sorted((x * y, y * z, x * z))[1]
        for name, area, wide, tall, across, up, at in (
            ("s", x * z, x, z, nx, nz, lambda i, j: (i, 0, j)),
            ("e", y * z, y, z, ny, nz, lambda i, j: (nx, i, j)),
            ("n", x * z, x, z, nx, nz, lambda i, j: (nx - i, ny, j)),
            ("w", y * z, y, z, ny, nz, lambda i, j: (0, ny - i, j)),
            ("t", x * y, x, y, nx, ny, lambda i, j: (i, j, nz)),
            ("b", x * y, x, y, nx, ny, lambda i, j: (i, ny - j, 0)),
        ):
            if name in bare:
                continue
            look = ends if ends and name in "ew" else sides if sides and area < widest else kind
            for j in range(up):
                for i in range(across):
                    a, b, c, d = self._rect(look, max(wide / across, 0.02), max(tall / up, 0.02))
                    faces.append((corner(*at(i, j)), corner(*at(i + 1, j)), corner(*at(i + 1, j + 1)), corner(*at(i, j + 1))))
                    uvs.append(((a, b), (c, b), (c, d), (a, d)))
                    round_.append(False)

    def bar(self, paint, kind, p, q, thick, deep=None, cut=0.0):
        length = (Vector(q) - Vector(p)).length
        if length > 0.01:
            # Turned so that the length lies along the width of the picture, where the lines of the steel run.
            frame = along(p, q) @ move(0, 0, length / 2) @ turn(-90, "Y")
            self.box(paint, kind, (length, deep or thick, thick), frame, cut=cut)

    def rod(self, paint, p, q, thick):
        """A thin pipe of three sides, for handrails and ladders."""
        p, q = Vector(p), Vector(q)
        if (q - p).length < 0.01:
            return
        frame = self.base @ along(p, q)
        verts, faces, uvs, round_ = self._mesh(paint, 0.0)
        n = len(verts)
        for z in (0, (q - p).length):
            verts.extend(frame @ Vector((math.cos(a) * thick * 0.6, math.sin(a) * thick * 0.6, z)) for a in (0.5, 2.6, 4.7))
        a, b, c, d = self._rect("calm", 1, 0.3)
        for i in range(3):
            faces.append((n + i, n + (i + 1) % 3, n + 3 + (i + 1) % 3, n + 3 + i))
            uvs.append(((a, b), (a, d), (c, d), (c, b)))
            round_.append(True)

    def truss(self, paint, p, q, wide, step, thick, kind="steel"):
        """A girder of four rails with braces between them."""
        length = (Vector(q) - Vector(p)).length
        frame = along(p, q)
        count, h = max(1, round(length / step)), wide / 2
        corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
        at = lambda x, y, z: frame @ Vector((x, y, z))
        for x, y in corners:
            self.bar(paint, kind, at(x, y, 0), at(x, y, length), thick * 1.5)
        for i in range(count + 1):
            for a in range(4):
                (x0, y0), (x1, y1) = corners[a], corners[(a + 1) % 4]
                low, high = i * length / count, (i + 1) * length / count
                self.bar(paint, kind, at(x0, y0, low), at(x1, y1, low), thick)
                if i < count:
                    if (i + a) % 2:
                        x0, y0, x1, y1 = x1, y1, x0, y0
                    self.bar(paint, kind, at(x0, y0, low), at(x1, y1, high), thick * 0.8)

    def tube(self, paint, kind, rings, frame=Matrix(), panels=8, faces=6, keep=None, inside=False, caps=None):
        """A round wall through rings of (radius, height). It has `panels` plates around, each of `faces` flat faces.

        `keep(angle, index)` can leave faces out, `inside` turns it to face its axis, and `caps` closes the ends with a kind.
        """
        verts, polygons, uvs, round_ = self._mesh(paint, 0.0)
        grown = (self.base @ frame).to_scale()[0]
        around = round(2 * math.pi * max(r for r, _ in rings) * grown / self.span)
        if around > panels:
            panels, faces = around, max(1, round(panels * faces / around))
        if not keep:  # a long wall gets several cells on top of each other
            split = [rings[0]]
            for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
                parts = max(1, round(math.hypot(r1 - r0, z1 - z0) * grown / self.span + 0.2))
                split += [(r0 + (r1 - r0) * i / parts, z0 + (z1 - z0) * i / parts) for i in range(1, parts + 1)]
            rings = split
        count = panels * faces
        n = len(verts)
        for radius, z in rings:
            for i in range(count):
                a = 2 * math.pi * i / count
                verts.append(self.base @ frame @ Vector((math.cos(a) * radius, math.sin(a) * radius, z)))
        for j in range(len(rings) - 1):
            tall = math.hypot(rings[j + 1][0] - rings[j][0], rings[j + 1][1] - rings[j][1])
            for k in range(panels):
                a, b, c, d = self._rect(
                    kind, 2 * math.pi * max(rings[j][0], rings[j + 1][0], 0.02) * grown / panels, max(tall * grown, 0.02)
                )
                for i in range(faces):
                    m = k * faces + i
                    if keep and not keep(2 * math.pi * (m + 0.5) / count, j):
                        continue
                    u0, u1 = a + (c - a) * i / faces, a + (c - a) * (i + 1) / faces
                    q = (n + j * count + m, n + j * count + (m + 1) % count, n + (j + 1) * count + (m + 1) % count, n + (j + 1) * count + m)
                    uv = ((u0, b), (u1, b), (u1, d), (u0, d))
                    if inside:
                        q, uv = tuple(reversed(q)), tuple(reversed(uv))
                    polygons.append(q)
                    uvs.append(uv)
                    round_.append(True)
        for j, up in ((0, False), (len(rings) - 1, True)) if caps else ():
            radius = rings[j][0]
            a, b, c, d = self._rect(caps, radius * 1.8 * grown, radius * 1.8 * grown)
            ring = [n + j * count + i for i in range(count)]
            uv = [
                (
                    (a + c) / 2 + (c - a) / 2 * math.cos(2 * math.pi * i / count),
                    (b + d) / 2 + (d - b) / 2 * math.sin(2 * math.pi * i / count),
                )
                for i in range(count)
            ]
            polygons.append(tuple(ring if up else reversed(ring)))
            uvs.append(tuple(uv if up else reversed(uv)))
            round_.append(True)

    def surface(self, paint, kind, grid, panel=(3, 3), keep=None, back=None):
        """A bent sheet through rows of points. Each `panel` of faces shows one cell, and `back` is the kind on its other side."""
        tall = len(grid[0])

        def under(i, j):  # the same place on the other side of the sheet, which is 2 studs thick
            a = Vector(grid[min(i + 1, len(grid) - 1)][j]) - Vector(grid[max(i - 1, 0)][j])
            b = Vector(grid[i][min(j + 1, tall - 1)]) - Vector(grid[i][max(j - 1, 0)])
            return Vector(grid[i][j]) - a.cross(b).normalized() * 2

        for turned, look in ((False, kind), (True, back)) if back else ((False, kind),):
            verts, polygons, uvs, round_ = self._mesh(paint, 0.0)
            n = len(verts)
            verts.extend(self.base @ (under(i, j) if turned else Vector(grid[i][j])) for i in range(len(grid)) for j in range(tall))
            for i0 in range(0, len(grid) - 1, panel[0]):
                for j0 in range(0, tall - 1, panel[1]):
                    a, b, c, d = self._rect(look, self.span, self.span)
                    for i in range(i0, min(i0 + panel[0], len(grid) - 1)):
                        for j in range(j0, min(j0 + panel[1], tall - 1)):
                            if keep and not keep(i, j):
                                continue
                            u = [a + (c - a) * (i + k - i0) / panel[0] for k in (0, 1)]
                            v = [b + (d - b) * (j + k - j0) / panel[1] for k in (0, 1)]
                            q = [n + i * tall + j, n + (i + 1) * tall + j, n + (i + 1) * tall + j + 1, n + i * tall + j + 1]
                            uv = [(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])]
                            polygons.append(tuple(reversed(q)) if turned else tuple(q))
                            uvs.append(tuple(reversed(uv)) if turned else tuple(uv))
                            round_.append(True)

    def pipe(self, paint, kind, p, q, radius, panels=2, faces=6, flange=0.0):
        """A closed pipe, with a flange at every `flange` studs."""
        length = (Vector(q) - Vector(p)).length
        frame = along(p, q)
        parts = max(1, round(length / max(radius * 6, 12)))
        self.tube(paint, kind, [(radius, length * i / parts) for i in range(parts + 1)], frame, panels, faces, caps="steel")
        if flange:
            for i in range(int(length // flange) + 1):
                z = min(i * flange, length - 1)
                self.tube(
                    paint, "steel", [(radius, z - 3), (radius * 1.28, z - 2), (radius * 1.28, z + 2), (radius, z + 3)], frame, panels, faces
                )

    def armor(self, paint, size, frame=Matrix(), taper=(1, 1), thick=0.06, holes=0.07, cut=1.0):
        """A big armored block: a dark core, large plates of two depths with gaps on every side, and a cap."""
        w = self.random
        half = [v / 2 for v in size]
        self.box(paint, "machine", tuple(v * 0.93 for v in size), frame, taper, cut=0.0)
        deep = min(size) * thick
        ideal = min(size) * 0.62 * self.coarse
        rows = max(1, min(3, round(size[2] / ideal)))
        # The rows differ in height, or a block reads as a stack of bricks.
        edges = {1: (-0.5, 0.5), 2: (-0.5, 0.1, 0.5), 3: (-0.5, -0.08, 0.27, 0.5)}[rows]
        for axis in (0, 1):
            for side in (-1, 1):
                wide, out, lean_by, narrow = (size[1], half[0], taper[0], taper[1]) if axis == 0 else (size[0], half[1], taper[1], taper[0])
                lean = math.atan2(out * (1 - lean_by), size[2]) * side
                for j, (low, high) in enumerate(zip(edges, edges[1:])):
                    count = max(1, min(4, round(wide / ideal / 1.15)))
                    if count > 1 and j % 2:
                        count -= 1
                    for i in range(count):
                        if w.random() < holes:
                            continue
                        middle = (low + high) / 2
                        shrink = 1 + (middle + 0.5) * (narrow - 1)
                        at = out * (1 + (middle + 0.5) * (lean_by - 1))
                        across = ((i + 0.5) / count - 0.5) * wide * shrink
                        extra = deep * (1.35 if (i + j) % 2 else 1.0)
                        plate = (wide * shrink / count * 0.965, extra * 2, size[2] * (high - low) * 0.965)
                        if axis == 0:
                            t = move(side * at, across, middle * size[2]) @ turn(math.degrees(-lean), "Y") @ turn(90)
                        else:
                            t = move(across, side * at, middle * size[2]) @ turn(math.degrees(lean), "X")
                        self.box(paint, "armor", plate, frame @ t, cut=cut, sides="plain")
        top = (size[0] * taper[0], size[1] * taper[1])
        self.box(paint, "armor", (top[0] * 0.9, top[1] * 0.9, deep * 2), frame @ move(0, 0, half[2]), (0.9, 0.9), cut=cut, sides="plain")
        self.box(paint, "machine", (top[0] * 0.5, top[1] * 0.4, deep * 2.4), frame @ move(0, 0, half[2] + deep), (0.85, 0.85), cut=cut)

    def block(self, size, frame=Matrix(), shape="Block"):
        """What mechs and shots touch: an invisible box, or a cylinder along Z."""
        self.solid.append({"shape": shape, "size": [round(v, 2) for v in size], "frame": self.base @ frame})

    def spot(self, x, y, z=4.0):
        self.spots.append(tuple(self.base @ Vector((x, y, z))))

    def center(self, x, y):
        """Moves the whole wreck so that this point becomes its middle."""
        by = move(-x, -y)
        for verts, *_ in self.meshes.values():
            verts[:] = [by @ v for v in verts]
        for box in self.solid:
            box["frame"] = by @ box["frame"]
        self.spots = [tuple(by @ Vector(p)) for p in self.spots]

    def objects(self):
        """One Blender object for each paint, with cut edges and soft shading."""
        made = {}
        for (paint, cut), (verts, faces, uvs, round_) in self.meshes.items():
            mesh = bpy.data.meshes.new(f"{self.name}_{paint}")
            mesh.from_pydata([tuple(v) for v in verts], [], faces)
            layer = mesh.uv_layers.new(name="UVMap")
            layer.data.foreach_set("uv", [v for face in uvs for corner in face for v in corner])
            mesh.shade_smooth()
            mesh.set_sharp_from_angle(angle=math.radians(32))
            thing = bpy.data.objects.new(mesh.name, mesh)
            bpy.context.scene.collection.objects.link(thing)
            if cut:
                edge = thing.modifiers.new("cut", "BEVEL")
                edge.width, edge.segments, edge.limit_method = cut, 1, "ANGLE"
                edge.angle_limit, edge.harden_normals = math.radians(40), True
            made.setdefault(paint, []).append(thing)
        return made


# --- what people use, in meters ------------------------------------------------------------------------------------------


def rail(w, paint, points, frame=Matrix(), gap=5.0, high=1.1, bars=2):
    """A handrail along some points: posts, a bar at the top and one in the middle."""
    points = [Vector(p) for p in points]
    for p, q in zip(points, points[1:]):
        count = max(1, round((q - p).length / gap))
        for i in range(count):
            at = p.lerp(q, i / count)
            w.rod(paint, frame @ at, frame @ (at + Z * high), 0.1)
        parts = max(1, math.ceil((q - p).length / 60))
        for up in (high, high * 0.55)[:bars]:
            for i in range(parts):
                w.rod(paint, frame @ (p.lerp(q, i / parts) + Z * up), frame @ (p.lerp(q, (i + 1) / parts) + Z * up), 0.09)


def round_rail(w, paint, radius, z, frame=Matrix(), first=0.0, last=2 * math.pi, gap=6.0):
    count = max(3, round((last - first) * radius / gap))
    spots = [first + (last - first) * i / count for i in range(count + 1)]
    rail(w, paint, [(math.cos(a) * radius, math.sin(a) * radius, z) for a in spots], frame, 99, bars=1)


def step(w, paint, long, wide, frame):
    """One step of a stair: its top and its underside."""
    x, y = long / 2, wide / 2
    at = [frame @ Vector(v) for v in ((-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0))]
    low = [frame @ Vector(v) for v in ((-x, y, -0.09), (x, y, -0.09), (x, -y, -0.09), (-x, -y, -0.09))]
    w.face(paint, "steel", at)
    w.face(paint, "steel", low)


def stair(w, paint, p, q, frame=Matrix(), wide=1.3):
    """A straight flight of steps, with a rail on both sides."""
    p, q = Vector(p), Vector(q)
    along_, steps = q - p, max(2, round((q.z - p.z) / 0.5))
    flat_ = Vector((along_.x, along_.y, 0)).normalized()
    side = Vector((-flat_.y, flat_.x, 0)) * wide / 2
    for i in range(steps):
        at = p.lerp(q, (i + 0.5) / steps)
        turned = Matrix.Translation(at) @ flat_.to_track_quat("X", "Z").to_matrix().to_4x4()
        step(w, paint, 0.5, wide, frame @ turned)
    for s in (-1, 1):
        w.bar(paint, "steel", frame @ (p + side * s), frame @ (q + side * s), 0.12, 0.3)
        w.rod(paint, frame @ (p + side * s + Z * 1.1), frame @ (q + side * s + Z * 1.1), 0.09)


def stair_tower(w, paint, x, y, high, frame=Matrix(), level=4.0):
    """Flights that go back and forth between four posts, as on every big crane and tank."""
    here = frame @ move(x, y)
    count = max(1, round(high / level))
    for a in (-3, 3):
        for b in (-1.6, 1.6):
            w.bar(paint, "steel", here @ Vector((a, b, 0)), here @ Vector((a, b, high + 1.2)), 0.22)
    for i in range(count):
        z0, z1, way = high * i / count, high * (i + 1) / count, 1 if i % 2 else -1
        stair(w, paint, (-1.9 * way, 0.75 * way, z0), (1.9 * way, 0.75 * way, z1), here, 1.2)
        w.box(paint, "steel", (1.2, 3.2, 0.12), here @ move(2.4 * way, 0, z1))


def spiral(w, paint, radius, low, high, frame=Matrix(), first=0.4):
    """A stair that winds up around a tank. It climbs 0.7 meters on every meter."""
    steps = int((high - low) / 0.5)
    at = lambda i, out, z: frame @ Vector(
        (math.cos(first + i * 0.71 / radius) * (radius + out), math.sin(first + i * 0.71 / radius) * (radius + out), low + i * 0.5 + z)
    )
    for i in range(steps):
        step(w, paint, 1.3, 0.66, frame @ turn(math.degrees(first + i * 0.71 / radius)) @ move(radius + 0.75, 0, low + i * 0.5))
    for i in range(0, steps, 6):
        j = min(i + 6, steps)
        w.bar(paint, "steel", at(i, 1.4, 0), at(j, 1.4, 0), 0.16)
        w.rod(paint, at(i, 1.4, 1.1), at(j, 1.4, 1.1), 0.09)
        w.rod(paint, at(i, 1.4, 0), at(i, 1.4, 1.1), 0.09)
    return first + steps * 0.71 / radius


def door(w, frame, paint="slate", wide=1.1, high=2.2):
    """A door for people in a wall that faces +X, with its lamp."""
    w.box(paint, "machine", (0.12, wide, high), frame @ move(0.05, 0, high / 2))
    for side in (-1, 1):
        w.box("ochre", "calm", (0.22, 0.14, high + 0.1), frame @ move(0.08, side * (wide / 2 + 0.06), high / 2))
    w.box("ochre", "calm", (0.9, wide + 0.5, 0.12), frame @ move(0.4, 0, high + 0.2))


def car(w, paint, frame, pressed=False):
    """A parked car, 4.5 meters long. A mech steps over it. A `pressed` one lies in a heap and lost its wheels."""
    w.box(paint, "calm", (4.5, 1.8, 0.62), frame @ move(0, 0, 0.66), (0.97, 0.94))
    if pressed:
        w.box(paint, "machine", (2.4, 1.66, 0.3), frame @ move(-0.2, 0, 1.08), (0.72, 0.86), bare="b")
        return
    w.box(paint, "calm", (2.5, 1.62, 0.52), frame @ move(-0.2, 0, 1.23), (0.66, 0.84), bare="b")
    w.box(paint, "machine", (2.1, 1.66, 0.34), frame @ move(-0.2, 0, 1.2), (0.76, 0.88), bare="b")
    for x in (-1.4, 1.4):
        for y in (-0.82, 0.82):
            w.box("slate", "machine", (0.66, 0.2, 0.66), frame @ move(x, y, 0.33), bare="b" + ("n" if y < 0 else "s"))


def lamp(w, x, y, turned=0.0, high=9.0):
    here = move(x, y) @ turn(turned)
    w.bar("slate", "steel", here @ Vector((0, 0, -1)), here @ Vector((0, 0, high)), 0.24)
    w.bar("slate", "steel", here @ Vector((0, 0, high)), here @ Vector((2.2, 0, high + 0.5)), 0.16)
    w.box("bone", "calm", (1.1, 0.4, 0.2), here @ move(2.4, 0, high + 0.45))


def hut(w, paint, frame, floors=1):
    """Site offices: cabins of six meters, stacked, with doors, windows and an outside stair."""
    for k in range(floors):
        w.box(paint, "calm", (6, 2.6, 2.7), frame @ move(0, 0, 1.4 + k * 2.8))
        for x in (-1.9, 0.1):
            w.box("slate", "machine", (1.2, 0.1, 1.0), frame @ move(x, -1.32, 1.7 + k * 2.8))
        door(w, frame @ move(2.1, -1.3, 0.1 + k * 2.8) @ turn(-90), paint)
        if k:
            w.box(paint, "steel", (6.4, 1.2, 0.1), frame @ move(0, -1.95, k * 2.8))
            rail(w, "ochre", [(-3.2, -2.5, k * 2.8), (3.2, -2.5, k * 2.8)], frame, 2)
    if floors > 1:
        stair(w, "ochre", (-7.4, -1.95, 0), (-3.2, -1.95, 2.8), frame, 1.0)


BOX = (12.19, 2.44, 2.59)  # a freight container of 40 feet, in meters
FREIGHT = ("ochre", "red", "teal", "bone", "slate", "orange")
CARS = FREIGHT + ("sage", "slate", "bone")


def container(w, paint, frame):
    w.box(paint, "ribbed" if paint == "bone" else "corrugated", BOX, frame, ends="doors")


def stack(w, frame, bays, rows, high):
    """Containers side by side and on top of each other. `high(bay, row)` is how many stand in a place. Only faces that can
    be seen are made."""
    long, wide, tall = BOX
    count = [[max(0, high(i, j)) for j in range(rows)] for i in range(bays)]
    of = lambda i, j: count[i][j] if 0 <= i < bays and 0 <= j < rows else 0
    for i in range(bays):
        for j in range(rows):
            for k in range(count[i][j]):
                paint = w.random.choice(FREIGHT)
                x0, x1, z0, z1 = (i - bays / 2) * long, (i - bays / 2 + 1) * long, k * tall, (k + 1) * tall
                y0, y1 = (j - rows / 2) * wide, (j - rows / 2 + 1) * wide
                at = lambda *points: [frame @ Vector(p) for p in points]
                look = "ribbed" if paint == "bone" else "corrugated"
                if of(i, j - 1) <= k:
                    w.face(paint, look, at((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)))
                if of(i, j + 1) <= k:
                    w.face(paint, look, at((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)))
                if of(i - 1, j) <= k:
                    w.face(paint, "doors", at((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)))
                if of(i + 1, j) <= k:
                    w.face(paint, "doors", at((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)))
                if k == count[i][j] - 1:
                    w.face(paint, "ribbed", at((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))


def stacked(w, frame, bays, rows, least, most):
    """A block of a container yard with a ragged top, and its solid shapes."""
    tops = [w.random.randint(least, most) for _ in range(bays)]
    stack(w, frame, bays, rows, lambda i, j: tops[i] - (w.random.random() < 0.3) - (w.random.random() < 0.12) * 2)
    for i, top in enumerate(tops):
        w.block((BOX[0], rows * BOX[1], top * BOX[2]), frame @ move((i - (bays - 1) / 2) * BOX[0], 0, top * BOX[2] / 2))


def silos(w, frame, across, deep, high, radius=7.0):
    """Grain silos of concrete with a gallery on top, like the Swissmill Tower in Zurich, which is 118 meters high."""
    for i in range(across):
        for j in range(deep):
            edge = i in (0, across - 1) or j in (0, deep - 1)
            if edge:
                w.tube(
                    "bone",
                    "wall",
                    [(radius, -1), (radius, high)],
                    frame @ move((i - (across - 1) / 2) * radius * 1.98, (j - (deep - 1) / 2) * radius * 1.98),
                    4,
                    6,
                )
    long, wide = across * radius * 1.98, deep * radius * 1.98
    w.box("bone", "concrete", (long + 1, wide + 1, 1.2), frame @ move(0, 0, high + 0.6))
    w.box("bone", "front", (long * 0.94, min(wide * 0.7, 14.4), 7.2), frame @ move(0, 0, high + 4.8), bare="b")
    w.box("bone", "front", (14.4, min(wide * 0.8, 14.4), 18), frame @ move(-long / 2 + 9, 0, high + 10), bare="b")
    y, z = wide / 2 + 0.4, high + 1.2
    rail(w, "ochre", [(-long / 2, -y, z), (long / 2, -y, z), (long / 2, y, z), (-long / 2, y, z), (-long / 2, -y, z)], frame, 7, bars=1)
    stair_tower(w, "ochre", long / 2 + 3, 0, high + 1.2, frame, 5.0)
    for i in range(across - 1):
        door(w, frame @ move((i - (across - 2) / 2) * radius * 1.98, -wide / 2 + 1.6) @ turn(-90), "teal", 2.4, 3)
    w.block((long, wide, high + 8), frame @ move(0, 0, high / 2 + 4))
    w.block((14, min(wide * 0.8, 14.4), 18), frame @ move(-long / 2 + 9, 0, high + 10))


def shed(w, paint, frame, long, wide, high):
    """A hall where ships and trains are put together, as at Meyer Werft, whose halls are 75 meters high."""
    w.box(paint, "ribbed", (long, wide, high), frame @ move(0, 0, high / 2), bare="bt")
    w.box("slate", "ribbed", (long + 1, wide * 0.52, 5), frame @ move(0, wide * 0.25, high + 1.4) @ turn(-9, "X"), bare="b")
    w.box("slate", "ribbed", (long + 1, wide * 0.52, 5), frame @ move(0, -wide * 0.25, high + 1.4) @ turn(9, "X"), bare="b")
    for i in range(int(long // 12) + 1):  # its frame shows on the outside
        x = -long / 2 + i * long / int(long // 12)
        for side in (-1, 1):
            w.bar(
                "slate", "steel", frame @ Vector((x, side * (wide / 2 + 0.3), -1)), frame @ Vector((x, side * (wide / 2 + 0.3), high)), 0.9
            )
    for side in (-1, 1):
        for z in (high * 0.45, high * 0.8):  # bands of windows
            for i in range(int(long // 12)):
                w.box(
                    "slate",
                    "machine",
                    (8.6, 0.3, 3),
                    frame @ move(-long / 2 + (i + 0.5) * long / int(long // 12), side * wide / 2, z),
                    bare="tb",
                )
        gate = min(wide * 0.8, high * 0.9)
        w.box("ochre", "ribbed", (0.8, gate, high * 0.8), frame @ move(side * long / 2, 0, high * 0.4), bare="b")
        w.box("ochre", "hazard", (1.2, gate + 2, 1.6), frame @ move(side * long / 2, 0, high * 0.81))
        door(w, frame @ move(side * (long / 2 + 0.4), gate * 0.36) @ turn(0 if side > 0 else 180), "slate")
    rail(w, "ochre", [(-long / 2, 0, high + 5.6), (long / 2, 0, high + 5.6)], frame, 7, bars=1)
    stair_tower(w, "ochre", long * 0.3, -wide / 2 - 2.6, high, frame, 5.0)
    w.block((long, wide, high + 3), frame @ move(0, 0, high / 2 + 1.5))


def dome(w, x, y, radius, base=9.0):
    """A white ball that keeps the weather off an antenna, as at listening stations, on a round house."""
    here = move(x, y)
    w.tube("bone", "wall", [(radius * 0.86, -1), (radius * 0.86, base)], here, 12, 3, caps="concrete")
    middle_, low = base + radius * 0.72, -0.8
    rings = [
        (radius * math.cos(low + k * (math.pi / 2 - low) / 7), middle_ + radius * math.sin(low + k * (math.pi / 2 - low) / 7))
        for k in range(8)
    ]
    rings[-1] = (0.3, rings[-1][1])
    w.tube("bone", "calm", rings, here, 14, 2)
    round_rail(w, "ochre", radius * 0.85, base, here)
    door(w, here @ turn(-90) @ move(radius * 0.86, 0), "teal", 1.6)
    w.block((radius * 1.8, radius * 1.8, base + radius * 1.6), here @ move(0, 0, (base + radius * 1.6) / 2), "Cylinder")


# --- the wrecks -------------------------------------------------------------------------------------------------------


def quay_crane(w, frame, boom_up=False):
    """The crane that unloads ships: 75 meters to its beam's top, on four legs that trucks drive between."""
    for x in (-15, 15):
        for y in (-13, 13):
            w.box("red", "shell", (2.2, 2.2, 46), frame @ move(x, y, 23), (0.9, 0.9), cut=0.15)
            w.box("slate", "machine", (3, 9, 2), frame @ move(x, y, 1))
            w.block((3, 5, 46), frame @ move(x, y, 23))
        w.box("red", "shell", (2, 26, 2.4), frame @ move(x, 0, 14))
        w.bar("red", "steel", frame @ Vector((x, -13, 16)), frame @ Vector((x, 13, 44)), 0.9)
    for y in (-13, 13):
        w.box("red", "shell", (30, 2, 2.6), frame @ move(0, y, 45))
        w.box("red", "shell", (30, 1.6, 2), frame @ move(0, y, 15))
        w.bar("red", "steel", frame @ Vector((-15, y, 46)), frame @ Vector((4, y * 0.3, 74)), 1)
        w.bar("red", "steel", frame @ Vector((15, y, 46)), frame @ Vector((4, y * 0.3, 74)), 1)
    w.truss("red", frame @ Vector((-42, 0, 48)), frame @ Vector((16, 0, 48)), 5, 6, 0.4, "calm")
    tip = Vector((44, 0, 104)) if boom_up else Vector((82, 0, 48))
    w.truss("red", frame @ Vector((16, 0, 48)), frame @ tip, 5, 6, 0.4, "calm")
    for share in (0.5, 0.95):
        w.bar("slate", "steel", frame @ Vector((4, 0, 74)), frame @ Vector((16, 0, 48)).lerp(tip, share), 0.3)
    w.bar("slate", "steel", frame @ Vector((4, 0, 74)), frame @ Vector((-40, 0, 50)), 0.3)
    w.box("bone", "shell", (16, 7, 6), frame @ move(-24, 0, 54), cut=0.15)
    door(w, frame @ move(-15.9, 0, 51))
    rail(w, "ochre", [(-33, -4.4, 51), (-14, -4.4, 51), (-14, 4.4, 51), (-33, 4.4, 51)], frame)
    w.box("bone", "machine", (2.6, 2.4, 2.4), frame @ move(10, 3.6, 43.6))
    stair_tower(w, "ochre", 15, 17, 44, frame)
    w.block((124 if not boom_up else 60, 6, 6), frame @ move(20 if not boom_up else -12, 0, 48))


def container_yard():
    """A container port: blocks as high as a mech, with real containers, under two quay cranes."""
    w = Wreck("ContainerYard", 3)
    for x, y, t, bays, rows, least, most in (
        (-128, -150, 0, 6, 12, 11, 15),
        (-22, -128, 0, 6, 13, 12, 16),
        (84, -160, 0, 6, 12, 11, 15),
        (-196, -58, 90, 6, 11, 12, 16),
        (-108, -34, 0, 6, 13, 12, 16),
        (8, -34, 8, 6, 12, 11, 15),
        (196, -72, 90, 6, 11, 12, 16),
        (-160, 74, 0, 6, 14, 12, 16),
        (-46, 74, 0, 6, 14, 12, 16),
        (64, 74, -8, 6, 13, 11, 15),
    ):
        stacked(w, move(x, y) @ turn(t), bays, rows, least, most)
    silos(w, move(136, 34) @ turn(68), 6, 3, 78)
    quay_crane(w, move(-60, 182) @ turn(-90))
    quay_crane(w, move(62, 188) @ turn(-98), True)
    for i in range(16):  # some that fell off
        container(
            w,
            w.random.choice(FREIGHT),
            move(w.random.uniform(-120, 130), w.random.choice((-82, 18, 124, 150)) + w.random.uniform(-6, 6), 1.3)
            @ turn(w.random.uniform(0, 180)),
        )
    for x, y, t in ((-108, -90, 10), (0, -92, 200), (96, -85, 90), (-120, 45, 40), (30, 34, 170)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 4, t)
    hut(w, "bone", move(116, -96) @ turn(90), 2)
    for x, y in ((-20, -82), (90, -70), (-105, 20), (20, 20)):
        w.spot(x, y, 2)
    return w


def cooler(w, x, y, high, foot, keep=None, top=False):
    """A cooling tower. `keep(angle, row)` says which part of the shell still stands, and `high` is that of the whole one."""
    here, rows = move(x, y), 17
    shape = lambda t: foot * (0.62 + 0.38 * abs(1 - t / 0.72) ** 1.7 if t < 0.72 else 0.62 + 0.10 * ((t - 0.72) / 0.28) ** 1.5)
    rings = [(shape(i / rows), 11 + (high - 11) * i / rows) for i in range(rows + 1)]
    whole = keep is None
    keep = keep or (lambda a, j: True)
    for inside, less in ((False, 0), (True, 1.2)):
        shell = [(r - less, z) for r, z in rings]
        for first, last, paint, kind in ((0, 14, "bone", "wall"), (14, 15, "bone", "hazard"), (15, 17, "bone", "wall")):
            w.tube(
                paint,
                "lining" if inside else kind,
                shell[first : last + 1],
                here,
                38,
                2,
                inside=inside,
                keep=lambda a, j, first=first: keep(a, j + first),
            )
    count = 76  # the broken edge shows how thick the wall is
    for j in range(rows):
        for i in range(count):
            a0, a1 = 2 * math.pi * i / count, 2 * math.pi * (i + 1) / count
            on, beside, above = (
                keep((a0 + a1) / 2, j),
                keep((a0 + a1) / 2 + 2 * math.pi / count, j),
                j < rows - 1 and keep((a0 + a1) / 2, j + 1),
            )
            at = lambda a, k, less: here @ Vector((math.cos(a) * (rings[k][0] - less), math.sin(a) * (rings[k][0] - less), rings[k][1]))
            if on and not above:
                w.face("bone", "concrete", [at(a0, j + 1, 0), at(a1, j + 1, 0), at(a1, j + 1, 1.2), at(a0, j + 1, 1.2)])
            if on != beside:
                q = [at(a1, j, 1.2), at(a1, j, 0), at(a1, j + 1, 0), at(a1, j + 1, 1.2)]
                w.face("bone", "concrete", q if on else [q[1], q[0], q[3], q[2]])
    for i in range(38):  # the struts it stands on
        a, b = 2 * math.pi * i / 38, 2 * math.pi * (i + 0.5) / 38
        if keep(b, 0):
            for c in (a, 2 * math.pi * (i + 1) / 38):
                w.bar(
                    "bone",
                    "concrete",
                    here @ Vector((math.cos(b) * (foot + 3), math.sin(b) * (foot + 3), -1)),
                    here @ Vector((math.cos(c) * (foot - 0.6), math.sin(c) * (foot - 0.6), 11.5)),
                    0.9,
                )
    w.tube("bone", "concrete", [(foot + 6, -1), (foot + 6, 1.8), (foot + 5.4, 1.8)], here, 38, 1, keep=lambda a, j: keep(a, 0))
    if whole:
        r = rings[-1][0]
        w.tube("ochre", "steel", [(r, high - 1.2), (r + 1.4, high - 1.2), (r + 1.4, high - 1), (r, high - 1)], here, 24, 2)
        round_rail(w, "ochre", r + 1.35, high - 1, here, gap=7)
        for k in range(17):  # a ladder up the shell
            (r0, z0), (r1, z1) = rings[k], rings[k + 1]
            for side in (-0.35, 0.35):
                w.rod("ochre", here @ Vector((r0 + 0.5, side, z0)), here @ Vector((r1 + 0.5, side, z1)), 0.12)
            w.box("ochre", "steel", (1.4, 2.4, 0.15), here @ move(r1 + 0.8, 0, z1))
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20
        low = 2 if i % 2 else -2
        for z0, z1, at in ((low, high * 0.4, foot * 0.92), (high * 0.4, high * 0.74, foot * 0.7), (high * 0.74, high, foot * 0.64)):
            row = min(rows - 1, int((z1 - 11) / (high - 11) * rows) - 2)
            if keep(a, max(row, 0)):
                w.block(
                    (5, 2 * math.pi * at / 20 + 1.5, z1 - z0),
                    here @ turn(math.degrees(a)) @ move(at, 0, (z0 + z1) / 2) @ turn({foot * 0.92: -13, foot * 0.7: -7}.get(at, 0), "Y"),
                )


def cooling_tower():
    """Three cooling towers, 200 meters tall as at the largest power stations: a whole one, one that is torn open so that
    mechs walk in, and the stump of the third."""
    w = Wreck("CoolingTower", 4)
    cooler(w, -112, -88, 200, 74)
    cooler(w, 118, -38, 200, 74, lambda a, j: j <= 16 - 18 * math.exp(-(((a - 2.5) / 0.44) ** 2)) - 3 * math.sin(a * 7) ** 2 * (a > 3.6))
    cooler(
        w, -18, 142, 200, 74, lambda a, j: j <= 3.4 + 1.8 * math.sin(a * 2 + 1) + math.sin(a * 9) - 12 * math.exp(-(((a - 4.4) / 0.5) ** 2))
    )
    for x, y, s, t in ((50, 8, 16, 24), (38, -8, 11, 70), (58, 26, 9, 10), (0, 58, 14, 40), (-30, 50, 9, 15), (-55, 66, 12, 60)):
        frame = move(x, y, 2) @ turn(t) @ turn(16, "X")
        w.box("bone", "slab", (s, s * 0.8, 1.2), frame, (0.86, 0.9))
    for x, y, t in ((-30, -20, 20), (15, -60, 100), (66, 82, 60), (-100, 20, 10), (30, 40, -30)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 4, y + 5, t)
    hut(w, "bone", move(-20, -40) @ turn(30), 2)
    shed(w, "teal", move(164, 112) @ turn(40), 80, 36, 46)
    silos(w, move(-160, 66) @ turn(75), 5, 2, 62)
    for y in (-112, -106):  # the pipes that brought the hot water
        w.pipe("slate", "shell", (-30, y, 2), (44, y + 40, 2), 1.6, flange=12)
    for x, y in ((0, 0), (105, -30), (-15, -150), (90, 90)):
        w.spot(x, y, 2)
    return w


def holder(w, x, y, radius, high, paint, frame=None, stairs=True):
    """A gas holder like the one in Oberhausen: 117 meters of riveted sheets, with a stair around it and three galleries."""
    here = frame or move(x, y)
    w.tube(paint, "shell", [(radius, -1), (radius, high)], here, 12, 4)
    w.tube(
        paint,
        "skin",
        [(radius + 0.8, high), (radius * 0.6, high + radius * 0.14), (radius * 0.12, high + radius * 0.2)],
        here,
        12,
        4,
        caps="steel",
    )
    w.tube("ochre", "steel", [(radius * 0.12, high + radius * 0.2), (radius * 0.12, high + radius * 0.2 + 4)], here, 4, 3, caps="calm")
    for i in range(24):  # the columns that hold the sheets
        a = 2 * math.pi * i / 24
        at = lambda z: here @ Vector((math.cos(a) * (radius + 0.3), math.sin(a) * (radius + 0.3), z))
        w.bar(paint, "steel", at(-1), at(high), 0.7)
    for k in range(1, 5):
        z = high * k / 4
        w.tube("ochre", "steel", [(radius, z - 0.2), (radius + 1.7, z - 0.2), (radius + 1.7, z), (radius, z)], here, 12, 4)
        round_rail(w, "ochre", radius + 1.65, z, here, gap=6)
    if stairs:
        spiral(w, "ochre", radius + 0.4, 0, high, here)
    w.block((radius * 2, radius * 2, high + 2), here @ move(0, 0, high / 2), "Cylinder")


def oil_tank(w, x, y, radius, high, paint):
    """A flat storage tank, 18 meters high."""
    here = move(x, y)
    w.tube(paint, "shell", [(radius, -1), (radius, high)], here, 12, 4)
    w.tube(paint, "skin", [(radius, high), (radius * 0.55, high + 1.4), (0.6, high + 2.2)], here, 12, 4, caps="steel")
    round_rail(w, "ochre", radius - 0.1, high, here, gap=7)
    spiral(w, "ochre", radius + 0.1, 0, high, here, w.random.uniform(0, 6))
    w.block((radius * 2, radius * 2, high + 1), here @ move(0, 0, high / 2), "Cylinder")


def gas_dome(w, x, y, radius, high, keep=None):
    """A tank for liquid gas: a concrete wall under a dome, 55 meters tall, with a stair tower and pipes on its roof."""
    here = move(x, y)
    rise = radius * 0.4
    dome = [(radius * math.cos(k * math.pi / 14), high + rise * math.sin(k * math.pi / 14)) for k in range(7)]
    walls = [(radius, -1), (radius, high / 3), (radius, high * 2 / 3), (radius, high)]
    w.tube("bone", "wall", walls, here, 24, 3, keep=keep and (lambda a, j: keep(a, j)))
    w.tube("bone", "wall", dome, here, 24, 3, caps="concrete", keep=keep and (lambda a, j: keep(a, j + 3)))
    if keep:
        w.tube("bone", "rust", [(r - 1.4, z) for r, z in walls], here, 24, 3, inside=True, keep=keep)
        w.tube("bone", "rust", [(r - 1.4, z - 1) for r, z in dome], here, 24, 3, inside=True, keep=lambda a, j: keep(a, j + 3))
    w.tube(
        "bone", "concrete", [(radius, high - 2), (radius + 1.2, high - 1.6), (radius + 1.2, high + 0.6), (radius, high + 0.6)], here, 24, 3
    )
    round_rail(w, "ochre", radius + 1, high + 0.6, here, gap=7)
    if not keep:
        stair_tower(w, "ochre", radius + 5, 0, high + 1, here)
        w.box("slate", "machine", (14, 9, 5), here @ move(0, 0, high + rise + 2))
        rail(
            w,
            "ochre",
            [
                (-8, -6, high + rise + 0.5),
                (8, -6, high + rise + 0.5),
                (8, 6, high + rise + 0.5),
                (-8, 6, high + rise + 0.5),
                (-8, -6, high + rise + 0.5),
            ],
            here,
        )
        w.pipe("red", "calm", here @ Vector((0, 0, high + rise + 3)), here @ Vector((radius * 0.95, 9, high + 3)), 0.6)
        w.pipe("red", "calm", here @ Vector((radius + 1.8, 9, high + 3)), here @ Vector((radius + 1.8, 9, 0)), 0.6)
        w.block((radius * 2, radius * 2, high + 4), here @ move(0, 0, high / 2 + 1), "Cylinder")
    else:
        for i in range(18):
            a = 2 * math.pi * (i + 0.5) / 18
            if keep(a, 2):
                w.block((3, 2 * math.pi * radius / 18 + 1, high), here @ turn(math.degrees(a)) @ move(radius - 1, 0, high / 2))


def gas_ball(w, x, y, radius):
    """A round pressure tank on legs."""
    here, z = move(x, y), radius + 3
    w.tube(
        "bone",
        "skin",
        [(max(0.4, radius * math.sin(k * math.pi / 8)), z - radius * math.cos(k * math.pi / 8)) for k in range(9)],
        here,
        6,
        3,
    )
    for i in range(8):
        a = 2 * math.pi * i / 8
        w.bar(
            "bone",
            "steel",
            here @ Vector((math.cos(a) * radius, math.sin(a) * radius, -1)),
            here @ Vector((math.cos(a) * radius * 0.98, math.sin(a) * radius * 0.98, z)),
            0.7,
        )
    w.tube("ochre", "steel", [(radius + 0.1, z - 0.2), (radius + 1.4, z - 0.2), (radius + 1.4, z), (radius + 0.1, z)], here, 6, 4)
    round_rail(w, "ochre", radius + 1.3, z, here, gap=4)
    w.block((radius * 1.8, radius * 1.8, radius * 2 + 3), here @ move(0, 0, radius + 1.5), "Cylinder")


def pipe_rack(w, points, pipes=5):
    """Pipes side by side on frames, high enough for a truck."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        p, q = Vector((x0, y0, 7)), Vector((x1, y1, 7))
        aside = (q - p).normalized().cross(Z)
        for i in range(pipes):
            off = aside * (i - (pipes - 1) / 2) * 1.3
            w.pipe(("red", "bone", "ochre", "slate", "teal")[i % 5], "calm", p + off, q + off, (0.5, 0.3, 0.55, 0.4, 0.35)[i % 5], 1, 6)
        count = max(1, round((q - p).length / 14))
        for i in range(count + 1):
            at = p.lerp(q, i / count)
            for side in (-1, 1):
                w.bar("slate", "steel", at + aside * 3.4 * side - Z * 8, at + aside * 3.4 * side, 0.4)
            w.bar("slate", "steel", at - aside * 3.4 - Z * 0.7, at + aside * 3.4 - Z * 0.7, 0.4)


def tank_farm():
    """Tanks for gas and oil. The tallest are three mechs high, and the stairs around them are for pilots."""
    w = Wreck("TankFarm", 5)
    holder(w, -88, 122, 40, 117, "bone")
    holder(w, 40, 150, 34, 100, "ochre")
    gas_dome(w, 150, 60, 44, 40)
    gas_dome(w, -28, -8, 42, 40, lambda a, j: not (1.0 < a < 2.3 and j < 6 - 3 * abs(a - 1.65) / 0.65 or j > 5 and a < 3))
    gas_dome(w, 118, -76, 40, 40)
    silos(w, move(-186, 18) @ turn(80), 6, 3, 84)
    for x, y, r, paint in (
        (-122, -66, 32, "ochre"),
        (-96, -152, 34, "bone"),
        (-14, -128, 32, "teal"),
        (196, -44, 24, "bone"),
        (-150, -124, 20, "red"),
        (-34, 206, 24, "bone"),
    ):
        oil_tank(w, x, y, r, 24, paint)
    for x, y in ((40, -166), (64, -184), (88, -168), (106, -192)):
        gas_ball(w, x, y, 9)
    pipe_rack(w, ((-140, 60), (-100, 58), (-20, 66), (60, 60), (92, 78)))
    pipe_rack(w, ((52, 20), (56, -140), (24, -150)))
    for x, y, t in ((30, 30, 40), (-90, 40, 10), (100, -20, 90), (-60, -80, 160)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    hut(w, "bone", move(80, 40) @ turn(15), 2)
    for x, y in ((40, 90), (40, -100), (-80, -100), (-110, 40)):
        w.spot(x, y, 2)
    return w


def pressed(w, frame, wide, tall):
    """Pressed cars on the outside of a heap: its foot is along X, and it is seen from -Y. A few cars make a piece that sticks
    out more or less than the others, so the heap has no flat side."""
    rows, places = max(1, round(tall / 1.5)), max(1, round(wide / 4.4))
    column, row = CELLS["cars"]
    at = lambda *points: [frame @ Vector(p) for p in points]
    filled = [0] * places  # how many rows of each place are done
    while min(filled) < rows:
        k = min(filled)
        first = filled.index(k)
        room = next((i for i in range(first, places) if filled[i] != k), places) - first
        count, high = min(room, w.random.choice((1, 2, 3, 3, 3, 3))), min(rows - k, w.random.choice((1, 2, 2)))
        filled[first : first + count] = [k + high] * count
        x0, x1 = ((i / places - 0.5) * wide for i in (first, first + count))
        z0, z1 = tall * k / rows, tall * (k + high) / rows + 0.05
        y0 = -w.random.uniform(0.25, 1.8)
        y1, lean = min(y0 + w.random.uniform(-0.45, 0.45), -0.1), w.random.uniform(0.0, 0.35)
        a, b = w.random.randint(0, 3 - count), w.random.randint(0, 6 - high)
        u0, u1 = (column + a / 3 + 0.004) / 4, (column + (a + count) / 3 - 0.004) / 4
        if w.random.random() < 0.5:
            u0, u1 = u1, u0
        low, up = (3 - row + b / 6 + 0.004) / 4, (3 - row + (b + high) / 6 - 0.004) / 4
        paint, roof = w.random.choice(CARS), w._rect("calm", 4.4 * count, 1.5)
        w.piece(paint, at((x0, y0, z0), (x1, y1, z0), (x1, y1 + lean, z1), (x0, y0 + lean, z1)), (u0, low, u1, up))
        w.piece(paint, at((x0, y0 + lean, z1), (x1, y1 + lean, z1), (x1, 0.2, z1), (x0, 0.2, z1)), roof)
        w.piece(paint, at((x0, 0.2, z0), (x0, y0, z0), (x0, y0 + lean, z1), (x0, 0.2, z1)), roof)
        w.piece(paint, at((x1, y1, z0), (x1, 0.2, z0), (x1, 0.2, z1), (x1, y1 + lean, z1)), roof)


def car_wall(w, x, y, turned, long, high, deep, slid=False):
    """Pressed cars piled up into a long heap that gets narrower toward its top, with loose cars that stick out of it. If it
    `slid`, its last stack stands as high as the others, and what stood there lies in front of it."""
    here, count = move(x, y) @ turn(turned), max(2, round(long / 11))
    wide = long / count
    for i in range(count):
        at = (i - (count - 1) / 2) * wide
        ends = 0.62 if i == 0 or (i == count - 1 and not slid) else 1
        tall = high * w.random.uniform(0.74, 1.0) * ends
        levels = max(2, round(tall / 8.5))
        for k in range(levels):  # stacks that were put down one by one, so none stands straight on the other
            share = (k + 0.5) / levels
            thick = deep * (1 - 0.5 * share)
            for side in (-1, 1):
                size = (wide * w.random.uniform(0.98, 1.14), thick / 2 * 1.06, tall / levels * 1.04)
                block = (
                    here
                    @ move(at + w.random.uniform(-1.2, 1.2), side * thick / 4 + w.random.uniform(-1.1, 1.1), share * tall - 0.4)
                    @ turn(w.random.uniform(-7, 7))
                    @ turn(w.random.uniform(-3, 3), "Y")
                )
                w.box("slate", "machine", size, block, bare="b")
                pressed(w, block @ turn(180 if side > 0 else 0) @ move(0, -size[1] / 2, -size[2] / 2), size[0], size[2])
                for end, last in ((90, count - 1), (270, 0)):  # the ends of the heap, and what stands higher than its neighbors
                    if i == last or k == levels - 1:
                        pressed(w, block @ turn(end) @ move(0, -size[0] / 2, -size[2] / 2), size[1], size[2])
        for _ in range(4):
            z = w.random.uniform(0.5, tall)
            out = deep / 2 * (1 - 0.5 * z / tall)
            side = w.random.choice((-1, 1))
            car(
                w,
                w.random.choice(FREIGHT),
                here
                @ move(at + w.random.uniform(-5, 5), side * (out + 0.4), z - 0.6)
                @ turn(w.random.uniform(-50, 50) + w.random.choice((0, 180)))
                @ turn(w.random.uniform(-22, 22), "Y")
                @ turn(w.random.uniform(-20, 20), "X"),
                True,
            )
        for _ in range(2):
            car(
                w,
                w.random.choice(FREIGHT),
                here
                @ move(at + w.random.uniform(-4, 4), w.random.uniform(-0.2, 0.2) * deep, tall - 0.3)
                @ turn(w.random.uniform(0, 360))
                @ turn(w.random.uniform(-9, 9), "Y"),
                True,
            )
        for low, up, share in ((0, 0.45, 0.96), (0.45, 1, 0.68)):
            w.block((wide + 0.6, deep * share, tall * (up - low)), here @ move(at, 0, tall * (low + up) / 2))


def shell(w, frame):
    """What is left of a car that lies on a slope: a body of 4.4 x 1.7 x 1.3 meters with a pressed car on both sides, a roof, a
    dark windshield and a dark underside, because many lie on their roof."""
    paint, (column, row) = w.random.choice(CARS), CELLS["cars"]
    a, b, narrow = w.random.randint(0, 2), w.random.randint(0, 5), 0.8
    outline = ((0, 0.62), (0.28, 1), (0.66, 1), (1, 0.56))  # along the car, and how high it is there
    at = lambda u, y, v: frame @ Vector((4.4 * (u - 0.5), y * 0.85 * (1 - (1 - narrow) * v), 1.3 * v))
    for (u, v), (u2, v2) in itertools.pairwise(outline):
        for y in (-1, 1):
            verts, faces, uvs, round_ = w._mesh(paint, 0.0)
            n = len(verts)
            corners = [(u, 0), (u2, 0), (u2, v2), (u, v)][::-y]
            verts.extend(w.base @ at(i, y, j) for i, j in corners)
            faces.append((n, n + 1, n + 2, n + 3))
            uvs.append(tuple(((column + (a + 0.01 + i * 0.98) / 3) / 4, (3 - row + (b + 0.02 + j * 0.96) / 6) / 4) for i, j in corners))
            round_.append(False)
        glass = u2 == 1
        top = [at(u, -1, v), at(u2, -1, v2), at(u2, 1, v2), at(u, 1, v)]
        w.piece("slate" if glass else paint, top, w._rect("machine" if glass else "calm", 1.8, 1.5))
    for u, y, v in ((0, 1, 0.62), (1, -1, 0.56)):
        w.piece(paint, [at(u, y, 0), at(u, -y, 0), at(u, -y, v), at(u, y, v)], w._rect("calm", 1.7, 0.8))
    w.piece("slate", [at(1, -1, 0), at(0, -1, 0), at(0, 1, 0), at(1, 1, 0)], w._rect("machine", 4.4, 1.7))


def car_slide(w, frame, long, high, wide):
    """The end of a heap that came down: car bodies that slid into a slope along X and fan out to both sides."""
    ridge = lambda x: high * max(1 - x, 0) ** 1.15
    half = lambda x: wide / 2 * (1 + 0.12 * math.sin(math.pi * min(max(x, 0), 1))) * (1 - 0.35 * max(x - 0.7, 0) / 0.3)
    point = lambda x, y: Vector((x * long, y * half(x), ridge(x) * (1 - abs(y) ** 1.35)))
    steps, across = 9, 8
    for i in range(steps):  # the dark inside, which only shows between the bodies
        for j in range(across):
            x0, x1, y0, y1 = i / steps, (i + 1) / steps, 2 * j / across - 1, 2 * (j + 1) / across - 1
            corners = (point(x0, y0), point(x1, y0), point(x1, y1), point(x0, y1))
            w.face("slate", "machine", [frame @ (p - Z * 0.6) for p in corners])
    x, e = 0.0, 0.01
    while x < 1:
        y = -1 + w.random.uniform(0, 0.05)
        while y < 1:
            at = point(x, y)
            down = (point(x + e, y) - point(x - e, y)).normalized()
            side = (point(x, y + e) - point(x, y - e)) / (2 * e)
            up = down.cross(side).normalized()
            lies = Matrix((down, up.cross(down), up)).transposed().to_4x4()
            turned = turn(w.random.gauss(0, 38) + w.random.choice((0, 0, 90, 180)))
            tumbled = turned @ turn(w.random.gauss(0, 13), "Y") @ turn(w.random.gauss(0, 16), "X")
            over = turn(180, "X") @ move(0, 0, -1.3) if w.random.random() < 0.25 else Matrix()
            shell(w, frame @ Matrix.Translation(at - up * w.random.uniform(0.2, 0.8)) @ lies @ tumbled @ over)
            y += w.random.uniform(2.6, 3.6) / side.length
        x += w.random.uniform(2.6, 3.4) / math.hypot(long, high)
    for i in range(4):  # steps of solid heap under it, a little inside the bodies
        middle = (i + 0.5) / 4
        for low, up, share in ((0, 0.2, 1.68), (0.2, 0.5, 1.2), (0.5, 0.95, 0.6)):
            tall = ridge(middle) * (up - low)
            w.block((long / 4, half(middle) * share, tall), frame @ move(long * middle, 0, ridge(middle) * low + tall / 2))


def grab_crane(w, x, y, turned):
    """The machine that piles up the scrap: a cab, a boom and a grab, 30 meters high."""
    here = move(x, y) @ turn(turned)
    for side in (-1, 1):
        w.box("ochre", "machine", (9, 1.4, 1.8), here @ move(0, side * 2.8, 0.9), cut=0.1)
    w.tube("ochre", "steel", [(1.6, 1.6), (1.6, 7)], here, 3, 4)
    w.box("ochre", "calm", (8, 4.4, 3.2), here @ move(-1, 0, 8.6), (0.92, 0.95), cut=0.12)
    w.box("bone", "machine", (2, 1.8, 2.2), here @ move(3.6, 1.6, 9.4))
    rail(w, "ochre", [(-5, -2.4, 10.2), (2.6, -2.4, 10.2), (2.6, 0.4, 10.2)], here, 2)
    joint, tip = Vector((14, 0, 29)), Vector((27, 0, 20))
    w.bar("ochre", "calm", here @ Vector((2, 0, 9)), here @ joint, 1.3)
    w.bar("ochre", "calm", here @ joint, here @ tip, 0.9)
    w.bar("ochre", "steel", here @ tip, here @ (tip - Z * 5), 0.4)
    for i in range(5):
        a = 2 * math.pi * i / 5
        w.bar(
            "red",
            "rust",
            here @ (tip + Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, -5.5))),
            here @ (tip + Vector((math.cos(a) * 0.5, math.sin(a) * 0.5, -8.5))),
            0.5,
        )
    w.block((9, 6, 11), here @ move(0, 0, 5.5))


def crushed_cars():
    """A scrapyard: walls of pressed cars as high as a mech, and the cranes that piled them up."""
    w = Wreck("CrushedCars", 6)
    for x, y, t, long, high, deep in (
        (-124, -118, 20, 92, 48, 22),
        (8, -168, -8, 108, 44, 22),
        (138, -112, 40, 92, 52, 24),
        (-186, 18, 82, 100, 50, 22),
        (-62, -20, 60, 84, 72, 34),
        (62, -26, -30, 92, 62, 30),
        (182, 44, 95, 92, 48, 22),
        (-104, 130, -30, 104, 74, 34),
        (14, 86, 8, 92, 48, 22),
        (112, 152, -20, 92, 54, 24),
    ):
        car_wall(w, x, y, t, long, high, deep)
    for x, y, t in ((-70, -84, 200), (104, 40, 140), (-20, 176, -60)):
        grab_crane(w, x, y, t)
    shed(w, "bone", move(-6, 206) @ turn(4), 60, 26, 30)
    for i in range(26):
        a, r = w.random.uniform(0, 6.28), w.random.uniform(30, 215)
        car(w, w.random.choice(FREIGHT), move(math.cos(a) * r, math.sin(a) * r) @ turn(w.random.uniform(0, 360)))
    hut(w, "bone", move(-6, 40) @ turn(-20), 2)
    for x, y in ((0, 20), (-120, -60), (100, -40), (60, 190)):
        w.spot(x, y, 2)
    return w


def bucket_wheel():
    """A bucket wheel excavator, 96 meters high and over 200 long like the biggest ever built, beside the conveyor bridge
    that carried its earth away."""
    w = Wreck("BucketWheel", 7)
    here = move(-8, -72) @ turn(14)
    for x in (-26, 0, 26):
        for y in (-17, -11, 11, 17):
            w.box("ochre", "machine", (19, 3.6, 3), here @ move(x, y, 1.5), (0.86, 1), cut=0.2)
            for i in range(9):
                w.box("ochre", "steel", (1.7, 3.9, 0.4), here @ move(x - 8 + i * 2, y, 3.1))
        w.box("ochre", "shell", (13, 34, 3.4), here @ move(x, 0, 5.4), (0.8, 1), cut=0.2)
    w.box("ochre", "shell", (62, 20, 6), here @ move(0, 0, 9.6), (0.9, 0.86), cut=0.3)
    w.block((74, 40, 13), here @ move(0, 0, 6.5))
    w.tube("ochre", "machine", [(12, 12), (12, 15.5)], here, 6, 5, caps="steel")
    w.box("ochre", "shell", (44, 18, 9), here @ move(-6, 0, 20), cut=0.3)
    w.box("bone", "front", (30, 15, 10.8), here @ move(-10, 0, 30), sides="calm")
    w.box("ochre", "shell", (22, 12, 8), here @ move(-4, 0, 39.4), cut=0.3)
    w.block((46, 19, 29), here @ move(-6, 0, 29.5))
    for z, x0, x1, y in ((24.6, -28, 16, 9.4), (35.6, -25, 5, 7.8)):
        w.box("ochre", "steel", (x1 - x0 + 3, y * 2 + 3, 0.25), here @ move((x0 + x1) / 2, 0, z))
        rail(
            w,
            "ochre",
            [(x0 - 1, -y - 1.2, z), (x1 + 1, -y - 1.2, z), (x1 + 1, y + 1.2, z), (x0 - 1, y + 1.2, z), (x0 - 1, -y - 1.2, z)],
            here,
        )
    stair_tower(w, "ochre", 22, -12, 24, here)
    top = Vector((-6, 0, 92))
    w.truss("ochre", here @ Vector((-6, 0, 40)), here @ top, 6, 6.5, 0.42)
    boom, counter = (Vector((14, 0, 26)), Vector((104, 0, 25))), (Vector((-26, 0, 28)), Vector((-88, 0, 44)))
    for p, q in (boom, counter):
        w.truss("ochre", here @ p, here @ q, 6, 6.5, 0.42)
        w.box("ochre", "steel", ((q - p).length, 2.2, 0.3), along(here @ p, here @ q) @ move(-3.6, 0, (q - p).length / 2) @ turn(90, "Y"))
        for share in (0.45, 0.95):
            for side in (-2, 2):
                w.bar("slate", "steel", here @ (top + Vector((0, side * 0.6, 0))), here @ (p.lerp(q, share) + Vector((0, side, 3))), 0.32)
    w.box("bone", "concrete", (13, 13, 11), here @ move(-84, 0, 38), cut=0.3)
    w.block((92, 7, 8), here @ move(59, 0, 25.5))
    w.block((70, 7, 8), here @ move(-58, 0, 35) @ turn(14.5, "Y"))
    w.block((14, 14, 12), here @ move(-84, 0, 38))
    w.block((7, 7, 52), here @ move(-6, 0, 66))
    w.box("bone", "calm", (4, 3, 3.2), here @ move(88, -6, 27), cut=0.1)
    w.box("slate", "machine", (0.2, 2.6, 1.8), here @ move(90.1, -6, 27.4))
    wheel = here @ move(106, 0, 20) @ turn(90, "X")
    w.tube("ochre", "calm", [(9, -1.8), (10.5, -1.6), (10.5, 1.6), (9, 1.8)], wheel, 9, 4)
    w.tube("ochre", "steel", [(9, 1.8), (9, -1.8)], wheel, 9, 4)
    w.tube("ochre", "machine", [(2.6, -3), (2.6, 3)], wheel, 4, 4, caps="machine")
    for i in range(18):
        t = wheel @ turn(i * 20)
        if i % 2:
            w.bar("ochre", "steel", t @ Vector((2.4, 0, 0)), t @ Vector((9.6, 0, 0)), 1.1, 0.8)
        w.box("ochre", "calm", (2.6, 2.4, 3.6), t @ move(12, 0), (0.6, 1), cut=0.1)
        w.box("red", "rust", (0.4, 2.6, 3.8), t @ move(13.4, 0))
    w.block((27, 27, 5), wheel, "Cylinder")
    # The conveyor bridge: 380 meters of girders on two gantries.
    ends = Vector((-192, 118, 52)), Vector((192, 128, 52))
    w.truss("ochre", *ends, 13, 13, 0.7)
    w.box("ochre", "steel", (384, 5, 0.4), move(0, 123, 47) @ turn(1.5))
    for side in (-1, 1):
        rail(w, "ochre", [(-190, 118 + side * 2.7, 47.2), (190, 128 + side * 2.7, 47.2)], gap=8)
    w.block((386, 14, 14), move(0, 123, 52) @ turn(1.5))
    for x in (-118, 96):
        y = 123 + x * 0.026
        for a in (-14, 14):
            for b in (-22, 22):
                w.bar("ochre", "shell", (x + a, y + b, 3), (x + a * 0.4, y + b * 0.25, 46), 2)
            w.bar("ochre", "steel", (x + a * 0.7, y - 12, 24), (x + a * 0.7, y + 12, 24), 1)
        for b in (-22, 22):
            w.box("ochre", "machine", (38, 4, 3), move(x, y + b, 1.5), cut=0.2)
            w.block((38, 5, 5), move(x, y + b, 2.5))
            w.block((20, 7, 42), move(x, y + b * 0.62, 24) @ turn(21 if b > 0 else -21, "X"))
        stair_tower(w, "ochre", x + 20, y, 46)
    for x, y, t in ((60, 40, 30), (-70, 20, 100), (110, 70, 10), (-150, 60, 60)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    for k in range(5):  # heaps of what it dug would be ground, so there are its spare parts instead
        w.tube(
            "ochre", "rust", [(9, 0), (9, 2.4)], move(-140 + k * 5, -10 + k * 21, 0) @ turn(k * 40) @ turn(12, "X"), 6, 4, caps="machine"
        )
    hut(w, "bone", move(70, 60), 2)
    steel_frame(w, move(102, -148) @ turn(-20), 9, 3, 8)  # the power station it dug for
    silos(w, move(-142, -114) @ turn(-50), 6, 3, 74)
    shed(w, "teal", move(-40, 196) @ turn(6), 110, 40, 40)
    shed(w, "bone", move(184, 38) @ turn(80), 74, 40, 44)
    for x, y in ((40, 40), (-60, 50), (150, -60), (90, 180)):
        w.spot(x, y, 2)
    return w


def high_rise(w, x, y, turned, across, deep, storeys, open_, lying=False):
    """An apartment block with floors of 3.6 meters. The `open_` top floors burned out and show their columns."""
    bay, tall = 7.2, 3.6
    here = move(x, y) @ turn(turned)
    if lying:
        here = here @ move(0, 0, deep * bay / 2 - 1) @ turn(-90, "X") @ move(0, 0, -storeys * tall / 2)
    wide, thick = across * bay, deep * bay
    w.box("bone", "front", (wide, thick, storeys * tall), here @ move(0, 0, storeys * tall / 2), bare="b")
    for k in range(3, storeys, 6):  # a ledge every few floors
        w.box("bone", "concrete", (wide + 1.2, thick + 1.2, 0.5), here @ move(0, 0, k * tall))
    w.block((wide, thick, storeys * tall), here @ move(0, 0, storeys * tall / 2))
    for f in range(open_):
        z = (storeys + f) * tall
        # How many bays of each row still stand on this floor. Higher floors lost more.
        rows = [
            min(across, max(0, round((across + deep * 0.8) * (1 - (f / open_) ** 1.5 * 0.85) + w.random.uniform(-0.6, 0.6) - j * 0.8)))
            for j in range(deep)
        ]
        left = [(i, j) for j, row in enumerate(rows) for i in range(row)]
        for j, row in enumerate(rows):
            y = (j - deep / 2 + 0.5) * bay
            if row:
                w.box("bone", "wall", (row * bay, bay, 0.45), here @ move((row - across) / 2 * bay, y, z + tall), sides="concrete")
            for i in {k for k in range(row + 1) if j in (0, deep - 1) or k in (0, row)} if row else ():
                edge = -0.48 if j == 0 else 0.48 if j == deep - 1 else 0
                w.box(
                    "bone",
                    "concrete",
                    (0.7, 0.7, tall),
                    here @ move((i - across / 2) * bay * 0.99, y + edge * bay, z + tall / 2),
                    bare="bt",
                )
        for i, j in left:
            if j in (0, deep - 1) and w.random.random() < 0.3:  # what is left of its front
                y = (j - deep / 2 + 0.5 + (0.46 if j else -0.46)) * bay
                w.box("bone", "wall", (bay, 0.3, 1.1), here @ move((i - across / 2 + 0.5) * bay, y, z + 0.8), sides="concrete")
        if left:
            far = max(rows)
            if f % 3 == 1:
                w.block((far * bay, thick, tall * 3), here @ move((far - across) / 2 * bay, 0, z + tall / 2))
        for _ in range(3) if left else ():  # bent steel at the broken edge
            i, j = w.random.choice(left)
            p = Vector(((i - across / 2 + 1) * bay, (j - deep / 2 + w.random.random()) * bay, z + tall))
            w.bar(
                "red",
                "rust",
                here @ p,
                here @ (p + Vector((w.random.uniform(0.5, 2.5), w.random.uniform(-1, 1), w.random.uniform(-2, 1.5)))),
                0.1,
            )
    if not lying:
        for i in range(across):  # the entrances
            door(w, here @ move((i - across / 2 + 0.5) * bay, -thick / 2 - 0.05) @ turn(-90), "teal", 2.2, 2.5)
        w.box("bone", "concrete", (wide * 0.8, 3, 0.4), here @ move(0, -thick / 2 - 1.4, 3.4))


def tower_block():
    """Ruined apartment blocks with floors of real height: the tallest has 58. One lies on its side."""
    w = Wreck("TowerBlock", 8)
    high_rise(w, -92, 78, 12, 7, 5, 44, 14)
    high_rise(w, 104, 104, -20, 12, 4, 24, 9)
    high_rise(w, -66, -140, 5, 9, 4, 18, 8)
    high_rise(w, 116, -74, 34, 7, 5, 30, 0, True)
    high_rise(w, -186, -34, 80, 11, 4, 20, 6)
    high_rise(w, 56, -168, -8, 10, 4, 26, 7)
    high_rise(w, -8, 184, 4, 12, 3, 15, 5)
    high_rise(w, 196, 4, 96, 10, 4, 22, 9)
    for x, y, s, t in (
        (-40, 40, 9, 20),
        (-30, 56, 7, 64),
        (62, 60, 10, 41),
        (70, -40, 8, 10),
        (40, -100, 9, 55),
        (-10, -90, 7, 30),
        (-120, 10, 9, 5),
    ):
        frame = move(x, y, 1) @ turn(t) @ turn(14, "X")
        w.box("bone", "slab", (s, s * 0.8, 0.5), frame, (0.9, 0.88))
    for i in range(14):
        x, y = w.random.uniform(-70, 60), w.random.uniform(-70, 60)
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(w.random.choice((8, 98, 190, 275)) + w.random.uniform(-12, 12)))
    for k in range(7):
        lamp(w, -60 + k * 22, -10 + k * 5, 100)
    for x, y in ((0, 0), (20, 130), (50, -100), (-120, -80)):
        w.spot(x, y, 2)
    return w


def ship_hull():
    """A container ship of 400 meters that broke in two. Its deck is as high as a mech, and its boxes are real containers."""
    w = Wreck("ShipHull", 9)

    def side(t, a):  # along the ship from 0 to 1, and up its side from 0 to 1
        wide = 29.5 * (1 - max(0, (t - 0.8) / 0.2) ** 2.4) * (1 - 0.35 * max(0, (0.1 - t) / 0.1) ** 2) + 0.6
        high = 33 + 9 * max(0, (t - 0.84) / 0.16) ** 1.5
        rake = 13 * max(0, (t - 0.92) / 0.08) * a**1.4
        return Vector((400 * (t - 0.5) + rake, wide * min(1, (a * 2.6) ** 0.5), high * a))

    def part(frame, first, last, holds):
        steps, rows = round((last - first) * 400 / 6), 6
        for flip in (1, -1):
            grid = [
                [
                    frame @ Vector((p.x, p.y * flip, p.z))
                    for p in (side(first + (last - first) * i / steps, j / rows) for j in range(rows + 1))
                ]
                for i in range(steps + 1)
            ]
            for low, high, paint, kind in ((0, 3, "red", "old"), (3, 6, "slate", "armor")):
                rows_ = [row[low : high + 1] for row in (grid if flip < 0 else grid[::-1])]
                w.surface(paint, kind, rows_, (2, 2), None, None)
        # The deck, and the broken end with its floors.
        for i in range(steps):
            p, q = side(first + (last - first) * i / steps, 1), side(first + (last - first) * (i + 1) / steps, 1)
            w.face(
                "red",
                "old",
                [frame @ Vector(v) for v in ((p.x, -p.y, p.z - 1), (q.x, -q.y, q.z - 1), (q.x, q.y, q.z - 1), (p.x, p.y, p.z - 1))],
            )
        for end, way in ((first, -1), (last, 1)):
            if 0.01 < end < 0.99:
                at = side(end, 1)
                w.box("red", "machine", (1, at.y * 1.94, at.z * 0.94), frame @ move(at.x - way * 5, 0, at.z / 2 + 0.6))
                for k in range(6):
                    out = w.random.uniform(3, 8)
                    w.box(
                        "red",
                        "rust",
                        (out, at.y * w.random.uniform(1.5, 1.94), 0.5),
                        frame @ move(at.x - way * 5 + way * out / 2, 0, 3 + k * at.z / 6),
                    )
                for k in range(9):
                    y = (k - 4) / 4 * at.y * 0.95
                    w.bar("red", "steel", frame @ Vector((at.x - way * 3, y, 2)), frame @ Vector((at.x - way * 3, y, at.z - 1)), 0.6)
        for flip in (-1, 1):
            spots = [side(first + (last - first) * i / (steps // 2), 1) for i in range(steps // 2 + 1)]
            rail(w, "bone", [(p.x, p.y * flip, p.z) for p in spots], frame, 6)
        for t, bays, least, most in holds:
            stacked(w, frame @ move(400 * (t - 0.5), 0, 33), bays, 20, least, most)
        pieces_ = 5
        for k in range(pieces_):
            t = first + (last - first) * (k + 0.5) / pieces_
            p = side(t, 1)
            w.block((400 * (last - first) / pieces_ + 1, max(p.y * 2, 8), p.z), frame @ move(p.x if t < 0.92 else p.x - 4, 0, p.z / 2))

    bow = turn(24) @ move(-60, 44, -4) @ turn(5, "X")
    part(bow, 0.52, 1.0, ((0.6, 4, 5, 10), (0.8, 5, 4, 8)))
    stern = turn(-22) @ move(66, -88, -5) @ turn(-7, "X")
    part(stern, 0.0, 0.42, ((0.09, 2, 3, 6), (0.33, 4, 5, 10)))
    # The bridge: a block of cabins with windows of real size.
    x = 400 * (0.2 - 0.5)
    w.box("bone", "front", (14, 46, 32.4), stern @ move(x, 0, 49))
    w.box("bone", "calm", (12, 58, 4), stern @ move(x, 0, 67), cut=0.2)
    for i in range(18):
        w.box("slate", "machine", (0.2, 2.4, 1.5), stern @ move(x + 6.05, (i - 8.5) * 3.1, 67.4))
    rail(w, "ochre", [(x - 6, -29, 69), (x + 6, -29, 69), (x + 6, 29, 69), (x - 6, 29, 69), (x - 6, -29, 69)], stern)
    w.truss("bone", stern @ Vector((x, 0, 69)), stern @ Vector((x, 0, 84)), 2, 2.5, 0.2)
    w.block((14, 46, 36), stern @ move(x, 0, 51))
    w.box("red", "shell", (10, 12, 26), stern @ move(x - 34, 0, 46), (0.9, 0.9), cut=0.3)
    w.box("bone", "hazard", (9.4, 11.4, 4), stern @ move(x - 34, 0, 57))
    w.block((10, 12, 26), stern @ move(x - 34, 0, 46))
    for i in range(14):
        container(
            w,
            w.random.choice(FREIGHT),
            move(w.random.uniform(-60, 50), w.random.uniform(-26, 34), 1.2)
            @ turn(w.random.uniform(0, 180))
            @ turn(w.random.uniform(-6, 6), "X"),
        )
    for x, y, t in ((-120, -60, 30), (110, 20, 80), (-20, 130, 10)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 4, y + 4, t)
    silos(w, move(-168, 32) @ turn(70), 7, 3, 80)
    shed(w, "teal", move(-52, 186) @ turn(18), 96, 44, 48)
    shed(w, "bone", move(150, -70) @ turn(-60), 84, 44, 50)
    quay_crane(w, move(-96, -196) @ turn(70))
    for x, y, t, bays in ((110, 148, 24, 5), (196, 40, 80, 5), (30, -206, -22, 6), (-176, -96, 100, 5)):
        stacked(w, move(x, y) @ turn(t), bays, 12, 10, 14)
    for x, y in ((0, 0), (-110, -60), (140, 0), (-100, 110)):
        w.spot(x, y, 2)
    return w


def goliath(w, frame, high, span, paint, load=False):
    """A shipyard crane like Samson and Goliath in Belfast: a beam over 100 meters up that mechs walk under."""
    beam = high - 12
    w.box(paint, "shell", (span + 16, 9, 11), frame @ move(0, 0, beam + 6), cut=0.3)
    w.box(paint, "steel", (span + 16, 12, 0.3), frame @ move(0, 0, beam + 11.6))
    for y in (-5.9, 5.9):
        rail(w, "ochre", [(-span / 2 - 8, y, beam + 11.7), (span / 2 + 8, y, beam + 11.7)], frame, 6)
    w.block((span + 16, 11, 12), frame @ move(0, 0, beam + 6))
    for side, thick in ((-1, 5.5), (1, 3.2)):
        x = side * span / 2
        for y in (-1, 1):
            w.bar(paint, "shell", frame @ Vector((x, y * 20, 3)), frame @ Vector((x, y * 3, beam + 1)), thick, thick * 0.8, 0.2)
            w.box("slate", "machine", (4, 14, 3), frame @ move(x, y * 20, 1.5), cut=0.2)
            w.block(
                (thick + 1, thick + 2, beam), along(frame @ Vector((x, y * 20, 0)), frame @ Vector((x, y * 3, beam))) @ move(0, 0, beam / 2)
            )
        w.bar(paint, "shell", frame @ Vector((x, -14, beam * 0.36)), frame @ Vector((x, 14, beam * 0.36)), thick * 0.7)
        stair_tower(w, "ochre", x + side * 7, 0, beam + 8, frame)
    w.box("bone", "front", (14, 12, 7.2), frame @ move(span * 0.12, 0, beam + 15.4), cut=0.0)
    trolley = span * -0.16
    w.box("ochre", "hazard", (12, 14, 5), frame @ move(trolley, 0, beam + 14), cut=0.2)
    if load:  # a mech of normal size on the hook
        for x in (-5, 5):
            for y in (-4, 4):
                w.bar("slate", "steel", frame @ Vector((trolley + x * 0.6, y, beam)), frame @ Vector((trolley + x, y, 62)), 0.24)
        hung = frame @ move(trolley, 0, 54) @ turn(24) @ turn(5, "Y")
        w.armor("teal", (18, 13, 12), hung, (0.84, 0.88), cut=0.2)
        w.armor("teal", (9, 8, 6), hung @ move(-3, 0, 9), (0.78, 0.8), holes=0, cut=0.2)
        for side in (-1, 1):
            w.armor("teal", (8, 6, 8), hung @ move(0, side * 10, 2), (0.8, 0.8), cut=0.2)
        w.bar("teal", "steel", hung @ Vector((3, -10, -2)), hung @ Vector((6, -12, -14)), 2.6, cut=0.2)
        w.block((20, 26, 17), hung)


def ship_section(w, x, y, turned, size, paint):
    """A block of a new ship, open at one end so that its floors and frames show."""
    long, wide, high = size
    here = move(x, y) @ turn(turned)
    w.box(paint, "armor", size, here @ move(0, 0, high / 2 + 1), ends="rust")
    for k in range(1, int(high // 5)):
        w.box("red", "rust", (3, wide - 1, 0.4), here @ move(long / 2 + 1.4, 0, k * 5 + 1))
    for k in range(int(wide // 4)):
        w.bar(
            "red",
            "steel",
            here @ Vector((long / 2 + 1, (k + 0.5) * 4 - wide / 2, 1)),
            here @ Vector((long / 2 + 1, (k + 0.5) * 4 - wide / 2, high + 1)),
            0.5,
        )
    rail(
        w,
        "ochre",
        [
            (-long / 2, -wide / 2, high + 1),
            (long / 2, -wide / 2, high + 1),
            (long / 2, wide / 2, high + 1),
            (-long / 2, wide / 2, high + 1),
            (-long / 2, -wide / 2, high + 1),
        ],
        here,
        5,
    )
    stair_tower(w, "ochre", -long / 4, -wide / 2 - 2.4, high + 1, here)
    w.block(size, here @ move(0, 0, high / 2 + 1))


def crane_yard():
    """A shipyard: two giant gantry cranes, one with a mech on its hook, over the blocks of a ship that was never built."""
    w = Wreck("CraneYard", 10)
    goliath(w, move(-20, 40) @ turn(20), 106, 140, "ochre", True)
    goliath(w, move(38, -108) @ turn(8), 96, 140, "ochre")
    for x, y, t, size, paint in (
        (-158, -66, 70, (56, 38, 46), "slate"),
        (-66, 150, 15, (60, 42, 44), "slate"),
        (196, 96, -80, (52, 36, 44), "slate"),
        (168, -62, 80, (56, 34, 42), "red"),
        (-70, -78, 10, (50, 36, 48), "slate"),
    ):
        ship_section(w, x, y, t, size, paint)
    shed(w, "teal", move(76, 158) @ turn(-12), 118, 56, 66)
    silos(w, move(-196, 46) @ turn(84), 6, 2, 72)
    stacked(w, move(-60, -190) @ turn(4), 6, 12, 10, 14)
    stacked(w, move(84, -196) @ turn(-6), 6, 12, 10, 14)
    for x, y, t in ((20, 0, 30), (70, 30, 120), (-100, 90, 10), (90, -60, 200)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    hut(w, "bone", move(60, 60) @ turn(20), 2)
    for x, y in ((0, 0), (80, 30), (-110, 20), (100, -150)):
        w.spot(x, y, 2)
    return w


def furnace(w, frame):
    """A blast furnace in its steel frame, 100 meters to the top of its pipes, with its stoves and the bridge that fed it."""
    body = [(8, 0), (8, 14), (10.5, 20), (10.5, 26), (7, 48), (7, 54), (4, 60)]
    w.tube("red", "shell", body, frame, 6, 4, caps="machine")
    w.block((21, 21, 60), frame @ move(0, 0, 30), "Cylinder")
    for x in (-14, 14):
        for y in (-14, 14):
            w.bar("red", "shell", frame @ Vector((x, y, 0)), frame @ Vector((x * 0.8, y * 0.8, 70)), 1.6)
    for k, z in enumerate((14, 25, 36, 47, 58, 69)):  # the floors around it
        half = 15.5 - k * 0.5
        for x, y, sx, sy in (
            (0, half - 1.5, half * 2, 3),
            (0, 1.5 - half, half * 2, 3),
            (half - 1.5, 0, 3, half * 2 - 6),
            (1.5 - half, 0, 3, half * 2 - 6),
        ):
            w.box("ochre", "steel", (sx, sy, 0.3), frame @ move(x, y, z))
        rail(w, "ochre", [(-half, -half, z), (half, -half, z), (half, half, z), (-half, half, z), (-half, -half, z)], frame)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            if z < 69 and (k + a[0]) % 2:
                w.bar(
                    "red", "steel", frame @ Vector((a[0] * 13.4, a[1] * 13.4, z)), frame @ Vector((b[0] * 13.2, b[1] * 13.2, z + 11)), 0.6
                )
    stair_tower(w, "ochre", 0, -18, 69, frame)
    w.block((32, 32, 70), frame @ move(0, 0, 35))
    w.tube("red", "rust", [(11.4, 10), (12.8, 10.6), (12.8, 12), (11.4, 12.6)], frame, 6, 5)
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # four pipes rise from its throat and meet
        w.pipe("red", "calm", frame @ Vector((x * 3, y * 3, 57)), frame @ Vector((x * 7, y * 7, 88)), 1.4)
        w.pipe("red", "calm", frame @ Vector((x * 7, y * 7, 88)), frame @ Vector((0, 0, 100)), 1.4)
    w.pipe("red", "calm", frame @ Vector((0, 0, 100)), frame @ Vector((-34, 14, 42)), 2, flange=14)
    w.tube("bone", "shell", [(1.5, 6), (7, 14), (7, 36), (3, 44)], frame @ move(-34, 14), 5, 4, caps="steel")
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        w.bar(
            "bone",
            "steel",
            frame @ Vector((-34 + math.cos(a) * 7, 14 + math.sin(a) * 7, 0)),
            frame @ Vector((-34 + math.cos(a) * 7, 14 + math.sin(a) * 7, 20)),
            0.8,
        )
    w.block((15, 15, 44), frame @ move(-34, 14, 22), "Cylinder")
    for i in range(4):  # the stoves
        x = -18 + i * 13
        w.tube("bone", "shell", [(5, 0), (5, 42), (4, 46), (1.6, 48.4)], frame @ move(x, 34), 4, 5, caps="steel")
        for z in (14, 28, 42):
            w.tube("ochre", "steel", [(5, z - 0.2), (6.3, z - 0.2), (6.3, z), (5, z)], frame @ move(x, 34), 4, 4)
            round_rail(w, "ochre", 6.2, z, frame @ move(x, 34), gap=5)
        w.block((11, 11, 48), frame @ move(x, 34, 24), "Cylinder")
    w.pipe("red", "calm", frame @ Vector((-24, 27.4, 11.5)), frame @ Vector((24, 27.4, 11.5)), 1.3, flange=12)
    w.pipe("red", "calm", frame @ Vector((0, 27.4, 11.5)), frame @ Vector((0, 12, 11.5)), 1.3)
    foot, head = frame @ Vector((62, 8, 0)), frame @ Vector((8, 2, 76))
    w.truss("ochre", foot, head, 6, 6.5, 0.4, "calm")
    w.block((6, 6, 93), along(foot, head) @ move(0, 0, 46.5))
    w.bar("ochre", "shell", frame @ Vector((36, 1, 0)), frame @ Vector((34, 4, 38)), 1.4)
    w.bar("ochre", "shell", frame @ Vector((36, 9, 0)), frame @ Vector((34, 6, 38)), 1.4)
    # The hall where the iron ran out.
    w.box("slate", "ribbed", (60, 34, 20), frame @ move(6, -40, 10), bare="b")
    w.box("slate", "ribbed", (61, 20, 5), frame @ move(6, -40, 22.4), (1, 0.6), bare="b")
    for i in range(4):
        w.box("slate", "machine", (9, 0.2, 7), frame @ move(-16 + i * 15, -57.1, 3.5))
        door(w, frame @ move(-9.5 + i * 15, -57.1) @ turn(-90))
    w.block((60, 34, 22), frame @ move(6, -40, 11))


def chimney(w, x, y, high):
    """A brick chimney with galleries and red and white bands."""
    here = move(x, y)
    at = lambda z: 7 - 3.2 * z / high
    for k in range(12):
        z0, z1 = high * k / 12, high * (k + 1) / 12
        w.tube(
            "red" if k > 6 and k % 2 else "bone",
            "calm" if k > 6 else "concrete",
            [(at(z0), z0 - (1 if k == 0 else 0)), (at(z1), z1)],
            here,
            4,
            5,
        )
    w.tube("slate", "machine", [(at(high) - 0.6, high - 6), (at(high) - 0.6, high)], here, 4, 5, inside=True)
    w.tube("slate", "steel", [(at(high) - 0.6, high), (at(high) + 0.3, high + 0.1), (at(high) + 0.3, high - 1)][::-1], here, 4, 5)
    for share in (0.33, 0.66, 0.97):
        z = high * share
        w.tube("ochre", "steel", [(at(z), z - 0.2), (at(z) + 1.4, z - 0.2), (at(z) + 1.4, z), (at(z), z)], here, 4, 5)
        round_rail(w, "ochre", at(z) + 1.3, z, here, gap=4)
    for side in (-0.3, 0.3):
        w.rod("ochre", here @ Vector((7.4, side, 0)), here @ Vector((at(high) + 0.4, side, high)), 0.12)
    w.block((14, 14, high / 2), here @ move(0, 0, high / 4), "Cylinder")
    w.block((9, 9, high / 2), here @ move(0, 0, high * 0.75), "Cylinder")


def smelter():
    """An ironworks: two blast furnaces, their stoves and halls, and two chimneys."""
    w = Wreck("Smelter", 11)
    furnace(w, move(-90, 60) @ turn(10))
    furnace(w, move(84, -66) @ turn(190))
    chimney(w, 60, 96, 170)
    chimney(w, -70, -84, 140)
    holder(w, 140, 88, 24, 70, "bone")
    steel_frame(w, move(-8, 184) @ turn(4), 9, 3, 7)
    silos(w, move(-196, 4) @ turn(80), 6, 3, 66)
    shed(w, "bone", move(164, -148) @ turn(48), 90, 40, 46)
    for x, y, t in ((-140, -130, 40), (176, 6, 100)):  # sheds with saw-tooth roofs
        here = move(x, y) @ turn(t)
        w.box("teal", "ribbed", (72, 32, 24), here @ move(0, 0, 12), bare="b")
        for i in range(6):
            w.box("teal", "ribbed", (12, 33, 6), here @ move(-30 + i * 12, 0, 27), (0.1, 1), (-5, 0), bare="b")
        for i in range(8):
            w.box("slate", "machine", (5, 0.2, 3), here @ move(-31 + i * 9, -16.1, 15))
        door(w, here @ move(10, -16.1) @ turn(-90))
        w.box("slate", "machine", (12, 0.2, 9), here @ move(-10, -16.1, 4.5))
        w.block((72, 32, 28), here @ move(0, 0, 14))
    pipe_rack(w, ((-40, 130), (30, 120), (30, 10), (-20, -60)))
    for x, y, t in ((0, 20, 30), (20, -20, 100), (-30, 100, 10), (-10, -130, 70)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    hut(w, "bone", move(-20, 0) @ turn(-30), 2)
    for x, y in ((0, 0), (0, 130), (-10, -120), (120, 40)):
        w.spot(x, y, 2)
    return w


def telescope(w, x, y, turned, lift, broken=False):
    """A radio telescope with a dish of 100 meters like the one in Effelsberg. `lift` is how high it looks, in degrees."""
    here = move(x, y) @ turn(turned)
    radius, depth, axle = 50, 17, 50
    w.tube("bone", "concrete", [(33, -1), (33, 1.6), (31, 1.6), (31, -1)], here, 18, 2)
    if not broken or broken == "fallen":
        for side in (-1, 1):  # two frames carry the axle
            for a in (-1, 1):
                w.bar("bone", "shell", here @ Vector((a * 24, side * 22, 2)), here @ Vector((0, side * 19, axle)), 2.2, 2.2)
                w.block((3, 3, 55), along(here @ Vector((a * 24, side * 22, 0)), here @ Vector((0, side * 19, axle))) @ move(0, 0, 27))
            w.bar("bone", "steel", here @ Vector((-14, side * 21, 21)), here @ Vector((14, side * 21, 21)), 1.4)
            w.bar("bone", "steel", here @ Vector((-24, side * 22, 3)), here @ Vector((24, side * 22, 3)), 1.8)
            w.box("bone", "calm", (6, 5, 6), here @ move(0, side * 19, axle), cut=0.2)
        for a in (-1, 1):
            w.bar("bone", "steel", here @ Vector((a * 24, -22, 3)), here @ Vector((a * 24, 22, 3)), 1.8)
            w.bar("bone", "steel", here @ Vector((a * 14, -21, 21)), here @ Vector((a * 14, 21, 21)), 1.2)
        stair_tower(w, "ochre", 20, 26, 46, here)
        w.box("bone", "front", (14, 9, 7.2), here @ move(0, 0, 4.6))
    if broken == "fallen":  # the dish came off and leans on the ground beside its mount
        dish = here @ move(62, -26, 34) @ turn(-22) @ turn(58, "Y")
    else:
        dish = here @ move(0, 0, axle) @ turn(90 - lift, "Y") @ move(0, 0, 5)
    rows = 5
    bowl = lambda a, k, off=0.0: Vector((math.cos(a) * radius * k / rows, math.sin(a) * radius * k / rows, depth * (k / rows) ** 2 - off))
    for s in range(24):
        lost = [k for k in range(rows) if broken and ((s in (3, 4) and k > 1) or (s in (11, 12, 17) and k > 3))]
        grid = [[dish @ bowl(2 * math.pi * (s + i / 2) / 24, 0.4 + k * (rows - 0.4) / rows) for k in range(rows + 1)] for i in range(3)]
        w.surface("bone", "skin", grid[::-1], (2, 1), lambda i, k, lost=lost: k not in lost, "old")
        a = 2 * math.pi * s / 24
        for k in range(1, rows):  # its ribs, a second lattice behind it
            w.bar("red", "steel", dish @ bowl(a, k, 2 + (rows - k) * 0.9), dish @ bowl(a, k + 1, 1.2 + (rows - k - 1) * 0.9), 0.5)
            w.bar("red", "steel", dish @ bowl(a, k, 0.3), dish @ bowl(a, k, 2 + (rows - k) * 0.9), 0.35)
            if k % 2 == 0:
                w.bar("red", "steel", dish @ bowl(a, k, 2 + (rows - k) * 0.9), dish @ bowl(a + math.pi / 12, k, 2 + (rows - k) * 0.9), 0.4)
    for a in (0.6, 2.2, 3.75, 5.3):  # the four legs over the dish
        w.bar("red", "calm", dish @ bowl(a, 3.6), dish @ Vector((math.cos(a) * 4, math.sin(a) * 4, 40)), 0.9)
    w.tube("bone", "calm", [(4, 37), (5, 39), (5, 45), (3, 47)], dish, 3, 5, caps="steel")
    w.tube("bone", "machine", [(9, -9), (11, -3), (9, 0.6)], dish, 5, 4, caps="steel")
    for s in range(10):
        a = 2 * math.pi * (s + 0.5) / 10
        slope = math.degrees(math.atan2(depth * 0.95, radius * 0.6))
        w.block(
            (radius * 0.72, 2 * math.pi * radius * 0.64 / 10 + 1, 3.4),
            dish @ turn(math.degrees(a)) @ move(radius * 0.63, 0, depth * 0.42 - 2) @ turn(-slope * 0.85, "Y"),
        )
    w.block((35, 35, 9), dish @ move(0, 0, -3), "Cylinder")


def radar_dish():
    """Three radio telescopes with dishes of 100 meters: one looks up, one looks over the yard, and one fell down."""
    w = Wreck("RadarDish", 12)
    telescope(w, -106, -74, 30, 62)
    telescope(w, 34, 134, -100, 34)
    telescope(w, 60, -76, 10, 30, "fallen")
    for x, y, radius in (
        (-150, 60, 25),
        (-92, 100, 21),
        (-164, 128, 18),
        (150, 60, 25),
        (182, 104, 19),
        (-40, -170, 22),
        (10, -196, 17),
        (60, 196, 14),
    ):
        dome(w, x, y, radius)
    shed(w, "bone", move(-190, -20) @ turn(84), 66, 42, 42)
    # The house of a large radar: its slanted front is a field of small antennas.
    here = move(124, 156) @ turn(200)
    w.box("bone", "wall", (62, 50, 44), here @ move(0, 0, 22), (0.92, 0.6), (0, 9), cut=0.3, bare="b")
    w.tube("slate", "calm", [(18, -0.4), (18, 0.4)], here @ move(0, -20.3, 23) @ turn(76.5, "X"), 10, 3, caps="machine")
    stair_tower(w, "ochre", 34, 12, 42, here)
    door(w, here @ move(-10, 25) @ turn(90), "teal", 2.4, 3)
    w.block((62, 44, 44), here @ move(0, 4, 22))
    for x, y, t in ((-20, 10, 40), (-60, 28, 100)):  # where the people worked
        here = move(x, y) @ turn(t)
        w.box("bone", "front", (43.2, 14.4, 10.8), here @ move(0, 0, 5.2), bare="b")
        w.box("bone", "concrete", (44.4, 15.6, 0.6), here @ move(0, 0, 10.8))
        rail(w, "ochre", [(-21, -7, 11.1), (21, -7, 11.1), (21, 7, 11.1), (-21, 7, 11.1), (-21, -7, 11.1)], here)
        door(w, here @ move(4, -7.2) @ turn(-90))
        w.block((43.2, 14.4, 11), here @ move(0, 0, 5.5))
    for x, y, t in ((0, 40, 30), (-60, -10, 100), (100, 20, 10), (-140, 14, 70)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    for x, y in ((0, 50), (-30, -120), (110, 40), (-120, 30)):
        w.spot(x, y, 2)
    return w


def limb(w, paint, frame, sizes, joints="ochre"):
    """A leg or an arm as armored pieces on ball joints. sizes: (length, width, depth, taper) from the body outward."""
    z = 0.0
    for index, (long, wide, deep, narrow) in enumerate(sizes):
        w.tube(
            paint,
            "machine",
            [(wide * 0.36, -deep * 0.62), (wide * 0.42, -deep * 0.5), (wide * 0.42, deep * 0.5), (wide * 0.36, deep * 0.62)],
            frame @ move(0, 0, z) @ turn(90, "X"),
            5,
            5,
            caps="steel",
        )
        w.tube(
            joints,
            "hazard" if index else "steel",
            [(wide * 0.2, -deep * 0.68), (wide * 0.2, deep * 0.68)],
            frame @ move(0, 0, z) @ turn(90, "X"),
            4,
            4,
            caps="steel",
        )
        body = frame @ move(0, 0, z + long * 0.52)
        w.armor(paint, (wide, deep, long * 0.78), body, (narrow, narrow), thick=0.07)
        w.block((wide, deep, long * 0.9), body)
        for side in (-1, 1):  # pistons beside the joint
            w.pipe(
                paint,
                "steel",
                frame @ Vector((wide * 0.34 * side, -deep * 0.56, z + long * 0.1)),
                frame @ Vector((wide * 0.3 * side, -deep * 0.5, z + long * 0.5)),
                wide * 0.07,
                2,
                5,
            )
        z += long
    return frame @ move(0, 0, z)


def hand(w, paint, frame, size):
    """A fist that lies open: a palm, four fingers and a thumb."""
    w.armor(paint, (size, size * 0.62, size * 0.7), frame @ move(0, 0, size * 0.35), (1.05, 0.9), thick=0.08, holes=0)
    w.block((size, size * 0.62, size * 0.8), frame @ move(0, 0, size * 0.38))
    for i in range(4):
        at = frame @ move((i - 1.5) * size * 0.27, 0, size * 0.72) @ turn(-9 * (i - 1.5), "Y")
        for k, bend in enumerate((22, 30, 26)):
            at = at @ turn(bend + i * 4, "X")
            long = size * (0.34 - k * 0.05)
            w.box(
                paint,
                "armor",
                (size * 0.2, size * 0.24, long * 0.86),
                at @ move(0, 0, long / 2),
                (0.9, 0.9),
                cut=size * 0.02,
                sides="plain",
            )
            if w.trim:
                w.tube(paint, "steel", [(size * 0.1, -size * 0.12), (size * 0.1, size * 0.12)], at @ turn(90, "Y"), 2, 4, caps="steel")
            at = at @ move(0, 0, long)
    thumb = frame @ move(size * 0.56, 0, size * 0.2) @ turn(46, "Y") @ turn(18, "X")
    for k in range(2):
        w.box(
            paint,
            "armor",
            (size * 0.22, size * 0.24, size * 0.3),
            thumb @ move(0, 0, size * 0.15),
            (0.9, 0.9),
            cut=size * 0.02,
            sides="plain",
        )
        thumb = thumb @ move(0, 0, size * 0.32) @ turn(-24, "Y")


def dead_mech(w, paint, second, x, y, turned, tall, pose="sits", torn=0, tilt=0.0):
    """The wreck of a mech that was `tall` meters high when it stood. It "sits", "stands" bent over or "lies" on its face.
    `torn` is the side whose arm is gone."""
    unit = tall / 520
    w.coarse = 1.25 if tall > 110 else 1.7
    base, w.trim = w.base, unit if tall > 110 else 0.0  # the edges of a smaller one are too fine to be seen
    ground = move(x, y) @ turn(turned)
    if pose == "sits":
        w.base = base @ ground @ Matrix.Scale(unit, 4) @ move(0, 0, -4)
        hips, lean = move(-40, 0, 46), move(-52, 0, 92) @ turn(-9 + tilt, "Y")
        legs = [move(18, side * 66, 46) @ turn(side * 17) @ turn(74 if side < 0 else 86, "Y") @ turn(90) for side in (-1, 1)]
        arms = (152, 128)
    else:
        w.base = base @ ground @ Matrix.Scale(unit, 4)
        if pose == "lies":  # on its face, with its feet at -X
            w.base = w.base @ move(-250, 0, 74) @ turn(90 + tilt, "Y")
        hips, lean = move(0, 0, 278), move(0, 0, 322) @ turn(17 if pose == "stands" else 2, "Y")
        legs = [move(4, side * 62, 262) @ turn(side * 7, "X") @ turn(180 - (13 if side < 0 else -11), "Y") @ turn(90) for side in (-1, 1)]
        arms = (164, 158) if pose == "stands" else (150, 22)
    w.armor(paint, (130, 170, 84), hips, (0.9, 0.86))
    w.block((130, 170, 84), hips)
    w.tube(paint, "machine", [(44, -10), (38, 34)], lean, 5, 5)
    w.armor(paint, (150, 206, 130), lean @ move(0, 0, 96), (1.0, 1.08), thick=0.055)
    w.armor(second, (40, 120, 84), lean @ move(80, 0, 96), (0.8, 0.8), holes=0)
    w.box("ochre", "hazard", (12, 74, 26), lean @ move(104, 0, 62), cut=1.5)
    w.armor(paint, (90, 150, 80), lean @ move(-86, 0, 110), (0.8, 0.86))
    for side in (-46, 0, 46):
        w.pipe("red", "rust", lean @ Vector((-116, side, 126)), lean @ Vector((-140, side, 206)), 14, 3, 5)
    w.block((190, 214, 140), lean @ move(-20, 0, 96))
    head = lean @ move(28, 0, 186) @ turn(26, "Y") @ turn(16)
    w.armor(paint, (78, 84, 62), head @ move(0, 0, 14), (0.76, 0.74), holes=0)
    w.box("bone", "machine", (8, 62, 16), head @ move(38, 0, 12), cut=1)
    w.box("ochre", "calm", (60, 16, 26), head @ move(0, 0, 52), (0.7, 0.6), cut=1.5)
    w.block((80, 86, 76), head @ move(0, 0, 18))
    for side, bend in zip((-1, 1), arms):
        w.armor(paint, (104, 84, 88), lean @ move(0, side * 146, 136) @ turn(-side * 8, "X"), (0.74, 0.7))
        w.block((104, 84, 88), lean @ move(0, side * 146, 136))
        if side == torn:  # torn cables where the arm was
            for i in range(6):
                p = lean @ Vector((-12 + i * 7, side * 172, 110 - i % 3 * 6))
                w.bar(
                    "red", "rust", p, p + Vector((w.random.uniform(-14, 14), side * w.random.uniform(8, 20), w.random.uniform(-60, -34))), 5
                )
        else:
            end = limb(w, paint, lean @ move(10, side * 152, 96) @ turn(bend, "Y") @ turn(90), ((92, 58, 60, 0.9), (104, 66, 64, 1.15)))
            hand(w, paint, end, 66)
    for start in legs:
        end = limb(w, paint, start, ((118, 72, 74, 0.9), (124, 84, 80, 0.8)))
        w.armor(paint, (92, 116, 40), end @ move(0, -34, 10) @ turn(80, "X"), (0.9, 0.8), holes=0)
        w.block((92, 60, 116), end @ move(0, -20, 14))
    w.base, w.trim, w.coarse = base, 1.0, 1.0


def scaffold(w, frame, bays, floors, deep=2.4):
    """Steel pipes and boards that people put up around a wreck to take it apart. A bay is 3 meters, a floor 2.5."""
    for i in range(bays + 1):
        for y in (0, deep):
            w.rod("ochre", frame @ Vector((i * 3, y, 0)), frame @ Vector((i * 3, y, floors * 2.5 + 1.1)), 0.12)
    for k in range(1, floors + 1):
        w.box("ochre", "steel", (bays * 3, deep, 0.1), frame @ move(bays * 1.5, deep / 2, k * 2.5))
        for up in (0.55, 1.1):
            w.rod("ochre", frame @ Vector((0, 0, k * 2.5 + up)), frame @ Vector((bays * 3, 0, k * 2.5 + up)), 0.09)
        i = k % bays
        w.rod("ochre", frame @ Vector((i * 3, 0, k * 2.5 - 2.5)), frame @ Vector((i * 3 + 3, 0, k * 2.5)), 0.09)
        w.rod("slate", frame @ Vector((bays * 1.5, 1.2, k * 2.5 - 2.5)), frame @ Vector((bays * 1.5 + 1.2, 1.2, k * 2.5)), 0.3)
    w.block((bays * 3, deep, floors * 2.5), frame @ move(bays * 1.5, deep / 2, floors * 1.25))


def robot_wreck():
    """A graveyard of mechs. The largest was as tall as a mech can get, and people take them apart from scaffolds."""
    w = Wreck("RobotWreck", 13)
    dead_mech(w, "teal", "bone", -104, -52, -35, 113, "stands", 1)
    dead_mech(w, "sage", "slate", 92, -108, 128, 113, "sits", -1)
    dead_mech(w, "ochre", "slate", 70, 128, 205, 104, "lies", 1, 3)
    dead_mech(w, "red", "bone", -84, 112, -70, 92, "sits")
    dead_mech(w, "slate", "ochre", 158, 26, 160, 74, "stands", -1)
    dead_mech(w, "bone", "teal", -178, 44, 20, 68, "sits", 1, -8)
    dead_mech(w, "teal", "slate", 0, -186, 80, 56, "lies", -1, 3)
    dead_mech(w, "orange", "slate", -8, 22, 60, 36, "sits", 1)
    scaffold(w, move(120, -72, 0) @ turn(38), 7, 16)
    scaffold(w, move(-60, 84, 0) @ turn(110), 6, 13)
    stair_tower(w, "ochre", 24, 104, 26)
    for x, y, t in ((20, -40, 40), (-50, -120, 10), (110, 80, 100), (-20, 70, 60)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    hut(w, "bone", move(36, 26) @ turn(20), 2)
    steel_frame(w, move(-10, 196) @ turn(6), 8, 3, 6)  # where they were taken apart
    shed(w, "teal", move(196, -60) @ turn(96), 76, 40, 44)
    for x, y in ((40, -20), (-150, -120), (150, 90), (-60, 50)):
        w.spot(x, y, 2)
    return w


def wagon(w, paint, frame, kind):
    """A freight wagon of 16 meters or, for kind "engine", a locomotive of 20. Wheels down, on rails 1.4 meters apart."""
    long = 20 if kind == "engine" else 16
    w.box(paint, "steel", (long, 2.8, 0.7), frame @ move(0, 0, 1.25))
    for x in (-long * 0.33, long * 0.33):
        w.box(paint, "machine", (3.4, 2.3, 0.7), frame @ move(x, 0, 0.75))
        for wheel in (-1, 1):
            for side in (-1, 1):
                w.tube(
                    paint,
                    "steel",
                    [(0.5, -0.12), (0.5, 0.12)],
                    frame @ move(x + wheel, side * 0.8, 0.5) @ turn(90 * side, "X"),
                    2,
                    5,
                    caps="steel",
                )
    for x in (-long / 2 - 0.3, long / 2 + 0.3):
        w.box(paint, "steel", (0.7, 0.5, 0.5), frame @ move(x, 0, 1.2), bare="b")
    if kind == "engine":
        w.box(paint, "calm", (15.4, 2.7, 2.5), frame @ move(-2, 0, 2.85), (1, 0.86), cut=0.12)
        w.box(paint, "calm", (3.8, 3.0, 3.0), frame @ move(7.6, 0, 3.1), (0.9, 0.88), cut=0.12)
        w.box("bone", "machine", (0.12, 2.4, 0.9), frame @ move(9.5, 0, 3.7))
        w.box("ochre", "hazard", (0.2, 2.8, 1.0), frame @ move(10.05, 0, 1.6))
        for side in (-1, 1):
            rail(w, "ochre", [(-9.8, side * 1.35, 1.6), (5.6, side * 1.35, 1.6)], frame, 3)
        for x in (-6, -2, 2):
            w.tube(paint, "machine", [(0.8, 4.1), (0.8, 4.5)], frame @ move(x), 2, 5, caps="steel")
    elif kind == "tank":
        w.tube(
            paint, "calm", [(0.7, -7.7), (1.45, -7.2), (1.45, 7.2), (0.7, 7.7)], frame @ move(0, 0, 3.0) @ turn(90, "Y"), 4, 4, caps="steel"
        )
        w.tube(paint, "steel", [(0.5, 4.4), (0.5, 4.9)], frame, 2, 5, caps="steel")
        w.box("ochre", "steel", (5, 0.8, 0.1), frame @ move(0, 0, 4.6))
    elif kind == "box":
        w.box(paint, "corrugated", (15.6, 2.9, 2.9), frame @ move(0, 0, 3.05), ends="calm", bare="b")
        for side in (-1, 1):
            w.box(paint, "steel", (2.6, 0.12, 2.6), frame @ move(0, side * 1.5, 3.0))
    else:  # open, with scrap in it
        for side in (-1, 1):
            w.box(paint, "ribbed", (15.6, 0.16, 2.2), frame @ move(0, side * 1.4, 2.7))
            w.box(paint, "ribbed", (0.16, 2.8, 2.2), frame @ move(side * 7.8, 0, 2.7))
        w.box("slate", "cars", (15.2, 2.6, 1.9), frame @ move(0, 0, 2.6), (0.96, 0.8), bare="b")


def viaduct(w, frame, bays, high, broken=(False, False), wide=9.0):
    """An old railway bridge of stone in two rows of arches, like the Göltzsch Viaduct, the largest brick bridge there is.
    `broken` says at which end it broke off. Returns the height of its rails."""
    gap, thick = 24.0, 9.0
    step = gap + thick
    long = bays * step + thick
    levels = ((0.0, high * 0.52, wide * 1.7), (high * 0.52, high, wide * 1.15))
    left = lambda i: i * step - long / 2
    for row, (low, top, deep) in enumerate(levels):
        spring = top - gap / 2 - 5
        for i in range(bays + 1):
            if row == 1 and (broken[0] and i == 0 or broken[1] and i == bays) and w.random.random() < 0.5:
                tall = (top - low) * 0.4
            else:
                tall = spring - low
            x = left(i) + thick / 2
            w.box("bone", "wall", (thick, deep * 1.12, tall), frame @ move(x, 0, low + tall / 2), (1, 0.92), bare="tb")
            w.box("bone", "concrete", (thick + 1.4, deep * 1.14, 1.2), frame @ move(x, 0, low + tall - 0.4))
            w.block((thick, deep, tall + 6), frame @ move(x, 0, low + tall / 2 + (3 if tall == spring - low else 0)))
        for i in range(bays):
            lost = row == 1 and (broken[0] and i == 0 or broken[1] and i == bays - 1)
            middle_, parts = left(i) + thick + gap / 2, 10
            half = deep / 2
            for k in range(parts):
                if lost and (k > 3 if broken[1] and i == bays - 1 else k < 6):
                    continue
                a0, a1 = math.pi * (1 - k / parts), math.pi * (1 - (k + 1) / parts)
                p0, p1 = (middle_ + math.cos(a0) * gap / 2, spring + math.sin(a0) * gap / 2), (
                    middle_ + math.cos(a1) * gap / 2,
                    spring + math.sin(a1) * gap / 2,
                )
                at = lambda x, y, z: frame @ Vector((x, y, z))
                w.face("bone", "wall", [at(p0[0], -half, p0[1]), at(p1[0], -half, p1[1]), at(p1[0], -half, top), at(p0[0], -half, top)])
                w.face("bone", "wall", [at(p1[0], half, p1[1]), at(p0[0], half, p0[1]), at(p0[0], half, top), at(p1[0], half, top)])
                w.face(
                    "bone", "concrete", [at(p1[0], -half, p1[1]), at(p0[0], -half, p0[1]), at(p0[0], half, p0[1]), at(p1[0], half, p1[1])]
                )
            if not lost:
                w.block((gap, deep, 7), frame @ move(middle_, 0, top - 2))
        for i in range(bays + 1):  # the wall over each pier, up to the next row
            if tall_ := top - spring:
                w.box("bone", "wall", (thick, deep, tall_), frame @ move(left(i) + thick / 2, 0, spring + tall_ / 2), bare="tb")
        w.box(
            "bone",
            "concrete",
            (long - (step * (broken[0] + broken[1]) if row else 0), deep + 1.6, 1.0),
            frame @ move((broken[0] - broken[1]) * step / 2 if row else 0, 0, top + 0.3),
        )
    start, stop = left(0) + (step if broken[0] else 0), -left(0) - (step if broken[1] else 0)
    for side in (-1, 1):
        rail(w, "slate", [(start, side * (wide * 0.575 + 0.5), high + 0.8), (stop, side * (wide * 0.575 + 0.5), high + 0.8)], frame, 5)
    for track in (-2.2, 2.2):
        track_bed(w, frame @ move((start + stop) / 2, track, high + 0.8), stop - start)
    return high + 1.1


def track_bed(w, frame, long):
    """Rails on their sleepers."""
    for side in (-0.72, 0.72):
        w.box("red", "steel", (long, 0.12, 0.2), frame @ move(0, side, 0.25))
    for i in range(int(long / 1.8)):
        w.box("slate", "rust", (0.3, 2.6, 0.16), frame @ move((i + 0.5) * 1.8 - long / 2, 0, 0.1), bare="b")


def train_wreck():
    """A stone railway bridge, 78 meters high, that broke in the middle, and the train that ran off its end."""
    w = Wreck("TrainWreck", 14)
    west, east = move(-126, -52) @ turn(12), move(130, 34) @ turn(24)
    top = viaduct(w, west, 5, 78, (False, True))
    viaduct(w, east, 4, 78, (True, False))
    kinds, paints = ("tank", "open", "box", "tank", "box", "open"), ("teal", "red", "bone", "ochre", "slate", "orange")
    for i in range(5):  # still on the bridge
        wagon(w, paints[i], west @ move(34 - i * 17.4, -2.2, top), kinds[i])
    for i in range(3):
        wagon(w, paints[(i + 2) % 6], east @ move(-22 + i * 17.4, 2.2, top), kinds[(i + 3) % 6])
    wagon(w, "ochre", west @ move(63.8, -2.2, top - 3.2) @ turn(40, "Y"), "box")  # tips over the last stone of the bridge
    # A heap of wagons at the foot of the gap, and stones that came down with them.
    for x, y, z, t, tip, roll, kind in (
        (6, -8, 6, 30, -38, 10, "tank"),
        (22, 6, 1, 100, 0, 88, "box"),
        (-6, 12, 1, 160, 6, 0, "open"),
        (30, -14, 0, 60, 0, 0, "engine"),
        (12, 22, 4, 10, 18, 90, "tank"),
        (40, 16, 1.4, 140, 0, 90, "box"),
        (-20, -30, 0, 75, 0, 4, "box"),
        (0, 34, 1, 200, 0, 60, "open"),
        (48, -30, 0, 20, 0, 0, "tank"),
        (14, 0, 9, 75, 24, 40, "box"),
    ):
        wagon(w, w.random.choice(paints), move(x, y, z) @ turn(t) @ turn(tip, "Y") @ turn(roll, "X"), kind)
    w.block((46, 34, 9), move(14, 6, 4.5) @ turn(30))
    for x, y, s, t in (
        (-34, -12, 14, 20),
        (-48, -54, 11, 50),
        (56, 30, 13, 70),
        (70, 4, 10, 15),
        (-20, 50, 12, 35),
        (-2, -46, 9, 80),
        (84, 60, 11, 5),
    ):
        frame = move(x, y, s * 0.22) @ turn(t) @ turn(w.random.uniform(-24, 24), "X")
        w.box("bone", "wall", (s, s * 0.7, s * 0.6), frame, (0.86, 0.8))
        w.block((s, s * 0.7, s * 0.6), frame)
    silos(w, move(160, -86) @ turn(60), 6, 3, 78)
    shed(w, "red", move(-190, 32) @ turn(98), 74, 36, 36)
    # A second, newer bridge of steel that only got as far as three of its towers.
    for x, y in ((-150, 110), (-70, 132), (12, 154)):
        for a in (-1, 1):
            for b in (-1, 1):
                w.bar("red", "calm", (x + a * 11, y + b * 9, -1), (x + a * 3.4, y + b * 3, 84), 1.3)
        for k in range(6):
            low, high = k * 14, k * 14 + 14
            wide = lambda z, half: half * (1 - z / 84) + (3.4 if half == 11 else 3) * z / 84
            for s in (-1, 1):
                w.bar(
                    "red", "steel", (x - wide(low, 11), y + s * wide(low, 9), low), (x + wide(high, 11), y + s * wide(high, 9), high), 0.6
                )
                w.bar(
                    "red", "steel", (x + s * wide(low, 11), y - wide(low, 9), low), (x + s * wide(high, 11), y + wide(high, 9), high), 0.6
                )
                w.bar(
                    "red",
                    "steel",
                    (x - wide(high, 11), y + s * wide(high, 9), high),
                    (x + wide(high, 11), y + s * wide(high, 9), high),
                    0.7,
                )
                w.bar(
                    "red",
                    "steel",
                    (x + s * wide(high, 11), y - wide(high, 9), high),
                    (x + s * wide(high, 11), y + wide(high, 9), high),
                    0.7,
                )
        w.block((18, 15, 84), move(x, y, 42))
    beam = Vector((-176, 103, 90)), Vector((44, 163, 90))
    w.truss("red", *beam, 8, 9, 0.7, "calm")
    rail(w, "ochre", [beam[0] + Vector((0, -4, 4.4)), beam[1] + Vector((0, -4, 4.4))], gap=8)
    w.block((230, 9, 9), move(-66, 133, 90) @ turn(math.degrees(math.atan2(60, 220))))
    for x, y, t in ((-30, 90, 40), (90, -60, 100), (-120, 40, 10), (40, -100, 60)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
        lamp(w, x + 5, y + 3, t)
    for k, (x, y, t) in enumerate(((70, -130, 20), (-30, -160, -15), (120, 146, -20), (180, 92, 70))):
        stacked(w, move(x, y) @ turn(t), 6, 12, 12, 16)  # freight that waits for a train
    hut(w, "bone", move(10, 84) @ turn(15), 2)
    for x, y in ((20, -70), (100, 100), (-80, 40), (-120, -130)):
        w.spot(x, y, 2)
    return w


# --- what stands in the same place in every match -----------------------------------------------------------------------


def fallen_giant():
    """The wreck in the middle: a mech ten times our size that fell across the gully. Its chest is a tunnel."""
    w = Wreck("FallenGiant", 20, Matrix(), 36)
    # Its length runs along X with the head at +X. The arena turns it, and the ground is 92 studs lower at its middle.
    scale = 1.55
    w.base = turn(90) @ move(0, 0, -92) @ Matrix.Scale(scale, 4)
    z = 168
    for i in range(5):  # hoops of ribs over the gully, tall enough to walk through
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        angles = [math.radians(-32 + k * 16.3) for k in range(16)]
        on = lambda a, r_, x=x: Vector((x, math.cos(a) * r_ * 1.08, z - 70 + math.sin(a) * r_))
        for k, (a0, a1) in enumerate(zip(angles, angles[1:])):
            middle = (a0 + a1) / 2
            w.bar("slate", "steel", on(a0, r), on(a1, r), 20, 15, cut=1.6)
            w.block(
                (20, 15, (on(a1, r) - on(a0, r)).length + 4), along(on(a0, r), on(a1, r)) @ move(0, 0, (on(a1, r) - on(a0, r)).length / 2)
            )
            if k in (4, 6, 8, 10):  # a clamp with bolts on each hoop
                w.box("ochre", "hazard", (28, 26, 8), Matrix.Translation(on(middle, r + 9)) @ turn(math.degrees(middle) - 90, "X"), cut=1.4)
            shown = k in (4, 5, 6, 7, 8, 9) or (k in (3, 10, 11) and (i * 7 + k) % 4)
            if i < 4 and shown:
                plate = Matrix.Translation(on(middle, r + 14) + Vector((54, 0, 0))) @ turn(math.degrees(middle) - 90, "X")
                w.box("sage", "armor", (101, 46, 13), plate, (0.95, 0.93), cut=2.6, sides="plain")
                w.box("slate", "machine", (96, 40, 8), plate @ move(0, 0, -9), cut=0.0)
                w.block((101, 46, 18), plate)
    # The spine lies on a beam from the hips to the shoulders, which stands on the hoops.
    for x in (-137, 133):
        w.box("slate", "steel", (270, 34, 26), move(x, 0, z + 80), cut=2)
    for i in range(5):
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        w.box("slate", "machine", (30, 48, 154 - r), move(x, 0, z + 2 + r / 2), cut=1.6)
    for i in range(17):
        x = -235 + i * 29.5
        w.box("slate", "machine", (25, 62, 26), move(x, 0, z + 97), (0.8, 0.62), cut=2)
        w.box("sage", "calm", (13, 26, 22), move(x, 0, z + 114), (0.5, 0.6), (-4, 0), cut=1.6)
    w.block((540, 60, 52), move(-2, 0, z + 92))
    for side in (-1, 1):  # shoulders and hips
        w.armor("sage", (170, 150, 150), move(262, side * 196, z + 18), (0.72, 0.7), cut=2.4)
        w.armor("sage", (138, 112, 40), move(262, side * 210, z + 104), (0.74, 0.66), cut=2.4)
        w.block((160, 145, 150), move(262, side * 196, z + 18))
        w.tube(
            "slate", "machine", [(48, -36), (58, -30), (58, 30), (48, 36)], move(262, side * 128, z + 8) @ turn(90, "X"), 8, 5, caps="steel"
        )
        w.tube(
            "slate",
            "machine",
            [(42, -32), (50, -26), (50, 26), (42, 32)],
            move(-262, side * 100, z - 26) @ turn(90, "X"),
            8,
            5,
            caps="steel",
        )
        w.box("ochre", "hazard", (120, 8, 34), move(262, side * 274, z - 8) @ turn(-side * 9, "X"), cut=2)
    w.armor("slate", (90, 250, 70), move(262, 0, z + 50), (0.85, 0.9), cut=2.4)
    w.block((90, 250, 80), move(262, 0, z + 50))
    w.armor("sage", (110, 250, 96), move(-268, 0, z), (0.8, 0.8), cut=2.4)
    w.box("slate", "machine", (76, 120, 30), move(-268, 0, z + 56), (0.7, 0.7), cut=2.4)
    w.block((110, 250, 100), move(-268, 0, z))
    # The head lies face down at the far bank.
    w.tube("slate", "machine", [(46, 0), (40, 20), (44, 40), (38, 60), (42, 92)], move(296, 0, z + 30) @ turn(98.5, "Y"), 7, 5)
    head = move(440, 0, z + 44)
    w.armor("sage", (150, 130, 118), head, (0.74, 0.72), cut=2.4, holes=0)
    w.box("sage", "patched", (120, 34, 44), head @ move(12, 0, 72), (0.6, 0.5), cut=2.4)
    w.box("sage", "vents", (34, 96, 62), head @ move(68, 0, -30), (0.7, 0.8), cut=2.4)
    w.box("red", "rust", (6, 78, 16), head @ move(86, 0, 0), cut=1)
    for side in (-1, 1):
        w.box("sage", "armor", (74, 22, 74), head @ move(-10, side * 72, 2), (0.7, 0.8), cut=2.4)
        w.box("sage", "calm", (18, 14, 90), head @ move(-40, side * 80, 78), (0.3, 0.3), (-26, side * 12), cut=1.4)
        w.tube(
            "ochre",
            "steel",
            [(17, -6), (20, -3), (20, 3), (15, 7)],
            head @ move(-6, side * 84, 6) @ turn(-90 * side, "X"),
            4,
            5,
            caps="machine",
        )
    w.block((170, 170, 130), head)
    # The legs go up the south bank, and the arms lie along the north one.
    for side, bend in ((-1, 12), (1, 2)):
        hip = move(-262, side * 118, z + 6) @ turn(bend) @ turn(-90, "Y") @ turn(90)
        end = limb(w, "sage", hip, ((150, 88, 92, 0.9), (170, 104, 100, 0.8)))
        w.armor("sage", (112, 150, 62), end @ move(0, -30, 24) @ turn(74, "X"), (0.88, 0.78), cut=2)
        w.block((112, 80, 150), end @ move(0, -20, 24))
    for side in (-1, 1):
        x = 330 if side < 0 else 372
        shoulder = move(x - 60, side * 262, z - 30) @ turn(-side * 7) @ turn(90 if side < 0 else 96, "Y") @ turn(90)
        end = limb(w, "sage", shoulder, ((120, 78, 80, 0.92), (140, 96, 92, 1.12)))
        hand(w, "sage", end, 100)
    # What people left on it shows how large it is: a gangway along its spine, and a work site at its head.
    w.base = turn(90) @ move(0, 0, -92) @ METER
    unit = scale / METER.to_scale()[0]
    at = lambda x, y, z_: Vector((x * unit, y * unit, z_ * unit))
    for side in (-1, 1):
        y = side * 36
        for i in range(5):
            w.box("ochre", "steel", (104 * unit, 3, 0.2), Matrix.Translation(at(-210 + i * 104, y, z + 95)))
        rail(w, "ochre", [at(-262, y, z + 95) + Vector((0, side * 1.5, 0)), at(258, y, z + 95) + Vector((0, side * 1.5, 0))], gap=6)
    for side in (-1, 1):
        ledge = [at(330, side * 270, z + 90), at(194, side * 270, z + 90)]
        w.box("ochre", "steel", (136 * unit, 2.4, 0.2), Matrix.Translation((ledge[0] + ledge[1]) / 2))
        rail(w, "ochre", [p + Vector((0, side * 1.2, 0)) for p in ledge], gap=5)
    return w


def prop(w, p, q, thick):
    """A raking prop from the ground at p up to q, as builders lean against a wall that would fall: a painted I-beam on a sole
    plate that is bolted down. Drawn in studs."""
    p, q = Vector(p), Vector(q)
    up = (q - p).normalized()
    foot = move(*p) @ turn(math.degrees(math.atan2(up.y, up.x)))
    w.box("slate", "steel", (thick * 2.6, thick * 2.2, 1.6), foot @ move(0, 0, 0.8), cut=0.3)
    w.box("ochre", "calm", (thick * 1.9, thick * 1.5, 1.2), foot @ move(0, 0, 2.2), cut=0.2)
    for x in (-1, 0, 1):
        for y in (-1, 1):
            w.tube("bone", "calm", [(0.62, 1.6), (0.62, 3.4)], foot @ move(x * thick * 1.12, y * thick * 0.92, 0), 1, 6, caps="calm")
    for y in (-1, 1):  # two cheeks hold the beam on its plate
        w.box("ochre", "calm", (thick * 1.5, 0.9, thick * 1.3), foot @ move(0, y * thick * 0.62, 2.6 + thick * 0.6), (0.5, 1), cut=0.2)
    side = up.cross(Z).normalized()
    beam = Matrix((up, side.cross(up), side)).transposed().to_4x4()
    long = (q - p).length - 3
    at = lambda t, out=0.0: Matrix.Translation(p + up * (3 + long * t)) @ beam @ move(0, out, 0)
    w.box("ochre", "plain", (long, thick * 0.8, thick * 0.22), at(0.5))
    for out in (-1, 1):
        w.box("ochre", "plain", (long, thick * 0.2, thick * 0.95), at(0.5, out * thick * 0.42), cut=0.15)
    count = max(3, round(long / (thick * 2.4)))
    for i in range(count + 1):  # the stiffeners between its flanges
        w.box("ochre", "plain", (0.7, thick * 0.7, thick * 0.85), at(0.02 + 0.96 * i / count))


def torn_plate(w, frame, wide, deep, high):
    """A plate of armor with a long tear from its foot up. Its back is still whole, and one of the wall's props stands in the
    gap. The torn edges are bent outward."""
    front, half = -deep / 2, wide / 2
    # How far the tear reaches to the left and right at each height. Its corners are where the steel gave way.
    tear = ((0, -11, 13), (13, -13, 15), (27, -10.5, 13.5), (41, -14, 15.5), (56, -11, 12), (70, -12.5, 13), (82, -8, 9), (93, -4.5, 3))
    top = tear[-1][0] + 9
    at = lambda x, z, y=front: frame @ Vector((x, y + (z / high) * deep * 0.1, z))
    # The whole part above the tear, and the back.
    w.box("sage", "shell", (wide, deep, high - top), frame @ move(0, 0, (high + top) / 2), (0.96, 0.86), cut=1.2, sides="plain")
    w.box("sage", "shell", (wide, deep * 0.3, top + 1), frame @ move(0, deep * 0.35, top / 2), sides="plain")
    w.box("slate", "machine", (wide - 3, 0.6, top), frame @ move(0, deep * 0.18, top / 2))
    rows = [*tear, (top, -0.2, 0.2)]
    # Where the bent edge of the sheet ends: how far to the side and out of the wall. Two flaps are peeled off wide.
    lips = {-1: [(1, 2), (2, 3), (1, 1.5), (4, 7), (6.5, 9), (2, 2.5), (1, 2), (1, 1), (0, 0)]}
    lips[1] = [(2, 3), (5.5, 8), (4, 9), (1.5, 3), (1, 1.5), (2, 3.5), (1.5, 2), (0.5, 1), (0, 0)]

    def sheet(paint, kind, points, toward, back=None):
        """A face that looks toward a side, and the other side of it with the look `back`."""
        looks = (points[1] - points[0]).cross(points[2] - points[0])
        looks = looks if looks.length > 0.01 else (points[2] - points[0]).cross(points[3] - points[0])
        there = toward if looks.dot(toward) > 0 else -toward
        order = points if there is toward else [points[1], points[0], points[3], points[2]]
        w.face(paint, kind, order)
        if back:
            by = looks.normalized() * (0.35 if there is toward else -0.35)
            w.face(*back, [v - by for v in (order[1], order[0], order[3], order[2])])

    for k, ((z0, l0, r0), (z1, l1, r1)) in enumerate(itertools.pairwise(rows)):
        for side, in0, in1 in ((-1, l0, l1), (1, r0, r1)):
            edge, (a0, o0), (a1, o1) = side * half, lips[side][k], lips[side][k + 1]
            sheet("sage", "calm", [at(edge, z0), at(in0, z0), at(in1, z1), at(edge, z1)], -Y)
            lip = [at(in0, z0), at(in0 + side * a0, z0, front - o0), at(in1 + side * a1, z1, front - o1), at(in1, z1)]
            sheet("red", "rust", lip, -Y - X * side, ("sage", "calm"))
            deeper = front + 2.2  # the thickness of the plate, rusty where it broke
            sheet("red", "rust", [at(in0, z0), at(in0, z0, deeper), at(in1, z1, deeper), at(in1, z1)], -X * side)
            sheet("sage", "calm", [at(edge, z0, deep * 0.3), at(edge, z0), at(edge, z1), at(edge, z1, deep * 0.3)], X * side)
    for z in (22, 50, 78):  # ribs that carried the sheet
        w.box("slate", "steel", (wide - 3, 2.6, 3), frame @ move(0, deep * 0.1, z), cut=0.3)
    prop(w, frame @ Vector((8, -1.6, 8)), frame @ Vector((-12, 0.5, 70)), 5.2)


def plate_wall():
    """Armor of something huge, standing on its edge on two props, with the ladders and gangways of those who cut it up. One
    plate is torn open, and the prop inside it shows."""
    w = Wreck("PlateWall", 21, Matrix(), 22)
    torn = 2
    for i, high in enumerate((150, 124, 160, 132)):
        x, lean = (i - 1.5) * 42, turn(3, "X")
        w.block((42, 20, high), move(x, 3, high / 2 - 8))
        w.box("slate", "steel", (8, 14, high * 0.86), move(x - 12, 10, high * 0.43 - 8) @ lean, (1, 0.7), cut=0.6)
        if i != torn:
            w.box("sage", "shell", (39, 13, high), move(x, 0, high / 2 - 8) @ lean, (0.95, 0.8), cut=1.2, sides="plain")
            continue
        torn_plate(w, move(x, 0, -8) @ lean, 39, 13, high)
    for z in (38, 96):
        w.box("slate", "steel", (158, 9, 12), move(0, 11 - z * 0.05, z), cut=0.6)
    for side in (-1, 1):
        prop(w, (side * 50, 60, 0), (side * 44, 9, 100), 7)
    w.base = METER
    for z in (39, 90):  # gangways on its two beams
        rail(w, "ochre", [(-68, 13.6 - z * 0.05, z), (68, 13.6 - z * 0.05, z)])
    scaffold(w, move(-66, -9.6, -3) @ turn(0), 12, 30, 2.2)
    scaffold(w, move(48, -9.8, -3), 9, 19, 2.2)
    car(w, "ochre", move(-20, -20, 0) @ turn(20))
    hut(w, "bone", move(36, 26), 2)
    return w


def torn_holder():
    """A gas holder of 117 meters that is torn open, with the piston inside that lay on the gas."""
    w = Wreck("TornHolder", 22)
    radius, high = 38, 117
    top = lambda a: high * (0.42 + 0.58 * max(0, math.cos(a - 1.4)) ** 0.35 + 0.05 * math.sin(a * 11))
    whole = lambda a: int(top(a) / high * 12) * high / 12  # how high its sheets still go
    rows, keep = 12, lambda a, j: (j + 1) * high / 12 <= top(a) and not (4.2 < a < 5.0 and j < 4)
    rings = [(radius, high * k / rows - (1 if k == 0 else 0)) for k in range(rows + 1)]
    w.tube("bone", "shell", rings, panels=20, faces=2, keep=keep)
    w.tube("bone", "rust", [(r - 0.8, z) for r, z in rings], panels=20, faces=2, inside=True, keep=keep)
    for i in range(20):
        a = 2 * math.pi * i / 20
        end = min(top(a), top(a - 0.05)) + 3
        w.bar(
            "bone",
            "steel",
            (math.cos(a) * (radius + 0.3), math.sin(a) * (radius + 0.3), -1),
            (math.cos(a) * (radius + 0.3), math.sin(a) * (radius + 0.3), end),
            0.7,
        )
        a += math.pi / 20
        if not 4.2 < a < 5.0:
            w.block((2.4, 2 * math.pi * radius / 20 + 1, top(a)), turn(math.degrees(a)) @ move(radius - 0.4, 0, top(a) / 2))
    for k in (1, 2, 3, 4):
        z = high * k / 4
        reach_ = [a for a in (i * 0.05 for i in range(126)) if min(whole(a), whole(a + 0.15)) >= z and not (4.1 < a < 5.1 and z < 40)]
        if len(reach_) > 8:
            for a in reach_[::4]:
                w.box("ochre", "steel", (1.7, radius * 0.21, 0.2), turn(math.degrees(a + 0.1)) @ move(radius + 0.9, 0, z))
            runs, last = [[reach_[0]]], reach_[0]
            for a in reach_[1:]:
                if a - last > 0.06:
                    runs.append([])
                runs[-1].append(a)
                last = a
            for run in runs:
                if len(run) > 3:
                    round_rail(w, "ochre", radius + 1.7, z, first=run[0], last=run[-1], gap=6)
    spiral(w, "ochre", radius + 0.4, 0, high / 2, first=0.2)
    piston = move(0, 0, 14) @ turn(9, "X")
    w.tube("slate", "machine", [(radius - 2, 0), (radius - 2, 4)], piston, 16, 2, caps="steel")
    w.block((radius * 1.7, radius * 1.7, 4), piston @ move(0, 0, 2), "Cylinder")
    for x, y, t, s in ((52, -26, 20, 16), (-50, -36, 70, 13), (46, 34, 130, 12)):  # sheets that came off
        w.box("bone", "shell", (s, s * 0.8, 0.3), move(x, y, 1.6) @ turn(t) @ turn(12, "X"))
    oil_tank(w, -66, 20, 16, 18, "ochre")
    pipe_rack(w, ((-66, -20), (-46, -44), (30, -50)))
    return w


def scrap_heap():
    """A wall of pressed cars on a place of its own, higher than a mech. One end came down into a slope of loose bodies, and the
    crane that takes them away stands over it."""
    w = Wreck("ScrapHeap", 23)
    car_wall(w, -35, 0, 0, 82, 78, 34, True)
    car_slide(w, move(4, 0), 60, 50, 54)
    grab_crane(w, 68, -9, 172)
    for x, y, t in ((-30, -28, 20), (58, -30, 80), (34, 36, 150), (-52, 27, 10)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
    return w


def steel_frame(w, frame, across, deep, floors):
    """The bare frame of a boiler house, as high as those of large power stations, with some of its sheets still on."""
    bay = 12.0
    heights = [floors - round(1.6 * abs(math.sin(i * 1.3))) - (2 if i > across - 2 else 0) for i in range(across + 1)]
    spot = lambda i, j, k: frame @ Vector(((i - across / 2) * bay, (j - deep / 2) * bay, k * bay))
    up = lambda p, z: p + Z * z
    for i in range(across + 1):
        for j in range(deep + 1):
            if j in (0, deep) or i in (0, across):
                w.bar("red", "calm", up(spot(i, j, 0), -1), up(spot(i, j, heights[i]), 2), 0.9)
            for k in range(1, heights[i] + 1):
                if i < across and k <= heights[i + 1] and j in (0, deep):
                    w.bar("red", "calm", spot(i, j, k), spot(i + 1, j, k), 0.7)
                if j < deep and (i in (0, across) or k > floors - 3):
                    w.bar("red", "calm", spot(i, j, k), spot(i, j + 1, k), 0.7)
    for i in range(across):
        top = min(heights[i], heights[i + 1])
        middle_ = frame @ move((i - across / 2 + 0.5) * bay)
        for k in range(top):
            for side in (-1, 1):
                if w.random.random() < 0.94 - 0.55 * (k / floors) ** 2:
                    paint = "teal" if (i // 3 + (side > 0)) % 2 else "bone"
                    w.box(
                        paint,
                        "ribbed",
                        (bay - 0.1, 0.25, bay - 0.1),
                        middle_ @ move(0, side * (deep * bay / 2 + 0.6), (k + 0.5) * bay) @ turn(w.random.uniform(-1, 1), "Y"),
                    )
                elif w.random.random() < 0.6:
                    j, (a, b) = 0 if side < 0 else deep, w.random.choice(((0, 1), (1, 0)))
                    w.bar("red", "steel", spot(i + a, j, k), spot(i + b, j, k + 1), 0.4)
        for k in range(1, top):  # floors of steel with a rail at the edge
            w.box("slate", "steel", (bay, deep * bay, 0.3), middle_ @ move(0, 0, k * bay + 0.5))
            if k % 2:
                rail(w, "ochre", [up(spot(i, 0, k), 0.6), up(spot(i + 1, 0, k), 0.6)], gap=6, bars=1)
        w.block((bay, deep * bay, top * bay), middle_ @ move(0, 0, top * bay / 2))
    for end, i in ((-1, 0), (1, across)):
        for k in range(min(heights[i], floors - 1)):
            for j in range(deep):
                if w.random.random() < 0.8:
                    w.box(
                        "bone",
                        "ribbed",
                        (0.25, bay - 0.1, bay - 0.1),
                        frame @ move(end * (across * bay / 2 + 0.6), (j - deep / 2 + 0.5) * bay, (k + 0.5) * bay),
                    )
    stair_tower(w, "ochre", across * bay / 2 + 4, 0, bay * (floors - 3), frame)
    for i in range(3):
        door(w, frame @ move((i - 1) * across * bay * 0.3, -deep * bay / 2 - 0.8) @ turn(-90))


def steel_hall():
    """A boiler house on a place of its own, 96 meters high."""
    w = Wreck("SteelHall", 24)
    steel_frame(w, Matrix(), 10, 3, 8)
    car(w, "red", move(-30, -28) @ turn(12))
    car(w, "bone", move(20, -30) @ turn(80))
    return w


def blast_wall():
    """One side of the walls that come up around a lift (src/server/BlastWalls.luau), like the blast deflectors that rise
    out of the deck of an aircraft carrier. Its top edge is the origin, and it faces -Y. Six panels of 60 studs side by side.
    Most of it stays in the ground for a mech of normal size, so the lower half has larger plates."""
    w = Wreck("BlastWall", 25, Matrix(), 48)
    w.box("slate", "machine", (360, 7, 340), move(0, 0, -174), cut=0.0)
    rows = [(-16, 50), (-68, 50), (-120, 50), (-172, 82), (-256, 84)]  # top edge and height
    for i in range(6):
        x = (i - 2.5) * 60
        for side in (-1, 1):
            back = turn(0 if side < 0 else 180)
            for k, (top, tall) in enumerate(rows):
                kind = "armor" if side < 0 and k < 3 else "calm"
                w.box("slate", kind, (51, 4, tall - 2), back @ move(x, -3.2, top - tall / 2), (1, 1), cut=1.2, sides="plain")
            w.box("ochre", "hazard", (58, 5, 13), back @ move(x, -3.4, -7.5), cut=1.0)
    for i in range(7):  # guide rails between the panels, with a cap
        x = (i - 3) * 60 * 0.985
        w.box("slate", "steel", (7, 11, 345), move(x, 0, -172.5), cut=0.8)
        w.box("ochre", "steel", (10, 13, 10), move(x, 0, -5), (0.8, 0.8), cut=1.0)
    w.block((360, 10, 345), move(0, 0, -172.5))
    return w


def boulders():
    """Six rocks. They have no picture of their own: they take the rock of the cliffs."""
    from mathutils import noise

    made = []
    for k in range(6):
        pick = random.Random(40 + k)
        ball = bmesh.new()
        bmesh.ops.create_icosphere(ball, subdivisions=4, radius=1)
        cuts = [(Vector((pick.gauss(0, 1), pick.gauss(0, 1), pick.gauss(0, 0.8))).normalized(), pick.uniform(0.6, 0.9)) for _ in range(15)]
        for v in ball.verts:
            for way, far in cuts:
                over = v.co.dot(way) - far
                if over > 0:
                    v.co -= way * over
            v.co += v.co.normalized() * (noise.noise(v.co * 2.2 + Vector((k * 7.3, 0, 0))) * 0.1 + noise.noise(v.co * 6) * 0.035)
            v.co *= 50
        mesh = bpy.data.meshes.new(f"Boulder{k + 1}")
        ball.to_mesh(mesh)
        ball.free()
        mesh.uv_layers.new(name="UVMap")
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(34))
        made.append(bpy.data.objects.new(mesh.name, mesh))
        bpy.context.scene.collection.objects.link(made[-1])
    return made


MODULES = {
    f.__name__: f
    for f in (
        container_yard,
        cooling_tower,
        tank_farm,
        crushed_cars,
        bucket_wheel,
        tower_block,
        ship_hull,
        crane_yard,
        smelter,
        radar_dish,
        robot_wreck,
        train_wreck,
    )
}
FIXED = {f.__name__: f for f in (fallen_giant, plate_wall, torn_holder, scrap_heap, steel_hall)}
WALL = {blast_wall.__name__: blast_wall}


# The ground is level in a circle of this radius around the middle of a module.
LEVEL = 285


def reach(wreck):
    """How far from the middle a module stands on the ground or has a place for Scrap."""
    far = [Vector(p).xy.length for p in wreck.spots]
    for box in wreck.solid:
        x, y, z = (v / 2 for v in box["size"])
        round_ = box["shape"] == "Cylinder"
        sides = (
            [turn(a) @ Vector((x, 0, 0)) for a in range(0, 360, 15)]
            if round_
            else [Vector((i * x, j * y, 0)) for i in (-1, 1) for j in (-1, 1)]
        )
        corners = [box["frame"] @ (p + Vector((0, 0, k * z))) for p in sides for k in (-1, 1)]
        low = min(p.z for p in corners)
        if low < 14:
            far += [p.xy.length for p in corners if p.z < low + 4]
    return max(far)


# --- out of Blender ---------------------------------------------------------------------------------------------------

# Roblox takes at most 20,000 triangles in one mesh, and a part of at most 2,048 studs.
MOST, LONGEST = 19000, 2000
# The arena is designed on a map of 6,400 studs across and stands in the game this many times as large.
GROW = 2.5


def flat(v):
    """From Blender's axes to Roblox's, where y is up."""
    return (v[0], v[2], -v[1])


def triangles(thing):
    """The corners of a finished object: places, normals, places on the sheet, and three corners for each triangle."""
    bpy.context.view_layer.update()
    mesh = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    uv = mesh.uv_layers.active.data
    corners, list_ = {}, []
    for t in mesh.loop_triangles:
        three = []
        for corner in t.loops:
            p = flat(mesh.vertices[mesh.loops[corner].vertex_index].co)
            n = flat(mesh.corner_normals[corner].vector)
            key = tuple(round(v, 3) for v in p) + tuple(round(v, 2) for v in n) + tuple(round(v, 5) for v in uv[corner].uv)
            three.append(corners.setdefault(key, len(corners)))
        if len(set(three)) == 3:
            list_.append(three)
    keys = list(corners)
    return [k[:3] for k in keys], [k[3:6] for k in keys], [k[6:8] for k in keys], list_


def pieces(wreck, grow):
    """The meshes of a wreck, as (name, paint, places, normals, uvs, triangles), `grow` times as large. A paint with too
    many triangles gets several, and so does one that is too long for a part."""
    for paint, things in wreck.objects().items():
        places, normals, uvs, list_ = [], [], [], []
        for thing in things:
            p, n, u, t = triangles(thing)
            list_ += [[len(places) + i for i in three] for three in t]
            places, normals, uvs = places + [tuple(v * grow for v in q) for q in p], normals + n, uvs + u
        parts = [list_]
        while any(len(part) > MOST or max(sides(places, part)) > LONGEST for part in parts):
            parts = [half for part in parts for half in halves(places, part)]
        for k, mine in enumerate(parts):
            used = {i: m for m, i in enumerate(dict.fromkeys(i for three in mine for i in three))}
            pick = lambda values: [values[i] for i in used]
            name = f"{wreck.name}_{paint}" + (str(k + 1) if len(parts) > 1 else "")
            yield name, paint, pick(places), pick(normals), pick(uvs), [[used[i] for i in three] for three in mine]


def sides(places, part):
    """How long the box around some triangles is along each axis."""
    used = {i for three in part for i in three}
    return [max(places[i][k] for i in used) - min(places[i][k] for i in used) for k in range(3)]


def halves(places, part):
    """Cuts some triangles across their longest side, if they are too long or too many for one mesh."""
    long_ = sides(places, part)
    if len(part) <= MOST and max(long_) <= LONGEST:
        return [part]
    k = long_.index(max(long_))
    middle = lambda three: sum(places[i][k] for i in three) / 3
    if long_[k] <= LONGEST:
        ordered = sorted(part, key=middle)
        return [ordered[: len(part) // 2], ordered[len(part) // 2 :]]
    # Slabs of the same length, so a long thing gets as few meshes as it can.
    low, count = min(places[i][k] for three in part for i in three), math.ceil(long_[k] / LONGEST)
    slabs = [[] for _ in range(count)]
    for three in part:
        slabs[min(count - 1, int((middle(three) - low) / long_[k] * count))].append(three)
    return [slab for slab in slabs if slab]


def frame(matrix):
    """A place and a turn for CFrame.new: x, y, z and the nine numbers of its rotation."""
    axes = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    turned = axes @ matrix.to_3x3().normalized() @ axes.transposed()
    return [round(v, 4) for v in (*flat(matrix.translation), *turned[0], *turned[1], *turned[2])]


# What a shot hits, for the sound and the sparks. Everything else is metal.
CONCRETE = {"CoolingTower", "TowerBlock"}


def describe(wreck, grow):
    """What Roblox has to know besides the meshes: the solid shapes and the places for Scrap, `grow` times as large."""
    scale = lambda box: box["frame"].to_scale()[0] * grow

    def place(matrix):
        at = frame(matrix)
        return [round(v * grow, 4) for v in at[:3]] + at[3:]

    return {
        "name": wreck.name,
        "material": "Concrete" if wreck.name in CONCRETE else "Metal",
        "solid": [
            {"shape": b["shape"], "size": [round(b["size"][i] * scale(b), 2) for i in (0, 2, 1)], "at": place(b["frame"])}
            for b in wreck.solid
        ],
        "scrap": [[round(v * grow, 1) for v in flat(p)] for p in wreck.spots],
    }


def build():
    """Every model of the arena as (what Roblox has to know, its meshes). Rocks come last and have no solid shapes: they
    collide as they are."""
    for group, wrecks in (("module", MODULES), ("fixed", FIXED), ("wall", WALL)):
        for make in wrecks.values():
            wreck = make()
            if group == "module" and reach(wreck) > LEVEL:
                raise ValueError(f"{wreck.name} reaches {reach(wreck):.0f} studs from its middle, over the edge of the level ground")
            # The walls come up around a lift, and the lifts keep their size.
            grow = 1 if group == "wall" else GROW
            yield {"group": group, **describe(wreck, grow)}, list(pieces(wreck, grow))
    for rock in boulders():
        places, *rest = triangles(rock)
        places = [tuple(v * GROW for v in p) for p in places]
        yield {"group": "rock", "name": rock.name, "material": "Rock", "solid": [], "scrap": []}, [(rock.name, None, places, *rest)]


def save(path, meshes):
    """Writes the meshes of a model into one .glb, for `lune run models`."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for title, _, places, normals, uvs, list_ in meshes:
        mesh = bpy.data.meshes.new(title)
        mesh.from_pydata([(x, -z, y) for x, y, z in places], [], list_)
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", [v for three in list_ for i in three for v in uvs[i]])
        mesh.shade_smooth()
        mesh.normals_split_custom_set_from_vertices([(x, -z, y) for x, y, z in normals])
        thing = bpy.data.objects.new(title, mesh)
        bpy.context.scene.collection.objects.link(thing)
        thing.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_materials="NONE")


def middle(places):
    """The middle of the box around a mesh, which is where Roblox puts the mesh's own middle."""
    return [round((min(axis) + max(axis)) / 2, 3) for axis in zip(*places)]


def main(folder):
    # It draws with the functions of this file, so this file can't take it at the top.
    import stadium

    bpy.ops.wm.read_factory_settings(use_empty=True)
    listed = []
    for about, meshes in itertools.chain(build(), stadium.build()):
        size = "small" if about["group"] == "rock" else "large"
        save(os.path.join(folder, "map", size, about["name"] + ".glb"), meshes)
        about["meshes"] = [{"name": m[0], "paint": m[1], "middle": middle(m[2])} for m in meshes]
        listed.append(about)
        print(about["name"], len(meshes), "meshes", sum(len(m[5]) for m in meshes), "triangles", len(about["solid"]), "solid shapes")
    with open(os.path.join(folder, "wrecks.json"), "w", encoding="utf-8") as f:
        json.dump({"paints": PAINT, "models": listed}, f, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
