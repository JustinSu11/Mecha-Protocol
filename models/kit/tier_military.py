"""Grade 5, Military: the colors, the way of joining and the pieces that all parts of this grade share ("Part grades" in docs/DESIGN.md).

Tier 5"""

from kit.tiers import *  # noqa: F403

"""Tier 5, Military: clean factory steel. Olive faceted plates with exact gaps over dark machinery, rows of flush bolts,
quick latches, lifting eyes, bone white stencils, ribbed box covers. Reuse for any part type. Run after base.py."""
COL = dict(Primary="#6f7a4e", Secondary="#454d35", Accent="#d8d2bd", Hardware="#1b1d1c", Detail="#8b8f8c")
LOOK = dict(Primary=(0.3, 0.5), Secondary=(0.3, 0.55), Accent=(0.1, 0.5), Detail=(0.85, 0.35), Hardware=(0.65, 0.45))
V = lambda x, y, z: Vector((x, y, z))


def FR(at, n, up):
    """A frame on a surface: it grows along n, its v is `up`, and text on it reads the right way round."""
    n, up = Vector(n).normalized(), Vector(up).normalized()
    up = (up - n * up.dot(n)).normalized()
    return frame(at, up.cross(n), up)


def flush(q, f, x, y, z, r=0.17):
    """A flush bolt: a low bare-metal disc with a dark socket."""
    a = f @ V(x, y, z)
    n = f.to_3x3() @ V(0, 0, 1)
    spun(q, "Detail", a - n * 0.05, a + n * 0.09, [(0, r), (0.6, r), (1, r * 0.8)], 10)
    spun(q, "Hardware", a + n * 0.07, a + n * 0.12, [(0, r * 0.42), (1, r * 0.36)], 6)


def row(q, f, p0, p1, z, n, r=0.17):
    """An even row of flush bolts."""
    for i in range(n):
        t = i / max(1, n - 1)
        flush(q, f, p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z, r)


def plate(q, f, w, h, ch="Primary", t=0.45, cut=None, bolts=True, raise_=True):
    """The faceted armor plate: cut corners, a second shallow facet on top, a flush bolt row along both ends."""
    c = min(w, h) * 0.22 if cut is None else cut
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, c), t, 0.13)
    if raise_:
        q.slab(ch, f @ Matrix.Translation((0, 0, t - 0.06)), box(-w * 0.27, -h * 0.36, w * 0.27, h * 0.36, min(w, h) * 0.14), 0.22, 0.17)
    if bolts:
        nx, ny = max(2, int(h / 1.1)), 0.36
        for s in (-1, 1):
            row(q, f, (s * (w / 2 - 0.36), -h / 2 + max(c, 0.4)), (s * (w / 2 - 0.36), h / 2 - max(c, 0.4)), t, nx, 0.15)


def latch(q, f, s=1.0):
    """A quick latch: base, over-centre lever, wire hook and keeper. f grows outward, v points from base to keeper."""
    S = lambda x, y, z: f @ V(x * s, y * s, z * s)
    for y0, y1 in ((-1.0, -0.25), (0.55, 1.0)):
        q.slab("Hardware", f @ Matrix.Translation((0, 0, 0)), box(-0.45 * s, y0 * s, 0.45 * s, y1 * s, 0.1 * s), 0.18 * s, 0.04)
    for x in (-0.28, 0.28):
        pipe(q, "Detail", [S(x, -0.45, 0.32), S(x, 0.2, 0.36), S(x, 0.78, 0.22)], 0.07 * s, 6, 1)
    pipe(q, "Detail", [S(-0.28, 0.78, 0.22), S(0.28, 0.78, 0.22)], 0.09 * s, 6, 1)
    q.slab(
        "Accent",
        f @ Matrix.Translation((0, -0.45 * s, 0.26 * s)) @ Matrix.Rotation(-0.18, 4, "X"),
        box(-0.24 * s, -0.55 * s, 0.24 * s, 0.35 * s, 0.1 * s),
        0.18 * s,
        0.05,
    )
    spun(q, "Hardware", S(-0.45, -0.45, 0.24), S(0.45, -0.45, 0.24), [(0, 0.13 * s), (1, 0.13 * s)], 8)


def eye(q, at, up, s=1.0, turn=(0, 1, 0)):
    """A lifting eye: collar, nut and forged ring."""
    at, up = Vector(at), Vector(up).normalized()
    u = Vector(turn)
    u = (u - up * u.dot(up)).normalized()
    spun(q, "Hardware", at - up * 0.1, at + up * 0.25 * s, [(0, 0.55 * s), (0.7, 0.55 * s), (1, 0.42 * s)], 12)
    spun(q, "Detail", at + up * 0.2 * s, at + up * 0.5 * s, [(0, 0.36 * s), (0.8, 0.36 * s), (1, 0.26 * s)], 6)
    # The ring stands in the collar itself: the game model loses the nut, and the ring would float over the gap.
    c = at + up * 0.68 * s
    q.loop("Detail", [c + u * math.cos(TAU * i / 12) * 0.52 * s + up * math.sin(TAU * i / 12) * 0.52 * s for i in range(12)], 0.16 * s, 8)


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
    "9": "abcdfg",
    "M": "efabc",
    "A": "efabcg",
    "-": "g",
}


def stencil(q, f, text, h, z=0.0, ch="Accent"):
    """Bone white stencil characters, with the breaks a stencil leaves. Centred on f at height z."""
    w, t = h * 0.55, h * 0.16
    adv = w + h * 0.24
    x0 = -(len(text) * adv - h * 0.24) / 2
    with q.readable(f):
        for i, c in enumerate(text):
            x = x0 + i * adv
            g = t * 0.35
            P = dict(
                a=(g, h - t, w - g, h),
                g=(g, h / 2 - t / 2, w - g, h / 2 + t / 2),
                d=(g, 0, w - g, t),
                f=(0, h / 2 + g / 2, t, h - g / 2),
                b=(w - t, h / 2 + g / 2, w, h - g / 2),
                e=(0, g / 2, t, h / 2 - g / 2),
                c=(w - t, g / 2, w, h / 2 - g / 2),
            )
            for k in SEG.get(c, ""):
                a, b_, c_, d = P[k]
                q.slab(ch, f @ Matrix.Translation((x, -h / 2, z)), box(a, b_, c_, d), 0.06, 0.015)
            if c == "M":
                q.slab(ch, f @ Matrix.Translation((x, -h / 2, z)), box(w / 2 - t / 2, h * 0.45, w / 2 + t / 2, h - t - g), 0.06, 0.015)


def chevrons(q, f, n, h, z=0.0, ch="Accent"):
    """Arrow marks pointing to +u."""
    for i in range(n):
        x = i * h * 0.7 - n * h * 0.35
        q.slab(
            ch,
            f @ Matrix.Translation((x, 0, z)),
            [(0, -h / 2), (h * 0.3, -h / 2), (h * 0.72, 0), (h * 0.3, h / 2), (0, h / 2), (h * 0.42, 0)],
            0.06,
            0.015,
        )


def ribbed(q, f, w, h, ch="Secondary", t=0.5, ribs=4):
    """A ribbed box cover: a chamfered lid, raised ribs across it, a flush bolt in every corner and between."""
    q.slab("Hardware", f, box(-w / 2 - 0.14, -h / 2 - 0.14, w / 2 + 0.14, h / 2 + 0.14, 0.5), 0.14, 0.03)
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, 0.45), t, 0.14)
    for i in range(ribs):
        x = -w / 2 + 0.9 + (w - 1.8) * i / max(1, ribs - 1)
        q.slab(ch, f @ Matrix.Translation((x, 0, t - 0.05)), box(-0.2, -h / 2 + 0.65, 0.2, h / 2 - 0.65, 0.14), 0.3, 0.11)
    for s in (-1, 1):
        row(q, f, (-w / 2 + 0.45, s * (h / 2 - 0.34)), (w / 2 - 0.45, s * (h / 2 - 0.34)), t, max(3, int(w / 1.6)), 0.15)
