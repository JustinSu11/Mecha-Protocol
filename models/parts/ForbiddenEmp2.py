"""Lightning Dragon: the second Forbidden EMP. Boulders float over a black core, and a dragon of lightning is coiled through them.

Justin asked for it on 2026-12-22 and approved the film in docs/references/lightning-dragon. It is a showpiece: it has bones, which
src/client/LightningDragon.luau moves. ForbiddenEmp2.json is the pose from the film, in the game's axes: 12 numbers for each
bone of the dragon and for each boulder, the first three columns of a matrix and then the place."""

import itertools
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from kit.bones import ROOT, color, join, lighten, object_from, rig
from kit.dragon import LEGS, SPINE, Dragon, cut, surface, worn
from kit.dragon_skin import BLACK, METAL, PAINT, linear, on_paint
from kit.kit import Part, _curve, inset

GRADE = "Forbidden"
# Roblox shows the rocks greyer than Blender does, so they get a warmer paint over the same shades.
COLORS = (*{**PAINT, "Hardware": "#e6a878"}.values(), "#eac49a")
MATERIALS = {"Hardware": "Slate"}
GLOW = "#589cff"
SIZE = (14, 14, 14)
CORE = np.array([0, -2.2, 0])  # the middle of the black ball

# Below this height, the first boulder is squeezed to this share of its depth.
FLAT = (0.6, 0.55)
# The metals of the foot, all of them shares of the paint: the shade in the gaps, plates, worn edges, steel and the winding of its
# coil. The bright rim around the well is the paint itself.
GAP, PLATE, WORN, STEEL = "#0b0a0f", "#312f3d", "#565468", "#8f93a4"
WIRE, BETWEEN, RIM = "#8f5c34", "#1f110a", PAINT["Primary"]

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ForbiddenEmp2.json")) as f:
    POSE = json.load(f)
LIMBS = [f"{end}{side}{half}" for end in ("Front", "Back") for side in ("Left", "Right") for half in ("Arm", "Paw")]


def place(numbers, points):
    m = np.array(numbers).reshape(3, 4)
    return points @ m[:, :3].T + m[:, 3]


def boulder(i, stone, points):
    """The points of boulder `i` where it floats. The first one, which the dragon stands on, has a flatter underside, so that dark
    space stays between it and the black hole. Danny's agent asked for that on 2026-12-22."""
    out = place(stone["at"], points)
    if i == 0:
        out[:, 1] = np.where(out[:, 1] < FLAT[0], FLAT[0] + (out[:, 1] - FLAT[0]) * FLAT[1], out[:, 1])
    return out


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


def breaks():
    """For each kind of boulder: how far it is stretched, the planes it broke along, and its cracks."""
    pick, out = np.random.default_rng(21), []
    wide = [(1, 0.8, 0.9), (1.1, 0.6, 0.8), (0.8, 1.05, 0.8), (1.15, 0.72, 0.7), (0.9, 0.9, 1.0), (1.2, 0.5, 0.95), (1, 0.7, 0.85)]
    for stretch in wide:
        ways = pick.normal(size=(24, 3))
        ways /= np.linalg.norm(ways, axis=1, keepdims=True)
        far = pick.uniform(0.62, 0.95, 24)
        cracks = pick.normal(size=(2, 3))
        cracks /= np.linalg.norm(cracks, axis=1, keepdims=True)
        out.append((stretch, ways, far, cracks, pick.uniform(-0.2, 0.3, 2)))
    return out


def boulders():
    """Six broken blocks of rock, cut by planes, with worn edges, layers and cracks, and one small stone. Each is about 1 in radius."""
    out = []
    for shape, (stretch, ways, far, cracks, offs) in enumerate(breaks()):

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
        # The core is a plain black ball. It moves with the scene when the part is on a wall, so it hangs on the bone in its own
        # middle. The trim of the claws is Detail and stays on the foot.
        for o in made:
            is_ball = o.name.startswith("Primary")
            o.data.name = "Primary" if is_ball else "Detail"
            points = len(o.data.vertices)
            color(o.data, np.tile(on_paint("Primary", linear(BLACK)) if is_ball else np.ones(3), (points, 1)))
            o.vertex_groups.new(name="Orbit" if is_ball else ROOT).add(range(points), 1, "REPLACE")
        base = foot(fine=True)
        still = np.zeros((len(base.points), 1), int)
        made.append(object_from("Primary", base.points, base.faces, still, still + 1.0, [ROOT], base.colors()))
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
            points.append(boulder(i, stone, p))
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
            p = boulder(i, stone, p)
            lines, strips = crawl(p, f, CORE - p.mean(0), pick, 4, (5, 9), 0.05, 0.03)
            points.append(lines)
            faces.append(strips + count)
            bones += [i] * len(lines)
            count += len(lines)
        bones = np.array(bones)[:, None]
        names = [f"Rock{i + 1}" for i in range(17)]
        return [object_from("Glow", to_blender(np.concatenate(points)), np.concatenate(faces), bones, np.ones_like(bones, float), names)]


class Metal:
    """A skin of bare triangles with a color for each point. Only what shows gets built, because every mech carries it."""

    def __init__(self):
        self.points, self.faces, self.paints = [], [], []

    def add(self, points, faces, paint):
        """`paint` is one color, or one for each point."""
        start = len(self.points)
        self.points += [tuple(p) for p in points]
        self.faces += [tuple(start + i for i in f) for f in faces]
        self.paints += [paint] * len(points) if isinstance(paint, str) else paint

    def colors(self):
        found = {code: on_paint("Primary", linear(code)) for code in set(self.paints)}
        return np.array([found[code] for code in self.paints])

    def turned(self, steps, sides=32, start=0.0, end=math.tau):
        """A piece turned around z. Each step is (radius, height, paint of the face up to the next step). What lies to the right of
        the way it goes is outside, so it runs up on the outside and then in."""
        whole = end - start > math.tau - 0.01
        turns = [start + (end - start) * k / sides for k in range(sides + (not whole))]
        for (r, z, paint), (r2, z2, _) in zip(steps, steps[1:]):
            if not paint:
                continue
            n = len(turns)
            low = [(math.cos(a) * r, math.sin(a) * r, z) for a in turns]
            if r2 < 1e-6:
                self.add([*low, (0, 0, z2)], [(k, (k + 1) % n, n) for k in range(n)], paint)
                continue
            high = [(math.cos(a) * r2, math.sin(a) * r2, z2) for a in turns]
            around = [(k, (k + 1) % n) for k in range(sides)]
            if r < 1e-6:
                self.add([(0, 0, z), *high], [(0, j + 1, i + 1) for i, j in around], paint)
                continue
            self.add(low + high, [f for i, j in around for f in ((i, j, j + n), (i, j + n, i + n))], paint)

    def bar(self, angle, outline, wide, paint, edge="", soft=0.08, hidden=(), at=0.0):
        """An outline of (radius, height), counterclockwise, that is `wide` studs across at this angle. Its two sides get worn edges.
        `hidden` are the edges of the outline that lie inside other pieces."""
        c, s = math.cos(angle), math.sin(angle)

        def put(r, t, z):
            return (r * c - t * s, r * s + t * c, z)

        n, small = len(outline), [tuple(q) for q in inset(outline, soft)] if soft else []
        shown = [i for i in range(n) if i not in hidden]
        half = wide / 2
        rows = [(small, at - half), (outline, at - half + soft), (outline, at + half - soft), (small, at + half)]
        if not soft:
            small, rows = outline, [(outline, at - half), (outline, at + half)]
        for k, ((a, t), (b, u)) in enumerate(zip(rows, rows[1:])):
            points = [put(r, t, z) for r, z in a] + [put(r, u, z) for r, z in b]
            faces = [f for i in shown for j in ((i + 1) % n,) for f in ((i, i + n, j + n), (i, j + n, j))]
            self.add(points, faces, paint if k == 1 or not soft else edge or paint)
        self.add([put(r, at - half, z) for r, z in small], [tuple(range(n))], paint)
        self.add([put(r, at + half, z) for r, z in small], [tuple(reversed(range(n)))], paint)

    def bolt(self, x, y, z, r, up):
        """A hexagon head that looks up (1) or down (-1), or is flatter than usual."""
        ways = [math.tau * i / 6 + 0.3 for i in range(6)]
        points = [(x + math.cos(a) * r * k, y + math.copysign(math.sin(a) * r * k, up * math.sin(a)), z + up * h) for k, h in ((1, 0), (0.86, 0.13)) for a in ways]
        self.add(points, [*((i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)), tuple(range(6, 12))], STEEL)

    def claw(self, points, radii, wide, steps):
        """A curved horn with six edges that ends in a point."""
        path, last, rings = _curve([Vector(q) for q in points], steps), Vector(wide), []
        for i, q in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            last = (last - t * last.dot(t)).normalized()
            v, x = t.cross(last), i / (len(path) - 1) * (len(radii) - 1)
            low = min(int(x), len(radii) - 2)
            r = radii[low] + (radii[low + 1] - radii[low]) * (x - low)
            rings.append([tuple(q + (last * math.cos(a) + v * math.sin(a) * 0.6) * r) for a in (math.tau * k / 6 for k in range(6))])
        faces = [(g * 6 + i, g * 6 + (i + 1) % 6, g * 6 + 6 + (i + 1) % 6, g * 6 + 6 + i) for g in range(len(rings) - 1) for i in range(6)]
        self.add(sum(rings, []), [*faces, tuple(range(len(rings) * 6 - 6, len(rings) * 6))], METAL)


def foot(fine=False):
    """The machine that holds the black hole up: a coil wound around it in a groove, eight clamps over the coil, vents between them, a
    stepped well under the ball, and ribs with a bolted cover below. `fine` is for up close."""
    p = Metal()
    # Where the part joins the mech: a collar with six keys. The flat ring in its middle ends at the edge of the block too, so that a
    # narrow mount doesn't float.
    collar = [(0, -6.9, GAP), (1.24, -6.9, GAP), (1.32, -7, METAL), (1.75, -7, METAL), (1.85, -6.55, GAP), (2.45, -6.55, METAL), (2.6, -7, METAL)]
    p.turned([*collar, (3.46, -7, WORN), (3.6, -6.84, METAL), (3.6, -6.32, GAP), (2.9, -6.12, None)], 16)
    for i in range(6):
        a = math.pi * i / 3
        p.bar(a, [(1.8, -6.5), (1.8, -6.84), (2.5, -6.84), (2.5, -6.5)], 0.6, PLATE, WORN, 0, (0, 2, 3))
        p.bolt(math.cos(a + 0.5) * 1.0, math.sin(a + 0.5) * 0.96, -6.9, 0.15, -0.75)
    # The cover under the drum and the ribs that carry it.
    p.turned([(2.9, -6.12, METAL), (4.5, -6.12, PLATE), (4.62, -6.0, METAL), (5.33, -5.92, WORN), (5.4, -5.85, METAL), (5.4, -5.7, GAP), (4.66, -5.68, GAP), (4.66, -5.1, GAP)])
    for i in range(16):
        a = math.tau * i / 16 + math.pi / 16
        p.bar(a, [(3.3, -6.05), (3.3, -6.6), (3.75, -6.6), (5.05, -6.12), (5.05, -5.9)], 0.24, PLATE, WORN, 0, (0, 3, 4))
        if i % 2:
            p.bolt(math.cos(a + math.pi / 16) * 4.12, math.sin(a + math.pi / 16) * 4.12, -6.12, 0.2, -1)
    # The upper flange, the deck, a thin bright rim, and the steps down into the well.
    p.turned([(4.66, -5.1, GAP), (5.18, -5.1, METAL), (5.18, -4.86, WORN), (5.08, -4.76, METAL), (4.3, -4.5, METAL), (4.12, -4.5, None)])
    p.turned([(3.2, -4.5, METAL), (3.02, -4.5, WORN), (3.0, -4.41, RIM), (2.84, -4.41, METAL), (2.78, -4.74, METAL), (2.34, -4.74, WORN), (2.28, -4.8, METAL), (2.28, -4.98, None)])
    p.turned([(2.28, -4.98, PLATE), (1.84, -4.98, WORN), (1.78, -5.04, METAL), (1.78, -5.24, METAL), (1.3, -5.24, GAP), (1.25, -5.6, GAP), (0.8, -5.6, WORN), (0.62, -5.44, METAL), (0, -5.4, None)], 16)
    step = math.pi / 16
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        c, s = math.cos(a), math.sin(a)
        # The deck under a clamp, and the vent beside it: a dark hole with three slanted blades.
        p.turned([(4.12, -4.5, METAL), (3.2, -4.5, None)], 2, a - step, a + step)
        low, high = a + step, a + 3 * step
        p.turned([(4.12, -4.5, WORN), (4.08, -4.76, GAP), (3.24, -4.76, METAL), (3.2, -4.5, None)], 2, low, high)
        for b, side in ((low, 1), (high, -1)):
            wall = [(math.cos(b) * r, math.sin(b) * r, z) for r, z in ((4.12, -4.5), (4.12, -4.76), (3.2, -4.76), (3.2, -4.5))]
            p.add(wall, [(0, 1, 2, 3)[::side]], METAL)
        for k in range(3):
            r = 3.36 + 0.26 * k
            p.turned([(r + 0.2, -4.74, PLATE), (r + 0.02, -4.48, WORN), (r - 0.05, -4.54, None)], 2, low, high)
        # The clamp reaches from the deck over the coil and under the drum.
        shape = [(4.7, -6.1), (5.72, -6.1), (5.9, -5.92), (5.9, -5.18), (5.66, -4.92), (5.16, -4.72), (4.98, -4.33), (4.0, -4.33), (3.92, -4.41), (3.92, -4.6), (4.7, -4.9)]
        p.bar(a, shape, 1.16, PLATE, WORN, 0.1, (9, 10))
        p.bar(a, [(5.7, -5.8), (5.98, -5.72), (5.98, -5.32), (5.7, -5.2)], 0.56, METAL, WORN, 0, (3,))
        for t in (-0.32, 0.32):
            p.bolt(4.42 * c - t * s, 4.42 * s + t * c, -4.33, 0.18, 1)
        # The coil between two clamps: copper wire, turn by turn.
        turns, low, high = (7 if fine else 5), a + 0.1, a + math.tau / 8 - 0.1
        bend = [(4.68, -5.12), (5.26, -5.22), (5.26, -5.58), (4.68, -5.7)]
        n, points, paints = len(bend), [], []
        for k in range(2 * turns + 1):
            b, on_top = low + (high - low) * k / (2 * turns), k % 2
            for r, z in bend:
                out = 0.04 if on_top else -0.1
                points.append((math.cos(b) * (r + out), math.sin(b) * (r + out), -5.41 + (z + 5.41) * (1.05 if on_top else 0.75)))
                paints.append(WIRE if on_top else BETWEEN)
        p.add(points, [f for k in range(2 * turns) for i in range(n - 1) for q in (k * n + i,) for f in ((q + 1, q + n + 1, q + n), (q + 1, q + n, q))], paints)
    # Three claws that used to hold the emitter, bent open.
    for i in range(3):
        a = math.tau * (i + 0.25) / 3
        c, s = math.cos(a), math.sin(a)
        p.claw([(c * 4.6, s * 4.6, -5.0), (c * 5.6, s * 5.6, -3.8), (c * 6.0, s * 6.0, -2.4), (c * 5.4, s * 5.4, -1.2)], [0.85, 0.75, 0.55, 0.12], (-s, c, 0), 6 if fine else 3)
    return p


def body(planes):
    """The solid that these planes (way out, distance) cut out: for each plane that is left, its corners in order."""
    n = len(planes)
    three = np.array(list(itertools.combinations(range(n), 3)))
    m = planes[three]
    solid = np.abs(np.linalg.det(m[:, :, :3])) > 1e-4
    corners = np.linalg.solve(m[solid][:, :, :3], m[solid][:, :, 3:])[:, :, 0]
    corners = corners[(corners @ planes[:, :3].T <= planes[:, 3] + 1e-6).all(1)]
    corners = corners[np.sort(np.unique(np.round(corners, 4), axis=0, return_index=True)[1])]
    found = {}
    for k in range(n):
        own = corners[np.abs(corners @ planes[k, :3] - planes[k, 3]) < 1e-3]
        if len(own) < 3:
            continue
        middle = own.mean(0)
        u = own[0] - middle
        u /= np.linalg.norm(u)
        v = np.cross(planes[k, :3], u)
        found[k] = own[np.argsort(np.arctan2((own - middle) @ v, (own - middle) @ u))]
    return found


def area(face):
    return np.linalg.norm(np.cross(face[1:-1] - face[0], face[2:] - face[0]).sum(0)) / 2


def volume(faces, planes):
    return sum(area(face) * planes[k, 3] for k, face in faces.items()) / 3


def planned(stretch, ways, far, most, longer):
    """The boulder with only its `most` biggest sides. It stays as big as the whole one, and no corner sticks out far."""
    normals = np.concatenate([ways, np.eye(3), -np.eye(3)]) / np.array(stretch)
    long = np.linalg.norm(normals, axis=1)
    planes = np.column_stack([normals / long[:, None], np.concatenate([far, np.full(6, 1.12)]) / long])
    faces = body(planes)
    planes = planes[list(faces)]
    faces = body(planes)
    whole, reach = volume(faces, planes), max(np.linalg.norm(f, axis=1).max() for f in faces.values())
    while len(planes) > most:
        for k in sorted(faces, key=lambda k: area(faces[k])):
            fewer = np.delete(planes, k, 0)
            left = body(fewer)
            if len(left) == len(fewer) and max(np.linalg.norm(f, axis=1).max() for f in left.values()) < reach * longer:
                planes, faces = fewer, left
                break
        else:
            break
    planes[:, 3] *= (whole / volume(faces, planes)) ** (1 / 3)
    return planes


def layered(planes, outside, pick):
    """The two pieces of a boulder that lost half of a layer. The layer lies flat on the biggest side that looks `outside`. Returns
    their planes and the way that side looks."""
    faces = body(planes)
    k = max(faces, key=lambda k: area(faces[k]) * (1 if planes[k, :3] @ outside > -0.1 else 0.3))
    layer, middle = planes[k, :3], faces[k].mean(0)
    high = planes[k, 3] - 0.2
    gone = np.cross(layer, pick.normal(size=3))
    gone /= np.linalg.norm(gone)
    aside = np.cross(layer, gone)
    # It broke along a bent line, and leans back a little.
    broken_off = [gone * 0.94 * math.cos(x) + aside * 0.94 * math.sin(x) + layer * 0.34 for x in (-0.35, 0.45)]
    spot = middle + gone * pick.uniform(-0.05, 0.15) + layer * (high - middle @ layer)
    upper = [planes - [0, 0, 0, 0.03], *[[[*way, spot @ way]] for way in broken_off], [[*-layer, -high]]]
    upper[0][k, 3] += 0.03
    return (np.vstack([planes, [*layer, high]]), np.vstack(upper)), layer


def low_boulders():
    """The seventeen boulders for the light model, built low instead of made coarser: big flat faces with worn edges, one step where a
    layer broke off, and one glowing crack that runs across. Returns rock and light, each as points, triangles, normals and shares."""
    rock, glow, made = ([], [], [], []), ([], [], [], []), {}

    def add(into, points, faces, way, much):
        start = sum(len(q) for q in into[0])
        into[0].append(np.array(points))
        into[1].extend(tuple(start + i for i in f) for f in faces)
        into[2].append(np.array(way))
        into[3].append(np.asarray(much, float))

    for i, stone in enumerate(POSE["rocks"]):
        shape, size = stone["shape"], np.linalg.norm(np.array(stone["at"]).reshape(3, 4)[:, 0])
        big = size > 0.9
        many = 14 if size > 2 else 9 if size > 1.7 else 8 if big else 7
        if (shape, many) not in made:
            stretch, ways, far, _, _ = breaks()[shape]
            made[shape, many] = planned(stretch, ways, far, many, 1.02 if size > 2 else 1.06 if big else 1.16)
        pick, m = np.random.default_rng(300 + i), np.array(stone["at"]).reshape(3, 4)
        pieces, layer = layered(made[shape, many], (m[:, 3] - CORE) @ m[:, :3] / size, pick)
        solids = [body(planes) for planes in pieces]
        soft = 0.05 if big else 0.07
        for upper, (planes, faces) in enumerate(zip(pieces, solids)):
            near, tones, middles = {}, {}, {}
            for k, face in faces.items():
                middle = face.mean(0)
                off = middle - face
                plain = upper and not big
                worn_off = soft * pick.uniform(0.5, 2.3, len(face))
                off *= np.minimum(0.3, worn_off / np.maximum(np.linalg.norm(off, axis=1), 1e-6))[:, None] * (not plain)
                moved = boulder(i, stone, face + off)
                way = np.cross(moved[1] - moved[0], moved[2] - moved[0])
                way /= np.linalg.norm(way)
                near[k] = {tuple(np.round(q, 3)): (at, way) for q, at in zip(face, moved)}
                middles[k] = way
                tones[k] = 0.46 + 0.1 * planes[k, :3] @ [0.4, 0.8, 0.45] + pick.normal(0, 0.07) + (0 if not upper or k < len(planes) - 3 else -0.14)
                if upper and k == len(planes) - 1:
                    continue  # it lies on the lower piece
                light = tones[k] + 0.22 * noise(face, 2.1, shape + 70)
                add(rock, moved, [(0, a, a + 1) for a in range(1, len(face) - 1)], [way] * len(face), np.clip(light, 0.2, 0.8))
            if plain:
                continue
            # Worn edges between each two sides, and the corners.
            sides, ends = {}, {}
            for k, face in faces.items():
                keys = [tuple(np.round(q, 3)) for q in face]
                for a, b in zip(keys, keys[1:] + keys[:1]):
                    sides.setdefault(frozenset((a, b)), []).append((k, a, b))
                    ends.setdefault(a, []).append(k)
            below = len(planes) - 1 if upper else None  # nobody sees the edges it lies on
            for pair in sides.values():
                if len(pair) != 2 or below in (pair[0][0], pair[1][0]):
                    continue
                (k, a, b), (g, _, _) = pair
                points = [near[k][b], near[k][a], near[g][a], near[g][b]]
                start, end = (tones[k] + tones[g]) / 2 + pick.uniform(-0.02, 0.17, 2)
                # Chipped off flat, so it looks like stone and not like clay.
                out = points[0][1] + points[2][1]
                add(rock, [q[0] for q in points], [(0, 1, 2), (0, 2, 3)], [out / np.linalg.norm(out)] * 4, [end, start, start, end])
            for corner, around in ends.items():
                if len(around) < 3 or below in around:
                    continue
                points = [near[k][corner] for k in around]
                out = sum(q[1] for q in points)
                middle = sum(q[0] for q in points) / len(points)
                u = points[0][0] - middle
                v = np.cross(out / np.linalg.norm(out), u)
                points.sort(key=lambda q: math.atan2((q[0] - middle) @ v, (q[0] - middle) @ u))
                if np.cross(points[1][0] - points[0][0], points[2][0] - points[0][0]) @ out < 0:
                    points.reverse()
                add(rock, [q[0] for q in points], [(0, a, a + 1) for a in range(1, len(points) - 1)], [out / np.linalg.norm(out)] * len(points), [0.58] * len(points))
        split(add, rock, glow, pieces, layer, i, stone)
    return rock, glow


def split(add, rock, glow, pieces, layer, i, stone):
    """One crack across a boulder, from the side that the core pulls at over to its biggest side: a dark gap with light in it."""
    m = np.array(stone["at"]).reshape(3, 4)
    size = np.linalg.norm(m[:, 0])
    first = (CORE - m[:, 3]) @ m[:, :3]
    first /= np.linalg.norm(first)
    right = layer - first * (layer @ first) + 0.02
    right /= np.linalg.norm(right)
    tilt = np.cross(first, right)

    def leaves(way):
        """Where a line from the middle leaves the boulder, and through which side."""
        best = None
        for which, planes in enumerate(pieces):
            slope = planes[:, :3] @ way
            with np.errstate(divide="ignore"):
                t = planes[:, 3] / slope
            into = np.where(slope < 0, t, -np.inf).max()
            k = np.where(slope > 0, t, np.inf).argmin()
            if t[k] > max(into, 0) and (best is None or t[k] > best[0]):
                best = (t[k], which, k)
        return best

    def way_at(x):
        way = first * math.cos(x) + right * math.sin(x) + tilt * 0.12 * math.sin(x * 5.3 + i)
        return way / np.linalg.norm(way)

    spots, count = [], 5
    for k in range(count + 1):
        x = -0.7 + 2.8 * k / count
        now = leaves(way_at(x))
        if spots and now[1:] != spots[-1][1][1:]:
            # It bends exactly where the two sides meet.
            low, high, a, b = spots[-1][0], x, spots[-1][1], now
            for _ in range(18):
                half = (low + high) / 2
                found = leaves(way_at(half))
                if found[1:] == a[1:]:
                    low, a = half, found
                else:
                    high, b = half, found
            if abs(a[0] - b[0]) > 0.02:
                spots += [(low, a), None]
                b = (b[0] / 0.965, *b[1:])
            spots.append((high, (b[0] * 0.965, *b[1:])))
        spots.append((x, now))
    strips = [[]]
    for spot in spots:
        if spot is None:
            strips.append([])
        else:
            strips[-1].append(spot)
    for strip in strips:
        if len(strip) < 2:
            continue
        for into, wide, lift, much in ((rock, 0.075, 0.04, 0.1), (glow, 0.036, 0.085, 1)):
            if into is rock and size < 1.2:
                continue
            points, ways = [], []
            for k, (x, (far, which, side)) in enumerate(strip):
                at, out = way_at(x) * far, pieces[which][side, :3]
                go = way_at(strip[min(k + 1, len(strip) - 1)][0]) - way_at(strip[max(k - 1, 0)][0])
                across = np.cross(out, go)
                across *= wide / max(np.linalg.norm(across), 1e-9) * max(0.12, 1 - (abs(x - 0.7) / 1.4) ** 3)
                points += [at - across, at + across]
                ways += [out, out]
            placed = boulder(i, stone, np.array(points)) + np.array(ways) @ m[:, :3].T * lift / size
            faces = [f for k in range(len(strip) - 1) for f in ((2 * k, 2 * k + 2, 2 * k + 1), (2 * k + 1, 2 * k + 2, 2 * k + 3))]
            add(into, placed, faces, np.array(ways) @ m[:, :3].T / size, [much] * len(points))


def build():
    assert len(POSE["bones"]) == LEGS + len(LIMBS)
    p = Showpiece("ForbiddenEmp2", SIZE, seed=77)
    for i in range(3):
        a = math.tau * (i + 0.25) / 3
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 5.0, s * 5.0, -5.1), (c * 6.1, s * 6.1, -3.9), (c * 6.45, s * 6.45, -2.7)], [0.3, 0.28, 0.1], 6)
    # The core that holds it all up. The game adds the disk of light around it.
    p.ball("Primary", (0, 0, CORE[1]), 1.2, 28)
    return p


def dressed(o, points, faces, shares, ways=None):
    """Gives an object another mesh in the same paint. With `ways`, those are its normals."""
    new = object_from("made", points, faces, np.zeros((len(points), 1), int), np.zeros((len(points), 1)), [ROOT], shares)
    mesh = new.data
    mesh.name = o.data.name
    if ways is not None:
        for e in mesh.edges:
            e.use_edge_sharp = False
        mesh.normals_split_custom_set_from_vertices([tuple(w) for w in ways])
    for material in o.data.materials:
        mesh.materials.append(material)
    bpy.data.objects.remove(new)
    o.data = mesh


def light(objects):
    """What every mech carries. The dragon is a coarser copy of the one up close. The foot and the boulders have shapes of their own,
    because making them coarser crumpled them."""
    small = {"Hardware": 60}
    most = {"Primary": 3600, "Secondary": 1000, "Accent": 2000, "Hardware": 2600, "Glow": 2600, "Detail": 0}
    veins = {g.index for o in objects if o.name == "Glow" for g in o.vertex_groups if g.name.startswith("Rock")}
    made = {o.name: o for o in lighten(objects, most, small)}
    base = foot()
    dressed(made["Primary"], base.points, base.faces, base.colors())
    rock, cracks = low_boulders()
    points, ways, much = (np.concatenate(rock[k]) for k in (0, 2, 3))
    dressed(made["Hardware.Scene"], to_blender(points), rock[1], on_paint("Hardware", much[:, None] ** 2.2 * linear(PAINT["Hardware"])), to_blender(ways))
    # The dragon keeps its lightning, and the boulders get their own cracks.
    glow = made["Glow.Scene"]
    bm = bmesh.new()
    bm.from_mesh(glow.data)
    weights = bm.verts.layers.deform.verify()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if any(g in veins for g in v[weights].keys())], context="VERTS")
    shade = bm.loops.layers.color.get("Color")
    points = [bm.verts.new(q) for q in to_blender(np.concatenate(cracks[0]))]
    for f in cracks[1]:
        face = bm.faces.new([points[i] for i in f])
        face.smooth = True
        for loop in face.loops:
            loop[shade] = (1, 1, 1, 1)
    bm.to_mesh(glow.data)
    bm.free()
    return list(made.values())
