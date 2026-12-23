"""Last Harvest. A war scythe straightened into a blade: a spine of iron and bone, a soul channel, and edge plates that float off it. y forward, z up, x thin. Mount at y = -22, tip at +22.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Extinction"
PAINTS = {
    "Primary": "#262d36",
    "Secondary": "#3b4652",
    "Accent": "#127a4c",
    "Hardware": "#101115",
    "Detail": "#aab8ba",
    "Copper": "#8fa39a",
    "Gold": "#e8dfc0",
    "Ivory": "#e6dcc0",
    "Foam": "#4a5860",
}
MESHES = {
    "Glow.HaloA": [("seam*", ("Glow",))],
    "Primary.HaloA": [("plate*", ("Detail", "Foam", "Ivory", "Primary", "Secondary"))],
    "Detail.HaloB": [("wheel", ("Accent", "Detail", "Hardware", "Ivory"))],
    "Glow": [("*", ("Glow",))],
    "Hardware": [("*", ("Ivory",))],
    "Primary": [("*", ("Detail", "Secondary", "Hardware", "Accent", "Primary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#93ad9e"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"plate5": ((0.0, 0.0, 0.023), None)}
# How far the farthest point is from the middle, along each axis.
OVER = (2.204, 22.424, 6.601)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    n = np.atleast_2d(np.asarray(_facing, float))
    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    lin = lambda c: ((np.asarray(c, float) / 255 / 2.6 + 0.2157 + 0.055) / 1.055) ** 2.4
    paint = ((np.array([int(GLOW[i : i + 2], 16) for i in (1, 3, 5)]) / 255 + 0.055) / 1.055) ** 2.4
    tone = lambda c: np.clip(lin(c) / paint, 0, 1)
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
    # Ghost light: pale wisps that twist through deep green. The hourglass has sand in dark glass.
    twist = z * 1.3 + (grain(points * np.array([1, 0.6, 0.6]), 1.0) - 0.5) * 3.2
    a = grain(np.stack([x, y * 0.34, twist], 1), 1.0) * 0.65 + grain(np.stack([x, y * 0.8, twist * 2.2], 1), 1.0) * 0.35
    out = mix(tone((0, 100, 60)), tone((20, 220, 120)), between(0.4, 0.58, a))
    out = mix(out, tone((190, 255, 220)), between(0.6, 0.74, a))
    seam = mix(tone((40, 245, 140)), tone((195, 255, 222)), between(0.45, 0.7, grain(points, 0.9)))
    out = np.where((abs(x) > 0.3)[:, None], seam, out)
    glass = (abs(y + 13) < 1.9) & (abs(z) < 3.7)
    heap = -1.75 + 0.9 * (1 - between(0, 1.6, np.hypot(x, y + 13)))
    sand = ((z > 0.3) & (z < 1.9)) | (z < heap) | ((np.minimum(abs(x), abs(y + 13)) < 0.24) & (z < 0.6))
    grains = mix(tone((20, 190, 90)), tone((190, 255, 205)), between(0.3, 0.7, grain(points, 3.2)))
    shell = mix(tone((0, 30, 22)), tone((15, 120, 80)), between(0.75, 1.0, abs(n[:, 1]) + 0 * x))
    return np.where(glass[:, None], np.where(sand[:, None], grains, shell), out)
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
    b = Remake("ExtinctionBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    r_ = random.Random(10)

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

    def ground(q, inner, outer, h):
        """A dark ground bevel that ends in a thin bright line."""
        mid = [(y0 + (y1 - y0) * 0.7, z0 + (z1 - z0) * 0.7) for (y0, z0), (y1, z1) in zip(inner, outer)]
        rings = [[(h, y0, z0), (h * 0.34, y1, z1), (-h * 0.34, y1, z1), (-h, y0, z0)] for (y0, z0), (y1, z1) in zip(inner, mid)]
        q.loft("Foam", F, rings)
        edge(q, "Detail", mid, outer, h * 0.34)

    def cr(pts, n=6):
        """A smooth line through (y, z) points."""
        return [(v.y, v.z) for v in _curve([V3((0, y, z)) for y, z in pts], n)]

    ST = cr([(-9.0, 3.0), (-3.0, 4.7), (4.0, 5.75), (10.5, 5.35), (15.5, 3.8), (19.2, 1.1), (21.1, -2.2), (21.9, -5.9)])
    SB = cr([(-9.0, 0.4), (-3.0, 1.6), (4.0, 2.55), (10.5, 2.1), (14.8, 0.7), (17.8, -1.2), (20.2, -3.5), (21.9, -5.9)])

    def at(line, y):
        return ip(line, y)

    # ---------- the spine: two iron rails with the spine of something large between them
    def rail(line, dz0, dz1, a, c, h, ch, cham=0.14):
        n = 34
        ys = [a + (c - a) * i / n for i in range(n + 1)]
        plate(p, ch, [(y, at(line, y) + dz0) for y in ys] + [(y, at(line, y) + dz1) for y in ys][::-1], h, cham)

    rail(ST, -0.72, 0, -9.0, 19.0, 1.02, "Primary", 0.2)
    rail(SB, 0, 0.55, -9.0, 17.6, 0.95, "Primary", 0.18)
    rail(ST, -0.2, 0.08, -8.6, 18.8, 1.14, "Detail", 0.08)
    rail(SB, -0.06, 0.16, -8.6, 17.4, 1.06, "Accent", 0.08)
    rail(SB, 0.3, 1.35, -9.0, 17.0, 0.2, "Hardware", 0.08)
    # the hooked beak: one heavy point that the spine runs into
    plate(
        p,
        "Primary",
        [(17.2, at(SB, 17.2)), (19.0, at(ST, 19.0) - 0.7), (19.3, at(ST, 19.3)), (20.4, -0.6), (21.3, -2.9), (22.0, -6.0), (20.2, -4.2), (18.8, -2.4)],
        0.9,
        0.25,
    )
    edge(p, "Detail", [(17.0, -0.75), (18.5, -2.35), (20.0, -4.05), (21.1, -5.2)], [(16.6, -1.35), (18.0, -3.1), (19.7, -4.9), (22.0, -6.0)], 0.6)
    face2(p, "Ivory", [(18.0, -0.6), (19.3, 0.0), (20.3, -1.7), (21.1, -4.0), (19.6, -2.4)], 0.9, 0.2)
    bolts(p, [(18.4, -0.7), (19.5, -1.2), (20.3, -2.6)], 1.1, 0.22)
    # vertebrae in the channel, smaller towards the tip
    y = -7.6
    i = 0
    while y < 16.2:
        top, bot = at(ST, y) - 0.72, at(SB, y) + 0.55
        zm = (top + bot) / 2
        h = (top - bot) / 2
        s = 1.05 - 0.016 * max(y, 0)
        sl = (at(ST, y + 0.6) - at(ST, y - 0.6)) / 1.2
        d = V3((0, 1, sl)).normalized()
        c = V3((0, y, zm))
        spun(
            p,
            "Ivory",
            c - d * 0.55 * s,
            c + d * 0.55 * s,
            [(0, 0.66 * s), (0.16, 0.92 * s), (0.34, 0.7 * s), (0.66, 0.7 * s), (0.84, 0.92 * s), (1, 0.66 * s)],
            16,
        )
        for sx in (1, -1):
            p.horn("Ivory", [c + V3((sx * 0.55, 0, 0)), c + V3((sx * 1.12, -0.35, 0.12)), c + V3((sx * 1.3, -1.0, 0.1))], [0.3 * s, 0.2 * s, 0.05], 8)
            p.horn(
                "Ivory", [c + V3((sx * 0.5, 0.1, 0.1)), c + V3((sx * 0.95, -0.2, h * 0.7)), c + V3((sx * 1.05, -0.75, h + 0.25))], [0.22 * s, 0.17 * s, 0.06], 8
            )
        y += 1.45 * s
        i += 1
    # iron clamps that tie the two rails, each with a bone crest raked back over the top
    for k, y in enumerate((-5.6, 0.2, 6.0, 11.6)):
        top, bot = at(ST, y), at(SB, y)
        for sx in (1, -1):
            p.horn("Secondary", [(sx * 0.9, y + 0.5, top - 0.3), (sx * 1.38, y, (top + bot) / 2), (sx * 0.9, y - 0.5, bot + 0.3)], [0.28, 0.32, 0.28], 6, 0.7)
        plate(p, "Secondary", [(y - 0.2, top - 0.7), (y + 1.0, top - 0.7), (y + 0.8, top + 0.22), (y - 0.1, top + 0.22)], 1.2, 0.14)
        bolts(p, [(y + 0.45, top - 0.25)], 1.2, 0.24)
        bolts(p, [(y - 0.3, bot + 0.25)], 1.0, 0.24)
        p.horn("Ivory", [(0, y + 0.5, top + 0.05), (0, y - 0.7, top + 0.55), (0, y - 2.1, top + 0.42)], [0.42, 0.28, 0.05], 8, 0.6)
    # ribs that hang from the spine over the soul channel and hook backwards
    for k, y in enumerate((-4.4, -1.6, 1.4, 4.4, 7.4, 10.2, 12.8, 15.2)):
        bot = at(SB, y)
        L = 2.0 - 0.06 * abs(y - 3) - (0.3 if y > 12 else 0)
        for sx in (1, -1):
            p.horn(
                "Ivory",
                [
                    (sx * 0.65, y + 0.35, bot + 0.35),
                    (sx * 1.15, y + 0.15, bot - L * 0.45),
                    (sx * 1.0, y - 0.55, bot - L * 0.85),
                    (sx * 0.55, y - 1.35, bot - L),
                ],
                [0.3, 0.26, 0.17, 0.03],
                8,
            )
            spun(p, "Accent", (sx * 0.5, y + 0.35, bot + 0.28), (sx * 1.25, y + 0.35, bot + 0.28), [(0, 0.36), (0.7, 0.36), (1, 0.2)], 8)
    # ---------- the soul in the channel between spine and edge
    EDGEL = cr([(-7.6, -3.2), (-2.0, -4.8), (4.0, -5.45), (9.5, -4.95), (13.5, -4.2), (16.4, -4.6), (18.6, -5.7)])
    PT = [(y, at(SB, y) - 2.55 + (0 if y < 12 else (y - 12) * 0.07)) for y in [-7.4, -4.0, 0, 4.0, 8.0, 11.0, 13.5, 16.0, 18.6]]
    soul = b.node("soul", (0, 0, 0), None, 0)
    ys = [-8.4 + 26.4 * i / 30 for i in range(31)]
    plate(soul, "Glow", [(y, at(SB, y) - 1.9 - 0.25 * math.sin(y * 1.9)) for y in ys] + [(y, at(SB, y) + 0.1) for y in ys][::-1], 0.16, 0.03)
    # ---------- the edge: six plates of black iron that ride on the soul light, each ending in a fang
    cuts = [-7.4, -3.4, 0.8, 5.0, 9.2, 13.2, 17.4]
    for i in range(6):
        a, c = cuts[i] + 0.28, cuts[i + 1] - 0.12
        q = b.node(f"plate{i}", (0, 0, 0), None, 0.03)
        fang = c + 0.9
        top = [(a + 0.5, at(PT, a + 0.5)), ((a + c) / 2, at(PT, (a + c) / 2) - 0.35), (c + 0.35, at(PT, c + 0.35))]
        low = [(a, at(EDGEL, a) + 1.45), ((a + c) / 2, at(EDGEL, (a + c) / 2) + 1.05), (fang, at(EDGEL, fang) + 0.35)]
        plate(q, "Primary", top + low[::-1], 0.72, 0.18)
        ground(q, low, [(a - 0.25, at(EDGEL, a) + 0.35), ((a + c) / 2 + 0.2, at(EDGEL, (a + c) / 2) - 0.05), (fang + 0.25, at(EDGEL, fang) - 0.55)], 0.6)
        # a lighter iron skin, a bone inlay like a jaw, and the green seam that holds it up
        face2(
            q,
            "Secondary",
            [
                (a + 0.75, at(PT, a + 0.75) - 0.3),
                (c, at(PT, c) - 0.3),
                (c + 0.25, at(EDGEL, c) + 1.25),
                ((a + c) / 2, at(EDGEL, (a + c) / 2) + 1.45),
                (a + 0.35, at(EDGEL, a) + 1.85),
            ],
            0.72,
            0.14,
        )
        m = (a + c) / 2
        zt, zb = at(PT, m) - 0.65, at(EDGEL, m) + 1.75
        face2(
            q, "Ivory", [(a + 0.9, zt - 0.1), (a + 1.6, zt - 0.15), (m + 0.3, zb + 0.25), (c - 0.2, zb + 0.1), (c + 0.2, zb - 0.25), (m, zb - 0.15)], 0.86, 0.17
        )
        face2(q, "Ivory", [(m + 0.2, zt - 0.45), (m + 0.85, zt - 0.4), (c - 0.1, zb + 0.65), (c - 0.55, zb + 0.5)], 0.86, 0.14)
        bolts(q, [(a + 0.9, at(PT, a + 0.9) - 0.65), (c - 0.35, at(PT, c - 0.35) - 0.7), (a + 0.8, at(EDGEL, a + 0.8) + 1.75)], 0.9, 0.21)
        g_ = b.node(f"seam{i}", (0, 0, 0), None, 0)
        plate(g_, "Glow", [(y, z + 0.14) for y, z in top] + [(y, z - 0.1) for y, z in top][::-1], 0.5, 0.03)
    # ---------- the socket: the root of the blade held between iron langets
    for sx in (1, -1):
        x = 1.18 * sx
        p.slab(
            "Secondary",
            frame((x - 0.2, 0, 0), Y, Z),
            ccw([(-10.6, -3.4), (-7.4, -3.2), (-5.2, -0.9), (-3.0, 0.9), (-3.6, 1.75), (-6.6, 2.2), (-7.4, 3.6), (-10.6, 3.6)]),
            0.4,
            0.12,
            both=True,
        )
        for y, z in ((-9.8, -2.6), (-9.8, 0), (-9.8, 2.8), (-7.7, -2.3), (-7.6, 2.6), (-5.6, 0.5), (-4.1, 1.2)):
            p.bolt(frame((sx * 1.4, y, z), (0, sx, 0), Z), 0, 0, 0, 0.26)
        pipe(p, "Accent", [(sx * 1.45, -10.4, -1.4), (sx * 1.5, -8.0, -1.2), (sx * 1.45, -5.6, 0.2)], 0.16, 8, 4)
        p.horn("Ivory", [(sx * 1.45, -10.2, 1.3), (sx * 1.65, -8.4, 1.7), (sx * 1.5, -6.6, 0.9), (sx * 1.35, -4.4, 1.1)], [0.34, 0.3, 0.18, 0.03], 10)
    plate(p, "Primary", [(-10.4, -2.9), (-7.8, -2.8), (-5.6, -0.4), (-5.6, 2.0), (-10.4, 3.2)], 0.98, 0.2)
    # ---------- the hourglass: what is left of everyone, running through. The core of the part
    YH = -13.0
    glass = b.node("glass", (0, 0, 0), None, 0)
    spun(
        glass,
        "Glow",
        (0, YH, -3.55),
        (0, YH, 3.55),
        [(0, 1.45), (0.08, 1.75), (0.24, 1.6), (0.46, 0.34), (0.54, 0.34), (0.76, 1.6), (0.92, 1.75), (1, 1.45)],
        40,
    )
    for s in (1, -1):
        spun(p, "Hardware", (0, YH, 3.45 * s), (0, YH, 4.2 * s), [(0, 1.72), (0.3, 2.0), (0.75, 2.0), (1, 1.6)], 32)
        spun(p, "Ivory", (0, YH, 4.15 * s), (0, YH, 4.55 * s), [(0, 1.7), (0.6, 1.6), (1, 1.1)], 16)
        spun(p, "Detail", (0, YH, 3.38 * s), (0, YH, 3.62 * s), [(0, 1.9), (1, 1.9)], 32)
        plate(p, "Primary", [(-16.4, 4.2 * s), (-10.0, 3.3 * s), (-10.0, 4.3 * s), (-11.4, 5.5 * s), (-15.4, 5.7 * s), (-16.6, 5.0 * s)], 1.0, 0.25)
        face2(p, "Accent", [(-15.4, 4.55 * s), (-11.4, 4.1 * s), (-12.0, 5.0 * s), (-14.8, 5.2 * s)], 1.0, 0.14)
        bolts(p, [(-15.6, 5.0 * s), (-11.0, 4.2 * s), (-13.2, 5.15 * s)], 1.14, 0.25)
        for sx in (1, -1):
            # thin bone posts with knuckles, front and back of the glass
            for dy in (-2.0, 2.0):
                a0 = V3((sx * 1.15, YH + dy, 3.9 * s))
                m = V3((sx * 1.5, YH + dy * 1.05, 0))
                p.horn("Ivory", [a0, a0.lerp(m, 0.45) + V3((sx * 0.1, 0, 0)), m], [0.34, 0.2, 0.3], 10)
        spun(p, "Hardware", (-1.8, YH + 2.05 * s, 0), (1.8, YH + 2.05 * s, 0), [(0, 0.28), (0.1, 0.46), (0.9, 0.46), (1, 0.28)], 12)
    hoop_at = along((0, YH, -0.4), (0, YH, 0.4))
    spun(p, "Detail", (0, YH, -0.34), (0, YH, 0.34), [(0, 0.42), (0.2, 0.62), (0.8, 0.62), (1, 0.42)], 24)
    # ---------- the hinge that straightened the scythe: a ratchet wheel, its pawl, and two springs under tension
    w = b.node("wheel", (0, -17.6, 0), None, 0.03)

    def gear(q, r, h, n, ch, x0=0.0):
        pts = []
        for i in range(n):
            for k, rr in ((0, r - 0.42), (0.62, r), (0.7, r - 0.42)):
                a = TAU * (i + k) / n
                pts.append((math.cos(a) * rr, math.sin(a) * rr))
        q.slab(ch, frame((x0 - h, 0, 0), Y, Z), pts, 2 * h, 0.08, both=True)

    gear(w, 2.75, 0.55, 18, "Detail")
    spun(w, "Hardware", (-0.85, 0, 0), (0.85, 0, 0), [(0, 1.95), (0.1, 2.05), (0.9, 2.05), (1, 1.95)], 40)
    for sx in (1, -1):
        for k in range(5):
            a = TAU * k / 5
            e = V3((0, math.cos(a), math.sin(a)))
            t = V3((0, -math.sin(a), math.cos(a)))
            w.horn(
                "Ivory",
                [e * 0.6 + V3((sx * 0.98, 0, 0)), e * 1.3 + t * 0.25 + V3((sx * 1.05, 0, 0)), e * 1.85 + t * 0.7 + V3((sx * 0.9, 0, 0))],
                [0.34, 0.24, 0.08],
                8,
            )
        spun(w, "Accent", (sx * 0.8, 0, 0), (sx * 1.45, 0, 0), [(0, 0.78), (0.6, 0.7), (1, 0.45)], 24)
        spun(w, "Detail", (sx * 1.4, 0, 0), (sx * 1.72, 0, 0), [(0, 0.3), (1, 0.26)], 6)
    for s in (1, -1):
        spring(p, (0, -17.2, 4.35 * s), (0, -20.3, 3.4 * s), 0.55, 7, 0.14, "Detail", "Hardware")
        plate(p, "Hardware", [(-20.6, 2.6 * s), (-19.8, 2.6 * s), (-19.6, 4.0 * s), (-20.6, 4.2 * s)], 1.0, 0.15)
        plate(p, "Secondary", [(-17.6, 3.6 * s), (-16.2, 3.7 * s), (-16.2, 4.9 * s), (-17.2, 4.9 * s)], 0.9, 0.15)
    plate(p, "Primary", [(-17.6, 2.85), (-16.4, 3.0), (-15.6, 4.2), (-17.0, 3.7)], 0.7, 0.12)  # pawl
    for sx in (1, -1):
        x = 1.55 * sx
        p.slab(
            "Primary", frame((x - 0.15, 0, 0), Y, Z), ccw([(-20.4, -1.7), (-17.6, -0.85), (-16.9, 0), (-17.6, 0.85), (-20.4, 1.7)]), 0.3, 0.1, both=True
        ) if False else None
        for z in (-1.0, 1.0):
            pipe(
                p,
                "Secondary",
                [(sx * 1.5, -20.2, z * 1.9), (sx * 1.6, -19.0, z * 2.7), (sx * 1.35, -16.2, z * 2.6), (sx * 1.2, -15.0, z * 1.2), (sx * 1.3, -15.0, 0)],
                0.24,
                10,
                5,
            )
    lug(p, (0, -22.0, 0), (0, -20.2, 0), 2.2)
    plate(p, "Hardware", [(-20.7, -3.0), (-20.1, -3.0), (-20.1, 3.0), (-20.7, 3.0)], 1.8, 0.18)
    for s in (1, -1):
        bolts(p, [(-20.4, 2.45 * s), (-20.4, 1.5 * s)], 1.8, 0.24)
    b.shine = dict(
        Primary=(0.8, 0.36),
        Secondary=(0.75, 0.4),
        Accent=(0.35, 0.38),
        Hardware=(0.75, 0.42),
        Detail=(0.85, 0.42),
        Copper=(0.8, 0.4),
        Gold=(0.2, 0.5),
        Ivory=(0.05, 0.55),
        Foam=(0.8, 0.38),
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
