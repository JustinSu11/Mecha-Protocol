"""Long Arm: a long army mortar with a ribbed cooling jacket on an open steel frame, lifted by two big pistons, two shells clamped on its back.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). y is forward."""

from parts.MilitaryMortar import *  # noqa: F403

GRADE = "Military"
PLAIN = 9500

HUB = T(0, -12.4, 0)


def beam(q, ch, a, b, w, h=None, c=0.2):
    """A square steel beam with chamfered edges. w is its size across x, h the other."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    x = V(1, 0, 0) if abs(u.x) < 0.9 else V(0, 1, 0)
    x = (x - u * u.dot(x)).normalized()
    y = u.cross(x)
    w, h = w / 2, (h or w) / 2
    pts = [(w, h - c), (w - c, h), (c - w, h), (-w, h - c), (-w, c - h), (c - w, -h), (w - c, -h), (w, c - h)]
    q.loft(ch, I4, [[p + x * i + y * j for i, j in pts] for p in (a, b)])


def barrel(q):
    hole = 3.9
    mouth(q, 5.5, hole, 6.4, 16, 0, 2.6)
    lathe(q, "Hardware", [(-11.6, 4.45), (-2.4, 4.45)], 16)
    # the ribbed jacket
    for i in range(5):
        y = -10.5 + i * 1.45
        lathe(q, "Secondary", [(y, 4.4), (y, 5.1), (y + 0.25, 5.4), (y + 0.65, 5.4), (y + 0.9, 5.1), (y + 0.9, 4.4)], 16, caps=False)
    ring(q, "Accent", -3.15, -2.6, 5.0, 4.4, 0.12, 16)
    # four tie rods through the ribs, clamped at both ends
    for deg in (45, 135, 225, 315):
        a = math.radians(deg)
        x, z = math.cos(a) * 5.55, math.sin(a) * 5.55
        lathe(q, "Detail", [(-11.4, 0.36), (-2.5, 0.36)], 6, x=x, z=z)
        for y in (-9.35, -6.45, -3.6):
            lathe(q, "Primary", [(y - 0.3, 0.6), (y + 0.3, 0.6)], 8, x=x, z=z)
    # the band the pistons hold
    ring(q, "Primary", -4.95, -3.45, 5.65, 4.5, 0.3, 16)
    # breech block, cap and hub
    ring(q, "Primary", -13.3, -10.9, 5.45, 3.6, 0.45, 8, TAU / 16)
    ring(q, "Secondary", -10.95, -10.5, 5.2, 4.4, 0.1, 16)
    lathe(q, "Secondary", [(-14.6, 2.6), (-13.9, 3.7), (-13.2, 3.9)], 8, TAU / 16)
    lathe(q, "Hardware", [(-15.0, 1.6), (-14.6, 1.9), (-14.4, 1.9)], 12)
    lathe(q, "Detail", [(-15.4, 0.75), (-14.9, 0.95)], 6)
    for i in range(4):
        a = TAU * i / 4
        bolt(q, (math.cos(a) * 2.5, -14.6, math.sin(a) * 2.5), (0, -1, 0), 0.34)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        bolt(q, (math.cos(a) * 4.4, -13.3, math.sin(a) * 4.4), (0, -1, 0), 0.3)
    for deg in (0, 180, 270):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        latch(q, fr(n * 5.1 + V(0, -12.1, 0), (0, 1, 0), n), 0.9)
    for deg in (0, 180, 270):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        f = fr(n * 5.36 + V(0, -1.3, 0), (0, 1, 0), n)
        slab(q, "Secondary", f, -1.55, -0.9, 1.55, 0.9, 0.3, 0.25)
        if deg == 270:
            number(q, f, 0.3, 0.85)
        else:
            chevrons(q, f, 2, 1.1, 0.28)
    for deg in (55, 125):
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        eye(q, n * 5.4 + V(0, -1.3, 0), n, (0, 1, 0))


def back_shells(q):
    for x in (-2.45, 2.45):
        shell(q, (x, -11.6, 6.75), (x, -2.2, 6.75), 1.45)
    for y in (-8.6, -5.7):
        f = fr((0, y, 0), (0, 0, 1), (0, -1, 0))  # u is x, v is z
        q.slab("Primary", f @ Matrix.Translation((0, 0, -0.3)), [(-3.4, 4.0), (3.4, 4.0), (4.3, 5.6), (4.3, 6.7), (3.6, 6.7), (3.1, 5.6), (-3.1, 5.6), (-3.6, 6.7), (-4.3, 6.7), (-4.3, 5.6)], 0.6, 0.15)
        slab(q, "Secondary", f, -0.75, 4.6, 0.75, 7.0, 0.55, 0.3, 0.12)
        bolts(q, f, [(0, 6.4), (-2.4, 4.85), (2.4, 4.85)], 0.45, 0.3)


def frame_side(q, s):
    x = s * 6.0
    top = V(x, HUB.y, HUB.z)
    feet = (V(x, -6.6, -8.5), V(x, 3.6, -8.5))
    for f in feet:
        beam(q, "Primary", f, top, 1.3, 1.5)
        slab(q, "Secondary", fr((x, f.y, -8.65), (0, 1, 0), (0, 0, 1)), -1.1, -1.25, 1.1, 1.25, 0.75, 0.3, 0.2)
        for dy in (-0.85, 0.85):
            bolt(q, (x, f.y + dy, -7.9), (0, 0, 1), 0.3)
    # a tie with a gusset plate and the number
    beam(q, "Secondary", (x, -5.2, -7.2), (x, 2.3, -7.2), 1.0)
    f = fr((s * 6.55, -1.7, -7.3), (0, 0, 1), (s, 0, 0))
    slab(q, "Hardware", f, -1.95, -0.95, 1.95, 0.95, 0.4, 0.35, 0.14)
    number(q, f, 0.4, 1.05)
    bolts(q, f, [(-1.55, -0.55), (1.55, 0.55), (-1.55, 0.55), (1.55, -0.55)], 0.4, 0.24)
    # the pivot: a drum, a steel ring and a bone cap
    X = V(s, 0, 0)
    at = V(0, HUB.y, HUB.z)
    cyl(q, "Hardware", at + X * 4.3, at + X * 7.25, 1.95, 16)
    cyl(q, "Detail", at + X * 6.95, at + X * 7.45, 1.45, 14)
    cyl(q, "Secondary", at + X * 7.35, at + X * 7.7, 0.95, 12)
    cyl(q, "Accent", at + X * 7.6, at + X * 7.95, 0.5, 8, 0.05)
    for i in range(4):
        t = TAU * i / 4 + 0.6
        bolt(q, at + V(s * 7.45, math.cos(t) * 1.18, math.sin(t) * 1.18), X, 0.24)


def piston(q, s):
    a = V(s * 5.7, 7.0, -7.4)
    b = T(s * 5.9, -4.2, -2.6)
    d = b - a
    u = d.normalized()
    L = d.length
    cyl(q, "Hardware", a, a + u * L * 0.6, 1.2, 14)
    for t, r, w, ch in ((0.14, 1.45, 0.5, "Primary"), (0.34, 1.45, 0.5, "Primary"), (0.57, 1.55, 0.45, "Secondary")):
        m = a + d * t
        cyl(q, ch, m - u * w, m + u * w, r, 14)
    m = a + d * 0.66
    cyl(q, "Accent", m - u * 0.2, m + u * 0.2, 1.1, 12, 0.05)
    rod(q, "Detail", a + d * 0.58, b, 0.7, 10)
    m = a + d * 0.84
    cyl(q, "Hardware", m - u * 0.45, m + u * 0.45, 1.0, 12)
    for e in (a, b):
        cyl(q, "Secondary", e - V(1.0, 0, 0), e + V(1.0, 0, 0), 1.15, 12)
        bolt(q, e + V(s * 1.0, 0, 0), (s, 0, 0), 0.45)
    # the shoe on the deck and the lug on the barrel
    f = fr((a.x, a.y, 0), (0, 0, 1), (1, 0, 0))  # u is y, v is z
    q.slab("Primary", f @ Matrix.Translation((0, 0, -0.85)), [(-1.7, -8.8), (1.5, -8.8), (0.9, -6.9), (-0.9, -6.9)], 1.7, 0.2)
    lug = T(s * 4.9, -4.2, -2.3)
    beam(q, "Primary", lug, b + V(-s * 0.5, 0, 0), 1.2, 1.6)


def bracket(q, at):
    """A solid arm at ground height from the round foot out to a foot that stands beside it."""
    a = math.atan2(at[1], at[0])
    u, x = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
    far = math.hypot(at[0], at[1])
    q.loft("Secondary", I4, [[u * d + x * i + V(0, 0, z) for i, z in ((-1.2, -9.55), (1.2, -9.55), (1.2, -8.85), (1.0, -8.6), (-1.0, -8.6), (-1.2, -8.85))] for d in (5.6, far)])
    bolt(q, u * 7.95 + V(0, 0, -8.6), (0, 0, 1), 0.34)


def build():
    b = Remake("MilitaryMortar3", (16, 20, 20), PAINTS, MESHES)
    b.main.bevel = 0
    q = b.node("keep", soft=0)
    foot(q, 7.45, 6, math.pi / 6)
    with q.placed(TUBE):
        barrel(q)
        back_shells(q)
    for s in (-1, 1):
        frame_side(q, s)
        piston(q, s)
        for at in ((s * 5.7, 7.0), (s * 6.0, -6.6)):
            bracket(q, at)
    # cross shaft between the two pivots and a ribbed box between the rear legs
    cyl(q, "Detail", (-4.4, HUB.y, HUB.z), (4.4, HUB.y, HUB.z), 0.8, 10)
    slab(q, "Primary", fr((0, -5.6, -8.6), (0, 1, 0), (0, 0, 1)), -3.7, -1.7, 3.7, 1.7, 2.0, 0.5, 0.25)
    ribbed(q, fr((0, -5.6, -6.65), (0, 1, 0), (0, 0, 1)), 6.4, 2.8, 0.45, 4)
    # a control box in front, with hoses to the pistons
    slab(q, "Secondary", fr((0, 4.9, -8.6), (0, 1, 0), (0, 0, 1)), -2.8, -1.3, 2.8, 1.3, 1.9, 0.45, 0.22)
    f = fr((0, 6.15, -7.6), (0, 0, 1), (0, 1, 0))
    slab(q, "Primary", f, -2.2, -0.75, 2.2, 0.75, 0.35, 0.3)
    number(q, f, 0.35, 0.8)
    for s in (-1, 1):
        latch(q, fr((s * 1.6, 4.9, -6.7), (0, 1, 0), (0, 0, 1)), 0.75)
        pts = [V(s * 2.6, 4.9, -7.5), V(s * 3.7, 4.6, -7.0), V(s * 4.4, 5.6, -6.7), V(s * 5.4, 6.4, -6.9)]
        hose(q, pts, 0.36, (1,))
    return b
