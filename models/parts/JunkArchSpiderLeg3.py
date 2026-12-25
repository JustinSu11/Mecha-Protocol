"""Trolley Strider: a high arch of bent trolley bars and torn wire basket in yellow box clamps, a shin of four hung plates, and two prongs.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.JunkArchSpiderLeg import *  # noqa: F403
from parts.JunkArchSpiderLeg import ANKLE, CLIMB, CROWN, KNEE, TIP, YY, P

GRADE = "Junk"
PLAIN = 9600

LOWOUT = Vector((1, 0, 0.45))


def cage_bar(y, h_bot, h_top, upper):
    """The line of one of the four long bars."""
    if upper:
        return curve([on(t, h, y) for t, h in ((0.9, 1.8), (9, h_top), (17.4, h_top * 0.9), (22.6, 0.6))], 4)
    return curve([on(t, h, y) for t, h in ((0.9, h_bot - 0.4), (9, h_bot), (17.4, h_bot), (19.4, h_bot + 0.6))], 3)


def near(path, t):
    """The point of a bar that is t studs along the bone."""
    for a, b in zip(path, path[1:]):
        u, v = (a - HIP_).dot(CLIMB), (b - HIP_).dot(CLIMB)
        if u <= t <= v:
            return a.lerp(b, (t - u) / max(v - u, 1e-6))
    return path[0] if t < (path[0] - HIP_).dot(CLIMB) else path[-1]


HIP_ = P(-12.8, 0)


def box_clamp(q, t, top, half, ch="Accent"):
    """A square frame bolted round all four bars."""
    c = [on(t, -0.7, -half), on(t, -0.7, half), on(t, top, half), on(t, top, -half)]
    for a, b in zip(c, c[1:] + c[:1]):
        u = (b - a).normalized()
        s = u.cross(CLIMB).normalized()
        w, d = 0.55, 0.62
        q.loft(ch, I4_, [[p + CLIMB * i + s * j for i, j in ((-w, -d), (w, -d), (w, d), (-w, d))] for p in (a - u * 0.55, b + u * 0.55)])
    for p in c:
        y = 1 if (p - HIP_).y > 0 else -1
        hexb(q, p + YY * y * 0.55, (0, y, 0), 0.55, "Hardware")
    hexb(q, on(t, top + 0.6, 0), CROWN, 0.6)


I4_ = Matrix.Identity(4)


def wheel_(q, at, r=1.5):
    """A trolley caster: a black tyre on a painted hub."""
    cyl(q, "Hardware", at - YY * 0.6, at + YY * 0.6, r, 10)
    cyl(q, "Accent", at - YY * 0.8, at + YY * 0.8, r * 0.5, 7)
    for s in (-1, 1):
        hexb(q, at + YY * s * 0.8, (0, s, 0), r * 0.3)


def thigh(q):
    mount(q, "Accent")
    bar(q, "Hardware", on(0.5, 0), on(11.0, 1.2), 1.4, 1.0)
    bars = {}
    for y, upper, ch in ((2.6, True, "Detail"), (-2.6, True, "Secondary"), (2.8, False, "Primary"), (-2.8, False, "Detail")):
        path = cage_bar(y, 0.1, 4.3, upper)
        bars[y, upper] = path
        pipe(q, ch, path, 0.72, 6, 1)
        for e, n in ((path[0], path[1]), (path[-1], path[-2])):
            d = (n - e).normalized()
            cyl(q, "Detail", e - d * 0.3, e + d * 0.8, 0.95, 7)
    # sleeves and welds between the frames
    for t in (6.2, 13.2, 19.6):
        for key, path in bars.items():
            if not key[1] and t > 19:
                continue
            a, b = near(path, t - 0.35), near(path, t + 0.35)
            cyl(q, "Hardware" if key[1] else "Detail", a, b, 1.0, 7)
    for t, top in ((3.2, 3.3), (9.8, 4.5), (16.6, 4.3)):
        box_clamp(q, t, top, 3.05)
    # the dark inside: a cross tube in each bay and a box along the bone
    for t in (6.0, 13.0):
        cyl(q, "Hardware", on(t, 0.3, -2.8), on(t, 0.3, 2.8), 0.55, 6)
    bar(q, "Hardware", on(4.0, 1.9), on(16.0, 2.2), 0.75, 0.6)
    for t in (5.0, 7.6, 11.6, 14.4):
        bar(q, "Detail", on(t - 0.25, 1.9 + (t - 4) * 0.025), on(t + 0.25, 1.9 + (t - 4) * 0.025), 1.0, 0.85)
    for t in (5.4, 12.0):
        bar(q, "Hardware", on(t, 0.4), on(t, 2.2), 0.7, 0.5)
    # the wire basket on the flanks, some wires snapped
    for s, gone in ((-1, (7,)), (1, (2, 3))):
        top, bot = bars[s * 2.6, True], bars[s * 2.8, False]
        for i, t in enumerate((4.8, 6.6, 8.4, 11.4, 13.4, 15.2, 18.0, 20.0)):
            a, b = near(bot, t), near(top, t + (0.8 if i % 2 else 0.3))
            if i in gone:
                rod(q, [a, a.lerp(b, 0.45) + YY * s * 0.7 + CLIMB * 0.5], 0.3, "Detail", "Hardware", 9)
                continue
            pipe(q, "Detail", [a, b], 0.3, 4, 1)
        for t0, t1 in ((4.0, 8.8), (10.8, 15.6)):
            a, b = near(bot, t0).lerp(near(top, t0), 0.55), near(bot, t1).lerp(near(top, t1), 0.55)
            pipe(q, "Hardware", [a, b], 0.3, 4, 1)

    # torn sheets wired into the basket
    def panel(s, t0, t1, ch, seed, v0, v1, holes=()):
        top, bot = bars[s * 2.6, True], bars[s * 2.8, False]

        def f(u, v):
            t = t0 + (t1 - t0) * u
            return near(bot, t).lerp(near(top, t), v0 + (v1 - v0) * v) + YY * s * 0.55

        sheet(q, f, ch, 4, 3, seed, YY * s, holes=holes, jag=0.34, bolts=((0.16, 0.2), (0.84, 0.75)))
        return f

    for s, t0, t1, ch, ch2, v0, v1, seed in ((-1, 3.6, 9.4, "Primary", "Secondary", 0.0, 0.66, 3), (-1, 13.4, 19.0, "Secondary", "Accent", 0.05, 0.68, 4), (1, 9.8, 16.2, "Secondary", "Primary", 0.02, 0.66, 5), (1, 1.6, 5.4, "Primary", "Detail", 0.0, 0.66, 6)):
        f = panel(s, t0, t1, ch, seed, v0, v1)
        patch_on(q, f, ch2, 0.55, 0.48, 0.44, 0.62, YY * s, seed + 20, 0.3)
    # a torn lid over one bay
    def lid(u, v):
        t = 10.6 + 5.2 * v
        return on(t, 5.35 - 0.3 * v - 0.6 * (2 * u - 1) ** 2, -2.5 + 5.0 * u)

    sheet(q, lid, "Primary", 4, 4, 7, CROWN, holes=[(0.7, 0.35, 0.15)])
    patch_on(q, lid, "Accent", 0.35, 0.6, 0.45, 0.4, CROWN, 27)
    # a loose hose snaking through, and a caster left on the far end
    rod(q, [on(1.0, -1.6, 0.6), on(6.5, -1.3, 1.6), on(12.0, -1.9, -1.2), on(18.4, -0.6, -0.8)], 0.52, "Hardware", "Accent", 2.9)
    end = on(22.9, 0.5)
    for s in (-1, 1):
        bar(q, "Detail", on(21.4, 1.4, s * 1.0), end + YY * s * 1.0, 0.3, 0.55)
    bar(q, "Hardware", on(21.6, 1.3, -2.8), on(21.6, 1.3, 2.8), 0.5, 0.4)
    wheel_(q, end, 1.4)
    # under the bone: two odd rams
    for s, ch in ((-1, "Primary"), (1, "Secondary")):
        ram(q, on(1.4, -2.2, s * 1.35), on(14.8, -1.5, s * 1.35), 0.64, ch)
    bar(q, "Detail", on(1.6, -0.3), on(1.6, -2.7), 2.1, 0.45)
    bar(q, "Detail", on(14.8, 0.4), on(14.8, -1.9), 2.1, 0.5)


def shin(q):
    drum(q, KNEE, 3.9, 2.15, "Accent")
    bar(q, "Hardware", KNEE, ANKLE, 1.0, 0.85)
    colours = (("Secondary", "Secondary", "Secondary", "Primary"), ("Secondary", "Secondary", "Primary", "Accent"), ("Primary", "Secondary", "Secondary", "Detail"), ("Secondary", "Primary", "Secondary", "Accent"))
    for i, (top, left, right, odd) in enumerate(colours):
        t, k = 2.0 + i * 4.8, (1.0, 0.96, 0.88, 0.78)[i]
        h = Horn([low(t, 1.4), low(t + 2.6, 2.0), low(t + 5.2, 2.6)], [(2.4 * k, 1.5 * k), (2.9 * k, 2.0 * k), (3.0 * k, 1.5 * k)], LOWOUT)
        h.core(q, (0.55,), wide=0.74, deep=0.72, t0=0.04, t1=0.9, n=3)
        sheet(q, h.roof(0.0, 1.0, lift=0.3, grow=0.2), top, 3, 4, 40 + i, h.n(0.5), bolts=((0.18, 0.16), (0.82, 0.84)))
        for s, ch in ((-1, left), (1, right)):
            f = h.flank(s, 0.0, 1.0, -0.9, 0.56, lift=0.34, dy=-0.02)
            if (i, s) == (1, -1):
                # this side is gone: crossed wire over the works
                rod(q, [f(0.0, 0.1), f(0.5, 0.75), f(1.0, 0.2)], 0.32, "Detail", "Accent", 2.4)
                rod(q, [f(0.05, 0.9), f(0.95, 0.1)], 0.32, "Primary", "Hardware", 2.4)
                continue
            sheet(q, f, ch, 3, 3, 50 + i * 2 + s, YY * s, jag=0.3)
        s = -1 if i % 2 else 1
        patch_on(q, h.flank(s if i != 1 else 1, 0.0, 1.0, -0.9, 0.56, lift=0.34), odd, 0.55, 0.5, 0.5, 0.55, YY * (s if i != 1 else 1), 60 + i)
        patch_on(q, h.roof(0.0, 1.0, lift=0.3, grow=0.2), odd, 0.5, 0.5, 0.55, 0.4, h.n(0.5), 70 + i, 0.3, False)
        # the hanger that holds the plate on the bone
        bar(q, "Hardware", low(t + 2.4, 0.0), h.at(0.5, 0, -0.5), 1.3, 0.6)
        for y in (-1.4, 1.4):
            hexb(q, low(t + 2.4, 0.7, y), (0, 1 if y > 0 else -1, 0), 0.48)
        weld(q, [h.at(0.04, -1.0, -0.7, -0.3), h.at(0.05, -0.6, 0.85, 0, 0.3), h.at(0.04, 0, 1.0, 0, 0.45), h.at(0.05, 0.6, 0.85, 0, 0.3), h.at(0.04, 1.0, -0.7, 0.3)])
    # a yellow box clamp low on the shin, as on the arch
    for s in (-1, 1):
        bar(q, "Accent", low(19.4, -1.6, s * 2.3), low(19.4, 2.0, s * 2.3), 0.45, 0.6)
        hexb(q, low(19.4, -0.9, s * 2.75), (0, s, 0), 0.55, "Hardware")
    bar(q, "Accent", low(19.4, -1.4, -2.3), low(19.4, -1.4, 2.3), 0.5, 0.55)
    # inside the bend: two odd rams and a cable
    for s, ch in ((-1, "Secondary"), (1, "Primary")):
        ram(q, low(1.6, -2.3, s * 1.35), low(15.4, -1.9, s * 1.35), 0.62, ch)
    for t in (1.6, 15.4):
        bar(q, "Detail", low(t, 0.3), low(t, -2.6), 2.0, 0.45)
    rod(q, [low(1.0, -0.6, -2.7), low(6.0, -3.2, -2.2), low(12.0, -3.2, -1.8), low(18.6, -0.6, -1.5)], 0.32, "Hardware", "Accent", 3.0)


def foot(q):
    """Two bent prongs side by side."""
    drum(q, ANKLE, 2.3, 1.7, "Accent", False, 3)
    d = (TIP - ANKLE).normalized()
    a = ANKLE + d * 1.9
    cyl(q, "Detail", a - YY * 2.2, a + YY * 2.2, 0.85, 8)
    for s in (-1, 1):
        way = YY * s * 1.45
        line = [ANKLE + way + Vector((0.2, 0, -0.8)), ANKLE.lerp(TIP, 0.5) + way * 1.1, TIP + way * 0.8]
        pipe(q, "Hardware", line, lambda t: 1.1 - 0.9 * t, 6, 1)
        out = Horn([P(12.2, -7.6, s * 1.5), P(13.45, -11.6, s * 1.65), P(13.95, -16.2, s * 1.35)], [(0.95, 0.65), (1.05, 0.8), (0.45, 0.3)], (1, 0, 0.3))
        sheet(q, out.roof(0.0, 0.96), "Primary" if s < 0 else "Secondary", 3, 4, 100 + s, out.n(0.4), jag=0.28, bolts=((0.5, 0.14), (0.5, 0.6)))
        patch_on(q, out.roof(0.0, 0.96), "Accent" if s < 0 else "Primary", 0.5, 0.36, 0.65, 0.22, out.n(0.36), 110 + s, 0.28, False)
        for f in (0.5, 0.72):
            c = line[1].lerp(line[0], (0.5 - f) / 0.5) if f < 0.5 else line[1].lerp(line[2], (f - 0.5) / 0.5)
            cyl(q, "Detail", c, c + d * 0.45, 1.2 - f * 0.55, 7)
    ram(q, P(9.3, -5.2), P(11.3, -11.0), 0.55, "Secondary")
    wheel_(q, P(9.4, -8.6), 1.3)
    bar(q, "Detail", ANKLE, P(9.4, -8.6), 0.45, 0.4)


def build():
    return make("JunkArchSpiderLeg3", (thigh, shin, foot))
