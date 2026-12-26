"""Unsaid: a three-barrelled mortar that rises out of an open spellbook. Its burning pages fan out behind the barrels, and it fires shells wrapped in spells.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.runes import rune

from parts.ForbiddenMortar import BARRELS, LEAN, Rig, blend, ccw, flank, hex_, lean, middle, move, round_, smaller, tinted, under
from parts.ForbiddenMortar2 import crate, rivets, strip, tile

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#1e151b",  # black leather and iron
    "Secondary": "#560f38",  # wine-red leather
    "Accent": "#c2914a",  # old brass
    "Hardware": "#110d12",
    "Detail": "#8a8089",
    "Ivory": "#a08357",  # parchment
    "Foam": "#7d6340",  # the edges of old pages
    "Rock": "#4b3423",  # burnt paper
    "Copper": "#8a6432",
    "Void": "#050305",
    "Glow": "#ffd6f8",
}
GLOW = "#ffd6f8"
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail", "Ivory", "Foam", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10450
SHADES = {"Glow": tinted(GLOW)}
V = Vector
NIGHT, DEEP, MAGENTA, BRIGHT, HOT = (hex_(c) for c in ("#1c0218", "#560648", "#a80f90", "#e022c8", "#ff7ae8"))

PIVOT = lean(0, -11.2, 0)
WIDE = 5.95  # half of the book
GUTTER = (-1.7, -7.7)  # where all pages meet: y and z


def spell(at):
    """Light behind a window, with clouds in it."""
    n = 0.5 + 1.0 * noise.noise(V(at) * 0.6 + V((2, 9, 4))) + 0.4 * noise.noise(V(at) * 1.7)
    return blend([NIGHT, DEEP, MAGENTA, BRIGHT], n * 0.9)


# ---------------------------------------------------------------- pages


class Leaf:
    """A sheet as wide as the book that starts in the gutter and bends. `up` is 1 for one that stands and -1 for one that lies."""

    def __init__(self, path, up=1):
        self.path, self.up = [V((0, y, z)) for y, z in path], up
        self.far = [0.0]
        for a, b in zip(self.path, self.path[1:]):
            self.far.append(self.far[-1] + (b - a).length)
        self.long = self.far[-1]

    @classmethod
    def bent(cls, start, end, long, steps=7, shift=0.0):
        """A path that leaves the gutter at one angle and ends at another."""
        y, z = GUTTER[0] - shift, GUTTER[1]
        path = [(y, z)]
        for i in range(steps):
            t = (i + 0.5) / steps
            a = math.radians(start + (end - start) * t * t * (3 - 2 * t))
            y, z = y + math.cos(a) * long / steps, z + math.sin(a) * long / steps
            path.append((y, z))
        return cls(path)

    def way(self, i):
        a, b = self.path[max(i - 1, 0)], self.path[min(i + 1, len(self.path) - 1)]
        t = (b - a).normalized()
        return t, V((0, t.z, -t.y)) * self.up

    def rows(self, wide, front, back):
        """The four corners of each cut: two on the front, two on the back."""
        made = []
        for i, p in enumerate(self.path):
            _, n = self.way(i)
            made.append([p + V((x, 0, 0)) + n * h for x, h in ((-wide, front), (wide, front), (wide, -back), (-wide, -back))])
        return made

    def spot(self, s, x=0.0, lift=0.0, behind=False):
        """A frame on the sheet, this far from the gutter. Its v goes to the end of the page, or to the gutter for a lying one."""
        i = max(j for j, d in enumerate(self.far[:-1]) if d <= s + 1e-6)
        a, b = self.path[i], self.path[i + 1]
        t = (b - a).normalized()
        n = V((0, t.z, -t.y)) * self.up
        p = a + t * (s - self.far[i]) + V((x, 0, 0))
        n = -n if behind else n
        t = t * self.up
        return face(p + n * lift, t.cross(n), t, n)


def write(g, f, number, size, w=0.16, z=0.0, tone=BRIGHT, q=None, ch="Glow", tall=1.25):
    """One rune in the middle of a frame, as thick strokes."""
    q = q or g.k
    with g.tint(lambda _: tone):
        for a, b in rune(number)[: 3 if q is g.k else 4]:
            a, b = V(((a[0] - 0.5) * size, (a[1] - 0.5) * size * tall)), V(((b[0] - 0.5) * size, (b[1] - 0.5) * size * tall))
            d = (b - a).normalized() * w / 2
            n = V((-d.y, d.x))
            g.lid(q, ch, f, [a - d - n, b + d - n, b + d + n, a - d + n], z - 0.05, z + 0.08)


def torn(g, leaf, wide, thick, seed, burn=True):
    """The end of a page: torn, with a line of light along it where it still burns."""
    k, dice = g.k, random.Random(seed)
    f = leaf.spot(leaf.long - 0.01, 0, 0)
    n = 7
    xs = [-wide + 2 * wide * i / n + (dice.uniform(-0.35, 0.35) if 0 < i < n else 0) for i in range(n + 1)]
    ys = [dice.uniform(0.05, 0.35) if i % 2 else dice.uniform(0.45, 1.0) for i in range(n + 1)]
    edge = list(zip(xs, ys))
    for ch, more, a, b in (("Rock", 0.0, -thick, 0.0),) + ((("Glow", 0.16, -thick * 0.72, -thick * 0.28),) if burn else ()):
        shape = [(-wide - more * 0.5, -0.02), (wide + more * 0.5, -0.02)] + [(x, y + more) for x, y in reversed(edge)]
        with g.tint(lambda at: blend([DEEP, MAGENTA, BRIGHT], 0.6 + 0.8 * noise.noise(V(at) * 0.8))):
            g.prism(k, ch, f, ccw(shape), a, b)


def lines(g, leaf, s0, s1, x0, x1, lift, seed, behind=False, step=0.72):
    """Small writing: rows of ink, and here and there a word that glows."""
    dice = random.Random(seed)
    s = s0
    while s < s1:
        x = x0
        while x < x1 - 0.5:
            w = min(dice.uniform(0.5, 2.1), x1 - x)
            lit = dice.random() < 0.16
            f = leaf.spot(s, x + w / 2, lift, behind)
            with g.tint(lambda _: MAGENTA):
                g.lid(g.o, "Glow" if lit else "Void", f, box(-w / 2, -0.08, w / 2, 0.08), -0.05, 0.045)
            x += w + dice.uniform(0.16, 0.34)
        s += step


def page(g, leaf, seed, wide=WIDE, thick=0.3, front=True, back=True):
    """A thick old page: burnt brown at its edges, parchment on both faces."""
    k = g.k
    rows = leaf.rows(wide, 0.0, thick)
    k.loft("Rock", FLAT, rows)
    last = len(rows) - 1
    ahead = lambda p: p - V((0, 1, 0.4 * leaf.up)) if leaf.up > 0 else p - V((0, 0, 1))
    if front:
        strip(g, k, "Ivory", rows, 1, last, 0, 1, ahead, 0.1, 0.3)
    if back:
        strip(g, k, "Ivory", rows, 2, last, 3, 2, lambda p: p + V((0, 1, 0.4)), 0.1, 0.3)
    torn(g, leaf, wide, thick, seed)


# The pages that stand behind the barrels, from the first one to the one next to the cover: the angle at their end, and their length.
FAN = ((66, 15.9), (76, 15.2), (87, 14.6), (97, 14.1), (107, 13.7), (116, 13.3))


def fan(g):
    leaves = [Leaf.bent(112 + i * 1.6, end, long, shift=i * 0.14) for i, (end, long) in enumerate(FAN)]
    for i, leaf in enumerate(leaves):
        w = WIDE - 0.12 * (i % 2)
        page(g, leaf, 11 + i, w)
        # The biggest words glow from far away.
        for j in range(4):
            x = (j - 1.5) * 3.1
            write(g, leaf.spot(leaf.long - 1.75, x, 0.1), 20 + i * 7 + j, 1.5, 0.2, tone=BRIGHT if (i + j) % 2 else MAGENTA, q=g.k if i == 0 and j in (0, 3) else g.o)
            write(g, leaf.spot(leaf.long - 1.6, x, 0.4, True), 60 + i * 7 + j, 1.4, 0.2, tone=BRIGHT if (i + j) % 3 else MAGENTA, q=g.k if i > 2 and j in (1, 2) else g.o)
        lines(g, leaf, 2.6, leaf.long - 3.2, -w + 0.9, w - 0.9, 0.1, i)
        lines(g, leaf, 7.0, leaf.long - 2.8, -w + 0.9, w - 0.9, 0.4, 40 + i, True)
    return leaves


def cover(g):
    """The back of the book: black leather with brass corners, a frame, and a seal that holds the word in."""
    k, o = g.k, g.o
    leaf = Leaf.bent(120, 122, 12.2, shift=0.95)
    w, t = WIDE + 0.45, 0.62
    rows = leaf.rows(w, 0.0, t)
    k.loft("Accent", FLAT, rows)
    last = len(rows) - 1
    inside, outside = lambda p: p - V((0, 1, 0.8)), lambda p: p + V((0, 1, 0.8))
    strip(g, k, "Secondary", rows, 1, last, 0, 1, inside, 0.1, 0.1)
    strip(g, k, "Primary", rows, 0, last, 3, 2, outside, 0.16, 0.13)
    for a, b, d in ((1, 2, -1), (0, 3, 1)):
        strip(g, k, "Primary", rows, 0, last, a, b, lambda p: p + V((d, 0, 0)), 0.08, 0.16)
    tile(g, k, "Primary", rows[last], leaf.way(last)[0], 0.1, 0.12)
    lift = t + 0.16
    # A raised frame with a panel of red leather in it, over and under the seal.
    for s, h in ((2.0, 1.5), (10.1, 1.5)):
        f = leaf.spot(s, 0, lift, True)
        g.field(f, box(-3.4, -h / 2, 3.4, h / 2, 0.3), 0, 0.22)
        for j in range(4):
            write(g, f @ move((j - 1.5) * 1.55, 0), 90 + j + int(s), 0.95, 0.14, 0.22, MAGENTA, o)
    f = leaf.spot(6.05, 0, lift, True)
    seal(g, f, 2.75)
    # Corners of brass, and two straps with buckles.
    for sx in (-1, 1):
        for s, sy in ((1.0, -1), (11.2, 1)):
            q = leaf.spot(s, sx * (w - 1.1), lift, True)
            shape = ccw([(sx * 1.2, sy * 1.1), (-sx * 1.3, sy * 1.1), (-sx * 0.9, sy * 0.3), (-sx * 0.1, -sy * 0.2), (sx * 0.4, -sy * 1.2), (sx * 1.2, -sy * 1.5)])
            g.prism(k, "Accent", q, shape, -0.05, 0.3, 0.92)
            g.field(q @ move(sx * 0.25, sy * 0.3), box(-0.42, -0.42, 0.42, 0.42, 0.2), 0.3, 0.2)
            for x, y in ((0.8, -0.9), (-0.8, 0.8)):
                g.nut(q, sx * x, sy * y, 0.3, 0.14, "Hardware")
        for s in (4.3, 8.4):
            q = leaf.spot(s, sx * (w - 1.35), lift, True)
            g.lid(k, "Secondary", q, box(-1.4, -0.45, 1.4, 0.45), -0.05, 0.2)
            g.lid(k, "Accent", q, box(-0.5, -0.65, 0.5, 0.65, 0.15), 0.1, 0.36)
            g.lid(o, "Hardware", q, box(-0.24, -0.38, 0.24, 0.38, 0.08), 0.3, 0.45)
            for x in (-1.1, 1.1):
                g.nut(q, x, 0, 0.2, 0.13)
    for i in range(1, last):
        for sx in (-1, 1):
            q = leaf.spot(leaf.far[i], sx * (w - 0.35), lift, True)
            g.nut(q, 0, 0, 0, 0.12)
    # Two rams hold it up.
    for s in (-1, 1):
        a, b = V((s * 3.3, -6.5, -7.9)), leaf.spot(6.3, s * 5.0, t + 0.6, True) @ V((0, 0, 0))
        g.ram(a, b, 0.46)
        crate(g, [(s * 2.3, -7.1), (s * 4.0, -7.1), (s * 4.2, -5.8), (s * 2.3, -5.8)], -8.75, -7.95, 0.85, "Hardware", "Primary")
        g.lid(k, "Accent", leaf.spot(6.3, s * 5.0, lift, True), box(-0.75, -0.75, 0.75, 0.75, 0.2), -0.05, 0.22)
    return leaf


def seal(g, f, r):
    """A round seal: brass rings, eight glowing runes between them, and a star with one closed word in the middle."""
    k, o = g.k, g.o
    circle_ = lambda s, n=16: [(math.cos(TAU * i / n) * s, math.sin(TAU * i / n) * s) for i in range(n)]
    g.lid(k, "Accent", f, circle_(r), -0.05, 0.22)
    g.lid(k, "Hardware", f, circle_(r - 0.18), 0.1, 0.3)
    for i in range(8):
        a = TAU * i / 8
        write(g, f @ Matrix.Rotation(a, 4, "Z") @ move(0, r * 0.77), 130 + i, 0.72, 0.13, 0.3, BRIGHT, o)
    g.lid(k, "Accent", f, circle_(r * 0.56, 12), 0.2, 0.44)
    with g.tint(lambda at: blend([HOT, BRIGHT, MAGENTA, DEEP], (f.inverted() @ V(at)).length / r * 1.7)):
        g.lid(k, "Glow", f, circle_(r * 0.48, 12), 0.3, 0.52)
    for i in range(4):
        q = f @ Matrix.Rotation(TAU * i / 4 + 0.4, 4, "Z")
        g.lid(k, "Primary", q, ccw([(-0.14, 0.12), (0.14, 0.12), (0.3, r * 0.52), (-0.3, r * 0.52)]), 0.44, 0.7)
    g.husk(k, "Accent", f @ V((0, 0, 0.4)), f @ V((0, 0, 0.95)), [(0, 0.5), (1, 0.34)], 6, end=True)


def near_half(g):
    """The half of the book that lies in front of the barrels: a cover, a block of pages, the top page with its writing, and a ribbon."""
    k, o = g.k, g.o
    y, z = GUTTER
    # The cover.
    w = WIDE + 0.4
    base = [(-w, -1.9), (w, -1.9), (w, 8.6), (w - 0.5, 9.3), (-w + 0.5, 9.3), (-w, 8.6)]
    g.prism(k, "Accent", FLAT, inset(base, -0.08), -8.62, -8.3)
    g.prism(k, "Primary", FLAT, base, -8.72, -8.2)
    # The block of pages, three layers that each reach a little less far.
    top = [(y + 0.1, z), (y + 0.9, z + 0.75), (y + 2.3, z + 1.15), (y + 5.2, z + 1.1), (y + 8.0, z + 0.85), (y + 10.3, z + 0.65)]
    low = lambda t: [(p, -8.25 + (q + 8.25) * t) for p, q in top]
    for i, (ch, out) in enumerate((("Foam", 0.05), ("Ivory", 0.14), ("Foam", 0.0), ("Ivory", 0.1))):
        rows = [[(-WIDE + out, p, u), (WIDE - out, p, u), (WIDE - out, p, v), (-WIDE + out, p, v)] for (p, u), (_, v) in zip(low(i / 4), low((i + 1) / 4))]
        rows[-1] = [(x, p - out, q) for x, p, q in rows[-1]]
        k.loft(ch, FLAT, rows)
        # Close up, each layer is many sheets.
        for t in (0.25, 0.5, 0.75):
            line = [(p, (u + v) / 2) for (p, u), (_, v) in zip(low((i + t - 0.03) / 4), low((i + t + 0.03) / 4))]
            for sx in (-1, 1):
                pipe(o, "Rock", [(sx * (WIDE - out), p, q) for p, q in line], 0.035, 4, 1)
            pipe(o, "Rock", [(-WIDE + out, line[-1][0] - out, line[-1][1]), (WIDE - out, line[-1][0] - out, line[-1][1])], 0.035, 4, 1)
    leaf = Leaf(top, -1)
    rows = leaf.rows(WIDE - 0.05, 0.16, 0.02)
    k.loft("Rock", FLAT, rows)
    strip(g, k, "Ivory", rows, 1, len(rows) - 1, 0, 1, lambda p: p - V((0, 0, 1)), 0.1, 0.3)
    # Its page has a circle of runes on it, in a frame of ink.
    circle_ = leaf.spot(6.6, 0, 0.27)
    for r in (2.75, 1.75):
        with g.tint(lambda _: BRIGHT if r > 2 else MAGENTA):
            g.skin(k, "Glow", [[circle_ @ V((math.cos(TAU * i / 16) * u, math.sin(TAU * i / 16) * u, z)) for i in range(16)] for u, z in ((r - 0.09, -0.05), (r, 0.12), (r + 0.09, -0.05))])
    for j in range(8):
        write(g, circle_ @ Matrix.Rotation(TAU * j / 8, 4, "Z") @ move(0, 2.25), 180 + j, 0.62, 0.12, tone=BRIGHT, q=o, tall=1.1)
    for j in range(3):
        a, b = (V((math.cos(TAU * (j + t) / 3 + 0.5) * 1.72, math.sin(TAU * (j + t) / 3 + 0.5) * 1.72)) for t in (0, 1))
        d = (b - a).normalized() * 0.06
        n = V((-d.y, d.x))
        with g.tint(MAGENTA):
            g.lid(k, "Glow", circle_, [a - n, b - n, b + n, a + n], -0.05, 0.08)
    for sx in (-1, 1):
        lines(g, leaf, 3.6, 10.6, *sorted((sx * 3.1, sx * (WIDE - 0.8))), 0.26, 70 + sx)
        for a, b in zip((3.4, 5.6, 8.4), (5.6, 8.4, 11.0)):
            u, v = leaf.spot(a, sx * (WIDE - 0.62), 0.26) @ V((0, 0, 0)), leaf.spot(min(b, leaf.long - 0.4), sx * (WIDE - 0.62), 0.26) @ V((0, 0, 0))
            pipe(k, "Rock", [u, v], 0.07, 4, 1)
    # Brass corners, and the feet they stand on.
    for s in (-1, 1):
        g.prism(k, "Accent", FLAT, ccw([(s * (w + 0.12), 8.65), (s * (w + 0.12), 7.4), (s * (w - 0.45), 7.7), (s * (w - 0.75), 8.6), (s * (w - 1.6), 8.85), (s * (w - 1.9), 9.42), (s * (w - 0.5), 9.42)]), -8.84, -8.05)
        g.lid(k, "Secondary", FLAT, ccw([(s * (w - 0.02), 8.55), (s * (w - 0.35), 8.3), (s * (w - 0.6), 8.8), (s * (w - 1.1), 9.2), (s * (w - 0.5), 9.25)]), -8.1, -7.9)
        k.loft("Hardware", FLAT, [[(s * x, y_, h) for x, y_ in box(5.0 - e, 7.4 - e, 6.1 + e, 8.7 + e)] for h, e in ((-9.98, 0.25), (-8.8, 0.0))])
        g.lid(k, "Accent", FLAT, ccw([(s * x, y_) for x, y_ in box(4.86, 7.26, 6.24, 8.84)]), -9.6, -9.3)
        g.bolt((s * (w - 0.55), 8.9, -7.9), Z, 0.16)
    # Panels under the edge that sticks out.
    for x in (-3.1, 0.0, 3.1):
        f = face((x, 8.25, -8.72), X, -V(Y), -V(Z))
        g.field(f, box(-1.25, -0.6, 1.25, 0.6, 0.2), 0, 0.2, "Secondary" if x else "Hardware", q=o)
        for u in (-0.9, 0.9):
            g.nut(f, u, 0, 0.2, 0.13)
    # A ribbon out of the gutter that hangs over the edge.
    path = [leaf.spot(s, 3.9 + math.sin(s * 0.5) * 0.35, 0.3) @ V((0, 0, 0)) for s in (2.2, 4.5, 7.0, 9.4, leaf.long - 0.05)]
    path += [path[-1] + V((0.1, 0.42, -0.5)), path[-1] + V((0.0, 0.5, -2.3))]
    k.loft("Secondary", FLAT, [[p + V((x, 0, 0)) + n * h for x, h in ((-0.45, 0), (0.45, 0), (0.45, 0.16), (-0.45, 0.16))] for p, n in ((p, V((0, 0, 1)) if i < 5 else V((0, 0.8 if i == 5 else 1, 0.6 if i == 5 else 0)).normalized()) for i, p in enumerate(path))])
    # The spine, with brass ribs.
    at = V((0, y - 0.75, -8.15))
    g.husk(k, "Primary", at - V((w, 0, 0)), at + V((w, 0, 0)), [(0, 1.0), (1, 1.0)], 12, True, True)
    for x in (-w + 0.15, -3.6, -1.2, 1.2, 3.6, w - 0.15):
        g.husk(k, "Accent", at + V((x - 0.22, 0, 0)), at + V((x + 0.22, 0, 0)), [(0, 0.95), (0.2, 1.16), (0.8, 1.16), (1, 0.95)], 12)
    # Light comes out of the gutter.
    with g.tint(lambda p: blend([HOT, BRIGHT, MAGENTA, DEEP], abs(p.x) / 5.8)):
        k.loft("Glow", FLAT, [[(x, y + 0.35 - h, z - 0.3), (x, y + 0.35 + h, z - 0.3), (x, y + 0.5, z - 0.2 + u)] for x, h, u in ((-5.7, 0.1, 0.3), (-2.8, 0.5, 0.9), (0, 0.6, 1.3), (2.8, 0.5, 0.9), (5.7, 0.1, 0.3))])


# ---------------------------------------------------------------- the mortar


HEX = [math.radians(60 * i + 30) for i in range(6)]  # flats to the neighbors


def hexed(g, q, ch, x, prof, end=False, start=False):
    """A six-sided tube around a barrel."""
    g.skin(q, ch, [[(x + math.cos(a) * r, y, math.sin(a) * r) for a in HEX] for y, r in prof], start, end)


def barrels(g):
    k, o = g.k, g.o
    flat = math.cos(math.radians(30))
    for x in BARRELS:
        # The mouth: a brass hexagon around a black bore.
        tube(k, "Void", [(-6.8, 0.05), (-6.8, 1.45), (-0.2, 1.45), (-0.25, 1.36), (-6.4, 1.36)], 6, move(x) @ Matrix.Rotation(math.radians(30), 4, "Y"))
        hexed(g, k, "Primary", x, [(-1.2, 1.6), (-1.05, 1.92), (-0.25, 1.92), (-0.06, 1.76), (-0.06, 1.45)])
        hexed(g, k, "Accent", x, [(-0.12, 1.56), (0.06, 1.53), (0.06, 1.36), (-0.4, 1.34)])
        hexed(g, k, "Accent", x, [(-1.08, 1.85), (-1.06, 1.98), (-0.9, 1.98), (-0.9, 1.85)])
        hexed(g, k, "Accent", x, [(-0.38, 1.85), (-0.38, 1.98), (-0.24, 1.98), (-0.22, 1.85)])
        for i in range(6):
            a = math.radians(60 * i)
            e, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
            f = face(V((x, -0.64, 0)) + e * 1.92 * flat, t, Y, e)
            if abs(e.x) < 0.9:
                g.lid(o, "Secondary", f, box(-0.6, -0.17, 0.6, 0.17, 0.06), -0.03, 0.07)
                for u in (-0.72, 0.72):
                    g.nut(f, u, 0, 0, 0.08)
            g.bolt(V((x, -0.02, 0)) + V((math.cos(HEX[i]), 0, math.sin(HEX[i]))) * 1.68, Y, 0.1)
        # Light between four black sleeves that open to the mouth.
        with g.tint(lambda at: blend([BRIGHT, MAGENTA, DEEP], (-at.y - 1.0) / 8.5)):
            hexed(g, k, "Glow", x, [(-9.0, 1.5), (-5.0, 1.5), (-0.95, 1.5)])
        for n, y in enumerate((-1.65, -3.55, -5.45, -7.35)):
            hexed(g, k, "Primary", x, [(y - 1.3, 1.45), (y - 1.3, 1.68), (y - 0.15, 1.93), (y, 1.8), (y, 1.45)])
            hexed(g, k, "Accent", x, [(y - 0.36, 1.8), (y - 0.36, 1.98), (y - 0.16, 1.99), (y - 0.16, 1.8)])
            for i in range(6):
                a = math.radians(60 * i)
                e, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
                if abs(e.x) > 0.9 and x * e.x <= 0:
                    continue
                f = face(V((x, y - 0.8, 0)) + e * 1.79 * flat, t, V((0, 1.0, 0)) + e * 0.19, (e - V((0, 0.19, 0))).normalized())
                g.lid(o, "Accent", f, box(-0.66, -0.36, 0.66, 0.36, 0.12), -0.03, 0.05)
                g.lid(o, "Hardware" if n % 2 else "Secondary", f, box(-0.58, -0.28, 0.58, 0.28, 0.1), 0.0, 0.1)
                if n == 1:
                    write(g, f, 240 + i, 0.4, 0.09, 0.1, BRIGHT, o)
                else:
                    for u in (-0.3, 0.3):
                        g.nut(f, u, 0, 0.1, 0.09)
            for i in range(6):
                g.bolt(V((x, y - 1.05, 0)) + V((math.cos(HEX[i]), 0, math.sin(HEX[i]))) * 1.7, (math.cos(HEX[i]), 0, math.sin(HEX[i])), 0.1)


def breech(g):
    """The press that holds the barrels, with raised bands like the back of a book, and hatches between them."""
    k, o = g.k, g.o
    shape = box(-4.85, -2.05, 4.85, 2.05, 0.6)
    k.loft("Hardware", FLAT, [[(x, y, z) for x, z in shape] for y in (-13.2, -9.0)])
    for y in (-9.25, -12.9):
        k.loft("Accent", FLAT, [[(x, y + d, z) for x, z in inset(shape, -0.16)] for d in (-0.2, 0.2)])
    for s in (-1, 1):
        f = round_(90 * s, 2.05, -11.1)
        for x in (-3.0, 0.0, 3.0):
            g.armor(f @ move(x), box(-1.25, -1.25, 1.25, 1.25, 0.3), 0.42, 0.1, ch="Primary" if x else "Secondary", back=False)
            if x:
                g.window(f @ move(x), box(-0.6, -0.75, 0.6, 0.75, 0.2), 0.42, spell)
                write(g, f @ move(x), 300 + int(x) + s, 0.8, 0.13, 0.62, HOT, o)
            else:
                g.vent(f, 1.5, 1.5, 3, 0.42)
            for u in (-0.95, 0.95):
                for v in (-0.95, 0.95):
                    g.nut(f, x + u, v, 0.42, 0.12)
        for x in (-1.5, 1.5):
            g.lid(k, "Accent", f, box(x - 0.13, -1.7, x + 0.13, 1.7), -0.05, 0.3)
    for x in BARRELS:
        hexed(g, k, "Primary", x, [(-13.1, 1.75), (-13.75, 1.6)][::-1], start=True)
        hexed(g, k, "Accent", x, [(-14.05, 0.75), (-13.6, 0.95)], start=True)
        for a in HEX:
            g.bolt((x + math.cos(a) * 1.25, -13.72, math.sin(a) * 1.25), (0, -1, 0), 0.13)


def shells(g):
    """The next rounds, two on each side of the barrels: black shells in a paper wrap with a spell on it, closed with a seal."""
    k, o = g.k, g.o
    for s in (-1, 1):
        for i, z in enumerate((-1.12, 1.12)):
            x, y0, y1, r = s * 6.6, -9.4 + 1.1 * i, -3.0 + 1.1 * i, 0.95
            P = lambda t: V((x, y0 + (y1 - y0) * t, z))
            g.husk(k, "Hardware", P(0), P(0.3), [(0, r * 0.45), (0.6, r * 0.4), (1, r * 0.8)], 6, start=True)
            g.husk(k, "Primary", P(0.24), P(0.84), [(0, r * 0.62), (0.2, r), (0.72, r), (1, r * 0.66)], 10, start=True)
            g.husk(k, "Accent", P(0.83), P(1), [(0, r * 0.72), (0.12, r * 0.72), (0.5, r * 0.5), (1, r * 0.1)], 8, start=True, end=True)
            g.husk(k, "Ivory", P(0.4), P(0.62), [(0, r * 1.06), (1, r * 1.06)], 10, True, True)
            for t in (0.385, 0.635):
                g.husk(k if t < 0.5 else o, "Accent", P(t - 0.012), P(t + 0.012), [(0, r * 1.09), (1, r * 1.09)], 10, True, True)
            for j in range(4):
                a = TAU * (j + 0.5) / 4
                e = V((math.cos(a), 0, math.sin(a)))
                q = face(P(0), e, Y, V((-e.z, 0, e.x)))
                g.prism(k, "Accent", q, [(r * 0.3, 0.1), (r * 0.98, -0.1), (r * 0.98, 0.75), (r * 0.3, 1.5)], -0.09, 0.09)
            # The seal, and the spell on the paper.
            m = P(0.51) + V((s * r * 1.04, 0, 0))
            f = face(m, V((0, s, 0)), Z, (s, 0, 0))
            g.husk(k, "Secondary", f @ V((0, 0, -0.1)), f @ V((0, 0, 0.16)), [(0, 0.46), (1, 0.4)], 8, end=True)
            write(g, f, 330 + i, 0.4, 0.09, 0.16, BRIGHT, o)
            for j in range(1, 5):
                for d in (-1, 1):
                    a = d * j * 0.55
                    e = V((s * math.cos(a), 0, math.sin(a)))
                    write(g, face(P(0.51) + e * r * 1.05, V((0, s, 0)), V((-s * math.sin(a), 0, math.cos(a))), e), 340 + j + d * 3 + i * 9, 0.4, 0.08, 0, MAGENTA, o)
        # Two brass clips carry them, on arms from the barrels.
        for y in (-7.3, -4.3):
            g.block(k, "Hardware", s * 5.0, s * 6.3, y - 0.3, y + 0.3, -0.5, 0.5)
            g.block(k, "Accent", s * 5.75, s * 7.0, y - 0.18, y + 0.18, -0.3, 0.3)
            g.bolt((s * 7.0, y, 0), (s, 0, 0), 0.22, "Hardware", o)


CORE = V((0, 0.2, -5.45))


def core(g):
    """The heart: the word that nobody may say, a crystal of light inside a brass ring of runes."""
    k, o = g.k, g.o
    f = Matrix.Translation(CORE) @ Matrix.Rotation(math.radians(-18), 4, "X") @ Matrix.Rotation(math.radians(8), 4, "Y")
    back = f.inverted()

    def tone(at):
        p = back @ V(at)
        edge = 0.5 + 0.5 * math.cos(math.atan2(p.y, p.x) * 3)
        return blend([HOT, BRIGHT, MAGENTA, DEEP], 0.75 * edge + 0.25 * abs(p.z) / 1.8)

    with g.tint(tone):
        g.skin(k, "Glow", [[f @ V((math.cos(TAU * i / 6) * r, math.sin(TAU * i / 6) * r, z)) for i in range(6)] for r, z in ((0.12, -1.8), (1.05, -0.55), (1.15, 0.4), (0.12, 1.8))], True, True)
    for i in range(3):
        a = TAU * (i + 0.25) / 3
        c = V((math.cos(a) * 1.5, math.sin(a) * 1.5, 0.75 if i % 2 else -0.6))
        with g.tint(lambda at: blend([HOT, MAGENTA], abs((back @ V(at)).z - c.z) / 0.7)):
            g.skin(k, "Glow", [[f @ (c + V((math.cos(TAU * j / 4) * r, math.sin(TAU * j / 4) * r, z))) for j in range(4)] for r, z in ((0.03, -0.7), (0.3, 0.0), (0.03, 0.7))], True, True)
    # Black splinters stand around it, each with a brass edge.
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        e, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        q = f @ face(e * 1.55 + V((0, 0, 0.35 if i % 2 else -0.35)), t, Z, e)
        shape = [(0, -1.1), (0.4, -0.4), (0.34, 0.4), (0, 1.1), (-0.34, 0.4), (-0.4, -0.4)]
        g.prism(k, "Accent", q, shape, -0.06, 0.1)
        g.prism(k, "Primary", q, smaller(shape, 0.8), -0.12, 0.2, 0.8)
    # An octagon of runes turns around all of it.
    n = 8
    ring_ = lambda r, z: [f @ V((math.cos(TAU * (i + 0.5) / n) * r, math.sin(TAU * (i + 0.5) / n) * r, z)) for i in range(n)]
    k.loft("Accent", FLAT, [ring_(2.35, -0.42), ring_(2.6, -0.42), ring_(2.6, 0.42), ring_(2.35, 0.42)], caps=False)
    for i in range(n):
        a = TAU * i / n
        e, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        q = f @ face(e * 2.6 * math.cos(math.pi / n), t, Z, e)
        g.lid(k, "Hardware", q, box(-0.78, -0.3, 0.78, 0.3), -0.05, 0.1)
        for x in (-0.4, 0.4):
            write(g, q @ move(x), 360 + i * 2 + int(x > 0), 0.42, 0.1, 0.1, BRIGHT, o)
    # Its light reaches up to the breech and down to the gutter.
    pole = f.to_3x3() @ V(Z)
    for a, b in ((CORE + pole * 1.5, lean(0, -13.8, 0)), (CORE - pole * 1.5, V((0, GUTTER[0] + 0.6, GUTTER[1])))):
        with g.tint(lambda at: blend([HOT, BRIGHT, MAGENTA], abs((at - a).length / (b - a).length - 0.5) * 1.8)):
            pipe(k, "Glow", [a, a.lerp(b, 0.5), b], lambda t: 0.5 - 0.8 * t * (1 - t), 5, 1)


def cheeks(g):
    """The cradle: a pointed arch on each side, as in an old library, with the bearing at its top."""
    k, o = g.k, g.o
    c = PIVOT.y
    outer = [(-4.1, -8.6), (-1.55, 0.3), (0, 0.9)]
    arch = [(0, -3.2), (-1.0, -4.5), (-1.75, -6.2), (-1.95, -8.6)]
    for s in (-1, 1):
        f, flat = flank(s, 6.95)
        for d in (-1, 1):
            leg = flat([(c + d * y, z) for y, z in [*outer, *arch]])
            g.prism(k, "Hardware", f @ move(0, 0, -0.75), inset(leg, 0.12), 0, 0.8)
            g.armor(f, leg, 0.45, 0.12, back=False)
            g.studs(f, leg, 0.45, 0.28, space=1.0)
            # A window with runes in the leg, and a red field over it.
            pts = lambda p: flat([(c + d * y, z) for y, z in p])
            g.window(f, pts([(-3.25, -7.9), (-2.4, -7.9), (-2.2, -5.7), (-2.62, -5.0)]), 0.45, spell)
            g.field(f, pts([(-2.45, -4.5), (-1.95, -4.9), (-1.0, -3.4), (-1.35, -2.75), (-1.85, -2.75)]), 0.45, 0.2)
            for z in (-7.2, -6.2):
                m = middle(pts([(-2.72, z), (-2.62, z), (-2.7, z + 0.05)]))
                write(g, f @ move(m.x, m.y), 400 + int(-z * 3) + d, 0.55, 0.11, 0.63, HOT, o)
            # Its narrow side, with two red panels.
            a, b = V((s * 6.6, c + d * -4.1, -8.6)), V((s * 6.6, c + d * -1.55, 0.3))
            way = (b - a).normalized()
            out = V((0, -d * abs(way.z), abs(way.y)))
            for t in (0.3, 0.68):
                q = face(a.lerp(b, t) - out * 0.13, way.cross(out), way, out)
                g.field(q, box(-0.22, -1.45, 0.22, 1.45), 0, 0.2)
                for u in (-1.0, 0, 1.0):
                    g.nut(q, 0, u, 0.2, 0.11)
            # The inner side: a brass ladder.
            fi, _ = flank(-s, -6.2)
            for z, y0, y1 in ((-7.6, 2.0, 3.6), (-6.2, 1.85, 3.1), (-4.8, 1.35, 2.7), (-3.4, 0.4, 2.3)):
                g.lid(k if z == -6.2 else o, "Copper", fi, ccw([(-s * (c + d * u), v) for u, v in ((y0, z), (y1, z), (y1 - 0.1, z + 0.4), (y0, z + 0.4))]), -0.05, 0.16)
            # The shoe.
            y = c + d * -3.15
            for ch, z0, z1, e0, e1 in (("Hardware", -10.0, -9.4, 0.12, 0.1), ("Primary", -9.45, -8.45, 0.0, -0.2), ("Accent", -9.2, -8.98, 0.05, 0.0)):
                k.loft(ch, FLAT, [[(s * u, v, h) for u, v in box(5.95 - e, y - 1.3 - e, 7.75 + e, y + 1.3 + e)] for e, h in ((e0, z0), (e1, z1))])
            for v in (-0.85, 0.85):
                g.bolt((s * 7.72, y + v, -8.8), (s, 0, 0.2), 0.16)
        # The keystone, and a brass sill between the legs.
        g.lid(k, "Accent", f, flat([(c - 0.55, -3.2), (c + 0.55, -3.2), (c + 0.3, -4.1), (c, -4.5), (c - 0.3, -4.1)]), 0.3, 0.72)
        # The bearing: a round black drum and a brass hexagon with a rune in it.
        P = lambda x: V((s * x, PIVOT.y, PIVOT.z))
        g.husk(k, "Hardware", P(4.5), P(6.3), [(0, 1.35), (1, 1.35)], 12)
        g.husk(k, "Accent", P(5.0), P(5.4), [(0, 1.62), (1, 1.62)], 12, True, True)
        g.husk(k, "Primary", P(6.1), P(7.7), [(0, 1.8), (0.88, 1.8), (1, 1.66)], 14, True, True)
        g.husk(k, "Accent", P(7.05), P(7.35), [(0, 1.72), (0.5, 1.94), (1, 1.72)], 14)
        q = frame(P(7.7), (0, s, 0), Z)
        hexa = lambda r: [(math.cos(TAU * i / 6) * r, math.sin(TAU * i / 6) * r) for i in range(6)]
        g.lid(k, "Accent", q, hexa(1.25), -0.05, 0.2)
        with g.tint(lambda at: blend([BRIGHT, MAGENTA, DEEP], (V(at) - P(7.9)).length * 0.75)):
            g.lid(k, "Glow", q, hexa(0.95), 0.1, 0.26)
        write(g, q, 77, 1.1, 0.2, 0.22, NIGHT, k, "Primary")
        for i in range(12):
            a = TAU * i / 12
            g.bolt(q @ V((math.cos(a) * 1.46, math.sin(a) * 1.46, 0)), (s, 0, 0), 0.11)
        # A toothed quadrant on the breech and its pinion, which tilt the barrels.
        f2 = frame((s * 5.5 - 0.2, PIVOT.y, PIVOT.z), Y, Z)
        k.loft("Copper", f2, [[(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((1.2, 0), (2.75, 0), (2.75, 0.4), (1.2, 0.4))] for a in (math.radians(t) for t in (205, 233, 261, 289, 317))])
        for i in range(12):
            a = math.radians(208 + i * 9.6)
            o.loft("Accent", f2 @ Matrix.Rotation(a, 4, "Z"), [[(r, y, z) for y, z in ((-w, 0.02), (w, 0.02), (w, 0.38), (-w, 0.38))] for r, w in ((2.65, 0.19), (3.0, 0.1))])


def foot(g):
    """An octagon of runes: eight black panels in brass frames, a clamp on each corner, and a deck."""
    k, o = g.k, g.o
    n, share = 8, 1 / math.cos(math.pi / 8)
    ring_ = lambda r, z: [V((math.cos(TAU * (i + 0.5) / n) * r * share, math.sin(TAU * (i + 0.5) / n) * r * share, z)) for i in range(n)]
    low, high = ring_(7.35, -9.85), ring_(7.1, -8.72)
    k.loft("Accent", FLAT, [low, high])
    g.skin(k, "Hardware", [ring_(7.15, -9.8), ring_(7.1, -9.9)], end=True)
    for i in range(n):
        j = (i + 1) % n
        a = TAU * (i + 1) / n
        out = V((math.cos(a), math.sin(a), 0))
        f, shape = tile(g, k, "Hardware", [low[i], low[j], high[j], high[i]], out, 0.1, 0.13)
        turn = f if (f.to_3x3() @ V(Y)).z > 0 else f @ Matrix.Rotation(math.pi, 4, "Z")
        for x in (-1.35, -0.45, 0.45, 1.35):
            write(g, turn @ move(x), 500 + i * 4 + int(x * 2), 0.62, 0.12, 0.1, BRIGHT if x > 0 else MAGENTA, k if abs(x) < 1 else o, tall=1.0)
        # The deck.
        inner = [V((0, 0, 0)) + p * 0.42 for p in (high[i], high[j])]
        q, plate = tile(g, k, "Primary" if i % 2 else "Secondary", [high[i], high[j], V((inner[1].x, inner[1].y, high[0].z)), V((inner[0].x, inner[0].y, high[0].z))], Z, 0.15, 0.13)
        rivets(g, q, plate, 0.15, 0.3, 0.13, "Accent")
        # The clamp on the corner.
        c = low[i]
        e = V((c.x, c.y, 0)).normalized()
        t = V((-e.y, e.x, 0))
        for ch, w, z0, z1, r0, r1 in (("Primary", 0.62, -10.0, -8.35, 7.0, 7.98), ("Accent", 0.7, -9.35, -9.05, 7.1, 8.04)):
            r1 = min(r1, 7.95 / max(abs(e.x), 0.001))
            k.loft(ch, FLAT, [[e * r + t * (v * (1 if h == 0 else 0.85)) + V((0, 0, z0 if h == 0 else z1)) for r, v in ((r0, -w), (r1 - 0.12 * h, -w), (r1 - 0.12 * h, w), (r0, w))] for h in (0, 1)])
        g.bolt(e * 7.9 + V((0, 0, -9.65)), e, 0.2, "Accent")


def build():
    g = Rig("ForbiddenMortar3", PAINTS, MESHES)
    g.b.shine.update(Ivory=(0.0, 0.85), Rock=(0.0, 0.9), Primary=(0.4, 0.45), Secondary=(0.2, 0.5))
    foot(g)
    under(g, "Secondary", "Primary", 8)
    near_half(g)
    fan(g)
    cover(g)
    cheeks(g)
    core(g)
    with g.placed(LEAN):
        barrels(g)
        breech(g)
        shells(g)
    return g.done((0, 0, -9.55))
