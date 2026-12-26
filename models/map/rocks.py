"""The rocks that a mech hides behind: weathered towers and walls of layered stone, as in Monument Valley and Bryce Canyon.
Their thin layers and the ledges between them show how large they are. Only nature is bigger than a mech in the arena, and
the dead giants (docs/maps/arena-scale.md).

Sizes are studs of the drawn map, where a mech of normal size is 40 high and the biggest 132. They have no picture of their
own: they take the rock of the cliffs.
"""

import math
import random

from draw import move  # it loads Blender
import bmesh
import bpy
from mathutils import Vector, noise

# Along, across and up. A butte and a fin hide the biggest mech, a wall and a stack one of normal size. A mech of normal
# size walks through the arch.
ROCKS = {"Butte": (150, 120, 150), "Fin": (190, 52, 142), "Wall": (150, 44, 58), "Stack": (58, 50, 74), "Arch": (170, 46, 112)}
AROUND = 64


def rock(name, seed):
    """A tower of layers. Each layer is as wide as it was hard: some stand out as a ledge, soft ones form a notch."""
    pick = random.Random(seed)
    long, wide, high = ROCKS[name]
    shift = Vector((seed * 13.7, seed * 5.1, 0))
    layers, z = [], 0.0  # where each layer starts, and how far it stands out
    while z < 1:
        layers.append((z, pick.choice((0.0, 0.015, 0.03, 0.05, -0.04)) + pick.uniform(-0.01, 0.01)))
        z += pick.uniform(0.035, 0.12)
    layers.append((1.0, 0.0))
    rings = []  # height and how wide the rock is there: two for each layer, so its edge is sharp
    for (low, out), (up, _) in zip(layers, layers[1:]):
        rings += [(low + 0.004, out), (up - 0.004, out - 0.012)]
    ball = bmesh.new()
    grid = []
    for k, (t, out) in enumerate(rings):
        foot = 0.26 * max(0, 1 - t / 0.2) ** 1.6  # stones that fell down lie around its foot
        row = []
        for i in range(AROUND):
            a = 2 * math.pi * i / AROUND
            way = Vector((math.cos(a), math.sin(a), 0))
            # Between a circle and a box, so it has sides.
            square = (abs(way.x) ** 3.2 + abs(way.y) ** 3.2) ** (-1 / 3.2)
            broad = noise.noise(way * 1.3 + shift + Vector((0, 0, t * 0.9))) * 0.24
            cracks = -abs(noise.noise(way * 4.2 + shift + Vector((0, 0, t * 0.35)))) * 0.24 + 0.06
            # Each layer broke off along lines of its own, so its edge isn't the same curve as the next one's.
            rough = noise.noise(way * 9 + shift + Vector((0, 0, k // 2 * 3.7))) * 0.07
            lean = 1 - 0.16 * t
            r = square * (lean + broad + cracks + rough + out + foot)
            crumbled = noise.noise(way * 2.4 + shift * 2) * 0.07 * max(0, t - 0.8) / 0.2  # its top edge isn't level
            row.append(ball.verts.new((way.x * r * long / 2, way.y * r * wide / 2, (t + crumbled) * high)))
        grid.append(row)
    for low, up in zip(grid, grid[1:]):
        for i in range(AROUND):
            j = (i + 1) % AROUND
            ball.faces.new((low[i], low[j], up[j], up[i]))
    # A top with a few steps of its own, which get rounder toward the middle.
    last = grid[-1]
    for share, up in ((0.86, 0.01), (0.8, 0.034), (0.55, 0.04), (0.5, 0.062), (0.2, 0.066), (0.02, 0.066)):
        ring = []
        for i, v in enumerate(grid[-1]):
            a = 2 * math.pi * i / AROUND
            even = share * (1 + noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, share * 9))) * 0.25)
            ring.append(ball.verts.new((v.co.x * even, v.co.y * even, v.co.z + (high * (1 + up) - v.co.z) * min(1, (1 - share) * 2.2))))
        for i in range(AROUND):
            j = (i + 1) % AROUND
            ball.faces.new((last[i], last[j], ring[j], ring[i]))
        last = ring
    ball.faces.new(last)
    bmesh.ops.triangulate(ball, faces=ball.faces)
    return finished(name, ball)


def layered(seed, thin=0.035, thick=0.12):
    """How far the stone stands out at each height from 0 to 1: a hard layer forms a ledge, a soft one a notch."""
    pick, layers, z = random.Random(seed), [], 0.0
    while z < 1.2:
        layers.append((z, pick.choice((0.0, 0.05, 0.09, 0.13, -0.08)) + pick.uniform(-0.02, 0.02)))
        z += pick.uniform(thin, thick)

    def out(t):
        for (_, a), (up, _) in zip(layers, layers[1:]):
            if t < up:
                return a
        return 0.0

    return out


def arch(seed=29):
    """A bridge of stone that the wind left standing, as in Arches National Park."""
    long, wide, high = ROCKS["Arch"]
    shift, out = Vector((seed * 13.7, seed * 5.1, 0)), layered(seed, 0.03, 0.08)
    ball, grid = bmesh.new(), []
    along, around = 72, 28
    for i in range(along + 1):
        s = i / along
        a = math.pi * s
        # The path of its middle: two legs that lean toward each other and a flat back.
        x = -math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)) * long * 0.38
        z = abs(math.sin(a)) ** 0.62 * high * 0.8
        a2 = min(math.pi, a + 0.02)
        x2, z2 = -math.copysign(abs(math.cos(a2)) ** 0.62, math.cos(a2)) * long * 0.38, abs(math.sin(a2)) ** 0.62 * high * 0.8
        if i == along:
            tangent = Vector((0, 0, -1))
        elif i == 0:
            tangent = Vector((0, 0, 1))
        else:
            tangent = Vector((x2 - x, 0, z2 - z)).normalized()
        normal = Vector((-tangent.z, 0, tangent.x))
        leg = abs(math.cos(a)) ** 1.6
        thick = high * (0.18 + 0.07 * leg) * (1 + 0.12 * math.sin(s * 9 + 1))
        deep = wide * 0.5 * (0.78 + 0.34 * leg)
        row = []
        for j in range(around):
            b = 2 * math.pi * j / around
            c, d = math.cos(b), math.sin(b)
            square = (abs(c) ** 3.4 + abs(d) ** 3.4) ** (-1 / 3.4)
            p = Vector((x, 0, z)) + normal * c * square * thick + Vector((0, 1, 0)) * d * square * deep
            level = p.z / high
            n = noise.noise(p * 0.035 + shift) * 0.34 + noise.noise(p * 0.11 + shift) * 0.13
            foot = 0.5 * max(0, 1 - level / 0.16) ** 1.7
            grow = 1 + n + out(level) + foot
            q = Vector((x + (p.x - x) * (grow if leg > 0.4 else 1 + n * 0.6), p.y * grow, z + (p.z - z) * (1 + n * 0.7)))
            row.append(ball.verts.new((q.x, q.y, max(q.z, -2.0))))
        grid.append(row)
    for low, up in zip(grid, grid[1:]):
        for j in range(around):
            k = (j + 1) % around
            ball.faces.new((low[j], up[j], up[k], low[k]))
    bmesh.ops.triangulate(ball, faces=ball.faces)
    bmesh.ops.recalc_face_normals(ball, faces=ball.faces)
    return finished("Arch", ball)


def track():
    """The footprint of a mech with three toes, 20 studs long: earth that was pushed up around it. It lies on the ground and
    takes its color."""
    toes = [(Vector((-2, 0)), 6.0, 5.2, 0.0)]
    toes += [(Vector((math.cos(a) * 6, math.sin(a) * 6)), 4.6, 2.2, a) for a in (math.radians(b) for b in (-34, 0, 34))]

    def outside(x, y):
        """How far a place is outside of the foot, about 0 at its edge."""
        found = 9.0
        for middle, long, wide, a in toes:
            q = Vector((x, y)) - middle
            u, v = q.x * math.cos(a) + q.y * math.sin(a), q.y * math.cos(a) - q.x * math.sin(a)
            found = min(found, (math.hypot(u / long, v / wide) - 1) * min(long, wide))
        return found

    size, count = 15.0, 38
    ground = bmesh.new()
    grid = []
    for i in range(count + 1):
        for j in range(count + 1):
            x, y = (i / count - 0.5) * 2 * size, (j / count - 0.5) * 2 * size
            d = outside(x, y)
            rough = noise.noise(Vector((x * 0.7, y * 0.7, 0)))
            rim = 1.5 * math.exp(-(((d - 1.1) / 0.9) ** 2)) * (1 + rough * 0.8)
            z = 0.14 + rough * 0.05 if d < 0 else 0.14 + rim - max(0, d - 2) * 0.35
            grid.append(ground.verts.new((x, y, max(z, -0.6))))
    row = count + 1
    for i in range(count):
        for j in range(count):
            four = [grid[i * row + j], grid[(i + 1) * row + j], grid[(i + 1) * row + j + 1], grid[i * row + j + 1]]
            if max(v.co.z for v in four) > -0.5:
                ground.faces.new(four)
    for v in [v for v in ground.verts if not v.link_faces]:
        ground.verts.remove(v)
    bmesh.ops.triangulate(ground, faces=ground.faces)
    return finished("Track", ground)


def finished(name, shape):
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    mesh.uv_layers.new(name="UVMap")
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(30))
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def rocks():
    return [rock(name, 3 + 4 * k) for k, name in enumerate(ROCKS) if name != "Arch"] + [arch(), track()]


def solids(name, frame, size):
    """The boxes of a rock, a little smaller than the rock, for the checks of the ways and the cover."""
    long, wide, high = (a * b for a, b in zip(ROCKS[name], size))
    if name != "Arch":
        return [{"shape": "Block", "size": [long * 0.88, wide * 0.88, high], "frame": frame @ move(0, 0, high / 2)}]
    legs = [
        {"shape": "Block", "size": [long * 0.26, wide * 0.88, high * 0.7], "frame": frame @ move(x * long * 0.36, 0, high * 0.35)}
        for x in (-1, 1)
    ]
    return [*legs, {"shape": "Block", "size": [long * 0.8, wide * 0.8, high * 0.34], "frame": frame @ move(0, 0, high * 0.83)}]
