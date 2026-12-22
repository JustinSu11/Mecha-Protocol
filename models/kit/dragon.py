"""A celestial dragon: a long scaled body, a horned head with a mane, four legs and a tail plume, skinned to a chain of bones.

It is built stretched out: the head looks along +Z, up is +Y and the body runs back along -Z, 210 units long. The part that
uses it says where each bone goes. Bones 0 to 47 are the spine from the head back, 48 is the jaw, and after it come the upper
and the lower half of each leg. Each point has its own color from kit/dragon_skin.py, every scale is a small raised plate, and
the glowing cracks between them are thin strips. Our own design, made from docs/references/lightning-dragon.
"""

import math

import bpy
import numpy as np

from kit.dragon_skin import BELLY, SCALE, SCALE_EDGE, linear, ramp, shade_at

LENGTH, THICK, SPINE = 210.0, 5.6, 48
STEP = (LENGTH + 34) / (SPINE - 1)
JAW, LEGS = SPINE, SPINE + 1
# Where the bones are while it is stretched out.
REST = [(0, 0, -i * STEP) for i in range(SPINE)] + [(0, -0.6, 2.2)]


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


# Soft shapes, as distances to their surface.


def join(a, b, soft):
    h = np.clip(0.5 + 0.5 * (b - a) / soft, 0, 1)
    return b * (1 - h) + a * h - soft * h * (1 - h)


def cut(a, b, soft):
    return -join(-a, -b, soft)


def egg(q, center, radii, lean=0):
    d, r = q - np.array(center), np.array(radii, float)
    if lean:
        a = math.radians(lean)
        y, z = d[..., 1].copy(), d[..., 2].copy()
        d = np.stack([d[..., 0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)], -1)
    k0, k1 = np.linalg.norm(d / r, axis=-1), np.linalg.norm(d / r**2, axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def rod(q, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(q - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def chain(q, points, radii, soft=0.4):
    d = rod(q, points[0], points[1], radii[0], radii[1])
    for i in range(1, len(points) - 1):
        d = join(d, rod(q, points[i], points[i + 1], radii[i], radii[i + 1]), soft)
    return d


def surface(distance, low, high, step, triangles):
    """The surface where the distance is 0, reduced to about so many triangles. Returns points and triangles that face out."""
    axes = [np.arange(a, b + step, step) for a, b in zip(low, high)]
    d = distance(np.stack(np.meshgrid(*axes, indexing="ij"), -1))
    inside = d < 0
    n = np.array(d.shape) - 1
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cells = np.stack([inside[i : n[0] + i, j : n[1] + j, k : n[2] + k] for i, j, k in corners])
    used = cells.any(0) & ~cells.all(0)
    index = np.full(used.shape, -1)
    index[used] = np.arange(used.sum())
    at = np.argwhere(used)
    # Each cell gets one point, in the middle of where its edges cross the surface.
    total, count = np.zeros((len(at), 3)), np.zeros(len(at))
    for a in corners:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(a[i] + (i == axis) for i in range(3))
            da, db = d[tuple((at + a).T)], d[tuple((at + b).T)]
            crosses = (da < 0) != (db < 0)
            spot = np.tile(np.array(a, float), (len(at), 1))
            spot[:, axis] += np.where(crosses, da / np.where(crosses, da - db, 1), 0)
            total += spot * crosses[:, None]
            count += crosses
    points = (at + total / count[:, None]) * step + np.array(low)
    faces = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        here = [slice(1, n[i]) if i != axis else slice(0, n[i]) for i in range(3)]
        there = [slice(1, n[i]) if i != axis else slice(1, n[i] + 1) for i in range(3)]
        a, b = inside[tuple(here)], inside[tuple(there)]
        for change, flip in ((a & ~b, False), (~a & b, True)):
            cell = np.argwhere(change) + [0 if i == axis else 1 for i in range(3)]
            quad = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
                c = cell.copy()
                c[:, u] -= du
                c[:, v] -= dv
                quad.append(index[tuple(c.T)])
            quad = quad[::-1] if flip else quad
            faces.append(np.stack(quad, 1))
    mesh = bpy.data.meshes.new("surface")
    mesh.from_pydata(points.tolist(), [], np.concatenate(faces).tolist())
    made = bpy.data.objects.new("surface", mesh)
    bpy.context.scene.collection.objects.link(made)
    less = made.modifiers.new("less", "DECIMATE")
    less.ratio = min(1, triangles / (2 * len(mesh.polygons)))
    done = made.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    done.calc_loop_triangles()
    points = np.array([v.co[:] for v in done.vertices])
    faces = np.array([t.vertices[:] for t in done.loop_triangles])
    bpy.data.objects.remove(made)
    return points, faces


def worn(distance, points, faces):
    """How open each point is, from 0.25 in a deep corner to 1, and how sharp the surface is there, from 0 when it is flat."""
    e = 0.15
    n = unit(np.stack([distance(points + e * x) - distance(points - e * x) for x in np.eye(3)], -1))
    open_ = np.ones(len(points))
    for far, much in ((0.5, 0.35), (1.2, 0.35), (2.6, 0.3)):
        open_ -= much * np.clip(1 - distance(points + n * far) / far, 0, 1)
    return np.clip(open_, 0.25, 1), 1 - np.clip(-distance(points - n * 0.7) / 0.7, 0, 1)


def mirror(q):
    return np.concatenate([np.abs(q[..., :1]), q[..., 1:]], -1)


def body_radius(s):
    return np.interp(s, [0, 0.05, 0.14, 0.28, 0.42, 0.60, 0.78, 0.92, 1], np.array([0.70, 0.72, 0.84, 1, 0.97, 0.80, 0.5, 0.24, 0.08]) * THICK)


# What each kind of piece is painted as.
CHANNELS = {"mane": "Accent", "mouth": "Primary", "cream": "Secondary", "horn": "Secondary", "claw": "Secondary"}
LIP = [(3.7, -0.1, 2.6), (3.5, 0.35, 6), (2.9, 0.0, 9.4), (2.75, -0.35, 12.2), (1.9, 0.25, 15.2), (0, 0.5, 16.2)]


def lip(q):
    return chain(q, LIP, [0.5, 0.55, 0.55, 0.7, 0.55, 0.5], 0.5)


def skull(points):
    q = mirror(points)
    d = egg(q, (0, 1.2, 0.8), (4.5, 4.4, 5.6))
    d = join(d, egg(q, (3.0, -0.2, 1.6), (2.0, 3.0, 3.4)), 1.4)  # cheek
    d = join(d, chain(q, [(0, 2.6, 4), (0, 2.0, 9), (0, 1.7, 13.4)], [3.1, 2.35, 2.2], 0.8), 1.6)  # bridge of the snout
    d = join(d, egg(q, (1.5, 1.5, 9.5), (1.7, 1.5, 5)), 0.9)
    d = join(d, chain(q, [(0.75, 4.9, 5.2), (0.75, 4.0, 9.5), (0.9, 3.6, 12.6)], [0.55, 0.5, 0.5], 0.4), 0.7)  # ridges on the nose
    d = join(d, egg(q, (0, 2.3, 14.4), (2.3, 1.7, 1.9)), 0.8)
    d = join(d, egg(q, (1.75, 2.9, 14.5), (1.25, 1.25, 1.6)), 0.5)  # nostrils
    d = join(d, lip(q), 0.5)
    d = cut(d, -egg(q, (3.35, 3.1, 6.6), (1.5, 1.15, 1.9), 8), 0.5)  # eye socket
    brow = [(1.5, 3.3, 9.6), (3.0, 4.25, 7.0), (4.1, 5.2, 3.6), (4.9, 6.6, 0.6)]
    d = join(d, chain(q, brow, [0.6, 1.0, 1.0, 0.3], 0.5), 0.4)
    d = join(d, chain(q, [(3.0, 1.75, 8.6), (3.95, 1.75, 6), (4.4, 2.6, 3.2)], [0.4, 0.6, 0.4], 0.4), 0.4)  # cheekbone
    for i in range(4):  # wrinkles
        d = join(d, egg(q, (0, 4.35 - i * 0.42, 9.2 + i * 1.35), (1.2 - i * 0.1, 0.35, 0.5)), 0.35)
    d = cut(d, -egg(q, (2.0, 3.0, 16.0), (0.62, 0.5, 0.9)), 0.25)
    d = cut(d, -np.maximum(q[..., 1] + 0.15, 1.8 - q[..., 2]), 0.35)
    return cut(d, -egg(q, (0, -0.6, 9), (2.1, 1.5, 6.6)), 0.3)  # palate


def chin(points):
    q = mirror(points)
    rim = [(3.3, -0.9, 1.6), (3.1, -1.5, 5.5), (2.5, -1.5, 9.5), (1.7, -1.1, 12.6), (0, -0.9, 13.9)]
    d = chain(q, rim, [1.2, 1.0, 0.9, 0.9, 0.9], 0.5)
    d = join(d, egg(q, (0, -2.4, 6.2), (2.6, 1.0, 6.2)), 0.8)
    d = join(d, egg(q, (0, -2.4, 12.3), (1.5, 1.3, 1.6)), 0.7)
    return cut(d, -egg(q, (0, 0.2, 8), (1.75, 1.6, 5.2)), 0.3)


def line(points, steps):
    """A smooth line through all points."""
    p = np.array(points, float)
    t = np.linspace(0, len(p) - 1, steps)
    i = np.minimum(t.astype(int), len(p) - 2)
    u = (t - i)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3)


class Dragon:
    """Collects its triangles by channel, with up to four bones for each point."""

    def __init__(self, seed=7):
        self.random = np.random.default_rng(seed)
        self.found = {}
        self.rest = list(REST)
        self.head()
        self.body()
        self.mane()
        self.legs()
        self.plume()

    def add(self, channel, points, faces, colors, bones=None):
        points = np.asarray(points, float)
        if bones is None:
            t = np.clip(-points[:, 2] / STEP, 0, SPINE - 1.001)
            i = t.astype(int)
            bones = np.stack([i, i + 1, i * 0, i * 0], 1), np.stack([1 - t + i, t - i, t * 0, t * 0], 1)
        elif isinstance(bones, int):
            bones = np.tile([bones, 0, 0, 0], (len(points), 1)), np.tile([1.0, 0, 0, 0], (len(points), 1))
        self.found.setdefault(channel, []).append((points, np.asarray(faces, int), *bones, np.broadcast_to(np.asarray(colors, float), points.shape)))

    def channels(self):
        """For each channel: points, triangles, and for each point its bones, their weights and its color."""
        out = {}
        for channel, pieces in self.found.items():
            start = np.cumsum([0] + [len(p[0]) for p in pieces])
            points, _, bones, weights, colors = (np.concatenate(x) for x in zip(*pieces))
            out[channel] = points, np.concatenate([p[1] + s for p, s in zip(pieces, start)]), bones, weights, colors
        return out

    def split(self, points, faces, kinds, looks, bone):
        """Adds one surface whose points are of several kinds. A triangle is of the first kind that two of its corners share.
        looks has a channel and the colors for each kind."""
        of = kinds[faces]
        pick = np.where(of[:, 1] == of[:, 2], of[:, 1], of[:, 0])
        for k, (channel, colors) in enumerate(looks):
            used, back = np.unique(faces[pick == k], return_inverse=True)
            if len(used):
                self.add(channel, points[used], back.reshape(-1, 3), colors[used], bone)

    def tube(self, kind, points, wide, thick, side, steps, bone=None, sides=4, light=(0, 1)):
        """A tapering tube. wide and thick are its half sizes along it, side is its wide direction, and light is how light it is
        at its start and at its end."""
        c = line(points, steps)
        t = unit(np.gradient(c, axis=0))
        s = np.array(side, float)
        s = unit(s - (t @ s)[:, None] * t)
        o = np.cross(t, s)
        u = np.linspace(0, 1, steps)
        w, h = (np.interp(u, np.linspace(0, 1, len(x)), x) for x in (wide, thick))
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        p = c[:, None] + s[:, None] * (w[:, None] * np.cos(a))[..., None] + o[:, None] * (h[:, None] * np.sin(a))[..., None]
        i, j = (x.ravel() for x in np.meshgrid(np.arange(steps - 1), np.arange(sides), indexing="ij"))
        q, r = i * sides + j, i * sides + (j + 1) % sides
        faces = np.concatenate([np.stack([q, r, q + sides], 1), np.stack([r, r + sides, q + sides], 1)])
        # The start is in the shade, and the middle is lighter than the edges.
        along = np.repeat(u, sides)
        open_ = np.interp(along, [0, 0.35], [0.7, 1]) * (0.8 + 0.2 * np.tile(np.abs(np.sin(a)), steps))
        self.add(CHANNELS[kind], p.reshape(-1, 3), faces, shade_at(kind, light[0] + (light[1] - light[0]) * along, open_), bone)

    def lock(self, kind, root, way, up, long, r, curl=0.25, bone=None, side=None, steps=6, light=(0, 1)):
        """One flame-shaped lock of the mane: leaves along way, bends toward up, then straightens out."""
        way, up, root = unit(np.array(way, float)), np.array(up, float), np.array(root, float)
        points = [
            root,
            root + way * long * 0.3 + up * long * curl * 0.55,
            root + way * long * 0.65 + up * long * curl * 0.6,
            root + way * long + up * long * curl * 1.25,
        ]
        leaf = [r * 0.55, r * 0.95, r, r * 0.75, r * 0.4, 0.02]
        self.tube(kind, points, leaf, [x * 0.26 for x in leaf], np.cross(way, up) + 1e-3 if side is None else side, steps, bone, light=light)

    def tooth(self, at, long, r, bone, lean=(0, 0, -0.25), up=-1):
        at, lean = np.array(at, float), np.array(lean, float)
        points = [at, at + [0, up * long * 0.5, 0] + lean * long * 0.15, at + [0, up * long, 0] + lean * long]
        self.tube("claw", points, [r, r * 0.75, 0.02], [r, r * 0.75, 0.02], (1, 0, 0), 3, bone, light=(0.3, 1))

    def head(self):
        p, f = surface(skull, (-7, -5.5, -5.5), (7, 8, 18), 0.2, 1700)
        q = mirror(p)
        mouth = (egg(q, (0, -0.6, 9), (2.35, 1.75, 6.9)) < 0) & (p[:, 1] < 1.2)
        lips = (lip(q) < 0.13) & (p[:, 2] > 3.2)
        open_, sharp = worn(skull, p, f)
        open_ = open_ * (1 - 0.55 * np.exp(-((np.linalg.norm(q - [2.9, 3.0, 6.6], axis=1) / 2) ** 2)))  # dark around the eyes
        skin = shade_at("skin", 0.16 + 0.075 * p[:, 1] + 1.5 * sharp + 0.02 * p[:, 2], open_)
        looks = ("Primary", skin), ("Secondary", shade_at("cream", 0.35 + sharp, open_)), ("Primary", shade_at("mouth", sharp, open_))
        self.split(p, f, np.where(mouth, 2, np.where(lips, 1, 0)), looks, 0)
        p, f = surface(chin, (-6, -5, -1.5), (6, 1.5, 17), 0.2, 520)
        mouth = egg(mirror(p), (0, 0.2, 8), (1.95, 1.8, 5.5)) < 0
        under = p[:, 1] < -2.3 + 0.1 * np.abs(p[:, 0])
        open_, sharp = worn(chin, p, f)
        light = 0.18 + sharp * 1.5
        looks = ("Primary", shade_at("skin", light, open_)), ("Secondary", shade_at("cream", light, open_)), ("Primary", shade_at("mouth", light, open_))
        self.split(p, f, np.where(mouth, 2, np.where(under, 1, 0)), looks, JAW)
        a, b = np.meshgrid(np.linspace(0, np.pi, 7), np.linspace(0, 2 * np.pi, 13)[:-1], indexing="ij")
        ball = np.stack([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)], -1).reshape(-1, 3)
        i, j = (x.ravel() for x in np.meshgrid(np.arange(6), np.arange(12), indexing="ij"))
        q, r = i * 12 + j, i * 12 + (j + 1) % 12
        faces = np.concatenate([np.stack([q, r, q + 12], 1), np.stack([r, r + 12, q + 12], 1)])
        for s in (1, -1):
            self.add("Glow", ball * 1.1 + [s * 2.72, 2.85, 6.65], faces, (1, 1, 1), 0)
            for y, z, long, up in ((3.2, 2.7, 10.5, 0.55), (0.9, 3.0, 12.5, 0.15), (-1.6, 2.5, 10, -0.3)):  # frill behind the cheek
                self.lock("mane", (s * 4.1, y, z), (s * 0.95, up * 0.8, -1), (s * -0.15, 0.35, 0), long, 1.9, 0.24, 0, (0, 1, 0.3))
            self.lock("horn", (s * 3.4, 5, 5.2), (s * 0.55, 0.55, -1), (s * 0.2, 0.7, 0), 8.5, 1.25, 0.25, 0, (0, 0.4, 1), light=(0.4, 1))  # eyebrow
            beam = [(s * 1.9, 4.8, 0.8), (s * 3.0, 7.6, -1.6), (s * 4.6, 9.8, -5.6), (s * 5.6, 12.6, -9.6), (s * 5.4, 16.4, -12.2)]
            r = [0.95, 0.8, 0.66, 0.45, 0.03]
            self.tube("horn", beam, r, r, (1, 0, 0), 9, 0, 6)
            r = [0.6, 0.42, 0.02]
            self.tube("horn", [(s * 3.4, 8.2, -2.6), (s * 5.4, 10.8, -2.4), (s * 6.4, 13.6, -4.2)], r, r, (0, 0, 1), 5, 0, 5)
            r = [0.48, 0.34, 0.02]
            self.tube("horn", [(s * 5.1, 11.0, -7.4), (s * 7.6, 12.2, -9.2), (s * 9.0, 14.6, -11.6)], r, r, (0, 0, 1), 5, 0, 5)
            # Whiskers: a long pair from the nose and a short one from the lip.
            long = [(2.6, 2.0, 14.2), (6.4, 3.4, 15.0), (9.6, 1.0, 10), (11.0, -2.0, 1), (9.4, -1.2, -10), (11.5, 1.6, -21), (10.5, 1.0, -32)]
            r = [0.44, 0.4, 0.36, 0.3, 0.24, 0.16, 0.02]
            self.tube("mane", [(s * x, y, z) for x, y, z in long], r, r, (0, 1, 0), 15, 0)
            short = [(2.9, 0.2, 11.4), (5.4, -1.8, 10.6), (7.0, -5.0, 6), (6.8, -6.4, -1), (7.6, -5.6, -9)]
            r = [0.34, 0.3, 0.24, 0.16, 0.02]
            self.tube("mane", [(s * x, y, z) for x, y, z in short], r, r, (0, 1, 0), 9, 0)
            for i in (1, 3):
                self.lock("mane", (s * (2.7 - 0.05 * i), -2.1, 9.4 - i * 1.9), (s * 0.4, -0.75, -0.9), (0, -0.05, -0.6), 4.2 + i * 0.75, 1.1, 0.25, JAW, (1, 0.3, 0.3))
            upper = [(2.45, -0.3, 12.4, 3.0, 0.48), (2.0, 0.2, 14.3, 1.7, 0.34), (1.1, 0.4, 15.5, 1.3, 0.3), (0.35, 0.5, 15.9, 1.0, 0.25)]
            upper += [(2.6, -0.1, 10.5, 1.3, 0.32), (2.8, 0, 9.1, 1.5, 0.33), (2.9, 0.1, 7.7, 1.3, 0.32), (3.1, 0.1, 6.3, 1.2, 0.3)]
            for x, y, z, long, r in upper:
                self.tooth((s * x, y, z), long, r, 0)
            lower = [(1.35, -0.6, 12.7, 2.5, 0.42), (0.5, -0.4, 13.6, 1.1, 0.26), (2.05, -0.9, 11, 1.2, 0.3), (2.3, -0.9, 9.5, 1.3, 0.3), (2.5, -0.9, 8, 1.2, 0.3)]
            for x, y, z, long, r in lower:
                self.tooth((s * x, y, z), long, r, JAW, (0, 0, -0.1), 1)
        for x in (-1.1, 0, 1.1):  # beard
            self.lock("mane", (x, -2.7, 12.2 - abs(x) * 0.7), (x * 0.16, -1, -0.55), (x * 0.1, -0.1, -0.9), 6.8 - abs(x) * 1.1, 0.98, 0.3, JAW, (1, 0, 0))
        tongue = [(0, -1.6, 2.5), (0, -1.1, 6), (0, -0.5, 9.5), (0, -0.7, 12.2), (0, 0.1, 14.4)]
        self.tube("mouth", tongue, [1.1, 1.25, 1.1, 0.8, 0.05], [0.4, 0.42, 0.35, 0.25, 0.03], (1, 0, 0), 7, JAW, light=(0.6, 1))

    def skin(self, s, angle, out=0.0):
        """Points on the body: s from 0 at the head to 1, the angle in degrees from the back, and the way out there."""
        s, b = np.asarray(s, float), np.radians(angle)
        way = np.stack([np.sin(b), np.cos(b), b * 0], -1)
        return np.stack([s * 0, s * 0, -s * LENGTH], -1) + way * (body_radius(s) + out)[..., None] * [0.93, 1.05, 1], way

    def body(self, across=14, along=17):
        """Rows of scales that lie like roof tiles, with plates under the belly. along is how many rows there are in the length
        of one turn around the body, so that scales get smaller with it."""
        s = np.linspace(0, 1, 400)
        turns = np.concatenate([[0], np.cumsum(np.diff(s) * LENGTH / (np.pi * (body_radius(s)[1:] + body_radius(s)[:-1])))])
        self.turns, rows = (turns, s), int(turns[-1] * along)
        at = lambda row: np.interp(np.asarray(row) / along, turns, s)  # noqa: E731
        points, colors, faces = [], [], []
        for row in range(-1, rows):
            for k in range(across):
                angle = (k + 0.5 * (row % 2)) * 360 / across - 180
                if abs(angle) > 141:
                    continue
                n, side, tone = len(points), 180 / across, self.random.uniform(0.75, 1.15)
                back = abs(angle) / 180
                for down, turn, out in ((0, 0, -0.1), (1, -side, 0.02), (2.15, 0, 0.34), (1, side, 0.02), (1.15, 0, 0.42)):
                    points.append(self.skin(at(row + down), angle + turn, out * body_radius(at(row)) / THICK)[0])
                shades = ramp(SCALE, np.array([0.05, 0.3, 0.9, 0.3, 0.75]) * tone * (0.75 + 0.75 * back))
                shades += (linear(SCALE_EDGE) - shades) * np.array([0, 0.1, 0.5, 0.1, 0.04])[:, None] * (0.5 + 0.8 * back)
                colors += list(shades)
                faces += [(n, n + 1, n + 4), (n + 1, n + 2, n + 4), (n + 2, n + 3, n + 4), (n + 3, n, n + 4)]
        ways = np.linspace(128, 232, 6)
        for row in range(0, rows, 2):
            for down, light, out in ((0, 0.25, -0.12), (2.2, 1.0, 0.1)):
                points += list(self.skin(np.full(6, at(row + down)), ways, out)[0])
                colors += list(ramp(BELLY, light * np.array([0.3, 0.9, 1, 1, 0.9, 0.3])))
            n = len(points) - 12
            for k in range(5):
                faces += [(n + k, n + k + 6, n + k + 1), (n + k + 1, n + k + 6, n + k + 7)]
        self.add("Primary", np.array(points), np.array(faces)[:, ::-1], colors)
        self.cracks()

    def cracks(self, cells=6):
        """Glowing cracks around uneven cells, like a dry lake: a wall of bricks whose corners are all pushed out of place."""
        turns, s = self.turns
        long = int(turns[-1] * cells)
        push = self.random.uniform(-0.42, 0.42, (long + 1, 2 * cells, 2)) * [0.9, 1.1]
        points, faces = [], []

        def corner(i, j):
            x, y = push[j, i % (2 * cells)]
            return np.array([(i / 2 + x) / cells * 360, (j + 0.5 + y) / cells])

        def strip(a, b):
            if self.random.uniform() < 0.1:
                return
            middle = (a + b) / 2 + self.random.normal(0, 0.09, 2) * [360 / cells, 1 / cells]
            line = np.array([a, middle, b])
            at = np.interp(line[:, 1], turns, s)
            p, out = self.skin(at, line[:, 0], 0.4 * body_radius(at) / THICK)
            go = unit(np.gradient(p, axis=0))
            wide = 0.27 * (0.35 + 0.65 * body_radius(at) / THICK) * np.array([1, 0.7, 1]) * self.random.uniform(0.6, 1.2)
            side = unit(np.cross(out, go)) * wide[:, None]
            n = len(points)
            points.extend(np.stack([p - side, p + side], 1).reshape(-1, 3))
            for k in range(2):
                m = n + 2 * k
                faces.extend([(m, m + 2, m + 1), (m + 1, m + 2, m + 3)])

        for j in range(long):
            for i in range(2 * cells):
                strip(corner(i, j), corner(i + 1, j))
                if (i + j) % 2 and j + 1 < long:
                    strip(corner(i, j), corner(i, j + 1))
        self.add("Glow", np.array(points), faces, (1, 1, 1))

    def cracked(self, points, faces, paths, steps, wide):
        """Glowing cracks along the edges of a surface. Returns their points, their triangles, and the point each one is at."""
        near = {}
        for a, b, c in faces:
            for i, j in ((a, b), (b, c), (c, a)):
                near.setdefault(i, set()).add(j)
                near.setdefault(j, set()).add(i)
        out = np.zeros_like(points)
        flat = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
        for k in range(3):
            np.add.at(out, faces[:, k], flat)
        out, start = unit(out), list(near)
        found, of, strips = [], [], []
        for _ in range(paths):
            path = [start[self.random.integers(len(start))]]
            go = self.random.normal(size=3)
            for _ in range(steps):
                ways = [j for j in near[path[-1]] if j not in path]
                if not ways:
                    break
                path.append(max(ways, key=lambda j: unit(points[j] - points[path[-1]]) @ go + self.random.normal(0, 0.5)))
            for k, i in enumerate(path):
                along = points[path[min(k + 1, len(path) - 1)]] - points[path[max(k - 1, 0)]]
                side = unit(np.cross(out[i], along)) * wide * (1 - 0.8 * k / len(path))
                found += [points[i] + out[i] * 0.12 - side, points[i] + out[i] * 0.12 + side]
                of += [i, i]
                if k:
                    n = len(found)
                    strips += [(n - 4, n - 2, n - 3), (n - 3, n - 2, n - 1)]
        return np.array(found), np.array(strips), np.array(of)

    def mane(self):
        s = 0.085
        while s < 0.955:  # fins down the back
            r = float(body_radius(s))
            high = (r * 0.95 + 0.9) * np.interp(s, [0.08, 0.16, 0.3, 0.6, 1], [0.9, 1.15, 1.25, 1.05, 1.0])
            c = np.array([0, r * 0.65, -s * LENGTH])
            points = [c + [0, 0, high * 0.25], c + [0, high * 0.62, -high * 0.15], c + [0, high, -high * 0.85], c + [0, high * 1.25, -high * 1.75]]
            wide, thick = [high * 0.6, high * 0.42, high * 0.24, 0.02], [high * 0.11, high * 0.09, high * 0.05, 0.01]
            self.tube("mane", points, wide, thick, (0, 0, 1), 5)
            s += high * 1.3 / LENGTH
        pick = self.random
        rows = [(1.6, 4.5, 15, 2.1, 8, 112), (-3.0, 4.3, 18, 2.3, 9, 112), (-9.5, 4.2, 18, 2.2, 8, 96), (-17.5, 4.4, 15.5, 2.0, 6, 66), (-26, 4.7, 12.5, 1.7, 4, 36)]
        for ring, (z, r, long, wide, count, spread) in enumerate(rows):
            for i in range(count):
                angle = -spread + 2 * spread * (i + 0.5 * (ring % 2)) / (count - (1 - ring % 2)) + pick.normal(0, 3)
                b = math.radians(angle)
                o = np.array([math.sin(b), math.cos(b), 0])
                root = np.array([0, 0.6, z + pick.normal(0, 0.5)]) + o * r * 0.84
                way = o * (0.5 - 0.05 * ring) * pick.uniform(0.85, 1.15) + [0, 0.08, -1]
                up = o * pick.uniform(0.6, 1.1) + [0, 0.2, 0]
                size = long * pick.uniform(0.8, 1.2), wide * pick.uniform(0.85, 1.15)
                self.lock("mane", root, way, up, *size, 0.3, side=np.cross(o, [0, 0, 1]))
        for s in (1, -1):  # fringe along the throat
            for at in np.linspace(0.03, 0.36, 11):
                c, o = self.skin(np.array(at), np.array(s * (127 + pick.uniform(-5, 6))), -0.35)
                long = pick.uniform(0.9, 1.1) * 7 * np.interp(at, [0.02, 0.12, 0.4], [1.2, 1.15, 0.6])
                side = np.cross(o, [0, 0, 1]) + o * 0.4
                self.lock("cream", c, o * pick.uniform(0.3, 0.6) + [0, -0.18, -1], (0, -0.25, 0), long, 1.0, 0.25, side=side, steps=4, light=(0.2, 1))

    def legs(self):
        bone = LEGS
        for back, at, size in ((False, 0.205, 1.0), (True, 0.52, 0.92)):
            z0, r = -at * LENGTH, float(body_radius(at))
            hip = np.array([r * 0.62, -r * 0.15, z0])
            knee = hip + np.array([2.6, -6.2, 3.6 if back else -4.6]) * size
            wrist = knee + np.array([0.5, -6.4, -5.4 if back else 4.4]) * size
            paw = wrist + np.array([0.2, -1.5, 1.9]) * size
            toes = []
            for x in (-1.7, -0.55, 0.65, 1.75):
                a = paw + np.array([x * 0.8, -0.1, 0.8]) * size
                b = a + np.array([x * 0.55, 0.25, 2.1]) * size
                toes.append((a, b, b + np.array([x * 0.22, -1.4, 1.35]) * size))
            spur = paw + np.array([0, -0.1, -1.0]) * size, paw + np.array([0, -0.5, -2.6]) * size

            def limb(q):
                d = egg(q, hip + np.array([-0.6, -0.2, 0]) * size, np.array([2.7, 5.4, 5.2]) * size)
                d = join(d, rod(q, hip + np.array([0.6, -1.5, 0]) * size, knee, 2.7 * size, 1.6 * size), 2.0 * size)
                d = join(d, egg(q, knee, np.array([1.85, 1.9, 2.0]) * size), 0.6 * size)
                d = join(d, rod(q, knee, wrist, 1.75 * size, 1.2 * size), 0.5 * size)
                calf = knee * 0.62 + wrist * 0.38 + np.array([0.3, 0, -0.4]) * size
                d = join(d, egg(q, calf, np.array([1.8, 2.6, 1.9]) * size), 0.8 * size)
                d = join(d, egg(q, paw, np.array([2.0, 1.25, 1.9]) * size), 0.8 * size)
                for toe in toes:
                    d = join(d, chain(q, toe, [0.85 * size, 0.9 * size, 0.6 * size], 0.25 * size), 0.3 * size)
                return join(d, rod(q, *spur, 0.8 * size, 0.5 * size), 0.4 * size)

            reach = np.array([hip, knee, wrist, paw] + [x for toe in toes for x in toe])
            p, f = surface(limb, reach.min(0) - 5.4 * size, reach.max(0) + 5.4 * size, 0.3 * size, 800)
            inside = np.linalg.norm(p[:, :2] * [1 / 0.93, 1 / 1.05], axis=1) < r * 0.93
            f = f[~inside[f].all(1)]
            y = p[:, 1]
            low = np.clip((knee[1] + 1.2 * size - y) / (2.4 * size), 0, 1)
            low = low * low * (3 - 2 * low)
            free = np.clip(np.clip((hip[1] + r * 0.2 - y) / (3 * size), 0, 1) + (p[:, 0] > r * 1.15), 0, 1)
            t = -z0 / STEP
            i, n = int(t), len(p)
            weights = np.stack([(1 - t + i) * (1 - free), (t - i) * (1 - free), free * (1 - low), free * low], 1)
            # Each triangle is a scale of its own, and the light edges of the muscles stay.
            open_, sharp = worn(limb, p, f)
            loose, own = f.ravel(), np.arange(3 * len(f)).reshape(-1, 3)
            tone = np.repeat(self.random.uniform(0.35, 1.1, len(f)), 3) * np.tile([0.45, 1, 1.3], len(f))
            colors = ramp(SCALE, tone) * open_[loose][:, None]
            colors += (linear(SCALE_EDGE) - colors) * (0.12 * tone + 0.55 * np.clip(sharp[loose] - 0.25, 0, 1))[:, None]
            lines, strips, of = self.cracked(p, f, 11, 6, 0.24 * size)
            for s in (1, -1):
                turn = np.array([s, 1, 1])
                bones = np.tile([i, i + 1, bone, bone + 1], (n, 1)), weights
                way = slice(None, None, s)
                self.add("Primary", p[loose] * turn, own[:, way], colors, tuple(x[loose] for x in bones))
                self.add("Glow", lines * turn, strips[:, way], (1, 1, 1), tuple(x[of] for x in bones))
                for a, b, c in toes:
                    points = [c + np.array([0, 0.2, -0.1]) * size, c + np.array([0, -0.9, 1.0]) * size, c + np.array([0, -2.6, 0.9]) * size]
                    w = [0.55 * size, 0.42 * size, 0.02]
                    self.tube("claw", [x * turn for x in points], w, w, (1, 0, 0), 4, bone + 1, light=(0.1, 1))
                c = spur[1]
                points = [c, c + np.array([0, -0.8, -0.8]) * size, c + np.array([0, -2.0, -0.7]) * size]
                w = [0.45 * size, 0.35 * size, 0.02]
                self.tube("claw", [x * turn for x in points], w, w, (1, 0, 0), 3, bone + 1, light=(0.1, 1))
                for k in (0, 2, 4):  # a tuft at the elbow
                    root = (knee + np.array([1.0, 0.8 - 0.7 * k, -1.2]) * size) * turn
                    way = np.array([s * (0.55 + 0.12 * k), 0.5 - 0.28 * k, 0]) * 0.6 + [0, 0, -1]
                    self.lock("mane", root, way, (0, 0.5, 0), (8.5 - k * 0.6) * size, 1.35 * size, 0.2, bone, (0, 1, 0.2))
                self.rest += [tuple(hip * turn), tuple(knee * turn)]
                bone += 2

    def plume(self):
        for i in range(10):
            angle = 2 * np.pi * i * 0.382
            o = np.array([math.cos(angle) * 0.55, math.sin(angle), 0])
            root = np.array([0, 0, -(1 - 0.0042 * i) * LENGTH]) + o * 0.3
            way, up = o * (0.18 + 0.028 * i) + [0, 0.05, -1], o * 0.7 + [0, 0.15, 0]
            long = self.random.uniform(0.8, 1.08) * (31 - i * 1.6)
            self.lock("mane", root, way, up, long, 2.2, 0.16 if i % 2 else -0.064, side=np.cross(o, [0, 0, 1]), steps=9)
