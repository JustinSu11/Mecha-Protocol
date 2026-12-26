"""What a wreck did to the ground around it, on the maps with a landmark: it lies sunk in a burnt crater, with the furrow
that it dragged behind it, and its torn parts lie about. All of it is the ground and pieces that the maps have anyway."""

import math
from random import Random

import arena_export
import arena_places
import numpy as np
from mathutils import Matrix
from scipy import ndimage

# How far a dead mech sinks into the ground, in units of the plan: a unit is 2.5 studs. It is about 100 units tall and 80 wide.
SUNK = 20
# The crater around it: its radius, how deep it is and how high its rim; and how far behind it the furrow reaches.
CRATER, DEEP, RIM, FURROW = 62, 7, 3.5, 185
# Where torn parts lie around a giant's hand or leg and along a wall: half its length, half its width, and how many.
FOOT = {
    "plate_wall": (80, 16, 8),
    "plate_wall_2": (80, 16, 8),
    "giant_hand": (44, 36, 8),
    "giant_leg": (112, 36, 12),
}


def dig(h, mechs, pads, sites, wet):
    """The ground `h` with a crater around each dead mech of `mechs`, its rim of thrown earth, and the furrow that it dragged
    behind it. The ground under lifts and places and beside water stays as it is."""
    axis = np.arange(len(h)) * arena_places.CELL - arena_places.RADIUS
    east, north = np.meshgrid(axis, axis)
    ragged = arena_export.noise(h.shape, 9, 61) * 5 + arena_export.noise(h.shape, 4, 62) * 2
    keep = np.clip((ndimage.distance_transform_edt(~wet) * arena_places.CELL - 8) / 30, 0, 1)
    for x, y in pads:
        keep *= np.clip((np.maximum(np.abs(east - x), np.abs(north - y)) - 115) / 30, 0, 1)
    for x, y, *_ in sites:
        keep *= np.clip((np.hypot(east - x, north - y) - 285) / 30, 0, 1)
    added = np.zeros(h.shape)
    for frame in mechs:
        x, y = frame.translation.xy
        ahead = frame.col[0].xy.normalized()
        u = (east - x) * ahead.x + (north - y) * ahead.y
        v = (north - y) * ahead.x - (east - x) * ahead.y
        d = np.hypot(u, v) + ragged
        bowl = -DEEP * np.clip((CRATER - d) / 30, 0, 1) + RIM * np.exp(-(((d - CRATER - 6) / 9) ** 2))
        run = np.clip(-u / 40, 0, 1) * np.clip((FURROW + u) / 60, 0, 1)
        side = np.abs(v + ragged)
        trough = run * (-0.7 * DEEP * np.clip((24 - side) / 12, 0, 1) + 0.8 * RIM * np.exp(-(((side - 29) / 7) ** 2)))
        added = np.where(np.abs(trough) > np.abs(bowl), trough, np.where(bowl != 0, bowl, added))
    return h + added * keep


def marks(mechs):
    """What is burnt into the ground at each dead mech, as craters for arena_export.py (x, y and radius), which are painted
    after all else: a chain along the furrow that gets thinner, then the dark crater on top."""
    found = []
    for frame in mechs:
        x, y = frame.translation.xy
        ahead = frame.col[0].xy.normalized()
        for far, radius in zip(range(70, FURROW, 17), (24, 21, 19, 16, 14, 12, 10, 8)):
            found.append((x - ahead.x * far, y - ahead.y * far, radius))
        found.append((x, y, CRATER))
    return np.array(found).reshape(-1, 3)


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
        for i in range(10):  # large parts close to it: pale stones around it made it one more rock
            way, far = i * math.tau / 10 + pick.uniform(-0.2, 0.2), pick.uniform(30, 58)
            drop(flat, math.cos(way) * far, math.sin(way) * far, part(), pick.uniform(3, 4.5), 1)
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
