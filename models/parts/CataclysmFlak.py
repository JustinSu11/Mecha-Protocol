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
    "Glow.HaloA": [("oa*", ("Glow",))],
    "Glow.HaloB": [("ob*", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Secondary": [("*", ("Gold",))],
    "Primary": [("*", ("Accent", "Primary", "Detail", "Ivory"))],
    "Hardware": [("*", ("Hardware", "Copper", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad9b88"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "heart": ((2.1, -6.0, 0.0), (0.0, -0.0, 0.0)),
    "arc1": ((1.5, -6.0, 0.0), (0.0454, -0.0, 0.0)),
    "gem1": ((1.5, -6.0, 0.0), (0.0454, -0.0, 0.0)),
    "arc2": ((1.5, -6.0, 0.0), (-0.0378, -0.0, 0.0)),
    "gem2": ((1.5, -6.0, 0.0), (-0.0378, -0.0, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (5.755, 15.024, 6.484)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The knot: a white-hot seed inside a torn orange mantle with dark red patches. The shells have white-hot noses over
    # hot copper bands and a dark casing. The other lights are pink.
    heart = np.array((2.1, -6.0, 0.0))
    r = np.linalg.norm(points - heart, axis=1)
    g = grain(points + 7, 1.1) * 0.6 + grain(points, 2.4) * 0.4
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    soft = (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]
    base = base * (1.0, 0.36, 0.7)
    seed = np.array((1.0, 0.72, 0.12)) + np.array((0.0, 0.28, 0.7)) * (1 - between(0.45, 0.65, g))[:, None]
    base = np.where((r < 1.5)[:, None], seed / soft, base)
    c = np.array((0.28, 0.03, 0.02)) + np.array((0.72, 0.2, 0.0)) * between(0.32, 0.48, g)[:, None]
    c = c + (np.array((1.0, 0.68, 0.08)) - c) * between(0.48, 0.66, g)[:, None]
    base = np.where(((r >= 1.5) & (r < 2.35))[:, None], c, base)
    s44, c44, s50, c50 = np.sin(np.radians(44)), np.cos(np.radians(44)), np.sin(np.radians(50)), np.cos(np.radians(50))
    orbits = (((0, 1, 0), (s44, 0, c44), 4.65, 0.5, 1), ((s50, c50, 0), (0, 0, 1), 3.95, 1.25, -1))
    for i in range(6):
        u, v, far, first, way = orbits[i // 3]
        a = 2 * np.pi * (i % 3) / 3 + first
        at = heart + (np.array(u) * np.cos(a) + np.array(v) * np.sin(a)) * far
        nose = (np.array(v) * np.cos(a) - np.array(u) * np.sin(a)) * way
        s = (points - at) @ nose
        off = np.linalg.norm(points - at - s[:, None] * nose, axis=1)
        mine = (off < 0.75) & (s > -1.9) & (s < 2.4) & (r > 2.9)
        ramp = np.array([(0.2, 0.03, 0.03), (0.34, 0.05, 0.02), (0.9, 0.34, 0.02), (1.0, 0.9, 0.45), (1.0, 1.0, 0.92)])
        c = np.stack([np.interp(s, [-1.3, -0.1, 0.45, 0.9, 1.7], ramp[:, k]) for k in range(3)], 1)
        base = np.where(mine[:, None], c / soft, base)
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

    C = Vector((0, -6.0, 0))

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
    xring(p, "Primary", -2.0, 1.5, 3.0, 0.34)
    xring(p, "Gold", -2.45, 2.55, 2.85, 0.12)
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
    xring(p, "Accent", -0.5, R - 0.9, R - 0.72, 0.62)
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
    # a small night-dark dial behind the fire, set with gold studs like stars; six curved spokes carry the great ring, with sky between them
    xring(p, "Hardware", -1.35, 1.2, 2.9, 0.2)
    xring(p, "Gold", -1.35, 2.85, 3.15, 0.3)
    d_ = random.Random(4)
    for i in range(22):
        a = d_.uniform(0, TAU)
        r = d_.uniform(1.9, 2.7)
        o = C + E(a) * r + xv(-1.18)
        spun(p, "Gold", o, o + xv(0.14), [(0, d_.uniform(0.08, 0.17)), (1, 0.02)], 6)
    for k in range(6):
        a = TAU * k / 6 + 0.26
        pts = [C + E(a + 0.42 * t) * (2.95 + 2.6 * t) + xv(-1.3 + 0.8 * t) for t in (0, 0.25, 0.5, 0.75, 1)]
        pipe(p, "Primary", pts, lambda t: 0.38 - 0.08 * t, 8, 4)
        pipe(p, "Hardware", [q_ + xv(0.34) for q_ in pts], 0.11, 6, 4)
        o = C + E(a + 0.21) * 4.25 + xv(-0.95)
        spun(p, "Accent", o, o + xv(0.6), [(0, 0.5), (0.7, 0.46), (1, 0.2)], 16)
        spun(p, "Gold", o + xv(0.55), o + xv(0.85), [(0, 0.24), (1, 0.08)], 8)
    # ---- the orrery: three tilted brass rings around the fire. The rounds ride on the first two
    H = C + xv(2.1)

    def rot(v, axis, a):
        return Matrix.Rotation(a, 3, Vector(axis)) @ Vector(v)

    RINGS = [
        (rot((0, 1, 0), (0, 1, 0), 0), rot((0, 0, 1), (0, 1, 0), math.radians(44)), 4.65),
        (rot((0, 1, 0), (0, 0, 1), math.radians(-50)), Vector((0, 0, 1)), 3.95),
    ]
    RINGS = [(u.normalized(), (v - u.normalized() * v.dot(u.normalized())).normalized(), r) for u, v, r in RINGS]

    def band(q, ch, o, u, v, r, w, h, n=96):
        """A flat brass band around a tilted circle."""
        m = u.cross(v)
        c = 0.06
        pr = [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]
        q.loft(
            ch, F, [[tuple(o + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * (r + dr) + m * dn) for i in range(n)] for dr, dn in pr + pr[:1]], False
        )

    for k, (u, v, r) in enumerate(RINGS):
        band(p, "Gold", H, u, v, r, 0.3, 0.14)
        band(p, "Hardware", H, u, v, r - 0.4, 0.08, 0.1)
        for i in range(24):
            a = TAU * i / 24
            e = u * math.cos(a) + v * math.sin(a)
            m = u.cross(v)
            for side in (1, -1):
                spun(
                    p,
                    "Ivory" if i % 4 == 0 else "Copper",
                    H + e * r + m * side * 0.12,
                    H + e * r + m * side * (0.25 if i % 4 == 0 else 0.2),
                    [(0, 0.13 if i % 4 == 0 else 0.08), (1, 0.03)],
                    6,
                )
    # the pivots of the two great orbits, and the arms that hold them on the frame
    for u, v, r, ends in ((*RINGS[0], (0, math.pi)), (*RINGS[1], (math.pi / 2, math.pi * 3 / 2))):
        for a in ends:
            e = u * math.cos(a) + v * math.sin(a)
            o = H + e * r
            spun(p, "Accent", o - e * 0.42, o + e * 0.42, [(0, 0.4), (0.2, 0.55), (0.8, 0.55), (1, 0.4)], 16)
            spun(p, "Gold", o + e * 0.4, o + e * 0.85, [(0, 0.32), (0.6, 0.26), (1, 0.07)], 8)
            d = Vector((0, e.y, e.z)).normalized()
            pipe(p, "Detail", [o, o - xv(1.4) + d * 0.5, C + d * 5.5 - xv(0.45)], 0.2, 8, 4)
    b.spots["rings"] = [[list(H), list(u), list(v), r] for u, v, r in RINGS[:2]]
    # ---- the knot of fire in three layers: a white-hot seed, a torn orange mantle, and a cracked black crust, on an axle
    from mathutils import noise

    def cracked(q, ch, o, r, seeds, gap, window, thick, sub, seed):
        d_ = random.Random(seed)
        S = []
        while len(S) < seeds:
            n = Vector((d_.gauss(0, 1), d_.gauss(0, 1), d_.gauss(0, 1))).normalized()
            if all(n.dot(m) < 0.82 for m in S):
                S.append(n)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        drop = []
        for f in bm.faces:
            n = f.calc_center_median().normalized()
            w = n + noise.noise_vector(n * 2.6) * 0.16
            near = sorted((w - m).length for m in S)
            if near[1] - near[0] < gap or n.x > window + noise.noise(n * 3.1) * 0.16:
                drop.append(f)
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bmesh.ops.translate(bm, verts=bm.verts[:], vec=o)
        m = bpy.data.meshes.new("t")
        bm.to_mesh(m)
        q.mesh[ch].from_mesh(m)
        bpy.data.meshes.remove(m)
        bm.free()

    h = b.node("heart", H, None, 0)
    bmesh.ops.create_icosphere(h.mesh["Glow"], subdivisions=3, radius=1.2)
    h = b.node("mantle", H, None, 0)
    cracked(h, "Glow", Vector(), 1.9, 11, 0.2, 0.72, 0.14, 4, 7)
    cracked(p, "Hardware", H, 2.55, 11, 0.15, 0.62, 0.22, 4, 3)
    for s in (1, -1):
        u = Vector((0, 0, s))
        spun(p, "Gold", H + u * 3.15, H + u * 2.4, [(0, 0.42), (0.45, 0.55), (1, 1.05)], 20)
        spun(p, "Accent", H + u * 2.95, H + u * 2.75, [(0, 0.7), (1, 0.7)], 16)
        pipe(p, "Detail", [H + u * 3.0, H + u * 3.4 - xv(1.2), C + u * 3.9 - xv(1.0)], 0.2, 8, 4)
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
    # ---- loose pieces: four broken arcs of an outer ring that circle the orrery
    arcs, rocks = 4, 0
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
    # ---- one round: a long pointed shell with a white-hot nose; the game lays copies of it on the two great orbits
    r_ = b.node("round", (0, 0, 0), None, 0)
    n_ = b.node("tip", (0, 0, 0), None, 0)
    spun(n_, "Glow", (0, 0.5, 0), (0, 2.15, 0), [(0, 0.5), (0.25, 0.49), (0.55, 0.38), (0.8, 0.22), (1, 0.02)], 16)
    spun(r_, "Hardware", (0, -1.15, 0), (0, -0.85, 0), [(0, 0.4), (0.3, 0.55), (1, 0.5)], 16)
    spun(r_, "Detail", (0, -0.87, 0), (0, 0.55, 0), [(0, 0.48), (1, 0.48)], 16)
    for y in (-0.72, 0.32):
        spun(r_, "Copper", (0, y, 0), (0, y + 0.26, 0), [(0, 0.55), (1, 0.55)], 16)
    spun(r_, "Hardware", (0, -0.46, 0), (0, 0.32, 0), [(0, 0.5), (1, 0.5)], 16)
    for k in range(4):
        a = TAU * k / 4 + 0.78
        u = Vector((math.cos(a), 0, math.sin(a)))
        r_.slab("Gold", face(u * 0.3 - yv(1.45), Y, u, u.cross(yv(1))), [(0, 0), (0.8, 0), (0.25, 0.52), (-0.15, 0.52)], 0.12, 0.02)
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
    # The browser draws six copies of the one shell on two tilted rings. The game needs them in the model, each orbit as one glowing mesh.
    shell = {n: q for n, q, _, _ in b.nodes if n in ("round", "tip")}
    b.nodes = [n for n in b.nodes if n[0] not in shell]
    heart = Vector((2.1, -6.0, 0.0))
    s44, c44, s50, c50 = math.sin(math.radians(44)), math.cos(math.radians(44)), math.sin(math.radians(50)), math.cos(math.radians(50))
    orbits = ((Vector((0, 1, 0)), Vector((s44, 0, c44)), 4.65, 0.5, 1), (Vector((s50, c50, 0)), Vector((0, 0, 1)), 3.95, 1.25, -1))
    for i in range(6):
        u, v, r, first, way = orbits[i // 3]
        a = TAU * (i % 3) / 3 + first
        nose = (v * math.cos(a) - u * math.sin(a)) * way
        side = u.cross(v)
        turn = Matrix((side, nose, side.cross(nose))).transposed().to_euler()
        made = b.node(f"{'oa' if i < 3 else 'ob'}{i % 3}", heart + (u * math.cos(a) + v * math.sin(a)) * r, turn, 0)
        for part in shell.values():
            for mesh in part.mesh.values():
                temp = bpy.data.meshes.new("t")
                mesh.to_mesh(temp)
                made.mesh["Glow"].from_mesh(temp)
                bpy.data.meshes.remove(temp)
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
