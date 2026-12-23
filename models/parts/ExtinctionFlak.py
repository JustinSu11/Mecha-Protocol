""" "Empty Sky": a flak gun whose magazine is a burnt out star globe. Its night-blue map peels off in plates, and embers eat along the breaks

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Extinction"
PAINTS = {
    "Primary": "#77747a",
    "Secondary": "#142667",
    "Accent": "#d9a23c",
    "Hardware": "#121316",
    "Detail": "#aeb3ba",
    "Copper": "#c4763a",
    "Red": "#a8260f",
    "Gold": "#f0c35a",
    "Ivory": "#d8d3c8",
}
MESHES = {
    "Glow.HaloA": [("core", ("Glow",))],
    "Accent.HaloA": [("ecliptic", ("Accent", "Gold", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Secondary": [("*", ("Gold", "Secondary"))],
    "Accent": [("*", ("Hardware", "Accent"))],
    "Primary": [("*", ("Detail", "Copper", "Primary", "Red"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8455"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 12500
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "plate0": ((1.995, -7.877, 1.295), (0.0, -0.0, 0.0)),
    "plate1": ((2.117, -1.852, 0.63), (0.0316, -0.0142, -0.0002)),
    "plate2": ((2.074, -4.389, -3.054), (-0.0036, 0.0082, 0.0)),
    "plate3": ((0.068, -4.21, 3.159), (-0.0253, -0.0202, 0.0003)),
    "plate4": ((-0.557, -7.356, -2.199), (-0.0153, 0.0081, -0.0001)),
    "plate5": ((-0.242, -2.331, -2.041), (0.0264, 0.0093, 0.0001)),
    "plate6": ((-2.607, -5.331, 0.331), (0.0024, -0.0244, 0.0)),
    "plate7": ((3.614, -3.98, 1.748), (-0.0071, 0.0204, -0.0001)),
    "plate8": ((3.835, -6.724, -1.411), (-0.0145, -0.0263, 0.0002)),
    "plate9": ((2.641, -1.471, -2.117), (0.0122, -0.0067, 0.0)),
    "chip0": ((4.753, -6.213, 2.837), (0.0, -0.0, 0.0)),
    "chip1": ((3.828, -1.324, 0.053), (0.0787, -0.1819, 0.2663)),
    "chip2": ((3.942, -8.833, 0.302), (0.048, -0.0947, 0.1436)),
    "chip3": ((4.568, -3.647, -2.795), (-0.0846, 0.1135, -0.1997)),
    "ecliptic": ((0.7, -5.0, -1.1), (0.0, -0.2, 0.0)),
    "cowlF": ((3.3, -0.31, 0.0), (0.0, -0.0, 0.0)),
    "cowlB": ((3.408, -9.698, 0.0), (0.0, -0.0, 0.0)),
    "armAU": ((0.05, 0.0, 0.0), (0.0, -0.0, 0.0)),
    "armBU": ((0.264, 0.0, 0.051), (0.0, -0.0, 0.0)),
    "armAL": ((-0.047, 0.0, 0.055), (0.0, -0.0, 0.0)),
    "armBL": ((-0.12, 0.0, 0.009), (0.0, -0.0, 0.0)),
    "ashA0": ((0.524, 7.4, 5.507), (0.0, -0.0, 0.0)),
    "ashB0": ((1.402, 8.9, 4.491), (0.0, -0.0, 0.0)),
    "ashC0": ((-1.229, 7.7, 4.411), (0.0, -0.0, 0.0)),
    "ashD0": ((-1.059, 10.1, 4.958), (0.0, -0.0, 0.0)),
    "ashA1": ((-0.552, 7.4, -5.569), (0.0, -0.0, 0.0)),
    "ashB1": ((1.263, 8.9, -4.223), (0.0, -0.0, 0.0)),
    "ashC1": ((-1.301, 7.7, -4.285), (0.0, -0.0, 0.0)),
    "ashD1": ((1.117, 10.1, -4.991), (0.0, -0.0, 0.0)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (5.228, 15.004, 7.108)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The burnt out heart: black char that breaks into cells with fire in the breaks, and embers that eat along the broken edges.
    d = points - np.array((0.7, -5.0, 0.0))
    heart = np.linalg.norm(d, axis=1) < 3.0
    g = grain(points + 11, 0.95) * 0.7 + grain(points, 2.4) * 0.3
    heat = between(0.34, 0.66, grain(points + 5, 0.5))
    crack = (1 - between(0.015, 0.11, abs(g - 0.5))) * (0.55 + 0.45 * heat)
    c = np.array((0.16, 0.035, 0.03)) + (np.array((0.75, 0.09, 0.01)) - np.array((0.16, 0.035, 0.03))) * between(0.55, 0.95, heat)[:, None]
    c = c + (np.array((1.7, 0.6, 0.05)) - c) * crack[:, None]
    c = c + (np.array((1.8, 1.4, 0.45)) - c) * (between(0.55, 1.0, crack) * between(0.55, 0.9, heat))[:, None]
    e = grain(points, 1.7)
    edge = np.array((0.4, 0.07, 0.02)) + (np.array((1.6, 0.55, 0.04)) - np.array((0.4, 0.07, 0.02))) * between(0.3, 0.65, e)[:, None]
    edge = edge + (np.array((1.7, 1.35, 0.4)) - edge) * between(0.7, 0.86, e)[:, None]
    base = np.where(heart[:, None], c, edge)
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
    b = Remake("ExtinctionFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(11)

    def arcpts(c, u, v, r, a0, a1, n):
        return [c + u * (math.cos(a0 + (a1 - a0) * i / n) * r) + v * (math.sin(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]

    def sph(c, d, u, v, x, y, r):  # a point of a sphere: x, y are lengths on the tangent plane around the direction d
        a = math.hypot(x, y) / r
        if a < 1e-5:
            return c + d * r
        t = (u * x + v * y).normalized()
        return c + (d * math.cos(a) + t * math.sin(a)) * r

    def basis(d):
        d = Vector(d).normalized()
        u = Vector(Z).cross(d)
        u = u.normalized() if u.length > 0.1 else Vector(X)
        return d, u, d.cross(u)

    GC = Vector((0.7, -5.0, 0))
    R = 3.15

    # ---- the plates of the star map
    def plate(name, d, size, lift, th=0.22, seed=1, sides=11):
        r_ = random.Random(seed)
        d, u, v = basis(d)
        rad = R + lift
        q = b.node(name, GC + d * rad, None, 0.0)
        o = GC - (GC + d * rad)
        out = [(math.cos(TAU * i / sides) * size * r_.uniform(0.72, 1.18), math.sin(TAU * i / sides) * size * r_.uniform(0.72, 1.18)) for i in range(sides)]
        fine = []  # ragged edge
        for i in range(sides):
            a, c = Vector(out[i]), Vector(out[(i + 1) % sides])
            for k in range(4):
                m = a.lerp(c, k / 4)
                j = 1 + (r_.uniform(-0.09, 0.09) if k else 0)
                fine.append((m.x * j, m.y * j))
        rings = []
        for s, h in [(0.04, 0), (0.35, 0), (0.7, 0), (1, 0), (1, th), (0.7, th), (0.35, th), (0.04, th)]:
            rings.append([tuple(sph(o, d, u, v, x * s, y * s, rad + h)) for x, y in fine])
        q.loft("Secondary", F, rings)
        edge = [sph(o, d, u, v, x * 1.015, y * 1.015, rad + 0.03) for x, y in fine]
        pipe(q, "Glow", edge + edge[:1], 0.055, 5, 1)
        top = rad + th + 0.02
        inner = [sph(o, d, u, v, x * 0.84, y * 0.84, top) for x, y in fine[::4]]
        pipe(q, "Accent", inner + inner[:1], 0.05, 5, 1)
        # a constellation: gold lines between stars
        st = [(r_.uniform(-0.62, 0.62) * size, r_.uniform(-0.62, 0.62) * size) for _ in range(5)]
        st.sort()
        for i in range(4):
            a, c = Vector(st[i]), Vector(st[i + 1])
            pipe(q, "Gold", [sph(o, d, u, v, *a.lerp(c, k / 4), top + 0.02) for k in range(5)], 0.045, 5, 1)
        for i, (x, y) in enumerate(st):
            s = 0.2 if i % 2 == 0 else 0.12
            at = sph(o, d, u, v, x, y, top - 0.04)
            n = (at - o).normalized()
            spun(q, "Gold", at, at + n * s * 1.1, [(0, s), (0.55, s * 0.7), (1, s * 0.1)], 8)
        return q

    # the side that players see (+x) is torn wide open; the pieces that came out of it hang around the hole
    PL = [
        ((0.45, -1, 0.45), 1.9, 0.1),
        ((0.45, 1, 0.2), 1.8, 0.1),
        ((0.45, 0.2, -1), 1.75, 0.12),
        ((-0.2, 0.25, 1), 2.0, 0.1),
        ((-0.4, -0.75, -0.7), 1.9, 0.1),
        ((-0.3, 0.85, -0.65), 1.6, 0.1),
        ((-1, -0.1, 0.1), 2.0, 0.1),
        ((1, 0.35, 0.6), 1.45, 0.3),
        ((1, -0.55, -0.45), 1.35, 0.45),
        ((0.55, 1, -0.6), 0.85, 1.2),
    ]
    for i, (d, s, l) in enumerate(PL):
        plate(f"plate{i}", d, s, l, seed=20 + i)
    for i, (d, s, l) in enumerate([((1, -0.25, 0.7), 0.55, 1.9), ((0.8, 1, -0.05), 0.45, 1.7), ((0.8, -1, 0.15), 0.4, 1.9), ((1, 0.3, -0.75), 0.38, 1.8)]):
        plate(f"chip{i}", d, s, l, 0.14, seed=60 + i, sides=6)
    b.spots["globe"] = list(GC)
    b.spots["plates"] = [list(Vector(d).normalized()) for d, s, l in PL]
    # the burnt heart of the globe, with a black iron cage of meridians over it
    core = b.node("core", GC, None, 0)
    core.loft(
        "Glow",
        F,
        [
            [
                (math.sin(f) * math.cos(TAU * i / 48) * (R - 0.22), math.sin(f) * math.sin(TAU * i / 48) * (R - 0.22), math.cos(f) * (R - 0.22))
                for i in range(48)
            ]
            for f in [math.pi * (1 - (k + 0.02) / 24.04) for k in range(25)]
        ],
    )
    for k in range(3):
        a = TAU * k / 6 + 0.25
        u = Vector((math.cos(a), math.sin(a), 0))
        pipe(core, "Hardware", arcpts(Vector(), u, Vector(Z), R - 0.14, 0, TAU, 48), 0.11, 6, 1)
    for zz in (-1.6, 1.5):
        r_ = math.sqrt((R - 0.1) ** 2 - zz * zz)
        pipe(core, "Hardware", arcpts(Vector((0, 0, zz)), Vector(X), Vector(Y), r_, 0, TAU, 48), 0.11, 6, 1)
    # the brass meridian ring with its scale, and the pole hubs that hold the globe between the two guns
    M = GC + Vector((-0.45, 0, 0))
    for dx, r0, ch in ((-0.16, 3.66, "Accent"), (0.16, 3.66, "Accent")):
        pipe(p, ch, arcpts(M + Vector((dx, 0, 0)), Vector(Y), Vector(Z), r0, -0.2, TAU - 0.2, 72), 0.13, 8, 1)
    for i in range(72):
        a = TAU * i / 72
        e = Vector((0, math.cos(a), math.sin(a)))
        pipe(p, "Gold" if i % 6 == 0 else "Hardware", [M + e * 3.52, M + e * (3.9 if i % 6 == 0 else 3.76)], 0.05, 4, 1)
    for i in range(12):
        a = TAU * i / 12 + 0.1
        e = Vector((0, math.cos(a), math.sin(a)))
        spun(p, "Detail", M + e * 3.66 + Vector((-0.3, 0, 0)), M + e * 3.66 + Vector((0.34, 0, 0)), [(0, 0.16), (0.8, 0.16), (1, 0.09)], 6)
    for s in (1, -1):
        spun(p, "Hardware", GC + Vector((0, 0, s * 2.9)), GC + Vector((0, 0, s * 3.4)), [(0, 0.5), (0.3, 0.95), (1, 1.2)], 24)
        spun(p, "Gold", GC + Vector((0, 0, s * 2.86)), GC + Vector((0, 0, s * 3.14)), [(0, 0.3), (1, 0.72)], 24)
    # a thin ecliptic ring with beads that turns slowly around the waist
    ec = b.node("ecliptic", GC + Vector((0, 0, -1.1)), None, 0)
    pipe(ec, "Accent", arcpts(Vector(), Vector(X), Vector(Y), 4.2, 0, TAU, 96), 0.09, 8, 1)
    pipe(ec, "Gold", arcpts(Vector((0, 0, 0.02)), Vector(X), Vector(Y), 4.47, 0, TAU, 96), 0.045, 6, 1)
    for i in range(24):
        a = TAU * i / 24
        e = Vector((math.cos(a), math.sin(a), 0))
        pipe(ec, "Gold", [e * 4.2, e * 4.47], 0.045, 4, 1)
        if i % 4 == 0:
            spun(ec, "Secondary", e * 4.34 - Vector((0, 0, 0.2)), e * 4.34 + Vector((0, 0, 0.2)), [(0, 0.1), (0.3, 0.26), (0.7, 0.26), (1, 0.1)], 12)
            spun(ec, "Gold", e * 4.34 + Vector((0, 0, 0.18)), e * 4.34 + Vector((0, 0, 0.3)), [(0, 0.1), (1, 0.05)], 8)
    # ---- the mount and the backbone behind the globe
    lug(p, (-6, -6.2, 0), (-3.3, -6.2, 0), 2.7)
    for i in range(10):
        a = TAU * i / 10
        spun(
            p,
            "Detail",
            (-3.9, -6.2 + math.cos(a) * 2.95, math.sin(a) * 2.95),
            (-3.0, -6.2 + math.cos(a) * 2.95, math.sin(a) * 2.95),
            [(0, 0.2), (0.7, 0.24), (1, 0.14)],
            6,
        )
    back = frame((-3.45, 0, 0), Y, Z)
    p.slab(
        "Hardware",
        back,
        [
            (-12.6, -4.6),
            (-9.4, -4.9),
            (-3.0, -4.6),
            (-1.6, -3.4),
            (-3.4, -2.6),
            (-5.0, -1.2),
            (-5.0, 1.2),
            (-3.4, 2.6),
            (-1.6, 3.4),
            (-3.0, 4.6),
            (-9.4, 4.9),
            (-12.6, 4.6),
            (-11.2, 1.6),
            (-11.2, -1.6),
        ],
        1.1,
        0.22,
    )
    for s in (1, -1):
        pts = [(-11.9, s * 4.1), (-10.6, s * 2.0), (-9.4, s * 3.0), (-9.6, s * 4.5)]
        p.slab("Primary", frame((-4.05, 0, 0), Y, Z), pts if s < 0 else pts[::-1], 0.7, 0.16)
        for y in (-10.9, -9.9):
            p.bolt(face((-4.05, y, s * 3.6), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.24)
        p.piston((-2.9, -10.4, s * 1.4), (-1.9, -10.6, s * 3.4), 0.36)
        braid(p, [(-2.6, -9.0, s * 2.0), (-3.0, -10.8, s * 2.6), (-2.2, -12.6, s * 3.6), (-1.2, -12.9, s * 4.0)], 0.2, "Gold", "Copper")
        pipe(p, "Red", [(-3.6, -7.6, s * 3.0), (-3.9, -4.6, s * 3.5), (-3.2, -2.4, s * 3.7), (-1.6, -2.3, s * 3.9)], 0.16, 8, 5)

    # two curved cowls of ash armor have left the globe's back and front and circle slowly with it
    def cowl(name, a0, a1, r0, r1, x, seed):
        am = (a0 + a1) / 2
        c = GC + Vector((x, math.cos(am) * (r0 + r1) / 2, math.sin(am) * (r0 + r1) / 2))
        q = b.node(name, c, None, 0.05)
        n = 12
        r_ = random.Random(seed)
        lo = [r0 + (r_.uniform(-0.05, 0.3) if 0 < i < n else (r1 - r0) * 0.3) for i in range(n + 1)]
        hi = [r1 - (r_.uniform(-0.05, 0.28) if 0 < i < n else (r1 - r0) * 0.25) for i in range(n + 1)]
        pt = lambda i, rad, dx: Vector((GC.x + x + dx, GC.y + math.cos(a0 + (a1 - a0) * i / n) * rad, GC.z + math.sin(a0 + (a1 - a0) * i / n) * rad)) - c
        for i in range(n):
            q.loft("Primary", F, [[tuple(pt(k, rad, dx)) for rad, dx in ((lo[k], 0), (hi[k], 0), (hi[k], 0.34), (lo[k], 0.34))] for k in (i, i + 1)])
        for rads in (lo, hi):
            pipe(q, "Glow", [pt(i, rads[i], 0.06) for i in range(n + 1)], 0.065, 5, 1)
        for i in range(2, n - 2):
            q.loft(
                "Secondary",
                F,
                [[tuple(pt(k, lo[2] * 0 + r0 + (r1 - r0) * t, dx)) for t, dx in ((0.34, 0.3), (0.68, 0.3), (0.68, 0.44), (0.34, 0.44))] for k in (i, i + 1)],
            )
        for i, t in ((3, 0.42), (5, 0.6), (7, 0.4), (9, 0.56)):
            at = pt(i, r0 + (r1 - r0) * t, 0.4)
            spun(q, "Gold", at, at + Vector((0.18, 0, 0)), [(0, 0.16), (1, 0.04)], 8)
        pipe(q, "Gold", [pt(i, r0 + (r1 - r0) * t, 0.48) for i, t in ((3, 0.42), (5, 0.6), (7, 0.4), (9, 0.56))], 0.04, 4, 1)
        for i in (1, n - 1):
            q.bolt(face(pt(i, (r0 + r1) / 2, 0.34), Y, Z, X), 0, 0, 0, 0.2)
        b.spots.setdefault("cowls", []).append([name, [0, math.cos(am), math.sin(am)]])

    cowl("cowlF", -0.6, 0.6, 4.1, 5.2, 2.6, 4)
    cowl("cowlB", math.pi - 0.5, math.pi + 0.5, 4.1, 5.2, 2.6, 8)
    for s in (1, -1):
        for y, z in ((-9.6, 3.3), (-10.2, 2.3)):
            spun(p, "Accent", (-3.5, y, s * z), (-4.0, y, s * z), [(0, 0.45), (0.6, 0.45), (1, 0.3)], 16)
        pipe(p, "Accent", [(-3.6, -12.3, s * 4.5), (-3.6, -9.4, s * 4.8), (-3.6, -3.1, s * 4.5), (-3.6, -1.8, s * 3.4)], 0.12, 8, 1)

    # ---- the two guns, one over and one under the globe
    def gun(s):
        z = s * 4.35
        T_ = Matrix.Translation((0, 0, z))
        side = frame((-1.55, 0, z), Y, Z)
        p.slab("Hardware", side, box(-12.6, -1.25, -1.9, 1.25, 0.5), 3.1, 0.2)
        # the side armor has lifted off the receiver on its own heat: two ash plates hang over an ember seam
        f = frame((1.5, 0, z), Y, Z)
        p.slab("Hardware", f, box(-12.2, -1.0, -2.3, 1.0, 0.3), 0.2, 0.05)
        k_ = "U" if s > 0 else "L"
        h = b.node("vent" + k_, (0, 0, 0), None, 0)
        for y0, y1 in ((-11.9, -8.3), (-4.2, -2.4)):
            for c in (-0.55, 0, 0.55):
                h.slab("Glow", f @ Matrix.Translation((0, c, 0.18)), box(y0, -0.1, y1, 0.1), 0.1, 0.02)
        f2 = frame((2.35, 0, z), Y, Z)
        for nm, out in (
            ("armA" + k_, [(-12.6, -1.15), (-8.6, -1.3), (-7.9, -0.6), (-8.5, -0.1), (-7.8, 0.4), (-8.7, 1.25), (-12.0, 1.3), (-12.6, 0.7)]),
            ("armB" + k_, [(-4.4, -1.3), (-2.3, -1.2), (-1.7, -0.5), (-2.0, 0.8), (-2.6, 1.3), (-4.6, 1.15), (-3.8, 0.2)]),
        ):
            a_ = b.node(nm, (0, 0, 0), None, 0.06)
            a_.slab("Primary", f2, out, 0.42, 0.12)
            pipe(a_, "Glow", [f2 @ Vector((u, v, 0.02)) for u, v in out + out[:1]], 0.06, 5, 1)
            us = [u for u, v in out]
            u0, u1 = min(us) + 0.5, max(us) - 0.9
            a_.slab("Accent", f2 @ Matrix.Translation((0, 0, 0.4)), [(u0, -0.95), (u1, -0.95), (u1, -0.8), (u0, -0.8)], 0.1, 0.02)
            for u in (u0 + 0.15, u1 - 0.15):
                for c in (-0.5, 0.8):
                    a_.bolt(f2, u, c, 0.42, 0.17)
            for q_ in range(4):
                a_.slab(
                    "Hardware",
                    f2 @ Matrix.Translation((u0 + 0.45 + q_ * 0.42, 0.15, 0.38)),
                    [(-0.1, -0.45), (0.08, -0.45), (0.26, 0.45), (0.08, 0.45)],
                    0.1,
                    0.02,
                )
        p.slab("Accent", f, box(-7.55, -0.95, -4.55, 0.95, 0.3), 0.35, 0.05)
        p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.2)), box(-7.4, -0.8, -4.7, 0.8, 0.25), 0.22, 0.05)
        g_ = f @ Matrix.Translation((0, 0, 0.46))
        st = [(-7.1, -0.4), (-6.5, 0.35), (-5.9, -0.1), (-5.3, 0.45), (-5.0, -0.35)]
        pipe(p, "Gold", [g_ @ Vector((a, c, 0)) for a, c in st], 0.04, 5, 1)
        for a, c in st:
            spun(p, "Gold", g_ @ Vector((a, c, -0.06)), g_ @ Vector((a, c, 0.12)), [(0, 0.15), (1, 0.02)], 8)
        # charging handle and buffer at the breech end
        p.horn("Detail", [(1.8, -9.4, z + 0.2), (2.6, -9.5, z + 0.2), (2.75, -10.4, z + 0.2)], [0.17, 0.17, 0.17], 8)
        spun(p, "Accent", (2.75, -10.3, z + 0.2), (2.75, -11.2, z + 0.2), [(0, 0.2), (0.2, 0.32), (0.85, 0.32), (1, 0.2)], 12)
        tube(p, "Hardware", [(-15.0, 0.5), (-15.0, 0.95), (-14.7, 1.15), (-13.2, 1.15), (-12.5, 0.9), (-12.5, 0.5)], 32, T_)
        for y in (-14.5, -13.6):
            hoop(p, "Accent", y, y + 0.3, 0.9, 1.28, 0.08, 32, T_)
        spun(p, "Detail", (0, -15.0, z), (0, -14.55, z), [(0, 0.3), (0.4, 0.55), (1, 0.55)], 8)
        # the barrel: slim, in steps, with a collar every two studs
        tube(p, "Hardware", [(-2.0, 0.35), (-2.0, 0.95), (-1.3, 0.95), (-1.2, 0.6), (5.4, 0.56), (5.5, 0.48), (11.9, 0.42), (11.9, 0.25)], 28, T_)
        hoop(p, "Detail", -2.0, -1.55, 0.9, 1.22, 0.12, 32, T_)
        hoop(p, "Gold", -1.5, -1.3, 0.9, 1.05, 0.05, 32, T_)
        # recoil spring around it, between two yokes
        coil(p, "Detail", (0, -1.2, z), (0, 4.5, z), 0.88, 11, 0.17, 8, 20)
        for y in (4.5, 5.0):
            hoop(p, "Accent" if y < 4.8 else "Hardware", y, y + 0.42, 0.5, 1.22 if y < 4.8 else 1.08, 0.1, 32, T_)
        for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
            o = Vector((math.cos(a) * 1.06, 0, math.sin(a) * 1.06 + z))
            spun(p, "Hardware", o + yv_(-1.7), o + yv_(4.8), [(0, 0.11), (1, 0.11)], 8)
        for y in (6.9, 9.0, 11.0):
            hoop(p, "Hardware", y, y + 0.34, 0.4, 0.72, 0.08, 28, T_)
            hoop(p, "Gold", y + 0.34, y + 0.46, 0.4, 0.62, 0.04, 28, T_)
        # the wide flash cone: a funnel with four ribs, a gold lip and a ring of night blue
        tube(p, "Hardware", [(11.7, 0.3), (11.7, 0.72), (12.1, 0.8), (14.6, 1.62), (14.75, 1.62), (14.75, 1.42), (12.6, 0.55), (12.2, 0.3)], 36, T_)
        tube(p, "Accent", [(14.55, 1.5), (14.55, 1.74), (14.72, 1.82), (15.0, 1.74), (15.0, 1.45), (14.8, 1.4)], 36, T_)
        hoop(p, "Secondary", 12.0, 12.5, 0.5, 1.02, 0.08, 36, T_)
        hoop(p, "Accent", 12.5, 12.65, 0.5, 1.05, 0.04, 36, T_)
        for k in range(8):
            a = TAU * k / 8 + 0.39
            e = Vector((math.cos(a), 0, math.sin(a)))
            o = Vector((0, 0, z))
            pipe(p, "Primary" if k % 2 else "Detail", [o + e * 0.9 + yv_(12.5), o + e * 1.66 + yv_(14.6)], 0.13, 6, 1)
        # ---- shells fed from the outside: lying in a rack on the receiver, going in one after another
        for i in range(5):
            y = -10.9 + i * 1.32
            zz = z + s * 1.95
            spun(p, "Copper", (-1.7, y, zz), (1.3, y, zz), [(0, 0.5), (0.03, 0.6), (0.08, 0.48), (0.12, 0.58), (0.86, 0.55), (0.93, 0.44), (1, 0.42)], 24)
            spun(p, "Secondary", (1.2, y, zz), (2.55, y, zz), [(0, 0.44), (0.3, 0.44), (0.65, 0.34), (1, 0.1)], 20)
            spun(p, "Gold", (1.3, y, zz), (1.55, y, zz), [(0, 0.48), (1, 0.48)], 20)
            spun(p, "Detail", (-1.85, y, zz), (-1.7, y, zz), [(0, 0.5), (1, 0.6)], 20)
        for x in (-1.0, 0.55):
            p.slab(
                "Hardware",
                frame((x - 0.2, 0, z), Y, Z),
                [
                    (a, s * c)
                    for a, c in (
                        [(-11.8, 1.2), (-4.7, 1.2), (-4.7, 1.75), (-5.2, 1.75), (-11.4, 1.75), (-11.8, 1.75)]
                        if s > 0
                        else [(-11.8, 1.75), (-11.4, 1.75), (-5.2, 1.75), (-4.7, 1.75), (-4.7, 1.2), (-11.8, 1.2)]
                    )
                ],
                0.4,
                0.07,
            )
            pipe(p, "Accent", [(x, -11.7, z + s * 1.7), (x, -11.6, z + s * 2.55), (x, -5.0, z + s * 2.55), (x, -4.7, z + s * 1.7)], 0.11, 8, 3)
        # the mouth of the feed, behind the rack
        p.slab(
            "Primary",
            frame((-1.7, 0, z), Y, Z),
            [
                (a, s * c)
                for a, c in ([(-4.4, 1.15), (-2.2, 1.15), (-2.5, 2.35), (-4.1, 2.6)] if s > 0 else [(-4.1, 2.6), (-2.5, 2.35), (-2.2, 1.15), (-4.4, 1.15)])
            ],
            3.0,
            0.2,
        )
        for x in (-1.1, -0.1, 0.9):
            p.slab(
                "Hardware",
                frame((x, -3.9, z + s * 2.38), Y, (0, -0.14, 1) if s > 0 else (0, 0.14, -1)) if False else frame((x, -3.95, z + s * 2.44), X, Y),
                box(-0.18, 0, 0.18, 1.4, 0.08),
                0.14,
                0.03,
            )

    yv_ = lambda y: Vector((0, y, 0))
    gun(1)
    gun(-1)

    # ---- the ash shrouds of the barrels: burnt plates that have come loose and hang around them, embers along their breaks
    def shroud(name, z, a0, a1, y0, y1, r, seed):
        r_ = random.Random(seed)
        am = (a0 + a1) / 2
        c = Vector((math.cos(am) * r, (y0 + y1) / 2, math.sin(am) * r + z))
        q = b.node(name, c, None, 0.0)
        n = 12
        lo = [y0 + r_.uniform(-0.3, 0.5) for i in range(n + 1)]
        hi = [y1 + r_.uniform(-0.6, 0.3) for i in range(n + 1)]
        pt = lambda i, t, rad: Vector((math.cos(a0 + (a1 - a0) * i / n) * rad, lo[i] + (hi[i] - lo[i]) * t, math.sin(a0 + (a1 - a0) * i / n) * rad + z)) - c
        for i in range(n):
            q.loft("Primary", F, [[tuple(pt(k, t, rad)) for t, rad in ((0, r), (1, r), (1, r + 0.2), (0, r + 0.2))] for k in (i + 1, i)])
        for t in (0, 1):
            pipe(q, "Glow", [pt(i, t, r + 0.1) for i in range(n + 1)], 0.07, 5, 1)
        for i in range(2, n - 2):
            q.loft(
                "Secondary", F, [[tuple(pt(k, t, rad)) for t, rad in ((0.3, r + 0.18), (0.7, r + 0.18), (0.7, r + 0.27), (0.3, r + 0.27))] for k in (i + 1, i)]
            )
        st = [pt(i, t, r + 0.3) for i, t in ((3, 0.42), (5, 0.62), (7, 0.4), (9, 0.55))]
        pipe(q, "Gold", st, 0.04, 4, 1)
        for x in st:
            spun(
                q,
                "Gold",
                x - (x + c - Vector((0, x.y + c.y, z))).normalized() * 0.03,
                x + (x + c - Vector((0, x.y + c.y, z))).normalized() * 0.08,
                [(0, 0.14), (1, 0.05)],
                8,
            )
        for i in (2, n - 2):
            for t in (0.18, 0.8):
                spun(q, "Gold", pt(i, t, r + 0.18), pt(i, t, r + 0.36), [(0, 0.15), (1, 0.08)], 6)
        b.spots.setdefault("shrouds", []).append([name, [math.cos(am), 0, math.sin(am)]])

    for k, s in enumerate((1, -1)):
        z = s * 4.35
        base = math.pi / 2 if s > 0 else -math.pi / 2
        shroud(f"ashA{k}", z, base - 1.05, base + 0.2, 5.9, 8.9, 1.15, 3 + k)
        shroud(f"ashB{k}", z, -0.55, 0.75, 7.2, 10.6, 1.22, 7 + k)
        shroud(f"ashC{k}", z, math.pi - 0.8, math.pi + 0.7, 6.0, 9.4, 1.18, 9 + k)
        shroud(f"ashD{k}", z, base + 0.65, base + 1.45, 8.8, 11.4, 1.1, 13 + k)
    # ---- a sight: a small brass star finder on the outer side of the lower gun
    spun(p, "Accent", (2.3, -4.2, -4.35), (2.3, -0.6, -4.35), [(0, 0.42), (0.06, 0.6), (0.14, 0.5), (0.8, 0.46), (0.86, 0.68), (1, 0.68), (0.99, 0.52)], 24)
    for y in (-3.6, -1.8):
        p.slab("Hardware", frame((1.6, y, -4.35), X, Z), box(0, -0.5, 0.9, 0.5, 0.2), 0.4, 0.08)
    spun(p, "Glow", (2.3, -0.75, -4.35), (2.3, -0.62, -4.35), [(0, 0.46), (1, 0.4)], 20)
    chips(p, 26, 5, "Primary", 0.8)
    b.shine = dict(
        Primary=(0.15, 0.75),
        Secondary=(0.45, 0.38),
        Accent=(0.85, 0.32),
        Hardware=(0.7, 0.42),
        Detail=(0.9, 0.3),
        Copper=(0.9, 0.3),
        Red=(0.2, 0.5),
        Gold=(0.9, 0.28),
        Ivory=(0.3, 0.5),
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
