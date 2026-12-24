"""War Tusk: an arched spider leg in black and red with a war boar's head on its thigh, whose two great ivory tusks sweep under
the thigh and up past the high knee.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "Warlord"
PLAIN = 10400
PAINTS = dict(
    Primary="#eadab0",  # ivory
    Secondary="#a9291f",  # war red
    Accent="#cc9a39",  # brass
    Gold="#cc9a39",
    Rock="#332c36",  # black lacquer
    Hardware="#141519",
    Detail="#777c86",
    Glow="#ff7a1e",
)
GLOW = "#ff7a1e"
MESHES = meshes()


def old(t, h, y=0.0):
    """A spot along the thigh: how far from the root of the arch and how far above it."""
    return V((-12.8 + 0.7246 * t - 0.689 * h, y, 0.689 * t + 0.7246 * h))


def plates(k, m, w, cuts, colors, grow=1.0):
    """Lacquer shells with a brass edge, bolts and an ivory fang at the end of each."""
    for i, (t0, t1) in enumerate(cuts):
        g = grow * (1.0 + 0.03 * (i % 2))
        shell(k, colors[i % len(colors)], w, t0, t1, g, 0.0, 0.1, 2)
        span = t1 - t0
        lip(k, w, t1 - span * 0.08, g * 1.1)
        for u in (-0.82, -0.38, 0.38, 0.82):
            p, n = on(w, t1 - span * 0.26, u, g * 1.07)
            bolt(m, p, n, 0.27)
        studs(m, w, t0 + span * 0.2, g, 0.0, (-0.82, -0.4, 0.4, 0.82), 0.22)
        for u in (-0.99, 0.99):
            for f in (0.3, 0.45, 0.6, 0.75):
                studs(m, w, t0 + span * f, g * (1.0 + 0.05 * f), 0.0, (u,), 0.2)
        strips(k, w, t0, t1, g)
        belly_plate(k, w, t0, t1, g, colors[(i + 1) % len(colors)], ((0.32, -0.68), (0.32, 0.68), (0.7, -0.68), (0.7, 0.68)), m)


def boar(k, m):
    """The living detail: a war boar's head on the root of the thigh, looking toward the knee."""
    out = V((0.7246, 0, 0.689))
    up = V((-0.689, 0, 0.7246))
    c = old(7.3, 3.3)

    def at(x, u, y):
        return c + out * x + up * u + SIDE * y

    def ring_(x, w, low, high):
        return [at(x, v, u * w) for u, v in ((-1, low + 0.8), (-1, high - 1.0), (-0.55, high), (0.55, high), (1, high - 1.0), (1, low + 0.8), (0.55, low), (-0.55, low))]

    solid(k, "Rock", [ring_(-3.8, 1.9, -1.8, 1.9), ring_(-1.8, 3.3, -2.3, 3.0), ring_(0.6, 3.1, -1.9, 2.8)])
    solid(k, "Secondary", [ring_(0.3, 3.3, -1.5, 3.0), ring_(2.2, 2.4, -1.2, 1.9), ring_(4.2, 1.5, -1.0, 1.0), ring_(5.2, 1.4, -1.0, 0.8)])
    # The snout: a brass-ringed disc with two nostrils.
    face_ = face(at(5.3, -0.1, 0), SIDE, up, out)
    plate(k, "Accent", face_, poly(10, 2.0, 0.3), 0.7, 0.9)
    plate(k, "Rock", face_ @ Matrix.Translation((0, 0, 0.65)), poly(10, 1.35, 0.3), 0.35, 0.9)
    for s in (-1, 1):
        plate(k, "Glow", face_ @ Matrix.Translation((s * 0.58, 0, 0.97)), poly(6, 0.4), 0.18, 0.8)
    for x in (2.6, 3.6):  # wrinkle bands on the snout
        solid(k, "Accent", [ring_(x + dx, 2.0 - (x - 2.6) * 0.55 + 0.25, -1.0, 1.45 - (x - 2.6) * 0.5 + 0.25) for dx in (-0.18, 0.18)])
    # Under the head: a red chin plate with a brass rim and studs, and a row of bristles along each side of it.
    chin = ((-3.4, -1.8, 1.35), (-1.9, -2.25, 2.0), (-0.7, -2.1, 1.9))
    solid(k, "Secondary", [[at(x, low + d, y) for y, d in ((-w, 0.2), (w, 0.2), (w * 0.8, -0.45), (-w * 0.8, -0.45))] for x, low, w in chin])
    for s in (-1, 1):
        pipe(k, "Accent", [at(x, low - 0.42, s * w * 0.82) for x, low, w in chin], 0.2, 3, 1)
        for x, low in ((-2.9, -1.95), (-1.3, -2.18)):
            p = at(x, low - 0.45, s * 0.8)
            lathe(m, "Accent", p + up * 0.15, p - up * 0.3, [(0, 0.38), (1, 0.26)], 6)
        for x, low, y in ((-3.0, -1.5, 2.5), (-2.0, -1.7, 3.0), (-1.0, -1.6, 3.0)):
            horn(m, "Accent", [at(x, low, s * (y - 0.4)), at(x - 0.35, low - 0.8, s * y), at(x - 1.0, low - 1.35, s * (y + 0.1))], (0.42, 0.26, 0.04), 4, 1)
    pipe(k, "Accent", [at(-1.9, -2.7, -1.6), at(-1.9, -2.75, 1.6)], 0.2, 3, 1)
    # A red collar with a brass edge and rivets round the back of the head.
    for ch, x0, x1, grow in (("Secondary", -3.25, -2.3, 0.2), ("Accent", -2.45, -2.15, 0.32)):
        solid(k, ch, [ring_(x, 1.9 + 0.7 * (x + 3.8) + grow, -1.8 - 0.25 * (x + 3.8) - grow, 1.9 + 0.55 * (x + 3.8) + grow) for x in (x0, x1)])
    for s in (-1, 1):
        for u in (-1.2, 0.0, 1.2):
            rivet_(m, at(-2.85, u, s * 2.75), SIDE * s, 0.24)
    # The back of the head: a red hatch in a brass ring, with studs.
    back = face(at(-3.8, 0.05, 0), SIDE, up, -out)
    plate(k, "Accent", back, poly(6, 1.75, 0.39), 0.3, 0.92)
    plate(k, "Secondary", back @ Matrix.Translation((0, 0, 0.3)), poly(6, 1.3, 0.39), 0.3, 0.85)
    lathe(k, "Accent", back @ V((0, 0, 0.5)), back @ V((0, 0, 0.95)), [(0, 0.55), (1, 0.35)], 6)
    # The lower jaw, a light in the mouth and small teeth.
    solid(k, "Glow", [[at(x, v, u) for u, v in ((-1.6, -1.0), (1.6, -1.0), (1.2, -2.0), (-1.2, -2.0))] for x in (0.6, 3.0)])
    solid(k, "Rock", [ring_(x, w, lo, hi) for x, w, lo, hi in ((-0.8, 2.4, -3.6, -1.9), (2.0, 1.8, -3.5, -2.3), (4.3, 0.9, -2.9, -2.1))])
    lip_ = [at(-0.6, -2.1, 2.55), at(2.2, -2.4, 1.85), at(4.3, -2.2, 0.9), at(4.3, -2.2, -0.9), at(2.2, -2.4, -1.85), at(-0.6, -2.1, -2.55)]
    pipe(k, "Accent", lip_, 0.25, 4, 1)
    for s in (-1, 1):
        for x, w in ((2.2, 1.6), (3.2, 1.25)):
            horn(k, "Primary", [at(x, -2.4, s * w), at(x + 0.1, -1.7, s * (w + 0.2)), at(x, -1.0, s * w)], (0.3, 0.2, 0.04), 4, 2)
        # Eyes under heavy brass brows.
        n = (out * 0.45 + up * 0.15 + SIDE * s * 0.88).normalized()
        e = at(1.3, 1.35, s * 2.85)
        f = face(e, out, up, n)
        lean = 1 if f.to_3x3().col[0].dot(out) > 0 else -1
        for ch, g, lift in (("Hardware", 1.45, 0.3), ("Glow", 1.0, 0.55)):
            pts = [(x * lean * g, y * g) for x, y in ((-0.9, 0.3), (-0.3, -0.45), (0.95, -0.2), (0.3, 0.45))]
            plate(k, ch, f, pts if lean > 0 else pts[::-1], lift, 0.85)
        horn(k, "Accent", [at(3.0, 1.2, s * 1.9), at(1.5, 2.45, s * 3.0), at(-0.5, 2.6, s * 3.2)], (0.3, 0.55, 0.15), 5, 2)
        # Ears, pointed and swept back.
        horn(k, "Secondary", [at(-1.2, 2.4, s * 2.3), at(-1.9, 3.6, s * 3.1), at(-3.1, 4.3, s * 3.5)], (1.1, 0.7, 0.05), 5, 3)
        horn(k, "Accent", [at(-0.85, 2.5, s * 2.5), at(-1.5, 3.4, s * 3.3), at(-2.4, 3.95, s * 3.6)], (0.4, 0.28, 0.04), 4, 3)
        # Cheek armor: a red plate with a brass boss, and rivets for close up.
        f = face(at(-1.3, 0.2, s * 3.2), out, up, SIDE * s)
        plate(k, "Secondary", f, [(-1.6, -0.9), (-0.8, -1.5), (1.2, -1.3), (1.7, 0.2), (0.6, 1.5), (-1.3, 1.2)], 0.45, 0.86)
        lathe(k, "Accent", f @ V((0, 0, 0.35)), f @ V((0, 0, 0.9)), [(0, 0.75), (0.6, 0.7), (1, 0.35)], 8)
        for x, y in ((-1.1, -0.8), (1.0, -0.8), (1.1, 0.2), (-1.0, 0.8), (0.3, 1.0)):
            rivet_(m, f @ V((x, y, 0.42)), SIDE * s, 0.18)
        for i in range(5):
            rivet_(m, at(-3.0 + i * 0.75, -1.5, s * (2.5 + min(i, 3) * 0.22)), SIDE * s, 0.22)
        # The tusk: from the corner of the mouth, under the thigh and up past the knee. Its root sits in a black socket with
        # brass rims that reaches into the jaw.
        root = at(2.6, -2.0, s * 1.9)
        radii = (1.2, 1.6, 1.45, 0.95, 0.05)
        pts = horn(k, "Primary", [root, old(11.6, -2.4, s * 3.9), old(15.6, -2.3, s * 4.1), old(20.2, 0.0, s * 3.9), old(24.4, 3.5, s * 3.0)], radii, 7, 5)
        end = pts[int(0.11 * (len(pts) - 1))]
        d = (end - root).normalized()
        lathe(k, "Rock", root - d * 0.7, end, [(0, 1.55), (0.15, 1.8), (1, 1.75)], 7)
        lathe(k, "Accent", end - d * 0.45, end + d * 0.3, [(0, 1.95), (0.7, 1.95), (1, 1.6)], 7)

        def fits(t, long, ch, q, proud):
            """A band that lies tight on the tusk, `t` of the way along it."""
            x = t * (len(radii) - 1)
            i = min(int(x), len(radii) - 2)
            band(q, pts, t, radii[i] + (radii[i + 1] - radii[i]) * (x - i) + proud, ch, long, 12)

        for t in (0.34, 0.62):
            fits(t, 0.6, "Accent", k, 0.12)
            fits(t + 0.05, 0.25, "Rock", m, 0.14)
    # A ridge of black bristles with a brass root down the middle.
    for i, (x, h, long) in enumerate(((1.3, 2.7, 1.4), (0.2, 2.85, 1.9), (-0.9, 2.95, 1.7), (-1.8, 2.7, 1.25), (-2.6, 2.4, 0.9))):
        horn(k, "Rock" if i % 2 else "Secondary", [at(x, h - 0.3, 0), at(x - long * 0.35, h + long * 0.65, 0), at(x - long, h + long * 0.9, 0)], (0.7, 0.4, 0.04), 4, 2)
        lathe(m, "Accent", at(x, h - 0.2, 0), at(x - 0.1, h + 0.25, 0), [(0, 0.75), (1, 0.6)], 6)


BONE = Way([old(13.8, 0.8), old(16.6, 1.3), old(19.6, 1.0)], [(1.9, 1.5), (2.1, 1.7), (1.6, 1.3)], CROWN)


def thigh(k, m):
    mount(k, m, "Secondary")
    beam(k, m, th(2.0), th(19.7), 1.0, 1.08)
    boar(k, m)
    shell(k, "Hardware", BONE, 0.03, 0.96, 0.72, -0.2, 0.0, 5)
    plates(k, m, BONE, ((0.0, 0.45), (0.53, 0.98)), ("Secondary", "Rock"))
    for t in (0.49,):
        slit(k, BONE, t, 0.02)
    # Brass clamps that hold each tusk to the bone.
    for s in (-1, 1):
        for t, q_ in ((13.6, old(13.6, -2.5, s * 4.0)), (18.2, old(18.2, -1.1, s * 4.0))):
            beam(k, m, old(t, 0.2), q_, 0.4, 0.5)
            p = old(t, 0.2).lerp(q_, 0.4)
            lathe(k, "Accent", p - CLIMB * 0.45, p + CLIMB * 0.45, [(0, 0.8), (1, 0.8)], 6)
    # Two rams on the inside of the bend, a cross bar between them and a feed hose on each flank.
    a, b = th(3.6, -2.7), th(17.2, -3.6)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.45, b + SIDE * s * 1.45, 0.66)
        hose(k, m, [th(2.6, -0.8, s * 2.4), th(6.0, -0.9, s * 2.3), th(11.0, -0.5, s * 2.0), th(16.0, -0.9, s * 2.2), th(19.0, -0.4, s * 1.8)], 0.3)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.55, 0.75)
        rod(k, "Detail", q_ - SIDE * 2.4, q_ + SIDE * 2.4, 0.36, 8)
    c = a.lerp(b, 0.5)
    beam(k, m, th(10.4), c, 0.45, 0.6)
    lathe(k, "Accent", c - SIDE * 1.7, c + SIDE * 1.7, [(0, 0.5), (0.1, 0.65), (0.9, 0.65), (1, 0.5)], 8)


GREAVE = Way([P(3.9, 17.4), P(6.7, 10.4), P(10.0, 2.0), P(12.3, -6.6)], [(1.0, 0.9), (2.3, 1.6), (3.0, 1.8), (2.9, 1.7), (2.0, 1.3)], (1, 0, 0.45))


def shin(k, m):
    drum(k, m, KNEE, 2.6, 2.5, "Secondary")
    beam(k, m, sh(1.0), sh(21.6), 0.85, 0.95)
    # The greave: a dark liner with light in its gaps, black and red shells and small ivory tusks on both sides of each.
    shell(k, "Hardware", GREAVE, 0.03, 0.97, 0.72, -0.25, 0.0, 8)
    cuts = ((0.0, 0.17), (0.215, 0.39), (0.435, 0.61), (0.655, 0.82), (0.865, 1.0))
    plates(k, m, GREAVE, cuts, ("Rock", "Secondary"))
    for t in (0.192, 0.412, 0.632, 0.842):
        slit(k, GREAVE, t, 0.012, 0.79, -0.25)
    for t in (0.3, 0.52, 0.74):
        d, n = GREAVE.way(t), GREAVE.up(t)
        a, b = GREAVE.size(t)
        for s in (-1, 1):
            p = GREAVE.at(t) + SIDE * s * (a * 0.92)
            pts = horn(k, "Primary", [p + d * 0.9, p + SIDE * s * 1.5 + n * 0.5 - d * 0.2, p + SIDE * s * 1.6 + n * 1.0 - d * 2.6], (0.75, 0.55, 0.04), 6, 2)
            band(k, pts, 0.18, 0.95, "Accent", 0.55, 6)
    for t in (0.085, 0.93):  # an ivory crest stud on the first and the last shell
        p, n = on(GREAVE, t, 0, 0.95)
        horn(k, "Primary", [p - n * 0.2, p + n * 0.9, p + n * 1.4 - GREAVE.way(t) * 0.9], (0.6, 0.4, 0.04), 5, 2)
    for s_t, t in ((4.6, 0.22), (11.0, 0.5), (17.6, 0.8)):  # struts from the bone to the greave
        p, q_ = GREAVE.at(t) - GREAVE.up(t) * 0.8, sh(s_t)
        beam(k, m, q_, p, 0.5, 0.55)
        c = q_.lerp(p, 0.25)
        lathe(k, "Accent", c - SIDE * 1.15, c + SIDE * 1.15, [(0, 0.55), (0.2, 0.7), (0.8, 0.7), (1, 0.55)], 8)
    # The rams and hoses on the inside of the bend.
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.55)
        hose(k, m, [sh(1.2, -0.6, s * 2.3), sh(6.0, -0.6, s * 2.2), sh(12.0, -0.2, s * 2.0), sh(18.0, -0.6, s * 1.7), sh(21.4, -0.2, s * 1.2)], 0.28)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Detail", q_ - SIDE * 2.0, q_ + SIDE * 2.0, 0.32, 8)


def foot(k, m):
    drum(k, m, ANKLE, 2.0, 2.4, "Secondary")
    u = (TIP - ANKLE).normalized()
    at = lambda t: ANKLE.lerp(TIP, t)
    # A pile driver's stake: a black shaft with three brass-edged ribs and one point.
    lathe(k, "Hardware", at(0.05), at(0.66), [(0, 1.25), (1, 1.05)], 10)
    for t, r in ((0.2, 1.85), (0.38, 1.7), (0.56, 1.55)):
        lathe(k, "Rock", at(t), at(t + 0.12), [(0, r - 0.4), (0.25, r), (0.75, r), (1, r - 0.4)], 10)
        lathe(k, "Accent", at(t + 0.045), at(t + 0.075), [(0, r + 0.14), (1, r + 0.14)], 10)
        for i in range(8):
            a = TAU * i / 8
            side = u.orthogonal().normalized()
            way = side * math.cos(a) + u.cross(side) * math.sin(a)
            rivet_(m, at(t + 0.03) + way * r * 0.98, way, 0.17)
    horn(k, "Hardware", [at(0.66), at(0.82), at(1.0)], (1.25, 0.7, 0.05), 8, 1)
    lathe(k, "Secondary", at(0.68), at(0.76), [(0, 1.3), (1, 1.05)], 10)
    lathe(k, "Accent", at(0.755), at(0.79), [(0, 1.14), (1, 1.04)], 10)
    # A red guard with a brass edge on the outer face, and an ivory spur on each flank.
    guard = Way([ANKLE + V((1.3, 0, 1.0)), at(0.28) + V((1.45, 0, 0)), at(0.66) + V((0.9, 0, 0))], [(1.6, 0.8), (1.7, 0.95), (0.8, 0.6)], (1, 0, 0.2))
    shell(k, "Secondary", guard, 0.0, 1.0, 1.0, 0.0, 0.0)
    for t in (0.36, 0.86):
        lip(k, guard, t, 1.1)
        studs(m, guard, t - 0.14, 1.05, 0.0, (-0.6, 0.6), 0.22)
    for s in (-1, 1):
        pts = horn(k, "Primary", [ANKLE + V((-0.6, s * 2.1, 0)), ANKLE + V((-2.6, s * 2.5, -1.0)), ANKLE + V((-2.8, s * 2.2, -4.4))], (0.85, 0.6, 0.04), 6, 3)
        band(k, pts, 0.2, 1.0, "Accent", 0.6, 6)


def build():
    return make("WarlordArchSpiderLeg3", PAINTS, thigh, shin, foot)
