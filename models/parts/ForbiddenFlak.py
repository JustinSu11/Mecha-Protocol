""" "Icarus": two charred wings of metal feathers close around a blue-white star, between the two long barrels of a flak gun. Their edges burn and drip

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#1d191d",
    "Secondary": "#86180c",
    "Accent": "#dca238",
    "Hardware": "#0e0d10",
    "Detail": "#8b8188",
    "Copper": "#b0602c",
    "Red": "#a81c10",
    "Gold": "#ffc94a",
    "Ivory": "#e8e4f4",
}
MESHES = {
    "Glow.HaloA": [("star", ("Glow",))],
    "Accent.HaloA": [("ring*", ("Accent", "Gold", "Primary"))],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent",))],
    "Secondary": [("*", ("Gold", "Hardware", "Secondary", "Detail", "Copper"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 14000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "meltU1": ((2.6, -12.813, 6.068), (0.0589, -0.0, 0.0)),
    "meltU2": ((3.0, -12.766, 3.044), (0.0636, -0.0, 0.0)),
    "meltL0": ((1.2, -11.394, -6.16), (-0.0099, -0.0, 0.0)),
    "meltL1": ((2.6, -12.828, -5.959), (0.053, -0.0, 0.0)),
    "meltL2": ((3.0, -12.779, -3.276), (0.0672, -0.0, 0.0)),
    "ringA": ((0.9, -2.2, 0.0), (0.0, -0.32, 0.0)),
    "ringB": ((0.9, -2.2, 0.0), (0.0, 0.4501, 0.0)),
    "loose1": ((2.028, 4.743, 0.812), (2.3486, -0.1634, -0.1589)),
    "loose2": ((1.575, -8.392, -1.477), (-0.6354, -0.1131, -0.1519)),
    "loose3": ((1.678, 3.074, 1.956), (2.4099, 0.0467, 0.0519)),
    "loose4": ((0.96, -6.467, -2.225), (-0.8453, 0.1867, 0.1632)),
    "loose5": ((1.311, 1.043, 2.276), (2.3665, 0.0955, 0.097)),
    "loose6": ((0.367, -4.465, -2.113), (-0.4308, -0.0562, -0.1218)),
    "meltU0": ((1.2, -11.3, 6.153), None),
    "wingL": ((-1.2, -7.342, -0.599), None),
    "wingU": ((-1.2, -7.342, 0.599), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (4.738, 15.005, 7.116)
# Glass, and pieces that only the effect in the browser can draw.
GONE = ("loose0",)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # A blue-white star with boiling cells, and fire on the edges of the wings: deep red to yellow, and pale blue next to the star.
    near = np.linalg.norm(points - np.array((0.9, -2.2, 0.0)), axis=1)
    g = grain(points + 3, 1.25) * 0.6 + grain(points, 2.9) * 0.4
    star = np.array((0.1, 0.34, 1.3)) + (np.array((0.45, 0.95, 1.8)) - np.array((0.1, 0.34, 1.3))) * between(0.32, 0.5, g)[:, None]
    star = star + (np.array((1.8, 2.0, 2.2)) - star) * np.maximum(between(0.56, 0.68, g), 1 - between(0.0, 0.05, abs(g - 0.42)))[:, None]
    fire = np.array((1.25, 0.09, 0.02)) + (np.array((1.8, 0.62, 0.05)) - np.array((1.25, 0.09, 0.02))) * between(0.34, 0.6, g)[:, None]
    fire = fire + (np.array((1.8, 1.35, 0.3)) - fire) * between(0.62, 0.75, g)[:, None]
    fire = fire + (np.array((0.55, 1.1, 1.9)) - fire) * (1 - between(3.0, 4.8, near))[:, None]
    base = np.where((near < 2.8)[:, None], star, fire)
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
    _curve = curve
    b = Remake("ForbiddenFlak", (12, 30, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    rr = random.Random(21)
    yv_ = lambda y: Vector((0, y, 0))
    Zv = lambda z: Vector((0, 0, z))

    def arcpts(c, u, v, r, a0, a1, n):
        return [c + u * (math.cos(a0 + (a1 - a0) * i / n) * r) + v * (math.sin(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]

    S = Vector((0.9, -2.2, 0))
    SR = 2.55
    BZ = 4.75
    BX = -0.5
    b.spots["star"] = list(S)
    b.spots["sr"] = SR
    b.spots["bz"] = BZ
    b.spots["bx"] = BX
    b.spots["tips"] = {"U": [], "L": []}

    # ------------------------------------------------------------------ one feather: a gold quill, two vanes of single barbs, and fire at the tip
    def bez(P, u):
        a, c, d, e = P
        v = 1 - u
        return a * v**3 + c * 3 * v * v * u + d * 3 * v * u * u + e * u**3

    def feather(q, P, W, seed, hot=0.3, barbs=17, quill=1.0, lead=0.36, fine=None):
        r_ = random.Random(seed)
        P = [Vector(x) for x in P]
        N = Vector((1, 0, 0))

        def fr(u):
            t = (bez(P, min(u + 0.02, 1)) - bez(P, max(u - 0.02, 0))).normalized()
            s = N.cross(t).normalized()
            n = t.cross(s).normalized()
            return bez(P, u), t, s, n

        width = lambda u: W * min(1, 0.25 + u * 4.5) * max(0, 1 - u**2.4) ** 0.65
        # which side is the trailing, wide one: the one that points out of the curve
        bend = bez(P, 0.5) - (P[0] + P[3]) * 0.5
        wide = 1 if fr(0.5)[2].dot(bend) >= 0 else -1

        def edge(u, sg):
            c, t, s, n = fr(u)
            w = width(u) * ((1 - lead) if sg == wide else lead) * 2
            return c + s * (sg * w) - n * (w * 0.12)

        for sg in (1, -1):
            # the closed underside, so that nothing shows through between the barbs
            us = [0.1 + 0.8 * i / 5 for i in range(6)]
            for u0, u1 in zip(us, us[1:]):
                ring = lambda u: [
                    tuple(x)
                    for x in (fr(u)[0] - N * 0.02, fr(u)[0].lerp(edge(u, sg), 0.9) - N * 0.02, fr(u)[0].lerp(edge(u, sg), 0.9) - N * 0.24, fr(u)[0] - N * 0.24)
                ]
                q.loft("Primary", F, [ring(u0), ring(u1)] if sg > 0 else [ring(u1)[::-1], ring(u0)[::-1]][::-1])
            u = 0.1
            k = 0
            while u < 0.95:
                step = 0.85 / (barbs * 0.62)
                k += 1
                torn = r_.random() < 0.09
                reach = r_.uniform(0.55, 0.75) if torn else r_.uniform(0.94, 1.06)
                tipu = min(0.995, u + 0.085)
                a0 = fr(u)[0]
                a1 = fr(min(u + step * 1.02, 0.99))[0]
                b0 = a0.lerp(edge(tipu, sg), reach)
                b1 = a1.lerp(edge(min(tipu + step * 0.72, 0.998), sg), reach * r_.uniform(0.9, 1.0))
                n = fr(u)[3]
                lift = n * (0.03 + 0.07 * (k % 2))
                ch = "Secondary" if u > 1 - hot - 0.22 else "Primary"
                mid0, mid1 = a0.lerp(b0, 0.76), a1.lerp(b1, 0.76)

                def strip(c, p0, p1, p2, p3, th=0.11):
                    ring = [p0, p1, p2, p3]
                    (fine if fine and c == "Primary" else q).loft(c, F, [[tuple(x) for x in ring], [tuple(x + n * th) for x in ring]])

                strip(ch, a0 + lift, a1 + lift, mid1 + lift, mid0 + lift)
                tipch = "Glow" if u > 1 - hot - 0.2 or torn and u > 0.5 else ch
                strip(tipch, mid0 + lift, mid1 + lift, b1, b0, 0.09)
                u += step
        # the quill: a tapered gold shaft that stands proud of the barbs, with a black socket
        pts = [fr(i / 14)[0] + fr(i / 14)[3] * 0.17 for i in range(15)]
        pipe(q, "Accent", pts, lambda t: (0.15 * (1 - t) + 0.035) * quill, 4, 1)
        c, t = pts[0], (pts[1] - pts[0]).normalized()
        spun(q, "Hardware", c - t * 0.25, c + t * 0.7, [(0, 0.16 * quill), (0.3, 0.27 * quill), (0.85, 0.23 * quill), (1, 0.14 * quill)], 10)
        spun(q, "Gold", c + t * 0.34, c + t * 0.5, [(0, 0.3 * quill), (1, 0.29 * quill)], 10)
        c1, t1 = bez(P, 0.97), fr(0.97)[1]
        pipe(q, "Glow", [edge(u_, wide) for u_ in (0.86, 0.91, 0.95)] + [bez(P, 1.0)] + [edge(u_, -wide) for u_ in (0.95, 0.9)], 0.085, 4, 1)
        return bez(P, 1.0)

    # ------------------------------------------------------------------ the two wings
    def wing(s):
        k_ = "U" if s > 0 else "L"
        root = Vector((-1.2, -7.4, s * 1.0))
        q = b.node("wing" + k_, root, None, 0)
        thin = b.node("barbs" + k_, root, None, 0, True)
        V_ = lambda x, y, z: Vector((x + 1.7, y, s * z)) - root
        # the leading edge: up from the shoulder, over the wrist, and back to the tip
        bone = [(-7.6, 0.9), (-5.7, 2.1), (-4.5, 3.9), (-4.4, 5.5), (-5.6, 6.45), (-7.6, 6.85), (-10.2, 7.0)]
        B = [V_(-0.35, y, z) for y, z in bone]
        q.horn("Primary", B, [0.62, 0.6, 0.55, 0.52, 0.4, 0.27, 0.1], 8)
        q.horn("Accent", [x + Vector((0.5, 0, 0)) for x in B], [0.17, 0.16, 0.15, 0.14, 0.11, 0.07, 0.03], 6)
        q.horn(
            "Gold",
            [V_(-0.1, y, z) for y, z in ((-7.2, 0.85), (-5.2, 2.1), (-4.0, 3.9), (-3.95, 5.7), (-5.4, 6.95), (-7.6, 7.3), (-10.6, 7.25))],
            [0.1, 0.13, 0.13, 0.13, 0.1, 0.07, 0.02],
            5,
        )
        for i in (0, 3, 5):
            c = B[i]
            k = (1, 0.85, 0.8, 1.05, 0.7, 0.55)[i]
            spun(q, "Hardware", c + Vector((-0.6, 0, 0)), c + Vector((0.7, 0, 0)), [(0, 0.55 * k), (0.15, 0.78 * k), (0.85, 0.78 * k), (1, 0.55 * k)], 20)
            spun(q, "Accent", c + Vector((0.62, 0, 0)), c + Vector((0.9, 0, 0)), [(0, 0.62 * k), (0.5, 0.6 * k), (1, 0.36 * k)], 20)
            spun(q, "Glow", c + Vector((0.86, 0, 0)), c + Vector((1.0, 0, 0)), [(0, 0.28 * k), (1, 0.15 * k)], 12)

        def F_(start, tip, W, sd, hot, bow=0.5, **kw):
            a, e = Vector(start), Vector(tip)
            d = e - a
            side = Vector((0, -d.z, d.y)).normalized() * d.length * bow * 0.28
            return feather(q, [a, a + d * 0.33 + side, a + d * 0.72 + side * 0.85, e], W, sd, hot, fine=thin, **kw)

        # flight feathers: all stream backwards, longer towards the tip of the wing, so the two wings part in a V behind
        fl = [
            ((-7.4, 1.0), (-10.2, 0.75), 0.66),
            ((-6.4, 1.6), (-11.4, 1.5), 0.8),
            ((-5.5, 2.4), (-12.0, 2.75), 0.88),
            ((-4.9, 3.2), (-13.6, 3.8), 0.93),
            ((-4.5, 4.0), (-13.4, 5.0), 0.95),
            ((-4.3, 4.8), (-15.0, 5.7), 0.96),
            ((-4.5, 5.5), (-13.9, 6.65), 0.9),
            ((-5.3, 6.15), (-15.0, 7.1), 0.82),
            ((-6.8, 6.6), (-13.2, 7.35), 0.62),
        ]
        for i, ((y0, z0), (y1, z1), W) in enumerate(fl):
            a = V_(-0.75 - 0.11 * i, y0, z0)
            tip = V_(-1.3 + 0.52 * i - (0.5 if i % 2 else 0), y1, z1)
            b.spots["tips"][k_].append(list(F_(a, tip, W, 100 + i + s, 0.2, s * (0.62 + 0.1 * (i % 2)), barbs=19)))
        # the primaries at the front: from the wrist they reach over the star and close in front of it
        pri = [((-4.5, 5.2), (2.4, 3.2), -1.3, 0.95, -0.56), ((-4.5, 4.3), (2.9, 1.7), -0.9, 1.0, -0.74), ((-4.9, 3.4), (2.2, 0.4), -0.5, 0.82, -0.98)]
        for i, ((y0, z0), (y1, z1), x, W, bow) in enumerate(pri):
            a = V_(-0.2 + 0.12 * i, y0, z0)
            tip = V_(x, y1, z1)
            b.spots["tips"][k_].append(list(F_(a, tip, W, 200 + i + s, 0.3, s * bow, barbs=17)))
        path = _curve(B, 6)
        at = lambda u: path[min(len(path) - 1, int(u * (len(path) - 1)))]
        for i in range(11):
            u = 0.06 + 0.08 * i
            a = at(u)
            d = (at(u + 0.04) - at(u - 0.04)).normalized()
            w_ = 0.5 * (1 - u * 0.7)
            q.slab(
                "Primary",
                frame(a + Vector((0.62, 0, 0)), d, Vector((1, 0, 0)).cross(d)),
                [(-0.42, -w_), (0.25, -w_), (0.55, 0), (0.25, w_), (-0.42, w_), (-0.2, 0)],
                0.16,
                0.04,
            )
            pipe(
                q,
                "Gold",
                [
                    a + Vector((0.8, 0, 0)) - d * 0.2 + Vector((1, 0, 0)).cross(d) * w_,
                    a + Vector((0.8, 0, 0)) + d * 0.52,
                    a + Vector((0.8, 0, 0)) - d * 0.2 - Vector((1, 0, 0)).cross(d) * w_,
                ],
                0.04,
                4,
                1,
            )
        # two rows of coverts, short feathers that lie close over the roots and point backwards too
        for i in range(10):
            u = 0.02 + 0.076 * i
            a = at(u) + Vector((0.12, 0, 0))
            L = 3.3 - 0.1 * i
            e = a + Vector((-0.1, -L, s * (-0.25 + 0.02 * i)))
            F_(a, e, 0.55, 300 + i + s, 0.14, s * 0.28, barbs=8, quill=0.7)
        for i in range(9):
            u = 0.06 + 0.088 * i
            a = at(u) + Vector((0.5, 0, 0))
            L = 1.75 - 0.06 * i
            e = a + Vector((0, -L, -s * 0.15))
            F_(a, e, 0.4, 400 + i + s, 0.08, s * 0.3, barbs=6, quill=0.55)

    wing(1)
    wing(-1)
    # the outermost feathers have already melted free of the wing: they hang behind its tip and drift
    b.spots["melt"] = []
    for s in (1, -1):
        for i, (y0, z0, y1, z1, x) in enumerate(((-8.8, 7.0, -13.8, 7.45, 1.2), (-11.2, 5.7, -15.4, 6.0, 2.6), (-11.0, 3.0, -15.3, 3.2, 3.0))):
            k_ = f"melt{'U' if s > 0 else 'L'}{i}"
            c = Vector((x, (y0 + y1) / 2, s * (z0 + z1) / 2))
            q = b.node(k_, c, None, 0)
            a, e = Vector((x, y0, s * z0)) - c, Vector((x + 0.3, y1, s * z1)) - c
            d = e - a
            feather(q, [a, a + d * 0.33 + Vector((0, 0, s * 0.28)), a + d * 0.7 + Vector((0, 0, s * 0.28)), e], 0.55, 600 + i + s, 0.42, barbs=13, quill=0.65)
            b.spots["melt"].append([k_, list(c + e)])
    # ------------------------------------------------------------------ the mount: a black shoulder block with the sun-scorched seal
    lug(p, (-6, -8.6, 0), (-3.2, -9.4, 0), 2.6)
    for i in range(12):
        a = TAU * i / 12
        spun(
            p,
            "Gold",
            (-3.7, -8.6 + math.cos(a) * 2.85, math.sin(a) * 2.85),
            (-2.9, -8.6 + math.cos(a) * 2.85, math.sin(a) * 2.85),
            [(0, 0.18), (0.7, 0.2), (1, 0.1)],
            6,
        )
    spun(p, "Primary", (-3.3, -8.6, 0), (-1.0, -8.6, 0), [(0, 2.3), (0.2, 2.55), (0.7, 2.3), (1, 1.9)], 40)
    spun(p, "Accent", (-1.1, -8.6, 0), (-0.7, -8.6, 0), [(0, 1.95), (0.5, 1.9), (1, 1.6)], 40)
    spun(p, "Hardware", (-0.8, -8.6, 0), (-0.35, -8.6, 0), [(0, 1.55), (1, 1.35)], 40)
    for i in range(16):
        a = TAU * i / 16
        e = Vector((0, math.cos(a), math.sin(a)))
        o = Vector((-0.45, -8.6, 0))
        pipe(p, "Gold", [o + e * 0.62, o + e * (1.45 if i % 2 == 0 else 1.15)], 0.07, 4, 1)
    spun(p, "Glow", (-0.45, -8.6, 0), (-0.12, -8.6, 0), [(0, 0.6), (0.6, 0.45), (1, 0.2)], 24)
    pipe(p, "Gold", arcpts(Vector((-0.4, -8.6, 0)), Vector(Y), Vector(Z), 1.68, 0, TAU, 48), 0.09, 6, 1)
    for s in (1, -1):
        p.horn("Hardware", [(-1.9, -7.8, s * 1.7), (-1.6, -5.0, s * 3.4), (-0.6, -2.4, s * 4.4), (0.4, -0.8, s * 4.7)], [0.75, 0.55, 0.55, 0.6], 8)
        p.horn("Accent", [(-1.2, -7.8, s * 2.1), (-1.0, -5.0, s * 3.8), (-0.05, -2.4, s * 4.8), (0.9, -0.9, s * 5.1)], [0.13, 0.12, 0.12, 0.12], 6)
        braid(p, [(-2.2, -6.8, s * 1.4), (-1.9, -4.2, s * 2.0), (-1.2, -2.0, s * 3.4), (0.2, 0.4, s * 3.9)], 0.2, "Gold", "Copper")

    # ------------------------------------------------------------------ the two guns
    def gun(s):
        z = s * BZ
        o = Vector((BX, 0, 0))
        T_ = Matrix.Translation((BX, 0, z))
        V_ = lambda x, y, c=0: Vector((x, y, z + s * c))
        p.slab("Hardware", frame((BX - 1.25, 0, z), Y, Z), box(-1.6, -0.95, 4.3, 0.95, 0.4), 2.4, 0.18)
        f = frame((BX + 1.15, 0, z), Y, Z)
        plate = [(-1.4, -0.85), (0, -1.15), (3.2, -1.05), (4.7, -0.5), (4.7, 0.5), (3.2, 1.05), (0, 1.15), (-1.4, 0.85)]
        p.slab("Primary", f, plate, 0.42, 0.13)
        p.band("Accent", f, plate, 0.06, 0.2, 0.42, 0.12)
        p.slab("Secondary", f @ Matrix.Translation((0, 0, 0.38)), [(-0.6, -0.55), (2.6, -0.55), (3.7, 0), (2.6, 0.55), (-0.6, 0.55), (-0.1, 0)], 0.12, 0.04)
        # a feather of gold lies on each side plate
        g_ = f @ Matrix.Translation((0, 0, 0.54))
        pipe(p, "Gold", [g_ @ Vector((a, c, 0)) for a, c in ((0, -0.02), (1.4, 0.08), (3.2, 0))], 0.06, 6, 4)
        for i in range(8):
            a = 0.2 + i * 0.34
            for c in (1, -1):
                pipe(p, "Gold", [g_ @ Vector((a, 0, 0)), g_ @ Vector((a + 0.5, c * (0.42 - abs(i - 3.5) * 0.05), 0))], 0.035, 4, 1)
        for a in (-0.95, 4.2):
            spun(p, "Gold", f @ Vector((a, 0, 0.4)), f @ Vector((a, 0, 0.72)), [(0, 0.32), (0.4, 0.28), (0.7, 0.17), (1, 0.05)], 14)
        for a in (-0.7, 0.4, 2.6, 3.6):
            for c in (-0.78, 0.78):
                p.bolt(f, a, c, 0.42, 0.15, "Gold")
        # the breech behind: a buffer with rings
        tube(p, "Hardware", [(-4.0, 0.3), (-4.0, 0.7), (-3.6, 0.9), (-1.9, 0.9), (-1.5, 0.7), (-1.5, 0.3)], 32, T_)
        for y in (-3.4, -2.6):
            hoop(p, "Accent", y, y + 0.3, 0.7, 1.02, 0.09, 32, T_)
        spun(p, "Gold", (BX, -4.55, z), (BX, -3.95, z), [(0, 0.08), (0.5, 0.42), (1, 0.55)], 20)
        hoop(p, "Primary", 4.1, 5.0, 0.5, 1.22, 0.2, 36, T_)
        hoop(p, "Accent", 4.95, 5.2, 0.5, 1.28, 0.07, 36, T_)
        # the long thin barrel
        tube(p, "Hardware", [(5.0, 0.3), (5.0, 0.62), (9.6, 0.56), (9.7, 0.46), (11.8, 0.4), (11.8, 0.22)], 28, T_)
        coil(p, "Accent", (BX, 5.3, z), (BX, 9.3, z), 0.84, 9, 0.16, 8, 20)
        for y in (9.3, 9.8):
            hoop(p, "Gold" if y > 9.5 else "Primary", y, y + 0.42, 0.4, 1.02 if y > 9.5 else 1.16, 0.11, 32, T_)
        for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
            c = Vector((BX + math.cos(a) * 1.04, 0, z + math.sin(a) * 1.04))
            spun(p, "Detail", c + yv_(5.0), c + yv_(9.6), [(0, 0.1), (1, 0.1)], 8)
        for y in (10.6,):
            hoop(p, "Primary", y, y + 0.46, 0.35, 0.74, 0.1, 28, T_)
            hoop(p, "Gold", y + 0.46, y + 0.56, 0.35, 0.6, 0.03, 28, T_)
        for y in (11.15,):
            tube(p, "Glow", [(y, 0.42), (y, 0.52), (y + 0.4, 0.51), (y + 0.4, 0.42)], 24, T_)
        # the wide flash cone: black with a thin gold lip, four small gold feathers laid along it
        tube(p, "Primary", [(11.6, 0.28), (11.6, 0.66), (12.1, 0.76), (14.6, 1.6), (14.75, 1.6), (14.75, 1.4), (12.6, 0.52), (12.1, 0.26)], 40, T_)
        tube(p, "Accent", [(14.55, 1.5), (14.55, 1.7), (14.75, 1.8), (15.0, 1.7), (15.0, 1.45), (14.78, 1.4)], 40, T_)
        hoop(p, "Accent", 11.9, 12.25, 0.5, 0.98, 0.07, 32, T_)
        for i in range(6):
            a = TAU * i / 6 + 0.52
            e = Vector((math.cos(a), 0, math.sin(a)))
            t = Vector((-e.z, 0, e.x))
            c = Vector((BX, 0, z))
            pipe(p, "Gold", [c + e * 0.84 + yv_(12.3), c + e * 1.66 + yv_(14.5)], 0.07, 5, 1)
            for k in range(1, 5):
                y = 12.3 + k * 0.44
                r_ = 0.84 + 0.82 * (y - 12.3) / 2.2
                for sg in (1, -1):
                    pipe(p, "Accent", [c + e * r_ + yv_(y), c + e * (r_ + 0.1) + t * sg * 0.28 + yv_(y + 0.3)], 0.035, 4, 1)
        # ---- the shells: a rack on the outer face of each receiver, tips of pale star metal
        zz = 1.75
        for i in range(5):
            y = -0.6 + i * 1.12
            spun(
                p,
                "Accent",
                (BX - 1.5, y, z + s * zz),
                (BX + 0.7, y, z + s * zz),
                [(0, 0.4), (0.04, 0.5), (0.1, 0.4), (0.14, 0.48), (0.86, 0.46), (0.95, 0.37), (1, 0.36)],
                20,
            )
            spun(p, "Hardware", (BX + 0.65, y, z + s * zz), (BX + 1.3, y, z + s * zz), [(0, 0.4), (1, 0.37)], 18)
            spun(p, "Glow", (BX + 1.28, y, z + s * zz), (BX + 1.95, y, z + s * zz), [(0, 0.34), (0.45, 0.27), (1, 0.03)], 14)
            spun(p, "Gold", (BX - 0.4, y, z + s * zz), (BX - 0.15, y, z + s * zz), [(0, 0.53), (1, 0.53)], 20)
        for x in (BX - 1.05, BX + 0.2):
            p.slab(
                "Primary",
                frame((x - 0.18, 0, z), Y, Z),
                [
                    (a, s * c)
                    for a, c in (
                        [(-1.25, 0.9), (4.4, 0.9), (4.4, 1.5), (4.0, 1.6), (-0.9, 1.6), (-1.25, 1.5)]
                        if s > 0
                        else [(-1.25, 1.5), (-0.9, 1.6), (4.0, 1.6), (4.4, 1.5), (4.4, 0.9), (-1.25, 0.9)]
                    )
                ],
                0.36,
                0.06,
            )
            pipe(p, "Accent", [(x, -1.25, z + s * 1.55), (x, -1.15, z + s * 2.2), (x, 4.25, z + s * 2.2), (x, 4.4, z + s * 1.55)], 0.09, 8, 3)
        # the star's pole: a short gold pin that reaches from the receiver towards the star
        spun(p, "Hardware", (S.x, S.y, z - s * 0.7), (S.x, S.y, s * 3.25), [(0, 0.85), (0.4, 0.7), (1, 0.32)], 24)
        spun(p, "Gold", (S.x, S.y, s * 3.3), (S.x, S.y, s * 2.7), [(0, 0.34), (0.4, 0.52), (1, 0.05)], 20)
        hoop_ = lambda zz_, r: pipe(p, "Accent", arcpts(Vector((S.x, S.y, s * zz_)), Vector(X), Vector(Y), r, 0, TAU, 40), 0.09, 6, 1)
        hoop_(3.35, 0.72)
        hoop_(3.75, 0.9)

    gun(1)
    gun(-1)
    # one low bridge that holds the barrels' jackets to the body stays behind the star, so the air in front is clear
    # ------------------------------------------------------------------ the star, and the rings that hold it
    st = b.node("star", S, None, 0)
    st.loft(
        "Glow",
        F,
        [
            [(math.sin(f) * math.cos(TAU * i / 40) * SR, math.sin(f) * math.sin(TAU * i / 40) * SR, math.cos(f) * SR) for i in range(40)]
            for f in [math.pi * (1 - (k + 0.02) / 20.04) for k in range(21)]
        ],
    )

    def ring(name, r, th, n_):
        q = b.node(name, S, None, 0)
        for rad, ch, w in ((r, "Primary", th), (r + th * 0.9, "Accent", 0.055), (r - th * 0.9, "Accent", 0.055)):
            pipe(q, ch, arcpts(Vector(), Vector(Y), Vector(Z), rad, 0, TAU, 72), w, 8 if w == th else 4, 1)
        for i in range(n_):
            a = TAU * i / n_
            e = Vector((0, math.cos(a), math.sin(a)))
            spun(q, "Gold", e * r - Vector((th * 1.8, 0, 0)), e * r + Vector((th * 1.8, 0, 0)), [(0, 0.08), (0.25, 0.2), (0.75, 0.2), (1, 0.08)], 8)
            pipe(q, "Gold", [e * (r + th * 1.2), e * (r + th * 2.6)], 0.05, 4, 1)

    ring("ringA", 3.15, 0.17, 8)
    ring("ringB", 3.55, 0.11, 6)
    # ------------------------------------------------------------------ feathers that have come loose and fall into the star
    for i in range(7):
        q = b.node(f"loose{i}", Vector((2.6, S.y, S.z)), None, 0)
        feather(q, [Vector((0, 0, -1.6)), Vector((0, 0.5, -0.55)), Vector((0, 0.55, 0.65)), Vector((0, 0, 1.7))], 0.66, 500 + i, 0.42, barbs=8, quill=0.6)
    chips(p, 10, 4, "Primary", 0.6)
    b.shine = dict(
        Primary=(0.75, 0.38),
        Secondary=(0.6, 0.42),
        Accent=(0.95, 0.26),
        Hardware=(0.75, 0.4),
        Detail=(0.9, 0.3),
        Copper=(0.9, 0.3),
        Red=(0.3, 0.4),
        Gold=(0.9, 0.2),
        Ivory=(0.3, 0.4),
    )

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    b.nodes = [(n, q, *REST.get(n, (at, turn))) for n, q, at, turn in b.nodes if n not in GONE]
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
