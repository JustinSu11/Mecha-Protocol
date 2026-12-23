"""Junk cannon, "Scrapshot". A burst gas main turned into a gun: a gate valve with a big red handwheel is the breech. Mech at -x, muzzle +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Junk"
PAINTS = {
    "Primary": "#e6a616",
    "Secondary": "#17767f",
    "Accent": "#b4481c",
    "Hardware": "#1a1a1c",
    "Detail": "#b4b6b2",
    "Copper": "#d57b38",
    "Red": "#cc2318",
    "Gold": "#f2bd2c",
    "Ivory": "#ece5cd",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Secondary": [("*", ("Secondary",))],
    "Hardware": [("*", ("Hardware",))],
    "Primary": [("*", ("Primary", "Red", "Copper", "Gold"))],
    "Accent": [("*", ("Accent", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad7752"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"wheel": ((5.25, -4.0, 0.0), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (6.154, 17.615, 5.944)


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
    X_ = lambda v: Vector((v, 0, 0))
    b = Remake("JunkCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    rr = random.Random(5)
    ring_ = lambda q, ch, y0, y1, r0, r1, c=0.12, s=40: hoop(q, ch, y0, y1, r0, r1, c, s)
    P = lambda a, r, y: E2(a)[0] * r + yv(y)  # a: angle around the barrel, 0 = +x, pi/2 = +z

    def plate(q, ch, c, u, v, n, outline, depth=0.2, ch_=0.05):
        q.slab(ch, face(Vector(c), Vector(u), Vector(v), Vector(n)), outline, depth, ch_)

    def studs(q, y, r, n, s=0.3, turn=0.0, d=1, long=0.35):
        """Stud bolts with nuts through a pipe flange, their heads looking along the barrel."""
        for i in range(n):
            a = TAU * i / n + turn
            c = P(a, r, y)
            spun(q, "Detail", c, c + yv(d * long), [(0, s * 1.3), (0.2, s * 1.3), (0.22, s), (0.75, s), (0.77, s * 0.55), (1, s * 0.45)], 6)

    def flange(q, y0, y1, ri, ro, ch="Secondary", n=8, s=0.34, turn=0.0, face_="Detail"):
        hoop(q, ch, y0, y1, ri, ro, 0.18, 40)
        hoop(q, "Hardware", y0 - 0.14, y0 + 0.02, ri, ro - 0.35, 0.05, 40)
        hoop(q, "Hardware", y1 - 0.02, y1 + 0.14, ri, ro - 0.35, 0.05, 40)
        studs(q, y1 - 0.02, ro - 0.55, n, s, turn, 1)
        studs(q, y0 + 0.02, ro - 0.55, n, s, turn, -1)

    # ---------- the bearing on the mech's side
    lug(p, (-5.7, -4.0, 0), (-3.0, -4.0, 0), 2.9)
    spun(p, "Secondary", (-3.3, -4.0, 0), (-2.2, -4.0, 0), [(0, 2.5), (1, 2.9)], 32)
    # ---------- breech end: a blind flange, drilled. A pilot burner sits in its middle
    flange(p, -15.9, -14.9, 1.25, 4.05, "Accent", 8, 0.36, math.pi / 8)
    for i in range(8):
        a = TAU * i / 8
        c = P(a, 2.25, -15.9)
        spun(p, "Copper", c, c - yv(0.2), [(0, 0.62), (0.7, 0.66), (1, 0.5)], 16)
        spun(p, "Hardware", c - yv(0.18), c - yv(0.24), [(0, 0.38), (1, 0.36)], 14)
    # the pilot: a brass cup on a stub, a needle valve with a small wheel, and a copper feed
    spun(p, "Gold", yv(-15.8), yv(-17.5), [(0, 1.5), (0.2, 1.5), (0.3, 1.1), (0.75, 1.1), (0.8, 1.35), (1, 1.25), (1, 0.85), (0.55, 0.75)], 28)
    for i in range(10):
        e, t = E2(TAU * i / 10)
        plate(p, "Hardware", e * 1.11 + yv(-16.8), t, yv(1), e, box(-0.14, -0.3, 0.14, 0.3, 0.06), 0.06, 0.02)
    # ---------- the flame chamber: an open cage of long studs around a copper coil. This is where the gas burns
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        c = P(a, 3.35, 0)
        spun(p, "Detail", c + yv(-15.2), c + yv(-8.3), [(0, 0.3), (1, 0.3)], 10)
        for y in (-14.75, -9.25):
            spun(p, "Hardware", c + yv(y - 0.28), c + yv(y + 0.28), [(0, 0.4), (0.2, 0.52), (0.8, 0.52), (1, 0.4)], 6)
        for k in range(9):
            y = -13.9 + k * 0.4
            tube(p, "Hardware", [(-0.07, 0.3), (-0.07, 0.37), (0.07, 0.37), (0.07, 0.3)], 8, Matrix.Translation(c + yv(y))) if k < 3 else None
    coil(p, "Copper", (0, -14.9, 0), (0, -8.9, 0), 2.85, 2.5, 0.16, 8, 24, 0.6)
    for a in (math.pi / 2, -math.pi / 2, 0, math.pi):
        pipe(p, "Hardware", [P(a, 2.9, -15.0), P(a, 2.9, -8.8)], 0.13, 8, 1)
    flange(p, -9.1, -8.1, 1.6, 4.05, "Accent", 8, 0.36, math.pi / 8)
    spun(p, "Secondary", yv(-8.2), yv(-7.0), [(0, 3.1), (0.5, 3.3), (1, 3.0)], 40)
    for y in (-7.75, -7.35):
        tube(p, "Hardware", [(y - 0.1, 3.2), (y, 3.5), (y + 0.1, 3.2)], 40)
    v = b.node("valve", (0, 1.8, 0))
    # ---------- the gate valve: a fat cast body between two flanges
    spun(v, "Secondary", yv(-9.1), yv(-2.6), [(0, 3.0), (0.1, 3.05), (0.22, 3.55), (0.35, 3.85), (0.65, 3.85), (0.78, 3.55), (0.9, 3.05), (1, 3.0)], 40)
    flange(v, -9.2, -8.3, 2.6, 4.25, "Secondary", 10, 0.34)
    flange(v, -3.3, -2.3, 2.3, 4.25, "Secondary", 10, 0.34)
    for y in (-7.45, -4.15):
        tube(v, "Secondary", [(y - 0.2, 3.5), (y - 0.14, 4.12), (y + 0.14, 4.12), (y + 0.2, 3.5)], 40)
    ring_(v, "Ivory", -6.45, -5.15, 3.7, 3.98, 0.06)
    for i in range(24):
        a = TAU * i / 24
        if abs(math.cos(a)) < 0.72:
            v.rivet(face(P(a, 3.97, -6.2), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.13)
            v.rivet(face(P(a, 3.97, -5.4), E2(a)[1], yv(1), E2(a)[0]), 0, 0, 0, 0.13)
    # the bonnet on the outer side: its flange, the yoke, the threaded stem and the red handwheel
    spun(v, "Secondary", (3.0, -5.8, 0), (3.9, -5.8, 0), [(0, 2.9), (0.35, 2.7), (1, 2.5)], 32)
    spun(v, "Accent", (3.85, -5.8, 0), (4.2, -5.8, 0), [(0, 2.85), (0.2, 2.95), (0.8, 2.95), (1, 2.8)], 32)
    for i in range(8):
        a = TAU * i / 8 + math.pi / 8
        c = Vector((4.2, -5.8 + 2.35 * math.cos(a), 2.35 * math.sin(a)))
        spun(v, "Detail", c, c + Vector((0.34, 0, 0)), [(0, 0.34), (0.3, 0.26), (0.7, 0.26), (1, 0.16)], 6)
    spun(v, "Secondary", (4.2, -5.8, 0), (4.55, -5.8, 0), [(0, 1.55), (1, 1.3)], 24)
    for s in (1, -1):
        v.horn("Secondary", [(4.0, -5.8 + s * 1.75, 0), (4.6, -5.8 + s * 1.45, 0), (5.2, -5.8 + s * 0.8, 0)], [0.42, 0.36, 0.34], 8)
    spun(v, "Detail", (4.4, -5.8, 0), (6.15, -5.8, 0), [(0, 0.42), (1, 0.42)], 14)
    for k in range(7):
        x = 4.6 + k * 0.14
        spun(v, "Detail", (x, -5.8, 0), (x + 0.07, -5.8, 0), [(0, 0.55), (1, 0.55)], 14)
    w = b.node("wheel", (5.4, -4.0, 0))
    C_ = lambda r, a: Vector((0, r * math.cos(a), r * math.sin(a)))
    w.loop("Red", [C_(4.0, TAU * i / 48) for i in range(48)], 0.52, 12)
    for i in range(5):
        a = TAU * i / 5 + 0.35
        w.horn("Red", [C_(0.8, a), C_(2.3, a + 0.12) + Vector((0.22, 0, 0)), C_(3.9, a)], [0.42, 0.28, 0.36], 8)
        for k in (-0.17, 0, 0.17):
            a2 = a + TAU / 10 + k
            c = C_(4.0, a2)
            w.turned(
                "Gold" if k == 0 else "Hardware",
                c - C_(0.01, a2 + math.pi / 2) * 18,
                c + C_(0.01, a2 + math.pi / 2) * 18,
                [(0, 0.5), (0.15, 0.57), (0.85, 0.57), (1, 0.5)],
                12,
            )
    w.turned("Red", (-0.35, 0, 0), (0.3, 0, 0), [(0, 0.8), (0.2, 1.05), (0.8, 1.05), (1, 0.85)], 24)
    w.turned("Gold", (0.3, 0, 0), (0.75, 0, 0), [(0, 0.6), (0.6, 0.55), (1, 0.3)], 6)
    # ribs, a bolted hatch and a gauge above and below, and copper lines from there back to the pilot
    for s in (1, -1):
        e = Vector((0, 0, s))
        plate(v, "Hardware", (0, -5.8, s * 3.82), X, yv(1), e, box(-1.4, -1.5, 1.4, 1.5, 0.4), 0.28, 0.08)
        plate(v, "Gold", (0, -5.8, s * 4.06), X, yv(1), e, box(-1.05, -1.15, 1.05, 1.15, 0.3), 0.14, 0.04)
        stripes(v, face(Vector((0, -5.8, s * 4.2)), X_(1), yv(1), e), 1.6, 0.8, 5)
        for x in (-1.15, 1.15):
            for y in (-7.0, -4.6):
                v.bolt(face(Vector((x, y, s * 4.08)), X_(1), yv(1), e), 0, 0, 0, 0.19)
        gauge(
            v,
            face(P(math.pi / 2 * s + 0.62 * s, 4.55, -6.3), E2(math.pi / 2 * s + 0.62 * s)[1], yv(1), E2(math.pi / 2 * s + 0.62 * s)[0]),
            1.05,
            "Gold",
            "Ivory",
            0.9 * s,
        )
        spun(v, "Copper", P(math.pi / 2 * s + 0.62 * s, 3.3, -6.3), P(math.pi / 2 * s + 0.62 * s, 4.45, -6.3), [(0, 0.45), (1, 0.4)], 10)
        pts = [
            P(math.pi / 2 * s - 0.3 * s, 3.85, -7.6),
            P(math.pi / 2 * s - 0.35 * s, 4.6, -9.6),
            P(math.pi / 2 * s - 0.2 * s, 4.45, -13.2),
            P(math.pi / 2 * s, 4.5, -15.6),
            P(math.pi / 2 * s, 3.2, -17.0),
            P(math.pi / 2 * s, 1.2, -17.1),
        ]
        pipe(v, "Copper", pts, 0.24, 10, 6)
        fitting(v, pts[0], pts[1] - pts[0], 0.26, "Gold", "Detail")
        for y in (-9.6, -14.8):
            tube(
                v,
                "Hardware",
                [(-0.18, 0.26), (-0.18, 0.42), (0.18, 0.42), (0.18, 0.26)],
                12,
                Matrix.Translation(P(math.pi / 2 * s - (0.35 if y > -12 else 0.05) * s, 4.55, y)),
            )
    # ---------- the barrel: a length of gas main, painted yellow, patched and clamped
    tube(p, "Primary", [(-2.4, 1.6), (-2.4, 2.05), (13.2, 2.05), (13.2, 1.6)], 40)
    for y in (-0.5, 5.2, 12.0):
        bead(p, [P(TAU * i / 40, 2.07, y) for i in range(41)], 0.13, "Detail", 1)
    # a split repair sleeve, bolted through two ears above and below
    for s in (1, -1):
        arc(p, "Secondary", along(yv(0.3), yv(1.3)), 1.95, 2.6, (0.06 if s > 0 else math.pi + 0.06), (math.pi - 0.06 if s > 0 else TAU - 0.06), 0, 4.1, 0.2, 26)
    for x in (1, -1):
        for s in (1, -1):
            plate(p, "Secondary", (x * 2.5, 2.35, s * 0.14), (x, 0, 0), yv(1), (0, 0, s), box(-0.35, -2.0, 0.75, 2.0, 0.2), 0.42, 0.1)
        for y in (0.9, 2.35, 3.8):
            for s in (1, -1):
                c = Vector((x * 2.88, y, s * 0.5))
                spun(p, "Detail", c, c + Vector((0, 0, s * 0.45)), [(0, 0.34), (0.45, 0.34), (0.5, 0.18), (1, 0.16)], 6)
    for y in (0.75, 3.95):
        ring_(p, "Hardware", y - 0.2, y + 0.2, 2.2, 2.74, 0.06)
    for a in (0.75, -0.75, math.pi - 0.75, math.pi + 0.75):
        label(p, face(P(a, 2.57, 2.35), E2(a)[1], yv(1), E2(a)[0]), 1.3, 2.0, "Ivory", 4, int(a * 7) % 9)
        for y in (1.5, 2.35, 3.2):
            pass
    # the flanged joint that leaks
    flange(p, 5.7, 6.45, 1.9, 3.35, "Accent", 8, 0.28)
    ring_(p, "Red", 6.45, 6.75, 1.95, 3.05, 0.04)
    flange(p, 6.75, 7.5, 1.9, 3.35, "Accent", 8, 0.28, math.pi / 8)
    # a rubber sleeve with hose clamps, then black and yellow warning paint
    ring_(p, "Hardware", 8.0, 11.3, 1.95, 2.4, 0.2)
    for y in (8.5, 10.25):
        ring_(p, "Detail", y, y + 0.5, 2.25, 2.55, 0.05)
        for s in (1, -1):
            e = Vector((0, 0, s))
            plate(p, "Detail", (0, y + 0.25, s * 2.5), X, yv(1), e, box(-0.55, -0.33, 0.55, 0.33, 0.1), 0.32, 0.06)
            spun(p, "Gold", (-0.8, y + 0.25, s * 2.65), (0.8, y + 0.25, s * 2.65), [(0, 0.2), (0.1, 0.26), (0.3, 0.14), (1, 0.14)], 8)
    for i in range(14):
        a = TAU * i / 14
        e, t = E2(a)
        plate(p, "Hardware", P(a, 2.02, 12.55), t, yv(1), e, [(-0.28, -0.55), (0.14, -0.55), (0.42, 0.55), (0, 0.55)], 0.12, 0.02)
    # the pipe supports: two saddles of angle iron that tie the barrel to the valve, on the sides
    for x in (1, -1):
        pipe(p, "Hardware", [(x * 3.9, -2.8, 1.5), (x * 3.4, -1.0, 1.9), (x * 2.7, 1.0, 2.3)], 0.26, 8, 3)
        pipe(p, "Hardware", [(x * 3.9, -2.8, -1.5), (x * 3.4, -1.0, -1.9), (x * 2.7, 1.0, -2.3)], 0.26, 8, 3)
        pipe(
            p, "Red", [(x * 2.6, 4.6, 0), (x * 3.5, 5.2, -0.3), (x * 4.1, 6.6, -0.5), (x * 3.4, 8.2, -0.6), (x * 2.7, 8.6, -0.4)], 0.2, 8, 5
        ) if x > 0 else None
    for s in (1, -1):
        pipe(
            p,
            "Hardware",
            [(1.0, -2.0, s * 3.3), (0.6, 0.6, s * 3.35), (0.5, 4.6, s * 3.15), (0.5, 8.5, s * 3.25), (0.5, 11.6, s * 3.0), (0.4, 12.6, s * 2.5)],
            0.22,
            8,
            3,
        )
        pipe(p, "Copper", [(-1.1, -2.0, s * 3.25), (-0.9, 1.0, s * 3.3), (-1.3, 5.0, s * 3.35), (-1.2, 8.5, s * 3.3), (-0.9, 12.8, s * 2.45)], 0.17, 8, 4)
    # ---------- the muzzle: where the main burst. A thick collar, and the torn wall bent outwards
    flange(p, 12.9, 13.9, 2.2, 3.85, "Secondary", 10, 0.3)
    tube(p, "Hardware", [(9.0, 0.2), (9.0, 1.55), (13.6, 2.1), (16.4, 3.0), (16.4, 2.75), (13.6, 1.85), (9.3, 1.35), (9.3, 0.2)], 36)
    for i in range(9):
        a = TAU * i / 9 + 0.17
        e, t = E2(a)
        L = [1.0, 0.72, 0.9, 0.62, 1.0, 0.8, 0.68, 0.96, 0.75][i]
        pts = [P(a, 2.3, 13.6), P(a, 2.9, 14.9), P(a, 3.75, 14.9 + 1.4 * L), P(a, 4.8 + 0.45 * L, 15.0 + 2.3 * L), P(a, 5.6 + 0.35 * L, 14.8 + 2.65 * L)]
        p.bent("Primary" if i % 3 else "Accent", pts, [1.85, 1.75, 1.45, 0.95, 0.22], 0.34, t, 0.08)
        p.bent("Hardware", [q - e * 0.26 for q in pts[:4]], [1.6, 1.5, 1.2, 0.5], 0.16, t, 0.03)
        for k in (-0.45, 0.45):
            p.bolt(face(P(a, 2.62, 14.45) + t * k + e * 0.08, t, yv(1), e), 0, 0, 0, 0.17)
    for i in range(6):
        a = TAU * i / 6
        shard_ = None
    ring_(p, "Red", 14.0, 14.35, 2.3, 2.85, 0.06)
    chips(p, 30, 3, "Primary", 0.9)
    chips(p, 14, 7, "Secondary", 0.8)
    # ---------- the fire in the chamber
    g = b.node("fire", (0, -12.0, 0))
    spun(g, "Glow", yv(-2.8), yv(2.8), [(0, 0.6), (0.08, 1.6), (0.25, 2.3), (0.5, 2.5), (0.75, 2.2), (0.92, 1.5), (1, 0.6)], 32)
    pl = b.node("pilot")
    spun(pl, "Glow", yv(-17.05), yv(-17.15), [(0, 0.8), (1, 0.7)], 24)
    b.spots["leak"] = [[2.9, 6.6, 1.9], [-1.0, 6.6, -3.3], [1.4, 6.6, 3.2]]
    b.shine = dict(
        Primary=(0.2, 0.42),
        Secondary=(0.3, 0.4),
        Accent=(0.3, 0.55),
        Detail=(0.85, 0.34),
        Copper=(0.95, 0.26),
        Red=(0.2, 0.32),
        Gold=(0.55, 0.34),
        Ivory=(0, 0.5),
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
