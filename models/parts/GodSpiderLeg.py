"""Seraph Crawler: a spider leg whose hooked blade is a warm golden core inside pale silver plates that float around it, with six silver wings and a gold halo on each side of the knee.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The other two God spider legs use the wings, shields and halos of this one."""

import parts.WarlordSpiderLeg as warlord
from kit.remake import *  # noqa: F403
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, belly, collar, cuff,
    drum, line, make, point, rim, rod, saddle, shell_, shin_rams, sized, spine, thigh_frame)

GRADE = "God"
PAINTS = dict(
    Primary="#dde5ec",  # pale silver
    Secondary="#73819f",  # slate silver
    Gold="#e0ac3e",
    Hardware="#17191d",
    Detail="#868c99",
    Glow="#ffae14",
)
GLOW = "#ffae14"
PLAIN = 9000
SHINE = dict(Primary=(0.6, 0.26), Secondary=(0.7, 0.32), Gold=(0.95, 0.24), Hardware=(0.55, 0.38), Detail=(0.85, 0.32))

BLADE = line([(-1.6, 18.4), (1.8, 14.2), (4.8, 8.6), (7.8, 2.0), (10.0, -4.0), (11.6, -10.0)], 8)
SIZES = [(1.0, 1.0), (2.2, 2.0), (2.9, 2.5), (2.8, 2.4), (2.3, 2.0), (1.8, 1.6)]


# ---------------------------------------------------------------- the God pieces

FLAT_LATHE, FLAT_COLLAR, FULL_SADDLE = warlord.lathe, warlord.collar, warlord.saddle
CLOSE = []  # the close-up node of the piece that is being built


def wheel(q, o, r0, r1, h, glow0, g):
    """A round gold ring with 24 sides and the lit ring inside it, whose outer side is buried in the gold."""
    tube(q, "Gold", [(-h, r0), (-h, r1), (h, r1), (h, r0)], 24, Matrix.Translation(o))
    rings = [[tuple(o + V(math.cos(TAU * i / 24) * r, y, math.sin(TAU * i / 24) * r)) for i in range(24)]
        for y, r in ((g, r0 + 0.06), (g, glow0), (-g, glow0), (-g, r0 + 0.06))]
    bm = q.mesh["Glow"]
    made = [[bm.verts.new(p) for p in ring_] for ring_ in rings]
    for low, high in zip(made, made[1:]):
        for i in range(24):
            bm.faces.new((low[(i + 1) % 24], low[i], high[i], high[(i + 1) % 24]))


def bolt(q, at, way, r=0.32, ch="Gold"):
    """A round domed stud. The tiny ones stay four-sided, they are a few pixels wide."""
    at, way = Vector(at), Vector(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    # A stud that stays in the far model has one band, one that only shows close up has two.
    fine = getattr(q, "fine", False)
    n = 4 if r < 0.24 else 10 if fine else 6
    steps = ((-0.1, 1.15), (r, 0.65)) if n == 4 else ((-0.1, 1.08), (r * 0.5, 0.95), (r * 0.9, 0.5)) if fine else ((-0.1, 1.1), (r * 0.8, 0.7))
    rings = [[tuple(at + way * h + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * r * k) for i in range(n)] for h, k in steps]
    q.loft(ch, FLAT, rings)


def lathe(q, ch, a, b, prof, sides=12):
    """A lathed piece. The hubs in the middle of the wheels get 16 sides, and the small brass ones become domes."""
    if sides == 10 and ch in ("Gold", "Glow"):
        sides = 16
    elif ch == "Gold" and sides in (6, 7) and len(prof) == 2:
        (_, r0), (_, r1) = prof
        prof, sides = [(0, r0), (0.6, r0 * 0.9), (1, min(r0, r1) * 0.55)], 12
    FLAT_LATHE(q, ch, a, b, prof, sides)


def collar(q, ch, c, way, r, w=0.6, sides=6):
    """The small fittings of the hoses and rams are under a pixel wide from afar, so they only show close up."""
    FLAT_COLLAR(CLOSE[0] if sides in (4, 5) and CLOSE else q, ch, c, way, r, w, sides)


def stay(q, t, a, b, w=1.0, pin_ch="Gold"):
    """The saddle of the Warlord legs, with its thin side bars and pins only close up."""
    FULL_SADDLE(q, CLOSE[0] if CLOSE else t, a, b, w, pin_ch)


def covered_lathe(q, ch, a, b, prof, sides=12):
    """For a leg whose knee wheel is a full disc: the hub of the knee drum behind it only shows close up."""
    at = Vector(a)
    behind = abs(at.y) > 3.2 and (V(at.x, 0, at.z) - KNEE).length < 0.1
    lathe(CLOSE[0] if behind and CLOSE else q, ch, a, b, prof, sides)


def god(name, paints, shine, thigh, shin, foot, covered=False):
    """`make` of the Warlord legs, with the round wheels and domed studs of the God parts in the shared pieces."""
    old = warlord.bolt, warlord.lathe, warlord.collar, warlord.saddle
    warlord.bolt, warlord.lathe, warlord.collar, warlord.saddle = bolt, covered_lathe if covered else lathe, collar, stay

    def marked(build_it):
        def both(q, t):
            t.fine = True
            CLOSE[:] = [t]
            build_it(q, t)

        return both

    try:
        return make(name, paints, shine, marked(thigh), marked(shin), marked(foot), clean=True)
    finally:
        warlord.bolt, warlord.lathe, warlord.collar, warlord.saddle = old
        CLOSE.clear()


def wing(q, t, pts, widths, thick=0.6, ch="Primary", inlay="Secondary", edge="Gold", ribs=(0.24, 0.46, 0.68), glow=True):
    """A long pointed wing blade in the side view: a thick vane with gold edges, a raised second layer with a gold spine on both
    faces, a lit slot in it and clasps across. `widths` are half widths, spread evenly from the root to the tip."""
    at = line(pts, 9)
    ws = [(w,) for w in widths]

    def sec(u):
        c, d = at(u)
        return c, d, d.cross(SIDE).normalized(), sized(ws, u)[0], thick * (1 - 0.55 * u)

    def loft(c_, u0, u1, steps, shape):
        rings = []
        for i in range(steps + 1):
            c, d, n, w, th = sec(u0 + (u1 - u0) * i / steps)
            rings.append([tuple(c + n * a * w + SIDE * (b * th + e)) for a, b, e in shape])
        q.loft(c_, FLAT, rings)

    loft(ch, 0.0, 1.0, 10, [(1, 0, 0), (0.6, 1, 0), (-0.6, 1, 0), (-1, 0, 0), (-0.6, -1, 0), (0.6, -1, 0)])
    for k in (1, -1):
        pipe(q, edge, [sec(u)[0] + sec(u)[2] * k * sec(u)[3] for u in [i / 6 for i in range(7)]], lambda u: 0.3 - 0.18 * u, 4, 1)
    for s in (1, -1):
        loft(inlay, 0.1, 0.8, 6, [(0.52, s, -s * 0.1), (0.26, s, s * 0.34), (-0.26, s, s * 0.34), (-0.52, s, -s * 0.1)][::s])
        pipe(q if glow else t, "Glow" if glow else edge, [sec(u)[0] + SIDE * s * (sec(u)[4] + 0.42) for u in (0.18, 0.34, 0.5, 0.66)], lambda u: 0.3 - 0.14 * u, 4, 1)
        for u in ribs:
            c, d, n, w, th = sec(u)
            beam(t, edge, c - n * w * 0.72 + SIDE * s * (th + 0.16), c + n * w * 0.72 + SIDE * s * (th + 0.16), 0.16, 0.22, 0.06)
            bolt(t, c + SIDE * s * (th + 0.5), SIDE * s, 0.26, edge)
    c, d = at(0.03)
    collar(q, "Hardware", c, d, max(0.8, sized(ws, 0.03)[0] * 0.75), 0.8, 8)


def shield(q, t, at, sizes, t0, t1, lift, grow=1.0, ch="Primary", panel="Secondary", edge="Gold", stems=True):
    """A plate that floats over the lit core: an arched thick shell that ends in a point, with gold edges and ridge, a raised panel
    on each cheek and two gold stems down to the core."""
    span = t1 - t0
    stations = ((0.0, 0.6, -0.1), (0.14, 1.0, 0.0), (0.52, 1.02, 0.2), (0.8, 0.66, 0.75), (1.0, 0.07, 2.0))

    def ways(f):
        c, d = at(t0 + span * f)
        return c, d, d.cross(SIDE).normalized()

    def pnt(i, u, v, more=0.0):
        f, k, up = stations[i]
        c, d, n = ways(f)
        a, b = sized(sizes, t0 + span * f)
        return c + n * (lift + up + v * b * grow * k + more) + SIDE * u * a * grow * k

    cut = ((-1.0, -0.35), (-0.8, 0.45), (-0.34, 0.85), (0.0, 1.08), (0.34, 0.85), (0.8, 0.45), (1.0, -0.35))
    q.loft(ch, FLAT, [[tuple(pnt(i, u, v)) for u, v in cut] + [tuple(pnt(i, u * 0.8, v - 0.34)) for u, v in cut[::-1]] for i in range(5)])
    for j in (0, 3, 6):
        u, v = cut[j]
        pipe(q, edge, [pnt(i, u, v, 0.08 if j == 3 else 0) for i in range(5)], 0.27 if j == 3 else 0.24, 3, 1)
    for s in (1, -1):
        rings = []
        for i in (1, 2, 3):
            rings.append([tuple(pnt(i, s * u, v, m) + SIDE * s * e) for u, v, m, e in ((0.86, 0.3, -0.2, -0.05), (0.9, 0.36, 0.0, 0.28), (0.48, 0.74, 0.3, 0.05), (0.42, 0.7, -0.1, 0))][::s])
        q.loft(panel, FLAT, rings)
        bolt(t, pnt(2, s * 0.68, 0.56, 0.36), (ways(0.55)[2] + SIDE * s * 0.7), 0.32, edge)
    c, d, n = ways(0.42)
    a, b = sized(sizes, t0 + span * 0.42)
    beam(t, edge, pnt(1, -0.62, 0.62, 0.28), pnt(1, 0.62, 0.62, 0.28), 0.2, 0.22, 0.06)
    if stems:
        for s in (-1, 1):
            foot_ = c + n * b * 0.3 + SIDE * s * a * 0.25
            top = c + n * (lift + b * grow * 0.75) + SIDE * s * a * grow * 0.4
            rod(q, "Hardware", foot_, top, 0.34, 5)
            collar(t, edge, foot_.lerp(top, 0.62), top - foot_, 0.62, 0.45, 6)


def halo(q, t, c, y, r, spokes=6, turn=0.3):
    """A gold ring with a lit ring inside it that hangs on both sides of a joint, on short spokes, with points around it."""
    for s in (1, -1):
        o = c + SIDE * s * y
        wheel(q, o, r - 0.55, r, 0.3, r - 0.95, 0.18)
        for i in range(spokes):
            a = TAU * i / spokes + turn
            w = V(math.cos(a), 0, math.sin(a))
            rod(q, "Gold", c + SIDE * s * (y - 0.5) + w * 1.2, o + w * (r - 0.6), 0.3, 4)
            pipe(q, "Gold", [o + w * (r - 0.1), o + w * (r + 1.3)], lambda u: 0.34 - 0.29 * u, 4, 1)
            bolt(t, o + w * (r - 0.28) + SIDE * s * 0.3, SIDE * s, 0.22, "Detail")


# ---------------------------------------------------------------- this leg


def shin(q, t):
    drum(q, t, KNEE, 2.9, 3.6, "Primary")
    halo(q, t, KNEE, 4.3, 4.6, 6, 0.55)
    spine(q, t, gap=3.1)
    shin_rams(q)
    # the golden core, held by hoops
    core = shell_(q, "Glow", BLADE, SIZES, 0.04, 0.97, 0.66, flare=1.04, n=8)
    for i, tt in enumerate((0.11, 0.2, 0.3, 0.4, 0.5, 0.6, 0.69, 0.79, 0.89)):
        rim(q if i % 4 == 1 else t, core, tt, 1.1, 0.34, "Gold" if i % 4 == 1 else "Detail")
    for t0, t1 in ((0.01, 0.17), (0.215, 0.375), (0.42, 0.575), (0.62, 0.765), (0.81, 0.95)):
        shield(q, t, BLADE, SIZES, t0, t1, 1.55)
    # gold bars along the core, so that it shows as a lit cage and not as one field
    for u in (-0.86, 0.86, -0.3, 0.3):
        pipe(q if abs(u) > 0.5 else t, "Gold", [core(0.05 + 0.9 * i / 5, u, 0.06)[0] for i in range(6)], 0.24, 3, 1)
    # silver clamps with a gold boss along the inner side of the core, so that the light never is one wide field
    for tt in (0.1, 0.205, 0.3, 0.405):
        c, d = BLADE(tt)
        n = d.cross(SIDE).normalized()
        a, b = sized(SIZES, tt)
        at = c - n * b * 0.43
        beam(q, "Secondary", at - d * 0.75 - n * 0.1, at + d * 0.75 - n * 0.1, a * 0.56, 0.3, 0.15)
        beam(q, "Gold", at - d * 0.3 - n * 0.5, at + d * 0.3 - n * 0.5, a * 0.24, 0.18, 0.08)
    pipe(q, "Hardware", [BLADE(u)[0] - BLADE(u)[1].cross(SIDE).normalized() * sized(SIZES, u)[1] * 0.45 for u in (0.05, 0.15, 0.25, 0.35, 0.46)], 0.5, 4, 1)
    # the crown of the blade: three gold points
    c, d = BLADE(0.02)
    for s, far in ((0, 2.4), (1, 1.6), (-1, 1.6)):
        pipe(q, "Gold", [c, c - d * far * 0.6 + SIDE * s * 1.3, c - d * far + SIDE * s * 2.0], lambda u: 0.55 - 0.48 * u, 4, 1)
    # two long side wings that lie beside the core
    for s in (1, -1):
        pts = [(-3.8, s * 5.3, 12.2), (1.6, s * 5.3, 8.0), (6.4, s * 4.4, 0.0), (10.0, s * 3.0, -8.6)]
        wing(q, t, pts[::-1], [0.5, 1.6, 1.7, 0.07], 0.42, ribs=(0.3, 0.62))
        # a stay from the spine holds each one
        for f in (0.36, 0.72):
            p = line(pts, 9)(f)[0]
            foot_ = KNEE + SHIN * max(1.0, (p - KNEE).dot(SHIN))
            rod(q, "Hardware", V(foot_.x, s * 0.8, foot_.z), p, 0.5, 6)
            collar(t, "Gold", V(foot_.x, s * 0.8, foot_.z).lerp(p, 0.6), p - V(foot_.x, s * 0.8, foot_.z), 0.78, 0.5, 6)
    for a, tt in ((KNEE + V(0.8, 0, 1.8), 0.3), (KNEE + SHIN * 7.0, 0.52), (KNEE + SHIN * 13.5, 0.73), (KNEE + SHIN * 19.5, 0.9)):
        c, d = BLADE(tt)
        saddle(q, t, a, c - d.cross(SIDE).normalized() * sized(SIZES, tt)[1] * 0.4, 0.75)
    cuff(q, t, "Secondary", "Gold")


def thigh(q, t):
    thigh_frame(q, t)
    at = line([HIP + WAY * 1.6 + RISE * 1.2, HIP + WAY * 6.4 + RISE * 1.9, HIP + WAY * 12.0 + RISE * 1.1])
    sizes = [(1.8, 1.5), (3.2, 2.7), (2.9, 2.4), (1.8, 1.5)]
    core = shell_(q, "Glow", at, sizes, 0.04, 0.95, 0.7, flare=1.04, n=2)
    for tt in (0.33, 0.66):
        rim(q, core, tt, 1.1, 0.34, "Gold")
    for t0, t1 in ((0.0, 0.3), (0.36, 0.64), (0.7, 0.96)):
        shield(q, t, at, sizes, t0, t1, 1.15)
    # the upper pair of small wings, back over the hip
    for s in (1, -1):
        a, m, b = [HIP + WAY * u + RISE * h + SIDE * s * y for u, h, y in ((11.0, -0.2, 2.9), (6.2, 0.9, 4.3), (0.8, 4.8, 5.2))]
        wing(q, t, [a, m, b], [0.5, 1.35, 1.2, 0.06], 0.38, ribs=(0.32, 0.62), glow=False)
        for f in (7.0, 10.2):
            foot_ = HIP + WAY * f
            end = line([a, m, b], 9)(1 - (f - 2) / 11)[0]
            rod(q, "Hardware", foot_ + SIDE * s * 0.8, end, 0.42, 5)


def foot(q, t):
    point(q, t, "Primary", "Secondary", "Gold", "Gold")
    for s in (1, -1):
        wheel(q, ANKLE + SIDE * s * 3.55, 2.3, 2.75, 0.22, 1.95, 0.14)


def build():
    return god("GodSpiderLeg", PAINTS, SHINE, thigh, shin, foot)
