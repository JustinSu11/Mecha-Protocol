"""Tier 4 Riot punching arm: police riot vehicle. Hinged shield plates, mesh cages over pistons, tube ram bars, black and yellow edges.

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_riot import LOOK, V3, cage, clampblock, edge, hinge, rambar, shield

GRADE = "Riot"
PAINTS = {"Primary": "#1d2127", "Secondary": "#e4e7ea", "Accent": "#e6b41c", "Hardware": "#34383f", "Detail": "#a4abb4", "Red": "#ffffff"}
MESHES = {
    "Primary.Upper": [("upper", ("Hardware", "Accent", "Primary"))],
    "Hardware.Upper": [("upper", ("Detail", "Secondary", "Red"))],
    "Primary.Fore": [("fore", ("Accent", "Primary", "Secondary", "Red"))],
    "Accent.Fore": [("fore", ("Detail",))],
    "Hardware.Fore": [("fore", ("Hardware",))],
    "Primary.Hand": [("hand", ("Hardware", "Primary"))],
    "Hardware.Hand": [("hand", ("Detail", "Secondary", "Accent"))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.123, 14.604, 37.663)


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
    b = Remake("RiotFist", (24, 30, 76), PAINTS, MESHES)
    S, E, W = V3(0, -3, 28), V3(0, -8.44, 7.72), V3(0, 0.35, -17.81)
    up, fo, ha = b.node("upper", soft=0), b.node("fore"), b.node("hand")
    XA, YA = V3(1, 0, 0), V3(0, 1, 0)

    def hexrow(q, f, a, b, n, z=0.0, r=0.24):
        """A row of light hex bolt heads."""
        for i in range(n):
            k = i / max(1, n - 1)
            x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
            spun(q, "Detail", f @ V3(x, y, z - 0.05), f @ V3(x, y, z + r * 1.2), [(0, r * 1.15), (0.65, r * 1.1), (1, r * 0.7)], 6)

    def drum(q, ch, c, x0, x1, r, sides=18):
        spun(q, ch, c + XA * x0, c + XA * x1, [(0, r * 0.75), (0.08, r), (0.92, r), (1, r * 0.75)], sides)

    def boltring(q, at, u, v, r, n, size=0.26):
        for i in range(n):
            o = V3(*at) + V3(*u) * math.cos(TAU * i / n) * r + V3(*v) * math.sin(TAU * i / n) * r
            out = V3(*u).cross(V3(*v)) * (1 if at.x > 0 else -1)
            spun(q, "Detail", o - out * 0.1, o + out * size, [(0, size * 1.1), (0.6, size * 1.1), (1, size * 0.7)], 6)

    def cap(q, c, x, s, r):
        """A bolted end cap on a joint, facing s along x."""
        spun(q, "Secondary", c + XA * x, c + XA * (x + s * 0.5), [(0, r), (0.6, r), (1, r * 0.88)], 28)
        spun(q, "Accent", c + XA * (x + s * 0.45), c + XA * (x + s * 0.8), [(0, r * 0.6), (0.7, r * 0.6), (1, r * 0.5)], 24)
        spun(q, "Hardware", c + XA * (x + s * 0.75), c + XA * (x + s * 1.15), [(0, r * 0.3), (0.7, r * 0.3), (1, r * 0.2)], 6)
        boltring(q, c + XA * (x + s * 0.52), (0, 1, 0), (0, 0, 1), r * 0.8, 5, 0.34)

    def plate(q, f, w0, w1, h, ch="Secondary", inner="Primary", t=0.8, warn=True, rows=4):
        """A trapezoid riot shield: w0 wide at its foot, w1 at its head, cut corners, raised band, bolt rows, warning edge."""
        a, c, k = w0 / 2, w1 / 2, h / 2
        m = min(w0, w1) * 0.14
        o = [(-a + m, -k), (a - m, -k), (a, -k + m), (c, k - m), (c - m, k), (-c + m, k), (-c, k - m), (-a, -k + m)]
        q.slab("Hardware", f @ Matrix.Translation((0, 0, -0.25)), [(x * 1.07, y * 1.035) for x, y in o], 0.4, 0.1)
        q.slab(ch, f, o, t, 0.18)
        mid = (a + c) / 2
        q.slab(inner, f @ Matrix.Translation((0, h * 0.1, t - 0.04)), box(-mid * 0.62, -h * 0.2, mid * 0.62, h * 0.2, mid * 0.14), 0.22, 0.07)
        for s in (-1, 1):
            hexrow(q, f, (s * (a - 0.65), -k + m + 0.5), (s * (c - 0.65), k - m - 0.2), max(2, rows - 2), t, 0.34)
        hexrow(q, f, (-mid * 0.42, h * 0.1 - h * 0.13), (mid * 0.42, h * 0.1 - h * 0.13), 2, t + 0.18, 0.24)
        for i in range(3):
            q.slab("Hardware", f @ Matrix.Translation((0, h * 0.1 + i * 0.55 - 0.2, t + 0.12)), box(-mid * 0.4, -0.14, mid * 0.4, 0.14, 0.08), 0.16, 0.03)
        if warn:
            edge(q, f @ Matrix.Translation((0, -k + 0.75, 0)), (a - m) * 2 - 0.1, 1.1, t + 0.04)

    def seg(q, ch, a, b, w0, w1, t0, t1, u=XA):
        """An eight-sided armor bar from a to b, w across u, t thick."""
        a, b, u = Vector(a), Vector(b), Vector(u).normalized()
        d = (b - a).normalized()
        v = u.cross(d).normalized()

        def ring(c, w, t):
            x, y = w / 2, t / 2
            k = min(x, y) * 0.34
            return [c + u * i + v * j for i, j in ((-x + k, -y), (x - k, -y), (x, -y + k), (x, y - k), (x - k, y), (-x + k, y), (-x, y - k), (-x, -y + k))]

        q.loft(ch, F, [ring(a, w0 - 0.5, t0 - 0.5), ring(a + d * 0.3, w0, t0), ring(b - d * 0.3, w1, t1), ring(b, w1 - 0.5, t1 - 0.5)], True)

    # ================= upper arm: shoulder drum, pauldron, slim arm, two pistons
    lug(up, (-12, -3, 28), (-8.4, -3, 28), 4.4)
    drum(up, "Hardware", S, -8.6, 6.6, 4.7, 28)
    for x in (-6.4, -3.9, 4.2):
        spun(up, "Detail", S + XA * x, S + XA * (x + 0.7), [(0, 4.7), (0.2, 5.0), (0.8, 5.0), (1, 4.7)], 24)
    cap(up, S, 6.6, 1, 4.2)
    du = (E - S).normalized()
    n = XA.cross(du).normalized()
    if n.y < 0:
        n = -n
    L = (E - S).length
    U = lambda t, x, y: S + du * (L * t) + XA * x + n * y
    seg(up, "Hardware", U(0.08, 0, -0.4), U(0.9, 0, 0), 5.6, 4.4, 5.4, 4.2)
    for t in (0.2, 0.44, 0.66):
        seg(up, "Detail", U(t, 0, -0.3), U(t + 0.045, 0, -0.3), 6.6, 6.6, 6.2, 6.2)
    # two pairs of pistons, one in front and one behind, on yokes from the arm's core
    for y_, r_ in ((1.0, 1.1), (-3.4, 1.0)):
        for s in (-1, 1):
            a, c = U(0.14, s * 4.3, y_), U(0.73, s * 3.8, y_ * 0.8)
            up.piston(a, c, r_, 0.45)
            for q_ in (a, c):
                drum(up, "Hardware", q_, -1.15, 1.15, 1.25, 16)
                spun(up, "Detail", q_ + XA * s * 1.15, q_ + XA * s * 1.5, [(0, 0.7), (0.7, 0.7), (1, 0.5)], 6)
                pipe(up, "Hardware", [q_, q_ - XA * s * 3.0 - n * y_ * 0.6], 0.7, 8, 1)
            clampblock(up, a.lerp(c, 0.28), c - a, r_ * 0.9)
            spun(up, "Accent", a.lerp(c, 0.12), a.lerp(c, 0.2), [(0, r_), (0.2, r_ + 0.22), (0.8, r_ + 0.22), (1, r_)], 18)
    for s in (-1, 1):
        braid(up, [U(0.1, s * 1.8, -2.6), U(0.36, s * 2.2, -4.6), U(0.6, s * 2.2, -4.4), U(0.82, s * 1.6, -2.4)], 0.45, "Accent" if s > 0 else "Red")

    def uplate(at, across, out, w0, w1, h, ch, inner, warn, hung=True):
        """A hinged shield on the upper arm, long side down the arm, on two stays from the core."""
        fr = face(at, across, -du, out)
        plate(up, fr, w0, w1, h, ch, inner, 0.55, warn, 3)
        if hung:
            for s in (-1, 1):
                hinge(up, fr, s * w1 * 0.24, h / 2 + 0.15, 2.4, 0.48, 0.3)

    def stay(t, x, y):
        pipe(up, "Hardware", [U(t, x * 0.2, y * 0.2), U(t, x, y)], 0.6, 8, 1)
        clampblock(up, U(t, x * 0.88, y * 0.88), U(t, x, y) - U(t, 0, 0), 0.55)

    # front: white shield high up, mesh cage below it, set back so the forearm can fold up
    uplate(U(0.23, 0, 4.7), XA, n, 11.6, 12.4, 6.2, "Secondary", "Primary", True)
    u_ = U(0.39, 0, 3.7) - U(0.67, 0, 1.0)
    cage(up, face(U(0.53, 0, 2.35), XA, u_, XA.cross(u_).normalized() * (1 if XA.cross(u_).dot(n) > 0 else -1)), 11.6, u_.length, 0.8, 1.2, 0.14, 0.34)
    # outer side: white shield, then cage
    uplate(U(0.3, 6.0, -0.9), n, XA, 9.6, 10.6, 8.6, "Secondary", "Primary", True)
    cage(up, face(U(0.63, 6.0, -1.6), n, -du, XA), 7.6, 4.2, 0.8, 1.15, 0.14, 0.34)
    # inner side: black shield plate and cage
    uplate(U(0.33, -5.9, -1.0), n, -XA, 8.6, 9.4, 7.4, "Primary", "Secondary", False, False)
    cage(up, face(U(0.62, -5.9, -1.5), n, -du, -XA), 7.4, 4.2, 0.8, 1.15, 0.14, 0.34)
    # back: black shield high up, deep mesh cage over the rear pistons
    uplate(U(0.25, 0, -5.9), XA, -n, 11.4, 12.4, 7.0, "Primary", "Secondary", True)
    cage(up, face(U(0.62, 0, -5.4), XA, -du, -n), 11.6, 7.2, 1.1, 1.2, 0.14, 0.36)
    for t in (0.2, 0.42):
        for s in (-1, 1):
            stay(t, s * 5.8, -0.9)
            stay(t, s * 3.0, -5.8)
        stay(t * 0.8, 0, 4.6)
    for t in (0.58, 0.72):
        for s in (-1, 1):
            stay(t, s * 5.8, -1.6)
            stay(t, s * 4.0, -5.2)
    for s in (-1, 1):
        stay(0.56, s * 4.4, 2.1)
    for s in (-1, 1):
        for y_, x_ in ((3.6, 6.0), (-5.4, 6.0)):
            pipe(up, "Hardware", [U(0.1, s * x_, y_), U(0.5, s * x_, y_ * (1 if y_ < 0 else 0.9)), U(0.7, s * 5.2, y_ * 0.7)], 0.5, 8, 1)
    # elbow drum (axis x), the joint the forearm turns on
    drum(up, "Hardware", E, -4.6, 4.6, 3.1, 24)
    for x in (-3.2, -0.5, 2.4):
        spun(up, "Detail", E + XA * x, E + XA * (x + 0.8), [(0, 3.1), (0.2, 3.4), (0.8, 3.4), (1, 3.1)], 24)
    for s in (-1, 1):
        seg(up, "Hardware", U(0.84, s * 1.9, 0), E + XA * s * 1.9, 2.0, 2.0, 3.6, 3.6)

    # ---- pauldron: three slanted shield plates over the shoulder, hinged, with end cheeks
    def pf(c, out, upv, across):
        return face(c, across, upv, out)

    a1 = math.radians(66)
    outn = V3(math.sin(a1), 0, math.cos(a1))
    upn = V3(-math.cos(a1), 0, math.sin(a1))
    shield(up, pf(V3(8.9, -3, 32.2), outn, upn, YA), 18.0, 6.6, "Secondary", "Primary", 0.7, True, True)
    a2 = math.radians(14)
    shield(
        up,
        pf(V3(2.0, -3, 35.6), V3(math.sin(a2), 0, math.cos(a2)), V3(-math.cos(a2), 0, math.sin(a2)), YA),
        17.0,
        8.4,
        "Primary",
        "Secondary",
        0.7,
        False,
        False,
    )
    drop = V3(1, 0, 0)
    plate(up, face((10.7, -3, 26.6), YA, (0.22, 0, 1), (1, 0, -0.22)), 12.0, 15.0, 4.6, "Primary", "Accent", 0.5, False, 3)
    for y, s in ((6.4, 1), (-12.4, -1)):
        o = V3(2.8, y, 32.4)
        plate(
            up,
            face(o, (1, 0, 0), (0, 0, 1), (0, s, 0)),
            14.2,
            8.6,
            6.4,
            "Primary" if s < 0 else "Secondary",
            "Secondary" if s < 0 else "Primary",
            0.6,
            False,
            3,
        )
    rambar(up, [(-4.6, 7.6, 29.4), (-4.6, 8.0, 35.2), (3.0, 8.0, 37.1), (9.0, 7.9, 34.0), (10.8, 7.7, 29.0)], 0.48, (1,), 1)
    rambar(up, [(-4.6, -13.6, 29.4), (-4.6, -14.0, 35.2), (3.0, -14.0, 37.1), (9.0, -13.9, 34.0), (10.8, -13.7, 29.0)], 0.48, (1,), 1)
    for y in (-11, 5):
        pipe(up, "Hardware", [(0, -3, 31), (0, y, 35.4)], 0.8, 10, 1)
    # ================= forearm: widens to the wrist
    d = (W - E).normalized()
    f = XA.cross(d).normalized()
    if f.y < 0:
        f = -f
    LF = (W - E).length
    A = lambda t, x, y: E + d * (LF * t) + XA * x + f * y
    # fork at the elbow, outside the drum
    for s in (-1, 1):
        drum(fo, "Hardware", E + XA * s * 5.5, -0.75, 0.75, 3.6, 28)
        cap(fo, E, s * 6.1, s, 4.0 if s > 0 else 3.3)
        hoop_ = [(0, 4.3 if s > 0 else 3.6), (0.6, 4.3 if s > 0 else 3.6), (1, 3.9 if s > 0 else 3.3)]
        spun(fo, "Hardware", E + XA * s * 5.9, E + XA * s * 6.35, hoop_, 32)
        seg(fo, "Primary", A(0.02, s * 5.5, 0), A(0.3, s * 5.0, 0), 1.6, 2.2, 3.8, 5.2)
    seg(fo, "Hardware", A(0.17, 0, 0), A(0.3, 0, 0), 10.0, 9.0, 5.6, 6.4)
    seg(fo, "Hardware", A(0.28, 0, 0), A(0.96, 0, 0), 7.6, 11.6, 6.0, 9.4)
    for t, w, th in ((0.31, 9.4, 7.6), (0.6, 11.6, 9.4), (0.86, 13.8, 11.4)):
        seg(fo, "Detail", A(t, 0, 0), A(t + 0.035, 0, 0), w, w, th, th)
    # outer and mech side: big shields
    for s in (1, -1):
        lo, hi = A(0.84, s * 7.9, 0), A(0.24, s * 5.9, 0)
        u_ = hi - lo
        fr = face((lo + hi) / 2, f, u_, XA * s)
        plate(fo, fr, 11.6 if s > 0 else 11.0, 8.0, u_.length, "Secondary" if s > 0 else "Primary", "Primary" if s > 0 else "Secondary", 0.9, True, 5)
        for t in (0.36, 0.76):
            pipe(fo, "Hardware", [A(t, s * 3.6, 0), A(t, s * (6.0 + (t - 0.24) * 4.0), 0)], 0.8, 10, 1)
        hinge(fo, fr, 0, u_.length / 2 + 0.2, 3.6, 0.55, 0.5)
    # front: shield on the lower half, caged cylinders above it (they stay low enough to clear the elbow)
    lo, hi = A(0.87, 0, 7.2), A(0.5, 0, 5.6)
    u_ = hi - lo
    plate(fo, face((lo + hi) / 2, XA, u_, f), 11.0, 8.4, u_.length, "Secondary", "Primary", 0.7, False, 3)
    for x in (-2.6, 0, 2.6):
        a, c = A(0.28, x, 2.9), A(0.47, x, 3.8)
        spun(fo, "Detail", a, c, [(0, 0.5), (0.1, 1.0), (0.9, 1.0), (1, 0.5)], 16)
        for k in (0.2, 0.7):
            spun(fo, "Accent", a.lerp(c, k), a.lerp(c, k + 0.12), [(0, 1.0), (0.2, 1.18), (0.8, 1.18), (1, 1.0)], 16)
    u_ = A(0.29, 0, 3.6) - A(0.49, 0, 5.0)
    cage(fo, face(A(0.39, 0, 3.7), XA, u_, f), 8.6, u_.length, 0.9, 1.05, 0.12, 0.28)
    # back: two long pistons and a drum tank under a mesh cage
    for x in (-3.0, 3.0):
        a, c = A(0.27, x, -4.6), A(0.84, x * 1.15, -6.6)
        fo.piston(a, c, 1.15, 0.45)
        for q_ in (a, c):
            drum(fo, "Hardware", q_, -1.2, 1.2, 1.2, 18)
            pipe(fo, "Hardware", [q_, q_ + f * 2.4], 0.7, 8, 1)
        clampblock(fo, a.lerp(c, 0.3), c - a, 1.1)
    for k in range(7):
        t = 0.38 + k * 0.062
        spun(fo, "Detail", A(t, 0, -4.8 - k * 0.25), A(t + 0.035, 0, -4.8 - k * 0.25), [(0, 1.1), (0.2, 1.5), (0.8, 1.5), (1, 1.1)], 20)
    u_ = A(0.26, 0, -6.4) - A(0.83, 0, -8.6)
    cage(fo, face(A(0.545, 0, -7.3), XA, u_, -f), 9.4, u_.length, 0.9, 1.25, 0.13, 0.34)
    for s in (-1, 1):
        braid(fo, [A(0.28, s * 4.6, 2.2), A(0.45, s * 5.4, 4.2), A(0.68, s * 6.0, 5.8), A(0.9, s * 5.2, 5.0)], 0.5, "Accent")
        braid(fo, [A(0.22, s * 1.0, -4.0), A(0.34, s * 1.0, -7.4), A(0.6, s * 0.9, -7.0), A(0.9, s * 0.8, -5.6)], 0.4, "Red")

    # wrist cuff: a wide armored collar with warning edges and a tube bumper
    def oct_(t, a, c, k):
        return [A(t, x, y) for x, y in ((-a + k, -c), (a - k, -c), (a, -c + k), (a, c - k), (a - k, c), (-a + k, c), (-a, c - k), (-a, -c + k))]

    def cuff(ch, t0, t1, a, c, k):
        fo.loft(ch, F, [oct_(t0, a - 0.35, c - 0.35, k), oct_(t0 + 0.012, a, c, k), oct_(t1 - 0.012, a, c, k), oct_(t1, a - 0.35, c - 0.35, k)], True)

    cuff("Primary", 0.84, 0.965, 8.0, 7.4, 2.8)
    cuff("Detail", 0.825, 0.845, 7.6, 7.0, 2.7)
    cuff("Detail", 0.96, 0.975, 7.6, 7.0, 2.7)
    for s in (-1, 1):
        edge(fo, face(A(0.944, s * 8.03, 0), f, -d, XA * s), 8.6, 0.9, 0.02)
        edge(fo, face(A(0.944, 0, s * 7.43), XA, -d, f * s), 10.4, 0.9, 0.02)
        for fr_, w_ in ((face(A(0.885, s * 8.0, 0), f, -d, XA * s), 8.0), (face(A(0.885, 0, s * 7.4), XA, -d, f * s), 9.6)):
            fo.slab("Secondary", fr_, box(-w_ / 2, -0.95, w_ / 2, 0.95, 0.3), 0.25, 0.07)
            hexrow(fo, fr_, (-w_ * 0.42, 0), (w_ * 0.42, 0), 4, 0.25, 0.36)
    drum(fo, "Hardware", W, -5.0, 5.0, 2.9, 24)
    for s in (-1, 1):
        cap(fo, W, s * 5.0, s, 2.4)
    # ================= the fist
    k = math.radians(10)
    D = V3(0, math.sin(k), -math.cos(k))
    Fh = V3(0, math.cos(k), math.sin(k))
    P = lambda x, y, z: W + XA * x + Fh * y + D * z
    # wrist collar and palm core
    seg(ha, "Hardware", P(0, 0, 1.6), P(0, 0.5, 4.0), 9.0, 12.0, 7.0, 9.0)
    spun(ha, "Detail", P(0, 0.2, 2.6), P(0, 0.3, 3.5), [(0, 5.4), (0.2, 5.9), (0.8, 5.9), (1, 5.4)], 36)
    seg(ha, "Primary", P(-0.6, 0.8, 3.6), P(-0.9, 2.0, 10.0), 18.0, 22.0, 10.0, 11.4)
    seg(ha, "Hardware", P(-1.1, 1.0, 9.0), P(-1.3, 1.6, 13.0), 21.0, 20.0, 9.0, 8.0)
    # back of the hand: one big shield with warning edge, facing forward
    top, bot = P(-0.9, 7.6, 3.2), P(-0.9, 9.0, 8.6)
    u_ = top - bot
    plate(ha, face((top + bot) / 2 + XA * 0.9, XA, u_, Fh), 22.2, 19.6, u_.length + 0.4, "Secondary", "Primary", 0.75, True, 2)
    # outer and mech side cheeks, rear cage over the wrist rams
    plate(ha, face(P(-10.6, 0.6, 7.2), Fh, -D, -XA), 9.0, 7.4, 6.6, "Secondary", "Primary", 0.6, True, 3)
    plate(ha, face(P(9.6, 0.2, 6.8), Fh, -D, XA), 8.0, 6.4, 6.2, "Primary", "Secondary", 0.6, False, 3)
    for x in (-6.0, -0.9, 4.2):
        ha.piston(P(x, -4.6, 3.6), P(x, -5.2, 10.0), 0.75, 0.45)
    cage(ha, face(P(-0.9, -5.4, 6.8), XA, -D, -Fh), 17.6, 6.0, 1.3, 1.25, 0.13, 0.34)
    # ---- four fingers: knuckle, three phalanges, hinge drums, each with a clear gap
    for i, x in enumerate((-9.6, -4.35, 0.9, 6.15)):
        J = [P(x, 7.0, 9.4), P(x, 8.4, 16.2), P(x, 2.0, 18.4), P(x, -4.6, 13.8)]
        for j, (p_, r) in enumerate(zip(J, (2.15, 2.0, 1.75, 1.1))):
            drum(ha, "Hardware", p_, -2.05, 2.05, r, 18)
            for s in (-1, 1):
                spun(ha, "Detail", p_ + XA * s * 2.0, p_ + XA * s * 2.28, [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.38)], 8)
        for j, (w, t) in enumerate(((4.65, 4.4), (4.55, 3.9), (4.3, 3.1))):
            a, c = J[j], J[j + 1]
            dv = (c - a).normalized()
            out = XA.cross(dv).normalized()
            mid = (a + c) / 2
            if (mid - P(x, 1.0, 10.0)).dot(out) < 0:
                out = -out
            a2, c2 = a + dv * 1.0, c - dv * 1.0
            seg(ha, "Primary", a2, c2, w - 0.5, w - 0.5, t - 0.8, t - 0.8)
            seg(ha, "Primary" if j == 1 else "Secondary", a2 + dv * 0.25 + out * (t * 0.36), c2 - dv * 0.25 + out * (t * 0.36), w, w * 0.96, t * 0.45, t * 0.42)
            fr = face(mid + out * (t * 0.585), XA, dv, out)
            ln = (c2 - a2).length
            ha.slab(("Primary", "Secondary", "Hardware")[j], fr, box(-w * 0.28, -ln * 0.2, w * 0.28, ln * 0.2, 0.3), 0.28, 0.08)
            if j == 2:
                edge(ha, face(c2 - dv * 0.1 + out * (t * 0.57), XA, dv, out), w * 0.8, 0.7, 0.08)
            if j == 0:
                for s in (-1, 1):
                    ha.bolt(fr, s * w * 0.36, 0, 0.03, 0.3, "Detail")
        # knuckle guard: a slanted yellow cap with two studs
        kn = J[0]
        nrm = (Fh * 1.0 - D * 0.15).normalized()
        fr = face(kn + nrm * 2.3 + D * 0.5, XA, -D, nrm)
        ha.slab("Hardware", fr @ Matrix.Translation((0, 0, -0.5)), box(-2.35, -1.8, 2.35, 1.8, 0.6), 0.6, 0.12)
        ha.slab("Accent", fr, box(-2.0, -1.45, 2.0, 1.45, 0.5), 0.8, 0.25)
        for s in (-1, 1):
            ha.bolt(fr, s * 0.85, 0, 0.8, 0.55, "Detail")
    # ---- thumb: on the outer side, folded down across the fingers
    T0, T1, T2, T3 = P(9.0, -2.0, 5.2), P(10.0, 3.6, 9.0), P(10.05, 6.6, 13.6), P(9.8, 4.0, 17.6)
    for p_, r in ((T0, 2.2), (T1, 1.9), (T2, 1.6)):
        drum(ha, "Hardware", p_, -1.7, 1.7, r, 24)
        spun(ha, "Detail", p_ + XA * 1.65, p_ + XA * 1.95, [(0, r * 0.55), (0.7, r * 0.55), (1, r * 0.35)], 8)
    for j, (a, c, w, t) in enumerate(((T0, T1, 3.4, 3.6), (T1, T2, 3.3, 3.2), (T2, T3, 3.0, 2.8))):
        dv = (c - a).normalized()
        seg(ha, "Primary", a + dv * 0.7, c - dv * (0.7 if j < 2 else 0), w - 0.6, w - 0.6, t - 0.7, t - 0.7)
        mid = (a + c) / 2
        ln = (c - a).length - 1.6
        seg(ha, "Secondary" if j != 1 else "Hardware", mid - dv * ln / 2 + XA * 1.0, mid + dv * ln / 2 + XA * 1.0, t * 0.95, t * 0.85, 1.4, 1.4, Fh)
        fr = face(mid + XA * 1.72, XA.cross(dv), dv, XA)
        if j == 1:
            edge(ha, fr, t * 0.7, ln * 0.45, 0.03)
        else:
            hexrow(ha, fr, (0, -ln * 0.25), (0, ln * 0.25), 2, 0, 0.35)
    seg(ha, "Hardware", P(6.0, -1.0, 4.4), T0, 3.6, 3.6, 3.6, 3.6, Fh)
    # thumb guard: a white plate and a yellow knuckle that show from the front
    a_, c_ = T1, T2
    mid = (a_ + c_) / 2 + Fh * 2.0
    fr = face(mid, XA, a_ - c_, Fh)
    ha.slab("Secondary", fr, box(-1.55, -2.1, 1.55, 2.1, 0.6), 0.5, 0.16)
    for s in (-1, 1):
        ha.bolt(fr, 0, s * 1.3, 0.5, 0.34, "Detail")
    ha.slab("Accent", face(T1 + Fh * 1.85, XA, -D, Fh), box(-1.4, -1.0, 1.4, 1.0, 0.4), 0.55, 0.18)
    # ---- ram bar across the back of the hand, round both sides
    pts = [P(-11.0, 2.0, 4.0), P(-11.2, 10.0, 5.0), P(-8.6, 11.4, 5.2), P(8.6, 11.4, 5.2), P(11.4, 10.0, 5.0), P(11.3, 4.0, 4.2)]
    rambar(ha, pts, 0.55, (2,), 1)
    for x in (-6.0, 6.0):
        pipe(ha, "Hardware", [P(x, 8.0, 5.0), P(x, 11.4, 5.2)], 0.5, 8, 1)
        clampblock(ha, P(x, 11.4, 5.2), XA, 0.55)
    for q_, s in ((up, 1), (fo, 1), (ha, 1)):
        chips(q_, 2, 4 + len(q_.mesh), "Secondary", 0.45)
    b.shine = dict(**LOOK)

    # Its edges stay sharp, because the soft ones cost more triangles than a mesh may have.
    for _name, part, _at, _turn in b.nodes:
        part.bevel = 0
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
