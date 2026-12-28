"""The Other Side: the second Forbidden shield. A round mirror in a wreath of thorns shows a moon that isn't there.

Justin approved the shape on 2026-12-22: it lies flat on any side of a mech, its shards only float, and it breaks apart when the shield
goes down, so that every shard shows a sky of its own. It is a showpiece: src/shared/OtherMirror.luau moves its bones. The outlines
of the shards are in ForbiddenShield2.json."""

import json
import math
import os

import numpy as np
from mathutils import Matrix, Vector

from kit import skies
from kit.block import BOTTOM, on
from kit.bones import object_from
from kit.kit import box, frame
from kit.moving import ring
from kit.panel import pad
from parts.ForbiddenThruster2 import Showpiece, block, low_model, nut

GRADE = "Forbidden"
# The mirror's paint is the color of its moon, and the skies of the shards are shares of white.
COLORS = ("#dcf6e2", "#ffffff", "#4c5355", "#4c5355", "#b4ffa0")
MATERIALS = {"Primary": "SmoothPlastic", "Secondary": "SmoothPlastic"}
GLOW = "#8ce058"
SIZE = (14, 14, 14)
# Shares of a channel's paint: the housing is darker than the claws, and the glass has silver edges with green sides.
DARK, SILVER, SEAM = (0.13, 0.12, 0.12), (0.58, 0.36, 0.86), (0.35, 0.8, 0.25)
# What stands out from the housing: its louvers, ribs and feet, and the works of the claws.
IRON, WORN = (0.42, 0.42, 0.42), (0.75, 0.75, 0.75)
# The mirror is a piece of a ball this big, whose top is this high in the block.
ROUND, TOP = 9.5, -2.65
FRAMES = 6
SKIES = [skies.lights, skies.stars, skies.storm, skies.dusk, skies.day]

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ForbiddenShield2.json")) as f:
    SHARDS = [np.array(outline) for outline in json.load(f)["shards"]]

# From the mirror's own axes, seen from the front with z toward the viewer, to the block: out of the mech is up.
PLACE = Matrix.Translation((0, 0, TOP)) @ Matrix.Rotation(math.pi, 4, "Z")


def dome(x, y, high=0.0):
    p = np.array([x, y, math.sqrt(ROUND**2 - x * x - y * y)])
    return p * (1 + high / ROUND) - np.array([0, 0, ROUND])


def middle(outline):
    return outline.mean(0)


def frame_place(i):
    a = math.tau * (i + 0.5) / FRAMES
    return dome(5.55 * math.sin(a), 5.55 * math.cos(a))


PLACES = {f"Shard{i + 1}": tuple(PLACE @ Vector(dome(*middle(s)))) for i, s in enumerate(SHARDS)}
PLACES.update({f"Frame{i + 1}": tuple(PLACE @ Vector(frame_place(i))) for i in range(FRAMES)})


def linear(paint):
    c = np.array([int(paint[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class Flat:
    """The flat face of one shard: its points on the plane, in the block's axes."""

    def __init__(self, outline):
        self.mid = middle(outline)
        out = dome(*self.mid)
        self.out = (out + [0, 0, ROUND]) / ROUND
        self.at = out

    def points(self, flat, high):
        """2D points of the mirror, put on the shard's plane at this height."""
        flat = np.asarray(flat, float).reshape(-1, 2)
        d = flat - self.mid
        z = -(d @ self.out[:2]) / self.out[2]
        p = np.column_stack([d, z]) + self.at + self.out * high
        return np.array([PLACE @ Vector(q) for q in p])


def smaller(outline, by):
    mid = middle(outline)
    d = outline - mid
    return mid + d * (1 - by / np.linalg.norm(d, axis=1, keepdims=True))


def pane(channel, shard, bone, outline, look, paint, high, back, error, smallest):
    tris, shades = skies.glass(outline, middle(outline), look, error, smallest)
    if back:
        tris, shades = tris[:, ::-1], shades[:, ::-1]
    p = shard.points(tris, high)
    # Triangles next to each other share their points, so that each shard is one smooth pane.
    key = np.round(np.column_stack([p, shades.reshape(-1, 3)]), 4)
    _, first, where = np.unique(key, axis=0, return_index=True, return_inverse=True)
    share = np.clip(shades.reshape(-1, 3)[first] / linear(paint), 0, 1)
    n = len(first)
    return object_from(channel, p[first], where.reshape(-1, 3), np.zeros((n, 1), int), np.ones((n, 1)), [bone], share)


def well(rows=13, sides=72):
    """Cold light that winds into the housing. It only shows when the mirror is broken."""
    far = np.linspace(0.6, 4.85, rows)
    points, shades = [], []
    for r in far:
        a = np.arange(sides) * math.tau / sides
        # The lines between the points follow the whirl, so its streaks stay thin.
        b = a - 0.5 * r
        points.append(np.column_stack([r * np.cos(b), r * np.sin(b), np.full(sides, -6.28)]))
        streak = skies.clouds(np.cos(a) * 3.2, np.sin(a) * 3.2, r * 0.22)
        light = np.clip((streak - 0.42) * 2.6, 0, 1) ** 1.3 * 0.75 + 0.55 * (r / 4.85) ** 7 + 0.6 * math.exp(-r)
        shades.append(np.clip(np.column_stack([light**1.5, light, light**1.7]), 0.012, 1))
    n = np.arange(sides)
    faces = []
    for k in range(len(far) - 1):
        low, high = k * sides, (k + 1) * sides
        for i, j in zip(n, (n + 1) % sides):
            faces += [(low + i, high + i, high + j), (low + i, high + j, low + j)]
    count = sides * len(far)
    return object_from("Glow", np.concatenate(points), faces, np.zeros((count, 1), int), np.ones((count, 1)), ["Root"], np.concatenate(shades))


class Mirror(Showpiece):
    def finish(self):
        extra = []
        for i, outline in enumerate(SHARDS):
            bone, shard, face = f"Shard{i + 1}", Flat(outline), smaller(outline, 0.13)
            mid = shard.mid

            def whole(q):
                return skies.moon((q - [-0.4, 0.2]) * 0.105)

            def own(sky):
                return lambda q: sky((q - mid) * 0.34 + 0.02)

            extra.append(pane("Primary", shard, bone, face, whole, COLORS[0], 0.17, False, 0.018 if self.far else 0.016, 0.08))
            if not self.far:
                # Behind the mirror's moon waits the shard's own sky, and there is another one on its back.
                extra.append(pane("Secondary", shard, bone, face, own(SKIES[i % 5]), COLORS[1], 0.11, False, 0.04, 0.1))
                extra.append(pane("Secondary", shard, bone, smaller(outline, 0.2), own(SKIES[(i + 2) % 5]), COLORS[1], -0.2, True, 0.1, 0.4))
            # The silver edge around it, and its sides, green from the light below.
            n = len(outline)
            loops = [shard.points(face, 0.17), shard.points(outline, 0.03), shard.points(smaller(outline, 0.2), -0.2)]
            for k, shade in ((0, SILVER), (1, SEAM)):
                points = np.concatenate(loops[k : k + 2])
                quads = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
                faces = [t for a, b, c, d in quads for t in ((a, c, b), (a, d, c))]
                extra.append(object_from("Detail", points, faces, np.zeros((2 * n, 1), int), np.ones((2 * n, 1)), [bone], np.tile(shade, (2 * n, 1))))
        self.glass = [*extra, well(5, 24) if self.far else well()]
        objects, removed = super().finish()
        facets(objects)
        return objects, removed


def facets(objects):
    """The wreath and the claws are cut steel: every bend in them is an edge."""
    for o in objects:
        if o.name.startswith("Accent"):
            o.data.set_sharp_from_angle(angle=math.radians(9))
        elif o.name.startswith("Hardware"):
            o.data.set_sharp_from_angle(angle=math.radians(16))


def rim(k, more=0.0):
    """The corner number k of the wreath's inner edge, which has twelve, or a spot this much further out."""
    a, r = math.tau * k / 12, (4.95 if k % 2 else 5.25) + more
    return np.array([r * math.sin(a), r * math.cos(a)])


def lay(q, high):
    """A spot on the wreath, `high` over the dome under it."""
    return PLACE @ Vector(dome(q[0], q[1], high))


def wreath(p, i):
    """One of six pieces of the wreath: a bent steel plate with two long thorns that lean to one side, a ridge along its middle that is
    worn bright, and a rivet at each end. It stays clear of the claws, also where the game turns it by a quarter against them."""
    first, inner, outer = 2 * i, [], []
    ends = {first: first + 1, first + 2: first + 1}

    def spot(k, more):
        near = ends.get(k)
        return rim(k, more) if near is None else rim(k, more) * 0.95 + rim(near, more) * 0.05

    for k in range(first, first + 3):
        inner.append(spot(k, 0.1))
        outer.append(spot(k, 0.45 if k in ends else 0.72))
        if k < first + 2:
            a, b = rim(k, 0.8), rim(k + 1, 0.8)
            m = (a + b) / 2
            # As long as the block allows. The ones toward its corners can be longer.
            way = m / np.linalg.norm(m)
            far = min(7.5, 6.72 / np.abs(way).max())
            tip = np.clip(way * far + np.array([-way[1], way[0]]) * 0.5, -6.5, 6.5)
            outer += [m * 0.86 + a * 0.14, tip, m * 0.86 + b * 0.14]
    outline = [tuple(q) for q in inner + outer[::-1]]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
        outline.reverse()
    bone = f"Frame{i + 1}"
    with p.on_bone(bone):
        bm = p.mesh["Accent"]
        p.slab("Accent", Matrix.Identity(4), outline, 0.62, 0.14)
        bm.verts.ensure_lookup_table()
        for v in bm.verts:
            # The thorns stand up from the mirror, so they catch the light.
            far = math.hypot(v.co.x, v.co.y)
            lift = 0.55 * max(0, far - 5.9) ** 1.3
            flat = min(1, 6.6 / far)
            v.co = PLACE @ Vector(dome(v.co.x * flat, v.co.y * flat, v.co.z) + [v.co.x * (1 - flat), v.co.y * (1 - flat), lift])

        def along(t, more):
            """A spot along the piece, from one end to the other. Its ends lie a little further in than its middle."""
            k = t * 2
            a, b = (spot(first, more), spot(first + 1, more + 0.02)) if k <= 1 else (spot(first + 1, more + 0.02), spot(first + 2, more))
            return a + (b - a) * (k if k <= 1 else k - 1)

        def ridge(channel, steps, half, low, high):
            rings = []
            for t, share in steps:
                h = low + (high - low) * share
                rings.append([lay(along(t, 0.38 - half * share), low), lay(along(t, 0.38), h), lay(along(t, 0.38 + half * share), low)])
            p.loft(channel, Matrix.Identity(4), rings)

        ridge("Accent", [(0.1, 0.3), (0.2, 1), (0.5, 1), (0.8, 1), (0.9, 0.3)], 0.27, 0.56, 0.88)
    with p.on_bone(bone, SILVER):
        # Bare metal along the ridge, in uneven pieces, and never the same on two of them.
        for a, b in (((0.2, 0.41), (0.47, 0.52), (0.63, 0.8)), ((0.24, 0.31), (0.37, 0.6), (0.7, 0.8)))[i % 2]:
            steps = [(a, 0.7), (0.5, 1), (b, 0.7)] if a < 0.5 < b else [(a, 0.7), (b, 0.7)]
            ridge("Detail", steps, 0.07, 0.8, 0.92)
        for t in (0.045, 0.955):
            q = along(t, 0.3)
            out = (PLACE.to_3x3() @ Vector(dome(*q, 1) - dome(*q))).normalized()
            u = out.cross(Vector((q[1], q[0], 0.3))).normalized()
            nut(p, frame(lay(q, 0.62), u, out.cross(u)), 0, 0, 0.17)


def lathe(p, channel, line, sides):
    """A round piece around the middle, from (radius, height) points. It is a ring if it ends where it starts."""
    p.turned(channel, (0, 0, -7), (0, 0, -6), [(z, r) for r, z in line], sides)


def housing(p):
    """What the mirror floats over: a stepped ring with louvers under the light, clips over the light, and ribs and feet below."""
    low, n = Matrix.Translation((0, 0, -7)), 24 if p.far else 36
    if p.far:
        lathe(p, "Hardware", [(2.6, 1.2), (3.6, 0.55), (3.6, 0.1), (3.46, 0), (2.59, 0), (2.45, 0.45), (1.85, 0.45), (1.75, 0)], 16)
    else:
        pad(p, on(BOTTOM, 7.0), 3.6, 1.2)
    with p.on_bone(shade=DARK):
        line = [(4.7, 0.25), (6.52, 0.25), (6.7, 0.38), (6.7, 0.48), (6.3, 0.56), (6.3, 0.88), (6.64, 0.93), (6.6, 1.03), (4.7, 1.06), (4.7, 0.25)]
        lathe(p, "Hardware", line, n)
        lathe(p, "Hardware", [(4.9, 1.0), (6.05, 1.0), (6.05, 1.55), (5.85, 1.75), (4.9, 1.75), (4.9, 1.0)], n)
        lathe(p, "Hardware", [(4.9, 0.25), (4.9, 0.58)], n)
    if p.far:
        lathe(p, "Glow", [(6.0, 1.0), (6.42, 1.0), (6.4, 1.36), (6.0, 1.36), (6.0, 1.0)], n)
    else:
        ring(p, "Glow", low, 6.42, 6.0, 1.0, 1.36, 40, 0.1)
    p.turned("Glow", (0, 0, -6.35), (0, 0, -6.1), [(0, 0.7), (1, 0.4)] if p.far else [(0, 0.7), (0.6, 0.6), (1, 0.3)], 8 if p.far else 16)
    for i in range(6):
        turn = low @ Matrix.Rotation(math.tau * i / 6, 4, "Z")
        with p.on_bone(shade=IRON):
            for k in range(5):
                # Slats that stand at a slant in the groove under the light.
                m = turn @ Matrix.Rotation((k - 2) * 0.145, 4, "Z") @ Matrix(((0, 0, 1, 6.22), (1, 0, 0, 0), (0, 1, 0, 0.72), (0, 0, 0, 1)))
                block(p, "Hardware", m, [(-0.3, -0.19), (0.04, -0.19), (0.3, 0.19), (-0.04, 0.19)], 0.4, 0.04)
            for s in (-1, 1):
                # A clip over the light, twelve in all, from the lip under it to the ring over it.
                m = turn @ Matrix.Rotation(s * 0.165, 4, "Z") @ Matrix(((0, 0, 1, 5.95), (1, 0, 0, 0), (0, 1, 0, 1.2), (0, 0, 0, 1)))
                block(p, "Hardware", m, box(-0.17, -0.22, 0.17, 0.3), 0.58, 0.07)
        with p.on_bone(shade=WORN):
            # Ribs below, from the pad to the edge.
            rib = turn @ Matrix.Rotation(math.pi, 4, "X")
            block(p, "Hardware", rib, [(3.3, -0.36), (6.2, -0.22), (6.2, 0.22), (3.3, 0.36)], -0.03, 0.06, -0.3)
            for s in (-1, 1):
                block(p, "Hardware", rib @ Matrix.Rotation(s * 0.262, 4, "Z"), box(3.45, -0.13, 6.3, 0.13), -0.1, 0.04, -0.3)
        with p.on_bone(shade=SILVER):
            for s in (-1, 1):
                nut(p, turn @ Matrix.Rotation(s * 0.165, 4, "Z") @ Matrix(((0, 0, 1, 6.52), (1, 0, 0, 0), (0, 1, 0, 1.22), (0, 0, 0, 1))), 0, 0, 0.13)
                nut(p, turn @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Rotation(s * 0.131, 4, "Z") @ Matrix.Translation((0, 0, -0.25)), 5.72, 0, 0.2)
    with p.on_bone(shade=WORN):
        # A flat ring around the pad ties the ribs together.
        lathe(p, "Hardware", [(4.75, 0.3), (4.78, 0.12), (5.12, 0.12), (5.15, 0.3), (4.75, 0.3)], n)


def claw(p, i):
    """One of six claws that hold the mirror without touching it, in three segments: a shoulder that is bolted to the housing, a hinge
    with a round pin, and a finger that curves over the glass and is pushed by a small piston. From the mech up, x points out."""
    turn = Matrix.Translation((0, 0, -7)) @ Matrix.Rotation(math.tau * (i + 0.5) / 6, 4, "Z")
    upright = lambda y: turn @ Matrix(((1, 0, 0, 0), (0, 0, -1, y), (0, 1, 0, 0), (0, 0, 0, 1)))
    hinge, n = (6.48, 2.02), 8 if p.far else 12

    def across(channel, r, z, a, b, steps, sides=n):
        p.turned(channel, turn @ Vector((r, a, z)), turn @ Vector((r, b, z)), steps, sides)

    # The shoulder and its foot under the housing.
    shoulder = [(5.7, 0.5), (6.84, 0.5), (6.84, 1.2), (6.7, 1.62), (6.12, 1.62), (5.7, 1.3)]
    if p.far:
        block(p, "Hardware", upright(0.62), shoulder, 1.24)
    else:
        p.slab("Hardware", upright(0.62), shoulder, 1.24, 0.09, both=True)
    with p.on_bone(shade=IRON):
        block(p, "Hardware", turn, box(5.35, -0.78, 6.78, 0.78, 0.0 if p.far else 0.2), 0.52, 0.05, 0.12)
    with p.on_bone(shade=WORN):
        block(p, "Hardware", turn, box(5.6, -0.52, 6.5, 0.52), 0.2, 0.05, 0.02)
    cheek = [(6.08, 1.5), (6.88, 1.5), (6.93, 2.0), (6.74, 2.38), (6.26, 2.38), (6.08, 2.05)]
    for y in (0.57, -0.4):
        block(p, "Hardware", upright(y), cheek, 0.17, 0.04)
    with p.on_bone(shade=IRON):
        across("Hardware", *hinge, -0.38, 0.38, [(0, 0.38), (1, 0.38)] if p.far else [(0, 0.38), (0.3, 0.38), (0.36, 0.33), (0.64, 0.33), (0.7, 0.38), (1, 0.38)])
    # The finger: armor with a ridge on its back, which gets thinner toward the tip.
    steps = [(2.16, 6.2, 6.76, 0.33), (2.6, 6.17, 6.88, 0.5), (3.4, 6.12, 6.9, 0.52), (4.1, 5.98, 6.7, 0.44), (4.75, 5.72, 6.36, 0.34), (5.3, 5.4, 5.9, 0.24)]

    def section(z, a, b, w, more=0.0):
        a, b, w = a - more, b + more, w + more
        m = a + (b - a) * 0.4
        return [turn @ Vector(q) for q in ((a, -w * 0.6, z), (m, -w, z), (b, -w * 0.24, z + 0.05), (b, w * 0.24, z + 0.05), (m, w, z), (a, w * 0.6, z))]

    p.loft("Hardware", Matrix.Identity(4), [section(*q) for q in steps])
    for y, way in ((0.51, 1), (-0.51, -1)):
        # Side plates on the finger, over the hinge.
        flank = [(6.2, 2.62), (6.62, 2.55), (6.72, 3.3), (6.5, 3.85), (6.16, 3.7)]
        block(p, "Hardware", upright(y + 0.06 * way + 0.06), flank, 0.12, 0.03)
    with p.on_bone(shade=SILVER):
        # The tip is worn bright.
        tip = [(5.0, 5.58, 6.15, 0.3), (5.3, 5.4, 5.9, 0.24), (5.8, 5.12, 5.24, 0.06)]
        p.loft("Detail", Matrix.Identity(4), [section(*q, 0.05) for q in tip])
        across("Detail", *hinge, -0.64, 0.6, [(0, 0.2), (1, 0.2)] if p.far else [(0, 0.17), (0.05, 0.23), (0.95, 0.23), (1, 0.17)], 6 if p.far else 10)
        for y in (-0.34, 0.34):
            nut(p, turn @ frame((6.84, y, 0.86), (0, 1, 0), (0, 0, 1)), 0, 0, 0.14)
        # The rod of the piston.
        p.turned("Detail", turn @ Vector((6.5, 0.76, 2.2)), turn @ Vector((6.5, 0.7, 3.42)), [(0, 0.085), (1, 0.085)], 4 if p.far else 8)
    with p.on_bone(shade=IRON):
        a, b = turn @ Vector((6.5, 0.77, 0.98)), turn @ Vector((6.5, 0.755, 2.35))
        p.turned("Hardware", a, b, [(0, 0.15), (1, 0.15)] if p.far else [(0, 0.12), (0.06, 0.15), (0.8, 0.14), (0.82, 0.17), (0.96, 0.17), (1, 0.12)], 6 if p.far else 10)
        for r, z, y in ((6.5, 0.98, 0.58), (6.5, 3.42, 0.46)):
            across("Hardware", r, z, y, 0.9, [(0, 0.2), (1, 0.18)], 6 if p.far else 8)


def build(far=False):
    p = Mirror("ForbiddenShield2", SIZE, PLACES, seed=5)
    p.far = far
    housing(p)
    for i in range(6):
        claw(p, i)
    for i in range(FRAMES):
        wreath(p, i)
    return p


def light(objects):
    """What every mech carries: the whole mirror. Only the full one can break."""
    made = low_model(objects, build(far=True))
    facets(made)
    return made
