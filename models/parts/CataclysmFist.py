"""Earthshaker: a fist broken out of the earth's crust. A few thick slabs of dark stone with one rust stratum, split by one wide molten rift from wrist to knuckles.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Cataclysm"
PAINTS = {
    "Primary": "#b24a18",
    "Secondary": "#5c5666",
    "Accent": "#dd9420",
    "Hardware": "#121015",
    "Detail": "#aab0b8",
    "Copper": "#c9763a",
    "Rock": "#342f3b",
    "Red": "#c4321c",
    "Ivory": "#e9dfc4",
    "Gold": "#eeb63a",
}
MESHES = {
    "Primary.HaloA": [
        ("stone0", ("Primary", "Rock", "Secondary")),
        ("stone1", ("Primary", "Rock", "Secondary")),
        ("stone2", ("Primary", "Rock", "Secondary")),
        ("stone3", ("Primary", "Rock", "Secondary")),
        ("stone4", ("Primary", "Rock", "Secondary")),
    ],
    "Primary.LampA": [("stone5", ("Rock", "Secondary")), ("stone6", ("Rock", "Secondary")), ("stone7", ("Rock", "Secondary"))],
    "Primary.Upper": [
        ("stone5", ("Hardware", "Rock", "Primary")),
        ("stone6", ("Hardware", "Rock", "Primary")),
        ("stone7", ("Hardware", "Rock", "Primary")),
        ("upper", ("Hardware", "Rock", "Primary")),
    ],
    "Hardware.Upper": [
        ("stone5", ("Secondary", "Detail", "Copper", "Gold")),
        ("stone6", ("Secondary", "Detail", "Copper", "Gold")),
        ("stone7", ("Secondary", "Detail", "Copper", "Gold")),
        ("upper", ("Secondary", "Detail", "Copper", "Gold")),
    ],
    "Glow.Fore": [("core", ("Glow",))],
    "Primary.Fore": [
        ("core", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("fore", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("slabF", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("stone0", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("stone1", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("stone2", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("stone3", ("Secondary", "Primary", "Gold", "Accent", "Red")),
        ("stone4", ("Secondary", "Primary", "Gold", "Accent", "Red")),
    ],
    "Accent.Fore": [
        ("core", ("Detail", "Copper")),
        ("fore", ("Detail", "Copper")),
        ("slabF", ("Detail", "Copper")),
        ("stone0", ("Detail", "Copper")),
        ("stone1", ("Detail", "Copper")),
        ("stone2", ("Detail", "Copper")),
        ("stone3", ("Detail", "Copper")),
        ("stone4", ("Detail", "Copper")),
    ],
    "Hardware.Fore": [
        ("core", ("Hardware", "Rock", "Ivory")),
        ("fore", ("Hardware", "Rock", "Ivory")),
        ("slabF", ("Hardware", "Rock", "Ivory")),
        ("stone0", ("Hardware", "Rock", "Ivory")),
        ("stone1", ("Hardware", "Rock", "Ivory")),
        ("stone2", ("Hardware", "Rock", "Ivory")),
        ("stone3", ("Hardware", "Rock", "Ivory")),
        ("stone4", ("Hardware", "Rock", "Ivory")),
    ],
    "Glow.Hand": [("coreH", ("Glow",))],
    "Primary.Hand": [
        ("coreH", ("Secondary", "Accent", "Hardware", "Gold")),
        ("hand", ("Secondary", "Accent", "Hardware", "Gold")),
        ("slabH", ("Secondary", "Accent", "Hardware", "Gold")),
    ],
    "Hardware.Hand": [("coreH", ("Detail", "Copper", "Rock")), ("hand", ("Detail", "Copper", "Rock")), ("slabH", ("Detail", "Copper", "Rock"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8748"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "stone1": ((5.0, 11.6, 6.757), (0.1229, -0.4024, 0.9618)),
    "stone2": ((-9.4, 8.6, -5.49), (-0.094, -0.018, 1.9919)),
    "stone3": ((10.4, -11.0, -15.441), (-0.035, 0.0648, 2.9976)),
    "stone4": ((-9.6, -11.4, -7.226), (0.1332, -0.3882, -2.325)),
    "stone5": ((9.8, 6.0, 16.94), (-0.0678, -0.094, -1.2847)),
    "stone6": ((-3.0, 12.0, 18.264), (-0.0675, 0.1144, -0.2916)),
    "stone7": ((9.4, 10.0, 12.536), (0.1318, -0.3533, 0.6777)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (13.014, 15.723, 39.182)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The rift: a creeping crust of dark red over molten orange, with yellow-white melt between its plates.
    melt = grain(points * (1, 1, 0.6), 0.55) * 0.7 + grain(points, 1.4) * 0.3
    hot = between(0.5, 0.3, melt)[:, None]
    crust = between(0.6, 0.76, melt)[:, None]
    base = base * ((1, 0.76, 0.3) + hot * (0, 0.24, 0.7))
    base = base * (1 - crust) + crust * np.array((0.55, 0.2, 0.05))
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}

# These stand past the block, at the preview's distance and size. They are not pressed into it.
LOOSE_NODES = ("stone0", "stone1", "stone2", "stone3", "stone4", "stone5", "stone6", "stone7")
LOOSE_MESHES = ("Accent.Fore", "Hardware.Fore", "Hardware.Upper", "Primary.Fore", "Primary.HaloA", "Primary.LampA", "Primary.Upper")
STICKS_OUT = (1.8, 0.8, 0)


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        if _name in LOOSE_NODES:
            continue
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
    X_ = lambda v: Vector((v, 0, 0))
    b = Remake("CataclysmFist", (24, 30, 76), PAINTS, MESHES)
    r = random.Random(41)
    S, E, T = Vector((0, -3, 28)), Vector((0, -8.44, 7.72)), Vector((0, 0.35, -17.81))
    up, fo, ha = b.node("upper"), b.node("fore"), b.node("hand")
    slabF, slabH = b.node("slabF", (0, 0, 0)), b.node("slabH", (0, 0, 0))
    core = b.node("core", (0, 0, 0), None, 0)

    def hull(pts_):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts_]
        res = bmesh.ops.convex_hull(bm, input=vs)
        junk = [v for v in res.get("geom_interior", []) + res.get("geom_unused", []) if isinstance(v, bmesh.types.BMVert) and v.is_valid and not v.link_faces]
        if junk:
            bmesh.ops.delete(bm, geom=list(set(junk)), context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm

    def emit(q, ch, bm):
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    def jag(outline, seed, amp=0.5, step=2.1):
        """Breaks the edges of an outline, the way a slab of stone snaps."""
        d = random.Random(seed)
        out = []
        n = len(outline)
        for i in range(n):
            a, c = Vector(outline[i]).to_2d(), Vector(outline[(i + 1) % n]).to_2d()
            e = c - a
            m = max(1, round(e.length / step))
            side = Vector((e.y, -e.x)).normalized()
            for k in range(m):
                out.append(a.lerp(c, (k + (d.uniform(-0.2, 0.2) if k else 0)) / m) + side * (d.uniform(-amp, amp * 0.5) if k else 0))
        return out

    def layer(q, ch, O, U, V, N, pts_, n0, n1, seed, bevel=0.3, wob=0.22):
        """One broken plate: walls, a small chamfer and two faces made of facets."""
        d = random.Random(seed)
        c = sum(pts_, Vector((0, 0))) / len(pts_)
        P = lambda p, n: O + U * p.x + V * p.y + N * n
        inner = [p + (c - p).normalized() * bevel for p in pts_]
        bm = bmesh.new()
        rings = [
            [bm.verts.new(P(p, n)) for p, n in zip(ps, [z + d.uniform(-w, w) for _ in ps])]
            for ps, z, w in ((inner, n0, 0), (pts_, n0 + bevel, 0), (pts_, n1 - bevel, wob), (inner, n1, wob))
        ]
        k = len(pts_)
        for lo, hi in zip(rings, rings[1:]):
            for i in range(k):
                bm.faces.new((lo[i], lo[(i + 1) % k], hi[(i + 1) % k], hi[i]))
        mid = [bm.verts.new(P(c.lerp(p, 0.45), n1 + d.uniform(-0.15, 0.45))) for p in inner[::2]]
        top = rings[-1]
        j = len(mid)
        cen = bm.verts.new(P(c, n1 + 0.35))
        for i in range(k):
            m = min(i // 2, j - 1)
            bm.faces.new((top[i], top[(i + 1) % k], mid[m]))
            m2 = min(((i + 1) % k) // 2, j - 1)
            if m2 != m:
                bm.faces.new((top[(i + 1) % k], mid[m2], mid[m]))
        for i in range(j):
            bm.faces.new((mid[i], mid[(i + 1) % j], cen))
        low = bm.verts.new(P(c, n0))
        for i in range(k):
            bm.faces.new((rings[0][(i + 1) % k], rings[0][i], low))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        emit(q, ch, bm)

    def slab(q, O, N, Vup, outline, thick, seed, ch="Rock", top="Secondary", shift=(0, 0), k=0.68, lift=1.0):
        """A thick slab with a stepped edge: a broad bed and a smaller, offset bench on it."""
        N = Vector(N).normalized()
        V = Vector(Vup)
        V = (V - N * V.dot(N)).normalized()
        U = V.cross(N)
        O = Vector(O)
        pts_ = jag(outline, seed)
        layer(q, ch, O, U, V, N, pts_, 0, thick, seed)
        if top:
            c = sum(pts_, Vector((0, 0))) / len(pts_)
            small = jag([c + (Vector(p).to_2d() - c) * k + Vector(shift) for p in outline], seed + 7, 0.45)
            layer(q, top, O, U, V, N, small, thick - 0.1, thick + lift, seed + 3, 0.24, 0.16)
        return O, U, V, N

    def studs(q, s_, us, v, n):
        for u in us:
            f = face(at_(s_, u, v, n), s_[1], s_[2], s_[3])
            spun(q, "Hardware", at_(s_, u, v, n - 0.3), at_(s_, u, v, n + 0.25), [(0, 0.62), (0.7, 0.62), (1, 0.5)], 20)
            q.bolt(f, 0, 0, 0.25, 0.34, "Detail")

    def chips_(q, c, n, seed, spread=2.0, ch="Rock"):
        d_ = random.Random(seed)
        for i in range(n):
            rubble(q, Vector(c) + Vector((d_.uniform(-1, 1), d_.uniform(-1, 1), d_.uniform(-1, 1))) * spread, d_.uniform(0.45, 0.9), seed * 31 + i, ch)

    def at_(s, u, v, n):
        O, U, V, N = s
        return O + U * u + V * v + N * n

    def anchor(q, at, n, s=1.0):  # a square rock-bolt plate
        n = Vector(n).normalized()
        u = Vector((0, 0, 1)).cross(n)
        u = u.normalized() if u.length > 0.05 else Vector((1, 0, 0))
        v = n.cross(u)
        f = face(Vector(at), u, v, n)
        q.slab("Hardware", f, box(-s, -s, s, s, s * 0.28), 0.5, 0.14)
        q.slab("Detail", f @ Matrix.Translation((0, 0, 0.45)), box(-s * 0.6, -s * 0.6, s * 0.6, s * 0.6, s * 0.3), 0.24, 0.06)
        spun(q, "Copper", Vector(at) + n * 0.6, Vector(at) + n * 1.05, [(0, s * 0.42), (0.7, s * 0.42), (1, s * 0.3)], 6)
        spun(q, "Detail", Vector(at) + n * 1.0, Vector(at) + n * 1.5, [(0, s * 0.16), (1, s * 0.12)], 10)

    def rubble(q, at, s, seed, ch="Rock"):
        d = random.Random(seed)
        emit(q, ch, hull([Vector(at) + Vector((d.uniform(-1, 1), d.uniform(-1, 1), d.uniform(-1, 1))) * s for _ in range(9)]))

    rect = lambda u0, v0, u1, v1, c=1.2: [
        (u0 + c, v0),
        (u1 - c * 0.6, v0),
        (u1, v0 + c),
        (u1, v1 - c * 0.7),
        (u1 - c, v1),
        (u0 + c * 0.6, v1),
        (u0, v1 - c),
        (u0, v0 + c * 0.8),
    ]

    # ---- the forearm in its own frame: t runs from elbow to wrist, x out, y to the front
    d = (T - E).normalized()
    fw = Vector((0, -d.z, d.y))
    L = (T - E).length
    at = lambda t, x=0, y=0: E + d * t + Vector((x, 0, 0)) + fw * y

    def W(t):  # half width of the forearm
        P = ((0, 4.0), (6, 5.0), (13, 6.6), (20, 8.9), (24, 8.0), (27, 6.0))
        for (a, wa), (c, wc) in zip(P, P[1:]):
            if t <= c:
                return wa + (wc - wa) * (t - a) / (c - a)
        return P[-1][1]

    X1 = Vector((1, 0, 0))
    VUP = -d

    def band(q, side, t0, t1, a0, a1, seed, thick=2.6, ch="Rock", top="Secondary", shift=(0, 0), k=0.68, out=0.0):
        """A slab on one side of the forearm from t0 (high) to t1 (low). a0..a1 = how far it reaches, as shares of the width."""
        tm = (t0 + t1) / 2
        w = W(tm)
        dw = (W(t1) - W(t0)) / (t1 - t0)
        n0 = dict(out=X1, mech=-X1, front=fw, back=-fw)[side]
        n = (n0 + d * -dw).normalized()
        across = fw if side in ("out", "mech") else X1
        O = at(tm) + n0 * (w - thick + 0.5 + out)
        V = (VUP - n * VUP.dot(n)).normalized()
        U = V.cross(n)
        s = 1 if U.dot(across) > 0 else -1
        h = (t1 - t0) / 2
        u0, u1 = sorted((a0 * w * s, a1 * w * s))
        ou = [(u0 * (W(t1) / w), -h), (u1 * (W(t1) / w), -h + 0.5), (u1, -h * 0.1), (u1 * (W(t0) / w), h - 0.3), (u0 * (W(t0) / w), h), (u0, h * 0.15)]
        return slab(q, O, n, VUP, ou, thick, seed, ch, top, shift, k)

    # black frame inside: it shows as the dark between the slabs
    fo.loft(
        "Hardware",
        Matrix.Identity(4),
        [
            [
                at(t, x * W(t) * 0.62, y * W(t) * 0.62)
                for x, y in ((1, -0.55), (1, 0.35), (0.35, 1), (-0.55, 1), (-1, 0.55), (-1, -0.55), (-0.55, -1), (0.55, -1))
            ]
            for t in (2.5, 8, 14, 20, 26.5)
        ],
    )

    # outer side: three broad beds, stepped, each pushed out a little further than the one above
    s1 = band(fo, "out", 1.5, 10.0, -0.95, 0.50, 11, 2.4, shift=(0.4, -0.8))
    s2 = band(fo, "out", 10.8, 14.6, -1.12, 0.46, 12, 3.0, "Primary", None, out=0.35)  # the one rust stratum
    s3 = band(slabF, "out", 15.6, 23.6, -1.05, 0.36, 13, 3.0, shift=(-0.5, 0.9), k=0.66)
    # front
    f1 = band(fo, "front", 2.5, 9.6, -0.95, 0.22, 21, 2.4, shift=(-0.5, -0.5))
    f2 = band(fo, "front", 10.4, 14.2, -1.1, 0.16, 22, 3.0, "Primary", None, out=0.3)
    f3 = band(fo, "front", 15.2, 23.4, -1.05, 0.12, 23, 3.0, shift=(-0.8, 0.7), k=0.64)
    # back and the mech side
    for side, sd in (("back", 31), ("mech", 41)):
        band(fo, side, 2.0, 10.0, -0.9, 0.9, sd, 2.4, shift=(0.5, -0.7))
        band(fo, side, 10.8, 14.4, -1.05, 1.05, sd + 1, 2.8, "Primary", None, out=0.2)
        s_ = band(fo, side, 15.4, 23.2, -0.95, 0.95, sd + 2, 2.8, shift=(-0.6, 0.8))
        for u, v in ((-3.6, 2.6), (3.2, -2.4)):
            anchor(fo, at_(s_, u, v, 3.9), s_[3], 1.2)
    for q, s_, u, v, n in (
        (fo, s1, -0.5, 0.6, 3.7),
        (slabF, s3, 1.0, -1.4, 4.3),
        (slabF, s3, -2.6, 2.4, 4.3),
        (fo, f3, -2.6, 1.0, 4.3),
        (fo, f3, 1.2, -3.0, 4.3),
        (fo, f1, 0.4, 0.2, 3.7),
    ):
        anchor(q, at_(s_, u, v, n), s_[3], 1.15)
    for q, s_, v in ((fo, s1, -3.4), (slabF, s3, -3.2), (slabF, s3, 3.0), (fo, f3, -3.2), (fo, f1, 3.0)):
        studs(q, s_, (-2.6, 0, 2.6), v, 2.7)
    for i, (q, s_) in enumerate(((fo, s1), (slabF, s3), (fo, f1), (fo, f3))):
        chips_(q, at_(s_, -2.0, -4.0, 2.6), 4, 500 + i, 1.4)
    for q, s_, v in ((fo, s1, 3.0), (slabF, s3, 0.0), (fo, f3, 2.8)):
        studs(q, s_, (-4.0, 4.0), v, 2.8)
    # rust stratum clamps
    for s_ in (s2, f2):
        for u in (-1.6,):
            ff = face(at_(s_, u, 0, 3.35), s_[1], s_[2], s_[3])
            fo.slab("Hardware", ff, box(-0.7, -2.7, 0.7, 2.7, 0.3), 0.55, 0.15)
            for v in (-1.9, 1.9):
                fo.bolt(ff, 0, v, 0.58, 0.34, "Gold")

    # ---- the hand, built in its own frame: x across, f to the front, d down
    k = math.radians(11)
    D = Vector((0, math.sin(k), -math.cos(k)))
    Fh = Vector((0, math.cos(k), math.sin(k)))
    H = lambda x, f, dd: T + Vector((x * 1.1, 0, 0)) + Fh * (f * 0.98) + D * dd
    # the dark palm under the slabs
    emit(
        ha,
        "Hardware",
        hull(
            [
                H(sx * w, f, dd)
                for dd, w, f0, f1_ in ((1.0, 6.0, -4.6, 3.8), (4.0, 9.0, -6.2, 4.4), (10.5, 10.2, -6.6, 5.0), (13.0, 9.0, -4.8, 4.6))
                for f in (f0, f1_)
                for sx in (-1, 1)
            ]
        ),
    )

    def plate(q, x0, x1, d0, d1, seed, f=3.6, thick=2.8, ch="Rock", top="Secondary", shift=(0, 0), k=0.66, lift=1.0):
        O = H((x0 + x1) / 2, f, (d0 + d1) / 2)
        s = slab(q, O, Fh, -D, rect(-(x1 - x0) / 2, -(d1 - d0) / 2, (x1 - x0) / 2, (d1 - d0) / 2), thick, seed, ch, top, shift, k, lift)
        return s

    # back of the hand: two beds left of the rift and a narrow one right of it
    p1 = plate(ha, -11.2, -2.4, 1.6, 11.0, 51, 3.8, 3.0, shift=(0.5, 0.6))
    p2 = plate(ha, -2.0, 3.3, 2.6, 12.0, 52, 3.4, 2.6, shift=(-0.3, -0.8), k=0.6)
    p3 = plate(slabH, 8.4, 11.6, 2.0, 11.6, 53, 3.4, 2.8, shift=(0.1, 0.7), k=0.6)
    for q, s_, u, v in ((ha, p1, -1.4, 0.8), (ha, p1, 2.0, -2.2), (ha, p2, 0, 1.6)):
        anchor(q, at_(s_, u, v, 4.2), s_[3], 1.15)
    for q, s_, v in ((ha, p1, -3.4), (ha, p2, -3.0), (slabH, p3, -3.2)):
        studs(q, s_, (-1.6, 1.6) if s_ is p1 else (0,), v, 2.9)
    # heel of the hand and its sides
    for sx, q in ((-1, ha), (1, slabH)):
        s_ = slab(q, H(sx * 7.1, -1.8, 6.8), (sx, 0, 0), -D, rect(-6.4, -5.8, 5.6, 5.4), 2.4, 60 + sx, shift=(0.4 * sx, 0.8))
        anchor(q, at_(s_, 0, 0.6, 3.7), s_[3], 1.3)
    s_ = slab(ha, H(0, -5.6, 6.8), -Fh, -D, rect(-9.6, -5.6, 9.6, 5.2), 2.8, 64, shift=(1.0, -0.6))
    for u in (-5.4, 5.4):
        anchor(ha, at_(s_, u, -1.4, 3.4), s_[3], 1.25)
    for dd in (3.0, 5.2, 7.4):
        spun(ha, "Detail", H(-4.6, -8.2, dd), H(4.6, -8.2, dd), [(0, 0.5), (0.05, 0.9), (0.95, 0.9), (1, 0.5)], 28)
        for x_ in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6):
            spun(ha, "Copper", H(x_ - 0.2, -8.2, dd), H(x_ + 0.2, -8.2, dd), [(0, 1.05), (1, 1.05)], 28)
    braid(ha, [H(-8.4, -7.6, 2.0), H(-5, -10.2, 6.0), H(0, -9.6, 10.6), H(5, -10.2, 6.0), H(8.4, -7.6, 2.0)], 0.55, "Copper", "Hardware")

    def block(q, ch, x, w, a, b_, t0, t1, seed, c=0.7):
        """A block of stone along the line a to b in the (f, d) plane."""
        d_ = random.Random(seed)
        a, b_ = Vector(a), Vector(b_)
        u = (b_ - a).normalized()
        v = Vector((u.y, -u.x))
        pts_ = []
        for at__, t, e in ((a, t0, 0.8), (a + u * 0.7, t0, 1.0), (b_ - u * 0.7, t1, 1.0), (b_, t1, 0.8)):
            for sx in (-1, 1):
                for sv in (-1, 1):
                    for wx, wt in ((1.0, 1.0 - 2 * c / t), (1.0 - 2 * c / w, 1.0)):
                        p = at__ + v * (sv * t / 2 * wt * e)
                        pts_.append(H(x + sx * w / 2 * wx * e + d_.uniform(-0.16, 0.16), p.x + d_.uniform(-0.2, 0.2), p.y + d_.uniform(-0.2, 0.2)))
        emit(q, ch, hull(pts_))

    FX4 = (-9.1, -3.2, 2.6, 9.6)
    for i, x in enumerate(FX4):
        o = (-0.8, 0, 0.2, -0.7)[i]
        q = slabH if i == 3 else ha
        block(q, "Rock", x, 3.8, (4.0, 9.6 + o), (9.2, 13.4 + o), 4.6, 5.4, 100 + i)
        block(q, "Rock", x, 3.5, (9.6, 15.6 + o), (5.8, 19.2 + o), 4.6, 4.0, 120 + i)
        block(q, "Rock", x, 3.1, (4.6, 19.0 + o), (-0.6, 16.6 + o), 3.6, 3.2, 140 + i)
        # the knuckle: a blunt head of stone with a steel striking plate
        n = (Fh * 0.9 + D * 0.44).normalized()
        u = Vector((1, 0, 0))
        v = n.cross(u)
        c = H(x, 8.4, 13.4 + o)
        f = face(c, u, v, n)
        q.slab("Secondary", f, box(-2.2, -2.8, 2.2, 2.8, 0.8), 2.6, 0.5)
        q.slab("Hardware", f @ Matrix.Translation((0, 0, 2.4)), box(-1.8, -2.0, 1.8, 2.0, 0.6), 0.6, 0.16)
        q.slab("Detail", f @ Matrix.Translation((0, 0, 2.9)), box(-1.45, -1.55, 1.45, 1.55, 0.55), 0.8, 0.3)
        for sy in (-1, 1):
            q.bolt(f, 0, sy * 0.8, 3.7, 0.42, "Gold")
        # a pin through the first joint, a tendon rod on the back of the finger
        ha.piston(H(x, 7.0, 4.6), H(x, 9.0, 9.6 + o), 0.5, 0.4)
        spun(ha, "Copper", H(x - 0.8, 7.0, 4.6), H(x + 0.8, 7.0, 4.6), [(0, 0.45), (0.15, 0.66), (0.85, 0.66), (1, 0.45)], 20)
        spun(q, "Copper", H(x - 2.15, 7.4, 17.4 + o), H(x + 2.15, 7.4, 17.4 + o), [(0, 0.5), (0.08, 0.72), (0.92, 0.72), (1, 0.5)], 24)
    # thumb, on the mech's side
    block(ha, "Rock", -9.4, 4.2, (-1.0, 4.0), (6.6, 9.0), 5.2, 4.8, 160, 0.9)
    block(ha, "Secondary", -9.1, 3.8, (6.6, 9.8), (7.0, 16.0), 4.2, 3.2, 161, 0.8)

    for a_, c_, th, sd, ch_ in (
        ((-9.0, 4.0, 11.0), (-8.6, 8.8, 17.6), 2.0, 170, "Rock"),
        ((-8.6, 9.2, 18.2), (-4.6, 10.0, 18.6), 2.0, 171, "Secondary"),
        ((-4.6, 10.0, 18.6), (0.2, 9.4, 18.2), 1.6, 172, "Secondary"),
    ):
        d_ = random.Random(sd)
        a_, c_ = Vector(a_), Vector(c_)
        emit(
            ha,
            ch_,
            hull(
                [
                    H(p.x + sx * 0.2 + d_.uniform(-0.3, 0.3), p.y + sy * th * w_, p.z + sz * th * w_)
                    for p, w_ in ((a_, 0.9), (a_.lerp(c_, 0.5), 1.08), (c_, 0.9))
                    for sx in (-1, 1)
                    for sy, sz in ((1, 0.55), (0.55, 1), (-1, 0.55), (-0.55, 1), (1, -0.55), (0.55, -1), (-1, -0.55), (-0.55, -1))
                ]
            ),
        )
    spun(ha, "Hardware", H(-5.1, 10.0, 18.6), H(-4.1, 10.0, 18.6), [(0, 1.8), (0.2, 2.2), (0.8, 2.2), (1, 1.8)], 32)
    for dd in (17.4, 19.8):
        ha.bolt(face(H(-2.4, 11.2, dd), X, -D, Fh), 0, 0, 0, 0.42, "Gold")

    # ---- the rift: one wide molten break from the forearm down over the hand and between two knuckles
    def diag(t, more=0.0):
        w = W(t)
        return at(t, w * 0.66 + more * 0.66, w * 0.70 + more * 0.75)

    RIFT = [
        (diag(3.0, -1.4), 1.4),
        (diag(7.5, -1.1) + Vector((-0.6, 0, 0)), 2.6),
        (diag(12.0, -0.9) + Vector((0.4, 0, 0)), 3.4),
        (diag(17, -0.9) + Vector((-0.6, 0, 0)), 4.4),
        (diag(23, -0.8) + Vector((0.3, 0, 0)), 4.8),
        (H(5.6, 7.0, 0.8), 4.2),
        (H(5.2, 6.4, 5.0), 4.8),
        (H(6.4, 6.4, 9.0), 4.4),
        (H(6.1, 7.6, 12.6), 3.0),
        (H(6.1, 9.2, 15.6), 2.2),
        (H(6.1, 6.4, 18.6), 1.5),
    ]
    axis_at = lambda p: E + d * max(0, min(L, (p - E).dot(d))) if (p - E).dot(d) < L else T + D * min(18, (p - T).dot(D))

    def normal(p):
        n = p - axis_at(p)
        n.x *= 0.9
        return n.normalized()

    fine = []
    for (a, wa), (c, wc) in zip(RIFT, RIFT[1:]):
        m = max(1, round((c - a).length / 1.7))
        for i in range(m):
            fine.append((a.lerp(c, i / m), wa + (wc - wa) * i / m))
    fine.append(RIFT[-1])
    rows = []
    edges = []
    for i, (p, w) in enumerate(fine):
        t_ = (fine[min(i + 1, len(fine) - 1)][0] - fine[max(i - 1, 0)][0]).normalized()
        n = normal(p)
        n = (n - t_ * n.dot(t_)).normalized()
        s = t_.cross(n).normalized()
        if s.x < 0:
            s = -s
        wl, wr = w / 2 * r.uniform(0.75, 1.2), w / 2 * r.uniform(0.75, 1.2)
        rows.append(
            [
                p - s * wl + n * 0.15,
                p - s * wl * 0.35 - n * 0.35,
                p + s * wr * 0.2 - n * 0.15,
                p + s * wr + n * 0.15,
                p + s * wr - n * 2.2,
                p - s * wl - n * 2.2,
            ]
        )
        edges.append((p, n, s, wl, wr, t_))
    cut = next(i for i, (p_, _) in enumerate(fine) if p_.z < T.z)
    core.loft("Glow", Matrix.Identity(4), rows[: cut + 1])
    b.node("coreH", (0, 0, 0), None, 0).loft("Glow", Matrix.Identity(4), rows[cut:])
    # broken lips along both sides: dark teeth of stone, so the rift has walls
    for i, (p, n, s, wl, wr, t_) in enumerate(edges):
        if i > len(edges) - 4:
            continue
        for sg, ww in ((-1, wl), (1, wr)):
            q = fo if p.z > T.z else ha
            if sg > 0:
                q = slabF if p.z > T.z else slabH
            c = p + s * sg * (ww + 0.55 + r.uniform(0, 0.35)) + n * r.uniform(-0.1, 0.5)
            a = c - t_ * r.uniform(0.9, 1.5)
            b2 = c + t_ * r.uniform(0.9, 1.5)
            emit(
                q,
                "Rock",
                hull(
                    [
                        a,
                        b2,
                        a + s * sg * 1.3,
                        b2 + s * sg * 1.0,
                        c + n * r.uniform(0.6, 1.3),
                        c + s * sg * 1.1 + n * 0.5,
                        a - n * 1.4,
                        b2 - n * 1.4,
                        c - s * sg * r.uniform(0.1, 0.6) - n * 0.4,
                    ]
                ),
            )
    # two iron staples that hold the rift shut
    for j, ww in ((9, 3.5), (len(edges) - 9, 3.4)):
        p, n, s, wl, wr, t_ = edges[j]
        for sg, q in ((-1, fo if p.z > T.z else ha), (1, slabF if p.z > T.z else slabH)):
            f = face(p + s * sg * ww + n * 1.3, s, n.cross(s), n)
            q.slab("Hardware", f, box(-1.0, -1.15, 1.0, 1.15, 0.4), 0.9, 0.2)
            q.band("Copper", f, box(-1.0, -1.15, 1.0, 1.15, 0.4), 0.08, 0.28, 0.9, 0.1)
            for y_ in (-0.6, 0.6):
                q.bolt(f, 0, y_, 0.92, 0.32, "Gold")
        a, c = p - s * ww + n * 2.0, p + s * ww + n * 2.0
        spring(fo if p.z > T.z else ha, a, c, 0.48, 8, 0.16, "Detail", "Copper")

    # ---- wrist: an iron collar in pieces, open where the rift runs through
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        n = Vector((math.cos(a), math.sin(a), 0))
        deg = math.degrees(a)
        if 22 < deg < 78:
            continue
        t_ = Vector((-math.sin(a), math.cos(a), 0))
        c = T + Vector((n.x * 6.2, n.y * 6.0 + 0.2, -0.4))
        f = face(c, t_, Z, n)
        ha.slab("Hardware", f, box(-1.6, -1.3, 1.6, 1.3, 0.4), 1.2, 0.25)
        ha.slab("Accent", f @ Matrix.Translation((0, 0, 1.15)), box(-1.25, -0.28, 1.25, 0.28, 0.1), 0.22, 0.06)
        for x_ in (-0.9, 0.9):
            ha.bolt(f, x_, 0.75, 1.2, 0.26, "Detail")
            ha.bolt(f, x_, -0.75, 1.2, 0.26, "Detail")
    spun(ha, "Hardware", T + Vector((0, 0, 1.4)), H(0, 0, 2.2), [(0, 4.0), (0.2, 4.9), (0.8, 4.9), (1, 4.2)], 36)
    # ---- the elbow and the bone
    spun(fo, "Hardware", at(0), at(12), [(0, 2.6), (0.5, 3.0), (1, 3.4)], 28)
    p = fo
    spun(
        p,
        "Hardware",
        E + Vector((-5.8, 0, 0)),
        E + Vector((5.8, 0, 0)),
        [(0, 3.3), (0.06, 3.9), (0.2, 3.9), (0.24, 3.2), (0.76, 3.2), (0.8, 3.9), (0.94, 3.9), (1, 3.3)],
        36,
    )
    for s in (1, -1):
        spun(p, "Copper", E + X_(s * 5.75), E + X_(s * 6.5), [(0, 2.7), (0.6, 2.7), (1, 2.1)], 36)
        spun(p, "Accent", E + X_(s * 6.45), E + X_(s * 7.0), [(0, 1.3), (0.7, 1.3), (1, 0.9)], 6)
        boltring(p, E + X_(s * 6.55), Y if s > 0 else (0, -1, 0), Z, 1.95, 8, 0.24, ch="Detail")
        # hydraulic rams behind the forearm
        fo.piston(E + Vector((s * 3.4, -3.2, -1.4)), Vector((s * 5.6, -8.4, -14.0)), 1.15, 0.42)
        fo.slab("Hardware", face((s * 5.6, -7.6, -14.0), Y, Z, X_(s)), box(-1.6, -1.2, 1.6, 1.2, 0.4), 1.2, 0.25)
        braid(fo, [(s * 2.6, -10.2, 4.0), (s * 6.2, -13.2, -3.0), (s * 6.0, -12.0, -10.0), (s * 4.4, -8.6, -16.0)], 0.46, "Copper", "Hardware")
    # the seismic gauge on the upper outer bed
    gg = at_(s1, 0.8, -1.6, 3.6)
    fo.slab("Hardware", face(gg, s1[1], s1[2], s1[3]), box(-1.9, -1.9, 1.9, 1.9, 0.7), 1.0, 0.25)
    gauge(fo, face(gg + s1[3] * 1.1, s1[1], s1[2], s1[3]), 1.6, "Copper", "Ivory", 1.9)

    # elbow spur of stone that points back
    emit(
        fo,
        "Rock",
        hull(
            [
                (x, y, z)
                for x, y, z in (
                    (-2.8, -10.4, 11.0),
                    (2.8, -10.4, 11.0),
                    (-2.8, -10.4, 4.4),
                    (2.8, -10.4, 4.4),
                    (-1.1, -15.0, 10.6),
                    (1.3, -14.4, 10.0),
                    (0, -14.8, 7.6),
                )
            ]
        ),
    )
    # ---- shoulder: a black drum under a few thick slabs, with the same rust stratum
    spun(up, "Hardware", (-11.0, *S[1:]), (7.0, *S[1:]), [(0, 4.6), (0.08, 5.2), (0.2, 5.2), (0.24, 4.2), (0.72, 4.8), (0.76, 5.8), (0.96, 5.8), (1, 5.0)], 36)
    for i in range(10):
        a = TAU * i / 10
        c = Vector((-10.9, S.y + math.cos(a) * 3.9, S.z + math.sin(a) * 3.9))
        spun(up, "Copper", c, c + Vector((-0.6, 0, 0)), [(0, 0.45), (0.7, 0.45), (1, 0.3)], 6)
    emit(up, "Hardware", hull([(x, y, z) for x in (-3, 7.6) for y, z in ((-8, 25), (1.6, 25), (-7, 34), (0.8, 34))]))
    tp = slab(up, (2.4, -3.2, 33.0), (0.22, 0, 1), (0, 1, 0), rect(-9.8, -8.6, 9.8, 9.4, 3.0), 3.2, 71, shift=(1.2, -0.6), k=0.66, lift=1.1)
    os_ = slab(up, (7.4, -3.4, 24.6), (1, 0, 0.12), (0, 0, 1), rect(-7.6, -5.0, 7.2, 4.8, 2.0), 3.0, 72, shift=(-0.7, -0.6))
    rs = slab(up, (7.3, -3.2, 31.0), (1, 0, 0.22), (0, 0, 1), rect(-7.2, -1.6, 6.8, 1.7, 0.8), 3.2, 73, "Primary", None)
    fr = slab(up, (1.4, 1.8, 26.6), (0.1, 1, -0.1), (0, 0, 1), rect(-6.4, -6.2, 6.6, 5.8, 2.0), 3.0, 74, shift=(0.8, 0.7))
    bk = slab(up, (1.4, -8.6, 27.0), (0, -1, 0), (0, 0, 1), rect(-6.8, -6.0, 6.4, 6.0, 2.0), 3.0, 75, shift=(-0.8, 0.7))
    ff = face(at_(rs, 0, 0, 3.55), rs[1], rs[2], rs[3])
    for u in (-4.0, 0, 4.0):
        f_ = face(at_(rs, u, 0, 3.4), rs[1], rs[2], rs[3])
        up.slab("Hardware", f_, box(-0.7, -2.3, 0.7, 2.3, 0.3), 0.6, 0.15)
        for v in (-1.6, 1.6):
            up.bolt(f_, 0, v, 0.62, 0.36, "Gold")
    for s_, v, n in ((tp, -5.8, 3.0), (tp, 5.8, 3.0), (os_, -3.8, 2.9), (fr, -4.8, 2.8), (fr, 4.4, 2.8), (bk, -4.6, 2.8), (bk, 4.4, 2.8)):
        studs(up, s_, (-4.2, -1.4, 1.4, 4.2), v, n)
    for i, s_ in enumerate((tp, os_, fr, bk)):
        chips_(up, at_(s_, 3.0, -4.0, 2.2), 4, 600 + i, 1.4)
    for s_, u, v, n in ((tp, -3.6, 2.2, 4.0), (tp, 4.4, -2.4, 4.0), (os_, 1.6, 0.8, 4.0), (fr, -1.2, -1.4, 3.8), (bk, 1.2, -1.2, 3.8)):
        anchor(up, at_(s_, u, v, n), s_[3], 1.35)
    # upper arm: thinner, bare bone and rams under two slabs
    up.horn("Hardware", [S, S.lerp(E, 0.5) + Vector((0, -0.7, 0)), E], [3.8, 3.1, 3.2], 18)
    for n_, o_, sd in (((1, 0, 0), (3.6, -6.0, 17.2), 81), ((0, -1, 0.25), (0, -9.2, 17.8), 82), ((0.25, 1, -0.2), (0.6, -1.6, 18.0), 83)):
        s_ = slab(up, o_, n_, (S - E), rect(-4.2, -5.6, 4.0, 5.4, 1.6), 2.4, sd, shift=(0.3, -0.8), lift=0.8)
        anchor(up, at_(s_, 0, 0.6, 3.2), s_[3], 1.2)
        studs(up, s_, (-1.8, 1.8), -3.6, 2.4)
        chips_(up, at_(s_, 1.8, 4.6, 1.6), 3, sd * 3, 1.0)
    for s in (1, -1):
        up.piston(S + Vector((s * 4.4, 3.4, -4.0)), E + Vector((s * 4.4, 2.6, 3.4)), 1.15, 0.45)
        for c in (S + Vector((s * 4.4, 3.4, -4.0)), E + Vector((s * 4.4, 2.6, 3.4))):
            spun(up, "Copper", c - Vector((1.3, 0, 0)), c + Vector((1.3, 0, 0)), [(0, 0.7), (0.15, 0.95), (0.85, 0.95), (1, 0.7)], 20)
        braid(up, [(s * 2.4, -0.2, 22.0), (s * 4.0, 0.4, 18.0), (s * 3.2, -2.0, 13.0), (s * 2.8, -5.6, 10.6)], 0.45, "Copper", "Hardware")
    for t_ in (0.30, 0.50, 0.70):
        c = S.lerp(E, t_) + Vector((0, -0.6, 0))
        spun(up, "Hardware", c - (E - S).normalized() * 0.6, c + (E - S).normalized() * 0.6, ring(2.9, 4.1, 1.2, 0.3), 28)

    # ---- big loose stones that hang around the arm, broken from the same crust
    spots = [
        (9.8, -12.0, 4.0, 3.4),
        (5.0, 11.6, 6.0, 3.2),
        (-9.4, 8.6, -5.0, 3.0),
        (10.4, -11.0, -15.0, 3.2),
        (-9.6, -11.4, -8.0, 2.8),
        (9.8, 6.0, 17.0, 2.6),
        (-3.0, 12.0, 19.0, 2.2),
        (9.4, 10.0, 12.0, 2.2),
    ]
    for i, (x, y, z, s) in enumerate(spots):
        q = b.node(f"stone{i}", (x, y, z))
        d_ = random.Random(300 + i)
        c = Vector((x, y, z))
        P = [
            Vector(
                (
                    d_.uniform(-0.25, 0.25) + math.cos(a) * d_.uniform(0.7, 1.05),
                    d_.uniform(-0.25, 0.25) + math.sin(a) * d_.uniform(0.7, 1.05),
                    h * d_.uniform(0.7, 1.15),
                )
            )
            * s
            for h in (-0.8, 0.15, 0.8)
            for a in [TAU * (k_ + h) / 6 for k_ in range(6)]
        ]
        emit(q, "Rock", hull([p - c * 0 for p in P if p.z < 0.3 * s]))
        emit(q, "Primary" if i in (1, 4) else "Secondary", hull([Vector((p.x * 0.86, p.y * 0.86, p.z)) + Vector((0, 0, 0.12)) for p in P if p.z > 0]))
    for name, nd in (("up", up), ("fo", fo), ("ha", ha), ("sF", slabF), ("sH", slabH)):
        vs = [v.co for m in nd.mesh.values() for v in m.verts]
        print(name, [(round(min(v[i] for v in vs), 1), round(max(v[i] for v in vs), 1)) for i in range(3)])
    b.spots["rift"] = [list(p) for p, w in RIFT]
    b.shine = dict(
        Primary=(0.1, 0.7),
        Secondary=(0.25, 0.62),
        Accent=(0.55, 0.42),
        Hardware=(0.75, 0.38),
        Detail=(0.9, 0.3),
        Copper=(0.9, 0.3),
        Rock=(0.25, 0.6),
        Gold=(0.9, 0.25),
        Ivory=(0.2, 0.5),
        Red=(0.3, 0.5),
    )

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    fit = b._fit

    def press(objects):
        free = [o for o in objects if re.sub(r"\.\d+$", "", o.name) in LOOSE_MESHES]
        fit([o for o in objects if o not in free])
        for o in free:
            o.data.transform(Matrix.Diagonal((*b.squeezed, 1)))

    b._fit = press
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
