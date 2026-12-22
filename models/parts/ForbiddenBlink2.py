"""Absolute Zero: the second Forbidden blink. A wolf of ice breaks out of the ring, with a blizzard behind it.

Justin approved the wolf on 2026-12-22, asked for little movement, and for a shape that looks right on every side of a mech
(docs/references/ice-wolf). So the ring lies flat on what carries it, and the wolf comes out of it. It is a showpiece: it has bones,
which src/client/ShowpiecePlayer.luau moves."""

import math

import numpy as np
from mathutils import Matrix, Vector

from kit import ice_wolf as ice
from kit.blink import EIGHT
from kit.block import BOTTOM, TOP, on
from kit.bones import ROOT, join, lighten, object_from, rig
from kit.kit import Part, box
from kit.panel import pad

GRADE = "Forbidden"
# The ice has its shades in the corners of its triangles. They are shares of these two blues, so a player can paint it.
COLORS = ("#95cfff", "#95cfff", "#eac49a", "#353039", "#d9edff")
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic", "Detail": "SmoothPlastic"}
GLOW = "#ff0a5a"
SIZE = (14, 14, 14)
# How high the ring is, and how wide.
RING, WIDE = -4.6, 4.5
# Where the bones are, in the game's axes. src/shared/IceWolf.luau has the same places.
BONES = {
    "Body": (0, -4.6, 0),
    "Neck": (0, -2.4, 0),
    "Head": (0, 1.0, 1.6),
    "Jaw": (0, 1.1, 0.8),
    "Gate": (0, -4.6, 0),
    "DriftA": (0, -0.03, 0),
    "DriftB": (0, -0.03, 0),
}

# What the ice that doesn't move hangs on. It turns with the wolf when the part is on a wall, and the steel on Root doesn't.
STILL = "Still"


def to_blender(v):
    """From the wolf's axes: what comes out of the ring goes up, and the top of its head to the back of the part."""
    v = np.asarray(v, float)
    return np.stack([-v[..., 0], -v[..., 1], v[..., 2] + RING], -1)


def linear(color):
    c = np.array([int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def object_of(channel, pieces, names):
    """One object from lists of (bone, triangles, colors). Every triangle has its own corners, so that the ice stays flat."""
    points = to_blender(np.concatenate([t for _, t, _ in pieces])).reshape(-1, 3)
    own = np.concatenate([np.full(len(t) * 3, names.index(bone or STILL)) for bone, t, _ in pieces])[:, None]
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
        wolf, still = ice.wolf(), [*ice.burst(WIDE, -1.4), *ice.adrift()]
        names = [ROOT, STILL, *BONES]

        def shaded(shards):
            return [(s.bone, s.tris, ice.baked(s.tris, s.colors)) for s in shards]

        white = [(s.bone, s.edges, None) for s in [*wolf, *still] if len(s.edges)]
        hot = [*ice.core(), *(("Head", e) for e in ice.eyes())]
        made += [object_of("Primary", shaded(wolf), names), object_of("Secondary", shaded(still + ice.blizzard(np.array([0, 0, 0]), WIDE - 0.4)), names)]
        made += [object_of("Detail", white, names), object_of("Glow", [(bone, tris, None) for bone, tris in hot], names)]
        made = join(made)
        rig(made, {STILL: (0, 0, 0), **{name: (x, -z, y) for name, (x, y, z) in BONES.items()}})
        return made, removed


def build():
    p = Showpiece("ForbiddenBlink2", SIZE, seed=5)
    pad(p, on(BOTTOM, 7.0), 3.6, 1.2)
    # A low housing with eight feet, which holds the ring close to what carries it.
    p.slab("Primary", on(TOP, -6.4), EIGHT, 0.9, 0.25, both=True)
    for turn in range(8):
        spin = on(TOP, -6.7) @ Matrix.Rotation(math.tau * turn / 8, 4, "Z")
        p.slab("Primary", spin, box(4.3, -0.9, 6.5 if turn % 2 == 0 else 6.9, 0.9, 0.3), 1.2, 0.25, both=True)
        p.slab("Accent", spin @ Matrix.Translation((0, 0, 1.2)), box(4.9, -0.3, 6.0, 0.3, 0.1), 0.14, 0.05)
    # The ring of coils that the wolf comes through.
    ring = on(TOP, RING - 0.35)
    p.horn("Primary", [(ring @ Matrix.Rotation(math.tau * i / 24, 4, "Z") @ Matrix.Translation((WIDE, 0, 0))).translation for i in range(25)], [0.45], 6)
    steps = [(0, 0.5), (0, 0.8), (0.12, 0.8), (0.16, 0.64), (0.40, 0.74), (0.5, 0.62), (0.62, 0.74), (0.84, 0.64), (0.88, 0.8), (1, 0.8), (1, 0.5)]
    for i in range(12):
        spin = ring @ Matrix.Rotation(math.tau * (i + 0.5) / 12, 4, "Z")
        half = math.pi * WIDE / 12 * 0.74
        p.turned("Primary", spin @ Vector((WIDE, -half, 0)), spin @ Vector((WIDE, half, 0)), steps, 8)
    return p


def light(objects):
    """What every mech carries, and what everybody sees from further away than the closest few."""
    most = {"Primary": 2600, "Secondary": 1300, "Accent": 300, "Hardware": 3500, "Glow": 500, "Detail": 2200}
    return lighten(objects, most)
