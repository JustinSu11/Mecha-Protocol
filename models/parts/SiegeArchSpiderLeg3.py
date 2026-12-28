"""Girder Strider: a thin, high arched spider leg of a riveted I-girder over the arch, a shin of three armor blocks that widen
toward the ground, and a square spike.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SiegeArchSpiderLeg import *  # noqa: F403

GRADE = "Siege"
PLAIN = 9500


def boss(k, at, r=1.45):
    """A great pin through the girder web: a ringed round head with an oxblood cap on each side."""
    for s in (1, -1):
        o = SIDE * s
        pin(k, "Hardware", at, at + o * 1.75, r * 0.78, 10, 0.1)
        pin(k, "Detail", at + o * 1.6, at + o * 2.35, r, 12, 0.18)
        pin(k, "Accent", at + o * 2.25, at + o * 2.75, r * 0.52, 8, 0.12)
        rivet(k, at + o * 2.75, o, r * 0.26, "Detail")


def thigh(k):
    mount(k)
    T = THIGH
    # the girder: a thick upper flange and a lower one, a thin web and posts between
    prism(k, "Hardware", T, [(2.0, 0.2), (19.4, 0.2), (19.4, 3.6), (4.4, 3.6)], -0.55, 0.55, 0.1)
    prism(k, "Secondary", T, [(2.4, 3.2), (21.0, 3.2), (20.4, 4.3), (3.4, 4.3)], -2.5, 2.5, 0.25)
    prism(k, "Primary", T, [(1.2, -0.85), (19.0, -0.85), (19.4, 0.55), (1.8, 0.55)], -2.3, 2.3, 0.25)
    # stepped cover plates on the upper flange, with rivets
    for t0, t1, ch in ((3.8, 8.4, "Primary"), (9.0, 13.8, "Accent"), (14.4, 19.6, "Primary")):
        prism(k, ch, T, [(t0, 4.1), (t1, 4.1), (t1 - 0.4, 4.85), (t0 + 0.4, 4.85)], -1.7, 1.7, 0.14)
        for t in (t0 + 1.0, t1 - 1.0):
            for y in (-0.95, 0.95):
                rivet(k, T(t, 4.85, y), T.n, 0.38, "Accent" if ch == "Primary" else "Detail")
    for s in (1, -1):
        for t in (4.4, 7.4, 10.4, 13.4, 16.4, 19.0):
            rivet(k, T(t, 3.75, s * 2.5), SIDE * s, 0.36)
            rivet(k, T(t - 0.9, -0.15, s * 2.3), SIDE * s, 0.36)
    # two riveted cover plates under the lower flange
    for t0, t1 in ((4.0, 8.8), (11.0, 16.4)):
        prism(k, "Secondary", T, [(t0 + 0.3, -1.3), (t1 - 0.3, -1.3), (t1, -0.7), (t0, -0.7)], -1.5, 1.5, 0.14)
        for t in (t0 + 1.0, t1 - 1.0):
            rivet(k, T(t, -1.3), -T.n, 0.38)
    # posts and pins
    for t in (4.6, 9.0, 13.5, 18.2):
        for s in (1, -1):
            prism(k, "Primary", T, [(t - 0.75, 0.3), (t + 0.75, 0.3), (t + 0.4, 1.2), (t + 0.4, 2.6), (t + 0.75, 3.4), (t - 0.75, 3.4), (t - 0.4, 2.6), (t - 0.4, 1.2)], s * 0.45, s * 1.55, 0.14)
    for t in (6.8, 11.25, 15.85):
        boss(k, T(t, 1.85), 1.4)
    # the end of the girder over the knee, held by a keyed block
    slabs(k, T, 18.6, 21.4, 0.0, 3.4, 1.75, "Primary", "Secondary", rivets=False, c=0.6)
    for s in (1, -1):
        keyblock(k, T, 20.0, 1.7, s * 2.39, 1.6, 1.8)
    # the shock absorber across the inside of the bend
    ram(k, T(1.9, -3.1), T(15.0, -2.6), 0.62)
    for s in (1, -1):
        prism(k, "Primary", T, [(1.0, -0.4), (3.2, -0.4), (2.6, -3.4), (1.3, -3.4)], s * 0.78, s * 1.3, 0.14)
        prism(k, "Primary", T, [(14.0, -0.4), (17.0, -0.4), (15.7, -3.0), (14.4, -3.0)], s * 0.78, s * 1.3, 0.14)
        hose(k, [T(1.4, -0.9, s * 1.8), T(5.5, -1.6, s * 1.8), T(10.5, -1.6, s * 1.8), T(15.5, -1.0, s * 1.9)], 0.3)


def block(k, S, t0, t1, w0, w1, half, outer, under):
    """One armor block of the shin: wider at its lower end, in two layers, with a lip and a keyed block."""
    c0 = 1.0
    prism(k, under, S, [(t0, c0 - w0), (t1, c0 - w1), (t1, c0 + w1), (t0, c0 + w0)], -half, half, 0.3)
    for s in (1, -1):
        prism(k, "Hardware", S, [(t0 + 0.5, c0 - w0 + 0.45), (t1 - 0.5, c0 - w1 + 0.45), (t1 - 0.5, c0 + w1 - 0.45), (t0 + 0.5, c0 + w0 - 0.45)], s * (half - 0.1), s * (half + 0.2), 0.05)
        prism(k, outer, S, [(t0 + 0.35, c0 - w0 + 0.35), (t1 - 0.35, c0 - w1 + 0.35), (t1 - 0.35, c0 + w1 - 0.35), (t0 + 0.35, c0 + w0 - 0.35)], s * (half + 0.16), s * (half + 0.6), 0.16)
        for t, w in ((t0 + 1.0, w0), (t1 - 1.0, w1)):
            for h in (c0 - w + 1.0, c0 + w - 1.0):
                rivet(k, S(t, h, s * (half + 0.6)), SIDE * s, 0.33)
    # the thick lip at the foot of the block
    prism(k, "Accent" if outer == "Primary" else "Primary", S, [(t1 - 1.0, c0 - w1 - 0.3), (t1 + 0.1, c0 - w1 - 0.3), (t1 + 0.1, c0 + w1 + 0.35), (t1 - 1.0, c0 + w1 + 0.35)], -half - 0.25, half + 0.25, 0.2)


def shin(k):
    S = SHIN
    drum(k, KNEE, 3.0, 2.4, "Secondary", 5)
    bar(k, "Hardware", S(0.0, 0.5), S(S.long, 0.4), 0.95, 0.95)
    for i, (t0, t1, w0, w1, half, outer, under) in enumerate(
        ((2.2, 7.4, 1.6, 2.05, 1.35, "Secondary", "Primary"), (8.5, 14.0, 1.95, 2.4, 1.65, "Primary", "Secondary"), (15.1, 20.9, 2.3, 2.75, 1.95, "Secondary", "Primary"))
    ):
        block(k, S, t0, t1, w0, w1, half, outer, under)
        mid = (t0 + t1) / 2 - 0.4
        for s in (1, -1):
            keyblock(k, S, mid, 1.0, s * (half + 0.6), 1.3 + i * 0.2, 1.2 + i * 0.2, 0.4, "Accent" if outer == "Secondary" else "Detail", "Detail" if outer == "Secondary" else "Accent")
        # hatches on the outer and the inner face, so no face of a block is bare
        a, b = t0 + 0.8, t1 - 1.5
        for side_, ch in ((1, "Secondary" if outer == "Primary" else "Primary"), (-1, "Detail" if i == 1 else "Accent" if i == 2 else "Secondary")):
            face_ = lambda t: 1.0 + side_ * (w0 + (w1 - w0) * (t - t0) / (t1 - t0))
            prism(k, ch, S, [(a, face_(a) - side_ * 0.2), (b, face_(b) - side_ * 0.2), (b - 0.3, face_(b - 0.3) + side_ * 0.4), (a + 0.3, face_(a + 0.3) + side_ * 0.4)], -half * 0.6, half * 0.6, 0.14)
            for t in (a + 0.8, b - 0.8):
                rivet(k, S(t, face_(t) + side_ * 0.4), S.n * side_, 0.38, "Accent" if ch != "Accent" else "Detail")
    # collars on the core in the two gaps
    for t in (7.95, 14.55):
        pin(k, "Detail", S(t - 0.3, 0.6), S(t + 0.3, 0.6), 1.4, 10, 0.1)
    for s in (1, -1):
        hose(k, [S(0.9, -1.0, s * 2.0), S(5.0, -1.8, s * 2.2), S(11.0, -2.2, s * 2.3), S(16.0, -2.4, s * 2.3), S(20.0, -0.6, s * 2.2)], 0.3)
    ram(k, S(2.4, -2.7), S(18.4, -3.0), 0.5)
    for t0, t1, h in ((2.6, 4.8, -3.0), (17.2, 19.6, -3.3)):
        prism(k, "Primary", S, [(t0, 0.4), (t1, 0.4), (t1 - 0.5, h), (t0 + 0.5, h)], -0.45, 0.45, 0.12)


def square(k, ch, F, t, half, w):
    """A square collar of the spike, with cut corners."""
    prism(k, ch, F, oct2(t - w / 2, t + w / 2, -half, half, 0.3), -half, half, 0.3)


def foot(k):
    drum(k, ANKLE, 2.7, 1.9, "Primary", 5)
    F = Seg(ANKLE, TIP)
    long = F.long
    # a four-sided spike: a dark square shank in square collars down to a steel point
    bar(k, "Hardware", F(0.4), F(long - 3.2), 0.8, 0.8)
    for t, half, w, ch in ((2.3, 1.7, 1.5, "Secondary"), (4.0, 1.45, 0.7, "Accent"), (5.9, 1.55, 1.4, "Primary"), (8.0, 1.35, 1.0, "Secondary"), (9.8, 1.15, 0.8, "Primary")):
        square(k, ch, F, t, half, w)
    for s in (1, -1):
        rivet(k, F(2.3, 0, s * 1.7), SIDE * s, 0.45)
        rivet(k, F(5.9, 0, s * 1.55), SIDE * s, 0.4, "Detail")
    k.turned("Detail", F(long - 3.6), F(long), [(0, 1.15), (0.2, 0.95), (1, 0.05)], 4)


def build():
    return make("SiegeArchSpiderLeg3", thigh, shin, foot)
