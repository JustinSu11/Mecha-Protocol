""" "Lightkeeper": a flak gun with a lighthouse lens of cut glass between its two barrels. The sun drum at the back feeds both

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "God"
PAINTS = {
    "Primary": "#ece6d8",
    "Secondary": "#d9581f",
    "Accent": "#e7a92e",
    "Hardware": "#1a1618",
    "Detail": "#c9c6c0",
    "Copper": "#d98a3c",
    "Red": "#b8321a",
    "Gold": "#ffcf5a",
    "Ivory": "#f4ecd4",
}
MESHES = {
    "Glow.HaloA": [("glass", ("Glow",))],
    "Accent.HaloA": [("cage", ("Accent", "Gold"))],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary", "Hardware", "Detail"))],
    "Secondary": [("*", ("Gold", "Secondary", "Copper"))],
    "Accent": [("*", ("Accent",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ada68c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "flame": ((0.5, -0.6, 0.0), (0.0, -0.0, 0.0)),
    "vaneT": ((0.4, 0.0, 6.261), (0.0, -0.0, 0.0)),
    "vaneB": ((0.4, -0.093, -6.261), (0.0, -0.0, 0.0)),
    "haloF": ((2.8, 3.65, 0.0), (0.0, -0.0, 0.0)),
    "haloB": ((2.964, -4.861, 0.0), (0.0, -0.0, 0.0)),
    "cr0": ((2.498, 2.4, 2.4), (0.0, -0.0, 0.0)),
    "cr1": ((2.846, 3.492, -1.397), (0.0, -0.0, 1.0)),
    "cr2": ((2.819, -4.317, 2.004), (0.0, -0.0, 2.0)),
    "cr3": ((2.059, -3.802, -2.676), (0.0, -0.0, 3.0)),
    "cr4": ((2.566, 4.931, 1.81), (0.0, -0.0, -2.2832)),
    "cr5": ((2.481, 6.543, -2.224), (0.0, -0.0, -1.2831)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (3.724, 15.004, 7.008)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The lighthouse lens: a white-hot lamp behind rings of gold glass, with deep amber between the prisms and white bull's eyes.
    d = points - np.array((0.5, -0.6, 0.0))
    r = np.hypot(d[:, 0], d[:, 1])
    lens = (r < 3.0) & (abs(d[:, 2]) < 3.3)
    gold, amber, white = np.array((1.0, 0.68, 0.2)), np.array((0.6, 0.27, 0.04)), np.array((1.0, 1.0, 0.86))
    band = between(0.25, 0.75, 0.5 + 0.5 * np.cos((abs(d[:, 2]) - 1.6) * 2 * np.pi / 0.37))[:, None]
    c = amber + (gold * 0.4 + white * 0.6 - amber) * band
    turn = (np.arctan2(d[:, 1], d[:, 0]) % (np.pi / 4)) - np.pi / 8
    eye = np.hypot(turn * 2.7, d[:, 2])
    belt = gold * np.ones((len(points), 3))
    belt[(eye > 0.66) & (eye < 0.84)] = (0.9, 0.52, 0.12)
    belt[eye < 0.3] = white
    c = np.where((abs(d[:, 2]) < 1.38)[:, None], belt, c)
    flame = (r < 1.2) & (d[:, 2] > -1.6) & (d[:, 2] < 2.1)
    c = np.where(flame[:, None], white + (np.array((1.0, 0.6, 0.12)) - white) * between(0.3, 1.9, abs(d[:, 2] + 0.2))[:, None], c)
    base = np.where(lens[:, None], c, base * (1.0, 0.74, 0.32))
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
    b = Remake("GodFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    yv_ = lambda y: Vector((0, y, 0))
    Zv = lambda z: Vector((0, 0, z))

    def arcpts(c, u, v, r, a0, a1, n):
        return [c + u * (math.cos(a0 + (a1 - a0) * i / n) * r) + v * (math.sin(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]

    LC = Vector((0.5, -0.6, 0))
    BZ = 4.55
    DC = Vector((0, -8.8, 0))
    b.spots["lens"] = list(LC)
    b.spots["drum"] = list(DC)
    b.spots["bz"] = BZ
    # ------------------------------------------------------------------ the lens: rings of prisms over and under a belt of bull's eyes
    g = b.node("glass", LC, None, 0)
    cage = b.node("cage", LC, None, 0.0)

    def prism(z0, z1, r0, r1):  # a ring with a sharp outer edge, around the upright axis
        h = z1 - z0
        spun(g, "Glow", Zv(z0), Zv(z1), [(0, r0), (0.42, r1), (0.58, r1 - 0.02), (1, r0 - 0.1), (0.8, r0 - 0.26), (0.2, r0 - 0.22), (0, r0)], 48)

    for s in (1, -1):
        for i, (z, r) in enumerate(((1.45, 2.78), (1.83, 2.62), (2.2, 2.38), (2.55, 2.06), (2.86, 1.68))):
            if s > 0:
                prism(z, z + 0.32, r - 0.12, r + 0.1)
            else:
                prism(-z - 0.32, -z, r - 0.12, r + 0.1)
        for z, r, w in ((1.25, 2.92, 0.2), (3.2, 1.55, 0.2)):
            spun(
                cage,
                "Accent",
                Zv(s * z - w / 2),
                Zv(s * z + w / 2),
                [(0, r - 0.22), (0, r), (0.2, r + 0.08), (0.8, r + 0.08), (1, r), (1, r - 0.22), (0, r - 0.22)],
                48,
            )
    for i in range(8):  # one bull's eye on each of eight faces
        a = TAU * (i + 0.5) / 8
        e = Vector((math.cos(a), math.sin(a), 0))
        t = Vector((-e.y, e.x, 0))
        for r_, d in ((1.05, 2.56), (0.74, 2.66), (0.44, 2.75)):
            pipe(g, "Glow", [e * d + t * (math.cos(TAU * k / 24) * r_) + Zv(math.sin(TAU * k / 24) * r_ * 1.02) for k in range(25)], 0.12, 4, 1)
        spun(g, "Glow", e * 2.55, e * 2.92, [(0, 0.3), (0.4, 0.26), (1, 0.06)], 16)
        a2 = TAU * i / 8
        e2 = Vector((math.cos(a2), math.sin(a2), 0))
        cage.horn(
            "Accent",
            [e2 * 1.55 + Zv(-3.2), e2 * 2.45 + Zv(-2.6), e2 * 2.98 + Zv(-1.25), e2 * 2.98 + Zv(1.25), e2 * 2.45 + Zv(2.6), e2 * 1.55 + Zv(3.2)],
            [0.11, 0.12, 0.12, 0.12, 0.12, 0.11],
            8,
        )
        for z in (-1.25, 1.25):
            spun(cage, "Gold", e2 * 2.9 + Zv(z), e2 * 3.22 + Zv(z), [(0, 0.2), (0.6, 0.17), (1, 0.07)], 8)
    # the lamp inside: a mantle on a brass burner
    fl = b.node("flame", LC, None, 0)
    spun(fl, "Glow", Zv(-1.55), Zv(2.0), [(0, 0.35), (0.08, 0.85), (0.25, 1.12), (0.5, 1.0), (0.72, 0.7), (0.9, 0.32), (1, 0.04)], 32)
    spun(p, "Accent", LC + Zv(-2.9), LC + Zv(-1.55), [(0, 0.9), (0.2, 0.9), (0.35, 0.45), (0.8, 0.45), (1, 0.75)], 24)
    for k in range(3):
        a = TAU * k / 3
        pipe(
            p,
            "Copper",
            [
                LC + Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, -2.8)),
                LC + Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, -1.9)),
                LC + Vector((math.cos(a) * 0.6, math.sin(a) * 0.6, -1.45)),
            ],
            0.09,
            6,
            4,
        )
    # the lens sits on a turntable between the two guns
    for s in (1, -1):
        z0, z1 = sorted((s * 3.22, s * 3.65))
        spun(
            p,
            "Primary",
            LC + Zv(z0),
            LC + Zv(z1),
            [(0, 1.75), (0.2, 2.05), (0.8, 2.05), (1, 1.75)] if s > 0 else [(0, 1.75), (0.2, 2.05), (0.8, 2.05), (1, 1.75)],
            48,
        )
        spun(p, "Accent", LC + Zv(s * 3.36 - 0.08), LC + Zv(s * 3.36 + 0.08), [(0, 2.0), (0, 2.2), (1, 2.2), (1, 2.0), (0, 2.0)], 48)
        for i in range(24):
            a = TAU * i / 24
            e = Vector((math.cos(a), math.sin(a), 0))
            p.horn("Gold" if i % 2 else "Hardware", [LC + e * 2.0 + Zv(s * 3.5), LC + e * 2.28 + Zv(s * 3.5)], [0.11, 0.1], 6)
        spun(p, "Hardware", LC + Zv(s * 3.12), LC + Zv(s * 3.28), [(0, 1.5), (1, 1.5)], 32)
    # ------------------------------------------------------------------ the sun drum: the magazine at the back, seen from the side as a rising sun
    d = b.node("sundial", DC, None, 0.03)
    spun(p, "Hardware", DC + Vector((-2.6, 0, 0)), DC + Vector((1.5, 0, 0)), [(0, 2.2), (0.08, 2.75), (0.9, 2.75), (1, 2.55)], 48)
    for x in (-2.0, 1.0):
        spun(
            p,
            "Accent",
            DC + Vector((x, 0, 0)),
            DC + Vector((x + 0.4, 0, 0)),
            [(0, 2.6), (0, 2.82), (0.25, 2.92), (0.75, 2.92), (1, 2.82), (1, 2.6), (0, 2.6)],
            48,
        )
    spun(p, "Primary", DC + Vector((1.4, 0, 0)), DC + Vector((1.8, 0, 0)), [(0, 2.55), (0.7, 2.5), (1, 2.3)], 48)
    for r_ in (2.28, 1.3):
        pipe(p, "Accent", arcpts(DC + Vector((1.82, 0, 0)), Vector(Y), Vector(Z), r_, 0, TAU, 64), 0.1, 8, 1)
    for i in range(16):  # rays of gold and coral on the face
        a = TAU * i / 16
        e = Vector((0, math.cos(a), math.sin(a)))
        t = Vector((0, -e.z, e.y))
        w = 0.3 if i % 2 == 0 else 0.18
        L = 2.2 if i % 2 == 0 else 1.85
        d.slab("Gold" if i % 2 == 0 else "Secondary", frame(Vector((1.78, 0, 0)), e, t), [(0.8, -w * 0.5), (L, -0.05), (L, 0.05), (0.8, w * 0.5)], 0.2, 0.05)
    spun(d, "Accent", Vector((1.75, 0, 0)), Vector((2.2, 0, 0)), [(0, 1.0), (0.4, 1.0), (0.7, 0.85), (0.72, 0.72), (1, 0.62)], 40)
    spun(d, "Glow", Vector((2.15, 0, 0)), Vector((2.32, 0, 0)), [(0, 0.56), (1, 0.4)], 32)
    boltring(d, (2.0, 0, 0), Y, Z, 0.9, 8, 0.13)
    for i in range(20):
        a = TAU * i / 20
        spun(
            p,
            "Detail",
            DC + Vector((1.75, math.cos(a) * 2.42, math.sin(a) * 2.42)),
            DC + Vector((1.98, math.cos(a) * 2.42, math.sin(a) * 2.42)),
            [(0, 0.13), (0.7, 0.12), (1, 0.06)],
            6,
        )
    lug(p, (-6, -8.8, 0), (-3.2, -8.8, 0), 2.6)
    spun(p, "Accent", (-3.4, -8.8, 0), (-2.5, -8.8, 0), [(0, 2.9), (0.5, 3.0), (1, 2.7)], 48)
    # the keel that joins drum and lens, pierced, and two polished rods
    for s in (1, -1):
        pipe(p, "Detail", [(-1.6, -7.2, s * 2.1), (-1.8, -5.4, s * 1.4), (-1.6, -3.0, s * 2.4), (-1.0, -1.4, s * 3.3)], 0.24, 10, 6)
        p.slab(
            "Primary",
            frame((-2.35, 0, 0), Y, Z),
            [
                (y, s * z)
                for y, z in (
                    [(-7.4, 2.5), (-1.6, 3.0), (0.6, 3.4), (-2.4, 3.7), (-7.0, 3.5)]
                    if s > 0
                    else [(-7.0, 3.5), (-2.4, 3.7), (0.6, 3.4), (-1.6, 3.0), (-7.4, 2.5)]
                )
            ],
            0.6,
            0.14,
        )
        for y in (-5.8, -3.6):
            spun(p, "Accent", (-1.85, y, s * 3.15), (-1.5, y, s * 3.15), [(0, 0.34), (0.6, 0.3), (1, 0.12)], 12)

    # ------------------------------------------------------------------ the two guns
    def gun(s):
        z = s * BZ
        T_ = Matrix.Translation((0, 0, z))
        p.slab("Hardware", frame((-1.5, 0, z), Y, Z), box(-11.0, -1.0, -2.6, 1.0, 0.4), 2.9, 0.18)
        f = frame((1.4, 0, z), Y, Z)
        p.slab("Primary", f, [(-11.2, -0.9), (-8.6, -1.2), (-4.4, -1.15), (-2.4, -0.55), (-2.4, 0.55), (-4.4, 1.15), (-8.6, 1.2), (-11.2, 0.9)], 0.42, 0.13)
        p.band(
            "Accent",
            f,
            [(-11.2, -0.9), (-8.6, -1.2), (-4.4, -1.15), (-2.4, -0.55), (-2.4, 0.55), (-4.4, 1.15), (-8.6, 1.2), (-11.2, 0.9)],
            0.1,
            0.28,
            0.42,
            0.12,
        )
        p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.4)), [(-9.6, -0.55), (-5.2, -0.55), (-4.3, 0), (-5.2, 0.55), (-9.6, 0.55), (-10.1, 0)], 0.12, 0.04)
        p.slab("Hardware", f @ Matrix.Translation((0, 0, 0.46)), box(-9.2, -0.3, -5.6, 0.3, 0.1), 0.14, 0.03)
        for k in range(7):
            p.slab("Gold", f @ Matrix.Translation((-8.9 + k * 0.5, 0, 0.55)), box(-0.09, -0.22, 0.09, 0.22, 0.03), 0.1, 0.02)
        for a in (-10.5, -3.4):
            spun(p, "Gold", f @ Vector((a, 0, 0.4)), f @ Vector((a, 0, 0.75)), [(0, 0.34), (0.4, 0.3), (0.7, 0.18), (1, 0.05)], 16)
        # white collar at the front of the receiver, and the breech buffer behind it
        hoop(p, "Primary", -2.8, -1.7, 0.5, 1.3, 0.2, 40, T_)
        hoop(p, "Accent", -1.75, -1.45, 0.5, 1.36, 0.08, 40, T_)
        tube(p, "Primary", [(-14.6, 0.4), (-14.6, 0.8), (-14.2, 1.05), (-11.6, 1.05), (-11.0, 0.85), (-11.0, 0.4)], 36, T_)
        for y in (-14.0, -12.8):
            hoop(p, "Accent", y, y + 0.35, 0.8, 1.18, 0.1, 36, T_)
        spun(p, "Gold", (0, -15.0, z), (0, -14.5, z), [(0, 0.12), (0.5, 0.5), (1, 0.62)], 24)
        # barrel: white and slim, gold collars
        tube(p, "Hardware", [(-1.6, 0.3), (-1.6, 0.66), (5.2, 0.62), (5.3, 0.5), (11.8, 0.42), (11.8, 0.24)], 28, T_)
        tube(p, "Primary", [(5.6, 0.4), (5.6, 0.66), (7.9, 0.6), (7.9, 0.4)], 28, T_)
        tube(p, "Primary", [(9.0, 0.4), (9.0, 0.6), (11.0, 0.55), (11.0, 0.4)], 28, T_)
        coil(p, "Gold", (0, -1.2, z), (0, 4.6, z), 0.86, 10, 0.17, 8, 20)
        for y in (4.6, 5.1):
            hoop(p, "Accent" if y < 5 else "Primary", y, y + 0.45, 0.5, 1.18 if y < 5 else 1.04, 0.12, 36, T_)
        for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
            o = Vector((math.cos(a) * 1.05, 0, math.sin(a) * 1.05 + z))
            spun(p, "Detail", o + yv_(-1.5), o + yv_(4.9), [(0, 0.1), (1, 0.1)], 8)
        for y in (5.6, 7.75, 9.0, 10.85):
            hoop(p, "Accent", y, y + 0.22, 0.4, 0.76, 0.06, 28, T_)
        for k in range(6):
            a = TAU * k / 6
            e = Vector((math.cos(a), 0, math.sin(a)))
            pipe(p, "Gold", [Vector((0, 6.0, z)) + e * 0.66, Vector((0, 7.5, z)) + e * 0.63], 0.06, 5, 1)
        # the wide flash cone: a gold trumpet with white petals
        tube(
            p,
            "Accent",
            [(11.6, 0.28), (11.6, 0.66), (12.0, 0.74), (13.2, 0.98), (14.3, 1.45), (15.0, 1.75), (15.0, 1.56), (14.3, 1.22), (12.6, 0.55), (12.1, 0.28)],
            44,
            T_,
        )
        hoop(p, "Primary", 11.9, 12.45, 0.5, 0.96, 0.1, 36, T_)
        hoop(p, "Gold", 14.75, 15.0, 1.6, 1.8, 0.06, 44, T_)
        for k in range(8):
            a = TAU * k / 8 + 0.39
            e = Vector((math.cos(a), 0, math.sin(a)))
            o = Vector((0, 0, z))
            p.horn("Primary", [o + e * 0.9 + yv_(12.3), o + e * 1.13 + yv_(13.4), o + e * 1.55 + yv_(14.5)], [0.2, 0.17, 0.05], 6, 0.6, e)
        # the arm that carries the barrel's spring yoke down to the lamp table
        p.slab(
            "Primary",
            frame((-0.35, 0, 0), Y, Z),
            [
                (y, s * c)
                for y, c in (
                    [(-2.4, 3.3), (3.2, 3.2), (5.2, 3.7), (4.6, 3.9), (-2.4, 3.9)] if s > 0 else [(-2.4, 3.9), (4.6, 3.9), (5.2, 3.7), (3.2, 3.2), (-2.4, 3.3)]
                )
            ],
            0.7,
            0.14,
        )
        pipe(p, "Accent", [(0.42, -2.2, s * 3.45), (0.42, 2.9, s * 3.4), (0.42, 4.6, s * 3.72)], 0.09, 8, 1)
        # ---- the belt of shells that climbs out of the drum and into the receiver from outside
        path = _curve(
            [
                Vector(q)
                for q in (
                    (-0.1, -11.6, s * 1.9),
                    (-0.1, -13.4, s * 3.2),
                    (-0.1, -12.6, s * 5.9),
                    (-0.1, -10.2, s * 6.3),
                    (-0.1, -7.6, s * 5.8),
                    (-0.1, -6.4, s * 5.2),
                )
            ],
            10,
        )
        Ls = [0]
        for a_, b_ in zip(path, path[1:]):
            Ls.append(Ls[-1] + (b_ - a_).length)
        n = int(Ls[-1] / 1.02)
        for k in range(n):
            x = (k + 0.5) / n * Ls[-1]
            i = max(j for j in range(len(Ls)) if Ls[j] <= x)
            i = min(i, len(path) - 2)
            c = path[i].lerp(path[i + 1], (x - Ls[i]) / max(Ls[i + 1] - Ls[i], 1e-6))
            spun(
                p,
                "Gold",
                c + Vector((-1.35, 0, 0)),
                c + Vector((1.5, 0, 0)),
                [(0, 0.3), (0.03, 0.43), (0.08, 0.3), (0.11, 0.42), (0.8, 0.39), (0.9, 0.27), (1, 0.26)],
                18,
            )
            spun(p, "Primary", c + Vector((1.45, 0, 0)), c + Vector((2.85, 0, 0)), [(0, 0.27), (0.35, 0.28), (0.7, 0.2), (1, 0.05)], 14)
            spun(p, "Secondary", c + Vector((1.6, 0, 0)), c + Vector((1.82, 0, 0)), [(0, 0.31), (1, 0.31)], 14)
            t = (path[i + 1] - path[i]).normalized()
            nn = t.cross(Vector(X))
            for x_ in (-0.9, 0.2):
                p.slab("Hardware", frame(c + Vector((x_, 0, 0)) - t * 0.5, t, nn), box(0, -0.55, 1.0, 0.55, 0.12), 0.34, 0.06)
        pipe(p, "Detail", [q + Vector((-1.5, 0, 0)) for q in path[::4]], 0.14, 8, 3)

    gun(1)
    gun(-1)

    # ------------------------------------------------------------------ what has come loose: long white vanes over and under, and a broken halo around the lamp
    def vane(name, s):
        c = Vector((0.4, 0, s * 6.35))
        q = b.node(name, c, None, 0.05)
        f = frame(Vector((0, 0, 0)), Y, Z) @ Matrix.Translation((0, 0, -0.2))

        def part_(pts, ch, depth, dz=0):
            q.slab(ch, f @ Matrix.Translation((0, 0, dz)), pts if s > 0 else [(y, -z) for y, z in pts][::-1], depth, 0.09)

        for k, (y0, y1) in enumerate(((-6.0, -1.0), (-0.6, 4.6), (5.0, 10.2))):
            h = (0.66, 0.62, 0.52)[k]
            part_([(y0, -h * 0.5), (y0 + 0.7, -h), (y1 - 1.0, -h * 0.7), (y1, h * 0.25), (y1 - 0.5, h * 0.75), (y0 + 0.5, h * 0.55)], "Primary", 0.42)
            part_(
                [(y0 + 0.5, h * 0.55), (y1 - 0.5, h * 0.75), (y1, h * 0.25), (y1 + 0.25, h * 0.75), (y1 - 0.4, h * 1.12), (y0 + 0.5, h * 0.9)],
                "Accent",
                0.26,
                0.08,
            )
            pipe(q, "Glow", [Vector((0.27, y0 + 0.8, -s * h * 0.1)), Vector((0.27, y1 - 1.1, -s * h * 0.15))], 0.075, 6, 1)
            q.horn(
                "Accent",
                [Vector((0.3, y0 + 0.3, s * h * 0.2)), Vector((0.34, (y0 + y1) / 2, s * h * 0.42)), Vector((0.3, y1 + 0.15, s * h * 0.7))],
                [0.07, 0.11, 0.03],
                6,
            )
            for y in (y0 + 1.1, y0 + 2.2, y0 + 3.3):
                spun(q, "Gold", Vector((0.2, y, s * h * 0.22)), Vector((0.42, y, s * h * 0.22)), [(0, 0.17), (1, 0.06)], 8)

    vane("vaneT", 1)
    vane("vaneB", -1)

    def halo(name, a0, a1, seed):
        am = (a0 + a1) / 2
        rad = 4.15
        c = LC + Vector((2.3, math.cos(am) * rad, math.sin(am) * rad))
        q = b.node(name, c, None, 0.03)
        n = 16
        P_ = lambda r, i, dx=0: Vector((LC.x + 2.3 + dx, LC.y + math.cos(a0 + (a1 - a0) * i / n) * r, LC.z + math.sin(a0 + (a1 - a0) * i / n) * r)) - c
        wd = lambda i: 0.16 + 0.42 * math.sin(math.pi * i / n)
        for i in range(n):
            q.loft(
                "Primary",
                F,
                [[tuple(P_(r, k, dx)) for r, dx in ((rad - wd(k), 0), (rad + wd(k), 0), (rad + wd(k), 0.28), (rad - wd(k), 0.28))] for k in (i, i + 1)],
            )
        for sg in (1, -1):
            pipe(q, "Accent", [P_(rad + sg * (wd(i) + 0.08), i, 0.14) for i in range(n + 1)], 0.09, 8, 1)
        pipe(q, "Glow", [P_(rad, i, 0.32) for i in range(2, n - 1)], 0.06, 6, 1)
        for i in (3, 8, 13):
            spun(q, "Gold", P_(rad, i, 0.2), P_(rad, i, 0.55), [(0, 0.24), (0.5, 0.18), (1, 0.04)], 12)
        for i in (0, n):
            spun(q, "Gold", P_(rad, i, -0.05), P_(rad, i, 0.35), [(0, 0.12), (0.5, 0.26), (1, 0.1)], 10)
        b.spots.setdefault("halos", []).append([name, [0, math.cos(am), math.sin(am)]])

    halo("haloF", -0.66, 0.66, 1)
    halo("haloB", math.pi - 0.66, math.pi + 0.66, 2)
    # loose prisms of cut glass that drift beside the lamp
    rr = random.Random(5)
    cr = []
    for i, (y, z) in enumerate(((2.6, 2.4), (3.6, -1.7), (-4.4, 2.2), (-4.0, -2.5), (4.8, 1.5), (6.6, -2.2))):
        c = Vector((2.3 + rr.uniform(-0.3, 0.5), y, z))
        q = b.node(f"cr{i}", c, None, 0)
        s_ = 0.3 + 0.2 * rr.random()
        spun(q, "Glow", Vector((0, 0, -s_ * 1.7)), Vector((0, 0, s_ * 1.7)), [(0, 0.02), (0.5, s_), (1, 0.02)], 6)
        spun(q, "Accent", Vector((0, 0, -0.06)), Vector((0, 0, 0.06)), [(0, s_ * 1.05), (0, s_ * 1.3), (1, s_ * 1.3), (1, s_ * 1.05), (0, s_ * 1.05)], 6)
    chips(p, 6, 9, "Hardware", 0.6)
    b.shine = dict(
        Primary=(0.35, 0.32),
        Secondary=(0.35, 0.35),
        Accent=(0.95, 0.24),
        Hardware=(0.75, 0.35),
        Detail=(0.95, 0.2),
        Copper=(0.95, 0.25),
        Red=(0.3, 0.4),
        Gold=(0.9, 0.22),
        Ivory=(0.3, 0.3),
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
