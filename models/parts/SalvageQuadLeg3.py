"""Lattice Boom: a four-legged mech's leg made of a cut-down crane boom, with a winch on the thigh and truck panels on both ends.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved; the finish
follows rat rods (https://en.wikipedia.org/wiki/Rat_rod) and improvised fighting vehicles
(https://en.wikipedia.org/wiki/Improvised_fighting_vehicle). y is forward, z is up, x is sideways.
Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.tier_salvage import *  # noqa: F403
from parts.SalvageQuadLeg import ANKLE, KNEE, MESHES, THIGH, TIP, YY, Axis, beam, clamp, digits, disc, hexb, hose, mount, out_, pane, ram, rect, sleeve, steel, vents, webbing

GRADE = "Salvage"
PLAIN = 9000

BOOM = Axis(KNEE, ANKLE)
ENDS = (-10.4, 24.0)


def rod(q, ch, a, b, r, n=6):
    spun(q, ch, a, b, [(0, r), (1, r)], n)


def post(t, s, k):
    """A point on one of the four posts of the boom: s is the flank, k is 0 for the inner and 1 for the outer face."""
    f = (t - ENDS[0]) / (ENDS[1] - ENDS[0])
    h = 0.7 - 0.3 * f + k * (3.8 - 0.3 * f)
    return BOOM(t, h, s * (3.6 - 0.3 * f))


def sheave(q, at, r, cap="Primary"):
    """A pulley wheel with a groove."""
    spun(q, "Hardware", at - YY * 0.6, at + YY * 0.6, [(0, r), (0.3, r), (0.42, r * 0.72), (0.58, r * 0.72), (0.7, r), (1, r)], 10)
    spun(q, cap, at - YY * 0.85, at + YY * 0.85, [(0, r * 0.42), (1, r * 0.42)], 8)
    for s in (-1, 1):
        hexb(q, at + YY * s * 0.82, YY * s, r * 0.22, "Ivory")


def thigh(q):
    """A winch in two teal side frames, with its cable wound on the drum, and rams under the bone."""
    T = THIGH
    mount(q, "Secondary")
    beam(q, "Hardware", T(3.0, -0.2), T(19.0, -0.2), 1.3, 1.2)
    for s in (-1, 1):
        y = s * 3.3
        a, b, c, d = T(4.4, 4.4, y), T(16.6, 3.8, y), T(4.4, -0.6, y), T(16.6, -0.6, y)
        for p0, p1, w in ((a, b, 0.6), (c, d, 0.6), (a, c, 0.65), (b, d, 0.65)):
            beam(q, "Accent", p0, p1, 0.45, w)
        beam(q, "Ivory", a, T(8.0, -0.6, y), 0.25, 0.42)
        beam(q, "Ivory", b, T(13.0, -0.6, y), 0.25, 0.42)
        for p0 in (a, b, c, d):
            steel(q, frame(p0 + YY * s * 0.45, V(-s, 0, 0), V(0, 0, 1)), 1.7, 1.7, 0.0, 2, 1, 0.34)
    # the drum: cable in turns, an orange flange at both ends, a motor cap
    drum = T(10.5, 2.2)
    prof = [(0.0, 1.6)]
    for i in range(6):
        prof += [(0.02 + i * 0.16, 2.35), (0.09 + i * 0.16, 2.75), (0.16 + i * 0.16, 2.35)]
    prof += [(1.0, 1.6)]
    spun(q, "Hardware", drum - YY * 2.3, drum + YY * 2.3, prof, 10)
    for s in (-1, 1):
        spun(q, "Primary", drum + YY * s * 2.2, drum + YY * s * 2.75, [(0, 3.3), (1, 3.3)], 14)
        spun(q, "Ivory", drum + YY * s * 2.7, drum + YY * s * 4.2, [(0, 1.7), (1, 1.5)], 10)
        spun(q, "Secondary", drum + YY * s * 4.1, drum + YY * s * 4.8, [(0, 1.1), (1, 0.9)], 8)
        hexb(q, drum + YY * s * 4.75, YY * s, 0.55, "Ivory")
        for i in range(5):
            a_ = TAU * i / 5 + 0.3
            hexb(q, drum + V(math.cos(a_) * 2.5, s * 2.72, math.sin(a_) * 2.5), YY * s, 0.34)
    # tie rods and a white guard over the drum
    for t in (6.0, 15.0):
        rod(q, "Ivory", T(t, 4.2, -3.3), T(t, 4.2, 3.3), 0.45)
    pane(q, "Secondary", T.top(10.5, 5.15), rect(7.0, 5.0, 1.0), 0.5, 0.15)
    for x in (-2.2, 2.2):
        beam(q, "Hardware", T(10.5 + x, 4.2), T(10.5 + x, 5.2), 2.4, 0.4, T.u)
    f = T.top(10.5, 5.65)
    vents(q, f @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3.0, 3, 0.9, 0.0)
    for x in (-2.8, 2.8):
        for y in (-1.8, 1.8):
            hexb(q, f @ V(x, y, 0.0), T.n, 0.38)
    for s in (-1, 1):
        ram(q, T(3.6, -3.1, s * 1.5), T(16.0, -3.4, s * 1.5), 0.85, "Primary")
    for t in (3.6, 16.0):
        beam(q, "Ivory", T(t, -0.5), T(t, -3.4), 1.0, 0.7)
    for t in (8.0, 12.4):
        steel(q, T.under(t, -1.7), 3.6, 2.0, 0.0, 2, 1, 0.34)
    hose(q, [T(3.4, 0.0, 3.4), T(7.5, -2.0, 3.6), T(12.5, -2.0, 3.6), T(17.6, -0.6, 3.0)], 0.38)


def shin(q):
    A = BOOM
    disc(q, KNEE, 4.5, 3.2, "Primary", "Secondary", 5)
    t0, t1 = ENDS
    # the lattice: four orange posts, rungs and braces, joined at a splice with flanges
    for s in (-1, 1):
        for k in (0, 1):
            beam(q, "Primary", post(t0 + 3.0, s, k), post(t1 - 3.6, s, k), 0.75, 0.75)
    marks = [-6.6, -1.6, 3.6, 8.8, 14.0, 19.0]
    for i, t in enumerate(marks):
        for s in (-1, 1):
            beam(q, "Primary", post(t, s, 0), post(t, s, 1), 0.45, 0.5)
            steel(q, frame(post(t, s, 1) + YY * s * 0.75, V(-s, 0, 0), V(0, 0, 1)), 1.6, 1.6, 0.0, 1, 2, 0.34)
            if i % 4 == 0:
                hexb(q, post(t, s, 0) + YY * s * 0.8, YY * s, 0.42)
        for k in (0, 1):
            rod(q, "Ivory", post(t, -1, k), post(t, 1, k), 0.42)
        if i < 5:
            u = marks[i + 1]
            for s in (-1, 1):
                a, b = (post(t, s, 0), post(u, s, 1)) if i % 2 else (post(t, s, 1), post(u, s, 0))
                beam(q, "Primary", a, b, 0.3, 0.45)
            beam(q, "Primary", post(t, -1 if i % 2 else 1, 1), post(u, 1 if i % 2 else -1, 1), 0.3, 0.42, A.n)
    for t in (8.8,):
        for s in (-1, 1):
            for k in (0, 1):
                clamp(q, post(t, s, k), A.u, 1.35, "Ivory", 1.4, 8)
    # inside: the bone, a dark spine with painted collars, and a hydraulic line
    beam(q, "Hardware", KNEE, ANKLE, 1.35, 1.1)
    for t, ch in ((5.6, "Accent"), (11.2, "Ivory"), (16.8, "Accent")):
        beam(q, ch, A(t - 0.5), A(t + 0.5), 1.75, 1.45)
    hose(q, [A(-6.0, 2.2, 1.9), A(2.0, 1.4, 2.0), A(11.0, 2.6, 1.8), A(19.5, 1.6, 1.9)], 0.42)
    # the head of the boom: a white box from a truck, with the sheaves that carried the cable
    sleeve(q, "Secondary", A, -10.6, -5.8, 4.3, 4.3, -0.2, -0.2, 5.6, 5.5, 1.0)
    steel(q, frame(A(-10.6, 2.7), A.n, YY), 3.8, 5.6, 0.0, 2, 3)
    vents(q, frame(A(-10.6, 2.7), A.n, YY) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3.0, 2, 0.9, 0.34)
    for s in (-1, 1):
        f = A.side(-8.2, 2.7, 4.3, s)
        steel(q, f, 3.2, 3.8, 0.0, 2, 2)
        pane(q, "Accent", f, rect(1.9, 2.4, 0.4), 0.3, 0.1, 0.32)
        hexb(q, f @ V(0, 0, 0.62), YY * s, 0.55, "Ivory")
    f = A.top(-8.2, 5.55)
    pane(q, "Accent", f, rect(3.6, 6.2, 0.8), 0.35, 0.12)
    steel(q, f, 2.2, 3.4, 0.35, 2, 2)
    f = A.under(-8.2, -0.22)
    pane(q, "Accent", f, rect(6.2, 3.9, 0.8), 0.3, 0.1)
    steel(q, f, 3.6, 3.2, 0.28, 2, 2)
    vents(q, f, 2.0, 3, 0.75, 0.62)
    for x in (-2.5, 2.5):
        pane(q, "Hardware", f, rect(0.7, 4.2, 0.2, x), 0.55, 0.1)
        for y in (-1.5, 1.5):
            hexb(q, f @ V(x, y, 0.55), out_(f), 0.3)
    # the foot end of the boom: a heavier box in another machine's paint, with the number
    sleeve(q, "Secondary", A, 19.6, 25.2, 4.3, 3.7, -1.6, -1.7, 4.9, 4.0, 1.1)
    for s in (-1, 1):
        f = A.side(22.4, 1.6, 4.0, s)
        pane(q, "Accent", f, rect(4.6, 4.8, 0.9), 0.3, 0.1, 0.05)
        digits(q, f @ Matrix.Translation((0, 0.3, 0.36)), "52", 2.5)
        for x in (-1.7, 1.7):
            hexb(q, f @ V(x, -1.8, 0.35), YY * s, 0.36)
    f = A.top(22.4, 4.45) @ Matrix.Rotation(math.atan2(0.9, 5.6), 4, "Y")
    pane(q, "Primary", f, rect(4.0, 5.8, 0.9), 0.4, 0.14, 0.05)
    steel(q, f, 2.6, 3.6, 0.45, 2, 2)
    vents(q, f, 1.5, 2, 0.9, 0.77)
    steel(q, A.under(22.4, -1.65), 4.6, 6.0, 0.0, 2, 3)
    vents(q, A.under(22.4, -1.65), 2.6, 3, 1.0, 0.34)
    webbing(q, A, 20.6, 4.27, -1.63, 4.8, 1.1)
    # the winch cable: down the outer face over two sheaves to a hook block
    for t, h in ((-4.0, 5.6), (17.6, 4.8)):
        for s in (-1, 1):
            beam(q, "Accent", A(t, h - 1.6, s * 1.0), A(t, h + 0.2, s * 1.0), 0.3, 0.8, YY)
        rod(q, "Ivory", A(t, h - 1.6, -3.5), A(t, h - 1.6, 3.5), 0.45)
        sheave(q, A(t, h), 1.55)
    cable = [A(-6.6, 6.35), A(-5.2, 6.9), A(-4.0, 7.0), A(-1.0, 6.7), A(17.6, 6.3), A(19.2, 5.8), A(20.6, 4.9)]
    for ch, a, b, d in (("Primary", A(-7.2, 6.3), A(-5.9, 6.3), 0.75), ("Ivory", A(19.9, 4.95), A(21.3, 4.75), 0.5)):
        beam(q, ch, a, b, 1.3, d)
        for s in (-1, 1):
            hexb(q, a.lerp(b, 0.5) + A.n * (d - 0.05) + YY * s * 0.8, A.n, 0.34)
    pipe(q, "Hardware", cable, 0.36, 6, 1)
    for t in (2.0, 5.4, 8.8, 12.2, 15.2):
        clamp(q, A(t, 6.7 - 0.7 * (t + 1.0) / 18.6), A.u, 0.62, "Ivory", 0.8)
    # rams across the inside of the bend, and braces to the knee
    for s in (-1, 1):
        ram(q, A(-1.0, -3.6, s * 2.3), A(17.8, -2.6, s * 2.3), 0.95, "Accent" if s > 0 else "Primary")
        beam(q, "Ivory", A(17.8, 0.6, s * 2.3), A(17.8, -2.9, s * 2.3), 0.6, 0.7)
        beam(q, "Ivory", A(-1.0, 0.8, s * 2.3), A(-1.0, -3.9, s * 2.3), 0.6, 0.7)
    rod(q, "Hardware", A(-1.0, -3.6, -3.6), A(-1.0, -3.6, 3.6), 0.7, 8)
    for s in (-1, 1):
        hexb(q, A(-1.0, -3.6, s * 3.6), YY * s, 0.55, "Ivory")
    # the collar over the ankle
    sleeve(q, "Hardware", A, 24.9, 27.2, 3.2, 2.6, -2.0, -1.8, 3.0, 2.2, 0.9)
    sleeve(q, "Ivory", A, 25.3, 26.1, 3.55, 3.4, -2.2, -2.15, 3.3, 3.1, 1.0, 0.15)
    for s in (-1, 1):
        hexb(q, A(25.7, 0.5, s * 3.45), YY * s, 0.45)


def foot(q):
    """A bucket tooth: a broad leaf with a ridge, in the paint of an excavator."""
    disc(q, ANKLE, 2.8, 2.4, "Accent", "Ivory", 5)
    ax = Axis(ANKLE, TIP)
    L = (TIP - ANKLE).length
    spun(q, "Hardware", ax(0.8), ax(L), [(0, 1.8), (0.35, 1.7), (1, 0.12)], 8)
    beam(q, "Ivory", ax(1.9), ax(3.1), 2.5, 1.9)
    for s in (-1, 1):
        for h in (-1.0, 1.0):
            hexb(q, ax(2.5, h, s * 2.5), YY * s, 0.36)
    # the leaf, seen from the outer face: broad, then one point
    for s in (-1, 1):
        rings = []
        for t, w, lo, hi in ((2.9, 1.7, 0.9, 2.3), (4.4, 3.1, 0.7, 2.5), (6.4, 1.8, 0.3, 1.8), (L - 0.15, 0.15, -0.05, 0.25)):
            sec = [(0, lo), (s * w, lo), (s * w, (lo + hi) / 2), (0, hi)]
            rings.append([ax(t, h, y) for y, h in (sec if s > 0 else sec[::-1])])
        q.loft("Primary", FLAT, rings)
    rings = []
    for t, w, lo, hi, p in ((3.3, 2.1, 0.85, 2.36, 0.95), (4.4, 3.1, 0.7, 2.5, 1.25), (6.1, 2.0, 0.36, 1.9, 0.55)):
        edge = hi - (hi - lo) / 2 * p / w
        sec = [(-p, edge - 0.15), (0, hi - 0.15), (p, edge - 0.15), (p, edge + 0.4), (0, hi + 0.4), (-p, edge + 0.4)]
        rings.append([ax(t, h, y) for y, h in sec])
    q.loft("Secondary", FLAT, rings)
    for t, h in ((3.8, 2.8), (5.6, 2.45)):
        hexb(q, ax(t, h), ax.n, 0.38)
    for s in (-1, 1):
        f = ax.side(3.2, -0.6, 1.5, s)
        pane(q, "Accent", f, rect(2.8, 2.0, 0.6), 0.5, 0.15)
        for x in (-0.7, 0.7):
            hexb(q, f @ V(x, 0, 0.5), YY * s, 0.34)


def build():
    b = Remake("SalvageQuadLeg3", (40, 18, 43), PAINT, MESHES)
    look(b, **MAT)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node("keep" + name, soft=0)
        make(q)
        if name == "shin":
            chips(q, 4, 5, "Secondary", 0.8, "Hardware")  # scratches down to the metal
            chips(q, 3, 6, "Accent", 0.8)
    return b
