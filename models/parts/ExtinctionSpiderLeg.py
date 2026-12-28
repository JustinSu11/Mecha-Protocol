"""Last Swarm: a spider leg whose hooked blade is five great amber scarabs that float off a green core, climbing one over the other, with bone thorns and a swarm that flies around it.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The small pieces come from the Warlord and Cataclysm spider legs. The other two Extinction spider legs use `wing`,
`glow_core`, `cloudy` and `inside`."""

from kit.remake import *  # noqa: F403
from parts.CataclysmSpiderLeg import bone, crack, frame_
from parts.WarlordSpiderLeg import (ANKLE, HIP, KNEE, MESHES, RISE, SHIN, SIDE, TIP, V, WAY, beam, bolt, collar, cuff, drum, lathe,
    line, make, point, rim, rod, saddle, shell_, shin_rams, sized, spike, studs)

GRADE = "Extinction"
PAINTS = dict(
    Primary="#c57a1c",  # old amber
    Secondary="#3d2a22",  # dark husk
    Gold="#a9824a",  # worn bronze
    Ivory="#e4d3a4",  # old bone
    Hardware="#141416",
    Detail="#767a7e",
    Glow="#2fd868",
)
GLOW = "#2fd868"
PLAIN = 9000
SHINE = dict(Primary=(0.55, 0.25), Secondary=(0.4, 0.5), Gold=(0.85, 0.36), Ivory=(0.0, 0.5), Hardware=(0.55, 0.38), Detail=(0.85, 0.36))


def cloudy(glow, steps):
    """Cloudy dark and bright zones in the core, so that it is not one flat lamp."""

    def shown(at):
        q = Vector(at)
        return steps, 0.62 + 0.5 * noise.noise(q * 0.5) + 0.35 * noise.noise(q * 1.3 + Vector((3.1, 1.7, 5.2)))

    return {f"Glow.{cap}": lit(glow, shown) for cap in ("Thigh", "Shin", "Foot")}


SHADES = cloudy(GLOW, [(0.0, 0.1, 0.03), (0.01, 0.3, 0.07), (0.03, 0.62, 0.14), (0.12, 0.92, 0.28), (0.55, 1.0, 0.6)])


# ---------------------------------------------------------------- pieces that the Extinction spider legs share


def ways(at, t):
    """A point of a path, the way along it and the way out from the leg there."""
    c, d = at(t)
    return c, d, d.cross(SIDE).normalized()


def wing(q, at, t0, t1, s, angles, sizes, thick=0.55, ch="Primary", edge="Gold", flare=(0.82, 1.0, 1.08, 1.2), r=0.24):
    """A curved plate that floats off the core: `angles` are (from, to) in degrees around the path for each station, 0 is straight
    out and 90 is the flank on side s. `sizes` are (in the side view, across) half widths of its inner face along the path."""
    n_ = len(angles) - 1

    def point_(u, deg, more):
        t = t0 + (t1 - t0) * u
        c, d, nn = ways(at, t)
        a, b = sized(sizes, t)
        k = sized([(f,) for f in flare], u)[0]
        w = math.radians(deg)
        return c + nn * math.cos(w) * (a * k + more) + SIDE * s * math.sin(w) * (b * k + more)

    rings = []
    for i, (lo, hi) in enumerate(angles):
        u = i / n_
        out = [point_(u, lo + (hi - lo) * j / 4, thick) for j in range(5)]
        back = [point_(u, lo + (hi - lo) * j / 4, 0.0) for j in range(4, -1, -1)]
        ring_ = out + back
        rings.append([tuple(p) for p in (ring_ if s > 0 else ring_[::-1])])
    q.loft(ch, FLAT, rings)
    if edge:
        for side in (0, 1):
            pipe(q, edge, [point_(i / n_, angles[i][side], thick * 0.7) for i in range(n_ + 1)], r, 3, 1)

    def on(u, f, more=0.0):
        x = u * n_
        i = min(int(x), n_ - 1)
        lo = angles[i][0] + (angles[i + 1][0] - angles[i][0]) * (x - i)
        hi = angles[i][1] + (angles[i + 1][1] - angles[i][1]) * (x - i)
        p = point_(u, lo + (hi - lo) * f, thick + more)
        return p, (p - at(t0 + (t1 - t0) * u)[0]).normalized()

    return on


def glow_core(q, at, sizes, t0=0.02, t1=0.98, hoops=(), bars=(125,), n=6):
    """The hot core along a path, caged by dark hoops and four bronze bars."""
    place = shell_(q, "Glow", at, sizes, t0, t1, 1.0, flare=1.04, n=n)
    for i, tt in enumerate(hoops):
        c, d, nn = ways(at, tt)
        a, b = sized(sizes, tt)
        r = max(a, b) * 1.3
        collar(q, "Secondary", c, d, r, 0.85, 8)
        lathe(q, "Gold", c - nn * r * 0.8, c - nn * (r + 0.4), [(0, 0.62), (1, 0.45)], 4)
    for s in (1, -1):
        for deg in bars:
            w = math.radians(deg)
            pts = []
            for i in range(6):
                c, d, nn = ways(at, t0 + (t1 - t0) * i / 5)
                a, b = sized(sizes, t0 + (t1 - t0) * i / 5)
                pts.append(c + nn * math.cos(w) * a * 1.02 + SIDE * s * math.sin(w) * b * 1.02)
            pipe(q, "Gold", pts, 0.24, 3, 1)


def fly(q, at, way, up, size, body="Primary", wings="Ivory"):
    """One of the swarm: an amber body, a dark head with two horns and two raised bone wings."""
    at, way, up = Vector(at), Vector(way).normalized(), Vector(up)
    up = (up - way * up.dot(way)).normalized()
    side = way.cross(up)
    rings = []
    for x, w, h in ((-1.25, 0.08, 0.06), (-0.75, 0.5, 0.34), (0.05, 0.56, 0.45), (0.5, 0.36, 0.3)):
        c = at + way * x * size
        rings.append([tuple(c + side * w * size * a + up * h * size * b) for a, b in ((-1, 0), (-0.5, 0.9), (0.5, 0.9), (1, 0), (0, -0.7))])
    q.loft(body, FLAT, rings)
    lathe(q, "Hardware", at + way * 0.45 * size, at + way * 1.0 * size, [(0, 0.34 * size), (1, 0.18 * size)], 5)
    for k in (1, -1):
        pipe(q, "Gold", [at + way * size * 0.9 + side * k * size * 0.15, at + way * size * 1.55 + side * k * size * 0.45], 0.13 * size, 3, 1)
        root = at + up * size * 0.35 + side * k * size * 0.25
        a = root + side * k * size * 1.5 + up * size * 0.7 - way * size * 0.35
        b = root + side * k * size * 0.95 + up * size * 0.45 - way * size * 1.45
        lift = up * 0.3
        q.loft(wings, FLAT, [[tuple(p) for p in (root + way * size * 0.35, a, b, root - way * size * 0.45)],
                             [tuple(p + lift) for p in (root + way * size * 0.35, a, b, root - way * size * 0.45)]])


def band(q, ch, on, u0, u1, fs, high=0.45):
    """A raised stripe across a curved plate. `on` is what `wing` gives back, `fs` the places across it."""
    q.loft(ch, FLAT, [[tuple(on(u, f, h)[0]) for u, h in ((u0, -0.2), (u0, high), (u1, high), (u1, -0.2))] for f in fs])


def inside(*nodes):
    """Draws in what reaches past the outer side or the top of the block. Without this the whole part would be squeezed, the
    bearing would float off its mount and the joints would move."""
    points = [v for q in nodes for mesh in q.mesh.values() for v in mesh.verts]
    for axis, start in ((0, TIP.x), (2, 17.5)):
        far = max(v.co[axis] for v in points)
        for v in points:
            if v.co[axis] > start:
                v.co[axis] = start + (v.co[axis] - start) * min(1.0, (19.98 - start if axis else 0.98) / (far - start))


# ---------------------------------------------------------------- this leg


BLADE = line([(-1.2, 14.6), (2.4, 12.6), (5.8, 8.0), (8.3, 2.4), (10.1, -3.4), (11.5, -9.4)], 8)
SIZES = [(1.5, 1.6), (2.6, 2.7), (3.0, 3.2), (2.8, 3.0), (2.3, 2.5), (1.6, 1.8)]
CORE = [(a * 0.62, b * 0.62) for a, b in SIZES]
# The wing case of a scarab: narrow at the neck, deep in the middle, a pointed lifted end.
CASE = [(9, 66), (7, 112), (10, 126), (30, 52)]


def scarab(q, t, at, sizes, t0, t1, thorn=0.0):
    """A great scarab that floats on the core: two wing cases that stand a little open, a neck shield and a head with a horn."""
    span = t1 - t0
    cases = {}
    for s in (1, -1):
        on = cases[s] = wing(q, at, t0 + span * 0.24, t1 + span * 0.04, s, CASE, sizes, 0.6, "Primary")
        # two dark stripes of a bee, so that no case is one bare amber curve
        for u0, u1 in ((0.19, 0.29), (0.67, 0.76)):
            band(q, "Secondary", on, u0, u1, (0.0, 0.25, 0.5, 0.75, 1.0))
        # a raised rib down each case, and pits with a green light
        pipe(q if s > 0 else t, "Gold", [on(u, 0.42, 0.02)[0] for u in (0.05, 0.45, 0.8)], lambda u: 0.3 - 0.14 * u, 3, 1)
        plate = [(a_ + 0.55, b_ + 0.55) for a_, b_ in sizes]
        wing(q, at, t0 + span * 0.42, t0 + span * 0.84, s, [(54, 88), (50, 104), (58, 80)], plate, 0.3, "Secondary", None,
             (1.0, 1.05, 1.11))
        for u, f, r, to in ((0.47, 0.6, 0.66, q), (0.44, 0.17, 0.36, t)):
            p, out = on(u, f, 0.2 if to is q else -0.1)
            lathe(to, "Hardware", p, p + out * 0.36, [(0, r), (1, r * 0.82)], 5)
            lathe(to, "Glow", p + out * 0.3, p + out * 0.52, [(0, r * 0.55), (1, r * 0.3)], 5)
        for u, f in ((0.12, 0.2), (0.14, 0.82), (0.72, 0.62), (0.78, 0.22)):
            p, out = on(u, f, 0.0)
            bolt(t, p, out, 0.24, "Gold")
        # a split worn into the case
        pipe(t, "Hardware", [on(u, f, 0.04)[0] for u, f in ((0.45, 1.0), (0.54, 0.86), (0.5, 0.74), (0.66, 0.6))], 0.13, 3, 1)
        # the stay that holds it off the core
        for u in (0.45,):
            p, out = on(u, 0.5, -0.5)
            c = at(t0 + span * (0.24 + 0.76 * u))[0]
            rod(q, "Detail", c, p, 0.34, 5)
        # a jointed leg of the scarab that hugs the core
        a = on(0.22, 1.0, -0.3)[0]
        c, d, nn = ways(at, t0 + span * 0.55)
        half = sized(sizes, t0 + span * 0.55)
        knee_ = c - nn * half[0] * 0.55 + SIDE * s * half[1] * 1.2
        pipe(t, "Secondary", [a, knee_, c - nn * half[0] * 1.0 + d * span * 3 + SIDE * s * half[1] * 0.6], lambda u: (0.42, 0.36, 0.12)[round(u * 2)], 4, 1)
    # the neck shield and the head
    wing(q, at, t0 + span * 0.02, t0 + span * 0.25, 1, [(-64, 64), (-76, 76), (-60, 60)], sizes, 0.75, "Secondary", None, (0.82, 1.02, 0.96))
    c, d, nn = ways(at, t0 + span * 0.1)
    a = sized(sizes, t0 + span * 0.1)[0]
    head = c + nn * (a * 0.9 + 0.55)
    lathe(q, "Secondary", head + d * 0.9, head - d * 0.7, [(0, 1.0), (0.5, 1.0), (1, 0.55)], 6)
    for s in (1, -1):
        spot = head - d * 0.15 + SIDE * s * 0.85 + nn * 0.25
        lathe(t, "Glow", spot, spot + (nn + SIDE * s).normalized() * 0.5, [(0, 0.34), (1, 0.18)], 5)
    if thorn:
        way = (nn * 0.75 - d * 0.85).normalized()
        root = head + nn * 0.3 - d * 0.3
        pipe(q, "Ivory", [root, root + way * thorn * 0.55 + nn * thorn * 0.06, root + way * thorn - d * thorn * 0.16],
             lambda u: (0.72, 0.46, 0.06)[round(u * 2)], 5, 1)
        collar(q, "Hardware", root + way * 0.3, way, 0.98, 0.6, 7)
    return cases


def swarm(q, cases):
    """Four of the swarm that have settled on the cases."""
    for i, s, u, f, size in ((0, 1, 0.45, 0.2, 1.2), (1, -1, 0.5, 0.3, 1.25), (2, 1, 0.5, 0.25, 1.1), (3, -1, 0.45, 0.2, 1.0)):
        p, out = cases[i][s](u, f, 0.3 * size)
        way = cases[i][s](u - 0.3, f, 0.3 * size)[0] - p
        fly(q, p, way, out, size, "Hardware")
        way = way.normalized()
        for x in (-0.55, 0.05):  # the amber rings of a bee
            collar(q, "Primary", p + way * x * size, way, 0.62 * size, 0.24 * size, 6)


def thigh(q, t):
    frame_(q, t)
    at = line([HIP + WAY * 2.2 + RISE * 1.0, HIP + WAY * 6.8 + RISE * 2.0, HIP + WAY * 12.0 + RISE * 1.0])
    sizes = [(1.6, 2.2), (2.5, 3.3), (1.6, 2.2)]
    glow_core(q, at, [(a * 0.75, b * 0.66) for a, b in sizes], 0.04, 0.96, (0.34, 0.67))
    for i, (t0, t1) in enumerate(((0.0, 0.34), (0.33, 0.68), (0.66, 1.0))):
        for s in (1, -1):
            on = wing(q, at, t0 + 0.01, t1 + 0.02, s, CASE, sizes, 0.55, "Primary" if i != 1 else "Secondary")
            pipe(t, "Gold", [on(u, 0.42, 0.02)[0] for u in (0.05, 0.5, 0.85)], lambda u: 0.26 - 0.1 * u, 3, 1)
            if i != 1:
                band(q, "Secondary", on, 0.16, 0.25, (0.0, 0.25, 0.5, 0.75, 1.0), 0.35)
            for u, f in ((0.34, 0.74), (0.6, 0.7)):
                p, out = on(u, f, -0.1)
                to = q if u < 0.5 else t
                lathe(to, "Hardware", p, p + out * 0.3, [(0, 0.5), (1, 0.4)], 5)
                lathe(to, "Glow", p + out * 0.25, p + out * 0.45, [(0, 0.26), (1, 0.14)], 4)
            for u, f in ((0.12, 0.2), (0.14, 0.82), (0.75, 0.3)):
                p, out = on(u, f, 0.0)
                bolt(t, p, out, 0.22, "Gold")
            p, out = on(0.5, 0.5, -0.5)
            rod(t, "Detail", at((t0 + t1) / 2)[0], p, 0.34, 5)
        c, d, nn = ways(at, t0 + 0.1)
        a = sized(sizes, t0 + 0.1)[0]
        spike(q, "Ivory", c + nn * (a * 0.9 + 0.3), nn * 0.85 - d * 0.55, 1.9, 0.52, 5)
        lathe(q, "Secondary", c + nn * a * 0.7 + d * 0.8, c + nn * a * 0.7 - d * 0.8, [(0, 0.8), (0.5, 1.15), (1, 0.6)], 6)
    for u in (0.25, 0.75):
        a = HIP + WAY * (13.6 * u)
        saddle(q, t, a, at(u)[0], 0.7)
    for u in (0.1, 0.3, 0.5, 0.7, 0.9):  # husk ribs under the thigh core
        c, d, nn = ways(at, u)
        b = sized(sizes, u)[1]
        a = sized(sizes, u)[0]
        beam(t, "Secondary", c - nn * a * 0.8 - d * 0.3, c - nn * a * 0.8 + d * 0.3, b * 0.6, 0.35)


def hive(q, t):
    """The knee drum carries a comb of seven cells on each face, some of them lit."""
    drum(q, t, KNEE, 3.0, 3.8, "Secondary")
    for s in (1, -1):
        face_ = KNEE + SIDE * s * 4.55
        for i in range(7):
            w = TAU * i / 6
            c = face_ + (V(math.cos(w), 0, math.sin(w)) * 1.45 if i < 6 else V(0, 0, 0))
            lathe(q, "Gold", c - SIDE * s * 0.35, c + SIDE * s * (0.55 if i == 6 else 0.3), [(0, 0.82), (1, 0.74)], 6)
            top = 0.56 if i == 6 else 0.31
            lathe(q, "Glow" if i % 2 == 0 else "Hardware", c + SIDE * s * top, c + SIDE * s * (top + 0.2), [(0, 0.54), (1, 0.42)], 6)


def shin(q, t):
    hive(q, t)
    bone(q, t)
    shin_rams(q)
    for a, tt in ((KNEE + V(0.2, 0, 0.6), 0.14), (KNEE + SHIN * 6.5, 0.42), (KNEE + SHIN * 13.0, 0.66)):
        saddle(q, t, a, BLADE(tt)[0], 0.8)
    glow_core(q, BLADE, CORE, 0.01, 0.99, (0.16, 0.34, 0.52, 0.7, 0.86), ())
    cases = [scarab(q, t, BLADE, SIZES, t0, t1, thorn) for t0, t1, thorn in ((0.0, 0.25, 4.4), (0.23, 0.49, 4.0), (0.47, 0.71, 3.5), (0.69, 0.89, 2.8))]
    # the last one is a small one over the ankle
    for s in (1, -1):
        wing(q, BLADE, 0.9, 1.0, s, CASE, SIZES, 0.5, "Primary")
    cuff(q, t, "Secondary")
    swarm(q, cases)
    inside(q, t)


def foot(q, t):
    point(q, t, "Secondary", "Primary")
    inside(q, t)


def build():
    return make("ExtinctionSpiderLeg", PAINTS, SHINE, thigh, shin, foot, clean=True)
