"""Ash Rain: barrels burnt to charcoal, still hot inside; the shrouds and the furnace armor break off and float. Refs: saddle drum magazine (MG 15), Lewis gun cooling shroud, charred timber (yakisugi)

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Extinction"
PAINTS = {
    "Primary": "#4f4945",
    "Secondary": "#1f1b19",
    "Accent": "#e8620c",
    "Hardware": "#121112",
    "Detail": "#8f867d",
    "Copper": "#c9783c",
    "Gold": "#d8a24a",
    "Ivory": "#a89f93",
    "Rock": "#1d1a19",
}
MESHES = {
    "Detail.HaloA": [("spin", ("Accent", "Copper", "Detail", "Hardware", "Primary", "Rock", "Secondary"))],
    "Glow.HaloA": [("veins", ("Glow",)), ("bores", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary", "Accent", "Gold"))],
    "Secondary": [("*", ("Secondary", "Hardware"))],
    "Detail": [("*", ("Detail", "Copper", "Ivory"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad9763"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "plate0": ((2.98, -4.1, 2.173), (-0.1487, 0.0153, 0.2047)),
    "plate1": ((-1.174, -4.162, 3.288), (-0.2115, -0.0073, -0.0687)),
    "plate2": ((-3.442, -3.994, -0.006), (0.0004, -0.0, -0.2268)),
    "plate3": ((-1.089, -4.22, -3.335), (0.1671, 0.0045, -0.0537)),
    "plate4": ((2.994, -4.001, -2.168), (0.143, -0.0142, 0.1981)),
    "plate5": ((1.092, -0.95, 3.338), (0.1295, 0.0027, -0.0417)),
    "plate6": ((-2.726, -0.913, 1.973), (0.1624, -0.0184, 0.2253)),
    "plate7": ((-2.875, -0.827, -2.096), (-0.0944, 0.0061, 0.1297)),
    "plate8": ((1.113, -1.012, -3.265), (-0.2138, -0.0074, -0.0694)),
    "plate9": ((3.408, -0.782, 0.006), (0.0004, 0.0001, -0.2485)),
    "shroud0": ((1.455, 3.951, 2.537), (0.249, 0.0178, -0.1418)),
    "shroud1": ((-3.094, 3.672, -0.009), (-0.0008, 0.0001, 0.2788)),
    "shroud2": ((1.515, 4.089, -2.607), (-0.3118, -0.0282, -0.1792)),
    "shroud3": ((-1.618, 7.021, 2.766), (0.1099, -0.0035, 0.0642)),
    "shroud4": ((-1.57, 7.003, -2.754), (-0.0991, 0.0028, 0.0564)),
    "shroud5": ((3.219, 7.447, 0.019), (0.0015, 0.0002, -0.2662)),
    "shroud6": ((2.455, 9.893, 3.058), (0.1281, 0.0065, -0.1016)),
    "shroud7": ((-2.381, 10.009, -3.001), (-0.1842, 0.0135, 0.1458)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (4.008, 14.125, 4.474)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Cracks from yellow to deep red, and the bed of embers under them is deep red.
    far = between(1.0, 13.0, points[:, 1])
    way = np.clip(1.5 * grain(points, 1.1) - 0.65 + 0.5 * far, 0, 1)
    base = np.stack([np.interp(way, (0, 0.5, 1), c) for c in ((1, 0.95, 0.5), (1, 0.48, 0.08), (0.6, 0.08, 0.04))], 1)
    bed = (points[:, 1] < 0.5) & (np.hypot(points[:, 0], points[:, 2]) < 2.52)
    warm = between(0.35, 0.72, grain(points, 1.3))[:, None]
    base = np.where(bed[:, None], (0.34, 0.025, 0.02) + warm * (0.66, 0.36, 0.02), base)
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
    X_ = lambda v: Vector((v, 0, 0))
    b = Remake("ExtinctionMachineGun", (8, 28, 8), PAINTS, MESHES)
    p = b.main

    def ring_(q, ch, y0, y1, r0, r1, c=0.12, sides=40):
        hoop(q, ch, y0, y1, r0, r1, c, sides)

    def out_(o, e, t, ahead=(0, 1, 0)):
        return face(o, t, ahead, e)

    rnd_ = random.Random(11)

    def curved(q, ch, R, a0, a1, th, ya, yb, steps=9):
        """A piece of a tube wall. ya and yb give its two ragged ends for a share 0..1 of the angle."""
        rings = []
        for j in range(steps + 1):
            u = j / steps
            a = a0 + (a1 - a0) * u
            c, s = math.cos(a), math.sin(a)
            y0, y1 = ya(u), yb(u)
            rings.append(
                [(c * r, y, s * r) for r, y in ((R, y0), (R, y1), (R + th * 0.6, y1 + 0.06), (R + th, y1 - 0.1), (R + th, y0 + 0.1), (R + th * 0.6, y0 - 0.06))]
            )
        q.loft(ch, F, rings)

    def jag(y, amp, n=10):
        v = [y + rnd_.uniform(-amp, amp) for _ in range(n + 1)]
        return lambda u: v[min(n, int(u * n + 0.5))]

    def arc_edge(q, R, a0, a1, f, r=0.1, n=10, ch="Glow"):
        pipe(q, ch, [(math.cos(a0 + (a1 - a0) * j / n) * R, f(j / n), math.sin(a0 + (a1 - a0) * j / n) * R) for j in range(n + 1)], r, 6, 1)

    lug(p, (-4, -8.8, 0), (-2.2, -8.8, 0), 2.0)
    spun(p, "Accent", (-2.55, -8.8, 0), (-1.8, -8.8, 0), [(0, 1.5), (1, 1.7)], 32)
    # ---- rear: buffer with two stubby chimneys and a grip hoop
    tube(p, "Hardware", [(-13.2, 0.4), (-13.2, 1.5), (-6.0, 1.7), (-6.0, 0.4)], 32)
    ring_(p, "Primary", -13.6, -12.6, 0.5, 2.0, 0.25)
    ring_(p, "Secondary", -12.6, -12.2, 0.5, 1.75, 0.1)
    spun(p, "Hardware", yv(-14.1), yv(-13.5), [(0, 0.7), (0.35, 1.15), (1, 1.15)], 24)
    boltring(p, (0, -13.6, 0), X, Z, 1.45, 8, 0.18)
    for k in range(5):
        ring_(p, "Detail", -12.0 + k * 0.36, -11.82 + k * 0.36, 1.4, 2.0, 0.05, 32)
    for z in (1, -1):
        pipe(p, "Detail", [(1.0, -12.2, z * 1.5), (1.0, -14.0, z * 2.1), (-1.0, -14.0, z * 2.1), (-1.0, -12.2, z * 1.5)], 0.17, 8, 1)
    # ---- the saddle: two drum magazines above and below the breech, axis across the gun
    p.slab("Primary", frame((-1.4, -8.8, 0), Y, Z), box(-1.7, -1.9, 1.7, 1.9, 0.5), 2.8, 0.28)
    p.slab("Secondary", frame((1.4, -8.8, 0), Y, Z), box(-1.35, -1.5, 1.35, 1.5, 0.4), 0.35, 0.1)
    for y in (-0.75, -0.25, 0.25, 0.75):
        p.slab("Hardware", frame((1.74, -8.8 + y, 0), Y, Z), box(-0.14, -1.0, 0.14, 1.0, 0.05), 0.1, 0.02)
    for y in (-1.1, 1.1):
        for z in (-1.2, 1.2):
            p.bolt(face((1.75, -8.8 + y, z), Y, Z, X), 0, 0, 0, 0.17)
    for z in (1, -1):
        c = Vector((0, -9.3, z * 2.55))
        spun(p, "Secondary", c + X_(-1.25), c + X_(1.55), [(0, 1.35), (0.06, 1.75), (0.94, 1.75), (1, 1.6)], 40)
        for x in (-1.3, 1.45):
            spun(p, "Primary", c + X_(x - 0.17), c + X_(x + 0.17), [(0, 1.7), (0.3, 1.92), (0.7, 1.92), (1, 1.7)], 40)
        spun(p, "Primary", c + X_(1.55), c + X_(1.95), [(0, 1.2), (0.5, 1.1), (1, 0.7)], 32)
        spun(p, "Accent", c + X_(1.9), c + X_(2.2), [(0, 0.5), (0.6, 0.5), (1, 0.3)], 24)
        p.bolt(face(c + X_(2.2), Y, Z, X), 0, 0, 0, 0.25)
        for i in range(10):
            a = TAU * i / 10
            e = Vector((0, math.cos(a), math.sin(a)))
            o = c + e * 1.42 + X_(1.6)
            spun(p, "Gold", o - X_(0.2), o + X_(0.16), [(0, 0.24), (0.7, 0.24), (1, 0.16)], 12)
        for i in range(14):
            a = TAU * i / 14
            o = c + Vector((0.1, math.cos(a) * 1.78, math.sin(a) * 1.78))
            p.slab("Detail", face(o, X, (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a))), box(-0.9, -0.1, 0.9, 0.1, 0.03), 0.14, 0.03)
    # ---- the furnace: a chamber of embers, its ends are two heavy rings
    hot = b.node("hot", (0, 0, 0), None, 0)
    tube(hot, "Glow", [(-6.0, 0.5), (-6.0, 2.1), (-5.0, 2.5), (-0.4, 2.5), (0.4, 2.1), (0.4, 0.5)], 48)
    for y0, y1 in ((-6.9, -5.7), (0.2, 1.4)):
        tube(p, "Secondary", [(y0, 1.2), (y0, 2.85), (y0 + 0.25, 3.1), (y1 - 0.25, 3.1), (y1, 2.85), (y1, 1.2)], 48)
        ring_(p, "Detail", y0 - 0.08, y0 + 0.2, 2.6, 3.22, 0.08, 48)
        ring_(p, "Detail", y1 - 0.2, y1 + 0.08, 2.6, 3.22, 0.08, 48)
        for i in range(14):
            e, t = E2(TAU * (i + 0.5) / 14)
            p.bolt(out_(e * 3.1 + yv((y0 + y1) / 2), e, t), 0, 0, 0, 0.2)
    # cage bars hold the two rings, with hooks of char between
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        p.horn("Hardware", [e * 2.8 + yv(-6.0), e * 2.75 + yv(-3.8), e * 2.7 + yv(-1.8), e * 2.8 + yv(0.5)], [0.34, 0.24, 0.24, 0.34], 8)
        for y in (-4.4, -2.9, -1.4):
            spun(p, "Copper", e * 2.5 + yv(y), e * 2.5 + yv(y + 0.5), [(0, 0.28), (0.3, 0.46), (0.7, 0.46), (1, 0.28)], 12)
    for z in (1, -1):
        braid(p, [(1.9, -11.6, z * 0.9), (3.0, -9.0, z * 0.7), (3.3, -7.2, z * 1.2), (2.3, -6.3, z * 1.9)], 0.24, "Accent", "Copper")
    # ---- armor that has broken off the furnace and floats on its heat: two rows of ash plates, ragged where they split
    for row, (ya, yb, off) in enumerate(((-5.6, -2.6, 0.0), (-2.5, 0.7, 0.5))):
        for i in range(5):
            am = TAU * (i + off) / 5 + 0.63
            half = 0.40
            q = b.node(f"plate{row * 5 + i}", (math.cos(am) * 3.1, (ya + yb) / 2, math.sin(am) * 3.1), None, 0.03)
            c = Vector((math.cos(am) * 3.1, (ya + yb) / 2, math.sin(am) * 3.1))
            sub = b.main.__class__  # same kind of piece
            fa = jag(ya if row == 0 else ya + 0.1, 0.1 if row == 0 else 0.45, 6)
            fb = jag(yb, 0.45 if row == 0 else 0.1, 6)
            n0 = {ch: len(bm.verts) for ch, bm in q.mesh.items()}
            curved(q, "Primary", 2.95, am - half, am + half, 0.34, fa, fb, 6)
            curved(q, "Secondary", 3.27, am - half * 0.62, am + half * 0.62, 0.2, lambda u: ya + 0.7, lambda u: yb - 0.7, 4)
            arc_edge(q, 2.98, am - half, am + half, fb if row == 0 else fa, 0.09, 6)
            e = Vector((math.cos(am), 0, math.sin(am)))
            t = Vector((-math.sin(am), 0, math.cos(am)))
            for y in (ya + 1.1, (ya + yb) / 2, yb - 1.1):
                q.slab("Hardware", out_(e * 3.45 + yv(y), e, t), box(-0.55, -0.15, 0.55, 0.15, 0.06), 0.1, 0.02)
            for y in (ya + 0.45, yb - 0.45):
                for s in (-1, 1):
                    a = am + s * half * 0.72
                    e2 = Vector((math.cos(a), 0, math.sin(a)))
                    q.rivet(out_(e2 * 3.29 + yv(y), e2, Vector((-math.sin(a), 0, math.cos(a)))), 0, 0, 0, 0.13)
            for ch, bm in q.mesh.items():
                bm.verts.ensure_lookup_table()
                for v in bm.verts[n0[ch] :]:
                    v.co -= c
    # ---- five charred barrels, burnt to different lengths
    q = b.node("spin", (0, 0, 0), None, 0.03)
    spun(q, "Hardware", yv(0.4), yv(12.0), [(0, 0.6), (0.6, 0.5), (1, 0.2)], 16)
    L = [14.0, 13.2, 13.8, 12.5, 13.5]
    for i in range(5):
        e, t = E2(TAU * i / 5 + 0.3)
        c = e * 1.45
        y1 = L[i]
        spun(q, "Rock", c + yv(0.6), c + yv(y1 - 0.5), [(0, 0.55), (0.3, 0.55), (0.32, 0.46), (1, 0.42)], 16)
        # the burnt mouth: a ragged crown of char around a hot bore
        curved_ = [(math.cos(TAU * k / 10), math.sin(TAU * k / 10), rnd_.uniform(-0.35, 0.35)) for k in range(10)]
        q.loft(
            "Rock",
            F,
            [
                [(c.x + cx * r, y1 - 0.6 + (h if top else 0), c.z + cz * r) for cx, cz, h in curved_]
                for r, top in ((0.42, 0), (0.56, 0), (0.56, 1), (0.34, 1), (0.3, 0))
            ],
            False,
        )
        for y in (4.6, 8.6):
            spun(q, "Detail", c + yv(y), c + yv(y + 0.3), [(0, 0.45), (0.3, 0.6), (0.7, 0.6), (1, 0.45)], 16)
        for k in range(3):
            spun(q, "Copper", c + yv(1.6 + k * 0.42), c + yv(1.85 + k * 0.42), [(0, 0.55), (0.3, 0.68), (0.7, 0.68), (1, 0.55)], 14)
    g_ = b.node("bores", (0, 0, 0), None, 0)
    for i in range(5):
        e, t = E2(TAU * i / 5 + 0.3)
        spun(g_, "Glow", e * 1.45 + yv(L[i] - 0.62), e * 1.45 + yv(L[i] - 0.55), [(0, 0.34), (1, 0.3)], 14)
    for y in (3.4, 7.2, 11.2):
        tube(q, "Hardware", [(y, 0.5), (y, 1.5), (y + 0.45, 1.5), (y + 0.45, 0.5)], 30)
        for i in range(5):
            e, t = E2(TAU * i / 5 + 0.3)
            spun(q, "Secondary" if y > 5 else "Primary", e * 1.45 + yv(y - 0.08), e * 1.45 + yv(y + 0.55), [(0, 0.6), (0.2, 0.76), (0.8, 0.76), (1, 0.6)], 18)
            e2, t2 = E2(TAU * (i + 0.5) / 5 + 0.3)
            q.bolt(frame(e2 * 1.15 + yv(y + 0.45), Z, X), 0, 0, 0, 0.18)
            spun(q, "Accent", e2 * 1.6 + yv(y), e2 * 1.6 + yv(y + 0.45), [(0, 0.14), (0.5, 0.2), (1, 0.14)], 8)
    # ---- what is left of the cooling shroud: broken rings of it, peeling away further towards the muzzle
    k = 0
    for seg, (ya, yb, R, parts) in enumerate(((1.8, 5.8, 2.6, 3), (5.4, 8.6, 3.0, 3), (8.8, 11.2, 3.45, 2))):
        for i in range(parts):
            am = TAU * i / parts + (1.05, 2.1, 0.9)[seg]
            half = (0.5, 0.34, 0.27)[seg]
            c = Vector((math.cos(am) * R, (ya + yb) / 2, math.sin(am) * R))
            s = b.node(f"shroud{k}", c, None, 0.03)
            k += 1
            fa = jag(ya, 0.12 + 0.2 * seg, 7)
            fb = jag(yb, 0.45 + 0.3 * seg, 7)
            n0 = {ch: len(bm.verts) for ch, bm in s.mesh.items()}
            curved(s, "Primary" if seg < 2 else "Ivory", R, am - half, am + half, 0.24, fa, fb, 7)
            arc_edge(s, R + 0.06, am - half, am + half, fb, 0.085, 7)
            curved(s, "Secondary", R + 0.2, am - half, am + half, 0.14, lambda u: ya + 0.25, lambda u: ya + 0.6, 5)
            for j in range(3):
                a = am + (j - 1) * half * 0.55
                e2 = Vector((math.cos(a), 0, math.sin(a)))
                tt = Vector((-math.sin(a), 0, math.cos(a)))
                s.slab("Hardware", out_(e2 * (R + 0.23) + yv((ya + yb) / 2 + 0.1), e2, tt), box(-0.13, -0.65, 0.13, 0.65, 0.1), 0.06, 0.01)
                s.rivet(out_(e2 * (R + 0.36) + yv(ya + 0.42), e2, tt), 0, 0, 0, 0.1)
            for ch, bm in s.mesh.items():
                bm.verts.ensure_lookup_table()
                for v in bm.verts[n0[ch] :]:
                    v.co -= c
    b.spots["shrouds"] = k
    chips(p, 30, 5, "Secondary", 0.7)
    b.shine = dict(
        Primary=(0.35, 0.55),
        Secondary=(0.55, 0.5),
        Accent=(0.3, 0.4),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.28),
        Gold=(0.9, 0.3),
        Ivory=(0.15, 0.6),
        Rock=(0.2, 0.75),
    )

    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # Glowing cracks in the charred barrels and over the embers of the furnace.
    w, dice = b.node("veins", (0, 0, 0), None, 0), random.Random(17)

    def crack(middle, radius, y0, y1, a, wide, sway):
        way, y = [], y0
        while y < y1:
            way.append((middle + across(a)[0] * radius(y) + yv(y), a, y))
            a += dice.uniform(-sway, sway)
            y += dice.uniform(0.35, 0.75)
        if len(way) < 3:
            return
        pipe(w, "Glow", [q for q, _, _ in way], lambda t: wide * (0.45 + 0.75 * math.sin(math.pi * t)), 3, 1)
        for k in range(2, len(way) - 1, 3):
            _, a, y = way[k]
            turn = dice.choice((-1, 1)) * sway
            fork = [middle + across(a + turn * 1.3 * j)[0] * radius(y + 0.25 * j) + yv(y + 0.25 * j) for j in range(3)]
            pipe(w, "Glow", fork, lambda t: wide * (0.8 - 0.55 * t), 3, 1)

    for i in range(5):
        middle = across(TAU * i / 5 + 0.3)[0] * 1.45
        for k in range(3):
            crack(middle, lambda y: 0.57 if y < 4.6 else 0.48, 0.7 + 1.3 * k * (i % 2), L[i] - 0.7, TAU * k / 3 + i, 0.075, 0.55)
    for k in range(17):
        crack(Vector((0, 0, 0)), lambda y: 2.53, -5.2 + 0.8 * (k % 3), -0.3, TAU * k / 17, 0.13, 0.3)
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
