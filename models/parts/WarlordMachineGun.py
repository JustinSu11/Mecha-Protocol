"""War Drum: three tall glass tanks of red coolant on its flank, and a roller pump that pushes it to the barrels, beat by beat. Refs: roller pump of a heart-lung machine, Hotchkiss feed strip, M134 barrel clamps

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Warlord"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = {"Primary": "#ece3cf", "Secondary": "#5e0f1c", "Accent": "#e0a93a", "Hardware": "#15161a", "Detail": "#aab2bb", "Gold": "#e6b548", "Copper": "#c9783c"}
MESHES = {
    "Detail.HaloA": [("pump", ("Copper", "Detail", "Gold", "Primary", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary", "Secondary"))],
    "Accent": [("*", ("Gold", "Accent"))],
    "Hardware": [("*", ("Hardware", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"pump": ((-0.075, -1.45, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (4.009, 14.104, 4.131)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("glass",)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Coolant: deep red with slow bright places, and a bright skin on top of each tank.
    hot = between(0.42, 0.7, grain(points, 0.8) * 0.65 + grain(points, 2.1) * 0.35)[:, None]
    up = between(-2.6, 2.2, points[:, 2])[:, None]
    base = np.array((0.36, 0.1, 0.11)) + hot * (0.12 + 0.1 * up) * (1, 0.12, 0.1) * 1.6
    tank = (points[:, 1] < -4.2) & (np.hypot(points[:, 0] - 2.3, np.mod(points[:, 1] + 11.65 + 1.55, 3.1) - 1.55) < 1.12) & (abs(points[:, 2]) < 2.4)
    level = np.select([points[:, 1] < -10.1, points[:, 1] < -7.0], [1.35, 2.25], 0.55)
    skin = (tank & (points[:, 2] > level - 0.12))[:, None]
    base = np.where(skin, (0.66, 0.17, 0.15), base)
    slit = (abs(points[:, 1] - 2.06) < 0.5) & (np.hypot(points[:, 0], points[:, 2]) < 2.4)
    base = np.where(slit[:, None], (0.7, 0.14, 0.12), base)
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
    b = Remake("WarlordMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def out_(o, e, t, ahead=(0, 1, 0)):
        return face(o, t, ahead, e)

    def ring_(q, ch, y0, y1, r0, r1, c=0.12, sides=40):
        hoop(q, ch, y0, y1, r0, r1, c, sides)

    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

    def cartridge(q, c, e, L=1.7, r=0.27):
        c = Vector(c)
        spun(q, "Gold", c, c + e * L * 0.62, [(0, r * 0.9), (0.08, r), (0.12, r * 0.76), (0.18, r), (0.88, r), (1, r * 0.7)], 9)
        spun(q, "Copper", c + e * L * 0.62, c + e * L, [(0, r * 0.7), (0.4, r * 0.62), (0.8, r * 0.32), (1, 0.03)], 9)

    MX = -1.05  # the receiver sits toward the mech, the tanks and the pump toward the player
    # ---- mount
    lug(p, (-3.7, -6.2, 0), (-2.4, -6.2, 0), 2.0)
    spun(p, "Gold", (-3.2, -6.2, 0), (-2.5, -6.2, 0), [(0, 2.05), (0.4, 2.3), (1, 2.3)], 36)
    for i in range(8):
        a = TAU * i / 8
        p.bolt(face((-3.15, -6.2 + 2.15 * math.cos(a), 2.15 * math.sin(a)), Y, Z, -X), 0, 0, 0.02, 0.16)
    # ---- receiver: a black frame with bone armor
    p.slab("Hardware", face((MX - 1.5, -8.0, 0), Y, Z, X), box(-5.1, -2.2, 8.2, 2.2, 0.5), 3.0, 0.2)
    for s in (1, -1):
        fr = face((MX, -8.0, s * 2.15), Y, X, Z * s)
        p.slab("Primary", fr, box(-4.9, -1.75, 4.5, 1.75, 0.6), 0.55, 0.16)
        p.slab("Secondary", fr @ Matrix.Translation((0, 0, 0.42)), box(-4.4, -1.35, 4.0, 1.35, 0.4), 0.3, 0.08)
        p.slab("Gold", fr @ Matrix.Translation((0, 0, 0.62)), box(-4.1, -0.62, 3.7, 0.62, 0.2), 0.2, 0.05)
        for x in (-4.55, -2.6, -0.6, 1.4, 3.6, 4.2):
            for y in (-1.52, 1.52):
                p.rivet(fr, x, y, 0.56, 0.11)
        # the feed strip: shells stand in a gold rail
        for k in range(11):
            cartridge(p, (MX, -11.9 + k * 0.74, s * 2.72), Z * s, 1.22, 0.26)
        for x in (-0.42, 0.42):
            p.slab("Detail", face((MX + x, -8.2, s * 2.95), Y, Z * s, X), box(-4.15, -0.16, 4.15, 0.16, 0.06), 0.1, 0.03)
        for y in (-12.45, -3.75):
            p.slab("Primary", face((MX, y, s * 2.6), X, Z * s, Y), box(-0.75, 0, 0.75, 1.15, 0.22), 0.42, 0.08)
        # shoulder armor toward the shroud
        shell(p, "Primary", [(MX, -3.6, s * 2.3), (MX * 0.7, -1.6, s * 3.0), (0, 0.9, s * 2.7)], [(1.5, 0.5), (1.75, 0.75), (1.3, 0.5)], Z * s, 0, 1, X, KEEL)
        shell(
            p,
            "Secondary",
            [(MX, -3.9, s * 2.05), (MX * 0.7, -1.6, s * 2.7), (0, 1.2, s * 2.45)],
            [(1.75, 0.4), (2.05, 0.6), (1.55, 0.4)],
            Z * s,
            0,
            1,
            X,
            SQUARE,
        )
        for y in (-2.6, -1.5, -0.4):
            p.bolt(face((MX * 0.8, y, s * 3.72 - s * abs(y + 1.5) * 0.12), Y, X, Z * s), 0, 0, 0, 0.2)
    # mech side: bone plates before and behind the bearing
    for y0, y1 in ((-12.8, -8.7), (-3.7, -0.2)):
        y0, y1 = -y1, -y0
        fr = face((MX - 1.5, 0, 0), -Y, Z, -X)
        p.slab("Primary", fr, box(y0, -1.8, y1, 1.8, 0.45), 0.5, 0.14)
        p.slab("Secondary", fr @ Matrix.Translation((0, 0, 0.38)), box(y0 + 0.4, -1.35, y1 - 0.4, 1.35, 0.3), 0.28, 0.07)
        for k in range(4):
            p.slab("Hardware", fr @ Matrix.Translation((0, -0.9 + k * 0.52, 0.62)), box(y0 + 0.8, 0, y1 - 0.8, 0.26, 0.06), 0.1, 0.03)
        for y in (y0 + 0.22, y1 - 0.22):
            for z in (-1.5, 0, 1.5):
                p.rivet(fr, y, z, 0.51, 0.11)
    # rear: buffer, end plate, spade grips
    fr = face((MX, -13.0, 0), X, Z, -Y)
    p.slab("Primary", fr, box(-1.75, -2.2, 1.75, 2.2, 0.6), 0.4, 0.14)
    p.slab("Gold", fr @ Matrix.Translation((0, 0, 0.3)), box(-1.3, -1.7, 1.3, 1.7, 0.45), 0.2, 0.06)
    p.slab("Secondary", fr @ Matrix.Translation((0, 0, 0.4)), box(-1.1, -1.5, 1.1, 1.5, 0.4), 0.22, 0.06)
    spun(p, "Hardware", (MX, -13.5, 0), (MX, -14.1, 0), [(0, 0.85), (0.7, 0.85), (1, 0.55)], 24)
    boltring(p, (MX, -13.62, 0), X, Z, 1.12, 8, 0.17)
    for s in (1, -1):
        pipe(p, "Detail", [(MX - 0.9, -13.2, s * 1.9), (MX - 0.9, -13.95, s * 2.2), (MX + 0.9, -13.95, s * 2.2), (MX + 0.9, -13.2, s * 1.9)], 0.17, 8, 1)
    # ---- three tanks of coolant
    TX, TY = 2.3, (-11.65, -8.55, -5.45)
    LEV = (1.35, 2.25, 0.55)
    blood = b.node("blood", (0, 0, 0), None, 0)
    glass = b.node("glass", (0, 0, 0), None, 0)
    for y, lev in zip(TY, LEV):
        c = Vector((TX, y, 0))
        spun(blood, "Glow", c - Z * 2.55, c + Z * lev, [(0, 0.98), (0.02, 1.06), (0.97, 1.06), (1, 1.0)], 32)
        spun(glass, "Glow", c - Z * 2.6, c + Z * 2.6, [(0, 1.14), (1, 1.14)], 32)
        for s in (1, -1):
            spun(p, "Hardware", c + Z * s * 2.5, c + Z * s * 2.95, [(0, 1.2), (0.3, 1.42), (1, 1.42)], 32)
            spun(p, "Primary", c + Z * s * 2.9, c + Z * s * 3.35, [(0, 1.46), (0.6, 1.46), (1, 1.2)], 32)
            spun(p, "Gold", c + Z * s * 2.62, c + Z * s * 2.8, [(0, 1.42), (0.3, 1.52), (0.7, 1.52), (1, 1.42)], 32)
            spun(p, "Secondary", c + Z * s * 3.3, c + Z * s * 3.62, [(0, 0.95), (0.6, 0.95), (1, 0.7)], 24)
            boltring(p, c + Z * s * 3.34, X, Y, 1.14, 6, 0.17)
        for i in range(6):  # tie rods
            a = TAU * (i + 0.5) / 6
            o = c + Vector((math.cos(a), math.sin(a), 0)) * 1.28
            spun(p, "Detail", o - Z * 2.7, o + Z * 2.7, [(0, 0.11), (1, 0.11)], 8)
            if i in (0, 5):
                for k in (-1, 1):
                    spun(p, "Gold", o + Z * (k * 1.25 - 0.14), o + Z * (k * 1.25 + 0.14), [(0, 0.13), (0.3, 0.2), (0.7, 0.2), (1, 0.13)], 10)
        spun(p, "Primary", c - Z * 0.16, c + Z * 0.16, [(0, 1.14), (0.01, 1.34), (0.2, 1.42), (0.8, 1.42), (0.99, 1.34), (1, 1.14)], 32)
        for k in (-1, 1):
            p.slab("Hardware", face((1.0, y, k * 1.6), Y, Z, X), box(-0.7, -0.35, 0.7, 0.35, 0.12), 0.5, 0.08)
        # a scale on a strip in front of the glass
        p.slab("Primary", face((TX + 1.22, y - 0.82, 0), Y, Z, Vector((1, -0.62, 0)).normalized()), box(-0.14, -2.3, 0.14, 2.3, 0.06), 0.08, 0.02)
        for k in range(9):
            p.slab(
                "Hardware",
                face((TX + 1.29, y - 0.86, -2.0 + k * 0.5), Y, Z, Vector((1, -0.62, 0)).normalized()),
                box(-0.12, -0.05, 0.12 if k % 2 else 0.04, 0.05, 0.01),
                0.03,
                0.005,
            )
    # ---- the roller pump, a drum with its face to the player
    PY = -1.45
    PX = 0.8

    def disc(q, ch, x0, x1, prof, sides=48):
        spun(q, ch, (x0, PY, 0), (x1, PY, 0), prof, sides)

    disc(p, "Hardware", PX - 1.4, PX + 1.0, [(0, 2.3), (0.2, 2.95), (1, 2.95)])
    disc(p, "Secondary", PX + 0.85, PX + 1.35, [(0, 3.0), (0.2, 3.12), (0.8, 3.12), (1, 2.98)])
    disc(p, "Gold", PX + 1.3, PX + 1.5, [(0, 3.02), (0.3, 3.1), (0.7, 3.1), (1, 3.0)])
    disc(p, "Hardware", PX + 1.45, PX + 1.5, [(0, 2.95), (1, 2.95)])
    from kit.kit import _curve

    def at(a, r, x):
        return Vector((x, PY + r * math.cos(a), r * math.sin(a)))

    # rim: bone segments with bolts; two gaps, up front and down front, where the hoses come out
    for k in range(10):
        a0 = TAU * (k + 0.06) / 10
        a1 = TAU * (k + 0.94) / 10
        arc(p, "Primary", face((PX + 1.45, PY, 0), Y, Z, X), 2.5, 3.18, a0, a1, 0, 0.75, 0.12, 6)
        a = (a0 + a1) / 2
        p.bolt(face(at(a, 2.85, PX + 2.2), Y, Z, X), 0, 0, 0, 0.24)
    # the hose in the pump, squeezed by the rollers: black rubber with coolant that shows through it in lumps
    lumps = b.node("lumps", (0, 0, 0), None, 0)
    pipe(p, "Hardware", [at(TAU * k / 24, 2.08, PX + 1.95) for k in range(25)], 0.3, 10, 2)
    for k in range(6):
        a = TAU * k / 6 + 0.2
        pipe(lumps, "Glow", [at(a + d * 0.13, 2.08, PX + 1.97) for d in range(-3, 4)], lambda t: 0.16 + 0.2 * math.sin(math.pi * t) ** 0.5, 14, 2)
    disc(p, "Detail", PX + 1.45, PX + 1.7, [(0, 1.55), (0.5, 1.55), (1, 1.4)])
    disc(p, "Secondary", PX + 1.65, PX + 1.85, [(0, 1.3), (1, 1.2)])
    r = b.node("pump", (0, PY, 0), None, 0)

    def rat(a, rr, x):
        return Vector((x, rr * math.cos(a), rr * math.sin(a)))

    spun(r, "Gold", (PX + 1.8, 0, 0), (PX + 2.75, 0, 0), [(0, 0.62), (0.6, 0.74), (0.8, 0.74), (1, 0.5)], 24)
    r.bolt(face((PX + 2.75, 0, 0), Y, Z, X), 0, 0, 0, 0.5)
    for i in range(3):
        a = TAU * i / 3
        u = rat(a, 1, 0)
        v = u.cross(X)
        r.slab(
            "Primary", face((PX + 2.1, 0, 0), u, X.cross(u), X), [(0.35, -0.6), (1.35, -0.42), (1.78, -0.3), (1.78, 0.3), (1.35, 0.42), (0.35, 0.6)], 0.38, 0.1
        )
        r.slab("Secondary", face((PX + 2.42, 0, 0), u, X.cross(u), X), [(0.75, -0.26), (1.3, -0.18), (1.3, 0.18), (0.75, 0.26)], 0.14, 0.04)
        spun(r, "Detail", u * 1.62 + X * (PX + 1.75), u * 1.62 + X * (PX + 2.65), [(0, 0.36), (0.1, 0.46), (0.75, 0.46), (0.8, 0.36), (1, 0.3)], 20)
        r.bolt(face(u * 1.62 + X * (PX + 2.65), Y, Z, X), 0, 0, 0, 0.26)
        a2 = a + TAU / 6
        w_ = rat(a2, 1, 0)
        spun(r, "Copper", w_ * 0.5 + X * (PX + 2.2), w_ * 1.15 + X * (PX + 2.2), [(0, 0.15), (0.6, 0.15), (0.7, 0.24), (1, 0.2)], 12)

    # ---- hoses: from each tank over the top and the bottom to the pump, and from the pump to the shroud
    def hose(pts, n, rad=0.3, seed=0):
        C = _curve([Vector(q_) for q_ in pts], 10)
        pipe(p, "Hardware", pts, rad, 10, 6)
        for e_, d_ in ((0, 1), (-1, -1)):
            q_ = C[e_]
            spun(p, "Gold", q_, q_ + (C[e_ + d_] - q_).normalized() * 0.5, [(0, rad + 0.02), (0.2, rad + 0.16), (0.7, rad + 0.16), (1, rad)], 10)
        for k in range(n):
            j = int(len(C) * (k + 0.75) / (n + 0.5))
            m = C[max(1, j - 4) : j + 5]
            if len(m) > 3:
                pipe(lumps, "Glow", m, lambda t: rad - 0.12 + 0.19 * math.sin(math.pi * t) ** 0.5, 14, 1)
            q_ = C[min(len(C) - 2, j + 6)]
            spun(p, "Detail", q_, q_ + (C[min(len(C) - 1, j + 7)] - q_).normalized() * 0.16, [(0, rad), (0.2, rad + 0.1), (0.8, rad + 0.1), (1, rad)], 9)

    for s in (1, -1):
        hose([(TX, TY[2], s * 3.6), (TX, TY[2] + 0.9, s * 3.75), (TX + 0.1, -3.6, s * 3.35), (PX + 1.9, -2.6, s * 2.5)], 2)
        hose([(TX, TY[1], s * 3.6), (TX - 0.9, TY[1] + 1.2, s * 3.7), (TX - 1.35, -4.4, s * 3.6), (TX - 0.7, -2.4, s * 3.3)], 3, 0.26)
        hose([(TX, TY[0], s * 3.6), (TX + 0.35, TY[0] + 1.5, s * 3.72), (TX, TY[1], s * 3.62)], 1, 0.26)
        hose([(PX + 1.95, 0.2, s * 1.7), (PX + 1.9, 1.7, s * 2.3), (1.95, 3.0, s * 2.2), (1.3, 4.0, s * 1.55)], 2, 0.32)
    # ---- shroud: a bone collar with slits, the coolant glows in them
    tube(p, "Hardware", [(0.3, 0.8), (0.3, 2.2), (3.6, 2.2), (3.6, 0.8)], 40)
    ring_(p, "Primary", 0.5, 1.5, 1.6, 2.62)
    ring_(p, "Primary", 2.6, 3.4, 1.6, 2.55)
    ring_(p, "Gold", 1.42, 1.62, 1.6, 2.7, 0.06)
    ring_(p, "Gold", 2.5, 2.68, 1.6, 2.62, 0.06)
    ring_(p, "Secondary", 3.3, 3.9, 1.0, 2.2, 0.2)
    slits = b.node("slits", (0, 0, 0), None, 0)
    for i in range(12):
        e, t = E2(TAU * (i + 0.5) / 12)
        slits.slab("Glow", out_(e * 2.17 + yv(2.06), e, t), box(-0.3, -0.36, 0.3, 0.36, 0.1), 0.1, 0.02)
        e, t = E2(TAU * i / 12)
        p.slab("Detail", out_(e * 2.15 + yv(2.06), e, t), box(-0.16, -0.44, 0.16, 0.44, 0.04), 0.35, 0.05)
        p.bolt(out_(e * 2.6 + yv(1.0), e, t), 0, 0, 0, 0.19)
    # ---- six barrels with bone clamps
    for i in range(6):
        e, t = E2(TAU * i / 6)
        c = e * 1.36
        spun(p, "Hardware", c + yv(3.6), c + yv(13.1), [(0, 0.4), (0.35, 0.4), (0.36, 0.33), (1, 0.32)], 16)
        spun(p, "Detail", c + yv(12.7), c + yv(13.95), [(0, 0.34), (0.15, 0.47), (0.4, 0.38), (0.75, 0.5), (1, 0.36)], 16)
        spun(p, "Hardware", c + yv(13.85), c + yv(13.97), [(0, 0.22), (1, 0.22)], 12)
        spun(p, "Secondary", c + yv(6.1), c + yv(7.9), [(0, 0.4), (0.06, 0.52), (0.94, 0.52), (1, 0.4)], 16)
        for y in (6.45, 6.95, 7.45):
            spun(p, "Gold", c + yv(y), c + yv(y + 0.14), [(0, 0.5), (0.3, 0.58), (0.7, 0.58), (1, 0.5)], 10)
        spun(p, "Copper", c + yv(10.0), c + yv(10.35), [(0, 0.33), (0.2, 0.45), (0.8, 0.45), (1, 0.33)], 10)
    spun(p, "Hardware", yv(3.6), yv(12.4), [(0, 0.5), (1, 0.42)], 16)
    for y in (4.6, 5.0, 9.6, 10.6):
        ring_(p, "Detail", y, y + 0.2, 0.3, 0.72, 0.05, 20)
    for y, R in ((4.7, 2.2), (8.5, 2.1), (11.6, 2.05)):
        tube(p, "Primary", [(y, 0.5), (y, R - 0.15), (y + 0.15, R), (y + 0.75, R), (y + 0.9, R - 0.15), (y + 0.9, 0.5)], 40)
        ring_(p, "Gold", y + 0.33, y + 0.57, 1.7, R + 0.1, 0.06, 40)
        for i in range(6):
            e, t = E2(TAU * i / 6)
            e2, t2 = E2(TAU * (i + 0.5) / 6)
            p.bolt(out_(e2 * (R + 0.02) + yv(y + 0.17), e2, t2), 0, 0, 0, 0.14)
            spun(p, "Secondary", e * 1.36 + yv(y - 0.12), e * 1.36 + yv(y + 1.02), [(0, 0.44), (0.1, 0.56), (0.9, 0.56), (1, 0.44)], 16)
    # ---- the bayonet, as long as the barrels: dark red body, bright edge
    fr = lambda x: face((x, 0, 0), Y, Z, X)
    body = [(3.9, -2.5), (4.4, -3.35), (6.2, -3.55), (9.8, -3.55), (12.6, -3.2), (13.9, -2.62), (12.2, -2.62), (11.2, -2.42), (4.4, -2.3)]
    p.slab("Secondary", fr(-0.2), body, 0.4, 0.1)
    p.slab("Detail", fr(-0.1), [(4.6, -3.3), (6.2, -3.5), (6.5, -3.98), (10.2, -3.98), (12.9, -3.5), (14.0, -2.6), (12.6, -3.1), (9.8, -3.45)], 0.2, 0.09)
    p.slab("Gold", fr(-0.28), [(6.4, -3.15), (10.6, -3.1), (11.6, -2.85), (6.4, -2.8)], 0.56, 0.03)
    p.slab("Hardware", fr(-0.31), [(6.8, -3.05), (10.3, -3.02), (10.9, -2.92), (6.8, -2.9)], 0.62, 0.02)
    for y in (4.7, 8.5):
        p.slab("Primary", fr(-0.55), [(y - 0.1, -1.9), (y - 0.1, -2.75), (y + 0.15, -3.0), (y + 0.75, -3.0), (y + 1.0, -2.75), (y + 1.0, -1.9)], 1.1, 0.14)
        p.bolt(face((0.55, y + 0.45, -2.55), Y, Z, X), 0, 0, 0, 0.24)
    # ---- on top of the barrels: a sight rail and a cooling pipe
    pipe(p, "Detail", [(0, 3.7, 2.35), (0, 5.2, 2.75), (0, 8.8, 2.75), (0, 11.9, 2.35)], 0.19, 10, 5)
    for y in (5.6, 6.3, 7.0, 7.7):
        spun(p, "Gold", (0, y, 2.75), (0, y + 0.3, 2.75), [(0, 0.2), (0.3, 0.34), (0.7, 0.34), (1, 0.2)], 12)
    for y in (4.85, 8.6):
        p.slab("Primary", face((-0.35, y + 0.3, 2.0), Y, Z, X), [(-0.3, 0), (-0.2, 0.95), (0.2, 0.95), (0.3, 0)], 0.7, 0.1)
    chips(p, 20, 7, "Primary", 0.6)
    b.shine = dict(Primary=(0.2, 0.42), Secondary=(0.55, 0.3), Accent=(0.9, 0.28), Gold=(0.92, 0.26), Detail=(0.92, 0.24), Copper=(0.95, 0.28))

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes if n not in GONE]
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
