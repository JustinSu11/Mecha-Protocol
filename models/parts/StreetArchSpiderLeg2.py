"""Market Awning: a garage-built arched spider leg, a striped cobalt fender over an open tube frame and a shin of two fat polished
pipes with heat tint and clamp blocks, down to one broad vented blade.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.StreetArchSpiderLeg import *  # noqa: F403

GRADE = "Street"
PLAIN = 9800

FENDER = Arc(
    [(-13.8, 3.8), (-9.6, 10.2), (-4.0, 15.2), (1.2, 17.6), (4.8, 17.5)],
    [(-12.2, 2.6), (-7.9, 8.4), (-3.2, 12.9), (1.4, 15.0), (4.0, 15.6)],
    [2.5, 3.4, 3.6, 3.3, 2.2],
)
CHORD_A, CHORD_B = P(-13.4, -0.2), P(0.4, 11.4)


def thigh(q):
    hip(q)
    A = FENDER
    chord = lambda t, y=0.0: CHORD_A.lerp(CHORD_B, t) + SIDE * y
    d = (CHORD_B - CHORD_A).normalized()
    # the lower chord: two chrome tubes, clamped
    for s in (1, -1):
        rod(q, "Accent", chord(0, s * 1.9), chord(1, s * 1.9), 0.85, 10)
        for t, ch in ((0.04, "Hardware"), (0.215, "Detail"), (0.64, "Detail"), (0.775, "Hardware")):
            collar(q, chord(t, s * 1.9), d, 1.12, 0.6, ch, 8)
        collar(q, chord(0.35, s * 1.9), d, 1.2, 0.7, "Hardware", 8)
        for t, ch in ((0.93, "Copper"), (0.958, "Foam")):
            collar(q, chord(t, s * 1.9), d, 1.04, 0.5, ch, 6)
        anline(q, [P(-13.0, -1.4, s * 2.6), P(-8.6, 0.8, s * 3.3), P(-3.2, 5.6, s * 3.3), P(0.0, 9.0, s * 2.4)], 0.3)
    # posts from the chord up to the fender, each with a foot clamp and a head plate
    for t, u in ((0.1, 0.13), (0.5, 0.47), (0.88, 0.84)):
        a, b = chord(t), A.at(u, 0.2)
        for s in (1, -1):
            block(q, "Detail", a + SIDE * (s * 1.9), b + SIDE * (s * 2.3), 0.55, 0.4)
            bolt(q, a + SIDE * (s * 2.8), (0, s, 0), 0.34)
        block(q, "Accent", a + V(-d.x, 0, -d.z) * 0.9, a + d * 0.9, 1.05, 2.5)
        rod(q, "Hardware", b - SIDE * 3.0, b + SIDE * 3.0, 0.55, 8)
        for s in (1, -1):
            rod(q, "Accent", b + SIDE * (s * 2.9), b + SIDE * (s * 3.35), 0.8, 6)
    # an oil tank in the first window and a coil-over in the second
    a, b = chord(0.22) + V(-0.9, 0, 1.6), chord(0.4) + V(-0.9, 0, 1.6)
    lathe(q, "Secondary", a, b, [(0, 0.9), (0.12, 1.55), (0.88, 1.55), (1, 0.9)], 12)
    for t in (0.22, 0.78):
        collar(q, a.lerp(b, t), d, 1.75, 0.55, "Hardware", 10)
    c = a.lerp(b, 0.5)
    for s in (1, -1):
        rod(q, "Accent", c + SIDE * (s * 1.4), c + SIDE * (s * 1.9), 0.7, 8)
        rod(q, "Red", c + SIDE * (s * 1.85), c + SIDE * (s * 2.15), 0.4, 6)
    coilover(q, chord(0.54) + V(0.2, 0, 0.6), A.at(0.79, 0.1), 1.2, 4)
    # the fender: a thick striped hood with side skirts
    for u0, u1 in ((0.0, 0.32), (0.345, 0.655), (0.68, 1.0)):
        A.cover(q, "Primary", u0, u1, 0.25, 1.0, 0.0, 0.2, 4, 0.8)
        for s in (1, -1):
            A.band(q, "Secondary", u0 + 0.015, u1 - 0.012, s * 0.5, s * 1.5, 0.22, 0.2, 4)
            A.rib(q, "Accent", u0 + 0.015, u1 - 0.015, 0.16, 0.34, s, 0.3, 0.02)
            for u in (u0 + 0.04, u1 - 0.045):
                bolt(q, A.at(u, 0.66, s * (A.w(u) + 0.03)), (0, s, 0), 0.34)
    for u in (0.332, 0.668):
        A.cover(q, "Accent", u - 0.022, u + 0.022, 0.12, 1.08, 0.32, 0.0, 1, 0.4)
        A.band(q, "Hardware", u - 0.012, u + 0.012, -1.0, 1.0, 0.5, 0.45, 1)
    for u in (0.08, 0.24, 0.42, 0.58, 0.76, 0.9):  # ribs under the fender
        A.cover(q, "Detail", u - 0.016, u + 0.016, 0.02, 0.4, -0.45, 0.0, 1, 0.2)
    for s in (1, -1):
        for u in (0.09, 0.165, 0.24):
            hole(q, A.flank(u, 0.66, s, 0.08), 0, 0, 0.0, 0.5)
        for u in (0.41, 0.47, 0.53, 0.59):
            f = A.flank(u, 0.66, s, 0.06) @ Matrix.Rotation(math.radians(20), 4, "Z")
            strip(q, "Hardware", f, 0, 0, 0.45, 1.6, 0.0, 0.1)
            strip(q, "Primary", f, 0.36, 0, 0.26, 1.75, 0.0, 0.3)
        for u in (0.76, 0.835, 0.91):
            hole(q, A.flank(u, 0.66, s, 0.07), 0, 0, 0.0, 0.5)
    lathe(q, "Hardware", KNEE - SIDE * 3.0, KNEE + SIDE * 3.0, [(0, 2.0), (1, 2.0)], 12)
    cheeks(q, KNEE, A.at(0.84, 0.2), 1.6, 1.2)


def shin(q):
    drum(q, KNEE, 4.3, 2.5, "Primary", 5)
    a, b = P(2.9, 11.8), P(11.0, -5.2)
    d = (b - a).normalized()
    front = V(-d.z, 0, d.x)
    front = front if front.x > 0 else -front
    at = lambda t, n=0.0, y=0.0: a.lerp(b, t) + front * n + SIDE * y
    block(q, "Detail", KNEE, at(0.06), 1.5, 2.4)
    block(q, "Hardware", at(0.02, -0.6), at(0.99, -0.6), 0.8, 1.0)
    for s in (1, -1):
        y = s * 1.95
        rod(q, "Accent", at(0.0, 0.3, y), at(0.8, 0.3, y), 1.55, 10)
        lathe(q, "Copper", at(0.8, 0.3, y), at(0.86, 0.3, y), [(0, 1.55), (1, 1.55)], 10)
        lathe(q, "Foam", at(0.86, 0.3, y), at(0.91, 0.3, y), [(0, 1.55), (1, 1.5)], 10)
        lathe(q, "Accent", at(0.91, 0.3, y), at(1.0, 0.1, y * 0.7), [(0, 1.5), (1, 0.95)], 10)
        for t, ch in ((0.02, "Hardware"), (0.215, "Secondary"), (0.775, "Hardware")):
            vband(q, at(t, 0.3, y), d, 1.6, 0.75, front, 10)
        collar(q, at(0.51, 0.3, y), d, 1.82, 0.6, "Primary", 10)
        # a drilled heat shield on the front of the upper run
        solid(q, "Primary", [[at(t, 0.3 + r * math.cos(k), y + r * math.sin(k)) for k in (-1.0, -0.45, 0.45, 1.0) for r in (2.0,)] + [at(t, 0.3 + 1.5 * math.cos(k), y + 1.5 * math.sin(k)) for k in (1.0, 0.45, -0.45, -1.0)] for t in (0.07, 0.19)])
        for t in (0.095, 0.165):
            hole(q, face(at(t, 2.32, y), SIDE, -d, front), 0, 0, 0.0, 0.42)
        # braided hose behind the pipes
        anline(q, [P(0.4, 11.2, s * 2.6), P(2.4, 6.6, s * 3.3), P(5.6, 0.4, s * 3.6), P(8.4, -4.8, s * 3.0), P(10.2, -6.4, s * 2.0)], 0.32)
    # two clamp blocks that hold both pipes, and a long vented guard between them
    for t0, t1 in ((0.27, 0.4), (0.62, 0.75)):
        sec = [(-1.7, -3.2), (-1.7, 3.2), (-1.0, 3.9), (1.7, 3.9), (2.45, 3.0), (2.45, -3.0), (1.7, -3.9), (-1.0, -3.9)]
        solid(q, "Primary", [[at(t, n, y) for n, y in sec] for t in (t0, t1)])
        for s in (1, -1):
            solid(q, "Secondary", [[at(t, n, y) for n, y in ((2.35, s * 0.6), (2.35, s * 1.6), (2.66, s * 1.6), (2.66, s * 0.6))] for t in (t0 + 0.005, t1 - 0.005)])
            solid(q, "Accent", [[at(t, n, s * y) for n, y in ((-0.3, 3.75), (-0.3, 4.12), (0.5, 4.12), (0.5, 3.75))] for t in (t0 - 0.008, t1 + 0.008)])
            for t in (t0 + 0.03, t1 - 0.03):
                bolt(q, at(t, 1.3, s * 3.88), (0, s, 0), 0.34)
                bolt(q, at(t, 2.45, s * 2.6), front, 0.32)
    for s in (1, -1):
        solid(q, "Secondary", [[at(t, n, s * y) for n, y in ((-0.9, 3.15), (-0.9, 3.85), (1.2, 3.85), (1.2, 3.15))] for t in (0.42, 0.6)])
        for t in (0.455, 0.51, 0.565):
            strip(q, "Hardware", face(at(t, 0.15, s * 3.85), front, -d, SIDE * s), 0, 0, 1.6, 0.55, 0.0, 0.12)
    # the coil-over across the inside of the bend
    c, e = P(-1.0, 8.4), P(7.4, -2.4)
    coilover(q, c, e, 1.05, 6)
    cheeks(q, KNEE, c + V(0.1, 0, -0.1), 0.9, 0.7)
    block(q, "Detail", e + V(-0.3, 0, -0.2), at(0.74, -0.5), 0.7, 1.0)


def foot(q):
    drum(q, ANKLE, 3.3, 2.1, "Primary", 4)
    a, b = ANKLE, TIP
    u = (b - a).normalized()
    n = V(-u.z, 0, u.x)
    if n.x < 0:
        n = -n
    ab = lambda d, h, y=0.0: a + u * d + n * h + SIDE * y
    L = (b - a).length
    lathe(q, "Hardware", ab(0.6, 0), ab(3.0, 0), [(0, 1.9), (1, 1.6)], 10)
    lathe(q, "Accent", ab(1.6, 0), ab(2.5, 0), [(0, 1.9), (0.5, 2.15), (1, 1.9)], 12)
    # one broad blade, ending inside the heat ring: a chrome edge, a cobalt cheek on each side, a white stripe and drilled holes
    solid(q, "Detail", [[ab(d, h, y * w) for d, h in ((2.0, 1.7), (5.0, 2.3), (10.0, 1.1), (11.3, 0.7), (11.3, -0.55), (8.0, -1.2), (2.4, -1.6))] for y, w in ((-1, 0.75), (1, 0.75))])
    for s in (1, -1):
        solid(q, "Primary", [[ab(d, h, s * y) for d, h in ((2.4, 1.5), (5.0, 2.0), (9.6, 0.9), (10.8, 0.25), (7.6, -0.9), (2.8, -1.3))] for y in (0.65, 1.25)])
        solid(q, "Secondary", [[ab(d, h, s * y) for d, h in ((3.0, 0.85), (3.0, 1.45), (9.4, 0.65), (9.4, 0.3))] for y in (1.2, 1.45)])
        for d in (4.0, 5.9, 7.8):
            hole(q, face(ab(d, -0.15, s * 1.25), u, n, SIDE * s), 0, 0, 0.0, 0.46)
    # one closed heat-tint ring round the whole blade, straw then violet, and the chrome point
    for d0, d1, ch, g in ((10.95, 11.5, "Copper", 0.0), (11.5, 11.9, "Foam", -0.1)):
        sec = ((-1.15, -0.55), (-1.15, 0.6), (-0.65, 1.15), (0.65, 1.15), (1.15, 0.6), (1.15, -0.55), (0.65, -1.0), (-0.65, -1.0))
        solid(q, ch, [[ab(d, h * (1 + g), y * (1 + g)) for y, h in sec] for d in (d0, d1)])
    lathe(q, "Accent", ab(11.8, 0.05), ab(L, 0), [(0, 0.85), (1, 0.05)], 8)
    solid(q, "Primary", [[ab(d, h, y) for d, h in ((2.0, 1.5), (2.4, 2.15), (5.0, 2.45), (6.8, 1.85), (5.0, 1.6))] for y in (-0.95, 0.95)])
    for y in (-0.45, 0.45):
        solid(q, "Secondary", [[ab(d, h, y + dy) for d, h in ((2.7, 2.1), (2.7, 2.48), (4.9, 2.72), (4.9, 2.35))] for dy in (-0.24, 0.24)])


def build():
    return make("StreetArchSpiderLeg2", thigh, shin, foot)
