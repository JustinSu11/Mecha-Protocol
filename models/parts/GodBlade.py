"""Divine Verdict. An executioner's sword: broad, straight, round blunt end. Its edge is light held between gold rails. y forward, z up, x thin. Mount at y = -22, tip at +22.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "God"
PAINTS = {
    "Primary": "#e9e7de",
    "Secondary": "#20243a",
    "Accent": "#27408f",
    "Hardware": "#121318",
    "Detail": "#b9c0cc",
    "Gold": "#f0b428",
    "Ivory": "#f4f1e6",
    "Copper": "#c98a2c",
}
MESHES = {
    "Accent.HaloA": [("wheelR", ("Gold", "Primary")), ("wheelL", ("Gold", "Primary"))],
    "Detail.HaloB": [("sign*", ("Accent", "Gold"))],
    "Glow.HaloB": [("mark*", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Gold",))],
    "Primary": [("*", ("Hardware", "Detail", "Accent", "Primary", "Ivory", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ada690"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "sign0": ((1.72, -5.6, 0.0), (0.0, -0.0, 0.0)),
    "mark0": ((1.62, -5.6, 0.0), (0.0, -0.0, 0.0)),
    "sign1": ((0.918, -5.8, 4.808), (0.0, -0.7854, 0.0)),
    "mark1": ((1.154, -5.8, 4.808), (0.0, -0.7854, 0.0)),
    "sign2": ((0.0, -5.588, 5.72), (-0.0, -1.5708, 0.0)),
    "mark2": ((0.0, -5.588, 5.62), (-0.0, -1.5708, 0.0)),
    "sign3": ((-0.918, -5.401, 4.808), (-0.0, -2.3562, -0.0)),
    "mark3": ((-1.202, -5.401, 4.808), (-0.0, -2.3562, -0.0)),
    "sign4": ((-1.72, -5.623, 0.0), (-0.0, -3.1416, -0.0)),
    "mark4": ((-1.62, -5.623, 0.0), (-0.0, -3.1416, -0.0)),
    "sign5": ((-0.918, -5.798, -4.808), (-0.0, 2.3562, -0.0)),
    "mark5": ((-1.141, -5.798, -4.808), (-0.0, 2.3562, -0.0)),
    "sign6": ((0.0, -5.565, -5.72), (-0.0, 1.5708, 0.0)),
    "mark6": ((0.0, -5.565, -5.62), (-0.0, 1.5708, 0.0)),
    "sign7": ((0.918, -5.404, -4.808), (0.0, 0.7854, 0.0)),
    "mark7": ((1.202, -5.404, -4.808), (0.0, 0.7854, 0.0)),
    "wingB": ((0.0, 0.0, 1.062), None),
    "wingT": ((0.0, 0.0, -1.062), None),
}
# How far the farthest point is from the middle, along each axis.
OVER = (2.204, 22.424, 6.225)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    n = np.atleast_2d(np.asarray(_facing, float))
    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    lin = lambda c: ((np.asarray(c, float) / 255 / 2.6 + 0.2157 + 0.055) / 1.055) ** 2.4
    paint = ((np.array([int(GLOW[i : i + 2], 16) for i in (1, 3, 5)]) / 255 + 0.055) / 1.055) ** 2.4
    tone = lambda c: np.clip(lin(c) / paint, 0, 1)
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
    # The edge is a white-hot line in a gold halo that deepens toward the steel, the heart a beam, the drum a sun.
    flow = grain(points * np.array([1, 0.45, 1.3]), 1.0) * 0.65 + grain(points, 2.1) * 0.35
    out = mix(tone((255, 236, 170)), tone((255, 170, 20)), between(0.05, 0.17, abs(x)))
    out = mix(out, tone((185, 100, 0)), between(0.2, 0.36, abs(x)) * (1.3 - between(0.35, 0.65, flow)))
    h = abs(z) / 1.4
    beam = mix(mix(tone((95, 45, 0)), tone((215, 135, 0)), between(0.3, 0.7, flow)), tone((255, 240, 185)), np.exp(-h * h * 9))
    out = np.where(((h < 1.1) & (y > -8.4) & (y < 16.1) & (abs(x) < 0.5))[:, None], beam, out)
    r = np.hypot(y + 15, z)
    a = np.arctan2(z, y + 15)
    sun = mix(tone((150, 75, 0)), tone((255, 190, 30)), between(-0.3, 0.6, np.sin(a * 16) + (flow - 0.5)))
    sun = mix(sun, tone((255, 244, 200)), 1 - between(0.5, 2.4, r))
    out = np.where((r < 3.6)[:, None], sun, out)
    return np.where(((abs(x) > 1.2) | (abs(z) > 5.2))[:, None], tone((255, 232, 160)), out)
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
    b = Remake("GodBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    r_ = random.Random(11)

    def ccw(o):
        A = sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o)))
        return list(o) if A > 0 else list(o)[::-1]

    def plate(q, ch, o, h, c=0.14, x=0.0):
        q.slab(ch, frame((x - h, 0, 0), Y, Z), ccw(o), 2 * h, min(c, h * 0.45), both=True)

    def face2(q, ch, o, x, d, c=0.05):
        """The same raised piece on both flat sides."""
        q.slab(ch, frame((x, 0, 0), Y, Z), ccw(o), d, c)
        q.slab(ch, frame((-x, 0, 0), (0, -1, 0), Z), ccw([(-y, z) for y, z in o]), d, c)

    def bolts(q, pts, x, size=0.22, ch="Detail"):
        for y, z in pts:
            q.bolt(frame((x, y, z), Y, Z), 0, 0, 0, size, ch)
            q.bolt(frame((-x, y, z), (0, -1, 0), Z), 0, 0, 0, size, ch)

    def ip(line, y):
        if y <= line[0][0]:
            return line[0][1]
        for (a, za), (c, zc) in zip(line, line[1:]):
            if y <= c:
                return za + (zc - za) * (y - a) / (c - a)
        return line[-1][1]

    def seg(line, a, c, dz=0.0):
        return [(a, ip(line, a) + dz)] + [(y, z + dz) for y, z in line if a < y < c] + [(c, ip(line, c) + dz)]

    def band(q, ch, lo, hi, a, c, h, cham=0.12):
        plate(q, ch, seg(lo[0], a, c, lo[1]) + seg(hi[0], a, c, hi[1])[::-1], h, cham)

    def edge(q, ch, inner, outer, h):
        """A ground cutting bevel between an inner and an outer line with the same number of points."""
        rings = [[(h, y0, z0), (0.035, y1, z1), (-0.035, y1, z1), (-h, y0, z0)] for (y0, z0), (y1, z1) in zip(inner, outer)]
        q.loft(ch, F, rings)

    # ---------- the U of the edge: along the top, round the blunt end, back along the bottom
    TOPC = [(-8.0, 2.85), (-4.0, 2.88), (0.0, 2.96), (4.0, 3.08), (8.0, 3.26), (12.0, 3.52), (16.0, 3.9), (18.7, 4.1), (19.45, 2.75), (20.0, 1.4)]
    CL = TOPC + [(20.35, 0.0)] + [(y, -z) for y, z in TOPC[::-1]]

    def upath(grow=0.0):
        """The centre line of the rail moved outwards by grow, with sharp mitred corners."""
        out = []
        for i, (y, z) in enumerate(CL):
            ns = []
            for a, c in ((i - 1, i), (i, i + 1)):
                if a < 0 or c >= len(CL):
                    continue
                t = V3((0, CL[c][0] - CL[a][0], CL[c][1] - CL[a][1])).normalized()
                ns.append(V3((0, -t.z, t.y)))
            n = sum(ns, V3()).normalized()
            k = 1 / max(n.dot(ns[0]), 0.5)
            out.append((y + n.y * grow * k, z + n.z * grow * k))
        return out

    def strip(q, ch, a, b_, x0, x1, c=0.08):
        """A bar that follows the U: from offset a to offset b, between the planes x0 and x1."""
        A, B = upath(a), upath(b_)
        q.loft(
            ch, F, [[(x0, ya, za), (x1 - c, ya, za), (x1, (ya + yb) / 2, (za + zb) / 2), (x1 - c, yb, zb), (x0, yb, zb)] for (ya, za), (yb, zb) in zip(A, B)]
        )

    def blade_light(q, a, b_, h0, h1):
        A, B = upath(a), upath(b_)
        q.loft("Glow", F, [[(h0, ya, za), (h1, yb, zb), (-h1, yb, zb), (-h0, ya, za)] for (ya, za), (yb, zb) in zip(A, B)])

    # the two gold rails, one on each face, with a black seat under them and a silver wire on top
    for s in (1, -1):

        def S(q, ch, a, b_, x0, x1, c=0.08):
            A, B = upath(a), upath(b_)
            q.loft(
                ch,
                F,
                [
                    [
                        (s * x0, ya, za),
                        (s * (x1 - c), ya, za),
                        (s * x1, ya + (yb - ya) * 0.3, za + (zb - za) * 0.3),
                        (s * x1, ya + (yb - ya) * 0.7, za + (zb - za) * 0.7),
                        (s * (x1 - c), yb, zb),
                        (s * x0, yb, zb),
                    ]
                    for (ya, za), (yb, zb) in zip(A, B)
                ],
            )

        S(p, "Gold", -0.32, 0.34, 0.42, 1.18, 0.2)
        S(p, "Hardware", -0.8, -0.28, 0.35, 0.96, 0.06)
        S(p, "Ivory", -0.06, 0.08, 1.14, 1.28, 0.03)
    body_ = b.node("edge", (0, 0, 0), None, 0)
    blade_light(body_, 0.25, 0.68, 0.7, 0.7)
    # ---------- the cutting edge: a broad bevel of pale steel outside both rails and across the end, sharp at the end corners
    OTOP = [(-8.3, 3.7), (-5.4, 4.6), (0.0, 4.75), (4.0, 4.9), (8.0, 5.1), (12.0, 5.38), (16.2, 5.65), (21.9, 6.15), (21.15, 4.0), (21.2, 2.0)]
    EDGE_OUT = OTOP + [(21.45, 0.0)] + [(y, -z) for y, z in OTOP[::-1]]
    IN = upath(0.6)

    def toward(k):
        return [(i[0] + (o[0] - i[0]) * k, i[1] + (o[1] - i[1]) * k) for o, i in zip(EDGE_OUT, IN)]

    def facet(q, ch, a, b_, ha, hb):
        q.loft(ch, F, [[(ha, ya, za), (hb, yb, zb), (-hb, yb, zb), (-ha, ya, za)] for (ya, za), (yb, zb) in zip(toward(a), toward(b_))])

    facet(p, "Detail", 0.0, 0.6, 0.56, 0.42)
    for s in (1, -1):
        A, B = toward(0.24), toward(0.46)
        p.loft("Secondary", F, [[(s * 0.5, ya, za), (s * 0.56, ya, za), (s * 0.53, yb, zb), (s * 0.42, yb, zb)] for (ya, za), (yb, zb) in zip(A, B)])
    facet(p, "Ivory", 0.6, 0.985, 0.42, 0.035)
    for a_, h_ in ((0.08, 0.57), (0.6, 0.43)):
        for s in (1, -1):
            pipe(p, "Gold", [(s * h_, y, z) for y, z in toward(a_)], 0.075, 6, 1)
    line = b.node("line", (0, 0, 0), None, 0)
    pipe(line, "Glow", [(0, y, z) for y, z in EDGE_OUT], 0.075, 8, 1)
    # clamps that bridge the two rails and hold the light, each with a gold tooth that runs into the edge
    for seg_, fr in ((0, 0.3), (1, 0.55), (2, 0.7), (3, 0.85), (5, 0.1), (6, 0.2), (7, 0.5), (9, 0.2)):
        for m in (1, -1):
            (ya, za), (yb, zb) = TOPC[seg_], (TOPC + [(20.35, 0.0)])[seg_ + 1]
            t = V3((0, yb - ya, zb - za)).normalized()
            n = V3((0, -t.z, t.y))
            o = V3((0, ya + (yb - ya) * fr, za + (zb - za) * fr))

            def pt(u, v):
                q_ = o + t * u + n * v
                return (q_.y, q_.z * m)

            plate(p, "Secondary", [pt(-0.5, -0.8), pt(0.5, -0.8), pt(0.36, 0.14), pt(-0.36, 0.14)], 1.34, 0.14)
            plate(p, "Gold", [pt(-0.3, -1.15), pt(0.3, -1.15), pt(0.42, -0.72), pt(-0.42, -0.72)], 0.98, 0.12)
            bolts(p, [pt(0, -0.3)], 1.34, 0.2, "Gold")

    # ---------- the white blade inside the rails: two broad bands with openings, and the heart between them
    def zin(y):
        return ip(TOPC, y) - 0.38

    def glyph(q, y, z, k, x, d=0.14, s=1.0, ch="Gold"):
        """An invented sign: three strokes that never cross."""
        D = random.Random(k)
        for row in (1, 0, -1):
            zz = z + row * 0.34 * s
            kind = D.randrange(5)
            if kind == 0:
                face2(
                    q,
                    ch,
                    [(y - 0.36 * s, zz - 0.08 * s), (y + 0.36 * s, zz - 0.08 * s), (y + 0.36 * s, zz + 0.07 * s), (y - 0.36 * s, zz + 0.07 * s)],
                    x,
                    d,
                    0.03,
                )
            elif kind == 1:
                face2(
                    q,
                    ch,
                    [
                        (y - 0.36 * s, zz - 0.11 * s),
                        (y, zz + 0.02 * s),
                        (y + 0.36 * s, zz - 0.11 * s),
                        (y + 0.36 * s, zz + 0.02 * s),
                        (y, zz + 0.14 * s),
                        (y - 0.36 * s, zz + 0.02 * s),
                    ],
                    x,
                    d,
                    0.02,
                )
            elif kind == 2:
                for e in (-0.22, 0.22):
                    face2(q, ch, [(y + (e - 0.1) * s, zz), (y + e * s, zz - 0.11 * s), (y + (e + 0.1) * s, zz), (y + e * s, zz + 0.11 * s)], x, d, 0.02)
            elif kind == 3:
                face2(
                    q, ch, [(y - 0.3 * s, zz - 0.12 * s), (y - 0.14 * s, zz - 0.12 * s), (y + 0.3 * s, zz + 0.1 * s), (y + 0.14 * s, zz + 0.1 * s)], x, d, 0.02
                )
            else:
                face2(
                    q, ch, [(y - 0.36 * s, zz - 0.1 * s), (y - 0.06 * s, zz - 0.1 * s), (y - 0.06 * s, zz + 0.1 * s), (y - 0.36 * s, zz + 0.1 * s)], x, d, 0.02
                )
                face2(
                    q,
                    ch,
                    [(y + 0.1 * s, zz - 0.06 * s), (y + 0.34 * s, zz - 0.06 * s), (y + 0.34 * s, zz + 0.06 * s), (y + 0.1 * s, zz + 0.06 * s)],
                    x,
                    d,
                    0.02,
                )

    cuts = [-7.6, -2.9, 1.8, 6.5, 11.2, 15.6]
    for s in (1, -1):
        for i in range(5):
            a, c = cuts[i] + 0.12, cuts[i + 1] - 0.12
            za, zc = zin(a), zin(c)
            plate(p, "Primary", [(a, 1.55 * s), (c, 1.55 * s), (c, zc * s), (a, za * s)], 0.66, 0.2)
            face2(p, "Ivory", [(a + 0.3, 1.82 * s), (c - 0.3, 1.82 * s), (c - 0.65, (zc - 0.22) * s), (a + 0.65, (za - 0.22) * s)], 0.66, 0.13)
            m = (a + c) / 2
            face2(p, "Accent", [(m - 0.85, 1.9 * s), (m + 0.85, 1.9 * s), (m + 0.66, (zin(m) - 0.24) * s), (m - 0.66, (zin(m) - 0.24) * s)], 0.79, 0.08)
            glyph(p, m, (1.9 + zin(m) - 0.24) / 2 * s, 40 + i + (0 if s > 0 else 10), 0.87, 0.09, 0.85 + 0.06 * i)
            for y in (a + 0.55, c - 0.55):
                bolts(p, [(y, 2.2 * s)], 0.79, 0.19, "Gold")
            for dy in (-1.45, 1.45):
                face2(p, "Gold", [(m + dy - 0.1, 2.0 * s), (m + dy + 0.1, 2.0 * s), (m + dy + 0.1, 2.85 * s), (m + dy - 0.1, 2.85 * s)], 0.79, 0.06)
        # the gold ledge that holds the heart
        plate(p, "Gold", [(-7.8, 1.3 * s), (15.6, 1.3 * s), (15.6, 1.66 * s), (-7.8, 1.66 * s)], 0.92, 0.12)
    # braces across the heart, shaped like open diamonds
    for k, y in enumerate((-2.9, 1.8, 6.5, 11.2)):
        for s in (1, -1):
            face2(p, "Gold", [(y - 0.16, 1.4 * s), (y + 0.16, 1.4 * s), (y + 0.86, 0), (y + 0.42, 0)], 0.45, 0.3, 0.07)
            face2(p, "Gold", [(y - 0.16, 1.4 * s), (y + 0.16, 1.4 * s), (y - 0.42, 0), (y - 0.86, 0)], 0.45, 0.3, 0.07)
        face2(p, "Secondary", [(y - 0.34, 0), (y, -0.42), (y + 0.34, 0), (y, 0.42)], 0.45, 0.42, 0.1)
        bolts(p, [(y, 0)], 0.86, 0.2, "Gold")
    plate(p, "Gold", [(-8.0, -1.45), (15.6, -1.45), (15.6, 1.45), (-8.0, 1.45)], 0.12, 0.04)
    heart = b.node("heart", (0, 0, 0), None, 0)
    plate(heart, "Glow", [(-8.2, -1.4), (15.4, -1.4), (15.9, 0), (15.4, 1.4), (-8.2, 1.4)], 0.4, 0.08)
    # the blunt end: a white crown plate with the three round holes of an executioner's sword
    plate(p, "Primary", [(15.5, -zin(15.5)), (18.4, -3.7), (19.2, -1.8), (19.9, 0), (19.2, 1.8), (18.4, 3.7), (15.5, zin(15.5))], 0.66, 0.22)
    face2(p, "Ivory", [(15.85, -3.0), (18.1, -3.2), (18.8, -1.6), (19.35, 0), (18.8, 1.6), (18.1, 3.2), (15.85, 3.0)], 0.66, 0.13)
    face2(p, "Accent", [(16.1, -0.55), (17.0, -0.55), (17.5, 0), (17.0, 0.55), (16.1, 0.55)], 0.79, 0.08)
    for y, z, r in ((18.45, 0, 0.7), (17.1, 1.95, 0.6), (17.1, -1.95, 0.6)):
        for s in (1, -1):
            spun(p, "Gold", (s * 0.74, y, z), (s * 1.08, y, z), [(0, r), (0.6, r), (1, r * 0.82), (0.99, r * 0.66), (0.2, r * 0.62)], 28)
        spun(body_, "Glow", (-0.9, y, z), (0.9, y, z), [(0, r * 0.66), (1, r * 0.66)], 24)
    # ---------- the seat of judgement: a gold drum that makes the light, with a turning wheel on each face
    YD = -15.0

    def disc(q, ch, x0, x1, r0, r1, n=48, y=YD):
        q.turned(
            ch,
            (x0, y, 0),
            (x1, y, 0),
            [(0, r0 + 0.08), (0, r1 - 0.08), (0.15, r1), (0.85, r1), (1, r1 - 0.08), (1, r0 + 0.08), (0.85, r0), (0.15, r0), (0, r0 + 0.08)],
            n,
        )

    disc(p, "Primary", -1.2, 1.2, 3.35, 4.45)
    for s in (1, -1):
        disc(p, "Gold", s * 1.15, s * 1.5, 4.0, 4.4)
        disc(p, "Gold", s * 1.15, s * 1.45, 3.3, 3.62)
        disc(p, "Hardware", s * 1.15, s * 1.3, 3.62, 4.0)
        for i in range(12):
            a = TAU * i / 12 + 0.26
            y, z = YD + math.cos(a) * 3.82, math.sin(a) * 3.82
            p.bolt(frame((s * 1.3, y, z), (0, s, 0), Z), 0, 0, 0, 0.25, "Gold")
    drum = b.node("lens", (0, 0, 0), None, 0)
    spun(drum, "Glow", (-0.55, YD, 0), (0.55, YD, 0), [(0, 3.3), (0.3, 3.4), (0.7, 3.4), (1, 3.3)], 48)
    for s, name in ((1, "wheelR"), (-1, "wheelL")):
        w = b.node(name, (0, YD, 0), None, 0.02)

        def dsc(ch, x0, x1, r0, r1):
            disc(w, ch, x0, x1, r0, r1, 48, 0)

        dsc("Gold", s * 0.75, s * 1.25, 2.75, 3.15)
        dsc("Gold", s * 0.75, s * 1.15, 1.35, 1.65)
        for i in range(8):
            a = TAU * i / 8
            e = V3((0, math.cos(a), math.sin(a)))
            t = V3((0, -math.sin(a), math.cos(a)))
            X0 = V3((s * 0.98, 0, 0))
            w.horn("Gold", [e * 1.55 + X0, e * 2.2 + t * 0.34 + X0, e * 2.85 + t * 0.12 + X0], [0.2, 0.24, 0.16], 8)
            w.horn("Gold", [e * 1.55 + X0, e * 2.2 - t * 0.34 + X0, e * 2.85 - t * 0.12 + X0], [0.2, 0.24, 0.16], 8)
            spun(w, "Primary", e * 2.95 + V3((s * 1.2, 0, 0)), e * 2.95 + V3((s * 1.45, 0, 0)), [(0, 0.24), (0.6, 0.22), (1, 0.1)], 10)
        spun(w, "Primary", (s * 0.7, 0, 0), (s * 1.45, 0, 0), [(0, 1.3), (0.5, 1.3), (1, 0.85)], 32)
        spun(w, "Gold", (s * 1.4, 0, 0), (s * 1.8, 0, 0), [(0, 0.6), (0.6, 0.5), (1, 0.15)], 8)
    # the yoke of the drum: white jaws above and below, gold conduits into the rails
    for s in (1, -1):
        plate(p, "Secondary", [(-20.4, 2.6 * s), (-17.6, 4.0 * s), (-16.2, 5.3 * s), (-18.6, 5.3 * s), (-20.4, 4.0 * s)], 0.95, 0.2)
        plate(p, "Primary", [(-12.8, 4.2 * s), (-11.0, 3.6 * s), (-7.4, 3.3 * s), (-7.4, 4.3 * s), (-10.2, 5.0 * s), (-12.8, 5.3 * s)], 1.3, 0.25)
        face2(p, "Gold", [(-12.0, 4.5 * s), (-10.4, 4.2 * s), (-8.2, 3.85 * s), (-10.3, 4.65 * s)], 1.3, 0.14)
        bolts(p, [(-12.4, 4.7 * s), (-8.0, 3.7 * s), (-19.6, 3.8 * s), (-17.6, 4.7 * s)], 1.3, 0.24, "Gold")
        for sx in (1, -1):
            pipe(p, "Gold", [(sx * 1.3, -16.0, 4.7 * s), (sx * 1.75, -14.4, 5.45 * s), (sx * 1.75, -12.6, 5.4 * s), (sx * 1.4, -11.4, 4.7 * s)], 0.24, 10, 5)
            pipe(p, "Detail", [(sx * 1.1, -11.6, 2.9 * s), (sx * 1.55, -10.4, 2.3 * s), (sx * 1.4, -8.8, 2.1 * s), (sx * 0.9, -7.6, 2.4 * s)], 0.2, 8, 5)
        # the forte: a black collar where the blade leaves the seat
        plate(p, "Secondary", [(-10.2, 0.2 * s), (-7.6, 0.2 * s), (-7.0, 1.5 * s), (-7.6, 3.4 * s), (-9.4, 3.3 * s), (-10.6, 1.8 * s)], 1.3, 0.25)
        face2(p, "Gold", [(-9.8, 0.7 * s), (-8.0, 0.7 * s), (-7.7, 1.5 * s), (-8.2, 2.7 * s), (-9.2, 2.6 * s), (-10.1, 1.7 * s)], 1.3, 0.14)
        bolts(p, [(-9.0, 1.6 * s)], 1.44, 0.34, "Detail")
    lug(p, (0, -22.0, 0), (0, -20.2, 0), 2.2)
    plate(p, "Hardware", [(-20.8, -3.2), (-19.9, -3.2), (-18.6, -1.4), (-18.6, 1.4), (-19.9, 3.2), (-20.8, 3.2)], 1.65, 0.2)
    for s in (1, -1):
        bolts(p, [(-20.35, 2.6 * s), (-19.6, 1.4 * s)], 1.65, 0.24, "Gold")
    # ---------- the wards: two white wings that float free and sweep forward over the base
    for s, name in ((1, "wingT"), (-1, "wingB")):
        q = b.node(name, (0, 0, 0), None, 0.03)

        def blade(ch, mid, w, h, c=0.12):
            top = [(y, (z + w[i]) * s) for i, (y, z) in enumerate(mid)]
            low = [(y, (z - w[i]) * s) for i, (y, z) in enumerate(mid)]
            plate(q, ch, top + low[::-1], h, c)

        mid = [(-19.4, 5.5), (-16.6, 5.55), (-13.8, 5.7), (-11.4, 6.1), (-9.2, 7.0)]
        blade("Primary", mid, [0.35, 0.62, 0.6, 0.42, 0.03], 0.62, 0.16)
        blade("Gold", [(y, z + d) for (y, z), d in zip(mid, (0.3, 0.55, 0.52, 0.36, 0.02))], [0.12, 0.16, 0.15, 0.11, 0.02], 0.74, 0.07)
        blade("Gold", [(y + 0.2, z - d) for (y, z), d in zip(mid, (0.3, 0.55, 0.52, 0.36, 0.02))], [0.1, 0.13, 0.12, 0.09, 0.02], 0.7, 0.06)
        for y, z in mid[1:4]:
            spun(q, "Accent", (-0.85, y, z * s), (0.85, y, z * s), [(0, 0.2), (0.2, 0.34), (0.8, 0.34), (1, 0.2)], 16)
    # ---------- the signs of law, turning round the base
    b.spots["signs"] = 8
    for i in range(8):
        q = b.node(f"sign{i}", (0, -5.6, 0), None, 0.03)
        plate(q, "Gold", [(-1.15, -0.95), (-0.7, -1.4), (0.7, -1.4), (1.15, -0.95), (1.15, 0.95), (0.7, 1.4), (-0.7, 1.4), (-1.15, 0.95)], 0.2, 0.07)
        face2(q, "Accent", [(-0.9, -1.02), (0.9, -1.02), (0.9, 1.02), (-0.9, 1.02)], 0.2, 0.08)
        g_ = b.node(f"mark{i}", (0, -5.6, 0), None, 0)
        glyph(g_, 0, 0, 100 + i * 7, 0.28, 0.1, 1.9, "Glow")
    b.shine = dict(
        Primary=(0.35, 0.34),
        Secondary=(0.7, 0.36),
        Accent=(0.3, 0.4),
        Hardware=(0.75, 0.42),
        Detail=(0.85, 0.38),
        Gold=(0.88, 0.3),
        Ivory=(0.2, 0.4),
        Copper=(0.9, 0.3),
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
