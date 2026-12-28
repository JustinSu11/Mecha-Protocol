"""Broken Crown: a four-legged mech's leg shaped like a dead king's crown, seven tall black iron points in a jeweled ring around a splintered
ruby. One point is snapped, and its shards hang in the red light.

The shape follows the crowns with tall points of the Metropolitan Museum's medieval hall (https://www.metmuseum.org/art/collection). The leg
follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403
from parts.ForbiddenQuadLeg import (
    ANKLE, FRONT, HIP, KNEE, LONG, MESHES, RISE, SEALS, SHIN, SKY, TIP, WAY, Line, V, Xv, Yv, blend, bone, by, ccw, clouds, fine, hex_, make, moved, number, on, rect,
    shades,
)

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#1f1b20",  # black iron
    Secondary="#5b1d20",  # oxblood enamel, the velvet of the crown
    Accent="#d2a251",  # old gold
    Hardware="#0f0e12",
    Detail="#74707a",
    Glow="#ff9a8c",
)
GLOW = "#ff9a8c"
PLAIN = 10450
SHADES = shades(GLOW)
NIGHT, BLOOD, RUBY, FIRE, HOT = (hex_(c) for c in ("#2c0309", "#5e0610", "#9c0c1a", "#d8242c", "#ff9a8c"))
ROSE = clouds([BLOOD, RUBY, FIRE, FIRE, HOT], 0.6)

# A blade: two slanted faces, a flat middle for the light, and sharp edges.
BLADE = [(-1.0, -0.15), (-0.42, 0.85), (-0.3, 1.0), (0.3, 1.0), (0.42, 0.85), (1.0, -0.15)]
BROAD = [(-1.0, -0.15), (-0.7, 0.85), (-0.6, 1.0), (0.6, 1.0), (0.7, 0.85), (1.0, -0.15)]
# How far in front of the bone the middle of the crown lies.
MID = 1.86
GEM = [(-1.0, 0), (0, -0.62), (1.0, 0), (0, 0.62)]


def ray(a):
    return FRONT * math.cos(a) + Yv * math.sin(a)


def around(t, r, a):
    """A point of the crown: how far below the knee, how far from its middle, and the angle from the front."""
    return on(t, MID) + ray(a) * r


def ruby(g, f, size=1.0, tone=None, h=0.5, slim=1.0):
    """A cut stone in a gold setting."""
    k = g.k
    pts = [(x * size, y * size * slim) for x, y in GEM]
    g.prism(k, "Accent", f, [(x * 1.4, y * 1.45) for x, y in pts], h * 0.5, -0.1)
    with g.tint(tone or (lambda at: blend([RUBY, FIRE, HOT], 0.5 + noise.noise(at * 1.7)))):
        k.loft("Glow", f, [[(x, y, 0) for x, y in pts], [(x, y, h * 0.55) for x, y in pts], [(x * 0.45, y * 0.45, h) for x, y in pts]])


def ring(g, q, ch, t0, t1, prof, n=10, turn=0.0, h=MID, start=False, end=False):
    """A faceted band around the crown. Profile: (0 to 1 between t0 and t1, radius)."""
    a, b = on(t0, h), on(t1, h)
    rows = [[a.lerp(b, u) + ray(TAU * (i + 0.5) / n + turn) * r for i in range(n)] for u, r in prof]
    g.skin(q, ch, rows, start, end)


# ---------------------------------------------------------------- the crown

# Each point: angle, (how far below the knee, how far out) from the foot to the tip, and the half width at its widest.
STEP = 0.62
POINTS = [
    (-3 * STEP, [(23.0, 2.5), (14.0, 4.5), (3.0, 5.9), (-4.0, 6.5), (-8.4, 8.0)], 1.45),
    (-2 * STEP, [(23.0, 2.5), (14.0, 4.4), (3.0, 5.5), (-2.0, 6.1), (-5.2, 7.7)], 1.15),
    (-1 * STEP, [(23.0, 2.5), (14.0, 4.4), (3.0, 5.5), (-5.0, 6.2), (-9.6, 8.1)], 1.2),
    (0 * STEP, [(23.0, 2.2), (14.0, 4.7), (3.0, 5.9), (-4.5, 6.7), (-8.6, 8.9)], 1.75),
    (1 * STEP, [(23.0, 2.5), (14.0, 4.4), (3.0, 5.5), (-5.0, 6.2), (-9.4, 8.1)], 1.2),
    (2 * STEP, [(23.0, 2.5), (14.0, 4.4), (3.0, 5.5), (-2.0, 6.1), (-5.2, 7.7)], 1.2),
    (3 * STEP, [(23.0, 2.5), (14.0, 4.5), (3.0, 5.9), (-4.0, 6.5), (-8.4, 8.0)], 1.45),
]
SNAPPED = 5


def track(i):
    a, pts, _ = POINTS[i]
    return Line([around(t, r, a) for t, r in pts], out=ray(a))


def shape(i, L):
    """The width and height of a point along its length."""
    w = POINTS[i][2]
    return [(0.0, 0.62 * w, 0.7, 0.0), (0.24 * L, 0.88 * w, 0.95, 0.0), (0.55 * L, w, 1.1, 0.0), (0.8 * L, 0.8 * w, 0.95, 0.0), (L, 0.06, 0.12, 0.0)]


def point(g, i):
    """One point of the crown: a black blade in a gold edge, light in its fuller, and a ruby under its tip."""
    line = track(i)
    L = line.long
    st = shape(i, L)
    big = i == 3
    cut = BROAD if big else BLADE
    place = g.hull(line, st, cut, "Primary", thick=0.55, lip=0.15, tip=True)
    for j, (a, b) in enumerate(((0.16, 0.36), (0.42, 0.62))):
        s, half = (a + b) / 2 * L, (b - a) / 2 * L
        c = number(st, s)[0] * 0.27
        if big and j == 0:
            # The king's mark on the front.
            f = place(s, 2)
            g.rimmed(g.k, f, ccw([(-2.4, 0), (-1.7, -1.0), (1.7, -1.0), (2.4, 0), (1.7, 1.0), (-1.7, 1.0)]), 0.0, 0.16, 0.2, deep=False)
            for part_ in SEALS["crown"]:
                g.prism(g.k, "Accent", f, ccw([(x * 0.85, y * 0.68) for x, y in part_]), 0.4, -0.1)
            continue
        g.window(place(s, 2), [(-half, 0), (-half + 0.7, -c), (half - 0.7, -c), (half, 0), (half - 0.7, c), (-half + 0.7, c)], 0.0, seed=10 * i + j, sparks=5)
    ruby(g, place(0.72 * L, 2), 1.5 if big else 1.15, slim=1.0 if big else 0.8, h=0.75)
    # Gold bands that cross it between the lights.
    for u in (0.39, 0.655):
        s = u * L
        hw, hh, _ = number(st, s)
        rows = [[tuple(line(s + x, n * hh * 1.0 + 0.16, y * hw * 1.1)) for y, n in cut] + [tuple(line(s + x, -0.75, y * hw * 0.9)) for y in (0.9, -0.9)] for x in (-0.28, 0.28)]
        g.k.loft("Accent", FLAT, rows)
    # The velvet lining on its inside, with a spine.
    rows = [[tuple(line(u * L, -0.5 + n * q, y * q * number(st, u * L)[0])) for y, n in ((0.7, 0), (0, -0.5), (-0.7, 0))] for u, q in ((0.06, 1), (0.6, 1), (0.93, 0.1))]
    g.k.loft("Secondary", FLAT, rows)
    for u in (0.12, 0.28, 0.47, 0.58, 0.79):
        for y in (0, 4):
            g.nut(place(u * L, y, 0.45), 0, 0, 0, 0.13)
    g.o.loft("Accent", FLAT, [[tuple(line(u * L, number(st, u * L)[1] + n, y)) for y, n in ((-w, 0.0), (0, 0.12), (w, 0.0))] for u, w in ((0.8, 0.14), (0.95, 0.05))])
    for j in (0, 4):
        for a, b in ((0.14, 0.36), (0.43, 0.62)):
            m, half = (a + b) / 2 * L, (b - a) / 2 * L
            g.trace(place(m, j), [(-half, -0.25), (-half * 0.6, 0.2), (half * 0.6, 0.2), (half, -0.25)], 0.0)


def snapped(g, i):
    """The broken point: a stump with a molten edge, three thick shards and the tip, strung on the light that held it together."""
    k, line = g.k, track(i)
    L = line.long
    st = shape(i, L)
    end = 0.4 * L
    cut = [row for row in st if row[0] < end] + [(end, *number(st, end))]
    place = g.hull(line, cut, BLADE, "Primary", thick=0.55, lip=0.15)
    w = cut[-1][1]
    g.window(place(0.24 * L, 2), [(-2.9, 0), (-2.2, -0.32), (2.2, -0.32), (2.9, 0), (2.2, 0.32), (-2.2, 0.32)], 0.0, seed=70)
    # Teeth of the break, and the iron that still glows in it.
    for y0, y1, up in ((-1.0, -0.3, 1.5), (0.2, 1.0, 2.2)):
        a, b = y0 * w, y1 * w
        k.loft("Primary", FLAT, [[tuple(line(end - 0.3, n, y)) for y, n in ((a, -0.4), (b, -0.4), (b, 0.8), (a, 0.8))], [tuple(line(end + up, n, y)) for y, n in ((a * 0.6 + b * 0.4, -0.1), (a * 0.4 + b * 0.6, -0.1), (a * 0.4 + b * 0.6, 0.3), (a * 0.6 + b * 0.4, 0.3))]])
    with g.tint(lambda at: blend([RUBY, FIRE, HOT], 0.6 + noise.noise(at * 2))):
        k.loft("Glow", FLAT, [[tuple(line(end - 0.2, n, y * w)) for y, n in ((-0.8, -0.25), (0.8, -0.25), (0.8, 0.62), (-0.8, 0.62))], [tuple(line(end + 0.55, n, y * w)) for y, n in ((-0.55, 0), (0.55, 0), (0.55, 0.4), (-0.55, 0.4))]])
        pipe(k, "Glow", [line(s, 0.15, 0) for s in (end, 0.62 * L, 0.84 * L)], 0.3, 5, 1)
    for u, long, tilt in ((0.5, 2.3, 0.28), (0.625, 2.6, -0.3), (0.755, 1.9, 0.34)):
        c, d, out, side = line.axes(u * L)
        turn = Matrix.Rotation(tilt, 3, side) @ Matrix.Rotation(tilt * 1.2, 3, out)
        c = c + out * (0.15 + 0.5 * tilt)
        a, b, up = c - turn @ d * long / 2, c + turn @ d * long / 2, turn @ out
        wide, high = [q * 1.08 for q in number(st, u * L)[:2]]
        shard = Line([a, b], out=up, steps=1)
        at = g.hull(shard, [(0, wide, high, 0), (long, wide * 0.92, high, 0)], BLADE, "Primary", thick=0.7, lip=0.14, point=-0.55 if tilt > 0 else 0.6, back=0.6)
        g.window(at(long * 0.5, 2), rect(long * 0.62, wide * 0.42, 0.12), 0.0, seed=round(70 + u * 100), sparks=2)
        for j in (0, 4):
            g.trace(at(long * 0.5, j), [(-long * 0.3, -0.3), (0, 0.25), (long * 0.3, -0.3)], 0.0)
            g.nut(at(long * 0.5, j), 0, -0.35, 0, 0.15)
        with g.tint(lambda at: blend([RUBY, FIRE, HOT], 0.5 + noise.noise(at * 2))):
            k.loft("Glow", FLAT, [[tuple(shard(s, n, y * wide)) for y, n in ((-0.6, -0.42), (0.6, -0.42), (0.45, 0.5 * high), (-0.45, 0.5 * high))] for s in (-0.42, long + 0.42)])
    tip = [(0.84 * L, *number(st, 0.84 * L)), (0.92 * L, *number(st, 0.92 * L)), st[-1]]
    g.hull(line, tip, BLADE, "Primary", thick=0.5, lip=0.15, point=-0.7, tip=True)


def jewel(g):
    """The heart of the crown: a long ruby, splintered, dark in its depth and white-hot along its cracks, with smaller crystals on its flanks."""
    k = g.k
    dice = random.Random(4)
    n = 6
    levels = [(21.6, 1.0), (16.0, 1.75), (10.0, 2.1), (4.0, 2.2), (-2.0, 2.05), (-6.0, 1.45), (-8.6, 0.1)]
    rows = []
    for j, (t, r) in enumerate(levels):
        rows.append([on(t + dice.uniform(-0.9, 0.9) * (0 < j < 6), MID + 0.3) + ray(TAU * i / n + 0.2 * j) * r * dice.uniform(0.9, 1.08) for i in range(n)])
    # White-hot cracks all through it, and between them dark facets that each hold their own depth.
    with g.tint(lambda at: blend([RUBY, FIRE, FIRE, HOT], 0.45 + 0.7 * noise.noise(at))):
        g.skin(k, "Glow", [[p.lerp(sum(row, V((0, 0, 0))) / n, 0.14) for p in row] for row in rows], True)
    bm = k.mesh["Glow"]
    for low, top in zip(rows, rows[1:]):
        for i in range(n):
            q = [low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]]
            c = sum(q, V((0, 0, 0))) / 4
            out = (q[1] - q[0]).cross(q[3] - q[0]).normalized()
            tone = blend([NIGHT, BLOOD, RUBY], dice.random())
            with g.tint(lambda at, tone=tone: blend([tone, RUBY], max(0, noise.noise(at * 0.9)))):
                # Folded a little, so that it counts as a shape with an outside.
                v = [bm.verts.new(p.lerp(c, 0.12) + out * (0.02 if j % 2 else 0.09 * (q[1] - q[0]).length)) for j, p in enumerate(q)]
                bm.faces.new((v[0], v[1], v[2]))
                bm.faces.new((v[0], v[2], v[3]))
    # Crystals that grow out of it, up and outward.
    for t, a, long, r in ((9.0, 1.15, 4.2, 0.85), (3.4, -1.2, 4.6, 0.9), (-1.0, 0.95, 4.0, 0.85), (13.6, -1.0, 3.6, 0.75), (-2.6, -0.5, 4.2, 0.8), (5.4, 0.35, 3.8, 0.8)):
        base, way = on(t, MID + 0.3) + ray(a) * 1.2, (ray(a) * 0.62 - SHIN).normalized()
        with g.tint(lambda at, base=base, long=long: blend([NIGHT, BLOOD, RUBY, FIRE], (at - base).length / long)):
            spun(k, "Glow", base, base + way * long, [(0, r * 0.8), (0.65, r), (1, 0.04)], 5)


def circlet(g):
    """The upper ring of the crown between the points. It is torn on the side where the point broke off."""
    k = g.k
    t = 5.2
    for i in range(6):
        a0, a1 = POINTS[i][0], POINTS[i + 1][0]
        if i >= SNAPPED - 1:
            # Two torn ends.
            a0, a1 = (a0, a0 + 0.36) if i == SNAPPED - 1 else (a1 - 0.36, a1)
        mid = (a0 + a1) / 2
        torn = i >= SNAPPED - 1
        rows = []
        for u in (0.0, 0.5, 1.0):
            a = a0 + (a1 - a0) * u
            r = 5.25
            thin = 1.0 if not torn else (1 - 0.75 * u if i == SNAPPED - 1 else 0.25 + 0.75 * u)
            rows.append([tuple(around(t + x * thin, r + n, a)) for x, n in ((-0.95, -0.35), (0.95, -0.35), (0.95, 0.2), (0.6, 0.45), (-0.6, 0.45), (-0.95, 0.2))])
        k.loft("Hardware", FLAT, rows)
        edge = [[tuple(around(t + e * (1.0 if not torn else 0.6), 5.25 + n, a0 + (a1 - a0) * u)) for e, n in ((-1.15, -0.1), (1.15, -0.1), (1.15, 0.25), (-1.15, 0.25))] for u in ((0, 0.5, 1) if not torn else (0, 1))]
        k.loft("Accent", FLAT, edge)
        if not torn:
            u = ray(mid)
            f = face(around(t, 5.25 * math.cos(STEP / 4) + 0.62, mid), Yv * math.cos(mid) - FRONT * math.sin(mid), -SHIN, u)
            ruby(g, f, 0.6, h=0.42)


def cage(g):
    """Black rings that hold the ruby on the bone, and the spokes to the seven points."""
    k = g.k
    for t, grow in ((15.4, 0.9), (7.4, 1.0), (-0.6, 1.0)):
        for ch, half, r in (("Hardware", 0.55, 2.72), ("Accent", 0.2, 2.9))[: 1 if t > 15 else 2]:
            n = 8
            c = on(t, MID + 0.1)
            outer = [[c + SHIN * x + ray(TAU * (i + 0.5) / n) * q * grow for i in range(n)][::-1] for x, q in ((-half, r - 0.5), (-half, r), (half, r), (half, r - 0.5))]
            g.skin(k, ch, outer)
        for i, (a, pts, _) in enumerate(POINTS):
            line = [(p, r) for p, r in pts][::-1]
            r = number(line, t)[0]
            if t > 15 or i == SNAPPED:
                continue
            u, v = on(t, MID + 0.1) + ray(a) * 2.6 * grow, around(t, r - 0.4, a)
            k.loft("Hardware", along(u, v, SHIN), [[(x * q, y * q, z) for x, y in rect(1.1, 0.62)] for z, q in ((0, 1.15), ((v - u).length, 0.85))])


def band(g):
    """The jeweled ring above the ankle that all seven points stand in, with a small gold point between each two."""
    k = g.k
    n = 14
    turn = -math.pi / n
    ring(g, k, "Primary", 24.0, 20.7, [(0, 2.2), (0.06, 3.2), (0.94, 4.05), (1, 3.2)], n, turn, 1.5, True)
    # The neck down to the ankle.
    g.skin(k, "Hardware", [[on(t, h) + ray(TAU * (i + 0.5) / 8) * r for i in range(8)] for t, h, r in ((25.2, 0.5, 1.85), (24.6, 0.9, 2.5), (23.9, 1.4, 2.7))])
    for t, r in ((24.15, 3.25), (21.3, 3.98)):
        ring(g, k, "Accent", t, t - 0.62, [(0, r - 0.5), (0, r + 0.12), (1, r + 0.28), (1, r - 0.4)], n, turn, 1.5)
    for i in range(7):
        a = (i - 3) * TAU / 7
        c = on(22.6, 1.5) + ray(a) * 3.53
        tall = (ray(a) * 0.27 - SHIN).normalized()
        out = (ray(a) - tall * ray(a).dot(tall)).normalized()
        side = tall.cross(out)
        f = face(c + out * 0.02, side, tall, out)
        if i % 2:
            ruby(g, face(c + out * 0.02, tall, -side, out), 0.88, h=0.65, slim=1.1)
        else:
            g.window(f, rect(1.3, 1.05, 0.2), 0.0, ROSE, seed=80 + i, sparks=2)
        b = a + TAU / 14
        out = ray(b)
        lean = (out * 0.3 - SHIN).normalized()
        f = face(on(20.9, 1.5) + out * 3.95, lean, (out - lean * out.dot(lean)).normalized().cross(lean), (out - lean * out.dot(lean)).normalized())
        g.prism(k, "Accent", f, ccw([(-0.2, -0.75), (0.7, -0.6), (1.1, -0.85), (3.0, 0), (1.1, 0.85), (0.7, 0.6), (-0.2, 0.75)]), 0.4, -0.25)
        g.bolt(on(22.6, 1.5) + ray(b) * 3.55, ray(b), 0.26, "Accent")


# ---------------------------------------------------------------- the back of the shin


def gothic(w, h):
    """A pointed arch, its tip toward +x."""
    return [(-w / 2, -h / 2), (w * 0.12, -h / 2), (w * 0.36, -h * 0.3), (w / 2, 0), (w * 0.36, h * 0.3), (w * 0.12, h / 2), (-w / 2, h / 2)]


def throne(g):
    """The inside of the bend: the back of a throne with four pointed windows, one great ram and two feed hoses."""
    k, o = g.k, g.o
    bone(g, on(1.5), on(23.2))
    line = Line([on(23.2, -1.0), on(4.0, -1.0)], out=-FRONT, steps=1)
    L = line.long
    n = 4
    step = L / n
    for i in range(n):
        a, b = i * step + 0.25, (i + 1) * step - 0.25
        w = 1.75 + 0.13 * i
        place = g.hull(line, [(a, w, 0.95, 0.0), (b, w + 0.1, 1.0, 0.0)], [(-1.0, -0.6), (-0.94, 0.35), (-0.72, 1.0), (0.72, 1.0), (0.94, 0.35), (1.0, -0.6)], thick=0.3, lip=0.16)
        f = place((a + b) / 2, 2)
        g.window(f, gothic(3.4, 1.7), 0.0, seed=90 + i, sparks=4)
        g.prism(o, "Accent", f, rect(3.0, 0.16), 0.3)
        for s in (0, 4):
            q = place((a + b) / 2, s)
            g.prism(o, "Detail", q, rect(2.6, 0.5), 0.12)
            for x in (-1.7, 1.7):
                g.nut(q, x, 0, 0, 0.16)
    ra, rb = on(3.0, -4.6), on(17.4, -4.4)
    for e, m in ((ra, 1.0), (rb, 1.0)):
        for s in (-1, 1):
            k.slab("Hardware", face(e + Yv * s * 1.62 + FRONT * 1.6, SHIN, FRONT, Yv * s), ccw([(-1.1, 2.4), (1.1, 2.4), (0.95, -1.9), (0.4, -2.5), (-0.4, -2.5), (-0.95, -1.9)]), 0.6, 0.1)
            g.bolt(e + Yv * s * 2.22, Yv * s, 0.55, "Accent", k)
    g.ram(ra, rb, 1.05)
    for s in (-1, 1):
        g.hose([on(2.0, 0.6, s * 2.7), on(6.5, -0.5, s * 2.9), on(14.5, -0.7, s * 2.7), on(20.8, -0.4, s * 2.3)], 0.38, 3.6, lambda q: on((q - KNEE).dot(SHIN), -0.4, q.y * 0.4))
    g.prism(k, "Hardware", face(on(21.2, -1.3), SHIN, Yv, FRONT), rect(1.4, 5.6), 1.7)


def shin(g):
    g.barrel(KNEE, 2.7, 3.2, 8)
    throne(g)
    jewel(g)
    cage(g)
    for i in range(7):
        (snapped if i == SNAPPED else point)(g, i)
    circlet(g)
    band(g)


# ---------------------------------------------------------------- the thigh


def flank(g, s):
    """The side of the thigh: a black plate with pointed windows that forks around the knee."""
    k = g.k
    y = 3.3
    f = face(by(0, 0, s * y), WAY, RISE, Yv * s)
    m = 1 if (f.to_3x3() @ V((1, 0, 0))).dot(WAY) > 0 else -1
    turn = lambda pts: ccw([(a * m, b) for a, b in pts])
    g.trimmed(f, turn([(1.8, -2.9), (4.8, -3.1), (8.0, -1.9), (15.0, -1.7), (17.6, -2.4), (20.2, -2.1), (21.6, -0.6), (21.6, 0.8), (20.2, 2.2), (17.4, 2.3), (15.0, 1.3), (8.0, 1.5), (4.8, 1.6), (1.4, 0.8), (1.2, -1.8)]), 0.8, 0.16, c=0.2)
    up = moved(f, 0, 0, 0.78)
    for i, a in enumerate((8.1, 11.2, 14.2)):
        w = [(x * m + a * m, y_ - 0.2) for x, y_ in gothic(2.3, 1.7)]
        g.window(up, ccw(w), 0.0, seed=100 + i, sparks=3)
        if i < 2:
            ruby(g, moved(up, (a + 1.65) * m, -0.2, 0.0, math.pi / 2), 0.5, h=0.35)
    g.trace(up, [(6.6 * m, 1.05), (15.0 * m, 0.95), (16.6 * m, 1.5)], 0.0)
    g.trace(up, [(6.0 * m, -2.1), (8.2 * m, -1.45), (15.2 * m, -1.35), (16.6 * m, -1.8)], 0.0)
    ruby(g, moved(up, 16.9 * m, -0.05, 0.0), 0.95, h=0.45, slim=1.1)
    for a, b in ((2.2, 0.3), (5.2, 1.1), (17.0, 1.7), (17.0, -1.8), (6.0, -2.0)):
        g.nut(up, a * m, b, 0.0, 0.18)
    # The hub of the hip, with a small crown around it.
    e = by(3.6, -1.1, s * (y + 0.74))
    g.eye(e, s, 1.7, sides=8)
    for i in range(8):
        a = TAU * i / 8
        u = WAY * math.cos(a) + RISE * math.sin(a)
        v = Yv.cross(u) * s
        g.prism(k, "Accent", face(e + u * 1.5, u, v, Yv * s), ccw([(0, -0.55), (1.15, 0), (0, 0.55)]), 0.3, -0.05)
    g.eye(by(LONG, 0, s * (y + 0.74)), s, 1.9, sides=8)


def fin(g, i):
    """One point of the smaller crown on the thigh, a claw swept back toward the hip, with gold edges and light in its flanks."""
    k = g.k
    t = 7.4 + 3.95 * i
    grow = (0.9, 1.1, 1.05)[i]
    line = Line([by(t, 1.4), by(t - 0.3, 3.6 * grow), by(t - 1.6, 5.8 * grow), by(t - 4.2, 7.4 * grow)], out=(WAY + RISE * 0.6).normalized())
    L = line.long
    table = [(0.0, 1.0), (0.36, 0.98), (0.7, 0.62), (1.0, 0.03)]
    body = [(0, 1.5), (0.95, 0.5), (0.8, -0.95), (0, -1.35), (-0.8, -0.95), (-0.95, 0.5)]
    k.loft("Primary", FLAT, [[tuple(line(u * L, n * q, y * q)) for y, n in body] for u, q in table])
    for edge in ([(0.4, 1.12), (0, 1.8), (-0.4, 1.12)], [(-0.42, -1.12), (0, -1.65), (0.42, -1.12)]):
        k.loft("Accent", FLAT, [[tuple(line(u * L, n * q, y * q)) for y, n in edge] for u, q in table])
    for s in (-1, 1):
        rows = [(0.2, 0.05), (0.3, 1.0), (0.62, 0.74), (0.86, 0.05)]
        for ch, wide, up in (("Accent", 0.5, 0.05), ("Glow", 0.3, 0.13)):
            pts = []
            for side in (-1, 1):
                for u, q in rows if side < 0 else rows[::-1]:
                    p = number(table, u)[0]
                    pts.append(line(u * L, (-0.22 + side * wide * q) * p, s * (0.875 * p + up + 0.03)))
            with g.tint(ROSE):
                bm = k.mesh[ch]
                bm.faces.new([bm.verts.new(p) for p in (pts if s < 0 else pts[::-1])])
    spun(k, "Accent", by(t, 1.9), by(t, 2.75), [(0, 1.75), (1, 1.5)], 6)


def thigh(g):
    k, o = g.k, g.o
    bearing(g)
    g.barrel(by(3.6, -1.1), 2.4, 3.2, 8)
    bone(g, by(2.6), by(LONG - 2.9), 1.7, 1.4)
    for s in (-1, 1):
        flank(g, s)
        for t in (7.0, 15.4):
            g.bar(by(t, -0.4, s * 1.2), by(t, -0.4, s * 3.4), 0.7)
    # Red light under three black plates that overlap like the neck of a suit of armor, each with a point of the small crown.
    line = Line([by(0, 0.2), by(LONG, 0.9)], side=(0, -1, 0))
    with g.tint(lambda at: blend([NIGHT, BLOOD, RUBY, FIRE], 0.5 + noise.noise(at * 0.7))):
        k.loft("Glow", FLAT, [[tuple(line(t, n, y)) for y, n in ((0.8, 1.9), (2.7, 1.0), (2.9, -0.4), (-2.9, -0.4), (-2.7, 1.0), (-0.8, 1.9))] for t in (4.0, 16.2)])
    for i in range(3):
        t0, t1 = 3.6 + 4.35 * i, 7.3 + 4.35 * i
        w = 3.5 - 0.05 * i
        place = g.hull(line, [(t0, w - 0.1, 1.7, 0.7), ((t0 + t1) / 2, w, 1.85, 0.8), (t1, w, 1.9, 0.85)], point=-0.6, back=0.9, thick=0.5)
        mid = (t0 + t1) / 2
        for j in (1, 3):
            f = place(mid, j)
            g.window(f, [(-1.2, -0.45), (0.7, -0.45), (1.3, 0), (0.7, 0.45), (-1.2, 0.45)], 0.0, seed=110 + 3 * i + j, sparks=2)
            for x in (-1.55, 1.6):
                g.nut(f, x, 0, 0, 0.16)
        fin(g, i)
    # One great ram and two hoses below.
    a, b = by(4.4, -4.3), by(LONG - 2.6, -4.0)
    for e in (a, b):
        for s in (-1, 1):
            k.slab("Hardware", face(e + Yv * s * 1.35 + RISE * 1.4, WAY, RISE, Yv * s), ccw([(-1.1, 2.4), (1.1, 2.4), (0.95, -1.6), (0.4, -2.3), (-0.4, -2.3), (-0.95, -1.6)]), 0.6, 0.1)
            g.bolt(e + Yv * s * 1.95, Yv * s, 0.55, "Accent", k)
    g.ram(a, b, 1.0)
    for s in (-1, 1):
        g.hose([by(4.6, -1.6, s * 2.3), by(8.0, -2.9, s * 2.5), by(12.0, -2.8, s * 2.5), by(LONG - 3.6, -1.5, s * 2.2)], 0.38, 3.4, lambda q: by((q - HIP).dot(WAY), -0.8, q.y * 0.4))


def bearing(g):
    """The round black bearing on the mech. In its middle a gold crown lies around a ruby."""
    k, o = g.k, g.o
    prof = [(0.5, 1.6), (0.5, 2.9), (0.02, 3.0), (0.02, 3.2), (0.32, 3.3), (0.32, 4.0), (0.02, 4.1), (0.02, 4.5), (1.5, 4.6), (3.0, 3.4)]
    g.skin(k, "Hardware", [[HIP + V((x, math.cos(TAU * i / 13) * r, math.sin(TAU * i / 13) * r)) for i in range(13)] for x, r in prof])
    g.husk(k, "Accent", HIP + Xv * 0.62, HIP + Xv * 1.22, [(0, 4.4), (0, 4.8), (1, 4.8), (1, 4.4)], 13)
    with g.tint(lambda at: blend([HOT, FIRE, RUBY, BLOOD], (at - HIP).length / 2.9)):
        g.skin(k, "Glow", [[HIP + V((x, math.cos(TAU * i / 7 + q) * r, math.sin(TAU * i / 7 + q) * r)) for i in range(7)][::-1] for x, r, q in ((0.55, 2.7, 0), (0.35, 1.3, 0.22), (0.12, 0.6, 0))], end=True)
    for i in range(7):
        a = TAU * i / 7
        u = V((0, math.cos(a), math.sin(a)))
        g.prism(k, "Accent", face(HIP + Xv * 0.45 + u * 2.95, -u, u.cross(-Xv) * -1, -Xv), ccw([(-0.1, -0.75), (0.35, -0.7), (1.7, 0), (0.35, 0.7), (-0.1, 0.75)]), 0.32)
        g.husk(o, "Detail", HIP + Xv * 0.4 + u * 3.65, HIP + Xv * 0.04 + u * 3.65, [(0, 0.38), (1, 0.3)], 6, end=True)
    for i in range(10):
        # Crown points on the back of the bearing.
        u = V((0, math.cos(TAU * i / 10), math.sin(TAU * i / 10)))
        way, up = (Xv * 1.5 - u * 1.3).normalized(), (Xv * 1.3 + u * 1.5).normalized()
        g.prism(o, "Accent", face(HIP + Xv * 1.72 + u * 4.28, way, up.cross(way), up), ccw([(-0.2, -0.5), (0.45, -0.42), (1.4, 0), (0.45, 0.42), (-0.2, 0.5)]), 0.24, -0.05)
    for i in range(21):
        u = V((0, math.cos(TAU * i / 21), math.sin(TAU * i / 21)))
        o.slab("Accent", face(HIP + Xv * 0.92 + u * 4.74, Xv.cross(u), Xv, u), rect(0.5, 0.42, 0.08), 0.2, 0.04)
        if i % 3:
            g.bolt(HIP + Xv * 0.32 + u * 3.65, -Xv, 0.15, "Accent")


# ---------------------------------------------------------------- the foot


def foot(g):
    """The point of a black sword that comes out of an upturned crown, with red light in its fuller."""
    k, o = g.k, g.o
    g.barrel(ANKLE, 1.9, 2.5, 8)
    for s in (-1, 1):
        g.eye(ANKLE + Yv * s * 2.5, s, 1.75, sides=8)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    at = lambda t, x=0.0, y=0.0: ANKLE + d * t + out * x + Yv * y
    long = (TIP - ANKLE).length
    # The sword: broad seen from the side, with a ridge and honed gold edges.
    rows = [(1.0, 1.5, 1.45), (2.6, 2.05, 1.6), (4.4, 1.75, 1.35), (6.6, 0.95, 0.8), (long, 0.06, 0.06)]
    k.loft("Primary", FLAT, [[tuple(at(t, x * w, y * h)) for x, y in ((1, 0.12), (0.3, 1), (-0.3, 1), (-1, 0.12), (-1, -0.12), (-0.3, -1), (0.3, -1), (1, -0.12))] for t, w, h in rows])
    for s in (-1, 1):
        k.loft("Accent", FLAT, [[tuple(at(t, s * (w - 0.18), 0.2 * q)), tuple(at(t, s * (w + 0.2 * q), 0)), tuple(at(t, s * (w - 0.18), -0.2 * q))] for t, w, h, q in [(2.6, 2.05, 0, 1), (4.4, 1.75, 0, 1), (6.6, 0.95, 0, 1), (long - 0.1, 0.1, 0, 0.3)]])
        a, b = at(3.2, 0, s * 1.52), at(6.4, 0, s * 0.86)
        way = (b - a).normalized()
        n = (Yv * s - way * way.dot(Yv * s)).normalized()
        g.window(face(a.lerp(b, 0.5), way, n.cross(way), n), ccw([(-1.5, -0.42), (0.9, -0.24), (1.7, 0), (0.9, 0.24), (-1.5, 0.42)]), 0.0, seed=120 + s, sparks=3)
    # The upturned crown: a black ring with gold lips and points that reach down over the blade.
    n = 8
    line = lambda t, r: [at(t) + (out * math.cos(TAU * (i + 0.5) / n) + Yv * math.sin(TAU * (i + 0.5) / n)) * r for i in range(n)]
    g.skin(k, "Primary", [line(1.1, 1.4), line(1.2, 2.2), line(2.4, 2.45), line(2.5, 1.4)])
    for t, r in ((1.15, 2.2), (2.1, 2.42)):
        g.skin(k, "Accent", [line(t, r - 0.4), line(t, r + 0.12), line(t + 0.36, r + 0.18), line(t + 0.36, r - 0.4)])
    for i in range(n):
        a = TAU * i / n
        u = out * math.cos(a) + Yv * math.sin(a)
        lean = (d - u * 0.18).normalized()
        w = (u - lean * u.dot(lean)).normalized()
        big = 1.0 if i % 2 == 0 else 0.7
        g.prism(k if i % 2 == 0 else o, "Accent", face(at(2.35) + u * 2.2, lean, w.cross(lean), w), ccw([(0, -0.62), (0.5, -0.55), (1.9 * big, 0), (0.5, 0.55), (0, 0.62)]), 0.3)
        if i % 2 == 0:
            g.bolt(at(1.85) + u * 2.18, u, 0.3, "Detail")


def build():
    SKY[:] = ROSE, HOT, NIGHT
    return make("ForbiddenQuadLeg2", PAINTS, MESHES, thigh, shin, foot)
