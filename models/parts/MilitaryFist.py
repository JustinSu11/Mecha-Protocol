"""Military punching arm: olive faceted steel over dark machinery. Mech at -x, front +y

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_military import FR, V, chevrons, eye, latch, plate, ribbed, row

GRADE = "Military"
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {
    "Primary.Upper": [("keepU", ("Hardware", "Secondary", "Primary", "Accent")), ("upper", ("Hardware", "Secondary", "Primary", "Accent"))],
    "Hardware.Upper": [("keepU", ("Detail",)), ("upper", ("Detail",))],
    "Primary.Fore": [("fore", ("Secondary", "Primary", "Accent")), ("keepF", ("Secondary", "Primary", "Accent"))],
    "Accent.Fore": [("fore", ("Detail",)), ("keepF", ("Detail",))],
    "Hardware.Fore": [("fore", ("Hardware",)), ("keepF", ("Hardware",))],
    "Primary.Hand": [("hand", ("Hardware", "Secondary", "Primary")), ("keepH", ("Hardware", "Secondary", "Primary"))],
    "Hardware.Hand": [("hand", ("Detail", "Accent")), ("keepH", ("Detail", "Accent"))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.197, 13.254, 38.015)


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
    b = Remake("MilitaryFist", (24, 30, 76), PAINTS, MESHES)
    up = b.node("upper", (0, 0, 0))
    fo = b.node("fore", (0, 0, 0))
    ha = b.node("hand", (0, 0, 0))
    S, E, T = V(0, -3, 28), V(0, -8.44, 7.72), V(0, 0.35, -17.81)
    X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

    def flush(q, f, x, y, z, r=0.17):
        """The tier's flush bolt with fewer sides: the arm carries hundreds."""
        a = f @ V(x, y, z)
        n = f.to_3x3() @ V(0, 0, 1)
        spun(q, "Detail", a - n * 0.05, a + n * 0.09, [(0, r), (1, r * 0.82)], 8)
        spun(q, "Hardware", a + n * 0.07, a + n * 0.12, [(0, r * 0.42), (1, r * 0.36)], 5)

    def cyl(q, ch, a, c, r, sides=20, ch_=0.14):
        a, c = Vector(a), Vector(c)
        spun(q, ch, a, c, [(0, r - ch_), (0.06, r), (0.94, r), (1, r - ch_)], sides)

    def disc_x(q, at, s, r, ch="Primary"):
        """A bolted cap on a joint, facing s along x."""
        at = Vector(at)
        spun(q, ch, at, at + X * s * 0.55, [(0, r), (0.5, r), (1, r * 0.84)], 28)
        spun(q, "Hardware", at + X * s * 0.5, at + X * s * 0.75, [(0, r * 0.45), (1, r * 0.4)], 20)
        spun(q, "Detail", at + X * s * 0.7, at + X * s * 0.95, [(0, r * 0.25), (1, r * 0.2)], 6)
        if r > 2.4:
            boltring(q, at + X * s * 0.57, Y, Z, r * 0.65, 6, r * 0.1)

    def oct_(c, u, v, a, bb, k):
        return [
            tuple(c + u * x + v * y)
            for x, y in ((-a + k, -bb), (a - k, -bb), (a, -bb + k), (a, bb - k), (a - k, bb), (-a + k, bb), (-a, bb - k), (-a, -bb + k))
        ]

    kU = b.node("keepU", (0, 0, 0))
    kF = b.node("keepF", (0, 0, 0))
    kH = b.node("keepH", (0, 0, 0))

    def bars05(q, f, h, z):
        """05 from eleven flat bars on a dark backing plate, its face at height z."""
        w, t = h * 0.66, h * 0.17
        x0 = -(w * 2 + h * 0.3) / 2
        q.slab("Hardware", f @ Matrix.Translation((0, 0, z - 0.02)), box(x0 - 0.25, -h / 2 - 0.25, -x0 + 0.25, h / 2 + 0.25, 0.2), 0.14, 0.02)
        for i, segs in enumerate(("abcdef", "afgcd")):
            x = x0 + i * (w + h * 0.3)
            P = dict(
                a=(t, h - t, w - t, h),
                g=(t, h / 2 - t / 2, w - t, h / 2 + t / 2),
                d=(t, 0, w - t, t),
                f=(0, h / 2, t, h),
                b=(w - t, h / 2, w, h),
                e=(0, 0, t, h / 2),
                c=(w - t, 0, w, h / 2),
            )
            for k in segs:
                x1, y1, x2, y2 = P[k]
                q.slab("Accent", f @ Matrix.Translation((x, -h / 2, z + 0.1)), [(x1, y1), (x2, y1), (x2, y2), (x1, y2)], 0.12, 0.02)

    # ================= shoulder (upper)
    cyl(up, "Hardware", S + X * -10.6, S + X * 4.5, 4.3, 24)
    cyl(up, "Secondary", S + X * -11.8, S + X * -9.4, 5.2, 8, 0.35)
    for x in (-8.0, -6.2):
        cyl(up, "Detail", S + X * x, S + X * (x + 0.6), 4.75, 24)
    cyl(up, "Primary", S + X * -4.4, S + X * -2.4, 5.0, 24, 0.3)
    disc_x(up, S + X * 4.5, 1, 4.2, "Secondary")

    def shell(y0, y1, ch, pts, c=0.4):
        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)

        def sec(y, k):
            return [(x - (x - cx) * k, y if ch == "Hardware" else -2.4 + (y + 2.4) * 1.12, z - (z - cz) * k) for x, z in pts]

        up.loft(ch, F, [sec(y0, 0.06), sec(y0 + c, 0), sec(y1 - c, 0), sec(y1, 0.06)], True)

    PA = [(-5, 34.2), (-2.6, 36.9), (6.2, 37.3), (10.4, 34.4), (11.6, 30.2), (10.1, 30.2), (9.0, 33.2), (5.6, 35.5), (-2.4, 35.2), (-4.2, 33.2)]
    for y0, y1 in ((-11.4, -4.6), (-4.1, 2.7), (3.2, 6.6)):
        shell(y0, y1, "Primary", PA)
    # dark liner and the lower rim plate, one step out
    shell(-10.6, 5.8, "Hardware", [(-3.8, 33.0), (-2.2, 35.3), (5.4, 35.6), (9.0, 33.4), (10.2, 29.4), (8.6, 29.4), (7.6, 32.4), (4.8, 33.8), (-2, 33.8)], 0.2)
    shell(-10.8, 6.0, "Secondary", [(9.9, 30.6), (11.3, 30.6), (11.9, 29.6), (11.6, 24.6), (10.6, 23.6), (9.9, 24.4)], 0.35)
    shell(-10.9, 6.1, "Accent", [(11.55, 29.3), (12.1, 29.3), (12.05, 28.4), (11.5, 28.4)], 0.15)
    for y in (-9.6, -6.3, -3.0, 0.3, 3.6):
        flush(up, FR((11.75, y, 26.3), X, Z), 0, 0, 0, 0.28)
    for y in (-6.1, 1.4):
        f = FR((10.6, y, 21.6), X, Z)
        plate(up, f, 7.2, 6.8, "Primary", 0.75, 2.0, False, False)
        ribbed(up, FR((11.35, y, 21.6), X, Z), 4.8, 4.4, "Secondary", 0.35, 3)
        for u in (-2.9, 2.9):
            for v_ in (-1.4, 1.4):
                flush(up, f, u, v_, 0.75, 0.28)
    up.slab("Hardware", FR((8.0, -2.4, 24.0), X, Z), box(-6.0, -1.6, 6.0, 1.6, 0.5), 2.0, 0.2)
    # end walls of the pauldron
    for y, s in ((-12.0, -1), (7.2, 1)):
        up.slab(
            "Secondary",
            FR((0, y, 0), (0, s, 0), Z),
            [(-s * x, z) for x, z in [(5.2, 33), (8.8, 33.6), (10.8, 29.6), (10.6, 25.2), (8.4, 26.5), (6.4, 30.5)]],
            0.6,
            0.18,
        )
        for x, z in ((7.2, 31.6), (9.2, 29.8), (9.4, 27.2)):
            flush(up, FR((x, y + s * 0.6, z), (0, s, 0), Z), 0, 0, 0, 0.25)
    for y, s_ in ((-12.6, -1), (7.8, 1)):
        ribbed(up, FR((8.3, y, 29.6), (0, s_, 0), Z), 3.6, 5.6, "Primary", 0.4, 2)
    for y in (-9.6, 6.0):
        eye(up, (8.6, y, 35.3), V(0.55, 0, 0.83), 0.6, Y)
    # pauldron dressing: ribbed cover, eyes, latches, stencils
    ribbed(up, FR((1.8, -0.7, 37.1), Z, Y), 6.2, 6.0, "Secondary", 0.45, 4)
    for y in (-8.0, 4.8):
        eye(up, (3.0, y, 37.0), Z, 0.62, X)
    face_n = V(4.2, 0, 1.2).normalized()
    for y, txt in ((-7.9, "5-M"), (-0.7, None)):
        f = FR((11.05, y, 32.3), face_n, Z)
        plate(up, f, 5.6, 3.0, "Secondary", 0.3, 0.6, False, False)
        if txt:
            bars05(kU, f, 2.15, 0.38)
        else:
            chevrons(up, f, 3, 1.7, 0.32)
    for y in (-4.35, 2.95):
        latch(up, FR((8.9, y, 36.0), V(0.6, 0, 0.8), V(0.8, 0, -0.6)), 0.8)
    for y in (-8, 4.9):
        plate(up, FR((8.4, y, 36.1), V(0.58, 0, 0.81), Y), 2.6, 3.2, "Secondary", 0.3, 0.5, True, False)
    # ================= upper arm
    du = (E - S).normalized()
    nf = X.cross(du).normalized()
    if nf.y < 0:
        nf = -nf
    L = (E - S).length
    A = lambda d, x=0.0, v=0.0: S + du * d + X * x + nf * v

    def beam(q, ch, P, rings, k=0.6):
        q.loft(ch, F, [oct_(P(d, 0, v), X, nf_cur[0], a, bb, min(k, a * 0.45, bb * 0.45)) for d, v, a, bb in rings], True)

    nf_cur = [nf]
    beam(up, "Hardware", A, [(3.0, 0, 4.4, 3.8), (6.0, 0, 5.0, 4.4), (L - 6.6, 0, 4.6, 3.8), (L - 4.0, 0, 2.6, 2.4), (L - 2.4, 0, 1.8, 1.8)], 1.6)

    def panel(n, t, rows, ch="Primary", c=0.45):
        """A faceted armor plate on one side of the upper arm: rows of (d, inner r, outer r, half width)."""

        def sec(d, ri, ro, w):
            return [
                tuple(A(d) + n * r + t * u)
                for u, r in ((-w + c, ri), (w - c, ri), (w, ri + c), (w, ro - c), (w - c * 2, ro), (-w + c * 2, ro), (-w, ro - c), (-w, ri + c))
            ]

        up.loft(ch, F, [sec(*row_) for row_ in rows], True)

    def face_up(n, d, r, u=0.0):
        return FR(A(d) + n * r + n.cross(du).normalized() * u, n, -du)

    def plated(n, d0, dm, d1, r, w, ri, cover=True):
        t = n.cross(du).normalized()
        for a_, c_ in ((d0, dm - 0.18), (dm + 0.18, d1)):
            panel(n, t, [(a_, ri, r - 0.7, w - 0.9), (a_ + 0.7, ri, r, w), (c_ - 0.7, ri, r, w), (c_, ri, r - 0.7, w - 0.9)])
            for u in (-1, 1):
                for d in (a_ + 1.2, (a_ + c_) / 2, c_ - 1.2):
                    flush(up, face_up(n, d, r, u * (w - 0.7)), 0, 0, 0, 0.24)
        for u in (-w * 0.45, w * 0.45):
            latch(up, face_up(n, dm, r - 0.05, u), 0.85)
        for a_, c_ in ((d0, dm), (dm, d1)):
            f = face_up(n, (a_ + c_) / 2, r - 0.06)
            h = c_ - a_ - 2.6
            if cover and a_ == dm:
                ribbed(up, f, w * 1.15, h, "Secondary", 0.35, 3)
            else:
                plate(up, f, w * 1.15, h, "Secondary", 0.3, 0.8, False, False)

    # front, back and both sides, with open corners for the pistons and hoses
    plated(nf, 4.6, 10.6, L - 6.2, 6.0, 4.3, 3.6)
    plated(-nf, 4.6, 11.4, L - 4.2, 5.8, 4.4, 3.4)
    plated(X, 4.4, 11.0, L - 4.6, 7.0, 3.8, 4.4)
    plated(-X, 5.4, 11.0, L - 5.0, 6.6, 3.6, 4.4, False)
    bars05(kU, face_up(X, 7.6, 7.25), 2.2, 0.05)
    for d in (3.9, L - 5.4):
        beam(up, "Secondary", A, [(d - 0.45, 0, 5.6, 4.9), (d + 0.45, 0, 5.6, 4.9)], 2.0)
    for s in (-1, 1):
        a, c = A(3.4, s * 5.7, 4.9), A(L - 3.6, s * 5.5, 4.3)
        up.piston(tuple(a), tuple(c), 1.15, 0.5)
        for p_ in (a, c):
            cyl(up, "Hardware", p_ + X * -s * 2.0, p_ + X * s * 0.8, 0.85, 12)
            disc_x(up, p_ + X * s * 0.8, s, 0.9, "Detail")
        m = a.lerp(c, 0.34)
        cyl(up, "Accent", m - du * 0.25, m + du * 0.25, 1.34, 14)
        braid(
            up, [tuple(A(3.6, s * 4.6, -4.4)), tuple(A(8, s * 5.4, -5.0)), tuple(A(L - 8, s * 5.2, -4.8)), tuple(A(L - 3.0, s * 2.6, -2.2))], 0.55, "Hardware"
        )
    # the front of the upper arm falls away toward the elbow, so the bent forearm has room
    for bm in up.mesh.values():
        for vert in bm.verts:
            co = vert.co - S
            d_ = co.dot(du)
            vf = co.dot(nf)
            if d_ > 6.0 and vf > 0:
                vert.co = vert.co - nf * min(vf, min(4.8, (d_ - 6.0) * 0.64) * min(1.0, vf / 3.0))
    # elbow clevis (upper)
    for s in (-1, 1):
        up.slab(
            "Secondary",
            FR(E + X * s * 3.25, (s, 0, 0), -du),
            [(s * u, v) for u, v in ((-2.2, -1.2), (-1.2, -2.2), (1.2, -2.2), (2.2, -1.2), (2.4, 4.6), (1.4, 5.6), (-1.4, 5.6), (-2.4, 4.6))],
            1.25,
            0.25,
        )

        # armored side cap on the pivot: octagon plate, dark olive ring layer, hub and bolts
        def octa(x, r):
            return [(E.x + x * s, E.y + r * math.cos(TAU * (i + 0.5) / 8), E.z + r * math.sin(TAU * (i + 0.5) / 8)) for i in range(8)]

        up.loft("Primary", F, [octa(3.9, 3.9), octa(4.3, 4.3), octa(5.7, 4.3), octa(6.3, 3.6)], True)
        up.loft("Secondary", F, [octa(6.2, 2.9), octa(6.8, 2.9), octa(7.0, 2.5)], True)
        disc_x(up, E + X * s * 6.9, s, 1.8, "Detail")
        for i in range(8):
            a_ = TAU * i / 8
            flush(up, FR(E + X * s * 6.3 + V(0, math.cos(a_), math.sin(a_)) * 3.15, (s, 0, 0), Z), 0, 0, 0, 0.25)
    # ================= forearm
    fu = (T - E).normalized()
    fv = X.cross(fu).normalized()
    if fv.y < 0:
        fv = -fv
    FL = (T - E).length
    B = lambda d, x=0.0, v=0.0: E + fu * d + X * x + fv * v
    cyl(fo, "Hardware", E + X * -3.15, E + X * 3.15, 2.9, 24)
    for x in (-1.9, 0, 1.9):
        cyl(fo, "Detail", E + X * (x - 0.35), E + X * (x + 0.35), 3.15, 20)

    def seg(q, ch, rows, k=0.7):
        q.loft(ch, F, [oct_(B(d, 0, v), X, fv, a, bb, min(k, a * 0.45, bb * 0.45)) for d, a, bb, v in rows], True)

    seg(fo, "Hardware", [(1.6, 2.2, 2.1, 0), (5.5, 3.2, 2.1, -1.0), (11.0, 4.9, 3.3, -1.2), (16.0, 6.4, 6.0, 0), (22.5, 8.5, 8.3, 0), (24.0, 6.6, 6.6, 0)], 1.6)

    def hw(d):
        return 3.2 + (d - 5.5) * (8.5 - 3.2) / 17.0

    def hd(d):
        return 3.1 + (d - 5.5) * (8.3 - 3.1) / 17.0

    def shellplate(face, d0, d1, ch, frac, th, lift=0.0, fn=None):
        """A faceted plate on one side of the tapered forearm. face = (x, v) direction."""
        sx, sv = face
        n = X * sx + fv * sv
        t = fv * sx - X * sv

        def sec(d, shrink):
            r = (hw(d) if sx else hd(d)) + lift
            w = (hd(d) if sx else hw(d)) * frac - shrink
            c = 0.35
            return [
                tuple(B(d) + n * (r + rr - shrink * 0.4) + t * u)
                for u, rr in ((-w + c, -0.1), (w - c, -0.1), (w, c), (w, th - c), (w - c * 1.6, th), (-w + c * 1.6, th), (-w, th - c), (-w, c))
            ]

        fo.loft(ch, F, [sec(d0, 0.3), sec(d0 + 0.35, 0), sec(d1 - 0.35, 0), sec(d1, 0.3)], True)

    def on(face, d, u=0.0, lift=0.0):
        sx, sv = face
        k = (hw(d + 1) - hw(d)) if sx else (hd(d + 1) - hd(d))
        n0 = X * sx + fv * sv
        n = (n0 - fu * k).normalized()
        t = fv * sx - X * sv
        return FR(B(d) + n0 * ((hw(d) if sx else hd(d)) + lift) + t * u, n, -fu)

    for face in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ch = "Primary"
        shellplate(face, 11.0 if face == (0, 1) else 7.0, 12.8, ch, 0.72, 0.8)
        shellplate(face, 13.4, 22.6, ch, 0.76, 1.05)
        w = lambda d: (hd(d) if face[0] else hw(d)) * 0.76
        for d in (14.8, 17.8, 20.8):
            for s in (-1, 1):
                flush(fo, on(face, d, s * (w(d) - 0.6), 1.05), 0, 0, 0, 0.27)
        for d in (11.8,) if face == (0, 1) else (9.8,):
            for s in (-1, 1):
                flush(fo, on(face, d, s * ((hd(d) if face[0] else hw(d)) * 0.72 - 0.55), 0.8), 0, 0, 0, 0.22)
        if face[0]:
            for u in (-1.2, 1.2):
                latch(fo, on(face, 13.1, u, 0.85), 0.95)
    # raised covers
    f = on((1, 0), 18.0, 0, 1.0)
    plate(fo, f, 6.6, 7.4, "Secondary", 0.45, 1.0, False, False)
    bars05(kF, f, 3.1, 0.55)
    for s in (-1, 1):
        row(fo, f, (s * 2.8, -3.0), (s * 2.8, 3.0), 0.45, 4, 0.22)
    ribbed(fo, on((0, 1), 18.0, 0, 1.0), 8.4, 7.4, "Secondary", 0.55, 3)
    ribbed(fo, on((0, -1), 18.0, 0, 1.0), 8.4, 7.4, "Secondary", 0.55, 3)
    f = on((-1, 0), 18.0, 0, 1.0)
    ribbed(fo, f, 5.4, 6.6, "Secondary", 0.45, 3)
    # cooling fins on the upper forearm plates
    for face in ((1, 0), (0, -1)):
        for d in (8.6, 9.6, 10.6):
            fo.slab("Detail", on(face, d, 0, 0.75), box(-1.7, -0.22, 1.7, 0.22, 0.1), 0.5, 0.08)
    # corner tubes and pistons in the dark gaps
    for sx in (-1, 1):
        for sv in (-1, 1):
            a = B(9.5, sx * (hw(9.5) + 0.2), sv * (hd(9.5) - 0.5))
            c = B(22.6, sx * (hw(22.6) - 0.35), sv * (hd(22.6) - 0.35))
            if sv < 0:
                fo.piston(tuple(a), tuple(c), 0.8, 0.5)
            else:
                braid(fo, [tuple(B(9.0, sx * 4.6, 1.0)), tuple(a.lerp(c, 0.2)), tuple(a.lerp(c, 0.65)), tuple(c)], 0.55, "Hardware")
            for p_ in (a, c):
                spun(fo, "Secondary", p_ - fu * 0.7, p_ + fu * 0.7, [(0, 0.9), (0.2, 1.15), (0.8, 1.15), (1, 0.9)], 16)
    # elbow-end armor of the forearm: sides and back only, so the front folds freely
    for n, r in ((X, 4.0), (-X, 4.0), (-fv, 3.7)):
        t = n.cross(fu).normalized()

        def sec(d, ro, w):
            return [
                tuple(B(d) + n * rr + t * u)
                for u, rr in ((-w + 0.3, 2.0), (w - 0.3, 2.0), (w, 2.4), (w, ro - 0.4), (w - 0.7, ro), (-w + 0.7, ro), (-w, ro - 0.4), (-w, 2.4))
            ]

        fo.loft("Primary", F, [sec(3.4, r - 0.7, 1.9), sec(4.1, r, 2.4), sec(6.3, r + 0.3, 2.7), sec(6.8, r - 0.3, 2.3)], True)
        for u in (-1.6, 1.6):
            flush(fo, FR(B(5.2) + n * (r + 0.12) + t * u, n, -fu), 0, 0, 0, 0.24)

    # wrist end collar (fore)
    def ring(q, ch, d0, d1, r, sides=32, c=0.3):
        spun(q, ch, B(d0), B(d1), [(0, r - c), (0.12, r), (0.88, r), (1, r - c)], sides)

    seg(fo, "Secondary", [(22.3, 8.9, 8.7, 0), (22.8, 9.4, 9.2, 0), (24.2, 9.4, 9.2, 0), (24.7, 8.6, 8.4, 0)], 2.6)
    for sx, sv in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = X * sx + fv * sv
        t = fv * sx - X * sv
        for u in (-4.2, -1.4, 1.4, 4.2):
            flush(fo, FR(B(23.5, t.x * u, 0) + fv * (t.dot(fv) * u) + n * (9.4 if sx else 9.2), n, -fu), 0, 0, 0, 0.3)
    ring(fo, "Accent", 24.6, 25.3, 6.0)

    # ================= hand
    def ring_h(ch, d0, d1, r, sides=32, c=0.3):
        ring(ha, ch, d0, d1, r, sides, c)

    ring_h("Hardware", 25.3, 28.4, 4.8)
    ring_h("Detail", 25.7, 26.3, 5.3)
    ring_h("Secondary", 26.8, 28.0, 5.8, 8, 0.35)

    def block(q, ch, rows, k=1.0):
        """Sections in the horizontal plane: z, half x, y back, y front."""
        q.loft(ch, F, [oct_(V(0, (y0 + y1) / 2, z), X, Y, a, (y1 - y0) / 2, k) for z, a, y0, y1 in rows], True)

    block(ha, "Secondary", [(-19.4, 7.0, -5.6, 6.0), (-21.0, 10.4, -6.8, 8.8), (-27.0, 10.8, -6.8, 9.2), (-28.6, 10.0, -6.0, 8.4)], 2.8)
    block(ha, "Hardware", [(-28.0, 9.6, -4.2, 7.0), (-32.6, 9.6, -3.4, 6.2)], 0.8)
    # back-of-hand armor: three plates with exact gaps, dark olive covers on the outer two
    p05 = FR((0, 9.0, -23.7), Y, Z)
    plate(ha, p05, 6.0, 6.0, "Primary", 0.8, 1.5, False, False)
    bars05(kH, p05, 2.6, 0.9)
    for u in (-2.2, 2.2):
        for v_ in (-2.3, 2.3):
            flush(ha, p05, u, v_, 0.8, 0.28)
    for s in (-1, 1):
        f = FR((s * 6.4, 9.0, -23.7), Y, Z)
        plate(ha, f, 6.0, 5.6, "Primary", 0.7, 1.6, False, False)
        ribbed(ha, FR((s * 6.4, 9.7, -23.7), Y, Z), 4.2, 3.8, "Secondary", 0.35, 3)
        for u in (-2.4, 2.4):
            flush(ha, f, u, 0, 0.7, 0.3)
        latch(ha, FR((s * 3.2, 9.6, -24.0), Y, Z), 0.9)
        eye(ha, (s * 7.6, 7.2, -20.4), V(0, 0.55, 0.83), 0.75, X)
        # top deck over the knuckle roots: dark olive second layer with ribbed covers
        ribbed(ha, FR((s * 6.9, 2.0, -19.95 - 0.15), V(s * 0.22, 0, 1), Y), 3.8, 7.6, "Primary", 0.5, 2)
    # side plates and heel of the hand
    for s in (-1, 1):
        g = FR((s * 10.7, 1.2, -24.0), (s, 0, 0), Z)
        plate(ha, g, 12.0, 6.2, "Primary", 0.55, 2.0, False, False)
        ribbed(ha, FR((s * 11.2, -2.4, -24.0), (s, 0, 0), Z), 3.6, 4.4, "Secondary", 0.35, 2)
        ribbed(ha, FR((s * 11.2, 4.9, -24.0), (s, 0, 0), Z), 3.0, 4.4, "Secondary", 0.35, 2)
        disc_x(ha, (s * 11.2, 1.0, -23.6), s, 1.5, "Detail")
        for u in (-5.2, 5.2):
            for v_ in (-1.7, 1.7):
                flush(ha, g, u, v_, 0.55, 0.28)
    for x in (-4.9, 4.9):
        ribbed(ha, FR((x, -6.8, -23.8), (0, -1, 0), Z), 8.0, 5.6, "Primary", 0.6, 3)
    for x in (-6, 6):
        eye(ha, (x, -5.4, -20.2), V(0, -0.55, 0.83), 0.75, X)
    block(ha, "Hardware", [(-32.0, 9.4, -0.2, 7.6), (-34.2, 9.0, 0.6, 7.4)], 0.8)

    def link(q, ch, a, c, w, th, side=X, k=0.55):
        """A finger bone: an octagonal beam from a to c, w wide along side."""
        a, c = Vector(a), Vector(c)
        d = (c - a).normalized()
        n = d.cross(side).normalized()
        q.loft(
            ch,
            F,
            [oct_(a + d * t, side, n, w / 2 - s, th / 2 - s, k) for t, s in ((0, 0.3), (0.35, 0), ((c - a).length - 0.35, 0), ((c - a).length, 0.3))],
            True,
        )

    def armor(a, c, w, out, side=X):
        """The olive plate on the outer face of a finger bone."""
        a, c, out = Vector(a), Vector(c), Vector(out)
        d = (c - a).normalized()
        out = (out - d * out.dot(d)).normalized()
        m = (a + c) / 2
        ln = (c - a).length
        f = FR(m + out * 1.45, out, -d)
        ha.slab("Primary", f, box(-w / 2, -ln * 0.34, w / 2, ln * 0.34, 0.7), 0.75, 0.22)
        for s in (-1, 1):
            for t in (-1, 1):
                flush(ha, f, s * (w / 2 - 0.6), t * (ln * 0.34 - 0.6), 0.75, 0.24)

    def knuckle(c, w, r, side=X):
        c = Vector(c)
        cyl(ha, "Hardware", c - side * (w / 2 + 0.15), c + side * (w / 2 + 0.15), r, 24)
        for s in (-1, 1):
            at = c + side * s * (w / 2 + 0.1)
            spun(ha, "Detail", at, at + side * s * 0.28, [(0, r * 0.55), (0.6, r * 0.55), (1, r * 0.42)], 12)

    for i, x in enumerate((-7.95, -2.65, 2.65, 7.95)):
        o = X * x
        drop = 0.45 if i in (0, 3) else 0.0
        K0 = o + V(0, 9.2, -28.4 + drop * 0.3)
        J = o + V(0, 11.3, -31.9 + drop * 0.5)
        K1 = o + V(0, 10.2, -35.4 + drop)
        K2 = o + V(0, -1.4, -35.7 + drop)
        K3 = o + V(0, -3.6, -30.4 + drop)
        link(ha, "Hardware", K0, J, 3.2, 2.8)
        link(ha, "Hardware", J, K1, 3.2, 2.8)
        link(ha, "Secondary", K1, K2, 4.1, 3.4)
        link(ha, "Secondary", K2, K3, 3.8, 2.8)
        # two armor shells on the front of each finger, a steel pin in each gap
        for a_, c_ in ((K0, J), (J, K1)):
            d = (c_ - a_).normalized()
            out = d.cross(X).normalized()
            if out.y < 0:
                out = -out
            f = FR((a_ + c_) / 2 + out * 0.8, out, -d)
            h = (c_ - a_).length / 2 - 0.75
            ha.slab("Primary", f, box(-2.15, -h, 2.15, h, 0.65), 1.15, 0.28)
            ha.slab("Secondary", f @ Matrix.Translation((0, 0, 1.1)), box(-1.3, -h * 0.65, 1.3, h * 0.65, 0.4), 0.25, 0.1)
            for u in (-1.6, 1.6):
                flush(ha, f, u, 0, 1.15, 0.24)
        armor(K1, K2, 3.7, -Z)
        knuckle(K0, 4.1, 1.85)
        knuckle(J, 4.3, 1.7)
        knuckle(K1, 4.2, 2.0)
        knuckle(K2, 3.6, 1.85)
        # steel striking cap on the big knuckle, one thin bone white mark
        fk = FR(K0 + V(0, 1.6, 0.4), V(0, 1, 0.3), Z)
        ha.slab("Hardware", fk, box(-2.1, -1.4, 2.1, 1.4, 0.75), 0.7, 0.25)
        ha.slab("Primary", fk @ Matrix.Translation((0, 0, 0.65)), box(-1.7, -1.05, 1.7, 1.05, 0.6), 0.7, 0.3)
        ha.slab("Accent", fk @ Matrix.Translation((0, 0.45, 1.33)), box(-0.9, -0.12, 0.9, 0.12, 0.08), 0.06, 0.02)
        for u in (-1.1, 1.1):
            flush(ha, fk, u, -0.35, 1.35, 0.26)
        d = (K3 - K2).normalized()
        tip = FR(K3 + d * 0.02, d, Y)
        ha.slab("Detail", tip, box(-1.35, -0.95, 1.35, 0.95, 0.45), 0.35, 0.12)
        ha.slab("Primary", FR((K2 + K3) / 2 + V(0, -1.35, -0.2), V(0, -1, -0.3), Z), box(-1.55, -1.8, 1.55, 1.8, 0.5), 0.45, 0.16)
    # thumb: from the outer side of the palm, down and across behind the fingertips
    H0 = V(9.4, -5.0, -23.6)
    H1 = V(9.3, -9.0, -29.4)
    H2 = V(3.6, -8.7, -32.6)
    ax = (H1 - H0).cross(H2 - H1).normalized()
    link(ha, "Secondary", H0, H1, 3.8, 3.8)
    link(ha, "Secondary", H1, H2, 3.4, 3.2, Z)
    for c, r in ((H0, 2.3), (H1, 2.1)):
        cyl(ha, "Hardware", c - ax * 2.1, c + ax * 2.1, r, 24)
        for s in (-1, 1):
            spun(ha, "Detail", c + ax * s * 2.0, c + ax * s * 2.35, [(0, r * 0.55), (1, r * 0.42)], 12)
    armor(H0, H1, 3.4, V(0.6, -1, 0), V(1, 0, 0))
    armor(H1, H2, 2.8, V(0, -1, -0.3))
    d = (H2 - H1).normalized()
    ha.slab("Detail", FR(H2 + d * 0.02, d, Z), box(-1.2, -1.2, 1.2, 1.2, 0.5), 0.5, 0.18)
    b.shine = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))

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
