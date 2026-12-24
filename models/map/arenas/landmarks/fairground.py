"""The Great Tree: one ancient tree over the crossing of the roads, with a crown like an umbrella in autumn leaves, and a fair
under it that a mech walked through. It follows the dragon blood trees of Socotra, whose branches fork again and again into a
flat, dense crown: https://en.wikipedia.org/wiki/Dracaena_cinnabari"""

import math

import bmesh
import numpy as np

from nature import Landmark, Rock
from small import *
from draw import METER, round_rail

KINDS = {
    "pale": dict(code="#9b7863", rough=0.85, grain=0.2),
    "bark": dict(code="#8d6754", rough=0.85, grain=0.22),
    "furrow": dict(code="#684639", rough=0.95, grain=0.2),
    "gold": dict(code="#ffbe26", rough=0.6, glow=0.22),
    "leaf": dict(code="#f57c14", rough=0.65, glow=0.14),
    "ember": dict(code="#c9431c", rough=0.75, glow=0.08),
    "bulb": dict(code="#ffe28a", rough=0.3, glow=3.0),
}

# --- the tree, in studs ---------------------------------------------------------------------------------------------------

STRANDS = [(math.radians(a), thick) for a, thick in ((6, 23), (58, 20), (112, 22), (160, 24), (212, 21), (258, 19), (312, 23))]
TWIST = 1.25  # how far the trunk turns up to its fork


def round_(a, far, z):
    return (math.cos(a) * far, math.sin(a) * far, z)


def raw(w, kind, points, faces):
    """A mesh of my own among the stones, in one of the KINDS."""
    n = len(points)
    w.stones.setdefault(kind, []).append(
        (np.array(points, np.float32), np.array(faces), np.ones(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32))
    )


def branch(w, points, sides=7):
    """A tapered branch through points of (x, y, z, radius), with a ridged section."""
    out, faces, side = [], [], None
    path = [Vector(p[:3]) for p in points]
    for i, (p, (*_, r)) in enumerate(zip(path, points)):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = d.orthogonal().normalized() if side is None else (side - d * side.dot(d)).normalized()
        for k in range(sides):
            a = 2 * math.pi * k / sides + i * 0.35
            m = r * (1.12 if k % 2 else 0.9) * w.random.uniform(0.92, 1.08)
            out.append(p + (side * math.cos(a) + d.cross(side) * math.sin(a)) * m)
    for i in range(len(path) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    out.append(path[-1] + (path[-1] - path[-2]).normalized() * points[-1][3] * 2)
    last = (len(path) - 1) * sides
    faces += [(last + k, last + (k + 1) % sides, len(out) - 1) for k in range(sides)]
    raw(w, "bark", out, faces)


def trunk(w):
    """Seven stems wound around each other: below they run out as roots, above they part as the mighty limbs."""
    r = Rock((-215, -215, -48), (215, 215, 268), 2.6, seed=31)
    r.limb([(0, 0, -48, 36), (0, 0, 40, 25), (0, 0, 120, 18)], 8)
    for k, (a, thick) in enumerate(STRANDS):
        stem = [(far, z, t) for far, z, t in ((34, -48, 1.05), (27, 0, 1.0), (23, 45, 0.9), (23, 95, 0.88), (31, 135, 0.86))]
        pts = [(*round_(a + TWIST * max(z, 0) / 135, far, z), thick * t) for far, z, t in stem]
        top = a + TWIST
        reach, lift = (1.0, 1.1, 0.95, 1.05, 0.9, 1.12, 0.98)[k], (0, 8, -7, 5, -10, 3, -3)[k]
        pts += [
            (*round_(top + 0.12, 58 * reach, 172 + lift), thick * 0.74),
            (*round_(top + 0.06, 92 * reach, 212 + lift), thick * 0.6),
            (*round_(top + 0.16, 132 * reach, 240 + lift), thick * 0.42),
        ]
        r.limb(pts, 5)
    # Two roots arch high enough that a mech of 40 studs walks under them.
    for a, turned in ((math.radians(150), 0.2), (math.radians(312), -0.16)):
        foot = round_(a + turned, 138, 0)
        low = w.ground(foot[0], foot[1])
        pts = [
            (*round_(a - turned, 16, 96), 19),
            (*round_(a - turned * 0.5, 56, 92), 15),
            (*round_(a, 96, 76), 12),
            (*round_(a + turned * 0.6, 124, 45), 11),
            (*foot[:2], low + 6, 13),
            (*round_(a + turned * 1.4, 150, low - 18), 9),
        ]
        r.limb(pts, 9)
    # The others crawl over the ground and dive into it.
    for a, far, turned in ((12, 175, 0.3), (66, 135, -0.25), (108, 160, 0.2), (205, 182, -0.3), (248, 130, 0.34), (357, 120, -0.4)):
        a = math.radians(a)
        pts = [(*round_(a - turned, 20, 52), 20)]
        for t, high, thick in ((0.34, 20, 15), (0.55, 6, 11), (0.76, 8, 8.5), (1.0, -9, 5)):
            x, y, _ = round_(a + turned * math.sin(t * 5), far * t, 0)
            pts.append((x, y, w.ground(x, y) + high, thick))
        r.limb(pts, 10)
    r.warp(46, 6)
    smooth = r.d.copy()
    r.joints(19, 8.5)
    r.veins(34, 0.05, 6.0, 0.14)
    r.wear(((34, 2.6), (11, 1.1)))
    r.d = np.minimum(r.d, smooth + 4.5)  # the grooves never cut a root through
    w.stone(r, "bark", 24500, 14.0)
    # Deep in its folds the bark is dark, and its ridges are bleached in long upright streaks.
    v, f, dark, edge, crust = w.stones["bark"].pop()
    deep = dark[f].mean(1) < 0.84
    x, y, z = v[f].mean(1).T
    around = np.arctan2(y, x) - TWIST * np.clip(z, 0, 135) / 135
    streak = r.noise(around * 7.0, np.hypot(x, y) / 60, z / 90) > 0.56
    # Wood has no sharp edges, also not where one tone meets the next.
    across = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    normals = np.zeros_like(v)
    for k in range(3):
        np.add.at(normals, f[:, k], across)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    for kind, faces in (("bark", f[~deep & ~streak]), ("pale", f[~deep & streak]), ("furrow", f[deep])):
        w.stones.setdefault(kind, []).append((v, faces, dark, edge, crust, normals))


def icosphere():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    bm.verts.ensure_lookup_table()
    out = np.array([v.co for v in bm.verts], np.float32), np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return out


def clump(w, ball, at, wide, high, noise, top="gold", side="leaf"):
    """A cushion of leaves with a torn outline: a lumpy flat heart, and rosettes of pointed leaves all over it."""
    r = w.random
    unit, faces = ball
    c = Vector(at)
    off = np.array([r.uniform(0, 40) for _ in range(3)], np.float32)
    lumps = noise(*(unit * 1.9 + off).T)
    a = np.arctan2(unit[:, 1], unit[:, 0])
    ragged = 1 + 0.3 * np.sin(a * 3 + off[0]) * np.sin(a * 5 + off[1]) + (lumps - 0.5) * 0.9
    p = unit * ragged[:, None] * np.array((wide * 0.82, wide * 0.82, high * 0.8), np.float32)
    p[unit[:, 2] < 0, 2] *= 0.35
    p += np.array(c, np.float32)
    under = unit[faces].mean(1)[:, 2] < -0.1
    raw(w, "leaf", p, faces[under])
    raw(w, side, p, faces[~under])
    made = {}
    for n in range(int(wide * 1.42)):
        turn_, up = r.uniform(0, 2 * math.pi), r.uniform(-0.45, 1.0)
        flat = math.sqrt(1 - up * up)
        way = Vector((math.cos(turn_) * flat, math.sin(turn_) * flat, up))
        torn = 1 + 0.3 * math.sin(turn_ * 3 + off[0]) * math.sin(turn_ * 5 + off[1])
        root = c + Vector((way.x * wide * 0.74 * torn, way.y * wide * 0.74 * torn, way.z * high * 0.72))
        out = Vector((way.x, way.y, way.z * 1.6 + 0.25)).normalized()
        kind = top if up > 0.3 and r.random() < 0.85 else "gold" if r.random() < 0.3 else "ember" if up < 0.3 and r.random() < 0.16 else side
        verts, tris = made.setdefault(kind, ([], []))
        u = out.orthogonal().normalized()
        v = out.cross(u)
        for leaf in range(5):
            b = leaf * 1.2566 + n
            spread = u * math.cos(b) + v * math.sin(b)
            long = r.uniform(8, 14) * (1.25 if up < 0.25 else 1.0)
            tip = root + (out * 0.62 + spread * 0.85).normalized() * long
            across = out.cross(spread).normalized() * long * 0.2
            m = len(verts)
            verts.extend((root - across, root + across, root + out * long * 0.2 + spread * long * 0.3, tip))
            tris.extend(((m, m + 3, m + 2), (m + 2, m + 3, m + 1), (m, m + 1, m + 3)))
    for kind, (verts, tris) in made.items():
        raw(w, kind, verts, tris)


def crown(w):
    r = w.random
    ball = icosphere()
    noise = Rock((0, 0, 0), (1, 1, 1), 1.0, seed=5).noise
    tips = []
    # Rings of clumps, lower toward the rim: an umbrella. Where two are missing, the sky shows through.
    for count, far, z, wide, first in ((1, 0, 326, 50, 0), (6, 70, 322, 45, 0.3), (10, 128, 304, 39, 0.05), (16, 188, 276, 34, 0.2)):
        for k in range(count):
            a = first + 2 * math.pi * k / count + r.uniform(-0.09, 0.09)
            f = far * r.uniform(0.91, 1.1)
            tips.append((a, f, z + r.uniform(-10, 10) - (8 if k % 2 else 0) * (far > 0), wide * r.uniform(0.82, 1.14)))
    for a, far, z, wide in tips:
        x, y, _ = round_(a, far, 0)
        clump(w, ball, (x, y, z), wide, wide * 0.42, noise)
        # its branch, from the nearest of the mighty limbs
        k = min(range(len(STRANDS)), key=lambda k: abs(math.remainder(a - STRANDS[k][0] - TWIST - 0.1, 2 * math.pi)))
        top = STRANDS[k][0] + TWIST
        lift = (0, 8, -7, 5, -10, 3, -3)[k]
        if far < 100:
            start = (*round_(top + 0.12, 56, 170 + lift), 10)
        elif far < 160:
            start = (*round_(top + 0.07, 88, 208 + lift), 9)
        else:
            start = (*round_(top + 0.15, 122, 234 + lift), 8)
        end = Vector((x, y, z - wide * 0.12))
        a0 = Vector(start[:3])
        elbow = a0.lerp(end, 0.55) + Vector((r.uniform(-8, 8), r.uniform(-8, 8), -r.uniform(2, 12)))
        branch(w, [start, (*elbow, 6.0), (*end, 3.4)])
        for _ in range(3):  # it forks again under the leaves
            b = r.uniform(0, 2 * math.pi)
            fork = elbow.lerp(end, r.uniform(0.15, 0.6))
            twig = end + Vector((math.cos(b) * wide * 0.6, math.sin(b) * wide * 0.6, r.uniform(-2, 5)))
            branch(w, [(*fork, 3.6), (*fork.lerp(twig, 0.5) - Z * 4, 2.6), (*twig, 1.5)], 5)
    # Smaller cushions fill in under the middle, between the two upper layers.
    for k in range(7):
        x, y, _ = round_(k * 0.9 + 0.5, 92 + (k % 3) * 30, 0)
        clump(w, ball, (x, y, 278 - (k % 3) * 12), 27, 10, noise, "leaf", "leaf")
    # Fallen leaves in drifts between the roots.
    for k in range(330):
        a, far = r.uniform(0, 2 * math.pi), r.uniform(48, 215)
        kind = ("gold", "leaf", "leaf", "ember")[k % 4]
        verts, tris = [], []
        cx, cy, _ = round_(a, far, 0)
        for i in range(5):
            x, y = cx + r.uniform(-9, 9), cy + r.uniform(-9, 9)
            b, long = r.uniform(0, 6.3), r.uniform(0.6, 1.4)
            pts = [(x + math.cos(b + t) * long * s, y + math.sin(b + t) * long * s) for t, s in ((0, 1), (1.7, 0.5), (3.14, 1), (4.6, 0.5))]
            m = len(verts)
            verts.extend((px, py, w.ground(px, py) + 0.5) for px, py in pts)
            tris.extend(((m, m + 1, m + 2), (m, m + 2, m + 3)))
        raw(w, kind, verts, tris)


# --- the fair, in meters ----------------------------------------------------------------------------------------------------


def post(w, paint, frame, p, q, thick):
    w.bar(paint, "steel", frame @ Vector(p), frame @ Vector(q), thick)


def wheel(w, frame, paint="teal", torn=()):
    """A Ferris wheel of 15 meters. Across `torn` its rim is gone, and the cabins of that part lie below."""
    r, hub, n = 6.6, 8.2, 14
    at = lambda i, y, far=r: frame @ Vector((math.cos(2 * math.pi * i / n) * far, y, hub + math.sin(2 * math.pi * i / n) * far))
    for i in range(n):
        for y in (-0.8, 0.8):
            if i in torn:
                if i == torn[0] or i == torn[-1]:
                    w.bar(paint, "rust", at(i, y), at(i + (0.4 if i == torn[0] else 0.6), y * 1.7, r * 1.08), 0.22)
                continue
            w.bar(paint, "steel", at(i, y), at(i + 1, y), 0.24)
            w.bar("bone", "steel", at(i, y, r * 0.55), at(i + 1, y, r * 0.55), 0.14)
            w.rod("bone", frame @ Vector((0, y * 0.5, hub)), at(i, y), 0.12)
        if i not in torn:
            w.bar(paint, "steel", at(i, -0.8), at(i, 0.8), 0.14)
            p = at(i, 0)
            cab = Matrix.Translation(p) @ (frame.to_quaternion().to_matrix().to_4x4())
            color = ("red", "ochre", "bone", "teal")[i % 4]
            w.rod("slate", p, cab @ Vector((0, 0, -0.5)), 0.12)
            w.box(color, "calm", (1.5, 1.2, 0.65), cab @ move(0, 0, -1.55), (1.08, 1.08))
            for x in (-0.65, 0.65):
                for y in (-0.5, 0.5):
                    w.rod(color, cab @ Vector((x, y, -1.25)), cab @ Vector((x, y, -0.55)), 0.09)
            w.box(color, "calm", (1.7, 1.4, 0.18), cab @ move(0, 0, -0.45), (0.5, 0.5))
    w.tube("ochre", "steel", [(0.3, -1.6), (0.75, -1.3), (0.75, 1.3), (0.3, 1.6)], frame @ move(0, 0, hub) @ turn(90, "X"), 4, 3, caps="steel")
    for y in (-1.5, 1.5):
        for x in (-4.2, 4.2):
            post(w, "bone", frame, (x, y * 1.35, -0.4), (0, y, hub), 0.45)
        post(w, "bone", frame, (-2.1, y * 1.18, hub * 0.5), (2.1, y * 1.18, hub * 0.5), 0.25)
    w.box("slate", "steel", (7, 3.2, 0.5), frame @ move(0, 0, 0.25))
    stair(w, "ochre", (5.6, -0.8, 0), (3.2, -0.8, 1.0), frame, 1.2)
    for k, i in enumerate(torn[1:]):
        lie = frame @ move(math.cos(2 * math.pi * i / n) * r * 1.2, 2.2 + k * 1.3, 0.35) @ turn(30 + 70 * k) @ turn(70, "Y")
        w.box(("red", "ochre")[k % 2], "old", (1.5, 1.2, 0.65), lie)
        w.box(("red", "ochre")[k % 2], "old", (1.7, 1.4, 0.18), lie @ move(1.4, 0.4, -0.2) @ turn(25, "X"), (0.5, 0.5))


def cone(w, frame, rings, n=14, colors=("red", "bone"), keep=None):
    """Canvas in stripes: rings of (radius, height) from the lowest one up."""
    for i in range(n):
        if keep and not keep(i):
            continue
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
            points = [(math.cos(a) * r0, math.sin(a) * r0, z0), (math.cos(b) * r0, math.sin(b) * r0, z0)]
            points += [(math.cos(b) * r1, math.sin(b) * r1, z1), (math.cos(a) * r1, math.sin(a) * r1, z1)]
            w.face(colors[i % len(colors)], "calm", [frame @ Vector(p) for p in points])


def valance(w, frame, radius, z, n=14, colors=("bone", "red")):
    """The scalloped edge that hangs from a canvas roof."""
    for i in range(n * 2):
        a, b = math.pi * i / n, math.pi * (i + 1) / n
        low = 0.75 if i % 2 else 0.4
        pts = [(math.cos(a) * radius, math.sin(a) * radius, z - low), (math.cos(b) * radius, math.sin(b) * radius, z - low)]
        pts += [(math.cos(b) * radius, math.sin(b) * radius, z), (math.cos(a) * radius, math.sin(a) * radius, z)]
        w.face(colors[i % 2], "calm", [frame @ Vector(p) for p in pts])


def flag(w, frame, z, paint="ochre"):
    w.rod("slate", frame @ Vector((0, 0, z - 0.3)), frame @ Vector((0, 0, z + 1.8)), 0.12)
    pts = [frame @ Vector(p) for p in ((0, 0, z + 1.1), (1.6, 0.15, z + 1.4), (1.6, 0.15, z + 1.45), (0, 0, z + 1.8))]
    w.face(paint, "calm", pts)
    w.face(paint, "calm", [pts[1], pts[0], pts[3], pts[2]])


def horse(w, frame, paint):
    w.box(paint, "calm", (1.15, 0.38, 0.5), frame @ move(0, 0, 0.85), (0.86, 0.8), cut=0.08)
    w.bar(paint, "calm", frame @ Vector((0.4, 0, 0.95)), frame @ Vector((0.78, 0, 1.55)), 0.26)
    w.box(paint, "calm", (0.55, 0.24, 0.24), frame @ move(0.93, 0, 1.55) @ turn(28, "Y"), (0.7, 0.8))
    for x, lean in ((-0.45, -0.25), (-0.3, 0.1), (0.3, -0.05), (0.45, 0.35)):
        w.rod(paint, frame @ Vector((x, 0, 0.7)), frame @ Vector((x + lean, 0, 0.05)), 0.16)
    w.rod("slate", frame @ Vector((-0.55, 0, 1.0)), frame @ Vector((-0.95, 0, 0.55)), 0.2)
    w.box("red", "calm", (0.45, 0.42, 0.12), frame @ move(-0.05, 0, 1.14))


def carousel(w, frame, radius=5.2, pressed=False):
    w.tube("teal", "calm", [(radius * 1.02, -0.5), (radius * 1.02, 0.4), (radius, 0.6)], frame, 14, 1, caps="steel")
    w.tube("ochre", "calm", [(radius * 1.05, 0.28), (radius * 1.05, 0.44)], frame, 14, 1)
    w.tube("bone", "calm", [(1.15, 0.5), (0.9, 1.0), (0.9, 3.6), (1.15, 4.1)], frame, 8, 1)
    for k in range(10):
        a = k * 0.628
        here = frame @ turn(math.degrees(a)) @ move(radius * 0.74, 0, 0.6)
        if pressed and k % 2:
            horse(w, here @ move(1.6, 0, 0.2) @ turn(84, "X"), ("bone", "ochre", "slate")[k % 3])
            continue
        w.rod("ochre", here @ Vector((0, 0, 0)), here @ Vector((0.5 if pressed else 0, 0, 1.8 if pressed else 3.6)), 0.12)
        horse(w, here @ turn(90) @ move(0, 0, 0.25 * (k % 2)), ("bone", "ochre", "slate", "teal")[k % 4])
    top = frame @ move(1.6, 0, 1.0) @ turn(19, "Y") @ turn(9, "X") if pressed else frame @ move(0, 0, 4.2)
    keep = (lambda i: i not in (2, 3, 4)) if pressed else None
    cone(w, top, [(radius * 1.12, 0), (radius * 0.62, 1.1), (radius * 0.2, 2.6), (0.12, 3.3)], keep=keep)
    valance(w, top, radius * 1.12, 0)
    for k in range(14):
        a = k * 0.4488
        w.rod("slate", top @ Vector((math.cos(a) * radius * 1.1, math.sin(a) * radius * 1.1, -0.05)), top @ Vector((0, 0, 0.9)), 0.1)
    flag(w, top, 3.3, "teal")


def tent(w, frame, radius=4.0, colors=("red", "bone"), flat=False):
    r = w.random
    if flat:
        rings = [(radius * 1.45, 0.08), (radius * 0.9, 0.55), (radius * 0.55, 0.3), (radius * 0.2, 1.4), (0.1, 1.5)]
        cone(w, frame @ turn(r.uniform(0, 90)) @ turn(3, "X"), rings, 12, colors, lambda i: i != 5)
        for k in range(5):
            a = r.uniform(0, 6.3)
            p = Vector((math.cos(a) * radius, math.sin(a) * radius, 0.15))
            post(w, "slate", frame, p, p + Vector((r.uniform(-2.5, 2.5), r.uniform(-2.5, 2.5), r.uniform(0.2, 1.8))), 0.18)
        return
    wall = radius * 0.62
    cone(w, frame, [(radius, -0.3), (radius, wall)], 14, colors, lambda i: i != 10)
    cone(w, frame, [(radius * 1.14, wall), (radius * 0.55, wall + radius * 0.42), (0.14, wall + radius * 1.1)], 14, colors)
    valance(w, frame, radius * 1.14, wall, colors=colors[::-1])
    for i in range(7):
        a = i * 0.8976
        p = Vector((math.cos(a) * radius * 1.14, math.sin(a) * radius * 1.14, wall))
        w.rod("slate", frame @ p, frame @ Vector((p.x * 1.55, p.y * 1.55, -0.2)), 0.06)
    flag(w, frame, wall + radius * 1.1)


def stall(w, frame, colors=("teal", "bone"), flat=False):
    r = w.random
    if flat:
        frame = frame @ FLAT
    w.box("bone", "ribbed", (3.2, 1.0, 1.05), frame @ move(0, -0.7, 0.5), cut=0.04)
    w.box("ochre", "calm", (3.4, 1.2, 0.12), frame @ move(0, -0.7, 1.08))
    w.box(colors[0], "calm", (3.2, 0.16, 2.3), frame @ move(0, 1.1, 1.1))
    for x in (-1.6, 1.6):
        post(w, "slate", frame, (x, -1.2, -0.3), (x, -1.2, 2.4), 0.14)
        post(w, "slate", frame, (x, 1.1, -0.3), (x, 1.1, 2.9), 0.14)
    for i in range(6):
        x0, x1 = -1.8 + i * 0.6, -1.2 + i * 0.6
        pts = [frame @ Vector(p) for p in ((x0, -1.75, 2.3), (x1, -1.75, 2.3), (x1, 1.25, 3.05), (x0, 1.25, 3.05))]
        w.face(colors[i % 2], "calm", pts)
        w.face(colors[i % 2], "calm", [frame @ Vector(p) for p in ((x0, -1.75, 2.0), (x1, -1.75, 2.0), (x1, -1.75, 2.3), (x0, -1.75, 2.3))])
    for i in range(7):
        color = r.choice(("red", "ochre", "teal"))
        w.tube(color, "calm", [(0.12, 0), (0.2, 0.18), (0.08, 0.36)], frame @ move(-1.3 + i * 0.43, -0.7 + r.uniform(-0.3, 0.3), 1.14), 1, 6, caps="calm")


def spokes(w, frame, radius=0.6):
    w.tube("slate", "steel", [(radius, -0.09), (radius, 0.09)], frame, 2, 5)
    w.tube("ochre", "calm", [(0.13, -0.14), (0.13, 0.14)], frame, 1, 6, caps="steel")
    for k in range(4):
        a = k * 0.785
        p = Vector((math.cos(a) * radius, math.sin(a) * radius, 0))
        w.rod("ochre", frame @ p, frame @ -p, 0.08)


def caravan(w, frame, paint="red"):
    """A showman's living wagon with a bowed roof."""
    w.box("slate", "machine", (5.2, 1.6, 0.25), frame @ move(0, 0, 0.75))
    w.box(paint, "ribbed", (5.0, 2.3, 1.9), frame @ move(0, 0, 1.85), (1.02, 1.05), cut=0.05)
    rows = []
    for x in (-2.8, 0, 2.8):
        rows.append([frame @ Vector((x, -math.cos(math.pi * j / 6) * 1.38, 2.78 + math.sin(math.pi * j / 6) * 0.62)) for j in range(7)])
    w.surface("bone", "calm", rows, (2, 2))
    for x in (-2.55, 2.55):
        w.box("bone", "calm", (0.12, 2.2, 0.42), frame @ move(x, 0, 3.0), (1, 0.6))
    for x in (-1.4, 0.2):
        for side in (-1.2, 1.2):
            w.box("slate", "machine", (0.8, 0.1, 0.75), frame @ move(x, side, 2.1))
            w.box("ochre", "calm", (1.0, 0.2, 0.1), frame @ move(x, side, 1.68))
    door(w, frame @ move(1.7, -1.2, 0.95) @ turn(-90), "teal", 0.9, 1.7)
    stair(w, "ochre", (1.7, -2.4, 0), (1.7, -1.3, 0.95), frame, 0.9)
    w.tube("slate", "steel", [(0.16, 0), (0.16, 0.8), (0.26, 0.95)], frame @ move(-1.6, 0.5, 3.2), 1, 6, caps="steel")
    for x in (-1.7, 1.5):
        for y in (-1.22, 1.22):
            spokes(w, frame @ move(x, y, 0.6) @ turn(90, "X"))
    post(w, "slate", frame, (2.6, 0, 0.75), (4.2, 0, 0.2), 0.16)


def track_at(t):
    """The little coaster's loop: how it runs, with one high hill of 7.5 meters."""
    a = t * 2 * math.pi
    z = 1.4 + 5.6 * math.exp(-((t - 0.3) / 0.12) ** 2) + 2.6 * math.exp(-((t - 0.68) / 0.09) ** 2)
    return Vector((math.cos(a) * 12, math.sin(a) * 6.5 + math.sin(2 * a) * 1.2, z))


def coaster_ride(w, frame, broken=(0.84, 0.98)):
    n = 56
    for i in range(n):
        p, q = track_at(i / n), track_at((i + 1) / n)
        side = Vector((-(q - p).y, (q - p).x, 0)).normalized() * 0.55
        if broken[0] < i / n < broken[1]:  # trodden into the ground
            drop = Vector((w.random.uniform(-1, 1), w.random.uniform(-1, 1), 0.2 - p.z))
            for s in (-1, 1):
                w.bar("red", "rust", frame @ (p + side * s + drop), frame @ (q + side * s + drop + Z * w.random.uniform(0, 0.7)), 0.18)
            continue
        for s in (-1, 1):
            w.bar("red", "steel", frame @ (p + side * s), frame @ (q + side * s), 0.22)
        w.bar("bone", "steel", frame @ (p - side - Z * 0.12), frame @ (p + side - Z * 0.12), 0.18)
        if i % 3 == 0:
            for s in (-1, 1):
                w.rod("bone", frame @ Vector((p.x + side.x * s * 1.8, p.y + side.y * s * 1.8, -0.5)), frame @ (p + side * s), 0.2)
            if p.z > 2.5:
                w.rod("bone", frame @ Vector((p.x + side.x * 1.4, p.y + side.y * 1.4, p.z * 0.4)), frame @ (p - side), 0.12)
    for k in range(4):  # its train
        t = 0.19 + k * 0.032
        p, q = track_at(t), track_at(t + 0.01)
        here = Matrix.Translation(frame @ p) @ frame.to_quaternion().to_matrix().to_4x4()
        here = here @ (q - p).to_track_quat("X", "Z").to_matrix().to_4x4()
        color = "ochre" if k else "teal"
        w.box(color, "calm", (1.9, 1.3, 0.75), here @ move(0, 0, 0.6), (0.9, 0.94), cut=0.12)
        w.box("slate", "machine", (0.3, 1.0, 0.7), here @ move(-0.45, 0, 1.2))
        w.box("slate", "machine", (0.9, 1.05, 0.12), here @ move(0.1, 0, 1.0))
        if not k:
            w.box(color, "calm", (0.7, 1.1, 0.5), here @ move(1.15, 0, 0.55), (0.3, 0.5))


def helter(w, frame):
    """A helter-skelter of 12 meters: a striped tower with a slide wound around it."""
    w.tube("bone", "calm", [(2.7, -0.5), (2.5, 0.4), (1.7, 8.6)], frame, 10, 1, keep=None)
    cone(w, frame, [(2.56, 0.4), (2.14, 4.4)], 10, ("red", "bone"))
    cone(w, frame, [(2.14, 4.4), (1.74, 8.5)], 10, ("bone", "red"))
    rows = []
    for i in range(61):
        t = i / 60
        a = t * 2.6 * 2 * math.pi
        z = 8.4 * (1 - t) + 0.45
        inner = 1.75 + 0.8 * t
        rows.append([frame @ Vector((math.cos(a) * (inner + d), math.sin(a) * (inner + d), z + h)) for d, h in ((0, 0), (1.3, -0.12), (1.45, 0.55))])
    w.surface("ochre", "calm", rows, (2, 2), back="calm")
    for i in range(0, 60, 5):
        p = rows[i][1]
        low = frame.inverted() @ p
        w.rod("slate", frame @ Vector((low.x, low.y, -0.4)), p, 0.12)
    w.tube("teal", "calm", [(2.3, 8.5), (2.3, 8.8)], frame, 10, 1, caps="steel")
    round_rail(w, "bone", 2.25, 8.8, frame, gap=1.2)
    for k in range(6):
        a = k * 1.047
        w.rod("bone", frame @ Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 8.8)), frame @ Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 10.4)), 0.16)
    cone(w, frame, [(2.4, 10.3), (1.1, 11.3), (0.12, 12.4)], 10, ("red", "bone"))
    flag(w, frame, 12.4)
    door(w, frame @ move(2.55, 0, 0), "teal", 0.9, 1.9)


def bulbs(w, p, q, sag=1.0):
    """A string of lamps between two points, in meters, with flags between the bulbs."""
    p, q = Vector(p), Vector(q)
    n = max(3, round((q - p).length / 1.6))
    at = lambda i: p.lerp(q, i / n) - Z * sag * math.sin(math.pi * i / n)
    verts, faces = [], []
    for i in range(n):
        w.rod("slate", at(i), at(i + 1), 0.05)
        a, b = at(i).lerp(at(i + 1), 0.15), at(i).lerp(at(i + 1), 0.75)
        low = a.lerp(b, 0.5) - Z * 0.8
        for pts in ((a, low, low, b), (b, low, low, a)):
            w.face(("red", "ochre", "teal", "bone")[i % 4], "calm", pts)
        if i:
            c = METER @ (at(i) - Z * 0.22)
            m = len(verts)
            verts.extend(c + Vector(d) * 0.3 for d in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.3), (0, 0, -1.3)))
            for k in range(4):
                faces.extend(((m + k, m + (k + 1) % 4, m + 4), (m + (k + 1) % 4, m + k, m + 5)))
    raw(w, "bulb", verts, faces)


def lights(w, spots, high=4.6):
    """Poles at some places in studs, with lamps strung from each to the next. A trodden one leans and drags its string."""
    tops = []
    for i, (x, y, lean) in enumerate(spots):
        f = w.at(x, y, 0, 1)
        top = f @ Vector((high * math.sin(lean), 0, high * math.cos(lean)))
        w.bar("slate", "steel", f @ Vector((0, 0, -0.4)), top, 0.22)
        tops.append(top)
    for i, (p, q) in enumerate(zip(tops, tops[1:])):
        bulbs(w, p, q, 1.3)


def midway(w, start, end, pairs, trodden):
    """Two rows of stalls that face each other along a way, between places in studs."""
    p, q = Vector((*start, 0)), Vector((*end, 0))
    way = q - p
    side = Vector((-way.y, way.x, 0)).normalized() * 9
    heading = math.degrees(math.atan2(way.y, way.x))
    colors = (("teal", "bone"), ("red", "bone"), ("ochre", "teal"), ("red", "ochre"))
    for i in range(pairs * 2):
        at = p + way * ((i // 2 + 0.4 * (i % 2)) / pairs) + side * (1 if i % 2 else -1)
        # A stall's counter faces its own -Y, which both rows turn toward the way between them.
        stall(w, w.at(at.x, at.y, heading + (0 if i % 2 else 180) + w.random.uniform(-7, 7), 3), colors[(i * 3) % 4], i in trodden)


def fair(w):
    pick = w.random
    # South-west: the Ferris wheel with its trodden stalls.
    wheel(w, w.at(-168, -138, 38, 9), torn=(9, 10, 11))
    carousel(w, w.at(-112, -188, 0, 11))
    carousel(w, w.at(148, 150, 0, 11), 4.4, True)
    midway(w, (-206, -176), (-88, -232), 6, (2, 3, 7))
    midway(w, (80, -186), (168, -190), 4, (1, 6))
    midway(w, (-176, 158), (-96, 152), 3, (4,))
    tent(w, w.at(-166, -224, 10, 11), 5.4)
    tent(w, w.at(-112, -256, 0, 8), 3.4, ("teal", "bone"))
    tent(w, w.at(-196, -232, 0, 8), 3.2, ("ochre", "red"), True)
    caravan(w, w.at(-190, -262, 62, 6), "teal")
    caravan(w, w.at(-96, -238, -24, 6) @ FLAT, "red")
    w.put("truck", w.at(-130, -276, -18, 5) @ FLAT, "ochre")
    crates(w, w.at(-150, -262, 0, 3), 9, 7)
    lights(w, ((-204, -250, 0), (-170, -240, 0.1), (-136, -238, 0), (-100, -262, 0.9)))
    tent(w, w.at(-240, -130, 0, 8), 3.6, ("teal", "bone"))
    tent(w, w.at(-70, -168, 0, 8), 3.4, ("ochre", "red"), True)
    # South-east: the helter-skelter and the coaster.
    coaster_ride(w, w.at(168, -112, 20, 24))
    helter(w, w.at(112, -138, 200, 6))
    tent(w, w.at(214, -168, 0, 13), 7.6, ("red", "bone"))
    tent(w, w.at(190, -52, 0, 8), 3.6, ("red", "bone"), True)
    # North: where the showmen live, and the big top that was trodden flat.
    tent(w, w.at(-100, 196, 0, 16), 8.5, ("red", "bone"), True)
    tent(w, w.at(-176, 128, 0, 9), 4.4, ("teal", "ochre"))
    for i, (x, y, t) in enumerate(((-140, 172, 15), (-160, 196, 40), (60, 214, -20), (92, 196, -62), (-222, -62, 80), (230, -108, 110))):
        f = w.at(x, y, t, 6)
        caravan(w, f @ FLAT if i in (1, 4) else f, ("red", "teal", "ochre")[i % 3])
    for i, (x, y, t) in enumerate(((-236, -188, 35), (-206, -222, 48), (184, -206, -15), (20, 222, 160), (-44, 206, 100))):
        f = w.at(x, y, t, 5)
        w.put("truck", f @ FLAT if i == 3 else f, ("red", "ochre", "teal")[i % 3])
    for x, y, count in ((-145, -150, 9), (130, -165, 8), (-120, 170, 9), (-205, -205, 7)):
        crates(w, w.at(x, y, pick.uniform(0, 90), 3), count, 6)
    lights(w, ((-232, -106, 0), (-192, -152, 0), (-148, -168, 0.1), (-128, -228, 0.9), (-88, -198, 0), (-58, -214, 0)))
    lights(w, ((74, -158, 0), (104, -200, 0), (146, -174, -0.8), (176, -150, 0), (228, -140, 0)))
    lights(w, ((-190, 160, 0), (-132, 150, 0), (-74, 172, 0.7), (-48, 228, 0)))
    w.tracks([(-330, -250, 0), (-196, -205, 0), (-130, -212, 0), (-70, -160, 0), (-30, -92, 0), (40, -84, 0)], 36, 11)
    w.tracks([(250, -10, 0), (190, -56, 0), (124, -186, 0), (60, -260, 0)], 36, 11)
    w.tracks([(-260, 250, 0), (-116, 194, 0), (10, 130, 0), (140, 152, 0), (250, 190, 0)], 36, 11)


def landmark():
    w = Landmark("GreatTree", "fairground", 31)
    trunk(w)
    crown(w)
    fair(w)
    return w
