"""The Great Tree: one ancient tree over the crossing of the roads, with a crown like an umbrella in autumn leaves, and a fair
under it that a mech walked through. It follows the dragon blood trees of Socotra, whose branches fork again and again into a
flat, dense crown: https://en.wikipedia.org/wiki/Dracaena_cinnabari
Its bark and leaves are those of the quiver tree (Aloidendron dichotomum) of Namaqualand: golden plates with sharp pale
edges that peel off, and rosettes of thick pointed leaves at the end of each fork."""

import math
from random import Random

import bmesh
import numpy as np
from scipy import ndimage as nd

from nature import Landmark, Rock, smoothstep
from small import *
from draw import METER, round_rail

KINDS = {
    # The pale warm brown of the approved picture, in long ridges with deep grooves. With #87543e it came out as a dark
    # red-brown in Roblox.
    "pale": dict(code="#d8a882", rough=0.85, grain=0.2),
    "bark": dict(code="#bd8a66", rough=0.9, grain=0.22),
    "furrow": dict(code="#7d5138", rough=0.95, grain=0.2),
    # Three oranges: the crown of the approved picture has no red in it.
    "gold": dict(code="#ffb62c", rough=0.65, glow=0.05),
    "leaf": dict(code="#fc6a15", rough=0.7),
    "ember": dict(code="#d24c0e", rough=0.8),
    "bulb": dict(code="#ffe28a", rough=0.3, glow=3.0),
}

# --- the tree, in studs ---------------------------------------------------------------------------------------------------

STRANDS = [(math.radians(a), thick) for a, thick in ((6, 23), (58, 20), (112, 22), (160, 24), (212, 21), (258, 19), (312, 23))]
TWIST = 1.25  # how far the trunk turns up to its fork
DEEP, HIGH = 0.66, 0.24  # how deep in a furrow the bark is dark, and up to where it is bleached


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


def furrows(r, limbs):
    """Bark on a field made of limbs, each a list of (x, y, z, radius): it splits into plates, longer than they are wide,
    whose lower edges peel off and stick out. Returns for each point of the field how deep in a crack it is, near 1, or on a
    peeled edge, near 0."""
    near = np.nonzero(np.abs(r.d) < 16)
    p = np.stack([r.x[near], r.y[near], r.z[near]], 1)
    best = np.full(len(p), 1e6, np.float32)
    at = np.zeros((len(p), 3), np.float32)  # beside the limb twice, and along it
    count = np.full(len(p), 6.0, np.float32)  # how many grooves go around the nearest limb
    for k, points in enumerate(limbs):
        points = np.array(points, np.float32)
        side, far = np.array((1.0, 0.0, 0.0), np.float32), 97.0 * k
        for a, b in zip(points, points[1:]):
            along = b[:3] - a[:3]
            long = float(np.linalg.norm(along))
            along /= long
            side = side - along * side.dot(along)
            side /= np.linalg.norm(side)
            q = p - a[:3]
            t = np.clip(q @ along, 0, long)
            off = q - t[:, None] * along
            d = np.linalg.norm(off, axis=1) - (a[3] + (b[3] - a[3]) * t / long)
            new = d < best
            best[new] = d[new]
            count[new] = max(5, round(2 * math.pi * points[0][3] / 10))
            at[new] = np.stack([off @ side, off @ np.cross(along, side), far + t], 1)[new]
            far += long
    # Grooves that run up each limb and turn with it, some 15 studs apart, and they wander a little.
    theta = np.arctan2(at[:, 1], at[:, 0]) / (2 * math.pi)
    u = theta * count + at[:, 2] / 110 + (r.noise(at[:, 2] / 31, at[:, 1] / 17, at[:, 0] / 17) - 0.5) * 0.9
    off = np.abs(u - np.round(u))  # 0 in a groove, 0.5 on the ridge between two
    crack = 1 - smoothstep(0.05, 0.26, off)
    out = np.zeros_like(r.d)
    out[near] = np.where(crack > 0.4, 0.6 + 0.4 * crack, np.where(off > 0.4, 0.0, 0.45))
    r.d[near] += 3.6 * crack - 1.2 * smoothstep(0.2, 0.5, off)
    r.d = nd.gaussian_filter(r.d, 0.5)  # without this the grid shows as steps in the cracks
    return nd.gaussian_filter(out, 0.7)


def parted(points, faces, level):
    """Cuts every triangle where the last column of `points` passes `level`, so that two tones meet in a clean line."""
    above = points[:, -1] > level
    many = above[faces].sum(1)
    cut = faces[(many == 1) | (many == 2)]
    alone = np.where(above[cut].sum(1) == 1, above[cut].argmax(1), (~above[cut]).argmax(1))
    a, b, c = (cut[np.arange(len(cut)), (alone + k) % 3] for k in range(3))
    edges, new = np.unique(np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, c], 1)]), 1), axis=0, return_inverse=True)
    one, two = points[edges[:, 0]], points[edges[:, 1]]
    t = (level - one[:, -1:]) / (two[:, -1:] - one[:, -1:])
    p, q = np.split(new.ravel() + len(points), 2)
    whole = faces[(many == 0) | (many == 3)]
    return np.concatenate([points, one + (two - one) * t]), np.concatenate(
        [whole, np.stack([a, p, q], 1), np.stack([p, b, c], 1), np.stack([p, c, q], 1)]
    )


def trunk(w):
    """Seven stems wound around each other: below they run out as roots, above they part as the mighty limbs."""
    r = Rock((-215, -215, -48), (215, 215, 268), 1.8, seed=31)
    limbs = []

    def limb(points, soft):
        limbs.append(points)
        r.limb(points, soft)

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
        limb(pts, 5)
    # Two roots arch high enough that a mech of 40 studs walks under them.
    for a, turned in ((math.radians(150), 0.2), (math.radians(312), -0.16)):
        foot = round_(a + turned, 138, 0)
        low = w.ground_at(foot[0], foot[1])
        pts = [
            (*round_(a - turned, 16, 96), 19),
            (*round_(a - turned * 0.5, 56, 92), 15),
            (*round_(a, 96, 76), 12),
            (*round_(a + turned * 0.6, 124, 45), 11),
            (*foot[:2], low + 6, 13),
            (*round_(a + turned * 1.4, 150, low - 18), 9),
        ]
        limb(pts, 9)
    # The others crawl over the ground and dive into it.
    for a, far, turned in ((12, 175, 0.3), (66, 135, -0.25), (108, 160, 0.2), (205, 182, -0.3), (248, 130, 0.34), (357, 120, -0.4)):
        a = math.radians(a)
        pts = [(*round_(a - turned, 20, 52), 20)]
        for t, high, thick in ((0.34, 20, 15), (0.55, 6, 11), (0.76, 8, 8.5), (1.0, -9, 5)):
            x, y, _ = round_(a + turned * math.sin(t * 5), far * t, 0)
            pts.append((x, y, w.ground_at(x, y) + high, thick))
        limb(pts, 10)
    # Knots: round scars that stand out of the stems, where a limb once broke off.
    knot = w.random
    for k, (a, thick) in enumerate(STRANDS):
        for z in (knot.uniform(22, 60), knot.uniform(82, 126)):
            turned = a + TWIST * z / 135
            out = turned + knot.uniform(-0.5, 0.5)
            foot = Vector(round_(turned, 23 + z / 16, z))
            tip = foot + Vector((math.cos(out), math.sin(out), 0)) * thick * 0.95
            r.limb([(*foot, thick * 0.45), (*tip, knot.uniform(4.5, 7.0))], 3)
    r.warp(46, 6)
    r.wear(((34, 2.6),))
    depth = furrows(r, limbs)
    w.stone(r, "bark", 21000, 14.0)
    # Deep in its furrows the bark is dark, and its ridges are bleached.
    v, f, dark, edge, crust = w.stones["bark"].pop()
    each = np.column_stack([v, dark, edge, crust, nd.map_coordinates(depth, ((v - r.low) / r.step).T, order=1, mode="nearest")])
    for level in (DEEP, HIGH):
        each, f = parted(each, f, level)
    v, dark, edge, crust, inside = each[:, :3], *each[:, 3:].T
    inside = inside[f].mean(1)
    deep, streak = inside > DEEP, inside < HIGH
    # No soft normals: the peeled edges of the plates are sharp.
    for kind, faces in (("bark", f[~deep & ~streak]), ("pale", f[~deep & streak]), ("furrow", f[deep])):
        w.stones.setdefault(kind, []).append((v, faces, dark, edge, crust))


def icosphere():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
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
    p = unit * ragged[:, None] * np.array((wide * 0.55, wide * 0.55, high * 0.6), np.float32)
    p[unit[:, 2] < 0, 2] *= 0.7
    p += np.array(c, np.float32)
    under = unit[faces].mean(1)[:, 2] < 0.05
    raw(w, "ember", p, faces[under])  # dark underneath
    raw(w, side, p, faces[~under])
    made = {}
    sprigs = int(wide * 0.46)
    for n in range(sprigs):
        # Spread evenly over the top and the sides of the cushion.
        turn_, up = n * 2.4 + r.uniform(-0.5, 0.5), 1 - 1.3 * (n + 0.5) / sprigs
        flat = math.sqrt(max(0.0, 1 - up * up))
        way = Vector((math.cos(turn_) * flat, math.sin(turn_) * flat, up))
        torn = 1 + 0.3 * math.sin(turn_ * 3 + off[0]) * math.sin(turn_ * 5 + off[1])
        torn *= r.uniform(0.72, 1.28)  # some sprigs stick far out, and the sky shows between them
        root = c + Vector((way.x * wide * 0.72 * torn, way.y * wide * 0.72 * torn, way.z * high * 0.72 * r.uniform(0.75, 1.25)))
        out = Vector((way.x, way.y, way.z + 0.55)).normalized()
        kind = (top, top, side)[n % 3] if up > 0.35 else (side, side, top, "ember")[n % 4] if up > -0.15 else "ember"
        verts, tris = made.setdefault(kind, ([], []))
        u = out.orthogonal().normalized()
        v = out.cross(u)
        for leaf in range(5):
            # Three leaves flare out around two that stand up in the middle. Each is thick, hollow on top and curves upward.
            b = leaf * 2.0944 + n + (1.0 if leaf > 2 else 0)
            spread = u * math.cos(b) + v * math.sin(b)
            lean = 1.15 if leaf < 3 else 0.45
            long = r.uniform(10, 16) * (1.05 if leaf < 3 else 0.85)
            first = (out * 0.7 + spread * lean).normalized()
            knee = root + first * long * 0.55
            tip = knee + (first * 0.6 + out * 0.75).normalized() * long * 0.55
            across = out.cross(spread).normalized()
            keel = first.cross(across).normalized()
            if keel.dot(out) > 0:
                keel = -keel
            m = len(verts)
            for at, broad in ((root, 2.1), (knee, 1.55)):
                verts.extend((at - across * broad * 1.3, at + across * broad * 1.3, at + keel * broad * 0.9))
            verts.append(tip)
            for k in range(3):
                a0, a1 = m + k, m + (k + 1) % 3
                tris.extend(((a0, a1, a1 + 3), (a0, a1 + 3, a0 + 3), (a0 + 3, a1 + 3, m + 6)))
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
        # Gold on top of each cushion, orange around it and deep red underneath.
        top_, side_ = ("gold", "leaf")
        clump(w, ball, (x, y, z), wide, wide * 0.62, noise, top_, side_)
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
            joint = fork.lerp(twig, 0.5) - Z * 4
            branch(w, [(*fork, 3.6), (*joint, 2.4), (*twig, 0.7)], 5)
            # and each twig splits once more into a fine tip
            aside = Vector((math.cos(b + 1.6), math.sin(b + 1.6), 0)) * wide * 0.28
            branch(w, [(*joint, 1.9), (*joint.lerp(twig + aside, 0.9) + Z * 2, 0.5)], 4)
    # Smaller cushions fill in under the middle, between the two upper layers.
    for k in range(13):
        x, y, _ = round_(k * 2.4 + 0.5, 70 + (k % 4) * 34, 0)
        clump(w, ball, (x, y, 276 - (k % 4) * 12), 33 - (k % 3) * 3, 19, noise, "ember" if k % 3 == 0 else "leaf", "ember")
    # More cushions between the rings, and a darker layer that hangs under all of them.
    for count, far, z, wide in ((5, 42, 334, 34), (9, 102, 316, 31), (13, 160, 292, 28)):
        for k in range(count):
            x, y, _ = round_(2 * math.pi * k / count + far + r.uniform(-0.15, 0.15), far * r.uniform(0.9, 1.1), 0)
            clump(w, ball, (x, y, z + r.uniform(-9, 9)), wide, wide * 0.62, noise)
    for k in range(24):
        x, y, _ = round_(k * 2.4 + 1.3, 40 + 150 * ((k + 0.5) / 24) ** 0.6, 0)
        far = math.hypot(x, y)
        clump(w, ball, (x, y, 292 - 46 * (far / 190) ** 2), 26, 13, noise, "ember", "ember")
    # Fallen leaves in drifts between the roots.
    for k in range(560):
        a, far = r.uniform(0, 2 * math.pi), 45 + 230 * r.random() ** 1.3  # thick under the crown, thin beyond it
        kind = ("gold", "leaf", "leaf", "ember")[k % 4]
        verts, tris = [], []
        cx, cy, _ = round_(a, far, 0)
        for i in range(5):
            x, y = cx + r.uniform(-9, 9), cy + r.uniform(-9, 9)
            b, long = r.uniform(0, 6.3), r.uniform(1.4, 3.2)
            pts = [(x + math.cos(b + t) * long * s, y + math.sin(b + t) * long * s) for t, s in ((0, 1), (1.7, 0.5), (3.14, 1), (4.6, 0.5))]
            m = len(verts)
            verts.extend((px, py, w.ground_at(px, py) + 0.5) for px, py in pts)
            tris.extend(((m, m + 1, m + 2), (m, m + 2, m + 3)))
        raw(w, kind, verts, tris)


# --- the fair, in meters ----------------------------------------------------------------------------------------------------


def ferris_wheel(w):
    """A Ferris wheel of 15 meters. Everything on it is thick, or from a lift only its cabins would hang in the air."""
    r, hub, n = 6.4, 8.2, 12
    at = lambda i, y, far=r: Vector((math.cos(2 * math.pi * i / n) * far, y, hub + math.sin(2 * math.pi * i / n) * far))
    for i in range(n):
        for y in (-0.8, 0.8):
            w.bar("any", "steel", at(i, y), at(i + 1, y), 0.75)
            w.bar("bone", "steel", at(i, y, r * 0.5), at(i + 1, y, r * 0.5), 0.3)
            w.rod("bone", (0, y * 0.5, hub), at(i, y), 0.34)
        w.bar("any", "steel", at(i, -0.8), at(i, 0.8), 0.3)
        cab = Matrix.Translation(at(i, 0))
        color = ("red", "ochre", "bone", "teal")[i % 4]
        w.rod("slate", cab @ Vector(), cab @ Vector((0, 0, -0.5)), 0.2)
        w.box(color, "calm", (2.1, 1.7, 1.0), cab @ move(0, 0, -1.7), (1.12, 1.1))
        for x in (-0.85, 0.85):
            w.rod(color, cab @ Vector((x, 0, -1.3)), cab @ Vector((x, 0, -0.5)), 0.2)
        w.box(color, "calm", (2.4, 1.9, 0.35), cab @ move(0, 0, -0.45), (0.45, 0.5))
    w.tube("ochre", "steel", [(0.6, -1.6), (1.4, -1.3), (1.4, 1.3), (0.6, 1.6)], move(0, 0, hub) @ turn(90, "X"), 4, 3, caps="steel")
    for y in (-1.5, 1.5):
        for x in (-4.2, 4.2):
            w.bar("bone", "steel", (x, y * 1.35, -0.4), (0, y, hub), 0.85)
        w.bar("bone", "steel", (-2.1, y * 1.18, hub * 0.5), (2.1, y * 1.18, hub * 0.5), 0.45)
    w.box("slate", "steel", (7, 3.2, 0.5), move(0, 0, 0.25))
    stair(w, "ochre", (5.6, -0.8, 0), (3.2, -0.8, 1.0), Matrix(), 1.2)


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


def carousel(w, radius=5.0):
    w.tube("any", "calm", [(radius * 1.02, -0.5), (radius * 1.02, 0.4), (radius, 0.6)], Matrix(), 14, 1, caps="steel")
    w.tube("ochre", "calm", [(radius * 1.05, 0.28), (radius * 1.05, 0.44)], Matrix(), 14, 1)
    w.tube("bone", "calm", [(1.15, 0.5), (0.9, 1.0), (0.9, 3.6), (1.15, 4.1)], Matrix(), 8, 1)
    for k in range(10):
        here = turn(k * 36) @ move(radius * 0.74, 0, 0.6)
        w.rod("ochre", here @ Vector((0, 0, 0)), here @ Vector((0, 0, 3.6)), 0.12)
        horse(w, here @ turn(90) @ move(0, 0, 0.25 * (k % 2)), ("bone", "ochre", "slate", "any")[k % 4])
    top = move(0, 0, 4.2)
    cone(w, top, [(radius * 1.12, 0), (radius * 0.62, 1.1), (radius * 0.2, 2.6), (0.12, 3.3)])
    valance(w, top, radius * 1.12, 0)
    for k in range(14):
        a = k * 0.4488
        w.rod("slate", top @ Vector((math.cos(a) * radius * 1.1, math.sin(a) * radius * 1.1, -0.05)), top @ Vector((0, 0, 0.9)), 0.1)
    flag(w, top, 3.3, "any")


def tent(w, radius=4.0):
    """A round tent in stripes of bone and the color of each copy."""
    stripes = ("any", "bone")
    wall = radius * 0.62
    cone(w, Matrix(), [(radius, -0.3), (radius, wall)], 14, stripes, lambda i: i != 10)
    cone(w, Matrix(), [(radius * 1.14, wall), (radius * 0.55, wall + radius * 0.42), (0.14, wall + radius * 1.1)], 14, stripes)
    valance(w, Matrix(), radius * 1.14, wall, colors=stripes[::-1])
    for i in range(7):
        a = i * 0.8976
        p = Vector((math.cos(a) * radius * 1.14, math.sin(a) * radius * 1.14, wall))
        w.rod("slate", p, (p.x * 1.55, p.y * 1.55, -0.2), 0.06)
    flag(w, Matrix(), wall + radius * 1.1)


def trodden_tent(w, radius=4.0):
    """The canvas lies on what stood in it, and some of the poles stick out."""
    r = w.random
    rings = [(radius * 1.45, 0.08), (radius * 0.9, 0.55), (radius * 0.55, 0.3), (radius * 0.2, 1.4), (0.1, 1.5)]
    cone(w, turn(3, "X"), rings, 12, ("any", "bone"), lambda i: i != 5)
    for k in range(5):
        a = r.uniform(0, 6.3)
        p = Vector((math.cos(a) * radius, math.sin(a) * radius, 0.15))
        w.bar("slate", "steel", p, p + Vector((r.uniform(-2.5, 2.5), r.uniform(-2.5, 2.5), r.uniform(0.2, 1.8))), 0.18)


def stall(w):
    r = w.random
    w.box("bone", "ribbed", (3.2, 1.0, 1.05), move(0, -0.7, 0.5), cut=0.04)
    w.box("ochre", "calm", (3.4, 1.2, 0.12), move(0, -0.7, 1.08))
    w.box("any", "calm", (3.2, 0.16, 2.3), move(0, 1.1, 1.1))
    for x in (-1.6, 1.6):
        w.bar("slate", "steel", (x, -1.2, -0.3), (x, -1.2, 2.4), 0.14)
        w.bar("slate", "steel", (x, 1.1, -0.3), (x, 1.1, 2.9), 0.14)
    for i in range(6):
        x0, x1 = -1.8 + i * 0.6, -1.2 + i * 0.6
        color = ("any", "bone")[i % 2]
        w.face(color, "calm", [Vector(p) for p in ((x0, -1.75, 2.3), (x1, -1.75, 2.3), (x1, 1.25, 3.05), (x0, 1.25, 3.05))])
        w.face(color, "calm", [Vector(p) for p in ((x0, -1.75, 2.0), (x1, -1.75, 2.0), (x1, -1.75, 2.3), (x0, -1.75, 2.3))])
    for i in range(7):
        color = ("bone", "ochre", "any")[i % 3]
        w.tube(color, "calm", [(0.12, 0), (0.2, 0.18), (0.08, 0.36)], move(-1.3 + i * 0.43, -0.7 + r.uniform(-0.3, 0.3), 1.14), 1, 6, caps="calm")


def spokes(w, frame, radius=0.6):
    w.tube("slate", "steel", [(radius, -0.09), (radius, 0.09)], frame, 2, 5)
    w.tube("ochre", "calm", [(0.13, -0.14), (0.13, 0.14)], frame, 1, 6, caps="steel")
    for k in range(4):
        a = k * 0.785
        p = Vector((math.cos(a) * radius, math.sin(a) * radius, 0))
        w.rod("ochre", frame @ p, frame @ -p, 0.08)


def caravan(w):
    """A showman's living wagon with a bowed roof."""
    w.box("slate", "machine", (5.2, 1.6, 0.25), move(0, 0, 0.75))
    w.box("any", "ribbed", (5.0, 2.3, 1.9), move(0, 0, 1.85), (1.02, 1.05), cut=0.05)
    rows = []
    for x in (-2.8, 0, 2.8):
        rows.append([Vector((x, -math.cos(math.pi * j / 6) * 1.38, 2.78 + math.sin(math.pi * j / 6) * 0.62)) for j in range(7)])
    w.surface("bone", "calm", rows, (2, 2))
    for x in (-2.55, 2.55):
        w.box("bone", "calm", (0.12, 2.2, 0.42), move(x, 0, 3.0), (1, 0.6))
    for x in (-1.4, 0.2):
        for side in (-1.2, 1.2):
            w.box("slate", "machine", (0.8, 0.1, 0.75), move(x, side, 2.1))
            w.box("ochre", "calm", (1.0, 0.2, 0.1), move(x, side, 1.68))
    door(w, move(1.7, -1.2, 0.95) @ turn(-90), "slate", 0.9, 1.7)
    stair(w, "ochre", (1.7, -2.4, 0), (1.7, -1.3, 0.95), Matrix(), 0.9)
    w.tube("slate", "steel", [(0.16, 0), (0.16, 0.8), (0.26, 0.95)], move(-1.6, 0.5, 3.2), 1, 6, caps="steel")
    for x in (-1.7, 1.5):
        for y in (-1.22, 1.22):
            spokes(w, move(x, y, 0.6) @ turn(90, "X"))
    w.bar("slate", "steel", (2.6, 0, 0.75), (4.2, 0, 0.2), 0.16)


def track_at(t):
    """The little coaster's loop: how it runs, with one high hill of 7.5 meters."""
    a = t * 2 * math.pi
    z = 1.4 + 5.6 * math.exp(-((t - 0.3) / 0.12) ** 2) + 2.6 * math.exp(-((t - 0.68) / 0.09) ** 2)
    return Vector((math.cos(a) * 12, math.sin(a) * 6.5 + math.sin(2 * a) * 1.2, z))


def coaster_ride(w):
    n = 56
    for i in range(n):
        p, q = track_at(i / n), track_at((i + 1) / n)
        side = Vector((-(q - p).y, (q - p).x, 0)).normalized() * 0.55
        for s in (-1, 1):
            w.bar("any", "steel", p + side * s, q + side * s, 0.22)
        w.bar("bone", "steel", p - side - Z * 0.12, p + side - Z * 0.12, 0.18)
        if i % 3 == 0:
            for s in (-1, 1):
                w.rod("bone", (p.x + side.x * s * 1.8, p.y + side.y * s * 1.8, -0.5), p + side * s, 0.2)
            if p.z > 2.5:
                w.rod("bone", (p.x + side.x * 1.4, p.y + side.y * 1.4, p.z * 0.4), p - side, 0.12)
    for k in range(4):  # its train
        t = 0.19 + k * 0.032
        p, q = track_at(t), track_at(t + 0.01)
        here = Matrix.Translation(p) @ (q - p).to_track_quat("X", "Z").to_matrix().to_4x4()
        w.box("ochre", "calm", (1.9, 1.3, 0.75), here @ move(0, 0, 0.6), (0.9, 0.94), cut=0.12)
        w.box("slate", "machine", (0.3, 1.0, 0.7), here @ move(-0.45, 0, 1.2))
        w.box("slate", "machine", (0.9, 1.05, 0.12), here @ move(0.1, 0, 1.0))
        if not k:
            w.box("ochre", "calm", (0.7, 1.1, 0.5), here @ move(1.15, 0, 0.55), (0.3, 0.5))


def helter_skelter(w):
    """A helter-skelter of 12 meters: a striped tower with a slide wound around it."""
    w.tube("bone", "calm", [(2.7, -0.5), (2.5, 0.4), (1.7, 8.6)], Matrix(), 10, 1, keep=None)
    cone(w, Matrix(), [(2.56, 0.4), (2.14, 4.4)], 10, ("any", "bone"))
    cone(w, Matrix(), [(2.14, 4.4), (1.74, 8.5)], 10, ("bone", "any"))
    rows = []
    for i in range(61):
        t = i / 60
        a = t * 2.6 * 2 * math.pi
        z = 8.4 * (1 - t) + 0.45
        inner = 1.75 + 0.8 * t
        rows.append([Vector((math.cos(a) * (inner + d), math.sin(a) * (inner + d), z + h)) for d, h in ((0, 0), (1.3, -0.12), (1.45, 0.55))])
    w.surface("ochre", "calm", rows, (2, 2), back="calm")
    for i in range(0, 60, 5):
        p = rows[i][1]
        low = p
        w.rod("slate", Vector((low.x, low.y, -0.4)), p, 0.12)
    w.tube("slate", "calm", [(2.3, 8.5), (2.3, 8.8)], Matrix(), 10, 1, caps="steel")
    round_rail(w, "bone", 2.25, 8.8, Matrix(), gap=1.2)
    for k in range(6):
        a = k * 1.047
        w.rod("bone", Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 8.8)), Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 10.4)), 0.16)
    cone(w, Matrix(), [(2.4, 10.3), (1.1, 11.3), (0.12, 12.4)], 10, ("any", "bone"))
    flag(w, Matrix(), 12.4)
    door(w, move(2.55, 0, 0), "slate", 0.9, 1.9)


def big_top(w):
    """The great tent of 26 meters on two masts, in stripes, open at its front."""
    stripes, n, half = ("any", "bone"), 32, 6.0

    def rim(i, radius):
        """A place on the outline, a long side with a half circle at each end."""
        a = 2 * math.pi * i / n
        return math.cos(a) * radius + math.copysign(half, math.cos(a)) * min(1, abs(math.cos(a)) * 3), math.sin(a) * radius

    def strip(i, lower, upper):
        (r0, z0, s0), (r1, z1, s1) = lower, upper
        points = []
        for k, radius, z, squeeze in ((i, r0, z0, s0), (i + 1, r0, z0, s0), (i + 1, r1, z1, s1), (i, r1, z1, s1)):
            x, y = rim(k % n, radius)
            points.append(Vector((x if squeeze == 1 else math.copysign(min(abs(x), half), x) + x * 0.02, y, z)))
        w.face(stripes[i % 2], "calm", points)

    for i in range(n):
        if i not in (23, 24):  # its door
            strip(i, (7.0, -0.3, 1), (7.0, 4.4, 1))
        # The roof sags from the eaves up to the two masts.
        strip(i, (7.8, 4.4, 1), (4.4, 7.6, 1))
        strip(i, (4.4, 7.6, 1), (0.3, 13.4, 0))
        (x0, y0), (x1, y1) = rim(i, 7.8), rim((i + 1) % n, 7.8)
        low = 0.9 if i % 2 else 0.45
        points = [(x0, y0, 4.4 - low), (x1, y1, 4.4 - low), (x1, y1, 4.4), (x0, y0, 4.4)]
        w.face(stripes[(i + 1) % 2], "calm", [Vector(p) for p in points])
        if i % 3 == 0:
            w.rod("slate", Vector((x0, y0, 4.4)), Vector((x0 * 1.3, y0 * 1.45, -0.2)), 0.1)
    for x in (-half, half):
        w.rod("slate", Vector((x, 0, 12.6)), Vector((x, 0, 15.2)), 0.22)
        flag(w, move(x, 0, 0), 13.6, "ochre")


def swing_ride(w):
    """A tall mast with a striped crown, and the seats flung out on their chains."""
    w.tube("any", "calm", [(3.4, -0.5), (3.2, 0.5), (1.4, 1.2)], Matrix(), 10, 1, caps="steel")
    w.truss("bone", Vector((0, 0, 0.6)), Vector((0, 0, 22.0)), 1.3, 2.2, 0.16)
    top = move(0, 0, 21.0)
    w.tube("ochre", "calm", [(5.6, 0.0), (5.6, 0.5), (5.2, 0.7)], top, 14, 1, caps="steel")
    cone(w, top, [(6.0, 0.6), (3.0, 1.9), (0.14, 4.4)], 14, ("any", "bone"))
    valance(w, top, 6.0, 0.6, colors=("bone", "any"))
    flag(w, top, 4.4, "ochre")
    for k in range(12):
        a = k * math.pi / 6
        out = Vector((math.cos(a), math.sin(a), 0))
        hung, seat = out * 5.2 + Vector((0, 0, 21.0)), out * 10.5 + Vector((0, 0, 12.5 + k % 2))
        side = Vector((-out.y, out.x, 0)) * 0.45
        for s in (-1, 1):
            w.rod("slate", hung + side * s, seat + side * s, 0.09)
        w.box(("red", "ochre", "teal")[k % 3], "calm", (1.0, 1.3, 0.7), Matrix.Translation(seat) @ turn(math.degrees(a)), (0.8, 0.9))


def garland(w):
    """Two masts with two sagging strings of lamps and pennants between them, 12 meters long: what makes a fair of some stalls."""
    for x in (-6.0, 6.0):
        w.bar("slate", "steel", (x, 0, -0.4), (x, 0, 7.0), 0.3)
        flag(w, move(x, 0, 0), 6.4, "any")
    for high, sag in ((6.8, 1.5), (5.2, 0.9)):
        at = lambda i: Vector((-6 + 1.5 * i, 0, high - sag * math.sin(math.pi * i / 8)))
        for i in range(8):
            w.rod("slate", at(i), at(i + 1), 0.09)
            a, b = at(i).lerp(at(i + 1), 0.1), at(i).lerp(at(i + 1), 0.9)
            low = a.lerp(b, 0.5) - Z * 1.0
            color = ("red", "bone", "ochre", "teal")[(i + int(high)) % 4]
            w.face(color, "calm", [a, low, low, b])
            w.face(color, "calm", [b, low, low, a])
            if i:
                w.tube("bone", "calm", [(0.08, -0.28), (0.24, -0.08), (0.1, 0.14)], Matrix.Translation(at(i)), 1, 6, caps="calm")


def pennants(w, a, b, count, size=1.5, colors=("red", "ochre", "bone", "teal")):
    """A line of flags that sags from one place to another."""
    a, b = Vector(a), Vector(b)
    at = lambda t: a.lerp(b, t) - Z * (a - b).length * 0.09 * 4 * t * (1 - t)
    for i in range(count):
        p, q = at(i / count), at((i + 1) / count)
        w.rod("slate", p, q, 0.09)
        low = p.lerp(q, 0.5) - Z * size
        for pts in ((p, q, low, low), (q, p, low, low)):
            w.face(colors[i % len(colors)], "calm", list(pts))


def fair_mast(w):
    """A mast of 21 meters with a great pennant, and lines of flags down to the ground: what marks a fair from far off."""
    w.tube("any", "calm", [(1.5, -0.5), (1.3, 0.5), (0.55, 1.2)], Matrix(), 8, 1, caps="steel")
    for i in range(6):  # in stripes
        w.rod(("bone", "any")[i % 2], (0, 0, 0.8 + i * 3.4), (0, 0, 4.2 + i * 3.4), 0.42 - i * 0.035)
    for k in range(5):
        a = k * 1.2566 + 0.3
        foot = (math.cos(a) * 9, math.sin(a) * 9, 0.6)
        w.bar("slate", "steel", (foot[0], foot[1], -0.5), foot, 0.3)
        pennants(w, (0, 0, 18.6), foot, 9)
    w.tube("ochre", "calm", [(0.3, 0), (0.75, 0.5), (0.2, 1.1)], move(0, 0, 21.0), 1, 8, caps="steel")
    for z, long in ((20.6, 6.5), (18.9, 4.0)):
        pts = [Vector(p) for p in ((0, 0, z), (long * 0.6, 0.5, z - 0.5), (long, -0.2, z - 1.1), (0, 0, z - 2.2 * long / 6.5))]
        w.face("any", "calm", pts)
        w.face("any", "calm", pts[::-1])


def fair_sign(w):
    """The great old sign over the way in: an arch of boards on two towers, with a star and lamps, and boards gone."""
    for x in (-7.5, 7.5):
        w.truss("bone", Vector((x, 0, -0.5)), Vector((x, 0, 9.0)), 1.1, 1.6, 0.16)
        cone(w, move(x, 0, 9.0), [(1.3, 0), (0.6, 0.9), (0.08, 2.4)], 8, ("any", "bone"))
        flag(w, move(x, 0, 0), 11.4, "ochre")
    n = 14
    arch = lambda i: Vector((-7.5 + 15 * i / n, 0, 7.0 + 3.4 * math.sin(math.pi * i / n)))
    for i in range(n):
        p, q = arch(i), arch(i + 1)
        w.bar("slate", "steel", p, q, 0.3)
        w.bar("slate", "steel", p + Z * 2.6, q + Z * 2.6, 0.3)
        if i in (9,):
            continue  # a board is gone
        color = ("any", "bone")[i % 2]
        pts = [p + Z * 0.15, q + Z * 0.15, q + Z * 2.45, p + Z * 2.45]
        w.face(color, "calm", [v + Vector((0, -0.22, 0)) for v in pts])
        w.face(color, "calm", [v + Vector((0, 0.22, 0)) for v in pts[::-1]])
        w.tube("ochre", "calm", [(0.14, 0), (0.3, 0.22), (0.1, 0.5)], Matrix.Translation(p + Z * 2.7), 1, 6, caps="calm")
    w.box("any", "calm", (2.6, 1.6, 0.25), move(3.0, -2.2, 0.35) @ turn(17) @ turn(12, "X"))  # the board that fell
    mid = arch(n // 2) + Z * 4.4
    star = [mid + Vector((math.sin(k * math.pi / 5), 0, math.cos(k * math.pi / 5))) * (2.0 if k % 2 == 0 else 0.85) for k in range(10)]
    for k in range(10):
        for y, pair in ((-0.3, (k, (k + 1) % 10)), (0.3, ((k + 1) % 10, k))):
            w.face("ochre", "calm", [v + Vector((0, y, 0)) for v in (mid, star[pair[0]], star[pair[1]], star[pair[1]])])


def fallen_coaster(w):
    """A run of coaster track, half of it up on its legs and half of it lying where it broke down."""

    def at(t):
        x = -16 + 32 * t
        high = 9.5 * math.sin(math.pi * min(t / 0.62, 1) * 0.72) if t < 0.62 else 0.35 + 1.2 * max(0, 0.72 - t) * 10
        return Vector((x, 4.0 * math.sin(t * 4.2), high))

    n = 34
    for i in range(n):
        if i == 22:
            continue  # it broke here
        p, q = at(i / n), at((i + 1) / n)
        side = Vector((-(q - p).y, (q - p).x, 0)).normalized() * 0.9
        roll = Z * (0.8 if i > 22 else 0)
        for s, lift in ((-1, Vector()), (1, roll)):
            w.bar("any", "steel", p + side * s + lift, q + side * s + lift, 0.36)
        if i % 2 == 0:
            w.bar("bone", "steel", p - side * 1.2, p + side * 1.2 + roll, 0.26)
        if i % 3 == 0 and p.z > 1.5:
            for s in (-1, 1):
                w.rod("bone", (p.x + side.x * s * 2.2, p.y + side.y * s * 2.2, -0.5), p + side * s, 0.24)
            w.rod("bone", (p.x + side.x * 1.6, p.y + side.y * 1.6, p.z * 0.45), p - side, 0.15)
    for k, (x, y) in enumerate(((5.0, -4.5), (8.5, -6.0), (11.5, 3.5))):  # legs that came down
        w.bar("bone", "steel", (x, y, 0.2), (x + 4.5, y + (-1) ** k * 2.0, 0.5), 0.42)
    here = move(6.5, -3.0, 0.9) @ turn(-35) @ turn(72, "X")  # a car on its side
    w.box("ochre", "calm", (2.6, 1.7, 1.1), here, (0.9, 0.92), cut=0.14)
    w.box("slate", "machine", (0.3, 1.4, 0.9), here @ move(-0.6, 0, 0.8))


def broken_wheel(w):
    """A Ferris wheel that lost a third of its rim: it leans, and cabins lie at its foot."""
    r, hub, n = 6.4, 8.0, 12
    lean = move(0, 0, hub) @ turn(7, "X") @ move(0, 0, -hub)
    at = lambda i, y, far=r: lean @ Vector((math.cos(2 * math.pi * i / n) * far, y, hub + math.sin(2 * math.pi * i / n) * far))
    gone = (0, 1, 2)
    for i in range(n):
        for y in (-0.8, 0.8):
            if i not in gone:
                w.bar("any", "steel", at(i, y), at(i + 1, y), 0.75)
                w.bar("bone", "steel", at(i, y, r * 0.5), at(i + 1, y, r * 0.5), 0.3)
            w.rod("bone", lean @ Vector((0, y * 0.5, hub)), at(i, y, r if i not in (1, 2) else r * 0.55), 0.34)
        if i not in (1, 2):
            w.bar("any", "steel", at(i, -0.8), at(i, 0.8), 0.3)
        if i not in (0, 1, 2, 3):
            cab = Matrix.Translation(at(i, 0))
            color = ("red", "ochre", "bone", "teal")[i % 4]
            w.rod("slate", cab @ Vector(), cab @ Vector((0, 0, -0.5)), 0.2)
            w.box(color, "calm", (2.1, 1.7, 1.2), cab @ move(0, 0, -1.6), (1.12, 1.1))
            w.box(color, "calm", (2.4, 1.9, 0.35), cab @ move(0, 0, -0.45), (0.45, 0.5))
    for y in (-1.5, 1.5):
        for x in (-4.2, 4.2):
            w.bar("bone", "steel", (x, y * 1.35, -0.4), lean @ Vector((0, y, hub)), 0.85)
    w.box("slate", "steel", (7, 3.2, 0.5), move(0, 0, 0.25))
    for x, y, a, color in ((7.6, -2.5, 25, "red"), (9.8, 1.0, 78, "ochre"), (5.4, -4.2, -40, "teal")):
        here = move(x, y, 0.8) @ turn(a) @ turn(68, "X")
        w.box(color, "calm", (2.1, 1.7, 1.2), here, (1.12, 1.1))
        w.box(color, "calm", (2.4, 1.9, 0.35), here @ move(0, 0, 0.95), (0.45, 0.5))
    for i in (0, 1):  # a piece of the rim on the ground
        p, q = Vector((6.0 + i * 3.2, 3.0 + i * 1.6, 0.4)), Vector((9.2 + i * 3.2, 4.6 - i * 0.8, 0.4))
        w.bar("any", "steel", p, q, 0.75)


def fair_floor(w):
    """A patch of earth that a fair's crowd trod dark, about 11 meters across. Its ragged rim dives into the ground."""
    r = Random(5)
    far = [r.uniform(0.8, 1.15) for _ in range(11)]
    ring = lambda wide, z: [
        Vector((math.cos(i * math.tau / 11) * wide * far[i], math.sin(i * math.tau / 11) * wide * far[i], z))
        for i in range(11)
    ]
    inner, rim = ring(5.0, 0.14), ring(6.4, -0.6)
    for i in range(11):
        j = (i + 1) % 11
        w.face("any", "calm", [Vector((0, 0, 0.14)), inner[i], inner[j], inner[j]])
        w.face("any", "calm", [inner[i], rim[i], rim[j], inner[j]])


own(fair_floor, fair_sign, fallen_coaster, carousel, tent, trodden_tent, stall, caravan, coaster_ride, big_top, falls=(fair_mast, broken_wheel, ferris_wheel, helter_skelter, swing_ride, garland))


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
    for i in range(pairs * 2):
        at = p + way * ((i // 2 + 0.4 * (i % 2)) / pairs) + side * (1 if i % 2 else -1)
        # A stall's counter faces its own -Y, which both rows turn toward the way between them.
        f = w.at(at.x, at.y, heading + (0 if i % 2 else 180) + w.random.uniform(-7, 7), 3)
        w.put("stall", f @ FLAT if i in trodden else f, ("teal", "red", "ochre", "red")[(i * 3) % 4])


def fair(w):
    pick = w.random
    # South-west: the Ferris wheel and the stalls, some of them trodden.
    w.put("ferris_wheel", w.at(-168, -138, 38, 11) @ Matrix.Scale(1.2, 4), "teal")
    w.put("carousel", w.at(-112, -188, 0, 11), "teal")
    w.put("carousel", w.at(148, 150, 0, 11) @ FLAT, "red")
    midway(w, (-206, -176), (-88, -232), 6, (2, 3, 7))
    midway(w, (80, -186), (168, -190), 4, (1, 6))
    midway(w, (-176, 158), (-96, 152), 3, (4,))
    w.put("tent", w.at(-166, -224, 10, 11) @ Matrix.Scale(1.9, 4), "red")
    w.put("tent", w.at(-112, -256, 0, 8) @ Matrix.Scale(1.4, 4), "teal")
    w.put("trodden_tent", w.at(-196, -232, 0, 8) @ Matrix.Scale(0.8, 4), "ochre")
    w.put("caravan", w.at(-190, -262, 62, 6), "teal")
    w.put("caravan", w.at(-96, -238, -24, 6) @ FLAT, "red")
    w.put("truck", w.at(-130, -276, -18, 5) @ FLAT, "ochre")
    crates(w, w.at(-150, -262, 0, 3), 9, 7)
    lights(w, ((-204, -250, 0), (-170, -240, 0.1), (-136, -238, 0), (-100, -262, 0.9)))
    w.put("tent", w.at(-240, -130, 0, 8) @ Matrix.Scale(1.6, 4), "teal")
    w.put("trodden_tent", w.at(-70, -168, 0, 8) @ Matrix.Scale(0.85, 4), "ochre")
    # South-east: the helter-skelter and the coaster.
    w.put("coaster_ride", w.at(168, -112, 20, 24), "red")
    w.put("helter_skelter", w.at(112, -138, 200, 6), "red")
    w.put("tent", w.at(214, -168, 0, 13) @ Matrix.Scale(1.9, 4), "red")
    w.put("trodden_tent", w.at(190, -52, 0, 8) @ Matrix.Scale(0.9, 4), "red")
    # South: the great tent and the swing ride, what a player sees first from there.
    w.put("big_top", w.at(2, -226, 8, 21) @ Matrix.Scale(1.15, 4), "red")
    w.put("swing_ride", w.at(-54, -250, 0, 8) @ Matrix.Scale(0.62, 4), "teal")
    w.put("big_top", w.at(186, 150, -38, 21) @ Matrix.Scale(1.15, 4), "teal")
    # Each of the three quarters has its mast, the highest that people build here, with strings of lamps up to it: 80 studs.
    for x, y, color in ((-140, -205, "red"), (150, -190, "teal"), (-130, 140, "ochre")):
        w.put("fair_mast", w.at(x, y, pick.uniform(0, 70), 4) @ Matrix.Scale(1.25, 4), color)
        for far, way in ((62, 0.4), (70, 2.6), (58, 4.5)):
            end = (x + far * math.cos(way), y + far * math.sin(way))
            high, low = w.at(x, y, 0, 1) @ Vector((0, 0, 23)), w.at(*end, 0, 1) @ Vector((0, 0, 6))
            w.bar("slate", "steel", low - Z * 6.4, low, 0.34)
            bulbs(w, high, low, 3.0)
    w.put("big_top", w.at(-118, 188, 24, 21) @ Matrix.Scale(1.15, 4), "teal")
    w.put("ferris_wheel", w.at(140, -228, -14, 10) @ Matrix.Scale(1.2, 4), "red")
    # North: where the showmen live, and the big top that was trodden flat.
    w.put("trodden_tent", w.at(-100, 196, 0, 16) @ Matrix.Scale(2.125, 4), "red")
    w.put("tent", w.at(-176, 128, 0, 9) @ Matrix.Scale(1.7, 4), "teal")
    for i, (x, y, t) in enumerate(((-140, 172, 15), (-160, 196, 40), (60, 214, -20), (92, 196, -62), (-222, -62, 80), (230, -108, 110))):
        f = w.at(x, y, t, 6)
        w.put("caravan", f @ FLAT if i in (1, 4) else f, ("red", "teal", "ochre")[i % 3])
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
