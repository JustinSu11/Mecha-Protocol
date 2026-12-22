"""The Other Side: the second Forbidden shield. A round mirror in a wreath of thorns shows a moon that isn't there.

Justin approved the shape on 2026-12-22: it lies flat on any side of a mech, its shards only float, and it breaks apart when the shield
goes down, so that every shard shows a sky of its own. It is a showpiece: src/shared/OtherMirror.luau moves its bones. The outlines
of the shards are in ForbiddenShield2.json."""

import json
import math
import os

import numpy as np
from mathutils import Matrix, Vector

from kit import skies
from kit.block import BOTTOM, on
from kit.bones import lighten, object_from
from kit.moving import Moving, ring
from kit.panel import pad

GRADE = "Forbidden"
# The mirror's paint is the color of its moon, and the skies of the shards are shares of white.
COLORS = ("#dcf6e2", "#ffffff", "#4c5355", "#4c5355", "#b4ffa0")
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic"}
GLOW = "#8ce058"
SIZE = (14, 14, 14)
# Shares of a channel's paint: the housing is darker than the claws, and the glass has silver edges with green sides.
DARK, SILVER, SEAM = (0.13, 0.12, 0.12), (0.58, 0.36, 0.86), (0.35, 0.8, 0.25)
# The mirror is a piece of a ball this big, whose top is this high in the block.
ROUND, TOP = 9.5, -2.65
FRAMES = 6
SKIES = [skies.eclipse, skies.stars, skies.storm, skies.dusk, skies.day]

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ForbiddenShield2.json")) as f:
    SHARDS = [np.array(outline) for outline in json.load(f)["shards"]]

# From the mirror's own axes, seen from the front with z toward the viewer, to the block: out of the mech is up.
PLACE = Matrix.Translation((0, 0, TOP)) @ Matrix.Rotation(math.pi, 4, "Z")


def dome(x, y, high=0.0):
    p = np.array([x, y, math.sqrt(ROUND**2 - x * x - y * y)])
    return p * (1 + high / ROUND) - np.array([0, 0, ROUND])


def middle(outline):
    return outline.mean(0)


def frame_place(i):
    a = math.tau * (i + 0.5) / FRAMES
    return dome(5.55 * math.sin(a), 5.55 * math.cos(a))


PLACES = {f"Shard{i + 1}": tuple(PLACE @ Vector(dome(*middle(s)))) for i, s in enumerate(SHARDS)}
PLACES.update({f"Frame{i + 1}": tuple(PLACE @ Vector(frame_place(i))) for i in range(FRAMES)})


def linear(paint):
    c = np.array([int(paint[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class Flat:
    """The flat face of one shard: its points on the plane, in the block's axes."""

    def __init__(self, outline):
        self.mid = middle(outline)
        out = dome(*self.mid)
        self.out = (out + [0, 0, ROUND]) / ROUND
        self.at = out

    def points(self, flat, high):
        """2D points of the mirror, put on the shard's plane at this height."""
        flat = np.asarray(flat, float).reshape(-1, 2)
        d = flat - self.mid
        z = -(d @ self.out[:2]) / self.out[2]
        p = np.column_stack([d, z]) + self.at + self.out * high
        return np.array([PLACE @ Vector(q) for q in p])


def smaller(outline, by):
    mid = middle(outline)
    d = outline - mid
    return mid + d * (1 - by / np.linalg.norm(d, axis=1, keepdims=True))


def pane(channel, shard, bone, outline, look, paint, high, back, error, smallest):
    tris, shades = skies.glass(outline, middle(outline), look, error, smallest)
    if back:
        tris, shades = tris[:, ::-1], shades[:, ::-1]
    p = shard.points(tris, high)
    # Triangles next to each other share their points, so that each shard is one smooth pane.
    key = np.round(np.column_stack([p, shades.reshape(-1, 3)]), 4)
    _, first, where = np.unique(key, axis=0, return_index=True, return_inverse=True)
    share = np.clip(shades.reshape(-1, 3)[first] / linear(paint), 0, 1)
    n = len(first)
    return object_from(channel, p[first], where.reshape(-1, 3), np.zeros((n, 1), int), np.ones((n, 1)), [bone], share)


def well():
    """Cold light that winds into the housing. It only shows when the mirror is broken."""
    far, sides = np.linspace(0.6, 4.85, 13), 72
    points, shades = [], []
    for r in far:
        a = np.arange(sides) * math.tau / sides
        # The lines between the points follow the whirl, so its streaks stay thin.
        b = a - 0.5 * r
        points.append(np.column_stack([r * np.cos(b), r * np.sin(b), np.full(sides, -6.28)]))
        streak = skies.clouds(np.cos(a) * 3.2, np.sin(a) * 3.2, r * 0.22)
        light = np.clip((streak - 0.42) * 2.6, 0, 1) ** 1.3 * 0.75 + 0.55 * (r / 4.85) ** 7 + 0.6 * math.exp(-r)
        shades.append(np.clip(np.column_stack([light**1.5, light, light**1.7]), 0.012, 1))
    n = np.arange(sides)
    faces = []
    for k in range(len(far) - 1):
        low, high = k * sides, (k + 1) * sides
        for i, j in zip(n, (n + 1) % sides):
            faces += [(low + i, high + i, high + j), (low + i, high + j, low + j)]
    count = sides * len(far)
    return object_from("Glow", np.concatenate(points), faces, np.zeros((count, 1), int), np.ones((count, 1)), ["Root"], np.concatenate(shades))


class Mirror(Moving):
    def finish(self):
        extra = []
        for i, outline in enumerate(SHARDS):
            bone, shard, face = f"Shard{i + 1}", Flat(outline), smaller(outline, 0.13)
            mid = shard.mid

            def whole(q):
                return skies.moon((q - [-0.4, 0.2]) * 0.105)

            def own(sky):
                return lambda q: sky((q - mid) * 0.34 + 0.02)

            extra.append(pane("Primary", shard, bone, face, whole, COLORS[0], 0.17, False, 0.016, 0.08))
            # Behind the mirror's moon waits the shard's own sky, and there is another one on its back.
            extra.append(pane("Secondary", shard, bone, face, own(SKIES[i % 5]), COLORS[1], 0.11, False, 0.04, 0.1))
            extra.append(pane("Secondary", shard, bone, smaller(outline, 0.2), own(SKIES[(i + 2) % 5]), COLORS[1], -0.2, True, 0.1, 0.4))
            # The silver edge around it, and its sides, green from the light below.
            n = len(outline)
            loops = [shard.points(face, 0.17), shard.points(outline, 0.03), shard.points(smaller(outline, 0.2), -0.2)]
            for k, shade in ((0, SILVER), (1, SEAM)):
                points = np.concatenate(loops[k : k + 2])
                quads = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
                faces = [t for a, b, c, d in quads for t in ((a, c, b), (a, d, c))]
                extra.append(object_from("Detail", points, faces, np.zeros((2 * n, 1), int), np.ones((2 * n, 1)), [bone], np.tile(shade, (2 * n, 1))))
        self.glass = [*extra, well()]
        objects, removed = super().finish()
        facets(objects)
        return objects, removed


def facets(objects):
    """The wreath and the claws are cut steel: every bend in them is an edge."""
    for o in objects:
        if o.name.startswith("Accent"):
            o.data.set_sharp_from_angle(angle=math.radians(9))
        elif o.name.startswith("Hardware"):
            o.data.set_sharp_from_angle(angle=math.radians(16))


def rim(k, more=0.0):
    """The corner number k of the wreath's inner edge, which has twelve, or a spot this much further out."""
    a, r = math.tau * k / 12, (4.95 if k % 2 else 5.25) + more
    return np.array([r * math.sin(a), r * math.cos(a)])


def frame(p, i):
    """One of six pieces of the wreath: a bent steel plate with two long thorns that lean to one side."""
    first, inner, outer = 2 * i, [], []
    for k in range(first, first + 3):
        near = {first: k + 1, first + 2: k - 1}.get(k)

        def spot(more, k=k, near=near):
            return rim(k, more) if near is None else rim(k, more) * 0.95 + rim(near, more) * 0.05

        inner.append(spot(0.1))
        outer.append(spot(1.0 if near is None else 0.75))
        if k < first + 2:
            a, b = rim(k, 0.8), rim(k + 1, 0.8)
            m = (a + b) / 2
            # As long as the block allows. The ones toward its corners can be longer.
            way = m / np.linalg.norm(m)
            far = min(7.5, 6.72 / np.abs(way).max())
            tip = np.clip(way * far + np.array([-way[1], way[0]]) * 0.5, -6.5, 6.5)
            outer += [m * 0.86 + a * 0.14, tip, m * 0.86 + b * 0.14]
    outline = [tuple(q) for q in inner + outer[::-1]]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
        outline.reverse()
    bm = p.mesh["Accent"]
    start = len(bm.verts)
    p.slab("Accent", Matrix.Identity(4), outline, 0.66, 0.14)
    bm.verts.ensure_lookup_table()
    for v in bm.verts[start:]:
        # The thorns stand up from the mirror, so they catch the light.
        far = math.hypot(v.co.x, v.co.y)
        lift = 0.55 * max(0, far - 5.9) ** 1.3
        flat = min(1, 6.6 / far)
        v.co = PLACE @ Vector(dome(v.co.x * flat, v.co.y * flat, v.co.z) + [v.co.x * (1 - flat), v.co.y * (1 - flat), lift])


def build():
    p = Mirror("ForbiddenShield2", SIZE, PLACES, seed=5)
    pad(p, on(BOTTOM, 7.0), 3.6, 1.2)
    low = Matrix.Translation((0, 0, -7))
    # A low round housing with a well of cold light in it.
    with p.on_bone(shade=DARK):
        ring(p, "Hardware", low, 6.7, 4.7, 0.25, 1.1, 32, 0.4)
        ring(p, "Hardware", low, 6.05, 4.9, 1.0, 1.75, 32, 0.2)
        p.turned("Hardware", (0, 0, -6.75), (0, 0, -6.3), [(0, 4.9), (1, 4.9)], 32)
    ring(p, "Glow", low, 6.42, 6.0, 1.0, 1.36, 40, 0.1)
    p.turned("Glow", (0, 0, -6.35), (0, 0, -6.1), [(0, 0.7), (0.6, 0.6), (1, 0.3)], 16)
    # Six claws that hold the mirror without touching it.
    for i in range(6):
        turn = Matrix.Translation((0, 0, -7)) @ Matrix.Rotation(math.tau * (i + 0.5) / 6, 4, "Z")
        claw = [(5.45, 0.6), (6.7, 0.6), (6.92, 2.0), (6.85, 3.5), (6.4, 4.7), (5.25, 5.8), (5.75, 4.5), (5.95, 3.5), (6.0, 2.1), (5.45, 1.5)]
        upright = turn @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0.42), (0, 1, 0, 0), (0, 0, 0, 1)))
        p.slab("Hardware", upright, claw, 0.85, 0.15, both=True)
        with p.on_bone(shade=SILVER):
            p.bolt(turn @ Matrix.Translation((6.72, 0, 1.05)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), 0, 0, 0, 0.26)
    for i in range(FRAMES):
        with p.on_bone(f"Frame{i + 1}"):
            frame(p, i)
    return p


def light(objects):
    """What every mech carries: the whole mirror. Only the full one can break."""
    made = lighten(objects, {"Primary": 5000, "Secondary": 0, "Accent": 1500, "Hardware": 2200, "Glow": 2800, "Detail": 700})
    facets(made)
    return made
