"""Eleventh Hour: an arched spider leg whose thigh is an hourglass, two black cones mouth to mouth with the last blood red light running through its neck, and a clock at the knee that shows eleven.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The shin is a row of black bells with the hours on them, a red scythe hangs in the bend, and the foot is the hand of a clock."""

from parts.ForbiddenArchSpiderLeg import *  # noqa: F403

GRADE = "Forbidden"
PLAIN = 10480
PAINTS = dict(
    Primary="#241c20",  # black steel, warm
    Secondary="#8e1428",  # blood red enamel
    Accent="#d8ae5e",  # gold
    Copper="#94723e",
    Hardware="#100f12",
    Detail="#86807e",
    Glow="#ff9060",
)
GLOW = "#ff9060"
MESHES = meshes_()
SHADES = {"Glow": tinted(GLOW)}
# Blood red, from almost out to the hottest point. No pink and no white.
EMBER, BLOOD, RED, FLAME, HEAT = (hex_(c) for c in ("#2c030a", "#7c0414", "#d40a20", "#ff2c1e", "#ff9060"))


def embers(at, size=0.6):
    """A window full of red smoke."""
    n = 0.5 + 0.9 * noise.noise(V(at) * size) + 0.4 * noise.noise(V(at) * size * 2.6)
    return blend([BLOOD, RED, RED, RED, FLAME], n * 0.8)


# ---------------------------------------------------------------- the hourglass

NECK, AXIS = 12.0, 1.25  # where its neck is on the thigh, and how far its middle is over the bone
OPEN = 1.8  # how far the glass shows on both sides of the neck


def radius(t):
    """How wide the glass is, t studs from the hip."""
    far = abs(t - NECK) / (7.6 if t < NECK else 7.2)
    return 1.05 + (1.95 if t < NECK else 2.3) * (min(1.0, far) ** 0.85 - 0.22 * max(0.0, far - 1.0))


class Stave:
    """One plate of a cone: a path from the neck out to the wide end, seen like the paths of the other plates."""

    def __init__(self, phi, near, far, half=0.52, more=None):
        self.radial = CROWN * math.cos(phi) + SIDE * math.sin(phi)
        self.side = -CROWN * math.sin(phi) + SIDE * math.cos(phi)
        self.half, self.lean, self.ends = half, 0.55, (near, far)
        self.path = [self.spot(near + (far - near) * i / 16, more) for i in range(17)]

    def spot(self, t, more):
        return th(t, AXIS) + self.radial * (radius(t) * 0.83 + (more(t) if more else 0.0))

    def at(self, t):
        x = min(max(t, 0), 1) * 16
        i = min(int(x), 15)
        return self.path[i].lerp(self.path[i + 1], x - i)

    def size(self, t):
        r = radius(self.ends[0] + (self.ends[1] - self.ends[0]) * t)
        return r * math.sin(self.half) * 1.04, r * 0.2

    def way(self, t):
        return (self.at(min(1, t + 0.03)) - self.at(max(0, t - 0.03))).normalized()

    def up(self, t):
        d = self.way(t)
        n = self.radial - d * self.radial.dot(d)
        return n.normalized()


def sand(at):
    """The light of the sand under the plates."""
    d = (V((at.x, 0, at.z)) - th(NECK, AXIS)).length
    return blend([FLAME, RED, BLOOD, EMBER], d / 9.5 + 0.2 * noise.noise(V(at) * 0.8))


def glass(at):
    """The thread of sand burns in the waist, deep red sand glows in both cones, and the glass goes dark toward its edge."""
    t = abs((V(at) - th(NECK, AXIS)).dot(CLIMB))
    return blend([HEAT, HEAT, FLAME, RED, RED, BLOOD, EMBER, EMBER], t / OPEN)


def lozenge(k, m, w, t):
    """A red enamel stone in a gold setting on the wide end of a plate."""
    if not t:
        return
    f, _ = seat(w, t, 0.0, 0.62)
    a, long = w.size(t)[0] * 0.3, 0.95
    trimmed(k, f, [(-long, 0), (0, -a), (long, 0), (0, a)], 0.34, 0.12, "Secondary", back=False)
    for s in (-1, 1):
        inlay(m, f, [(-long * 1.5, s * a * 1.5), (0, s * a * 1.75), (long * 1.1, s * a * 0.9)], -0.05, 0.07)


def hourglass_(k, m):
    across = [CROWN * math.cos(TAU * i / 14) + SIDE * math.sin(TAU * i / 14) for i in range(14)]
    turned = lambda q, ch, prof, n=14: solid(q, ch, [[th(t, AXIS) + across[i * 14 // n] * r for i in range(n)] for t, r in prof])
    # the light under the plates of both cones
    with tint(sand):
        for ts in ((4.6, 6.4, 9.0, NECK - OPEN), (NECK + OPEN, 15.0, 16.6, 17.4)):
            turned(k, "Glow", [(t, radius(t) * 0.74) for t in ts], 7)
    # the wide mouth at the knee is closed by a black lid with a gold ring, and light only looks out around it
    r = radius(17.4)
    turned(k, "Hardware", [(17.2, r * 0.6), (17.75, r * 0.56)], 7)
    turned(k, "Accent", [(17.6, r * 0.4), (17.95, r * 0.34)], 7)
    # two smooth cones of glass that meet in a narrow waist, with the thread of sand between them
    with tint(glass):
        turned(k, "Glow", [(NECK + d * OPEN, r) for d, r in ((-1, 1.3), (-0.8, 1.24), (-0.56, 0.88), (-0.34, 0.46), (-0.2, 0.2), (0.2, 0.2), (0.34, 0.46), (0.56, 0.88), (0.8, 1.24), (1, 1.3))])
    for i, phi in enumerate((0.0, 1.13, -1.13, 2.2, -2.2)):  # the lower cone, wide at the hip
        w = Stave(phi, NECK - OPEN + 0.05, 4.0 if i == 0 else 3.2 if i < 3 else 3.8)
        crest_plate(k, m, w, 0.03, 0.97, 10 + 3 * i, i < 3, 0.5 if i == 0 else 0.0, 0.3 if i else 0.15, sand, rows=arrow(0.03, 0.97, 0.94, 0.22, 0.9))
        lozenge(k, m, w, 0.78 if i else 0.0)
    for i, phi in enumerate((0.0, 1.13, -1.13, 2.2, -2.2)):  # the upper cone, open toward the knee
        w = Stave(phi, NECK + OPEN - 0.05, 24.6 if i == 0 else 19.3 if i < 3 else 17.8)
        crest_plate(k, m, w, 0.03, 0.97, 30 + 3 * i, i < 3, 0.6 if i == 0 else 0.0, 0.35, sand if i else False, rows=arrow(0.03, 0.97, 0.94, 0.16, 0.9))
        lozenge(k, m, w, 0.76 if i else 0.0)
        if i == 0:  # the belly of the long plate, which hangs over the clock: a burning window between gold ribs
            for q, half, near, far in ((0.58, 1.25, 0.5, 0.46), (0.79, 0.62, 0.42, 0.22)):
                belly(k, m, w, q, half, near, far, 0.35 * q, 200 + int(q * 10))
    # the gold rings that hold the glass, the black discs behind them, and the four pillars of the frame
    for d in (-1, 1):
        t = NECK + d * (OPEN + 0.12)
        turned(k, "Accent", [(t - 0.24, 1.62), (t - 0.12, 1.86), (t + 0.12, 1.86), (t + 0.24, 1.62)])
        clamp_(m, "Hardware", th(t + d * 0.1, AXIS), CLIMB, 0.42, 1.74, 28)
        for i in range(14):
            o = across[i]
            nut(m, face(th(t, AXIS) + o * 1.83, CLIMB, CLIMB.cross(o), o), 0, 0, 0, 0.11, "Detail")
    for i in range(4):
        o = (CROWN * math.cos(TAU * (i + 0.5) / 4) + SIDE * math.sin(TAU * (i + 0.5) / 4)) * 1.62
        a, b = (th(NECK + d * OPEN, AXIS) + o for d in (-1, 1))
        husk(k, "Accent", a, b, [(0, 0.26), (0.14, 0.15), (0.5, 0.21), (0.86, 0.15), (1, 0.26)], 6)
        for x in (0.14, 0.5, 0.86):
            clamp_(m, "Copper", a.lerp(b, x), CLIMB, 0.09, 0.28, 10, True)


def thigh(k, m):
    bearing(k, m)
    # The bone ends on both sides of the neck, so that nothing stands behind the glass. Two struts under it join the halves.
    bone(k, m, th(2.6), th(NECK - OPEN - 0.05), 0.95, 1.0, 2)
    bone(k, m, th(NECK + OPEN + 0.05), th(18.8), 0.95, 1.0, 2)
    for s in (-1, 1):
        stay_(k, m, th(NECK - OPEN - 0.3, -0.72, s * 0.62), th(NECK + OPEN + 0.3, -0.72, s * 0.62), 0.27)
    for s in (-1, 1):  # the fork that holds the knee
        f = flank(th(18.4, 0, s * 1.45), s, CROWN)
        lean = 1 if f.to_3x3().col[0].dot(CLIMB) > 0 else -1
        trimmed(k, f, turn([(-1.6, -0.95), (1.6, -1.55), (2.6, -0.6), (2.6, 0.6), (1.6, 1.55), (-1.6, 0.95)], lean), 0.5)
        for x, y in ((-1.0, 0.7), (-1.0, -0.7)):
            nut(m, f, x * lean, y, 0.5, 0.17)
    hourglass_(k, m)
    a, b = th(4.2, -2.5), th(16.4, -3.0)
    for s in (-1, 1):
        ram_(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.55)
        cable(k, m, [th(7.6, -0.3, s * 1.2), th(9.8, -0.85, s * 1.5), th(14.2, -0.85, s * 1.5), th(16.4, -0.3, s * 1.2)], 0.24)
    for p, q in ((th(4.4, -0.6), a), (th(16.2, -0.6), b)):
        stay_(k, m, p, q, 0.5)
        husk(k, "Detail", q - SIDE * 2.1, q + SIDE * 2.1, [(0, 0.3), (1, 0.3)], 6, True, True)
    for t in (6.3, 8.7, 14.95):  # a keel plate on the floor of the bone, between the rams
        f = face(th(t, -0.98), CLIMB, SIDE, -CROWN)
        trimmed(k, f, box(-0.95, -0.62, 0.95, 0.62, 0.3), 0.36, 0.1, back=False)
        for x in (-0.6, 0.6):
            nut(m, f, x, 0, 0.36, 0.14)


# ---------------------------------------------------------------- the clock


def hand(q, ch, f, long, wide, z):
    """A spade hand that points up in a plane."""
    slab_(q, ch, f, [(-wide * 0.35, -long * 0.22), (wide * 0.35, -long * 0.22), (wide * 0.3, long * 0.52), (wide, long * 0.66), (0, long), (-wide, long * 0.66), (-wide * 0.3, long * 0.52)], z, z + 0.16)


def clock(k, m, s):
    """The dial on one flank of the knee: black, with a burning ring, and the last hour lit. It stands clear of the hood."""
    c, r, away = KNEE, 3.05, 0.65
    husk(k, "Hardware", c + SIDE * s * 1.85, c + SIDE * s * (2.7 + away), [(0, 2.1), (0.4, r * 0.95), (1, r * 0.95)], 16, True)
    belt_(k, "Accent", c, s * 1.78, s * 2.2, r * 0.86, 0.86, 12)
    for i in range(16):  # ribs on the back of the dial
        a = TAU * i / 16
        pipe(m, "Detail", [pol(c, 2.1, a, s * 1.86), pol(c, r * 0.9, a, s * 2.35)], 0.09, 6, 1)
    husk(k, "Primary", c + SIDE * s * (2.2 + away), c + SIDE * s * (3.2 + away), [(0, r * 0.98), (0.2, r * 1.05), (1, r * 1.05)], 16)
    husk(k, "Accent", c + SIDE * s * (3.1 + away), c + SIDE * s * (3.55 + away), [(0, r * 1.1), (0.7, r * 1.1), (1, r * 1.0), (0.9, r * 0.92), (0.2, r * 0.9)], 16)
    f = flank(c + SIDE * s * (3.2 + away), s)
    with tint(lambda at: blend([HEAT, FLAME, RED, BLOOD, BLOOD], ((at - f.translation).length / r - 0.56) / 0.34 + 0.12 * noise.noise(at * 0.8))):
        solid(k, "Glow", [[f @ V((math.cos(TAU * i / 16) * r * g, math.sin(TAU * i / 16) * r * g, h)) for i in range(16)] for g, h in ((0.5, -0.1), (0.6, 0.06), (0.75, 0.06), (0.92, 0.04), (0.92, -0.1))])
    slab_(k, "Hardware", f, poly(12, r * 0.62, TAU / 24), -0.1, 0.2)
    # the last hour: a wedge of light between eleven and twelve
    a0, a1 = math.pi / 2, math.pi / 2 + TAU / 12
    with tint(lambda at: blend([HEAT, HEAT, FLAME], (at - f.translation).length / (r * 0.7))):
        slab_(k, "Glow", f, [(0, 0), (math.cos(a0) * r * 0.62, math.sin(a0) * r * 0.62), (math.cos((a0 + a1) / 2) * r * 0.64, math.sin((a0 + a1) / 2) * r * 0.64), (math.cos(a1) * r * 0.62, math.sin(a1) * r * 0.62)], 0.1, 0.34)
    for i in range(12):
        g = f @ Matrix.Rotation(-TAU * i / 12, 4, "Z") @ Matrix.Translation((0, r * 0.75, 0))
        w, h = (0.2, 0.4) if i % 3 == 0 else (0.11, 0.4)
        rows = [[g @ V((x, y, z)) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))] for z in (0.0, 0.3)]
        skin(k, "Accent" if i % 3 == 0 else "Hardware", rows, False, True)
    for i in range(60):
        if i % 5:
            g = f @ Matrix.Rotation(TAU * i / 60, 4, "Z") @ Matrix.Translation((0, r * 0.57, 0))
            slab_(m, "Accent", g, box(-0.03, -0.09, 0.03, 0.09), 0.16, 0.28)
    hand(k, "Accent", f @ Matrix.Rotation(0, 4, "Z"), r * 0.86, 0.3, 0.52)
    hand(k, "Accent", f @ Matrix.Rotation(TAU / 12, 4, "Z"), r * 0.6, 0.36, 0.36)
    p = f.translation
    husk(k, "Accent", p + SIDE * s * 0.1, p + SIDE * s * 0.85, [(0, 0.42), (0.7, 0.4), (1, 0.22)], 8, False, True)
    # small works behind the hands, close up
    for x, y, q in ((0.5, -0.85, 0.52), (-0.62, -0.75, 0.44)):
        for i in range(10):
            slab_(m, "Copper", f @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(TAU * i / 10, 4, "Z"), box(q * 0.8, -0.05, q * 1.12, 0.05), 0.14, 0.26)
        hub = f @ Matrix.Translation((x, y, 0))
        rows = [[hub @ V((math.cos(TAU * j / 20) * w, math.sin(TAU * j / 20) * w, h)) for j in range(20)] for w, h in ((q * 0.86, 0.1), (q * 0.86, 0.28), (q * 0.66, 0.28), (q * 0.66, 0.1))]
        skin(m, "Copper", rows)
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        nut(m, flank(pol(c, r * 1.01, a, s * (3.5 + away)), s), 0, 0, 0, 0.11, "Detail")
        nut(m, face(pol(c, r * 1.04, a, s * (2.8 + away)), SIDE, V((-math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, math.sin(a)))), 0, 0, 0, 0.16)


# ---------------------------------------------------------------- the bells of the shin

BELLS = Way([P(5.2, 14.4), P(8.4, 9.4), P(10.0, 3.6), P(10.9, -4.4)], [(2.0, 1.55), (2.35, 1.75), (2.3, 1.65), (2.0, 1.5), (1.6, 1.25)], (1, 0, 0.3))
HOURS = ("VI", "VII", "VIII", "IX", "X", "XI")


def low_fire(at):
    return blend([FLAME, RED, RED, BLOOD, EMBER], (V((at.x, 0, at.z)) - KNEE).length / 26 + 0.25 * noise.noise(V(at) * 0.8))


def numeral(q, f, text, h=0.86, w=0.16, ch="Accent"):
    """A Roman hour out of raised bars."""
    step = {"I": 0.4, "V": 0.74, "X": 0.74}
    long = sum(step[c] for c in text)
    x = -long / 2

    def bar(x0, x1):
        skin(q, ch, [[f @ V((*p, z)) for p in ((x0 - w / 2, h / 2), (x0 + w / 2, h / 2), (x1 + w / 2, -h / 2), (x1 - w / 2, -h / 2))] for z in (-0.12, 0.13)], False, True)

    for c in text:
        mid = x + step[c] / 2
        if c == "I":
            bar(mid, mid)
        elif c == "V":
            bar(mid - 0.23, mid)
            bar(mid + 0.23, mid)
        else:
            bar(mid - 0.23, mid + 0.23)
            bar(mid + 0.23, mid - 0.23)
        x += step[c]


def bell(k, m, w, t0, t1, hour, i):
    """A black cone that opens toward the foot, with a gold lip drawn out to a point in front, light in its mouth and an hour on it."""
    n, sides = t1 - t0, 8

    def around(t, g, point=0.0, turn_=TAU / 16):
        rows = []
        for j in range(sides):
            a = TAU * j / sides + turn_
            z = math.cos(a)
            q = t + point * max(0.0, z - 0.3)
            c, u, (x, y) = w.at(q), w.up(q), w.size(q)
            rows.append(c + SIDE * math.sin(a) * x * g + u * z * y * g)
        return rows

    tip = n * 0.2
    skin(k, "Primary", [around(t0, 0.55), around(t0 + n * 0.1, 0.72), around(t0 + n * 0.8, 1.08, tip)], True)
    skin(k, "Accent", [around(t0 + n * 0.78, 1.1, tip), around(t0 + n * 0.82, 1.2, tip), around(t0 + n * 0.93, 1.22, tip), around(t0 + n * 0.93, 1.0, tip)])
    with tint(low_fire):
        skin(k, "Glow", [around(t0 + n * 0.88, 1.02, tip), around(t0 + n * 1.02, 0.84, tip), around(t0 + n * 1.1, 0.5)], True, True)
    if i == 0:  # the crown of the first bell: a gold star with a red stone
        c, d = w.at(t0), w.way(t0)
        skin(k, "Accent", [around(t0 - 0.004, 0.66), around(t0 + n * 0.06, 0.72), around(t0 + n * 0.06, 0.5)])
        husk(k, "Accent", c + d * 0.1, c - d * 0.3, [(0, 1.0), (0.5, 0.95), (1, 0.6)], 8, False, True)
        with tint(RED):
            husk(k, "Glow", c - d * 0.2, c - d * 0.5, [(0, 0.5), (0.6, 0.45), (1, 0.2)], 6, False, True)
        for j in range(8):
            a = TAU * j / 8
            slab_(m, "Accent", face(c - d * 0.02, SIDE, d.cross(SIDE), -d) @ Matrix.Rotation(a, 4, "Z"), [(0.95, -0.07), (1.25, 0), (0.95, 0.07)], 0, 0.12)
    # the hour, on the front facet
    mid = t0 + n * 0.45
    c, u, (x, y) = w.at(mid), w.up(mid), w.size(mid)
    ring0, ring1 = around(t0 + n * 0.1, 0.72), around(t0 + n * 0.8, 1.08, tip)
    a, b, c_, d = ring0[0], ring0[-1], ring1[0], ring1[-1]  # the two corners on both sides of the front
    p, out = (a + b + c_ + d) / 4, (c_ + d - a - b).cross(a - b).normalized()
    out = out if out.dot(u) > 0 else -out
    f = face(p, (a - b) if (a - b).y > 0 else (b - a), -(c_ + d - a - b), out)
    flip = 1
    numeral(k, f, hour)
    for s in (-1, 1):  # a gold rib on each shoulder, a small window on each flank
        i0 = 1 if s > 0 else -2
        rib = [ring0[i0].lerp(ring1[i0], q) for q in (0.12, 0.9)]
        o = (rib[0] - w.at(mid)).normalized()
        pipe(k, "Accent", [rib[0] + o * 0.02, rib[1] + o * 0.02], 0.13, 3, 1)
        i1 = 2 if s > 0 else -3
        e = [ring0[i0], ring0[i1], ring1[i1], ring1[i0]]
        p = sum(e, V()) / 4
        out = (e[3] - e[0]).cross(e[1] - e[0]).normalized()
        out = out if out.dot(p - w.at(mid)) > 0 else -out
        g = face(p, w.way(mid), w.way(mid).cross(out), out)
        if i < 4:
            pane(k, m, g, box(-0.55, -0.34, 0.55, 0.34), 0, stars=3, seed=70 + i * 2 + (s > 0), frame_=False)
            rimmed(k, g, box(-0.62, -0.41, 0.62, 0.41), 0)
        for q in (-0.85, 0.85) if i < 4 else ():
            nut(m, g, q, 0, 0, 0.13)
    for j in (3, 4):  # ribs on its back
        rib = [ring0[j].lerp(ring1[j], q) for q in (0.12, 0.9)]
        o = (rib[0] - w.at(mid)).normalized()
        pipe(k, "Accent", [rib[0] + o * 0.02, rib[1] + o * 0.02], 0.13, 3, 1)
    for j in range(sides):  # a fine line around each facet, and two slots under it
        e = [ring0[j], ring0[(j + 1) % sides], ring1[(j + 1) % sides], ring1[j]]
        p = sum(e, V()) / 4
        out = (e[3] - e[0]).cross(e[1] - e[0]).normalized()
        out = out if out.dot(p - w.at(mid)) > 0 else -out
        o = [p + (q - p) * 0.74 for q in e]
        d = [p + (q - p) * 0.69 for q in e]
        skin(m, "Copper", [[q - out * 0.05 for q in o], [q + out * 0.05 for q in o], [q + out * 0.05 for q in d], [q - out * 0.05 for q in d]])
        if j in (2, 3, 4, 5):
            g = face(p, w.way(mid), w.way(mid).cross(out), out)
            for x in (-0.5, 0.0, 0.5):
                slab_(m, "Detail" if x else "Accent", g, box(x - 0.09, -0.42, x + 0.09, 0.42), -0.05, 0.1)
    for j, p in enumerate(around(t0 + n * 0.875, 1.2, tip)):
        rivet_(m, p, p - w.at(t0 + n * 0.875), 0.12, "Detail")


def shin(k, m):
    husk(k, "Hardware", KNEE - SIDE * 1.95, KNEE + SIDE * 1.95, [(0, 1.75), (1, 1.75)], 12)
    with tint(RED):
        for s in (-1, 1):
            belt_(k, "Glow", KNEE, s * 0.8, s * 1.15, 2.0)
    belt_(k, "Primary", KNEE, -0.68, 0.68, 2.3, 0.7)
    belt_(k, "Accent", KNEE, -0.2, 0.2, 2.45, 0.9)
    for i in range(18):
        a = TAU * i / 18
        nut(m, face(pol(KNEE, 2.3, a, 0.44), SIDE, V((-math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, math.sin(a)))), 0, 0, 0, 0.13)
    for s in (-1, 1):
        clock(k, m, s)
    bone(k, m, sh(1.6), sh(20.8), 0.85, 0.9, 5)
    for i, hour in enumerate(HOURS):
        t0 = 0.01 + i * 0.163
        bell(k, m, BELLS, t0, t0 + 0.17, hour, i)
    for t, q in ((4.4, 0.13), (8.0, 0.3), (12.0, 0.5), (16.0, 0.7)):
        stay_(k, m, sh(t, 0.7), BELLS.at(q) - BELLS.up(q) * 0.6, 0.4)
    # the scythe in the bend
    blade(k, m, [P(7.6, 1.0), P(4.6, 1.7), P(1.8, 3.4), P(-0.7, 6.1)], lambda t: 0.06 + 1.0 * (1 - t) ** 0.6 * min(1, t * 6 + 0.5), CLIMB,
          lambda at: blend([BLOOD, RED, FLAME], (5.0 - at.x) / 6), "Secondary", 0.42)
    c = sh(13.4, -1.0)
    lathe(k, "Accent", c - SIDE * 0.8, c + SIDE * 0.8, [(0, 0.8), (1, 0.8)], 8)
    lathe(k, "Hardware", c - SIDE * 1.0, c + SIDE * 1.0, [(0, 0.42), (1, 0.42)], 8)
    a, b = sh(3.4, -2.6), sh(15.4, -2.1)
    for s in (-1, 1):
        ram_(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.5)
        cable(k, m, [sh(3.0, 0.9, s * 1.3), sh(7.0, 1.3, s * 1.2), sh(11.0, 1.0, s * 1.2), sh(15.0, 1.2, s * 1.2), sh(19.4, 0.7, s * 1.1)], 0.22)
    for p, q in ((sh(3.4, -0.6), a), (sh(15.4, -0.6), b)):
        stay_(k, m, p, q, 0.42)
        husk(k, "Detail", q - SIDE * 1.95, q + SIDE * 1.95, [(0, 0.27), (1, 0.27)], 6, True, True)


def foot(k, m):
    """The hand of a clock: a stem, a spade with a red heart, and one long point."""
    hinge(k, m, ANKLE, 1.8, 2.35)
    for s in (-1, 1):
        with tint(RED):
            husk(k, "Glow", ANKLE + SIDE * s * 2.5, ANKLE + SIDE * s * 2.9, [(0, 0.74), (1, 0.6)], 8, False, True)
    down = (TIP - ANKLE).normalized()
    front = V((-down.z, 0, down.x))
    long = (TIP - ANKLE).length
    at = lambda t, x=0.0, y=0.0: ANKLE + down * t * long + front * x + SIDE * y
    # the core: thick where the spade is, so the foot is no flat plate
    rows = []
    for t, x, y in ((0.08, 0.9, 1.15), (0.2, 0.75, 1.0), (0.36, 1.35, 1.2), (0.55, 1.0, 1.0), (0.8, 0.5, 0.5), (1.0, 0.05, 0.05)):
        rows.append([at(t, x), at(t, x * 0.45, y), at(t, -x * 0.45, y), at(t, -x), at(t, -x * 0.45, -y), at(t, x * 0.45, -y)])
    solid(k, "Hardware", rows)
    spade = [(0.7, 0.4), (0.62, 2.2), (1.95, 4.1), (1.45, 6.4), (0.45, 9.6), (-0.45, 9.6), (-1.45, 6.4), (-1.95, 4.1), (-0.62, 2.2), (-0.7, 0.4)]
    for s in (-1, 1):
        f = flank(ANKLE + down * 0.9 + SIDE * s * 0.95, s, -down)
        half = [(x, -y) for x, y in spade]
        trimmed(k, f, half if sum(half[i][0] * half[(i + 1) % len(half)][1] - half[(i + 1) % len(half)][0] * half[i][1] for i in range(len(half))) > 0 else half[::-1], 0.5, 0.15)
        heart = [(0.0, -2.6), (-0.85, -4.0), (-0.6, -5.6), (0.0, -7.6), (0.6, -5.6), (0.85, -4.0)]
        pane(k, m, f, heart, 0.48, lambda q: blend([FLAME, RED, RED, BLOOD], (-q.z - 9.5) / 8), 5, 95 + s)
        for x, y in ((0.0, -1.0), (0.0, -1.7), (1.35, -4.3), (-1.35, -4.3)):
            nut(m, f, x, y, 0.5, 0.15)
        inlay(m, f, [(1.1, -5.0), (0.95, -6.4), (0.35, -8.6)], 0.5)
        inlay(m, f, [(-1.1, -5.0), (-0.95, -6.4), (-0.35, -8.6)], 0.5)
    # the scrolls of the hand, in front and behind, and the red ribs of the spade
    for d, reach in ((1, 1.0), (-1, 1.0)):
        horn(k, "Accent", [at(0.4, d * 1.9), at(0.3, d * 2.35), at(0.2, d * 2.15), at(0.1, d * 2.7)], (0.45, 0.42, 0.32, 0.04), 5, 2)
        solid(k, "Secondary", [[at(t, d * x), at(t + 0.0, d * x * 0.5, w), at(t, d * x * 0.5, -w)] for t, x, w in ((0.3, 1.5, 0.4), (0.37, 2.35, 0.62), (0.55, 1.75, 0.5), (0.78, 0.75, 0.2))])
    for t, r in ((0.075, 1.5), (0.24, 1.35)):
        clamp_(k, "Accent", at(t), down, 0.3, r, 8, True)


def build():
    return make("ForbiddenArchSpiderLeg2", PAINTS, thigh, shin, foot, embers, HEAT, BLOOD)
