"""Icicle Crawler: a spider leg whose blade is a crescent of great frosted crystals that grow from dark plates floating off a cold blue light, with a snowflake on the knee and icicles under the thigh.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20)."""

from kit.remake import *  # noqa: F403
from parts.CataclysmSpiderLeg import bone, frame_
from parts.ExtinctionSpiderLeg import cloudy, glow_core, inside, ways, wing
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, bolt, collar, cuff, drum, lathe,
    line, make, rod, saddle, shin_rams, sized, spike)

GRADE = "Extinction"
PAINTS = dict(
    Primary="#86b7d6",  # frosted blue
    Secondary="#24344f",  # deep night blue
    Gold="#8e8572",  # old pewter bronze
    Ivory="#edf5f8",  # hoar frost
    Hardware="#121519",
    Detail="#6e757e",
    Glow="#3ca0ff",
)
GLOW = "#3ca0ff"
PLAIN = 9000
SHINE = dict(Primary=(0.3, 0.12), Secondary=(0.55, 0.34), Gold=(0.85, 0.34), Ivory=(0.1, 0.3), Hardware=(0.55, 0.38), Detail=(0.85, 0.36))
SHADES = cloudy(GLOW, [(0.0, 0.04, 0.2), (0.01, 0.14, 0.5), (0.03, 0.35, 0.95), (0.15, 0.62, 1.0), (0.7, 0.92, 1.0)])

BLADE = line([(-0.2, 12.4), (3.4, 9.6), (6.6, 4.8), (9.0, -1.0), (10.6, -6.4), (11.6, -10.0)], 8)
SIZES = [(1.4, 1.5), (2.3, 2.3), (2.5, 2.6), (2.2, 2.3), (1.8, 1.9), (1.4, 1.5)]
CORE = [(a * 0.7, b * 0.7) for a, b in SIZES]
PLATE = [(14, 80), (8, 118), (26, 66)]


def crystal(q, t, root, way, long, r, ch="Primary", band=True, sprout=False, turn=0.0):
    """A six-sided crystal with a frosted point. It stands in an iron socket with a pewter band, and a big one has small
    crystals that grow out of it."""
    root, way = Vector(root), Vector(way).normalized()
    u = way.cross(SIDE)
    u = (u if u.length > 0.1 else way.orthogonal()).normalized()
    w = way.cross(u)

    def ring_(h, k):
        return [tuple(root + way * h * long + (u * math.cos(TAU * i / 6 + turn) + w * math.sin(TAU * i / 6 + turn) * 0.82) * r * k)
                for i in range(6)]

    q.loft(ch, FLAT, [ring_(0.0, 0.6), ring_(0.14, 0.92), ring_(0.62, 1.04)])
    q.loft("Ivory", FLAT, [ring_(0.59, 1.14), ring_(0.66, 1.1), ring_(1.0, 0.04)])
    if band:
        lathe(q, "Hardware", root - way * 0.4, root + way * long * 0.13, [(0, r * 0.9), (1, r * 1.18)], 6)
        collar(q, "Gold", root + way * long * 0.15, way, r * 1.2, 0.45, 6)
        if r > 1.0:  # three iron claws that reach up from the socket
            for i in range(3):
                a = TAU * i / 3 + 0.5
                out = u * math.cos(a) + w * math.sin(a) * 0.82
                pipe(q, "Hardware", [root + out * r * 1.0, root + way * long * 0.27 + out * r * 1.14, root + way * long * 0.42 + out * r * 0.96],
                     lambda x: (0.34, 0.3, 0.1)[round(x * 2)], 3, 1)
    for s in (1, -1):  # a frost vein down each flank
        a = TAU / 4 * s
        out = u * math.cos(a) + w * math.sin(a) * 0.82
        pipe(t, "Ivory", [root + way * long * 0.16 + out * r * 0.98, root + way * long * 0.4 + out * r * 1.0,
             root + way * long * 0.6 + out * r * 0.86], 0.16, 3, 1)
        bolt(t, root + way * long * 0.15 + out * r * 1.16, out, 0.24, "Gold")
    if sprout:
        for k, at_, s in ((0, 0.3, 1), (1, 0.46, -1)):
            side = (w * s + u * (0.5 if k else -0.5)).normalized()
            p = root + way * long * at_ + side * r * 0.7
            d = (way * 0.8 + side * 0.75).normalized()
            q.loft("Ivory" if k else ch, FLAT, [
                [tuple(p + d * h + (d.orthogonal().normalized() * math.cos(TAU * i / 4) + d.cross(d.orthogonal()).normalized() * math.sin(TAU * i / 4)) * rr)
                 for i in range(4)] for h, rr in ((-0.2, r * 0.3), (long * 0.16, r * 0.34), (long * 0.3, 0.03))])


def icicle(q, root, long, r, lean=0.0):
    root = Vector(root)
    lathe(q, "Hardware", root + V(0, 0, 0.3), root - V(0, 0, 0.3), [(0, r * 1.3), (1, r * 1.2)], 5)
    pipe(q, "Ivory", [root, root + V(lean * 0.4, 0, -long * 0.5), root + V(lean, 0, -long)], lambda u: (r, r * 0.55, 0.05)[round(u * 2)], 4, 1)


def flake(q, t):
    """The knee: six frost arms and a lit heart on each face of the drum."""
    drum(q, t, KNEE, 3.0, 3.8, "Secondary")
    for s in (1, -1):
        c = KNEE + SIDE * s * 4.6
        for i in range(6):
            a = TAU * i / 6 + TAU / 12
            d = V(math.cos(a), 0, math.sin(a))
            n = V(-d.z, 0, d.x)
            q.loft("Ivory", FLAT, [[tuple(c + d * h + n * w + SIDE * s * y) for w, y in ((-k, 0), (0, 0.45), (k, 0), (0, -0.3))]
                                   for h, k in ((0.5, 0.3), (2.0, 0.62), (3.5, 0.04))])
        lathe(q, "Gold", c - SIDE * s * 0.3, c + SIDE * s * 0.55, [(0, 1.15), (1, 0.95)], 6)
        lathe(q, "Glow", c + SIDE * s * 0.45, c + SIDE * s * 0.85, [(0, 0.72), (1, 0.4)], 6)


def plates(q, t, at, t0, t1, sizes, ch="Secondary", thick=0.55):
    """Two dark plates that float off the light, with pewter lips, a lit crack, a frost panel and a stay to the core."""
    span = t1 - t0
    for s in (1, -1):
        on = wing(q, at, t0, t1, s, PLATE, sizes, thick, ch, "Gold", (0.9, 1.08, 1.2), 0.22)
        raised = [(a + thick, b + thick) for a, b in sizes]
        wing(q, at, t0 + span * 0.2, t0 + span * 0.64, s, [(46, 80), (38, 96), (50, 80)], raised, 0.3, "Primary", None, (1.0, 1.05, 1.09))
        pipe(q if s > 0 else t, "Glow", [on(u, f, 0.06)[0] for u, f in ((0.5, 1.0), (0.66, 0.74), (0.62, 0.55), (0.84, 0.36))], 0.2, 3, 1)
        for u, f in ((0.14, 0.14), (0.82, 0.74)):
            p, out = on(u, f, -0.05)
            bolt(t, p, out, 0.34, "Gold")
        p, out = on(0.45, 0.5, -0.5)
        rod(t, "Detail", at(t0 + span * 0.45)[0], p, 0.34, 5)


def shards(q):
    for x, y, z, size in ((-6.6, 3.2, 13.8, 1.0), (10.8, -3.4, 10.6, 1.15), (13.0, 3.3, 3.0, 0.95), (-5.0, -3.6, 15.6, 0.8)):
        c = V(x, y, z)
        way = V(-0.35, 0, 1).normalized()
        side = way.cross(SIDE).normalized()
        q.loft("Primary", FLAT, [[tuple(c + way * h * size + (side * a + SIDE * b) * r * size) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]
                                 for h, r in ((-1.5, 0.04), (-0.1, 0.7), (0.1, 0.72))])
        q.loft("Ivory", FLAT, [[tuple(c + way * h * size + (side * a + SIDE * b) * r * size) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]
                               for h, r in ((0.12, 0.76), (1.7, 0.04))])


def thigh(q, t):
    frame_(q, t)
    at = line([HIP + WAY * 2.2 + RISE * 0.9, HIP + WAY * 6.8 + RISE * 1.7, HIP + WAY * 12.0 + RISE * 0.9])
    sizes = [(1.8, 1.4), (2.8, 2.2), (1.8, 1.4)]
    glow_core(q, at, [(a * 0.7, b * 0.75) for a, b in sizes], 0.04, 0.96, (0.34, 0.67), ())
    for t0, t1 in ((0.0, 0.34), (0.33, 0.68), (0.66, 1.0)):
        plates(q, t, at, t0 + 0.01, t1, [(a, b) for a, b in sizes], "Secondary", 0.5)
    for u, long, r, y in ((0.2, 3.6, 0.95, 1.2), (0.46, 6.6, 1.3, 0.0), (0.5, 4.2, 0.8, 2.6), (0.5, 4.2, 0.8, -2.6), (0.8, 4.6, 0.95, -1.0)):
        c, d, nn = ways(at, u)
        root = c + nn * sized(sizes, u)[1] * 0.8 + SIDE * y * 0.8
        crystal(q, t, root, nn * 0.9 - d * 0.6 + SIDE * y * 0.12, long, r, "Primary", r > 0.9, r > 1.1, turn=u * 3)
    for u in (0.25, 0.75):
        saddle(q, t, HIP + WAY * (13.6 * u), at(u)[0], 0.7)
    for k, (u, long) in enumerate(((0.14, 3.0), (0.34, 4.2), (0.56, 3.2), (0.76, 3.8))):
        base = HIP + WAY * (13.6 * u) + V(0, 0, -0.9)
        for s in (1, -1):
            rod(q, "Detail", base, base + SIDE * s * 3.1 + V(0, 0, -0.3), 0.36, 4)
            icicle(q, base + SIDE * s * 3.1 + V(0, 0, -0.45), long * (1.15 if (k + (s > 0)) % 2 else 0.8), 0.6, -0.4)


def shin(q, t):
    flake(q, t)
    bone(q, t)
    shin_rams(q)
    for a, tt in ((KNEE + V(0.2, 0, 0.4), 0.12), (KNEE + SHIN * 6.5, 0.44), (KNEE + SHIN * 13.0, 0.68)):
        saddle(q, t, a, BLADE(tt)[0], 0.8)
    glow_core(q, BLADE, CORE, 0.01, 0.99, (0.2, 0.39, 0.58, 0.77), ())
    for t0, t1 in ((0.0, 0.22), (0.2, 0.43), (0.41, 0.63), (0.61, 0.82), (0.8, 1.0)):
        plates(q, t, BLADE, t0, t1 + 0.02, SIZES)
    # The crescent: one great crystal from each segment, longest at the top, and a shorter one on each flank.
    for i, (u, long, r, lean) in enumerate(((0.06, 9.4, 1.55, 0.3), (0.26, 8.6, 1.6, 0.46), (0.46, 7.6, 1.5, 0.48), (0.66, 6.6, 1.3, 0.46), (0.84, 5.4, 1.05, 0.46))):
        c, d, nn = ways(BLADE, u)
        half = sized(SIZES, u)[1]
        crystal(q, t, c + nn * half * 0.75, -d * math.cos(lean) + nn * math.sin(lean), long, r, "Primary", True, i < 2, turn=i)
        for s in (1, -1):
            c2, d2, n2 = ways(BLADE, u + 0.09)
            way = -d2 * 0.85 + n2 * 0.36 + SIDE * s * 0.3
            crystal(q if i < 4 else t, t, c2 + n2 * half * 0.35 + SIDE * s * half * 0.95, way, long * 0.56, r * 0.6,
                    "Secondary" if i % 2 else "Primary", False, turn=i + s)
    cuff(q, t, "Secondary")
    shards(q)
    inside(q, t)


def foot(q, t):
    """The ankle drum, and one great crystal down to the point, held by four pewter claws with three small ones beside it."""
    drum(q, t, ANKLE, 1.85, 3.0, "Secondary")
    d = (TIP - ANKLE).normalized()
    out = V(-d.z, 0, d.x)
    long = (TIP - ANKLE).length

    def ring_(h, r):
        return [tuple(ANKLE + d * h + (out * math.cos(TAU * i / 6) + SIDE * math.sin(TAU * i / 6)) * r) for i in range(6)]

    q.loft("Secondary", FLAT, [ring_(0.6, 1.5), ring_(2.2, 2.0), ring_(3.6, 1.75)])
    q.loft("Primary", FLAT, [ring_(3.45, 1.95), ring_(4.4, 1.6), ring_(long, 0.06)])
    collar(q, "Gold", ANKLE + d * 2.2, d, 2.2, 0.6, 8)
    collar(q, "Hardware", ANKLE + d * 3.55, d, 2.1, 0.5, 8)
    for way in (out, -out, SIDE, -SIDE):
        pipe(q, "Gold", [ANKLE + d * 1.0 + way * 1.7, ANKLE + d * 2.8 + way * 2.45, ANKLE + d * 4.9 + way * 1.5], lambda u: (0.42, 0.34, 0.1)[round(u * 2)], 4, 1)
        pipe(t, "Glow", [ANKLE + d * 1.2 + (way + d.cross(way)).normalized() * 2.0, ANKLE + d * 3.0 + (way + d.cross(way)).normalized() * 1.95], 0.2, 3, 1)
    for way, size in ((-out, 1.0), (SIDE, 0.85), (-SIDE, 0.85)):
        crystal(q, t, ANKLE + d * 1.4 + way * 1.7, d * -0.2 + way, 3.0 * size, 0.7 * size, "Primary", False)
    inside(q, t)


def build():
    return make("ExtinctionSpiderLeg2", PAINTS, SHINE, thigh, shin, foot)
