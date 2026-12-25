"""Drainpipe: two odd lengths of torn drainpipe, mustard and rust, lashed side by side into a high arch over a thin shin and a ribbed stake.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.JunkArchSpiderLeg import *  # noqa: F403
from parts.JunkArchSpiderLeg import ANKLE, CROWN, I4, KNEE, SHIN, TIP, YY, P

GRADE = "Junk"
PLAIN = 9600

LOWOUT = Vector((1, 0, 0.45))


class Tube:
    """A length of pipe along a curve, and its radius along it."""

    def __init__(self, points, radii, up=CROWN):
        self.h = Horn(points, [(r, r) for r in radii], up)

    def at(self, t, a, dr=0.0):
        """a is the angle around the pipe: 0 on top, a quarter turn toward y."""
        r = self.h.ab(t)[0] + dr
        return self.h.c(t) + YY * math.sin(a) * r + self.h.n(t) * math.cos(a) * r

    def out(self, t, a):
        return (self.at(t, a, 1.0) - self.at(t, a)).normalized()

    def skin(self, t0, t1, a0, a1, lift=0.0, dr=0.0):
        def f(u, v):
            return self.at(t0 + (t1 - t0) * v, a0 + (a1 - a0) * u, dr + lift * v)

        return f


def bolt_on(q, t_, t, a, dr=0.3, r=0.45):
    hexb(q, t_.at(t, a, dr), t_.out(t, a), r)


def collar(q, tube, t, ch="Secondary", w=0.65, extra=0.6):
    """A fat flanged coupling round a pipe, with two bolted ears."""
    c, d, r = tube.h.c(t), tube.h.along(t), tube.h.ab(t)[0] + extra
    spun(q, ch, c - d * w, c + d * w, [(0, r - 0.2), (0.2, r), (0.8, r), (1, r - 0.2)], 8)
    for a in (1.45, -1.45):
        bolt_on(q, tube, t, a, extra - 0.05, 0.5)


def lap(q, tube, t0, t1, ch, seed, gap=0.0, holes=()):
    """One length of the pipe's torn skin, open along a seam underneath, its far end flared over the next one."""
    a0, a1 = -math.pi * 0.96 + gap, math.pi * 0.96
    f = tube.skin(t0, t1, a0, a1, lift=0.3)
    torn(q, ch, f, 7, 2, 0.34, holes=holes, jag=0.3, seed=seed)
    for u in (0.16, 0.5, 0.84):
        hexb(q, f(u, 0.2), tube.out(t0 + (t1 - t0) * 0.2, a0 + (a1 - a0) * u), 0.42)


def pipe_patch(q, tube, t, a, ch, seed, long=0.1, wide=0.9):
    """A crooked piece of another sheet bent round the pipe."""
    f = tube.skin(t - long / 2, t + long / 2, a - wide / 2, a + wide / 2, dr=0.42)
    torn(q, ch, f, 2, 2, 0.3, jag=0.34, seed=seed)
    weld(q, [f(0.02, 0.05), f(0.0, 0.5), f(0.05, 0.95), f(0.55, 1.0)], 0.22)
    hexb(q, f(0.74, 0.7) + tube.out(t, a) * 0.15, tube.out(t, a), 0.45)


BIG = Tube([on(1.6, 1.3, -2.1), on(9, 3.3, -2.1), on(18.5, 3.3, -2.1), on(23.6, 0.4, -2.1)], [1.8, 1.95, 1.95, 1.75])
SMALL_ = Tube([on(1.6, 1.0, 2.2), on(8, 3.0, 2.2), on(13, 3.3, 2.2), on(17.8, 1.6, 2.2)], [1.45, 1.6, 1.6, 1.45])


def thigh(q):
    mount(q, "Secondary")
    bar(q, "Hardware", on(0.5, 0), on(10.0, 1.4), 1.4, 1.0)
    for tube in (BIG, SMALL_):
        path = [tube.h.c(i / 8) for i in range(9)]
        pipe(q, "Hardware", path, lambda s, tube=tube: tube.h.ab(s)[0] * 0.8, 8, 1)
    # the long mustard pipe, one length gone so the thin pipe inside shows
    lap(q, BIG, 0.02, 0.29, "Accent", 3)
    lap(q, BIG, 0.27, 0.52, "Accent", 4, holes=[(0.3, 0.5, 0.13)])
    lap(q, BIG, 0.5, 0.76, "Accent", 5, gap=2.0)
    lap(q, BIG, 0.74, 0.98, "Accent", 6)
    # the shorter rust one
    lap(q, SMALL_, 0.02, 0.34, "Primary", 13)
    lap(q, SMALL_, 0.32, 0.66, "Primary", 14, holes=[(0.66, 0.55, 0.13)])
    lap(q, SMALL_, 0.64, 0.97, "Primary", 15)
    for tube, ts in ((BIG, (0.035, 0.51, 0.965)), (SMALL_, (0.035, 0.65, 0.95))):
        for t in ts:
            collar(q, tube, t)
    for tube, t, a, ch, seed in (
        (BIG, 0.14, -0.7, "Primary", 21), (BIG, 0.39, -1.5, "Secondary", 22), (BIG, 0.86, -0.8, "Primary", 23), (BIG, 0.68, -1.2, "Detail", 24), (BIG, 0.16, 0.5, "Secondary", 25),
        (SMALL_, 0.17, 1.2, "Accent", 26), (SMALL_, 0.5, 0.9, "Secondary", 27), (SMALL_, 0.8, 1.4, "Accent", 28), (SMALL_, 0.22, -0.1, "Detail", 29), (BIG, 0.62, 0.1, "Secondary", 30),
    ):
        pipe_patch(q, tube, t, a, ch, seed)
    # a blue hoop halfway round both pipes, and more crooked sheets on their long faces
    collar(q, BIG, 0.395, "Secondary", 0.45, 0.6)
    collar(q, SMALL_, 0.56, "Secondary", 0.45, 0.55)
    bar(q, "Secondary", BIG.at(0.395, 1.1, 0.5), SMALL_.at(0.56, -1.1, 0.5), 0.8, 0.4)
    pipe_patch(q, BIG, 0.325, 0.75, "Primary", 31, 0.09, 1.0)
    pipe_patch(q, BIG, 0.455, 0.35, "Detail", 32, 0.07, 0.8)
    pipe_patch(q, BIG, 0.11, 1.05, "Primary", 33, 0.08, 0.85)
    pipe_patch(q, SMALL_, 0.38, 0.8, "Accent", 34, 0.1, 0.9)
    # the open length: bent wire bar over the gap
    a = -math.pi * 0.96
    rod(q, [BIG.at(t, a + d, 0.35) for t, d in ((0.51, 0.1), (0.63, 1.6), (0.75, 0.2))], 0.32, "Detail", "Secondary", 2.4)
    # the end of the long pipe: a bent spout with a ragged lip
    c, d = BIG.h.c(0.97), BIG.h.along(0.97)
    cyl(q, "Primary", c, c + d * 1.6, 1.5, 9)
    cyl(q, "Detail", c + d * 1.4, c + d * 1.9, 1.75, 9)
    cyl(q, "Hardware", c + d * 1.7, c + d * 2.0, 1.2, 9)
    c, d = SMALL_.h.c(0.97), SMALL_.h.along(0.97)
    cyl(q, "Detail", c, c + d * 0.9, 1.3, 9)
    hexb(q, c + d * 0.9, d, 0.8, "Accent")
    # two saddles that lash both pipes to the bone
    for t in (5.2, 13.6):
        bar(q, "Hardware", on(t, 0.3), on(t, 3.1), 0.9, 0.7)
        bar(q, "Detail", on(t, 2.4, -3.9), on(t, 2.4, 3.7), 0.55, 0.4)
        for y in (-3.95, 3.75):
            hexb(q, on(t, 2.4, y), (0, 1 if y > 0 else -1, 0), 0.6)
    # under the bone: two odd rams and cables
    for s, ch in ((-1, "Primary"), (1, "Accent")):
        ram(q, on(1.4, -2.0, s * 1.35), on(14.8, -0.9, s * 1.35), 0.66, ch)
        rod(q, [on(0.8, -0.8, s * 2.7), on(5.5, -1.8, s * 3.1), on(11.0, -0.8, s * 3.2), on(15.6, 0.5, s * 2.6)], 0.32, "Hardware", "Detail", 3.0)
    bar(q, "Detail", on(1.6, -0.3), on(1.6, -2.5), 2.1, 0.45)
    bar(q, "Detail", on(14.8, 1.6), on(14.8, -1.3), 2.1, 0.5)


BLADE = Horn([low(8.6, 1.0), low(13, 2.1), low(17.6, 2.1), low(21.4, 1.2)], [(1.8, 1.1), (2.8, 2.0), (2.7, 2.0), (1.7, 1.4)], LOWOUT)
GUARD = Horn([low(-1.6, 2.0), low(2.2, 2.7), low(6.0, 1.5)], [(1.8, 0.9), (2.5, 1.4), (1.5, 0.9)], LOWOUT)


def shin(q):
    drum(q, KNEE, 3.9, 2.15, "Accent")
    bar(q, "Hardware", KNEE, ANKLE, 1.0, 0.85)
    for t, ch in ((3.4, "Detail"), (7.4, "Secondary"), (13.0, "Detail"), (18.6, "Detail")):
        bar(q, ch, low(t - 0.4), low(t + 0.4), 1.35, 1.15)
        for s in (-1, 1):
            hexb(q, low(t, 0, s * 1.35), (0, s, 0), 0.45)
    # the knee guard: a short split length
    h = GUARD
    h.core(q, (0.3, 0.7), t0=0.05, t1=0.95, n=4)
    plates(q, h, ((0.0, 0.54, "Primary", "Accent", "Primary"), (0.48, 1.0, "Secondary", "Primary", "Secondary")), seed=60)
    bar(q, "Hardware", low(1.6), h.at(0.45, 0, -0.5), 1.3, 0.7)
    # the lower half: a broad plate from two lengths of pipe
    h = BLADE
    h.core(q, (0.22, 0.45, 0.68, 0.88), t0=0.03, t1=0.97)
    plates(q, h, ((0.0, 0.37, "Primary", "Primary", "Secondary"), (0.33, 0.69, "Accent", "Primary", "Primary"), (0.65, 1.0, "Primary", "Accent", "Accent")), gone=((1, -1), (2, 1)), seed=70, t_holes=(2,))
    # the last far flank, a little thicker, so that the backs of its bolts don't lie in its inner face
    sheet(q, h.flank(1, 0.65, 1.0, -0.86, 0.56, lift=0.34, dy=-0.04), "Accent", 4, 3, 95, YY, holes=[(0.66, 0.36, 0.15)], th=0.42)
    f = h.flank(-1, 0.33, 0.69, -0.86, 0.56, lift=0.34, dy=0.05)
    rod(q, [f(0.0, 0.1), f(0.5, 0.85), f(1.0, 0.15)], 0.34, "Detail", "Accent", 2.4)
    rod(q, [f(0.05, 0.9), f(0.95, 0.1)], 0.34, "Secondary", "Hardware", 2.4)
    for t in (0.14, 0.82):
        bar(q, "Hardware", low(8.6 + t * 12.8), h.at(t, 0, -0.5), 1.3, 0.6)
    for t0, t1, s, ch, u in ((0.0, 0.37, -1, "Accent", 0.55), (0.33, 0.69, 1, "Secondary", 0.5), (0.65, 1.0, -1, "Secondary", 0.4)):
        f = h.flank(s, t0, t1, -0.86, 0.56, lift=0.34, dy=-0.04)
        patch_on(q, f, ch, u, 0.52, 0.46, 0.55, YY * s, 80 + int(t0 * 20) + s)
    patch_on(q, h.roof(0.33, 0.69, lift=0.5, grow=0.16), "Secondary", 0.55, 0.5, 0.55, 0.45, h.n(0.5), 91)
    patch_on(q, h.roof(0.0, 0.37, lift=0.5, grow=0.16), "Accent", 0.45, 0.55, 0.55, 0.45, h.n(0.18), 92, 0.3, False)
    patch_on(q, h.roof(0.65, 1.0, lift=0.5, grow=0.16), "Detail", 0.55, 0.45, 0.5, 0.42, h.n(0.82), 93, 0.3, False)
    patch_on(q, GUARD.roof(0.0, 0.54, lift=0.5, grow=0.16), "Detail", 0.5, 0.5, 0.55, 0.5, GUARD.n(0.25), 94, 0.3, False)
    patch_on(q, GUARD.roof(0.48, 1.0, lift=0.5, grow=0.16), "Accent", 0.52, 0.55, 0.55, 0.42, GUARD.n(0.76), 97)
    strap_round(q, h, 0.34, "Hardware", 0.55, -0.75, 0.45, 0.75)
    strap_round(q, h, 0.88, "Detail", 0.45, -0.7, 0.35, 0.7)
    wrap(q, h, 0.6, 2, 0.6)
    # a thin downpipe from the guard into the plate, clamped to the bone
    for s, ch in ((-1, "Secondary"), (1, "Accent")):
        rod(q, [low(3.0, 1.2, s * 1.7), low(6.5, 2.4, s * 1.9), low(9.6, 1.6, s * 1.7)], 0.55, ch, "Detail", 2.4)
    # inside the bend: two odd rams and a cable
    for s, ch in ((-1, "Accent"), (1, "Primary")):
        ram(q, low(1.6, -2.1, s * 1.35), low(15.4, -1.7, s * 1.35), 0.62, ch)
    for t in (1.6, 15.4):
        bar(q, "Detail", low(t, 0.3), low(t, -2.4), 2.0, 0.45)
    rod(q, [low(1.0, -0.6, -2.7), low(6.0, -3.0, -2.2), low(12.0, -3.0, -1.8), low(18.0, -0.6, -1.5)], 0.32, "Hardware", "Detail", 3.0)


def foot(q):
    """A ribbed stake, as of a pile driver."""
    drum(q, ANKLE, 2.3, 1.7, "Primary", False, 3)
    d = (TIP - ANKLE).normalized()
    long = (TIP - ANKLE).length
    spun(q, "Hardware", ANKLE, TIP, [(0.03, 1.2), (0.62, 1.35), (0.97, 0.3), (1, 0.1)], 9)
    for i, ch in enumerate(("Detail", "Accent", "Detail")):
        a = ANKLE + d * long * (0.17 + i * 0.17)
        cyl(q, ch, a, a + d * 1.25, 1.75, 10)
    a = ANKLE + d * long * 0.72
    cyl(q, "Detail", a, a + d * 0.45, 1.2, 8)
    out = Horn([P(12.3, -6.8), P(13.3, -9.0), P(13.95, -12.0)], [(1.7, 0.6), (2.0, 0.75), (1.3, 0.5)], (1, 0, 0.3))
    sheet(q, out.roof(0.0, 0.95, dh=0.1), "Primary", 4, 3, 101, out.n(0.4), jag=0.3, bolts=((0.22, 0.22), (0.78, 0.22), (0.5, 0.75)))
    patch_on(q, out.roof(0.0, 0.95, dh=0.1), "Accent", 0.5, 0.5, 0.6, 0.35, out.n(0.4), 102, 0.28, False)
    for s in (-1, 1):
        f = Horn([P(11.0, -7.2), P(11.9, -9.4), P(12.6, -11.8)], [(1.9, 1.1), (1.9, 1.0), (1.4, 0.7)], (1, 0, 0.35)).flank(s, 0.0, 0.95, -0.85, 0.8)
        sheet(q, f, "Secondary" if s < 0 else "Accent", 3, 2, 104 + s, YY * s, jag=0.35, bolts=((0.25, 0.4), (0.7, 0.55)))
    ram(q, P(9.3, -5.2), P(11.2, -11.0), 0.55, "Primary")


def build():
    return make("JunkArchSpiderLeg2", (thigh, shin, foot))
