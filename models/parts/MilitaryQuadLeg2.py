"""Reactive Armor: an army four-legged mech leg whose blade is two columns of tank armor bricks on a black plate, with twin pods on the thigh and a hooked claw.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from parts.MilitaryQuadLeg import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000


def block(q, ch, A, rows, c=0.6):
    """A thick armor block through rows of (t, y0, y1, back, front), its long edges cut."""
    rings = []
    for t, y0, y1, hb, hf in rows:
        k = min(c, (y1 - y0) * 0.3, (hf - hb) * 0.3)
        o = [(y0 + k, hb), (y1 - k, hb), (y1, hb + k), (y1, hf - k), (y1 - k, hf), (y0 + k, hf), (y0, hf - k), (y0, hb + k)]
        rings.append([A(t, h, y) for y, h in o])
    q.loft(ch, I4, rings)


def thigh(q):
    """Twin armor pods with a deep slot between them."""
    A = THIGH
    bone(q)
    under_rams(q)
    for s in (-1, 1):
        def span(t, a, b, hb, hf, s=s):
            return (t, a, b, hb, hf) if s > 0 else (t, -b, -a, hb, hf)

        block(q, "Primary", A, [span(2.4, 1.3, 3.0, -0.3, 2.0), span(3.6, 1.1, 3.8, -1.3, 3.5), span(9.2, 1.1, 4.3, -1.6, 4.5)])
        block(q, "Primary", A, [span(9.8, 1.1, 4.3, -1.6, 4.5), span(13.4, 1.1, 4.2, -1.3, 4.2), span(14.7, 1.3, 3.6, -0.5, 3.0)])
        block(q, "Hardware", A, [span(8.9, 1.3, 3.8, -1.2, 3.9), span(10.1, 1.3, 3.8, -1.2, 3.9)])
        # a bolted lid on the roof of each half
        for t0, t1 in ((3.9, 8.6), (10.2, 13.2)):
            F = Axis(A(t0, 3.55 if t0 < 5 else 4.5, s * 2.65), A(t1, 4.45 if t0 < 5 else 4.3, s * 2.65))
            n = F.len
            flat(q, "Secondary", F, oct_(0.1, n - 0.1, 1.15, 1.15, 0.35), -0.2, 0.4)
            for t in (0.75, n - 0.75):
                bolt(q, F(t, 0.4, s * 0.55), F.n, 0.32)
        # the outer flank: a skirt, a ribbed cover or the unit number, and latches
        y = s * 4.2
        side(q, "Secondary", A, [(3.9, -0.6), (8.6, -0.8), (8.6, 2.9), (4.4, 2.3)], s * 3.5, s * 4.55, 0.2)
        side(q, "Secondary", A, [(10.2, -0.8), (13.2, -0.4), (13.2, 3.1), (10.2, 3.4)], s * 3.9, s * 4.65, 0.2)
        number(q, FR(A(6.3, 0.9, s * 4.55), (0, s, 0), A.n), "05", 1.9, 0.02)
        for i in range(2):
            side(q, "Hardware", A, [(10.7 + i * 1.3, -0.3), (11.4 + i * 1.3, -0.3), (11.4 + i * 1.3, 2.7), (10.7 + i * 1.3, 2.8)], s * 4.55, s * 4.95, 0.08)
        for t, h in ((4.5, -0.3),):
            bolt(q, A(t, h, s * 4.55), (0, s, 0), 0.28)
        eye(q, A(12.6, 4.6, s * 2.6), A.n, 0.8, A.u)
    # in the slot: cooling fins and two clamp pins that join the halves
    for i in range(6):
        t = 4.4 + i * 1.55
        flat(q, "Detail", A, oct_(t - 0.3, t + 0.3, 1.25, 1.25, 0.2), 0.9, 2.3 + 0.12 * i, 0.1)
    for t in (5.9, 12.1):
        cyl(q, "Accent", A(t, 2.9, -1.5), A(t, 2.9, 1.5), 0.55, 8)
        for s in (-1, 1):
            cyl(q, "Hardware", A(t, 2.9, s * 0.75), A(t, 2.9, s * 1.35), 0.95, 8)


# (start along the blade, column, front height at the top and the bottom, width, color)
BRICKS = []
for i, k in enumerate((0.93, 1.0, 1.0, 0.93, 0.82)):
    for s in (1, -1):
        t0 = -0.6 + i * 6.6 + (1.2 if s > 0 else -0.3)
        BRICKS.append((i, s, t0, min(t0 + 5.3, 31.8), 5.5 - i * 0.33 - (0.35 if s < 0 else 0), 5.2 * k))


def bricks(q):
    for i, s, t0, t1, hf, w in BRICKS:
        ch = "Secondary" if (i, s) in ((1, 1), (2, -1), (3, 1)) else "Primary"
        ya, yb = sorted((s * 0.6, s * w))
        hb, lo = 1.5 - i * 0.06, hf - 0.4
        block(q, ch, B, [(t0, ya + 0.35, yb - 0.35, hb, hf - 0.6), (t0 + 0.45, ya, yb, hb, hf), (t1 - 0.45, ya, yb, hb, lo), (t1, ya + 0.35, yb - 0.35, hb, lo - 0.6)])
        F = Axis(B(t0 + 0.45, hf), B(t1 - 0.45, lo))
        n, ym = F.len, s * (w + 0.4) / 2
        half = (w - 0.4) / 2
        lid = "Primary" if ch == "Secondary" else "Secondary"
        flat(q, lid, F, [(t, ym + y) for t, y in oct_(0.55, n - 0.55, half - 0.55, half - 0.55, 0.45)], -0.15, 0.42)
        # a bolt in every corner of the brick
        for t in (0.2, n - 0.2):
            for y in (s * (half - 0.45),) if t < 1 else (s * (half - 0.45), -s * (half - 0.45)):
                bolt(q, F(t, 0.02, ym + y), F.n, 0.3)
        if (i, s) == (1, -1):
            number(q, F.frame(n / 2, 0.42, ym), "05", 2.0, 0.02)
        elif (i, s) in ((0, 1), (3, -1)):
            chevron(q, F.frame(n / 2, 0.42, ym), 1.1)
        elif (i + (s > 0)) % 2:
            flat(q, "Accent", F, [(t, ym + y) for t, y in oct_(n / 2 - 0.45, n / 2 + 0.45, half - 0.95, half - 0.95, 0.15)], 0.3, 0.62, 0.08)
        else:
            for t in (n / 2 - 0.65, n / 2 + 0.65):
                flat(q, "Hardware", F, [(a, ym + y) for a, y in oct_(t - 0.3, t + 0.3, half - 1.0, half - 1.0, 0.12)], 0.3, 0.68, 0.08)
        # outer flank: a clamp foot and two ribs
        tm = (t0 + t1) / 2
        side(q, "Detail", B, [(tm - 0.55, 0.7), (tm + 0.55, 0.7), (tm + 0.4, lo - 1.3), (tm - 0.4, lo - 1.3)], s * (w - 0.2), s * (w + 0.35), 0.12)
        bolt(q, B(tm, hb + 0.7, s * (w + 0.35)), (0, s, 0), 0.34, "Hardware")
        for t in (t0 + 1.1,):
            q.loft("Hardware", I4, [[B(a, h, s * o) for a, h in ((t - 0.3, hb + 0.5), (t + 0.3, hb + 0.5), (t + 0.3, lo - 0.9), (t - 0.3, lo - 0.9))] for o in (w - 0.15, w + 0.22)])


def shin(q):
    drum(q, KNEE, 4.1, 2.9)
    # the black plate that carries the bricks, and the frame behind it
    flat(q, "Hardware", B, [(0.2, -3.6), (1.6, -4.8), (27.0, -4.8), (31.4, -3.4), (31.4, 3.4), (27.0, 4.8), (1.6, 4.8), (0.2, 3.6)], 0.9, 1.65, 0.3)
    for s in (-1, 1):
        beam(q, "Hardware", B(1.2, 0.1, s * 3.0), B(30.4, 0.1, s * 2.4), 0.7, 0.85)
    beam(q, "Hardware", B(7.5, 0.0), B(31.0, -0.9), 1.3, 1.0)
    for t in (2.4, 16.2, 22.8, 29.6):
        cyl(q, "Detail", B(t, 0.1, -4.0), B(t, 0.1, 4.0), 0.55, 8)
    # steel clips in the gaps between the rows
    for i in range(4):
        t = 6.2 + i * 6.6
        for s in (-1, 1):
            tt = t + (0.3 if s > 0 else -1.2)
            flat(q, "Detail", B, [(tt - 0.5, s * 1.4), (tt + 0.5, s * 1.4), (tt + 0.5, s * 3.4), (tt - 0.5, s * 3.4)], 1.4, 2.25, 0.15)
    bricks(q)
    # behind: bolted covers on the back of the black plate
    for t0, t1, w in ((0.8, 6.4, 4.4), (16.8, 22.2, 4.4), (23.4, 28.8, 4.0)):
        for s in (-1, 1):
            flat(q, "Secondary", B, [(t0, s * 0.3), (t1, s * 0.3), (t1, s * (w - 0.2)), (t0 + 0.8, s * w), (t0, s * (w - 0.8))], 1.0, -0.85 + 0.1 * (s > 0), 0.3)
            h = -0.85 + 0.1 * (s > 0)
            if t0 > 1:
                for t in (t0 + 0.9, t1 - 0.9):
                    bolt(q, B(t, -0.85, s * (w - 0.9)), -B.n, 0.36)
                continue
            # the top end, seen from behind: a ribbed vent on one side, a framed hatch on the other, even bolts
            for t in (1.6, 3.55, 5.5):
                for y in (0.68, 3.95 if t > 2 else 3.6):
                    bolt(q, B(t, h, s * y), -B.n, 0.28)
            f = FR(B(3.6, h - 0.05, s * 2.3), -B.n, -B.u)
            q.slab("Hardware", f, box(-1.2, -2.3, 1.2, 2.3, 0.35), 0.42, 0.14)
            if s > 0:
                for y in (-1.3, 0, 1.3):
                    q.slab("Detail", f @ Matrix.Translation((0, y, 0.34)), box(-0.85, -0.32, 0.85, 0.32, 0.1), 0.34, 0.1)
            else:
                q.slab("Primary", f @ Matrix.Translation((0, 0, 0.3)), box(-0.85, -1.9, 0.85, 1.9, 0.25), 0.36, 0.1)
                latch(q, f @ Matrix.Translation((0, 0.2, 0.55)), 0.85)
    keel(q, B, 12.0, 30.2, -4.0, -0.9, 1.4, 3)
    for s in (-1, 1):
        ram(q, B(10.0, -4.4, s * 2.6), B(27.6, -3.3, s * 2.6), 0.68)
        cyl(q, "Hardware", B(27.6, -3.3, s * 1.2), B(27.6, -3.3, s * 3.3), 0.75, 8)
        hose(q, [B(5.0, 0.4, s * 2.4), B(12.0, -2.4, s * 3.9), B(19.0, -2.2, s * 3.9), B(24.0, -0.4, s * 2.8)], 0.36)
    cyl(q, "Detail", B(10.0, -4.4, -3.3), B(10.0, -4.4, 3.3), 0.6, 8)
    side(q, "Hardware", B, [(9.0, -0.8), (12.6, -0.8), (10.8, -4.6), (9.4, -4.6)], -0.8, 0.8, 0.2)
    collar(q)


def foot(q):
    """One heavy claw that bows out and hooks into the ground."""
    A = Axis(ANKLE, TIP)
    n = A.len
    ankle(q, 2.3, 1.8)
    # the black claw
    block(q, "Hardware", A, [(0.3, -1.5, 1.5, -1.5, 1.4), (3.6, -1.35, 1.35, -0.6, 2.6), (6.2, -0.9, 0.9, -0.9, 1.9), (n, -0.14, 0.14, -0.3, 0.05)], 0.3)
    # olive plates down its outer face
    block(q, "Primary", A, [(0.6, -1.9, 1.9, 0.9, 2.1), (1.6, -2.1, 2.1, 1.2, 3.0), (3.7, -1.9, 1.9, 2.0, 3.6)], 0.5)
    block(q, "Primary", A, [(4.2, -1.65, 1.65, 1.9, 3.45), (6.2, -1.15, 1.15, 1.0, 2.55), (n - 0.5, -0.4, 0.4, -0.15, 0.6)], 0.4)
    block(q, "Accent", A, [(3.55, -1.3, 1.3, 2.0, 3.1), (4.35, -1.3, 1.3, 2.0, 3.1)], 0.25)
    F = Axis(A(1.6, 3.0), A(3.7, 3.6))
    flat(q, "Secondary", F, oct_(0.15, F.len - 0.15, 1.15, 1.0, 0.35), -0.15, 0.35, 0.1)
    for y in (-0.6, 0.6):
        bolt(q, F(0.7, 0.35, y), F.n, 0.3)
        bolt(q, F(F.len - 0.6, 0.35, y), F.n, 0.3)
    for s in (-1, 1):
        side(q, "Secondary", A, [(1.0, -1.0), (3.0, -0.4), (5.2, 0.8), (4.2, 1.6), (1.0, 1.0)], s * 1.2, s * 1.95, 0.2)
        bolt(q, A(2.1, 0.2, s * 1.95), (0, s, 0), 0.42, "Accent")
        bolt(q, A(3.9, 0.9, s * 1.95), (0, s, 0), 0.3)
    # a bone ridge down the lower plate, and a bolt on each side of it
    for a, b, w in (((4.5, 3.3), (6.2, 2.54), 0.36), ((6.2, 2.54), (7.5, 1.06), 0.3)):
        R = Axis(A(*a), A(*b))
        flat(q, "Accent", R, oct_(0.02, R.len, w, w * 0.8, 0.1), -0.2, 0.36, 0.1)
    for y in (-0.95, 0.95):
        bolt(q, A(5.2, 2.99, y), Axis(A(4.2, 3.45), A(6.2, 2.55)).n, 0.3)


def build():
    return make("MilitaryQuadLeg2", thigh, shin, foot)
