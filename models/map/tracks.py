"""What the mechs left on the open ground: the footprints of one that walked over it, the marks of one that drove, the earth they
pushed to the sides of the roads, and spots of oil and soot. Footprints and marks run in long rows (put_tracks in arena_places.py), so the ground tells that something as large as a player's mech was there before.

Looked at before drawing: the long tracks that lead the eye along the roads of Mad Max (docs/maps/arena-critique.md has the
link). A foot is 32 studs long and 22 wide in the game, as that of a mech of normal size, and a step 60. Sizes here are studs of the drawn
map, like those in rocks.py.
"""

import math
import random

import draw  # noqa: F401  It loads Blender.
import bmesh
import numpy as np
from mathutils import Vector, noise
from rocks import FOOT, FOOT_BARS, finished, outside_foot
from skimage import measure

# A foot is this long, a step goes this far ahead, and each foot comes down this far beside the line.
LONG, STEP, BESIDE = 12.8, 24, 11
# A piece of a drive's marks is this long. Each of its two tracks is this wide, and this far from the middle.
PIECE, WIDE, APART = 36, 5.6, 9
# A ridge of earth beside a road is this long.
BANK = 40


def outline(grown=0.0):
    """The line around a foot (rocks.py), or one this much outside of it, in even steps."""
    axis = np.linspace(-15, 15, 151)
    line = max(measure.find_contours(outside_foot(*np.meshgrid(axis, axis)), grown), key=len)[:-1]
    line = np.c_[line[:, 1], line[:, 0]] * (axis[1] - axis[0]) + axis[0]
    along = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[line, line[:1]], axis=0).T))]
    closed, steps = np.r_[line, line[:1]], np.linspace(0, along[-1], 65)[:-1]
    return [Vector((np.interp(s, along, closed[:, 0]), np.interp(s, along, closed[:, 1]), 0)) for s in steps]


def footprints():
    """Two steps, left and right: the flat floor of each, the darker bars that its sole pressed into it, and the earth around it
    that was pushed up."""
    rim, hole, deep = bmesh.new(), bmesh.new(), bmesh.new()
    size, pick, foot = LONG / 20, random.Random(5), outline()
    around = outline(3.4)
    for side in (1, -1):
        turned = math.radians(side * 5)
        middle = Vector((-side * STEP / 2, side * BESIDE, 0))

        def put(p, z=0.0, turned=turned, middle=middle):
            x, y = p.x * math.cos(turned) - p.y * math.sin(turned), p.x * math.sin(turned) + p.y * math.cos(turned)
            return middle + Vector((x * size, y * size, z))

        hole.faces.new([hole.verts.new(put(p, 0.26)) for p in foot])
        for ahead in FOOT_BARS:
            wide = next(wide for at, long, wide in FOOT if abs(ahead - at) < long) - 1.3
            ends = [(-0.75, -wide), (0.75, -wide * pick.uniform(0.85, 1)), (0.75, wide), (-0.75, wide * pick.uniform(0.85, 1))]
            deep.faces.new([deep.verts.new(put(Vector((ahead + x, y, 0)), 0.32)) for x, y in ends])
        rows = []
        for p in foot:
            far = min(around, key=lambda q: (q - p).length_squared) - p  # from the edge of the hole to the foot of the rim
            rough = noise.noise(p * 0.5 + Vector((side * 9, 0, 0)))
            high = max(0.0, 0.42 + rough * 0.7 + pick.uniform(-0.06, 0.06))  # none where the ground was soft
            wide = 0.7 + high * 0.55
            rows.append(
                [put(p, 0.2), put(p + far * 0.22, 0.2 + high), put(p + far * 0.55 * wide, 0.12 + high * 0.55), put(p + far * wide, -0.5)]
            )
        verts = [[rim.verts.new(p) for p in row] for row in rows]
        for row, other in zip(verts, verts[1:] + verts[:1]):
            for k in range(3):
                rim.faces.new((row[k], row[k + 1], other[k + 1], other[k]))
        for _ in range(10):  # clods that flew out
            a, far, s = pick.uniform(0, 6.28), pick.uniform(13, 17), pick.uniform(0.2, 0.5)
            spot = put(Vector((math.cos(a) * far, math.sin(a) * far * 0.85, 0)), s * 0.2)
            corners = [rim.verts.new(spot + Vector([pick.uniform(-1, 1) * s for _ in range(3)])) for _ in range(9)]
            hull = bmesh.ops.convex_hull(rim, input=corners)
            gone = {v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
            bmesh.ops.delete(rim, geom=list(gone), context="VERTS")
    return [(rim, "clod"), (hole, "print"), (deep, "deep")]


def treads(ends):
    """A piece of the marks of two wide tracks: a worn strip with ragged edges, the dark bars that its plates pressed into it, and
    a low ridge of earth along each side. The last piece of a row `ends`: it gets thinner toward +X and is gone."""
    strip, bars, ridge, pick = bmesh.new(), bmesh.new(), bmesh.new(), random.Random(8 + ends)
    count = 22
    for side in (-1, 1):
        # Both ends of a piece are as wide, so the next one goes on where it stops.
        edges = [0] + [pick.uniform(-0.5, 0.35) for _ in range(count - 1)] + [0]
        half = [(WIDE / 2 + e) * (max(0.12, 1 - (i / count) ** 1.6) if ends else 1) for i, e in enumerate(edges)]
        rows = [
            [strip.verts.new(((i / count - 0.5) * PIECE, side * APART + h * k * 1.0, 0.24)) for k in (-1, 1)] for i, h in enumerate(half)
        ]
        for a, b in zip(rows, rows[1:]):
            strip.faces.new((a[0], b[0], b[1], a[1]))
        for i in range(count):
            share = (i + 0.5) / count
            if pick.random() < (share * 1.2 if ends else 0.06):
                continue
            x, wide, thick = (share - 0.5) * PIECE, min(half[i], half[i + 1]) * pick.uniform(0.78, 0.97), pick.uniform(0.3, 0.44)
            slant = pick.uniform(-0.12, 0.12)
            corners = (
                (-thick - slant, -wide),
                (thick - slant, -wide),
                (thick + slant, wide),
                (-thick + slant, wide * pick.uniform(0.8, 1)),
            )
            bars.faces.new([bars.verts.new((x + a, side * APART + b, 0.3)) for a, b in corners])
        for edge in (-1, 1):
            rows = []
            for i in range(17):
                x = (i / 16 - 0.5) * PIECE
                y = side * APART + edge * (WIDE / 2 + 0.35)
                # The same height at both ends of the piece, or the next one doesn't meet it.
                high = 0.34 + 0.55 * noise.noise(Vector((i * 0.7, side * 4 + edge * 2, 3 + ends))) * math.sin(math.pi * i / 16)
                high *= max(0, 1 - 1.3 * i / 16) if ends else 1
                rows.append([(x, y - 0.55, -0.1), (x, y + edge * 0.1, 0.05 + max(high, 0)), (x, y + 0.75, -0.15)])
            verts = [[ridge.verts.new(p) for p in row] for row in rows]
            for a, b in zip(verts, verts[1:]):
                for k in range(2):
                    ridge.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    return [(strip, "worn"), (bars, "print"), (ridge, "clod")]


def bank(seed):
    """Earth that the mechs pushed to the side of a road: a low ridge, 100 studs long in the game and 2 to 4 high, which is gone at
    both ends, with clods on its slopes."""
    shape, pick, count = bmesh.new(), random.Random(seed), 34
    rows = []
    for i in range(count + 1):
        share = i / count
        high = 1.35 * math.sin(math.pi * share) ** 0.55 * (1 + 0.55 * noise.noise(Vector((share * 7, seed, 0))))
        bend = 1.6 * noise.noise(Vector((share * 2.6, seed, 5)))
        wide = 0.7 + 0.3 * high
        ridge = ((-3.6, -0.9), (-1.7, 0.42), (-0.5, 0.95), (0.5, 0.9), (2.2, 0.35), (4.8, -0.9))
        rows.append(
            [
                shape.verts.new(
                    (
                        (share - 0.5) * BANK,
                        y * wide + bend,
                        high * z * (1 + 0.75 * noise.noise(Vector((share * 23, y * 2, seed))) if z > 0 else 1),
                    )
                )
                for y, z in ridge
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for k in range(len(a) - 1):
            shape.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    for _ in range(38):
        s = pick.uniform(0.25, 1.0) ** 1.4
        spot = Vector((pick.uniform(-0.46, 0.46) * BANK, pick.gauss(0.6, 2.6), s * 0.3))
        clod = [shape.verts.new(spot + Vector([pick.uniform(-1, 1) * s for _ in range(3)])) for _ in range(9)]
        hull = bmesh.ops.convex_hull(shape, input=clod)
        gone = {v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
        bmesh.ops.delete(shape, geom=list(gone), context="VERTS")
    return [(shape, "clod")]


def blot(where, middle, size, seed, up, rough=0.35, rays=0.0):
    """A flat spot with a ragged edge, `size` studs from its middle. With `rays` it is torn into long tongues, as by a blast."""
    count, points = 44, []
    for i in range(count):
        a = 2 * math.pi * i / count
        p = Vector((math.cos(a), math.sin(a), seed))
        far = size * (1 + rough * noise.noise(p * 1.3) + rough * 0.6 * noise.noise(p * 3.1) + rays * abs(noise.noise(p * 7.7)) ** 1.5 * 2)
        points.append((middle[0] + math.cos(a) * far * 1.15, middle[1] + math.sin(a) * far * 0.85))
    where.faces.new([where.verts.new((*p, up)) for p in points])


def spill():
    """Oil that somebody lost on the road: a puddle, 60 studs wide in the game, and the drops from there to where it went."""
    wet, thick, pick = bmesh.new(), bmesh.new(), random.Random(4)
    blot(wet, (0, 0), 9.5, 2, 0.24)
    blot(thick, (-1.2, 0.6), 5.6, 7, 0.32)
    for i in range(9):
        blot(
            wet,
            (12 + i * 2.6 + pick.uniform(-0.8, 0.8), 0.5 + i * 0.34 + pick.uniform(-1.4, 1.4)),
            pick.uniform(0.5, 1.7) * (1 - i / 14),
            i,
            0.24,
        )
    return [(wet, "print"), (thick, "deep")]


def scorch():
    """Where something blew up on the road: black tongues around a black middle, 70 studs wide in the game."""
    burnt, black = bmesh.new(), bmesh.new()
    blot(burnt, (0, 0), 8.6, 5, 0.24, 0.3, 1.5)
    blot(black, (0, 0), 4.6, 9, 0.32, 0.3, 1.3)
    return [(burnt, "print"), (black, "deep")]


def marks():
    """The pieces, each as its name and its meshes with their paints. wrecks.luau gives them the color of the ground they lie on."""
    made = []
    pieces = {
        "Footprints": footprints(),
        "Treads": treads(False),
        "TreadsEnd": treads(True),
        "Bank1": bank(1),
        "Bank2": bank(2),
        "Spill": spill(),
        "Scorch": scorch(),
    }
    for name, meshes in pieces.items():
        things = []
        for shape, paint in meshes:
            bmesh.ops.triangulate(shape, faces=shape.faces)
            shape.normal_update()
            if sum(f.normal.z * f.calc_area() for f in shape.faces) < 0:
                bmesh.ops.reverse_faces(shape, faces=shape.faces)
            things.append((finished(f"{name}{paint.title()}", shape), paint))
        made.append((name, things))
    return made
