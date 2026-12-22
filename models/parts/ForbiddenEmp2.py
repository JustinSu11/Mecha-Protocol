"""Lightning Dragon: the second Forbidden EMP. Boulders float over a black core, and a dragon of lightning is coiled through them.

Justin asked for it on 2026-12-22 and approved the film in docs/references/lightning-dragon. It is a showpiece: it has bones, which
src/client/LightningDragon.luau moves. ForbiddenEmp2.json is the pose from the film, in the game's axes: 12 numbers for each
bone of the dragon and for each boulder, the first three columns of a matrix and then the place."""

import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix

from kit.block import BOTTOM, TOP, on
from kit.bones import ROOT, color, join, lighten, object_from, rig
from kit.dragon import LEGS, SPINE, Dragon, cut, surface, worn
from kit.dragon_skin import BLACK, METAL, PAINT, linear, on_paint
from kit.kit import Part, box
from kit.panel import pad

GRADE = "Forbidden"
COLORS = (*PAINT.values(), "#eac49a")
MATERIALS = {"Hardware": "Slate"}
GLOW = "#589cff"
SIZE = (14, 14, 14)
CORE = np.array([0, -2.2, 0])  # the middle of the black ball
LEAN = (0.34, 0.3)  # how its disk leans, as in src/shared/LightningDragon.luau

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


def crawl(p, f, first, pick, branches, steps, wide, lift):
    """Thin strips that wander over a stone from where the way `first` leaves its middle. Returns their points and triangles."""
    middle = p.mean(0)
    size = np.linalg.norm(p - middle, axis=1).mean()
    a, b, c = (p[f[:, k]] for k in range(3))
    e, g = b - a, c - a

    def surface_at(way):
        """Where a line from the middle of the stone leaves it, and which way is out there."""
        h = np.cross(way, g)
        det = (e * h).sum(1)
        det = np.where(np.abs(det) < 1e-9, 1e-9, det)
        t = middle - a
        u, q = (t * h).sum(1) / det, np.cross(t, e)
        v, far = (way * q).sum(1) / det, (g * q).sum(1) / det
        hit = np.where((u >= 0) & (v >= 0) & (u + v <= 1) & (far > 0), far, -1)
        k = hit.argmax()
        out = np.cross(e[k], g[k])
        return middle + way * hit[k], out / np.linalg.norm(out)

    points, faces = [], []
    first = first / np.linalg.norm(first)
    right = np.cross(first, [0.3, 1, 0.2])
    right /= np.linalg.norm(right)
    up, turn = np.cross(right, first), pick.uniform(0, math.tau)
    for branch in range(branches):
        way, angle, long = first, turn + branch * math.tau / branches + pick.uniform(-0.4, 0.4), int(pick.integers(*steps))
        for k in range(long + 1):
            at, out = surface_at(way)
            angle += pick.uniform(-0.7, 0.7)
            go = right * math.cos(angle) + up * math.sin(angle)
            side = np.cross(out, go)
            side *= wide * size * (1 - k / long) ** 0.8 / max(np.linalg.norm(side), 1e-6)
            points += [at + out * lift - side, at + out * lift + side]
            n = len(points)
            if k:
                faces += [(n - 4, n - 2, n - 3), (n - 3, n - 2, n - 1)]
            way = way + go * 0.17
            way /= np.linalg.norm(way)
    return np.array(points), np.array(faces)


def worn_edges(p, f, pick):
    """Light chipped strips along the sharp edges of a stone."""
    way = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    sides = {}
    for k, (a, b, c) in enumerate(f):
        for i, j in ((a, b), (b, c), (c, a)):
            sides.setdefault((min(i, j), max(i, j)), []).append(k)
    points, faces = [], []
    middle = p.mean(0)
    for (i, j), found in sides.items():
        a, b = p[i], p[j]
        long = np.linalg.norm(b - a)
        # Only edges that stick out, and not all of them.
        if len(found) != 2 or long < 0.2 or way[found[0]] @ way[found[1]] > 0.86 or pick.uniform() < 0.25:
            continue
        if (p[f[found[1]]].mean(0) - a) @ way[found[0]] > 0:
            continue
        out = way[found[0]] + way[found[1]]
        out /= np.linalg.norm(out)
        side = np.cross(out, (b - a) / long) * pick.uniform(0.012, 0.03)
        center = a + (b - a) * pick.uniform(0.3, 0.7)
        n = len(points)
        points += [q + out * 0.008 for q in (a, center - side, b, center + side)]
        faces += [(n, n + 1, n + 2), (n, n + 2, n + 3)] if np.cross(center - side - a, b - a) @ (a - middle) > 0 else [(n, n + 2, n + 1), (n, n + 3, n + 2)]
    return np.array(points).reshape(-1, 3), np.array(faces, int).reshape(-1, 3)


def broken(shape, rock, ways, points, faces):
    """Gives the stone its colors. Every side it broke along has its own shade, with light worn edges and dark cracks."""
    pick = np.random.default_rng(40 + shape)
    open_, sharp = worn(lambda q: rock(q / 3) * 3, points * 3, faces)
    corner = faces.ravel()
    p = points[corner]
    way = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    side = (way @ ways.T).argmax(1)
    tone = 0.47 + 0.1 * way @ [0.4, 0.8, 0.45] + pick.normal(0, 0.09, len(ways))[side] + pick.normal(0, 0.015, len(faces))
    light = np.repeat(tone, 3) + 0.1 * noise(p, 3.5, shape + 70) + 0.75 * np.clip(sharp[corner] - 0.2, 0, 0.6)
    light *= 0.35 + 0.65 * open_[corner] ** 1.5
    found = [(p, np.arange(len(p)).reshape(-1, 3), np.clip(light, 0.05, 1))]
    if len(faces) > 100:
        edges, strips = worn_edges(points, faces, pick)
        found.append((edges, strips, np.full(len(edges), 0.78)))
        for _ in range(3):
            lines, strips = crawl(points, faces, pick.normal(size=3), pick, 2, (4, 8), 0.028, 0.006)
            found.append((lines, strips, np.full(len(lines), 0.1)))
    start = np.cumsum([0] + [len(x[0]) for x in found])
    light = np.concatenate([x[2] for x in found])
    colors = light[:, None] ** 2.2 * linear(PAINT["Hardware"])
    return np.concatenate([x[0] for x in found]), np.concatenate([x[1] + n for x, n in zip(found, start)]), colors


def boulders():
    """Six broken blocks of rock, cut by planes, with worn edges, layers and cracks, and one small stone. Each is about 1 in radius."""
    pick, out = np.random.default_rng(21), []
    wide = [(1, 0.8, 0.9), (1.1, 0.6, 0.8), (0.8, 1.05, 0.8), (1.15, 0.72, 0.7), (0.9, 0.9, 1.0), (1.2, 0.5, 0.95), (1, 0.7, 0.85)]
    for shape, stretch in enumerate(wide):
        ways = pick.normal(size=(24, 3))
        ways /= np.linalg.norm(ways, axis=1, keepdims=True)
        far = pick.uniform(0.62, 0.95, 24)
        cracks = pick.normal(size=(2, 3))
        cracks /= np.linalg.norm(cracks, axis=1, keepdims=True)
        offs = pick.uniform(-0.2, 0.3, 2)

        def rock(q, ways=ways, far=far, cracks=cracks, offs=offs, stretch=stretch, shape=shape):
            p = q / np.array(stretch)
            d = np.log(np.exp((p @ ways.T - far) * 40).sum(-1)) / 40
            d = cut(d, np.linalg.norm(p, axis=-1) - 1.2, 0.1)  # the planes alone can leave a side open
            d = d + 0.012 * noise(p, 3.2, shape) + 0.01 * noise(p, 9, shape + 50)
            step = p @ ways[0] * 5
            d = d + 0.022 * (np.abs(step - np.floor(step) - 0.5) < 0.12)
            # The small stone is too small for cracks.
            for a, b in zip(cracks, offs) if shape < 6 else ():
                d = d + 0.07 * np.exp(-(((p @ a - b + 0.06 * noise(p, 5, shape + 9)) / 0.035) ** 2))
            return d

        out.append(broken(shape, rock, ways, *surface(rock, (-1.9,) * 3, (1.9,) * 3, *((0.05, 420) if shape < 6 else (0.25, 36)))))
    return out


class Showpiece(Part):
    """Floating is the idea here, so nothing counts as loose, and hidden faces are only looked for in the foot."""

    def loose(self, without_detail):
        return []

    def finish(self):
        made, removed = super().finish()
        # The foot and the core are plain: dark metal, and black for the ball. Only the trim of the claws is Detail.
        for o in made:
            channel = o.name.split(".")[0]
            o.data.name = {"Hardware": "Primary", "Secondary": "Primary", "Accent": "Detail"}.get(channel, channel)
            at = np.array([v.co for v in o.data.vertices])
            ball = (np.hypot(at[:, 0], at[:, 1]) < 1.25) & (np.abs(at[:, 2] - CORE[1]) < 1.25)
            plain = np.where(ball[:, None], linear(BLACK), linear(METAL))
            color(o.data, on_paint("Primary", plain) if o.data.name.startswith("Primary") else np.ones_like(at))
            # The ball moves with the scene when the part is on a wall. It hangs on the bone in its own middle.
            for name, own in (("Orbit", ball), (ROOT, ~ball)):
                if own.any():
                    o.vertex_groups.new(name=name).add(np.flatnonzero(own).tolist(), 1, "REPLACE")
        made += self.dragon() + self.stones() + self.veins()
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
        for channel, (points, faces, bones, weights, colors) in shape.channels().items():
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
            made.append(object_from(channel, to_blender(out), faces, own, much, names, on_paint(channel, colors) if channel in PAINT else None))
        return made

    def stones(self):
        shapes, pick, made = boulders(), np.random.default_rng(5), []
        points, faces, bones, shades, count = [], [], [], [], 0
        for i, stone in enumerate(POSE["rocks"]):
            p, f, shade = shapes[stone["shape"]]
            points.append(place(stone["at"], p))
            shades.append(shade)
            faces.append(f + count)
            bones += [i] * len(p)
            count += len(p)
        # Gravel. A third of it circles the core, and the rest hangs around the boulders.
        p, f, shade = shapes[6]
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
            shades.append(shade)
            faces.append(f + count)
            bones += [bone] * len(p)
            count += len(p)
        bones = np.array(bones)[:, None]
        names = [f"Rock{i + 1}" for i in range(17)] + ["Orbit"]
        made.append(object_from("Hardware", to_blender(np.concatenate(points)), np.concatenate(faces), bones, np.ones_like(bones, float), names, on_paint("Hardware", np.concatenate(shades))))
        return made

    def veins(self):
        """Glowing cracks on the side of each boulder that the core pulls at. They are thin strips."""
        shapes, pick = boulders(), np.random.default_rng(8)
        points, faces, bones, count = [], [], [], 0
        for i, stone in enumerate(POSE["rocks"]):
            p, f, _ = shapes[stone["shape"]]
            p = place(stone["at"], p)
            lines, strips = crawl(p, f, CORE - p.mean(0), pick, 4, (5, 9), 0.05, 0.03)
            points.append(lines)
            faces.append(strips + count)
            bones += [i] * len(lines)
            count += len(lines)
        bones = np.array(bones)[:, None]
        names = [f"Rock{i + 1}" for i in range(17)]
        return [object_from("Glow", to_blender(np.concatenate(points)), np.concatenate(faces), bones, np.ones_like(bones, float), names)]


def build():
    assert len(POSE["bones"]) == LEGS + len(LIMBS)
    p = Showpiece("ForbiddenEmp2", SIZE, seed=77)
    pad(p, on(BOTTOM, 7.0), 3.6, 1.4)
    p.turned("Secondary", (0, 0, -6.0), (0, 0, -4.7), [(0, 4.6), (0.15, 5.4), (0.55, 5.4), (0.75, 4.8), (1, 4.6)], 28)
    p.turned("Primary", (0, 0, -4.9), (0, 0, -4.5), [(0, 4.5), (0.6, 4.5), (1, 4.2), (1, 1.6), (0, 1.2)], 28)
    p.turned("Secondary", (0, 0, -4.85), (0, 0, -4.6), [(0, 1.5), (1, 1.3)], 24)
    for i in range(8):
        lug = on(TOP, -5.9) @ Matrix.Rotation(math.tau * (i + 0.5) / 8, 4, "Z")
        p.slab("Secondary", lug, box(4.5, -0.6, 5.9, 0.6, 0.2), 0.95, 0.15, both=True)
    # Three claws that used to hold the emitter, bent open.
    for i in range(3):
        a = math.tau * (i + 0.25) / 3
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 4.6, s * 4.6, -5.0), (c * 5.6, s * 5.6, -3.8), (c * 6.0, s * 6.0, -2.4), (c * 5.4, s * 5.4, -1.2)], [0.85, 0.75, 0.55, 0.12], 6, 0.6, (-s, c, 0))
        p.horn("Accent", [(c * 5.0, s * 5.0, -5.1), (c * 6.1, s * 6.1, -3.9), (c * 6.45, s * 6.45, -2.7)], [0.3, 0.28, 0.1], 6)
    # The core that holds it all up. The game adds the disk of light around it.
    p.ball("Primary", (0, 0, CORE[1]), 1.2, 28)
    return p


def disk():
    """The gas around the black hole as one glowing ring, for where the game draws none of its effects."""
    around = np.arange(44) / 44 * 2 * np.pi
    # Across the ring, from its inner edge over the top to its thin outer edge and back underneath: radius and height.
    across = np.array([[1.6, 0], [1.75, 0.07], [2.6, 0], [1.75, -0.07]])
    p = np.array([[r * np.cos(a), h, r * np.sin(a)] for a in around for r, h in across])
    x, z = LEAN
    turn_x = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    turn_z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    p = p @ (turn_x @ turn_z).T + CORE
    f = []
    for i in range(44):
        for k in range(4):
            a, b, c, d = i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) % 44 * 4 + (k + 1) % 4, (i + 1) % 44 * 4 + k
            f += [(a, b, c), (a, c, d)]
    return object_from("Glow", to_blender(p), f, np.zeros((len(p), 1), int), np.ones((len(p), 1)), ["Orbit"])


def light(objects):
    # Without the gravel, the worn edges and the cracks of the boulders, which nobody sees from further away.
    small = {"Hardware": 60}
    most = {"Primary": 3600, "Secondary": 1000, "Accent": 2000, "Hardware": 2600, "Glow": 2600, "Detail": 0}
    made = lighten(objects, most, small)
    glow = [o for o in made if o.name.startswith("Glow")]
    glow.append(disk())
    glow[1].data.materials.append(glow[0].data.materials[0])
    with bpy.context.temp_override(active_object=glow[0], object=glow[0], selected_objects=glow, selected_editable_objects=glow):
        bpy.ops.object.join()
    return made
