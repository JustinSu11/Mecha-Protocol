"""Wallbreaker: a railway siege gun. Short fat hooped barrel, open screw breech, a firebox around it, and a concrete breaker on the loading crane

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Siege"
PAINTS = {
    "Primary": "#e0a011",
    "Secondary": "#3c454e",
    "Accent": "#c23a1c",
    "Hardware": "#141517",
    "Detail": "#b6b3ab",
    "Copper": "#cf7a36",
    "Red": "#c4261d",
    "Gold": "#e9b830",
    "Ivory": "#e8e1cc",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Secondary": [("*", ("Secondary",))],
    "Primary": [("*", ("Primary", "Accent"))],
    "Accent": [("*", ("Copper", "Ivory", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad683e"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"shell": ((4.43, 0.6, 3.9), None), "wheel": ((4.9, -15.05, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (6.004, 18.304, 6.345)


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
    b = Remake("SiegeCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    from kit import remake

    _tube, _hoop, _pipe = remake.tube, remake.hoop, remake.pipe

    def tube(q, ch, prof, sides=36, axis=None):
        _tube(q, ch, prof, sides, axis)

    def hoop(q, ch, y0, y1, r0, r1, c=0.16, sides=36, axis=None):
        _hoop(q, ch, y0, y1, r0, r1, c, sides, axis)

    def E2(a):
        return Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))

    def yv(y):
        return Vector((0, y, 0))

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def around(a, r, y):
        e, t = E2(a)
        return face(e * r + yv(y), t, Y, e)

    def rivring(y, r, n, size=0.2, off=0.0):
        for i in range(n):
            e, t = E2(TAU * (i + off) / n)
            spun(p, "Detail", e * (r - 0.08) + yv(y), e * (r + size * 0.9) + yv(y), [(0, size), (0.6, size * 0.9), (1, size * 0.4)], 6)

    def slots(q, f, w, h, n):
        for i in range(n):
            y = -h / 2 + h * (i + 0.5) / n
            q.slab("Hardware", f, box(-w / 2, y - h / n * 0.26, w / 2, y + h / n * 0.26, 0.03), 0.1, 0.02)

    def cheek(a, r, y, w, h, ch="Secondary"):
        f = around(a, r, y)
        p.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.2), 0.2, 0.05)
        p.slab(ch, f @ Matrix.Translation((0, 0, 0.14)), box(-w / 2 + 0.18, -h / 2 + 0.18, w / 2 - 0.18, h / 2 - 0.18, min(w, h) * 0.16), 0.22, 0.07)
        for x in (-1, 1):
            for y_ in (-1, 1):
                p.bolt(f, x * (w / 2 - 0.42), y_ * (h / 2 - 0.42), 0.36, 0.14)

    # ---- the mount: a turntable bearing on the mech's side
    lug(p, (-6, -3.0, 0), (-3.6, -3.0, 0), 3.2)
    spun(p, "Secondary", (-3.8, -3.0, 0), (-2.2, -3.0, 0), [(0, 2.5), (1, 3.1)], 32)
    # ---- the screw breech: a block with threads cut away in three runs, a hinge arm and a hand wheel
    for k in range(7):
        y = -17.3 + k * 0.52
        for i in range(3):
            a0 = TAU * i / 3 + 0.25
            arc(p, "Detail", along(yv(y), yv(y + 0.34)), 1.6, 2.55, a0, a0 + 1.35, 0, 0.34, 0.06, 8)
    spun(p, "Hardware", yv(-17.5), yv(-13.2), [(0, 1.6), (0.1, 2.0), (1, 2.0)], 32)
    spun(p, "Secondary", yv(-18.1), yv(-17.3), [(0, 1.3), (0.3, 2.2), (0.8, 2.3), (1, 2.0)], 32)
    boltring(p, yv(-18.0), X, Z, 1.6, 10, 0.18)
    spun(p, "Copper", yv(-18.25), yv(-18.0), [(0, 0.55), (1, 0.85)], 20)
    # the fire shows around the screw, in the gaps of its threads
    fs = b.node("fire2", (0, 0, 0), None, 0)
    tube(fs, "Glow", [(-16.6, 1.9), (-16.6, 2.06), (-13.5, 2.06), (-13.5, 1.9)], 40)
    # the hand wheel of the breech, on the outer side
    W = Vector((4.9, -15.4, 0))
    spun(p, "Hardware", (1.8, -15.4, 0), (4.7, -15.4, 0), [(0, 0.5), (1, 0.36)], 12)
    spun(p, "Secondary", (4.4, -15.4, 0), (5.3, -15.4, 0), [(0, 0.5), (0.3, 0.75), (0.8, 0.7), (1, 0.4)], 16)
    wh = b.node("wheel", W, None, 0.02)
    pipe(wh, "Accent", [Vector((0, math.cos(TAU * i / 28) * 2.35, math.sin(TAU * i / 28) * 2.35)) for i in range(29)], 0.28, 8, 1)
    for i in range(6):
        a = TAU * i / 6
        u = Vector((0, math.cos(a), math.sin(a)))
        pipe(wh, "Accent", [u * 0.5, u * 2.3], 0.17, 7, 1)
        spun(wh, "Detail", u * 2.35, u * 2.95, [(0, 0.2), (0.3, 0.26), (1, 0.2)], 8)
    spun(p, "Detail", (5.25, -15.4, 0), (5.75, -15.4, 0), [(0, 0.45), (0.6, 0.4), (1, 0.2)], 8)
    # the hinge arm of the breech block
    for z in (1, -1):
        p.horn("Secondary", [(1.6, -17.6, z * 1.0), (3.2, -17.4, z * 2.6), (3.6, -15.6, z * 3.4), (3.2, -13.4, z * 3.7)], [0.42, 0.4, 0.4, 0.45], 8)
        spun(p, "Detail", (3.2, -13.4, z * 3.0), (3.2, -13.4, z * 4.4), [(0, 0.4), (0.1, 0.62), (0.9, 0.62), (1, 0.4)], 14)
    # ---- the breech ring: thick, stepped, yellow
    tube(p, "Primary", [(-13.4, 2.0), (-13.4, 3.7), (-12.8, 4.35), (-11.3, 4.35), (-10.9, 3.9), (-10.9, 2.0)], 12)
    hoop(p, "Hardware", -13.6, -13.2, 2.4, 3.5, 0.1)
    rivring(-13.42, 3.0, 16, 0.18)
    hoop(p, "Secondary", -11.15, -10.6, 3.0, 4.15, 0.14)
    rivring(-12.1, 4.2, 12, 0.26, 0.5)
    for i in range(6):
        a = TAU * i / 6 + 0.0
        cheek(a, 4.2, -12.3, 1.5, 1.5)
    # ---- the firebox around the chamber: coals behind a cage of bars
    f = b.node("fire", (0, 0, 0), None, 0)
    tube(f, "Glow", [(-10.7, 3.0), (-10.7, 3.35), (-6.3, 3.35), (-6.3, 3.0)], 48)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        e, t = E2(a)
        pipe(p, "Hardware", [e * 3.55 + yv(-10.8), e * 3.85 + yv(-8.5), e * 3.55 + yv(-6.2)], 0.19, 6, 4)
    hoop(p, "Hardware", -8.75, -8.25, 3.6, 4.1, 0.12)
    rivring(-8.5, 4.05, 16, 0.15)
    # the fire door frame on the outer side, with its latch
    for y in (-10.55, -6.45):
        p.slab("Secondary", face((3.95, y, 0), Z, Y, X), box(-2.35, -0.3, 2.35, 0.3, 0.1), 0.42, 0.1)
    for z in (-2.35, 2.35):
        p.slab("Secondary", face((3.7, -8.5, z), Y, Z, X), box(-2.3, -0.3, 2.3, 0.3, 0.1), 0.7, 0.1)
        for y in (-9.9, -8.5, -7.1):
            p.bolt(face((4.4, y, z), Y, Z, X), 0, 0, 0, 0.16)
    pipe(p, "Detail", [(4.15, -10.5, -1.0), (4.45, -8.5, -1.0), (4.15, -6.5, -1.0)], 0.14, 7, 4)
    # two short chimneys, above and below, bent back
    for z in (1, -1):
        pipe(p, "Hardware", [(-0.2, -9.3, z * 3.6), (-0.2, -9.6, z * 4.9), (-0.2, -10.6, z * 5.75)], 0.6, 10, 4)
        for c, d in (((-0.2, -9.45, z * 4.3), (0, -0.2, z)), ((-0.2, -10.45, z * 5.62), (0, -0.75, z * 0.66))):
            d = Vector(d).normalized()
            spun(p, "Copper", Vector(c) - d * 0.2, Vector(c) + d * 0.25, [(0, 0.66), (0.2, 0.82), (0.8, 0.82), (1, 0.66)], 16)
    # ---- the barrel: hoops shrunk on one over the other, thinner towards the muzzle
    hoop(p, "Secondary", -6.35, -5.5, 2.4, 4.3, 0.18)
    rivring(-5.92, 4.25, 18, 0.2)
    hoop(p, "Primary", -5.5, -0.6, 2.4, 3.95, 0.3)
    hoop(p, "Hardware", -0.6, 0.2, 2.4, 3.65, 0.12)
    hoop(p, "Secondary", 0.2, 1.0, 2.4, 4.0, 0.18)
    rivring(0.6, 3.95, 18, 0.18, 0.5)
    hoop(p, "Primary", 1.0, 6.2, 2.4, 3.45, 0.25)
    hoop(p, "Secondary", 6.2, 7.1, 2.4, 3.7, 0.2)
    rivring(6.65, 3.65, 16, 0.18)
    tube(p, "Hardware", [(7.1, 2.4), (7.1, 3.1), (12.0, 2.85), (12.0, 2.3)])
    for k in range(7):
        hoop(p, "Detail" if k in (0, 6) else "Secondary", 7.45 + k * 0.65, 7.45 + k * 0.65 + 0.32, 2.6, 3.42 - k * 0.045, 0.08)
    hoop(p, "Primary", 12.0, 14.9, 2.3, 3.05, 0.2)
    hoop(p, "Hardware", 14.9, 15.5, 2.3, 3.35, 0.14)
    # the muzzle swell: a heavy bell with a very wide bore
    tube(p, "Secondary", [(15.3, 2.6), (15.3, 3.4), (16.0, 4.9), (16.4, 5.25), (17.5, 5.25), (17.9, 4.8), (17.9, 3.5), (17.5, 3.3)], 44)
    tube(p, "Copper", [(17.55, 3.2), (17.55, 3.75), (17.95, 3.85), (18.2, 3.55), (18.0, 3.15)], 44)
    tube(p, "Hardware", [(7.0, 2.4), (7.0, 2.75), (15.0, 2.85), (18.0, 3.3), (17.95, 2.95), (15.2, 2.5)], 36)
    hoop(p, "Accent", 16.55, 17.35, 4.9, 5.42, 0.14, 44)
    for k in range(8):
        a = TAU * k / 8
        pipe(p, "Secondary", [E2(a)[0] * 2.46 + yv(11.0), E2(a + 0.2)[0] * 2.6 + yv(14.6), E2(a + 0.42)[0] * 3.1 + yv(17.7)], 0.13, 5, 3)
    for i in range(12):
        a = TAU * i / 12
        e, t = E2(a)
        p.slab("Primary" if i % 2 == 0 else "Hardware", around(a, 5.38, 16.95), box(-1.05, -0.36, 1.05, 0.36, 0.12), 0.16, 0.05)
        spun(p, "Copper", e * 4.3 + yv(17.85), e * 4.3 + yv(18.3), [(0, 0.34), (0.3, 0.36), (0.7, 0.28), (1, 0.1)], 14)
        p.slab("Primary", face(e * 3.2 + yv(15.55), t, e, (0, -1, 0)), [(-0.22, 0), (0.22, 0), (0.32, 1.55), (-0.32, 1.55)], 0.45, 0.08)
    # plates, chevrons and lifting eyes on the two yellow hoops
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        cheek(a, 3.86, -3.05, 1.9, 3.3, "Primary")
        slots(p, around(a, 4.3, -3.6), 1.1, 1.3, 4)
        f = around(a, 4.24, -1.9)
        stripes(p, f, 1.3, 0.55, 3, "Ivory", "Hardware")
        cheek(a, 3.36, 3.6, 1.55, 3.4, "Secondary" if i % 2 else "Primary")
        f = around(a, 3.74, 3.6)
        for k in range(3):
            p.slab(
                "Hardware",
                f,
                [(-0.55, k * 0.7 - 1.0), (0, k * 0.7 - 0.5), (0.55, k * 0.7 - 1.0), (0.55, k * 0.7 - 0.65), (0, k * 0.7 - 0.15), (-0.55, k * 0.7 - 0.65)],
                0.09,
                0.02,
            )
        cheek(a - math.pi / 8, 2.95, 13.4, 1.5, 1.9, "Primary" if i % 2 else "Secondary")
    # ---- the railway carriage: a girder above and one below, with flanged wheels that ride the hoops as the gun recoils
    for z in (1, -1):
        fz = lambda o, s: [(y, zz * z) for y, zz in o][:: (1 if z > 0 else -1)]
        for x in (-1.45, 1.05):
            fr = frame((x, 0, 0), Y, Z)
            p.slab("Hardware", fr, fz([(-12.6, 4.45), (0.8, 4.45), (0.8, 4.85), (-12.6, 4.85)], z), 0.4, 0.08)
            p.slab("Primary", fr, fz([(-12.6, 5.65), (-0.2, 5.65), (0.8, 5.2), (0.8, 5.55), (0, 6.05), (-12.6, 6.05)], z), 0.4, 0.08)
            for k in range(6):
                y0 = -11.8 + k * 1.95
                y1 = y0 + 1.95
                pipe(
                    p,
                    "Secondary",
                    [(x + 0.2, y0, z * 4.65), (x + 0.2, y1, z * 5.85)] if k % 2 == 0 else [(x + 0.2, y0, z * 5.85), (x + 0.2, y1, z * 4.65)],
                    0.2,
                    6,
                    1,
                )
                pipe(p, "Secondary", [(x + 0.2, y0, z * 4.65), (x + 0.2, y0, z * 5.85)], 0.17, 6, 1)
            for k in range(7):
                y = -11.8 + k * 1.95
                [
                    spun(p, "Detail", (x + (0.4 if x > 0 else 0), y, z * zz), (x + (0.62 if x > 0 else -0.22), y, z * zz), [(0, 0.2), (1, 0.12)], 6)
                    for zz in (4.65, 5.85)
                ]
        for y in (-9.6, -5.5, -1.4):
            c = Vector((0, y, z * 4.95))
            for x in (-1.9, 1.9):
                s = 1 if x > 0 else -1
                spun(p, "Secondary", c + X_(x - s * 0.2), c + X_(x + s * 0.3), [(0, 1.05), (0.55, 1.05), (0.6, 0.9), (1, 0.85)], 20)
                spun(p, "Detail", c + X_(x + s * 0.28), c + X_(x + s * 0.46), [(0, 0.5), (1, 0.4)], 16)
                spun(p, "Accent", c + X_(x + s * 0.45), c + X_(x + s * 0.65), [(0, 0.24), (1, 0.16)], 6)
            spun(p, "Hardware", c + X_(-1.9), c + X_(1.9), [(0, 0.3), (1, 0.3)], 10)
        for y in (-12.7, 1.0):
            p.slab("Accent", face((0, y, z * 5.2), X, Z, Y if y > 0 else (0, -1, 0)), box(-1.75, -0.8, 1.75, 0.8, 0.3), 0.6, 0.12)
            for x in (-1.1, 1.1):
                spun(
                    p,
                    "Detail",
                    (x, y + (0.5 if y > 0 else -0.5), z * 5.2),
                    (x, y + (1.3 if y > 0 else -1.3), z * 5.2),
                    [(0, 0.25), (0.6, 0.25), (0.65, 0.5), (1, 0.46)],
                    12,
                )
        # saddles that hold the girder to the barrel
        for y in (-12.0, -5.95, 0.5):
            p.slab("Hardware", face((0, y - 0.3, z * 4.0), X, Z, (0, -1, 0)), box(-1.0, -0.6, 1.0, 0.7, 0.2), 0.6, 0.1) if False else p.slab(
                "Hardware", frame((-1.0, y - 0.3, z * 4.1 - 0.5), X, Y), box(0, 0, 2.0, 0.6, 0.15), 1.0, 0.1
            )
        braid(p, [(2.0, -12.6, z * 3.4), (2.9, -11.6, z * 4.6), (2.4, -7.4, z * 4.3), (1.8, -5.6, z * 3.9)], 0.28, "Accent", "Hardware")
        pipe(
            p,
            "Copper",
            [(2.6, -5.9, z * 3.3), (2.9, -2.0, z * 3.1), (2.7, 2.0, z * 2.6), (2.2, 6.4, z * 2.6), (2.0, 9.0, z * 2.4), (1.9, 12.4, z * 2.1)],
            0.22,
            8,
            5,
        )
    gauge(p, face((3.55, -12.3, 2.9), Y, Z, X), 1.0, "Detail", turn=0.4)
    gauge(p, face((3.55, -12.3, -2.9), Y, Z, X), 0.8, "Detail", turn=1.9)
    # ---- the loading crane: a post on the breech ring, a lattice jib, and the concrete breaker in a sling
    P0 = Vector((4.3, -11.9, 1.6))
    spun(p, "Secondary", P0, P0 + Vector((0, 0, 3.3)), [(0, 0.75), (0.1, 0.6), (0.85, 0.55), (0.9, 0.75), (1, 0.6)], 16)
    spun(p, "Accent", P0 + Vector((0, 0, -0.5)), P0 + Vector((0, 0, 0.3)), [(0, 0.8), (0.5, 0.95), (1, 0.8)], 16)
    top = P0 + Vector((0.3, 0, 3.1))
    end = Vector((4.75, 0.6, 4.0))
    for dz in (0, -0.9):
        pipe(p, "Primary", [top + Vector((0, 0, dz)), end + Vector((0, 0, dz * 0.25))], 0.24, 8, 1)
    for k in range(9):
        u0, u1 = k / 9, (k + 1) / 9
        A = top.lerp(end, u0)
        B = top.lerp(end, u1)
        d0, d1 = 0.9 - 0.68 * u0, 0.9 - 0.68 * u1
        pipe(p, "Primary", [A + Vector((0, 0, -d0)), B] if k % 2 else [A, B + Vector((0, 0, -d1))], 0.12, 5, 1)
        pipe(p, "Primary", [B, B + Vector((0, 0, -d1))], 0.11, 5, 1)
    mast = P0 + Vector((0, 0, 4.2))
    spun(p, "Secondary", P0 + Vector((0, 0, 3.2)), mast, [(0, 0.5), (1, 0.3)], 12)
    spun(p, "Detail", mast, mast + Vector((0, 0, 0.35)), [(0, 0.45), (1, 0.2)], 12)
    pipe(p, "Detail", [mast, top.lerp(end, 0.75)], 0.1, 6, 1)
    pipe(p, "Detail", [mast, Vector((2.6, -16.2, 3.4))], 0.1, 6, 1)
    spun(
        p,
        "Secondary",
        end + Vector((-0.55, 0, -0.1)),
        end + Vector((0.55, 0, -0.1)),
        [(0, 0.45), (0.15, 0.8), (0.4, 0.8), (0.45, 0.55), (0.55, 0.55), (0.6, 0.8), (0.85, 0.8), (1, 0.45)],
        18,
    )
    spun(p, "Detail", end + Vector((-0.75, 0, -0.1)), end + Vector((0.75, 0, -0.1)), [(0, 0.2), (1, 0.2)], 8)
    # the shell and its sling swing gently from the sheave
    H = end + Vector((0, 0, -0.1))
    s = b.node("shell", H, None, 0.03)
    S = Vector((0.05, -0.4, -5.75))

    def ring_(q, c, r, th, ch):
        pipe(q, ch, [c + Vector((math.cos(TAU * i / 10) * r, 0, math.sin(TAU * i / 10) * r)) for i in range(11)], th, 5, 1)

    for k in range(5):
        c = Vector((0, 0, -1.0 - k * 0.42))
        pipe(
            s,
            "Detail",
            [
                c
                + (
                    Vector((math.cos(TAU * i / 10) * 0.26, 0, math.sin(TAU * i / 10) * 0.32))
                    if k % 2 == 0
                    else Vector((0, math.cos(TAU * i / 10) * 0.26, math.sin(TAU * i / 10) * 0.32))
                )
                for i in range(11)
            ],
            0.09,
            5,
            1,
        )
    spun(s, "Accent", (0, 0, -2.9), (0, 0, -3.4), [(0, 0.2), (0.3, 0.48), (1, 0.42)], 10)
    s.horn("Hardware", [(0, 0, -3.3), (0, 0.2, -3.8), (0, 0, -4.05), (0, -0.25, -3.8)], [0.2, 0.2, 0.17, 0.07], 8)
    for dy in (-2.4, 1.6):
        pipe(s, "Detail", [(0, 0, -3.7), (0, dy, -4.55)], 0.09, 5, 1)
        tube(s, "Hardware", [(dy - 0.3, 1.2), (dy - 0.3, 1.52), (dy + 0.3, 1.52), (dy + 0.3, 1.2)], 28, Matrix.Translation(S))
    spun(s, "Secondary", S + yv(-4.3), S + yv(2.4), [(0, 0.8), (0.03, 1.2), (0.09, 1.32), (1, 1.32)], 28)
    spun(s, "Ivory", S + yv(2.4), S + yv(5.6), [(0, 1.32), (0.25, 1.26), (0.55, 1.02), (0.8, 0.66), (1, 0.32)], 28)
    spun(s, "Detail", S + yv(5.4), S + yv(7.0), [(0, 0.5), (0.25, 0.46), (0.3, 0.36), (1, 0.03)], 8)
    for i in range(6):
        e, t = E2(TAU * i / 6)
        s.horn("Detail", [S + e * 0.55 + yv(4.9), S + e * 0.72 + yv(5.6), S + e * 0.42 + yv(6.35)], [0.2, 0.17, 0.04], 5)
    hoop(s, "Accent", 3.1, 3.55, 0.8, 1.3, 0.06, 28, Matrix.Translation(S))
    hoop(s, "Hardware", 4.5, 5.0, 0.4, 0.95, 0.08, 28, Matrix.Translation(S))
    for y0, y1, r_, ch in ((-3.7, -3.25, 1.45, "Copper"), (-2.95, -2.6, 1.45, "Copper"), (0.3, 1.3, 1.37, "Red"), (2.2, 2.55, 1.43, "Hardware")):
        hoop(s, ch, y0, y1, 1.0, r_, 0.07, 28, Matrix.Translation(S))
    spun(s, "Hardware", S + yv(-4.6), S + yv(-4.25), [(0, 0.4), (1, 0.75)], 16)
    boltring(s, S + yv(-4.3), X, Z, 0.55, 6, 0.11)
    b.spots["end"] = list(end)
    chips(p, 22, 8, "Primary", 0.9)
    b.shine = dict(Primary=(0.3, 0.45), Secondary=(0.65, 0.42), Accent=(0.3, 0.42), Detail=(0.9, 0.3), Copper=(0.95, 0.28), Red=(0.25, 0.4), Ivory=(0.1, 0.5))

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
