"""Blue Bottle: a garage-built arched spider leg with a nitrous bottle for a thigh, a big striped dome over the knee, a shin of
three louvred boxes and a sprung spike.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.StreetArchSpiderLeg import *  # noqa: F403

GRADE = "Street"
PLAIN = 9800

BOTTLE_A, BOTTLE_B = P(-11.6, 5.6), P(-4.2, 14.6)
BOXES = Arc(
    [(3.8, 13.4), (8.8, 8.6), (12.6, 2.2), (14.4, -5.2)],
    [(0.8, 10.6), (5.0, 5.8), (8.2, 0.2), (10.2, -6.0)],
    [2.3, 2.7, 3.0, 2.8],
)
CENTER, UPWARD = P(0.9, 14.9), V(0.25, 0, 0.97).normalized()
# The dome over the knee: (how far up, radius).
DOME = ((0.0, 4.5), (1.4, 4.3), (2.8, 3.5), (3.9, 2.2), (4.5, 0.9))


def hose(q, pts, r=0.3):
    """A braided hose with chrome clips every few studs, lighter than the kit's: a red and a violet fitting on its ends."""
    path = pipe(q, "Hardware", [Vector(p) for p in pts], r, 4, 2)
    gone = 1.6
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= 3.6 and (path[-1] - b).length > 1.4:
            gone = 0.0
            collar(q, b, b - a, r + 0.18, 0.45, "Accent", 4)
    for e, f, c in ((path[0], path[1], "Red"), (path[-1], path[-2], "Foam")):
        d = (f - e).normalized()
        q.turned(c, e - d * 0.2, e + d * 0.8, [(0, r * 1.7), (1, r * 1.6)], 6)


def thigh(q):
    hip(q)
    a, b = BOTTLE_A, BOTTLE_B
    u = (b - a).normalized()
    n = V(-u.z, 0, u.x)
    L = (b - a).length
    at = lambda d, h=0.0, y=0.0: a + u * d + n * h + SIDE * y
    R = 2.75
    # the frame under the bottle: a drilled cobalt side plate on each flank of a dark bone
    block(q, "Hardware", HIP + V(1.6, 0, 0.6), KNEE, 0.9, 1.0)
    d = (KNEE - HIP).normalized()
    m = V(-d.z, 0, d.x)
    bone = lambda t, h=0.0, y=0.0: HIP + d * t + m * h + SIDE * y
    for s in (1, -1):
        solid(q, "Primary", [[bone(t, h, s * y) for t, h in ((3.6, -1.5), (6.0, -2.3), (15.0, -2.1), (18.0, -1.0), (17.0, 1.2), (4.6, 1.3))] for y in (1.15, 1.75)])
        f = face(bone(11.0, -0.4, s * 1.78), d, m, SIDE * s)
        for x in (-4.4, -2.0, 3.6):
            hole(q, f, x, 0, 0.0, 0.66)
        strip(q, "Secondary", f, 0.2, 0, 2.6, 0.9, 0.0, 0.2)
        for x, z in ((-6.3, -1.0), (6.3, 0.3)):
            bolt(q, f @ V(x, z, 0), SIDE * s, 0.34)
    # the bottle: cobalt shoulders, a white body with a twin stripe, chrome at both ends
    lathe(q, "Accent", at(0), at(1.3), [(0, 1.4), (1, R + 0.05)], 14)
    lathe(q, "Primary", at(1.25), at(3.4), [(0, R), (1, R)], 14)
    lathe(q, "Secondary", at(3.35), at(L - 3.4), [(0, R - 0.08), (1, R - 0.08)], 14)
    lathe(q, "Primary", at(L - 3.45), at(L - 1.6), [(0, R), (0.55, R - 0.1), (1, 1.9)], 14)
    lathe(q, "Accent", at(L - 1.65), at(L - 0.4), [(0, 1.9), (0.5, 1.5), (1, 0.9)], 12)
    collar(q, at(L - 0.2), u, 1.25, 0.9, "Copper", 6)
    for t in (3.3, L - 3.4):
        vband(q, at(t), u, R + 0.05, 1.0, SIDE if t < 5 else -SIDE, 12)
    for s in (1, -1):
        # a blue stripe along each flank of the white body, and a label plate
        solid(q, "Primary", [[at(t, h, s * y) for h, y in ((0.55, R - 0.25), (1.45, R - 0.55), (1.6, R - 0.3), (0.65, R + 0.05))] for t in (3.9, L - 3.9)])
        f = face(at(L * 0.5, -0.7, s * (R - 0.05)), u, n, SIDE * s)
        plate(q, "Accent", f, 3.4, 1.5, 0.3, 0.3)
        for x in (-1.0, 0.0, 1.0):
            strip(q, "Hardware", f, x, 0, 0.45, 0.85, 0.28, 0.1)
        # cradles that clamp the bottle to the bone
        for t in (2.4, L - 2.6):
            solid(q, "Detail", [[at(t + dt, h, s * y) for h, y in ((-4.6, 1.0), (-4.6, 1.7), (-1.2, R + 0.35), (-1.2, R - 0.45))] for dt in (-0.55, 0.55)])
            bolt(q, at(t, -1.8, s * (R + 0.02)), (0, s, 0), 0.36)
        # braided feed hose from the valve down to the hip
        hose(q, [at(L - 0.2, 0, s * 1.2), at(L - 1.4, -2.6, s * 2.6), at(L * 0.45, -4.1, s * 3.0), at(0.8, -3.0, s * 2.9), P(-12.8, -0.8, s * 2.4)])
    # two polished pipes in an arch over the bottle, from the hip end to the dome: the high curve of the leg
    for s in (1, -1):
        y = s * 2.05
        path = [P(-13.3, 7.0, y), P(-11.6, 11.6, y), P(-8.4, 15.4, y), P(-5.0, 17.0, y), P(-2.4, 16.6, y * 0.85)]
        line = pipe_(q, path, 0.66, every=3.0, sides=6)
        pipetip(q, line[0], line[0] - line[1], 1.4, 0.68)
        collar(q, line[-1], line[-1] - line[-2], 1.05, 0.9, "Copper", 8)
        for t, k in ((3.0, 1), (L - 2.8, 3)):  # stays down to the bottle's bands
            block(q, "Detail", path[k], at(t, R - 0.5, s * 1.3), 0.4, 0.35)
    # the valve: a red hand wheel on a stem under the neck of the bottle
    c = at(1.0, 3.0)
    rod(q, "Accent", at(0.8, 1.6), c, 0.45, 8)
    lathe(q, "Red", c, c + n * 0.55, [(0, 1.1), (0.5, 1.35), (1, 1.1)], 10)
    bolt(q, c + n * 0.55, n, 0.45)
    # a ram between hip and knee under the frame
    ram(q, P(-11.4, -0.8), P(-1.8, 7.2), 0.75)
    block(q, "Detail", P(-12.6, 1.6), P(-11.2, -0.8), 0.55, 0.9)
    block(q, "Detail", P(-3.0, 9.6), P(-1.6, 7.0), 0.55, 0.9)
    lathe(q, "Hardware", KNEE - SIDE * 3.0, KNEE + SIDE * 3.0, [(0, 2.0), (1, 2.0)], 12)
    cheeks(q, KNEE, at(L - 1.0, -0.6), 1.5, 1.0)


def dome(q):
    """The round guard over the knee: a chrome rim, a cobalt cap with a twin stripe, a filler cap on top."""
    f = along(CENTER, CENTER + UPWARD)
    side_x = V(UPWARD.z, 0, -UPWARD.x)

    def ring_(h, r, k=14):
        return [CENTER + UPWARD * h + side_x * math.cos(TAU * i / k) * r + SIDE * math.sin(TAU * i / k) * r for i in range(k)]

    solid(q, "Primary", [ring_(h, r, 12) for h, r in DOME])
    solid(q, "Hardware", [ring_(h, r, 14) for h, r in ((-0.9, 3.6), (0.05, 4.3))])
    solid(q, "Accent", [ring_(h, r, 12) for h, r in ((-0.35, 4.45), (-0.1, 4.95), (0.45, 4.95), (0.75, 4.4))])
    for y in (-1.0, 1.0):  # twin stripe over the top, along the leg
        rings = []
        line = [(-math.sqrt(max(r * r - y * y, 0.2)), h) for h, r in DOME[:-1]]
        line += [(0.0, 4.55)] + [(-x, h) for x, h in reversed(line)]
        for x, h in line:
            out = (side_x * x * 0.5 + UPWARD * (h + 0.6)).normalized()
            p = CENTER + side_x * x + UPWARD * h
            rings.append([p + SIDE * (y - 0.5) - out * 0.15, p + SIDE * (y + 0.5) - out * 0.15, p + SIDE * (y + 0.5) + out * 0.25, p + SIDE * (y - 0.5) + out * 0.25])
        solid(q, "Secondary", rings)
    top = CENTER + UPWARD * 4.45
    lathe(q, "Accent", top, top + UPWARD * 0.55, [(0, 0.95), (1, 0.8)], 10)
    lathe(q, "Red", top + UPWARD * 0.5, top + UPWARD * 0.95, [(0, 0.6), (1, 0.45)], 8)
    for i in range(7):
        a = TAU * i / 7 + 0.3
        out = side_x * math.cos(a) + SIDE * math.sin(a)
        bolt(q, CENTER + UPWARD * 0.15 + out * 4.92, out, 0.32)
    for s in (1, -1):  # drilled vents in the cap
        for a in (-0.65, 0.0, 0.65):
            out = SIDE * s * math.cos(a) + side_x * math.sin(a)
            p = CENTER + UPWARD * 1.7 + out * 4.02
            nrm = (out + UPWARD * 0.4).normalized()
            hole(q, face(p, out.cross(UPWARD), nrm.cross(out.cross(UPWARD)), nrm), 0, 0, 0.0, 0.5)


def shin(q):
    drum(q, KNEE, 4.0, 2.7, "Primary", 5)
    dome(q)
    A = BOXES
    block(q, "Hardware", KNEE, A.at(0.14, 0.45), 1.7, 1.5)
    A.cover(q, "Hardware", 0.04, 0.98, 0.12, 0.8, -0.8, seg=8)
    for n, (u0, u1) in enumerate(((0.05, 0.33), (0.375, 0.655), (0.7, 0.98))):
        A.cover(q, "Primary", u0, u1, 0.1, 1.0, 0.0, 0.3, 2, 0.6)
        for s in (1, -1):
            A.band(q, "Secondary", u0 + 0.02, u1 - 0.015, s * 0.35, s * 1.2, 0.33, 0.18, 2)
            um = (u0 + u1) / 2
            f = A.flank(um, 0.52, s, 0.1)
            # a white louvred hatch on each flank
            plate(q, "Secondary", f, 4.3, 2.7, 0.3, 0.45)
            for x in (-0.75, 0.75):
                m = f @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(18), 4, "Z")
                strip(q, "Hardware", m, 0, 0, 0.6, 1.8, 0.29, 0.08)
                strip(q, "Accent", m, 0.48, 0, 0.3, 1.9, 0.29, 0.24)
            for u, k in ((u0 + 0.035, 0.86), (u1 - 0.035, 0.2)):
                bolt(q, A.at(u, k, s * (A.w(u) + 0.04)), (0, s, 0), 0.34)
    for u in (0.352, 0.677):  # chrome bands in the gaps
        A.cover(q, "Accent", u - 0.016, u + 0.016, 0.1, 0.92, -0.15, 0.0, 1, 0.5)
    for s in (1, -1):
        # polished side pipe along the inside of the boxes
        path = [A.at(0.12, -0.12, s * 1.9), A.at(0.38, -0.18, s * 2.5), A.at(0.62, -0.18, s * 2.6), A.at(0.84, -0.14, s * 2.3)]
        pipe_(q, path, 0.6, every=2.9, sides=6)
        collar(q, path[0], path[1] - path[0], 0.95, 0.7, "Copper", 8)
        pipetip(q, path[-1], path[-1] - path[-2], 1.6, 0.62)
        hose(q, [P(-1.0, 12.0, s * 2.6), P(1.0, 7.4, s * 3.4), P(5.0, 1.0, s * 3.5), P(8.6, -4.6, s * 3.0), P(10.2, -6.0, s * 2.2)])
    c, e = P(1.2, 7.8), P(7.0, -1.6)
    coilover(q, c, e, 1.0, 4)
    cheeks(q, KNEE, c + V(0.0, 0, 0.1), 0.9, 0.7)
    block(q, "Detail", e + V(-0.2, 0, -0.1), A.at(0.72, 0.15), 0.6, 1.25)


def foot(q):
    drum(q, ANKLE, 3.1, 2.1, "Primary", 4)
    a, b = ANKLE, TIP
    u = (b - a).normalized()
    at = lambda t: a.lerp(b, t)
    lathe(q, "Hardware", at(0.05), at(0.62), [(0, 1.25), (1, 0.95)], 10)
    lathe(q, "Primary", at(0.12), at(0.23), [(0, 1.7), (0.15, 2.05), (0.85, 2.05), (1, 1.8)], 12)
    coil(q, "Secondary", at(0.25), at(0.5), 1.55, 4, 0.34, 3, 7)
    lathe(q, "Accent", at(0.49), at(0.54), [(0, 1.8), (0.5, 2.05), (1, 1.8)], 12)
    lathe(q, "Primary", at(0.54), at(0.66), [(0, 1.75), (1, 1.3)], 12)
    lathe(q, "Secondary", at(0.575), at(0.605), [(0, 1.78), (1, 1.72)], 12)
    lathe(q, "Detail", at(0.65), at(0.71), [(0, 1.25), (1, 1.15)], 10)
    lathe(q, "Copper", at(0.705), at(0.75), [(0, 1.02), (1, 0.96)], 10)
    lathe(q, "Foam", at(0.745), at(0.79), [(0, 0.96), (1, 0.9)], 10)
    lathe(q, "Accent", at(0.785), at(1.0), [(0, 0.95), (0.35, 0.7), (1, 0.05)], 10)
    n = V(-u.z, 0, u.x)
    for s in (1, -1):  # two guard rods beside the spring
        y = SIDE * s * 2.35
        rod(q, "Detail", at(0.17) + y * 0.8, at(0.52) + y * 0.8, 0.36, 6)
        for t in (0.17, 0.52):
            block(q, "Accent", at(t) + y * 0.45, at(t) + y * 1.05, 0.55, 0.55)
            bolt(q, at(t) + y * 1.05, SIDE * s, 0.3)


def build():
    return make("StreetArchSpiderLeg3", thigh, shin, foot)
