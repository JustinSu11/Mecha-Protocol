"""Ammo Strider: a thin, high arched spider leg with two strapped army ammo boxes on its thigh, a hood over the knee, two long
blades on its shin and a ribbed stake.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.MilitaryArchSpiderLeg import *  # noqa: F403

GRADE = "Military"
PLAIN = 9500

def box_(k, ch, t0, t1, h0, h1, w, c=0.6):
    """A block along the thigh with cut edges: from t0 to t1, from h0 to h1 above the bone, w to each side."""
    sec = [(-w + c, h0), (w - c, h0), (w, h0 + c), (w, h1 - c), (w - c, h1), (-w + c, h1), (-w, h1 - c), (-w, h0 + c)]
    rings = []
    for t, inset_ in ((t0, 0.3), (t0 + 0.3, 0.0), (t1 - 0.3, 0.0), (t1, 0.3)):
        mid = (h0 + h1) / 2
        rings.append([arch(t, h - math.copysign(inset_, h - mid), y - math.copysign(inset_, y)) for y, h in sec])
    k.loft(ch, I4, rings)


def ammo(q, k, t0, t1, ch, lid):
    """An ammo box in a cradle: a lid with a gap, two bone straps over it, latches, ribs on the ends and a stencil."""
    m = (t0 + t1) / 2
    box_(k, ch, t0, t1, 1.9, 5.3, 3.5)
    box_(k, "Hardware", t0 + 0.15, t1 - 0.15, 5.2, 5.6, 3.3, 0.15)
    box_(k, lid, t0 - 0.1, t1 + 0.1, 5.5, 6.7, 3.65, 0.5)
    # the cradle under it, on two posts
    box_(k, "Hardware", t0 + 0.4, t1 - 0.4, 1.3, 2.1, 3.0, 0.2)
    for t in (t0 + 1.0, t1 - 1.0):
        post(q, k, arch(t), arch(t, 1.6), 0.8, 0.7)
    for t in (t0 + 0.7, t1 - 0.7):
        # a strap lies round the box, with a buckle on each flank
        for y0 in (-1, 1):
            bar(k, "Accent", arch(t, 2.2, y0 * 3.62), arch(t, 5.45, y0 * 3.62), 0.14, 0.32)
        box_(k, "Accent", t - 0.42, t + 0.42, 6.55, 6.92, 3.3, 0.12)
    # on the lid: a ribbed hatch
    box_(k, "Hardware", m - 0.75, m + 0.75, 6.6, 6.95, 2.4, 0.12)
    for y in (-1.45, 0.0, 1.45):
        bar(k, "Secondary" if lid == "Primary" else "Primary", arch(m - 0.62, 7.05, y), arch(m + 0.62, 7.05, y), 0.45, 0.2)
    for side in (-1, 1):
        right = -CLIMB if side > 0 else CLIMB
        if right.cross(CROWN).dot(YY * side) < 0:
            right = -right
        if t0 < 5:
            digits(k, arch(m, 3.65, side * 3.48), right, CROWN, "05", 1.5, "Accent")
        else:
            # the other box has a ribbed cover plate in place of the number
            for h in (2.9, 3.7, 4.5):
                bar(k, "Primary" if h == 3.7 else "Hardware", arch(m - 0.9, h, side * 3.55), arch(m + 0.9, h, side * 3.55), 0.14, 0.24)
    # ribs on both ends
    for t, d in ((t0, -1), (t1, 1)):
        for y in (-1.5, 1.5):
            bar(k, "Hardware", arch(t + d * 0.08, 2.7, y), arch(t + d * 0.08, 4.7, y), 0.34, 0.22)


def collar(q, k, whole, t, side):
    """A dark bolted sleeve that two pieces of a blade slide into."""
    p, u, n, w = whole._lerp(whole.p, t), whole.along(t), whole.n(t), whole.w(t) + 0.3
    sec = ((-w + 0.25, -2.15), (w - 0.25, -2.15), (w, -1.9), (w, 0.15), (w - 0.25, 0.4), (-w + 0.25, 0.4), (-w, 0.15), (-w, -1.9))
    k.loft("Hardware", I4, [[p + u * d + n * h * e + YY * y * e for y, h in sec] for d, e in ((-0.65, 0.88), (-0.5, 1.0), (0.5, 1.0), (0.65, 0.88))])
    if t < 0.9:  # the sleeves over the two cuts are bolted, the one that closes the end is plain
        bolt(q, p + n * 0.4, n, 0.4)
        bolt(q, p - n * 0.9 + YY * side * w, (0, side, 0), 0.4)


def thigh(q, k):
    mount(q, k)
    beam(q, k, HIP + CLIMB * 1.0, KNEE - CLIMB * 1.0, 1.05, 0.9, ("Primary", "Secondary"), (0.2, 0.62), 0.24, bolts=False)
    ammo(q, k, 3.2, 8.9, "Secondary", "Primary")
    ammo(q, k, 9.9, 15.6, "Primary", "Secondary")
    for y in (-1.7, 1.7):
        ram(q, k, arch(2.6, -2.3, y), arch(14.6, -2.3, y), 0.62)
    for t in (2.6, 14.6):
        bar(k, "Hardware", arch(t, -0.5), arch(t, -2.4), 1.9, 0.6)


HOOD = [(-2.3, 13.6), (-1.0, 16.2), (2.0, 17.5), (5.4, 17.1)]
FIN = [(3.6, 15.0), (7.5, 9.5), (10.4, 3.8), (12.1, -0.6), (12.6, -3.6)]  # ends above the ankle disc


def shin(q, k):
    drum(q, k, KNEE, 3.2, 2.6, "Secondary")
    # the hood over the knee: two plates on black cheeks
    hood = Seg([P(x, z) for x, z in HOOD], [2.0, 3.2, 3.3, 2.4], (0, 0, 1), 0.9)
    for i, (t0, t1) in enumerate(((0.0, 0.48), (0.52, 1.0))):
        ts = [t0 + (t1 - t0) * j / 3 for j in range(4)]
        s = Seg([hood._lerp(hood.p, t) for t in ts], [hood.w(t) for t in ts], (0, 0, 1), 0.9)
        s.build(k, "Primary" if i == 0 else "Secondary")
        plate_dress(q, k, s, "Secondary" if i == 0 else "Primary", eye=i == 0, vents=i == 1)
    for s in (-1, 1):
        for x, z in ((-0.6, 15.6), (3.0, 16.4)):
            bar(k, "Hardware", KNEE + YY * s * 2.3, P(x, z, s * 2.3), 0.38, 0.6)
    beam(q, k, KNEE.lerp(ANKLE, 0.05), KNEE.lerp(ANKLE, 0.93), 0.95, 0.75, ("Primary", "Secondary"), (0.33, 0.74), 0.22, bolts=False)
    # two long blades, one on each flank
    for side in (-1, 1):
        line = [P(x, z, side * 2.5) for x, z in FIN]
        whole = Seg(line, [0.7, 1.0, 1.1, 1.0, 0.7], (1, 0, 0.4), 1.5)
        for i, (t0, t1) in enumerate(((0.0, 0.34), (0.34, 0.67), (0.67, 1.0))):
            ts = [t0 + (t1 - t0) * j / 2 for j in range(3)]
            s = Seg([whole._lerp(whole.p, t) for t in ts], [whole.w(t) for t in ts], (1, 0, 0.4), (1.1, 1.7, 1.4)[i])
            s.build(k, "Primary" if i != 1 else "Secondary", n=2)
            u, n = s.along(0.5), s.n(0.5)
            # on the outer flank: a second layer, flush bolts and a slot
            c = s.at(0.5, side * (s.w(0.5) + 0.05), -0.95)
            bar(k, "Secondary" if i != 1 else "Primary", c - u * 1.7, c + u * 1.7, 0.16, 0.55)
            if i == 1:
                right = u if u.cross(n).dot(YY * side) > 0 else -u
                digits(k, c + YY * side * 0.14, right, n, "05", 1.3, "Accent")
            # on the front: a raised rib plate with its bolts
            s.bar(k, "Secondary" if i != 1 else "Primary", 0.3, 0.7, 0, s.w(0.5) * 0.85, 0.3)
            for t in (0.44, 0.56):
                s.bar(k, "Hardware", t - 0.022, t + 0.022, 0, s.w(0.5) * 0.66, 0.24, 0.32)
        for t in (0.34, 0.67, 0.985):
            collar(q, k, whole, t, side)
        # cross pins to the bone, each with its clamps
        for t, at_ in ((0.17, 0.1), (0.5, 0.47), (0.86, 0.76)):
            a = KNEE.lerp(ANKLE, at_)
            b = whole._lerp(whole.p, t) - whole.n(t) * 0.8
            bar(k, "Hardware", a + YY * side * 0.6, b - YY * side * 0.5, 0.5, 0.5)
            bar(k, "Secondary", a + YY * side * 0.7, a + YY * side * 1.3, 0.75, 0.75)
    for s in (-1, 1):
        ram(q, k, P(1.6, 10.6, s * 1.5), P(7.5, -0.9, s * 1.5), 0.48)


def foot(q, k):
    drum(q, k, ANKLE, 2.2, 1.9, "Primary")
    a, b = ANKLE.lerp(TIP, 0.06), TIP
    u = (b - a).normalized()
    front = Vector((-u.z, 0, u.x))
    front = front if front.x > 0 else -front

    def S(t, x=0.0, y=0.0):
        return a.lerp(b, t) + front * x + YY * y

    spun(k, "Hardware", a, S(0.72), [(0, 1.3), (1, 1.0)], 10)
    for t, r, ch in ((0.4, 1.75, "Secondary"), (0.53, 1.6, "Detail"), (0.66, 1.5, "Secondary")):
        cyl(k, ch, S(t - 0.035), S(t + 0.035), r, 10)
    spun(k, "Hardware", S(0.72), b, [(0, 1.25), (0.15, 1.3), (1, 0.08)], 10)
    spun(k, "Detail", S(0.9), S(1.003), [(0, 0.5), (1, 0.05)], 8)
    # a painted sleeve at the top, with plates, latches and a bone band
    spun(k, "Primary", S(0.05), S(0.32), [(0, 1.6), (0.12, 1.95), (0.9, 1.75), (1, 1.4)], 8)
    cyl(k, "Accent", S(0.255), S(0.29), 1.93, 10)
    for s in (-1, 1):
        bar(k, "Secondary", S(0.08, 0, s * 1.8), S(0.23, 0, s * 1.75), 0.2, 0.75)
        for t in (0.1, 0.21):
            bolt(q, S(t, 0, s * 2.0), (0, s, 0))
    for side in (-1, 1):
        bar(k, "Secondary", S(0.08, side * 1.75), S(0.24, side * 1.7), 0.75, 0.2)
        for t in (0.11, 0.21):
            bolt(q, S(t, side * 1.95), front * side)


def build():
    b = Remake("MilitaryArchSpiderLeg3", (30, 12, 40), PAINTS, MESHES)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    return b
