"""What the scripts of the arena draw with: a Wreck collects faces, solid shapes and places for Scrap, and below it are the
things that are as large as a person needs them, such as stairs, doors, railings and freight containers.

Sizes are studs, z is up, and the middle of the ground under a wreck is the origin. They stand in the game GROW times as
large, so a mech of 100 studs is 40 here, and a pilot is 2. What people build is drawn in meters instead, with METER as the
base of its Wreck: a pilot is 1.75 meters tall, and a mech 35. How large things may be is in docs/maps/arena-scale.md.

The faces lie on the cells of one picture sheet (wreck_textures.py): a plate shows a whole cell, a long or small face a
piece of one. So one set of pictures dresses everything, and each thing has the paint of its own meshes. `solid` boxes are
what mechs and shots touch.
"""

import math
import os
import random
import sys

import bpy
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
    # The armor of the giants. Without letters: those stand upright on three plates only.
    "hull": ["calm"] * 5 + ["split"] * 2 + ["patched"],
    "ribbed": ["sheet"],
    "front": ["facade"] * 22 + ["slab"],
}
# Cells without letters on them can be shown the other way around.
MIRRORED = {"calm", "split", "sheet", "patched", "vents", "rust", "steel", "concrete", "slab"}
# These cells stand out, so each comes once in so many faces. Another one takes their place in between.
RARE = {"code": ("split", 24), "slab": ("concrete", 16)}
PAINT = {
    "bone": "#B4AD9C",
    # The slabs of streets and yards: concrete that dust and oil got into. As pale as the walls they were nearly white in the sun.
    "paving": "#8B8373",
    "ochre": "#C98F2A",
    "red": "#8E3B28",
    "teal": "#3E7074",
    "sage": "#8A9A8C",
    # The armor of the giants, mint and white, darker than its color looks here: Roblox shows it half as bright again, and as
    # pale as other paint it lost its panel lines in the sun.
    "titan": "#677369",
    "titan_pale": "#837E72",
    # What bends on a mech, such as rubber boots and hoses, and what burned on it. Nearly black, it looked like holes in the picture.
    "joint": "#3F4247",
    "slate": "#66717A",
    "orange": "#C4602A",
    "blue": "#2D4B78",
    # Dead mechs are pale and dusty: in clean paint a pilot takes them for an enemy.
    "old_bone": "#A2988A",
    "old_ochre": "#A3885A",
    "old_teal": "#546D6C",
    "old_sage": "#7F877C",
    "old_slate": "#5B6064",
    "old_orange": "#9C6A50",
    "old_blue": "#506076",
    "rusted": "#764832",
    # What only houses and streets have.
    "plaster": "#B0905F",
    "faded": "#6C8494",
    "brick": "#8F4C3A",
    "chalk": "#BDB8AB",
    "asphalt": "#4A4744",
    # The scrap walls that builders put up. Only the giants are pale green (titan), so nobody takes a wall for one.
    "wall": "#9D9383",
    # The inside of a heap, which shows between the things on it.
    "dark": "#3C322C",
    # The cars in a heap have a picture sheet of their own (cars_sheet in wreck_textures.py), and so have these paints. A few strong
    # ones, the quiet ones between rust and dusty white, and what lies deeper in a heap in the dark. They come out about a quarter
    # darker than here, because where that sheet has paint it is gray and not white (PALE).
    "auto_rust": "#A85D3B",
    "auto_slate": "#747F84",
    "auto_gray": "#918370",
    "auto_blue": "#64879E",
    "auto_bone": "#A49582",
    "auto_red": "#E35639",
    "auto_teal": "#4CB0BA",
    "auto_ochre": "#FAB241",
    "auto_orange": "#FF7F3A",
    # What lies in the shade of a heap, and what lies deep in it. Brown and not black, or a heap flickers in black and white from afar.
    "auto_shade": "#7F6956",
    "auto_core": "#695544",
    # One large thing in each place wears the color of its masts, toned down like paint in the sun.
    "mark_orange": "#CC6A2A",
    "mark_yellow": "#D0A62B",
    "mark_violet": "#7D54A6",
    "mark_white": "#DAD6CB",
    "mark_green": "#4C9A58",
    "mark_cyan": "#3897B4",
    "mark_pink": "#C04F87",
    "mark_lilac": "#766CB4",
    "mark_lime": "#8FAE3A",
    "mark_turquoise": "#37A590",
}
# What shines. Roblox shows these in Neon, so they have a color and no picture. The colors are the critic's (critique-3.md, 9).
LIGHTS = {"light": "#FFF0CD", "tier": "#28AAFF"}
# The stadium wall has eight sectors, and in each of them the paint "tier" shines in one color, so that players know where they
# are (critique-4.md, 3).
SECTORS = ("#28AAFF", "#FF8C28", "#3CF07A", "#FF4678", "#FFE02E", "#A66BFF", "#1CF0DC", "#FF3A30")
# The cloth of the flags in each sector: the same colors as paint in the sun, and what is printed on them.
FLAGS = ("#1F78B8", "#C9661C", "#2E9E55", "#C2365C", "#D1A824", "#7548B8", "#1C9C92", "#B93028")
PRINT = "#DCD5C4"
# The walls of houses.
HOUSES = ("plaster", "faded", "brick", "chalk", "plaster", "chalk")
# Freshly cut rock. Roblox shows it in a material of its own (ArenaStone in arena_ground.luau), so only its color is here.
STONE = "#B2A48A"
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
        self.props = []  # small things of props.py: name, place and paint
        self.rocks = []  # rocks for cover: name, place and how many times as large along each axis
        self.cars = []  # crushed cars in a heap: their paint, and which faces of its mesh are theirs
        self.hills = []  # large pieces that a place has more than once: name and place
        self.base, self.span = base, span
        self.trim = 1.0  # makes the cut edges of a scaled piece smaller
        self.quiet = {}  # for each busy cell, how many faces still can't show it again
        self.coarse = 1.0  # makes the plates of armor() larger, so there are fewer
        self.plate = "armor"  # the kind of the plates of armor()
        self.ground = None  # the material and the color of the ground around it, for what stain() draws
        self.beam = None  # where a beam of light goes up from a mast, and its look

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
        """A flat face of four points that shows `part` of the sheet: left, bottom, right and top from 0 to 1, or a place on the
        sheet for each point."""
        verts, faces, uvs, round_ = self._mesh(paint, 0.0)
        n, (a, b, c, d) = len(verts), part
        verts.extend(self.base @ Vector(q) for q in points)
        faces.append((n, n + 1, n + 2, n + 3))
        uvs.append(tuple(part) if isinstance(a, tuple) else ((a, b), (c, b), (c, d), (a, d)))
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

    def rod(self, paint, p, q, thick, kind="calm"):
        """A thin pipe of three sides, for handrails and ladders."""
        p, q = Vector(p), Vector(q)
        if (q - p).length < 0.01:
            return
        frame = self.base @ along(p, q)
        verts, faces, uvs, round_ = self._mesh(paint, 0.0)
        n = len(verts)
        for z in (0, (q - p).length):
            verts.extend(frame @ Vector((math.cos(a) * thick * 0.6, math.sin(a) * thick * 0.6, z)) for a in (0.5, 2.6, 4.7))
        a, b, c, d = self._rect(kind, 1, 0.3)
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

    def sheet_plate(self, paint, kind, size, frame, out, cuts, cut=0.0):
        """A plate that stands upright and is seen from one side: `out` is 1 for +Y and -1 for -Y. Its corners are cut off by
        `cuts` studs: lower left, lower right, upper right and upper left."""
        frame = self.base @ frame
        grown, (wide, thick, tall) = frame.to_scale()[0], size
        nx, nz = (self._parts(v * grown, min(wide, tall) * grown) for v in (wide, tall))
        verts, faces, uvs, round_ = self._mesh(paint, cut)
        made, rim = {}, {}

        def corner(x, y, z):
            key = (round(x, 3), y, round(z, 3))
            if key not in made:
                made[key] = len(verts)
                verts.append(frame @ Vector((x, y, z)))
            return made[key]

        front, back = out * thick / 2, -out * thick / 2
        for i in range(nx):
            for j in range(nz):
                x0, x1, z0, z1 = (i / nx - 0.5) * wide, ((i + 1) / nx - 0.5) * wide, (j / nz - 0.5) * tall, ((j + 1) / nz - 0.5) * tall
                square = ((x0, z0), (x1, z0), (x1, z1), (x0, z1))
                at_edge = (i == 0 and j == 0, i == nx - 1 and j == 0, i == nx - 1 and j == nz - 1, i == 0 and j == nz - 1)
                ring = []
                for k, (x, z) in enumerate(square):
                    if not (at_edge[k] and cuts[k]):
                        ring.append((x, z))
                        continue
                    for px, pz in (square[k - 1], square[(k + 1) % 4]):
                        far = min(cuts[k] / math.hypot(px - x, pz - z), 0.8)
                        ring.append((x + (px - x) * far, z + (pz - z) * far))
                a, b, c, d = self._rect(kind, wide * grown / nx, tall * grown / nz)
                if out > 0:
                    ring, a, c = ring[::-1], c, a
                faces.append(tuple(corner(x, front, z) for x, z in ring))
                uvs.append(tuple((a + (c - a) * (x - x0) / (x1 - x0), b + (d - b) * (z - z0) / (z1 - z0)) for x, z in ring))
                round_.append(False)
                for p, q in zip(ring, [*ring[1:], ring[0]]):
                    key = tuple(sorted((tuple(round(v, 3) for v in p), tuple(round(v, 3) for v in q))))
                    rim[key] = None if key in rim else (p, q)
        for p, q in (edge for edge in rim.values() if edge):  # the narrow sides, along every edge that only one face has
            a, b, c, d = self._rect("plain", max(math.dist(p, q) * grown, 0.02), max(thick * grown, 0.02))
            faces.append((corner(p[0], back, p[1]), corner(q[0], back, q[1]), corner(q[0], front, q[1]), corner(p[0], front, p[1])))
            uvs.append(((a, b), (c, b), (c, d), (a, d)))
            round_.append(False)

    def opened(self, paint, wide, tall, frame, out, back, front):
        """What a missing plate shows: ribs, pistons, hoses and housings between the core at `back` and where the plate was, and the
        torn border that is left of it."""
        pick = random.Random(f"{self.name} {wide:.2f} {tall:.2f} {out}")
        at = lambda x, y, z: frame @ move(x, out * y, z)
        spot = lambda x, y, z: at(x, y, z).translation
        for k in range(count := max(2, round(tall / 30))):
            self.box("slate", "steel", (wide * 0.99, 8, 6), at(0, back + 4, ((k + 0.5) / count - 0.5) * tall), cut=0.6)
        for x in (-0.34, 0.06, 0.4):
            self.box("slate", "steel", (6, 9, tall * 0.98), at(x * wide, back + 7, 0), cut=0.6)
        for x, lean in ((-0.17, 5), (0.24, -7)):  # pistons: a sleeve, and the bright rod in it
            low, middle, high = (spot(x * wide + lean * t, back + 13, (t - 0.5) * tall * 0.94) for t in (0, 0.56, 1))
            self.pipe("slate", "steel", low, middle, 2.6, 2, 6)
            self.pipe("bone", "calm", middle, high, 1.6, 2, 6)
            self.tube("ochre", "calm", [(2.9, -1.6), (3.3, -0.8), (3.3, 0.8), (2.9, 1.6)], along(middle, high), 2, 6, caps="steel")
        for k, paint in enumerate(("red", "ochre", "slate", "red", "slate")):  # hoses, and one of them hangs out
            x, sway = (-0.42 + 0.2 * k) * wide, pick.uniform(3, 9) * (-1) ** k
            loose = k == 1
            points = [
                spot(
                    x + sway * math.sin(t * 5 + k),
                    back + 15 + (front - back) * (t if loose else 0.1) * 0.9,
                    (0.48 - t * (0.7 if loose else 0.96)) * tall,
                )
                for t in (0, 0.25, 0.5, 0.75, 1)
            ]
            for p, q in zip(points, points[1:]):
                self.pipe(paint, "calm", p, q, 0.95, 1, 6)
        self.box("slate", "machine", (wide * 0.3, 14, tall * 0.24), at(-0.12 * wide, back + 7, -0.2 * tall), (0.9, 0.9), cut=1.0)
        self.box("red", "rust", (wide * 0.2, 12, tall * 0.16), at(0.25 * wide, back + 6, 0.24 * tall), (0.9, 0.9), cut=1.0)
        # Teeth of the plate hang on its border, bent outward. They start on the border, or they float in front of the hole.
        for long, high, along_, inward in ((wide, tall, X, -Z), (wide, tall, X, Z), (tall, wide, Z, -X), (tall, wide, Z, X)):
            count = max(3, round(long / 13))
            for k in range(count):
                if pick.random() < 0.2:
                    continue
                bend, deep = math.radians(pick.uniform(8, 50)), min(pick.uniform(0.1, 0.24) * high, 22)
                way = inward * math.cos(bend) + Vector((0, out * math.sin(bend), 0))
                foot = along_ * ((k + 0.5) / count - 0.5) * long - inward * high * 0.505 + Vector((0, out * front * 0.7, 0))
                lies = Matrix((along_, way.cross(along_), way)).transposed().to_4x4()
                tooth = (long / count * pick.uniform(0.9, 1.15), 1.8, deep)
                look = ("red", "rust") if pick.random() < 0.55 else (paint, "calm")
                self.box(
                    *look, tooth, frame @ Matrix.Translation(foot + way * deep * 0.46) @ lies, (pick.uniform(0.15, 0.6), 0.6),
                    (pick.uniform(-0.2, 0.2) * tooth[0], 0), cut=0.3,
                )  # fmt: skip

    def armor(self, paint, size, frame=Matrix(), taper=(1, 1), thick=0.06, holes=0.07, cut=1.0, gone=()):
        """A big armored block: a dark core, large plates of two depths with gaps on every side, and a cap. `gone` names plates that
        it lost, and shows what is behind them: the axis and the side (-1 or 1), the row from below and the place in it."""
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
                        if w.random() < holes and self.plate != "hull":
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
                        # Two of three plates of a giant are plain, or the lines on them read as tiles.
                        kind = self.random.choice(("skin", "skin", "hull")) if self.plate == "hull" else self.plate
                        if self.plate != "hull":
                            self.box(paint, kind, plate, frame @ t, cut=cut, sides="plain")
                            continue
                        faces_ = -side if axis == 0 else side
                        if (axis, side, j, i) in gone:
                            self.opened(paint, plate[0], plate[2], frame @ t, faces_, -0.07 * at, extra)
                            continue
                        # No plate of a giant is a plain square: two corners are cut, and every other one has a second layer.
                        c = min(plate[0], plate[2])
                        cuts = [(0.16, 0.05, 0.12, 0.05), (0.05, 0.14, 0.05, 0.17)][(i + j + axis) % 2]
                        self.sheet_plate(paint, kind, plate, frame @ t, faces_, [v * c for v in cuts], cut)
                        if (i + 2 * j + side) % 2:
                            low_, thin = 0.1 * plate[2] * (1 if j % 2 else -1), 2.4
                            layer = frame @ t @ move(0.05 * plate[0] * side, faces_ * (extra + thin / 2), low_)
                            self.sheet_plate(
                                paint,
                                "calm",
                                (plate[0] * 0.72, thin, plate[2] * 0.62),
                                layer,
                                faces_,
                                [v * c for v in cuts[::-1]],
                                cut * 0.4,
                            )
        top = (size[0] * taper[0], size[1] * taper[1])
        if self.plate == "hull":
            c = min(top) * 0.2
            lid = frame @ move(0, 0, half[2]) @ turn(90, "X")
            self.sheet_plate(paint, "hull", (top[0] * 0.88, deep * 2, top[1] * 0.88), lid, 1, (c, c * 0.4, c, c * 0.4), cut)
        else:
            lid = frame @ move(0, 0, half[2])
            self.box(paint, self.plate, (top[0] * 0.9, top[1] * 0.9, deep * 2), lid, (0.9, 0.9), cut=cut, sides="plain")
        self.box(paint, "machine", (top[0] * 0.5, top[1] * 0.4, deep * 2.4), frame @ move(0, 0, half[2] + deep), (0.85, 0.85), cut=cut)

    def block(self, size, frame=Matrix(), shape="Block"):
        """What mechs and shots touch: an invisible box, or a cylinder along Z."""
        self.solid.append({"shape": shape, "size": [round(v, 2) for v in size], "frame": self.base @ frame})

    def spot(self, x, y, z=4.0):
        self.spots.append(tuple(self.base @ Vector((x, y, z))))

    def put(self, name, frame, paint=None):
        """Stands one of the small things of props.py here. `paint` is the color of its walls, its hull or its roof. What comes
        in several versions gets another one than what stands beside it, and freight another paint, or a yard is one picture many
        times."""
        at = (self.base @ frame).translation
        paint = paint or self.random.choice(HOUSES if name in WALLED else FREIGHT)
        if name in VARIANTS:
            far = {i: (there.translation - at).length for i, (_, there, _) in enumerate(self.props)}
            near = [self.props[i] for i in sorted(far, key=far.get) if far[i] < 26 * self.base.to_scale().x]
            kinds, first = [name + kind for kind in VARIANTS[name]], round(abs(at.x * 3.1 + at.y * 1.7))
            order = kinds[first % len(kinds) :] + kinds[: first % len(kinds)]
            name = next((kind for kind in order if kind not in [other for other, *_ in near]), order[0])
            taken = [color for other, _, color in near if other in STACKED][: len(FREIGHT) - 1]
            if name in STACKED:
                # In one view no stack is there twice, even with other stacks between the two.
                seen = [color for i, (other, _, color) in enumerate(self.props) if other == name and far[i] < 120 * self.base.to_scale().x]
                first = FREIGHT.index(paint) if paint in FREIGHT else 0
                free = [color for color in FREIGHT[first:] + FREIGHT[:first] if color not in taken]
                paint = next((color for color in free if color not in seen), free[0])
        self.props.append((name, self.base @ frame, paint))

    def flat(self, paint, points, faces, smooth=False):
        """Faces without a picture, such as earth: Roblox shows them in a material."""
        verts, polygons, uvs, round_ = self._mesh(paint, 0.0)
        n = len(verts)
        verts.extend(self.base @ Vector(p) for p in points)
        for face in faces:
            polygons.append(tuple(n + i for i in face))
            uvs.append(((0, 0),) * len(face))
            round_.append(smooth)

    def center(self, x, y):
        """Moves the whole wreck so that this point becomes its middle."""
        by = move(-x, -y)
        for verts, *_ in self.meshes.values():
            verts[:] = [by @ v for v in verts]
        for box in self.solid:
            box["frame"] = by @ box["frame"]
        self.props = [(name, by @ frame, paint) for name, frame, paint in self.props]
        self.rocks = [(name, by @ frame, size) for name, frame, size in self.rocks]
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
            # The crushed cars are bent in few places and round in between, so the light runs over their shoulders.
            mesh.set_sharp_from_angle(angle=math.radians(58 if paint.startswith("auto_") else 32))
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
    at = lambda i, out, z: (
        frame
        @ Vector(
            (math.cos(first + i * 0.71 / radius) * (radius + out), math.sin(first + i * 0.71 / radius) * (radius + out), low + i * 0.5 + z)
        )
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


def wheels(w, places, frame=Matrix(), radius=0.42, wide=0.26):
    """Wheels at (x, y). Only their outer side has a cap, because the other one is under the car."""
    for x, y in places:
        at = frame @ move(x, y - math.copysign(wide / 2, y), radius) @ turn(90 if y < 0 else -90, "X")
        w.tube("slate", "machine", [(radius, 0), (radius, wide), (radius * 0.55, wide)], at, 2, 4)
        w.tube("bone", "calm", [(radius * 0.55, wide - 0.02), (0.05, wide - 0.02)], at, 1, 6)


def car(w, paint, frame, pressed=False):
    """A parked car, 4.5 meters long. A mech steps over it. A `pressed` one lies in a heap and lost its wheels."""
    w.box(paint, "calm", (4.5, 1.8, 0.62), frame @ move(0, 0, 0.66), (0.97, 0.94))
    if pressed:
        w.box(paint, "machine", (2.4, 1.66, 0.3), frame @ move(-0.2, 0, 1.08), (0.72, 0.86), bare="b")
        return
    w.box(paint, "calm", (2.5, 1.62, 0.52), frame @ move(-0.2, 0, 1.23), (0.66, 0.84), bare="b")
    w.box("slate", "machine", (2.2, 1.66, 0.34), frame @ move(-0.2, 0, 1.2), (0.76, 0.88), bare="bt")
    wheels(w, [(x, y) for x in (-1.4, 1.4) for y in (-0.9, 0.9)], frame, 0.35)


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
# The paint of these is the color of their walls.
WALLED = {"house", "cottage", "flats", "ruin"}


# Some of the small things come in several versions.
VARIANTS = {
    "truck": ("", "_red", "_blue", "_ochre"),  # the colors of their cabs
    "house": ("", "2", "3"),  # their roofs
    "cottage": ("", "2", "3"),
    "cans": ("", "2", "3"),  # their colors, and which containers have letters
    "cans_low": ("", "2"),
    "cans_high": ("", "2"),
    "box": ("", "2"),
}
# What stands in rows and shows the paint of its freight.
STACKED = {name + kind for name in ("truck", "cans", "cans_low", "cans_high", "box") for kind in VARIANTS[name]}


def lettered(paint):
    """The paint of a container and the picture of its long sides. A dash in front of a paint means that it has no letters."""
    plain = paint.removeprefix("-")
    return plain, "ribbed" if plain == "bone" or plain != paint else "corrugated"


def container(w, paint, frame):
    w.box(*lettered(paint), BOX, frame, ends="doors")


def stack(w, frame, bays, rows, high, paints=None):
    """Containers side by side and on top of each other. `high(bay, row)` is how many stand in a place, and `paints(bay, row, level)`
    which paint each has. Only faces that can be seen are made."""
    long, wide, tall = BOX
    count = [[max(0, high(i, j)) for j in range(rows)] for i in range(bays)]
    of = lambda i, j: count[i][j] if 0 <= i < bays and 0 <= j < rows else 0
    for i in range(bays):
        for j in range(rows):
            for k in range(count[i][j]):
                paint, look = lettered(paints(i, j, k) if paints else w.random.choice(FREIGHT))
                x0, x1, z0, z1 = (i - bays / 2) * long, (i - bays / 2 + 1) * long, k * tall, (k + 1) * tall
                y0, y1 = (j - rows / 2) * wide, (j - rows / 2 + 1) * wide
                at = lambda *points: [frame @ Vector(p) for p in points]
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
