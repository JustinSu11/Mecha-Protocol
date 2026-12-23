"""ColossusFist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Colossus"
PAINTS = {
    "Primary": "#80501f",
    "Secondary": "#14594f",
    "Accent": "#35210f",
    "Hardware": "#17120f",
    "Detail": "#a87c3c",
    "Copper": "#c96a34",
    "Red": "#8f2a18",
    "Gold": "#d89a2a",
    "Ivory": "#e9dfc4",
}
MESHES = {
    "Glow.HaloA": [("core", ("Glow",))],
    "Glow.Upper": [("veinU", ("Glow",))],
    "Primary.Upper": [("upper", ("Gold", "Primary", "Hardware", "Copper")), ("veinU", ("Gold", "Primary", "Hardware", "Copper"))],
    "Hardware.Upper": [("upper", ("Detail", "Accent", "Secondary")), ("veinU", ("Detail", "Accent", "Secondary"))],
    "Glow.Fore": [("core", ("Glow",)), ("veinF", ("Glow",))],
    "Primary.Fore": [
        ("core", ("Primary", "Accent", "Hardware", "Secondary", "Copper")),
        ("fore", ("Primary", "Accent", "Hardware", "Secondary", "Copper")),
        ("veinF", ("Primary", "Accent", "Hardware", "Secondary", "Copper")),
    ],
    "Accent.Fore": [("core", ("Detail",)), ("fore", ("Detail",)), ("veinF", ("Detail",))],
    "Hardware.Fore": [("core", ("Gold",)), ("fore", ("Gold",)), ("veinF", ("Gold",))],
    "Glow.Hand": [("veinH", ("Glow",))],
    "Primary.Hand": [("hand", ("Gold", "Primary", "Secondary")), ("veinH", ("Gold", "Primary", "Secondary"))],
    "Hardware.Hand": [("hand", ("Detail", "Hardware")), ("veinH", ("Detail", "Hardware"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#ad8b48"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.037, 15.866, 38.418)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Liquid gold: hot streams run along the arm between patches of dark slag.
    q = points * (0.62, 0.62, 0.24)
    blend = lambda a, b, t: np.asarray(a) * (1 - np.asarray(t)[..., None]) + np.asarray(b) * np.asarray(t)[..., None]
    warp = np.stack([grain(q + k, 0.8) for k in (0, 5.3, 9.1)], axis=1)
    g = grain(q + warp * 1.3, 1.0) * 0.7 + grain(q + warp * 1.3, 2.3) * 0.3
    thread = 1 - between(0.02, 0.13, np.abs(grain(q * 1.7 + warp * 1.6, 1.0) - 0.5))
    gold = blend((0.48, 0.32, 0.01), (1.05, 0.8, 0.08), between(0.38, 0.54, g))
    gold = blend(gold, (1.6, 1.5, 0.65), np.maximum(between(0.56, 0.74, g), thread * 0.85))
    core = (np.abs(points[:, 0]) < 7.2) & (points[:, 2] < 8.5) & (points[:, 2] > -17)
    base = np.where(core[:, None], base * gold, base * (1, 0.9, 0.55))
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
    # The helpers for the punching arms, (also used by the other Fist files of this builder)
    S, E, T = Vector((0, -3, 28)), Vector((0, -8.44, 7.72)), Vector((0, 0.35, -17.81))
    XV, YV, ZV = Vector(X), Vector(Y), Vector(Z)
    du = (E - S).normalized()
    fu = Vector((0, -du.z, du.y))
    fu = fu if fu.y > 0 else -fu
    LU = (E - S).length
    df = (T - E).normalized()
    ff = Vector((0, -df.z, df.y))
    ff = ff if ff.y > 0 else -ff
    LF = (T - E).length

    def U(t, x=0, y=0):
        return S + du * LU * t + XV * x + fu * y  # upper arm: t 0 shoulder to 1 elbow, y to the front

    def A(t, x=0, y=0):
        return E + df * LF * t + XV * x + ff * y  # forearm: t 0 elbow to 1 wrist

    _k = math.radians(11)
    HD = Vector((0, math.sin(_k), -math.cos(_k)))
    HF = Vector((0, math.cos(_k), math.sin(_k)))

    def H(x, y, z):
        return T + XV * x + HF * y + HD * z  # hand: y to the front, z down

    def face(o, u, v, n):
        return frame(o, u, v) if Vector(u).cross(Vector(v)).dot(Vector(n)) > 0 else frame(o, -Vector(u), v)

    def blk(q, ch, a, b, w, t, side=(1, 0, 0), c=0.4, w1=None, t1=None):
        """A chamfered block from a to b: w wide along `side`, t thick across; w1, t1 = the size at b."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        u = Vector(side)
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        w1 = w if w1 is None else w1
        t1 = t if t1 is None else t1
        L = (b - a).length
        c = min(c, L * 0.3, min(w, t, w1, t1) * 0.3)

        def ring(at, w_, t_):
            x, y = w_ / 2, t_ / 2
            return [
                tuple(at + u * i + v * j) for i, j in ((-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c))
            ]

        q.loft(ch, F, [ring(a, w - 2 * c, t - 2 * c), ring(a + d * c, w, t), ring(b - d * c, w1, t1), ring(b, w1 - 2 * c, t1 - 2 * c)])

    def octa(w, h, c):
        return [
            (-w / 2 + c, -h / 2),
            (w / 2 - c, -h / 2),
            (w / 2, -h / 2 + c),
            (w / 2, h / 2 - c),
            (w / 2 - c, h / 2),
            (-w / 2 + c, h / 2),
            (-w / 2, h / 2 - c),
            (-w / 2, -h / 2 + c),
        ]

    def plate(q, ch, o, n, up, w, h, th=0.6, c=0.8, trim="Detail", rivets=True, layer=None):
        """A bolted plate with a raised trim, looking along n."""
        n = Vector(n).normalized()
        up = Vector(up)
        up = (up - n * up.dot(n)).normalized()
        u = up.cross(n)
        f = face(o, u, up, n)
        q.armor(ch, f, octa(w, h, c), th, layer, trim, rivets)
        return f

    def drum(q, c, hw, r, ch="Hardware", cap="Accent", n=10, ax=(1, 0, 0)):
        """A hinge drum around an axis, with bolted caps."""
        c, ax = Vector(c), Vector(ax)
        a, b = c - ax * hw, c + ax * hw
        spun(
            q,
            ch,
            a,
            b,
            [
                (0, r * 0.8),
                (0.04, r),
                (0.2, r),
                (0.23, r * 0.84),
                (0.3, r * 0.84),
                (0.33, r * 0.95),
                (0.67, r * 0.95),
                (0.7, r * 0.84),
                (0.77, r * 0.84),
                (0.8, r),
                (0.96, r),
                (1, r * 0.8),
            ],
            32 if r > 3 else 20,
        )
        u = ax.orthogonal().normalized()
        v = ax.cross(u)
        for e, s in ((a, -1), (b, 1)):
            d = ax * s
            spun(q, cap, e - d * 0.1, e + d * 0.6, [(0, r * 0.72), (0.7, r * 0.72), (1, r * 0.58)], 36)
            spun(q, "Detail", e + d * 0.5, e + d * 1.0, [(0, r * 0.36), (0.6, r * 0.36), (1, r * 0.22)], 28)
            spun(q, "Hardware", e + d * 0.9, e + d * 1.35, [(0, r * 0.17), (1, r * 0.14)], 6)
            f = frame(e + d * 0.6, u, v if u.cross(v).dot(d) > 0 else -v)
            for i in range(n):
                t = TAU * i / n
                q.bolt(f, math.cos(t) * r * 0.58, math.sin(t) * r * 0.58, -0.05, r * 0.085)

    def hexbolts(q, pts, d, r=0.42, ch="Detail"):
        d = Vector(d).normalized()
        for p_ in pts:
            p_ = Vector(p_)
            spun(q, ch, p_ - d * 0.15, p_ + d * r * 0.9, [(0, r * 1.25), (0.3, r * 1.2), (0.32, r), (0.85, r), (1, r * 0.7)], 6)

    def ribrow(q, ch, a, b, n, r0, r1, th=0.3, sides=32):
        """Cooling ribs around the line a-b."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        for i in range(n):
            o = a.lerp(b, (i + 0.5) / n)
            spun(q, ch, o - d * th / 2, o + d * th / 2, [(0, r0), (0.15, r1), (0.85, r1), (1, r0)], sides)

    _s = 0
    # Titan Fist: the arm of the bronze giant Talos. One vein of liquid gold runs down it, and a nail at the wrist closes it
    b = Remake("ColossusFist", (24, 30, 76), PAINTS, MESHES)
    up = b.node("upper")
    fo = b.node("fore")
    ha = b.node("hand")
    for _n, _p, _a, _t in b.nodes:
        _p.bevel = 0
    _mk = b.node

    def _sharp(*a, **k):
        q = _mk(*a, **k)
        q.bevel = 0
        return q

    b.node = _sharp
    b.shine = dict(
        Primary=(0.85, 0.4),
        Secondary=(0.45, 0.55),
        Accent=(0.75, 0.42),
        Hardware=(0.7, 0.42),
        Detail=(0.92, 0.28),
        Copper=(0.95, 0.28),
        Red=(0.3, 0.45),
        Gold=(0.95, 0.24),
        Ivory=(0.1, 0.5),
    )

    def capsule(q, ch, a, b_, r0, r1, sides=24):
        """A swelling rounded limb piece, as a sculptor would cut it."""
        a, b_ = Vector(a), Vector(b_)
        spun(
            q,
            ch,
            a,
            b_,
            [(0, r0 * 0.62), (0.06, r0 * 0.9), (0.18, r0 * 1.04), (0.45, (r0 + r1) * 0.53), (0.8, r1 * 1.03), (0.93, r1 * 0.92), (1, r1 * 0.64)],
            sides,
        )

    def studs(q, pts, out, r=0.55, ch="Gold", sides=8):
        for c in pts:
            c = Vector(c)
            o = Vector(out(c)).normalized()
            spun(q, ch, c - o * 0.15, c + o * r * 0.9, [(0, r * 1.2), (0.35, r * 1.05), (0.7, r * 0.7), (1, r * 0.15)], sides)

    def meander(q, ch, at, n_units, s, th=0.28):
        """A Greek key band. at(u, v) gives a point and the outward normal; u runs along in units, v from 0 to 1 across."""
        K = [(0, 0), (0, 1), (0.82, 1), (0.82, 0.3), (0.42, 0.3), (0.42, 0.62)]
        for i in range(n_units):
            pts = [at(i + u, v) for u, v in K]
            for (p0, n0), (p1, n1) in zip(pts, pts[1:]):
                d = p1 - p0
                if d.length < 0.05:
                    continue
                blk(q, ch, p0 - d.normalized() * s * 0.5, p1 + d.normalized() * s * 0.5, s, th, ((n0 + n1) / 2).cross(d), 0.05)
            a0, _ = at(i, 0)
            a1, n1 = at(i + 1, 0)
            d = a1 - a0
            blk(q, ch, a0 - d.normalized() * s * 0.5, a1, s, th, n1.cross(d), 0.05)

    def rimtube(q, ch, c, ax, r, th, sides=10, n=48):
        c, ax = Vector(c), Vector(ax).normalized()
        u = ax.orthogonal().normalized()
        v = ax.cross(u)
        q.loop(ch, [c + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * r for i in range(n)], th, 8)

    def vein(glow, q, pts, r, clamp=3.0):
        """The vein: liquid gold in an open bronze gutter, held by clamps."""
        P = pipe(glow, "Glow", pts, r, 14, 7)
        d = 0
        last = P[0]
        for i in range(1, len(P) - 1):
            d += (P[i] - last).length
            last = P[i]
            if d > clamp:
                d = 0
                t = (P[i + 1] - P[i - 1]).normalized()
                spun(
                    q,
                    "Detail",
                    P[i] - t * 0.42,
                    P[i] + t * 0.42,
                    [(0, r + 0.12), (0, r + 0.45), (0.25, r + 0.62), (0.75, r + 0.62), (1, r + 0.45), (1, r + 0.12), (0, r + 0.12)],
                    20,
                )
        # the rails of the gutter
        for s in (1, -1):
            rail = []
            for i in range(len(P)):
                t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
                w = t.cross(XV)
                if w.length < 0.3:
                    w = t.cross(YV)
                rail.append(P[i] + w.normalized() * s * (r + 0.28))
            pipe(q, "Accent", rail[::3] + [rail[-1]], 0.3, 8, 3)

    # ================= shoulder
    p = up
    drum(p, S + XV * -1.5, 8.5, 4.4, "Hardware", "Primary")
    spun(p, "Gold", S + XV * -6.4, S + XV * -5.4, [(0, 4.6), (0.2, 5.2), (0.8, 5.2), (1, 4.6)], 40)
    C0 = Vector((2.0, -3.0, 29.6))
    AXs = Vector((0.34, 0, 0.94)).normalized()

    def dome(q, ch, prof, sides=48):
        q.turned(ch, C0, C0 + AXs * 8.0, prof, sides)

    dome(p, "Primary", [(0, 9.2), (0.12, 9.55), (0.3, 9.3), (0.55, 8.0), (0.78, 5.6), (0.93, 2.9), (1, 0.4)])
    U1 = AXs.orthogonal().normalized()
    U2 = AXs.cross(U1)

    def onc(a, h, r):
        return C0 + AXs * h + (U1 * math.cos(a) + U2 * math.sin(a)) * r

    rimtube(p, "Gold", C0 + AXs * 0.3, AXs, 9.55, 0.55)
    rimtube(p, "Accent", C0 + AXs * 2.5, AXs, 9.35, 0.34)
    rimtube(p, "Accent", C0 + AXs * 4.55, AXs, 7.9, 0.34)
    meander(
        p,
        "Gold",
        lambda u, v: (
            onc(u / 16 * TAU, 2.95 + 1.35 * v, 9.42 - 1.1 * v**1.3),
            ((onc(u / 16 * TAU, 2.95 + 1.35 * v, 9.42 - 1.1 * v**1.3) - (C0 + AXs * (2.95 + 1.35 * v))).normalized() + AXs * 0.4).normalized(),
        ),
        16,
        0.34,
    )
    studs(p, [onc(TAU * i / 24, 1.35, 9.52) for i in range(24)], lambda c: c - (C0 + AXs * 1.35), 0.55, "Detail")
    # the crown of the dome: a rayed boss
    spun(p, "Secondary", C0 + AXs * 6.6, C0 + AXs * 8.2, [(0, 4.4), (0.5, 3.7), (1, 2.6)], 32)
    for i in range(12):
        a = TAU * i / 12
        p.horn("Gold", [onc(a, 8.25, 1.2), onc(a, 7.9, 3.0), onc(a, 6.5, 5.0)], [0.5, 0.36, 0.08], 6)
    spun(p, "Detail", C0 + AXs * 8.0, C0 + AXs * 9.0, [(0, 1.5), (0.6, 1.2), (1, 0.3)], 16)
    # three curved lames that hang over the outer side
    for k, (z, x, hy, hh, ch) in enumerate(((27.6, 10.6, 9.4, 1.85, "Secondary"), (24.6, 9.8, 8.0, 1.75, "Primary"), (21.7, 8.9, 6.6, 1.65, "Secondary"))):
        pts = [(2.4 - k * 0.4, -3 + hy, z + 1.0), (x, -3, z - 0.4), (2.4 - k * 0.4, -3 - hy, z + 1.0)]
        shell(p, ch, pts, [(hh * 0.8, 0.8), (hh, 1.1), (hh * 0.8, 0.8)], XV, 0, 1, ZV, SQUARE)
        from kit.kit import _curve

        pipe(p, "Gold", [c + XV * 0.5 + ZV * -hh for c in _curve([Vector(q) for q in pts], 8)], 0.32, 8, 1)
        for u in (0.12, 0.31, 0.5, 0.69, 0.88):
            C_ = _curve([Vector(q) for q in pts], 16)
            c = C_[int(u * (len(C_) - 1))]
            o = Vector((c.x - 0, c.y + 3, 0)).normalized()
            studs(p, [c + o * 1.0 + ZV * 0.2], lambda q, o=o: o, 0.48, "Detail")
    # upper arm: cast muscle over a black core
    blk(p, "Hardware", U(0.08), U(0.95), 5.6, 5.0, X, 1.6, 4.6, 4.4)
    capsule(p, "Primary", U(0.2, 2.0, 2.2), U(0.82, 1.4, 1.8), 3.7, 2.6)  # biceps
    capsule(p, "Primary", U(0.14, 1.4, -2.6), U(0.72, 1.0, -2.8), 4.0, 2.5)  # triceps
    capsule(p, "Secondary", U(0.3, -2.8, -0.4), U(0.86, -2.2, 0), 3.2, 2.2)
    capsule(p, "Primary", U(0.1, 4.0, -0.4), U(0.5, 4.4, -0.6), 2.7, 2.0)
    for t, rx in ((0.2, 6.6), (0.86, 5.0)):
        spun(
            p,
            "Accent",
            U(t) - du * 0.9,
            U(t) + du * 0.9,
            [(0, rx - 0.7), (0, rx - 0.2), (0.15, rx), (0.85, rx), (1, rx - 0.2), (1, rx - 0.7), (0, rx - 0.7)],
            44,
        )
        for s in (-1, 1):
            rimtube(p, "Gold", U(t) + du * s * 0.9, du, rx - 0.1, 0.26)
        studs(p, [U(t) + (XV * math.cos(TAU * i / 16) + fu * math.sin(TAU * i / 16)) * rx for i in range(16)], lambda c, t=t: c - U(t), 0.5, "Detail")
    for s in (1, -1):
        p.piston(U(0.24, s * 3.4, -5.0), U(0.92, s * 2.6, -4.0), 0.95, 0.42)
    braid(p, [U(0.14, -5.4, 1.0), U(0.4, -7.4, 2.2), U(0.7, -6.4, 2.0), U(0.94, -4.4, 0.6)], 0.6, "Gold", "Copper")
    # the vein comes out of the neck side, crosses the shoulder and runs down the outer side
    vu = b.node("veinU")
    neck = Vector((-7.6, 1.4, 34.6))
    vein(
        vu,
        p,
        [
            neck,
            (-4.6, 5.6, 35.0),
            (1.0, 7.6, 34.8),
            (6.4, 6.6, 33.0),
            (8.6, 5.8, 29.0),
            (7.6, 6.0, 23.5),
            U(0.45, 5.6, 4.0),
            U(0.72, 5.0, 3.8),
            E + Vector((6.2, 3.6, 2.4)),
            E + Vector((8.4, 1.4, 0.2)),
        ],
        1.15,
    )
    spun(p, "Primary", neck + Vector((-1.6, -0.7, -0.3)), neck + Vector((0.9, 0.4, 0.1)), [(0, 1.7), (0.2, 2.2), (0.7, 2.2), (1, 1.6)], 24)

    # ================= elbow and forearm
    p = fo
    drum(p, E, 6.2, 3.8, "Hardware", "Primary")
    # the couter: a fluted disc on each side
    for s in (1, -1):
        c = E + XV * s * 7.4
        spun(p, "Primary", c, c + XV * s * 1.3, [(0, 4.6), (0.35, 4.4), (1, 2.4)], 40)
        rimtube(p, "Gold", c + XV * s * 0.15, X, 4.7, 0.34)
        spun(p, "Gold", c + XV * s * 1.2, c + XV * s * 2.2, [(0, 1.7), (0.5, 1.45), (1, 0.4)], 20)
        for i in range(14):
            a = TAU * i / 14
            e = YV * math.cos(a) + ZV * math.sin(a)
            p.horn("Detail", [c + e * 1.6 + XV * s * 1.35, c + e * 3.0 + XV * s * 1.0, c + e * 4.3 + XV * s * 0.55], [0.2, 0.42, 0.2], 6)
    p.horn("Primary", [E - ff * 3.6, E - ff * 5.8 - df * 0.6, E - ff * 6.2 + df * 2.6], [1.7, 1.9, 0.6], 10)
    R = [(0.14, 3.0), (0.24, 4.3), (0.4, 5.6), (0.58, 6.2), (0.72, 5.9), (0.86, 4.8), (0.92, 4.0)]

    def rc(t):
        for (a, x), (c_, y) in zip(R, R[1:]):
            if a <= t <= c_:
                return x + (y - x) * (t - a) / (c_ - a)
        return 4.0

    core = b.node("core")
    spun(core, "Glow", A(0.14), A(0.92), [((t - 0.14) / 0.78, r) for t, r in R], 48)

    def rv(t):
        return 4.6 + 4.8 * min(1, max(0, t - 0.1) / 0.72) ** 0.8  # radius of the vambrace

    def P(t, a, lift=0.0):
        return A(t) + (XV * math.cos(a) + ff * math.sin(a)) * (rv(t) + lift)  # a = 0 outward, +90 front

    def nrm(a):
        return XV * math.cos(a) + ff * math.sin(a)

    OPEN = (-0.55, 2.05)  # the split in the bronze: outer side to front

    def plate_(q, ch, a0, a1, t0, t1, lift=0.0, th=1.5, n=8, m=7):
        """A curved piece of the vambrace between two angles and two heights."""
        rings = []
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            top = [tuple(P(t, a0 + (a1 - a0) * j / m, lift)) for j in range(m + 1)]
            rings.append(top + [tuple(P(t, a0 + (a1 - a0) * j / m, lift - th)) for j in range(m, -1, -1)])
        q.loft(ch, F, rings)

    a0, a1 = OPEN[1], OPEN[0] + TAU
    for t0, t1 in ((0.12, 0.36), (0.38, 0.66), (0.68, 0.9)):
        am = (a0 + a1) / 2
        plate_(p, "Primary", a0, am - 0.03, t0, t1, 0.0)
        plate_(p, "Primary", am + 0.03, a1, t0, t1, 0.0)
        plate_(p, "Secondary", a0 + 0.25, am - 0.3, t0 + 0.04, t1 - 0.04, 0.55, 0.7)
        plate_(p, "Secondary", am + 0.3, a1 - 0.25, t0 + 0.04, t1 - 0.04, 0.55, 0.7)
        for aa in (a0 + 0.25, am - 0.3, am + 0.3, a1 - 0.25):
            pipe(p, "Gold", [P(t0 + 0.04 + (t1 - t0 - 0.08) * i / 6, aa, 0.62) for i in range(7)], 0.26, 8, 2)
        for tt in (t0 + 0.025, t1 - 0.025):
            studs(p, [P(tt, a0 + (a1 - a0) * (i + 0.5) / 9, 0.05) for i in range(9)], lambda c, tt=tt: c - A(tt), 0.48, "Detail")
        for aa, bb in ((a0 + 0.25, am - 0.3), (am + 0.3, a1 - 0.25)):
            x = (aa + bb) / 2
            c = P((t0 + t1) / 2, x, 0.55)
            o = nrm(x)
            spun(p, "Gold", c - o * 0.2, c + o * 1.0, [(0, 1.5), (0.3, 1.45), (0.45, 0.9), (0.7, 0.85), (1, 0.2)], 16)
    # the spine along the back of the arm
    pipe(p, "Hardware", [P(t, (a0 + a1) / 2, 0.45) for t in (0.13, 0.3, 0.5, 0.7, 0.89)], 0.9, 12, 4)
    for i in range(9):
        t = 0.17 + i * 0.085
        c = P(t, (a0 + a1) / 2, 0.5)
        spun(p, "Detail", c - df * 0.45, c + df * 0.45, [(0, 1.0), (0.2, 1.35), (0.8, 1.35), (1, 1.0)], 16)
    # the torn lips of the split, rolled back, with gold studs
    for aa, s in ((OPEN[0], -1), (OPEN[1], 1)):
        ts = [0.13, 0.24, 0.34, 0.46, 0.56, 0.68, 0.78, 0.89]
        wob = [0, 0.1, -0.06, 0.12, -0.04, 0.1, -0.08, 0]
        pts = [P(t, aa + s * w * -1, 0.25) for t, w in zip(ts, wob)]
        pipe(p, "Detail", pts, 0.8, 12, 5)
        studs(p, [P(t, aa + s * 0.17, 0.1) for t in (0.18, 0.29, 0.4, 0.51, 0.62, 0.73, 0.84)], lambda c: c - A(0.5), 0.6, "Gold")
    # three sinews of bronze cross the split, like the muscle under it
    for t0, t1 in ((0.45, 0.62),):
        pts = [P(t0 + (t1 - t0) * u, OPEN[0] + (OPEN[1] - OPEN[0]) * u, 0.1 + 0.7 * math.sin(u * math.pi)) for u in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        pipe(p, "Primary", pts, lambda u: 0.55 + 0.5 * abs(u - 0.5) * 1.6, 12, 5)
        c = P((t0 + t1) / 2, (OPEN[0] + OPEN[1]) / 2, 0.9)
        o = nrm((OPEN[0] + OPEN[1]) / 2)
        d = (pts[3] - pts[2]).normalized()
        spun(p, "Accent", c - d * 0.8, c + d * 0.8, [(0, 0.9), (0.2, 1.15), (0.8, 1.15), (1, 0.9)], 16)
    # muscle cords of bronze run down through the split, so the gold is seen between them
    for k, (aa, ph, r_) in enumerate(((-0.05, 0, 0.95), (0.68, 2.0, 1.15), (1.45, 4.1, 0.9))):
        cord = lambda t: P(t, aa + 0.24 * math.sin(t * 8 + ph), -0.1 + 0.3 * math.sin(t * math.pi))
        pipe(
            p,
            "Primary" if k != 1 else "Accent",
            [cord(0.14 + 0.78 * i / 10) for i in range(11)],
            lambda u, r_=r_: r_ * (0.55 + 0.65 * math.sin(math.pi * u)),
            12,
            4,
        )
        for t in (0.34, 0.66):
            c = cord(t)
            d = (cord(t + 0.03) - cord(t - 0.03)).normalized()
            spun(p, "Gold", c - d * 0.5, c + d * 0.5, [(0, r_ * 1.0), (0.2, r_ * 1.4), (0.8, r_ * 1.4), (1, r_ * 1.0)], 16)
    # cuffs that close the split above and below, with the key pattern
    for t, w, r in ((0.13, 1.4, rv(0.13) + 0.1), (0.92, 3.4, 9.5)):
        spun(p, "Accent", A(t) - df * w, A(t) + df * w, [(0, r - 1.4), (0, r - 0.35), (0.1, r), (0.9, r), (1, r - 0.35), (1, r - 1.4), (0, r - 1.4)], 56)
        for s in (-1, 1):
            rimtube(p, "Gold", A(t) + df * s * w, df, r - 0.2, 0.42, 10, 56)

    def cuff(u, v, t=0.92, r=9.55, n=22):
        a = TAU * u / n
        o = XV * math.cos(a) + ff * math.sin(a)
        return A(t) + df * (-1.75 + 3.5 * v) + o * r, o

    meander(p, "Gold", cuff, 22, 0.55)
    studs(p, [A(0.13) + nrm(TAU * i / 18) * (rv(0.13) + 0.1) for i in range(18)], lambda c: c - A(0.13), 0.5, "Gold")
    p.piston(A(0.16, -4.4, -4.6), A(0.86, -6.4, -7.0), 1.0, 0.42)
    p.piston(A(0.16, 2.0, -5.8), A(0.86, 2.6, -9.2), 1.0, 0.42)
    braid(p, [A(0.06, -4.4, 2.6), A(0.3, -8.2, 3.6), A(0.65, -10.4, 2.8), A(0.9, -8.8, 1.8)], 0.65, "Gold", "Copper")
    # the vein enters at the elbow, and leaves again at the wrist, where the nail is
    vf = b.node("veinF")
    vein(vf, p, [E + Vector((8.4, 1.4, 0.2)), A(0.04, 8.4, 2.4), A(0.09, 6.6, 3.0), A(0.17, 3.4, 2.4)], 1.15, 2.6)
    ND = nrm(0.78)
    NB = A(0.9) + ND * 9.3
    vein(vf, p, [A(0.66, 4.6, 3.6), A(0.74, 6.6, 6.6), A(0.82, 7.6, 7.4), NB - df * 2.0 + ND * 0.3, NB - ND * 0.4], 1.05, 2.4)
    # the bronze nail that closes the vein: a socket, the shank still standing out of it, a broad hammered head
    spun(p, "Accent", NB - ND * 0.8, NB + ND * 0.9, [(0, 2.8), (0.55, 2.8), (0.8, 2.3), (1, 1.7)], 24)
    spun(vf, "Glow", NB + ND * 0.8, NB + ND * 1.2, [(0, 1.75), (1, 1.5)], 20)
    NH_ = NB + ND * 3.2
    spun(p, "Hardware", NB + ND * 0.9, NH_, [(0, 0.95), (1, 1.2)], 4)
    spun(p, "Detail", NH_, NH_ + ND * 1.0, [(0, 2.0), (0.25, 2.85), (0.75, 2.85), (1, 2.3)], 8)
    spun(p, "Primary", NH_ + ND * 0.9, NH_ + ND * 1.6, [(0, 1.9), (1, 0.5)], 4)

    # ================= the hand: the fist of a statue
    p = ha
    spun(p, "Hardware", H(0, 0, -0.8), H(0, 0, 4.0), [(0, 4.6), (1, 4.6)], 36)
    ribrow(p, "Detail", H(0, 0, 0), H(0, 0, 3.6), 3, 5.0, 6.2, 0.7)
    spun(p, "Primary", H(0, -0.4, 2.8), H(0, -0.4, 5.8), [(0, 6.4), (0.3, 8.4), (0.8, 8.8), (1, 8.2)], 48)
    for s in (-1, 1):
        rimtube(p, "Gold", H(0, -0.4, 4.0 + s * 1.1), HD, 8.75, 0.34)
    studs(p, [H(math.cos(TAU * i / 20) * 8.7, -0.4 + math.sin(TAU * i / 20) * 8.7, 4.0) for i in range(20)], lambda c: c - H(0, -0.4, 4.0), 0.55, "Detail")
    blk(p, "Primary", H(0, -0.8, 4.8), H(0, -0.8, 14.2), 19.4, 12.6, X, 4.4, 21.0, 11.2)
    # the back of the hand: four cords, a plate with the key band
    for i in range(4):
        x = -7.2 + i * 4.8
        capsule(p, "Primary", H(x * 0.7, -6.4, 4.8), H(x, -6.6, 13.6), 1.5, 2.2, 16)
    blk(p, "Secondary", H(0, -8.2, 5.8), H(0, -8.2, 10.4), 14.0, 1.4, X, 0.7, 15.0, 1.4)

    def hb(u, v):
        return H(-6.2 + u * 2.07, -8.95, 6.5 + 3.2 * v), -HF

    meander(p, "Gold", hb, 6, 0.42)
    for x in (-7.6, 7.6):
        studs(p, [H(x, -8.6, 8.1)], lambda c: -HF, 1.0, "Gold")
    # the sides
    for s in (1, -1):
        c = H(s * 10.0, -1.2, 9.4)
        spun(p, "Secondary", c - XV * s * 0.6, c + XV * s * 0.9, [(0, 4.8), (0.6, 4.6), (1, 3.6)], 40)
        rimtube(p, "Gold", c + XV * s * 0.7, X, 4.5, 0.36)
        spun(p, "Primary", c + XV * s * 0.8, c + XV * s * 1.8, [(0, 2.6), (0.5, 2.3), (1, 0.9)], 24)
        for i in range(10):
            a = TAU * i / 10
            e = HF * math.cos(a) + HD * math.sin(a)
            p.horn("Gold", [c + e * 2.2 + XV * s * 1.3, c + e * 3.9 + XV * s * 0.9], [0.44, 0.1], 6)
    # four fingers
    vh = b.node("veinH")
    for i in range(4):
        x = -7.8 + i * 5.2
        m = 1.0 if i in (1, 2) else 0.94
        capsule(p, "Primary", H(x, 3.0, 6.8), H(x, 9.8 * m, 10.4), 2.55, 2.7)
        spun(vh, "Glow", H(x - 2.0, 10.0 * m, 11.0), H(x + 2.0, 10.0 * m, 11.0), [(0, 1.5), (1, 1.5)], 16)  # gold shows in the knuckle joint
        spun(p, "Detail", H(x - 2.45, 10.0 * m, 11.0), H(x - 1.55, 10.0 * m, 11.0), [(0, 1.6), (0.3, 2.1), (0.7, 2.1), (1, 1.8)], 20)
        spun(p, "Detail", H(x + 1.55, 10.0 * m, 11.0), H(x + 2.45, 10.0 * m, 11.0), [(0, 1.8), (0.3, 2.1), (0.7, 2.1), (1, 1.6)], 20)
        # the knuckle cap: the hitting face
        c = H(x, 10.8 * m, 9.6)
        o = (HF - HD * 0.55).normalized()
        spun(p, "Detail", c - o * 0.4, c + o * 1.9, [(0, 2.45), (0.45, 2.4), (0.75, 1.9), (1, 1.1)], 8)
        spun(p, "Gold", c + o * 1.8, c + o * 2.9, [(0, 1.15), (0.5, 0.85), (1, 0.15)], 8)
        capsule(p, "Primary", H(x, 10.2 * m, 12.0), H(x, 9.8 * m, 17.4), 2.45, 2.3)
        spun(p, "Gold", H(x, 10.1 * m, 14.2), H(x, 10.0 * m, 15.0), [(0, 2.4), (0.3, 2.75), (0.7, 2.75), (1, 2.4)], 24)
        blk(p, "Secondary", H(x, 12.1 * m, 12.2), H(x, 11.8 * m, 13.9), 2.8, 0.9, X, 0.3)
        drum(p, H(x, 9.0 * m, 18.0), 2.1, 1.55, "Hardware", "Gold", 5)
        capsule(p, "Primary", H(x, 8.4 * m, 18.5), H(x, 2.4, 19.0), 2.3, 1.9)
        studs(p, [H(x, 6.0 * m, 20.9)], lambda c: HD, 0.8, "Detail")
        drum(p, H(x, 1.6, 18.6), 1.8, 1.2, "Hardware", "Gold", 4)
        capsule(p, "Primary", H(x, 1.0, 17.8), H(x, -2.8, 15.2), 1.8, 1.45)
    # the thumb across the inner front
    T0, T1, T2 = H(-9.0, -0.6, 7.2), H(-9.2, 6.4, 10.6), H(-7.0, 10.8, 15.0)
    capsule(p, "Primary", T0, T1, 2.6, 2.3)
    capsule(p, "Primary", T1, T2, 2.3, 1.75)
    drum(p, T1, 1.3, 1.6, "Hardware", "Gold", 5)
    spun(p, "Gold", T1.lerp(T2, 0.45), T1.lerp(T2, 0.62), [(0, 2.1), (0.5, 2.45), (1, 2.0)], 20)
    chips(up, 25, 21)
    chips(fo, 35, 22)
    chips(ha, 35, 23)
    b.spots["core"] = list(A(0.53))
    b.spots["axis"] = list(df)
    b.spots["nail"] = list(NB + ND * 1.4)
    b.spots["naild"] = list(ND)
    b.spots["out"] = list(nrm((OPEN[0] + OPEN[1]) / 2))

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
