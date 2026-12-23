"""Reality Cutter. A great sword at the moment it breaks. The pieces hang in the air around a white-hot blow, and the clock at its root has stopped one tick before twelve. y forward, z up, x thin. Mount at y = -22, tip at +22. The design is LastMoment of round 4 (shown to Justin on 2026-12-22), built again for the block of a blade.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Forbidden"
PAINTS = {"Primary": "#1b1a22", "Secondary": "#33303d", "Accent": "#e0ac45", "Hardware": "#0b0b0f", "Detail": "#c9ccd6", "Gold": "#ffd071", "Red": "#8a0f1e"}
MESHES = {
    "Detail.HaloA": [("bits", ("Accent", "Detail"))],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Accent",))],
    "Detail": [("*", ("Detail",))],
    "Primary": [("*", ("Primary", "Hardware"))],
    "Secondary": [("*", ("Gold", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#adadad"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 11000
# How far the farthest point is from the middle, along each axis.
OVER = (2.604, 22.424, 6.002)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # The broken sides: white-hot at the blow, crimson around it, almost out at both ends. The dial of the clock is dark.
    far = np.hypot(points[:, 1] - 4.6, points[:, 2] + 0.5)
    mott = between(0.35, 0.7, grain(points, 0.8) * 0.6 + grain(points, 2.1) * 0.4)[:, None]
    out = between(3.0, 13.0, far)[:, None]
    base = (np.array((1.0, 0.03, 0.22)) * (1 - out) + np.array((0.45, 0.0, 0.12)) * out) * (0.7 + 0.45 * mott)
    heat = np.exp(-((far / 2.7) ** 2))[:, None]
    base = base + (np.array((1.5, 1.15, 1.05)) - base) * heat
    ray = (between(8.5, 3.5, far) * (abs(points[:, 0]) > 1.3))[:, None]
    base = base + (np.array((1.3, 0.4, 0.42)) - base) * ray
    r = np.hypot(points[:, 1] + 14.4, points[:, 2])
    dial = (np.array((0.4, 0.02, 0.12)) * between(4.4, 0.8, r)[:, None] + (0.6, 0.0, 0.17)) * (0.8 + 0.3 * mott)
    base = np.where((r < 4.5)[:, None], dial, base)
    much = grain(points, 0.9) * 0.6 + grain(points, 2.3) * 0.4
    return base * (0.42 + 0.58 * between(0.3, 0.62, much))[:, None]


def glimmer(point, facing):
    """The same at one point, for the plain model. It has too few points for all of it."""
    return tuple(embers(np.array([point]), facing, None)[0])


SHADES = {"Glow": glimmer}
FINE = {"Glow": (embers, 9000)}

# These stand past the block, at the preview's distance and size. They are not pressed into it.
LOOSE_NODES = ("bits",)
LOOSE_MESHES = ("Detail.HaloA",)
STICKS_OUT = (0.8, 0, 0.3)


def tuck(b, over):
    """Presses what stands past the block into its outer part. What hides in the mech behind the mount is cut flat."""
    for _name, part, at, turn in b.nodes:
        if _name in LOOSE_NODES:
            continue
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
    b = Remake("ForbiddenBlade", (4, 44, 12), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    r = random.Random(12)

    def ccw(o):
        A = sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o)))
        return list(o) if A > 0 else list(o)[::-1]

    def plate(q, ch, o, h, c=0.14, x=0.0):
        q.slab(ch, frame((x - h, 0, 0), Y, Z), ccw(o), 2 * h, min(c, h * 0.45), both=True)

    def face2(q, ch, o, x, d, c=0.05):
        q.slab(ch, frame((x, 0, 0), Y, Z), ccw(o), d, c)
        q.slab(ch, frame((-x, 0, 0), (0, -1, 0), Z), ccw([(-y, z) for y, z in o]), d, c)

    def bolts(q, pts, x, size=0.22, ch="Detail"):
        for y, z in pts:
            q.bolt(frame((x, y, z), Y, Z), 0, 0, 0, size, ch)
            q.bolt(frame((-x, y, z), (0, -1, 0), Z), 0, 0, 0, size, ch)

    def clip(P, n, d):
        o = []
        for a, c in zip(P, P[1:] + P[:1]):
            da, dc = n.dot(a) - d, n.dot(c) - d
            if da <= 0:
                o.append(a)
            if da * dc < 0:
                o.append(a.lerp(c, da / (da - dc)))
        return o

    def within(P, Q):
        """The part of the convex shape P that lies in the convex shape Q."""
        Q = [Vector(v) for v in ccw(Q)]
        for a, c in zip(Q, Q[1:] + Q[:1]):
            e = c - a
            n = Vector((e.y, -e.x))
            n.normalize()
            if len(P) > 2:
                P = clip(P, n, n.dot(a))
        P = [v for v, w in zip(P, P[1:] + P[:1]) if (v - w).length > 0.03]
        return P if len(P) > 2 and abs(sum(a.x * c.y - c.x * a.y for a, c in zip(P, P[1:] + P[:1]))) > 0.02 else []

    def inset(P, k):
        Q = P
        for a, c in zip(P, P[1:] + P[:1]):
            e = c - a
            n = Vector((e.y, -e.x))
            n.normalize()
            if len(Q) > 2:
                Q = clip(Q, n, n.dot(a) - k)
        return [v for v, w in zip(Q, Q[1:] + Q[:1]) if (v - w).length > 0.05]

    # ---------- the blade, cut along the cracks of a blow near its middle
    OUT_ = [(-9.6, -3.5), (-4, -4.5), (6, -5.3), (15.6, -4.7), (22, 5.6), (13, 4.7), (2, 4.1), (-9.6, 3.6)]
    LOW = OUT_[:5]
    HUB = Vector((4.6, -0.5))
    P0 = [Vector(v) for v in OUT_]
    TIP = Vector((22 - 15.6, 5.6 + 4.7)).normalized()
    half = lambda v: (
        1.15
        * min(
            1,
            max(0.05, (v.y + 5.3 + 0.012 * v.x) / 3.2),
        )
        * min(1, max(0.05, (TIP.x * (v.y + 4.7) - TIP.y * (v.x - 15.6)) / 2.6))
        * (1 - 0.3 * max(0, (v.x - 8) / 14))
    )
    seeds = [HUB + Vector((0.5, -0.3))]
    for k in range(500):
        a = r.uniform(0, TAU)
        d = 1.5 + 18 * r.random() ** 1.1
        s = HUB + Vector((math.cos(a) * d * 1.25, math.sin(a) * d * 0.45))
        if -9.4 < s.x < 21.2 and -4.9 < s.y < 4.7 and all((s - q2).length > 1.25 + 0.15 * abs(s.x - HUB.x) for q2 in seeds):
            seeds.append(s)
    # what runs along the whole blade and breaks with it: two gold lines, the minutes between them, and the ground edge
    Zt = lambda y: 2.35 + 0.055 * y
    Zb = lambda y: -0.95 + 0.05 * y

    def strip(z, w, a, c):
        return [(a, z(a) - w), (c, z(c) - w), (c, z(c) + w), (a, z(a) + w)]

    marks = [strip(Zt, 0.11, -9.6, 20.6), strip(Zb, 0.11, -9.6, 19.0)]
    ticks = []
    for i in range(48):
        y = -9.0 + i * 0.6
        big = i % 5 == 0
        zc = (Zt(y) + Zb(y)) / 2
        h = 1.15 if big else 0.5
        w = 0.13 if big else 0.055
        if big:
            ticks.append([(y - w, zc - h), (y + w, zc - h), (y + w, zc + h), (y - w, zc + h)])
        else:
            for z0 in (Zt(y) - 0.2 - h, Zb(y) + 0.2):
                ticks.append([(y - w, z0), (y + w, z0), (y + w, z0 + h), (y - w, z0 + h)])
    bevel = []
    for (y0, z0), (y1, z1) in zip(LOW, LOW[1:]):
        n = Vector((-(z1 - z0), y1 - y0))
        n.normalize()
        n = n * 0.95
        bevel.append([(y0, z0), (y1, z1), (y1 + n.x, z1 + n.y), (y0 + n.x, z0 + n.y)])

    def solid(q, ch, M, c, P, lo, hi, cut=0.0, sides=(1, -1)):
        """A raised piece on both flat sides of a shard. It follows how thick the blade is there."""
        if len(P) < 3:
            return
        I_ = inset(P, cut) if cut else P
        if cut and len(I_) != len(P):
            I_ = P
            cut = 0
        for s in sides:
            A = [(s * (half(v) + lo), v.x - c.x, v.y - c.y) for v in P]
            B_ = [(s * (half(v) + hi - (0.05 if cut else 0)), v.x - c.x, v.y - c.y) for v in P]
            C_ = [(s * (half(w) + hi), w.x - c.x, w.y - c.y) for w in I_]
            R = [A, B_] + ([C_] if cut else [])
            q.loft(ch, M, R if s > 0 else R[::-1])

    glow = b.node("cracks", (0, 0, 0), None, 0)
    n_ = 0
    for k, s in enumerate(seeds):
        P = P0
        for j, s2 in enumerate(seeds):
            if j != k and len(P) > 2:
                n = (s2 - s).normalized()
                P = clip(P, n, n.dot((s + s2) / 2) - 0.05)
        P = [v for v, w in zip(P, P[1:] + P[:1]) if (v - w).length > 0.08]
        if len(P) < 3:
            continue
        c = sum(P, Vector((0, 0))) / len(P)
        n_ += 1
        d = c - HUB
        l = d.length
        d = d / max(l, 0.01)
        far = max(0, 1 - l / 13)
        far = far * far
        push = 0.12 + 1.15 * far
        sx = r.choice((1, -1)) * r.uniform(0.2, 1)
        at = c + d * push
        lim = 0.1 if at.y > 4.3 or at.y < -4.6 else 1
        M = (
            Matrix.Translation((sx * 1.15 * far, at.x, c.y + d.y * push * lim))
            @ Matrix.Rotation(sx * 0.32 * far, 4, "Z")
            @ Matrix.Rotation(r.uniform(-0.4, 0.4) * far, 4, "Y")
            @ Matrix.Rotation(r.uniform(-0.5, 0.5) * far, 4, "X")
        )
        I1, I2 = inset(P, 0.2), inset(P, 0.5)
        if len(I1) != len(P):
            I1 = [c + (v - c) * 0.84 for v in P]
        rings = [
            [(-half(v), v.x - c.x, v.y - c.y) for v in I1],
            [(-half(v) * 0.72, v.x - c.x, v.y - c.y) for v in P],
            [(half(v) * 0.72, v.x - c.x, v.y - c.y) for v in P],
            [(half(v), v.x - c.x, v.y - c.y) for v in I1],
        ]
        ch = "Primary" if k % 3 else "Secondary"
        p.loft(ch, M, rings)
        # the broken sides glow
        G = [c + (v - c) * 1.02 for v in P]
        for a_, c_ in zip(OUT_, OUT_[1:] + OUT_[:1]):
            e = Vector(c_) - Vector(a_)
            n = Vector((e.y, -e.x))
            n.normalize()
            if len(G) > 2:
                G = clip(G, n, n.dot(Vector(a_)) - (0.55 if a_ in LOW[:4] else 0.2))
        G = [v for v, w in zip(G, G[1:] + G[:1]) if (v - w).length > 0.02]
        if len(G) > 2:
            glow.loft("Glow", M, [[(-half(v) * 0.56 - 0.02, v.x - c.x, v.y - c.y) for v in G], [(half(v) * 0.56 + 0.02, v.x - c.x, v.y - c.y) for v in G]])
        # a second layer of armor on each piece, the gold and the minutes let into it, and the ground edge
        top = within(I2, [(-9.6, -2.2), (22, -1.2), (22, 8), (-9.6, 8)]) if len(I2) > 2 else []
        if len(top) > 2:
            solid(p, "Secondary" if ch == "Primary" else "Primary", M, c, top, -0.05, 0.16, 0.12)
        for m in marks:
            solid(p, "Accent", M, c, within(I1, m), -0.05, 0.27)
        for m in ticks:
            solid(p, "Gold", M, c, within(I1, m), -0.05, 0.22)
        for m in bevel:
            solid(p, "Detail", M, c, within(P, m), -half(c) * 0.3 - 0.02 if False else -0.03, 0.05)
    print("shards", n_)
    # ---------- the blow: a white-hot heart with rays of light frozen on their way out
    heart = b.node("heart", (0, 0, 0), None, 0)
    H = V3((0, HUB.x, HUB.y))
    spun(heart, "Glow", H - V3((1.0, 0, 0)), H + V3((1.0, 0, 0)), [(0, 0.1), (0.25, 0.8), (0.5, 1.25), (0.75, 0.8), (1, 0.1)], 10)
    for i in range(15):
        a = TAU * i / 15 + r.uniform(-0.14, 0.14)
        L = r.uniform(3.2, 7.4) * (1 if abs(math.cos(a)) > 0.5 else 0.62)
        e = V3((r.uniform(-0.28, 0.28), math.cos(a), math.sin(a) * 0.85))
        heart.horn("Glow", [H + e * 0.5, H + e * L * 0.5, H + e * L], [0.34, 0.17, 0.02], 6)
    # splinters that stopped on their way out
    bits = b.node("bits", (0, 0, 0), None, 0)
    for i in range(46):
        a = r.uniform(0, TAU)
        d = 1.6 + 7.4 * r.random() ** 0.8
        sx = 1 if i % 2 else -1
        z = HUB.y + math.sin(a) * d * 0.72
        w = r.uniform(0.22, 0.62)
        M = (
            Matrix.Translation((sx * r.uniform(1.5, 2.7 - 0.1 * d), HUB.x + math.cos(a) * d, max(-6.1, min(6.1, z))))
            @ Matrix.Rotation(a, 4, "X")
            @ Matrix.Rotation(r.uniform(-1, 1), 4, "Y")
            @ Matrix.Rotation(r.uniform(-0.7, 0.7), 4, "Z")
        )
        bits.loft(
            "Detail" if i % 3 else "Accent",
            M,
            [
                [(-0.09, -w, -w * 0.3), (-0.09, w * 1.3, 0), (-0.09, -w * 0.5, w * 0.55)],
                [(0.09, -w * 0.8, -w * 0.22), (0.09, w * 0.9, 0), (0.09, -w * 0.4, w * 0.42)],
            ],
        )
    # ---------- the clock at the root. It stopped one tick before twelve
    CY = -14.4
    W = frame((0, CY, 0), Y, Z)
    for i in range(12):
        a = TAU * i / 12
        arc(p, "Primary", W, 4.55, 5.75, a + 0.035, a + TAU / 12 - 0.035, -1.0, 1.0, 0.2, 6)
        arc(p, "Accent", W, 4.32, 4.6, a, a + TAU / 12, -1.12, 1.12, 0.06, 6)
        arc(p, "Accent", W, 5.62, 5.86, a + 0.06, a + TAU / 12 - 0.06, -0.62, 0.62, 0.06, 6)
        e = Vector((math.cos(a), math.sin(a)))
        t = Vector((-e.y, e.x))
        big = i % 3 == 0
        w = 0.3 if big else 0.13
        l0, l1 = (4.72, 5.5) if big else (4.85, 5.4)
        o = [e * l0 - t * w, e * l1 - t * w * (0.6 if big else 1), e * l1 + t * w * (0.6 if big else 1), e * l0 + t * w]
        face2(p, "Gold", [(v.x + CY, v.y) for v in o], 0.98, 0.2, 0.04)
        m = a + TAU / 24
        bolts(p, [(CY + math.cos(m) * 5.15, math.sin(m) * 5.15)], 1.0, 0.24)
    # the works behind the hands: a plate with windows, three wheels and the anchor that holds them
    for k in range(6):
        a = TAU * k / 6 + 0.26
        e = Vector((math.cos(a), math.sin(a)))
        t = Vector((-e.y, e.x))
        o = [e * 0.9 - t * 0.42, e * 4.45 - t * 0.26, e * 4.45 + t * 0.26, e * 0.9 + t * 0.42]
        plate(p, "Hardware", [(v.x + CY, v.y) for v in o], 0.42, 0.1)

    def gear(q, y, z, R, h, n, ch, x0):
        pts = []
        for i in range(n):
            for kk, rr in ((0, R - 0.3), (0.3, R), (0.55, R), (0.8, R - 0.3)):
                a = TAU * (i + kk) / n
                pts.append((math.cos(a) * rr + y, math.sin(a) * rr + z))
        q.slab(ch, frame((x0 - h, 0, 0), Y, Z), pts, 2 * h, 0.05, both=True)

    for sx in (1, -1):
        for y, z, R, n, ch in (
            (CY - 1.75, 1.9, 1.75, 16, "Accent"),
            (CY + 1.7, 2.15, 1.35, 12, "Detail"),
            (CY + 1.2, -2.35, 1.65, 15, "Accent"),
            (CY - 2.3, -1.6, 1.3, 12, "Detail"),
        ):
            gear(p, y, z, R, 0.13, n, ch, sx * 0.62)
            spun(p, "Primary", (sx * 0.7, y, z), (sx * 0.92, y, z), [(0, R * 0.62), (0.6, R * 0.6), (1, R * 0.5)], 20)
            spun(p, "Gold", (sx * 0.85, y, z), (sx * 1.08, y, z), [(0, 0.3), (0.5, 0.3), (1, 0.16)], 10)

        # the hands: one gold tick before twelve, on both sides
        def hand(ang, L, w, x):
            e = Vector((math.cos(ang), math.sin(ang)))
            t = Vector((-e.y, e.x))
            o = [e * -1.0 - t * w * 0.6, e * L * 0.62 - t * w, e * L, e * L * 0.62 + t * w, e * -1.0 + t * w * 0.6]
            q = [(v.x + CY, v.y) for v in o]
            p.slab(
                "Gold", frame((x, 0, 0), Y, Z) if sx > 0 else frame((x, 0, 0), (0, -1, 0), Z), ccw(q) if sx > 0 else ccw([(-y, z) for y, z in q]), 0.16, 0.05
            )

        hand(math.radians(97), 4.3, 0.34, sx * 1.36)
        hand(math.radians(128), 3.0, 0.42, sx * 1.18)
        spun(p, "Hardware", (sx * 0.5, CY, 0), (sx * 1.55, CY, 0), [(0, 1.0), (0.75, 0.95), (1, 0.7)], 28)
        spun(p, "Accent", (sx * 1.5, CY, 0), (sx * 1.82, CY, 0), [(0, 0.68), (0.5, 0.62), (1, 0.3)], 20)
    face_ = b.node("dial", (0, 0, 0), None, 0)
    spun(face_, "Glow", (-0.3, CY, 0), (0.3, CY, 0), [(0, 0.3), (0.03, 2.4), (0.1, 4.4), (0.9, 4.4), (0.97, 2.4), (1, 0.3)], 40)
    # ---------- the root of the blade: black cheeks that come out of the clock, with gold keels, and two claws
    for s in (1, -1):
        plate(
            p, "Primary", [(-10.6, 1.0 * s), (-9.0, 0.9 * s), (-6.9, 2.0 * s), (-7.6, 4.3 * s), (-9.2, 5.1 * s), (-11.2, 4.4 * s), (-10.0, 3.0 * s)], 1.5, 0.3
        )
        face2(
            p, "Secondary", [(-9.9, 1.6 * s), (-8.6, 1.5 * s), (-7.6, 2.3 * s), (-8.1, 3.9 * s), (-9.2, 4.4 * s), (-10.1, 4.1 * s), (-9.4, 3.0 * s)], 1.5, 0.16
        )
        for sx in (1, -1):
            p.horn(
                "Accent",
                [(sx * 1.5, -10.4, 4.7 * s), (sx * 1.72, -8.4, 4.3 * s), (sx * 1.62, -6.6, 2.6 * s), (sx * 1.3, -4.6, 1.9 * s)],
                [0.2, 0.24, 0.2, 0.03],
                8,
            )
        bolts(p, [(-9.4, 2.2 * s), (-8.6, 3.5 * s), (-9.3, 4.0 * s)], 1.66, 0.24)
        p.horn("Primary", [(0, -9.6, 4.8 * s), (0, -7.4, 5.5 * s), (0, -4.4, 5.3 * s)], [0.75, 0.5, 0.04], 8, 0.7)
    plate(p, "Hardware", [(-10.4, -1.2), (-6.6, -0.8), (-5.4, 0), (-6.6, 0.8), (-10.4, 1.2)], 1.42, 0.25)
    face2(p, "Accent", [(-9.8, -0.5), (-7.0, -0.34), (-6.2, 0), (-7.0, 0.34), (-9.8, 0.5)], 1.4, 0.2)
    # ---------- the mount: a black bearing, two forged arms around the clock, and gold bands
    lug(p, (0, -22.0, 0), (0, -20.0, 0), 2.6)
    spun(p, "Accent", (0, -20.3, 0), (0, -19.7, 0), ring(1.4, 2.2, 0.6, 0.12), 28)
    for s in (1, -1):
        plate(
            p,
            "Primary",
            [(-20.8, 1.0 * s), (-19.4, 1.0 * s), (-18.6, 2.6 * s), (-17.4, 4.4 * s), (-18.2, 5.3 * s), (-20.0, 4.0 * s), (-20.8, 2.6 * s)],
            1.45,
            0.3,
        )
        face2(
            p,
            "Secondary",
            [(-20.3, 1.5 * s), (-19.7, 1.5 * s), (-19.0, 2.8 * s), (-18.1, 4.2 * s), (-18.4, 4.6 * s), (-19.7, 3.7 * s), (-20.3, 2.5 * s)],
            1.45,
            0.15,
        )
        bolts(p, [(-20.0, 1.9 * s), (-19.3, 3.1 * s), (-18.5, 4.2 * s)], 1.6, 0.22)
        for sx in (1, -1):
            p.horn("Accent", [(sx * 1.5, -20.6, 2.9 * s), (sx * 1.62, -19.6, 4.0 * s), (sx * 1.5, -17.9, 5.2 * s)], [0.16, 0.18, 0.05], 8)
    b.shine = dict(Primary=(0.8, 0.24), Secondary=(0.85, 0.3), Accent=(0.9, 0.28), Hardware=(0.75, 0.4), Detail=(0.9, 0.2), Gold=(0.85, 0.3), Red=(0.4, 0.4))

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
    # The outer part of the gun gives way where a piece stands past the block, so that the middle keeps its shape.
    tuck(b, OVER)
    fit = b._fit

    def press(objects):
        free = [o for o in objects if re.sub(r"\.\d+$", "", o.name) in LOOSE_MESHES]
        fit([o for o in objects if o not in free])
        for o in free:
            o.data.transform(Matrix.Diagonal((*b.squeezed, 1)))

    b._fit = press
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
