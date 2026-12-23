"""Riot Act: a police water cannon that fires slugs on steam pressure from two armored tanks. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Riot"
PAINTS = {
    "Primary": "#1746a8",
    "Secondary": "#e4e8ec",
    "Accent": "#f6c01a",
    "Hardware": "#14161a",
    "Detail": "#b4bbc2",
    "Copper": "#d8813c",
    "Red": "#cc241c",
    "Gold": "#eebc22",
    "Ivory": "#ece9da",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Secondary": [("*", ("Secondary", "Red", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#478aad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (5.754, 18.352, 6.31)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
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
    X_ = lambda v: Vector((v, 0, 0))
    b = Remake("RiotCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    from kit import remake

    _tube, _hoop, _pipe = remake.tube, remake.hoop, remake.pipe

    def tube(q, ch, prof, sides=36, axis=None):
        _tube(q, ch, prof, min(sides, 36), axis)

    def hoop(q, ch, y0, y1, r0, r1, c=0.16, sides=32, axis=None):
        _hoop(q, ch, y0, y1, r0, r1, c, min(sides, 32), axis)

    def pipe(q, ch, pts, r, sides=8, smooth=3, end=1.0):
        return _pipe(q, ch, pts, r, min(sides, 8), min(smooth, 4), end)

    _mk = b.node

    def _sharp(*a, **k):
        q = _mk(*a, **k)
        q.bevel = 0
        return q

    b.node = _sharp
    p.bevel = 0  # every plate has its own chamfer

    def E2(a):
        return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))

    def yv(y):
        return Vector((0, y, 0))

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def around(c, a, r, y):
        e, t = E2(a)
        return face(c + e * r + yv(y), t, Y, e)

    def hatch(q, f, w, h, ch="Secondary", bolts=True):
        q.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.2), 0.16, 0.04)
        q.slab(ch, f @ Matrix.Translation((0, 0, 0.1)), box(-w / 2 + 0.16, -h / 2 + 0.16, w / 2 - 0.16, h / 2 - 0.16, min(w, h) * 0.16), 0.2, 0.06)
        if bolts:
            for x in (-1, 1):
                for y in (-1, 1):
                    q.bolt(f, x * (w / 2 - 0.38), y * (h / 2 - 0.38), 0.3, 0.13)

    def slots(q, f, w, h, n):
        for i in range(n):
            y = -h / 2 + h * (i + 0.5) / n
            q.slab("Hardware", f, box(-w / 2, y - h / n * 0.24, w / 2, y + h / n * 0.24, 0.03), 0.1, 0.02)

    # ---- the mount and the spine that carries everything
    lug(p, (-6, -6.0, 0), (-3.2, -6.0, 0), 2.9)
    spun(p, "Hardware", (-3.4, -6.0, 0), (-1.0, -6.0, 0), [(0, 2.2), (1, 2.7)], 32)
    p.slab("Hardware", face((-1.9, -6.0, 0), Y, Z, -Vector(X)), box(-5.5, -2.2, 6.5, 2.2, 1.0), 1.0, 0.25)
    p.slab("Primary", face((-2.9, -6.0, 0), Y, Z, -Vector(X)), box(-4.0, -1.5, 5.0, 1.5, 0.7), 0.3, 0.08)
    for y in (-4.2, -3.0, 3.0, 4.2):
        p.bolt(face((-3.2, -6 + y, 0), Y, Z, -Vector(X)), 0, 0, 0, 0.22)
    tube(p, "Hardware", [(-13.6, 0.6), (-13.6, 1.75), (1.0, 1.75), (1.0, 0.6)], 40)

    # ---- two pressure tanks, above and below, each in armor with bands
    def tank(z):
        c = Vector((0, 0, z * 4.02))
        R = 1.65
        spun(
            p,
            "Hardware",
            c + yv(-12.9),
            c + yv(1.8),
            [(0, 0.35), (0.015, 0.85), (0.05, 1.35), (0.09, 1.7), (0.13, R), (0.86, R), (0.91, 1.7), (0.95, 1.4), (0.985, 0.9), (1, 0.4)],
            30,
        )
        # armor over the tank: three blue segments with white straps between
        for y0, y1 in ((-10.9, -7.8), (-6.8, -3.7), (-2.7, -0.1)):
            for a0 in range(5):
                a = (z * math.pi / 2) + (a0 - 2) * 1.02
                e, t = E2(a)
                L = [c + e * (R - 0.12) + yv(y0), c + e * (R - 0.06) + yv((y0 + y1) / 2), c + e * (R - 0.12) + yv(y1)]
                shell(p, "Primary", L, [(0.82, 0.34), (0.88, 0.38), (0.82, 0.34)], e, 0, 1, t, SQUARE)
        for y in (-11.3, -7.3, -3.2, 0.3):
            hoop(p, "Secondary", y - 0.34, y + 0.34, R - 0.1, R + 0.25, 0.1, 30, Matrix.Translation(c))
            for i in range(10):
                e, t = E2(TAU * i / 10)
                spun(p, "Detail", c + e * (R + 0.18) + yv(y), c + e * (R + 0.36) + yv(y), [(0, 0.13), (0.6, 0.12), (1, 0.05)], 6)
        # on the armor: rating plate, hazard bar, a small hatch with vents
        hatch(p, around(c, 0 if z > 0 else 0, R + 0.28, -9.35), 1.45, 2.7)
        slots(p, around(c, 0, R + 0.58, -9.35), 0.9, 1.8, 6)
        stripes(p, around(c, z * 0.0 + 0, R + 0.3, -5.25) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.9, 0.75, 6, "Accent")
        label(p, around(c, z * 0.75, R + 0.36, -1.4), 1.0, 2.0, "Ivory", 5, 3)
        hatch(p, around(c, z * math.pi / 2, R + 0.2, -9.35), 1.3, 2.6, "Secondary")
        # relief valve with a red wheel on the outer pole
        spun(p, "Detail", c + Vector((0, -5.7, z * R)), c + Vector((0, -5.7, z * (R + 0.42))), [(0, 0.55), (0.5, 0.45), (0.6, 0.25), (1, 0.22)], 14)
        w = c + Vector((0, -5.7, z * (R + 0.42)))
        pipe(p, "Red", [w + Vector((math.cos(TAU * i / 12) * 0.75, math.sin(TAU * i / 12) * 0.75, 0)) for i in range(13)], 0.12, 6, 1)
        for i in range(3):
            a = TAU * i / 3
            pipe(p, "Red", [w, w + Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, 0))], 0.08, 6, 1)
        # end dome: a bolted cap on the front and a feed flange at the back
        spun(p, "Copper", c + yv(1.7), c + yv(2.3), [(0, 0.85), (0.5, 0.95), (0.8, 0.7), (1, 0.5)], 24)
        boltring(p, c + yv(1.95), X, Z, 1.2, 8, 0.14)
        # the clamp that ties the tank to the spine
        for y in (-11.3, -3.2, 0.3):
            p.slab("Hardware", face((0, y + 0.28, z * 2.15), X, Z, -Vector(Y)), box(-0.85, -0.75, 0.85, 0.75, 0.3), 0.56, 0.1)
        # copper steam main: out of the tank's front, into the barrel collar
        pipe(p, "Copper", [c + yv(2.2), c + yv(3.6), Vector((0.0, 4.5, z * 3.3)), Vector((0, 4.8, z * 1.9))], 0.42, 12, 5)
        for y in (2.55, 3.2):
            hoop(p, "Detail", y, y + 0.22, 0.4, 0.62, 0.05, 20, Matrix.Translation(c))

    tank(1)
    tank(-1)
    # ---- the sight glass on the outer side: the water stands in it, held by black cage rings and two rods
    G = Vector((3.35, 0, 0))
    GR = 1.75
    w = b.node("water", (0, 0, 0), None, 0)
    spun(w, "Glow", G + yv(-10.6), G + yv(-1.6), [(0, 0.3), (0.001, GR), (0.999, GR), (1, 0.3)], 40)
    for y0, y1, r1 in ((-12.0, -10.5, 2.1), (-1.7, 0.0, 2.1)):
        hoop(p, "Secondary", y0, y1, 0.3, r1, 0.3, 40, Matrix.Translation(G))
        hoop(p, "Hardware", y0 + 0.55, y0 + 0.95, 2, r1 + 0.12, 0.08, 40, Matrix.Translation(G))
        boltring(p, G + yv(y1 if y0 < -5 else y0), X, Z, 1.85, 10, 0.13)
    spun(p, "Detail", G + yv(-13.0), G + yv(-11.9), [(0, 0.5), (0.4, 1.2), (0.7, 1.3), (1, 1.6)], 24)
    spun(p, "Detail", G + yv(-0.1), G + yv(0.45), [(0, 1.5), (0.6, 1.5), (1, 1.25)], 24)
    boltring(p, G + yv(0.45), X, Z, 1.05, 8, 0.14)
    spun(p, "Copper", G + yv(0.4), G + yv(1.3), [(0, 0.7), (0.3, 0.75), (0.4, 0.5), (1, 0.45)], 12)
    for y in (-8.1, -4.9):
        hoop(p, "Hardware", y - 0.17, y + 0.17, GR - 0.05, GR + 0.22, 0.06, 40, Matrix.Translation(G))
    for a in (0.95, -0.95):
        e, t = E2(a)
        pipe(p, "Detail", [G + e * (GR + 0.22) + yv(-10.8), G + e * (GR + 0.22) + yv(-1.5)], 0.17, 8, 1)
        for y in (-8.1, -4.9):
            spun(p, "Accent", G + e * (GR + 0.12) + yv(y), G + e * (GR + 0.5) + yv(y), [(0, 0.28), (0.7, 0.26), (1, 0.15)], 6)
    for i in range(9):
        y = -9.8 + i * 0.95
        p.slab(
            "Secondary",
            face((G.x + GR * math.cos(-0.62) + 0.03, y, GR * math.sin(-0.62)), Y, (math.sin(0.62), 0, math.cos(0.62)), (math.cos(0.62), 0, -math.sin(0.62))),
            box(-0.06, 0, 0.06, 0.55 if i % 2 == 0 else 0.3),
            0.07,
            0.01,
        )
    pipe(p, "Copper", [G + yv(1.0), (3.2, 2.4, -0.2), (2.2, 3.6, -1.0), (1.2, 4.6, -1.0)], 0.3, 10, 5)
    braid(p, [G + yv(-13.8), (3.6, -14.6, -1.4), (2.8, -15.4, -2.3), (1.8, -15.2, -1.6)], 0.28, "Red", "Hardware")
    # ---- the breech: a block with a sliding wedge, a lever, a regulator, gauges
    p.slab("Primary", frame((0, -17.2, 0), Z, X), box(-2.5, -2.5, 2.5, 2.3, 0.8), 3.8, 0.3)
    p.slab("Hardware", frame((0, -13.6, 0), Z, X), box(-2.75, -2.75, 2.75, 2.55, 0.9), 0.7, 0.15)
    p.slab("Secondary", frame((0, -16.0, 0), Z, X), box(-2.66, -2.66, 2.66, 2.46, 0.85), 0.5, 0.08)
    p.slab("Hardware", frame((0, -18.0, 0), Z, X), box(-1.9, -1.9, 1.9, 1.9, 0.6), 0.9, 0.2)
    spun(p, "Detail", yv(-18.2), yv(-17.6), [(0, 0.6), (0.3, 1.0), (1, 1.3)], 24)
    boltring(p, yv(-18.0), X, Z, 1.55, 8, 0.18)
    for z in (1, -1):
        p.slab("Detail", face((0, -15.0, z * 2.5), X, Y, (0, 0, z)), box(-1.4, -2.0, 1.4, 1.0, 0.3), 0.3, 0.08)
        slots(p, face((0, -15.6, z * 2.8), X, Y, (0, 0, z)), 2.0, 2.2, 5)
        pipe(p, "Detail", [(-1.6, -17.0, z * 2.3), (-1.6, -17.0, z * 3.1), (1.6, -17.0, z * 3.1), (1.6, -17.0, z * 2.3)], 0.17, 8, 1)
        gauge(p, face((2.55, -12.7, z * 3.0), Y, Z, X), 0.95, "Detail", turn=0.9 * z + 0.5)
        pipe(p, "Copper", [(2.3, -12.7, z * 3.0), (1.2, -12.6, z * 2.9), (0.6, -12.4, z * 2.6)], 0.2, 8, 3)
        pipe(p, "Copper", [(1.4, -17.3, z * 2.2), (2.3, -16.9, z * 3.4), (1.6, -14.4, z * 4.2), (1.0, -13.4, z * 3.9)], 0.24, 8, 6)
    # the beacon on the breech, with its wire guard
    B0 = Vector((2.5, -14.9, 0))
    spun(p, "Hardware", B0, B0 + X_(0.7), [(0, 1.55), (0.6, 1.5), (1, 1.3)], 32)
    spun(p, "Detail", B0 + X_(0.68), B0 + X_(0.9), [(0, 1.28), (1, 1.2)], 32)
    l = b.node("lens", (0, 0, 0), None, 0)
    spun(l, "Glow", B0 + X_(0.9), B0 + X_(2.9), [(0, 1.15), (0.55, 1.08), (0.82, 0.8), (1, 0.15)], 28)
    for dx, rr_ in ((1.75, 1.22), (2.45, 1.0)):
        pipe(p, "Hardware", [B0 + Vector((dx, math.cos(TAU * i / 24) * rr_, math.sin(TAU * i / 24) * rr_)) for i in range(25)], 0.07, 6, 1)
    for i in range(4):
        u = Vector((0, math.cos(TAU * i / 4 + 0.785), math.sin(TAU * i / 4 + 0.785)))
        pipe(p, "Detail", [B0 + X_(0.8) + u * 1.35, B0 + X_(1.75) + u * 1.25, B0 + X_(2.45) + u * 1.02], 0.08, 6, 3)
    hoop_ = [B0 + Vector((0.55, math.cos(TAU * i / 32) * 1.72, math.sin(TAU * i / 32) * 1.72)) for i in range(33)]
    pipe(p, "Accent", hoop_, 0.16, 8, 1)
    for z in (1, -1):
        for y, zz, xx in ((3.55, 3.28, 0),):
            p.slab("Hardware", face((0, y, z * 3.0), X, Z, -Vector(Y)), box(-0.75, -0.6, 0.75, 0.6, 0.2), 0.4, 0.08)
        spun(p, "Detail", (4.9, -0.8, z * 0.8), (5.5, -0.8, z * 0.8), [(0, 0.25), (0.6, 0.2), (1, 0.3)], 8)
        spun(p, "Red", (5.45, -0.8, z * 0.8), (5.75, -0.8, z * 0.8), [(0, 0.34), (1, 0.34)], 8)
    b.spots["beacon"] = [B0.x + 2.2, B0.y, B0.z]
    # the lever of the wedge
    for z in (1,):
        p.horn("Detail", [(2.6, -17.0, -1.2), (3.6, -17.2, -1.6), (3.8, -17.6, -2.8), (3.6, -17.8, -3.8)], [0.26, 0.24, 0.2, 0.3], 8)
        spun(p, "Red", (3.6, -17.8, -3.7), (3.55, -17.9, -4.9), [(0, 0.3), (0.2, 0.45), (0.8, 0.47), (1, 0.25)], 12)
    # ---- the barrel: collar, jacket, cooling rings, the nozzle
    tube(p, "Hardware", [(0.8, 1.0), (0.8, 1.55), (13.6, 1.45), (13.6, 1.0)], 40)
    hoop(p, "Secondary", 1.0, 2.0, 1.4, 2.45, 0.25)
    hoop(p, "Hardware", 2.0, 3.6, 1.4, 2.0, 0.15)
    hoop(p, "Primary", 3.6, 5.6, 1.4, 2.4, 0.3)
    hoop(p, "Accent", 5.6, 6.0, 1.4, 2.15, 0.08)
    boltring(p, yv(1.0), X, Z, 2.0, 12, 0.15)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e, t = E2(a)
        hatch(p, around(Vector((0, 0, 0)), a, 2.34, 4.6), 1.15, 1.6, "Secondary" if i % 2 else "Accent", False)
        p.bolt(around(Vector((0, 0, 0)), a, 2.62, 4.6), 0, 0, 0, 0.16)
        pipe(p, "Detail", [e * 1.85 + yv(2.0), e * 1.85 + yv(3.6)], 0.17, 8, 1)
    # the armored splash shield: an octagon with a checker rim, police style
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        e, t = E2(a)
        hw = math.tan(TAU / 16)
        f = face(yv(6.3), t, e, Y)
        p.slab("Hardware", f, [(-1.9 * hw, 1.9), (1.9 * hw, 1.9), (4.1 * hw, 4.1), (-4.1 * hw, 4.1)], 0.55, 0.1)
        p.slab(
            "Primary" if i % 2 else "Secondary", face(yv(6.8), t, e, Y), [(-2.4 * hw, 2.5), (2.4 * hw, 2.5), (3.75 * hw, 3.8), (-3.75 * hw, 3.8)], 0.25, 0.07
        )
        p.slab(
            "Secondary" if i % 2 else "Primary",
            face(yv(6.2), t, e, -Vector(Y)),
            [(-2.4 * hw, 2.5), (2.4 * hw, 2.5), (3.75 * hw, 3.8), (-3.75 * hw, 3.8)],
            0.2,
            0.06,
        )
        for s in (-1, 1):
            p.bolt(face(yv(7.02), t, e, Y), s * 0.85, 3.45, 0, 0.15)
            p.bolt(face(yv(6.0), t, e, -Vector(Y)), s * 0.85, 3.45, 0, 0.15)
        p.slab("Accent" if i % 2 == 0 else "Hardware", face(e * 3.95 + yv(6.0), t, Y, e), box(-1.25, 0, 1.25, 1.0, 0.2), 0.34, 0.08)
    # the pump jacket in front of the shield: ribs, two cylinders along the barrel and fins
    hoop(p, "Secondary", 6.8, 7.5, 1.4, 2.3, 0.18)
    for k in range(8):
        hoop(p, "Detail" if k % 2 == 0 else "Hardware", 7.7 + k * 0.42, 7.7 + k * 0.42 + 0.24, 1.4, 2.15 if k % 2 == 0 else 1.9, 0.07)
    hoop(p, "Primary", 11.1, 12.4, 1.4, 2.25, 0.2)
    hoop(p, "Secondary", 11.55, 11.95, 2.0, 2.36, 0.06)
    for a in (0.6, math.pi - 0.6, math.pi + 0.6, -0.6):
        e, t = E2(a)
        c = e * 2.75
        spun(p, "Primary", c + yv(6.9), c + yv(10.3), [(0, 0.45), (0.08, 0.6), (0.9, 0.6), (1, 0.4)], 18)
        spun(p, "Detail", c + yv(10.3), c + yv(12.0), [(0, 0.28), (0.9, 0.28), (0.92, 0.45), (1, 0.4)], 12)
        for y in (7.4, 9.6):
            hoop(p, "Accent", y, y + 0.3, 0.5, 0.72, 0.06, 20, Matrix.Translation(c))
        pipe(p, "Copper", [c + yv(12.0), e * 2.5 + yv(12.6), e * 1.9 + yv(12.9)], 0.2, 8, 4)
    # the nozzle: a heavy bell with a wide bore, six small spray jets and a chrome lip
    tube(p, "Hardware", [(12.4, 1.2), (12.4, 2.3), (13.0, 2.35), (13.0, 1.2)])
    tube(p, "Primary", [(12.9, 1.7), (12.9, 2.45), (13.6, 2.55), (16.4, 3.55), (16.4, 3.05), (15.6, 2.6)], 56)
    tube(p, "Secondary", [(16.3, 2.6), (16.3, 3.75), (16.6, 4.0), (17.2, 4.0), (17.35, 3.8), (17.35, 2.55)], 56)
    tube(p, "Accent", [(17.3, 2.4), (17.3, 3.35), (17.7, 3.4), (18.0, 3.1), (18.0, 2.6), (17.6, 2.4)], 56)
    tube(p, "Hardware", [(12.9, 1.4), (17.45, 2.5), (17.5, 2.15), (13.0, 1.05)], 48)
    spun(p, "Copper", yv(13.2), yv(16.0), [(0, 0.9), (0.55, 0.8), (0.6, 1.05), (0.7, 0.95), (1, 0.1)], 24)
    for i in range(8):
        e, t = E2(TAU * i / 8 + 0.39)
        p.horn("Detail", [e * 0.7 + yv(14.4), e * 1.6 + yv(15.0), e * 2.5 + yv(17.0)], [0.14, 0.16, 0.14], 6)
    for i in range(12):
        a = TAU * i / 12
        e, t = E2(a)
        spun(p, "Accent" if i % 2 else "Hardware", e * 3.5 + yv(17.15), e * 3.55 + yv(17.6), [(0, 0.3), (0.7, 0.28), (0.75, 0.14), (1, 0.12)], 8)
        p.slab("Accent", face(e * 3.95 + yv(16.5), t, Y, e), box(-0.3, 0, 0.3, 0.6, 0.08), 0.16, 0.04)
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        e, t = E2(a)
        p.horn("Detail", [e * 2.55 + yv(13.0), e * 3.0 + yv(14.6), e * 3.6 + yv(16.2)], [0.3, 0.26, 0.22], 8)
        spun(p, "Hardware", e * 2.5 + yv(12.7), e * 2.8 + yv(13.6), [(0, 0.3), (0.5, 0.5), (1, 0.36)], 8)
    # a ladder of pressure hoses between barrel and tanks on the mech side and outer side
    for z in (1, -1):
        braid(p, [(-1.2, -12.6, z * 2.4), (-3.2, -9.4, z * 2.9), (-3.4, -4.0, z * 2.6), (-2.2, 0.8, z * 2.2), (-1.3, 2.4, z * 1.6)], 0.3, "Accent", "Hardware")
        pipe(p, "Red", [(2.3, -13.3, z * 1.6), (3.0, -12.6, z * 2.3), (2.6, -10.8, z * 2.5)], 0.18, 8, 4)
    chips(p, 18, 4, "Primary", 0.8)
    b.shine = dict(Primary=(0.3, 0.36), Secondary=(0.25, 0.4), Accent=(0.35, 0.4), Detail=(0.93, 0.22), Copper=(0.95, 0.26), Red=(0.25, 0.4), Ivory=(0.1, 0.55))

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
