"""Faultcutter. A blade broken along a fault: the two halves slide past each other on racks and a pinion, lava fills the break. y forward, z up, x thin. Mount at y = -22, tip at +22.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Cataclysm"
PAINTS = {
    "Primary": "#10707a",
    "Secondary": "#2c3540",
    "Accent": "#b82a1c",
    "Hardware": "#131215",
    "Detail": "#aab4be",
    "Copper": "#d98a2b",
    "Red": "#c4261d",
    "Gold": "#f0b41e",
    "Ivory": "#eadcb8",
    "Rock": "#241c20",
    "Foam": "#4a5663",
}
MESHES = {
    "Primary.HaloA": [("upper", ("Accent", "Copper", "Detail", "Foam", "Gold", "Hardware", "Ivory", "Primary", "Rock", "Secondary"))],
    "Secondary.HaloB": [("lower", ("Accent", "Copper", "Detail", "Foam", "Gold", "Hardware", "Ivory", "Primary", "Rock", "Secondary"))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Secondary", "Accent", "Copper", "Red"))],
    "Primary": [("*", ("Hardware", "Primary", "Rock", "Ivory"))],
    "Detail": [("*", ("Detail", "Gold"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad9e81"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {
    "chip0": ((0.94, -6.0, 0.0), (0.0, -0.0, 0.0)),
    "chip1": ((-1.153, -2.479, 4.053), (0.783, -2.0903, 1.1008)),
    "chip2": ((0.228, 0.655, -5.32), (-0.6397, 0.0921, -1.2941)),
    "chip3": ((0.978, 3.371, 4.729), (0.1366, 0.1009, -2.8418)),
    "chip4": ((-1.107, 6.022, -1.073), (-0.6685, -1.7494, 2.1358)),
    "chip5": ((1.224, 9.021, -3.308), (0.9456, 0.1243, -1.813)),
    "chip6": ((-0.675, 12.46, 4.995), (-0.2399, 0.1246, -0.6154)),
    "chip7": ((-1.169, 16.028, -5.081), (0.5678, -1.403, 0.9055)),
    "chip8": ((0.829, 19.295, 2.118), (-1.2613, 0.1027, -1.4303)),
}
# How far the farthest point is from the middle, along each axis.
OVER = (2.272, 22.424, 6.114)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    n = np.atleast_2d(np.asarray(_facing, float))
    x, y, z = points[:, 0], points[:, 1], points[:, 2]
    lin = lambda c: ((np.asarray(c, float) / 255 / 2.6 + 0.2157 + 0.055) / 1.055) ** 2.4
    paint = ((np.array([int(GLOW[i : i + 2], 16) for i in (1, 3, 5)]) / 255 + 0.055) / 1.055) ** 2.4
    tone = lambda c: np.clip(lin(c) / paint, 0, 1)
    mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
    # Lava: white-hot cracks between dark crusts, on a warped pattern of cells.
    u = np.stack([y * 0.8, z * 1.15], 1)
    u = u + np.stack([grain(points, 1.1), grain(points + 7.0, 1.1)], 1) * 0.8
    low = np.floor(u)
    f = u - low
    d1, d2 = np.full(len(u), 9.0), np.full(len(u), 9.0)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cell = low + (ox, oy)
            spot = np.modf(np.abs(np.sin(np.stack([cell @ (127.1, 311.7), cell @ (269.5, 183.3)], 1)) * 43758.5))[0]
            d = np.sqrt(((np.array((ox, oy)) + spot - f) ** 2).sum(1))
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d1, d)
    crack = 1 - between(0.04, 0.3, d2 - d1)
    heat = grain(points * np.array([1, 0.55, 1]), 0.9)
    crust = mix(tone((48, 5, 0)), tone((160, 30, 0)), between(0.3, 0.75, heat))
    hot = mix(tone((255, 112, 0)), tone((255, 232, 130)), between(0.4, 0.72, heat))
    out = mix(crust, hot, crack * 1.15 + between(0.68, 0.88, heat) * 0.65)
    # The plain model only has points on the outline of the lava, so it gets one calm glow there.
    if len(points) == 1:
        out = mix(tone((235, 84, 0)), tone((255, 170, 30)), between(0.3, 0.7, heat))
    return np.where(((abs(x) > 1.15) | (abs(z) > 4.2))[:, None], tone((255, 150, 20)), out)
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
    b = Remake("CataclysmBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    r_ = random.Random(9)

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

    # the fault: the two sides do not match any more, because they have slid
    FAULT = [(-12, 0), (-7, 0.1), (-4.2, 0.85), (-2.4, -0.35), (2.6, -0.2), (4.4, 0.95), (8.6, 0.65), (10.2, -0.55), (14, -0.25), (16, 0.55), (23, 0.9)]
    UB = [(y + 1.6, z + 1.05) for y, z in FAULT]
    LT = [(y - 1.4, z - 1.05) for y, z in FAULT]
    TOPO = [(-7.0, 4.0), (-4.6, 4.9), (1.6, 5.05), (2.8, 5.95), (9.6, 5.75), (10.6, 4.7), (14.6, 4.75), (17.8, 5.35), (22, 1.5)]
    TOPI = [(-7.0, 3.0), (-4.6, 3.75), (1.6, 3.9), (2.8, 4.75), (9.6, 4.55), (10.6, 3.55), (14.6, 3.6), (17.6, 3.9), (20.2, 1.75)]
    BOTO = [(-9.0, -4.1), (-6.6, -5.0), (-1.6, -5.05), (-0.4, -5.95), (6.0, -5.8), (7.0, -4.6), (10.6, -4.7), (14.2, -5.9), (18.0, -1.6)]
    BOTI = [(-9.0, -3.1), (-6.6, -3.85), (-1.6, -3.9), (-0.4, -4.75), (6.0, -4.6), (7.0, -3.45), (10.6, -3.55), (13.8, -4.2), (16.0, -1.8)]

    def ground(q, inner, outer, h):
        """A dark ground bevel that ends in a thin bright line."""
        mid = [(y0 + (y1 - y0) * 0.7, z0 + (z1 - z0) * 0.7) for (y0, z0), (y1, z1) in zip(inner, outer)]
        rings = [[(h, y0, z0), (h * 0.34, y1, z1), (-h * 0.34, y1, z1), (-h, y0, z0)] for (y0, z0), (y1, z1) in zip(inner, mid)]
        q.loft("Foam", F, rings)
        edge(q, "Detail", mid, outer, h * 0.34)

    def half(q, s):
        top = s > 0
        ROOT, END = (-7.0, 19.6) if top else (-9.0, 15.6)
        rail = UB if top else LT
        OUT_, IN_ = (TOPO, TOPI) if top else (BOTO, BOTI)
        # the lip of the break: black iron, stepped and toothed like torn rock
        band(q, "Hardware", (rail, 0 if top else -0.75), (rail, 0.75 if top else 0), ROOT, END, 1.22, 0.22)
        band(q, "Detail", (rail, 0.72 if top else -0.92), (rail, 0.92 if top else -0.72), ROOT, END, 1.34, 0.08)
        for k in range(int((END - ROOT - 1) / 1.35)):
            y = ROOT + 0.8 + 1.35 * k
            z = ip(rail, y)
            d = r_.uniform(0.25, 0.75) * -s
            w = r_.uniform(0.35, 0.6)
            plate(q, "Rock", [(y - w, z + 0.1 * s), (y + w, z + 0.1 * s), (y + w * r_.uniform(-0.6, 0.6), z + d)], r_.uniform(0.62, 0.95), 0.08)
        bolts(q, [(y, ip(rail, y) + 0.38 * s) for y in [ROOT + 0.9 + 2.3 * k for k in range(int((END - ROOT - 1) / 2.3) + 1)]], 1.22, 0.2)
        # the body: four broken plates with slots between them, two with a window and a grille
        cuts = [(ROOT, -1.3), (-0.8, 5.2), (5.7, 12.0), (12.5, END)] if top else [(ROOT, -3.9), (-3.4, 2.4), (2.9, 8.8), (9.3, END - 0.2)]
        zlo = (rail, 0.85) if top else (IN_, -0.1)
        zhi = (IN_, 0.1) if top else (rail, -0.85)
        for i, (a, c) in enumerate(cuts):
            if i in (1, 2):
                band(q, "Primary", zlo, (zlo[0], zlo[1] + 0.55), a, c, 0.8)
                band(q, "Primary", (zhi[0], zhi[1] - 0.55), zhi, a, c, 0.8)
                for u0, u1 in ((a, a + 0.8), (c - 0.8, c)):
                    band(q, "Primary", (zlo[0], zlo[1] + 0.4), (zhi[0], zhi[1] - 0.4), u0, u1, 0.74)
                m = (a + c) / 2
                for k in (-1.0, 1.0):
                    band(q, "Hardware", (zlo[0], zlo[1] + 0.35), (zhi[0], zhi[1] - 0.35), m + k - 0.17, m + k + 0.17, 0.32, 0.05)
            else:
                band(q, "Primary", zlo, zhi, a, c, 0.8, 0.2)
            # a second skin along the outer side of every plate, and its bolts
            o = (zhi[0], zhi[1] - 0.62) if top else zlo
            o2 = zhi if top else (zlo[0], zlo[1] + 0.62)
            face2(q, "Secondary", seg(o[0], a + 0.3, c - 0.3, o[1]) + seg(o2[0], a + 0.3, c - 0.3, o2[1])[::-1], 0.8, 0.16)
            bolts(q, [(y, ip(o[0], y) + o[1] + 0.3) for y in (a + 0.75, (a + c) / 2, c - 0.75)], 0.96, 0.19)
        # strata: the same beds of stone on both halves, but they no longer meet
        beds = [("Ivory", 0, 1.05), ("Accent", 1.25, 0.8), ("Copper", 2.2, 0.35)]
        for base in [-6.0, 1.3, 8.9, 15.2] if top else [-7.6, -1.9, 4.8, 11.0]:
            for ch, off, w in beds:
                a = base + off + (0 if top else 0.2)
                y0 = a - (0.6 if top else -0.6)
                y1 = a + (1.1 if top else -1.1)
                zin = ip(rail, y0) + (0.95 if top else -0.95)
                zout = ip(IN_, y1) - (0.55 if top else -0.55)
                if y1 + w > END - 0.2 or y0 < ROOT + 0.1 or y1 < ROOT + 0.1 or (zout - zin) * s < 0.5:
                    continue
                face2(q, ch, [(y0, zin), (y0 + w, zin), (y1 + w, zout), (y1, zout)], 0.8, 0.26)
        # the ground edge, and a black back iron that carries it
        ground(q, IN_, OUT_, 0.62)
        edge(q, "Hardware", [(y, z - s * 0.5) for y, z in IN_], [(y, z + s * 0.05) for y, z in IN_], 0.98)
        for y, z in IN_[1:-1]:
            plate(q, "Gold", [(y - 0.45, z - s * 0.8), (y + 0.45, z - s * 0.8), (y + 0.3, z + s * 0.25), (y - 0.3, z + s * 0.25)], 1.08, 0.12)
        # the root: a heavy shoe that rides on the guide rail, with the rack that turns the pinion
        zr = 3.0 * s
        plate(q, "Hardware", [(ROOT - 1.4, zr - 1.3), (ROOT + 0.5, zr - 1.3), (ROOT + 0.5, zr + 1.3), (ROOT - 1.4, zr + 1.3)], 1.45, 0.25)
        bolts(q, [(ROOT - 0.9, zr - 0.75), (ROOT - 0.9, zr + 0.75), (ROOT, zr)], 1.45, 0.24)
        plate(q, "Detail", [(-15.0, 2.05 * s), (ROOT - 0.8, 2.05 * s), (ROOT - 0.8, 2.6 * s), (-15.0, 2.6 * s)], 0.75, 0.08)
        for k in range(int((ROOT - 0.8 + 15.0) / 0.72)):
            y = -14.9 + 0.72 * k
            plate(q, "Detail", [(y, 2.1 * s), (y + 0.4, 2.1 * s), (y + 0.28, 1.6 * s), (y + 0.12, 1.6 * s)], 0.75, 0.04)
        spun(q, "Detail", (0, -13.2, 3.25 * s), (0, ROOT - 1.2, 3.25 * s), [(0, 0.52), (1, 0.52)], 24)
        spun(q, "Gold", (0, ROOT - 2.1, 3.25 * s), (0, ROOT - 1.3, 3.25 * s), [(0, 0.66), (0.3, 0.85), (1, 0.85)], 8)

    u = b.node("upper", (0, 0, 0))
    half(u, 1)
    ground(u, [(17.6, 2.2), (19.4, 1.75), (20.4, 1.6)], [(17.8, 1.0), (19.8, 0.7), (22.0, 0.5)], 0.55)
    plate(u, "Hardware", [(17.4, 2.0), (20.6, 1.5), (21.3, 1.05), (19.0, 1.35), (17.4, 1.3)], 0.95, 0.12)
    lo = b.node("lower", (0, 0, 0))
    half(lo, -1)
    # ---------- the break: molten rock, with plates of crust riding on it
    lava = b.node("lava", (0, 0, 0), None, 0)
    plate(
        lava,
        "Glow",
        seg(LT, -8.6, 16.2, -0.45) + [(19.0, ip(LT, 19.0) + 0.7), (21.2, ip(UB, 21.2) - 0.6), (19.2, ip(UB, 19.2) + 0.3)] + seg(UB, -8.6, 16.6, 0.5)[::-1],
        0.42,
        0.05,
    )
    cr = b.node("crust", (0, 0, 0), None, 0.03)
    for k, y in enumerate([-5.6, -2.9, -0.2, 2.0, 4.9, 7.4, 10.0, 12.9, 15.0]):
        a, c = ip(LT, y), ip(UB, y)
        z = a + (c - a) * r_.uniform(0.3, 0.7)
        w, h = r_.uniform(0.65, 1.25), min((c - a) * 0.24, 0.62)
        pts = [(y + math.cos(TAU * i / 7) * w * r_.uniform(0.65, 1.1), z + math.sin(TAU * i / 7) * h * r_.uniform(0.65, 1.15)) for i in range(7)]
        plate(cr, "Rock", pts, r_.uniform(0.54, 0.7), 0.1)
    # ---------- the machine: a pinion between two racks, two rams, the frame they ride in
    g = b.node("gear", (0, -11.6, 0), None, 0.03)

    def gear(q, r, h, n, ch, x=0.0):
        pts = []
        for i in range(n):
            for k, rr in ((0, r - 0.34), (0.2, r), (0.45, r), (0.65, r - 0.34)):
                a = TAU * (i + k) / n
                pts.append((math.cos(a) * rr, math.sin(a) * rr))
        q.slab(ch, frame((x - h, 0, 0), Y, Z), pts, 2 * h, 0.1, both=True)

    gear(g, 1.78, 0.95, 14, "Gold")
    spun(g, "Hardware", (-1.15, 0, 0), (1.15, 0, 0), [(0, 1.0), (0.1, 1.12), (0.9, 1.12), (1, 1.0)], 32)
    spun(g, "Accent", (-1.4, 0, 0), (1.4, 0, 0), [(0, 0.55), (0.08, 0.72), (0.92, 0.72), (1, 0.55)], 24)
    spun(g, "Detail", (-1.62, 0, 0), (1.62, 0, 0), [(0, 0.32), (1, 0.32)], 6)
    for i in range(6):
        a = TAU * i / 6 + 0.5
        y, z = math.cos(a) * 0.9, math.sin(a) * 0.9
        for s in (1, -1):
            g.bolt(frame((s * 1.15, y, z), (0, s, 0), Z), 0, 0, 0, 0.17)
    # side straps that hold the pinion axle
    for s in (1, -1):
        x = 1.72 * s
        p.slab(
            "Secondary",
            frame((x - 0.14, 0, 0), Y, Z),
            ccw([(-16.8, -1.0), (-12.4, -0.75), (-11.6, -0.9), (-10.8, -0.6), (-10.8, 0.6), (-11.6, 0.9), (-12.4, 0.75), (-16.8, 1.0)]),
            0.28,
            0.1,
            both=True,
        )
        p.slab("Hardware", frame((x + (0.12 if s > 0 else -0.3), 0, 0), Y, Z), box(-16.0, -0.4, -13.6, 0.4, 0.2), 0.18, 0.05)
        for y in (-16.2, -13.0):
            p.bolt(frame((s * 1.86, y, 0), (0, s, 0), Z), 0, 0, 0, 0.24)
        stripes(p, face((s * 1.92, -14.8, 0), Y, Z, (s, 0, 0)), 2.0, 0.55, 4)
    for s in (1, -1):
        z = 3.25 * s
        spun(p, "Primary", (0, -17.4, z), (0, -12.4, z), [(0, 0.95), (0.04, 1.15), (0.9, 1.15), (0.94, 1.3), (1, 1.05)], 32)
        for y in (-16.6, -14.9, -13.2):
            spun(p, "Hardware", (0, y, z), (0, y + 0.42, z), [(0, 1.18), (0.2, 1.32), (0.8, 1.32), (1, 1.18)], 32)
        spun(p, "Gold", (0, -13.0, z), (0, -12.3, z), [(0, 0.9), (0.4, 1.05), (1, 0.8)], 8)
        # guide rails above and below, with clamp blocks
        d = 0.9 * s
        plate(
            p,
            "Hardware",
            [(-17.6 + d, 4.55 * s), (-8.0 + d, 4.55 * s), (-6.6 + d, 5.05 * s), (-8.6 + d, 5.5 * s), (-15.0 + d, 5.45 * s), (-17.6 + d, 4.95 * s)],
            0.75,
            0.14,
        )
        plate(p, "Copper", [(-14.6 + d, 5.42 * s), (-9.6 + d, 5.42 * s), (-10.4 + d, 5.9 * s), (-13.6 + d, 5.9 * s)], 0.34, 0.06)
        for y in (-16.4 + d, -13.8 + d, -11.2 + d, -8.8 + d):
            plate(p, "Secondary", [(y - 0.55, 4.2 * s), (y + 0.55, 4.2 * s), (y + 0.4, 5.75 * s), (y - 0.4, 5.75 * s)], 1.0, 0.14)
            bolts(p, [(y, 5.0 * s)], 1.0, 0.24)
        braid(p, [(1.2, -18.6, 2.2 * s), (1.75, -18.0, 3.6 * s), (1.6, -16.2, 4.3 * s), (0.8, -15.6, 3.9 * s)], 0.2)
        braid(p, [(-1.2, -18.6, 2.2 * s), (-1.75, -18.0, 3.6 * s), (-1.6, -16.2, 4.3 * s), (-0.8, -15.6, 3.9 * s)], 0.2)
        pipe(p, "Copper", [(1.15, -12.8, 4.1 * s), (1.5, -11.0, 4.2 * s), (1.5, -9.4, 3.9 * s), (1.0, -8.4, 4.3 * s)], 0.2, 10, 4)
        pipe(p, "Copper", [(-1.15, -12.8, 4.1 * s), (-1.5, -11.0, 4.2 * s), (-1.5, -9.4, 3.9 * s), (-1.0, -8.4, 4.3 * s)], 0.2, 10, 4)
    # the yoke that the rams push against, and the bearing on the mech
    plate(p, "Secondary", [(-20.2, -3.6), (-19.0, -5.2), (-17.2, -5.2), (-16.8, -4.0), (-16.8, 4.0), (-17.2, 5.2), (-19.0, 5.2), (-20.2, 3.6)], 1.55, 0.3)
    for s in (1, -1):
        face2(p, "Primary", [(-19.6, 1.9 * s), (-17.3, 1.9 * s), (-17.3, 4.0 * s), (-18.6, 4.6 * s), (-19.6, 3.4 * s)], 1.55, 0.18) if False else None
        for y, z in ((-19.3, 3.6 * s), (-17.6, 4.3 * s)):
            bolts(p, [(y, z)], 1.55, 0.27)
        face2(p, "Primary", [(-19.7, 1.7 * s), (-17.2, 1.7 * s), (-17.2, 3.0 * s), (-19.7, 3.0 * s)], 1.55, 0.2)
        gauge(p, face((1.68 * s, -18.5, 0), Y, Z, (s, 0, 0)), 1.05, "Gold", "Ivory", 0.5)
    lug(p, (0, -22.0, 0), (0, -20.0, 0), 2.2)
    plate(p, "Hardware", [(-20.6, -4.6), (-19.9, -4.6), (-19.9, 4.6), (-20.6, 4.6)], 1.8, 0.2)
    for s in (1, -1):
        bolts(p, [(-20.25, 3.7 * s), (-20.25, 2.6 * s)], 1.8, 0.24)
    # the furnace collar where the break begins
    for s in (1, -1):
        plate(p, "Hardware", [(-9.6, 0.55 * s), (-8.0, 0.75 * s), (-7.4, 1.5 * s), (-8.6, 1.55 * s), (-9.6, 1.4 * s)], 1.35, 0.2)
        face2(p, "Gold", [(-9.3, 0.8 * s), (-8.3, 0.95 * s), (-8.0, 1.3 * s), (-9.3, 1.3 * s)], 1.35, 0.12)
    for s, ys in ((1, (-15.2, -12.4, -9.6)), (-1, (-16.4, -13.2, -10.4))):
        for i, y in enumerate(ys):
            h = 0.55 + 0.15 * i
            plate(p, "Rock", [(y - 0.1, 5.3 * s), (y + 1.5, 5.3 * s), (y - 0.9, (5.6 + h * 0.6) * s)], 0.55, 0.1)
    # ---------- loose stone torn out of the break, circling
    for i in range(9):
        q = b.node(f"chip{i}", (0, -5 + 3 * i, 0), None, 0.02)
        s = r_.uniform(0.8, 1.35)

        def mk(bm, s=s):
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s)

        planes = []
        for k in range(6):
            d = V3((r_.uniform(-1, 1), r_.uniform(-1, 1), r_.uniform(-1, 1))).normalized()
            planes.append((d * s * r_.uniform(0.45, 0.8), d))
        shard(q, "Rock" if i % 3 else "Secondary", mk, planes)
        plate(q, "Glow", [(-s * 0.65, -0.08), (s * 0.1, -0.2), (s * 0.7, 0.1), (0, 0.15)], s * 0.5, 0.02)
        spun(q, "Glow", (0, 0, -s * 0.5), (0, 0, s * 0.5), [(0, 0.08), (0.5, 0.16), (1, 0.08)], 8)
    chips(u, 40, 3, "Primary", 0.9)
    chips(lo, 40, 4, "Primary", 0.9)
    b.shine = dict(
        Primary=(0.45, 0.42),
        Secondary=(0.65, 0.42),
        Accent=(0.3, 0.45),
        Hardware=(0.75, 0.4),
        Detail=(0.85, 0.48),
        Copper=(0.9, 0.3),
        Red=(0.2, 0.4),
        Gold=(0.85, 0.3),
        Ivory=(0.15, 0.5),
        Rock=(0.3, 0.7),
        Foam=(0.8, 0.38),
    )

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
