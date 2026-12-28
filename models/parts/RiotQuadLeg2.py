"""Door Breaker: a riot vehicle's four-legged mech leg built as a door ram, a heavy white ram head high over the knee on a black barrel.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved; the finish
follows riot vehicles (https://inkasarmored.com/inkas-armored-riot-control-vehicle/ and
https://www.army-technology.com/products/little-bear-riot-vehicle/). y is forward, z is up, x is sideways.
Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from parts.RiotQuadLeg import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000


def thigh(q):
    """Two big cylinders on top drive the knee, between two white yoke blocks."""
    A = THIGH
    bone(q, 1.4, 1.2)
    under_rams(q)
    for t0, t1 in ((1.6, 4.4), (12.4, 15.2)):
        flat(q, "Primary", A, oct_(t0, t1, 4.2, 4.2, 0.8), 0.6, 3.9, 0.35)
        flat(q, "Secondary", A, oct_(t0 + 0.4, t1 - 0.4, 3.4, 3.4, 0.6), 3.7, 4.55, 0.22)
        for s in (-1, 1):
            if t0 < 5:
                hexb(q, A((t0 + t1) / 2, 4.55, s * 2.0), A.n, 0.34)
            hexb(q, A((t0 + t1) / 2, 2.3, s * 4.2), (0, s, 0), 0.4, "Accent")
    for s in (-1, 1):
        y = s * 2.25
        spun(q, "Primary", A(4.2, 2.7, y), A(10.2, 2.7, y), [(0, 1.6), (0.1, 2.0), (0.9, 2.0), (1, 1.7)], 14)
        spun(q, "Detail", A(10.0, 2.7, y), A(12.8, 2.7, y), [(0, 1.0), (1, 1.0)], 8)
        cyl(q, "Accent", A(9.3, 2.7, y), A(10.5, 2.7, y), 2.25, 14)
        cyl(q, "Secondary", A(5.4, 2.7, y), A(7.6, 2.7, y), 2.2, 14)
        for t in (6.5,):
            hexb(q, A(t, 4.8, y), A.n, 0.3)
        rambar(q, [A(3.4, 3.0, s * 4.0), A(5.4, 3.4, s * 4.9), A(11.6, 3.4, s * 4.9), A(13.6, 3.0, s * 4.0)], 0.4, clamps=((1, 0.5),))
        side(q, "Primary", A, [(5.0, 0.8), (11.6, 0.8), (10.6, -1.0), (6.0, -1.0)], s * 1.5, s * 2.6, 0.2)
        side(q, "Secondary", A, [(6.2, 0.45), (10.2, 0.45), (9.6, -0.65), (6.8, -0.65)], s * 2.5, s * 2.95, 0.14)


R = Axis((-3.14, 0, 18.9), (8.44, 0, 0.29))  # the ram
L = Axis((5.4, 0, 0.7), (12.6, 0, -10.6))  # the blade under it


def head(q):
    """The heavy flat head: a white drum with a bolted striking face and a black and yellow band."""
    spun(q, "Secondary", R(0.35), R(5.2), [(0, 3.9), (0.1, 4.6), (0.72, 4.6), (1, 3.8)], 14)
    spun(q, "Hardware", R(0.0), R(0.7), [(0, 3.3), (0.5, 3.6), (1, 3.6)], 14)
    spun(q, "Secondary", R(-0.3), R(0.1), [(0, 2.35), (1, 2.5)], 14)
    spun(q, "Primary", R(-0.5), R(-0.2), [(0, 1.45), (1, 1.6)], 14)
    spun(q, "Accent", R(-0.75), R(-0.4), [(0, 0.8), (1, 0.95)], 14)
    side_y = V(0, 1, 0)
    for i in range(5):
        a = TAU * i / 5 + 0.5
        d = R.n * math.cos(a) + side_y * math.sin(a)
        hexb(q, R(0.0) + d * 2.95, -R.u, 0.36)
    # the black band, built facet by facet so that the yellow slashes lie flat in it
    def on(t, k, r):
        a = TAU * k / 14
        return R(t) + (R.n * math.cos(a) + side_y * math.sin(a)) * r

    q.loft("Primary", I4, [[on(t, k + 0.5, r) for k in range(14)] for t, r in ((2.1, 4.6), (2.33, 4.95), (3.37, 4.95), (3.6, 4.6))])
    for k in range(0, 14, 2):  # every second facet: the ones in between carry the ram bars
        def face_(t, f, lift):
            return on(t, k - 0.5, 4.95 + lift).lerp(on(t, k + 0.5, 4.95 + lift), f)

        q.loft("Accent", I4, [[face_(t, f, lift) for t, f in ((2.36, 0.06), (2.36, 0.62), (3.34, 0.94), (3.34, 0.38))] for lift in (-0.1, 0.17)])
    for i in range(4):
        a = TAU * i / 4 + 0.8
        d = R.n * math.cos(a) + side_y * math.sin(a)
        beam(q, "Hardware", R(0.8) + d * 4.6, R(2.15) + d * 4.6, 0.4, 0.4)
        hexb(q, R(1.3) + d * 4.95, d, 0.36)


def shin(q):
    drum(q, KNEE, 3.6, 2.9)
    head(q)
    spun(q, "Primary", R(5.0), R(R.len), [(0, 3.0), (0.05, 3.35), (0.95, 3.35), (1, 2.8)], 14)
    for t in (9.2, 18.4):
        cyl(q, "Accent", R(t - 0.8), R(t + 0.8), 3.85, 14)
        cyl(q, "Hardware", R(t, 0, -5.4), R(t, 0, 5.4), 0.8, 8)
        for s in (-1, 1):
            cyl(q, "Detail", R(t, 0, s * 5.2), R(t, 0, s * 5.9), 1.05, 8)
        for i in range(3):
            a = TAU * i / 3 - 0.6
            d = R.n * math.cos(a) + V(0, math.sin(a), 0)
            hexb(q, R(t) + d * 3.85, d, 0.34)
    for t in (6.1,):
        cyl(q, "Hardware", R(t - 0.3), R(t + 0.3), 3.65, 14)
    # struts from the knee to the collars
    for s in (-1, 1):
        beam(q, "Hardware", KNEE + V(0, s * 3.0, 0), R(9.2, -2.6, s * 3.2), 0.7, 0.7)
        beam(q, "Hardware", KNEE + V(0, s * 3.0, 0), R(18.4, -2.6, s * 3.2), 0.6, 0.6)
    # hinged shield plates on the outer face, mesh over the upper one
    for t0, t1 in ((10.4, 17.2),):
        flat(q, "Hardware", R, oct_(t0, t1, 2.9, 2.9, 0.8), 2.8, 3.7, 0.2)
        flat(q, "Secondary", R, oct_(t0 + 0.4, t1 - 0.4, 2.4, 2.4, 0.6), 3.55, 4.25, 0.2)
        for t in (12.6, 14.4):
            flat(q, "Primary", R, oct_(t - 0.35, t + 0.35, 1.5, 1.5, 0.15), 4.15, 4.5, 0.1)
        guard(q, R, t0 + 0.6, t1 - 0.6, 2.2, 4.25, 0.6, 3, 3)
    for i in range(8):  # a warning band bent round the bottom of the barrel
        a0, a1 = math.radians(-48 + 12 * i), math.radians(-48 + 12 * (i + 1))
        rings = []
        for t, turn in ((19.55, -0.07), (20.95, 0.09)):
            q_ = [R(t) + (R.n * math.cos(a + turn) + V(0, 1, 0) * math.sin(a + turn)) * h for a, h in ((a0, 3.1), (a0, 3.56), (a1, 3.56), (a1, 3.1))]
            rings.append(q_)
        q.loft("Accent" if i % 2 == 0 else "Primary", I4, rings)
    for s in (-1, 1):
        hinge(q, R(10.2, 3.4, s * 1.4), 1.6, 0.5)
        # flank covers on the barrel, and the ram bars
        side(q, "Secondary", R, [(10.6, -1.6), (16.8, -1.6), (16.8, 0.8), (15.8, 1.7), (11.6, 1.7), (10.6, 0.8)], s * 3.0, s * 3.75, 0.25)
        for i in range(3):
            t = 12.0 + i * 1.5
            side(q, "Primary", R, [(t, -0.9), (t + 0.65, -0.9), (t + 1.05, 1.0), (t + 0.4, 1.0)], s * 3.7, s * 3.98, 0.1)
        for t, h in ((11.0, -1.1), (16.4, -1.1)):
            hexb(q, R(t, h, s * 3.75), (0, s, 0), 0.3)
        bar_end = R(3.0, 1.1, s * 5.05)
        way = (bar_end - R(3.0)).normalized()
        cyl(q, "Detail", bar_end - way * 0.7, bar_end + way * 0.7, 0.85, 8)  # the clamp that holds the bar on the band
        hexb(q, bar_end + way * 0.68, way, 0.36)
        rambar(q, [bar_end, R(7.0, 1.4, s * 6.3), R(17.0, 1.4, s * 6.3), R(20.6, 0.2, s * 3.4)], 0.5, clamps=((1, 0.22), (1, 0.82)), bands=((1, 0.52),))
        cyl(q, "Hardware", R(9.2, 1.3, s * 3.4), R(9.2, 1.3, s * 6.3), 0.45, 6)
    # the blade under the ram: black, with two white shields and warning edges
    side(q, "Primary", L, [(-0.6, -2.8), (3.2, -3.9), (8.0, -2.9), (12.8, -1.1), (12.8, 0.6), (4.0, 1.9), (-0.6, 1.5)], -2.4, 2.4, 0.45)
    flat(q, "Hardware", L, oct_(0.6, 11.8, 3.3, 2.0, 0.9), 0.7, 1.75, 0.25)
    flat(q, "Secondary", L, oct_(1.1, 5.8, 2.7, 2.5, 0.7), 1.6, 2.4, 0.22)
    flat(q, "Secondary", L, oct_(6.8, 11.2, 2.2, 1.55, 0.6), 1.35, 2.15, 0.22)
    hinge(q, L(6.3, 1.9, 0), 2.4, 0.55)
    stripe_out(q, L, 4.6, 2.42, 4.6, 1.0, 4)
    stripe_out(q, L, 10.2, 2.17, 2.8, 0.9, 3)
    for s in (-1, 1):
        for t, y in ((2.0, 1.9), (7.8, 1.5)):
            hexb(q, L(t, 2.45 if t < 6 else 2.2, s * y), L.n, 0.34)
        side(q, "Secondary", L, [(1.0, -2.3), (3.3, -3.0), (7.0, -2.3), (7.6, 0.1), (1.0, 0.4)], s * 2.3, s * 2.9, 0.2)
        for t in (2.0, 5.6):
            hexb(q, L(t, -0.6, s * 2.9), (0, s, 0), 0.34)
        rambar(q, [L(0.6, 1.0, s * 2.8), L(3.0, 1.4, s * 4.0), L(8.0, 0.8, s * 3.6), L(11.0, 0.2, s * 2.0)], 0.38)
    # rams and hoses on the inside of the bend
    for s in (-1, 1):
        # the rams run in front of the blade and end in an eye on a bracket that stands out of it
        ram(q, KNEE + V(0.2, s * 1.9, -3.4), L(7.4, -4.3, s * 1.9), 0.66)
        side(q, "Hardware", L, [(5.9, -1.2), (9.1, -1.2), (8.1, -4.6), (6.9, -4.6)], s * 1.13, s * 1.62, 0.15)
        hexb(q, L(7.4, -4.3, s * 2.79), (0, s, 0), 0.4, "Accent")
        hose(q, [R(7.0, -3.2, s * 1.6), R(12.0, -5.0, s * 2.8), R(19.0, -4.4, s * 2.8), L(4.0, -2.0, s * 2.0)], 0.4, (0.25, 0.7))
    cyl(q, "Accent", KNEE + V(0.2, -2.7, -3.4), KNEE + V(0.2, 2.7, -3.4), 0.6, 8)
    beam(q, "Hardware", KNEE, KNEE + V(0.2, 0, -3.4), 1.2, 0.8)
    collar(q)


def foot(q):
    """One long point under stepped collars, as of a breaching spike."""
    A = Axis(ANKLE, TIP)
    n = A.len
    ankle(q, 2.95)  # wider than the cheeks under it, so that they never cut its caps
    spun(q, "Hardware", A(0.4), A(3.4), [(0, 1.5), (0.5, 1.75), (1, 1.6)], 10)
    spun(q, "Accent", A(3.1), A(4.3), [(0, 1.9), (0.2, 2.15), (0.8, 2.15), (1, 1.9)], 14)
    spun(q, "Primary", A(4.2), A(5.6), [(0, 1.75), (1, 1.6)], 14)
    spun(q, "Hardware", A(5.4), A(n), [(0, 1.45), (0.35, 1.0), (1, 0.08)], 6)
    for s in (-1, 1):
        side(q, "Primary", A, [(-0.4, -1.5), (2.2, -2.5), (4.6, -1.15), (2.9, -0.6), (-0.4, 0.8)], s * 1.55, s * 2.35, 0.22)
        side(q, "Secondary", A, [(0.4, -1.3), (2.1, -1.95), (3.5, -1.15), (2.3, -0.8), (0.4, 0.1)], s * 2.25, s * 2.7, 0.14)
        hexb(q, A(1.8, -1.1, s * 2.7), (0, s, 0), 0.36, "Accent")
    flat(q, "Hardware", A, oct_(0.4, 4.4, 1.6, 1.3, 0.5), 1.0, 2.0, 0.22)
    flat(q, "Secondary", A, oct_(0.8, 3.8, 1.15, 0.95, 0.35), 1.85, 2.5, 0.18)
    for t in (1.5, 3.0):
        hexb(q, A(t, 2.5, 0), A.n, 0.34)


def build():
    return make("RiotQuadLeg2", thigh, shin, foot)
