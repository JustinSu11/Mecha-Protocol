"""JunkFist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_junk import V, flat_, junk_look, rust, strap, weld

GRADE = "Junk"
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {
    "Primary.Upper": [("upper", ("Detail", "Primary", "Red"))],
    "Hardware.Upper": [("upper", ("Accent", "Secondary", "Hardware"))],
    "Primary.Fore": [("fore", ("Hardware", "Primary", "Secondary"))],
    "Accent.Fore": [("fore", ("Accent",))],
    "Hardware.Fore": [("fore", ("Detail", "Red"))],
    "Primary.Hand": [("hand", ("Primary", "Accent", "Secondary", "Hardware"))],
    "Hardware.Hand": [("hand", ("Detail", "Red"))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.236, 14.916, 37.94)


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
    b = Remake("JunkFist", (24, 30, 76), PAINTS, MESHES)
    S, E, T = V((0, -3, 28)), V((0, -8.44, 7.72)), V((0, 0.35, -17.81))
    up = b.node("upper")
    fo = b.node("fore")
    ha = b.node("hand")
    XV = V((1, 0, 0))
    from kit import tier_junk as own_tier

    _torn = own_tier.torn

    def torn(q, ch, P, nu, nv, th=0.28, **k):
        _torn(q, ch, P, max(4, round(nu * 0.6)), max(3, round(nv * 0.6)), th, **k)

    def cylx(q, ch, c, x0, x1, r, sides=28, c_=0.3):
        L = x1 - x0
        k = min(0.45, c_ / L)
        spun(q, ch, (x0, c[1], c[2]), (x1, c[1], c[2]), [(0, r - c_), (k, r), (1 - k, r), (1, r - c_)], sides)

    def bolts_x(q, c, x, r, n, size=0.34, skip=(), s=1):
        for i in range(n):
            if i in skip:
                continue
            a = TAU * i / n + 0.3
            o = V((x, c[1] + math.cos(a) * r, c[2] + math.sin(a) * r))
            spun(q, "Detail", o - XV * 0.1 * s, o + XV * 0.5 * s, [(0, size), (0.6, size), (1, size * 0.65)], 6)

    def plate(q, ch, c, u, v, n, w, h, seed, nu=9, nv=8, holes=(), jag=0.3, th=0.34):
        f = face(V(c), u, v, n)
        torn(q, ch, flat_(f, w, h), nu, nv, th, holes=holes, jag=jag, seed=seed)
        return f

    def studs(q, f, w, h, z=0.28, miss=(2,), size=0.27):
        for i, (x, y) in enumerate(((-0.36, -0.36), (0.36, -0.36), (0.36, 0.36), (-0.36, 0.36))):
            if i not in miss:
                q.bolt(f, x * w, y * h, z, size, "Detail")

    def blot(q, f, x, y, ru, rv, seed, z=0.2):
        m = f @ Matrix.Translation((x, y, 0))
        rust(q, flat_(m, ru * 2, rv * 2), 0.5, 0.5, 0.42, 0.42, seed, lift=z)

    def seam(q, f, pts, z=0.3, r=0.2):
        weld(q, [f @ V((x, y, z)) for x, y in pts], r)

    # ---------------- upper: shoulder drum, pauldron, slim arm, two pistons
    p = up

    def wire(q, a, c, R, turns=4.5, r=0.1, ch="Detail"):
        coil(q, ch, a, c, R, turns, r, 5, 9)
        f = along(V(a), V(c))
        pipe(q, ch, [f @ V((R, 0, 0)), f @ V((R + 0.5, 0.3, -0.3)), f @ V((R + 0.55, 0.9, -0.8))], r, 5)

    cylx(p, "Hardware", S, -10.6, -7.6, 5.4)
    cylx(p, "Detail", S, -7.8, -7.0, 4.4)
    cylx(p, "Hardware", S, -7.2, 5.6, 4.7)
    for x in (-6.2, -4.6, 3.6):
        cylx(p, "Red", S, x, x + 0.8, 5.15, 28, 0.2)
    cylx(p, "Secondary", S, 5.4, 7.6, 5.3)
    cylx(p, "Accent", S, 7.4, 8.4, 3.6, 24)
    cylx(p, "Hardware", S, 8.2, 9.4, 1.6, 12)
    bolts_x(p, S, 7.6, 4.45, 9, 0.4, skip=(3,))
    bolts_x(p, S, 8.4, 2.6, 6, 0.34, skip=(1, 4))
    bolts_x(p, S, -10.6, 3.9, 8, 0.42, skip=(5,), s=-1)
    wire(p, S + XV * -3.4, S + XV * -1.0, 4.95, 5, 0.17)

    # pauldron: sheets of different origin rolled over the top
    def roll(x0, x1, a0, a1, r, sag=0.0):
        def P(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            rr_ = r + 0.2 * math.sin(u * 9 + v * 6)
            return (x0 + (x1 - x0) * v, S.y + math.cos(a) * rr_, S.z + math.sin(a) * rr_ - sag * v)

        return P

    A = roll(-4.6, 4.4, -12, 192, 8.7)
    B_ = roll(3.6, 11.0, 18, 172, 9.3, 0.6)
    Cc = roll(-7.6, -3.8, 35, 150, 8.3)
    torn(p, "Primary", A, 24, 10, 0.42, holes=[(0.3, 0.45, 0.1)], jag=0.35, seed=3)
    torn(p, "Secondary", B_, 20, 9, 0.42, holes=[(0.8, 0.5, 0.09)], jag=0.45, seed=7)
    torn(p, "Accent", Cc, 10, 5, 0.34, jag=0.6, seed=9)
    torn(p, "Accent", roll(-2.6, 2.8, 62, 112, 9.25), 8, 6, 0.3, jag=0.35, seed=12)
    for x, a in ((-2.0, 66), (2.2, 66), (-2.0, 108), (4.6, 40), (4.6, 148), (10.0, 90), (-3.6, 20), (-3.6, 165)):
        o = V((x, S.y + math.cos(math.radians(a)) * 9.5, S.z + math.sin(math.radians(a)) * 9.5))
        n = (o - V((x, S.y, S.z))).normalized()
        spun(p, "Detail", o - n * 0.4, o + n * 0.3, [(0, 0.42), (0.7, 0.42), (1, 0.26)], 6)

    def onroll(x, a, r):
        return V((x, S.y + math.cos(math.radians(a)) * r, S.z + math.sin(math.radians(a)) * r))

    weld(p, [onroll(-2.7 + 0.1 * math.sin(a), a, 9.45) for a in range(62, 113, 10)], 0.24)
    weld(p, [onroll(3.9 + 0.2 * math.sin(a / 9), a, 9.55) for a in range(20, 171, 15)], 0.26)
    strap(p, [onroll(0.9, a, 9.8 if 30 < a < 150 else 9.2) for a in (8, 40, 70, 95, 125, 150, 178)], 1.3, XV, "Hardware", 0.35)
    for x, a, k in ((-1.5, 35, 1), (2.0, 135, 2), (7.2, 60, 3), (8.4, 125, 4), (-3, 140, 5), (6.5, 150, 6), (0.5, 78, 7)):
        rust(p, roll(x - 2, x + 2, a - 18, a + 18, 9.55 if x > 3.6 else 9.0, 0.3 if x > 3.6 else 0), 0.5, 0.5, 0.34, 0.34, k, lift=0.24)
    # outer skirt, hanging crooked on the +x side
    f = plate(p, "Primary", (11.15, -4.0, 28.6), (0, 1, 0.16), (0, -0.16, 1), XV, 12.0, 8.6, 21, 11, 8, holes=[(0.76, 0.3, 0.1)])
    pf = plate(p, "Accent", (11.55, -6.0, 30.0), (0, 1, -0.2), (0, 0.2, 1), XV, 5.0, 3.8, 22, 6, 5, th=0.26)
    studs(p, pf, 5.0, 3.8, 0.18, miss=(3,))
    seam(p, pf, [(-2.3, -1.7), (-2.4, 0), (-2.2, 1.6)], 0.18)
    seam(p, pf, [(-1.8, -1.9), (0.2, -1.8), (2.0, -2.0)], 0.18)
    studs(p, f, 12.0, 8.6, 0.22, miss=(1,), size=0.36)
    blot(p, f, 3.2, 1.8, 2.0, 1.4, 23)
    blot(p, f, -3.4, -2.6, 1.7, 1.1, 24)
    for y in (-8.5, 0.5):
        pipe(p, "Hardware", [(8.6, y, 32.5), (10.2, y, 31), (10.9, y, 28.5)], 0.45, 8)
    for y, ch in ((-6, "Red"), (0, "Secondary")):
        f = plate(p, ch, (-1.0 + y * 0.1, y * 0.9 - 2.2, 36.6 - abs(y + 3) * 0.2), XV, (0, 1, -y * 0.03 - 0.1), (0, 0, 1), 4.2, 3.0, 30 + y, 5, 4, th=0.24)
        studs(p, f, 4.2, 3.0, 0.16)
    # slim upper arm: bent dark tube, collars, wire, cables
    d1 = (E - S).normalized()
    mid = S.lerp(E, 0.5) + V((0, -0.5, 0))
    pipe(p, "Hardware", [S, S.lerp(E, 0.3), mid, E.lerp(S, 0.2), E], 2.15, 14)
    for t in (0.3, 0.39, 0.7):
        c = S.lerp(E, t)
        spun(p, "Detail" if t < 0.5 else "Red", c - d1 * 0.5, c + d1 * 0.5, [(0, 2.4), (0.2, 2.85), (0.8, 2.85), (1, 2.4)], 16)
    wire(p, S.lerp(E, 0.46), S.lerp(E, 0.64), 2.55, 8, 0.17, "Accent")
    # rag plates clamped on the tube
    for t, ch, side, sd in ((0.52, "Secondary", 1, 41), (0.6, "Primary", -1, 42)):
        c = S.lerp(E, t)
        f = plate(p, ch, c + XV * side * 3.0, (0, 1, 0.26), -d1, XV * side, 4.2, 8.4, sd, 6, 10, holes=[(0.5, 0.75, 0.12)] if side > 0 else ())
        studs(p, f, 4.2, 8.4, 0.2, miss=(0,))
        seam(p, f, [(-1.7, -3.6), (0, -3.9), (1.8, -3.5)], 0.22)
        blot(p, f, 0.4, -1.0, 1.3, 1.8, sd + 3)
        for k in (-2.6, 2.6):
            pipe(p, "Hardware", [c - d1 * k, c - d1 * k + XV * side * 2.9], 0.5, 8)
    # armor over the arm: torn sheets on front, outer side and back. The front steps in toward the elbow so the forearm can fold.
    AL = (E - S).length
    F1 = V((0, -d1.z, d1.y))
    au = lambda t, x, y: S + d1 * AL * t + XV * x + F1 * y

    def reach(t):
        return 6.2 if t < 0.32 else 6.2 - (t - 0.32) * 18 if t < 0.5 else max(1.6, 2.96 - (t - 0.5) * 12)

    def ufront(t0, t1, x0, x1, out=0):
        def P(u, v):
            t = t0 + (t1 - t0) * v
            return tuple(au(t, x0 + (x1 - x0) * u, reach(t) + out - 0.5 * (2 * u - 1) ** 2))

        return P

    def uback(t0, t1, x0, x1, out=0):
        def P(u, v):
            t = t0 + (t1 - t0) * v
            return tuple(au(t, x1 + (x0 - x1) * u, -(6.2 + out - 0.8 * (2 * u - 1) ** 2 - max(0, t - 0.7) * 7)))

        return P

    def uside(t0, t1, a=0, c=1, out=0):
        def P(u, v):
            t = t0 + (t1 - t0) * v
            hi, lo = reach(t) - 0.5, -5.6 + max(0, t - 0.7) * 6
            k = a + (c - a) * u
            y = hi + (lo - hi) * k
            return tuple(au(t, 7.0 + out - 0.7 * (2 * k - 1) ** 2, y))

        return P

    torn(p, "Primary", ufront(0.17, 0.6, -3.2, 7.2), 14, 16, 0.45, holes=[(0.7, 0.62, 0.09)], jag=0.3, seed=31)
    torn(p, "Secondary", uside(0.2, 0.82), 14, 18, 0.45, holes=[(0.35, 0.72, 0.09)], jag=0.3, seed=32)
    torn(p, "Accent", uback(0.18, 0.56, -7.0, 3.2), 14, 14, 0.45, holes=[(0.72, 0.4, 0.09)], jag=0.35, seed=33)
    torn(p, "Secondary", uback(0.52, 0.86, -6.6, 2.8, 0.4), 13, 12, 0.45, jag=0.4, seed=34)
    torn(p, "Accent", uside(0.42, 0.64, 0.1, 0.72, 0.5), 9, 7, 0.32, jag=0.3, seed=35)
    torn(p, "Primary", uside(0.66, 0.84, 0.3, 1.02, 0.45), 8, 6, 0.32, jag=0.45, seed=36)
    torn(p, "Secondary", ufront(0.22, 0.38, -2.0, 3.2, 0.45), 8, 6, 0.3, jag=0.35, seed=37)
    torn(p, "Primary", uback(0.24, 0.42, -5.6, -1.0, 0.45), 8, 7, 0.3, jag=0.4, seed=38)
    for P_ in (ufront(0.17, 0.6, -3.2, 7.2, 0.3), uside(0.2, 0.82, out=0.3), uback(0.18, 0.56, -7.0, 3.2, 0.3), uback(0.52, 0.86, -6.6, 2.8, 0.7)):
        for u, v in ((0.1, 0.08), (0.9, 0.1), (0.9, 0.9), (0.1, 0.55)):
            o = V(P_(u, v))
            n = o - au((o - S).dot(d1) / AL, 0, 0)
            n = (n - d1 * n.dot(d1)).normalized()
            spun(p, "Detail", o - n * 0.35, o + n * 0.4, [(0, 0.45), (0.65, 0.45), (1, 0.26)], 6)
    weld(p, [V(uside(0.42, 0.64, 0.1, 0.72, 0.8)(0.02 + 0.03 * math.sin(k * 2), k / 5)) for k in range(6)], 0.22)
    weld(p, [V(ufront(0.22, 0.38, -2.0, 3.2, 0.75)(k / 5, 0.02)) for k in range(6)], 0.22)
    weld(p, [V(uback(0.52, 0.86, -6.6, 2.8, 0.7)(k / 6, 0.03 + 0.03 * math.sin(k * 3))) for k in range(7)], 0.24)
    for k, (P_, u, v) in enumerate(
        (
            (ufront(0.17, 0.6, -3.2, 7.2), 0.45, 0.72),
            (uside(0.2, 0.82), 0.6, 0.2),
            (uside(0.2, 0.82), 0.4, 0.9),
            (uback(0.18, 0.56, -7.0, 3.2), 0.4, 0.75),
            (uback(0.52, 0.86, -6.6, 2.8, 0.4), 0.6, 0.6),
        )
    ):
        rust(p, P_, u, v, 0.22, 0.14, 200 + k, lift=0.3)
    # crooked bent straps round the sheets
    strap(
        p,
        [
            au(0.5, -3.6, reach(0.5) + 0.2),
            au(0.49, 3.0, reach(0.49) + 0.45),
            au(0.48, 7.2, reach(0.48) - 0.2),
            au(0.47, 7.5, 0),
            au(0.49, 6.6, -5.6),
            au(0.5, 2.2, -6.3),
        ],
        1.1,
        d1,
        "Hardware",
        0.35,
    )
    strap(p, [au(0.74, -6.6, -5.9), au(0.76, -2.4, -6.8), au(0.75, 1.6, -6.4)], 1.1, d1, "Hardware", 0.35)
    for t in (0.24, 0.52, 0.76):
        for x, y in ((6.8, 0), (-3.0, -5.8), (2.5, min(reach(t) - 0.4, 5.6))):
            pipe(p, "Hardware", [au(t, 0, 0), au(t, x, y)], 0.55, 6)
    # two pistons: one in the open strip on the front, one in the open strip on the back
    for a, c, r in ((au(0.19, -5.0, 4.4), au(0.66, -4.8, 0.6), 1.25), (au(0.2, 5.0, -5.0), au(0.84, 4.8, -4.4), 1.25)):
        p.piston(a, c, r)
        wire(p, a.lerp(c, 0.1), a.lerp(c, 0.26), r + 0.3, 4, 0.15)
        for o in (a, c):
            cylx(p, "Detail", o, o.x - 1.2, o.x + 1.2, 1.0, 12, 0.2)
            pipe(p, "Hardware", [o, au((o - S).dot(d1) / AL, 0, 0)], 0.8, 8)
    braid(p, [au(0.18, -5.6, -1.5), au(0.45, -5.2, 0), au(0.72, -4.2, -1.2), E + V((-2.4, -0.6, 2.0))], 0.55)
    braid(p, [au(0.18, -3.0, 3.0), au(0.45, -2.6, 2.6), au(0.75, -2.2, 1.2), E + V((-1.0, 0, 2.6))], 0.42)
    # fork at the elbow
    for s in (1, -1):
        pipe(p, "Red", [E.lerp(S, 0.3) + XV * s * 1.4, E.lerp(S, 0.14) + XV * s * 4.9, E + XV * s * 4.9], 1.0, 8)
        cylx(p, "Primary" if s > 0 else "Secondary", E, *sorted((s * 4.3, s * 5.9)), 3.0, 24)
        cylx(p, "Accent" if s > 0 else "Red", E, *sorted((s * 5.8, s * 6.6)), 1.5, 12)
        bolts_x(p, E, s * 5.9, 2.25, 6, 0.32, skip=(2,) if s > 0 else (5,), s=s)

    cylx(p, "Primary", E, 6.4, 7.5, 3.7, 24)
    cylx(p, "Accent", E, 7.3, 8.2, 2.0, 16, 0.2)
    cylx(p, "Hardware", E, 8.0, 8.8, 0.9, 10, 0.15)
    bolts_x(p, E, 7.5, 2.85, 7, 0.34, skip=(4,))

    # ---------------- fore: widening toward the wrist
    q = fo
    d = (T - E).normalized()
    F_ = V((0, -d.z, d.y))
    LEN = (T - E).length
    at = lambda t, x, y: E + d * LEN * t + XV * x + F_ * y
    hx = lambda t: 3.4 + 4.2 * t
    hy = lambda t: 3.0 + 4.4 * t
    cylx(q, "Hardware", E, -4.1, 4.1, 3.0)
    for x in (-2.6, -0.5, 1.8):
        cylx(q, "Detail", E, x, x + 0.8, 3.3, 24, 0.2)
    pipe(q, "Hardware", [E, at(0.4, 0, 0), at(0.97, 0, 0)], lambda t: 2.4 + 2.6 * t, 14)
    for t in (0.3, 0.5, 0.68, 0.84):
        spun(q, "Red" if t in (0.5, 0.84) else "Detail", at(t, 0, 0), at(t + 0.035, 0, 0), ring(2.6 + 2.2 * t, 3.6 + 2.8 * t, LEN * 0.035, 0.15), 24)

    def sidep(s, t0, t1, a=-1, c=1, out=0):
        def P(u, v):
            t = t0 + (t1 - t0) * v
            y = (a + (c - a) * u) * hy(t) * 0.9
            return tuple(at(t, s * (hx(t) + out - 0.5 * (y / hy(t)) ** 2), y))

        return P

    def frontp(s, t0, t1, a=-1, c=1, out=0):
        def P(u, v):
            t = t0 + (t1 - t0) * v
            x = (a + (c - a) * u) * hx(t) * 0.86
            return tuple(at(t, x, s * (hy(t) + out - 0.4 * (x / hx(t)) ** 2)))

        return P

    torn(q, "Primary", sidep(1, 0.3, 0.93), 11, 17, 0.5, holes=[(0.68, 0.34, 0.11), (0.25, 0.8, 0.06)], jag=0.3, seed=51)
    torn(q, "Secondary", sidep(-1, 0.26, 0.96), 10, 15, 0.45, holes=[(0.4, 0.6, 0.12)], jag=0.4, seed=52)
    torn(q, "Accent", sidep(1, 0.52, 0.74, -0.85, 0.2, 0.5), 8, 6, 0.3, jag=0.3, seed=53)
    torn(q, "Secondary", sidep(1, 0.2, 0.38, -0.5, 0.9, 0.45), 8, 5, 0.3, jag=0.5, seed=54)
    torn(q, "Primary", sidep(-1, 0.62, 0.9, -0.2, 0.95, 0.5), 7, 7, 0.3, jag=0.4, seed=55)
    torn(q, "Secondary", frontp(1, 0.37, 0.66), 11, 8, 0.45, jag=0.4, seed=56)
    torn(q, "Primary", frontp(1, 0.63, 0.95, out=0.45), 12, 9, 0.45, holes=[(0.72, 0.55, 0.1)], jag=0.35, seed=57)
    torn(q, "Accent", frontp(1, 0.46, 0.6, -0.7, 0.35, 0.5), 8, 4, 0.3, jag=0.3, seed=58)
    # back: top plate only, the lower one is gone and the insides show
    torn(q, "Accent", frontp(-1, 0.2, 0.52, out=-0.9), 11, 9, 0.45, holes=[(0.3, 0.4, 0.1)], jag=0.45, seed=59)
    torn(q, "Primary", frontp(-1, 0.5, 0.96, 0.45, 1.05), 4, 10, 0.4, jag=0.6, seed=60)
    for k, x in enumerate((-4.6, -1.6, 1.4)):
        braid(q, [at(0.46, x * 0.7, -3.6), at(0.66, x + 0.8 * math.sin(k * 2), -6.4 - k * 0.2), at(0.82, x * 1.2, -5.8), at(0.97, x, -5.4)], 0.5 - 0.06 * k)
    spring(q, at(0.56, 3.0, -5.4), at(0.94, 3.4, -7.0), 1.0, 8, 0.24, "Accent")
    spun(q, "Secondary", at(0.64, -5.0, -4.4), at(0.64, 0.2, -4.4), [(0, 1.3), (0.1, 1.85), (0.9, 1.85), (1, 1.3)], 20)
    for x in (-4.0, -2.4, -0.8):
        spun(q, "Hardware", at(0.64, x, -4.4), at(0.64, x + 0.5, -4.4), [(0, 1.9), (0.3, 2.15), (0.7, 2.15), (1, 1.9)], 20)
    # a cog in the hole
    c = at(0.83, -1.2, -4.9)
    spun(q, "Detail", c, c - F_ * 0.9, [(0, 2.0), (0.8, 2.0), (1, 1.7)], 24)
    spun(q, "Red", c - F_ * 0.8, c - F_ * 1.4, [(0, 0.8), (1, 0.6)], 10)
    for i in range(12):
        a = TAU * i / 12
        e = XV * math.cos(a) + d * math.sin(a)
        q.bent("Detail", [c + e * 1.8 - F_ * 0.45, c + e * 2.55 - F_ * 0.45], [0.75, 0.45], 0.8, e.cross(F_))
    # rivets, welds, patches, rust on the big plates
    for s in (1, -1):
        for t in (0.33, 0.48, 0.63, 0.78, 0.9):
            for y in (-0.75, 0.75):
                if (s, t, y) in ((1, 0.63, 0.75), (-1, 0.33, -0.75), (1, 0.9, -0.75)):
                    continue
                o = at(t, s * (hx(t) + 0.05), y * hy(t))
                spun(q, "Detail", o - XV * s * 0.2, o + XV * s * 0.42, [(0, 0.4), (0.65, 0.4), (1, 0.25)], 6)
        weld(q, [at(t, s * (hx(t) + 0.1), hy(t) * 0.9 + 0.1 * math.sin(t * 40)) for t in (0.34, 0.5, 0.66, 0.8, 0.91)], 0.24)
    for k, (s, t, y) in enumerate(((1, 0.42, 0.35), (1, 0.86, -0.4), (1, 0.6, 0.5), (-1, 0.42, 0), (-1, 0.84, -0.5))):
        rust(q, sidep(s, t - 0.09, t + 0.09, y - 0.42, y + 0.42), 0.5, 0.5, 0.42, 0.42, 60 + k, lift=0.34)
    for k, (s, t, x) in enumerate(((1, 0.46, 0.4), (1, 0.84, -0.45), (-1, 0.3, 0.4), (1, 0.72, 0.1))):
        rust(q, frontp(s, t - 0.08, t + 0.08, x - 0.35, x + 0.35, 0.45 if t > 0.6 else 0), 0.5, 0.5, 0.42, 0.42, 70 + k, lift=0.34)
    # bent corner irons hold the sheets
    for sx, sy, ch, t0 in ((1, 1, "Hardware", 0.36), (-1, 1, "Hardware", 0.36), (1, -1, "Red", 0.24), (-1, -1, "Hardware", 0.24)):
        strap(q, [at(t, sx * (hx(t) - 0.2), sy * (hy(t) - 0.1) + (0.35 * sy if t == 0.66 else 0)) for t in (t0, 0.5, 0.66, 0.82, 0.95)], 1.25, F_, ch, 0.45)
    # a band round the forearm, broken and tied with wire
    for s in (1, -1):
        strap(q, [at(0.74, s * (hx(0.74) + 0.7), y * hy(0.74)) for y in (-1.05, -0.4, 0.4, 1.05)], 1.3, d, "Hardware", 0.4)
    strap(q, [at(0.74, x * hx(0.74), hy(0.74) + 1.0) for x in (-1.0, -0.3, 0.35, 1.0)], 1.3, d, "Hardware", 0.4)
    wire(q, at(0.6, hx(0.6) - 0.2, -hy(0.6)), at(0.72, hx(0.72) - 0.2, -hy(0.72)), 0.9, 7, 0.17)
    # piston along the front, inside the forearm only
    q.piston(at(0.4, -2.6, hy(0.4) + 0.9), at(0.9, -3.4, hy(0.9) + 1.3), 0.85)
    for t, x in ((0.4, -2.6), (0.9, -3.4)):
        pipe(q, "Hardware", [at(t, x, hy(t) - 0.4), at(t, x, hy(t) + 1.2)], 0.65, 8)
    torn(q, "Accent", frontp(1, 0.87, 0.99, -0.75, 0.55, 0.95), 8, 4, 0.34, jag=0.3, seed=62)
    for x in (-0.55, 0.35):
        q.bolt(face(at(0.93, x * hx(0.93), hy(0.93) + 1.05), XV, -d, F_), 0, 0, 0.1, 0.34, "Detail")
    # wrist collar
    spun(q, "Hardware", at(0.93, 0, 0), at(0.995, 0, 0), [(0, 5.2), (0.3, 5.9), (0.8, 5.9), (1, 5.0)], 32)
    for i in range(12):
        if i == 7:
            continue
        a = TAU * i / 12
        e = XV * math.cos(a) + F_ * math.sin(a)
        o = at(0.962, 0, 0) + e * 5.8
        spun(q, "Detail", o, o + e * 0.55, [(0, 0.45), (0.7, 0.45), (1, 0.28)], 6)

    # ---------------- hand
    h = ha
    cylx(h, "Hardware", T, -6.6, 6.6, 3.2)
    for s in (1, -1):
        cylx(h, "Accent" if s > 0 else "Red", T, *sorted((s * 6.4, s * 7.4)), 2.2, 20)
        bolts_x(h, T, s * 7.4, 1.5, 5, 0.3, s=s)

    def block(q, ch, x0, x1, yz, c=0.7):
        out = [(y, z) for y, z in yz]
        cy = sum(y for y, z in out) / len(out)
        cz = sum(z for y, z in out) / len(out)
        ring_ = lambda x, k: [(x, cy + (y - cy) * k, cz + (z - cz) * k) for y, z in out]
        q.loft(ch, F, [ring_(x0, 0.84), ring_(x0 + c, 1), ring_(x1 - c, 1), ring_(x1, 0.84)])

    block(h, "Hardware", -9.4, 11.1, [(-4.4, -20.2), (1.5, -19.0), (6.2, -21.0), (6.8, -26.5), (3.5, -29.8), (-2.5, -29.6), (-5.6, -26.0)])
    # back of the hand (front face): two sheets that do not match, a welded patch
    f = plate(h, "Primary", (-2.8, 7.35, -23.2), XV, (0, -0.06, 1), (0, 1, 0), 12.8, 6.4, 81, 13, 8, holes=[(0.3, 0.42, 0.08)])
    studs(h, f, 12.8, 6.4, 0.22, miss=(2,), size=0.36)
    blot(h, f, 2.4, 1.0, 1.8, 1.2, 82)
    f = plate(h, "Secondary", (7.6, 7.6, -23.4), (1, 0, 0.1), (-0.1, 0, 1), (0, 1, 0), 7.6, 6.4, 83, 9, 8, holes=[(0.7, 0.72, 0.1)])
    studs(h, f, 7.2, 6.4, 0.22, miss=(0,), size=0.36)
    seam(h, f, [(-3.3, -2.8), (-3.5, -0.6), (-3.2, 1.4), (-3.4, 2.8)], 0.3, 0.26)
    blot(h, f, 0.8, -1.2, 1.4, 1.1, 84)
    # top of the hand
    f = plate(h, "Accent", (5.2, 1.0, -18.6), XV, (0, 1, -0.15), (0, 0, 1), 9.8, 6.8, 85, 9, 8)
    studs(h, f, 9.8, 6.8, 0.22, miss=(3,))
    f = plate(h, "Secondary", (-4.8, 0.4, -18.9), (1, 0.15, 0), (-0.15, 1, -0.1), (0, 0, 1), 8.2, 7.2, 86, 8, 8, holes=[(0.4, 0.5, 0.14)])
    studs(h, f, 8.2, 7.2, 0.22, miss=(1,))
    strap(h, [(0.8, -5.6, -22.0), (0.9, -3.0, -18.2), (1.0, 2.0, -17.9), (0.9, 6.6, -19.4), (0.8, 8.0, -22.0)], 1.5, XV, "Hardware", 0.4)
    for x, ch, sd in ((6.6, "Primary", 95), (-5.4, "Accent", 96)):
        f = plate(h, ch, (x, 5.6, -20.0), XV, (0, -0.75, 0.66), (0, 0.66, 0.75), 5.6, 3.6, sd, 6, 5)
        studs(h, f, 5.6, 3.6, 0.22, miss=(sd % 4,))
    # outer side plate and inner side
    f = plate(h, "Accent", (11.42, 0.6, -23.8), (0, 1, 0.1), (0, -0.1, 1), XV, 9.8, 7.8, 87, 11, 9, holes=[(0.25, 0.3, 0.09)])
    studs(h, f, 9.8, 7.8, 0.22, miss=(2,), size=0.38)
    blot(h, f, 2.0, -1.4, 1.8, 1.4, 88)
    pf = plate(h, "Primary", (11.75, 2.2, -22.8), (0, 1, -0.25), (0, 0.25, 1), XV, 4.4, 3.6, 89, 5, 4, th=0.26)
    studs(h, pf, 4.4, 3.6, 0.18)
    seam(h, pf, [(-2.1, -1.5), (-2.2, 1.4)], 0.18)
    seam(h, pf, [(-1.4, 1.8), (1.6, 1.7)], 0.18)
    f = plate(h, "Primary", (-9.5, 0.2, -23.6), (0, 1, 0), (0, 0, 1), (-1, 0, 0), 8.6, 7.4, 90, 9, 8)
    studs(h, f, 8.6, 7.4)
    # palm side (back): patched sheets over the whole width, one cable in the gap
    for k, (x, y, z, ru, rz, ch, up_, wide, hh) in enumerate(
        (
            (-4.0, -5.9, -23.4, (1, 0, -0.07), (0.07, -0.2, 1), "Secondary", None, 10.6, 6.4),
            (6.3, -6.1, -23.0, (1, 0, 0.08), (-0.08, -0.2, 1), "Primary", None, 10.4, 6.0),
            (4.6, -4.0, -27.9, (1, 0, -0.04), (0, 0.66, 0.75), "Accent", (0, -0.75, 0.66), 12.6, 4.6),
            (-5.6, -4.2, -27.7, (1, 0, 0.1), (-0.07, 0.66, 0.75), "Primary", (0, -0.75, 0.66), 7.6, 4.4),
            (1.4, -2.6, -19.5, (1, 0.06, 0), (0, 0.98, 0.2), "Primary", (0, -0.2, 0.98), 13.0, 4.6),
        )
    ):
        f = plate(h, ch, (x, y, z), ru, rz, up_ or (0, -1, 0), wide, hh, 300 + k, 9, 6, holes=[(0.68, 0.5, 0.1)] if k == 1 else ())
        studs(h, f, wide, hh, 0.22, miss=(k % 4,), size=0.36)
        blot(h, f, (-1) ** k * wide * 0.18, -0.4, 1.5, 1.1, 310 + k)
        seam(h, f, [(-wide * 0.46, -hh * 0.35), (-wide * 0.47, 0), (-wide * 0.45, hh * 0.35)], 0.26, 0.22)
    for k, (x, z, ch, wide, hh) in enumerate(((-5.4, -22.4, "Accent", 4.6, 3.6), (7.6, -24.2, "Secondary", 4.2, 3.4), (1.0, -25.4, "Accent", 3.6, 3.2))):
        f = plate(
            h, ch, (x, -6.55 - (0.2 if k == 2 else 0), z), (1, 0, (-1) ** k * 0.2), (-((-1) ** k) * 0.2, -0.2, 1), (0, -1, 0), wide, hh, 320 + k, 5, 4, th=0.3
        )
        studs(h, f, wide, hh, 0.2, miss=(k,))
        seam(h, f, [(-wide * 0.45, hh * 0.48), (0, hh * 0.5), (wide * 0.42, hh * 0.47)], 0.22, 0.2)
    strap(h, [(-9.3, -4.6, -25.6), (-6.0, -6.9, -26.0), (0, -7.1, -26.2), (6.0, -7.0, -25.9), (11.3, -4.8, -25.4)], 1.1, V((0, 0, 1)), "Hardware", 0.35)
    braid(h, [(1.6, -3.6, -19.4), (2.0, -7.4, -22.4), (1.4, -7.6, -27.0), (1.2, -3.6, -29.6)], 0.42)
    # knuckle axle
    cylx(h, "Detail", V((0, 5.0, -26.2)), -9.8, 11.75, 1.15, 16, 0.2)

    def seg(q, ch, a, c, w, hh, k=0.86):
        a, c = V(a), V(c)
        L = (c - a).length
        m = along(a, c, (1, 0, 0))
        rg = lambda z, s: [(x * s, y * s, z) for x, y in box(-hh / 2, -w / 2, hh / 2, w / 2, 0.85)]
        q.loft(ch, m, [rg(0, 0.72), rg(0.35, 1), rg(L * 0.55, 1.02), rg(L - 0.35, k + 0.06), rg(L, k * 0.7)])

    PALM = V((0, 3.0, -29.0))

    def finger(i, x, K, w, cols):
        pts = [V((x, y, z)) for y, z in K]
        for j in range(len(pts) - 1):
            a, c = pts[j], pts[j + 1]
            u = (c - a).normalized()
            hh = 4.8 - 0.5 * j
            wj = w - 0.25 * j
            a2, c2 = a + u * 0.75, c - u * 0.65
            seg(h, cols[j], a2, c2, wj, hh)
            mid = a2.lerp(c2, 0.5)
            n = XV.cross(u).normalized()
            if n.dot(mid - PALM) < 0:
                n = -n
            L = (c2 - a2).length
            f = plate(
                h,
                "Hardware" if cols[j] == "Detail" else cols[(j + 1) % 3],
                mid + n * (hh / 2 + 0.12),
                XV,
                u,
                n,
                wj * 0.7,
                L * 0.62,
                100 + i * 7 + j,
                5,
                6,
                jag=0.4,
                th=0.26,
            )
            for sx, sy in ((-0.25, -0.3), (0.25, 0.3)) if (i + j) % 3 else ((-0.25, 0.3),):
                h.bolt(f, sx * wj * 0.7, sy * L * 0.62, 0.16, 0.25, "Detail")
            seam(h, f, [(-wj * 0.33, -L * 0.3), (0, -L * 0.34), (wj * 0.33, -L * 0.29)], 0.12, 0.19)
            blot(h, f, (-1) ** (i + j) * 0.6, L * 0.08, 0.8, 0.9, 120 + i * 5 + j, 0.16)
        for j in range(len(pts)):
            c = pts[j]
            if j == len(pts) - 1:
                break
            r = 1.55 - 0.18 * j
            cylx(h, "Detail" if j else "Hardware", c, x - w / 2 + 0.15, x + w / 2 - 0.15, r, 18, 0.25)
            for s in (1, -1):
                cylx(h, "Detail", c, *sorted((x + s * (w / 2 - 0.2), x + s * (w / 2 + 0.12))), r * 0.5, 8, 0.08)

    def tip(x, K, w):
        y, z = K[-1]
        cylx(h, "Hardware", V((0, y - 0.2, z)), x - w * 0.42, x + w * 0.42, 1.25, 12, 0.2)
        for s in (-1, 1):
            spun(h, "Detail", (x + s * w * 0.2, y - 1.1, z), (x + s * w * 0.2, y - 1.9, z), [(0, 0.42), (0.6, 0.42), (1, 0.22)], 6)

    KN = [(5.2, -24.6), (11.8, -27.6), (11.0, -34.8), (4.2, -35.6)]

    def K(dy, dz):
        return [(y + (dy if j else 0), z + (dz if j in (1, 2) else 0)) for j, (y, z) in enumerate(KN)]

    finger(0, -7.0, K(-0.2, 0.1), 4.7, ["Secondary", "Primary", "Accent"])
    finger(1, -1.55, K(0.7, 0), 4.75, ["Primary", "Detail", "Secondary"])
    finger(2, 3.95, K(0.4, -0.1), 4.8, ["Primary", "Accent", "Red"])
    finger(3, 9.45, K(-0.5, 0.3), 4.7, ["Secondary", "Primary", "Detail"])
    for x, dy, dz, w in ((-7.0, -0.2, 0.1, 4.7), (-1.55, 0.7, 0, 4.75), (3.95, 0.4, -0.1, 4.8), (9.45, -0.5, 0.3, 4.7)):
        tip(x, K(dy, dz), w)
    # thick knuckle guards, each a different scrap
    for i, (x, ch) in enumerate(((-7.0, "Accent"), (-1.55, "Secondary"), (3.95, "Primary"), (9.45, "Accent"))):
        f = plate(
            h, ch, (x, 11.9 + (i % 2) * 0.4 - (0.6 if i == 3 else 0), -27.0), XV, (0, -0.75, 0.66), (0, 0.66, 0.75), 4.8, 4.6, 130 + i, 6, 5, jag=0.35, th=0.55
        )
        for sx in (-1.0, 1.0):
            if (i, sx) != (2, 1.0):
                o = f @ V((sx, 0.2, 0.2))
                n = f.to_3x3() @ V((0, 0, 1))
                spun(h, "Detail", o, o + n * 1.0, [(0, 0.52), (0.5, 0.52), (1, 0.24)], 6)
    wire(h, (-1.55, 6.6, -25.4), (-1.55, 9.0, -26.6), 2.9, 5, 0.18)
    wire(h, (9.45, 10.8, -29.8), (9.45, 10.5, -32.4), 2.65, 6, 0.18)
    # thumb on the mech side
    tp = [V(a) for a in ((-9.2, -1.0, -22.5), (-10.2, 6.6, -27.2), (-10.1, 9.6, -33.0), (-9.0, 7.4, -36.4))]
    for j in range(3):
        a, c = tp[j], tp[j + 1]
        u = (c - a).normalized()
        seg(h, ["Primary", "Accent", "Secondary"][j], a + u * 0.6, c - u * (0.55 if j < 2 else 0), 3.8 - 0.3 * j, 4.4 - 0.4 * j)
        cylx(h, "Hardware", a, a.x - 1.8, a.x + 1.8, 1.8 - 0.2 * j, 18, 0.25)
        mid = a.lerp(c, 0.5)
        n = V((-1, 0, 0))
        n = (n - u * n.dot(u)).normalized()
        L = (c - a).length
        f = plate(h, ["Secondary", "Primary", "Accent"][j], mid + n * (2.1 - 0.2 * j), u, n.cross(u), n, L * 0.55, 2.5, 140 + j, 6, 4, th=0.24)
        h.bolt(f, 0.8, 0, 0.16, 0.26, "Detail")
        seam(h, f, [(-L * 0.27, -1.1), (-L * 0.28, 1.1)], 0.12, 0.18)

    for q_, sd in ((up, 1), (fo, 2), (ha, 3)):
        chips(q_, 9, sd, "Primary", 0.9)
        chips(q_, 6, sd + 4, "Secondary", 0.9)
        chips(q_, 3, sd + 8, "Accent", 0.8)
    junk_look(b)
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
