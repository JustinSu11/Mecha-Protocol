"""What grows in the arena, and the scrap that fell off along its roads. Both are small, so a ground of sand gets a size and
rushes by when a mech runs: a clump of grass is as high as a pilot, a bush three times as wide, and a dead tree reaches a mech
to the knee.

Looked at before drawing: the dry grass along the road and the bushes at the foot of the cliffs in Crossout, and the small trees
on the rock in Robocraft (docs/maps/arena-critique.md has the links). Sizes are studs of the drawn map, like those in rocks.py.
"""

import math
import random

from draw import METER, Wreck, move, turn  # it loads Blender
import bmesh
from mathutils import Vector
from rocks import finished

# Dry grass is yellow, sagebrush gray green, and dead wood gray brown.
STRAW, WOOD, SAGE = "#93834F", "#584A3E", ("#6F7048", "#646843")
# What each group is made of: how many clumps of grass, bushes and trees, and the color of its bushes.
PLANTS = {
    "Grass1": (16, 0, 0, SAGE[0]),
    "Grass2": (24, 0, 0, SAGE[0]),
    "Brush1": (6, 8, 0, SAGE[0]),
    "Brush2": (5, 11, 0, SAGE[1]),
    "DeadTree1": (7, 3, 1, SAGE[1]),
    "DeadTree2": (6, 4, 2, SAGE[0]),
}


def blade(ball, foot, tip, wide):
    """A thin pyramid from the ground to its tip, seen from all sides."""
    way = (tip - foot).normalized()
    side = way.cross(Vector((0.3, 0.2, 1))).normalized() if abs(way.z) < 0.99 else Vector((1, 0, 0))
    other = way.cross(side)
    ring = [ball.verts.new(foot + (side * math.cos(a) + other * math.sin(a)) * wide) for a in (0, 2.1, 4.2)]
    end = ball.verts.new(tip)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        ball.faces.new((ring[a], ring[b], end))


def clump(ball, pick, x, y, high):
    """A clump of grass: blades that lean outward, and most of them bend over."""
    for _ in range(13):
        a, lean = pick.uniform(0, 6.28), pick.uniform(0.1, 0.75)
        out = Vector((math.cos(a), math.sin(a), 0))
        foot = Vector((x, y, -0.1)) + out * pick.uniform(0, high * 0.4)
        blade(ball, foot, foot + out * high * lean + Vector((0, 0, high * pick.uniform(0.55, 1) * (1.05 - lean * 0.5))), high * 0.05)


def bush(ball, pick, x, y, high):
    """A bush of sage: two or three round heaps that grow into each other, with twigs and leaves that stick out all around."""
    for k in range(pick.choice((2, 3, 3))):
        a, off = pick.uniform(0, 6.28), 0 if k == 0 else high * pick.uniform(0.45, 0.75)
        size = high * (1 if k == 0 else pick.uniform(0.55, 0.8))
        middle = Vector((x + math.cos(a) * off, y + math.sin(a) * off, 0))
        heap = bmesh.ops.create_icosphere(ball, subdivisions=2 if k == 0 else 1, radius=1)["verts"]
        low = [v for v in heap if v.co.z < -0.3]
        heap = [v for v in heap if v.co.z >= -0.3]
        bmesh.ops.delete(ball, geom=low, context="VERTS")
        for v in heap:
            wide = size * (0.84 + pick.uniform(-0.16, 0.14))
            v.co = middle + Vector((v.co.x * wide, v.co.y * wide, max(v.co.z, -0.1) * wide * 0.86))
        for i in range(15 if k == 0 else 8):
            up, way = pick.uniform(0.05, 1.4), i * 2.4 + pick.uniform(-0.4, 0.4)
            out = Vector((math.cos(way) * math.cos(up), math.sin(way) * math.cos(up), math.sin(up)))
            aside = Vector((pick.gauss(0, 0.5), pick.gauss(0, 0.5), pick.gauss(0.25, 0.4)))
            foot = middle + out * size * 0.66
            blade(ball, foot, foot + (out + aside).normalized() * size * pick.uniform(0.3, 0.52), size * 0.09)


def limb(ball, p, q, r0, r1):
    """A piece of a branch with four sides."""
    way = (q - p).normalized()
    side = way.cross(Vector((0.4, 1, 0.1))).normalized()
    other = way.cross(side)
    rings = [
        [ball.verts.new(at + (side * math.cos(a) + other * math.sin(a)) * r) for a in (0, 1.57, 3.14, 4.71)] for at, r in ((p, r0), (q, r1))
    ]
    for i in range(4):
        ball.faces.new((rings[0][i], rings[0][(i + 1) % 4], rings[1][(i + 1) % 4], rings[1][i]))


def branch(ball, pick, foot, way, long, thick, left):
    """A branch that bends and forks until it is thin."""
    at = foot
    for _ in range(2):
        way = (way + Vector((pick.gauss(0, 0.2), pick.gauss(0, 0.2), pick.gauss(0.03, 0.1)))).normalized()
        to = at + way * long / 2
        limb(ball, at, to, thick, thick * 0.78)
        at, thick = to, thick * 0.78
    if left == 0:
        blade(ball, at, at + way * long * 0.6, thick)
        return
    for k in range(2 if left > 2 else pick.choice((2, 3))):
        a = pick.uniform(0, 6.28)
        side = Vector((math.cos(a), math.sin(a), pick.uniform(-0.1, 0.5)))
        branch(
            ball,
            pick,
            at,
            (way * (1.1 if k == 0 else 0.7) + side * 0.75).normalized(),
            long * pick.uniform(0.6, 0.82),
            thick * 0.72,
            left - 1,
        )


def plants():
    """Each is a group of plants, as a list of its meshes and their colors: grass, bushes and wood have one of their own."""
    made = []
    for index, (name, (grass, bushes, trees, green)) in enumerate(PLANTS.items()):
        pick, spots = random.Random(300 + index), []
        kinds = ["wood"] * trees + ["sage"] * bushes + ["straw"] * grass
        apart = {"wood": 9.0, "sage": 5.0, "straw": 1.7}
        while len(spots) < len(kinds):
            kind = kinds[len(spots)]
            p = Vector((pick.gauss(0, 8 if bushes else 5.5), pick.gauss(0, 5 if bushes else 3.6)))
            if all((p - q).length > (apart[kind] + apart[other]) / 2 for q, other in zip(spots, kinds)):
                spots.append(p)
        balls = {}
        for p, kind in zip(spots, kinds):
            if kind not in balls:
                balls[kind] = bmesh.new()
            ball = balls[kind]
            if kind == "wood":
                high = pick.uniform(3.8, 5.0)
                branch(ball, pick, Vector((p.x, p.y, -0.6)), Vector((0.12, 0.06, 1)).normalized(), high, 0.12 * high, 3)
            elif kind == "sage":
                bush(ball, pick, p.x, p.y, pick.uniform(1.9, 3.3))
            else:
                clump(ball, pick, p.x, p.y, pick.uniform(1.5, 2.8))
        meshes = []
        for kind, ball in balls.items():
            bmesh.ops.triangulate(ball, faces=ball.faces)
            title = name if not meshes else f"{name}{kind.title()}"
            meshes.append((finished(title, ball), {"wood": WOOD, "sage": green, "straw": STRAW}[kind]))
        made.append((name, meshes))
    return made


def scrap(kind):
    """A few pieces that fell off a mech or a truck, 5 to 15 studs long in the game."""
    w = Wreck(f"RoadScrap{kind}", 70 + kind, METER)
    pick = w.random
    lies = lambda x, y, z, tip=18: (
        move(x, y, z) @ turn(pick.uniform(0, 360)) @ turn(pick.uniform(-tip, tip), "X") @ turn(pick.uniform(-tip, tip), "Y")
    )
    paint = ("sage", "ochre", "red")[kind - 1]
    if kind == 1:  # armor plates
        w.box(paint, "patched", (4.6, 2.6, 0.35), lies(0, 0, 0.5), (0.9, 0.8), cut=0.12)
        w.box(paint, "split", (2.8, 2.2, 0.3), lies(3.4, 2.2, 0.25, 9), (0.8, 0.9), cut=0.1)
        w.box("slate", "machine", (1.9, 1.2, 1.0), lies(-2.6, 1.8, 0.3), (0.8, 0.8), cut=0.1)
    elif kind == 2:  # a girder, a drum and a tire
        frame = lies(0, 0, 0.55, 8)
        for z, high, thick in ((-0.4, 0.12, 0.9), (0.4, 0.12, 0.9), (0, 0.8, 0.14)):
            w.box("slate", "steel", (5.2, thick, high), frame @ move(0, 0, z))
        w.tube(paint, "calm", [(0.62, -0.95), (0.62, 0.95)], lies(3, 1.6, 0.5, 5) @ turn(90, "X"), 2, 6, caps="steel")
        w.tube("slate", "machine", [(0.55, 0), (0.95, 0.1), (0.95, 0.55), (0.55, 0.65)], lies(-2.4, -1.7, 0, 6), 3, 5)
        w.tube("slate", "machine", [(0.55, 0), (0.55, 0.65)], move(-2.4, -1.7, 0), 3, 5, inside=True)
    else:  # a piece of a leg, and what it was full of
        frame = lies(0, 0, 0.8, 12)
        w.box(paint, "armor", (3.6, 1.9, 1.7), frame, (0.84, 0.8), cut=0.16)
        w.tube("slate", "machine", [(0.75, -1.05), (0.75, 1.05)], frame @ move(2, 0, 0) @ turn(90, "X"), 3, 4, caps="steel")
        for k in range(4):
            p = frame @ Vector((-1.7, -0.6 + k * 0.4, 0))
            w.pipe("slate", "calm", p, p + Vector((pick.uniform(-1.9, -1), pick.uniform(-0.8, 0.8), -0.7)), 0.13, 1, 4)
        w.box(paint, "calm", (1.7, 1.3, 0.25), lies(-2.6, 2.1, 0.2, 9), (0.9, 0.7), cut=0.08)
    for _ in range(6):
        size = pick.uniform(0.25, 0.7)
        w.box("slate", "steel", (size * 1.6, size, size * 0.4), lies(pick.gauss(0, 3), pick.gauss(0, 2.4), 0.1), (0.8, 0.9))
    return w
