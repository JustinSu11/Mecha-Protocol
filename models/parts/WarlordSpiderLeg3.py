"""Night Heron: a spider leg with a heron's head and long brass bill down its hooked blade, three great ink blue feathers with grey edges that sweep back over the knee, and grey-edged feathers on the blade and the thigh.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The small pieces come from WarlordSpiderLeg."""

from kit.remake import *  # noqa: F403
from parts.WarlordSpiderLeg import (HIP, KNEE, MESHES, RISE, SHIN, SIDE, WAY, V, belly, bolt, collar, cuff, drum, horn, line,
    make, point, rim, saddle, shell_, shin_rams, sized, spine, studs, thigh_frame, vents)

GRADE = "Warlord"
PAINTS = dict(
    Primary="#2b3876",  # ink blue
    Secondary="#9ba1b4",  # the grey edges
    Gold="#d2ac58",  # brass
    Hardware="#13141a",
    Detail="#585d6e",
    Ivory="#e2e0d6",
    Glow="#6a54ff",
)
GLOW = "#6a54ff"
PLAIN = 9000
SHINE = dict(Primary=(0.55, 0.3), Secondary=(0.55, 0.34), Gold=(0.9, 0.24), Ivory=(0.0, 0.45), Hardware=(0.55, 0.38), Detail=(0.85, 0.32))

BLADE = line([(-0.6, 12.6), (3.0, 10.4), (5.8, 6.6), (8.0, 2.0), (9.7, -2.8), (11.0, -7.0), (11.7, -10.0)], 8)
SIZES = [(1.5, 1.3), (3.0, 2.5), (3.4, 2.7), (3.1, 2.5), (2.6, 2.2), (2.1, 1.9), (1.8, 1.7)]


def out_of(t):
    c, d = BLADE(t)
    return c, d, d.cross(SIDE).normalized()


def feather(q, t, pts, wide, thick=0.55, ch="Primary", every=2.9, shaft="Gold", faces=(1, -1), barbs=None):
    """A long flat feather through three points: a quill with a brass shaft, grey edges and grey barbs on both faces. The
    edges, the shaft and the barbs follow the blade of the feather, so that none of them leaves its surface."""
    at = line(pts, 10)
    widths = [(k,) for k in (wide * 0.45, wide * 0.85, wide, wide * 0.88, wide * 0.55, 0.06)]
    count = 9
    rows = []  # the middle, the way across, the half width and the half thickness at every section
    for i in range(count):
        u = i / (count - 1)
        c, d = at(u)
        rows.append((c, d.cross(SIDE).normalized(), sized(widths, u)[0], thick * (1 - 0.7 * u)))

    def sec(u):
        x = min(max(u, 0), 1) * (count - 1)
        i = min(int(x), count - 2)
        return [a + (b - a) * (x - i) for a, b in zip(rows[i], rows[i + 1])]

    q.loft(ch, FLAT, [[tuple(c + w * a * x + SIDE * th * y) for x, y in ((1, 0), (0.55, 1), (-0.55, 1), (-1, 0), (-0.55, -1), (0.55, -1))] for c, w, a, th in rows])
    for side in (1, -1):  # the grey rim, in one piece from the root to the tip
        pipe(q, "Secondary", [c + w * a * side for c, w, a, _ in rows], lambda u: 0.34 - 0.2 * u, 4, 1)
    for s in (1, -1):
        pipe(q, shaft, [sec(u)[0] + SIDE * s * (sec(u)[3] + 0.05) for u in [0.02 + 0.91 * i / 8 for i in range(9)]], lambda u: 0.3 - 0.2 * u, 3, 1)
    long = sum((b[0] - a[0]).length for a, b in zip(rows, rows[1:]))
    n = int(long * 0.8 / every)
    for i in range(n):
        u = 0.08 + 0.72 * (i + 0.5) / n
        _, _, _, th = sec(u)
        for s in faces:
            for k in (1, -1):  # a barb on each side of the shaft, slanting toward the tip and ending inside the rim
                rings = []
                for x, y0, y1 in ((0.08, -0.3, 0.3), (0.55, 0.15, 0.75), (0.82, 0.4, 0.95)):
                    ring_ = []
                    for y, h in ((y0, -0.12), (y1, -0.12), (y1, 0.18), (y0, 0.18)):
                        c, w, a, half = sec(u + y / long)
                        on_it = half if x <= 0.55 else half * (1 - x) / 0.45
                        ring_.append(c + w * k * x * a + SIDE * s * (on_it + h))
                    rings.append(ring_)
                c, w, _, _ = sec(u)
                if at(u)[1].cross(SIDE * s).dot(w * k) < 0:
                    rings = [r[::-1] for r in rings]
                (barbs or q).loft("Secondary" if i % 2 == 0 else "Detail", FLAT, [[tuple(p) for p in r] for r in rings])
        if i % 2:
            for s in (1, -1):
                bolt(t, sec(u)[0] + SIDE * s * (th + 0.2), SIDE * s, 0.24)
    c, d = at(0.06)
    collar(q, "Gold", c, d, wide * 0.55, 0.6, 8)


def covert(q, t, at, down, out, w, h, ch="Primary"):
    """A short pointed feather that lies on the blade: a grey edge under an ink blue vane, with a brass quill."""
    at, down, out = Vector(at), Vector(down).normalized(), Vector(out).normalized()
    f = face(at, down.cross(out), down, out)
    o = [(-w * 0.5, 0), (w * 0.5, 0), (w * 0.52, h * 0.5), (0, h), (-w * 0.52, h * 0.5)]
    q.loft("Secondary", f, [[(x, y, z) for x, y in o] for z in (0.0, 0.3)])
    q.loft(ch, f, [[(x * k, y * 0.84 + 0.18, z) for x, y in o] for z, k in ((0.1, 0.7), (0.54, 0.62))])
    t.slab("Gold", f, [(-0.14, 0), (0.14, 0), (0.03, h * 0.7), (-0.03, h * 0.7)], 0.66, 0.04)
    bolt(t, f @ V(0, 0.45, 0.66), out, 0.24)


def head(q, t):
    """The heron: its head on the knee end of the blade, the long brass bill down the outer face, two black plumes behind."""
    c, d, n = out_of(0.24)
    b = sized(SIZES, 0.24)[1]
    o = c + n * (b + 0.9)

    def at(u, v_=0.0, y=0.0):
        return o + d * u + n * v_ + SIDE * y

    rings = []
    for u, v_, w, h in ((-3.0, -0.3, 0.8, 0.8), (-1.8, 0.1, 1.9, 1.5), (0.0, 0.2, 2.1, 1.6), (1.6, 0.0, 1.6, 1.3), (2.8, -0.2, 0.9, 0.85)):
        rings.append([tuple(at(u, v_ + h * p, w * s)) for s, p in ((-1, -0.45), (-1, 0.3), (-0.55, 0.9), (0, 1.05), (0.55, 0.9), (1, 0.3), (1, -0.45), (0.5, -0.85), (-0.5, -0.85))])
    q.loft("Primary", FLAT, rings)
    # the white crown stripe and the dark cap of a night heron
    pipe(q, "Ivory", [at(-2.6, 0.65), at(-1.2, 1.7), at(0.6, 1.85), at(2.0, 1.25)], 0.3, 3, 1)
    for s in (1, -1):
        pipe(q, "Secondary", [at(-2.7, -0.3, s * 1.0), at(-1.2, -0.6, s * 2.1), at(0.9, -0.5, s * 1.95), at(2.7, -0.55, s * 0.9)], 0.36, 3, 1)
        e = at(0.1, 0.45, s * 1.95)
        out = SIDE * s
        pipe(q, "Hardware", [e - out * 0.4, e + out * 0.3], 1.15, 10, 1)
        pipe(q, "Gold", [e + out * 0.2, e + out * 0.55], 0.95, 10, 1)
        pipe(q, "Glow", [e + out * 0.45, e + out * 0.75], 0.66, 8, 1)
        pipe(q, "Hardware", [e + out * 0.65, e + out * 0.95], 0.3, 6, 1)
        pipe(q, "Secondary", [at(-1.6, 1.2, s * 1.3), at(-0.4, 1.55, s * 1.9), at(1.5, 1.0, s * 1.5)], 0.3, 3, 1)
    # the bill: an upper and a lower mandible, a dark mouth line between them
    for v0, v1, r, ch in ((0.25, -0.35, 0.82, "Gold"), (-0.85, -0.9, 0.55, "Detail")):
        path = horn(q, ch, [at(2.4, v0), at(6.0, v0 + 0.25), at(9.4, v1 + 0.2), at(12.2, v1 - 0.5)], [r * 1.15, r, r * 0.6, 0.06], 5, 2)
    collar(q, "Hardware", at(2.9, -0.3), d, 1.35, 0.7, 10)
    collar(t, "Primary", at(3.45, -0.25), d, 1.2, 0.35, 10)
    collar(t, "Hardware", at(6.6, 0.3), d, 0.95, 0.5, 8)
    for s in (1, -1):
        pipe(q, "Hardware", [at(3.2, 0.3, s * 0.82), at(7.0, 0.42, s * 0.7), at(10.0, 0.0, s * 0.3)], 0.17, 3, 1)
        for y, k in ((0.5, 1.0), (1.2, 0.75)):  # plumes
            horn(q, "Hardware" if k == 1.0 else "Ivory", [at(-1.8, 1.0, s * y), at(-4.6, 2.3 * k, s * y * 1.5), at(-7.4 * k, 1.6 * k, s * y * 2.0)], [0.45, 0.34, 0.06], 4, 2)
    # the neck: what holds the head on the blade
    saddle(q, t, c + n * b * 0.4, at(-0.6, -0.5), 1.0)


def shin(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Primary", bands=True)
    for s in (1, -1):  # a ruff of grey feathers round the knee's hub
        for i in range(3):
            a = 2.0 + i * 1.5
            way = V(math.cos(a), 0, math.sin(a))
            covert(q, t, KNEE + way * 1.9 + SIDE * s * 4.2, way, SIDE * s, 1.6, 2.0)
    spine(q, t, gap=2.95)
    shin_rams(q)
    core = shell_(q, "Glow", BLADE, SIZES, 0.06, 0.97, 0.62, flare=1.04, n=8)
    for i, tt in enumerate((0.215, 0.405, 0.59, 0.775)):
        rim(q if i % 2 == 0 else t, core, tt, 1.1, 0.3, "Detail")
    cuts = ((0.0, 0.19), (0.24, 0.38), (0.43, 0.56), (0.62, 0.75), (0.8, 1.0))
    for i, (t0, t1) in enumerate(cuts):
        p = shell_(q, "Primary", BLADE, SIZES, t0, t1, 1.0, flare=1.14, n=3)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.17, 0.32, "Secondary")
        studs(t, p, t0, t1)
        tm = (t0 + t1) / 2
        for s in (1, -1) if i < 4 else ():  # a grey chevron on each cheek: the tip of one more feather
            pipe(q, "Secondary", [p(t0 + (t1 - t0) * f, s * u, 0.02)[0] for f, u in ((0.1, 0.78), (0.27, 0.68), (0.45, 0.55), (0.63, 0.36), (0.82, 0.12))], 0.3, 4, 1)
        belly(q, t, p, SIZES, tm)
        c, d = BLADE(t0 + 0.015)
        n = d.cross(SIDE).normalized()
        a, b = sized(SIZES, tm)
        for s in (1, -1):  # a feather on each flank and one on each cheek, over the seam below
            covert(q, t, c + SIDE * s * a * 1.1 - n * b * 0.1, d + n * 0.05, SIDE * s, min(b * 1.15, 2.7), min((t1 - t0) * 27 + 1.2, 6.0 if i < 4 else 3.6))
            if i == 0:
                spot, out = p(t0 + 0.025, s * 0.55, 0.0)
                covert(q, t, spot - out * 0.1, d + n * 0.1, out, 1.7, (t1 - t0) * 24 + 0.8, "Primary")
        if i == 0:
            spot, out = p(t0 + 0.02, 0, -0.05)
            covert(q, t, spot, d + n * 0.12, out, 1.6, (t1 - t0) * 26 + 1.0, "Detail")
    head(q, t)
    for k, (base, mid, tip, wide) in enumerate((
        ((5.2, 7.4), (-1.2, 15.6), (-10.8, 18.6), 2.3),
        ((7.2, 3.0), (-0.6, 11.0), (-9.8, 13.0), 2.0),
        ((8.6, -1.2), (3.8, 8.0), (-4.2, 12.0), 1.6),
    )):
        feather(q, t, [base, mid, tip], wide, 0.75 - 0.1 * k)
    for a, tt in ((KNEE + V(0.6, 0, 1.6), 0.14), (KNEE + SHIN * 6.0, 0.5), (KNEE + SHIN * 13.0, 0.72), (KNEE + SHIN * 19.0, 0.9)):
        c, d = BLADE(tt)
        n = d.cross(SIDE).normalized()
        saddle(q, t, a, c - n * sized(SIZES, tt)[1] * 0.55, 0.75)
    cuff(q, t, "Secondary", "Gold")


def thigh(q, t):
    thigh_frame(q, t)
    at = line([HIP + WAY * 1.8 + RISE * 1.0, HIP + WAY * 6.4 + RISE * 1.6, HIP + WAY * 12.0 + RISE * 0.9])
    sizes = [(1.6, 1.3), (2.7, 2.4), (2.4, 2.1), (1.6, 1.4)]
    flip = -1 if RISE.dot(at(0.5)[1].cross(SIDE)) < 0 else 1
    core = shell_(q, "Glow", at, sizes, 0.06, 0.94, 0.62, flare=1.04, n=2, flip=flip)
    for tt in (0.34, 0.68):
        rim(q if tt < 0.5 else t, core, tt, 1.1, 0.28, "Detail")
    for i, (t0, t1) in enumerate(((0.0, 0.31), (0.37, 0.65), (0.71, 1.0))):
        p = shell_(q, "Primary", at, sizes, t0, t1, 1.0, n=2, flip=flip)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.16, 0.3, "Secondary")
        studs(t, p, t0, t1)
        vents(q if i else t, t, p, sizes, (t0 + t1) / 2, 2.4, plate="Detail", glow=i == 1, solid=i > 0)
        spot, out = p(t1 - 0.06, 0, -0.05)
        covert(q, t, spot, -at((t0 + t1) / 2)[1] + out * 0.12, out, 2.3, 3.6, "Primary" if i % 2 == 0 else "Detail")
    for s in (1, -1):  # two feathers on each flank that end in points behind the hip
        a, m, b = [HIP + WAY * u + RISE * h + SIDE * s * y for u, h, y in ((10.6, -0.2, 2.2), (6.0, 2.0, 3.4), (1.6, 5.4, 4.8))]
        feather(q, t, [a, m, b], 1.35, 0.4, "Primary", 3.2, faces=(s,), barbs=t)


def foot(q, t):
    point(q, t, "Primary", "Secondary", "Gold", "Gold")


def build():
    return make("WarlordSpiderLeg3", PAINTS, SHINE, thigh, shin, foot, clean=True)
