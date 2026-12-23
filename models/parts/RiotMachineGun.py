"""Riot machine gun "Crowd Control": a big clear drum of pepper balls behind four thin barrels, driven by two air bottles. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Riot"
PAINTS = {
    "Primary": "#1b46b8",
    "Secondary": "#e4e8ec",
    "Accent": "#ffc414",
    "Hardware": "#14161b",
    "Detail": "#b9c0c8",
    "Copper": "#d98a3c",
    "Red": "#d0262a",
    "Gold": "#f2b81c",
    "Ivory": "#e8e4d4",
    "Foam": "#ff3f98",
}
MESHES = {
    "Accent.HaloA": [("balls*", ("Foam", "Gold"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Hardware", "Detail"))],
    "Secondary": [("*", ("Secondary",))],
    "Primary": [("*", ("Primary", "Foam", "Red", "Gold", "Copper", "Ivory"))],
    "Accent": [("*", ("Accent",))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad4c78"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.159, 14.054, 4.154)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("glass", "chute")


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
    _curve = curve
    b = Remake("RiotMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main
    rr = random.Random(5)

    def fy(y):
        return frame((0, y, 0), Z, X)

    def fr(a, r, y):  # a plane on the outside at angle a: local x goes around, local y forward
        e, t = E2(a)
        return face(e * r + yv(y), t, yv(1), e)

    def plate(q, ch, y0, y1, r, a, w, th=0.22, c=0.14):
        q.slab(ch, fr(a, r, (y0 + y1) / 2), box(-w / 2, -(y1 - y0) / 2, w / 2, (y1 - y0) / 2, c), th, 0.05)

    # ---- the drum: two armored caps, four rails, a hoop in the middle, and an auger inside
    for y0, y1, s in ((-11.9, -10.6, 1), (-4.0, -2.7, -1)):
        spun(p, "Primary", yv(y0), yv(y1), [(0, 3.45), (0.14, 3.75), (0.86, 3.75), (1, 3.45)], 48)
        hoop(p, "Secondary", y0 + 0.42, y0 + 0.88, 3.6, 3.86, 0.1)
        spun(p, "Hardware", yv(y1 if s > 0 else y0 - 0.28), yv(y1 + 0.28 if s > 0 else y0), [(0, 3.62), (1, 3.62)], 48)
        for i in range(16):
            e, t = E2(TAU * (i + 0.5) / 16)
            spun(
                p,
                "Detail",
                e * 3.3 + yv(y0 - 0.06 if s > 0 else y1 + 0.06),
                e * 3.3 + yv(y0 - 0.28 if s > 0 else y1 + 0.28),
                [(0, 0.2), (0.7, 0.2), (1, 0.12)],
                6,
            )
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        e, t = E2(a)
        p.horn("Detail", [e * 3.55 + yv(-10.8), e * 3.55 + yv(-3.8)], [0.2, 0.2], 10)
        for y in (-10.3, -7.45, -4.55):
            plate(p, "Hardware", y - 0.3, y + 0.3, 3.45, a, 1.0, 0.42)
        for y in (-10.3, -7.45, -4.55):
            p.bolt(fr(a, 3.87, y), 0, 0, 0, 0.17)
    hoop(p, "Hardware", -7.6, -7.3, 3.45, 3.68, 0.06)
    q = b.node("auger", (0, 0, 0))
    spun(q, "Detail", yv(-10.8), yv(-3.9), [(0, 0.4), (1, 0.4)], 16)
    pipe(q, "Accent", [Vector((math.cos(i * 0.55) * 0.85, -10.6 + i * 0.11, math.sin(i * 0.55) * 0.85)) for i in range(62)], 0.16, 6, 1)

    # the balls: three loose bunches that turn against each other
    def ball(q, c, r=0.56):
        q.turned(
            "Foam" if r > 0.58 else "Gold",
            c - Vector((0, r, 0)),
            c + Vector((0, r, 0)),
            [(0, r * 0.06), (0.07, r * 0.5), (0.2, r * 0.8), (0.35, r * 0.95), (0.5, r), (0.65, r * 0.95), (0.8, r * 0.8), (0.93, r * 0.5), (1, r * 0.06)],
            14,
        )

    k = 0
    for j, (y0, y1) in enumerate(((-10.1, -7.9), (-6.95, -4.7))):
        for i, (rad, n) in enumerate(((2.7, 12), (1.65, 6))):
            q = b.node(f"balls{j}{i}", (0, 0, 0), None, 0)
            for row in range(2):
                for m in range(n):
                    a = TAU * (m + 0.5 * row) / n + j + rr.uniform(-0.07, 0.07)
                    e, t = E2(a)
                    ball(q, e * (rad + rr.uniform(-0.1, 0.14)) + yv(y0 + (y1 - y0) * (row * 0.8 + 0.1) + rr.uniform(-0.18, 0.18)), 0.6 if i == 0 else 0.55)
    g = b.node("glass", (0, 0, 0), None, 0)
    tube(g, "Glow", [(-10.7, 3.42), (-10.7, 3.47), (-3.9, 3.47), (-3.9, 3.42)], 48)
    # the back cap: a geared motor with vanes, a filling hatch and a hand wheel
    spun(p, "Hardware", yv(-13.0), yv(-11.9), [(0, 2.2), (0.2, 2.7), (1, 2.9)], 40)
    for i in range(18):
        e, t = E2(TAU * i / 18)
        plate(p, "Detail" if i % 2 else "Hardware", -12.9, -12.0, 2.5, TAU * i / 18, 0.34, 0.5)
    spun(p, "Accent", yv(-13.55), yv(-12.9), [(0, 1.5), (0.3, 1.8), (1, 1.8)], 32)
    spun(p, "Hardware", yv(-14.0), yv(-13.5), [(0, 0.55), (0.2, 0.85), (1, 0.85)], 16)
    boltring(p, yv(-13.55), Z, X, 1.3, 8, 0.15)
    for i in range(3):
        e, t = E2(TAU * i / 3)
        p.horn("Red", [yv(-13.85), e * 1.45 + yv(-13.85)], [0.16, 0.13], 8)
        spun(p, "Red", e * 1.45 + yv(-14.05), e * 1.45 + yv(-13.65), [(0, 0.2), (0.5, 0.3), (1, 0.2)], 10)
    # ---- the receiver: a waist of black steel with white armor cheeks
    spun(p, "Hardware", yv(-2.7), yv(4.0), [(0, 2.3), (0.08, 2.0), (0.92, 2.0), (1, 2.3)], 32)
    p.slab("Hardware", fy(-2.2), box(-2.35, -1.85, 2.35, 1.85, 0.7), 5.8, 0.2)
    for z in (1, -1):  # the deck plates, the same above and below: blue with a white lid, louvers and a hazard bar
        p.slab("Primary", frame((0, -2.0, z * 2.4 - 0.14), X, Y), box(-1.5, 0, 1.5, 5.4, 0.45), 0.34, 0.1)
        p.slab("Secondary", frame((0, -1.4, z * 2.56 - 0.1), X, Y), box(-1.05, 0, 1.05, 2.3, 0.3), 0.24, 0.06)
        for i in range(4):
            p.slab("Hardware", frame((0, -1.1 + i * 0.48, z * 2.72 - 0.06), X, Y), box(-0.72, 0, 0.72, 0.2, 0.05), 0.12, 0.02)
        stripes(p, face((0, 2.2, z * 2.62), X, Y, (0, 0, z)), 2.2, 1.0, 5, "Accent", "Hardware")
        for x in (-1.2, 1.2):
            for y in (-1.6, 1.25, 3.0):
                p.bolt(face((x, y, z * 2.62), X, Y, (0, 0, z)), 0, 0, 0, 0.14)
    for y in (-1.55, 2.55):  # armor on the mech side, around the bearing
        p.slab("Secondary", frame((-2.15, y, 0), (0, -1, 0), Z), box(-0.55, -1.7, 0.55, 1.7, 0.25), 0.26, 0.08)
        for z in (-1.25, 1.25):
            p.bolt(face((-2.42, y, z), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.16)
    s = frame((2.3, 0.7, 0), Y, Z)
    p.slab("Secondary", s, box(-2.7, -1.45, 2.7, 1.45, 0.5), 0.36, 0.12)
    p.slab("Primary", s @ Matrix.Translation((-0.9, 0, 0.3)), box(-1.5, -1.15, 1.2, 1.15, 0.3), 0.24, 0.06)
    p.slab("Accent", s @ Matrix.Translation((1.75, 0, 0.3)), box(-0.7, -1.2, 0.7, 1.2, 0.2), 0.14, 0.03)
    for i in range(5):
        p.slab("Hardware", s @ Matrix.Translation((1.75, -0.84 + 0.42 * i, 0.42)), box(-0.5, -0.11, 0.5, 0.11, 0.05), 0.1, 0.02)
    gauge(p, face((2.9, -1.0, 0.1), Y, Z, X), 0.72, "Accent", "Ivory", 1.9)
    label(p, face((2.86, 0.35, -0.55), Y, Z, X), 0.9, 0.8, "Accent", 3, 2)
    for z in (1, -1):  # a rail on the outer side above and below the dial plate
        p.slab("Primary", frame((1.82, 0.7, z * 1.92), Y, Z), box(-2.7, -0.34, 2.7, 0.34, 0.2), 0.3, 0.08)
        for y in (-1.5, -0.2, 1.1, 2.4):
            p.slab("Secondary", frame((2.08, y, z * 1.92), Y, Z), box(-0.4, -0.13, 0.4, 0.13, 0.05), 0.14, 0.03)
        for y in (-2.1, 3.5):
            p.bolt(face((2.12, y, z * 1.92), Y, Z, X), 0, 0, 0, 0.15)
    for y in (-2.45, 3.75):
        p.slab("Accent", fy(y - 0.2), box(-2.55, -2.05, 2.55, 2.05, 0.8), 0.4, 0.1)
    lug(p, (-4, 0.4, 0), (-2.0, 0.4, 0), 2.1)
    p.slab("Primary", frame((-2.45, 0.4, 0), Y, Z), box(-2.4, -1.5, 2.4, 1.5, 0.6), 0.5, 0.15)
    # the feed: a clear chute from the front cap of the drum into the breech, with balls on their way
    path = [Vector((2.55, -3.6, -1.6)), Vector((3.25, -2.4, -1.75)), Vector((3.4, -0.4, -1.75)), Vector((3.3, 1.5, -1.6)), Vector((2.3, 2.9, -1.1))]
    gp = b.node("chute", (0, 0, 0), None, 0)
    P = pipe(gp, "Glow", path, 0.55, 14, 5)
    f = b.node("feed", (0, 0, 0), None, 0)
    C_ = _curve(path, 8)
    long = [0.0]
    for u, v in zip(C_, C_[1:]):
        long.append(long[-1] + (v - u).length)

    def spot(s):
        i = max(j for j in range(len(C_) - 1) if long[j] <= s)
        return C_[i].lerp(C_[i + 1], min(1, (s - long[i]) / (long[i + 1] - long[i])))

    for i in range(8):
        c = spot(long[-1] * (i + 0.5) / 8)
        p.turned(
            "Gold" if i % 3 == 2 else "Foam",
            c - Vector((0, 0.5, 0)),
            c + Vector((0, 0.5, 0)),
            [(0, 0.03), (0.07, 0.25), (0.2, 0.4), (0.5, 0.5), (0.8, 0.4), (0.93, 0.25), (1, 0.03)],
            14,
        )
    for k in range(3):
        way = []
        for i, c in enumerate(C_):
            t = (C_[min(i + 1, len(C_) - 1)] - C_[max(i - 1, 0)]).normalized()
            u = t.cross(Vector(Z)).normalized()
            v = t.cross(u)
            way.append(c + (u * math.cos(TAU * k / 3 + 0.5) + v * math.sin(TAU * k / 3 + 0.5)) * 0.62)
        pipe(p, "Detail", way, 0.13, 6, 1)
    b.spots["feed"] = [list(c) for c in C_]
    for i, c in enumerate(C_[::2]):
        p.turned("Detail", c - Vector((0, 0.01, 0)), c + Vector((0, 0.01, 0)), [(0, 0.1), (1, 0.1)], 6) if False else None
    for i in (0, len(C_) // 3, 2 * len(C_) // 3, len(C_) - 1):
        c = C_[i]
        d = (C_[min(i + 1, len(C_) - 1)] - C_[max(i - 1, 0)]).normalized()
        tube(
            p,
            "Accent" if i in (0, len(C_) - 1) else "Hardware",
            [(-0.22, 0.52), (-0.22, 0.74), (0.22, 0.74), (0.22, 0.52)],
            16,
            along(c, c + d) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))),
        )
    # ---- two air bottles, above and below alike, with valves, straps and braided hoses
    for z in (1, -1):
        c = Vector((0, 0, z * 3.05))
        spun(
            p, "Accent", c + yv(-1.9), c + yv(4.9), [(0, 0.25), (0.02, 0.6), (0.06, 0.88), (0.12, 0.98), (0.88, 0.98), (0.94, 0.88), (0.98, 0.55), (1, 0.3)], 28
        )
        for y in (-1.0, 2.0, 3.9):
            spun(p, "Hardware", c + yv(y), c + yv(y + 0.42), ring(0.9, 1.1, 0.42, 0.08), 28)
        for y in (-0.8, 3.9):
            p.slab("Hardware", frame((0, y, z * 1.9), X, (0, 0, z)), box(-0.55, 0, 0.55, 0.6, 0.1), 0.4, 0.06)
        spun(p, "Secondary", c + yv(0.1), c + yv(1.1), [(0, 1.01), (1, 1.01)], 28)
        spun(p, "Copper", c + yv(4.9), c + yv(5.7), [(0, 0.35), (0.2, 0.48), (0.8, 0.48), (1, 0.3)], 8)
        spun(p, "Red", c + yv(5.7), c + yv(6.0), [(0, 0.55), (1, 0.55)], 10)
        braid(p, [c + yv(-1.9), c + yv(-2.6) - Vector((0, 0, z * 0.1)), Vector((1.6, -2.4, z * 2.7)), Vector((1.9, -1.2, z * 1.7))], 0.2, "Red", "Detail")
        braid(p, [c + Vector((0.3, 5.2, 0)), Vector((1.3, 6.0, z * 2.6)), Vector((1.6, 5.0, z * 1.5)), Vector((1.3, 3.9, z * 1.1))], 0.15, "Copper", "Hardware")
    # ---- the barrels: four thin tubes, far apart, a short vented shroud at the root, one star brace and a muzzle ring
    for k in range(4):
        e, t = E2(TAU * k / 4 + math.pi / 4)
        c = e * 1.42
        spun(p, "Detail", c + yv(4.0), c + yv(13.3), [(0, 0.31), (1, 0.31)], 20)
        spun(
            p,
            "Hardware",
            c + yv(12.55),
            c + yv(13.95),
            [(0, 0.36), (0.15, 0.5), (0.55, 0.5), (0.6, 0.4), (0.8, 0.4), (0.85, 0.5), (1, 0.46), (1, 0.2), (0.7, 0.18)],
            20,
        )
        spun(p, "Accent", c + yv(12.25), c + yv(12.55), ring(0.3, 0.52, 0.3, 0.06), 20)
        for y in (6.9, 7.45):
            spun(p, "Hardware", c + yv(y), c + yv(y + 0.28), ring(0.28, 0.46, 0.28, 0.05), 16)
    spun(p, "Secondary", yv(4.0), yv(9.4), [(0, 0.34), (1, 0.34)], 16)
    spun(p, "Hardware", yv(9.4), yv(12.9), [(0, 0.18), (1, 0.18)], 10)
    spun(p, "Hardware", yv(4.0), yv(6.3), [(0, 1.5), (1, 1.5)], 32)
    for k in range(8):
        a = TAU * k / 8
        plate(p, "Primary", 4.2, 6.3, 1.6, a, 1.24, 0.34, 0.2)
        plate(p, "Hardware", 4.65, 5.1, 1.9, a, 0.62, 0.1, 0.08)
        plate(p, "Hardware", 5.45, 5.9, 1.9, a, 0.62, 0.1, 0.08)
    p.slab("Secondary", fy(6.3), box(-1.95, -1.95, 1.95, 1.95, 0.9), 0.42, 0.12)
    for x, z in ((0, 1.62), (0, -1.62), (1.62, 0), (-1.62, 0)):
        p.bolt(face((x, 6.72, z), Z, X, yv(1)), 0, 0, 0, 0.18)

    def brace(y, w, r, ch):  # a star: four arms with a collar around each barrel
        for k in range(4):
            e, t = E2(TAU * k / 4 + math.pi / 4)
            c = e * 1.42
            spun(p, ch, c + yv(y), c + yv(y + w), ring(0.3, r, w, 0.08), 20)
            p.slab(
                ch,
                frame(yv(y + 0.06) - t * 0.2, e, t) if e.cross(t).dot(yv(1)) > 0 else frame(yv(y + 0.06) + t * 0.2, e, -t),
                box(0, 0, 1.05, 0.4, 0.05),
                w - 0.12,
                0.05,
            )
        spun(p, "Hardware", yv(y - 0.12), yv(y + w + 0.12), [(0, 0.4), (0.2, 0.55), (0.8, 0.55), (1, 0.4)], 16)

    brace(9.3, 0.5, 0.56, "Primary")
    brace(11.3, 0.4, 0.5, "Secondary")
    b.node("eye", (0, 0, 0), None, 0).turned("Glow", (0, 13.0, 0), (0, 13.25, 0), [(0, 0.34), (1, 0.2)], 16)
    chips(p, 30, 3, "Primary", 0.5)
    b.shine = dict(
        Primary=(0.3, 0.42),
        Secondary=(0.2, 0.42),
        Accent=(0.3, 0.38),
        Hardware=(0.65, 0.42),
        Detail=(0.92, 0.26),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.6, 0.3),
        Ivory=(0.1, 0.5),
    )

    b.nodes = [(n, q, *(at, turn)) for n, q, at, turn in b.nodes if n not in GONE]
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
