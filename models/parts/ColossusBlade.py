"""Colossus blade, "Mountain Cleaver", set Living Mountain: a cleaver of dark rock split open like a geode, on a bronze breaker with a flywheel

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Colossus"
PAINTS = {
    "Primary": "#a96a30",
    "Secondary": "#5f7480",
    "Hardware": "#141417",
    "Detail": "#d3d9dc",
    "Copper": "#c96f3c",
    "Gold": "#e8b24a",
    "Ivory": "#d6ece6",
    "Rock": "#43444f",
    "Accent": "#ffffff",
}
MESHES = {
    "Primary.HaloA": [("wheel", ("Gold", "Hardware", "Primary"))],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Gold",))],
    "Detail": [("*", ("Detail", "Rock"))],
    "Primary": [("*", ("Secondary", "Primary", "Ivory", "Accent"))],
    "Secondary": [("*", ("Hardware", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#97ada6"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"edgeline": ((0.0, -0.087, 0.221), None), "hubA": ((-0.062, 0.0, 0.0), None), "hubB": ((0.062, 0.0, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.096, 22.004, 6.204)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    n = np.atleast_2d(np.asarray(_facing, float))
    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    lin = lambda c: ((np.asarray(c, float) / 255 / 2.6 + 0.2157 + 0.055) / 1.055) ** 2.4
    paint = ((np.array([int(GLOW[i : i + 2], 16) for i in (1, 3, 5)]) / 255 + 0.055) / 1.055) ** 2.4
    tone = lambda c: np.clip(lin(c) / paint, 0, 1)
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
    # Crystals: each facet has its own light, and they go deep and dark toward their root.
    face = 0.5 + 0.5 * np.sin(n @ np.array([7.1, 3.3, 5.7]))
    up = np.clip(n @ np.array([0.4, 0.3, 0.87]), 0, 1)
    tip = between(2.2, 5.2, abs(z) + np.maximum(abs(x) - 1.3, 0) * 1.6)
    gem = mix(tone((0, 82, 74)), tone((40, 210, 184)), tip * 0.75 + face * face * 0.45)
    gem = mix(gem, tone((150, 255, 232)), between(0.75, 1.25, face * face + up * up * 0.6 + tip * 0.2) * (0.35 + 0.65 * tip))
    gem = mix(gem, tone((235, 255, 248)), between(0.9, 0.99, np.sin(n @ np.array([4.0, 9.0, 2.0]) + y * 1.7)) * tip)
    # The heart behind them is banded agate, nearly black.
    bands = 0.5 + 0.5 * np.sin((abs(z) * 0.9 + grain(points * np.array([1, 0.4, 1]), 1.2) * 2.2) * 6.28)
    deep = mix(tone((0, 58, 54)), tone((24, 150, 130)), bands**3)
    out = np.where(((abs(x) < 0.3) & (abs(z) < 2.4) & (y > -5.1) & (y < 17.1))[:, None], deep, gem)
    out = np.where(((abs(x) < 0.14) & ((z < -2.9) | ((y > 18.5) & (z < -0.5))))[:, None], tone((215, 255, 245)), out)
    return np.where(((y < -12) & (abs(x) > 1.6))[:, None], tone((90, 250, 220)), out)
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        place = Matrix.Translation(at)
        if turn:
            place = place @ Euler(turn).to_matrix().to_4x4()
        back = place.inverted()
        for made in part.mesh.values():
            for v in made.verts:
                p = place @ v.co
                for i in range(3):
                    half = b.size[i] / 2
                    start = half * 0.62
                    if i == 0 and p.x < 0:
                        p.x = max(p.x, -half)
                    elif over[i] > half and abs(p[i]) > start:
                        p[i] = math.copysign(start + (abs(p[i]) - start) * (half - start) / (over[i] - start), p[i])
                v.co = back @ p


def build():
    F = FLAT
    b = Remake("ColossusBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def yz(y, z, x=0):
        return Vector((x, y, z))

    def plate(q, ch, pts, x0, x1, c=0.1):
        q.slab(ch, frame((x0, 0, 0), Y, Z), pts, x1 - x0, c, both=True)

    def sides(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def on(s, x, y, z):
        return frame((s * x, y, z), Y, Z) if s > 0 else frame((-x, y, z), (0, -1, 0), Z)

    def bolts(q, x, pts, r=0.2, ch="Detail"):
        for s in (1, -1):
            for y, z in pts:
                q.bolt(on(s, x, y, z), 0, 0, 0, r, ch)

    def edge(q, outer, inner, t, ch="Detail"):
        """A ground edge: thick at the inner line, a thin bright line at the outer."""
        q.loft(ch, F, [[(-t, i[0], i[1]), (-0.05, o[0], o[1]), (0.05, o[0], o[1]), (t, i[0], i[1])] for o, i in zip(outer, inner)])

    def rod(q, ch, a, b_, r, n=20):
        spun(q, ch, a, b_, [(0, r * 0.85), (0.02, r), (0.98, r), (1, r * 0.85)], n)

    def collar(q, ch, at, d, r, h, n=20):
        at, d = Vector(at), Vector(d)
        spun(q, ch, at - d * h / 2, at + d * h / 2, [(0, r * 0.86), (0.2, r), (0.8, r), (1, r * 0.86)], n)

    def chunk_(q, ch, pts2, xh, seed, jit=0.3, xin=0.0, both=True):
        """A broken block of rock: the hull of its outline, pulled out to uneven faces on both sides."""
        r = random.Random(seed)
        P = []
        n = len(pts2)
        cy = sum(y for y, z in pts2) / n
        cz = sum(z for y, z in pts2) / n
        for y, z in pts2:
            for s in (1, -1):
                P.append(Vector((s * xh * r.uniform(0.6, 0.8), y + r.uniform(-0.12, 0.12), z)))
        for s in (1, -1):
            for _ in range(5):
                y, z = pts2[r.randrange(n)]
                k = r.uniform(0.2, 0.75)
                P.append(Vector((s * xh * r.uniform(0.9, 1.0), cy + (y - cy) * k + r.uniform(-jit, jit), cz + (z - cz) * k + r.uniform(-jit, jit))))

        def mk(bm):
            vs = [bm.verts.new(v) for v in P]
            res = bmesh.ops.convex_hull(bm, input=vs)
            dead = [g for g in res.get("geom_interior", []) if isinstance(g, bmesh.types.BMVert)]
            if dead:
                bmesh.ops.delete(bm, geom=dead, context="VERTS")

        bm = bmesh.new()
        mk(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    def crystal(q, base, d, L, r, turn=0.0, ch="Glow"):
        base, d = Vector(base), Vector(d).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        ring_ = lambda t, k: [tuple(base + d * L * t + (u * math.cos(TAU * i / 6 + turn) + v * math.sin(TAU * i / 6 + turn)) * r * k) for i in range(6)]
        q.loft(ch, F, [ring_(-0.1, 0.8), ring_(0.62, 1.0), ring_(1.0, 0.03)])

    # ---- the mount and the breaker: a bronze hammer cylinder in a cradle of rock, with a flywheel on both sides
    lug(p, (0, -21.55, 0), (0, -19.7, 0), 1.95)
    p.slab("Hardware", frame((0, -18.7, 0), X, Z), box(-1.9, -4.7, 1.9, 4.7, 0.9), 1.0, 0.2, both=True)
    for x in (-1.35, 1.35):
        for z in (-3.9, -2.0, 2.0, 3.9):
            p.bolt(frame((x, -19.7, z), X, Z), 0, 0, 0, 0.22, "Gold")
    spun(p, "Primary", yz(-18.8, 0), yz(-8.4, 0), [(0, 1.7), (0.03, 2.0), (0.1, 2.0), (0.13, 1.55), (0.87, 1.55), (0.9, 2.05), (0.97, 2.05), (1, 1.7)], 40)
    for y in (-17.0, -16.2, -10.8, -10.0):
        hoop(p, "Hardware", y, y + 0.4, 1.4, 1.85, 0.08, 40)
    for y in (-17.6, -9.0):
        for i in range(10):
            a = TAU * i / 10
            e = Vector((math.cos(a), 0, math.sin(a)))
            spun(p, "Gold", e * 1.9 + Vector((0, y, 0)), e * 2.25 + Vector((0, y, 0)), [(0, 0.2), (0.7, 0.2), (1, 0.1)], 6)
    for d in (1, -1):
        coil(p, "Detail", yz(-18.0, d * 3.55), yz(-10.0, d * 3.55), 0.78, 9, 0.2, 7, 16)
        rod(p, "Hardware", yz(-18.4, d * 3.55), yz(-7.8, d * 3.55), 0.36)
        for y in (-18.1, -9.8):
            collar(p, "Gold", yz(y, d * 3.55), Y, 1.05, 0.5)
        if d > 0:
            chunk_(p, "Rock", [(-18.8, d * 4.5), (-14.6, d * 4.3), (-13.6, d * 5.0), (-15.0, d * 6.0), (-17.8, d * 5.6)], 1.75, 11 + d)
            chunk_(p, "Rock", [(-14.2, d * 4.35), (-9.6, d * 4.45), (-7.6, d * 4.9), (-9.6, d * 5.85), (-12.6, d * 6.0)], 1.7, 17 + d)
        else:
            plate(p, "Hardware", [(-18.4, -4.1), (-8.4, -4.1), (-9.4, -4.9), (-17.4, -4.9)], -1.6, 1.6, 0.2)
        plate(
            p,
            "Primary",
            [(-14.6, d * 4.1), (-13.4, d * 4.1), (-13.0, d * (6.05 if d > 0 else 5.2)), (-14.2, d * (6.05 if d > 0 else 5.2))][::d],
            -1.95,
            1.95,
            0.14,
        )
        bolts(p, 1.95, [(-13.8, d * 4.55), (-13.6, d * (5.5 if d > 0 else 4.85))], 0.22, "Gold")
        for s in (1, -1):
            braid(
                p,
                [
                    (s * 0.9, -18.2, d * 1.7),
                    (s * 1.6, -18.1, d * 2.5),
                    (s * 1.75, -15.5, d * 2.75),
                    (s * 1.7, -10.4, d * 2.55),
                    (s * 1.3, -8.0, d * 2.3),
                    (s * 0.9, -6.8, d * 2.6),
                ],
                0.24,
                "Gold",
                "Copper" if d > 0 else "Hardware",
            )
    w = b.node("wheel", (0, -13.4, 0), None, 0.03)
    for s in (1, -1):
        A = lambda x: Vector((s * x, 0, 0))
        spun(w, "Hardware", A(1.6), A(1.9), [(0, 2.65), (1, 2.65), (1, 2.15), (0, 2.15)], 40)
        spun(w, "Gold", A(1.86), A(1.98), [(0, 2.52), (1, 2.45), (1, 2.3), (0, 2.3)], 40)
        for k in range(5):
            a = TAU * k / 5 + 0.3
            e = Vector((0, math.cos(a), math.sin(a)))
            pipe(w, "Primary", [A(1.78) + e * 0.5, A(1.85) + e * 2.3], lambda t: 0.3 - 0.08 * t, 8, 1)
            spun(w, "Gold", A(1.9) + e * 2.4, A(2.02) + e * 2.4, [(0, 0.18), (1, 0.12)], 6)
        q_ = [(math.cos(a) * r, math.sin(a) * r) for a, r in [(-0.8 + 1.6 * i / 8, 2.15) for i in range(9)] + [(0.8 - 1.6 * i / 8, 1.15) for i in range(9)]]
        w.slab("Primary", frame((1.62 if s > 0 else -1.92, 0, 0), Y, Z), q_, 0.3, 0.06)
        spun(w, "Gold", A(1.3), A(2.05), [(0, 0.75), (0.75, 0.75), (1, 0.5)], 8)
        g = b.node(f"hub{'A' if s > 0 else 'B'}", (0, 0, 0), None, 0)
        crystal(g, (s * 1.96, -13.4, 0), (s, 0, 0), 0.26, 0.42)
    # ---- the collar where the cleaver is set into the breaker
    plate(p, "Hardware", [(-8.4, -4.6), (-6.4, -5.0), (-5.0, -3.6), (-5.0, 2.8), (-6.4, 4.3), (-8.4, 4.4)], -1.6, 1.6, 0.24)
    for s in (1, -1):
        x0, x1 = (1.5, 2.0) if s > 0 else (-2.0, -1.5)
        plate(p, "Primary", [(-8.0, -4.0), (-6.6, -4.3), (-5.5, -3.2), (-5.5, 2.5), (-6.6, 3.7), (-8.0, 3.8), (-7.0, 1.0), (-7.0, -1.2)], x0, x1, 0.12)
        bolts(p, 2.0, [(-6.8, -3.8), (-6.4, -2.0), (-6.4, 0), (-6.4, 2.0), (-6.8, 3.3)], 0.24, "Gold")

    # ---- the mountain: two ranges of dark rock split open along the middle
    upper = [  # outline of each block of the upper range
        [(-5.6, 2.0), (-1.2, 2.4), (-0.8, 3.6), (-2.6, 4.7), (-5.6, 3.9)],
        [(-1.4, 2.4), (4.4, 3.0), (4.8, 3.9), (2.4, 5.8), (0.4, 4.0), (-1.0, 4.1)],
        [(4.2, 3.0), (10.0, 2.7), (10.6, 4.2), (8.0, 4.3), (6.4, 5.95), (4.4, 3.9)],
        [(9.8, 2.7), (15.8, 2.5), (16.6, 4.4), (13.4, 6.05), (12.2, 4.9), (10.4, 5.1)],
        [(15.6, 2.4), (18.6, 1.4), (20.2, 2.4), (20.0, 4.9), (18.8, 5.95), (16.0, 4.9)],
    ]
    for i, o in enumerate(upper):
        chunk_(p, "Rock", o, 1.45, 20 + i)
    chunk_(p, "Rock", [(16.8, -1.0), (19.0, -1.0), (19.9, 0.2), (20.3, 2.6), (19.6, 4.6), (18.0, 2.0)], 1.6, 51)
    # smaller broken stones standing on the flanks and the spine
    r = random.Random(5)
    for k, (y, z, sz) in enumerate(
        (
            (-3.6, 3.3, 1.0),
            (1.8, 3.9, 1.15),
            (7.6, 3.9, 1.2),
            (12.6, 3.8, 1.25),
            (18.4, 3.6, 1.55),
            (18.8, 0.4, 1.1),
            (20.0, 1.8, 0.9),
            (19.0, 3.2, 1.0),
            (18.6, 2.0, 0.9),
            (17.2, 4.4, 0.8),
        )
    ):
        for s in (1, -1):
            base = 1.3
            P = [(y + math.cos(TAU * i / 6 + k) * sz * r.uniform(0.6, 1.15), z + math.sin(TAU * i / 6 + k) * sz * r.uniform(0.5, 0.9)) for i in range(6)]

            def mk(bm, P=P, s=s):
                vs = [bm.verts.new((s * (base - 0.5), a, c)) for a, c in P] + [
                    bm.verts.new((s * r.uniform(1.7, 2.0), y + (a - y) * 0.45, z + (c - z) * 0.45)) for a, c in P[::2]
                ]
                bmesh.ops.convex_hull(bm, input=vs)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

            bm = bmesh.new()
            mk(bm)
            m = bpy.data.meshes.new("t")
            bm.to_mesh(m)
            p.mesh["Rock"].from_mesh(m)
            bpy.data.meshes.remove(m)
            bm.free()
    # ledges: small broken slabs of rock that lie on the flanks
    r = random.Random(12)
    for s in (1, -1):
        for y, z in (
            (-4.2, 3.0),
            (-1.6, 3.7),
            (1.0, 3.9),
            (3.3, 3.7),
            (5.4, 3.8),
            (7.9, 3.4),
            (10.8, 3.6),
            (14.2, 3.7),
            (16.6, 3.5),
            (19.8, 2.2),
            (20.2, 3.6),
            (19.2, -0.6),
        ):
            o = [(y + math.cos(TAU * i / 5 + y) * r.uniform(0.45, 1.0), z + math.sin(TAU * i / 5 + y) * r.uniform(0.3, 0.7)) for i in range(5)]
            x0 = 1.35
            x1 = r.uniform(1.75, 2.0)
            plate(p, "Rock", o, x0 if s > 0 else -x1, x1 if s > 0 else -x0, 0.14)
    # the geode's skin: a band of agate, then white quartz, around the open heart
    rimT = [(-5.0, 1.9), (-1.3, 2.3), (2.0, 2.65), (4.4, 2.9), (7.4, 2.55), (10.0, 2.65), (13.0, 2.35), (15.8, 2.4), (17.8, 1.5)]
    rimB = [(-5.0, -1.85), (0.6, -2.0), (3.6, -2.35), (6.8, -2.6), (9.4, -2.3), (12.4, -2.3), (15.0, -1.9), (17.4, -1.45), (17.8, 1.5)]

    def jag(path, step, amp, seed):
        r = random.Random(seed)
        out_ = []
        for (a, c), (d_, e) in zip(path, path[1:]):
            n = max(1, int((d_ - a) / step))
            for i in range(n):
                t = i / n
                out_.append((a + (d_ - a) * t, c + (e - c) * t + (r.uniform(-amp, amp) if i else 0)))
        return out_ + [path[-1]]

    for s in (1, -1):
        for path, d, sd in ((rimT, 1, 3), (rimB[:-1] + [(17.8, -1.0)], -1, 4)):
            J = jag(path, 1.0, 0.32, sd + s)
            r = random.Random(sd * 7 + s)
            for (y0, z0), (y1, z1) in zip(J, J[1:]):  # agate as broken teeth, with a white quartz lip under them
                x0, x1 = (1.15, r.uniform(1.55, 1.75)) if s > 0 else (-r.uniform(1.55, 1.75), -1.15)
                plate(
                    p,
                    "Secondary",
                    [(y0, z0 - d * 0.05), (y1 + 0.05, z1 - d * 0.05), (y1 - 0.18, z1 + d * r.uniform(0.4, 0.75)), (y0 + 0.14, z0 + d * r.uniform(0.4, 0.75))][
                        ::d
                    ],
                    x0,
                    x1,
                    0.09,
                )
            pipe(p, "Ivory", [(s * 1.42, y, z - d * 0.03) for y, z in J], 0.11, 5, 1)
    plate(p, "Secondary", [(-5.3, -2.1)] + [(y, z) for y, z in rimT] + [(y, z) for y, z in reversed(rimB[:-1])][:-1], -0.16, 0.16, 0.03)
    h = b.node("heart", (0, 0, 0), None, 0)
    sides(
        h,
        "Glow",
        [(-5.0, -1.5), (0.6, -1.6), (6.8, -2.15), (12.4, -1.85), (17.0, -0.9), (17.0, 1.3), (13.0, 1.9), (7.4, 2.1), (2.0, 2.2), (-5.0, 1.55)],
        0.16,
        0.22,
        0.01,
    )
    # crystals: seven clusters that glint one after another
    NC = 7
    C = [b.node(f"crystal{i}", (0, 0, 0), None, 0) for i in range(NC)]

    def along_(path, y):
        for (a, c), (d, e) in zip(path, path[1:]):
            if a <= y <= d:
                return c + (e - c) * (y - a) / (d - a)
        return path[-1][1]

    r = random.Random(8)
    # clusters that fan out from one root, with bare banded stone between them, never two rows of points
    for path, d, spots in (
        (rimT, -1, ((-3.0, 1.0), (3.4, 0.72), (9.6, 1.05), (14.6, 0.75))),
        (rimB, 1, ((-0.2, 0.82), (6.4, 1.12), (12.6, 0.8), (16.4, 0.55))),
    ):
        for k, (y, size) in enumerate(spots):
            z = along_(path[:-1], min(y, path[-2][0]))
            g = C[min(NC - 1, max(0, int((y + 4.6) / 3.2)))]
            for s in (1, -1):
                for ang, L, rr_, dy, x in (
                    (0.05, 3.7, 0.7, 0, 0.55),
                    (-0.6, 2.7, 0.52, -0.6, 1.0),
                    (0.68, 2.4, 0.5, 0.65, 0.95),
                    (-1.12, 1.7, 0.36, -1.1, 0.7),
                    (1.15, 1.6, 0.34, 1.15, 0.75),
                    (-0.25, 1.7, 0.4, -0.35, 1.35),
                    (0.35, 1.45, 0.36, 0.4, 1.4),
                ):
                    a_ = ang + r.uniform(-0.12, 0.12)
                    crystal(
                        g,
                        (s * x, y + dy, z - d * 0.3),
                        (s * r.uniform(0.08, 0.3), math.sin(a_), d * math.cos(a_)),
                        L * size * r.uniform(0.85, 1.1),
                        rr_ * size**0.5,
                        r.uniform(0, 1),
                    )
    # crystals that have broken out through the rock: on the spine and the blunt end
    x_ = C
    for k, (y, z, dy, dz, L, rr_) in enumerate(
        (
            (0.2, 4.6, -0.35, 1, 3.0, 0.55),
            (8.7, 4.3, 0.25, 1, 3.0, 0.62),
            (13.0, 4.2, 0.1, 1, 2.3, 0.5),
            (17.2, 4.4, 0.35, 1, 1.7, 0.55),
            (19.0, 4.3, 0.55, 0.9, 1.8, 0.5),
        )
    ):
        for dd, ll in ((0, 1), (-0.55, 0.65), (0.55, 0.55)):
            crystal(C[min(NC - 1, int((y + 4.6) / 3.2))], (dd * 0.7, y + dd, z - 0.35), (dd * 0.3, dy + dd * 0.6, dz), L * ll, rr_ * ll**0.5, k)
    # bronze tie rods that hold the two ranges together, with a turnbuckle and bolted shoes
    for y, lean in ((1.3, 0.5), (7.9, -0.4), (13.9, 0.4)):
        for s in (1, -1):
            a, c = Vector((s * 1.72, y - lean * 0.5, -1.55)), Vector((s * 1.72, y + lean, 3.5))
            pipe(p, "Primary", [a, c], 0.2, 10, 1)
            m_ = a.lerp(c, 0.5)
            d_ = (c - a).normalized()
            spun(p, "Gold", m_ - d_ * 0.7, m_ + d_ * 0.7, [(0, 0.26), (0.15, 0.38), (0.85, 0.38), (1, 0.26)], 6)
            for e, k in ((a, -1), (c, 1)):
                yy, zz = e.y, e.z
                x0, x1 = (1.45, 1.92) if s > 0 else (-1.92, -1.45)
                plate(p, "Primary", [(yy - 0.8, zz - 0.55), (yy + 0.8, zz - 0.55), (yy + 0.55, zz + 0.6), (yy - 0.55, zz + 0.6)], x0, x1, 0.1)
                bolts(p, 1.92, [(yy - 0.42, zz), (yy + 0.42, zz)], 0.2, "Gold")
    # teal veins that run out from the geode through cracks in the rock
    v = b.node("veins", (0, 0, 0), None, 0)
    for s in (1, -1):
        for pts in (
            [(2.0, 2.7), (2.7, 3.5), (2.3, 4.2), (3.0, 4.9)],
            [(9.8, 2.8), (10.2, 3.7), (9.6, 4.3), (10.1, 4.9)],
            [(15.8, 2.6), (16.0, 3.6), (17.1, 4.2), (17.0, 5.1)],
            [(17.8, 0.4), (18.9, 0.1), (19.3, 0.9), (20.3, 0.7)],
        ):
            pipe(v, "Glow", [(s * 1.5, y, z) for y, z in pts], lambda t: 0.13 * (1 - 0.65 * t), 5, 1)

    # the whole blade is drawn as a wedge: pinched at the neck, rising to the summit at the blunt end
    def lerp_(pts, y):
        if y <= pts[0][0]:
            return pts[0][1]
        for (a, c), (d, e) in zip(pts, pts[1:]):
            if y <= d:
                return c + (e - c) * (y - a) / (d - a)
        return pts[-1][1]

    TOP = [(-5.0, 0.62), (2.0, 0.7), (9.0, 0.84), (15.0, 1.0), (22.0, 1.0)]
    BOT = [(-5.0, 0.68), (2.0, 0.68), (9.0, 0.68), (15.0, 0.74), (17.0, 0.9), (22.0, 1.0)]
    for name, pp, at, turn in b.nodes:
        if name == "wheel" or name.startswith("hub"):
            continue
        for bm in pp.mesh.values():
            for v_ in bm.verts:
                y, z = v_.co.y + at.y, v_.co.z + at.z
                if y > -5.02:
                    v_.co.z = z * lerp_(TOP if z > 0 else BOT, y) - at.z
    # ---- the edge: a broad ground cleaver bevel, a third of the blade, under the rock, with one sharp far corner
    inn = [(-5.3, -2.75), (1.0, -3.05), (8.0, -3.25), (14.0, -3.25), (17.2, -2.8), (18.6, -1.9), (19.2, -0.6)]
    out = [(-3.9, -4.5), (1.0, -5.3), (8.0, -5.8), (14.0, -5.9), (18.6, -6.0), (22.0, -6.2), (19.9, -0.6)]

    def bevel(q, ch, outer, inner, t):
        q.loft(
            ch,
            F,
            [
                [
                    (-t, i[0], i[1]),
                    (-t * 0.6, i[0] * 0.5 + o[0] * 0.5, i[1] * 0.5 + o[1] * 0.5),
                    (-0.05, o[0], o[1]),
                    (0.05, o[0], o[1]),
                    (t * 0.6, i[0] * 0.5 + o[0] * 0.5, i[1] * 0.5 + o[1] * 0.5),
                    (t, i[0], i[1]),
                ]
                for o, i in zip(outer, inner)
            ],
        )

    bevel(p, "Detail", out, inn, 1.3)
    # the forged cheek above it: blue-grey steel, with three long ground fullers and a bronze back rail
    plate(p, "Hardware", [(-5.3, -2.6), (-3.9, -2.9), (-3.9, -4.5), (-4.5, -3.9), (-5.3, -3.8)], -1.0, 1.0, 0.12)
    plate(p, "Secondary", [(-5.3, -1.45)] + inn + [(17.0, -1.3)], -1.22, 1.22, 0.12)
    for s in (1, -1):
        x0, x1 = (1.15, 1.36) if s > 0 else (-1.36, -1.15)
        for y0, y1 in ((-3.8, 2.2), (3.4, 9.4), (10.6, 16.4)):
            plate(p, "Hardware", [(y0, -2.25), (y0 + 0.5, -2.7), (y1 - 0.5, -2.72), (y1, -2.3), (y1 - 0.5, -1.95), (y0 + 0.5, -1.95)], x0, x1, 0.08)
        plate(p, "Primary", [(-5.4, -1.2), (17.6, -1.1), (17.2, -1.65), (-5.4, -1.75)], 1.1 if s > 0 else -1.5, 1.5 if s > 0 else -1.1, 0.12)
    # the temper line between cheek and ground steel
    for s in (1, -1):
        pipe(p, "Ivory", [(s * 1.3, y, z) for y, z in inn[:-1]], 0.09, 6, 1)

    # the grinding: a second, brighter bevel along the edge and the wavy line where the steel was hardened
    def mix_(k):
        return [(i[0] + (o[0] - i[0]) * k, i[1] + (o[1] - i[1]) * k) for o, i in zip(out, inn)]

    for s in (1, -1):
        A, B = mix_(0.66), mix_(0.985)
        p.loft(
            "Ivory",
            F,
            [
                [(s * (1.3 * (1 - (a[1] - i[1]) / (o[1] - i[1] - 1e-6)) * 0.75 + 0.1), a[0], a[1]), (s * 0.09, c[0], c[1]), (s * 0.03, c[0], c[1])]
                for a, c, o, i in zip(A, B, out, inn)
            ],
        )
        W = []
        pts = mix_(0.45)
        for (a, c), (d, e) in zip(pts[:5], pts[1:5]):
            n = max(2, int((d - a) / 0.8))
            for j in range(n):
                t = j / n
                W.append((a + (d - a) * t, c + (e - c) * t + 0.22 * math.sin((a + (d - a) * t) * 2.1)))
        W.append(pts[4])
        pipe(p, "Secondary", [(s * 0.93, y, z) for y, z in W], 0.085, 5, 1)
    line = b.node("edgeline", (0, 0, 0), None, 0)
    pipe(line, "Glow", [(0, y, z) for y, z in out], 0.09, 8, 1)
    # keep inside the block's width
    for _n, _p, _at, _t in b.nodes:
        _at.x *= 0.9289
        for _bm in _p.mesh.values():
            for _v in _bm.verts:
                _v.co.x *= 0.9289
    b.shine = dict(
        Primary=(0.85, 0.36),
        Secondary=(0.25, 0.5),
        Hardware=(0.6, 0.45),
        Detail=(0.95, 0.18),
        Copper=(0.95, 0.25),
        Gold=(0.92, 0.26),
        Ivory=(0.15, 0.35),
        Rock=(0.15, 0.82),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Blender numbers a name that is still taken (Detail.001), and the game would take that mesh for a wheel.
    whole = b.finish

    def finish():
        objects, removed = whole()
        names = [re.sub(r"\.\d+$", "", o.name) for o in objects]
        for o in objects:
            o.name = o.data.name = "free"
        for o, name in zip(objects, names, strict=True):
            o.name = o.data.name = name
        return objects, removed

    b.finish = finish
    return b
