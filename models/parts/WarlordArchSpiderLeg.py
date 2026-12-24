"""War Spider: an arched spider leg in lacquered wine red over black, with a spider's eyes and fangs under its high knee.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The other two Warlord arched legs use the small pieces of this one. The shapes of a leg are built low and clean into `keep`
nodes, so that the far model is the whole model; rivets, wires and ribs that only show close up are in `trim` nodes."""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PLAIN = 10400
PAINTS = dict(
    Primary="#8a2038",  # wine red lacquer
    Secondary="#37303a",  # black lacquer
    Accent="#d4a843",  # brass
    Gold="#d4a843",
    Hardware="#141519",
    Detail="#777c86",
    Glow="#ff2f62",
)
GLOW = "#ff2f62"


def meshes():
    out = {}
    for node in ("thigh", "shin", "foot"):
        cap = node.title()
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Gold", "Ivory")),
            ("Detail", ("Detail", "Hardware", "Rock")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return out


MESHES = meshes()

V = Vector
SIDE = V((0, 1, 0))


def P(x, z, y=0.0):
    """A point in the side view of the leg."""
    return V((x, y, z))


HIP, KNEE, ANKLE, TIP = P(-15, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)
CLIMB = (KNEE - HIP).normalized()
CROWN = V((-CLIMB.z, 0, CLIMB.x))
FALL = (ANKLE - KNEE).normalized()
FRONT = V((-FALL.z, 0, FALL.x))


def th(t, h=0.0, y=0.0):
    """t studs from the hip toward the knee, h studs above that line."""
    return HIP + CLIMB * t + CROWN * h + SIDE * y


def sh(t, h=0.0, y=0.0):
    """t studs from the knee toward the ankle, h studs in front of that line."""
    return KNEE + FALL * t + FRONT * h + SIDE * y


# ---------------------------------------------------------------- shapes


def solid(q, ch, rings):
    q.loft(ch, FLAT, [[tuple(p) for p in r] for r in rings])


def lathe(q, ch, a, b, prof, sides=14):
    q.turned(ch, a, b, prof, sides)


def rod(q, ch, a, b, r, sides=8):
    q.turned(ch, a, b, [(0, r), (1, r)], sides)


def bolt(q, at, way, r=0.34, ch="Accent"):
    """A flush bolt: a pyramid with a flat top."""
    at, way = V(at), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    bm = q.mesh[ch]
    low, top = ([bm.verts.new(at + way * h + (u * x + v * y) * r * k) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, k in ((-0.1, 1.1), (0.3, 0.72)))
    for i in range(4):
        bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
    bm.faces.new(top)


def rivet_(q, at, way, r=0.26, ch="Accent"):
    """A round rivet, only for close up."""
    at, way = V(at), V(way).normalized()
    q.turned(ch, at - way * 0.15, at + way * r, [(0, r), (0.6, r), (0.85, r * 0.75), (1, r * 0.3)], 8)


class Way:
    """A smooth path through points, with the side it faces. `sizes` is (half width across the leg, half thickness) along it."""

    def __init__(self, points, sizes, out):
        self.path = curve([V(p) for p in points], 10)
        self.sizes, self.out = sizes, V(out)

    def at(self, t):
        x = min(max(t, 0), 1) * (len(self.path) - 1)
        i = min(int(x), len(self.path) - 2)
        return self.path[i].lerp(self.path[i + 1], x - i)

    def size(self, t):
        x = min(max(t, 0), 1) * (len(self.sizes) - 1)
        i = min(int(x), len(self.sizes) - 2)
        return [a + (b - a) * (x - i) for a, b in zip(self.sizes[i], self.sizes[i + 1])]

    def way(self, t):
        return (self.at(min(1, t + 0.02)) - self.at(max(0, t - 0.02))).normalized()

    def up(self, t):
        d = self.way(t)
        n = V((-d.z, 0, d.x)).normalized()
        return n if n.dot(self.out) > 0 else -n


# The cut of a shell: (across, up). A keel with sloped cheeks and a flat belly.
CUT = [(-1.0, -0.4), (-1.0, 0.2), (-0.66, 0.74), (0, 1.0), (0.66, 0.74), (1.0, 0.2), (1.0, -0.4), (0.0, -0.62)]


def ring_at(w, t, k, lift=0.0):
    c, n = w.at(t), w.up(t)
    a, b = w.size(t)
    return [c + SIDE * (u * a * k) + n * (v * b * k + lift) for u, v in CUT]


def on(w, t, u, grow=1.0, lift=0.0):
    """A point on a shell and the way out of it, u from -1 to 1 across."""
    a, b = w.size(t)
    n = w.up(t)
    x = abs(u)
    v = 1.0 - 0.26 * x / 0.66 if x <= 0.66 else 0.74 - 0.54 * (x - 0.66) / 0.34
    out = (n * (1 - x * 0.5) + SIDE * u).normalized()
    return w.at(t) + SIDE * (u * a * grow) + n * (v * b * grow + lift), out


def shell(q, ch, w, t0, t1, grow=1.0, lift=0.0, flare=0.1, steps=3):
    """One segment of armor along a path, flared at its far end over the next one."""
    span = t1 - t0
    ts = [(t0, 0.8), (t0 + span * 0.08, 0.98)]
    ts += [(t0 + span * (0.08 + 0.84 * i / steps), 1.0 + flare * i / steps) for i in range(1, steps + 1)]
    ts += [(t1, 1.0 + flare * 0.5)]
    solid(q, ch, [ring_at(w, t, k * grow, lift) for t, k in ts])


def slit(q, w, t, long, grow=0.79, lift=-0.2):
    """The light in a gap between two shells: a thin band that the shells half cover."""
    solid(q, "Glow", [ring_at(w, t - long, grow, lift), ring_at(w, t + long, grow, lift)])


def lip(q, w, t, grow=1.0, lift=0.0, r=0.24, ch="Accent", sides=3):
    """A brass edge across a shell."""
    pts = ring_at(w, t, grow, lift)[:7]
    pipe(q, ch, [pts[0] + w.up(t) * -0.1, *pts[1:6], pts[6] + w.up(t) * -0.1], r, sides, 1)


def studs(q, w, t, grow=1.0, lift=0.0, spots=(-0.82, -0.38, 0.38, 0.82), r=0.26):
    for u in spots:
        p, n = on(w, t, u, grow, lift)
        rivet_(q, p, n, r)


def segments(k, m, w, cuts, ch, grow=1.0, lift=0.0, rim=True):
    """Overlapping shells with a brass edge on each, and rows of rivets for close up. `cuts` is a list of (from, to)."""
    for i, (t0, t1) in enumerate(cuts):
        g = grow * (1.0 + 0.03 * (i % 2))
        shell(k, ch[i % len(ch)] if isinstance(ch, tuple) else ch, w, t0, t1, g, lift, 0.1, 2)
        span = t1 - t0
        if rim:
            lip(k, w, t1 - span * 0.07, g * 1.1, lift)
            for u in (-0.82, -0.38, 0.38, 0.82):
                p, n = on(w, t1 - span * 0.24, u, g * 1.07, lift)
                bolt(k, p, n, 0.27)
            studs(m, w, t0 + span * 0.2, g, lift, (-0.82, -0.4, 0.4, 0.82), 0.22)
            for f in (0.3, 0.45, 0.6):
                studs(m, w, t0 + span * f, g * (1.0 + 0.05 * f), lift, (-0.99, 0.99), 0.2)
            strips(k, w, t0, t1, g, lift)


def strips(k, w, t0, t1, g, lift=0.0):
    """What a plate keeps in the far model: a raised brass strip along each cheek and three big studs."""
    span = t1 - t0
    for s in (-1, 1):
        pipe(k, "Accent", [on(w, t0 + span * f, s * 0.9, g * (1.02 + 0.08 * f), lift)[0] for f in (0.12, 0.46, 0.8)], 0.22, 3, 1)
    for u, f in ((-0.6, 0.34), (0.0, 0.5), (0.6, 0.34)):
        p, n = on(w, t0 + span * f, u, g * (1.02 + 0.07 * f), lift)
        bolt(k, p, n, 0.42)


def belly_plate(k, w, t0, t1, g, ch, studs_=((0.32, -0.68), (0.32, 0.68), (0.7, -0.68), (0.7, 0.68)), m=None):
    """A second plate with four studs on the floor of a segment, so that the inner side of the leg is not bare."""
    span = t1 - t0
    rings = []
    for f, wide in ((0.14, 0.55), (0.3, 0.82), (0.72, 0.82), (0.88, 0.55)):
        t = t0 + span * f
        c, n = w.at(t), w.up(t)
        a, b = w.size(t)
        a, b, down = a * g * (1.0 + 0.1 * f), b * g * (1.0 + 0.1 * f), -n
        floor = [c + SIDE * (u * a * wide) + down * (b * (0.62 - 0.22 * abs(u * wide))) for u in (-1, 0, 1)]
        rings.append([floor[0] - down * 0.15, floor[1] - down * 0.15, floor[2] - down * 0.15, floor[2] + down * 0.34, floor[1] + down * 0.34, floor[0] + down * 0.34])
    solid(k, ch, rings)
    for f, u in studs_:  # outside the rams and hoses, which hide the middle
            t = t0 + span * f
            a, b = w.size(t)
            a, b = a * g * (1.0 + 0.1 * f), b * g * (1.0 + 0.1 * f)
            at, way = w.at(t) + SIDE * u * a - w.up(t) * (b * (0.62 - 0.22 * abs(u)) + 0.4), -w.up(t)
            lathe(m or k, "Accent", at - way * 0.15, at + way * 0.3, [(0, 0.42), (1, 0.3)], 6)


def hose(k, m, pts, r=0.32, every=3.3, ch="Hardware"):
    """A feed hose with brass clamps every few studs and a nut on both ends. A braid is wound around it close up."""
    path = pipe(k, ch, [V(p) for p in pts], r, 4, 2)
    gone = every * 0.5
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.3:
            gone = 0.0
            d = (b - a).normalized()
            lathe(k, "Accent", b - d * 0.25, b + d * 0.25, [(0, r * 1.6), (1, r * 1.6)], 4)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        lathe(k, "Detail", e - d * 0.25, e + d * 0.9, [(0, r * 1.7), (0.7, r * 1.7), (1, r * 1.15)], 6)
        lathe(m, "Accent", e + d * 0.85, e + d * 1.25, [(0, r * 1.35), (1, r * 1.35)], 16)
    spiral = []
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        f = along(a, b)
        for j in range(5):
            angle = i * 2.9 + j * 1.2
            spiral.append(f @ V((math.cos(angle) * r * 1.05, math.sin(angle) * r * 1.05, (b - a).length * j / 5)))
    pipe(m, "Detail", spiral, 0.09, 5, 1)


def ram(k, m, a, b, r=0.6):
    """A hydraulic ram: a black barrel with brass glands, a bright rod and an eye on a pin at both ends."""
    a, b = V(a), V(b)
    d = b - a
    mid, u = a + d * 0.57, d.normalized()
    lathe(k, "Hardware", a, mid, [(0, r * 0.7), (0.05, r), (0.95, r), (1, r * 0.8)], 8)
    lathe(k, "Detail", mid - u * 0.15, b, [(0, r * 0.58), (1, r * 0.58)], 6)
    for p, s in ((a + u * 0.7, 1.28), (mid - u * 0.3, 1.34)):
        lathe(k, "Accent", p - u * 0.3, p + u * 0.3, [(0, r * s), (1, r * s)], 8)
    for e in (a, b):
        lathe(k, "Hardware", e - SIDE * r * 1.25, e + SIDE * r * 1.25, [(0, r * 0.75), (0.15, r), (0.85, r), (1, r * 0.75)], 6)
        for s in (-1, 1):
            bolt(m, e + SIDE * s * r * 1.2, SIDE * s, r * 0.55, "Detail")
    for f in (0.21, 0.39):  # the rings of the cage round the barrel
        c = a + d * f
        lathe(k, "Detail", c - u * 0.16, c + u * 0.16, [(0, r * 1.18), (1, r * 1.18)], 8)
    c = a + d * 0.3
    lathe(m, "Detail", c - u * 0.14, c + u * 0.14, [(0, r * 1.02), (0.5, r * 1.16), (1, r * 1.02)], 24)
    side = u.orthogonal().normalized()
    for s in (-1, 1):
        pipe(m, "Detail", [a + u * 1.0 + side * s * r * 1.15, mid - u * 0.4 + side * s * r * 1.15], 0.12, 6, 1)


def beam(k, m, a, b, wide, high):
    """The black bone of a segment, with bright ribs on its flanks."""
    a, b = V(a), V(b)
    f = along(a, b, (0, 1, 0))
    n = (b - a).length
    c = min(wide, high) * 0.4
    k.loft("Hardware", f, [[(x, y, z) for x, y in box(-wide, -high, wide, high, c)] for z in (0, n)])
    count = int(n / 3.2)
    for i in range(count):
        z = n * (i + 0.5) / count
        k.loft("Detail", f, [[(x * s, y * s, z + dz) for x, y in box(-wide, -high, wide, high, c)] for dz, s in ((-0.22, 1.12), (0.22, 1.12))])
        if i < count - 1:
            zz = z + n / count * 0.5
            for s in (-1, 1):
                m.turned("Accent", f @ V((0, 0, zz)) + SIDE * s * (wide - 0.1), f @ V((0, 0, zz)) + SIDE * s * (wide + 0.3), [(0, 0.45), (0.7, 0.45), (1, 0.25)], 12)


def drum(k, m, at, r, half, ch="Primary", eye=True):
    """A joint across the leg: a black barrel between two lacquered flanges, a brass ring, bolts and a light half hidden."""
    at = V(at)
    prof = [(0, r * 0.78), (0.05, r), (0.2, r), (0.23, r * 0.82), (0.77, r * 0.82), (0.8, r), (0.95, r), (1, r * 0.78)]
    lathe(k, "Hardware", at - SIDE * half, at + SIDE * half, prof, 12)
    lathe(k, ch, at - SIDE * half * 0.4, at + SIDE * half * 0.4, [(0, r * 0.96), (1, r * 0.96)], 12)
    lathe(k, "Accent", at - SIDE * half * 0.1, at + SIDE * half * 0.1, [(0, r * 1.02), (1, r * 1.02)], 12)
    for s in (-1, 1):
        e = at + SIDE * s * half
        lathe(k, "Accent", e - SIDE * s * 0.15, e + SIDE * s * 0.3, [(0, r * 0.76), (0.6, r * 0.76), (1, r * 0.64)], 12)
        lathe(k, "Hardware", e + SIDE * s * 0.2, e + SIDE * s * 0.48, [(0, r * 0.52), (1, r * 0.48)], 10)
        if eye:
            lathe(k, "Glow", e + SIDE * s * 0.4, e + SIDE * s * 0.62, [(0, r * 0.3), (1, r * 0.12)], 6)
            lathe(m, "Accent", e + SIDE * s * 0.45, e + SIDE * s * 0.7, [(0, r * 0.14), (1, r * 0.09)], 12)
        for i in range(4):
            a = TAU * i / 4 + 0.4
            bolt(k, e + SIDE * s * 0.28 + V((math.cos(a), 0, math.sin(a))) * r * 0.63, SIDE * s, r * 0.11, "Detail")
        for i in range(12):  # cooling ribs around the barrel, close up
            a = TAU * i / 12
            o = V((math.cos(a), 0, math.sin(a)))
            c = at + SIDE * s * half * 0.42 + o * r * 0.82
            pipe(m, "Detail", [c, c + SIDE * s * half * 0.3], 0.16, 8, 1)
        for i in range(10):
            a = TAU * i / 10
            rivet_(m, e - SIDE * s * half * 0.12 + V((math.cos(a), 0, math.sin(a))) * r * 0.98, (math.cos(a), 0, math.sin(a)), r * 0.09, "Detail")


def mount(k, m, ch="Primary"):
    """The black bearing on the mech at the hip, and the joint beside it."""
    lathe(k, "Hardware", HIP + V((0.45, 0, 0)), HIP + V((1.6, 0, 0)), [(0, 3.0), (0.15, 3.35), (0.8, 3.35), (1, 2.9)], 14)
    # The face toward the mech: a raised rim and a hub, with spokes between them.
    lathe(k, "Accent", HIP, HIP + V((0.7, 0, 0)), [(0, 2.3), (0, 2.9), (1, 2.9), (1, 2.3), (0, 2.3)], 14)
    lathe(k, "Accent", HIP + V((0.1, 0, 0)), HIP + V((0.7, 0, 0)), [(0, 0.8), (1, 1.1)], 10)
    for i in range(4):
        a = TAU * i / 4
        o = V((0.3, math.cos(a), math.sin(a)))
        rod(m, "Detail", HIP + o * 0.9, HIP + V((0.3, o.y * 2.5, o.z * 2.5)), 0.28, 8)
    lathe(k, "Accent", HIP + V((1.4, 0, 0)), HIP + V((2.05, 0, 0)), [(0, 2.7), (0.6, 2.7), (1, 2.3)], 14)
    for i in range(6):
        a = TAU * i / 6 + 0.2
        bolt(k, HIP + V((1.55, math.cos(a) * 3.0, math.sin(a) * 3.0)), (1, 0, 0), 0.26, "Detail")
    drum(k, m, HIP + V((2.9, 0, 0)), 2.2, 2.9, ch, False)


def plate(q, ch, f, outline, t=0.3, inset_=0.84):
    """A plate that lies on something, with sloped edges. f looks outwards."""
    bm = q.mesh[ch]
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)
    low = [bm.verts.new(f @ V((x, y, -0.08))) for x, y in outline]
    top = [bm.verts.new(f @ V((cx + (x - cx) * inset_, cy + (y - cy) * inset_, t))) for x, y in outline]
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        bm.faces.new((low[i], low[j], top[j], top[i]))
    bm.faces.new(top)


def horn(q, ch, pts, radii, sides=6, smooth=4):
    """A curved tapered piece."""

    def r(t):
        x = min(max(t, 0), 1) * (len(radii) - 1)
        i = min(int(x), len(radii) - 2)
        return radii[i] + (radii[i + 1] - radii[i]) * (x - i)

    return pipe(q, ch, [V(p) for p in pts], r, sides, smooth)


def band(q, pts, t, r, ch="Accent", long=0.6, sides=8):
    """A ring around a curved piece, `t` of the way along its path."""
    i = min(int(t * (len(pts) - 1)), len(pts) - 2)
    d = (pts[i + 1] - pts[i]).normalized()
    c = pts[i]
    lathe(q, ch, c - d * long / 2, c + d * long / 2, [(0, r - 0.08), (0.2, r), (0.8, r), (1, r - 0.08)], sides)


# ---------------------------------------------------------------- War Spider


BLADE = Way([th(2.0, 0.9), th(8.0, 3.0), th(15.5, 2.9), KNEE + V((0.0, 0, 3.3)), P(6.8, 15.7)],
            [(1.7, 1.2), (2.5, 2.1), (2.5, 2.1), (2.2, 1.8), (1.4, 1.2), (0.12, 0.15)], CROWN)
SICKLE = Way([P(2.9, 16.9), P(8.5, 11.8), P(11.7, 2.6), P(11.8, -7.6)],
             [(0.2, 0.25), (1.4, 1.5), (2.2, 2.1), (2.3, 2.1), (1.5, 1.4), (0.7, 0.7)], (1, 0, 0.4))


def hourglass(q, f, w, h):
    """The black widow's mark: a light half covered by brass."""
    for s in (1, -1):
        plate(q, "Glow", f, [(-w * s, h * s), (w * s, h * s), (0, -0.12 * s)][:: 1], 0.22, 0.8)
    for s in (1, -1):
        pipe(q, "Accent", [f @ V((-w * 1.15, h * 1.12 * s, 0.2)), f @ V((0, 0, 0.2)), f @ V((w * 1.15, h * 1.12 * s, 0.2))], 0.2, 4, 1)
        pipe(q, "Accent", [f @ V((-w * 1.15, h * 1.12 * s, 0.2)), f @ V((w * 1.15, h * 1.12 * s, 0.2))], 0.2, 4, 1)


def thigh(k, m):
    mount(k, m)
    beam(k, m, th(2.0), th(19.7), 1.0, 1.08)
    # The carapace: a dark liner with a light in it, and five lacquered shells over it that end past the knee in a point.
    shell(k, "Hardware", BLADE, 0.02, 0.84, 0.72, -0.2, 0.0, 6)
    for t in (0.185, 0.385, 0.585, 0.775):
        slit(k, BLADE, t, 0.012)
    segments(k, m, BLADE, ((0.0, 0.17), (0.2, 0.37), (0.4, 0.57), (0.6, 0.76)), "Primary")
    shell(k, "Primary", BLADE, 0.79, 0.95, 1.0, 0.0, 0.05)
    lip(k, BLADE, 0.8, 1.06)
    studs(m, BLADE, 0.84, 1.03, 0.0, (-0.6, 0.6), 0.22)
    horn(k, "Accent", [BLADE.at(0.92), BLADE.at(0.97), BLADE.at(1.0)], (0.55, 0.3, 0.05), 5, 2)
    for t in (0.185, 0.385, 0.585, 0.775):  # a black ridge plate that spans each gap
        p, n = on(BLADE, t, 0, 0.9)
        horn(k, "Secondary", [p - BLADE.way(t) * 0.9 - n * 0.2, p + n * 0.6, p + n * 1.25 - BLADE.way(t) * 1.0], (0.55, 0.42, 0.05), 5, 2)
    # Black lacquer cheek plates on the flanks of two shells, with the widow's mark.
    for t in (0.285, 0.485):
        c, n, d = BLADE.at(t), BLADE.up(t), BLADE.way(t)
        a, _ = BLADE.size(t)
        for s in (-1, 1):
            f = face(c + SIDE * s * a * 1.04 - n * 0.1, d, n, SIDE * s)
            plate(k, "Secondary", f, [(-2.0, -0.2), (-1.3, -1.3), (1.4, -1.3), (2.1, -0.1), (1.3, 1.1), (-1.3, 1.1)], 0.42, 0.86)
            if t > 0.4:
                hourglass(k, f @ Matrix.Translation((0, -0.1, 0.34)), 0.78, 1.0)
            else:
                for x in (-0.8, 0.0, 0.8):
                    plate(k, "Accent", f @ Matrix.Translation((x, -0.1, 0.38)), [(-0.24, -0.75), (0.06, -0.75), (0.24, 0.75), (-0.06, 0.75)], 0.18, 0.9)
            for x, y in ((-1.5, -0.3), (1.6, -0.2)):
                bolt(m, f @ V((x, y, 0.4)), SIDE * s, 0.22)
    # The thorn that stands up over the hip, in a brass socket.
    root = BLADE.at(0.24) + CROWN * 0.6
    pts = horn(k, "Secondary", [root, P(-10.4, 9.6), P(-9.3, 12.6), P(-9.6, 16.0)], (1.25, 0.95, 0.6, 0.05), 6, 5)
    for t, r in ((0.3, 1.35), (0.52, 1.0), (0.72, 0.78)):
        band(k, pts, t, r)
    for i in (5, 8, 11, 13):
        p = pts[i]
        horn(k, "Accent", [p, p + V((-0.9, 0, 0.35)), p + V((-1.4, 0, 1.1))], (0.34, 0.22, 0.04), 4, 1)  # the comb
    # Two rams on the inside of the bend, a cross bar between them and a feed hose on each flank.
    a, b = th(3.6, -2.7), th(17.2, -3.6)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.45, b + SIDE * s * 1.45, 0.66)
        hose(k, m, [th(2.6, -0.8, s * 2.4), th(6.0, -0.9, s * 2.3), th(11.0, -0.5, s * 2.0), th(16.0, -0.9, s * 2.2), th(19.0, -0.4, s * 1.8)], 0.3)
    for p, q_ in ((th(3.6), a), (th(17.2), b)):
        beam(k, m, p, q_, 0.55, 0.75)
        rod(k, "Detail", q_ - SIDE * 2.4, q_ + SIDE * 2.4, 0.36, 8)
    c = a.lerp(b, 0.5)
    beam(k, m, th(10.4), c, 0.45, 0.6)
    lathe(k, "Accent", c - SIDE * 1.7, c + SIDE * 1.7, [(0, 0.5), (0.1, 0.65), (0.9, 0.65), (1, 0.5)], 8)


def spider_face(k, m):
    """The living detail: a spider's head on the sickle beside the knee, with eight eyes and two fangs."""
    out = V((0.9, 0, 0.44)).normalized()
    up = V((-out.z, 0, out.x))
    c = SICKLE.at(0.27) + out * 0.9

    def at(x, u, y):
        return c + (out * x + up * u + SIDE * y) * 1.12

    def ring_(x, w, h):
        return [at(x, v * h, u * w) for u, v in ((-1, -0.5), (-1, 0.4), (-0.55, 1), (0.55, 1), (1, 0.4), (1, -0.5), (0.5, -0.9), (-0.5, -0.9))]

    solid(k, "Secondary", [ring_(-2.4, 1.3, 1.2), ring_(-0.8, 2.6, 2.1), ring_(1.0, 2.8, 2.2), ring_(2.4, 1.7, 1.4)])
    # A brass brow and a wine red crown plate.
    pipe(k, "Accent", [at(0.9, 1.1, -2.9), at(1.5, 2.1, -1.7), at(1.8, 2.3, 0), at(1.5, 2.1, 1.7), at(0.9, 1.1, 2.9)], 0.3, 5, 1)
    solid(k, "Primary", [[at(x, h + d, y) for y, d in ((-w, -0.35), (0, 0.45), (w, -0.35), (w * 0.8, -0.8), (-w * 0.8, -0.8))] for x, h, w in ((-2.0, 1.5, 0.9), (-0.5, 2.5, 1.9), (1.0, 2.6, 1.8), (1.9, 2.0, 1.0))])
    # Eight eyes: two big ones in front, two small ones over them, and two on each flank.
    for y, u, r in ((-0.75, 0.55, 0.62), (0.75, 0.55, 0.62), (-1.7, 1.05, 0.36), (1.7, 1.05, 0.36)):
        x = 2.0 if r > 0.5 else 1.5
        lathe(k, "Accent", at(x - 0.3, u, y), at(x + 0.45, u, y), [(0, r * 1.45), (0.7, r * 1.4), (1, r * 1.1)], 8)
        lathe(k, "Glow", at(x + 0.2, u, y), at(x + 0.75, u, y), [(0, r), (0.6, r * 0.8), (1, r * 0.25)], 6)
    for s in (-1, 1):
        for x, u, r in ((0.6, 0.5, 0.42), (-0.6, 0.75, 0.3)):
            p = at(x, u, s * 2.65)
            lathe(k, "Accent", p - SIDE * s * 0.2, p + SIDE * s * 0.3, [(0, r * 1.45), (1, r * 1.25)], 8)
            lathe(k, "Glow", p + SIDE * s * 0.2, p + SIDE * s * 0.5, [(0, r), (1, r * 0.4)], 6)
        # The fangs: black stumps with brass collars and curved tips that hang down.
        base = [at(1.6, -0.7, s * 1.2), at(2.7, -1.7, s * 1.35)]
        horn(k, "Hardware", base, (1.1, 0.95), 8, 1)
        lathe(k, "Accent", base[1] - out * 0.2 + up * 0.2, base[1] + (base[1] - base[0]).normalized() * 0.3, [(0, 1.2), (1, 1.2)], 8)
        horn(k, "Accent", [base[1], at(3.0, -3.0, s * 1.3), at(2.1, -4.4, s * 0.8), at(0.8, -4.9, s * 0.4)], (0.95, 0.75, 0.42, 0.04), 6, 3)
        for i in range(5):  # bristles, close up
            p = at(1.4 - i * 0.7, -1.5, s * 2.0)
            horn(m, "Hardware", [p, p + SIDE * s * 0.5 - up * 0.6, p + SIDE * s * 0.6 - up * 1.5], (0.22, 0.14, 0.03), 6)
        for x, u in ((-0.9, -0.6), (0.3, -0.6), (1.3, -0.2)):
            rivet_(m, at(x, u, s * 2.75), SIDE * s, 0.26)
    # The neck to the knee.
    beam(k, m, KNEE, c - out * 1.6, 1.1, 0.9)


def shin(k, m):
    drum(k, m, KNEE, 2.9, 3.2)
    spider_face(k, m)
    beam(k, m, sh(1.0), sh(21.6), 0.85, 0.95)
    # Three thin lacquer shells down the bone itself, like a spider's shank.
    bone = Way([sh(9.5, 0.5), sh(14.0, 0.9), sh(20.6, 0.4)], [(1.5, 1.0), (1.8, 1.25), (1.3, 0.9)], FRONT)
    segments(k, m, bone, ((0.0, 0.3), (0.34, 0.64), (0.68, 0.98)), "Secondary")
    # The sickle: a black spine with a light in it, and lacquer shells that overlap toward the ankle.
    shell(k, "Hardware", SICKLE, 0.05, 0.96, 0.72, -0.25, 0.0, 6)
    for t in (0.153, 0.325, 0.505, 0.685):
        slit(k, SICKLE, t, 0.011, 0.79, -0.25)
    shell(k, "Secondary", SICKLE, 0.0, 0.14, 1.0, 0.0, 0.05)
    lip(k, SICKLE, 0.13, 1.06)
    segments(k, m, SICKLE, ((0.165, 0.31), (0.34, 0.49), (0.52, 0.67), (0.70, 0.84)), "Primary")
    shell(k, "Secondary", SICKLE, 0.87, 1.0, 1.02, 0.0, 0.0)
    for i, t in enumerate((0.155, 0.325, 0.505, 0.685, 0.855)):  # spider hairs along its back
        for off, long in ((-0.025, 1.0), (0.03, 0.75)):
            p, n = on(SICKLE, t + off, 0, 0.8)
            d = SICKLE.way(t)
            horn(k if off < 0 else m, "Hardware", [p - n * 0.3, p + n * (1.1 * long) - d * 0.3, p + n * (1.6 * long) - d * 1.7 * long], (0.4, 0.22, 0.03), 4, 2)
    for t, s_t in ((0.42, 8.6), (0.72, 15.2)):  # struts from the bone to the sickle, on a clamp at both ends
        p = SICKLE.at(t) - SICKLE.up(t) * 0.8
        q_ = sh(s_t)
        beam(k, m, q_, p, 0.5, 0.55)
        for c in (q_.lerp(p, 0.16), q_.lerp(p, 0.84)):
            lathe(k, "Accent", c - SIDE * 1.15, c + SIDE * 1.15, [(0, 0.55), (0.2, 0.7), (0.8, 0.7), (1, 0.55)], 8)
    # The rams and hoses on the inside of the bend.
    a, b = sh(2.6, -3.0), sh(16.0, -2.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.55)
        # a feed hose down the inner face of the sickle, so that no lacquer is bare from below
        inner = [SICKLE.at(t) - SICKLE.up(t) * (SICKLE.size(t)[1] * 0.66) + SIDE * s * SICKLE.size(t)[0] * 0.55 for t in (0.3, 0.45, 0.62, 0.78, 0.9)]
        hose(k, m, inner, 0.28)
    for p, q_ in ((sh(2.0), a), (sh(16.0), b)):
        beam(k, m, p, q_, 0.5, 0.65)
        rod(k, "Detail", q_ - SIDE * 2.0, q_ + SIDE * 2.0, 0.32, 8)


def foot(k, m):
    drum(k, m, ANKLE, 2.0, 2.4)
    mid = ANKLE.lerp(TIP, 0.5) + V((0.45, 0, 0.2))
    pts = horn(k, "Hardware", [ANKLE, mid, TIP], (1.65, 1.35, 0.06), 7, 5)
    # A wine red claw sheath with a brass edge, two brass collars and black side blades that stop before the point.
    guard = Way([ANKLE + V((1.0, 0, -0.8)), mid + V((0.75, 0, 0.4)), ANKLE.lerp(TIP, 0.82) + V((0.45, 0, 0))],
                [(1.5, 0.9), (1.6, 1.05), (1.0, 0.7), (0.15, 0.2)], (1, 0, 0.2))
    shell(k, "Primary", guard, 0.0, 0.46, 1.0, 0.0, 0.1)
    lip(k, guard, 0.43, 1.12)
    shell(k, "Primary", guard, 0.5, 1.0, 0.95, 0.0, 0.0)
    studs(m, guard, 0.32, 1.07, 0.0, (-0.6, 0.6), 0.22)
    pipe(m, "Accent", [on(guard, t, 0, 1.0)[0] for t in (0.54, 0.7, 0.86)], 0.14, 6, 2)
    for t, r in ((0.2, 1.85), (0.6, 1.25)):
        band(k, pts, t, r, "Accent", 0.7, 10)
        band(m, pts, t + 0.07, r - 0.12, "Detail", 0.25, 16)
    for s in (-1, 1):
        horn(k, "Secondary", [ANKLE + V((-0.2, s * 1.9, -0.6)), ANKLE.lerp(TIP, 0.3) + V((0, s * 1.75, 0)), ANKLE.lerp(TIP, 0.66) + V((0.3, s * 0.5, 0))], (0.75, 0.55, 0.05), 5, 3)
        horn(k, "Accent", [ANKLE + V((-1.4, s * 1.5, -0.4)), ANKLE + V((-2.4, s * 1.5, -1.8)), ANKLE + V((-2.3, s * 1.2, -3.8))], (0.55, 0.4, 0.04), 5, 3)
        for i in range(4):  # the hooks along the tip
            p = ANKLE.lerp(TIP, 0.28 + i * 0.1) + V((-1.0, s * 0.4, 0))
            horn(k, "Hardware", [p, p + V((-0.7, s * 0.3, -0.2)), p + V((-1.0, s * 0.4, -1.0))], (0.24, 0.15, 0.04), 4, 1)


def make(name, paints, thigh_, shin_, foot_):
    b = Remake(name, (30, 12, 40), paints, MESHES)
    b.shine = dict(Primary=(0.55, 0.3), Secondary=(0.55, 0.35), Accent=(0.85, 0.28), Gold=(0.85, 0.28), Ivory=(0.0, 0.5), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, build_ in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        build_(b.node(f"keep{node}", soft=0), b.node(f"trim{node}", soft=0, ornament=True))
    # One tiny stud of each color on every joint. A mesh with nothing but kept and close-up faces would keep the close-up ones,
    # torn to shards, in the far model.
    for node, at, half, r in (("thigh", HIP + V((2.9, 0, 0)), 2.9, 2.2), ("shin", KNEE, 3.2, 2.9), ("foot", ANKLE, 2.4, 2.0)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            a = TAU * i / 5
            bolt(q, at + SIDE * (half + 0.5) + V((math.cos(a), 0, math.sin(a))) * r * 0.42, SIDE, 0.12, ch)
    return b


def build():
    return make("WarlordArchSpiderLeg", PAINTS, thigh, shin, foot)
