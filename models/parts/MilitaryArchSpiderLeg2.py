"""Caterpillar: a thin, high arched spider leg with army track links on a rail over its thigh and shin, and a forked point.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.MilitaryArchSpiderLeg import *  # noqa: F403

GRADE = "Military"
PLAIN = 9400

# The track's line in the side view: over the thigh and past the knee, and down the outside of the shin.
OVER = [(-13.5, 3.7), (-11.7, 7.3), (-9.5, 9.9), (-7.0, 12.5), (-4.3, 14.9), (-1.2, 16.7), (2.1, 17.3), (5.2, 16.5), (7.7, 15.0)]
DOWN = [(4.4, 12.6), (7.1, 8.0), (9.3, 3.6), (11.4, -0.8), (13.2, -5.1)]


def link(q, k, a, b, out, ch, i, w=3.0):
    """One track link: a khaki shoe on a black rubber pad, two grousers across it and flush bolts on both ends."""
    d = b - a
    s = Seg([a.lerp(b, 0.04), a.lerp(b, 0.5) + out * 0.35, a.lerp(b, 0.93)], [w - 0.15, w + 0.15, w - 0.15], out, 1.0)
    s.build(k, ch, n=2)
    # the rubber pad under the shoe, and the pin that joins it to the next
    bar(k, "Hardware", a.lerp(b, 0.14) - out * 1.05, a.lerp(b, 0.84) - out * 1.05, w * 0.8, 0.38)
    cyl(k, "Hardware", b - out * 1.0 - YY * (w + 0.1), b - out * 1.0 + YY * (w + 0.1), 0.48, 6)
    for side in (-1, 1):
        cyl(k, "Detail", b - out * 1.0 + YY * side * w, b - out * 1.0 + YY * side * (w + 0.26), 0.5, 6)
        for t in (0.2,):
            bolt(q, s.at(t, side * w * 0.5), s.n(t))
        # a dark slot in the flank, with a steel lip
        c = s.at(0.5, side * (s.w(0.5) - 0.02), -0.72)
        u = d.normalized()
        bar(k, "Hardware", c - u * 0.75 + YY * side * 0.1, c + u * 0.75 + YY * side * 0.1, 0.1, 0.22)
    if i == 3:
        up = s.along(0.5)
        up = up if up.z > 0 else -up
        digits(k, s.at(0.5, 0, 0.02), up.cross(s.n(0.5)), up, "05", min(2.0, d.length * 0.7), "Accent")
    else:
        for t in (0.37, 0.63):
            s.bar(k, "Accent" if i % 4 == 1 and t < 0.5 else ("Secondary" if ch == "Primary" else "Primary"), t - 0.085, t + 0.085, 0, w * 0.55, 0.42)
    return s


def track(q, k, line, out_hint, numbered):
    pts = [P(x, z) for x, z in line]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = (b - a).normalized()
        out = Vector((-d.z, 0, d.x))
        out = out if out.dot(out_hint(a.lerp(b, 0.5))) > 0 else -out
        link(q, k, a, b, out, "Secondary" if i % 3 == 2 else "Primary", i + numbered)
        bar(k, "Hardware", a - out * 1.3, b - out * 1.3, 0.75, 0.28)


def thigh(q, k):
    mount(q, k)
    beam(q, k, HIP + CLIMB * 1.0, KNEE - CLIMB * 1.0, 1.0, 0.85, ("Primary", "Secondary"), (0.27, 0.66), 0.24)
    track(q, k, OVER, lambda m: m - P(-1.0, 6.0), 0)
    # two struts from the bone to the rail, each with a crosspiece under the track
    for t, x, z in ((5.0, -10.0, 8.0), (14.0, -3.8, 13.8)):
        a, b = arch(t), P(x, z)
        post(q, k, a, b, 0.65, 0.55)
        cyl(k, "Detail", b - YY * 2.3, b + YY * 2.3, 0.45, 8)
        for s in (-1, 1):
            cyl(k, "Secondary", b + YY * s * 2.0, b + YY * s * 2.6, 0.8, 8)
    for y in (-1.6, 1.6):
        ram(q, k, arch(2.6, -2.3, y), arch(14.6, -2.3, y), 0.6)
    for t in (2.6, 14.6):
        bar(k, "Hardware", arch(t, -0.5), arch(t, -2.4), 1.85, 0.6)
    for y in (-1, 1):
        cable(k, [arch(1.4, -1.3, y * 2.3), arch(6.0, -1.5, y * 2.5), arch(11.0, -1.3, y * 2.4), arch(17.0, -1.5, y * 1.6)])


def shin(q, k):
    drum(q, k, KNEE, 2.9, 2.6, "Secondary")
    beam(q, k, KNEE.lerp(ANKLE, 0.05), KNEE.lerp(ANKLE, 0.93), 0.95, 0.75, ("Primary", "Secondary"), (0.33, 0.72), 0.22)
    track(q, k, DOWN, lambda m: Vector((1, 0, 0.4)), 1)
    for t, x, z in ((0.1, 5.8, 10.2), (0.45, 9.3, 3.6), (0.86, 12.4, -3.6)):
        b = P(x - 1.25, z - 0.55)
        post(q, k, KNEE.lerp(ANKLE, t), b, 0.6, 0.5)
    for s in (-1, 1):
        ram(q, k, P(1.6, 10.6, s * 1.6), P(7.5, -0.9, s * 1.6), 0.48)


def foot(q, k):
    point(q, k, fork=True)


def build():
    b = Remake("MilitaryArchSpiderLeg2", (30, 12, 40), PAINTS, MESHES)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    return b
