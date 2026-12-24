"""Rib Vault: the old skeleton of a great beast as a leg, a spine and six pairs of ribs closed around a core of amber light.

The keeled spine with its tall processes and the curved ribs follow the dinosaur skeletons of natural history museums
(https://www.amnh.org/exhibitions/permanent/saurischian-dinosaurs/tyrannosaurus-rex). The leg follows the scorpion of the
reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ExtinctionQuadLeg import (
    ANKLE, FRONT, HIP, KNEE, RISE, SHIN, WAY, Xv, Yv, Zv, V, bar, core, cuff, drum, frame_shin, frame_thigh, line, locks, make,
    meshes, on, point, rivet_, rod, shades, sized, taper, up,
)  # fmt: skip

GRADE = "Extinction"
PAINTS = dict(
    Primary="#dccfa9",  # old bone
    Secondary="#8a6c45",  # bone gone brown
    Accent="#54371f",  # dark bronze
    Hardware="#17191c",
    Detail="#6a6e75",
    Glow="#e8910f",
)
GLOW = "#e8910f"
PLAIN = 8600
MESHES = meshes()
SHADES = shades([(0.2, 0.04, 0.0), (0.5, 0.15, 0.0), (0.85, 0.4, 0.0), (1.0, 0.62, 0.05), (1.0, 0.86, 0.35)], GLOW, 0.45)


def frame_of(at, t, out):
    """A point of a path with the ways along it, out of it and to the side."""
    c, d = at(t)
    n = d.cross(Yv).normalized()
    n = n if n.dot(out) > 0 else -n
    return c, d, n


def vertebra(p, c, d, n, k, spine=True):
    """One bone of the spine: a waisted drum across the path, a tall process that leans back and two side knobs."""
    side = Yv
    rings = []
    for u, w, h in ((-1.05, 0.9, 0.85), (-0.7, 1.15, 1.05), (0.0, 0.82, 0.75), (0.7, 1.15, 1.05), (1.05, 0.9, 0.85)):
        o = c + d * u * k
        rings.append([tuple(o + side * x * w * k * 1.5 + n * y * h * k * 1.2) for x, y in ((-1, -0.5), (-0.95, 0.35), (-0.45, 0.95), (0.45, 0.95), (0.95, 0.35), (1, -0.5), (0.4, -0.9), (-0.4, -0.9))])
    p.far.loft("Primary", FLAT, rings)
    if spine:
        root = c + n * 0.8 * k
        taper(p.far, "Primary", [root, root + n * 1.7 * k - d * 0.5 * k, root + n * 2.7 * k - d * 1.5 * k], [0.8 * k, 0.55 * k, 0.16], 5)
    for s in (-1, 1):
        root = c + side * s * 1.2 * k + n * 0.2
        taper(p.far, "Secondary", [root, root + side * s * 1.1 * k + n * 0.45 * k - d * 0.3], [0.6 * k, 0.28], 5)
        rivet_(p, c + side * s * 0.75 * k + n * 1.1 * k, n + side * s * 0.4, 0.34, "Detail")


def disc(p, c, d, k):
    """The dark bronze disc between two bones, with a lit ring."""
    spun(p.far, "Accent", c - d * 0.42, c + d * 0.42, [(0, 1.25 * k), (0.25, 1.6 * k), (0.75, 1.6 * k), (1, 1.25 * k)], 6)


def rib(p, pts, radii, ch, band=True):
    """A rib: a curved, flat-bellied bone with a bronze clasp at its root and a band half way."""
    path = curve([V(q) for q in pts], 2)
    n = len(path) - 1

    def r(t):
        x = t * (len(radii) - 1)
        i = min(int(x), len(radii) - 2)
        return radii[i] + (radii[i + 1] - radii[i]) * (x - i)

    pipe(p.far, ch, path, r, 5, 1)
    for t, on_ in ((0.1, True), (0.56, band)):
        if on_:
            i = int(t * n)
            q, d = path[i], (path[i + 1] - path[i]).normalized()
            spun(p.far, "Accent", q - d * 0.45, q + d * 0.45, [(0, r(t) * 1.25), (1, r(t) * 1.25)], 5)
    mid = int(0.34 * n)
    out = path[mid] - (path[0] + path[-1]) / 2
    rivet_(p, path[mid] + out.normalized() * r(0.34) * 0.9, out, 0.32, "Detail")
    return path


def pelvis(p, s):
    """A broad hip bone on a flank of the thigh: a flared wing with a hole in it, rimmed with dark bronze."""
    c = up(8.6, 1.0, s * 4.9)
    f = face(c, WAY, RISE, Yv * s)
    flip = 1 if f.to_3x3().col[0].dot(WAY) > 0 else -1

    def turned_(o, k=1.0, dx=0.0, dy=0.0, flip=flip):
        q = [((x * k + dx) * flip, y * k + dy) for x, y in o]
        return q if flip > 0 else list(reversed(q))

    wing = [(-5.4, 1.2), (-4.0, 3.9), (-0.8, 4.4), (2.4, 3.0), (5.6, 2.4), (6.0, 0.4), (3.4, -0.8), (1.6, -2.8), (-1.2, -3.2), (-1.8, -1.0), (-4.4, -0.8)]
    p.far.slab("Primary", f, turned_(wing), 0.75, 0.22)
    pipe(p.far, "Accent", [f @ V((x * flip * 0.93, y * 0.93, 1.02)) for x, y in wing[:7]], 0.28, 4, 1)
    hole = [(math.cos(TAU * i / 8) * 1.5, math.sin(TAU * i / 8) * 1.15) for i in range(8)]
    p.far.slab("Secondary", f @ Matrix.Translation((0, 0, 0.5)), turned_(hole, 1.3, -1.4, 1.3), 0.5, 0.14)
    p.far.slab("Glow", f @ Matrix.Translation((0, 0, 0.85)), turned_(hole, 0.75, -1.4, 1.3), 0.3, 0.06)
    pipe(p.far, "Secondary", [f @ V((x * flip, y, 0.85)) for x, y in ((0.4, 1.9), (2.6, 1.3), (5.2, 1.4))], 0.45, 5, 1)
    for x, y in ((-4.2, 2.6), (-1.0, 3.5), (2.0, -0.2), (0.2, -2.3), (4.6, 1.0), (-3.6, 0.0)):
        rivet_(p, f @ V((x * flip, y, 0.75)), Yv * s, 0.42, "Detail")
    for x in (-2.2, 2.4):
        rod(p, "Hardware", up(8.6 + x, 1.0, s * 1.0), up(8.6 + x, 1.0, s * 5.0), 0.55)


def thigh(p):
    frame_thigh(p)
    at = line([up(3.4, 1.0), up(8.0, 2.0), up(13.0, 2.0), up(17.8, 0.9)])
    sizes = [(2.0, 1.9), (3.1, 2.7), (3.0, 2.6), (1.9, 1.8)]
    core(p, at, sizes, RISE, 0.04, 0.96, 4, 8, 6)
    spine = line([up(3.0, 4.0), up(8.0, 5.4), up(13.0, 5.5), up(17.8, 3.6)])
    pipe(p.far, "Hardware", [spine(i / 8)[0] for i in range(9)], 0.7, 5, 1)  # the spine that the bones sit on
    for t in (0.06, 0.52, 0.95):
        rod(p, "Hardware", spine(t)[0], at(t)[0], 0.7)
    for i, t in enumerate((0.06, 0.29, 0.52, 0.75, 0.96)):
        c, d, n = frame_of(spine, t, RISE)
        vertebra(p, c, d, n, (0.85, 1.0, 1.05, 1.0, 0.82)[i])
        if i < 4:
            q, dd, _ = frame_of(spine, t + 0.115, RISE)
            disc(p, q, dd, 0.95)
    for i, t in enumerate((0.17, 0.58, 0.79)):
        c, d, n = frame_of(spine, t, RISE)
        for s in (-1, 1):
            rib(p, [c + Yv * s * 0.8, c + Yv * s * 3.8 - n * 0.6, c + Yv * s * 4.4 - n * 3.4, c + Yv * s * 2.6 - n * 5.8], [0.75, 0.85, 0.65, 0.2], "Secondary" if i != 1 else "Primary")
    for s in (-1, 1):
        pelvis(p, s)


def shin(p):
    frame_shin(p, "Secondary")
    lamp = line([on(-8.4, 3.8), on(1.0, 3.0), on(12.0, 2.4), on(23.0, 1.2)])
    sizes = [(1.4, 1.4), (2.8, 2.7), (2.7, 2.6), (1.6, 1.6)]
    core(p, lamp, sizes, FRONT, 0.02, 0.99, 11, 8, 10)
    for t in (0.12, 0.45, 0.78):  # bronze hoops that hold the light
        c, d, n = frame_of(lamp, t, FRONT)
        a, b = sized(sizes, t)
        pipe(p.far, "Accent", [c + Yv * math.cos(TAU * i / 8) * a * 1.08 + n * math.sin(TAU * i / 8) * b * 1.08 for i in range(9)], 0.3, 4, 1)
    # A brown cap closes the top of the light and holds the ends of the bars.
    c, d, n = frame_of(lamp, 0.0, FRONT)
    spun(p.far, "Secondary", c - d * 0.55, c + d * 1.7, [(0, 1.5), (0.25, 2.25), (1, 2.25)], 10)
    spun(p.far, "Accent", c + d * 1.0, c + d * 1.5, [(0, 2.5), (1, 2.5)], 10)
    for way in (-1.0, -0.35, 0.35, 1.0):  # bronze bars around the top of the light, seen from the sides and the back
        pts = []
        for t in (0.0, 0.12, 0.26, 0.4):
            c, d, n = frame_of(lamp, t, FRONT)
            a, b = sized(sizes, t)
            pts.append(c + Yv * math.sin(way * 2.4) * a * 1.1 + n * math.cos(way * 2.4) * b * 1.1)
        pipe(p.far, "Accent", pts, 0.34, 3, 1)
    spine = line([on(-10.8, 5.0), on(-4.0, 7.2), on(4.0, 7.0), on(13.0, 5.6), on(22.6, 3.0)], 12)
    pipe(p.far, "Hardware", [spine(i / 8)[0] for i in range(9)], 0.7, 5, 1)
    for t in (0.04, 0.16):  # the top of the spine stands on the frame
        rod(p, "Hardware", spine(t)[0], on(-7.0 + t * 20, 2.8), 0.7)
    count = 8
    for i in range(count):
        t = (i + 0.3) / (count - 0.3)
        c, d, n = frame_of(spine, t, FRONT)
        vertebra(p, c, d, n, (0.8, 0.95, 1.08, 1.12, 1.08, 1.0, 0.9, 0.78)[i])
        if i < count - 1:
            q, dd, _ = frame_of(spine, t + 0.5 / (count - 0.3), FRONT)
            disc(p, q, dd, 1.0)
    top, d, n = frame_of(spine, 0.0, FRONT)
    disc(p, top + d * 0.2, d, 0.95)
    taper(p.far, "Primary", [top, top - d * 2.4 + n * 0.6, top - d * 4.2 - n * 0.4], [1.0, 0.65, 0.1], 6)
    # Six pairs of ribs that reach from the spine around the light.
    for i, (t, wide, long) in enumerate(((-5.6, 5.4, 0.86), (-1.0, 6.9, 1.0), (3.8, 7.4, 1.04), (8.6, 7.2, 1.0), (13.4, 6.4, 0.9), (18.0, 5.2, 0.74))):
        front = (6.3, 6.6, 6.4, 5.8, 4.8, 3.6)[i]
        for s in (-1, 1):
            a = on(t, front, s * 1.0)
            b = on(t + 0.8, front - 0.3, s * wide * 0.78)
            c = on(t + 2.4, 2.0, s * wide)
            e = on(t + 4.2 * long + 0.6, -1.6 * long, s * wide * 0.66)
            rib(p, [a, b, c, e], [1.05 * long, 1.2 * long, 1.0 * long, 0.2], "Primary" if i % 2 == 0 else "Secondary", i < 3)
    # A rail on each flank ties the ribs to each other and to the frame.
    for s in (-1, 1):
        pts = [on(t + 2.4, 1.8, s * (w - 0.5)) for t, w in ((-5.6, 5.4), (-1.0, 6.9), (3.8, 7.4), (8.6, 7.2), (13.4, 6.4), (18.0, 5.2))]
        pipe(p.far, "Accent", pts, 0.34, 4, 1)
        for i in (2, 4):
            q = pts[i]
            bar(p, q, q - Yv * s * ((q.y * s) - 1.8), 0.45)
    cuff(p, 3.4)


def foot(p):
    point(p, "Primary", "Secondary", "Accent")
    d = (V((14.9, 0, -21.5)) - ANKLE).normalized()
    for s in (-1, 1):  # two small ribs that claw down beside the point
        rib(p, [ANKLE + Yv * s * 2.4, ANKLE + d * 2.0 + Yv * s * 4.4 + Xv * 0.6, ANKLE + d * 4.6 + Yv * s * 4.0, ANKLE + d * 6.6 + Yv * s * 2.0], [0.85, 0.75, 0.55, 0.12], "Primary", False)


def build():
    return make("ExtinctionQuadLeg2", (thigh, shin, foot), PAINTS)
