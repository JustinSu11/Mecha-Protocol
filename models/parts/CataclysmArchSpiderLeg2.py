"""Wildfire: an arched spider leg wrapped in tongues of crimson and smoke black that lick upward off a pink fire.

References from the sheet: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); and the spider legs
Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20). The frame of the leg comes from the first Cataclysm arched leg."""

from kit.remake import *  # noqa: F403
from parts.CataclysmArchSpiderLeg import (
    ANKLE, FALL, KNEE, MESHES, SIDE, P, Way, beam, bolt, core, foot_frame, lathe, make, rivet_,
    sh, shin_frame, skin, th, thigh_frame,
)  # fmt: skip

__all__ = ["MESHES", "GRADE", "PLAIN", "PAINTS", "GLOW", "build"]

GRADE = "Cataclysm"
PLAIN = 10400
PAINTS = dict(
    Primary="#c4142f",  # crimson
    Secondary="#332c36",  # smoke black
    Accent="#ff7b39",  # ember
    Gold="#ff7b39",
    Hardware="#121216",
    Detail="#9c969e",
    Glow="#ff4f9e",
)
GLOW = "#ff4f9e"
V = Vector


def flame(k, ch, w, grid, thick):
    """A thick tongue on a mass whose last row is one point, so that it never ends in a cut."""
    bm = k.mesh[ch]
    top, bot = [], []
    for row_ in grid[:-1]:
        pts = [w.surf(t, s, lift) for t, s, lift in row_]
        top.append([bm.verts.new(p + out * thick) for p, out in pts])
        bot.append([bm.verts.new(p) for p, out in pts])
    t, s, lift = grid[-1][1]
    p, out = w.surf(t, s, lift)
    tip = bm.verts.new(p + out * thick * 0.5)
    for i in range(len(top) - 1):
        for j in range(2):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
        bm.faces.new((bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0]))
        bm.faces.new((bot[i + 1][2], bot[i][2], top[i][2], top[i + 1][2]))
    for j in range(2):
        bm.faces.new((bot[0][j + 1], bot[0][j], top[0][j], top[0][j + 1]))
        bm.faces.new((top[-1][j], tip, top[-1][j + 1]))
        bm.faces.new((bot[-1][j + 1], tip, bot[-1][j]))
    bm.faces.new((bot[-1][0], tip, top[-1][0]))
    bm.faces.new((top[-1][2], tip, bot[-1][2]))


def tongue(k, m, w, t0, t1, s, half, ch="Primary", lift=0.25, rise=1.2, sway=1, ridge=True):
    """A flame-shaped scale: broad at its root, waving, and curling off the leg to a point. It runs from t0 to t1."""
    steps = ((0.0, 0.62, 0, 0.0), (0.3, 1.0, 9, 0.12), (0.66, 0.6, -7, 0.4), (1.0, 0.03, 13, 1.0))
    grid = []
    for f, wide, off, up in steps:
        t = t0 + (t1 - t0) * f
        c = s + off * sway
        grid.append([(t, c - half * wide, lift + rise * up), (t + (t1 - t0) * 0.07 * (f < 1), c, lift + rise * up + 0.16 * wide), (t, c + half * wide, lift + rise * up)])
    flame(k, ch, w, grid, 0.45)
    if ridge:  # a raised vein down the middle, close up
        pts = [w.surf(min(max(g[1][0], 0), 1), g[1][1], g[1][2] + 0.5)[0] for g in grid]
        pipe(k, "Secondary" if ch == "Primary" else "Primary", pts[:-1], lambda u: 0.34 * (1 - u * 0.9), 4, 1)
        for f in (1, 2):
            for j in (0 if f == 1 else 2,):
                t, a, lf = grid[f][j]
                p, out = w.surf(t, a + (8 if j == 0 else -8), lf + 0.45)
                rivet_(m, p, out, 0.2)
        for f in (0.3, 0.55):  # sparks of hot metal on each half
            for q in (-0.45, 0.45):
                p, out = w.surf(t0 + (t1 - t0) * f, s + half * q * (1.1 - f), lift + rise * f * 0.45 + 0.55)
                lathe(m, "Accent", p - out * 0.2, p + out * 0.22, [(0, 0.2), (0.6, 0.18), (1, 0.05)], 7)


def fire(k, m, w, up=1, reach=0.0):
    """A mass as a bonfire: a black heart, pink flame in it, and two rows of tongues that lick the same way."""
    a, b = (0.0, 1.0) if up > 0 else (1.0, 0.0)
    core(k, "Secondary", w, 0.02, 0.97, 0.72, 4, 9)
    core(k, "Glow", w, 0.1, 0.9, 0.9, 3, 8)

    def at(f):
        return a + (b - a) * f

    for i, s in enumerate((0, 72, 144, -144, -72)):
        dark = i % 2 == 1
        tongue(k, m, w, at(0.12), at(0.66), s, 37, "Secondary" if dark else "Primary", 0.3, 0.9, 1 if i % 2 else -1)
        tongue(k, m, w, at(0.45), at(1.0 - 0.025 * i + reach), s + 32, 30, "Primary" if i % 3 else "Secondary", 0.55, 1.3, -1 if i % 2 else 1)
        # a small ember tongue between the two
        if i in (1, 4):
            tongue(k, m, w, at(0.34), at(0.68), s + 36, 11, "Accent", 0.5, 0.7, 1 if i % 2 else -1, False)
    # A black fire band with bolts holds the roots.
    for f in (0.13,):
        t = at(f)
        d = w.way(t) * up
        ends = [[(t + o, s, 0.95) for s in range(-180, 181, 30)] for o in (-0.045, 0.045)]
        skin(k, "Secondary", w, ends, 0.5, False, 0.0, 0.3)
        for s in range(-135, 180, 90):
            p, out = w.surf(t, s, 1.45)
            bolt(k, p, out, 0.26)
        for s in range(-180, 180, 30):
            for o in (-0.028, 0.028):
                p, out = w.surf(t + o, s, 1.45)
                rivet_(m, p, out, 0.13)


def burner(k, m, c, d, size):
    """A gas ring on the light: a black sleeve with six brass nozzles that each spit a small pink flame."""
    u = V((-d.z, 0, d.x)).normalized()
    lathe(k, "Secondary", c - d * 0.75, c + d * 0.6, [(0, 1.3 * size), (0.2, 1.7 * size), (0.8, 1.7 * size), (1, 1.35 * size)], 8)
    lathe(k, "Primary", c - d * 0.4, c - d * 0.05, [(0, 1.88 * size), (1, 1.88 * size)], 8)
    for i in range(4):
        a = TAU * i / 4 + 0.6
        o = u * math.cos(a) + SIDE * math.sin(a)
        root = c + o * 1.75 * size
        lathe(k, "Accent", root - o * 0.3 + d * 0.1, root + o * 0.25 + d * 0.5, [(0, 0.36), (1, 0.3)], 5)
        pipe(k, "Glow" if i % 2 else "Primary", [root + o * 0.2 + d * 0.4, root + o * 0.6 + d * 1.1, root + o * 0.35 + d * 1.9], lambda t: max(0.05, 0.36 * (1 - t)), 4, 1)
        rivet_(m, root + o * 0.05 - d * 0.55, o, 0.18)
        lathe(m, "Detail", root + o * 0.1 + d * 0.25, root + o * 0.45 + d * 0.66, [(0, 0.4), (1, 0.38)], 12)


def bottle(k, m, a, b, r):
    """A fuel bottle strapped to the bone, with a valve."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    lathe(k, "Primary", a, b, [(0, r * 0.45), (0.1, r), (0.86, r), (1, r * 0.4)], 8)
    for f in (0.24, 0.72):
        c = a.lerp(b, f)
        lathe(k, "Hardware", c - d * 0.25, c + d * 0.25, [(0, r * 1.2), (1, r * 1.2)], 8)
        beam(k, m, c, c - SIDE * (1 if c.y > 0 else -1) * 1.6, 0.3, 0.3)
    lathe(k, "Accent", b - d * 0.1, b + d * 0.7, [(0, r * 0.4), (1, r * 0.4)], 6)
    lathe(k, "Detail", b + d * 0.6, b + d * 0.95, [(0, r * 0.7), (1, r * 0.6)], 6)
    for i in range(10):
        c = a.lerp(b, 0.32 + i * 0.035)
        lathe(m, "Detail", c - d * 0.05, c + d * 0.05, [(0, r * 1.02), (0.5, r * 1.1), (1, r * 1.02)], 16)


def embers(k, m, spots):
    """Loose flakes of fire that rise around the leg."""
    for i, (x, y, z, size) in enumerate(spots):
        at = P(x, z, y)
        lean = V((0.35 if i % 2 else -0.35, 0.1, 1)).normalized()
        u = lean.orthogonal().normalized()
        v = lean.cross(u)
        rings = [[tuple(at + lean * h + (u * a + v * b) * r + u * bend) for a, b in ((1, 0), (0, 0.6), (-1, 0), (0, -0.6))] for h, r, bend in ((-size, size * 0.15, 0), (-size * 0.4, size * 0.8, 0), (size * 0.5, size * 0.45, size * 0.25), (size * 1.7, 0.05, -size * 0.2))]
        k.loft("Primary" if i % 3 else "Accent", FLAT, rings)
        for n in range(3):
            c = at + u * math.cos(n * 2.1 + i) * size * 1.3 + v * math.sin(n * 2.1 + i) * size * 1.3 - lean * (n - 1) * size
            lathe(m, "Accent", c - lean * 0.22, c + lean * 0.3, [(0, 0.06), (0.4, 0.2), (1, 0.03)], 7)


# This leg's outline of today: a mane of flames on the arch, and a great crescent that bows out from over the knee to the ankle.
MANE = Way([P(-12.0, 3.4), P(-8.8, 7.2), P(-5.2, 10.6), P(-2.2, 14.2)], [(1.8, 1.1), (3.0, 2.1), (2.8, 2.0), (1.5, 0.9)], (-1, 0, 1))
CRESCENT = Way([P(3.2, 15.8), P(8.0, 13.3), P(11.4, 8.2), P(12.7, 2.0), P(12.4, -3.0), P(11.6, -6.6)], [(0.25, 0.2), (1.5, 0.9), (2.4, 1.2), (2.5, 1.2), (2.1, 1.05), (1.4, 0.8)], (1, 0, 0.3))
LICK = Way([P(9.9, -4.8), P(9.0, 0.0), P(6.6, 4.6), P(2.6, 9.2)], [(0.8, 0.6), (1.3, 1.0), (1.0, 0.8), (0.2, 0.15)], (1, 0, 0.5))


def blade(k, m, pts, halves, y, thick, ch):
    """A wavy flame cut from a thick plate, standing in the leg's side view. `halves` is half its height along the path."""
    path = curve([P(x, z, y) for x, z in pts], 3)
    rings = []
    for i, c in enumerate(path):
        f = i / (len(path) - 1) * (len(halves) - 1)
        j = min(int(f), len(halves) - 2)
        h = halves[j] + (halves[j + 1] - halves[j]) * (f - j)
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = V((-d.z, 0, d.x))
        rings.append([tuple(c + n * h * u + SIDE * thick * min(1, h / 0.8) * v) for u, v in ((-1, 0), (-0.45, 1), (0.45, 1), (1, 0), (0.45, -1), (-0.45, -1))])
    k.loft(ch, FLAT, rings)
    for s in (-1, 1):
        pipe(m, "Accent", [c + SIDE * s * (thick + 0.02) for c in path[1:-2]], 0.14, 5, 2)
        for i in range(2, len(path) - 3, 2):
            rivet_(m, path[i] + SIDE * s * thick + V((0, 0, 0.35)), SIDE * s, 0.17)


def thigh(k, m):
    thigh_frame(k, m, "Primary", "Accent", burner, False)
    fire(k, m, MANE)
    for t, bone in ((0.2, th(5.0)), (0.5, th(10.4)), (0.8, th(15.8))):
        p, _ = MANE.surf(t, 180, -0.3)
        beam(k, m, bone, p, 0.75, 0.6)
    # The two long flames of the arch, a black one behind a crimson one.
    blade(k, m, [(-12.0, 3.0), (-11.0, 7.4), (-6.0, 9.8), (-3.4, 14.0), (-0.2, 17.6)], (0.5, 1.15, 0.9, 0.9, 0.04), 0.9, 0.5, "Secondary")
    blade(k, m, [(-9.4, 6.0), (-7.8, 10.2), (-4.0, 11.8), (-2.6, 15.6), (-1.2, 17.8)], (0.4, 1.1, 0.95, 0.7, 0.04), -1.0, 0.55, "Primary")
    for s in (-1, 1):
        bottle(k, m, th(9.6, 0.2, s * 2.3), th(14.6, 0.2, s * 2.3), 0.85)
    embers(k, m, [(-12.6, 3.8, 8.4, 0.75), (-9.6, -4.0, 11.6, 0.8), (-4.0, 4.4, 6.4, 0.6), (-5.4, -4.6, 15.6, 0.7), (1.4, 3.2, 17.4, 0.6), (-8.0, 0.8, 13.6, 0.65)])


def shin(k, m):
    shin_frame(k, m, "Primary", "Accent", burner, False)
    fire(k, m, CRESCENT, -1)  # the flames climb from the ankle to the point over the knee
    for t, s_t in ((0.36, 5.2), (0.62, 11.0), (0.9, 17.8)):
        p, _ = CRESCENT.surf(t, 180, -0.3)
        beam(k, m, sh(s_t), p, 0.6, 0.55)
        c = sh(s_t).lerp(p, 0.55)
        d = (p - sh(s_t)).normalized()
        lathe(k, "Accent", c - d * 0.35, c + d * 0.35, [(0, 1.0), (1, 1.0)], 6)
    # The inner lick of flame, from the foot of the shin up toward the knee.
    core(k, "Secondary", LICK, 0.0, 0.9, 0.8, 3, 7)
    for s in (0, 110, -110):
        tongue(k, m, LICK, 0.02, 1.0, s, 52, "Accent" if s else "Primary", 0.15, 0.3, 1 if s > 0 else -1, s == 0)
    for t, s_t in ((0.08, 17.6), (0.55, 9.6)):
        beam(k, m, sh(s_t), LICK.at(t), 0.5, 0.5)
    for s in (-1, 1):
        bottle(m, m, sh(11.4, 0.2, s * 2.2), sh(6.4, 0.2, s * 2.2), 0.8)
        # The knee is a fire pot: a pink eye in a crown of flames on both faces.
        face_ = KNEE + SIDE * s * 3.3
        for i in range(6):
            a = TAU * i / 6 + 0.3
            o = V((math.cos(a), 0, math.sin(a)))
            turn = V((-o.z, 0, o.x))
            pipe(k, "Primary" if i % 2 else "Accent", [face_ + o * 1.9, face_ + o * 3.1 + turn * 0.4 + SIDE * s * 0.2, face_ + o * 3.3 + turn * 1.6 + SIDE * s * 0.2], lambda u: max(0.05, 0.55 * (1 - u)), 4, 2)
    embers(k, m, [(7.0, 4.4, 9.0, 0.65), (12.0, -3.8, 12.6, 0.7), (7.4, 4.8, -1.2, 0.6), (13.6, 3.4, 9.4, 0.55)])


def foot(k, m):
    foot_frame(k, m, "Primary", "Accent")
    guard = Way([P(12.2, -8.0), P(13.0, -11.6), P(13.5, -15.2)], [(1.6, 0.8), (1.6, 0.85), (1.1, 0.65), (0.3, 0.25)], (1, 0, 0.2))
    core(k, "Secondary", guard, 0.02, 0.95, 0.85, 3, 8)
    core(k, "Glow", guard, 0.2, 0.8, 0.98, 2, 10)
    for i, s in enumerate((0, 90, -90, 180)):
        tongue(k, m, guard, 1.0, 0.02 - (0.1 if i == 0 else 0), s, 40, "Secondary" if i == 3 else "Primary", 0.2, 0.8, 1 if i % 2 else -1)
    for s in (-1, 1):
        tongue(k, m, guard, 0.85, 0.3, s * 48, 14, "Accent", 0.45, 0.6, s, False)
        pipe(k, "Primary", [ANKLE + V((0.4, s * 2.0, -1.0)), ANKLE + V((-1.0, s * 2.7, -0.2)), ANKLE + V((-1.0, s * 2.9, 1.8))], lambda u: max(0.05, 0.6 * (1 - u)), 5, 2)


def build():
    return make("CataclysmArchSpiderLeg2", PAINTS, thigh, shin, foot)
