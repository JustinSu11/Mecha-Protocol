"""Tread Crawler: a hooked crab leg whose blade is eight links of tank track on black rails, with bare steel pins between them.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.MilitarySpiderLeg import *  # noqa: F403

# The middle of the track: from behind the knee, over it, down to the ankle.
PATH = [P(x, z) for x, z in ((-6.0, 13.0), (-2.4, 14.4), (1.6, 13.0), (4.6, 9.4), (6.8, 5.0), (8.8, 0.4), (10.6, -4.2), (12.0, -9.0), (12.8, -12.4))]
WIDE = (3.7, 4.0, 4.2, 4.3, 4.3, 4.2, 4.0, 3.6)


def ways(i):
    a, b = PATH[i], PATH[i + 1]
    d = (b - a).normalized()
    n = Vector((-d.z, 0, d.x))
    return a, b, d, (n if n.x + n.z > 0 else -n)


def link(q, i):
    a, b, d, n = ways(i)
    w = WIDE[i]
    ch = "Secondary" if i % 3 == 2 else "Primary"
    p0, p1 = a + d * 0.35 + n * 0.7, b - d * 0.35 + n * 0.7
    mid = p0.lerp(p1, 0.5) + n * 0.4
    sh = Shell([(p.x, p.z) for p in (p0, mid, p1)], [w - 0.25, w, w - 0.25], 0.85, n, 0.0)
    sh.build(q, ch, False)
    # the tread pad: a raised bar across with a bone or black face, and a bolt row on both ends of the link
    c = sh.top(0.5, 0, 0.45)
    across_bar(q, "Secondary" if ch == "Primary" else "Primary", c, d, n, w - 1.1, 0.95, 0.4)
    across_bar(q, "Accent" if i % 3 == 0 else "Hardware", c + n * 0.42, d, n, w - 2.0, 0.34, 0.14)
    for s, y in ((0.14, -w * 0.5), (0.86, w * 0.5), (0.14, w * 0.5), (0.86, -w * 0.5))[: 4 if i < 3 else 2]:
        bolt(q, sh.top(s, y, 0.0), n, 0.33)
    # the guide horn on the inner face, on a bare steel foot
    m = p0.lerp(p1, 0.5) - n * 0.3
    across_bar(q, "Detail" if i % 2 else "Secondary", m - n * 0.35, d, n, w - 0.6, 0.55, 0.3)
    # the side horns that hold the pins
    for s in (-1, 1):
        e0, e1 = a + d * 0.5 - n * 0.2, b - d * 0.5 - n * 0.2
        pts = [e0 - n * 0.3, e0 + n * 0.55, e1 + n * 0.55, e1 - n * 0.3, p0.lerp(p1, 0.5) - n * 0.9]
        cheek(q, "Secondary", [(p.x, p.z) for p in pts], w + 0.1, s, 0.75)


def pin_(q, i):
    """The bare steel pin between two links, with a boss on both ends."""
    d0 = ways(max(i - 1, 0))[3]
    d1 = ways(min(i, 7))[3]
    c = PATH[i] + (d0 + d1).normalized() * 0.2
    w = WIDE[min(i, 7)]
    cyl(q, "Detail", c - YY * (w + 0.2), c + YY * (w + 0.2), 0.62, 6)
    for s in (-1, 1):
        cyl(q, "Hardware", c + YY * s * (w - 0.15), c + YY * s * (w + 0.45), 0.9, 6)
        bolt(q, c + YY * s * (w + 0.45), (0, s, 0), 0.34)


def track(q):
    for i in range(8):
        link(q, i)
    for i in range(9):
        pin_(q, i)
    # two black rails that carry the links
    for s in (-1, 1):
        for i in range(8):
            a, b, d, n = ways(i)
            bar(q, "Hardware", a - n * 0.55 + YY * s * 1.7, b - n * 0.55 + YY * s * 1.7, 0.55, 0.55)
    # posts from the knee to the rails
    for i, ch in ((1, "Secondary"), (3, "Primary"), (5, "Secondary")):
        end = PATH[i] - ways(i)[3] * 0.6
        root = KNEE if i < 5 else KNEE.lerp(ANKLE, 0.3)
        bar(q, "Hardware", root, end, 1.1, 0.7)
        bar(q, ch, root.lerp(end, 0.5), root.lerp(end, 0.82), 1.45, 1.0)
        across_bar(q, "Detail", end, ways(i)[2], ways(i)[3], 2.5, 0.55, 0.45)


def thigh(q):
    mount(q)
    under_thigh(q)
    # two armored boxes with an exact gap between them
    for t0, t1, w, ch in ((1.5, 7.3, 3.4, "Primary"), (7.9, 11.6, 3.7, "Secondary")):
        line = [on(t0, 2.6), on((t0 + t1) / 2, 3.0), on(t1, 2.8)]
        sh = Shell([(p.x, p.z) for p in line], [w - 0.2, w, w - 0.1], 1.5, RISE, 0.0)
        sh.build(q, ch)
        sh.rim(q, 0.84, 0.97, "Accent")
        sh.cover(q, 0.14, 0.7, 1.7, "Secondary" if ch == "Primary" else "Primary", ribs=3 if ch == "Primary" else 1)
        for s in (-1, 1):
            pts = [on(t0 + 0.4, -0.5), on(t1 - 0.6, -0.5), on(t1 - 0.3, 1.9), on(t0 + 0.3, 1.9)]
            cheek(q, "Primary" if ch == "Secondary" else "Secondary", [(p.x, p.z) for p in pts], w - 0.05, s, 1.4)
            for t, h in ((t0 + 1.0, 0.0), (t1 - 1.1, 1.3)):
                p = on(t, h)
                bolt(q, (p.x, s * (w - 0.05), p.z), (0, s, 0), 0.3)
            p = on((t0 + t1) / 2 - 0.1, 0.65, s * (w - 0.05))
            bar(q, "Hardware", p - WAY * 0.9, p + WAY * 0.9, 0.14, 0.3)
    eye_(q, on(9.9, 3.95), RISE, 1.0)
    a, b = on(1.3, 2.0), on(2.4, 2.0)
    bar(q, "Hardware", a, b, 1.9, 1.0)


def shin(q):
    shin_works(q)
    track(q)
    eye_(q, PATH[1] + ways(1)[3] * 1.9, ways(1)[3], 0.8)
    for s in (-1, 1):
        # the knee hub plate with the stencil
        cheek(q, "Primary", [(-3.1, 5.0), (-3.4, 8.8), (-1.0, 11.0), (1.5, 9.4), (1.3, 5.2)], 3.9, s, 0.55)
        for x, z in ((-2.6, 8.6), (-1.0, 10.1), (0.7, 8.8), (0.6, 5.7)):
            bolt(q, (x, s * 3.9, z), (0, s, 0), 0.3)
        flank_number(q, (-1.0, s * 3.9, 8.3), s, "12", 1.9, (1, 0, -0.1))


def foot(q):
    """A black claw with three track cleats on its outer face."""
    ankle_(q)
    rings = []
    for x, z, w, d in ((12.1, -13.6, 2.3, 1.6), (13.5, -15.8, 2.2, 1.45), (14.1, -17.8, 1.4, 0.95), (13.9, -20.0, 0.12, 0.1)):
        sec = [(-w, -d * 0.4), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.4), (w, d * 0.4), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.4)]
        rings.append([P(x + a, z, y) for y, a in sec])
    q.loft("Hardware", I4, rings)
    for i, (x, z, w) in enumerate(((13.75, -13.0, 2.7), (14.4, -15.2, 2.6), (14.65, -17.2, 1.8))):
        d, n = Vector((0.24, 0, -1)).normalized(), Vector((1, 0, 0.24)).normalized()
        across_bar(q, "Primary", (x, 0, z), d, n, w, 0.8, 0.35)
        across_bar(q, "Accent" if i == 1 else "Secondary", P(x, z) + n * 0.36, d, n, w - 0.7, 0.3, 0.14)
        for y in (-w + 0.4, w - 0.4):
            bolt(q, P(x, z, y) + n * 0.33, n, 0.3)
    for s in (-1, 1):
        cheek(q, "Secondary", [(11.3, -14.3), (13.6, -13.4), (14.2, -16.2), (13.5, -17.6), (12.2, -16.2)], 2.65, s)
        for x, z in ((12.2, -14.8), (13.3, -14.4), (13.4, -16.6)):
            bolt(q, (x, s * 2.65, z), (0, s, 0), 0.34)
    cyl(q, "Detail", P(12.5, -16.0, -2.3), P(12.5, -16.0, 2.3), 0.5)
    ram(q, P(10.4, -12.4), P(12.2, -17.2), 0.5)


def build():
    return make("MilitarySpiderLeg2", (thigh, shin, foot))
