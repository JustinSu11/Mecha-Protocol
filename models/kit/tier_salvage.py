"""Grade 2, Salvage: the colors, the way of joining and the pieces that all parts of this grade share ("Part grades" in docs/DESIGN.md).

Tier 2"""

from kit.tiers import *  # noqa: F403

"""Tier 2, Salvage: good used pieces of different machines, properly bolted together. Runs after base.py.
Each big plate keeps the paint of its donor; the joins are bare steel adapter plates with new bright bolts.
Channels: Primary machine orange, Secondary truck white, Accent sea green (the three donors), Hardware dark machinery,
Ivory bare steel (adapters, flanges), Detail new bolts, Gold strap webbing."""
PAINT = dict(
    Primary="#cf6a22", Secondary="#d6d2c4", Accent="#2f7f78", Hardware="#17181a", Ivory="#868c90", Detail="#d9dde0", Gold="#3b3d44"
)
MAT = dict(
    Primary=(0.35, 0.52),
    Secondary=(0.2, 0.55),
    Accent=(0.35, 0.5),
    Hardware=(0.6, 0.46),
    Ivory=(0.9, 0.42),
    Detail=(0.95, 0.25),
    Gold=(0.05, 0.85),
)
V = lambda x, y, z: Vector((x, y, z))


def adapter(q, f, w, h, th=0.4, cut=0.6, r=0.27, n=(3, 2), ch="Ivory"):
    """SIGNATURE. A bare steel adapter plate: cut corners, a row of new bolts on each edge, two old slots."""
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, cut), th, 0.09)
    ex, ey = w / 2 - r * 2, h / 2 - r * 2
    spots = {(round(-ex + 2 * ex * i / (n[0] - 1), 3), s * ey) for i in range(n[0]) for s in (1, -1)} | {
        (s * ex, round(-ey + 2 * ey * j / (n[1] - 1), 3)) for j in range(n[1]) for s in (1, -1)
    }
    for x, y in sorted(spots):
        q.bolt(f, x, y, th - 0.05, r, "Detail")


def flange(q, c, axis, r0, r1, w=0.55, n=10, ch="Ivory", turn=0.2):
    """SIGNATURE. A bolted flange ring around an axis: two halves of a joint, new bolts on both faces."""
    c, a = Vector(c), Vector(axis).normalized()
    f = along(c - a * w / 2, c + a * w / 2)
    u, v = Vector(f.col[0][:3]), Vector(f.col[1][:3])
    spun(q, ch, c - a * w / 2, c + a * w / 2, ring(r0, r1, w, 0.12), 40)
    spun(q, "Hardware", c - a * 0.06, c + a * 0.06, ring(r0, r1 + 0.08, 0.12, 0.03), 40)
    for i in range(n):
        t = TAU * i / n + turn
        d = u * math.cos(t) + v * math.sin(t)
        for s in (1, -1):
            o = c + d * (r1 - 0.34) + a * s * (w / 2 - 0.06)
            tu = d.cross(a * s)
            q.bolt(frame(o, d, (a * s).cross(d)), 0, 0, 0, 0.21, "Detail")


def strap(q, loop, axis, w=0.9, th=0.2, ch="Gold"):
    """SIGNATURE. Ratchet strap webbing pulled round a closed outline (3D points)."""
    pts = [Vector(p) for p in loop]
    pts = pts + pts[:2]
    q.bent(ch, pts, [w] * len(pts), th, Vector(axis), 0.05)


def ratchet(q, at, along_, out, s=1.0):
    """SIGNATURE. The buckle of a strap: two steel cheeks, a toothed drum and a handle. along_ = way of the webbing."""
    at, a, o = Vector(at), Vector(along_).normalized(), Vector(out).normalized()
    side = a.cross(o)
    f = frame(at, a, side) if a.cross(side).dot(o) > 0 else frame(at, a, -side)
    for y in (-0.55 * s, 0.42 * s):
        q.slab("Ivory", f @ Matrix.Translation((0, y, 0)), box(-0.9 * s, 0, 0.9 * s, 0.13 * s, 0.03), 0.6 * s, 0.03)
    c = at + o * 0.4 * s
    spun(
        q,
        "Hardware",
        c - side * 0.8 * s,
        c + side * 0.8 * s,
        [(0, 0.24 * s), (0.08, 0.34 * s), (0.16, 0.2 * s), (0.84, 0.2 * s), (0.92, 0.34 * s), (1, 0.24 * s)],
        10,
    )
    q.bent("Primary", [c, c + a * 0.8 * s + o * 0.42 * s, c + a * 1.7 * s + o * 0.5 * s], [0.8 * s, 0.72 * s, 0.6 * s], 0.16 * s, side)


SEG = {
    "0": "abcdef",
    "1": "bc",
    "2": "abged",
    "3": "abgcd",
    "4": "fgbc",
    "5": "afgcd",
    "6": "afgedc",
    "7": "abc",
    "8": "abcdefg",
    "9": "abfgcd",
}


def number(q, f, text, h, ch="Secondary", seed=1, lift=0.0):
    """SIGNATURE. A stencil number from the donor machine, half scraped off."""
    d = random.Random(seed)
    w = h * 0.6
    t = h * 0.15
    x = -(len(text) * (w + t * 1.6) - t * 1.6) / 2
    with q.readable(f):
        for c in text:
            P = dict(
                a=(t * 1.1, h / 2 - t, w - t * 1.1, h / 2),
                g=(t * 1.1, -t / 2, w - t * 1.1, t / 2),
                d=(t * 1.1, -h / 2, w - t * 1.1, -h / 2 + t),
                f=(0, t * 0.25, t, h / 2 - t * 0.2),
                b=(w - t, t * 0.25, w, h / 2 - t * 0.2),
                e=(0, -h / 2 + t * 0.2, t, -t * 0.25),
                c=(w - t, -h / 2 + t * 0.2, w, -t * 0.25),
            )
            for k in SEG[c]:
                x0, y0, x1, y1 = P[k]
                roll = d.random()
                if roll < 0.03:
                    continue
                if roll < 0.22:  # scraped: a thin scratch through the bar
                    if k in "adg":
                        m = x0 + (x1 - x0) * d.uniform(0.35, 0.65)
                        q.slab(ch, f, box(x + x0, y0, x + m - 0.05, y1), 0.07 + lift, 0.015)
                        q.slab(ch, f, box(x + m + 0.07, y0 + t * 0.3, x + x1, y1), 0.06 + lift, 0.015)
                    else:
                        m = y0 + (y1 - y0) * d.uniform(0.4, 0.6)
                        q.slab(ch, f, box(x + x0, y0, x + x1, m - 0.03), 0.07 + lift, 0.015)
                        q.slab(ch, f, box(x + x0, m + 0.06, x + x1 - t * 0.4, y1), 0.06 + lift, 0.015)
                else:
                    q.slab(ch, f, box(x + x0, y0, x + x1, y1), 0.07 + lift, 0.015)
            x += w + t * 1.6


def donor(q, ch, f, outline, depth=0.5, ribs=0, rw=0, rh=0, holes=()):
    """SIGNATURE. A plate cut from another machine: keeps its pressed ribs and its old empty bolt holes."""
    q.slab(ch, f, outline, depth, 0.14)
    for i in range(ribs):
        y = (i - (ribs - 1) / 2) * rh
        q.slab(ch, f @ Matrix.Translation((0, y, depth - 0.08)), box(-rw / 2, -rh * 0.2, rw / 2, rh * 0.2, rh * 0.18), 0.26, 0.11)
    for x, y in holes:
        g = f @ Matrix.Translation((x, y, depth - 0.05))
        o = g @ V(0, 0, 0)
        n = (g.to_3x3() @ V(0, 0, 1)).normalized()
        spun(q, "Hardware", o, o + n * 0.12, [(0, 0.2), (1, 0.16)], 10)


def twin_bracket(q, a, b, gap, side, r=0.3, c1="Ivory", c2="Accent"):
    """SIGNATURE. A doubled bracket: two mismatched struts with a bolted eye at each end."""
    a, b, s = Vector(a), Vector(b), Vector(side).normalized()
    for k, ch in ((0.5, c1), (-0.5, c2)):
        o = s * gap * k
        q.bent(ch, [a + o, a.lerp(b, 0.5) + o, b + o], [r * 1.5, r * 1.15, r * 1.5], r * 1.3, s)
    for e in (a, b):
        spun(q, "Hardware", e - s * (gap * 0.5 + r), e + s * (gap * 0.5 + r), [(0, r * 0.9), (1, r * 0.9)], 10)
        for k in (1, -1):
            spun(
                q,
                "Detail",
                e + s * k * (gap * 0.5 + r - 0.04),
                e + s * k * (gap * 0.5 + r + 0.28),
                [(0, r * 1.05), (0.6, r), (1, r * 0.6)],
                6,
            )
