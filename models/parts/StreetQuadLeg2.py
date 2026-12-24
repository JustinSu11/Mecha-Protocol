"""Header Box: a garage-built four-legged mech leg whose blade is a flat-sided tapered box, wide under a thick white lip,
with four polished side pipes down each flank and a grille in front, down to one long spike.

The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270). The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from functools import partial

from kit.tier_street import *  # noqa: F403
from parts.StreetQuadLeg import (
    ANKLE, CUFF, KNEE, MESHES, PAINTS, PLAIN, POINT, SIDE, THIGH, Axis, V, ankle_drum, anline, bolt, collar, cuff,
    drilled, inner_ram, knee_drum, knee_stub, lathe, louvres, make, pipe_, pipetip, plate, rod, solid, steel_point, strip,
    stripes, thigh_base, vband,
)  # fmt: skip
# Square-ended bars: they look the same at this size and keep the far model cheap.
louvres = partial(louvres, square=True)
strip = partial(strip, square=True)
stripes = partial(stripes, square=True)

GRADE = "Street"

# The blade: s studs below the knee along the line to the ankle, n out to the front.
SHIN = Axis((-2.14, 7.88), (13.1, -13.2))
# s, half width to the side, back face, front face.
TUB = ((-6.4, 5.9, 2.2, 8.0), (1.4, 5.5, 2.1, 7.7), (11.5, 4.45, 1.6, 6.5), (23.4, 3.25, 0.8, 4.6))


def size(s):
    """Half width, back and front of the box at s."""
    for (a, *u), (b, *w) in zip(TUB, TUB[1:]):
        if s <= b or b == TUB[-1][0]:
            t = (s - a) / (b - a)
            return [x + (y - x) * t for x, y in zip(u, w)]
    return list(TUB[-1][1:])


def ring_(s, grow=0.0, cut=0.9):
    """A box section with cut corners, `grow` bigger than the tub all round."""
    w, lo, hi = size(s)
    w, lo, hi = w + grow, lo - grow, hi + grow
    return [SHIN(s, n, y) for y, n in ((-w, lo + cut), (-w, hi - cut), (-w + cut, hi), (w - cut, hi), (w, hi - cut), (w, lo + cut), (w - cut, lo), (-w + cut, lo))]


def band(q, ch, s0, s1, grow, lip=0.22):
    knots = [ring_(t[0], grow) for t in TUB if s0 + lip < t[0] < s1 - lip]
    solid(q, ch, [ring_(s0, grow - lip), ring_(s0 + lip, grow), *knots, ring_(s1 - lip, grow), ring_(s1, grow - lip)])


def on_front(s, lift=0.0, y=0.0, half=1.5):
    """A plane on the sloping front face at s: its x goes to the side, its y up the leg. It rests on the face at `half` above
    and below s, so that a long cover does not hover at its ends."""
    at = lambda t: SHIN(t, size(t)[2], y)
    top, low = at(s - half), at(s + half)
    up = (top - low).normalized()
    out = SIDE.cross(up)
    if out.dot(SHIN.n) < 0:
        out = -out
    return face((top + low) / 2 + out * lift, SIDE, up, out)


def on_back(s, lift=0.0, y=0.0):
    at = lambda t: SHIN(t, size(t)[1], y)
    up = (at(s - 1.5) - at(s + 1.5)).normalized()
    out = SIDE.cross(up)
    if out.dot(SHIN.n) > 0:
        out = -out
    return face(at(s) + out * lift, SIDE, up, out)


def shin(q):
    A = SHIN
    knee_drum(q, "Primary", 4.6)
    # The box: a cobalt tub in two halves with the black frame in the gap.
    band(q, "Primary", -6.4, 4.6, 0.0)
    band(q, "Hardware", 3.8, 6.4, -0.55)
    band(q, "Primary", 5.6, 22.8, 0.0)
    band(q, "Accent", 4.6, 5.6, 0.2)
    for y in (-2.4, 2.4):
        collar(q, SHIN(5.1, size(5.1)[2] + 0.2, y), SHIN.n, 0.55, 0.4, "Hardware", 6)

    # The thick lip: white, on a black gasket, with bolts round it; a vented lid and a filler cap on top.
    band(q, "Hardware", -7.0, -6.2, 0.05)
    band(q, "Secondary", -9.7, -6.8, 0.68, 0.4)
    band(q, "Hardware", -9.95, -9.5, 0.0, 0.1)
    w, lo, hi = size(-8.2)
    w, lo, hi = w + 0.68, lo - 0.68, hi + 0.68
    for y in (-4.2, 0.0, 4.2):
        bolt(q, A(-8.25, hi, y), A.n, 0.45)
        bolt(q, A(-8.25, lo, y), -A.n, 0.45)
    for s in (1, -1):
        for n in (lo + 1.6, hi - 1.6):
            bolt(q, A(-8.25, n, s * w), SIDE * s, 0.45)
        louvres(q, face(A(-9.95, 5.1, s * 3.0), A.n, SIDE, -A.d), 4.6, 4.4, 2, "Primary")
    lathe(q, "Accent", A(-10.6, 5.1), A(-9.9, 5.1), [(0, 1.15), (0.7, 1.0), (1, 0.8)], 14)
    lathe(q, "Red", A(-11.0, 5.1), A(-10.5, 5.1), [(0, 0.5), (1, 0.7)], 8)

    # Front: a grille of louvres in the upper half, a striped and drilled cover below.
    for y in (-2.75, 2.75):
        louvres(q, on_front(-1.3, -0.05, y, 4.5), 4.4, 9.0, 5, "Primary")
    f = on_front(-1.3, -0.05, 0.0, 4.5)
    for x in (-0.26, 0.26):
        strip(q, "Secondary", f, x, 0, 0.34, 9.0, 0.0, 0.2)
    f = on_front(14.0, -0.05, 0.0, 7.0)
    plate(q, "Primary", f, 6.4, 14.4, 0.36, outline=[(-2.0, -7.2), (2.0, -7.2), (3.3, 5.6), (2.2, 7.2), (-2.2, 7.2), (-3.3, 5.6)])
    stripes(q, f, 13.2, 0.36, 0.66, 0.44)
    for y in (-4.4, 0.0, 4.4):
        for x in (-1.0, 1.0):
            bolt(q, f @ V(x * (1.75 + y * 0.1), y, 0.36), f.to_3x3() @ V(0, 0, 1), 0.34)
    # A tow bar over the bottom of the grille.
    for s in (1, -1):
        solid(q, "Detail", [[A(s_, n, s * y) for s_, n in ((6.5, size(6.5)[2] - 0.2), (8.0, size(8.0)[2] - 0.2), (7.7, size(7)[2] + 1.0), (6.8, size(7)[2] + 1.0))] for y in (2.9, 3.6)])
    rod(q, "Accent", A(7.25, size(7)[2] + 0.9, -4.1), A(7.25, size(7)[2] + 0.9, 4.1), 0.5, 8)

    # Flanks: a header of four polished pipes out of ports under the lip, into one collector with a heat-tinted tail.
    for s in (1, -1):
        def P(s_, n, off=0.95):
            return A(s_, n, s * (size(s_)[0] + off))

        join = P(12.6, 3.7, 0.9)
        lines = []
        for i, n in enumerate((3.0, 4.6, 6.2)):
            s0 = -3.8 + i * 0.2
            port = P(s0, n, -0.1)
            out = P(s0 + 0.6, n, 1.0)
            path = [port, out, P(s0 + 3.4, n, 1.05), P(8.6 + i * 0.5, 3.5 + i * 0.7, 1.0), join]
            lines.append(pipe_(q, path, 0.6, "Accent", every=0))
            lathe(q, "Detail", port, port + SIDE * s * 0.55, [(0, 1.0), (0.6, 1.0), (1, 0.75)], 8)
            collar(q, P(2.8, n, 1.06), A.d, 0.82, 0.55, "Copper", 6)
        vband(q, join + A.d * 0.4, A.d, 1.15, 0.9, SIDE * s, 10)

        def cross(line, at):
            """Where a pipe passes `at` studs below the knee, and which way it runs there."""
            for a, b in zip(line, line[1:]):
                u, v = (a - A.a).dot(A.d), (b - A.a).dot(A.d)
                if u <= at <= v:
                    return a.lerp(b, (at - u) / (v - u)), (b - a).normalized()
            raise ValueError(at)

        for at in (5.6, 8.8):  # one V-band strap across all three pipes
            spots = [cross(line, at)[0] for line in lines]
            ns = [(p - A.a).dot(A.n) for p in spots]
            off = [p.y * s - size(at)[0] for p in spots]
            lo, hi, far = min(ns) - 0.75, max(ns) + 0.75, max(off)
            for d, ch, grow, k in ((0.42, "Detail", 0.62, 0.0), (0.15, "Hardware", 0.77, 0.15)):
                a0, a1 = lo - k, hi + k
                solid(q, ch, [[A(at + e, n, s * (size(at)[0] + o)) for n, o in ((a0, -0.15 + k), (a0, far + grow - 0.3), (a0 + 0.35, far + grow), (a1 - 0.35, far + grow), (a1, far + grow - 0.3), (a1, -0.15 + k))] for e in (-d, d)])
            for n in (lo + 0.45, hi - 0.45):
                bolt(q, A(at, n, s * (size(at)[0] + far + 0.76)), SIDE * s, 0.3)
        for line in lines:
            p, way = cross(line, 10.6)
            lathe(q, "Copper", p - way * 0.45, p + way * 0.45, [(0, 0.7), (1, 0.7)], 6)
        pipe_(q, [join, P(16.0, 3.3, 0.9), P(19.0, 3.0, 0.9)], 0.95, "Accent", every=0, smooth=2)
        collar(q, P(16.4, 3.28, 0.9), A.d, 1.18, 0.8, "Hardware", 8)
        pipetip(q, P(18.6, 3.0, 0.9), (P(23.0, 2.5, 0.95) - P(18.6, 3.0, 0.9)), 3.6, 1.0)
        for s_ in (8.8, 17.6):  # the hangers
            solid(q, "Hardware", [[A(s_ + d, n, s * (size(s_)[0] + off)) for n, off in ((2.4, -0.2), (4.4, -0.2), (4.0, 0.5), (2.8, 0.5))] for d in (-0.45, 0.45)])
        # the heat shield over the pipes, drilled, and a vent behind the collector
        g = face(A(1.2, 4.6, s * (size(1.2)[0] + 1.5)), A.d, A.n, SIDE * s)
        plate(q, "Accent", g, 4.6, 4.2, 0.24)
        for x in (-1.3, 0.0, 1.3):
            strip(q, "Hardware", g, x, 0, 0.6, 3.0, 0.24, 0.12)
        for s_ in (15.0, 20.6):
            g = face(A(s_, 1.8 if s_ < 18 else 1.5, s * size(s_)[0]), A.d, A.n, SIDE * s)
            strip(q, "Hardware", g, 0, 0, 2.6, 0.7, 0.0, 0.3)
            bolt(q, g @ V(0, 0, 0.3), SIDE * s, 0.28)
        anline(q, [A(6.7, size(6.7)[1] - 0.15, s * 3.3), A(9.0, size(9)[1] - 0.25, s * 3.4), A(15.0, size(15)[1] - 0.25, s * 3.2), A(21.0, size(21)[1] + 0.2, s * 2.6)], 0.3)

    # The back, toward the hip: a dark service panel with ribs below the knee, a striped plate under it.
    f = on_back(-1.6)
    plate(q, "Detail", f, 7.6, 7.0, 0.3)
    for x in (-2.4, 0.0, 2.4):
        strip(q, "Hardware", f, x, 0, 1.2, 5.6, 0.3, 0.14)
    for x in (-3.3, 3.3):
        for y in (-2.9, 2.9):
            bolt(q, f @ V(x, y, 0.3), f.to_3x3() @ V(0, 0, 1), 0.34)
    f = on_back(8.8)
    plate(q, "Hardware", f, 6.6, 7.4, 0.24)
    for x in (-3.0, 3.0):
        strip(q, "Detail", f, x, 0, 0.6, 7.0, 0.24, 0.3)
    for y in (-3.4, 3.4):
        strip(q, "Detail", f, 0, y, 5.4, 0.6, 0.24, 0.3)
    for y in (-1.9, -0.3, 1.3):
        strip(q, "Detail", f, -1.25, y, 2.2, 0.8, 0.24, 0.24)
    n = f.to_3x3() @ V(0, 0, 1)
    rod(q, "Detail", f @ V(1.3, -3.1, 0.75), f @ V(1.3, 0.6, 0.75), 0.62, 8)
    rod(q, "Accent", f @ V(1.3, 0.4, 0.75), f @ V(1.3, 3.0, 0.75), 0.4, 8)
    for y in (-2.9, 0.4, 3.0):
        rod(q, "Accent" if y < 0 else "Hardware", f @ V(1.3, y - 0.3, 0.75), f @ V(1.3, y + 0.3, 0.75), 0.82, 8)
    for x in (-3.0, 3.0):
        for y in (-3.4, 3.4):
            bolt(q, f @ V(x, y, 0.54), n, 0.32)
    f = on_back(17.0)
    drilled(q, f, 4.6, 8.0, [(0, -2.4), (0, 0.0), (0, 2.4)], 0.55, "Primary")
    for x in (-1.5, 1.5):
        strip(q, "Secondary", f, x, 0, 0.5, 6.8, 0.32, 0.16)

    # The ankle end.
    band(q, "Secondary", 22.2, 23.6, 0.22)
    cuff(q, 3.5, 2.3)
    inner_ram(q)
    for s in (1, -1):
        for u, n in ((14.8, -1.9), (16.6, -2.0), (16.2, -0.8)):
            bolt(q, A(u, n, s * 1.35), SIDE * s, 0.34)
        solid(q, "Detail", [[A(u, n, s * y) for u, n in ((14.6, -2.6), (17.2, -2.6), (18.2, size(18)[1] + 0.3), (13.6, size(14)[1] + 0.3))] for y in (0.9, 1.35)])


def thigh(q):
    """One thick wedge, thin at the hip and high at the knee."""
    thigh_base(q)
    A = THIGH  # its n points up
    # u, half width, bottom and top
    W = ((1.6, 2.3, -0.3, 1.5), (7.6, 3.1, 0.0, 3.0), (13.4, 3.6, 0.2, 4.9), (15.0, 3.2, 0.6, 4.2))

    def at(u):
        for (a, *p), (b, *r) in zip(W, W[1:]):
            if u <= b or b == W[-1][0]:
                t = (u - a) / (b - a)
                return [x + (y - x) * t for x, y in zip(p, r)]

    def cut(u, grow=0.0, c=0.6):
        w, lo, hi = at(u)
        w, lo, hi = w + grow, lo - grow, hi + grow
        return [A(u, n, y) for y, n in ((-w, lo), (-w, hi - c), (-w + c, hi), (w - c, hi), (w, hi - c), (w, lo), (w - c, lo - c * 0.5), (-w + c, lo - c * 0.5))]

    solid(q, "Primary", [cut(1.6, -0.2), cut(2.0), cut(7.6), cut(11.6)])
    solid(q, "Hardware", [cut(11.4, -0.45), cut(12.8, -0.45)])
    solid(q, "Primary", [cut(12.6), cut(13.4), cut(15.0, -0.2)])
    solid(q, "Accent", [cut(10.8, -0.1), cut(11.0, 0.25), cut(11.6, 0.25), cut(11.8, -0.1)])
    for u0, u1 in ((2.6, 10.2),):
        top = lambda u: A(u, at(u)[2])
        up = (top(u1) - top(u0)).normalized()
        out = up.cross(-SIDE)
        if out.dot(A.n) < 0:
            out = -out
        f = face((top(u0) + top(u1)) / 2, up, SIDE, out)
        stripes(q, f, 7.4, 0.0, 0.66, 0.44, along_x=True)
        for x in (-3.0, 3.0):
            bolt(q, f @ V(x, -x * 0.53, 0.0), out, 0.32)
    for s in (1, -1):
        near, away = A(4.3, 1.05, s * at(4.3)[0]), A(10.2, 1.45, s * at(10.2)[0])
        along_ = (away - near).normalized()
        out = SIDE * s
        out = (out - along_ * out.dot(along_)).normalized()
        g = face((near + away) / 2 - out * 0.04, along_, out.cross(along_) * s, out)
        louvres(q, g, 6.0, 2.0, 2, "Primary")
        lathe(q, "Accent", A(13.6, 2.4, s * 3.3), A(13.6, 2.4, s * 4.0), [(0, 1.0), (1, 0.8)], 12)
        lathe(q, "Hardware", A(13.6, 2.4, s * 3.9), A(13.6, 2.4, s * 4.15), [(0, 0.45), (1, 0.4)], 6)
        anline(q, [A(0.4, -1.3, s * 1.9), A(3.6, -1.6, s * 2.5), A(9.0, -1.3, s * 3.0), A(13.8, -0.4, s * 2.4)], 0.28)
    knee_stub(q)


def foot(q):
    """One long spike under chrome collars, with a plate in front."""
    ankle_drum(q)
    A = POINT
    lathe(q, "Hardware", A(0.6), A(5.2), [(0, 1.7), (1, 1.4)], 8)
    vband(q, A(2.6), A.d, 1.78, 0.8, SIDE, 10)
    lathe(q, "Secondary", A(3.7), A(4.8), [(0, 1.75), (0.5, 1.95), (1, 1.6)], 14)
    steel_point(q, A, 4.9, 1.4, A.long - 0.1)
    solid(q, "Primary", [[A(u, n, y) for y, n in ((-w, 1.3), (-w, 1.9), (-w + 0.4, 2.3), (w - 0.4, 2.3), (w, 1.9), (w, 1.3))] for u, w in ((0.6, 1.9), (3.0, 1.9), (5.6, 0.8))])
    for y in (-0.55, 0.55):
        solid(q, "Secondary", [[A(u, n, y + d) for u, n in ((0.8, 2.22), (0.8, 2.5), (4.2, 2.5), (4.2, 2.22))] for d in (-0.26, 0.26)])
    for s in (1, -1):
        rod(q, "Accent", A(0.4, -0.7, s * 1.9), A(4.3, -1.0, s * 1.4), 0.45, 8)
        collar(q, A(2.3, -0.85, s * 1.65), A.d, 0.75, 0.8, "Hardware", 8)


def build():
    return make("StreetQuadLeg2", thigh, shin, foot)
