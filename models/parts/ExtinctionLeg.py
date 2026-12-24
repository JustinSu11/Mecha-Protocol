"""Tyrant Leg: a tyrant lizard's leg, its bleached bone and dark hide armor floating off a core of hot honey amber.

The knee guard is the skull of a Tyrannosaurus, the shin is caged by its ribs and the foot walks on three clawed toes
(https://www.amnh.org/exhibitions/permanent/saurischian-dinosaurs/tyrannosaurus-rex). The bent mech leg follows the reverse and
digitigrade legs of Phantom Brigade (https://store.steampowered.com/app/553540), MechWarrior 5
(https://store.steampowered.com/app/784080) and MechWarrior Online (https://store.steampowered.com/app/342200).
y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18), sole z = -25."""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#dfd2ab",  # bleached bone
    Secondary="#4e3322",  # dark hide
    Accent="#b0773a",  # bronze
    Hardware="#17181c",
    Detail="#737c86",
    Glow="#e8790f",
)
GLOW = "#e8790f"
PLAIN = 8100
MESHES = {}
for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
    for channel, holds in (
        ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
        ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
    ):
        MESHES[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)] + (
            [("keepmount", holds)] if node == "thigh" else [])

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, -1.4, 19.6)), V((0, 2.6, 1.0)), V((0, -2.6, -18.0))


def resin(point):
    """Honey amber: cloudy dark and bright zones, with hotter veins."""
    q = V(point)
    way = 0.5 + 0.5 * noise.noise(q * 0.42) + 0.4 * noise.noise(q * 1.1 + V((3.1, 1.7, 5.2)))
    return STEPS, way


STEPS = [(0.14, 0.02, 0.0), (0.36, 0.09, 0.0), (0.66, 0.24, 0.0), (0.95, 0.45, 0.01), (1.0, 0.76, 0.2)]
SHADES = {f"Glow.{cap}": lit(GLOW, resin) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- small pieces


def rivet_(p, at, way, r=0.3, ch="Accent"):
    at, way = V(at), V(way).normalized()
    spun(p.trim, ch, at - way * 0.2, at + way * r, [(0, r), (0.6, r), (0.8, r * 0.75), (1, r * 0.3)], 8)


def bar(p, a, b, r, ch="Detail"):
    """A rod with a collar and a nut at each end. Far away it is a closed six-sided tube at full thickness."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(p.trim, ch, a, b, [(0, r), (1, r)], 10)
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Hardware", e - d * s * 0.1, e + d * s * r * 2.4, [(0, r * 1.5), (0.2, r * 1.85), (0.8, r * 1.85), (1, r * 1.25)], 8)
    spun(p.far, ch, a, b, [(0, r * 0.97), (1, r * 0.97)], 6)


def collar(p, c, d, r, half=0.45, ch="Detail"):
    spun(p.trim, ch, c - d * half, c + d * half, [(0, r * 0.77), (0.2, r), (0.8, r), (1, r * 0.77)], 10)
    spun(p.far, ch, c - d * half, c + d * half, [(0, r * 0.97), (1, r * 0.97)], 6)


def ram(p, a, b, r, rod):
    a, b = V(a), V(b)
    d = b - a
    p.trim.piston(a, b, r, rod)
    spun(p.far, "Hardware", a, a + d * 0.6, [(0, r * 0.95), (1, r * 0.95)], 6)
    spun(p.far, "Detail", a + d * 0.55, b, [(0, max(rod * 0.97, 0.36)), (1, max(rod * 0.97, 0.36))], 6)


def joint(p, a, b, r):
    a, b = V(a), V(b)
    lug(p.trim, a, b, r)
    spun(p.far, "Hardware", a, b, [(0, r * 0.8), (0.12, r * 0.95), (0.88, r * 0.95), (1, r * 0.8)], 8)


def hose(p, pts, r):
    path = pipe(p.trim, "Hardware", pts, lambda t: r * (1 + 0.10 * (int(t * 60) % 2)), 8, 5)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):  # the fittings start just past the tube ends, or their faces flicker
        d = (n - e).normalized()
        fitting(p.trim, e - d * 0.1, d, r, "Accent")
    pipe(p.far, "Hardware", pts, r, 4, 2)


def taper(p, ch, pts, radii, sides):
    """A closed horn with a ring at each point only, which costs few triangles."""
    pipe(p, ch, pts, lambda t: radii[round(t * (len(radii) - 1))], sides, 1)


def drum(p, at, r, half, eye=True):
    """A joint: a dark ribbed barrel, a bronze flange with bolts, a bone hub and an amber eye on each end. The far model gets
    a clean barrel of 12 sides with three raised rings."""
    at = V(at)
    ribs = [(0, r * 0.72), (0.06, r), (0.2, r), (0.23, r * 0.84)]
    for i in range(5):
        t = 0.29 + 0.09 * i
        ribs += [(t, r * 0.84), (t + 0.01, r * 0.95), (t + 0.05, r * 0.95), (t + 0.06, r * 0.84)]
    ribs += [(0.77, r * 0.84), (0.8, r), (0.94, r), (1, r * 0.72)]
    spun(p.trim, "Hardware", at - Xv * half, at + Xv * half, ribs, 32)
    low = [(0, r * 0.7), (0.06, r * 0.97), (0.2, r * 0.97), (0.24, r * 0.8), (0.42, r * 0.8), (0.45, r * 0.93), (0.55, r * 0.93),
           (0.58, r * 0.8), (0.76, r * 0.8), (0.8, r * 0.97), (0.94, r * 0.97), (1, r * 0.7)]
    spun(p.far, "Hardware", at - Xv * half, at + Xv * half, low, 10)
    for s in (-1, 1):
        e = at + Xv * s * half
        spun(p.trim, "Accent", e - Xv * s * 0.2, e + Xv * s * 0.4, [(0, r * 0.84), (0.6, r * 0.84), (1, r * 0.7)], 32)
        spun(p.far, "Accent", e - Xv * s * 0.2, e + Xv * s * 0.39, [(0, r * 0.83), (0.6, r * 0.83), (1, r * 0.69)], 10)
        boltring(p.trim, e + Xv * s * 0.38, Yv, Zv * s, r * 0.66, 8, r * 0.1, 0.2, "Detail")
        spun(p.trim, "Primary", e + Xv * s * 0.3, e + Xv * s * 0.85, [(0, r * 0.46), (0.6, r * 0.48), (1, r * 0.38), (0.9, r * 0.27)], 24)
        spun(p.far, "Primary", e + Xv * s * 0.3, e + Xv * s * 0.84, [(0, r * 0.47), (1, r * 0.4)], 8)
        if eye:
            spun(p.trim, "Glow", e + Xv * s * 0.4, e + Xv * s * 1.0, [(0, r * 0.28), (0.6, r * 0.24), (1, r * 0.08)], 14)
            spun(p.far, "Glow", e + Xv * s * 0.4, e + Xv * s * 1.0, [(0, r * 0.28), (1, r * 0.12)], 8)


def resin_core(p, pts, radii, seed, sides=11):
    """The hot core: a faceted body of amber along a path, caged by thin dark roots."""
    path = curve([V(q) for q in pts], 4)
    rnd = random.Random(seed)
    rings = []
    n = len(path) - 1
    for i, c in enumerate(path):
        x = i / n * (len(radii) - 1)
        k = min(int(x), len(radii) - 2)
        rx, ry = [a + (b - a) * (x - k) for a, b in zip(radii[k], radii[k + 1])]
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        w = d.cross(Xv).normalized()
        u = w.cross(d)
        row = []
        for j in range(sides):
            a = TAU * (j + 0.5 * (i % 2)) / sides
            q = rnd.uniform(0.86, 1.12)
            row.append(tuple(c + u * math.cos(a) * rx * q + w * math.sin(a) * ry * q))
        rings.append(row)
    # Cut every ring fine, so the shading has points to work with.
    fine = []
    for a, b in zip(rings, rings[1:]):
        for s in range(3):
            row = []
            for j in range(sides):
                for h in range(3):
                    u0 = V(a[j]).lerp(V(a[(j + 1) % sides]), h / 3)
                    u1 = V(b[j]).lerp(V(b[(j + 1) % sides]), h / 3)
                    row.append(tuple(u0.lerp(u1, s / 3)))
            fine.append(row)
    fine.append([tuple(V(rings[-1][j]).lerp(V(rings[-1][(j + 1) % sides]), h / 3)) for j in range(sides) for h in range(3)])
    p.loft("Glow", FLAT, fine)
    return path


def plate(p, ch, at, up, out, w, h, shape, bend=0.3, thick=0.6, rim=None, rivets=True):
    """A floating armor plate: curved across, its half width given from bottom (-1) to top (1) by `shape`. Returns
    place(u, v, deep) to build on it, with u and v from -1 to 1."""
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out)

    def half(v):
        x = (min(max(v, -1), 1) + 1) / 2 * (len(shape) - 1)
        i = min(int(x), len(shape) - 2)
        return (shape[i] + (shape[i + 1] - shape[i]) * (x - i)) * w / 2

    def place(u, v, deep=thick):
        return at + up * v * h / 2 + side * u * half(v) + out * (deep - bend * w * u * u * 0.5)

    rings = []
    for i in range(11):
        v = -1 + i / 5
        front = [tuple(place(u, v, thick * (1.0 if abs(u) < 0.95 else 0.45))) for u in (-1, -0.82, -0.45, -0.1, 0.1, 0.45, 0.82, 1)]
        back = [tuple(place(u, v, 0)) for u in (1, 0.5, 0, -0.5, -1)]
        rings.append(front + back)
    p.loft(ch, FLAT, rings)
    if rim:
        edge = [place(-1, -1 + i / 6, thick * 0.6) for i in range(13)] + [place(1, 1 - i / 6, thick * 0.6) for i in range(13)]
        pipe(p, rim, edge + [edge[0]], 0.2, 7, 1)
    if rivets:
        for u in (-0.72, 0.72):
            for v in (-0.62, 0.62):
                rivet_(p, place(u, v), out, 0.34, "Accent")
    return place


def scute(p, place, u, v, size, long, ch="Primary", tip=0.75):
    """A bony bump of the hide: a keeled little horn that points down the leg."""
    a = place(u, v)
    up = (place(u, v + 0.05) - a).normalized()
    out = (place(u, v, 1.6) - a).normalized()
    side = up.cross(out)
    def ring_(c, w, hgt):
        return [tuple(c + side * w), tuple(c + out * hgt), tuple(c - side * w), tuple(c - out * 0.15)]
    p.loft(ch, FLAT, [ring_(a + up * long * 0.5, size * 0.25, size * 0.15), ring_(a, size * 0.55, size * 0.5),
                      ring_(a - up * long * 0.35, size * 0.4, size * tip), ring_(a - up * long * 0.62, 0.05, size * tip * 0.55)])


def fang(p, root, way, long, r, ch="Primary", bend=(0, 0, -0.35), sides=8):
    root, way, bend = V(root), V(way).normalized(), V(bend)
    mid = root + way * long * 0.55
    p.horn(ch, [root, mid, root + way * long + bend * long], [r, r * 0.7, 0.05], sides)


# ---------------------------------------------------------------- thigh

FAN = [0.5, 0.8, 1.0, 1.0, 0.8]  # pointed low, broad high
SHARD = [0.25, 0.7, 0.95, 1.0, 0.7]


def mount(p):
    """The top: a dark turntable and a bronze collar with bolts. The far model keeps its round shape."""
    spun(p, "Hardware", (0, 0, 25), (0, 0, 23.4), [(0, 4.3), (0.15, 4.75), (0.8, 4.75), (1, 4.2)], 16)
    spun(p, "Accent", (0, 0, 23.5), (0, 0, 22.7), [(0, 4.5), (0.6, 4.5), (1, 3.8)], 14)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        spun(p, "Detail", (math.cos(a) * 4.55, math.sin(a) * 4.55, 24.2), (math.cos(a) * 5.0, math.sin(a) * 5.0, 24.2), [(0, 0.42), (1, 0.3)], 6)


def thigh(p):
    d = (KNEE - HIP).normalized()
    front = V((0, -d.z, d.y))
    front = front if front.y > 0 else -front

    def on(t):
        return HIP.lerp(KNEE, t)

    for s in (-1, 1):  # yoke cheeks from the mount down to the hip
        f = face((s * 3.0, -0.7, 21.3), (0, -s, 0), Z, (s, 0, 0))
        p.slab("Hardware", f, box(-2.0, -2.4, 2.0, 2.1, 0.8), 0.9, 0.2)
        for u in (-1.2, 1.2):
            p.trim.bolt(f, u, 1.2, 0.9, 0.34)
    drum(p, HIP, 3.0, 4.6)

    # The hot core down the middle of the thigh.
    resin_core(p, [on(0.12) + front * 0.4, on(0.45) + front * 0.9, on(0.72) + front * 0.6, on(0.9)], [(1.9, 1.9), (2.8, 2.7), (2.2, 2.0), (1.2, 1.2)], 3)
    # Femur frame: two dark beams beside the core, bronze clamp bands and feed hoses.
    for s in (-1, 1):
        a, b = HIP + V((s * 2.9, 0, -1.0)), KNEE + V((s * 2.9, -0.4, 1.2))
        pipe(p.far, "Hardware", [a, a.lerp(b, 0.5) - front * 0.8, b], 0.75, 6, 1)
        p.trim.horn("Hardware", [a, a.lerp(b, 0.5) - front * 0.8, b], [0.85, 0.7, 0.9], 8)
        for t in (0.3, 0.55, 0.78):
            c = a.lerp(b, t) - front * 0.8 * math.sin(math.pi * t)
            collar(p, c, d, 1.1)
        hose(p, [HIP + V((s * 2.2, -2.6, -1.6)), on(0.38) + Xv * s * 2.6 - front * 2.6, on(0.66) + Xv * s * 2.0 - front * 1.6, on(0.82) + Xv * s * 1.8 - front * 0.6], 0.3)
    for t, rx in ((0.36, 3.0), (0.64, 2.95)):
        c = on(t) + front * 0.8
        path = [c + Xv * math.cos(TAU * i / 20) * rx + front * math.sin(TAU * i / 20) * rx * 0.98 for i in range(21)]
        pipe(p, "Accent", path, 0.3, 8, 1)
        for i in (2, 8, 12, 18):
            rivet_(p, path[i], path[i] - c, 0.45, "Detail")

    # Front: three plates of bleached bone that float off the core, each with a ridge of hide and teeth.
    spots = [
        (V((0, 3.55, 19.3)), V((0, -0.28, 1)), 8.0, 6.4, [0.55, 0.85, 1.0, 0.95, 0.62]),
        (V((0, 5.35, 13.0)), V((0, -0.14, 1)), 8.6, 5.4, [0.55, 0.9, 1.0, 1.0, 0.75]),
        (V((0, 5.45, 7.9)), V((0, 0.12, 1)), 6.2, 4.0, [0.35, 0.7, 0.95, 1.0, 0.8]),
    ]
    for i, (at, up, w, h, shape) in enumerate(spots):
        out = V((0, up.z, -up.y))
        base, inlay = ("Secondary", "Primary") if i == 2 else ("Primary", "Secondary")
        place = plate(p, base, at, up, out, w, h, shape, 0.42, 0.9)
        hide = plate(p, inlay, at + out * 0.85, up, out, w * 0.42, h * 0.84, [0.4, 0.8, 1.0, 0.9, 0.55], 0.25, 0.55, "Accent", False)
        for v in (-0.5, 0.05, 0.6):
            scute(p, hide, 0, v, w * 0.17, h * 0.34, "Secondary" if i == 2 else "Primary")
        for s in (-1, 1):
            for v in (-0.45, 0.4):
                a = place(s * 0.97, v, 0.35)
                fang(p, a - Xv * s * 0.4, V((s * 0.55, -0.15, -0.8)), 1.9, 0.55, "Primary", (-s * 0.1, -0.1, 0))
            if i < 2 and (s > 0) == (i != 1):  # a crack in the old bone
                pipe(p.far, "Hardware", [place(s * 0.5, 0.92, 0.98), place(s * 0.75, 0.55, 0.98), place(s * 0.6, 0.3, 0.98), place(s * 0.8, -0.05, 0.98)], 0.19, 4, 1)
            bar(p, at - out * 2.4 + Xv * s * 1.6, place(s * 0.45, -0.1, 0.3), 0.26)
    for z, y in ((16.4, 5.0), (10.2, 6.2)):  # bronze hinges between the plates
        spun(p, "Accent", (-1.9, y, z), (1.9, y, z), [(0, 0.3), (0.05, 0.62), (0.2, 0.62), (0.22, 0.4), (0.78, 0.4), (0.8, 0.62), (0.95, 0.62), (1, 0.3)], 14)
        for s in (-1, 1):
            bar(p, (s * 1.2, y, z), (s * 1.2, y - 3.0, z + 0.3), 0.32, "Hardware")

    # Flanks: a hide plate with rows of scutes over the upper thigh and a bone blade low down.
    for s in (-1, 1):
        out = Xv * s
        flank_ = plate(p, "Secondary", V((s * 4.45, 0.9, 14.0)), -d, out, 5.0, 7.4, [0.35, 0.75, 1.0, 1.0, 0.7], 0.2, 0.6, "Accent")
        for u, v in ((-0.3, 0.55), (0.35, 0.3), (-0.3, 0.0), (0.35, -0.28), (-0.2, -0.55)):
            scute(p, flank_, u, v, 1.25, 2.3, "Secondary", 0.8)
        low = plate(p, "Primary", V((s * 3.85, 1.7, 7.4)), -d, out, 3.6, 4.8, SHARD, 0.2, 0.6)
        fang(p, low(0, -0.8, 0.3), V((0, 0.2, -1)), 2.2, 0.7)
        scute(p, low, 0, 0.2, 1.3, 2.6, "Primary", 0.6)
        bar(p, on(0.45) + Xv * s * 2.2, V((s * 4.4, 0.9, 13.2)), 0.3, "Hardware")
        bar(p, on(0.74) + Xv * s * 2.0, V((s * 3.9, 1.7, 7.6)), 0.3, "Hardware")

    # The haunch at the back: two big plates of dark hide with rows of scutes, amber between them.
    resin_core(p, [(0, -2.6, 19.0), (0, -3.6, 15.0), (0, -2.6, 10.5)], [(1.6, 1.4), (2.6, 2.3), (1.2, 1.1)], 9)
    for at, up, w, h, shape in (
        (V((0, -5.0, 18.0)), V((0, 0.3, 1)), 7.8, 6.2, [0.6, 0.95, 1.0, 0.85, 0.5]),
        (V((0, -4.9, 11.8)), V((0, -0.3, 1)), 7.0, 5.0, [0.35, 0.65, 0.95, 1.0, 0.8]),
    ):
        out = V((0, -up.z, up.y))
        place = plate(p, "Secondary", at, up, out, w, h, shape, 0.5, 0.9, "Accent")
        for u, rows in ((0, (-0.55, -0.02, 0.5)), (-0.55, (-0.28, 0.27)), (0.55, (-0.28, 0.27))):
            for v in rows:
                scute(p, place, u, v, 1.5 if u == 0 else 1.25, 2.6 if u == 0 else 2.0, "Primary" if u == 0 else "Secondary")
        for s in (-1, 1):
            bar(p, at - out * 2.6 + Xv * s * 1.4, place(s * 0.4, 0.0, 0.3), 0.28)
    for s in (-1, 1):  # bone spurs at the hips of the haunch
        fang(p, (s * 2.9, -4.6, 20.2), (s * 0.25, -0.7, -0.6), 3.0, 0.75)

    # The ram behind the thigh.
    joint(p, (-2.3, -3.4, 10.4), (2.3, -3.4, 10.4), 0.9)
    for s in (-1, 1):
        ram(p, (s * 1.4, -3.4, 10.4), (s * 1.4, -0.9, 3.4), 0.75, 0.42)
    joint(p, (-2.3, -0.9, 3.4), (2.3, -0.9, 3.4), 0.75)
    bar(p, (0, -0.9, 3.4), on(0.9), 0.55, "Hardware")


# ---------------------------------------------------------------- shin and the skull on the knee


def skull(p):
    """See `head`. It is drawn a little smaller and grown about its middle."""
    centre = V((0, 5.4, 1.0))
    grow = Matrix.Translation(centre) @ Matrix.Diagonal((1.2, 1.0, 1.08, 1)) @ Matrix.Translation(-centre)
    with p.placed(grow), p.far.placed(grow), p.trim.placed(grow):
        head(p)
    for s in (-1, 1):
        bar(p, KNEE + V((s * 2.0, 0, 0)), (s * 1.3, 5.1, 2.0), 0.45)
        bar(p, KNEE + V((s * 1.2, 0.5, -2.0)), (s * 0.9, 5.2, -2.6), 0.35, "Hardware")


def head(p):
    """The tyrant's skull as the knee guard: the back of the head up, the snout down over the shin, the jaws toward the leg."""
    # (z, half width, front y, back y)
    cran = [(6.6, 1.5, 6.4, 4.9), (5.9, 2.9, 7.1, 4.3), (4.4, 3.35, 7.5, 3.9), (2.9, 2.6, 7.2, 4.4), (1.6, 1.9, 7.35, 4.9),
            (-0.4, 1.75, 7.6, 5.0), (-2.4, 1.6, 7.55, 5.0), (-3.6, 1.45, 7.25, 5.1), (-4.4, 0.9, 6.7, 5.4)]
    rings = []
    for z, w, f, b in cran:
        h = f - b
        rings.append([(-w, b, z), (-w * 1.0, b + h * 0.45, z), (-w * 0.72, b + h * 0.8, z), (-w * 0.3, f - 0.1, z), (0, f + 0.15, z),
                      (w * 0.3, f - 0.1, z), (w * 0.72, b + h * 0.8, z), (w, b + h * 0.45, z), (w, b, z), (w * 0.4, b - 0.2, z), (-w * 0.4, b - 0.2, z)])
    p.loft("Primary", FLAT, rings)
    for s in (-1, 1):
        # Eye: a dark socket in a heavy bone ring with the amber eye in it.
        e = V((s * 2.45, 6.15, 3.9))
        out = V((s * 0.72, 0.68, 0.1)).normalized()
        u = out.orthogonal().normalized()
        w = out.cross(u)
        spun(p.far, "Hardware", e - out * 0.3, e + out * 0.6, [(0, 1.15), (1, 1.05)], 12)
        spun(p.far, "Glow", e + out * 0.5, e + out * 1.0, [(0, 0.7), (0.7, 0.56), (1, 0.2)], 10)
        pipe(p.far, "Primary", [e + out * 0.6 + u * math.cos(TAU * i / 12) * 1.12 + w * math.sin(TAU * i / 12) * 1.12 for i in range(13)], 0.3, 4, 1)
        # Brow horn and cheek bar.
        p.horn("Secondary", [(s * 2.2, 6.6, 5.0), (s * 3.1, 6.6, 5.7), (s * 3.3, 5.6, 6.9)], [0.8, 0.55, 0.08], 8)
        p.horn("Primary", [(s * 3.0, 4.6, 4.8), (s * 3.45, 5.2, 3.0), (s * 2.6, 5.6, 1.7)], [0.75, 0.6, 0.35], 8)
        # The hole before the eye, and the nostril.
        f = face((s * 1.8, 6.3, 1.0), (0, -s, 0), Z, (s, 0, 0))
        p.slab("Hardware", f, [(-0.8, -1.0), (0.3, -0.7), (0.65, 0.9), (-0.5, 0.75)], 0.12, 0.03)
        spun(p, "Hardware", (s * 0.75, 6.6, -3.1), (s * 1.0, 7.75, -3.35), [(0, 0.5), (1, 0.38)], 9)
        # The gum line and the teeth, long and short, out over the leg.
        pipe(p, "Secondary", [(s * 2.5, 5.0, 2.4), (s * 2.0, 5.5, 0.6), (s * 1.9, 5.5, -2.0), (s * 1.3, 5.6, -3.9)], 0.5, 8, 3)
        for z, long, x in ((1.6, 1.5, 2.0), (0.35, 2.2, 1.75), (-0.9, 1.6, 1.7), (-2.15, 2.0, 1.62), (-3.3, 1.45, 1.4)):
            fang(p, (s * (x * 0.6 + 1.0), 5.45, z), (s * 0.5, -0.82, -0.28), long * 1.2, 0.55, "Primary", (0, 0, -0.22), 7)
    # A frill of dark hide behind the head, with a bone horn on each point: it frames the skull.
    for s in (-1, 1):
        f = face((s * 2.6, 4.2, 3.6), (0, 1, 0), Z, (s, 0, 0))
        p.slab("Secondary", f, [(-1.9, 4.1), (-0.5, 2.0), (-2.2, 1.0), (-0.4, -0.2), (-1.8, -2.2), (1.0, -1.6), (1.4, 2.6)], 0.7, 0.18)
        for y, z, dy, dz in ((2.4, 7.5, -0.6, 0.7), (2.1, 4.7, -0.9, 0.3), (2.5, 1.5, -0.8, -0.4)):
            fang(p, (s * 2.95, y + 0.35, z - 0.2), (s * 0.15, dy, dz), 1.5, 0.45, "Primary", (0, 0, 0), 7)
    # A ridge of hide bumps down the snout, between the two nose bones.
    for z, y, size in ((5.3, 7.3, 0.9), (2.9, 7.3, 0.7), (1.3, 7.45, 0.75), (-0.3, 7.65, 0.75), (-1.9, 7.65, 0.65)):
        p.loft("Secondary", FLAT, [[(-size * 0.55, y - 0.2, zz), (0, y + h_, zz), (size * 0.55, y - 0.2, zz), (0, y - 0.5, zz)]
                                   for zz, h_ in ((z + size, 0.0), (z + size * 0.2, 0.28), (z - size * 0.55, 0.3), (z - size * 0.8, 0.05))])
    for s in (-1, 1):
        pipe(p, "Hardware", [(s * 1.0, 7.5, 1.6), (s * 0.85, 7.7, -0.6), (s * 0.9, 7.5, -2.6)], 0.12, 5, 3)
        # The lower jaw, open a little, in dark hide with teeth that point up into the gap.
        p.horn("Secondary", [(s * 2.7, 2.9, 2.2), (s * 2.3, 2.9, -0.6), (s * 1.7, 3.3, -3.2), (s * 0.5, 4.0, -5.4)], [0.85, 0.75, 0.6, 0.4], 8)
        for z, y, x in ((0.5, 3.2, 2.4), (-1.2, 3.35, 2.1), (-2.9, 3.6, 1.75)):
            fang(p, (s * x, y, z), (s * 0.3, 0.45, 0.85), 1.5, 0.45, "Primary", (0, 0, 0), 6)


def shin(p):
    d = (ANKLE - KNEE).normalized()
    front = V((0, -d.z, d.y))
    front = front if front.y > 0 else -front

    def on(t):
        return KNEE.lerp(ANKLE, t)

    drum(p, KNEE, 2.75, 3.9)
    skull(p)
    resin_core(p, [on(0.08), on(0.3) + front * 0.4, on(0.62) + front * 0.2, on(0.9)], [(1.5, 1.5), (2.5, 2.5), (2.0, 2.1), (1.1, 1.1)], 11)
    # Tibia: two dark posts beside the core, with bronze clamps.
    for s in (-1, 1):
        a, b = KNEE + V((s * 2.7, -0.6, -1.4)), ANKLE + V((s * 2.5, 0, 0.8))
        bar(p, a, b, 0.55, "Hardware")
        for t in (0.25, 0.5, 0.75):
            c = a.lerp(b, t)
            collar(p, c, d, 0.95)
        hose(p, [KNEE + V((s * 1.8, -2.2, -1.4)), on(0.35) + Xv * s * 1.9 - front * 2.6, on(0.62) + Xv * s * 1.6 - front * 2.3, ANKLE + V((s * 1.5, -1.6, 1.2))], 0.3)

    # The front of the shin: five bone plates that float off the core, each with a pair of ribs that reach around it.
    spine = curve([V((0, 5.0, -6.3)), V((0, 4.5, -8.8)), V((0, 2.9, -12.3)), V((0, 1.0, -15.8))], 8)

    def along_(t):
        x = t * (len(spine) - 1)
        i = min(int(x), len(spine) - 2)
        return spine[i].lerp(spine[i + 1], x - i), (spine[i] - spine[i + 1]).normalized()

    for k, (t, w) in enumerate(((0.05, 5.4), (0.35, 5.8), (0.66, 5.0), (0.96, 3.8))):
        at, up = along_(t)
        out = V((0, up.z, -up.y))
        place = plate(p, "Primary", at, up, out, w, 2.55, [0.55, 0.9, 1.0], 0.48, 0.85, None, False)
        scute(p, place, 0, 0.1, 1.15, 2.1, "Secondary", 0.8)
        for s in (-1, 1):
            rivet_(p, place(s * 0.6, 0.2), out, 0.3, "Detail")
            a = place(s * 0.92, 0.1, 0.4)
            reach = w * 0.5
            p.horn("Primary", [a, a + V((s * 0.75, -1.5, -0.35)), V((s * (reach * 0.95), at.y - 3.3, at.z - 1.0)), V((s * (reach * 0.55), at.y - 4.5, at.z - 1.9))],
                   [0.6, 0.55, 0.42, 0.08], 8)
        bar(p, at - out * 2.2, at + out * 0.2, 0.42, "Hardware")

    # The calf: dark hide with rows of scutes, floating off the back of the core.
    for at, up, w, h, shape in (
        (V((0, -4.0, -4.2)), V((0, 0.42, 1)), 8.0, 6.0, [0.65, 0.95, 1.0, 0.85, 0.5]),
        (V((0, -5.3, -10.2)), V((0, -0.06, 1)), 7.0, 5.2, [0.3, 0.65, 0.95, 1.0, 0.8]),
    ):
        out = V((0, -up.z, up.y)).normalized()
        place = plate(p, "Secondary", at, up, out, w, h, shape, 0.5, 0.95, "Accent")
        for u, rows in ((0, (-0.5, 0.05, 0.6)), (-0.56, (-0.2, 0.36)), (0.56, (-0.2, 0.36))):
            for v in rows:
                scute(p, place, u, v, 1.5 if u == 0 else 1.25, 2.5 if u == 0 else 1.9, "Primary" if u == 0 else "Secondary")
        for s in (-1, 1):
            bar(p, at - out * 2.8 + Xv * s * 1.4, place(s * 0.4, 0.0, 0.3), 0.3)
    # The spur: a great hooked claw of bone at the back.
    taper(p.far, "Accent", [(0, -4.4, -11.4), (0, -5.5, -11.0), (0, -6.1, -10.4)], [1.35, 1.2, 1.05], 8)
    taper(p.far, "Primary", [(0, -5.8, -10.8), (0, -7.0, -8.8), (0, -7.6, -6.0), (0, -7.2, -3.6)], [0.95, 0.78, 0.5, 0.1], 6)

    # Side plates over the knee end and the calf.
    for s in (-1, 1):
        out = Xv * s
        knee_ = plate(p, "Secondary", V((s * 4.45, 1.0, -3.6)), Zv + Yv * 0.2, out, 3.6, 4.4, SHARD, 0.2, 0.6, "Accent", False)
        for v in (0.45, -0.1, -0.6):
            scute(p, knee_, 0, v, 1.1, 1.7, "Secondary", 0.8)
        low = plate(p, "Primary", V((s * 3.8, -1.4, -10.0)), Zv + Yv * 0.35, out, 3.2, 5.8, [0.2, 0.6, 0.9, 1.0, 0.65], 0.2, 0.6)
        scute(p, low, 0, 0.2, 1.3, 3.0, "Primary", 0.6)
        bar(p, on(0.2) + Xv * s * 2.2, V((s * 4.5, 1.0, -3.6)), 0.3, "Hardware")
        bar(p, on(0.52) + Xv * s * 2.0, V((s * 3.9, -1.4, -10.0)), 0.3, "Hardware")

    # The ram behind the shin.
    joint(p, (-2.0, -5.0, -12.4), (2.0, -5.0, -12.4), 0.85)
    for s in (-1, 1):
        ram(p, (s * 1.2, -5.0, -12.4), (s * 1.2, -4.6, -18.0), 0.62, 0.4)
    bar(p, (0, -4.6, -18.0), ANKLE, 0.6, "Hardware")
    joint(p, (-1.9, -4.6, -18.0), (1.9, -4.6, -18.0), 0.7)
    bar(p, on(0.66), (0, -5.0, -12.4), 0.5, "Hardware")


# ---------------------------------------------------------------- foot


def toe(p, root, knuckle, tip, r):
    """A toe: a dark core, one bone plate over it, one bronze knuckle pin and one great black claw. All of it is a clean low
    shape that the far model keeps."""
    a, b, c = V(root), V(knuckle), V(tip)
    way = V((c.x - a.x, c.y - a.y, 0)).normalized()
    side = way.cross(Zv)
    k = p.far
    taper(k, "Hardware", [a, b, c.lerp(b, 0.25)], [r * 0.85, r * 0.72, r * 0.5], 5)
    rings = []
    for q, w, h in ((a.lerp(b, 0.15), 0.75, 0.55), (a.lerp(b, 0.7), 1.1, 1.0), (b.lerp(c, 0.25), 1.0, 0.95), (b.lerp(c, 0.7), 0.7, 0.55)):
        q = q + Zv * r * 0.3
        rings.append([tuple(q + side * r * w * u + Zv * r * h * v) for u, v in ((-1, 0), (-0.7, 0.75), (0, 1), (0.7, 0.75), (1, 0), (0, -0.2))])
    k.loft("Primary", FLAT, rings)
    spun(k, "Accent", b - side * r * 1.3 + Zv * 0.1, b + side * r * 1.3 + Zv * 0.1, [(0, r * 0.35), (0.12, r * 0.55), (0.88, r * 0.55), (1, r * 0.35)], 8)
    claw = [b.lerp(c, 0.55), c + way * 0.6 + Zv * 0.5, c + way * 1.55 - Zv * 0.3, c + way * 1.75 - Zv * 1.45]
    taper(k, "Hardware", claw, [r * 0.72, r * 0.6, r * 0.38, 0.12], 6)


def foot(p):
    drum(p, ANKLE + V((0, 0, -0.9)), 2.15, 3.5)
    # The amber heart of the foot, under an arch of bone.
    resin_core(p, [(0, -2.4, -20.6), (0, -0.2, -21.7), (0, 2.2, -22.4)], [(1.8, 1.4), (2.5, 1.5), (1.4, 1.0)], 17)
    p.slab("Hardware", face((0, -1.0, -23.2), X, Y, Z), box(-2.2, -2.2, 2.2, 2.0, 0.7), 0.7, 0.15)  # the sole under the heart
    for s in (-1, 1):
        f = face((s * 2.75, -1.8, -21.2), (0, -s, 0), Z, (s, 0, 0))
        p.far.slab("Secondary", f, [(-2.5, -1.3), (-0.6, -2.2), (1.9, -1.2), (1.3, 1.7), (-0.9, 1.9)], 0.65, 0.18)
        p.trim.bolt(f, 0.0, 0.4, 0.65, 0.45)
    plate(p, "Primary", (0, 0.7, -20.3), (0, -0.8, 0.6), (0, 0.6, 0.8), 5.4, 3.4, [0.7, 1.0, 0.75], 0.45, 0.65, None, False)
    toe(p, (0, 0.6, -21.8), (0, 3.7, -22.0), (0, 5.8, -23.5), 1.45)
    for s in (-1, 1):
        toe(p, (s * 1.6, -0.2, -22.1), (s * 3.5, 2.4, -22.3), (s * 4.3, 4.3, -23.6), 1.2)
    # The heel: a spur toe to the back.
    toe(p, (0, -3.0, -21.6), (0, -4.6, -21.9), (0, -5.6, -23.5), 1.3)


def build():
    b = Remake("ExtinctionLeg", (12, 16, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.0, 0.6), Secondary=(0.1, 0.6), Accent=(0.85, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    mount(b.node("keepmount", soft=0))
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        p = b.node(name)
        p.far = b.node(f"keep{name}", soft=0)  # clean closed shapes that the far model keeps as they are
        p.trim = b.node(f"trim{name}", ornament=True)  # only close up
        make(p)
    return b
