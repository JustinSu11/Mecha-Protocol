"""Long Baton: a high arched spider leg whose thigh is one long riot baton over the knee, with a tall riot shield on the shin.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.RiotArchSpiderLeg import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9800

AXIS = 2.1  # how far above the bone the baton lies


def ring(q, ch, t0, t1, r, sides=12, r1=None):
    spun(q, ch, on(t0, AXIS), on(t1, AXIS), [(0, r - 0.18), (0.14, r), (0.86, r1 or r), (1, (r1 or r) - 0.18)], sides)


def skin(t, a, r):
    """A point on the baton and the way out of it. a = 0 is the top, a right angle is the flank."""
    n = CROWN * math.cos(a) + YY * math.sin(a)
    return on(t, AXIS) + n * r, n


def baton_r(t):
    pts = ((1.8, 2.2), (7.0, 2.45), (16.0, 2.05), (23.6, 1.3), (25.6, 0.8))
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        if t <= b:
            return ra + (rb - ra) * max(t - a, 0) / (b - a)
    return 0.8


def thigh(q):
    bearing(q, HIP, 3.0, 2.2)
    banded(q, HIP, 3.0, 2.2)
    bar(q, "Hardware", on(0.4), on(18.6), 1.1, 0.95)
    spun(q, "Primary", on(1.8, AXIS), on(23.6, AXIS), [(0, 1.8), (0.03, 2.2), (0.24, 2.45), (0.65, 2.05), (1, 1.3)], 12)
    # the grip: a butt cap and ribbed rubber
    ring(q, "Detail", 1.4, 2.4, 2.5)
    for t in (3.3, 4.6, 5.9):
        ring(q, "Hardware", t, t + 0.75, baton_r(t) + 0.3)
    # white guard sleeves between warning collars
    for t0, t1 in ((8.3, 12.2), (15.0, 18.6)):
        ring(q, "Secondary", t0, t1, baton_r(t0) + 0.3, 12, baton_r(t1) + 0.3)
    for t, ch in ((7.2, "Accent"), (12.4, "Accent"), (14.0, "Detail"), (18.8, "Accent"), (21.2, "Detail")):
        r = baton_r(t) + 0.5
        ring(q, ch, t, t + 0.9, r)
        for a in (0.0, 1.57, -1.57):
            at, n = skin(t + 0.45, a, r - 0.06)
            hexb(q, at, n, 0.3, "Hardware" if ch == "Detail" else "Detail")
    # the striking end: a white sleeve and a yellow cap
    ring(q, "Secondary", 22.6, 24.6, 1.5, 12, 1.15)
    spun(q, "Accent", on(24.4, AXIS), on(25.9, AXIS), [(0, 1.2), (0.5, 1.05), (1, 0.35)], 10)
    # black teeth on the collars give the warning edge
    for t in (7.2, 12.4, 18.8):
        r = baton_r(t) + 0.48
        for a in (-0.8, 0.8):
            at, n = skin(t + 0.45, a, r)
            side_ = n.cross(CLIMB).normalized()
            bar_ = [at - CLIMB * 0.5 - side_ * 0.4, at + CLIMB * 0.5 + side_ * 0.2]
            pipe(q, "Primary", bar_, 0.24, 4, 1)
    # vision plates with a grille on the guard sleeves
    for t0, t1 in ((8.9, 11.6), (15.5, 18.1)):
        for s in (-1, 1):
            a0, n = skin(t0, s * 1.35, baton_r(t0) + 0.25)
            a1, _ = skin(t1, s * 1.35, baton_r(t1) + 0.25)
            up = n.cross(CLIMB).normalized()
            q.loft("Primary", I4, [[p + up * x + n * h for x, h in ((-0.8, -0.3), (0.8, -0.3), (0.65, 0.24), (-0.65, 0.24))] for p in (a0, a1)])
            for x in (-0.28, 0.28):
                pipe(q, "Detail", [a0.lerp(a1, 0.1) + up * x + n * 0.3, a0.lerp(a1, 0.9) + up * x + n * 0.3], 0.13, 4, 1)
            for k in (0.2, 0.4, 0.6, 0.8):
                c = a0.lerp(a1, k)
                pipe(q, "Detail", [c - up * 0.62 + n * 0.4, c + up * 0.62 + n * 0.4], 0.12, 4, 1)
    # a raised hatch with a slot and four bolts on the top of each guard sleeve
    for t0, t1 in ((8.3, 12.2), (15.0, 18.6)):
        for ch, x, lo, hi, cut in (("Hardware", 1.35, -0.25, 0.14, 0.35), ("Secondary", 1.15, 0.0, 0.42, 0.55)):
            q.loft(ch, I4, [[skin(t, 0.0, baton_r(t) + 0.3)[0] + YY * y + CROWN * h for y, h in ((-x, lo - 0.25), (x, lo - 0.25), (x - 0.2, hi), (-x + 0.2, hi))] for t in (t0 + cut, t1 - cut)])
        a, b_ = (skin(t, 0.0, baton_r(t) + 0.3)[0] + CROWN * 0.44 for t in (t0 + 1.3, t1 - 1.3))
        bar(q, "Primary", a, b_, 0.3, 0.2)
        for t in (t0 + 0.95, t1 - 0.95):
            for y in (-0.68, 0.68):
                hexb(q, skin(t, 0.0, baton_r(t) + 0.3)[0] + CROWN * 0.42 + YY * y, CROWN, 0.3, "Detail")
    for s in (-1, 1):
        # ram bars along both flanks, on bolted lugs
        tube(q, [on(3.0, 0.0, s * 2.4), on(6.0, 0.3, s * 3.05), on(14.0, 0.5, s * 2.85), on(20.4, 1.4, s * 2.0)], 0.34, (0.25, 0.5, 0.75))
        guard(q, on(8.6, -1.3, s * 2.3), CLIMB, 5.0, 2.4, s, 0.6, 4, 1)
        ram(q, on(1.0, -2.5, s * 1.4), on(14.8, -2.3, s * 1.4), 0.55)
    for t in (1.0, 14.8):
        bar(q, "Hardware", on(t, 0.0), on(t, -2.6), 1.7, 0.6)
        cyl(q, "Detail", on(t, -2.45, -2.4), on(t, -2.45, 2.4), 0.45, 8)
    for t in (5.2, 13.2, 20.0):
        bar(q, "Accent", on(t - 0.35, -0.1), on(t + 0.35, -0.1), 1.45, 1.2)


SHIELD = Blade([(3.6, 17.8, 1.2, 0.5, -0.4), (6.4, 10.6, 2.9, 1.25, -0.6), (9.9, 1.8, 2.9, 1.35, -0.65), (12.8, -7.4, 1.9, 0.95, -0.55)], LOW)


def shin(q):
    b = SHIELD
    bearing(q, KNEE, 3.3, 2.35)
    banded(q, KNEE, 3.3, 2.35)
    bar(q, "Hardware", KNEE, below(21.6), 0.95, 0.85)
    bar(q, "Hardware", KNEE, P(5.6, 13.4), 1.5, 0.75)
    bar(q, "Hardware", below(9.8), P(9.4, 3.0), 1.3, 0.8)
    bar(q, "Hardware", below(18.6), P(12.0, -4.6), 1.3, 0.8)
    b.body(q, "Hardware", 0.03, 0.97, wide=0.82, lift=-0.5, n=5)
    # one tall riot shield in two hinged halves
    shield(q, b, 0.03, 0.51, bolts=3)
    shield(q, b, 0.54, 0.99, bolts=3)
    window(q, b, 0.17, 0.41, 0.66)
    for t, w in ((0.115, 1.6), (0.47, 2.3)):
        hazard(q, b.frame(t, 0.14), b.get(t)[3] * 1.9, 0.95, 4)
    # lower half: a black spine with yellow lamp housings and a warning edge
    b.body(q, "Primary", 0.6, 0.86, wide=0.36, lift=0.3, thick=0.4, n=2, c=0.2)
    for t in (0.645, 0.735, 0.825):
        b.body(q, "Accent", t - 0.022, t + 0.022, wide=0.52, lift=0.48, thick=0.4, n=1, c=0.15)
        _, n, _, w, _, _ = b.get(t)
        for s in (-1, 1):
            hexb(q, b.at(t, 0.1, s * w * 0.66), n, 0.34)
    hazard(q, b.frame(0.925, 0.14), b.get(0.925)[3] * 1.9, 0.95, 4)
    backing(q, b, (0.1, 0.3, 0.47, 0.67, 0.86))
    for s in (-1, 1):
        for t0, t1 in ((0.14, 0.45), (0.62, 0.9)):
            y = b.flank(q, "Primary", t0, t1, 0.0, 0.86, s, 0.06, 0.6)
            y = b.flank(q, "Accent", t0 + 0.07, t1 - 0.07, 0.22, 0.66, s, 0.3)
            b.bolts(q, (t0 + 0.035, t1 - 0.035), (0.45,), s, y)
        ram(q, P(0.9, 11.8, s * 1.55), P(8.5, -1.4, s * 1.55), 0.45)
        a, c = P(0.9, 11.8, s * 2.3), P(8.5, -1.4, s * 2.3)
        guard(q, a.lerp(c, 0.56), c - a, 4.6, 2.2, s, 0.7, 4, 1)
        tube(q, [P(0.4, 11.4, s * 2.6), P(3.4, 4.8, s * 2.7), P(7.4, -3.2, s * 2.4), P(10.0, -6.0, s * 2.2)], 0.28, (0.2, 0.45, 0.72))
    for t in (5.4, 9.8, 14.2, 18.6):
        bar(q, "Detail", below(t - 0.3), below(t + 0.3), 1.25, 1.05)


def band(q, ch, b, t0, t1, out):
    """A closed collar with the blade's own section, `out` larger all round."""
    ts = sorted({t0, t1} | {i / (len(b.s) - 1) for i in range(len(b.s)) if t0 < i / (len(b.s) - 1) < t1})
    rings = []
    for t in ts:
        p, n, _, w, hi, lo = b.get(t)
        w, hi, lo, c = w + out, hi + out, lo - out, 0.4
        sec = [(-w, lo + c), (-w, hi - c), (-w + c, hi), (w - c, hi), (w, hi - c), (w, lo + c), (w - c, lo), (-w + c, lo)]
        rings.append([p + YY * y + n * h for y, h in sec])
    q.loft(ch, I4, rings)


def foot(q):
    """A hook that bends inward into the ground."""
    bearing(q, ANKLE, 2.4, 1.75)
    a, mid, tip = P(11.5, -7.2), P(13.6, -13.2), P(14.0, -19.95)
    bar(q, "Hardware", ANKLE, a, 1.3, 1.1)
    claw = Blade([(11.4, -6.8, 1.3, 1.1, -1.1), (13.2, -11.4, 1.4, 1.5, -1.45), (14.1, -15.6, 0.95, 0.95, -0.95), (14.0, -19.9, 0.12, 0.08, -0.08)], (1, 0, 0.2))
    claw.body(q, "Hardware", n=6)
    for t, ch in ((0.14, "Detail"), (0.34, "Secondary")):
        p, n, d, w, hi, lo = claw.get(t)
        at = p + n * (lo - 0.12)
        bar(q, ch, at - d * 0.6, at + d * 0.6, w * 0.7, 0.3)
        for s in (-1, 1):
            hexb(q, at + YY * s * w * 0.42 - n * 0.28, -n, 0.34)
    front = Blade([(12.3, -4.6, 1.2, 0.2, -0.5), (14.0, -9.4, 1.7, 0.45, -0.5), (14.4, -12.6, 1.4, 0.35, -0.45)], (1, 0, 0.2))
    front.body(q, "Secondary", n=4)
    hazard(q, front.frame(0.5, 0.05), 2.7, 0.9, 3)
    window(q, front, 0.66, 0.96, 0.5)
    for s in (-1, 1):
        for t in (0.14, 0.34):
            _, n, _, w, _, _ = front.get(t)
            hexb(q, front.at(t, 0.05, s * w * 0.65), n, 0.3)
        plate(q, "Primary", [(10.5, -4.4), (12.3, -4.6), (13.8, -9.0), (13.2, -11.2), (11.2, -10.0), (10.2, -7.2)], s * 1.3, s * 2.4)
        plate(q, "Secondary", [(10.8, -5.6), (12.0, -5.6), (13.1, -9.2), (12.7, -10.0), (11.4, -9.2), (10.8, -7.2)], s * 2.25, s * 2.75)
        for x, z in ((11.3, -8.2), (12.4, -9.3)):
            hexb(q, (x, s * 2.75, z), (0, s, 0), 0.34)
    for t0, t1, ch in ((0.52, 0.6, "Accent"), (0.615, 0.695, "Primary"), (0.71, 0.79, "Accent")):
        band(q, ch, claw, t0, t1, 0.25 if ch == "Accent" else 0.18)


def build():
    return make_leg("RiotArchSpiderLeg2", (thigh, shin, foot))
