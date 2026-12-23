"""Grade 6, Siege: the colors, the way of joining and the pieces that all parts of this grade share ("Part grades" in docs/DESIGN.md).

Tier 6"""

from kit.tiers import *  # noqa: F403

"""Tier 6, Siege: so thick that nothing gets through. Shared by every part type of the tier. Run after base.py.
Primary iron grey (under-armor), Secondary oxblood (outer slabs), Accent worn brass (huge rivets, key blocks)."""
PAINT = dict(Primary="#3b4046", Secondary="#6a7077", Accent="#7c2a22", Hardware="#121315", Detail="#8b8c8a")
LOOK = dict(Primary=(0.65, 0.5), Secondary=(0.6, 0.52), Accent=(0.3, 0.55), Detail=(0.85, 0.38), Hardware=(0.55, 0.5))
V = lambda x, y, z: Vector((x, y, z))


def hugerivet(q, at, out, r=0.36, ch="Accent"):
    """A huge domed rivet on a washer: the tier's first signature. The game model drops loose bits under 0.6 studs, so a small rivet
    has no washer: the ring would stay behind and look like a hole."""
    at, n = Vector(at), Vector(out).normalized()
    if r >= 0.34:
        spun(q, "Hardware", at - n * 0.05, at + n * r * 0.3, [(0, r * 1.35), (1, r * 1.2)], 8)
    spun(q, ch, at - n * 0.05, at + n * r * 0.95, [(0, r), (0.5, r * 0.93), (1, r * 0.35)], 8)


def stack(q, fr, outline, layers=("Primary", "Secondary"), th=0.55, step=0.42, rivet=0.34, spots=None):
    """Slab armor in layers with visible thickness and stepped edges, a dark gap between them: the second signature.
    fr: a frame that grows outwards. outline: counterclockwise. Returns the height of the top face."""
    z = 0.0
    o = [Vector(v) for v in outline]
    for i, ch in enumerate(layers):
        if i:
            q.slab("Hardware", fr @ Matrix.Translation((0, 0, z - 0.03)), [tuple(v) for v in inset(o, step * 0.6)], 0.2, 0.03)
            z += 0.14
            o = inset(o, step)
        q.slab(ch, fr @ Matrix.Translation((0, 0, z)), [tuple(v) for v in o], th, min(0.16, th * 0.3))
        z += th
    if rivet:
        n = (fr.to_3x3() @ Vector((0, 0, 1))).normalized()
        pts = spots if spots is not None else inset(o, rivet * 1.75)
        for v in pts:
            hugerivet(q, fr @ Vector((v[0], v[1], z)), n, rivet)
    return z


def keyblock(q, fr, w, h, d, ch="Accent"):
    """A keyed block that locks two bands together: a dovetail with one rivet. fr grows outwards, u is across the joint."""
    q.slab(
        ch,
        fr,
        [
            (-w * 0.5, -h * 0.5),
            (-w * 0.18, -h * 0.3),
            (w * 0.18, -h * 0.3),
            (w * 0.5, -h * 0.5),
            (w * 0.5, h * 0.5),
            (w * 0.18, h * 0.3),
            (-w * 0.18, h * 0.3),
            (-w * 0.5, h * 0.5),
        ],
        d,
        0.08,
    )
    hugerivet(q, fr @ Vector((0, 0, d)), (fr.to_3x3() @ Vector((0, 0, 1))), h * 0.24, "Detail")


def keyring(q, c, axis, r, w, th, n=8, ch="Primary", turn=0.0, sides=40):
    """A thick band with keyed blocks around it: the third signature. c: centre, axis: unit direction, r: outer radius."""
    c, a = Vector(c), Vector(axis).normalized()
    A, B = c - a * w / 2, c + a * w / 2
    k = 0.16 / w
    spun(
        q,
        ch,
        A,
        B,
        [
            (0, r - th),
            (0, r - 0.16),
            (k, r),
            (1 - k, r),
            (1, r - 0.16),
            (1, r - th),
            (1 - k, r - th - 0.02),
            (k, r - th - 0.02),
            (0, r - th),
        ],
        sides,
    )
    f = along(c, c + a)
    for i in range(n):
        t = TAU * i / n + turn
        e = (f.to_3x3() @ Vector((math.cos(t), math.sin(t), 0))).normalized()
        s = a.cross(e)
        keyblock(q, face(c + e * (r - 0.12), s, a, e), min(TAU * r / n * 0.42, 1.25), w * 1.12, 0.42)


def buttress(q, a, b, out, foot, w=0.8, ch="Primary"):
    """A buttress rib: a triangle web from a wall (a to b) rising by `foot` at a along `out`, stepped, riveted."""
    a, b, out = Vector(a), Vector(b), Vector(out).normalized()
    u = b - a
    L = u.length
    u.normalize()
    f = frame(a, u, out)
    n = (f.to_3x3() @ Vector((0, 0, 1))).normalized()
    f.translation = a - n * w / 2
    q.slab(ch, f, [(0, 0), (L, 0), (L, foot * 0.22), (L * 0.45, foot * 0.55), (L * 0.28, foot), (0, foot)], w, 0.14)
    pipe(q, "Secondary", [a + u * L * x + out * foot * y for x, y in ((0, 1.02), (0.28, 1.02), (0.45, 0.57), (1, 0.24))], w * 0.3, 6, 1)
    for s in (-1, 1):
        hugerivet(q, a + u * L * 0.2 + out * foot * 0.42 + n * s * w / 2, n * s, min(0.3, foot * 0.2))


def absorber(q, a, b, R=0.6):
    """A heavy shock absorber: fat sleeve, bright rod, coil spring and two eyes."""
    a, b = Vector(a), Vector(b)
    d = b - a
    spun(q, "Primary", a, a + d * 0.44, [(0, R * 0.7), (0.08, R), (0.85, R), (0.86, R * 1.18), (1, R * 1.18)], 18)
    spun(q, "Detail", a + d * 0.4, b, [(0, R * 0.5), (1, R * 0.5)], 14)
    coil(q, "Accent", a + d * 0.46, a + d * 0.9, R * 0.88, 4.5, R * 0.2, 5, 9)
    spun(q, "Primary", a + d * 0.9, b, [(0, R * 1.18), (0.5, R * 1.18), (1, R * 0.75)], 18)
    for e in (a, b):
        s = d.orthogonal().normalized()
        spun(q, "Hardware", e - s * R * 1.05, e + s * R * 1.05, [(0, R * 0.6), (0.12, R * 0.85), (0.88, R * 0.85), (1, R * 0.6)], 16)
        for k in (-1, 1):
            hugerivet(q, e + s * k * R * 1.05, s * k, R * 0.42)


def scars(q, fr, n, w, h, z, seed=1):
    """Battle marks on an outer slab: short bright gouges with a dark bed."""
    d = random.Random(seed)
    for i in range(n):
        m = fr @ Matrix.Translation((d.uniform(-w, w), d.uniform(-h, h), z)) @ Matrix.Rotation(d.uniform(0.3, 0.9), 4, "Z")
        L = d.uniform(0.5, 1.4)
        q.slab("Hardware", m, [(-L / 2, 0), (0, -0.11), (L / 2, 0.02), (0, 0.11)], 0.035, 0.008)
        q.slab("Detail", m @ Matrix.Translation((0.05, 0.06, 0)), [(-L * 0.4, 0), (0, -0.04), (L * 0.4, 0.01), (0, 0.05)], 0.05, 0.008)
