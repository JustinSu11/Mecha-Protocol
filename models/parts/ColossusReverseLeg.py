"""Canyon Leaper (Colossus, Living Mountain): a reverse-joint leg carved from a canyon. The thigh is a mesa of banded sandstone in
iron straps, a slot is cut down its front, and a teal river falls through it, between the two rock fins of the shin and into a rimmed
pool on the stepped slab of the foot. A rope bridge crosses the slot, small pines and cacti grow on the ledges.

Real pieces: the alternation of hard cliff layers and soft slopes of the Grand Canyon
(https://www.nps.gov/grca/learn/nature/geologicformations.htm) and the narrow water-cut slot of Antelope Canyon.
y is forward, z is up. Joints: HIP (0,0,21), KNEE (0,-8,3), ANKLE (0,4,-17)."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#d9481c",  # orange-red sandstone
    Secondary="#f1dcae",
    Ivory="#f1dcae",  # cream layers
    Red="#6e1a2a",  # dark maroon layers
    Gold="#e29a22",  # ochre layers
    Accent="#6e1a2a",
    Hardware="#2a2a31",  # iron
    Detail="#aeb6bc",
    Copper="#8a5326",  # wood and rope
    Foam="#3f9a3c",  # pines and cacti
)
MESHES = {}
for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
    MESHES[f"Primary.{cap}"] = [(node, ("Primary", "Red", "Gold", "Accent"))]
    MESHES[f"Secondary.{cap}"] = [(node, ("Ivory", "Foam"))]
    MESHES[f"Hardware.{cap}"] = [(node, ("Hardware", "Detail", "Copper"))]
    MESHES[f"Glow.{cap}"] = [(node, ("Glow",))]
GLOW = "#6ff5dc"
PLAIN = 9000

# Heights where the water breaks over a ledge: it is white there.
LIPS = (16.6, 12.4, 8.0, -4.2, -10.4, -18.6)


def water(point):
    """Falling water: strands of light and deep teal that run down, white where it breaks over a ledge."""
    x, z = point.x, point.z
    if z < -20.6:  # the pool: rings spread from where the fall lands, and the rim is deep
        r = math.hypot(x, (point.y - 6.4) * 1.15)
        ring_ = 0.5 + 0.5 * math.cos(r * 4.6)
        v = 0.22 + 0.4 * ring_**3 + max(0, 1 - r / 1.6) * 0.8
    else:
        s = math.sin(x * 5.3 + math.sin(z * 0.55) * 1.6) + 0.5 * math.sin(x * 11.0 - z * 0.9)
        v = 0.38 + 0.36 * s + 0.14 * math.sin(z * 2.4 + x * 3.0)
        for lip in LIPS:
            d = lip - z
            if -0.5 < d < 1.7:
                v += 0.75 * (1 - abs(d - 0.3) / 1.4)
    return STEPS, v


STEPS = [(0.0, 0.1, 0.16), (0.01, 0.3, 0.34), (0.06, 0.6, 0.55), (0.35, 0.9, 0.8), (0.95, 1.0, 0.98)]


SHADES = {f"Glow.{cap}": lit(GLOW, water) for cap in ("Thigh", "Shin", "Foot")}
V = Vector
dice = random.Random(7)


def interp(table, z):
    if z <= table[0][0]:
        return table[0][1]
    for (a, u), (b, w) in zip(table, table[1:]):
        if z <= b:
            return u + (w - u) * (z - a) / (b - a)
    return table[-1][1]


def thigh_y(z):
    return -8 * (21 - z) / 18


def shin_y(z):
    return -8 + 12 * (3 - z) / 20


WIDE = [(3.6, 3.4), (7, 3.9), (10, 5.05), (16, 4.7), (18.6, 5.3), (20.6, 4.3)]
DEEP = [(3.6, 2.7), (7, 3.3), (11, 4.6), (18, 4.9), (20.6, 3.8)]
FLUTE = [dice.uniform(0.84, 1.05) for _ in range(22)]  # the same cracks run down through all layers


def layer(q, color, z0, z1, ring_):
    """One bed of rock: undercut below, a flat ledge on top with a sharp edge. `ring_(k)` is its outline, scaled by k."""
    h = z1 - z0
    levels = ((z0, 0.84), (z0 + h * 0.45, 0.97), (z1 - min(0.2, h * 0.2), 1.0), (z1, 0.95))
    q.loft(color, FLAT, [[(x, y, z) for x, y in ring_(k)] for z, k in levels])


def mesa_ring(cy, a, b, slot, jit):
    """The outline of a thigh layer, with the slot cut into its front."""
    pts = []
    n = len(FLUTE)
    lead = math.asin(min(0.9, slot / a))
    for i in range(n):
        t = math.pi / 2 + lead + (TAU - 2 * lead) * i / (n - 1)
        c, s = math.cos(t), math.sin(t)
        r = FLUTE[i] * jit[i]
        x = a * math.copysign(abs(c) ** 0.7, c) * r
        y = b * math.copysign(abs(s) ** 0.7, s) * r
        if i in (0, n - 1):
            x = -slot if i == 0 else slot
            y = b * 0.92
        pts.append((x, y))
    pts += [(slot, -b * 0.02), (-slot, -b * 0.02)]

    def at(k):
        return [(x if i in (0, n - 1, n, n + 1) else x * k, cy + (y if i >= n else y * k)) for i, (x, y) in enumerate(pts)]

    return at


BEDS = ["Red", "Primary", "Primary", "Ivory", "Primary", "Gold", "Red", "Primary", "Ivory", "Primary", "Red", "Gold", "Primary", "Ivory"]


def rock_ring(cx, cy, a, b, n=11):
    jit = [dice.uniform(0.78, 1.12) for _ in range(n)]
    return lambda k: [
        (cx + a * k * jit[i] * math.cos(TAU * i / n + 0.3), cy + b * k * jit[i] * math.sin(TAU * i / n + 0.3)) for i in range(n)
    ]


def pine(q, at, h):
    at = V(at)
    spun(q, "Copper", at, at + V((0, 0, h * 0.35)), [(0, h * 0.09), (1, h * 0.07)], 7)
    for j in range(3):
        z0 = h * (0.22 + 0.24 * j)
        r = h * (0.34 - 0.07 * j)
        spun(q, "Foam", at + V((0, 0, z0)), at + V((0, 0, z0 + h * 0.36)), [(0, r * 0.3), (0.12, r), (0.5, r * 0.5), (1, 0.05)], 9)


def cactus(q, at, h):
    at = V(at)
    pipe(q, "Foam", [at, at + V((0, 0, h))], lambda t: 0.36 if t < 0.95 else 0.2, 8, 1)
    for s, k in ((1, 0.35), (-1, 0.55)):
        pipe(q, "Foam", [at + V((0, 0, h * k)), at + V((s * 0.8, 0, h * k + 0.1)), at + V((s * 0.85, 0, h * k + h * 0.35))], 0.24, 7, 1)


def fall(q, path, strands=4, seed=1):
    """A sheet of water along (y, z, half width) points, ridged across, with a few round strands in front of it."""
    rr = random.Random(seed)
    rows = []
    for (y0, z0, w0), (y1, z1, w1) in zip(path, path[1:]):
        steps = max(2, int(math.hypot(y1 - y0, z1 - z0) / 0.3))
        for i in range(steps):
            t = i / steps
            rows.append((y0 + (y1 - y0) * t, z0 + (z1 - z0) * t, w0 + (w1 - w0) * t))
    rows.append(path[-1])
    N = 16
    rings = []
    for y, z, w in rows:
        front = [(-w + 2 * w * i / N, y + 0.22 * math.sin(i * 1.9 + z * 0.8) + 0.12 * math.sin(z * 3.1 + i), z) for i in range(N + 1)]
        back = [(w * 0.9, y - 0.45, z), (0, y - 0.55, z), (-w * 0.9, y - 0.45, z)]
        rings.append(front + back)
    q.loft("Glow", FLAT, rings)
    for k in range(strands):
        u = (k + 0.5) / strands * 2 - 1 + rr.uniform(-0.15, 0.15)
        pts = [(u * w * 0.95 + rr.uniform(-0.15, 0.15), y + 0.3 + rr.uniform(0, 0.25), z) for y, z, w in path]
        pipe(q, "Glow", pts, lambda t: 0.1 + 0.08 * math.sin(t * 17) ** 2, 6, 3)


def lip_rocks(q, y, z, half, color="Red"):
    """Dark rocks that the water breaks on, at both walls and one in the stream."""
    for x, s in ((-half, 0.8), (half, 0.7), (dice.uniform(-0.5, 0.5), 0.4)):
        layer(q, color, z - s, z + s * 0.2, rock_ring(x, y, s, s * 0.8, 7))


def thigh(p):
    z = 3.8
    i = 0
    while z < 20.4:
        h = dice.choice((0.7, 1.0, 1.35, 1.7))
        h = min(h, 20.8 - z)
        step = (1.04, 0.86, 0.96, 0.8, 1.0, 0.9)[i % 6]
        mid = z + h / 2
        jit = [dice.uniform(0.93, 1.06) for _ in FLUTE]
        a, b = interp(WIDE, mid) * step, interp(DEEP, mid) * step
        layer(p, BEDS[i % len(BEDS)], z, z + h, mesa_ring(thigh_y(mid), a, b, 1.55, jit))
        z += h - 0.04
        i += 1
    # the water in the slot, stepping forward at each ledge
    y = lambda z, k=0.55: thigh_y(z) + interp(DEEP, z) * k
    path = [(y(20.6, 0.2), 20.6, 0.9), (y(19.5), 19.6, 1.25), (y(17.2), 17.2, 1.3), (y(16.6, 0.85), 16.6, 1.45), (y(15.8, 0.7), 15.2, 1.3)]
    path += [(y(13, 0.5), 13, 1.2), (y(12.4, 0.8), 12.4, 1.45), (y(11.4, 0.65), 11, 1.3), (y(8.6, 0.55), 8.6, 1.2), (y(8, 0.9), 8, 1.4)]
    path += [(y(6.8, 0.75), 6.4, 1.2), (y(4.4, 0.7), 4.2, 1.1)]
    fall(p, path, 4, 3)
    for lz in (16.3, 12.1, 7.7):
        lip_rocks(p, y(lz - 1.9, 0.62), lz - 1.9, 0.8, "Primary")
        lip_rocks(p, y(lz, 0.55), lz, 1.45)
    bk = lambda z: thigh_y(z) - interp(DEEP, z) * 0.9
    fall(p, [(bk(z), z, w) for z, w in ((17.4, 0.5), (15, 0.75), (12.4, 0.55), (10, 0.8), (8, 0.6), (6.4, 0.5))], 2, 21)
    # iron: the mount, the hip drum and two straps that stop at the slot, held by anchors and bolts
    p.slab("Hardware", frame((0, 0, 23.3), X, Y), box(-5.0, -4.0, 5.0, 4.0, 1.3), 1.6, 0.3)
    p.slab("Detail", frame((0, 0, 23.0), X, Y), box(-4.4, -3.4, 4.4, 3.4, 1.0), 0.4, 0.1)
    for x in (-4.0, -1.4, 1.4, 4.0):
        for yy in (-3.0, 3.0):
            p.bolt(frame((x, yy, 24.8), X, Y), 0, 0, 0, 0.3, "Detail")
    lug(p, (-4.7, 0, 21.3), (4.7, 0, 21.3), 2.5)
    for zz, k in ((18.0, 1.02), (9.4, 1.0)):
        a, b, cy = interp(WIDE, zz) * k, interp(DEEP, zz) * k, thigh_y(zz)
        pts = []
        for i in range(25):
            t = math.radians(118) + math.radians(304) * i / 24
            c, s = math.cos(t), math.sin(t)
            pts.append(V((a * math.copysign(abs(c) ** 0.7, c), cy + b * math.copysign(abs(s) ** 0.7, s), zz)))
        for u, w in zip(pts, pts[1:]):
            out = V(((u.x + w.x) / 2, (u.y + w.y) / 2 - cy, 0)).normalized()
            tang = (w - u).normalized()
            f = face((u + w) / 2, tang, Z, out)
            half = (w - u).length / 2 + 0.08
            p.slab("Hardware", f, box(-half, -0.45, half, 0.45, 0.08), 0.35, 0.08)
        for i in (0, 4, 8, 12, 16, 20, 24):
            u = pts[i]
            out = V((u.x, u.y - cy, 0)).normalized()
            f = face(u + out * 0.3, Vector(Z).cross(out), Z, out)
            p.slab("Detail", f, box(-0.42, -0.65, 0.42, 0.65, 0.2), 0.2, 0.06)
            p.bolt(f, 0, 0, 0.2, 0.27, "Hardware")
    # anchor rods down the flanks, between the straps
    for s in (-1, 1):
        for yy in (-1.8, 1.6):
            a_ = V((s * (interp(WIDE, 18) * 1.07), thigh_y(18) + yy, 18))
            b_ = V((s * (interp(WIDE, 9.4) * 1.07), thigh_y(9.4) + yy, 9.4))
            pipe(p, "Hardware", [a_, b_], 0.2, 7, 1)
            for t in (0.33, 0.66):
                c = a_.lerp(b_, t)
                spun(p, "Detail", c - V((0, 0, 0.4)), c + V((0, 0, 0.4)), [(0, 0.24), (0.3, 0.38), (0.7, 0.38), (1, 0.24)], 8)
    # the rope bridge across the slot
    zb = 13.9
    yb = thigh_y(zb) + interp(DEEP, zb) * 0.98
    for i in range(9):
        x = -2.4 + 0.6 * i
        sag = 0.8 * (1 - (x / 2.4) ** 2)
        p.slab("Copper", frame((x, yb, zb - sag), X, Y), box(-0.23, -0.55, 0.23, 0.65, 0.08), 0.22, 0.05)
    for dy in (-0.5, 0.6):
        for up in (0.15, 1.15):
            pipe(p, "Copper", [(-2.5, yb + dy, zb + up), (0, yb + dy, zb + up - 0.8), (2.5, yb + dy, zb + up)], 0.09, 5, 5)
        for x in (-2.55, 2.55):
            pipe(p, "Hardware", [(x, yb + dy, zb - 0.8), (x, yb + dy, zb + 1.5)], 0.18, 7, 1)
        for x in (-1.2, 0, 1.2):
            sag = 0.8 * (1 - (x / 2.4) ** 2)
            pipe(p, "Copper", [(x, yb + dy, zb - sag), (x, yb + dy, zb - sag + 1.05)], 0.06, 5, 1)
    # a ladder up the right flank
    lx = lambda z: interp(WIDE, z) * 1.0 + 0.25
    for dy in (-0.5, 0.5):
        pipe(p, "Copper", [(lx(z_), thigh_y(z_) + dy + 2.8, z_) for z_ in (10.2, 13, 16, 17.6)], 0.14, 6, 3)
    for i in range(10):
        z_ = 10.5 + i * 0.75
        pipe(p, "Copper", [(lx(z_), thigh_y(z_) + 2.3, z_), (lx(z_), thigh_y(z_) + 3.3, z_)], 0.09, 5, 1)
    # pines on the ledges
    for x, z_, h, k in (
        (-3.6, 20.4, 2.6, 0.75),
        (3.5, 20.3, 2.0, 0.8),
        (-4.6, 12.0, 2.1, 0.45),
        (-3.0, 6.6, 1.8, 0.85),
        (3.4, 15.0, 1.6, 0.8),
    ):
        at = (x, thigh_y(z_) + interp(DEEP, z_) * k, z_)
        layer(p, "Red", z_ - 0.6, z_ + 0.05, rock_ring(at[0], at[1], 1.0, 0.9, 8))
        pine(p, at, h)


def drum_caps(q, at, x, r, colors=("Red", "Primary", "Ivory")):
    """A round cap of banded rock on both ends of a joint drum."""
    at = V(at)
    for s in (-1, 1):
        u = at + V((s * x, 0, 0))
        for j, (c, k) in enumerate(zip(colors, (1.0, 0.76, 0.46))):
            spun(
                q,
                c,
                u + V((s * 0.32 * j, 0, 0)),
                u + V((s * 0.32 * (j + 1) + s * 0.06, 0, 0)),
                [(0, r * k), (0.7, r * k), (1, r * k * 0.86)],
                11,
            )
        for i in range(6):
            a = TAU * i / 6
            c = u + V((s * 0.3, math.cos(a) * r * 0.88, math.sin(a) * r * 0.88))
            spun(q, "Detail", c - V((s * 0.2, 0, 0)), c + V((s * 0.3, 0, 0)), [(0, 0.26), (1, 0.18)], 6)


def shin(p):
    for side in (-1, 1):
        z = -15.4
        i = 0 if side < 0 else 3
        while z < 1.6:
            h = dice.choice((0.75, 1.05, 1.5, 1.9))
            h = min(h, 2.2 - z)
            mid = z + h / 2
            step = (1.04, 0.88, 0.97, 0.84, 1.08, 0.92)[i % 6]
            a = interp([(-15.4, 1.55), (-8, 1.25), (1.6, 1.6)], mid) * (0.9 + 0.1 * step)
            b = interp([(-15.4, 2.5), (-9, 1.9), (1.6, 2.15)], mid) * step
            layer(p, BEDS[i % len(BEDS)], z, z + h, rock_ring(side * 2.55, shin_y(mid) - 0.2, a, b))
            z += h - 0.04
            i += 1
        # the solid heart of the fin, so that the beds never read as a loose stack
        pipe(p, "Red", [(side * 2.6, shin_y(z) - 0.4, z) for z in (-15.6, -10, -4, 1.8)], 1.0, 9, 1)
        # eroded spires at the back of each fin, like hoodoos
        for z0, hh in ((-3.6, 4.2), (-10.0, 3.0)):
            cy = shin_y(z0) - 2.5
            for j, (c, k) in enumerate((("Red", 0.9), ("Primary", 0.62), ("Ivory", 0.5), ("Primary", 0.34), ("Red", 0.55))):
                layer(p, c, z0 + hh * j / 5, z0 + hh * (j + 1) / 5 + 0.03, rock_ring(side * 2.7, cy, k * 1.1, k * 1.2, 8))
    # dark beds that tie the two fins together behind the water
    for z0 in (0.2, -3.4, -7.6, -11.6, -14.8):
        layer(p, "Red", z0, z0 + 1.0, rock_ring(0, shin_y(z0 + 0.5) - 1.5, 2.2, 0.9, 10))
    y = lambda z, k=0.6: shin_y(z) + k
    path = [(y(1.4, 0), 1.4, 0.8), (y(-1.0), -1.0, 1.15), (y(-3.6), -3.6, 1.1), (y(-4.2, 1.6), -4.2, 1.4), (y(-5.6, 1.1), -5.8, 1.15)]
    path += [(y(-9.8), -9.8, 1.1), (y(-10.4, 1.7), -10.4, 1.4), (y(-12, 1.1), -12.2, 1.15), (y(-15.4, 0.9), -15.4, 1.25)]
    fall(p, path, 4, 11)
    for lz in (-4.5, -10.7):
        lip_rocks(p, shin_y(lz) + 0.8, lz, 1.4)
    bk = lambda z: shin_y(z) - 2.2
    fall(p, [(bk(z), z, w) for z, w in ((0.6, 0.5), (-3, 0.75), (-6, 0.55), (-9, 0.8), (-12, 0.6), (-14.6, 0.55))], 2, 31)
    # the natural arch, in front of the water
    # a bridge of broken blocks, so it reads as stone and not as a hoop
    arch = curve(
        [
            V((-3.7, shin_y(-9) + 1.0, -11.0)),
            V((-3.0, shin_y(-7) + 2.5, -7.0)),
            V((0, shin_y(-6) + 3.0, -5.2)),
            V((3.0, shin_y(-7) + 2.5, -7.0)),
            V((3.7, shin_y(-9) + 1.0, -11.0)),
        ],
        3,
    )
    for i, c in enumerate(arch):
        thick = 0.75 + 0.35 * abs(i / (len(arch) - 1) - 0.5) * 2
        for color, z0, z1, k in (("Red", -thick, -0.1, 0.8), ("Primary", -0.14, 0.55, 1.0), ("Ivory", 0.51, 0.8, 0.82)):
            layer(p, color, c.z + z0, c.z + z1, rock_ring(c.x, c.y, 0.68 * k, 0.85 * k, 7))
    # iron cramps around the fins, and the knee and ankle ends
    for zz in (-2.0, -12.8):
        cy = shin_y(zz) - 0.2
        for s in (-1, 1):
            f = face((s * 3.95, cy, zz), (0, -s, 0), Z, (s, 0, 0))
            p.slab("Hardware", f, box(-2.3, -0.5, 2.3, 0.5, 0.2), 0.45, 0.1)
            for u in (-1.6, 0, 1.6):
                p.bolt(f, u, 0, 0.45, 0.3, "Detail")
        pipe(p, "Hardware", [(-4.1, cy - 2.2, zz), (4.1, cy - 2.2, zz)], 0.32, 8, 1)
    lug(p, (-4.0, -8, 3.0), (4.0, -8, 3.0), 2.15)
    drum_caps(p, (0, -8, 3.0), 4.2, 2.25)
    # a pine and a cactus on ledges of the fins
    pine(p, (-3.6, shin_y(-6) + 0.8, -6.4), 1.9)
    cactus(p, (3.8, shin_y(-8) - 0.6, -8.6), 2.0)
    layer(p, "Red", -9.2, -8.5, rock_ring(3.6, shin_y(-8) - 0.6, 1.0, 1.1, 8))
    layer(p, "Red", -7.0, -6.3, rock_ring(-3.5, shin_y(-6) + 0.8, 1.0, 1.1, 8))


def slab_ring(a, y0, y1, cut, n_seed):
    """A broad angular outline with a broken edge."""
    rr = random.Random(n_seed)
    base = [(a, y0 + cut), (a, (y0 + y1) / 2), (a, y1 - cut), (a - cut, y1), (a * 0.3, y1), (-a * 0.3, y1), (-a + cut, y1)]
    base += [(-a, y1 - cut), (-a, (y0 + y1) / 2), (-a, y0 + cut), (-a + cut, y0), (0, y0), (a - cut, y0)]
    jit = [rr.uniform(0.9, 1.02) for _ in base]
    cy = (y0 + y1) / 2
    return lambda k: [(x * j * (0.4 + 0.6 * k), cy + (y - cy) * j * (0.4 + 0.6 * k)) for (x, y), j in zip(base, jit)]


def foot(p):
    layer(p, "Red", -25.0, -23.8, slab_ring(5.9, -7.6, 7.6, 2.4, 1))
    layer(p, "Primary", -23.84, -22.7, slab_ring(5.6, -7.0, 7.0, 2.2, 2))
    layer(p, "Ivory", -22.74, -22.35, slab_ring(5.2, -6.4, 6.6, 2.0, 3))
    layer(p, "Red", -22.39, -22.1, slab_ring(4.7, -5.9, 6.0, 1.8, 13))
    for x, y in ((-3.4, 1.8), (3.6, 1.0), (-2.6, -4.6), (1.6, -5.0), (4.2, 2.8)):
        layer(p, "Primary", -22.2, -21.5, rock_ring(x, y, 0.75, 0.7, 7))
    # steps up to the ankle at the back
    layer(p, "Primary", -22.14, -20.9, slab_ring(4.4, -5.6, 3.4, 1.6, 4))
    layer(p, "Gold", -20.94, -19.9, slab_ring(3.5, -3.6, 3.0, 1.2, 5))
    layer(p, "Red", -19.94, -18.8, slab_ring(2.8, 0.6, 3.4, 0.8, 6))
    lug(p, (-3.9, 4, -17.2), (3.9, 4, -17.2), 2.0)
    drum_caps(p, (0, 4, -17.2), 4.15, 2.15)
    for s in (-1, 1):  # iron cheeks down from the ankle
        f = face((s * 3.3, 3.6, -19.6), (0, -s, 0), Z, (s, 0, 0))
        p.slab("Hardware", f, box(-1.9, -2.4, 1.9, 2.4, 0.8), 0.7, 0.15)
        for u, v in ((-1.1, -1.5), (1.1, -1.5), (0, 0.6)):
            p.bolt(f, u, v, 0.7, 0.32, "Detail")
    # the pool: water inside a rim of rocks
    cy, rx, ry, zp = 6.4, 3.4, 2.5, -21.2
    rings = []
    for i in range(14):
        k = 1 - i / 14
        rings.append([(math.cos(TAU * j / 48) * rx * k, cy + math.sin(TAU * j / 48) * ry * k, zp + 0.1 * (1 - k)) for j in range(48)])
    p.loft("Glow", FLAT, rings)
    for i in range(15):
        a = TAU * i / 15
        c = ("Primary", "Ivory", "Red")[i % 3]
        h = -20.9 if math.sin(a) > 0.3 else -20.5
        layer(
            p, c, -22.3, h + dice.uniform(-0.35, 0.45), rock_ring(math.cos(a) * (rx + 0.45), cy + math.sin(a) * (ry + 0.45), 1.15, 0.95, 7)
        )
    fall(p, [(3.0, -17.6, 1.0), (4.9, -18.4, 1.25), (5.8, -19.6, 1.15), (6.3, -21.1, 1.55)], 4, 5)
    lip_rocks(p, 4.6, -18.7, 1.5)
    # three blunt toes of banded rock with iron cleats
    for x in (-4.0, 0.0, 4.0):
        long = 9.6 if x == 0 else 9.25
        for color, z0, z1, k in (("Red", -25.0, -23.9, 1.0), ("Primary", -23.94, -22.9, 0.92), ("Ivory", -22.94, -22.4, 0.8)):
            y1 = long - (1 - k) * 5
            o = [
                (x - 1.7 * k, 6.6),
                (x + 1.7 * k, 6.6),
                (x + 1.65 * k, y1 - 1.1),
                (x + 0.9 * k, y1),
                (x - 0.9 * k, y1),
                (x - 1.65 * k, y1 - 1.1),
            ]
            layer(p, color, z0, z1, lambda s, o=o, x=x: [(x + (u - x) * (0.6 + 0.4 * s), v) for u, v in o])
        f = face((x, long - 0.15, -24.1), X, Z, Y)
        p.slab("Hardware", f, box(-1.1, -0.85, 1.1, 0.65, 0.4), 0.3, 0.1)
        for u in (-0.55, 0.55):
            p.bolt(f, u, -0.1, 0.3, 0.3, "Detail")
    for s in (-1, 1):  # side cleats
        for yy in (-4.4, -0.8, 2.8):
            f = face((s * 5.55, yy, -23.7), (0, -s, 0), Z, (s, 0, 0))
            p.slab("Hardware", f, box(-0.9, -1.25, 0.9, 1.0, 0.4), 0.4, 0.1)
            p.bolt(f, 0, 0.2, 0.4, 0.34, "Detail")
    pine(p, (-4.0, -3.8, -22.1), 3.2)
    pine(p, (-4.1, 0.0, -22.2), 2.2)
    cactus(p, (4.1, -2.8, -22.1), 2.4)
    pine(p, (3.3, -5.0, -22.1), 2.0)


def build():
    b = Remake("ColossusReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.0, 0.75),
        Ivory=(0.0, 0.75),
        Red=(0.0, 0.7),
        Gold=(0.0, 0.7),
        Foam=(0.0, 0.7),
        Hardware=(0.7, 0.4),
        Detail=(0.9, 0.3),
        Copper=(0.2, 0.6),
    )
    thigh(b.node("thigh", soft=0.06))
    shin(b.node("shin", soft=0.06))
    foot(b.node("foot", soft=0.06))
    return b
