"""Absolute Zero: the second Forbidden blink. A wolf of ice breaks out of the ring, with a blizzard behind it.

Justin approved the wolf on 2026-12-22, asked for little movement, and for a shape that looks right on every side of a mech
(docs/references/ice-wolf). So the ring lies flat on what carries it, and the wolf comes out of it. It is a showpiece: it has bones,
which src/client/ShowpiecePlayer.luau moves."""

import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from kit import ice_wolf as ice
from kit.blink import EIGHT
from kit.block import BOTTOM, TOP, on
from kit.bones import object_from
from kit.kit import box
from parts.ForbiddenThruster2 import Showpiece, block, low_model, nut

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
# Shares of the dark steel's paint: the segments of the ring are darker than its clamps. And bolts of bare steel, in the pale paint.
DARK, IRON, STEEL = (0.5, 0.5, 0.5), (0.72, 0.72, 0.72), (0.4, 0.37, 0.4)
# How much darker the wolf is than the crystals around it, and how far its jaw is open. The game opens it another 9 degrees.
DEEPER, OPEN = 0.66, math.radians(29)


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
        shades = np.concatenate([c for _, _, c in pieces]).reshape(-1, 3)
        # The frost has its own paint, so its shades are shares already.
        shades = np.clip(shades if channel == "Detail" else shades / linear(COLORS[0]), 0, 1)
    return object_from(channel, points, np.arange(len(points)).reshape(-1, 3), own, np.ones((len(own), 1)), names, shades)


# The head, in its own axes: x to the side, y to its top and z to its nose. It is cut in big faces, and white frost lies on it.


def solid(points):
    """The triangles of the smallest piece without dents around these points."""
    bm = bmesh.new()
    for q in points:
        bm.verts.new(q)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    middle = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    tris = []
    for f in bm.faces:
        t = [v.co[:] for v in f.verts]
        tris.append(t if f.normal.dot(f.calc_center_median() - middle) > 0 else t[::-1])
    bm.free()
    return np.array(tris)


def hull(sections):
    """The triangles of a long piece that is the same on both sides. Each section is where it is on the way to the nose, and the right half
    of its outline from the top to the bottom, which starts and ends in the middle."""
    rings = [[(x, y, z) for x, y in half] + [(-x, y, z) for x, y in half[-2:0:-1]] for z, half in sections]
    n, tris = len(rings[0]), []
    for low, high in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            # Both sides are cut the same way.
            tris += [(low[i], low[j], high[j]), (low[i], high[j], high[i])] if i < n // 2 else [(low[i], low[j], high[i]), (low[j], high[j], high[i])]
    for ring, way in ((rings[0], 1), (rings[-1], -1)):
        tris += [(ring[0], ring[k], ring[k + 1])[::way] for k in range(1, n - 1)]
    tris = np.array(tris, float)
    if (ice.normals(tris) * (tris.mean(1) - tris.mean((0, 1)))).sum() < 0:
        tris = tris[:, ::-1]
    return tris


def cut_ice(tris, tone=0.0):
    """Clear ice in big faces: each has one shade of blue, by the way it looks."""
    n = ice.normals(tris)
    light = 0.42 + 0.34 * np.sin(n @ (2.6, 1.9, 3.1)) + 0.25 * np.clip(n[:, 1], 0, 1) + tone
    return ice.mix(ice.MID * 0.7, ice.PALE, np.repeat(light[:, None], 3, 1)) * [1.1, 1.15, 1.35]


def lying_frost(tris):
    """White, with a little blue in the faces that look away."""
    k = np.repeat((0.5 + 0.5 * np.sin(ice.normals(tris) @ (2.1, 1.7, 2.9)))[:, None], 3, 1)[..., None]
    return np.array([0.5, 0.72, 0.9]) * (1 - k) + k


def seams(tris, shortest=0.7):
    """Thin white lines on the edges between the big faces."""
    edges = ice.white_edges(tris, np.zeros(len(tris), bool), 17, shortest, 0.045)
    return edges, np.ones_like(edges)


SKULL = [
    (-1.10, [(0, 0.50), (0.42, 0.40), (0.62, -0.05), (0.45, -0.48), (0, -0.50)]),
    (-0.45, [(0, 0.88), (0.60, 0.70), (0.96, -0.02), (0.74, -0.54), (0, -0.50)]),
    (0.35, [(0, 0.88), (0.64, 0.68), (0.92, -0.06), (0.74, -0.48), (0, -0.44)]),
    (0.85, [(0, 0.62), (0.44, 0.50), (0.68, -0.04), (0.64, -0.46), (0, -0.40)]),
    (1.20, [(0, 0.40), (0.32, 0.32), (0.50, -0.06), (0.50, -0.48), (0, -0.40)]),
    (1.90, [(0, 0.27), (0.27, 0.20), (0.42, -0.12), (0.43, -0.50), (0, -0.40)]),
    (2.34, [(0, 0.21), (0.23, 0.15), (0.37, -0.14), (0.35, -0.53), (0, -0.42)]),
    (2.56, [(0, 0.02), (0.14, -0.02), (0.23, -0.2), (0.20, -0.45), (0, -0.40)]),
]
CHIN = [
    (-0.25, [(0, -0.60), (0.50, -0.54), (0.62, -0.72), (0.36, -0.92), (0, -0.96)]),
    (0.55, [(0, -0.62), (0.55, -0.54), (0.55, -0.80), (0.28, -1.00), (0, -1.06)]),
    (1.50, [(0, -0.64), (0.37, -0.54), (0.34, -0.76), (0.16, -0.88), (0, -0.92)]),
    (2.05, [(0, -0.62), (0.26, -0.50), (0.24, -0.69), (0.11, -0.80), (0, -0.82)]),
    (2.26, [(0, -0.58), (0.12, -0.52), (0.11, -0.61), (0.06, -0.68), (0, -0.69)]),
]


def opened(v):
    """What belongs to the jaw, turned down around its hinge."""
    v = np.asarray(v, float)
    y, z, c, s = v[..., 1] + 0.5, v[..., 2] + 0.1, math.cos(OPEN), math.sin(OPEN)
    return np.stack([v[..., 0], y * c - z * s - 0.5, y * s + z * c - 0.1], -1)


def tooth(x, y, z, long, wide):
    """A fang with four sides. `long` is below 0 for one that points down."""
    ring = [(x + wide, y, z), (x, y, z + wide * 1.3), (x - wide, y, z), (x, y, z - wide * 1.3)]
    tris = np.array([(ring[i], ring[(i + 1) % 4], (x * 0.96, y + long, z + 0.03)) for i in range(4)], float)
    return tris if (ice.normals(tris) * (tris.mean(1) - np.array([x, y, z]))).sum() > 0 else tris[:, ::-1]


def head():
    """The ice of the head, and the frost and the teeth on it, as (bone, triangles, colors)."""
    blue, white, night = [], [], np.array([0.006, 0.018, 0.075])

    def add(tris, tone=0.0, bone="Head", colors=None, shortest=0.7):
        blue.append((bone, ice.on_head(tris), cut_ice(tris, tone) if colors is None else colors))
        lines = seams(blue[-1][1], shortest)
        if len(lines[0]):
            white.append((bone, *lines))

    def frost(tris, bone="Head"):
        white.append((bone, ice.on_head(tris), lying_frost(tris)))

    skull = hull(SKULL)
    colors = cut_ice(skull)
    colors[(ice.normals(skull)[:, 1] < -0.85) & (skull[..., 2].min(1) > 0.3)] = night  # the roof of the mouth
    add(skull, colors=colors)
    chin = hull(CHIN)
    colors = cut_ice(chin, 0.05)
    colors[ice.normals(chin)[:, 1] > 0.75] = night
    add(opened(chin), bone="Jaw", colors=colors)
    # Frost along the muzzle, and on the chin.
    frost(solid([(0, 0.55, 1.05), (0, 0.36, 1.9), (0, 0.29, 2.32), (0.30, 0.38, 1.10), (-0.30, 0.38, 1.10), (0.24, 0.23, 1.95), (-0.24, 0.23, 1.95), (0.17, 0.18, 2.36), (-0.17, 0.18, 2.36), (0, 0.10, 1.5)]))
    frost(opened(solid([(0, -1.00, 1.45), (0.17, -0.90, 1.45), (-0.17, -0.90, 1.45), (0, -0.88, 2.08), (0.10, -0.82, 2.1), (-0.10, -0.82, 2.1), (0, -0.72, 2.32), (0, -0.7, 1.7)])), "Jaw")
    dark = solid([(0.19, 0.17, 2.36), (-0.19, 0.17, 2.36), (0.25, -0.10, 2.44), (-0.25, -0.10, 2.44), (0.10, 0.15, 2.64), (-0.10, 0.15, 2.64), (0.11, -0.16, 2.62), (-0.11, -0.16, 2.62)])
    add(dark, colors=np.broadcast_to(ice.DEEP * 1.5, dark.shape))
    for s in (1, -1):
        side = np.array([s, 1, 1])

        def piece(points, side=side):
            return solid(np.array(points) * side)

        # The brow: a heavy slanted plate over the eye.
        frost(piece([(0.12, 0.60, 1.14), (0.28, 0.42, 1.22), (0.70, 0.34, 0.98), (1.00, 0.52, 0.22), (0.78, 0.84, 0.02), (0.24, 1.00, 0.02), (0.12, 0.92, 0.55), (0.3, 0.3, 0.6)]))
        # The cheek, swept back.
        add(piece([(0.60, 0.02, 0.86), (0.66, -0.50, 0.92), (0.98, 0.04, 0.30), (0.98, -0.58, 0.20), (1.14, -0.08, -0.50), (0.98, -0.66, -0.62), (1.26, -0.42, -1.12), (0.5, -0.2, 0)]), 0.12)
        # The ear: white, with a deep hollow that looks forward.
        frost(piece([(0.24, 0.72, 0.06), (0.92, 0.46, -0.04), (0.88, 0.36, -0.62), (0.30, 0.66, -0.62), (1.02, 1.84, -0.42), (0.86, 1.70, -0.40)]))
        hollow = piece([(0.38, 0.82, 0.03), (0.82, 0.66, -0.02), (0.90, 1.50, -0.24), (0.6, 0.8, -0.3)])
        add(hollow, colors=np.broadcast_to(ice.MID * 0.7, hollow.shape))
        for k, (y, z, long) in enumerate([(-0.05, -0.35, 1.25), (-0.4, -0.1, 1.15), (-0.62, 0.1, 0.85)]):
            tris, colors = ice.crystal((s * 0.8, y, z), (s * 0.75, -0.18 - k * 0.2, -1), long, 0.24, 30 + k * 3 + s, flat=0.55, rooted=False)
            add(tris, colors=colors * DEEPER)
        for k, (z, long) in enumerate([(2.12, 0.52), (1.76, 0.28), (1.44, 0.32), (1.12, 0.28)]):
            frost(tooth(s * (0.28 + 0.055 * k), -0.45, z, -long, 0.115 if k == 0 else 0.10))
        for k, (z, long) in enumerate([(1.92, 0.44), (1.56, 0.24), (1.20, 0.26)]):
            frost(opened(tooth(s * (0.21 + 0.075 * k), -0.57, z, long, 0.10 if k == 0 else 0.09)), "Jaw")
    for k in range(4):
        tris, colors = ice.crystal(((k % 2 - 0.5) * 0.3, 0.8, -0.05 - 0.28 * k), ((k % 2 - 0.5) * 0.4, 0.62, -1), 1.0 + 0.16 * k, 0.2, 80 + k, flat=0.6, rooted=False)
        add(tris, colors=colors * DEEPER)
    return blue, white


def eyes():
    return [ice.on_head(ice.bead((s * 0.60, 0.15, 0.97), (0.17, 0.10, 0.27), s * 0.42)) for s in (1, -1)]


# The ice around the ring. It stands in five bunches with the machine between them.
# Where a bunch is, counted from the top of the head, how long and wide its biggest crystal is, and how many it has.
# None of them reaches up to the ears.
BUNCHES = [(0.24, 7.7, 1.0, 8), (1.42, 6.8, 0.82, 6), (2.75, 5.2, 0.7, 5), (3.85, 5.4, 0.72, 5), (5.05, 7.0, 0.9, 7)]


def burst(floor=-1.4):
    r, stands, out = np.random.default_rng(31), [], []
    for n, (a, long, wide, count) in enumerate(BUNCHES):
        # The lump of ice that broke through the edge of the housing, where the bunch grows.
        lump = []
        for k, t in enumerate((-0.33, -0.17, 0.0, 0.17, 0.33)):
            edge = abs(k - 2) / 2
            for far, z in ((5.4, floor + 0.25), (6.0, floor + r.uniform(0.2, 0.42) * (1 - 0.6 * edge)), (6.72 - 0.5 * edge, floor - r.uniform(0.0, 0.2)), (6.5 - 0.5 * edge, floor - 0.5), (5.4, floor - 0.45)):
                lump.append((far * math.sin(a + t), far * math.cos(a + t), z))
        tris = solid(np.clip(lump, -6.6, 6.6))
        out.append(ice.Shard(None, tris, np.clip(cut_ice(tris, 0.35 + 0.1 * (n % 2)), 0, 1), None, 24, 0.6))
        stands.append((a, WIDE + 1.15, 0.34, long, wide))
        for k in range(count):
            stands.append((a + r.uniform(-0.2, 0.2), WIDE + r.uniform(1.1, 1.7), r.uniform(0.3, 1.0), long * r.uniform(0.3, 0.72), wide * r.uniform(0.42, 0.75)))
        for k in range(4):
            stands.append((a + (k - 1.5) * 0.17, WIDE + 1.3 + 0.4 * (k % 2), r.uniform(0.55, 1.3), r.uniform(1.4, 2.6), r.uniform(0.28, 0.42)))
    for i in range(18):
        # Small ones that come up along the inside of the rim, but not where the paws hold on to it.
        a = (i + r.uniform(-0.25, 0.25)) / 18 * math.tau
        tris, colors = ice.crystal((3.78 * math.sin(a), 3.78 * math.cos(a), 0.05), (0.22 * math.sin(a), 0.22 * math.cos(a), 1), r.uniform(0.9, 2.0), r.uniform(0.17, 0.27), 500 + i, sides=5)
        if min(abs(a - 2.17), abs(a - 3.79)) > 0.24:
            out.append(ice.Shard(None, tris, colors))
    for i, (a, far, lean, long, wide) in enumerate(stands):
        way = np.array([math.sin(a), math.cos(a), 0])
        for _ in range(60):  # straighter and shorter until it stays inside the block
            tris, colors = ice.crystal((*(way * far)[:2], floor), way * lean + (0, 0, 1), long, wide, 300 + i)
            if np.abs(tris[..., :2]).max() < ice.REACH:
                break
            lean, long = lean - 0.03, long * 0.985
        out.append(ice.Shard(None, tris, colors))
    return out


def simple(shard, sides=4):
    """The same crystal with fewer sides, for the light model."""
    t, c = shard.tris, shard.colors
    n = len(t) // 3
    if len(t) % 3 or n <= sides:
        return shard
    turned = np.allclose(t[2][0], t[5][0])  # the tip comes first where it was turned around
    k = [2, 1, 0] if turned else [0, 1, 2]
    low, high, tip = t[0::3, k[0]], t[1::3, k[2]], t[2, k[2]]
    shade = [c[0::3, k[0]], c[1::3, k[2]], c[2::3, k[2]]]
    keep = [round(i * n / sides) for i in range(sides)]
    tris, colors = [], []
    for i, j in zip(keep, keep[1:] + keep[:1]):
        a, b, m = shade[0][i], shade[1][i], shade[2][i]
        tris += [(low[i], low[j], high[j]), (low[i], high[j], high[i]), (high[i], high[j], tip)]
        colors += [(a, a, b), (a, b, b), (b, b, m)]
    tris, colors = np.array(tris), np.array(colors)
    if turned:
        tris, colors = tris[:, ::-1], colors[:, ::-1]
    return ice.Shard(shard.bone, tris, colors, shortest=1.5)


def fewer(o, most):
    """The same object with at most so many triangles."""
    less = o.modifiers.new("Less", "DECIMATE")
    less.ratio = min(1, most / len(o.data.polygons))
    with bpy.context.temp_override(active_object=o, object=o):
        bpy.ops.object.modifier_apply(modifier=less.name)
    o.data.validate()
    return o


class Wolf(Showpiece):
    def finish(self):
        # The steel is one dark metal. Only the ice uses the two main colors.
        names = ["Root", STILL, *BONES]
        wolf = [s for s in ice.wolf() if s.bone not in ("Head", "Jaw")]
        body, spikes, still, small = wolf[:34], wolf[34:], burst(), ice.adrift()
        gate = ice.blizzard(np.array([0, 0, 0]), WIDE - 0.4)
        # An arm of the snow lies higher than the one that starts next to it, so that no two of them fight for the same place.
        arms = gate[1].tris.reshape(26, 14, 3, 3)
        starts = np.arctan2(*arms[:, 0].mean(1)[:, :2].T)
        arms[..., 2] = 0.1 + 0.036 * (starts.argsort().argsort() % 9)[:, None, None]
        if self.far:
            spikes, still = [simple(s) for s in spikes], [simple(s, 4 if len(s.tris) == 18 else 3) for s in still]

        def shaded(shards, much=1.0):
            return [(s.bone, s.tris, ice.baked(s.tris, s.colors) * much) for s in shards]

        blue, white = head()
        white += [(s.bone, s.edges, np.ones_like(s.edges)) for s in [*spikes, *still, *([] if self.far else small)] if len(s.edges)]
        skin = object_of("Primary", shaded(body, DEEPER), names)
        lines = object_of("Detail", [(s.bone, s.edges, None) for s in body if len(s.edges)], names)
        hot = object_of("Glow", [(bone, tris, None) for bone, tris in ice.core()], names)
        loose = object_of("Secondary", shaded(small + gate), names)
        if self.far:
            skin, lines, hot, loose = fewer(skin, 1300), fewer(lines, 640), fewer(hot, 420), fewer(loose, 480)
        red = object_of("Glow", [("Head", tris, None) for tris in eyes()], names)
        self.glass = [skin, lines, hot, red, loose, object_of("Primary", shaded(spikes, DEEPER) + blue, names)]
        self.glass += [object_of("Detail", white, names), object_of("Secondary", shaded(still), names)]
        return super().finish()


def lathe(p, channel, line, sides):
    """A round piece around the middle, from (radius, height) points. It is a ring if it ends where it starts."""
    p.turned(channel, (0, 0, 0), (0, 0, 1), [(z, r) for r, z in line], sides)


def spin(a, z=0.0):
    """A plane at a height, with its x out from the middle at this angle."""
    return Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, z))


def upright(a, y=0.0):
    """A plane that stands on the ring: x goes out from the middle, y up, and its height around the ring."""
    return Matrix.Rotation(a, 4, "Z") @ Matrix(((1, 0, 0, 0), (0, 0, -1, y), (0, 1, 0, 0), (0, 0, 0, 1)))


def facing(a, r, z):
    """A plane that looks out at this angle: x goes around and y up."""
    return Matrix.Rotation(a, 4, "Z") @ Matrix(((0, 0, 1, r), (1, 0, 0, 0), (0, 1, 0, z), (0, 0, 0, 1)))


# One segment of the ring, cut across: from the middle and up.
SEGMENT = [(4.12, -5.6), (5.2, -5.6), (5.42, -5.3), (5.36, -4.72), (5.0, -4.3), (4.3, -4.3), (4.12, -4.45)]


def gate(p):
    """The ring that the wolf comes through: eight dark segments with fins, a clamp over every joint, a pipe around them all, and a
    bright rim of frost where the ice breaks out."""
    step = math.tau / 8

    def around(channel, outline, middle, half, parts):
        rings = []
        for i in range(parts + 1):
            a = middle + half * (2 * i / parts - 1)
            rings.append([(r * math.cos(a), r * math.sin(a), z) for r, z in outline])
        p.loft(channel, Matrix.Identity(4), rings)

    def bigger(by):
        return [(4.14, -5.3), (5.2, -5.55), (5.42 + by, -5.3), (5.36 + by, -4.72 + by * 0.5), (5.0 + by * 0.5, -4.3 + by), (4.3, -4.3 + by), (4.14, -4.45)]

    for i in range(8):
        middle = step * (i + 0.5)
        with p.on_bone(shade=DARK):
            around("Hardware", SEGMENT, middle, step * 0.46, 2 if p.far else 4)
        with p.on_bone(shade=IRON):
            for k in (-1, 0, 1):
                around("Hardware", bigger(0.13), middle + k * 0.17, 0.045, 1)
        # A coupling where two pieces of the pipe meet.
        m = facing(middle, 0, 0)
        p.turned("Accent", m @ Vector((-0.2, -5.1, 5.61)), m @ Vector((0.2, -5.1, 5.61)), [(0, 0.24), (1, 0.24)] if p.far else [(0, 0.2), (0.15, 0.26), (0.85, 0.26), (1, 0.2)], 5 if p.far else 10)
        a = step * i
        jaw = [(4.02, -5.0), (4.02, -4.32), (4.24, -4.06), (5.08, -4.06), (5.62, -4.58), (5.94, -4.78), (5.94, -5.42), (5.7, -5.62), (4.9, -5.62)]
        if p.far:
            block(p, "Hardware", upright(a, 0.44), jaw, 0.88)
        else:
            p.slab("Hardware", upright(a, 0.44), jaw, 0.88, 0.09, both=True)
            # A plate on the clamp, and the ears that its bolts go through.
            with p.on_bone(shade=IRON):
                block(p, "Hardware", spin(a, -4.08), box(4.34, -0.6, 4.98, 0.6, 0.12), 0.16, 0.05)
        block(p, "Accent", facing(a, 5.9, -5.1), box(-0.2, -0.2, 0.2, 0.2, 0.0 if p.far else 0.08), 0.12, 0.04)
        with p.on_bone(STILL, STEEL):
            for y in (-0.42, 0.42) if not p.far else ():
                nut(p, spin(a, -3.92), 4.66, y, 0.13)
    with p.on_bone(STILL, STEEL):
        n = 4 if p.far else 8
        circle = [(5.62 + 0.17 * math.cos(math.tau * k / n), -5.1 + 0.17 * math.sin(math.tau * k / n)) for k in range(n)]
        lathe(p, "Detail", [*circle, circle[0]], 24 if p.far else 48)
    with p.on_bone(STILL):
        rim = [(3.72, -4.62), (3.95, -4.22), (4.14, -4.14), (4.3, -4.26), (4.3, -4.5), (3.72, -4.62)]
        lathe(p, "Detail", [rim[i] for i in (0, 1, 3, 0)] if p.far else rim, 32 if p.far else 48)


def seat(p):
    """The round foot in the middle, which ends at the edge of the block. A bolted cover closes the hole in it."""
    down = on(BOTTOM, 7.0)
    if p.far:
        lathe(p, "Hardware", [(2.6, -5.8), (3.6, -6.45), (3.6, -6.9), (3.46, -7), (2.59, -7), (2.45, -6.55), (1.95, -6.55), (1.85, -6.72)], 16)
    else:
        steps = [(-1.2, 2.88), (-0.72, 2.88), (-0.6, 3.6), (-0.55, 3.6), (-0.45, 3.38), (-0.3, 3.38), (-0.2, 3.6), (0, 3.46), (0, 2.59), (-0.45, 2.45), (-0.45, 1.98), (-0.34, 1.98), (-0.28, 1.9)]
        p.turned("Hardware", down @ Vector((0, 0, -1.2)), down @ Vector((0, 0, 0)), [((z + 1.2) / 1.2, r) for z, r in steps], 24)
        for i in range(6):
            block(p, "Hardware", down @ Matrix.Rotation(math.pi * i / 3, 4, "Z") @ Matrix.Translation((2.18, 0, -0.5)), box(-0.4, -0.3, 0.4, 0.3), 0.34, 0.08)
    with p.on_bone(shade=IRON):
        block(p, "Hardware", down, [(1.62 * math.cos(a), 1.62 * math.sin(a)) for a in (math.tau * (i + 0.5) / 8 for i in range(8))], -0.15, 0.05, -0.4)
    p.turned("Hardware", down @ Vector((0, 0, -0.3)), down @ Vector((0, 0, 0)), [(0, 0.74), (1, 0.74)] if p.far else [(0, 0.86), (0.6, 0.86), (0.7, 0.74), (0.92, 0.74), (1, 0.66)], 8 if p.far else 16)
    with p.on_bone(STILL, STEEL):
        for i in range(4 if p.far else 8):
            a = math.tau * (i + 0.5) / (4 if p.far else 8)
            nut(p, down @ Matrix.Translation((0, 0, -0.15)), 1.18 * math.cos(a), 1.18 * math.sin(a), 0.13)


def base(p):
    """A low housing with eight feet, which holds the ring close to what carries it, with ribs below."""
    seat(p)
    p.slab("Hardware", on(TOP, -6.4), EIGHT, 0.9, 0.25, both=True)
    for i in range(8):
        a = math.tau * i / 8
        far = 6.5 if i % 2 == 0 else 6.9
        foot = spin(a, -6.7)
        p.slab("Hardware", foot, box(4.3, -0.9, far, 0.9, 0.3), 1.0, 0.2, both=True)
        with p.on_bone(shade=IRON):
            block(p, "Hardware", foot, box(4.9, -0.66, far - 0.24, 0.66, 0.2), 1.2, 0.08, 0.95)
            # The vent at its end: slats at a slant over a dark hole.
            for k in range(3):
                block(p, "Hardware", facing(a, far - 0.06, -6.5 + 0.27 * k), [(-0.48, -0.07), (0.48, -0.07), (0.48, 0.07), (-0.48, 0.07)], 0.14, 0.04)
        block(p, "Accent", foot, box(5.86, -0.26, far - 0.32, 0.26, 0.0 if p.far else 0.08), 1.32, 0.05, 1.15)
        with p.on_bone(shade=IRON):
            under = spin(a + math.tau / 16) @ Matrix.Rotation(math.pi, 4, "X")
            block(p, "Hardware", under, [(3.4, -0.34), (5.7, -0.2), (5.7, 0.2), (3.4, 0.34)], 6.68, 0.08, 6.3)
            # A sole under the foot.
            block(p, "Hardware", spin(a) @ Matrix.Rotation(math.pi, 4, "X"), box(4.6, -0.6, far - 0.3, 0.6, 0.15), 6.86, 0.06, 6.65)
            # A bracket between two feet, from the housing up to the ring.
            m = a + math.tau / 16
            block(p, "Hardware", upright(m, 0.3), [(5.1, -6.1), (5.72, -6.1), (5.78, -5.75), (5.46, -5.45), (5.1, -5.45)], 0.6, 0.06)
        with p.on_bone(STILL, STEEL):
            if not p.far:
                nut(p, facing(m, 5.73, -5.92), 0, 0, 0.13)
            for y in (-0.46, 0.46):
                nut(p, spin(a, -5.5), far - 0.45, y, 0.14)
                nut(p, spin(a, -6.86) @ Matrix.Rotation(math.pi, 4, "X"), far - 0.62, y * 0.8, 0.12)
    with p.on_bone(shade=DARK):
        lathe(p, "Hardware", [(4.35, -6.35), (4.4, -6.6), (4.85, -6.6), (4.9, -6.35), (4.35, -6.35)], 24 if p.far else 40)


def build(far=False):
    p = Wolf("ForbiddenBlink2", SIZE, {STILL: (0, 0, 0), **{name: (x, -z, y) for name, (x, y, z) in BONES.items()}}, seed=5)
    p.far = far
    base(p)
    gate(p)
    return p


def light(objects):
    """What every mech carries, and what everybody sees from further away than the closest few."""
    made = low_model(objects, build(far=True))
    for o in made:
        if o.name.split(".")[0] in ("Primary", "Secondary"):
            o.data.set_sharp_from_angle(angle=math.radians(9))  # every bend in ice is an edge
    return made
