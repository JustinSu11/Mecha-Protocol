"""Riot blade, "Crowd Cutter": a riot barrier sharpened into a sword with a live edge. y forward, z up. Mount at y = -22

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Riot"
PAINTS = {
    "Primary": "#1b3da6",
    "Secondary": "#e6e9ef",
    "Accent": "#ffbf10",
    "Hardware": "#14161b",
    "Detail": "#c3c9d2",
    "Copper": "#df8034",
    "Red": "#d5231c",
    "Gold": "#f0b428",
    "Ivory": "#f6f1e4",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Secondary": [("*", ("Hardware", "Secondary"))],
    "Primary": [("*", ("Primary", "Gold"))],
    "Accent": [("*", ("Accent",))],
    "Detail": [("*", ("Detail", "Copper"))],
    "Hardware": [("*", ("Ivory", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"live": ((0.0, -0.036, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.054, 22.044, 6.186)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    hue_ = np.array([(0.09, 0.11, 0.2), (0.1, 0.13, 0.45), (0.11, 0.22, 1), (0.12, 0.55, 1), (0.6, 0.85, 1)])
    pick_ = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(hue_)), hue_[:, i]) for i in range(3)], 1)
    x, y, z = points.T
    # Blue light with thin veins behind the electrodes, a live edge, and two amber lamps.
    vein = lambda a: np.clip(1 - abs(np.sin(a)) * 4, 0, 1)
    veins = np.maximum(vein(y * 1.25 + np.sin(z * 2.1) * 1.7), vein(y * 2.3 - z * 1.6 + np.sin(y * 3.1)) * 0.7)
    wall = np.exp(-(((y + 14.1) / 3.4) ** 2)) * 0.5 + 0.1 + 0.75 * veins
    edge = 0.72 + 0.28 * np.sin(y * 1.9) * np.sin(y * 0.73)
    # The plain model has points only at the corners, so it gets one even blue there.
    wall = wall if len(points) > 1 else np.full(1, 0.45)
    base = pick_(np.clip(np.where(y < -8.0, wall, edge), 0, 1))
    base = np.where((z > 4.2)[:, None], (1.0, 0.36, 0.11), base)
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
    b = Remake("RiotBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def ccw(pts):
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        return pts if a > 0 else pts[::-1]

    def plate(q, ch, pts, x0, x1, c=0.12):
        q.slab(ch, frame((x0, 0, 0), Y, Z), ccw(pts), x1 - x0, min(c, (x1 - x0) * 0.4), both=True)

    def pair(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def bolt(q, y, z, x, r=0.2, ch="Detail"):
        for s in (1, -1):
            q.bolt(face((s * x, y, z), Y, Z, (s, 0, 0)), 0, 0, 0, r, ch)

    def tubes(q, ch, pts, r, x=0.0, sm=1, sides=14):
        pipe(q, ch, [(x, y, z) for y, z in pts], r, sides, sm)

    def insulator(q, a, b_, r, n=5):
        """A ribbed ceramic bushing from a to b."""
        a, b_ = Vector(a), Vector(b_)
        d = b_ - a
        spun(q, "Ivory", a, b_, [(0, r * 0.55), (1, r * 0.5)], 20)
        for i in range(n):
            t = (i + 0.25) / n
            spun(q, "Ivory", a + d * t, a + d * (t + 0.55 / n), [(0, r * 0.6), (0.4, r), (0.7, r * 0.96), (1, r * 0.55)], 24)
        for e, k in ((a, 1), (b_, -1)):
            spun(q, "Hardware", e - d.normalized() * 0.12 * k, e + d.normalized() * 0.28 * k, [(0, r * 0.85), (0.8, r * 0.85), (1, r * 0.7)], 8)

    # ---- the bearing on the mech and the bulkhead
    spun(p, "Hardware", (0, -22, 0), (0, -20.9, 0), [(0, 1.6), (0.15, 2.05), (0.8, 2.05), (1, 1.7)], 32)
    spun(p, "Detail", (0, -21.0, 0), (0, -20.6, 0), [(0, 1.75), (0.6, 1.75), (1, 1.5)], 32)
    boltring(p, (0, -20.6, 0), (1, 0, 0), (0, 0, 1), 1.25, 8, 0.2)
    plate(p, "Secondary", [(-20.9, -4.4), (-19.8, -5.2), (-19.8, 4.6), (-20.9, 3.8)], -1.65, 1.65, 0.25)

    # ---- the power pack: navy armour above and below an open arc chamber
    CY0, CY1, CZ = -18.6, -9.6, 0.0
    plate(p, "Primary", [(-19.9, 2.9), (-8.4, 2.9), (-8.4, 3.6), (-10.4, 4.6), (-18.0, 4.6), (-19.9, 3.8)], -1.5, 1.5, 0.25)
    plate(p, "Primary", [(-19.9, -2.9), (-8.0, -2.9), (-8.0, -3.8), (-10.2, -5.0), (-17.6, -5.0), (-19.9, -3.8)], -1.5, 1.5, 0.25)
    for z0 in (2.75, -3.1):
        plate(p, "Hardware", [(-19.9, z0), (-8.2, z0), (-8.2, z0 + 0.35), (-19.9, z0 + 0.35)], -1.62, 1.62, 0.08)
    for i in range(7):
        y = -17.8 + i * 1.2
        pair(p, "Accent", [(y, 3.45), (y + 0.6, 3.45), (y + 1.15, 4.2), (y + 0.55, 4.2)], 1.48, 1.62, 0.03)
        pair(p, "Hardware", [(y, -4.6), (y + 0.65, -4.6), (y + 0.65, -3.45), (y, -3.45)], 1.48, 1.58, 0.03)
    for y in (-19.2, -13.9, -9.0):
        bolt(p, y, 3.3, 1.5, 0.2)
        bolt(p, y, -3.35, 1.5, 0.2)
    # posts of the chamber and four ceramic bushings that hold the two electrodes
    for y0, y1 in ((-19.9, -18.6), (-9.6, -8.4)):
        plate(p, "Primary", [(y0, -2.9), (y1, -2.9), (y1, 2.9), (y0, 2.9)], -1.35, 1.35, 0.2)
    for y in (-19.25, -9.0):
        for z in (-1.6, 0, 1.6):
            bolt(p, y, z, 1.36, 0.24, "Gold")
    for y in (-17.6, -10.6):
        for x in (-1.15, 1.15):
            insulator(p, (x, y, -2.85), (x, y, 2.85), 0.66, 6)
    for s in (1, -1):
        spun(p, "Copper", (0, -14.1, s * 2.95), (0, -14.1, s * 2.0), [(0, 1.5), (0.5, 1.5), (0.55, 1.0), (1, 0.8)], 32)
        spun(p, "Gold", (0, -14.1, s * 2.05), (0, -14.1, s * 1.7), [(0, 0.55), (0.7, 0.5), (1, 0.25)], 20)
        for x in (-1.3, 1.3):
            tubes(p, "Detail", [(-18.7, s * 2.35), (-9.5, s * 2.35)], 0.14, x)
    # the dark wall behind the arcs
    g = b.node("core", (0, 0, 0), None, 0)
    plate(g, "Glow", [(-17.4, -2.75), (-10.8, -2.75), (-9.6, -1.4), (-9.6, 1.4), (-10.8, 2.75), (-17.4, 2.75), (-18.6, 1.4), (-18.6, -1.4)], -0.22, 0.22, 0.05)
    # corner gussets and two cage bands across the chamber
    for y0, sy in ((-18.6, 1), (-9.6, -1)):
        for u in (1, -1):
            plate(p, "Primary", [(y0, u * 2.9), (y0 + sy * 2.3, u * 2.9), (y0, u * 0.9)], -1.3, 1.3, 0.12)
            bolt(p, y0 + sy * 0.65, u * 2.3, 1.3, 0.2, "Gold")
    for s in (1, -1):
        for y in (-15.9, -12.3):
            pipe(p, "Hardware", [(s * 1.25, y, -2.9), (s * 1.78, y, -1.5), (s * 1.8, y, 1.5), (s * 1.25, y, 2.9)], 0.15, 8, 5)
    # a coil on top and two rods of a climbing spark
    for i in range(9):
        y = -16.6 + i * 0.42
        spun(p, "Copper", (0, y, 5.15), (0, y + 0.26, 5.15), [(0, 0.62), (0.3, 0.8), (0.7, 0.8), (1, 0.62)], 20)
    spun(p, "Hardware", (0, -17.2, 5.15), (0, -12.6, 5.15), [(0, 0.45), (1, 0.45)], 16)
    for y in (-17.0, -13.0):
        plate(p, "Secondary", [(y - 0.35, 4.4), (y + 0.35, 4.4), (y + 0.3, 5.5), (y - 0.3, 5.5)], -0.85, 0.85, 0.1)
    for s, y in ((-1, -11.7), (1, -10.4)):
        insulator(p, (0, y, 4.0), (0, y, 4.95), 0.42, 2)
        tubes(p, "Detail", [(y, 4.9), (y + s * 0.4, 5.5), (y + s * 0.95, 6.1)], 0.12, 0, 4, 8)
    b.spots["ladder"] = [-11.7, -10.4]
    # a capacitor bank and cables underneath
    for i in range(3):
        y = -17.6 + i * 2.6
        spun(p, "Accent", (0, y, -5.35), (0, y + 2.2, -5.35), [(0, 0.35), (0.08, 0.6), (0.92, 0.6), (1, 0.35)], 20)
        for t in (0.4, 1.6):
            spun(p, "Hardware", (0, y + t, -5.35), (0, y + t + 0.22, -5.35), [(0, 0.66), (1, 0.66)], 20)
    for s in (1, -1):
        braid(p, [(s * 1.3, -19.4, -2.0), (s * 1.85, -20.2, 0.0), (s * 1.7, -19.6, 2.2), (s * 1.2, -18.4, 3.0)], 0.17, "Red", "Hardware")
        braid(p, [(s * 1.25, -9.0, -2.4), (s * 1.8, -7.8, -1.6), (s * 1.6, -6.8, -2.6), (s * 0.9, -6.4, -3.1)], 0.2, "Gold", "Hardware")

    # ---- the barrier: a welded tube frame with pickets and open air between them
    top = [(-8.6, 4.4), (3.0, 4.6), (13.0, 4.6), (16.0, 4.5), (20.6, -0.4)]
    tubes(p, "Detail", top, 0.5, 0, 6)
    tubes(p, "Detail", [(-8.6, -2.35), (4.0, -2.45), (13.0, -2.45), (17.0, -1.9), (20.6, -0.8)], 0.34, 0, 6)
    plate(p, "Primary", [(-9.2, -3.0), (-7.6, -3.0), (-7.6, 5.2), (-8.6, 5.2), (-9.2, 4.6)], -0.95, 0.95, 0.2)
    for z in (-1.8, 0.2, 2.2, 3.8):
        bolt(p, -8.4, z, 0.95, 0.23, "Gold")

    def tz(y):
        for (y0, z0), (y1, z1) in zip(top, top[1:]):
            if y0 <= y <= y1:
                return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        return top[-1][1]

    for i in range(10):
        y = -5.9 + i * 2.55
        z1 = tz(y) - 0.2
        z0 = -2.35 if y < 14 else -2.35 + (y - 14) * 0.3
        if z1 - z0 < 1:
            continue
        ch = "Secondary" if i % 2 == 0 else "Primary"
        plate(p, ch, [(y - 0.38, z0), (y + 0.38, z0), (y + 0.38, z1), (y - 0.38, z1)], -0.34, 0.34, 0.12)
        for z, h in ((z0, 1), (z1, -1)):
            plate(p, "Hardware", [(y - 0.65, z - 0.05 * h), (y + 0.65, z - 0.05 * h), (y + 0.42, z + 0.55 * h), (y - 0.42, z + 0.55 * h)], -0.46, 0.46, 0.08)
            bolt(p, y, z + 0.24 * h, 0.46, 0.17)
    # interlock hooks and clamps on the top rail
    for y in (-4.6, 3.1, 10.8):
        spun(p, "Hardware", (0, y, tz(y)), (0, y + 0.9, tz(y + 0.9)), [(0, 0.6), (0.1, 0.74), (0.9, 0.74), (1, 0.6)], 20)
        tubes(p, "Accent", [(y + 0.45, tz(y) + 0.5), (y + 0.45, tz(y) + 1.15), (y + 1.35, tz(y) + 1.15), (y + 1.45, tz(y) + 0.7)], 0.2, 0, 3, 10)
    # the striped board across the middle, in a frame, the same on both faces
    for y0, y1 in ((-4.6, 5.6), (7.0, 13.4)):
        pair(
            p,
            "Secondary",
            [(y0, -0.4), (y0 + 0.4, -0.85), (y1 - 0.4, -0.85), (y1, -0.4), (y1, 1.9), (y1 - 0.4, 2.35), (y0 + 0.4, 2.35), (y0, 1.9)],
            0.36,
            0.62,
            0.09,
        )
        y = y0 + 0.55
        while y + 1.9 < y1:
            pair(p, "Accent" if y0 < 0 else "Red", [(y, -0.6), (y + 0.72, -0.6), (y + 1.62, 0.75), (y + 0.72, 2.1), (y, 2.1), (y + 0.9, 0.75)], 0.6, 0.7, 0.02)
            y += 1.55
        for z in (-0.85, 2.1):
            pair(p, "Primary", [(y0 + 0.3, z), (y1 - 0.3, z), (y1 - 0.3, z + 0.25), (y0 + 0.3, z + 0.25)], 0.6, 0.76, 0.03)
        for y in (y0 + 0.35, y1 - 0.35):
            for z in (-0.3, 1.8):
                bolt(p, y, z, 0.72, 0.22, "Hardware")

    # a solid steel front with barbs, the point low and forward
    plate(
        p,
        "Detail",
        [
            (13.6, -2.6),
            (19.6, -1.3),
            (22.0, -2.7),
            (21.4, -0.5),
            (20.0, -0.3),
            (21.0, 1.6),
            (18.6, 1.4),
            (19.3, 3.6),
            (16.9, 3.3),
            (16.6, 5.5),
            (14.8, 4.7),
            (17.4, 0.9),
            (17.8, -0.8),
        ],
        -0.42,
        0.42,
        0.16,
    )
    pair(p, "Primary", [(14.6, -2.2), (18.2, -1.3), (19.6, -0.2), (19.0, 0.7), (17.6, -0.6), (14.6, -1.6)], 0.38, 0.56, 0.06)
    pair(p, "Hardware", [(15.9, 2.6), (17.0, 0.7), (17.6, 1.1), (16.5, 3.0)], 0.38, 0.5, 0.03)
    for y, z in ((16.0, -1.9), (19.0, 0.2), (18.0, 1.8), (16.6, 3.7)):
        bolt(p, y, z, 0.56, 0.22, "Gold")
    # ---- the edge: a thick back, a ground bevel to a thin line, and the live wire on bushings above it
    spine = [(-7.8, -2.6), (4.0, -2.7), (14.0, -2.7), (19.6, -1.3), (22.0, -2.7)]
    edge = [(-7.2, -5.5), (2.0, -5.9), (11.0, -5.95), (17.0, -5.2), (22.0, -2.7)]
    mid = [(-7.6, -3.65), (3.0, -3.8), (13.0, -3.85), (18.0, -3.25), (22.0, -2.7)]
    plate(p, "Primary", spine + mid[::-1][1:], -0.55, 0.55, 0.18)
    plate(p, "Detail", mid + edge[::-1][1:], -0.26, 0.26, 0.16)
    for y in (-4.4, -0.6, 3.2, 7.0, 10.8):
        pair(p, "Hardware", [(y, -4.9), (y + 1.7, -4.95), (y + 2.3, -4.35), (y + 0.6, -4.3)], 0.24, 0.3, 0.02)
    tubes(p, "Ivory", [(y, z + 0.02) for y, z in edge], 0.09, 0, 1, 6)
    g = b.node("live", (0, 0, 0), None, 0)
    for s in (1, -1):
        pipe(g, "Glow", [(s * 0.2, y, z + 0.22) for y, z in edge], 0.08, 6, 1)
    for i in range(9):
        y = -5.6 + i * 2.55

        def at(L, y=y):
            for (y0, z0), (y1, z1) in zip(L, L[1:]):
                if y0 <= y <= y1:
                    return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
            return L[-1][1]

        if y > 17:
            break
        zz = (at(spine) + at(mid)) / 2
        bolt(p, y, zz, 0.55, 0.25, "Gold")
        pair(p, "Hardware", [(y + 0.6, at(spine) - 0.25), (y + 1.5, at(spine) - 0.25), (y + 1.0, at(mid) + 0.2), (y + 0.1, at(mid) + 0.2)], 0.5, 0.6, 0.02)
    b.spots["edge"] = [list(v) for v in edge]
    # the live wire: copper on white bushings, both faces
    for s in (1, -1):
        wire = [(s * 1.25, -7.4, -3.1), (s * 1.25, 3.0, -3.2), (s * 1.25, 12.0, -3.25), (s * 1.05, 16.8, -2.95), (s * 0.6, 20.2, -2.45)]
        pipe(p, "Copper", wire, 0.17, 10, 1)
        for y, z in ((-5.0, -3.12), (0.0, -3.17), (5.0, -3.21), (10.0, -3.24), (14.6, -3.1)):
            insulator(p, (s * 0.45, y, z), (s * 1.15, y, z), 0.42, 2)
        b.spots.setdefault("wire", [list(v) for v in wire])
    # two amber lamps on the pack
    for y in (-19.0, -9.2):
        g = b.node("lamp%d" % (0 if y < -15 else 1), (0, 0, 0), None, 0)
        spun(g, "Glow", (0, y, 4.5), (0, y, 5.2), [(0, 0.5), (0.6, 0.46), (1, 0.2)], 16)
        spun(p, "Hardware", (0, y, 4.2), (0, y, 4.6), [(0, 0.7), (1, 0.62)], 16)
    chips(p, 30, 11, "Primary", 0.7)
    chips(p, 8, 5, "Secondary", 0.6)
    b.shine = dict(
        Primary=(0.45, 0.34),
        Secondary=(0.25, 0.45),
        Accent=(0.25, 0.4),
        Detail=(0.95, 0.24),
        Hardware=(0.6, 0.42),
        Copper=(0.95, 0.25),
        Red=(0.2, 0.4),
        Gold=(0.6, 0.32),
        Ivory=(0.1, 0.28),
    )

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
