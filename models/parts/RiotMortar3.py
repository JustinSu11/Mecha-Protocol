"""Kettle Drum: a short bulging riot mortar hung in a black and yellow ring between two white posts, gas canisters behind.

References on the reference sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle
(photo by aydogmus, CC BY), garrison gun on its slide (photo by vxla, CC BY). Riot signature pieces: INKAS riot vehicle
https://inkasarmored.com/inkas-armored-riot-control-vehicle/ . y is forward."""

from parts.RiotMortar import *  # noqa: F403

PIVOT = T(0, -6.9, 0)


def radial(deg, r, y):
    """A frame on the outside of the pipe at an angle, its y towards the mouth."""
    a = math.radians(deg)
    n = V(math.cos(a), 0, math.sin(a))
    return fr(n * r + V(0, y, 0), (0, 1, 0), n)


def kettle(q):
    hole = 3.55
    lathe(q, "Primary", [(-11.6, 2.5), (-10.8, 3.9), (-9.4, 5.0), (-6.0, 5.2), (-5.2, 4.6), (-1.0, 4.6), (-1.0, hole), (-5.6, hole)])
    bore(q, hole, 5.5)
    # muzzle: a black lip with bolts over a yellow collar
    lathe(q, "Primary", [(-1.3, 4.4), (-1.3, 5.05), (-1.0, 5.3), (-0.25, 5.3), (0, 5.05), (0, hole - 0.1), (-0.95, hole - 0.1), (-0.95, 4.4)], 16, 0, False)
    lathe(q, "Accent", [(-2.0, 4.5), (-1.9, 5.15), (-1.3, 5.15), (-1.2, 4.5)], 16, 0, False)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        hexb(q, (math.cos(a) * 4.35, 0, math.sin(a) * 4.35), (0, 1, 0), 0.38)
    for i in range(8):
        a = TAU * i / 8
        hexb(q, (math.cos(a) * 5.1, -1.6, math.sin(a) * 5.1), (math.cos(a), 0, math.sin(a)), 0.3)
    # a crown of white shield plates between the ring and the mouth, each with a hinge or a vent
    for i in range(8):
        deg = 45 * i + 22.5
        f = radial(deg, 4.62, -3.75)
        q.slab("Secondary", f, [(-1.4, -1.6), (1.4, -1.6), (1.4, 1.0), (0.95, 1.55), (-0.95, 1.55), (-1.4, 1.0)], 0.6, 0.18)
        if i % 2:
            q.slab("Primary", f @ Matrix.Translation((0, -0.1, 0.55)), box(-0.8, -0.65, 0.8, 0.65, 0.2), 0.3, 0.08)
            q.slab("Detail", f @ Matrix.Translation((0, -0.1, 0.8)), box(-0.55, -0.16, 0.55, 0.16), 0.25, 0.05)
        else:
            hinge(q, P(f, -0.9, -0.15, 0.75), P(f, 0.9, -0.15, 0.75), 0.36)
        fbolts(q, f, [(-0.9, -1.15), (0.9, -1.15), (0, 0.95)], 0.6, 0.28)
    # the bowl under the ring: clamp straps, a yellow band and a plug
    for i in range(8):
        a = math.radians(45 * i)
        n = V(math.cos(a), 0, math.sin(a))
        path = [n * r + V(0, y, 0) for y, r in ((-8.3, 5.2), (-9.45, 5.1), (-10.8, 4.0), (-11.55, 2.7))]
        pipe(q, "Hardware", path, 0.32, 5, 1)
        for p in path[1:3]:
            hexb(q, p + n * 0.15, n, 0.42)
    lathe(q, "Accent", [(-11.2, 3.3), (-11.0, 3.95), (-10.5, 4.45), (-10.3, 4.1)], 16, 0, False)
    lathe(q, "Secondary", [(-12.1, 1.3), (-11.85, 2.0), (-11.5, 2.0)], 14)
    hexb(q, (0, -12.05, 0), (0, -1, 0), 0.8, "Accent")
    # the ring: black, with blocks of yellow and white round its rim
    lathe(q, "Primary", [(-8.4, 5.0), (-8.4, 5.9), (-8.0, 6.3), (-5.8, 6.3), (-5.4, 5.9), (-5.4, 5.0)], 20, 0, False)
    for i in range(20):
        seg(q, "Accent" if i % 2 else "Secondary", -7.8, -6.0, 6.0, 6.65, TAU * i / 20 + 0.012, TAU * (i + 1) / 20 - 0.012, 0.2)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        d = V(math.cos(a), 0, math.sin(a))
        hexb(q, d * 5.6 + V(0, -5.4, 0), (0, 1, 0), 0.32)
        hexb(q, d * 5.6 + V(0, -8.4, 0), (0, -1, 0), 0.32)


def upright(q, s):
    """A post with its white guard plate, its braces and the trunnion bearing."""
    side(q, "Primary", [(-3.9, -8.7), (5.4, -8.7), (3.9, -5.4), (2.9, 0.4), (1.8, 2.3), (-0.4, 2.3), (-1.5, 0.4), (-2.5, -5.4)], s * 6.45, s * 7.2)
    side(q, "Secondary", [(-3.0, -7.8), (4.2, -7.8), (3.1, -5.4), (2.1, -1.9), (-0.7, -1.9), (-1.8, -5.4)], s * 7.1, s * 7.65)
    for y, z in ((-2.3, -7.2), (3.5, -7.2), (-1.0, -5.0), (2.4, -5.0), (-0.1, -2.5), (1.5, -2.5)):
        hexb(q, (s * 7.65, y, z), (s, 0, 0), 0.34)
    side(q, "Primary", [(-0.9, -6.2), (2.2, -6.2), (1.7, -3.6), (-0.4, -3.6)], s * 7.55, s * 7.85, 0.12)
    for z in (-5.6, -4.9, -4.2):
        rod(q, "Detail", (s * 7.85, -0.3, z), (s * 7.85, 1.6, z), 0.2, 4)
    stripe(q, fr((s * 7.68, 0.55, -7.05), (0, 0, 1), (s, 0, 0)), 0, 0, 4.2, 0.8, 4)
    for y in (-3.1, 4.5):
        hexb(q, (s * 7.2, y, -8.25), (s, 0, 0), 0.34)
    at = PIVOT
    cyl(q, "Hardware", at + V(s * 5.9, 0, 0), at + V(s * 7.55, 0, 0), 1.85, 16)
    cyl(q, "Accent", at + V(s * 7.45, 0, 0), at + V(s * 7.9, 0, 0), 1.3, 14)
    hexb(q, at + V(s * 7.9, 0, 0), (s, 0, 0), 0.55)
    for i in range(5):
        t = TAU * i / 5 + 0.3
        hexb(q, at + V(s * 7.55, math.cos(t) * 1.55, math.sin(t) * 1.55), (s, 0, 0), 0.24)
    # a tube brace to the front of the foot
    a, b = V(s * 5.0, 6.0, -8.6), V(s * 6.85, 2.6, -2.4)
    rod(q, "Hardware", a, b, 0.45, 8)
    cyl(q, "Accent", a.lerp(b, 0.4), a.lerp(b, 0.62), 0.65, 14)
    for p in (a, b):
        cyl(q, "Detail", p - V(0.6, 0, 0), p + V(0.6, 0, 0), 0.6, 8)


def canisters(q):
    """Five gas canisters round the back, held by a rail and hosed to the drum."""
    spots = []
    for deg in (214, 242, 270, 298, 326):
        a = math.radians(deg)
        x, y = math.cos(a) * 6.0, math.sin(a) * 6.0
        spots.append(V(x, y, -5.9))
        post(q, "Accent", x, y, [(-8.6, 1.15), (-8.3, 1.3), (-5.1, 1.3), (-4.4, 0.75)])
        post(q, "Primary", x, y, [(-7.6, 1.42), (-7.0, 1.42)], 14)
        post(q, "Secondary", x, y, [(-6.6, 1.36), (-5.5, 1.36)], 14)
        post(q, "Detail", x, y, [(-4.5, 0.45), (-3.7, 0.45)], 8)
        post(q, "Hardware", x, y, [(-3.9, 0.7), (-3.4, 0.7)], 6)
    rail = [p * 1.0 + V(math.copysign(0, p.x), 0, 0) for p in spots]
    rail = [V(p.x * 1.24, p.y * 1.24, -5.2) for p in rail]
    pipe(q, "Hardware", rail, 0.3, 6, 1)
    for p, s in zip(spots, rail):
        rod(q, "Hardware", (s.x, s.y, -8.6), s, 0.3)
        rod(q, "Detail", s, (p.x, p.y, -5.2), 0.22, 4)
    for i, s in ((1, -1), (3, 1)):
        p = spots[i]
        pts = [V(p.x, p.y, -3.6), V(p.x * 1.05, p.y * 0.95, -2.2), T(s * 2.6, -10.6, 2.6)]
        pipe(q, "Hardware", pts, 0.34, 6, 1)
        for c in pts[1:]:
            cyl(q, "Detail", c - V(0, 0, 0.35), c + V(0, 0, 0.35), 0.55, 8)


def lift(q):
    """Under the drum: a hydraulic column from the foot, and a caged valve block in front."""
    a, b = V(0, 0.2, -8.6), T(0, -10.4, -2.2)
    post(q, "Hardware", 0, 0.2, [(-8.6, 1.9), (-7.8, 1.6)], 14)
    ram(q, a, b, 1.0)
    f = fr((0, 4.3, -8.55), (0, 1, 0), (0, 0, 1))
    q.slab("Primary", f, box(-3.0, -1.6, 3.0, 1.7, 0.4), 1.2, 0.2)
    guard(q, f @ Matrix.Translation((0, 0.05, 1.2)), 5.2, 2.6, 0.6, 6, 3)
    for s in (-1, 1):
        pipe(q, "Hardware", [V(s * 2.6, 3.4, -7.8), V(s * 3.8, 1.2, -7.8), V(s * 2.6, -0.6, -7.2), V(s * 0.9, 0.2, -7.0)], 0.36, 6, 1)
        for p in (V(s * 3.8, 1.2, -7.8), V(s * 2.6, -0.6, -7.2)):
            post(q, "Detail", p.x, p.y, [(-8.6, 0.55), (p.z + 0.4, 0.55)], 8)


def build():
    b = Remake("RiotMortar3", (16, 20, 20), COL, MESHES)
    look(b, **LOOK)
    q = b.node("keep", soft=0)
    deck(q)
    with q.placed(TUBE):
        kettle(q)
    for s in (-1, 1):
        upright(q, s)
    canisters(q)
    lift(q)
    return b
