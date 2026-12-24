"""Dig Arm: an arched spider leg made of an excavator's slotted boom, one fat hydraulic jack for a shin and a digger's claw tooth.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from parts.SalvageArchSpiderLeg2 import *  # noqa: F403

GRADE = "Salvage"
PLAIN = 9000


def side_plate(k, ch, pts, y0, y1, c=0.2):
    """A plate along the thigh: an outline of (how far from the hip, how far above the bone)."""
    plate(k, ch, [xz(arch(t, h)) for t, h in pts], y0, y1, c)


def deck(q, k, ch, line, half):
    """One cover plate over the top of the boom: (t, h) points along its upper face."""
    rings = []
    for i, (t, h) in enumerate(line):
        w = half + (0.2 if i else 0.0)
        rings.append([arch(t, h + dh, y) for y, dh in ((-w, -0.75), (-w, -0.1), (-w * 0.6, 0.4), (w * 0.6, 0.4), (w, -0.1), (w, -0.75))])
    k.loft(ch, I4, rings)
    for (a, ha), (b, hb) in ((line[0], line[1]), (line[-2], line[-1])):
        for y in (-half * 0.45, half * 0.45):
            t = (a + b) / 2
            hexb(q, arch(t, (ha + hb) / 2 + 0.42, y), CROWN, 0.4)


def thigh(q, k):
    hip_mount(k, q)
    bar(k, "Hardware", arch(0.4, 0.2), arch(19.0, 0.2), 1.5, 0.95)
    for s in (-1, 1):
        # the two arms of the boom, with a long slot between them
        upper = [(0.8, 2.2), (4.0, 5.6), (7.5, 7.3), (10.6, 6.7), (14.2, 4.9), (18.2, 3.2), (20.6, 1.7), (19.6, 0.3), (15.0, 2.2), (11.0, 3.7), (7.6, 4.2), (4.6, 3.0), (1.8, 0.8)]
        lower = [(0.8, 0.8), (1.8, -1.0), (8.0, -0.8), (20.0, -1.1), (20.2, 0.3), (13.0, 1.3), (5.0, 1.4)]
        side_plate(k, "Accent", upper, s * 2.0, s * 2.95, 0.22)
        side_plate(k, "Accent", lower, s * 2.0, s * 3.05, 0.22)
        for t, h in ((2.4, 2.8), (5.0, 4.7), (13.8, 4.0), (17.4, 2.4), (3.4, -0.1), (10.0, 0.2), (16.4, 0.0)):
            hexb(q, arch(t, h, s * (3.05 if h < 1 else 2.95)), (0, s, 0), 0.4)
        # a welded stiffener, the crane number on a cream plate, a bare patch by the knee
        side_plate(k, "Secondary", [(6.3, 4.45), (12.3, 4.05), (12.0, 6.15), (7.6, 6.95), (6.4, 6.3)], s * 2.8, s * 3.3, 0.14)
        digits(k, arch(9.3, 5.4, s * 3.29), CLIMB if s < 0 else -CLIMB, CROWN, "51", 1.75, "Hardware")
        side_plate(k, "Ivory", [(15.0, 2.5), (18.0, 1.3), (18.4, 2.6), (15.8, 3.8)], s * 2.8, s * 3.25, 0.12)
        for t, h in ((15.8, 2.9), (17.6, 2.2)):
            hexb(q, arch(t, h, s * 3.25), (0, s, 0), 0.34)
        for t, top in ((8.0, 1.15), (14.6, 1.55)):
            side_plate(k, "Hardware", [(t - 0.5, -1.15), (t + 0.5, -1.15), (t + 0.5, top), (t - 0.5, top)], s * 2.9, s * 3.4, 0.1)
            hexb(q, arch(t, 0.2, s * 3.4), (0, s, 0), 0.38)
        for t, h in ((6.95, 5.0), (6.95, 6.2), (11.55, 4.55), (11.55, 5.65)):
            hexb(q, arch(t, h, s * 3.3), (0, s, 0), 0.28)
        # the boom ram, from the hip up to a bracket that hangs off the upper arm under the number
        side_plate(k, "Ivory", [(10.3, 4.0), (12.5, 3.75), (12.2, 2.2), (11.2, 1.7), (10.3, 2.2)], s * 2.85, s * 3.4, 0.14)
        hexb(q, arch(12.0, 3.35, s * 3.4), (0, s, 0), 0.3)
        piston(k, arch(2.0, -0.1, s * 3.75), arch(11.2, 2.6, s * 3.75), 0.62, "Primary")
        for t, h in ((2.0, -0.1), (11.2, 2.6)):
            cyl(k, "Hardware", arch(t, h, s * 2.8), arch(t, h, s * 3.4), 0.75, 8)
        # in the slot: two oil pipes with clips
        for h in (1.95, 2.85):
            a, b = arch(5.2, h, s * 1.0), arch(16.2, h - 0.9, s * 1.0)
            cyl(k, "Ivory", a, b, 0.34, 6)
            for t in (0.2, 0.45, 0.72):
                c, u = a.lerp(b, t), (b - a).normalized()
                cyl(k, "Primary" if h > 2 else "Hardware", c - u * 0.35, c + u * 0.35, 0.56, 6)
        # the rams under the boom and their hose
        piston(k, arch(2.6, -2.5, s * 1.3), arch(16.0, -2.2, s * 1.3), 0.68, "Secondary")
        hose(k, [arch(1.4, -1.4, s * 2.9), arch(6.4, -2.9, s * 3.2), arch(12.6, -2.6, s * 3.1), arch(18.0, -0.9, s * 2.8)], 0.3, "Primary")
    for t in (2.6, 16.0):
        bar(k, "Ivory", arch(t, -0.4), arch(t, -2.9), 2.1, 0.55)
    # pins through both arms
    for t, h, r in ((19.2, 0.8, 0.95), (3.0, 1.6, 0.8)):
        cyl(k, "Ivory", arch(t, h, -3.3), arch(t, h, 3.3), r, 8)
        for s in (-1, 1):
            hexb(q, arch(t, h, s * 3.3), (0, s, 0), r * 0.6)
    # the middle pin stays inside the two arms, behind the number plates
    cyl(k, "Ivory", arch(10.6, 5.3, -2.7), arch(10.6, 5.3, 2.7), 0.7, 8)
    # crab plates over the top, each over the next, with a filler cap and a grab rail
    deck(q, k, "Secondary", [(1.0, 2.3), (4.0, 5.7), (7.2, 7.4)], 2.2)
    deck(q, k, "Primary", [(6.8, 7.55), (10.6, 7.05), (13.0, 5.95)], 2.35)
    deck(q, k, "Secondary", [(12.6, 5.85), (15.8, 4.55), (19.4, 2.9)], 2.2)
    cyl(k, "Hardware", arch(9.0, 7.5), arch(9.0, 8.35), 0.8, 8)
    cyl(k, "Ivory", arch(9.0, 8.25), arch(9.0, 8.7), 0.45, 6)
    for t in (14.0, 15.2, 16.4):
        bar(k, "Hardware", arch(t, 5.7 - (t - 14.0) * 0.42), arch(t + 0.55, 5.47 - (t - 14.0) * 0.42), 1.5, 0.22)
    for t, h in ((3.0, 4.7), (5.2, 6.5)):
        bar(k, "Hardware", arch(t - 0.3, h - 0.25), arch(t + 0.3, h + 0.2), 1.6, 0.3)
    # in the slot: a valve block with its levers
    bar(k, "Hardware", arch(6.6, 2.2), arch(9.6, 2.2), 1.6, 0.95)
    for t in (7.2, 8.1, 9.0):
        bar(k, "Ivory", arch(t, 3.0), arch(t + 0.35, 4.1), 0.22, 0.22)
        cyl(k, "Primary", arch(t + 0.35, 4.1, -0.5), arch(t + 0.35, 4.1, 0.5), 0.3, 6)


KNEE_D = (ANKLE_ - KNEE_).normalized()
FRONT = Vector((-KNEE_D.z, 0, KNEE_D.x))


def below(t, h=0.0, y=0.0):
    """A point along the shin: how far from the knee, how far in front of the bone."""
    return KNEE_ + KNEE_D * t + FRONT * h + YY * y


JACK_A, JACK_B = below(1.2, 1.5), below(21.6, 1.1)
JU = (JACK_B - JACK_A).normalized()
JN = Vector((-JU.z, 0, JU.x))
LEN = (JACK_B - JACK_A).length


def jack(t, h=0.0, y=0.0):
    """A point on the jack: how far down it, how far out of its axis."""
    return JACK_A + JU * t + JN * h + YY * y


def collar(q, k, t, half, r, ch, bolts=True):
    cyl(k, ch, jack(t - half), jack(t + half), r, 14)
    if bolts:
        for s in (-1, 1):
            hexb(q, jack(t, 0, s * r), (0, s, 0), 0.4)
        hexb(q, jack(t, r), JN, 0.4)


def square_block(k, ch, t0, t1, w, c=0.7):
    sec = [(-w + c, -w), (w - c, -w), (w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c)]
    k.loft(ch, I4, [[jack(t, h, y) for y, h in sec] for t in (t0, t1)])


def shin(q, k):
    joint(k, q, KNEE_, 3.5, 2.35, "Primary", 4)
    # the rocker over the knee: two steel links, and a painted guard in steps
    for s in (-1, 1):
        # each link ends in a steel ring round the barrel
        cyl(k, "Ivory", P(KNEE_.x, KNEE_.z, s * 1.2), P(KNEE_.x, KNEE_.z, s * 2.1), 2.7, 14)
        plate(k, "Ivory", [(3.6, 14.8), (-0.6, 14.8), (-1.4, 16.0), (-1.2, 16.8), (0.4, 17.7), (3.6, 16.8), (4.0, 15.8)], s * 1.3, s * 1.95, 0.14)
        for x, z in ((-0.4, 16.55), (2.7, 16.65)):
            cyl(k, "Hardware", P(x, z, s * 1.8), P(x, z, s * 2.4), 0.55, 8)
            hexb(q, (x, s * 2.4, z), (0, s, 0), 0.38)
    for ch, pts, w, th in (
        ("Primary", [(-2.4, 16.4), (-0.6, 18.3), (2.4, 18.4), (4.6, 16.6)], 2.0, 0.6),
        ("Accent", [(-0.9, 18.45), (0.2, 19.15), (2.0, 19.2), (3.1, 18.5)], 1.35, 0.5),
    ):
        rings = [[P(x, z + dz, y) for y, dz in ((-w, -th), (-w, 0), (-w * 0.7, 0.35), (w * 0.7, 0.35), (w, 0), (w, -th))] for x, z in pts]
        k.loft(ch, I4, rings)
    for y in (-0.7, 0.7):
        bar(k, "Hardware", P(0.5, 19.55, y), P(1.7, 19.57, y), 0.25, 0.16)
    # the bone behind the jack, with the brackets that carry it
    bar(k, "Hardware", KNEE_, below(21.6, -0.4), 0.95, 0.8)
    for t in (3.0, 13.6, 20.6):
        bar(k, "Ivory", below(t, -1.0), below(t, 1.0), 1.5, 0.65)
        for s in (-1, 1):
            hexb(q, below(t, -0.1, s * 1.5), (0, s, 0), 0.4)
    # the barrel, orange, with a square head, clamps and a fat gland
    spun(k, "Primary", jack(0.0), jack(12.0), [(0, 1.9), (0.06, 2.45), (1, 2.45)], 14)
    square_block(k, "Secondary", 0.3, 2.7, 2.65)
    for s in (-1, 1):
        for t in (0.85, 2.15):
            hexb(q, jack(t, 0, s * 2.65), (0, s, 0), 0.4)
    collar(q, k, 5.6, 0.55, 2.8, "Accent")
    collar(q, k, 8.9, 0.3, 2.68, "Hardware", False)
    collar(q, k, 12.2, 0.75, 3.05, "Secondary")
    collar(q, k, 13.2, 0.3, 2.3, "Hardware", False)
    for s in (-1, 1):
        # a number plate on each flank of the barrel
        y = s * 2.75
        pts = [jack(6.4, -1.35), jack(11.2, -1.35), jack(11.2, 1.35), jack(6.4, 1.35)]
        plate(k, "Secondary", [xz(p) for p in pts], y - s * 0.55, y, 0.12)
        right = -JU
        if (YY * s).cross(right).z < 0:
            right = -right
        digits(k, jack(8.8, 0, s * 2.74), right, (YY * s).cross(right), "86", 1.9, "Hardware")
        for t, h in ((6.75, -1.0), (6.75, 1.0), (10.85, -1.0), (10.85, 1.0)):
            hexb(q, jack(t, h, y), (0, s, 0), 0.32)
        # the oil pipe down the flank
        hose(k, [jack(1.4, -1.0, s * 3.0), jack(4.0, -2.6, s * 2.3), jack(9.0, -3.1, s * 1.9), jack(12.4, -2.8, s * 2.2), jack(17.0, -2.0, s * 2.0), jack(20.4, -0.4, s * 2.3)], 0.3, "Accent")
    # on the front: a valve block, a hatch and a ratchet strap round the barrel
    bar(k, "Ivory", jack(3.2, 2.55), jack(4.8, 2.55), 1.2, 0.35)
    for y in (-0.6, 0.6):
        hexb(q, jack(4.0, 2.9, y), JN, 0.42)
    bar(k, "Accent", jack(6.6, 2.5), jack(8.4, 2.5), 1.3, 0.32)
    bar(k, "Hardware", jack(7.0, 2.85), jack(8.0, 2.85), 0.8, 0.16)
    ring = [jack(10.3, math.cos(a) * 2.62, math.sin(a) * 2.62) for a in (TAU * i / 12 for i in range(12))]
    k.bent("Gold", ring + ring[:2], [0.9] * 14, 0.28, JU, 0.04)
    bar(k, "Ivory", jack(9.9, 2.85, 0.5), jack(10.9, 2.85, 0.5), 0.55, 0.3)
    bar(k, "Primary", jack(10.6, 3.08, 0.5), jack(11.7, 3.08, 0.5), 0.42, 0.18)
    # the bright rod, with a wiper ring and a clamp, down into a forked eye
    spun(k, "Ivory", jack(13.0), jack(19.4), [(0, 1.35), (1, 1.35)], 10)
    for t, r, ch in ((15.4, 1.65, "Hardware"), (17.6, 1.65, "Accent")):
        cyl(k, ch, jack(t - 0.35), jack(t + 0.35), r, 10)
    square_block(k, "Accent", 19.0, 21.2, 1.75, 0.5)
    for s in (-1, 1):
        for t in (19.55, 20.65):
            hexb(q, jack(t, 0, s * 1.75), (0, s, 0), 0.38)
        # tie rods beside the bright rod
        a, b = jack(12.6, 0.2, s * 2.45), jack(20.2, 0.2, s * 2.0)
        cyl(k, "Hardware", a, b, 0.34, 6)
        for t in (0.33, 0.66):
            c, u = a.lerp(b, t), (b - a).normalized()
            cyl(k, "Primary", c - u * 0.35, c + u * 0.35, 0.56, 6)


def foot(q, k):
    joint(k, q, ANKLE_, 3.0, 2.15, "Accent", 4)
    u = (TIP_ - ANKLE_).normalized()
    n = Vector((-u.z, 0, u.x))  # outward

    def spine(t, off=0.0, y=0.0):
        """The middle of the claw: it bows outward and hooks back in at the point."""
        return ANKLE_.lerp(TIP_, t) + n * (0.5 * math.sin(math.pi * t) + off) + YY * y

    def tooth(ch, stations, c=0.3):
        rings = []
        for t, w, d, off in stations:
            sec = [(-w * (1 - c), -d), (w * (1 - c), -d), (w, -d * c), (w, d * c), (w * (1 - c), d), (-w * (1 - c), d), (-w, d * c), (-w, -d * c)]
            rings.append([spine(t, off + h, y) for y, h in sec])
        k.loft(ch, I4, rings)

    tooth("Hardware", [(t, w, d, 0) for t, w, d in ((0.05, 1.7, 1.5), (0.3, 1.8, 1.6), (0.55, 1.45, 1.35), (0.8, 0.9, 0.9), (1.0, 0.12, 0.1))])
    # the orange point, a steel collar above it and a wear rib along the back
    tooth("Primary", [(t, w, d, 0) for t, w, d in ((0.58, 1.65, 1.55), (0.72, 1.3, 1.25), (0.86, 0.82, 0.8))])
    tooth("Ivory", [(t, w, d, 0) for t, w, d in ((0.51, 1.95, 1.8), (0.59, 1.9, 1.75))])
    tooth("Ivory", [(t, 0.55, 0.3, off) for t, off in ((0.08, 1.65), (0.3, 1.75), (0.5, 1.5))])
    for t in (0.14, 0.27, 0.4):
        hexb(q, spine(t, 2.05), n, 0.42)
    for y in (-0.55, 0.55):
        hexb(q, spine(0.66, 1.42, y), n, 0.32)
    for t in (0.2, 0.34):
        bar(k, "Accent", spine(t, -1.75), spine(t + 0.09, -1.72), 1.3, 0.3)
    for s in (-1, 1):
        # a bucket cheek on each side, with a short side tooth under it
        pts = [spine(t, h) for t, h in ((0.1, -1.3), (0.08, 1.2), (0.3, 1.45), (0.47, 0.6), (0.47, -0.5), (0.4, -1.2))]
        plate(k, "Secondary", [xz(p) for p in pts], s * 1.6, s * 2.45, 0.2)
        for t, h in ((0.16, -0.6), (0.16, 0.6), (0.36, 0.3)):
            p = spine(t, h)
            hexb(q, (p.x, s * 2.45, p.z), (0, s, 0), 0.38)
        pts = [spine(t, h) for t, h in ((0.36, -0.9), (0.4, 0.4), (0.51, 0.35), (0.51, -0.75))]
        plate(k, "Ivory", [xz(p) for p in pts], s * 1.75, s * 2.3, 0.1)
        p = spine(0.24, -0.1)
        cyl(k, "Hardware", p + YY * s * 2.35, p + YY * s * 2.85, 0.7, 8)
    piston(k, P(9.2, -5.0, 0), spine(0.38, -1.9), 0.5, "Primary")


def build():
    b = Remake("SalvageArchSpiderLeg3", (30, 12, 40), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        k = b.node("keep" + name, soft=0)
        make(k, k)
    return b
