"""Grade 4, Riot: the colors, the way of joining and the pieces that all parts of this grade share ("Part grades" in docs/DESIGN.md).

Tier 4"""

from kit.tiers import *  # noqa: F403

"""Tier 4 Riot: police riot vehicle. Signature pieces: hinged shield plate (shield), steel mesh cage (cage), tube ram bar (rambar), black and yellow edge (edge).
Run after base.py. A frame f has x across, y up the piece, z out of the surface (make it with face(origin, across, up, outward))."""
COL = dict(Primary="#1d2127", Secondary="#e4e7ea", Accent="#e6b41c", Hardware="#34383f", Detail="#a4abb4")
LOOK = dict(Primary=(0.2, 0.38), Secondary=(0.2, 0.36), Accent=(0.3, 0.4), Hardware=(0.65, 0.45), Detail=(0.9, 0.32))
V3 = lambda x, y, z: Vector((x, y, z))


def T(f, x, y, z=0):
    return f @ Vector((x, y, z))


def edge(q, f, w, h, z=0.0):
    """Black and yellow warning edge, w long and h high, centred on the frame."""
    stripes(q, f @ Matrix.Translation((0, 0, z)), w, h, max(2, int(w / (h * 1.5))), "Accent", "Primary")


def hexrow(q, f, a, b, n, z=0.0, r=0.24):
    """A straight row of hex bolts from a to b (2d points on the frame)."""
    for i in range(n):
        k = i / max(1, n - 1)
        q.bolt(f, a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, z, r, "Detail")


def hinge(q, f, x, y, w=1.3, r=0.34, z=0.2):
    """Three hinge knuckles on a pin, lying across the frame, with a leaf."""
    for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
        a = x - w / 2 + w / 3 * i
        spun(q, ch, T(f, a + 0.03, y, z), T(f, a + w / 3 - 0.03, y, z), [(0, r * 0.7), (0.12, r), (0.88, r), (1, r * 0.7)], 12)
    q.slab("Hardware", f, box(x - w / 2, y - 0.9, x + w / 2, y, 0.15), 0.2, 0.05)
    for s in (-1, 1):
        q.bolt(f, x + s * w * 0.27, y - 0.55, 0.2, 0.17, "Detail")


def shield(q, f, w, h, ch="Secondary", inner="Primary", t=0.5, hinges=True, warn=True):
    """A riot shield plate with cut top corners: rim of bolts, a raised band, hinges at the top, warning edge at the bottom. t = thickness."""
    a, b = w / 2, h / 2
    c = min(w, h) * 0.2
    q.slab(
        "Hardware",
        f @ Matrix.Translation((0, 0, -0.14)),
        [
            (-a - 0.18, -b - 0.18),
            (a + 0.18, -b - 0.18),
            (a + 0.18, b - c + 0.07),
            (a - c + 0.07, b + 0.18),
            (-a + c - 0.07, b + 0.18),
            (-a - 0.18, b - c + 0.07),
        ],
        0.24,
        0.06,
    )
    q.slab(ch, f, [(-a, -b), (a, -b), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c)], t, 0.14)
    q.slab(inner, f @ Matrix.Translation((0, 0, t - 0.03)), box(-a * 0.78, -b * 0.12, a * 0.78, b * 0.34, min(a, b) * 0.12), 0.18, 0.05)
    hexrow(q, f, (-a + 0.45, b - c - 0.1), (-a + 0.45, -b + (1.5 if warn else 0.45)), max(2, int(h / 1.4)), t)
    hexrow(q, f, (a - 0.45, b - c - 0.1), (a - 0.45, -b + (1.5 if warn else 0.45)), max(2, int(h / 1.4)), t)
    if warn:
        edge(q, f, w - 0.1, min(1.0, h * 0.22), t + 0.03) if False else edge(
            q, f @ Matrix.Translation((0, -b + min(1.0, h * 0.22) / 2 + 0.06, 0)), w - 0.2, min(1.0, h * 0.22), t + 0.03
        )
    if hinges:
        for s in (-1, 1):
            hinge(q, f, s * a * 0.5, b + 0.3, min(1.5, w * 0.24), 0.32, 0.22)


def cage(q, f, w, h, lift=0.8, step=0.95, wire=0.11, bar=0.26):
    """A steel mesh guard standing `lift` off the surface on four bolted legs: tube frame, square mesh."""
    a, b = w / 2, h / 2
    pipe(q, "Hardware", [T(f, x, y, lift) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))], bar, 8, 1)
    for i in range(1, int(w / step) + 1):
        x = -a + i * w / (int(w / step) + 1)
        pipe(q, "Detail", [T(f, x, -b, lift - 0.06), T(f, x, b, lift - 0.06)], wire, 5, 1)
    for i in range(1, int(h / step) + 1):
        y = -b + i * h / (int(h / step) + 1)
        pipe(q, "Detail", [T(f, -a, y, lift + 0.08), T(f, a, y, lift + 0.08)], wire, 5, 1)
    for x in (-a, a):
        for y in (-b, b):
            spun(
                q,
                "Detail",
                T(f, x, y, lift - 0.35),
                T(f, x, y, lift + 0.32),
                [(0, bar * 1.1), (0.15, bar * 1.45), (0.85, bar * 1.45), (1, bar)],
                8,
            )
            pipe(q, "Hardware", [T(f, x, y, -0.1), T(f, x, y, lift)], bar * 0.85, 8, 1)
            q.slab("Hardware", f @ Matrix.Translation((x, y, -0.05)), box(-0.45, -0.45, 0.45, 0.45, 0.15), 0.2, 0.05)
            q.bolt(f, x, y, 0.2, 0.3, "Detail") if lift > 0.9 else None


def rambar(q, pts, r=0.5, bands=(), smooth=1):
    """A thick tube ram bar through points, collars at the corners, black and yellow sleeves on the given spans (index pairs)."""
    P = [Vector(v) for v in pts]
    pipe(q, "Hardware", P, r, 12, smooth)
    for i in range(1, len(P) - 1):
        spun(q, "Hardware", P[i] - (P[i] - P[i - 1]).normalized() * r, P[i], [(0, r), (0.3, r * 1.25), (1, r * 1.2)], 12)
        spun(q, "Hardware", P[i], P[i] + (P[i + 1] - P[i]).normalized() * r, [(0, r * 1.2), (0.7, r * 1.25), (1, r)], 12)
    for i in bands:
        a, b = P[i], P[i + 1]
        d = b - a
        n = 6
        for k in range(n):
            s = a + d * (0.2 + 0.6 * k / n)
            e = a + d * (0.2 + 0.6 * (k + 1) / n)
            spun(q, "Accent" if k % 2 == 0 else "Primary", s, e, [(0, r * 1.02), (0.08, r * 1.2), (0.92, r * 1.2), (1, r * 1.02)], 14)


def clampblock(q, at, d, r):
    """A split clamp with two bolts that holds a tube. d = along the tube."""
    at, d = Vector(at), Vector(d).normalized()
    spun(q, "Detail", at - d * r * 1.1, at + d * r * 1.1, [(0, r * 1.15), (0.15, r * 1.55), (0.85, r * 1.55), (1, r * 1.15)], 8)
