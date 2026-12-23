"""Grade 3, Street: the colors, the way of joining and the pieces that all parts of this grade share ("Part grades" in docs/DESIGN.md).

Tier 3, STREET: built with pride in a garage. Run after base.py. Signature: polished side pipes with V-band clamps and heat tint, vented (louvred / drilled) cobalt covers with a twin white stripe, coil-overs, red and blue hose fittings. Channels: Primary cobalt, Secondary stripe white, Accent chrome, Hardware dark machinery, Detail bare steel, Copper heat tint, Red / Foam = anodised fittings."""

from kit.tiers import *  # noqa: F403

STREET = dict(
    Primary="#1f4fc4",
    Secondary="#eceef0",
    Accent="#c2c8d0",
    Hardware="#141519",
    Detail="#646a73",
    Copper="#a8743e",
    Red="#c32a22",
    Foam="#5a3fa8",
    Ivory="#eceef0",
)


def look3(b):
    look(
        b,
        Primary=(0.45, 0.24),
        Secondary=(0.15, 0.22),
        Accent=(1.0, 0.27),
        Hardware=(0.65, 0.42),
        Detail=(0.9, 0.3),
        Copper=(1.0, 0.2),
        Red=(0.75, 0.25),
        Foam=(0.85, 0.2),
        Ivory=(0.2, 0.25),
    )


V = lambda *a: Vector(a)


def rad(prof, y):
    if y <= prof[0][0]:
        return prof[0][1]
    for (a, u), (c, v) in zip(prof, prof[1:]):
        if y <= c:
            return u + (v - u) * (y - a) / (c - a)
    return prof[-1][1]


def skin(q, ch, prof, a0, a1, th=0.25, lift=0.0, cx=0.0, cz=0.0, y0=None, y1=None, seg=10):
    """A curved plate (or stripe) lying on a body of revolution along y. prof = [(y, r)], angles in degrees, 90 = top."""
    lo = prof[0][0] if y0 is None else y0
    hi = prof[-1][0] if y1 is None else y1
    ys = [lo] + [y for y, r in prof if lo < y < hi] + [hi]
    rings = []
    A = [math.radians(a0 + (a1 - a0) * i / seg) for i in range(seg + 1)]
    for y in ys:
        r = rad(prof, y) + lift
        rings.append(
            [(cx + math.cos(a) * (r + th), y, cz + math.sin(a) * (r + th)) for a in A]
            + [(cx + math.cos(a) * (r - 0.06), y, cz + math.sin(a) * (r - 0.06)) for a in reversed(A)]
        )
    q.loft(ch, F, rings, True)


def twin(q, prof, mid, lift, cx=0.0, cz=0.0, y0=None, y1=None, w=None):
    """The twin racing stripe on a round body, centred on the angle `mid`."""
    r = rad(prof, ((y0 if y0 is not None else prof[0][0]) + (y1 if y1 is not None else prof[-1][0])) / 2)
    w = w or math.degrees(0.62 / r)
    g = math.degrees(0.34 / r)
    for s in (1, -1):
        skin(q, "Secondary", prof, mid + s * g / 2, mid + s * (g / 2 + w), 0.08, lift, cx, cz, y0, y1, 4)


def flush(q, at, out, r=0.17):
    """A flush bolt: chrome washer with a dark socket."""
    at, n = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 8)
    spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)


def vband(q, c, d, r, w=None):
    """V-band clamp around a tube of radius r at c, axis d: two flanges, the V band, and its T-bolt."""
    c, d = Vector(c), Vector(d).normalized()
    w = w or max(0.34, r * 0.28)
    t = max(0.1, r * 0.09)
    spun(q, "Detail", c - d * w * 0.8, c + d * w * 0.8, [(0, r * 0.98), (0.12, r + t * 0.7), (0.88, r + t * 0.7), (1, r * 0.98)], 24)
    spun(
        q,
        "Accent",
        c - d * w * 0.5,
        c + d * w * 0.5,
        [
            (0, r + t * 0.6),
            (0.12, r + t * 2.0),
            (0.38, r + t * 2.0),
            (0.5, r + t * 1.25),
            (0.62, r + t * 2.0),
            (0.88, r + t * 2.0),
            (1, r + t * 0.6),
        ],
        28,
    )
    u = d.orthogonal().normalized()
    for k in (Vector((0, 0, 1)), Vector((1, 0, 0))):
        if abs(k.dot(d)) < 0.9:
            u = (k - d * k.dot(d)).normalized()
            break
    v = d.cross(u)
    s = max(0.2, min(0.45, r * 0.2))
    top = c + u * (r + t * 2.0 + s * 0.5)
    for e in (-1, 1):
        spun(q, "Detail", top + v * e * s * 0.5 - u * s, top + v * e * s * 1.5 - u * s * 0.2, [(0, s), (1, s * 0.8)], 8)
    spun(q, "Hardware", top - v * s * 2.6, top + v * s * 2.6, [(0, s * 0.42), (1, s * 0.42)], 8)
    for e in (-1, 1):
        spun(q, "Accent", top + v * e * s * 1.8, top + v * e * s * 2.5, [(0, s * 0.75), (1, s * 0.65)], 6)


def pipetip(q, a, d, L, r):
    """End of a polished pipe: chrome, then straw, bronze and violet heat tint, a rolled lip and a dark mouth."""
    a, d = Vector(a), Vector(d).normalized()
    at = lambda k: a + d * L * k
    for k0, k1, ch in ((0, 0.56, "Accent"), (0.56, 0.72, "Copper"), (0.72, 0.82, "Foam"), (0.82, 1, "Accent")):
        spun(q, ch, at(k0), at(k1), [(0, r), (1, r)], 20)
    e = at(1)
    spun(
        q, "Accent", e - d * 0.15, e + d * 0.2, [(0, r), (0.3, r * 1.14), (0.8, r * 1.14), (1, r * 0.96), (1, r * 0.74), (0, r * 0.72)], 24
    )
    spun(q, "Hardware", e - d * 0.6, e + d * 0.08, [(0, r * 0.75), (1, r * 0.73)], 20)


def header(q, ports, ends, r=0.36):
    """Primary pipes: each bends from a port on the engine into the collector, with a flange at the port."""
    for (a, m, c), e in zip(ports, ends):
        a, m, c = Vector(a), Vector(m), Vector(c)
        pipe(q, "Accent", [a, a.lerp(m, 0.7), m, m.lerp(c, 0.4), c], r, 14, 4)
        d = (m - a).normalized()
        spun(q, "Detail", a, a + d * 0.3, [(0, r * 1.7), (0.6, r * 1.7), (1, r * 1.3)], 8)
        spun(q, "Copper", a + d * 0.28, a + d * 0.65, [(0, r * 1.1), (1, r * 1.08)], 12)


def louvres(q, f, w, h, n, ch="Primary"):
    """A vented cover: a plate with raised, dark-mouthed louvres and flush bolts. f looks outwards, slots run along u."""
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.24, 0.07)
    step = (h - 0.7) / n
    for i in range(n):
        y = -h / 2 + 0.35 + step * (i + 0.5)
        x = w / 2 - 0.6
        q.slab("Hardware", f @ Matrix.Translation((0, y - step * 0.12, 0.2)), box(-x, -step * 0.3, x, step * 0.25, step * 0.2), 0.09, 0.02)
        m = f @ Matrix.Translation((0, y + step * 0.14, 0.2)) @ Matrix.Rotation(math.radians(24), 4, "X")
        q.slab(ch, m, box(-x - 0.1, -step * 0.28, x + 0.1, step * 0.24, step * 0.2), 0.14, 0.04)
    n_ = (f.to_3x3() @ V(0, 0, 1)).normalized()
    for i in (-1, 1):
        for j in (-1, 1):
            flush(q, f @ V(i * (w / 2 - 0.34), j * (h / 2 - 0.34), 0.24), n_)


def drilled(q, f, outline, holes, hr=0.34, ch="Primary", depth=0.3):
    """A drilled cover: every hole has a chrome dimple ring and a dark floor."""
    q.slab(ch, f, outline, depth, 0.08)
    n = (f.to_3x3() @ V(0, 0, 1)).normalized()
    for x, y in holes:
        o = f @ V(x, y, depth)
        spun(q, "Accent", o - n * 0.08, o + n * 0.1, [(0, hr * 1.3), (1, hr * 1.15), (1, hr * 0.85), (0, hr * 0.75)], 16)
        spun(q, "Hardware", o - n * 0.05, o + n * 0.03, [(0, hr * 0.86), (1, hr * 0.86)], 16)


def coilover(q, a, b, R=0.62):
    """Coil-over damper: dark body, chrome rod, white spring, red adjuster, eyes on both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    L = (b - a).length
    spun(q, "Hardware", a, a + d * L * 0.55, [(0, R * 0.6), (1, R * 0.6)], 16)
    spun(q, "Accent", a + d * L * 0.5, b, [(0, R * 0.34), (1, R * 0.34)], 12)
    coil(q, "Ivory", a + d * L * 0.13, b - d * L * 0.13, R, max(4, int(L / (R * 0.9))), R * 0.19, 6, 10)
    for e, k, ch in ((a + d * L * 0.1, 1, "Red"), (b - d * L * 0.1, -1, "Accent")):
        spun(q, ch, e - d * 0.16, e + d * 0.16, [(0, R * 0.9), (0.2, R * 1.25), (0.8, R * 1.25), (1, R * 0.9)], 20)
    u = d.orthogonal().normalized()
    for e in (a, b):
        spun(q, "Detail", e - u * R * 0.7, e + u * R * 0.7, [(0, R * 0.4), (0.2, R * 0.6), (0.8, R * 0.6), (1, R * 0.4)], 14)
        spun(q, "Hardware", e - u * R * 0.85, e + u * R * 0.85, [(0, R * 0.25), (1, R * 0.25)], 6)


def anline(q, pts, r=0.2):
    """Braided hose with a red fitting on one end and a violet-blue one on the other."""
    P = pipe(q, "Detail", pts, lambda t: r * (1 + 0.09 * (int(t * 50) % 2)), 6, 4)
    fitting(q, P[0], P[1] - P[0], r, "Red", "Foam")
    fitting(q, P[-1], P[-2] - P[-1], r, "Foam", "Red")
