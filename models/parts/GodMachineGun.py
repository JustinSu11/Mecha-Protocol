"""Thousand Prayers: a ten-sided drum of ivory tablets full of invented script turns with seven jade barrels. Refs: the bookwheel (a turning drum of texts), the Puckle gun (a gun with a turning drum)

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "God"
PAINTS = {
    "Primary": "#0f8566",
    "Secondary": "#f0e7cf",
    "Accent": "#eab33c",
    "Hardware": "#10201c",
    "Detail": "#d8dcd2",
    "Gold": "#f2c14a",
    "Ivory": "#f4ecd8",
    "Copper": "#d89a50",
}
MESHES = {
    "Detail.HaloA": [("spin", ("Gold", "Hardware", "Ivory", "Primary"))],
    "Glow.HaloA": [("ink*", ("Glow",))],
    "Secondary.HaloB": [("ribbons", ("Gold", "Ivory", "Primary"))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Gold", "Hardware", "Accent"))],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#51a18a"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "leaf1": ((-1.968, 7.8, 2.105), (0.0, -0.0421, 0.0)),
    "mark1": ((-1.968, 7.8, 2.105), (0.0, -0.0421, 0.0)),
    "leaf2": ((-2.11, 7.483, -1.963), (0.0, -0.0454, 0.0)),
    "mark2": ((-2.11, 7.483, -1.963), (0.0, -0.0454, 0.0)),
    "leaf3": ((2.025, 7.201, -2.048), (0.0, -0.0071, 0.0)),
    "mark3": ((2.025, 7.201, -2.048), (0.0, -0.0071, 0.0)),
    "page1": ((0.123, 0.588, 3.677), (0.0, -0.0, 0.0)),
    "leafink1": ((0.123, 0.588, 3.677), (0.0, -0.0, 0.0)),
    "page2": ((-3.31, -3.192, 2.722), (0.0, -0.0, 0.0)),
    "leafink2": ((-3.31, -3.192, 2.722), (0.0, -0.0, 0.0)),
    "page3": ((-3.34, -5.592, -2.435), (0.0, -0.0, 0.0)),
    "leafink3": ((-3.34, -5.592, -2.435), (0.0, -0.0, 0.0)),
    "page4": ((-0.116, 0.585, -3.677), (0.0, -0.0, 0.0)),
    "leafink4": ((-0.116, 0.585, -3.677), (0.0, -0.0, 0.0)),
    "page5": ((3.31, -3.196, -2.528), (0.0, -0.0, 0.0)),
    "leafink5": ((3.31, -3.196, -2.528), (0.0, -0.0, 0.0)),
    "leaf0": ((2.037, 7.5, 2.037), None),
    "leafink0": ((3.34, -5.6, 2.421), None),
    "mark0": ((2.037, 7.5, 2.037), None),
    "page0": ((3.34, -5.6, 2.421), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (4.005, 14.224, 4.007)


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
    b = Remake("GodMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def ring_(q, ch, y0, y1, r0, r1, c=0.12, sides=48):
        hoop(q, ch, y0, y1, r0, r1, c, sides)

    def out_(o, e, t, ahead=(0, 1, 0)):
        return face(o, t, ahead, e)

    R_ = random.Random(21)

    def glyph(q, f, w, h):
        """One letter of an alphabet of our own: a leaning stem, one or two ticks and sometimes a dot. f: x across, y along."""
        th = 0.085

        def stroke(x0, y0, x1, y1):
            d = Vector((x1 - x0, y1 - y0))
            n = Vector((-d.y, d.x)).normalized() * th / 2
            q.slab("Glow", f, [(x0 - n.x, y0 - n.y), (x1 - n.x * 0.6, y1 - n.y * 0.6), (x1 + n.x * 0.6, y1 + n.y * 0.6), (x0 + n.x, y0 + n.y)], 0.06, 0.012)

        side = R_.choice((-1, 1))
        sx = side * w * 0.32
        stroke(sx, h * 0.46, sx - side * w * R_.choice((0, 0.14)), -h * 0.46)
        k = R_.randrange(4)
        if k == 0:
            stroke(sx - side * 0.06, h * 0.3, -side * w * 0.42, h * R_.uniform(0.05, 0.45))
            stroke(-side * w * 0.42, -h * 0.15, sx - side * w * 0.3, -h * 0.4)
        elif k == 1:
            stroke(sx - side * 0.1, -h * 0.05, -side * w * 0.35, h * 0.2)
            stroke(-side * w * 0.35, h * 0.2, -side * w * 0.4, -h * 0.42)
        elif k == 2:
            stroke(-side * w * 0.45, h * 0.42, -side * w * 0.05, h * 0.22)
            stroke(-side * w * 0.45, h * 0.02, -side * w * 0.05, -h * 0.18)
        else:
            stroke(sx - side * 0.1, -h * 0.42, -side * w * 0.45, -h * 0.26)
            q.slab("Glow", f, box(-side * w * 0.2 - 0.08, h * 0.14, -side * w * 0.2 + 0.08, h * 0.3, 0.05), 0.06, 0.012)
        if R_.random() < 0.35:
            q.slab("Glow", f, box(-side * w * 0.3 - 0.07, -h * 0.06, -side * w * 0.3 + 0.07, h * 0.07, 0.04), 0.06, 0.012)

    lug(p, (-4, -10.6, 0), (-2.0, -10.6, 0), 1.9)
    spun(p, "Gold", (-2.35, -10.6, 0), (-1.6, -10.6, 0), [(0, 1.45), (1, 1.65)], 32)
    # ---- rear: a gold buffer like a turned baluster, and the breech block
    spun(p, "Gold", yv(-14.2), yv(-12.6), [(0, 0.15), (0.12, 0.7), (0.3, 0.45), (0.55, 1.15), (0.85, 1.35), (1, 0.9)], 32)
    ring_(p, "Ivory", -12.7, -12.0, 0.5, 1.75, 0.18)
    ring_(p, "Primary", -12.0, -9.4, 0.5, 1.6, 0.2)
    ring_(p, "Gold", -11.95, -11.65, 1.5, 1.82, 0.08)
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        p.slab("Ivory", out_(e * 1.5 + yv(-10.55), e, t), box(-0.42, -0.95, 0.42, 0.95, 0.2), 0.3, 0.1)
        for y in (-0.55, 0, 0.55):
            p.bolt(out_(e * 1.82 + yv(-10.55 + y), e, t), 0, 0, 0, 0.14, "Gold")
    ring_(p, "Gold", -9.6, -9.0, 0.6, 2.1, 0.14)
    # ---- the belt: a string of jade-nosed rounds winds twice around the breech into the drum
    spun(p, "Hardware", yv(-12.2), yv(-8.0), [(0, 0.8), (1, 0.8)], 20)
    n = 28
    for k in range(n):
        u = k / (n - 1)
        a = -math.pi * 0.9 + u * TAU * 2.0
        y = -12.1 + 3.3 * u
        R = 2.15 + 0.45 * u
        e, t = E2(a)
        c = e * R + yv(y)
        d = (yv(1) * 0.92 + t * 0.1).normalized()
        spun(p, "Gold", c - d * 0.62, c + d * 0.2, [(0, 0.2), (0.08, 0.24), (0.12, 0.18), (0.18, 0.24), (1, 0.2)], 10)
        spun(p, "Primary", c + d * 0.2, c + d * 0.72, [(0, 0.19), (0.5, 0.14), (1, 0.02)], 10)
    pts = []
    for k in range(61):
        u = k / 60
        a = -math.pi * 0.9 + u * TAU * 2.0
        e, t = E2(a)
        pts.append(e * (2.15 + 0.45 * u) + yv(-12.33 + 3.3 * u))
    pipe(p, "Detail", pts, 0.11, 8, 1)
    pipe(p, "Detail", [c + yv(0.34) for c in pts], 0.11, 8, 1)
    # ---- the two bearings of the drum: gold wheels with jade rims
    for y0, y1 in ((-8.3, -7.4), (2.4, 3.3)):
        tube(p, "Primary", [(y0, 2.7), (y0, 3.45), (y0 + 0.2, 3.65), (y1 - 0.2, 3.65), (y1, 3.45), (y1, 2.7)], 60)
        ring_(p, "Gold", y0 - 0.1, y0 + 0.18, 3.0, 3.8, 0.08, 48)
        ring_(p, "Gold", y1 - 0.18, y1 + 0.1, 3.0, 3.8, 0.08, 48)
        for i in range(20):
            e, t = E2(TAU * i / 20)
            p.slab("Ivory", out_(e * 3.6 + yv((y0 + y1) / 2), e, t), box(-0.2, -0.2, 0.2, 0.2, 0.14), 0.16, 0.06)
        for i in range(6):
            e, t = E2(TAU * i / 6)
            p.bent(
                "Gold",
                [e * 2.8 + yv((y0 + y1) / 2), e * 1.9 + yv((y0 + y1) / 2) + t * 0.3, e * 0.9 + yv((y0 + y1) / 2)],
                [0.34, 0.26, 0.34],
                0.3,
                [t, t, t],
                0.07,
            )
        ring_(p, "Gold", y0 + 0.2, y1 - 0.2, 0.7, 1.05, 0.1, 32)
    # two slim jade bows tie the bearings together on the mount side
    for a in (math.pi * 0.82, -math.pi * 0.82):
        e, t = E2(a)
        L = [e * 3.5 + yv(-7.8), e * 4.15 + yv(-5.0), e * 4.15 + yv(0), e * 3.5 + yv(2.8)]
        pipe(p, "Primary", L, 0.22, 10, 6)
        pipe(p, "Gold", [c + e * 0.24 for c in L], 0.08, 8, 6)
        for y in (-4.4, -0.6):
            spun(p, "Gold", e * 3.9 + yv(y), e * 4.5 + yv(y), [(0, 0.36), (0.6, 0.3), (1, 0.15)], 12)
    # ---- what turns: the drum and the barrels
    q = b.node("spin", (0, 0, 0), None, 0.025)
    core = b.node("core", (0, 0, 0), None, 0)
    tube(core, "Glow", [(-7.3, 0.9), (-7.3, 2.6), (2.3, 2.6), (2.3, 0.9)], 60)
    N = 10
    for i in range(N):
        a = TAU * i / N
        e, t = E2(a)
        f = out_(e * 3.0 + yv(-2.5), e, t)
        q.slab("Gold", f, box(-0.8, -4.75, 0.8, 4.75, 0.25), 0.22, 0.06)
        q.slab("Hardware", f @ Matrix.Translation((0, 0, 0.18)), box(-0.69, -4.45, 0.69, 4.45, 0.18), 0.24, 0.07)
        for s_ in (-0.73, 0.73):
            q.slab("Ivory", f @ Matrix.Translation((s_, 0, 0.2)), box(-0.07, -4.3, 0.07, 4.3, 0.03), 0.3, 0.03)
        for y in (-4.6, 4.6):
            q.slab("Primary", f @ Matrix.Translation((0, y, 0.15)), box(-0.82, -0.24, 0.82, 0.24, 0.1), 0.34, 0.08)
            q.bolt(f @ Matrix.Translation((0, y, 0.49)), 0, 0, 0, 0.14, "Gold")
        q.slab("Gold", f @ Matrix.Translation((0, 0, 0.4)), box(-0.035, -4.1, 0.035, 4.1), 0.03, 0.005)
        ink = b.node(f"ink{i}", (0, 0, 0), None, 0)
        for col in (-0.34, 0.34):
            for k in range(8):
                glyph(ink, f @ Matrix.Translation((col, -3.71 + k * 1.06, 0.41)), 0.52, 0.82)
        e2, t2 = E2(a + math.pi / N)
        pipe(q, "Gold", [e2 * 2.95 + yv(-7.2), e2 * 2.95 + yv(2.2)], 0.11, 6, 1)
        for y in (-5.0, -2.5, 0.0):
            q.ball("Primary", e2 * 2.95 + yv(y), 0.24, 8)
    # seven jade barrels
    spun(q, "Gold", yv(2.2), yv(4.4), [(0, 2.3), (0.3, 2.2), (0.5, 1.4), (1, 1.0)], 40)
    for i in range(7):
        if i < 6:
            e, t = E2(TAU * i / 6)
            c = e * 1.35
        else:
            c = Vector((0, 0, 0))
        y1 = 13.6 if i < 6 else 14.2
        spun(q, "Primary", c + yv(2.6), c + yv(y1 - 0.6), [(0, 0.4), (0.3, 0.4), (0.31, 0.32), (1, 0.3)], 16)
        spun(q, "Gold", c + yv(y1 - 0.7), c + yv(y1), [(0, 0.32), (0.2, 0.45), (0.4, 0.36), (0.75, 0.38), (0.95, 0.48), (1, 0.28)], 16)
        spun(q, "Hardware", c + yv(y1 - 0.01), c + yv(y1 + 0.02), [(0, 0.24), (1, 0.24)], 14)
        for y in (5.6, 9.3):
            spun(q, "Gold", c + yv(y), c + yv(y + 0.22), [(0, 0.34), (0.3, 0.44), (0.7, 0.44), (1, 0.34)], 14)
            spun(q, "Ivory", c + yv(y + 0.32), c + yv(y + 0.7), [(0, 0.34), (0.3, 0.42), (0.7, 0.42), (1, 0.34)], 14)
    for y, R in ((4.6, 2.05), (7.6, 1.95), (11.6, 1.95)):
        tube(q, "Hardware", [(y, 0.35), (y, 1.4), (y + 0.3, 1.4), (y + 0.3, 0.35)], 36)
        ring_(q, "Gold", y - 0.05, y + 0.35, 1.68, R, 0.1, 36)
        ring_(q, "Primary", y + 0.03, y + 0.27, 1.55, 1.72, 0.05, 36)
        for i in range(6):
            e, t = E2(TAU * (i + 0.5) / 6)
            spun(q, "Gold", e * 1.45 + yv(y - 0.15), e * 1.45 + yv(y + 0.45), [(0, 0.2), (0.3, 0.3), (0.7, 0.3), (1, 0.2)], 12)
            q.ball("Ivory", e * 1.45 + yv(y + 0.55), 0.17, 8)
    coil(q, "Gold", (0, 9.9, 0), (0, 11.4, 0), 0.5, 5, 0.09, 5, 10)
    # ---- four leaves of ivory edged in gold float around the barrels, long and curved like the pages of a scroll held open
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        e, t = E2(a)
        f = b.node(f"leaf{i}", e * 3.6 + yv(7.5), None, 0.03)
        c0 = e * 3.6 + yv(7.5)
        L = [e * 3.95 + yv(3.6), e * 3.4 + yv(5.6), e * 3.45 + yv(8.0), e * 4.3 + yv(10.6), e * 5.9 + yv(12.6)]
        from kit.kit import _curve

        C = _curve(L, 5)
        m = len(C) - 1
        C = [c - c0 for c in C]
        W = [0.3 + 1.7 * math.sin(math.pi * min(1, 0.1 + 0.88 * k / m)) for k in range(m + 1)]
        f.bent("Ivory", C, W, 0.2, [t] * (m + 1), 0.06)
        f.bent("Primary", [c + e * 0.16 for c in C[2:-2]], [w * 0.48 for w in W[2:-2]], 0.14, [t] * (m - 3), 0.04)
        for s in (-1, 1):
            pipe(f, "Gold", [c + t * s * w / 2 + e * 0.05 for c, w in zip(C, W)], 0.12, 6, 1)
        pipe(f, "Gold", [c + e * 0.27 for c in C[3:-3]], 0.055, 5, 1)
        for k, c in ((0, C[0]), (m, C[m])):
            f.ball("Gold", c, 0.34, 12)
        for k in (m // 4, m // 2, 3 * m // 4):
            f.slab("Gold", out_(C[k] + e * 0.2, e, t), [(-0.34, 0), (0, -0.55), (0.34, 0), (0, 0.55)], 0.16, 0.05)
            f.ball("Primary", C[k] + e * 0.42, 0.17, 8)
        ink = b.node(f"mark{i}", e * 3.6 + yv(7.5), None, 0)
        for k in range(3, m - 2, 2):
            if k in (m // 4, m // 2, 3 * m // 4):
                continue
            for s in (-1, 1):
                d = (C[k + 1] - C[k - 1]).normalized()
                nn = d.cross(t).normalized()
                nn = nn if nn.dot(e) > 0 else -nn
                glyph(ink, face(C[k] + t * s * W[k] * 0.33 + nn * 0.11, t, d, nn), 0.32, 0.44)
    # six loose tablets have left the drum and circle it
    for i in range(6):
        a = TAU * i / 6 + 0.5
        e, t = E2(a)
        y = (-5.6, 0.2, -2.8)[i % 3]
        c = e * 5.05 + yv(y)
        s_ = b.node(f"page{i}", c, None, 0.03)
        f = face((0, 0, 0), t, (0, 1, 0), e)
        h = 1.6 - 0.25 * (i % 2)
        s_.slab("Gold", f, box(-0.86, -h, 0.86, h, 0.35), 0.16, 0.05)
        s_.slab("Hardware", f @ Matrix.Translation((0, 0, 0.1)), box(-0.7, -h + 0.16, 0.7, h - 0.16, 0.25), 0.12, 0.04)
        for end in (-1, 1):
            s_.slab("Ivory", f @ Matrix.Translation((0, end * h, 0.02)), box(-0.96, -0.14, 0.96, 0.14, 0.09), 0.24, 0.06)
            s_.ball("Primary", f @ Vector((0, end * (h + 0.22), 0.12)), 0.15, 8)
        ink = b.node(f"leafink{i}", c, None, 0)
        for col in (-0.32, 0.32):
            for k in range(3):
                glyph(ink, f @ Matrix.Translation((col, -0.62 * h / 1.2 + k * 0.62 * h / 1.2, 0.23)), 0.46, 0.62)
    b.shine = dict(
        Primary=(0.55, 0.24), Secondary=(0.1, 0.4), Accent=(0.85, 0.28), Detail=(0.9, 0.24), Gold=(0.92, 0.26), Ivory=(0.08, 0.34), Copper=(0.95, 0.24)
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Wide paper ribbons with script wind around the gun. The browser draws them in its effect.
    w, dice = b.node("ribbons", (0, 0, 0), None, 0), random.Random(31)

    def held(q):
        return Vector((max(-3.9, min(3.9, q.x)), q.y, max(-3.9, min(3.9, q.z))))

    def ribbon(k, u):
        a = TAU * k / 4 + u * (2.6 + 0.3 * (k % 2))
        y = (-9.0, -4.5, -11.5, -1.5)[k] + u * (11.0, 12.0, 10.0, 10.5)[k]
        r = 4.2 + 0.8 * min(1, 2 * u) + 0.3 * math.sin(u * 7 + k)
        return held(Vector((math.cos(a) * r, y, math.sin(a) * r)))

    for k in range(4):
        spine, sides, ups = [], [], []
        for j in range(31):
            u = j / 30
            c = ribbon(k, u)
            d = (ribbon(k, min(1, u + 0.02)) - ribbon(k, max(0, u - 0.02))).normalized()
            side = d.cross(Vector((c.x, 0, c.z)).normalized()).normalized()
            side = Matrix.Rotation(0.6 * math.sin(u * 8 + k * 1.7), 3, d) @ side
            spine.append(c)
            sides.append(side)
            ups.append(d.cross(side).normalized())
        wide = [0.62 * min(1, 0.25 + 8 * j / 30) * (1 - 0.3 * j / 30) for j in range(31)]
        w.loft(
            "Ivory",
            FLAT,
            [[tuple(c + s * x * m + n * z) for x, z in ((1, 0.04), (-1, 0.04), (-1, -0.04), (1, -0.04))] for c, s, n, m in zip(spine, sides, ups, wide)],
        )
        for edge in (-1, 1):
            pipe(w, "Gold", [c + s * m * edge for c, s, m in zip(spine, sides, wide)], 0.055, 3, 1)
        for j in range(2, 29, 2):
            c, s, n, m = spine[j], sides[j], ups[j], wide[j]
            d = s.cross(n).normalized()
            for up in (-1, 1):
                f = face(c + n * up * 0.06, s, d, n * up)
                lean = dice.choice((-1, 1)) * m * 0.45
                w.slab("Primary", f, box(lean - 0.07, -0.36, lean + 0.07, 0.36), 0.04, 0.005)
                for y in (dice.uniform(0.05, 0.3), dice.uniform(-0.3, -0.05)):
                    w.slab("Primary", f @ Matrix.Translation((-lean * 0.3, y, 0)), box(-m * 0.45, -0.06, m * 0.45, 0.06), 0.04, 0.005)
    for made in w.mesh.values():
        for v in made.verts:
            v.co = held(v.co)
    # Bigger strokes of script on the loose tablets, which the plain model would lose.
    for name, _part, at, turn in list(b.nodes):
        if not name.startswith("page"):
            continue
        i = int(name[4:])
        e, t = across(TAU * i / 6 + 0.5)
        f = face((0, 0, 0), t, (0, 1, 0), e)
        ink = b.node(f"leafink{i}", at, turn, 0)
        for y in (-0.72, 0.0, 0.72):
            ink.slab("Glow", f @ Matrix.Translation((0, y, 0.23)), box(-0.56, -0.08, 0.56, 0.08), 0.08, 0.01)
            ink.slab("Glow", f @ Matrix.Translation((0.34 if y else -0.3, y + 0.1, 0.23)), box(-0.09, -0.3, 0.09, 0.3), 0.08, 0.01)
            ink.slab("Glow", f @ Matrix.Translation((-0.45 if y > 0 else 0.12 + 0.3 * y, y - 0.13, 0.23)), box(-0.09, -0.19, 0.09, 0.19), 0.08, 0.01)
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
