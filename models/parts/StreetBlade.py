"""Street blade, "Chop Shop": a car shear from a body shop, painted like a lowrider. y forward, z up. Mount at y = -22

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Street"
PAINTS = {
    "Primary": "#c2126a",
    "Secondary": "#5b1fa8",
    "Accent": "#12b9c4",
    "Hardware": "#15161b",
    "Detail": "#a9b2c0",
    "Copper": "#d8783a",
    "Red": "#d5202c",
    "Gold": "#f7bd2a",
    "Ivory": "#f4efe2",
}
MESHES = {
    "Primary.HaloA": [("jaw", ("Accent", "Detail", "Gold", "Hardware", "Ivory", "Primary", "Secondary"))],
    "Glow.HaloA": [("jaw", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail", "Red"))],
    "Accent": [("*", ("Secondary", "Accent", "Ivory", "Copper"))],
    "Primary": [("*", ("Gold", "Hardware", "Primary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"jaw": ((0.0, -6.0, -0.044), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.104, 22.246, 6.008)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Cyan and pink neon: the outer ring and the jaw are cyan, the inner ring and the tube underneath are pink.
    x, y, z = points.T
    out = np.hypot(y + 6.0, z)
    pink = ((out < 2.4) & (abs(x) > 1.1)) | ((z < -0.5) & (out > 4.0))
    base = np.where(pink[:, None], (1.0, 0.11, 0.38), (0.09, 0.55, 1.0))
    # A light runs around each ring and along each tube.
    way = np.where(out < 4.0, np.arctan2(z, y + 6.0) * 2.0, y * 0.55)
    run = np.clip(np.cos(way), 0, 1) ** 6
    base = base + (np.array((0.62, 0.72, 0.8)) - base) * run[:, None]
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
    b = Remake("StreetBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def ccw(pts):
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        return pts if a > 0 else pts[::-1]

    HY, HZ = -6.0, 0.0

    def plate(q, ch, pts, x0, x1, c=0.12, o=(0, 0)):
        q.slab(ch, frame((x0, 0, 0), Y, Z), ccw([(y - o[0], z - o[1]) for y, z in pts]), x1 - x0, min(c, (x1 - x0) * 0.4), both=True)

    def pair(q, ch, pts, x0, x1, c=0.1, o=(0, 0)):
        plate(q, ch, pts, x0, x1, c, o)
        plate(q, ch, pts, -x1, -x0, c, o)

    def bolt(q, y, z, x, r=0.2, ch="Detail", o=(0, 0)):
        for s in (1, -1):
            q.bolt(face((s * x, y - o[0], z - o[1]), Y, Z, (s, 0, 0)), 0, 0, 0, r, ch)

    def mdisc(q, ch, y, z, x0, x1, prof, n=32):
        for s in (1, -1):
            spun(q, ch, (s * x0, y, z), (s * x1, y, z), prof, n)

    def ring(q, ch, y, z, x0, x1, r0, r1, n=48):
        mdisc(q, ch, y, z, x0, x1, [(0, r1), (0.75, r1), (1, r1 - 0.1), (1, r0 + 0.1), (0.75, r0), (0, r0), (0, r1)], n)

    def stripe(q, pts, x, r=0.085, ch="Gold", o=(0, 0), smooth=4):
        for s in (1, -1):
            pipe(q, ch, [(s * x, y - o[0], z - o[1]) for y, z in pts], r, 6, smooth)

    # ---- the bearing on the mech and a chrome bulkhead
    spun(p, "Hardware", (0, -22, 0), (0, -20.9, 0), [(0, 1.6), (0.15, 2.05), (0.8, 2.05), (1, 1.7)], 32)
    spun(p, "Detail", (0, -21.0, 0), (0, -20.6, 0), [(0, 1.75), (0.6, 1.75), (1, 1.5)], 32)
    boltring(p, (0, -20.6, 0), (1, 0, 0), (0, 0, 1), 1.25, 8, 0.2)
    plate(p, "Secondary", [(-21.0, -5.2), (-19.9, -5.8), (-19.9, 4.6), (-21.0, 3.8)], -1.6, 1.6, 0.25)
    for z in (-4.4, -2.4, 2.0):
        bolt(p, -20.45, z, 1.6, 0.22, "Gold")
    # the frame: two side rails that carry the hinge, with openings
    pair(p, "Primary", [(-20.0, 0.2), (-10.0, -0.2), (-6.0, -1.4), (-6.0, 1.4), (-10.0, 1.7), (-20.0, 1.7)], 0.9, 1.35, 0.14)
    pair(p, "Primary", [(-20.0, -1.9), (-11.0, -1.9), (-7.0, -3.6), (-4.6, -2.8), (-9.6, -0.7), (-20.0, -0.7)], 0.9, 1.35, 0.14)
    for y in (-18.6, -15.0, -11.6):
        pair(p, "Detail", [(y, -0.75), (y + 0.55, -0.75), (y + 1.05, 0.25), (y + 0.5, 0.25)], 0.95, 1.3, 0.08)
    stripe(p, [(-19.6, 1.35), (-15, 1.4), (-10, 1.3), (-7.5, 1.0)], 1.38)
    stripe(p, [(-19.6, -1.55), (-14, -1.55), (-11, -1.55), (-7.6, -2.9)], 1.38)
    for i in range(4):
        y = -18.6 + i * 2.1
        pair(p, "Ivory", [(y, 0.35), (y + 1.5, 0.55), (y + 0.3, 0.72)], 1.3, 1.4, 0.02)
        pair(p, "Accent", [(y + 0.2, -1.35), (y + 1.7, -1.15), (y + 0.5, -0.98)], 1.3, 1.4, 0.02)
    for y in (-19.4, -16.6, -13.4):
        bolt(p, y, 0.75, 1.35, 0.2)
        bolt(p, y, -1.3, 1.35, 0.2)

    # ---- the hydraulics of a lowrider underneath: two batteries, a chrome pump and its tank, red and gold lines
    for y0 in (-19.7, -16.7):
        plate(p, "Hardware", [(y0, -5.3), (y0 + 2.6, -5.3), (y0 + 2.6, -2.6), (y0, -2.6)], -1.45, 1.45, 0.2)
        plate(p, "Gold", [(y0 - 0.05, -4.45), (y0 + 2.65, -4.45), (y0 + 2.65, -3.45), (y0 - 0.05, -3.45)], -1.55, 1.55, 0.08)
        for k, ch in ((0, "Red"), (1, "Detail")):
            spun(p, ch, (0, y0 + 0.6 + k * 1.4, -2.65), (0, y0 + 0.6 + k * 1.4, -2.05), [(0, 0.35), (0.7, 0.35), (0.75, 0.22), (1, 0.2)], 12)
        for x in (-0.9, 0.9):
            pipe(p, "Red", [(x, y0 + 0.6, -2.2), (x * 1.3, y0 + 1.3, -1.8), (x, y0 + 2.0, -2.2)], 0.13, 8, 6)
    pair(p, "Detail", [(-20.0, -5.95), (-13.6, -5.95), (-13.6, -5.3), (-20.0, -5.3)], 0.5, 1.6, 0.1)
    spun(
        p, "Detail", (0, -13.6, -4.0), (0, -10.4, -4.0), [(0, 0.8), (0.05, 1.3), (0.2, 1.3), (0.25, 1.05), (0.75, 1.05), (0.8, 1.3), (0.95, 1.3), (1, 0.8)], 32
    )
    for y in (-13.0, -12.3, -11.6):
        spun(p, "Gold", (0, y, -4.0), (0, y + 0.25, -4.0), [(0, 1.15), (1, 1.15)], 32)
    spun(p, "Secondary", (0, -10.4, -4.0), (0, -8.8, -4.0), [(0, 0.9), (0.6, 0.85), (1, 0.45)], 24)
    spun(p, "Gold", (0, -12.0, -3.0), (0, -12.0, -2.2), [(0, 0.4), (0.6, 0.4), (0.7, 0.55), (1, 0.45)], 8)
    for s in (1, -1):
        braid(
            p, [(s * 1.15, -10.6, -3.6), (s * 1.75, -11.2, -2.4), (s * 1.8, -12.6, -0.6), (s * 1.65, -14.6, 1.0), (s * 1.3, -15.6, 2.8)], 0.18, "Gold", "Detail"
        )
        pipe(p, "Copper", [(s * 1.0, -13.4, -4.6), (s * 1.5, -15.0, -5.6), (s * 1.6, -18.5, -5.6), (s * 1.5, -19.9, -4.0)], 0.14, 8, 5)

    # ---- the big cylinder that bites: barrel and rod are pieces of their own
    A = (-19.7, 3.5)
    B = (-11.6, 4.0)
    ax = Vector((0, B[0] - A[0], B[1] - A[1]))
    L = ax.length
    d = ax / L
    bar = b.node("barrel", (0, A[0], A[1]), None, 0.02)
    spun(bar, "Secondary", d * 0.2, d * 4.9, [(0, 0.9), (0.06, 1.25), (0.94, 1.25), (1, 1.0)], 28)
    for t in (0.5, 4.2):
        spun(bar, "Detail", d * t, d * (t + 0.55), [(0, 1.3), (0.2, 1.45), (0.8, 1.45), (1, 1.3)], 28)
    for t in (1.7, 2.3, 2.9):
        spun(bar, "Gold", d * t, d * (t + 0.22), [(0, 1.32), (1, 1.32)], 28)
    spun(bar, "Detail", d * -0.2, d * 0.5, [(0, 0.6), (1, 0.9)], 20)
    rod = b.node("rod", (0, A[0], A[1]), None, 0.02)
    spun(rod, "Detail", d * 3.5, d * (L - 0.4), [(0, 0.66), (1, 0.66)], 24)
    spun(rod, "Gold", d * (L - 1.5), d * (L - 0.7), [(0, 0.7), (0.3, 0.95), (1, 0.85)], 8)
    spun(rod, "Hardware", d * L + Vector((-1.1, 0, 0)), d * L + Vector((1.1, 0, 0)), [(0, 0.5), (0.1, 0.75), (0.9, 0.75), (1, 0.5)], 20)
    spun(rod, "Gold", d * L + Vector((-1.35, 0, 0)), d * L + Vector((1.35, 0, 0)), [(0, 0.3), (1, 0.3)], 6)
    plate(p, "Detail", [(-20.2, 2.2), (-19.2, 2.6), (-19.0, 4.2), (-20.2, 4.6)], -1.1, 1.1, 0.15)
    mdisc(p, "Gold", A[0], A[1], 1.05, 1.4, [(0, 0.45), (1, 0.35)], 6)
    b.spots.update(hinge=[HY, HZ], A=list(A), B=list(B))

    # ---- two thick knives. Each is given by stations: (spine point, bevel line, cutting edge) as (y, z)
    def solid(q, ch, rings):
        bm = bmesh.new()
        made = [[bm.verts.new(v) for v in ring] for ring in rings]
        n = len(made[0])
        for lo, hi in zip(made, made[1:]):
            for i in range(n):
                bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
        bm.faces.new(made[0])
        bm.faces.new(made[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        m = bpy.data.meshes.new("s")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    def mix_(a, b, k):
        return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)

    T0, T1, T2 = 0.82, 0.95, 0.7  # half thickness at the spine's shoulder, at the bevel line, at the spine

    def knife(q, st, o=(0, 0)):
        V3 = lambda x, pt: (x, pt[0] - o[0], pt[1] - o[1])
        solid(q, "Primary", [[V3(-T2, a), V3(T2, a), V3(T1, b_), V3(-T1, b_)] for a, b_, c in st])
        mids = [mix_(b_, c, 0.5) for a, b_, c in st[:-1]] + [st[-1][2]]
        # the forged black flat, then the chrome that is ground down to the cutting line
        solid(q, "Hardware", [[V3(-T1 - 0.06, b_), V3(T1 + 0.06, b_), V3(T1 * 0.72, m), V3(-T1 * 0.72, m)] for (a, b_, c), m in zip(st, mids)])
        solid(q, "Detail", [[V3(-T1 * 0.74, m), V3(T1 * 0.74, m), V3(0.09, c), V3(-0.09, c)] for (a, b_, c), m in zip(st, mids)])
        for k, ch, r in ((0, "Secondary", 0.3), (1, "Gold", 0.12), (2, "Ivory", 0.085)):
            xs = (0,) if k == 2 else ((0,) if k == 0 else (1, -1))
            for sx in xs:
                pipe(q, ch, [(sx * (T1 + 0.08), pt[k][0] - o[0], pt[k][1] - o[1]) for pt in st], r if k else 0.3, 8, 3)

    def fittings(q, st, o=(0, 0)):
        """A ground step along the bevel, clamps over the spine and the bolts that hold the blade insert."""
        V3 = lambda x, pt: (x, pt[0] - o[0], pt[1] - o[1])
        mid = [mix_(b_, c, 0.42) for a, b_, c in st[:-1]] + [st[-1][2]]
        for sx in (1, -1):

            def hx(k, i):
                return sx * (T1 + 0.06 + (0.09 - T1 - 0.06) * k)

            pipe(q, "Secondary", [V3(hx(0.42, i), m) for i, m in enumerate(mid)], 0.11, 6, 3)
        for i in (1, 2, 3):
            a, b_, c = st[i]
            m = mix_(a, b_, 0.5)
            for sx in (1, -1):
                (y, z) = mix_(b_, c, 0.2)
                q.bolt(face((sx * (T1 - 0.1), y - o[0] + 0.9, z - o[1]), Y, Z, (sx, 0, 0)), 0, 0, 0, 0.24, "Gold")
            y, z = a
            d = 1 if a[1] > c[1] else -1
            plate(
                q, "Detail", [(y + 1.6, z - d * 1.0), (y + 2.5, z - d * 1.0), (y + 2.8, z + d * 0.12), (y + 1.9, z + d * 0.12)], -T1 - 0.12, T1 + 0.12, 0.1, o
            )

    def flames(q, x, shapes, o=(0, 0)):
        for ch, dx, pts in shapes:
            pair(q, ch, pts, x, x + dx, 0.02, o)

    # the fixed lower knife
    LO = [
        ((-5.6, -3.6), (-5.0, -2.6), (-4.4, -0.9)),
        ((-1.0, -5.3), (-0.8, -3.4), (-0.6, -1.55)),
        ((5.0, -5.65), (5.0, -4.15), (5.0, -2.5)),
        ((11.0, -5.65), (11.0, -4.8), (11.0, -3.25)),
        ((15.5, -5.35), (15.5, -4.85), (15.8, -3.7)),
        ((18.6, -4.3), (18.5, -4.2), (18.6, -4.1)),
    ]
    knife(p, LO)
    fittings(p, LO)
    flames(
        p,
        0.9,
        [
            ("Secondary", 0.12, [(-2.6, -4.7), (1.5, -5.35), (9.0, -5.35), (2.6, -4.85), (7.0, -4.7), (0.5, -4.2), (3.5, -3.75), (-2.6, -3.1)]),
            ("Ivory", 0.17, [(-2.6, -4.35), (1.0, -4.8), (5.0, -4.9), (0.6, -4.4), (3.4, -4.15), (-0.6, -3.85), (0.8, -3.35), (-2.6, -3.3)]),
            ("Accent", 0.21, [(-2.6, -4.1), (0.4, -4.3), (2.0, -4.35), (-0.8, -3.95), (-2.6, -3.7)]),
        ],
    )
    for y, z in ((10.6, -5.25),):
        pair(p, "Gold", [(y - 2.0, z), (y, z - 0.6), (y + 2.0, z), (y, z + 0.6)], 0.9, 1.02, 0.03)
        pair(p, "Accent", [(y - 1.2, z), (y, z - 0.36), (y + 1.2, z), (y, z + 0.36)], 0.98, 1.1, 0.02)
    for y, z in ((-1.8, -2.7), (6.4, -5.25), (14.4, -5.1)):
        bolt(p, y, z, 1.0, 0.26)
    # the slot the hook goes past: a hardened wear block at the lower point
    pair(p, "Hardware", [(14.4, -4.9), (17.2, -4.6), (17.4, -4.1), (14.4, -4.3)], 0.85, 1.12, 0.06)
    # a neon tube under the jaw on chrome clips
    tl = b.node("under", (0, 0, 0), None, 0)
    for s in (1, -1):
        pipe(
            tl,
            "Glow",
            [
                (s * 1.12, -2.6, -5.35),
                (s * 1.12, 1.0, -5.65),
                (s * 1.12, 5.0, -5.75),
                (s * 1.12, 11.0, -5.68),
                (s * 1.12, 15.3, -5.45),
                (s * 1.12, 18.0, -4.55),
            ],
            0.17,
            10,
            8,
        )
        for y, z in ((-2.6, -5.35), (4.0, -5.73), (11.0, -5.68), (18.0, -4.55)):
            spun(p, "Detail", (s * 1.12, y - 0.2, z), (s * 1.12, y + 0.2, z), [(0, 0.22), (1, 0.22)], 12)
            pipe(p, "Hardware", [(s * 0.5, y, z + 0.5), (s * 1.1, y, z + 0.1)], 0.14, 6, 1)

    # ---- the upper knife on the hinge: a hooked beak that shears down past the lower point. Built at its widest
    q = b.node("jaw", (0, HY, HZ), None, 0.06)
    O = (HY, HZ)
    UP = [
        ((-6.0, 3.3), (-5.2, 2.2), (-4.4, 0.85)),
        ((-1.0, 5.1), (-0.8, 3.1), (-0.6, 1.2)),
        ((5.0, 5.7), (5.0, 3.85), (5.0, 2.3)),
        ((11.0, 5.7), (11.0, 4.45), (11.0, 3.05)),
        ((16.0, 5.65), (15.6, 4.6), (15.2, 3.45)),
        ((19.6, 5.05), (18.6, 3.9), (17.8, 2.95)),
        ((21.6, 3.3), (20.1, 2.6), (19.2, 1.9)),
        ((21.9, 1.2), (20.9, 1.1), (20.0, 0.7)),
        ((21.1, -1.25), (21.05, -1.2), (21.0, -1.3)),
    ]
    knife(q, UP, O)
    fittings(q, UP, O)
    flames(
        q,
        0.9,
        [
            ("Secondary", 0.12, [(-3.2, 4.3), (2.0, 5.15), (11.0, 5.3), (4.0, 4.8), (9.0, 4.45), (1.5, 4.0), (4.5, 3.4), (-3.2, 2.9)]),
            ("Ivory", 0.17, [(-3.2, 4.0), (1.0, 4.45), (6.0, 4.5), (1.2, 4.05), (4.4, 3.8), (0.0, 3.55), (1.6, 3.1), (-3.2, 3.0)]),
            ("Accent", 0.21, [(-3.2, 3.75), (0.6, 3.95), (2.6, 3.9), (0.0, 3.55), (-3.2, 3.3)]),
        ],
        O,
    )
    for y, z in ((12.4, 4.95),):
        pair(q, "Gold", [(y - 2.0, z), (y, z - 0.6), (y + 2.0, z), (y, z + 0.6)], 0.88, 1.0, 0.03, O)
        pair(q, "Accent", [(y - 1.2, z), (y, z - 0.36), (y + 1.2, z), (y, z + 0.36)], 0.96, 1.08, 0.02, O)
    for y, z in ((-1.8, 2.9), (7.4, 4.95), (17.6, 4.6), (20.6, 2.95)):
        bolt(q, y, z, 0.98, 0.26, "Detail", O)
    # the tail that the cylinder pushes
    plate(q, "Secondary", [(-12.6, 3.4), (-11.6, 3.0), (-6.6, 0.9), (-4.4, 2.6), (-7.0, 4.9), (-11.4, 5.0), (-12.6, 4.6)], -0.5, 0.5, 0.2, O)
    stripe(q, [(-11.8, 4.6), (-7.4, 4.45), (-5.6, 2.9)], 0.54, 0.085, "Gold", O, 2)
    for s in (1, -1):
        pipe(q, "Glow", [(s * 0.9, y - HY, z - HZ) for y, z in ((-2.4, 5.1), (3.0, 5.74), (8.0, 5.8), (14.0, 5.77), (18.4, 5.45))], 0.15, 10, 8)
        for y, z in ((-2.4, 5.08), (5.0, 5.77), (12.0, 5.8), (18.4, 5.42)):
            spun(q, "Detail", (s * 0.9, y - 0.2 - HY, z - HZ), (s * 0.9, y + 0.2 - HY, z - HZ), [(0, 0.2), (1, 0.2)], 12)
            pipe(q, "Hardware", [(s * 0.45, y - HY, z - 0.4 - HZ), (s * 0.9, y - HY, z - 0.08 - HZ)], 0.13, 6, 1)

    # ---- the hinge: a chrome wire wheel with two neon rings behind its spokes and a three-eared gold spinner
    spun(p, "Hardware", (-1.2, HY, HZ), (1.2, HY, HZ), [(0, 4.0), (1, 4.0)], 48)
    ring(p, "Hardware", HY, HZ, 1.2, 1.7, 3.85, 4.7)
    ring(p, "Ivory", HY, HZ, 1.65, 1.78, 4.0, 4.25)
    ring(p, "Detail", HY, HZ, 1.55, 1.95, 3.45, 3.9)
    for name, r0, r1 in (("neonA", 2.82, 3.32), ("neonB", 1.45, 1.9)):
        g = b.node(name, (0, 0, 0), None, 0)
        ring(g, "Glow", HY, HZ, 1.2, 1.5, r0, r1)
    ring(p, "Detail", HY, HZ, 1.2, 1.68, 2.35, 2.55)
    for s in (1, -1):
        for i in range(10):
            a = TAU * i / 10
            for tw, ch in ((0.55, "Gold"), (-0.55, "Gold")):
                pipe(
                    p,
                    ch,
                    [
                        (s * (1.92 if tw > 0 else 1.8), HY + math.cos(a) * 0.8, HZ + math.sin(a) * 0.8),
                        (s * 1.72, HY + math.cos(a + tw) * 3.55, HZ + math.sin(a + tw) * 3.55),
                    ],
                    0.085,
                    6,
                    1,
                )
    sp = b.node("spinner", (0, HY, HZ), None, 0.02)
    for s in (1, -1):
        spun(sp, "Gold", (s * 1.5, 0, 0), (s * 1.98, 0, 0), [(0, 1.0), (0.6, 0.95), (1, 0.55)], 28)
        for i in range(3):
            a = TAU * i / 3
            e, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            sp.bent(
                "Gold",
                [Vector((s * 1.86, 0, 0)) + e * 0.5, Vector((s * 1.9, 0, 0)) + e * 1.45 + t * 0.12, Vector((s * 1.92, 0, 0)) + e * 2.15 + t * 0.38],
                [0.75, 0.45, 0.22],
                0.18,
                t,
                0.05,
            )
        spun(sp, "Accent", (s * 1.92, 0, 0), (s * 2.1, 0, 0), [(0, 0.42), (1, 0.24)], 6)
    chips(p, 8, 3, "Hardware", 0.5)
    b.shine = dict(
        Primary=(0.65, 0.2),
        Secondary=(0.65, 0.22),
        Accent=(0.55, 0.25),
        Detail=(0.9, 0.4),
        Hardware=(0.6, 0.35),
        Copper=(0.95, 0.25),
        Red=(0.3, 0.35),
        Gold=(0.9, 0.2),
        Ivory=(0.35, 0.22),
    )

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
