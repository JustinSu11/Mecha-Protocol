"""Street flak, "Pigeon Chaser". A rooftop gun: a stage searchlight on a yoke between two far-apart barrels, covered in pigeon spikes. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Street"
PAINTS = {
    "Primary": "#7fc414",
    "Secondary": "#1c2654",
    "Accent": "#ff6a14",
    "Hardware": "#141519",
    "Detail": "#c6ccd1",
    "Copper": "#d99a45",
    "Red": "#d0281d",
    "Gold": "#f2c12e",
    "Ivory": "#ece8da",
    "Foam": "#31405e",
}
MESHES = {
    "Detail.HaloA": [("vent", ("Accent", "Detail", "Hardware"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Accent": [("*", ("Accent", "Gold", "Foam", "Ivory"))],
    "Primary": [("*", ("Secondary", "Primary", "Copper", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.194, 15.122, 7.004)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The searchlight: a hot bulb in a dark mirror bowl with rings, not one flat disc.
    q = points - np.array([1.15, 0.2, 0.0])
    d = np.array([np.sin(np.radians(48)), np.cos(np.radians(48)), 0.0])
    r = np.linalg.norm(q - np.outer(q @ d, d), axis=1) / 2.78
    base = (
        np.array([(0.03, 0.14, 0.26)])
        + np.outer(np.exp(-(((r - 0.5) / 0.07) ** 2)), (0.06, 0.5, 0.7))
        + np.outer(np.exp(-(((r - 0.84) / 0.06) ** 2)), (0.05, 0.42, 0.6))
    )
    base = base + np.outer(1 - between(0.14, 0.34, r), (1, 1, 1))
    return np.clip(base, 0, 1)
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
    _curve = curve
    b = Remake("StreetFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(5)

    def T_(x, y, z):
        return Matrix.Translation((x, y, z))

    def bx(q, ch, x0, x1, y0, y1, z0, z1, c=0.2, cut=0.15):
        q.slab(ch, frame((0, y0, 0), Z, X), box(z0, x0, z1, x1, cut), y1 - y0, min(c, (y1 - y0) * 0.4))

    def side(x, y, z):
        return face((x, y, z), Y, Z, X)

    def spikes(q, pts, up, along_, L=0.85):  # a strip of pigeon spikes: a base bar and splayed wire needles
        up = Vector(up).normalized()
        a = Vector(along_).normalized()
        across = up.cross(a).normalized()
        q.horn("Hardware", [Vector(pts[0]), Vector(pts[-1])], [0.17, 0.17], 6)
        for c in pts:
            for k in (-0.8, 0, 0.8):
                q.horn("Detail", [Vector(c), Vector(c) + (up + across * k).normalized() * L], [0.065, 0.015], 4)

    def strip(a, c, n):
        a, c = Vector(a), Vector(c)
        return [a.lerp(c, i / (n - 1)) for i in range(n)]

    BX, BZ = -0.6, 4.75
    mouths = []
    for s in (1, -1):
        z = s * BZ
        A = T_(BX, 0, z)
        tube(p, "Detail", [(-4.0, 0.2), (-4.0, 0.58), (12.0, 0.5), (12.0, 0.34), (-3.8, 0.2)], 28, A)
        # the perforated cooling shroud, lime, with rows of holes and clamp rings
        tube(p, "Primary", [(-2.2, 0.55), (-2.2, 0.86), (4.8, 0.86), (4.8, 0.55)], 32, A)
        for k in range(3):
            for i in range(8):
                a = TAU * (i + 0.5 * (k % 2)) / 8
                e = Vector((math.cos(a), 0, math.sin(a)))
                t = Vector((-math.sin(a), 0, math.cos(a)))
                y = -1.65 + k * 2.1
                p.slab("Hardware", face(Vector((BX, y, z)) + e * 0.84, t, yv(1), e), box(-0.17, 0, 0.17, 1.6, 0.16), 0.09, 0.02)
            hoop(p, "Detail", -1.8 + k * 2.1 + 1.82, -1.8 + k * 2.1 + 2.02, 0.55, 0.96, 0.05, 32, A)
        for y in (-2.5, 4.75):
            hoop(p, "Secondary", y, y + 0.55, 0.55, 1.12, 0.12, 32, A)
            boltring(p, (BX, y + 0.58, z), Z, X, 0.95, 6, 0.11)
        spikes(p, strip((BX, -1.7, z + s * 1.0), (BX, 4.3, z + s * 1.0), 9), (0, 0, s), Y, 0.8)
        # the recoil spring in front of the shroud
        coil(p, "Accent", (BX, 5.5, z), (BX, 9.0, z), 0.82, 7, 0.15, 7, 18)
        for y in (5.35, 9.0):
            tube(p, "Gold", [(y, 0.5), (y, 0.92), (y + 0.12, 1.02), (y + 0.32, 0.92), (y + 0.32, 0.5)], 24, A)
        for y in (9.9, 10.9):
            tube(p, "Secondary", [(y, 0.5), (y, 0.76), (y + 0.35, 0.76), (y + 0.35, 0.5)], 24, A)
        # the flash cone: a wide chrome horn with a lime lip and slots near its root
        tube(p, "Detail", [(11.3, 0.45), (11.3, 0.76), (12.2, 0.84), (13.4, 1.25), (14.5, 2.0), (14.5, 1.82), (13.4, 1.05), (12.3, 0.62), (11.4, 0.45)], 36, A)
        tube(p, "Primary", [(14.35, 1.82), (14.35, 2.12), (14.55, 2.22), (15.0, 2.1), (15.0, 1.86), (14.4, 1.75)], 36, A)
        tube(p, "Hardware", [(12.55, 0.9), (12.55, 1.04), (12.85, 1.14), (12.85, 1.0)], 36, A)
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            e = Vector((math.cos(a), 0, math.sin(a)))
            pipe(p, "Hardware", [Vector((BX, 13.1, z)) + e * 1.16, Vector((BX, 14.0, z)) + e * 1.66], 0.11, 6, 1)
        mouths.append([BX, 14.8, z])
        # the breech: navy housing with a lime lid, a cocking lever and an ejection chute
        bx(p, "Secondary", BX - 1.4, BX + 1.4, -8.2, -2.4, z - 1.35, z + 1.35, 0.3, 0.5)
        bx(p, "Primary", BX - 1.0, BX + 1.0, -7.6, -3.0, z + s * 1.3 - 0.18, z + s * 1.3 + 0.18, 0.08, 0.15)
        for y in (-8.0, -2.9):
            bx(p, "Hardware", BX - 1.55, BX + 1.55, y, y + 0.5, z - 1.5, z + 1.5, 0.1, 0.55)
        f = side(BX + 1.4, -5.3, z)
        p.slab("Primary", f, box(-1.9, -0.95, 1.9, 0.95, 0.3), 0.22, 0.06)
        stripes(p, f @ T_(0, 0, 0.22), 2.6, 0.5, 7, "Gold", "Hardware")
        for x in (-1.6, 1.6):
            for yy in (-0.65, 0.65):
                p.bolt(f, x, yy, 0.22, 0.13)
        pipe(p, "Detail", [(BX + 1.5, -6.6, z), (BX + 2.3, -6.6, z), (BX + 2.45, -7.4, z + s * 0.4)], 0.16, 8, 3)
        p.ball("Accent", (BX + 2.45, -7.55, z + s * 0.45), 0.36, 12)
        spikes(p, strip((BX, -7.2, z + s * 1.55), (BX, -3.4, z + s * 1.55), 6), (0, 0, s), Y, 0.7)
        # the shell clip: fat brass rounds lie along the gun and climb from the rear box into the breech
        path = _curve([Vector(v) for v in ((0.4, 0, s * 3.45), (1.7, 0, s * 3.9), (2.25, 0, s * 4.9), (1.8, 0, s * 5.9), (0.7, 0, s * 6.35))], 16)
        for i in range(6):
            c = path[int(i * (len(path) - 1) / 5)]
            y = -10.9 + 0.08 * i
            A = Vector((c.x, y, c.z))
            spun(p, "Copper", A, A + yv(2.6), [(0, 0.4), (0.04, 0.5), (0.08, 0.4), (0.12, 0.47), (0.9, 0.45), (1, 0.38)], 16)
            spun(p, "Red" if i % 2 else "Ivory", A + yv(2.55), A + yv(3.85), [(0, 0.39), (0.35, 0.36), (1, 0.04)], 16)
            for d in (0.5, 1.85):
                spun(p, "Hardware", A + yv(d), A + yv(d + 0.28), [(0, 0.55), (1, 0.55)], 14)
        for d in (0.64, 1.99):
            pipe(p, "Hardware", [Vector((c.x, -10.9 + d, c.z)) for c in path], 0.2, 6, 1)
        bx(p, "Primary", -0.9, 1.3, -11.5, -8.4, min(s * 3.25, s * 3.6), max(s * 3.25, s * 3.6), 0.08, 0.12)

    # ---- the rooftop box behind: corrugated navy sheet, the bearing, and a whirling roof vent on the outer side
    bx(p, "Secondary", -2.6, 1.0, -13.8, -6.2, -3.3, 3.3, 0.3, 0.7)
    for s in (1, -1):
        for i in range(7):
            x = -2.1 + i * 0.48
            p.horn("Foam", [(x, -13.3, s * 3.3), (x, -6.6, s * 3.3)], [0.17, 0.17], 8)
        for y in (-13.5, -6.8):
            bx(p, "Primary", -2.75, 1.15, y, y + 0.5, min(s * 3.0, s * 3.55), max(s * 3.0, s * 3.55), 0.08, 0.2)
        # the struts that carry the breeches
        for y in (-7.4, -3.2):
            p.piston(Vector((BX - 0.4, -7.0 if y < -5 else -6.4, s * 2.9)), Vector((BX - 0.4, y, s * 3.5)), 0.42, 0.22)
    lug(p, (-6, -8.6, 0), (-3.4, -8.6, 0), 2.6)
    spun(p, "Hardware", (-3.6, -8.6, 0), (-2.4, -8.6, 0), [(0, 1.8), (1, 2.1)], 28)
    VX, VY = 1.0, -10.4
    spun(p, "Hardware", (VX, VY, 0), (VX + 0.5, VY, 0), [(0, 2.9), (0.7, 2.9), (1, 2.6)], 40)
    spun(p, "Primary", (VX + 0.45, VY, 0), (VX + 0.9, VY, 0), [(0, 2.65), (1, 2.45)], 40)
    boltring(p, (VX + 0.93, VY, 0), Y, Z, 2.45, 12, 0.14)
    q = b.node("vent", (VX + 1.0, VY, 0), None, 0.02)

    def L(a, r, x=0):
        return Vector((x, math.cos(a) * r, math.sin(a) * r))

    for i in range(14):
        a = TAU * i / 14
        q.bent(
            "Detail",
            [L(a, 2.15, 0), L(a + 0.28, 2.25, 0.9), L(a + 0.55, 1.75, 1.75), L(a + 0.72, 0.8, 2.2)],
            [0.5, 0.72, 0.62, 0.3],
            0.1,
            L(a + math.pi / 2, 1),
            0.02,
        )
    tube_ = [(0, 2.05), (0, 2.35), (0.3, 2.3), (0.3, 2.05), (0, 2.05)]
    pipe(q, "Detail", [L(TAU * i / 32, 2.22, 0.05) for i in range(33)], 0.14, 6, 1)
    spun(q, "Accent", (2.05, 0, 0), (2.75, 0, 0), [(0, 0.95), (0.5, 0.75), (1, 0.15)], 20)
    spun(q, "Hardware", (0, 0, 0), (2.2, 0, 0), [(0, 0.35), (1, 0.35)], 10)
    # the rear: a tar pot chimney, a fuse box and a bent TV aerial
    bx(p, "Hardware", -2.0, 0.6, -14.3, -13.6, -2.2, 2.2, 0.2, 0.5)
    pipe(p, "Detail", [(-0.6, -14.1, 0), (-0.6, -15.0, 0)], 0.2, 8, 1)
    for y, w in ((-14.45, 2.4), (-14.9, 1.7)):
        pipe(p, "Detail", [(-0.6, y, -w), (-0.6, y, w)], 0.12, 6, 1)
        for z in (-w, w):
            p.ball("Accent", (-0.6, y, z), 0.22, 8)

    # ---- the searchlight between the barrels, turned half outwards, on a yoke with trunnions above and below
    C = Vector((1.15, 0.2, 0))
    yaw = math.radians(48)
    D = Vector((math.sin(yaw), math.cos(yaw), 0))
    U = Vector((0, 0, 1))
    R_ = D.cross(U)

    def P(d, a=0.0, r=0.0):
        return C + D * d + (R_ * math.cos(a) + U * math.sin(a)) * r

    def lathe(q, ch, prof, n=48):
        q.loft(ch, F, [[tuple(P(d, TAU * i / n, r)) for i in range(n)] for d, r in prof], False)

    lathe(p, "Secondary", [(-3.0, 0.1), (-2.9, 1.5), (-2.4, 2.4), (-1.6, 2.95), (-1.5, 3.05), (1.6, 3.05), (1.6, 2.7), (-1.4, 2.6), (-2.2, 2.0), (-2.6, 0.1)])
    lathe(p, "Primary", [(1.35, 3.0), (1.35, 3.35), (1.55, 3.42), (2.25, 3.42), (2.35, 3.25), (2.35, 2.8), (1.9, 2.75), (1.55, 3.0), (1.35, 3.0)])
    lathe(p, "Detail", [(2.2, 2.85), (2.2, 3.05), (2.55, 3.05), (2.55, 2.75), (2.2, 2.85)])
    for d in (-1.55, 0.0):
        lathe(p, "Detail" if d else "Hardware", [(d, 2.95), (d, 3.2), (d + 0.3, 3.2), (d + 0.3, 2.95), (d, 2.95)])
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        c = P(2.62, a, 2.9)
        spun(p, "Hardware", c - D * 0.15, c + D * 0.15, [(0, 0.2), (1, 0.16)], 6)
        for k in range(3):
            p.horn("Hardware", [P(0.45 + k * 0.28, a - 0.13, 3.07), P(0.45 + k * 0.28, a + 0.13, 3.07)], [0.09, 0.09], 5)
        c = P(-0.75, a, 3.08)
        spun(p, "Gold", c, P(-0.75, a, 3.3), [(0, 0.2), (1, 0.12)], 8)
    for i in range(16):
        a = TAU * i / 16
        pipe(p, "Foam", [P(-2.85, a, 1.6), P(-2.35, a, 2.5), P(-1.6, a, 3.05)], 0.13, 6, 3)
    lathe(p, "Accent", [(-2.95, 0.9), (-3.25, 0.95), (-3.4, 0.5), (-3.5, 0.1)], 24)
    # reflector, then the arc glass, then the louvres in front of it
    lathe(p, "Detail", [(0.2, 2.62), (1.2, 2.68), (1.3, 2.62), (0.2, 2.55)])
    lens = b.node("lens", (0, 0, 0), None, 0)
    lathe(
        lens,
        "Glow",
        [(1.7, 2.78), (1.83, 2.55), (1.9, 2.33), (1.96, 2.0), (2.02, 1.65), (2.06, 1.39), (2.08, 1.15), (2.11, 0.9), (2.12, 0.62), (2.13, 0.4), (2.14, 0.02)],
    )
    for k in (-1.8, -0.9, 0.0, 0.9, 1.8):
        w = math.sqrt(2.85**2 - k * k)
        p.horn("Hardware", [C + D * 2.5 + R_ * k - U * w, C + D * 2.5 + R_ * k + U * w], [0.09, 0.09], 6)
    pipe(p, "Hardware", [P(2.5, TAU * i / 36, 1.5) for i in range(37)], 0.09, 6, 1)
    for i in range(5):  # spikes on the rim, above and below alike
        for s in (1, -1):
            a = s * math.pi / 2 + (i - 2) * 0.27
            for k in (-0.5, 0.5):
                c = P(1.9, a, 3.45)
                p.horn("Detail", [c, P(1.9 + k * 0.7, a, 4.2)], [0.065, 0.015], 4)
            p.horn("Detail", [P(1.9, a, 3.45), P(1.9, a, 4.3)], [0.065, 0.015], 4)
    # the yoke
    for s in (1, -1):
        spun(p, "Gold", C + U * s * 3.0, C + U * s * 3.75, [(0, 0.9), (0.6, 0.9), (1, 0.6)], 16)
        spun(p, "Hardware", C + U * s * 3.7, C + U * s * 4.0, [(0, 0.4), (1, 0.3)], 6)
        p.horn(
            "Accent", [C + U * s * 3.45, Vector((-0.9, -0.4, s * 3.6)), Vector((-1.9, -2.2, s * 3.0)), Vector((-1.9, -5.0, s * 2.4))], [0.45, 0.5, 0.55, 0.6], 8
        )
    spun(p, "Secondary", (-1.9, -5.2, -2.6), (-1.9, -5.2, 2.6), [(0, 0.8), (0.06, 1.0), (0.94, 1.0), (1, 0.8)], 20)
    for z in (-1.6, 1.6):
        spun(p, "Gold", (-1.9, -5.2, z - 0.2), (-1.9, -5.2, z + 0.2), [(0, 1.15), (1, 1.15)], 20)
    # the carbon rods of the arc stand in front of the glass, with a gap between their tips
    for k in (1, -1):
        spun(p, "Hardware", C + D * 2.3 + U * k * 2.7, C + D * 2.34 + U * k * 0.42, [(0, 0.24), (0.9, 0.2), (0.93, 0.15), (1, 0.06)], 10)
        spun(p, "Gold", C + D * 2.31 + U * k * 1.75, C + D * 2.32 + U * k * 1.3, [(0, 0.34), (1, 0.34)], 10)
    # the side of the rooftop box: a fuse board with its knife switch, a meter and two conduits
    f = side(1.0, -6.95, 0)
    p.slab("Primary", f, box(-0.75, -2.7, 0.75, 2.7, 0.25), 0.3, 0.08)
    for yy in (-2.3, 2.3):
        for xx in (-0.45, 0.45):
            p.bolt(f, xx, yy, 0.3, 0.13)
    gauge(p, face((1.45, -6.95, 1.45), Y, Z, X), 0.62, "Gold")
    for k in (-1, 0, 1):
        p.slab("Copper", f @ T_(k * 0.38, -0.3, 0.3), box(-0.1, -0.7, 0.1, 0.7, 0.04), 0.3, 0.04)
    pipe(p, "Red", [(1.55, -7.33, -0.3), (2.1, -6.95, -0.3), (1.55, -6.57, -0.3)], 0.14, 8, 1)
    for k, ch in enumerate(("Ivory", "Red", "Gold")):
        x = -0.4 + k * 0.4
        p.ball(ch, (1.45, -7.35 + k * 0.4, -1.75), 0.24, 10)
    # thick cables to the lamp
    for s, ch in ((1, "Accent"), (-1, "Gold")):
        braid(p, [(0.6, -6.3, s * 2.0), (2.6, -5.2, s * 2.5), (2.4, -3.0, s * 1.7), tuple(P(-2.9, math.pi / 2 * s, 0.9))], 0.22, "Red", "Hardware")
    b.spots["lamp"] = list(P(2.2))
    b.spots["dir"] = list(D)
    b.spots["mouths"] = mouths
    chips(p, 30, 11, "Primary", 0.8)
    b.shine = dict(
        Primary=(0.25, 0.45),
        Secondary=(0.35, 0.42),
        Accent=(0.3, 0.42),
        Detail=(0.92, 0.24),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.42),
        Gold=(0.7, 0.32),
        Ivory=(0.1, 0.6),
        Foam=(0.4, 0.45),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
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
