"""What lies on the open ground of a map between the plants: three carpets of small stones, each with bits that only this kind of
ground has. src/client/GroundCover.luau lays them around the camera, turned and grown differently each time. The ground alone is
one even color from a lift, and two of its materials meet in a hard line: real ground has stones of all sizes on it, and most of
them are small (https://en.wikipedia.org/wiki/Desert_pavement).
"""

import math
import random

import bmesh
from mathutils import Vector

import rocks
from looks import mixed, usual

# What lies between the stones: the kind of its shapes, a material of Roblox and its color. Dry Dock has shells and broken coral,
# Glacier broken ice, The Crevasse splinters of its crystals, Old Fairground fallen leaves, Watch Hill flints, The Caldera
# red cinders, and Slag Works rusty scraps.
BITS = {
    "dry_dock": ("chip", "Limestone", "#d9b9a4"),
    "glacier": ("chip", "Glacier", "#b9d3e2"),
    "crevasse": ("shard", "Slate", "#b595d8"),
    "fairground": ("leaf", "Fabric", "#b8682c"),
    "watch_hill": ("chip", "Limestone", "#c6b48c"),
    "caldera": ("chip", "Basalt", "#6b5549"),
    "slag_works": ("leaf", "CorrodedMetal", "#8a5636"),
}
# How wide a carpet is, in studs of the plan: 110 in the game. A stone goes this deep, or it hovers over a hollow.
WIDE, DEEP = 44, 1.6


def around(pick):
    """A spot of the carpet: in loose groups, and fewer toward the edge, so that no carpet shows where it ends."""
    far, way = WIDE / 2 * pick.random() ** 0.62, pick.uniform(0, math.tau)
    return far * math.cos(way), far * math.sin(way) * 0.86


def hull(ball, corners):
    made = bmesh.ops.convex_hull(ball, input=[ball.verts.new(corner) for corner in corners])
    unused = {v for v in made["geom_interior"] + made["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(ball, geom=list(unused), context="VERTS")


def stone(ball, pick, x, y, size, high=1.0):
    """A broken stone, wider than high, with its foot in the ground."""
    way, corners = pick.uniform(0, math.tau), []
    for i in range(5):
        turned = way + i * math.tau / 5 + pick.uniform(-0.35, 0.35)
        out = size * pick.uniform(0.4, 0.58)
        px, py = x + out * math.cos(turned), y + out * math.sin(turned) * 0.8
        corners.append(Vector((px, py, high * size * pick.uniform(0.08, 0.3))))
        corners.append(Vector((x + (px - x) * 0.9, y + (py - y) * 0.9, -DEEP)))
    for _ in range(3):
        corners.append(
            Vector(
                (
                    x + size * pick.uniform(-0.24, 0.24),
                    y + size * pick.uniform(-0.2, 0.2),
                    high * size * pick.uniform(0.36, 0.6),
                )
            )
        )
    hull(ball, corners)


def bit(ball, pick, kind, x, y):
    size, way = pick.uniform(0.7, 1.7), pick.uniform(0, math.tau)
    if kind == "shard":  # a splinter of a crystal, leaning out of the ground
        lean = Vector((math.cos(way), math.sin(way), pick.uniform(0.7, 1.6))).normalized()
        side = lean.cross(Vector((0, 0, 1))).normalized()
        other, foot = lean.cross(side), Vector((x, y, -DEEP))
        ring = [side * (math.cos(a) * size * 0.3) + other * (math.sin(a) * size * 0.3) for a in (0, 1.4, 2.6, 3.9, 5.2)]
        long = size * 1.3 + DEEP
        hull(
            ball,
            [foot + r for r in ring]
            + [foot + lean * long + r * 0.8 for r in ring]
            + [foot + lean * (long + size * 0.6)],
        )
        return
    if kind == "chip":  # what broke off something: flatter than the stones
        stone(ball, pick, x, y, size * 1.15, 0.6)
        return
    # A flat piece that lies on one edge: a leaf, or a scrap of metal.
    corners = []
    for i in range(6):
        turned = way + i * math.tau / 6
        out = size * (pick.uniform(0.35, 0.62) if i % 3 else 0.9)
        px, py = out * math.cos(turned), out * math.sin(turned) * 0.75
        lift = (px * math.cos(way) + size * 0.6) * 0.45
        corners += [Vector((x + px, y + py, lift + 0.06 * size)), Vector((x + px * 0.9, y + py * 0.9, lift - 0.4))]
    hull(ball, corners)


def carpets(name):
    """Three carpets as (name, [(thing, material, color)]). The stones are half as far from the ground's color as the map's loose
    rocks: in the full color of the rock they were confetti."""
    kind, material, color = BITS[name]
    found = usual(name)
    color, loose = mixed(color, found["road"], 0.3), mixed(found["loose"], found["ground"], 0.5)
    made = []
    for k in range(3):
        pick = random.Random(910 + k)
        stones, bits = bmesh.new(), bmesh.new()
        for i in range(62):
            size = pick.uniform(2.9, 4.4) if i < 3 else pick.uniform(1.5, 2.6) if i < 17 else pick.uniform(0.7, 1.4)
            stone(stones, pick, *around(pick), size)
        heaps = [around(pick) for _ in range(6)]
        for i in range(14 if kind == "shard" else 44):
            hx, hy = heaps[i % 6]
            spread = pick.uniform(0, 5) ** 1.1
            way = pick.uniform(0, math.tau)
            bit(bits, pick, kind, hx + spread * math.cos(way), hy + spread * math.sin(way))
        title = f"Litter{k + 1}"
        made.append(
            (
                title,
                [
                    (rocks.finished(f"{title}_stones", stones), "Rock", loose),
                    (rocks.finished(f"{title}_{kind}", bits), material, color),
                ],
            )
        )
    return made + (lavender() if name == "fairground" else [])


def spike(ball, pick, x, y, high, lean_x, lean_y):
    """A flower stalk of lavender: a thin foot, and a thick head that ends in a point."""
    rings = []
    for share, wide in ((0.0, 0.14), (0.55, 0.3), (0.78, 0.55)):
        cx, cy, z = x + lean_x * share**1.5, y + lean_y * share**1.5, high * share
        turned = pick.uniform(0, 1)
        rings.append(
            [
                ball.verts.new((cx + wide * math.cos(turned + a), cy + wide * math.sin(turned + a), z))
                for a in (0, 2.09, 4.19)
            ]
        )
    for low, up in zip(rings, rings[1:]):
        for i in range(3):
            ball.faces.new((low[i], low[(i + 1) % 3], up[(i + 1) % 3], up[i]))
    tip = ball.verts.new((x + lean_x, y + lean_y, high))
    for i in range(3):
        ball.faces.new((rings[-1][i], rings[-1][(i + 1) % 3], tip))


# GroundCover.luau draws the carpet of a meadow this much larger than its mesh. So the mesh is that much smaller, and
# open_ground.py places it that much larger.
MEADOW_GROWN = 2.6


def lavender():
    """Three patches of lavender in flower, about 34 studs of the plan wide (85 in the game): clumps 4 to 8 game studs high,
    dense in the middle and thinner toward the edge. pieces.py gives a name that starts with Meadow to the meadows around the
    camera too (GroundCover.luau)."""
    made = []
    for k in range(3):
        pick = random.Random(940 + k)
        small = 1 / MEADOW_GROWN
        leaves, dark, pale = bmesh.new(), bmesh.new(), bmesh.new()
        spots = []
        while len(spots) < 19:
            far, way = 17 * pick.random() ** 0.75, pick.uniform(0, math.tau)
            x, y = far * math.cos(way), far * math.sin(way) * 0.85
            if all((x - a) ** 2 + (y - b) ** 2 > 11 for a, b in spots):
                spots.append((x, y))
        for number, (x, y) in enumerate(spots):
            edge = math.hypot(x, y) / 17
            wide = pick.uniform(1.9, 2.5) * (1.1 - 0.35 * edge)
            high = pick.uniform(2.6, 3.2) * (1.05 - 0.35 * edge)
            # a low cushion of gray-green leaves
            ring = [(math.cos(i * math.tau / 7), math.sin(i * math.tau / 7)) for i in range(7)]
            hull(
                leaves,
                [Vector((x + c * wide, y + s * wide, -0.7)) for c, s in ring]
                + [Vector((x + c * wide * 0.7, y + s * wide * 0.7, high * 0.36)) for c, s in ring[::2]]
                + [Vector((x, y, high * 0.5))],
            )
            head = dark if number % 3 else pale
            for i in range(8):
                way, out = i * 2.4 + pick.uniform(-0.3, 0.3), math.sqrt((i + 0.5) / 8) * wide
                ox, oy = math.cos(way) * out, math.sin(way) * out
                long = high * (1.0 - 0.3 * (out / wide) ** 2) * pick.uniform(0.85, 1.1)
                spike(head, pick, x + ox * 0.55, y + oy * 0.55, long, ox * 0.6, oy * 0.6)
        for ball in (leaves, dark, pale):
            bmesh.ops.scale(ball, verts=ball.verts, vec=(small, small, small))
        title = f"Meadow{4 + k}"
        made.append(
            (
                title,
                [
                    (rocks.finished(f"{title}_leaves", leaves), "Fabric", "#76804c"),
                    (rocks.finished(f"{title}_violet", dark), "Fabric", "#7a4fc0"),
                    (rocks.finished(f"{title}_lilac", pale), "Fabric", "#a77fe0"),
                ],
            )
        )
    return made
