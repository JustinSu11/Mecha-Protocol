"""Sanctuary, set Heaven's Gate: a round gate that stands open around a small sun, with two gold rings floating over it.

Justin approved the preview on 2026-12-22. Made from scratch together with its effect, not from the older shields."""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from kit.kit import Part, frame
from kit.scratch import arc, rim, wander

GRADE = "God"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 10500
COLORS = ("#ddd8cc", "#8d867a", "#b98a2e", "#17191c", "#6b5b34")
# Roblox draws Neon with much more contrast by day, so a warm gold starts out pink.
GLOW = "#ff9676"

TAU = math.tau
Z = Vector((0, 0, 1))


def around(a):
    """The directions out and along the ring at this angle."""
    return Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))


def shade(point, _facing):
    """The iron foot has the paint of the leaves, but almost black."""
    # The ribs and the cover under the foot are a little lighter than the floor between them, so they can be told apart.
    if point.z < -6.75 and point.length < 8.6 and math.hypot(point.x, point.y) < 5.0:
        return 0.2
    return 0.06 if point.z < -3.28 and point.length > 3.4 or point.z < -4.6 else 0.45 + 0.55 * min(1, max(0, (point.z + 3.4) / 0.7))


def glow(point, _facing):
    """The sun is brightest in the middle, and the light in the gaps of the gate fades toward the rim."""
    r = math.hypot(point.x, point.y)
    if r < 2.2:
        spots = min(1, max(0, (wander(point, 1.5) - 0.36) / 0.3))
        return 0.38 + 0.62 * spots
    return max(0.25, 0.85 - 0.22 * (r - 4.2))


def ring_paint(point, _facing):
    """The rings are stone with gold between it. The gold is a share of the stone's paint, so a ring stays one mesh."""
    r = math.hypot(point.x, point.y)
    big = point.z < -1.3
    middle, wide = (5.55, 0.7) if big else (3.2, 0.5)
    stone = r > middle - wide * 0.12 and abs(point.z - (-1.7 if big else -0.9)) > 0.15 or r > middle + wide / 2 + 0.03
    return 1.0 if stone else (0.62, 0.36, 0.05)


SHADES = {"Secondary": shade, "Glow": glow, "Primary.HaloA": ring_paint, "Primary.HaloB": ring_paint}


def gate(p):
    """Eight blocks of stone, low at the rim and high at the throat, with light in the gaps between them."""
    half = TAU / 16 - 0.06
    for i in range(8):
        a = TAU * i / 8
        out, along = around(a)
        rings = []
        for k in range(9):
            q = a - half + 2 * half * k / 8
            e = 0.1 if k in (0, 8) else 0
            outline = [(6.75 - e, -5.0 + e), (6.8 - e, -4.2 - e), (6.35 - e, -3.6 - e), (5.75, -3.45 - e)]
            outline += [(5.45, -2.9 - e), (4.5, -2.35 - e), (4.05 + e, -2.6 - e), (4.0 + e, -4.9 + e)]
            rings.append([(math.cos(q) * r, math.sin(q) * r, z) for r, z in outline])
        p.loft("Primary", frame((0, 0, 0), (1, 0, 0), (0, 1, 0)), rings)
        gap, _ = around(a + TAU / 16)
        p.horn("Glow", [gap * 4.4 - Z * 3.1, gap * 5.5 - Z * 3.55, gap * 6.4 - Z * 4.25], [0.2] * 3, 6)
        plate = [(-0.95, 0), (0.95, 0), (0.55, 0.42), (-0.55, 0.42)]
        p.slab("Accent", frame(out * 6.0 - Z * 3.62, along, -out), plate, 0.3, 0.08)
        ray = [(-0.34, 0), (0.34, 0), (0.24, 0.5), (0, 0.95), (-0.24, 0.5)]
        p.slab("Accent", frame(out * 5.14 - Z * 2.57, along, -out), ray, 0.32, 0.07)
        # A keystone floats over each gap.
        side = Vector((-gap.y, gap.x, 0))
        tilt = (gap * 0.85 - Z * 0.52).normalized()
        key = [(0, 0.16), (0.9, 0), (1.15, 0.42), (0.9, 0.84), (0, 0.68)]
        p.slab("Accent", frame(gap * 6.05 - Z * 3.75 - side * 0.42, tilt, side), key, 0.5, 0.1)


def iris(p):
    """Twelve leaves, open around the sun."""
    for i in range(12):
        a = TAU * i / 12
        points, wide = [], []
        for k in range(6):
            q = k / 5
            out, _ = around(a + q * 0.8)
            points.append(out * (3.6 - q) - Z * (2.75 + 0.55 * q))
            wide.append(out - Z * 0.4)
        p.bent("Secondary", points, [1.4, 1.5, 1.35, 1.1, 0.7, 0.25], 0.14, wide)


def halo(p, r, z, count, wide):
    for i in range(count):
        a = TAU * i / count
        half = TAU / count / 2
        out, along = around(a)
        arc(p, "Primary", r - wide / 2, r + wide / 2, a - half * 0.93, a + half * 0.93, z - 0.14, z + 0.14, 0.08, 4)
        arc(p, "Primary", r - wide * 0.1, r + wide / 2 + 0.1, a - half * 0.5, a + half * 0.5, z - 0.24, z + 0.24, 0.1, 3)
        tooth = [(-0.24, 0), (0.24, 0), (0, 0.75)]
        p.slab("Primary", frame(out * (r - wide / 2 + 0.08) + Z * (z - 0.1), along, -out), tooth, 0.2, 0.05, both=True)


# The top of a petal from its foot to its throat, as (out, up).
SKIN = [(6.75, -5.0), (6.8, -4.2), (6.35, -3.6), (5.75, -3.45), (5.45, -2.9), (4.5, -2.35)]
# The new small pieces get no soft edge, which would triple their triangles. They join their channel when it is done.
EXTRA = "~extra"


def on(part, t):
    """A spot on one stretch of a petal's top, and the way it faces."""
    (r0, z0), (r1, z1) = SKIN[part], SKIN[part + 1]
    n = Vector((z1 - z0, r0 - r1)).normalized()
    return Vector((r0 + (r1 - r0) * t, z0 + (z1 - z0) * t)), n


def spot(a, at, lift=0.0):
    point, n = at
    out, _ = around(a)
    return out * (point.x + n.x * lift) + Z * (point.y + n.y * lift)


def skin(p, channel, q0, q1, path, high, low=-0.06, steps=5, cut=0.07):
    """A curved plate that lies on a petal, from angle q0 to q1. The path lists spots from `on`, going up."""
    rings = []
    edge = cut / 6.0
    angles = [(q0, -cut)] + [(q0 + edge + (q1 - q0 - 2 * edge) * k / steps, 0) for k in range(steps + 1)] + [(q1, -cut)]
    for q, drop in angles:
        under = [spot(q, at, low) for at in path]
        over = []
        for i, at in enumerate(path):
            point, n = at
            way = (path[-1][0] - path[0][0]).normalized()
            moved = point + way * (cut if i == 0 else -cut if i == len(path) - 1 else 0)
            over.append(spot(q, (moved, n), high + drop))
        rings.append([tuple(v) for v in under + over[::-1]])
    p.loft(channel, Matrix.Identity(4), rings)


def stud(p, a, at, lift, r=0.14):
    """A rivet head that stands on a petal."""
    p.turned("Accent" + EXTRA, spot(a, at, lift - 0.08), spot(a, at, lift + 0.1), [(0, r), (0.6, r), (1, r * 0.55)], 6)


def marked(p, names, mark, make):
    """Marks what `make` adds to these meshes, as `keep` or `ornament` for the far model."""
    before = {c: len(p.mesh[c].faces) for c in names}
    make()
    for c in names:
        bm = p.mesh[c]
        layer = bm.faces.layers.int.get(mark) or bm.faces.layers.int.new(mark)
        bm.faces.ensure_lookup_table()
        for face in bm.faces[before[c] :]:
            face[layer] = 1


def petals(p):
    """What lies on each block of the gate: a stepped plate, a gold rim with rays, a louver, rivets and a hinge."""
    half = TAU / 16 - 0.06
    white, gold, dark = "Primary" + EXTRA, "Accent" + EXTRA, "Secondary" + EXTRA
    for i in range(8):
        a = TAU * i / 8
        out, along = around(a)

        def plates():
            # The stepped inner plates, on the face and on the slope above.
            skin(p, white, a - half * 0.6, a + half * 0.6, [on(0, 0.6), on(0, 1), on(1, 0.93)], 0.18)
            skin(p, white, a - half * 0.66, a + half * 0.66, [on(4, 0.05), on(4, 0.93)], 0.16)

        def rim_and_slits():
            skin(p, gold, a - half * 0.94, a + half * 0.94, [on(0, 0.03), on(0, 0.46)], 0.14, steps=6, cut=0.05)
            for t in (0.2, 0.47, 0.74):
                skin(p, dark, a - half * 0.3, a + half * 0.3, [on(1, t - 0.07), on(1, t + 0.07)], 0.235, 0.12, 2, 0.02)
            # The frame of the louver, at both ends of the slits.
            for side in (-1, 1):
                skin(p, gold, a + side * half * 0.36 - 0.016, a + side * half * 0.36 + 0.016, [on(1, 0.08), on(1, 0.86)], 0.27, 0.12, 1, 0.02)

        def small():
            # Rays cut into the rim, fanning from its middle.
            for k in range(-4, 5):
                if k == 0:
                    continue
                q = a + half * 0.2 * k
                top = 0.43 if k % 2 else 0.33
                low = [spot(q - k * 0.0012 + s * 0.006, on(0, 0.07), 0.175) for s in (-1, 1)]
                high = [spot(q + k * 0.004 + s * 0.006, on(0, top), 0.175) for s in (1, -1)]
                sink = out * -0.1
                p.loft(dark, Matrix.Identity(4), [[tuple(v + sink) for v in low + high], [tuple(v) for v in low + high]])
            for side in (-1, 1):
                stud(p, a + side * half * 0.8, on(0, 0.75), 0.0)
                stud(p, a + side * half * 0.8, on(2, 0.5), 0.0)
                stud(p, a + side * half * 0.5, on(4, 0.3), 0.16, 0.12)

        def hinge():
            at = out * 6.66 - Z * 5.12
            p.turned(gold, at - along * 0.85, at + along * 0.85, [(0, 0.17), (1, 0.17)], 6)
            for side in (-1, 0, 1):
                mid = at + along * side * 0.62
                p.turned(gold, mid - along * 0.19, mid + along * 0.19, [(0, 0.2), (0.15, 0.27), (0.85, 0.27), (1, 0.2)], 6)
            # The leaf of the hinge, up onto the petal.
            for side in (-1, 1):
                q = a + side * 0.62 / 6.7
                skin(p, gold, q - 0.028, q + 0.028, [on(0, -0.02), on(0, 0.2)], 0.2, -0.1, 1, 0.03)

        marked(p, (white,), "keep", plates)
        marked(p, (gold, dark), "keep", rim_and_slits)
        marked(p, (gold, dark), "ornament", small)
        hinge()


def machinery(p):
    """Between the gate and its foot: a piston under each petal, a dark gear ring and a gold cable around."""
    dark, gold = "Secondary" + EXTRA, "Accent" + EXTRA
    for i in range(8):
        a = TAU * i / 8
        out, along = around(a)
        low, high = out * 5.98 - Z * 6.08, out * 6.36 - Z * 4.96
        mid = low.lerp(high, 0.6)

        def ram():
            p.turned(dark, low, mid, [(0, 0.27), (0.1, 0.34), (0.82, 0.34), (0.84, 0.41), (1, 0.41)], 8)
            p.turned(gold, low.lerp(high, 0.55), high, [(0, 0.19), (0.82, 0.19), (0.84, 0.27), (1, 0.27)], 6)

        marked(p, (dark, gold), "keep", ram)
        for end, inward in ((low, 5.35), (high, 5.6)):
            p.slab(dark, frame(out * inward + Z * (end.z - 0.18), along, -out), [(-0.5, -0.12), (0.5, -0.12), (0.36, inward - 6.5), (-0.36, inward - 6.5)][::-1], 0.3, 0.07)
        # A block between two pistons holds the cable.
        gap, side = around(a + TAU / 16)
        p.slab(dark, frame(gap * 5.15 - Z * 5.9, side, gap), [(-0.6, 0), (0.6, 0), (0.6, 0.7), (-0.6, 0.7)], 0.85, 0.14)
        p.turned(gold, gap * 5.8 - Z * 5.42 - side * 0.3, gap * 5.8 - Z * 5.42 + side * 0.3, [(0, 0.2), (0.2, 0.27), (0.8, 0.27), (1, 0.2)], 8)
        for k in (-1, 1):
            b, _ = around(a + k * 0.18)
            p.turned(dark, b * 5.1 - Z * 5.52, b * 5.62 - Z * 5.52, [(0, 0.42), (0.7, 0.42), (0.72, 0.3), (1, 0.3)], 6)

    def cable():
        points = []
        for k in range(32):
            q = TAU * k / 32
            points.append(around(q)[0] * 5.8 - Z * (5.45 + 0.17 * math.cos(8 * q)))
        p.loop(gold, points, 0.13, 6)

    marked(p, (gold,), "keep", cable)


def foot(p):
    """The stepped drum that joins the mech: vents and bolts around it, ribs and a bolted cover below."""
    dark, gold = "Secondary" + EXTRA, "Accent" + EXTRA
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        out, along = around(a)
        # A vent in the side of the foot, under each gap.
        p.slab(dark, frame(out * 6.1 - Z * 6.72, along, Z), [(-0.85, -0.25), (0.85, -0.25), (0.85, 0.27), (-0.85, 0.27)], 0.22, 0.06)

        def slats():
            for k in (-1, 1):
                p.slab(gold, frame(out * 6.3 - Z * (6.71 - k * 0.12), along, Z), [(-0.64, -0.04), (0.64, -0.04), (0.64, 0.04), (-0.64, 0.04)], 0.07, 0.015)

        marked(p, (gold,), "keep", slats)
        for k in (-1, 1):
            b, _ = around(TAU * i / 8 + k * 0.07)
            p.turned(gold, b * 6.12 - Z * 6.7, b * 6.36 - Z * 6.7, [(0, 0.17), (0.7, 0.17), (1, 0.1)], 6)

        def rib():
            a = TAU * i / 8
            out, along = around(a)
            p.slab(dark, frame(out * 3.4 - Z * 6.62, out, -along), [(-1.7, -0.42), (1.7, -0.22), (1.7, 0.22), (-1.7, 0.42)], 0.34, 0.1)
            p.slab(dark, frame(out * 4.6 - Z * 6.62, out, -along), [(-0.45, -0.6), (0.45, -0.6), (0.45, 0.6), (-0.45, 0.6)], 0.36, 0.1)

        marked(p, (dark,), "keep", rib)
        for r in (3.2, 4.6):
            at = around(TAU * i / 8)[0] * r
            p.turned(gold, at - Z * 6.88, at - Z * 7.0, [(0, 0.27), (0.5, 0.27), (1, 0.17)], 6)

    def cover():
        p.turned(dark, (0, 0, -6.6), (0, 0, -6.92), [(0, 2.1), (0.6, 2.1), (1, 1.85)], 20)
        p.turned(gold, (0, 0, -6.86), (0, 0, -6.99), [(0, 0.8), (0.4, 0.8), (1, 0.55)], 12)

    marked(p, (dark, gold), "keep", cover)
    for i in range(8):
        at = around(TAU * (i + 0.5) / 8)[0] * 1.45
        p.turned(gold, at - Z * 6.86, at - Z * 7.0, [(0, 0.2), (0.6, 0.2), (1, 0.13)], 6)


def joined(p, finish):
    """Finishes the part, then puts the pieces without a soft edge into the mesh of their channel."""
    made, removed = finish()
    # The faces that lie against a petal or the foot can't be seen, so they go. The rings turn, so they hide nothing.
    verts, faces = [], []
    for o in made:
        if "Halo" not in o.name:
            start = len(verts)
            verts += [v.co.copy() for v in o.data.vertices]
            faces += [[start + i for i in f.vertices] for f in o.data.polygons]
    tree = BVHTree.FromPolygons(verts, faces)
    for o in made:
        if o.name.endswith(EXTRA):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.normal_update()
            gone = [f for f in bm.faces if not p._seen(f, tree, 300)]
            removed += sum(len(f.verts) - 2 for f in gone)
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(o.data)
            bm.free()
    by = {o.name: o for o in made}
    for name, o in list(by.items()):
        if name.endswith(EXTRA):
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            by[name.removesuffix(EXTRA)].select_set(True)
            bpy.context.view_layer.objects.active = by[name.removesuffix(EXTRA)]
            bpy.ops.object.join()
            made.remove(o)
    return made, removed


def build():
    p = Part("GodShield", (14, 14, 14), seed=61)
    p.bevel = 0.06
    for channel in ("Primary", "Secondary", "Accent"):
        p.mesh[channel + EXTRA] = bmesh.new()
    p.turned("Secondary", (0, 0, -7), (0, 0, -5.0), [(0.17, 4.9), (0, 5.1), (0, 6.2), (0.3, 6.2), (0.42, 5.5), (1, 5.2)], 40)
    arc(p, "Secondary", 3.0, 5.6, 0, TAU, -5.2, -3.3, 0.3, 48)
    p.turned("Secondary", (0, 0, -5.2), (0, 0, -4.9), [(0, 3.4), (1, 3.2)], 32)
    p.turned("Accent", (0, 0, -6.45), (0, 0, -6.05), rim(5.3, 5.85, 0.4, 0.12), 40)
    for i in range(16):
        out, _ = around(TAU * i / 16)
        p.turned("Accent", out * 5.95 - Z * 6.45, out * 5.95 - Z * 6.2, [(0, 0.2), (0.7, 0.2), (1, 0.13)], 6)
    gate(p)
    arc(p, "Accent", 3.45, 4.15, 0, TAU, -3.1, -2.2, 0.22, 48)
    iris(p)
    p.ball("Glow", (0, 0, -3.3), 1.9, 48)
    # The rings turn against each other in the game, so each is a mesh of its own.
    with p.piece("HaloA"):
        halo(p, 5.55, -1.7, 8, 0.7)
    with p.piece("HaloB"):
        halo(p, 3.2, -0.9, 6, 0.5)
    petals(p)
    machinery(p)
    foot(p)
    finish = p.finish
    p.finish = lambda: joined(p, finish)
    return p
