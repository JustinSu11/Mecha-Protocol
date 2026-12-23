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
# Other ways to cut it, so that two parts of a type don't look like copies: a sharp keel, a square box and a groove in the middle.
KEEL = [(-1, -0.35), (-0.96, 0.0), (-0.12, 0.98), (0.12, 0.98), (0.96, 0.0), (1, -0.35), (0.7, -0.5), (-0.7, -0.5)]
SQUARE = [(-1, -0.4), (-1, 0.6), (-0.8, 0.86), (0.8, 0.86), (1, 0.6), (1, -0.4), (0.8, -0.5), (-0.8, -0.5)]
GROOVE = [(-1, -0.4), (-0.85, 0.7), (-0.4, 0.9), (-0.16, 0.45), (0.16, 0.45), (0.4, 0.9), (0.85, 0.7), (1, -0.4)]
EDGE = 0.22  # the flat edge at both ends of a shell
# Where the pieces of a shell start and end, as shares of its length.
CUTS = {
    "patched": [(0.05, 0.30), (0.36, 0.80), (0.86, 1)],
    "whole": [(0, 0.30), (0.315, 0.80), (0.815, 1)],
    "glowing": [(0, 0.27), (0.295, 0.55), (0.575, 0.80), (0.825, 1)],
    "floating": [(0, 0.22), (0.265, 0.44), (0.485, 0.66), (0.705, 0.84), (0.885, 1)],
}
# Chips of bare metal on a leg, for each grade.
CHIPS = [90, 50, 30, 16, 12, 10, 6, 6, 6, 0, 0, 0]


def state(grade):
    return "patched" if grade == 1 else "whole" if grade < 7 else "glowing" if grade < 10 else "floating"


def shell(p, channel, points, sizes, out, start=0.0, end=1.0, side=(0, 1, 0), section=SECTION):
    """One armor shell along a curve. Sizes are (half width, height), evenly spread along it, and out is where its ridge points.

    It returns a function that gives a plane to build on: at a share of the length, on the ridge (0) or on either flank (1, -1)."""
    path = _curve([Vector(q) for q in points], 6)
    side, out = Vector(side), Vector(out)
    long = sum((b - a).length for a, b in zip(path, path[1:]))

    def at(line, t):
        x = min(max(t, 0), 1) * (len(line) - 1)
        i = min(int(x), len(line) - 2)
        return line[i].lerp(line[i + 1], x - i)

    def thick(t):
        """The size there. It eases from one to the next, so the shell swells and never bulges past them."""
        x = min(max(t, 0), 1) * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        return [a + (b - a) * f for a, b in zip(sizes[i], sizes[i + 1])]

    def ways(t):
        ahead = (at(path, t + 0.02) - at(path, t - 0.02)).normalized()
        ridge = ahead.cross(side).normalized()
        return ahead, ridge if ridge.dot(out) > 0 else -ridge

    edge = min(EDGE / long, (end - start) / 4)
    inner = [start + edge + (end - start - 2 * edge) * i / 12 for i in range(13)]
    rings = []
    for t, shrink in [(start, EDGE), *((t, 0) for t in inner), (end, EDGE)]:
        ridge = ways(t)[1]
        a, b = (max(x - shrink, 0.1) for x in thick(t))
        rings.append([at(path, t) + side * (u * a) + ridge * (v * b) for u, v in section])
    p.loft(channel, FLAT, rings)

    def place(t, flank=0):
        ahead, ridge = ways(t)
        a, b = thick(t)
        if flank:
            return frame(at(path, t) + side * (flank * a * 0.95), (ahead * flank).cross(side), ahead)
        return frame(at(path, t) + ridge * (b * 0.85), ahead.cross(ridge), ahead)

    return place


def plating(p, grade, points, sizes, out, lift=2.0, side=(0, 1, 0), section=SECTION):
    """The main shell of a part, cut the way its grade is. The seams show black metal, or the glow from grade 7 up. From grade 10
    up its pieces float off the core. It returns the same function as `shell`."""
    kind, out = state(grade), Vector(out).normalized()
    core = "Hardware" if grade < 7 else "Glow"
    place = shell(p, core, points, [(a * 0.8, b * 0.72) for a, b in sizes], out, 0.1, 0.985, side, section)
    cuts = CUTS[kind]
    for i, (start, end) in enumerate(cuts):
        moved = [Vector(q) for q in points]
        if kind == "floating":
            moved = [q + out * lift * (1 - abs(i - 1.6) / 4.8) for q in moved]
        patch = kind == "patched" and i == 1
        shell(p, "Secondary" if patch else "Primary", moved, [(a * 1.04, b) for a, b in sizes] if kind == "floating" else sizes, out, start, end, side, section)
    return place


def chips(p, count, seed=1, channel="Primary", size=1.0, into="Detail"):
    """Bare metal where the paint is gone: uneven flakes and scratches on the shells that are there so far, most of them on edges."""
    bm, dice = p.mesh[channel], random.Random(seed)
    if not count or not bm.faces:
        return
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    creases = [e for e in bm.edges if len(e.link_faces) == 2 and 0.45 < e.calc_face_angle(0) < 2.2 and e.calc_length() > 0.5]
    lengths = [e.calc_length() for e in creases]
    faces = [f for f in bm.faces if f.calc_area() > 0.25]
    areas = [f.calc_area() for f in faces]
    flakes = []
    for _ in range(count):
        on_edge = bool(creases) and dice.random() < 0.85
        edge = dice.choices(creases, lengths)[0] if on_edge else None
        face = dice.choice(edge.link_faces) if on_edge else dice.choices(faces, areas)[0]
        a, b = (v.co for v in (edge or face.edges[0]).verts)
        spot = a.lerp(b, dice.random())
        middle = spot.lerp(face.calc_center_median(), dice.random() ** 2 * 0.07 if on_edge else dice.random())
        turn = dice.gauss(0, 0.12) if on_edge else dice.gauss(0.5, 0.15)
        u = (b - a).normalized()
        along = u * math.cos(turn) + face.normal.cross(u) * math.sin(turn)
        across = face.normal.cross(along)
        long = dice.choice((0.15, 0.2, 0.3, 0.5, 1.1, 1.9) if on_edge else (0.12, 0.16, 0.25, 1.3)) * size
        wide = long * (dice.uniform(0.1, 0.2) if long > 0.4 else dice.uniform(0.5, 0.9))
        low, high = [], []
        for k in range(9):
            r, angle = dice.uniform(0.55, 1.1), math.tau * k / 9
            at, normal, _, _ = tree.find_nearest(middle + along * (math.cos(angle) * long * r) + across * (math.sin(angle) * wide * r))
            low.append(at - normal * 0.1)
            high.append(at + normal * 0.035)
        flakes.append([low, high])
    for rings in flakes:
        p.loft(into, FLAT, rings)
