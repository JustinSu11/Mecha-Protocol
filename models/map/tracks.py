"""What the mechs left on the open ground: the earth they pushed to the sides of the roads, and spots of oil and soot. Footprints run in
long rows (put_tracks in arena_places.py), so the ground tells that something as large as a player's mech was there before. They and the
ruts are pressed into the ground itself (arena_ground.luau), because a mesh of a footprint looks like a lid on the sand, and one of drive
marks like boards. LONG, STEP and BESIDE are the footprints'.

Looked at before drawing: the long tracks that lead the eye along the roads of Mad Max (docs/maps/arena-critique.md has the
link). A foot is 32 studs long and 22 wide in the game, as that of a mech of normal size, and a step 60. Sizes here are studs of the drawn
map, like those in rocks.py.
"""

import math
import random

import draw  # noqa: F401  It loads Blender.
import bmesh
from mathutils import Vector, noise
from rocks import finished

# A foot is this long, a step goes this far ahead, and each foot comes down this far beside the line.
LONG, STEP, BESIDE = 12.8, 24, 11
# A ridge of earth beside a road is this long.
BANK = 40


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
    blot(wet, (0, 0), 9.5, 2, 0.24, 0.6, 0.3)
    blot(thick, (-1.2, 0.6), 4.6, 7, 0.32, 0.55)
    for i in range(9):
        blot(
            wet,
            (12 + i * 2.6 + pick.uniform(-0.8, 0.8), 0.5 + i * 0.34 + pick.uniform(-1.4, 1.4)),
            pick.uniform(0.5, 1.7) * (1 - i / 14),
            i,
            0.24,
        )
    return [(wet, "oil"), (thick, "soak")]


def scorch():
    """Where something blew up on the road: burnt tongues around a darker middle, 70 studs wide in the game."""
    burnt, black = bmesh.new(), bmesh.new()
    blot(burnt, (0, 0), 8.6, 5, 0.24, 0.3, 1.5)
    blot(black, (0, 0), 4.6, 9, 0.32, 0.3, 1.3)
    return [(burnt, "oil"), (black, "soak")]


def marks():
    """The pieces, each as its name and its meshes with their paints. wrecks.luau gives them the color of the ground they lie on."""
    made = []
    pieces = {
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
