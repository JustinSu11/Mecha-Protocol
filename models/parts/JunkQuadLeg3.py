"""Boiler Leg: a four-legged mech's leg with a patched old boiler tank over its knee, a drum for a thigh and a scrap plate low down.

The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270). The finish follows improvised vehicle armour
(https://en.wikipedia.org/wiki/Improvised_vehicle_armour): torn sheets, crooked patches, weld beads, wire and straps.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from parts.JunkQuadLeg import *  # noqa: F403
from parts.JunkQuadLeg import MESHES, PLAIN, point_

GRADE = "Junk"

ALONG = (ANKLE - KNEE).normalized()
FRONT = V((-ALONG.z, 0, ALONG.x))


def S(t, h=0.0, y=0.0):
    """A point of the shin: t studs below the knee, h in front of the bone."""
    return KNEE + ALONG * t + FRONT * h + SIDE * y


def side_prism(q, ch, corners, y, half, c=0.18):
    prism(q, ch, [(p.x, p.z) for p in corners], y - half, y + half, c)


class Round:
    """A round vessel from a to b. Angle 0 looks to the front of the leg, 90 degrees along +y."""

    def __init__(self, a, b):
        self.a, self.b = V(a), V(b)
        self.d = (self.b - self.a).normalized()
        self.up = SIDE.cross(self.d)
        if self.up.x + self.up.z * 0.3 < 0:
            self.up = -self.up
        self.long = (self.b - self.a).length

    def out(self, deg):
        a = math.radians(deg)
        return self.up * math.cos(a) + SIDE * math.sin(a)

    def at(self, s, deg, r):
        """s studs from a, on the radius r."""
        return self.a + self.d * s + self.out(deg) * r

    def lathe(self, q, ch, stops, sides=14):
        """stops lists (studs from a, radius)."""
        spun(q, ch, self.a, self.b, [(s / self.long, r) for s, r in stops], sides)

    def sheet(self, q, ch, s0, s1, deg0, deg1, r, seed, holes=(), nu=3, nv=3, th=0.34, bolts=2):
        """A torn sheet bent round the vessel, bolted at its corners."""

        def surface(u, v):
            return self.at(s0 + (s1 - s0) * v, deg0 + (deg1 - deg0) * u, r)

        torn(q, ch, surface, nu, nv, th, holes=holes, jag=0.45, seed=seed)
        for u, v in ((0.16, 0.18), (0.84, 0.8), (0.82, 0.18))[:bolts]:
            bolt(q, surface(u, v) + self.out(deg0 + (deg1 - deg0) * u) * 0.14, self.out(deg0 + (deg1 - deg0) * u), 0.42)

    def studs(self, q, s, r, n, turn=0.0):
        for i in range(n):
            deg = 360 * i / n + turn
            bolt(q, self.at(s, deg, r), self.out(deg), 0.4)


# ---------------------------------------------------------------- thigh: an oil drum on its side


def thigh(b):
    p, k = b.node("thigh", soft=0), b.node("keepthigh", soft=0)
    hip(k, "Secondary")
    drum_ = Round(T(1.9, 0.9), T(15.0, 0.8))
    L = drum_.long
    drum_.lathe(k, "Accent", [(0, 2.4), (0.5, 2.9), (L * 0.33, 3.15), (L * 0.66, 3.15), (L - 0.5, 2.9), (L, 2.4)], 14)
    for s in (0.9, L * 0.33, L * 0.68, L - 0.9):
        r = 3.05 if s < 2 or s > L - 2 else 3.2
        drum_.lathe(k, "Detail" if s < 2 or s > L - 2 else "Hardware", [(s - 0.45, r), (s - 0.25, r + 0.28), (s + 0.25, r + 0.28), (s + 0.45, r)], 14)
    # Crooked patches of other drums all round it, one with a hole.
    for i, (s0, s1, d0, d1, ch) in enumerate(
        (
            (1.5, 4.0, 40, 118, "Primary"),
            (5.0, 8.7, 68, 150, "Secondary"),
            (9.5, 12.0, 30, 105, "Primary"),
            (1.6, 4.2, -125, -48, "Secondary"),
            (5.2, 8.8, -105, -25, "Primary"),
            (9.6, 12.1, -150, -68, "Secondary"),
            (5.0, 8.6, -5, 52, "Primary"),
        )
    ):
        drum_.sheet(p, ch, s0, s1, d0, d1, 3.33 if 4.5 < s0 < 9 else 3.2, 110 + i, holes=[(0.5, 0.5, 0.2)] if i == 4 else (), nu=5 if i == 4 else 3, nv=4 if i == 4 else 3)
    for s in (0.9, L - 0.9):
        drum_.studs(p, s, 3.25, 6, 30)
    wrap(p, drum_.at(L * 0.5 - 0.6, 0, 0), drum_.at(L * 0.5 + 0.6, 0, 0), 3.4, 2.5, 0.24)
    # A filler cap and a pipe on top.
    for s, deg in ((3.0, -10),):
        a, c = drum_.at(s, deg, 2.6), drum_.at(s, deg, 4.1)
        bar(k, "Hardware", a, c, 0.8, 8)
        clamp(k, c, c - a, 1.15, "Secondary", 0.6)
    hose(k, [T(1.6, 2.0, -1.4), T(5.5, 4.3, -2.6), T(11.0, 4.4, -1.8), T(15.8, 2.2, -1.4)], 0.45)
    # Two rams underneath, on a bracket under the hip.
    a, c = P(-16.9, -3.0), P(-3.4, 4.6)
    side_prism(p, "Hardware", [P(-18.0, -0.8), P(-15.8, -0.8), P(-16.0, -3.8), P(-17.8, -3.6)], 0, 1.7)
    for s in (-1, 1):
        ram(k, a + SIDE * (s * 1.35), c + SIDE * (s * 1.35), 0.65, "Primary" if s < 0 else "Secondary")
    for t in (0.34, 0.68):
        m = a.lerp(c, t)
        bar(k, "Hardware", m - SIDE * 1.5, m + SIDE * 1.5, 0.4)
    bar(k, "Hardware", a.lerp(c, 0.68), T(10.5, -0.6), 0.6)
    bar(k, "Hardware", T(13.0, 0), KNEE, 1.6, 8)


# ---------------------------------------------------------------- shin: the boiler and the plate


def boiler(p, k):
    tank = Round(S(-9.2, 4.7), S(8.6, 4.3))
    L = tank.long
    tank.lathe(k, "Primary", [(0, 1.5), (0.8, 3.3), (2.0, 4.4), (3.4, 4.55), (L - 3.4, 4.55), (L - 2.0, 4.4), (L - 0.8, 3.3), (L, 1.5)], 14)
    for s in (4.8, 12.6):
        tank.lathe(k, "Accent", [(s - 0.75, 4.5), (s - 0.55, 4.95), (s + 0.55, 4.95), (s + 0.75, 4.5)], 14)
        tank.studs(p, s, 4.9, 6, 22)
    # Patches round the barrel of the tank, in three rows. One is torn open over the soot.
    seed = 130
    for s0, s1, spans in (
        (1.7, 4.0, ((-20, 38, "Accent"), (78, 132, "Secondary"), (178, 232, "Accent"), (268, 318, "Secondary"))),
        (6.1, 9.0, ((18, 76, "Secondary"), (-132, -74, "Secondary"), (116, 170, "Accent"))),
        (8.4, 11.6, ((-55, 8, "Accent"), (182, 238, "Secondary"), (58, 108, "Primary"))),
        (13.8, 16.2, ((24, 84, "Primary"), (-100, -40, "Secondary"), (136, 196, "Secondary"), (-16, 18, "Accent"))),
    ):
        for d0, d1, ch in spans:
            seed += 1
            tank.sheet(p, ch, s0, s1, d0, d1, 4.66, seed)
    d0, d1 = -128, -72
    tank.sheet(p, "Hardware", 9.0, 11.8, d0, d1, 4.6, 170, bolts=0, nu=3, nv=3)
    tank.sheet(p, "Primary", 8.6, 12.0, d0 - 6, d1 + 6, 4.95, 171, holes=[(0.5, 0.5, 0.27)], nu=5, nv=5, bolts=3)
    for deg in (48, -34, 152, -160):
        for s0, s1 in ((2.2, 4.1), (13.6, 15.8)) if deg in (48, -160) else ((7.0, 10.4),):
            weld(p, tank.at(s0, deg, 4.62), tank.at(s1, deg, 4.62), 4, 0.24)
    # The domed ends: a hatch on top and a bolted flange below.
    for e, way_, ch in ((tank.a, -tank.d, "Secondary"), (tank.b, tank.d, "Accent")):
        bar(k, "Hardware", e - way_ * 0.4, e + way_ * 0.55, 2.3, 12)
        clamp(k, e + way_ * 0.75, way_, 1.5, ch, 0.7)
        side = way_.cross(SIDE).normalized()
        bar(k, "Detail", e + way_ * 1.15 - SIDE * 1.6, e + way_ * 1.15 + SIDE * 1.6, 0.35)
        for i in range(6):
            a = math.tau * i / 6
            bolt(p, e + way_ * 0.55 + (SIDE * math.cos(a) + side * math.sin(a)) * 1.9, way_, 0.38)
    # Patches bent over the two domes.
    for base_, sign, spans in ((0.0, 1, ((30, 100), (-95, -30))), (L, -1, ((-30, 40), (80, 150), (-150, -85)))):
        for n, (d0, d1) in enumerate(spans):

            def dome(u, v, d0=d0, d1=d1, base_=base_, sign=sign):
                into = 0.75 + 1.45 * v
                r = 3.4 + (into - 0.8) / 1.2 * 1.1 if into < 2.0 else 4.55
                return tank.at(base_ + sign * into, d0 + (d1 - d0) * u, r)

            torn(p, ("Secondary", "Accent", "Secondary")[n], dome, 3, 2, 0.34, jag=0.4, seed=180 + n + (3 if sign < 0 else 0))
            bolt(p, dome(0.5, 0.45) + tank.out((d0 + d1) / 2) * 0.14, tank.out((d0 + d1) / 2) - tank.d * sign * 0.6, 0.45)
    def over(into, deg, base_=0.0, sign=1):
        """A point just off a dome, `into` studs from its end."""
        stops = ((0.0, 1.5), (0.8, 3.3), (2.0, 4.4), (3.4, 4.55), (9.0, 4.55))
        (s0, r0), (s1, r1) = next((a, b) for a, b in zip(stops, stops[1:]) if into <= b[0])
        r = r0 + (r1 - r0) * (into - s0) / (s1 - s0) + 0.26
        return tank.at(base_ + sign * into, deg, r)

    for base_, sign, d0, d1, i0, i1, ch, seed in ((0.0, 1, 126, 196, 0.25, 3.6, "Accent", 190), (0.0, 1, -156, -92, 0.3, 3.6, "Secondary", 193), (L, -1, 156, 205, 0.8, 3.4, "Secondary", 191), (L, -1, 42, 118, 0.3, 3.0, "Accent", 192)):

        def sheet_(u, v, d0=d0, d1=d1, i0=i0, i1=i1, base_=base_, sign=sign):
            lean = 0.45 * min(max(u, 0.0), 1.0)
            return over(i0 + (i1 - i0) * v + lean, d0 + (d1 - d0) * (u if sign > 0 else 1 - u), base_, sign)

        def turned(u, v, f=sheet_, sign=sign):
            return f(u, v) if sign > 0 else f(1 - u, v)

        torn(k, ch, sheet_ if sign > 0 else turned, 5, 4, 0.36, jag=0.35, seed=seed)
        for u, v in ((0.15, 0.2), (0.85, 0.8), (0.82, 0.2)):
            deg = d0 + (d1 - d0) * u
            at = over(i0 + (i1 - i0) * v + 0.45 * u, deg, base_, sign)
            bolt(p, at + tank.out(deg) * 0.16, tank.out(deg) - tank.d * sign * 0.5, 0.45)
    weld(p, over(1.4, 112) + tank.out(112) * 0.25, over(2.6, 160) + tank.out(160) * 0.25, 4, 0.3)
    weld(p, over(2.6, 160) + tank.out(160) * 0.25, over(3.4, 210) + tank.out(210) * 0.3, 4, 0.3)
    weld(p, over(3.4, 210) + tank.out(210) * 0.3, over(2.0, 258) + tank.out(258) * 0.25, 4, 0.3)
    for i in range(9):
        deg = 40 * i + 12
        bolt(p, over(1.0, deg, L, -1) + tank.out(deg) * 0.1, tank.out(deg) + tank.d, 0.45)

    for deg, base_, sign, ch in ((8, L, -1, "Hardware"), (166, 0.0, 1, "Hardware")):  # a bent strap over each dome
        pts = [over(t, deg + t * 5, base_, sign) + tank.out(deg + t * 5) * 0.2 for t in (0.15, 0.8, 1.4, 2.0, 2.8, 3.6)]
        band(k, pts, 0.9, SIDE.cross(tank.out(deg)).cross(tank.out(deg)), ch, 0.34)

    # A bent stack, a valve wheel and a dial.
    base = tank.at(2.6, 0, 4.0)
    hose(k, [base, tank.at(2.3, 0, 5.5), tank.at(0.4, 0, 5.1), tank.at(0.5, 0, 2.5)], 0.6)
    clamp(k, tank.at(2.55, 0, 4.9), tank.out(0), 1.1, "Detail", 0.7)
    a, c = tank.at(10.4, 62, 4.3), tank.at(10.4, 62, 5.9)
    bar(k, "Hardware", a, c, 0.55)
    f = frame(c, tank.d, tank.out(62).cross(tank.d))
    pipe(k, "Accent", [f @ V((math.cos(i * math.tau / 8) * 1.3, math.sin(i * math.tau / 8) * 1.3, 0)) for i in range(9)], 0.3, 4, 1)
    bar(k, "Accent", f @ V((-1.3, 0, 0)), f @ V((1.3, 0, 0)), 0.3, 4)
    a = tank.at(5.9, -52, 4.4)
    spun(k, "Detail", a, a + tank.out(-52) * 1.1, [(0, 1.2), (0.7, 1.35), (1, 1.2)], 10)
    spun(k, "Accent", a + tank.out(-52) * 1.0, a + tank.out(-52) * 1.3, [(0, 0.85), (1, 0.8)], 10)
    bar(k, "Hardware", a + tank.out(-52) * 1.25 - tank.d * 0.1, a + tank.out(-52) * 1.4 + tank.d * 0.6, 0.18, 4)
    return tank


def shin(b):
    p, k = b.node("shin", soft=0), b.node("keepshin", soft=0)
    disc(k, KNEE, SIDE, 4.6, 2.75, "Accent", 6, 4)
    boiler(p, k)
    # The saddle that holds the tank on the knee.
    for s, ch in ((1, "Secondary"), (-1, "Accent")):
        side_prism(p, ch, [KNEE + V((-1.6, 0, -0.6)), S(-5.2, 2.6), S(4.6, 2.4), S(3.0, -0.4)], s * 3.0, 0.4, 0.16)
        for t, h in ((-3.0, 2.0), (2.4, 1.4)):
            bolt(p, S(t, h, s * 3.4), (0, s, 0), 0.45)
    side_prism(p, "Hardware", [S(-4.5, -0.4), S(4.5, -0.4), S(4.5, 1.6), S(-4.5, 1.6)], 0, 2.7)

    # The bare bone below the tank, with collars.
    side_prism(p, "Hardware", [S(3.0, -0.9), S(26.5, -0.9), S(26.5, 1.3), S(3.0, 1.3)], 0, 1.0)
    for t, ch in ((8.0, "Accent"), (10.6, "Detail"), (13.6, "Primary"), (17.0, "Detail"), (20.4, "Secondary"), (23.6, "Detail")):
        side_prism(p, ch, [S(t, -1.2), S(t + 0.9, -1.2), S(t + 0.9, 1.6), S(t, 1.6)], 0, 1.35)

    # The plate from another machine, in two torn pieces with a gap.
    def slab_(ch, t0, t1, w0, w1, y):
        rings = []
        for t, w, k_ in ((t0, w0, 0.82), (t0 + 0.5, w0, 1.0), ((t0 + t1) / 2, (w0 + w1) / 2, 1.04), (t1 - 0.5, w1, 1.0), (t1, w1, 0.82)):
            w, top = w * k_, 2.8 + 2.1 * k_
            ring_ = [(-w + 0.5, 1.2), (w - 0.5, 1.2), (w, 1.8), (w, top - 0.8), (w - 0.9, top), (-w + 0.9, top), (-w, top - 0.8), (-w, 1.8)]
            rings.append([tuple(S(t, h, x + y)) for x, h in ring_])
        k.loft(ch, FLAT, rings)

    slab_("Secondary", 10.6, 18.0, 3.0, 3.8, 0.6)
    slab_("Secondary", 18.5, 24.6, 3.8, 3.0, 0.6)
    for t, w, ch in ((10.6, 2.7, "Accent"), (24.6, 2.7, "Hardware")):
        band(k, [S(t, 2.0, 0.6 - w), S(t, 4.55, 0.6 - w + 0.7), S(t, 4.55, 0.6 + w - 0.7), S(t, 2.0, 0.6 + w)], 0.8, ALONG, ch, 0.4)
    # Patches on its front and both flanks.
    for t, y, ch, w, h_, seed in ((13.6, 1.6, "Primary", 4.2, 3.0, 141), (16.4, -0.8, "Accent", 3.6, 3.0, 142), (21.2, 1.2, "Accent", 4.0, 3.4, 143)):
        patch(p, ch, S(t, 4.95, y), SIDE, -ALONG, w, h_, seed, 3)
    for s, t, ch, seed in ((1, 14.0, "Accent", 144), (1, 21.2, "Primary", 145), (-1, 14.0, "Primary", 146), (-1, 19.8, "Accent", 147)):
        y = 0.6 + s * 3.65
        patch(p, ch, S(t, 2.9, y), -ALONG * s, FRONT, 3.6, 2.6, seed, 2)
    for i, (t, y) in enumerate(((12.6, -1.0), (19.8, -1.2), (22.8, 0.2))):
        face_ = quad(S(t - 1.2, 4.95, y - 2), S(t - 1.2, 4.95, y + 2), S(t + 1.2, 4.95, y + 2), S(t + 1.2, 4.95, y - 2))
        rust(p, face_, 0.5, 0.5, 0.34, 0.45, 150 + i, lift=0.14)
    for t, ch in ((18.25, "Hardware"), (23.2, "Accent")):
        band(p, [S(t - 0.2, 2.0, 4.9), S(t, 5.1, 3.6), S(t + 0.2, 5.1, -2.4), S(t + 0.4, 2.0, -3.7)], 1.0, ALONG, ch, 0.4)
    for t in (11.8, 17.0, 22.0):
        for s in (-1, 1):
            bolt(p, S(t, 2.2, 0.6 + s * (3.4 if t != 17.0 else 3.8)), (0, s, 0), 0.5)
    # Two clips that hold the plate on the bone.
    for t in (12.4, 22.4):
        side_prism(k, "Hardware", [S(t, 0), S(t + 1.4, 0), S(t + 1.4, 1.6), S(t, 1.6)], 0.3, 1.6)

    # A feed hose from the tank, round the side, down to the bone.
    hose(k, [S(5.0, 3.6, -3.6), S(10.2, 3.4, -4.6), S(14.5, 0.8, -3.0), S(20.0, -0.4, -1.2)], 0.65)
    # The ram and a hose on the inside of the bend.
    a, c = P(-2.0, 5.2), P(6.3, -7.6)
    for s in (-1, 1):
        ram(k, a + SIDE * (s * 1.7), c + SIDE * (s * 1.1), 0.62, "Accent" if s > 0 else "Primary")
        bar(k, "Hardware", c + SIDE * (s * 1.8), S(20.8, -0.3), 0.7)
    for t in (0.3, 0.64):
        m = a.lerp(c, t)
        bar(k, "Hardware", m - SIDE * 1.7, m + SIDE * 1.7, 0.45)
    bar(k, "Hardware", a.lerp(c, 0.64), S(13.0, -0.2), 0.55)
    hose(k, [P(-3.4, 8.0, 2.8), P(-0.6, 3.0, 3.2), P(3.0, -1.4, 2.6), P(7.6, -5.0, 1.4), P(10.6, -9.4, 1.2)], 0.45)
    bar(k, "Hardware", S(23.0, 0.6), CUFF + DOWN * 0.6, 1.5, 8)
    cuff(k, 0.95)
    wrap(p, CUFF - DOWN * 1.5, CUFF - DOWN * 0.2, 2.0, 2.6, 0.26, "Accent")


# ---------------------------------------------------------------- foot: a hook that bends inward


def foot(b):
    p, k = b.node("foot", soft=0), b.node("keepfoot", soft=0)
    disc(k, ANKLE, SIDE, 3.0, 2.15, "Primary", 5, 2)
    bar(k, "Hardware", CUFF + DOWN * 1.8, ANKLE, 1.7, 8)
    a, m, c = ANKLE + V((0.3, 0, -0.5)), ANKLE.lerp(TIP, 0.52) + V((1.0, 0, 0)), TIP + V((0.1, 0, 0.7))
    k.horn("Hardware", [a, m, c], [2.0, 1.6, 0.55], 8, 0.8)
    point_(k, TIP, 2.2, 0.7)
    # A blade of blue plate down the front of the hook, cut from the same sheet as the one above.
    for y, ch in ((0.0, "Secondary"),):
        side_prism(p, ch, [ANKLE + V((1.0, 0, 0.6)), ANKLE + V((3.0, 0, -0.6)), m + V((2.2, 0, -0.4)), TIP + V((0.9, 0, 1.8)), TIP + V((0.3, 0, 1.2)), m + V((0.7, 0, -0.6))], y, 0.6, 0.2)
    for s in (-1, 1):
        rust_at = quad(*[q + SIDE * (s * 0.64) for q in (m + V((1.0, 0, 1.4)), m + V((2.0, 0, 0.8)), m + V((1.6, 0, -1.2)), m + V((0.9, 0, -0.6)))])
        rust(p, rust_at, 0.5, 0.5, 0.42, 0.42, 160 + s, lift=0.1)
        bolt(p, ANKLE.lerp(TIP, 0.34) + V((2.2, 0, 0)) + SIDE * (s * 0.6), (0, s, 0), 0.45)
    wrap(p, ANKLE.lerp(TIP, 0.55) + V((0.8, 0, 0)), ANKLE.lerp(TIP, 0.72) + V((0.6, 0, 0)), 1.7, 3.0, 0.24)
    for s, ch in ((1, "Accent"), (-1, "Secondary")):
        side_prism(p, ch, [P(12.0, -12.2), P(15.0, -12.4), P(15.6, -15.4), P(14.4, -16.8), P(12.6, -15.2)], s * 2.45, 0.25, 0.14)
        bolt(p, P(13.8, -13.6, s * 2.7), (0, s, 0), 0.45)


def build():
    b = Remake("JunkQuadLeg3", (40, 18, 43), JUNK, MESHES)
    junk_look(b)
    thigh(b)
    shin(b)
    foot(b)
    return b
