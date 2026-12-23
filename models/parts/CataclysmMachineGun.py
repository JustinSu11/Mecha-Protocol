"""Firestorm: a fire whirl in a twisted open cage spins four barrels. Refs: fire whirl demonstrators (a rotating open cylinder), M61 Vulcan (barrel clamps, drum feed)

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Cataclysm"
PAINTS = {
    "Primary": "#9c1244",
    "Secondary": "#f0dcc0",
    "Accent": "#f0a020",
    "Hardware": "#161318",
    "Detail": "#b9b4bc",
    "Copper": "#d8854a",
    "Gold": "#eeb830",
    "Ivory": "#e9e0d0",
    "Red": "#d0246a",
}
MESHES = {
    "Detail.HaloA": [("spin", ("Copper", "Detail", "Gold", "Hardware", "Primary"))],
    "Glow.HaloB": [("whirl", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail", "Copper", "Red"))],
    "Hardware": [("*", ("Gold",))],
    "Primary": [("*", ("Primary", "Hardware", "Secondary", "Accent"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ada681"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "fin1": ((0.0, -0.298, -0.977), (-0.0, -1.5708, 0.0)),
    "fin2": ((0.977, 0.077, 0.0), (-0.0, -3.1416, -0.0)),
    "fin3": ((0.0, 0.278, 0.977), (-0.0, 1.5708, 0.0)),
    "fin0": ((-0.977, 0.0, 0.0), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (4.522, 14.204, 4.475)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The fire is yellow-white at its heart and at the bowl, then orange, and pink at its edges.
    out = between(0.9, 3.0, np.hypot(points[:, 0], points[:, 2]) - 0.12 * points[:, 1] + 1.2 * grain(points, 0.8))
    way = np.clip(0.4 * between(-4.5, 4.5, points[:, 1]) + 0.85 * out, 0, 1)
    base = np.stack([np.interp(way, (0, 0.5, 1), c) for c in ((1, 0.95, 0.85), (1, 0.3, 0.2), (0.75, 0.1, 0.85))], 1)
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
    b = Remake("CataclysmMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def ring_(q, ch, y0, y1, r0, r1, c=0.12, sides=48):
        hoop(q, ch, y0, y1, r0, r1, c, sides)

    def out_(o, e, t, ahead=(0, 1, 0)):
        return face(o, t, ahead, e)

    def cartridge(q, c, L=2.4, r=0.36, tip="Red"):
        c = Vector(c)
        spun(q, "Gold", c + yv(-L / 2), c + yv(L * 0.16), [(0, r * 0.9), (0.06, r), (0.09, r * 0.78), (0.13, r), (0.9, r), (1, r * 0.72)], 14)
        spun(q, tip, c + yv(L * 0.16), c + yv(L / 2), [(0, r * 0.74), (0.35, r * 0.68), (0.75, r * 0.38), (1, 0.05)], 14)

    lug(p, (-4, -7.4, 0), (-2.3, -7.4, 0), 2.0)
    spun(p, "Gold", (-2.6, -7.4, 0), (-1.9, -7.4, 0), [(0, 1.55), (1, 1.75)], 32)
    # ---- rear: the air intake that feeds the whirl, a finned turbine mouth
    ring_(p, "Primary", -14.0, -13.0, 1.5, 2.5, 0.28)
    ring_(p, "Gold", -14.15, -13.85, 1.55, 2.0, 0.08)
    spun(p, "Hardware", yv(-13.3), yv(-12.0), [(0, 1.3), (1, 1.6)], 32)
    spun(p, "Gold", yv(-14.2), yv(-13.3), [(0, 0.12), (0.35, 0.5), (1, 0.72)], 24)
    for i in range(12):
        e, t = E2(TAU * i / 12)
        p.bent("Detail", [e * 0.6 + yv(-13.55), e * 1.55 + yv(-13.5) + t * 0.1], [0.34, 0.5], 0.09, [t + Vector((0, 0.5, 0)), t + Vector((0, 0.5, 0))], 0.02)
    for i in range(8):
        e, t = E2(TAU * (i + 0.5) / 8)
        p.bolt(frame(e * 2.05 + yv(-13.0), Z, X), 0, 0, 0, 0.17)
    # ---- the round wheel: fourteen rounds lie around the spine between two notched discs
    spun(p, "Hardware", yv(-12.4), yv(-6.6), [(0, 1.5), (1, 1.5)], 24)
    m = b.node("mag", (0, 0, 0), None, 0.04)
    for i in range(11):
        e, t = E2(TAU * i / 11)
        cartridge(m, e * 2.3 + yv(-10.2), 3.0, 0.44, "Red")
        e2, t2 = E2(TAU * (i + 0.5) / 11)
        m.slab("Gold", out_(e2 * 1.95 + yv(-10.55), e2, t2), box(-0.13, -0.8, 0.13, 0.8, 0.05), 0.45, 0.04)
    for y in (-11.75, -9.75):
        ring_(m, "Primary", y, y + 0.5, 1.4, 2.5, 0.12)
        ring_(m, "Gold", y + 0.14, y + 0.36, 2.4, 2.62, 0.06)
        for i in range(7):
            e, t = E2(TAU * i / 7)
            m.bolt(frame(e * 1.75 + yv(y + 0.5 if y > -10 else y), Z, X) if y > -10 else frame(e * 1.75 + yv(y), X, Z), 0, 0, 0, 0.2)
    # the cradle that holds the wheel: two armored bridges above and below, one bar on the mount side
    for a in (math.pi / 2, -math.pi / 2, math.pi):
        e, t = E2(a)
        L = [e * 2.1 + yv(-13.0), e * 3.05 + yv(-11.8), e * 3.05 + yv(-8.6), e * 2.4 + yv(-6.4)]
        shell(p, "Primary", L, [(0.6, 0.4), (0.85, 0.55), (0.85, 0.55), (0.8, 0.5)], e, 0, 1, t, SQUARE)
        shell(p, "Secondary", [c + e * 0.42 for c in L[1:3]], [(0.4, 0.22), (0.4, 0.22)], e, 0, 1, t, KEEL)
        for y in (-11.5, -8.9):
            p.bolt(out_(e * 3.55 + yv(y), e, t), 0, 0, 0, 0.2)
        for s in (-1, 1):
            p.piston(e * 2.75 + t * s * 0.9 + yv(-12.2), e * 2.85 + t * s * 0.9 + yv(-7.6), 0.18)
    # ---- burner bowl: where the whirl starts
    tube(p, "Hardware", [(-7.0, 1.4), (-7.0, 2.4), (-6.3, 2.5), (-5.6, 1.9), (-5.9, 1.4)], 48)
    tube(p, "Primary", [(-7.2, 2.0), (-7.2, 2.7), (-6.8, 2.95), (-6.0, 2.95), (-5.4, 2.5), (-6.2, 2.3)], 48)
    ring_(p, "Gold", -5.7, -5.35, 2.35, 2.75, 0.1)
    ring_(p, "Gold", -7.35, -7.0, 2.4, 2.9, 0.1)
    for i in range(16):
        e, t = E2(TAU * i / 16)
        p.slab("Secondary", out_(e * 2.85 + yv(-6.4), e, t), box(-0.22, -0.42, 0.22, 0.42, 0.1), 0.2, 0.05)
        p.rivet(out_(e * 3.07 + yv(-6.4), e, t), 0, 0, 0, 0.1)
    for i in range(8):
        e, t = E2(TAU * (i + 0.5) / 8)
        spun(p, "Copper", e * 1.7 + yv(-6.1), e * 1.5 + yv(-5.2), [(0, 0.3), (0.6, 0.24), (0.7, 0.32), (1, 0.2)], 12)
    p_ = b.node("pilot", (0, 0, 0), None, 0)
    tube(p_, "Glow", [(-5.75, 1.0), (-5.75, 1.9), (-5.55, 1.9), (-5.55, 1.0)], 48)
    for z in (1, -1):
        braid(p, [(2.0, -12.6, z * 1.2), (3.3, -11.0, z * 1.6), (3.4, -8.4, z * 1.9), (2.4, -6.8, z * 1.5)], 0.24, "Gold", "Copper")

    # ---- the cage: six twisted ribs that open towards the front
    def Rc(y):
        u = (y + 5.8) / 11.4
        return 1.75 + 2.4 * u**1.6

    for i in range(6):
        pts, wide, inner = [], [], []
        for k in range(17):
            y = -5.8 + 11.4 * k / 16
            a = TAU * i / 6 + 2.0 * k / 16
            e, t = E2(a)
            pts.append(e * Rc(y) + yv(y))
            wide.append(t)
            inner.append(e * (Rc(y) - 0.3) + yv(y))
        p.bent("Primary", pts, [0.55 + 0.45 * k / 16 for k in range(17)], 0.34, wide, 0.09)
        p.bent("Gold", inner, [0.2 + 0.12 * k / 16 for k in range(17)], 0.2, wide, 0.05)
        for k in (2, 5, 8, 11, 14):
            c = pts[k]
            e = Vector((c.x, 0, c.z)).normalized()
            p.bolt(out_(c + e * 0.15, e, wide[k]), 0, 0, 0, 0.16)
        for k in (7, 13):
            c = pts[k]
            e = Vector((c.x, 0, c.z)).normalized()
            p.slab("Secondary", out_(c + e * 0.12, e, wide[k]), box(-0.4, -0.45, 0.4, 0.45, 0.16), 0.28, 0.07)
    for y in (-1.8, 2.0):
        R = Rc(y) - 0.36
        ring_(p, "Hardware", y - 0.12, y + 0.12, R - 0.2, R, 0.05, 56)
        ring_(p, "Gold", y - 0.05, y + 0.05, R - 0.05, R + 0.06, 0.02, 56)
    # ---- front collar: a gold lip on the cage, then spokes down to the barrel bearing
    ring_(p, "Primary", 5.3, 6.3, 3.5, 4.35, 0.2)
    ring_(p, "Gold", 6.15, 6.5, 3.55, 4.15, 0.1)
    ring_(p, "Gold", 5.1, 5.4, 3.65, 4.45, 0.1)
    for i in range(18):
        e, t = E2(TAU * i / 18)
        p.bolt(out_(e * 4.35 + yv(5.8), e, t), 0, 0, 0, 0.16)
    for i in range(6):
        e, t = E2(TAU * i / 6 + 2.0)
        p.bent("Detail", [e * 3.65 + yv(5.9), e * 2.9 + yv(6.6) + t * 0.35, e * 1.9 + yv(7.0) + t * 0.2], [0.75, 0.5, 0.45], 0.22, [t, t, t], 0.06)
        p.bent("Gold", [e * 3.7 + yv(6.45), e * 3.0 + yv(6.95) + t * 0.35, e * 2.1 + yv(7.3) + t * 0.2], [0.18, 0.14, 0.12], 0.2, [t, t, t], 0.04)
    ring_(p, "Primary", 6.6, 7.6, 1.85, 2.4, 0.2)
    ring_(p, "Gold", 7.45, 7.75, 1.85, 2.25, 0.08)
    for i in range(8):
        e, t = E2(TAU * (i + 0.5) / 8)
        p.bolt(frame(e * 2.1 + yv(7.75), Z, X), 0, 0, 0, 0.15)
    # ---- four barrels spin around the axis, through the fire
    q = b.node("spin", (0, 0, 0), None, 0.03)
    for i in range(4):
        e, t = E2(TAU * i / 4)
        c = e * 1.35
        spun(q, "Hardware", c + yv(-6.4), c + yv(13.4), [(0, 0.42), (0.35, 0.42), (0.36, 0.34), (1, 0.33)], 16)
        for y in (-3.4, -0.4, 2.6):
            ring_(q, "Detail", -0.14, 0.14, 0.3, 0.5, 0.05, 16) if False else spun(
                q, "Detail", c + yv(y), c + yv(y + 0.35), [(0, 0.34), (0.25, 0.48), (0.75, 0.48), (1, 0.34)], 16
            )
        for k in range(6):
            spun(q, "Copper", c + yv(9.0 + k * 0.32), c + yv(9.2 + k * 0.32), [(0, 0.34), (0.3, 0.52), (0.7, 0.52), (1, 0.34)], 16)
        spun(q, "Gold", c + yv(12.7), c + yv(14.0), [(0, 0.36), (0.12, 0.5), (0.35, 0.42), (0.55, 0.52), (0.75, 0.46), (0.95, 0.62), (1, 0.4)], 16)
        spun(q, "Hardware", c + yv(13.99), c + yv(14.03), [(0, 0.28), (1, 0.28)], 16)
    for y in (-6.3, 8.2, 11.2):
        tube(q, "Hardware", [(y, 0.5), (y, 1.5), (y + 0.5, 1.5), (y + 0.5, 0.5)], 36)
        for i in range(4):
            e, t = E2(TAU * i / 4)
            spun(q, "Primary", e * 1.35 + yv(y - 0.1), e * 1.35 + yv(y + 0.6), [(0, 0.5), (0.2, 0.66), (0.8, 0.66), (1, 0.5)], 20)
            e2, t2 = E2(TAU * (i + 0.5) / 4)
            spun(q, "Gold", e2 * 0.9 + yv(y - 0.05), e2 * 0.9 + yv(y + 0.65), [(0, 0.3), (0.3, 0.42), (0.7, 0.42), (1, 0.3)], 14)
            q.bolt(frame(e2 * 0.9 + yv(y + 0.65), Z, X), 0, 0, 0, 0.17)
    spun(q, "Detail", yv(8.2), yv(12.4), [(0, 0.5), (0.8, 0.4), (1, 0.2)], 16)
    coil(q, "Gold", (0, 9.0, 0), (0, 11.0, 0), 0.6, 6, 0.09, 6, 14)
    # ---- cooling fins that have come loose and circle the cage: four swept blades that follow the twist
    for i in range(4):
        f = b.node(f"fin{i}", (0, 0, 0), None, 0.03)
        y0 = -0.6 + 1.6 * (i % 2)
        R = 4.7
        at = lambda u, v, dr=0: Vector((math.cos(u) * (R + dr), y0 + v + u * 3.0, math.sin(u) * (R + dr)))
        n = 14
        half = lambda j: 0.12 + 1.05 * math.sin(math.pi * min(1, (j / n) * 1.25 + 0.06) * 0.9) * (1 - (j / n) ** 3)
        U = [-0.55 + 1.1 * j / n for j in range(n + 1)]
        V_ = [1.6 * (j / n - 0.5) ** 2 - 0.3 for j in range(n + 1)]
        f.bent("Primary", [at(u, v) for u, v in zip(U, V_)], [2 * half(j) for j in range(n + 1)], 0.24, [Vector((0, 1, 0))] * (n + 1), 0.07)
        pipe(f, "Gold", [at(u, v + half(j), 0.02) for j, (u, v) in enumerate(zip(U, V_))], 0.16, 8, 2)
        # cooling slots, slanted like gills
        for j in range(2, 11, 2):
            u, v = U[j], V_[j]
            h = half(j) * 0.62
            f.bent("Hardware", [at(u - 0.035, v - h, 0.13), at(u + 0.045, v + h, 0.13)], [0.2, 0.2], 0.09, [Vector((-math.sin(u), 0, math.cos(u)))] * 2, 0.02)
            f.bent("Gold", [at(u - 0.002, v - h, 0.15), at(u + 0.078, v + h, 0.15)], [0.09, 0.09], 0.1, [Vector((-math.sin(u), 0, math.cos(u)))] * 2, 0.02)
        for j in (1, 7, 12):
            f.bolt(face(at(U[j], V_[j], 0.14), (-math.sin(U[j]), 0, math.cos(U[j])), (0, 1, 0), (math.cos(U[j]), 0, math.sin(U[j]))), 0, 0, 0, 0.13)
        f.ball("Gold", at(U[0], V_[0]), 0.34, 12)
    chips(p, 20, 3, "Primary", 0.6)
    b.shine = dict(
        Primary=(0.4, 0.38),
        Secondary=(0.2, 0.45),
        Accent=(0.8, 0.3),
        Detail=(0.9, 0.26),
        Copper=(0.95, 0.24),
        Gold=(0.9, 0.28),
        Ivory=(0.05, 0.3),
        Red=(0.3, 0.35),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Thin tongues of flame that twist up through the cage. The body of the fire is soft light in the scene of the game.
    w, dice = b.node("whirl", (0, 0, 0), None, 0), random.Random(5)
    for i in range(11):
        start, long = dice.uniform(-5.4, -1.0), dice.uniform(3.5, 6.0)
        way = []
        for k in range(13):
            y = min(5.4, start + long * k / 12)
            a = TAU * i / 11 + 0.42 * y + 0.3 * math.sin(1.7 * y + i)
            way.append(across(a)[0] * max(0.5, (0.35 + 0.06 * (i % 6)) * Rc(y) + 0.35 * math.sin(2.3 * y + 2 * i)) + yv(y))
        pipe(w, "Glow", way, lambda t: 0.02 + 0.24 * math.sin(math.pi * t**0.7) ** 1.5, 5, 2)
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
