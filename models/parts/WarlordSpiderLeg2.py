"""Blood Fang: a spider leg whose blade is one huge ivory fang held in a jaw of dried blood and black iron, under a crown of long spikes.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The small pieces come from WarlordSpiderLeg."""

from kit.remake import *  # noqa: F403
from parts.WarlordSpiderLeg import (HIP, KNEE, MESHES, RISE, SHIN, SIDE, WAY, V, belly, bolt, cheek, collar, cuff, drum, horn,
    keel, line, make, point, rim, saddle, shell_, shin_rams, sized, spike, spine, studs, thigh_frame, vents)

GRADE = "Warlord"
PAINTS = dict(
    Primary="#7c221e",  # dried blood
    Secondary="#37333b",  # black iron
    Gold="#c3c8d2",  # bright steel
    Ivory="#eaddbc",  # fang
    Hardware="#141416",
    Detail="#6f6664",
    Glow="#ff2226",
)
GLOW = "#ff2226"
PLAIN = 9000
SHINE = dict(Primary=(0.35, 0.42), Secondary=(0.7, 0.38), Gold=(0.95, 0.24), Ivory=(0.0, 0.38), Hardware=(0.55, 0.4), Detail=(0.85, 0.34))

BLADE = line([(-1.8, 12.6), (2.0, 11.2), (5.4, 6.8), (8.0, 1.8), (9.8, -3.0), (11.0, -7.0), (11.7, -10.0)], 8)
SIZES = [(2.3, 1.9), (4.1, 3.3), (4.3, 3.4), (3.7, 3.1), (3.0, 2.7), (2.3, 2.1), (1.8, 1.7)]
FANG = [(-1.0, -0.2), (-0.75, 0.7), (-0.2, 0.95), (0, 1.1), (0.2, 0.95), (0.75, 0.7), (1.0, -0.2), (0.55, -0.75), (-0.55, -0.75)]


def out_of(at, t):
    c, d = at(t)
    return c, d, d.cross(SIDE).normalized()


def fang_at(t, x, y, lift=0.0):
    """A point on the fang's skin: x and y in the cut, -1 to 1 across."""
    c, d, n = out_of(BLADE, t)
    a, b = sized(SIZES, t)
    return c + SIDE * x * a * 0.9 + n * (y * b * 0.95 + lift)


def tooth(q, root, way, long, r, bend=(0, 0, 0), ch="Ivory"):
    root, way = Vector(root), Vector(way).normalized()
    pipe(q, ch, [root - way * 0.3, root + way * long * 0.55, root + way * long + Vector(bend)], lambda u: (r, r * 0.66, 0.07)[round(u * 2)], 4, 1)


def jaw(q, t, at_t, grow, long, r, n_top=5):
    """A thick iron gum ring around the blade with a row of teeth that point down the fang."""
    c, d, n = out_of(BLADE, at_t)
    a, b = sized(SIZES, at_t)
    ring_ = [c + SIDE * x * a * grow + n * y * b * grow for x, y in FANG]
    pipe(q, "Secondary", ring_ + [ring_[0], ring_[1]], 0.75, 5, 1)
    pipe(q, "Primary", [p - d * 0.75 for p in ring_] + [ring_[0] - d * 0.75, ring_[1] - d * 0.75], 0.32, 4, 1)
    for i, (x, y) in enumerate(((-1.0, -0.2), (-0.8, 0.62), (0, 1.08), (0.8, 0.62), (1.0, -0.2), (0.0, -0.75))):
        p = c + SIDE * x * a * grow + n * y * b * grow
        tooth(q, p + d * 0.2, d + (SIDE * x + n * y) * 0.18, long * (1.25 if i in (1, 3) else 1.0), r)
        bolt(t, p + (SIDE * x + n * y).normalized() * 0.7, SIDE * x + n * y, 0.26)


def fang(q, t):
    """The great tooth: ivory, clamped in black iron, with dried blood run down its flanks."""
    rings = []
    for tt in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        rings.append([tuple(fang_at(tt, x, y)) for x, y in FANG])
    q.loft("Ivory", FLAT, rings)
    for s in (1, -1):
        # the blood: a broad run on each flank that breaks into two thin ones
        for y0, y1, t1, r in ((0.25, 0.05, 0.96, 0.42), (-0.25, -0.35, 0.82, 0.3), (0.6, 0.55, 0.75, 0.26)):
            pts = [fang_at(tt, s * (0.98 - 0.3 * max(y - 0.2, 0)), y + 0.12 * math.sin(tt * 23), 0) for tt, y in ((0.52, y0), (0.52 + (t1 - 0.52) * 0.5, (y0 + y1) / 2), (t1, y1))]
            pipe(q, "Primary", pts, lambda u: r * (1 - 0.6 * u), 4, 2)
    pipe(q, "Glow", [fang_at(tt, 0, 1.08, 0.02) for tt in (0.53, 0.66, 0.78, 0.9)], 0.24, 4, 1)
    pipe(q, "Gold", [fang_at(tt, 0, -0.78, 0) for tt in (0.52, 0.72, 0.96)], 0.28, 4, 1)
    for tt in (0.68, 0.84):  # iron clamps with a steel latch on each side
        ring_ = [fang_at(tt, x * 1.1, y * 1.1) for x, y in FANG]
        c, d, n = out_of(BLADE, tt)
        pipe(q, "Secondary", ring_ + ring_[:2], 0.48, 4, 1)
        a, b = sized(SIZES, tt)
        for s in (1, -1):
            f = face(c + SIDE * s * (a * 0.99 + 0.3), d, n, SIDE * s)
            q.slab("Gold", f, box(-0.55, -b * 0.42, 0.55, b * 0.42), 0.34, 0.1)
            for u in (-1, 1):
                bolt(t, f @ V(0, u * b * 0.26, 0.34), SIDE * s, 0.22, "Detail")
        for x, y in ((-0.8, 0.7), (0.8, 0.7)):
            p = fang_at(tt, x * 1.15, y * 1.15)
            spike(q, "Gold", p, SIDE * x + n * y - d * 0.3, 1.5, 0.42, 4, None)
    for i in range(10):  # serrations on the outer edge, close up only
        tt = 0.56 + i * 0.042
        c, d, n = out_of(BLADE, tt)
        tooth(t, fang_at(tt, 0.2, 0.95), n + d * 0.8, 0.8, 0.22)
        tooth(t, fang_at(tt, -0.2, 0.95), n + d * 0.8, 0.8, 0.22)


def crown(q, t):
    """Five long spikes over the knee, on a studded iron band."""
    base = V(1.2, 0, 11.0)
    for y, x, z, k in ((0, -5.4, 19.6, 1.0), (4.2, -4.6, 16.8, 0.85), (-4.2, -4.6, 16.8, 0.85), (2.0, 1.6, 19.2, 0.62), (-2.0, 1.6, 19.2, 0.62)):
        root = base + V(0, y * 0.45, 0)
        tip = V(x, y * 1.2, z)
        mid = root.lerp(tip, 0.55) + V(0.9, 0, 0.6)
        path = horn(q, "Secondary", [root, mid, tip], [1.45 * k, 0.95 * k, 0.07], 6, 3)
        for f, ch, w in ((0.24, "Primary", 0.85), (0.5, "Gold", 0.5)):
            i = int(f * (len(path) - 1))
            collar(q, ch, path[i], path[i + 1] - path[i - 1], sized([(1.45 * k,), (0.95 * k,), (0.07,)], f)[0] * 1.3, w, 7)
        tooth(q, path[-3], tip - path[-3], (tip - path[-3]).length, 0.34 * k, ch="Gold")
    c, d, n = out_of(BLADE, 0.09)
    a, b = sized(SIZES, 0.09)
    for i in range(7):
        w = -1.9 + 3.8 * i / 6
        tooth(q, c + SIDE * math.sin(w) * a * 1.02 + n * math.cos(w) * b * 1.02, SIDE * math.sin(w) + n * math.cos(w) - d * 0.8, 2.0, 0.45, ch="Gold")


def shin(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Primary")
    for s in (1, -1):  # a ring of small teeth round the knee's hub
        for i in range(6):
            a = TAU * i / 6 + 0.5
            way = V(math.cos(a), 0, math.sin(a))
            tooth(q, KNEE + way * 2.1 + SIDE * s * 4.0, way * 0.45 + SIDE * s, 1.4, 0.45)
    spine(q, t)
    shin_rams(q)
    saddle(q, t, KNEE + V(0, 0, 1.0), V(0.9, 0, 11.4), 1.1)
    core = shell_(q, "Glow", BLADE, SIZES, 0.03, 0.5, 0.64, flare=1.04, n=4)
    for tt in (0.19, 0.355):
        rim(q, core, tt, 1.08, 0.3, "Detail")
    for i, (t0, t1) in enumerate(((0.0, 0.17), (0.21, 0.34), (0.37, 0.5))):
        p = shell_(q, "Primary", BLADE, SIZES, t0, t1, 1.0, flare=1.15, n=3)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.17, 0.3, "Secondary")
        studs(t, p, t0, t1)
        keel(q, p, t0 + 0.01, t1 - 0.02, 0.36, "Gold", n=2)
        cheek(q, t, p, t0 + 0.015, t1 - 0.025, "Secondary")
        vents(q, t, p, SIZES, (t0 + t1) / 2, 2.4, glow=i != 1)
        belly(q, t, p, SIZES, (t0 + t1) / 2)
    # the back end of the top plate: an iron hatch with a steel port
    c, d, n = out_of(BLADE, 0.0)
    f = face(c + n * 0.1 - d * 0.05, SIDE, n, -d)
    q.slab("Secondary", f, box(-1.5, -1.0, 1.5, 1.0, 0.45), 0.4, 0.12)
    point_ = f @ V(0, 0, 0.3)
    pipe(q, "Gold", [point_, point_ - d * 0.5], 0.6, 6, 1)
    for u in (-1.05, 1.05):
        bolt(t, f @ V(u, 0, 0.4), -d, 0.26)
    jaw(q, t, 0.52, 1.02, 3.2, 0.62)
    fang(q, t)
    for a, tt in ((KNEE + SHIN * 6.0, 0.47), (KNEE + SHIN * 13.0, 0.72), (KNEE + SHIN * 19.0, 0.9)):
        c, d, n = out_of(BLADE, tt)
        saddle(q, t, a, c - n * sized(SIZES, tt)[1] * 0.6, 0.75)
    crown(q, t)
    cuff(q, t, "Secondary")


def thigh(q, t):
    thigh_frame(q, t)
    # A big round guard over the hip and a small one before the knee.
    for i, (pts, sizes, n) in enumerate((
        ([HIP + WAY * 1.8 + RISE * 1.2, HIP + WAY * 4.4 + RISE * 2.6, HIP + WAY * 8.4 + RISE * 1.3], [(2.2, 1.6), (4.0, 3.2), (2.8, 2.2)], 3),
        ([HIP + WAY * 8.9 + RISE * 0.8, HIP + WAY * 10.6 + RISE * 1.5, HIP + WAY * 12.6 + RISE * 0.8], [(2.3, 1.7), (2.7, 2.3), (1.7, 1.4)], 2),
    )):
        at = line(pts)
        flip = -1 if RISE.dot(at(0.5)[1].cross(SIDE)) < 0 else 1
        core = shell_(q, "Glow", at, sizes, 0.05, 0.95, 0.66, flare=1.04, n=2, flip=flip)
        cuts = ((0.0, 0.46), (0.53, 1.0)) if i == 0 else ((0.0, 1.0),)
        for t0, t1 in cuts:
            p = shell_(q, "Primary", at, sizes, t0, t1, 1.0, n=2, flip=flip)
            rim(q, p, t1 - (t1 - t0) * 0.08, 1.15, 0.28, "Secondary")
            studs(t, p, t0, t1)
            keel(q, p, t0 + 0.05, t1 - 0.06, 0.3, "Gold", n=2)
            cheek(q, t, p, t0 + 0.06, t1 - 0.1, "Secondary")
            vents(q, t, p, sizes, (t0 + t1) / 2, 2.4)
            spot, out = p((t0 + t1) / 2, 0, 0.0)
            spike(q, "Gold", spot, out + WAY * (0.25 if i == 0 else -0.3), 2.0, 0.55)


def foot(q, t):
    point(q, t, "Secondary", "Primary", "Gold", "Ivory")


def build():
    return make("WarlordSpiderLeg2", PAINTS, SHINE, thigh, shin, foot)
