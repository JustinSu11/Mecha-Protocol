"""Military machine gun "Field Gun": a water-cooled gun. The water boils behind a glass in the jacket, and a brass belt runs from the lower drum through the breech into the upper one

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Military"
PAINTS = {
    "Primary": "#b4945c",
    "Secondary": "#39414c",
    "Accent": "#a82f24",
    "Hardware": "#1c2026",
    "Detail": "#7d8792",
    "Copper": "#c9743a",
    "Red": "#a82f24",
    "Gold": "#e3ac3e",
    "Ivory": "#e9e0c4",
}
MESHES = {
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Gold",))],
    "Detail": [("*", ("Hardware",))],
    "Secondary": [("*", ("Detail",))],
    "Primary": [("*", ("Primary", "Copper"))],
    "Accent": [("*", ("Secondary", "Accent", "Red", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#4797a2"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (3.954, 14.004, 4.194)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("glass",)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Boiling water: deep and pale places, with bright bubbles.
    deep = between(0.3, 0.7, grain(points, 0.55))[:, None]
    bubble = between(0.6, 0.72, grain(points, 2.4))[:, None]
    base = base * ((0.22, 0.6, 0.8) + deep * (0.5, 0.35, 0.18)) + bubble * (0.7, 0.45, 0.25)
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
    F = FLAT
    _curve = curve
    b = Remake("MilitaryMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def fy(y):
        return frame((0, y, 0), Z, X)

    def fr(a, r, y):
        e, t = E2(a)
        return face(e * r + yv(y), t, yv(1), e)

    def fs(x, y=0, z=0):
        return face((x, y, z), Y, Z, (1 if x > 0 else -1, 0, 0))  # a plane on a side: x goes forward, y goes up

    def fluted(q, ch, y0, y1, r, n=18, depth=0.16, sides=108):
        def row(y, rad):
            return [
                (
                    math.cos(TAU * i / sides) * (rad - depth * max(0, -math.cos(TAU * i / sides * n)) ** 0.5),
                    y,
                    math.sin(TAU * i / sides) * (rad - depth * max(0, -math.cos(TAU * i / sides * n)) ** 0.5),
                )
                for i in range(sides)
            ]

        q.loft(ch, F, [row(y0, r - 0.35), row(y0 + 0.06, r - 0.2), row(y0 + 0.28, r), row(y1 - 0.28, r), row(y1 - 0.06, r - 0.2), row(y1, r - 0.35)])

    # ---- the water jacket: fluted sand steel at both ends, and between them a long glass
    def collar(y, w, r, ch="Gold", n=12, q=p):
        spun(q, ch, yv(y), yv(y + w), ring(r - 0.6, r, w, 0.12), 48)
        for i in range(n):
            e, t = E2(TAU * (i + 0.5) / n)
            spun(q, "Hardware", e * (r - 0.08) + yv(y + w / 2), e * (r + 0.16) + yv(y + w / 2), [(0, 0.17), (0.6, 0.17), (1, 0.09)], 6)

    # short jacket: a brass collar at the breech, the long water window, a short fluted nose
    fluted(p, "Primary", 3.0, 4.25, 2.25)
    collar(-3.35, 0.55, 2.55)
    collar(-2.8, 0.7, 2.5)
    collar(2.75, 0.55, 2.45)
    collar(4.1, 0.5, 2.35)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        e, t = E2(a)
        p.horn("Hardware", [e * 2.3 + yv(-2.3), e * 2.3 + yv(2.9)], [0.17, 0.17], 10)
        for y in (-1.1, 1.6):
            p.slab("Secondary", fr(a, 2.12, y), box(-0.34, -0.28, 0.34, 0.28, 0.1), 0.42, 0.08)
            p.bolt(fr(a, 2.54, y), 0, 0, 0, 0.14)
    w = b.node("water", (0, 0, 0), None, 0)
    tube(w, "Glow", [(-2.15, 0.7), (-2.15, 1.55), (2.8, 1.55), (2.8, 0.7)], 48)
    g = b.node("glass", (0, 0, 0), None, 0)
    tube(g, "Glow", [(-2.15, 2.04), (-2.15, 2.1), (2.8, 2.1), (2.8, 2.04)], 48)
    spun(p, "Hardware", yv(-3.0), yv(4.8), [(0, 0.62), (1, 0.62)], 24)
    for k in range(8):
        y = -1.75 + k * 0.57
        spun(p, "Detail", yv(y), yv(y + 0.16), ring(1.45, 1.72, 0.16, 0.04), 32)
    # ---- the muzzle: a gland, then a long thin barrel (a third of the gun) and a small slim flash hider
    spun(p, "Secondary", yv(4.55), yv(5.5), [(0, 1.3), (0.15, 1.5), (0.7, 1.25), (1, 0.7)], 8)
    spun(p, "Hardware", yv(5.45), yv(6.15), ring(0.35, 0.72, 0.7, 0.1), 24)
    spun(p, "Detail", yv(5.4), yv(12.5), [(0, 0.52), (1, 0.43)], 24)
    for y, ch, r in ((6.4, "Gold", 0.66), (9.0, "Hardware", 0.6), (11.6, "Gold", 0.6)):
        spun(p, ch, yv(y), yv(y + 0.3), ring(0.4, r, 0.3, 0.06), 24)
    for k in range(5):
        y = 7.0 + k * 0.32
        spun(p, "Secondary" if k % 2 else "Hardware", yv(y), yv(y + 0.16), ring(0.4, 0.66, 0.16, 0.04), 24)
    for z in (1, -1):
        p.slab("Hardware", frame((-0.09, 11.6, z * 0.5), Y, (0, 0, z)), [(0, 0), (0.34, 0), (0.3, 0.55), (0.16, 0.55)], 0.18, 0.03)
    spun(p, "Hardware", yv(12.3), yv(14.0), [(0, 0.5), (0.12, 0.62), (0.3, 0.55), (1, 0.74), (1, 0.5), (0.8, 0.3)], 28)
    spun(p, "Gold", yv(13.72), yv(13.95), ring(0.55, 0.8, 0.23, 0.05), 28)
    spun(p, "Gold", yv(12.22), yv(12.42), ring(0.4, 0.68, 0.2, 0.04), 28)
    for i in range(4):
        e, t = E2(TAU * (i + 0.5) / 4)
        p.horn("Detail", [e * 0.6 + yv(12.75), e * 0.73 + yv(13.65)], [0.09, 0.09], 6)
    # ---- two condenser cans, above and below, with pipes back into the jacket
    for z in (1, -1):
        c = Vector((0, 0, z * 3.2))
        spun(p, "Secondary", c + yv(-1.9), c + yv(2.7), [(0, 0.3), (0.03, 0.6), (0.08, 0.74), (0.92, 0.74), (0.97, 0.6), (1, 0.3)], 28)
        for y in (-1.3, 0.25, 1.8):
            spun(p, "Gold" if y == 0.25 else "Primary", c + yv(y), c + yv(y + 0.34), ring(0.6, 0.84, 0.34, 0.07), 28)
        spun(p, "Gold", c + yv(2.7), c + yv(3.2), [(0, 0.42), (0.4, 0.42), (0.45, 0.25), (1, 0.22)], 10)
        spun(p, "Red", c + yv(-2.35), c + yv(-1.85), [(0, 0.42), (0.7, 0.42), (1, 0.3)], 10)
        braid(p, [c + yv(3.15), c + yv(3.85) - Vector((0, 0, z * 0.05)), Vector((0, 4.35, z * 2.75)), Vector((0, 4.35, z * 2.1))], 0.17, "Gold", "Hardware")
        braid(p, [c + yv(-2.35), c + yv(-2.95), Vector((0, -3.25, z * 2.85)), Vector((0, -3.1, z * 2.2))], 0.17, "Gold", "Copper")
        for y in (-0.85, 1.45):
            p.slab("Hardware", frame((0, y - 0.2, z * 2.0), X, (0, 0, z)), box(-0.4, 0, 0.4, 0.7, 0.08), 0.4, 0.06)
    # ---- the breech: a long box of sand steel with brass rivets
    p.slab("Hardware", fy(-13.0), box(-2.0, -1.75, 2.0, 1.75, 0.45), 9.8, 0.18)
    for x in (1, -1):
        p.slab("Primary", fs(x * 1.7, -8.2), box(-4.6, -1.75, 4.6, 1.75, 0.4), 0.36, 0.12)
        p.band("Secondary", fs(x * 2.04, -8.2), box(-4.6, -1.75, 4.6, 1.75, 0.4), 0.1, 0.42, 0, 0.12)
        for y in [-12.4 + i * 1.02 for i in range(9)]:
            for z in (-1.48, 1.48):
                p.rivet(fs(x * 2.17, y, z), 0, 0, 0, 0.13, 0.09)
        p.slab("Secondary", fs(x * 2.02, -11.3), box(-1.2, -1.0, 1.2, 1.0, 0.3), 0.16, 0.05)
    for z in (1, -1):
        p.slab("Primary", frame((0, -12.6, z * 1.95 - 0.16), X, Y), box(-1.45, 0, 1.45, 9.0, 0.4), 0.42, 0.14)
        p.slab("Secondary", frame((0, -5.9, z * 2.2 - 0.1), X, Y), box(-1.1, 0, 1.1, 2.2, 0.35), 0.26, 0.08)
        p.slab("Gold", frame((0, -5.5, z * 2.4 - 0.06), X, Y), box(-0.6, 0, 0.6, 0.24, 0.05), 0.14, 0.03)
        for i in range(5):
            p.slab("Hardware", frame((0, -8.4 + i * 0.42, z * 2.2), X, Y), box(-0.8, 0, 0.8, 0.18, 0.05), 0.12, 0.02)
    for y in (-13.15, -3.55):
        p.slab("Hardware", fy(y), box(-2.3, -2.05, 2.3, 2.05, 0.6), 0.6, 0.14)
        [p.bolt(face((x, y, z), Z, X, yv(-1)), 0, 0, 0, 0.2) for x in (-1.9, 1.9) for z in (-1.6, 1.6)]
    # the recoil buffer at the back, and the charging crank on the side
    spun(p, "Gold", yv(-14.0), yv(-13.1), [(0, 0.7), (0.2, 0.95), (1, 1.05)], 20)
    spun(p, "Detail", yv(-13.55), yv(-13.3), ring(0.6, 1.2, 0.25, 0.05), 20)
    for z in (1, -1):
        spun(p, "Detail", Vector((0, -13.9, z * 1.45)), Vector((0, -13.0, z * 1.45)), [(0, 0.26), (0.3, 0.4), (1, 0.4)], 12)
    spun(p, "Detail", (2.1, -11.6, 0), (2.75, -11.6, 0), [(0, 0.75), (0.7, 0.75), (1, 0.55)], 20)
    p.horn("Hardware", [(2.6, -11.6, 0), (2.75, -12.55, 0.75)], [0.22, 0.18], 8)
    spun(p, "Red", (2.55, -12.55, 0.75), (3.6, -12.55, 0.75), [(0, 0.22), (0.2, 0.34), (0.85, 0.36), (1, 0.22)], 12)
    label(p, fs(2.2, -9.2, 0), 2.2, 1.5, "Gold", 4, 3)
    gauge(p, face((2.55, -4.4, 1.0), Y, Z, X), 0.66, "Gold", "Ivory", 1.1)
    # the mount on the mech side
    lug(p, (-4, -5.5, 0), (-2.0, -5.5, 0), 2.1)
    p.slab("Secondary", fs(-2.15, -5.5), box(-2.6, -1.55, 2.6, 1.55, 0.7), 0.34, 0.1)
    # ---- the belt drums: the full one below, the empty one above
    for z in (1, -1):
        cz = z * 2.75
        cy = -9.6 if z < 0 else -8.6
        R = 1.3 if z > 0 else 1.34
        at = lambda x: Vector((x, cy, cz))
        spun(p, "Primary", at(-1.2), at(1.9), [(0, R - 0.25), (0.06, R), (0.94, R), (1, R - 0.12)], 36)
        for x in (-0.9, 0.2, 1.3):
            spun(p, "Hardware", at(x), at(x + 0.3), ring(R - 0.2, R + 0.1, 0.3, 0.06), 36)
        spun(p, "Secondary", at(1.9), at(2.12), ring(R - 0.42, R - 0.05, 0.22, 0.05), 36)
        spun(p, "Hardware", at(1.9), at(1.98), [(0, R - 0.4), (1, R - 0.4)], 36)
        for i in range(8):
            a = TAU * i / 8 + 0.2
            o = Vector((1.95, cy + math.cos(a) * 0.72, cz + math.sin(a) * 0.72))
            if z < 0:
                spun(p, "Gold", o, o + Vector((0.28, 0, 0)), [(0, 0.24), (0.6, 0.24), (0.7, 0.18), (1, 0.18)], 12)
                spun(p, "Copper", o + Vector((0.27, 0, 0)), o + Vector((0.34, 0, 0)), [(0, 0.09), (1, 0.07)], 8)
            else:
                spun(p, "Detail", o, o + Vector((0.14, 0, 0)), ring(0.1, 0.2, 0.14, 0.03), 12)
        spun(p, "Gold", at(1.95), at(2.55), [(0, 0.36), (0.5, 0.36), (0.6, 0.2), (1, 0.18)], 8)
        p.slab("Hardware", frame((-0.6, cy - 0.55, z * 1.7), Y, X) if False else frame((-0.8, cy, z * 1.6), X, Z), box(0, -0.45, 1.6, 0.45, 0.1), 0.5, 0.08)
    # the feed block, where the belt goes through the breech
    p.slab("Hardware", fs(1.9, -6.7), box(-1.2, -0.95, 1.2, 0.95, 0.25), 0.5, 0.12)
    for y in (-7.75, -5.65):
        p.slab("Gold", fs(2.3, y), box(-0.16, -1.05, 0.16, 1.05, 0.05), 1.2, 0.05)

    # ---- the belt: brass rounds with copper tips in steel links, along one long S
    def belt(path, pitch, full):
        C = _curve([Vector((2.45, y, z)) for y, z in path], 10)
        acc = 0
        pts = [C[0]]
        for a, c in zip(C, C[1:]):
            L = (c - a).length
            while acc + L >= pitch:
                a = a.lerp(c, (pitch - acc) / L)
                L = (c - a).length
                acc = 0
                pts.append(a.copy())
            acc += L
        for i, c in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if full:
                spun(p, "Gold", c, c + Vector((1.0, 0, 0)), [(0, 0.24), (0.05, 0.3), (0.09, 0.22), (0.13, 0.29), (0.72, 0.28), (0.84, 0.2), (1, 0.19)], 14)
                spun(p, "Copper", c + Vector((0.98, 0, 0)), c + Vector((1.5, 0, 0)), [(0, 0.18), (0.35, 0.17), (0.7, 0.11), (1, 0.02)], 14)
            else:
                spun(p, "Secondary", c + Vector((0.1, 0, 0)), c + Vector((1.1, 0, 0)), [(0, 0.26), (0.1, 0.3), (0.9, 0.3), (1, 0.26), (1, 0.18), (0, 0.18)], 8)
                spun(p, "Gold", c + Vector((1.05, 0, 0)), c + Vector((1.2, 0, 0)), ring(0.17, 0.25, 0.15, 0.03), 8)
            for x in (0.2, 0.65):
                if i < len(pts) - 1:
                    n = pts[i + 1]
                    p.horn("Hardware", [c + Vector((x, 0, 0)), n + Vector((x, 0, 0))], [0.13, 0.13], 6)

    belt([(-9.6, -3.65), (-7.2, -3.7), (-5.0, -3.35), (-3.8, -2.2), (-4.3, -0.9), (-5.8, -0.1), (-6.7, 0)], 0.62, True)
    belt([(-6.9, 0), (-8.3, 0.1), (-10.2, 0.5), (-11.4, 1.6), (-11.0, 3.0), (-9.4, 3.7)], 0.66, False)
    for z in (1, -1):
        braid(p, [(-2.1, -11.6, z * 1.2), (-2.8, -9.8, z * 1.6), (-2.7, -8.0, z * 2.1), (-1.6, -5.6, z * 2.1)], 0.2, "Gold", "Copper")
        for y in (-2.4, -1.3):
            p.slab("Secondary", fs(-2.2, y, z * 0.9), box(-0.34, -0.6, 0.34, 0.6, 0.15), 0.3, 0.08)
    # ---- sights: a brass leaf sight on the breech and a ring foresight, above and below
    for z in (1, -1):
        p.slab("Hardware", frame((-0.12, -12.2, z * 2.3), Y, (0, 0, z)), [(-0.4, 0), (0.4, 0), (0.18, 1.0), (-0.18, 1.0)], 0.24, 0.04) if False else None
        p.slab("Gold", frame((0, -11.9, z * 2.3), X, Y), box(-0.5, 0, 0.5, 1.2, 0.2), 0.22 * 1, 0.05) if z > 0 else p.slab(
            "Gold", frame((0, -11.9, -2.5), X, Y), box(-0.5, 0, 0.5, 1.2, 0.2), 0.22, 0.05
        )
    chips(p, 34, 7, "Primary", 0.5)
    b.shine = dict(
        Primary=(0.08, 0.62),
        Secondary=(0.75, 0.38),
        Accent=(0.3, 0.4),
        Hardware=(0.7, 0.4),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.9, 0.26),
        Ivory=(0.1, 0.5),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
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
