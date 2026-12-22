"""The look of every part since 2026-12-22: long, calm armor shells over black joints. See docs/references/mech-look/README.md.

The grade, from 1 (Junk) to 12 (Forbidden), decides how worn the shells are, how they are cut and what shows in the seams."""

import math
import random

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from kit.kit import _curve, frame

FLAT = Matrix.Identity(4)
# A shell cut across: one flat ridge and slanted sides. Half widths, and heights over the line it follows.
SECTION = [(-1, -0.35), (-0.95, 0.15), (-0.55, 0.85), (0.55, 0.85), (0.95, 0.15), (1, -0.35), (0.7, -0.5), (-0.7, -0.5)]
EDGE = 0.22  # the flat edge at both ends of a shell
# Where the pieces of a shell start and end, as shares of its length.
CUTS = {
    "patched": [(0.05, 0.28), (0.35, 0.78), (0.85, 1)],
    "whole": [(0, 0.3), (0.32, 0.8), (0.82, 1)],
    "glowing": [(0, 0.27), (0.3, 0.55), (0.58, 0.8), (0.83, 1)],
    "floating": [(0, 0.22), (0.27, 0.44), (0.49, 0.66), (0.71, 0.84), (0.89, 1)],
}
# Chips of bare metal on a leg, for each grade.
CHIPS = [90, 50, 30, 16, 12, 10, 6, 6, 6, 0, 0, 0]


def state(grade):
    return "patched" if grade == 1 else "whole" if grade < 7 else "glowing" if grade < 10 else "floating"


def shell(p, channel, points, sizes, out, start=0.0, end=1.0, side=(0, 1, 0)):
    """One armor shell along a curve. Sizes are (half width, height), evenly spread along it, and out is where its ridge points.

    It returns a function that gives a plane to build on: at a share of the length, on the ridge (0) or on either flank (1, -1)."""
    path = _curve([Vector(q) for q in points], 6)
    spread = _curve([Vector((a, b, 0)) for a, b in sizes], 6)
    side, out = Vector(side), Vector(out)
    long = sum((b - a).length for a, b in zip(path, path[1:]))

    def at(line, t):
        x = min(max(t, 0), 1) * (len(line) - 1)
        i = min(int(x), len(line) - 2)
        return line[i].lerp(line[i + 1], x - i)

    def ways(t):
        ahead = (at(path, t + 0.02) - at(path, t - 0.02)).normalized()
        ridge = ahead.cross(side).normalized()
        return ahead, ridge if ridge.dot(out) > 0 else -ridge

    edge = min(EDGE / long, (end - start) / 4)
    inner = [start + edge + (end - start - 2 * edge) * i / 12 for i in range(13)]
    rings = []
    for t, shrink in [(start, EDGE), *((t, 0) for t in inner), (end, EDGE)]:
        ridge = ways(t)[1]
        a, b = (max(x - shrink, 0.1) for x in at(spread, t)[:2])
        rings.append([at(path, t) + side * (u * a) + ridge * (v * b) for u, v in SECTION])
    p.loft(channel, FLAT, rings)

    def place(t, flank=0):
        ahead, ridge = ways(t)
        a, b = at(spread, t)[:2]
        if flank:
            return frame(at(path, t) + side * (flank * a * 0.95), (ahead * flank).cross(side), ahead)
        return frame(at(path, t) + ridge * (b * 0.85), ahead.cross(ridge), ahead)

    return place


def plating(p, grade, points, sizes, out, lift=1.4, side=(0, 1, 0)):
    """The main shell of a part, cut the way its grade is. The seams show black metal, or the glow from grade 7 up. From grade 10
    up its pieces float off the core. It returns the same function as `shell`."""
    kind, out = state(grade), Vector(out).normalized()
    core = "Hardware" if grade < 7 else "Glow"
    place = shell(p, core, points, [(a * 0.8, b * 0.72) for a, b in sizes], out, 0.1, 0.985, side)
    cuts = CUTS[kind]
    for i, (start, end) in enumerate(cuts):
        moved = [Vector(q) for q in points]
        if kind == "floating":
            moved = [q + out * lift * (1 - 0.35 * abs(i - 2)) for q in moved]
        patch = kind == "patched" and i == 1
        shell(p, "Secondary" if patch else "Primary", moved, sizes, out, start, end, side)
    return place


def chips(p, count, seed=1, channel="Primary", size=1.0):
    """Dark bare metal where the paint is gone: scratches and flakes on the edges of the shells that are there so far."""
    bm, dice = p.mesh[channel], random.Random(seed)
    if not count or not bm.faces:
        return
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    creases = [e for e in bm.edges if len(e.link_faces) == 2 and 0.45 < e.calc_face_angle(0) < 2.2 and e.calc_length() > 0.5]
    for e in dice.choices(creases, [e.calc_length() for e in creases], k=count) if creases else []:
        face = dice.choice(e.link_faces)
        a, b = (v.co for v in e.verts)
        middle = a.lerp(b, dice.random()).lerp(face.calc_center_median(), dice.random() ** 2 * 0.07)
        u = (b - a).normalized()
        long = dice.choice((0.2, 0.3, 0.5, 1.1, 1.8)) * size
        wide = long * (dice.uniform(0.12, 0.22) if long > 0.4 else dice.uniform(0.5, 0.9))
        low, high = [], []
        for k in range(8):
            r, turn = dice.uniform(0.55, 1.1), math.tau * k / 8
            spot = middle + u * (math.cos(turn) * long * r) + face.normal.cross(u) * (math.sin(turn) * wide * r)
            at, normal, _, _ = tree.find_nearest(spot)
            low.append(at - normal * 0.08)
            high.append(at + normal * 0.035)
        p.loft("Hardware", FLAT, [low, high])
