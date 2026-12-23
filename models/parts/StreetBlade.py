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
    "Detail": "#e4e8ee",
    "Copper": "#d8783a",
    "Red": "#d5202c",
    "Gold": "#f7bd2a",
    "Ivory": "#f4efe2",
}
MESHES = {
    "Primary.HaloA": [("jaw", ("Accent", "Detail", "Gold", "Hardware", "Ivory", "Primary", "Secondary"))],
    "Glow.HaloA": [("jaw", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Gold", "Primary", "Ivory", "Red"))],
    "Detail": [("*", ("Detail", "Copper"))],
    "Accent": [("*", ("Hardware", "Accent", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"rod": ((0.0, -19.751, 3.497), (-0.008, -0.0, 0.0)), "jaw": ((0.0, -6.0, -0.33), None), "under": ((0.0, 0.0, 0.131), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.104, 22.004, 6.124)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Cyan and pink neon: the outer ring and the jaw are cyan, the inner ring and the tube underneath are pink.
    x, y, z = points.T
    out = np.hypot(y + 6.0, z + 0.33)
    pink = ((out < 2.4) & (abs(x) > 1.1)) | ((z < -0.5) & (out > 4.0))
    base = np.where(pink[:, None], (1.0, 0.11, 0.38), (0.09, 0.55, 1.0))
    # A light runs around each ring and along each tube.
    way = np.where(out < 4.0, np.arctan2(z + 0.33, y + 6.0) * 2.0, y * 0.55)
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

    # ---- the fixed lower jaw: two chords, webs with openings between them, a chrome cutting edge and teeth
    def inner_lo(y):
        return -1.05 - 0.075 * max(0, y - 2) if y < 18 else -2.25 + 0.12 * (y - 18)

    plate(
        p,
        "Primary",
        [
            (-8.6, -3.6),
            (-3.0, -5.75),
            (6.0, -5.6),
            (13.0, -4.5),
            (19.0, -3.5),
            (21.2, -2.1),
            (19.6, -3.0),
            (12.6, -3.5),
            (5.0, -4.3),
            (-2.0, -4.3),
            (-5.6, -3.0),
        ],
        -0.85,
        0.85,
        0.2,
    )
    plate(
        p,
        "Primary",
        [(-7.0, -2.2), (2.0, -2.7), (10.0, -3.0), (17.6, -3.1), (21.0, -2.4), (22.0, -0.6), (20.4, -1.5), (17.0, -1.9), (2.0, -1.0), (-7.0, -1.0)],
        -0.85,
        0.85,
        0.2,
    )
    for y0, y1 in ((-3.2, -1.4), (2.6, 4.2), (8.4, 9.8), (13.6, 14.8)):
        plate(p, "Primary", [(y0, -4.5), (y0 + 1.1, -4.5), (y1 + 1.3, -2.3), (y1 + 0.2, -2.3)], -0.7, 0.7, 0.1)
    plate(
        p,
        "Detail",
        [
            (-5.0, -1.05),
            (2.0, -1.05),
            (10.0, -1.45),
            (17.0, -1.95),
            (20.4, -1.5),
            (22.0, -0.55),
            (20.6, -0.95),
            (17.0, -1.35),
            (10.0, -0.85),
            (2.0, -0.5),
            (-5.0, -0.55),
        ],
        -0.3,
        0.3,
        0.2,
    )

    def lo_in(y):
        return -0.5 - 0.6 * max(0, y - 2) / 15

    for i in range(5):
        y0 = -2.4 + i * 4.0
        y1 = y0 + 3.7
        pair(p, "Detail", [(y0, lo_in(y0) - 0.85), (y1, lo_in(y1) - 0.85), (y1 - 0.15, lo_in(y1) + 0.42), (y0 + 0.15, lo_in(y0) + 0.42)], 0.3, 0.62, 0.1)
        plate(
            p,
            "Ivory",
            [(y0 + 0.15, lo_in(y0) + 0.36), (y1 - 0.15, lo_in(y1) + 0.36), (y1 - 0.3, lo_in(y1) + 0.56), (y0 + 0.3, lo_in(y0) + 0.56)],
            -0.12,
            0.12,
            0.05,
        )
        for y in (y0 + 0.8, y1 - 0.8):
            bolt(p, y, lo_in(y) - 0.35, 0.62, 0.22, "Hardware")
    plate(p, "Detail", [(-5.4, -0.6), (-2.6, -0.7), (-3.4, 1.0), (-4.6, 0.1)], -0.4, 0.4, 0.1)
    pair(p, "Detail", [(17.4, -3.2), (21.0, -2.4), (22.0, -0.55), (20.2, -1.5), (18.0, -1.95)], 0.8, 1.0, 0.05)
    plate(p, "Secondary", [(-6.6, -4.2), (3.2, -4.5), (3.4, -2.3), (-6.6, -1.6)], -0.62, 0.62, 0.1)
    plate(p, "Secondary", [(8.6, -4.3), (13.9, -3.9), (13.9, -2.6), (8.6, -2.7)], -0.55, 0.55, 0.1)
    for y, z in ((-1.6, -3.3), (11.4, -3.35)):
        pair(p, "Gold", [(y - 1.5, z), (y, z - 0.65), (y + 1.5, z), (y, z + 0.65)], 0.6, 0.72, 0.03)
        pair(p, "Accent", [(y - 0.9, z), (y, z - 0.38), (y + 0.9, z), (y, z + 0.38)], 0.7, 0.8, 0.03)
    # paint: violet and pearl scallops, gold pinstripes
    pair(p, "Secondary", [(-5.0, -5.0), (0.5, -5.35), (9.0, -4.75), (2.0, -4.7), (-4.0, -4.3)], 0.8, 0.93, 0.03)
    pair(p, "Ivory", [(-4.2, -2.55), (1.0, -2.15), (9.5, -2.5), (1.5, -1.6), (-4.6, -1.5)], 0.82, 0.95, 0.03)
    pair(p, "Accent", [(-3.4, -2.3), (0.5, -2.1), (5.0, -2.25), (0.8, -1.8), (-3.8, -1.8)], 0.9, 1.0, 0.02)
    pair(p, "Ivory", [(10.2, -2.6), (15.5, -2.55), (20.0, -2.0), (16.0, -2.25)], 0.82, 0.95, 0.03)
    stripe(p, [(-7.6, -3.8), (-3.0, -5.4), (6.0, -5.25), (13.0, -4.2), (19.0, -3.2), (20.8, -2.1)], 0.9)
    stripe(p, [(-6.0, -2.0), (2.0, -2.45), (10.0, -2.75), (17.4, -2.85), (20.6, -2.2), (21.5, -1.0)], 0.9)
    for y, z in ((-6.6, -1.6), (-2.2, -4.9), (5.6, -4.85), (11.4, -3.9), (17.0, -3.45), (6.8, -2.0), (14.0, -2.4), (19.6, -2.45)):
        bolt(p, y, z, 0.88, 0.2)
    plate(
        p,
        "Detail",
        [(-3.0, -5.75), (6.0, -5.6), (13.0, -4.5), (19.0, -3.5), (21.2, -2.1), (18.8, -2.95), (12.8, -3.95), (5.8, -4.95), (-3.0, -5.1)],
        -0.98,
        0.98,
        0.12,
    )
    # a neon tube under the jaw on chrome clips
    tl = b.node("under", (0, 0, 0), None, 0)
    for s in (1, -1):
        pipe(tl, "Glow", [(s * 1.12, -3.0, -5.75), (s * 1.12, 2.0, -5.95), (s * 1.12, 8.0, -5.4), (s * 1.12, 14.0, -4.5), (s * 1.12, 18.6, -3.75)], 0.17, 10, 8)
        for y, z in ((-3.0, -5.75), (4.0, -5.82), (11.0, -4.95), (18.6, -3.75)):
            spun(p, "Detail", (s * 1.12, y - 0.2, z), (s * 1.12, y + 0.2, z), [(0, 0.3), (1, 0.3)], 12)
            pipe(p, "Hardware", [(s * 0.7, y, z + 0.55), (s * 1.1, y, z + 0.12)], 0.14, 6, 1)

    # ---- the upper jaw, that opens and closes on the hinge
    q = b.node("jaw", (0, HY, HZ), None, 0.06)
    O = (HY, HZ)
    plate(
        q,
        "Primary",
        [
            (-6.0, 3.2),
            (-2.0, 5.0),
            (6.0, 5.95),
            (14.0, 5.9),
            (19.6, 5.1),
            (21.9, 3.4),
            (21.0, 1.2),
            (20.2, 3.3),
            (18.0, 4.3),
            (13.0, 4.7),
            (6.0, 4.6),
            (-0.5, 3.7),
            (-4.0, 2.4),
        ],
        -0.6,
        0.6,
        0.18,
        O,
    )
    plate(
        q,
        "Primary",
        [(-6.0, 0.5), (2.0, 1.25), (12.0, 2.35), (18.4, 3.0), (20.4, 3.0), (20.0, 4.2), (17.6, 3.9), (12.0, 3.35), (2.0, 2.3), (-6.0, 2.2)],
        -0.6,
        0.6,
        0.18,
        O,
    )
    for y0 in (-1.4, 4.2, 9.6, 14.4):
        plate(
            q, "Primary", [(y0, 2.0 + 0.085 * y0), (y0 + 1.0, 2.1 + 0.085 * y0), (y0 + 2.2, 4.9 + 0.02 * y0), (y0 + 1.2, 4.9 + 0.02 * y0)], -0.48, 0.48, 0.1, O
        )
    plate(q, "Secondary", [(-5.6, 1.6), (3.6, 2.6), (3.6, 4.9), (-2.0, 4.6), (-5.6, 3.0)], -0.42, 0.42, 0.08, O)
    plate(q, "Secondary", [(9.6, 3.4), (14.6, 3.85), (14.6, 5.2), (9.6, 5.2)], -0.36, 0.36, 0.08, O)
    for y, z in ((0.0, 3.3), (12.0, 4.35)):
        pair(q, "Gold", [(y - 1.5, z), (y, z - 0.65), (y + 1.5, z + 0.1), (y, z + 0.7)], 0.4, 0.52, 0.03, O)
        pair(q, "Accent", [(y - 0.9, z + 0.02), (y, z - 0.36), (y + 0.9, z + 0.08), (y, z + 0.4)], 0.5, 0.6, 0.03, O)
    plate(
        q,
        "Detail",
        [(-2.0, 5.0), (6.0, 5.95), (14.0, 5.9), (19.6, 5.1), (21.9, 3.4), (19.2, 4.6), (13.8, 5.3), (6.0, 5.35), (-2.2, 4.45)],
        -0.72,
        0.72,
        0.12,
        O,
    )
    # the tail that the cylinder pushes
    plate(q, "Secondary", [(-12.6, 3.4), (-11.6, 3.0), (-6.6, 0.9), (-4.4, 2.6), (-7.0, 4.9), (-11.4, 5.0), (-12.6, 4.6)], -0.5, 0.5, 0.2, O)
    stripe(q, [(-11.8, 4.6), (-7.4, 4.45), (-5.6, 2.9)], 0.54, 0.085, "Gold", O, 2)
    # chrome edge and teeth that face the lower ones
    plate(
        q,
        "Detail",
        [
            (-4.5, 0.5),
            (2.0, 0.85),
            (12.0, 1.95),
            (18.4, 2.6),
            (20.2, 2.5),
            (21.0, 1.1),
            (21.3, 2.9),
            (20.2, 3.15),
            (18.4, 3.1),
            (12.0, 2.45),
            (2.0, 1.35),
            (-4.5, 1.05),
        ],
        -0.26,
        0.26,
        0.18,
        O,
    )

    def up_in(y):
        return 0.75 + 0.12 * max(0, y - 2)

    for i in range(5):
        y0 = -2.2 + i * 4.1
        y1 = y0 + 3.8
        pair(q, "Detail", [(y0 + 0.15, up_in(y0) - 0.35), (y1 - 0.15, up_in(y1) - 0.35), (y1, up_in(y1) + 0.9), (y0, up_in(y0) + 0.9)], 0.3, 0.66, 0.1, O)
        plate(
            q,
            "Ivory",
            [(y0 + 0.3, up_in(y0) - 0.5), (y1 - 0.3, up_in(y1) - 0.5), (y1 - 0.15, up_in(y1) - 0.3), (y0 + 0.15, up_in(y0) - 0.3)],
            -0.12,
            0.12,
            0.05,
            O,
        )
        for y in (y0 + 0.8, y1 - 0.8):
            bolt(q, y, up_in(y) + 0.4, 0.66, 0.22, "Hardware", O)
    pair(q, "Detail", [(19.2, 3.1), (21.0, 1.2), (21.9, 3.4), (19.8, 5.0)], 0.55, 0.76, 0.05, O)
    pair(q, "Secondary", [(-3.0, 4.2), (3.0, 5.35), (12.0, 5.55), (4.0, 4.85), (-1.5, 3.9)], 0.55, 0.68, 0.03, O)
    pair(q, "Ivory", [(-4.6, 1.15), (1.0, 2.15), (10.0, 2.9), (1.5, 1.45), (-4.8, 0.75)], 0.57, 0.7, 0.03, O)
    pair(q, "Accent", [(-3.8, 1.3), (0.6, 1.95), (5.0, 2.3), (0.8, 1.6), (-4.0, 1.0)], 0.66, 0.76, 0.02, O)
    pair(q, "Ivory", [(13.0, 5.15), (17.0, 5.0), (20.4, 3.9), (17.4, 5.45)], 0.55, 0.68, 0.03, O)
    stripe(q, [(-5.6, 3.35), (-2.0, 4.75), (6.0, 5.65), (14.0, 5.6), (19.4, 4.85), (21.4, 3.4), (21.1, 1.8)], 0.66, 0.085, "Gold", O)
    stripe(q, [(-5.4, 1.8), (2.0, 2.05), (12.0, 3.1), (18.0, 3.7), (19.8, 3.85)], 0.66, 0.085, "Gold", O)
    for y, z in ((-2.6, 3.7), (3.8, 5.2), (9.4, 5.35), (15.8, 5.2), (4.6, 2.0), (11.0, 2.75), (16.4, 3.3)):
        bolt(q, y, z, 0.62, 0.2, "Detail", O)
    for s in (1, -1):
        pipe(q, "Glow", [(s * 0.9, y - HY, z - HZ) for y, z in ((-3.0, 4.9), (2.0, 5.75), (8.0, 6.05), (14.0, 5.95), (18.2, 5.45))], 0.15, 10, 8)
        for y, z in ((-3.0, 4.9), (4.0, 5.9), (11.0, 6.05), (18.2, 5.45)):
            spun(q, "Detail", (s * 0.9, y - 0.2 - HY, z - HZ), (s * 0.9, y + 0.2 - HY, z - HZ), [(0, 0.28), (1, 0.28)], 12)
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
        Detail=(0.98, 0.14),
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
