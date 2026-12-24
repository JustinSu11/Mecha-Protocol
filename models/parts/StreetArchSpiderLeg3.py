"""Nitro Strider: a garage-built arched spider leg with a nitrous bottle for a thigh, a bolted bowl behind the knee, a shin of
three louvred boxes and a sprung spike.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.StreetArchSpiderLeg import *  # noqa: F403

GRADE = "Street"
PLAIN = 9800

BONE_A = P(-13.5, 0.6)
BONE_WAY = (KNEE - BONE_A).normalized()
BONE_UP = V(-BONE_WAY.z, 0, BONE_WAY.x)


def bone(t, h=0.0, y=0.0):
    """t studs up the thigh bone from the hip, h studs above it."""
    return BONE_A + BONE_WAY * t + BONE_UP * h + SIDE * y


BOTTLE_A, BOTTLE_B = bone(3.0, 3.75), bone(15.2, 3.75)
BOXES = Arc(
    [(3.2, 13.0), (7.6, 8.1), (11.6, 1.5), (14.0, -5.3)],
    [(1.0, 11.0), (4.7, 6.2), (8.2, 0.3), (10.5, -6.1)],
    [2.3, 2.7, 3.0, 2.8],
)
# The bowl that leans against the hip side of the knee: its mouth faces the knee, its back faces up and back.
BOWL, BOWL_WAY = P(-0.5, 15.2), V(0.45, 0, 0.893).normalized()
BOWL_OUT = V(-BOWL_WAY.z, 0, BOWL_WAY.x)
BOWL_LONG, BOWL_WIDE = 4.3, 3.7
BOWL_PROFILE = ((0.0, 1.0), (1.3, 0.93), (2.3, 0.72), (2.9, 0.45), (3.15, 0.18))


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
    R = 1.6
    # the frame under the bottle: a drilled cobalt side plate on each flank of a dark bone
    block(q, "Hardware", HIP + V(2.4, 0, 1.3), KNEE, 0.8, 1.0)
    for s in (1, -1):
        solid(q, "Primary", [[bone(t, h, s * y) for t, h in ((3.6, -1.3), (6.0, -1.8), (15.0, -1.6), (18.0, -0.8), (17.0, 1.0), (4.6, 1.0))] for y in (1.15, 1.75)])
        f = face(bone(11.0, -0.35, s * 1.78), BONE_WAY, BONE_UP, SIDE * s)
        for x in (-4.4, -2.0, 3.6):
            hole(q, f, x, 0, 0.0, 0.55)
        strip(q, "Secondary", f, 0.2, 0, 2.6, 0.8, 0.0, 0.2)
        for x, z in ((-6.3, -0.7), (6.0, 0.3)):
            bolt(q, f @ V(x, z, 0), SIDE * s, 0.34)
    # the bottle stands off the bone on two cradles, with daylight under it
    lathe(q, "Accent", at(0), at(1.0), [(0, 0.9), (1, R + 0.05)], 14)
    lathe(q, "Primary", at(0.95), at(3.0), [(0, R), (1, R)], 14)
    lathe(q, "Secondary", at(2.95), at(L - 3.0), [(0, R - 0.08), (1, R - 0.08)], 14)
    lathe(q, "Primary", at(L - 3.05), at(L - 1.3), [(0, R), (0.55, R - 0.08), (1, 1.15)], 14)
    lathe(q, "Accent", at(L - 1.35), at(L - 0.3), [(0, 1.15), (0.5, 0.95), (1, 0.6)], 12)
    collar(q, at(L - 0.2), u, 0.85, 0.7, "Copper", 6)
    for t in (2.9, L - 2.9):
        vband(q, at(t), u, R + 0.02, 0.7, n, 10)
    collar(q, at(L * 0.5), u, R + 0.18, 0.7, "Accent", 12)
    for s in (1, -1):
        # a blue stripe along each flank of the white body, with a louvred label plate on each half
        solid(q, "Primary", [[at(t, h, s * y) for h, y in ((0.3, R - 0.2), (0.85, R - 0.35), (0.95, R - 0.12), (0.4, R + 0.06))] for t in (3.3, L - 3.3)])
        for t in (L * 0.34, L * 0.66):
            f = face(at(t, -0.45, s * (R - 0.08)), u, n, SIDE * s)
            plate(q, "Accent", f, 1.9, 0.95, 0.3, 0.2)
            for x in (-0.45, 0.45):
                strip(q, "Hardware", f, x, 0, 0.35, 0.6, 0.28, 0.1)
        for t in (2.0, L - 2.1):
            solid(q, "Detail", [[at(t + dt, h, s * y) for h, y in ((-3.3, 0.5), (-3.3, 1.2), (-1.0, 1.35), (-1.0, 0.65))] for dt in (-0.45, 0.45)])
            bolt(q, at(t, -2.5, s * 1.3), (0, s, 0), 0.34)
        # braided feed hose from the valve down the bone to the hip
        hose(q, [at(L - 0.2, 0, s * 0.7), at(L - 1.8, -2.0, s * 2.1), at(L * 0.45, -3.5, s * 2.4), at(0.8, -3.3, s * 2.4), P(-12.6, -0.4, s * 2.4)], 0.28)
    # two polished pipes clamped along the back of the bottle, from the hip end into the bowl
    for s in (1, -1):
        y = s * 1.3
        path = [bone(5.0, 5.0, y), bone(8.0, 5.25, y), bone(11.5, 5.25, y), bone(14.5, 4.9, y), bone(17.0, 4.0, y)]
        line = pipe_(q, path, 0.55, every=2.6, sides=6)
        pipetip(q, line[0], line[0] - line[1], 1.1, 0.56)
    # the valve: a red hand wheel on the hip end of the bottle
    rod(q, "Accent", at(0.1), at(-0.5), 0.4, 8)
    lathe(q, "Red", at(-0.8), at(-0.3), [(0, 0.8), (0.5, 1.0), (1, 0.8)], 8)
    bolt(q, at(-0.8), -u, 0.4)
    # a thin ram under the bone, from hip to knee
    ram(q, P(-11.0, 0.5), P(-2.0, 8.2), 0.55)
    block(q, "Detail", P(-12.2, 1.8), P(-10.8, 0.3), 0.5, 0.8)
    block(q, "Detail", P(-3.0, 9.8), P(-1.8, 8.0), 0.5, 0.8)
    lathe(q, "Hardware", KNEE - SIDE * 3.0, KNEE + SIDE * 3.0, [(0, 2.0), (1, 2.0)], 12)


def bowl_at(h, k, a):
    """A point on the back of the bowl: h out from its mouth, k the size of the ring there, a round the ring."""
    return BOWL + BOWL_OUT * h + BOWL_WAY * (math.cos(a) * BOWL_LONG * k) + SIDE * (math.sin(a) * BOWL_WIDE * k)


def bowl_face(h, a):
    """A plane lying on the bowl at height h: its x runs round the bowl."""
    (h0, k0), (h1, k1) = next((p, q_) for p, q_ in zip(BOWL_PROFILE, BOWL_PROFILE[1:]) if p[0] <= h <= q_[0])
    k = k0 + (k1 - k0) * (h - h0) / (h1 - h0)
    p = bowl_at(h, k, a)
    round_ = (bowl_at(h, k, a + 0.05) - bowl_at(h, k, a - 0.05)).normalized()
    up = (bowl_at(h1, k1, a) - bowl_at(h0, k0, a)).normalized()
    out = round_.cross(up).normalized()
    if out.dot(p - BOWL - BOWL_OUT * 1.0) < 0:
        out = -out
    return face(p, round_, out.cross(round_), out)


def bowl(q):
    """A shallow open bowl behind the knee, in bolted cobalt petals with louvres and drilled holes."""
    ring_ = lambda h, k, n=14: [bowl_at(h, k, TAU * i / n) for i in range(n)]
    solid(q, "Primary", [ring_(h, k) for h, k in BOWL_PROFILE])
    solid(q, "Hardware", [ring_(h, k) for h, k in ((-0.55, 0.8), (0.05, 0.93))])
    solid(q, "Accent", [ring_(h, k) for h, k in ((-0.12, 0.98), (0.08, 1.04), (0.45, 1.02), (0.6, 0.96))])
    for a in (0.78, -0.78, TAU / 2 - 0.78, TAU / 2 + 0.78):  # white bolted seams from the mouth to the back
        rings = []
        for h, k in BOWL_PROFILE:
            d = 0.085 / max(k, 0.4)
            rings.append([bowl_at(h, k - 0.04, a - d), bowl_at(h, k - 0.04, a + d), bowl_at(h + 0.1, k + 0.05, a + d), bowl_at(h + 0.1, k + 0.05, a - d)])
        solid(q, "Accent", rings)
        f = bowl_face(1.0, a)
        bolt(q, f @ V(0, 0, 0.2), f.to_3x3() @ V(0, 0, 1), 0.3, "Detail")
    for a in (TAU / 4, -TAU / 4):  # louvres on both flanks
        f = bowl_face(1.45, a)
        plate(q, "Secondary", f, 3.3, 1.7, 0.26, 0.4)
        for x in (-0.95, 0.0, 0.95):
            strip(q, "Hardware", f, x, 0, 0.45, 1.15, 0.24, 0.1)
    for a in (0.0, TAU / 2):  # drilled holes at both ends
        for da in (-0.3, 0.3):
            hole(q, bowl_face(1.4, a + da), 0, 0, 0.05, 0.42)
    f = face(BOWL + BOWL_OUT * 3.12, BOWL_WAY, SIDE, BOWL_OUT)
    lathe(q, "Accent", f @ V(0, 0, -0.1), f @ V(0, 0, 0.35), [(0, 1.05), (1, 0.9)], 10)
    lathe(q, "Hardware", f @ V(0, 0, 0.3), f @ V(0, 0, 0.55), [(0, 0.45), (1, 0.4)], 8)


def shin(q):
    drum(q, KNEE, 4.0, 2.7, "Primary", 5)
    bowl(q)
    block(q, "Detail", KNEE, BOWL - BOWL_WAY * 0.8, 0.8, 1.6)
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
            plate(q, "Secondary", f, 3.9, 2.1, 0.3, 0.4)
            for x in (-0.75, 0.75):
                m = f @ Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(18), 4, "Z")
                strip(q, "Hardware", m, 0, 0, 0.6, 1.4, 0.29, 0.08)
                strip(q, "Accent", m, 0.48, 0, 0.3, 1.5, 0.29, 0.24)
            for u, k in ((u0 + 0.035, 0.86), (u1 - 0.035, 0.2)):
                bolt(q, A.at(u, k, s * (A.w(u) + 0.04)), (0, s, 0), 0.34)
    for u in (0.352, 0.677):  # chrome bands in the gaps
        A.cover(q, "Accent", u - 0.016, u + 0.016, 0.1, 0.92, -0.15, 0.0, 1, 0.5)
    for s in (1, -1):
        # polished side pipe along the inside of the boxes
        path = [A.at(0.12, -0.12, s * 1.9), A.at(0.38, -0.18, s * 2.5), A.at(0.62, -0.18, s * 2.6), A.at(0.84, -0.14, s * 2.3)]
        pipe_(q, path, 0.6, sides=6)
        collar(q, path[0], path[1] - path[0], 0.95, 0.7, "Copper", 8)
        pipetip(q, path[-1], path[-1] - path[-2], 1.6, 0.62)
        hose(q, [P(-0.6, 12.0, s * 2.6), P(1.6, 7.6, s * 3.4), P(5.4, 1.2, s * 3.5), P(8.8, -4.5, s * 3.0), P(10.2, -6.0, s * 2.2)])
    c, e = P(2.0, 7.8), P(7.4, -1.8)
    coilover(q, c, e, 0.8, 5)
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
