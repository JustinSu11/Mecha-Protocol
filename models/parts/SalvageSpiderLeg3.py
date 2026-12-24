"""Backhoe Crawler: a crab's hooked leg with a digger's wide bucket, three teeth, a curved hook and a fat ram on the thigh.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SalvageSpiderLeg2 import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000

HOOK = Blade([(-2.35, 13.85), (-0.6, 13.6), (4.6, 10.8), (7.8, 6.0)], [(-3.05, 11.55), (-0.2, 10.6), (2.6, 7.4), (4.4, 3.8)], [1.5, 2.2, 2.8, 3.0], 0.25, 0.6)
BUCKET = Blade([(6.2, 7.2), (10.5, 3.6), (13.2, -2.4), (13.6, -10.4)], [(3.2, 4.0), (7.0, 0.4), (9.3, -4.2), (10.6, -10.2)], [3.3, 4.7, 5.2, 5.0], 0.25, 0.7)
TOP, LOW = (0.0, 0.46, 0.0), (0.43, 1.0, 0.05)


def boom_end(q, k):
    """The blunt end of the boom: a bolted steel end plate, a wear strip on top, a pin eye through it and two clamps."""
    h, end, main = HOOK, (0.0, 0.34, 0.1), (0.3, 1.0, 0.0)
    h.shell(q, "Primary", end, 2.3)
    out = -h.down(0.0)
    bar(k, "Ivory", h.at(0.0, 0.1), h.at(0.0, 0.92), 1.15, 0.25)
    for kk in (0.25, 0.77):
        for y in (-0.7, 0.7):
            hexb(k, h.at(0.0, kk, y) + out * 0.22, out, 0.32)
    h.patch(k, end, 0.05, 0.2, -0.75, 0.75, "Ivory", 0.35)
    for y in (-0.4, 0.4):
        hexb(k, h.face(end, 0.125, y, 0.33), h.out(0.125), 0.3)
    c, w = h.at(0.14, 0.59), h.w(0.14)
    cyl(k, "Hardware", c - YY * (w + 0.35), c + YY * (w + 0.35), 0.85, 14)
    for s in (-1, 1):
        cyl(k, "Ivory", c + YY * s * (w + 0.25), c + YY * s * (w + 0.6), 0.6, 14)
        hexb(k, c + YY * s * (w + 0.55), (0, s, 0), 0.34)
    for s in (-1, 1):
        h.patch(k, main, 0.36, 0.44, min(s * 0.5, s * 1.45), max(s * 0.5, s * 1.45), "Ivory", 0.45)
        hexb(q, h.face(main, 0.4, s * 0.98, 0.42), h.out(0.4), 0.36)


def thigh(q, k):
    mount(q)
    bar(q, "Hardware", on(0.4, 0.2), on(12.6, 0.2), 1.7, 1.2)
    # the digger's ram on top: an orange barrel in two black saddles
    a, b = on(1.0, 3.1), on(11.8, 2.9)
    m = a.lerp(b, 0.62)
    spun(q, "Primary", a, m, [(0, 1.3), (0.05, 1.85), (0.95, 1.85), (1, 1.4)], 14)
    spun(q, "Hardware", m, b, [(0, 1.0), (0.78, 1.0), (0.82, 1.45), (1, 1.2)], 12)
    for t, ch, rr in ((0.04, "Hardware", 2.1), (0.2, "Ivory", 2.05), (0.34, "Secondary", 2.1), (0.5, "Ivory", 2.05), (0.6, "Hardware", 2.3), (0.76, "Accent", 1.25)):
        c = a.lerp(b, t)
        cyl(k, ch, c - WAY * 0.38, c + WAY * 0.38, rr, 12)
    for e in (a, b):
        cyl(q, "Ivory", e - YY * 1.5, e + YY * 1.5, 0.75, 10)
        for side in (-1, 1):
            hexb(q, e + YY * side * 1.45, (0, side, 0), 0.45)
    for t in (2.2, 7.0):
        bar(q, "Hardware", on(t - 0.6, 1.3), on(t + 0.6, 1.3), 2.2, 0.9)
        for s in (-1, 1):
            hexb(q, on(t, 1.3, s * 2.2), (0, s, 0), 0.45)
    cable(q, k, [on(1.8, 4.8, 0.6), on(4.0, 5.9, 0.7), on(7.2, 5.4, 0.7), on(9.6, 3.6, 0.9)], 0.3)
    for s in (-1, 1):
        # a teal cheek on each flank with a cream adapter, vent slots and a number
        pts = [(0.9, -0.9), (1.0, 1.0), (4.0, 2.6), (8.4, 2.2), (11.6, 0.8), (11.0, -1.2), (6.0, -1.6)]
        plate(q, "Accent", [(on(t, h).x, on(t, h).z) for t, h in pts], s * 2.1, s * 3.2, 0.25)
        for t, h in ((1.6, -0.4), (2.0, 0.9), (4.2, 1.8), (10.6, 0.7), (10.3, -0.6)):
            hexb(q, on(t, h, s * 3.2), (0, s, 0), 0.36)
        pl = [(3.0, -0.9), (3.2, 1.3), (7.6, 1.4), (7.9, -0.7)]
        plate(q, "Secondary", [(on(t, h).x, on(t, h).z) for t, h in pl], s * 3.0, s * 3.55, 0.12)
        digits(k, on(5.45, 0.2, s * 3.6), WAY if s < 0 else -WAY, RISE, "62", 1.8, "Hardware")
        for t, h in ((3.5, -0.4), (3.6, 0.85), (7.2, 0.95), (7.4, -0.3)):
            hexb(q, on(t, h, s * 3.55), (0, s, 0), 0.28)
        for t in (8.6, 9.5):
            bar(k, "Hardware", on(t - 0.2, -0.7, s * 3.25), on(t + 0.2, 1.2, s * 3.25), 0.18, 0.2)
        ram(q, on(1.6, -2.2, s * 1.25), on(11.2, -2.4, s * 1.25), 0.68, "Secondary")
        bands(k, on(1.6, -2.2, s * 1.25), on(11.2, -2.4, s * 1.25), 0.68)
        cable(q, k, [on(1.2, -1.2, s * 2.8), on(4.5, -2.8, s * 3.0), on(8.5, -2.3, s * 2.9), on(11.0, -0.9, s * 2.4)], 0.32)
    for t in (1.7, 11.0):
        bar(q, "Ivory", on(t, -0.6), on(t, -2.4), 2.1, 0.55)


def shin(q, k):
    drum(q, KNEE, 4.1, 2.45, "Accent")
    bar(q, "Hardware", KNEE, P(6.0, 4.4), 2.2, 1.5)
    bar(q, "Hardware", KNEE, P(1.2, 10.4), 1.6, 1.0)
    bar(q, "Hardware", KNEE, P(11.9, -12.9), 1.2, 0.95)
    for t in (0.24, 0.47, 0.68, 0.86):
        a, c = KNEE.lerp(P(11.9, -12.9), t - 0.025), KNEE.lerp(P(11.9, -12.9), t + 0.025)
        bar(q, "Accent" if t in (0.47, 0.86) else "Ivory", a, c, 1.55, 1.25)
        for s in (-1, 1):
            hexb(q, (a + c) / 2 + YY * s * 1.5, (0, s, 0), 0.38)

    # the curved hook over the knee: orange with a cream end
    h = HOOK
    boom_end(q, k)
    h.shell(q, "Primary", (0.3, 1.0, 0.0), 1.5, 5)
    h.ribs(q, "Primary", (0.3, 1.0, 0.0), 0.47, 0.92, (-1.0, 1.0))
    h.lashing(k, (0.3, 1.0, 0.0), 0.62)
    for s in (-1, 1):
        h.flank(q, "Primary", 0.34, 0.92, 0.12, 0.8, s, 0.55, 0.15)
        h.slots(q, k, 0.4, 0.86, s, 0.34, 0.56)

    # the bucket: a wide shell in two pieces, side walls, and pressed wear strips
    b = BUCKET
    b.spine(q)
    b.shell(q, "Primary", TOP)
    b.shell(q, "Accent", LOW, 1.3, 6)
    b.bridge(q, 0.445, 3.4)
    b.louvre(q, k, TOP, 0.29, 0.38, 1.8)
    b.steel(q, k, TOP, 0.15, 0.27, -0.3, 2.3)  # clear of the boom's lower end
    b.cap(k, TOP, 0.21, -1.8, "Secondary", 0.75)
    b.ribs(q, "Primary", TOP, 0.09, 0.4, (-3.0,))
    b.ribs(q, "Primary", TOP, 0.22, 0.4, (2.9,))
    b.lashing(k, LOW, 0.53)
    for y in (-3.3, -1.1, 1.1, 3.3):
        a_, m_, c_ = 0.62, 0.74, 0.9
        for t0, t1 in ((a_, m_), (m_, c_)):
            bar(q, "Ivory" if abs(y) < 2 else "Accent", b.face(LOW, t0, y, 0.12), b.face(LOW, t1, y, 0.12), 0.34, 0.3)
    b.steel(q, k, LOW, 0.62, 0.74, -2.5, 2.5) if False else None
    b.patch(k, LOW, 0.68, 0.79, -2.7, 2.7, "Hardware", 0.3)
    b.patch(k, LOW, 0.695, 0.775, -2.45, 2.45, "Secondary", 0.5)
    for y in (-1.8, 0.0, 1.8):
        hexb(q, b.face(LOW, 0.735, y, 0.58), b.out(0.735), 0.4)
    b.patch(k, LOW, 0.9, 0.99, -4.3, 4.3, "Ivory", 0.32)  # the wear lip
    for y in (-3.4, -1.7, 0.0, 1.7, 3.4):
        hexb(q, b.face(LOW, 0.945, y, 0.4), b.out(0.945), 0.4)
    for s in (-1, 1):
        b.flank(q, "Secondary", 0.08, 0.4, 0.14, 0.82, s)
        b.flank(q, "Accent", 0.47, 0.96, 0.06, 0.86, s, 0.7, 0.1)
        b.slots(q, k, 0.11, 0.37, s, 0.36, 0.6)
        pl = [b.at(t, kk) for t, kk in ((0.58, 0.16), (0.84, 0.14), (0.84, 0.66), (0.58, 0.68))]
        y = s * (b.w(0.72) - 0.05)
        plate(q, "Ivory", [(p.x, p.z) for p in pl], y - s * 0.4, y, 0.15)
        b.number(k, 0.71, s, "08", 2.4, "Hardware", 0.42, 0.06)
        for t in (0.6, 0.82):
            p = b.at(t, 0.58)
            hexb(q, (p.x, y, p.z), (0, s, 0), 0.36)
    # three teeth
    for y in (-3.8, 0.0, 3.8):
        rings = []
        for x, z, w, d in ((12.9, -9.6, 1.1, 0.9), (13.6, -11.4, 1.05, 0.95), (13.8, -13.4, 0.8, 0.65), (13.3, -15.6, 0.3, 0.2)):
            sec = [(-w, -d * 0.5), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.5), (w, d * 0.5), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.5)]
            rings.append([P(x + a, z, y + e) for e, a in sec])
        q.loft("Secondary", I4, rings)
        cyl(k, "Hardware", P(13.45, -10.6, y - 1.35), P(13.45, -10.6, y + 1.35), 0.55, 8)
    cyl(q, "Ivory", P(12.6, -9.7, -5.0), P(12.6, -9.7, 5.0), 0.7, 10)
    cyl(q, "Hardware", P(12.0, -9.4, -4.6), P(12.0, -9.4, 4.6), 1.0, 10)
    # the bucket's links and the rams inside the bend
    for s in (-1, 1):
        ram(q, P(0.1, 3.9, s * 1.6), P(7.3, -8.6, s * 1.6), 0.68, "Primary")
        bands(k, P(0.1, 3.9, s * 1.6), P(7.3, -8.6, s * 1.6), 0.68)
        cable(q, k, [P(-0.8, 4.4, s * 3.0), P(2.0, -0.8, s * 3.3), P(6.4, -7.0, s * 3.0), P(10.2, -11.6, s * 2.4)], 0.32)
        bar(q, "Primary", P(6.6, 1.4, s * 2.6), P(9.0, -3.6, s * 2.6), 0.4, 0.6)
        for x, z in ((6.6, 1.4), (9.0, -3.6)):
            cyl(q, "Hardware", P(x, z, s * 2.0), P(x, z, s * 3.2), 0.85, 10)
            hexb(q, (x, s * 3.2, z), (0, s, 0), 0.45)
    for x, z, bx, bz in ((0.1, 3.9, 1.8, 5.4), (7.3, -8.6, 9.0, -7.6)):
        bar(q, "Ivory", P(x - 0.2, z - 0.1), P(bx, bz), 1.1, 0.75)


def foot(q, k):
    drum(q, ANKLE, 3.0, 2.15, "Secondary")
    # a ribbed pile driver point
    a, b = P(12.1, -13.4), P(13.95, -20.0)
    spun(q, "Hardware", a, b, [(0, 1.5), (0.2, 1.5), (0.24, 1.95), (0.34, 1.95), (0.38, 1.4), (0.46, 1.4), (0.5, 1.8), (0.6, 1.8), (0.64, 1.3), (1, 0.12)], 12)
    for t, r in ((0.29, 2.05), (0.55, 1.9)):
        c, u = a.lerp(b, t), (b - a).normalized()
        cyl(k, "Ivory", c - u * 0.18, c + u * 0.18, r, 12)
    plate(q, "Primary", [(12.6, -12.4), (13.9, -13.0), (14.7, -16.2), (13.8, -16.6), (12.9, -14.6)], -1.7, 1.7, 0.2)
    for y in (-0.9, 0.9):
        hexb(q, (14.35, y, -15.3), (1, 0, 0.3), 0.34)
    for s in (-1, 1):
        plate(q, "Accent", [(11.0, -13.6), (12.8, -13.4), (13.8, -16.0), (13.0, -16.6), (11.6, -15.6)], s * 1.6, s * 2.5, 0.2)
        bolts(q, [(11.8, -14.4), (12.7, -14.4), (13.0, -15.9)], s * 2.5)
    ram(q, P(10.6, -12.6), P(12.3, -16.4), 0.55, "Primary")


def build():
    b = Remake("SalvageSpiderLeg3", (30, 12, 40), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    q = b.nodes[3][1]
    chips(q, 16, 9, "Primary", 0.8)
    chips(q, 18, 10, "Accent", 0.8)
    return b
