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
COLORS = ("#dcf6e2", "#ffffff", "#3c4443", "#1a1c1f", "#8fa19b")
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic"}
GLOW = "#a0f06e"
SIZE = (14, 14, 14)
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

            extra.append(pane("Primary", shard, bone, face, whole, COLORS[0], 0.17, False, 0.022, 0.1))
            # Behind the mirror's moon waits the shard's own sky, and there is another one on its back.
            extra.append(pane("Secondary", shard, bone, face, own(SKIES[i % 5]), COLORS[1], 0.11, False, 0.05, 0.17))
            extra.append(pane("Secondary", shard, bone, smaller(outline, 0.2), own(SKIES[(i + 2) % 5]), COLORS[1], -0.2, True, 0.1, 0.4))
            # The silver edge around it.
            n = len(outline)
            loops = [shard.points(face, 0.17), shard.points(outline, 0.03), shard.points(smaller(outline, 0.2), -0.2)]
            quads = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(2) for j in range(n)]
            faces = [t for a, b, c, d in quads for t in ((a, c, b), (a, d, c))]
            extra.append(object_from("Detail", np.concatenate(loops), faces, np.zeros((3 * n, 1), int), np.ones((3 * n, 1)), [bone]))
        self.glass = extra
        return super().finish()


def thorn(p, a, tilt, long, wide):
    """A thorn that grows out of the wreath, away from the middle and a little to one side."""
    base = dome(5.6 * math.sin(a), 5.6 * math.cos(a), 0.1)
    out = np.array([math.sin(a), math.cos(a), 0.0])
    side = np.array([math.cos(a), -math.sin(a), 0.0])
    points = [base, base + out * long * 0.5 + side * tilt * 0.25 + [0, 0, 0.5], base + out * long + side * tilt + [0, 0, 1.7]]
    p.horn("Accent", [tuple(PLACE @ Vector(q)) for q in points], [wide, wide * 0.75, 0.03], 4, 0.8)


def frame(p, i):
    """One of six pieces of the wreath: a bent branch, a thinner one around it, and thorns."""
    start, step = math.tau * i / FRAMES, math.tau / FRAMES
    turns = [start + step * (0.02 + 0.96 * k / 6) for k in range(7)]
    thick = [dome(5.5 * math.sin(a), 5.5 * math.cos(a), 0.05) for a in turns]
    p.horn("Accent", [tuple(PLACE @ Vector(q)) for q in thick], [0.34, 0.6, 0.5, 0.64, 0.5, 0.6, 0.32], 6, 0.75)
    thin = []
    for k, a in enumerate(turns):
        r = 5.55 + 0.42 * math.cos(k * 2.1 + i)
        thin.append(dome(r * math.sin(a), r * math.cos(a), 0.12 + 0.36 * math.sin(k * 2.1 + i)))
    p.horn("Accent", [tuple(PLACE @ Vector(q)) for q in thin], [0.1, 0.22, 0.17, 0.22, 0.16, 0.2, 0.08], 5)
    for part, tilt, long in ((0.25, -0.8, 0.98), (0.75, 0.9, 1.0)):
        thorn(p, start + step * part, tilt * (1 if i % 2 else -1), long, 0.46)


def build():
    p = Mirror("ForbiddenShield2", SIZE, PLACES, seed=5)
    pad(p, on(BOTTOM, 7.0), 3.6, 1.2)
    low = Matrix.Translation((0, 0, -7))
    # A low round housing with a well of cold light in it.
    ring(p, "Hardware", low, 6.7, 4.7, 0.25, 1.1, 32, 0.4)
    ring(p, "Hardware", low, 6.05, 4.9, 1.0, 1.75, 32, 0.2)
    ring(p, "Glow", low, 6.42, 6.0, 1.0, 1.36, 40, 0.1)
    p.turned("Hardware", (0, 0, -6.75), (0, 0, -6.3), [(0, 4.9), (1, 4.9)], 32)
    # Light that winds into the well. It only shows when the mirror is broken.
    for i in range(12):
        a = math.tau * i / 12
        path = [((4.3 - 0.58 * k) * math.cos(a + 0.24 * k), (4.3 - 0.58 * k) * math.sin(a + 0.24 * k), -6.27) for k in range(7)]
        p.horn("Glow", path, [0.03, 0.09, 0.08, 0.05, 0.01], 4, 5.0, (0, 0, 1))
    p.turned("Glow", (0, 0, -6.35), (0, 0, -6.1), [(0, 0.7), (0.6, 0.6), (1, 0.3)], 16)
    # Six claws that hold the mirror without touching it.
    for i in range(6):
        turn = Matrix.Translation((0, 0, -7)) @ Matrix.Rotation(math.tau * (i + 0.5) / 6, 4, "Z")
        claw = [(6.0, 0, 1.0), (6.2, 0, 1.9), (6.15, 0, 3.1), (5.75, 0, 4.3), (5.0, 0, 5.3)]
        p.horn("Hardware", [tuple(turn @ Vector(q)) for q in claw], [0.75, 0.8, 0.66, 0.42, 0.05], 4, 0.6, (0, 1, 0))
        p.bolt(turn @ Matrix.Translation((6.62, 0, 0.75)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), 0, 0, 0, 0.26)
    for i in range(FRAMES):
        with p.on_bone(f"Frame{i + 1}"):
            frame(p, i)
    return p


def light(objects):
    """What every mech carries: the whole mirror. Only the full one can break."""
    return lighten(objects, {"Primary": 2600, "Secondary": 0, "Accent": 1500, "Hardware": 2200, "Glow": 900, "Detail": 700})
