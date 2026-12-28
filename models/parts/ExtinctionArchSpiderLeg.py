"""Grave Strider: an arched spider leg whose charcoal and bone armor floats off a ghostly green core, with grave thorns.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The other two Extinction arched legs use the small pieces of this one: the hot core, the floating shells and their tethers."""

from parts.WarlordArchSpiderLeg import *  # noqa: F403

GRADE = "Extinction"
PLAIN = 10480
PAINTS = dict(
    Primary="#57514d",  # charcoal
    Secondary="#d2bd96",  # old bone
    Accent="#a5743c",  # worn bronze
    Hardware="#17181c",
    Detail="#767d86",
    Glow="#32d264",
)
GLOW = "#32d264"
MESHES = meshes()


def ghost(point):
    """The core's light: deep and pale patches, so that it reads as something that burns."""
    q = V(point)
    return GHOST, 0.5 + 0.55 * noise.noise(q * 0.55) + 0.35 * noise.noise(q * 1.3 + V((3.1, 1.7, 5.2)))


GHOST = [(0.0, 0.1, 0.03), (0.01, 0.3, 0.08), (0.04, 0.62, 0.18), (0.2, 0.92, 0.35), (0.6, 1.0, 0.7)]
SHADES = {f"Glow.{cap}": lit(GLOW, ghost) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- the small pieces of the three Extinction legs


def core(q, pts, radii, seed, sides=6, cage=True):
    """The hot core: a faceted body of light along a path, bound by thin dark roots."""
    path = curve([V(p) for p in pts], 2)
    rnd = random.Random(seed)
    n = len(path) - 1
    rings, sizes = [], []
    for i, c in enumerate(path):
        x = i / n * (len(radii) - 1)
        j = min(int(x), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (x - j)
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        u = d.cross(SIDE).normalized()
        v = d.cross(u)
        rings.append([c + (u * math.cos(TAU * (k + 0.5 * (i % 2)) / sides) + v * math.sin(TAU * (k + 0.5 * (i % 2)) / sides)) * r * rnd.uniform(0.84, 1.16) for k in range(sides)])
        sizes.append((c, u, v, r))
    fine = []
    for a, b in zip(rings, rings[1:]):
        for h in range(2):
            fine.append([a[j // 2].lerp(b[j // 2], h / 2) if j % 2 == 0 else (a[j // 2] + a[(j // 2 + 1) % sides]).lerp(b[j // 2] + b[(j // 2 + 1) % sides], h / 2) / 2 for j in range(sides * 2)])
    fine.append([rings[-1][j // 2] if j % 2 == 0 else (rings[-1][j // 2] + rings[-1][(j // 2 + 1) % sides]) / 2 for j in range(sides * 2)])
    solid(q, "Glow", fine)
    if cage:
        for turn in (0.6, 3.7):
            pipe(q, "Hardware", [c + (u * math.cos(turn + i * 0.75) + v * math.sin(turn + i * 0.75)) * r * 1.08 for i, (c, u, v, r) in enumerate(sizes)], 0.2, 3, 1)


ARC = ((-1.0, 0.25), (-0.72, 0.74), (0.0, 1.0), (0.72, 0.74), (1.0, 0.25))


def cap(q, ch, w, t0, t1, thick=0.85, grow=1.0, rise=0.35):
    """A thick curved shell that floats over the core. Its far end stands a little higher, over the next one."""
    rings = []
    for f, k, lift in ((0.0, 0.7, -0.1), (0.1, 0.95, 0.0), (0.55, 1.04, rise * 0.4), (0.9, 1.08, rise), (1.0, 0.86, rise * 0.8)):
        t = t0 + (t1 - t0) * f
        c, n = w.at(t), w.up(t)
        a, b = w.size(t)
        a, b = a * k * grow, b * grow
        outer = [c + SIDE * u * a + n * (v * b + lift) for u, v in ARC]
        inner = [c + SIDE * u * a * 0.82 + n * (v * b + lift - thick * (0.7 if abs(u) == 1 else 1.0)) for u, v in reversed(ARC)]
        rings.append(outer + inner)
    solid(q, ch, rings)


def top(w, t, u=0.0, deep=0.0, grow=1.0):
    """A spot on a cap and the way out of it."""
    c, n = w.at(t), w.up(t)
    a, b = w.size(t)
    v = 1.0 - 0.26 * abs(u) / 0.72
    return c + SIDE * u * a * grow + n * (v * b * grow + deep), (n + SIDE * u * 0.6).normalized()


def tether(q, a, b, r=0.34):
    """What holds a floating plate: a thin post out of the core with a collar at both ends."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    rod(q, "Detail", a, b, r, 5)
    for c in (a.lerp(b, 0.12), b - d * 0.35):
        lathe(q, "Accent", c - d * 0.22, c + d * 0.22, [(0, r * 1.9), (1, r * 1.9)], 6)


def cheek(q, ch, f, outline, thick=0.6, bevel=0.14):
    """A floating side plate with a back, f looks outwards."""
    bm = q.mesh[ch]
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)
    layers = [[bm.verts.new(f @ V((cx + (x - cx) * k, cy + (y - cy) * k, z))) for x, y in outline] for z, k in ((0.0, 0.92), (thick - bevel, 1.0), (thick, 0.84))]
    n = len(outline)
    for a, b in zip(layers, layers[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(layers[0][::-1])
    bm.faces.new(layers[-1])


def seam(q, f, pts, r=0.17, ch="Glow"):
    pipe(q, ch, [f @ V((x, y, z)) for x, y, z in pts], r, 3, 1)


def socket(q, at, way, r, ch="Accent"):
    way = V(way).normalized()
    lathe(q, ch, V(at) - way * 0.5, V(at) + way * 0.55, [(0, r * 1.05), (0.7, r * 1.12), (1, r * 0.92)], 8)


# ---------------------------------------------------------------- Grave Strider

ARCH = Way([th(2.9, 0.6), th(8.0, 2.2), th(15.0, 2.2), th(21.6, 0.6)], [(2.2, 1.45), (3.0, 2.35), (3.0, 2.35), (1.8, 1.7)], CROWN)
BLADE = Way([P(3.9, 12.2), P(8.0, 5.6), P(10.9, -1.0), P(12.1, -7.6)], [(1.8, 1.3), (2.6, 1.9), (2.5, 1.8), (1.3, 1.1)], FRONT)


def thigh(k, m):
    mount(k, m, "Secondary")
    beam(k, m, th(2.0), th(19.7), 0.9, 1.0)
    core(k, [th(3.0, 1.1), th(8.0, 1.9), th(14.0, 2.0), th(18.6, 1.0)], (1.1, 1.75, 1.65, 0.9), 11)
    for i, (t0, t1) in enumerate(((0.02, 0.23), (0.27, 0.49), (0.53, 0.75), (0.79, 0.99))):
        ch = "Secondary" if i % 2 else "Primary"
        other = "Primary" if i % 2 else "Secondary"
        cap(k, ch, ARCH, t0, t1, 0.9, 1.0, 0.45)
        span = t1 - t0
        # a second layer along the ridge, and a bronze edge at the far end
        horn(k, other, [top(ARCH, t0 + span * f, 0, h)[0] for f, h in ((0.12, 0.1), (0.5, 0.6), (0.82, 0.75))], (0.35, 0.75, 0.2), 4, 1)
        pipe(k, "Accent", [ARCH.at(t0 + span * 0.92) + SIDE * u * ARCH.size(t0 + span * 0.92)[0] * 1.09 + ARCH.up(t0 + span * 0.92) * (v * ARCH.size(t0 + span * 0.92)[1] + 0.45) for u, v in ARC], 0.24, 3, 1)
        for u in (-0.55, 0.55):
            p, n = top(ARCH, t0 + span * 0.4, u, 0.08)
            bolt(k, p, n, 0.4)
            for f in (0.18, 0.66):
                p, n = top(ARCH, t0 + span * f, u * 1.4, 0.12)
                rivet_(m, p, n, 0.24)
        for s in (-1, 1):
            p, n = top(ARCH, t0 + span * 0.2, s * 0.35, 0.05)
            seam(m, Matrix.Identity(4), [p, p + ARCH.way(t0) * 0.9 + SIDE * s * 0.5 + n * 0.1, p + ARCH.way(t0) * 1.9 + SIDE * s * 0.2 + n * 0.25], 0.12, "Hardware")
            tether(k, th(2.0 + 19 * (t0 + span * 0.5), 0.3, s * 0.6), top(ARCH, t0 + span * 0.5, s * 0.62, -0.8)[0])
        # floating cheek plates on both flanks, bone where the cap is charcoal
        t = t0 + span * 0.55
        c, n, d = ARCH.at(t), ARCH.up(t), ARCH.way(t)
        for s in (-1, 1):
            f = face(c + SIDE * s * 2.55 - n * 0.55, d, n, SIDE * s)
            lean = 1 if f.to_3x3().col[0].dot(d) > 0 else -1
            pts = [(x * lean, y) for x, y in ((-2.0, 0.5), (-1.0, -1.25), (0.7, -1.0), (2.2, -1.7), (1.7, 0.6), (0.3, 1.15))]
            cheek(k, other, f, pts if lean > 0 else pts[::-1], 0.65)
            seam(k, f, [(-1.3 * lean, 0.1, 0.66), (-0.2 * lean, -0.3, 0.7), (0.4 * lean, 0.3, 0.7), (1.4 * lean, -0.2, 0.66)], 0.15, "Hardware")
            for x, y in ((-1.1, 0.55), (1.1, -0.6)):
                bolt(k, f @ V((x * lean, y, 0.62)), SIDE * s, 0.28)
            tether(k, c - n * 0.6 + SIDE * s * 0.66, c - n * 0.6 + SIDE * s * 2.65, 0.3)
    # three grave thorns, each out of a socket on a cap, the longest over the knee
    for t, tip, r in ((0.2, th(7.0, 8.5), 0.85), (0.47, th(11.4, 9.8), 0.95), (0.74, th(16.4, 9.8), 1.05)):
        root, n = top(ARCH, t, 0, 0.2)
        socket(k, root, n, r * 1.25)
        mid = root.lerp(tip, 0.55) + CLIMB * 1.2
        pts = horn(k, "Secondary", [root, mid, tip], (r, r * 0.68, 0.05), 6, 3)
        band(k, pts, 0.34, r * 1.02, "Primary", 0.55, 6)
        for s in (-1, 1):
            horn(k, "Primary", [root + SIDE * s * 0.8 - CLIMB * 0.3, root.lerp(tip, 0.3) + SIDE * s * 1.15, root.lerp(tip, 0.5) + SIDE * s * 0.9 - CLIMB * 0.8], (0.4, 0.28, 0.04), 4, 1)
    horn(k, "Secondary", [ARCH.at(0.94) + ARCH.up(0.94) * 1.1, th(22.6, 1.9), th(23.6, -0.4)], (0.8, 0.5, 0.05), 5, 3)
    # rams and hoses on the inside of the bend
    a, b = th(3.6, -2.7), th(17.2, -3.6)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.3, b + SIDE * s * 1.3, 0.62)
        hose(k, m, [th(2.6, -0.8, s * 1.9), th(7.0, -1.2, s * 2.0), th(12.0, -0.7, s * 1.6), th(16.0, -1.2, s * 1.8), th(18.8, -0.4, s * 1.4)], 0.27, 3.0)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Detail", q_ - SIDE * 2.2, q_ + SIDE * 2.2, 0.34, 6)
    # hanging bone ribs round the belly
    for t in (6.4, 10.4, 14.4):
        for s in (-1, 1):
            horn(k, "Secondary", [th(t, -0.2, s * 0.9), th(t - 0.4, -1.3, s * 2.7), th(t - 1.4, -3.0, s * 2.5)], (0.45, 0.38, 0.05), 4, 2)
        lathe(k, "Accent", th(t, -0.4, -1.3), th(t, -0.4, 1.3), [(0, 0.45), (0.15, 0.6), (0.85, 0.6), (1, 0.45)], 6)


def knee_shield(k, m, main="Primary", inlay="Secondary"):
    """A floating shield over the top of the knee."""
    out = V((0.45, 0, 0.9)).normalized()
    for s in (-1, 1):
        tether(k, KNEE + SIDE * s * 1.5, KNEE + out * 3.3 + SIDE * s * 1.3, 0.32)
    w = Way([KNEE + V((-2.0, 0, 1.7)), KNEE + V((0.5, 0, 1.9)), KNEE + V((3.0, 0, 0.3))], [(1.8, 1.4), (2.8, 2.0), (1.7, 1.2)], out)
    cap(k, main, w, 0.0, 1.0, 0.8, 1.0, 0.2)
    horn(k, inlay, [top(w, t, 0, h)[0] for t, h in ((0.1, 0.1), (0.5, 0.55), (0.9, 0.3))], (0.4, 0.8, 0.15), 4, 2)
    for u in (-0.6, 0.6):
        for t in (0.25, 0.7):
            p, n = top(w, t, u, 0.1)
            bolt(k, p, n, 0.36)


def shin(k, m):
    drum(k, m, KNEE, 2.9, 3.1, "Secondary")
    knee_shield(k, m)
    beam(k, m, sh(1.0), sh(21.6), 0.8, 0.9)
    core(k, [sh(2.6, 1.0), sh(8.0, 1.7), sh(14.0, 1.6), sh(20.4, 0.7)], (1.0, 1.5, 1.4, 0.75), 23)
    cuts = ((0.04, 0.27), (0.31, 0.54), (0.58, 0.79), (0.83, 1.0))
    for i, (t0, t1) in enumerate(cuts):
        ch, other = ("Primary", "Secondary") if i % 2 else ("Secondary", "Primary")
        cap(k, ch, BLADE, t0, t1, 0.85, 1.0, 0.5)
        span = t1 - t0
        horn(k, other, [top(BLADE, t0 + span * f, 0, h)[0] for f, h in ((0.12, 0.1), (0.5, 0.55), (0.85, 0.7))], (0.3, 0.65, 0.18), 4, 1)
        e = t0 + span * 0.9
        pipe(k, "Accent", [BLADE.at(e) + SIDE * u * BLADE.size(e)[0] * 1.09 + BLADE.up(e) * (v * BLADE.size(e)[1] + 0.48) for u, v in ARC], 0.22, 3, 1)
        t = t0 + span * 0.5
        c, n, d = BLADE.at(t), BLADE.up(t), BLADE.way(t)
        for s in (-1, 1):
            p, o = top(BLADE, t0 + span * 0.35, s * 0.55, 0.08)
            bolt(k, p, o, 0.36)
            rivet_(m, *top(BLADE, t0 + span * 0.72, s * 0.75, 0.2), 0.22)
            f = face(c + SIDE * s * 2.05 - n * 1.15, d, n, SIDE * s)
            lean = 1 if f.to_3x3().col[0].dot(d) > 0 else -1
            pts = [(x * lean, y) for x, y in ((-1.7, 0.9), (-1.2, -0.7), (0.8, -0.8), (2.3, -1.3), (1.3, 0.8))]
            if i < 3:
                cheek(k, other, f, pts if lean > 0 else pts[::-1], 0.55)
                for x, y in ((-0.8, 0.2), (0.9, -0.3)):
                    bolt(k, f @ V((x * lean, y, 0.52)), SIDE * s, 0.26)
                tether(k, c - n * 1.2 + SIDE * s * 0.4, c - n * 1.2 + SIDE * s * 2.15, 0.28)
    for s_t, t in ((5.0, 0.16), (10.0, 0.42), (15.0, 0.68), (19.6, 0.9)):
        tether(k, sh(s_t), BLADE.at(t) + BLADE.up(t) * (BLADE.size(t)[1] - 0.6), 0.36)
    # the two grave barbs that point up
    for t, tip, r in ((0.26, P(10.2, 14.8), 1.1), (0.64, P(13.35, 6.6), 1.0)):
        root, n = top(BLADE, t, 0, 0.2)
        socket(k, root, n, r * 1.2)
        pts = horn(k, "Secondary", [root, root.lerp(tip, 0.45) + V((1.0, 0, -0.3)), tip], (r, r * 0.66, 0.05), 6, 3)
        band(k, pts, 0.36, r * 1.0, "Primary", 0.5, 6)
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.15, b + SIDE * s * 1.15, 0.52)
        hose(k, m, [sh(1.2, -0.6, s * 2.4), sh(6.0, -0.9, s * 1.8), sh(12.0, -0.4, s * 1.6), sh(18.0, -0.9, s * 1.4), sh(21.4, -0.2, s * 1.0)], 0.25, 3.0)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.45, 0.6)
        rod(k, "Detail", q_ - SIDE * 1.9, q_ + SIDE * 1.9, 0.3, 6)


def foot(k, m):
    drum(k, m, ANKLE, 1.95, 2.3, "Secondary")
    mid = ANKLE.lerp(TIP, 0.55) + V((0.1, 0, 0))
    pts = horn(k, "Hardware", [ANKLE, mid, TIP], (1.35, 1.1, 0.05), 6, 4)
    core(k, [ANKLE.lerp(TIP, 0.12) + V((0.9, 0, 0)), ANKLE.lerp(TIP, 0.38) + V((1.1, 0, 0)), ANKLE.lerp(TIP, 0.66) + V((0.55, 0, 0))], (0.7, 1.0, 0.45), 5, 6, False)
    guard = Way([ANKLE + V((1.2, 0, -0.9)), ANKLE.lerp(TIP, 0.45) + V((1.1, 0, 0)), ANKLE.lerp(TIP, 0.84) + V((0.35, 0, 0))], [(1.4, 1.1), (1.4, 1.15), (0.2, 0.25)], (1, 0, 0.2))
    cap(k, "Secondary", guard, 0.0, 0.46, 0.65, 1.0, 0.25)
    cap(k, "Primary", guard, 0.52, 1.0, 0.55, 1.0, 0.1)
    for t in (0.24, 0.68):
        p, n = top(guard, t, 0, 0.12)
        bolt(k, p, n, 0.4)
    for t, r in ((0.22, 1.55), (0.64, 1.05)):
        band(k, pts, t, r, "Accent", 0.65, 8)
    for s in (-1, 1):
        f = face(ANKLE.lerp(TIP, 0.3) + SIDE * s * 1.65, (ANKLE - TIP).normalized(), (1, 0, 0.22), SIDE * s)
        lean = 1 if f.to_3x3().col[0].dot(ANKLE - TIP) > 0 else -1
        ol = [(x * lean, y) for x, y in ((2.6, 0.9), (2.0, -1.0), (-1.0, -0.9), (-5.2, -0.2), (-1.2, 0.8))]
        cheek(k, "Primary", f, ol if lean > 0 else ol[::-1], 0.55)
        for x in (1.4, -0.8):
            bolt(k, f @ V((x * lean, 0, 0.52)), SIDE * s, 0.3)
        tether(k, ANKLE.lerp(TIP, 0.27), ANKLE.lerp(TIP, 0.27) + SIDE * s * 1.75, 0.3)
        horn(k, "Secondary", [ANKLE + V((-1.1, s * 1.4, -0.6)), ANKLE + V((-2.3, s * 1.4, -2.0)), ANKLE + V((-2.1, s * 1.1, -4.0))], (0.55, 0.38, 0.04), 5, 2)


def build():
    b = make("ExtinctionArchSpiderLeg", PAINTS, thigh, shin, foot)
    b.shine = dict(Primary=(0.3, 0.55), Secondary=(0.0, 0.6), Accent=(0.85, 0.32), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    return b
