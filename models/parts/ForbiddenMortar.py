"""Rain of Ruin: a three-barrelled mortar whose black armor burst like a shell and never fell down. The shards hang around the barrels on red light, over a burning core.

References from the sheet: coast gun with trunnion cheeks (photo by Will Bostwick, CC BY), old gun on its cradle (photo by
aydogmus, CC BY) and garrison gun on its slide (photo by vxla, CC BY)."""

from contextlib import contextmanager

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.remake import linear
from mathutils import kdtree

GRADE = "Forbidden"
PAINTS = {
    "Primary": "#231b1e",  # black obsidian
    "Secondary": "#93131f",  # crimson enamel
    "Accent": "#d6b06a",  # gold
    "Hardware": "#121014",
    "Detail": "#8a8590",
    "Copper": "#94723e",  # old gold
    "Void": "#050304",
    "Glow": "#fff0dc",
}
GLOW = "#fff0dc"
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Copper"))],
    "Hardware": [("*", ("Hardware", "Void"))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 10450
V = Vector
S, C = math.sin(math.radians(28)), math.cos(math.radians(28))
# The space of the leaning barrels, with the mouths where they have always been: y = 0 at the mouth, z to the back of the mortar.
LEAN = Matrix(((1, 0, 0, 0), (0, S, -C, 5.6), (0, C, S, 8.55), (0, 0, 0, 1)))
BARRELS = (-3.5, 0.0, 3.5)
BORE = 1.2

# ---------------------------------------------------------------- the light: what color each of its points has

TINTS, TREE = [], [None]


def hex_(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (1, 3, 5))


def blend(colors, t):
    """A color on the way through these, 0 to 1."""
    t = min(max(t, 0.0), 0.9999) * (len(colors) - 1)
    a, b, u = colors[int(t)], colors[int(t) + 1], t - int(t)
    return tuple(i + (j - i) * u for i, j in zip(a, b))


def tinted(glow):
    paint = linear(glow)

    def shade(at, _normal):
        if TREE[0] is None:
            TREE[0] = kdtree.KDTree(len(TINTS))
            for i, (co, _) in enumerate(TINTS):
                TREE[0].insert(co, i)
            TREE[0].balance()
        color = TINTS[TREE[0].find(at)[1]][1]
        code = "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in color)
        return tuple(min(1, a / b) for a, b in zip(linear(code), paint))

    return shade


SHADES = {"Glow": tinted(GLOW)}

NIGHT, DEEP, RED, FIRE, HOT = (hex_(c) for c in ("#2a0406", "#6a0708", "#c4120a", "#ee4212", "#ffb676"))


def ember(at, size=0.6):
    """Clouds of fire, for a window."""
    n = 0.5 + 0.9 * noise.noise(V(at) * size) + 0.4 * noise.noise(V(at) * size * 2.6)
    return blend([DEEP, RED, RED, FIRE, HOT], n * 0.85)


# ---------------------------------------------------------------- what all three Forbidden mortars are drawn with


def ccw(points):
    points = [V((p[0], p[1])) for p in points]
    turn = sum(a.x * b.y - b.x * a.y for a, b in zip(points, points[1:] + points[:1]))
    return points if turn > 0 else points[::-1]


def middle(points):
    return sum((V((p[0], p[1])) for p in points), V((0, 0))) / len(points)


def smaller(points, share):
    m = middle(points)
    return [m + (V((p[0], p[1])) - m) * share for p in points]


def move(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def lean(x, y, z):
    return LEAN @ V((x, y, z))


def flank(s, x):
    """The outer side of the mortar at this x, for a side s, 1 or -1. `flat` turns (y, z) points into points on it."""
    return frame((s * x, 0, 0), (0, s, 0), (0, 0, 1)), lambda points: ccw([(s * y, z) for y, z in points])


def round_(deg, r, y=0.0, u=0.0, tilt=0.0, spin=0.0, swing=0.0):
    """A frame that lies on the round of the leaning barrels. 0 is the right side, 90 the back and -90 the front. v goes to the
    mouth. `tilt` opens its upper end to the outside, `spin` turns it on its face, and `swing` turns it about the barrels."""
    a = math.radians(deg)
    e = V((math.cos(a), 0, math.sin(a)))
    t = V((e.z, 0, -e.x))
    f = frame(e * r + t * u + V((0, y, 0)), t, Y)
    return f @ Matrix.Rotation(math.radians(swing), 4, "Y") @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(spin), 4, "Z")


class Rig:
    """`k` is all that is left far away, and `o` only shows close up."""

    def __init__(self, name, paints, meshes=MESHES):
        self.b = Remake(name, (16, 20, 20), paints, meshes)
        self.b.shine = dict(Primary=(0.6, 0.35), Secondary=(0.5, 0.35), Accent=(0.9, 0.28), Hardware=(0.5, 0.4), Detail=(0.85, 0.35))
        self.k, self.m = self.b.node("keep", soft=0), self.b.main
        self.m.bevel = 0
        self.o = self.b.node("trim", soft=0, ornament=True)
        self.light = []

    @contextmanager
    def placed(self, place):
        with self.k.placed(place), self.o.placed(place):
            yield

    @contextmanager
    def tint(self, color):
        """The light that is built inside gets this color, or what the function says for each of its points."""
        start = [(q, len(q.mesh["Glow"].verts)) for q in (self.k, self.m, self.o)]
        yield
        for q, n in start:
            verts = q.mesh["Glow"].verts
            verts.ensure_lookup_table()
            self.light.append((q, n, [color(v.co) if callable(color) else color for v in verts[n:]]))

    def done(self, at):
        """Ends the part. A mesh of only kept shapes and ornaments would keep torn ornaments in the far model. A small plain block of
        each color, hidden inside the foot, lets the far model drop them."""
        with self.tint(RED):
            for i, ch in enumerate(("Hardware", "Detail", "Accent", "Primary", "Secondary", "Glow")):
                self.m.loft(ch, FLAT, [[(at[0] + x + i * 0.75 - 1.9, at[1] + y, at[2] + z) for x, y in box(-0.3, -0.3, 0.3, 0.3)] for z in (-0.25, 0.25)])
        TINTS.clear()
        TREE[0] = None
        for q, n, colors in self.light:
            verts = q.mesh["Glow"].verts
            verts.ensure_lookup_table()
            TINTS.extend((verts[n + i].co.copy(), color) for i, color in enumerate(colors))
        return self.b

    # The simplest shapes

    def skin(self, q, ch, rows, start=False, end=False):
        """Rings of points joined to an open tube. Its ends stay open where another piece hides them."""
        bm = q.mesh[ch]
        made = [[bm.verts.new(p) for p in row] for row in rows]
        n = len(made[0])
        for low, top in zip(made, made[1:]):
            for i in range(n):
                bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
        if start:
            bm.faces.new(made[0][::-1])
        if end:
            bm.faces.new(made[-1])

    def husk(self, q, ch, a, b, prof, sides=12, start=False, end=False, turn=0.0):
        """Like `spun`, with open ends."""
        f, long = along(a, b), (V(b) - V(a)).length
        self.skin(q, ch, [[f @ V((math.cos(TAU * i / sides + turn) * r, math.sin(TAU * i / sides + turn) * r, t * long)) for i in range(sides)] for t, r in prof], start, end)

    def prism(self, q, ch, f, outline, z0, z1, share=1.0):
        """A plain plate from z0 to z1. `share` makes its upper face smaller."""
        q.loft(ch, f, [[(p[0], p[1], z0) for p in outline], [(p[0], p[1], z1) for p in (smaller(outline, share) if share != 1 else outline)]])

    def lid(self, q, ch, f, outline, z0, z1):
        """A plate that lies on something, so it has no back."""
        self.skin(q, ch, [[f @ V((p[0], p[1], z)) for p in outline] for z in (z0, z1)], end=True)

    def block(self, q, ch, x0, x1, y0, y1, z0, z1, c=0.0):
        x0, x1 = sorted((x0, x1))
        q.loft(ch, FLAT, [[(x, y, z) for x, y in box(x0, y0, x1, y1, c)] for z in (z0, z1)])

    def hoop(self, q, ch, y0, y1, r0, r1, sides=14, c=0.12, at=(0, 0, 0)):
        """A ring around the y axis with a hole in it and cut outer edges."""
        prof = [(y0, r0), (y0, r1 - c), (y0 + c, r1), (y1 - c, r1), (y1, r1 - c), (y1, r0)]
        if c <= 0:
            prof = [(y0, r0), (y0, r1), (y1, r1), (y1, r0)]
        a = V(at)
        rows = [[(a.x + math.cos(TAU * (i + 0.5) / sides) * r, a.y + y, a.z + math.sin(TAU * (i + 0.5) / sides) * r) for i in range(sides)] for y, r in prof]
        q.loft(ch, FLAT, [*rows, rows[0]], caps=False)

    def rod(self, q, ch, a, b, r, sides=6):
        spun(q, ch, a, b, [(0, r), (1, r)], sides)

    def drum(self, q, ch, a, b, r, sides=12, c=0.15):
        t = min(c / max((V(b) - V(a)).length, 0.01), 0.35)
        spun(q, ch, a, b, [(0, r - c), (t, r), (1 - t, r), (1, r - c)], sides)

    def bolt(self, at, way, r=0.18, ch="Accent", q=None):
        """A six-sided bolt, on a dark washer if it is big enough to see one."""
        at, way = V(at), V(way).normalized()
        self.husk(q or self.o, ch, at - way * 0.08, at + way * r, [(0, r), (1, r * 0.75)], 6, end=True)
        if r > 0.15:
            self.husk(q or self.o, "Hardware", at - way * 0.08, at + way * r * 0.3, [(0, r * 1.5), (1, r * 1.35)], 8, end=True)

    def nut(self, f, x, y, z, r=0.16, ch="Accent"):
        self.bolt(f @ V((x, y, z)), f.to_3x3() @ V(Z), r, ch)

    # Armor

    def armor(self, f, outline, t=0.45, lip=0.14, ch="Primary", rim="Accent", c=0.13, q=None, back=True):
        """A black plate with a thin gold belt around it, so its edge shines. Its back is at 0."""
        q, outline = q or self.k, ccw(outline)
        at = lambda d, z: [f @ V((p.x, p.y, z)) for p in inset(outline, d)]
        self.skin(q, rim, [at(-lip, t - 0.36), at(-lip, t - 0.17)], end=True)
        self.skin(q, ch, [at(0, 0), at(0, t - c), at(c, t)], start=back, end=True)

    def field(self, f, outline, z, t=0.24, ch="Secondary", rim="Accent", lip=0.1, q=None):
        """A second layer on a plate: a raised field with a thin gold edge."""
        q, outline = q or self.k, ccw(outline)
        at = lambda d, h: [f @ V((p.x, p.y, z + h)) for p in inset(outline, d)]
        self.skin(q, rim, [at(-lip, -0.06), at(-lip, t * 0.62)], end=True)
        self.skin(q, ch, [at(0, t * 0.4), at(0.07, t)], end=True)

    def window(self, f, outline, z, tone=ember, bars=0, q=None):
        """Light behind a gold frame."""
        q, outline = q or self.k, ccw(outline)
        with self.tint(tone):
            m = middle(outline)
            bm = q.mesh["Glow"]
            edge = [bm.verts.new(f @ V((p.x, p.y, z + 0.1))) for p in outline]
            top = bm.verts.new(f @ V((m.x, m.y, z + 0.16)))
            for i in range(len(edge)):
                j = (i + 1) % len(edge)
                bm.faces.new((edge[i], edge[j], top))
        a, b = inset(outline, -0.16), outline
        self.skin(q, "Accent", [[f @ V((p.x, p.y, h)) for p in s] for s, h in ((a, z - 0.05), (a, z + 0.26), (b, z + 0.12))])
        x0, x1, y0, y1 = min(p.x for p in outline), max(p.x for p in outline), min(p.y for p in outline), max(p.y for p in outline)
        for i in range(bars):
            y = y0 + (y1 - y0) * (i + 1) / (bars + 1)
            self.lid(q, "Hardware", f, box(x0 - 0.05, y - 0.09, x1 + 0.05, y + 0.09), z, z + 0.3)

    def vent(self, f, w, h, n, z=0.0, q=None, ch="Detail"):
        """A dark opening with thick slats."""
        q = q or self.k
        self.skin(q, "Hardware", [[f @ V((x, y, z + d)) for x, y in box(-w / 2, -h / 2, w / 2, h / 2)] for d in (-0.05, 0.16)], end=True)
        step = h / (n + 0.6)
        for i in range(n):
            y = -h / 2 + step * (i + 0.8)
            self.lid(q, ch, f, box(-w * 0.38, y - step * 0.27, w * 0.38, y + step * 0.27), z + 0.1, z + 0.32)

    def trace(self, f, pts, z, dots=(0, -1), w=0.09, ch="Accent", q=None):
        """A thin gold line inlaid on a plate, with a stud at its ends."""
        q = q or self.o
        pts = [V((p[0], p[1])) for p in pts]
        for a, b in zip(pts, pts[1:]):
            d = (b - a).normalized() * w / 2
            n = V((-d.y, d.x))
            self.lid(q, ch, f, [a - d - n, b + d - n, b + d + n, a - d + n], z - 0.04, z + 0.07)
        for i in dots:
            p = pts[i]
            self.husk(q, ch, f @ V((p.x, p.y, z - 0.03)), f @ V((p.x, p.y, z + 0.13)), [(0, w * 1.8), (1, w * 1.4)], 6, end=True)

    def studs(self, f, outline, z, d=0.3, r=0.13, ch="Accent", space=1.1):
        """Rivets along the edge of a plate."""
        path = inset(ccw(outline), d)
        for a, b in zip(path, path[1:] + path[:1]):
            n = int((b - a).length / space)
            for i in range(n):
                p = a.lerp(b, (i + 0.5) / n)
                self.husk(self.o, ch, f @ V((p.x, p.y, z - 0.05)), f @ V((p.x, p.y, z + r * 0.9)), [(0, r), (1, r * 0.6)], 6, end=True)

    # Machinery

    def hose(self, pts, r=0.3, ch="Hardware", every=2.2, collar="Accent", sides=5, smooth=2):
        """A braided hose with a collar on both ends and all along it."""
        path = pipe(self.k, ch, pts, r, sides, smooth)
        gone = every * 0.3
        for a, b in zip(path, path[1:]):
            gone += (b - a).length
            if gone >= every:
                gone = 0.0
                d = (b - a).normalized()
                self.rod(self.k, collar, a - d * 0.2, a + d * 0.2, r * 1.5, 6)
        for a, b in ((path[0], path[1]), (path[-1], path[-2])):
            d = (b - a).normalized()
            spun(self.k, "Copper", a - d * 0.25, a + d * 0.5, [(0, r * 1.8), (1, r * 1.6)], 6)
        fine = curve([V(p) for p in pts], 6)
        long = sum((b - a).length for a, b in zip(fine, fine[1:]))
        n = int(long / 0.36)
        for i in range(n):
            x = (i + 0.5) / n * (len(fine) - 1)
            a, b = fine[int(x)], fine[min(int(x) + 1, len(fine) - 1)]
            if (b - a).length > 0.01:
                at, d = a.lerp(b, x - int(x)), (b - a).normalized()
                self.husk(self.o, "Detail" if i % 3 == 0 else ch, at - d * 0.08, at + d * 0.08, [(0, r * 0.95), (0.3, r * 1.2), (0.7, r * 1.2), (1, r * 0.95)], 8)

    def ram(self, a, b, r=0.45, share=0.55):
        """A ram: dark barrel, gold gland, bright rod, and a knuckle at both ends."""
        k, o, a, b = self.k, self.o, V(a), V(b)
        d = (b - a).normalized()
        mid = a.lerp(b, share)
        self.rod(k, "Hardware", a, mid, r, 8)
        self.rod(k, "Accent", mid - d * 0.4, mid + d * 0.15, r * 1.3, 6)
        self.rod(k, "Detail", mid, b, r * 0.62, 6)
        for e in (a, b):
            self.rod(k, "Copper", e - V((r * 1.25, 0, 0)), e + V((r * 1.25, 0, 0)), r * 1.25, 8)
            for s in (-1, 1):
                self.bolt(e + V((s * r * 1.25, 0, 0)), (s, 0, 0), r * 0.42, "Detail")
        for t in (0.3, 0.45, 0.6, 0.75):
            at = a.lerp(mid, t)
            self.husk(o, "Detail", at - d * 0.09, at + d * 0.09, [(0, r * 0.98), (0.3, r * 1.16), (0.7, r * 1.16), (1, r * 0.98)], 14)

    def shell(self, a, b, r, tone, body="Secondary", fins="Accent", sides=12):
        """A finned mortar shell with its nose at b: tail, four fins, body, a burning band and a gold nose."""
        k, o, a, b = self.k, self.o, V(a), V(b)
        self.husk(k, "Hardware", a, a.lerp(b, 0.36), [(0, r * 0.42), (0.7, r * 0.42), (1, r * 0.75)], 6, start=True)
        self.husk(k, body, a.lerp(b, 0.28), a.lerp(b, 0.62), [(0, r * 0.5), (0.35, r * 0.95), (0.5, r), (1, r)], sides, start=True)
        with self.tint(tone):
            self.husk(k, "Glow", a.lerp(b, 0.61), a.lerp(b, 0.69), [(0, r * 0.97), (1, r * 0.97)], sides)
        self.husk(k, body, a.lerp(b, 0.68), a.lerp(b, 0.9), [(0, r), (0.4, r * 0.92), (1, r * 0.5)], sides)
        self.husk(k, "Accent", a.lerp(b, 0.89), b, [(0, r * 0.57), (0.45, r * 0.44), (1, r * 0.12)], 8, end=True)
        self.husk(k, "Accent", a.lerp(b, 0.42), a.lerp(b, 0.49), [(0, r * 1.08), (1, r * 1.08)], sides, True, True)
        f, long = along(a, b), (b - a).length
        for i in range(4):
            q = f @ Matrix.Rotation(TAU * (i + 0.5) / 4, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
            self.prism(k, fins, q, [(r * 0.3, 0.03 * long), (r * 0.92, 0.0), (r * 0.92, 0.12 * long), (r * 0.3, 0.24 * long)], -0.1, 0.1)
        for i in range(6):
            u = V((math.cos(TAU * i / 6), math.sin(TAU * i / 6), 0))
            pipe(o, "Accent", [f @ (u * r * w + V((0, 0, long * t))) for t, w in ((0.7, 1.0), (0.77, 0.94), (0.83, 0.77), (0.89, 0.54))], 0.06, 4, 1)
            self.bolt(f @ (u * r * 1.09 + V((0, 0, long * 0.455))), f.to_3x3() @ u, 0.11, "Hardware")
        for t in (0.52, 0.56):
            self.husk(o, "Copper", a.lerp(b, t), a.lerp(b, t + 0.018), [(0, r * 0.98), (0.5, r * 1.05), (1, r * 0.98)], 18)

    def gear(self, q, ch, f, r, teeth, z0, z1, high=0.3):
        """A gold wheel with square teeth on a plane."""
        points = []
        for i in range(teeth):
            for t, d in ((0.05, 0), (0.25, high), (0.55, high), (0.75, 0)):
                a = TAU * (i + t) / teeth
                points.append((math.cos(a) * (r + d), math.sin(a) * (r + d)))
        self.skin(q, ch, [[f @ V((x, y, z)) for x, y in points] for z in (z0, z1)], end=True)

    def trunnion(self, s, y, z, r=2.15, x0=4.5):
        """The bearing the barrels tilt on: a black drum, a gold wheel and a bolted cap that ends at the edge of the block."""
        k, o = self.k, self.o
        P = lambda x: V((s * x, y, z))
        f = frame(P(0), (0, s, 0), Z)
        self.husk(k, "Hardware", P(x0), P(5.6), [(0, r * 0.82), (1, r * 0.82)], 10)
        self.husk(k, "Accent", P(x0 + 0.25), P(x0 + 0.65), [(0, r * 0.95), (1, r * 0.95)], 12)
        self.husk(k, "Primary", P(5.5), P(7.3), [(0, r), (0.88, r), (1, r * 0.92)], 14, start=True, end=True)
        self.gear(k, "Accent", f, r * 0.7, 8, 7.22, 7.52, r * 0.14)
        self.husk(k, "Hardware", P(7.4), P(7.68), [(0, r * 0.58), (1, r * 0.55)], 12, end=True)
        self.husk(k, "Accent", P(7.6), P(7.95), [(0, r * 0.34), (0.6, r * 0.34), (1, r * 0.24)], 6, end=True)
        for i in range(10):
            a = TAU * i / 10
            e = V((0, math.cos(a), math.sin(a)))
            self.bolt(P(7.68) + e * r * 0.46, (s, 0, 0), 0.12, "Detail")
            self.bolt(P(7.3) + e * r * 0.88, (s, 0, 0), 0.15, "Accent")
        for i in range(16):
            a = TAU * (i + 0.5) / 16
            e, t = V((0, math.cos(a), math.sin(a))), V((0, -math.sin(a), math.cos(a)))
            o.slab("Copper", face(P(6.4) + e * (r - 0.03), X, t, e), box(-0.55, -0.16, 0.55, 0.16, 0.06), 0.16, 0.04)

    def mouth(self, x, sides=12, lip=1.72, long=1.5, ch="Primary", rim="Accent"):
        """A mouth ring around a deep black bore, in the space of the barrels."""
        k, o = self.k, self.o
        tube(k, "Void", [(-6.8, 0.05), (-6.8, BORE + 0.1), (-0.3, BORE + 0.1), (-0.3, BORE), (-6.4, BORE)], sides, move(x))
        g_ = [(-long, BORE + 0.1), (-long + 0.24, lip), (-0.34, lip), (-0.14, lip - 0.2), (-0.14, BORE + 0.05)]
        self.skin(k, ch, [[(x + math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in g_])
        g_ = [(-0.2, lip - 0.12), (0, lip - 0.2), (0, BORE), (-0.32, BORE)]
        self.skin(k, rim, [[(x + math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in g_])
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            e = V((math.cos(a), 0, math.sin(a)))
            self.bolt(V((x, -0.01, 0)) + e * (BORE + lip) * 0.485, Y, 0.1, "Hardware")
        for i in range(16):
            a = TAU * (i + 0.5) / 16
            e, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
            if abs(e.x) < 0.8 or (x and e.x * x > 0):
                self.lid(o, rim, face(V((x, -long / 2 - 0.05, 0)) + e * (lip - 0.03), t, Y, e), box(-0.14, -0.4, 0.14, 0.4), 0, 0.12)


# ---------------------------------------------------------------- Rain of Ruin


WHITE, YELLOW = hex_("#fff2c8"), hex_("#ffcf5e")


def fluted(at, d, r, turn=0.0):
    """Eight points across a beam of light: its four edges, and the hollows between them."""
    u = d.orthogonal().normalized()
    w = d.cross(u)
    return [at + (u * math.cos(TAU * i / 8 + turn) + w * math.sin(TAU * i / 8 + turn)) * (r if i % 2 == 0 else r * 0.62) for i in range(8)]


def beam(g, a, b, r=0.4, ends=(1, 1)):
    """A thick beam of light from a to b that holds something: white-hot inside and red along its edges, from each side you look. It
    is thinner in its middle, and starts and ends in a gold socket."""
    k, a, b = g.k, V(a), V(b)
    d, long = (b - a).normalized(), (b - a).length
    deep = min(0.4, long * 0.24)
    colors = iter([RED, YELLOW] * 4 + [FIRE, WHITE] * 4 + [RED, YELLOW] * 4)
    with g.tint(lambda _: next(colors)):
        g.skin(k, "Glow", [fluted(a.lerp(b, t), d, r * s) for t, s in ((0.02, 1.2), (0.5, 0.85), (0.98, 1.2))])
    for at, way, on in ((a, d, ends[0]), (b, -d, ends[1])):
        if on:
            g.husk(k, "Accent", at - way * 0.3, at + way * deep, [(0, r * 1.9), (1, r * 1.55)], 5, end=True)


def hot_edge(at):
    return blend([RED, FIRE, HOT], 0.4 + 0.9 * noise.noise(V(at) * 0.9))


def cells(outline, seeds):
    """Breaks a convex outline into one piece for each seed: what lies closer to it than to the others."""
    made = []
    for i, p in enumerate(seeds):
        piece = [tuple(q) for q in outline]
        for j, q in enumerate(seeds):
            if i != j and piece:
                a, b = p[0] - q[0], p[1] - q[1]
                piece = clip(piece, a, b, -(p[0] ** 2 + p[1] ** 2 - q[0] ** 2 - q[1] ** 2) / 2)
        made.append(ccw(piece))
    return made


def on_edge(p, outline):
    """Whether a point lies on the edge of the whole armor, where it didn't break."""
    for a, b in zip(outline, outline[1:] + outline[:1]):
        d = V(b) - V(a)
        t = (p - V(a)).dot(d) / d.length_squared
        if -0.001 < t < 1.001 and (V(a) + d * t - p).length < 0.01:
            return True
    return False


def broken(piece, outline):
    """The outline of a piece with deep teeth in each edge that broke, and the points of its notches. Two neighbors get the same line,
    so a player sees that they once were one shell."""
    out, notches = [], []
    for a, b in zip(piece, piece[1:] + piece[:1]):
        out.append(a)
        d = b - a
        if d.length < 1.2 or on_edge((a + b) / 2, outline):
            continue
        ahead = d.x + d.y * 0.01 > 0
        p, q = (a, b) if ahead else (b, a)
        n = V((-d.y, d.x)).normalized() * (1 if ahead else -1)
        high = min(0.62, d.length * 0.27)
        teeth = ((0.3, 1.0), (0.55, -0.9)) if d.length < 2.3 else ((0.2, 0.8), (0.42, -1.0), (0.62, 0.9), (0.8, -0.5))
        line = [p.lerp(q, t) + n * high * h for t, h in teeth]
        inward = [h > 0 for _, h in teeth]
        if not ahead:
            line, inward = line[::-1], [not i for i in inward[::-1]]
        out += line
        notches += [(m, V((-d.y, d.x)).normalized()) for m, i in zip(line, inward) if i]
    return out, notches


def grown(points, by):
    """An outline with each of its edges moved outward by its own number."""
    out, n = [], len(points)
    for i in range(n):
        p, q, r = points[i - 1], points[i], points[(i + 1) % n]
        a, b = (q - p).normalized(), (r - q).normalized()
        a, b = V((a.y, -a.x)), V((b.y, -b.x))
        u, v, det = by[i - 1], by[i], a.x * b.y - a.y * b.x
        out.append(q + ((a * u + b * v) / 2 if abs(det) < 0.25 else V(((u * b.y - v * a.y) / det, (v * a.x - u * b.x) / det))))
    return out


def neat(points, least=0.5):
    """The same outline without its shortest edges."""
    out = []
    for p in points:
        if not out or (p - out[-1]).length > least:
            out.append(p)
    return out[:-1] if len(out) > 3 and (out[0] - out[-1]).length <= least else out


def facade(g, place, outline, seeds, gone, centre, spread, lift, peel, kinds, clamp, seed=0):
    """A wall of armor that burst from the inside. It is one plate that broke. The pieces fly apart from `centre`, their
    inner edges bent outward, and red light burns in the breaks. `gone` pieces are missing. `kinds` says what is on each of
    the others: a field of enamel (e), a window with fire in it (f) or a hatch (h)."""
    k, o = g.k, g.o
    outline, centre = ccw(outline), V(centre)
    parts = cells(outline, seeds)
    for i, piece in enumerate(parts):
        if i in gone:
            continue
        c = middle(piece)
        way = (c - centre).normalized()
        axis = V((-way.y, way.x, 0))
        wild = random.Random(seed + i)
        far = spread * wild.uniform(0.8, 1.3)
        turn = Matrix.Rotation(math.radians(peel * wild.uniform(0.7, 1.35)), 4, axis) @ Matrix.Rotation(math.radians(wild.uniform(-4, 4)), 4, "Z")
        f = place @ move(c.x + way.x * far, c.y + way.y * far, lift(c) + wild.uniform(-0.25, 0.45)) @ turn @ move(-c.x, -c.y)
        rough, notches = broken(piece, outline)
        # The inside: a dark lining with two ribs and the lug that the light holds.
        inner = smaller(piece, 0.62)
        g.skin(k, "Hardware", [[f @ V((p.x, p.y, z)) for p in inner] for z in (-0.7, -1.0)], end=True)
        u = V((-way.y, way.x))
        for d in (-0.75, 0.75):
            q = c + way * d
            g.lid(o, "Copper", f, [q + u * x + way * y for x, y in ((-0.95, -0.15), (0.95, -0.15), (0.95, 0.15), (-0.95, 0.15))], -0.9, -1.2)
        # The break itself still burns.
        whole = [on_edge((a + b) / 2, outline) for a, b in zip(rough, rough[1:] + rough[:1])]
        with g.tint(lambda at: blend([HOT, FIRE, RED, DEEP], 0.42 - 0.62 * at_z(f, at))):
            rims = ((-0.08, -0.05, 0.3), (-0.06, 0.15, 0.18), (-0.16, -0.16, -0.75))  # how far out along a whole and a broken edge, and how high
            g.skin(k, "Glow", [[f @ V((p.x, p.y, z)) for p in grown(rough, [a if w else b for w in whole])] for a, b, z in rims], end=True)
        # The black armor, with gold along the edges that didn't break.
        g.skin(k, "Primary", [[f @ V((p.x, p.y, z)) for p in inset(rough, d)] for d, z in ((0, 0.2), (0.14, 0.46))], end=True)
        for a, b in zip(piece, piece[1:] + piece[:1]):
            if on_edge((a + b) / 2, outline):
                d = (b - a).normalized()
                n = V((-d.y, d.x))
                g.lid(k, "Accent", f, ccw([a - n * 0.14, b - n * 0.14, b + n * 0.14, a + n * 0.14]), 0.24, 0.6)
                for t in range(int((b - a).length / 1.3)):
                    p = a.lerp(b, (t + 0.5) / int((b - a).length / 1.3)) + n * 0.55
                    g.nut(f, p.x, p.y, 0.46, 0.13)
        # Cracks run on from the notches.
        with g.tint(RED):
            for m, n in notches:
                d = V((-n.y, n.x))
                q = [m + n * 0.1, m + n * 0.35 + d * 0.2, m + n * 0.6 - d * 0.05, m + n * 0.95 + d * 0.15]
                for v, w in zip(q, q[1:]):
                    e = (w - v).normalized() * 0.05
                    h = V((-e.y, e.x))
                    g.prism(o, "Glow", f, [v - e - h, w + e - h, w + e + h, v - e + h], 0.42, 0.53)
        # The raised field, and gold lines that run from its corners to the edge.
        field = neat(smaller(piece, 0.56))
        kind = kinds[i]
        if kind == "f":
            g.window(f, field, 0.46, bars=2)
        else:
            g.field(f, field, 0.46, 0.26, "Secondary" if kind == "e" else "Hardware")
            q = f @ move(c.x, c.y)
            if kind == "h":
                g.vent(q, 1.3, 1.2, 3, 0.7)
            else:
                for x in (-0.32, 0.32):
                    g.lid(k, "Accent", q, [(x - 0.4, -0.55), (x - 0.12, -0.55), (x + 0.4, 0.55), (x + 0.12, 0.55)], 0.66, 0.86)
            for p in inset(field, 0.24):
                g.nut(f, p.x, p.y, 0.72, 0.1)
        for n, p in enumerate(field):
            d = p - c
            u = V((-d.y, d.x)).normalized() * (0.3 if n % 2 else -0.3)
            g.trace(f, [p + d * 0.12, p + d * 0.3, p + d * 0.3 + u, p + d * 0.52 + u], 0.46, (3,), 0.08)
        # Light holds it: a beam from the clamps around the barrels to the lug on its inside.
        end = f @ V((c.x, c.y, -0.95))
        beam(g, clamp(end), end)


def at_z(f, at):
    return (f.inverted() @ V(at)).z


def armor(g):
    near = lambda p: min(BARRELS, key=lambda x: abs(x - p.x))

    def clamp(end):
        x = near(end)
        side = V((end.x - x, 0, end.z)).normalized()
        return V((x, max(min(end.y, -3.4), -8.4), 0)) + side * 1.35

    front = [(-5.2, -4.2), (-3.8, -2.8), (3.8, -2.8), (5.2, -4.2), (5.2, -7.3), (4.3, -8.4), (-4.3, -8.4), (-5.2, -7.3)]
    seeds = [(0.1, -8.4), (-3.0, -4.0), (1.7, -3.7), (4.4, -6.9), (-4.4, -7.3)]
    # The lowest piece is gone and its neighbors flew apart, so the core shows under them.
    facade(g, round_(-90, 2.55), front, seeds, (0,), (0.0, -6.8), 0.8, lambda c: 1.75 + 0.05 * (c.y + 12), 15, "-hefe", clamp, 1)
    back = [(-5.2, -4.4), (-3.8, -3.1), (3.8, -3.1), (5.2, -4.4), (5.2, -6.6), (4.2, -7.9), (-4.2, -7.9), (-5.2, -6.6)]
    seeds = [(-3.9, -5.0), (-1.0, -4.0), (0.9, -7.0), (3.4, -4.8)]
    facade(g, round_(90, 2.4), back, seeds, (), (0.1, -6.0), 0.55, lambda c: 2.1, 14, "fehf", clamp, 20)
    side = [(-1.7, -4.4), (-0.9, -3.5), (0.9, -3.5), (1.7, -4.4), (1.7, -7.1), (1.0, -7.9), (-1.0, -7.9), (-1.7, -7.1)]
    for deg, m in ((0, 1), (180, -1)):
        facade(g, round_(deg, 5.4), side, [(m * -0.4, -4.4), (m * 0.5, -6.9)], (), (0.0, -5.7), 0.4, lambda c: 1.15, 9, "he", clamp, 30 + deg)


def barrels(g):
    k, o = g.k, g.o
    for x in BARRELS:
        g.mouth(x)
        g.husk(k, "Hardware", (x, -9.1, 0), (x, -1.4, 0), [(0, 1.36), (1, 1.36)], 12)
        with g.tint(lambda at: blend([FIRE, RED], abs(at.y + 2.0) * 2)):
            g.husk(k, "Glow", (x, -2.3, 0), (x, -1.45, 0), [(0, 1.48), (1, 1.48)], 12)
        for i in range(12):
            e, t = V((math.cos(TAU * i / 12), 0, math.sin(TAU * i / 12))), V((-math.sin(TAU * i / 12), 0, math.cos(TAU * i / 12)))
            g.prism(o, "Hardware", face(V((x, -1.9, 0)) + e * 1.42, t, Y, e), box(-0.07, -0.42, 0.07, 0.42), 0, 0.16)
        g.husk(k, "Primary", (x, -4.4, 0), (x, -3.0, 0), [(0, 1.64), (0.9, 1.64), (1, 1.3)], 12)
        for y, w, ch in ((-2.45, 0.2, "Accent"), (-7.4, 0.5, "Primary")):
            g.husk(k if y > -7 else o, ch, (x, y - w, 0), (x, y + w, 0), [(0, 1.3), (0.12, 1.66), (0.88, 1.66), (1, 1.3)], 12)
        for y in (-2.9, -8.0):
            g.hoop(o, "Accent", y - 0.09, y + 0.09, 1.3, 1.71, 18, 0, (x, 0, 0))
        for i in range(10):
            a = TAU * (i + 0.5) / 10
            e, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
            for y in (-3.5, -7.4):
                g.prism(o, "Hardware", face(V((x, y, 0)) + e * 1.6, t, Y, e), box(-0.22, -0.32, 0.22, 0.32, 0.08), 0, 0.12)
    # Where the armor burst, the barrels glow through their ribs.
    for x in BARRELS:
        with g.tint(lambda at: blend([HOT, FIRE, RED], (at.y + 6.9) / 1.4 + abs(at.x) * 0.06)):
            g.husk(k, "Glow", (x, -6.9, 0), (x, -5.5, 0), [(0, 1.5), (1, 1.5)], 10)
        for i in range(6):
            a = TAU * (i + 0.5) / 6
            e, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
            g.lid(o if x else k, "Hardware", face(V((x, -6.2, 0)) + e * 1.3, t, Y, e), box(-0.2, -0.72, 0.2, 0.72), 0, 0.36)
    # Two clamps hold the three barrels together, each with gold edges.
    for y, t in ((-4.9, 0.45), (-8.5, 0.45)):
        place = frame((0, y, 0), X, -V(Z))  # looks to the mouth
        shape = [(-5.3, -0.9), (-4.4, -1.85), (4.4, -1.85), (5.3, -0.9), (5.3, 0.9), (4.4, 1.85), (-4.4, 1.85), (-5.3, 0.9)]
        g.prism(k, "Accent", place, inset(ccw(shape), -0.1), -t * 0.5, t * 0.5)
        g.prism(k, "Primary", place, ccw(shape), -t, t, 0.97)
        for x in (-1.75, 1.75):
            for s in (-1, 1):
                g.bolt((x, y + t, s * 1.2), Y, 0.22, "Accent")
        for x in (-4.2, -2.4, 0, 2.4, 4.2):
            for s in (-1, 1):
                g.bolt((x, y, s * 1.93), (0, 0, s), 0.2, "Detail")


def housing(g):
    """The breech block behind the barrels, with a hatch for each of them on both faces."""
    k, o = g.k, g.o
    shape = box(-4.6, -2.2, 4.6, 2.2, 0.75)
    k.loft("Hardware", FLAT, [[(x, y, z) for x, z in shape] for y in (-11.9, -9.0)])
    for y in (-9.3, -11.6):
        k.loft("Accent", FLAT, [[(x, y + d, z) for x, z in inset(shape, -0.14)] for d in (-0.18, 0.18)])
    for s in (-1, 1):
        f = round_(90 * s, 2.2, -10.45)
        for x in BARRELS:
            g.armor(f @ move(x), box(-1.0 if x else -1.35, -0.9, 1.0 if x else 1.35, 0.9, 0.3 if s < 0 else 0), 0.4, 0.1, back=False)
            g.vent(f @ move(x), 1.2, 1.0, 3, 0.4, q=o)
            for u in (-1, 1):
                for v in (-1, 1):
                    g.nut(f, x + u * 0.8, v * 0.68, 0.4, 0.12)
    for x in (-3.3, 3.3):
        g.husk(k, "Primary", (x, -11.8, 0), (x, -12.7, 0), [(0, 1.5), (0.8, 1.5), (1, 1.3)], 10, end=True)
        g.husk(k, "Accent", (x, -12.65, 0), (x, -13.0, 0), [(0, 0.85), (1, 0.7)], 6, end=True)
        for i in range(8):
            a = TAU * i / 8
            g.bolt((x + math.cos(a) * 1.12, -12.7, math.sin(a) * 1.12), (0, -1, 0), 0.13, "Accent")
    g.husk(k, "Accent", (0, -11.8, 0), (0, -12.5, 0), [(0, 1.75), (0.6, 1.75), (1, 1.4)], 10, end=True)


CORE = V((0, 1.45, -5.75))


def core(g):
    """The heart: a white-hot ball in a black shell that cracked open to the front and to both sides, inside a broken ring that stands
    on the foot. It feeds the barrels from below."""
    k, o = g.k, g.o
    faces = [V(n).normalized() for a in (-1, 1) for b in (-1.618, 1.618) for n in ((0, b, a), (a, 0, b), (b, a, 0))]
    open_ = [n for n in faces if n.y > 0.4 and n.z > -0.1]

    def tone(at):
        n = (V(at) - CORE).normalized()
        return blend([WHITE, YELLOW, FIRE, RED], (1 - max(n.dot(m) for m in open_)) * 2.6 + 0.4 * noise.noise(V(at) * 1.4))

    with g.tint(tone):
        rows = [[CORE + V((math.cos(TAU * j / 11) * math.sin(a), math.sin(TAU * j / 11) * math.sin(a), math.cos(a))) * 1.72 for j in range(11)] for a in (math.pi * i / 7 for i in range(6, 0, -1))]
        g.skin(k, "Glow", rows, True, True)
    dice = random.Random(4)
    for n in faces:
        if n in open_:
            continue
        # A five-sided shard of the shell, with a burning break around it.
        f = face(CORE + n * 1.8, n.orthogonal().normalized(), n.cross(n.orthogonal()).normalized(), n)
        near = max((m for m in faces if m is not n), key=lambda m: m.dot(n))
        side = f.to_3x3().inverted() @ near
        a0 = math.atan2(side.y, side.x) + math.pi / 5
        shape = [V((math.cos(a0 + TAU * i / 5), math.sin(a0 + TAU * i / 5))) * dice.uniform(1.12, 1.3) for i in range(5)]
        shape = [p for a, b in zip(shape, shape[1:] + shape[:1]) for p in (a, a.lerp(b, dice.uniform(0.35, 0.65)) * dice.uniform(0.86, 1.04))]
        with g.tint(lambda at: blend([RED, FIRE], 0.5 + noise.noise(V(at)))):
            g.skin(k, "Glow", [[f @ V((p.x, p.y, z)) for p in smaller(shape, d)] for d, z in ((0.9, -0.3), (1.0, 0.0))])
        g.skin(k, "Primary", [[f @ V((p.x, p.y, z)) for p in smaller(shape, d)] for d, z in ((0.97, -0.03), (0.76, 0.38))], end=True)
        g.trace(f, [shape[0] * 0.6, shape[0] * 0.2, shape[5] * 0.25, shape[5] * 0.6], 0.37, (0, 3), 0.1)
        for i in (2, 7):
            g.nut(f, shape[i].x * 0.5, shape[i].y * 0.5, 0.38, 0.12)
    # The broken ring: black with gold edges, red light where it tore. Three struts on the foot carry it, and a beam goes up into the
    # barrels.
    slope = math.radians(17)
    f = Matrix.Translation(CORE) @ frame((0, 0, 0), X, (0, math.cos(slope), -math.sin(slope)))
    for a0, a1, out in ((20, 68, 0.0), (82, 160, 0.0), (200, 262, 0.0), (278, 340, 0.0)):
        mid = math.radians((a0 + a1) / 2)
        q = f @ move(math.cos(mid) * out, math.sin(mid) * out)
        n = round((a1 - a0) / 27)
        a0, a1 = math.radians(a0), math.radians(a1)
        for ch, r0, r1, h, less in (("Accent", 2.6, 3.3, 0.2, 0.0), ("Primary", 2.73, 3.17, 0.36, 0.05), ("Glow", 2.75, 3.15, 0.16, -0.08)):
            ends = [(a0 + less, a0 + 0.02), (a1 - 0.02, a1 - less)] if ch == "Glow" else [(a0 + less, a1 - less)]
            with g.tint(FIRE):
                for u, v in ends:
                    m = 1 if ch == "Glow" else n
                    k.loft(ch, FLAT, [[q @ V((math.cos(b) * r, math.sin(b) * r, z)) for r, z in ((r0, -h), (r1, -h), (r1, h), (r0, h))] for b in (u + (v - u) * i / m for i in range(m + 1))])
        for i in range(n):
            b = a0 + (a1 - a0) * (i + 0.5) / n
            for z in (-1, 1):
                g.bolt(q @ V((math.cos(b) * 2.95, math.sin(b) * 2.95, z * 0.35)), f.to_3x3() @ V((0, 0, z)), 0.12)
    for a in (44, 136, 270):
        at = f @ V((math.cos(math.radians(a)) * 2.95, math.sin(math.radians(a)) * 2.95, 0))
        low = V((at.x * 0.86, CORE.y + (at.y - CORE.y) * 0.86, -8.7))
        g.rod(k, "Hardware", low, at, 0.34, 5)
        g.rod(k, "Accent", at.lerp(low, 0.02), at.lerp(low, 0.38), 0.52, 5)
    beam(g, CORE + V((0, -0.5, 1.4)), LEAN @ yv(-12.4), 0.7, (0, 1))


def shells(g):
    """The next three rounds behind the breech, one for each barrel, in a rack with gold clasps."""
    k = g.k
    z = 4.45
    for x in BARRELS:
        drop = 0.7 if x == 0 else 0.0
        g.shell((x, -15.4 - drop, z), (x, -8.4 - drop, z), 1.3, lambda at: blend([FIRE, RED], abs(at.x) * 0.2 + 0.1), sides=10)
        for y in (-10.15, -12.0):
            g.block(k, "Hardware", x - 0.45, x + 0.45, y - 0.28, y + 0.28, 2.0, 3.7)
            g.bolt((x - 0.45, y, 2.95), (-1, 0, 0), 0.2, "Accent")
            g.bolt((x + 0.45, y, 2.95), (1, 0, 0), 0.2, "Accent")


BACK = 0.4  # the rear legs are the front ones, turned around: y becomes this minus y


def cradle(g):
    """Two arches carry the bearings. Each leg broke at the knee, and clamps hold it together over the light."""
    k, o = g.k, g.o
    pivot = lean(0, -10.2, 0)
    upper = [(0.6, 0.9), (2.4, 0.6), (4.9, -2.4), (5.3, -3.6), (4.3, -3.9), (3.7, -3.4), (3.0, -3.9), (2.3, -3.0), (0.6, -2.4)]
    lower = [(3.05, -4.5), (3.7, -4.0), (4.35, -4.5), (5.4, -4.2), (5.75, -6.2), (6.1, -8.3), (3.5, -8.3), (3.55, -6.2)]
    bone = [(0.8, 0.2), (2.2, 0.0), (4.7, -2.9), (5.3, -8.6), (4.1, -8.6), (3.5, -4.4), (2.2, -2.6), (0.8, -1.8)]
    for s in (1, -1):
        g.trunnion(s, pivot.y, pivot.z)
        f, flat = flank(s, 5.95)
        fi, _ = flank(-s, -5.2)
        for back in (False, True):
            way = (lambda pts: flat([(BACK - y, z) for y, z in pts])) if back else flat
            g.prism(k, "Hardware", f @ move(0, 0, -0.8), way(bone), 0, 0.85)
            for part in (upper, lower):
                g.armor(f, way(part), 0.75, 0.13)
                g.studs(f, way(part), 0.75, 0.32)
            # The break, and two gold clamps across it.
            with g.tint(hot_edge):
                g.prism(k, "Glow", f, way([(2.95, -3.75), (5.15, -3.5), (5.2, -4.35), (3.2, -4.65)]), 0.06, 0.5)
            for y in (3.35, 4.75):
                p = way([(y - 0.24, -3.1), (y + 0.24, -3.1), (y + 0.24, -5.0), (y - 0.24, -5.0)])
                g.prism(k, "Accent", f, p, 0.7, 1.05)
                for z in (-3.35, -4.75):
                    q = way([(y, z), (y + 0.1, z), (y, z + 0.1)])
                    g.nut(f, middle(q).x, middle(q).y, 1.05, 0.17, "Hardware")
            g.field(f, way([(2.6, -0.4), (4.4, -2.5), (3.5, -2.8), (2.3, -1.9)]), 0.75, 0.2)
            g.window(f, way([(4.1, -5.6), (5.1, -5.4), (5.4, -7.5), (4.2, -7.5)]), 0.75, bars=2)
            for z in (-5.6, -6.6, -7.6):
                c = middle(way([(3.3, z - 0.15), (6.0, z - 0.15), (6.0, z + 0.15), (3.3, z + 0.15)]))
                g.lid(k if z == -6.6 else o, "Copper", f, [(c.x + x, c.y + y) for x, y in box(-0.66, -0.14, 0.66, 0.14)], -0.75, -1.0)
            # A black shoe with a gold toe.
            y = BACK - 4.8 if back else 4.8
            d = -1 if back else 1
            x0, x1 = 5.1, 7.55
            for ch, z0, z1, grow, slim in (("Hardware", -10.0, -9.3, 0.12, 0.12), ("Primary", -9.35, -8.1, 0.0, -0.4), ("Accent", -9.0, -8.8, 0.0, -0.06)):
                rows = [[(s * (u + (e if u > 6 else -e)), y + v + (e if v > 0 else -e), h) for u, v in ((x0, -1.45), (x1, -1.45), (x1, 1.45), (x0, 1.45))] for e, h in ((grow, z0), (slim, z1))]
                k.loft(ch, FLAT, rows)
            # Three gold claws dig in on the outer side, and one in front.
            for v in (-0.85, 0.85):
                k.loft("Accent", FLAT, [[(s * u, y + v + w, h) for w, h in ((-0.34, -9.95), (0.34, -9.95), (0.2, -9.95 + t), (-0.2, -9.95 + t))] for u, t in ((7.2, 1.15), (7.92, 0.35))])
            k.loft("Accent", FLAT, [[(s * u, y + d * v, h) for u, h in ((5.75, -9.95), (6.9, -9.95), (6.65, -9.95 + t), (6.0, -9.95 + t))] for v, t in ((1.3, 1.3), (2.4, 0.4))])
            fo, _ = flank(s, x1 - 0.2)
            g.vent(fo @ move(s * y, -8.62) @ Matrix.Rotation(-0.31, 4, "X"), 1.7, 0.55, 2, 0.0, q=o)
            for u in (5.75, 6.9):
                g.bolt((s * u, y - d * 0.8, -8.12), Z, 0.2, "Accent")
        # Two rams tilt the barrels from the back, where they leave the core in sight, and two hoses feed the breech.
        g.ram((s * 1.75, -4.9, -7.7), lean(s * 1.75, -11.3, 2.5), 0.5)
        g.block(k, "Primary", s * 0.95, s * 2.55, -5.8, -4.0, -8.6, -7.9)
        g.hose([(s * 3.6, -4.9, -8.0), (s * 4.1, -5.3, -6.2), (s * 4.2, -4.2, -4.6), lean(s * 3.4, -12.5, 0.6)], 0.42, "Hardware", 2.3, smooth=1)


def foot(g):
    """A round foot that broke into seven slabs. The ground burns in the gaps."""
    k, o = g.k, g.o
    g.husk(k, "Hardware", (0, 0, -9.2), (0, 0, -9.85), [(0, 7.1), (0.7, 7.1), (1, 6.8)], 16, end=True)
    with g.tint(lambda at: blend([HOT, FIRE, RED, RED, DEEP], (math.hypot(at.x, at.y) - 0.6) / 6.2)):
        rows = [[(math.cos(TAU * i / 16) * r, math.sin(TAU * i / 16) * r, z) for i in range(16)] for r, z in ((6.9, -9.3), (6.9, -8.95), (0.9, -8.85))]
        g.skin(k, "Glow", rows, end=True)
    n = 7
    dice = random.Random(12)
    for i in range(n):
        a0, a1 = TAU * (i + 0.04) / n, TAU * (i + 0.96) / n
        lift = (0.0, 0.42, 0.12, 0.5, 0.05, 0.3, 0.2)[i]
        j = [dice.uniform(-0.1, 0.1) for _ in range(6)]
        polar = [(2.3, a0 + 0.12), (4.4, a0 + j[0]), (7.2, a0 + 0.02), (7.35, (a0 + a1) / 2), (7.2, a1 - 0.03), (4.6, a1 + j[3] * 0.8 - 0.04), (2.4, a1 - 0.15)]
        shape = [(math.cos(a) * r, math.sin(a) * r) for r, a in polar]
        f = move(0, 0, -9.05 + lift * 0.5)
        g.armor(f, shape, 0.75, 0.12, back=False)
        g.studs(f, shape, 0.75, 0.3, 0.14, space=1.2)
        m = (a0 + a1) / 2
        q = f @ Matrix.Rotation(m, 4, "Z")
        if i % 2:
            g.field(q, [(3.4, -0.75), (5.0, -1.2), (6.5, -1.5), (6.5, 1.5), (5.0, 1.2), (3.4, 0.75)], 0.75, 0.22)
            g.vent(q @ move(5.2, 0) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 1.6, 1.7, 2, 0.95)
        else:
            g.field(q, [(3.4, -0.75), (5.0, -1.2), (6.5, -1.5), (6.5, 1.5), (5.0, 1.2), (3.4, 0.75)], 0.75, 0.22, ch="Hardware")
            g.window(q, [(4.0, -0.4), (5.7, -0.75), (5.9, 0.0), (5.7, 0.75), (4.0, 0.4)], 0.95)
        for v in (-1.9, 1.9):
            g.trace(q, [(4.3, v * 0.85), (5.6, v * 1.1), (6.6, v * 1.1)], 0.75, (0, 2), 0.1)
    # The crater in the middle, where the core sits.
    low = V((0, CORE.y, -8.9))
    g.husk(k, "Copper", low + V((0, 0, -0.2)), low + V((0, 0, 1.0)), [(0, 2.4), (0.8, 2.1), (1, 1.7)], 8)
    for i in range(6):
        a = TAU * i / 6
        g.bolt(low + V((math.cos(a) * 2.23, math.sin(a) * 2.23, 0.5)), (math.cos(a), math.sin(a), 0.5), 0.17, "Hardware")


def under(g, plates, dark, sides=8, r=6.1):
    """The sole: plates, ribs and bolts. They show when the part hangs from a side."""
    k = g.k
    for i in range(sides):
        a = TAU * (i + 0.5) / sides
        q = Matrix.Rotation(a, 4, "Z")
        w = math.tan(math.pi / sides)
        ch = plates if i % 2 else dark
        g.lid(k, ch, q, ((2.9, -2.9 * w + 0.45), (r - 0.4, -(r - 0.4) * w + 0.5), (r - 0.4, (r - 0.4) * w - 0.5), (2.9, 2.9 * w - 0.45)), -9.75, -10.0)
        q = Matrix.Rotation(TAU * i / sides, 4, "Z")
        g.lid(k, "Accent", q, ((2.5, -0.16), (r - 0.1, -0.2), (r - 0.1, 0.2), (2.5, 0.16)), -9.72, -9.98)
        for d in (3.5, 4.9):
            g.bolt(Matrix.Rotation(a, 4, "Z") @ V((d, 0, -9.76)), (0, 0, -1), 0.16, "Accent" if ch == dark else "Hardware")
    g.husk(k, "Accent", (0, 0, -9.7), (0, 0, -9.95), [(0, 2.3), (1, 2.3)], 12, end=True)
    g.husk(k, "Hardware", (0, 0, -9.7), (0, 0, -10.0), [(0, 1.5), (1, 1.5)], 12, end=True)


def build():
    g = Rig("ForbiddenMortar", PAINTS)
    foot(g)
    under(g, "Secondary", "Primary", 6)
    cradle(g)
    core(g)
    with g.placed(LEAN):
        barrels(g)
        housing(g)
        shells(g)
        armor(g)
    return g.done((0, 0, -9.55))
