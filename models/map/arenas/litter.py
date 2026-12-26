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
    "caldera": ("chip", "Basalt", "#4b4244"),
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
    return made + (lavender() if name == "fairground" else chalk_flowers() if name == "watch_hill" else [])


def chalk_flowers():
    """Three patches of long grass in flower for the meadows of Watch Hill, about as wide as the lavender: poppies, ox-eye
    daisies and yellow flowers as on the South Downs, each patch mostly of one kind, dense in clumps and ragged at the edge.
    A head is a shallow cup, 4 to 6 game studs over the ground."""
    made = []
    reds, whites, yellows = "#d8432c", "#f2ecdc", "#efc52f"
    for k, color in enumerate((reds, whites, yellows)):
        pick = random.Random(970 + k)
        small = 1 / MEADOW_GROWN
        blades, heads, hearts = bmesh.new(), bmesh.new(), bmesh.new()
        clumps = []
        while len(clumps) < 9:
            far, way = 20 * pick.random() ** 0.65, pick.uniform(0, math.tau)
            x, y = far * math.cos(way), far * math.sin(way) * 0.75
            if all((x - a) ** 2 + (y - b) ** 2 > 30 for a, b in clumps):
                clumps.append((x, y))
        for x, y in clumps:
            for _ in range(16):
                ox, oy = pick.gauss(0, 1.5), pick.gauss(0, 1.5)
                tip = (x + ox * 1.7, y + oy * 1.7, pick.uniform(0.9, 2.1))
                needle(blades, (x + ox, y + oy, -2.0), tip, 0.3)
            for _ in range(11):
                ox, oy = pick.gauss(0, 2.2), pick.gauss(0, 2.2)
                top = Vector((x + ox, y + oy, pick.uniform(1.5, 2.4)))
                needle(blades, (top.x, top.y, -2.0), (top.x, top.y, top.z), 0.14)
                wide, turned = pick.uniform(0.6, 1.0), pick.uniform(0, math.tau)
                under = heads.verts.new(top + Vector((0, 0, -0.25)))
                ring = [
                    heads.verts.new(
                        top
                        + Vector((math.cos(turned + i * math.tau / 6), math.sin(turned + i * math.tau / 6), 0))
                        * wide
                        * (1.0 if i % 2 else 0.72)
                        + Vector((0, 0, pick.uniform(0.0, 0.3)))
                    )
                    for i in range(6)
                ]
                middle = heads.verts.new(top + Vector((0, 0, 0.12)))
                for i in range(6):
                    heads.faces.new((ring[(i + 1) % 6], ring[i], under))
                    heads.faces.new((ring[i], ring[(i + 1) % 6], middle))
                button = [
                    hearts.verts.new(top + Vector((math.cos(a) * wide * 0.3, math.sin(a) * wide * 0.3, 0.14)))
                    for a in (0, 2.09, 4.19)
                ]
                tip = hearts.verts.new(top + Vector((0, 0, 0.42)))
                for i in range(3):
                    hearts.faces.new((button[i], button[(i + 1) % 3], tip))
        for ball in (blades, heads, hearts):
            bmesh.ops.scale(ball, verts=ball.verts, vec=(small, small, small))
        title = f"Meadow{4 + k}"
        made.append(
            (
                title,
                [
                    (rocks.finished(f"{title}_grass", blades), "Fabric", "#63a032"),
                    (rocks.finished(f"{title}_petals", heads), "Fabric", color),
                    (rocks.finished(f"{title}_hearts", hearts), "Fabric", "#c9961f" if k == 1 else "#4a3a22"),
                ],
            )
        )
    return made


def needle(ball, foot, top, wide):
    """A thin stalk or leaf: three sides from its foot to a point."""
    ring = [
        ball.verts.new((foot[0] + wide * math.cos(a), foot[1] + wide * math.sin(a), foot[2])) for a in (0, 2.09, 4.19)
    ]
    tip = ball.verts.new(top)
    for i in range(3):
        ball.faces.new((ring[i], ring[(i + 1) % 3], tip))


def head(ball, pick, foot, long, wide, bend):
    """A slim, slightly bent head of flowers: it swells above its foot and runs out in a point."""
    low = ball.verts.new(foot)
    turned = pick.uniform(0, 2)
    ring = [
        ball.verts.new(
            (
                foot[0] + bend[0] * 0.3 + wide * math.cos(turned + a),
                foot[1] + bend[1] * 0.3 + wide * math.sin(turned + a),
                foot[2] + long * 0.4,
            )
        )
        for a in (0, 2.09, 4.19)
    ]
    tip = ball.verts.new((foot[0] + bend[0], foot[1] + bend[1], foot[2] + long))
    for i in range(3):
        ball.faces.new((ring[(i + 1) % 3], ring[i], low))
        ball.faces.new((ring[i], ring[(i + 1) % 3], tip))


# GroundCover.luau draws the carpet of a meadow this much larger than its mesh. So the mesh is that much smaller, and
# open_ground.py places it that much larger.
MEADOW_GROWN = 2.6


def bush(ball, pick, x, y, wide, long, high):
    """A low dome of leaves with a lumpy top. Its skirt goes deep, so it neither floats nor drowns where the ground rolls."""
    turned = pick.uniform(0, math.tau)
    rings = []
    for far, z in ((0.85, -2.5), (1.0, high * 0.45), (0.62, high * 0.85)):
        ring = []
        for i in range(7):
            a = math.tau * i / 7
            lump = pick.uniform(0.82, 1.18)
            u, v = math.cos(a) * wide * far * lump, math.sin(a) * long * far * lump
            at = (x + u * math.cos(turned) - v * math.sin(turned), y + u * math.sin(turned) + v * math.cos(turned))
            ring.append(ball.verts.new((*at, z * pick.uniform(0.88, 1.12))))
        rings.append(ring)
    top = ball.verts.new((x, y, high))
    for low, up in zip(rings, rings[1:]):
        for i in range(7):
            ball.faces.new((low[i], low[(i + 1) % 7], up[(i + 1) % 7], up[i]))
    for i in range(7):
        ball.faces.new((rings[-1][i], rings[-1][(i + 1) % 7], top))


def spike(ball, pick, foot, top):
    """A slim spike of flowers, five times as long as it is wide: from a point inside the leaves over a thin neck to a
    full head and its tip."""
    foot, top = Vector(foot), Vector(top)
    long = top - foot
    side = long.orthogonal().normalized()
    other = long.normalized().cross(side)
    turned = pick.uniform(0, 2)
    low, mid, tip = ball.verts.new(foot), [], ball.verts.new(top)
    rings = []
    for at, wide in ((0.5, 0.1), (0.85, 0.085)):
        c, r = foot + long * at, long.length * wide
        rings.append(
            [
                ball.verts.new(c + (side * math.cos(turned + a) + other * math.sin(turned + a)) * r)
                for a in (0, 2.09, 4.19)
            ]
        )
    for i in range(3):
        j = (i + 1) % 3
        ball.faces.new((rings[0][j], rings[0][i], low))
        ball.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        ball.faces.new((rings[1][i], rings[1][j], tip))


def lavender():
    """Three patches of lavender in flower, about 40 studs of the plan wide (100 in the game): clumps with a low dome of
    gray-green leaves and many slim spikes that start inside it, in three shapes: round, a long cushion and a taller
    tuft. pieces.py gives a name that starts with Meadow to the meadows around the camera too (GroundCover.luau)."""
    made = []
    for k in range(3):
        pick = random.Random(940 + k)
        small = 1 / MEADOW_GROWN
        leaves, dark, pale = bmesh.new(), bmesh.new(), bmesh.new()
        spots = []
        while len(spots) < 16:
            far, way = 21 * pick.random() ** 0.7, pick.uniform(0, math.tau)
            x, y = far * math.cos(way), far * math.sin(way) * 0.8
            if all((x - a) ** 2 + (y - b) ** 2 > 20 for a, b in spots):
                spots.append((x, y))
        for number, (x, y) in enumerate(spots):
            edge = math.hypot(x, y) / 21
            size = pick.uniform(0.75, 1.3) * (1.1 - 0.3 * edge)
            flower = dark if number % 3 else pale
            wide, long, high = ((2.2, 2.2, 3.2), (3.0, 1.9, 2.7), (1.7, 1.7, 4.0))[number % 3]
            wide, long, high = wide * size, long * size, high * size
            bush(leaves, pick, x, y, wide, long, high)
            for i in range(13):
                way, out = i * 2.4 + pick.uniform(-0.3, 0.3), math.sqrt((i + 0.5) / 13)
                ox, oy = math.cos(way) * out, math.sin(way) * out
                foot = (x + ox * wide * 0.45, y + oy * long * 0.45, high * 0.35)
                up = (high * 0.65 + size * pick.uniform(2.6, 3.8)) * (1.05 - 0.25 * out**2)
                spike(flower, pick, foot, (foot[0] + ox * 2.0 * size, foot[1] + oy * 2.0 * size, foot[2] + up))
            for i in range(11):  # leaf tips that stick out of the dome, so its outline is ragged
                way = i * math.tau / 11 + pick.uniform(-0.3, 0.3)
                up = high * pick.uniform(0.25, 1.1)
                out = 1.45 - 0.55 * up / high
                tip = (x + math.cos(way) * wide * out, y + math.sin(way) * long * out, up)
                foot = (x + math.cos(way) * wide * 0.6, y + math.sin(way) * long * 0.6, up * 0.3 - 0.5)
                needle(leaves, foot, tip, 0.45)
        for ball in (leaves, dark, pale):
            bmesh.ops.scale(ball, verts=ball.verts, vec=(small, small, small))
        title = f"Meadow{4 + k}"
        dome = rocks.finished(f"{title}_leaves", leaves)
        dome.data.set_sharp_from_angle(angle=math.radians(65))  # soft cushions, not cut stones
        made.append(
            (
                title,
                [
                    (dome, "Fabric", "#8b9478"),
                    (rocks.finished(f"{title}_violet", dark), "Fabric", "#806ab4"),
                    (rocks.finished(f"{title}_lilac", pale), "Fabric", "#a795d2"),
                ],
            )
        )
    return made
