"""Phalanx: a high arched spider leg that carries a wall of wide riot shields on posts, with a broad chisel for a tip.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.RiotArchSpiderLeg import *  # noqa: F403

GREY = ("Detail", "Hardware")

GRADE = "Riot"
PLAIN = 9800


def along_thigh(*stations):
    return Blade([(on(t, h).x, on(t, h).z, w, 0.0, lo) for t, h, w, lo in stations], CROWN)


def along_shin(*stations):
    return Blade([(below(t, h).x, below(t, h).z, w, 0.0, lo) for t, h, w, lo in stations], FRONT)


REAR = along_thigh((0.6, 2.2, 2.7, -0.9), (5.8, 4.8, 3.9, -1.2), (11.4, 6.5, 3.9, -1.1))
FORE = along_thigh((9.4, 5.0, 3.7, -0.9), (16.8, 4.9, 4.1, -1.2), (24.9, -0.6, 2.2, -0.7))
KNEECAP = along_shin((-1.0, 3.3, 1.8, -0.8), (2.2, 4.0, 2.5, -1.1), (5.8, 2.5, 1.6, -0.8))
LOWPLATE = along_shin((8.4, 2.3, 1.9, -0.9), (12.8, 3.9, 3.2, -1.3), (17.4, 4.0, 3.0, -1.3), (21.6, 2.4, 1.9, -0.9))


def edge(q, pts, r=0.33):
    """A shield's edge tube: 1.5 studs of yellow, 1 stud of black wrap, and so on."""
    path = pipe(q, "Accent", pts, r, 5, 1)
    lengths = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(lengths)

    def at(left):
        for a, b, d in zip(path, path[1:], lengths):
            if left <= d + 1e-6:
                break
            left -= d
        return a.lerp(b, min(max(left / d, 0), 1)), (b - a).normalized()

    count = max(1, round((total - 1.0) / 2.5))
    gap = (total - (count + 1) * 1.0) / count
    for i in range(count + 1):
        s = i * (1.0 + gap)
        a, b = at(s)[0], at(s + 1.0)[0]
        u = (b - a).normalized() * 0.2
        # the end wraps cap the tube, a little proud of its cut end
        cyl(q, "Primary", a - u if i == 0 else a, b + u if i == count else b, r * 1.6, 5)


def wall(q, b, t0, t1, win=None, stripe=None, bolts=3, rail=True, n=3):
    """One riot shield: a dark frame, a white face, yellow rails down both long edges, a grilled slot and rows of bolts."""
    b.body(q, "Hardware", t0, t1, wide=1.0, lift=-0.35, thick=0.7, n=n)
    b.body(q, "Secondary", t0 + 0.02, t1 - 0.02, wide=0.9, lift=0.12, thick=0.6, n=n)
    span = t1 - t0
    if rail:
        for s in (-1, 1):
            a, z = t0 + span * 0.05, t0 + span * 0.95
            # a point at every bend of the shield, so the edge follows it
            ts = sorted({a, z} | {i / (len(b.s) - 1) for i in range(len(b.s)) if a < i / (len(b.s) - 1) < z})
            edge(q, [b.at(t, 0.0, s * b.get(t)[3] * 0.99) for t in ts])
    if win:
        window(q, b, t0 + span * win[0], t0 + span * win[1], 0.55)
    if stripe is not None:
        t = t0 + span * stripe
        hazard(q, b.frame(t, 0.14), b.get(t)[3] * 1.6, 0.95, 4)
    face_ts = [t0 + 0.02 + (span - 0.04) * j / n for j in range(n + 1)]
    for i in range(bolts):
        t = t0 + span * (i + 0.5) / bolts
        if stripe is not None and abs(t - t0 - span * stripe) < span * 0.1:
            t = t0 + span * (stripe + (0.13 if stripe < 0.5 else -0.13))
        j = max(k for k in range(n) if face_ts[k] <= t)
        u = (t - face_ts[j]) / (face_ts[j + 1] - face_ts[j])
        _, nn, _, w, _, _ = b.get(t)
        for s in (-1, 1):
            p, q_ = (b.at(x, 0.12, s * b.get(x)[3] * 0.7) for x in face_ts[j:j + 2])
            hexb(q, p.lerp(q_, u) + nn * 0.1, nn, 0.34)


def hatch(q, b, t0, t1):
    """A low raised plate with a black slot and four bolts, lying on a shield's face."""
    ts = [t0 + (t1 - t0) * j / 4 for j in range(5)]
    q.loft("Secondary", I4, [[b.at(t, h, y) for y, h in ((-1.15, -0.05), (1.15, -0.05), (0.98, 0.42), (-0.98, 0.42))] for t in ts])
    d = (t1 - t0) * 0.24
    q.loft("Primary", I4, [[b.at(t, h, y) for y, h in ((-0.32, 0.3), (0.32, 0.3), (0.26, 0.58), (-0.26, 0.58))]
                           for t in (t0 + d, (t0 + t1) / 2, t1 - d)])
    for t in (t0 + (t1 - t0) * 0.13, t1 - (t1 - t0) * 0.13):
        n = b.get(t)[1]
        for y in (-0.66, 0.66):
            hexb(q, b.at(t, 0.5, y), n, 0.28)


def post(q, foot_, head, half):
    """A steel post that carries a shield: a foot clamp on the bone, a web and a bolted cross tube under the plate."""
    foot_, head = Vector(foot_), Vector(head)
    u = (head - foot_).normalized()
    bar(q, "Hardware", foot_, head, 0.9, 0.55)
    side_ = u.cross(YY).normalized()
    cyl(q, "Detail", head - YY * half, head + YY * half, 0.45, 8)
    bar(q, "Hardware", foot_ - u * 0.3, foot_ + u * 0.7, 1.35, 1.1)
    for s in (-1, 1):
        cyl(q, "Primary", head + YY * s * (half - 0.5), head + YY * s * (half + 0.2), 0.66, 6)
        hexb(q, foot_.lerp(head, 0.55) + YY * s * 0.9, (0, s, 0), 0.3)
    return side_


def thigh(q):
    bearing(q, HIP, 3.0, 2.2)
    banded(q, HIP, 3.0, 2.2)
    bar(q, "Hardware", on(0.4), on(18.8), 1.15, 0.95)
    for t, h, half in ((4.4, 3.2, 2.6), (10.4, 4.6, 3.0), (16.6, 3.4, 3.0)):
        post(q, on(t, 0.0), on(t, h), half)
    # a truss between the posts, open to the sky
    for a, b_ in ((on(4.6, 0.6), on(10.2, 4.6)), (on(10.6, 4.4), on(16.4, 0.6))):
        bar(q, "Hardware", a, b_, 0.55, 0.36)
        cyl(q, "Detail", a.lerp(b_, 0.5) - YY * 0.85, a.lerp(b_, 0.5) + YY * 0.85, 0.5, 8)
    wall(q, REAR, 0.0, 1.0, win=(0.36, 0.76), stripe=0.17, bolts=2)
    wall(q, FORE, 0.0, 1.0, win=(0.2, 0.52), stripe=0.68, bolts=3, n=4)
    hatch(q, FORE, 0.735, 0.965)  # on the bare face between the warning edge and the front edge
    knuckles(q, REAR.at(0.96, -1.6), 4.0, 0.55)
    knuckles(q, REAR.at(0.02, 0.0), 2.6, 0.45)
    # a tube spine under the shields, so their inner faces are not bare
    for b in (REAR, FORE):
        for s in (-1, 1):
            tube(q, [b.at(t, b.get(t)[5] - 0.2, s * 1.7) for t in (0.14, 0.5, 0.86)], 0.26, (0.5,), ch="Detail")
    backing(q, REAR, (0.14, 0.62, 0.84), GREY)
    backing(q, FORE, (0.3, 0.66, 0.86), GREY)
    for s in (-1, 1):
        tube(q, [on(1.6, -0.6, s * 2.0), on(6.0, -1.3, s * 2.3), on(13.0, -1.2, s * 2.3), on(17.4, -0.2, s * 2.0)], 0.32, (0.22, 0.5, 0.76), ch="Detail")
        guard(q, on(8.6, -1.2, s * 2.4), CLIMB, 4.6, 2.3, s, 0.6, 4, 1)
        ram(q, on(1.0, -2.5, s * 1.4), on(14.8, -2.3, s * 1.4), 0.55)
    for t in (1.0, 14.8):
        bar(q, "Hardware", on(t, 0.0), on(t, -2.6), 1.7, 0.6)
        cyl(q, "Detail", on(t, -2.45, -2.4), on(t, -2.45, 2.4), 0.45, 8)


def shin(q):
    bearing(q, KNEE, 3.3, 2.35)
    banded(q, KNEE, 3.3, 2.35)
    bar(q, "Hardware", KNEE, below(21.6), 0.95, 0.85)
    for t, h, half in ((2.2, 3.0, 2.0), (11.0, 2.2, 1.8), (17.8, 2.6, 2.0)):
        post(q, below(t, 0.0), below(t, h), half)
    wall(q, KNEECAP, 0.0, 1.0, stripe=0.78, bolts=3, n=4)
    window(q, KNEECAP, 0.22, 0.6, 0.55)
    wall(q, LOWPLATE, 0.0, 1.0, win=(0.3, 0.64), stripe=0.82, bolts=3, n=5)
    hazard(q, LOWPLATE.frame(0.14, 0.14), LOWPLATE.get(0.14)[3] * 1.6, 0.95, 4)
    knuckles(q, LOWPLATE.at(0.02, 0.1), 2.6, 0.45)
    backing(q, LOWPLATE, (0.14, 0.5, 0.88), GREY)
    backing(q, KNEECAP, (0.8,), GREY)
    for s in (-1, 1):
        a, c = P(0.9, 11.8, s * 1.55), P(8.5, -1.4, s * 1.55)
        ram(q, a, c, 0.5)
        a, c = P(0.9, 11.8, s * 2.3), P(8.5, -1.4, s * 2.3)
        guard(q, a.lerp(c, 0.56), c - a, 4.8, 2.4, s, 0.7, 4, 1)
        tube(q, [P(0.4, 11.4, s * 2.6), P(3.4, 4.8, s * 2.7), P(7.4, -3.2, s * 2.4), P(10.0, -6.0, s * 2.2)], 0.3, (0.2, 0.45, 0.72), ch="Detail")
    for t in (5.4, 9.8, 14.2, 19.6):
        bar(q, "Detail", below(t - 0.3), below(t + 0.3), 1.25, 1.05)


def foot(q):
    """A broad chisel with a shield on its front."""
    bearing(q, ANKLE, 2.6, 1.75)
    a = P(11.45, -7.2)
    bar(q, "Hardware", ANKLE, a, 1.3, 1.1)
    core = Blade([(11.4, -7.0, 1.7, 1.2, -1.2), (13.1, -12.6, 2.4, 0.95, -0.95), (13.9, -17.4, 2.9, 0.5, -0.5), (14.2, -19.9, 2.9, 0.08, -0.08)], (1, 0, 0.2))
    core.body(q, "Hardware", n=6)
    front = Blade([(12.4, -4.8, 1.5, 0.2, -0.5), (13.8, -9.6, 2.6, 0.55, -0.5), (14.3, -14.8, 2.3, 0.35, -0.5)], (1, 0, 0.2))
    front.body(q, "Secondary", n=4)
    window(q, front, 0.3, 0.64, 0.55)
    hazard(q, front.frame(0.83, 0.05), 4.2, 1.0, 5)
    for s in (-1, 1):
        for t in (0.16, 0.48):
            _, n, _, w, _, _ = front.get(t)
            hexb(q, front.at(t, 0.05, s * w * 0.76), n, 0.3)
        plate(q, "Primary", [(10.5, -4.4), (12.3, -4.6), (13.6, -9.0), (13.2, -11.2), (11.2, -10.0), (10.2, -7.2)], s * 1.5, s * 2.7)
        plate(q, "Accent", [(10.9, -6.4), (12.2, -6.0), (13.0, -9.2), (12.6, -10.0), (11.4, -9.2)], s * 2.55, s * 3.0)
        for x, z in ((11.5, -7.2), (12.3, -9.1)):
            hexb(q, (x, s * 3.0, z), (0, s, 0), 0.34)
    # bolted wear plates on the inner face
    for t, ch in ((0.26, "Detail"), (0.46, "Secondary"), (0.67, "Accent")):
        p, n, d, w, hi, lo = core.get(t)
        at = p + n * (lo - 0.12)
        bar(q, ch, at - d * 0.6, at + d * 0.6, w * 0.72, 0.3)
        for s in (-1, 1):
            hexb(q, at + YY * s * w * 0.45 - n * 0.28, -n, 0.34)
    # bolted wear bars across the chisel
    for t, ch in ((0.62, "Accent"), (0.8, "Detail")):
        p, n, d, w, hi, lo = core.get(t)
        bar(q, ch, p - d * 0.4, p + d * 0.4, w + 0.22, hi + 0.25)
        for s in (-1, 1):
            hexb(q, p + YY * s * (w + 0.2), (0, s, 0), 0.34)


def build():
    return make_leg("RiotArchSpiderLeg3", (thigh, shin, foot))
