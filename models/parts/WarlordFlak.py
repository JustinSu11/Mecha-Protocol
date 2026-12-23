"""Warlord flak, "Vulture's Bane" (Elephant Guard): the armored head of a war elephant. Its two tusks carry two long barrels, and a lantern of burning oil lies between them. The mech is at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Warlord"
PAINTS = {
    "Primary": "#8e1a12",
    "Secondary": "#57525a",
    "Accent": "#b98232",
    "Hardware": "#161315",
    "Detail": "#b0aaa4",
    "Copper": "#c96e36",
    "Red": "#b8201a",
    "Gold": "#e9b13a",
    "Ivory": "#efe2c0",
    "Foam": "#5a2a18",
}
MESHES = {
    "Accent.HaloA": [("cage", ("Accent",))],
    "Glow.HaloA": [("oil", ("Glow",))],
    "Hardware": [("*", ("Gold",))],
    "Primary": [("*", ("Hardware", "Ivory", "Primary"))],
    "Secondary": [("*", ("Detail", "Secondary"))],
    "Accent": [("*", ("Accent", "Foam", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad855c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (4.365, 15.034, 7.055)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The oil in the lantern has a dark crust, with bright veins between its pieces.
    oil = (np.hypot(points[:, 0], points[:, 2]) < 1.8) & (abs(points[:, 1] - 4.1) < 2.6)
    g = grain(points, 1.3) * 0.65 + grain(points, 2.9) * 0.35
    hot = between(0.3, 0.46, g)[:, None]
    crust = between(0.52, 0.66, g)[:, None]
    vein = (1 - between(0.0, 0.07, abs(g - 0.47)))[:, None]
    c = (1, 0.9, 0.55) * (1 - hot) + np.array((0.95, 0.5, 0.2)) * hot
    c = c * (1 - crust) + np.array((0.32, 0.08, 0.04)) * crust
    c = c * (1 - vein) + np.array((1.0, 1.0, 0.75)) * vein
    base = np.where(oil[:, None], c, base * (1, 0.75, 0.55))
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
    b = Remake("WarlordFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main

    def yv(y):
        return Vector((0, y, 0))

    p.bevel = 0  # every plate has its own chamfer

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def tb(q, ch, x, z, prof, sides=24):
        q.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]], False)

    from kit.kit import _curve
    from kit import remake

    _spun = remake.spun

    def spun(q, ch, a, b, prof, sides=0):
        _spun(q, ch, a, b, prof, sides or (24 if max(r for _, r in prof) > 0.9 else 12))

    lug(p, (-6, -6.4, 0), (-3.4, -6.4, 0), 2.8)
    spun(p, "Secondary", (-3.8, -6.4, 0), (-2.4, -6.4, 0), [(0, 2.3), (0.5, 2.9), (1, 2.9)], 36)
    boltring(p, (-3.85, -6.4, 0), Y, Z, 2.0, 10, 0.18, 0, "Gold")
    # ---- the head: a domed iron skull, armored in rows of pointed scales that lap backwards
    STA = [(-12.6, 1.5, 1.6), (-10.8, 2.3, 2.6), (-7.5, 2.75, 3.15), (-4.0, 2.95, 3.35), (-1.2, 2.7, 3.0), (-0.2, 2.1, 2.3)]

    def half(y):
        for (y0, a0, b0), (y1, a1, b1) in zip(STA, STA[1:]):
            if y <= y1:
                k = max(0, (y - y0) / (y1 - y0))
                return a0 + (a1 - a0) * k, b0 + (b1 - b0) * k
        return STA[-1][1:]

    def sup(t, y, lift=0.0):
        a, c = half(y)
        cs, sn = math.cos(t), math.sin(t)
        e = 2 / 2.7
        return Vector((math.copysign(abs(cs) ** e, cs) * (a + lift), y, math.copysign(abs(sn) ** e, sn) * (c + lift)))

    p.loft("Hardware", F, [[tuple(sup(TAU * i / 44, y)) for i in range(44)] for y, _, _ in STA])
    rows = [(-1.5, 16, "Primary", "Gold"), (-3.95, 16, "Secondary", "Accent"), (-6.4, 16, "Primary", "Gold"), (-8.85, 14, "Secondary", "Accent")]
    for r, (y, n, ch, rim) in enumerate(rows):
        for i in range(n):
            t = TAU * (i + 0.5 * (r % 2)) / n
            o = sup(t, y, 0.3)
            tip = sup(t, y - 2.8, 0.22)
            d = (tip - o).normalized()
            ac = (sup(t + 0.08, y) - sup(t - 0.08, y)).normalized()
            w = (sup(t + TAU / n / 2, y - 0.6) - sup(t - TAU / n / 2, y - 0.6)).length * 1.04
            nn = d.cross(ac)
            nn = nn if nn.dot(Vector((o.x, 0, o.z))) > 0 else -nn
            f = face(o, ac, d, nn)
            pts = [(-w * 0.5, 0), (w * 0.5, 0), (w * 0.5, 1.9), (w * 0.28, 2.5), (0, 2.95), (-w * 0.28, 2.5), (-w * 0.5, 1.9)]
            p.slab(rim, f @ Matrix.Translation((0, 0, -0.06)), [(x, v * 1.07) for x, v in pts], 0.16, 0.03)
            p.slab(ch, f, [(x * 0.86, v) for x, v in pts], 0.3, 0.1)
            p.rivet(f, 0, 2.0, 0.27, 0.15)
            if ch == "Primary" and i % 2 == 0:
                p.slab("Gold", f @ Matrix.Translation((0, 1.15, 0.28)), [(-0.34, 0), (0, -0.55), (0.34, 0), (0, 0.55)], 0.14, 0.05)

    # a bronze hoop between the rows of scales and the brow, studded
    def hoopy(q, ch, y, lift, th):
        pipe(q, ch, [sup(TAU * i / 60, y, lift) for i in range(61)], th, 8, 1)

    hoopy(p, "Accent", -1.35, 0.55, 0.34)
    hoopy(p, "Gold", -0.75, 0.35, 0.18)
    for i in range(20):
        c = sup(TAU * (i + 0.25) / 20, -1.35, 0.8)
        e = Vector((c.x, 0, c.z)).normalized()
        spun(p, "Gold", c, c + e * 0.34, [(0, 0.3), (0.6, 0.22), (1, 0.05)], 8)
    # the mail: a fringe of iron rings at the back
    for j, (y, rr) in enumerate(((-11.55, 0.46), (-12.25, 0.42))):
        for i in range(20 - j * 4):
            t = TAU * (i + 0.5 * j) / (20 - j * 4)
            c = sup(t, y, 0.25)
            e = Vector((c.x, 0, c.z)).normalized()
            ac = e.cross(yv(1))
            u = ac if i % 2 else (ac + e).normalized()
            pipe(p, "Detail", [c + yv(math.cos(TAU * k / 8) * rr) + u * math.sin(TAU * k / 8) * rr * 0.75 for k in range(9)], 0.11, 4, 1)
    # ---- the brow plate (chanfron) that faces the lantern
    brow = [(-1.6, -2.6), (1.6, -2.6), (2.35, -1.2), (1.5, 0), (2.35, 1.2), (1.6, 2.6), (-1.6, 2.6), (-2.35, 1.2), (-1.5, 0), (-2.35, -1.2)]
    p.slab("Accent", frame((0, 0.25, 0), Z, X), [(v, u * 1.1) for u, v in brow][::-1] if False else [(z, x) for x, z in brow], 0.5, 0.14) if False else None
    p.slab("Accent", face((0, -0.25, 0), X, Z, Y), [(x * 1.08, z * 1.05) for x, z in brow], 0.35, 0.1)
    p.slab("Primary", face((0, 0.08, 0), X, Z, Y), [(x * 0.9, z * 0.92) for x, z in brow], 0.3, 0.1)
    for x, z in ((-1.3, -1.9), (1.3, -1.9), (-1.3, 1.9), (1.3, 1.9), (-1.75, 1.0), (1.75, -1.0), (1.75, 1.0), (-1.75, -1.0)):
        spun(p, "Gold", (x, 0.35, z), (x, 0.85, z), [(0, 0.3), (0.5, 0.24), (1, 0.04)], 8)
    # ---- the two tusks: thick ivory with bronze bands and a gold shoe, that carry the barrels
    tips = []
    for s in (1, -1):
        path = _curve(
            [
                Vector((1.1, -5.6, s * 3.2)),
                Vector((1.3, -2.6, s * 5.0)),
                Vector((1.3, 1.8, s * 5.95)),
                Vector((1.0, 6.4, s * 6.2)),
                Vector((0.6, 9.8, s * 5.75)),
                Vector((0.3, 12.2, s * 5.0)),
            ],
            8,
        )
        m = len(path) - 1
        rad = lambda t: 1.02 * (1 - t) ** 0.7 + 0.09
        pipe(p, "Ivory", path, rad, 18, 1)
        for k in (0.17, 0.36, 0.55, 0.74):
            i = int(k * m)
            t = (path[i + 1] - path[i - 1]).normalized()
            c = path[i]
            rr = rad(k)
            spun(p, "Accent", c - t * 0.38, c + t * 0.38, [(0, rr * 1.04), (0.15, rr * 1.2), (0.85, rr * 1.2), (1, rr * 1.04)], 20)
            for e_ in (-0.4, 0.4):
                spun(p, "Gold", c + t * (e_ - 0.07), c + t * (e_ + 0.07), [(0, rr * 1.14), (0.5, rr * 1.25), (1, rr * 1.14)], 20)
        i = int(0.88 * m)
        t = (path[-1] - path[i]).normalized()
        spun(p, "Gold", path[i], path[-1] + t * 0.9, [(0, rad(0.88) * 1.2), (0.1, rad(0.88) * 1.3), (0.55, 0.26), (1, 0.02)], 16)
        # the socket the tusk grows from
        c = path[0]
        t = (path[3] - path[0]).normalized()
        spun(p, "Accent", c - t * 0.7, c + t * 1.5, [(0, 1.0), (0.2, 1.45), (0.75, 1.35), (1, 1.15)], 24)
        spun(p, "Gold", c + t * 1.4, c + t * 1.75, [(0, 1.3), (0.5, 1.35), (1, 1.1)], 24)
    # ---- the guns
    for s in (1, -1):
        z = s * 3.5
        tb(p, "Hardware", 0, z, [(-2.4, 0.6), (-2.4, 1.15), (-1.8, 1.4), (0.6, 1.4), (1.1, 1.1), (1.1, 0.6)])
        tb(p, "Primary", 0, z, [(-1.5, 1.3), (-1.5, 1.55), (-1.35, 1.62), (-0.2, 1.62), (-0.05, 1.5), (-0.05, 1.3)], 8)
        boltring(p, (0, 1.12, z), X, Z, 0.95, 8, 0.12, 0, "Gold")
        tb(p, "Hardware", 0, z, [(1.0, 0.25), (1.0, 0.58), (13.0, 0.42), (13.0, 0.25)])
        spring(p, (0, 1.3, z), (0, 5.4, z), 0.78, 8, 0.15, "Accent", None)
        for y, ch in ((5.35, "Primary"),):
            tb(p, ch, 0, z, [(y, 0.45), (y, 1.0), (y + 0.1, 1.08), (y + 0.8, 1.08), (y + 0.9, 0.98), (y + 0.9, 0.45)])
            hoopz = [tb(p, "Gold", 0, z, [(y + k, 1.02), (y + k, 1.18), (y + k + 0.14, 1.18), (y + k + 0.14, 1.02)]) for k in (0.04, 0.7)]
        # the strap that ties barrel to tusk
        for y in (5.8, 8.6):
            tz = s * (6.15 if y < 7 else 5.95)
            tx = 1.1 if y < 7 else 0.75
            p.slab(
                "Accent",
                face((-0.02, y, (z + tz) / 2), X, Z, Y),
                [(-0.35, -abs(tz - z) / 2), (0.35, -abs(tz - z) / 2), (tx + 0.3, abs(tz - z) / 2), (tx - 0.3, abs(tz - z) / 2)]
                if s > 0
                else [(tx - 0.3, -abs(tz - z) / 2), (tx + 0.3, -abs(tz - z) / 2), (0.35, abs(tz - z) / 2), (-0.35, abs(tz - z) / 2)],
                0.36,
                0.08,
            )
            p.bolt(face((tx * 0.6, y + 0.36, (z + tz) / 2), X, Z, Y), 0, 0, 0, 0.2, "Gold")
        tb(p, "Accent", 0, z, [(8.35, 0.4), (8.35, 0.8), (8.85, 0.8), (8.85, 0.4)])
        for i in range(5):
            y = 9.4 + i * 0.36
            tb(p, "Detail" if i % 2 == 0 else "Hardware", 0, z, [(y, 0.42), (y, 0.7), (y + 0.2, 0.7), (y + 0.2, 0.42)])
        tb(p, "Primary", 0, z, [(11.35, 0.4), (11.35, 0.72), (11.45, 0.78), (12.0, 0.78), (12.1, 0.68), (12.1, 0.4)])
        tb(p, "Gold", 0, z, [(12.1, 0.42), (12.1, 0.66), (12.4, 0.66), (12.4, 0.42)])
        # the flash cone: a bronze bell mouth with a scalloped lip
        tb(p, "Hardware", 0, z, [(12.3, 0.45), (12.3, 0.62), (14.7, 1.38), (15.0, 1.38), (15.0, 1.18), (12.8, 0.34)])
        tb(p, "Accent", 0, z, [(12.9, 0.78), (12.9, 0.9), (13.2, 1.0), (13.3, 0.86)])
        tb(p, "Accent", 0, z, [(14.35, 1.22), (14.35, 1.46), (14.65, 1.6), (15.03, 1.55), (15.03, 1.34)])
        for i in range(10):
            a = TAU * i / 10
            u = Vector((math.cos(a), 0, math.sin(a)))
            ac = u.cross(yv(1))
            p.slab("Gold", face(Vector((0, 14.4, z)) + u * 1.44, ac, -yv(1), u), [(-0.3, 0), (0.3, 0), (0.22, 0.55), (0, 0.95), (-0.22, 0.55)], 0.17, 0.04)
        tips.append([0, 15.0, z])
        # a breech handle
        pipe(p, "Detail", [(1.3, -0.9, z), (2.3, -0.9, z), (2.55, -1.5, z)], 0.14, 8, 1)
        spun(p, "Gold", (2.55, -1.3, z), (2.55, -2.1, z), [(0, 0.2), (0.4, 0.32), (1, 0.24)], 10)
    # ---- four great shells strapped on the outer side by the brow, noses up and down by turns, to feed both guns
    for z in (0.95, -0.95):
        p.slab("Foam", frame((3.3, -3.1, z), Y, Z), box(-2.15, -0.3, 2.15, 0.3, 0.1), 0.42, 0.08)
        for i in range(6):
            p.rivet(face((3.73, -4.9 + i * 0.72, z), Y, Z, X), 0, 0, 0, 0.12)
    for i in range(4):
        y = -4.55 + i * 0.98
        u = 1 if i % 2 == 0 else -1
        o = Vector((3.75, y, -1.75 * u))
        d = Vector((0, 0, u))
        spun(p, "Gold", o, o + d * 2.35, [(0, 0.34), (0.04, 0.44), (0.08, 0.34), (0.12, 0.42), (0.85, 0.39), (1, 0.28)], 16)
        spun(p, "Copper", o + d * 2.32, o + d * 2.6, [(0, 0.36), (1, 0.36)], 16)
        spun(p, "Hardware", o + d * 2.58, o + d * 3.6, [(0, 0.31), (0.35, 0.28), (0.75, 0.16), (1, 0.03)], 16)
        for zz in (0.95, -0.95):
            pipe(p, "Foam", [(3.5, y - 0.43, zz), (4.05, y - 0.3, zz), (4.24, y, zz), (4.05, y + 0.3, zz), (3.5, y + 0.43, zz)], 0.14, 6, 2)
    for s in (1, -1):
        pipe(p, "Foam", [(3.4, -1.3, s * 1.7), (3.3, 0.1, s * 2.6), (2.4, -0.3, s * 3.3), (1.3, -1.0, s * 3.5)], 0.24, 8, 4)
    # ---- the lantern of oil: two bronze bowls face each other between the barrels, joined by bars
    L0, L1 = 0.6, 7.6
    spun(p, "Accent", yv(L0), yv(L0 + 1.3), [(0, 0.9), (0.3, 1.6), (0.7, 2.15), (1, 2.3), (1, 1.95), (0.5, 1.4), (0, 0.9)], 36)
    spun(p, "Accent", yv(L1), yv(L1 - 1.3), [(0, 0.9), (0.3, 1.6), (0.7, 2.15), (1, 2.3), (1, 1.95), (0.5, 1.4), (0, 0.9)], 36)
    for y in (L0 + 1.28, L1 - 1.28):
        pipe(p, "Gold", [(math.cos(TAU * i / 40) * 2.28, y, math.sin(TAU * i / 40) * 2.28) for i in range(41)], 0.17, 8, 1)
    for y, k in ((L0 + 0.55, 1.95), (L1 - 0.55, 1.95)):
        for i in range(10):
            a = TAU * i / 10
            spun(p, "Gold", (math.cos(a) * 1.75, y, math.sin(a) * 1.75), (math.cos(a) * 2.25, y, math.sin(a) * 2.25), [(0, 0.24), (1, 0.06)], 8)
    spun(p, "Gold", yv(L1), yv(L1 + 0.5), [(0, 1.0), (1, 0.8)], 24)
    spun(p, "Accent", yv(L1 + 0.45), yv(L1 + 1.6), [(0, 0.45), (0.3, 0.7), (0.7, 0.45), (1, 0.08)], 16)
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        u = Vector((math.cos(a), 0, math.sin(a)))
        pipe(p, "Hardware", [u * 2.05 + yv(L0 + 1.1), u * 2.45 + yv((L0 + L1) / 2), u * 2.05 + yv(L1 - 1.1)], 0.2, 8, 8)
        spun(p, "Gold", u * 2.3 + yv((L0 + L1) / 2), u * 2.75 + yv((L0 + L1) / 2), [(0, 0.32), (0.6, 0.26), (1, 0.05)], 8)
    cg = b.node("cage", (0, (L0 + L1) / 2, 0), None, 0)
    for y in (-1.35, 0, 1.35):
        rr = 2.0 if y == 0 else 1.85
        pipe(cg, "Accent", [(math.cos(TAU * i / 32) * rr, y, math.sin(TAU * i / 32) * rr) for i in range(33)], 0.12, 6, 1)
    for i in range(6):
        a = TAU * i / 6
        u = Vector((math.cos(a), 0, math.sin(a)))
        pipe(cg, "Accent", [u * 1.8 + yv(-2.0), u * 2.0 + yv(0), u * 1.8 + yv(2.0)], 0.1, 6, 5)
    oil = b.node("oil", (0, (L0 + L1) / 2, 0), None, 0)
    spun(oil, "Glow", (0, -2.5, 0), (0, 2.5, 0), [(0, 0.9), (0.2, 1.5), (0.5, 1.68), (0.8, 1.5), (1, 0.9)], 36)
    # the lantern hangs from the brow and from both breeches
    tb(p, "Hardware", 0, 0, [(0.0, 0.5), (0.0, 1.1), (0.8, 1.0), (0.8, 0.5)])
    for s in (1, -1):
        for x in (-0.8, 0.8):
            pipe(p, "Hardware", [(x, L0 + 0.5, s * 1.55), (x * 0.6, L0 + 0.2, s * 2.5), (x * 0.5, -0.2, s * 2.6)], 0.2, 8, 4)
    # ---- the tail: a bronze finial and two braided ropes
    spun(p, "Accent", yv(-12.4), yv(-13.3), [(0, 1.7), (0.6, 1.5), (1, 0.9)], 24)
    spun(p, "Gold", yv(-13.25), yv(-13.75), [(0, 0.5), (0.5, 0.85), (1, 0.5)], 20)
    spun(p, "Accent", yv(-13.7), yv(-15.0), [(0, 0.35), (0.4, 0.55), (1, 0.03)], 12)
    for s in (1, -1):
        pipe(p, "Foam", [(1.0, -12.3, s * 1.0), (1.8, -13.5, s * 1.7), (2.1, -12.3, s * 2.6), (1.7, -10.4, s * 2.9)], 0.22, 8, 4)
        for x in (-0.6, 0.6):
            spun(p, "Gold", (x * 2.2, -13.6, s * 2.3), (x * 2.2, -14.6, s * 2.5), [(0, 0.18), (0.3, 0.38), (1, 0.5)], 14) if x > 0 else None
    b.spots["tips"] = tips
    b.spots["lamp"] = [0, (L0 + L1) / 2, 0]
    b.shine = dict(
        Primary=(0.35, 0.36),
        Secondary=(0.85, 0.36),
        Accent=(0.9, 0.32),
        Detail=(0.9, 0.28),
        Gold=(0.95, 0.24),
        Ivory=(0.05, 0.4),
        Copper=(0.95, 0.32),
        Hardware=(0.6, 0.5),
        Foam=(0.05, 0.75),
    )
    chips(p, 30, 3, "Primary", 0.7)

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
