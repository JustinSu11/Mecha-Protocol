"""Picket Line: a riot vehicle's four-legged mech leg whose blade is four separate riot shields bolted across two tube rails.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved; the finish
follows riot vehicles (https://inkasarmored.com/inkas-armored-riot-control-vehicle/ and
https://www.army-technology.com/products/little-bear-riot-vehicle/). y is forward, z is up, x is sideways.
Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from parts.RiotQuadLeg import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000


def thigh(q):
    """Two shields on edge with the bone bare between them."""
    A = THIGH
    bone(q)
    under_rams(q, hoses=False)
    for s in (-1, 1):
        side(q, "Primary", A, [(1.6, -0.9), (3.0, -2.2), (13.6, -2.2), (15.2, -0.6), (15.2, 2.8), (13.4, 3.9), (3.2, 3.9), (1.6, 2.4)], s * 2.4, s * 3.5, 0.3)
        side(q, "Secondary", A, [(2.5, -0.6), (3.6, -1.5), (13.0, -1.5), (14.2, -0.4), (14.2, 2.3), (12.8, 3.1), (3.8, 3.1), (2.5, 2.0)], s * 3.4, s * 4.1, 0.22)
        side(q, "Primary", A, [(4.6, 0.6), (10.2, 0.6), (10.2, 2.1), (5.4, 2.1)], s * 4.0, s * 4.4, 0.14)
        for t in (5.8, 7.4, 9.0):
            side(q, "Detail", A, [(t, 0.9), (t + 0.6, 0.9), (t + 0.6, 1.8), (t, 1.8)], s * 4.35, s * 4.6, 0.08)
        stripe_flank(q, A, 8.4, -0.7, s * 4.12, 9.0, 1.0, 6)
        for t, h in ((3.6, 1.7), (12.6, 2.0), (12.6, 0.6), (3.6, 0.2)):
            hexb(q, A(t, h, s * 4.1), (0, s, 0), 0.34)
        hinge(q, A(11.4, 3.9, s * 2.9), 1.5, 0.45)
    for t in (4.6, 11.4):
        cyl(q, "Hardware", A(t, 2.6, -2.6), A(t, 2.6, 2.6), 0.75, 8)
        cyl(q, "Accent", A(t, 2.6, -0.8), A(t, 2.6, 0.8), 1.05, 10)
        beam(q, "Hardware", A(t, 1.0, 0), A(t, 2.6, 0), 0.5, 0.5)
    guard(q, A, 5.8, 10.2, 2.2, 3.4, 0.6, 2, 3)


# The two rails under the shields.
R = Axis((-3.89, 0, 16.2), (12.4, 0, -10.6))
BOARDS = ((-1.3, 5.2, 6.6, 3.3), (7.0, 13.4, 7.9, 2.9), (15.3, 21.6, 7.4, 2.6), (23.6, 29.6, 6.1, 2.3))  # from, to, half width, face


def board(q, t0, t1, w, h, i):
    """One riot shield across the rails: a black rim bent at the sides, a plate on it, bolts and clamps."""
    face = "Primary" if i == 1 else "Secondary"
    rim = "Hardware" if i == 1 else "Primary"
    flat(q, rim, R, oct_(t0, t1, w * 0.72, w * 0.72, 0.8), h - 2.0, h - 0.4, 0.3)
    flat(q, face, R, oct_(t0 + 0.5, t1 - 0.5, w * 0.68, w * 0.68, 0.7), h - 0.55, h + 0.25, 0.25)
    for s in (-1, 1):
        # the wing that bends back
        for ch, a, b, y0, y1, h0, h1 in ((rim, t0 + 0.2, t1 - 0.2, 0.66, 1.0, h - 0.95, h - 1.85), (face, t0 + 0.75, t1 - 0.75, 0.68, 0.91, h - 0.3, h - 0.95)):
            th = 0.9 if ch == rim else 0.6
            sec = [(w * y0, h0), (w * y1, h1), (w * y1, h1 - th), (w * y0, h0 - th)]
            q.loft(ch, I4, [[R(t, hh, s * y) for y, hh in sec] for t in (a, b)])
        dress_wing(q, s, t0, t1, w, h, i)
        for t in (t0 + 1.0, t1 - 1.0):
            hexb(q, R(t, h + 0.25, s * w * 0.56), R.n, 0.36)
        # clamp to the rail and a bolt under it
        spun(q, "Detail", R((t0 + t1) / 2 - 0.9, -0.2, s * 2.45), R((t0 + t1) / 2 + 0.9, -0.2, s * 2.45), [(0, 1.15), (1, 1.15)], 6)
        # a rib on the back of the wing
        m = (t0 + t1) / 2
        sec = [(w * 0.7, h - 1.8), (w * 0.95, h - 2.45), (w * 0.95, h - 3.05), (w * 0.7, h - 2.4)]
        q.loft("Secondary", I4, [[R(t, hh, s * y) for y, hh in sec] for t in (m - 0.55, m + 0.55)])
        if i in (1, 2):
            hexb(q, R((t0 + t1) / 2, -1.35, s * 2.45), -R.n, 0.4)
    for s in (-1, 1):
        if i in (0, 3):  # covers on the back, where it shows
            flat(q, "Secondary", R, [(t0 + 0.5, s * 3.15), (t1 - 0.5, s * 3.15), (t1 - 0.5, s * (w * 0.7 - 0.6)), (t1 - 1.1, s * w * 0.7), (t0 + 1.1, s * w * 0.7), (t0 + 0.5, s * (w * 0.7 - 0.6))], h - 1.9, h - 2.55)
            hexb(q, R((t0 + t1) / 2, h - 2.55, s * (w * 0.35 + 1.6)), -R.n, 0.42)
    # behind: a cross stiffener
    cyl(q, "Detail", R((t0 + t1) / 2, h - 2.4, -w * 0.66), R((t0 + t1) / 2, h - 2.4, w * 0.66), 0.45, 6)


def dress_wing(q, s, t0, t1, w, h, i):
    """What keeps a bent wing from being a blank slab: a slit or a warning edge along its middle and two bolts."""
    lean = Vector((0.0, 0.65, 0.23 * w)).normalized()  # (-, out to the side, out of the face)

    def on(t, f, lift=0.0):
        return R(t, h - 0.3 - 0.65 * f + lift * lean.z, s * (w * (0.68 + 0.23 * f) + lift * lean.y))

    def patch(ch, a, b, shift=0.0, f0=0.28, f1=0.66, lift=0.17):
        q.loft(ch, I4, [[on(t, f, up) for t, f in ((a, f0), (b, f0), (b + shift, f1), (a + shift, f1))] for up in (-0.08, lift)])

    a, b = t0 + 2.0, t1 - 2.0
    if i == 2:
        n = 5
        step = (b - a) / n
        for k in range(n):
            patch("Accent" if k % 2 == 0 else "Primary", a + step * k, a + step * (k + 1), 0.3, 0.2, 0.72)
    else:
        patch("Detail" if i == 1 else "Primary", a, b)
    out = R.n * lean.z + Vector((0, s * lean.y, 0))
    for t in (t0 + 1.35, t1 - 1.35):
        hexb(q, on(t, 0.47), out, 0.34)


def shin(q):
    drum(q, KNEE, 3.6, 2.9)
    for s in (-1, 1):
        rambar(q, [R(-0.8, -0.1, s * 2.45), R(14.0, -0.1, s * 2.45), R(30.4, -0.1, s * 2.45)], 0.8, clamps=((0, 0.42), (1, 0.38)), bands=())
        beam(q, "Hardware", KNEE + V(0, s * 2.9, 0), R(3.0, -0.2, s * 2.45), 0.7, 0.7)
        beam(q, "Hardware", KNEE + V(0, s * 2.9, 0), R(14.6, -0.3, s * 2.45), 0.7, 0.7)
    for s in (-1, 1):  # a cap and a clamp on the upper end of each rail
        cyl(q, "Accent", R(-1.0, -0.1, s * 2.45), R(-0.3, -0.1, s * 2.45), 1.05, 8)
        cyl(q, "Detail", R(1.3, -0.1, s * 2.45), R(2.3, -0.1, s * 2.45), 1.15, 8)
    for i, (t0, t1, w, h) in enumerate(BOARDS):
        board(q, t0, t1, w, h, i)
    for t in (6.1, 14.3, 22.6):
        cyl(q, "Hardware", R(t, -0.1, -3.4), R(t, -0.1, 3.4), 0.65, 8)
        cyl(q, "Accent", R(t, -0.1, -1.2), R(t, -0.1, 1.2), 1.0, 10)
    # each shield has its own face: a vision slot, a mesh guard, a hatch, a warning wall
    t0, t1, w, h = BOARDS[0]
    flat(q, "Primary", R, oct_(0.3, 2.9, 2.8, 2.8, 0.5), h + 0.1, h + 0.75)
    flat(q, "Detail", R, oct_(1.0, 1.55, 2.2, 2.2, 0.15), h + 0.65, h + 1.05, 0.1)
    stripe_out(q, R, 3.9, h + 0.32, w * 1.2, 0.9, 5)
    t0, t1, w, h = BOARDS[1]
    flat(q, "Secondary", R, oct_(8.4, 12.0, 3.4, 3.4, 0.6), h + 0.15, h + 0.6)
    guard(q, R, 8.3, 12.1, 3.5, h + 0.55, 0.6, 3, 4)
    t0, t1, w, h = BOARDS[2]
    flat(q, "Hardware", R, oct_(16.4, 20.5, 2.9, 2.9, 0.7), h + 0.1, h + 0.65)
    flat(q, "Secondary", R, oct_(16.9, 20.0, 2.4, 2.4, 0.5), h + 0.55, h + 1.05)
    for t in (17.7, 19.1):
        flat(q, "Primary", R, oct_(t - 0.3, t + 0.3, 1.5, 1.5, 0.15), h + 0.95, h + 1.3, 0.1)
    for s in (-1, 1):
        hinge(q, R(16.4, h + 0.75, s * 1.4), 1.5, 0.45)
        hexb(q, R(19.6, h + 1.05, s * 1.8), R.n, 0.34, "Accent")
    t0, t1, w, h = BOARDS[3]
    stripe_out(q, R, 25.4, h + 0.32, w * 1.15, 1.3, 4)
    stripe_out(q, R, 27.8, h + 0.32, w * 1.15, 1.3, 4)
    # in the gaps between the shields: a lamp box, cooler fins and hoses
    for t in (6.1, 14.3, 22.6):
        flat(q, "Primary", R, oct_(t - 0.55, t + 0.55, 1.5, 1.5, 0.25), 0.3, 1.5, 0.2)
        for s in (-1, 1):
            hexb(q, R(t, 1.5, s * 0.8), R.n, 0.34, "Accent")
    # the works and two rams on the inside of the bend
    keel(q, R, 8.0, 26.6, -3.9, -0.6, 1.3, 2)
    # the dark core runs on down to the cuff in one taper
    side(q, "Hardware", R, [(23.6, -3.75), (25.2, -3.7), (29.8, -2.5), (29.8, -0.6), (23.6, -0.6)], -1.15, 1.15, 0.25)
    for s in (-1, 1):
        side(q, "Secondary", R, [(25.4, -3.0), (28.6, -2.25), (28.6, -1.1), (25.4, -1.1)], s * 1.0, s * 1.6, 0.14)
        hexb(q, R(26.6, -1.9, s * 1.6), (0, s, 0), 0.34)
    for s in (-1, 1):
        ram(q, KNEE + V(-0.3, s * 2.1, -3.2), R(23.4, -3.0, s * 2.1), 0.66)
        cyl(q, "Hardware", R(23.4, -3.0, s * 0.8), R(23.4, -3.0, s * 2.7), 0.8, 8)
        hose(q, [KNEE + V(-1.6, s * 3.0, -2.0), R(10.0, -5.0, s * 3.4), R(17.0, -3.8, s * 3.2), R(21.0, -1.6, s * 2.4)], 0.38, (0.3, 0.7))
    cyl(q, "Accent", KNEE + V(-0.3, -2.9, -3.2), KNEE + V(-0.3, 2.9, -3.2), 0.6, 8)
    beam(q, "Hardware", KNEE, KNEE + V(-0.3, 0, -3.2), 1.2, 0.8)
    collar(q)


def foot(q):
    """A pile driver: a stepped collar over one long plain spike."""
    A = Axis(ANKLE, TIP)
    n = A.len
    ankle(q, 2.95)  # wider than the cheeks under it, so that they never cut its caps
    spun(q, "Hardware", A(0.4), A(2.4), [(0, 1.5), (1, 1.6)], 10)
    spun(q, "Secondary", A(1.9), A(3.5), [(0, 2.0), (0.2, 2.4), (0.8, 2.4), (1, 2.0)], 14)
    spun(q, "Primary", A(3.4), A(4.1), [(0, 1.7), (1, 1.7)], 14)
    spun(q, "Accent", A(4.0), A(5.0), [(0, 2.0), (0.25, 2.2), (0.75, 2.2), (1, 1.8)], 14)
    spun(q, "Primary", A(4.9), A(5.9), [(0, 1.4), (1, 1.3)], 10)
    spun(q, "Hardware", A(5.7), A(n), [(0, 1.15), (0.2, 1.2), (1, 0.07)], 6)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        d = A.n * math.cos(a) + V(0, math.sin(a), 0)
        hexb(q, A(2.7) + d * 2.38, d, 0.38)
        beam(q, "Detail", A(0.8) + d * 1.7, A(2.1) + d * 2.0, 0.3, 0.3)
    for s in (-1, 1):
        side(q, "Primary", A, [(-0.4, -1.4), (2.0, -1.6), (2.0, 0.4), (-0.4, 0.8)], s * 2.1, s * 2.75, 0.2)
        hexb(q, A(0.7, -0.5, s * 2.75), (0, s, 0), 0.38, "Accent")


def build():
    return make("RiotQuadLeg3", thigh, shin, foot)
