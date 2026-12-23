"""Salvage cannon, "Second Shot". Two chambers cut from two wrecked tanks hang on one swinging breech behind a salvaged tank barrel. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Salvage"
PAINTS = {
    "Primary": "#2a55a4",
    "Secondary": "#d3a23c",
    "Accent": "#c23a17",
    "Hardware": "#191a1c",
    "Detail": "#b6b9ba",
    "Copper": "#d99a3c",
    "Red": "#c4261d",
    "Gold": "#f0b822",
    "Ivory": "#e8e3d0",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Secondary": [("*", ("Secondary",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Copper", "Gold", "Red", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad6f45"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (6.052, 18.037, 6.017)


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
    E2 = across
    b = Remake("SalvageCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    S = Vector((3.45, 0, -3.45))
    SD = Vector((1, 0, -1)).normalized()
    SN = Vector((1, 0, 1)).normalized()
    H = S * 0.5  # the spent chamber, the way to it, and the swing pin between both
    P = lambda a, r, y: E2(a)[0] * r + yv(y)

    def T(y0, r0):
        return [(y, r) for y, r in zip(y0, r0)]

    def plate(q, ch, c, u, v, n, outline, depth=0.2, ch_=0.05):
        q.slab(ch, face(Vector(c), Vector(u), Vector(v), Vector(n)), outline, depth, ch_)

    def nuts(q, at, y, r, n, s=0.28, d=1, turn=0.0):
        for i in range(n):
            a = TAU * i / n + turn
            c = Vector(at) + P(a, r, y)
            spun(q, "Detail", c, c + yv(d * 0.36), [(0, s * 1.3), (0.2, s * 1.3), (0.22, s), (0.75, s), (0.77, s * 0.55), (1, s * 0.45)], 6)

    def disc(q, ch, at, y0, y1, r0, r1, c=0.18, s=40):
        tube(q, ch, [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)], s, Matrix.Translation(at))

    def sector(q, ch, at, y0, y1, r0, r1, a0, a1, c=0.15, n=10):
        arc(q, ch, along(Vector(at) + yv(y0), Vector(at) + yv(y1)), r0, r1, math.pi - a1, math.pi - a0, 0, y1 - y0, c, n)

    # ---------- the bearing and the arm that carries the whole breech
    lug(p, (-5.7, -7.6, 0), (-2.8, -7.6, 0), 2.9)
    plate(p, "Hardware", (-3.3, -7.6, 0), yv(1), Z, X, box(-3.6, -2.6, 3.6, 2.6, 1.0), 0.9, 0.2)
    for y in (-10.6, -4.6):
        for z in (-1.8, 1.8):
            p.bolt(face(Vector((-3.3, y, z)), yv(1), Z, (-1, 0, 0)), 0, 0, 0, 0.26)
    # ---------- the loaded chamber, from the first tank: blue, in line with the barrel, a brass shell in it
    disc(p, "Primary", (0, 0, 0), -3.6, -1.8, 1.7, 3.15, 0.3)
    disc(p, "Primary", (0, 0, 0), -13.6, -11.8, 1.7, 3.15, 0.3)
    disc(p, "Hardware", (0, 0, 0), -1.85, -1.3, 1.5, 2.6, 0.12)
    for y in (-13.6, -3.6):
        pass
    nuts(p, (0, 0, 0), -1.82, 2.75, 10, 0.25, 1, 0.2)
    nuts(p, (0, 0, 0), -13.58, 2.75, 10, 0.25, -1, 0.2)
    for a0, a1 in ((1.75, 2.75), (3.0, 4.35), (4.6, 5.9), (0.55, 0.8)):
        sector(p, "Primary", (0, 0, 0), -11.9, -3.5, 2.25, 2.95, a0, a1)
    for y in (-10.4, -7.7, -5.0):
        disc(p, "Hardware", (0, 0, 0), y - 0.28, y + 0.28, 2.85, 3.18, 0.1)
    # the shell that waits in it
    spun(p, "Copper", yv(-12.0), yv(-5.6), [(0, 2.0), (0.03, 2.1), (0.06, 1.75), (0.1, 1.98), (0.82, 1.9), (0.9, 1.5), (1, 1.45)], 40)
    spun(p, "Red", yv(-5.6), yv(-3.2), [(0, 1.45), (0.3, 1.42), (0.7, 1.0), (1, 0.4)], 32)
    spun(p, "Gold", yv(-5.75), yv(-5.35), [(0, 1.55), (1, 1.55)], 32)
    for y in (-10.6, -7.0):
        tube(p, "Gold", [(y - 0.14, 1.93), (y, 2.02), (y + 0.14, 1.93)], 40)
    for a in (0.2,):
        label(p, face(P(a, 1.94, -8.6), E2(a)[1], yv(1), E2(a)[0]), 0.65, 1.7, "Ivory", 4, 3) if a > 0 else None
    for a in (2.25, 5.2):
        for y in (-11.0, -6.4):
            plate(p, "Detail", P(a, 2.9, y), E2(a)[1], yv(1), E2(a)[0], box(-0.45, -0.55, 0.45, 0.55, 0.15), 0.35, 0.08)
            p.bolt(face(P(a, 3.25, y), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.2)
    # its screw breech at the back: a thick door with lugs and a long locking handle
    spun(p, "Secondary", yv(-13.5), yv(-14.8), [(0, 2.65), (0.3, 2.75), (0.75, 2.55), (1, 2.2)], 40)
    for i in range(12):
        a = TAU * i / 12
        e, t = E2(a)
        if i % 3 != 2:
            plate(p, "Detail", e * 1.55 + yv(-14.75), t, e, -Vector(Y), box(-0.32, 0, 0.32, 0.75, 0.1), 0.5, 0.08)
    spun(p, "Hardware", yv(-14.7), yv(-16.0), [(0, 1.5), (0.4, 1.4), (0.45, 0.8), (1, 0.7)], 32)
    spun(p, "Copper", yv(-15.9), yv(-16.6), [(0, 0.95), (0.6, 0.95), (1, 0.6)], 6)
    p.horn("Detail", [(0, -16.2, 0), (-0.2, -16.4, 1.7), (-0.3, -16.9, 3.0)], [0.36, 0.3, 0.26], 8)
    spun(p, "Red", (-0.3, -16.9, 2.8), (-0.34, -17.25, 3.9), [(0, 0.3), (0.2, 0.55), (0.8, 0.55), (1, 0.3)], 16)
    p.horn("Detail", [(0, -16.2, 0), (0.2, -16.4, -1.5), (0.25, -16.7, -2.4)], [0.36, 0.3, 0.26], 8)
    spun(p, "Red", (0.25, -16.7, -2.3), (0.28, -16.95, -3.0), [(0, 0.3), (0.3, 0.48), (1, 0.35)], 16)
    # ---------- the spent chamber, from the second tank: sand yellow, swung out and down, still open and hot
    for y0, y1 in ((-3.9, -2.4), (-14.2, -12.6)):
        disc(p, "Secondary", S, y0, y1, 1.6, 2.5, 0.28)
    disc(p, "Detail", S, -15.0, -14.15, 1.55, 2.15, 0.12)
    disc(p, "Hardware", S, -2.45, -1.9, 0.9, 2.0, 0.12)
    spun(p, "Secondary", S + yv(-1.95), S + yv(-1.1), [(0, 1.7), (0.6, 1.3), (1, 0.7)], 24)
    nuts(p, S, -2.42, 2.1, 8, 0.23, 1, 0.1)
    nuts(p, S, -14.18, 2.35, 8, 0.2, -1, 0.1)
    for i in range(6):
        a = TAU * i / 6 + 0.25
        e, t = E2(a)
        sector(p, "Secondary" if i % 3 else "Accent", S, -12.7, -3.8, 1.75, 2.35, a - 0.25, a + 0.25, 0.14, 6)
        for y in (-11.6, -8.3, -5.0):
            p.rivet(face(S + P(a, 2.36, y), t, yv(1), e), 0, 0, 0, 0.17)
    for y in (-10.0, -6.5):
        disc(p, "Detail", S, y - 0.2, y + 0.2, 2.2, 2.55, 0.08)
    tube(p, "Hardware", [(-14.1, 1.55), (-14.1, 1.7), (-13.6, 1.75), (-13.6, 1.55)], 32, Matrix.Translation(S))
    g = b.node("hot", S)
    tube(g, "Glow", [(-14.3, 1.25), (-14.3, 1.5), (-3.0, 1.6), (-3.0, 1.35)], 40)
    spun(g, "Glow", yv(-13.4), yv(-3.4), [(0, 0.9), (0.5, 1.0), (1, 0.9)], 24)
    for k in range(3):
        disc(p, "Hardware", S, -15.3 - 0.0 * k, -15.05, 1.5, 1.9, 0.05) if k == 0 else None

    # ---------- the swinging breech: a figure eight of thick plate at each end, on one big pin
    def eight(y, d, ch="Hardware"):
        n = Vector((0, 1 if d > 0 else -1, 0))
        c = lambda t, s: SD * t + SN * s
        pts = [(c(t, s)) for t, s in ((-0.3, -1.9), (1.6, -1.25), (3.3, -1.25), (5.2, -1.7), (5.2, 1.7), (3.3, 1.25), (1.6, 1.25), (-0.3, 1.9))]
        u = SD
        v = SN
        f = face(yv(y), u, v, n)
        inv = f.inverted()
        out = [tuple((inv @ (q + yv(y)))[:2]) for q in pts]
        area = sum(out[i - 1][0] * out[i][1] - out[i][0] * out[i - 1][1] for i in range(len(out)))
        p.slab(ch, f, out if area > 0 else out[::-1], 0.5, 0.1)

    eight(-1.75, 1)
    eight(-13.85, -1)

    def yoke_ear(y0, y1):
        for t in (-0.0,):
            spun(p, "Hardware", H + yv(y0), H + yv(y1), [(0, 0.95), (1, 0.95)], 24)

    spun(p, "Detail", H + yv(-15.0), H + yv(-0.6), [(0, 0.5), (0.02, 0.75), (0.98, 0.75), (1, 0.5)], 20)
    for y, d in ((-0.7, 1), (-15.0, -1)):
        spun(p, "Accent", H + yv(y), H + yv(y + d * 0.9), [(0, 1.1), (0.55, 1.1), (0.6, 0.7), (1, 0.6)], 8)
    for y in (-9.0, -7.7, -6.4):
        spun(p, "Copper", H + yv(y - 0.45), H + yv(y + 0.45), [(0, 0.78), (0.15, 1.05), (0.85, 1.05), (1, 0.78)], 20)
    # the ram that swings it, on the outer side, and its hoses
    a_, b_ = Vector((-2.4, -12.2, -2.6)), Vector((1.0, -5.6, -4.9))
    for c in (a_, b_):
        spun(p, "Gold", c + Vector((-0.6, 0, 0)), c + Vector((0.6, 0, 0)), [(0, 0.5), (0.2, 0.75), (0.8, 0.75), (1, 0.5)], 16)
    p.piston(a_, b_, 0.66, 0.42)
    for x in (1.6, -1.6):
        pipe(
            p,
            "Red" if x > 0 else "Gold",
            [(x, -12.4, 2.9), (x * 1.15, -10.0, 3.7), (x * 0.9, -6.0, 3.65), (x * 0.8, -3.0, 3.4), (x * 0.8, -1.0, 2.8)],
            0.2,
            10,
            6,
        )
        fitting(p, (x, -12.4, 2.9), (0, 0.8, 0.5), 0.2, "Detail")
    plate(p, "Secondary", (0, -8.2, 3.05), X, yv(1), Z, box(-1.0, -1.5, 1.0, 1.5, 0.3), 0.75, 0.14)
    plate(p, "Hardware", (0, -6.7, 3.5), X, Z, Y, box(-0.8, -0.3, 0.8, 0.3, 0.1), 0.2, 0.05)
    for x in (-0.65, 0.65):
        for y in (-9.2, -7.3):
            p.bolt(face(Vector((x, y, 3.8)), X, yv(1), Z), 0, 0, 0, 0.18)
    # ---------- the face of the breech, where the barrel starts: a slab cut from turret armor
    disc(p, "Hardware", (0, 0, 0), -1.4, 0.2, 1.4, 2.9, 0.3)
    plate(
        p, "Primary", (0, 0.1, 0), X, Z, Y, [(-3.3, -2.0), (-2.0, -3.4), (1.6, -3.4), (3.4, -1.2), (3.4, 1.8), (1.8, 3.4), (-2.0, 3.4), (-3.3, 2.0)], 1.0, 0.25
    )
    for x, z in ((-2.6, -1.9), (-2.6, 1.9), (0, 2.85), (0, -2.85), (2.7, -1.1), (2.7, 1.3), (-1.7, 2.8), (1.4, 2.8), (-1.7, -2.8), (1.3, -2.8)):
        p.bolt(face(Vector((x, 1.1, z)), X, Z, Y), 0, 0, 0, 0.25)
    stripes(p, face(Vector((3.42, 0.6, 0.35)), yv(1), Z, X), 0.9, 2.6, 4)
    # ---------- the barrel: a tank gun, with its thermal sleeve, the fume bulge and a tall muzzle brake
    tube(p, "Hardware", [(1.0, 1.0), (1.0, 2.5), (2.2, 2.5), (2.2, 1.35), (15.0, 1.15), (15.0, 0.8)], 40)

    def sleeve(y0, y1, r, ch):
        tube(p, ch, [(y0, 1.15), (y0, r - 0.12), (y0 + 0.14, r), (y1 - 0.14, r), (y1, r - 0.12), (y1, 1.15)], 12)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            for y in (y0 + 0.35, y1 - 0.35):
                p.rivet(face(P(a, r * 0.965, y), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.11)

    sleeve(2.4, 4.5, 1.72, "Primary")
    sleeve(4.65, 6.3, 1.55, "Hardware")
    sleeve(10.6, 12.4, 1.5, "Secondary")
    sleeve(12.55, 14.4, 1.42, "Hardware")
    for y, r in ((2.3, 2.05), (4.57, 1.85), (6.4, 1.75), (10.5, 1.7), (12.47, 1.68), (14.5, 1.62)):
        hoop(p, "Detail", y - 0.14, y + 0.14, 1.1, r, 0.06, 40)
    spun(p, "Secondary", yv(6.5), yv(10.4), [(0, 1.5), (0.14, 2.45), (0.24, 2.75), (0.76, 2.75), (0.86, 2.45), (1, 1.5)], 44)
    for y in (7.35, 9.55):
        hoop(p, "Hardware", y - 0.18, y + 0.18, 2.4, 2.95, 0.08, 44)
    for i in range(10):
        a = TAU * i / 10 + 0.15
        e, t = E2(a)
        for y in (7.35, 9.55):
            p.bolt(face(P(a, 2.93, y), t, yv(1), e), 0, 0, 0, 0.17)
    for a in (0.0, math.pi / 2, math.pi, -math.pi / 2):
        e, t = E2(a)
        plate(p, "Primary", e * 2.68 + yv(8.45), t, yv(1), e, box(-0.85, -0.85, 0.85, 0.85, 0.25), 0.2, 0.06)
        for k in (-0.45, 0, 0.45):
            plate(p, "Hardware", e * 2.87 + yv(8.45) + t * k, t, yv(1), e, box(-0.12, -0.62, 0.12, 0.62, 0.05), 0.09, 0.02)
    for a in (0.75, -0.75):
        stripes(p, face(P(a, 2.76, 8.45), yv(1), E2(a)[1], E2(a)[0]), 1.6, 0.85, 4, "Ivory", "Accent")
    # two recoil cylinders above and below the barrel root
    for s_ in (1, -1):
        spun(p, "Secondary", (0, 0.9, s_ * 2.85), (0, 4.3, s_ * 2.85), [(0, 0.68), (0.06, 0.84), (0.9, 0.84), (0.93, 1.0), (1, 0.8)], 20)
        spun(p, "Detail", (0, 4.2, s_ * 2.85), (0, 6.6, s_ * 2.2), [(0, 0.4), (0.9, 0.4), (1, 0.58)], 14)
        for y in (1.8, 3.5):
            tube(p, "Hardware", [(-0.2, 0.8), (-0.2, 1.0), (0.2, 1.0), (0.2, 0.8)], 20, Matrix.Translation((0, y, s_ * 2.85)))
        pipe(
            p,
            "Copper",
            [(1.4, 0.9, s_ * 3.0), (1.6, 3.0, s_ * 2.2), (1.35, 6.2, s_ * 2.35), (1.2, 8.4, s_ * 2.9), (1.0, 10.8, s_ * 1.85), (0.8, 14.5, s_ * 1.45)],
            0.15,
            8,
            5,
        )
    for x in (1, -1):  # a short run of track, strapped on where the armor is gone
        for k in range(2):
            y = 1.3 + k * 0.92
            o = Vector((x * 2.2, y, 0))
            plate(p, "Hardware", o, yv(1), Z, (x, 0, 0), box(-0.4, -1.25, 0.4, 1.25, 0.12), 0.42, 0.1)
            plate(
                p,
                "Detail",
                o + Vector((x * 0.4, 0, 0)),
                yv(1),
                Z,
                (x, 0, 0),
                [(-0.28, -0.85), (0.28, -0.85), (0.1, 0), (0.28, 0.85), (-0.28, 0.85), (-0.1, 0)],
                0.2,
                0.05,
            )
            for z in (-1.35, 1.35):
                spun(p, "Detail", (x * 2.35, y - 0.43, z), (x * 2.35, y + 0.43, z), [(0, 0.2), (0.12, 0.28), (0.88, 0.28), (1, 0.2)], 10)
    # the muzzle brake: two tall flat baffles with open ports between them
    tube(p, "Hardware", [(14.6, 0.8), (14.6, 1.6), (15.4, 1.6), (15.4, 1.45), (17.4, 1.55), (17.4, 1.2), (13.0, 0.75)], 36)

    def baffle(y, w, h, d, ch):
        half = [(0.95, -h), (w * 0.55, -h), (w, -h * 0.55), (w, h * 0.55), (w * 0.55, h), (0.95, h), (0.95, 0.85), (1.5, 0.45), (1.5, -0.45), (0.95, -0.85)]
        for side in (1, -1):
            o = [(x * side, z) for x, z in half]
            o = o if side > 0 else o[::-1]
            plate(p, "Hardware", (0, y, 0), X, Z, Y, o, d, 0.14)
            plate(p, ch, (side * 0.18, y + d - 0.02, 0), X, Z, Y, [(x * 0.86, z * 0.9) for x, z in o], 0.22, 0.07)
            p.bolt(face(Vector((side * (w - 0.7), y + d + 0.2, 0)), X, Z, Y), 0, 0, 0, 0.26)
            for z in (-h + 0.65, h - 0.65):
                p.bolt(face(Vector((side * 1.7, y + d + 0.2, z)), X, Z, Y), 0, 0, 0, 0.22)
        for s_ in (1, -1):
            plate(p, "Detail", (0, y + 0.12, s_ * h), X, yv(1), (0, 0, s_), box(-w * 0.4, 0, w * 0.4, d - 0.24, 0.08), 0.16, 0.04)

    baffle(15.1, 3.5, 3.3, 0.65, "Secondary")
    baffle(16.9, 3.0, 2.8, 0.65, "Accent")
    for x in (-2.3, 2.3):
        for z in (-1.3, 1.3):
            spun(p, "Detail", (x, 15.6, z), (x * 0.93, 17.0, z), [(0, 0.3), (1, 0.3)], 10)
    tube(p, "Detail", [(17.35, 1.25), (17.35, 1.95), (17.8, 2.1), (18.0, 1.85), (18.0, 1.3), (17.0, 1.2)], 36)
    # dents, weld seams and chips
    bead(p, [(-2.9, -13.5, 1.2), (-1.0, -13.62, 3.0), (1.2, -13.55, 2.9)], 0.12, "Detail", 3)
    chips(p, 34, 3, "Primary", 0.9)
    chips(p, 20, 9, "Secondary", 0.9)
    l = b.node("ready")
    spun(l, "Glow", (0, -12.7, 3.15), (0, -12.7, 3.42), [(0, 0.34), (0.7, 0.28), (1, 0.12)], 16)
    spun(p, "Hardware", (0, -12.7, 2.9), (0, -12.7, 3.25), [(0, 0.55), (1, 0.48)], 16)
    # the breech is drawn in and the barrel drawn out, so that the gun reads as a long barrel
    fy = lambda y: -17.8 + (y + 17.7) * 0.8 if y <= 0.5 else -3.24 + (y - 0.5) * 1.214
    for _n, _p, _at, _t in b.nodes:
        for _bm in _p.mesh.values():
            for v_ in _bm.verts:
                v_.co.y = fy(v_.co.y + _at.y) - _at.y
    b.spots["spent"] = [[S.x, fy(-15.0), S.z], [S.x, fy(-8.0), S.z]]
    b.shine = dict(
        Primary=(0.3, 0.42),
        Secondary=(0.25, 0.48),
        Accent=(0.3, 0.45),
        Detail=(0.86, 0.33),
        Copper=(0.95, 0.24),
        Red=(0.2, 0.35),
        Gold=(0.5, 0.35),
        Ivory=(0, 0.5),
    )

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
