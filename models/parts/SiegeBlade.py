"""Siege blade, "Gate Cutter": a row of cutting torches behind a tungsten edge, fed by two gas bottles through a mixing furnace

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Siege"
PAINTS = {
    "Primary": "#e8a615",
    "Secondary": "#3a3a42",
    "Hardware": "#16171a",
    "Detail": "#c9ced3",
    "Copper": "#d5763a",
    "Red": "#c32a1d",
    "Gold": "#e3b044",
    "Ivory": "#e9e3cd",
    "Accent": "#ffffff",
}
MESHES = {
    "Detail.HaloA": [("wheel", ("Gold", "Hardware", "Red"))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Accent": [("*", ("Hardware", "Accent"))],
    "Primary": [("*", ("Primary", "Secondary", "Ivory"))],
    "Hardware": [("*", ("Gold", "Copper", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"lip": ((0.0, 0.0, 0.074), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.094, 22.004, 6.084)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    hue_ = np.array([(0.2, 0.105, 0.1), (0.42, 0.13, 0.105), (0.72, 0.22, 0.11), (1, 0.45, 0.15), (1, 0.75, 0.5)])
    pick_ = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(hue_)), hue_[:, i]) for i in range(3)], 1)
    x, y, z = points.T
    # The steel is hottest right under each torch. The furnace behind the porthole swirls blue.
    torch = abs(np.mod(y + 4.4 + 1.95, 3.9) - 1.95)
    heat = 0.3 + 0.7 * np.exp(-torch * torch * 0.9)
    base = pick_(np.clip(np.where(z < -4.9, heat * 0.5 + 0.45, heat), 0, 1))
    out, turn = np.hypot(y + 13.4, z), np.arctan2(z, y + 13.4)
    swirl = np.interp(out, [0, 0.6, 1.4, 2.0], [1.0, 0.82, 0.5, 0.22]) + 0.26 * np.sin(turn * 3 + out * 3.4)
    blue_ = np.array([(0.09, 0.11, 0.2), (0.1, 0.13, 0.45), (0.11, 0.22, 1), (0.12, 0.55, 1), (0.6, 0.85, 1)])
    blue = np.stack([np.interp(np.clip(swirl, 0, 1), np.linspace(0, 1, len(blue_)), blue_[:, i]) for i in range(3)], 1)
    base = np.where(((abs(x) > 1.15) & (y < -10.0) & (abs(z) < 2.2))[:, None], blue, base)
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
    b = Remake("SiegeBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main

    def yz(y, z, x=0):
        return Vector((x, y, z))

    def plate(q, ch, pts, x0, x1, c=0.1):
        q.slab(ch, frame((x0, 0, 0), Y, Z), pts, x1 - x0, c, both=True)

    def sides(q, ch, pts, x0, x1, c=0.1):
        plate(q, ch, pts, x0, x1, c)
        plate(q, ch, pts, -x1, -x0, c)

    def on(s, x, y, z):
        return frame((s * x, y, z), Y, Z) if s > 0 else frame((-x, y, z), (0, -1, 0), Z)

    def bolts(q, x, pts, r=0.2, ch="Detail"):
        for s in (1, -1):
            for y, z in pts:
                q.bolt(on(s, x, y, z), 0, 0, 0, r, ch)

    def edge(q, outer, inner, t, ch="Detail"):
        """A ground edge: thick at the inner line, a thin bright line at the outer."""
        q.loft(ch, F, [[(-t, i[0], i[1]), (-0.05, o[0], o[1]), (0.05, o[0], o[1]), (t, i[0], i[1])] for o, i in zip(outer, inner)])

    def rod(q, ch, a, b_, r, n=20):
        spun(q, ch, a, b_, [(0, r * 0.85), (0.02, r), (0.98, r), (1, r * 0.85)], n)

    def collar(q, ch, at, d, r, h, n=20):
        at, d = Vector(at), Vector(d)
        spun(q, ch, at - d * h / 2, at + d * h / 2, [(0, r * 0.86), (0.2, r), (0.8, r), (1, r * 0.86)], n)

    # ---- the mount
    lug(p, (0, -21.55, 0), (0, -19.7, 0), 1.95)
    p.slab("Hardware", frame((0, -18.8, 0), X, Z), box(-1.9, -5.2, 1.9, 5.2, 0.8), 0.9, 0.16, both=True)
    for x in (-1.3, 1.3):
        for z in (-4.4, -2.4, 0, 2.4, 4.4):
            p.bolt(frame((x, -19.7, z), X, Z), 0, 0, 0, 0.22)
    # ---- two gas bottles, above and below, strapped to the frame
    for z, ch in ((4.25, "Red"), (-4.25, "Red")):
        spun(p, ch, yz(-18.8, z), yz(-8.6, z), [(0, 1.3), (0.04, 1.6), (0.8, 1.6), (0.87, 1.45), (0.94, 1.0), (0.97, 0.55), (1, 0.5)], 32)
        for y in (-17.6, -13.6, -10.9):
            tube(p, "Hardware", [(y - 0.3, 1.55), (y - 0.3, 1.74), (y + 0.3, 1.74), (y + 0.3, 1.55)], 32, Matrix.Translation((0, 0, z)))
        for y in (-17.0, -16.6):
            hoop(p, "Ivory", y, y + 0.22, 1.5, 1.66, 0.03, 32, Matrix.Translation((0, 0, z)))
        for y in (-17.6, -13.6, -10.9):
            for s in (1, -1):
                p.bolt(on(s, 1.7, y, z), 0, 0, 0, 0.2, "Gold")
        spun(p, "Gold", yz(-8.7, z), yz(-7.6, z), [(0, 0.55), (0.3, 0.75), (0.5, 0.55), (0.8, 0.55), (1, 0.38)], 8)
        d = 1 if z > 0 else -1
        pipe(p, "Gold", [(0, -8.1, z + d * 0.4), (0, -8.1, z + d * 1.25)], 0.16, 8, 1)
        q_ = b.node(f"knob{'A' if z > 0 else 'B'}", (0, -8.1, z + d * 1.45), None, 0)
        q_.loft(
            "Hardware",
            F,
            [
                [(math.cos(TAU * i / 12) * r, math.sin(TAU * i / 12) * r, h * d) for i in range(12)]
                for r, h in ((0.5, -0.14), (0.62, -0.05), (0.62, 0.14), (0.45, 0.22))
            ],
        )
    # ---- the mixing chamber: a round furnace seen through a porthole on both sides
    C = Vector((0, -13.4, 0))
    rod(p, "Secondary", C + Vector((-1.25, 0, 0)), C + Vector((1.25, 0, 0)), 2.95, 40)
    for s in (1, -1):
        f = on(s, 0, C.y, C.z)
        A = lambda x: C + Vector((s * x, 0, 0))
        spun(p, "Primary", A(1.2), A(1.75), [(0, 3.05), (0.6, 3.05), (1, 2.8), (1, 2.15), (0, 2.15)], 40)
        spun(p, "Gold", A(1.6), A(1.86), [(0, 2.3), (0.5, 2.3), (1, 2.15), (1, 1.95), (0, 1.95)], 40)
        boltring(p, A(1.78), Y, Z, 2.62, 12, 0.2, 0.26, "Detail")
        g = b.node(f"port{'A' if s > 0 else 'B'}", (0, 0, 0), None, 0)
        spun(g, "Glow", A(1.22), A(1.34), [(0, 2.0), (1, 1.95)], 40)
    # a three spoked hand wheel in front of each porthole, both on one shaft
    w = b.node("wheel", tuple(C), None, 0.03)
    for s in (1, -1):
        tube_ = [Vector((s * 1.9, math.cos(TAU * i / 32) * 1.75, math.sin(TAU * i / 32) * 1.75)) for i in range(34)]
        pipe(w, "Hardware", tube_, 0.17, 8, 1)
        for k in range(3):
            a = TAU * k / 3 + 0.5
            e = Vector((0, math.cos(a), math.sin(a)))
            pipe(w, "Hardware", [Vector((s * 1.86, 0, 0)), Vector((s * 1.95, 0, 0)) + e * 0.9, Vector((s * 1.9, 0, 0)) + e * 1.75], 0.14, 8, 3)
            spun(w, "Red", Vector((s * 1.8, 0, 0)) + e * 1.75, Vector((s * 2.0, 0, 0)) + e * 1.75, [(0, 0.34), (0.6, 0.34), (1, 0.2)], 10)
        spun(w, "Gold", (s * 1.3, 0, 0), (s * 2.05, 0, 0), [(0, 0.5), (0.7, 0.5), (1, 0.3)], 6)
    # frame straps from the chamber to the end plate and to the blade
    for s in (1, -1):
        for d in (1, -1):
            x0, x1 = (0.85, 1.35) if s > 0 else (-1.35, -0.85)
            plate(p, "Primary", [(-18.8, d * 1.3), (-15.8, d * 1.9), (-15.6, d * 2.7), (-18.8, d * 2.6)][::d], x0, x1, 0.1)
            plate(p, "Primary", [(-11.2, d * 1.7), (-8.2, d * 1.6), (-7.2, d * 2.8), (-10.6, d * 2.75)][::d], x0, x1, 0.1)
            bolts(p, 1.35, [(-17.9, d * 2.0), (-8.5, d * 2.25)], 0.22)
        gauge(p, on(s, 1.15, -18.1, 0), 0.7)
        for d in (1, -1):
            braid(
                p,
                [(s * 0.5, -16.0, d * 2.75), (s * 1.6, -16.4, d * 2.55), (s * 1.7, -10.6, d * 2.35), (s * 1.2, -8.6, d * 2.7), (s * 0.9, -7.4, d * 3.1)],
                0.22,
                "Gold",
                "Hardware" if d < 0 else "Copper",
            )

    # ---- the blade: a heavy spine that carries the gas, a row of torches, and the tungsten edge below, with air between
    TY = [-4.4 + 3.9 * i for i in range(6)]
    plate(p, "Hardware", [(-8.6, -3.0), (-7.0, -3.6), (-6.4, -1.5), (-6.4, 1.5), (-7.0, 3.6), (-8.6, 3.0)], -1.5, 1.5, 0.2)
    bolts(p, 1.5, [(-7.7, -2.4), (-7.6, -0.8), (-7.6, 0.8), (-7.7, 2.4)], 0.28)
    plate(p, "Primary", [(-7.4, 2.6), (18.0, 2.6), (17.0, 3.95), (-7.4, 3.95)], -1.05, 1.05, 0.18)
    for s in (1, -1):
        x0, x1 = (1.0, 1.32) if s > 0 else (-1.32, -1.0)
        for y in TY:
            plate(p, "Hardware", [(y - 1.25, 2.75), (y + 1.25, 2.75), (y + 0.95, 3.8), (y - 0.95, 3.8)], x0, x1, 0.08)
            bolts(p, 1.32, [(y - 0.65, 3.25), (y + 0.65, 3.25)], 0.2)
        pipe(p, "Copper", [(s * 1.45, -7.0, 2.25), (s * 1.45, 16.8, 2.25)], 0.27, 12, 1)
        for y in [t + 1.95 for t in TY[:-1]] + [-6.2]:
            collar(p, "Gold", (s * 1.45, y, 2.25), Y, 0.42, 0.45, 14)
    rod(p, "Red", yz(-7.6, 4.45), yz(16.2, 4.45), 0.44)
    rod(p, "Copper", yz(-7.6, 4.0, 0.75), yz(16.4, 4.0, 0.75), 0.22, 12)
    rod(p, "Copper", yz(-7.6, 4.0, -0.75), yz(16.4, 4.0, -0.75), 0.22, 12)
    for i, y in enumerate(TY):
        if i not in (2, 3):
            collar(p, "Hardware", yz(y, 4.45), Y, 0.68, 1.0)
            collar(p, "Gold", yz(y, 4.45), Y, 0.74, 0.22)
            spun(p, "Gold", yz(y, 4.8), yz(y, 5.45), [(0, 0.35), (0.6, 0.35), (0.7, 0.22), (1, 0.22)], 8)
            tube(
                p,
                "Hardware",
                [(-0.0, 0.0)] and [(5.45, 0.32), (5.45, 0.6), (5.75, 0.6), (5.75, 0.32)],
                16,
                Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"),
            )
            for k in range(3):
                a = TAU * k / 3 + i
                pipe(p, "Hardware", [(0, y, 5.6), (math.cos(a) * 0.48, y + math.sin(a) * 0.48, 5.6)], 0.09, 6, 1)
        # the torch: a brass body, a finned collar, a copper nozzle
        spun(p, "Gold", yz(y, 2.7), yz(y, 1.3), [(0, 0.7), (0.2, 0.78), (0.35, 0.55), (0.7, 0.55), (1, 0.68)], 24)
        for k in range(3):
            z = 1.95 - k * 0.26
            spun(p, "Detail", yz(y, z), yz(y, z - 0.13), [(0, 0.82 - 0.05 * k), (1, 0.82 - 0.05 * k)], 24)
        spun(p, "Copper", yz(y, 1.3), yz(y, -0.15), [(0, 0.66), (0.15, 0.7), (0.3, 0.5), (0.75, 0.4), (0.8, 0.5), (1, 0.3)], 24)
        for s in (1, -1):
            pipe(p, "Detail", [(s * 1.4, y - 0.9, 2.2), (s * 1.0, y - 0.85, 1.3), (s * 0.5, y - 0.3, 1.0)], 0.13, 8, 4)
            spun(p, "Red", yz(y - 0.9, 1.9, s * 1.45), yz(y - 0.9, 1.9, s * 1.9), [(0, 0.2), (0.4, 0.3), (1, 0.2)], 10)
    # slanted struts between the torches
    for k, y in enumerate([t + 1.95 for t in TY[:-1]]):
        for s in (1, -1):
            x0, x1 = (0.55, 1.15) if s > 0 else (-1.15, -0.55)
            plate(p, "Primary", [(y - 1.3, -3.3), (y - 0.15, -3.3), (y + 1.1, 2.7), (y + 0.25, 2.7)], x0, x1, 0.12)
            plate(
                p,
                "Hardware",
                [(y - 0.8, -2.2), (y - 0.38, -2.2), (y + 0.42, 1.6), (y + 0.06, 1.6)],
                x0 + (0.55 if s > 0 else -0.1),
                x1 + (0.1 if s > 0 else -0.55),
                0.03,
            )
            bolts(p, 1.2, [(y - 0.9, -2.8), (y + 0.66, 2.1)], 0.2)
        plate(p, "Secondary", [(y - 1.1, -2.9), (y - 0.25, -2.9), (y + 0.98, 2.65), (y + 0.3, 2.65)], -0.55, 0.55, 0.06)
    # the edge beam and its tungsten teeth
    plate(p, "Secondary", [(-7.0, -4.45), (19.0, -4.45), (19.0, -2.95), (-7.0, -2.95)], -0.95, 0.95, 0.18)
    for s in (1, -1):
        x0, x1 = (0.9, 1.2) if s > 0 else (-1.2, -0.9)
        plate(p, "Hardware", [(-6.6, -4.2), (18.8, -4.2), (18.8, -3.55), (-6.6, -3.55)], x0, x1, 0.08)
        for k in range(22):
            y = -6.1 + k * 1.15
            p.bolt(on(s, 1.2, y, -3.87), 0, 0, 0, 0.15)
        pipe(p, "Copper", [(s * 1.05, -6.8, -3.2), (s * 1.05, 18.8, -3.2)], 0.17, 8, 1)
    for k in range(8):
        y = -6.8 + k * 3.22
        plate(p, "Hardware", [(y + 0.1, -4.95), (y + 3.05, -4.95), (y + 2.85, -4.3), (y + 0.25, -4.3)], -0.75, 0.75, 0.1)
        edge(p, [(y + 0.05, -5.3), (y + 2.25, -6.0), (y + 3.15, -5.7)], [(y + 0.05, -4.8), (y + 2.1, -4.8), (y + 3.15, -4.8)], 0.6)
        for s in (1, -1):
            p.bolt(on(s, 0.75, y + 0.8, -4.62), 0, 0, 0, 0.2, "Gold")
            p.bolt(on(s, 0.75, y + 2.3, -4.62), 0, 0, 0, 0.2, "Gold")
    h = b.node("heat", (0, 0, 0), None, 0)
    lip = b.node("lip", (0, 0, 0), None, 0)
    for k in range(8):
        y = -6.8 + k * 3.22
        pipe(lip, "Glow", [(0, y + 0.08, -5.3), (0, y + 2.25, -5.99), (0, y + 3.12, -5.71)], 0.085, 8, 1)
    plate(h, "Glow", [(-6.6, -2.98), (18.4, -2.98), (18.4, -2.72), (-6.6, -2.72)], -0.8, 0.8, 0.04)
    for s in (1, -1):
        x0, x1 = (0.94, 1.02) if s > 0 else (-1.02, -0.94)
        plate(h, "Glow", [(-6.6, -4.45), (18.8, -4.45), (18.8, -4.22), (-6.6, -4.22)], x0, x1, 0.02)
    # ---- the ram head: a square breaching beak that hangs forward
    head = [
        (18.0, -4.45),
        (18.8, -5.7),
        (22.0, -6.05),
        (21.7, -3.4),
        (20.5, -2.0),
        (21.7, -0.4),
        (21.9, 2.2),
        (20.3, 5.95),
        (16.4, 5.95),
        (14.8, 3.9),
        (17.6, 2.6),
        (18.8, 0.6),
        (18.2, -2.9),
    ]
    plate(p, "Secondary", head, -1.0, 1.0, 0.22)
    for s in (1, -1):
        x0, x1 = (0.95, 1.5) if s > 0 else (-1.5, -0.95)
        plate(p, "Primary", [(18.9, -4.7), (21.3, -5.1), (20.9, -3.6), (19.6, -2.5), (19.1, -2.9)], x0, x1, 0.1)
        plate(p, "Primary", [(19.6, -1.4), (21.2, -0.2), (21.35, 2.0), (20.0, 5.3), (16.8, 5.4), (15.9, 4.1), (18.1, 2.9), (19.3, 0.8)], x0, x1, 0.12)
        for k in range(4):
            z = -0.5 + k * 1.3
            plate(
                p,
                "Hardware",
                [(19.6, z), (21.0, z + 0.7), (21.0, z + 1.35), (19.6, z + 0.65)],
                x0 + (0.5 if s > 0 else -0.05),
                x1 + (0.05 if s > 0 else -0.5),
                0.02,
            )
        bolts(p, 1.5, [(19.4, -4.1), (20.6, -4.55), (17.3, 4.9), (19.6, 4.9), (18.9, 2.3)], 0.28)
    edge(
        p,
        [(19.2, -6.08), (22.0, -6.08), (21.75, -3.4), (20.6, -2.0), (21.8, -0.4), (22.0, 2.2), (20.35, 6.0)],
        [(19.6, -5.3), (21.2, -5.2), (21.0, -3.6), (20.0, -2.2), (21.0, -0.4), (21.2, 2.0), (19.8, 5.5)],
        0.6,
    )
    # the regulator in the middle of the spine: a brass block with two dials that stands proud
    plate(p, "Hardware", [(3.3, 3.9), (8.7, 3.9), (8.1, 5.2), (3.9, 5.2)], -1.25, 1.25, 0.2)
    for s in (1, -1):
        for y in (4.85, 7.15):
            gauge(p, on(s, 1.3, y, 4.75), 0.78)
        label(p, on(s, 1.28, 6.0, 4.45), 0.7, 0.8, "Ivory", 3, 2)
    plate(p, "Gold", [(4.4, 5.1), (7.6, 5.1), (7.2, 5.75), (4.8, 5.75)], -0.7, 0.7, 0.12)
    b.spots["torches"] = TY
    b.shine = dict(Primary=(0.3, 0.45), Secondary=(0.75, 0.4), Detail=(0.93, 0.24), Copper=(0.95, 0.25), Gold=(0.9, 0.3), Red=(0.35, 0.35), Ivory=(0.1, 0.5))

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
