"""Landing Craft: an army four-legged mech leg whose blade is the armored bow of a landing boat, with a slatted ramp, a long bone rail on each side and a broad spear point.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from parts.MilitaryQuadLeg import *  # noqa: F403
from parts.MilitaryQuadLeg2 import block

GRADE = "Military"
PLAIN = 9000


def thigh(q):
    """One thick wedge, thin at the hip and high at the knee."""
    A = THIGH
    bone(q)
    under_rams(q)
    shell_(q, A, ((2.4, 2.2, -0.3, 1.7), (3.2, 2.6, -1.0, 2.3), (9.2, 3.5, -1.5, 4.0)))
    shell_(q, A, ((9.6, 3.55, -1.5, 4.1), (14.4, 4.2, -1.6, 6.3), (15.3, 3.7, -0.9, 5.6)))
    cover(q, FR(A(15.3, 2.35), A.u, A.n), 4.8, 4.2, "Secondary", 3)  # the end face toward the knee
    # a bone collar round the wedge
    shell_(q, A, ((8.7, 3.8, -1.7, 4.25), (10.1, 4.0, -1.7, 4.75)), "Accent")
    for s in (-1, 1):
        bolt(q, A(9.4, 4.5, s * 1.6), A.n, 0.36, "Hardware")
    # roof: a lid with cross slats on the low half, a hatch on the high half
    F = Axis(A(3.3, 2.3), A(8.6, 3.9))
    flat(q, "Secondary", F, oct_(0.2, F.len - 0.1, 1.5, 1.9, 0.4), -0.2, 0.4)
    for i in range(3):
        t = 1.2 + i * 1.5
        flat(q, "Hardware", F, oct_(t - 0.3, t + 0.3, 1.15, 1.15, 0.1), 0.3, 0.72, 0.08)
    G = Axis(A(10.2, 4.35), A(14.4, 6.3))
    flat(q, "Secondary", G, oct_(0.2, G.len - 0.1, 2.3, 2.8, 0.6), -0.2, 0.4)
    cover(q, G.frame(G.len / 2, 0.38), 3.6, 3.2, "Hardware", 3)
    for t in (0.7, G.len - 0.6):
        for y in (-1.95, 1.95):
            bolt(q, G(t, 0.4, y), G.n, 0.28)
    for s in (-1, 1):
        side(q, "Secondary", A, [(3.8, -0.5), (8.2, -0.8), (8.2, 2.7), (3.8, 1.6)], s * 2.2, s * 3.55, 0.2)
        side(q, "Secondary", A, [(10.6, -0.9), (14.2, -0.8), (14.2, 4.9), (10.6, 3.4)], s * 3.3, s * 4.45, 0.2)
        number(q, FR(A(12.4, 1.1, s * 4.45), (0, s, 0), A.n), "05", 1.9, 0.02)
        for i in range(3):
            t = 4.5 + i * 1.2
            q.loft("Hardware", I4, [[A(a, h, s * o) for a, h in ((t, -0.1), (t + 0.55, -0.1), (t + 0.9, 1.6), (t + 0.35, 1.6))] for o in (3.45, 3.9)])
        eye(q, A(13.4, 5.8, s * 2.9), A.n, 0.75, A.u)


# The hull along the blade: (t, half width, back, front)
HULL = ((-0.6, 1.5, 2.4, 5.0), (3.0, 3.8, 1.1, 6.6), (9.0, 5.1, 0.9, 7.0), (18.0, 5.2, -0.4, 6.3), (26.0, 4.4, -0.9, 5.0), (31.8, 2.7, -0.9, 3.0))
DECK = 0.5  # the flat deck's share of the width


def hull_at(t):
    for a, b in zip(HULL, HULL[1:]):
        if t <= b[0] or b is HULL[-1]:
            k = min(max((t - a[0]) / (b[0] - a[0]), 0), 1)
            return tuple(m + (n - m) * k for m, n in zip(a[1:], b[1:]))


def mid(t):
    w, hb, hf = hull_at(t)
    return hb + (hf - hb) * 0.5


def rail(q, ch, s, t0, t1, r, lift, out):
    """A square rail along a flank, following the hull."""
    ts = [t0, *[row[0] for row in HULL if t0 < row[0] < t1], t1]
    rings = []
    for t in ts:
        w, h = hull_at(t)[0] + out, mid(t) + lift
        rings.append([B(t, h + v, s * (w + u)) for u, v in ((-r, 0), (-r * 0.5, -r), (r * 0.5, -r), (r, 0), (r * 0.5, r), (-r * 0.5, r))])
    q.loft(ch, I4, rings)


def shin(q):
    drum(q, KNEE, 4.1, 2.9)
    beam(q, "Hardware", B(7.5, 0.2), B(31.0, -0.9), 1.6, 1.2)
    sections = ((-0.6, 10.3), (11.1, 20.9), (21.7, 31.8))
    for i, (t0, t1) in enumerate(sections):
        rings = []
        for t in [t0, *[row[0] for row in HULL if t0 < row[0] < t1], t1]:
            w, hb, hf = hull_at(t)
            hm, d = mid(t), w * DECK
            o = [(-w * 0.7, hb), (w * 0.7, hb), (w, hb + 0.9), (w, hm), (d, hf), (-d, hf), (-w, hm), (-w, hb + 0.9)]
            rings.append([B(t, h, y) for y, h in o])
        q.loft("Secondary", I4, rings)
    # dark ribs in the gaps between the three hull sections
    for t in (10.7, 21.3):
        w, hb, hf = hull_at(t)
        block(q, "Hardware", B, [(t - 0.8, -w + 0.5, w - 0.5, hb + 0.3, hf - 0.8), (t + 0.8, -w + 0.5, w - 0.5, hb + 0.3, hf - 0.8)], 1.4)
        for y in (-1.3, 1.3):
            cyl(q, "Detail", B(t - 0.9, hf - 0.8, y), B(t + 0.9, hf - 0.8, y), 0.55, 8)
    for i, (t0, t1) in enumerate(sections):
        a, b = max(t0 + 0.7, 1.6), t1 - 0.6
        # the slatted ramp on the deck
        F = Axis(B(a, hull_at(a)[2]), B(b, hull_at(b)[2]))
        if i == 0:
            a2 = 3.0
            F = Axis(B(a2, hull_at(a2)[2] + 0.05), B(b, hull_at(b)[2]))
        n = F.len
        w0, w1 = hull_at(a)[0] * DECK - 0.15, hull_at(b)[0] * DECK - 0.15
        if i == 0:
            w0 = hull_at(3.0)[0] * DECK - 0.15
        flat(q, "Primary", F, oct_(0, n, w0, w1, 0.5), -0.3, 0.45)
        slats = (0.9, 2.5) if i == 1 else (0.9, 2.9, 4.9)
        for t in slats:
            y = w0 + (w1 - w0) * t / n - 0.45
            flat(q, "Detail", F, oct_(t - 0.32, t + 0.32, y, y, 0.12), 0.35, 0.82, 0.1)
        if i == 1:
            number(q, F.frame(n - 3.0, 0.45), "05", 2.7, 0.02)
        for y in (-1, 1):
            bolt(q, F(n - 0.6, 0.45, y * (w1 - 0.5)), F.n, 0.32)
        # sloped cheek armor on each side of the deck, with bolts and a hatch
        for s in (-1, 1):
            ts = [a, *[row[0] for row in HULL if a < row[0] < b], b]
            rows = []
            for t in ts:
                w, hb, hf = hull_at(t)
                p0, p1 = Vector((w, mid(t))), Vector((w * DECK, hf))
                e = p1 - p0
                nrm = Vector((e.y, -e.x)).normalized()
                c0, c1 = p0 + e * 0.17, p0 + e * 0.84
                rows.append([B(t, v.y, s * v.x) for v in (c0 - nrm * 0.15, c1 - nrm * 0.15, c1 + nrm * 0.45, c0 + nrm * 0.45)])
            q.loft("Primary", I4, rows)
            for t in (a + 0.9, b - 0.9):
                w, hb, hf = hull_at(t)
                p0, p1 = Vector((w, mid(t))), Vector((w * DECK, hf))
                e = p1 - p0
                nrm = Vector((e.y, -e.x)).normalized()
                v = p0 + e * 0.5 + nrm * 0.45
                bolt(q, B(t, v.y, s * v.x), B.n * nrm.y + YY * s * nrm.x, 0.36)
            tm = (a + b) / 2 + 0.6
            w, hb, hf = hull_at(tm)
            p0, p1 = Vector((w, mid(tm))), Vector((w * DECK, hf))
            e = p1 - p0
            nrm = Vector((e.y, -e.x)).normalized()
            out = B.n * nrm.y + YY * s * nrm.x
            v = p0 + e * 0.5
            at = B(tm, v.y, s * v.x)
            f = FR(at + out * 0.35, out, -B.u)
            q.slab("Hardware", f, box(-1.1, -1.3, 1.1, 1.3, 0.35), 0.45, 0.12)
            for y in (-0.5, 0.45):
                q.slab("Detail", f @ Matrix.Translation((0, y, 0.34)), box(-0.75, -0.22, 0.75, 0.22, 0.08), 0.28, 0.08)
        # the long bone rail on both flanks, on its stanchions
        for s in (-1, 1):
            a0, a1 = t0 + 0.5, t1 - 0.3
            rail(q, "Accent", s, a0, a1, 0.55, 0.0, 0.65)
            for k in (1, 2):
                t = t0 + 2.2 + (t1 - t0 - 4.2) * k / 3
                rail(q, "Detail", s, t - 0.2, t + 0.2, 0.7, 0.0, 0.65)
            for t in (a0, a1):  # one clean cap over each end
                rail(q, "Hardware", s, t - 0.3, t + 0.3, 0.77, 0.0, 0.65)
            for t in (t0 + 2.2, t1 - 2.0):
                w = hull_at(t)[0]
                block(q, "Hardware", B, [(t - 0.4, *sorted((s * (w - 0.2), s * (w + 1.35))), mid(t) - 0.75, mid(t) + 0.75),
                                         (t + 0.4, *sorted((s * (w - 0.2), s * (w + 1.35))), mid(t) - 0.75, mid(t) + 0.75)], 0.2)
            # two steel straps down the lower flank
            for t in (t0 + 1.0, (t0 + t1) / 2 - 0.2):
                w, hb, hf = hull_at(t)
                q.loft("Detail", I4, [[B(a, h, s * o) for a, h in ((t - 0.3, hb + 0.9), (t + 0.3, hb + 0.9), (t + 0.3, mid(t) - 0.7), (t - 0.3, mid(t) - 0.7))] for o in (w - 0.3, w + 0.3)])
            # a round port under the rail
            for t in ((t0 + t1) / 2 + 1.9,):
                w, hb, hf = hull_at(t)
                h = (hb + 0.9 + mid(t)) / 2 - 0.35
                cyl(q, "Detail", B(t, h, s * (w - 0.3)), B(t, h, s * (w + 0.35)), 0.95, 10)
                cyl(q, "Hardware", B(t, h, s * (w + 0.2)), B(t, h, s * (w + 0.6)), 0.55, 8)
        # the back of the hull: a bolted cover on each side of the frame
        for s in (-1, 1):
            u, v = max(t0 + 1.6, 2.4), t1 - 1.0
            h = (hull_at(u)[1] + hull_at(v)[1]) / 2
            flat(q, "Primary", Axis(B(u, hull_at(u)[1]), B(v, hull_at(v)[1])),
                 [(0, s * 0.4), (v - u, s * 0.4), (v - u, s * hull_at(v)[0] * 0.62), (0, s * hull_at(u)[0] * 0.62)], 0.3, -0.5 - 0.1 * (s > 0))
            for t in (u + 0.9, v - 0.9):
                bolt(q, B(t, hull_at(t)[1] - 0.55, s * (hull_at(t)[0] * 0.62 - 0.6)), -B.n, 0.36)
    # a hatch on the back of the top of the hull
    flat(q, "Accent", Axis(B(0.6, hull_at(0.6)[1]), B(2.0, hull_at(2.0)[1])), oct_(0.1, 1.4, 1.6, 2.3, 0.3), 0.2, -0.45)
    for y in (-1.1, 1.1):
        bolt(q, B(1.4, hull_at(1.4)[1] - 0.5, y), -B.n, 0.36, "Hardware")
    # the stem: a steel cutwater at the top of the bow
    block(q, "Detail", B, [(-1.3, -0.5, 0.5, 2.9, 4.7), (0.2, -0.7, 0.7, 3.4, 5.9), (3.0, -0.55, 0.55, 5.9, 7.2)], 0.2)
    keel(q, B, 12.0, 30.2, -4.0, -0.9, 1.4, 3)
    for s in (-1, 1):
        ram(q, B(10.0, -4.4, s * 2.6), B(27.6, -3.3, s * 2.6), 0.68)
        cyl(q, "Hardware", B(27.6, -3.3, s * 1.2), B(27.6, -3.3, s * 3.3), 0.75, 8)
        hose(q, [B(5.0, 0.8, s * 2.4), B(12.0, -2.4, s * 3.9), B(19.0, -2.2, s * 3.9), B(24.0, -0.7, s * 2.8)], 0.36)
    cyl(q, "Detail", B(10.0, -4.4, -3.3), B(10.0, -4.4, 3.3), 0.6, 8)
    side(q, "Hardware", B, [(9.0, -0.8), (12.6, -0.8), (10.8, -4.6), (9.4, -4.6)], -0.8, 0.8, 0.2)
    collar(q)


def foot(q):
    """A broad spear head with a ridge, down to one point: the plates lie on the black blade and end where it ends."""
    A = Axis(ANKLE, TIP)
    n = A.len

    def face(t):
        """The front of the olive plate, which dips toward the point with the blade under it."""
        return 1.9 - 1.8 * max(t - 5.2, 0) / (n - 5.2)

    def plate(ch, rows, c):
        """A plate through rows of (t, half width, under, over), its long edges cut."""
        q.loft(ch, I4, [[A(t, h, y) for y, h in ((-w, h0), (w, h0), (w, h1 - c), (w - min(c, w * 0.6), h1), (-w + min(c, w * 0.6), h1), (-w, h1 - c))]
                        for t, w, h0, h1 in rows])

    ankle(q, 2.3, 1.8)
    plate("Hardware", [(0.2, 1.05, -1.7, 1.2), (2.8, 1.05, -1.9, 1.2), (5.2, 0.95, -1.3, 1.15), (n, 0.1, -0.22, 0.02)], 0.25)
    plate("Primary", [(-0.4, 2.2, 0.9, 1.9), (2.8, 3.7, 0.9, 1.9), (5.2, 2.5, 0.9, 1.9), (n, 0.12, -0.2, face(n))], 0.35)
    plate("Secondary", [(0.2, 1.7, 1.75, 2.35), (2.8, 2.9, 1.75, 2.35), (4.8, 2.0, 1.75, 2.35), (5.2, 1.7, 1.75, 2.35), (6.9, 0.35, face(6.9) - 0.15, face(6.9) + 0.45)], 0.22)
    plate("Accent", [(1.0, 0.5, 2.25, 2.8), (5.2, 0.36, 2.25, 2.8), (6.4, 0.1, face(6.4) + 0.3, face(6.4) + 0.85)], 0.14)
    for s in (-1, 1):
        for t, y in ((1.2, 1.3), (3.4, 1.9)):
            bolt(q, A(t, 2.35, s * y), A.n, 0.36)
        side(q, "Secondary", A, [(1.0, -1.3), (2.8, -1.5), (5.6, -0.2), (4.2, 0.8), (1.0, 0.8)], s * 0.95, s * 1.65, 0.2)
        bolt(q, A(2.3, -0.4, s * 1.65), (0, s, 0), 0.42, "Accent")
        bolt(q, A(4.0, 0.0, s * 1.65), (0, s, 0), 0.3)


def build():
    return make("MilitaryQuadLeg3", thigh, shin, foot)
