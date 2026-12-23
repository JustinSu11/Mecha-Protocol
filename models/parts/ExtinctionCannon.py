"""Dinosaur Killer. The loaded round is a real iron meteorite, held in the four tongs of a forging manipulator. The barrel's heat-tile armor floats on its heat. Mech at -x, muzzle at +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Extinction"
PAINTS = {
    "Primary": "#ddd3c0",
    "Secondary": "#2c2a30",
    "Accent": "#a11d12",
    "Hardware": "#131316",
    "Detail": "#a9abb0",
    "Copper": "#c46a2c",
    "Red": "#c4261d",
    "Gold": "#e8a92e",
    "Ivory": "#f4eee0",
    "Rock": "#4a403c",
}
MESHES = {
    "Glow.HaloA": [("meteor", ("Glow",))],
    "Detail.HaloA": [("meteor", ("Rock",))],
    "Glow": [("*", ("Glow",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Secondary", "Hardware", "Primary"))],
    "Accent": [("*", ("Gold", "Accent", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8a51"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "plate00": ((0.092, 0.0, 0.092), (0.0, -0.0, 0.0)),
    "plate01": ((-0.126, 0.0, 0.126), (0.0, -0.0, 0.0)),
    "plate02": ((-0.151, 0.0, -0.151), (0.0, -0.0, 0.0)),
    "plate03": ((0.162, 0.0, -0.162), (0.0, -0.0, 0.0)),
    "plate10": ((0.041, 0.0, 0.041), (0.0, -0.0, 0.0)),
    "plate11": ((-0.071, 0.0, 0.071), (0.0, -0.0, 0.0)),
    "plate12": ((-0.106, 0.0, -0.106), (0.0, -0.0, 0.0)),
    "plate13": ((0.138, 0.0, -0.138), (0.0, -0.0, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (5.703, 18.256, 6.197)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The heart of the meteorite is white-yellow in places and deep orange elsewhere.
    hot = between(0.35, 0.65, grain(points, 0.45))[:, None]
    base = base * ((1, 0.68, 0.45) + hot * (0, 0.5, 1.0))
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

    b = Remake("ExtinctionCannon", (12, 36, 12), PAINTS, MESHES)
    p = b.main
    R = random.Random(21)
    V3 = Vector
    AX = along((0, 0, 0), (0, 1, 0))
    _inv = AX.to_3x3().inverted()

    def E(a):
        a = math.radians(a)
        return V3((math.cos(a), 0, math.sin(a))), V3((-math.sin(a), 0, math.cos(a)))

    def P(a, r, y):
        e, t = E(a)
        return e * r + yv(y)

    def A(a):
        c = _inv @ E(a)[0]
        return math.atan2(c.y, c.x)

    def seg(q, ch, a, h, r0, r1, y0, y1, c=0.12, n=8):
        """A thick curved plate around the barrel: centred at angle a (degrees), h degrees to each side."""
        m = A(a)
        arc(q, ch, AX, r0, r1, m - math.radians(h), m + math.radians(h), y0, y1, c, n)

    def pl(q, ch, a, r, y, w, l, d, c=0.1):
        e, t = E(a)
        q.slab(ch, face(e * r + yv(y), t, yv(1), e), box(-w / 2, -l / 2, w / 2, l / 2, min(w, l) * 0.16), d, c)

    def bolt_(q, a, r, y, s=0.22, dt=0.0, ch="Detail"):
        e, t = E(a)
        q.bolt(face(e * r + yv(y) + t * dt, t, yv(1), e), 0, 0, 0, s, ch)

    def tiles(q, a, h, r, y0, y1, nw, nl, seed):
        """Ceramic heat tiles on a plate, like a shuttle's belly: gaps between them, a few scorched black."""
        d = random.Random(seed)
        L = (y1 - y0) / nl
        W = math.radians(2 * h) * r / nw
        for i in range(nw):
            for j in range(nl):
                aa = a - h + 2 * h * (i + 0.5) / nw
                k = d.random()
                pl(
                    q,
                    "Secondary" if k < (0.55 if j == 0 else 0.05) else "Primary",
                    aa,
                    r,
                    y0 + L * (j + 0.5),
                    W - 0.12,
                    L - 0.12,
                    0.22 + 0.06 * d.random(),
                    0.05,
                )

    # ---------- the meteorite: a craggy dark iron rock, split into plates; a hot heart shows in the splits between them
    from mathutils import noise as mnoise

    mt = b.node("meteor", (0, -8.2, 0), None, 0)

    def rd():
        return V3((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()

    def fib(n):
        return [
            V3((math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z))
            for i, z in ((i, 1 - (2 * i + 1) / n) for i in range(n))
        ]

    seeds = [(d + rd() * 0.2).normalized() for d in fib(19)]
    lift = [R.uniform(-0.09, 0.11) for _ in seeds]
    tilt = [rd() * 0.16 for _ in seeds]
    dents = [(rd(), R.uniform(0.22, 0.34), R.uniform(0.1, 0.2)) for _ in range(9)] + [(rd(), R.uniform(0.05, 0.09), R.uniform(0.12, 0.22)) for _ in range(40)]

    def shape(d):
        near = sorted(range(len(seeds)), key=lambda i: (d - seeds[i]).length)[:2]
        i, j = near
        edge = (d - seeds[j]).length - (d - seeds[i]).length
        k = 1.0 + 0.07 * math.sin(d.x * 2.3 + d.z * 1.7) + 0.05 * math.sin(d.y * 4.1 + 1) + 0.035 * math.sin(d.x * 9 + d.y * 7) * math.sin(d.z * 8 - d.x * 5)
        heart = k
        k += lift[i] + (d - seeds[i]).dot(tilt[i])
        for n, deep, wide in dents:
            x = (d - n).length / wide
            if x < 1:
                k -= deep * (1 - x * x) ** 0.7
        open_ = 0.5 + 0.5 * math.sin(d.x * 3.1 - d.y * 2.2 + d.z * 2.7)
        n1 = mnoise.noise(d * 3.2)
        n2 = mnoise.noise(d * 7.5 + V3((5, 2, 9)))
        k += 0.16 * (abs(n1) - 0.25) + 0.09 * (abs(n2) - 0.25)
        g = max(0.0, 1 - edge / (0.07 + 0.085 * open_))
        k = k * (1 - min(1, g * 1.5)) + (heart - 0.2) * min(1, g * 1.5)
        return k, heart - 0.11

    def lump(mesh, sub, f):
        for v in bmesh.ops.create_icosphere(mesh, subdivisions=sub, radius=1)["verts"]:
            d = v.co.normalized()
            k = f(d)
            v.co = V3((d.x * 4.8 * k, d.y * 5.1 * k, d.z * 4.85 * k))

    lump(mt.mesh["Rock"], 5, lambda d: shape(d)[0])
    lump(mt.mesh["Glow"], 4, lambda d: shape(d)[1])
    # ---------- the breech: an anvil block with a ram that seats the rock
    spun(p, "Hardware", yv(-17.4), yv(-14.0), [(0, 2.6), (0.1, 3.3), (0.8, 3.5), (1, 3.1)], 40)
    spun(p, "Secondary", yv(-17.0), yv(-14.4), [(0, 3.4), (0.14, 3.9), (0.86, 3.9), (1, 3.4)], 8)
    for i in range(8):
        a = 45 * i + 22.5
        pl(p, "Primary", a, 3.55, -15.7, 2.1, 1.9, 0.42)
        pl(p, "Accent", a, 3.95, -15.7, 0.5, 1.7, 0.2, 0.05)
        for dt in (-0.7, 0.7):
            for y in (-16.3, -15.1):
                bolt_(p, a, 3.96, y, 0.17, dt)
    hoop(p, "Gold", -17.3, -16.9, 2.8, 3.75, 0.12, 40)
    hoop(p, "Gold", -14.45, -14.05, 2.8, 3.75, 0.12, 40)
    spun(p, "Hardware", yv(-18.2), yv(-17.3), [(0, 0.9), (0.2, 1.5), (1, 2.5)], 32)
    spun(p, "Copper", yv(-18.25), yv(-17.9), [(0, 0.4), (1, 1.15)], 28)
    for i in range(6):
        e, t = E(60 * i)
        spun(p, "Detail", e * 2.15 + yv(-18.2), e * 2.15 + yv(-17.0), [(0, 0.25), (0.2, 0.42), (1, 0.42)], 12)
        spun(p, "Gold", e * 2.15 + yv(-18.25), e * 2.15 + yv(-18.0), [(0, 0.2), (1, 0.26)], 6)
    # the ram and its dish against the rock
    spun(p, "Detail", yv(-14.0), yv(-13.1), [(0, 1.3), (1, 1.3)], 28)
    spun(p, "Hardware", yv(-13.4), yv(-12.2), [(0, 1.7), (0.3, 2.1), (0.6, 2.8), (1, 2.9)], 36)
    hoop(p, "Accent", -13.0, -12.7, 2.0, 2.85, 0.06, 36)
    # ---------- the four tongs: shoulder, elbow drum, a long forearm with tiles, and a toothed jaw that bites the rock
    for i, a in enumerate((45, 135, 225, 315)):
        e, t = E(a)
        S = P(a, 3.2, -14.6)
        El = P(a, 6.15, -11.7)
        W = P(a, 6.05, -5.8)
        J = P(a, 4.9, -3.4)
        fr = lambda u, v_: face(
            (u + v_) / 2, t, (v_ - u).normalized(), (v_ - u).normalized().cross(t) * (1 if (v_ - u).normalized().cross(t).dot(e) > 0 else -1)
        )
        for u, v_, wd, th in ((S, El, 1.25, 0.85), (El, W, 1.45, 0.8), (W, J, 1.25, 0.7)):
            L = (v_ - u).length
            f = fr(u, v_)
            p.slab("Hardware", f @ Matrix.Translation((0, 0, -th / 2)), box(-wd / 2, -L / 2 - 0.25, wd / 2, L / 2 + 0.25, 0.3), th, 0.14)
        f = fr(El, W)
        L = (W - El).length
        for k in range(3):
            p.slab("Primary", f @ Matrix.Translation((0, -L / 2 + (k + 0.5) * L / 3, 0.36)), box(-0.82, -L / 6 + 0.08, 0.82, L / 6 - 0.08, 0.2), 0.3, 0.08)
            [p.bolt(f @ Matrix.Translation((s * 0.55, -L / 2 + (k + 0.5) * L / 3, 0.68)), 0, 0, 0, 0.16) for s in (-1, 1)]
        p.slab("Gold", f @ Matrix.Translation((0, 0, 0.66)), box(-0.12, -L / 2 + 0.3, 0.12, L / 2 - 0.3, 0.04), 0.1, 0.02)
        for at, rr in ((El, 1.0), (W, 0.9), (S, 0.95)):
            spun(p, "Detail", at - t * 0.95, at + t * 0.95, [(0, rr * 0.6), (0.08, rr * 0.85), (0.92, rr * 0.85), (1, rr * 0.6)], 20)
            spun(p, "Accent", at - t * 1.08, at + t * 1.08, [(0, rr * 0.25), (0.04, rr * 0.5), (0.96, rr * 0.5), (1, rr * 0.25)], 16)
            spun(p, "Gold", at - t * 1.2, at + t * 1.2, [(0, 0.18), (1, 0.18)], 6)
        # jaw: a block with three blunt teeth that press on the meteorite
        p.horn("Hardware", [J, P(a, 4.1, -3.8), P(a, 3.5, -4.9)], [0.75, 0.62, 0.34], 6, 1.0, t)
        p.horn("Gold", [P(a, 3.85, -4.2), P(a, 3.35, -5.3)], [0.3, 0.05], 6)
        for s in (-0.6, 0.6):
            p.horn("Detail", [J + t * s, P(a, 3.65, -4.5) + t * s * 1.3], [0.3, 0.05], 6)
        p.piston(P(a, 3.9, -16.2), P(a, 5.9, -12.6), 0.42, 0.4)
        pipe(p, "Copper", [P(a + 12, 3.8, -14.4), P(a + 9, 5.6, -12.4), P(a + 7, 6.3, -9.5), P(a + 9, 5.9, -6.6), P(a + 14, 4.1, -2.0)], 0.2, 8, 5)
    # ---------- the collar: the mouth that the rock is rammed into, narrow, so the rock shows around it
    tube(p, "Hardware", [(-2.6, 2.4), (-2.6, 3.2), (-2.0, 3.85), (0.3, 3.75), (0.8, 3.0), (0.8, 1.7), (-0.6, 1.6), (-2.0, 2.4)], 40)
    for i in range(8):
        a = 45 * i + 22.5
        seg(p, "Primary", a, 19.5, 3.7, 4.15, -1.7, -0.2, 0.12)
        seg(p, "Accent", a, 14, 4.05, 4.3, -1.25, -0.65, 0.06, 6)
        for s in (-0.65, 0.65):
            for y in (-1.45, -0.45):
                bolt_(p, a, 4.16, y, 0.15, s)
        pl(p, "Hardware", a + 22.5, 3.8, -0.95, 0.5, 2.0, 0.38, 0.08)
        bolt_(p, a + 22.5, 4.19, -0.95, 0.22, 0, "Gold")
    hoop(p, "Gold", -2.35, -1.85, 3.0, 4.05, 0.14, 48)
    hoop(p, "Gold", -0.15, 0.35, 3.0, 4.0, 0.12, 48)
    lip = b.node("lip", (0, 0, 0), None, 0)
    tube(lip, "Glow", [(-2.66, 2.45), (-2.72, 2.75), (-2.66, 3.1)], 48)
    # ---------- the barrel: one solid dark tube with stepped hoops, and a thick round muzzle around a dark bore
    tube(
        p,
        "Hardware",
        [
            (0.6, 1.5),
            (0.6, 2.95),
            (3.0, 2.95),
            (3.2, 2.8),
            (13.2, 2.7),
            (13.8, 3.7),
            (14.5, 4.55),
            (17.3, 4.7),
            (17.8, 4.4),
            (18.0, 3.9),
            (18.0, 2.6),
            (17.6, 2.3),
            (6.0, 2.05),
            (6.0, 1.5),
        ],
        48,
    )
    tube(p, "Secondary", [(6.02, 0.02), (6.02, 2.1)], 32)
    co = b.node("coils", (0, 0, 0), None, 0)
    for y in (1.05, 7.3, 13.55):  # thin hot seams between paired clamp rings
        hoop(co, "Glow", y, y + 0.24, 2.6, 3.0 if y < 2 else 2.82, 0.04, 40)
        hoop(p, "Secondary", y - 0.4, y - 0.02, 2.6, 3.2 if y < 2 else 3.05, 0.09, 40)
        hoop(p, "Secondary", y + 0.26, y + 0.64, 2.6, 3.2 if y < 2 else 3.05, 0.09, 40)
    hoop(p, "Gold", 13.75, 14.3, 3.4, 4.45, 0.14, 56)
    hoop(p, "Accent", 15.0, 16.0, 4.2, 4.97, 0.16, 56)
    hoop(p, "Gold", 16.95, 17.45, 4.2, 4.95, 0.14, 56)
    hoop(p, "Detail", 17.9, 18.14, 2.7, 3.25, 0.06, 48)
    boltring(p, yv(18.0), Z, X, 3.6, 12, 0.24)
    for i in range(12):
        a = 30 * i + 15
        bolt_(p, a, 4.98, 15.5, 0.22)
        pl(p, "Hardware", a, 4.72, 16.5, 0.8, 0.6, 0.22, 0.06)
    # small work on the tube and the muzzle: recoil slides in the gaps, rivet rows, and vents in the muzzle face
    for a in (0, 90, 180, 270):
        for y0, y1 in ((2.3, 6.6), (8.6, 12.9)):
            for y in (y0 + 0.35, y0 + 1.05, y1 - 1.05, y1 - 0.35):
                for dt in (-0.75, 0.75):
                    bolt_(p, a, 2.76, y, 0.17, dt)
            pl(p, "Secondary", a, 2.82, y0 + 0.7, 1.2, 0.34, 0.34, 0.06)
            pl(p, "Secondary", a, 2.82, y1 - 0.7, 1.2, 0.34, 0.34, 0.06)
    for i in range(12):
        a = 30 * i
        e, t = E(a)
        p.slab("Gold", face(e * 3.62 + yv(18.02), t, e, yv(1)), box(-0.14, -0.55, 0.14, 0.55, 0.05), 0.1, 0.02) if i % 3 == 0 else None
        seg(p, "Secondary", a + 15, 9, 4.6, 4.86, 14.45, 14.95, 0.05, 4)
    # ---------- the armor: two rows of four long flat plates with heat tiles, lying along the barrel and floating just off it
    b.spots["plates"] = []
    for ring_i, (y0, y1) in enumerate(((2.2, 6.75), (8.45, 13.0))):
        for k, a in enumerate((45, 135, 225, 315)):
            n = f"plate{ring_i}{k}"
            q = b.node(n, (0, 0, 0), None, 0.0)
            b.spots["plates"].append([n, a, ring_i])
            r, h = 3.4, 21
            seg(q, "Secondary", a, h, r, r + 0.34, y0, y1, 0.1, 10)
            seg(q, "Gold", a, h + 1.0, r + 0.02, r + 0.48, y0 - 0.1, y0 + 0.26, 0.05, 10)
            seg(q, "Gold", a, h + 1.0, r + 0.02, r + 0.48, y1 - 0.26, y1 + 0.1, 0.05, 10)
            tiles(q, a, h - 3, r + 0.34, y0 + 0.34, y1 - 0.34, 2, 3, 30 + ring_i * 4 + k)
            for s in (-1, 1):
                seg(q, "Accent", a + s * (h - 0.5), 3.0, r - 0.06, r + 0.62, y0 + 0.25, y1 - 0.25, 0.08, 3)
                for y in (y0 + 0.8, (y0 + y1) / 2, y1 - 0.8):
                    bolt_(q, a + s * (h - 0.5), r + 0.64, y, 0.17)
            seg(q, "Glow", a, h * 0.7, r - 0.08, r + 0.02, y0 + 0.9, y0 + 1.15, 0.02, 8)
            seg(q, "Glow", a, h * 0.7, r - 0.08, r + 0.02, y1 - 1.15, y1 - 0.9, 0.02, 8)
        for a in (0, 90, 180, 270):  # the hardware in the gaps
            pl(p, "Gold", a, 2.86, (y0 + y1) / 2, 0.8, 0.5, 0.3, 0.07)
            pipe(p, "Copper", [P(a, 2.88, y0 + 0.4), P(a, 2.88, y1 - 0.4)], 0.18, 8, 1)
    # ---------- the bearing on the mech's side, at the breech
    p.slab("Hardware", face((-3.4, -15.7, 0), -V3(Y), Z, -V3(X)), box(-1.8, -2.6, 1.8, 2.6, 0.8), 1.0, 0.2)
    lug(p, (-6.1, -15.4, 0), (-3.6, -15.4, 0), 2.8)
    chips(p, 20, 8, "Accent", 0.6)
    b.shine = dict(
        Primary=(0.15, 0.42),
        Secondary=(0.65, 0.42),
        Accent=(0.3, 0.4),
        Hardware=(0.75, 0.4),
        Detail=(0.92, 0.26),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.9, 0.28),
        Ivory=(0.1, 0.4),
        Rock=(0.35, 0.62),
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
