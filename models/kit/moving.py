"""A showpiece made of stiff pieces that each hang on a bone of their own, such as the gears of a clock."""

import math
from contextlib import contextmanager

import numpy as np
from mathutils import Vector

from kit.bones import ROOT, color, join, rig
from kit.kit import Part


class Moving(Part):
    """What is built inside `with p.on_bone(name)` moves with that bone, and the rest stays still. `places` says where each bone
    is, in Blender's axes. `shade` is how much of the channel's paint is left, for a second metal in the same channel."""

    def __init__(self, name, size, places, seed=1):
        super().__init__(name, size, seed)
        self.places, self.moving = places, []
        # Objects that hang on their bones already, such as painted glass.
        self.glass = []

    @contextmanager
    def on_bone(self, bone=ROOT, shade=(1, 1, 1)):
        own, still = Part(self.name, self.size), self.mesh
        self.mesh = own.mesh
        yield
        own.mesh, self.mesh = self.mesh, still
        self.moving.append((bone, shade, own))

    def loose(self, without_detail):
        """A gear hangs on its axle with some air around it, so nothing counts as loose."""
        return []

    def finish(self):
        made, removed = super().finish()
        for o in made:
            color(o.data, np.ones((len(o.data.vertices), 3)))
        for bone, shade, part in self.moving:
            own, gone = part.finish()
            removed += gone
            for o in own:
                color(o.data, np.tile(np.array(shade, float), (len(o.data.vertices), 1)))
                o.vertex_groups.new(name=bone).add(range(len(o.data.vertices)), 1, "REPLACE")
            made += own
        made = join(made + self.glass)
        rig(made, self.places)
        return made, removed


def ring(p, channel, place, outer, inner, low, high, sides=32, soft=0.06):
    """A flat ring with soft edges on both sides."""
    steps = [(inner, low), (outer - soft, low), (outer, low + soft), (outer, high - soft), (outer - soft, high), (inner, high)]
    turns = [math.tau * i / sides for i in range(sides)]
    p.loft(channel, place, [[(math.cos(a) * r, math.sin(a) * r, z) for a in turns] for r, z in steps], caps=False)


def gear(p, channel, place, r, teeth, deep, tooth, spokes=5):
    """A gear that lies in the plane, from height 0 to `deep`: a toothed rim, tapered spokes and a hub with a collar."""
    step, soft = math.tau / teeth, 0.07
    turns = [((i + a) * step, out) for i in range(teeth) for a, out in ((-0.30, 0), (-0.17, 1), (0.17, 1), (0.30, 0))]
    rim = r - tooth - r * 0.16

    def around(low, z):
        return [(math.cos(a) * (r - tooth * (1 - out) - low), math.sin(a) * (r - tooth * (1 - out) - low), z) for a, out in turns]

    def within(z):
        return [(math.cos(a) * rim, math.sin(a) * rim, z) for a, _ in turns]

    p.loft(channel, place, [within(0), around(0, 0), around(0, deep - soft), around(soft, deep), within(deep)], caps=False)
    hub = r * 0.26
    for i in range(spokes):
        a = math.tau * (i + 0.5) / spokes
        c, s = math.cos(a), math.sin(a)
        arm = [(hub * 0.8, -r * 0.09), (rim + 0.08, -r * 0.055), (rim + 0.08, r * 0.055), (hub * 0.8, r * 0.09)]
        p.slab(channel, place, [(x * c - y * s, x * s + y * c) for x, y in arm], deep * 0.72, 0.05)
    p.turned(channel, place @ Vector((0, 0, -0.02)), place @ Vector((0, 0, deep + 0.12)), [(0, hub), (0.75, hub), (0.88, hub * 0.86), (1, hub * 0.8)], 12)

