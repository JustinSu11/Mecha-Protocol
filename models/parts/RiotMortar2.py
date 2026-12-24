"""Crowd Drummer: a huge eight-sided riot mortar on a low white sled, with toothed tilting arcs and a shell on a loading arm.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). Riot signature pieces: Little Bear riot
vehicle, mesh guards https://www.army-technology.com/products/little-bear-riot-vehicle/ . y is forward."""

from parts.RiotMortar import *  # noqa: F403

E = math.pi / 8  # turns an octagon so that a flat faces each side
APO = math.cos(E)
PIVOT = V(0, 0.23, -0.38)


def facet(deg, r, y):
    """A frame on one of the eight flats of the pipe."""
    a = math.radians(deg)
    n = V(math.cos(a), 0, math.sin(a))
    return fr(n * r * APO + V(0, y, 0), (0, 1, 0), n)


def octring(q, ch, y0, y1, r, hole, c=0.25):
    lathe(q, ch, [(y0, hole), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, hole)], 8, E, False)


def drum_tube(q):
    hole = 3.7
    lathe(q, "Primary", [(-12.6, 4.3), (-11.5, 5.0), (-1.2, 5.0), (-1.2, hole), (-6.0, hole)], 8, E)
    bore(q, hole, 5.9, 8, E)
    # muzzle: a heavy black collar, a warning edge on every flat, a white lip with bolts
    octring(q, "Primary", -3.3, -0.55, 5.8, 4.8)
    lathe(q, "Primary", [(-1.3, 4.4), (-1.3, 5.3), (-0.55, 5.3), (-0.55, 4.4)], 8, E, False)
    octring(q, "Secondary", -0.7, 0.0, 5.55, hole - 0.4, 0.2)
    octring(q, "Accent", -4.0, -3.45, 5.45, 4.9, 0.12)
    for i in range(8):
        deg = 45 * i
        stripe(q, facet(deg, 5.8, -2.2), 0, 0, 3.7, 1.25, 3, 0.02)
        a = math.radians(deg + 22.5)
        hexb(q, (math.cos(a) * 4.7, 0, math.sin(a) * 4.7), (0, 1, 0), 0.4)
    # white shield plates on the slanted flats, hinged at the muzzle side
    for deg in (45, 135, 225, 315):
        f = facet(deg, 5.0, -5.75)
        q.slab("Secondary", f, box(-1.65, -1.4, 1.65, 1.45, 0.4), 0.55, 0.15)
        q.slab("Primary", f @ Matrix.Translation((0, -0.2, 0.5)), box(-0.85, -0.55, 0.85, 0.55, 0.2), 0.3, 0.08)
        q.slab("Detail", f @ Matrix.Translation((0, -0.2, 0.75)), box(-0.6, -0.14, 0.6, 0.14), 0.25, 0.05)
        fbolts(q, f, [(-1.2, -0.95), (1.2, -0.95), (-1.2, 0.95), (1.2, 0.95)], 0.55, 0.26)
        hinge(q, P(f, -1.1, 1.6, 0.4), P(f, 1.1, 1.6, 0.4), 0.34)
    # breech: a ribbed clamp ring, a cap and a plug
    octring(q, "Hardware", -10.6, -7.6, 5.55, 4.8, 0.35)
    octring(q, "Accent", -9.4, -8.8, 5.75, 5.2, 0.12)
    for i in range(8):
        a = math.radians(45 * i)
        d = V(math.cos(a), 0, math.sin(a))
        for y in (-10.05, -8.15):
            hexb(q, d * 5.55 * APO + V(0, y, 0), d, 0.34)
    lathe(q, "Primary", [(-13.8, 2.4), (-13.3, 3.6), (-12.4, 4.6)], 8, E)
    lathe(q, "Secondary", [(-14.3, 1.3), (-14.05, 1.9), (-13.6, 1.9)], 14)
    hexb(q, (0, -14.25, 0), (0, -1, 0), 0.8, "Accent")
    # tube ram bars round the pipe between breech clamp and collar
    for deg in (67.5, 112.5, 247.5, 292.5):
        a = math.radians(deg)
        x, z = math.cos(a) * 5.35, math.sin(a) * 5.35
        rod(q, "Hardware", (x, -7.8, z), (x, -3.2, z), 0.36)
        for y in (-7.3, -5.6, -4.0):
            cyl(q, "Detail", (x, y - 0.3, z), (x, y + 0.3, z), 0.58, 8)
    # the back flat: a recoil box under a mesh guard
    f = facet(90, 5.0, -5.6)
    q.slab("Secondary", f, box(-1.6, -1.8, 1.6, 1.8, 0.4), 0.7, 0.2)
    q.slab("Primary", f @ Matrix.Translation((0, 0, 0.65)), box(-1.0, -1.0, 1.0, 1.0, 0.25), 0.35, 0.1)
    guard(q, f, 3.7, 3.9, 1.35, 3, 4)
    # the breech door on the back: hinged, bolted, with a handle, and a yellow band below it on the cap
    f = facet(90, 5.0, -11.65)
    q.slab("Secondary", f, box(-1.8, -1.0, 1.8, 0.95, 0.35), 0.55, 0.15)
    q.slab("Primary", f @ Matrix.Translation((0, -0.1, 0.5)), box(-0.9, -0.45, 0.9, 0.45, 0.15), 0.2, 0.06)
    rod(q, "Detail", P(f, -0.65, -0.1, 0.9), P(f, 0.65, -0.1, 0.9), 0.2, 6)
    fbolts(q, f, [(-1.35, -0.55), (1.35, -0.55), (-1.35, 0.5), (1.35, 0.5)], 0.55, 0.24)
    hinge(q, P(f, -1.2, 1.05, 0.4), P(f, 1.2, 1.05, 0.4), 0.3)
    n = V(0, 0, 1)
    out = (n - V(0, 1, 0)).normalized()
    g = fr(n * 3.8 + V(0, -12.85, 0), (n + V(0, 1, 0)), out)
    q.slab("Accent", g, box(-1.45, -0.42, 1.45, 0.42, 0.12), 0.35, 0.08)
    for x in (-0.9, 0.9):
        q.slab("Detail", g @ Matrix.Translation((x, 0, 0.3)), box(-0.18, -0.55, 0.18, 0.55, 0.06), 0.25, 0.05)
    # a smaller bolted door on each slanted face beside it, and the yellow band below carried round
    for deg in (45, 135):
        f = facet(deg, 5.0, -11.55)
        q.slab("Secondary", f, box(-1.6, -0.9, 1.6, 0.9, 0.3), 0.55, 0.15)
        q.slab("Primary", f @ Matrix.Translation((0, 0, 0.5)), box(-0.75, -0.4, 0.75, 0.4, 0.14), 0.2, 0.06)
        q.slab("Detail", f @ Matrix.Translation((0, 0, 0.67)), box(-0.5, -0.12, 0.5, 0.12), 0.25, 0.05)
        fbolts(q, f, [(-1.2, -0.52), (1.2, -0.52), (-1.2, 0.52), (1.2, 0.52)], 0.55, 0.22)
        a = math.radians(deg)
        n = V(math.cos(a), 0, math.sin(a))
        g = fr(n * 3.8 + V(0, -12.85, 0), (n + V(0, 1, 0)), (n - V(0, 1, 0)).normalized())
        q.slab("Accent", g, box(-1.2, -0.42, 1.2, 0.42, 0.12), 0.35, 0.08)
    # the belly: a hatch
    f = facet(270, 5.0, -5.7)
    q.slab("Secondary", f, box(-1.5, -1.4, 1.5, 1.4, 0.4), 0.4, 0.1)
    q.slab("Accent", f @ Matrix.Translation((0, 0, 0.35)), box(-0.7, -0.3, 0.7, 0.3, 0.1), 0.3, 0.08)
    fbolts(q, f, [(-1.05, -0.95), (1.05, -0.95), (-1.05, 0.95), (1.05, 0.95)], 0.45, 0.26)


def cradle(q, s):
    """One black cheek, the yellow toothed arc that tilts the pipe, its pinion, and the trunnion."""
    side(q, "Primary", [(-3.0, -7.2), (3.4, -7.2), (1.6, 0.3), (0.9, 1.3), (-0.6, 1.3), (-1.5, 0.3)], s * 5.0, s * 5.8)
    teeth = 11
    outer, inner = [], []
    for i in range(teeth * 2 + 1):
        for k in (0.2, 0.8):
            a = math.radians(202 + 136 * (i + k) / (teeth * 2 + 1))
            h = 5.75 if i % 2 == 0 else 5.2
            outer.append((PIVOT.y + math.cos(a) * h, PIVOT.z + math.sin(a) * h))
    for i in range(teeth + 1):
        a = math.radians(338 - 136 * i / teeth)
        inner.append((PIVOT.y + math.cos(a) * 4.2, PIVOT.z + math.sin(a) * 4.2))
    q.slab("Accent", frame((s * 6.3 - 0.4, 0, 0), (0, 1, 0), (0, 0, 1)), outer + inner, 0.8, 0.1)
    for deg in (206, 334):
        a = math.radians(deg)
        end = V(s * 5.9, PIVOT.y + math.cos(a) * 4.7, PIVOT.z + math.sin(a) * 4.7)
        rod(q, "Hardware", PIVOT + V(s * 5.9, 0, 0), end, 0.42, 6)
        hexb(q, end + V(s * 0.8, 0, 0), (s, 0, 0), 0.4)
    # pinion and its motor box under the arc
    cyl(q, "Hardware", (s * 4.6, 0.3, -6.7), (s * 7.0, 0.3, -6.7), 1.0, 14)
    cyl(q, "Secondary", (s * 6.9, 0.3, -6.7), (s * 7.2, 0.3, -6.7), 0.7, 14)
    # a white bolted plate on the cheek, inside the arc: the cradle reads as its own piece
    side(q, "Secondary", [(-1.7, -4.15), (2.15, -4.15), (1.55, -2.0), (-1.1, -2.0)], s * 5.7, s * 6.2, 0.18)
    for y, z in ((-1.15, -3.6), (1.6, -3.6), (-0.8, -2.75), (1.25, -2.75)):
        hexb(q, (s * 6.2, y, z), (s, 0, 0), 0.26)
    at = PIVOT
    cyl(q, "Hardware", at + V(s * 4.6, 0, 0), at + V(s * 7.0, 0, 0), 2.0, 16)
    cyl(q, "Secondary", at + V(s * 6.85, 0, 0), at + V(s * 7.4, 0, 0), 1.6, 16)
    cyl(q, "Accent", at + V(s * 7.3, 0, 0), at + V(s * 7.75, 0, 0), 0.85, 14)
    hexb(q, at + V(s * 7.75, 0, 0), (s, 0, 0), 0.48)
    for i in range(5):
        t = TAU * i / 5 + 0.3
        hexb(q, at + V(s * 7.4, math.cos(t) * 1.22, math.sin(t) * 1.22), (s, 0, 0), 0.28)


def sled(q):
    for s in (-1, 1):
        side(q, "Primary", [(-8.2, -10), (7.6, -10), (8.4, -9.1), (-8.9, -9.1)], s * 5.3, s * 7.95)
        side(q, "Secondary", [(-8.9, -9.2), (8.4, -9.2), (9.2, -8.2), (7.8, -6.5), (3.6, -5.6), (-6.2, -5.6), (-8.9, -7.4)], s * 5.4, s * 7.4, 0.35)
        stripe(q, fr((s * 7.45, -0.2, -8.65), (0, 0, 1), (s, 0, 0)), 0, 0, 15.6, 0.8, 11)
        # a black recess with three vent bars, a latch, rows of bolts
        side(q, "Primary", [(-4.6, -7.9), (3.4, -7.9), (2.8, -6.3), (-4.0, -6.3)], s * 7.3, s * 7.65, 0.12)
        for y in (-3.0, -0.8, 1.4):
            side(q, "Detail", [(y, -7.55), (y + 0.55, -7.55), (y + 1.0, -6.65), (y + 0.45, -6.65)], s * 7.55, s * 7.85, 0.08)
        for y, z in ((-8.1, -7.55), (-5.8, -6.2), (-5.5, -7.55), (4.5, -6.4), (4.4, -7.7), (7.6, -7.4)):
            hexb(q, (s * 7.4, y, z), (s, 0, 0), 0.34)
        side(q, "Accent", [(5.5, -7.7), (6.9, -7.7), (6.6, -6.9), (5.5, -6.9)], s * 7.3, s * 7.75, 0.1)
        for y in (-5.0, -2.0, 1.0):  # bolts along the top of the skid
            hexb(q, (s * 6.4, y, -5.6), (0, 0, 1), 0.36)
        # a guard rail on top of the front of the skid
        pts = [V(s * 6.4, 3.8, -5.9), V(s * 6.4, 4.4, -4.5), V(s * 6.4, 7.2, -5.2), V(s * 6.4, 8.4, -7.5)]
        pipe(q, "Hardware", pts, 0.42, 6, 1)
        for p in pts[1:3]:
            cyl(q, "Detail", p - V(0.55, 0, 0), p + V(0.55, 0, 0), 0.62, 8)
    for y in (-6.6, 0.3, 6.6):
        f = fr((0, y, -9.2), (0, 1, 0), (0, 0, 1))
        q.slab("Hardware", f, box(-5.5, -1.0, 5.5, 1.0, 0.3), 1.4, 0.2)
        for x in (-4.3, -1.4, 1.4, 4.3):
            hexb(q, (x, y, -7.78), (0, 0, 1), 0.34)
    # the deck between the beams: a caged pump at the front, a tank across the back
    f = fr((0, 3.9, -9.3), (0, 1, 0), (0, 0, 1))
    q.slab("Primary", f, box(-3.6, -1.9, 3.6, 1.6, 0.4), 1.6, 0.2)
    guard(q, f @ Matrix.Translation((0, -0.15, 1.6)), 6.6, 2.8, 0.6, 7, 3)
    cyl(q, "Secondary", (-4.6, -3.6, -8.6), (4.6, -3.6, -8.6), 1.15, 14)
    for x in (-2.8, 0, 2.8):
        cyl(q, "Primary", (x - 0.35, -3.6, -8.6), (x + 0.35, -3.6, -8.6), 1.35, 14)
    # the front bumper: a ram bar with warning sleeves
    for s in (-1, 1):
        rod(q, "Hardware", (s * 3.4, 7.0, -8.6), (s * 3.4, 9.4, -8.5), 0.45, 8)
    rod(q, "Hardware", (-5.6, 9.4, -8.5), (5.6, 9.4, -8.5), 0.48, 8)
    for i in range(6):
        x = -3.0 + i
        cyl(q, "Accent" if i % 2 == 0 else "Primary", (x, 9.4, -8.5), (x + 1.0, 9.4, -8.5), 0.6, 8, 0.05)
    for x in (-3.4, 3.4):
        cyl(q, "Detail", (x - 0.55, 9.4, -8.5), (x + 0.55, 9.4, -8.5), 0.68, 8)


def loader(q):
    """A jointed arm on the left of the sled that holds the next shell behind the muzzle."""
    base, elbow, hand = V(-3.7, -7.4, -7.8), V(-3.6, -8.7, -1.8), V(-1.9, -7.6, 2.7)
    post(q, "Hardware", base.x, base.y, [(-8.0, 1.5), (-7.2, 1.3)], 14)
    for a, b, r in ((base, elbow, 0.75), (elbow, hand, 0.65)):
        rod(q, "Secondary", a, b, r, 8)
        for t in (0.2, 0.75):
            u = (b - a).normalized()
            p = a.lerp(b, t)
            cyl(q, "Primary", p - u * 0.4, p + u * 0.4, r * 1.35, 14)
        pipe(q, "Hardware", [a + V(-1.0, 0, 0), a.lerp(b, 0.5) + V(-1.5, -0.5, 0), b + V(-1.0, 0, 0)], 0.26, 5, 1)
    for p in (base, elbow, hand):
        cyl(q, "Hardware", p - V(1.2, 0, 0), p + V(1.2, 0, 0), 0.95, 14)
        cyl(q, "Accent", p - V(1.45, 0, 0), p - V(1.15, 0, 0), 0.55, 14)
        hexb(q, p - V(1.45, 0, 0), (-1, 0, 0), 0.34)
    # the shell
    d = V(0, S, C)
    a = V(0, -8.0, 1.5)
    r = 1.75

    def along_(t0, t1, ch, prof, sides=14):
        spun(q, ch, a + d * t0, a + d * t1, prof, sides)

    along_(0, 1.8, "Hardware", [(0, r * 0.5), (1, r * 0.42)], 8)
    along_(1.5, 5.9, "Secondary", [(0, r * 0.45), (0.3, r), (0.85, r), (1, r * 0.9)])
    along_(5.85, 7.4, "Accent", [(0, r * 0.92), (1, r * 0.45)])
    along_(7.35, 7.9, "Primary", [(0, r * 0.47), (1, r * 0.2)], 8)
    for t in (2.9, 4.6):
        along_(t, t + 0.65, "Primary", [(0, r * 1.14), (1, r * 1.14)])
    for i in range(4):
        t = TAU * i / 4 + 0.78
        u = V(math.cos(t), 0, 0) + V(0, C, -S) * math.sin(t)
        f = frame(a, u, d)
        q.slab("Detail", f @ Matrix.Translation((0, 0, -0.16)), [(r * 0.2, 0.2), (r * 1.1, 0.2), (r * 1.1, 1.3), (r * 0.2, 2.3)], 0.32, 0.06)
    # the gripper from the hand to the two bands on the shell
    for t in (3.2, 4.9):
        rod(q, "Hardware", hand, a + d * t + V(-r * 1.05, 0, 0), 0.34)
        hexb(q, a + d * t + V(-r * 1.14, 0, 0), (-1, 0, 0), 0.4)


def build():
    b = Remake("RiotMortar2", (16, 20, 20), COL, MESHES)
    look(b, **LOOK)
    q = b.node("keep", soft=0)
    with q.placed(TUBE):
        drum_tube(q)
    for s in (-1, 1):
        cradle(q, s)
    sled(q)
    loader(q)
    return b
