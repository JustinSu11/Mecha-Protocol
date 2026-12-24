"""Dug In: a stubby army mortar in a panelled steel ball that turns on two trunnions in an armored round cup, its shells standing in clips behind.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from parts.MilitaryMortar import *  # noqa: F403

GRADE = "Military"
PLAIN = 9500

MID, R = -9.2, 6.0  # the ball: where its middle is along the pipe, and its radius
AT = T(0, MID, 0)


def onball(a, ph, r):
    """A point on the ball, in the flat pipe: a goes around the pipe, ph from its front pole."""
    return V(math.cos(a) * math.sin(ph) * r, MID + math.cos(ph) * r, math.sin(a) * math.sin(ph) * r)


def panel(q, ch, a0, a1, p0, p1, r0, r1, g=0.035):
    """A thick curved plate of the ball with chamfered edges."""
    rings = []
    for a in (a0, (a0 + a1) / 2, a1):
        outer = [onball(a, p0, r1 - 0.2), onball(a, p0 + g * 2, r1), onball(a, (p0 + p1) / 2, r1), onball(a, p1 - g * 2, r1), onball(a, p1, r1 - 0.2)]
        rings.append(outer + [onball(a, p1, r0), onball(a, p0, r0)])
    q.loft(ch, I4, rings)


def ball(q):
    core = [(MID + math.cos(math.radians(d)) * (R - 0.4), math.sin(math.radians(d)) * (R - 0.4)) for d in (165, 140, 112, 84, 58, 40)]
    lathe(q, "Hardware", core, 16)
    n = 8
    rows = ((math.radians(47), math.radians(79)), (math.radians(96), math.radians(128)), (math.radians(132), math.radians(157)))
    for k, (p0, p1) in enumerate(rows):
        for i in range(n):
            a0 = TAU * i / n + 0.035
            a1 = TAU * (i + 1) / n - 0.035
            panel(q, "Secondary" if k == 2 else "Primary", a0, a1, p0, p1, R - 0.55, R)
            if k < 2:
                for t in (0.2,) if i % 2 else (0.8,):
                    a, ph = a0 + (a1 - a0) * t, (p0 + p1) / 2
                    d = onball(a, ph, 1) - V(0, MID, 0)
                    bolt(q, onball(a, ph, R), d, 0.3)
    # the steel girth band with a bone line, and latches on it
    for ch, p0, p1, r in (("Detail", 81, 90, R + 0.12), ("Accent", 90, 94, R + 0.05)):
        lathe(q, ch, [(MID + math.cos(math.radians(d)) * rr, math.sin(math.radians(d)) * rr) for d, rr in ((p0, R - 0.5), (p0, r), (p1, r), (p1, R - 0.5))], 20, caps=False)
    for i in (1, 3, 5, 7):
        a = TAU * i / n
        d = V(math.cos(a), 0, math.sin(a))
        latch(q, fr(d * (R + 0.1) + V(0, MID + 0.3, 0), (0, 1, 0), d), 0.95)


def neck(q):
    hole = 3.95
    lathe(q, "Hardware", [(-6.2, 4.3), (-2.2, 4.3)], 16)
    ring(q, "Secondary", -5.45, -4.1, 5.1, 4.0, 0.3, 16)
    mouth(q, 5.5, hole, 6.0, 16, 0, 2.3)
    # four short rams between the two collars
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        x, z = math.cos(a) * 4.9, math.sin(a) * 4.9
        lathe(q, "Detail", [(-4.2, 0.42), (-2.1, 0.42)], 6, x=x, z=z)
        lathe(q, "Primary", [(-4.3, 0.62), (-4.1, 0.75), (-3.3, 0.75), (-3.1, 0.55)], 8, x=x, z=z)
        lathe(q, "Accent", [(-2.5, 0.65), (-2.1, 0.65)], 8, x=x, z=z)
    for deg in (0, 90, 180):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 5.02 + V(0, -4.8, 0), (0, 1, 0), n)
        for v in (-0.35, 0.3):
            slab(q, "Hardware", f @ Matrix.Translation((0, v, 0)), -0.9, -0.2, 0.9, 0.2, 0.24, 0, 0.05)
    # sight on the back of the collar
    slab(q, "Primary", fr((0, -4.75, 4.9), (0, 1, 0), (0, 0, 1)), -1.3, -0.75, 1.3, 0.75, 0.9, 0.3, 0.2)
    lathe(q, "Hardware", [(-5.9, 0.6), (-5.6, 0.75), (-3.9, 0.75), (-3.6, 0.55)], 10, z=6.3)
    lathe(q, "Accent", [(-4.9, 0.85), (-4.5, 0.85)], 10, z=6.3)
    for deg in (60, 120):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        eye(q, n * 5.4 + V(0, -1.3, 0), n, (0, 1, 0))
    for deg in (270, 0, 180):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 5.36 + V(0, -1.2, 0), (0, 1, 0), n)
        slab(q, "Secondary", f, -1.55, -0.9, 1.55, 0.9, 0.3, 0.25)
        if deg == 270:
            number(q, f, 0.3, 0.85)
        else:
            chevrons(q, f, 2, 1.1, 0.28)


def cup(q):
    """The armored tub: a black sole, a dark body, faceted plates in front and a segmented rim."""
    post(q, "Hardware", 0, 0, [(-9.65, 7.0), (-9.45, 7.5), (-9.2, 7.5)], 24)
    post(q, "Primary", 0, 0, [(-9.35, 7.6), (-9.0, 7.7), (-8.7, 7.3)], 24)
    post(q, "Secondary", 0, 0, [(-8.9, 6.1), (-4.0, 6.1)], 24)
    under(q, 7.0)
    for i in range(12):
        a = TAU * i / 12
        arcblock(q, "Secondary", -9.5, -8.75, 7.3, 7.95, a - 0.12, a + 0.12)
        if i % 2:
            bolt(q, (math.cos(a) * 7.9, math.sin(a) * 7.9, -9.12), (math.cos(a), math.sin(a), 0), 0.3)
    for i in range(7):
        deg = i * 30
        a = math.radians(deg)
        n = V(math.cos(a), math.sin(a), 0)
        f = fr(n * 6.05 + V(0, 0, -6.55), (0, 0, 1), n)
        q.slab("Secondary", f, box(-1.65, -2.2, 1.65, 2.2, 0.5), 0.85, 0.2)
        if deg == 90:
            slab(q, "Hardware", f @ Matrix.Translation((0, 0, 0.8)), -1.45, -1.15, 1.45, 1.15, 0.2, 0.3)
            number(q, f, 1.0, 1.2)
        elif deg in (30, 150):
            ribbed(q, f @ Matrix.Translation((0, 0, 0.78)), 2.6, 2.9, 0.4, 3, "Primary")
        else:
            slab(q, "Primary", f @ Matrix.Translation((0, 0, 0.8)), -0.95, -1.25, 0.95, 1.25, 0.3, 0.25)
            latch(q, f @ Matrix.Translation((0, 0.2, 1.05)), 0.9)
        bolts(q, f, [(-1.2, -1.65), (1.2, 1.65)], 0.85, 0.3)
    for i in range(12):
        a = TAU * i / 12 - TAU / 24
        arcblock(q, "Primary", -4.35, -3.3, 5.0, 6.95, a + 0.025, a + TAU / 12 - 0.025, 0.25)
        t = a + TAU / 24
        if i % 2:
            bolt(q, (math.cos(t) * 6.2, math.sin(t) * 6.2, -3.3), (0, 0, 1), 0.34)
    post(q, "Detail", 0, 0, [(-3.75, 5.75), (-3.5, 5.75)], 16)
    for deg in (45,):
        a = math.radians(deg)
        eye(q, (math.cos(a) * 6.5, math.sin(a) * 6.5, -3.3), (0, 0, 1), (-math.sin(a), math.cos(a), 0))


def trunnion(q, s):
    X = V(s, 0, 0)
    f = fr((s * 5.9, AT.y, 0), (0, 0, 1), (s, 0, 0))  # u is along y, v is z
    u = 1 if (f.to_3x3() @ V(1, 0, 0)).y > 0 else -1
    pts = [(-2.9, -4.2), (2.9, -4.2), (1.7, AT.z + 0.9), (-1.7, AT.z + 0.9)]
    q.slab("Primary", f, [(u * a, b) for a, b in pts][:: u], 1.0, 0.2)
    for a in (-1.9, 1.9):
        bolts(q, f, [(a, -3.45)], 1.0, 0.33)
    cyl(q, "Hardware", AT + X * 5.3, AT + X * 7.3, 2.0, 16)
    cyl(q, "Detail", AT + X * 7.15, AT + X * 7.65, 1.55, 14)
    cyl(q, "Secondary", AT + X * 7.55, AT + X * 7.85, 1.0, 12)
    cyl(q, "Accent", AT + X * 7.8, AT + X * 8.0, 0.5, 8, 0.05)
    for i in range(4):
        t = TAU * i / 4 + 0.6
        bolt(q, AT + V(s * 7.65, math.cos(t) * 1.25, math.sin(t) * 1.25), X, 0.25)


def shells(q):
    """Five shells that stand behind the cup, each held by a clip."""
    for deg in (210, 240, 270, 300, 330):
        a = math.radians(deg)
        n = V(math.cos(a), math.sin(a), 0)
        t = V(-n.y, n.x, 0)
        c = n * 7.2
        shell(q, c + V(0, 0, -9.1), c + V(0, 0, -0.9), 1.1)
        for z, ch in ((-5.9, "Detail"), (-8.7, "Secondary")):
            post(q, ch, c.x, c.y, [(z - 0.25, 1.28), (z + 0.25, 1.28)], 10)
            q.loft("Hardware", I4, [[n * r + t * w + V(0, 0, h) for r, w in ((5.9, -0.45), (6.5, -0.45), (6.5, 0.45), (5.9, 0.45))] for h in (z - 0.2, z + 0.2)])


def build():
    b = Remake("MilitaryMortar2", (16, 20, 20), PAINTS, MESHES)
    b.main.bevel = 0
    q = b.node("keep", soft=0)
    cup(q)
    with q.placed(TUBE):
        ball(q)
        neck(q)
    for s in (-1, 1):
        trunnion(q, s)
    shells(q)
    return b
