"""What a wreck did to the ground around it, on the maps with a landmark: it lies sunk in, with soot around it and the furrow
that it dragged behind it, and torn parts and stones lie about. All of it is the ground and pieces that the maps have anyway."""

import math
from random import Random

import arena_export
import arena_places
import numpy as np
from mathutils import Matrix

# How far a dead mech sinks into the ground, in units of the plan: a unit is 2.5 studs.
SUNK = 10
# Where torn parts lie around a giant's hand or leg and along a wall: half its length, half its width, and how many.
FOOT = {
    "plate_wall": (80, 16, 8),
    "plate_wall_2": (80, 16, 8),
    "giant_hand": (44, 36, 8),
    "giant_leg": (112, 36, 12),
}


def soot(shape, frames, stains=None):
    """The kinds of ground with a burnt ring around each dead mech of `frames`, and a furrow behind it, 300 studs from its middle."""
    stains = np.zeros(shape, np.uint8) if stains is None else stains.copy()
    axis = (np.arange(shape[0]) + 0.5) * arena_places.CELL - arena_places.RADIUS
    east, north = np.meshgrid(axis, axis)
    ragged = arena_export.noise(shape, 9, 61) * 7 + arena_export.noise(shape, 4, 62) * 3
    for frame in frames:
        x, y = frame.translation.xy
        ahead = frame.col[0].xy.normalized()
        u = (east - x) * ahead.x + (north - y) * ahead.y
        v = (north - y) * ahead.x - (east - x) * ahead.y
        far = np.hypot(u, v) + ragged
        stains[far < 68] = arena_export.SHADE
        stains[(far > 38) & (far < 52)] = arena_export.DARKEST
        behind = -u
        side = np.abs(v + ragged * 0.3)
        wide = 17 - behind * 0.08
        run = (behind > 0) & (behind < 125)
        stains[run & (side < wide + 6)] = arena_export.SHADE
        stains[run & (side < wide * 0.6)] = arena_export.DARKEST
    return stains


def litter(places, ground, mechs, things, stones, free):
    """Torn parts of 10 to 40 studs and lumps of stone around each dead mech of `mechs` and at the foot of the giant's parts and
    the walls among `things`, which are (name, frame). `stones` are those of put_stones, `free` says where a part may lie."""
    pick = Random(97)

    def drop(frame, x, y, piece, size, sink=0.3):
        p = frame @ Matrix.Translation((x, y, 0))
        x, y = p.translation.xy
        if math.hypot(x, y) < arena_places.RADIUS - 40 and free(x, y):
            at = Matrix.Translation((x, y, ground.at(x, y) - sink)) @ Matrix.Rotation(pick.uniform(0, math.tau), 4, "Z")
            places.add(piece, at, scale=[round(size, 3)] * 3)

    part = lambda: f"RoadScrap{pick.randint(1, 3)}"
    lump = lambda: pick.choice(stones)
    for frame in mechs:
        flat = Matrix.Translation(frame.translation) @ Matrix.Rotation(frame.to_euler().z, 4, "Z")
        for i in range(14):
            # Two of three around it, the others along its furrow.
            way, far = i * 2.4 + pick.uniform(-0.4, 0.4), pick.uniform(34, 76)
            x, y = math.cos(way) * far, math.sin(way) * far
            if i % 3 == 0:
                x, y = -pick.uniform(45, 125), pick.uniform(-22, 22)
            drop(flat, x, y, part(), pick.uniform(1.6, 3.2))
        for i in range(10):  # they break up the smooth heap
            way, far = i * math.tau / 10 + pick.uniform(-0.2, 0.2), pick.uniform(22, 40)
            size, which = lump()[4:]
            drop(flat, math.cos(way) * far, math.sin(way) * far, f"Rubble{which}", size * pick.uniform(1.3, 2.2), 0)
    for name, frame in things:
        if name not in FOOT:
            continue
        long, wide, count = FOOT[name]
        for i in range(count):
            x = ((i + 0.5) / count * 2 - 1) * long + pick.uniform(-6, 6)
            y = (1 if i % 2 else -1) * pick.uniform(wide, wide + 18)
            drop(frame, x, y, part(), pick.uniform(1.4, 2.8))
            size, which = lump()[4:]
            drop(frame, x + pick.uniform(-9, 9), y * 0.8, f"Rubble{which}", size * pick.uniform(1.2, 2), 0)
