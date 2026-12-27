"""How much lower than usual each boulder of the first arena has to stand, or it hangs over the sand beside it.

    python3 boulder_sinks.py <land.npz> <wrecks.json>

wrecks.luau stands a boulder on the lowest ground under it, with a third of it in the ground. On a slope or a hilltop that is only
enough at one spot: in the test of 2026-12-27 the edge of one was up to 37 studs in the air. This looks at the gap under each from
24 sides, where a player can see it, and writes as `sink` how many studs of the game lower it has to be. A boulder that stands at a
cliff or among others keeps its place, and so does one whose gap nobody notices. Run it after `arena_places.py fixed`. It uses the
ground as Roblox builds it, which arena_far.py measures and keeps.
"""

import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import arena_far
import rocks
import wrecks

SIDES = 24
# A boulder looks as if it hangs on a side when it touches the ground only this far out from its middle, as a share of its edge, and
# its edge is so much of its height over the ground. It gets lower when that is so on `MOST` sides, until it is so on one at most.
TOUCHES, OPEN, MOST = 0.6, 0.08, 3
# What still counts while it goes down: this share, or an edge that is so much of its height over the ground.
CLOSE, HIGH = 0.72, 0.2
# Never deeper than this share of its height, and gaps under 3 studs don't count.
DEEPEST, SMALL = 0.4, 3


class Ground:
    def __init__(self, high):
        self.high, self.cell = high, 2 * arena_far.land.RADIUS * wrecks.GROW / len(high)

    def at(self, x, z):
        """Its height at places in the game, x to the east and z to the south."""
        most = len(self.high) - 1.001
        i, k = (np.clip(np.asarray(v) / self.cell + len(self.high) / 2 - 0.5, 0, most) for v in (x, z))
        a, b = i.astype(int), k.astype(int)
        s, t, h = i - a, k - b, self.high
        return h[a, b] * (1 - s) * (1 - t) + h[a + 1, b] * s * (1 - t) + h[a, b + 1] * (1 - s) * t + h[a + 1, b + 1] * s * t


def tree_of(places, list_):
    return BVHTree.FromPolygons([tuple(p) for p in places], list_)


def sides(ground, places, list_, near):
    """For each side: how high the edge is over the ground, how far out the boulder touches it, and whether a player sees the gap."""
    low, high = places.min(0), places.max(0)
    middle, wide = (low + high) / 2, max(high[0] - low[0], high[2] - low[2])
    tree, reach = tree_of(places, list_), max(0.8 * wide, 60)
    result = []
    for k in range(SIDES):
        angle = k * 2 * math.pi / SIDES
        way = np.array([math.sin(angle), 0, math.cos(angle)])
        out = np.arange(0, wide, max(1.5, wide / 80))
        spots = middle + out[:, None] * way
        hits = [tree.ray_cast(Vector((x, low[1] - 60, z)), Vector((0, 1, 0)))[0] for x, _, z in spots]
        under = np.array([hit.y if hit else np.nan for hit in hits])
        there = ~np.isnan(under)
        if there.sum() < 3:
            continue
        edge, earth = out[there].max(), ground.at(spots[:, 0], spots[:, 2])
        gaps = under - earth
        down = there & (gaps <= 0)
        touch = out[down].max() / edge if down.any() else 0
        spot = np.argmin(np.abs(out - 0.85 * edge))
        gap = gaps[spot] if there[spot] else 0
        if gap <= 0:
            continue
        eye = np.array([spots[spot, 0], earth[spot] + gap / 2, spots[spot, 2]])
        behind = (other.ray_cast(Vector(eye), Vector(way), reach)[0] for other in near)
        line = np.arange(0, reach, 4)
        before = ground.at(eye[0] + line * way[0], eye[2] + line * way[2]) > eye[1] + 0.12 * line
        if not before.any() and not any(behind):
            result.append((gap, touch))
    return result


def main(source, path):
    with open(path) as file:
        listed = json.load(file)
    source = np.load(source)
    ground = Ground(arena_far.real(source, arena_far.heights(source)))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shapes = {}
    for thing in (*wrecks.boulders(), *rocks.rocks()):
        places, _, _, list_ = wrecks.triangles(thing)
        shapes[thing.name] = np.array(places) * wrecks.GROW, [tuple(three) for three in list_]
    stones, loose = [], []
    for place in listed["fixed"]:
        if place["piece"] not in shapes:
            continue
        places, list_ = shapes[place["piece"]]
        x, y, z, *turn = place["at"]
        places = places * place.get("scale", [1, 1, 1])
        if place["piece"].startswith("Boulder") and not place.get("set"):
            # As `seated` in wrecks.luau does it.
            size = np.ptp(places, axis=0)
            around = [(0, 0), *((math.sin(k * math.pi / 4), math.cos(k * math.pi / 4)) for k in range(8))]
            y = min(float(ground.at(x + a * size[0] * 0.35, z - b * size[2] * 0.35)) for a, b in around) + size[1] / 6
            loose.append((place, len(stones)))
        stones.append((places @ np.array(turn).reshape(3, 3).T + (x, y, z), list_))
    boxes = np.array([(places.min(0), places.max(0)) for places, _ in stones])[:, :, [0, 2]]
    for place, index in loose:
        place.pop("sink", None)
        places, list_ = stones[index]
        low, high = boxes[index]
        room = (high - low).max()
        others = np.flatnonzero(((boxes[:, 0] < high + room) & (boxes[:, 1] > low - room)).all(1))
        near = [tree_of(*stones[i]) for i in others if i != index]
        tall = np.ptp(places[:, 1])
        least = max(SMALL, OPEN * tall)
        if sum(touch < TOUCHES and gap > least for gap, touch in sides(ground, places, list_, near)) < MOST:
            continue
        sink, rough = 0, MOST
        while rough > 1 and sink < DEEPEST * tall:
            sink += max(1, 0.03 * tall)
            now = sides(ground, places - (0, sink, 0), list_, near)
            rough = sum((touch < CLOSE and gap > least) or gap > HIGH * tall for gap, touch in now)
        place["sink"] = round(float(sink), 1)
        print(f"{place['piece']} at {[round(v) for v in place['at'][:3]]}: {place['sink']} of its {tall:.0f} studs lower")
    print(f"{sum('sink' in place for place, _ in loose)} of {len(loose)} boulders are lower")
    with open(path, "w") as file:
        json.dump(listed, file, separators=(",", ":"))


if __name__ == "__main__":
    main(*sys.argv[1:])
