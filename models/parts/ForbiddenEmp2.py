"""Lightning Dragon: the second Forbidden EMP. Boulders float over a black core, and a dragon of lightning is coiled through them.

Justin asked for it on 2026-12-22 and approved the film in docs/references/lightning-dragon. It is a showpiece: it has bones, which
src/client/LightningDragon.luau moves. ForbiddenEmp2.json is the pose from the film, in the game's axes: 12 numbers for each
bone of the dragon and for each boulder, the first three columns of a matrix and then the place."""

import json
import math
import os

import numpy as np
from mathutils import Matrix

from kit.block import BOTTOM, TOP, on
from kit.bones import join, object_from, rig
from kit.dragon import LEGS, SPINE, Dragon, cut, surface
from kit.kit import Part, box
from kit.panel import pad

GRADE = "Forbidden"
COLORS = ("#1b2550", "#444873", "#b0401a", "#a3968a", "#5e1a14")
MATERIALS = {"Hardware": "Slate"}
GLOW = "#4a7dff"
SIZE = (14, 14, 14)
CORE = np.array([0, -2.2, 0])  # the middle of the black ball

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ForbiddenEmp2.json")) as f:
    POSE = json.load(f)
LIMBS = [f"{end}{side}{half}" for end in ("Front", "Back") for side in ("Left", "Right") for half in ("Arm", "Paw")]


def place(numbers, points):
    m = np.array(numbers).reshape(3, 4)
    return points @ m[:, :3].T + m[:, 3]


def to_blender(points):
    return np.stack([points[:, 0], -points[:, 2], points[:, 1]], 1)


def noise(q, size, seed):
    r, d = np.random.default_rng(seed), 0
    for k in range(5):
        d = d + np.sin(q @ (r.normal(size=3) * size * (1 + k * 0.5)) + r.uniform(0, 6.3)) / (1 + k * 0.6)
    return d / 2.4


def boulders():
    """Six broken blocks of rock, cut by planes, with worn edges, layers and cracks, and one small stone. Each is about 1 in radius."""
    pick, out = np.random.default_rng(21), []
    wide = [(1, 0.8, 0.9), (1.1, 0.6, 0.8), (0.8, 1.05, 0.8), (1.15, 0.72, 0.7), (0.9, 0.9, 1.0), (1.2, 0.5, 0.95), (1, 0.7, 0.85)]
    for shape, stretch in enumerate(wide):
        ways = pick.normal(size=(15, 3))
        ways /= np.linalg.norm(ways, axis=1, keepdims=True)
        far = pick.uniform(0.6, 0.9, 15)
        cracks = pick.normal(size=(2, 3))
        cracks /= np.linalg.norm(cracks, axis=1, keepdims=True)
        offs = pick.uniform(-0.2, 0.3, 2)

        def rock(q, ways=ways, far=far, cracks=cracks, offs=offs, stretch=stretch, shape=shape):
            p = q / np.array(stretch)
            d = np.log(np.exp((p @ ways.T - far) * 26).sum(-1)) / 26
            d = cut(d, np.linalg.norm(p, axis=-1) - 1.2, 0.1)  # the planes alone can leave a side open
            d = d + 0.035 * noise(p, 3.2, shape) + 0.014 * noise(p, 9, shape + 50)
            step = p @ ways[0] * 5
            d = d + 0.022 * (np.abs(step - np.floor(step) - 0.5) < 0.12)
            # The small stone is too small for cracks.
            for a, b in zip(cracks, offs) if shape < 6 else ():
                d = d + 0.07 * np.exp(-(((p @ a - b + 0.06 * noise(p, 5, shape + 9)) / 0.07) ** 2))
            return d

        out.append(surface(rock, (-1.9,) * 3, (1.9,) * 3, *((0.05, 360) if shape < 6 else (0.25, 36))))
    return out


class Showpiece(Part):
    """Floating is the idea here, so nothing counts as loose, and hidden faces are only looked for in the foot."""

    def loose(self, without_detail):
        return []

    def finish(self):
        made, removed = super().finish()
        made += self.dragon() + self.stones()
        made = join(made)
        at = {name: tuple(to_blender(np.array([place]))[0]) for name, place in POSE["at"].items()}
        rig(made, {**at, "Orbit": tuple(to_blender(CORE[None])[0])})
        return made, removed

    def dragon(self):
        poses = np.array(POSE["bones"]).reshape(-1, 3, 4)
        shape = Dragon()
        rest = np.array(shape.rest)
        # The model bends along all 48 bones once, here. In the game fewer of them move it, so each point follows the two nearest.
        few = POSE["spine"]
        names = [f"Spine{i + 1}" for i in range(len(few))] + ["Jaw", *LIMBS]
        made = []
        for channel, (points, faces, bones, weights) in shape.channels().items():
            out = np.zeros_like(points)
            for k in range(4):
                b = bones[:, k]
                moved = np.einsum("nij,nj->ni", poses[b][:, :, :3], points - rest[b]) + poses[b][:, :, 3]
                out += moved * weights[:, k : k + 1]
            own, much = np.zeros((len(points), 8), int), np.zeros((len(points), 8))
            for k in range(4):
                b = bones[:, k]
                on_spine = b < SPINE
                step = np.interp(b, few, np.arange(len(few)))
                low = np.minimum(step.astype(int), len(few) - 2)
                own[:, 2 * k] = np.where(on_spine, low, b - SPINE + len(few))
                much[:, 2 * k] = weights[:, k] * np.where(on_spine, 1 - step + low, 1)
                own[:, 2 * k + 1], much[:, 2 * k + 1] = low + 1, weights[:, k] * np.where(on_spine, step - low, 0)
            made.append(object_from(channel, to_blender(out), faces, own, much, names))
        return made

    def stones(self):
        shapes, pick, made = boulders(), np.random.default_rng(5), []
        points, faces, bones, count = [], [], [], 0
        for i, stone in enumerate(POSE["rocks"]):
            p, f = shapes[stone["shape"]]
            points.append(place(stone["at"], p))
            faces.append(f + count)
            bones += [i] * len(p)
            count += len(p)
        # Gravel. A third of it circles the core, and the rest hangs around the boulders.
        p, f = shapes[6]
        for i in range(46):
            size, circles = 0.07 + 0.17 * pick.uniform() ** 2, i % 3 == 0
            if circles:
                r, a = pick.uniform(4.6, 6.6), pick.uniform(0, math.tau)
                at, bone = np.array([r * math.sin(a), pick.uniform(-3.4, 4), r * math.cos(a)]), 17
            else:
                bone = int(pick.integers(17))
                way = pick.normal(size=3)
                middle = np.array(POSE["rocks"][bone]["at"]).reshape(3, 4)[:, 3]
                at = np.clip(middle + way / np.linalg.norm(way) * pick.uniform(1.6, 2.6), -6.6, 6.6)
                at[1] = max(at[1], -3.8)
            points.append(p * size + at)
            faces.append(f + count)
            bones += [bone] * len(p)
            count += len(p)
        bones = np.array(bones)[:, None]
        names = [f"Rock{i + 1}" for i in range(17)] + ["Orbit"]
        made.append(object_from("Hardware", to_blender(np.concatenate(points)), np.concatenate(faces), bones, np.ones_like(bones, float), names))
        return made


def build():
    assert len(POSE["bones"]) == LEGS + len(LIMBS)
    p = Showpiece("ForbiddenEmp2", SIZE, seed=77)
    pad(p, on(BOTTOM, 7.0), 3.6, 1.4)
    p.turned("Secondary", (0, 0, -6.0), (0, 0, -4.7), [(0, 4.6), (0.15, 5.4), (0.55, 5.4), (0.75, 4.8), (1, 4.6)], 28)
    p.turned("Primary", (0, 0, -4.9), (0, 0, -4.5), [(0, 4.5), (0.6, 4.5), (1, 4.2), (1, 1.6), (0, 1.2)], 28)
    p.turned("Glow", (0, 0, -4.85), (0, 0, -4.6), [(0, 1.5), (1, 1.45)], 24)
    for i in range(8):
        lug = on(TOP, -5.9) @ Matrix.Rotation(math.tau * (i + 0.5) / 8, 4, "Z")
        p.slab("Secondary", lug, box(4.5, -0.6, 5.9, 0.6, 0.2), 0.95, 0.15, both=True)
    # Three claws that used to hold the emitter, bent open.
    for i in range(3):
        a = math.tau * (i + 0.25) / 3
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 4.6, s * 4.6, -5.0), (c * 5.6, s * 5.6, -3.8), (c * 6.0, s * 6.0, -2.4), (c * 5.4, s * 5.4, -1.2)], [0.85, 0.75, 0.55, 0.12], 6, 0.6, (-s, c, 0))
        p.horn("Accent", [(c * 5.0, s * 5.0, -5.1), (c * 6.1, s * 6.1, -3.9), (c * 6.45, s * 6.45, -2.7)], [0.3, 0.28, 0.1], 6)
    # The core that holds it all up: a dark ball in a collar, and a thin broken ring of light around it.
    p.ball("Primary", (0, 0, CORE[1]), 0.95, 24)
    p.turned("Glow", (0, 0, CORE[1] - 0.09), (0, 0, CORE[1] + 0.09), [(0, 0.9), (0, 1.02), (0.5, 1.08), (1, 1.02), (1, 0.9)], 36)
    for i in range(5):
        path = [math.tau * (i + 0.72 * k / 7) / 5 for k in range(8)]
        r = 1.75 + 0.12 * (i % 2)
        p.horn("Glow", [(math.cos(a) * r, math.sin(a) * r, CORE[1] + 0.25 * math.cos(a)) for a in path], [0.02, 0.05, 0.07, 0.08, 0.08, 0.07, 0.05, 0.02], 6)
    return p
