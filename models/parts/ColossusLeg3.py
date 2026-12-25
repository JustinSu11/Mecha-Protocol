"""Caldera: slabs of scorched rock and ash bolted around a leg full of running lava, with craters that vent it.

The heavy rounded haunch, the boulder calf and the hoof follow the legs of MechWarrior 5 (https://store.steampowered.com/app/784080),
MechWarrior Online (https://store.steampowered.com/app/342200) and Phantom Brigade (https://store.steampowered.com/app/553540).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403
from mathutils.bvhtree import BVHTree
from parts.ColossusLeg import (ANKLE, HIP, KNEE, MESHES, V, Xv, Yv, Zv, bar, core, drum, glowing, hose, make, plate_flat, ram,
                              rivet_)

GRADE = "Colossus"
PAINTS = dict(
    Primary="#463835",  # scorched rock
    Secondary="#8d7d73",  # ash
    Accent="#a8572e",  # rusted iron
    Hardware="#17191c",
    Detail="#7d8286",
    Glow="#ff7018",
)
PLAIN = 9000
GLOW = "#ff7018"
SHADES = glowing(GLOW, "#ffa526", "#d81c00", 0.6)


def rock(p, ch, at, up, out, w, h, shape, bend=0.2, thick=1.4, seed=1, q=None, rough=0.45):
    """A broken slab of rock: jagged edges and a face of uneven flats. `shape` gives its half width from bottom to top.
    Returns place(u, v, deep), with u and v from -1 to 1."""
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out)
    rnd = random.Random(seed)

    def half(v):
        x = (min(max(v, -1), 1) + 1) / 2 * (len(shape) - 1)
        i = min(int(x), len(shape) - 2)
        return (shape[i] + (shape[i + 1] - shape[i]) * (x - i)) * w / 2

    def place(u, v, deep=thick):
        return at + up * v * h / 2 + side * u * half(v) + out * (deep - bend * w * u * u * 0.5)

    rows = 6
    rings = []
    for j in range(rows):
        v = -1 + 2 * j / (rows - 1)
        end = j in (0, rows - 1)
        front = []
        for u, d in ((-1, 0.45), (-0.74, 0.98), (-0.26, 1.0), (0.3, 1.0), (0.74, 0.96), (1, 0.45)):
            du = u + (rnd.uniform(-0.1, 0.1) if abs(u) == 1 else rnd.uniform(-0.13, 0.13))
            dv = v + (rnd.uniform(-0.07, 0.07))
            deep = thick * d * (0.55 if end else 1) + rnd.uniform(-rough, rough * 0.6) * (0.3 if end else 1)
            front.append(tuple(place(du, dv, max(deep, 0.3))))
        back = [tuple(place(u, v, 0)) for u in (0.95, 0.35, -0.35, -0.95)]
        rings.append(front + back)
    (q or p).loft(ch, FLAT, rings)
    points = [Vector(x) for ring in rings for x in ring]
    n = len(rings[0])
    faces = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows - 1) for i in range(n)]
    skin = BVHTree.FromPolygons(points, faces)

    def on(u, v, above=0.0):
        """The spot on the broken face itself, so that a crack lies in the rock."""
        hit = skin.ray_cast(place(u, v, 0) + out * 8, -out)[0]
        return (hit if hit else place(u, v, 0.5)) + out * above

    place.on, place.out = on, out
    return place


def vein(p, place, pts, r=0.24):
    """A crack with lava in it, zigzag over the face of a rock: a narrow wedge that is sunk into the rock."""
    spots = [V((u, v, 0)) for u, v in pts]
    line = [a.lerp(b, i / 3) for a, b in zip(spots, spots[1:]) for i in range(3)] + [spots[-1]]
    line = [place.on(c.x, c.y) for c in line]
    rings = []
    for i, c in enumerate(line):
        t = i / (len(line) - 1)
        side = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).cross(place.out).normalized() * r * (1.4 - 0.7 * abs(t - 0.5) * 2)
        rings.append([tuple(c + side - place.out * 0.12), tuple(c + place.out * 0.16), tuple(c - side - place.out * 0.12), tuple(c - place.out * 0.6)])
    p.far.loft("Glow", FLAT, rings)


def staple(p, at, along_, out, long=1.8):
    """A rusted iron clamp that holds two slabs together, with a bolt in each end."""
    at, a, out = V(at), V(along_).normalized(), V(out).normalized()
    f = face(at, a.cross(out) * -1, a, out)
    p.far.slab("Hardware", f, box(-0.55, -long / 2, 0.55, long / 2, 0.2), 0.55, 0.1)
    for s in (-1, 1):
        rivet_(p, at + a * s * (long / 2 - 0.4) + out * 0.5, out, 0.34, "Accent")
        for k in (-0.45, 0.45):
            rivet_(p, at + a * s * (long / 2 - 0.4) + a.cross(out) * k + out * 0.45, out, 0.14, "Detail")


def crater(p, c, way, r):
    """A caldera: a ragged ring of rock with a pool of lava in it, in an iron collar."""
    c, way = V(c), V(way).normalized()
    u = way.orthogonal().normalized()
    w = way.cross(u)
    rnd = random.Random(int(abs(c.x * 7 + c.z * 3)) + 2)
    jag = [rnd.uniform(0.88, 1.14) for _ in range(9)]

    def ring_(deep, k, ragged=True):
        return [tuple(c + way * deep + (u * math.cos(TAU * i / 9) + w * math.sin(TAU * i / 9)) * r * k * (jag[i] if ragged else 1)) for i in range(9)]

    p.far.loft("Secondary", FLAT, [ring_(-0.3, 1.25), ring_(0.55, 1.12), ring_(1.0, 0.8), ring_(0.85, 0.62), ring_(0.2, 0.55)], False)
    p.far.loft("Glow", FLAT, [ring_(0.0, 0.66, False), ring_(0.45, 0.58, False), ring_(0.65, 0.2, False)])
    pipe(p.far, "Accent", ring_(0.2, 1.3, False) + ring_(0.2, 1.3, False)[:1], 0.3, 4, 1)
    for i in range(9):
        a = TAU * (i + 0.5) / 9
        rivet_(p, c + way * 0.35 + (u * math.cos(a) + w * math.sin(a)) * r * 1.3, way, 0.3, "Detail")
        a = TAU * i / 9
        rivet_(p, c + way * 0.85 + (u * math.cos(a) + w * math.sin(a)) * r * 0.92, way, 0.2, "Accent")
    for k in (0.82, 1.14):  # turned lips of the ring
        lip = ring_(0.95 if k < 1 else 0.55, k)
        pipe(p.trim, "Secondary", lip + lip[:1], 0.16, 8, 1)


def pebbles(p, place, out, seed, n=10, ch="Secondary", deep=1.4, edges=4):
    """Small broken stones on a slab and crumbs along its broken edges, only close up. They wear the color of the slab."""
    rnd = random.Random(seed)
    spots = [(rnd.uniform(-0.75, 0.75), rnd.uniform(-0.75, 0.75), deep - 0.3, rnd.uniform(0.3, 0.55)) for _ in range(n)]
    for u, v in ((-0.6, 0.93), (0.45, -0.93), (0.92, 0.4), (-0.92, -0.35))[:edges]:
        spots.append((u, v, deep * 0.55, rnd.uniform(0.4, 0.6)))
    for i in range(5):  # hairline cracks
        u, v = rnd.uniform(-0.65, 0.65), rnd.uniform(-0.65, 0.65)
        line = [place.on(u, v, -0.05)]
        for _ in range(4):
            u, v = min(max(u + rnd.uniform(-0.2, 0.2), -0.85), 0.85), v - rnd.uniform(0.04, 0.16)
            line.append(place.on(u, max(v, -0.9), 0.03))
        pipe(p.trim, "Hardware", line, lambda t: 0.11 - 0.05 * t, 6, 4)
    for u, v, high, r in spots:
        c = place(u, v, high)
        o = V(out).normalized()
        a = o.orthogonal().normalized()
        b = o.cross(a)
        base = [tuple(c + (a * math.cos(TAU * i / 7) + b * math.sin(TAU * i / 7)) * r * rnd.uniform(0.8, 1.3)) for i in range(7)]
        mid = [tuple(c + o * r * 0.65 + (a * math.cos(TAU * i / 7 + 0.2) + b * math.sin(TAU * i / 7 + 0.2)) * r * rnd.uniform(0.6, 1.0)) for i in range(7)]
        top = [tuple(c + o * r + (a * math.cos(TAU * i / 7 + 0.5) + b * math.sin(TAU * i / 7 + 0.5)) * r * 0.4) for i in range(7)]
        p.trim.loft(ch, FLAT, [base, mid, top])


def bolts(p, at, r, half):
    """Blocks for the ring of bolts on both ends of a joint drum, in the spots of the round ones, so that the far model keeps them."""
    for s in (-1, 1):
        e = V(at) + Xv * s * (half + 0.38)
        for i in range(10):
            a = TAU * i / 10 + 0.2
            c = e + (Yv * math.cos(a) + Zv * s * math.sin(a)) * r * 0.63
            k = r * 0.1
            p.far.loft("Detail", FLAT, [[tuple(c + Xv * s * d + Yv * y * k * w + Zv * z * k * w) for y, z in ((-1, 0), (0, -1), (1, 0), (0, 1))]
                                        for d, w in ((-0.1, 1.25), (0.3, 0.9))])


def collar_rock(p, s, seed):
    """A curved slab of ash behind the side of the knee. Its round recess is half a stud wider than the copper ring of the
    drum, so that the ring, its bolts and the eye stand free."""
    rnd = random.Random(seed)
    rings = []
    for i in range(8):
        a = math.radians(105 + 180 * i / 7)
        way = V((0, math.cos(a), math.sin(a)))
        end = i in (0, 7)
        out = 3.45 if end else rnd.uniform(3.9, 4.75)
        deep = 4.25 if end else 4.6 + rnd.uniform(-0.15, 0.3)
        at = V((0, KNEE.y, KNEE.z))
        rings.append([tuple(at + way * r + Xv * s * x) for r, x in (
            (3.02, 3.3), (3.02, deep - 0.25), (3.25, deep), (out - 0.45, deep + rnd.uniform(-0.2, 0.2)), (out, deep - 0.55), (out, 3.3))])
    p.loft("Secondary", FLAT, rings)
    for i in (1, 3, 5):
        a = math.radians(105 + 180 * (i + 0.5) / 7)
        rivet_(p, (s * 4.55, KNEE.y + math.cos(a) * 3.5, KNEE.z + math.sin(a) * 3.5), Xv * s, 0.3, "Secondary")


def thigh(p):
    drum(p, HIP, 2.9, 4.7, "Accent", "Secondary")
    bolts(p, HIP, 2.9, 4.7)
    bar(p, (0, -0.4, 23.0), HIP, 2.0, ribs=False)
    core(p, [(0.0, 19.0, 2.6, 2.4), (0.4, 15.5, 3.7, 3.2), (1.2, 11.0, 3.7, 3.2), (1.9, 7.0, 3.0, 2.7), (2.3, 4.4, 1.8, 1.8)], 13)

    # The front: two great slabs of scorched rock with a river of lava between them.
    for k, (z, y, w, h, shape, up) in enumerate((
        (19.2, 3.2, 9.6, 7.4, [0.95, 1.0, 0.85, 0.55], (0, -0.2, 1)),
        (10.2, 3.9, 10.4, 9.4, [0.45, 0.85, 0.92, 0.84], (0, 0.04, 1)),
    )):
        out = V((0, V(up).z, -V(up).y))
        place = rock(p, "Primary", (0, y, z), up, out, w, h, shape, 0.2, 1.9, 21 + k)
        vein(p, place, ((-0.15, 0.85), (0.2, 0.45), (-0.05, 0.1), (0.3, -0.35), (0.05, -0.85)), 0.4)
        vein(p, place, ((-0.05, 0.1), (-0.5, -0.1), (-0.8, -0.4)), 0.26)
        second = ((0.3, -0.35), (0.6, -0.15), (0.92, -0.3)) if k else ((0.2, 0.45), (-0.3, 0.3), (-0.55, -0.05), (-0.92, -0.05))
        vein(p, place, second, 0.3)
        vein(p, place, ((-0.92, 0.55), (-0.6, 0.45), (-0.3, 0.3)) if k == 0 else ((-0.5, -0.1), (-0.35, -0.55), (-0.55, -0.92)), 0.26)
        for s in (-1, 1):
            if (s > 0) == (k == 0):
                staple(p, place(s * 0.55, 0.45 - 0.9 * k, 1.85), up, out, 2.6)
        pebbles(p, place, out, 40 + k, 14, "Primary", 1.9)
        cap = rock(p, "Secondary", place(-0.45 + 0.9 * k, 0.55, 1.6), up, out, 3.4, 2.8, [0.6, 1.0, 0.6], 0.15, 0.8, 30 + k, p.far, 0.25)

    # The flanks: broken slabs around a crater, with lava in every gap.
    for s in (-1, 1):
        out = Xv * s
        for k, (z, y, w, h, shape) in enumerate((
            (20.4, 0.1, 6.6, 4.6, [0.9, 1.0, 0.65]),
            (6.9, 1.9, 6.0, 4.4, [0.55, 1.0, 0.95]),
        )):
            place = rock(p, "Primary", (s * 3.6, y, z), Zv, out, w, h, shape, 0.08, 1.35, 60 + k + s, rough=0.35)
            vein(p, place, ((-0.6, 0.6), (-0.1, 0.1), (0.15, -0.2), (0.6, -0.55)), 0.24)
            pebbles(p, place, out, 70 + k + s, 5, "Primary", 1.35)
        crater(p, (s * 4.55, 0.3, 13.6), out, 2.45)
        bar(p, (s * 2.0, 1.0, 13.7), (s * 4.3, 1.0, 13.7), 1.4, ribs=False)

    # The back: a haunch of ash, over two rams.
    out = V((0, -1, -0.12))
    core(p, [(-2.2, 19.0, 2.0, 1.6), (-2.8, 15.8, 3.0, 2.4), (-2.0, 12.0, 2.0, 1.5)], 14)
    upper = rock(p, "Secondary", (0, -3.5, 19.2), (0, 0.4, 1), (0, -1, 0.4), 8.2, 5.0, [1.0, 0.95, 0.55], 0.3, 1.8, 35)
    staple(p, upper(0, 0.1, 1.8), Xv, (0, -1, 0.4), 2.6)
    pebbles(p, upper, (0, -1, 0.4), 36, 8, "Secondary", 1.8)
    place = rock(p, "Secondary", (0, -4.2, 13.4), (0, -0.12, 1), out, 9.0, 6.2, [0.45, 0.95, 1.0], 0.3, 1.8, 33)
    vein(p, place, ((0.3, 0.8), (-0.1, 0.35), (0.2, -0.05), (-0.15, -0.5), (0.05, -0.85)), 0.38)
    for u, v in ((-0.5, 0.45), (0.5, -0.15), (-0.45, -0.45)):
        staple(p, place(u, v, 1.8), Xv, out, 2.4)
    pebbles(p, place, out, 34, 14, "Secondary", 1.75)
    p.far.slab("Hardware", face((0, -3.0, 10.6), X, Z, (0, -1, 0)), box(-2.6, -0.8, 2.6, 0.8, 0.3), 1.0, 0.15)
    bar(p, (0, -2.6, 10.6), (0, 0.5, 10.6), 0.8, ribs=False)
    for s in (-1, 1):
        ram(p, (s * 1.45, -4.1, 10.7), (s * 1.45, -1.7, 3.6), 0.75)
        hose(p, [(s * 2.6, -2.2, 20.6), (s * 4.0, -3.3, 16.6), (s * 4.3, -3.4, 11.0), (s * 3.4, -1.6, 6.0), (s * 2.2, 0.6, 4.6)], 0.36)
    p.far.slab("Hardware", face((0, -1.5, 3.7), X, Y, Z), box(-2.5, -0.9, 2.5, 0.9, 0.3), 0.8, 0.15)
    bar(p, (0, -1.0, 4.1), (0, 2.0, 4.6), 0.9, ribs=False)


def shin(p):
    drum(p, KNEE, 2.9, 4.0, "Accent", "Accent")
    bolts(p, KNEE, 2.9, 4.0)
    # A plate on the calf ram's mount. It also keeps the far model from holding shreds of bolts.
    p.slab("Detail", face((0, -5.2, -13.8), X, Z, (0, -1, 0)), box(-1.5, -0.45, 1.5, 0.45, 0.2), 0.45, 0.1)
    # The knee boulder: three rocks bolted over the joint, lava in the joints between them.
    core(p, [(3.6, 4.6, 1.8, 1.4), (4.1, 2.4, 3.1, 2.0), (4.1, -0.4, 3.1, 2.0), (3.4, -2.8, 2.0, 1.4)], 15)
    for k, (z, y, w, h, shape, up) in enumerate((
        (4.1, 4.3, 7.4, 3.9, [1.0, 0.95, 0.5], (0, -0.35, 1)),
        (-0.9, 4.7, 7.4, 3.8, [0.7, 1.0, 1.0], (0, 0.12, 1)),  # both end inside the drum's copper rings, which stay whole
    )):
        out = V((0, V(up).z, -V(up).y))
        ch = "Primary" if k else "Secondary"
        place = rock(p, ch, (0, y, z), up, out, w, h, shape, 0.32, 1.6, 80 + k)
        vein(p, place, ((0.55, 0.8), (0.2, 0.2), (0.4, -0.15), (0.15, -0.75)), 0.3)
        if k:
            staple(p, place(-0.45, 0.0, 1.6), Zv, out, 2.2)
        pebbles(p, place, out, 82 + k, 3, ch, 1.55, 2)
    for s in (-1, 1):
        bar(p, KNEE + V((s * 2.0, 0.4, 0.8)), (s * 2.4, 4.8, 3.6), 0.65, ribs=False)
        bar(p, KNEE + V((s * 2.0, 0.4, -1.4)), (s * 2.6, 5.0, -1.2), 0.65, ribs=False)
        collar_rock(p, s, 90 + s)
        if s < 0:
            staple(p, (s * 4.6, KNEE.y - 3.75, KNEE.z), Zv, Xv * s, 2.0)

    core(p, [(1.6, -2.4, 2.4, 2.2), (0.2, -5.5, 3.5, 3.7), (-1.5, -9.5, 3.7, 4.0), (-2.4, -13.2, 2.9, 3.2), (-2.1, -16.6, 1.6, 1.5)], 17)

    # The front: three steps of rock down to the thin ankle.
    for i, (z, y, w, h) in enumerate(((-5.1, 3.1, 9.4, 3.3), (-9.4, 2.1, 8.8, 3.0), (-13.4, 0.7, 6.8, 2.9))):
        up = V((0, 0.28, 1)).normalized()
        out = V((0, up.z, -up.y))
        ch = "Primary" if i == 1 else "Secondary"
        place = rock(p, ch, (0, y, z), up, out, w, h, [0.75, 1.0, 0.95], 0.3, 1.4, 100 + i)
        vein(p, place, ((-0.5 + 0.4 * i, 0.75), (-0.2 + 0.2 * i, 0.1), (-0.35 + 0.3 * i, -0.7)), 0.26)
        if i == 1:
            staple(p, place(0.62, -0.1, 1.35), up, out, 1.8)
        pebbles(p, place, out, 104 + i, 2, ch, 1.35, 2)

    # The calf: a boulder of ash, split across by lava, with a crater in its back.
    out = V((0, -1, 0.04))
    for k, (z, y, w, h, shape) in enumerate((
        (-4.6, -4.2, 9.8, 6.0, [1.0, 0.95, 0.55]),
        (-11.4, -4.8, 9.6, 6.4, [0.42, 0.88, 1.0]),
    )):
        place = rock(p, "Secondary", (0, y, z), (0, 0.04, 1), out, w, h, shape, 0.28, 2.1, 110 + k)
        vein(p, place, ((-0.7, 0.5), (-0.3, 0.05), (-0.5, -0.35), (-0.15, -0.75)), 0.32)
        if k:
            staple(p, place(0.6, 0.75, 1.8), Zv, out, 2.2)
        pebbles(p, place, out, 112 + k, 6, "Secondary", 2.1, 2)
    crater(p, (0.6, -6.35, -8.0), (0, -1, 0.04), 2.3)

    # The flanks: slabs that leave the lava open above and below, held by iron posts.
    for s in (-1, 1):
        out = Xv * s
        place = rock(p, "Primary", (s * 3.2, -0.9, -8.6), (0, 0.28, 1), out, 4.6, 7.0, [0.55, 1.0, 0.85], 0.1, 1.2, 120 + s, rough=0.3)
        vein(p, place, ((0.5, 0.7), (-0.1, 0.2), (0.2, -0.25), (-0.4, -0.7)), 0.24)
        pebbles(p, place, out, 122 + s, 3, "Primary", 1.2, 2)
        for t, y in ((-3.6, 0.6), (-13.4, -1.8)):
            bar(p, (s * 1.2, y, t), (s * 4.3, y, t), 0.6, ribs=False)
        bar(p, (s * 4.2, 0.6, -3.6), (s * 4.0, -1.8, -13.4), 0.55)
        hose(p, [(s * 2.5, 0.6, 0.0), (s * 3.2, -1.3, -0.9), (s * 4.1, -3.0, -2.8), (s * 4.5, -3.4, -8.0), (s * 3.6, -3.6, -13.6), (s * 2.0, -3.0, -16.6)], 0.34)

    # The ram behind the thin ankle.
    p.far.slab("Hardware", face((0, -4.2, -13.8), X, Z, (0, -1, 0)), box(-2.5, -0.7, 2.5, 0.7, 0.3), 1.0, 0.15)
    bar(p, (0, -4.2, -13.8), (0, -1.6, -13.4), 0.9, ribs=False)
    for s in (-1, 1):
        ram(p, (s * 1.45, -5.1, -14.0), (s * 1.45, -4.4, -18.4), 0.6)
    bar(p, (0, -4.4, -18.4), ANKLE + V((0, 0, -0.6)), 0.7, ribs=False)
    bar(p, (0, -1.9, -15.0), ANKLE + V((0, 0, -0.7)), 1.2, ribs=False)


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 2.0, 3.5, "Accent", "Secondary")
    bolts(p, ANKLE + V((0, 0, -0.9)), 2.0, 3.5)
    spun(p.far, "Hardware", (0, -2.2, -19.4), (0, -0.8, -23.6), [(0, 2.3), (0.5, 3.0), (1, 3.7)], 12)
    spun(p.far, "Glow", (0, -1.0, -22.8), (0, -0.8, -23.9), [(0, 3.9), (1, 4.3)], 12)
    plate_flat(p, "Hardware", -25.0, -23.8, [(-3.4, -6.4), (3.4, -6.4), (5.7, -2.8), (5.3, 3.2), (3.4, 6.6), (-3.4, 6.6), (-5.3, 3.2), (-5.7, -2.8)])
    # Two toes of rock split by lava in front, a heel behind.
    for s in (-1, 1):
        out = V((s * 0.3, 0.75, 0.6))
        place = rock(p, "Primary", (s * 2.45, 3.4, -21.45), (-s * 0.1, -0.65, 0.78), out, 4.6, 5.0, [1.0, 0.95, 0.65], 0.25, 1.2, 130 + s, rough=0.3)
        vein(p, place, ((0.3 * s, 0.7), (-0.1 * s, 0.15), (0.2 * s, -0.5)), 0.22)
        staple(p, place(0.0, -0.45, 1.15), (0, -0.65, 0.78), out, 1.7)
        pebbles(p, place, out, 132 + s, 4, "Primary", 1.15)
        side = rock(p, "Secondary", (s * 3.9, -0.9, -22.0), (-s * 0.35, 0, 1), (s, 0, 0.35), 4.6, 3.0, [1.0, 0.95, 0.55], 0.1, 0.95, 140 + s, rough=0.25)
        ram(p, (s * 3.1, -1.4, -19.0), (s * 3.9, 0.9, -21.6), 0.48)
    out = V((0, -0.75, 0.65))
    place = rock(p, "Primary", (0, -3.9, -21.5), (0, 0.65, 0.75), out, 6.4, 4.6, [1.0, 0.95, 0.6], 0.25, 1.2, 150, rough=0.3)
    vein(p, place, ((0.2, 0.6), (-0.15, 0.0), (0.1, -0.6)), 0.22)
    for s in (-1, 1):
        staple(p, place(s * 0.55, -0.2, 1.15), (0, 0.65, 0.75), out, 1.7)
    pebbles(p, place, out, 151, 6, "Primary", 1.15)


def build():
    return make("ColossusLeg3", PAINTS, (thigh, shin, foot), "Accent")
