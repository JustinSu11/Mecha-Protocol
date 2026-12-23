"""Military flak, "Skywatch": a field anti-aircraft gun with its own radar. Twin long barrels above and below, a tracking dish between them, a green scope on the outer side. The mech is at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Military"
PAINTS = {
    "Primary": "#c49258",
    "Secondary": "#1e5a44",
    "Accent": "#d4521c",
    "Hardware": "#15181a",
    "Detail": "#b4bcbc",
    "Copper": "#cf8a3e",
    "Red": "#c4261d",
    "Gold": "#e6b43a",
    "Ivory": "#e8e2cc",
}
MESHES = {
    "Detail.HaloA": [("dish", ("Detail", "Hardware", "Primary", "Secondary"))],
    "Glow.HaloA": [("feed", ("Glow",))],
    "Glow.HaloB": [("scope", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Gold", "Accent", "Red", "Copper", "Ivory"))],
    "Primary": [("*", ("Hardware", "Primary", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.502, 15.171, 7.054)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The radar screen: a sweep that trails off, range rings, a cross and a few blips. The browser draws it with a shader.
    v, w = (points[:, 1] + 5.6) / 2.34, points[:, 2] / 2.34
    r, a = np.hypot(v, w), np.arctan2(w, v)
    trail = (1 - (a % (2 * np.pi)) / (2 * np.pi)) ** 3
    base = np.array([(0.02, 0.17, 0.09)]) + np.outer(trail, (0.1, 0.72, 0.25))
    base = base + np.outer(
        np.exp(-(((np.abs(r - 0.5)) / 0.04) ** 2)) + np.exp(-(((r - 0.92) / 0.05) ** 2)) + (np.minimum(np.abs(v), np.abs(w)) < 0.025), (0.06, 0.4, 0.15)
    )
    for bv, bw in ((0.35, 0.45), (-0.55, 0.2), (0.15, -0.7)):
        base = base + np.outer(1 - between(0.08, 0.17, np.hypot(v - bv, w - bw)), (0.6, 1, 0.6))
    base = np.where((points[:, 1] > 0)[:, None], (0.35, 1, 0.55), base)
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
    b = Remake("MilitaryFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main

    def yv(y):
        return Vector((0, y, 0))

    def xv(x):
        return Vector((x, 0, 0))

    def zv(z):
        return Vector((0, 0, z))

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def tb(q, ch, x, z, prof, sides=28):
        q.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]], False)

    def rnd_(q, o, d, r, L, tip="Accent"):
        """One brass shell with a colored nose, from its base along d."""
        o, d = Vector(o), Vector(d).normalized()
        spun(q, "Gold", o, o + d * L * 0.66, [(0, r * 0.9), (0.04, r * 1.12), (0.09, r * 0.86), (0.12, r), (0.84, r * 0.97), (1, r * 0.74)], 14)
        spun(q, "Copper", o + d * L * 0.66, o + d * L * 0.73, [(0, r * 0.82), (1, r * 0.82)], 14)
        spun(q, tip, o + d * L * 0.73, o + d * L, [(0, r * 0.74), (0.35, r * 0.66), (0.75, r * 0.36), (1, r * 0.06)], 14)

    # ---- mount: the bearing, a traverse ring with teeth, on the mech side
    lug(p, (-6, -5.0, 0), (-3.4, -5.0, 0), 2.9)
    spun(p, "Secondary", (-3.7, -5, 0), (-2.4, -5, 0), [(0, 2.5), (0.3, 3.2), (1, 3.2)], 40)
    for i in range(24):
        a = TAU * i / 24
        p.slab(
            "Detail",
            face((-3.05, -5 + math.cos(a) * 3.2, math.sin(a) * 3.2), (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a)), (1, 0, 0)),
            box(-0.22, -0.05, 0.22, 0.34, 0.08),
            0.5,
            0.05,
        )
    # ---- the turret body between the two guns: an angular box of armor
    side = lambda pts: [(y, z) for y, z in pts]
    body = [(-11.2, -1.6), (-10.0, -2.5), (-1.2, -2.5), (0.6, -1.2), (0.6, 1.2), (-1.2, 2.5), (-10.0, 2.5), (-11.2, 1.6)]
    p.slab("Primary", frame((-2.5, 0, 0), Y, Z), body, 4.6, 0.35)
    for x, t in ((2.0, 0.3), (-2.75, 0.3)):
        p.slab(
            "Secondary",
            frame((x, 0, 0), Y, Z),
            [(-10.6, -1.3), (-9.6, -2.05), (-1.5, -2.05), (-0.1, -1.0), (-0.1, 1.0), (-1.5, 2.05), (-9.6, 2.05), (-10.6, 1.3)],
            t,
            0.1,
        )
    for y in (-10.0, -9.0, -2.0, -1.0):
        for z in (1.75, -1.75):
            p.bolt(face((2.32, y, z), Y, Z, X), 0, 0, 0, 0.18, "Detail")
    # ---- the green scope: the core. A hooded round tube face on the outer side
    S = Vector((2.3, -5.6, 0))
    spun(p, "Hardware", S, S + xv(1.3), [(0, 3.15), (0.45, 3.2), (0.55, 3.02), (1, 2.95)], 48)
    spun(p, "Primary", S + xv(1.2), S + xv(2.0), [(0, 3.05), (0.3, 3.1), (1, 2.9), (1, 2.55), (0.4, 2.45), (0, 2.45)], 48)
    spun(p, "Detail", S + xv(1.3), S + xv(1.62), [(0, 2.45), (0, 2.52), (1, 2.45), (1, 2.3), (0, 2.3)], 48)
    boltring(p, S + xv(2.02), Y, Z, 2.73, 12, 0.17, 0.13, "Detail")
    for a in (math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75):
        u = Vector((0, math.cos(a), math.sin(a)))
        p.slab("Secondary", face(S + xv(1.0) + u * 3.0, (0, -math.sin(a), math.cos(a)), u, X), box(-0.6, -0.2, 0.6, 0.55, 0.2), 0.8, 0.1)
        p.bolt(face(S + xv(1.82) + u * 3.22, Y, Z, X), 0, 0, 0, 0.2, "Gold")
    sc = b.node("scope", tuple(S + xv(1.3)), None, 0)
    sc.loft(
        "Glow",
        F,
        [
            [(x_, math.cos(TAU * i / 48) * r, math.sin(TAU * i / 48) * r) for i in range(48)]
            for x_, r in ((0, 2.34), (0.12, 2.2), (0.13, 1.85), (0.14, 1.45), (0.145, 1.1), (0.15, 0.75), (0.155, 0.4), (0.16, 0.03))
        ],
        False,
    )
    # crosshair wires and the graticule ring over the glass
    for a in range(4):
        u = Vector((0, math.cos(a * TAU / 4), math.sin(a * TAU / 4)))
        pipe(p, "Hardware", [S + xv(1.62) + u * 0.3, S + xv(1.62) + u * 2.4], 0.045, 6, 1)
    tube_ring = lambda q, ch, c, r, th, n=48: pipe(
        q, ch, [c + Vector((0, math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r)) for i in range(n + 1)], th, 6, 1
    )
    tube_ring(p, "Hardware", S + xv(1.62), 1.2, 0.045)
    spun(p, "Gold", S + xv(1.5), S + xv(1.75), [(0, 0.24), (1, 0.16)], 10)
    # knobs and lamps under and over the scope
    for z in (1, -1):
        for k, y in enumerate((-9.3, -1.9)):
            o = Vector((2.3, y, z * 1.15))
            spun(p, "Hardware", o, o + xv(0.55), [(0, 0.42), (0.4, 0.42), (0.5, 0.34), (1, 0.3)], 14)
            spun(p, "Gold" if k else "Accent", o + xv(0.5), o + xv(0.75), [(0, 0.2), (1, 0.16)], 8)
    # ---- the two guns, mirrored above and below
    tips = []
    for s in (1, -1):
        Z0 = s * 3.85
        # breech housing: a long armored box with a sliding block, clamped to the turret by two straps
        prof = [(-11.6, -1.0), (-10.8, -1.35), (-1.0, -1.35), (0.9, -1.0), (0.9, 1.0), (-1.0, 1.25), (-10.8, 1.25), (-11.6, 0.9)]
        p.slab("Secondary", frame((-1.5, 0, Z0), Y, Z), [(y, z * s) for y, z in prof][::s], 3.0, 0.3)
        p.slab("Primary", frame((1.45, 0, Z0), Y, Z), box(-10.2, -0.85, -6.6, 0.85, 0.3), 0.25, 0.08)
        p.slab("Primary", frame((1.45, 0, Z0), Y, Z), box(-3.8, -0.85, -0.6, 0.85, 0.3), 0.25, 0.08)
        for y in (-9.9, -6.9, -3.5, -0.9):
            for dz in (0.55, -0.55):
                p.rivet(face((1.72, y, Z0 + dz), Y, Z, X), 0, 0, 0.28, 0.14)
        # ejection port with the block inside
        p.slab("Hardware", frame((1.4, 0, Z0), Y, Z), box(-6.2, -0.8, -4.2, 0.8, 0.15), 0.3, 0.06)
        p.slab("Detail", frame((1.55, 0, Z0), Y, Z), box(-5.9, -0.45, -4.8, 0.45, 0.1), 0.3, 0.08)
        pipe(p, "Detail", [(1.8, -4.6, Z0), (2.5, -4.6, Z0), (2.7, -4.0, Z0)], 0.13, 8, 1)
        spun(p, "Red", (2.7, -4.2, Z0), (2.7, -3.5, Z0), [(0, 0.2), (0.3, 0.3), (1, 0.24)], 10)
        for y in (-8.6, -2.4):
            p.slab("Hardware", frame((0, y - 0.25, Z0), X, Z), box(-1.75, -1.6, 1.75, 1.6, 0.5), 0.0 + 0.01, 0.0) if False else None
            p.band(
                "Hardware",
                frame((0, y - 0.25, Z0), X, Z) if Vector(X).cross(Vector(Z)).y > 0 else frame((0, y + 0.25, Z0), X, Z),
                box(-1.68, -1.52, 1.68, 1.52, 0.45),
                0,
                0.24,
                0,
                0.5,
            )
            for dx in (1.55, -1.55):
                p.bolt(face((dx, y, Z0 + s * 1.5), X, Y, (0, 0, s)), 0, 0, 0, 0.2, "Detail")
        # ready shells standing in a clip above the breech, noses into the gun
        for i in range(5):
            y = -9.4 + i * 1.12
            spun(p, "Hardware", (0, y, s * 5.1), (0, y, s * 5.5), [(0, 0.5), (1, 0.46)], 12)
            rnd_(p, (0, y, s * 7.05), (0, 0, -s), 0.37, 2.3, "Accent" if i % 3 else "Ivory")
        for zz in (5.55, 6.45):
            p.slab("Hardware", frame((-0.55, -10.35, s * zz - 0.13), X, Y), box(0, 0, 1.1, 6.2, 0.15), 0.26, 0.06)
        for y in (-10.45, -4.05):
            p.slab("Secondary", frame((-0.65, y - 0.14, s * 5.0 if s > 0 else s * 6.8), X, Z), box(0, 0, 1.3, 1.8, 0.2), 0.3, 0.06) if False else p.slab(
                "Secondary", face((0, y, s * 5.9), Z, X, Y), box(-1.0, -0.7, 1.0, 0.7, 0.2), 0.3, 0.06
            )
        # trunnion nose where the barrel leaves
        tb(p, "Hardware", 0, Z0, [(0.7, 0.5), (0.7, 1.25), (1.2, 1.35), (1.7, 1.15), (1.7, 0.5)])
        boltring(p, (0, 1.72, Z0), X, Z, 0.95, 8, 0.11, 0, "Detail")
        # barrel
        tb(p, "Hardware", 0, Z0, [(1.6, 0.25), (1.6, 0.56), (8.6, 0.5), (8.6, 0.46), (13.0, 0.42), (13.0, 0.25)])
        tb(p, "Detail", 0, Z0, [(1.7, 0.5), (1.7, 0.72), (2.5, 0.72), (2.5, 0.5)])
        spring(p, (0, 2.5, Z0), (0, 6.6, Z0), 0.82, 9, 0.14, "Detail", None)
        for y in (6.55, 7.2):
            tb(p, "Primary" if y < 7 else "Secondary", 0, Z0, [(y, 0.4), (y, 1.0), (y + 0.1, 1.08), (y + 0.45, 1.08), (y + 0.55, 1.0), (y + 0.55, 0.4)])
        for dx in (1, -1):
            pipe(p, "Detail", [(dx * 0.88, 1.5, Z0), (dx * 0.88, 7.0, Z0)], 0.15, 8, 1)
            spun(p, "Hardware", (dx * 0.88, 7.7, Z0), (dx * 0.88, 8.1, Z0), [(0, 0.24), (1, 0.16)], 8)
        for i in range(6):
            y = 8.5 + i * 0.34
            tb(p, "Detail" if i % 2 == 0 else "Hardware", 0, Z0, [(y, 0.42), (y, 0.74), (y + 0.17, 0.74), (y + 0.17, 0.42)])
        tb(p, "Accent", 0, Z0, [(11.0, 0.4), (11.0, 0.6), (11.35, 0.6), (11.35, 0.4)])
        # muzzle velocity ring and the wide flash cone
        tb(p, "Hardware", 0, Z0, [(12.0, 0.4), (12.0, 0.85), (12.2, 0.92), (12.55, 0.92), (12.75, 0.8), (12.75, 0.4)])
        boltring(p, (0, 12.02, Z0), X, Z, 0.66, 6, 0.1, 0, "Gold")
        tb(p, "Hardware", 0, Z0, [(12.6, 0.46), (12.6, 0.68), (14.75, 1.45), (15.0, 1.45), (15.0, 1.22), (14.75, 1.2), (13.0, 0.36)])
        tb(p, "Primary", 0, Z0, [(14.55, 1.36), (14.55, 1.56), (14.9, 1.62), (15.02, 1.45), (15.0, 1.36)])
        tb(p, "Detail", 0, Z0, [(13.2, 0.86), (13.2, 1.03), (13.45, 1.12), (13.45, 0.93)])
        tips.append([0, 15.0, Z0])
        # feed belt on the outer side: it climbs from the turret into the breech
        C = [
            Vector((2.5, -10.9, s * 1.9)),
            Vector((2.6, -10.9, s * 3.0)),
            Vector((2.5, -10.0, s * 4.2)),
            Vector((2.1, -8.4, s * 4.2)),
            Vector((1.6, -7.2, s * 3.8)),
        ]
        from kit.kit import _curve

        P = _curve(C, 10)
        acc = 0
        last = P[0]
        for c in P[1:]:
            acc += (c - last).length
            last = c
            if acc > 0.56:
                acc = 0
                t = Vector((0, c.y - P[0].y + 0.01, c.z - P[0].z))
                rnd_(p, c + Vector((-0.6, 0, 0)), (1, 0, 0), 0.24, 1.3, "Red")
                spun(p, "Hardware", c + Vector((-0.2, 0, 0)), c + Vector((0.15, 0, 0)), [(0, 0.3), (1, 0.3)], 10)
        p.slab("Hardware", frame((1.9, -11.6, s * 1.9 - 0.55), Y, Z), box(0, 0, 1.5, 1.1, 0.25), 1.1, 0.12)
    # ---- rear: the generator drum with cooling fins, and the two laying wheels
    spun(p, "Hardware", yv(-15.0), yv(-10.8), [(0, 1.3), (0.08, 1.75), (0.9, 1.75), (1, 1.5)], 32)
    for i in range(7):
        y = -14.5 + i * 0.48
        spun(p, "Detail", yv(y), yv(y + 0.2), [(0, 2.05), (0.5, 2.15), (1, 2.05)], 32)
    spun(p, "Primary", yv(-11.3), yv(-10.6), [(0, 2.3), (0.4, 2.35), (1, 2.1)], 32)
    spun(p, "Gold", yv(-15.15), yv(-14.95), [(0, 0.8), (1, 0.95)], 20)
    boltring(p, yv(-15.02), X, Z, 1.25, 8, 0.14, 0, "Gold")

    def wheel(q, c, r):
        pipe(q, "Accent", [c + Vector((0, math.cos(TAU * i / 32) * r, math.sin(TAU * i / 32) * r)) for i in range(33)], 0.17, 8, 1)
        for i in range(5):
            a = TAU * i / 5 + 0.3
            pipe(q, "Detail", [c + xv(-0.2), c + Vector((0, math.cos(a) * r, math.sin(a) * r))], 0.1, 6, 1)
        spun(q, "Hardware", c + xv(-0.9), c + xv(0.15), [(0, 0.5), (0.6, 0.4), (1, 0.3)], 12)
        spun(q, "Gold", c + Vector((0, r, 0)), c + Vector((0.8, r, 0)), [(0, 0.14), (0.4, 0.22), (1, 0.2)], 10)

    wheel(p, Vector((3.4, -11.6, 0)), 1.55)
    p.slab("Hardware", frame((1.6, -12.3, -0.8), Y, Z), box(0, 0, 1.5, 1.6, 0.3), 0.9, 0.15)
    for z in (1, -1):
        braid(p, [(1.2, -13.2, z * 1.6), (2.8, -13.4, z * 2.2), (3.0, -11.0, z * 3.0), (2.4, -9.0, z * 2.7), (2.4, -8.4, z * 1.9)], 0.2, "Accent", "Hardware")
        pipe(p, "Copper", [(2.5, -2.6, z * 2.35), (2.8, -0.6, z * 2.1), (1.8, 1.4, z * 1.5), (1.2, 2.8, z * 0.9)], 0.17, 8, 5)
        p.slab("Hardware", face((0, -5.5, z * 2.5), Y, X, (0, 0, z)), box(-2.6, -1.2, 2.6, 1.2, 0.5), 0.25, 0.08)
    # barrel braces: a forked strut from the turret nose holds each barrel's recoil collar
    for s in (1, -1):
        for x in (0.95, -1.25):
            pipe(p, "Secondary", [(x, -0.2, s * 2.3), (x, 3.0, s * 2.55), (x * 0.9, 6.8, s * (3.85 - 1.0))], 0.17, 8, 3)
            for y, z in ((1.6, 2.4), (4.4, 2.66)):
                spun(p, "Gold", (x - 0.25, y, s * z), (x + 0.25, y, s * z), [(0, 0.24), (0.5, 0.3), (1, 0.24)], 10)
        pipe(p, "Detail", [(-1.2, 4.6, s * 2.68), (0.95, 4.6, s * 2.68)], 0.11, 8, 1)
        # a gunsight on each gun: a short tube with a lens, on a bracket beside the trunnion
        o = Vector((2.25, -1.6, s * 3.05))
        spun(p, "Hardware", o, o + yv(2.4), [(0, 0.3), (0.1, 0.42), (0.6, 0.42), (0.65, 0.55), (1, 0.55), (1, 0.42)], 16)
        spun(p, "Gold", o + yv(0.5), o + yv(0.75), [(0, 0.5), (1, 0.5)], 16)
        spun(p, "Red", o + yv(2.3), o + yv(2.42), [(0, 0.4), (1, 0.2)], 16)
        for y in (-1.3, -0.2):
            p.slab("Detail", face((1.5, y, s * 3.05), Y, Z, X), box(-0.14, -0.4, 0.14, 0.4, 0.05), 0.8, 0.03)
    # the elevation arc with its teeth, under and over the scope's rear
    for s in (1, -1):
        C_ = Vector((2.55, -9.3, 0))
        arc_ = [C_ + Vector((0, -math.cos(t_) * 1.9, s * math.sin(t_) * 1.9)) for t_ in [0.35 + i * 0.11 for i in range(10)]]
        pipe(p, "Gold", arc_, 0.14, 6, 3)
        for c in arc_[::1]:
            e = (c - C_).normalized()
            spun(p, "Gold", c, c + e * 0.34, [(0, 0.12), (1, 0.07)], 6)
    # a listening antenna behind each breech: a boom with crossed dipoles, each shorter than the last, and a recoil buffer under it
    for s in (1, -1):
        z = s * 4.1
        spun(p, "Hardware", (0, -12.2, z), (0, -11.4, z), [(0, 0.7), (0.2, 0.95), (1, 0.95)], 20)
        spun(p, "Primary", (0, -13.0, z), (0, -12.2, z), [(0, 0.35), (0.2, 0.6), (1, 0.7)], 16)
        spun(p, "Detail", (0, -15.0, z), (0, -12.8, z), [(0, 0.12), (1, 0.18)], 8)
        for i, (y, L) in enumerate(((-13.35, 1.75), (-14.05, 1.45), (-14.75, 1.15))):
            spun(p, "Gold", (0, y - 0.14, z), (0, y + 0.14, z), [(0, 0.28), (1, 0.28)], 10)
            for d in ((0, 0, 1), (1, 0, 0)):
                v = Vector(d)
                c = Vector((0, y, z))
                pipe(p, "Detail", [c - v * L, c + v * L], 0.09, 6, 1)
                for e in (1, -1):
                    spun(p, "Accent", c + v * e * (L - 0.25), c + v * e * (L + 0.05), [(0, 0.15), (1, 0.15)], 8)
        pipe(p, "Red", [(0.6, -12.4, z), (1.6, -12.0, z - s * 0.4), (2.0, -10.6, z - s * 0.9)], 0.13, 8, 5)
    # the mech side: hatches, vents and a cable run on each breech
    for s in (1, -1):
        z = s * 3.85
        Xm = (-1, 0, 0)
        for y in (-7.4, -3.4):
            p.slab("Primary", face((-1.5, y, z), Y, Z, Xm), box(-1.2, -0.8, 1.2, 0.8, 0.3), 0.22, 0.07)
            for dy in (-0.8, 0.8):
                for dz in (-0.45, 0.45):
                    p.rivet(face((-1.72, y + dy, z + dz), Y, Z, Xm), 0, 0, 0, 0.13)
        for i in range(4):
            p.slab("Hardware", face((-1.72, -7.9 + i * 0.34, z), Y, Z, Xm), box(-0.08, -0.55, 0.08, 0.55, 0.03), 0.12, 0.02)
        pipe(p, "Red", [(-1.75, -9.6, z - s * 0.6), (-2.0, -5.4, z - s * 1.05), (-1.8, -1.2, z - s * 0.7)], 0.13, 8, 5)
        label(p, face((-1.75, -3.4, z), Y, Z, Xm), 1.5, 0.9, "Ivory", 2, 5)
    # warning stripes and rating plate on the front slope
    stripes(p, face((2.33, -2.45, 2.0), Y, Z, X), 1.6, 0.4, 4)
    label(p, face((2.34, -9.1, 0), Z, Y, X), 1.0, 1.1, "Ivory", 3, 2)
    # ---- the radar: a mast from the turret nose, and a dish that turns on it, between the barrels
    D = Vector((0.4, 4.2, 0))
    p.slab("Hardware", frame((-0.5, 0.3, -0.45), Y, Z), [(0, 0), (2.6, 0.1), (2.6, 0.8), (0, 0.9)], 1.0, 0.12)
    spun(p, "Secondary", (D.x, 2.4, 0), (D.x, 3.3, 0), [(0, 1.0), (0.6, 0.85), (1, 0.65)], 20)
    spun(p, "Gold", (D.x, 3.2, 0), (D.x, 3.5, 0), [(0, 0.7), (1, 0.62)], 20)
    d = b.node("dish", tuple(D), None, 0)
    spun(d, "Hardware", (0, -0.8, 0), (0, -0.2, 0), [(0, 0.55), (1, 0.7)], 20)

    def par(rr, off):
        return -0.25 + 0.85 * (rr / 2.45) ** 2 + off

    def bowl(q, ch, o0, o1, r0, r1, n=40):
        q.loft(
            ch,
            F,
            [
                [(math.cos(TAU * i / n) * r, par(r, off), math.sin(TAU * i / n) * r) for i in range(n)]
                for r, off in [(r0 + (r1 - r0) * k / 6, o0) for k in range(7)] + [(r1 - (r1 - r0) * k / 6, o1) for k in range(7)] + [(r0, o0)]
            ],
            False,
        )

    bowl(d, "Primary", -0.1, 0.12, 0.15, 2.45)
    bowl(d, "Secondary", 0.12, 0.17, 0.3, 1.55)
    bowl(d, "Hardware", -0.2, 0.24, 2.34, 2.55)
    for i in range(8):
        a = TAU * i / 8
        e = Vector((math.cos(a), 0, math.sin(a)))
        pipe(d, "Detail", [e * r + yv(par(r, -0.28)) for r in (0.4, 1.2, 1.9, 2.45)], 0.1, 6, 3)
        d.rivet(face(e * 2.0 + yv(par(2.0, 0.2)), (-math.sin(a), 0, math.cos(a)), e, Y), 0, 0, 0.28, 0.12)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        e = Vector((math.cos(a), 0, math.sin(a)))
        pipe(d, "Detail", [e * 2.3 + yv(0.55), yv(1.55)], 0.075, 6, 1)
    spun(d, "Hardware", (0, 1.35, 0), (0, 1.75, 0), [(0, 0.25), (0.5, 0.42), (1, 0.34)], 16)
    f = b.node("feed", tuple(D), None, 0)
    spun(f, "Glow", (0, 1.72, 0), (0, 2.0, 0), [(0, 0.28), (1, 0.12)], 14)
    b.spots["tips"] = tips
    b.spots["dish"] = list(D)
    b.spots["scope"] = list(S + xv(1.5))
    b.shine = dict(
        Primary=(0.2, 0.52),
        Secondary=(0.3, 0.45),
        Accent=(0.35, 0.4),
        Detail=(0.92, 0.26),
        Gold=(0.92, 0.26),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Hardware=(0.6, 0.45),
        Ivory=(0.05, 0.45),
    )
    chips(p, 30, 3, "Primary", 0.8)
    chips(p, 24, 7, "Secondary", 0.8)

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
