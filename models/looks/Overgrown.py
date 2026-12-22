"""The plants of the Overgrown mech look: python models/looks/Overgrown.py <out folder>

Writes <out>/looks/Overgrown.glb with one mesh for each piece. The colors sit on the points, so there are no textures. A
piece called `<Name>Glow` is the lit hearts of the flowers of `<Name>`. src/shared/Looks.luau says where they go on a mech:
- Top1, Top2: on top of a cube. The origin is the middle of that side, and up is away from the cube.
- Edge: over the front edge of a top and down the side below it. The origin is the middle of the edge, and the front (-Z in the
  game) points away from the cube.
- Spray: a few leaves over an edge, away from where the plants are thick. Same origin as Edge.
- Vine: goes on where Edge ends, down one more cube. The origin is the middle of its top end.
- Bloom: one flower, for the burst when a mech is destroyed.
- Cage: the vines that close over a mech when it arrives. Tree and Crown: what grows where it fell. The origin of all three
  is on the ground.
"""

import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

CELL = 10
GREENS = ("#4c6b1f", "#3b5a19", "#66832c", "#304c17", "#789135")
PINKS = ("#ff7f9c", "#ffa3b4", "#ff6f7a", "#ffd2d6", "#ff8d6b")
MOSS = ("#33451a", "#475c20", "#5a6f28")
VINE, BARK, HEART = "#4a3d22", "#4b3a2a", "#ffb12e"
UP = Vector((0, 0, 1))


def linear(color):
    c = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


class Piece:
    """Triangles with a color each. Leaves and petals get a back side, because Roblox shows one side of a face only."""

    def __init__(self, seed):
        self.points, self.faces, self.colors = [], [], []
        self.random = random.Random(seed)

    def add(self, points, faces, color, both=False):
        start = len(self.points)
        self.points += [Vector(p) for p in points]
        self.faces += [tuple(start + i for i in f) for f in faces]
        self.colors += [color] * len(faces)
        if both:
            self.add(points, [f[::-1] for f in faces], color)

    def turn(self, out):
        """A turn that takes up to `out`, with a random spin around it."""
        spin = Quaternion(UP, self.random.uniform(0, math.tau))
        return UP.rotation_difference(Vector(out).normalized()) @ spin

    def leaves(self, at, out, size, count=5):
        color, turn = self.random.choice(GREENS), self.turn(out)
        for i in range(count):
            around = turn @ Quaternion(UP, math.tau * i / count + self.random.uniform(-0.2, 0.2))
            shape = [(0, 0, 0), (0.42, 0.68, 0.41), (0, 0.75, 0.27), (-0.42, 0.68, 0.41), (0, 1.5, 0.5)]
            self.add([Vector(at) + around @ (Vector(p) * size) for p in shape], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], color, True)

    def flower(self, at, out, size, glow=None):
        color, turn = self.random.choice(PINKS), self.turn(out)
        for i in range(5):
            around = turn @ Quaternion(UP, math.tau * i / 5)
            shape = [(0, 0, 0), (0.42, 0.62, 0.34), (0.24, 1, 0.4), (-0.24, 1, 0.4), (-0.42, 0.62, 0.34), (0, 0.6, 0.16)]
            self.add([Vector(at) + around @ (Vector(p) * size) for p in shape], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], color, True)
        if glow is not None:
            glow.ball(Vector(at) + turn @ (UP * size * 0.3), size * 0.27, HEART)

    def ball(self, at, radius, color):
        points = [(0, 0, 1)] + [(math.cos(a) * 0.94, math.sin(a) * 0.94, 0.34) for a in (i * math.tau / 6 for i in range(6))] + [(0, 0, -0.6)]
        faces = [(0, i + 1, (i + 1) % 6 + 1) for i in range(6)] + [(7, (i + 1) % 6 + 1, i + 1) for i in range(6)]
        self.add([Vector(at) + Vector(p) * radius for p in points], faces, color)

    def tube(self, path, thick, color, sides=5):
        """A stem along `path` that gets thinner toward its end."""
        rings = []
        for i, p in enumerate(path):
            way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = way.cross(UP if abs(way.z) < 0.9 else Vector((1, 0, 0))).normalized()
            other, r = way.cross(side), thick * (1 - 0.65 * i / (len(path) - 1))
            rings += [p + side * math.cos(a) * r + other * math.sin(a) * r for a in (k * math.tau / sides for k in range(sides))]
        faces = []
        for i in range(len(path) - 1):
            for k in range(sides):
                a, b = i * sides + k, i * sides + (k + 1) % sides
                faces += [(a, a + sides, b), (b, a + sides, b + sides)]
        self.add(rings, faces, color)

    def moss(self, reach=5.4, steps=9):
        """A lumpy cushion with a ragged outline over the top of a cube."""
        r = self.random
        rows, height = [], {}
        shift = r.uniform(0, 9)
        for i in range(steps):
            for j in range(steps):
                x, y = (2 * i / (steps - 1) - 1) * reach, (2 * j / (steps - 1) - 1) * reach
                edge = max(abs(x), abs(y)) / reach
                lump = 0.55 + 0.45 * math.sin(x * 0.9 + shift) * math.cos(y * 0.8 - shift)
                z = (0.35 + 0.75 * lump) * (1 - edge**4) + 0.02
                gap = math.sin(x * 0.55 + shift * 2) + math.cos(y * 0.6 + shift) + r.uniform(-0.3, 0.3) - edge * 1.3
                height[i, j] = gap
                rows.append(Vector((x + r.uniform(-0.3, 0.3), y + r.uniform(-0.3, 0.3), z)))
        for i in range(steps - 1):
            for j in range(steps - 1):
                if sum(height[i + a, j + b] for a in (0, 1) for b in (0, 1)) < -4.6:
                    continue
                a, b, c, d = (rows[(i + p) * steps + j + q] for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)))
                self.add([a, b, c, d], [(0, 1, 2), (0, 2, 3)], r.choice(MOSS))

    def mesh(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for face, color in zip(mesh.polygons, self.colors):
            for corner in face.loop_indices:
                layer.data[corner].color = linear(color)
        mesh.color_attributes.active_color_index = mesh.color_attributes.render_color_index = 0
        material = bpy.data.materials.get("Plants") or bpy.data.materials.new("Plants")
        # The colors are on the points, so the material adds none.
        material.use_nodes = True
        material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
        mesh.materials.append(material)
        made = bpy.data.objects.new(name, mesh)
        made["channel"], made["material"] = name, "Neon" if name.endswith("Glow") else "SmoothPlastic"
        bpy.context.scene.collection.objects.link(made)
        return made


def top(seed, leaves, flowers):
    plants, glow = Piece(seed), Piece(seed)
    r = plants.random
    plants.moss()
    for _ in range(leaves):
        x, y = r.uniform(-4.9, 4.9), r.uniform(-4.9, 4.9)
        plants.leaves((x, y, 0.5), (x * 0.09, y * 0.09, 1), r.uniform(1.3, 2.7))
    for _ in range(flowers):
        x, y = r.uniform(-4, 4), r.uniform(-4, 4)
        plants.flower((x, y, 1.9), (x * 0.12, y * 0.12, 1), r.uniform(1.9, 3), glow)
    return plants, glow


def hang(seed, high, start, lows, flowers=(), size=1):
    """Stems down a side that faces +Y, from `high` to each of `lows`. `flowers` are (x, height, size) of each one."""
    plants, glow = Piece(seed), Piece(seed)
    r = plants.random
    for k, end in enumerate(lows):
        x, wave = (k + 0.5) / len(lows) * 9 - 4.5 + r.uniform(-0.7, 0.7), r.uniform(0, 6)
        path = [Vector((x, y, z)) for y, z in start]
        z = high
        while z > end:
            path.append(Vector((x + 0.7 * math.sin(z * 0.7 + wave), 0.35 + 0.2 * math.sin(z + wave), z)))
            z -= 1.3
        plants.tube(path, 0.3, VINE, 4)
        for p in path[1:]:
            if r.random() < 0.85:
                plants.leaves(p, (r.uniform(-0.6, 0.6), 1, 0.35), r.uniform(1, 1.9) * size, 4)
    for x, z, wide in flowers:
        plants.flower((x, 0.9, z), (x * 0.06, 1, 0.4), wide, glow)
    return plants, glow


def curve(points, steps):
    """A smooth line through the points."""
    found = []
    for i in range(len(points) - 1):
        a, b, c, d = points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]
        for k in range(steps):
            t = k / steps
            found.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return found + [points[-1]]


def cage():
    plants = Piece(21)
    r = plants.random
    for k in range(13):
        way, points = 1 if k % 2 else -1, []
        for i in range(21):
            u = i / 20
            radius, a = 72 * max(0, math.cos(u * math.pi / 2)) ** 0.62 + 3, k / 13 * math.tau + way * u * 1.5
            points.append(Vector((math.sin(a) * radius, math.cos(a) * radius, -2 + 88 * math.sin(u * math.pi / 2))))
        plants.tube(curve(points, 2), 1.9, VINE, 5)
        for p in points[1:]:
            plants.leaves(p, (p.x / 60, p.y / 60, 0.5), r.uniform(4, 7))
    return plants


def tree():
    wood, crown = Piece(5), Piece(6)
    r = wood.random

    def limb(start, way, length, thick, depth):
        points, p, d = [start.copy()], start.copy(), way.copy()
        for _ in range(6):
            d = (d + Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0.09))).normalized()
            p = p + d * length / 6
            points.append(p.copy())
        wood.tube(points, thick, BARK, 7 if depth == 0 else 5)
        if depth < 3:
            count = 3 if depth else 5
            for i in range(count):
                a = i / count * math.tau + r.uniform(0, 1)
                out = Vector((math.sin(a), math.cos(a), r.uniform(0.55, 0.95))).normalized()
                share = (0.55 + 0.45 * i / count) if depth else (0.6 + 0.4 * i / count)
                limb(points[round(share * 6)], out, length * (0.62 if depth else 0.72), thick * 0.5, depth + 1)
        if depth >= 2:
            for _ in range(5):
                out = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.3, 1)))
                crown.flower(points[-1] + out * 5, out, r.uniform(4, 6.5))

    limb(Vector((0, 0, -2)), Vector((0.12, 0.05, 1)).normalized(), 42, 4.6, 0)
    return wood, crown


def build():
    pieces = {}
    pieces["Top1"], pieces["Top1Glow"] = top(1, 15, 3)
    pieces["Top2"], pieces["Top2Glow"] = top(2, 19, 2)
    over = [(-3.2, 0.5), (-1.2, 0.8), (0.3, 0.4)]
    # The flowers sit together at one end, and no two stems are the same length.
    pieces["Edge"], pieces["EdgeGlow"] = hang(3, -0.6, over, (-9.5, -7, -3), [(-2.6, -1, 2.7), (-0.2, -2.6, 2), (-3.4, -4.2, 1.6)])
    pieces["Spray"], _ = hang(8, -0.6, over, (-1.5, -3.4), size=1.15)
    pieces["Vine"], pieces["VineGlow"] = hang(4, 0, [(0.35, 1)], (-8.5, -3.5), [(-2.2, -5.4, 2.4)])
    pieces["Bloom"] = Piece(7)
    pieces["Bloom"].flower((0, 0, 0), UP, 3)
    pieces["Cage"] = cage()
    pieces["Tree"], pieces["Crown"] = tree()
    return [piece.mesh(name) for name, piece in pieces.items()]


def main():
    out = os.path.join(os.path.abspath(sys.argv[-1]), "looks")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for made in build():
        print("LOOK", made.name, len(made.data.polygons), "triangles", [round(x, 1) for x in made.dimensions])
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(out, "Overgrown.glb"), export_format="GLB", export_yup=True, export_extras=True, export_vertex_color="ACTIVE"
    )


if __name__ == "__main__":
    main()
