"""Sawhorse: a four-legged mech's leg nailed together from two old ones, two torn boards that spread toward the ground.

The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270). The finish follows improvised vehicle armour
(https://en.wikipedia.org/wiki/Improvised_vehicle_armour): torn sheets, crooked patches, weld beads, wire and straps.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5).

The other two Junk four-legged legs use the small pieces of this one."""

from kit.kit import inset
from kit.tier_junk import *  # noqa: F403

GRADE = "Junk"
PLAIN = 9000
MESHES = {}
for _node in ("thigh", "shin", "foot"):
    for _mesh, _colors in (
        ("Primary", ("Primary", "Red")),
        ("Secondary", ("Secondary",)),
        ("Accent", ("Accent",)),
        ("Detail", ("Detail", "Hardware")),
    ):
        MESHES[f"{_mesh}.{_node.title()}"] = [(_node, _colors), (f"keep{_node}", _colors)]

HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.14, 0, 7.88)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
CUFF, DOWN = V((12.2, 0, -9.7)), V((0.36, 0, -1)).normalized()
SIDE = V((0, 1, 0))


def P(x, z, y=0.0):
    return V((x, y, z))


# ---------------------------------------------------------------- small pieces


def bolt(q, at, way, r=0.38, ch="Detail"):
    at, way = V(at), V(way).normalized()
    spun(q, ch, at - way * 0.12, at + way * 0.42, [(0, r * 1.05), (1, r * 0.7)], 4)


def bar(q, ch, a, b, r, sides=6):
    spun(q, ch, a, b, [(0, r), (1, r)], 6)


def clamp(q, at, way, r, ch="Detail", long=0.55, sides=8):
    at, way = V(at), V(way).normalized()
    spun(q, ch, at - way * long / 2, at + way * long / 2, [(0, r), (1, r * 0.86)], min(sides, 6))


def prism(q, ch, outline, y0, y1, c=0.25):
    """A plate with cut edges: an (x, z) outline from y0 to y1."""
    pts = [Vector(p) for p in outline]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts.reverse()
    y0, y1 = min(y0, y1), max(y0, y1)
    small = inset(pts, c)
    rings = [[(p.x, y, p.y) for p in ring_] for ring_, y in ((small, y0), (pts, y0 + c), (pts, y1 - c), (small, y1))]
    q.loft(ch, FLAT, rings)


def quad(a, b, c, d, out=(0, 0, 0), bulge=0.0):
    """The surface between four corners, around: u goes from a to b, v from a to d."""
    a, b, c, d, out = V(a), V(b), V(c), V(d), V(out)

    def S(u, v):
        return a.lerp(b, u).lerp(d.lerp(c, u), v) + out * (bulge * math.sin(math.pi * min(max(u, 0), 1)))

    return S


def flat(at, right, up, w, h):
    at, right, up = V(at), V(right).normalized(), V(up).normalized()
    return lambda u, v: at + right * ((u - 0.5) * w) + up * ((v - 0.5) * h)


def weld(q, a, b, n=6, r=0.24, ch="Detail"):
    """A fat bead that wanders from a to b."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    side = d.cross(V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))).normalized()
    pts = [a.lerp(b, i / n) + side * (0.13 if i % 2 else -0.13) for i in range(n + 1)]
    pipe(q, ch, pts, lambda t: r * (1.0 + 0.3 * (round(t * n) % 2)), 3, 1)


def patch(q, ch, at, right, up, w, h, seed=1, bolts=2, bead_=True):
    """A crooked piece of another sheet, lying on a face that looks right x up: a weld on one edge and a bolt or three."""
    right, up = V(right).normalized(), V(up).normalized()
    out = right.cross(up).normalized()
    at = V(at) + out * 0.12
    torn(q, ch, flat(at, right, up, w, h), 3, 3, 0.34, jag=0.55, seed=seed)

    def spot(x, y):
        return at + right * (x * w / 2) + up * (y * h / 2) + out * 0.17

    if bead_:
        weld(q, spot(-0.95, -0.7), spot(-0.95, 0.7), 3, 0.24)
    for x, y in ((0.6, 0.55), (0.55, -0.6), (-0.4, 0.55))[:bolts]:
        bolt(q, spot(x, y), out)


def wrap(q, a, b, R, turns=3.0, r=0.2, ch="Detail"):
    """Wire wound by hand, with a loose end."""
    coil(q, ch, a, b, R, turns - 0.5, r, 3, 7)
    f = along(V(a), V(b))
    pipe(q, ch, [f @ V((R, 0, 0)), f @ V((R + 0.5, 0.35, -0.4)), f @ V((R + 0.5, 1.0, -0.9))], r, 3, 1)


def band(q, pts, width, wide, ch="Hardware", th=0.34):
    """A bent strap, bolted at both ends."""
    q.bent(ch, [V(p) for p in pts], [width] * len(pts), th, wide)
    for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        a = V(a)
        way = V(wide).cross(V(b) - a).normalized()
        if way.dot(a) < 0:
            way = -way
        spun(q, "Detail", a - way * 0.4, a + way * 0.4, [(0, 0.36), (1, 0.3)], 5)


def disc(q, at, axis, half, r, cap="Accent", bolts=4, gone=3, sides=12):
    """A joint: a black drum, a painted cap with a nut at each end and bolts, one of them missing."""
    at, axis = V(at), V(axis).normalized()
    spun(q, "Hardware", at - axis * half, at + axis * half, [(0, r * 0.84), (0.14, r), (0.86, r), (1, r * 0.84)], sides)
    u = axis.cross(V((0, 0, 1)) if abs(axis.z) < 0.9 else V((1, 0, 0))).normalized()
    w = axis.cross(u)
    for s in (-1, 1):
        e = at + axis * (s * half)
        spun(q, cap if s > 0 else "Secondary", e - axis * (s * 0.1), e + axis * (s * 0.4), [(0, r * 0.62), (1, r * 0.5)], sides)
        if bolts:
            spun(q, "Detail", e + axis * (s * 0.35), e + axis * (s * 0.75), [(0, r * 0.24), (1, r * 0.18)], 5)
        for i in range(bolts):
            if i == gone and s > 0:
                continue
            a = TAU * i / bolts + 0.4
            bolt(q, e + (u * math.cos(a) + w * math.sin(a)) * (r * 0.75), axis * s)


def ram(q, a, b, r, ch="Secondary"):
    """A barrel and a rod with clamps every few studs and an eye at both ends."""
    a, b = V(a), V(b)
    d = b - a
    long = d.length
    d.normalize()
    m = a.lerp(b, 0.56)
    spun(q, "Hardware", a, m, [(0, r * 0.75), (0.05, r), (0.95, r), (1, r * 0.75)], 8)
    spun(q, "Detail", m - d * 0.2, b, [(0, r * 0.58), (1, r * 0.58)], 6)
    clamp(q, m, d, r * 1.38, "Detail", 0.8)
    clamp(q, a.lerp(b, 0.25), d, r * 1.25, ch, 1.3)
    clamp(q, a.lerp(b, 0.8), d, r * 0.95, "Accent", 1.0)
    for e in (a, b):
        bar(q, "Hardware", e - SIDE * (r * 1.3), e + SIDE * (r * 1.3), r * 0.85, 8)


def hose(q, pts, r=0.42, every=3.0, ch="Hardware"):
    path = pipe(q, ch, [V(p) for p in pts], r, 4, 2)
    gone = every * 0.6
    n = 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.2:
            gone, n = 0, n + 1
            clamp(q, b, b - a, r * 1.55, "Accent" if n % 2 else "Detail", 0.6, 6)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        clamp(q, e, f - e, r * 1.8, "Detail", 0.9, 6)


def hip(q, cap="Accent"):
    """The round black bearing on the mech, and the drum the thigh turns on."""
    spun(
        q,
        "Hardware",
        HIP + V((0.35, 0, 0)),
        HIP + V((2.2, 0, 0)),
        [(0, 3.5), (0.15, 4.1), (0.45, 4.1), (1, 3.0)],
        12,
    )
    spun(q, "Detail", HIP + V((0.95, 0, 0)), HIP + V((1.35, 0, 0)), [(0, 4.4), (1, 4.2)], 12)
    for i in range(7):
        if i != 4:
            a = TAU * i / 7
            bolt(q, HIP + V((1.3, math.cos(a) * 3.55, math.sin(a) * 3.55)), (1, 0, 0), 0.42)
    # Its face on the mech: a raised ring, a cap and bolts.
    spun(q, "Detail", HIP + V((0.12, 0, 0)), HIP + V((0.5, 0, 0)), [(0, 2.0), (1, 2.3)], 10)
    spun(q, cap, HIP - V((0.0, 0, 0)), HIP + V((0.55, 0, 0)), [(0, 1.1), (1, 1.3)], 8)
    for i in range(4):
        a = TAU * i / 4 + 0.5
        spun(q, "Detail", HIP + V((0, math.cos(a) * 2.95, math.sin(a) * 2.95)), HIP + V((0.5, math.cos(a) * 2.95, math.sin(a) * 2.95)), [(0, 0.34), (1, 0.45)], 5)
    disc(q, HIP + V((2.9, 0, 0)), SIDE, 3.0, 2.7, cap)


def cuff(q, k, at=CUFF, down=DOWN):
    """The collar at the end of the shin, with a yellow lip and a few bolts."""
    spun(q, "Hardware", at - down * 0.2, at + down * 2.6, [(0, 3.05 * k), (0.8, 3.05 * k), (1, 2.5 * k)], 10)
    spun(q, "Accent", at + down * 0.35, at + down * 1.05, [(0, 3.3 * k), (1, 3.3 * k)], 10)
    f = along(at, at + down)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        c = f @ V((math.cos(a) * 2.95 * k, math.sin(a) * 2.95 * k, 1.8))
        out = (c - (at + down * 1.8)).normalized()
        bolt(q, c, out, 0.4)


# ---------------------------------------------------------------- the thigh: two boards on edge


WAY = (KNEE - P(-17.19, 0)).normalized()
RISE = V((-WAY.z, 0, WAY.x))


def T(t, h=0.0, y=0.0):
    """A point of the thigh: t studs from the hip drum, h above the bone."""
    return P(-17.19, 0) + WAY * t + RISE * h + SIDE * y


def thigh(b):
    p, k = b.node("thigh", soft=0), b.node("keepthigh", soft=0)
    hip(k)
    # The bone between the boards: a square beam, two hoses and two pins.
    prism(p, "Hardware", [(q.x, q.z) for q in (T(1, -1.1), T(17, -1.1), T(17, 1.0), T(1, 1.0))], -1.0, 1.0)
    for t in (4.0, 8.0, 12.0):
        prism(p, "Detail", [(q.x, q.z) for q in (T(t, -1.4), T(t + 0.8, -1.4), T(t + 0.8, 1.4), T(t, 1.4))], -1.35, 1.35, 0.18)
    hose(k, [T(1.5, 1.0, -1.0), T(5, 2.5, -1.4), T(10, 2.3, 0.2), T(15.5, 1.6, 1.2)], 0.45)
    for t in (4.4, 12.6):
        a, c = T(t, 0.6, -4.2), T(t, 0.6, 4.2)
        bar(k, "Detail", a, c, 0.75, 8)
        for s in (-1, 1):
            clamp(k, T(t, 0.6, s * 4.0), SIDE, 1.15, "Accent", 0.7)
    weld(p, T(2.5, 1.2, -1.1), T(9, 1.2, 1.1), 7)

    def board(s, segments):
        """One board in pieces. Each is (t0, t1, color): its height grows to the middle of the thigh."""
        y = s * 3.0

        def high(t):
            return 2.3 + 1.0 * math.sin(math.pi * min(max((t - 0.6) / 16.0, 0), 1))

        def lift(t):
            return 0.3 + 1.0 * math.sin(math.pi * min(max(t / 17.5, 0), 1))

        for i, (t0, t1, ch) in enumerate(segments):
            m = (t0 + t1) / 2
            pts = [
                T(t0, lift(t0) - high(t0) * 0.9),
                T(m - 0.4, lift(m) - high(m)),
                T(t1 - 0.5, lift(t1) - high(t1)),
                T(t1, lift(t1) - high(t1) * 0.3),
                T(t1 - 0.7, lift(t1) + high(t1) * 0.25),
                T(t1 + 0.1, lift(t1) + high(t1)),
                T(m + 0.5, lift(m) + high(m)),
                T(t0 + 0.2, lift(t0) + high(t0)),
            ]
            prism(p, ch, [(q.x, q.z) for q in pts], y - 0.7, y + 0.7)

    board(1, ((1.2, 6.0, "Primary"), (6.3, 11.6, "Secondary"), (11.9, 16.4, "Primary")))
    board(-1, ((1.2, 5.6, "Secondary"), (12.0, 16.4, "Primary")))
    out, back = V((0, 1, 0)), V((0, -1, 0))
    # The face of the right board: patches, a torn sheet with a hole, rust and a strap.
    patch(p, "Accent", T(3.7, 0.9, 3.75), -WAY, RISE, 3.6, 3.2, 11)
    patch(p, "Primary", T(9.3, 1.9, 3.75), -WAY, RISE, 3.8, 3.0, 12, 3)
    s1 = quad(T(8.0, -1.9, 3.95), T(12.8, -1.5, 3.95), T(12.4, 0.4, 3.95), T(8.4, 0.2, 3.95))
    rust(p, s1, 0.5, 0.5, 0.4, 0.45, 3)
    patch(p, "Secondary", T(14.0, 0.8, 3.75), -WAY, RISE, 3.4, 3.6, 13)
    band(p, [T(11.4, -2.6, 3.5), T(11.6, -1.5, 4.25), T(12.3, 2.6, 4.25), T(12.5, 4.1, 3.5)], 1.0, WAY)
    # The left board: what is left of it, and its ribs where the middle plate is gone.
    patch(p, "Primary", T(3.4, 0.9, -3.75), WAY, RISE, 3.6, 3.4, 14)
    patch(p, "Accent", T(14.2, 1.0, -3.75), WAY, RISE, 3.6, 3.4, 15, 3)
    for h in (-1.3, 2.6):
        bar(k, "Detail", T(4.8, h, -3.0), T(12.8, h + 0.4, -3.0), 0.55)
    for a, c in ((T(6.2, -1.3, -3.0), T(8.8, 2.9, -3.0)), (T(8.8, 2.9, -3.0), T(11.2, -1.0, -3.0))):
        bar(k, "Hardware", a, c, 0.55)
    for t, h in ((6.2, -1.2), (8.8, 2.8), (11.2, -0.9)):
        clamp(k, T(t, h, -3.0), SIDE, 0.95, "Accent", 1.3)
    for t, h, s in ((2.0, -0.8, 1), (6.9, 2.8, 1), (15.4, -0.8, 1), (2.0, -0.8, -1), (15.4, 2.6, -1)):
        bolt(p, T(t, h, s * (3.82 if (t, s) == (15.4, 1) else 3.7)), out if s > 0 else back, 0.45)
    # The hip end of both boards is bolted through a gusset.
    for s in (-1, 1):
        prism(p, "Detail" if s < 0 else "Accent", [(q.x, q.z) for q in (T(-0.2, -1.6), T(2.6, -2.0), T(3.6, 0.6), T(0.4, 2.4))], s * 2.0, s * 2.5, 0.15)

    # Two rams under the thigh, on a bracket under the hip.
    a, c = P(-16.9, -2.9), P(-3.4, 5.2)
    prism(p, "Hardware", [(-18.0, -0.8), (-15.8, -0.8), (-16.0, -3.6), (-17.8, -3.4)], -1.6, 1.6)
    for s in (-1, 1):
        ram(k, a + SIDE * (s * 1.3), c + SIDE * (s * 1.3), 0.65, "Primary" if s < 0 else "Secondary")
    for t in (0.34, 0.68):
        m = a.lerp(c, t)
        bar(k, "Hardware", m - SIDE * 1.5, m + SIDE * 1.5, 0.4)
    bar(k, "Hardware", c, T(14.0, -0.6), 0.6)


# ---------------------------------------------------------------- the shin: two boards that spread toward the ground


LINE = [P(-4.6, 19.8), P(1.0, 10.4), P(6.7, 0.1), P(12.6, -10.4)]
LONG = [0.0]
for _a, _c in zip(LINE, LINE[1:]):
    LONG.append(LONG[-1] + (_c - _a).length)


def on(s, n=0.0, y=0.0):
    """A point of the shin: s studs down the boards from their top, n out to the front."""
    i = 0
    while i < len(LINE) - 2 and s > LONG[i + 1]:
        i += 1
    a, c = LINE[i], LINE[i + 1]
    d = (c - a).normalized()
    front = V((-d.z, 0, d.x))
    return a + d * (s - LONG[i]) + front * n + SIDE * y


def way(s):
    d = (on(s + 0.3) - on(s - 0.3)).normalized()
    return d, V((-d.z, 0, d.x))


def spread(s):
    """How far the middle of a board is from the middle of the leg."""
    return 2.0 + 2.7 * (s / LONG[-1]) ** 1.3


def wide(s):
    """Half the width of a board, front to back."""
    x = s / LONG[-1]
    return 2.1 + 1.0 * math.sin(math.pi * min(0.12 + x * 0.82, 1))


def beam(q, ch, sign, s0, s1, ragged=(True, True), seed=1, half=0.85):
    """A piece of a board from s0 to s1, with torn ends."""
    d = random.Random(seed)
    rings = []
    stops = [s0, s0 + 0.35, s0 + (s1 - s0) * 0.34, s0 + (s1 - s0) * 0.67, s1 - 0.35, s1]
    for j, s in enumerate(stops):
        w, t, c = wide(s), half, 0.26
        end = j in (0, len(stops) - 1)
        if end:
            w, t = w - 0.25, t - 0.2
        ring_ = []
        for x, n in box(-t, -w, t, w, c):
            jag = d.uniform(-0.9, 0.5) if end and ragged[j > 0] else 0.0
            at = s + (jag if j == 0 else -jag)
            ring_.append(tuple(on(at, n, sign * spread(s) + x)))
        rings.append(ring_)
    q.loft(ch, FLAT, rings)


def face_patch(q, ch, sign, s, n, w, h, seed, bolts=2):
    """A patch on the outer face of a board."""
    d, front = way(s)
    right = -d if sign > 0 else d
    patch(q, ch, on(s, n, sign * (spread(s) + 0.85)), right, front, w, h, seed, bolts)


def face_rust(q, sign, s, n, ru, rv, seed):
    y = sign * (spread(s) + 0.85)
    S = quad(on(s - 2, n - 1.5, y), on(s + 2, n - 1.5, y), on(s + 2, n + 1.5, y), on(s - 2, n + 1.5, y))
    if sign < 0:
        S = quad(on(s + 2, n - 1.5, y), on(s - 2, n - 1.5, y), on(s - 2, n + 1.5, y), on(s + 2, n + 1.5, y))
    rust(q, S, 0.5, 0.5, ru / 4, rv / 3, seed)


def inner_patch(q, ch, sign, s, n, w, h, seed, bolts=2):
    """A patch on the face of a board that looks at the other board."""
    d, front = way(s)
    right = d if sign > 0 else -d
    patch(q, ch, on(s, n, sign * (spread(s) - 0.85)), right, front, w, h, seed, bolts)


def holed(q, ch, sign, s, n, w, h, seed):
    """A sheet on an inner face with a hole rusted through to the black behind it."""
    y = sign * (spread(s) - 0.85)

    def sheet_(off, ww, hh):
        c = [on(s - ww / 2, n - hh / 2, y - sign * off), on(s + ww / 2, n - hh / 2, y - sign * off)]
        c += [on(s + ww / 2, n + hh / 2, y - sign * off), on(s - ww / 2, n + hh / 2, y - sign * off)]
        if sign < 0:
            c = [c[1], c[0], c[3], c[2]]
        return quad(*c)

    torn(q, "Hardware", sheet_(0.06, w * 0.6, h * 0.6), 1, 1, 0.3, jag=0.2, seed=seed)
    top = sheet_(0.36, w, h)
    torn(q, ch, top, 5, 5, 0.3, holes=[(0.52, 0.48, 0.23)], jag=0.4, seed=seed + 1)
    for u, v in ((0.13, 0.16), (0.86, 0.82), (0.14, 0.84)):
        bolt(q, top(u, v) - SIDE * (sign * 0.15), (0, -sign, 0), 0.42)


def knee_drum(p, k, half=4.0, r=2.75, cap="Accent", at=KNEE):
    disc(k, at, SIDE, half, r, cap, 6, 4)
    for x0, ch in ((-2.3, "Primary"), (1.7, "Secondary")):  # hoops of scrap round the drum
        spun(p, ch, at + SIDE * x0, at + SIDE * (x0 + 0.7), ring(r - 0.3, r + 0.28, 0.7, 0.12), 12)


def shin(b):
    p, k = b.node("shin", soft=0), b.node("keepshin", soft=0)
    end = LONG[-1]
    knee_drum(p, k, 4.1)
    # The gussets that carry the boards on the knee, torn out of blue and yellow sheet.
    for s, ch in ((1, "Secondary"), (-1, "Accent")):
        g = [(-3.4, 9.0), (-0.6, 11.8), (2.2, 9.4), (3.4, 5.4), (1.0, 4.2), (-2.8, 5.6)]
        prism(p, ch, g, s * 0.9, s * 1.55, 0.18)
        for x, z in ((0.6, 9.6), (1.8, 6.0)):
            bolt(p, P(x, z, s * 1.55), (0, s, 0), 0.45)
    prism(p, "Hardware", [(-2.0, 10.0), (2.4, 8.6), (3.0, 5.6), (-1.2, 5.8)], -0.9, 0.9)

    # The right board is whole, the left one lost its top.
    for i, (s0, s1, ch) in enumerate(((0.0, 7.4, "Primary"), (8.0, 17.2, "Secondary"), (17.7, 26.2, "Primary"), (26.8, end, "Accent"))):
        beam(p, ch, 1, s0, s1, (i < 3, True), 30 + i)
    for i, (s0, s1, ch) in enumerate(((8.4, 18.6, "Primary"), (19.2, 25.2, "Accent"), (28.6, end, "Secondary"))):
        beam(p, ch, -1, s0, s1, (True, i < 2), 40 + i)
    # What the missing plates leave: bare bars.
    for n in (-1.1, 1.1):
        bar(k, "Detail", on(24.6, n * 0.9, -spread(24.6)), on(29.2, n, -spread(29.2)), 0.55)
    bar(k, "Hardware", on(24.8, -1.0, -spread(25)), on(29.0, 1.0, -spread(29)), 0.45)
    bar(k, "Hardware", on(1.0, 0.2, -spread(1)), on(9.6, 0.2, -spread(9.6)), 0.6)
    # Its top end is tied across to the board that is still whole.
    bar(k, "Detail", on(1.0, 0.2, -spread(1)), on(1.6, 0.2, spread(1.6)), 0.7)
    clamp(k, on(1.3, 0.2, 0), SIDE, 1.05, "Primary", 1.1)
    for s in (3.4, 6.4):
        clamp(k, on(s, 0.2, -spread(s)), way(s)[0], 1.0, "Accent", 0.8)
    clamp(p, on(1.0, 0.2, -spread(1)), SIDE, 1.2, "Accent", 1.6)

    # Outer faces: patches of other colors, rust and bolts.
    face_patch(p, "Accent", 1, 3.6, 0.1, 3.8, 2.7, 51)
    face_patch(p, "Accent", 1, 11.3, -0.6, 3.4, 3.4, 52)
    weld(p, on(9.2, 1.9, spread(9.2) + 0.95), on(13.0, 2.0, spread(13.0) + 0.95), 6, 0.28)
    face_patch(p, "Primary", 1, 14.6, 0.7, 3.8, 3.4, 53, 3)
    face_patch(p, "Accent", 1, 20.4, -0.5, 3.6, 3.6, 54)
    face_patch(p, "Secondary", 1, 24.0, 0.6, 3.4, 3.0, 55)
    face_patch(p, "Primary", 1, 30.0, 0.1, 4.0, 3.0, 56, 3)
    face_patch(p, "Secondary", -1, 11.2, 0.3, 3.6, 3.4, 57, 3)
    face_patch(p, "Accent", -1, 16.0, -0.6, 3.8, 3.0, 58)
    face_patch(p, "Primary", -1, 22.2, 0.2, 3.8, 3.2, 59)
    face_patch(p, "Primary", -1, 31.6, 0.0, 3.4, 3.0, 60)
    for sign, s, n, seed in ((1, 6.3, -0.8, 1), (1, 9.0, 1.3, 2), (1, 22.0, 1.2, 3), (1, 33.4, -0.6, 4), (-1, 9.6, -1.3, 5), (-1, 18.0, 0.8, 6), (-1, 29.6, 0.7, 7), (1, 17.0, -1.6, 8)):
        face_rust(p, sign, s, n, 2.6, 1.6, seed)
    for sign, s in ((1, 1.2), (1, 17.2 - 0.6), (1, 28.0), (1, 34.2), (-1, 9.4), (-1, 34.2), (-1, 20.4)):
        bolt(p, on(s, 0.8, sign * (spread(s) + 0.85)), (0, sign, 0), 0.5)

    # The inner faces show past the board that lost its plates, so they are patched too.
    holed(p, "Accent", 1, 2.7, -0.2, 4.2, 4.2, 210)
    inner_patch(p, "Secondary", 1, 6.0, 0.9, 2.4, 2.8, 212)
    y = spread(5.0) - 1.15
    band(p, [on(4.6, -wide(4.6) - 0.1, spread(4.6)), on(4.8, -1.6, y), on(5.6, 1.7, y), on(5.9, wide(5.9) + 0.1, spread(5.9))], 0.9, way(5)[0], "Hardware")
    weld(p, on(0.9, 1.9, spread(1) - 1.0), on(6.8, 2.2, spread(6.8) - 1.0), 7, 0.28)
    for s_, n_ in ((1.0, -1.7), (6.6, -1.6)):
        bolt(p, on(s_, n_, spread(s_) - 0.85), (0, -1, 0), 0.45)
    holed(p, "Accent", -1, 10.7, 0.3, 3.6, 3.8, 220)
    inner_patch(p, "Secondary", -1, 16.0, -0.3, 3.8, 3.4, 222, 3)
    weld(p, on(9.2, -1.9, -spread(9.2) + 1.0), on(12.6, -2.1, -spread(12.6) + 1.0), 4, 0.26)
    inner_patch(p, "Secondary", -1, 22.2, 0.4, 3.4, 3.0, 223)
    inner_patch(p, "Primary", -1, 31.4, 0.0, 3.6, 3.0, 224)
    inner_patch(p, "Accent", 1, 12.0, 0.2, 3.6, 3.0, 225)
    inner_patch(p, "Primary", 1, 22.0, -0.2, 3.4, 3.2, 226)

    # Front edges: straps over the board and welds where two pieces meet. Back edges: brackets.
    for sign, spots in ((1, (5.0, 14.0, 22.6, 30.8)), (-1, (12.4, 21.8, 32.0))):
        for i, s in enumerate(spots):
            y, w = sign * spread(s), wide(s)
            d = way(s)[0]
            band(
                p,
                [on(s - 0.5, w * 0.2, y - 1.3), on(s - 0.2, w + 0.25, y - 1.0), on(s + 0.2, w + 0.3, y + 1.0), on(s + 0.5, w * 0.2, y + 1.3)],
                1.1,
                d,
                ("Hardware", "Detail", "Accent")[i % 3],
            )
    for sign, spots in ((1, (7.7, 17.45, 26.5)), (-1, (18.9, 9.0, 29.0))):
        for s in spots:
            y, w = sign * spread(s), wide(s)
            weld(p, on(s, -w * 0.9, y + sign * 0.8), on(s, w * 0.9, y + sign * 0.8), 6, 0.3)
    for sign, spots in ((1, (3.0, 11.0, 19.4, 24.6, 30.4)), (-1, (14.0, 22.6, 31.4))):
        for i, s in enumerate(spots):
            y, w = sign * spread(s), wide(s)
            d, front = way(s)
            prism(
                p,
                "Detail" if i % 2 else "Hardware",
                [(q.x, q.z) for q in (on(s - 1.1, -w + 0.2), on(s + 1.1, -w + 0.2), on(s + 0.7, -w - 0.55), on(s - 0.7, -w - 0.55))],
                y - 0.65,
                y + 0.65,
                0.18,
            )
            bolt(p, on(s, -w - 0.5, y), -front, 0.42)

    # The bone in the middle and three crossbars through both boards, in front on struts.
    prism(p, "Hardware", [(q.x, q.z) for q in (on(12.0, -1.1), on(31.0, -0.9), on(31.0, 0.9), on(12.0, 1.1))], -0.85, 0.85)
    for s in (15.0, 20.0, 25.0):
        prism(p, "Detail", [(q.x, q.z) for q in (on(s, -1.4), on(s + 1.0, -1.35), on(s + 1.0, 1.35), on(s, 1.4))], -1.15, 1.15, 0.18)
    for i, s in enumerate((13.2, 21.0, 29.0)):
        y = spread(s) + 1.15
        q = on(s, wide(s) + 0.75)
        bar(k, "Detail", q - SIDE * y, q + SIDE * y, 0.85, 8)
        for sign in (-1, 1):
            clamp(k, q + SIDE * (sign * spread(s)), SIDE, 1.3, "Accent" if sign > 0 else "Primary", 1.3)
            clamp(p, q + SIDE * (sign * y), SIDE * sign, 1.05, "Detail", 0.6)
        bar(k, "Hardware", on(s + 0.6, 0.2), q, 0.75)
        wrap(p, q - SIDE * 1.4, q + SIDE * 0.6, 1.05, 3.0)
    # A spreader at the bottom that holds both boards in the collar.
    q = on(34.0)
    bar(k, "Hardware", q - SIDE * (spread(34) + 0.6), q + SIDE * (spread(34) + 0.6), 0.9, 8)

    # The ram and two hoses on the inside of the bend.
    a, c = P(-2.0, 5.2), P(6.3, -7.6)
    for s in (-1, 1):
        ram(k, a + SIDE * (s * 1.7), c + SIDE * (s * 1.1), 0.62, "Secondary" if s > 0 else "Primary")
    bar(k, "Hardware", c - SIDE * 1.8, on(31.0, -0.5), 0.7)
    bar(k, "Hardware", c + SIDE * 1.8, on(31.0, -0.5), 0.7)
    for t in (0.3, 0.62):
        m = a.lerp(c, t)
        bar(k, "Hardware", m - SIDE * 1.7, m + SIDE * 1.7, 0.45)
    bar(k, "Hardware", a.lerp(c, 0.62), on(23.0, 0.0), 0.55)
    hose(k, [P(-3.4, 8.6, 2.6), P(-0.6, 3.6, 3.0), P(3.0, -1.4, 2.4), P(7.6, -5.0, 1.2), P(10.4, -9.6, 1.2)], 0.45)
    cuff(k, 1.0)
    wrap(p, CUFF - DOWN * 1.2, CUFF - DOWN * 0.1, 2.5, 2.6, 0.24, "Accent")


# ---------------------------------------------------------------- the foot: two bent prongs to one point


def ankle(k, p, half=3.0, r=2.1, cap="Accent"):
    disc(k, ANKLE, SIDE, half, r, cap, 5, 2)
    bar(k, "Hardware", CUFF + DOWN * 1.8, ANKLE, 1.7, 8)


def point_(k, at=TIP, up=2.6, r=0.75, ch="Detail"):
    """The bare steel point that the prongs or a blade end in."""
    d = (V(at) - ANKLE).normalized()
    at = V(at) - d * 0.12  # its edge must not leave the block, or the whole leg gets squeezed
    spun(k, ch, V(at) - d * up, V(at), [(0, r), (0.15, r * 1.1), (1, 0.08)], 8)


def foot(b):
    p, k = b.node("foot", soft=0), b.node("keepfoot", soft=0)
    ankle(k, p)
    for s, ch in ((1, "Primary"), (-1, "Secondary")):
        a, m, c = ANKLE + V((0.1, s * 1.5, -0.8)), ANKLE.lerp(TIP, 0.55) + V((0.2, s * 1.35, 0)), TIP + V((-0.2, s * 0.25, 0.9))
        k.horn("Hardware", [a, m, c], [1.25, 1.0, 0.45], 6, 0.85)
        # A torn sheet wrapped on the front of each prong.
        S = quad(a + V((0.9, -1.0, 0.9)), a + V((0.9, 1.0, 0.9)), m + V((0.9, 0.45, -1.0)), m + V((0.9, -0.45, -1.0)), (1, 0, 0), 0.6)
        torn(p, ch, S, 4, 5, 0.36, jag=0.45, seed=70 + s)
        rust(p, S, 0.5, 0.35, 0.28, 0.18, 75 + s, lift=0.24)
        bolt(p, S(0.5, 0.75) + V((0.2, 0, 0)), (1, 0, 0.2), 0.45)
        clamp(k, m.lerp(c, 0.25), c - m, 1.15, "Accent", 0.9)
        # And a scrap cheek on the outer side.
        prism(
            p,
            "Accent" if s < 0 else "Secondary",
            [(11.6, -12.6), (14.4, -12.8), (15.0, -15.6), (14.2, -18.2), (12.9, -17.0)],
            s * 2.3,
            s * 2.8,
            0.16,
        )
        bolt(p, P(13.4, -14.2, s * 2.8), (0, s, 0), 0.45)
    bar(k, "Hardware", ANKLE.lerp(TIP, 0.5) - SIDE * 1.6, ANKLE.lerp(TIP, 0.5) + SIDE * 1.6, 0.6)
    wrap(p, ANKLE.lerp(TIP, 0.66), ANKLE.lerp(TIP, 0.8), 1.25, 3.0, 0.24)
    point_(k, TIP, 3.8, 1.05)


def build():
    b = Remake("JunkQuadLeg", (40, 18, 43), JUNK, MESHES)
    junk_look(b)
    thigh(b)
    shin(b)
    foot(b)
    return b
