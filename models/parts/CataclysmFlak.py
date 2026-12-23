"""Cataclysm flak, "Meteor Shower" (Firestorm): an orrery is the magazine. Burning rounds circle a knot of fire on brass rings, and twin long barrels take them. The mech is at -x

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Cataclysm"
PAINTS = {
    "Primary": "#56135f",
    "Secondary": "#efe4d0",
    "Accent": "#d4246e",
    "Hardware": "#17121a",
    "Detail": "#bdb6c2",
    "Copper": "#d8804a",
    "Red": "#c41f4e",
    "Gold": "#eeb632",
    "Ivory": "#f1e7d2",
    "Rock": "#4e2a3c",
}
MESHES = {
    "Accent.HaloA": [("round*", ("Accent", "Gold", "Hardware"))],
    "Glow.HaloA": [("tip*", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Secondary": [("*", ("Gold",))],
    "Primary": [("*", ("Accent", "Primary", "Ivory", "Rock"))],
    "Detail": [("*", ("Hardware", "Detail", "Copper", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad9b88"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "ringB": ((0.5, -5.3, 0.0), (0.0, -0.591, 0.0)),
    "arc1": ((1.5, -5.3, 0.0), (0.0454, -0.0, 0.0)),
    "gem1": ((1.5, -5.3, 0.0), (0.0454, -0.0, 0.0)),
    "arc2": ((1.5, -5.3, 0.0), (-0.0378, -0.0, 0.0)),
    "gem2": ((1.5, -5.3, 0.0), (-0.0378, -0.0, 0.0)),
    "rock1": ((0.0, 10.053, 0.0), (0.0, -0.0, 0.0)),
    "hot1": ((0.0, 10.053, 0.0), (0.0, -0.0, 0.0)),
    "rock2": ((0.372, 8.089, 0.0), (0.0, -0.0, 0.0)),
    "hot2": ((0.372, 8.089, 0.0), (0.0, -0.0, 0.0)),
    "rock3": ((0.0, 4.124, 0.0), (0.0, -0.0, 0.0)),
    "hot3": ((0.0, 4.124, 0.0), (0.0, -0.0, 0.0)),
    "round": ((1.15, -0.8, 0.0), (1.5708, -0.0, 0.0)),
    "tip": ((1.15, -0.8, 0.0), (1.5708, -0.0, 0.0)),
    "hot0": ((-0.434, 6.2, 0.0), None),
    "rock0": ((-0.434, 6.2, 0.0), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (6.008, 15.024, 6.484)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The knot of fire: a white-hot middle, yellow filaments and pink flames over dark gaps. The rest of the light is pink.
    d = points - np.array((0.5, -5.3, 0.0))
    heart = np.linalg.norm(d, axis=1) < 2.0
    swirl = np.stack(
        [d[:, 0], d[:, 1] * np.cos(d[:, 0] * 1.4) - d[:, 2] * np.sin(d[:, 0] * 1.4), d[:, 1] * np.sin(d[:, 0] * 1.4) + d[:, 2] * np.cos(d[:, 0] * 1.4)], 1
    )
    g = grain(swirl + 7, 1.2) * 0.65 + grain(swirl, 2.6) * 0.35
    c = np.array((0.34, 0.07, 0.34)) * np.ones((len(points), 3))
    c = c + (np.array((1.0, 0.3, 0.7)) - c) * between(0.34, 0.46, g)[:, None]
    c = c + (np.array((1.0, 0.82, 0.22)) - c) * between(0.52, 0.62, g)[:, None]
    hot = 1 - between(0.45, 1.25, np.hypot(d[:, 1], d[:, 2]) + (g - 0.5) * 1.6)
    c = c + (np.array((1.0, 1.0, 0.85)) - c) * hot[:, None]
    base = np.where(heart[:, None], c, base * (1.0, 0.36, 0.7))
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
    b = Remake("CataclysmFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0

    def yv(y):
        return Vector((0, y, 0))

    def xv(x):
        return Vector((x, 0, 0))

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def tb(q, ch, x, z, prof, sides=24):
        q.loft(ch, F, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof + prof[:1]], False)

    from kit import remake

    _spun = remake.spun

    def spun(q, ch, a, b, prof, sides=0):
        _spun(q, ch, a, b, prof, sides or (24 if max(r for _, r in prof) > 0.9 else 12))

    C = Vector((0, -5.3, 0))

    def E(a):
        return Vector((0, math.cos(a), math.sin(a)))  # a direction in the plane of the rings

    def T(a):
        return Vector((0, -math.sin(a), math.cos(a)))

    def xring(q, ch, x, r0, r1, h, n=64, c=0.09, o=C):
        """A flat ring around the x axis."""
        pr = [(r0 + c, -h), (r1 - c, -h), (r1, -h + c), (r1, h - c), (r1 - c, h), (r0 + c, h), (r0, h - c), (r0, -h + c)]
        q.loft(ch, F, [[(o.x + x + dx, o.y + math.cos(TAU * i / n) * r, o.z + math.sin(TAU * i / n) * r) for i in range(n)] for r, dx in pr + pr[:1]], False)

    def sector(q, ch, x, r0, r1, a0, a1, depth, o=C, n=8):
        pts = [(math.cos(a0 + (a1 - a0) * i / n) * r1, math.sin(a0 + (a1 - a0) * i / n) * r1) for i in range(n + 1)] + [
            (math.cos(a1 - (a1 - a0) * i / n) * r0, math.sin(a1 - (a1 - a0) * i / n) * r0) for i in range(n + 1)
        ]
        q.slab(ch, frame((o.x + x, o.y, o.z), Y, Z), pts, depth, min(0.08, depth * 0.3))

    # ---- mount, and the back plate with its clockwork on the mech side
    lug(p, (-6, C.y, 0), (-3.3, C.y, 0), 2.9)
    spun(p, "Gold", (-3.7, C.y, 0), (-2.4, C.y, 0), [(0, 2.4), (0.4, 3.0), (1, 3.0)], 36)
    xring(p, "Primary", -2.0, 1.5, 4.3, 0.34)
    xring(p, "Gold", -2.45, 3.7, 4.0, 0.12)
    for k, (a, rr) in enumerate(((0.6, 1.55), (2.5, 1.25), (4.4, 1.4))):
        o = C + E(a) * 3.0
        xring(p, "Gold" if k % 2 == 0 else "Copper", -2.75, rr * 0.55, rr, 0.18, 32, 0.05, o)
        for i in range(14):
            u = E(TAU * i / 14)
            p.slab(
                "Gold" if k % 2 == 0 else "Copper",
                face(o + u * rr * 0.96 + xv(-2.93), u.cross(xv(1)), u, (1, 0, 0)),
                [(-0.16, 0), (0.16, 0), (0.09, 0.32), (-0.09, 0.32)],
                0.34,
                0.03,
            )
        for i in range(4):
            u = E(TAU * i / 4 + 0.3)
            pipe(p, "Gold", [o + xv(-2.75), o + xv(-2.75) + u * rr * 0.7], 0.12, 6, 1)
        spun(p, "Accent", o + xv(-2.4), o + xv(-3.2), [(0, 0.4), (0.7, 0.36), (1, 0.15)], 12)
    # ---- the great ring: a plum band with a gold toothed rim and an ivory scale of degrees
    R = 6.15
    xring(p, "Primary", -0.5, R - 0.75, R, 0.5)
    xring(p, "Gold", -0.5, R - 0.9, R - 0.72, 0.62)
    xring(p, "Gold", -0.5, R - 0.06, R + 0.12, 0.3)
    xring(p, "Ivory", 0.08, R - 0.46, R - 0.24, 0.08)
    for i in range(72):
        a = TAU * i / 72
        u = E(a)
        p.slab("Hardware", face(C + u * (R - 0.46) + xv(0.15), T(a), u, (1, 0, 0)), box(-0.035, 0, 0.035, 0.24 if i % 6 == 0 else 0.14, 0.01), 0.05, 0.005)
        if i % 2 == 0:
            p.slab("Gold", face(C + u * (R + 0.08) + xv(-0.5), T(a), u, (1, 0, 0)), [(-0.17, 0), (0.17, 0), (0.08, 0.25), (-0.08, 0.25)], 0.36, 0.03)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        u = E(a)
        o = C + u * (R - 0.35)
        spun(p, "Accent", o + xv(-1.2), o + xv(0.55), [(0, 0.55), (0.15, 0.72), (0.85, 0.72), (1, 0.55)], 20)
        spun(p, "Gold", o + xv(0.5), o + xv(0.95), [(0, 0.55), (0.6, 0.4), (1, 0.12)], 8)
        pipe(p, "Gold", [o + xv(-1.1), C + u * 3.9 + xv(-1.9)], 0.26, 8, 1)
    # a night-dark dial behind the orbit, set with gold studs like stars
    xring(p, "Hardware", -1.35, 1.7, 5.3, 0.2)
    d_ = random.Random(4)
    for i in range(34):
        a = d_.uniform(0, TAU)
        r = d_.uniform(2.3, 3.7)
        o = C + E(a) * r + xv(-1.18)
        spun(p, "Gold", o, o + xv(0.14), [(0, d_.uniform(0.07, 0.16)), (1, 0.02)], 6)
    # ---- the orbit: two thin rails that the rounds ride on
    for x, r in ((0.55, 4.15), (0.55, 4.85)):
        xring(p, "Gold", x, r - 0.09, r + 0.09, 0.09, 72, 0.03)
    for k in range(8):
        a = TAU * k / 8
        u = E(a)
        p.slab("Hardware", face(C + u * 4.1 + xv(0.3), T(a), u, (1, 0, 0)), box(-0.17, 0, 0.17, 1.05, 0.05), 0.18, 0.03)
        pipe(p, "Detail", [C + u * 4.9 + xv(0.4), C + u * 5.1 + xv(-0.2)], 0.14, 6, 1)
    b.spots["orbit"] = [list(C), 4.5, 1.15]
    # ---- two gimbal rings around the fire, each turns on its own
    for name, r, ch, tick in (("ringA", 3.45, "Gold", "Accent"), ("ringB", 2.85, "Copper", "Ivory")):
        q = b.node(name, (0.5, C.y, 0), None, 0)
        O = Vector((0, 0, 0))
        xring(q, ch, 0, r - 0.26, r, 0.13, 56, 0.05, O)
        for i in range(12):
            u = E(TAU * i / 12)
            q.slab(tick, face(u * (r - 0.13) + xv(0.13), u.cross(xv(1)), u, (1, 0, 0)), [(-0.13, 0), (0, -0.2), (0.13, 0), (0, 0.2)], 0.08, 0.02)
        for a in (0, math.pi):
            u = E(a)
            spun(q, "Ivory", u * (r - 0.1), u * (r + 0.36), [(0, 0.3), (0.5, 0.36), (1, 0.14)], 12)
    # ---- the knot of fire, and its two brass cups on the axle
    h = b.node("heart", (0.5, C.y, 0), None, 0)
    bm = h.mesh["Glow"]
    for v in bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.85)["verts"]:
        pass
    for k, a in enumerate((math.pi / 2, math.pi * 3 / 2)):
        u = E(a)
        o = Vector((0.5, C.y, 0))
        spun(p, "Gold", o + u * 2.45, o + u * 1.98, [(0, 0.45), (0.5, 0.6), (1, 1.15)], 20)
        pipe(p, "Detail", [o + u * 2.3, C + u * 4.2 + xv(0.3)], 0.2, 8, 1)
    for a in (math.pi / 2, math.pi * 3 / 2):
        o = Vector((0.5, C.y, 0))
        u = E(a)
        for k in range(5):
            t = TAU * k / 5
            e = Vector((math.cos(t), math.sin(t), 0))
            pipe(p, "Gold", [o + u * 2.2 + e * 0.8, o + u * 1.6 + e * 1.68, o + u * 0.7 + e * 1.98], lambda s: 0.17 - 0.12 * s, 6, 5)
    # ---- the guns above and below
    tips = []
    for s in (1, -1):
        z = s * 3.55
        prof = [(-1.2, -1.05), (2.8, -1.05), (3.8, -0.75), (3.8, 0.75), (2.8, 1.2), (0.2, 1.25), (-1.2, 0.5)]
        p.slab("Primary", frame((-1.25, 0, z), Y, Z), [(y, v * s) for y, v in prof][::s], 2.5, 0.26)
        p.slab("Ivory", frame((1.2, 0, z), Y, Z), box(-0.1, -0.62, 2.7, 0.62, 0.25), 0.26, 0.08)
        p.slab("Accent", frame((1.42, 0, z), Y, Z), [(0.3, 0), (1.2, -0.4), (2.4, 0), (1.2, 0.4)], 0.14, 0.04)
        for y in (0.15, 2.45):
            for dz in (-0.4, 0.4):
                p.rivet(face((1.46, y, z + dz), Y, Z, X), 0, 0, 0.0, 0.13)
        for dy in (0.3, 1.3, 2.3):
            spun(p, "Gold", (0, dy, z + s * 1.0), (0, dy, z + s * 1.75), [(0, 0.42), (0.4, 0.34), (1, 0.06)], 8)
        # the mouth that takes a round from the orbit
        spun(p, "Gold", (0.2, -1.05, z - s * 0.25), (0.55, -2.1, z - s * 0.6), [(0, 0.5), (0.6, 0.62), (1, 0.8)], 16)
        tb(p, "Gold", 0, z, [(3.7, 0.5), (3.7, 1.15), (4.2, 1.2), (4.45, 1.0), (4.45, 0.5)])
        tb(p, "Hardware", 0, z, [(4.3, 0.25), (4.3, 0.56), (13.0, 0.43), (13.0, 0.25)])
        spring(p, (0, 4.5, z), (0, 7.6, z), 0.8, 7, 0.15, "Gold", None)
        tb(p, "Primary", 0, z, [(7.55, 0.45), (7.55, 0.96), (7.68, 1.06), (8.25, 1.06), (8.4, 0.95), (8.4, 0.45)])
        tb(p, "Gold", 0, z, [(7.85, 1.0), (7.85, 1.18), (8.08, 1.18), (8.08, 1.0)])
        # a twisted cooling fin winds along the barrel like a fire whirl
        for ph, ch in ((0, "Accent"), (math.pi, "Gold")):
            pipe(
                p,
                ch,
                [(math.cos(ph + k * 0.42) * 0.68, 8.4 + k * 0.075, z + math.sin(ph + k * 0.42) * 0.68) for k in range(49)],
                lambda t: 0.16 - 0.07 * t,
                6,
                1,
            )
        tb(p, "Primary", 0, z, [(12.0, 0.45), (12.0, 0.78), (12.45, 0.82), (12.45, 0.45)])
        # the flash cone, inside a crown of eight curved petals
        tb(p, "Hardware", 0, z, [(12.4, 0.45), (12.4, 0.62), (14.7, 1.34), (15.0, 1.34), (15.0, 1.13), (12.9, 0.34)])
        tb(p, "Gold", 0, z, [(14.5, 1.27), (14.5, 1.48), (14.78, 1.57), (15.02, 1.45), (15.02, 1.31)])
        for i in range(8):
            a = TAU * i / 8
            u = Vector((math.cos(a), 0, math.sin(a)))
            c = Vector((0, 0, z))
            pipe(
                p,
                "Accent" if i % 2 else "Gold",
                [c + u * 0.7 + yv(12.3), c + u * 1.3 + yv(13.1), c + u * 1.75 + yv(14.0), c + u * (1.95 if i % 2 else 1.75) + yv(14.9 if i % 2 else 14.35)],
                lambda t: 0.24 * (1 - t) + 0.04,
                6,
                5,
            )
        tips.append([0, 15.0, z])
        pipe(p, "Copper", [(1.4, -1.0, z + s * 0.4), (2.0, 0.6, z + s * 1.35), (1.7, 3.0, z + s * 1.25), (0.6, 4.2, z + s * 0.8)], 0.2, 8, 5)
    # the fork that carries both breeches from the great ring
    p.slab(
        "Hardware", frame((-1.9, 0, 0), Y, Z), [(-0.4, -3.6), (0.8, -3.6), (1.6, -1.4), (1.6, 1.4), (0.8, 3.6), (-0.4, 3.6), (0.4, 1.2), (0.4, -1.2)], 1.2, 0.2
    )
    spun(p, "Gold", (-0.9, 1.1, 0), (-0.2, 1.1, 0), [(0, 0.95), (0.6, 0.8), (1, 0.55)], 20)
    boltring(p, (-0.18, 1.1, 0), Y, Z, 0.62, 6, 0.13)
    for s in (1, -1):
        pipe(p, "Gold", [(-1.4, 0.9, s * 1.4), (-1.3, 3.2, s * 2.0), (-0.6, 5.2, s * (3.55 - 0.9))], 0.2, 8, 4)
    p.turned("Gold", (-1.2, 1.4, 0), (-1.2, 4.6, 0), [(0, 0.6), (0.4, 0.45), (1, 0.03)], 4)
    # ---- the tail: a clockwork drum with a crank, and a comet's fin above and below
    spun(p, "Primary", yv(-13.2), yv(-10.7), [(0, 1.2), (0.15, 1.75), (0.85, 1.75), (1, 1.4)], 28)
    for y in (-12.9, -11.2):
        spun(p, "Gold", yv(y), yv(y + 0.34), [(0, 1.8), (0.5, 1.95), (1, 1.8)], 28)
    spun(p, "Accent", yv(-13.15), yv(-14.0), [(0, 1.0), (0.6, 0.8), (1, 0.5)], 20)
    spun(p, "Gold", yv(-13.9), yv(-15.0), [(0, 0.3), (0.35, 0.55), (1, 0.04)], 12)
    for s in (1, -1):
        for k, ch in ((0, "Accent"), (1, "Gold"), (2, "Ivory")):
            pipe(
                p,
                ch,
                [(0, -11.4 - k * 0.25, s * 1.6), (0, -12.6 - k * 0.5, s * (3.3 - k * 0.45)), (0, -14.5 + k * 0.2, s * (4.6 - k * 1.0))],
                lambda t: 0.42 * (1 - t) + 0.05,
                8,
                6,
            )
    gauge(p, face((1.75, -11.95, 0), Y, Z, X), 0.8, "Gold", "Ivory")
    # ---- loose pieces: four broken arcs of an outer ring that circle the orrery, and four burning meteors that circle the barrels
    arcs, rocks = 4, 4
    for i in range(arcs):
        q = b.node(f"arc{i}", (1.5, C.y, 0), None, 0)
        O = Vector((0, 0, 0))
        a = TAU * i / arcs + math.pi / 4
        rr = 6.75
        span = 0.5 if i % 2 else 0.66
        for r_, th, ch in ((rr, 0.27, "Primary"), (rr + 0.26, 0.11, "Gold"), (rr - 0.26, 0.09, "Gold")):
            pipe(q, ch, [E(a + span * (k / 10 - 0.5)) * r_ for k in range(11)], th, 8, 1)
        for e in (-1, 1):
            t = a + span * 0.5 * e
            q.turned("Gold", E(t) * rr, E(t) * rr + T(t) * e * 0.85, [(0, 0.4), (0.3, 0.32), (1, 0.03)], 4)
        q.turned("Gold", E(a) * (rr + 0.2), E(a) * (rr + 1.0), [(0, 0.34), (0.3, 0.42), (1, 0.03)], 4)
        for d in (-0.14, 0.14):
            sector(q, "Accent", 0, rr - 0.34, rr + 0.34, a + d - 0.035, a + d + 0.035, 0.8, O, 2)
        g_ = b.node(f"gem{i}", (1.5, C.y, 0), None, 0)
        pipe(g_, "Glow", [E(a + span * 0.8 * (k / 8 - 0.5)) * rr + xv(0.26) for k in range(9)], 0.09, 6, 1)
    for i in range(rocks):
        y = [6.2, 10.4, 8.0, 3.8][i]
        q = b.node(f"rock{i}", (0, y, 0), None, 0)
        a = TAU * i / rocks + 0.35
        o = Vector((math.cos(a) * 5.6, 0, math.sin(a) * 5.6))
        d_ = random.Random(i + 11)
        sz = [1.2, 0.95, 1.1, 0.9][i]

        def mk(bm, o=o, sz=sz, d_=d_):
            for v in bmesh.ops.create_icosphere(bm, subdivisions=2, radius=sz, matrix=Matrix.Translation(o))["verts"]:
                v.co = o + (v.co - o) * d_.uniform(0.72, 1.18)

        planes = []
        for k in range(11):
            n = Vector((d_.uniform(-1, 1), d_.uniform(-1, 1), d_.uniform(-1, 1))).normalized()
            planes.append((o + n * sz * d_.uniform(0.6, 0.84), n))
        shard(q, "Rock", mk, planes)
        g_ = b.node(f"hot{i}", (0, y, 0), None, 0)
        bmesh.ops.create_icosphere(g_.mesh["Glow"], subdivisions=2, radius=sz * 0.7, matrix=Matrix.Translation(o))
    # ---- one round; the game lays copies of it on the orbit
    r_ = b.node("round", (0, 0, 0), None, 0)
    n_ = b.node("tip", (0, 0, 0), None, 0)
    spun(n_, "Glow", (0, 1.0, 0), (0, 1.85, 0), [(0, 0.43), (0.4, 0.36), (1, 0.03)], 14)
    spun(r_, "Hardware", (0, -1.0, 0), (0, 0.45, 0), [(0, 0.36), (0.07, 0.54), (0.13, 0.42), (0.2, 0.52), (1, 0.5)], 16)
    for y in (-0.62, 0.4):
        spun(r_, "Gold", (0, y, 0), (0, y + 0.24, 0), [(0, 0.56), (1, 0.56)], 16)
    spun(r_, "Accent", (0, 0.62, 0), (0, 1.0, 0), [(0, 0.5), (1, 0.44)], 16)
    for k in range(4):
        a = TAU * k / 4 + 0.78
        u = Vector((math.cos(a), 0, math.sin(a)))
        r_.slab("Accent", face(u * 0.3 - yv(1.3), Y, u, u.cross(yv(1))), [(0, 0), (0.8, 0), (0.2, 0.46), (-0.2, 0.46)], 0.12, 0.02)
    b.spots["tips"] = tips
    b.spots["arcs"] = [arcs, rocks]
    b.shine = dict(
        Primary=(0.45, 0.34),
        Secondary=(0.1, 0.45),
        Accent=(0.35, 0.34),
        Detail=(0.9, 0.28),
        Gold=(0.95, 0.22),
        Copper=(0.95, 0.3),
        Red=(0.3, 0.4),
        Ivory=(0.05, 0.42),
        Hardware=(0.6, 0.45),
        Rock=(0.3, 0.7),
    )
    chips(p, 20, 3, "Primary", 0.6)

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes]
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    # The browser draws six copies of the one round on its orbit. The game needs them in the model.
    for name, q, at, turn in [n for n in b.nodes if n[0] in ("round", "tip")]:
        for i in range(1, 6):
            a = TAU * i / 6
            made = b.node(f"{name}{i}", (at[0], -5.3 + 4.5 * math.cos(a), 4.5 * math.sin(a)), (a + math.pi / 2, 0, 0), q.bevel)
            for color, mesh in q.mesh.items():
                made.mesh[color] = mesh.copy()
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
