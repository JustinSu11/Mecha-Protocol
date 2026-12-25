"""Lion Rider: an arched spider leg with a roaring war lion on its knee, a mane of long tawny tufts swept back over the thigh
and green light under the fur plates.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20)."""

from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "Warlord"
PLAIN = 10400
PAINTS = dict(
    Primary="#b86f26",  # tawny
    Secondary="#3b2a20",  # dark mane
    Accent="#d8ac45",  # brass
    Gold="#d8ac45",
    Ivory="#eadfc0",
    Red="#3b2a20",
    Hardware="#141519",
    Detail="#777c86",
    Glow="#6cf03a",
)
GLOW = "#6cf03a"
MESHES = meshes()


def old(t, h, y=0.0):
    """A spot along the thigh: how far from the root of the arch and how far above it."""
    return V((-12.8 + 0.7246 * t - 0.689 * h, y, 0.689 * t + 0.7246 * h))


def lock(q, ch, root, mid, tip, wide, thick, out, side=None):
    """One pointed lock of fur: a flat keel that ends in a point."""
    root, mid, tip, out = V(root), V(mid), V(tip), V(out).normalized()
    d = (tip - root).normalized()
    side = V(side) if side else d.cross(out)
    side = side.normalized()
    up = side.cross(d).normalized()
    up = up if up.dot(out) > 0 else -up
    rings = []
    for c, w, th_ in ((root, wide * 0.75, thick * 0.8), (mid, wide, thick), (mid.lerp(tip, 0.6), wide * 0.55, thick * 0.6), (tip, 0.06, 0.05)):
        rings.append([c + side * w, c + up * th_, c - side * w, c - up * th_ * 0.6])
    solid(q, ch, rings)


PELT = Way([old(1.4, 0.7), old(9, 1.7), old(17, 1.9), old(22.4, 0.2)],
           [(1.4, 1.1), (2.2, 1.9), (2.1, 1.8), (1.3, 1.1)], CROWN)


def pelt(k, m, w, cuts, edge=True):
    """Fur plates along a path, each ending in three pointed locks over the next, with light under the gaps."""
    for i, (t0, t1) in enumerate(cuts):
        shell(k, "Primary", w, t0, t1, 1.0 + 0.03 * (i % 2), 0.0, 0.1, 2)
        d, n = w.way(t1), w.up(t1)
        a, b = w.size(t1)
        for u, long in ((-0.72, 2.0), (0.0, 2.8), (0.72, 2.0)):
            p, out = on(w, t1 - 0.02, u, 1.06)
            lock(k, "Secondary" if u == 0 else "Primary", p - d * 1.2, p + d * 0.2 + out * 0.45, p + d * long + out * 0.5, a * 0.34, 0.34, out)
        for u in (-0.95, -0.7, -0.35, 0.35, 0.7, 0.95):  # combed hair lines, close up
            pts = [on(w, t0 + (t1 - t0) * f, u, 1.04 + 0.08 * f)[0] for f in (0.12, 0.4, 0.66, 0.86)]
            pipe(m, "Secondary" if abs(u) < 0.5 else "Accent", pts, 0.12, 6, 2)
        for u in (-0.82, -0.3, 0.3, 0.82):
            p, n = on(w, t0 + (t1 - t0) * 0.2, u, 1.03)
            bolt(k, p, n, 0.28)
        belly_plate(k, w, t0, t1, 1.0 + 0.03 * (i % 2), "Secondary")


def thigh(k, m):
    mount(k, m)
    beam(k, m, th(2.0), th(19.7), 1.0, 1.08)
    shell(k, "Hardware", PELT, 0.03, 0.96, 0.72, -0.2, 0.0, 6)
    cuts = ((0.0, 0.2), (0.25, 0.46), (0.51, 0.72), (0.77, 0.97))
    pelt(k, m, PELT, cuts)
    for t in (0.228, 0.488, 0.748):
        slit(k, PELT, t, 0.015)
    # The mane: four pairs of long tufts that lie back over the hip, each from a brass clasp.
    for i in range(4):
        t = 8.0 + i * 4.2
        y = (1.6, 2.5, 3.4 - 0.2, 3.0)[i]
        for s in (-1, 1):
            # The last pair starts beside the knee: it rises over the drum before it spreads, so that the disc stays free.
            root, mid, tip = old(t, 1.4, s * 1.3), old(t - 2.6, 3.6 if i < 3 else 4.6, s * (y + 0.5 if i < 3 else 2.2)), old(t - 5.9 - i * 0.6, 5.4 + i * 0.5, s * y)
            lock(k, ("Secondary", "Accent", "Secondary", "Accent")[i], root, mid, tip, 0.65, 1.25, CROWN, (0, 1, 0))
            lock(k, "Primary", old(t - 1.2, 0.8, s * 2.0), old(t - 3.4, 2.0, s * (y + 1.0 if i < 3 else 2.1)), old(t - 6.0, 3.0 + i * 0.35, s * (y + 0.6 if i < 3 else 2.8)), 0.5, 0.8, CROWN)
            c = root.lerp(mid, 0.25)
            d = (mid - root).normalized()
            lathe(m, "Gold", c - d * 0.3, c + d * 0.3, [(0, 1.0), (1, 1.0)], 6)
            for off in (0.55, -0.45):
                pipe(m, "Gold" if off > 0 else "Primary", [root.lerp(mid, 0.4) + CROWN * off * 1.4, mid + CROWN * off * 1.3, mid.lerp(tip, 0.65) + CROWN * off * 0.6], 0.13, 6, 3)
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


def lion(k, m):
    """The living detail: a roaring lion's head on the knee, looking out."""
    out = V((0.92, 0, 0.39)).normalized()
    up = V((-out.z, 0, out.x))
    c = P(6.3, 11.8)

    def at(x, u, y):
        return c + (out * x + up * u + SIDE * y) * 1.3

    def ring_(x, w, low, high):
        mid = (low + high) / 2
        return [at(x, v, u * w) for u, v in ((-1, low + 0.6), (-1, high - 0.9), (-0.55, high), (0.55, high), (1, high - 0.9), (1, low + 0.6), (0.5, low), (-0.5, low))]

    solid(k, "Primary", [ring_(-2.4, 1.6, -1.2, 1.5), ring_(-0.8, 2.6, -1.0, 2.4), ring_(0.6, 2.5, -0.8, 2.3), ring_(1.4, 1.9, -0.6, 1.9)])
    # Nose bridge, muzzle and nose.
    solid(k, "Primary", [ring_(1.2, 0.7, 0.2, 1.3), ring_(2.9, 0.6, 0.0, 0.7)])
    for s in (-1, 1):  # the two pads of the muzzle
        pad = [[at(x, -0.35 + v * h, s * (0.72 + u * w)) for u, v in ((-1, -0.4), (-0.6, 0.8), (0.6, 0.8), (1, -0.4), (0, -1))] for x, w, h in ((1.0, 0.95, 0.85), (2.8, 0.85, 0.75), (3.2, 0.5, 0.45))]
        solid(k, "Ivory", pad)
        for i in range(3):
            rivet_(m, at(3.2, -0.3 - 0.22 * (i % 2), s * (0.45 + i * 0.25)), out, 0.11, "Hardware")
    solid(k, "Hardware", [[at(x, v, u) for u, v in ((-w, 0.55), (w, 0.55), (0, -0.1))] for x, w in ((2.6, 0.75), (3.5, 0.45))])
    # The open mouth: a light in the throat, a dropped jaw and four fangs.
    solid(k, "Glow", [[at(x, v, u) for u, v in ((-1.0, -0.9), (1.0, -0.9), (0.8, -2.0), (-0.8, -2.0))] for x in (-0.6, 0.3)])  # the throat
    solid(k, "Primary", [ring_(-1.2, 1.8, -3.0, -1.2), ring_(0.8, 1.5, -3.3, -2.0), ring_(2.0, 0.9, -3.0, -2.2), ring_(2.5, 0.4, -2.7, -2.3)])
    # The tongue lies on the jaw, and a cheek plate with a hinge holds the jaw to the head on each side.
    solid(k, "Glow", [[at(x, v + dv, u) for u, dv in ((-w, 0.0), (w, 0.0), (w * 0.6, 0.42), (-w * 0.6, 0.42))] for x, v, w in ((-0.2, -1.8, 1.0), (1.0, -2.2, 0.85), (2.2, -2.4, 0.4))])
    for s in (-1, 1):
        solid(k, "Primary", [[at(x, v, s * y) for x, v in ((-1.5, -0.5), (0.1, -0.5), (0.5, -1.5), (-0.1, -2.6), (-1.4, -2.3))] for y in (1.55, 2.12)])
        for u, r, ch in ((-0.9, 0.55, "Accent"), (-1.95, 0.42, "Accent")):
            lathe(k, ch, at(-0.55, u, s * 2.0), at(-0.55, u, s * 2.42), [(0, r * 1.3), (0.6, r * 1.2), (1, r * 0.8)], 8)
    lock(k, "Secondary", at(-0.6, -2.7, 0), at(0.6, -3.7, 0), at(0.9, -5.0, 0), 1.3, 0.55, out, (0, 1, 0))
    for s in (-1, 1):
        horn(k, "Ivory", [at(2.4, -0.8, s * 1.0), at(2.6, -1.5, s * 1.05), at(2.3, -2.2, s * 0.9)], (0.4, 0.28, 0.04), 5, 2)
        horn(k, "Ivory", [at(2.0, -2.4, s * 0.75), at(2.25, -1.8, s * 0.8), at(2.1, -1.2, s * 0.75)], (0.3, 0.2, 0.04), 4, 2)
        # Eyes under heavy brows: slanted lights in dark sockets, seen from the front and from the side.
        n = (out * 0.6 + SIDE * s * 0.8).normalized()
        e = at(1.15, 0.95, s * 1.85)
        f = face(e, n.cross(up), up, n)
        lean = 1 if f.to_3x3().col[0].dot(out) > 0 else -1
        for ch, g, lift in (("Hardware", 1.45, 0.25), ("Glow", 1.0, 0.5)):
            pts = [(-1.0 * g * lean, -0.3 * g), (0.0, -0.55 * g), (0.95 * g * lean, 0.45 * g), (-0.3 * g * lean, 0.5 * g)]
            plate(k, ch, f, pts if lean > 0 else pts[::-1], lift, 0.85)
        horn(k, "Secondary", [at(2.1, 1.15, s * 0.35), at(2.0, 1.85, s * 1.55), at(0.3, 2.15, s * 2.7)], (0.42, 0.55, 0.1), 4, 2)
        # Ears.
        lock(k, "Primary", at(-0.6, 1.9, s * 2.0), at(-0.5, 2.9, s * 2.4), at(-0.9, 4.0, s * 2.7), 0.8, 0.35, out)
        lock(k, "Accent", at(-0.25, 2.2, s * 2.1), at(-0.15, 2.9, s * 2.4), at(-0.55, 3.6, s * 2.6), 0.4, 0.2, out)
        for x, u in ((0.6, 0.2), (0.6, -0.5)):
            rivet_(m, at(x, u, s * 2.55), SIDE * s, 0.24)
    for i in range(3):  # a brass war plate on the brow
        rivet_(m, at(1.1 - i * 0.6, 2.5 + i * 0.05, 0), up, 0.3)
    solid(k, "Accent", [[at(x, h + d, y) for y, d in ((-w, -0.3), (0, 0.3), (w, -0.3), (0, -0.6))] for x, h, w in ((-1.4, 2.5, 0.35), (0.3, 2.45, 0.8), (1.5, 1.85, 0.25))])
    # The mane: two collars of pointed locks around the face, the back one longer and darker.
    for x, n, r0, r1, back, ch, turn in ((-0.5, 10, 2.0, 3.5, 1.2, "Primary", 0.0), (-1.6, 11, 1.8, 4.2, 2.0, "Secondary", 0.28)):
        for i in range(n):
            a = TAU * i / n + turn
            cu, sy = math.cos(a), math.sin(a)
            if cu < -0.75 or (cu > 0.3 and abs(sy) > 0.6):  # where the knee disc sits, the mane leaves it free
                continue
            long = r1 - (0.9 if cu < -0.2 else 0.0)
            root = at(x, cu * r0, sy * r0)
            mid = at(x - back * 0.4, cu * (r0 + long) / 2 * 1.04, sy * (r0 + long) / 2 * 1.04)
            tip = at(x - back, cu * long - 0.3, sy * long)
            lock(k, ch, root, mid, tip, 0.85, 0.42, out)
            pipe(m, "Accent", [root.lerp(mid, 0.4) + out * 0.42, mid + out * 0.45, mid.lerp(tip, 0.55) + out * 0.3], 0.12, 6, 2)
    beam(k, m, KNEE, c - out * 2.2, 1.1, 0.9)


def shin(k, m):
    drum(k, m, KNEE, 2.9, 3.2)
    lion(k, m)
    beam(k, m, sh(1.0), sh(21.6), 0.85, 0.95)
    # The foreleg: a dark liner with light in its gaps, and three fur plates that overlap toward the ankle.
    fur = Way([sh(8.0, 2.6), sh(11.5, 2.8), sh(16.0, 2.0), sh(21.2, 1.0)], [(1.8, 1.4), (2.6, 2.0), (2.4, 1.8), (1.2, 1.0)], FRONT)
    shell(k, "Hardware", fur, 0.02, 0.96, 0.72, -0.2, 0.0, 6)
    pelt(k, m, fur, ((0.0, 0.25), (0.31, 0.56), (0.62, 0.88)))
    for t in (0.28, 0.59):
        slit(k, fur, t, 0.018)
    for s_t, t in ((11.0, 0.14), (14.8, 0.48), (18.8, 0.8)):  # struts from the bone to the foreleg
        p, q_ = fur.at(t) - fur.up(t) * 0.8, sh(s_t)
        beam(k, m, q_, p, 0.5, 0.55)
        c = q_.lerp(p, 0.3)
        lathe(k, "Accent", c - SIDE * 1.15, c + SIDE * 1.15, [(0, 0.55), (0.2, 0.7), (0.8, 0.7), (1, 0.55)], 8)
    # The dewclaw: a great ivory spur that points back under the knee, from a brass socket.
    pts = horn(k, "Ivory", [sh(13.6, -0.2), sh(10.4, -3.0), sh(5.6, -5.4)], (1.15, 0.85, 0.05), 6, 5)
    band(k, pts, 0.2, 1.4, "Gold", 0.7)
    band(m, pts, 0.42, 1.05, "Secondary", 0.4, 16)
    # The rams and hoses on the inside of the bend.
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.55)
        hose(k, m, [sh(1.2, -0.6, s * 2.6), sh(6.0, -0.6, s * 2.2), sh(12.0, -0.2, s * 2.0), sh(18.0, -0.6, s * 1.7), sh(21.4, -0.2, s * 1.2)], 0.28)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Detail", q_ - SIDE * 2.0, q_ + SIDE * 2.0, 0.32, 8)


def foot(k, m):
    drum(k, m, ANKLE, 2.0, 2.4)
    mid = ANKLE.lerp(TIP, 0.55) + V((0.1, 0, 0))
    pts = horn(k, "Hardware", [ANKLE, mid, TIP], (1.65, 1.3, 0.06), 7, 5)
    for s in (-1, 1):  # a tawny blade on each flank, a tuft of fur over it and two ivory claws behind
        lock(k, "Primary", ANKLE + V((-0.2, s * 2.0, -0.6)), ANKLE.lerp(TIP, 0.35) + V((0.2, s * 1.9, 0)), ANKLE.lerp(TIP, 0.82) + V((0.1, s * 0.6, 0)), 1.25, 0.6, (0, s, 0), (1, 0, 0.2))
        for dx, long in ((-1.2, 0.5), (0.2, 0.62), (1.4, 0.45)):
            lock(k, "Secondary" if dx < 1 else "Primary", ANKLE + V((dx * 0.6, s * 2.5, 0.6)), ANKLE + V((dx, s * 2.9, -1.4)), ANKLE.lerp(TIP, long) + V((dx, s * 2.3, 0)), 0.55, 0.35, (0, s, 0))
        horn(k, "Ivory", [ANKLE + V((-1.4, s * 1.5, -0.4)), ANKLE + V((-2.5, s * 1.5, -1.8)), ANKLE + V((-2.2, s * 1.2, -3.9))], (0.6, 0.42, 0.04), 5, 3)
        pipe(m, "Accent", [ANKLE + V((0, s * 2.45, -1.4)), ANKLE.lerp(TIP, 0.35) + V((0.3, s * 2.5, 0)), ANKLE.lerp(TIP, 0.7) + V((0.2, s * 1.35, 0))], 0.16, 6, 4)
    guard = Way([ANKLE + V((1.3, 0, -1.0)), ANKLE.lerp(TIP, 0.45) + V((1.2, 0, 0)), ANKLE.lerp(TIP, 0.8) + V((0.45, 0, 0))],
                [(1.1, 0.8), (1.0, 0.8), (0.15, 0.2)], (1, 0, 0.2))
    shell(k, "Primary", guard, 0.0, 1.0, 1.0, 0.0, 0.0)
    for t in (0.3, 0.62):
        lip(k, guard, t, 1.12)
        studs(m, guard, t - 0.1, 1.05, 0.0, (-0.6, 0.6), 0.22)
    for t, r in ((0.2, 1.85), (0.66, 1.15)):
        band(k, pts, t, r, "Accent", 0.7, 8)
        band(m, pts, t + 0.07, r - 0.12, "Detail", 0.25, 16)


def build():
    return make("WarlordArchSpiderLeg2", PAINTS, thigh, shin, foot)
