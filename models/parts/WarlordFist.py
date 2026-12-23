"""WarlordFist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

import numpy as np

from kit.fine import between, grain
from kit.remake import *  # noqa: F403
from mathutils import Euler

GRADE = "Warlord"
PAINTS = {
    "Primary": "#1d6b36",
    "Secondary": "#10261b",
    "Accent": "#c8953a",
    "Hardware": "#141416",
    "Detail": "#9ca39a",
    "Copper": "#c4783a",
    "Red": "#8f2318",
    "Gold": "#e2ae42",
    "Ivory": "#efe4c6",
}
MESHES = {
    "Glow.HaloB": [("ember", ("Glow",))],
    "Glow.Upper": [("gemU", ("Glow",))],
    "Primary.Upper": [("gemU", ("Detail", "Primary")), ("upper", ("Detail", "Primary"))],
    "Hardware.Upper": [
        ("gemU", ("Accent", "Secondary", "Hardware", "Gold", "Red", "Ivory")),
        ("upper", ("Accent", "Secondary", "Hardware", "Gold", "Red", "Ivory")),
    ],
    "Glow.Fore": [("embers", ("Glow",))],
    "Primary.Fore": [("embers", ("Hardware", "Gold", "Primary")), ("fore", ("Hardware", "Gold", "Primary"))],
    "Accent.Fore": [("embers", ("Accent", "Red", "Secondary", "Ivory")), ("fore", ("Accent", "Red", "Secondary", "Ivory"))],
    "Hardware.Fore": [("embers", ("Detail",)), ("fore", ("Detail",))],
    "Primary.Hand": [("ember", ("Hardware", "Gold", "Accent", "Primary")), ("hand", ("Hardware", "Gold", "Accent", "Primary"))],
    "Hardware.Hand": [("ember", ("Detail", "Ivory", "Secondary")), ("hand", ("Detail", "Ivory", "Secondary"))],
}
# Roblox draws Neon with much more contrast by day, so this shows brighter and stronger than it looks here.
GLOW = "#719d53"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the effect holds its pieces at rest: the place and the turn of each.
REST = {"ember": ((5.4, 1.713, -26.917), (0.0, -0.0, 0.0))}
# How far the farthest point is from the middle, along each axis.
OVER = (13.092, 16.48, 38.39)


def embers(points, _facing, _base):
    """Bright and dark places on the light, so that it doesn't look like a flat sticker."""
    base = np.ones((len(points), 3))
    # Coals: a dim green crust, bright cracks between the plates and yellow-green hot places.
    q = points / 1.35
    steps = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)])
    near = np.floor(q)[:, None, :] + steps[None, :, :]
    jitter = np.modf(np.abs(np.sin(near @ np.array(((127.1, 269.5, 113.5), (311.7, 183.3, 271.9), (74.7, 246.1, 124.6)))) * 43758.5453))[0]
    far = np.sort(np.linalg.norm(near + jitter - q[:, None, :], axis=2), axis=1)
    crack = 1 - between(0.06, 0.3, far[:, 1] - far[:, 0])[:, None]
    hot = between(0.45, 0.68, grain(points, 0.5))[:, None]
    crust = np.array((0.12, 0.3, 0.2)) + hot * (0.35, 0.3, 0)
    base = base * (crust * (1 - crack) + (np.array((0.8, 1.25, 0.6)) + hot * (1.3, 0.4, 0.1)) * crack)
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
    # ---- helpers for the punching arms (also used by the other Fist files of this builder)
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

    _end = 0
    # Warlord's Fist (Beastmaster): a clawed beast tamer's gauntlet with a green ember caged in the back of the hand
    b = Remake("WarlordFist", (24, 30, 76), PAINTS, MESHES)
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
        Primary=(0.55, 0.34),
        Secondary=(0.6, 0.4),
        Accent=(0.9, 0.3),
        Hardware=(0.7, 0.4),
        Detail=(0.9, 0.3),
        Copper=(0.95, 0.28),
        Red=(0.15, 0.55),
        Gold=(0.92, 0.26),
        Ivory=(0.08, 0.34),
    )

    def pscale(q, ch, o, tip, n, w, h, th=0.55, rim=None, boss=False):
        """A thick hide plate with a round end that points toward `tip`, lying with its face toward n."""
        o, tip, n = Vector(o), Vector(tip).normalized(), Vector(n).normalized()
        n = (n - tip * n.dot(tip)).normalized()
        u = tip.cross(n)
        f = face(o, u, tip, n)
        h *= 0.86
        out = [
            (-w * 0.5, 0),
            (w * 0.5, 0),
            (w * 0.5, h * 0.5),
            (w * 0.4, h * 0.76),
            (w * 0.22, h * 0.93),
            (0, h),
            (-w * 0.22, h * 0.93),
            (-w * 0.4, h * 0.76),
            (-w * 0.5, h * 0.5),
        ]
        if rim:
            q.slab(rim, f @ Matrix.Translation((0, 0, -0.12)), [(x * 1.1, y * 1.07) for x, y in out], th * 0.7, 0.05)
        q.slab(ch, f, out, th, 0.16)
        q.slab(
            "Hardware",
            f @ Matrix.Translation((0, 0, th - 0.03)),
            [(-w * 0.045, h * 0.5), (w * 0.045, h * 0.5), (w * 0.015, h * 0.82), (-w * 0.015, h * 0.82)],
            0.12,
            0.03,
        )
        q.rivet(f, 0, h * 0.18, th, min(0.34, w * 0.09))

    def claw(q, pts, radii, ch="Ivory"):
        q.horn(ch, pts, radii, 8, 0.62, XV)

    def spike(q, o, n, L, r, ch="Ivory", collar="Accent"):
        o, n = Vector(o), Vector(n).normalized()
        spun(q, collar, o - n * 0.2, o + n * L * 0.24, [(0, r * 1.5), (0.6, r * 1.4), (1, r * 1.05)], 10)
        spun(q, ch, o + n * L * 0.2, o + n * L, [(0, r), (0.55, r * 0.62), (1, 0.03)], 8)

    def chain(q, pts, r=0.8, th=0.24, ch="Detail"):
        from kit.kit import _curve

        P = _curve([Vector(x) for x in pts], 14)
        last = P[0]
        k = 0
        for c in P[1:]:
            if (c - last).length < r * 1.45:
                continue
            t = (c - last).normalized()
            u = XV - t * t.dot(XV)
            if u.length < 0.2:
                u = YV - t * t.dot(YV)
            u.normalize()
            v = t.cross(u)
            w_ = u if k % 2 else v
            m = (c + last) / 2
            k += 1
            last = c
            q.loop(ch, [m + t * math.cos(TAU * i / 10) * r * 1.2 + w_ * math.sin(TAU * i / 10) * r * 0.66 for i in range(10)], th, 6)

    def collar(q, c, ax, r, w, n, L, strap="Red"):
        """A studded leather collar with spikes."""
        c, ax = Vector(c), Vector(ax).normalized()
        u = ax.orthogonal().normalized()
        v = ax.cross(u)
        spun(
            q,
            strap,
            c - ax * w / 2,
            c + ax * w / 2,
            [(0, r - 0.5), (0, r - 0.1), (0.12, r + 0.15), (0.3, r), (0.7, r), (0.88, r + 0.15), (1, r - 0.1), (1, r - 0.5)],
            44,
        )
        for s in (-1, 1):
            q.loop("Accent", [c + ax * s * w * 0.42 + (u * math.cos(TAU * i / 36) + v * math.sin(TAU * i / 36)) * (r + 0.15) for i in range(36)], 0.24, 6)
        for i in range(n):
            a = TAU * i / n
            o = u * math.cos(a) + v * math.sin(a)
            spike(q, c + o * r, o, L, L * 0.26, "Detail", "Gold")

    # ================= shoulder: a mantle of scales over a yoke, with two tusks
    p = up
    drum(p, S + XV * -1.5, 8.5, 4.4, "Hardware", "Accent")
    spun(p, "Secondary", S + XV * -5.6, S + XV * -3.6, [(0, 4.6), (0.2, 5.4), (0.8, 5.4), (1, 4.6)], 40)
    SC_ = Vector((2.6, -3.0, 29.0))

    def dome(el, az, r=(8.4, 9.6, 7.0)):
        """A point on the shoulder dome: el = height angle, az = 0 outward (+x), + to the front."""
        return SC_ + Vector((r[0] * math.cos(el) * math.cos(az), r[1] * math.cos(el) * math.sin(az), r[2] * math.sin(el)))

    def domen(el, az):
        return Vector((math.cos(el) * math.cos(az) / 8.4, math.cos(el) * math.sin(az) / 9.6, math.sin(el) / 7.0)).normalized()

    p.turned("Secondary", SC_ + Vector((0, 0, -1.5)), SC_ + Vector((0, 0, 6.4)), [(0, 6.8), (0.35, 7.0), (0.7, 5.6), (1, 1.6)], 32)
    for row, (el, n, w, h) in enumerate(((0.12, 11, 4.3, 5.6), (0.5, 10, 4.1, 5.2), (0.92, 8, 3.8, 4.8))):
        for i in range(n):
            az = -2.35 + 4.7 * (i + (0.5 if row % 2 else 0)) / (n - 1 + (1 if row % 2 else 0))
            nn = domen(el, az)
            tip = Vector((math.cos(az) * math.sin(el), math.sin(az) * math.sin(el), -math.cos(el)))
            pscale(p, "Primary", dome(el + 0.26, az) + nn * (0.25 + row * 0.12), tip + nn * 0.16, nn, w, h, 0.65)
    # the crest: a brass spine over the top with a row of low ivory teeth
    crest = [dome(1.2, -1.57, (8.8, 10.2, 7.6)), dome(1.45, 0, (8.8, 10.2, 8.2)) + Vector((-1.6, 0, 0)), dome(1.2, 1.57, (8.8, 10.2, 7.6))]
    p.horn("Accent", [dome(0.25, -1.57, (8.6, 10.2, 7.4))] + crest + [dome(0.25, 1.57, (8.6, 10.2, 7.4))], [0.5, 0.9, 1.0, 0.9, 0.5], 8)
    # two tusks that sweep from the yoke forward and down
    for x, L in ((9.4, 1.0), (1.4, 0.85)):
        base = Vector((x, 1.6, 30.6))
        claw(p, [base, base + Vector((1.0, 5.6, 0.4)) * L, base + Vector((1.1, 10.2, -2.6)) * L, base + Vector((0.6, 11.8, -7.6)) * L], [2.3, 2.0, 1.3, 0.1])
        spun(p, "Accent", base - Vector((0.15, 0.9, 0)), base + Vector((0.45, 2.3, 0.15)), [(0, 2.5), (0.3, 2.75), (0.7, 2.35), (1, 2.15)], 20)
        for k, c in enumerate((base + Vector((0.75, 3.7, 0.35)) * L, base + Vector((1.05, 7.4, -0.5)) * L)):
            spun(
                p, "Gold", c - Vector((0, 0.4, -k * 0.2)), c + Vector((0, 0.4, -k * 0.2)), [(0, 1.85 - k * 0.4), (0.5, 2.05 - k * 0.4), (1, 1.8 - k * 0.4)], 18
            )
    # a round badge with a green stone on the outer side
    o = dome(0.45, 0) + domen(0.45, 0) * 1.0
    nn = domen(0.45, 0)
    spun(p, "Accent", o - nn * 0.4, o + nn * 0.9, [(0, 2.7), (0.5, 2.7), (0.75, 2.2), (1, 2.0)], 24)
    for i in range(8):
        a = TAU * i / 8
        e1 = nn.cross(YV).normalized()
        e2 = nn.cross(e1)
        hexbolts(p, [o + nn * 0.7 + (e1 * math.cos(a) + e2 * math.sin(a)) * 2.25], nn, 0.3)
    ug = b.node("gemU")
    spun(ug, "Glow", o + nn * 0.8, o + nn * 1.6, [(0, 1.6), (0.6, 1.25), (1, 0.5)], 7)
    # upper arm: twisted iron muscle, bound with leather
    blk(p, "Hardware", U(0.06), U(0.94), 5.0, 4.6, X, 1.4, 4.2, 4.0)
    for i in range(6):
        a0 = TAU * i / 6
        pipe(
            p,
            "Secondary" if i % 2 else "Detail",
            [
                U(t, math.cos(a0 + t * 2.6) * (3.6 + 1.2 * math.sin(t * math.pi)), math.sin(a0 + t * 2.6) * (3.3 + 1.0 * math.sin(t * math.pi)))
                for t in [0.08 + 0.86 * k / 9 for k in range(10)]
            ],
            1.15 if i % 2 else 0.8,
            12,
            3,
        )
    for t, r in ((0.2, 5.4), (0.83, 4.9)):
        collar(p, U(t), du, r, 2.1, 10, 2.2)
    for k, t in enumerate((0.36, 0.52, 0.68)):
        w = 7.6 - k * 0.6
        blk(p, "Secondary" if k == 1 else "Primary", U(t - 0.075, 5.8, 0.2), U(t + 0.075, 5.6 - k * 0.25, 0.2), w, 1.5, fu, 0.5, w - 0.6, 1.4)
        for yy in (w * 0.34, -w * 0.34):
            hexbolts(p, [U(t - 0.02, 6.6 - k * 0.12, yy)], XV, 0.5, "Gold")
        blk(p, "Accent", U(t + 0.06, 6.15 - k * 0.2, -w * 0.5), U(t + 0.06, 6.15 - k * 0.2, w * 0.5), 0.55, 0.9, XV, 0.15)
        for yy in (4.8, -4.9):
            blk(p, "Primary" if k != 1 else "Secondary", U(t - 0.075, 0.4, yy), U(t + 0.075, 0.4, yy), 5.6, 1.3, XV, 0.4)
        hexbolts(p, [U(t, 0.4, 5.6)], fu, 0.42, "Gold")
        hexbolts(p, [U(t, 0.4, -5.7)], -fu, 0.42, "Gold")
    for s in (1, -1):
        p.piston(U(0.1, s * 2.4, -5.6), U(0.92, s * 2.2, -4.4), 0.9, 0.42)
    braid(p, [U(0.12, -4.6, 1.6), U(0.4, -7.0, 3.0), U(0.72, -6.4, 2.6), U(0.95, -4.6, 0.6)], 0.6, "Gold", "Hardware")
    chain(p, [U(0.2, 3.4, -4.8), U(0.45, 6.8, -5.4), U(0.7, 6.6, -4.6), U(0.83, 3.8, -3.8)], 0.8, 0.25)

    # ================= elbow and forearm
    p = fo
    drum(p, E, 6.6, 3.9, "Hardware", "Accent")
    for s in (1, -1):
        spun(p, "Primary", E + XV * s * 7.2, E + XV * s * 8.6, [(0, 3.9), (0.5, 3.7), (1, 2.9)], 8)
        spun(p, "Accent", E + XV * s * 8.4, E + XV * s * 9.1, [(0, 2.2), (0.6, 2.1), (1, 1.6)], 24)
        spike(p, E + XV * s * 9.0, XV * s, 2.4, 0.8, "Ivory", "Gold")
        for i in range(8):
            a = TAU * i / 8
            hexbolts(p, [E + XV * s * 8.55 + YV * math.cos(a) * 2.9 + ZV * math.sin(a) * 2.9], XV * s, 0.36, "Gold")
    spike(p, E - ff * 3.4 + df * 1.0, -ff - df * 0.8, 5.0, 1.0)
    RS = [(0, 3.6), (0.12, 4.8), (0.4, 6.0), (0.7, 7.2), (0.92, 8.2), (1, 7.6)]

    def rf(t):
        for (a, x), (c_, y) in zip(RS, RS[1:]):
            if a <= t <= c_:
                return x + (y - x) * (t - a) / (c_ - a)
        return 7.6

    spun(p, "Secondary", A(0.06), A(0.9), [(max(0, (t - 0.06) / 0.84), r) for t, r in ((0.06, 4.2), (0.2, 5.0), (0.4, 5.8), (0.7, 7.0), (0.9, 7.8))], 44)

    def around(t, a, r=None):
        o = XV * math.cos(a) + ff * math.sin(a)
        return A(t) + o * (rf(t) if r is None else r), o

    # rows of scales, tips toward the wrist; a window is left on the outer front for the lamps of the ember
    for row in range(5):
        t = 0.13 + row * 0.147
        n = 10
        for i in range(n):
            a = TAU * (i + 0.5 * (row % 2)) / n
            am = math.atan2(math.sin(a - 0.95), math.cos(a - 0.95))
            if abs(am) < 0.62 and 1 <= row <= 3:
                continue
            o_, o = around(t, a, rf(t + 0.05) + 0.1 + 0.04 * row)
            w = TAU * rf(t + 0.06) / n * 1.16
            pscale(
                p,
                ("Secondary", "Primary", "Secondary", "Primary", "Primary")[row],
                o_ - df * 0.4,
                df + o * 0.2,
                o,
                w,
                6.0,
                0.75,
                "Accent" if row == 4 else None,
            )
    # the window: a grate of claw-shaped bars over green embers
    eg = b.node("embers")
    o0 = XV * math.cos(0.95) + ff * math.sin(0.95)
    t0 = XV * -math.sin(0.95) + ff * math.cos(0.95)

    def W(t, s, lift=0.0):
        o_, o = around(t, 0.95 + s / rf(t), rf(t) + lift)
        return o_

    import random as _r

    rnd_ = _r.Random(5)
    for i in range(6):
        for j in range(4):
            t = 0.31 + i * 0.076 + rnd_.uniform(-0.015, 0.015)
            s = -3.0 + j * 2.0 + rnd_.uniform(-0.4, 0.4)
            c = W(t, s, -0.55)
            o = (c - A(t)).normalized()
            eg.turned("Glow", c - o * 0.7, c + o * rnd_.uniform(0.2, 0.7), [(0, 1.15), (0.6, 0.95), (1, 0.25)], 6)
    for k in (-1, 0, 1):
        pipe(p, "Accent", [W(0.25, k * 2.3 - 1.4, 0.75), W(0.42, k * 2.3 - 0.2, 1.15), W(0.58, k * 2.3 + 0.7, 1.25), W(0.77, k * 2.3 + 1.3, 0.7)], 0.48, 10, 4)
    for t in (0.27, 0.75):
        pipe(p, "Accent", [W(t, s, 0.7) for s in (-4.4, -2.2, 0, 2.2, 4.4)], 0.62, 10, 3)
        for s in (-3.6, 0, 3.6):
            c = W(t, s, 1.1)
            hexbolts(p, [c], (c - A(t)).normalized(), 0.4, "Gold")
    for s in (-4.5, 4.5):
        pipe(p, "Accent", [W(t, s, 0.6) for t in (0.27, 0.39, 0.51, 0.63, 0.75)], 0.55, 10, 3)
    # the whip, coiled and hung on the outer back of the arm
    wc = A(0.4, 9.6, -3.4)
    for k, (rr, dx) in enumerate(((4.4, 0), (4.0, 0.75), (3.6, 0.1), (3.1, 0.9))):
        p.loop(
            "Red" if k % 2 == 0 else "Hardware",
            [wc + XV * (dx + 0.2 * math.sin(i * 0.9)) + ff * math.cos(TAU * i / 30) * rr * 0.72 + df * math.sin(TAU * i / 30) * rr for i in range(30)],
            0.55,
            8,
        )
    spun(p, "Accent", wc - df * 7.0 + XV * 0.4, wc - df * 3.4 + XV * 0.4, [(0, 0.7), (0.1, 1.05), (0.25, 0.8), (0.9, 0.9), (1, 1.1)], 12)
    blk(p, "Red", wc - df * 0.2 - ff * 4.4 + XV * 0.4, wc - df * 0.2 - ff * 1.6 + XV * 0.4, 1.6, 2.6, XV, 0.3)
    # a leash of chain down the front, and cables behind
    chain(p, [A(0.06, -4.0, 4.0), A(0.26, -7.6, 5.6), A(0.55, -8.6, 5.4), A(0.84, -5.6, 8.0)], 0.9, 0.3)
    braid(p, [A(0.04, 2.0, -4.6), A(0.22, 4.0, -8.6), A(0.6, 4.6, -10.2), A(0.88, 4.0, -8.6)], 0.75, "Gold", "Hardware")
    p.piston(A(0.1, -3.0, -5.6), A(0.86, -4.6, -9.2), 1.1, 0.42)
    for t, s in ((0.3, -1.4), (0.52, -1.0), (0.72, -0.6)):
        o_, o = around(t, -math.pi / 2, rf(t) + 1.0)
        spike(p, o_, o - df * 0.7, 4.6, 0.95)
    # the wrist collar
    collar(p, A(0.93), df, 8.6, 3.6, 14, 3.0)
    spun(p, "Hardware", A(0.96), A(1.02), [(0, 7.0), (0.6, 7.2), (1, 6.0)], 40)

    # ================= the hand
    p = ha
    spun(p, "Detail", H(0, 0, -0.6), H(0, 0, 3.4), [(0, 4.4), (1, 4.4)], 32)
    ribrow(p, "Hardware", H(0, 0, 0), H(0, 0, 3.4), 3, 4.6, 5.6, 0.6)
    spun(p, "Secondary", H(-0.6, 0, 2.8), H(-0.6, 0, 5.2), [(0, 5.8), (0.4, 7.2), (1, 7.4)], 44)
    blk(p, "Secondary", H(-1.8, -0.6, 4.4), H(-1.8, -0.6, 14.0), 14.6, 11.6, X, 2.6, 16.4, 10.0)
    # the inner side and the back of the fist: scales
    for x in (-6.6, -2.0, 2.6):
        pscale(p, "Primary", H(x, -7.0, 4.2), HD - HF * 0.08, -HF, 5.0, 7.4, 0.8)
        pscale(p, "Primary", H(x + 1.6 - 0.5, -6.4, 9.0), HD + HF * 0.1, -HF, 4.4, 6.2, 0.7)
    for y, z in ((-3.4, 4.6), (2.2, 4.6), (-0.6, 8.4)):
        pscale(p, "Primary", H(-9.8, y, z), HD - XV * 0.06, -XV, 5.0, 7.0, 0.7)
    for i in range(3):
        spike(p, H(-6.6 + i * 4.6, -8.0, 7.2), -HF - HD * 0.25, 3.4, 0.75)
    # four fingers, each ending in a talon
    for i in range(4):
        x = -8.2 + i * 4.55
        lean = (x + 1.4) * 0.06
        blk(p, "Primary", H(x, 3.6, 7.4), H(x, 8.6, 10.2), 4.1, 3.8, X, 0.9, 4.0, 3.6)
        pscale(p, "Primary", H(x, 5.0, 6.0), HF * 0.8 + HD * 0.6, HF * -0.45 - HD, 4.0, 5.4, 0.65)
        drum(p, H(x, 8.8, 11.0), 1.95, 1.7, "Hardware", "Gold", 5)
        spun(p, "Accent", H(x, 9.4, 10.4), H(x, 11.9, 8.9), [(0, 2.2), (0.35, 2.15), (0.6, 1.7), (1, 1.2)], 8)
        spike(p, H(x, 11.6, 9.1), HF - HD * 0.6, 3.0, 0.75, "Ivory", "Gold")
        blk(p, "Secondary", H(x, 9.0, 11.6), H(x, 9.2, 15.2), 3.9, 3.6, X, 0.8)
        pscale(p, "Primary", H(x, 10.9, 11.6), HD + HF * 0.1, HF, 4.2, 5.4, 0.7)
        drum(p, H(x, 8.8, 16.2), 1.8, 1.35, "Hardware", "Gold", 4)
        spun(p, "Accent", H(x, 8.4, 16.2), H(x + lean * 0.3, 6.9, 18.0), [(0, 1.8), (0.3, 2.05), (1, 1.65)], 14)
        claw(p, [H(x, 7.8, 17.0), H(x + lean, 7.2, 20.0), H(x + lean * 1.4, 3.8, 21.1), H(x + lean * 1.6, 1.0, 19.0)], [2.0, 1.65, 0.95, 0.05])
        claw(p, [H(x, 9.7, 15.4), H(x + lean * 0.6, 12.4, 17.4), H(x + lean, 11.8, 20.6)], [1.35, 0.9, 0.04])
    # the thumb
    T0, T1, T2 = H(-9.0, -0.4, 7.0), H(-9.3, 4.4, 10.4), H(-9.0, 7.4, 14.0)
    blk(p, "Primary", T0, T1, 3.4, 4.0, X, 0.9)
    blk(p, "Secondary", T1, T2, 3.0, 3.4, X, 0.8)
    drum(p, T1, 1.6, 1.45, "Hardware", "Gold", 4)
    claw(p, [T2, H(-6.8, 8.6, 17.6), H(-4.4, 6.8, 19.4)], [1.5, 1.0, 0.05])
    spun(p, "Accent", T2.lerp(T1, 0.15), T2.lerp(H(-6.8, 8.6, 17.6), 0.35), [(0, 1.8), (0.5, 2.0), (1, 1.55)], 14)
    # ---- the cage in the back of the hand, and the ember asleep in it
    CG = H(5.4, -0.4, 9.2)
    AX = XV
    RY, RZ = 6.6, 7.6

    def rim(a, ry=RY, rz=RZ, x=0.0):
        return CG + XV * x + HF * math.cos(a) * ry + HD * math.sin(a) * rz

    spun_n = 40
    p.loft(
        "Secondary",
        F,
        [
            [tuple(rim(TAU * i / spun_n, ry, rz, x)) for i in range(spun_n)]
            for ry, rz, x in (
                (RY + 1.0, RZ + 1.0, -1.6),
                (RY + 1.1, RZ + 1.1, 0.9),
                (RY + 0.2, RZ + 0.2, 1.7),
                (RY - 0.8, RZ - 0.8, 1.2),
                (RY - 1.2, RZ - 1.2, -0.6),
            )
        ],
        False,
    )
    p.loft("Hardware", F, [[tuple(rim(TAU * i / spun_n, RY - 1.0, RZ - 1.0, x)) for i in range(spun_n)] for x in (-1.4, -1.0)])
    p.loop("Accent", [rim(TAU * i / 40, RY + 0.45, RZ + 0.45, 1.75) for i in range(40)], 0.62, 10)
    for i in range(16):
        hexbolts(p, [rim(TAU * (i + 0.5) / 16, RY + 0.45, RZ + 0.45, 2.0)], XV, 0.5, "Gold")

    def domex(y, z):
        return 1.6 + 4.6 * max(0, 1 - (y / RY) ** 2 - (z / RZ) ** 2) ** 0.5

    def bar(y0, z0, y1, z1, r):
        pts = []
        for k in range(11):
            u = k / 10
            y = y0 + (y1 - y0) * u
            z = z0 + (z1 - z0) * u
            pts.append(CG + XV * domex(y * 0.98, z * 0.98) + HF * y + HD * z)
        pipe(p, "Accent", pts, r, 10, 2)

    # a lattice of slanted bars, so it reads as a cage and not as an eye
    for off in (-3.3, 3.3):
        for s in (1, -1):
            hits = []
            for k in range(-60, 61):
                u = k / 5.0
                y = u * 0.65 + off * 0.76
                z = s * u * 0.76 - off * 0.65 * s
                if (y / (RY - 0.4)) ** 2 + (z / (RZ - 0.4)) ** 2 < 1:
                    hits.append((y, z))
            if len(hits) > 2:
                bar(*hits[0], *hits[-1], 0.46)
    for y, z in ((0, 4.3), (0, -4.3), (4.3, 0), (-4.3, 0)):
        c = CG + XV * (domex(y, z) + 0.35) + HF * y + HD * z
        spun(p, "Gold", c - XV * 0.4, c + XV * 0.55, [(0, 0.85), (0.6, 0.75), (1, 0.35)], 8)
    # claws of brass that hold the cage
    for a in (0.6, 2.55, 3.75, 5.7):
        claw(p, [rim(a, RY + 2.0, RZ + 2.0, -1.0), rim(a, RY + 1.2, RZ + 1.2, 2.6), rim(a, RY - 0.9, RZ - 0.9, 3.6)], [1.1, 0.8, 0.05], "Accent")
    em = b.node("ember", CG)

    def lump(c, r, seed):
        d = random.Random(seed)
        for v in bmesh.ops.create_icosphere(em.mesh["Glow"], subdivisions=2, radius=1)["verts"]:
            k = d.uniform(0.8, 1.16)
            n_ = v.co.copy()
            v.co = c + Vector((n_.x * r * 0.9 * k, n_.y * r * k, n_.z * r * k))

    # curled like a sleeping animal: a spine of coals that winds in on itself
    for i in range(17):
        u = i / 16
        a = -2.2 + u * 6.6
        rad = 5.0 * (1 - 0.68 * u)
        r = 1.55 * (1 - 0.66 * u) + 0.22
        if i < 2:
            r = 2.1 - i * 0.25  # the head, tucked against the tail
        c = Vector((1.5 + 1.2 * (1 - u), math.cos(a) * rad * 0.92, -math.sin(a) * rad * 1.08))
        lump(c, r, 30 + i)
        if 1 < i < 12:  # a ridge of small coals along its back
            lump(c + Vector((0.3, math.cos(a) * r * 0.95, -math.sin(a) * r * 0.95)), r * 0.38, 70 + i)
    chips(up, 20, 11)
    chips(fo, 30, 12)
    chips(ha, 25, 13)
    b.spots["cage"] = list(CG)
    b.spots["win"] = list(W(0.51, 0, 0.6))
    b.spots["winn"] = list(o0)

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
