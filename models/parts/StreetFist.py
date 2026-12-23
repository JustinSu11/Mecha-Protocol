"""Street punching arm: a hot-rod arm. Cobalt fender pauldron with a twin white stripe, coil-overs, vented cowls, side pipes, a big four-finger fist

Made by gk/convert.py from the approved preview. The mech is at -x, the muzzle at +y."""

import re

from kit.remake import *  # noqa: F403
from mathutils import Euler
from kit.tier_street import V, anline, coilover, drilled, look3, louvres, pipetip, rad, vband

GRADE = "Street"
PAINTS = {
    "Primary": "#1f4fc4",
    "Secondary": "#eceef0",
    "Accent": "#c2c8d0",
    "Hardware": "#141519",
    "Detail": "#646a73",
    "Copper": "#a8743e",
    "Red": "#c32a22",
    "Foam": "#5a3fa8",
    "Ivory": "#eceef0",
}
MESHES = {
    "Primary.Upper": [
        ("keepU", ("Primary", "Ivory", "Hardware", "Secondary", "Detail", "Red", "Foam")),
        ("upper", ("Primary", "Ivory", "Hardware", "Secondary", "Detail", "Red", "Foam")),
    ],
    "Hardware.Upper": [("keepU", ("Accent",)), ("upper", ("Accent",))],
    "Primary.Fore": [("fore", ("Primary", "Ivory", "Secondary")), ("keepF", ("Primary", "Ivory", "Secondary"))],
    "Accent.Fore": [("fore", ("Accent",)), ("keepF", ("Accent",))],
    "Hardware.Fore": [("fore", ("Hardware", "Detail", "Foam", "Red", "Copper")), ("keepF", ("Hardware", "Detail", "Foam", "Red", "Copper"))],
    "Primary.Hand": [("hand", ("Primary", "Hardware", "Ivory", "Secondary")), ("keepH", ("Primary", "Hardware", "Ivory", "Secondary"))],
    "Hardware.Hand": [("hand", ("Accent", "Detail", "Red", "Foam")), ("keepH", ("Accent", "Detail", "Red", "Foam"))],
}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# How far the farthest point is from the middle, along each axis.
OVER = (12.14, 14.984, 38.082)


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
    b = Remake("StreetFist", (24, 30, 76), PAINTS, MESHES)
    up = b.node("upper")
    fo = b.node("fore")
    ha = b.node("hand")
    kU = b.node("keepU")
    kF = b.node("keepF")
    kH = b.node("keepH")
    S, E, T = V(0, -3, 28), V(0, -8.44, 7.72), V(0, 0.35, -17.81)
    XA = V(1, 0, 0)

    def flush(q, at, out, r=0.17):
        """The tier's flush bolt with 14 sides, so no edge gets a costly bevel."""
        at, n = Vector(at), Vector(out).normalized()
        spun(q, "Detail", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (1, r)], 6)
        spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)

    def disc(q, ch, c, x0, x1, prof, n=32):
        spun(q, ch, V(x0, c[1], c[2]), V(x1, c[1], c[2]), prof, n)

    def ringbolts(q, x, c, r, n, s, out=1, size=0.3):
        for i in range(n):
            a = TAU * (i + 0.5) / n
            flush(q, V(x, c[1] + math.cos(a) * r, c[2] + math.sin(a) * r), (out, 0, 0), size)

    # ================= upper: shoulder
    p = up
    disc(
        p,
        "Hardware",
        S,
        -11.6,
        6.0,
        [(0, 3.6), (0.04, 4.6), (0.14, 4.6), (0.18, 3.5), (0.45, 3.5), (0.48, 4.4), (0.62, 4.4), (0.66, 3.8), (0.92, 5.0), (1, 4.6)],
        20,
    )
    for x in (-11.0,):
        disc(p, "Detail", S, x, x + 0.7, [(0, 4.5), (0.2, 4.95), (0.8, 4.95), (1, 4.5)], 20)
    # the outer cap: a polished, drilled wheel cover
    disc(p, "Accent", S, 6.0, 7.4, [(0, 5.3), (0.5, 5.5), (1, 4.9), (1, 4.1), (0.55, 3.8)], 32)
    disc(p, "Primary", S, 6.2, 7.2, [(0, 4.0), (1, 3.8)], 24)
    for i in range(5):
        a = TAU * i / 5
        c = V(7.2, S[1] + math.cos(a) * 2.7, S[2] + math.sin(a) * 2.7)
        spun(p, "Accent", c - XA * 0.1, c + XA * 0.25, [(0, 0.85), (1, 0.75), (1, 0.58), (0, 0.52)], 12)
        spun(p, "Hardware", c, c + XA * 0.12, [(0, 0.6), (1, 0.6)], 14)
    spun(p, "Accent", V(7.1, S[1], S[2]), V(9.0, S[1], S[2]), [(0, 1.5), (0.3, 1.45), (0.75, 1.0), (1, 0.25)], 24)
    # ---- pauldron: a fender over the drum
    PR = [(-6.0, 7.3), (-4.0, 8.3), (0.0, 9.1), (6.0, 9.3), (9.4, 8.8), (10.8, 7.8)]

    def fender(q, ch, x0, x1, a0, a1, th, lift, seg=20):
        xs = [x0] + [x for x, r in PR if x0 < x < x1] + [x1]
        A = [math.radians(a0 + (a1 - a0) * i / seg) for i in range(seg + 1)]
        rings = []
        for x in xs:
            r = rad(PR, x) + lift
            rings.append(
                [(x, S[1] + math.cos(a) * (r + th), S[2] + math.sin(a) * (r + th)) for a in A]
                + [(x, S[1] + math.cos(a) * (r - 0.05), S[2] + math.sin(a) * (r - 0.05)) for a in reversed(A)]
            )
        q.loft(ch, F, rings, True)

    fender(p, "Primary", -6.0, 10.8, 8, 172, 0.6, 0)
    for x0, x1 in ((1.6, 3.4), (4.2, 6.0)):
        fender(kU, "Secondary", x0, x1, 9, 171, 0.18, 0.6, 16)
    for x0, x1 in ((-6.3, -5.5), (10.3, 11.3)):
        fender(p, "Accent", x0, x1, 5, 175, 1.0, -0.15)
    for a0 in (4, 168):
        fender(p, "Accent", -6.0, 10.8, a0, a0 + 8, 0.95, -0.12, 3)
    for a in (40, 140):
        for x in (8.2,):
            r = rad(PR, x) + 0.62
            n = V(0, math.cos(math.radians(a)), math.sin(math.radians(a)))
            flush(p, V(x, S[1], S[2]) + n * r, n, 0.3)
    # side cheeks of the fender, on stays
    for s in (1, -1):
        y = S[1] + s * 6.0
        pipe(
            p,
            "Accent",
            [(-5.6, y + s * 0.8, S[2] + 4.0), (-2.0, y + s * 2.2, S[2] - 0.6), (5.0, y + s * 2.4, S[2] - 0.8), (10.4, y + s * 0.8, S[2] + 4.2)],
            0.45,
            8,
            2,
        )
        anline(
            p,
            [(-6.5, S[1] + s * 3.9, S[2] - 1.8), (-4.0, S[1] + s * 6.0, S[2] - 4.6), (-2.6, S[1] + s * 4.0 - 1.0, 19.5), (-1.6, S[1] + s * 2.2 - 2.4, 15.0)],
            0.42,
        )

    def vents(q, f, w, h, n):
        q.slab("Primary", f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.24, 0.07)
        for i in range(n):
            y = -h / 2 + 0.35 + (h - 0.7) / n * (i + 0.5)
            q.slab("Hardware", f @ Matrix.Translation((0, y, 0.2)), box(-w / 2 + 0.6, -0.35, w / 2 - 0.6, 0.35, 0.25), 0.14, 0.03)

    # ---- upper arm in blue bodywork
    d1 = (E - S).normalized()
    fw = V(0, -d1.z, d1.y)
    if fw.y < 0:
        fw = -fw
    U = lambda t, x=0.0, f=0.0: S.lerp(E, t) + V(x, 0, 0) + fw * f
    spun(p, "Hardware", U(0.12), U(0.9), [(0, 3.0), (0.08, 3.6), (0.9, 3.6), (1, 2.9)], 28)
    UW = [(0.15, 5.6), (0.27, 7.0), (0.66, 7.0), (0.8, 6.0)]
    UD = [(0.15, 4.8), (0.27, 6.2), (0.64, 6.2), (0.78, 4.8)]

    def uocta(t, k):
        w, h = rad(UW, t) * k, rad(UD, t) * k
        c = 0.5
        return [tuple(U(t, x, f)) for x, f in ((-w, -h * c), (-w * c, -h), (w * c, -h), (w, -h * c), (w, h * c), (w * c, h), (-w * c, h), (-w, h * c))]

    p.loft("Hardware", F, [uocta(t, 0.72) for t in (0.17, 0.27, 0.66, 0.76)], True)

    def ucowl(ch, side, half, t0, t1, lift, th):
        """A bent cover on one side of the upper arm. side: 0 outer, 1 front, 2 inner, 3 back"""
        ts = [t0] + [t for t in (0.27, 0.64, 0.66) if t0 < t < t1] + [t1]
        rings = []
        for t in ts:
            w, h = rad(UW, t), rad(UD, t)
            o = []
            for k, lf in ((-half, 0), (-half * 0.62, 0.5), (0, 0.65), (half * 0.62, 0.5), (half, 0)):
                if side == 0:
                    o.append((w - 0.65 + lift + lf, k * h))
                elif side == 2:
                    o.append((-w + 0.65 - lift - lf, -k * h))
                elif side == 1:
                    o.append((-k * w, h - 0.65 + lift + lf))
                else:
                    o.append((k * w, -h + 0.65 - lift - lf))
            inn = []
            for x, f in reversed(o):
                if side in (0, 2):
                    inn.append((x - th * (1 if side == 0 else -1), f))
                else:
                    inn.append((x, f - th * (1 if side == 1 else -1)))
            rings.append([tuple(U(t, x, f)) for x, f in o + inn])
        p.loft(ch, F, rings, True)

    for side in range(4):
        t1 = 0.77 if side == 1 else 0.8
        ucowl("Primary", side, 0.64, 0.19, t1, 0, 0.95)
        for t0 in (0.185, t1 - 0.035):
            ucowl("Accent", side, 0.68, t0, t0 + 0.045, 0.3, 0.7)
        for t in (0.27, t1 - 0.08):
            for k in (-0.5, 0.5) if side % 2 == 0 and t < 0.5 else (0.5,) if t < 0.5 else ():
                w, h = rad(UW, t) + 0.42, rad(UD, t) + 0.42
                x, f, n = ((w, k * h, XA), (-k * w, h, fw), (-w, k * h, -XA), (k * w, -h, -fw))[side]
                flush(p, U(t, x, f), n, 0.32)
    # twin stripe down front and back
    for sg in (1, -1):
        for k0 in (-0.3, 0.08):
            rings = []
            for t in (0.23, 0.27, 0.5):
                w, h = rad(UW, t), rad(UD, t)
                rings.append(
                    [tuple(U(t, x, sg * (h + 0.03 + e))) for x, e in ((k0 * w, -0.25), ((k0 + 0.22) * w, -0.25), ((k0 + 0.22) * w, 0.22), (k0 * w, 0.22))]
                )
            kU.loft("Secondary", F, rings, True)
    # front: louvres under the stripe; back: a drilled cover
    vents(p, face(U(0.62, 0, 6.3), XA, d1, fw), 7.2, 4.6, 3)
    drilled(p, face(U(0.63, 0, -6.2), XA, -d1, -fw), box(-3.6, -2.5, 3.6, 2.5, 0.8), [(-1.3, 0), (1.3, 0)], 0.75, depth=0.45)
    # outer and inner side: louvres above, a drilled cover below
    for sx in (1, -1):
        vents(p, face(U(0.36, sx * 7.05, 0), fw * sx, d1, XA * sx), 6.6, 4.8, 3)
        drilled(p, face(U(0.63, sx * 7.0, 0), fw * sx, -d1, XA * sx), box(-3.2, -2.6, 3.2, 2.6, 0.9), [(-1.2, 0.5), (1.2, -0.7)], 0.75, depth=0.45)
    spun(p, "Accent", U(0.82), U(0.87), [(0, 3.4), (0.2, 3.9), (0.8, 3.9), (1, 3.4)], 24)
    # two coil-overs in the rear corners, two polished pistons in the front corners
    for sx in (1, -1):
        coilover(p, U(0.17, sx * 5.4, -4.9), U(0.83, sx * 5.0, -4.7), 1.15)
        a_, c_ = U(0.17, sx * 5.5, 4.6), U(0.74, sx * 5.2, 4.4)
        spun(p, "Accent", a_, a_.lerp(c_, 0.6), [(0, 0.8), (0.1, 1.05), (0.9, 1.05), (1, 0.8)], 10)
        spun(p, "Detail", a_.lerp(c_, 0.55), c_, [(0, 0.6), (1, 0.6)], 12)
        for q_ in (a_, c_):
            spun(p, "Hardware", q_ - XA * 0.9, q_ + XA * 0.9, [(0, 0.8), (0.3, 1.0), (0.7, 1.0), (1, 0.8)], 14)
        for t, e in ((0.19, 4.9), (0.8, 4.7)):
            p.slab(
                "Hardware",
                face(U(t, sx * 3.8, -e), XA * sx, d1, -fw * 1.0) if False else face(U(t, sx * 3.9, -e), fw, -d1, XA),
                box(-0.7, -0.7, 0.7, 0.7, 0.2),
                1.6,
                0.15,
            )
    # elbow fork
    for s in (1, -1):
        x = s * 4.55
        p.slab(
            "Hardware",
            face(V(x - s * 0.1, E.y, E.z), fw, -d1, XA * s),
            [(-2.4, -1.0), (2.4, -1.0), (2.8, 2.0), (1.4, 6.6), (-1.4, 6.6), (-2.8, 2.0)],
            1.0,
            0.25,
        )
        disc(p, "Accent", E, s * 5.3, s * 6.3, [(0, 3.7), (0.7, 3.7), (1, 3.3)], 28)
        disc(p, "Accent", E, s * 6.2, s * 7.6, [(0, 2.5), (0.35, 2.35), (0.75, 1.5), (1, 0.5)], 24)
        ringbolts(p, s * 6.35, E, 3.0, 5, 0, s, 0.3)
        flush(p, V(s * 7.6, E.y, E.z), (s, 0, 0), 0.6)
    p.slab("Hardware", face(U(0.78, -4.6, 0), fw, -d1, XA), box(-1.6, -0.9, 1.6, 0.9, 0.4), 0.001 + 1.0, 0.2)
    pipe(p, "Detail", [U(0.8, -4.4), U(0.8, 4.4)], 0.9, 16, 1)

    # ================= fore
    p = fo
    d = (T - E).normalized()
    ff = V(0, -d.z, d.y)
    if ff.y < 0:
        ff = -ff
    L = (T - E).length
    P = lambda s, x=0.0, f=0.0: E + d * s + V(x, 0, 0) + ff * f
    disc(p, "Hardware", E, -4.0, 4.0, [(0, 2.9), (0.06, 3.5), (0.3, 3.5), (0.34, 3.0), (0.66, 3.0), (0.7, 3.5), (0.94, 3.5), (1, 2.9)], 36)
    W = [(2.0, 3.0), (8.0, 3.6), (11.0, 5.0), (17.0, 6.1), (23.0, 7.7), (26.0, 6.8)]
    D = [(2.0, 2.4), (8.0, 2.7), (11.0, 3.5), (17.0, 6.0), (23.0, 6.8), (26.0, 6.2)]

    def octa(s, w, h):
        c = 0.42
        return [P(s, x, f) for x, f in ((-w, -h * c), (-w * c, -h), (w * c, -h), (w, -h * c), (w, h * c), (w * c, h), (-w * c, h), (-w, h * c))]

    p.loft("Hardware", F, [[tuple(v) for v in octa(s, rad(W, s) * 0.9, rad(D, s) * 0.9)] for s in (2, 8, 11, 17, 23, 26)], True)
    spun(p, "Detail", P(4.4), P(7.0), [(0, 2.8), (0.15, 3.2), (0.85, 3.2), (1, 2.8)], 32)
    vband(p, P(8.6), d, 3.0, 1.1)

    def cowl(ch, side, half, s0, s1, lift, th, stations=None):
        """A bent armor plate on one side of the forearm. side: 0 outer, 1 front, 2 inner, 3 back"""
        ss = [s0] + [s for s in (11, 17, 23) if s0 < s < s1] + [s1]
        rings = []
        for s in ss:
            w, h = rad(W, s), rad(D, s)
            o = []
            for k, lf in ((-half, 0), (-half * 0.62, 0.7), (0, 0.95), (half * 0.62, 0.7), (half, 0)):
                if side == 0:
                    o.append((w + lift + lf, k * h))
                elif side == 2:
                    o.append((-w - lift - lf, -k * h))
                elif side == 1:
                    o.append((-k * w, h + lift + lf))
                else:
                    o.append((k * w, -h - lift - lf))
            inn = []
            for x, f in reversed(o):
                if side in (0, 2):
                    inn.append((x - th * (1 if side == 0 else -1), f))
                else:
                    inn.append((x, f - th * (1 if side == 1 else -1)))
            rings.append([tuple(P(s, x, f)) for x, f in o + inn])
        p.loft(ch, F, rings, True)

    for side in range(4):
        s_ = 14.0 if side == 1 else 10.6
        cowl("Primary", side, 0.66, s_, 24.4, 0.15, 1.0)
        for s0 in (s_ - 0.3, 23.6):
            cowl("Accent", side, 0.7, s0, s0 + 1.0, 0.5, 0.7)
        for s in (s_ + 2.0, 22.0):
            for k in (-0.48, 0.48):
                w, h = rad(W, s) + 0.85, rad(D, s) + 0.85
                x, f, n = ((w, k * h, XA), (-k * w, h, ff), (-w, k * h, -XA), (k * w, -h, -ff))[side]
                flush(p, P(s, x, f), n, 0.34)
    # twin stripe on front and back, louvres on the outer side, a drilled cover behind
    for side in (1, 3):
        for k0 in (-0.3, 0.08):
            rings = []
            for s in (14.4 if side == 1 else 11.4, 17, 23.4):
                w, h = rad(W, s), rad(D, s)
                sg = 1 if side == 1 else -1
                f = sg * (h + 0.15 + 0.95 + 0.03)
                rings.append([tuple(P(s, x, f + sg * e)) for x, e in ((k0 * w, -0.25), ((k0 + 0.22) * w, -0.25), ((k0 + 0.22) * w, 0.2), (k0 * w, 0.2))])
            kF.loft("Secondary", F, rings, True)
    tilt = P(20, rad(W, 20) + 0.9) - P(14, rad(W, 14) + 0.9)
    louvres(p, face(P(17.6, rad(W, 17) + 1.15), ff, tilt.normalized(), XA), 6.2, 8.4, 5)
    louvres(p, face(P(17.6, -rad(W, 17) - 1.15), ff, -d, -XA), 6.0, 8.0, 4)
    # corner machinery between the cowls: polished tubes and hydraulic lines
    for sx in (1, -1):
        for sf in (1, -1):
            pts = [P(s, sx * rad(W, s) * 0.8, sf * rad(D, s) * 0.8) for s in ((13.0, 17, 23, 26) if sf > 0 else (7.0, 11, 17, 23, 26))]
            pipe(p, "Accent", pts, 0.7, 14, 3)
            for s in (15.0 if sf > 0 else 13.0, 20.0):
                c = P(s, sx * rad(W, s) * 0.8, sf * rad(D, s) * 0.8)
                spun(p, "Red" if s < 15 else "Foam", c - d * 0.6, c + d * 0.6, [(0, 0.9), (0.2, 1.1), (0.8, 1.1), (1, 0.9)], 14)
    # side pipes on the outer side: headers into a fat pipe that turns up to a heat tinted tip
    for sf in (1, -1):
        f0 = sf * 3.4
        for s in (20.5, 18.0):
            a = P(s, rad(W, s) + 0.9, sf * 1.6)
            c = P(s - 3.4, 9.0, f0 + sf * 1.0)
            pipe(p, "Accent", [a, P(s - 0.3, 9.1, sf * 3.0), c], 0.5, 14, 4)
            spun(p, "Detail", a - XA * 0.2, a + XA * 0.5, [(0, 0.9), (1, 0.75)], 8)
        X_, f1 = 9.3, sf * 4.8
        spun(p, "Accent", P(21.0, 8.7, f1), P(11.0, 8.7, f1), [(0, 0.3), (0.08, 1.05), (0.2, 1.2), (1, 1.15)], 28)
        vband(p, P(12.0, 8.7, f1), -d, 1.18)
        pipetip(p, P(11.0, 8.7, f1), -d + XA * 0.02, 5.0, 1.1)
        for s in (13.6, 19.6):
            p.slab("Hardware", face(P(s, 6.0, f1 * 0.9), XA, d, ff * sf), box(0, -0.6, 3.0, 0.6, 0.15), 0.7, 0.12)
    # coil-over on the front, back of the forearm: braided lines
    for sx in (1, -1):
        anline(p, [P(2.8, sx * 2.0, -3.0), P(7.0, sx * 3.4, -5.4), P(12.0, sx * 3.0, -6.6), P(14.0, sx * 2.0, -5.8)], 0.42)
    coilover(p, P(5.4, -5.8, 0), P(11.6, -6.4, 0), 0.95)
    for s in (5.4, 11.6):
        p.slab("Hardware", face(P(s, -2.0, 0), -XA, d, ff), box(0, -0.7, 3.8 if s < 5 else 4.6, 0.7, 0.15), 1.2, 0.15)
    # wrist cuff
    spun(p, "Hardware", P(24.6), P(26.4), [(0, 6.0), (1, 5.6)], 36)
    vband(p, P(25.4), d, 6.3, 1.6)

    # ================= hand
    p = ha
    k = math.radians(11)
    Dn = V(0, math.sin(k), -math.cos(k))
    Fw = V(0, math.cos(k), math.sin(k))
    H = lambda x, f, dn: T + V(x * 1.11, 0, 0) + Fw * (f * 1.18) + Dn * dn
    spun(p, "Hardware", H(0, 0, -0.2), H(0, 0, 3.4), [(0, 4.2), (0.3, 4.2), (0.5, 5.2), (1, 5.4)], 36)
    vband(p, H(0, 0, 1.3), Dn, 4.9, 1.1)

    def link(q, ch, a, c, w, t, side=XA, cut=0.34):
        """A chamfered finger bone from a to c: w half width along `side`, t half thickness."""
        a, c = Vector(a), Vector(c)
        ax = (c - a).normalized()
        u = (side - ax * side.dot(ax)).normalized()
        v = ax.cross(u)
        ln = (c - a).length
        e = min(0.6, ln * 0.2)

        def sec(at, m):
            return [
                tuple(at + u * x * w * m + v * y * t * m)
                for x, y in ((-1, -1 + cut), (-1 + cut, -1), (1 - cut, -1), (1, -1 + cut), (1, 1 - cut), (1 - cut, 1), (-1 + cut, 1), (-1, 1 - cut))
            ]

        q.loft(ch, F, [sec(a, 0.76), sec(a + ax * e, 1), sec(c - ax * e, 1), sec(c, 0.76)], True)

    def pin(q, c, hw, r, ax=XA):
        c, ax = Vector(c), Vector(ax).normalized()
        spun(q, "Hardware", c - ax * hw, c + ax * hw, [(0, r), (1, r)], 14)
        for s in (1, -1):
            spun(q, "Detail", c + ax * s * (hw - 0.1), c + ax * s * (hw + 0.22), [(0, r * 0.85), (1, r * 0.5)], 9)

    # palm block and back of hand
    def prism(ch, pts, x0, x1):
        p.loft(ch, F, [[tuple(H(x0, f, dn)) for f, dn in pts], [tuple(H(x1, f, dn)) for f, dn in pts]], True)

    prism("Hardware", [(-4.6, 2.6), (3.6, 2.6), (5.0, 9.0), (2.0, 11.0), (-3.6, 9.6), (-5.4, 5.0)], -10.2, 7.4)
    for x in (-10.8, 7.4):
        prism("Primary", [(-3.8, 3.4), (2.8, 3.4), (3.8, 8.4), (1.4, 9.8), (-3.0, 8.8), (-4.4, 5.0)], x, x + 0.6)
    for x, s in ((-10.8, -1), (8.0, 1)):
        for f, dn in ((-2.9, 4.4), (2.6, 8.0)):
            flush(p, H(x, f, dn), (s, 0, 0), 0.35)
    drilled(p, face(H(-10.8, -0.2, 6.3), -Fw, -Dn, -XA), box(-2.6, -2.0, 2.6, 2.0, 0.7), [(0, 0)], 0.9, ch="Accent", depth=0.35)
    # the back-of-hand cover: cobalt, twin stripe, a vented cover each side of it
    BH = [(3.8, 1.8), (6.0, 2.4), (7.4, 8.4), (5.6, 9.4), (3.2, 8.0)]
    prism("Primary", BH, -10.4, 7.6)
    for x0, x1 in ((-2.9, -1.2), (-0.4, 1.3)):
        kH.loft("Secondary", F, [[tuple(H(x, f, dn)) for f, dn in ((5.9, 2.34), (6.32, 2.4), (7.74, 8.34), (7.3, 8.5))] for x in (x0, x1)], True)
    sl = (Fw * 1.65 + Dn * 6.0).normalized()
    nm = (Fw * 6.0 - Dn * 1.65).normalized()
    for x in (-6.8, 4.4):
        louvres(p, face(H(x, 6.72, 5.4), XA, sl, nm), 6.0, 4.8, 3)
    # back of the palm: a drilled cover and two coil-overs
    drilled(p, face(H(-1.4, -5.2, 6.0), XA, -Dn, -Fw), box(-5.0, -2.6, 5.0, 2.6, 0.9), [(-2.2, 0), (2.2, 0)], 0.85, depth=0.5)
    for x in (-8.6,):
        coilover(p, H(x, -5.8, 2.2), H(x, -5.6, 9.2), 0.85)
    # ---- four fingers, a clear gap between each
    for i in range(4):
        x = -8.8 + i * 4.42
        dz = (0, 0.25, 0.2, -0.35)[i]
        A, B, C_, E_ = H(x, 5.2, 9.8), H(x, 6.6, 16.4 + dz), H(x, 1.0, 19.0 + dz), H(x, -3.2, 15.4 + dz)
        for a, c, w, t in ((A, B, 1.8, 2.35), (B, C_, 1.75, 2.05), (C_, E_, 1.65, 1.7)):
            link(p, "Hardware", a.lerp(c, 0.06), c.lerp(a, 0.06), w * 0.6, t * 0.65)
            link(p, "Primary", a.lerp(c, 0.2), a.lerp(c, 0.8), w, t)
        for q_, r_, ax_ in ((A, 1.7, XA), (B, 1.7, XA), (C_, 1.45, XA)):
            pin(p, q_, 1.5, r_)
            spun(p, "Accent", q_ - ax_ * 0.5, q_ + ax_ * 0.5, [(0, r_ * 1.08), (1, r_ * 1.08)], 12)
        # knuckle guard: a polished bar with two flush bolts, the hitting face
        n = (Fw * 1.0 - Dn * 0.1).normalized()
        g0, g1 = H(x, 7.3, 8.6), H(x, 7.9, 11.8)
        link(p, "Accent", g0, g1, 1.65, 0.9)
        flush(p, g0.lerp(g1, 0.5) + n * 0.9, n, 0.55)
        # a drilled cover on the middle of each finger
        m = A.lerp(B, 0.6)
        sl_ = (B - A).normalized()
        nf = XA.cross(sl_).normalized()
        if nf.y < 0:
            nf = -nf
        drilled(p, face(m + nf * 2.2, XA, sl_, nf), box(-1.35, -1.5, 1.35, 1.5, 0.5), [(0, 0)], 0.55, ch="Secondary" if False else "Primary", depth=0.4)
    # ---- thumb, on the outer side, wrapped forward across the first finger
    A, B, C_, E_ = H(8.4, -1.6, 6.2), H(9.0, 4.6, 10.2), H(7.4, 8.4, 13.6), H(1.4, 8.7, 14.8)
    for a, c, w, t, sd in ((A, B, 2.0, 2.2, XA), (B, C_, 1.95, 2.1, XA), (C_, E_, 1.8, 1.7, Dn)):
        link(p, "Hardware", a, c, w * 0.65, t * 0.65, sd)
        link(p, "Primary", a.lerp(c, 0.18), a.lerp(c, 0.82), w, t, sd)
        if sd == XA and a == A:
            vband(p, a.lerp(c, 0.5), c - a, max(w, t) * 0.95, 0.8)
    pin(p, A, 2.3, 2.1)
    pin(p, B, 1.9, 1.7)
    pin(p, C_, 1.7, 1.5, Fw)
    link(p, "Accent", E_.lerp(C_, 0.14), E_.lerp(C_, -0.18), 1.7, 1.5, Dn)
    nt = (C_ - B).cross(Dn).normalized()
    for a_, c_ in ((A, B), (B, C_)):
        n_ = (Fw + XA * 0.7).normalized()
        flush(p, a_.lerp(c_, 0.5) + n_ * 2.25, n_, 0.55)
    for s in (1,):
        anline(p, [H(s * 3.6 + 0.5, -4.4, 1.6), H(s * 4.6 + 0.5, -7.0, 3.4), H(s * 3.4 + 0.5, -5.4, 9.8)], 0.38)
    chips(fo, 3, 3, "Primary", 0.5)
    chips(ha, 2, 5, "Primary", 0.4)
    look3(b)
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
