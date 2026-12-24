"""Verdict: a spider leg that opens three broad white and pale gold leaves in a bright fan from a sunburst on its knee, over a narrow blade of small leaves.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The long wings come from GodSpiderLeg."""

from mathutils.bvhtree import BVHTree

from kit.remake import *  # noqa: F403
from parts.GodSpiderLeg import bolt, god, lathe, wheel, wing
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, V, WAY, beam, collar,
    cuff, line, point, rod, saddle, shell_, shin_rams, sized, spine, thigh_frame)

GRADE = "God"
PAINTS = dict(
    Primary="#f3efe4",  # white
    Secondary="#e8d08c",  # pale gold
    Gold="#ad7f28",  # deep gold
    Hardware="#17191c",
    Detail="#77716a",
    Glow="#ffe632",
)
GLOW = "#ffe632"
PLAIN = 9000
SHINE = dict(Primary=(0.25, 0.34), Secondary=(0.85, 0.28), Gold=(0.95, 0.26), Hardware=(0.55, 0.38), Detail=(0.85, 0.32))

BLADE = line([(2.6, 9.0), (5.6, 4.8), (8.2, 0.0), (10.4, -5.2), (11.8, -10.2)], 8)
SIZES = [(1.3, 1.1), (2.2, 2.0), (2.1, 1.9), (1.7, 1.6), (1.3, 1.2)]
# The three leaves of the fan: the way from the knee as an angle in the side view, the length and the half width.
LEAVES = ((2.55, 13.4, 2.75, "Primary", "Secondary"), (1.93, 13.8, 2.6, "Secondary", "Primary"), (1.31, 12.8, 2.4, "Primary", "Secondary"))


def leaf(q, t, pts, widths, ch, inlay, y=0.0, thick=0.5, veins=(0.3, 0.46, 0.62), slot=True):
    """A broad leaf of armor: a domed vane with a deep gold edge, a second smaller leaf that lies raised on both faces, a lit
    midrib and gold veins that run out from it."""
    at = line(pts, 10)
    ws = [(w,) for w in widths]

    def sec(u):
        c, d = at(u)
        return c + SIDE * y, d, d.cross(SIDE).normalized(), sized(ws, u)[0], thick * (1 - 0.6 * u)

    def loft(c_, u0, u1, steps, shape):
        rings = []
        for i in range(steps + 1):
            c, d, n, w, th = sec(u0 + (u1 - u0) * i / steps)
            rings.append([tuple(c + n * a * w + SIDE * (b * th + e)) for a, b, e in shape])
        q.loft(c_, FLAT, rings)

    loft(ch, 0.0, 1.0, 6, [(1, 0, 0), (0.62, 1, 0), (0, 1.25, 0), (-0.62, 1, 0), (-1, 0, 0), (-0.62, -1, 0), (0, -1.25, 0), (0.62, -1, 0)])
    for k in (1, -1):
        pipe(q, "Gold", [sec(u)[0] + sec(u)[2] * k * sec(u)[3] for u in [i / 4 for i in range(5)]], lambda u: 0.36 - 0.22 * u, 4, 1)
    for s in (1, -1):
        loft(inlay, 0.14, 0.82, 4, [(0.6, s * 0.7, 0), (0.34, s * 1.1, s * 0.34), (-0.34, s * 1.1, s * 0.34), (-0.6, s * 0.7, 0)][::s])
        high = lambda u: sec(u)[4] * 1.15 + 0.42
        pipe(q, "Glow" if slot else "Gold", [sec(u)[0] + SIDE * s * high(u) for u in (0.2, 0.36, 0.52, 0.68)], lambda u: 0.42 - 0.24 * u, 4, 1)
        for u in veins:
            c, d, n, w, th = sec(u)
            for k in (1, -1):
                pipe(q if u == veins[1] else t, "Gold", [c + SIDE * s * (th * 1.2 + 0.36), sec(u + 0.08)[0] + n * k * w * 0.5 + SIDE * s * (th + 0.34), sec(u + 0.17)[0] + n * k * sec(u + 0.17)[3] * 0.93 + SIDE * s * th * 0.4], lambda v: (0.33 if u == veins[1] else 0.25) - 0.1 * v, 3, 1)
            bolt(t, c + SIDE * s * (th * 1.25 + 0.62), SIDE * s, 0.3, "Gold")
        for u in (0.12, 0.84):
            c, d, n, w, th = sec(u)
            bolt(t, c + SIDE * s * (th * 1.2 + 0.1), SIDE * s, 0.34, "Gold")
    c, d, n, w, th = sec(0.06)
    collar(q, "Hardware", c, d, max(0.9, w * 0.7), 0.9, 8)


def lip(q, place, tt, k, r):
    """`rim` with three sides: from afar only its outer edge shows between two plates."""
    ring_ = place.ring(tt, k)
    pipe(q, "Gold", [V(*ring_[i]) for i in (0, 1, 2, 4, 6, 7, 8)], r, 3, 1)


def knee(q, t):
    """The drum of the knee behind the sun wheels: black, with a gold, a white and a silver ring on each side that stay from afar."""
    r, half = 2.9, 3.6
    lathe(q, "Hardware", KNEE - SIDE * half, KNEE + SIDE * half, [(0, r * 0.75), (0.05, r * 0.97), (0.95, r * 0.97), (1, r * 0.75)], 12)
    for s in (1, -1):
        out = SIDE * s
        for f, ch in ((0.3, "Gold"), (0.56, "Primary"), (0.83, "Detail")):
            collar(q, ch, KNEE + out * half * f, SIDE, r * 1.08, half * 0.18, 14)
        e = KNEE + out * half
        lathe(t, "Gold", e - out * 0.15, e + out * 0.4, [(0, r * 0.84), (1, r * 0.74)], 16)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            way = V(math.cos(a), 0, math.sin(a))
            beam(t, "Detail", KNEE + way * r * 0.98 + out * half * 0.37, KNEE + way * r * 0.98 + out * half * 0.51, 0.16, 0.16)


def sunburst(q, t):
    """The seat of judgment: on each side of the knee a lit disc in a round gold ring, with 12 spokes and long and short flat rays."""
    for s in (1, -1):
        out = SIDE * s
        o = KNEE + out * 4.45
        lathe(q, "Gold", o - out * 0.3, o + out * 0.32, [(0, 2.72), (1, 2.72)], 24)
        lathe(q, "Glow", o + out * 0.2, o + out * 0.48, [(0, 2.12), (1, 2.0)], 24)
        lathe(q, "Primary", o + out * 0.45, o + out * 1.0, [(0, 1.0), (1, 0.66)], 12)
        for i in range(12):
            a = TAU * i / 12 + TAU / 24
            w, u = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
            far = 4.9 if i % 2 else 3.9
            ray = [o + w * 2.4 + u * 0.52, o + w * far, o + w * 2.4 - u * 0.52]
            q.loft("Secondary" if i % 2 else "Primary", FLAT, [[tuple(p + out * h) for p in ray] for h in (-0.24, 0.1)])
            # a spoke with a ridge, from under the hub onto the ring
            q.loft("Gold", FLAT, [[tuple(o + w * far_ + u * x + out * h) for x, h in ((-0.24, low), (0, high), (0.24, low))]
                for far_, low, high in ((0.75, 0.42, 0.88), (2.45, 0.34, 0.72))])
            bolt(t, o + w * 2.45 + out * 0.3, out, 0.22, "Detail")


def petal(q, t, pts, s):
    """A small pale gold leaf between two big ones, with a white heart and a gold spine."""
    at = line(pts, 6)
    for ch, k, h in (("Secondary", 1.0, 0.24), ("Primary", 0.5, 0.42)):
        rings = []
        for u, w in ((0.0, 0.45), (0.28, 1.15), (0.66, 0.95), (1.0, 0.05)):
            c, d = at(u * (1.0 if k == 1.0 else 0.82) + (0.0 if k == 1.0 else 0.08))
            n = d.cross(SIDE).normalized()
            rings.append([tuple(c + n * a * w * k + SIDE * b * h * (1 - 0.7 * u)) for a, b in ((1, 0), (0.5, 1), (-0.5, 1), (-1, 0), (-0.5, -1), (0.5, -1))])
        (q if k == 1.0 else t).loft(ch, FLAT, rings)
    pipe(q, "Gold", [at(u)[0] + SIDE * s * (0.52 - 0.3 * u) for u in (0.06, 0.45, 0.88)], lambda u: 0.27 - 0.17 * u, 4, 1)
    for u in (0.2, 0.5):
        c, d = at(u)
        bolt(t, c + SIDE * s * 0.62, SIDE * s, 0.26, "Gold")


def fan(q, t):
    for i, (angle, long, wide, ch, inlay) in enumerate(LEAVES):
        way = V(math.cos(angle), 0, math.sin(angle))
        out = V(way.z, 0, -way.x)
        a = KNEE + way * 2.4 + out * 0.6
        pts = [a, a + way * long * 0.34 + out * 1.3, a + way * long * 0.7 + out * 0.5, a + way * (long - 1.2) - out * 1.5]
        y = (-0.45, 0.45, -0.45)[i]
        leaf(q, t, pts, [wide * 0.34, wide * 0.84, wide, wide * 0.78, wide * 0.38, 0.04], ch, inlay, y)
        # the stalk that holds it, out of the knee
        rod(q, "Hardware", KNEE + SIDE * y, a + way * 1.0 + SIDE * y, 0.8, 6)
        collar(q, "Gold", KNEE.lerp(a, 1.1) + SIDE * y, way, 1.15, 0.7, 8)
    # a smaller pale leaf in each gap, on both flanks
    for angle, long in ((2.24, 9.4), (1.62, 9.8)):
        way = V(math.cos(angle), 0, math.sin(angle))
        for s in (1, -1):
            a = KNEE + way * 2.2 + SIDE * s * 2.5
            pts = [a, a + way * long * 0.5 + SIDE * s * 0.9, a + way * long + SIDE * s * 1.6]
            petal(q, t, pts, s)
            rod(q, "Hardware", KNEE + SIDE * s * 1.8, a + way * 0.8, 0.45, 5)


def blade(q, t):
    """The narrow blade under the fan: a lit core with a row of small leaves, each over the next."""
    core = shell_(q, "Glow", BLADE, SIZES, 0.02, 0.97, 0.66, flare=1.04, n=6)
    for tt in (0.17, 0.35, 0.53, 0.71, 0.89):
        lip(q, core, tt, 1.1, 0.36)
    for u in (-0.84, 0.84):
        pipe(q, "Detail", [core(0.03 + 0.93 * i / 6, u, 0.06)[0] for i in range(7)], 0.3, 3, 1)
    for i, tt in enumerate((0.05, 0.22, 0.4, 0.58, 0.77)):
        ch, inlay = ("Primary", "Secondary") if i % 2 == 0 else ("Secondary", "Primary")
        k = (0.9, 1.0, 0.95, 0.84, 0.72)[i]
        c, d = BLADE(tt)
        n = d.cross(SIDE).normalized()
        b = sized(SIZES, tt)[1]
        # one along the back and one on each flank, their points lifted off the light
        ridge = [BLADE(tt + f * 0.22)[0] + n * (b * 0.66 + up) for f, up in ((0.0, 0.3), (0.45, 0.85), (1.0, 2.1 * k))]
        pts = [p - n * 0.2 for p in ridge]
        at = line(pts, 8)
        rings = []
        for u, w, th in ((0.0, 0.6, 0.3), (0.18, 1.0, 0.45), (0.5, 0.95, 0.45), (0.78, 0.62, 0.32), (1.0, 0.04, 0.05)):
            p = at(u)[0]
            a = sized(SIZES, tt + u * 0.22)[0] * k
            rings.append([tuple(p + SIDE * x * a - n * abs(x) * 0.7 + n * h * th) for x, h in ((-1, 0), (-0.5, 1), (0, 1.5), (0.5, 1), (1, 0), (0.5, -1), (-0.5, -1))])
        q.loft(ch, FLAT, rings)
        for side in (0, 4):
            pipe(q, "Gold", [V(*r[side]) for r in rings], lambda u: 0.3 - 0.17 * u, 3, 1)
        pipe(q, "Gold", [V(*r[2]) + n * 0.12 for r in rings], lambda u: 0.42 - 0.3 * u, 4, 1)
        for side in (1, 3):  # a raised panel in the other color on each half
            q.loft(inlay, FLAT, [[tuple(V(*r[side]).lerp(V(*r[2 * side - 2 if side == 1 else 4]), a) + n * h)
                for a, h in ((-0.45, -0.1), (-0.3, 0.3), (0.35, 0.3), (0.5, -0.1))] for r in rings[1:4]])
        bolt(q, V(*rings[1][2]) + n * 0.45, n, 0.46, "Gold")
        for s in (1, -1):
            a = sized(SIZES, tt)[0]
            base = BLADE(tt + 0.02)[0] + SIDE * s * (a * 0.72 + 0.3) + n * b * 0.1
            mid = BLADE(tt + 0.12)[0] + SIDE * s * (a * 0.72 + 0.8) + n * b * 0.3
            tip = BLADE(min(tt + 0.22, 1.0))[0] + SIDE * s * (a * 0.72 + 1.2) + n * b * 0.55
            f = line([base, mid, tip], 6)
            rings = []
            for u, w, th in ((0.0, 0.5, 0.22), (0.3, 0.95, 0.32), (0.66, 0.75, 0.28), (1.0, 0.04, 0.05)):
                p, dd = f(u)
                m = dd.cross(SIDE).normalized()
                rings.append([tuple(p + m * x * w * k + SIDE * h * th) for x, h in ((1, 0), (0.4, 1), (-0.4, 1), (-1, 0), (-0.4, -1), (0.4, -1))])
            q.loft(inlay, FLAT, rings)
            pipe(t, "Gold", [f(u)[0] + SIDE * s * (0.36 - 0.18 * u) for u in (0.05, 0.45, 0.9)], lambda u: 0.24 - 0.14 * u, 3, 1)
            bolt(t, f(0.14)[0] + SIDE * s * 0.45, SIDE * s, 0.28, "Gold")
            rod(t, "Hardware", BLADE(tt + 0.08)[0], f(0.45)[0], 0.34, 5)


def shin(q, t):
    knee(q, t)
    sunburst(q, t)
    fan(q, t)
    spine(q, t, gap=3.1)
    shin_rams(q)
    blade(q, t)
    for a, tt in ((KNEE + V(0.6, 0, -0.9), 0.18), (KNEE + SHIN * 8.0, 0.42), (KNEE + SHIN * 15.0, 0.7), (KNEE + SHIN * 20.0, 0.9)):
        c, d = BLADE(tt)
        saddle(q, t, a, c - d.cross(SIDE).normalized() * sized(SIZES, tt)[1] * 0.3, 0.8)
    cuff(q, t, "Secondary", "Gold")


def thigh(q, t):
    thigh_frame(q, t)
    at = line([HIP + WAY * 1.6 + RISE * 1.2, HIP + WAY * 6.6 + RISE * 2.0, HIP + WAY * 12.0 + RISE * 1.2])
    sizes = [(1.6, 1.4), (3.0, 2.7), (2.8, 2.5), (1.7, 1.4)]
    core = shell_(q, "Glow", at, sizes, 0.04, 0.95, 0.72, flare=1.04, n=2)
    for tt in (0.2, 0.5, 0.8):
        lip(q, core, tt, 1.1, 0.36)
    for u in (-0.85, 0.85):
        pipe(t, "Detail", [core(0.05 + 0.9 * i / 6, u, 0.06)[0] for i in range(7)], 0.3, 3, 1)
    # three broad petals over the hip, each over the next, with the light under them
    for i, (u, long) in enumerate(((11.6, 5.6), (8.4, 5.8), (5.2, 5.4))):
        pts = [HIP + WAY * u + RISE * 3.2, HIP + WAY * (u - long * 0.5) + RISE * 4.4, HIP + WAY * (u - long) + RISE * (4.4 + i * 0.5)]
        ch, inlay = ("Primary", "Secondary") if i % 2 == 0 else ("Secondary", "Primary")
        tip = line(pts, 8)
        rings = []
        for f, a, th in ((0.0, 1.4, 0.3), (0.22, 2.9, 0.42), (0.55, 2.7, 0.42), (0.8, 1.7, 0.3), (1.0, 0.08, 0.06)):
            p = tip(f)[0]
            rings.append([tuple(p + SIDE * x * a - RISE * abs(x) * a * 0.62 + RISE * h * th) for x, h in ((-1, 0), (-0.55, 1), (0, 1.6), (0.55, 1), (1, 0), (0.55, -1), (-0.55, -1))])
        q.loft(ch, FLAT, rings)
        for side in (0, 2, 4):
            pipe(q, "Gold", [V(*r[side]) for r in rings], lambda v: 0.3 - 0.2 * v, 3 if side != 2 else 4, 1)
        for s in (1, -1):  # a raised vane on each half
            q.loft(inlay, FLAT, [[tuple(V(*r[1 if s < 0 else 3]).lerp(V(*r[2]), a) + RISE * h) for a, h in ((-0.0, -0.1), (0.1, 0.36), (0.6, 0.3), (0.7, -0.1))][::s] for r in rings[1:4]])
            bolt(t, V(*rings[2][1 if s < 0 else 3]) + RISE * 0.35, RISE, 0.32, "Gold")
        foot_ = HIP + WAY * (u - long * 0.45)
        rod(q, "Hardware", foot_, tip(0.45)[0], 0.55, 6)
        collar(t, "Gold", foot_.lerp(tip(0.45)[0], 0.5), RISE, 0.85, 0.5, 6)
    # two pale pinions on the flanks that end in points behind the hip
    for s in (1, -1):
        a, m, b = [HIP + WAY * u + RISE * h + SIDE * s * y for u, h, y in ((11.4, -0.4, 3.1), (6.4, 0.2, 4.5), (0.4, 3.4, 5.3))]
        wing(q, t, [a, m, b], [0.5, 1.25, 1.1, 0.06], 0.38, "Secondary", "Primary", "Gold", ribs=(0.32, 0.62), glow=True)
        for f in (7.0, 10.6):
            end = line([a, m, b], 9)(1 - (f - 1) / 12)[0]
            rod(q, "Hardware", HIP + WAY * f + SIDE * s * 0.8, end, 0.42, 5)


def foot(q, t):
    point(q, t, "Primary", "Secondary", "Gold", "Gold")
    for s in (1, -1):
        wheel(q, ANKLE + SIDE * s * 3.55, 2.15, 2.6, 0.22, 1.8, 0.14)


def without_hidden(part):
    """The kit takes out the faces that nobody can see, but it doesn't count the gold, neither as cover nor as something to take
    out. The far model needs those triangles."""
    trim = part.trim_hidden

    def both():
        gone = trim()
        points, faces = [], []
        for channel, bm in part.mesh.items():
            if channel != "Detail":
                bm.verts.index_update()
                start = len(points)
                points += [v.co.copy() for v in bm.verts]
                faces += [[start + v.index for v in f.verts] for f in bm.faces]
        tree = BVHTree.FromPolygons(points, faces)
        for bm in part.mesh.values():
            hidden = [f for f in bm.faces if f.calc_area() < part.keeps and not part._seen(f, tree, part.rays)]
            gone += sum(len(f.verts) - 2 for f in hidden)
            bmesh.ops.delete(bm, geom=hidden, context="FACES")
        return gone

    part.trim_hidden = both


def build():
    b = god("GodSpiderLeg3", PAINTS, SHINE, thigh, shin, foot, covered=True)
    for name, part, _, _ in b.nodes:
        if name.startswith("keep"):
            without_hidden(part)
    return b
