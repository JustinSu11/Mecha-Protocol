"""Cataclysm Cannon. An atomic cannon (after the M65 "Atomic Annie") with its reactor open: glowing fuel rods in a lead cage around the chamber. Mech at -x, muzzle at +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Cataclysm"
PAINTS = {
    "Primary": "#d8a016",
    "Secondary": "#515b73",
    "Accent": "#b0281c",
    "Hardware": "#141518",
    "Detail": "#b4bac0",
    "Copper": "#c9742f",
    "Red": "#c4261d",
    "Gold": "#e3b02c",
    "Ivory": "#e6e2d2",
    "Rock": "#0a0a0c",
}
MESHES = {
    "Detail.HaloA": [("block*", ("Detail", "Hardware", "Primary", "Secondary"))],
    "Glow.HaloA": [("block*", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Copper", "Secondary", "Accent", "Gold", "Rock", "Red", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#8a9d49"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "rod1": ((3.2, -7.05, 0.434), (0.0, -0.0, 0.0)),
    "rod2": ((3.2, -5.65, 0.232), (0.0, -0.0, 0.0)),
    "rod3": ((3.2, -4.25, -0.31), (0.0, -0.0, 0.0)),
    "rod4": ((3.2, -2.85, -0.398), (0.0, -0.0, 0.0)),
    "block0": ((0.0, -8.1, 0.0), (0.0, -0.7854, 0.0)),
    "block1": ((0.0, -2.673, 0.0), (0.0, -0.8149, 0.0)),
    "block2": ((0.024, -8.289, 0.0), (-0.0, -2.388, -0.0)),
    "block3": ((0.0, -2.97, 0.0), (-0.0, -2.3611, -0.0)),
    "block4": ((0.0, -7.853, 0.0), (-0.0, 2.3827, -0.0)),
    "block5": ((0.031, -3.036, 0.0), (-0.0, 2.3898, -0.0)),
    "block6": ((0.0, -8.234, 0.0), (0.0, 0.7952, 0.0)),
    "block7": ((0.0, -2.652, 0.0), (0.0, 0.7624, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (5.994, 18.598, 6.019)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The fuel rods are bright, and the vessel behind them is a deeper green.
    rods = (points[:, 0] > 2.6) & (np.abs(points[:, 2]) < 3.8)
    base = base * np.where(rods[:, None], (1, 1, 0.75), (0.4, 0.72, 0.2))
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
    from kit.kit import _curve

    b = Remake("CataclysmCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    V3 = Vector

    def E(a):
        a = math.radians(a)
        return V3((math.cos(a), 0, math.sin(a))), V3((-math.sin(a), 0, math.cos(a)))

    def P(a, r, y):
        e, t = E(a)
        return e * r + yv(y)

    def wall(q, ch, y, d, w, h, cut, c=0.2, x=0.0, z=0.0):
        """A thick plate that looks forward, w wide (x) and h high (z), from y to y + d."""
        q.slab(ch, frame((x, y, z), Z, X), box(-h / 2, -w / 2, h / 2, w / 2, cut), d, c, both=False)

    def brick(q, ch, o, u, v, n, w, h, d, c=0.12):
        q.slab(ch, face(o, u, v, n), box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), d, c)

    def studs(q, r, y, n, size=0.22, off=0):
        for i in range(n):
            e, t = E(360 * i / n + off)
            q.bolt(face(e * r + yv(y), t, yv(1), e), 0, 0, 0, size)

    XR = 3.2
    RODS = [-8.45, -7.05, -5.65, -4.25, -2.85]
    # ---------- the lead castle: two end walls of stacked plates, a ceiling and a floor with the rod guides in them
    for y0, s in ((-10.6, 1), (-1.9, 1)):
        wall(p, "Secondary", y0, 1.5, 8.6, 9.0, 2.2, 0.3)
        wall(p, "Hardware", y0 - 0.25, 0.3, 7.6, 8.0, 2.0, 0.08)
        wall(p, "Hardware", y0 + 1.45, 0.3, 7.6, 8.0, 2.0, 0.08)
        wall(p, "Primary", y0 + 0.35, 0.8, 9.1, 3.0, 0.5, 0.14)
        wall(p, "Primary", y0 + 0.35, 0.8, 3.0, 9.5, 0.5, 0.14)
        for k in range(5):
            brick(p, "Hardware", (4.5, y0 + 0.75, -1.0 + 0.5 * k), Y, Z, X, 0.95, 0.22, 0.14, 0.03)
    for s in (1, -1):  # ceiling and floor
        zz = s * 3.4
        p.slab("Secondary", frame((0, -5.5, zz - 0.45), X, Y), box(-3.0, -4.4, 3.9, 4.4, 0.5), 0.9, 0.18)
        p.slab("Primary", frame((0, -5.5, zz + s * 0.45 - 0.12), X, Y), box(1.4, -4.3, 4.1, 4.3, 0.5), 0.28, 0.08)
        for i, y in enumerate(RODS):
            spun(p, "Hardware", (XR, y, s * 3.65), (XR, y, s * 4.2), [(0, 0.66), (0.6, 0.66), (0.7, 0.58), (1, 0.56)], 24)
            spun(p, "Detail", (XR, y, s * 3.92), (XR, y, s * 4.08), [(0, 0.69), (1, 0.69)], 24)
        for y in (-9.0, -6.4, -3.9, -1.5):
            brick(p, "Hardware", (0.3, y, s * 3.85), X, Y, (0, 0, s), 2.2, 0.5, 0.5, 0.1)
        pipe(p, "Copper", [(1.4, -9.6, s * 4.2), (1.7, -8.4, s * 4.8), (1.7, -2.6, s * 4.8), (1.4, -0.9, s * 4.0), (1.2, 0.8, s * 3.0)], 0.28, 10, 4)
        pipe(p, "Detail", [(0.1, -9.6, s * 4.2), (0.4, -8.6, s * 4.65), (0.4, -2.4, s * 4.65), (0.1, -0.9, s * 4.0), (-0.1, 0.8, s * 3.0)], 0.2, 8, 4)
    # cage bars in front of the rods, and thick posts at the far corners
    for z in (2.25, -2.25):
        pipe(p, "Hardware", [(4.0, -9.3, z), (4.0, -1.6, z)], 0.2, 10, 1)
        for y in (-9.15, -7.75, -6.35, -4.95, -3.55, -2.15):
            spun(p, "Primary", (4.0, y - 0.2, z), (4.0, y + 0.2, z), [(0, 0.3), (0.2, 0.38), (0.8, 0.38), (1, 0.3)], 12)
    for s in (1, -1):
        spun(p, "Secondary", (-2.2, -9.4, s * 3.0), (-2.2, -1.6, s * 3.0), [(0, 0.9), (1, 0.9)], 8)
    # the reactor vessel around the chamber, glowing through its lattice
    core = b.node("core", (0, 0, 0), None, 0)
    tube(core, "Glow", [(-9.2, 1.8), (-9.2, 2.62), (-1.8, 2.62), (-1.8, 1.8)], 48)
    for y in (-9.1, -7.05, -4.25, -1.8):
        hoop(p, "Hardware", y - 0.18, y + 0.18, 2.3, 2.95, 0.08, 36)
        studs(p, 2.93, y, 12, 0.14, 15)
    for a in range(15, 360, 45):
        pipe(p, "Detail", [P(a, 2.8, -9.2), P(a, 2.8, -1.8)], 0.11, 6, 1)
    # the rods: each rides up and down on its own, with a steel clip in the middle and a capped head at each end
    for i, y in enumerate(RODS):
        q = b.node(f"rod{i}", (XR, y, 0), None, 0.02)
        spun(q, "Glow", (0, 0, -3.65), (0, 0, 3.65), [(0, 0.46), (1, 0.5)], 20)
        for z in (-2.7, -0.9, 0.9, 2.7):
            spun(q, "Hardware", (0, 0, z - 0.2), (0, 0, z + 0.2), [(0, 0.5), (0.2, 0.6), (0.8, 0.6), (1, 0.5)], 20)
        for s in (1, -1):
            spun(q, "Detail", (0, 0, s * 3.55), (0, 0, s * 4.45), [(0, 0.38), (1, 0.32)], 16)
            spun(q, "Primary" if i % 2 == 0 else "Accent", (0, 0, s * 4.3), (0, 0, s * 4.9), [(0, 0.48), (0.2, 0.63), (0.75, 0.63), (1, 0.4)], 8)
    # ---------- the breech: a heavy block with a screw plug, two lead casks beside it and a hand wheel
    wall(p, "Hardware", -12.0, 1.4, 6.4, 7.4, 1.4, 0.25)
    wall(p, "Secondary", -15.6, 3.6, 7.2, 6.4, 1.2, 0.35)
    wall(p, "Primary", -14.9, 2.2, 7.7, 3.4, 0.5, 0.18)
    wall(p, "Primary", -14.9, 2.2, 3.4, 6.9, 0.5, 0.18)
    spun(p, "Hardware", yv(-16.6), yv(-15.5), [(0, 2.3), (0.2, 2.9), (1, 2.9)], 36)
    hoop(p, "Detail", -16.45, -16.1, 2.2, 3.05, 0.08, 36)
    for i in range(16):
        e, t = E(22.5 * i)
        p.slab("Hardware", face(e * 2.0 + yv(-16.95), t, e, -yv(1)), box(-0.25, -0.35, 0.25, 0.35, 0.08), 0.45, 0.06)
    spun(p, "Copper", yv(-17.5), yv(-16.5), [(0, 0.9), (0.3, 1.4), (1, 1.7)], 28)
    spun(p, "Detail", yv(-18.15), yv(-17.4), [(0, 0.35), (0.3, 0.6), (1, 0.7)], 20)
    for i in range(4):
        e, t = E(90 * i + 45)
        pipe(p, "Primary", [e * 0.5 + yv(-17.8), e * 2.7 + yv(-17.9)], 0.18, 10, 1)
        spun(p, "Accent", e * 2.6 + yv(-18.2), e * 2.6 + yv(-17.5), [(0, 0.15), (0.3, 0.32), (0.7, 0.32), (1, 0.15)], 12)
    tube(p, "Primary", [(-18.05, 2.3), (-18.15, 2.45), (-18.05, 2.62), (-17.8, 2.45)], 36)
    for s in (1, -1):
        c = V3((1.6, 0, s * 4.3))
        spun(p, "Detail", c + yv(-15.6), c + yv(-11.0), [(0, 0.5), (0.06, 0.95), (0.12, 1.05), (0.88, 1.05), (0.94, 0.95), (1, 0.5)], 24)
        for y in (-14.6, -12.4):
            spun(p, "Hardware", c + yv(y), c + yv(y + 0.5), [(0, 1.08), (0.15, 1.2), (0.85, 1.2), (1, 1.08)], 24)
        spun(p, "Primary", c + yv(-13.9), c + yv(-12.9), [(0, 1.1), (1, 1.1)], 24)
        pipe(p, "Copper", [c + yv(-11.1), c + yv(-10.4) + V3((0, 0, s * 0.5)), (1.4, -9.6, s * 4.2)], 0.28, 10, 4)
        pipe(p, "Red", [c + yv(-15.5), (2.6, -16.3, s * 3.3), (1.6, -16.5, s * 2.4)], 0.18, 8, 5)
    f = face((3.75, -13.6, 0), Y, Z, X)
    p.slab("Hardware", f, box(-2.0, -1.55, 2.0, 1.55, 0.4), 0.5, 0.12)
    for s in (-0.8, 0.8):
        gauge(p, face((4.3, -13.6 + s, 0.45), Y, Z, X), 0.68, "Copper", "Ivory", 0.4 + s)
    stripes(p, face((4.28, -13.6, -0.85), Y, Z, X), 3.4, 0.6, 7)
    # ---------- the barrel: one heavy round tube run far out in front of the cage, stepped, with its sleeves and clamp rings
    tube(p, "Hardware", [(-0.2, 1.5), (-0.2, 2.85), (8.0, 2.65), (8.2, 2.45), (15.8, 2.35), (15.8, 1.9)], 48)

    def band(y, w, r, ch="Primary", n=16):
        hoop(p, "Hardware", y - w / 2 - 0.2, y + w / 2 + 0.2, 2.0, r - 0.24, 0.1, 48)
        hoop(p, ch, y - w / 2, y + w / 2, 2.2, r, 0.2, 48)
        if n:
            studs(p, r - 0.03, y, n, 0.2, 7)

    # the breech ring of the tube: an eight-sided yellow jacket against the cage
    tube(p, "Primary", [(0.3, 2.6), (0.3, 3.35), (0.6, 3.65), (3.0, 3.5), (3.3, 3.2), (3.3, 2.6)], 8)
    for i in range(8):
        a = 45 * i + 22.5
        e, t = E(a)
        f = face(e * 3.28 + yv(1.8), t, yv(1), e)
        p.slab("Hardware", f, box(-0.75, -0.95, 0.75, 0.95, 0.2), 0.26, 0.07)
        for k in (-1, 1):
            p.bolt(face(e * 3.55 + yv(1.8 + 0.6 * k), t, yv(1), e), 0, 0, 0, 0.2)
    band(3.95, 0.7, 3.35, "Detail")
    tube(p, "Secondary", [(4.6, 2.5), (4.6, 3.05), (4.9, 3.15), (7.5, 2.98), (7.8, 2.8), (7.8, 2.4)], 48)
    for i in range(8):
        a = 45 * i
        e, t = E(a)
        p.slab("Secondary", face(e * 3.0 + yv(6.2), t, yv(1), e), box(-0.34, -1.2, 0.34, 1.2, 0.14), 0.24, 0.07)
        for y in (5.4, 7.0):
            p.rivet(face(e * 3.27 + yv(y), t, yv(1), e), 0, 0, 0, 0.17)
    band(8.4, 0.7, 3.15, "Primary")
    for k in range(6):
        hoop(p, "Detail" if k % 2 else "Hardware", 9.2 + 0.36 * k, 9.4 + 0.36 * k, 2.2, 2.92 - 0.03 * k, 0.05, 40)
    band(11.7, 0.6, 2.95, "Accent", 14)
    tube(p, "Primary", [(12.3, 2.1), (12.3, 2.62), (12.5, 2.75), (14.4, 2.68), (14.6, 2.5), (14.6, 2.1)], 48)
    for s_ in (1, -1):
        stripes(p, face((s_ * 2.74, 13.45, 0), Y, Z, (s_, 0, 0)), 1.5, 1.0, 5)
        stripes(p, face((0, 13.45, s_ * 2.74), Y, X, (0, 0, s_)), 1.5, 1.0, 5)
    band(14.9, 0.45, 2.85, "Detail", 0)
    # short recoil cylinders above and below the root of the tube, their rods held by a lug on the middle band
    for s_ in (1, -1):
        z = s_ * 4.15
        spun(p, "Primary", (0, 0.1, z), (0, 3.6, z), [(0, 0.6), (0.06, 0.85), (0.9, 0.85), (0.93, 1.0), (1, 0.8)], 24)
        for y in (0.9, 2.4):
            spun(p, "Hardware", (0, y, z), (0, y + 0.45, z), [(0, 0.87), (0.2, 1.0), (0.8, 1.0), (1, 0.87)], 24)
        spun(p, "Detail", (0, 3.6, z), (0, 4.6, z), [(0, 0.36), (1, 0.36)], 16)
        spun(p, "Gold", (0, 4.35, z), (0, 5.0, z), [(0, 0.55), (0.3, 0.66), (1, 0.6)], 8)
        p.slab("Hardware", frame((0, 4.35, 0), Z, X), box(min(s_ * 2.7, s_ * 4.6), -0.55, max(s_ * 2.7, s_ * 4.6), 0.55, 0.25), 0.55, 0.14)
    label(p, face((3.62, 1.8, 0), Y, Z, X), 1.5, 1.3, "Gold", 4, 9)
    # ---------- the muzzle: one thick round ring, a dark bore
    tube(p, "Hardware", [(14.9, 2.2), (14.9, 3.0), (15.5, 3.9), (15.5, 2.2)], 48)
    tube(p, "Primary", [(15.5, 2.0), (15.5, 3.95), (16.0, 4.45), (17.6, 4.45), (18.1, 4.0), (18.1, 2.0)], 48)
    hoop(p, "Hardware", 16.35, 17.25, 4.0, 4.6, 0.12, 48)
    for i in range(12):
        e, t = E(30 * i)
        p.slab("Secondary", face(e * 4.52 + yv(16.8), t, yv(1), e), box(-0.56, -0.72, 0.56, 0.72, 0.22), 0.22, 0.06)
        p.bolt(face(e * 4.78 + yv(16.8), t, yv(1), e), 0, 0, 0, 0.28)
    tube(p, "Hardware", [(18.05, 1.9), (18.05, 3.7), (18.3, 3.5), (18.3, 2.05)], 48)
    tube(p, "Detail", [(18.15, 1.88), (18.15, 2.3), (18.45, 2.18), (18.45, 1.95)], 48)
    for i in range(12):
        e, t = E(30 * i + 15)
        p.bolt(face(e * 3.0 + yv(18.3), t, -e, yv(1)), 0, 0, 0, 0.28, "Gold")
    tube(p, "Rock", [(13.0, 1.84), (13.0, 1.94), (18.35, 1.94), (18.35, 1.84)], 40)
    spun(p, "Rock", yv(12.8), yv(13.1), [(0, 1.92), (1, 1.92)], 40)
    # ---------- the loose shielding: thick blocks of lead casing that float off the four corners of the reactor, clear of the barrel
    b.spots["blocks"] = 8
    for i in range(8):
        q = b.node(f"block{i}", (0, 0, 0), None, 0.05)
        h = math.radians(11.5)
        L = 2.05 if i % 2 == 0 else 1.75
        at = along((0, 0, 0), (0, 1, 0))
        c = at.to_3x3().inverted() @ V3((1, 0, 0))
        m = math.atan2(c.y, c.x)  # built around +x
        arc(q, "Secondary", at, 6.15, 7.0, m - h, m + h, -L, L, 0.24, 8)
        arc(q, "Hardware", at, 5.92, 6.22, m - h * 0.7, m + h * 0.7, -L * 0.75, L * 0.75, 0.08, 6)
        arc(q, "Glow", at, 5.82, 5.94, m - h * 0.45, m + h * 0.45, -L * 0.55, L * 0.55, 0.03, 6)
        for y in (-L + 0.34, L - 0.34):
            arc(q, "Primary", at, 6.93, 7.15, m - h * 0.92, m + h * 0.92, y - 0.24, y + 0.24, 0.08, 8)
        q.slab("Hardware", face((6.97, 0, 0), Z, Y, X), box(-0.6, -L * 0.45, 0.6, L * 0.45, 0.2), 0.2, 0.06)
        for k in (-0.34, 0, 0.34):
            q.slab("Glow", face((7.18, k * L, 0), Z, Y, X), box(-0.42, -0.09, 0.42, 0.09, 0.03), 0.05, 0.01)
        for k in (-1, 1):
            for j in (-1, 1):
                q.bolt(face((7.15, j * L * 0.37, k * 0.8), Y, Z, X), 0, 0, 0, 0.18)
    # ---------- the bearing on the mech's side
    p.slab("Hardware", face((-3.2, -5.5, 0), -V3(Y), Z, -V3(X)), box(-4.3, -3.4, 4.3, 3.4, 1.0), 0.9, 0.2)
    for y in (-9.0, -2.0):
        for z in (-2.3, 2.3):
            p.bolt(face((-4.1, y, z), Y, Z, -V3(X)), 0, 0, 0, 0.34)
    lug(p, (-6.1, -5.5, 0), (-3.4, -5.5, 0), 3.0)
    chips(p, 46, 5, "Primary", 0.8)
    b.shine = dict(
        Primary=(0.3, 0.5),
        Secondary=(0.55, 0.5),
        Accent=(0.3, 0.45),
        Hardware=(0.75, 0.42),
        Detail=(0.92, 0.26),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.85, 0.32),
        Ivory=(0.1, 0.5),
        Rock=(0, 1),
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
