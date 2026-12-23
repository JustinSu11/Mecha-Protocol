"""Raptor Leg (Extinction, set Fossil): the leg of a giant raptor, its bones held in honey amber and clamped together like a museum
mount, with its own black and bronze armor floating a hand's width off them.

The bones follow a dromaeosaur's hind leg: a femur with an inward head, a tibia with its cnemial crest and a thin fibula beside it,
the metatarsus, and a foot that walks on its toes with the second toe's sickle claw held up
(https://en.wikipedia.org/wiki/Deinonychus). The amber holds what real amber holds, insects and ferns
(https://www.amnh.org/exhibitions/amber)."""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Extinction"
# Black armor, bronze, old ivory, pinkish gold (the game turns gold to mustard), dark steel and honey amber.
PAINTS = dict(Primary="#2b2e37", Secondary="#a8713a", Ivory="#dccaa0", Gold="#eaa772", Hardware="#141519", Detail="#6f7883", Glow="#e8790f")
GLOW = "#e8790f"
PLAIN = 9000
ARMOR = ("Primary", "Secondary", "Gold")
STEEL = ("Detail", "Hardware")
MESHES = {
    "Primary.Thigh": [("thigh", ARMOR)],
    "Accent.Thigh": [("thigh", ("Ivory",))],
    "Detail.Thigh": [("thigh", STEEL)],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ARMOR)],
    "Accent.Shin": [("shin", ("Ivory",))],
    "Detail.Shin": [("shin", STEEL)],
    "Glow.Shin": [("shin", ("Glow",))],
    # The knee and shin guards: they breathe in the scene.
    "Secondary.Shin": [("guard", ARMOR + STEEL)],
    "Primary.Foot": [("foot", ARMOR)],
    "Accent.Foot": [("foot", ("Ivory",))],
    "Detail.Foot": [("foot", STEEL)],
    "Glow.Foot": [("foot", ("Glow",))],
}

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, 0, 21.0)), V((0, -8, 3)), V((0, 4, -17))


def rounded(v):
    return [round(c, 2) for c in v]


# What is caught in the amber, as capsules (from, to, radius): the dark shapes of the shading.
DARK = []


def capsule(a, b, r, out):
    DARK.append((rounded(a), rounded(b), r, rounded(out)))


def fern(at, up, out, size):
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    up = (up - out * up.dot(out)).normalized()
    side = up.cross(out)
    capsule(at, at + up * size, 0.2, out)
    for i in range(4):
        base = at + up * size * (0.06 + 0.25 * i)
        reach = size * 0.4 * (1 - i * 0.18)
        for s in (-1, 1):
            capsule(base + side * s * 0.2, base + side * s * reach + up * reach * 0.45, 0.24, out)


def insect(at, up, out, size):
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    up = (up - out * up.dot(out)).normalized()
    side = up.cross(out)
    capsule(at - up * size * 0.4, at, size * 0.2, out)
    capsule(at + up * size * 0.3, at + up * size * 0.38, size * 0.16, out)
    for s in (-1, 1):
        capsule(at, at + side * s * size * 0.75 - up * size * 0.45, size * 0.12, out)
        for k in (-0.25, 0.1, 0.35):
            knee = at + side * s * size * 0.45 + up * size * k
            capsule(at + up * size * k * 0.4, knee, 0.24, out)
            capsule(knee, knee + side * s * size * 0.18 + up * size * k * 0.9, 0.24, out)


def amber_shade(point, facing):
    """Dark and bright zones of the resin, a tone for each facet, and the caught things as brown silhouettes."""
    q, f = V(point), V(facing)
    for a, b, r, out in DARK:
        a, b, out = V(a), V(b), V(out)
        d = b - a
        t = max(0.0, min(1.0, (q - a).dot(d) / max(d.length_squared, 1e-6)))
        off = q - a - d * t
        deep = off.dot(out)
        if abs(deep) < 1.3 and (off - out * deep).length < r:
            return 0.02
    return 0.46 + 0.5 * noise.noise(q * 0.33) + 0.42 * noise.noise(f * 2.3 + V((3.1, 1.7, 5.2)))


STEPS = [(0.2, 0.06, 0.0), (0.52, 0.2, 0.0), (0.84, 0.38, 0.0), (1.0, 0.57, 0.03), (1.0, 0.82, 0.26)]


def amber_color(glow):
    paint = linear(glow)

    def shade(at, facing):
        way = min(max(amber_shade(at, facing), 0), 1) * (len(STEPS) - 1)
        i = min(int(way), len(STEPS) - 2)
        color = [a + (b - a) * (way - i) for a, b in zip(STEPS[i], STEPS[i + 1])]
        return tuple(min(1, a / b) if b else 1 for a, b in zip(linear(coded_neon(color)), paint))

    return shade


SHADES = {"Glow": amber_color(GLOW)}


def lump(p, ch, at, size, rough=0.12, sub=3, turn=None):
    """A knob of bone: a ball with swellings and dents."""
    at, size = V(at), V(size)
    made = bmesh.ops.create_icosphere(p.mesh[ch], subdivisions=sub, radius=1)["verts"]
    for v in made:
        n = v.co.normalized()
        k = 1 + rough * 2 * noise.noise(n * 1.7 + at * 0.31)
        w = V((n.x * size.x, n.y * size.y, n.z * size.z)) * k
        if turn:
            w = turn @ w
        v.co = at + w


def tri(bm, a, b, c, cuts=7):
    """One flat facet, cut into small triangles so that the shading has points to work with."""
    rows = []
    for i in range(cuts + 1):
        rows.append([bm.verts.new(a + (b - a) * ((i - j) / cuts) + (c - a) * (j / cuts)) for j in range(i + 1)])
    for i in range(cuts):
        for j in range(i + 1):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1]))
            if j < i:
                bm.faces.new((rows[i][j], rows[i + 1][j + 1], rows[i][j + 1]))


def amber(p, a, b, radii, holes, seed, sides=11, steps=6):
    """A thick faceted sleeve of resin around a bone from a to b, with chips broken out so that the bone shows.
    `holes` are (share along, angle, half share, half angle). Angle 0 is +x, a quarter turn is the leg's front."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    u = (Xv - d * Xv.dot(d)).normalized()
    w = u.cross(d)
    if w.y < 0:
        w = -w
    rnd = random.Random(seed)

    def radius(t):
        x = t * (len(radii) - 1)
        i = min(int(x), len(radii) - 2)
        return [m + (n - m) * (x - i) for m, n in zip(radii[i], radii[i + 1])]

    grid = []
    for i in range(steps + 1):
        row = []
        for j in range(sides):
            t = i / steps + (rnd.uniform(-0.2, 0.2) / steps if 0 < i < steps else 0)
            ang = TAU * (j + rnd.uniform(-0.2, 0.2) + 0.5 * (i % 2)) / sides
            rx, ry = radius(t)
            k = rnd.uniform(0.91, 1.09)
            mid = a.lerp(b, t)
            way = u * math.cos(ang) * rx + w * math.sin(ang) * ry
            row.append((mid + way * k, mid + way * 0.62, t, ang))
        grid.append(row)

    def open_(t, ang):
        for ht, ha, dt, da in holes:
            off = math.atan2(math.sin(ang - ha), math.cos(ang - ha))
            if ((t - ht) / dt) ** 2 + (off / da) ** 2 < 1:
                return True
        return False

    faces = []
    for i in range(steps):
        for j in range(sides):
            q = [grid[i][j], grid[i][(j + 1) % sides], grid[i + 1][(j + 1) % sides], grid[i + 1][j]]
            for f in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                t = sum(c[2] for c in f) / 3
                ang = math.atan2(sum(math.sin(c[3]) for c in f), sum(math.cos(c[3]) for c in f))
                if not open_(t, ang):
                    faces.append(f)
    edges = {}
    for f in faces:
        for k in range(3):
            key = frozenset((id(f[k]), id(f[(k + 1) % 3])))
            edges[key] = None if key in edges else (f[k], f[(k + 1) % 3])
    bm = p.mesh["Glow"]
    for f in faces:
        tri(bm, f[0][0], f[1][0], f[2][0])
    # The broken edges: a wall from the skin down toward the bone.
    for edge in edges.values():
        if edge:
            m, n = edge
            tri(bm, n[0], m[0], m[1], 2)
            tri(bm, n[0], m[1], n[1], 2)


def shard_(p, at, way, long, r):
    """A pointed piece of resin that grew out of the sleeve."""
    at, way = V(at), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    ring_ = [at + (u * math.cos(TAU * i / 5) + v * math.sin(TAU * i / 5)) * r + way * long * 0.35 for i in range(5)]
    bm = p.mesh["Glow"]
    for i in range(5):
        tri(bm, ring_[i], ring_[(i + 1) % 5], at + way * long, 3)
        tri(bm, ring_[(i + 1) % 5], ring_[i], at - way * 0.3, 2)


def crack(p, points, r=0.11):
    pipe(p, "Hardware", points, lambda t: r * (0.35 + math.sin(math.pi * (0.08 + 0.84 * t))), 5, 2)


def rivet_(p, at, way, r=0.3, ch="Gold"):
    at, way = V(at), V(way).normalized()
    spun(p, ch, at - way * 0.15, at + way * r * 1.1, [(0, r), (0.6, r), (0.8, r * 0.75), (1, r * 0.3)], 8)


def bar(p, a, b, r, ch="Detail"):
    """A steel rod of the mount with a collar and a nut at each end."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(p, ch, a, b, [(0, r), (1, r)], 10)
    for e, s in ((a, 1), (b, -1)):
        spun(p, "Hardware", e, e + d * s * r * 2.4, [(0, r * 1.5), (0.2, r * 1.85), (0.8, r * 1.85), (1, r * 1.3)], 8)


def clamp(p, at, way, rx, ry, wide=0.55):
    """A museum clamp: a steel band around a bone, with ears and bolts on both sides."""
    at, way = V(at), V(way).normalized()
    u = (Xv - way * Xv.dot(way)).normalized()
    w = u.cross(way)
    path = [at + u * math.cos(TAU * i / 20) * rx + w * math.sin(TAU * i / 20) * ry for i in range(21)]
    for off, ch, r in ((0, "Detail", wide * 0.62), (wide * 0.8, "Hardware", wide * 0.3), (-wide * 0.8, "Hardware", wide * 0.3)):
        pipe(p, ch, [q + way * off for q in path], r, 8, 1)
    for s in (-1, 1):
        c = at + u * s * (rx + 0.25)
        spun(p, "Detail", c - u * s * 0.3, c + u * s * 0.6, [(0, 0.85), (0.7, 0.85), (1, 0.6)], 8)
        rivet_(p, c + u * s * 0.55, u * s, 0.45)


def drum(p, at, r, half):
    """The joint drum: a dark barrel, a bronze flange, a ring of bolts and a gold hub with an amber eye."""
    at = V(at)
    spun(
        p,
        "Hardware",
        at - Xv * half,
        at + Xv * half,
        [(0, r * 0.7), (0.08, r), (0.25, r), (0.3, r * 0.82), (0.7, r * 0.82), (0.75, r), (0.92, r), (1, r * 0.7)],
        32,
    )
    for s in (-1, 1):
        e = at + Xv * s * half
        spun(p, "Secondary", e - Xv * s * 0.2, e + Xv * s * 0.45, [(0, r * 0.82), (0.6, r * 0.82), (1, r * 0.66)], 32)
        spun(p, "Gold", e + Xv * s * 0.3, e + Xv * s * 0.95, [(0, r * 0.42), (0.6, r * 0.45), (1, r * 0.33), (0.9, r * 0.24)], 24)
        spun(p, "Glow", e + Xv * s * 0.5, e + Xv * s * 1.1, [(0, r * 0.24), (0.6, r * 0.19), (1, r * 0.05)], 16)
        boltring(p, e + Xv * s * 0.4, Yv, Zv * s, r * 0.62, 7, r * 0.11, 0.2, "Detail")


def shield(p, at, up, out, w, h, layers=2, tip=0.25):
    """A floating plate of armor: a curved black shield with a gold edge and rivets, a bronze plate on it and a gold keel."""
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out)

    def half(v):  # half width along the height, pointed at the bottom
        pts = [(-1, tip), (-0.55, 0.72), (0.05, 0.9), (0.5, 1.0), (0.82, 0.82), (1, 0.62)]
        for (a, x), (b, y) in zip(pts, pts[1:]):
            if v <= b:
                return (x + (y - x) * (v - a) / (b - a)) * w / 2
        return w * 0.31

    def plate_(ch, scale, lift, thick):
        def place(u, v, deep):
            return at + up * v * h / 2 * scale + side * u * half(v) * scale + out * (lift + deep - 0.28 * w * scale * u * u * 0.5)

        rings = []
        for i in range(13):
            v = -1 + i / 6
            front = [tuple(place(u, v, thick * (1.0 if abs(u) < 0.95 else 0.5))) for u in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)]
            back = [tuple(place(u, v, 0)) for u in (1, 0.5, 0, -0.5, -1)]
            rings.append(front + back)
        p.loft(ch, FLAT, rings)
        return place

    base = plate_("Primary", 1, 0, 0.55)
    edge = [base(-1, -1 + i / 6, 0.45) for i in range(13)] + [base(1, 1 - i / 6, 0.45) for i in range(13)]
    pipe(p, "Gold", edge + [edge[0]], 0.23, 8, 1)
    for u in (-0.82, 0.82):
        for v in (-0.5, 0.05, 0.6):
            rivet_(p, base(u, v, 0.55), out, 0.27)
    if layers > 1:
        top = plate_("Secondary", 0.64, 0.6, 0.45)
        pipe(p, "Hardware", [top(u, 0.3, 0.55) for u in (-0.9, -0.45, 0, 0.45, 0.9)], 0.14, 6, 2)
        pipe(p, "Hardware", [top(u, -0.35, 0.55) for u in (-0.9, -0.45, 0, 0.45, 0.9)], 0.14, 6, 2)
        for u in (-0.65, 0.65):
            rivet_(p, top(u, 0.68, 0.45), out, 0.24)
        keel = [top(0, v, 0.45) for v in (-0.85, -0.4, 0.1, 0.55, 0.85)]
        pipe(p, "Gold", keel, lambda t: 0.1 + 0.3 * math.sin(math.pi * t), 8, 3)
        lump(p, "Gold", top(0, 0.3, 0.55), (0.42, 0.42, 0.42), 0.0, 2)


def thigh(p):
    d = (KNEE - HIP).normalized()
    front = V((0, -d.z, d.y))
    front = front if front.y > 0 else -front

    def on(t):
        return HIP.lerp(KNEE, t)

    # The mount that hangs on the mech, and the hip drum.
    p.slab("Primary", frame((0, 0, 23.8), Xv, Yv), box(-5, -4.8, 5, 4.8, 1.5), 1.2, 0.3)
    p.slab("Secondary", frame((0, 0, 23.3), Xv, Yv), box(-4.2, -4, 4.2, 4, 1.2), 0.55, 0.15)
    for x in (-4, 4):
        for y in (-3.6, 0, 3.6):
            rivet_(p, (x, y, 24.52), Zv, 0.4)
    drum(p, HIP, 3.0, 4.1)
    # Femur: the head turns inward from a neck, a crest on the front, a fourth trochanter behind, two condyles at the knee.
    p.horn("Ivory", [HIP + V((-2.6, 0, -0.6)), on(0.09), on(0.2)], [1.3, 1.7, 2.2], 14)
    lump(p, "Ivory", HIP + V((-2.9, 0, -0.4)), (1.6, 1.9, 1.9), 0.07)
    lump(p, "Ivory", on(0.14) + V((1.2, 0, 0)) + front * 0.6, (2.1, 2.3, 2.6), 0.13)
    p.horn("Ivory", [on(0.14), on(0.4) + front * 0.5, on(0.68) + front * 0.35, on(0.9)], [2.4, 1.85, 1.8, 2.3], 14)
    p.horn("Ivory", [on(0.3) - front * 1.6, on(0.42) - front * 2.5, on(0.54) - front * 1.5], [0.4, 0.8, 0.3], 8)
    for s in (-1, 1):
        lump(p, "Ivory", on(0.91) + Xv * s * 1.7 - front * 0.3, (1.45, 2.0, 2.1), 0.1)
        lump(p, "Hardware", on(0.885) + Xv * s * 2.95 - front * 0.2, (0.3, 0.75, 0.95), 0.2, 2)
        pipe(
            p,
            "Ivory",
            [on(0.2) + Xv * s * 1.8 + front, on(0.45) + Xv * s * 1.6 + front * 1.1, on(0.8) + Xv * s * 1.8 + front * 0.6],
            0.34,
            7,
        )
        crack(
            p,
            [
                on(0.3) + Xv * s * 2.05,
                on(0.4) + Xv * s * 1.95 + front * 0.5,
                on(0.47) + Xv * s * 1.9 + front * 0.2,
                on(0.58) + Xv * s * 1.82 - front * 0.4,
            ],
        )
        crack(p, [on(0.66) + Xv * s * 1.9 + front * 0.8, on(0.74) + Xv * s * 1.95, on(0.82) + Xv * s * 2.2 + front * 0.3])
    # The resin around the shaft, broken open on both sides.
    amber(
        p,
        on(0.19),
        on(0.82),
        [(2.7, 2.8), (3.6, 4.2), (3.45, 4.5), (2.9, 3.2)],
        [(0.55, 0.15, 0.3, 0.8), (0.45, math.pi - 0.15, 0.3, 0.8), (1.0, 1.6, 0.2, 0.9), (0.0, 4.4, 0.2, 0.9)],
        3,
    )
    for t, ang, long in ((0.3, -1.6, 2.6), (0.55, -1.8, 2.3), (0.46, -1.2, 1.6)):
        way = V((math.cos(ang), 0, 0)) - front * abs(math.sin(ang))
        shard_(p, on(t) + way.normalized() * 3.3, way + V((0, 0, 0.35)), long, 1.25)
    for s in (-1, 1):
        side = Xv * s
        for t, lean, make, size in ((0.62, -0.75, fern, 4.8), (0.32, -0.6, insect, 3.0), (0.62, 0.9, insect, 2.6)):
            out = (side * math.cos(lean) + front * math.sin(lean)).normalized()
            make(on(t) + out * 3.7, -d, out, size)
    # The museum mount: clamps at both ends of the shaft and rods to the drums.
    clamp(p, on(0.19), d, 3.0, 3.1)
    clamp(p, on(0.815), d, 3.15, 3.0)
    for s in (-1, 1):
        bar(p, HIP + V((s * 3.7, -1.9, -0.8)), on(0.19) + Xv * s * 3.2 - front * 1.0, 0.42)
        bar(p, KNEE + V((s * 4.0, 0.3, 0.3)), on(0.815) + Xv * s * 3.5, 0.5)
        braid(
            p,
            [HIP + V((s * 3.2, 2.6, -0.4)), on(0.16) + Xv * s * 2.4 + front * 3.6, on(0.3) + Xv * s * 1.0 + front * 4.0],
            0.26,
            "Gold",
            "Hardware",
        )
    # Its own armor, a hand's width off: a shield in front of the upper thigh, one at each side of the hip, two tassets behind.
    shield(p, on(0.36) + front * 5.3, -d, front, 6.4, 8.0)
    shield(p, on(0.73) + front * 4.8, -d, front, 4.4, 4.4, 1)
    for s in (-1, 1):
        shield(p, on(0.3) + Xv * s * 4.1 + front * 2.3, -d, Xv * s, 4.6, 7.8)
        bar(p, on(0.3) + front * 1.8, on(0.3) + Xv * s * 4.2 + front * 2.3, 0.28, "Hardware")
        shield(p, on(0.1) + Xv * s * 4.5 - front * 1.4, -d, Xv * s, 3.6, 4.2, 1)
        bar(p, on(0.1), on(0.1) + Xv * s * 4.5 - front * 1.4, 0.28, "Hardware")
    bar(p, on(0.24) + front * 1.6, on(0.3) + front * 5.3, 0.3, "Hardware")
    bar(p, on(0.7) + front * 1.6, on(0.72) + front * 4.9, 0.3, "Hardware")


def shin(p):
    d = (ANKLE - KNEE).normalized()
    front = V((0, -d.z, d.y))
    front = front if front.y > 0 else -front

    def on(t):
        return KNEE.lerp(ANKLE, t)

    drum(p, KNEE, 2.45, 3.6)
    # Tibia: a broad head with its cnemial crest, a shaft that thins and a flat foot end.
    lump(p, "Ivory", on(0.11) + front * 0.2, (2.2, 2.4, 2.4), 0.12)
    p.horn(
        "Ivory", [on(0.08) + front * 0.4, on(0.17) + front * 2.5, on(0.3) + front * 1.7, on(0.4) + front * 0.4], [0.9, 1.35, 0.8, 0.3], 8
    )
    p.horn("Ivory", [on(0.11), on(0.35) + front * 0.5, on(0.65) + front * 0.35, on(0.89)], [2.1, 1.5, 1.35, 1.8], 14)
    for s in (-1, 1):
        lump(p, "Ivory", on(0.9) + Xv * s * 1.25, (1.25, 1.6, 1.6), 0.09)
        lump(p, "Hardware", on(0.12) + Xv * s * 2.15, (0.3, 0.7, 0.85), 0.2, 2)
        crack(
            p,
            [
                on(0.3) + Xv * s * 1.65,
                on(0.43) + Xv * s * 1.6 + front * 0.6,
                on(0.52) + Xv * s * 1.5 + front * 0.3,
                on(0.64) + Xv * s * 1.45 - front * 0.3,
            ],
        )
        pipe(p, "Ivory", [on(0.2) - front * 1.5 + Xv * s, on(0.5) - front * 0.9 + Xv * s * 0.9, on(0.82) - front * 1.1 + Xv * s], 0.32, 7)
    # Fibula: the thin second bone at the outer side, with its flat head.
    lump(p, "Ivory", on(0.12) + Xv * 2.7 - front * 0.9, (0.85, 1.25, 1.35), 0.1)
    p.horn(
        "Ivory",
        [on(0.13) + Xv * 2.7 - front * 0.9, on(0.4) + Xv * 3.0 - front * 1.9, on(0.66) + Xv * 2.4 - front * 1.0, on(0.86) + Xv * 1.9],
        [0.8, 0.62, 0.5, 0.55],
        10,
    )
    amber(
        p,
        on(0.2),
        on(0.82),
        [(2.4, 2.6), (3.2, 3.9), (2.8, 3.1), (2.2, 2.3)],
        [(0.42, 0.2, 0.3, 0.8), (0.55, math.pi - 0.2, 0.3, 0.85), (0.0, 1.5, 0.2, 0.9), (1.0, 4.6, 0.22, 1.0)],
        11,
    )
    for t, ang, long in ((0.34, -1.5, 1.9), (0.52, -1.8, 1.5)):
        way = V((math.cos(ang), 0, 0)) - front * abs(math.sin(ang))
        shard_(p, on(t) + way.normalized() * 2.9, way - d * 0.5, long, 1.05)
    for s in (-1, 1):
        side = Xv * s
        for t, lean, make, size in ((0.58, -0.75, fern, 4.2), (0.34, -0.5, insect, 2.6)):
            out = (side * math.cos(lean) + front * math.sin(lean)).normalized()
            make(on(t) + out * 3.1, -d, out, size)
    clamp(p, on(0.2), d, 2.75, 2.9, 0.5)
    clamp(p, on(0.82), d, 2.5, 2.5, 0.5)
    for s in (-1, 1):
        bar(p, KNEE + V((s * 3.4, 0.4, -0.9)), on(0.2) + Xv * s * 2.95, 0.42)
        bar(p, ANKLE + V((s * 3.3, -0.4, 0.6)), on(0.82) + Xv * s * 2.75, 0.42)
    # A steel tendon down the back, like the strut of a mount.
    bar(p, KNEE + V((0, -0.6, -2.0)), on(0.5) - front * 4.3, 0.45)
    bar(p, on(0.5) - front * 4.3, ANKLE + V((0, -2.2, 0.3)), 0.34)


def guard(p):
    """The knee guard behind the knee, the shin guard down the front of the shin and two wings at its sides."""
    d = (ANKLE - KNEE).normalized()
    front = V((0, -d.z, d.y))
    front = front if front.y > 0 else -front

    def on(t):
        return KNEE.lerp(ANKLE, t)

    back = V((0, -1, -0.1))
    for s in (-1, 1):
        bar(p, on(0.56) + front * 1.0, on(0.56) + Xv * s * 4.1 + front * 1.9, 0.28, "Hardware")
    shield(p, KNEE + V((0, -1.75, -0.2)), Zv, back, 5.6, 5.8, 1, 0.45)
    p.horn("Gold", [KNEE + V((0, -1.7, 0.6)), KNEE + V((0, -1.7, 2.2)), KNEE + V((0, -1.2, 4.0))], [0.55, 0.4, 0.08], 8)
    shield(p, on(0.45) + front * 4.6, -d, front, 5.0, 9.0)
    shield(p, on(0.75) + front * 4.0, -d, front, 4.0, 4.4, 1)
    for s in (-1, 1):
        shield(p, on(0.17) + Xv * s * 4.2 + front * 0.6, -d, Xv * s, 4.0, 4.8, 1)
        shield(p, on(0.56) + Xv * s * 4.0 + front * 1.9, -d, Xv * s, 4.0, 7.2)


def toe(p, root, way, long, r):
    """A toe of three bones with knobbed knuckles, on a steel pin, ending in a black claw."""
    root, way = V(root), V(way).normalized()
    pts = [root, root + way * long * 0.45, root + way * long * 0.77, root + way * long]
    zs = [-22.6, -23.6, -23.7, -23.6]
    pts = [V((q.x, q.y, z)) for q, z in zip(pts, zs)]
    for i in range(3):
        a, b = pts[i], pts[i + 1]
        k = r * (1 - 0.14 * i)
        p.horn("Ivory", [a.lerp(b, 0.08), a.lerp(b, 0.5) + Zv * 0.15, a.lerp(b, 0.92)], [k, k * 0.72, k * 0.9], 10)
        lump(p, "Ivory", a, (k * 1.12, k * 1.12, k * 1.15), 0.08, 2)
        # A steel saddle over each knuckle, with its bolt.
        spun(p, "Detail", a + Zv * k * 0.7, a + Zv * (k + 0.45), [(0, k * 0.75), (0.6, k * 0.75), (1, k * 0.45)], 8)
        rivet_(p, a + Zv * (k + 0.45), Zv, 0.28)
    end = pts[-1]
    lump(p, "Secondary", end, (r * 0.8, r * 0.8, r * 0.8), 0.0, 2)
    p.horn(
        "Hardware",
        [end, end + way * 0.85 + Zv * 0.35, end + way * 1.6 - Zv * 0.3, end + way * 2.0 - Zv * 1.3],
        [r * 0.82, r * 0.62, r * 0.38, 0.06],
        10,
    )
    # A pad under the toe, so it can carry a mech.
    a, b = pts[1], pts[3]
    spun(p, "Hardware", V((a.x, a.y, -24.45)), V((b.x, b.y, -24.45)), [(0, 0.2), (0.1, 0.55), (0.9, 0.55), (1, 0.2)], 8)


def foot(p):
    drum(p, ANKLE, 2.2, 3.3)
    ball_ = V((0, 4.8, -21.8))
    # Three long foot bones side by side, the middle one pinched at the top as in raptors.
    for x, r0, r1 in ((-1.55, 1.05, 1.05), (0, 0.55, 1.15), (1.55, 1.05, 1.05)):
        a, b = ANKLE + V((x * 0.8, 0.1, -1.2)), ball_ + V((x * 1.35, 0.2, 0))
        p.horn("Ivory", [a, a.lerp(b, 0.5) + V((0, 0.5, 0)), b], [r0, r0 * 0.3 + r1 * 0.55, r1], 10)
        lump(p, "Ivory", b, (1.0, 1.2, 1.15), 0.08, 2)
    clamp(p, V((0, 4.3, -19.3)), ball_ - ANKLE, 2.6, 1.7, 0.45)
    bar(p, (-3.6, 4.8, -21.8), (3.6, 4.8, -21.8), 0.55)
    toe(p, (-0.6, 4.4, -22.6), (-0.06, 1, 0), 3.4, 1.25)
    toe(p, (-2.5, 4.2, -22.6), (-0.45, 0.9, 0), 3.3, 1.15)
    toe(p, (-2.6, 3.8, -22.6), (-0.42, -0.9, 0), 4.2, 1.1)
    toe(p, (2.6, 3.8, -22.6), (0.35, -0.95, 0), 4.0, 1.0)
    # The second toe, held up, with the great sickle claw.
    a, b, c = V((2.7, 5.2, -21.8)), V((3.7, 6.0, -20.8)), V((3.9, 6.4, -18.9))
    p.horn("Ivory", [a, a.lerp(b, 0.5), b], [1.2, 0.85, 1.1], 10)
    p.horn("Ivory", [b, b.lerp(c, 0.5), c], [1.05, 0.8, 1.0], 10)
    for q in (a, b):
        lump(p, "Ivory", q, (1.2, 1.2, 1.2), 0.08, 2)
    lump(p, "Secondary", c, (1.15, 1.15, 1.15), 0.0, 2)
    claw = [c, c + V((0.1, 1.4, 1.9)), c + V((0.1, 2.9, 0.6)), c + V((-0, 3.0, -2.2)), c + V((0, 2.2, -4.2))]
    p.horn("Hardware", claw, [1.3, 1.2, 0.95, 0.55, 0.05], 10, 0.55, (0, 0, 1))
    pipe(p, "Gold", [q + V((-0.05, 0, 0.0)) + V((0, 0.0, 0.85 - 0.2 * i)) for i, q in enumerate(claw[:4])], 0.13, 6, 4)
    # A toe cap of armor over the root of the toes, floating like the rest.
    shield(p, (0.4, 7.4, -19.4), V((0, -0.8, 0.65)), V((0, 0.65, 0.8)), 5.0, 3.6, 1, 0.55)
    bar(p, (0.4, 5.0, -21.0), (0.4, 7.2, -19.6), 0.3, "Hardware")
    # The heel pad.
    spun(p, "Hardware", (0, 4.2, -25), (0, 4.2, -23.4), [(0, 2.4), (0.35, 2.6), (1, 1.4)], 16)


def build():
    DARK.clear()
    b = Remake("ExtinctionReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(
        Primary=(0.55, 0.32), Secondary=(0.8, 0.34), Gold=(0.85, 0.28), Ivory=(0.0, 0.55), Hardware=(0.5, 0.3), Detail=(0.85, 0.35)
    )
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    guard(b.node("guard"))
    foot(b.node("foot"))
    b.spots["dark"] = DARK
    return b
