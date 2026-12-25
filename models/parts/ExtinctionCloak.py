"""ExtinctionCloak, "Hollow Shroud". A heavy cloak that still hangs as if somebody wore it, and nobody is there.
Two great halves of cast cloth fall from a shoulder line to a wide torn hem, each in five deep folds that swirl round the empty
middle, as if the wearer had just spun round and vanished. Bone toggles sit in the valleys, iron hoops hold the shape from
inside, chains hang with their weight, and torn pieces float free. Green light from the middle falls on the insides of the folds.
The halves hang over a black iron foot without touching it. The mech is at -z, y is forward, the slits look front and back."""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Extinction"
PAINTS = dict(
    Primary="#d9d0b6", Secondary="#102c48", Accent="#47536b", Hardware="#14171d", Detail="#78849a", Ivory="#d9d0b6", Rock="#0d243c"
)
ALL = ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Ivory", "Rock")
# The two halves of the cloak float and breathe on their own, and so does the light inside each.
MESHES = {
    "Primary.HaloA": [("clothR*", ALL)],
    "Primary.HaloB": [("clothL*", ALL)],
    "Glow.HaloA": [("clothR*", ("Glow",))],
    "Glow.HaloB": [("clothL*", ("Glow",))],
    "Hardware": [("*", ALL)],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#46e678"
PLAIN = 12000
# How many long folds each half has.
FOLDS = 5


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def table(rows, z):
    """A smooth line through (height, value) pairs."""
    if z <= rows[0][0]:
        return rows[0][1]
    for i, ((a, r), (b, s)) in enumerate(zip(rows, rows[1:])):
        if z <= b:
            before, after = rows[max(0, i - 1)], rows[min(len(rows) - 1, i + 2)]
            m, n = (s - before[1]) / (b - before[0]), (after[1] - r) / (after[0] - a)
            t, d = (z - a) / (b - a), b - a
            return r * (2 * t**3 - 3 * t**2 + 1) + m * d * (t**3 - 2 * t**2 + t) + s * (3 * t**2 - 2 * t**3) + n * d * (t**3 - t**2)
    return rows[-1][1]


# How far the middle of the cloth is from the axis: a narrow neck, two shoulders, a fall, and a hem that the spin throws out.
BODY = ((-5.0, 6.05), (-3.2, 5.05), (-1.0, 4.15), (1.5, 3.8), (3.4, 4.0), (4.6, 3.45), (5.5, 2.55), (6.3, 1.85), (6.6, 1.9))
# How deep the folds are: nearly flat at the neck, deep caves at the hem.
DEEP = ((-5.0, 1.95), (-2.5, 1.65), (0.5, 1.2), (3.0, 0.85), (4.8, 0.55), (6.3, 0.15))
# Half of each slit, in degrees.
FRONT_SLIT = ((-5.0, 56), (-1.0, 46), (3.0, 43), (6.5, 45))
BACK_SLIT = ((-5.0, 24), (0.0, 17), (3.0, 16), (6.3, 28))
TOP = 6.55


def swirl(z):
    """How far the spin has carried the cloth round at a height, in degrees. The hem lags far behind the shoulders."""
    return -42 * ease((4.0 - z) / 9.0) ** 1.35 - 12 * min(1.0, max(0.0, (4.0 - z) / 9.0))


def wave(s):
    """The section of the folds: a broad round crest and a narrow deep valley."""
    return abs(math.sin(math.pi * s)) ** 0.62


def place(side, f, z, lift=0.0):
    """A point of one half: f runs from the back slit (0) to the front slit (1), z is the height."""
    front, back = table(FRONT_SLIT, z), table(BACK_SLIT, z)
    deg = -90 + back + f * (180 - front - back)
    if side < 0:
        deg = 180 - deg
    s = f * FOLDS + 0.12 * math.sin(f * 9.0 + side) * ease((3 - z) / 6)
    k = int(min(FOLDS - 1, max(0, s)))
    # no two folds are alike
    big = (1.0, 0.8, 1.12, 0.86, 1.02)[(k + (2 if side < 0 else 0)) % 5]
    deep = table(DEEP, z) * big
    w = wave(s)
    # the crests lean over in the direction of the spin, which undercuts them
    deg += swirl(z) + 5.0 * w * ease((3.5 - z) / 6)
    r = table(BODY, z) + deep * (w - 0.66) + lift
    a = math.radians(deg)
    # the shoulders are broader than the chest is deep
    broad = ease((z - 1.5) / 3.5)
    return Vector((math.cos(a) * r * (1 + 0.12 * broad), math.sin(a) * r * (1 - 0.13 * broad), z))


def hem(side, f):
    """Where the torn lower edge is: the crests hang lowest, and it is ripped in long ragged points."""
    s = f * FOLDS
    k = int(min(FOLDS - 1, max(0, s)))
    low = (-3.1, -4.3, -2.7, -4.1, -3.4)[(k + (3 if side < 0 else 0)) % 5]
    # every fold ends in a long torn tongue of its own
    u = s - k
    return low + 1.25 * abs(2 * u - 1) ** 1.6 + 0.3 * abs(((f * 11 + side * 0.31) % 1.0) - 0.5)


def lit_at(at, normal):
    """How much light from the empty middle falls on a point of the inside: most on what faces it from near by."""
    to = Vector((0, 0, min(3.0, max(-1.0, at.z)))) - at
    facing = max(0.0, normal.normalized().dot(to.normalized()))
    far = math.hypot(math.hypot(at.x, at.y) - 2.6, (at.z - 2.0) * 0.42)
    return min(1.0, (0.12 + 0.88 * facing**1.6) * max(0.05, 1.2 - far / 3.3))


def veil(k):
    """The colors of the lining: ghost green near the middle that sinks to black."""
    steps = [(0.0, 0.012, 0.014), (0.0, 0.11, 0.07), (0.04, 0.4, 0.2), (0.27, 0.9, 0.47)]
    way = k * 3
    i = min(int(way), 2)
    return tuple(a + (b - a) * (way - i) for a, b in zip(steps[i], steps[i + 1]))


# The empty shape, as it is seen from the front and from behind: (half width, height), from the middle of the neck round to the
# hem. A short wide neck that is cut off flat, broad square shoulders, and a body that falls straight and a little out. No head.
FIGURE = ((0.0, 4.75), (0.88, 4.75), (0.95, 3.85), (2.45, 3.3), (2.75, 2.9), (2.72, 2.05), (2.34, 1.55), (2.36, 0.0), (2.6, -4.9))


def depth_in(x, z):
    """How far inside the empty shape a point is from its edge. The hem is no edge: the shape ends there in mist."""
    x, best = abs(x), 9.0
    for (ax, az), (bx, bz) in zip(FIGURE, FIGURE[1:]):
        ex, ez = bx - ax, bz - az
        h = min(1.0, max(0.0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez)))
        best = min(best, math.hypot(x - ax - ex * h, z - az - ez * h))
    return best


def mix(a, b, t):
    return tuple(i + (j - i) * t for i, j in zip(a, b))


def shade(at, normal):
    black = 0.0
    if abs(at.y) < 0.2 and abs(at.x) < 2.8 and -5.6 < at.z < 4.95:
        # nothing at all in the middle: its edge is soft with the green of the mist, and lower down the mist takes it
        deep, low = ease(depth_in(at.x, at.z) / 0.55) ** 0.7, ease((-0.8 - at.z) / 3.4)
        color = mix(mix((0.07, 0.56, 0.3), (0.0, 0.0, 0.0), deep), (0.01, 0.34, 0.19), low)
        # the darkest that `coded_neon` gives is a gray in the bright arena, so the middle goes down to a real black
        black = deep * (1 - low)
    else:
        color = veil(lit_at(at, normal))
    return tuple(min(1, a / b) * (1 - black) for a, b in zip(linear(coded_neon(color)), linear(GLOW)))


SHADES = {"Glow": shade}


def cloth(q, ch, point, nu, nv, thick, lining="Glow"):
    """A thick plate from point(u, v). Its outer side is `ch`, its inner side `lining`, which catches the light."""
    grid = [[point(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    norms = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            du = grid[j][min(nu, i + 1)] - grid[j][max(0, i - 1)]
            dv = grid[min(nv, j + 1)][i] - grid[max(0, j - 1)][i]
            row.append(du.cross(dv).normalized())
        norms.append(row)
    sign = 1 if sum(norms[nv // 2][i].dot(Vector((grid[nv // 2][i].x, grid[nv // 2][i].y, 0))) for i in range(nu + 1)) > 0 else -1

    def side(bm, way):
        made = [[bm.verts.new(grid[j][i] + norms[j][i] * (sign * way * thick * 0.5)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                loop = (made[j][i], made[j][i + 1], made[j + 1][i + 1], made[j + 1][i])
                bm.faces.new(loop if sign * way > 0 else loop[::-1])

    side(q.mesh[ch], 1)
    side(q.mesh[lining], -1)
    # the cut edge all round
    bm = q.mesh[ch]
    rim = (
        [(0, i) for i in range(nu)]
        + [(j, nu) for j in range(nv)]
        + [(nv, i) for i in range(nu, 0, -1)]
        + [(j, 0) for j in range(nv, 0, -1)]
    )
    pairs = [
        (bm.verts.new(grid[j][i] + norms[j][i] * thick * 0.5 * sign), bm.verts.new(grid[j][i] - norms[j][i] * thick * 0.5 * sign))
        for j, i in rim
    ]
    for (a, b), (c, d) in zip(pairs, pairs[1:] + pairs[:1]):
        bm.faces.new((a, b, d, c) if sign > 0 else (c, d, b, a))


def around(deg, r, z):
    a = math.radians(deg)
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def outward(at):
    return Vector((at.x, at.y, 0)).normalized()


def dome(q, ch, at, n, r):
    """A rivet: a domed head on a washer."""
    spun(q, ch, at - n * 0.06, at + n * r, [(0, r * 1.15), (1, r * 0.35)], 6)


def chain(q, pts, big=0.34, wire=0.1):
    """Heavy links along a line, each turned a quarter against the one before."""
    lengths = [(b - a).length for a, b in zip(pts, pts[1:])]
    total, step = sum(lengths), big * 1.35
    count = max(2, int(total / step))

    def at(d):
        for (a, b), l in zip(zip(pts, pts[1:]), lengths):
            if d <= l:
                return a.lerp(b, d / l), (b - a).normalized()
            d -= l
        return pts[-1], (pts[-1] - pts[-2]).normalized()

    for i in range(count):
        c, t = at((i + 0.5) * total / count)
        u = t.orthogonal().normalized() if abs(t.z) > 0.9 else t.cross(Vector(Z)).normalized()
        if i % 2:
            u = t.cross(u).normalized()
        loop = [c + t * math.cos(TAU * j / 8) * big + u * math.sin(TAU * j / 8) * big * 0.62 for j in range(8)]
        pipe(q, "Detail" if i % 2 else "Accent", loop, wire * 1.1, 5, 1)


def toggle(trim, fine, a, b):
    """A clasp across a valley: two iron eye plates on the folds, an iron strap, and a bone peg pushed through it."""
    n = outward(a.lerp(b, 0.5))
    t = (b - a).normalized()
    up = n.cross(t).normalized()
    if up.z < 0:
        up = -up
    mid = a.lerp(b, 0.5) + n * 0.42
    for end in (a, b):
        trim.slab("Accent", face(end + outward(end) * 0.12, t, up, outward(end)), box(-0.36, -0.46, 0.36, 0.46, 0.18), 0.3, 0.06)
        dome(fine, "Detail", end + outward(end) * 0.27 + up * 0.22, outward(end), 0.11)
        dome(fine, "Detail", end + outward(end) * 0.27 - up * 0.22, outward(end), 0.11)
        pipe(trim, "Hardware", [end + outward(end) * 0.25, end.lerp(mid, 0.5) + n * 0.15, mid], 0.17, 7, 3)
    bar = face(mid + n * 0.14, t, up, n)
    half = min(0.7, (b - a).length * 0.38)
    trim.slab("Ivory", bar, box(-half, -0.21, half, 0.21, 0.09), 0.24, 0.07)
    trim.slab("Hardware", bar, box(-0.13, -0.3, 0.13, 0.3, 0.04), 0.36, 0.04)


def shred(q, trim, fine, side, deg, z, r, w, h, tip, seed):
    """A torn piece that floats on its own, curved like the cloth it came from."""
    rr = random.Random(seed)
    jag = [rr.random() for _ in range(9)]
    turn = math.degrees(w / r)

    def point(u, v, lift=0.0):
        k = u * 8
        i = min(7, int(k))
        ragged = jag[i] + (jag[i + 1] - jag[i]) * (k - i)
        low = -h * 0.5 - 1.5 * jag[i | 1 if i < 7 else 7] * max(0.0, 1.0 - abs(k - (i | 1))) + 0.3 * ragged
        high = h * 0.5 - 0.75 * jag[8 - i] - 0.5 * u
        zz = low + (high - low) * v
        a = deg + turn * (u - 0.5) * (0.22 + 0.78 * min(1.0, v * 1.25)) + tip * (v - 0.5) * 1.6
        rad = r + 1.05 * (wave(u * 2) - 0.66) + 0.3 * (1 - v) + lift
        return around(a, rad, z + zz)

    cloth(q, "Secondary", point, 16, 8, 0.34)
    pipe(q, "Rock", [point(u / 16, 1.0) for u in range(17)], 0.32, 9, 1)
    pipe(trim, "Ivory", [point(u / 16, 0.1, 0.2) for u in range(17)], 0.13, 7, 1)
    for i in range(4):
        at = point(0.14 + 0.24 * i, 0.3, 0.17)
        dome(fine, "Detail", at, outward(at), 0.17)
    # a broken iron hoop it took along, and the eyes that held it
    pipe(trim, "Accent", [point(0.04 + 0.92 * i / 12, 0.66, 0.2) for i in range(13)], 0.17, 7, 1)
    for u in (0.2, 0.8):
        at = point(u, 0.66, 0.34)
        dome(fine, "Detail", at, outward(at), 0.24)


def build():
    b = Remake("ExtinctionCloak", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    b.spots.update(tails=[], glints=[])

    for side, name in ((1, "clothR"), (-1, "clothL")):
        q = b.node(name, (0, 0, 0), None, 0)
        q.bevel = 0
        # round pipes and chamfered plates, so no bevel: it cost the triangles that the cap then took from the whole mesh
        trim = b.node(f"{name}_trim", (0, 0, 0), None, 0)
        fine = b.node(f"{name}_fine", (0, 0, 0), None, 0, ornament=True)

        def height(f, v, side=side):
            low = hem(side, f)
            top = TOP - 0.25 * math.sin(math.pi * f) - 0.35 * f
            return low + (top - low) * v

        def skin(f, v, lift=0.0, side=side, height=height):
            return place(side, f, height(f, v), lift)

        # the great cloth: one piece, five folds, from the neck to the torn hem
        cloth(q, "Secondary", skin, FOLDS * 12, 26, 0.34)
        # thick rolled edges along both slits, and a lighter roll along the hem and the neck
        for f in (0.0, 1.0):
            edge = [skin(f, i / 26, 0.05) for i in range(27)]
            pipe(q, "Rock", edge, lambda w: 0.55 - 0.27 * w, 8, 1)
            for i in range(3, 34, 3):
                at = skin(abs(f - 0.035), i / 36, 0.2)
                dome(fine, "Detail", at, outward(at), 0.14)
        pipe(q, "Rock", [skin(i / 60, 0.004) for i in range(61)], 0.2, 6, 1)
        binding = lambda f, lift, side=side, height=height: place(side, f, max(height(f, 0.13), -3.0 + 0.0 * f), lift)
        pipe(trim, "Ivory", [binding(i / 45, 0.17) for i in range(46)], 0.1, 5, 1)
        for i in range(34):
            at = binding((i + 0.5) / 34, 0.17) - Vector((0, 0, 0.36))
            dome(fine, "Detail", at, outward(at), 0.15)
        pipe(q, "Rock", [skin(i / 30, 1.0) for i in range(31)], 0.34, 8, 1)
        # the shoulder line: a yoke of dark iron laid over the folds, edged with bone
        yoke = lambda u, w, skin=skin: skin(0.015 + 0.97 * u, 0.8 + 0.075 * w - 0.022 * math.sin(math.pi * u * FOLDS) ** 2, 0.27)
        cloth(trim, "Accent", yoke, FOLDS * 10, 2, 0.2, "Accent")
        pipe(trim, "Ivory", [yoke(i / 40, 0.0) for i in range(41)], 0.12, 5, 1)
        pipe(trim, "Accent", [yoke(i / 40, 1.0) for i in range(41)], 0.1, 5, 1)
        for i in range(FOLDS * 3):
            at = yoke((i + 0.5) / (FOLDS * 3), 0.55)
            dome(fine, "Detail", at + outward(at) * 0.08, outward(at), 0.13)
        # bone toggles deep in the valleys, at different heights
        for k, heights in ((1, (0.48,)), (3, (0.56,)), (4, (0.3,))):
            for v in heights:
                f = k / FOLDS
                toggle(trim, fine, skin(f - 0.07, v, 0.15), skin(f + 0.07, v - 0.015, 0.15))
        # hoops of dark iron inside, with a shoe at every valley: the frame that nobody fills
        for z in (3.4, 0.5, -2.4):
            ring_ = []
            for i in range(41):
                n = outward(place(side, i / 40, z))
                rad = table(BODY, z) - table(DEEP, z) * 0.75 - 0.5
                ring_.append(Vector((n.x * rad, n.y * rad, z)))
            pipe(trim, "Accent", ring_, 0.19, 8, 1)
            for i in (0, 40):
                spun(trim, "Ivory", ring_[i] - Vector((0, 0, 0.3)), ring_[i] + Vector((0, 0, 0.3)), [(0, 0.16), (0.5, 0.34), (1, 0.16)], 10)
            for k in range(1, FOLDS):
                at = ring_[k * 8]
                end = place(side, k / FOLDS, z, -0.1)
                pipe(trim, "Accent", [at, end], 0.15, 6, 1)
                spun(fine, "Detail", at - outward(at) * 0.25, at + outward(at) * 0.25, [(0, 0.2), (0.5, 0.3), (1, 0.2)], 8)
        # a great clasp at the front edge of each shoulder
        at = skin(0.955, 0.775, 0.45)
        n = outward(at)
        t = n.cross(Vector(Z)).normalized()
        plate = face(at + n * 0.05, t, Z, n)
        trim.slab(
            "Accent", plate, [(-0.75, 0.55), (-0.5, -0.45), (0.0, -0.95), (0.5, -0.45), (0.75, 0.55), (0.45, 0.8), (-0.45, 0.8)], 0.4, 0.1
        )
        frame_ = [(-0.45, 0.45), (-0.3, -0.25), (0.0, -0.5), (0.3, -0.25), (0.45, 0.45), (-0.45, 0.45)]
        pipe(trim, "Ivory", [at + n * 0.32 + t * x + Vector((0, 0, y)) for x, y in frame_], 0.11, 6, 1)
        pipe(trim, "Hardware", [at + n * 0.34 + Vector((0, 0, 0.6)), at + n * 0.34 - Vector((0, 0, 0.3))], 0.1, 6, 1)
        for x, y in ((-0.55, 0.6), (0.55, 0.6), (0.0, -0.74)):
            dome(fine, "Detail", at + n * 0.25 + t * x + Vector((0, 0, y)), n, 0.11)
        # a heavy chain that sags from that clasp across three folds to the back, and one that broke and hangs at the slit
        sag = [
            skin(0.95 - 0.66 * t, 0.75 - 0.27 * math.sin(math.pi * t) - 0.02 * t, 0.55 + 0.25 * math.sin(math.pi * t))
            for t in (i / 30 for i in range(31))
        ]
        chain(trim, sag, 0.42, 0.125)
        end = sag[-1]
        spun(trim, "Accent", end - outward(end) * 0.5, end + outward(end) * 0.15, [(0, 0.3), (0.7, 0.48), (1, 0.34)], 12)
        dome(fine, "Detail", end + outward(end) * 0.15, outward(end), 0.2)
        drop = [at + n * 0.1 + Vector((0, 0, -0.6 - 0.42 * i)) + n * 0.035 * i * i * 0.3 for i in range(9)]
        chain(trim, drop, 0.36, 0.11)
        low = drop[-1]
        spun(
            trim,
            "Accent",
            low + Vector((0, 0, 0.1)),
            low - Vector((0, 0, 0.95)),
            [(0, 0.12), (0.2, 0.3), (0.32, 0.22), (0.45, 0.45), (0.85, 0.5), (1, 0.28)],
            8,
        )
        b.spots["glints"].append([round(x, 2) for x in at + n * 0.6])
        for f in (0.1, 0.5, 0.9):
            b.spots["tails"].append([round(x, 2) for x in skin(f, 0.02)])
        # long torn strips that the spin throws out from the hem
        for f, long, drop_, wide in ((0.3, 46, 0.3, 0.7), (0.7, 56, 1.1, 0.55), (0.02, 34, 0.6, 0.55)):
            start = skin(f, 0.07)
            a0 = math.degrees(math.atan2(start.y, start.x))
            r0 = math.hypot(start.x, start.y)

            def strip(u, v, a0=a0, r0=r0, z0=start.z, long=long, drop_=drop_, wide=wide):
                w = wide * (1 - u) ** 0.7 + 0.03
                a = a0 - long * u
                rad = r0 - 0.3 + 0.6 * math.sin(math.pi * u * 0.85) + 0.18 * math.sin(u * 9)
                zz = z0 + drop_ * u + 0.55 * math.sin(u * 5.5) * u
                return around(a, rad + (v - 0.5) * 0.35 * math.sin(u * 7 + 1), zz + (v - 0.5) * 2 * w)

            cloth(q, "Rock", strip, 24, 3, 0.16)
    # four large torn pieces that hang free, joined to nothing
    for side, deg, z, r, w, h, tip, seed in (
        (1, 14, 6.0, 5.0, 3.4, 1.5, 10, 3),
        (1, -6, -0.4, 6.3, 3.0, 3.6, -18, 5),
        (-1, 178, 2.6, 6.3, 3.2, 3.2, 16, 8),
        (-1, 128, -3.6, 6.1, 2.6, 2.0, -10, 11),
    ):
        name = "clothR" if side > 0 else "clothL"
        parts = [made for node, made, _, _ in b.nodes if node in (name, f"{name}_trim", f"{name}_fine")]
        shred(*parts, side, deg, z, r, w, h, tip, seed)

    # ---- the shape of whoever wore it: a hollow that no light leaves, as flat as a hole. "keep" holds it in the plain model.
    void = b.node("keepvoid", (0, 0, 0), None, 0)

    def half(z):
        """How wide the shape is to each side at a height: the lowest edge of the outline that reaches it."""
        wide = 0.0
        for (ax, az), (bx, bz) in zip(FIGURE, FIGURE[1:]):
            if min(az, bz) <= z <= max(az, bz):
                wide = max(wide, max(ax, bx) if az == bz else ax + (bx - ax) * (z - az) / (bz - az))
        return wide

    rows = [-4.9, -4.2, -3.5, -2.8, -2.1, -1.4, -0.6, 0.2, 1.0, 1.55, 1.8, 2.05, 2.5, 2.9, 3.1, 3.3, 3.48, 3.66, 3.85, 4.3, 4.6, 4.75]
    bm = void.mesh["Glow"]
    for y in (-0.08, 0.08):
        grid = []
        for j, z in enumerate(rows):
            w = half(z)
            across = [max(0.0, w - d) for d in (0.0, 0.16, 0.34, 0.6)]
            across = [-x for x in across] + [-across[-1] * 0.5, 0.0, across[-1] * 0.5] + across[::-1]
            # the hem is torn into points that the mist eats
            grid.append([bm.verts.new((x, y, z - (0.55 if i % 2 else 0.0) if j == 0 else z)) for i, x in enumerate(across)])
        for low, high in zip(grid, grid[1:]):
            for i in range(len(low) - 1):
                loop = (low[i], low[i + 1], high[i + 1], high[i])
                bm.faces.new(loop if y < 0 else loop[::-1])

    # ---- the foot: the iron ring that holds the field, and the two prints
    def disc(q, ch, prof, n=8, turn=TAU / 16):
        q.loft(
            ch,
            FLAT,
            [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z) for i in range(n)] for z, r in prof + prof[:1]],
            False,
        )

    disc(p, "Hardware", [(-7.0, 0.3), (-7.0, 4.5), (-6.75, 4.85), (-6.4, 4.85), (-6.15, 4.3), (-6.15, 0.3)])
    disc(p, "Accent", [(-6.2, 3.45), (-6.2, 4.1), (-5.95, 4.05), (-5.95, 3.5)], 48, 0)
    disc(p, "Rock", [(-6.2, 0.2), (-6.2, 3.1), (-6.02, 2.95), (-6.02, 0.2)], 48, 0)
    disc(p, "Glow", [(-6.12, 3.18), (-6.12, 3.4), (-5.99, 3.4), (-5.99, 3.18)], 48, 0)
    for i in range(8):
        a = TAU * i / 8
        p.bolt(frame((math.cos(a) * 4.45, math.sin(a) * 4.45, -6.2), X, Y), 0, 0, 0, 0.2)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        d = around(math.degrees(a), 1, 0)
        # anchor posts that hold the field
        t = Vector((-d.y, d.x, 0))
        p.slab(
            "Accent", face(d * 4.05 + Vector((0, 0, -5.95)), t, Z, d), [(-0.34, -0.3), (0.34, -0.3), (0.2, 0.55), (-0.2, 0.55)], 0.36, 0.07
        )
        spun(p, "Detail", d * 4.22 + Vector((0, 0, -5.45)), d * 4.22 + Vector((0, 0, -5.12)), [(0, 0.2), (0.4, 0.25), (1, 0.08)], 8)
        spun(p, "Detail", d * 3.7 + Vector((0, 0, -6.3)), d * 3.7 + Vector((0, 0, -5.9)), [(0, 0.3), (0.6, 0.34), (1, 0.22)], 10)
    for i in range(4):
        a = 45 + 90 * i
        d = around(a, 1, 0)
        t = Vector((-d.y, d.x, 0))
        p.slab("Accent", face(d * 4.42 + Vector((0, 0, -6.55)), t, Z, d), box(-0.95, -0.38, 0.95, 0.38, 0.14), 0.3, 0.07)
        for k in range(4):
            p.slab(
                "Glow" if k in (1, 2) else "Hardware",
                face(d * 4.7 + t * (-0.54 + 0.36 * k) + Vector((0, 0, -6.55)), t, Z, d),
                box(-0.09, -0.22, 0.09, 0.22),
                0.1,
                0.02,
            )
        p.hose([around(a - 30, 2.4, -6.1), around(a - 22, 4.6, -5.55), around(a - 8, 4.6, -5.6), around(a, 3.8, -6.1)], 0.19, "Hardware")
    # two prints where someone stood: a sole and a heel each, rimmed in iron
    for s in (1, -1):
        for part, cy, w, h in (("sole", 0.55, 0.6, 0.95), ("heel", -1.15, 0.45, 0.5)):
            ring_ = [(s * 1.05 + math.cos(TAU * i / 20) * w, cy + math.sin(TAU * i / 20) * h) for i in range(20)]
            p.slab("Glow", frame((0, 0, -6.04), X, Y), ring_, 0.14, 0.04)
            pipe(p, "Detail", [(x, y, -5.93) for x, y in ring_ + ring_[:2]], 0.09, 6, 1)

    b.shine = dict(
        Primary=(0.1, 0.6),
        Secondary=(0.3, 0.5),
        Rock=(0.3, 0.52),
        Accent=(0.75, 0.34),
        Hardware=(0.6, 0.4),
        Detail=(0.85, 0.3),
        Ivory=(0.1, 0.55),
    )
    return b
