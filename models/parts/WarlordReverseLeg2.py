"""Set Elephant Guard: a war elephant's leg. Rows of steel tiles, tusks and red cloth, over a shin that is a trunk, with an oil lamp
on each side.

Justin approved the preview on 2026-12-22 ("The 5 legs are good"). Made from scratch together with its effect. The tiles are sewn like
the elephant armor in the Royal Armouries in Leeds."""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from kit import scratch
from kit.fine import blend, close_up, dirty, grain, stains
from kit.kit import Part, _curve, frame
from kit.scratch import share, wander
from kit.shell import SQUARE, shell

GRADE = "Warlord"
# Thick grey-brown hide, ivory, brass, black steel and red cloth. The steel of the tiles is a darker share of the ivory.
COLORS = ("#5a4e42", "#d9c9a3", "#8f6526", "#17171a", "#5a1519")
# Roblox draws Neon with much more contrast by day, so a warm flame starts out pink.
GLOW = "#f2704a"
# Hide, ivory and cloth don't shine like metal.
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic", "Detail": "Fabric"}

TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
# The joints of a leg that bends backward, as in src/shared/LegSkin.luau.
HIP, KNEE, ANKLE = Vector((0, 0, 18.4)), Vector((0, -8, 3)), Vector((0, 4, -17))
STEEL = share("#5d5a52", COLORS[1])
FOLDS = 11
# The folds of the trunk with a brass band. The drum of the ankle would cut one on the last fold.
GILDED = (1, 4, 7, 9)


# The tusk on the right: it starts inside the face, comes out of a collar beside the trunk, sweeps down and out and curls up again.
TUSK = [Vector(q) for q in ((3.12, 6.88, 10.3), (3.27, 7.18, 9.7), (3.7, 7.6, 8.4), (4.3, 8.0, 6.95), (4.4, 8.75, 6.0), (4.0, 9.42, 6.45), (3.45, 9.72, 8.3))]
THICK = [1.05, 1.05, 0.98, 0.84, 0.64, 0.4, 0.05]


def along_tusk(t):
    """The middle of the tusk and its radius at a share of its points."""
    line = _curve(TUSK, 12)
    x = min(max(t, 0), 1) * (len(line) - 1)
    i = min(int(x), len(line) - 2)
    return line[i].lerp(line[i + 1], x - i), float(np.interp(t * (len(THICK) - 1), range(len(THICK)), THICK))


LINE = [along_tusk(i / 72) for i in range(73)]
MIDDLES, RADII = np.array([tuple(q) for q, _ in LINE]), np.array([r for _, r in LINE])


def on_tusk(points):
    """Which of these points lie on a tusk. The steel plates near its root don't."""
    points = np.array(points, float).reshape(-1, 3)
    points[:, 0] = np.abs(points[:, 0])
    away = np.linalg.norm(points[:, None] - MIDDLES[None], axis=2) - RADII
    return (np.abs(away).min(axis=1) < 0.12) & (away.min(axis=1) > -0.2)


def bone_and_steel(point, _facing):
    """The tusks are ivory and get browner toward the root. Everything else in this channel is steel."""
    if on_tusk(point)[0]:
        old = max(0, min(1, (point.z - 7.4) / 3)) * 0.4 + 0.25 * wander(Vector((point.x * 4, point.z * 0.6, point.y * 0.6)), 1)
        return 1 - 0.35 * old, 1 - 0.55 * old, 1 - 0.8 * old
    worn = 0.7 + 0.5 * wander(point, 0.9)
    return tuple(min(1, c * worn) for c in STEEL)


def brass(point, _facing):
    """A red stone sits in the middle of each joint of the trunk."""
    for joint, out in ((KNEE, 4.55), (ANKLE, 3.55)):
        if abs(point.x) > out and math.hypot(point.y - joint.y, point.z - joint.z) < 0.52:
            return share("#a8202c", COLORS[2])
    return 1.0


# The hide is one even grey.
TONES = {"Secondary": bone_and_steel, "Accent": brass}


def fine_ivory(points, _facing, base):
    """Brown stains on the tusks, and tiles that are worn."""
    tusk = np.concatenate([on_tusk(some) for some in np.array_split(points, 20)])
    old = blend((1, 1, 1), share("#6b4a22", COLORS[1]), stains(points, 0.5) * 0.8)
    return np.where(tusk[:, None], old, base * (0.75 + 0.4 * grain(points, 4))[:, None])


OLD_BRASS = dirty(share("#4c3414", COLORS[2]), 0.7, 0.6)
CLOSE_UP = {
    "Secondary.Thigh": (fine_ivory, 11000),
    "Secondary.Shin": (fine_ivory, 5000),
    "Accent.Thigh": (OLD_BRASS, 18000),
    "Accent.Foot": (OLD_BRASS, 6000),
}


def tone(o):
    """Colors the points of a mesh."""
    shade = TONES.get(o.name.split(".")[0])
    if shade:
        layer = o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for corner in o.data.loops:
            v = o.data.vertices[corner.vertex_index]
            much = shade(v.co, v.normal)
            layer.data[corner.index].color = (*(much if isinstance(much, tuple) else (much,) * 3), 1)


class Whole(Part):
    """The model for close up, with its stains and worn brass."""

    low = False

    def finish(self):
        made, removed = super().finish()
        for o in made:
            tone(o)
            if o.name in CLOSE_UP:
                close_up(o, *CLOSE_UP[o.name])
        return made, removed


class Low(Part):
    """The model that every mech carries, drawn from the same shapes: rounds with fewer sides and steps. Nothing is made coarser
    later, so nothing tears."""

    low = True

    def __init__(self, *rest, **more):
        super().__init__(*rest, **more)
        # Every face goes that nobody can see, also a big one.
        self.keeps = 60

    def finish(self):
        made, removed = super().finish()
        for o in made:
            tone(o)
            if o.name == "Secondary.Thigh":
                # The tusks look round, although they have few sides.
                ivory = on_tusk([v.co for v in o.data.vertices])
                for e in o.data.edges:
                    if all(ivory[v] for v in e.vertices):
                        e.use_edge_sharp = False
        return made, removed

    def exact(self, channel, a, b, profile, sides):
        super().turned(channel, a, b, profile, sides)

    def loft(self, channel, place, rings, caps=True):
        # The shells of the kit have 15 rings. Nine show the same curve.
        super().loft(channel, place, [*rings[:1], *rings[1:-1:2], rings[-1]] if len(rings) == 15 else rings, caps)

    def turned(self, channel, a, b, profile, sides=24):
        r = max(r for _, r in profile)
        if len(profile) > 3 and profile[0] == profile[-1]:
            # A ring around something round.
            profile, sides = [(0, r), (1, r)], 12 if r > 1 else 8
        super().turned(channel, a, b, profile, min(sides, 4 if r < 0.4 else 6 if r < 0.72 else 8 if r < 1.3 else 12 if r < 2.6 else 14))

    def slab(self, channel, place, outline, depth, chamfer=0.22, both=False):
        self.loft(channel, place, [[(*q, 0) for q in outline], [(*q, depth) for q in outline]])

    def horn(self, channel, points, radii, sides=12, flat=1.0, wide=None):
        r = max(radii)
        path = [Vector(q) for q in points]
        path = path if r < 0.3 else _curve(path, 2)
        sides = min(sides, 3 if r < 0.16 else 4 if r < 0.4 else 6 if r < 0.9 else 8 if r < 1.7 else 10)
        rings, last, end = [], None, len(path) - 1
        for i, q in enumerate(path):
            t = (path[min(i + 1, end)] - path[max(i - 1, 0)]).normalized()
            u = last or (Vector(wide) if wide else Z if abs(t.z) < 0.9 else X)
            u = (u - t * u.dot(t)).normalized()
            last, v = u, t.cross(u)
            at = i / end * (len(radii) - 1)
            k = min(int(at), len(radii) - 1)
            r = radii[k] + (radii[min(k + 1, len(radii) - 1)] - radii[k]) * (at - k)
            rings.append([tuple(q + (u * math.cos(TAU * j / sides) + v * math.sin(TAU * j / sides) * flat) * r) for j in range(sides)])
        self.loft(channel, Matrix.Identity(4), rings)
        return path

    def loop(self, channel, points, r, sides=8):
        super().loop(channel, points[::2], r, 3)


def lug(p, a, b, r, bolts="Detail"):
    """`lug` of the kit: a drum with a round cap at both ends. The simple one leaves out the ring of small bolts."""
    if not p.low:
        return scratch.lug(p, a, b, r, bolts=bolts)
    drum = [(0, 0.78), (0.05, 1), (0.2, 1), (0.23, 0.88), (0.77, 0.88), (0.8, 1), (0.95, 1), (1, 0.78)]
    if r > 2.5:
        # The hide covers the middle of the hip's drum.
        drum = [drum[0], drum[1], drum[-2], drum[-1]]
    p.exact("Hardware", a, b, [(t, r * w) for t, w in drum], 14)
    way = (b - a).normalized()
    for end, out in ((a, -way), (b, way)):
        p.exact("Accent", end - out * 0.1, end + out * 0.27, [(0, r * 0.56), (0.7, r * 0.56), (1, r * 0.46)], 14)
        p.exact(bolts, end + out * 0.2, end + out * 0.42, [(0, r * 0.26), (1, r * 0.2)], 6)


def side(at, right, up, out):
    """A frame at a point whose third axis points outward, whichever side of the leg it is on."""
    right, up = Vector(right), Vector(up)
    return frame(at, right if right.cross(up).dot(Vector(out)) > 0 else -right, up)


def ring(wide):
    """A short band around a tusk."""
    return [(0, wide - 0.12), (0.25, wide), (0.75, wide), (1, wide - 0.12)]


def flank(p, s):
    """One side of the thigh: tiles sewn row over row, a brass boss over the hip and a tusk with two bands."""
    for row in range(6):
        for k in range(4 if row > 4 else 5):
            at = (s * (4.35 + 0.064 * (5 - row)), 2.8 - 1.9 * k - 0.45 * row, 17.4 - 1.95 * row)
            tile = [(-0.86, -1.0), (0.86, -1.0), (0.86, 0.9), (0.6, 1.12), (-0.6, 1.12), (-0.86, 0.9)]
            p.slab("Secondary" if (row + k) % 4 else "Accent", side(at, Y, (s * 0.12, 0, 1), X * s), tile, 0.3, 0.08)
    boss = Vector((s * 4.3, 6.4, 13.2))
    steps = [(0, 1.9), (0.3, 1.95), (0.45, 1.6), (0.6, 1.65), (0.8, 1.0), (1, 0.3)]
    p.turned("Accent", boss - X * s * 0.5, boss + X * s, [steps[1], steps[3], steps[5]] if p.low else steps, 28)
    for i in range(0 if p.low else 10):
        nail = boss + 1.72 * (Y * math.cos(TAU * i / 10) + Z * math.sin(TAU * i / 10))
        p.turned("Detail", nail, nail + X * s * 0.3, [(0, 0.2), (0.6, 0.17), (1, 0.06)], 8)
    flip = Vector((s, 1, 1))
    p.horn("Secondary", [q * flip for q in TUSK], THICK, 14)
    # A collar where it leaves the face, and two bands.
    for t, half, more in ((0.1, 0.85, 0.36), (0.4, 0.3, 0.2), (0.57, 0.28, 0.18)):
        (at, wide), way = along_tusk(t), (along_tusk(t + 0.03)[0] - along_tusk(t - 0.03)[0]).normalized()
        p.turned("Accent", (at - way * half) * flip, (at + way * half) * flip, ring(wide + more), 18)


def cloth(p, s):
    """Red cloth behind the tiles, in strips with a brass hem and a small bell."""
    for i in range(5):
        at, long = Vector((s * 4.7, 2.4 - 2.05 * i, 7.2 - 0.35 * i)), 5.0 - 0.5 * abs(i - 2)
        strip = [(-0.98, 0), (-0.98, 0.8 - long), (0, -long), (0.98, 0.8 - long), (0.98, 0)]
        hem = [(-0.98, 0.8 - long), (0, -long), (0.98, 0.8 - long), (0.98, 1.3 - long), (0, 0.5 - long), (-0.98, 1.3 - long)]
        p.slab("Detail", side(at, Y, Z, X * s), strip, 0.16, 0.05, both=True)
        p.slab("Accent", side(at + X * s * 0.08, Y, Z, X * s), hem, 0.16, 0.04)
        end = at - Z * (long - 0.1)
        bell = [(0, 0.1), (0.15, 0.24), (0.5, 0.36), (0.85, 0.48), (1, 0.4)]
        p.turned("Accent", end, end - Z * 1.2, bell[::2] if p.low else bell, 5 if p.low else 14)


def lamp(p, s):
    """An oil lamp on a chain. Its brass is a mesh of its own, so that the game can swing it. The flame stays with the leg."""
    top = Vector((s * 5.0, 5.7, 11.4))
    middle = top - Z * 3.9
    with p.turns("LampA" if s > 0 else "LampB", "Accent"):
        for j in range(4):
            wide = (Y if j % 2 else X) * 0.22
            links = [top - Z * (0.35 + 0.62 * j) + wide * math.cos(TAU * m / 8) + Z * 0.42 * math.sin(TAU * m / 8) for m in range(8)] if p.low else [
                top - Z * (0.35 + 0.62 * j) + wide * math.cos(TAU * m / 10) + Z * 0.42 * math.sin(TAU * m / 10) for m in range(10)
            ]
            p.loop("Accent", links, 0.075, 6)
        bowl = [(0, 0.1), (0.1, 0.42), (0.18, 0.2), (0.35, 0.8), (0.7, 1.0), (0.9, 0.95), (1, 0.8)]
        bowl = [(0, 0.35), (0.18, 0.25), (0.5, 0.95), (1, 0.9)] if p.low else bowl
        p.turned("Accent", middle - Z * 1.5, middle - Z * 0.2, bowl, 22)
        p.turned("Accent", middle + Z * 1.25, middle + Z * 2.0, [(0, 0.95), (0.2, 0.8), (0.6, 0.35), (1, 0.12)], 18)
        for m in range(4):
            out = X * math.cos(TAU * m / 4 + 0.4) + Y * math.sin(TAU * m / 4 + 0.4)
            p.horn("Accent", [middle + out * r + Z * z for r, z in ((0.85, -0.3), (0.95, 0.6), (0.85, 1.35))], [0.08, 0.08, 0.08], 6)
    p.turned("Glow", middle - Z * 0.3, middle + Z, [(0, 0.3), (0.2, 0.52), (0.45, 0.42), (0.8, 0.14), (1, 0.01)], 14)


BROW = ([(0, 3.6, 21.2), (0, 6.2, 13.5), (0, 1.2, 5.0)], [(3.6, 1.6), (5.4, 2.6), (4.9, 2.4), (2.6, 1.3)], (0, 1, 0.15))
NAPE = ([(0, -3.6, 19.5), (0, -6.4, 13), (0, -7.8, 6.5)], [(3.0, 1.2), (4.2, 1.8), (3.0, 1.2)], (0, -1, 0.1))
SHIELD = ([(0, -4.8, 4.8), (0, -2.8, -5), (0, 4.5, -14)], [(2.8, 1.2), (4.3, 2.1), (3.7, 1.9), (2.6, 1.2)], (0, 1, 0.35))


def surface(shape, v=0.86, steps=120):
    """Points along the ridge of a shell of this shape: (height z, depth y, half width)."""
    points, sizes, out = shape
    path = _curve([Vector(q) for q in points], 6)
    out = Vector(out)

    def on(t):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        return path[i].lerp(path[i + 1], x - i)

    made = []
    for k in range(steps + 1):
        t = k / steps
        x = t * (len(sizes) - 1)
        i = min(int(x), len(sizes) - 2)
        f = (x - i) ** 2 * (3 - 2 * (x - i))
        wide, high = (a + (b - a) * f for a, b in zip(sizes[i], sizes[i + 1]))
        ahead = (on(t + 0.02) - on(t - 0.02)).normalized()
        ridge = ahead.cross(X).normalized()
        ridge = ridge if ridge.dot(out) > 0 else -ridge
        q = on(t) + ridge * (high * v)
        made.append((q.z, q.y, wide))
    return sorted(made)


def reader(shape, v=0.86):
    """The depth and the half width of a shell's face at a height."""
    z, y, wide = (np.array(c) for c in zip(*surface(shape, v)))
    return lambda h: (float(np.interp(h, z, y)), float(np.interp(h, z, wide)))


FACE = reader(BROW)
BACK = reader(NAPE)


def dome(p, at, out, r=0.26):
    """A brass rivet."""
    out = Vector(out).normalized()
    if p.low:
        if r > 0.3:
            p.exact("Accent", Vector(at) - out * 0.05, Vector(at) + out * r * 0.95, [(0, r * 1.08), (1, r * 0.55)], 4 if r < 0.35 else 5 if r < 0.5 else 8)
        return
    p.turned("Accent", Vector(at) - out * 0.15, Vector(at) + out * r * 1.1, [(0, r), (0.55, r * 0.9), (1, r * 0.3)], 8)


def skin(p, channel, rows, lift, thick=0.5, face=None, out=1):
    """A plate that lies on a shell. The rows are (height, half width); `lift` is how far it stands off."""
    face = face or FACE
    rings = []
    for z, w in rows:
        y = face(z)[0]
        xs = [-w, w] if p.low else [w * k / 3 for k in range(-3, 4)]
        rings.append([(x, y + out * lift, z) for x in xs] + [(x, y + out * (lift - thick), z) for x in reversed(xs)])
    p.loft(channel, Matrix.Identity(4), rings)


def edges(p, rows, lift, r, face=None, out=1, studs=True):
    """The brass edge around such a plate, with rivets just inside it."""
    face = face or FACE

    def at(z, x, more=0.0):
        return Vector((x, face(z)[0] + out * (lift + more), z))

    for s in (1, -1):
        p.horn("Accent", [at(z, s * w) for z, w in rows], [r], 6)
    for z, w in (rows[0], rows[-1]):
        p.horn("Accent", [at(z, -w - r * 0.5), at(z, 0), at(z, w + r * 0.5)], [r], 6)
    if studs:
        for (z0, w0), (z1, w1) in zip(rows, rows[1:]):
            count = max(1, int(abs(z1 - z0) / 1.3))
            for i in range(count):
                t = (i + 0.5) / count
                for s in (1, -1):
                    w = w0 + (w1 - w0) * t
                    dome(p, at(z0 + (z1 - z0) * t, s * (w - 0.6)), (0, out, 0), 0.22)


def eye(p, s):
    """A small eye deep under a heavy brow."""
    x, z = s * 2.75, 13.3
    y = FACE(z)[0]
    at = Vector((x, y, z))
    p.turned("Hardware", at - Y * 0.3, at + Y * 0.22, [(0, 1.15), (0.8, 1.15), (1, 0.95)], 16)
    p.turned("Hardware", at + Y * 0.1, at + Y * 0.62, [(0, 0.5), (0.45, 0.46), (0.8, 0.3), (1, 0.04)], 14)
    dome(p, at + Vector((-s * 0.14, 0.52, 0.14)), (0, 1, 0), 0.12)
    p.loop("Accent", [at + Vector((math.cos(a) * 0.82, 0.3, math.sin(a) * 0.62)) for a in (TAU * i / 18 for i in range(18))], 0.14, 6)
    lid = [at + Vector((s * dx, dy, dz)) for dx, dy, dz in ((-1.5, -0.1, 0.35), (-0.7, 0.55, 1.05), (0.4, 0.6, 1.2), (1.5, -0.1, 0.55))]
    p.horn("Primary", lid, [0.3, 0.6, 0.62, 0.3], 10)
    p.horn("Accent", [q + Vector((0, 0.45, -0.3)) for q in lid], [0.1, 0.17, 0.17, 0.1], 6)
    low = [at + Vector((s * dx, dy, dz)) for dx, dy, dz in ((-1.3, -0.1, -0.2), (0, 0.45, -0.98), (1.35, -0.1, -0.1))]
    p.horn("Primary", low, [0.22, 0.4, 0.22], 8)


def ear(p, s):
    """A great ear plate that lies over the front of the tiles."""
    shape = [(4.3, 18.0), (2.6, 19.8), (0.4, 19.4), (-0.8, 17.4), (-0.5, 15.6), (-0.9, 13.8), (0.3, 12.0), (1.6, 11.4), (2.5, 9.0), (3.6, 10.2), (3.8, 12.4), (4.4, 13.8)]
    shape = [(v.x, v.y) for v in _curve([Vector((y, z, 0)) for y, z in shape + shape[:1]], 2 if p.low else 3)[:-1]]
    place = side((s * 5.05, 4.3, 0), (-s * 0.05, 1, 0), Z, X * s)

    def flat(points):
        # For the left ear the frame's right is to the back, so it is drawn mirrored and run the other way round.
        made = [(s * (y - 4.3), z) for y, z in points]
        return made if s < 0 else made

    def ccw(points):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        return points if area > 0 else points[::-1]

    outline = ccw(flat(shape))
    p.slab("Primary", place, outline, 0.34, 0.1, both=True)
    middle = (1.7, 14.6)
    inner = [(middle[0] + (y - middle[0]) * 0.62, middle[1] + (z - middle[1]) * 0.66) for y, z in shape]
    p.slab("Primary", place @ Matrix.Translation((0, 0, 0.3)), ccw(flat(inner[:: 2 if p.low else 1])), 0.2, 0.08)
    edge = [place @ Vector((u, v, 0.34)) for u, v in outline]
    if p.low:
        # One closed gold rim all around, and a stud on it here and there.
        rim = [(0.05, -0.16), (0.05, 0.4), (-0.38, 0.4), (-0.38, -0.16)]
        ways = [Vector(outline[(i + 1) % len(outline)]) - Vector(outline[i - 1]) for i in range(len(outline))]
        outs = [Vector((w.y, -w.x)).normalized() for w in ways]
        p.loft("Accent", place, [[(u + o.x * q, v + o.y * q, 0.2 + h) for (u, v), o in zip(outline, outs)] for q, h in rim], caps=False)
        for (u, v), o in list(zip(outline, outs))[1::3]:
            dome(p, place @ Vector((u - o.x * 0.17, v - o.y * 0.17, 0.6)), X * s, 0.301)
    else:
        for a, b in zip(edge, edge[1:] + edge[:1]):
            p.horn("Accent", [a, b], [0.19], 6)
        for a in edge[1::4]:
            dome(p, a, X * s, 0.27)
    for u, v in ccw(flat(inner))[::4]:
        dome(p, place @ Vector((u, v, 0.48)), X * s, 0.2)
    for z in (17.2, 13.8):
        p.turned("Accent", (s * 4.6, 4.2, z), (s * 5.8, 4.2, z), [(0, 0.55), (0.8, 0.55), (1, 0.35)], 10)


def trunk_root(p):
    """The trunk leaves the face between the tusks and runs down into the shin."""
    y = FACE(11.6)[0]
    line = _curve([Vector((0, y - 0.6, 11.8)), Vector((0, FACE(9.2)[0] + 0.1, 9.2)), Vector((0, 4.3, 5.9)), Vector((0, 1.0, 4.2)), Vector((0, -2.6, 3.4))], 8)

    def on(t):
        x = min(max(t, 0), 1) * (len(line) - 1)
        i = min(int(x), len(line) - 2)
        return line[i].lerp(line[i + 1], x - i)

    p.horn("Hardware", [on(i / 8 + (0.02 if i == 0 else 0)) for i in range(0, 9, 2 if p.low else 1)], [1.8, 1.2], 14)
    count = 7
    for i in range(count):
        a, b = on(i / count), on((i + 0.93) / count)
        r = 2.25 - 0.8 * i / count
        p.turned("Primary", a, b, [(0, r * 0.82), (0.15, r), (1, r * 0.86)] if p.low else [(0, r * 0.82), (0.15, r), (0.75, r * 0.98), (1, r * 0.8)], 18)
        if p.low:
            if i % 2 == 0 and i < 6:
                p.exact("Accent", a.lerp(b, 0.42), a.lerp(b, 0.7), [(0, r * 1.09), (1, r * 1.09)], 12)
        elif i % 2 == 0:
            p.turned("Accent", a.lerp(b, 0.5), a.lerp(b, 0.74), [(0, r * 0.95), (0.3, r * 1.07), (0.7, r * 1.07), (1, r * 0.95)], 18)


def head(p):
    brow, sizes, out = BROW
    for start, end in ((0, 0.62), (0.65, 1)):
        shell(p, "Primary", brow, sizes, out, start, end, X, SQUARE)
    # Dark steel under the hide shows as a rim around it and in its seam.
    shell(p, "Hardware", brow, [(a * 1.05, b * 0.42) for a, b in sizes], out, 0.02, 0.98, X, SQUARE)
    # The steel brow plate and its brass edge.
    plate = [(20.2, 2.9), (19.0, 3.8), (17.0, 4.1), (15.8, 3.3), (15.1, 1.2), (14.5, 0.5)]
    skin(p, "Secondary", plate, 0.4, 0.7)
    edges(p, plate, 0.42, 0.24)
    for x, z in ((0, 18.6), (0, 16.4)):
        dome(p, (x, FACE(z)[0] + 0.4, z), Y, 0.8 if z > 17 else 0.55)
    for x in (-2.2, 2.2):
        dome(p, (x, FACE(17.6)[0] + 0.4, 17.6), Y, 0.42)
    # Studs down the bridge between the eyes.
    for i in range(4):
        z = 13.9 - 0.62 * i
        dome(p, (0, FACE(z)[0], z), Y, 0.34)
    # Brass along the two front corners of the skull, and along the seam.
    for s in (1, -1):
        for span in ((20.3, 17.6, 14.6, 12.0, 10.9), (9.7, 7.8, 6.2)):
            corner = [Vector((s * FACE(z)[1] * 0.9, FACE(z)[0] - 0.22, z)) for z in span]
            p.horn("Accent", corner, [0.24], 6)
            for z in [a + (b - a) * 0.5 for a, b in zip(span, span[1:])]:
                dome(p, (s * (FACE(z)[1] * 0.9 - 0.55), FACE(z)[0], z), Y, 0.24)
        # A steel cheek plate under each eye.
        cheek = [(1.9, 11.7), (4.0, 12.0), (3.9, 9.4), (2.4, 8.2), (1.7, 9.6)]
        pts = [Vector((s * x, FACE(z)[0] + 0.12, z)) for x, z in cheek]
        p.loft("Secondary", Matrix.Identity(4), [[q - Y * 0.6 for q in pts], pts])
        for a, b in zip(pts, pts[1:] + pts[:1]):
            p.horn("Accent", [a, b], [0.14], 6)
        eye(p, s)
    trunk_root(p)


def nape(p):
    """The back of the thigh: hide with a brass edge and a spine of steel."""
    points, sizes, out = NAPE
    shell(p, "Primary", points, sizes, out, 0, 1, X, SQUARE)
    shell(p, "Hardware", points, [(a * 1.07, b * 0.4) for a, b in sizes], out, 0.02, 0.98, X, SQUARE)
    spine = [(18.4, 1.2), (15.5, 1.9), (11.5, 1.9), (8.0, 1.0)]
    skin(p, "Secondary", spine, 0.28, 0.6, BACK, -1)
    edges(p, spine, 0.3, 0.18, BACK, -1, studs=False)
    for z in (17.4, 15.2, 13.0, 10.8, 8.8):
        dome(p, (0, BACK(z)[0] - 0.28, z), -Y, 0.42)
    for s in (1, -1):
        span = (18.6, 15.5, 12.0, 9.0, 7.4)
        p.horn("Accent", [Vector((s * BACK(z)[1] * 0.9, BACK(z)[0] + 0.22, z)) for z in span], [0.22], 6)
        for z in (17.0, 14.6, 12.2, 9.8):
            dome(p, (s * (BACK(z)[1] * 0.9 - 0.6), BACK(z)[0], z), -Y, 0.24)


def thigh(p):
    (p.exact if p.low else p.turned)("Hardware", (0, 0, 25), (0, 0, 20.4), [(0, 4.6), (0.22, 4.6), (0.3, 3.8), (1, 3.2)], 20)
    lug(p, HIP - X * 4.6, HIP + X * 4.6, 2.9)
    p.horn("Hardware", [HIP, (0, -2.4, 11), KNEE], [2.5, 2.4, 1.9], 12)
    head(p)
    nape(p)
    for s in (1, -1):
        flank(p, s)
        ear(p, s)
        cloth(p, s)
        lamp(p, s)


def shin(p):
    """A trunk: thick rings all around, thinner toward the ankle, with a ram on each side."""
    lug(p, KNEE - X * 4.4, KNEE + X * 4.4, 1.95, bolts="Accent")

    def at(t):
        return KNEE.lerp(ANKLE, t) - Y * 1.75 * math.sin(t * math.pi)

    z, y, wide = (np.array(c) for c in zip(*surface(SHIELD, 0.95)))
    samples = list(zip(y, z, wide))

    def section(t):
        """The middle, the two ways across, and how far the trunk reaches sideways, to the front and to the back."""
        ahead = (at(t + 0.02) - at(t - 0.02)).normalized()
        out = X.cross(ahead).normalized()
        out = out if out.y > 0 else -out
        c = at(t)
        r = 3.9 - 1.35 * t
        r = min(r, 1.9 + 6.5 * t)
        along = [(Vector((0, a, b)) - c).dot(ahead) for a, b, _ in samples]
        order = np.argsort(along)
        along = np.array(along)[order]
        deep = np.array([(Vector((0, a, b)) - c).dot(out) for a, b, _ in samples])[order]
        front, side_to = r, r
        if along[0] <= 0 <= along[-1]:
            front = max(r, float(np.interp(0, along, deep)))
            side_to = max(r, float(np.interp(0, along, wide[order])) * 0.98)
        return c, out, min(side_to, 1.9 + 11 * t), min(front, 1.85 + 7 * t), r

    def hoop_at(t, k):
        c, out, w, front, back = section(t)
        ring = []
        for i in range(12 if p.low else 24):
            a = TAU * i / (12 if p.low else 24)
            x, v = math.cos(a), math.sin(a)
            x, v = math.copysign(abs(x) ** 0.85, x), math.copysign(abs(v) ** 0.85, v)
            ring.append(c + X * (x * w * k) + out * (v * (front if v > 0 else back) * k))
        return ring

    def band(channel, parts):
        p.loft(channel, Matrix.Identity(4), [hoop_at(max(t, 0.0), k) for t, k in parts])

    band("Hardware", [(t / 12, 0.76) for t in range(0, 13, 3 if p.low else 1)])
    for i in range(FOLDS):
        t, step = i / FOLDS, 1 / FOLDS
        if p.low:
            band("Primary", [(t + step * u, k) for u, k in ((0.0, 0.9), (0.14, 1.02), (0.78, 1.0))])
            band("Secondary", [(t + step * u, k) for u, k in ((0.7, 0.94), (1.04, 0.92))])
            if i in GILDED:
                band("Accent", [(t + step * u, k) for u, k in ((0.4, 1.08), (0.68, 1.08))])
            continue
        band("Primary", [(t + step * u, k) for u, k in ((0.0, 0.86), (0.1, 0.99), (0.6, 1.02), (0.76, 0.97), (0.8, 0.86))])
        band("Secondary", [(t + step * u, k) for u, k in ((0.7, 0.8), (0.76, 0.93), (0.98, 0.91), (1.06, 0.8))])
        if i not in GILDED:
            continue
        band("Accent", [(t + step * u, k) for u, k in ((0.42, 0.98), (0.47, 1.06), (0.65, 1.06), (0.7, 0.97))])
        c, out, w, front, back = section(t + step * 0.25)
        k = 1.02
        for a in (math.pi / 2, math.pi / 2 - 0.55, math.pi / 2 + 0.55, 0.0, math.pi):
            x, v = math.cos(a), math.sin(a)
            q = c + X * (math.copysign(abs(x) ** 0.85, x) * w * k) + out * (math.copysign(abs(v) ** 0.85, v) * (front if v > 0 else back) * k)
            if abs(x) > 0.99:
                continue
            dome(p, q, (q - c), 0.27)
    for s in (1, -1):
        top, low = at(0.02) + X * s * 4.95, at(0.93) + X * s * 4.35
        way = (low - top).normalized()
        middle = top.lerp(low, 0.55)
        p.turned("Hardware", top + way * 0.3, middle, [(0, 0.5), (0.05, 0.68), (0.85, 0.68), (1, 0.5)], 14)
        p.turned("Secondary", middle - way * 0.2, low, [(0, 0.36), (1, 0.36)], 12)
        for t, r in ((0.12, 0.82), (0.5, 0.86)):
            q = top.lerp(low, t)
            p.turned("Accent", q - way * 0.3, q + way * 0.3, ring(r), 16)
        for q, inner in ((top, 4.0), (low, 3.0)):
            p.turned("Hardware", (s * inner, q.y, q.z), (q.x + s * 0.45, q.y, q.z), [(0, 0.72), (1, 0.62)] if p.low else [(0, 0.72), (0.85, 0.72), (1, 0.55)], 14)
            p.turned("Accent", (q.x + s * 0.35, q.y, q.z), (q.x + s * 0.68, q.y, q.z), [(0, 0.5), (1, 0.3)] if p.low else [(0, 0.5), (0.6, 0.45), (1, 0.15)], 10)


def foot(p):
    """Round and heavy, in five toes, each with a brass nail."""
    lug(p, ANKLE - X * 3.4, ANKLE + X * 3.4, 1.9, bolts="Accent")

    around = 16 if p.low else 28

    def oval(r, z):
        return [(math.cos(TAU * i / around) * r, 0.8 + math.sin(TAU * i / around) * r * 1.22, z) for i in range(around)]

    def point(a, r, z):
        return Vector((math.cos(a) * r, 0.8 + math.sin(a) * r * 1.22, z))

    def wedge(a0, a1, rows, inner=2.8):
        rings = []
        for z, r in rows:
            n = max(4, round((a1 - a0) * 3)) if p.low else 7
            outer = [point(a0 + (a1 - a0) * i / (n - 1), r * (0.93 if i in (0, n - 1) else 1.0), z) for i in range(n)]
            back = [point(a1, inner, z), point((a0 + a1) / 2, inner, z), point(a0, inner, z)]
            rings.append(outer + back)
        p.loft("Primary", Matrix.Identity(4), rings)

    here = frame((0, 0, 0), X, Y)
    p.loft("Primary", here, [oval(r, z) for z, r in ((-21.6, 4.7), (-21.0, 5.15), (-19.6, 4.1), (-18.0, 3.1), (-16.8, 2.4))])
    p.loft("Hardware", here, [oval(r, z) for z, r in ((-24.7, 3.2), (-21.3, 3.4))])
    p.loft("Hardware", here, [oval(r, z) for z, r in ((-25, 4.7), (-24.4, 5.2))])
    wide, gap = math.radians(36), math.radians(13)
    rows = ((-24.55, 5.05), (-24.1, 5.45), (-23.0, 5.65), (-22.0, 5.45), (-21.25, 4.95))
    for i in range(5):
        a = math.pi / 2 + (i - 2) * (wide + gap)
        wedge(a - wide / 2, a + wide / 2, rows)
        out = Vector((math.cos(a), math.sin(a) * 1.22, 0)).normalized()
        nail = [point(a, 4.8, -21.9), point(a, 5.2, -22.9) + out * 0.2, point(a, 5.0, -24.45) + out * 0.4]
        p.horn("Accent", nail, [0.5, 0.85, 0.55], 10, 0.75, Vector((-out.y, out.x, 0)))
        dome(p, point(a, 5.3, -21.65), out + Z * 0.4, 0.34)
    wedge(math.radians(214), math.radians(326), rows)
    for i in range(11 if p.low else 16):
        a = TAU * (i + 0.5) / (11 if p.low else 16)
        dome(p, point(a, 4.02, -19.45), Vector((math.cos(a), math.sin(a) / 1.22, 0.7)), 0.34)
    band = [(0, 4.4), (0.2, 4.85), (0.8, 4.75), (1, 4.2)]
    p.loft("Accent", here, [[(math.cos(TAU * i / around) * r, 0.8 + math.sin(TAU * i / around) * r * 1.2, z * 0.8 - 20.4) for i in range(around)] for z, r in band])


def make(p):
    for name, draw in (("Thigh", thigh), ("Shin", shin), ("Foot", foot)):
        with p.piece(name):
            draw(p)
    return p


def build():
    p = Whole("WarlordReverseLeg2", (12, 20, 50), seed=7)
    p.bevel = 0.05
    p.raw = ("Accent.Thigh", "Accent.Shin", "Accent.Foot", "Accent.LampA", "Accent.LampB")
    return make(p)


def light(objects):
    """What every mech carries: the same leg drawn again with few triangles. The whole one is only for close up."""
    looks = {o.name: (o.data.materials[0], o["channel"], o["material"]) for o in objects}
    for o in objects:
        bpy.data.objects.remove(o)
    made, _ = make(Low("WarlordReverseLeg2", (12, 20, 50), seed=7)).finish()
    for o in made:
        paint, o["channel"], o["material"] = looks[o.name]
        o.data.materials.append(paint)
    return made
