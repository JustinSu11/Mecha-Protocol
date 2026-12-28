"""The Watcher: a dead giant of pale stone and bronze, older than the mechs, that sat down on the hill, leaned back against
a chalk crag and still looks over the valley with its one eye. Grass and trees grow on it, and a mech walked through the
village at its feet. It follows the Great Buddha of Kamakura, a bronze giant that has sat in the open since a tsunami took its
hall: https://en.wikipedia.org/wiki/K%C5%8Dtoku-in. That it rests under growing things comes from the peaceful robot that
tends the gardens in Castle in the Sky: https://en.wikipedia.org/wiki/Castle_in_the_Sky"""

import math
from random import Random

import bmesh
import numpy as np

from nature import Landmark, Rock
from small import *
from draw import METER, along, round_rail
from wrecks import hand

KINDS = {
    "granite": dict(code="#9e9e7e", rough=0.9, grain=0.24),
    "worn": dict(code="#a67a3e", rough=0.92, grain=0.3),
    "pale": dict(code="#8e8773", rough=0.88, grain=0.18),
    "lichen": dict(code="#858a58", rough=0.95, grain=0.35),
    "seam": dict(code="#514b3b", rough=0.95, grain=0.15),
    "moss": dict(code="#567a2c", rough=0.95, grain=0.35),
    "grass": dict(code="#8ea044", rough=0.9, grain=0.2),
    "shade": dict(code="#365c2a", rough=0.9, grain=0.25),
    "earth": dict(code="#7c6645", rough=0.97, grain=0.3),
    "wood": dict(code="#7a5236", rough=0.9, grain=0.2),
    "eye": dict(code="#10161f", rough=0.08),
    "glint": dict(code="#ffc53d", rough=0.3, glow=2.0),
    # The crag behind it is chalk like the hills, a shade darker. The weathered giant stands out dark against it.
    "rock": dict(code="#b7a482"),
    "bed": dict(code="#77744a", rough=0.95, grain=0.3),
}
# What gets into the same mesh in Roblox, where a model has at most 12. As on the approved picture: a pale cream body, brass
# that has weathered to a warm brown on its hoops and its wheel, and a dark eye that doesn't glow.
SAME = {"shade": "moss", "pale": "granite", "old_ochre": "granite", "old_bone": "granite", "old_sage": "worn", "rusted": "worn", "lichen": "granite"}

# The giant counts in its own frame: x is the way it looks, to the south-west, and z is 0 on the top of the hill.
SEAT = move(34, 30, -9) @ turn(222)


def raw(w, kind, points, faces):
    """A mesh of my own among the stones, in one of the KINDS."""
    n = len(points)
    if not n:  # a small body may have no stone of one tone
        return
    w.stones.setdefault(kind, []).append(
        (np.array(points, np.float32), np.array(faces), np.ones(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32))
    )


def low(w, x, y):
    """How high the hill lies under a place of the giant's frame."""
    p = SEAT @ Vector((x, y, 0))
    return w.ground_at(p.x, p.y)


# --- what grows on it -------------------------------------------------------------------------------------------------------


def tufts(w, spots, long=4.0):
    r = w.random
    for kind, share in (("grass", spots[::2]), ("moss", spots[1::2])):
        verts, faces = [], []
        for p in share:
            for k in range(4):
                a = r.uniform(0, 6.3)
                side = Vector((-math.sin(a), math.cos(a), 0)) * long * 0.14
                tip = p + Vector((math.cos(a) * long * 0.55, math.sin(a) * long * 0.55, long * r.uniform(0.6, 1.3)))
                m = len(verts)
                verts.extend((p - side - Z * 0.8, p + side - Z * 0.8, tip))
                faces.extend(((m, m + 1, m + 2), (m + 1, m, m + 2)))
        raw(w, kind, verts, faces)


def vine(w, p, long):
    """A strand with leaves that hangs from an edge."""
    r = w.random
    verts, faces = [], []
    out = Vector((p.x, p.y, 0)) - Vector((SEAT.translation.x, SEAT.translation.y, 0))
    side = Vector((-out.y, out.x, 0)).normalized()
    n = max(3, int(long / 4))
    for i in range(n):
        a = p - Z * (long * i / n) + side * math.sin(i * 1.3) * 0.8
        for k in (-1, 1):
            m = len(verts)
            tip = a + side * k * r.uniform(1.6, 3.4) - Z * r.uniform(0.5, 2.5)
            verts.extend((a + Z * 0.9, a - Z * 0.9 - side * k * 0.4, tip, a - Z * (long / n + 0.8)))
            faces.extend(((m, m + 1, m + 2), (m + 2, m + 1, m), (m, m + 3, m + 1), (m + 1, m + 3, m)))
    raw(w, "shade", verts, faces)


def moss(w, frame, radii, reach=1.0, vines=5, seed=0.0):
    """A cap of moss over the top of a round part, with a ragged rim, grass on it and vines from its edge. `frame` is at the
    part's middle in the landmark, and `reach` how far down it grows, as an angle from the top."""
    r = w.random
    around, down = 30, 5
    rim = [reach * (1 + 0.28 * math.sin(3 * a + seed) * math.sin(5 * a + 2 * seed) + r.uniform(-0.14, 0.14)) for a in (2 * math.pi * k / around for k in range(around))]

    def at(k, t, far):
        a, b = 2 * math.pi * k / around, rim[k % around] * t
        return frame @ Vector((math.sin(b) * math.cos(a) * radii[0] * far, math.sin(b) * math.sin(a) * radii[1] * far, math.cos(b) * radii[2] * far))

    verts = [at(0, 0, 1.06)]
    for j in range(1, down + 1):
        verts.extend(at(k, j / down, 1.04 + r.uniform(-0.01, 0.09)) for k in range(around))
    verts.extend(at(k, 1.03, 0.98) for k in range(around))
    faces = [(0, 1 + k, 1 + (k + 1) % around) for k in range(around)]
    for j in range(down):
        for k in range(around):
            a, b = 1 + j * around + k, 1 + j * around + (k + 1) % around
            faces.extend(((a, a + around, b + around), (a, b + around, b)))
    dark = [r.random() < 0.3 for _ in faces]
    raw(w, "moss", verts, [f for f, d in zip(faces, dark) if not d])
    raw(w, "shade", verts, [f for f, d in zip(faces, dark) if d])
    size = math.sqrt(radii[0] * radii[1]) * reach
    tufts(w, [at(r.randrange(around), math.sqrt(r.random()), 1.05) for _ in range(int(size * 1.8))])
    for k in r.sample(range(around), vines):
        vine(w, at(k, 1.0, 1.05), r.uniform(10, 30))


def stem(w, points, sides=6):
    """A tapered trunk through points of (x, y, z, radius) in the landmark."""
    out, faces = [], []
    path = [Vector(p[:3]) for p in points]
    for i, (p, (*_, r)) in enumerate(zip(path, points)):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = d.orthogonal().normalized()
        for k in range(sides):
            a = 2 * math.pi * k / sides
            out.append(p + (side * math.cos(a) + d.cross(side) * math.sin(a)) * r * w.random.uniform(0.85, 1.15))
    for i in range(len(path) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    raw(w, "wood", out, faces)


def bush(w, at, wide):
    """A dense clump of leaves."""
    r = w.random
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    bm.verts.ensure_lookup_table()
    verts = [Vector(at) + Vector((v.co.x, v.co.y, v.co.z * 0.6)) * wide * r.uniform(0.6, 0.85) for v in bm.verts]
    raw(w, "shade", verts, [[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    for kind, count in (("moss", int(wide * 6)), ("grass", int(wide * 3))):
        verts, faces = [], []
        for _ in range(count):
            a, up = r.uniform(0, 6.3), r.uniform(-0.4, 1.0) if kind == "moss" else r.uniform(0.35, 1.0)
            flat = math.sqrt(1 - up * up)
            way = Vector((math.cos(a) * flat, math.sin(a) * flat, up))
            p = Vector(at) + Vector((way.x, way.y, way.z * 0.62)) * wide * r.uniform(0.72, 0.98)
            u = way.orthogonal().normalized()
            v = way.cross(u)
            long = r.uniform(2.4, 4.2)
            m = len(verts)
            verts.extend((p - u * long * 0.4, p + way * long * 0.5 + v * long, p + u * long * 0.4, p - v * long * 0.4))
            faces.extend(((m, m + 1, m + 2), (m + 2, m + 1, m), (m, m + 2, m + 3), (m + 3, m + 2, m)))
        raw(w, kind, verts, faces)


def tree(w, at, high, lean=(0.0, 0.0)):
    r = w.random
    at = Vector(at)
    top = at + Vector((lean[0] * high, lean[1] * high, high * 0.66))
    mid = at.lerp(top, 0.5) + Vector((r.uniform(-2, 2), r.uniform(-2, 2), 0))
    stem(w, [(*(at - Z * 3), high * 0.1), (*mid, high * 0.055), (*top, high * 0.02)])
    bush(w, top + Z * high * 0.12, high * 0.3)
    for k in range(3):
        a = k * 2.2 + r.uniform(0, 1)
        end = top + Vector((math.cos(a) * high * 0.34, math.sin(a) * high * 0.34, -high * r.uniform(0.02, 0.2)))
        stem(w, [(*mid, high * 0.03), (*end, high * 0.012)], 4)
        bush(w, end, high * 0.19)


def nest(w, at, wide):
    """A stork's nest of branches with its eggs."""
    r = w.random
    at = Vector(at)
    ring = lambda a, far, z: at + Vector((math.cos(a) * far, math.sin(a) * far, z))
    for i in range(70):
        a = r.uniform(0, 6.3)
        p = ring(a, wide * r.uniform(0.6, 1.0), r.uniform(0, wide * 0.3))
        q = ring(a + r.uniform(0.6, 1.5), wide * r.uniform(0.6, 1.2), r.uniform(0, wide * 0.42))
        w.rod("red", p, q, 0.7)
    for k in range(3):
        w.tube("bone", "calm", [(0.2, 0), (1.5, 1.0), (1.3, 2.4), (0.2, 3.4)], move(*ring(k * 2.1, wide * 0.3, 0.6)), 1, 6)


def birds(w, middle, far, count):
    r = w.random
    verts, faces = [], []
    for _ in range(count):
        p = Vector(middle) + Vector((r.uniform(-far, far), r.uniform(-far, far), r.uniform(-far, far) * 0.35))
        a = r.uniform(0, 6.3)
        u = Vector((math.cos(a), math.sin(a), 0))
        v = Vector((-u.y, u.x, 0))
        lift = r.uniform(0.6, 2.2)
        for side in (-1, 1):
            m = len(verts)
            verts.extend((p + u * 1.6, p - u * 1.2, p + v * side * 4.6 - u * 1.4 + Z * lift))
            faces.extend(((m, m + 1, m + 2), (m + 2, m + 1, m)))
    raw(w, "pale", verts, faces)


# --- its weathered stone ------------------------------------------------------------------------------------------------------


def masonry(w, frame, rings, block=22.0, depth=2.4, ends=True):
    """A round body of fitted stones: a profile of (radius, height) around the frame's Z, cut into courses and blocks with
    deep seams. Each stone stands out a little more or less and has its own tone, and a few have fallen out."""
    r = w.random
    split = [rings[0]]
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        n = max(1, round(math.hypot(r1 - r0, z1 - z0) / (block * 1.1)))
        split += [(r0 + (r1 - r0) * i / n, z0 + (z1 - z0) * i / n) for i in range(1, n + 1)]
    at = lambda a, far, z: frame @ Vector((math.cos(a) * far, math.sin(a) * far, z))
    made = {kind: ([], []) for kind in ("granite", "worn", "pale", "lichen", "seam")}

    def quad(kind, a, b, c, d):
        verts, faces = made[kind]
        m = len(verts)
        verts.extend((a, b, c, d))
        faces.extend(((m, m + 1, m + 2), (m, m + 2, m + 3)))

    for j, ((r0, z0), (r1, z1)) in enumerate(zip(split, split[1:])):
        count = max(6, round(math.pi * (r0 + r1) / block))
        step = 2 * math.pi / count
        for i in range(count):
            a0, a1 = (i + 0.5 * (j % 2)) * step, (i + 1 + 0.5 * (j % 2)) * step
            mid = (a0 + a1) / 2
            for u, v in ((a0, mid), (mid, a1)):  # what shows in the seams
                quad("seam", at(u, r0 - depth, z0), at(v, r0 - depth, z0), at(v, r1 - depth, z1), at(u, r1 - depth, z1))
            if r.random() < 0.035:
                continue
            # Lichen grows where the rain stays: on what faces up.
            up = (at(mid, 1, 0) - at(mid, 0, 0)).normalized().z + (z1 - z0 < 0.5 * abs(r1 - r0))
            kind = "lichen" if r.random() < max(0.05, up * 0.7) else r.choices(("granite", "worn", "pale"), (12, 1, 6))[0]
            out = r.uniform(-0.6, 1.0)
            gap = 0.5 / max(r0, r1, 8)
            high = math.hypot(r1 - r0, z1 - z0)
            t = min(0.2, 0.9 / max(high, 1))
            low, top = (r0 + (r1 - r0) * t, z0 + (z1 - z0) * t), (r1 + (r0 - r1) * t, z1 + (z0 - z1) * t)
            angles = (a0 + gap, mid, a1 - gap)
            for u, v in zip(angles, angles[1:]):
                quad(kind, at(u, low[0] + out, low[1]), at(v, low[0] + out, low[1]), at(v, top[0] + out, top[1]), at(u, top[0] + out, top[1]))
                quad(kind, at(u, r0 - depth, z0), at(v, r0 - depth, z0), at(v, low[0] + out, low[1]), at(u, low[0] + out, low[1]))
                quad(kind, at(u, top[0] + out, top[1]), at(v, top[0] + out, top[1]), at(v, r1 - depth, z1), at(u, r1 - depth, z1))
            for u, far, way in ((angles[0], a0, 1), (angles[2], a1, -1)):
                corners = [at(far, r0 - depth, z0), at(u, low[0] + out, low[1]), at(u, top[0] + out, top[1]), at(far, r1 - depth, z1)]
                quad(kind, *(corners if way > 0 else corners[::-1]))
    for (far, z), way in ((split[0], -1), (split[-1], 1)) if ends else ():
        spots = [at(2 * math.pi * k / 18, far - depth * 0.5, z) for k in range(18)]
        middle = at(0, 0, z + way * far * 0.06)
        for p, q in zip(spots, spots[1:] + spots[:1]):
            quad("seam" if way < 0 else "worn", *((middle, p, q, middle) if way > 0 else (middle, q, p, middle)))
    for kind, (verts, faces) in made.items():
        raw(w, kind, verts, faces)


# --- the giant --------------------------------------------------------------------------------------------------------------


def dome(w, paint, frame, radius, high, steps=5):
    """A round cap on a frame: a helmet or a shoulder. Its paint may be "granite"."""
    angles = [1.3 * i / steps for i in range(steps + 1)]
    rings = [(radius * math.cos(a), high * math.sin(a) / math.sin(1.3)) for a in angles]
    if paint == "granite":
        masonry(w, frame, rings)
    else:
        w.tube(paint, "shell", rings, frame, 8, 3, caps="shell")
    w.tube("old_ochre", "steel", [(radius * 0.2, high * 0.98), (radius * 0.14, high * 1.08), (radius * 0.03, high * 1.11)], frame, 3, 4, caps="steel")


def band(w, paint, frame, radius, z, wide=7.0, rivets=16):
    """A bronze hoop with its rivets."""
    w.tube(paint, "plain", [(radius, z - wide / 2), (radius + 3.2, z - wide * 0.3), (radius + 3.2, z + wide * 0.3), (radius, z + wide / 2)], frame, 10, 3)
    for k in range(rivets):
        a = 2 * math.pi * k / rivets
        here = frame @ move(math.cos(a) * (radius + 3), math.sin(a) * (radius + 3), z) @ turn(math.degrees(a)) @ turn(90, "Y")
        w.tube("slate", "steel", [(2.1, 0), (1.5, 1.2), (0.3, 1.6)], here, 1, 6)


def disc(w, paint, frame, rings, kind="calm", faces=3):
    """A round boss that faces +Z of its frame, as rings of (radius, height)."""
    w.tube(paint, kind, rings, frame, 8, faces)


def cables(w, p, way, count, long):
    """Torn cables and struts that hang out of a break."""
    r = w.random
    for i in range(count):
        a = p + Vector((r.uniform(-14, 14), r.uniform(-14, 14), r.uniform(-16, 14)))
        b = a + way * r.uniform(0.3, 0.6) * long + Vector((r.uniform(-6, 6), r.uniform(-6, 6), r.uniform(-12, 2)))
        c = b + way * r.uniform(0, 0.2) * long - Z * r.uniform(0.3, 0.7) * long
        paint = ("slate", "seam", "old_ochre")[i % 3]
        w.bar(paint, "steel", a, b, 2.6)
        w.bar(paint, "rust", b, c, 1.7)


def body(w):
    # Hips, and the skirt of bronze plates in front of them.
    hips = SEAT @ move(-8, 0, 8)
    masonry(w, hips, [(46, -6), (62, 10), (62, 40), (50, 56)])
    band(w, "rusted", hips, 62, 38, 9)
    w.block((100, 112, 62), hips @ move(0, 0, 28))
    for k, a in enumerate((-66, -33, 0, 33, 66)):
        here = hips @ turn(a) @ move(66, 0, 18) @ turn(-24, "Y")
        w.box(("old_ochre", "old_sage")[k % 2], "armor", (6, 30, 40), here, (1, 0.62), cut=1.6, sides="plain")
        w.tube("slate", "steel", [(3, 0), (2, 1.8), (0.4, 2.4)], here @ move(3, 0, 10) @ turn(90, "Y"), 1, 6)


def torso(w):
    frame = SEAT @ move(-8, 0, 56) @ turn(-11, "Y")
    w.tube("slate", "machine", [(46, -8), (46, 10)], frame, 8, 4)
    rings = [(48, 6), (62, 24), (70, 52), (70, 80), (60, 102), (42, 116), (22, 124)]
    masonry(w, frame, rings, 24)
    band(w, "rusted", frame, 62, 24, 9)
    band(w, "old_sage", frame, 70, 58, 6, 24)
    band(w, "old_ochre", frame, 59, 103, 10)
    w.block((108, 122, 70), frame @ move(0, 0, 42))
    w.block((92, 100, 46), frame @ move(0, 0, 98))
    # Its breastplate of bronze, with slits that once let out its heat.
    chest = frame @ move(68, 0, 68) @ turn(-4, "Y")
    w.box("old_ochre", "shell", (10, 54, 54), chest, (0.9, 1.25), cut=3.0)
    w.box("old_sage", "calm", (6, 36, 38), chest @ move(4.5, 0, -1), (0.9, 1.2), cut=2.0)
    for k in range(4):
        w.box("slate", "steel", (4, 14 + k * 4, 3.6), chest @ move(7, 0, -13 + k * 8), cut=0.8)
    for y, z in ((-28, 22), (28, 22), (-23, -21), (23, -21), (0, 22)):
        disc(w, "slate", chest @ move(5.5, y, z) @ turn(90, "Y"), [(3.0, 0), (2.2, 1.8), (0.4, 2.2)], "steel", 2)
    # Its back is one broad plate with vents.
    for y in (-24, 24):
        w.box("old_sage", "armor", (10, 36, 62), frame @ move(-70, y, 62), (0.9, 0.8), cut=2.0, sides="plain")
    return frame


def cap(w, kind, frame, radius, high):
    """A smooth lens among the stones, facing +Z of its frame."""
    around, down = 24, 4
    verts = [frame @ Vector((0, 0, high))]
    for j in range(1, down + 1):
        t = math.pi / 2 * j / down
        verts.extend(frame @ Vector((math.cos(a) * math.sin(t) * radius, math.sin(a) * math.sin(t) * radius, math.cos(t) * high)) for a in (2 * math.pi * k / around for k in range(around)))
    faces = [(0, 1 + k, 1 + (k + 1) % around) for k in range(around)]
    for j in range(down - 1):
        for k in range(around):
            a, b = 1 + j * around + k, 1 + j * around + (k + 1) % around
            faces.extend(((a, a + around, b + around), (a, b + around, b)))
    raw(w, kind, verts, faces)


def head(w, torso_):
    neck = torso_ @ move(2, 0, 120)
    w.tube("slate", "machine", [(27, -8), (23, 4), (23, 16), (28, 22)], neck, 6, 4)
    # Bowed a little: from the torso's lean back it nods forward, and tilts its eye down to the valley.
    # The head is large for the body, so the eye is seen from the lifts.
    h = neck @ move(8, 0, 68) @ turn(24, "Y") @ turn(-7, "X") @ Matrix.Scale(1.3, 4)
    masonry(w, h, [(30, -44), (44, -36), (49, -20), (49, 8)], 20, ends=False)
    dome(w, "granite", h @ move(0, 0, 8), 49, 42)
    band(w, "rusted", h, 49, 9, 9, 20)
    band(w, "old_sage", h, 43, -37, 6, 12)
    w.block((86, 92, 90), h)
    # The round face, calm: a pale plate in a bronze ring, and the one dark eye under a heavy lid.
    face = h @ move(42, 0, -8) @ turn(90, "Y")
    disc(w, "slate", face, [(37, -4), (37, 8), (34, 10)], "machine")
    disc(w, "old_ochre", face, [(37, 8), (36, 15), (31, 16), (30, 12)], "plain", 4)
    disc(w, "old_bone", face, [(30, 12), (27, 13.6)], faces=4)
    disc(w, "rusted", face, [(27, 13.6), (22, 15.4), (16.5, 15.7)], faces=4)
    disc(w, "slate", face, [(17, 15), (16, 19), (13.5, 19.5), (13, 16)], "machine", 3)
    cap(w, "seam", face @ move(0, 0, 14.5), 24.0, 2.6)  # the dark iris around the lens of its eye
    cap(w, "eye", face @ move(0, 0, 16), 17.0, 7.5)
    cap(w, "glint", face @ move(-6, -6, 22.4), 2.2, 1.1)
    # The lid lies over the upper part of the eye. In the face's frame -x is up.
    for k, a in enumerate((-62, -31, 0, 31, 62)):
        at = face @ turn(180 + a) @ move(17.5, 0, 20)
        w.box("old_ochre", "plain", (7 - abs(k - 2) * 0.6, 11.5, 5), at, (0.85, 0.85), cut=1.0)
    w.box("old_ochre", "plain", (5, 20, 6), face @ move(-10.5, 0, 22), (0.8, 0.9), cut=1.2)
    for a in (-24, 24):  # tear lines run down the face plate
        w.box("slate", "steel", (13, 2.2, 1.6), face @ turn(a) @ move(23.5, 0, 14.8), cut=0.4)
    for side in (-1, 1):  # ears: round drums with a long lobe, as old statues have
        ear = h @ move(-2, side * 48, -6) @ turn(-90 * side, "X")
        disc(w, "old_ochre", ear, [(18, -2), (18, 7), (13, 10), (6, 10)], "plain")
        cap(w, "worn", ear @ move(0, 0, 10.5), 8.0, 3.5)
        w.box("old_ochre", "armor", (11, 7, 28), h @ move(-2, side * 51, -30), (1.35, 1), cut=1.4, sides="plain")
    w.box("old_ochre", "plain", (58, 9, 7), h @ move(-4, 0, 49.5), (0.7, 0.8), cut=1.6)
    halo(w, h)
    return h


def halo(w, h):
    """The broken wheel of bronze that stands behind its head, and makes its outline."""
    ring = h @ move(-40, 0, 14)
    radius, n = 92, 30
    at = lambda i: ring @ Vector((0, math.cos(2 * math.pi * i / n) * radius, math.sin(2 * math.pi * i / n) * radius))
    gone = (3, 4, 5)
    for i in range(n):
        if i in gone or i in (19, 20, 21, 22, 23, 24):  # the neck and the crag take the lower part
            continue
        p, q = at(i), at(i + 1)
        w.bar("rusted", "plain", p, q.lerp(p, -0.04), 18, 14, cut=2.2)
        w.bar("old_sage", "steel", ring @ Vector((0, math.cos(2 * math.pi * (i + 0.5) / n) * 66, math.sin(2 * math.pi * (i + 0.5) / n) * 68)), ring @ Vector((0, math.cos(2 * math.pi * (i + 1.5) / n) * 66, math.sin(2 * math.pi * (i + 1.5) / n) * 68)), 3)
        w.box("old_bone", "calm", (15, 8, 8), Matrix.Translation(p) @ h.to_quaternion().to_matrix().to_4x4() @ turn(math.degrees(2 * math.pi * i / n), "X"), cut=1.0)
    for i in (0, 5, 10, 13, 17, 26):
        w.bar("slate", "steel", ring @ Vector((0, 0, 0)), at(i), 6.5)
        a = 2 * math.pi * i / n
        here = Matrix.Translation(at(i)) @ h.to_quaternion().to_matrix().to_4x4() @ turn(math.degrees(a) - 90, "X")
        w.box("old_ochre", "armor", (7, 10, 15), here @ move(0, 0, 8), (0.6, 0.3), cut=1.0)
    # One lamp still burns on the back of its head, so the giant is found from behind, where nobody sees its eye.
    lamp = h @ move(-49, 0, -4) @ turn(-90, "Y")
    disc(w, "old_ochre", lamp, [(27, -4), (26, 4), (21, 6), (19, 2)], "plain", 4)
    cap(w, "glint", lamp @ move(0, 0, 3), 9.0, 3.0)
    for i in (gone[0], gone[-1] + 1):  # its torn ends
        p = at(i)
        for _ in range(3):
            w.bar("slate", "rust", p, p + Vector((w.random.uniform(-9, 9), w.random.uniform(-9, 9), w.random.uniform(-11, 7))), 2.4)


def shoulder(w, frame, side):
    """A round pauldron with two plates under it, in the landmark."""
    s = frame @ move(2, side * 76, 88) @ turn(-side * 16, "X")
    w.tube("slate", "machine", [(26, -20), (30, 0)], s, 6, 4)
    dome(w, "granite", s, 40, 32)
    band(w, "rusted", s, 39, 1, 8, 14)
    w.tube("old_sage", "armor", [(34, -20), (39, -5)], s, 8, 3)
    return s


def ball(w, frame, radius):
    """A round knuckle."""
    w.tube("slate", "machine", [(radius * math.cos(a), radius * math.sin(a)) for a in (-1.45, -0.9, -0.3, 0.3, 0.9, 1.45)], frame, 7, 3, caps="steel")


def long_limb(w, p, q, wide, narrow=1.0):
    """A piece of an arm or a leg from p to q: a ball joint, a swelling sleeve of stone and two bronze cuffs."""
    p, q = Vector(p), Vector(q)
    long = (q - p).length
    frame = along(p, q)
    ball(w, frame, wide * 0.42)
    w.tube("old_ochre", "steel", [(wide * 0.16, -wide * 0.52), (wide * 0.16, wide * 0.52)], frame @ turn(90, "X"), 4, 4, caps="steel")
    rings = [(0.34, 0.05), (0.5, 0.16), (0.55, 0.4), (0.46 * narrow, 0.68), (0.46 * narrow, 0.86), (0.34 * narrow, 0.95)]
    masonry(w, frame, [(wide * r, long * z) for r, z in rings], 20, 1.8)
    band(w, "rusted", frame, wide * 0.52, long * 0.2, long * 0.09, 10)
    band(w, "old_sage", frame, wide * 0.47 * narrow, long * 0.82, long * 0.11, 8)
    w.block((wide, wide, long * 0.92), frame @ move(0, 0, long / 2))


def palm(w, wrist, way, curl, size):
    """A hand at the end of an arm: its fingers go `way` and bend toward `curl`."""
    z = way.normalized()
    y = (z * curl.dot(z) - curl).normalized()
    turned = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    hand(w, "old_bone", Matrix.Translation(wrist) @ turned, size)


def arms(w, chest):
    left = chest @ Vector((2, 82, 88))
    elbow = SEAT @ Vector((26, 116, 92))
    wrist = SEAT @ Vector((82, 70, 123))
    long_limb(w, left, elbow, 40, 0.86)
    long_limb(w, elbow, wrist, 36, 1.2)
    # The hand lies over the knee: its fingers point down the shin.
    end = SEAT @ Vector((112, 62, 92))
    palm(w, wrist, end - wrist, -Z, 44)
    # The right arm is gone: a ring of bronze, and what hangs out of it.
    right = chest @ Vector((2, -86, 82))
    out = (chest.to_3x3() @ Vector((0.15, -1, -0.5))).normalized()
    stump = along(right, right + out)
    w.tube("old_ochre", "plain", [(20, 2), (23, 8), (18, 14)], stump, 7, 3)
    w.tube("slate", "machine", [(17, 0), (16, 11), (2, 9)], stump, 5, 4)
    cables(w, right + out * 14, out, 10, 40)
    # It lies beside the giant, its hand open.
    spots = [(-10, -128), (70, -148), (146, -128)]
    a, b, c = (SEAT @ Vector((x, y, low(w, x, y) + (20, 16, 13)[i])) for i, (x, y) in enumerate(spots))
    long_limb(w, a, b, 36, 0.86)
    long_limb(w, b, c, 33, 1.18)
    palm(w, c, c - b + Z * 4, Z, 38)
    cables(w, a, (a - b).normalized(), 7, 26)
    return b


def foot(w, frame):
    """A broad rounded foot. Its frame is at the ankle, x toward the toes."""
    frame = frame @ Matrix.Diagonal((1, 1.12, 0.74, 1))
    last = frame @ turn(90, "Y")
    masonry(w, last, [(12, -20), (21, -9), (23, 8), (21, 26), (17, 36)], 17, 1.8)
    band(w, "old_ochre", last, 22.5, 6, 8, 12)
    for k in (-1, 0, 1):  # three flat toes with a claw plate each
        toe = frame @ move(40 - abs(k) * 3, k * 14.5, -9)
        w.box("old_bone", "calm", (18, 12, 14), toe, (0.8, 0.75), shift=(-2, 0), cut=3.0)
        w.box("old_ochre", "plain", (12, 9, 7), toe @ move(6, 0, 4) @ turn(34, "Y"), (0.55, 0.6), cut=1.6)
    ball(w, frame @ move(-6, 0, 6), 17)
    w.block((62, 40, 36), frame @ move(14, 0, 0))


def legs(w):
    at = lambda x, y, z: SEAT @ Vector((x, y, z))
    # One knee is drawn up, for the hand. The other leg lies out in the grass.
    hip, knee, ankle = at(2, 42, 36), at(90, 62, 88), at(122, 66, low(w, 122, 66) + 18)
    long_limb(w, hip, knee, 48, 0.9)
    long_limb(w, knee, ankle, 44, 0.95)
    foot(w, SEAT @ move(122, 66, low(w, 122, 66) + 16) @ turn(8))
    hip2, knee2, ankle2 = at(4, -44, 34), at(98, -66, low(w, 98, -66) + 30), at(178, -74, low(w, 178, -74) + 22)
    long_limb(w, hip2, knee2, 48, 0.9)
    long_limb(w, knee2, ankle2, 44, 0.95)
    # Its heel rests on the ground with the toes up.
    foot(w, SEAT @ move(188, -76, low(w, 188, -76) + 19) @ turn(-12) @ turn(-20, "Y"))
    s = move(*knee2) @ turn(222) @ turn(4, "Y") @ move(0, 0, 16)
    dome(w, "old_ochre", s, 28, 17, 4)
    return s


def crag(w):
    r = Rock((-240, -225, -45), (-30, 225, 262), 3.2, seed=41)
    # A broad wall of chalk behind its back, with a horn beyond each shoulder.
    r.limb([(-150, 0, -60, 90), (-138, 4, 50, 66), (-136, -6, 130, 46), (-146, -14, 196, 18)], 26, 1.6)
    r.limb([(-108, 138, -60, 66), (-116, 146, 50, 54), (-130, 138, 112, 38), (-142, 122, 158, 14)], 24)
    r.limb([(-118, -142, -60, 56), (-128, -150, 70, 34), (-138, -146, 140, 18), (-142, -140, 188, 6)], 20)
    r.limb([(-122, 80, -40, 40), (-140, 84, 90, 30), (-146, 88, 140, 10)], 24)
    r.limb([(-126, -86, -40, 40), (-142, -88, 80, 26), (-148, -90, 122, 8)], 24)
    r.warp(80, 11)
    r.joints(32, 10)
    r.layers((8, 22), 4.6, (0.08, 0.04))
    r.wear(((60, 7.0), (22, 3.0), (9, 1.2)))
    w.stone(r, "rock", 26000, 16.0, frame=SEAT)
    # Darker, mossy beds run through it and lie around its foot, as in the cliffs of the Burren
    # (https://en.wikipedia.org/wiki/Burren). The same mesh, parted by height.
    points, faces, *shades = w.stones["rock"].pop()
    x, y, z = points[faces].mean(1).T
    high = z + 5 * np.sin(x / 43) + 4 * np.sin(y / 29)
    bed = (high < -2) | ((high > 52) & (high < 68)) | ((high > 122) & (high < 132))
    for kind, some in (("rock", ~bed), ("bed", bed)):
        used, index = np.unique(faces[some], return_inverse=True)
        w.stones.setdefault(kind, []).append((points[used], index.reshape(-1, 3), *(v[used] for v in shades)))


def lump(w, kind, at, size):
    """A broken stone or a clod: a ball with its corners knocked off, squashed and turned."""
    r = w.random
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bm.verts.ensure_lookup_table()
    spin = Matrix.Rotation(r.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(r.uniform(-0.5, 0.5), 3, "X")
    verts = [
        Vector(at) + spin @ Vector((v.co.x * 1.3, v.co.y, v.co.z * 0.7)) * size * r.uniform(0.6, 1.15) for v in bm.verts
    ]
    raw(w, kind, verts, [[v.index for v in f.verts] for f in bm.faces])
    bm.free()


def torn_ground(w):
    """The bank of earth that the giant pushed up when it came down, broken in places, with clods and its fallen stones."""
    r = w.random
    middle = SEAT @ Vector((42, -8, 0))
    around = 90

    def at(k, far, up):
        a = 2 * math.pi * k / around
        x, y = middle.x + math.cos(a) * far, middle.y + math.sin(a) * far
        return Vector((x, y, w.ground_at(x, y) + up))

    rows = []
    for k in range(around):
        far = 182 + 14 * math.sin(k * 0.55) + r.uniform(-9, 9)
        high = max(0.0, 8 + 6 * math.sin(k * 0.31 + 1) + r.uniform(-4, 4))
        rows.append((at(k, far - 18, -2), at(k, far - 4, high), at(k, far + 5, high * 0.6), at(k, far + 22, -2), far, high))
    for k in range(around):
        p, q = rows[k], rows[(k + 1) % around]
        if k % 17 in (0, 1, 2):  # where it is broken
            continue
        verts = [*p[:4], *q[:4]]
        faces = [f for i in range(3) for f in ((i, i + 1, i + 5), (i, i + 5, i + 4))]
        a = verts[faces[0][0]], verts[faces[0][1]], verts[faces[0][2]]
        if (a[1] - a[0]).cross(a[2] - a[0]).z < 0:
            faces = [f[::-1] for f in faces]
        raw(w, "earth", verts, faces)
        if k % 2 == 0:
            lump(w, "earth", at(k, p[4] + r.uniform(-12, 26), 1), r.uniform(3, 7))
    for i in range(46):  # stones that broke off it
        k, far = r.uniform(0, around), r.uniform(125, 225)
        big = r.uniform(3, 6) if i > 8 else r.uniform(9, 15)
        lump(w, ("granite", "worn", "granite", "lichen")[i % 4], at(k, far, big * 0.25), big)
    for k in (8, 31, 58, 77):  # and pieces of its wheel
        p = at(k, 160 + r.uniform(-20, 40), 3)
        frame = Matrix.Translation(p) @ turn(r.uniform(0, 180)) @ turn(r.uniform(-14, 14), "X") @ turn(r.uniform(-12, 12), "Y")
        w.box("old_ochre", "plain", (44, 13, 9), frame, cut=1.6)
        w.box("old_bone", "calm", (9, 17, 12), frame @ move(14, 0, 1), cut=1.0)


def giant(w):
    base, span, coarse = w.base, w.span, w.coarse
    w.base, w.span, w.coarse = Matrix(), 34, 1.6
    body(w)
    chest = torso(w)
    h = head(w, chest)
    left, right = shoulder(w, chest, 1), shoulder(w, chest, -1)
    fallen = arms(w, chest)
    knee = legs(w)
    # Grass and moss where the rain stays: on the head, the shoulders, the knees, the lap and the fallen arm.
    moss(w, h @ move(-6, 6, 9), (49, 49, 43), 0.84, 6, 1.0)
    moss(w, left, (41, 41, 33), 1.12, 7, 2.0)
    moss(w, right, (41, 41, 33), 0.95, 6, 4.0)
    moss(w, knee @ move(-4, 3, 0), (27, 27, 18), 0.9, 3, 3.0)
    moss(w, SEAT @ move(42, 0, 48), (36, 62, 18), 1.3, 5, 5.0)
    moss(w, move(*fallen) @ turn(222) @ move(-8, 0, 8), (38, 24, 14), 1.1, 2, 6.0)
    for k, (x, y) in enumerate(((132, 46), (200, -92), (60, -140), (-40, -138), (30, 92))):
        p = SEAT @ Vector((x, y, low(w, x, y)))
        moss(w, move(*p), (20 + k % 3 * 6, 17, 5), 1.3, 0, k * 1.7)
    # A tree took root on its shoulder, smaller ones on the other one and in its lap.
    tree(w, left @ Vector((-6, 10, 29)), 58, (-0.08, 0.14))
    tree(w, left @ Vector((12, -14, 28)), 30, (0.2, 0.02))
    tree(w, right @ Vector((-8, -8, 30)), 30, (-0.1, -0.22))
    tree(w, SEAT @ Vector((34, -36, 60)), 24, (0.12, -0.2))
    for x, y, z, wide in ((40, 20, 68, 10), (54, -8, 66, 8), (26, 44, 62, 9)):
        bush(w, SEAT @ Vector((x, y, z)), wide)
    # Long years: more moss on its chest, thighs and arms.
    moss(w, chest @ move(40, 30, 96), (30, 30, 18), 1.2, 3, 7.0)
    moss(w, chest @ move(-20, -30, 112), (46, 40, 18), 1.1, 3, 8.0)
    moss(w, SEAT @ move(66, 54, 74), (30, 16, 14), 1.2, 2, 9.0)
    moss(w, SEAT @ move(52, -56, 58), (34, 17, 14), 1.2, 0, 10.0)
    # Moss at the foot of the crag, where its water runs down.
    for k, (x, y) in enumerate(((-196, -96), (-206, 4), (-188, 108), (-128, 168), (-120, -170), (-66, 140))):
        p = SEAT @ Vector((x, y, low(w, x, y)))
        moss(w, move(*p), (26 + k % 3 * 8, 22 + k % 2 * 6, 11), 1.35, 0, k * 2.3)
    torn_ground(w)
    nest(w, h @ Vector((8, -12, 53)), 12)
    nest(w, right @ Vector((12, 10, 31)), 9)
    birds(w, h @ Vector((20, 0, 60)), 80, 16)
    w.base, w.span, w.coarse = base, span, coarse


# --- the village, in meters ---------------------------------------------------------------------------------------------------


def cottage(w, x, y, turned, long=9, flat=False):
    """A shepherd's house of rough stone with a slate or tiled roof."""
    f = w.at(x, y, turned, long)
    roof = w.random.choice(("red", "slate", "slate", "sage"))
    if flat and w.random.random() < 0.6:
        w.put("ruin", f, "bone")
    elif flat:
        w.put("cottage", f @ FLAT, roof)
    else:
        w.put(w.random.choice(("cottage", "cottage", "house")), f, roof)


def fence(w, points, broken=()):
    """A sheep fence of posts and two rails along places in studs. Sections in `broken` lie flat."""
    n = 0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        count = max(1, round(math.hypot(x1 - x0, y1 - y0) / 7))
        for i in range(count):
            p = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in (i / count, (i + 1) / count)]
            a, b = (METER.inverted() @ Vector((x, y, w.ground_at(x, y))) for x, y in p)
            down = n in broken
            n += 1
            up = Z * (0.12 if down else 1.0)
            w.bar("red", "steel", a - Z * 0.3, a + up * 1.2 + Vector((0.8 if down else 0, 0, 0)), 0.18)
            for h in (0.6, 1.05):
                w.rod("red", a + up * h, b + up * h, 0.1)


def chapel_tower(w):
    tower = Matrix()
    w.box("bone", "concrete", (3.8, 3.8, 10), tower @ move(0, 0, 4.6), (0.92, 0.92), bare="b", cut=0.1)
    for z in (6.2, 9.6):
        w.box("bone", "calm", (4.1, 4.1, 0.3), tower @ move(0, 0, z), cut=0.08)
    for a in (0, 90, 180, 270):
        w.box("slate", "machine", (0.15, 1.1, 1.7), tower @ turn(a) @ move(1.8, 0, 7.9))
        disc(w, "ochre", tower @ turn(a) @ move(1.82, 0, 5.2) @ turn(90, "Y"), [(0.7, 0), (0.62, 0.16), (0.1, 0.2)])
    w.tube("slate", "calm", [(2.7, 9.7), (1.4, 11.6), (0.12, 14.0)], tower @ turn(45), 4, 1)
    w.rod("ochre", tower @ Vector((0, 0, 13.8)), tower @ Vector((0, 0, 15.2)), 0.14)
    w.rod("ochre", tower @ Vector((-0.45, 0, 14.6)), tower @ Vector((0.45, 0, 14.6)), 0.14)


def windmill(w):
    """A stone tower mill of 14 meters with four sails of lattice."""
    w.tube("bone", "calm", [(3.3, -0.5), (3.05, 1.2), (2.2, 9.0)], Matrix(), 8, 2)
    for z, r in ((1.2, 3.1), (8.9, 2.3)):
        w.tube("slate", "steel", [(r, z), (r + 0.18, z + 0.15), (r, z + 0.3)], Matrix(), 8, 2)
    w.tube("red", "calm", [(2.55, 9.2), (2.2, 10.2), (1.2, 11.2), (0.12, 11.7)], Matrix(), 8, 2)
    door(w, move(3.02, 0, 0), "red", 1.0, 2.0)
    for z, a in ((3.4, 40), (6.2, -35)):
        w.box("slate", "machine", (0.3, 0.8, 1.0), turn(a) @ move(2.95 - z * 0.09, 0, z))
    hub = Vector((3.0, 0, 9.6))
    w.bar("slate", "steel", Vector((1.6, 0, 9.6)), hub, 0.5)
    for k in range(4):
        a = math.radians(27 + 90 * k)
        way = Vector((0, math.cos(a), math.sin(a)))
        side = Vector((0, -math.sin(a), math.cos(a)))
        long = 5.6 if k != 2 else 2.6  # one sail broke off
        w.bar("red", "steel", hub, (hub + way * long), 0.22)
        for i in range(int(long / 0.8)):
            p = hub + way * (1.2 + i * 0.75)
            if (p - hub).length <= long:
                w.rod("red", p, (p + side * 1.35), 0.08)
        w.rod("red", (hub + way * 1.2 + side * 1.35), (hub + way * long + side * 1.35), 0.08)
        pts = [(hub + way * s + side * t) for s, t in ((1.3, 0.12), (long * 0.9, 0.12), (long * 0.9, 1.25), (1.3, 1.25))]
        w.face("bone", "calm", pts)
        w.face("bone", "calm", [pts[1], pts[0], pts[3], pts[2]])
    w.tube("ochre", "steel", [(0.45, 0), (0.45, 0.3), (0.15, 0.55)], move(*hub) @ turn(90, "Y"), 2, 4)


def observatory(w):
    """A small old observatory: a round stone house under a dome of 5 meters, with its telescope looking out of the slit."""
    w.tube("bone", "calm", [(3.0, -0.6), (2.8, 0.3), (2.7, 4.2)], Matrix(), 10, 2)
    w.tube("slate", "steel", [(2.95, 4.1), (3.0, 4.35), (2.6, 4.6)], Matrix(), 10, 2)
    rings = [(2.55 * math.cos(a), 4.5 + 2.55 * math.sin(a)) for a in (0, 0.35, 0.7, 1.05, 1.35)]
    w.tube("sage", "calm", rings + [(0.2, 7.1)], Matrix(), 12, 2, keep=lambda a, j: not (a < 0.3 or a > 6.0))
    for side in (-1, 1):
        rows = [Vector((2.62 * math.cos(a), side * 0.75, 4.5 + 2.62 * math.sin(a))) for a in (0, 0.35, 0.7, 1.05, 1.35, 1.57)]
        for p, q in zip(rows, rows[1:]):
            w.bar("ochre", "steel", p, q, 0.22)
    p, q = Vector((0, 0, 5.0)), Vector((3.6, 0, 7.4))
    w.pipe("ochre", "steel", p, q, 0.42, 1, 8)
    w.pipe("slate", "steel", p.lerp(q, 0.92), p.lerp(q, 1.04), 0.55, 1, 8)
    door(w, turn(-70) @ move(2.76, 0, 0), "red", 1.0, 2.1)
    for a in (25, 115, 160, 215):
        w.box("slate", "machine", (0.14, 0.7, 1.0), turn(a) @ move(2.75, 0, 2.4))
    w.box("bone", "steel", (3.4, 5, 0.3), move(0, -4.6, 0.1))
    round_rail(w, "ochre", 3.6, 0.0, Matrix(), 0.2, 4.0, 1.4)


def tractor(w):
    w.box("any", "calm", (2.2, 1.0, 0.8), move(0.6, 0, 1.15), (0.92, 0.9), cut=0.1)
    w.box("slate", "machine", (0.2, 0.9, 0.7), move(1.72, 0, 1.15))
    w.box("slate", "machine", (2.6, 0.7, 0.4), move(0, 0, 0.75))
    for x in (-1.25, 0.0):
        for y in (-0.62, 0.62):
            w.rod("slate", Vector((x, y, 1.3)), Vector((x, y, 2.6)), 0.1)
    w.box("any", "calm", (1.6, 1.5, 0.14), move(-0.62, 0, 2.66), (0.9, 0.9), cut=0.04)
    w.box("slate", "machine", (0.4, 0.5, 0.6), move(-0.7, 0, 1.4))
    w.rod("slate", Vector((1.1, 0.25, 1.5)), Vector((1.1, 0.25, 2.6)), 0.14)
    for y in (-0.85, 0.85):
        for x, r, wide in ((-0.85, 0.85, 0.42), (1.3, 0.48, 0.28)):
            wheel_ = move(x, y, r) @ turn(90, "X")
            w.tube("slate", "machine", [(r * 0.7, -wide / 2), (r, -wide / 3), (r, wide / 3), (r * 0.7, wide / 2)], wheel_, 3, 4)
            w.tube("ochre", "calm", [(r * 0.3, -wide * 0.62), (r * 0.62, -wide * 0.55)], wheel_, 1, 8, caps="steel")
            w.tube("ochre", "calm", [(r * 0.62, wide * 0.55), (r * 0.3, wide * 0.62)], wheel_, 1, 8, caps="steel")


def drystone(w):
    """Six meters of dry stone wall, a man's chest high: two courses of rough stones and a row of caps on edge."""
    r = Random(5)
    for z, high, deep in ((0.3, 0.62, 0.9), (0.84, 0.5, 0.72)):
        x = -3.0
        while x < 2.6:
            long = min(r.uniform(0.9, 1.6), 3.0 - x)
            frame = move(x + long / 2, r.uniform(-0.06, 0.06), z) @ turn(r.uniform(-5, 5))
            w.box("any", "calm", (long * 0.96, deep, high), frame, (0.84, 0.82), cut=0.14)
            x += long
    for k in range(9):
        frame = move(-2.7 + k * 0.675, 0, 1.25) @ turn(r.uniform(-12, 12), "Y")
        w.box("any", "calm", (0.42, 0.6, r.uniform(0.34, 0.54)), frame, (0.66, 0.72), cut=0.1)


def bale(w):
    """A round bale of hay."""
    lie = move(0, 0, 0.7) @ turn(90, "X")
    w.tube("ochre", "old", [(0.55, -0.62), (0.75, -0.5), (0.75, 0.5), (0.55, 0.62)], lie, 3, 3, caps="old")
    w.tube("red", "steel", [(0.77, -0.2), (0.77, -0.12)], lie, 3, 3)


own(windmill, observatory, tractor, bale, drystone, falls=(chapel_tower,))


def bales(w, x, y, count):
    r = w.random
    for i in range(count):
        px, py = x + r.uniform(-13, 13), y + r.uniform(-13, 13)
        w.put("bale", w.at(px, py, r.uniform(0, 180), 2), "ochre")


def village(w):
    # West of its feet: the chapel and the street of the shepherds, which the mech walked down.
    church = w.at(-214, 14, 24, 14)
    w.put("house", church, "slate")
    w.put("chapel_tower", church @ move(-7.2), "slate")
    for x, y, t, long, flat in (
        (-242, -26, 72, 9, False), (-236, -64, 66, 8, False), (-224, -98, 58, 10, True), (-205, -130, 52, 9, False),
        (-196, -56, 250, 8, True), (-184, -88, 238, 9, True), (-176, -16, 262, 8, False), (-166, -140, 232, 8, False),
        (-262, -100, 60, 8, False), (-184, -176, 40, 9, True), (-142, -176, 30, 8, False), (-112, -204, 205, 9, False),
    ):
        cottage(w, x, y, t, long, flat)
    fence(w, ((-266, -40), (-258, -120), (-214, -168), (-170, -204), (-108, -232)), broken=(14, 15, 16, 24))
    fence(w, ((-196, 48), (-250, 30), (-266, -12)))
    # South-east: the observatory, its mast and a farm.
    w.put("observatory", w.at(92, -228, 248, 8), "sage")
    w.put("mast", w.at(138, -214, 0, 2), "red")
    cottage(w, 62, -248, 14, 9)
    cottage(w, 138, -170, 100, 10, True)
    cottage(w, 170, -130, 84, 8)
    cottage(w, 120, -256, 190, 8, True)
    fence(w, ((40, -262), (110, -280), (178, -216), (196, -120)), broken=(6, 7, 8))
    # South, right at its feet: more houses with their sheep pens, half of them trodden.
    for x, y, t, long, flat in (
        (-96, -232, 20, 9, False), (-108, -190, 64, 8, True), (-6, -212, -12, 9, False), (-50, -218, 8, 8, True), (26, -196, 34, 8, False),
        (-64, -166, -30, 8, True),
    ):
        cottage(w, x, y, t, long, flat)
    fence(w, ((-92, -250), (-58, -236), (-16, -238), (22, -222)), broken=(4, 5, 6))
    fence(w, ((-34, -188), (-4, -176), (6, -150)), broken=(3,))
    w.put("tractor", w.at(-30, -244, 200, 3), "red")
    bales(w, -74, -212, 8)
    crates(w, w.at(6, -226, 30, 3), 7, 4)
    w.tracks([(-120, -150, 0), (-50, -200, 0), (10, -256, 0)], 30, 11)
    # North-west: the windmill and the barns.
    w.put("windmill", w.at(-170, 170, 225, 7), "red")
    cottage(w, -212, 128, 30, 12)
    cottage(w, -128, 204, -25, 11, True)
    cottage(w, -214, 176, 115, 8)
    fence(w, ((-240, 108), (-236, 196), (-166, 230), (-108, 232)), broken=(9, 10))
    for x, y, t, paint, pressed in ((-150, -118, 40, "red", False), (-226, -140, 115, "teal", True), (104, -190, 160, "red", True), (-150, 150, 250, "teal", False)):
        w.put("tractor", w.at(x, y, t, 3) @ (FLAT if pressed else Matrix()), paint)
    for x, y, t in ((-160, -196, 20), (-250, 54, 100), (150, -240, 160)):
        w.put("dumper", w.at(x, y, t, 5), "ochre")
    for x, y, count in ((-128, -150, 9), (-232, 112, 8), (178, -178, 7), (44, -218, 6)):
        bales(w, x, y, count)
    for x, y in ((-194, -44), (-178, -118), (-216, 40), (100, -204), (-188, 148)):
        crates(w, w.at(x, y, w.random.uniform(0, 90), 3), 6, 4)
    w.tracks([(-300, 60, 0), (-214, -48, 0), (-190, -120, 0), (-150, -212, 0), (-90, -280, 0)], 30, 11)
    w.tracks([(230, -80, 0), (128, -180, 0), (40, -240, 0), (-30, -250, 0)], 34, 11)
    w.tracks([(-280, 130, 0), (-180, 122, 0), (-108, 196, 0)], 34, 11)


# --- the ruin of the observatory around it -----------------------------------------------------------------------------------

# The way up the hill (TRACK_UP in open_ground.py): nothing is laid across it.
WAY_UP = ((880, 38), (855, 52), (860, 68), (870, 84), (800, 86), (650, 94), (535, 100), (545, 116), (565, 132), (590, 150), (390, 150), (270, 150), (160, 162), (70, 185))


def off_way(x, y):
    pts = [Vector((far * math.cos(math.radians(a)), far * math.sin(math.radians(a)), 0)) for far, a in WAY_UP]
    p = Vector((x, y, 0))
    near = 1e9
    for a, b in zip(pts, pts[1:]):
        t = max(0.0, min(1.0, (p - a).dot(b - a) / (b - a).length_squared))
        near = min(near, (p - a - (b - a) * t).length)
    return near


def cut_stone(w, kind, frame, size, jitter=0.12):
    """A dressed stone that has lost its edges: six corners, none square, and a chamfer around its top."""
    r = w.random
    x, y, z = (v / 2 for v in size)
    foot = ((-1, -0.7), (0, -1), (1, -0.75), (1, 0.7), (0, 1), (-1, 0.75))
    verts = []
    for high, inset in ((-z, 1.0), (z * 0.55, 1.0), (z, 0.82)):
        for u, v in foot:
            verts.append(frame @ Vector((u * x * inset * (1 + r.uniform(-jitter, jitter)), v * y * inset * (1 + r.uniform(-jitter, jitter)), high * (1 + r.uniform(-jitter, jitter)))))
    faces = []
    for low_ in (0, 6):
        for k in range(6):
            a, b = low_ + k, low_ + (k + 1) % 6
            faces += [(a, b, b + 6), (a, b + 6, a + 6)]
    faces += [(12, 12 + k, 13 + k) for k in range(1, 5)]
    raw(w, kind, verts, faces)


def ground(w, x, y):
    return Vector((x, y, w.ground_at(x, y)))


def terraces(w):
    """Old retaining walls of dry stone along the slopes, as under the fields of Machu Picchu
    (https://en.wikipedia.org/wiki/Machu_Picchu): three broken rings, low enough to step over."""
    r = w.random
    for far, arcs in ((300, ((15, 70), (150, 215), (255, 330))), (420, ((-25, 40), (100, 140), (185, 262), (290, 325))), (545, ((5, 62), (122, 190), (215, 250), (300, 350)))):
        for start, end in arcs:
            a = math.radians(start)
            while a < math.radians(end):
                long = r.uniform(12, 19)
                wobble = far + 14 * math.sin(a * 7 + far)
                x, y = wobble * math.cos(a), wobble * math.sin(a)
                a += long / far
                if off_way(x, y) < 45 or r.random() < 0.1:
                    continue
                way = Vector((-math.sin(a), math.cos(a), 0))
                left, right = ground(w, *(Vector((x, y, 0)) - way * long / 2).xy), ground(w, *(Vector((x, y, 0)) + way * long / 2).xy)
                if abs(left.z - right.z) > 9:
                    continue
                middle = (left + right) / 2
                frame = Matrix.Translation(middle) @ (right - left).to_track_quat("X", "Z").to_matrix().to_4x4()
                high = r.uniform(8, 12)
                cut_stone(w, "bed", frame @ move(0, 0, high * 0.3), (long * 1.02, 10, high))
                if r.random() < 0.6:  # the cap stones that are still there
                    cut_stone(w, "granite", frame @ move(r.uniform(-2, 2), 0, high * 0.8 + 1) @ turn(r.uniform(-9, 9)), (long * r.uniform(0.6, 0.95), 9, 3))
                elif r.random() < 0.5:  # or lie below the wall
                    low_ = ground(w, x * 1.035 + r.uniform(-6, 6), y * 1.035 + r.uniform(-6, 6))
                    cut_stone(w, "granite", Matrix.Translation(low_ + Z) @ turn(r.uniform(0, 180)) @ turn(r.uniform(-20, 20), "X"), (10, 7, 3.6))


def steps(w):
    """Two broad stairs that once led up to the instruments, as the stairs of Jantar Mantar in Jaipur
    (https://en.wikipedia.org/wiki/Jantar_Mantar,_Jaipur), with treads missing and askew."""
    r = w.random
    for turned, start, end, wide in ((35, 235, 500, 46), (282, 230, 470, 38)):
        a = math.radians(turned)
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        far = start
        while far < end:
            far += 12
            if r.random() < 0.18 or off_way(*(out * far).xy) < 40:
                continue
            p = ground(w, *(out * far).xy)
            cut_stone(w, "granite", Matrix.Translation(p + Z * 0.6) @ turn(turned + 90 + r.uniform(-7, 7)), (wide * r.uniform(0.65, 1.0), 10.5, 3.2), 0.08)
            for s in (-1, 1):  # the cheek walls
                if r.random() < 0.7:
                    q = ground(w, *(out * far + side * s * (wide / 2 + 5)).xy)
                    cut_stone(w, "bed", Matrix.Translation(q + Z * 2) @ turn(turned + r.uniform(-6, 6)), (12.5, 6, r.uniform(6, 9)))


def fallen_ring(w):
    """Pieces of the great bronze ring that came down: curved beams with a flange at every joint, half sunk in the turf, as the
    brass quadrants of the old observatory in Beijing (https://en.wikipedia.org/wiki/Beijing_Ancient_Observatory)."""
    r = w.random
    for x, y, turned, radius, sweep in ((250, -150, 20, 90, 100), (-60, 355, 160, 110, 70), (330, 150, 250, 70, 130), (-335, -215, 75, 85, 80), (170, -395, 300, 60, 95)):
        pieces = int(sweep // 9)
        points = []
        for k in range(pieces + 1):
            a = math.radians(turned + sweep * k / pieces)
            points.append(ground(w, x + radius * (math.cos(a) - math.cos(math.radians(turned))), y + radius * (math.sin(a) - math.sin(math.radians(turned)))) + Z * 2.5)
        for k, (p, q) in enumerate(zip(points, points[1:])):
            frame = Matrix.Translation((p + q) / 2) @ (q - p).to_track_quat("X", "Z").to_matrix().to_4x4()
            cut_stone(w, "worn", frame, ((q - p).length * 1.04, 15, 8), 0.02)
            if k % 3 == 0:
                cut_stone(w, "worn", frame @ move(-(q - p).length / 2), (5, 19, 11), 0.03)


def old_rubble(w):
    """Fallen blocks that the grass has taken back."""
    r = w.random
    spots = []
    for _ in range(400):
        a, far = r.uniform(0, 6.28), r.uniform(230, 620)
        x, y = far * math.cos(a), far * math.sin(a)
        if off_way(x, y) > 40 and len(spots) < 28 and all(math.dist((x, y), s) > 70 for s in spots):
            spots.append((x, y))
    green = []
    for x, y in spots:
        for k in range(r.randint(3, 6)):
            p = ground(w, x + r.uniform(-14, 14), y + r.uniform(-14, 14))
            size = (r.uniform(7, 14), r.uniform(5, 9), r.uniform(3.5, 6.5))
            cut_stone(w, "granite", Matrix.Translation(p + Z) @ turn(r.uniform(0, 180)) @ turn(r.uniform(-25, 25), "X"), size)
        green += [ground(w, x + r.uniform(-17, 17), y + r.uniform(-17, 17)) for _ in range(4)]
    tufts(w, green, 6.0)


def landmark():
    w = Landmark("Watcher", "watch_hill", 41)
    crag(w)
    giant(w)
    village(w)
    terraces(w)
    steps(w)
    fallen_ring(w)
    old_rubble(w)
    return w
