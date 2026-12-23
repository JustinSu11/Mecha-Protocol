"""Siege flak, "Arrow Storm": a polybolos in steel. A chain drive on two spoked wheels carries finned dart shells into twin barrels, a forge glows behind them. The mech is at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Siege"
PAINTS = {
    "Primary": "#1d4fa8",
    "Secondary": "#3b4350",
    "Accent": "#d99a2b",
    "Hardware": "#15171b",
    "Detail": "#bcc2c8",
    "Copper": "#c9733a",
    "Red": "#c22a1c",
    "Gold": "#ecba34",
    "Ivory": "#ece3cc",
    "Foam": "#a8742f",
}
MESHES = {
    "Detail.HaloA": [("wheelA", ("Detail", "Gold", "Hardware", "Secondary"))],
    "Detail.HaloB": [("wheelB", ("Detail", "Gold", "Hardware", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail", "Foam"))],
    "Primary": [("*", ("Hardware", "Primary", "Copper", "Ivory"))],
    "Accent": [("*", ("Gold", "Accent", "Secondary", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8c60"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"bellows": ((-0.5, -11.622, 0.0), (0.0, -0.0, 0.0)), "dart6": ((3.5, -14.159, -0.048), (-4.701482778387332, 0, 0))}
# How far the farthest point is from the middle, along each axis.
OVER = (4.504, 15.024, 6.074)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The fire in the forge: white-yellow coals at the bottom, orange flames above them and deep red at the top.
    g = grain(points * (1, 1, 0.55), 1.1) * 0.6 + grain(points, 2.6) * 0.4
    heat = np.clip(0.5 - points[:, 2] / 4.6, 0, 1) * 0.55 + g * 0.75
    c = np.array((0.55, 0.08, 0.02)) * np.ones((len(points), 3))
    c = c + (np.array((1.1, 0.45, 0.05)) - c) * between(0.4, 0.62, heat)[:, None]
    c = c + (np.array((1.7, 1.2, 0.25)) - c) * between(0.62, 0.82, heat)[:, None]
    c = c + (np.array((1.8, 1.7, 1.1)) - c) * between(0.84, 0.98, heat)[:, None]
    base = c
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
    b = Remake("SiegeFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main

    def yv(y):
        return Vector((0, y, 0))

    def xv(x):
        return Vector((x, 0, 0))

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def tb(q, ch, x, z, prof, sides=28):
        q.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]], False)

    def xring(q, ch, c, r, th, n=48):
        pipe(q, ch, [c + Vector((0, math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r)) for i in range(n + 1)], th, 8, 1)

    R, YA, YB, XC = 3.55, -10.4, -1.9, 3.5
    b.spots["loop"] = [R, YA, YB, XC]
    lug(p, (-6, -6.0, 0), (-3.4, -6.0, 0), 2.9)
    spun(p, "Secondary", (-3.7, -6, 0), (-2.2, -6, 0), [(0, 2.4), (0.4, 3.1), (1, 3.1)], 40)
    boltring(p, (-2.2, -6, 0), Y, Z, 2.6, 12, 0.18)
    # ---- the forge: an iron firebox behind the chain, its mouth on the outer side
    p.slab(
        "Secondary",
        frame((-2.4, 0, 0), Y, Z),
        [(-11.2, -2.3), (-10.4, -2.9), (-1.8, -2.9), (-1.0, -2.3), (-1.0, 2.3), (-1.8, 2.9), (-10.4, 2.9), (-11.2, 2.3)],
        3.2,
        0.3,
    )
    fg = b.node("forge", (0, 0, 0), None, 0)
    fg.slab("Glow", frame((0.82, 0, 0), Y, Z), box(-10.0, -2.35, -2.2, 2.35, 0.7), 0.12, 0.02)
    for z, t in ((2.55, 0.75), (-2.55, 0.75)):
        p.slab("Primary", frame((0.8, 0, z), Y, Z), box(-10.9, -t / 2 - 0.05, -1.3, t / 2 + 0.05, 0.25), 1.05, 0.16)
        for i in range(9):
            p.rivet(face((1.86, -10.4 + i * 1.08, z), Y, Z, X), 0, 0, 0.3, 0.15)
    for y in (-10.55, -1.65):
        p.slab("Primary", frame((0.8, y, 0), Y, Z), box(-0.45, -2.3, 0.45, 2.3, 0.15), 1.05, 0.14)
        for z in (-1.6, -0.55, 0.55, 1.6):
            p.bolt(face((1.86, y, z), Y, Z, X), 0, 0, 0, 0.2, "Gold")
    for i in range(5):
        y = -8.9 + i * 1.45
        p.slab("Hardware", frame((1.0, y, 0), Y, Z), [(-0.11, -2.4), (0.11, -2.4), (0.16, 0), (0.11, 2.4), (-0.11, 2.4), (-0.16, 0)], 0.28, 0.05)
    p.slab("Hardware", frame((1.05, 0, 0), Y, Z), box(-10.2, -0.14, -2.0, 0.14, 0.02), 0.3, 0.04)
    # coals that lie in the mouth
    d_ = random.Random(5)
    for i in range(46):
        y = -9.8 + d_.random() * 7.4
        z = -2.1 + 1.1 * d_.random() ** 2
        p.turned(
            "Hardware", (0.9, y, z), (1.5 + d_.random() * 0.35, y + d_.uniform(-0.2, 0.2), z + d_.uniform(-0.2, 0.2)), [(0, 0.28), (0.5, 0.38), (1, 0.1)], 6
        )
    # the back of the firebox, on the mech side: iron straps, a clean-out door and pipes
    for y in (-9.8, -7.2, -4.6, -2.2):
        p.slab("Primary", face((-2.45, y, 0), Y, Z, (-1, 0, 0)), box(-0.32, -2.6, 0.32, 2.6, 0.12), 0.3, 0.08)
        for z in (-2.2, -1.1, 1.1, 2.2):
            p.rivet(face((-2.76, y, z), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.15)
    for s in (1, -1):
        pipe(p, "Copper", [(-2.6, -9.0, s * 1.7), (-3.0, -7.0, s * 2.1), (-3.0, -3.0, s * 2.1), (-2.4, -1.4, s * 1.6)], 0.26, 8, 5)
        for y in (-8.4, -5.9, -3.4):
            label(p, face((-2.45, y, s * 0.9), Y, Z, (-1, 0, 0)), 1.6, 1.0, "Accent", 2, int(y * -3))
    # roof and floor of the firebox: vents and copper flues to the barrels
    for s in (1, -1):
        for i in range(6):
            p.slab("Hardware", frame((-2.0, -9.4 + i * 0.8, s * 2.93), X, Y), box(0, 0, 2.4, 0.34, 0.1), 0.16 if s > 0 else 0.16, 0.04) if s > 0 else p.slab(
                "Hardware", frame((-2.0, -9.4 + i * 0.8, -3.09), X, Y), box(0, 0, 2.4, 0.34, 0.1), 0.16, 0.04
            )
        pipe(p, "Copper", [(-1.6, -3.6, s * 2.8), (-1.7, -2.4, s * 3.7), (-1.5, 0, s * 3.9), (-1.0, 2.0, s * 3.6)], 0.34, 10, 5)
        for y in (-2.9, -0.6):
            spun(p, "Accent", (-1.66, y, s * 3.5), (-1.62, y + 0.35, s * 3.6), [(0, 0.46), (1, 0.46)], 12)
    # ---- the two spoked chain wheels and their rail
    for name, y in (("wheelA", YA), ("wheelB", YB)):
        w = b.node(name, (2.75, y, 0), None, 0)
        O = Vector((0, 0, 0))
        for x in (-0.0,):
            w.turned("Secondary", (-0.28, 0, 0), (0.28, 0, 0), [(0, R - 0.5), (0, R - 0.2), (0.5, R - 0.1), (1, R - 0.2), (1, R - 0.5), (0, R - 0.5)], 48)
        for i in range(18):
            a = TAU * i / 18
            u = Vector((0, math.cos(a), math.sin(a)))
            t = Vector((0, -math.sin(a), math.cos(a)))
            w.slab("Detail", face(u * (R - 0.25) - xv(0.17), t, u, X), [(-0.3, 0), (0.3, 0), (0.14, 0.55), (-0.14, 0.55)], 0.34, 0.05)
        for i in range(6):
            a = TAU * i / 6
            u = Vector((0, math.cos(a), math.sin(a)))
            t = Vector((0, -math.sin(a), math.cos(a)))
            w.slab("Secondary", face(u * 0.5, t, u, X), [(-0.22, 0), (0.22, 0), (0.13, R - 0.9), (-0.13, R - 0.9)], 0.3, 0.06)
            w.rivet(face(u * (R - 0.36) + xv(0.3), t, u, X), 0, 0, 0.24, 0.12)
        spun(w, "Hardware", (-0.7, 0, 0), (0.6, 0, 0), [(0, 0.9), (0.2, 1.15), (0.8, 1.15), (1, 0.95)], 24)
        spun(w, "Gold", (0.55, 0, 0), (1.15, 0, 0), [(0, 0.72), (0.5, 0.62), (1, 0.4)], 8)
        boltring(w, (0.62, 0, 0), Y, Z, 0.9, 6, 0.13)
        spun(p, "Hardware", (0.6, y, 0), (2.4, y, 0), [(0, 0.75), (1, 0.65)], 20)
    # a hub cap on each axle, and a bronze crown over the mouth and under it, so the fire has a frame
    for y in (YA, YB):
        spun(p, "Detail", (3.9, y, 0), (4.35, y, 0), [(0, 0.5), (0.6, 0.45), (1, 0.2)], 8)
    for s_ in (1, -1):
        for i in range(6):
            y = -9.0 + i * 1.18
            p.turned("Gold", (1.3, y, s_ * 3.05), (1.3, y, s_ * 3.05 + s_ * 0.42), [(0, 0.3), (1, 0.12)], 6)
    # guides the darts run in: a lip above and below each straight run
    for s in (1, -1):
        p.slab("Secondary", frame((1.95, 0, s * (R + 0.25)), X, Y), box(0, -9.6, 0.7, -2.6, 0.1), 0.3, 0.07) if s > 0 else p.slab(
            "Secondary", frame((1.95, 0, -R - 0.55), X, Y), box(0, -9.6, 0.7, -2.6, 0.1), 0.3, 0.07
        )
        for y in (-8.9, -6.2, -3.4):
            p.slab("Hardware", face((1.6, y, s * (R - 0.4)), Y, Z, X), box(-0.3, -0.6, 0.3, 0.9, 0.1), 0.5, 0.08)
    # ---- one link and one dart; the game lays copies of them along the chain
    lk = b.node("link", (0, 0, 0), None, 0)
    for x in (-0.34, 0.34):
        lk.slab(
            "Hardware",
            frame((x - 0.08, 0, 0), Y, Z),
            [(-0.55, -0.14), (-0.38, -0.3), (0.38, -0.3), (0.55, -0.14), (0.55, 0.14), (0.38, 0.3), (-0.38, 0.3), (-0.55, 0.14)],
            0.16,
            0.03,
        )
    spun(lk, "Detail", (-0.55, 0.42, 0), (0.55, 0.42, 0), [(0, 0.13), (1, 0.13)], 8)
    spun(lk, "Detail", (-0.5, -0.42, 0), (0.5, -0.42, 0), [(0, 0.13), (1, 0.13)], 8)
    dt = b.node("dart", (0, 0, 0), None, 0)
    spun(dt, "Gold", (0, -0.9, 0), (0, 0.6, 0), [(0, 0.3), (0.08, 0.47), (0.14, 0.38), (0.2, 0.45), (0.9, 0.42), (1, 0.3)], 16)
    spun(dt, "Red", (0, 0.45, 0), (0, 0.72, 0), [(0, 0.48), (1, 0.48)], 16)
    spun(dt, "Hardware", (0, -2.2, 0), (0, -0.8, 0), [(0, 0.2), (1, 0.24)], 10)
    spun(dt, "Detail", (0, 0.7, 0), (0, 1.15, 0), [(0, 0.24), (1, 0.2)], 10)
    dt.turned("Detail", (0, 1.05, 0), (0, 2.75, 0), [(0, 0.26), (0.2, 0.62), (1, 0.02)], 4)
    for k in range(3):
        a = TAU * k / 3
        u = Vector((math.cos(a), 0, math.sin(a)))
        dt.slab(
            "Ivory" if k else "Red", face(u * 0.18 - yv(2.45), Y, u, u.cross(yv(1))), [(0, 0), (1.3, 0), (0.65, 0.72), (-0.15, 0.82), (0.2, 0.35)], 0.1, 0.02
        )
    spun(dt, "Hardware", (-0.75, -0.3, 0), (-0.2, -0.3, 0), [(0, 0.28), (1, 0.34)], 8)
    # ---- the two guns above and below: a breech with a flared mouth for the darts, a long barrel, spring and flash cone
    tips = []
    for s in (1, -1):
        z = s * 4.45
        prof = [(-0.2, -1.15), (3.6, -1.15), (4.4, -0.8), (4.4, 0.8), (3.6, 1.2), (0.6, 1.2), (-0.2, 0.8)]
        p.slab("Primary", frame((-1.3, 0, z), Y, Z), [(y, v * s) for y, v in prof][::s], 2.6, 0.28)
        p.slab("Secondary", frame((1.25, 0, z), Y, Z), box(0.4, -0.7, 3.3, 0.7, 0.25), 0.3, 0.08)
        for y in (0.75, 2.95):
            for dz in (-0.45, 0.45):
                p.rivet(face((1.55, y, z + dz), Y, Z, X), 0, 0, 0, 0.14)
        # feed throat that the darts enter
        tb(p, "Accent", XC * 0 + 0, z, [(-1.2, 0.9), (-1.2, 1.15), (-0.2, 0.9), (-0.2, 0.7)])
        p.slab("Secondary", frame((1.0, 0, s * 3.3), Y, Z), [(-1.3, -0.2), (1.8, -0.2), (1.8, 0.2), (0.2, 0.2)][::1], 1.4, 0.08)
        tb(p, "Hardware", 0, z, [(4.3, 0.5), (4.3, 1.15), (4.9, 1.2), (5.2, 0.95), (5.2, 0.5)])
        tb(p, "Hardware", 0, z, [(5.1, 0.25), (5.1, 0.55), (13.0, 0.42), (13.0, 0.25)])
        spring(p, (0, 5.3, z), (0, 8.9, z), 0.8, 8, 0.15, "Gold", None)
        for y in (8.9,):
            tb(p, "Primary", 0, z, [(y, 0.45), (y, 0.98), (y + 0.1, 1.06), (y + 0.55, 1.06), (y + 0.65, 0.96), (y + 0.65, 0.45)])
            boltring(p, (0, y + 0.66, z), X, Z, 0.76, 6, 0.1, 0, "Detail")
        for y in (10.2, 10.75, 11.3):
            tb(p, "Accent", 0, z, [(y, 0.4), (y, 0.68), (y + 0.07, 0.74), (y + 0.25, 0.74), (y + 0.25, 0.4)])
        for dx in (0.78, -0.78):
            pipe(p, "Detail", [(dx, 5.0, z), (dx, 9.2, z)], 0.13, 8, 1)
        # flash cone: eight open slots make it a siege funnel
        tb(p, "Secondary", 0, z, [(12.5, 0.4), (12.5, 0.72), (13.0, 0.76), (13.0, 0.4)])
        tb(p, "Hardware", 0, z, [(12.9, 0.45), (12.9, 0.66), (14.7, 1.4), (15.0, 1.4), (15.0, 1.18), (13.2, 0.36)])
        tb(p, "Accent", 0, z, [(14.45, 1.3), (14.45, 1.52), (14.75, 1.62), (15.02, 1.5), (15.02, 1.38)])
        for i in range(6):
            a = TAU * i / 6
            u = Vector((math.cos(a), 0, math.sin(a)))
            pipe(p, "Detail", [Vector((0, 13.0, z)) + u * 0.75, Vector((0, 14.55, z)) + u * 1.42], 0.12, 6, 1)
        tips.append([0, 15.0, z])
    # ---- the torsion bundle between the guns, as on the old bolt throwers: twisted cords between two bronze washers
    for x in (0.55, -1.35):
        for dx, dy in ((0, 0),):
            coil(p, "Foam", (x, 2.4, -2.75), (x, 2.4, 2.75), 0.55, 5.5, 0.22, 6, 14, 0)
            coil(p, "Foam", (x, 2.4, -2.75), (x, 2.4, 2.75), 0.55, 5.5, 0.22, 6, 14, math.pi)
        for s in (1, -1):
            spun(p, "Accent", (x, 2.4, s * 2.55), (x, 2.4, s * 3.0), [(0, 0.9), (0.3, 1.05), (1, 0.95)], 20)
            p.slab("Hardware", frame((x - 1.0, 2.4, s * 3.08), X, Y), box(0, -0.22, 2.0, 0.22, 0.08), 0.28, 0.06)
    for y in (0.9, 3.9):
        for s in (1, -1):
            p.slab("Primary", frame((-2.0, y, s * 2.95 - 0.2), X, Y), box(0, -0.3, 3.6, 0.3, 0.12), 0.4, 0.08)
        p.slab("Hardware", frame((-0.55, y, 0), X, Z), box(-0.18, -2.9, 0.18, 2.9, 0.06), 0.2, 0.04)
    p.slab("Hardware", frame((-2.3, 2.4, 0), Y, Z), box(-3.6, -0.9, 0.9, 0.9, 0.3), 0.8, 0.15)
    for y in (0.2, 1.5, 2.8):
        p.slab("Primary", face((-2.35, y, 0), Y, Z, (-1, 0, 0)), box(-0.4, -1.15, 0.4, 1.15, 0.15), 0.22, 0.06)
        [p.bolt(face((-2.58, y, z), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.17, "Gold") for z in (-0.75, 0.75)]
    # the nose between the guns: a bronze guide with a spare bolt head
    spun(p, "Secondary", (-0.4, 4.0, 0), (-0.4, 5.6, 0), [(0, 1.1), (0.5, 0.9), (1, 0.6)], 20)
    p.turned("Detail", (-0.4, 5.5, 0), (-0.4, 8.2, 0), [(0, 0.45), (0.3, 0.8), (1, 0.03)], 4)
    spun(p, "Gold", (-0.4, 5.45, 0), (-0.4, 5.75, 0), [(0, 0.68), (1, 0.68)], 20)
    # ---- the bellows at the back: it breathes into the forge
    spun(p, "Hardware", yv(-12.1), yv(-11.1), [(0, 1.0), (1, 1.4)], 24)
    p.slab("Secondary", frame((-0.5, -12.0, 0), X, Z), box(-2.1, -2.5, 2.1, 2.5, 0.8), 0.45, 0.12)
    bl = b.node("bellows", (-0.5, -12.2, 0), None, 0)
    for i in range(5):
        y = -0.1 - i * 0.5
        bl.slab("Red", frame((0, y, 0), X, Z), box(-2.0, -2.4, 2.0, 2.4, 0.9), 0.24, 0.1)
        bl.slab("Hardware", frame((0, y - 0.24, 0), X, Z), box(-1.6, -1.95, 1.6, 1.95, 0.7), 0.28, 0.05)
    bl.slab("Accent", frame((0, -2.55, 0), X, Z), box(-2.15, -2.55, 2.15, 2.55, 0.9), 0.4, 0.12)
    for x in (-1.5, 1.5):
        for z in (-1.8, 1.8):
            bl.bolt(face((x, -2.96, z), X, Z, (0, -1, 0)), 0, 0, 0, 0.22, "Gold")
    pipe(bl, "Gold", [(1.0, -2.9, -1.0), (1.0, -3.2, -0.8), (1.0, -3.2, 0.8), (1.0, -2.9, 1.0)], 0.18, 8, 1)
    # drive gear and crank on the rear wheel's axle, gauge and plates
    for s in (1, -1):
        pipe(p, "Hardware", [(1.6, -11.3, s * 2.4), (2.0, -12.6, s * 2.9), (0.5, -13.6, s * 2.7)], 0.2, 8, 4)
        stripes(p, face((1.9, -3.2, s * 2.55), Y, Z, X), 1.6, 0.5, 4)
    label(p, face((-0.6, -6.0, 2.95), X, Y, Z), 2.0, 1.4, "Gold", 3, 3)
    label(p, face((-0.6, -6.0, -2.95), X, Y, (0, 0, -1)), 2.0, 1.4, "Gold", 3, 4)
    gauge(p, face((1.9, -12.0, 0), Y, Z, X) if False else face((-0.5, -9.2, 3.1), Y, X, Z), 0.75, "Accent")
    b.spots["tips"] = tips
    b.shine = dict(
        Primary=(0.35, 0.4),
        Secondary=(0.7, 0.42),
        Accent=(0.9, 0.3),
        Detail=(0.92, 0.24),
        Gold=(0.92, 0.26),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.45),
        Foam=(0.05, 0.8),
        Hardware=(0.6, 0.45),
        Ivory=(0.05, 0.55),
    )
    chips(p, 40, 3, "Primary", 0.8)

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)

    # The browser lays copies of the one link and the one dart along the chain. The game needs them in the model.
    def along(s, out):
        low, high, round_ = -10.4, -1.9, 3.55
        run, s = high - low, s % (2 * (high - low) + 2 * math.pi * round_)
        if s < run:
            return low + s, round_ + out, 0.0
        s -= run
        if s < math.pi * round_:
            a = s / round_
            return high + (round_ + out) * math.sin(a), (round_ + out) * math.cos(a), -a
        s -= math.pi * round_
        if s < run:
            return high - s, -round_ - out, -math.pi
        a = (s - run) / round_
        return low - (round_ + out) * math.sin(a), -(round_ + out) * math.cos(a), -math.pi - a

    for name, count, out in (("link", 35, 0.0), ("dart", 7, 0.82)):
        _, q, _, _ = next(n for n in b.nodes if n[0] == name)
        b.nodes = [n for n in b.nodes if n[0] != name]
        for i in range(count):
            y, z, a = along(i * (17 + 7.1 * math.pi) / count, out)
            made = b.node(("chain" if name == "link" else name) + str(i), (3.5, y, z), (a, 0, 0), q.bevel)
            for color, mesh in q.mesh.items():
                made.mesh[color] = mesh.copy()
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
