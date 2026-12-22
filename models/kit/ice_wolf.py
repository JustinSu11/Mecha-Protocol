"""A wolf of ice. Its body is cracked into shards around a glowing core, with a mane of spikes on them.

It is built in the axes of the film Justin approved on 2026-12-22 (docs/references/ice-wolf): x right, y up, z to the nose, in
studs. The part that uses it moves it to its place. Every shard belongs to one bone, and nothing bends. Our own design."""

import math

import numpy as np

from kit.dragon import egg, join, rod, surface, unit

DEEP, MID, PALE, SNOW = (np.array(c) for c in ((0.004, 0.035, 0.16), (0.018, 0.16, 0.52), (0.13, 0.47, 0.88), (0.86, 0.95, 1.0)))
# The film's wolf was modeled a little small, and grown around this place.
GROWN, FROM = 1.14, np.array([0, -2.6, 1.6])
HEAD, HEAD_SIZE, NOD = np.array([0, 4.45, 4.75]), 1.12, 0.20
FRONT_LEGS = {1: [(1.05, 1.5, 2.7), (1.35, -0.35, 2.3), (1.15, -2.0, 3.9)], -1: [(-1.05, 1.5, 2.7), (-1.45, -0.1, 3.2), (-1.3, -2.0, 5.3)]}
BACK_LEGS = {1: [(0.8, 1.3, -3.0), (1.25, -0.2, -2.7), (1.1, -0.9, -4.9)], -1: [(-0.8, 1.3, -3.0), (-1.2, 0.1, -3.6), (-1.15, -0.2, -5.9)]}
REACH = 8.65  # how far from the middle of the foot the ice may go


def grown(v):
    return (np.asarray(v, float) - FROM) * GROWN + FROM


def squashed(q, a, b, ra, rb, by=(1, 1, 1)):
    by = np.array(by, float)
    return rod(q / by, np.array(a) / by, np.array(b) / by, ra, rb) * by.min()


def all_of(shapes, soft):
    d = shapes[0]
    for other in shapes[1:]:
        d = join(d, other, soft)
    return d


def body(q):
    shapes = [
        squashed(q, (0, 2.2, 2.2), (0, 1.75, -1.0), 1.75, 1.2, (0.86, 1, 1)),
        squashed(q, (0, 1.75, -1.0), (0, 1.55, -3.2), 1.15, 1.2, (0.86, 1, 1)),
        squashed(q, (0, 2.6, 2.6), (0, 4.0, 4.1), 1.45, 1.05, (0.9, 1, 1)),
        rod(q, (0, 1.3, 2.9), (0, 2.6, 3.8), 1.1, 0.8),
    ]
    for hip, knee, foot in FRONT_LEGS.values():
        x, y, z = foot
        shapes += [rod(q, hip, knee, 0.95, 0.56), rod(q, knee, foot, 0.56, 0.40), squashed(q, (x, y - 0.1, z), (x, y - 0.2, z + 0.62), 0.5, 0.42, (1, 0.75, 1))]
    for hip, knee, heel in BACK_LEGS.values():
        x, y, z = heel
        shapes += [rod(q, hip, knee, 1.05, 0.55), rod(q, knee, heel, 0.55, 0.30), rod(q, heel, (x, y - 1.3, z - 0.5), 0.30, 0.30)]
    return all_of(shapes, 0.38)


def mirrored(q):
    return np.concatenate([np.abs(q[..., :1]), q[..., 1:]], -1)


def head(p):
    """The skull without the jaw, in its own axes: z to the nose."""
    q = mirrored(p)
    d = all_of(
        [
            egg(q, (0, 0.12, 0), (0.98, 0.84, 1.12)),
            squashed(q, (0, 0.02, 0.7), (0, -0.16, 2.15), 0.62, 0.36, (0.92, 0.86, 1)),
            rod(q, (0.36, 0.52, 0.72), (0.62, 0.52, 0.1), 0.24, 0.26),
            rod(q, (0.72, -0.2, 0.25), (0.62, -0.45, -0.5), 0.42, 0.5),
        ],
        0.22,
    )
    d = join(d, egg(q, (0, 0.06, 2.36), (0.24, 0.18, 0.22)), 0.07)
    d = np.maximum(d, -egg(q, (0.60, 0.22, 0.92), (0.25, 0.15, 0.36)))  # the eyes sit deep
    roof = q[..., 1] + 0.40 + np.clip(q[..., 2] - 0.1, -1, 9) * 0.035
    return np.where(q[..., 2] > 0.1, np.maximum(d, -roof), d)


def jaw(p):
    q = mirrored(p)
    d = join(rod(q, (0.44, -0.62, 0.15), (0.13, -0.66, 2.0), 0.27, 0.17), rod(q, (0, -0.72, 0.5), (0, -0.72, 1.95), 0.30, 0.20), 0.15)
    return np.maximum(d, q[..., 1] + 0.52)


def on_head(v):
    c, s = math.cos(NOD), math.sin(NOD)
    v = np.asarray(v, float) * HEAD_SIZE
    return np.stack([v[..., 0], v[..., 1] * c - v[..., 2] * s, v[..., 1] * s + v[..., 2] * c], -1) + HEAD


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def normals(tris):
    return unit(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]))


def clouds(p, size, seed):
    r = np.random.default_rng(seed)
    return 0.5 + 0.7 * np.mean([np.sin(p @ (r.normal(size=3) * size) + r.uniform(0, 6.3)) for _ in range(3)], 0)


def baked(tris, colors):
    """Cloudy patches in the ice, and a little light of its own, which the film's shader drew."""
    k = np.clip(clouds(tris, 1.9, 8), 0, 1)[..., None]
    return np.clip(colors * (0.62 + 0.75 * k) * [1.12, 1.18, 1.42], 0, 1)


class Shard:
    """A piece of ice on one bone, or on none. The faces where it broke off are left out, because only the core is behind them."""

    def __init__(self, bone, tris, colors, is_cut=None, angle=30, shortest=0.36):
        is_cut = np.zeros(len(tris), bool) if is_cut is None else is_cut
        self.bone, self.tris, self.colors = bone, tris[~is_cut], colors[~is_cut]
        self.edges = white_edges(tris, is_cut, angle, shortest)


def edges_of(tris):
    """Every edge that two triangles share: the two triangles, and the two ends."""
    _, index = np.unique(np.round(tris.reshape(-1, 3) * 400).astype(int), axis=0, return_inverse=True)
    index, found = index.reshape(-1, 3), {}
    for i, t in enumerate(index):
        for k in range(3):
            a, b = t[k], t[(k + 1) % 3]
            if a != b:
                found.setdefault((min(a, b), max(a, b)), []).append((i, k))
    for sides in found.values():
        if len(sides) == 2:
            (i, k), (j, _) = sides
            yield i, j, tris[i, k], tris[i, (k + 1) % 3]


def strip(corners, out):
    """Two triangles that face out."""
    made = [np.array([corners[k] for k in own]) for own in ((0, 1, 2), (0, 2, 3))]
    return [t if np.cross(t[1] - t[0], t[2] - t[0]) @ out > 0 else t[::-1] for t in made]


def inward(tri, normal, a, along):
    side = np.cross(normal, along)
    return side if side @ (tri.mean(0) - a) > 0 else -side


def white_edges(tris, is_cut, angle, shortest, wide=0.036):
    """Frost on every sharp edge: a thin pale strip just over it."""
    n, made = normals(tris), []
    for i, j, a, b in edges_of(tris):
        long = np.linalg.norm(b - a)
        if long < shortest or (is_cut[i] and is_cut[j]) or n[i] @ n[j] > math.cos(math.radians(angle)) or (tris[j].mean(0) - a) @ n[i] > 1e-4:
            continue
        along, out = (b - a) / long, unit(n[i] + n[j])
        k = min(wide, long * 0.12)
        a, b = a + along * k * 0.5 + out * 0.012, b - along * k * 0.5 + out * 0.012
        p = inward(tris[i], n[i], a, along) * k + n[i] * 0.012
        q = inward(tris[j], n[j], a, along) * k + n[j] * 0.012
        made += strip([a + p, b + p, b + q, a + q], out)
    return np.array(made).reshape(-1, 3, 3)


def snowy(shape, seed):
    """How the skin of the wolf is colored: blue patches, snow on top, and deep blue where it broke."""
    r = np.random.default_rng(seed)
    way, start = r.normal(size=3), r.uniform(0, 6)

    def colors(tris):
        up = np.repeat(normals(tris)[:, None, 1], 3, 1)
        c = mix(MID, PALE, 0.15 + 0.45 * (0.5 + 0.5 * np.sin(tris @ way * 1.1 + start)))
        c = mix(c, SNOW, np.clip(up, 0, 1) ** 2 * 0.55)
        return mix(c, DEEP * 1.6 + MID * 0.25, -shape(tris) / 0.16 - 0.15)

    return colors


def cells(shape, middles, step, triangles, gap, reach):
    """Cuts a shape into closed shards, one around each middle."""
    volume, out = [], []
    for i, own in enumerate(middles):
        others = [t for j, t in enumerate(middles) if j != i]

        def shard(q, own=own, others=others):
            d = shape(q)
            for t in others:
                d = np.maximum(d, (q - (own + t) / 2) @ unit(t - own) + gap / 2)
            return d

        low, high = own - reach, own + reach
        axes = [np.arange(a, b, 0.2) for a, b in zip(low, high)]
        volume.append(max(1, (shard(np.stack(np.meshgrid(*axes, indexing="ij"), -1)) < 0).sum()))
        out.append((shard, low, high, others))
    made = []
    for i, ((shard, low, high, others), own, much) in enumerate(zip(out, middles, volume)):
        points, faces = surface(shard, low, high, step, max(50, int(triangles * much / sum(volume))))
        tris = points[faces]
        n, at = normals(tris), tris.mean(1)
        is_cut = np.zeros(len(tris), bool)
        for t in others:
            way = unit(t - own)
            is_cut |= (n @ way > 0.94) & (np.abs((at - (own + t) / 2) @ way + gap / 2) < 0.05)
        made.append((tris, snowy(shape, i + 5)(tris), is_cut))
    return made


def crystal(at, way, long, wide, seed, sides=6, flat=1.0, rooted=True):
    """One spike of ice with uneven sides, pale at the tip."""
    r = np.random.default_rng(seed)
    at, way = np.array(at, float), unit(np.array(way, float))
    u = unit(np.cross(way, (0, 1, 0) if abs(way[1]) < 0.9 else (1, 0, 0)))
    w = np.cross(way, u)
    turns = np.sort((np.arange(sides) + r.uniform(-0.28, 0.28, sides)) / sides * math.tau) + r.uniform(0, 6)
    middle, widths = r.uniform(0.45, 0.72), r.uniform(0.82, 1.12, sides)

    def ring(share, size, uneven):
        return [at + way * long * (share + uneven * r.uniform(-0.09, 0.09)) + (u * math.cos(x) + w * math.sin(x) * flat) * wide * size * widths[i] for i, x in enumerate(turns)]

    low, high = ring(0, 0.82, 0), ring(middle, 1, 1)
    tip = at + way * long + (u * r.uniform(-0.3, 0.3) + w * r.uniform(-0.3, 0.3)) * wide
    tris = []
    for i in range(sides):
        j = (i + 1) % sides
        tris += [(low[i], low[j], high[j]), (low[i], high[j], high[i]), (high[i], high[j], tip)]
        if not rooted:
            tris.append((low[j], low[i], at - way * wide * 0.3))
    tris = np.array(tris)
    if (normals(tris) * (tris.mean(1) - at - way * long * 0.4)).sum() < 0:
        tris = tris[:, ::-1]
    tone = 1 + r.uniform(-0.15, 0.15)
    t = (tris - at) @ way / long
    face = np.repeat(0.5 + 0.5 * np.sin(normals(tris) @ (6.2, 3.4, 8.6) + seed)[:, None], 3, 1)
    c = mix(MID * tone, PALE, face * 0.55 + t * 0.25)
    c = mix(c, SNOW, np.clip((t - 0.72) * 1.7, 0, 0.7))
    c = mix(c, SNOW * 0.95, np.clip(0.32 - t, 0, 1) * 2.2 if rooted else np.clip(0.15 - t, 0, 1) * 2)
    return tris, c


def skin(start, way):
    """The last place inside the body on the way out from here."""
    start, way = np.array(start, float), unit(np.array(way, float))
    steps = start + way * np.arange(0, 5, 0.04)[:, None]
    inside = np.nonzero(body(steps) < 0)[0]
    return steps[inside[-1]] if len(inside) else start


def bone_at(p):
    """Which bone carries this place of the body. The legs stand still."""
    return "Neck" if p[1] > 2.9 and p[2] > 2.6 else None if p[1] < 0.55 and p[2] > 0 else "Body"


def core():
    """What glows through the cracks: the same body, a little thinner."""
    points, faces = surface(lambda q: body(q) + 0.17, np.array([-2.6, -3.0, -7.0]), np.array([2.6, 5.6, 6.6]), 0.17, 700)
    tris = points[faces]
    return [(bone_at(t.mean(0)), grown(t[None])) for t in tris]


def wolf(middles):
    """All shards of the wolf. `middles` is where the cells of its body are, from the film."""
    r = np.random.default_rng(12)
    r.normal(size=(36, 3))
    out, seed = [], [100]

    def add(bone, made, place=None, is_cut=None):
        tris, colors = made
        fine = (20, 0.16) if place else (30, 0.36)  # the head has the smallest edges
        out.append(Shard(bone, grown(place(tris) if place else tris), colors, is_cut, *fine))

    def spike(bone, at, way, long, wide, **how):
        add(bone, crystal(at, way, long, wide, seed[0], **how))
        seed[0] += 1

    for own, (tris, colors, is_cut) in zip(middles, cells(body, middles, 0.11, 3000, 0.045, 2.9)):
        add(bone_at(own), (tris, colors), is_cut=is_cut)
    skull = [np.array(m) for m in ((0, 0, 1.75), (0, 0.5, -0.1), (0.75, -0.45, -0.2), (-0.75, -0.45, -0.2))]
    for tris, colors, _ in cells(head, skull, 0.05, 1200, 0.02, 2.0):
        add("Head", (tris, colors), on_head)
    for tris, colors, _ in cells(jaw, [np.array((0, -0.7, 1.0))], 0.05, 240, 0, 1.6):
        colors[normals(tris)[:, 1] > 0.9] = (0.05, 0.012, 0.06)  # the inside of the mouth
        add("Jaw", (tris, colors), on_head)

    # The mane: rows of spikes around the neck and shoulders, swept back, longest on top.
    rows = [((0, 4.15, 3.9), 0.75, 1.9, 0.29, 11, "Neck"), ((0, 3.7, 3.4), 0.85, 2.6, 0.36, 13, "Neck"), ((0, 3.0, 2.6), 0.95, 3.0, 0.42, 13, "Body"), ((0, 2.5, 1.6), 1.05, 2.5, 0.36, 10, "Body")]
    for row, (middle, sweep, long, wide, count, bone) in enumerate(rows):
        for i in range(count):
            a = (i + 0.5 * (row % 2) + r.uniform(-0.2, 0.2)) / count * math.tau
            up = math.cos(a)
            if row > 1 and up < -0.35:
                continue
            way = unit(np.array([math.sin(a), up * 0.86, -0.5 * up]))
            back = np.array([0, 0.42, -0.92] if up > -0.2 else [0, -0.75, 0.1])
            at = skin(middle, way) - way * 0.25
            spike(bone, at, way * 0.62 + back * sweep, long * (0.72 + 0.38 * max(up, 0) + r.uniform(-0.12, 0.16)), wide * r.uniform(0.85, 1.15), flat=0.6)
    for i, z in enumerate(np.linspace(0.8, -3.2, 8)):  # the ridge along its back
        for x in (-0.35, 0.3):
            spike("Body", skin((x * 0.5, 1.6, z), (x, 1, 0)) - (0, 0.2, 0), (x * 0.9, 0.62, -1), 1.5 - 0.06 * i + r.uniform(-0.2, 0.25), 0.25, flat=0.6)
    for s in (1, -1):  # shoulders, elbows and thighs
        elbow, knee = np.array(FRONT_LEGS[s][1]), np.array(BACK_LEGS[s][1])
        for at, way, long, bone in [
            ((s * 0.9, 1.9, 2.4), (s, 0.15, -0.1), 1.2, "Body"),
            ((s * 0.9, 1.2, 2.4), (s, -0.2, -0.3), 1.1, "Body"),
            ((s * 0.9, 0.6, 2.5), (s, -0.1, -0.6), 1.0, "Body"),
            (elbow, (s * 0.5, 0, -1), 1.15, None),
            (elbow + (0, 0.5, 0), (s * 0.8, 0.2, -1), 0.95, None),
            ((s * 0.7, 1.4, -2.9), (s, 0.1, -0.6), 1.2, "Body"),
            ((s * 0.7, 0.8, -2.9), (s, -0.2, -0.8), 1.05, "Body"),
            (knee, (s * 0.4, 0.4, -1), 0.9, "Body"),
        ]:
            way = unit(np.array(way, float))
            spike(bone, skin(at, way) - way * 0.2, way + (0, 0.1, -0.55), long, 0.27, flat=0.6)
    for i in range(15):  # the tail, a comet of spikes
        t, a = i / 14, i * 2.4
        side = np.array([math.cos(a), math.sin(a), 0])
        spike("Tail", (0, 2.0 + t, -4.0 - 2.1 * t) + side * 0.16, (side[0] * 0.42 * (1 - t * 0.5), 0.38 + side[1] * 0.4, -1), 1.9 - 0.5 * t, 0.36 - 0.12 * t, flat=0.7)

    def on_skull(bone, at, way, long, wide, number, **how):
        add(bone, crystal(at, way, long, wide, number, rooted=False, **how), on_head)

    for s in (1, -1):
        on_skull("Head", (s * 0.58, 0.62, -0.25), (s * 0.34, 1, -0.42), 1.45, 0.40, 7 + s, sides=5, flat=0.5)
        for k, (y, z, long) in enumerate([(-0.05, -0.35, 1.25), (-0.4, -0.1, 1.15), (-0.62, 0.1, 0.85)]):
            on_skull("Head", (s * 0.8, y, z), (s * 0.75, -0.18 - k * 0.2, -1), long, 0.24, 30 + k * 3 + s, flat=0.55)
        on_skull("Head", (s * 0.27, 0.47, 1.22), (s * 0.42, 0.34, -1), 1.35, 0.22, 50 + s, flat=0.6)
        for k, (z, long) in enumerate([(2.08, 0.66), (1.75, 0.34), (1.45, 0.40), (1.15, 0.32)]):
            on_skull("Head", (s * (0.24 + 0.11 * k), -0.40, z), (s * 0.06, -1, 0.04), long, 0.105, 60 + k, sides=4)
        for k, (z, long) in enumerate([(1.92, 0.54), (1.55, 0.28), (1.28, 0.30)]):
            on_skull("Jaw", (s * (0.19 + 0.10 * k), -0.56, z), (s * 0.05, 1, 0), long, 0.095, 70 + k, sides=4)
    for k in range(4):
        x = k % 2 - 0.5
        on_skull("Head", (x * 0.3, 0.8, 0.25 - 0.28 * k), (x * 0.4, 0.62, -1), 1.0 + 0.16 * k, 0.2, 80 + k, flat=0.6)
    return out


def bead(at, size, lean=0, sides=6):
    """A small gem: a point at both ends of a ring."""
    ring = [np.array([math.cos(a), 0, math.sin(a)]) for a in (math.tau * i / sides for i in range(sides))]
    tris = []
    for i in range(sides):
        a, b = ring[i], ring[(i + 1) % sides]
        tris += [(b, a, np.array([0, 1.0, 0])), (a, b, np.array([0, -1.0, 0]))]
    v = np.array(tris) * size
    if (normals(v) * v.mean(1)).sum() < 0:
        v = v[:, ::-1]
    c, s = math.cos(lean), math.sin(lean)
    return np.stack([v[..., 0] * c - v[..., 1] * s, v[..., 0] * s + v[..., 1] * c, v[..., 2]], -1) + np.array(at)


def eyes():
    return [grown(on_head(bead((s * 0.50, 0.20, 0.93), (0.17, 0.07, 0.22), s * 0.42))) for s in (1, -1)]


def upright(at, lean, long, wide, seed):
    """A spike that stands up straighter until it stays over the foot, REACH from the middle."""
    x, y, z = lean
    for _ in range(40):
        tris, colors = crystal(at, (x, y, z), long, wide, seed)
        if np.abs(tris[..., [0, 2]]).max() < REACH:
            break
        x, z = x - 0.03 * np.sign(at[0]), z - 0.03 * np.sign(at[2])
    return tris, colors


def frost(floor):
    """The ice on the part: a ledge under the wolf, spikes that always stand, and frost on the ring."""
    out = []

    def add(tris, colors):
        out.append(Shard(None, tris, colors))

    for middle, size, seed, triangles, top in [((0, -3.5, 4.6), (2.9, 2.0, 2.2), 3, 200, -2.62), ((2.4, -4.4, 3.2), (1.7, 1.5, 1.7), 8, 80, None), ((-2.8, -4.3, 3.0), (1.8, 1.6, 1.7), 9, 80, None)]:
        r = np.random.default_rng(seed)
        ways = r.normal(size=(11, 3)) * [1, 0.5, 1]
        ways, far = unit(ways), r.uniform(0.72, 0.98, 11)
        middle, size = np.array(middle), np.array(size)

        def ledge(q, ways=ways, far=far, middle=middle, size=size, top=top):
            d = (((q - middle) / size) @ ways.T - far).max(-1) * size.min()
            d = np.maximum(d, floor - q[..., 1])
            return d if top is None else np.maximum(d, q[..., 1] - top + 0.05 * np.sin(q[..., 0] * 3))

        points, faces = surface(ledge, middle - size * 1.25, middle + size * 1.25, 0.12, triangles)
        tris = points[faces]
        n = normals(tris)
        high = np.clip((tris[..., 1] - floor) / (size[1] * 1.6), 0, 1)
        c = mix(MID * 0.8, PALE, 0.2 + 0.4 * high * (0.5 + 0.5 * np.sin(n @ (5, 2, 7) + seed))[:, None])
        add(tris, mix(c, np.array([0.40, 0.62, 0.80]), np.repeat(np.clip(n[:, 1] * 1.3 - 0.3, 0, 1)[:, None] * 0.85, 3, 1)))
    stands = []
    # They lean back and out like a wave, the way the wind blows.
    for x, z, lean, long, wide, count, spread, seed in [
        (-4.2, -2.6, (-0.24, 1, -0.30), 12.4, 1.15, 9, 0.22, 1),
        (4.6, -2.4, (0.36, 1, -0.34), 9.4, 0.95, 8, 0.24, 2),
        (-5.6, 0.9, (-0.40, 1, 0.02), 6.6, 0.72, 6, 0.26, 3),
        (5.6, 1.2, (0.45, 1, 0.10), 5.0, 0.62, 5, 0.28, 4),
        (0.6, -4.6, (0.08, 1, -0.50), 6.2, 0.8, 6, 0.28, 5),
    ]:
        r = np.random.default_rng(seed)
        stands.append((x, z, *lean, long, wide))
        for k in range(count):
            a = k / count * math.tau + r.uniform(-0.4, 0.4)
            c, s, away = math.cos(a), math.sin(a), wide * r.uniform(1.0, 1.7)
            out_by = spread * r.uniform(0.5, 1.3)
            stands.append((x + c * away, z + s * away, lean[0] + c * out_by, lean[1], lean[2] + s * out_by, long * r.uniform(0.34, 0.80), wide * r.uniform(0.45, 0.78)))
    for i, (x, z, a, b, c, long, wide) in enumerate(stands):
        add(*upright((x, floor, z), (a, b, c), long, wide, 300 + i))
    r = np.random.default_rng(12)
    for i in range(30):  # on the rim of the ring, thick on one side
        a = r.normal(2.25, 0.34) if i < 21 else r.normal(0.25, 0.22)
        way = np.array([math.cos(a), math.sin(a), 0])
        side = 1 if i % 2 else -1
        lean = way * 0.8 + (-0.4 + r.uniform(-0.2, 0.2), 0.35, side * 0.3 - 0.45 + r.uniform(-0.25, 0.25))
        add(*crystal((0, 1.2, side * 0.45) + way * 5.05, lean, r.uniform(0.6, 1.2) * (2.6 if i % 5 == 0 else 1.5), r.uniform(0.26, 0.42), 400 + i, sides=5))
    return out


def crown(floor):
    """A ring of spikes around the foot."""
    r, out = np.random.default_rng(31), []
    for i in range(30):
        a = i / 30 * math.tau + r.uniform(-0.06, 0.06)
        c, s, far = math.cos(a), math.sin(a), 5.5 + 0.7 * (i % 2)
        long = (2.8 + 3.0 * r.uniform()) * (0.8 if c > 0.5 else 1.15)
        out.append(Shard(None, *upright((s * far, floor, c * far), (s * 0.45, 1, c * 0.45 - 0.1), long, 0.36 + 0.16 * r.uniform(), 500 + i)))
    return out


def blizzard(middle, radius):
    """The way through: a disk that goes from night to a white rim, and arms of snow that turn over both sides of it."""
    still, turning = [], []
    ring = [np.array([math.cos(math.tau * i / 28), math.sin(math.tau * i / 28), 0]) * radius for i in range(29)]
    night, blue, snow = np.array([0.004, 0.03, 0.16]), np.array([0.03, 0.2, 0.6]), np.array([0.62, 0.9, 1.0])
    # How far out each shade of the disk is.
    tones = [(0, night), (0.45, mix(night, blue, 0.5)), (0.8, blue), (0.93, mix(blue, snow, 0.45)), (1, snow)]
    disk, shade = [], []
    for side in (1, -1):
        for a, b in zip(ring, ring[1:]):
            z = np.array([0, 0, 0.05 * side])
            for (low, inner), (high, outer) in zip(tones, tones[1:]):
                near_a, near_b, far_a, far_b = a * low + z, b * low + z, a * high + z, b * high + z
                for tri, own in (((near_a, far_a, far_b), (inner, outer, outer)), ((near_a, far_b, near_b), (inner, outer, inner))):
                    if low > 0 or tri[2] is far_b:
                        disk.append(tri if side > 0 else tri[::-1])
                        shade.append(own if side > 0 else own[::-1])
    still.append(Shard(None, np.array(disk) + middle, np.array(shade)))
    r = np.random.default_rng(6)
    arms, tones = [], []
    for side in (1, -1):
        for _ in range(26):
            start, outer, long, wide = r.uniform(0, math.tau), radius * r.uniform(0.5, 1) ** 0.6 * 0.99, r.uniform(0.9, 2.0), r.uniform(0.10, 0.30)
            z, tone, last = side * r.uniform(0.08, 0.16), r.uniform(0.6, 1), None
            for k in range(8):
                t = k / 7
                far = outer * math.exp(-0.42 * t * long)
                a, half = start + t * long, wide * math.sin(math.pi * min(1, 0.12 + t * 0.88)) * far / radius
                c, s = math.cos(a), math.sin(a)
                now = np.array([[c * (far - half), s * (far - half), z], [c * (far + half), s * (far + half), z]])
                color = mix(blue, snow, np.array(tone * (1 - t * 0.6) * far / radius))
                if last is not None:
                    for tri in ((last[0][0], last[0][1], now[1]), (last[0][0], now[1], now[0])):
                        tri = np.array(tri)
                        arms.append(tri if normals(tri[None])[0, 2] * side > 0 else tri[::-1])
                        tones.append(np.tile(color, (3, 1)))
                last = (now, color)
    turning.append(Shard("Gate", np.array(arms) + middle, np.array(tones)))
    return still + turning


def adrift():
    """Small pieces of ice that float around the part."""
    r, out = np.random.default_rng(9), []
    for i in range(16):
        a, far = i * 2.4, r.uniform(5.6, 7.8)
        at = (far * math.sin(a), r.uniform(-2.5, 6.5), far * math.cos(a))
        out.append(Shard("Drift", *crystal(at, r.normal(size=3), r.uniform(0.35, 0.8), r.uniform(0.12, 0.22), 700 + i, sides=5, rooted=False)))
    return out
