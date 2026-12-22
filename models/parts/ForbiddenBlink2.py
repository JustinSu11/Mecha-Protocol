"""Absolute Zero: the second Forbidden blink. A wolf of ice stands halfway through the ring, with a blizzard behind it.

Justin approved the look on 2026-12-22 and asked for little movement (docs/references/ice-wolf). It is a showpiece: it has bones,
which src/client/IceWolf.luau moves. ForbiddenBlink2.json has where the film cut the wolf into shards, and where each bone is in the
game's axes."""

import json
import math
import os

import numpy as np
from mathutils import Matrix, Vector

from kit import ice_wolf as ice
from kit.blink import EIGHT
from kit.block import BOTTOM, FRONT, TOP, on
from kit.bones import ROOT, join, object_from, rig
from kit.kit import Part, box
from kit.panel import pad

GRADE = "Forbidden"
# The ice has its shades in the corners of its triangles. They are shares of these two blues, so a player can paint it.
COLORS = ("#95cfff", "#95cfff", "#eac49a", "#353039", "#d9edff")
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic", "Detail": "SmoothPlastic"}
GLOW = "#ff0a5a"
SIZE = (14, 14, 14)
# The film's wolf shrinks to this, so it stays inside its block. The foot keeps its size, and its top is at FLOOR.
SMALLER, FLOOR = 0.8, -4.95
RING = FLOOR + (1.2 - FLOOR) * SMALLER

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ForbiddenBlink2.json")) as f:
    DATA = json.load(f)


def to_game(v):
    """From the film's axes, where the wolf looks along +Z, to the game's, where the front of a part is -Z."""
    v = np.asarray(v, float)
    return np.stack([-v[..., 0], v[..., 1] - FLOOR, -v[..., 2]], -1) * SMALLER + (0, FLOOR, 0)


def to_blender(v):
    return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)


def linear(color):
    c = np.array([int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def object_of(channel, pieces, names):
    """One object from lists of (bone, triangles, colors). Every triangle has its own corners, so that the ice stays flat."""
    points = to_blender(to_game(np.concatenate([t for _, t, _ in pieces]))).reshape(-1, 3)
    own = np.concatenate([np.full(len(t) * 3, names.index(bone or ROOT)) for bone, t, _ in pieces])[:, None]
    shades = None
    if pieces[0][2] is not None:
        shades = np.clip(np.concatenate([c for _, _, c in pieces]).reshape(-1, 3) / linear(COLORS[0]), 0, 1)
    return object_from(channel, points, np.arange(len(points)).reshape(-1, 3), own, np.ones((len(own), 1)), names, shades)


class Showpiece(Part):
    """The ice floats on purpose, so nothing counts as loose, and hidden faces are only looked for in the steel."""

    def loose(self, without_detail):
        return []

    def finish(self):
        made, removed = super().finish()
        # The steel is one dark metal. Only the ice uses the two main colors.
        for o in made:
            channel = o.name.split(".")[0]
            o.data.name = {"Primary": "Hardware", "Secondary": "Hardware"}.get(channel, channel)
        wolf, still = ice.wolf([np.array(c) for c in DATA["cells"]]), [*ice.crown(-5.4), *ice.frost(-5.4), *ice.adrift()]
        names = [ROOT, *DATA["at"]]

        def shaded(shards):
            return [(s.bone, s.tris, ice.baked(s.tris, s.colors)) for s in shards]

        white = [(s.bone, s.edges, None) for s in [*wolf, *still] if len(s.edges)]
        hot = [*ice.core(), *(("Head", e) for e in ice.eyes())]
        made += [object_of("Primary", shaded(wolf), names), object_of("Secondary", shaded(still + ice.blizzard(np.array([0, 1.2, 0]), 3.7)), names)]
        made += [object_of("Detail", white, names), object_of("Glow", [(bone, tris, None) for bone, tris in hot], names)]
        made = join(made)
        rig(made, {name: tuple(to_blender(np.array(at))) for name, at in DATA["at"].items()})
        return made, removed


def build():
    p = Showpiece("ForbiddenBlink2", SIZE, seed=5)
    pad(p, on(BOTTOM, 7.0), 3.6, 1.4)
    p.slab("Primary", on(TOP, -6.0), EIGHT, 1.1, 0.25, both=True)
    for turn in range(4):
        p.slab("Primary", on(TOP, -6.1, turn), box(4.4, -1.5, 5.8, 1.5, 0.35), 1.1, 0.2, both=True)
    # The ring of coils that the wolf comes through.
    ring, r = on(FRONT, 0) @ Matrix.Translation((0, RING, 0)), 4.35 * SMALLER
    p.horn("Primary", [(ring @ Matrix.Rotation(math.tau * i / 24, 4, "Z") @ Matrix.Translation((r, 0, 0))).translation for i in range(25)], [0.45], 6)
    steps = [(0, 0.5), (0, 0.8), (0.12, 0.8), (0.16, 0.64), (0.40, 0.74), (0.5, 0.62), (0.62, 0.74), (0.84, 0.64), (0.88, 0.8), (1, 0.8), (1, 0.5)]
    for i in range(12):
        spin = ring @ Matrix.Rotation(math.tau * (i + 0.5) / 12, 4, "Z")
        half = math.pi * r / 12 * 0.74
        p.turned("Primary", spin @ Vector((r, -half, 0)), spin @ Vector((r, half, 0)), steps, 8)
    # The cradle that holds the ring, and cooling fins on both sides.
    for s in (1, -1):
        cradle = [(-3.1, -5), (3.1, -5), (2.6, -3.5), (1.1, -3.1), (-1.1, -3.1), (-2.6, -3.5)]
        p.slab("Primary", on(FRONT, s * 1.1 - 0.3), cradle, 0.6, 0.14, both=True)
        p.slab("Accent", on(FRONT, s * 1.5 - 0.1), [(-2.1, -4.7), (2.1, -4.7), (1.8, -4.3), (-1.8, -4.3)], 0.2, 0.05, both=True)
        fin = [(4.3, -4.95), (6.3, -4.95), (6.6, -4.5), (6.6, -3.2), (6.0, -2.5), (5.0, -2.5), (4.3, -3.1)]
        for k in range(5):
            p.slab("Primary", on(FRONT, (k - 2) * 1.35 - 0.12), [(s * x, z) for x, z in (fin if s > 0 else fin[::-1])], 0.24, 0.06, both=True)
        p.turned("Primary", (s * 5.5, -3.3, -3.4), (s * 5.5, 3.3, -3.4), [(0, 0.3), (0.02, 0.5), (0.05, 0.5), (0.06, 0.3), (0.94, 0.3), (0.95, 0.5), (0.98, 0.5), (1, 0.3)], 8)
    return p
