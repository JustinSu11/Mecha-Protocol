"""What the scripts of the remade parts share (docs/models/remakes.md). A part is made of nodes, such as the body and a fan. Each
node is a kit Part with more colors than a game model may have meshes, so that one script makes the preview and the game model.
`Remake.finish` puts nodes and colors together into the few meshes the game allows, and saves the colors on their points.
y is forward, z is up, and sizes are in studs."""

import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

from kit.kit import Part, _curve, along, box, frame
from kit.shell import KEEL, SQUARE, chips, shell

__all__ = [
    "FLAT", "KEEL", "SQUARE", "TAU", "X", "Y", "Z", "Matrix", "Remake", "Vector", "across", "along", "arc", "bead", "belt", "bmesh", "boltring", "box", "bpy", "braid",
    "chips", "clip", "coil", "curve", "face", "fitting", "flicker", "frame", "gauge", "hoop", "label", "lit", "lug", "math", "noise", "pipe", "poly", "poly_at", "random", "ring", "scale", "shard",
    "shell", "slab", "spring", "spun", "stripes", "tube", "yv",
]  # fmt: skip

curve = _curve
TAU = math.tau
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
FLAT = Matrix.Identity(4)
# The colors besides the channels of the kit.
MORE = ("Copper", "Red", "Gold", "Ivory", "Foam", "Rock", "Void")
# No mesh may get close to Roblox's limit of 20,000 triangles.
MOST = 18000


def linear(code):
    parts = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]


def coded(color):
    out = [c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in color]
    return "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in out)


def tidy(mesh):
    """Takes out points and faces without any size. The tool that makes a mesh lighter gives up on a mesh that has some."""
    normals = [tuple(n.vector) for n in mesh.corner_normals]
    flat = [p.index for p in mesh.polygons if p.area < 1e-7 or not math.isfinite(p.area)]
    if flat:
        made = bmesh.new()
        made.from_mesh(mesh)
        own = made.loops.layers.float_vector.new("own")
        for f in made.faces:
            for loop in f.loops:
                loop[own] = normals[loop.index]
        made.faces.ensure_lookup_table()
        bmesh.ops.delete(made, geom=[made.faces[i] for i in flat], context="FACES")
        made.to_mesh(mesh)
        made.free()
        kept = [tuple(d.vector) for d in mesh.attributes["own"].data]
        mesh.attributes.remove(mesh.attributes["own"])
        mesh.normals_split_custom_set(kept)
    mesh.validate()


class Remake:
    def __init__(self, name, size, colors, meshes):
        """`meshes` says which nodes and colors each mesh of the game model holds, as {mesh: [(node, colors), ...]}. A node can be the
        start of a name with a * behind it, and nodes that no line names belong to `main`. `None` stands for all colors."""
        self.name, self.size, self.colors, self.meshes = name, size, colors, meshes
        # What only the preview needs: how metallic and rough each color is, and spots that its effect starts from.
        self.shine, self.spots = {}, {}
        # How much the game model is smaller than the preview, along each axis.
        self.squeezed = [1, 1, 1]
        # Axes that get squeezed by the same share. A wheel that turns has to stay round, so its two axes go in here.
        self.round = ()
        # Nodes with ornaments that are too fine for the plain model.
        self.ornaments = set()
        # The four pieces of a track's belt, by mesh: its link for the plain model, and where each copy goes.
        self.rows, self.plain_link = {}, None
        # How pieces that only move in the preview stand still in the game: how far from their origin, and how far turned around x.
        self.poses = {}
        self.nodes = []
        self.main = self.node("main")

    def node(self, name, at=(0, 0, 0), turn=None, soft=0.07, ornament=False):
        """A piece with an origin of its own, `at`, where it can turn. An `ornament` only shows close up. Without that, small pieces
        use up the few triangles of the plain model, and its big shapes fall apart."""
        made = Part(self.name, (99, 99, 99), seed=len(self.nodes) + 1)
        made.bevel = soft
        for color in MORE:
            made.mesh[color] = bmesh.new()
        self.nodes.append((name, made, Vector(at), turn))
        if ornament:
            self.ornaments.add(name)
        return made

    def loose(self, _without_detail):
        return []

    def _mesh_of(self, node, color):
        for wanted in (node, "main"):
            for mesh, holds in self.meshes.items():
                for name, colors in holds:
                    hit = wanted.startswith(name[:-1]) if name.endswith("*") else wanted == name
                    if hit and (colors is None or color in colors):
                        return mesh
        raise SystemExit(f"{self.name}: no mesh holds {color} of {node}")

    def look(self):
        """The paint of each mesh: bright enough for all colors on it. The points make it darker where a color needs that."""
        paints = {}
        for name, part, _, _ in self.nodes:
            for color in part.used:
                if color == "Glow":
                    continue
                mesh = self._mesh_of("link0" if name == "plain" else name, color)
                own, so_far = linear(self.colors[color]), paints.get(mesh, (0, 0, 0))
                paints[mesh] = [max(a, b) for a, b in zip(own, so_far)]
        channels = {}
        for mesh, paint in paints.items():
            # All meshes of a channel wear the same paint.
            channel = mesh.split(".")[0]
            channels[channel] = [max(a, b) for a, b in zip(paint, channels.get(channel, (0, 0, 0)))]
        return channels

    def preview(self, folder):
        """Writes the whole part with all of its nodes and colors, and what the effect in the browser needs to know."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        count = 0
        for name, part, at, turn in self.nodes:
            empty = bpy.data.objects.new(name, None)
            empty.location = at
            if turn:
                empty.rotation_euler = turn
            bpy.context.scene.collection.objects.link(empty)
            part.trim_hidden = lambda: 0
            for o in part.finish()[0]:
                color = o.name.split(".")[0]
                o.data.materials.append(bpy.data.materials.get(color) or bpy.data.materials.new(color))
                o.name, o.parent = f"{name}_{color}", empty
                count += sum(len(p.vertices) - 2 for p in o.data.polygons)
        bpy.ops.export_scene.gltf(filepath=os.path.join(folder, f"{self.name}.glb"), export_format="GLB", export_yup=True)
        notes = {"size": self.size, "colors": self.colors, "mat": self.shine, "paths": {}, "tris": count, **self.spots}
        with open(os.path.join(folder, f"{self.name}.json"), "w") as file:
            json.dump(notes, file)

    def _belt(self, link, plain):
        """Four rows of links: on top, around the front wheel, on the ground and around the rear one. src/client/Walk.luau moves each one
        on by up to one link and starts over, so every row starts with a link right where the one before it ends."""
        count, reach, height, radius = self.spots["belt"]
        pitch = (4 * reach + TAU * radius) / count
        run, bend = round(2 * reach / pitch), round(math.pi * radius / pitch)
        step, around = 2 * reach / run, math.pi / bend
        made = []
        for i in range(4):
            back = Matrix.Rotation(-math.pi if i > 1 else 0, 4, "X")
            end = reach if i in (1, 2) else -reach
            if i % 2:
                pivot = Vector((0, end, height))
                # Long enough to meet the next link in the bend, and the first one of the run.
                long = max(step, 2 * radius * math.tan(around / 2))
                stretch = Matrix.Diagonal((1, long / pitch, 1, 1))
                own = [Matrix.Rotation(-around * k, 4, "X") @ Matrix.Translation((0, 0, radius)) @ stretch for k in range(bend)]
            else:
                pivot = Vector((0, end, height + (-radius if i else radius)))
                long = max(step, (step + radius * around) / 2)
                own = [Matrix.Translation((0, step * k, 0)) @ Matrix.Diagonal((1, long / pitch, 1, 1)) for k in range(run)]
            name = f"{link.name}{i}"
            places = [Matrix.Translation(pivot) @ back @ place for place in own]
            self.rows[name] = (plain.data, places)
            o = bpy.data.objects.new(name, row(link.data, places))
            bpy.context.scene.collection.objects.link(o)
            # studio.py passes these on: where it turns, whether it runs backward, and one link in studs, in radians and on the ground.
            o["belt"] = [*pivot, 1 if i > 1 else 0, 0 if i % 2 else step, around if i % 2 else 0, step]
            made.append(o)
        bpy.data.objects.remove(link)
        bpy.data.objects.remove(plain)
        return made

    def _fit(self, objects):
        """Squeezes the part into its block, so that it can't reach into its neighbors. The mount stays where it is."""
        for i in range(3):
            most = max(abs(v.co[i]) for o in objects for v in o.data.vertices)
            if most > self.size[i] / 2:
                self.squeezed[i] = round(self.size[i] / 2 / most, 3)
        for i in self.round:
            self.squeezed[i] = min(self.squeezed[k] for k in self.round)
        for o in objects:
            o.data.transform(Matrix.Diagonal((*self.squeezed, 1)))
            if o.name in self.rows:
                link, places = self.rows[o.name]
                self.rows[o.name] = (link, [Matrix.Diagonal((*self.squeezed, 1)) @ place for place in places])
                x, y, z, back, slide, turn, step = o["belt"]
                _, long, high = self.squeezed
                o["belt"] = [x, y * long, z * high, back, slide * long, turn, step * long]
        print("KIT squeezed", self.name, self.squeezed)

    def finish(self):
        """Turns the nodes into one object for each mesh of the game model."""
        found, removed, links = {}, 0, None
        # The preview places each link of a belt by itself. Here one is enough, and `_belt` copies it.
        self.nodes = [node for node in self.nodes if node[0] == "link0" or not node[0].startswith("link")]
        if self.plain_link:
            self.plain_link(self.node("plain", soft=0))
        for name, part, at, turn in self.nodes:
            place = Matrix.Translation(at)
            if name in self.poses:
                moved, turned = self.poses[name]
                place = Matrix.Translation(at + Vector(moved)) @ Matrix.Rotation(turned, 4, "X")
            if turn:
                place = place @ Euler(turn).to_matrix().to_4x4()
            made, gone = part.finish()
            removed += gone if isinstance(gone, int) else 0
            part.used = [o.name.split(".")[0] for o in made]
            for o, color in zip(made, part.used, strict=True):
                o.data.transform(place)
                if name in self.ornaments:
                    marks = o.data.attributes.new("ornament", "INT", "FACE")
                    marks.data.foreach_set("value", [1] * len(o.data.polygons))
                if name.startswith("keep"):  # clean low shapes that the plain model keeps as they are
                    o.data.attributes.new("keep", "INT", "FACE").data.foreach_set("value", [1] * len(o.data.polygons))
                mesh = f"{self._mesh_of('link0', None)}.plain" if name == "plain" else self._mesh_of(name, color)
                found.setdefault(mesh, []).append((o, color))
        paints, objects = self.look(), []
        for mesh, pieces in found.items():
            paint = paints.get(mesh.split(".")[0])
            for o, color in pieces:
                share = [1, 1, 1] if color == "Glow" else [min(1, a / b) if b else 1 for a, b in zip(linear(self.colors[color]), paint)]
                layer = o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
                layer.data.foreach_set("color", [*share, 1] * len(o.data.loops))
            whole = pieces[0][0]
            bpy.ops.object.select_all(action="DESELECT")
            for o, _ in pieces:
                o.select_set(True)
            bpy.context.view_layer.objects.active = whole
            if len(pieces) > 1:
                bpy.ops.object.join()
            whole.name = whole.data.name = mesh
            tidy(whole.data)
            count = sum(len(p.vertices) - 2 for p in whole.data.polygons)
            most = MOST // 20 if mesh.endswith(".Belt") else MOST
            if count > most:
                fewer = whole.modifiers.new("fewer", "DECIMATE")
                fewer.ratio = most / count
                bpy.ops.object.modifier_apply(modifier=fewer.name)
                whole.data.set_sharp_from_angle(angle=math.radians(35))
            if mesh.endswith(".Belt"):
                links = whole
            elif mesh.endswith(".plain"):
                plain = whole
            else:
                objects.append(whole)
        if links:
            objects += self._belt(links, plain)
        self._fit(objects)
        # A wheel under a belt turns as fast as the belt runs, however far its teeth reach.
        for name, radius in self.spots["wheels"] if self.rows else ():
            for o in objects:
                if self.meshes.get(o.name) == [(name, None)]:
                    o["roller"] = 2 * radius * self.squeezed[1]
        self.paints = {channel: coded(paint) for channel, paint in paints.items()}
        return objects, removed


# Places.


def across(a):
    """The way out from the y axis at an angle, and the way around it there."""
    return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))


def yv(y):
    return Vector((0, y, 0))


def face(at, right, up, out):
    """A plane that looks `out`."""
    looks_out = Vector(right).cross(Vector(up)).dot(Vector(out)) > 0
    return frame(at, right if looks_out else -Vector(right), up)


def poly(n, r, turn=0):
    return [(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r) for i in range(n)]


def poly_at(z, points):
    return [(x, y, z) for x, y in points]


def clip(points, a, b, c):
    """The side of a polygon where a * x + b * y + c is above 0."""
    out = []
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        u, v = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if u > 0:
            out.append(p)
        if u * v < 0:
            t = u / (u - v)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def ring(r0, r1, h, c=0.18):
    return [(0, r0 + c), (0, r1 - c), (c / h, r1), (1 - c / h, r1), (1, r1 - c), (1, r0 + c), (1 - c / h, r0), (c / h, r0), (0, r0 + c)]


def spun(p, ch, a, b, prof, sides=28):
    p.turned(ch, a, b, prof, sides)


def lug(p, a, b, r):  # a joint: black drum, steel rim, a bolted cap at each end
    spun(
        p,
        "Hardware",
        a,
        b,
        [
            (0, r * 0.7),
            (0.03, r * 0.94),
            (0.12, r),
            (0.2, r),
            (0.23, r * 0.86),
            (0.77, r * 0.86),
            (0.8, r),
            (0.88, r),
            (0.97, r * 0.94),
            (1, r * 0.7),
        ],
    )
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    for e, q in ((a, -d), (b, d)):
        spun(p, "Accent", e - q * 0.1, e + q * 0.25, [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.46)])
        spun(p, "Detail", e + q * 0.2, e + q * 0.42, [(0, r * 0.26), (0.8, r * 0.26), (1, r * 0.18)], 6)
        f = along(e, e + q)
        for i in range(6):
            t = TAU * i / 6 + 0.3
            c = f @ Vector((math.cos(t) * r * 0.72, math.sin(t) * r * 0.72, -0.12))
            spun(p, "Detail", c, c + q * 0.28, [(0, r * 0.075), (1, r * 0.06)], 6)


def arc(p, ch, place, r0, r1, a0, a1, z0, z1, c=0.2, n=10, ends=1.0):
    """A thick piece of a ring, with cut edges and tapered ends."""
    rings = []
    for k in range(n + 1):
        q = k / n
        a = a0 + (a1 - a0) * q
        e = ends if k in (0, n) else 1
        m, w = (r0 + r1) / 2, (r1 - r0) / 2 * e
        zm, h = (z0 + z1) / 2, (z1 - z0) / 2 * e
        cc = min(c, w * 0.8, h * 0.8)
        rings.append(
            [
                (math.cos(a) * r, math.sin(a) * r, z)
                for r, z in (
                    (m - w + cc, zm - h),
                    (m + w - cc, zm - h),
                    (m + w, zm - h + cc),
                    (m + w, zm + h - cc),
                    (m + w - cc, zm + h),
                    (m - w + cc, zm + h),
                    (m - w, zm + h - cc),
                    (m - w, zm - h + cc),
                )
            ]
        )
    p.loft(ch, place, rings)


def tube(q, ch, prof, sides=48, axis=None):
    """A lathed ring from (y, r) points."""
    q.loft(
        ch,
        axis or FLAT,
        [[(math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]],
        False,
    )


def hoop(q, ch, y0, y1, r0, r1, c=0.16, sides=48, axis=None):
    tube(q, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], sides, axis)


def boltring(q, at, u, v, r, n, size=0.26, turn=0.0, ch="Detail"):
    """Hexagon bolts in a ring on the plane u, v around a point."""
    f = frame(at, u, v)
    for i in range(n):
        a = TAU * i / n + turn
        q.bolt(f, math.cos(a) * r, math.sin(a) * r, 0, size, ch)


def shard(q, ch, make, planes, keep=None):
    """A solid cut down by planes (point, normal pointing out). `make` fills a bmesh."""
    bm = bmesh.new()
    make(bm)
    for co, no in planes:
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        cut = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            bmesh.ops.holes_fill(bm, edges=cut)
    if len(bm.faces) < 4:
        bm.free()
        return False
    m = bpy.data.meshes.new("t")
    bm.to_mesh(m)
    q.mesh[ch].from_mesh(m)
    bpy.data.meshes.remove(m)
    bm.free()
    return True


def pipe(q, ch, pts, r, sides=8, smooth=3, end=1.0):
    """A round pipe through points, without the high cost of `horn`. r is one number or a function of the way along, 0 to 1."""
    P = _curve([Vector(x) for x in pts], smooth) if smooth > 1 else [Vector(x) for x in pts]
    rings = []
    last = None
    m = len(P) - 1
    for i, c in enumerate(P):
        t = (P[min(i + 1, m)] - P[max(i - 1, 0)]).normalized()
        u = last if last else (Vector(Z) if abs(t.z) < 0.9 else Vector(X))
        u = (u - t * u.dot(t)).normalized()
        last = u
        v = t.cross(u)
        rr_ = r(i / m) if callable(r) else r
        rings.append([tuple(c + (u * math.cos(TAU * k / sides) + v * math.sin(TAU * k / sides)) * rr_) for k in range(sides)])
    q.loft(ch, FLAT, rings)
    return P


def coil(q, ch, a, b, R, turns, r, sides=6, per=16, ph=0.0):
    """A wire wound around the line from a to b: springs and windings."""
    a, b = Vector(a), Vector(b)
    f = along(a, b)
    L = (b - a).length
    n = int(turns * per)
    pipe(
        q,
        ch,
        [f @ Vector((math.cos(TAU * i / per + ph) * R, math.sin(TAU * i / per + ph) * R, L * i / n)) for i in range(n + 1)],
        r,
        sides,
        1,
    )


def spring(q, a, b, R, turns, r, ch="Detail", rod="Hardware"):
    if rod:
        spun(q, rod, a, b, [(0, R * 0.55), (1, R * 0.55)], 12)
    coil(q, ch, a, b, R, turns, r)
    d = (Vector(b) - Vector(a)).normalized()
    for e, k in ((Vector(a), 1), (Vector(b), -1)):
        spun(q, "Hardware", e, e + d * k * R * 0.45, [(0, R * 1.15), (0.7, R * 1.25), (1, R * 1.0)], 14)


def fitting(q, at, d, r, c1="Red", c2="Hardware"):
    """A screwed hose end: a hexagon nut and a collar."""
    at, d = Vector(at), Vector(d).normalized()
    spun(q, c1, at, at + d * r * 2.2, [(0, r * 1.5), (0.15, r * 1.75), (0.85, r * 1.75), (1, r * 1.5)], 6)
    spun(q, c2, at + d * r * 2.1, at + d * r * 3.6, [(0, r * 1.35), (0.8, r * 1.35), (1, r * 1.1)], 12)


def braid(q, pts, r, c1="Red", ch="Detail"):
    """A braided hose with a fitting on both ends."""
    P = pipe(q, ch, pts, lambda t: r * (1 + 0.10 * (int(t * 60) % 2)), 8, 5)
    fitting(q, P[0], P[1] - P[0], r, c1)
    fitting(q, P[-1], P[-2] - P[-1], r, c1)
    return P


def gauge(q, f, r, ch="Accent", face_="Ivory", turn=0.7):
    """A dial with marks and a needle. f looks outwards."""
    o = f @ Vector((0, 0, 0))
    n = (f.to_3x3() @ Vector(Z)).normalized()
    spun(
        q,
        ch,
        o - n * 0.2,
        o + n * r * 0.55,
        [(0, r), (0.5, r * 1.08), (0.85, r * 1.08), (1, r * 0.94), (0.99, r * 0.84), (0.8, r * 0.82)],
        28,
    )
    spun(q, face_, o, o + n * r * 0.42, [(0, r * 0.84), (1, r * 0.84)], 28)
    for i in range(9):
        a = -0.7 + (math.pi + 1.4) * i / 8
        m = f @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * 0.66, 0, r * 0.40))
        q.slab("Hardware", m, box(-r * 0.11, -r * 0.03, r * 0.11, r * 0.03), r * 0.05, 0.005)
    q.slab(
        "Red",
        f @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((0, 0, r * 0.44)),
        [(-r * 0.2, -r * 0.06), (r * 0.62, -r * 0.015), (r * 0.62, r * 0.015), (-r * 0.2, r * 0.06)],
        r * 0.05,
        0.005,
    )
    spun(q, "Hardware", o + n * r * 0.42, o + n * r * 0.56, [(0, r * 0.12), (1, r * 0.1)], 10)


def label(q, f, w, h, ch="Gold", rows=4, seed=1):
    """A riveted plate with raised lines, like a rating plate."""
    d = random.Random(seed)
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, 0.1), 0.14, 0.03)
    for i in range(rows):
        y = h * (0.5 - (i + 0.8) / (rows + 0.6))
        L = w * d.uniform(0.35, 0.8)
        q.slab("Hardware", f @ Matrix.Translation((-w * 0.42, y, 0.12)), box(0, -h * 0.035, L, h * 0.035), 0.05, 0.01)
    for x in (-1, 1):
        for y in (-1, 1):
            q.rivet(f, x * (w / 2 - 0.14), y * (h / 2 - 0.14), 0.14, 0.07)


def stripes(q, f, w, h, n, c1="Gold", c2="Hardware"):
    """Slanted warning stripes as thin raised bars."""
    q.slab(c1, f, box(-w / 2, -h / 2, w / 2, h / 2), 0.1, 0.02)
    s = w / n
    k = h * 0.6
    for i in range(n):
        x = -w / 2 + s * i
        x1 = min(x + s * 0.5, w / 2)
        q.slab(
            c2,
            f @ Matrix.Translation((0, 0, 0.08)),
            [
                (max(x - k / 2, -w / 2), -h / 2),
                (max(x1 - k / 2, -w / 2 + 0.02), -h / 2),
                (min(x1 + k / 2, w / 2), h / 2),
                (min(x + k / 2, w / 2 - 0.02), h / 2),
            ],
            0.06,
            0.01,
        )


def scale(q, ch, f, w, h, th=0.22, rim=None, boss=True):
    """One pointed armor scale. f: x across, y towards the tip. A raised keel, and a brass rim if asked for."""
    o = [(-w * 0.5, 0), (w * 0.5, 0), (w * 0.5, h * 0.55), (w * 0.27, h * 0.82), (0, h), (-w * 0.27, h * 0.82), (-w * 0.5, h * 0.55)]
    if rim:
        q.slab(rim, f @ Matrix.Translation((0, 0, -0.05)), [(x * 1.13, y * 1.06 if y else 0) for x, y in o], th * 0.8, 0.04)
    q.slab(ch, f, o, th, 0.06)
    if boss:
        q.slab(
            ch,
            f @ Matrix.Translation((0, 0, th - 0.02)),
            [(-w * 0.1, h * 0.12), (w * 0.1, h * 0.12), (w * 0.12, h * 0.5), (0, h * 0.8), (-w * 0.12, h * 0.5)],
            th * 0.45,
            0.03,
        )


def bead(q, pts, r=0.12, ch="Detail", smooth=3):
    """A weld bead: a pipe that swells with every drop."""
    pipe(q, ch, pts, lambda t: r * (1 + 0.28 * math.sin(t * 160)), 6, smooth)


def row(link, places):
    """One mesh with a copy of `link` at each of these places."""
    copies = []
    for place in places:
        o = bpy.data.objects.new("row", link.copy())
        o.data.transform(place)
        bpy.context.scene.collection.objects.link(o)
        copies.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in copies:
        o.select_set(True)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    made = copies[0].data
    bpy.data.objects.remove(copies[0])
    return made


def lit(glow, shown):
    """For SHADES: how a glowing mesh looks by day. `shown(at)` returns the steps from the darkest to the brightest color at a point,
    from 0 to 1, and how far along them it is. Neon shows about 2.6 times what is over 55 in a color, so this turns that around."""
    paint = linear(glow)

    def shade(at, _normal):
        steps, way = shown(at)
        way = min(max(way, 0), 1) * (len(steps) - 1)
        i = min(int(way), len(steps) - 2)
        color = [a + (b - a) * (way - i) for a, b in zip(steps[i], steps[i + 1])]
        return tuple(min(1, a / b) for a, b in zip(linear(coded_neon(color)), paint))

    return shade


def coded_neon(color):
    return "#" + "".join(f"{round(255 * (min(1, c) / 2.6 + 0.2157)):02x}" for c in color)


def flicker(at, size):
    """Soft patches for `lit`, from 0 to 1."""
    return 0.5 + 0.8 * noise.noise(Vector(at) * size) + 0.3 * noise.noise(Vector(at) * size * 2.7)


def slab(q, ch, wide, points, x=0):
    """A plain bar across a track, `wide` to each side of `x`, with this (y, z) outline."""
    q.loft(ch, FLAT, [[(x + side, y, z) for y, z in points] for side in (-wide, wide)])


def belt(b, count, link, plain):
    """The links of a track's belt as nodes of their own, link0 and so on. `link(q)` builds one around 0: its long way along y, its
    outside up, and nothing under -0.6. The preview and the game run them around the wheels.
    `plain(q)` builds the same one with about 40 triangles: a mech at a distance shows some 40 links on each track."""
    b.plain_link = plain
    for i in range(count):
        link(b.node(f"link{i}", soft=0))
