"""The modeled pieces of the big hangar bay (docs/maps/hangar-look.md): walls, ribs, piers, door, roof, floor and what stands around.

python bay.py -- <out folder> writes bay_pieces.luau and one .glb for each piece. Every piece is one mesh that takes all its materials from the
trim sheet of bay_textures.py, so the whole bay costs a handful of textures. layout() says where each piece goes.

Everything is written in the bay's Roblox axes: x along the hall, y up, z away from the arena, with 0 on the floor in the
middle of the dock. A wall piece is written against its wall: x along it, y up and z out of it into the room.
"""

import functools
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bay_textures import MARKS, N, PX, ROWS  # noqa: E402

# The hall, from docs/maps/giant-bay.md and giant_plan.luau, counted from the middle of the dock at 8,970 studs.
DOCK = 8970
DOOR, WALL, ROOF, BEAMS = 8375 - DOCK, 9280 - DOCK, 440, 394
WIDE, HIGH = 360, 350
STAGE = 0.4  # the top of the turntable
# The floor is one picture in three colors.
LANE, APRON, WALK = "#6d7479", "#d2d0ca", "#565d62"
# Machines are yellow and the walls' accents orange, as in MechWarrior 5. Both are the same picture in another tint.
MACHINE = "#f0ac18"
# Half of the angle between two bays of a hall.
TURN = math.tan(math.radians(5.25 / 2))
# How far the middle of the way into a practice arena lies from the line between its two bays, towards the next bay, so it stays
# clear of the lift. giant_bay.luau has the same number.
ASIDE = 20
FIELD, RIB = 86, 24  # a wall is made of fields between ribs, 110 studs apart
PITCH = FIELD + RIB
# A practice arena, as in giant_practice.luau: its front wall and its far wall, half of its width, and the fields of its walls.
NEAR, FAR, ACROSS, RANGE = WALL + 156, WALL + 1440, 750, 107
RANGE_FLOOR = "#9c9d9a"

# The plates drawn on the sheet, in pixels: x, y, width, height. A modeled plate takes one of them whole, so no seam gets cut.
WHITE = [(0, 0, 408, 512), (408, 0, 296, 512), (704, 0, 520, 512), (1224, 0, 328, 512), (1552, 0, 496, 512)]
GRAPHITE = [(0, 512, 352, 320), (352, 512, 480, 320), (832, 512, 256, 320), (1088, 512, 544, 320), (1632, 512, 416, 320)]
ORANGE = [(0, 832, 512, 192), (512, 832, 384, 192), (896, 832, 640, 192), (1536, 832, 512, 192)]
VENT = [(0, 1024, 256, 192), (0, 1024, 512, 192)]


def add(a, b, s=1.0):
    return tuple(p + q * s for p, q in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit(a):
    long = math.sqrt(sum(p * p for p in a)) or 1
    return tuple(p / long for p in a)


def edge_of(look):
    """The row for the chamfer of a plate: a little lighter than the plate itself, so light draws the edge and not paint."""
    if isinstance(look, tuple):
        look = "white" if look in WHITE else "orange" if look in ORANGE else "graphite"
    look = look.removeprefix("plain ")
    return "steel" if look == "steel" else "dark" if look in ("cool", "warm", "dark") else f"plain {look}" if look in ("white", "orange") else "edge"


class Mesh:
    """Faces with a place on the trim sheet. `sheet` names the picture it uses."""

    def __init__(self, name, sheet="trim"):
        self.name, self.sheet = name, sheet
        self.points, self.faces, self.uvs, self.normals = [], [], [], []
        self.pick = random.Random(name)
        self.tint = None

    def face(self, points, uvs, normals=None):
        """Corners against the clock, seen from outside. With normals, those say where outside is: Roblox hides the back of a face."""
        if normals is None:
            n = unit(cross(add(points[1], points[0], -1), add(points[2], points[0], -1)))
            normals = [n] * len(points)
        else:
            winding = [sum(cross(p, q)[k] for p, q in zip(points, points[1:] + points[:1])) for k in range(3)]
            if sum(w * sum(n[k] for n in normals) for k, w in enumerate(winding)) < 0:
                points, uvs, normals = points[::-1], uvs[::-1], normals[::-1]
        start = len(self.points)
        self.points += points
        self.faces.append(list(range(start, start + len(points))))
        self.uvs.append(uvs)
        self.normals.append(normals)

    def take(self, m, item):
        """Adds a copy of another mesh, placed as an item of the layout says."""
        start, s = len(self.points), item.get("scale", 1)
        stretch, q = (s * item.get("wide", 1), s, s), math.radians(item["turn"])

        def turn(v):
            x, y, z = (v[0], v[2], -v[1]) if item.get("flat") else v
            return (x * math.cos(q) + z * math.sin(q), y, z * math.cos(q) - x * math.sin(q))

        self.points += [add(item["at"], turn(tuple(c * k for c, k in zip(p, stretch)))) for p in m.points]
        self.faces += [[start + i for i in face] for face in m.faces]
        self.uvs += m.uvs
        self.normals += [[turn(unit(tuple(c / k for c, k in zip(n, stretch)))) for n in normals] for normals in m.normals]

    def row_uv(self, row, wide, high, scale=1.0, u0=None):
        """The corners of a face on a row that runs sideways. It is cropped or shrunk, never stretched."""
        a, b = ROWS[row]
        a, b = a + 5, b - 5
        need = high * PX / scale
        if need > b - a:
            scale, need = scale * need / (b - a), b - a
        middle = (a + b) / 2 if need > (b - a) * 0.6 or row.startswith("plain") or row in ("dark", "steel") else a + need / 2
        long = wide * PX / scale
        # Stripes of 128 pixels go on in the next piece.
        if row == "hazard" and u0 is not None and long > 256:
            long = round(long / 128) * 128
        u0 = self.pick.random() if u0 is None else u0
        # A lamp on the sheet is 256 pixels long, with a dark gap at its start. A short piece shows only the lit part.
        if row in ("cool", "warm") and long < 220:
            u0 = (int(u0 * 8) * 256 + 18 + u0 * 8 % 1 * (220 - long)) / N
        u1 = u0 + long / N
        v0, v1 = 1 - (middle + need / 2) / N, 1 - (middle - need / 2) / N
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

    def cell_uv(self, cell, inset=5):
        x, y, w, h = cell
        u0, u1, v0, v1 = (x + inset) / N, (x + w - inset) / N, 1 - (y + h - inset) / N, 1 - (y + inset) / N
        return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

    def quad(self, middle, right, up, wide, high, uvs):
        c = lambda s, t: add(add(middle, right, s * wide / 2), up, t * high / 2)
        self.face([c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)], uvs)

    def slab(self, middle, right, up, wide, high, thick, face="plain white", side="plain graphite", bevel=0.8, cell=None, scale=1.0, back=False, cut=0.0, u0=None):
        """A plate with chamfered edges. `middle` is on its back. `cut` takes its corners off."""
        out = unit(cross(right, up))
        bevel = min(bevel, thick * 0.6, wide * 0.3, high * 0.3)
        if cut:
            ring = lambda i: [(-wide / 2 + i, -high / 2 + cut), (-wide / 2 + cut, -high / 2 + i), (wide / 2 - cut, -high / 2 + i), (wide / 2 - i, -high / 2 + cut), (wide / 2 - i, high / 2 - cut), (wide / 2 - cut, high / 2 - i), (-wide / 2 + cut, high / 2 - i), (-wide / 2 + i, high / 2 - cut)]
        else:
            ring = lambda i: [(-wide / 2 + i, -high / 2 + i), (wide / 2 - i, -high / 2 + i), (wide / 2 - i, high / 2 - i), (-wide / 2 + i, high / 2 - i)]
        at = lambda p, z: add(add(add(middle, right, p[0]), up, p[1]), out, z)
        low, top, face_ring = ring(0), ring(0), ring(bevel)
        n = len(low)
        uv = self.cell_uv(cell) if cell else self.row_uv(face, wide, high, scale, u0)
        edge = edge_of(cell or face)
        put = lambda p: (uv[0][0] + (uv[1][0] - uv[0][0]) * (p[0] / wide + 0.5), uv[0][1] + (uv[3][1] - uv[0][1]) * (p[1] / high + 0.5))
        self.face([at(p, thick) for p in face_ring], [put(p) for p in face_ring], [out] * n)
        for i in range(n):
            j = (i + 1) % n
            a, b = low[i], low[j]
            long = math.dist(a, b)
            along = unit(add(at(b, 0), at(a, 0), -1))
            to = unit(cross(along, out))
            # The chamfer takes its light from both faces it joins, so the edge looks round.
            uvs = self.row_uv(edge, long, 1.6)
            self.face([at(top[i], thick - bevel), at(top[j], thick - bevel), at(face_ring[j], thick), at(face_ring[i], thick)], uvs, [to, to, out, out])
            if thick - bevel > 0.05:
                self.face([at(a, 0), at(b, 0), at(top[j], thick - bevel), at(top[i], thick - bevel)], self.row_uv(side, long, thick - bevel), [to] * 4)
        if back:
            self.face([at(p, 0) for p in reversed(low)], [put(p) for p in reversed(low)], [tuple(-c for c in out)] * n)

    def plate(self, x, y, wide, high, z=0.0, thick=3.0, **more):
        """A slab on a wall, by its lower left corner."""
        self.slab((x + wide / 2, y + high / 2, z), (1, 0, 0), (0, 1, 0), wide, high, thick, **more)

    def block(self, middle, size, rows="plain white", bevel=0.6, turn=None, scale=1.0, skip=""):
        """A chamfered box. `rows` is one row, or a dict with rows for its sides: front, back, left, right, top, bottom."""
        x, y, z = (s / 2 for s in size)
        m = turn or (lambda v: v)
        sides = {
            "front": ((0, 0, 1), (1, 0, 0), (0, 1, 0), size[0], size[1], z),
            "back": ((0, 0, -1), (-1, 0, 0), (0, 1, 0), size[0], size[1], z),
            "right": ((1, 0, 0), (0, 0, -1), (0, 1, 0), size[2], size[1], x),
            "left": ((-1, 0, 0), (0, 0, 1), (0, 1, 0), size[2], size[1], x),
            "top": ((0, 1, 0), (1, 0, 0), (0, 0, -1), size[0], size[2], y),
            "bottom": ((0, -1, 0), (1, 0, 0), (0, 0, 1), size[0], size[2], y),
        }
        b = min(bevel, x * 0.6, y * 0.6, z * 0.6)
        look = lambda side: rows if isinstance(rows, str) else rows.get(side, rows.get("all", "plain graphite"))
        for side, (out, right, up, wide, high, far) in sides.items():
            if side in skip:
                continue
            c = lambda s, t: add(middle, m(add(add(tuple(o * far for o in out), right, s * (wide / 2 - b)), up, t * (high / 2 - b))))
            long = wide < high * 0.75 and not look(side).startswith("plain")
            uv = self.row_uv(look(side), high if long else wide, wide if long else high, scale)
            uv = [uv[3], uv[0], uv[1], uv[2]] if long else uv
            self.face([c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)], uv, [m(out)] * 4)
        # Twelve chamfers and eight corners.
        edge = edge_of(rows if isinstance(rows, str) else rows.get("all", "plain graphite"))
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            h = (x, y, z)
            for sj in (-1, 1):
                for sk in (-1, 1):
                    p = lambda si, onj: add(middle, m(tuple({i: si * (h[i] - b), j: sj * (h[j] - (0 if onj else b)), k: sk * (h[k] - (b if onj else 0))}[q] for q in range(3))))
                    nj, nk = (m(tuple(s if q == w else 0 for q in range(3))) for w, s in ((j, sj), (k, sk)))
                    pts, ns = [p(-1, True), p(1, True), p(1, False), p(-1, False)], [nj, nj, nk, nk]
                    if sj * sk < 0:
                        pts, ns = pts[::-1], ns[::-1]
                    self.face(pts, self.row_uv(edge, size[i], 1.6), ns)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    pts = [(sx * x, sy * (y - b), sz * (z - b)), (sx * (x - b), sy * y, sz * (z - b)), (sx * (x - b), sy * (y - b), sz * z)]
                    ns = [(sx, 0, 0), (0, sy, 0), (0, 0, sz)]
                    if sx * sy * sz < 0:
                        pts, ns = pts[::-1], ns[::-1]
                    self.face([add(middle, m(q)) for q in pts], self.row_uv(edge, 1, 1)[:3], [m(q) for q in ns])

    def sweep(self, profile, start, along, long, side, up, rows, caps=True, u0=None):
        """Runs an outline along a line. `profile` holds points (s, t) on `side` and `up`, against the clock when seen from
        the end that `along` points to, and `rows` the row of each of its edges."""
        n = len(profile)
        at = lambda p, d: add(add(add(start, side, p[0]), up, p[1]), along, d)
        u0 = self.pick.random() if u0 is None else u0
        for i in range(n):
            j = (i + 1) % n
            if not rows[i]:
                continue
            a, b = profile[i], profile[j]
            uv = self.row_uv(rows[i], long, math.dist(a, b), 1.0, u0)
            if rows[i] in ("white", "graphite", "orange"):
                uv = [uv[1], uv[0], uv[3], uv[2]]  # These rows have lettering, which reads from the far end to the start.
            self.face([at(a, long), at(a, 0), at(b, 0), at(b, long)], [uv[1], uv[0], uv[3], uv[2]])
        if caps:
            low = [min(p[k] for p in profile) for k in (0, 1)]
            size = [max(p[k] for p in profile) - low[k] or 1 for k in (0, 1)]
            uv = self.row_uv("plain graphite", size[0], size[1])
            put = lambda p: (uv[0][0] + (uv[1][0] - uv[0][0]) * (p[0] - low[0]) / size[0], uv[0][1] + (uv[3][1] - uv[0][1]) * (p[1] - low[1]) / size[1])
            self.face([at(p, long) for p in profile], [put(p) for p in profile], [along] * n)
            self.face([at(p, 0) for p in reversed(profile)], [put(p) for p in reversed(profile)], [tuple(-c for c in along)] * n)

    def tube(self, points, r, row="plain white", sides=12, bends=5, collar=0.0, caps=True):
        """A pipe through the points, round at its bends. `collar` puts a flange on it every so many studs."""
        path = [points[0]]
        for a, b, c in zip(points, points[1:], points[2:]):
            q = min(r * 3, math.dist(a, b) * 0.45, math.dist(b, c) * 0.45)
            s, e = add(b, unit(add(a, b, -1)), q), add(b, unit(add(c, b, -1)), q)
            for k in range(bends + 1):
                t = k / bends
                path.append(tuple((1 - t) ** 2 * s[i] + 2 * t * (1 - t) * b[i] + t * t * e[i] for i in range(3)))
        path.append(points[-1])
        rings, far = [], 0.0
        side = None
        for i, p in enumerate(path):
            d = unit(add(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)], -1))
            if side is None:
                side = unit(cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)))
            side = unit(add(side, d, -sum(s * q for s, q in zip(side, d))))
            up = cross(d, side)
            rings.append(([add((0, 0, 0), add(tuple(c * math.cos(2 * math.pi * k / sides) for c in side), up, math.sin(2 * math.pi * k / sides))) for k in range(sides)], p, far))
            far += math.dist(p, path[i + 1]) if i + 1 < len(path) else 0
        a, b = ROWS[row]
        a, b = a + 5, b - 5
        for (n0, p0, d0), (n1, p1, d1) in zip(rings, rings[1:]):
            for k in range(sides):
                j = (k + 1) % sides
                v = [1 - (a + (b - a) * abs(2 * (q / sides) - 1)) / N for q in (k, k + 1)]
                u = [d * PX / N for d in (d0, d1)]
                self.face([add(p0, n0[j], r), add(p0, n0[k], r), add(p1, n1[k], r), add(p1, n1[j], r)], [(u[0], v[1]), (u[0], v[0]), (u[1], v[0]), (u[1], v[1])], [n0[j], n0[k], n1[k], n1[j]])
        if caps:
            for (n, p, _), out in ((rings[0], add(path[0], path[1], -1)), (rings[-1], add(path[-1], path[-2], -1))):
                self.face([add(p, q, r) for q in n], [self.row_uv("steel", 1, 1)[0]] * sides, [unit(out)] * sides)
        if collar:
            for p, q in zip(points, points[1:]):
                d, long = unit(add(q, p, -1)), math.dist(p, q)
                count = max(int(long // collar), 1)
                for k in range(count):
                    c = add(p, d, long * (k + 0.5) / count)
                    self.tube([add(c, d, -r * 0.35), add(c, d, r * 0.35)], r * 1.28, "steel", sides)

    def drum(self, a, b, r, row="plain orange", sides=28, cap="plain graphite", rim=0.06):
        """A round body with a chamfer at both ends and a face to look at."""
        d, long = unit(add(b, a, -1)), math.dist(a, b)
        side = unit(cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)))
        up = cross(d, side)
        way = [add(tuple(c * math.cos(2 * math.pi * k / sides) for c in side), up, math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        e = min(r * rim * 2, long * 0.3)
        steps = [(0, r - e), (e, r), (long - e, r), (long, r - e)]
        ring = lambda i: [add(add(a, d, steps[i][0]), w, steps[i][1]) for w in way]
        lean = [tuple(-c for c in d), None, None, d]
        for i, look in ((0, edge_of(row)), (1, row), (2, edge_of(row))):
            p, q = ring(i), ring(i + 1)
            uv = self.row_uv(look, 2 * math.pi * r, max(math.dist(steps[i], steps[i + 1]), 0.1))
            for k in range(sides):
                j = (k + 1) % sides
                u = [uv[0][0] + (uv[1][0] - uv[0][0]) * t / sides for t in (k, k + 1)]
                n = lambda w, w2: [lean[i] or way[w], lean[i] or way[w2]] if i == 0 else [way[w], way[w2]]
                m = lambda w, w2: [lean[i + 1] or way[w], lean[i + 1] or way[w2]]
                self.face([p[j], p[k], q[k], q[j]], [(u[1], uv[0][1]), (u[0], uv[0][1]), (u[0], uv[3][1]), (u[1], uv[3][1])], n(j, k) + m(k, j))
        uv = self.row_uv(cap, 2 * r, 2 * r)
        for i, sign in ((0, 1), (3, -1)):
            pts = ring(i)[::sign]
            put = [(uv[0][0] + (uv[1][0] - uv[0][0]) * (0.5 + 0.5 * math.cos(2 * math.pi * k / sides)), uv[0][1] + (uv[3][1] - uv[0][1]) * (0.5 + 0.5 * math.sin(2 * math.pi * k / sides))) for k in range(sides)]
            self.face(pts, put, [tuple(-c * sign for c in d)] * sides)

    def packed(self, x0, y0, wide, high, cells, thick=(3, 6), gap=0.8, z=0.0, cut=0.0):
        """Fills a stretch of wall with whole plates of the sheet, each with its own thickness."""
        row, width = [], 0.0
        while width < wide * 0.93:
            fit = [c for c in cells if width + high * c[2] / c[3] < wide * 1.16 and (not row or c != row[-1])]
            if not fit:
                break
            c = self.pick.choice(fit)
            row.append(c)
            width += high * c[2] / c[3]
        x = x0
        for c in row:
            w = high * c[2] / c[3] * wide / width
            self.plate(x + gap / 2, y0 + gap / 2, w - gap, high - gap, z, self.pick.uniform(*thick), cell=c, side="dark", bevel=0.9, cut=cut)
            x += w


# ---- pieces of a wall


def field_low(kind):
    """The bottom of a field, 0 to 126: a heavy plinth, and above it machinery that differs from field to field."""
    m = Mesh(f"WallLow{kind}")
    w = FIELD
    # A battered plinth: rubber foot, armor, a hazard lip and a bumper rail.
    m.sweep([(0, 0), (22, 0), (22, 7), (17, 12), (15, 34), (19, 38), (19, 43), (0, 43)], (w / 2, 0, 0), (-1, 0, 0), w, (0, 0, 1), (0, 1, 0), [None, "dark", "plain graphite", "graphite", "plain graphite", "hazard", "grate", None])
    for x in (-30, 0, 30):
        m.block((x, 23, 18), (15, 17, 5), {"front": "vent", "all": "plain graphite"}, 0.7)
    m.tube([(-w / 2, 12.5, 23), (w / 2, 12.5, 23)], 1.7, "plain orange", 10, collar=28)
    m.plate(-w / 2, 43, w, 83, 0, 2, face="cell", bevel=0.2, scale=2)
    if kind == "Shutter":
        # A parts hatch with a roller door and a lamp over it.
        for s in (-1, 1):
            m.block((s * 36, 78, 7), (9, 66, 11), {"front": "beam", "all": "plain graphite"}, 0.8)
        for k in range(7):
            m.plate(-31, 45.5 + k * 8.4, 62, 7.6, 2, 3.4, face="plain white", bevel=1.1)
        m.block((0, 109, 9), (82, 10, 15), {"front": "graphite", "bottom": "warm", "all": "plain graphite"}, 1)
        m.plate(-26, 106.5, 52, 5, 16.4, 0.6, face="hazard", bevel=0.2)
    elif kind == "Vents":
        for i, x in enumerate((-28.5, 0, 28.5)):
            m.drum((x, 80, 1), (x, 80, 10), 13.4, "plain white", 28, "dark")
            for k in range(5):
                q = math.pi * k / 5 + i
                m.slab((x, 80, 9.6), (math.cos(q), math.sin(q), 0), (-math.sin(q), math.cos(q), 0), 24, 2.6, 0.8, "plain graphite", bevel=0.2)
            m.drum((x, 80, 9), (x, 80, 13), 4, "plain graphite", 16, "steel")
        m.packed(-w / 2, 96, w, 22, GRAPHITE, (4, 6))
        m.packed(-w / 2, 45, w, 19, GRAPHITE, (4, 6))
    elif kind == "Pipes":
        for i, (r, row) in enumerate(((5.2, "plain white"), (3.2, "plain orange"), (3.2, "plain graphite"), (4.2, "plain white"))):
            x = -30 + i * 14 + (2 if i > 1 else 0)
            m.tube([(x, 44, 8), (x, 70 + i * 7, 8), (x + 13, 70 + i * 7, 8), (x + 13, 126, 8)], r, row, 14, collar=24)
        for y in (54, 114):
            m.block((0, y, 6), (82, 5, 8), {"front": "beam", "all": "plain graphite"}, 0.6)
        m.drum((-27, 100, 9), (-27, 100, 15), 7, "plain graphite", 20, "plain white")
        m.block((29, 58, 9), (18, 22, 12), {"front": "graphite", "all": "plain graphite"}, 0.8)
    else:
        # Pressure tanks in a cage.
        for x in (-28, 0, 28):
            m.drum((x, 47, 13), (x, 112, 13), 11, "white", 24, "plain white", 0.25)
            for y in (58, 100):
                m.drum((x, y, 13), (x, y + 3.4, 13), 11.8, "plain graphite", 24)
            m.tube([(x, 112, 13), (x, 119, 13), (x + 9, 119, 13)], 1.6, "steel", 10)
        for y in (52, 80, 107):
            m.block((0, y, 25.5), (84, 2.6, 2.6), "plain graphite", 0.5)
    return m


def field_mid(kind):
    """126 to 262: a tray of cables, a stretch of armor and the windows of a control room behind a walkway."""
    m = Mesh(f"WallMid{kind}")
    w = FIELD
    m.sweep([(0, 119), (13, 119), (15, 121), (15, 129), (13, 131), (0, 131)], (w / 2, 0, 0), (-1, 0, 0), w, (0, 0, 1), (0, 1, 0), ["dark", "steel", "pipes", "steel", "plain graphite", None])
    m.plate(-w / 2 + 4, 117, w - 8, 2.4, 3, 9, face="warm", bevel=0.2)
    m.plate(-w / 2, 131, w, 131, 0, 1.6, face="plain graphite", bevel=0.1)
    if kind == "A":
        m.packed(-w / 2, 133, w, 54, WHITE, (4, 7))
        m.packed(-w / 2, 187, w, 22, VENT[:1] + GRAPHITE, (3, 5))
    elif kind == "B":
        # Tall orange hatches between the armor, as on the walls of MechWarrior 5.
        m.packed(-w / 2, 133, 54, 76, WHITE, (4, 7))
        m.plate(14, 134, 28, 74, 0, 5, face="graphite", bevel=1.2)
        m.plate(18, 138, 20, 66, 5, 3, face="plain orange", bevel=1.6, cut=4)
        for y in (146, 158, 170, 182):
            m.plate(22, y, 12, 4, 8, 0.8, face="dark", bevel=0.2)
        m.plate(20, 194, 16, 5, 8, 0.8, face="hazard", bevel=0.2)
    else:
        # A tall alcove of cells with a brace across it, between two narrow plates.
        for s in (-1, 1):
            m.plate(s * 32 - 11, 133.5, 22, 75, 0, 7, cell=WHITE[1], bevel=1)
        for k in range(3):
            m.plate(-20.5, 134 + k * 25, 41, 24, 1.6, 1.6, face="cell", bevel=0.4, scale=2)
        q = math.atan2(66, 34)
        for s in (-1, 1):
            m.slab((0, 171, 3), (math.cos(q), s * math.sin(q), 0), (-s * math.sin(q), math.cos(q), 0), 74, 5, 4, "beam", bevel=0.7)
        m.drum((0, 171, 3), (0, 171, 9), 6.5, "plain graphite", 20, "plain white")
    # The control room: a deep frame, its sill and a railing in front. Its glass is a piece of its own.
    m.block((0, 212.5, 9), (w, 6, 18), {"front": "beam", "top": "grate", "bottom": "plain graphite", "all": "plain graphite"}, 0.6)
    m.block((0, 254, 8), (w, 13, 16), {"front": "graphite", "bottom": "warm", "all": "plain graphite"}, 1.2)
    for x in (-40.5, -13.5, 13.5, 40.5):
        m.block((x, 231.5, 5), (4, 33, 8), "plain graphite", 0.7)
    for y in (219, 222.4):
        m.tube([(-w / 2, y, 17), (w / 2, y, 17)], 0.45, "plain orange", 8)
    for k in range(8):
        m.tube([(-w / 2 + 3 + k * 11.4, 215, 17), (-w / 2 + 3 + k * 11.4, 222.4, 17)], 0.45, "plain orange", 6)
    return m


def field_glass():
    m = Mesh("WallGlass", "screens")
    m.quad((0, 231.5, 4), (1, 0, 0), (0, 1, 0), FIELD, 33, [(0, 0.27), (0.62, 0.27), (0.62, 0.495), (0, 0.495)])
    return m


def field_high(kind):
    """262 to 394: large armor for the painted signs, then dark cells and a round duct under the roof."""
    m = Mesh(f"WallHigh{kind}")
    w = FIELD
    m.plate(-w / 2, 262, w, 132, 0, 1.6, face="plain graphite", bevel=0.1)
    if kind == "Plain":
        for k in range(2):
            m.plate(-w / 2 + 0.6, 263 + k * 44, w - 1.2, 43, 0, 6, face="plain graphite", bevel=1.2, cut=5)
        for s in (-1, 1):
            m.block((s * 37, 307, 6), (6, 70, 3), "plain orange", 0.6)
    else:
        m.packed(-w / 2, 263, w, 50, WHITE, (4, 7))
        m.packed(-w / 2, 313, w, 38, GRAPHITE, (4, 7))
    m.plate(-w / 2, 352, w, 40, 1.6, 2, face="cell", bevel=0.4, scale=3)
    m.tube([(-w / 2, 372, 17), (w / 2, 372, 17)], 11, "plain white", 18, caps=False)
    for x in (-21.5, 21.5):
        m.drum((x - 2.4, 372, 17), (x + 2.4, 372, 17), 12.6, "plain orange", 24)
        m.block((x, 386, 9), (4, 16, 18), "plain graphite", 0.5)
    return m


def field_shade():
    """The soft shadows of a field: on the floor in front of it, under its ledges and beside its ribs."""
    m = Mesh("WallShade", "marks")
    x, y, w, h = MARKS["shade"]
    u0, u1, light, dark = (x + 4) / N, (x + w - 4) / N, 1 - (y + 2) / N, 1 - (y + h - 2) / N

    def fade(a, b, c, d):
        """Dark from a to b, clear at c and d, against the clock."""
        m.face([a, b, c, d], [(u0, dark), (u1, dark), (u1, light), (u0, light)])

    s = FIELD / 2
    out = s + RIB / 2
    fade((out, 0.12, 15), (-out, 0.12, 15), (-out, 0.12, 62), (out, 0.12, 62))
    fade((-s, 43, 2.6), (s, 43, 2.6), (s, 66, 2.6), (-s, 66, 2.6))
    for top, deep, z in ((119, 34, 2.6), (209.5, 30, 7.4), (356, 40, 7.4)):
        fade((s, top, z), (-s, top, z), (-s, top - deep, z), (s, top - deep, z))
    for y0, y1 in ((132, 209), (263, 352)):
        fade((-s, y1, 7.5), (-s, y0, 7.5), (-s + 16, y0, 7.5), (-s + 16, y1, 7.5))
        fade((s, y0, 7.5), (s, y1, 7.5), (s - 16, y1, 7.5), (s - 16, y0, 7.5))
    return m


def floor_piece(name, near, far, y, tint):
    """The floor of one bay between two distances from the arena. Its edges are those of the bay, so the floor of a hall has no gaps."""
    m = Mesh(name, "floor")
    m.tint = tint
    half = lambda z: (z + DOCK) * TURN
    # The picture is 128 studs wide.
    corners = [(-half(far), far), (half(far), far), (half(near), near), (-half(near), near)]
    m.face([(x, y, z) for x, z in corners], [(x / 128, -z / 128) for x, z in corners], [(0, 1, 0)] * 4)
    return m


def floor_ring(lines):
    """An eighth of the painted walkway around the turntable, or of its two white lines."""
    m = Mesh("FloorRing" if lines else "FloorWalk", "trim" if lines else "floor")
    steps = 8
    at = lambda r, k, y: (r * math.cos(math.pi / 4 * k / steps), y, r * math.sin(math.pi / 4 * k / steps))
    for near, far, y in ((246, 249, 0.16), (273, 277, 0.16)) if lines else ((248, 274, 0.13),):
        for k in range(steps):
            corners = [at(near, k, y), at(near, k + 1, y), at(far, k + 1, y), at(far, k, y)]
            uv = m.row_uv("plain white", far * math.pi / 4 / steps, far - near, u0=0.13 * k) if lines else [(p[0] / 128, -p[2] / 128) for p in corners]
            m.face(corners, uv, [(0, 1, 0)] * 4)
    if not lines:
        m.tint = WALK
    return m


def floor_line():
    """110 studs of the striped line along the edge of the lane."""
    m = Mesh("FloorLine")
    m.quad((0, 0.14, 0), (1, 0, 0), (0, 0, -1), PITCH, 6, m.row_uv("hazard", PITCH, 6, 1.0, 0.0))
    return m


def rib():
    """The upright between two fields. Its middle is a column of lamps, as on the walls of a star destroyer's hangar."""
    m = Mesh("WallRib")
    h = RIB / 2
    outline = [(-h, 0), (h, 0), (h, 18), (h - 4, 27), (5, 27), (5, 23), (-5, 23), (-5, 27), (-h + 4, 27), (-h, 18)]
    rows = [None, "beam", "plain graphite", "plain white", "dark", "dark", "dark", "plain white", "plain graphite", "beam"]
    m.sweep(outline, (0, 0, 0), (0, 1, 0), 394, (-1, 0, 0), (0, 0, 1), rows, caps=False)
    for y0, y1 in ((62, 112), (138, 206), (222, 250), (270, 340)):
        m.plate(-3.4, y0, 6.8, y1 - y0, 23, 2.4, face="cool", bevel=0.4)
    # A foot, collars where the tiers meet, and a bracket under the roof beam.
    m.block((0, 21, 14), (32, 42, 32), {"front": "graphite", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 2)
    m.plate(-13, 6, 26, 9, 30, 0.8, face="hazard", bevel=0.2)
    m.block((0, 48, 15), (28, 9, 32), "plain orange", 1.2)
    for y in (125, 213, 259):
        m.block((0, y, 14.5), (27, 11, 30), {"front": "beam", "all": "plain graphite"}, 1.2)
    m.sweep([(0, 344), (30, 344), (46, 380), (46, 394), (0, 394)], (10, 0, 0), (-1, 0, 0), 20, (0, 0, 1), (0, 1, 0), [None, "beam", "plain orange", "dark", None])
    return m


def pier_nose():
    """The front of a pier between two bays, 58 wide, seen from the whole lane: a light column and the number of the bay."""
    m = Mesh("PierNose")
    outline = [(-22, 0), (22, 0), (22, 8), (12, 20), (-12, 20), (-22, 8)]
    m.sweep(outline, (0, 56, 0), (0, 1, 0), 338, (-1, 0, 0), (0, 0, 1), [None, "beam", "white", "plain graphite", "white", "beam"], caps=True)
    for s in (-1, 1):
        for y0, y1 in ((72, 150), (214, 300), (306, 370)):
            m.plate(s * 7.5 - 1.6, y0, 3.2, y1 - y0, 20, 1.4, face="cool", bevel=0.3)
    m.plate(-19, 158, 38, 50, 14, 10, face="plain graphite", bevel=1.6, cut=5)
    m.plate(-15, 212, 30, 4, 20, 2, face="hazard", bevel=0.3)
    # The foot: a bumper that a mech may scrape along.
    m.block((0, 24, 0), (62, 48, 46), {"front": "graphite", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 4)
    m.plate(-29, 6, 58, 14, 23, 1.4, face="hazard", bevel=0.4)
    for s in (-1, 1):
        m.plate(s * 15 - 11, 24, 22, 20, 23, 1.6, face="vent", bevel=0.4)
    m.block((0, 52.4, 0), (60, 9, 42), {"front": "orange", "left": "orange", "right": "orange", "all": "plain orange"}, 1.6)
    return m


def pier_side():
    """The flank of the front pier, 66 wide: whole plates in three sizes and a column of light. 5 studs thick at most."""
    m = Mesh("PierSide")
    m.plate(-33, 48, 66, 346, 0, 1, face="plain graphite", bevel=0.2)
    # Its foot stands out as far as the solid one behind it, which is 14 studs here, and is as long.
    m.block((0, 28.4, 7.4), (74, 56.8, 14.8), {"top": "grate", "all": "plain graphite"}, 1.4)
    m.packed(-35, 19, 70, 26, GRAPHITE, (1.2, 2.2), z=14.8)
    m.plate(-35, 5, 70, 12, 14.8, 1.6, face="hazard", bevel=0.3)
    m.plate(-35, 47, 70, 7, 14.8, 1.8, face="orange", bevel=0.5)
    m.packed(-33, 60, 50, 46, WHITE, (3, 5))
    m.packed(-33, 106, 50, 30, GRAPHITE, (2, 4))
    m.packed(-33, 136, 50, 62, WHITE, (3, 5))
    m.packed(-33, 198, 50, 24, ORANGE, (3, 5))
    m.packed(-33, 222, 50, 58, WHITE, (3, 5))
    m.packed(-33, 280, 50, 30, GRAPHITE, (2, 4))
    m.packed(-33, 310, 50, 50, WHITE, (3, 5))
    m.plate(-33, 362, 66, 30, 0, 4, face="beam", bevel=1, scale=2)
    for y0, y1 in ((60, 134), (138, 220), (224, 306), (310, 360)):
        m.plate(20, y0, 10, y1 - y0, 0, 3, face="plain white", bevel=0.8)
        m.plate(23, y0 + 4, 4, y1 - y0 - 8, 3, 1, face="cool", bevel=0.3)
    return m


def shaft_panel():
    """A stretch of the way to the lift, 124 by 175. Never thicker than 3 studs, because the largest mech has 15 on each side."""
    m = Mesh("ShaftPanel")
    m.plate(-62, 0, 124, 175, 0, 0.8, face="plain graphite", bevel=0.2)
    m.plate(-61, 1, 122, 14, 0.8, 2, face="hazard", bevel=0.5)
    m.packed(-61, 16, 122, 44, GRAPHITE, (1.6, 2.8))
    m.packed(-61, 68, 122, 58, WHITE, (1.6, 2.8))
    m.packed(-61, 134, 122, 40, GRAPHITE, (1.6, 2.8))
    # The lamps end before the closed door, or they shine through beside it.
    for y in (61, 127):
        m.plate(-42, y, 84, 6, 0.8, 1.6, face="cool", bevel=0.4)
        for x in (-60, 43):
            m.plate(x, y, 17, 6, 0.8, 1, face="plain graphite", bevel=0.3)
    return m


def way_floor():
    """The floor between the hall and a practice arena. It lies just under the hall's, where the two meet."""
    m = Mesh("WayFloor", "floor")
    m.tint = LANE
    corners = [(-WIDE / 2, 466), (WIDE / 2, 466), (WIDE / 2, 290), (-WIDE / 2, 290)]
    m.face([(x, -0.03, z) for x, z in corners], [(x / 128, -z / 128) for x, z in corners], [(0, 1, 0)] * 4)
    return m


def way_ceiling():
    """The underside of the wall over a doorway to a practice arena, with two rows of lamps. It starts at z 0."""
    m = Mesh("WayCeiling")
    down = lambda x, z, wide, high, thick, **more: m.slab((x, HIGH, z), (1, 0, 0), (0, 0, 1), wide, high, thick, **more)
    for x in (-120, 0, 120):
        down(x, 80, 118, 158, 0.6, face="plain graphite", bevel=0.3)
        for z in (45, 115):
            down(x, z, 90, 6, 1.6, face="cool", bevel=0.4)
    return m


def riser():
    """A supply pipe from floor to roof, where the door walls of two bays meet."""
    m = Mesh("WallRiser")
    m.tube([(0, 0, 9), (0, 394, 9)], 9, "plain white", 16, caps=False)
    for y in (40, 124, 213, 260, 350):
        m.drum((0, y - 3, 9), (0, y + 3, 9), 10.6, "plain orange", 18)
    m.block((0, 10, 9), (28, 20, 28), {"front": "graphite", "all": "plain graphite"}, 2)
    return m


def roof_seam():
    """120 studs of the girder where the roofs of two bays meet. It runs along z and hides the wedge between them."""
    m = Mesh("RoofSeam")
    m.sweep([(-17, 0), (-13, -34), (-7, -40), (7, -40), (13, -34), (17, 0)], (0, 0, 60), (0, 0, -1), 120, (1, 0, 0), (0, 1, 0), ["beam", "plain graphite", "cool", "plain graphite", "beam", None], caps=False)
    for z in (-40, 0, 40):
        m.block((0, -20, z), (33, 44, 5), "plain graphite", 0.8)
    return m


def door_frame():
    """Half of the frame around the lift's door, from its opening at x 0 outwards. The other half is mirrored."""
    m = Mesh("DoorFrame")
    top = HIGH
    outline = [(0, 0), (0, 14), (8, 26), (26, 26), (36, 12), (36, 0)]
    m.sweep([(-p, q) for p, q in outline], (0, 0, 0), (0, 1, 0), top + 90, (-1, 0, 0), (0, 0, 1), ["hazard", "steel", "plain white", "beam", "graphite", None], caps=False)
    for k in range(5):
        m.plate(12, 66 + k * 58, 9, 44, 26, 1.6, face="cool" if k % 2 == 0 else "warm", bevel=0.4)
        m.block((17, 58 + k * 58, 25), (26, 8, 8), "plain orange", 1)
    m.block((26, 24, 12), (50, 48, 34), {"front": "orange", "left": "orange", "right": "orange", "all": "plain orange"}, 4)
    m.plate(4, 5, 44, 12, 29, 1, face="hazard", bevel=0.3)
    return m


def door_lintel():
    """Half of the lintel, with the housing of the door leaves. It is a piece of its own because it hangs over the mechs."""
    m = Mesh("DoorLintel")
    top, lap = HIGH, 1.6
    # The halves meet at -WIDE / 2. Each reaches over the middle by its chamfer, or a bright line shows between them.
    # The lip under it reaches back to the top leaf, or a dark slot shows over the closed door.
    m.block((-WIDE / 4 - 0.2, top + 0.9, 3.05), (WIDE / 2 + 0.4, 2, 9.9), {"front": "beam", "bottom": "plain graphite", "all": "plain graphite"}, 0.4)
    m.plate(-WIDE / 2 - lap, top + 2, 108 + lap, 34, 0, 18, face="plain graphite", bevel=lap)
    m.packed(-WIDE / 2 + 109, top + 2, WIDE / 2 - 109, 34, GRAPHITE, (13, 17))
    m.packed(-WIDE / 2, top + 58, WIDE / 2, 32, VENT[1:] + GRAPHITE, (5, 9))
    m.plate(-WIDE / 2 - lap, top + 37, WIDE / 2 + lap, 20, 0, 22, face="beam", bevel=lap, scale=2)
    for k in range(3):
        m.plate(-50 - k * 58, top + 44, 40, 5, 22, 1.2, face="warm", bevel=0.3)
    return m


def door_leaf(kind):
    """One of the four leaves, 360 by 87.5, in two versions. They slide behind each other, so nothing stands out more than 3 studs."""
    m = Mesh(f"DoorLeaf{kind}")
    # A stud higher than its share, so no light falls between two leaves.
    m.plate(-WIDE / 2, 0, WIDE, 88.5, 0, 0.6, face="dark", bevel=0.1)
    m.packed(-WIDE / 2, 13, WIDE, 60, WHITE[:1] + WHITE[2:], (2.4, 3), 1.2, cut=6)
    m.plate(-WIDE / 2, 0, WIDE, 13, 0, 2.6, face="hazard", bevel=0.8)
    m.plate(-WIDE / 2, 73, WIDE, 15.5, 0, 2.6, face="beam", bevel=0.8, scale=1.6)
    # Its other side, for whoever stands on the lift. Flat, because the next leaf slides past half a stud behind it.
    back = Mesh(m.name + "Back")
    back.plate(-WIDE / 2, 0, WIDE, 88.5, 0, 0.1, face="dark", bevel=0.02)
    back.plate(-WIDE / 2, 0, WIDE, 11, 0.1, 0.3, face="hazard", bevel=0.1)
    back.packed(-WIDE / 2, 12, WIDE, 62, GRAPHITE if kind == "A" else WHITE, (0.3, 0.32), 1.2, 0.1, cut=6)
    back.plate(-WIDE / 2, 75, WIDE, 13.5, 0.1, 0.3, face="beam", bevel=0.1, scale=1.6)
    m.take(back, {"at": (0, 0, 0), "turn": 180})
    return m


# ---- roof


def truss():
    """110 studs of a roof beam: two chords with a web of steel, 46 high. It starts at x 0."""
    m = Mesh("RoofTruss")
    for y, h in ((-3.5, 7), (-42, 8)):
        m.block((55, y, 0), (110, h, 16), {"front": "beam", "back": "beam", "bottom": "beam", "all": "plain graphite"}, 1, skip="leftright")
    for k in range(4):
        x = 13.75 + k * 27.5
        for s in (-1, 1):
            a, b = (x - s * 12, -38, 0), (x, -7, 0)
            d = unit(add(b, a, -1))
            m.slab(add(add(a, d, math.dist(a, b) / 2), (0, 0, 1), -2.5), d, cross((0, 0, 1), d), math.dist(a, b), 5, 5, "edge", "plain graphite", 0.6, back=True)
        m.block((x, -8, 0), (12, 8, 8), "plain graphite", 0.8)
    return m


def roof_panel(kind):
    """110 by 104 studs of roof between two beams. Light falls through every other one."""
    m = Mesh(f"Roof{kind}")
    down = lambda x, z, wide, high, thick, **more: m.slab((x, 0, z), (1, 0, 0), (0, 0, 1), wide, high, thick, **more)
    if kind == "Skylight":
        for z in (-46, 46):
            down(55, z, 109, 12, 9, face="graphite", bevel=1)
        for x in (6, 55, 104):
            down(x, 0, 10, 80, 9, face="plain graphite", bevel=1)
        for x in (30.5, 79.5):
            # Rows of daylight strips in a dark grid, not one white pane.
            down(x, 0, 38, 80, 1, face="plain graphite", bevel=0.2)
            for k in range(6):
                down(x, -33 + k * 13.2, 36, 6, 2.4, face="cool", bevel=0.3)
    else:
        for k in range(5):
            down(55, -41.6 + k * 20.8, 109, 17, 5, face="graphite" if k % 2 else "plain graphite" if k != 2 else "vent", bevel=1.4, scale=1.4)
        for s in (-1, 1):
            m.tube([(0, -13, s * 24), (110, -13, s * 24)], 6.5, "plain white" if s < 0 else "plain graphite", 12, collar=55, caps=False)
        m.block((55, -9, 0), (108, 6, 9), {"front": "pipes", "back": "pipes", "bottom": "pipes", "all": "plain graphite"}, 0.6)
    return m


def lamp_bank():
    """A bank of high bay lamps under a beam: a rack with six bowls."""
    m = Mesh("RoofLamps")
    m.block((0, 6, 0), (112, 4, 5), {"front": "beam", "back": "beam", "all": "plain graphite"}, 0.6)
    for k in range(6):
        x = -45 + k * 18
        m.block((x, 2, 0), (7, 7, 7), "plain graphite", 1.2, skip="top")
        m.drum((x, -1, 0), (x, -6, 0), 8, "plain orange", 12, "warm")
    return m


def spine():
    """110 studs of the spine under the roof, from z 0 on: a dark grid with panels of light, as over the runway of
    MechWarrior 5. It hangs above the highest mech (330) and below the roof beams (394)."""
    m = Mesh("RoofSpine")
    for s in (-1, 1):
        m.block((s * 23, 376, 55), (7, 26, 110), {"left": "beam", "right": "beam", "all": "plain graphite"}, 1.2, skip="frontback")
        m.block((s * 23, 362, 55), (12, 3, 110), {"bottom": "graphite", "all": "plain graphite"}, 0.8, skip="frontback")
        m.block((s * 30, 366.4, 55), (2, 3, 110), {"all": "steel"}, 0.4, skip="frontback")
        for k in range(3):
            # The brackets that the machines run past, in the colors of a warning.
            m.block((s * 31, 378, 18 + k * 37), (11, 8, 15), {"left": "hazard", "right": "hazard", "bottom": "hazard", "all": "plain graphite"}, 1.2)
    for k in range(6):
        z = 9.2 + k * 18.35
        m.block((0, 368, z + 7), (40, 5, 3), "plain graphite", 0.7)
        for x in (-11.5, 11.5):
            for t in (-3.4, 3.4):
                m.block((x, 366.6, z - 2 + t), (13, 1.6, 4.4), {"bottom": "cool", "all": "plain graphite"}, 0.3)
    m.tube([(0, 366, 0), (0, 366, 110)], 2.6, "plain graphite", 14, collar=36, caps=False)
    for z in (27.5, 82.5):
        m.block((0, 391.4, z), (36, 6, 10), "plain graphite", 0.8)
    return m


def roof_arm():
    """A robot arm that hangs from the spine and is folded away over the mechs: its carriage, a joint and the flat platform with
    the three-cornered windows. It works to +x, and nothing of it hangs lower than 338."""
    m = Mesh("RoofArm")
    m.tint = MACHINE
    m.block((38, 372, 0), (12, 22, 34), {"right": "orange", "bottom": "vent", "all": "plain orange"}, 2.4)
    for z in (-11, 11):
        m.drum((31, 366.4, z), (35, 366.4, z), 3.4, "steel", 18, "plain graphite")
    joint(m, (52, 366, 0), 13, 10)
    lean = turned(z=-58)
    m.block(add((52, 366, 0), lean((0, 17, 0))), (13, 30, 16), {"front": "orange", "back": "orange", "all": "plain orange"}, 2.2, lean)
    e = add((52, 366, 0), lean((0, 33, 0)))
    e = (e[0], 372, 0)
    joint(m, e, 11, 11)
    fall = turned(z=-168)
    m.block(add(e, fall((0, 9, 0))), (11, 15, 13), {"all": "plain orange"}, 2, fall)
    # The platform: two side boards with windows between their braces, a grating and a rail.
    x0, x1, y = e[0] - 4, e[0] + 66, 349
    m.block(((x0 + x1) / 2, y - 3, 0), (x1 - x0, 2.4, 34), {"bottom": "vent", "top": "grate", "all": "plain graphite"}, 0.5)
    for s in (-1, 1):
        z = s * 18
        for h in (y - 5, y + 8):
            m.block(((x0 + x1) / 2, h, z), (x1 - x0, 3.2, 3), {"front": "plain orange", "back": "plain orange", "all": "plain orange"}, 0.7)
        for k in range(5):
            a, b = x0 + 3 + k * 13.4, x0 + 3 + (k + 1) * 13.4
            up = k % 2 == 0
            m.tube([(a, y - 4 if up else y + 7, z), (b, y + 7 if up else y - 4, z)], 1.1, "plain orange", 8)
        for h in (y + 14, y + 19):
            m.tube([(x0 + 14, h, z), (x1, h, z)], 0.6, "plain graphite", 8)
        for k in range(5):
            m.block((x0 + 14 + k * (x1 - x0 - 14) / 4, y + 14, z), (1, 11, 1), "plain graphite", 0.2)
    m.block((x1, y + 1, 0), (3, 13, 39), {"right": "hazard", "all": "plain orange"}, 0.8)
    m.tube([(36, 382, 8), (54, 388, 10), (e[0], 386, 9), (e[0] + 8, 366, 9)], 1.4, "dark", 10)
    return m


# ---- floor


def trench():
    """110 studs of a cable trench: grating between two steel edges, almost level."""
    m = Mesh("FloorTrench")
    up = lambda x, z, wide, high, thick, **more: m.slab((x, 0, z), (1, 0, 0), (0, 0, -1), wide, high, thick, **more)
    up(0, 0, 110, 15, 0.12, face="grate", bevel=0.02, scale=1.9)
    for s in (-1, 1):
        up(0, s * 9.4, 110, 3.4, 0.22, face="steel", bevel=0.08)
        up(0, s * 13.6, 110, 4.6, 0.1, face="hazard", bevel=0.02)
    return m


def track():
    """110 studs of the lane's middle: two rails for the haulers in steel beds."""
    m = Mesh("FloorTrack")
    up = lambda x, z, wide, high, thick, **more: m.slab((x, 0, z), (1, 0, 0), (0, 0, -1), wide, high, thick, **more)
    for s in (-1, 1):
        up(0, s * 21, 110, 10, 0.1, face="dark", bevel=0.02)
        up(0, s * 21, 110, 2.4, 0.3, face="steel", bevel=0.1)
    return m


def runway(long):
    """The way from the dock to the door, 350 wide, from z 0 to `long`: white strips, dark plates, rails and a grating down the
    middle between two warning lines, as in MechWarrior 5."""
    m = Mesh(f"FloorRunway{long}")
    count = round(long / 46)
    each = long / count
    lay = lambda x, wide, high, face, gap=0.5, cut=count, **more: [
        m.slab((x, 0, (k + 0.5) * long / cut), (1, 0, 0), (0, 0, -1), wide, long / cut - gap, high, face=face, bevel=min(0.1, high / 3), **more) for k in range(cut)]
    lay(0, 339, 0.1, "dark", 0)
    lay(0, 31, 0.2, "grate", 0.4, scale=1.5)
    for s in (-1, 1):
        lay(s * 17.6, 3, 0.36, "steel", 0.2)
        lay(s * 27, 14.6, 0.26, "plain graphite")
        lay(s * 41, 12, 0.34, "plain white")
        lay(s * 50.4, 5, 0.42, "steel", 0.2)
        for x, wide in ((70, 33), (104.4, 33)):
            lay(s * x, wide, 0.26, "graphite", 0.9)
        lay(s * 88.2, 2.2, 0.34, "plain white", 0.2)
        lay(s * 142, 40, 0.36, "plain white", 1)
        # Lamps in the seams between the white plates.
        for k in range(count):
            m.slab((s * 164.6, 0, (k + 0.5) * each), (1, 0, 0), (0, 0, -1), 2, 12, 0.44, face="cool", bevel=0.1)
        for k in range(3):
            m.quad((s * 172.5, 0.2, (k + 0.5) * long / 3), (0, 0, -1), (-1, 0, 0), long / 3, 8, m.row_uv("hazard", long / 3, 8, 1.0, 0.0))
    return m


def floor_seam():
    """A steel plate on bolts, 12 by 36. It covers where two trenches or rails meet at an angle, or where one ends."""
    m = Mesh("FloorSeam")
    m.slab((0, 0, 0), (1, 0, 0), (0, 0, -1), 12, 36, 0.3, face="plain graphite", bevel=0.2)
    m.slab((0, 0.3, 0), (1, 0, 0), (0, 0, -1), 6, 30, 0.08, face="dark", bevel=0.05)
    for x in (-4.4, 4.4):
        for z in (-15, -5, 5, 15):
            m.drum((x, 0.2, z), (x, 0.6, z), 0.7, "steel", 8, "steel")
    return m


def stage_light():
    """An eighth of the ring of light around the turntable, sunk into the floor between two steel edges."""
    m = Mesh("StageLight")
    steps = 8
    ring = lambda r, k: (r * math.cos(math.pi / 4 * k / steps), r * math.sin(math.pi / 4 * k / steps))
    for near, far, y, row in ((236, 238, 0.5, "steel"), (238, 243, 0.4, "cool"), (243, 245, 0.5, "steel")):
        uv = m.row_uv(row, (far + near) / 2 * math.pi / 4 / steps, far - near, u0=0.1)
        for k in range(steps):
            (a, b), (c, d), (e, f), (g, h) = ring(near, k), ring(far, k), ring(far, k + 1), ring(near, k + 1)
            m.face([(a, y, b), (g, y, h), (e, y, f), (c, y, d)], [uv[0], uv[1], uv[2], uv[3]], [(0, 1, 0)] * 4)
    return m


def mark(name, wide):
    """A painted mark on a floor or a wall, `wide` studs across, flat on x and y."""
    x, y, w, h = MARKS[name]
    m = Mesh(f"Mark{name[0].upper()}{name[1:]}", "marks")
    m.quad((0, 0, 0), (1, 0, 0), (0, 1, 0), wide, wide * h / w, [((x + 2) / N, 1 - (y + h - 2) / N), ((x + w - 2) / N, 1 - (y + h - 2) / N), ((x + w - 2) / N, 1 - (y + 2) / N), ((x + 2) / N, 1 - (y + 2) / N)])
    return m


# ---- a practice arena


def range_field(kind):
    """107 studs of the wall around a practice arena, with a rib on its left. It has the tiers of a wall in the hall, but fewer and
    larger plates: only what is in the arena sees it, and mostly from far away."""
    m = Mesh(f"WallRange{kind}")
    x, w = 14 - RANGE / 2, RANGE - 14
    m.sweep([(0, 0), (22, 0), (22, 7), (17, 12), (15, 34), (19, 38), (19, 43), (0, 43)], (RANGE / 2, 0, 0), (-1, 0, 0), RANGE, (0, 0, 1), (0, 1, 0), [None, "dark", "plain graphite", "graphite", "plain graphite", "hazard", "grate", None], caps=False)
    m.plate(x, 43, w, 345, 0, 1.6, face="plain graphite", bevel=0.1)
    m.packed(x, 45, w, 72, GRAPHITE, (4, 7))
    m.sweep([(0, 119), (13, 119), (15, 121), (15, 129), (13, 131), (0, 131)], (RANGE / 2, 0, 0), (-1, 0, 0), w, (0, 0, 1), (0, 1, 0), ["dark", "steel", "pipes", "steel", "plain graphite", None], caps=False)
    m.plate(x + 4, 117, w - 8, 2.4, 3, 9, face="warm", bevel=0.2)
    if kind == "A":
        m.packed(x, 133, w, 92, WHITE, (5, 8))
    elif kind == "B":
        m.packed(x, 133, w - 34, 92, WHITE, (5, 8))
        m.plate(x + w - 32, 134, 30, 90, 0, 5, face="graphite", bevel=1.2)
        m.plate(x + w - 27, 140, 20, 78, 5, 3, face="plain orange", bevel=1.6, cut=4)
    else:
        for k in range(2):
            m.plate(x + 1, 134 + k * 46, w - 2, 44, 1.6, 1.6, face="cell", bevel=0.4, scale=2)
        q = math.atan2(80, w - 16)
        for s in (-1, 1):
            m.slab((x + w / 2, 179, 3), (math.cos(q), s * math.sin(q), 0), (-s * math.sin(q), math.cos(q), 0), 104, 6, 4, "beam", bevel=0.7)
        m.drum((x + w / 2, 179, 3), (x + w / 2, 179, 9), 8, "plain graphite", 20, "plain white")
    m.packed(x, 227, w, 28, VENT[:1] + GRAPHITE, (3, 5))
    m.packed(x, 257, w, 84, WHITE, (5, 8))
    m.plate(x, 343, w, 42, 1.6, 2, face="cell", bevel=0.4, scale=3)
    m.tube([(x, 364, 15), (RANGE / 2, 364, 15)], 9, "plain white", 14, caps=False)
    # The top of the wall leans over the arena, with a strip of light under it.
    m.sweep([(0, 387), (18, 387), (26, 396), (26, 424), (14, 440), (0, 440)], (RANGE / 2, 0, 0), (-1, 0, 0), RANGE, (0, 0, 1), (0, 1, 0), ["dark", "warm", "beam", "plain graphite", "grate", None], caps=False)
    m.sweep([(-7, 0), (7, 0), (7, 20), (3, 26), (-3, 26), (-7, 20)], (7 - RANGE / 2, 43, 0), (0, 1, 0), 345, (-1, 0, 0), (0, 0, 1), [None, "beam", "plain white", "cool", "plain white", "beam"], caps=False)
    m.block((7 - RANGE / 2, 125, 14), (18, 14, 30), "plain orange", 1.2)
    m.block((7 - RANGE / 2, 241, 14), (18, 14, 30), {"front": "beam", "all": "plain graphite"}, 1.2)
    return m


def range_corner():
    """The tower in a corner of a practice arena, with a rack of floodlights. Its front looks at the middle of the arena."""
    m = Mesh("WallRangeCorner")
    m.sweep([(-58, -42), (58, -42), (24, 26), (-24, 26)], (0, 0, 0), (0, 1, 0), 452, (-1, 0, 0), (0, 0, 1), [None, "graphite", "plain white", "graphite"])
    m.block((0, 22, 16), (64, 44, 36), {"front": "graphite", "all": "plain graphite"}, 3)
    m.plate(-26, 8, 52, 12, 34, 1, face="hazard", bevel=0.3)
    for y in (125, 241, 394):
        m.block((0, y, 14), (62, 14, 34), "plain orange" if y == 125 else {"front": "beam", "all": "plain graphite"}, 1.6)
    for y in (60, 146, 262):
        m.plate(-5, y, 10, 86, 26, 1.6, face="cool", bevel=0.4)
    # The rack leans down to the floor.
    q = math.radians(28)
    tilt = lambda v: (v[0], v[1] * math.cos(q) - v[2] * math.sin(q), v[1] * math.sin(q) + v[2] * math.cos(q))
    at = lambda x, y, z: add((0, 484, 20), tilt((x, y, z)))
    m.block(at(0, 0, 0), (150, 56, 8), {"front": "beam", "back": "graphite", "all": "plain graphite"}, 1.4, tilt)
    for x in (-54, -18, 18, 54):
        for y in (-13, 13):
            m.drum(at(x, y, 4), at(x, y, 11), 11, "plain orange", 14, "warm")
    for s in (-1, 1):
        m.tube([(s * 20, 446, 0), at(s * 20, 0, -4)], 3, "plain graphite", 10)
    return m


def range_target():
    """A round target for the far wall of a practice arena, 150 studs wide, on a frame."""
    m = Mesh("WallRangeTarget")
    for s in (-1, 1):
        m.block((s * 50, 200, 30), (12, 330, 10), {"front": "beam", "left": "beam", "right": "beam", "all": "plain graphite"}, 1)
    for y in (90, 310):
        m.block((0, y, 32), (130, 12, 8), {"front": "beam", "all": "plain graphite"}, 1)
    for k, (r, row) in enumerate(((78, "graphite"), (72, "white"), (54, "orange"), (38, "white"), (20, "orange"))):
        m.drum((0, 200, 36 + 2 * k), (0, 200, 39 + 2 * k), r, "plain graphite", 40, f"plain {row}")
    return m


def range_cover(name, wide, high, deep):
    """What a mech can hide behind: plates and a cap around the solid block of giant_practice.luau."""
    m = Mesh(f"WallRange{name}")
    for turn, long, far in ((0, wide, deep / 2), (90, deep, wide / 2), (180, wide, deep / 2), (270, deep, wide / 2)):
        side = Mesh(f"{name}{turn}")
        side.plate(-long / 2, 0, long, 16, 0, 4.4, face="hazard", bevel=0.8)
        side.packed(-long / 2, 17, long, high * 0.36, GRAPHITE, (2.4, 4))
        side.plate(-long / 2 + 2, high * 0.36 + 18.5, long - 4, 4, 0, 1.4, face="warm", bevel=0.3)
        side.packed(-long / 2, high * 0.36 + 24, long, high * 0.64 - 34, WHITE, (2.4, 4))
        q = math.radians(turn)
        m.take(side, {"at": (math.sin(q) * far, 0, math.cos(q) * far), "turn": turn})
    m.block((0, high - 3, 0), (wide + 12, 12, deep + 12), {"top": "grate", "bottom": "plain graphite", "all": "beam"}, 1.6)
    for x in (-1, 1):
        for z in (-1, 1):
            m.block((x * wide / 2, high / 2, z * deep / 2), (9, high - 12, 9), "plain orange", 1.4, skip="topbottom")
    return m


def range_floor():
    m = Mesh("FloorRange", "floor")
    m.tint = RANGE_FLOOR
    corners = [(-ACROSS, FAR), (ACROSS, FAR), (ACROSS, NEAR), (-ACROSS, NEAR)]
    m.face([(x, 0, z) for x, z in corners], [(x / 128, -z / 128) for x, z in corners], [(0, 1, 0)] * 4)
    return m


# ---- what stands around


def turned(x=0.0, y=0.0, z=0.0):
    """Turns a vector around x, then z, then y, in degrees."""
    ax, ay, az = (math.radians(q) for q in (x, y, z))

    def go(v):
        a, b, c = v
        b, c = b * math.cos(ax) - c * math.sin(ax), b * math.sin(ax) + c * math.cos(ax)
        a, b = a * math.cos(az) - b * math.sin(az), a * math.sin(az) + b * math.cos(az)
        return (a * math.cos(ay) + c * math.sin(ay), b, -a * math.sin(ay) + c * math.cos(ay))

    return go


def joint(m, middle, half, r):
    """A joint of a service arm: a round body, on both ends a ring of bolts around a bearing."""
    a, b = add(middle, (-half, 0, 0)), add(middle, (half, 0, 0))
    m.drum(a, b, r, "plain graphite", 28, "plain orange")
    for end, s in ((a, -1), (b, 1)):
        m.drum(end, add(end, (s * 0.9, 0, 0)), r * 0.72, "steel", 24, "plain graphite")
        m.drum(add(end, (s * 0.8, 0, 0)), add(end, (s * 2.2, 0, 0)), r * 0.34, "steel", 16, "steel")
        for k in range(8):
            q = k * math.pi / 4
            p = add(end, (0, r * 0.54 * math.cos(q), r * 0.54 * math.sin(q)))
            m.drum(add(p, (s * 0.8, 0, 0)), add(p, (s * 1.7, 0, 0)), r * 0.075, "steel", 6, "steel")


def robot_arm():
    """A service arm on a cart, as high as a small mech, with a welding head. It reaches to -z."""
    m = Mesh("PropArm")
    m.tint = MACHINE
    m.block((0, 8.4, 0), (42, 10, 44), {"front": "white", "back": "white", "left": "white", "right": "white", "all": "plain white"}, 4)
    m.block((0, 3.4, 0), (36, 3, 46), {"all": "hazard", "top": "plain graphite", "bottom": "dark"}, 0.8)
    for s in (-1, 1):
        # It drives to the mech on wheels, and stands on its four jacks while it works.
        for z in (-13, 13):
            m.drum((s * 15, 4.6, z), (s * 23.4, 4.6, z), 4.6, "dark", 24, "steel")
            m.block((s * 21, 11.4, z), (6, 3, 12), "plain white", 1)
        for z in (-22, 22):
            m.block((s * 12, 6, z + math.copysign(3, z)), (6, 8, 5), "plain graphite", 0.8)
            m.drum((s * 12, 0.2, z + math.copysign(3, z)), (s * 12, 5, z + math.copysign(3, z)), 2, "steel", 14, "dark")
        m.block((s * 12, 9.6, -21.8), (5, 2.6, 1.4), {"back": "warm", "all": "plain graphite"}, 0.3)
    m.drum((0, 10, 0), (0, 20, 0), 17, "plain graphite", 32)
    m.drum((0, 20, 0), (0, 31, 0), 14, "orange", 32, "plain orange")
    for s in (-1, 1):
        m.block((s * 11, 40, 0), (7, 30, 20), {"left": "orange", "right": "orange", "all": "plain orange"}, 2)
    joint(m, (0, 48, 0), 17, 9)
    # Upper arm, leaning back, with its piston and hoses.
    lean = turned(x=14)
    c = add((0, 48, 0), lean((0, 34, 0)))
    m.block(c, (13, 62, 17), {"left": "orange", "right": "orange", "front": "plain orange", "back": "plain orange", "all": "plain orange"}, 2.6, lean)
    for s in (-1, 1):
        m.block(add((0, 48, 0), lean((s * 7.4, 34, 0))), (2, 40, 9), {"left": "vent", "right": "vent", "all": "plain graphite"}, 0.6, lean)
    e = add((0, 48, 0), lean((0, 70, 0)))
    joint(m, e, 13, 9.5)
    m.tube([add((0, 48, 0), lean((9.6, 4, 9))), add((0, 48, 0), lean((9.6, 36, 11))), add((0, 48, 0), lean((9.6, 60, 8)))], 2.1, "plain white", 12, collar=30)
    m.tube([(-9, 22, 13), (-10, 46, 17), add(e, (-10, -20, 14)), add(e, (-10, 6, 11)), add(e, (-5, 8, -14))], 1.5, "dark", 10)
    # Forearm, reaching forward and down.
    reach = turned(x=-14)
    c = add(e, reach((0, 0, -34)))
    m.block(c, (12, 13, 64), {"left": "orange", "right": "orange", "all": "plain orange"}, 2.4, reach)
    m.block(add(e, reach((0, 0, 12))), (14, 15, 16), {"all": "graphite"}, 2, reach)
    h = add(e, reach((0, 0, -68)))
    joint(m, h, 8.5, 6.6)
    drop = turned(x=-38)
    m.block(add(h, drop((0, 0, -9))), (9, 9, 12), {"all": "plain white"}, 1.4, drop)
    m.drum(add(h, drop((0, 0, -15))), add(h, drop((0, 0, -23))), 3.2, "steel", 18, "warm")
    return m


def reach_arm():
    """A smaller service arm that hangs on a gantry, folded so that it stays within 34 studs of it. It is bolted to a post
    behind it, looks along -z and works to its left."""
    m = Mesh("PropReach")
    m.tint = MACHINE
    m.block((0, 0, 3), (13, 22, 6), {"all": "graphite"}, 1.6)
    for x in (-4.6, 4.6):
        for y in (-8.6, 8.6):
            m.drum((x, y, 0.4), (x, y, -1.2), 1.1, "steel", 8, "steel")
    m.block((0, 0, -4), (9, 13, 10), {"left": "orange", "right": "orange", "all": "plain orange"}, 1.6)
    joint(m, (0, 0, -12), 8, 6)
    lean = turned(z=52)
    c = add((0, 0, -12), lean((0, 22, 0)))
    m.block(c, (10, 40, 9), {"left": "orange", "right": "orange", "all": "plain orange"}, 1.8, lean)
    for s in (-1, 1):
        m.block(add((0, 0, -12), lean((0, 22, s * 5))), (5, 26, 1.4), {"front": "vent", "back": "vent", "all": "plain graphite"}, 0.4, lean)
    e = add((0, 0, -12), lean((0, 44, 0)))
    m.drum(add(e, (0, 0, -7.4)), add(e, (0, 0, 7.4)), 6, "plain graphite", 24, "plain orange")
    for s in (-1, 1):
        m.drum(add(e, (0, 0, s * 7.2)), add(e, (0, 0, s * 8.6)), 2.4, "steel", 14, "steel")
    fall = turned(z=158)
    m.block(add(e, fall((0, 17, 0))), (7.4, 30, 7.4), {"all": "orange"}, 1.4, fall)
    h = add(e, fall((0, 36, 0)))
    m.drum(add(h, (0, 0, -5)), add(h, (0, 0, 5)), 4.4, "plain graphite", 20, "plain orange")
    tool = turned(x=-24, z=176)
    m.block(add(h, tool((0, 7, 0))), (5.4, 9, 5.4), {"all": "plain white"}, 0.9, tool)
    m.drum(add(h, tool((0, 11, 0))), add(h, tool((0, 17, 0))), 2, "steel", 14, "warm")
    m.tube([(6, 6, -4), add(c, (8, 4, -6)), add(e, (6, 9, -6)), add(e, (10, -12, -8)), add(h, (4, 4, -6))], 1.1, "dark", 8)
    return m


# ---- the lift, after the open towers of white steel beside the mechs of MechWarrior 5. docs/maps/hangar-look.md

POST, NODES = 18, (20, 86, 152, 218, 284)  # where the posts of a tower stand, and the heights of its joints


def tower(m, top, deep=POST, closed=(-1, 1), foot=True):
    """Four white posts with dark joints. The sides in `closed` get beams and braces, the way along z stays open."""
    corners = [(sx, sz) for sx in (-1, 1) for sz in (-1, 1)]
    levels = [y for y in NODES if y < top - 30] + [top - 6]
    for sx, sz in corners:
        x, z = sx * POST, sz * deep
        for a, b in zip([0] + levels, levels):
            m.block((x, (a + b) / 2, z), (6.4, b - a, 6.4), "white" if a else "plain white", 1.2, skip="top")
            # A dark channel with bolts on the outside, so the post doesn't look like a stick.
            m.block((x + sx * 3.2, (a + b) / 2, z), (0.9, b - a - 14, 2.4), {"left": "beam", "right": "beam", "all": "plain graphite"}, 0.2)
        for y in levels:
            m.block((x, y, z), (9.4, 11, 9.4), {"all": "plain graphite", "left": "graphite", "right": "graphite"}, 2.2)
            for t in (-3, 3):
                m.drum((x + sx * 4.4, y + t, z), (x + sx * 5.4, y + t, z), 1, "steel", 8, "steel")
        if foot:
            m.block((x + sx * 0.6, 3.4, z + sz * 0.6), (12, 6.8, 12), {"all": "hazard", "top": "plain graphite"}, 2)
            m.block((x + sx * 0.6, 7.8, z + sz * 0.6), (10, 2.4, 10), "plain graphite", 0.9)
    for s in closed:
        for i, y in enumerate(levels):
            if y > 30:
                m.block((s * POST, y, 0), (4.4, 6.4, deep * 2 - 8), {"left": "plain white", "right": "plain white", "all": "plain white"}, 0.9)
            if i + 1 < len(levels):
                rise, run = levels[i + 1] - y - 11, deep * 2 - 9
                long, lean = math.hypot(rise, run), math.degrees(math.atan2(run, rise))
                for k, tilt in enumerate((lean, -lean)):
                    m.block((s * (POST + (0.9 if k else -0.9)), (y + levels[i + 1]) / 2, 0), (1.4, long, 3), "plain graphite", 0.3, turned(x=tilt))
    # The top closes the frame on all four sides.
    for s in (-1, 1):
        m.block((0, top - 4, s * deep), (POST * 2 - 8, 6, 4.4), {"front": "plain white", "back": "plain white", "all": "plain white"}, 0.9)
    return levels


def lift_tower():
    """What stands still of the pilot's lift: 44 by 44 and 352 high. The middle of its floor is the origin and -z points at the
    middle of the dock. Both ways along z are open to the top for the arm, both sides are open for the pilot up to 16 high."""
    m = Mesh("LiftTower")
    tower(m, 352)
    for sx in (-1, 1):
        for sz in (-1, 1):
            # The rail that the carriage climbs, with its rack.
            m.block((sx * 13.8, 174, sz * 15.4), (1.6, 338, 2.6), {"all": "steel"}, 0.3)
            m.block((sx * 12.9, 174, sz * 15.4), (0.6, 338, 1), "dark", 0.1)
            m.tube([(sx * 11.6, 5, sz * 17.6), (sx * 11.6, 344, sz * 17.6)], 0.45, "dark", 6)
            m.block((sx * 21.8, 12.6, sz * 21.8), (3.4, 2.6, 3.4), {"all": "warm", "top": "plain graphite"}, 0.4)
        m.block((sx * 10, 348.4, 0), (12, 6, 30), {"left": "graphite", "right": "graphite", "all": "plain graphite"}, 1)
        m.drum((sx * 4, 348, -9), (sx * 16, 348, -9), 3.6, "pipes", 22, "plain orange")
        m.drum((sx * 4, 348, 9), (sx * 16, 348, 9), 3.6, "pipes", 22, "plain orange")
        # Columns of light up the corners that face the dock, in lengths between the joints.
        for a, b in zip(NODES, NODES[1:] + (346,)):
            m.block((sx * POST, (a + b) / 2, -POST - 3.5), (2.2, b - a - 22, 1), {"back": "cool", "all": "plain graphite"}, 0.2)
    # The floor under the platform: a shallow bed with a hazard edge.
    up = lambda x, z, wide, high, thick, **more: m.slab((x, 0, z), (1, 0, 0), (0, 0, -1), wide, high, thick, **more)
    up(0, 0, 26, 26, 0.12, face="hazard", bevel=0.02)
    up(0, 0, 21, 21, 0.16, face="dark", bevel=0.02)
    return m


def lattice(m, x, low, high, near, far, row, stick=0.55, step=9.0):
    """One side of a truss: two chords along z and a zigzag between them."""
    for y in (low, high):
        m.block((x, y, (near + far) / 2), (1.3, 1.3, far - near), {"left": "plain " + row, "right": "plain " + row, "all": "plain " + row}, 0.25)
    count = max(2, round((far - near) / step))
    each = (far - near) / count
    for k in range(count):
        a, b = near + k * each, near + (k + 1) * each
        up, down = (low + 0.5, high - 0.5) if k % 2 == 0 else (high - 0.5, low + 0.5)
        m.tube([(x, up, a + 0.4), (x, down, b - 0.4)], stick, "plain " + row, 6)


def lift_carriage():
    """What climbs the tower: two cheeks with rollers on the rails, and the drive over the arm. Nothing of it hangs lower than
    11 above the platform's floor, so people walk under it."""
    m = Mesh("LiftCarriage")
    m.tint = MACHINE
    for s in (-1, 1):
        m.block((s * 10, 18.4, 0), (4.4, 12, 27), {"left": "orange", "right": "orange", "bottom": "plain graphite", "all": "plain orange"}, 1.4)
        m.block((s * 7.4, 18.4, 0), (1.4, 3, 24), "steel", 0.3)
        for t in (-1, 1):
            m.block((s * 12, 18.4, t * 14.4), (3, 13.6, 5), "plain graphite", 0.7)
            for y in (13.4, 23.4):
                m.drum((s * 12.2, y, t * 12.6), (s * 14.8, y, t * 12.6), 1.5, "steel", 16, "dark")
    for t in (-1, 1):
        m.block((0, 23.6, t * 9.5), (20, 3.2, 5), {"front": "hazard", "back": "hazard", "all": "plain graphite"}, 0.6)
    m.drum((-6.4, 23.4, 0), (6.4, 23.4, 0), 2.2, "plain graphite", 20, "plain orange")
    m.block((0, 21.8, 0), (9, 0.8, 9), {"bottom": "warm", "all": "plain graphite"}, 0.2)
    return m


def lift_arm():
    """The outer truss of the arm, from z -20 to 100. It is open below, for the posts that the platform hangs from."""
    m = Mesh("LiftArm")
    m.tint = MACHINE
    for s in (-1, 1):
        lattice(m, s * 5.8, 14.7, 19.3, -19, 99, "orange")
        m.block((s * 5.8, 17, -18.6), (2.4, 6, 2.6), "plain graphite", 0.5)
        m.block((s * 4.7, 15.4, 40), (0.8, 0.7, 116), "steel", 0.15)
    for k in range(14):
        m.block((0, 19.5, -18 + k * 9), (11.6, 0.9, 1.1), "plain orange", 0.2)
    m.block((0, 17, 98.6), (13, 6, 2.6), {"front": "hazard", "back": "hazard", "all": "plain graphite"}, 0.6)
    # The chain that carries the platform's cables.
    m.block((8, 18.6, 40), (2, 1.4, 112), {"all": "cell"}, 0.2)
    return m


def lift_platform():
    """The pilot's platform, 18 by 18 with its top at 1.2, and the inner truss it hangs from, from z -9 to 100. Its +x side is open:
    that is where the pilot steps on."""
    m = Mesh("LiftPlatform")
    m.tint = MACHINE
    m.block((0, 0.7, 0), (18, 1, 18), {"bottom": "vent", "all": "plain graphite"}, 0.15, scale=0.55)
    # Four narrow gratings instead of one wide one, so they stay sharp under the pilot's feet.
    for k in range(4):
        m.quad((0, 1.21, -6.6 + 4.4 * k), (1, 0, 0), (0, 0, -1), 17.6, 4.4, m.row_uv("grate", 17.6, 4.4, 0.3, 0.0))
    # Side boards with three-cornered windows, as on a crane.
    for z, along in ((-9.1, 0), (9.1, 180)):
        go = turned(y=along)
        m.block(go((0, 1.5, -9.1)), (18.8, 2.8, 0.6), {"front": "hazard", "back": "hazard", "all": "plain orange"}, 0.2, go, 0.6)
    m.block((-9.1, 1.5, 0), (0.6, 2.8, 17.6), {"left": "hazard", "right": "hazard", "all": "plain orange"}, 0.2, None, 0.6)
    m.block((9.1, 0.7, 0), (0.5, 1, 18), "plain orange", 0.15)
    # At the hip of a pilot, who is 5 studs tall. The solid part behind it is higher, so nobody falls off.
    rail = lambda a, b: [m.tube([(a[0], y, a[1]), (b[0], y, b[1])], r, row, 8) for y, r, row in ((4.5, 0.24, "plain orange"), (3.6, 0.12, "steel"))]
    corners = [(8.8, -8.8), (-8.8, -8.8), (-8.8, 8.8), (8.8, 8.8)]
    for a, b in zip(corners, corners[1:]):
        rail(a, b)
        for k in range(4):
            x, z = a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4
            m.block((x, 2.9, z), (0.45, 3.2, 0.45), "plain orange", 0.08)
    m.block((8.8, 2.9, 8.8), (0.45, 3.2, 0.45), "plain orange", 0.08)
    # The panel with the two buttons, and floodlights for the mech.
    tip = turned(x=-28)
    m.block((-6.2, 2.7, -7.6), (2.2, 3, 1.2), "plain graphite", 0.2)
    m.block((-6.2, 4.5, -7.3), (3.4, 0.4, 2.2), {"top": "cool", "all": "plain graphite"}, 0.1, tip)
    for s in (-1, 1):
        m.block((s * 7.4, 3.6, -9.6), (2.4, 1.3, 1), {"back": "warm", "all": "plain graphite"}, 0.2)
        # The two posts it hangs from stand at its corners, so they don't hide the pilot from their own camera, which is about 12
        # studs behind them and 4 above. The beam between them passes under the drive when the arm is in.
        m.block((s * 8.4, 6.4, 7.9), (0.9, 11, 1.2), "plain white", 0.2)
        m.block((s * 8.4, 1.9, 7.9), (1.4, 2.2, 1.8), "plain graphite", 0.3)
        m.block((s * 3, 14, 7.8), (1.2, 4.2, 1.4), "plain white", 0.2)
        lattice(m, s * 3, 15.7, 18.3, -8.4, 99, "white", 0.4, 7)
    m.block((0, 11.7, 7.8), (17.7, 0.9, 1.5), "plain orange", 0.2)
    for k in range(13):
        m.block((0, 18.4, -7 + k * 8.6), (6, 0.7, 0.9), "plain white", 0.15)
    m.block((0, 17, -8.6), (7.6, 4, 1.4), "plain graphite", 0.4)
    return m


def lift():
    """The four pieces of the lift. They belong to the dock: dock.py lists them in dock_meshes.luau and dock.luau places them."""
    return [lift_tower(), lift_carriage(), lift_arm(), lift_platform()]


def gantry():
    """A service gantry of the same white steel, 300 high, with machinery in its foot. Its arms are pieces of their own."""
    m = Mesh("PropGantry")
    levels = tower(m, 300, 24, foot=False)
    m.block((0, 10, 0), (46, 20, 58), {"left": "graphite", "right": "graphite", "front": "vent", "back": "vent", "all": "plain graphite"}, 2)
    m.block((0, 1.6, 0), (50, 3.2, 62), {"all": "hazard", "top": "plain graphite"}, 0.8)
    for s in (-1, 1):
        m.block((s * 23.2, 11, 13), (1.2, 12, 20), {"left": "white", "right": "white", "all": "plain white"}, 0.4)
        m.block((s * 23.2, 11, -13), (1.2, 12, 20), {"left": "vent", "right": "vent", "all": "plain graphite"}, 0.4)
        for y in levels[1:-1]:
            m.block((0, y, s * 24), (POST * 2 - 8, 5, 4), "plain white", 0.9)
        # Columns of light on the corners that face the way out.
        for a, b in zip(levels, levels[1:]):
            m.block((s * POST, (a + b) / 2, -27.6), (2.2, b - a - 22, 1), {"back": "cool", "all": "plain graphite"}, 0.2)
    # Tanks and pipes inside.
    for k, (x, z, r, top, row) in enumerate(((-8, -10, 7, 74, "white"), (8, -8, 6, 62, "graphite"), (0, 11, 8, 80, "white"))):
        m.drum((x, 20, z), (x, top, z), r, row, 26, "plain white", 0.25)
        m.drum((x, 30, z), (x, 32, z), r + 0.6, "plain graphite", 26)
        m.tube([(x, top, z), (x, top + 14 + k * 5, z), (x, 292, z)], 1.6, "pipes", 12, collar=44)
    for y in (118, 182, 250):
        m.block((0, y, 6), (20, 16, 16), {"front": "vent", "back": "cell", "left": "graphite", "right": "graphite", "all": "plain graphite"}, 1.4)
    m.block((0, 303, 0), (44, 5, 56), {"left": "beam", "right": "beam", "front": "beam", "back": "beam", "all": "plain graphite"}, 1)
    return m


def hauler():
    """A tracked tug with a crane mast, 46 long: the biggest thing people here drive. It looks along -z."""
    m = Mesh("PropHauler")
    m.tint = MACHINE
    for s in (-1, 1):
        for z in (-15, 0, 15):
            m.drum((s * 9, 4.6, z), (s * 15, 4.6, z), 4.6, "dark", 24, "plain graphite")
            m.drum((s * 14.6, 4.6, z), (s * 15.6, 4.6, z), 2.2, "plain orange", 16)
        m.block((s * 12, 10, 0), (8, 2.4, 46), {"left": "hazard", "right": "hazard", "all": "plain graphite"}, 0.6)
    m.block((0, 9.4, 0), (20, 8, 46), {"front": "graphite", "back": "graphite", "all": "plain graphite"}, 1.4)
    m.block((0, 17.4, -14), (21, 12, 14), {"left": "orange", "right": "orange", "back": "orange", "all": "plain orange"}, 1.8)
    m.block((0, 18.8, -21), (17, 5.6, 1.4), {"back": "dark", "all": "plain graphite"}, 0.3)
    for s in (-1, 1):
        m.block((s * 10.3, 18.8, -14), (1.2, 5.6, 9), "dark", 0.3)
        m.block((s * 7, 11.6, -23.4), (4, 2.4, 1.2), {"back": "warm", "all": "plain graphite"}, 0.2)
    m.drum((-3, 24.4, -12), (3, 24.4, -12), 1.2, "plain orange", 12)
    m.block((0, 15.4, 8), (18, 5, 24), {"left": "white", "right": "white", "top": "vent", "all": "plain white"}, 1)
    m.drum((-6, 21, 12), (6, 21, 12), 5.6, "pipes", 22, "plain orange")
    m.block((0, 23, 19.6), (12, 20, 4), {"front": "beam", "all": "plain graphite"}, 0.6)
    return m


def cargo(kind):
    """Crates, tanks and reels in tidy groups, each on a floor of about 40 by 26 studs."""
    m = Mesh(f"PropCargo{kind}")
    if kind == "Crates":
        for x, y, z, size, row, spin in ((-9, 7, 0, (22, 14, 18), "white", 0), (12, 6, 2, (16, 12, 16), "orange", 8), (-10, 20, -1, (18, 12, 14), "graphite", -7), (14, 16.4, 1, (12, 9, 12), "white", 20)):
            turn = turned(y=spin)
            m.block((x, y, z), size, {"front": row, "back": row, "left": row, "right": row, "all": f"plain {row}"}, 1.1, turn)
            for s in (-1, 1):
                m.block(add((x, y, z), turn((s * size[0] * 0.3, 0, 0))), (1.8, size[1] + 0.7, size[2] + 0.7), "plain graphite", 0.3, turn)
        m.block((2, 0.5, 1), (46, 1, 24), "plain graphite", 0.3)
    elif kind == "Tanks":
        for k in range(3):
            x = -16 + k * 16
            m.drum((x, 2.4, 0), (x, 30, 0), 7, "white" if k != 1 else "orange", 24, "plain white", 0.3)
            m.drum((x, 9, 0), (x, 11, 0), 7.5, "plain graphite", 24)
            m.tube([(x, 30, 0), (x, 34, 0), (x + 5, 34, 0)], 1, "steel", 10)
        for y in (6, 20):
            for z in (-8.6, 8.6):
                m.block((0, y, z), (52, 1.6, 1.6), "plain orange", 0.3)
        for x in (-25, 25):
            for z in (-8.6, 8.6):
                m.block((x, 11, z), (2, 22, 2), "plain graphite", 0.4)
        m.block((0, 1.2, 0), (54, 2.4, 20), {"front": "hazard", "back": "hazard", "all": "plain graphite"}, 0.5)
    elif kind == "Reel":
        for z in (-6, 6):
            m.drum((0, 13, z - 0.8), (0, 13, z + 0.8), 12.5, "plain orange", 32, "plain orange")
            # Ribs, holes and a hub on both faces of the side, so it isn't a bare disc.
            for s in (-1, 1):
                face = z + s * 0.8
                m.drum((0, 13, face), (0, 13, face + s * 0.9), 3.4, "plain graphite", 20, "steel")
                m.drum((0, 13, face + s * 0.8), (0, 13, face + s * 1.5), 1.4, "steel", 12, "dark")
                for k in range(6):
                    q = math.radians(60 * k)
                    spin = turned(z=60 * k)
                    m.block((math.cos(q) * 7.4, 13 + math.sin(q) * 7.4, face + s * 0.2), (8.4, 1.5, 0.7), "plain orange", 0.2, spin)
                    q += math.radians(30)
                    m.drum((math.cos(q) * 7.6, 13 + math.sin(q) * 7.6, face - s * 0.1), (math.cos(q) * 7.6, 13 + math.sin(q) * 7.6, face + s * 0.12), 2.2, "dark", 16, "dark")
        m.drum((0, 13, -5.4), (0, 13, 5.4), 9, "pipes", 28)
        for s in (-1, 1):
            m.block((s * 9, 3, 0), (5, 6, 17), "plain graphite", 0.7)
        m.tube([(6, 5, 0), (14, 0.8, 1), (22, 0.8, 9), (34, 0.8, 3), (46, 0.8, 10)], 0.8, "dark", 8)
        m.block((-20, 5, 2), (11, 10, 9), {"front": "graphite", "back": "graphite", "all": "plain graphite"}, 0.7)
    else:
        # A bench with a wall of tools and a small display.
        m.block((0, 5.6, 0), (38, 1.2, 9), {"top": "steel", "all": "plain graphite"}, 0.3)
        for x in (-15, 0, 15):
            m.block((x, 2.6, 0), (7, 5, 8), {"front": "orange", "all": "plain orange"}, 0.4)
        m.block((0, 12, -4.4), (38, 12, 1), {"front": "cell", "all": "plain graphite"}, 0.3)
        for k in range(9):
            m.block((-16 + k * 4, 12 + (k % 3) * 1.2, -3.4), (1, 6 - k % 3, 0.8), "steel" if k % 2 else "plain orange", 0.2)
        m.block((0, 19, -3), (36, 1.4, 3), {"bottom": "warm", "all": "plain graphite"}, 0.3)
        for x, z in ((-24, 3), (25, 1)):
            m.drum((x, 0, z), (x, 7.4, z), 3, "plain white", 18, "plain orange")
    return m


def barrier():
    """A crash barrier, 40 long."""
    m = Mesh("PropBarrier")
    m.sweep([(-5, 0), (5, 0), (4, 3), (1.8, 10), (-1.8, 10), (-4, 3)], (-20, 0, 0), (1, 0, 0), 40, (0, 0, -1), (0, 1, 0), [None, "plain graphite", "hazard", "plain orange", "hazard", "plain graphite"])
    return m


def screen_frame():
    """A hanging display, 96 by 48, with its yoke. Its picture is a piece of its own."""
    m = Mesh("ScreenFrame")
    m.plate(-51, -27, 102, 54, 0, 5, face="plain graphite", bevel=1.4, cut=6, back=True)
    for s in (-1, 1):
        m.plate(s * 53 - 2.4, -22, 4.8, 44, 0, 6, face="orange", bevel=0.8)
        m.block((s * 34, 31, 1), (7, 14, 5), "plain graphite", 0.8)
    m.block((0, 38, 0), (86, 5, 8), {"front": "beam", "all": "plain graphite"}, 0.7)
    m.plate(-20, -30.4, 40, 3, 0, 5, face="warm", bevel=0.4)
    return m


def picture(name, box, wide):
    """A lit picture from the sheet of displays. box is x, y, width and height as parts of the sheet."""
    x, y, w, h = box
    m = Mesh(name, "screens")
    m.quad((0, 0, 0), (1, 0, 0), (0, 1, 0), wide, wide * h / w, [(x, 1 - y - h), (x + w, 1 - y - h), (x + w, 1 - y), (x, 1 - y)])
    return m


SCREENS = {"Scan": (0, 0, 0.5, 0.25), "Power": (0.5, 0, 0.5, 0.25), "List": (0, 0.25, 0.5, 0.25), "Ring": (0.5, 0.25, 0.5, 0.25), "Days": (0, 0.75, 0.5, 0.25), "Build": (0.5, 0.75, 0.5, 0.25)}
SIZES = {"arrow": 60, "tracks": 40, "chevrons": 60, "oil": 34, "leak": 18, "scuff": 60, "keep": 90, "bay": 150, "crest": 74, "strip": 110, "blob": 1, "lift": 190, "practice": 130, "danger": 150, "lane": 170}


def mirrored(m):
    """The same piece for the other side. Its lettering still reads from left to right, because each face keeps its picture."""
    twin = Mesh(m.name + "Mirror", m.sheet)
    twin.tint = m.tint
    for face, uvs, normals in zip(m.faces, m.uvs, m.normals):
        turn = min(u for u, _ in uvs) + max(u for u, _ in uvs)
        twin.face([(-m.points[i][0], *m.points[i][1:]) for i in face][::-1], [(turn - u, v) for u, v in uvs][::-1], [(-n[0], *n[1:]) for n in normals][::-1])
    return twin


def pieces():
    made = [field_low(k) for k in ("Shutter", "Vents", "Pipes", "Tanks")] + [field_mid(k) for k in "ABC"] + [field_high(k) for k in ("Plain", "Armor")]
    made += [field_glass(), field_shade(), rib(), riser(), way_floor(), way_ceiling(), pier_nose(), pier_side(), shaft_panel(), roof_seam(), door_frame(), door_lintel(), door_leaf("A"), door_leaf("B"), truss(), roof_panel("Skylight"), roof_panel("Ducts"), lamp_bank(), spine(), roof_arm(), trench(), runway(90), runway(134), track(), floor_seam(), stage_light(), floor_ring(True), floor_ring(False), floor_line()]
    made += [floor_piece("FloorLane", DOOR, DOOR + 361, 0.05, LANE), floor_piece("FloorBay", DOOR + 361, WALL, 0.05, APRON)]
    made += [range_field(k) for k in "ABC"] + [range_corner(), range_target(), range_cover("Block", 130, 200, 60), range_cover("Shield", 40, 140, 160), range_floor()]
    made += [robot_arm(), reach_arm(), gantry(), hauler(), barrier(), screen_frame()] + [cargo(k) for k in ("Crates", "Tanks", "Reel", "Bench")]
    made += [mark(str(i), 60) for i in range(10)] + [mark(k, w) for k, w in SIZES.items()] + [picture(f"Screen{k}", box, 94) for k, box in SCREENS.items()]
    return made + [mirrored(m) for m in made if m.name in ("DoorFrame", "DoorLintel", "PropArm", "PropReach", "RoofArm")]


# ---- where everything goes


# The four bays of a hall. The first and the last one have a wall on their outer side, where the hall ends. Between the other two
# runs the way into a practice arena, as in giant_practice.luau: on the right of one and on the left of the other. So each of the
# four has walls of its own, and no two neighbors look the same.
VERSIONS = ("First", "Right", "Left", "Last")


def everything(version):
    """Every piece of one bay: its name, its place, its turn around y in degrees, and more: scale, wide (stretched along x),
    flat (lying on the floor) and leaf (of the door). The two digits of its number are Mark#1 and Mark#2."""
    pick = random.Random(version)
    put = []
    gap = {"Left": -1, "Right": 1}.get(version, 0)
    stop = {"First": -1, "Last": 1}.get(version, 0)

    def at(name, x, y, z, turn=0, **more):
        # Half of the way in belongs to this bay. Paint on the floor can stay.
        if gap and z > DOOR + 361 and name.startswith(("Wall", "Pier", "Prop", "Screen", "Mark")) and (name == "MarkBlob" or not more.get("flat")):
            if (half(z) - gap * x) * math.cos(math.atan(TURN)) < WIDE / 2 - gap * ASIDE + 50:
                return False
        put.append({"piece": name, "at": (x, y, z), "turn": turn, **more})
        return True

    half = lambda z: (z + DOCK) * TURN
    lows, mids, highs = ["Shutter", "Vents", "Pipes", "Tanks"], ["A", "B", "C"], ["Plain", "Armor"]
    seen = {}

    def field(x, z, turn, group, high=None, wide=1.0, low=None):
        """One field. It never has the bottom or the middle of the field beside it."""
        low = low or pick.choice([k for k in lows if k != seen.get((group, "low"))])
        mid = pick.choice([k for k in mids if k != seen.get((group, "mid"))])
        seen[group, "low"], seen[group, "mid"] = low, mid
        for name in (f"WallLow{low}", f"WallMid{mid}", "WallGlass", "WallShade", f"WallHigh{high or pick.choice(highs)}"):
            placed = at(name, x, 0, z, turn, wide=wide)
        return placed

    # The wall behind the dock faces the arena, so it is turned around. Its seven fields fill the space between the piers.
    pitch = (2 * (half(WALL) - 15) - RIB) / 7
    fields = [k for k in range(-3, 4) if field(k * pitch, WALL, 180, "back", "Plain" if abs(k) == 2 else "Armor", (pitch - RIB) / FIELD)]
    for k in range(-4, 4):
        at("WallRib", (k + 0.5) * pitch, 0, WALL, 180)
    if version == "Right":
        # Between the last upright of the wall and the frame of the doorway, which is 38 wide. On the other side the two touch.
        last, frame = 1.5 * pitch + RIB / 2, half(WALL) - (WIDE / 2 - ASIDE + 38)
        put.append({"piece": "WallRiser", "at": ((last + frame) / 2 - 4, 0, WALL), "turn": 180, "wide": 1.25})
    # The bay's number, as high as a mech, on the plain armor to both sides of the dock.
    for k in [k for k in (-2, 2) if k in fields]:
        for i in (0, 1):
            at(f"Mark#{i + 1}", k * pitch + (18 if i == 0 else -18), 307, WALL - 6.3, 180, scale=0.62)
    # Piers between two bays. They stand on the line to the next bay: each bay makes the front of the pier on its left, and
    # the flanks that face it on both sides.
    lean = math.degrees(math.atan(TURN))
    side = lambda s, along, off: (s * (half(along) - off * math.cos(math.radians(lean))), along + off * math.sin(math.radians(lean)))
    for near, turn in ((WALL - 135, 180), (WALL - 365, 180), (WALL - 295, 0)) if stop != -1 else ():
        x, z = side(-1, near, 0)
        at("PierNose", x, 0, z, turn - lean)
        if near != WALL - 295:
            q = math.radians(turn - lean)
            at("MarkCrest", x + math.sin(q) * 24.3, 183, z + math.cos(q) * 24.3, turn - lean, scale=0.46)
    for s in (-1, 1):
        x, z = side(s, WALL - 62, 15)
        field(x, z, -s * 90 + s * lean, f"pier{s}")
        x, z = side(s, WALL - 117, 15)
        at("WallRib", x, 0, z, -s * 90 + s * lean)
        if s == stop:
            # The end of the hall. The rails of the lane run out under a shutter.
            for k in range(1, 8):
                x, z = side(s, WALL - 62 - PITCH * k, 15)
                field(x, z, -s * 90 + s * lean, f"pier{s}", low="Shutter" if k == 6 else None)
                x, z = side(s, WALL - 117 - PITCH * k, 15)
                at("WallRib", x, 0, z, -s * 90 + s * lean)
            continue
        x, z = side(s, WALL - 330, 15)
        at("PierSide", x, 0, z, -s * 90 + s * lean)
    # The wall with the door.
    for s in (-1, 1):
        for name in ("DoorFrame", "DoorLintel"):
            at(name if s > 0 else f"{name}Mirror", s * WIDE / 2, 0, DOOR)
        field(s * 268.5, DOOR, 0, f"front{s}", "Armor", 101 / FIELD)
        at("WallRib", s * 331, 0, DOOR)
        for k in range(3):
            for y in (0, 175):
                at("ShaftPanel", s * WIDE / 2, y, DOOR - 62 - 124 * k, -s * 90)
    if stop != -1:
        # Between the last ribs of two bays: a pipe, or one more field where there is room for it.
        rest = 2 * (half(DOOR) - 331 - RIB / 2)
        if rest < FIELD / 2:
            at("WallRiser", -half(DOOR), 0, DOOR, -lean)
        else:
            field(-half(DOOR), DOOR, -lean, "front-1", wide=rest / FIELD)
    for k in range(4):
        at(f"DoorLeaf{'AB'[k % 2]}", 0, HIGH - 87.5 * (k + 1), DOOR - 5 - 3.5 * k, leaf=k)
    at("MarkLift", 0, HIGH + 20, DOOR + 18.6, scale=0.94)
    # Lamps over the airlock.
    for k in range(3):
        for x in (-120, 0, 120):
            at("RoofSkylight", x, HIGH + 44, DOOR - 76 - 119 * k, wide=120 / PITCH)
    # Roof.
    beams = [DOOR + 60 + 120 * k for k in range(8)]
    for i, z in enumerate(beams):
        for name, along in (("RoofTruss", z), ("", z + 60)):
            wide = 2 * half(along)
            count = round(wide / PITCH)
            step = wide / count
            for k in range(count):
                if name or i < 7:
                    at(name or ("RoofDucts" if (k + i) % 3 else "RoofSkylight"), k * step - wide / 2, ROOF, along, wide=step / PITCH)
        at("RoofSeam", -half(z), ROOF, z, -lean)
        for x in (-250, 250):
            at("RoofLamps", x, BEAMS - 10, z)
    # The spine runs from the door to the dock's number, with arms over the runway and beside the mech.
    # Its first 110 studs stay free, so the sign over the door can be read.
    for k in range(1, 6):
        at("RoofSpine", 0, 0, DOOR + 25 + 110 * k)
    for s in (-1, 1):
        for z in (DOOR + 150, -150, 40):
            at("RoofArm" if s > 0 else "RoofArmMirror", 0, 0, z)
    at("FloorLane", 0, 0, 0)
    at("FloorBay", 0, 0, 0)
    for z in (DOOR + 34, DOOR + 357):
        count = round(2 * half(z) / PITCH)
        step = 2 * half(z) / count
        for k in range(count):
            at("FloorLine", (k + 0.5) * step - half(z), 0, z, wide=step / PITCH)
    # Floor: rails along the lane, a trench in front of the docks, and paint.
    lane = (DOOR + DOOR + 361) / 2
    apron = DOOR + 361 + 36

    def run(name, z, a, b):
        count = round((b - a) / PITCH)
        step = (b - a) / count
        for k in range(count):
            at(name, a + (k + 0.5) * step, 0, z, wide=step / PITCH)

    run("FloorTrack", lane, -half(lane), half(lane))
    # The trench stops beside the pilot's rig and desk: up close, a grating this coarse is a blur.
    run("FloorTrench", apron, -half(apron), PITCH)
    # Each bay covers the seam to the bay on its left. The rails are 42 apart.
    for off in (-21, 21):
        at("FloorSeam", -half(lane + off), 0.02, lane + off, -lean, scale=0.42)
    at("FloorSeam", -half(apron), 0.02, apron, -lean)
    at("FloorSeam", PITCH, 0.02, apron)
    flat = lambda name, x, z, turn=0, y=0.16, **more: at(name, x, y, z, turn, flat=True, **more)
    # The rails of the haulers cross the runway in its gap.
    at("FloorRunway90", 0, 0, -278 - 90)
    at("FloorRunway134", 0, 0, DOOR + 4)
    for s in (-1, 1):
        flat("MarkArrow", s * 262, lane + s * 74, -s * 90, scale=0.9)
        flat("MarkTracks", s * 34, lane + 60, 8 * s, scale=1.3)
        flat("MarkTracks", s * 120, lane - 90, 80, scale=1.2)
        flat("MarkKeep", s * 300, 40, s * 90 if s < 0 else -90)
        flat("MarkOil", s * 276, -90 + s * 40, 40 * s)
        flat("MarkScuff", s * 90, -286, 20 * s, scale=1.5)
    # The stage: a ring of light around the turntable, and the crest of the yard in its middle, which turns with it.
    for k in range(8):
        at("StageLight", 0, 0, 0, 45 * k)
        at("FloorRing", 0, 0, 0, 45 * k)
        at("FloorWalk", 0, 0, 0, 45 * k)
    flat("MarkCrest", 0, 0, 180, STAGE + 0.15, scale=3.6)
    flat("MarkLane", -230, lane, 0, scale=0.9)
    flat("MarkBay", -250, -228 - 60, 180, scale=0.72)
    for i in (0, 1):
        flat(f"Mark#{i + 1}", -322 - i * 46, -228 - 60, 180, scale=0.8)
    # Props stand in the pockets beside the dock and by the walls, never in the lane, the dock or the way to the door.
    for s in (-1, 1):
        # The arms drive up to the mech. They wait here while no mech is in.
        at("PropArm" if s > 0 else "PropArmMirror", s * 292, 0, 0, s * 100, scale=0.62, service=s)
        # The towers of white steel to both sides of the mech. The lift's tower stands in front on the right.
        for z in (-150, 110) if s < 0 else (110,):
            at("PropGantry", s * 236, 0, z)
            for y, side, up in ((92, -18, 1), (158, 18, -1), (224, -18, 1)):
                at("PropReach" if s * up > 0 else "PropReachMirror", s * 214, y, z + side, s * 90)
            flat("MarkBlob", s * 236, z, 0, 0.13, scale=96)
    at("PropHauler", 322, 0, -118, 32)
    at("PropHauler", -320, 0, -160, 96)
    for x, z, wide in ((322, -118, 74), (-320, -160, 74)):
        flat("MarkBlob", x, z, 0, 0.13, scale=wide)
    for name, x, z, turn in (("Tanks", -330, 84, 90), ("Crates", -336, -20, 78), ("Reel", 330, -44, 200), ("Bench", 357, 50, -90), ("Crates", 330, -190, 12), ("Reel", -330, 180, 60), ("Tanks", 340, 170, 90), ("Bench", -349, -118, 90)):
        at(f"PropCargo{name}", x, 0, z, turn)
        flat("MarkBlob", x, z, 0, 0.13, scale=70)
    # The pilot's rig and desk stand at x 203, z -211: nothing may come between them and the dock.
    for k in range(3):
        at("PropBarrier", -(228 + k * 44), 0, -214 - 2 * k, -2)
    for k in range(2):
        at("PropBarrier", 282 + k * 44, 0, -216 - 2 * k, 2)
    # Displays: two above the way to the door for whoever stands at the dock, and one over each pocket.
    for s, name in ((-1, "List"), (1, "Ring")):
        at("ScreenFrame", s * 268, 176, DOOR + 21, 0, scale=0.92)
        at(f"Screen{name}", s * 268, 176, DOOR + 25.9, 0, scale=0.92)
    for s, name in ((-1, "Days"), (1, "Scan")):
        x = s * (half(WALL - 62) - 84)
        at("ScreenFrame", x, 182, WALL - 72, 180 + s * 38)
        q = math.radians(180 + s * 38)
        at(f"Screen{name}", x + math.sin(q) * 5.3, 182, WALL - 72 + math.cos(q) * 5.3, 180 + s * 38)
    return put


def way_in():
    """The doorway to a practice arena, between two bays. It counts from the same place as a bay, with z along the line between them
    and x from its own middle, which lies ASIDE from that line."""
    front, deep = WALL - 4, 160  # the wall of giant_practice.luau
    put = [{"piece": "WayFloor", "at": (0, 0, 0), "turn": 0}, {"piece": "WayCeiling", "at": (0, 0, front), "turn": 0}]
    put.append({"piece": "MarkPractice", "at": (0, HIGH + 20, front - 18.6), "turn": 180, "scale": 0.94})
    for s in (-1, 1):
        for name in ("DoorFrame", "DoorLintel"):
            put.append({"piece": name if s < 0 else f"{name}Mirror", "at": (s * WIDE / 2, 0, front), "turn": 180})
        for y in (0, 175):
            put.append({"piece": "ShaftPanel", "at": (s * WIDE / 2, y, front + deep / 2), "turn": -s * 90, "wide": deep / 124})
        put.append({"piece": "MarkArrow", "at": (s * 110, 0.16, front - 70), "turn": 180, "flat": True, "scale": 0.9})
    return put


def practice():
    """What stands in a practice arena, in the axes of `way_in`."""
    pick, seen = random.Random("Range"), None
    put = [{"piece": "FloorRange", "at": (0, 0, 0), "turn": 0}]
    at = lambda name, x, z, turn=0, y=0.0, **more: put.append({"piece": name, "at": (x, y, z), "turn": turn, **more})
    middle = (NEAR + FAR) / 2

    def wall(x, z, turn, long, count):
        """Fields from one end to the other, around the middle of a wall. No two neighbors are the same."""
        nonlocal seen
        q, step = math.radians(turn), long / count
        for k in range(count):
            off = (k + 0.5) * step - long / 2
            seen = pick.choice([kind for kind in "ABC" if kind != seen])
            at(f"WallRange{seen}", x + math.cos(q) * off, z - math.sin(q) * off, turn, wide=step / RANGE)

    front = WIDE / 2 + 38
    wall(0, FAR, 180, 2 * ACROSS, 14)
    for s in (-1, 1):
        wall(s * ACROSS, middle, -s * 90, FAR - NEAR, 12)
        wall(s * (front + ACROSS) / 2, NEAR, 0, ACROSS - front, 5)
        for z, turn in ((NEAR, -s * 45), (FAR, -s * 135)):
            at("WallRangeCorner", s * ACROSS, z, turn)
        for name in ("DoorFrame", "DoorLintel"):
            at(name if s > 0 else f"{name}Mirror", s * WIDE / 2, NEAR)
        at("WallRangeTarget", s * 321, FAR, 180)
        # The solid blocks of giant_practice.luau.
        at("WallRangeBlock", s * 625, middle)
        at("WallRangeShield", s * 187.5, middle + s * 190)
        for x, z, wide in ((625, middle, 210), (187.5, middle + s * 190, 200)):
            at("MarkBlob", s * x, z, y=0.1, flat=True, scale=wide)
        for z in (NEAR + 80, NEAR + 180):
            at("MarkArrow", s * 60, z, 180, y=0.14, flat=True)
        for k, z in enumerate((-321, 0, 321)):
            at(f"Mark{k + 1}", s * 700, middle + z, 180, y=0.14, flat=True, scale=1.2)
        for x, z, turn in ((90, -210, 20), (330, -120, 70), (420, 260, -30), (120, 330, 10)):
            at("MarkScuff", s * x, middle + z, turn * s, y=0.12, flat=True, scale=2)
            at("MarkTracks", s * (x + 60), middle - z, 90 - turn * s, y=0.12, flat=True, scale=1.6)
    at("WallRangeTarget", 0, FAR, 180)
    at("MarkCrest", 0, NEAR + 18.6, y=HIGH + 19, scale=0.42)
    at("MarkCrest", 0, middle, 180, y=0.14, flat=True, scale=2.6)
    # A line across the floor at each row of spots where mechs appear.
    for z in (-321, 0, 321):
        for k in range(12):
            at("FloorLine", (k - 5.5) * PITCH, middle + z - 60, y=-0.02)
    return put


# At its lowest graphics level Roblox draws nothing whose nearest point is more than 500 studs away (tried in Studio on
# 2026-12-24), and in a bay most walls are. So all that stands still is joined into large meshes that each reach through the
# whole bay: the camera is always inside them. The same bays of every hall use the same ones. It also costs far fewer draw calls.
MOST = 18000  # triangles in one mesh. Roblox takes 20,000.


def part_of(item):
    """Which large mesh a piece belongs to, or None for what moves, stands on the floor or carries the bay's number."""
    name = item["piece"]
    if name.startswith(("DoorLeaf", "Prop", "Mark#")):
        return None
    if name in ("FloorLane", "FloorBay", "WayFloor", "FloorRange"):
        return name
    # What hangs over the mechs. The game can hide it for a pilot whose mech is too tall for the room.
    if name.startswith(("Roof", "DoorLintel")) or name in ("MarkLift", "MarkPractice", "WayCeiling"):
        return "Roof"
    return "Ground" if name.startswith(("Floor", "StageLight")) or item.get("flat") else "Walls"


def join(items, version):
    """The large meshes for these pieces, in the axes that the pieces count from. `version` says what each part's name ends with."""
    source, groups = {m.name: m for m in pieces()}, {}
    size_of = lambda m: sum(len(f) - 2 for f in m.faces)
    for item in items:
        part = part_of(item)
        if part:
            m = source[item["piece"]]
            groups.setdefault((part, m.sheet, m.tint), []).append((item, m))
    made = []
    for (part, sheet, tint), items in groups.items():
        bins = math.ceil(sum(size_of(m) for _, m in items) / MOST)
        kind = part + ("Machine" if tint == MACHINE else "" if sheet == "trim" else sheet.capitalize())
        end = version.get(kind, version.get(part, ""))
        name = lambda i: f"Bay{kind}{end}{i + 1 if bins > 1 else ''}"
        big = [Mesh(name(i), sheet) for i in range(bins)]
        # The largest first, each into the emptiest mesh, so every mesh gets pieces from all over the bay.
        for item, m in sorted(items, key=lambda t: -size_of(t[1])):
            min(big, key=size_of).take(m, item)
        for m in big:
            m.tint = tint
        made += big
    return made


@functools.cache
def joined(version):
    """The large meshes of one version of the bay."""
    return join(everything(version), {"Walls": version, "GroundMarks": version if version in ("Left", "Right") else ""})


@functools.cache
def joined_way():
    made = join(way_in(), dict.fromkeys(("Walls", "Ground", "Roof"), "Way"))
    for m in made:
        if m.name == "BayRoofWay":
            # A speck under the floor by the lane. On the lowest graphics level Roblox hides what is over about 500 studs away at its
            # nearest point, and then the lintel was gone for a pilot who drove up to it.
            m.face([(0, -4, 0), (0.1, -4, 0), (0, -4, 0.1)], [(0, 0)] * 3, [(0, 1, 0)] * 3)
    return made


@functools.cache
def joined_practice():
    return join(practice(), dict.fromkeys(("Walls", "Ground", "Roof"), "Range"))


def layout(version):
    """What gets placed in a bay: the large meshes of its version, and the pieces that are not part of them. The bay with the way
    in on its right also places the doorway."""
    put = [{"piece": m.name, "at": (0, 0, 0), "turn": 0} for m in joined(version)]
    if version == "Right":
        # Half a bay further around the arena, and ASIDE from there.
        q = math.atan(TURN)
        x, z = DOCK * math.sin(q) + ASIDE * math.cos(q), DOCK * math.cos(q) - ASIDE * math.sin(q) - DOCK
        put += [{"piece": m.name, "at": (x, 0, z), "turn": math.degrees(q)} for m in joined_way() + joined_practice()]
    return put + [item for item in everything(version) if part_of(item) is None]


def to_blender(m):
    import bpy

    data = bpy.data.meshes.new(m.name)
    data.from_pydata([(x, -z, y) for x, y, z in m.points], [], m.faces)
    layer = data.uv_layers.new(name="UVMap")
    data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    layer.data.foreach_set("uv", [c for face in m.uvs for uv in face for c in uv])
    data.normals_split_custom_set([(n[0], -n[2], n[1]) for face in m.normals for n in map(unit, face)])
    return data


def placed():
    """Every mesh that a hangar needs, once."""
    large = [m for version in VERSIONS for m in joined(version)] + joined_way() + joined_practice()
    used = {item["piece"] for version in VERSIONS for item in layout(version)} | {f"Mark{digit}" for digit in range(10)}
    return {m.name: m for m in pieces() + large if m.name in used}


def write_list(path):
    """What bay_look.luau reads: where each piece goes, and for each mesh its middle, its picture and its tint."""

    def value(v):
        if isinstance(v, dict):
            return "{ " + ", ".join(f"{k} = {value(x)}" if k.isidentifier() else f'["{k}"] = {value(x)}' for k, x in v.items()) + " }"
        if isinstance(v, (list, tuple)):
            return "{ " + ", ".join(map(value, v)) + " }"
        return json.dumps(round(v, 4) + 0 if isinstance(v, float) else v)

    with open(path, "w") as f:
        f.write("-- Written by bay.py. Don't edit it here.\nreturn {\n\tpieces = {\n")
        for m in placed().values():
            low, high = ([side(p[i] for p in m.points) for i in range(3)] for side in (min, max))
            info = {"middle": [(a + b) / 2 for a, b in zip(low, high)], "sheet": m.sheet, **({"tint": m.tint} if m.tint else {})}
            f.write(f"\t\t{m.name} = {value(info)},\n")
        f.write("\t},\n\tlayouts = {\n")
        for version in VERSIONS:
            f.write(f"\t\t{version} = {{\n" + "".join(f"\t\t\t{value(item)},\n" for item in layout(version)) + "\t\t},\n")
        f.write("\t},\n}\n")


def main():
    import bpy

    write_list(os.path.join(HERE, "bay_pieces.luau"))
    out = sys.argv[sys.argv.index("--") + 1]
    os.makedirs(out, exist_ok=True)
    total = {}
    ride = [m.name for m in lift()]
    for m in [*placed().values(), *lift()]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = bpy.data.objects.new(m.name, to_blender(m))
        bpy.context.scene.collection.objects.link(o)
        total[m.name] = sum(len(f) - 2 for f in m.faces)
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, m.name + ".glb"), export_format="GLB", export_normals=True, export_materials="NONE")
    total |= {f"Mark#{i}": 2 for i in (1, 2)}
    for version in VERSIONS:
        items = [item["piece"] for item in layout(version)]
        print(f"{version}: {len(items)} pieces, {sum(total[name] for name in items)} triangles")
    print(len(total) - 2 - len(ride), "different meshes in the ring, largest", max(total.values()))
    print("the lift:", {name: total[name] for name in ride})


if __name__ == "__main__":
    main()
