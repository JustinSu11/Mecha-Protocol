"""Models the wrecks of the arena: python wrecks.py -- <out folder>

Every wreck is a function that adds pieces to a Wreck (draw.py). Sizes are studs, z is up, and the middle of the ground under
the wreck is the origin. They stand in the game GROW times as large, so a mech of 100 studs is 40 here, and a pilot is 2.

The mechs are the giants. Justin on 2026-12-24: "pilots should feel that their mechs are larger than life ... those things
should feel like it would be crushed by our mechs". So whatever people built ends below the hip of a mech of normal size, and
stands in the small things of props.py: in streets and rows, some flat under a footprint. A mech hides behind rock (rocks.py),
behind heaps of crushed cars, whose pieces are small, and behind dead mechs. The rule is in docs/maps/arena-scale.md.
"""

import functools
import hashlib
import itertools
import json
import math
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import (
    FLAGS,
    FREIGHT,
    LIGHTS,
    METER,
    PAINT,
    PRINT,
    SECTORS,
    Wreck,
    X,
    Y,
    Z,
    along,
    car,
    container,
    hut,
    move,
    rail,
    turn,
)  # noqa: F401  other scripts take them from here
from hanging import hanging, stones
import low_gaps
from wreck_textures import ARCH, CAR_SHEET, CARS, CELLS, SILL, VIEWS, car_line
import plants as grown
from props import FALLS, FLAT, MADE, PROPS, gather, made, stamped  # noqa: F401
from rocks import FOOT, ROCKS, STACKS, boulders, cliff_blocks, outside_foot, rocks, scatter, solids, strata
import tracks
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri, tessellate_polygon
from scipy import ndimage
from skimage import measure

# --- what hides a mech ------------------------------------------------------------------------------------------------


# How high the cars of a heap have round wheels and smooth bends: a pilot stands next to them. Up to the second height a mech looks
# them in the face, and what is higher than the third (90 studs of the game) is never closer than a mech is tall.
CLOSE_UP, NEAR, HIGH = 2.3, 5.0, 36.0
# How high one layer of a heap is: a crushed car on its wheels, with the dark under it.
LAYER = 1.22
# The paint of the sheet metal behind the cars of a heap: dark and brown, and never so dark that it looks like a hole.
CORE = "auto_core"
# What the folded sheet metal in there shows: the roof of a van, the largest part of the sheet of the cars without a window or a wheel.
BARE_ROOF = ("van", "top")
# A place on it that is all paint, for what lies behind the folds.
BARE_SPOT = (-1.21, 0.31)
UP = Vector((0, 0, 1))


def car_detail(z):
    """How much of a car is made at one height, for car_shape."""
    return 0 if z < CLOSE_UP else 1 if z < NEAR else 2 if z < HIGH else 3


def shown(view, across, up):
    """Where a place on one view of a car lies on the sheet of the cars, from 0 to 1. Both numbers are meters, as in VIEWS."""
    (left, top, wide, high), (a, b), (c, d) = VIEWS[view]
    u, v = (min(max(value, 0), 1) for value in ((across - a) / (b - a), (up - c) / (d - c)))
    return (left + u * wide) / CAR_SHEET, 1 - (top + (1 - v) * high) / CAR_SHEET


@functools.cache
def car_shape(kind, detail):
    """A crushed car before its dents: its places, its faces with the view that each shows, and where its axles are. `detail` is 0 for
    one that a pilot stands next to, up to 3 for one high up. x is along it, and it stands on z = 0.

    Its windows, doors, lamps and most wheels are in the picture, which is laid on from the side, from above, from the front and
    from behind. So the body only has to be right in its outline and round at its shoulders."""
    spec = CARS[kind]
    _, front, rear, (c0, r0, r1, c1), _, wide = spec
    axles, door = (rear + 0.8, front - 0.84), (r0 + r1) / 2 - 0.05
    along_ = [rear, c0, r0, r1, c1, front]
    if detail < 3:
        along_ += [door, front - 0.18] if detail < 2 or r1 - r0 > 1.5 else [front - 0.18]
    if detail < 2:
        along_ += [rear + 0.16, axles[0], (c1 + front) / 2, r1 - 0.12, r0 + 0.12]
    if detail < 1:
        along_ += [rear + 0.05, axles[0] + ARCH, axles[1] - ARCH, front - 0.06, (door + r1) / 2, (door + r0) / 2]
    kept = []
    for v in sorted(along_):
        # Where the tail is as steep as the rear window, the window wins.
        if kept and v - kept[-1] < 0.045:
            if v in (c0, front):
                kept[-1] = v if v == front else kept[-1]
            continue
        kept.append(v)
    places, faces, rows = [], [], []
    for x in kept:
        sill, belt, lip, top, cabin = car_line(spec, x)
        near = min(x - rear, front - x)
        end = 1 - 0.09 * max(1 - near / 0.17, 0) ** 2  # its corners are round, seen from above
        low = 0.05 * max(1 - near / 0.17, 0)
        if detail < 3:
            half = [
                (0.93, 0.1),
                (0.985, sill + 0.06),
                (1.0, (sill + belt) / 2 + 0.05),
                (0.98, belt - 0.07),
                (0.93, belt),
                (0.86, belt + 0.02),
                (0.74, lip),
                (0.65, top - 0.02 - 0.02 * cabin),
                (0.3, top),
            ]
            if detail == 1:
                half = [half[0], (0.995, (sill + belt) / 2 + 0.02), half[3], (0.89, belt + 0.01), half[6], (0.62, top - 0.02), half[8]]
            if detail == 2:
                half = [(0.95, 0.1), (0.995, belt - 0.07), (0.87, belt + 0.015), (0.74, lip), (0.58, top)]
        else:
            half = [(0.97, 0.1), (0.99, belt - 0.03), (0.78, lip), (0.55, top)]
        rows.append(len(places))
        half = [(y * wide * end, z - low * (z > belt - 0.09)) for y, z in half]
        places += [(x, -y, z) for y, z in half] + [(x, y, z) for y, z in half[::-1]]
    many, window = 2 * len(half), len(half) - (4 if detail < 2 else 3)
    side = lambda i: (places[i][0], places[i][2])
    above = lambda i: (places[i][0], places[i][1])
    ahead = lambda i: (places[i][1], places[i][2])
    look = lambda corners, view, by: faces.append((corners, view, tuple(by(i) for i in corners)))
    for (i, a), (j, b) in itertools.pairwise(zip(rows, kept)):
        cabin = c0 - 0.01 < (a + b) / 2 < c1 + 0.01
        for k in range(many - 1):
            four, strip = (i + k, j + k, j + k + 1, i + k + 1), min(k, many - 2 - k)
            if strip < window or (strip == window and cabin):
                look(four, "side", side)
            else:
                look(four, "top", above)
    for row, view, turned in ((rows[0], "rear", True), (rows[-1], "front", False)):
        for k in range(many // 2 - 1):
            four = (row + k, row + many - 1 - k, row + many - 2 - k, row + k + 1)
            look(four[::-1] if turned else four, view, ahead)
    first = len(places)  # its floor
    places += [(x, y * wide * 0.9, 0.12) for x, y in ((rear + 0.05, -1), (rear + 0.05, 1), (front - 0.05, 1), (front - 0.05, -1))]
    look((first, first + 1, first + 2, first + 3), "floor", above)
    # The bumpers are bars of their own that reach around the corners.
    for x, way, view in ((front, 1, "front"), (rear, -1, "rear")) if detail < 3 else ():
        path = [
            (-0.34, -wide - 0.015),
            (-0.03, -wide * 0.97),
            (0.07, -wide * 0.7),
            (0.07, wide * 0.7),
            (-0.03, wide * 0.97),
            (-0.34, wide + 0.015),
        ]
        cut = [(0.0, SILL - 0.05), (0.02, SILL + 0.03), (0.0, SILL + 0.12), (-0.07, SILL + 0.13)]
        if detail == 2:
            path, cut = [path[0], path[2], path[3], path[5]], [cut[0], cut[2], cut[3]]
        first = len(places)
        places += [(x + way * (d + deep), y * way, z) for d, y in path for deep, z in cut]
        for i in range(len(path) - 1):
            for k in range(len(cut) - 1):
                n = first + i * len(cut) + k
                around = i in (0, len(path) - 2)
                look(
                    (n, n + len(cut), n + len(cut) + 1, n + 1),
                    "side" if around and detail == 2 else view,
                    side if around and detail == 2 else ahead,
                )
    shape = np.array(places, float)
    # Faces without an area are where a hood has no window.
    solid = []
    for face, view, at in faces:
        p = shape[list(face)]
        if np.linalg.norm(np.cross(p[2] - p[0], p[-1] - p[1])) > 0.002:
            solid.append((face, view, at))
    return shape, solid, axles


def dents(dice, spec, detail, press=(0.55, 1.1)):
    """What the crusher did to a car, as a function that moves its places: whole areas pushed in, with soft edges, a roof that sank
    unevenly, a bent and twisted frame and folds in the sheet metal. `press` is how much of the height of its cabin is left, at least
    and at most."""
    belt, half = spec[4][2] + 0.03, spec[5]
    # The roof came down to the doors, at one end more than at the other.
    left, right = dice.uniform(*press), dice.uniform(*press)
    hits = []
    for n in range((9, 8, 6, 3)[detail]):
        size = dice.uniform(0.28, 0.8) ** 2
        if n % 3 == 0:
            hits.append(((dice.uniform(-2, 2), dice.uniform(-0.8, 0.8), 0.9), (0, 0, -dice.uniform(0.1, 0.32)), size))
        elif n % 3 == 1:
            side = dice.choice((-1, 1))
            hits.append(((dice.uniform(-1.9, 1.9), side * half, dice.uniform(0.35, 0.7)), (0, -side * dice.uniform(0.12, 0.38), 0), size))
        else:
            end = dice.choice((-1, 1))
            push = (-end * dice.uniform(0.1, 0.42), 0, dice.uniform(-0.05, 0.08))
            hits.append(((end * 2.2, dice.uniform(-0.8, 0.8), 0.5), push, size))
    fold, (a, b, c) = (0.03, 0.02, 0.012, 0.0)[detail], (dice.uniform(0, 6.28) for _ in range(3))
    # Two valleys or ridges with a sharp edge, where its hood and its roof folded.
    folds = [
        (at, dice.uniform(-0.7, 0.7), dice.choice((1, 1, -0.8)) * dice.uniform(0.12, 0.32), dice.uniform(0.3, 0.6))
        for at in (dice.uniform(-2, 0), dice.uniform(0, 2))
    ]
    sag, twist, bow = dice.uniform(-0.05, 0.05), dice.uniform(-0.04, 0.04), dice.uniform(-0.035, 0.035)
    # Those that one sees from afar are a little higher, or a heap looks like shelves.
    grown = (dice.uniform(0.95, 1.05), dice.uniform(0.95, 1.05), 1.0 if detail == 0 else dice.uniform(1.06, 1.24))

    # A little of it is only at one place, but no more: with much of it a car looks like folded paper.
    crumpled = (0.012, 0.016, 0.022, 0.035)[detail]
    noise = np.random.default_rng(dice.randrange(1 << 30))

    def moved(places):
        p, (x, y, z) = places.copy(), places.T
        p += noise.uniform(-crumpled, crumpled, p.shape) * (len(p) > 9)  # not a wheel or its arch
        p[:, 2] = np.where(z > belt, belt + (z - belt) * (left + (right - left) * np.clip((x + 1.6) / 2.6, 0, 1)), z)
        for at, push, size in hits:
            p += np.exp(-1.4 * ((places - at) ** 2).sum(1) / size)[:, None] * push
        for at, slant, deep, wide in folds:
            valley = deep * np.maximum(1 - np.abs(x - at - slant * y) / wide, 0)
            p[:, 2] -= valley * np.clip((z - 0.3) / 0.5, 0, 1)
            p[:, 1] -= 0.35 * valley * y / half
        p[:, 1] += y / half * fold * np.sin(6.3 * x + a) * np.cos(8 * z + b) + bow * x * x
        p[:, 2] += fold * np.sin(5.1 * x + 2.7 * y + c) * (z > 0.45) + sag * (x * x - 1.6) + twist * x * y
        return p * grown

    return moved


@functools.cache
def wheel_shape(detail):
    """A wheel that faces -y, around its middle: its places, and its faces with where each corner is on the picture of a wheel."""
    count = (14, 12, 10, 8)[detail]
    ring = [(math.cos(2 * math.pi * (k + 0.5) / count), math.sin(2 * math.pi * (k + 0.5) / count)) for k in range(count)]
    # The tread, its rounded shoulder, and close up the rim that lies deeper.
    rings = ((0.31, 0.1), (0.31, -0.05), (0.27, -0.085), (0.2, -0.085), (0.18, -0.03)) if detail < 2 else ((0.31, 0.1), (0.31, -0.06))
    places = [(radius * a, y, radius * b) for radius, y in rings for a, b in ring]
    at = lambda n: tuple(0.97 * places[n][k] for k in (0, 2))
    faces = []
    for row in range(len(rings) - 1):
        for k in range(count):
            n, m = row * count + k, row * count + (k + 1) % count
            four = (n, n + count, m + count, m)
            faces.append((four, tuple(map(at, four))))
    last = tuple(range((len(rings) - 1) * count, len(rings) * count))
    faces.append((last, tuple(map(at, last))))
    return np.array(places), faces


def loose_wheel(w, frame):
    """A wheel without a car, on its side."""
    places, faces = wheel_shape(1)
    verts, polygons, uvs, round_ = w._mesh("auto_slate", 0.0)
    first = len(verts)
    verts.extend(w.base @ frame @ Vector(p) for p in places)
    for face, at in faces:
        polygons.append(tuple(first + i for i in face))
        uvs.append(tuple(shown(("steel", "wheel"), *p) for p in at))
        round_.append(True)


def crushed(w, paint, frame, kind=0, detail=1, front=None, deep=1.25, press=(0.55, 1.1)):
    """A car out of the crusher. The frame is on the ground under its middle. `front` is a place on the outside of a heap and the way
    out of it: what looks into the heap or is more than `deep` meters inside it is left out. `press` is for dents."""
    # Its own dice, so that another look of the cars never moves the heaps.
    dice, kind = random.Random(w.random.getrandbits(32)), kind % len(CARS)
    spec = CARS[kind]
    name = spec[0]
    shape, faces, axles = car_shape(kind, detail)
    dented = dents(dice, spec, detail, press)
    # Old rust is mostly on what burned out.
    gone = (name, "gone") in VIEWS and dice.random() < (0.6 if paint == "auto_rust" else 0.16)
    views = {
        view: ("any", view) if view == "floor" else (name, "gone" if view == "side" and gone else view)
        for view in ("side", "top", "front", "rear", "floor")
    }
    parts = [(dented(shape), [(face, views[view], at) for face, view, at in faces])]
    for x in axles:
        for side in (-1, 1):
            if dice.random() < 0.32 and detail < 3:  # a wheel that is still there and stands out
                at = np.array([(x, side * (spec[5] - 0.02), 0.31)])
                places, one = wheel_shape(detail)
                # Flat, and splayed under the weight.
                lies = Matrix.Translation(dented(at)[0]) @ turn(0 if side < 0 else 180) @ turn(dice.uniform(-20, 8), "X") @ move(z=0.06)
                turned = np.array(lies @ turn(dice.uniform(-14, 14)) @ turn(dice.uniform(0, 60), "Y"))
                rim = ("alloy" if name in ("coupe", "hatch") else "steel", "wheel")
                parts.append((places @ turned[:3, :3].T + turned[:3, 3], [(face, rim, at_) for face, at_ in one]))
    whole = np.array(w.base @ frame)
    grown = np.linalg.norm(whole[:3, 0])
    if front:
        plane, out = np.array(w.base @ front[0]), np.array(front[1])
    verts, polygons, uvs, round_ = w._mesh(paint, 0.0)
    first = len(polygons)
    for places, some in parts:
        there = places @ whole[:3, :3].T + whole[:3, 3]
        inside = -((there - plane) @ out) / grown if front else None
        kept = []
        for face, view, at in some:
            if front:
                p = there[list(face)]
                normal = np.cross(p[2] - p[0], p[-1] - p[1])
                depth = min(inside[i] for i in face)
                # What stands out of a heap is also seen from the side, so there only what looks straight into it is left out.
                if depth > deep or normal @ out < (-0.35 if depth > 0.3 else -0.75) * np.linalg.norm(normal):
                    continue
            kept.append((face, view, at))
        if len(kept) < 0.22 * len(some):  # a shard in the air
            continue
        new = {i: len(verts) + n for n, i in enumerate(dict.fromkeys(i for face, _, _ in kept for i in face))}
        verts.extend(Vector(there[i]) for i in new)
        for face, view, at in kept:
            polygons.append(tuple(new[i] for i in face))
            uvs.append(tuple(shown(view, *p) for p in at))
            round_.append(True)
    w.cars.append((paint, first, len(polygons)))


def folds(w, place, wide, tall, stands=(0.5, 1.1), rows=(1.2, 2.0)):
    """What closes a heap behind its cars: sheet metal that the press folded into layers, one on the other, 3 to 5 studs of the game
    high. `place` makes a point of how far across, up and out of the inside something lies, `stands` is how far the folds come out
    and `rows` how high they are."""
    # Its own dice, so that another look of the inside never moves the cars.
    dice, low = random.Random(w.random.getrandbits(32)), 0.0
    verts, polygons, uvs, round_ = w._mesh(CORE, 0.0)
    while low < tall - 0.2:
        high = low + dice.uniform(*rows)
        if tall - high < rows[0]:
            high = tall
        x, joint = 0.0, None
        while x < wide - 0.01:
            long_ = min(dice.uniform(1.3, 1.9) * rows[1], wide - x)
            if wide - x - long_ < 1:
                long_ = wide - x
            ends = []
            for at in (x, x + long_):
                if at == x and joint is not None and dice.random() < 0.7:
                    ends.append(joint)  # the same sheet goes on, elsewhere it is torn off and the next one stands out more or less
                    continue
                out, sags = dice.uniform(*stands), dice.uniform(-0.14, 0.14) * (high - low)
                profile = ((0, 0.0), (0.16, out), (0.62, out * dice.uniform(0.75, 1.05)), (1, 0.04))
                ends.append(len(verts))
                for share, far in profile:
                    lifted = low + share * (high - low) + (sags if 0 < share < 1 else 0)
                    verts.append(w.base @ place(at, min(max(lifted, 0), tall), far))
            joint, start = ends[1], dice.uniform(-2.1, 1.0 - 1.9)
            along_ = (start, start + 1.9)[:: dice.choice((-1, 1))]
            for k in range(3):
                polygons.append((ends[0] + k, ends[1] + k, ends[1] + k + 1, ends[0] + k + 1))
                corners = ((along_[0], k), (along_[1], k), (along_[1], k + 1), (along_[0], k + 1))
                # What hangs over is darker, or one sees no layers where the sun doesn't get.
                view = BARE_ROOF if k else ("any", "floor")
                uvs.append(tuple(shown(view, a, 0.4 * b - 0.6) for a, b in corners))
                round_.append(True)
            x += long_
        low = high


def inside(w, size, frame):
    """The inside of a heap: a block of folded sheet metal. Its sides stand up to 1.1 studs out of the size."""
    x, y, z = (v / 2 for v in size)
    for side, (wide, out) in enumerate(((x, y), (y, x), (x, y), (y, x))):
        here = frame @ turn(90 * side) @ move(0, -out)
        # Behind the folds, or one would see through where one of them is torn off.
        corners = ((-wide, -z), (wide, -z), (wide, z), (-wide, z))
        w.piece(CORE, [here @ Vector((a, 0.05, b)) for a, b in corners], (shown(BARE_ROOF, *BARE_SPOT),) * 4)
        folds(w, lambda a, b, far, here=here, wide=wide: here @ Vector((a - wide, -far, b - z)), 2 * wide, 2 * z)
    # Its top shows where the next block stands further back.
    folds(w, lambda a, b, far: frame @ Vector((a - x, b - y, z - 0.3 + far)), 2 * x, 2 * y, (0.15, 0.5))


def pressed(w, frame, wide, tall, foot, paint, detail=None):
    """The cars on the outside of a heap: its foot is along X, and it is seen from -Y. Three of ten lie across it, so that their
    noses and tails look out. Every layer is shifted, sags and stands out more or less than the one under it. `foot` is how high
    this piece starts, and `paint(place)` is the paint of a car."""
    dice, rows = w.random, max(1, round(tall / LAYER))
    out = (w.base @ frame).to_3x3() @ Vector((0, -1, 0))
    out.normalize()
    step_, a, b = 0.0, dice.uniform(0, 6.28), dice.uniform(0.18, 0.3)
    for k in range(rows):
        z = tall * k / rows
        # The lowest cars of a batch that lies on another one are pushed in: a stack is batches of four or five layers.
        under = k == 0 and foot > 3 and detail is None
        if k % 2 == 0:
            step_ = dice.uniform(-0.45, 0.45)
        x = -wide / 2 - dice.uniform(0.0, 1.4)
        last = False
        while x < wide / 2 - 0.7:
            kind = dice.choice((0, 0, 1, 2, 3, 3, 4, 5))
            spec = CARS[kind]
            across = dice.random() < 0.36 or wide / 2 - x < 3
            yaw = dice.uniform(40, 90) if across else dice.uniform(1, 13)
            cos, sin = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            long = spec[1] - spec[2]
            span, reach_ = long * cos + 1.85 * sin, long * sin + 1.85 * cos
            middle = x + span / 2
            x += span * dice.uniform(0.9, 0.99)  # they overlap, or one sees more of the inside than of the cars
            if dice.random() < 0.015 and not last and z > 2:  # a gap, in which one sees how deep the heap is
                last = True
                continue
            last = False
            # The cars of a layer follow the same slow waves, so that dark lines run between the layers.
            wave = lambda v, k=k: 0.2 * math.sin(v * b + a + k * 0.35)
            slope = math.degrees(math.atan(wave(middle + 0.5) - wave(middle - 0.5)))
            aside = (
                dice.uniform(-0.25, 0.4) + (-0.7 if under else step_) + (dice.uniform(0.3, 0.9) if across and dice.random() < 0.4 else 0)
            )
            tilt, roll = dice.uniform(3, 9 if dice.random() < 0.8 else 15) * dice.choice((-1, 1)), dice.uniform(-6, 9)
            lies = (
                frame
                @ move(middle, reach_ / 2 - aside, max(z + wave(middle) + dice.uniform(-0.12, 0.08), -0.25 - foot))
                @ turn(-slope - tilt * (0.5 if across else 0.75), "Y")
                @ turn(roll, "X")
                @ turn(yaw * dice.choice((-1, 1)) + dice.choice((0, 180)))
            )
            high = foot + z
            share = min(high / 26, 1)  # what lies low carries the others and is the flattest
            look = 3 if under else car_detail(high) if detail is None else detail
            crushed(
                w,
                paint(lies.translation),
                lies,
                kind,
                look,
                (frame @ Vector((0, max(-aside, 0), 0)), out),
                1.25,
                (0.58 + 0.1 * share, 0.95 + 0.1 * share),
            )


def cornered(w, frame, tall, foot, paint):
    """Cars that lie across the corner of a pressed block, or it's a straight post from the bottom to the top."""
    rows = max(1, round(tall / LAYER))
    out = ((w.base @ frame).to_3x3() @ Vector((0, -1, 0))).normalized()
    for k in range(rows):
        if w.random.random() < 0.55:
            z = foot + tall * k / rows
            lies = turn(w.random.uniform(-7, 7), "Y") @ turn(w.random.uniform(-24, 24) + w.random.choice((0, 180, 90)))
            lies = frame @ move(w.random.uniform(-0.6, 0.6), w.random.uniform(1.1, 1.6), max(tall * k / rows, -0.2 - foot)) @ lies
            crushed(w, paint(lies.translation), lies, w.random.randrange(4), car_detail(z), (frame @ Vector((0, 0.6, 0)), out), 1.6)


# What the cars of a junkyard wear. From far away a stack is one quiet color with dark folds, or its cars are confetti: seven of ten
# wear its own paint, and the rest one that is close to it, in groups. One stack in two has a clump of cars in a strong color on its
# front and on its back.
QUIET = {
    "auto_slate": ("auto_blue", "auto_rust"),
    "auto_gray": ("auto_slate", "auto_rust"),
    "auto_blue": ("auto_slate", "auto_rust"),
    "auto_bone": ("auto_gray", "auto_rust"),
    "auto_rust": ("auto_gray", "auto_slate"),
}
STRONG = ("auto_red", "auto_teal", "auto_ochre", "auto_orange")
# Roblox draws no shade between the cars, so the paint has to: what each paint becomes one step deeper in the shade.
DARKER = {
    "auto_bone": "auto_gray",
    "auto_gray": "auto_shade",
    "auto_blue": "auto_slate",
    "auto_slate": "auto_shade",
    "auto_rust": "auto_shade",
}
# Which share of the cars, those with the least sky around them, is one step darker, and which one is two. With more of them no stack
# has one color of its own.
SHADES = (0.14, 0.04)
GROUP = 34  # how many square meters of a stack one group of about nine cars covers


def batch(w, frame, size, main=None, strong=None):
    """The paint of the cars of one stack, for the place of each: cars that lie together are alike, as they were brought here. `main`
    is the paint of most of them, and `strong` that of its one bright clump on each side."""
    dice, (wide, deep, tall) = random.Random(w.random.getrandbits(32)), size
    count = max(6, round(2 * (wide + deep) * tall / GROUP))
    main = main or dice.choice(list(QUIET))
    places = []
    for n in range(count):
        x, y = dice.uniform(-0.5, 0.5) * wide, dice.uniform(-0.5, 0.5) * deep
        if dice.random() < wide / (wide + deep):
            y = dice.choice((-0.5, 0.5)) * deep
        else:
            x = dice.choice((-0.5, 0.5)) * wide
        places.append(frame @ Vector((x, y, (n + 0.5) / count * tall)))
    seeds = np.array(places)
    # A group is wider than it is high.
    away = lambda place: (((seeds - place) * (1, 1, 2.2)) ** 2).sum(1)
    paints = dice.choices((main, *QUIET[main]), (0.76, 0.15, 0.09), k=count)
    if strong:
        # One on its front and one on its back, so that everybody sees one, and not down in the shade.
        for side in (-0.5, 0.5):
            spot = Vector((dice.uniform(-0.3, 0.3) * wide, side * deep, dice.uniform(0.35, 0.8) * tall))
            for n in away(frame @ spot).argsort()[: 2 if count > 24 else 1]:
                paints[n] = strong
    return lambda place: paints[int(away(place).argmin())]


def car_wall(w, x, y, turned, long, high, deep, slid=False):
    """Pressed cars piled up into a heap of leaning stacks, with loose cars that stick out of it and a skirt of fallen ones at its
    foot. A stack stands further out or back than the one beside it, and may be half as high. There are dark slots between some,
    and a low one toppled against its neighbor. If it `slid`, its last stack stands high, and what stood there lies in front of
    it."""
    here, count = move(x, y) @ turn(turned), max(2, round(long / 15))
    odd = w.random.randrange(2)
    # A slot after every third stack, the others lean on each other.
    gaps = [w.random.uniform(3.2, 5.0) if i % 3 == odd else 0.0 for i in range(count - 1)]
    widths = [w.random.uniform(0.8, 1.2) for _ in range(count)]
    widths = [v * (long - sum(gaps)) / sum(widths) for v in widths]
    middles = [sum(widths[:i]) + sum(gaps[:i]) + widths[i] / 2 - long / 2 for i in range(count)]
    talls = [high * (w.random.uniform(0.76, 1.0) if i % 2 != odd or count < 3 else w.random.uniform(0.45, 0.66)) for i in range(count)]
    if slid:
        talls[-1] = high * 0.92
    outs = [deep * w.random.uniform(0.07, 0.1) * (1 if i % 2 else -1) for i in range(count)]
    # Stacks that lean on each other lean the same way, so no gap opens between them.
    leans, way = [], w.random.choice((-1, 1))
    for i in range(count):
        leans.append(way * w.random.uniform(5, 10))
        if i < count - 1 and gaps[i]:
            way = -way
    if slid:  # toward the slope that lies against its end
        leans = [abs(lean) for lean in leans]
    # About one in eight came half down, and its cars lie at its foot.
    fallen = [i for i in range(count) if w.random.random() < 0.12]
    for i in fallen:
        talls[i] = high * w.random.uniform(0.4, 0.55)
    # A low stack beside a slot fell against the higher one over there, in a long heap two of them.
    low = [i for i in range(count) if talls[i] < high * 0.7]
    for i in w.random.sample(low, min(len(low), 1 + (count > 6))):
        for j, gap in ((i - 1, i - 1), (i + 1, i)):
            if 0 <= j < count and gaps[gap] and talls[j] > talls[i]:
                leans[i] = (j - i) * w.random.uniform(11, 15)
    thick = lambda share: deep * 0.86 * (1 - 0.36 * share)
    # Stacks side by side have colors of their own, and every second one has a bright clump.
    looks = random.Random(w.random.getrandbits(32))
    mains, bright = looks.sample(list(QUIET), len(QUIET)), looks.sample(STRONG, 2)
    tip = w.random.uniform(-3.5, 3.5)
    for i, tall in enumerate(talls):
        wide, at, out, lean = widths[i], middles[i], outs[i], leans[i]
        # It stands on its lower edge, or the slot under a leaning one would be a gap.
        stand = here @ move(at, out, -wide / 2 * abs(math.sin(math.radians(lean)))) @ turn(lean, "Y")
        stand = stand @ turn(tip + w.random.uniform(-1.5, 1.5), "X")
        paint = batch(w, stand, (wide, thick(0.4), tall), mains[i % len(mains)], bright[i // 2 % 2] if i % 2 else None)
        levels = max(2, round(tall / 6))
        high_ = tall / levels
        sizes = []
        for k in range(levels):  # batches that were put down one by one, so none stands straight on the other
            share = (k + 0.5) / levels
            size = (wide * w.random.uniform(0.95, 1.04), thick(share) * w.random.uniform(0.92, 1.08), high_ * 1.04)
            aside_, pushed = w.random.uniform(-1.0, 1.0), w.random.choice((-1, 1)) * w.random.uniform(0.3, 1.0)
            block = stand @ move(aside_, pushed, share * tall - 0.4) @ turn(w.random.choice((-1, 1)) * w.random.uniform(2, 5))
            sizes.append(size)
            foot = share * tall - 0.4 - size[2] / 2
            # The inside lies 5 studs of the game behind the cars. Where a stack leans on the next one there are none, so it goes on.
            bare = [
                0 <= beside < count and foot + size[2] <= talls[beside] - 1 and abs(lean - leans[beside]) <= 5 and not gaps[slot]
                for beside, slot in ((i - 1, i - 1), (i + 1, i))
            ]
            left, right = (0.8 if one else 1.9 for one in bare)
            inside(w, (size[0] - left - right, size[1] - 4.4, size[2]), block @ move((left - right) / 2))
            for face in (0, 180):
                pressed(w, block @ turn(face) @ move(0, -size[1] / 2, -size[2] / 2), size[0], size[2], foot, paint)
            for end, beside, slot in ((90, i + 1, i), (270, i - 1, i - 1)):
                side = 1 if end == 90 else -1
                # The ends of the heap, what stands higher than its neighbor, and both sides of a slant.
                if not 0 <= beside < count or foot + size[2] > talls[beside] - 1 or abs(lean - leans[beside]) > 5:
                    pressed(w, block @ turn(end) @ move(0, -size[0] / 2, -size[2] / 2), size[1], size[2], foot, paint)
                    for face in (-1, 1):
                        corner = block @ move(side * size[0] / 2, face * size[1] / 2, -size[2] / 2)
                        cornered(w, corner @ turn(math.degrees(math.atan2(side, -face))), size[2], foot, paint)
                    continue
                # What one sees of its side in a slot, further in so that the slot stays open, or where it stands out.
                for face in (-1, 1):
                    # Into a slot as far as its dark inside, which is as deep as the stacks are at their top.
                    inner = thick(min(tall, talls[beside]) / high) / 2 - 4.0
                    seen = max(5.0, size[1] / 2 - inner) if gaps[slot] else face * (out - outs[beside]) + 1.2
                    if seen > 1.5:
                        inset = 1.2 if gaps[slot] else 0.0
                        along_side = move(face * side * (size[1] - seen) / 2, -size[0] / 2 + inset, -size[2] / 2)
                        pressed(w, block @ turn(end) @ along_side, seen, size[2], foot, paint)
        for k in range(0, levels, 2):
            two = sizes[k : k + 2]
            box = (max(s[0] for s in two) + 1.6, sum(s[1] for s in two) / len(two) + 2.4, high_ * len(two))
            w.block(box, stand @ move(0, 0, high_ * (k + len(two) / 2) - 0.4))
        # On one side of most tops lie a few more rows, or every stack ends flat.
        top = thick(1 - 0.5 / levels)
        more, aside = min(w.random.uniform(2.5, 5.5), high - tall), w.random.choice((-1, 1))
        if more > 2:
            size = (wide * w.random.uniform(0.4, 0.6), top * w.random.uniform(0.7, 0.9), more)
            block = (
                stand @ move(aside * (wide - size[0]) / 2, w.random.uniform(-1, 1), tall + more / 2 - 0.5) @ turn(w.random.uniform(-6, 6))
            )
            inside(w, (size[0] - 3.4, size[1] - 3.6, size[2]), block)
            w.block((size[0] + 1.6, size[1] + 2.4, size[2]), block)
            for face, long_, out in ((0, 0, 1), (180, 0, 1), (90, 1, 0), (270, 1, 0)):
                place = block @ turn(face) @ move(0, -size[out] / 2, -more / 2)
                pressed(w, place, size[long_], more, tall, paint)
        # Its top is cars too: one layer that sinks into the ones under it, and on some of them a second one that lies on the first.
        for a in range(max(1, round(wide / 4.0))):
            for b in range(max(1, round(top / 2.0))):
                x_ = (a + 0.5) / max(1, round(wide / 4.0)) * wide - wide / 2 + w.random.uniform(-0.6, 0.6)
                y_ = (b + 0.5) / max(1, round(top / 2.0)) * top - top / 2 + w.random.uniform(-0.3, 0.3)
                # On the upper rows, and not beside them, where a car would hang in the air.
                there = block.inverted() @ stand @ Vector((x_, y_, tall + more / 2 - 0.5)) if more > 2 else None
                raised = more if there and abs(there.x) < size[0] / 2 - 0.9 and abs(there.y) < size[1] / 2 - 0.6 else 0.0
                for z in (tall - 0.85 + raised, tall - 0.2 + raised)[: 1 + (w.random.random() < 0.3)]:
                    lies = turn(w.random.choice((0, 0, 180, 180, 90)) + w.random.uniform(-24, 24)) @ turn(w.random.uniform(-7, 7), "Y")
                    place = stand @ move(x_, y_, z) @ lies @ turn(w.random.uniform(-7, 7), "X")
                    look = max(car_detail(tall + raised), 2)
                    crushed(w, paint(place.translation), place, w.random.randrange(6), look, (place.translation, UP), 0.2)
        # What fell off lies at its foot in small piles: some cars on the ground, and one across them.
        for side in (-1, 1):
            down = i in fallen and side == (-1 if i % 2 else 1)
            for n in range(7 if down else 1 + i % 2):
                away = w.random.uniform(1.6, 9 if down else 6)
                x_ = at + w.random.uniform(-0.5, 0.5) * wide * (1 - away / 30)
                y_ = outs[i] + side * (thick(0) / 2 + 1.0 + away)
                y_ = max(-deep / 2 - 8.0, min(deep / 2 + 8.0, y_))
                pile = here @ move(x_, y_) @ turn(w.random.uniform(0, 360))
                many = w.random.choice((1, 2, 2) if away < 5 else (1, 1, 2))
                for k in range(many + (many > 1)):
                    lies = move(w.random.uniform(-0.6, 0.6), (k - (many - 1) / 2) * 1.8, -0.22)
                    if k == many:
                        lies = move(w.random.uniform(-0.5, 0.5), 0, 0.4) @ turn(w.random.uniform(50, 120))
                    place = pile @ lies @ turn(w.random.uniform(-14, 14)) @ turn(w.random.uniform(-5, 5), "Y")
                    crushed(w, paint(place.translation), place, w.random.randrange(6), 1 if k == 0 else 2, (place.translation, UP), 0.3)
    # The dark inside of each slot, far in.
    for i, gap in enumerate(gaps):
        if gap:
            tall = min(talls[i], talls[i + 1]) - 2.5
            front = max(outs[i], outs[i + 1]) - thick(tall / high) / 2 + 3
            back = min(outs[i], outs[i + 1]) + thick(tall / high) / 2 - 3
            # From one stack to the other, and not out of the far side of one that leans away from here.
            ends = [
                middles[k] + side * min(max(0, side * tall * math.tan(math.radians(leans[k]))), widths[k] / 2 - 1)
                for k, side in ((i, 1), (i + 1, -1))
            ]
            size = (ends[1] - ends[0], back - front, tall)
            slot = here @ move(sum(ends) / 2, (front + back) / 2, tall / 2)
            inside(w, (size[0], size[1] - 3.0, size[2]), slot)
            w.block((size[0], size[1] + 2.4, size[2]), slot)
            for face in (0, 180):
                pressed(
                    w,
                    slot @ turn(face) @ move(0, -size[1] / 2 - 1.0, -tall / 2),
                    size[0],
                    tall,
                    0,
                    lambda place: "auto_shade",
                )


# How far, in studs of the map, one has to get away from a face of a heap to stand before it, and how many looks try to.
CLEAR, RAYS = 14, 6
# How far one looks for what takes the light from a car, and how wide around it the shade is evened out.
SKY, SOFT = 40, 4.0


def seen(w):
    """A heap of cars without the faces that nobody can see, and with darker cars where little light gets: in its folds, between its
    batches and low in it. The many looks take minutes, so a file in the temporary folder keeps what they found for a heap of this
    shape. Another shape gets another file."""
    dice = np.random.default_rng(5)
    verts, faces, starts = [], [], {}
    for look, (places, polygons, *_) in w.meshes.items():
        first, starts[look] = len(verts), len(faces)
        verts.extend(places)
        faces.extend(tuple(first + i for i in face) for face in polygons)
    tree, points = BVHTree.FromPolygons(verts, faces), np.array(verts)
    a, b, c, d = (points[[face[k * len(face) // 4] for face in faces]] for k in range(4))
    normal = np.cross(c - a, d - b)
    size = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(size, 1e-9)[:, None]
    beside = np.cross(normal, np.where(np.abs(normal[:, 2:]) < 0.9, (0, 0, 1), (1, 0, 0)))
    beside /= np.maximum(np.linalg.norm(beside, axis=1), 1e-9)[:, None]
    above = np.cross(normal, beside)
    shape = hashlib.sha256(points.tobytes() + repr((faces, CLEAR, RAYS, SKY)).encode()).hexdigest()
    file = os.path.join(tempfile.gettempdir(), f"heap-{shape[:32]}.npz")
    known, found = [], []
    if os.path.exists(file):
        with np.load(file) as kept_looks:
            known = [kept_looks[name] for name in kept_looks.files]

    def looks(which, far):
        """From a place on each of these faces one way out: how far one sees, up to `far` studs."""
        lean, around = np.sqrt(dice.uniform(0, 0.95, (len(which), 1))), dice.uniform(0, 2 * math.pi, (len(which), 1))
        way = lean * (np.cos(around) * beside[which] + np.sin(around) * above[which]) + np.sqrt(1 - lean**2) * normal[which]
        u, v = dice.uniform(0.06, 0.94, (2, len(which), 1))
        root = (a[which] * (1 - u) + b[which] * u) * (1 - v) + (d[which] * (1 - u) + c[which] * u) * v + normal[which] * 0.03
        found.append(free := known[len(found)] if known else np.zeros(len(which)))
        if known:
            return free
        for n, (p, q) in enumerate(zip(root.tolist(), way.tolist())):
            at, q, gone = Vector(p), Vector(q), 0.0
            while gone < far:
                hit, side, _, long = tree.ray_cast(at, q, far - gone)
                gone = far if hit is None else gone + long + 0.01
                if hit is None or side.dot(q) > 0:  # Roblox draws only the front of a face, so one looks through its back
                    break
                at = hit + q * 0.01
            free[n] = gone if q.z >= 0 else min(gone, p[2] / -q.z * 4)  # nobody stands under the ground
        return free

    # The large dark faces behind the cars show through many narrow gaps, so they always stay.
    kept = np.zeros(len(faces), bool)
    core = starts[CORE, 0.0]
    kept[core : core + len(w.meshes[CORE, 0.0][1])] = size[core : core + len(w.meshes[CORE, 0.0][1])] > 18
    for n in range(3 * RAYS):  # the folds behind the cars get more looks, or there are holes between them
        hidden = ~kept & (size > 1e-6)
        if n >= RAYS:
            hidden[:core] = hidden[core + len(w.meshes[CORE, 0.0][1]) :] = False
        hidden = np.flatnonzero(hidden)
        kept[hidden] = looks(hidden, CLEAR) >= CLEAR
    # A face that no look got out of, between others that are seen, would be a hole in a car.
    edges = {}
    for n, face in enumerate(faces):
        for i, j in itertools.pairwise((*face, face[0])):
            edges.setdefault((min(i, j), max(i, j)), []).append(n)
    pairs = np.array([two for two in edges.values() if len(two) == 2])
    pairs = np.concatenate((pairs, pairs[:, ::-1]))
    count = lambda weights=None: np.bincount(pairs[:, 0], weights, len(faces))
    kept |= (count() > 2) & (count(kept[pairs[:, 1]]) == count()) & (size > 1e-6)
    # How much of the sky each car sees, with the cars around it, or single dark cars would be spots.
    cars, spots, light = [], [], []
    for look, first, last in w.cars:
        mine = np.arange(first, last) + starts[look, 0.0]
        mine = mine[kept[mine]]
        if len(mine):
            from_ = dice.choice(mine, 24, p=size[mine] / size[mine].sum())
            cars.append((look, mine))
            spots.append(a[mine].mean(0))
            light.append((looks(from_, SKY) >= SKY).mean())
    if not known:
        np.savez(f"{file}.{os.getpid()}.npz", *found)
        os.replace(f"{file}.{os.getpid()}.npz", file)
    spots, light = np.array(spots), np.array(light)
    paints = {n: look for look, first in starts.items() for n in range(first, first + len(w.meshes[look][1]))}
    shades = []
    for spot in spots:
        # Against what lies around it, or a whole stack between two others loses its color.
        near, far = (np.exp(-((spots - spot) ** 2).sum(1) / soft**2) for soft in (SOFT, 4 * SOFT))
        shades.append((near @ light) / near.sum() - (far @ light) / far.sum())
    darkest = np.quantile(shades, SHADES)
    for (look, mine), shade in zip(cars, shades):
        for least in darkest:
            # A strong color stays in one clump, up to where it is really dark.
            look = DARKER.get(look, look if least == darkest[0] else "auto_shade") if shade < least else look
        for n in mine:
            paints[n] = (look, 0.0)
    old, w.meshes = w.meshes, {}
    for source, first in starts.items():
        places, polygons, uvs, round_ = old[source]
        new = {}
        for k in np.flatnonzero(kept[first : first + len(polygons)]).tolist():
            look = paints[first + k]
            mesh = w._mesh(*look)
            for i in polygons[k]:
                if (look, i) not in new:
                    new[look, i] = len(mesh[0])
                    mesh[0].append(places[i])
            mesh[1].append(tuple(new[look, i] for i in polygons[k]))
            mesh[2].append(uvs[k])
            mesh[3].append(round_[k])
    return w


def scrap(w, paint, frame, long):
    """A torn piece of a car's skin, `long` meters: sheet metal that bent twice, with an edge that one sees."""
    dice = w.random
    wide, thick = long * dice.uniform(0.5, 0.9), 0.05 + 0.035 * long
    bends = [0, dice.uniform(-0.1, 0.22) * long, dice.uniform(0.0, 0.3) * long, dice.uniform(-0.3, 0.3) * long]
    slices = []
    for k, bend in enumerate(bends):
        x, near, far = (k / 3 - 0.5) * long, -wide / 2 * dice.uniform(0.65, 1), wide / 2 * dice.uniform(0.65, 1)
        slices.append([frame @ Vector(q) for q in ((x, near, bend), (x, far, bend), (x, far, bend - thick), (x, near, bend - thick))])
    # A piece of a hood, a door or a roof.
    kind = dice.randrange(len(CARS))
    name, nose, _, (_, r0, r1, c1), (*_, belt, _), _ = CARS[kind]
    view, a, b, c, d = dice.choice(
        (((name, "top"), c1 + 0.1, nose - 0.1, -0.8, 0.8), ((name, "side"), r0, r1, 0.22, belt), ((name, "top"), r0, r1, -0.7, 0.7))
    )
    part = tuple(shown(view, *p) for p in ((a, c), (b, c), (b, d), (a, d)))
    for a, b in itertools.pairwise(slices):
        for k in range(4):
            w.piece(paint, (a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]), part)
    for four in (slices[0], slices[-1][::-1]):
        w.piece(paint, tuple(four), part)


def car_slide(w, frame, long, high, wide):
    """The end of a heap that came down: a slope of scrap in three sizes along X that fans out to both sides, with beams and pipes
    that stick out of it and loose pieces around it."""
    dice, paint = w.random, batch(w, frame @ move(long / 2, 0), (long, wide, high))
    ridge = lambda x: high * max(1 - x, 0) ** 1.15
    half = lambda x: wide / 2 * (1 + 0.12 * math.sin(math.pi * min(max(x, 0), 1))) * (1 - 0.35 * max(x - 0.7, 0) / 0.3)
    point = lambda x, y: Vector((x * long, y * half(x), ridge(x) * (1 - abs(y) ** 1.35)))
    anywhere = lambda: (dice.random() ** 1.15, dice.uniform(-1, 1))
    tumbled = lambda by: turn(dice.uniform(0, 360)) @ turn(dice.uniform(-by, by), "Y") @ turn(dice.uniform(-by, by), "X")
    # The inside, which only shows between the scrap.
    folds(w, lambda a, b, far: frame @ (point(1 - b / long, a * 2 / wide - 1) + Z * (far - 1.6)), wide, long, rows=(2.4, 3.6))
    # The large pieces: car bodies, one in each place of a loose grid, some half buried. Only what looks out of the slope is made.
    x = -0.01
    while x < 1:
        y = -1.02 + dice.uniform(0, 0.06)
        while y < 1:
            at = point(x + dice.uniform(-0.02, 0.02), y)
            e = 0.02
            out = (point(x + e, y) - point(x, y)).cross(point(x, y + e) - point(x, y)).normalized()
            lies = out.to_track_quat("Z", "Y").to_matrix().to_4x4() @ turn(dice.uniform(0, 360)) @ turn(dice.uniform(-24, 24), "Y")
            place = frame @ Matrix.Translation(at + out * dice.uniform(-0.75, 0.1)) @ lies @ turn(dice.uniform(-24, 24), "X")
            face = ((w.base @ frame).to_3x3() @ out).normalized()
            grown = place @ Matrix.Scale(1.25, 4)
            look = 1 if at.z < 1.5 else 2 if at.z < 16 else 3
            crushed(w, paint(place.translation), grown, dice.randrange(6), look, (frame @ (at - out * 0.4), face), 0.0)
            y += dice.uniform(3.0, 3.8) / math.hypot(half(x), ridge(x))
        x += dice.uniform(3.2, 3.9) / math.hypot(long, high)
    # Middle ones of 8 studs, wheels and sheets, and small ones of 3 studs. They cut into what lies under them.
    for count, size in ((560, 2.6), (400, 1.2)):
        for n in range(count):
            at = point(*anywhere()) + Z * dice.uniform(-0.3, 0.9)
            place = frame @ Matrix.Translation(at) @ tumbled(42)
            if size > 2 and n % 7 == 0:
                loose_wheel(w, place @ Matrix.Scale(1.9, 4))
            else:
                scrap(w, paint(place.translation), place, size * dice.uniform(0.8, 1.3))
    for n in range(14):  # beams and pipes that stick out
        x, y = 0.08 + 0.8 * (n + dice.random()) / 14, (-1) ** n * dice.uniform(0.15, 0.75)
        root = point(x, y)
        off = Vector((dice.uniform(-0.2, 0.9), y * 1.5, dice.uniform(0.35, 1.1))).normalized()
        tip = root + off * dice.uniform(9, 17)
        if n % 3:
            w.bar(dice.choice(("rusted", "old_slate", "ochre")), "steel", frame @ (root - off * 2), frame @ tip, 0.55, 0.9)
        else:
            w.rod(dice.choice(("old_slate", "rusted")), frame @ (root - off * 2), frame @ tip, 0.9)
    for n in range(90):  # what rolled away from it, up to 30 studs
        x = dice.uniform(0.05, 1.0)
        side = dice.choice((-1, 1))
        away = dice.random() ** 1.3 * 10
        at = Vector((x * long, side * (half(x) + away - 1), 0.1))
        if n % 4 == 0:  # past its far end too
            at = Vector((long + away, dice.uniform(-1, 1) * half(1), 0.1))
        place = frame @ Matrix.Translation(at) @ tumbled(12)
        if n % 9 == 0:
            crushed(w, paint(place.translation), place @ move(0, 0, -0.3), dice.randrange(6), 1, (place.translation, UP), 0.3)
        else:
            scrap(w, paint(place.translation), place, dice.choice((1.1, 1.1, 2.6)) * dice.uniform(0.8, 1.2))
    for i in range(4):  # steps of solid heap under it, a little inside the scrap
        middle = (i + 0.5) / 4
        for low, up, share in ((0, 0.2, 1.68), (0.2, 0.5, 1.2), (0.5, 0.95, 0.6)):
            tall = ridge(middle) * (up - low)
            w.block((long / 4, half(middle) * share, tall), frame @ move(long * middle, 0, ridge(middle) * low + tall / 2))


def eight(ring):
    """The corners of a ring of loft()."""
    z, x, y, c, *off = ring
    u, v, (ox, oy) = x - c, y - c, off or (0, 0)
    around = ((-u, -y), (u, -y), (x, -v), (x, v), (u, y), (-u, y), (-x, v), (-x, -v))
    return [Vector((a + ox, b + oy, z)) for a, b in around]


def loft(w, paint, kinds, rings, frame, cut=0.0, gone=()):
    """A hull through rings of eight corners along Z: a box with broken edges that can swell and narrow. A ring is how high it is,
    half of its width and depth, how much of its corners is cut off, and how far its middle lies off along X and Y. `gone` are faces
    to leave out: the place in the list of rings, and the side (0 is -Y, 2 is +X, 4 is +Y, 6 is -X)."""
    grown = (w.base @ frame).to_scale()[0]
    corners = [eight(ring) for ring in rings]
    # Every side has as many cells of the sheet side by side as its widest place needs.
    parts = [
        max(1, round(max((ring[(k + 1) % 8] - ring[k]).length for ring in corners) * grown / w.span + 0.2)) if k % 2 == 0 else 1
        for k in range(8)
    ]
    verts, faces, uvs, round_ = w._mesh(paint, cut)
    made = {}

    def corner(j, k, i):
        if i == parts[k]:
            k, i = (k + 1) % 8, 0
        if (j, k, i) not in made:
            made[j, k, i] = len(verts)
            verts.append(w.base @ frame @ corners[j][k].lerp(corners[j][(k + 1) % 8], i / parts[k]))
        return made[j, k, i]

    for j in range(len(corners) - 1):
        for k in range(8):
            if (j, k) in gone:
                continue
            wide = max((ring[(k + 1) % 8] - ring[k]).length for ring in corners[j : j + 2]) * grown / parts[k]
            tall = (corners[j + 1][k] - corners[j][k]).length * grown
            if tall < 0.01:
                continue
            for i in range(parts[k]):
                a, b, c, d = w._rect(w.random.choice(kinds) if min(wide, tall) > w.span * 0.4 else "plain", max(wide, 0.02), tall)
                faces.append((corner(j, k, i), corner(j, k, i + 1), corner(j + 1, k, i + 1), corner(j + 1, k, i)))
                uvs.append(((a, b), (c, b), (c, d), (a, d)))
                round_.append(False)


def lame(w, paint, frame, low, high, thick=3.4, gone=(), cut=1.2):
    """One band of armor around a limb, thick enough that its rims show. `low` and `high` are rings as loft() takes them."""

    def rim(ring, up):
        z, x, y, c, *off = ring
        return (z + up, x - thick, y - thick, max(c - thick * 0.4, 0.5), *off)

    rings = [rim(low, 5), rim(low, 0), low, high, rim(high, 0), rim(high, -5)]
    loft(w, paint, ("skin", "skin", "hull"), rings, frame, cut, {(2, k) for k in gone})
    # A wall closes the gap between it and the band below. Without it one looks through the shell at the sky.
    for ring, first, last in ((low, (4, 0.5), (4.5, 1)), (high, (-4.5, 1), (-4, 0.5))):
        z, x, y, c, *off = ring
        wall = [(z + up, (x - thick) * share, (y - thick) * share, max(c - thick * 0.4, 0.5) * share, *off) for up, share in (first, last)]
        loft(w, "slate", ("machine",), wall, frame)


def cable(w, paint, points, thick, sides=7, steps=5):
    """A hose that runs through some points in one smooth bend."""
    points = [Vector(p) for p in points]
    line = [2 * points[0] - points[1], *points, 2 * points[-1] - points[-2]]
    path = []
    for a, b, c, d in zip(line, line[1:], line[2:], line[3:]):
        for i in range(steps):
            t = i / steps
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    path.append(points[-1])
    verts, faces, uvs, round_ = w._mesh(paint, 0.0)
    n, side = len(verts), None
    for i, p in enumerate(path):
        way = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = (way.orthogonal() if side is None else side - way * side.dot(way)).normalized()
        up = way.cross(side)
        verts.extend(
            w.base @ (p + (side * math.cos(a) + up * math.sin(a)) * thick) for a in (2 * math.pi * k / sides for k in range(sides))
        )
    for i in range(len(path) - 1):
        a, b, c, d = w._rect("calm", thick * 6, 12)
        for k in range(sides):
            m = (k + 1) % sides
            faces.append((n + i * sides + k, n + i * sides + m, n + (i + 1) * sides + m, n + (i + 1) * sides + k))
            u0, u1 = a + (c - a) * k / sides, a + (c - a) * (k + 1) / sides
            uvs.append(((u0, b), (u1, b), (u1, d), (u0, d)))
            round_.append(True)


def piston(w, p, q, thick, out=0.5, fine=True):
    """A piston from p to q: an eye at both ends, a sleeve with two rings, and the bright rod that is `out` of it. One on a mech of
    normal size isn't `fine`, because nobody sees its rings."""
    p, q = Vector(p), Vector(q)
    frame, long = along(p, q), (q - p).length
    neck = long * (1 - out)
    sleeve = [(0.7, 0), (1, 0.03), (1, 0.12), (1.22, 0.14), (1.22, 0.22), (1, 0.24), (1, 0.8), (1.25, 0.83), (1.25, 0.97), (0.8, 1)]
    if not fine:
        sleeve = [(1, 0), (1, 0.8), (1.3, 0.82), (1.3, 1)]
    w.tube("slate", "steel", [(thick * r, neck * z) for r, z in sleeve], frame, 2, 6 if fine else 3, caps="steel")
    w.tube("bone", "calm", [(thick * 0.56, neck), (thick * 0.56, long)], frame, 2, 5 if fine else 3)
    eye = [(1.0, -1.0), (1.35, -0.8), (1.35, 0.8), (1.0, 1.0)] if fine else [(1.35, -1.0), (1.35, 1.0)]
    for z in (0, long):
        here = frame @ move(0, 0, z) @ turn(90, "X")
        w.tube("slate", "steel", [(thick * r, thick * y) for r, y in eye], here, 2, 6 if fine else 3, caps="steel")


def housing(w, frame, radius, half, paint="slate", ring="titan_pale", mark="ochre", bolts=10):
    """The round housing of a joint, along Y: a drum with ribs, a thick flange at each end, and on both faces a stepped cover with a
    hub and a circle of bolts. A joint without it looks as if two boxes only touch. One without `bolts` is for a mech of normal
    size, and has fewer steps."""
    axis, r, h = frame @ turn(90, "X"), radius, half
    around = (6, 5) if bolts else (4, 4)
    w.tube(paint, "machine", [(r * 0.86, -h * 0.5), (r * 0.86, h * 0.5)], axis, *around)
    for z in (-0.2, 0.0, 0.2) if bolts else (-0.13, 0.13):  # rubber between the ribs of the drum
        rib = ((0.84, -0.08), (0.93, -0.04), (0.93, 0.04), (0.84, 0.08))
        w.tube("joint", "calm", [(r * a, h * (z + b)) for a, b in rib], axis, *around)
    for end in (0, 180):
        out = axis @ turn(end, "X")
        # Two sharp rings with a groove between them: one round one looked like a tire.
        flange = ((0.84, 0.32), (0.99, 0.34), (1.0, 0.43), (0.92, 0.45), (0.92, 0.52), (1.0, 0.54), (0.99, 0.64), (0.8, 0.68))
        cover = ((0.8, 0.68), (0.79, 0.82), (0.74, 0.88), (0.5, 0.88), (0.47, 0.8), (0.36, 0.8))
        hub = ((0.36, 0.78), (0.35, 0.94), (0.3, 1.0), (0.17, 1.0), (0.15, 0.95))
        if not bolts:
            flange = ((0.84, 0.3), (1.0, 0.34), (1.0, 0.62), (0.8, 0.68))
            cover = ((0.8, 0.68), (0.74, 0.86), (0.5, 0.86), (0.46, 0.76), (0.34, 0.76))
            hub = ((0.36, 0.74), (0.33, 0.98), (0.2, 0.98))
        w.tube(ring, "calm", [(r * a, h * z) for a, z in flange], out, *around)
        w.tube(paint, "steel", [(r * a, h * z) for a, z in cover], out, *around)
        w.tube(ring if bolts else mark, "steel", [(r * a, h * z) for a, z in hub], out, 4, 5 if bolts else 3, caps="steel")
        if bolts:
            mark_ = ((0.56, 0.87), (0.55, 0.93), (0.49, 0.93), (0.47, 0.86))
            w.tube(mark, "calm", [(r * a, h * z) for a, z in mark_], out, *around)
        for i in range(bolts):
            a = 2 * math.pi * (i + 0.5) / bolts
            at = out @ move(math.cos(a) * r * 0.655, math.sin(a) * r * 0.655, h * 0.87)
            w.tube(paint, "steel", [(r * 0.05, 0), (r * 0.05, r * 0.05), (r * 0.034, r * 0.066)], at, 1, 6, caps="steel")


def bellows(w, frame, first, last, long, folds=4, fine=True):
    """The rubber boot over a joint along Z, from the radius `first` to `last`: round folds that are thick and close, not blades."""
    rings = []
    for i in range(folds):
        for part, share in ((0.0, 0.86), (0.14, 0.95), (0.34, 1.0), (0.66, 1.0), (0.86, 0.95)) if fine else ((0, 0.84), (0.3, 1), (0.7, 1)):
            t = (i + part) / folds
            rings.append(((first + (last - first) * t) * share, long * t))
    w.tube("joint", "calm", [*rings, (last * 0.86, long)], frame, *((6, 5) if fine else (4, 4)))


def around_joint(w, frame, radius, half, before, after, count=8, thick=2.1):
    """The hoses and the pistons over a joint of a limb along Z. They start `before` it and end `after` it, on the armor there."""
    paints = ("joint", "red", "slate", "joint", "ochre", "joint", "slate", "red")
    for i in range(count):
        side, flat_ = 1 if i % 2 else -1, i % 4 > 1
        # Half of them lie around the drum, the others run over its two covers beside the hub.
        if flat_:
            x, y, bow = (
                side * radius * (0.66 + 0.12 * (i // 4)),
                (1 if i > 3 else -1) * half * 0.8,
                Vector((0, (1 if i > 3 else -1) * half * 0.28, 0)),
            )
        else:
            x, y, bow = side * radius * 0.86, half * (0.5 - 0.17 * i / 2), Vector((side * radius * 0.24, 0, 0))
        jolt = lambda much: Vector([w.random.uniform(-much, much) for _ in range(3)]) * thick
        ends = [Vector((x, y, -before)), Vector((x * 0.98, y, after))]
        middle_ = [ends[0].lerp(ends[1], t) + bow * grow + jolt(0.8) for t, grow in ((0.3, 0.9), (0.5, 1.15), (0.72, 0.85))]
        cable(w, paints[i % 8], [frame @ p for p in (ends[0], *middle_, ends[1])], thick * (1.0 if i % 3 else 1.4))
        for p in ends:
            w.box("slate", "steel", (thick * 3.6, thick * 3.6, thick * 2.6), frame @ Matrix.Translation(p), cut=0.5)
    for side, y in ((1, -0.42), (-1, -0.42), (1, 0.1))[: 3 if count > 6 else 2]:
        p, q = Vector((side * radius * 0.98, half * y, -before * 1.05)), Vector((side * radius * 1.06, half * y, after * 1.05))
        piston(w, frame @ p, frame @ q, thick * 1.9, 0.44)


def limb(w, paint, frame, sizes, joints="ochre", bends=(0, 0)):
    """A leg or an arm as armored pieces with round housings between them, as on the giant. sizes: (length, width, depth, taper)
    from the body outward. Each piece `bends` this far from the one before it."""
    for index, (long, wide, deep, narrow) in enumerate(sizes):
        before = frame
        frame = frame @ turn(bends[index], "X")
        r, half = wide * 0.47, deep * 0.62
        housing(w, before, r, half, "slate", paint, joints, 0)
        bellows(w, frame @ move(0, 0, r * 0.4), wide * 0.38, wide * 0.42, long * 0.34 - r * 0.4, 3, False)
        body = frame @ move(0, 0, long * 0.58)
        w.armor(paint, (wide, deep, long * 0.62), body, (narrow, narrow), thick=0.07)
        w.block((wide, deep, long * 0.9), frame @ move(0, 0, long * 0.52))
        for k, side in enumerate((-1, 1, -1, 1)):  # hoses from one piece to the next
            y = deep * (0.52 if k > 1 else -0.52)
            start = before @ Vector((side * wide * 0.3, y * 0.8, -r * 0.75))
            points = [
                start,
                before @ Vector((side * wide * 0.36, y * 1.32, -r * 0.1)),
                frame @ Vector((side * wide * 0.33, y * 1.2, r * 0.55)),
            ]
            points.append(frame @ Vector((side * wide * 0.3, y * 0.86, long * 0.34)))
            cable(w, ("joint", "slate", "slate", "joint")[k], points, wide * 0.035, 4, 3)
        for side in (-1, 1):  # pistons beside the joint
            p, q = (frame @ Vector((wide * a * side, 0, long * t)) for a, t in ((0.53, 0.02), (0.5, 0.5)))
            piston(w, p, q, wide * 0.055, fine=False)
        frame = frame @ move(0, 0, long)
    return frame


def hand(w, paint, frame, size):
    """A fist that lies open: a palm, four fingers and a thumb."""
    w.armor(paint, (size, size * 0.62, size * 0.7), frame @ move(0, 0, size * 0.35), (1.05, 0.9), thick=0.08, holes=0)
    w.block((size, size * 0.62, size * 0.8), frame @ move(0, 0, size * 0.38))
    for i in range(4):
        at = frame @ move((i - 1.5) * size * 0.27, 0, size * 0.72) @ turn(-9 * (i - 1.5), "Y")
        for k, bend in enumerate((22, 30, 26)):
            at = at @ turn(bend + i * 4, "X")
            long = size * (0.34 - k * 0.05)
            w.box(
                paint,
                "armor",
                (size * 0.2, size * 0.24, long * 0.86),
                at @ move(0, 0, long / 2),
                (0.9, 0.9),
                cut=size * 0.02,
                sides="plain",
            )
            if w.trim:
                w.tube(paint, "steel", [(size * 0.1, -size * 0.12), (size * 0.1, size * 0.12)], at @ turn(90, "Y"), 2, 4, caps="steel")
            at = at @ move(0, 0, long)
    thumb = frame @ move(size * 0.56, 0, size * 0.2) @ turn(46, "Y") @ turn(18, "X")
    for k in range(2):
        w.box(
            paint,
            "armor",
            (size * 0.22, size * 0.24, size * 0.3),
            thumb @ move(0, 0, size * 0.15),
            (0.9, 0.9),
            cut=size * 0.02,
            sides="plain",
        )
        thumb = thumb @ move(0, 0, size * 0.32) @ turn(-24, "Y")


def wide_hand(w, paint, frame, size):
    """The hand of a giant, with its fingers spread, so nobody takes it for a box: a palm, four fingers that dig into the
    ground, and a thumb. A finger is dark at its joints."""
    w.armor(paint, (size, size * 0.46, size * 0.66), frame @ move(0, 0, size * 0.33), (1.12, 0.86), thick=0.07, holes=0)
    w.box("ochre", "hazard", (size * 0.5, size * 0.08, size * 0.2), frame @ move(0, -size * 0.24, size * 0.36), cut=size * 0.012)
    w.block((size * 1.05, size * 0.5, size * 0.7), frame @ move(0, 0, size * 0.35))

    def finger(at, long, wide, bends):
        for k, bend in enumerate(bends):
            at = at @ turn(bend, "X")
            part, thick = long * (1, 0.8, 0.66)[k], wide * (1, 0.9, 0.78)[k]
            w.tube(
                "slate", "machine", [(thick * 0.46, -thick * 0.52), (thick * 0.46, thick * 0.52)], at @ turn(90, "Y"), 4, 3, caps="steel"
            )
            w.box("slate", "steel", (thick * 0.6, thick * 0.6, part), at @ move(0, 0, part / 2))
            last = k == len(bends) - 1
            shell = at @ move(0, 0, part * 0.56)
            w.box(paint, "armor", (thick, thick, part * 0.7), shell, (0.62, 0.55) if last else (0.9, 0.9), cut=size * 0.018, sides="plain")
            w.box(paint, "calm", (thick * 0.6, thick * 0.12, part * 0.4), shell @ move(0, -thick * 0.52, -part * 0.06), cut=size * 0.008)
            w.block((thick, thick, part), at @ move(0, 0, part / 2))
            at = at @ move(0, 0, part)

    for i in range(4):
        spread = frame @ move((i - 1.5) * size * 0.31, 0, size * 0.72) @ turn(11 * (i - 1.5), "Y")
        finger(spread, size * (0.42, 0.5, 0.47, 0.36)[i], size * 0.2, (6 + i * 3, 30 - i * 3, 34))
    finger(frame @ move(size * 0.52, 0, size * 0.16) @ turn(58, "Y"), size * 0.4, size * 0.23, (12, 24))


def cap(w, x, y, z, long, wide, high):
    """Sand that the wind left on something flat, `z` above the ground."""
    n, points = 10, [Vector((x, y, z + high))]
    phase = w.random.uniform(0, 6.28)
    for r, up in ((0.5, 0.72), (1.0, -0.35)):
        for i in range(n):
            a = 2 * math.pi * i / n
            far = r * (1 + 0.14 * math.sin(2 * a + phase) + 0.1 * math.sin(3 * a - phase))
            points.append(Vector((x + math.cos(a) * far * long / 2, y + math.sin(a) * far * wide / 2, z + up * high)))
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    faces += [q for i in range(n) for q in ((1 + i, 1 + n + i, 1 + n + (i + 1) % n), (1 + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n))]
    w.flat("sand", points, faces, True)


def lies_on(w, before, p):
    """How high the highest face is under the sky at a place, among those that were drawn after `before`: the number of faces that
    each mesh had then. None where there is nothing."""
    found = None
    for key, (verts, faces, *_) in w.meshes.items():
        for face in faces[before.get(key, 0) :]:
            corners = [verts[i] for i in face]
            if not min(c.x for c in corners) <= p.x <= max(c.x for c in corners) or not min(c.y for c in corners) <= p.y <= max(
                c.y for c in corners
            ):
                continue
            hit = intersect_ray_tri(*corners[:3], Vector((0, 0, -1)), Vector((p.x, p.y, 1e4)), len(corners) == 3)
            if hit is None:
                continue
            if len(corners) == 4 and not any(
                intersect_ray_tri(corners[0], corners[i], corners[i + 1], Vector((0, 0, -1)), Vector((p.x, p.y, 1e4)), True) for i in (1, 2)
            ):
                continue
            found = hit.z if found is None else max(found, hit.z)
    return found


# How a dead mech ended, in units of which it is 520 high: where its hips are and how far its body leans forward, then for each leg
# where it starts, how far its thigh turns from straight up, how far its knee and its ankle bend, and how far each arm hangs.
POSES = {
    "sits": ((-40, 40, -11), ((18, 96, 0, 84), (18, 50, 102, 62)), ((152, 14), (128, 30))),
    "kneels": ((0, 152, 44), ((6, 172, 97, 10), (-10, 168, 100, 14)), ((133, 6), (124, 20))),
    # To its waist in the sand, with one hand up.
    "sunk": ((0, -34, -24), (), ((150, 40), (18, -34))),
}


def shoulder(w, paint, trim, frame, side):
    """The armor of a shoulder: three plates that overlap like tiles and stand out over the arm, with a bright rim. `frame` is the
    middle of the joint."""
    for k, (lean, out, up, wide, tall) in enumerate(((66, 4, 58, 116, 62), (34, 34, 38, 126, 58), (8, 52, -2, 112, 60))):
        here = frame @ move(0, side * out, up) @ turn(side * lean, "X")
        cuts = (20, 12, 8, 8) if k == 2 else (6, 6, 18, 10)
        w.sheet_plate(paint, ("skin", "hull", "skin")[k], (wide, 9, tall), here, side, cuts, 0.6)
        w.sheet_plate(trim, "calm", (wide * 0.94, 5, 9), here @ move(0, side * 5, 7 - tall / 2), side, (3, 3, 0, 0), 0.3)
        w.box("slate", "machine", (wide * 0.8, 10, tall * 0.7), here @ move(0, -side * 7, 0))
        for x in (-0.4, 0.4):
            w.tube(
                "slate",
                "steel",
                [(5, 0), (5, 5), (3, 7)],
                here @ move(x * wide, side * 4, tall * 0.28) @ turn(-90 * side, "X"),
                1,
                6,
                caps="steel",
            )


def broken_gun(w, paint, frame, long):
    """A cannon on a mount, from its back end at `frame` along +X. Its barrel is bent and torn open at the end."""
    w.box(paint, "hull", (74, 46, 44), frame @ move(26, 0, 0), (0.9, 0.86), cut=2)
    w.box("slate", "machine", (46, 58, 26), frame @ move(20, 0, -6), cut=1)
    w.tube("slate", "steel", [(17, 60), (17, 78), (12.5, 82), (12.5, long * 0.62)], frame @ turn(90, "Y"), 2, 8, caps="steel")
    for x in (92, 112, 132):
        w.tube("slate", "calm", [(12.5, x), (15.5, x + 2), (15.5, x + 9), (12.5, x + 11)], frame @ turn(90, "Y"), 2, 8, caps="steel")
    bent = frame @ move(long * 0.6, 0, 0) @ turn(16, "Y") @ turn(9)
    w.tube("rusted", "rust", [(12.5, 0), (13, long * 0.3), (16, long * 0.38)], bent @ turn(90, "Y"), 2, 8, caps="machine")
    for i in range(6):  # the steel at its end burst outward
        a = i * math.pi / 3
        lip = bent @ move(long * 0.38, math.cos(a) * 15, math.sin(a) * 15) @ turn(math.degrees(a), "X") @ turn(-38, "Z")
        w.box("red", "rust", (w.random.uniform(14, 26), 2, 13), lip @ move(8, 0, 0), (0.5, 0.9), cut=0.3)


def dead_mech(w, paint, second, x, y, turned, tall, pose="sits", torn=0, tilt=0.0, third=None, headless=False):
    """The wreck of a mech that was `tall` meters high when it stood. It "sits", "kneels", is "sunk" to its waist or "lies" on its
    face: none stands, or a pilot takes it for an enemy. Its paint is pale and a third of it is rust, and sand lies on it. `torn` is
    the side whose arm is gone, and `third` the paint of its shoulders."""
    unit, before = tall / 520, {key: len(faces) for key, (_, faces, *_) in w.meshes.items()}
    w.coarse = 1.25 if tall > 110 else 1.7
    base, w.trim = w.base, unit if tall > 110 else 0.0  # the edges of a smaller one are too fine to be seen
    ground = move(x, y) @ turn(turned)
    old = lambda name: "rusted" if name == "red" or w.random.random() < 0.3 else f"old_{name}"
    if pose == "lies":  # with its feet at -X
        w.base = base @ ground @ Matrix.Scale(unit, 4) @ move(-250, 0, 58) @ turn(90 + tilt, "Y")
        hips, lean, arms = move(0, 0, 278), move(0, 0, 322) @ turn(2, "Y"), ((150, 0), (22, 0))
        legs = [(4, 262, 193, 0, 80), (4, 262, 169, 8, 80)]
    else:
        w.base = base @ ground @ Matrix.Scale(unit, 4) @ move(0, 0, -8)
        (back, up, bent), legs, arms = POSES[pose]
        hips = move(back, 0, up) @ turn(bent * 0.4, "Y")
        lean, legs = hips @ move(-12, 0, 46) @ turn(bent * 0.6 + tilt, "Y"), [(at, up, *rest) for at, *rest in legs]
    paint_, tops = f"old_{paint}", []
    plate, w.plate = w.plate, "hull"
    w.armor(paint_, (130, 170, 84), hips, (0.9, 0.86))
    w.block((130, 170, 84), hips)
    w.tube(paint_, "machine", [(44, -10), (38, 34)], lean, 5, 5)
    # The chest: three bands of armor over each other, wide at the shoulders. It is torn open where its arm is gone, and at the belly.
    chest = lean @ move(0, 0, 96)
    loft(w, "slate", ("machine",), [(-64, 44, 70, 20), (0, 62, 90, 26), (64, 50, 78, 24)], chest)
    bands = (((-66, 56, 82, 25), (-14, 68, 96, 30)), ((-20, 75, 103, 32), (38, 80, 110, 34)), ((32, 75, 105, 33), (68, 58, 88, 28)))
    for number, (low, high) in enumerate(bands):
        open_ = {(0, 2), (1, 4 if torn > 0 else 0)}
        lame(w, paint_, chest, low, high, 4, {k for j, k in open_ if j == number}, 1.6)
        for k in range(8):
            here, across, high_ = flat_side(low, high, k, chest)
            if (number, k) in open_:
                torn_open(w, paint_, here, across, high_, 12, 0.17)
            elif k % 2:
                studded(w, paint_, here, across, high_, number + k // 2)
            else:
                layer = here @ turn(-90, "X") @ move((-1) ** (number + k // 2) * across * 0.06, -1.6, 0)
                w.sheet_plate(paint_, "hull", (across * 0.76, 4, high_ * 0.72), layer, -1, (16, 5, 12, 5), 1.2)
    w.box(paint_, "hull", (100, 158, 7), chest @ move(0, 0, 66), (0.9, 0.93), cut=1.6)
    w.armor(old(second), (40, 120, 84), lean @ move(80, 0, 96), (0.8, 0.8), holes=0)
    w.box("old_slate", "machine", (12, 74, 26), lean @ move(104, 0, 62), cut=1.5)
    w.armor(old(paint), (90, 150, 80), lean @ move(-86, 0, 110), (0.8, 0.86))
    for side in (-46, 0, 46):
        long = w.random.uniform(24, 80)  # some of its pipes broke off
        w.pipe("rusted", "rust", lean @ Vector((-116, side, 126)), lean @ Vector((-116 - long * 0.3, side, 126 + long)), 14, 3, 5)
    w.block((190, 214, 140), lean @ move(-20, 0, 96))
    if pose != "lies":  # what it carried on its back: a gun on the side that still has its arm, and a bent mast
        gun = -torn or 1
        broken_gun(w, old(second), lean @ move(-96, gun * 74, 196) @ turn(-gun * 7) @ turn(-9, "Y"), 250)
        w.box("slate", "steel", (30, 30, 34), lean @ move(-84, gun * 74, 164), cut=1)
        low, bend = lean @ Vector((-112, -gun * 70, 150)), lean @ Vector((-124, -gun * 84, 268))
        w.pipe("slate", "steel", low, bend, 4.5, 1, 6)
        w.pipe("rusted", "rust", bend, bend + Vector((-34, -gun * 40, 46)), 3, 1, 5)
    neck = lean @ move(28, 0, 160)
    if headless:
        w.tube("old_slate", "machine", [(34, 0), (30, 16), (18, 20)], neck, 5, 5, caps="steel")
        for i in range(5):
            p = neck @ Vector((math.cos(i * 1.3) * 18, math.sin(i * 1.3) * 18, 14))
            w.bar("rusted", "rust", p, p + neck.to_3x3() @ Vector((w.random.uniform(-26, 26), w.random.uniform(-26, 26), 34)), 5)
    else:
        head = neck @ move(0, 0, 22) @ turn(30, "Y") @ turn(16 if torn > 0 else -20) @ turn(10, "X")
        w.armor(paint_, (78, 84, 62), head @ move(0, 0, 14), (0.76, 0.74), holes=0)
        w.box("old_slate", "machine", (8, 62, 16), head @ move(38, 0, 12), cut=1)
        w.box("rusted", "calm", (60, 16, 26), head @ move(0, 0, 52), (0.7, 0.6), cut=1.5)
        w.block((80, 86, 76), head @ move(0, 0, 18))
    for side, (bend, elbow) in zip((-1, 1), arms):
        w.armor(old(third or paint), (104, 84, 88), lean @ move(0, side * 146, 136) @ turn(-side * 8, "X"), (0.74, 0.7))
        w.block((104, 84, 88), lean @ move(0, side * 146, 136))
        shoulder(w, old(third or paint), "old_bone" if paint != "bone" else "old_slate", lean @ move(0, side * 146, 136), side)
        tops.append((lean @ Vector((0, side * 146, 168)), 74, 58, 12))
        if side == torn:  # torn cables where the arm was
            for i in range(6):
                p = lean @ Vector((-12 + i * 7, side * 172, 110 - i % 3 * 6))
                q = Vector((w.random.uniform(-14, 14), side * w.random.uniform(8, 20), w.random.uniform(-60, -34)))
                w.bar("rusted", "rust", p, p + q, 5)
        else:
            start = lean @ move(10, side * 152, 96) @ turn(bend, "Y") @ turn(90)
            hand(w, paint_, limb(w, old(paint), start, ((92, 58, 60, 0.9), (104, 66, 64, 1.15)), "old_slate", bends=(0, elbow)), 66)
    for side, (at, up, thigh, knee, ankle) in zip((-1, 1), legs):
        start = move(back if pose != "lies" else 0, 0) @ move(at, side * 64, up) @ turn(side * (14 if pose == "sits" else 4))
        start = start @ turn(thigh, "Y") @ turn(90)
        end = limb(w, old(paint), start, ((118, 72, 74, 0.9), (124, 84, 80, 0.8)), "old_slate", bends=(0, knee))
        w.armor(paint_, (92, 116, 40), end @ move(0, -34, 10) @ turn(ankle, "X"), (0.9, 0.8), holes=0)
        w.block((92, 60, 116), end @ move(0, -20, 14))
        if pose == "sits":
            tops.append((start @ Vector((0, 0, 70)) + Vector((0, 0, 36)), 88, 50, 13))
    tops.append((lean @ Vector((-86, 0, 152)), 66, 116, 12))
    placed_ = [(w.base @ p, *size) for p, *size in tops]
    if pose == "lies":
        flat_ = base @ ground @ Matrix.Scale(unit, 4)
        placed_ = [(flat_ @ Vector((x_, y_, 0)), 120, 96, 14) for x_, y_ in ((-190, 62), (-90, -60), (20, 0), (110, 10), (190, 0))]
    w.base, w.trim, w.coarse, w.plate = base, 1.0, 1.0, plate
    grown_ = base.to_scale()[0] * unit
    for p, long, wide, high in placed_:
        for share in (1, 0.7, 0.5):  # on what is flat enough there, or nowhere
            far = long * share * 0.5 * grown_
            around = [(math.cos(a), math.sin(a)) for a in (k * math.pi / 4 for k in range(8))]
            hits = [lies_on(w, before, p + Vector((dx * far, dy * far, 0))) for dx, dy in ((0, 0), *around)]
            if None not in hits and max(hits) - min(hits) < far * 0.6:
                top_ = base.inverted() @ Vector((p.x, p.y, sum(hits) / len(hits)))
                cap(w, *top_, long * unit * share, wide * unit * share, high * unit * share)
                break
    # The wind piled sand against it, and what broke off lies around it.
    for x_, y_, t, long, wide, high in {
        "sits": ((-150, 20, 80, 330, 190, 56), (60, -120, 8, 330, 110, 34), (120, 96, -12, 250, 120, 30)),
        "kneels": ((-150, -40, 60, 330, 190, 44), (60, 90, 20, 300, 150, 36), (90, -100, -20, 220, 120, 26)),
        "sunk": ((-10, 0, 10, 420, 390, 74), (120, 60, 30, 330, 200, 40), (-130, -90, -40, 330, 200, 46)),
        # These end beside its feet and its head. Where the ground falls away behind them, longer ones stuck out like tongues.
        "lies": ((-96, 104, 6, 300, 130, 26), (70, -112, -10, 270, 140, 28)),
    }[pose]:
        p = ground @ Vector((x_ * unit, y_ * unit, 0))
        mound(w, "sand", p.x, p.y, turned + t, long * unit, wide * unit, high * unit, -0.6, under=6.4)
    for a, far, long in ((0.7, 232, 104), (-0.9, 262, 84), (2.2, 240, 92)):  # large plates that stick in the sand
        lies = ground @ move(math.cos(a) * far * unit, math.sin(a) * far * unit, 5 * unit) @ turn(math.degrees(a) + 60) @ turn(62, "X")
        w.sheet_plate(old(paint), "hull", (long * unit, 7 * unit, long * 0.72 * unit), lies, 1, [v * unit for v in (4, 18, 6, 26)])
        w.sheet_plate(
            "slate",
            "machine",
            (long * unit, 7 * unit, long * 0.72 * unit),
            lies @ move(0, -1.5 * unit, 0),
            -1,
            [v * unit for v in (4, 18, 6, 26)],
        )
    for i in range(7):
        a, far, long = i * 2.4 + 0.5, w.random.uniform(250, 380) * unit, w.random.uniform(2, 6)
        lies = (
            ground @ move(math.cos(a) * far, math.sin(a) * far, 0.2) @ turn(w.random.uniform(0, 180)) @ turn(w.random.uniform(-14, 14), "X")
        )
        w.box(old(paint if i % 2 else second), "patched", (long, long * 0.7, 0.7), lies, (0.86, 0.8), cut=0.25)


def scaffold(w, frame, bays, floors, deep=2.4):
    """Steel pipes and boards that people put up around a wreck to take it apart. A bay is 3 meters, a floor 2.5."""
    for i in range(bays + 1):
        for y in (0, deep):
            w.rod("ochre", frame @ Vector((i * 3, y, 0)), frame @ Vector((i * 3, y, floors * 2.5 + 1.1)), 0.12)
    for k in range(1, floors + 1):
        w.box("ochre", "steel", (bays * 3, deep, 0.1), frame @ move(bays * 1.5, deep / 2, k * 2.5))
        for up in (0.55, 1.1):
            w.rod("ochre", frame @ Vector((0, 0, k * 2.5 + up)), frame @ Vector((bays * 3, 0, k * 2.5 + up)), 0.09)
        i = k % bays
        w.rod("ochre", frame @ Vector((i * 3, 0, k * 2.5 - 2.5)), frame @ Vector((i * 3 + 3, 0, k * 2.5)), 0.09)
        w.rod("slate", frame @ Vector((bays * 1.5, 1.2, k * 2.5 - 2.5)), frame @ Vector((bays * 1.5 + 1.2, 1.2, k * 2.5)), 0.3)
    w.block((bays * 3, deep, floors * 2.5), frame @ move(bays * 1.5, deep / 2, floors * 1.25))


# --- what a mech did ---------------------------------------------------------------------------------------------------


def outline():
    """The edge of a footprint, as (ahead, aside) of a foot that is 20 units long."""
    axis = np.arange(-14, 14.1, 0.5)
    field = outside_foot(*np.meshgrid(axis, axis))
    line = measure.approximate_polygon(measure.find_contours(field, 0)[0], 0.2)[:-1]
    return [(column * 0.5 - 14, row * 0.5 - 14) for row, column in line]


OUTLINE = outline()
# The box around a foot: the middle of it ahead, half its length and half its width.
BOX_OF_FOOT = (
    (max(a for a, _ in OUTLINE) + min(a for a, _ in OUTLINE)) / 2,
    (max(a for a, _ in OUTLINE) - min(a for a, _ in OUTLINE)) / 2,
    max(b for _, b in OUTLINE),
)


def pads(print_):
    """The box around a footprint (FOOT in rocks.py): its middle, half its length, half its width and its turn."""
    x, y, turned, size = print_
    ahead, long, wide = (v * size / 20 for v in BOX_OF_FOOT)
    return [(move(x, y) @ turn(turned) @ Vector((ahead, 0, 0)), long, wide, turned)]


def under(prints, x, y, near=0.0):
    """The footprint that a place lies in, or that is less than `near` meters away."""
    for print_ in prints:
        for middle_, long, wide, turned in pads(print_):
            p = turn(-turned) @ (Vector((x, y, 0)) - middle_)
            if abs(p.x) < long + near and abs(p.y) < wide + near:
                return print_
    return None


def rims(w, prints, paved_=()):
    """The ground that was pushed up around each foot: broken slabs that lean outward where it was `paved_`, a list of
    (x, y, turned, long, wide), and earth everywhere else."""
    w.prints = prints
    for print_ in prints:
        size = print_[3]
        for _ in range(round(8 + size / 2)):  # clods that flew out
            a, far = w.random.uniform(0, 6.28), size * (0.55 + 0.75 * w.random.random() ** 1.6)
            x, y, s = print_[0] + math.cos(a) * far, print_[1] + math.sin(a) * far, w.random.uniform(0.35, 1.3) * (0.7 + size / 60)
            if not under(prints, x, y, 0.5):
                lies = turn(w.random.uniform(0, 180)) @ turn(w.random.uniform(-40, 40), "X") @ turn(w.random.uniform(-30, 30), "Y")
                w.box("clod", "calm", (s * 1.4, s, s * 0.8), move(x, y, s * 0.2) @ lies, (0.6, 0.55), bare="b")
        x, y, turned, _ = print_
        on = [
            abs(p.x) < long / 2 + size * 0.2 and abs(p.y) < wide / 2 + size * 0.2
            for p, long, wide in ((turn(-t) @ (Vector((x, y, 0)) - Vector((a, b, 0))), l_, w_) for a, b, t, l_, w_ in paved_)
        ]
        if not any(on):
            raised_rim(w, print_)
            continue
        # Without the low wave of earth under them, the print is a gray shape that somebody cut out. It has dice of its own.
        dice, w.random = w.random, random.Random(round(x * 7 + y * 13))
        raised_rim(w, print_, 0.45)
        w.random = dice
        x, y, turned, _ = print_
        edge = [move(x, y) @ turn(turned) @ Vector((a * size / 20, b * size / 20, 0)) for a, b in OUTLINE]
        middle_ = pads(print_)[0][0]
        first = w.random.randrange(len(edge))
        gone = 0.0
        for i in range(round(len(edge) * 0.6)):  # broken slabs stand around 6 of 10 parts of its edge
            p, q = edge[(first + i) % len(edge)], edge[(first + i + 1) % len(edge)]
            gone += (q - p).length
            if gone < size * 0.13:
                continue
            gone = 0.0
            s = size * w.random.uniform(0.06, 0.1)
            out = math.degrees(math.atan2(q.y - middle_.y, q.x - middle_.x))
            chunk = Matrix.Translation(q) @ turn(out + w.random.uniform(-22, 22)) @ turn(-w.random.uniform(18, 52), "Y")
            w.box(
                "paving",
                "slab" if w.random.random() < 0.3 else "concrete",
                (s * 1.5, s * 1.9, s * 0.4),
                chunk @ move(s * 0.4, 0, s * 0.1),
            )


def rounded(values, more):
    """The numbers of a closed line, `more` times as many and without corners."""
    values = np.asarray(values, float)
    steps_ = np.arange(len(values) * more) / more
    fine = np.stack([np.interp(steps_, np.arange(len(values) + 1), np.append(row, row[0])) for row in values.reshape(len(values), -1).T], 1)
    return ndimage.gaussian_filter1d(fine, more * 0.6, axis=0, mode="wrap")


def raised_rim(w, print_, much=1.0):
    """The earth that a foot pushed up around itself, 1.5 to 4 studs high, or `much` of that. It is one soft wave: from the dark
    floor of the print it gets lighter up to its top, and outside it runs out under the ground over 8 studs. Cracks run from it
    into the ground."""
    x, y, turned, size = print_
    here, unit = move(x, y) @ turn(turned), size / 20
    line = [Vector((a, b, 0)) for a, b in OUTLINE]
    turns = 1 if sum(a.x * b.y - b.x * a.y for a, b in itertools.pairwise([*line, line[0]])) > 0 else -1
    edge = []  # the outline in even steps of about 3 units, with the way out of the foot at each
    for a, b in itertools.pairwise([*line, line[0]]):
        steps_ = max(1, round((b - a).length / 3))
        out = Vector((b.y - a.y, a.x - b.x, 0)).normalized() * turns
        edge += [(a.lerp(b, k / steps_), out) for k in range(steps_)]
    count = len(edge)
    outs = [(edge[i - 1][1] + edge[i][1] + edge[(i + 1) % count][1]).normalized() for i in range(count)]
    highs = [0.15 if w.random.random() < 0.14 else w.random.uniform(0.55, 1.4) for _ in range(count)]
    jags = [[w.random.uniform(-0.25, 0.25) for _ in range(count)] for _ in range(2)]
    # Three times as many places as before, or its top is a row of points.
    more = 3
    places, ways, tops = rounded([p[:2] for p, _ in edge], more), rounded([v[:2] for v in outs], more), rounded(highs, more)[:, 0]
    aside = rounded(np.array(jags).T * 2.2, more)
    rings, many = [], count * more
    for k, (off, up) in enumerate(((-2.1, None), (-1.1, 0.42), (-0.2, 0.86), (0.7, 1.0), (1.7, 0.74), (2.9, 0.3), (4.6, None))):
        shift = aside[:, k % 2] * (0.6 if k < 3 else 1.6)
        ring = (places + ways * (off + shift)[:, None]) * unit
        level = 0.37 if off < 0 else -0.35
        rings.append([here @ Vector((*at, level if up is None else 0.37 + tops[i] * up * much)) for i, at in enumerate(ring)])
    for k, paint in enumerate(("print", "worn", "worn", "clod", "clod", "stain")):
        points, faces = rings[k] + rings[k + 1], []
        for i in range(many):
            j = (i + 1) % many
            for face in ((i, j, many + j), (i, many + j, many + i)):
                a, b, c = (points[v] for v in face)
                faces.append(face if (b - a).cross(c - a).z > 0 else face[::-1])
        w.flat(paint, points, faces, True)
    for i in range(w.random.randrange(3), count, max(1, count // 7)):
        way = outs[i]
        at = edge[i][0] + way * 3.0
        for k in range(3):
            bend = turn(w.random.uniform(-38, 38)) @ way
            to = at + bend * w.random.uniform(1.6, 2.8)
            aside = Vector((-bend.y, bend.x, 0))
            wide = 0.28 - 0.08 * k
            four = [at - aside * wide, to - aside * (wide - 0.08), to + aside * (wide - 0.08), at + aside * wide]
            points = [here @ (q * unit + Vector((0, 0, 0.44))) for q in four]
            up = (points[1] - points[0]).cross(points[2] - points[0]).z > 0
            w.flat("deep", points, [(0, 1, 2, 3) if up else (3, 2, 1, 0)])
            at = to


# --- what lies on the floor of a place ---------------------------------------------------------------------------------


def strip(w, paint, points, wide, z):
    """A flat band along these points."""
    sides_ = []
    for i, p in enumerate(points):
        way = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        aside = Vector((-way.y, way.x, 0)).normalized() * wide / 2
        sides_.append((Vector((p.x, p.y, z)) - aside, Vector((p.x, p.y, z)) + aside))
    for (a, b), (c, d) in itertools.pairwise(sides_):
        w.flat(paint, [a, c, d, b], [(0, 1, 2, 3)])


def ruts(w, control, prints, paint="print", wide=0.8, gauge=2.4, z=0.40):
    """The two tracks that the wheels of a truck left, along a smooth line through four points. A foot that came later wiped
    them out, and so did rock that fell."""
    a, b, c, d = (Vector((p[0], p[1], 0)) for p in control)
    line = []
    for k in range(17):
        t = k / 16
        line.append(a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t**3)
    for side in (-1, 1) if gauge else (0,):
        run = []
        for i, p in enumerate(line):
            way = line[min(i + 1, 16)] - line[max(i - 1, 0)]
            q = p + Vector((-way.y, way.x, 0)).normalized() * side * gauge / 2
            if under(prints, q.x, q.y) or blocked(w, q.x, q.y, 1.0):
                strip_of, run = run, []
            else:
                run.append(q)
                continue
            if len(strip_of) > 1:
                strip(w, paint, strip_of, wide, z + 0.004 * side)
        if len(run) > 1:
            strip(w, paint, run, wide, z + 0.004 * side)


def blot(w, paint, x, y, size, z=0.42):
    """A spot of oil or of darker ground, with a round and uneven border. A dark one has a paler ring around it. With nine straight
    sides and one tone, they looked like shapes that somebody cut out of gray paper."""
    fars, high = [], z
    for _ in range(9):
        fars.append(size * w.random.uniform(0.5, 1.2))
        high = max(high, z + w.random.uniform(0, 0.012))
    fars = rounded(fars, 4)[:, 0]
    for tone, wide, up in ((paint, 1.0, high), *((("worn", 1.3, z - 0.03),) if paint == "deep" else ())):
        ways = [k * 2 * math.pi / len(fars) for k in range(len(fars))]
        # Small waves on its border, more of them on the ring than on the spot.
        far = [r * wide * (1 + 0.06 * math.sin(4 * a + size) + 0.04 * math.sin(7 * a + x + wide)) for r, a in zip(fars, ways)]
        points = [(x + math.cos(a) * r, y + math.sin(a) * r * 0.7, up) for r, a in zip(far, ways)]
        w.flat(tone, points, [tuple(range(len(points)))])


# How wide a patch is, the paints of its layers from its border to its middle, and how much smaller each layer is. The steps between
# them are small, or a patch looks like a sheet that somebody put there.
PATCHES = {
    "sand": ((28, 70), ("edge2", "edge4", "edge5"), 0.76),
    "soot": ((8, 22), ("worn", "soak", "print", "deep"), 0.76),
}


def patchy(w, prints, reach_=168.0, **shares):
    """Drifts of sand and stains of oil and soot, so that a place isn't one even gray. `shares` says how much of the ground each kind of
    PATCHES covers. On slabs lie stains only, and those are small enough to end there."""
    dice, room = random.Random(f"patches of {w.name}"), math.pi * reach_**2
    for kind, share in shares.items():
        (least, most), paints, less = PATCHES[kind]
        covered, spots = 0.0, []
        for _ in range(3000):
            if covered > share * room:
                break
            far, a, half = reach_ * dice.random() ** 0.5, dice.uniform(0, 6.28), dice.uniform(least, most) / 2
            x, y = math.cos(a) * far, math.sin(a) * far
            slab = any(
                abs((back @ Vector((x, y, 0))).x) < l_ and abs((back @ Vector((x, y, 0))).y) < s_
                for back, l_, s_ in getattr(w, "streets", ())
            )
            if slab and kind == "sand" or under(prints, x, y, half * 0.6) or blocked(w, x, y, 1.0):
                continue
            if any(math.hypot(x - b, y - c) < (half + r) * 0.8 for b, c, r in spots):
                continue
            half = min(half, 6.5) if slab else half
            spots.append((x, y, half))
            covered += 2.3 * half**2
            waves = [(n, dice.uniform(0.08, 0.3) / n**0.5, dice.uniform(0, 6.28)) for n in (2, 3, 5, 7, 11, 17)]
            here, count = move(x, y) @ turn(dice.uniform(0, 180)), 44 if kind == "sand" else 36
            low = 0.56 if slab else 0.29 if kind == "sand" else 0.365
            for k, paint in enumerate(paints):
                ring, size = [], half * less**k
                for i in range(count):
                    b = 2 * math.pi * i / count
                    r = size * (1 + sum(high * math.sin(n * b + phase + 0.35 * k) for n, high, phase in waves) + dice.uniform(-0.05, 0.05))
                    ring.append(here @ Vector((math.cos(b) * r * 1.12, math.sin(b) * r * 0.76, low + 0.013 * k)))
                w.flat(paint, ring, [tuple(range(count))])


def floor_marks(w, prints=(), reach_=200.0, yards=(), roads=()):
    """What makes the floor of a place a floor that was used: tracks that lead to its trucks, lane marks and cracks on its
    `yards`, and no spot wider than 120 studs without oil, scrap or stones of 2 to 8 studs."""
    pick = w.random
    stood = standing(w)
    trucks = [
        (frame, p) for (name, frame, _), p in zip(w.props, stood) if name.startswith(("truck", "dumper", "digger")) and name != "truck_flat"
    ]
    for road in roads:  # the ways that trucks took so often that they show
        ruts(w, road, prints, "print", 1.1, 3.0, 0.405)
    for frame, p in trucks[:16]:
        here = w.base.inverted() @ frame
        back = -Vector((here[0][0], here[1][0], 0)).normalized()
        aside = Vector((-back.y, back.x, 0)) * pick.choice((-1, 1))
        start = Vector((p.x, p.y, 0)) + back * 3
        ruts(w, (start, start + back * 22, start + back * 38 + aside * 6, start + back * 55 + aside * pick.uniform(18, 40)), prints)
    for x, y, t, long, wide in yards:
        here = move(x, y) @ turn(t)
        for i in range(int(long // 9)):  # faded paint along both lanes
            for side in (-0.3, 0.3):
                if pick.random() < 0.72:
                    at = here @ Vector((-long / 2 + 5 + i * 9, side * wide, 0))
                    if not under(prints, at.x, at.y, 4):
                        ends = [here @ Vector((-long / 2 + 5 + i * 9 + d, side * wide, 0)) for d in (-2.2, 2.2)]
                        strip(w, "chalk", ends, 0.45, 0.45)
        for _ in range(int(long * wide // 700) + 2):
            at = here @ Vector((pick.uniform(-0.5, 0.5) * long, pick.uniform(-0.5, 0.5) * wide, 0))
            way, line = pick.uniform(0, 6.28), [at]
            for _ in range(7):
                way += pick.uniform(-0.9, 0.9)
                line.append(line[-1] + Vector((math.cos(way), math.sin(way), 0)) * pick.uniform(1.2, 3.2))
            if not any(under(prints, q.x, q.y, 1) for q in line):
                strip(w, "dark", line, 0.28, 0.43)
    cell, count = 27.0, int(reach_ // 27) + 1
    for i in range(-count, count):
        for j in range(-count, count):
            x, y = (i + 0.5) * cell + pick.uniform(-7, 7), (j + 0.5) * cell + pick.uniform(-7, 7)
            if math.hypot(x, y) > reach_ or under(prints, x, y, 3) or blocked(w, x, y, 3):
                continue
            if (i + j) % 2 == 0:
                blot(w, "deep" if pick.random() < 0.4 else "worn", x, y, pick.uniform(3, 7))
            for k in range(pick.randint(4, 7)):
                size = pick.uniform(0.35, 1.0) * (1.6 if k == 0 else 1)
                a, far = pick.uniform(0, 6.28), pick.uniform(0, 8)
                p = Vector((x + math.cos(a) * far, y + math.sin(a) * far, 0))
                if any(math.hypot(p.x - q.x, p.y - q.y) < 4 for q in stood) or under(prints, p.x, p.y, 1):
                    continue
                lies = move(p.x, p.y, size * 0.25) @ turn(pick.uniform(0, 180)) @ turn(pick.uniform(-25, 25), "X")
                if k == 1 and (i + j) % 2:  # a bent sheet or a piece of a beam
                    w.box("rusted", "rust", (size * 3, size * 0.5, size * 0.3), lies, bare="b")
                else:
                    w.box("clod", "calm", (size * 1.5, size * 1.1, size * 0.9), lies, (0.6, 0.55), bare="b")


# How much sand each strip around a place has in its color, from the place outward. wrecks.luau has the same numbers.
BORDER = {"edge1": 0.14, "edge2": 0.28, "edge3": 0.42, "edge4": 0.56, "edge5": 0.7, "edge6": 0.84}


# The least area of a spot of such a sheet.
SPOT = 110


def stain(w, material, color, seed=1, wide=250, prints=()):
    """The ground around a wreck, in the color that the place gave it: soot, rust, dust. It is a thin sheet that nobody can
    point at the end of: tongues of sand reach into it, spots of it lie outside, and around it is a strip in a color between
    the two. It is `wide` studs from its middle at most. The `prints` of mechs are pressed into it, and never lie across its
    edge. Drawn in studs."""
    w.ground = {"material": material, "color": color}
    repaint(w, "sand", "edge3")  # pale heaps on dark ground looked like cloth that was put there later
    step = 2
    axis = np.arange(-wide - 25, wide + 26, step)
    x, y = np.meshgrid(axis, axis)
    pick = np.random.default_rng(seed)
    soft = lambda size: (lambda f: f / f.std())(ndimage.gaussian_filter(pick.standard_normal(x.shape), size / step))
    far, way = np.hypot(x, y), np.arctan2(y, x)
    # Tongues, each about 16 studs wide.
    tongues = ndimage.gaussian_filter1d(pick.standard_normal(360), 1.5, mode="wrap")
    tongues = np.interp((way + math.pi) / (2 * math.pi) * 360, np.arange(361), np.append(tongues, tongues[0]) / tongues.std())
    shape = 0.79 - far / wide + soft(34) * 0.12 + soft(11) * 0.04 + ndimage.gaussian_filter(tongues, 1.6) * 0.045
    foot = np.full(x.shape, 99.0)  # how far a place is from the nearest footprint, below 0 in it
    for print_ in prints:
        for middle_, long, side, turned in pads(print_):
            c, grown = METER @ middle_, METER[0][0]
            a = math.radians(turned)
            u, v = (x - c.x) * math.cos(a) + (y - c.y) * math.sin(a), (y - c.y) * math.cos(a) - (x - c.x) * math.sin(a)
            foot = np.minimum(foot, np.maximum(np.abs(u) - long * grown, np.abs(v) - side * grown))
        shape = np.maximum(shape, 0.05 * (1.3 - np.hypot(x - print_[0] * METER[0][0], y - print_[1] * METER[0][0]) / (print_[3] * 0.8)))
    # Its edge is a strip as wide as a mech, where islands of both grounds lie between each other.
    crumbs = soft(4.4) * 0.03 + soft(2.4) * 0.012
    # It gets thinner toward the border of the level ground. Cutting it off there leaves a round edge with teeth.
    shape -= np.clip((far - wide + 50) / 45, 0, None) * 0.5

    def tidy(field):
        """Without its small spots and holes: sheet leaves those out, and what lies under one would have a hole there."""
        for side in (1, -1):
            parts, count = ndimage.label(field * side > 0)
            small = np.flatnonzero(np.bincount(parts.ravel(), minlength=count + 1) < SPOT / step**2)
            field = np.where(np.isin(parts, small[small > 0]), -0.001 * side, field)
        return field

    # Where the place and each strip of its border end, 11 to 25 studs in the game further out than the one before, or one sees
    # a line. Each has a ragged edge of its own.
    place_ = tidy(shape + crumbs)
    # Smooth, or two edges that meet leave a square corner in every strip.
    out = ndimage.gaussian_filter(ndimage.distance_transform_edt(place_ <= 0) * step, 3)
    strip = 7 * np.clip(1 + soft(16) * 0.3, 0.6, 1.4)
    edges = [place_, *(tidy((strip * i + soft(3) * 1.6 - out) / 60) for i in range(1, len(BORDER) + 1))]
    for paint, field, up in (
        ("stain", edges[0], 0.3),
        # Every strip is closer to the color of the sand than the last. With only three, one still saw where the place ends. Each
        # reaches a little under the one before it.
        *((paint, np.minimum(edges[i], 0.05 - edges[i - 1]), 0.3 - 0.02 * i) for i, paint in enumerate(BORDER, 1)),
    ):
        sheet(w, paint, np.pad(field, 1, constant_values=-1), axis[0] - step, step, up)
    base, w.base = w.base, Matrix()
    # Loose stones of 1 to 4 studs in the game lie on the border.
    rows, columns = np.nonzero((shape + crumbs > -0.12) & (shape + crumbs < 0.04) & (foot > 3))
    for k in pick.choice(len(rows), 260, replace=False):
        size, turned = pick.uniform(0.35, 0.8) * (2 if k % 7 == 0 else 1), pick.uniform(0, 6.28)
        at = Vector((axis[columns[k]] + pick.uniform(-1, 1), axis[rows[k]] + pick.uniform(-1, 1), 0.1))
        ring = [turned + a * 1.257 + pick.uniform(-0.3, 0.3) for a in range(5)]
        points = [at + Vector((math.cos(a), math.sin(a), 0)) * size * pick.uniform(0.75, 1.25) for a in ring]
        # Broken off flat on top, and every corner at another height, or it's a pyramid.
        high, aside = pick.uniform(0.35, 0.6), Vector((pick.uniform(-0.25, 0.25), pick.uniform(-0.25, 0.25), 0))
        top = [(p - at) * pick.uniform(0.55, 0.85) + aside * size + Vector((0, 0, size * (high + pick.uniform(-0.2, 0.2)))) for p in points]
        points += [at + p for p in top]
        w.flat("clod", points, [(a, (a + 1) % 5, (a + 1) % 5 + 5, a + 5) for a in range(5)] + [(5, 6, 7), (5, 7, 8), (5, 8, 9)])
    # The floor of each print: one piece of one color, above every sheet of the place, or they flicker.
    for x, y, turned, size in prints:
        here = METER @ move(x, y) @ turn(turned)
        points = [here @ Vector((a * size / 20, b * size / 20, 0)) + Vector((0, 0, 0.4)) for a, b in OUTLINE]
        faces = [
            f if (points[f[1]] - points[f[0]]).cross(points[f[2]] - points[f[0]]).z > 0 else f[::-1] for f in tessellate_polygon([points])
        ]
        w.flat("print", points, faces)
    w.base = base


def repaint(w, old, new):
    """Gives everything of one paint another one."""
    for key in [key for key in w.meshes if key[0] == old]:
        verts, faces, uvs, round_ = w.meshes.pop(key)
        to = w.meshes.setdefault((new, key[1]), ([], [], [], []))
        n = len(to[0])
        to[0].extend(verts)
        to[1].extend(tuple(n + i for i in face) for face in faces)
        to[2].extend(uvs)
        to[3].extend(round_)


def sheet(w, paint, field, start, step, up):
    """A flat sheet wherever `field` is above 0, `up` studs over the ground. Spots of less than about 30 studs in the game are left
    out, because they look like litter."""
    outer, holes = [], []
    for line in measure.find_contours(field, 0):
        line = measure.approximate_polygon(line, 0.3)[:-1]
        if len(line) < 3:
            continue
        points = [Vector((c * step + start, r * step + start, 0)) for r, c in line]
        area = sum(a.x * b.y - b.x * a.y for a, b in itertools.pairwise([*points, points[0]])) / 2
        # Around a spot the line runs one way, and around a hole in it the other.
        (outer if area < 0 else holes).append((abs(area), points))
    if sum(a for a, _ in holes) > sum(a for a, _ in outer):
        outer, holes = holes, outer
    outer, holes = [one for one in outer if one[0] > SPOT], [one for one in holes if one[0] > 40]
    inside = lambda p, ring: (
        sum(
            (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x
            for a, b in itertools.pairwise([*ring, ring[0]])
        )
        % 2
    )
    base, w.base = w.base, Matrix()
    outer.sort(key=lambda one: one[0])
    left = [hole for _, hole in holes]
    for _, ring in outer:  # from the smallest one, so each hole goes to the spot right around it
        mine = [hole for hole in left if inside(hole[0], ring)]
        left = [hole for hole in left if hole not in mine]
        rings = [ring, *mine]
        points = [p + Vector((0, 0, up)) for one in rings for p in one]
        faces = [
            f if (points[f[1]] - points[f[0]]).cross(points[f[2]] - points[f[0]]).z > 0 else f[::-1] for f in tessellate_polygon(rings)
        ]
        w.flat(paint, points, faces)
    w.base = base


def mound(w, paint, x, y, turned, long, wide, high, z=0.0, rim=0.25, under=0.0):
    """Earth that lies in a low heap: a drift of sand on a street, or what a foot pushed together. Its rim lies `rim` studs under
    the ground, or a ground that isn't quite level shows a gap under it. A large one can lie over the edge of a step. There, its
    side goes `under` studs of the map further down, or it sticks out like a leaf. A drift of sand has no side: its rim goes on
    for 3 studs of the game under the ground, down to 4 studs deep or `under`, where nobody sees where it ends."""
    here = move(x, y, z) @ turn(turned)
    phase = [w.random.uniform(0, 6.28) for _ in range(4)]
    # Sand thins out over its last 6 to 10 studs with a torn border. Other heaps keep their round shape.
    sand = paint == "sand"
    n, rings = (18, (0, 0.3, 0.55, 0.78, 1)) if sand else (14, (0, 0.34, 0.68, 1))
    ragged = [w.random.uniform(0.82, 1.2) if sand else 1.0 for _ in range(n)]
    studs = w.base.to_scale()[0] * GROW  # of the game, in one of this piece's units
    points = [here @ Vector((0, 0, high))]
    for r in rings[1:]:
        for i in range(n):
            a = 2 * math.pi * i / n
            far = r * (1 + 0.16 * math.sin(2 * a + phase[0]) + 0.1 * math.sin(3 * a + phase[1]) + 0.07 * math.sin(5 * a + phase[2]))
            far *= ragged[i] if r > 0.6 else 1.0
            up = high * (1 - r * r) ** 1.2 * (1 + 0.18 * math.sin(2 * a + phase[3])) if r < 1 else -rim - z
            if sand:  # it dips under the ground before its border, so no edge stands out
                up = high * (1 - r * r) ** 2 * (1 + 0.18 * math.sin(2 * a + phase[3])) - z * r**4 - 0.4 / studs * r**4
            points.append(here @ Vector((math.cos(a) * far * long / 2, math.sin(a) * far * wide / 2, up)))
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(rings) - 2):
        a, b = 1 + k * n, 1 + (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces += [(a + i, b + i, b + j), (a + i, b + j, a + j)]
    if paint == "sand":
        edge = len(points) - n
        deep = max(4 / studs, under / w.base.to_scale()[0])
        for p in points[edge:]:
            out = here.inverted() @ p
            points.append(here @ (out + Vector((out.x, out.y, 0)).normalized() * max(3 / studs, deep * 0.7) + Vector((0, 0, -deep))))
    elif under:
        edge = len(points) - n
        points += [p - here.to_3x3() @ Vector((0, 0, under / w.base.to_scale()[0])) for p in points[edge:]]
    if paint == "sand" or under:
        for i in range(n):
            j = (i + 1) % n
            faces += [(edge + i, edge + n + i, edge + n + j), (edge + i, edge + n + j, edge + j)]
    w.flat(paint, points, faces, True)


def drifted(w, places, prints=()):
    """Sand that the wind blew over the edges of streets and yards, on about a third of their length."""
    for x, y, t, long, wide in places:
        for side in (-1, 1):
            for length, off, turned in ((long, wide / 2, t), (wide, long / 2, t + 90)):
                at = -length / 2 + w.random.uniform(0, 12)
                while at < length / 2 - 3:
                    size = w.random.uniform(8, 26)
                    p = move(x, y) @ turn(turned) @ Vector((at + size / 2, side * (off - w.random.uniform(0.2, 1.4)), 0))
                    if at + size < length / 2 + 4 and not under(prints, p.x, p.y, size / 2):
                        mound(
                            w,
                            "sand",
                            p.x,
                            p.y,
                            turned + w.random.uniform(-7, 7),
                            size,
                            w.random.uniform(3.4, 7),
                            w.random.uniform(0.5, 0.95),
                        )
                    at += size + w.random.uniform(14, 44)


def beacons(w, color, prints=(), dashed=False):
    """Two masts at the borders of a place. Their rings glow in its color, and the first one sends a beam into the sky that is seen
    over every hill, so players know from far away where they are."""
    first = w.random.uniform(0, 360)
    # The rings glow at 60% of the place's color. At full strength Roblox blurred each into one flat band.
    ring = "#" + "".join(f"{round(int(color[i : i + 2], 16) * 0.6):02X}" for i in (1, 3, 5))
    for start in (first, first + 180):
        for k in range(24):
            a = math.radians(start + k * 13 * (-1) ** k)
            for far in (150, 128, 172, 106):
                x, y = math.cos(a) * far, math.sin(a) * far
                if not blocked(w, x, y, 12) and not under(prints, x, y, 7) and all(math.hypot(x - q[0], y - q[1]) > 9 for q in standing(w)):
                    w.put("beacon", move(x, y) @ turn(math.degrees(a)), ring)
                    w.beam = w.beam or (w.base @ Vector((x, y, 27)), {"color": color, **({"dashed": True} if dashed else {})})
                    break
            else:
                continue
            break


def standing(w):
    """Where the small things of a wreck stand, in meters."""
    return [w.base.inverted() @ frame.translation for _, frame, _ in w.props]


def rubble(w, x, y, turned, long, wide, high, count, paint="stone", ground="stain"):
    """What broke off: blocks of all sizes on a low heap."""
    mound(w, ground, x, y, turned, long * 1.15, wide * 1.15, high * 0.55)
    for _ in range(count):
        a, far = w.random.uniform(0, 6.28), w.random.random() ** 0.6
        size = w.random.uniform(0.7, 2.6) * (1.2 - 0.6 * far)
        p = (
            move(x, y)
            @ turn(turned)
            @ Vector((math.cos(a) * far * long / 2, math.sin(a) * far * wide / 2, high * 0.5 * (1 - far * far) + size * 0.12))
        )
        lies = turn(w.random.uniform(0, 180)) @ turn(w.random.uniform(-35, 35), "X") @ turn(w.random.uniform(-35, 35), "Y")
        w.box(paint, "concrete", (size * 1.5, size, size * 0.8), Matrix.Translation(p) @ lies, (w.random.uniform(0.6, 0.95),) * 2, cut=0.05)


# Slabs that lay in dust and oil for years: around the lifts and at the tank farm. In the paint of the streets they were the brightest
# thing on the ground there (195 of 255 in the game), and looked like torn paper on dark earth.
PAINT["old_paving"] = "#726B5E"


def crusted(w, places, paint, prints=(), share=0.36, seed=1):
    """Earth that crept over the edges of slabs, on `share` of their length. It has dice of its own, so nothing else moves."""
    dice, w.random = w.random, random.Random(seed)
    for x, y, t, long, wide in places:
        for side in (-1, 1):
            for length, off, turned in ((long, wide / 2, t), (wide, long / 2, t + 90)):
                at = -length / 2 + w.random.uniform(-4, 14)
                while at < length / 2:
                    size = w.random.uniform(9, 24)
                    p = move(x, y) @ turn(turned) @ Vector((at + size / 2, side * (off - w.random.uniform(-0.8, 2.2)), 0))
                    if not under(prints, p.x, p.y, size / 3):
                        heap = w.random.uniform(7, 12), w.random.uniform(1.0, 1.5)
                        mound(w, paint, p.x, p.y, turned + w.random.uniform(-14, 14), size * 1.25, *heap, rim=0.5)
                    at += size + w.random.uniform(0.5, 1.5) * size * (1 / share - 1)
    w.random = dice


def paved(w, x, y, turned, long, wide, prints=(), tile=8.0, paint="paving", whole=False):
    """A street or a yard of concrete slabs, half a stud over the ground. A foot broke those under it, and lifted the ones beside
    it. Some at its edges are gone or came loose, and a few lie beyond its ends, unless people kept it `whole` until then."""
    here = move(x, y) @ turn(turned)
    nx, ny = max(1, round(long / tile)), max(1, round(wide / tile))
    sx, sy = long / nx, wide / ny
    # Where streets cross, only the first one is paved, and each lies a little lower than the one before, or they flicker.
    w.streets = getattr(w, "streets", [])
    earlier = list(w.streets)
    w.streets.append((here.inverted(), long / 2, wide / 2))
    low = 0.15 - 0.02 * (len(earlier) % 8)
    for i in range(nx):
        for j in range(ny):
            at = here @ move((i - (nx - 1) / 2) * sx, (j - (ny - 1) / 2) * sy, low)
            p = at.translation
            if under(prints, p.x, p.y, max(sx, sy) * 0.6):
                continue
            if any(abs((back @ p).x) < a and abs((back @ p).y) < b for back, a, b in earlier):
                continue
            hit = under(prints, p.x, p.y, max(sx, sy) * 1.2)
            if hit:
                away = Vector((p.x - hit[0], p.y - hit[1], 0)).normalized()
                tilt = Matrix.Rotation(math.radians(w.random.uniform(5, 14)), 4, Vector((away.y, -away.x, 0)))
                at = Matrix.Translation(p + Vector((0, 0, 0.5))) @ tilt @ at.to_3x3().to_4x4()
            elif whole:
                pass
            elif w.random.random() < 0.05:
                continue
            elif i in (0, nx - 1) or j in (0, ny - 1):
                luck = w.random.random()
                if luck < 0.09:
                    continue
                if luck < 0.24:
                    loose = turn(w.random.uniform(-9, 9)) @ turn(w.random.uniform(-3, 3), "X") @ turn(w.random.uniform(-3, 3), "Y")
                    at = at @ move(w.random.uniform(-0.6, 0.6), w.random.uniform(-0.6, 0.6), 0.05) @ loose
            w.box(paint, "slab" if w.random.random() < 0.07 else "concrete", (sx * 0.985, sy * 0.985, 0.7), at, bare="b")
    for end in () if whole else (-1, 1):
        for _ in range(round(2 + wide / 9)):
            size = w.random.uniform(0.3, 0.75)
            out = here @ move(end * (long / 2 + w.random.uniform(2, 13)), w.random.uniform(-0.6, 0.6) * wide, -0.16)
            p = out.translation
            if not under(prints, p.x, p.y, 4) and not blocked(w, p.x, p.y, 3):
                lies = turn(w.random.uniform(0, 90)) @ turn(w.random.uniform(-7, 7), "X")
                w.box(paint, "concrete", (sx * size, sy * size, 0.7), out @ lies, bare="b")


# How high the asphalt of a street lies, in meters: 0.4 studs of the game over the colored ground around it. Lower, the marks on
# that ground would come through.
ROAD = 0.41


def streets_of(w, places, prints=()):
    """The streets of a town, each as (x, y, turned, long, wide): asphalt without a gap, a dashed line, cracks, a curb and crossings.
    Sand lies over about a quarter of their edges and over their ends. Only a foot broke them, and there the pieces lie askew."""
    dice = w.random
    frames = [(move(x, y) @ turn(t), long, wide) for x, y, t, long, wide in places]
    w.streets = [*getattr(w, "streets", []), *((here.inverted(), long / 2, wide / 2) for here, long, wide in frames)]
    on = lambda k, p, more=0.0: (
        abs((w.streets[k][0] @ p).x) < w.streets[k][1] + more and abs((w.streets[k][0] @ p).y) < w.streets[k][2] + more
    )
    column, line = CELLS["concrete"]
    swing = lambda v: 0.03 + 0.94 * abs((v / 11) % 2 - 1)  # one picture runs along the whole street, to and fro, without a seam

    for k, (here, long, wide) in enumerate(frames):
        half = wide / 2

        def lie(paint, x0, x1, y0, y1, z=ROAD, here=here):
            corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
            uv = tuple(((column + swing(x + 200)) / 4, (3 - line + swing(y + 200)) / 4) for x, y in corners)
            w.piece(paint, [here @ Vector((x, y, z)) for x, y in corners], uv)

        # Where an earlier street crosses, this one stops at its edge.
        inside_ = [any(on(m, here @ Vector((-long / 2 + s * 0.25, 0, 0))) for m in range(k)) for s in range(int(long * 4) + 1)]
        stops = [-long / 2 + s * 0.25 for s in range(1, len(inside_)) if inside_[s] != inside_[s - 1]]
        cuts = [-long / 2, *stops, long / 2]
        for x0, x1 in itertools.pairwise(cuts):
            if x1 - x0 < 1 or any(on(m, here @ Vector(((x0 + x1) / 2, 0, 0))) for m in range(k)):
                continue
            count = max(1, round((x1 - x0) / 3.2))
            for i in range(count):
                a, b = x0 + (x1 - x0) * i / count, x0 + (x1 - x0) * (i + 1) / count
                for y0, y1 in itertools.pairwise((-half, -half * 0.5, -0.17, 0.17, half * 0.5, half)):
                    p = here @ Vector(((a + b) / 2, (y0 + y1) / 2, 0))
                    line_ = y1 - y0 < 0.5
                    if under(prints, p.x, p.y, 0.6):
                        continue
                    hit = under(prints, p.x, p.y, 3.4)
                    if hit and not line_:  # broken off beside the foot, and tipped toward it
                        away = Vector((p.x - hit[0], p.y - hit[1], 0)).normalized()
                        tilt = Matrix.Rotation(math.radians(dice.uniform(4, 17)), 4, Vector((away.y, -away.x, 0)))
                        for share in (-0.25, 0.25):
                            at = here @ Vector(((a + b) / 2 + share * (b - a), (y0 + y1) / 2, 0))
                            lies = (
                                Matrix.Translation((at.x, at.y, dice.uniform(0.1, 0.5)))
                                @ tilt
                                @ here.to_3x3().to_4x4()
                                @ turn(dice.uniform(-9, 9))
                            )
                            w.box("asphalt", "concrete", ((b - a) * 0.5, y1 - y0, 0.4), lies, (0.96, 0.94), bare="b")
                    else:
                        dash = line_ and i % 2 == 0 and 0 < i < count - 1 and dice.random() < 0.93
                        lie("chalk" if dash else "asphalt", a, b, y0, y1)
            for end, way in ((x0, 1), (x1, -1)):
                if abs(end) > long / 2 - 0.1:
                    continue
                for j in range(round(wide / 1.25)):  # a crossing for people, worn off where wheels run
                    y0 = -half + 0.5 + j * 1.25
                    p = here @ Vector((end + way * 2.6, y0, 0))
                    if y0 + 0.65 < half and not under(prints, p.x, p.y, 3.4):
                        a, b = sorted((end + way * 1.4, end + way * (3.9 - dice.random() * 0.5)))
                        lie("chalk", a, b, y0, y0 + 0.65, ROAD + 0.025)
        other = lambda p, more=0.0, k=k: any(on(m, p, more) for m in range(len(w.streets)) if m != k)
        for side in (-1, 1):
            count = round(long / 3.6)
            for i in range(count):  # the curb. Some of its stones are gone or came loose
                x = (i + 0.5) / count * long - long / 2
                p = here @ Vector((x, side * (half + 0.2), 0))
                if other(p, 1.5) or under(prints, p.x, p.y, 1.5) or dice.random() < 0.05:
                    continue
                askew = turn(dice.uniform(-7, 7)) @ turn(dice.uniform(-5, 5), "X") if dice.random() < 0.08 else Matrix()
                stone_ = here @ move(x, side * (half + 0.2), 0.27) @ askew
                w.box("paving", "concrete", (long / count - 0.06, 0.46, 0.54), stone_, (1, 0.82), bare="b")
            x = -long / 2 + dice.uniform(0, 8)
            while x < long / 2 - 4:  # sand that the wind drove over the curb
                run, deep = dice.uniform(9, 20), dice.uniform(1.0, 2.9)
                sand_tongue(
                    w,
                    here @ move(x + run / 2, side * half) @ turn(0 if side < 0 else 180),
                    run,
                    deep,
                    lambda p, other=other: other(p, 0.5) or under(prints, p.x, p.y, 1),
                )
                x += run + dice.uniform(22, 52)
        for end in (-1, 1):  # nobody sees where a street ends: it runs into the sand
            sand_tongue(w, here @ move(end * long / 2, 0) @ turn(-90 if end < 0 else 90), wide * 1.9, 7, lambda p: False)
        for _ in range(round(long / 11)):
            p = Vector((dice.uniform(-0.5, 0.5) * long, dice.uniform(-0.45, 0.45) * wide, 0))
            way, points = dice.choice((0, 1.57, 3.14, 4.71)) + dice.uniform(-0.5, 0.5), []
            for _ in range(dice.randint(4, 9)):
                q_ = here @ p
                if abs(p.y) > half - 0.1 or abs(p.x) > long / 2 or other(q_) or under(prints, q_.x, q_.y, 3.6):
                    break
                points.append(p.copy())
                way += dice.uniform(-0.8, 0.8)
                p += Vector((math.cos(way), math.sin(way), 0)) * dice.uniform(0.6, 1.7)
            for i, (a, b) in enumerate(itertools.pairwise(points)):
                aside = Vector((a.y - b.y, b.x - a.x, 0)).normalized()
                thick = [0.1 * (1 - (i + n) / len(points)) + 0.03 for n in (0, 1)]
                four = (a - aside * thick[0], b - aside * thick[1], b + aside * thick[1], a + aside * thick[0])
                w.flat("deep", [here @ Vector((v.x, v.y, ROAD + 0.02)) for v in four], [(0, 1, 2, 3)])


def sand_tongue(w, at, long, deep, gone):
    """Ground that the wind drove over the edge of a street: the edge runs along X at `at`, the street lies at +Y. It covers the curb
    and thins out `deep` meters in on the asphalt, with a torn edge. `gone` says where none may lie."""
    dice, count = w.random, max(5, round(long / 1.5))
    rows, reach_ = [], 0.5
    for i in range(count + 1):
        x, full = (i / count - 0.5) * long, max(0.0, math.sin(math.pi * i / count)) ** 0.6
        reach_ = 0.45 * reach_ + 0.55 * dice.uniform(0.25, 1.15)
        into, high = max(0.05, deep * full * reach_), 0.05 + 0.2 * full * dice.uniform(0.6, 1.2)
        rows.append(
            [
                at @ Vector((x + dice.uniform(-0.3, 0.3) * (y > 0), y, z))
                for y, z in (
                    (-2.4 * full - 0.7, 0.1),
                    (-0.5, ROAD + 0.12 * full + high * 0.7),
                    (into * 0.4, ROAD + high * 0.6),
                    (into, ROAD - 0.05),
                )
            ]
        )
    points, faces = [p for row_ in rows for p in row_], []
    for i in range(count):
        if gone(sum(rows[i] + rows[i + 1], Vector()) / 8):
            continue
        faces += [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for j in range(3)]
    w.flat("stain", points, faces, True)


# What may touch a rock: a mast stands where its beam goes up, trains lie around one, and a ship was thrown over one.
TOUCHES = {"beacon", "boxcar", "opencar", "tankcar", "engine", "bow", "hold", "stern"}
# What is left out if a rock stands on it. Everything else is moved out of the rock.
SMALL = {"fence", "garden", "yard", "yard2", "yard3", "sedan", "van", "pole", "street_lamp"}


@functools.cache
def solid_rock(name):
    places, faces = stones()[name]
    return BVHTree.FromPolygons(places, faces)


def off_rocks(w):
    """Moves small things out of the rocks. A sheet or a wall that runs through solid stone looks like a mistake, and `blocked` only
    knows where the middle of a thing is, not how far the foot of a rock reaches. Up to 2 studs of the game may be inside."""
    near = [
        (at, (at @ Matrix.Diagonal((*size, 1))).inverted(), min(size), solid_rock(name)) for name, at, size in w.rocks if name != "Track"
    ]
    up = Vector((0.013, 0.021, 1)).normalized()  # not quite upright, or it runs along the edge between two faces

    def deep(tree, p):
        """How far a place is inside of a rock: from there a line up goes through its surface an odd number of times."""
        q, times = p, 0
        while times < 40 and (hit := tree.ray_cast(q, up)[0]):
            q, times = hit + up * 0.001, times + 1
        return tree.find_nearest(p)[3] if times % 2 else 0.0

    def cut_by(points):
        for at, back, size, tree in near:
            if (points[0] - at.translation).to_2d().length < 150 and any(deep(tree, back @ p) * size > 2 / GROW for p in points if p.z > 0):
                return at.translation
        return None

    kept = []
    for name, frame, paint in w.props:
        thing = MADE.setdefault(name, made(name))
        places = [v for verts, *_ in thing.meshes.values() for v in verts]
        here, moved = frame @ thing.base.inverted(), Vector()
        points = [here @ v for v in places[:: max(1, len(places) // 400)]]
        rock = None if name in TOUCHES else cut_by(points)
        if rock and name in SMALL:
            continue
        for _ in range(16):
            if not rock:
                break
            out = frame.translation - rock
            moved += Vector((out.x, out.y, 0)).normalized() * 1.5
            rock = cut_by([p + moved for p in points])
        p = w.base.inverted() @ (frame.translation + moved)
        on_street = any(abs((back @ p).x) < long + 5 and abs((back @ p).y) < wide + 5 for back, long, wide in getattr(w, "streets", ()))
        if not rock and not (moved.length and on_street and name.rstrip("23") in ("house", "cottage", "barn")):
            kept.append((name, Matrix.Translation(moved) @ frame, paint))
    w.props = kept


def leave(w, name, x, y, turned=0.0, prints=(), paint=None, clear=True, size=1.0):
    """Puts one of the small things where people left it. It is flat if a foot came down on it and tips over beside one."""
    spot = move(x, y) @ turn(turned) @ Matrix.Scale(size, 4)
    if clear and blocked(w, x, y):
        return
    hit = under(prints, x, y, 2.0)
    if hit:
        if name in ("house", "cottage"):
            return  # stamped into the ground: nothing of it lies on the print
        elif name.startswith("truck"):
            w.put("truck_flat", spot, paint)
        else:
            w.put(*stamped(name, spot), paint)
        return
    hit = under(prints, x, y, 9.0)
    if hit and name in ("house", "cottage") and w.random.random() < 0.45:
        # Every other one shows the toes that came down on it.
        broken = sum(one[0] in ("ruin", "house_crushed") for one in w.props)
        w.put("house_crushed" if broken % 2 else "ruin", spot, paint)
        return
    if hit and w.random.random() < 0.7:
        away = Vector((x - hit[0], y - hit[1], 0)).normalized()
        tilt = Matrix.Rotation(math.radians(w.random.uniform(9, 24)), 4, Vector((-away.y, away.x, 0)))
        w.put(name, Matrix.Translation((x, y, -0.6)) @ tilt @ turn(turned) @ Matrix.Scale(size, 4), paint)
        return
    w.put(name, spot, paint)


def blocked(w, x, y, room=9.0):
    """Whether a rock or a part of a dead mech stands here."""
    for name, frame, size in w.rocks:
        if name == "Track":
            continue
        long, wide, _ = (a * b / METER[0][0] / 2 for a, b in zip(ROCKS[name], size))
        p = frame.inverted() @ (w.base @ Vector((x, y, 0)))
        if math.hypot(p.x / METER[0][0] / (long * 1.12 + room), p.y / METER[0][0] / (wide * 1.12 + room)) < 1:
            return True
    for box in w.solid:
        p = box["frame"].inverted() @ (w.base @ Vector((x, y, 1)))
        half = [v / 2 + room * 0.35 / 1 for v in box["size"]]
        if all(abs(p[k]) < half[k] for k in range(3)):
            return True
    return False


def cliff(w, name, x, y, turned=0.0, size=1.0, tall=None):
    """A rock to hide behind, with its foot in the ground. No two stacks side by side are the same one or as high,
    unless something leans on one and `tall` says how high it has to be."""
    if name == "Stack" and not tall:
        luck = random.Random(f"{w.name} {x} {y}")
        name, tall = STACKS[(len(w.rocks) + ord(w.name[0])) % 4], size * luck.uniform(0.86, 1.28)
    high = ROCKS[name][2] * (tall or size)
    at = w.base @ move(x, y) @ turn(turned)
    w.rocks.append((name, move(*at.translation) @ turn(turned) @ move(0, 0, -high * 0.05), (size, size, tall or size)))


def steps(x, y, heading, count, stride, size, sway=0.26):
    """The footprints of a mech that walked in a line: left, right, left."""
    a = math.radians(heading)
    along_, side = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
    spots = []
    for i in range(count):
        p = Vector((x, y)) + along_ * stride * i + side * stride * sway * (1 if i % 2 else -1)
        spots.append((p.x, p.y, heading + (5 if i % 2 else -5), size))
    return spots


def walked(w, x, y, heading, count=7):
    """The way of a mech of 200 studs straight through a place, so that whatever stood in its way is flat or tipped over. Without
    one, tanks and trucks in rows look like toys that somebody lined up. It went around rocks and dead mechs."""
    return [p for p in steps(x, y, heading, count, 38, 17) if not blocked(w, p[0], p[1], 7)]


def row(w, names, x, y, turned, count, gap, prints=(), paint=None, faces=0.0, kicked=False, sizes=(1.0, 1.0)):
    """Small things in a line around (x, y), all turned the same way. If a mech `kicked` them, one in four is flat, one in four
    lies turned beside its place, and one is gone. `sizes` is from how small to how large they are."""
    luck = random.Random(f"{w.name} {x} {y}")
    order = luck.sample(range(count), count)
    names = [names] if isinstance(names, str) else [*names]
    last = None  # never the same thing twice in a row, if there are others
    some = max(1, round(count / 4)) if kicked else 0
    flat_, aside, gone = order[:some], order[some : 2 * some], order[2 * some : 2 * some + (some > 0 and count > 4)]
    for i in range(count):
        out, bend = 0.0, 0.0
        if i in aside:
            out, bend = luck.choice((-1, 1)) * luck.uniform(3.5, 9), luck.choice((-1, 1)) * luck.uniform(15, 60)
        p = move(x, y) @ turn(turned) @ Vector(((i - (count - 1) / 2) * gap, out, 0))
        name = last = w.random.choice([one for one in names if one != last] or names)
        turned_, size = turned + faces + bend + w.random.uniform(-2, 2), luck.uniform(*sizes)
        if i in gone:
            continue
        if i in flat_ and not blocked(w, p.x, p.y):
            w.put(*stamped(name, move(p.x, p.y) @ turn(turned_)), paint)
        else:
            leave(w, name, p.x, p.y, turned_, prints, paint, size=size)


def parked(w, places, prints=(), kinds=("truck", "van", "sedan", "truck")):
    """What people left on the ground: a car or a truck at each (x, y, turned)."""
    for x, y, t in places:
        leave(w, w.random.choice(kinds), x, y, t + w.random.uniform(-9, 9), prints)


def heap(w, x, y, turned, long, wide, high):
    """A hill of containers that a mech swept together. Each is as long as a third of a mech, so the hill shows its size."""
    here = move(x, y) @ turn(turned)
    share = lambda h: max(0.0, 1 - h / high) ** 0.72
    levels = max(3, round(high / 3.6))
    rings = [(share(high * k / 8) * 0.93, high * k / 8) for k in range(8)] + [(0.05, high * 0.97)]
    # What shows between them is more of them, deeper in the shade.
    for paint, two in zip(("blue", "red", "slate", "teal") * 3, itertools.pairwise(rings)):
        w.tube(paint, "corrugated", two, here @ Matrix.Diagonal((long / 2, wide / 2, 1, 1)), 7, 3)
    for k in range(levels + 1):
        z = high * (k + 0.35) / (levels + 1)
        a_, b_ = long / 2 * share(z), wide / 2 * share(z)
        count = max(2, round(math.pi * (a_ + b_) / 5.4))
        for i in range(count):
            a = 2 * math.pi * (i + w.random.uniform(-0.3, 0.3)) / count + k * 0.7
            p = Vector((math.cos(a) * a_, math.sin(a) * b_, z + w.random.uniform(-0.8, 0.8)))
            out = math.degrees(math.atan2(math.sin(a) / max(b_, 1), math.cos(a) / max(a_, 1)))
            lies = turn(out + 90 + w.random.gauss(0, 34)) @ turn(w.random.gauss(0, 15), "Y") @ turn(w.random.gauss(0, 24), "X")
            container(
                w, w.random.choice(FREIGHT), here @ Matrix.Translation(p) @ lies @ Matrix.Diagonal((1, 1, w.random.uniform(0.62, 1), 1))
            )
    for k in range(5):
        z = high * (k + 0.5) / 5
        w.block((long * share(z) * 0.86, wide * share(z) * 0.86, high / 5), here @ move(0, 0, z))


def bow_of(x, y, radius, first, last, count):
    """Places on a part of a circle and which way a line goes there."""
    for i in range(count):
        a = math.radians(first + (last - first) * i / max(1, count - 1))
        yield x + math.cos(a) * radius, y + math.sin(a) * radius, math.degrees(a) + 90


def rails(w, points, prints=()):
    """A railway track: a bed of stone with two rails. It ends where a foot came down."""
    for (x0, y0), (x1, y1) in itertools.pairwise(points):
        long = math.hypot(x1 - x0, y1 - y0)
        count = max(1, round(long / 9))
        t = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for i in range(count):
            s = (i + 0.5) / count
            x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            if under(prints, x, y, 2.5):
                continue
            here = move(x, y) @ turn(t)
            w.box("slate", "concrete", (long / count * 1.03, 4.2, 0.5), here @ move(0, 0, 0.1), (1, 0.8), bare="b")
            for side in (-0.75, 0.75):
                w.box("red", "steel", (long / count * 1.01, 0.18, 0.3), here @ move(0, side, 0.5), bare="b")


def train(w, places, prints=(), paint=None):
    """Wagons at (kind, x, y, turned) or (kind, x, y, turned, height, tipped, rolled)."""
    for kind, x, y, t, *how in places:
        if how:
            z, tip, roll = how
            w.put(kind, move(x, y, z) @ turn(t) @ turn(tip, "Y") @ turn(roll, "X"), paint)
        else:
            leave(w, kind, x, y, t, prints, paint)


def wires(w, masts, height=15.2, half=5.2):
    """Cables from mast to mast, which hang down between them. A mast is (x, y, turned)."""
    for (x0, y0, t0), (x1, y1, t1) in itertools.pairwise(masts):
        for side in (-half, half):
            a, b = move(x0, y0) @ turn(t0) @ Vector((0, side, height)), move(x1, y1) @ turn(t1) @ Vector((0, side, height))
            hang = [a.lerp(b, k / 10) - Z * 14 * k / 10 * (1 - k / 10) for k in range(11)]
            for p, q in itertools.pairwise(hang):
                w.rod("slate", p, q, 0.14, "machine")


# --- the wrecks -------------------------------------------------------------------------------------------------------


def lived_in(w, prints):
    """What people and the one mech did to the ground between the houses: a strip of bare earth around each, a path from its door,
    rubble around those that broke, and dry grass everywhere else."""
    dice, up = w.random, 0.38 / METER[0][0]
    sizes = {
        "house": (11, 8),
        "cottage": (9, 7),
        "ruin": (12, 9),
        "flats": (24, 10),
        "flats_torn": (24, 10),
        "flats_crushed": (24, 10),
        "house_crushed": (11, 8),
        "barn": (16, 10),
        "shop": (14, 9),
        "church": (20, 10),
    }
    stood = []

    def patch(points):
        w.flat("edge4", [(p.x, p.y, up) for p in points], [tuple(range(len(points)))])

    for name, frame, paint in list(w.props):
        name = name.rstrip("23")
        if name not in sizes:
            continue
        here = w.base.inverted() @ frame
        p, t = here.translation, math.degrees(math.atan2(here[1][0], here[0][0]))
        flat_ = Vector((here[0][2], here[1][2], here[2][2])).length < 0.5
        at, (long, wide) = move(p.x, p.y) @ turn(t), sizes[name]
        stood.append((p.x, p.y, long * 0.62))
        ring = []
        for i in range(20):
            a = 2 * math.pi * i / 20
            far = 1 / max(abs(math.cos(a)) / (long / 2), abs(math.sin(a)) / (wide / 2), 1e-6) + dice.uniform(0.6, 1.7)
            ring.append(at @ Vector((math.cos(a) * far, math.sin(a) * far, 0)))
        patch(ring)
        if name in ("house", "cottage", "flats", "flats_torn", "shop"):  # from the door to the street
            bend, end = dice.uniform(-1.6, 1.6), wide / 2 + 6.5
            line = [Vector((bend * (k / 4) ** 2, -wide / 2 - 0.4 - k * (end - wide / 2) / 4, 0)) for k in range(5)]
            half = [dice.uniform(0.5, 0.9) for _ in line]
            patch(
                [at @ (q + Vector((h, 0, 0))) for q, h in zip(line, half)][::-1]
                + [at @ (q - Vector((h, 0, 0))) for q, h in zip(line, half)]
            )
        if name in ("ruin", "flats_torn", "house_crushed", "flats_crushed") or flat_:
            for _ in range(24):
                a, far, s = dice.uniform(0, 6.28), dice.uniform(0.9, 1.9), dice.uniform(0.35, 1.3)
                q = at @ Vector((math.cos(a) * long / 2 * far, math.sin(a) * wide / 2 * far, s * 0.2))
                lies = Matrix.Translation(q) @ turn(dice.uniform(0, 180)) @ turn(dice.uniform(-28, 28), "Y")
                w.box(dice.choice(("bone", "bone", "brick", "slate")), "concrete", (s * 1.6, s, s * 0.7), lies, (0.8, 0.8), bare="b")
    grown_, tried = 0, 0
    while grown_ < 330 and tried < 4000:
        tried += 1
        a, far = dice.uniform(0, 6.28), 218 * dice.random() ** 0.5
        x, y = math.cos(a) * far, math.sin(a) * far
        on_street = any(
            abs((back @ Vector((x, y, 0))).x) < l_ + 0.6 and abs((back @ Vector((x, y, 0))).y) < s_ + 0.6 for back, l_, s_ in w.streets
        )
        if on_street or under(prints, x, y, 1) or blocked(w, x, y, 1) or any(math.hypot(x - b, y - c) < r for b, c, r in stood):
            continue
        grown_ += 1
        for _ in range(dice.randint(4, 7)):  # blades, seen from both sides
            b, high, lean = dice.uniform(0, 6.28), dice.uniform(0.5, 1.5), dice.uniform(0.2, 0.9)
            foot = Vector((x + dice.gauss(0, 0.5), y + dice.gauss(0, 0.5), 0))
            side, tip = Vector((-math.sin(b), math.cos(b), 0)) * 0.14, foot + Vector((math.cos(b) * lean, math.sin(b) * lean, high))
            w.flat("clod", [foot - side, foot + side, tip], [(0, 1, 2), (2, 1, 0)])


def bund(w, x0, x1, y0, y1, prints):
    """The low wall around a group of tanks, which catches what runs out. Parts of it are kicked over or gone."""
    for (ax, ay), (bx, by) in itertools.pairwise(((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))):
        long = math.hypot(bx - ax, by - ay)
        count, t = max(1, round(long / 7)), math.degrees(math.atan2(by - ay, bx - ax))
        for i in range(count):
            x, y = ax + (bx - ax) * (i + 0.5) / count, ay + (by - ay) * (i + 0.5) / count
            if under(prints, x, y, 3) or blocked(w, x, y, 2) or w.random.random() < 0.07:
                continue
            here = move(x, y) @ turn(t)
            if w.random.random() < 0.07:
                here = here @ turn(w.random.choice((-1, 1)) * w.random.uniform(20, 70), "X")
            w.box("wall", "concrete", (long / count * 0.97, 0.9, 1.6), here @ move(0, 0, 0.75), (1, 0.6), bare="b")
            w.box("bone", "concrete", (long / count * 0.97, 0.7, 0.25), here @ move(0, 0, 1.65), bare="b")
            w.box("wall", "concrete", (0.9, 1.3, 1.9), here @ move(-long / count / 2, 0, 0.8), (0.9, 0.7), bare="b")


def oil(w, x, y, size, prints):
    """A stain of oil on the slabs: a wide pale edge and a darker middle. `size` is half its width."""
    if under(prints, x, y, size) or blocked(w, x, y, size * 0.6):
        return
    blot(w, "worn", x, y, size, 0.56)
    blot(w, "deep", x + size * 0.12, y - size * 0.06, size * 0.45, 0.6)


def fenced(w, x0, x1, y0, y1, prints):
    """A wire fence around what bites: posts and three wires, with a gap on its south side."""
    corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))
    for side, ((ax, ay), (bx, by)) in enumerate(itertools.pairwise(corners)):
        long = math.hypot(bx - ax, by - ay)
        count = max(1, round(long / 4))
        for i in range(count):
            p = Vector((ax, ay, 0)).lerp(Vector((bx, by, 0)), i / count)
            q = Vector((ax, ay, 0)).lerp(Vector((bx, by, 0)), (i + 1) / count)
            if under(prints, p.x, p.y, 2) or (side == 0 and i in (1, 2)):
                continue
            w.box("slate", "steel", (0.55, 0.55, 3), move(p.x, p.y, 1.5), bare="b")
            if under(prints, q.x, q.y, 2) or (side == 0 and i == 0):
                continue
            for z in (0.8, 1.7, 2.6):
                w.rod("bone", (p.x, p.y, z), (q.x, q.y, z), 0.24)


def ditch(w, points, prints):
    """A cable ditch: two curbs of concrete with dark between them, under covers of which some are gone."""
    for (ax, ay), (bx, by) in itertools.pairwise(points):
        long = math.hypot(bx - ax, by - ay)
        count, t = max(1, round(long / 3)), math.degrees(math.atan2(by - ay, bx - ax))
        for i in range(count):
            x, y = ax + (bx - ax) * (i + 0.5) / count, ay + (by - ay) * (i + 0.5) / count
            if under(prints, x, y, 2) or blocked(w, x, y, 1):
                continue
            here = move(x, y) @ turn(t)
            w.box("dark", "calm", (long / count, 1.5, 0.2), here @ move(0, 0, 0.5), bare="b")
            for side in (-1, 1):
                w.box("bone", "concrete", (long / count * 0.98, 0.4, 0.5), here @ move(0, side * 0.95, 0.6), bare="b")
            if w.random.random() < 0.65:
                askew = turn(w.random.uniform(-25, 25)) if w.random.random() < 0.12 else Matrix()
                w.box("slate", "steel", (long / count * 0.9, 2.0, 0.2), here @ move(0, 0, 0.9) @ askew, bare="b")
            else:
                for offset, paint in ((-0.35, "red"), (0.3, "ochre")):
                    w.rod(paint, here @ Vector((-long / count / 2, offset, 0.7)), here @ Vector((long / count / 2, offset, 0.7)), 0.3)


def quay(w, x, y, turned, long, wide, prints, repairs=()):
    """The slabs of a quay whose ground gave way: one in five sank or broke in two, and at `repairs` they were patched with
    darker ones."""
    here = move(x, y) @ turn(turned)
    nx, ny = max(1, round(long / 8)), max(1, round(wide / 8))
    sx, sy = long / nx, wide / ny
    w.streets = getattr(w, "streets", [])
    earlier = list(w.streets)
    w.streets.append((here.inverted(), long / 2, wide / 2))
    low = 0.15 - 0.02 * (len(earlier) % 8)
    for i in range(nx):
        for j in range(ny):
            at = here @ move((i - (nx - 1) / 2) * sx, (j - (ny - 1) / 2) * sy, low)
            p = at.translation
            if under(prints, p.x, p.y, max(sx, sy) * 0.6) or any(abs((back @ p).x) < a and abs((back @ p).y) < b for back, a, b in earlier):
                continue
            patch = any(abs(i - a) <= 1 and 0 <= j - b <= 1 for a, b in repairs)
            paint = "asphalt" if patch else "paving"
            luck = 1.0 if patch else w.random.random()
            if luck < 0.04:  # gone
                continue
            if luck < 0.12:  # broken in two, each piece leaning into the crack
                t = w.random.uniform(-20, 20)
                for side in (-1, 1):
                    piece = at @ turn(t * 0.3) @ move(side * sx * 0.25, 0, -0.08) @ turn(side * w.random.uniform(4, 7), "Y")
                    w.box(paint, "concrete", (sx * 0.45, sy * 0.95, 0.7), piece, bare="b")
                continue
            if luck < 0.22:  # sunk
                at = at @ move(0, 0, -0.3) @ turn(w.random.uniform(-2.5, 2.5), "X") @ turn(w.random.uniform(-2.5, 2.5), "Y")
                paint = "wall" if w.random.random() < 0.3 else paint
            w.box(paint, "concrete", (sx * 0.97, sy * 0.97, 0.7), at, bare="b")


def drift(w, at, long):
    """Sand that leans on a wall along X at `at`, highest against it, with a torn edge that runs out in front (-Y)."""
    count = 7
    points = []
    for i in range(count + 1):
        x = (i / count - 0.5) * long
        full = math.sin(math.pi * (i + 0.35) / (count + 0.7))
        high, out = w.random.uniform(0.7, 1.2) * full, w.random.uniform(2.2, 4.2) * full + 0.3
        points += [at @ Vector((x, 0, high + 0.2)), at @ Vector((x, -out * 0.45, high * 0.45 + 0.2)), at @ Vector((x, -out, -0.15))]
    faces = []
    for i in range(count):
        for j in (0, 1):
            a = i * 3 + j
            faces += [(a, a + 1, a + 4), (a, a + 4, a + 3)]
    w.flat("sand", points, faces, True)


def at_foot(w, name, x, y, faces, prints):
    """What lies against the walls of a house: sand that the wind drove there on half of its sides, and what people put out."""
    long, wide = {"house": (11, 8), "cottage": (9, 7), "barn": (18, 11), "flats": (24, 10), "shop": (15, 11)}[name]
    if under(prints, x, y, 4) or blocked(w, x, y):
        return
    here = move(x, y) @ turn(faces)
    # Sand on two of the walls behind and beside, and what people put out beside the door, where the street sees it.
    for side, run, off in w.random.sample(((180, long, wide / 2), (90, wide, long / 2), (270, wide, long / 2)), 2):
        drift(w, here @ turn(side) @ move(w.random.uniform(-0.15, 0.15) * run, -off), run * w.random.uniform(0.8, 1.15))
    for share in (-0.3, 0.3) if long > 20 else (w.random.choice((-0.28, 0.28)),):
        p = here @ Vector((share * long, -wide / 2 - 1.5, 0))
        leave(w, w.random.choice(("yard", "yard2", "yard3")), p.x, p.y, faces, prints, size=1.3)


def town():
    """A small town that the biggest kind of mech walked through until it fell on its last houses."""
    w = Wreck("Town", 31)
    cliff(w, "Wall", 23, 103, 38, 0.85)
    cliff(w, "Stack", 219, 1, 164, 0.8)
    cliff(w, "Butte", -152, 118, 52)
    cliff(w, "Wall", 128, -146, 12)
    cliff(w, "Stack", -196, -58, 40)
    cliff(w, "Wall", 58, 206, -8, 1.05)
    dead_mech(w, "teal", "bone", 112, 66, 36, 113, "lies", 1, 3)
    dead_mech(w, "orange", "slate", -20, -176, 60, 36, "sits", 1)
    # It came from the edge of the town and went straight through the houses.
    prints = steps(-172, -186, 41, 9, 40, 25, 0.22) + walked(w, 190, -120, 152, 7)
    streets = ((0, -52, 0, 440, 9), (-74, 10, 90, 380, 9), (30, 26, 0, 200, 8), (46, -40, 90, 220, 8), (-40, -124, 0, 250, 8))
    streets_of(w, streets, prints)
    rims(w, prints, streets)
    w.put("church", move(-40, -14) @ turn(180), "teal")
    # What stands on the main street keeps to one line, 5 meters from its curb, like the houses.
    leave(w, "pumps", -98, -66, 0, prints, "red")
    leave(w, "shop", -98, -80, 180, prints, "ochre")
    leave(w, "watertower", 8, 52, 0, prints, "mark_green")
    w.put("flats_crushed", move(80, -67.5) @ turn(-8), "faded")  # the second walker came down on it
    leave(w, "flats", 150, -37.5, 0, prints)
    w.put("flats_torn", move(-3, -67) @ turn(180), None)  # the mech brushed it when it walked past
    houses = ("house", "house", "cottage", "cottage", "house", "barn")
    sizes = {"house": (12, 8), "cottage": (10, 7), "barn": (18, 11)}
    taken = [(-40, -14, 20), (-98, -74, 14), (8, 52, 8), (-3, -67, 14), (80, -67.5, 15), (150, -37.5, 14)]
    for x, y, t, long, wide in streets:
        here = move(x, y) @ turn(t)
        for side in (-1, 1):
            d = -long / 2 + 12
            while d < long / 2 - 8:
                name = w.random.choice(houses)
                along_, back = sizes[name]  # their fronts stand in one line, 14 studs of the game from the curb
                p = here @ Vector((d + along_ / 2, side * (wide / 2 + 5 + back / 2), 0))
                d += along_ + w.random.uniform(3, 7)
                crossing = any(
                    abs((turn(-t2) @ (p - Vector((x2, y2, 0)))).x) < l2 / 2 + 4
                    and abs((turn(-t2) @ (p - Vector((x2, y2, 0)))).y) < w2 / 2 + 6.5
                    for x2, y2, t2, l2, w2 in streets
                )
                if crossing or p.length > 236 or any(math.hypot(p.x - a, p.y - b) < r + 6 for a, b, r in taken):
                    continue
                taken.append((p.x, p.y, 6))
                faces = t + (180 if side > 0 else 0) + w.random.uniform(-1.5, 1.5)
                leave(w, name, p.x, p.y, faces, prints)
                at_foot(w, name, p.x, p.y, faces, prints)
                yard = Vector((p.x, p.y, 0)) + turn(t) @ Vector((0, side * 9, 0))
                if w.random.random() < 0.75 and not any(math.hypot(yard.x - a, yard.y - b) < r for a, b, r in taken):
                    leave(w, "garden", yard.x, yard.y, faces + w.random.uniform(-10, 10), prints)
                yard += turn(t) @ Vector((0, side * 4, 0))
                if w.random.random() < 0.8 and not any(math.hypot(yard.x - a, yard.y - b) < r + 1 for a, b, r in taken):
                    leave(w, "fence", yard.x, yard.y, t + w.random.uniform(-3, 3), prints)
        for i in range(int(long // 34)):  # the power line, and what was parked
            p = here @ Vector((-long / 2 + 17 + i * 34, wide / 2 + 1.4, 0))
            leave(w, "pole", p.x, p.y, t + 90, prints, "bone")
            q = here @ Vector((-long / 2 + w.random.uniform(4, 30) + i * 34, w.random.choice((-1, 1)) * wide * 0.27, 0.45))
            kind = w.random.choice(("sedan", "sedan", "van", "sedan", "bus", "truck"))
            if not blocked(w, q.x, q.y):
                leave(w, kind, q.x, q.y, t + w.random.choice((0, 180)) + w.random.uniform(-9, 9), prints)
    for name, x, y, t in (("flats", 150, -37.5, 0), ("shop", -98, -80, 180)):
        at_foot(w, name, x, y, t, prints)
    lived_in(w, prints)
    for x, y in ((0, 10), (-130, -110), (96, -96), (-60, 170)):
        w.spot(x, y, 2)
    return w


def harbor():
    """A small harbor that fell dry. Mechs broke its coasters like twigs."""
    w = Wreck("Harbor", 32)
    cliff(w, "Arch", 177, -78, 80, 0.95)
    cliff(w, "Wall", -37, -212, 166, 0.7)
    cliff(w, "Stack", -213, 5, 95)
    cliff(w, "Stack", 115, 43, 137, 0.8)
    cliff(w, "Fin", 150, 118, -38)
    cliff(w, "Wall", -148, -96, 28)
    cliff(w, "Stack", 36, 26, 10, 0.52, 0.32)
    cliff(w, "Stack", -20, 44, 70, 0.9)
    cliff(w, "Wall", 10, 196, 6)
    dead_mech(w, "bone", "slate", -128, 112, -58, 92, "sits", 1, third="red")
    prints = steps(-214, -40, 8, 6, 26, 11) + steps(70, -196, 76, 5, 58, 26) + walked(w, -130, -176, 62, 5)
    quays = ((0, -106, 0, 330, 34), (0, -152, 0, 200, 10))
    quay(w, *quays[0], prints, repairs=((11, 0), (27, 2)))
    quay(w, *quays[1], prints)
    rims(w, prints, quays)
    for x, y, size in ((-96, -104, 9), (-18, -112, 13), (52, -100, 8), (132, -110, 11), (-60, -150, 7)):
        oil(w, x, y, size, prints)
    for y in (-97.4, -90.6):  # the rails that the cranes ran on
        for i in range(36):
            x = -160 + i * 9
            if not under(prints, x, y, 3) and not blocked(w, x, y, 1):
                w.box("rusted", "steel", (8.8, 0.45, 0.4), move(x, y, 0.72), (1, 0.6), bare="b")
    for i in range(30):  # bollards along the water side, and rope that was left beside some
        x, y = -158 + i * 11, -89.6
        if under(prints, x, y, 2) or blocked(w, x, y, 1):
            continue
        w.tube("ochre" if i % 3 == 0 else "slate", "calm", [(0.75, 0.4), (0.5, 0.8), (0.5, 1.5), (0.85, 1.8), (0.2, 2.1)], move(x, y), 2, 4)
        if i % 4 == 1:
            for k, r in enumerate((1.25, 0.95, 0.65)):
                z = 0.52 + k * 0.24
                w.tube("old_ochre", "calm", [(r, z), (r - 0.15, z + 0.26), (r - 0.32, z)], move(x + 2.6, y - 1.8), 2, 5)
    drifted(w, quays, prints)

    def coaster(x, y, turned, paint, parts):
        """`parts`: for the stern, the middle and the bow a place along the ship, how far it leans and how far it tips."""
        here = move(x, y) @ turn(turned)
        for name, (at, z, lean, tip) in zip(("stern", "hold", "bow"), parts):
            spot = here @ move(at, 0, z)
            w.put(*(stamped(name, spot) if lean is None else (name, spot @ turn(lean, "X") @ turn(tip, "Y"))), paint)

    coaster(-46, -61, 4, "teal", ((-20, -0.4, 6, 0), (0, -0.4, 6, 0), (20, -0.4, 6, 0)))  # as it ran dry
    coaster(74, -52, -14, "ochre", ((-21, 0.4, 7, 14), (1, 0, None, 0), (23, -1.7, -5, -6)))  # a foot came down on its middle
    bow_ = move(74, -52) @ turn(-14) @ move(23, 0, 0)
    for x, y, t in (
        (-6, -4.6, 0), (0, -4.8, 4), (5.5, -3.6, 24), (9.5, -0.6, 90), (6, 3.4, -28), (0, 4.8, -3), (-6, 4.6, 0),
    ):  # fmt: skip
        p = bow_ @ Vector((x, y, 0))  # the mud that its keel pushed up
        mound(w, "clod", p.x, p.y, -14 + t, 8.5, 3.8, w.random.uniform(1.2, 1.7))
    coaster(36, 26, 66, "slate", ((-17.5, 13.5, -4, -48), (0, 19.6, 4, 3), (20.5, 15.5, -3, 30)))  # thrown over a rock
    coaster(-116, 78, 24, "orange", ((-24, 1, 90, 0), (0, 5, 60, 6), (26, 0, -84, 4)))
    for name, x, y, t, roll in (
        ("tug", -10, -34, 40, 9), ("tug", 142, -10, 150, 24), ("tug", -70, 26, 200, -8), ("boat", 20, -66, 20, 12), ("boat", -92, -34, 70, 70),
        ("boat", 60, 60, 110, -14), ("boat", 128, -44, 10, 10), ("boat", -30, 84, 300, 88), ("boat", 10, 100, 240, -12), ("boat", 84, 104, 30, 10),
        ("tug", 60, 150, 20, 8), ("boat", -178, 10, 130, 14), ("boat", 176, 20, 80, -12),
    ):  # fmt: skip
        if under(prints, x, y, 4):
            w.put(name, move(x, y) @ turn(t) @ FLAT)
        else:
            w.put(name, move(x, y, 1.2 if abs(roll) > 40 else -0.3) @ turn(t) @ turn(roll, "X"))
    for x, t in ((-120, 70), (-66, 110), (4, 84), (124, 95)):
        leave(w, "quay_crane", x, -94, t, prints, "ochre")
    w.put("quay_crane", move(-28, -98, 3.4) @ turn(200) @ turn(90, "X"), "ochre")
    for i in range(9):
        for j in range(2):
            x = -142 + i * 32 + w.random.uniform(-3, 3)
            for k in range(w.random.choice((1, 2, 3))):
                name = w.random.choice(("cans", "cans_low", "cans_high", "box"))
                leave(w, name, x + k * 0.8, -118 + j * 13 - k * 5.4 + 3, w.random.uniform(-4, 4), prints)
    for x, t in ((-108, 0), (-52, 0), (4, 0), (112, 0)):
        leave(w, "hall", x, -172, t, prints, "mark_cyan")
    for i in range(12):
        x = w.random.uniform(-150, 150)
        leave(
            w,
            w.random.choice(("truck", "van", "sedan", "truck")),
            x,
            w.random.choice((-151, -96, -128)) + w.random.uniform(-2, 2),
            w.random.choice((0, 180, 90)) + w.random.uniform(-12, 12),
            prints,
        )
    for i in range(5):
        leave(w, "street_lamp", -132 + i * 60, -90, 90, prints)
    # Behind each boat that was dragged or thrown, the furrow of its keel.
    for x, y, t, long in (
        (-104, -65, 4, 55),
        (-10, -34, 40, 40),
        (20, -66, 20, 34),
        (60, 60, 110, 30),
        (-70, 26, 200, 36),
        (60, 150, 20, 45),
    ):
        way, at = turn(t) @ Vector((-1, 0, 0)), Vector((x, y, 0))
        end = at + way * long + turn(t) @ Vector((0, long * 0.18, 0))
        ruts(w, (at, at + way * long * 0.35, at + way * long * 0.7, end), prints, "print", 2.4, 0, 0.41)
        ruts(w, (at, at + way * long * 0.35, at + way * long * 0.7, end), prints, "clod", 0.7, 4.6, 0.46)
    floor_marks(
        w, prints, yards=quays[1:], roads=(((-160, -80), (-80, -10), (20, -100), (140, -92)), ((0, -92), (30, -40), (0, 30), (-50, 60)))
    )
    for x, y in ((0, -10), (-150, 30), (110, -90), (-40, 140)):
        w.spot(x, y, 2)
    return w


def shuffled(w, x, y, prints):
    """Containers in a row, as people left them: none stands exactly in its line, and some were pulled halfway out of it."""
    turned = w.random.gauss(0, 3.5)
    x, y = x + w.random.uniform(-0.8, 0.8), y + w.random.uniform(-1.6, 1.6)
    if w.random.random() < 0.18:
        x, y, turned = x + w.random.uniform(-3, 3), y + w.random.choice((-1, 1)) * w.random.uniform(3, 5), w.random.uniform(-28, 28)
    leave(w, w.random.choice(("cans", "cans_low", "cans_high", "box")), x, y, turned + w.random.choice((0, 180)), prints)


def container_yard():
    """A container port that a mech cleared with its feet: rows of containers like bricks, and hills of those it kicked away."""
    w = Wreck("ContainerYard", 3)
    cliff(w, "Wall", -74, -196, 154, 0.85)
    cliff(w, "Stack", -207, 15, 6)
    cliff(w, "Stack", 76, -39, 4, 0.8)
    cliff(w, "Fin", -112, 136, 24)
    cliff(w, "Wall", 176, -70, 78)
    cliff(w, "Stack", -190, -76, 10, 1.05)
    heap(w, 104, 104, -24, 118, 70, 54)
    heap(w, -44, -40, 30, 84, 52, 40)
    dead_mech(w, "ochre", "slate", 40, -186, 96, 62, "lies", 1, 3)
    prints = steps(176, 20, 197, 5, 56, 26) + steps(-160, -152, 32, 4, 26, 11) + walked(w, 110, -176, 128, 5)
    yards = ((-20, -108, 0, 260, 62), (30, 16, 0, 230, 54), (-150, 8, 90, 120, 30))
    for x, y, t, long, wide in yards:
        paved(w, x, y, t, long, wide, prints, 10)
    rims(w, prints, yards)
    drifted(w, yards, prints)
    for x in range(-138, 112, 14):
        for y in (-128, -112, -96):
            if w.random.random() < 0.72:
                shuffled(w, x, y, prints)
    for x in range(-72, 142, 14):
        for y in (-2, 12, 34):
            if w.random.random() < 0.6:
                shuffled(w, x, y, prints)
    for x, y, t in ((-80, -78, 0), (34, -78, 0), (100, 52, 180)):
        leave(w, "quay_crane", x, y, t, prints, "ochre")
    w.put("quay_crane", move(-6, 60, 3.4) @ turn(24) @ turn(90, "X"), "ochre")
    row(w, "hall", -150, 8, 90, 3, 38, prints, "mark_orange")
    row(w, "hall", 40, 196, 4, 3, 40, prints)
    parked(
        w,
        (
            (-104, -78, 0),
            (0, -80, 180),
            (70, -80, 0),
            (120, -120, 90),
            (-20, 48, 10),
            (60, 60, 170),
            (-176, 60, 80),
            (150, -150, 40),
            (10, 170, 0),
            (74, 172, 180),
        ),
        prints,
    )
    row(w, "cabin", 134, -108, 90, 3, 8, prints)
    for i in range(6):
        leave(w, "street_lamp", -130 + i * 48, -74, 90, prints)
    for x, y in ((0, -150), (-100, 60), (140, 30), (60, 150)):
        w.spot(x, y, 2)
    return w


def power_plant():
    """A small power station, and the mech that fell into its lines."""
    w = Wreck("PowerPlant", 4)
    cliff(w, "Wall", -40, 101, 9, 0.85)
    cliff(w, "Stack", -202, -59, 44)
    cliff(w, "Stack", -15, 210, 135, 0.8)
    cliff(w, "Butte", 140, 126, 132)
    cliff(w, "Wall", -176, 96, 64, 1.05)
    cliff(w, "Wall", 60, -196, -6)
    cliff(w, "Stack", 196, -48, 30, 0.95)
    dead_mech(w, "slate", "ochre", -96, -100, 52, 104, "lies", -1, 2)
    # One came from the south and walked straight through the second hall.
    prints = steps(-230, -10, 14, 4, 60, 26) + steps(40, 214, 268, 5, 25, 11) + steps(18, -150, 85, 4, 48, 26)
    prints += walked(w, 190, -90, 158, 6)
    yards = ((36, -4, 0, 190, 84), (20, 66, 0, 120, 30))
    for x, y, t, long, wide in yards:
        paved(w, x, y, t, long, wide, prints)
    rims(w, prints, yards)
    drifted(w, yards, prints)
    slabs = (
        (-52, -74, 6, 72, 34),
        (26, -112, -8, 90, 40),
        (-24, -152, 4, 62, 36),
        (-96, -26, 80, 70, 40),
        (-112, 34, 10, 60, 44),
        (96, -138, 20, 50, 34),
        (-44, 84, -4, 56, 28),
    )
    for x, y, t, long, wide in slabs:
        paved(w, x, y, t, long, wide, prints)
    # Two yards of switchgear behind wire.
    for x0, y0 in ((-6, -134), (-126, 18)):
        fenced(w, x0, x0 + 40, y0, y0 + 26, prints)
        for i in range(3):
            for j in range(2):
                leave(w, "transformer", x0 + 8 + i * 12.5, y0 + 7 + j * 12, 90 * j, prints, "sage")
    ditch(w, ((-30, -74), (20, -96), (70, -100), (120, -128)), prints)
    ditch(w, ((-72, -72), (-100, -40), (-104, 16)), prints)
    ditch(w, ((-50, -88), (-50, -140), (-10, -170)), prints)
    for x, y, size in ((-20, -108, 19), (48, -84, 11), (-88, -58, 14), (-60, 20, 12), (64, -144, 16), (-140, -10, 18)):
        oil(w, x, y, size, prints)
    for way in (((-200, -90), (-100, -130), (-20, -90), (40, -55)), ((-130, -180), (-60, -110), (-110, -40), (-70, 10))):
        ruts(w, way, prints, "print", 1.4, 3.2, 0.58)
    row(w, "hall", 36, 10, 0, 4, 35, prints, "mark_yellow")
    row(w, "hall", 36, -8, 180, 4, 35, prints, "old_teal")
    row(w, "stack_pipe", 36, 27, 0, 4, 22, prints, "bone")
    w.put("stack_pipe", move(112, 34, 1.6) @ turn(28) @ turn(90, "Y"), "bone")
    row(w, "cooler", 20, 60, 0, 7, 16, prints, kicked=True)
    row(w, "cooler", 20, 72, 0, 7, 16, prints)
    for y in (-40, -30):
        row(w, "transformer", 36, y, 0, 9, 13, prints, "sage", kicked=True)
    for x, y, t, way in ((70, -51, 20, 1), (-8, -20, 100, -1), (84, -21, 70, 1)):  # and tipped over
        w.put("transformer", move(x, y, 1.5) @ turn(t) @ turn(90 * way, "X"), "sage")
    row(w, "tank", 128, -76, 90, 2, 25, prints, "bone")
    row(w, "cabin", -36, 40, 90, 3, 8, prints)
    lines = ((-20, -62, 12), (28, -78, 8), (76, -96, 8), (122, -120, 22), (160, -152, 30))
    for x, y, t in lines:
        leave(w, "pylon", x, y, t, prints, "bone")
    wires(w, lines)
    for x, y, t in ((-48, -40, 30), (-150, -40, 110), (-186, -20, 20)):  # torn down with him
        w.put("pylon", move(x, y, 1.6) @ turn(t) @ turn(84, "Y"), "bone")
    row(w, "house", -60, 150, 12, 5, 17, prints)
    row(w, "cottage", -66, 172, 192, 5, 17, prints)
    row(w, "garden", -56, 134, 12, 4, 17, prints)
    parked(w, ((-30, 14, 90), (-24, -14, 80), (100, 50, 0), (60, 100, 10), (-56, 161, 12), (-30, 166, 12), (150, -60, 90)), prints)
    halls = [i for i, (name, frame, _) in enumerate(w.props) if name == "hall" and abs(frame.to_3x3()[2][0]) < 0.01]
    if halls:  # the one at the end of the southern row is torn open toward the open ground
        k = min(halls, key=lambda i: w.props[i][1].translation.y * 4 + w.props[i][1].translation.x)
        w.props[k] = ("hall_torn", w.base @ move(*(w.base.inverted() @ w.props[k][1].translation).to_2d()), w.props[k][2])
    for x, y, t in ((-64, -48, 20), (58, -62, 140)):
        leave(w, "flood_mast", x, y, t, prints)
    patchy(w, prints, sand=0.25, soot=0.15)
    floor_marks(w, prints)
    for x, y in ((0, -58), (-110, 30), (30, 130), (110, -40)):
        w.spot(x, y, 2)
    return w


def tank_farm():
    """An oil depot. A mech stamped on its tanks as on empty cans."""
    w = Wreck("TankFarm", 5)
    cliff(w, "Arch", -189, 81, 64, 0.95)
    cliff(w, "Wall", -70, -206, -16, 0.8)
    cliff(w, "Stack", 123, -26, 48, 0.9)
    cliff(w, "Fin", 138, -118, 40)
    cliff(w, "Stack", -164, -104, 0, 1.25)
    cliff(w, "Stack", -128, -146, 50, 0.9, 0.7)
    cliff(w, "Wall", -36, 192, 8, 1.05)
    cliff(w, "Stack", 196, 78, 20, 1.0)
    dead_mech(w, "sage", "bone", 96, 146, 230, 84, "sits", -1)
    prints = [(-62, 8, 20, 27), (-4, 36, 28, 27), (52, 58, 24, 27), (-124, -12, 16, 27)] + steps(-40, -176, 62, 5, 26, 11)
    prints += walked(w, 72, -134, 104, 5) + walked(w, 170, -66, 166, 5)
    yards = ((-18, 10, 0, 250, 6), (-18, 66, 0, 250, 6), (-148, 38, 90, 60, 6))
    for x, y, t, long, wide in yards:
        paved(w, x, y, t, long, wide, prints, paint="old_paving")
    rims(w, prints)
    walls_ = [(a, b, c, d) for a, b in ((-138, -51), (-49, 38), (40, 100)) for c, d in ((-28, 4), (15, 62))]
    for x0, x1, y0, y1 in walls_:
        bund(w, x0, x1, y0, y1, prints)
    # Slabs: the floors inside the walls that still have them, and the aprons where trucks loaded.
    slabs = (
        (-94, -12, 0, 82, 29),
        (-6, 38, 0, 84, 44),
        (70, -12, 0, 56, 29),
        (-108, -92, 8, 70, 40),
        (-38, -124, -6, 80, 36),
        (48, -128, 4, 60, 44),
        (-10, -92, 0, 130, 22),
        (112, -46, 70, 56, 36),
        (-130, -44, 30, 48, 32),
        (-70, 90, 3, 90, 24),
        (50, 84, -5, 70, 30),
    )
    for x, y, t, long, wide in slabs:
        paved(w, x, y, t, long, wide, prints, paint="old_paving")
    crusted(w, slabs, "stain", prints, seed=51)
    for x, y, size in ((-58, -112, 19), (-4, -84, 12), (46, -86, 15), (-96, -56, 14), (-22, -30, 11), (104, 30, 17)):
        oil(w, x, y, size, prints)
    for way in (
        ((-170, -130), (-90, -150), (-40, -100), (-12, -95)),
        ((-200, -74), (-100, -70), (-30, -130), (30, -96)),
        ((150, -110), (80, -148), (40, -110), (26, -94)),
        ((-40, -97), (20, -140), (70, -70), (135, -60)),
    ):
        ruts(w, way, prints, "print", 1.4, 3.2, 0.58)
    for i in range(8):
        for j in range(3):
            x, y = -122 + i * 29, -12 + j * 27 + (6 if j == 1 else 0) + (6 if j == 2 else 0)
            hit = under(prints, x, y, 5)
            paint = w.random.choice(("bone", "chalk", "red", "teal"))
            size = w.random.uniform(0.85, 1.12)
            if not hit and w.random.random() < 0.2:  # one that a mech kicked over
                w.put(
                    "tank", move(x, y, 7.4) @ turn(w.random.uniform(0, 360)) @ turn(90, "Y") @ Matrix.Scale(0.84, 4) @ move(0, 0, -4), paint
                )
                mound(w, "stain", x, y, w.random.uniform(0, 180), 24, 17, 1.6)
            elif hit:
                leave(w, "tank", x, y, w.random.uniform(0, 360), prints, paint)
            elif not blocked(w, x, y):
                w.put("tank", move(x + w.random.uniform(-1.5, 1.5), y) @ turn(w.random.uniform(0, 360)) @ Matrix.Scale(size, 4), paint)
            if not hit and w.random.random() < 0.2:
                leave(w, "sedan", x + 13, y + 12, 40, prints)
    # Of those that still stand, two lost their roofs into themselves and two were ripped open.
    standing_ = [
        i
        for i, (name, frame, _) in enumerate(w.props)
        if name == "tank" and frame.to_3x3()[2][2] > 1.1 * abs(frame.to_3x3()[2][0]) and frame.translation.y < 30
    ]
    for k, name in zip(standing_[1::2], ("tank_sunk", "tank_torn", "tank_sunk", "tank_torn")):
        frame, paint = w.props[k][1:]
        if name == "tank_torn":
            flat_ = frame.to_3x3().to_scale()[0]
            frame = Matrix.Translation(frame.translation) @ turn(204) @ Matrix.Scale(flat_, 4)
        w.props[k] = (name, frame, paint)
    row(w, "pipes", -60, -138, -5, 8, 12.1, prints, "sage")
    row(w, "pipes", 108, -20, 90, 3, 12.1, prints, "ochre")
    for x, y, t in ((-142, -34, 40), (44, -112, 100), (108, 58, 200)):
        leave(w, "flood_mast", x, y, t, prints)
    row(w, "ball", 0, -46, 0, 6, 19, prints, "bone", kicked=True, sizes=(0.8, 1.2))
    row(w, "tall_tank", -14, -72, 0, 8, 12, prints, "ochre", kicked=True, sizes=(0.8, 1.25))
    row(w, "pipes", 0, -58, 0, 12, 12.1, prints, "sage")
    row(w, "pipes", -160, 38, 90, 6, 12.1, prints, "sage")
    row(w, "truck", 20, -92, 0, 9, 7, prints, None, 90, kicked=True)
    row(w, "hall", 60, -170, 0, 2, 40, prints)
    row(w, "tankcar", -30, 112, 4, 9, 16.6, prints)
    rails(w, ((-150, 103.5), (90, 120.5)), prints)
    parked(w, ((-90, 20, 0), (30, 9, 0), (96, 12, 180), (-150, 60, 90), (-60, 66, 0), (20, 68, 180)), prints)
    for i in range(6):
        leave(w, "street_lamp", -120 + i * 44, 15, 90, prints)
    floor_marks(
        w, prints, yards=yards, roads=(((-180, -40), (-90, -30), (-40, -110), (50, -92)), ((-60, 66), (20, 90), (90, 40), (170, 30)))
    )
    for x, y in ((-10, -110), (120, 20), (-110, 130), (-190, 0)):
        w.spot(x, y, 2)
    return w


# The hills of the scrapyard: where their cars begin, and how long, high and deep they are. Each stands there three times, turned
# another way, because nine of their own took 2.5 million triangles, and every player's device has to load them.
HILLS = {"CarHillLow": (61, 94, 48, 22), "CarHillWide": (62, 94, 53, 24), "CarHillHigh": (63, 92, 71, 33)}


@functools.cache
def car_hill(name):
    """One hill of pressed cars around its own middle."""
    seed, long, high, deep = HILLS[name]
    w = Wreck(name, seed)
    car_wall(w, 0, 0, 0, long, high, deep)
    return seen(w)


def hill(w, name, x, y, turned):
    """Stands a hill here. Its solid boxes are the place's own, like those of anything else in it."""
    at = move(*(w.base @ move(x, y)).translation) @ turn(turned)
    w.hills.append((name, at))
    w.solid += [{**box, "frame": at @ box["frame"]} for box in car_hill(name).solid]


def hill_meshes(wreck):
    """The meshes of the hills of a place where they stand: their look, places, faces, uvs and which faces are round."""
    for name, at in wreck.hills:
        for look, (places, faces, *more) in car_hill(name).meshes.items():
            yield look, [at @ Vector(p) for p in places], faces, *more


def whole(wreck):
    """A place with its hills as meshes of its own, for whoever has to see all of it at once."""
    for look, places, faces, uvs, round_ in hill_meshes(wreck):
        mine = wreck.meshes.setdefault(look, ([], [], [], []))
        first = len(mine[0])
        for kept, new in zip(mine, (places, [tuple(first + i for i in face) for face in faces], uvs, round_)):
            kept.extend(new)
    wreck.hills = []
    return wreck


def crushed_cars():
    """A scrapyard: hills of pressed cars, higher than a mech. Every piece of them is a car that a foot covers."""
    w = Wreck("CrushedCars", 6)
    cliff(w, "Stack", -180, -92, 20, 0.8)
    cliff(w, "Butte", 6, 172, 8, 0.96)
    cliff(w, "Wall", 196, -8, 86)
    prints = steps(-150, -60, 12, 5, 60, 27)
    for _ in range(2292):  # what the clods of the old footprints drew, so that the hills stay as they were
        w.random.random()
    for name, x, y, t in (
        ("CarHillLow", -124, -138, 20),
        ("CarHillLow", 8, -176, 172),
        ("CarHillWide", 138, -122, 40),
        ("CarHillWide", -200, 18, 262),
        ("CarHillHigh", -74, -4, 60),
        ("CarHillHigh", 62, -84, 150),
        ("CarHillHigh", -104, 128, -30),
        ("CarHillLow", 28, 56, 8),
        ("CarHillWide", 128, 112, 144),
    ):
        hill(w, name, x, y, t)
    for name, x, y, t in (
        ("digger", -58, -84, 200),
        ("digger", 92, 20, 140),
        ("digger", -20, 98, -60),
        ("dumper", -40, -94, 30),
        ("dumper", 108, 32, 100),
        ("dumper", 60, 90, 10),
    ):
        leave(w, name, x, y, t, prints, "ochre")
    row(w, "hall", -30, -120, 14, 2, 38, prints, "mark_violet")
    row(w, "cabin", -20, 22, -20, 2, 8, prints)
    for _ in range(46):
        a, r = w.random.uniform(0, 6.28), w.random.uniform(30, 215)
        leave(w, w.random.choice(("sedan", "sedan", "van", "bus")), math.cos(a) * r, math.sin(a) * r, w.random.uniform(0, 360), prints)
    for x, y in ((0, 20), (-130, -70), (130, -40), (70, 160)):
        w.spot(x, y, 2)
    rims(w, prints)  # last, or the shape of a foot changes which cars the hills are made of
    return w


# How high one row of sawn blocks is, in meters.
COURSE = 3.25


# The layers of one step from its foot up: the share of its height and the gray of its stone.
LAYERS = ((0.34, "stone_low"), (0.2, "stone_top"), (0.46, "stone"))
# Where the holes and breaks of a step end, as shares of its height: where one layer meets the next, and in the middle of the top one.
STOPS = (0.34, 0.54, 0.72)


def stone_row(w, outline, low, high):
    """One cut step of stone over an `outline` that runs counterclockwise, in layers of gray, with a broken upper edge and a top.
    Each of its points has the point of the top that belongs to it, half a meter or more further in, and how far its edge broke
    off. A hole or a break that ends partway down also has the point of the whole wall below it, and the share of the height (one of
    STOPS) at which it ends."""
    count = len(outline)

    def course(z):
        """The outline at a height."""
        share = (z - low) / (high - low) + 0.001
        return [Vector((*(p if not whole or share >= whole[1] else whole[0]), z)) for p, _, _, *whole in outline]

    feet = low
    # The top layer has two rows, so a hole can also end in its middle.
    rows = [*LAYERS[:-1], (STOPS[-1] - STOPS[-2], LAYERS[-1][1])]
    for share, paint in rows:
        up = feet + (high - low) * share
        w.flat(paint, course(feet) + course(up), [(i, (i + 1) % count, count + (i + 1) % count, count + i) for i in range(count)])
        feet = up
    points = course(feet)
    points += [Vector((*p, max(feet + 0.3, high - 0.45 - broke))) for p, _, broke, *_ in outline]
    points += [Vector((*inner, high)) for _, inner, *_ in outline]
    faces = [(i, (i + 1) % count, count + (i + 1) % count, count + i) for i in range(count)]
    faces += [(count + i, count + (i + 1) % count, 2 * count + (i + 1) % count, 2 * count + i) for i in range(count)]
    w.flat(LAYERS[-1][1], points, faces)
    # It has the gray of the walls (STONES in wrecks.luau): the sun already makes it paler than they are.
    w.flat("stone", points[2 * count :], [tuple(range(count))])


def crack(w, dice, p, way, out, high, low):
    """A crack that runs down a wall from its edge, in a zigzag that gets thinner. `p` is on the face, `way` runs along it."""
    left, right = [], []
    for k in range(6):
        t = k / 5
        at = p + way * (dice.uniform(-0.9, 0.9) + 1.6 * t) + out * 0.1
        wide = 0.2 * (1 - t) + 0.04
        z = high - (high - low) * t * 0.85
        left.append(Vector((at.x - way.x * wide, at.y - way.y * wide, z)))
        right.append(Vector((at.x + way.x * wide, at.y + way.y * wide, z)))
    for k in range(5):
        four = [left[k], left[k + 1], right[k + 1], right[k]]
        w.flat("dark", four, [(0, 1, 2, 3), (3, 2, 1, 0)])


def sawn(w, x0, x1, y0, y1, rows, open_="s", ends=""):
    """Stone between these four lines, `rows` courses high, cut in large steps of about four courses. Each stands back from the
    one below it on the `open_` sides (n, e, s, w), where the saw came down. Those sides show the upright half holes that the
    drills left, 4 to 14 studs of the game apart and none as long as the next, or they look like a bar code. Pieces broke out of the
    upper edge and left ledges, and there is a crack here and there. The sun bleached
    what faces up, and the lowest layer is still damp. `ends` are the other sides that a pilot sees: they stay in line, but show the
    same work of the drills."""
    w.block((x1 - x0, y1 - y0, rows * COURSE), move((x0 + x1) / 2, (y0 + y1) / 2, rows * COURSE / 2))
    # Corners and ends have dice of their own, so whatever else the dice of the quarry decide stays where it is.
    pick, own = w.random, random.Random(f"{x0:.1f} {y0:.1f} {rows}")
    steps_ = max(1, round(rows / 4))
    high = rows * COURSE / steps_
    seen = open_ + ends
    for k in range(steps_):
        back = 1.6 * k
        a, b = x0 + back * ("w" in open_), x1 - back * ("e" in open_)
        c, d = y0 + back * ("s" in open_), y1 - back * ("n" in open_)
        corners = [Vector(q) for q in ((a, c), (b, c), (b, d), (a, d))]
        most = min(b - a, d - c) * 0.45
        # How much of the side after each corner and of the side before it broke off there, and how deep the break goes down.
        breaks = []
        for i, side in enumerate("senw"):
            if side in seen and "wsen"[i] in seen and own.random() < 0.75:
                cut = min(own.uniform(1.8, 4.2), most)
                breaks.append((cut, cut * own.uniform(0.7, 1.1), own.uniform(1.0, 4.5)))
            else:
                breaks.append((min(0.35, most),) * 2 + (0.0,))
        outline, cracks = [], []
        for i, side in enumerate("senw"):
            p, q = corners[i], corners[(i + 1) % 4]
            long, way = (q - p).length, (q - p).normalized()
            into = Vector((-way.y, way.x))
            cut, end, gone = breaks[i]
            # Below the break the corner is whole, or it would be one dark board from top to bottom.
            stop = own.choice(STOPS) if gone else 0.0
            near = min(0.35, most)
            outline.append((p + into * end, p + into * end + (way + into) * 0.3, gone * 0.3, p + into * near, stop))
            if gone:  # a broken corner isn't one flat cut
                middle = p + into * end * own.uniform(0.4, 0.6) + way * cut * own.uniform(0.4, 0.6)
                outline.append((middle, middle + (way + into) * own.uniform(0.4, 1.0), gone, p + (way + into) * 0.12, stop))
            outline.append((p + way * cut, p + way * cut + into * 0.45, gone * 0.15, p + way * near, stop))
            if side not in seen:
                continue
            dice, first, last = pick if side in open_ else own, cut + 0.6, long - breaks[(i + 1) % 4][1] - 0.6
            at, bite = 0.35 + dice.uniform(0.8, 1.6), 0.35 + dice.uniform(3.0, 9.0)
            hole = 0.0  # where the next one may be
            while at < long - 2.35:
                if at >= bite:  # a piece broke out of the edge, 5 to 15 studs of the game
                    wide, broke = dice.uniform(3.0, 6.0), dice.uniform(2.0, 5.0)
                    deep = min(broke * 0.6, most * 0.5)
                    shares = ((0.0, 0.0), (0.2, 1.0), (0.6, dice.uniform(0.4, 0.9)), (0.95, 0.0))
                    if first < at and at + wide < last:
                        stop = own.choice(STOPS)
                        for share, much in shares:
                            here = p + way * (at + wide * share)
                            back_ = here + into * deep * much * 0.55
                            outline.append((back_, here + into * (0.45 + deep * much), broke * much, here, stop))
                    at += wide + 0.5
                    bite = at + dice.uniform(5.0, 13.0)
                    continue
                # One half hole: it throws the upright line of shade that says stone was sawn here.
                if at >= hole and first < at - 0.5 and at + 0.5 < last:
                    # Its back is broad and catches the light, so only its sides are dark. One of three broke off high up.
                    stop = STOPS[-1] if own.random() < 0.34 else own.choice((0.0, 0.0, *STOPS))
                    deep_ = own.uniform(0.4, 0.7)
                    for off, deep in ((-0.5, 0.0), (-0.24, deep_), (0.24, deep_), (0.5, 0.0)):
                        here = p + way * (at + off)
                        outline.append((here + into * deep, here + into * (deep + 0.45), 0.0, here, stop))
                    hole = at + own.uniform(0.8, 4.6)
                at += dice.uniform(1.45, 1.9)
            for _ in range(int(long // 28) + (dice.random() < 0.3)):
                cracks.append((dice, p + way * dice.uniform(2.35, max(2.45, long - 3.35)), way, -into))
        stone_row(w, outline, k * high, (k + 1) * high)
        for dice, at, way, out in cracks:
            crack(w, dice, at.to_3d(), way.to_3d(), out.to_3d(), (k + 1) * high - 0.5, k * high)


def scree(w, x, y, turned, long, out, z=0.0):
    """What crumbled off a step: a slope of rubble along its foot, which lies along X with the step at +Y."""
    here = move(x, y, z) @ turn(turned)
    # Low, and the blocks on it large, or it is a smooth grey cone.
    mound(w, "stone", x, y, turned, long, out * 2.2, out * 0.3, z)
    # Blocks 5 to 10 studs of the game high, against the wall. They have dice of their own, as the ends of the steps do.
    kept, w.random = w.random, random.Random(f"{x:.1f} {y:.1f}")
    for _ in range(max(2, round(long * 0.16))):
        size = w.random.uniform(1.9, 3.4)
        p = Vector((w.random.uniform(-0.48, 0.48) * long, -w.random.uniform(0.4, 0.5 * out), out * 0.16 + size * 0.2))
        chip(w, here @ Matrix.Translation(p), size, w.random.choice(("stone", "stone_top", "stone_low")))
    w.random = kept
    for _ in range(round(long * 0.7)):
        size, far = w.random.uniform(0.5, 1.3) * w.random.choice((1, 1, 1.9)), w.random.random()
        p = Vector((w.random.uniform(-0.5, 0.5) * long * (1 - far * 0.3), -far * out * 1.5, out * 0.4 * max(0, 1 - far) + size * 0.25))
        chip(w, here @ Matrix.Translation(p), size)


def chip(w, frame, size, paint="stone"):
    """A broken piece of stone, longer than wide."""
    lies = turn(w.random.uniform(0, 180)) @ turn(w.random.uniform(-28, 28), "X") @ turn(w.random.uniform(-28, 28), "Y")
    narrow = (w.random.uniform(0.5, 0.9), w.random.uniform(0.5, 0.9))
    w.box(paint, "calm", (size * 1.6, size * 1.1, size), frame @ lies, narrow, (size * w.random.uniform(-0.2, 0.2), 0), bare="b")


def ramp(w, x, y, turned, long, wide, high):
    """A road of earth that people heaped up: from the ground at (x, y) up to `high`, `long` meters further on."""
    here, points = move(x, y) @ turn(turned), []
    for i in range(9):
        t = i / 8
        up, half = high * t, wide / 2 * (1 + 0.1 * math.sin(i * 2.1))
        foot = half + up * 1.1 + 0.8
        points += [here @ Vector((t * long, *q)) for q in ((-foot, -0.3), (-half, up), (half, up + 0.1), (foot, -0.3))]
    faces = [(4 * i + k, 4 * i + k + 4, 4 * i + k + 5, 4 * i + k + 1) for i in range(8) for k in range(3)]
    w.flat("sand", points, faces)
    w.block((math.hypot(long, high), wide, 1), here @ move(long / 2, 0, high / 2 - 0.5) @ turn(-math.degrees(math.atan2(high, long)), "Y"))


def bench(w, start, end, back, lips, rows, open_):
    """A step of a quarry, sawn off with a flat top and straight lips. It runs along one axis from `start` to `end`, and from the
    line `back` out to each of its `lips` in turn. `open_` is the side it faces. Here and there, blocks are gone from its lip."""
    wide = (end - start) / len(lips)
    side = 1 if open_ in "ne" else -1
    foot = (rows - 4) * COURSE  # each step stands on the one below it

    first, last = "we" if open_ in "ns" else "sn"

    def piece(p, q, low, high, count):
        # An end shows where the step beside it doesn't reach as far, or where its own lip is gone.
        i = min(len(lips) - 1, int(((p + q) / 2 - start) / wide))
        p0, q0, far = start + i * wide, start + (i + 1) * wide, max(low * side, high * side)
        ends = ""
        if p > p0 + 0.01 or i == 0 or lips[i - 1] * side < far - 1:
            ends += first
        if q < q0 - 0.01 or i == len(lips) - 1 or lips[i + 1] * side < far - 1:
            ends += last
        low, high = sorted((low, high))
        sawn(w, *((p, q, low, high) if open_ in "ns" else (low, high, p, q)), count, open_, ends)

    for i, lip in enumerate(lips):
        p, q = start + i * wide, start + (i + 1) * wide
        taken, deep = w.random.uniform(8, wide * 0.55), w.random.uniform(6, 10)
        left = w.random.random() < 0.5
        m = p + taken if left else q - taken
        piece(p, q, back, lip - side * deep, rows)
        piece(*((m, q) if left else (p, m)), lip - side * deep, lip, rows)
        fewer = rows - w.random.choice((1, 1, 2, 3))
        half = lip - side * deep * 0.5
        piece(*((p, m) if left else (m, q)), lip - side * deep, half, fewer)
        if fewer > 1:
            piece(*((p, m) if left else (m, q)), half, lip, fewer - 1)
        for a, b in ((p, m), (m, q)):  # rubble lies along about 6 of 10 parts of its foot
            if abs(b - a) > 3:
                long, at = (b - a) * w.random.uniform(0.55, 0.7), (a + b) / 2
                x, y = (at, lip + side * 0.2) if open_ in "ns" else (lip + side * 0.2, at)
                scree(w, x, y, {"s": 0, "n": 180, "e": 90, "w": 270}[open_], long, w.random.uniform(5.5, 8), foot)


def blocks(w, x, y, turned, count, rows, z=0.0, prints=()):
    """Cut stone that waits for a truck, in three sizes. The loaders put each down a little turned, and now and then one fell
    over."""
    sizes = ((5.6, 3.2, 2.4), (4.4, 2.8, 2.9), (6.6, 3.0, 2.0))
    for i in range(count):
        for j in range(rows):
            up = 0.0
            for k in range(w.random.choice((1, 1, 2))):
                size = w.random.choice(sizes)
                p = move(x, y) @ turn(turned) @ move((i - (count - 1) / 2) * 8.2 + w.random.uniform(-0.8, 0.8), j * 6.4, z + up)
                if under(prints, p.translation.x, p.translation.y):
                    continue
                bend = w.random.choice((-1, 1)) * w.random.uniform(5, 25 if k == 0 else 12)
                if k == 0 and w.random.random() < 0.12:
                    p = p @ turn(bend * 2) @ move(0, 0, size[1] * 0.62) @ turn(68, "X")
                    w.box("stone", "calm", size, p, cut=0.3)
                    break
                w.box("stone", "calm", size, p @ turn(bend) @ move(0, 0, size[2] / 2 - 0.05), cut=0.3)
                up += size[2] - 0.05


def quarry():
    """A quarry of building stone: two steps sawn straight into the foot of the weathered rock, pale where the cut is fresh, with
    diggers and dumpers that look like toys on them."""
    w = Wreck("Quarry", 7)
    cliff(w, "Arch", 34, -205, 4, 0.95)
    cliff(w, "Stack", -41, -78, 9, 0.8)
    cliff(w, "Butte", -40, 168, 12, 1.02)
    cliff(w, "Fin", 146, 96, -62, 0.92)
    cliff(w, "Wall", -168, 44, 70, 1.1)
    cliff(w, "Stack", 176, -106, 0, 0.95)
    low, high = 4 * COURSE, 8 * COURSE
    # Both steps run around the pit in a horseshoe. The saw only cuts straight, so all their lips are square to each other.
    bench(w, -130, 116, 122, (78, 88, 74, 84, 80, 90, 76), 8, "s")
    bench(w, -126, 114, 92, (46, 58, 40, 52, 44, 60), 4, "s")
    bench(w, -44, 78, -148, (-120, -112, -122, -114), 8, "e")
    bench(w, -58, 46, -124, (-94, -82, -90, -78), 4, "e")
    bench(w, 2, 76, 136, (108, 98, 104), 8, "w")
    bench(w, -14, 60, 112, (80, 70, 84), 4, "w")
    dead_mech(w, "ochre", "bone", -160, -120, 40, 72, "sits", 1)
    prints = steps(-60, -214, 74, 5, 58, 26) + steps(196, -40, 170, 6, 26, 11) + walked(w, -70, -150, 20, 7)
    rims(w, prints)
    # On the steps.
    for name, x, y, z, t in (
        ("digger", -72, 70, low, 80),
        ("dumper", -58, 65, low, 10),
        ("digger", 20, 58.5, low, 100),
        ("dumper", 44, 51, low, 190),
        ("digger", -70, 105, high, 70),
        ("dumper", -44, 84, high, 170),
        ("digger", 94, 20, low, 30),
        ("digger", -104, -20, low, 80),
    ):
        w.put(name, move(x, y, z) @ turn(t), "ochre")
    # Where the lip broke, its pieces lie below. Trucks get to the first step on earth.
    for x, y, t, long, wide, high_ in (
        (-100, 36, 0, 26, 12, 5),
        (-20, 30, 8, 22, 11, 4.5),
        (62, 34, -6, 24, 12, 5),
        (-86, -52, 90, 24, 11, 4.5),
        (92, 74, 90, 20, 10, 4),
    ):
        rubble(w, x, y, t, long, wide, high_, 26, ground="stone_low")
    ramp(w, 8, 12, 90, 40, 9, low)
    blocks(w, -14, 64, 0, 4, 1, low)
    blocks(w, 6, 98, 0, 4, 1, high)
    for x, y, t in ((-34, 20, 60), (24, 8, 150), (-62, -24, 20), (20, -30, 200), (96, -30, 60), (90, -90, 10)):
        leave(w, "digger", x, y, t, prints, "ochre")
        leave(w, "dumper", x + 12, y - 6, t + 70, prints, "ochre")
    row(w, "dumper", 0, -124, 0, 9, 9, prints, "ochre", 90, kicked=True)
    # Water for the saws: from the pump at the edge of the pit to the foot of the step.
    w.put("pump", move(52, -74) @ turn(90), "ochre")
    row(w, "pipes", 53, -13.6, 90, 9, 12.1, prints, "bone")
    row(w, "silo", 104, -146, 0, 5, 7, prints, "mark_white", sizes=(0.85, 1.15))
    row(w, "hall", 30, -168, -8, 3, 40, prints)
    row(w, "cabin", -84, -80, 90, 3, 8, prints)
    leave(w, "mast_crane", -10, 0, 200, prints, "ochre")
    leave(w, "mast_crane", 130, -10, 130, prints, "ochre")
    blocks(w, -13, -104, 0, 7, 3, 0, prints)
    parked(w, ((60, -104, 20), (76, -108, 200), (-20, -140, 0), (20, -142, 180), (120, -130, 90)), prints)
    patchy(w, prints, sand=0.25, soot=0.06)
    floor_marks(
        w,
        prints,
        roads=(
            ((-130, -150), (-60, -90), (-40, -20), (-10, 8)),
            ((60, -110), (20, -60), (50, -30), (90, 20)),
            ((-110, 10), (-50, -10), (30, 0), (76, -96)),
        ),
    )
    for x, y in ((0, -10), (60, -124), (-140, -40), (140, -60)):
        w.spot(x, y, 2)
    return w


def building_site():
    """One large building that nobody finished: its bare frames stand in an L around a slab, and in the corner between them
    hangs the crane that a mech bent."""
    w = Wreck("BuildingSite", 8)
    cliff(w, "Arch", 47, -154, 153, 0.95)
    cliff(w, "Wall", -193, -76, 119, 0.85)
    cliff(w, "Stack", -14, 209, 128)
    cliff(w, "Stack", 125, 39, 128, 0.8)
    cliff(w, "Fin", -138, 118, 40)
    cliff(w, "Wall", 150, 140, -38, 1.05)
    cliff(w, "Wall", -72, -190, -18)
    cliff(w, "Stack", 202, -72, 0, 0.95)
    dead_mech(w, "blue", "bone", 92, -70, 150, 96, "sits", 1)
    prints = steps(-214, -96, 24, 6, 60, 27) + walked(w, 30, -120, 98, 6)
    slab = (-14, -18, 0, 104, 78)
    paved(w, *slab, prints, 13)
    rims(w, prints, (slab,))
    drifted(w, (slab,), prints)
    # The two arms, each two houses deep, and the bare foundations at their ends, where the next ones would stand. One break
    # runs through the end of the long arm: what a foot hit lies in a heap, and the bays beside it are torn or sagging.
    bays = [(-100 + i * 16.1, y, 180 * (i % 2)) for i in range(9) for y in (42, 53.2)]
    bays += [(x, 28 - i * 16.1, 90) for i in range(5) for x in (-102.4, -91.2)]
    ends = {(8, 0): "frame_house_down", (8, 1): "frame_house_torn", (7, 0): "frame_house_torn", (7, 1): "frame_house_sag"}
    ends.update({(6, 0): "frame_house_sag", (3, 0): "frame_house_torn"})
    for n, (x, y, t) in enumerate(bays):
        key = ((n // 2), n % 2) if n < 18 else None
        name = ends.get(key)
        if under(prints, x, y, 4.0):
            name = "frame_house_down"
        elif name is None and n in (23, 26):
            name = "frame_house_torn" if n == 23 else "frame_house_sag"
        broken = name is not None
        name = name or ("frame_house2" if n % 3 == 1 else "frame_house")
        here = move(x, y) @ turn(t)
        w.put(name, here, None)
        if broken:  # what fell out of it, on the side that looks at the yard
            p = here @ Vector((w.random.uniform(-4, 4), -7.5, 0))
            rubble(w, p.x, p.y, t + w.random.uniform(-12, 12), 14, 8, w.random.uniform(2.4, 4.2), 16, "paving", "clod")
    for name, x, y, t in (
        ("site_scaffold", -83.9, 42, 0),
        ("site_net", -35.7, 42, 0),
        ("site_scaffold", -35.7, 53.2, 180),
        ("site_net", -102.4, -4.2, 270),
        ("site_net", -67.8, 53.2, 180),
    ):
        w.put(name, move(x, y) @ turn(t), "ochre")
    for x, y, t in ((46, 47.6, 0), (62, 47.6, 0), (-96.8, -53, 90)):
        w.box("paving", "concrete", (15, 21, 0.9), move(x, y, 0.5) @ turn(t), bare="b")
        for i in (-6.4, -2, 2, 6.4):
            for j in (-9, -3, 3, 9):
                w.box("paving", "concrete", (0.6, 0.6, 2.2), move(x, y, 2) @ turn(t) @ move(i, j), bare="b")
    w.put("mast_crane", move(-68, 22) @ turn(-42) @ turn(64, "Y") @ Matrix.Scale(1.4, 4), "ochre")
    leave(w, "mast_crane", 20, 22, 200, prints, "ochre")
    leave(w, "mast_crane", -116, -20, 80, prints, "ochre")
    row(w, "cabin", 70, 6, 90, 4, 8, prints, "mark_pink")
    row(w, "cabin", -60, -86, 6, 3, 8, prints, "mark_pink")
    for x, y, t in ((60, -10, 200), (-90, 88, 120), (-40, -100, 80), (90, 84, 30)):
        leave(w, "digger", x, y, t, prints, "ochre")
        leave(w, "dumper", x + 14, y + 4, t + 90, prints, "ochre")
    for i in range(5):  # pipes and steel that were delivered
        for k in range(4 - i % 2):
            w.box(w.random.choice(("ochre", "slate", "bone")), "steel", (11, 1.2, 1.1), move(-10 + i * 14, -116 + k * 1.5, 0.6) @ turn(3))
    parked(w, ((10, -30, 100), (24, -34, 80), (-30, -72, 0), (0, -74, 180), (30, 110, 90), (60, 100, 200)), prints)
    row(w, "house", 60, 190, -6, 5, 17, prints)
    for x, y in ((0, -80), (-190, 20), (80, 100), (20, 150)):
        w.spot(x, y, 2)
    return w


def refinery():
    """A refinery: its towers and ovens reach a mech to the hip."""
    w = Wreck("Refinery", 9)
    cliff(w, "Arch", -15, -167, 59, 0.95)
    cliff(w, "Wall", -132, 47, 71, 0.85)
    cliff(w, "Stack", 56, 196, 66)
    cliff(w, "Butte", -130, -130, -45)
    cliff(w, "Stack", 172, 94, 0, 1.3)
    cliff(w, "Stack", 134, 132, 60, 1.0)
    cliff(w, "Stack", 196, 38, 30, 0.8)
    cliff(w, "Wall", -96, 184, 14, 1.05)
    cliff(w, "Wall", 116, -174, 32)
    dead_mech(w, "teal", "slate", 188, -78, 190, 66, "sits", 1)
    prints = steps(-216, 70, -14, 6, 62, 27) + walked(w, 74, -130, 108, 7)
    yards = ((-10, 6, 0, 230, 130),)
    for x, y, t, long, wide in yards:
        paved(w, x, y, t, long, wide, prints, 11)
    rims(w, prints, yards)
    drifted(w, yards, prints)
    row(w, "oven", -10, 56, 0, 9, 13, prints, "red", 90)
    row(w, "column", 0, 32, 0, 11, 9, prints, "bone")
    row(w, "pipes", -10, 22, 0, 18, 12.1, prints, "ochre")
    row(w, "stack_pipe", 20, 10, 0, 5, 20, prints, "bone")
    row(w, "column", 40, -6, 0, 9, 9, prints, "sage")
    row(w, "pipes", -10, -18, 0, 18, 12.1, prints, "teal")
    row(w, "ball", -68, -40, 0, 4, 18, prints, "bone", kicked=True, sizes=(0.85, 1.15))
    row(w, "tank", 40, -44, 0, 5, 24, prints, "ochre", kicked=True, sizes=(0.8, 1.2))
    row(w, "cooler", -80, 4, 90, 4, 16, prints)
    row(w, "tall_tank", 114, 10, 90, 5, 12, prints, "ochre", sizes=(0.8, 1.2))
    w.put("column", move(-44, -70, 2.4) @ turn(200) @ turn(88, "Y"), "bone")
    w.put("stack_pipe", move(-16, -66, 1.4) @ turn(-14) @ turn(90, "Y"), "bone")
    rails(w, ((-130, 92), (150, 78)), prints)
    train(w, [("engine", 110, 80, 177)] + [("tankcar", 91 - i * 16.7, 81 + i * 0.84, 177) for i in range(11)], prints)
    row(w, "hall", -10, -96, 4, 3, 40, prints)
    row(w, "truck", 70, -78, 0, 7, 7, prints, None, 90, kicked=True)
    row(w, "flats", 20, 130, -4, 4, 32, prints)
    parked(w, ((-60, 110, 0), (0, 108, 180), (50, 106, 0), (-40, -78, 20), (100, -100, 60)), prints, ("sedan", "van", "bus"))
    floor_marks(w, prints, yards=((-10, -34, 0, 200, 12), (-10, -82, 0, 200, 12)))
    for x, y in ((-40, 150), (90, -120), (-170, 20), (60, -66)):
        w.spot(x, y, 2)
    return w


def antennas():
    """A field of antennas in rows. A mech walked through it as through a bed of flowers."""
    w = Wreck("Antennas", 12)
    cliff(w, "Wall", -9, -167, 109, 0.85)
    cliff(w, "Stack", -207, -45, 11)
    cliff(w, "Stack", 187, 106, 7, 0.8)
    cliff(w, "Fin", 40, 176, -4)
    cliff(w, "Wall", -176, 92, 58, 1.05)
    cliff(w, "Wall", 182, -36, 84, 1.05)
    cliff(w, "Stack", -150, -138, 0, 1.15)
    cliff(w, "Stack", -110, -170, 40, 0.8, 0.6)
    dead_mech(w, "bone", "teal", 98, -146, 118, 88, "lies", -1, 3)
    prints = steps(-216, 8, -6, 6, 62, 27) + steps(-20, 128, 250, 7, 26, 11)
    rims(w, prints)
    for i in range(9):
        for j in range(6):
            x, y = -124 + i * 29 + (j % 2) * 9, -92 + j * 33
            if math.hypot(x, y) < 205 and not (x > 100 and y > 40):
                leave(w, "dish", x, y, 214, prints, w.random.choice(("bone", "bone", "bone", "teal")))
    for i in range(6):  # the paths between the rows
        paved(w, 0, -75 + i * 33, 0, 240, 5, prints, 6)
    row(w, "hall", 124, 92, 90, 2, 38, prints, "mark_lilac")
    row(w, "cabin", 104, 76, 90, 4, 8, prints)
    row(w, "transformer", 146, 60, 0, 3, 12, prints, "sage")
    masts = ((150, 40, 70), (134, -8, 74), (120, -56, 74))
    for x, y, t in masts:
        leave(w, "pylon", x, y, t, prints, "red")
    wires(w, masts)
    parked(w, ((100, 108, 90), (108, 60, 0), (60, -10, 0), (-40, 24, 180), (10, -42, 0), (-90, -76, 0)), prints, ("van", "sedan", "truck"))
    for x, y in ((0, 6), (-60, -130), (90, 110), (-130, 40)):
        w.spot(x, y, 2)
    return w


def robot_wreck():
    """A graveyard of mechs. The largest was as tall as a mech can get. Beside them the people who take them apart, their cranes
    and their cabins look tiny."""
    w = Wreck("RobotWreck", 13)
    cliff(w, "Wall", -119, -173, 151, 0.85)
    cliff(w, "Stack", -213, -45, 84, 0.8)
    dead_mech(w, "teal", "bone", -104, -52, -35, 125, "kneels", 1)
    dead_mech(w, "sage", "slate", 92, -108, 128, 113, "sits", -1)
    dead_mech(w, "ochre", "slate", 70, 128, 205, 104, "lies", 1, 3)
    dead_mech(w, "blue", "bone", -84, 112, -70, 92, "sits", third="ochre")
    dead_mech(w, "slate", "ochre", 158, 26, 160, 108, "sunk", -1)
    dead_mech(w, "bone", "teal", -178, 44, 20, 72, "kneels", 1, headless=True)
    dead_mech(w, "teal", "slate", 0, -186, 80, 56, "lies", -1, 3)
    dead_mech(w, "orange", "slate", -8, 22, 60, 36, "sits", 1)
    prints = walked(w, -46, -128, 62, 7) + walked(w, 40, 76, 196, 6)
    rims(w, prints)
    scaffold(w, move(126, -66, 0) @ turn(38), 8, 6)
    scaffold(w, move(-60, 84, 0) @ turn(110), 7, 6)
    for x, y, t in ((52, -60, 220), (-40, 70, 140), (112, 74, 60), (-60, -96, 40), (196, -30, 120)):
        leave(w, "mast_crane", x, y, t, prints, "ochre")
    row(w, "cabin", 30, 34, 20, 4, 8, prints)
    row(w, "cabin", 32, 42, 20, 4, 8, prints)
    row(w, "hall", 190, -84, 96, 2, 38, prints, "mark_lime")
    row(w, "hall", -12, 200, 6, 3, 38, prints, "mark_lime")
    row(w, "hall", -190, -90, 70, 2, 38, prints)
    row(w, "box", 20, -40, 30, 5, 13, prints)
    for i, name in enumerate(("cans_high", "box", "cans", "cans_low")):  # as somebody left them, not as one wall
        here = move(26, -52) @ turn(30) @ move((i - 1.5) * 14, (0, 2.6, -1.4, 1.2)[i])
        p = here.translation
        leave(w, name, p.x, p.y, 30 + (3, -9, 184, 7)[i], prints, ("ochre", "teal", "red", "bone")[i])
    for x, y, t in ((14, -14, 40), (-50, -124, 10), (124, 92, 100), (-20, 72, 60), (-140, 0, 70), (50, 70, 10), (-30, 150, 90)):
        leave(w, "digger", x, y, t, prints, "ochre")
        leave(w, "truck", x + 12, y + 7, t + 30, prints)
    parked(
        w, ((40, 20, 30), (52, 24, 40), (-20, -60, 100), (100, -20, 60), (-120, 150, 20), (0, 180, 5), (20, 181, 5), (170, -60, 96)), prints
    )
    floor_marks(
        w,
        prints,
        roads=(
            ((-170, -20), (-70, 10), (-20, -90), (60, -60)),
            ((30, 34), (60, 0), (90, 40), (170, -10)),
            ((-60, 190), (-30, 100), (20, 70), (14, -14)),
        ),
    )
    for x, y in ((40, -10), (-150, -120), (150, 90), (-60, 50)):
        w.spot(x, y, 2)
    return w


def train_wreck():
    """A freight yard. One train lies around a rock like a belt, another is folded up, and a stone bridge lost its middle."""
    w = Wreck("TrainWreck", 14)
    cliff(w, "Arch", -7, -209, 2, 0.95)
    cliff(w, "Wall", -195, 77, 78, 0.85)
    cliff(w, "Stack", 11, -32, 42, 0.75)
    cliff(w, "Butte", -60, 116, 0, 0.94)
    cliff(w, "Stack", 104, 30, 0, 1.0, 1.05)
    cliff(w, "Wall", 164, 150, -48, 1.0)
    cliff(w, "Wall", -178, -88, 116, 1.05)
    dead_mech(w, "orange", "slate", 160, -110, 170, 78, "sits", -1)
    prints = steps(-200, 6, -12, 6, 60, 27) + walked(w, 58, -180, 96, 4)
    yard = ((-10, -64, 0, 280, 8), (0, -150, 0, 150, 10))
    for x, y, t, long, wide in yard:
        paved(w, x, y, t, long, wide, prints)
    rims(w, prints, yard)
    drifted(w, yard, prints)
    kinds = ("tankcar", "opencar", "boxcar", "tankcar", "boxcar", "opencar", "boxcar")
    for k, (y, first, count) in enumerate(((-78, -110, 9), (-86, -70, 11), (-94, -120, 6), (-102, -20, 8), (-110, -96, 10))):
        rails(w, ((-150, y), (134, y)), prints)
        train(
            w, [("engine" if i == count - 1 and k % 2 == 0 else kinds[(i + k) % 7], first + i * 16.7, y, 0) for i in range(count)], prints
        )
    around = list(bow_of(104, 30, 44.5, -150, 96, 11))  # the train that a mech laid around a rock
    train(
        w,
        [
            ("engine" if i == 0 else kinds[i % 7], x, y, t + 5 * math.sin(i * 2.3), *((1.3, 0, 87) if i in (3, 7, 8) else (0, 0, 0)))
            for i, (x, y, t) in enumerate(around)  # three of its wagons fell over
        ],
    )
    for i in range(9):  # folded up as when a toy train hits a wall
        w.put(
            kinds[(i * 3) % 7],
            move(-34 + i * 8.6, 16 + (i % 2) * 7, 0.3)
            @ turn(74 if i % 2 else 112)
            @ turn((i % 3 - 1) * 9, "Y")
            @ turn((i * 37 % 50) - 25, "X"),
        )
    line = move(20, -34) @ turn(-8)  # a low bridge of stone
    for i in range(16):
        x = (i - 7.5) * 15
        p = line @ Vector((x, 0, 0))
        if blocked(w, p.x, p.y, 4) or under(prints, p.x, p.y, 9):
            for k in range(5):
                at = (
                    line
                    @ move(x + w.random.uniform(-7, 7), w.random.uniform(-7, 7), 1.1)
                    @ turn(w.random.uniform(0, 180))
                    @ turn(w.random.uniform(-30, 30), "X")
                )
                w.box("bone", "wall", (w.random.uniform(3, 7), 3, 2.6), at, (0.9, 0.86))
            continue
        w.box("bone", "wall", (3.6, 5.6, 10), line @ move(x - 7.5, 0, 5), (0.86, 0.9), bare="b")
        w.box("bone", "wall", (3.6, 5.6, 10), line @ move(x + 7.5, 0, 5), (0.86, 0.9), bare="b")
        w.box("bone", "wall", (15, 5.8, 1.8), line @ move(x, 0, 10.8), bare="")
        for side in (-1, 1):
            w.box("bone", "concrete", (15, 0.5, 1.2), line @ move(x, side * 2.8, 12.2))
    row(w, "hall", -10, -164, 0, 4, 38, prints, "mark_turquoise")
    row(w, "house", 40, 176, -10, 5, 17, prints)
    row(w, "garden", 44, 190, -10, 4, 17, prints)
    leave(w, "watertower", 86, -66, 0, prints, "mark_turquoise")
    row(w, "silo", -120, -136, 0, 6, 7, prints, "bone", kicked=True, sizes=(0.85, 1.15))
    row(w, "street_lamp", -10, -70, 0, 9, 30, prints)
    parked(
        w,
        ((-60, -64, 0), (-20, -64, 180), (40, -65, 0), (-40, -150, 0), (10, -151, 180), (50, -149, 0), (20, 164, 80), (60, 160, 170)),
        prints,
    )
    for x, y in ((0, 60), (60, -20), (-150, 30), (-60, -40)):
        w.spot(x, y, 2)
    return w


# --- what stands in the same place in every match -----------------------------------------------------------------------


def spine_side(w, x0, x1, side, y, low, high, z):
    """What covers one side of a giant's spine: plates of different lengths and depths with gaps between them, bolts at their
    corners, a hose in front of them, and hoses that tore off and hang down."""
    x = x0
    while x < x1 - 4:
        long = min(w.random.uniform(9, 17), x1 - x)
        thick = w.random.choice((1.4, 2.2, 3.0))
        kind = w.random.choice(("hull", "steel", "machine", "vents", "skin"))
        up = (low + high) / 2 + w.random.choice((0, 0, 1.5, -1.5))
        w.box(
            "slate", kind, (long - 1.1, thick, high - low - 3), move(x + long / 2, side * (y + thick / 2), z + up), cut=0.5, sides="plain"
        )
        for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            at = (x + long / 2 + dx * (long / 2 - 2), side * (y + thick + 0.3), z + up + dz * ((high - low) / 2 - 3.2))
            w.box("slate", "steel", (1.3, 0.9, 1.3), move(*at), cut=0.25)
        x += long
    level = z + low + (high - low) * 0.3
    for k in range(3):
        a, b = x0 + (x1 - x0) * k / 3 + 2, x0 + (x1 - x0) * (k + 1) / 3 - 2
        sag = Vector(((a + b) / 2, side * (y + 5.5), level - w.random.uniform(3, 7)))
        ends = [Vector((v, side * (y + 4), level)) for v in (a, b)]
        paint = ("ochre", "dark", "red")[k]
        w.pipe(paint, "calm", ends[0], sag, 1.1, 2, 5)
        w.pipe(paint, "calm", sag, ends[1], 1.1, 2, 5)
        for end in ends:
            w.box("titan", "steel", (3.4, 5, 3.4), Matrix.Translation(end) @ move(0, -side * 1.2, 0), cut=0.5)
    for k in range(2):  # torn ones
        start = Vector((x0 + (x1 - x0) * w.random.uniform(0.15, 0.85), side * (y + 3), z + low + 2))
        middle_ = start + Vector((w.random.uniform(-5, 5), side * w.random.uniform(4, 8), -w.random.uniform(14, 24)))
        w.pipe("dark" if k else "ochre", "calm", start, middle_, 1.4, 2, 5)
        w.pipe(
            "dark" if k else "ochre", "calm", middle_, middle_ + Vector((w.random.uniform(-6, 6), 2, -w.random.uniform(8, 16))), 1.4, 2, 5
        )


# Where each hoop of the giant's ribs goes into the sand, in studs from its middle, and how high the ground is there, as
# arena_land.py makes it.
GIANT_FEET = (
    (-170, -326, 52), (171, -326, 64), (-211, -158, -7), (215, -158, 4), (-233, 9, -21),
    (223, 9, -43), (-228, 177, -32), (231, 177, -23), (-222, 344, 51), (222, 344, 43),
)  # fmt: skip


# The thinner ribs between the hoops of the giant: how far each lies behind its hoop, its side, and the angles in degrees where it
# starts and ends.
RIBLETS = {
    0: ((36, 1, 50, -8), (72, 1, 50, 6), (36, -1, 50, -10), (72, -1, 50, -2)),
    2: ((36, 1, 50, -4), (72, 1, 50, -10), (36, -1, 50, -6), (72, -1, 50, 21)),
    3: ((34, -1, 60, 2), (68, -1, 60, 12), (32, 1, 86, 44), (68, 1, 84, 56)),
}


# Where the sand reaches up the giant: runs along the sides that touch the ground, each place with how high the ground is
# there as arena_land.py makes it, and the way the side looks in degrees.
GIANT_DUST = (
    ((319, 544, 87, 90), (289, 544, 99, 90), (259, 544, 109, 90), (230, 544, 112, 90), (200, 544, 116, 90)),
    ((177, 520, 110, 180), (177, 488, 96, 180), (177, 455, 82, 180), (177, 422, 81, 180), (177, 390, 76, 180)),
    ((-200, 544, 111, 90), (-230, 544, 105, 90), (-259, 544, 92, 90), (-289, 544, 80, 90), (-319, 544, 83, 90)),
    ((-177, 390, 85, 0), (-177, 422, 81, 0), (-177, 455, 88, 0), (-177, 488, 97, 0), (-177, 520, 109, 0)),
    ((-81, -510, 109, -90), (-49, -510, 125, -90), (-16, -510, 120, -90), (16, -510, 106, -90), (49, -510, 102, -90),
     (81, -510, 103, -90), (113, -510, 104, -90)),
    ((203, -400, 109, 0), (203, -368, 103, 0), (203, -337, 93, 0)),
    ((-203, -368, 88, 180), (-203, -400, 93, 180)),
    ((-140, 728, 143, -154), (-126, 700, 144, -154), (-113, 671, 145, -154), (-99, 643, 144, -154), (-84, 615, 140, -154),
     (-70, 587, 142, -154), (-56, 559, 140, -154), (-39, 532, 129, -154)),
    ((144, 761, 157, 26), (128, 789, 162, 26), (118, 819, 148, 26), (104, 847, 150, 26)),
    ((-6, 522, 119, -66), (21, 534, 124, -66), (48, 547, 132, -66), (74, 560, 143, -66), (101, 573, 146, -66)),
    ((69, 865, 162, 114), (41, 854, 172, 114), (14, 843, 181, 114), (-14, 832, 186, 114), (-41, 820, 184, 114), (-68, 807, 180, 114),
     (-94, 794, 167, 114), (-121, 780, 155, 114)),
    ((126, -509, 107, -168), (133, -540, 112, -168), (140, -572, 118, -168), (146, -603, 121, -168), (153, -634, 124, -168)),
    ((170, -648, 119, -78), (201, -642, 108, -78), (232, -635, 108, -78), (262, -629, 113, -78)),
    ((371, -855, 146, 12), (364, -825, 129, 12), (358, -794, 116, 12)),
    ((149, -680, 129, -168), (155, -710, 129, -168), (162, -741, 129, -168), (168, -771, 131, -168), (175, -802, 131, -168),
     (181, -832, 133, -168), (188, -863, 136, -168), (194, -893, 138, -168)),
    ((277, -633, 109, 102), (248, -639, 110, 102), (219, -645, 107, 102), (190, -651, 115, 102), (161, -657, 125, 102)),
    ((408, -1013, 150, 12), (402, -983, 153, 12), (396, -953, 153, 12), (389, -923, 156, 12), (383, -893, 155, 12),
     (377, -863, 149, 12)),
    ((198, -932, 149, -168), (204, -962, 148, -168), (211, -992, 149, -168), (217, -1022, 147, -168), (223, -1052, 147, -168)),
    ((273, -1059, 145, -78), (304, -1052, 148, -78), (335, -1046, 151, -78), (366, -1039, 153, -78), (398, -1032, 148, -78)),
    ((-99, -620, 138, 2), (-100, -588, 136, 2), (-101, -556, 131, 2), (-102, -524, 119, 2)),
    ((-206, -641, 103, -88), (-175, -640, 107, -88), (-143, -639, 114, -88), (-112, -638, 132, -88)),
    ((-76, -881, 101, 2), (-77, -850, 109, 2), (-78, -819, 119, 2), (-79, -788, 127, 2), (-80, -757, 131, 2), (-81, -726, 135, 2),
     (-82, -694, 137, 2), (-84, -663, 140, 2)),
    ((-100, -645, 137, 92), (-130, -646, 121, 92), (-160, -647, 108, 92), (-189, -648, 105, 92), (-219, -649, 99, 92)),
    ((-180, -904, 98, -88), (-151, -903, 99, -88), (-121, -902, 103, -88), (-91, -901, 100, -88)),
    ((317, 583, 91, -173), (321, 552, 86, -173)),
    ((411, 608, 68, 97), (383, 605, 70, 97), (356, 602, 77, 97), (328, 598, 88, 97)),
    ((445, 785, 57, 7), (441, 814, 67, 7)),
    ((276, 794, 114, -173), (280, 764, 113, -173), (283, 735, 111, -173), (287, 705, 107, -173), (291, 675, 106, -173),
     (294, 646, 102, -173), (298, 616, 99, -173)),
    ((315, 601, 91, -83), (349, 605, 81, -83), (383, 609, 71, -83), (417, 613, 66, -83)),
    ((247, 923, 120, -173), (250, 895, 120, -173), (254, 867, 121, -173)),
    ((425, 955, 93, 97), (391, 951, 104, 97)),
    ((409, 991, 109, 170), (403, 957, 102, 170)),
    ((388, 947, 103, 2), (387, 975, 105, 2), (387, 1003, 114, 2), (386, 1031, 111, 2)),
    ((347, 1030, 100, -178), (347, 1002, 105, -178), (348, 974, 108, -178), (349, 946, 114, -178)),
    ((383, 1060, 91, 2), (382, 1094, 74, 2)),
    ((347, 1093, 78, -178), (348, 1059, 90, -178)),
    ((334, 943, 114, 12), (328, 969, 110, 12), (323, 995, 104, 12)),
    ((279, 1013, 103, -168), (284, 987, 107, -168), (290, 961, 111, -168), (296, 935, 115, -168)),
    ((219, 982, 115, -157), (232, 953, 119, -157)),
    ((-329, 554, 76, -7), (-325, 587, 73, -7), (-321, 620, 75, -7)),
    ((-328, 660, 71, 83), (-356, 662, 64, 83), (-384, 665, 61, 83), (-411, 668, 59, 83)),
    ((-299, 673, 82, -7), (-295, 705, 83, -7), (-291, 737, 82, -7), (-287, 768, 82, -7), (-283, 800, 85, -7), (-279, 832, 85, -7),
     (-275, 864, 83, -7)),
    ((-445, 852, 27, 173), (-449, 821, 26, 173), (-453, 789, 27, 173), (-457, 757, 27, 173), (-460, 725, 27, 173),
     (-464, 693, 26, 173)),
    ((-452, 674, 26, -97), (-417, 674, 59, -97), (-383, 669, 61, -97), (-349, 666, 65, -97), (-315, 663, 76, -97)),
    ((-258, 900, 84, -7), (-254, 930, 79, -7), (-250, 959, 73, -7)),
    ((-292, 998, 36, 83), (-326, 1001, 29, 83), (-359, 1005, 23, 83), (-392, 1009, 22, 83), (-426, 1013, 23, 83)),
    ((-244, 987, 55, -23), (-229, 1020, 43, -23)),
    ((-208, 1073, 26, -23), (-196, 1100, 19, -23)),
    ((-228, 1114, 18, 157), (-240, 1087, 20, 157)),
)  # fmt: skip


def settled_dust(w):
    """Sand that climbed what has lain on the ground for years: a ragged slope against each side of the giant that reaches
    down to it, up to 30 studs of the game high."""
    base, w.base = w.base, Matrix()
    for run in GIANT_DUST:
        line = []
        for k, (x, y, ground, way) in enumerate(run):
            out = turn(way) @ X
            rise = w.random.uniform(5, 13) * (0.3 if k in (0, len(run) - 1) else 1)
            at, far = Vector((x, y, ground)), w.random.uniform(16, 30)
            line.append([at + out * far - Z * 9, at + out * far * 0.4 + Z * rise * 0.3, at + Z * rise])
        for a, b in itertools.pairwise(line):
            w.flat("sand", [*a, *b], [(0, 3, 4, 1), (1, 4, 5, 2)], True)
    w.base = base


def rib_drifts(w):
    """Sand around each foot of the ribs, 18 studs of the game high, with a long tail on one side, and plates that tore off there:
    without them the ribs seem only to touch the ground. No side is steeper than 25 degrees."""
    base, w.base = w.base, Matrix()
    for k, (x, y, ground) in enumerate(GIANT_FEET):
        side = 1 if k % 3 else -1  # which side of the rib the tail lies on
        w.base = move(0, 0, ground)  # a mound has its ground at 0
        mound(w, "sand", x, y + side * 3, w.random.uniform(-20, 20), 58, 54, w.random.uniform(7.0, 7.8), rim=4, under=10)
        mound(w, "sand", x + 6, y + side * 26, 90 + w.random.uniform(-15, 15), 66, 34, w.random.uniform(3.6, 4.6), rim=4, under=10)
        w.base = Matrix()
        for i in range(w.random.randint(3, 4)):
            way = i * 1.9 + w.random.uniform(0, 1.2)
            far = w.random.uniform(20, 32)
            at = move(x + math.cos(way) * far, y + side * 8 + math.sin(way) * far, ground + 4)
            lies = at @ turn(w.random.uniform(0, 360)) @ turn(w.random.uniform(-24, 24), "X") @ turn(w.random.uniform(-16, 16), "Y")
            long, deep = w.random.uniform(24, 38), w.random.uniform(16, 24)
            tone = w.random.choice(("titan", "old_slate", "titan_pale", "dark"))
            w.sheet_plate(tone, "skin", (long, 2.6, deep), lies @ turn(90, "X"), 1, (w.random.uniform(3, 6), 1.5, 2, 1.5), 1.0)
    w.base = base


def bent_rim(w, paint, frame, points, much=1.0):
    """The border of a hole that was torn into thick steel, around `points` in the plane of `frame`, with +Z out of the plate. The
    steel is bent outward in one strip, rusty inside, and its edge is bare metal that catches the light."""
    middle_ = sum(points, Vector()) / len(points)
    tips = []
    for p in points:
        out = (p - middle_).normalized()
        lean, up = w.random.uniform(0.5, 4.5) * much, w.random.choice((1.6, 2.6, 4.2, 6.5)) * much
        tips.append((p + out * lean + Z * up, p + out * (lean + 1.3) + Z * (up - 0.5), p + out * 2.4))
    for k, p in enumerate(points):
        m = (k + 1) % len(points)
        (a, b, c), (d, e, f), q = tips[k], tips[m], points[m]
        w.face("red", "rust", [frame @ v for v in (q, p, a, d)])
        w.face("bone", "calm", [frame @ v for v in (d, a, b, e)])
        w.face(paint, "plain", [frame @ v for v in (c, f, e, b)])


def innards(w, frame, wide, tall, deep):
    """What drives a giant, `deep` studs behind a hole in its armor: frames, a drum, two pistons and a bundle of hoses."""
    here = frame @ move(0, 0, -deep)
    for k in range(count := max(2, round(tall / 26))):
        w.box("slate", "steel", (wide, 5, 6), here @ move(0, ((k + 0.5) / count - 0.5) * tall, 2), cut=0.6)
    for x in (-0.38, 0.4):
        w.box("slate", "machine", (wide * 0.13, tall * 0.98, 7), here @ move(x * wide, 0, 3), cut=0.6)
    r = min(wide, tall) * 0.19
    drum = here @ move(wide * 0.1, -tall * 0.1, 2) @ turn(90, "Y")
    rings = ((0.8, -1.5), (1, -1.35), (1, -0.9), (0.86, -0.8), (0.86, 0.8), (1, 0.9), (1, 1.35), (0.8, 1.5))
    w.tube("slate", "steel", [(r * a, r * z) for a, z in rings], drum, 4, 4, caps="steel")
    for x in (-0.22, 0.3):
        piston(w, here @ Vector((x * wide, -tall * 0.44, 9)), here @ Vector(((x + 0.06) * wide, tall * 0.44, 9)), max(2.2, r * 0.18))
    for k, paint in enumerate(("red", "joint", "ochre", "joint", "red", "slate")):
        y = (-0.4 + 0.16 * k) * tall
        points = [
            Vector((t * wide, y + w.random.uniform(-0.12, 0.12) * tall, deep * w.random.uniform(0.55, 0.95))) for t in (-0.25, 0, 0.25)
        ]
        points = [Vector((-wide * 0.5, y, 3)), *points, Vector((wide * 0.5, y + w.random.uniform(-0.1, 0.1) * tall, 3))]
        cable(w, paint, [here @ p for p in points], max(1.2, r * (0.11 if k % 3 else 0.16)), 5, 3)


def torn_open(w, paint, frame, wide, tall, deep, share=0.2, raised=0.0):
    """A plate in the plane of `frame`, with +Z out of it, and a ragged hole in it down to the machines `deep` studs behind. The
    steel that is left at its border is up to `share` of its size wide. A `raised` one lies on other armor and has sides."""
    half, count = Vector((wide / 2, tall / 2, 0)), (max(3, round(wide / 13)), max(3, round(tall / 13)))
    outer = []
    for (x0, y0), (x1, y1), n in (
        ((-1, -1), (1, -1), count[0]),
        ((1, -1), (1, 1), count[1]),
        ((1, 1), (-1, 1), count[0]),
        ((-1, 1), (-1, -1), count[1]),
    ):
        outer += [Vector(((x0 + (x1 - x0) * i / n) * half.x, (y0 + (y1 - y0) * i / n) * half.y, 0)) for i in range(n)]
    low = min(wide, tall) * share
    hole = []
    for k, p in enumerate(outer):
        inward = low * (w.random.uniform(0.25, 0.6) if k % 2 else w.random.uniform(0.6, 1.25))
        hole.append(Vector((p.x - math.copysign(min(inward, abs(p.x)), p.x), p.y - math.copysign(min(inward, abs(p.y)), p.y), 0)))
        side_x, side_y = abs(abs(p.x) - half.x) < 0.01, abs(abs(p.y) - half.y) < 0.01
        if side_x != side_y:  # on one side only, so it moves away from that side only
            hole[-1] = Vector((hole[-1].x, p.y, 0)) if side_x else Vector((p.x, hole[-1].y, 0))
    a, b, c, d = w._rect("hull", 99, 99)
    on_sheet = lambda p: (a + (c - a) * (p.x / wide + 0.5), b + (d - b) * (p.y / tall + 0.5))
    for k in range(len(outer)):
        m = (k + 1) % len(outer)
        four = (outer[k], outer[m], hole[m], hole[k])
        w.piece(paint, [frame @ p for p in four], tuple(on_sheet(p) for p in four))
        if raised:
            w.face(paint, "plain", [frame @ (p - Z * z) for p, z in ((outer[k], raised), (outer[m], raised), (outer[m], 0), (outer[k], 0))])
        # The cut through the plate.
        w.face("red", "rust", [frame @ (p - Z * z) for p, z in ((hole[m], 3.2), (hole[k], 3.2), (hole[k], 0), (hole[m], 0))])
    bent_rim(w, paint, frame, hole)
    innards(w, frame, wide * 0.9, tall * 0.9, deep)


def slats(w, frame, wide, tall, count=5):
    """A vent: a frame that stands out, and slanted slats over its dark inside. +Z is out of the armor."""
    w.box("joint", "calm", (wide * 0.9, tall * 0.9, 1.4), frame @ move(0, 0, 0.7))
    for x in (-1, 1):
        w.box("slate", "steel", (wide * 0.07, tall, 4), frame @ move(x * wide * 0.47, 0, 2), cut=0.6)
    for y in (-1, 1):
        w.box("slate", "steel", (wide, tall * 0.09, 4), frame @ move(0, y * tall * 0.46, 2), cut=0.6)
    for i in range(count):
        at = frame @ move(0, ((i + 0.5) / count - 0.5) * tall * 0.84, 2.2) @ turn(-38, "X")
        w.box("titan_pale", "calm", (wide * 0.88, tall / count * 0.72, 1.2), at, cut=0.3)


def hatch(w, paint, frame):
    """A door that people went in by, as high as three pilots, with its frame, hinges and the rungs below it. +Z is out."""
    w.box("slate", "steel", (15, 20, 4), frame @ move(0, 0, 1.6), cut=0.8)
    w.box(paint, "split", (11, 16, 4), frame @ move(0, 0, 3), cut=0.6, sides="plain")
    for y in (-5, 5):
        w.box("ochre", "calm", (2.4, 2.4, 6), frame @ move(-6.4, y, 3), cut=0.3)
    for k in range(1, 5):
        w.box("ochre", "calm", (6, 0.9, 3), frame @ move(0, -10 - 3.4 * k, 1.5), cut=0.2)


def dressed(w, paint, frame, wide, tall, look):
    """Two more layers of armor on a flat side of a giant, each smaller than the one below it, and by `look` a vent, a hatch or a
    brace on them. +Z is out of the side."""
    c = min(wide, tall)
    tone = "titan_pale" if look % 5 == 2 else "old_slate" if look % 7 == 4 else paint
    up = frame @ turn(-90, "X")  # a plate stands upright and looks to -Y
    first = [v * c for v in ((0.2, 0.06, 0.16, 0.06), (0.06, 0.22, 0.06, 0.16))[look % 2]]
    w.sheet_plate(paint, "hull", (wide * 0.88, 4, tall * 0.82), up @ move(0, -1.6, 0), -1, first, 1.1)
    way = 1 if look % 2 else -1
    if look % 3 == 0:
        w.sheet_plate(tone, "skin", (wide * 0.5, 4, tall * 0.62), up @ move(way * wide * 0.15, -5, tall * 0.02), -1, first[::-1], 1.1)
        slats(w, frame @ move(-way * wide * 0.24, 0, 3.6), wide * 0.26, min(tall * 0.5, wide * 0.4))
    elif look % 3 == 1:
        w.sheet_plate(tone, "skin", (wide * 0.62, 4, tall * 0.52), up @ move(-way * wide * 0.08, -5, -tall * 0.08), -1, first[::-1], 1.1)
        if tall > 34:
            hatch(w, paint, frame @ move(-way * wide * 0.08, 6 - tall * 0.02, 7))
    else:
        w.sheet_plate(tone, "skin", (wide * 0.7, 4, tall * 0.34), up @ move(0, -5, tall * 0.18), -1, first[::-1], 1.1)
        w.bar("slate", "steel", *(frame @ Vector((x * wide, -tall * 0.24, 5)) for x in (-0.38, 0.38)), 5, 6, cut=0.8)
        for x in (-0.3, 0, 0.3):
            w.box("slate", "steel", (7, 11, 7), frame @ move(x * wide, -tall * 0.24, 5), cut=0.8)


def flat_side(low, high, k, frame):
    """The middle of side k of a lame between two rings, as a frame with +Z out of it and Y toward the higher ring, and how wide
    and tall it is there."""
    a, b, c, d = (eight(ring)[(k + i) % 8] for ring, i in ((low, 0), (low, 1), (high, 1), (high, 0)))
    x, up = ((b + c) - (a + d)).normalized(), (c + d) - (a + b)
    out = x.cross(up).normalized()
    axes = Matrix((x, out.cross(x), out)).transposed().to_4x4()
    return frame @ Matrix.Translation((a + b + c + d) / 4) @ axes, ((b - a).length + (c - d).length) / 2, up.length / 2


def studded(w, paint, frame, wide, tall, look):
    """What lies on the broken edge between two flat sides of a giant: a narrow plate with bolts, or two ribs."""
    if min(wide, tall) < 9:
        return
    if look % 2:
        w.box(paint, "calm", (wide * 0.62, tall * 0.7, 3.4), frame @ move(0, 0, 1.4), (0.9, 0.94), cut=0.9)
        for x, y in ((-0.2, -0.26), (0.2, -0.26), (-0.2, 0.26), (0.2, 0.26)):
            w.box("slate", "steel", (2.8, 2.8, 2.2), frame @ move(x * wide, y * tall, 3.6), cut=0.6)
    else:
        for y in (-0.24, 0.24):
            w.box("slate", "steel", (wide * 0.94, tall * 0.14, 3.6), frame @ move(0, y * tall, 1.2), (0.96, 0.7), cut=0.9)


# The bands of armor along the pieces of a giant's limbs: where each starts and ends, and how wide it is there, as shares. Each
# starts over the end of the one before it. A thigh narrows toward the knee and a shin swells at the calf, or a leg is a hall.
THIGH = ((0.24, 0.48, 1.02, 1.1), (0.45, 0.68, 1.0, 0.94), (0.65, 0.84, 0.9, 0.8))
SHIN = ((0.17, 0.34, 0.8, 0.98), (0.31, 0.58, 1.08, 1.02), (0.55, 0.74, 0.92, 0.8), (0.72, 0.86, 0.74, 0.78))
UPPER_ARM = ((0.26, 0.56, 1.06, 1.0), (0.53, 0.8, 0.94, 0.84))
FOREARM = ((0.2, 0.36, 0.82, 0.98), (0.33, 0.64, 1.08, 1.02), (0.61, 0.88, 0.94, 0.84))


def guard(w, paint, frame, radius, half, side):
    """The armor of a knee or an elbow: a shell that bends around the housing on one side of it (along X), thick at its rims, with a
    ridge down its middle and two arms to the hub."""
    turned = frame if side > 0 else frame @ turn(180)
    bend = [math.radians(-66 + 22 * k) for k in range(7)]
    tall = [half * v for v in (0.5, 0.66, 0.8, 0.84, 0.8, 0.66, 0.5)]
    at = lambda k, far, y: turned @ Vector((math.cos(bend[k]) * far, y, math.sin(bend[k]) * far))
    out, in_ = radius * 1.27, radius * 1.14
    for k in range(6):
        m = k + 1
        w.face(paint, "skin", [at(k, out, -tall[k]), at(m, out, -tall[m]), at(m, out, tall[m]), at(k, out, tall[k])][::-1])
        w.face("slate", "plain", [at(k, in_, -tall[k]), at(m, in_, -tall[m]), at(m, in_, tall[m]), at(k, in_, tall[k])])
        for y in (-1, 1):
            rim = [at(k, in_, y * tall[k]), at(m, in_, y * tall[m]), at(m, out, y * tall[m]), at(k, out, y * tall[k])]
            w.face("titan_pale", "plain", rim if y > 0 else rim[::-1])
    for k, flip in ((0, 1), (6, -1)):
        end = [at(k, in_, -tall[k]), at(k, in_, tall[k]), at(k, out, tall[k]), at(k, out, -tall[k])]
        w.face("titan_pale", "plain", end[::-flip] if flip > 0 else end)
    for k in range(1, 5):  # a smaller shell on it
        m, more = k + 1, out + 3.6
        w.face(
            "titan" if paint != "titan" else "titan_pale",
            "skin",
            [at(k, more, tall[k] * 0.62), at(m, more, tall[m] * 0.62), at(m, more, -tall[m] * 0.62), at(k, more, -tall[k] * 0.62)],
        )
        for y in (-0.62, 0.62):
            rim = [at(k, out, y * tall[k]), at(m, out, y * tall[m]), at(m, more, y * tall[m]), at(k, more, y * tall[k])]
            w.face("slate", "plain", rim if y > 0 else rim[::-1])
    for k, back in ((1, False), (5, True)):
        end = [at(k, far, y * tall[k] * 0.62) for far, y in ((out, 1), (out, -1), (out + 3.6, -1), (out + 3.6, 1))]
        w.face("slate", "plain", end[::-1] if back else end)
    out += 3.6
    for k in range(1, 5):  # the ridge, and bolts beside it
        p, q = (at(m, out, 0) for m in (k, k + 1))
        w.bar("titan_pale", "calm", p, q, radius * 0.24, radius * 0.16, cut=0.9)
        for y in (-0.6, 0.6):
            w.box(
                "slate",
                "steel",
                (3.4, 3.4, 3.4),
                turned @ turn(-math.degrees(bend[k]), "Y") @ move(out - 1, y * tall[k] * 0.82, 0),
                cut=0.7,
            )
    for y in (-1, 1):
        for k in (1, 5):
            w.bar("slate", "steel", turned @ Vector((0, y * half * 0.94, 0)), at(k, in_ * 1.02, y * tall[k] * 0.96), 7, 5, cut=0.8)


def giant_limb(w, paint, frame, sizes, bands, gone, swell=0.0):
    """A leg or an arm of the giant, out of two pieces: bands of armor over a dark frame, round housings where it bends, rubber
    boots, hoses and pistons. `sizes` are (length, width, depth) from the body outward. `gone` are torn open: the piece, the band and
    its side as loft() counts them. The second piece swells to one side by `swell`. Gives the place where the limb ends."""
    joints = []
    for index, (long, wide, deep) in enumerate(sizes):
        x, y = wide / 2, deep / 2
        body = [(long * t, x * s, y * s, min(x, y) * s * 0.42) for t, s in ((0.2, 0.62), (0.45, 0.8), (0.65, 0.72), (0.88, 0.55))]
        loft(w, "slate", ("machine",), body, frame)
        w.block((wide, deep, long * 0.9), frame @ move(0, 0, long * 0.52))
        for number, (t0, t1, s0, s1) in enumerate(bands[index]):
            off = (swell * wide * (0.0 if number in (0, 3) else 1.0) * index, 0)
            low, high = ((long * t, x * s, y * s, min(x, y) * s * 0.44, *off) for t, s in ((t0, s0), (t1, s1)))
            sides_ = {k for i, j, k in gone if (i, j) == (index, number)}
            lame(w, paint, frame, low, high, 3.4, sides_)
            rim = [(low[0] + z, low[1] + more, low[2] + more, low[3], *off) for z, more in ((-1.5, -1), (-1.5, 1.8), (4.5, 1.8), (4.5, -1))]
            loft(w, "titan_pale" if number % 2 else "slate", ("plain",), rim, frame, 0.5)
            for k in (0, 2, 4, 6):
                here, across, tall = flat_side(low, high, k, frame)
                if k in sides_:
                    torn_open(w, paint, here, across, tall, min(x, y) * 0.2, 0.17)
                elif tall > 20:
                    dressed(w, paint, here, across, tall, index * 3 + number * 2 + k // 2 + round(wide))
                studded(w, paint, *flat_side(low, high, k + 1, frame), number + k // 2)
        # The last band is closed, or one looks into an empty shell.
        t, share = bands[index][-1][1], bands[index][-1][3]
        w.box("slate", "machine", (wide * share * 0.94, deep * share * 0.94, 4), frame @ move(0, 0, long * t - 7))
        joints.append((frame, wide, deep, long))
        frame = frame @ move(0, 0, long)
    (hip, wide, deep, long), (knee, wide_, _, long_) = joints
    # Each joint stands out of the armor beside it by about a sixth of the limb's width.
    r, h = wide * 0.5, deep * 0.6
    first, last = bands[0], bands[1]
    housing(w, hip, r, h)
    bellows(w, hip @ move(0, 0, r * 0.45), wide * 0.4, wide * 0.44, long * (first[0][0] + 0.05) - r * 0.45, 3)
    housing(w, knee, r, h)
    bellows(w, knee @ move(0, 0, -r * 1.05), wide * 0.34, wide * 0.37, r * 0.8, 3)
    bellows(w, knee @ move(0, 0, r * 0.4), wide_ * 0.34, wide_ * 0.33, long_ * (last[0][0] + 0.06) - r * 0.4, 3)
    around_joint(w, hip, r, h, r * 0.7, long * 0.3, 6)
    around_joint(w, knee, r, h, long * 0.21, long_ * 0.24, 10)
    guard(w, paint, knee, r, h, 1 if swell > 0 else -1)
    return frame


def giant_foot(w, frame, size):
    """A foot of the giant, stretched as those who fall forward leave it, with its sole to the sky (-Y): a heel, an instep that
    widens toward three toes, and the tread they stood on. Z points to the toes."""
    s = size / 112
    ankle = 36 * s
    housing(w, frame @ move(0, -4 * s, 0), ankle, 44 * s)
    bellows(w, frame @ move(0, -4 * s, -ankle * 1.15), ankle * 0.8, ankle * 0.9, ankle * 0.9, 3)
    around_joint(w, frame @ move(0, -4 * s, 0), ankle, 44 * s, 42 * s, 38 * s, 6, 2.2)
    core = [(z * s, x * s, y * s, 12 * s, 0, o * s) for z, x, y, o in ((8, 34, 24, -14), (46, 46, 28, -16), (84, 48, 20, -20))]
    loft(w, "slate", ("machine",), core, frame)
    for low, high in (((18, 40, 34, -16), (48, 50, 38, -18)), ((44, 55, 38, -18), (72, 58, 30, -22))):
        rings = [(z * s, x * s, y * s, 16 * s, 0, o * s) for z, x, y, o in (low, high)]
        lame(w, "titan", frame, *rings, 3.4)
        for k in (2, 4, 6):
            here, across, tall = flat_side(*rings, k, frame)
            dressed(w, "titan", here, across, tall, k // 2 + round(low[0]))
    heel = frame @ move(0, -46 * s, -6 * s)
    loft(
        w,
        "titan",
        ("hull",),
        [(z * s, x * s, y * s, 9 * s) for z, x, y in ((-22, 20, 14), (-16, 26, 20), (12, 30, 22), (22, 26, 16))],
        heel,
        1.2,
    )
    w.box("slate", "steel", (44 * s, 6 * s, 26 * s), heel @ move(0, -20 * s, -2 * s), (0.9, 0.9), cut=1.2)
    w.box("slate", "machine", (100 * s, 46 * s, 5), frame @ move(0, -21 * s, 68 * s))
    for k in range(4):  # the tread of its sole
        z = (22 + k * 15) * s
        w.box("slate", "steel", ((82 + 7 * k) * s, 8 * s, 9 * s), frame @ move(0, (-55 - k * 0.6) * s, z), (0.94, 0.8), cut=1.2)
    for i in (-1, 0, 1):
        toe = frame @ move(i * 38 * s, -24 * s, 74 * s) @ turn(i * 9, "Y")
        w.tube(
            "slate",
            "steel",
            [(13 * s, -15 * s), (15 * s, -13 * s), (15 * s, 13 * s), (13 * s, 15 * s)],
            toe @ turn(90, "Y"),
            3,
            5,
            caps="steel",
        )
        shape = ((4, 15, 22, 0), (22, 17, 24, 1), (38, 15.5, 18, 4), (47, 11, 11, 8))
        rings = [(z * s, x * s, y * s, 5.5 * s, 0, o * s) for z, x, y, o in shape]
        lid = [(47.4 * s, 0.6, 0.6, 0.2, 0, 8 * s)]
        loft(w, "titan", ("skin",), rings + lid, toe, 1.2)
        w.box("titan_pale", "calm", (22 * s, 5 * s, 18 * s), toe @ move(0, -22 * s, 16 * s), (0.8, 0.8), cut=1.0)


def arch(w, points, sizes, across, paint="slate"):
    """One bent girder through some points: an I-beam whose flanges and web follow the bend, with plates across it. `sizes` are its
    width along `across` and its depth at each point, so it can end in a point."""
    points, across = [Vector(p) for p in points], Vector(across)
    verts, faces, uvs, round_ = w._mesh(paint, 0.0)
    n = len(verts)
    shape = (
        (-0.5, 0.5), (-0.5, 0.3), (-0.2, 0.24), (-0.2, -0.24), (-0.5, -0.3), (-0.5, -0.5),
        (0.5, -0.5), (0.5, -0.3), (0.2, -0.24), (0.2, 0.24), (0.5, 0.3), (0.5, 0.5),
    )  # fmt: skip
    frames = []
    for i, (p, (wide, deep)) in enumerate(zip(points, sizes)):
        way = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        out = way.cross(across).normalized()
        frames.append(Matrix.Translation(p) @ Matrix((across, out, across.cross(out))).transposed().to_4x4())
        verts.extend(w.base @ (p + across * a * wide + out * b * deep) for a, b in shape)
    for i in range(len(points) - 1):
        long = (points[i + 1] - points[i]).length
        for k in range(12):
            m = (k + 1) % 12
            a, b, c, d = w._rect("steel", long, sizes[i][0] * 0.8)
            faces.append((n + i * 12 + k, n + i * 12 + m, n + (i + 1) * 12 + m, n + (i + 1) * 12 + k))
            uvs.append(((a, b), (a, d), (c, d), (c, b)))
            round_.append(True)
    # The faces look outward whichever way the points run.
    first, middle_ = [verts[v] for v in faces[-12 * (len(points) - 1)]], w.base @ points[0]
    if (first[1] - first[0]).cross(first[3] - first[0]).dot((first[0] + first[1]) / 2 - middle_) < 0:
        for i in range(len(faces) - 12 * (len(points) - 1), len(faces)):
            faces[i], uvs[i] = faces[i][::-1], uvs[i][::-1]
    for i, (here, (wide, deep)) in enumerate(zip(frames, sizes)):
        if min(wide, deep) > 7 and 0 < i < len(points) - 1:
            if i % 4:
                w.box(paint, "calm", (wide * 0.92, deep * 0.56, 1.6), here)
            else:  # a clamp where two lengths of it meet, with bolts on both sides
                w.box("titan", "steel", (wide * 1.16, deep * 1.2, 7), here, cut=1.0)
                for side in (-1, 1):
                    for y in (-0.32, 0.32):
                        w.box(paint, "steel", (1.6, 2.6, 2.6), here @ move(side * wide * 0.6, deep * y, 0), cut=0.4)
    return frames


def stump(w, frame, wide, deep, way=1):
    """Where a girder broke off: its flanges are bent apart and rusty. `way` is 1 if it broke at its end along Z."""
    for y, lean in ((0.4, 24), (-0.4, -30), (0.05, 6)):
        w.box(
            "red", "rust", (wide * (0.95 if y != 0.05 else 0.4), deep * 0.2, 17), frame @ turn(0 if way > 0 else 180, "X")
            @ move(0, deep * y, 0) @ turn(-lean, "X") @ move(0, 0, 7), (0.45, 0.6), (wide * 0.12, 0), cut=0.6,
        )  # fmt: skip


def deck(w, frame, long, wide):
    """What lies on a large plate of a giant, with +Z out of the plate: a step of armor with a vent on it, and another one that was
    torn open, with the machines in it."""
    torn_open(w, "titan", frame @ move(-long * 0.2, 0, 7), long * 0.52, wide * 0.8, 6, 0.24, 8)
    step_ = frame @ move(long * 0.27, 0, 2)
    w.box("titan", "hull", (long * 0.36, wide * 0.84, 5), step_, (0.93, 0.92), cut=1.6, sides="plain")
    w.box("titan", "hull", (long * 0.3, wide * 0.6, 4), step_ @ move(0, 0, 4), (0.9, 0.9), cut=1.4, sides="plain")
    slats(w, step_ @ move(0, 0, 5.6), long * 0.2, wide * 0.42, 4)


def burns(w, places):
    """Where the giant burned: ragged black marks that lie on whatever faces the sky there, over the steps of the armor too.
    `places` are x, y and a radius."""
    base, scale = w.base, w.base.to_scale().x
    drawn = {key: 0 for key in w.meshes}
    found = []
    for x, y, radius in places:
        middle_, radius = base @ Vector((x, y, 0)), radius * scale
        step_, phase = radius / 4, w.random.uniform(0, 6.28)
        high = {}
        for i, j in itertools.product(range(-5, 6), repeat=2):
            a = math.atan2(j, i)
            far = radius * (1 + 0.25 * math.sin(3 * a + phase) + 0.2 * math.sin(7 * a - phase))
            p = middle_ + Vector((i + w.random.uniform(-0.3, 0.3), j + w.random.uniform(-0.3, 0.3), 0)) * step_
            if math.hypot(i, j) * step_ <= far and (z := lies_on(w, drawn, p)) is not None:
                high[i, j] = Vector((p.x, p.y, z + 0.5))
        for i, j in high:
            corners = [high.get(key) for key in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            corners = [c for c in corners if c]
            # Nothing of a mark hangs in the air over an edge of the armor.
            if len(corners) > 2 and max(c.z for c in corners) - min(c.z for c in corners) < step_:
                found.append([*corners, corners[0]][:4])
    w.base = Matrix()
    for quad in found:
        w.face("joint", "plain", quad)
    w.base = base


# A part of the calm cell of the sheet without rust, bolts and edges.
CLEAN = (0.03, 0.9, 0.17, 0.96)


def rust_runs(w, frame, wide, count, long):
    """Rust that ran down from an edge. `frame` is on the edge, with X along it and -Y out of the face below."""
    for i in range(count):
        x = ((i + w.random.uniform(0.15, 0.85)) / count - 0.5) * wide
        half, down = w.random.uniform(0.7, 1.7), long * w.random.uniform(0.45, 1.0)
        points = ((x - half * 0.2, -down), (x + half * 0.2, -down), (x + half, 0), (x - half, 0))
        w.face("red", "rust", [frame @ Vector((u, -0.3 - 0.01 * i, v)) for u, v in points])


def fallen_giant():
    """The wreck in the middle: a mech ten times our size that fell across the gully. Its chest is a tunnel."""
    w = Wreck("FallenGiant", 20, Matrix(), 36)
    w.plate = "hull"
    # A corner of a cell has no panel lines, and a plate without them looks like a missing picture.
    rect = w._rect
    w._rect = lambda kind, wide, tall: rect("hull" if kind == "skin" else kind, wide, tall)
    # Its length runs along X with the head at +X. The arena turns it, and the ground is 92 studs lower at its middle.
    scale = 1.55
    w.base = turn(90) @ move(0, 0, -92) @ Matrix.Scale(scale, 4)
    z = 168
    for i in range(5):  # hoops of ribs over the gully, tall enough to walk through
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        angles = [math.radians(-32 + k * 16.3) for k in range(16)]
        on = lambda a, r_, x=x: Vector((x, math.cos(a) * r_ * 1.08, z - 70 + math.sin(a) * r_))
        for k, (a0, a1) in enumerate(zip(angles, angles[1:])):
            middle = (a0 + a1) / 2
            if (i, k) in ((3, 4), (3, 5)):  # what tore its side open broke this rib too
                near, far, out = (on(a0, r), on(a1, r), 10) if k == 4 else (on(a1, r), on(a0, r), 22)
                tip = near.lerp(far, 0.55) + Vector((14, 0, 0)) + (near - Vector((x, 0, z - 70))).normalized() * out
                w.bar("dark", "rust", near, tip, 20, 13, cut=1.6)
                continue
            w.block(
                (20, 15, (on(a1, r) - on(a0, r)).length + 4), along(on(a0, r), on(a1, r)) @ move(0, 0, (on(a1, r) - on(a0, r)).length / 2)
            )
            if k in (4, 6, 8, 10):  # a clamp with bolts on each hoop
                w.box("ochre", "hazard", (28, 26, 8), Matrix.Translation(on(middle, r + 9)) @ turn(math.degrees(middle) - 90, "X"), cut=1.4)
            shown = k in (4, 5, 6, 7, 8, 9) or (k in (3, 10, 11) and (i * 7 + k) % 4)
            # It lost these when it fell, and its ribs show.
            shown = shown and (i, k) not in (
                (0, 5),
                (0, 8),
                (0, 9),
                (1, 8),
                (2, 10),
                (3, 8),
                *((i_, k_) for i_ in (2, 3) for k_ in (4, 5, 6)),
            )
            if i < 4 and shown:
                plate = Matrix.Translation(on(middle, r + 14) + Vector((54, 0, 0))) @ turn(math.degrees(middle) - 90, "X")
                look = "hull" if (i + k) % 3 == 0 else "skin"
                c = 9 + (i * 5 + k * 3) % 7
                cuts = (c, 3, 5, 3) if (i + k) % 2 else (3, 5, 3, c)
                tone = "titan_pale" if (i * 5 + k * 3) % 7 < 2 else "old_slate" if (i * 5 + k * 3) % 7 == 4 else "titan"  # from other mechs
                # Over the two ways through under the ribs, a plate ends higher up, so the biggest mech gets through.
                deep, up = {(1, 3): (27, -9.5), (1, 11): (27, 9.5)}.get((i, k), (44, 0))
                lifted = plate @ move(0, up, 0)
                w.block((101, deep + 2, 18), lifted)
                if (i, k) == (2, 11):  # it hangs on one side only
                    lifted = lifted @ turn(-8)
                lowest = k in (3, 11) or (i, k) == (3, 10)
                if lowest:  # they end like the plates of a beetle, not like the edge of a roof
                    a, b = ((30, 15), (18, 34))[(i + k) % 2]
                    cuts = (a, b, 3, 3) if k == 3 else (3, 3, a, b)
                w.sheet_plate(tone, look, (98, 13, deep), lifted @ turn(90, "X"), 1, cuts, 2.0)
                w.box("slate", "machine", (96, deep - 4, 8), lifted @ move(0, 0, -9), cut=0.0)
                if not lowest:
                    dressed(w, tone, lifted @ move(0, 0, 6.5), 98, deep, i + k)
                if (i, k) in ((0, 7), (1, 7), (2, 8), (3, 9)):
                    w.box("titan", "steel", (3.4, 45, 3), plate @ move(w.random.uniform(-20, 20), 0, 7), cut=0.7)
                    w.box("titan", "vents", (26, 18, 5), plate @ move(w.random.choice((-30, 30)), 0, 7), (0.9, 0.9), cut=1.0)
            elif i < 4 and (i, k) in ((0, 5), (1, 8), (3, 8)):  # open, down to what drove it
                inside = Matrix.Translation(on(middle, r + 2) + Vector((54, 0, 0))) @ turn(math.degrees(middle) - 90, "X")
                w.box("dark", "machine", (99, 44, 6), inside)
                for j, x_ in enumerate((-36, -12, 14, 38)):
                    w.box("slate", "machine", (15, 34 - j % 2 * 10, 9 + j % 3 * 3), inside @ move(x_, 0, 5), (0.8, 0.8), cut=1.0)
                for y_, paint_ in ((-15, "red"), (-8, "ochre"), (12, "slate")):
                    w.pipe(paint_, "calm", inside @ Vector((-48, y_, 9)), inside @ Vector((48, y_ + 3, 10)), 2.4, 2, 5)
    for i in range(5):  # the ribs themselves: each is one bent girder, thick at the spine, and its ends stand in the sand like claws
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        on = lambda a, r_, x=x: Vector((x, math.cos(a) * r_ * 1.08, z - 70 + math.sin(a) * r_))
        ends, line, sizes = [], [], []
        for side in (-1, 1):
            end = Vector((x, side * math.cos(math.radians(32)) * r * 1.08, z - 70 - math.sin(math.radians(32)) * r))
            deep = end + Vector((0, -side * 20, -62))
            w.block((20, 15, (deep - end).length), along(end, deep) @ move(0, 0, (deep - end).length / 2))
            ends.append([deep, deep.lerp(end, 0.35) + Vector((0, side * 2.5, 0)), deep.lerp(end, 0.7) + Vector((0, side * 2.5, 0))])
        for k in range(31):
            a = math.radians(-32 + k * 8.15)
            # Seen from the side a straight rib is a post, so each swings back toward its end like a tusk. It stays inside its solid box.
            low_ = max(0.0, 0.9 - (1.75 - abs(a - math.pi / 2)))
            line.append(on(a, r) + Vector((3 - 9 * low_**1.5, 0, 0)))
            grown_ = 0.5 + 0.7 * max(0.0, math.sin((a + 0.56) / 4.27 * math.pi)) ** 0.8
            sizes.append((20 * grown_, 17 * grown_))
        ends = [[p - Vector((x_, 0, 0)) for p, x_ in zip(one, (15, 11, 9))] for one in ends]
        line = [*ends[1], *line, *ends[0][::-1]]
        sizes = [(2, 2), (4.5, 5), (7.5, 7), *sizes, (7.5, 7), (4.5, 5), (2, 2)]
        # What tore its side open broke one of them.
        for part in (slice(0, 12), slice(15, None)) if i == 3 else (slice(None),):
            frames = arch(w, line[part], sizes[part], X)
            backs = [p + (p - Vector((x, 0, z - 70))).normalized() * (deep_ * 0.5 + 1) for p, (_, deep_) in zip(line, sizes)]
            arch(w, backs[part][1:-1], [(wide_ * 0.5, 5 * min(1, wide_ / 14)) for wide_, _ in sizes[part][1:-1]], X, "titan_pale")
            if i == 3:
                stump(w, *((frames[-1], *sizes[11]) if part.start == 0 else (frames[0], *sizes[15], -1)))
        cable(
            w,
            ("ochre", "joint", "red", "joint", "ochre")[i],
            [p + (Vector((x, 0, z - 70)) - p).normalized() * 9 for p in line[4:-4:3]],
            1.6,
        )
        # Thinner ribs hang between the large ones and end in points, or where they broke off. Nothing hangs over the two ways through.
        for dx, side, first, last in RIBLETS.get(i, ()):
            count = 9
            bent = [math.radians(first + (last - first) * t / (count - 1)) for t in range(count)]
            path = [on(a, r * (1.0 - 0.1 * (t / (count - 1)) ** 2)) + Vector((dx, 0, 0)) for t, a in enumerate(bent)]
            if side < 0:
                path = [Vector((p.x, -p.y, p.z)) for p in path]
            broken = last > 20
            thin = [(10 - (2 if broken else 7.5) * t / (count - 1), 11 - (2 if broken else 8) * t / (count - 1)) for t in range(count)]
            frames = arch(w, path, thin, X, "titan_pale" if dx < 50 else "titan")
            if broken:
                stump(w, frames[-1], *thin[-1])
    for x, y, long, paint in (
        (20, 26, 62, "ochre"),
        (46, 34, 88, "slate"),
        (71, 22, 50, "red"),
        (150, 30, 74, "slate"),
        (176, 24, 46, "ochre"),
    ):
        top = Vector((x, y, z + 74))  # hoses hang out of the hole
        bend = top + Vector((4, 26, -long * 0.45))
        w.pipe(paint, "calm", top, bend, 4.2, 2, 6)
        w.pipe(paint, "calm", bend, bend + Vector((-5, 5, -long * 0.55)), 4.2, 2, 6)
    # The spine lies on a beam from the hips to the shoulders, which stands on the hoops.
    for x in (-137, 133):
        w.box("slate", "steel", (270, 30, 26), move(x, 0, z + 80), cut=2)
        for side in (-1, 1):
            spine_side(w, x - 135, x + 135, side, 15, 67, 93, z)
    for i in range(5):
        x, r = -210 + i * 108, 150 - 1.92 * (i * 2 - 5) ** 2
        w.box("slate", "machine", (30, 48, 154 - r), move(x, 0, z + 2 + r / 2), cut=1.6)
    for i in range(17):  # its fins are tallest between the shoulders, one broke off and one is bent
        x = -235 + i * 29.5
        high = 17 + 17 * math.sin(math.radians(20 + i * 9.4)) + (i * 7) % 4 * 1.6
        w.box("slate", "machine", (25, 62, 26), move(x, 0, z + 97), (0.8, 0.62), cut=2)
        if i == 5:
            stump(w, move(x, 0, z + 109) @ turn(90), 24, 11)
            continue
        lean = turn(17, "X") if i == 10 else Matrix()
        w.box("titan", "calm", (14, 27, high), move(x, 0, z + 103) @ lean @ move(0, 0, high / 2), (0.42, 0.55), (-6, 0), cut=1.6)
        w.box("titan_pale" if i % 3 else "slate", "calm", (17, 31, 5), move(x, 0, z + 111) @ lean, (0.96, 0.96), cut=1.0)
    w.block((540, 60, 52), move(-2, 0, z + 92))
    for side in (-1, 1):  # shoulders
        # Three bands of armor around the start of the arm lie over each other like the scales of a beetle. Z points along the arm.
        middle_ = move(262, side * 196, z + 14) @ turn(90, "Y")
        loft(w, "slate", ("machine",), [(-80, 44, 42, 20), (-50, 62, 58, 28), (40, 64, 60, 28), (92, 44, 42, 20)], middle_)
        bands = (
            ((-78, 52, 48, 24), (-44, 78, 72, 36)),
            ((-50, 85, 79, 39), (8, 89, 82, 41)),
            ((2, 81, 75, 37), (48, 76, 70, 35)),
            ((43, 70, 65, 32), (86, 57, 53, 26)),
        )
        holes = {(1, 2 if side < 0 else 0), (0, 4), (2, 4 if side > 0 else 0)}
        for number, (low, high) in enumerate(bands):
            mine = {k for j, k in holes if j == number}
            lame(w, "titan", middle_, low, high, 4, mine, 2.0)
            front = number > 1  # the rim of each band is where it lies over the next one
            ring = high if number == 1 else low
            rim = [(ring[0] + up, ring[1] + more, ring[2] + more, ring[3]) for up, more in ((-6, -1), (-6, 2.4), (2, 2.4), (2, -1))]
            loft(w, "slate" if front else "titan_pale", ("plain",), rim, middle_, 0.7)
            for k in (0, 2, 4, 6):
                here, across, tall = flat_side(low, high, k, middle_)
                if k in mine:
                    torn_open(w, "titan", here, across, tall, 13, 0.15)
                elif not (number == 1 and k == 0 and side < 0):
                    dressed(w, "titan", here, across, tall, number + k // 2 + (side > 0))
                studded(w, "titan", *flat_side(low, high, k + 1, middle_), number + k // 2)
        lid = middle_ @ move(0, 0, -78) @ turn(180, "X")
        w.box("slate", "machine", (101, 93, 5), lid @ move(0, 0, -7))
        # At its other end the arm comes out below, and its hoses run into the machines there.
        front = middle_ @ move(0, 0, 76)
        w.box("slate", "machine", (108, 100, 5), front)
        w.box("titan", "hull", (52, 62, 7), front @ move(-22, -side * 12, 4), (0.86, 0.88), cut=1.4)
        slats(w, front @ move(-22, -side * 12, 7) @ turn(90), 40, 32, 4)
        for i in range(6):
            p = front @ Vector((14 + i % 2 * 12, side * (-34 + i * 11), 2))
            q = Vector((344 + i % 3 * 5, side * (240 + i * 7), z - 4 - i % 2 * 5))
            bend_ = p.lerp(q, 0.5) + Vector((16 + i * 2, 0, 12 - i * 3))
            cable(w, ("joint", "red", "slate", "joint", "ochre", "joint")[i], [p, bend_, q], 3.4 if i % 2 else 2.4)
            w.box("slate", "steel", (9, 9, 6), Matrix.Translation(p) @ turn(90, "Y"), cut=0.8)
        w.box("titan", "hull", (84, 78, 6), lid, (0.92, 0.92), cut=1.6)
        for y in (-18, 18):
            slats(w, lid @ move(0, y, 3) @ turn(90), 28, 44, 4)
        w.block((160, 145, 150), move(262, side * 196, z + 18))
        neck_ = move(262, side * 78, z + 8) @ turn(-90 * side, "X")
        bellows(w, neck_, 60, 54, 58, 5)
        for up in (-2, 52):
            w.tube("slate", "steel", [(54, up - 5), (65, up - 3), (65, up + 5), (54, up + 7)], neck_, 8, 5)
    w.armor("slate", (90, 250, 70), move(262, 0, z + 50), (0.85, 0.9), cut=2.4)
    w.block((90, 250, 80), move(262, 0, z + 50))
    # The pelvis is narrower than the chest: a wedge between the two hips, in three bands.
    middle_ = move(-268, 0, z)
    loft(w, "slate", ("machine",), [(-52, 30, 44, 14), (0, 44, 84, 20), (50, 32, 66, 18)], middle_)
    for number, (low, high) in enumerate(
        (((-48, 38, 58, 18), (-10, 50, 88, 24)), ((-15, 55, 98, 26), (30, 51, 92, 26)), ((26, 47, 84, 26), (54, 34, 64, 20)))
    ):
        lame(w, "titan", middle_, low, high, 4, {6} if number == 1 else (), 2.0)
        rim = [(low[0] + up, low[1] + more, low[2] + more, low[3]) for up, more in ((-2, -1), (-2, 2.2), (5, 2.2), (5, -1))]
        loft(w, "slate" if number else "titan_pale", ("plain",), rim, middle_, 0.7)
        here, across, tall = flat_side(low, high, 6, middle_)
        if number == 1:
            torn_open(w, "titan", here, across, tall, 10, 0.17)
        else:
            dressed(w, "titan", here, across, tall, number)
    w.box("slate", "machine", (56, 100, 8), move(-268, 0, z + 55), (0.9, 0.9), cut=2)
    w.block((110, 250, 100), move(-268, 0, z))
    # The head lies on its side at the far bank and looks east, a little up: whoever comes from there or from above sees its
    # face. Its neck is half as wide.
    neck = Vector((296, 0, z + 34)), Vector((392, 0, z + 40))
    bellows(w, along(*neck), 34, 30, 97, 9)
    for i in range(11):  # its neck is a bundle of cables, and they sag
        a = math.radians(-35 + i * 25)
        p = neck[0] + Vector((4, math.cos(a) * 40, math.sin(a) * 36))
        q = neck[1] + Vector((-8, math.cos(a) * 36, math.sin(a) * 33))
        sag = p.lerp(q, w.random.uniform(0.35, 0.65)) + Vector((0, math.cos(a) * 9, -w.random.uniform(5, 18)))
        paint = ("joint", "slate", "joint", "red", "joint", "ochre")[i % 6]
        for start, end in ((p, sag), (sag, q)):
            w.pipe(paint, "calm", start, end, 4.6 if paint == "joint" else 3.6, 1, 6)
    head = move(446, 0, z + 44) @ turn(-64) @ turn(-17, "Y") @ turn(-7, "X")
    w.armor("titan", (132, 136, 112), head @ move(-12, 0, 6), (0.8, 0.78), cut=2.4, holes=0)
    w.box("titan", "patched", (120, 34, 34), head @ move(-14, 0, 74), (0.66, 0.5), cut=2.4)  # a crest from the brow to the neck
    for k in range(4):
        w.box("slate", "machine", (12, 40, 26), head @ move(-54 + k * 24, 0, 72), (0.8, 0.8), cut=1.4)
    # Its face, from the brow to the chin: a black visor with two slanted slits of light, and a pale jaw under it.
    w.box("titan", "hull", (40, 130, 24), head @ move(56, 0, 49), (0.72, 0.86), cut=2.6, sides="plain")
    w.box("joint", "calm", (32, 128, 50), head @ move(50, 0, 12), cut=2.0)
    for side in (-1, 1):
        eye = head @ move(67, side * 32, 15) @ turn(side * 13, "X")
        w.box("lamp", "calm", (2, 42 if side < 0 else 20, 8), eye @ move(0, 0 if side < 0 else -11, 0), cut=0.6)
        w.box("titan", "calm", (8, 52, 8), eye @ move(0, 0, 11), cut=1.6)
        # The visor goes round to its sides, so it shows from there and from above too.
        w.box("joint", "calm", (78, 5, 26), head @ move(-12, side * 85, 14) @ turn(side * -4), cut=1.2)
        w.box("lamp", "calm", (38, 2, 5), head @ move(4, side * 88.5, 15) @ turn(side * -4), cut=0.5)
        cheek = head @ move(56, side * 46, -34) @ turn(side * -12) @ turn(side * 8, "X")
        w.box("titan_pale", "hull", (34, 34, 46), cheek, (0.86, 0.9), cut=2.4, sides="plain")
        w.box("titan", "armor", (74, 20, 74), head @ move(-20, side * 74, 2), (0.7, 0.8), cut=2.4)
        w.tube(
            "joint",
            "calm",
            [(20, -6), (24, -3), (24, 3), (17, 8)],
            head @ move(-18, side * 88, -14) @ turn(-90 * side, "X"),
            4,
            5,
            caps="machine",
        )
        high = 96 if side < 0 else 34  # one of its fins broke off
        w.box("titan", "calm", (18, 12, high), head @ move(-44, side * 84, 36 + high / 2), (0.34, 0.4), (-12, side * 5), cut=1.4)
    # Its eyes show on top of the brow too, to whoever looks down on it.
    w.box("joint", "calm", (30, 112, 4), head @ move(56, 0, 62), cut=1.2)
    for side in (-1, 1):
        w.box(
            "lamp", "calm", (9, 40 if side < 0 else 22, 2), head @ move(58, side * (31 if side < 0 else 24), 65) @ turn(side * -13), cut=0.5
        )
    for y_ in (-9, 0, 9):  # cracks where the other half of an eye went out
        w.bar("slate", "machine", head @ Vector((68, 36 + y_, 4)), head @ Vector((68, 36 + y_ * 0.4, 25)), 1.6)
    w.box("titan", "armor", (26, 14, 36), head @ move(64, 0, -6), (0.8, 0.6), cut=1.6)  # the ridge of its nose
    w.box("titan_pale", "hull", (34, 46, 34), head @ move(60, 0, -46), (1.0, 1.2), cut=2.4, sides="plain")
    for k in range(4):  # slats of its mouth
        w.box("joint", "calm", (3, 34, 4), head @ move(78, 0, -58 + k * 8), cut=0.5)
    w.box("joint", "calm", (70, 96, 22), head @ move(20, 0, -64), (1, 1), cut=2.0)
    w.box("red", "rust", (44, 74, 14), head @ move(46, 0, -78), (0.9, 0.86), cut=2.0)
    w.block((150, 160, 150), head)
    # Its number stands on three plates and nowhere else.
    for frame_, size in (
        (head @ move(-20, -85, -26), 24),
        (head @ move(-20, 85, -26) @ turn(180), 24),
        (move(243, -196 - 82.5, z + 14), 34),
    ):
        w.face(
            "titan",
            "code",
            [
                frame_ @ Vector(p)
                for p in ((-size / 2, -1, -size / 2), (size / 2, -1, -size / 2), (size / 2, -1, size / 2), (-size / 2, -1, size / 2))
            ],
        )

    # The legs go up the south bank, and the arms lie along the north one.
    for side, bend in ((-1, 12), (1, 2)):
        hip = move(-262, side * 118, z + 6) @ turn(bend) @ turn(-90, "Y") @ turn(90)
        gone = ((0, 0, 0), (1, 1, 6)) if side < 0 else ((0, 1, 2), (1, 1, 0))
        end = giant_limb(w, "titan", hip, ((150, 88, 92), (170, 104, 100)), (THIGH, SHIN), gone, 0.05 * side)
        giant_foot(w, end, 112)
        w.block((112, 80, 150), end @ move(0, -20, 24))
    for side in (-1, 1):
        x = 330 if side < 0 else 372
        shoulder = move(x - 60, side * 262, z - 30) @ turn(-side * 7) @ turn(90 if side < 0 else 96, "Y") @ turn(90)
        gone = ((1, 1, 4),) if side < 0 else ((0, 0, 2), (1, 1, 4))
        end = giant_limb(w, "titan", shoulder, ((120, 78, 80), (140, 96, 92)), (UPPER_ARM, FOREARM), gone, -0.04 * side)
        bellows(w, end @ move(0, 0, -22), 34, 30, 30, 3)
        around_joint(w, end @ move(0, 0, 2), 36, 34, 26, 16, 6, 1.8)
        wide_hand(w, "titan", end, 112)
    for side in (-1, 1):  # what stands on its shoulders: two exhausts, and the lamps of its back
        for x in (226, 254):
            pipe_ = move(x, side * 196, z + 92) @ turn(-62, "Y")
            w.tube("slate", "steel", [(13, 0), (13, 8), (10, 11), (10, 26), (12, 28), (12, 36), (9, 37)], pipe_, 4, 5)
            w.tube("joint", "calm", [(9, 20), (9, 37)], pipe_, 4, 5, inside=True)
            w.tube("joint", "calm", [(0.1, 21), (9.5, 21)][::-1], pipe_, 4, 5)
    deck(w, move(262, 0, z + 90), 74, 190)
    deck(w, move(-268, 0, z + 59), 52, 92)
    for side in (-1, 1):
        rust_runs(w, head @ move(-20, side * 85, -30) @ turn(0 if side < 0 else 180), 70, 5, 9)
    burns(w, ((290, -232, 10), (262, 74, 10), (262, -84, 9), (-400, -128, 10), (472, 44, 9), (392, 276, 10)))
    # What people left on it shows how large it is: a gangway along its spine, and a work site at its head.
    w.base = turn(90) @ move(0, 0, -92) @ METER
    unit = scale / METER.to_scale()[0]
    at = lambda x, y, z_: Vector((x * unit, y * unit, z_ * unit))
    for side in (-1, 1):
        y = side * 36
        for i in range(5):
            w.box("ochre", "steel", (104 * unit, 3, 0.2), Matrix.Translation(at(-210 + i * 104, y, z + 95)))
        rail(w, "ochre", [at(-262, y, z + 95) + Vector((0, side * 1.5, 0)), at(258, y, z + 95) + Vector((0, side * 1.5, 0))], gap=6)
    for side in (-1, 1):
        ledge = [at(306, side * 268, z + 66), at(206, side * 268, z + 66)]
        w.box("ochre", "steel", (100 * unit, 2.4, 0.2), Matrix.Translation((ledge[0] + ledge[1]) / 2))
        rail(w, "ochre", [p + Vector((0, side * 1.2, 0)) for p in ledge], gap=5)
    rib_drifts(w)
    settled_dust(w)
    return w


def fallen_plate():
    """A plate from the hole in the giant's side: four boards of armor on ribs, torn off at one end."""
    w = Wreck("FallenPlate", 52, Matrix.Scale(1.55, 4), 36)
    for k, (y, long) in enumerate(((-17.2, 101), (-5.7, 84), (5.7, 95), (17.2, 70))):
        w.box("titan", "hull" if k % 2 else "skin", (long, 11.3, 13), move(long / 2 - 50.5, y, 0), cut=1.6)
        w.box("red", "rust", (13, 10.4, 4), move(long - 46, y, 1.5 - k % 2 * 3) @ turn((-30, 24, -14, 38)[k], "Y"), (0.7, 0.75), cut=0.8)
    w.box("slate", "machine", (66, 40, 9), move(-15, 0, -10), cut=0.8)
    for x in (-43, -15, 13):
        w.box("slate", "steel", (8, 51, 10), move(x, 0, -13), (1, 0.94), cut=1.2)
    w.box("ochre", "hazard", (24, 26, 7), move(-33, 0, 9), (0.86, 0.86), cut=1.4)
    for x, y, long in ((26, -12, 30), (22, 9, 42)):  # what ran along its back is torn off too
        w.pipe("slate", "calm", (x - 22, y, -12), (x + long, y * 1.3, -15), 2.6, 2, 6)
    w.block((96, 46, 24), move(-2, 0, -4))
    return w


def fallen_rib():
    """A piece of the giant's ribs with two plates still on it. Both ends stick in the ground, so it stands like an arch."""
    w = Wreck("FallenRib", 53, Matrix.Scale(1.55, 4), 36)
    r, angles = 150, [math.radians(49 + k * 16.4) for k in range(6)]
    on = lambda a, r_: Vector((math.cos(a) * r_, 0, math.sin(a) * r_ - 114))
    for k, (a0, a1) in enumerate(itertools.pairwise(angles)):
        middle, p, q = (a0 + a1) / 2, on(a0, r), on(a1, r)
        w.block((20, 15, (q - p).length + 4), along(p, q) @ move(0, 0, (q - p).length / 2))
        out = Matrix.Translation(on(middle, r + 9)) @ turn(90 - math.degrees(middle), "Y")
        if k in (0, 3):
            w.box("ochre", "hazard", (26, 28, 8), out, cut=1.4)
        if k in (1, 2):  # the plates sit to one side, as they did between two ribs
            plate = out @ move(0, 34 if k == 1 else 30, 5) @ turn(0 if k == 1 else 11, "X")
            w.box("titan", "hull", (46, 88 if k == 1 else 74, 13), plate, (0.93, 0.95), cut=2.4, sides="plain")
            w.box("slate", "machine", (40, 78 if k == 1 else 64, 8), plate @ move(0, 0, -9))
            w.block((46, 86, 18), plate)
    line = [on(math.radians(45 + k * 8.2), r) for k in range(12)]
    arch(w, line, [(20 - abs(k - 5) * 0.8, 17 - abs(k - 5) * 0.6) for k in range(12)], Y)
    for a, more in ((angles[0], 18), (angles[-1], -18)):  # broken off at both ends, under the ground
        w.box("red", "rust", (17, 13, 20), Matrix.Translation(on(a, r)) @ turn(90 - math.degrees(a) + more, "Y"), (0.6, 0.7), cut=1.2)
    return w


def lost_mech(kind):
    """A mech that fell on its own out on the open ground, and still reaches up 185 to 250 studs in the game. It is the first
    thing that a player sees from a lift with no place in view, so each kind has a color and a pose that nobody mixes up."""
    paint, second, tall, pose, torn, headless = (
        ("orange", "slate", 102, "sits", 1, False),
        ("bone", "red", 96, "kneels", -1, True),
        ("blue", "ochre", 104, "sits", -1, True),
        ("teal", "bone", 118, "sunk", -1, False),
        ("ochre", "slate", 100, "kneels", 1, False),
    )[kind - 1]
    w = Wreck(f"LostMech{kind}", 60 + kind)
    dead_mech(w, paint, second, 0, 0, 0, tall, pose, torn, (0, 0, 7, 0, -4)[kind - 1], headless=headless)
    return w


def prop(w, p, q, thick):
    """A raking prop from the ground at p up to q, as builders lean against a wall that would fall: a painted lattice mast on a
    sole plate that is bolted down. Drawn in studs."""
    p, q = Vector(p), Vector(q)
    up = (q - p).normalized()
    foot = move(*p) @ turn(math.degrees(math.atan2(up.y, up.x)))
    w.box("slate", "steel", (thick * 2.6, thick * 2.2, 1.6), foot @ move(0, 0, 0.8), cut=0.3)
    w.box("ochre", "calm", (thick * 1.9, thick * 1.5, 1.2), foot @ move(0, 0, 2.2), cut=0.2)
    for x in (-1, 0, 1):
        for y in (-1, 1):
            w.tube("bone", "calm", [(0.62, 1.6), (0.62, 3.4)], foot @ move(x * thick * 1.12, y * thick * 0.92, 0), 1, 6, caps="calm")
    for y in (-1, 1):  # two cheeks hold the beam on its plate
        w.box("ochre", "calm", (thick * 1.5, 0.9, thick * 1.3), foot @ move(0, y * thick * 0.62, 2.6 + thick * 0.6), (0.5, 1), cut=0.2)
    # An open mast, as real ones are. A closed beam looked like a plank from the lifts.
    low, high, wide = p + up * thick * 1.1, q - up * thick * 0.9, thick * 1.35
    long = (high - low).length
    w.truss("ochre", low, high, wide, wide * 1.15, thick * 0.13, "calm")
    for end, tip in ((0, 2.4 - thick * 1.1), (long, long + thick * 0.9)):  # both ends run to a pin
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            near, far = Vector((x * wide / 2, y * wide / 2, end)), Vector((x * wide / 8, y * wide / 8, tip))
            w.bar("ochre", "calm", along(low, high) @ near, along(low, high) @ far, thick * 0.2)
    w.box("slate", "steel", (thick * 1.9, thick * 0.5, thick * 1.9), move(*q) @ turn(math.degrees(math.atan2(up.y, up.x)) - 90), cut=0.3)


def torn_plate(w, frame, wide, deep, high, held=True):
    """A plate of armor with a long tear from its foot up. Its back is still whole, and one of the wall's props stands in the
    gap. The torn edges are bent outward."""
    front, half = -deep / 2, wide / 2
    # How far the tear reaches to the left and right at each height. Its corners are where the steel gave way.
    tear = ((0, -11, 13), (13, -13, 15), (27, -10.5, 13.5), (41, -14, 15.5), (56, -11, 12), (70, -12.5, 13), (82, -8, 9), (93, -4.5, 3))
    top = tear[-1][0] + 9
    at = lambda x, z, y=front: frame @ Vector((x, y + (z / high) * deep * 0.1, z))
    # The whole part above the tear, and the back.
    w.box("wall", "shell", (wide, deep, high - top), frame @ move(0, 0, (high + top) / 2), (0.96, 0.86), cut=1.2, sides="plain")
    w.box("wall", "shell", (wide, deep * 0.3, top + 1), frame @ move(0, deep * 0.35, top / 2), sides="plain")
    w.box("slate", "machine", (wide - 3, 0.6, top), frame @ move(0, deep * 0.18, top / 2))
    rows = [*tear, (top, -0.2, 0.2)]
    # Where the bent edge of the sheet ends: how far to the side and out of the wall. Two flaps are peeled off wide.
    lips = {-1: [(1, 2), (2, 3), (1, 1.5), (4, 7), (6.5, 9), (2, 2.5), (1, 2), (1, 1), (0, 0)]}
    lips[1] = [(2, 3), (5.5, 8), (4, 9), (1.5, 3), (1, 1.5), (2, 3.5), (1.5, 2), (0.5, 1), (0, 0)]

    def sheet(paint, kind, points, toward, back=None):
        """A face that looks toward a side, and the other side of it with the look `back`."""
        looks = (points[1] - points[0]).cross(points[2] - points[0])
        looks = looks if looks.length > 0.01 else (points[2] - points[0]).cross(points[3] - points[0])
        there = toward if looks.dot(toward) > 0 else -toward
        order = points if there is toward else [points[1], points[0], points[3], points[2]]
        w.face(paint, kind, order)
        if back:
            by = looks.normalized() * (0.35 if there is toward else -0.35)
            w.face(*back, [v - by for v in (order[1], order[0], order[3], order[2])])

    for k, ((z0, l0, r0), (z1, l1, r1)) in enumerate(itertools.pairwise(rows)):
        for side, in0, in1 in ((-1, l0, l1), (1, r0, r1)):
            edge, (a0, o0), (a1, o1) = side * half, lips[side][k], lips[side][k + 1]
            sheet("wall", "calm", [at(edge, z0), at(in0, z0), at(in1, z1), at(edge, z1)], -Y)
            lip = [at(in0, z0), at(in0 + side * a0, z0, front - o0), at(in1 + side * a1, z1, front - o1), at(in1, z1)]
            sheet("red", "rust", lip, -Y - X * side, ("wall", "calm"))
            deeper = front + 2.2  # the thickness of the plate, rusty where it broke
            sheet("red", "rust", [at(in0, z0), at(in0, z0, deeper), at(in1, z1, deeper), at(in1, z1)], -X * side)
            sheet("wall", "calm", [at(edge, z0, deep * 0.3), at(edge, z0), at(edge, z1), at(edge, z1, deep * 0.3)], X * side)
    for x0, x1 in ((-half, -12.2), (14.8, half)):  # the band that all plates of the wall wear
        sheet("orange", "calm", [at(x0, 24, front - 0.3), at(x1, 24, front - 0.3), at(x1, 34, front - 0.3), at(x0, 34, front - 0.3)], -Y)
    for z in (22, 50, 78):  # ribs that carried the sheet
        w.box("slate", "steel", (wide - 3, 2.6, 3), frame @ move(0, deep * 0.1, z), cut=0.3)
    if held:
        prop(w, frame @ Vector((8, -1.6, 8)), frame @ Vector((-12, 0.5, 70)), 5.2)


def whole_plate(w, frame, wide, deep, high, top="flat"):
    """A plate of a scrap wall, out of courses with a ledge between them and an orange band. Its top is "flat", or its right
    corner is gone: "cut" by those who built it, or "broken" off, with the bent bars that were inside."""
    w.box("slate", "steel", (wide * 0.98, deep * 0.8, high * 0.8), frame @ move(0, 0, high * 0.4), bare="b")
    floors = [0, 34, 66, *range(98, round(high) - 24, 32)]
    for low, up in itertools.pairwise(floors):
        w.box("wall", "shell", (wide, deep, up - low - 2.4), frame @ move(0, 0, (low + up) / 2 - 1.2), cut=0.8, sides="plain", bare="b")
        w.box("slate", "steel", (wide + 0.6, deep + 2.4, 2.4), frame @ move(0, 0, up - 1.2), cut=0.5)
    w.box("orange", "calm", (wide + 0.5, deep + 0.5, 10), frame @ move(0, 0, 26.6), cut=0.3)
    half, low = wide / 2, floors[-1]
    line = {
        "flat": ((-half, high), (0, high), (half, high)),
        "cut": ((-half, high), (half - 13, high), (half, high - 14)),
        "broken": ((-half, high), (-4, high), (0, high - 9), (4, high - 7), (9, high - 17), (13, high - 14), (half, high - 23)),
    }[top]
    for (x0, z0), (x1, z1) in itertools.pairwise(line):
        for side in (-1, 1):
            y, points = side * deep / 2, [(x0, low), (x1, low), (x1, z1), (x0, z0)]
            w.face("wall", "plain", [frame @ Vector((x, y, z)) for x, z in (points if side < 0 else [points[k] for k in (1, 0, 3, 2)])])
        rim = [frame @ Vector(v) for v in ((x0, -deep / 2, z0), (x1, -deep / 2, z1), (x1, deep / 2, z1), (x0, deep / 2, z0))]
        w.face("red" if top == "broken" and z1 < high else "wall", "rust" if top == "broken" and z1 < high else "calm", rim)
    for x, z in ((-half, line[0][1]), (half, line[-1][1])):
        side = [(x, deep / 2, low), (x, -deep / 2, low), (x, -deep / 2, z), (x, deep / 2, z)]
        w.face("wall", "plain", [frame @ Vector(v) for v in (side if x < 0 else [side[k] for k in (1, 0, 3, 2)])])
    if top == "broken":
        for x, z, long, bend in (
            (1.5, high - 9, 9, 5),
            (6, high - 12, 7, 7),
            (10.5, high - 17, 12, 4),
            (13.5, high - 15, 8, 9),
            (17, high - 21, 7, 8),
        ):
            y = w.random.uniform(-0.3, 0.3) * deep
            p, q = Vector((x, y, z - 1)), Vector((x + 0.6, y * 1.2, z + long * 0.6))
            w.rod("red", frame @ p, frame @ q, 0.55)
            w.rod("red", frame @ q, frame @ (q + Vector((bend * 0.8, w.random.uniform(-4, 4), long * 0.25))), 0.55)


def post(w, x, high, lean):
    """An upright beam behind a steel wall: a web between two flanges, plates across it, and a foot with bolts."""
    here = move(x, 10, high / 2 - 8) @ lean
    w.box("slate", "machine", (2.4, 11, high), here, bare="bt")
    for y in (-5.8, 5.8):
        w.box("slate", "steel", (8, 1.4, high), here @ move(0, y, 0), cut=0.3, bare="b")
    for i in range(int(high // 11)):
        w.box("slate", "calm", (7, 10.4, 0.8), here @ move(0, 0, -high / 2 + 8 + i * 11))
    # Its foot is almost in the sand, or all four stand on it like the feet of a chair.
    w.box("rusted", "rust", (9.6, 2.2, 9), here @ move(0, 5.9, 7.4 - high / 2), cut=0.3)


def girder(w, long, here, posts):
    """A beam across the back of a steel wall: two flanges with a web and plates between them, and at each post a plate with
    eight bolts and rust around it."""
    w.box("slate", "machine", (long, 3, 10), here)
    for z in (-5.4, 5.4):
        w.box("slate", "steel", (long, 9, 1.4), here @ move(0, 0, z), cut=0.3)
    for i in range(int(long // 10)):
        w.box("slate", "calm", (0.8, 7.6, 9.6), here @ move(-long / 2 + 6 + i * 10, 0, 0))
    for x in posts:
        w.box("sage" if x < 0 else "rusted", "steel", (12, 1.2, 13), here @ move(x, 5.1, 0), cut=0.3)
        for dx in (-4.4, 0, 4.4):
            for dz in (-5, 0, 5):
                if dx or dz:
                    w.box("slate", "steel", (1.4, 0.9, 1.4), here @ move(x + dx, 6, dz), cut=0.25)
    for x in (posts[1] + 14, posts[2] + 22):  # a hose that hangs between two clips
        a, b = here @ Vector((x - 9, 5.4, 4)), here @ Vector((x + 9, 5.4, 4))
        low = (a + b) / 2 - Vector((0, -0.6, 6))
        w.pipe("dark", "calm", a, low, 0.7, 2, 5)
        w.pipe("dark", "calm", low, b, 0.7, 2, 5)


def machine_box(w, here):
    """What holds a steel wall up when the ground shakes: a pump with a door, a vent, a lamp and two hoses to the wall."""
    w.box("ochre", "patched", (15, 10, 13), here @ move(0, 0, 6), (0.96, 0.96), cut=0.6, sides="plain", bare="b")
    w.box("slate", "steel", (16.4, 11.4, 2), here @ move(0, 0, 0.6), cut=0.3, bare="b")
    w.box("slate", "vents", (5.4, 0.7, 7), here @ move(-3.8, 5, 6.6), cut=0.2)
    w.box("slate", "steel", (5.2, 0.7, 9), here @ move(3.6, 5, 5.8), cut=0.2)
    w.box("red", "calm", (0.7, 0.8, 1.8), here @ move(1.8, 5.6, 6))
    w.box("light", "calm", (2.2, 0.6, 0.9), here @ move(3.6, 5.1, 11.4))
    w.box("slate", "machine", (9, 6, 2.6), here @ move(0, 0, 13.4), (0.85, 0.85), cut=0.4, bare="b")
    for x in (-5, 5):
        start, bend, end = (here @ Vector(p) for p in ((x, -3, 12), (x * 1.3, -5, 20), (x * 1.6, -9, 26)))
        w.pipe("dark", "calm", start, bend, 1.0, 2, 5)
        w.pipe("dark", "calm", bend, end, 1.0, 2, 5)
    w.block((16, 11, 15), here @ move(0, 0, 7))


def plate_wall(name="PlateWall", torn=2, heights=(150, 124, 160, 132), held=True):
    """A wall that builders put up out of thick plates, standing on its edge on two props, with the ladders and gangways of those
    who take it apart. One plate is torn open, and the prop inside it shows."""
    w = Wreck(name, 21 + torn, Matrix(), 22)
    tops = iter(("broken", "flat", "cut"))
    for i, high in enumerate(heights):
        x, lean = (i - 1.5) * 42, turn(3, "X")
        w.block((42, 20, high), move(x, 3, high / 2 - 8))
        post(w, x - 12, high * 0.86, lean)
        if i == torn:
            torn_plate(w, move(x, 0, -10.4) @ lean, 39, 13, high, held)
        else:
            top = next(tops)
            # The corner that is gone is the one beside a lower plate or the end of the wall.
            flip = turn(180) if i < 3 and heights[i + 1] > high else Matrix()
            whole_plate(w, move(x, 0, -10.4) @ lean @ flip, 39, 13, high, top)
    for z in (38, 96):
        girder(w, 162, move(0, 11 - z * 0.05, z), [(i - 1.5) * 42 - 12 for i in range(4)])
    machine_box(w, move(26, 19, 0))
    for side in (-1, 1):
        prop(w, (side * 50, 60, 0), (side * 44, 9, 100), 7)
        # Under its plate it goes on down, or the plate hangs in the air where the ground falls away.
        w.box("slate", "machine", (16, 14, 26), move(side * 50, 60, -12.2), (0.9, 0.9), cut=0.8)
    w.base = METER
    # Sand that the wind blew against its foot, and behind it up to the bolts of its feet. As small things, each drift goes down to
    # the ground under it: as part of the wall they ended in the air on a slope.
    for x, y, turned, long, wide, high in (
        (-63, -8, 0, 36, 16, 3.4),
        (-24, -8, 4, 30, 14, 2.6),
        (24, -8, -5, 27, 13, 2.8),
        (63, -8, 0, 34, 17, 3.8),
        (-66, 10, 180, 34, 20, 4.8),
        (-34, 10, 172, 32, 24, 4.2),
        (0, 10, 184, 30, 18, 3.6),
        (36, 10, 176, 36, 23, 4.8),
        (72, 10, 180, 32, 19, 4.2),
        (-90, 2, -90, 22, 15, 3.2),
        (90, 3, 90, 24, 16, 3.6),
    ):
        x, y = x / METER[0][0], y / METER[0][0]
        size = Matrix.Diagonal((long / 12, wide / 8.4, high / 12, 1))
        w.put("sand_drift", move(x, y) @ turn(turned) @ size, "ochre")
    for z in (39, 90):  # gangways on its two beams
        rail(w, "ochre", [(-68, 13.6 - z * 0.05, z), (68, 13.6 - z * 0.05, z)])
    scaffold(w, move(-66, -9.6, -3) @ turn(0), 12, 6, 2.2)
    scaffold(w, move(42, -9.8, -3), 9, 4, 2.2)
    car(w, "ochre", move(-20, -20, 0) @ turn(20))
    hut(w, "bone", move(36, 26), 2)
    return w


def plate_wall_2():
    """Another one from the same thing. Its plates have other heights, and nothing holds the torn one."""
    return plate_wall("PlateWall2", 0, (128, 158, 118, 146), False)


def giant_hand():
    """The hand of a giant that fell long before the others. It reaches out of the ground, and people work at its foot."""
    w = Wreck("GiantHand", 22, Matrix(), 22)
    wrist = turn(-7, "Y") @ turn(5, "X")
    for k, (r_, z) in enumerate(((31, 0), (28, 13), (25, 25))):  # what is left of the forearm
        w.tube("slate", "machine", [(r_ - 4, z - 14), (r_ - 4, z + 1)], wrist, 7, 4)
        w.tube("titan" if k != 1 else "ochre", "armor" if k != 1 else "hazard", [(r_, z - 12), (r_, z - 2), (r_ - 2, z)], wrist, 6, 4)
    for a in range(0, 360, 60):
        p = turn(a) @ Vector((24, 0, 0))
        w.pipe("red", "rust", wrist @ Vector((p.x, p.y, 10)), wrist @ Vector((p.x * 0.8, p.y * 0.8, 40)), 2.4, 3, 6)
    w.tube("slate", "machine", [(23, 20), (21, 44)], wrist, 7, 4)
    w.block((54, 54, 40), move(0, 0, 14))
    hand(w, "titan", wrist @ move(0, 0, 30), 78)
    w.block((66, 40, 50), wrist @ move(0, 0, 112))
    w.base = METER
    scaffold(w, move(-26, -30, 0), 9, 6, 2.2)
    for name, x, y, t in (
        ("mast_crane", 40, 26, 210),
        ("cabin", 34, -30, 20),
        ("cabin", 41, -28, 20),
        ("digger", -40, 24, 300),
        ("truck", 20, -44, 190),
    ):
        w.put(name, move(x, y) @ turn(t), "ochre")
    return w


def giant_leg():
    """A leg of the same giant, bent at its knee. A mech of normal size walks under it."""
    w = Wreck("GiantLeg", 24, Matrix(), 22)
    knee = Vector((-6, 0, 96))
    for foot, sizes in (
        (Vector((-84, 0, 2)), ((62, 52, 50, 0.92), (62, 58, 54, 0.9))),
        (Vector((74, 6, 8)), ((58, 46, 44, 0.9), (62, 50, 46, 0.86))),
    ):
        way = foot - knee
        share = way.length / sum(k[0] for k in sizes)
        limb(w, "titan", along(knee, foot), tuple((k[0] * share, *k[1:]) for k in sizes))
    housing(w, Matrix.Translation(knee), 31, 36, ring="ochre", mark="titan_pale")
    w.block((50, 60, 50), Matrix.Translation(knee))
    giant_foot(w, move(80, 7, 31) @ turn(6) @ turn(90) @ turn(90, "X"), 62)
    w.block((74, 58, 26), move(92, 8, 10) @ turn(6))
    for i in range(6):  # torn cables where the hip was
        w.pipe("red", "rust", (-88, -15 + i * 6, 6), (-112 - i % 3 * 7, -22 + i * 9, 1), 1.8, 2, 5)
    w.base = METER
    for name, x, y, t in (
        ("cabin", -10, -40, 0),
        ("cabin", -2, -40, 0),
        ("digger", 20, 38, 200),
        ("dumper", 34, 40, 170),
        ("mast_crane", -34, 40, 330),
    ):
        w.put(name, move(x, y) @ turn(t), "ochre")
    return w


def scrap_heap():
    """A wall of pressed cars on a place of its own, higher than a mech. One end came down into a slope of loose bodies, and the
    crane that takes them away stands over it."""
    w = Wreck("ScrapHeap", 23)
    car_wall(w, -35, 0, 0, 82, 78, 34, True)
    car_slide(w, move(1, 0), 63, 50, 54)
    w.put("digger", move(80, -18) @ turn(158), "ochre")
    w.put("dumper", move(92, 4) @ turn(100), "ochre")
    for x, y, t in ((-30, -28, 20), (58, -30, 80), (34, 36, 150), (-52, 27, 10)):
        car(w, w.random.choice(FREIGHT), move(x, y) @ turn(t))
    return seen(w)


def blast_wall():
    """One side of the walls that come up around a lift (src/server/BlastWalls.luau), like the blast deflectors that rise
    out of the deck of an aircraft carrier. Its top edge is the origin, and it faces -Y. Six panels of 60 studs side by side.
    Most of it stays in the ground for a mech of normal size, so the lower half has larger plates."""
    w = Wreck("BlastWall", 25, Matrix(), 48)
    w.box("slate", "machine", (360, 7, 340), move(0, 0, -174), cut=0.0)
    rows = [(-16, 50), (-68, 50), (-120, 50), (-172, 82), (-256, 84)]  # top edge and height
    for i in range(6):
        x = (i - 2.5) * 60
        for side in (-1, 1):
            back = turn(0 if side < 0 else 180)
            for k, (edge, tall) in enumerate(rows):
                kind = "armor" if side < 0 and k < 3 else "calm"
                w.box("slate", kind, (51, 4, tall - 2), back @ move(x, -3.2, edge - tall / 2), (1, 1), cut=1.2, sides="plain")
            w.box("ochre", "hazard", (58, 5, 13), back @ move(x, -3.4, -7.5), cut=1.0)
    for i in range(7):  # guide rails between the panels, with a cap
        x = (i - 3) * 60 * 0.985
        w.box("slate", "steel", (7, 11, 345), move(x, 0, -172.5), cut=0.8)
        w.box("ochre", "steel", (10, 13, 10), move(x, 0, -5), (0.8, 0.8), cut=1.0)
    w.block((360, 10, 345), move(0, 0, -172.5))
    return w


# What tells players from far away where they are: the material and the color of the ground around each place, and the color of
# its sign, its light and the ring on its two masts. Soot, oil, rust, white dust, dry grass, salt, clay and coal. The colors of the
# ground are darker than they look, like those in arena_ground.luau.
# Critics saw two blue signs side by side and four between red-brown and mustard, and had to read each one (2026-12-26). So the
# harbor is blue, the containers are orange-red, the refinery orange, the power plant yellow, the quarry gray like its stone and
# the antennas a light violet. Two colors are 30 degrees apart on the color wheel, or one is much brighter (tests/siteBeams.luau).
PLACES = {
    "container_yard": ("Cobblestone", "#776C58", "#DC3A10"),
    "power_plant": ("Cobblestone", "#5E503E", "#FFE600"),
    "tank_farm": ("Mud", "#372E26", "#D4104A"),
    "crushed_cars": ("Cobblestone", "#824B29", "#9A2BFF"),
    "quarry": ("Cobblestone", "#6E624C", "#BFC0BA"),
    "town": ("Mud", "#6A6040", "#1FC43A"),
    "harbor": ("Sandstone", "#8E8266", "#1F6BFF"),
    "building_site": ("Sandstone", "#8C623F", "#CC1FB8"),
    "refinery": ("Mud", "#89673D", "#FF9A14"),
    "antennas": ("Cobblestone", "#80756A", "#CDB9FF"),
    "robot_wreck": ("Mud", "#604638", "#8CE61E"),
    "train_wreck": ("Cobblestone", "#704C35", "#14E0A6"),
}
# One large thing in each place wears the same color (`mark_` in draw.py), and so it follows where a place got a new one.
PAINT.update(mark_orange="#BC4526", mark_cyan="#3A67B4", mark_pink="#A83F9C", mark_lilac="#A498CC")
# These send up a beam with gaps, so nobody has to tell orange from orange-red by its color alone.
DASHED = {"refinery", "antennas", "train_wreck", "building_site", "robot_wreck"}


def placed(make):
    """A module with its ground and its masts."""

    def whole():
        w = make()
        material, color, glow = PLACES[make.__name__]
        prints = getattr(w, "prints", ())
        stain(w, material, color, len(make.__name__) * 7 + ord(make.__name__[0]), prints=prints)
        beacons(w, glow, prints, make.__name__ in DASHED)
        return w

    return whole


# What a lift is made of. From the air its concrete and its frame were the palest things in the arena, and ten lifts won over the
# places (2026-12-26). So both are more than a quarter darker than the concrete of the places and the steel
# of the walls, and the concrete has the dust of the ground in it.
PAINT["apron"] = "#594C3B"
PAINT["curb"] = "#474F56"


def broken_slab(w, here, wide, deep, thick=3.0):
    """A slab of old concrete with its inner edge along X at `here`. It reaches `deep` toward -Y, where its edge broke off in teeth."""
    cuts = sorted(w.random.uniform(-0.4, 0.4) for _ in range(w.random.randint(2, 4)))
    line = [(-0.5, w.random.uniform(0.84, 1)), *((c, w.random.uniform(0.76, 1.05)) for c in cuts), (0.5, w.random.uniform(0.84, 1))]
    line = [(x * wide, -y * deep) for x, y in line] + [(wide / 2, 0), (-wide / 2, 0)]
    verts, faces, uvs, round_ = w._mesh("apron", 0.22)
    n, count = len(verts), len(line)
    verts.extend(w.base @ here @ Vector((x, y, z)) for z in (0, -thick) for x, y in line)
    # The concrete of the sheet, a different half of its cell each time.
    left, low, flip = 0.51 + w.random.uniform(0, 0.11), 0.01 + w.random.uniform(0, 0.11), w.random.choice((-1, 1))
    spot = lambda x, y: (left + (0.5 + flip * x / 38 * 0.94) * 0.125, low + min(1, -y / 38) * 0.118)
    faces.append(tuple(range(n, n + count)))
    uvs.append(tuple(spot(x, y) for x, y in line))
    round_.append(False)
    for i in range(count):
        j = (i + 1) % count
        faces.append((n + i, n + count + i, n + count + j, n + j))
        (a, b), (c, d) = spot(*line[i]), spot(*line[j])
        uvs.append(((a, b), (a, b + 0.012), (c, d + 0.012), (c, d)))
        round_.append(False)


def lift_sand(w, here, out, share):
    """Sand that the wind drove over the slabs on one side of a lift, up against its curb, on `share` of the length. It is one soft
    surface that comes up out of the slabs and goes down again under them, so it has no edge and no thickness anywhere."""
    waves = [
        (2 * math.pi / (long * w.random.uniform(0.9, 1.1)), w.random.uniform(0, 6.28), much)
        for long, much in ((170, 1), (83, 0.7), (37, 0.45))
    ]
    xs, ys = np.arange(-216, 217, 6.0), np.arange(-5, 50, 5.0)
    noise = sum(much * np.sin(xs * way + phase) for way, phase, much in waves)
    much = np.clip((noise - np.quantile(noise, 1 - share * 1.7)) / 1.1, 0, 1) ** 0.8
    a, b, c, d = (w.random.uniform(0, 6.28) for _ in range(4))
    x, y = np.meshgrid(xs, ys, indexing="ij")
    out_ = np.clip(y, 0, None)
    # Waves of several sizes cut its border into tongues, and a little of it lies in the groove behind the curb nearly everywhere.
    ripple = 0.55 * np.sin(x * 0.21 + y * 0.13 + a) * np.sin(y * 0.24 - x * 0.05 + b) + 0.4 * np.sin(x * 0.47 - y * 0.2 + c) * np.sin(
        y * 0.41 + d
    )
    high = np.maximum(-1.9 + much[:, None] * (5.6 - 0.1 * out_), 1.5 + 0.9 * np.sin(x * 0.043 + d) - 0.24 * out_) + ripple
    # It lies on the slope of the curb and never on its lamps, and past the slabs it goes under the ground.
    high = np.minimum(high, 3.3 - 0.06 * out_) - np.clip(y - 30, 0, None) * 0.2
    high -= np.clip(np.abs(x) - 192, 0, None) * 0.3  # and at the corners, where its last row stuck up like paper
    keep = np.maximum.reduce([high[:-1, :-1], high[1:, :-1], high[:-1, 1:], high[1:, 1:]]) > -1.0
    used, points, faces = {}, [], []
    for i, j in zip(*np.nonzero(keep)):
        four = []
        for a, b in ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)):
            if (a, b) not in used:
                used[a, b] = len(points)
                points.append(here @ Vector((x[a, b], -out - y[a, b], max(high[a, b], -4.0))))
            four.append(used[a, b])
        faces.append(tuple(four))
    if faces:
        w.flat("sand", points, faces, True)


def pebble(w, paint, look, at, size):
    """A broken stone, `size` studs long, a third of it in the ground: two rings of corners and a top that is nearly flat."""
    turned, count = w.random.uniform(0, 6.28), 6
    long = w.random.uniform(0.6, 0.85)
    verts, faces, uvs, round_ = w._mesh(paint, 0.0)
    n = len(verts)
    for far, up in ((0.5, -0.25), (0.54, 0.16), (0.33, 0.42)):
        for k in range(count):
            a, r = k * 2 * math.pi / count, far * size * w.random.uniform(0.82, 1.16)
            p = turn(math.degrees(turned)) @ Vector((math.cos(a) * r, math.sin(a) * r * long, (up + w.random.uniform(-0.05, 0.05)) * size))
            verts.append(w.base @ (Vector(at) + p))
    a, b, c, d = w._rect(look, 2, 2)
    for ring in (0, count):
        for k in range(count):
            j = (k + 1) % count
            faces.append((n + ring + k, n + ring + j, n + ring + count + j, n + ring + count + k))
            uvs.append(((a, b), (c, b), (c, d), (a, d)))
            round_.append(False)
    faces.append(tuple(range(n + 2 * count, n + 3 * count)))
    uvs.append(tuple(((a + c) / 2 + (c - a) / 2 * math.cos(k), (b + d) / 2 + (d - b) / 2 * math.sin(k)) for k in range(count)))
    round_.append(False)


def tuft(w, at, high):
    """Dry grass: blades that bend outward from one spot, each with three sides, so it shows from everywhere."""
    for k in range(w.random.randint(9, 13)):
        way = turn(k * 137.5 + w.random.uniform(-20, 20))
        long, out = high * w.random.uniform(0.55, 1), w.random.uniform(0.25, 0.75)
        root = Vector(at) + way @ Vector((w.random.uniform(0.1, 0.9), 0, -0.6))
        middle_, tip = root + way @ Vector((out * long * 0.3, 0, long * 0.6)), root + way @ Vector((out * long, 0, long * 0.95))
        thick = 0.3 * w.random.uniform(0.7, 1.2)
        ring = [way @ Vector((math.cos(a) * thick, math.sin(a) * thick, 0)) for a in (0, 2.1, 4.2)]
        for i in range(3):
            a, b = ring[i], ring[(i + 1) % 3]
            w.piece("old_ochre", [root + a, root + b, middle_ + b * 0.8, middle_ + a * 0.8], CLEAN)
            w.piece("old_ochre", [middle_ + a * 0.8, middle_ + b * 0.8, tip + b * 0.12, tip + a * 0.12], CLEAN)


def lift_frame(kind):
    """What a lift is set into: a steel frame around its shaft, 3.6 studs high, with a dark gap around the plate, locks at its
    corners and a lamp every 40 studs that looks at the plate, and around it slabs of concrete that go under in the sand. Helicopter decks are built
    this way (https://en.wikipedia.org/wiki/Helipad). Nothing collides with it. Drawn in studs of the game: the shaft is 360
    wide, and a lift doesn't grow with the map. There are three, with their own slabs and sand, because players see the edge
    of their lift in every match."""
    w = Wreck(f"LiftFrame{kind}", 30 + kind, Matrix.Scale(1 / GROW, 4), 12)
    shaft, lid, out, count = 180, 183, 200, 9
    for side in range(4):
        here = turn(side * 90)
        put = lambda paint, kind, size, x, y, z, **more: w.box(paint, kind, size, here @ move(x, -y, z), bare="b", **more)
        # The gap, on the steel that the frame stands on.
        w.face(
            "dark",
            "steel",
            [here @ Vector(p) for p in ((-lid, -lid, 0.3), (lid, -lid, 0.3), (shaft - 1, 1 - shaft, 0.3), (1 - shaft, 1 - shaft, 0.3))],
        )
        for i in range(count):
            x, long = (i - (count - 1) / 2) * 40, 40
            stripes = i in (0, count - 1)
            # The flat part, where the walls come out, and the curb behind it with its slope toward the sand.
            put("ochre" if stripes else "curb", "hazard" if stripes else "steel", (long - 1.2, 8, 3), x, lid + 4, 1.0, cut=0.5)
            put("curb", "calm", (long - 1.2, 12, 5), x, lid + 14, 1.1, taper=(1, 0.62), shift=(0, 2.2), cut=0.6)
            if i < count - 1:  # a lamp over each joint
                put("curb", "steel", (7, 6.4, 2.2), x + 20, lid + 11.4, 4.2, taper=(0.8, 0.8), cut=0.3)
                # Its glass looks at the plate. On top it was a white dot from the air, and thirty of them drew a square.
                put("light", "calm", (4.4, 0.7, 1.5), x + 20, lid + 8.3, 4.4)
            for dx in (-13, 13):
                put("curb", "steel", (2.2, 2.2, 0.9), x + dx, lid + 4, 2.8, taper=(0.7, 0.7))
        # The lock where the two doors meet.
        if side % 2 == 0:
            put("ochre", "steel", (26, 15, 5), 0, lid + 9, 2.6, taper=(0.86, 0.8), cut=0.8)
            put("curb", "machine", (15, 10, 3), 0, lid + 8, 6.2, taper=(0.8, 0.8), cut=0.5)
        # The corner: a block with a pin that turns.
        corner = here @ move(out - 9, 9 - out)
        w.box("ochre", "calm", (22, 22, 7), corner @ move(0, 0, 2.2), (0.84, 0.84), cut=1.0, bare="b")
        w.box("curb", "machine", (15, 15, 2), corner @ move(0, 0, 6.4), (0.9, 0.9), cut=0.5, bare="b")
        w.box("curb", "steel", (13, 4.4, 2.6), corner @ move(0, 0, 8.2) @ turn(45), (0.9, 0.8), cut=0.4, bare="b")
        # Slabs of concrete that sink into the sand with their broken outer edges, and none where the sand took them.
        seam = []  # where they end
        for i in range(11):
            x, wide = (i - 5) * 38, 37
            deep = w.random.uniform(20, 38)
            if w.random.random() < 0.1:
                seam.append((x, 6))
                continue
            seam.append((x, deep))
            # Its inner edge lies a little under the curb, and its outer one goes under.
            lies = here @ move(x + w.random.uniform(-0.5, 0.5), -out - 2.5, w.random.uniform(0.7, 1.2))
            lies = lies @ turn(math.degrees(math.atan2(w.random.uniform(1.2, 2.2), deep)), "X") @ turn(w.random.uniform(-1, 1))
            if w.random.random() < 0.35:  # broken in two
                cut = w.random.uniform(-0.2, 0.2) * wide
                broken_slab(w, lies @ move((cut - wide / 2) / 2 - 0.4, 0, 0), wide / 2 + cut - 0.4, deep)
                aside = lies @ move((cut + wide / 2) / 2 + 0.4, 0, -0.5) @ turn(w.random.uniform(-2.5, 2.5))
                broken_slab(w, aside, wide / 2 - cut - 0.4, deep * w.random.uniform(0.7, 1.1))
            else:
                broken_slab(w, lies, wide, deep)
        lift_sand(w, here, out, (0.16, 0.24, 0.33)[kind - 1])
        # What hides the line where concrete, sand and ground meet: stones of 1 to 4 studs and dry grass.
        for k in range(24):
            x, deep = seam[(k * 7) % len(seam)] if k % 3 == 0 else (x, deep)  # three of them lie together
            size = w.random.uniform(2.4, 4.4) if k % 3 == 0 else w.random.uniform(1, 2.6)
            p = here @ Vector((x + w.random.gauss(0, 7), -(out + 3 + deep * 0.85 + w.random.gauss(0, 2.5)), 0))
            # Red ones: no paint reaches the rust of the sheet, so they need no mesh of their own.
            paint, look = w.random.choice((("apron", "concrete"), ("apron", "concrete"), ("ochre", "rust")))
            pebble(w, paint, look, p, size)
        for _ in range(4):
            x, deep = w.random.choice(seam)
            tuft(
                w,
                here @ Vector((x + w.random.uniform(-19, 19), -(out + 4 + deep * 0.85 + w.random.uniform(-1, 5)), 0)),
                w.random.uniform(4.5, 8),
            )
    # The color of the sand around a lift, a step darker: a part shows paler than the ground in the same color.
    # Measured in pictures of the game on 2026-12-26: with #A57F57 it was still a tenth brighter and grayer than the ground, and from
    # the air #9D744B was, too.
    w.ground = {"material": "Sand", "color": "#8C6741"}
    repaint(w, "sand", "stain")
    return w


MODULES = {
    f.__name__: placed(f)
    for f in (
        container_yard,
        power_plant,
        tank_farm,
        crushed_cars,
        quarry,
        town,
        harbor,
        building_site,
        refinery,
        antennas,
        robot_wreck,
        train_wreck,
    )
}
FIXED = {f.__name__: f for f in (fallen_giant, plate_wall, giant_hand, scrap_heap, giant_leg, plate_wall_2, fallen_plate, fallen_rib)}
FIXED.update({f"lost_mech_{kind}": functools.partial(lost_mech, kind) for kind in range(1, 6)})
FIXED.update({f"road_scrap_{kind}": functools.partial(grown.scrap, kind) for kind in (1, 2, 3)})
WALL = {blast_wall.__name__: blast_wall}


# The ground is level in a circle of this radius around the middle of a module.
LEVEL = 285


def shapes(wreck):
    """Every solid box of a wreck, those of its rocks included."""
    return wreck.solid + [box for rock in wreck.rocks if rock[0] != "Track" for box in solids(*rock)]


def reach(wreck):
    """How far from the middle a module stands on the ground or has a place for Scrap."""
    far = [Vector(p).xy.length for p in wreck.spots]
    for box in shapes(wreck):
        x, y, z = (v / 2 for v in box["size"])
        round_ = box["shape"] == "Cylinder"
        sides = (
            [turn(a) @ Vector((x, 0, 0)) for a in range(0, 360, 15)]
            if round_
            else [Vector((i * x, j * y, 0)) for i in (-1, 1) for j in (-1, 1)]
        )
        corners = [box["frame"] @ (p + Vector((0, 0, k * z))) for p in sides for k in (-1, 1)]
        low = min(p.z for p in corners)
        if low < 14:
            far += [p.xy.length for p in corners if p.z < low + 4]
    return max(far)


# --- the ground of the small groups ---------------------------------------------------------------------------------------
# What stands beside the lifts (KITS in arena_places.py) stood on clean sand like toys. Each group gets a yard under it, which is
# always there, and sand that leans on its large pieces.


def dune(w, long, wide, high, tail, seed):
    """A drift of sand in meters, with its crest along X and its slip face toward +Y, where a wall holds it up. `tail` bends its
    ends away from the wall. Past its edge it goes on down at the slope that sand lies at, so on a slope of the ground it never ends
    in the air. It is drawn far too high and always stands at less than half of that: what is this low already, no mech stamps
    flat (src/shared/SmallThings.luau)."""
    dice, count, rings = random.Random(seed), 30, (0.22, 0.45, 0.66, 0.84, 1.0)
    a, b, c = (dice.uniform(0, 6.28) for _ in range(3))
    points = [Vector((0, 0, high))]
    for r in rings:
        for i in range(count):
            t = 2 * math.pi * i / count
            # Tongues of several sizes in its border, more in front than at the wall.
            torn = 1 + (0.13 * math.sin(3 * t + a) + 0.1 * math.sin(5 * t + b) + 0.06 * math.sin(9 * t + c)) * r
            x, y = math.cos(t) * r * torn * long / 2, math.sin(t) * r * torn
            y *= wide * (0.3 if y > 0 else 0.7)
            y -= tail * (2 * x / long) ** 2
            along_ = max(0.0, 1 - r**2.3) ** (1.1 if math.sin(t) > 0 else 1.6)
            points.append(Vector((x, y, high * along_ * (1 + 0.1 * math.sin(2 * t + b)))))
    edge = len(points) - count
    for p in points[edge : edge + count]:  # about 35 degrees at the steel walls, where it stands widest and pours over an edge
        out = Vector((p.x, p.y + tail * (2 * p.x / long) ** 2, 0)).normalized()
        points.append(p + out * 11 + Vector((0, 0, -62)))
    faces = [(0, 1 + i, 1 + (i + 1) % count) for i in range(count)]
    for k in range(len(rings)):
        for i in range(count):
            j, n = (i + 1) % count, 1 + k * count
            faces.append((n + i, n + count + i, n + count + j, n + j))
    w.flat("sand", points, faces, True)


def sand_drift(w):
    """Sand against a wall."""
    dune(w, 12, 8.4, 12, 0.0, 3)


def sand_tail(w):
    """Sand in the lee of something narrow, with two horns."""
    dune(w, 12, 6.4, 12, 2.6, 8)


PROPS.update({f.__name__: f for f in (sand_drift, sand_tail)})


def cut_off(outline, p, way):
    """The part of an outline on the side of the line through p that `way` points to."""
    kept = []
    for a, b in itertools.pairwise([*outline, outline[0]]):
        here, there = (a - p).dot(way), (b - p).dot(way)
        if here >= 0:
            kept.append(a)
        if here * there < 0:
            kept.append(a.lerp(b, here / (here - there)))
    return kept


def shard(w, outline, thick, frame):
    """One piece of a broken slab of concrete, with its worn edges cut."""
    n, looks = len(outline), w._rect("concrete", 11, 11)
    a, b, c, d = looks
    spot = lambda p: (a + (c - a) * min(1, max(0, 0.5 + p.x / 13)), b + (d - b) * min(1, max(0, 0.5 + p.y / 13)))
    verts, faces, uvs, round_ = w._mesh("old_paving", 0.12)
    start = len(verts)
    verts.extend(w.base @ frame @ Vector((p.x, p.y, z)) for z in (0, -thick) for p in outline)
    faces.append(tuple(range(start, start + n)))
    uvs.append(tuple(spot(p) for p in outline))
    round_.append(False)
    for i in range(n):
        j = (i + 1) % n
        faces.append((start + i, start + n + i, start + n + j, start + j))
        (u, v), (x, y) = spot(outline[i]), spot(outline[j])
        uvs.append(((u, v), (u, v + 0.02), (x, y + 0.02), (x, y)))
        round_.append(False)


def shattered(w, x, y, turned, long, wide, cuts, gone=0.0):
    """A slab of a yard that something heavy fell on: it broke along a few lines, and each part sank or tipped on its own. The parts
    at its corners are gone more often. Gives the middle of each part that is still there."""
    dice, parts = w.random, [[Vector((i * long / 2, j * wide / 2)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]
    for _ in range(cuts):
        p, a = Vector((dice.uniform(-0.3, 0.3) * long, dice.uniform(-0.3, 0.3) * wide)), dice.uniform(0, math.pi)
        way = Vector((math.cos(a), math.sin(a)))
        parts = [half for part in parts for half in (cut_off(part, p, way), cut_off(part, p, -way)) if len(half) > 2]
    here, left = move(x, y) @ turn(turned), []
    for part in parts:
        middle_ = sum(part, Vector((0, 0))) / len(part)
        size = max((q - middle_).length for q in part)
        edge = abs(middle_.x) / long + abs(middle_.y) / wide
        if size < 1.1 or dice.random() < gone * edge * 2:
            continue
        # A crack around each part, and a corner or two that crumbled.
        part = [middle_ + (q - middle_) * (1 - min(0.3, dice.uniform(0.25, 0.7) / size)) for q in part]
        part = [q - middle_ for q in part]
        lies = turn(dice.uniform(-5, 5), "X") @ turn(dice.uniform(-5, 5), "Y") @ turn(dice.uniform(-4, 4))
        shard(w, part, 1.5, here @ move(middle_.x, middle_.y, dice.uniform(0.75, 1.5)) @ lies)
        left.append(here @ Vector((middle_.x, middle_.y, 1.2)))
    return left


def earth_of(w, long, wide, ruts_):
    """Dark, trampled earth, a low hump with a torn border that dips under the sand around it. `ruts_` are the ways that wheels
    took through it, each as three points."""
    dice, cell = w.random, 1.5
    a, b, c, d = (dice.uniform(0, 6.28) for _ in range(4))
    ways_ = []
    for p, q, r in ruts_:
        p, q, r = Vector(p), Vector(q), Vector(r)
        ways_.append([p * (1 - t) ** 2 + q * 2 * t * (1 - t) + r * t * t for t in np.linspace(0, 1, 40)])
    count = int(long * 0.62 / cell), int(wide * 0.62 / cell)

    def high(x, y):
        t = math.atan2(y / wide, x / long)
        torn = 1 + 0.13 * math.sin(2 * t + a) + 0.12 * math.sin(3 * t + b) + 0.09 * math.sin(7 * t + c) + 0.05 * math.sin(13 * t + d)
        far = 2 * math.hypot(x / long, y / wide) / torn
        up = 0.95 * (1 - min(far, 1.3) ** 3) + 0.16 * math.sin(x * 0.5 + a) * math.sin(y * 0.62 + b) * (far < 1)
        up += dice.uniform(-0.1, 0.1) * (far < 0.9)
        for way in ways_:
            near = min((Vector((x, y)) - p).length for p in way)
            up += (-0.5 if 0.7 < near < 2.3 else 0.22 if near < 3.6 else 0) * (far < 0.9)
        return max(up, -1.6), far

    used, points, faces = {}, [], []
    grid = {(i, j): high(i * cell, j * cell) for i in range(-count[0], count[0] + 1) for j in range(-count[1], count[1] + 1)}
    for i, j in grid:
        four = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if any(k not in grid for k in four) or min(grid[k][1] for k in four) > 1.12:
            continue
        for k in four:
            if k not in used:
                used[k] = len(points)
                points.append(Vector((k[0] * cell, k[1] * cell, grid[k][0])))
        faces.append(tuple(used[k] for k in four))
    w.flat("stain", points, faces, True)


def torn_sheet(w, x, y, turned, long, wide, curl):
    """A plate of steel that was ripped off something, bent up at one end, with a rib on its back."""
    here, z, lean = move(x, y) @ turn(turned), 0.7, 6.0
    p = Vector((-long / 2, 0, z))
    for k in range(4):
        way = Vector((math.cos(math.radians(lean)), 0, math.sin(math.radians(lean))))
        part = long / 4
        middle_ = here @ Matrix.Translation(p + way * part / 2) @ turn(-lean, "Y")
        w.box("rusted", "rust", (part * 1.03, wide * (1 - 0.12 * k * (k % 2)), 0.24), middle_, (1, 1), cut=0.05)
        w.box("rusted", "steel", (part, 0.3, 0.5), middle_ @ move(0, wide * 0.28, 0.3))
        p, lean = p + way * part, lean + curl
    w.rod("rusted", here @ (p + Vector((0, -wide * 0.3, 0))), here @ (p + Vector((0.9, -wide * 0.4, 0.8))), 0.12)


def group_yard(kind):
    """The yard under a small group: trampled earth 1.5 times as wide as the group, slabs that broke under it, and what broke off.
    Drawn in meters. It is only looked at, so nothing in it is solid."""
    w = Wreck(f"GroupYard{kind}", 80 + kind)
    long, wide, ruts_, slabs = (
        (66, 48, [((-36, -20), (-6, -16), (36, -26))], ((-9, 3, 8, 27, 17, 5), (15, 6, -14, 17, 13, 4))),
        (60, 52, [((-14, -34), (-4, -8), (-34, 14))], ((6, 6, -24, 30, 15, 5), (-15, -8, 12, 14, 12, 3))),
        (70, 46, [((-38, 4), (0, -17), (36, -12))], ((-14, 8, 30, 18, 15, 4), (9, -1, 4, 24, 14, 5), (24, 12, 40, 11, 10, 2))),
    )[kind - 1]
    earth_of(w, long, wide, ruts_)
    dice, left = w.random, []
    for x, y, turned, *size, cuts in slabs:
        left += shattered(w, x, y, turned, *size, cuts, 0.55)
    for p in left[::2]:  # the steel that was in the concrete
        for k in range(dice.randint(2, 4)):
            way = turn(dice.uniform(0, 360)) @ Vector((1, 0, 0.25))
            q = p + way * dice.uniform(1.5, 4) - Vector((0, 0, 0.6))
            w.rod("rusted", q, q + way * dice.uniform(1.2, 2.6) + Vector((0, 0, dice.uniform(0.2, 1.6))), 0.13)
    for k in range(17):  # pieces of all sizes, close together where something came down and few farther out
        a, far = dice.uniform(0, 6.28), dice.uniform(0.25, 0.95) ** 0.8
        x, y, size = math.cos(a) * far * long * 0.47, math.sin(a) * far * wide * 0.47, dice.uniform(0.8, 3.0) * (1.2 - 0.5 * far)
        lies = move(x, y, 0.75 * (1 - far**3) + size * 0.16) @ turn(dice.uniform(0, 180))
        lies = lies @ turn(dice.uniform(-32, 32), "X") @ turn(dice.uniform(-32, 32), "Y")
        if k % 3 == 2:
            w.bar("rusted", "steel", lies @ Vector((-size * 1.2, 0, 0)), lies @ Vector((size * 1.2, 0, 0.3)), 0.45, 0.3)
        else:
            shard(
                w,
                [q.to_2d() * size * dice.uniform(0.75, 1.1) for q in (X, X * 0.3 + Y * 0.8, Y * 0.6 - X * 0.8, -X - Y * 0.3, -Y * 0.8)],
                size * 0.8,
                lies,
            )
    for x, y, turned, size, curl in (
        ((-25, -9, 30, 7, 14), (22, -14, 200, 5, 22), (3, 17, 80, 6, 10)),
        ((21, -13, 150, 7.5, 12), (-24, 8, 330, 5.5, 20)),
        ((-24, -10, 70, 6.5, 18), (27, -6, 310, 7.5, 10), (0, -17, 185, 4.5, 24)),
    )[kind - 1]:
        torn_sheet(w, x, y, turned, size, size * 0.55, curl)
    return w


# --- out of Blender ---------------------------------------------------------------------------------------------------

# Roblox takes at most 20,000 triangles in one mesh, and a part of at most 2,048 studs.
MOST, LONGEST = 19000, 2000
# The arena is designed on a map of 6,400 studs across and stands in the game this many times as large.
GROW = 2.5


def flat(v):
    """From Blender's axes to Roblox's, where y is up."""
    return (v[0], v[2], -v[1])


def triangles(thing):
    """The corners of a finished object: places, normals, places on the sheet, and three corners for each triangle."""
    bpy.context.view_layer.update()
    mesh = thing.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    uv = mesh.uv_layers.active.data
    corners, list_ = {}, []
    for t in mesh.loop_triangles:
        if any(mesh.corner_normals[corner].vector.length < 0.5 for corner in t.loops):
            continue  # a splinter without a side that faces anywhere, which Studio doesn't take
        three = []
        for corner in t.loops:
            p = flat(mesh.vertices[mesh.loops[corner].vertex_index].co)
            n = flat(mesh.corner_normals[corner].vector)
            key = tuple(round(v, 3) for v in p) + tuple(round(v, 2) for v in n) + tuple(round(v, 5) for v in uv[corner].uv)
            three.append(corners.setdefault(key, len(corners)))
        if len(set(three)) == 3:
            list_.append(three)
    keys = list(corners)
    return [k[:3] for k in keys], [k[3:6] for k in keys], [k[6:8] for k in keys], list_


def pieces(wreck, grow, join=False):
    """The meshes of a wreck, as (name, paint, places, normals, uvs, triangles), `grow` times as large. A paint with too
    many triangles gets several, and so does one that is too long for a part. With `join`, small parts of a long one that fit
    into one mesh become one."""
    for paint, things in wreck.objects().items():
        places, normals, uvs, list_ = [], [], [], []
        for thing in things:
            p, n, u, t = triangles(thing)
            list_ += [[len(places) + i for i in three] for three in t]
            places, normals, uvs = places + [tuple(v * grow for v in q) for q in p], normals + n, uvs + u
        parts = [list_]
        while any(len(part) > MOST or max(sides(places, part)) > LONGEST for part in parts):
            parts = [half for part in parts for half in halves(places, part)]
        if max(sides(places, list_)) <= LONGEST:  # no more meshes than it needs
            parts = shared_out(places, list_, math.ceil(len(list_) / MOST))
        elif join:
            parts = joined(places, parts)
        for k, mine in enumerate(parts):
            used = {i: m for m, i in enumerate(dict.fromkeys(i for three in mine for i in three))}
            pick = lambda values: [values[i] for i in used]
            name = f"{wreck.name}_{paint}" + (str(k + 1) if len(parts) > 1 else "")
            yield name, paint, pick(places), pick(normals), pick(uvs), [[used[i] for i in three] for three in mine]


def sides(places, part):
    """How long the box around some triangles is along each axis."""
    used = {i for three in part for i in three}
    return [max(places[i][k] for i in used) - min(places[i][k] for i in used) for k in range(3)]


def joined(places, parts):
    """The same parts in fewer meshes: the smallest go into others as long as the mesh isn't too long or too large."""
    done = []
    for part in sorted(parts, key=len, reverse=True):
        for k, other in enumerate(done):
            if len(other) + len(part) <= MOST and max(sides(places, other + part)) <= LONGEST:
                done[k] = other + part
                break
        else:
            done.append(part)
    return done


def shared_out(places, part, count):
    """Cuts some triangles across their longest side into as many equal parts as there are in `count`, each in one place."""
    if count < 2:
        return [part]
    long_ = sides(places, part)
    k = long_.index(max(long_))
    ordered, cut = sorted(part, key=lambda three: sum(places[i][k] for i in three)), len(part) * (count // 2) // count
    return shared_out(places, ordered[:cut], count // 2) + shared_out(places, ordered[cut:], count - count // 2)


def halves(places, part):
    """Cuts some triangles across their longest side, if they are too long or too many for one mesh."""
    long_ = sides(places, part)
    if len(part) <= MOST and max(long_) <= LONGEST:
        return [part]
    k = long_.index(max(long_))
    middle = lambda three: sum(places[i][k] for i in three) / 3
    if long_[k] <= LONGEST:
        ordered = sorted(part, key=middle)
        return [ordered[: len(part) // 2], ordered[len(part) // 2 :]]
    # Slabs of the same length, so a long thing gets as few meshes as it can.
    low, count = min(places[i][k] for three in part for i in three), math.ceil(long_[k] / LONGEST)
    slabs = [[] for _ in range(count)]
    for three in part:
        slabs[min(count - 1, int((middle(three) - low) / long_[k] * count))].append(three)
    return [slab for slab in slabs if slab]


def frame(matrix):
    """A place and a turn for CFrame.new: x, y, z and the nine numbers of its rotation."""
    axes = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))
    turned = axes @ matrix.to_3x3().normalized() @ axes.transposed()
    return [round(v, 4) for v in (*flat(matrix.translation), *turned[0], *turned[1], *turned[2])]


# What a shot hits, for the sound and the sparks. Everything else is metal.
CONCRETE = {"Quarry"}


def filler(block):
    """A block that closes a low gap under what always stands in the arena, as wrecks.luau takes it."""
    x, y, z = (side * GROW for side in block["size"])
    at = frame(block["frame"])
    return {"size": [round(x, 2), round(z, 2), round(y, 2)], "at": [round(v * GROW, 2) for v in at[:3]]}


def describe(wreck, grow):
    """What Roblox has to know besides the meshes: the solid shapes, the places for Scrap, and where the small things and the
    rocks and the hills stand. Those have meshes of their own, which every wreck shares."""
    scale = lambda box: box["frame"].to_scale()[0] * grow

    def place(matrix):
        at = frame(matrix)
        return [round(v * grow, 4) for v in at[:3]] + at[3:]

    def stands(name, matrix, paint=None):
        """A shared piece: where it is, how much it is stretched along each of its sides, and the color it was given."""
        x, y, z = (round(column.length, 3) for column in matrix.to_3x3().col)
        more = {"scale": [x, z, y]} if (x, y, z) != (1, 1, 1) else {}
        return {"piece": name, "at": place(matrix), **more, **({"paint": paint} if paint else {})}

    return {
        "name": wreck.name,
        "material": "Concrete" if wreck.name in CONCRETE else "Metal",
        "solid": [
            {"shape": b["shape"], "size": [round(b["size"][i] * scale(b), 2) for i in (0, 2, 1)], "at": place(b["frame"])}
            for b in wreck.solid
        ],
        "scrap": [[round(v * grow, 1) for v in flat(p)] for p in wreck.spots],
        "small": [stands(name, at @ BASE, paint) for name, at, paint in wreck.props],
        **({"ground": wreck.ground} if wreck.ground else {}),
        **({"beam": {"at": place(Matrix.Translation(wreck.beam[0]))[:3], **wreck.beam[1]}} if wreck.beam else {}),
        "rocks": [stands(name, at @ Matrix.Diagonal((*size, 1))) for name, at, size in wreck.rocks]
        + [stands(name, at) for name, at in wreck.hills],
    }


# The small things are drawn in meters, and their meshes are in studs of the map.
BASE = METER.inverted()


def stone(rock):
    """What Roblox has to know about a rock, a group of stones or a footprint, and its meshes: its layers, and the pale parts that face
    up. A block that just broke off a cliff has neither: on so small a rock they look like stains."""
    group = {"Tra": "track", "Rub": "rubble"}.get(rock.name[:3], "rock")
    things = strata(rock) if group == "rock" and rock.name[:5] != "Cliff" else [(rock, None)]
    meshes = []
    for thing, paint in things:
        places, *rest = triangles(thing)
        meshes.append((thing.name, paint, [tuple(v * GROW for v in p) for p in places], *rest))
    return {"group": group, "name": rock.name, "material": "Rock", "solid": [], "scrap": []}, meshes


def build():
    """Every model of the arena as (what Roblox has to know, its meshes). First what the wrecks share: the small things, which
    nothing collides with, and the rocks to hide behind. The rocks have no solid shapes: they collide as they are."""
    for name in PROPS:
        about = {"group": "small", "name": name, "material": "Metal", "solid": [], "scrap": [], "falls": name in FALLS}
        yield about, list(pieces(made(name), GROW))
    for rock in rocks():
        yield stone(rock)
    for name in HILLS:  # their solid boxes are in the places that have them
        about = {"group": "hill", "name": name, "material": "Metal", "solid": [], "scrap": []}
        yield about, list(pieces(car_hill(name), GROW))
    for group, wrecks in (("module", MODULES), ("fixed", FIXED), ("wall", WALL)):
        for make in wrecks.values():
            wreck = make()
            if group == "module":
                off_rocks(wreck)
            if group == "module" and reach(wreck) > LEVEL:
                raise ValueError(f"{wreck.name} reaches {reach(wreck):.0f} studs from its middle, over the edge of the level ground")
            loose = hanging(wreck, [mesh[1:3] for mesh in hill_meshes(wreck)]) if group == "module" else []
            if loose:
                raise ValueError(f"{wreck.name} has something that hangs in the air: {loose}")
            if group == "module":  # what always stands is on open ground, and arena_places.py closes its gaps
                wreck.solid += low_gaps.fillers(shapes(wreck))
                if low_gaps.left(shapes(wreck)):
                    raise ValueError(f"{wreck.name} has a gap that a small mech gets stuck in")
            # The walls come up around a lift, and the lifts keep their size.
            grow = 1 if group == "wall" else GROW
            yield {"group": group, **describe(wreck, grow)}, list(pieces(wreck, grow))
    for rock in boulders() + cliff_blocks() + scatter():
        yield stone(rock)
    for name, things in grown.plants():
        meshes = []
        for thing, _ in things:
            places, *rest = triangles(thing)
            meshes.append((thing.name, None, [tuple(v * GROW for v in p) for p in places], *rest))
        colors = [color for _, color in things]
        yield {"group": "plant", "name": name, "material": "Grass", "solid": [], "scrap": [], "colors": colors}, meshes
    for kind in (1, 2, 3):
        frame_ = lift_frame(kind)
        yield {"group": "mark", **describe(frame_, GROW)}, list(pieces(frame_, GROW))
    for kind in (1, 2, 3):
        yard_ = group_yard(kind)
        yield {"group": "mark", **describe(yard_, GROW)}, list(pieces(yard_, GROW))
    for name, things in tracks.marks():
        meshes = []
        for thing, paint in things:
            places, *rest = triangles(thing)
            meshes.append((thing.name, paint, [tuple(v * GROW for v in p) for p in places], *rest))
        yield {"group": "mark", "name": name, "material": "Ground", "solid": [], "scrap": []}, meshes


def save(path, meshes):
    """Writes the meshes of a model into one .glb, for `lune run models`."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for title, _, places, normals, uvs, list_ in meshes:
        mesh = bpy.data.meshes.new(title)
        mesh.from_pydata([(x, -z, y) for x, y, z in places], [], list_)
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", [v for three in list_ for i in three for v in uvs[i]])
        mesh.shade_smooth()
        mesh.normals_split_custom_set_from_vertices([(x, -z, y) for x, y, z in normals])
        thing = bpy.data.objects.new(title, mesh)
        bpy.context.scene.collection.objects.link(thing)
        thing.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_materials="NONE")


def middle(places):
    """The middle of the box around a mesh, which is where Roblox puts the mesh's own middle."""
    return [round((min(axis) + max(axis)) / 2, 3) for axis in zip(*places)]


def entry(about, meshes, folder):
    """Saves the meshes of a piece, and gives what the list says about it."""
    size = "large" if about["group"] != "rock" else "small" if len(meshes) < 3 else "medium"
    save(os.path.join(folder, "map", size, about["name"] + ".glb"), meshes)
    about["meshes"] = [{"name": m[0], "paint": m[1], "middle": middle(m[2])} for m in meshes]
    for mesh, color in zip(about["meshes"], about.pop("colors", ())):
        mesh.update(material="Fabric", color=color)
    for mesh in about["meshes"]:
        if mesh["paint"] == "tier":
            mesh.update(material="Neon", colors=SECTORS)
        elif mesh["paint"] == "flag":
            mesh.update(material="Fabric", colors=FLAGS)
        elif mesh["paint"] == "pale":
            mesh.update(material="Fabric", color=PRINT)
        elif mesh["paint"] in LIGHTS:
            mesh.update(material="Neon", color=LIGHTS[mesh["paint"]])
    print(about["name"], len(meshes), "meshes", sum(len(m[5]) for m in meshes), "triangles", len(about["solid"]), "solid shapes")
    return about


def main(folder):
    # It draws with the functions of this file, so this file can't take it at the top.
    import stadium

    bpy.ops.wm.read_factory_settings(use_empty=True)
    listed = [entry(about, meshes, folder) for about, meshes in itertools.chain(build(), stadium.build())]
    with open(os.path.join(folder, "wrecks.json"), "w", encoding="utf-8") as f:
        json.dump({"paints": PAINT, "models": listed}, f, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
