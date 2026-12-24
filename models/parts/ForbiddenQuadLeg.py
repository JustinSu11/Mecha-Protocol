"""Fifth Horseman: a four-legged mech's leg shaped like the reaper's scythe, a blade of sick white light that sweeps from the ankle over the knee, under black plates and the skull of the pale horse.

The plates over the curve follow the horse armor of the Metropolitan Museum's Arms and Armor hall (https://www.metmuseum.org/art/collection,
chanfron and crinet). The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of
Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from contextlib import contextmanager

from kit.kit import inset
from kit.remake import *  # noqa: F403
from kit.remake import linear
from mathutils import kdtree

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#211f28",  # black steel
    Secondary="#cdc2a2",  # pale bone
    Accent="#d6b06a",  # gold
    Hardware="#0f0f14",
    Detail="#74737f",
    Glow="#f6ffe4",
)
GLOW = "#f6ffe4"
PLAIN = 10450
LIMBS = (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot"))
MESHES = {}
for node, cap in LIMBS:
    for channel, holds in (
        ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Copper")),
        ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
    ):
        MESHES[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"orn{node}", holds)]

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.1, 0, 7.9)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
WAY = (KNEE - HIP).normalized()
RISE = V((-WAY.z, 0, WAY.x))
SHIN = (ANKLE - KNEE).normalized()
FRONT = V((-SHIN.z, 0, SHIN.x))
LONG = (KNEE - HIP).length


def on(t, h=0.0, y=0.0):
    """A point by the shin: how far below the knee, how far in front of the bone, how far to the side."""
    return KNEE + SHIN * t + FRONT * h + Yv * y


def by(t, h=0.0, y=0.0):
    """The same by the thigh, measured from the hip."""
    return HIP + WAY * t + RISE * h + Yv * y


# ---------------------------------------------------------------- light

# What each point of the light looks like. `Limb.tint` fills it, and `tinted` reads it.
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


def shades(glow):
    return {f"Glow.{cap}": tinted(glow) for _, cap in LIMBS}


SHADES = shades(GLOW)
DEEP, MOSS, SICK, PALE, HOT = (hex_(c) for c in ("#2c4a1c", "#6f9a45", "#b4dc82", "#dcf5b4", "#f6ffe4"))


def clouds(tones, size=0.55):
    """A window full of clouds in these colors."""
    return lambda at: blend(tones, 0.5 + 0.85 * noise.noise(V(at) * size) + 0.35 * noise.noise(V(at) * size * 2.6))


# What shows in the windows, their sparks, the dark light inside a joint, and the bright middle of a window. The other two legs set their
# own.
SKY = [clouds([DEEP, MOSS, MOSS, SICK]), HOT, DEEP, HOT]


# ---------------------------------------------------------------- lines and plates


class Line:
    """A line through points, measured in studs. `line(s, n, y)` is the point at s studs along it, n out of it and y to its side."""

    def __init__(self, pts, side=None, out=None, steps=8):
        self.P = curve([V(p) for p in pts], steps)
        self.side, self.out = side and V(side), out and V(out)
        self.L = [0.0]
        for a, b in zip(self.P, self.P[1:]):
            self.L.append(self.L[-1] + (b - a).length)
        self.long = self.L[-1]

    def axes(self, s):
        P, L = self.P, self.L
        i = 0
        while i < len(P) - 2 and L[i + 1] < s:
            i += 1
        k = (s - L[i]) / (L[i + 1] - L[i])
        way = lambda j: (P[min(j + 1, len(P) - 1)] - P[max(j - 1, 0)]).normalized()
        d = way(i).lerp(way(i + 1), min(max(k, 0), 1)).normalized()
        c = P[i].lerp(P[i + 1], k)
        if self.side:
            w = (self.side - d * d.dot(self.side)).normalized()
            return c, d, w.cross(d), w
        u = (self.out - d * d.dot(self.out)).normalized()
        return c, d, u, d.cross(u)

    def __call__(self, s, n=0.0, y=0.0):
        c, _, u, w = self.axes(s)
        return c + u * n + w * y


class Bent:
    """A frame that follows a bent plate, so that what lies on it bends too. `spot(x, y, z)` is the point on the plate."""

    def __init__(self, spot, m=FLAT):
        self.spot, self.m = spot, m

    def __matmul__(self, o):
        if isinstance(o, Matrix):
            return Bent(self.spot, self.m @ o)
        return self.spot(*(self.m @ V(o)))

    def to_3x3(self):
        c = self @ V((0, 0, 0))
        return Matrix([(self @ e - c).normalized() for e in (Xv * 0.1, Yv * 0.1, Zv * 0.1)]).transposed()


def fine(pts, long=2.0):
    """The same outline with points in its long edges, so that it can bend."""
    out = []
    for a, b in zip(pts, [*pts[1:], pts[0]]):
        n = max(1, math.ceil(math.dist(a, b) / long))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out


def ccw(pts):
    """The same outline, counterclockwise."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]]))
    return list(pts) if area > 0 else list(pts)[::-1]


def rect(w, h, c=0.0):
    return box(-w / 2, -h / 2, w / 2, h / 2, c)


def moved(f, x, y, z=0.0, turn=0.0):
    return f @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z")


def number(table, s):
    """A row of numbers at s from a table of (s, numbers...)."""
    for a, b in zip(table, table[1:]):
        if s <= b[0]:
            break
    k = min(max((s - a[0]) / (b[0] - a[0]), 0), 1)
    return [x + (y - x) * k for x, y in zip(a[1:], b[1:])]


# Half a cut through a plate of armor and its mirror image: (to the side, out). A flat face, a slanted cheek and an edge.
CUT = [(-1.0, -0.1), (-0.94, 0.42), (-0.46, 1.0), (0.46, 1.0), (0.94, 0.42), (1.0, -0.1)]


class Limb:
    """One stiff piece of a leg. `k` is all that is left far away, `o` only shows close up."""

    def __init__(self, b, name):
        self.k = b.node(f"keep{name}", soft=0)
        self.m = b.node(name, soft=0)
        self.o = b.node(f"orn{name}", soft=0, ornament=True)

    @contextmanager
    def tint(self, color):
        """The light that is built inside gets this color, or what the function says for each of its points."""
        start = [(q, len(q.mesh["Glow"].verts)) for q in (self.k, self.m, self.o)]
        yield
        for q, n in start:
            verts = q.mesh["Glow"].verts
            verts.ensure_lookup_table()
            for v in verts[n:]:
                TINTS.append((v.co.copy(), color(v.co) if callable(color) else color))

    def anchor(self, at):
        """A small plain block of each color inside a joint. A mesh of only kept shapes and ornaments would keep its ornaments in the
        far model, as torn bits."""
        for ch in ("Hardware", "Detail", "Accent", "Primary", "Secondary"):
            self.m.slab(ch, Matrix.Translation(at), box(-0.4, -0.4, 0.4, 0.4), 0.7, 0.05)
        with self.tint(SKY[2]):
            self.m.slab("Glow", Matrix.Translation(at), box(-0.4, -0.4, 0.4, 0.4), 0.7, 0.05)

    # Flat pieces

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

    def prism(self, q, ch, f, outline, h, z=0.0):
        """A plain slab without chamfers: the cheapest plate."""
        q.loft(ch, f, [[(p[0], p[1], z) for p in outline], [(p[0], p[1], z + h) for p in outline]])

    def bolt(self, at, way, r=0.2, ch="Detail", q=None):
        at, way = V(at), V(way).normalized()
        self.husk(q or self.o, ch, at - way * 0.08, at + way * r * 0.8, [(0, r), (1, r * 0.8)], 6, end=True)
        if r > 0.15 and not q:
            self.husk(q or self.o, "Hardware", at - way * 0.08, at + way * r * 0.25, [(0, r * 1.5), (1, r * 1.35)], 8, end=True)

    def nut(self, f, x, y, z, r=0.2, ch="Accent"):
        self.bolt(f @ V((x, y, z)), f.to_3x3() @ V((0, 0, 1)), r, ch)

    def trimmed(self, f, outline, t=0.4, lip=0.13, ch="Primary", rim="Accent", c=0.14, q=None, flat=False):
        """A black plate in a thin gold tray, so its edge shines. A `flat` one lies on armor, so it needs no back."""
        q, outline = q or self.k, ccw(outline)
        if flat:
            at = lambda d, z: [f @ V((p[0], p[1], z)) for p in inset(outline, d)]
            self.skin(q, rim, [at(-lip, -0.05), at(-lip, t * 0.62)], end=True)
            self.skin(q, ch, [at(0, t * 0.5), at(0, t - c), at(c, t)], end=True)
            return
        self.prism(q, rim, f, inset(outline, -lip), t * 0.62)
        q.slab(ch, f @ Matrix.Translation((0, 0, -0.12)), outline, t + 0.12, c)

    def rimmed(self, q, f, outline, z, wide=0.16, high=0.2, ch="Accent", deep=True):
        """A thin gold frame on the edge of an outline."""
        a, b = outline, inset(outline, wide)
        rows = [(a, z - 0.05), (a, z + high), (b, z + high), (b, z - 0.05)]
        self.skin(q, ch, [[f @ V((p[0], p[1], h)) for p in s] for s, h in (rows if deep else rows[:3])])

    def window(self, f, outline, z=0.0, tone=None, frame_=None, sparks=4, seed=1):
        """A window that the light shows through, in a gold frame, with sparks in it."""
        outline = ccw(outline)
        if isinstance(f, Bent):
            outline, z = fine(outline, 3.2), z + 0.05
        with self.tint(tone or SKY[0]):
            bm = self.k.mesh["Glow"]
            edge = [bm.verts.new(f @ V((p[0], p[1], z + 0.13))) for p in outline]
            top = bm.verts.new(f @ V((sum(p[0] for p in outline) / len(edge), sum(p[1] for p in outline) / len(edge), z + 0.2)))
            # Closed at the back, or it may come out inside out and then all of it counts as hidden.
            low = bm.verts.new(top.co + (f @ V((0, 0, -0.3)) - f @ V((0, 0, 0))))
            for i, v in enumerate(edge):
                bm.faces.new((v, edge[(i + 1) % len(edge)], top))
                bm.faces.new((edge[(i + 1) % len(edge)], v, low))
        if len(SKY) > 3 and not tone:
            TINTS[-2] = (TINTS[-2][0], SKY[3])
        self.rimmed(frame_ or self.k, f, inset(outline, -0.08), z, 0.18, 0.24, deep=False)
        dice = random.Random(seed)
        mid = sum((V((p[0], p[1])) for p in outline), V((0, 0))) / len(outline)
        with self.tint(SKY[1]):
            for _ in range(sparks):
                p = mid.lerp(V(outline[dice.randrange(len(outline))]), dice.uniform(0.1, 0.72))
                r = dice.choice((0.05, 0.07, 0.11))
                self.prism(self.o, "Glow", f, [(p.x + r, p.y), (p.x, p.y + r), (p.x - r, p.y), (p.x, p.y - r)], 0.06, z + 0.17)

    def trace(self, f, pts, z, dots=(0, -1), w=0.09, ch="Accent"):
        """A thin gold line inlaid on a plate, with a stud at its ends. Only close up."""
        o = self.o
        pts = [V((p[0], p[1])) for p in pts]
        for a, b in zip(pts, pts[1:]):
            d = (b - a).normalized() * w / 2
            n = V((-d.y, d.x))
            o.loft(ch, f, [[tuple(p) + (h,) for p in (a - d - n, b + d - n, b + d + n, a - d + n)] for h in (z - 0.04, z + 0.09)])
        for i in dots:
            p = pts[i]
            self.husk(o, ch, f @ V((p.x, p.y, z - 0.03)), f @ V((p.x, p.y, z + 0.14)), [(0, w * 1.8), (1, w * 1.4)], 8, end=True)

    def vent(self, f, w, h, n, q=None, ch="Detail"):
        """A dark opening with thick slats across its height."""
        q = q or self.k
        rows = [[f @ V((x, y, z)) for x, y in rect(w, h, min(w, h) * 0.15)] for z in (-0.05, 0.17)]
        self.skin(q, "Hardware", rows, end=True)
        step = h / (n + 0.6)
        for i in range(n):
            y = -h / 2 + step * (i + 0.8)
            q.slab(ch, f @ Matrix.Translation((0, y, 0.1)), box(-w * 0.38, -step * 0.26, w * 0.38, step * 0.26), 0.24, 0.05)

    # Armor along a line

    def hull(self, line, stations, cut=CUT, ch="Primary", rim="Accent", thick=0.45, lip=0.2, point=0.0, back=0.0, q=None, tip=False, deep=0.21):
        """A bent plate along a line, in a thin gold tray. Stations: (s, half width, height, how far out). `point` pulls the middle of
        its lower end out to a chevron, `back` that of its upper end, and a `tip` runs out to a sharp end there. Returns place(s, i): a frame on its i-th face there."""
        q = q or self.k
        table = [tuple(row) for row in stations]
        s0, s1 = table[0][0], table[-1][0]
        reach = max(n for _, n in cut)

        def spot(s, y, n, grow=0.0, sink=0.0):
            w, h, out = number(table, s)
            much = max(n, 0) / reach
            pull = -point * much * max(0, 1 - (s - s0) / 2.2) + back * much * max(0, 1 - (s1 - s) / 2.2)
            return line(s + pull, out + n * h - sink, y * (w + grow))

        def row(s, k, sink, ends):
            under = 0.05 if tip and s == s1 else thick
            pts = [tuple(spot(s, y * k, n, ends, sink)) for y, n in cut]
            low = [tuple(spot(s, y * k * 0.93, n, ends - min(thick * 0.6, number(table, s)[0] * 0.5), sink + under)) for y, n in reversed(cut)]
            return pts + low

        mids = [r[0] for r in table[1:-1]]
        q.loft(ch, FLAT, [row(s0, 1, 0, 0), *(row(s, 1, 0, 0) for s in mids), row(s1, 1, 0, 0)])
        if rim:
            thick_ = thick * 0.5
            tray = []
            for s in (s0 - lip, *mids, s1 + (0.02 if tip else lip)):
                at = min(max(s, s0), s1)
                w, h, out = number(table, at)
                pts = []
                sharp = 0.1 if tip and s > s1 else 1
                for part_, sink in ((cut, deep if sharp == 1 else 0.12), (cut[::-1], deep + thick_ * sharp)):
                    for y, n in part_:
                        much = max(n, 0) / reach
                        pull = -point * much * max(0, 1 - (at - s0) / 2.2) + back * much * max(0, 1 - (s1 - at) / 2.2)
                        low = lip * sharp if n == min(p[1] for p in cut) else 0
                        pts.append(tuple(line(s + pull, out + n * h - sink - low, y * w)))
                tray.append(pts)
            q.loft(rim, FLAT, tray)

        def place(s, i, v=0.5):
            def lies(x, y, z):
                q = s + x
                a, b = spot(q, *cut[i]), spot(q, *cut[i + 1])
                _, d, u, w = line.axes(q)
                across_ = (b - a).normalized()
                ahead = (line(q + 0.2) - line(q - 0.2)).normalized()
                y_, n = [(p + r) / 2 for p, r in zip(cut[i], cut[i + 1])]
                out = ahead.cross(across_).normalized()
                out = out if out.dot(u * (n + 0.3) + w * y_) > 0 else -out
                return a.lerp(b, v + y / (b - a).length) + out * z

            return Bent(lies)

        return place

    # Machinery

    def tube(self, ch, a, b, r, sides=6, q=None):
        spun(q or self.k, ch, a, b, [(0, r), (1, r)], sides)

    def bar(self, a, b, r, ch="Hardware", collar="Accent"):
        """A rod with a collar at each end."""
        a, b = V(a), V(b)
        d = (b - a).normalized()
        self.husk(self.k, ch, a, b, [(0, r), (1, r)], 6)
        for e, s in ((a, 1), (b, -1)):
            spun(self.o, collar, e - d * s * 0.2, e + d * s * r * 1.8, [(0, r * 1.35), (0.2, r * 1.6), (0.8, r * 1.6), (1, r * 1.15)], 8)

    def ram(self, a, b, r=0.8, share=0.56, collar="Accent"):
        """A ram: a dark barrel with bands, a gold gland, a bright rod and a knuckle on a pin at both ends."""
        k, o, a, b = self.k, self.o, V(a), V(b)
        d = (b - a).normalized()
        mid = a.lerp(b, share)
        self.husk(k, "Hardware", a, mid, [(0, r), (1, r)], 8)
        spun(k, collar, mid - d * 0.4, mid + d * 0.3, [(0, r * 1.22), (1, r * 1.22)], 8)
        self.husk(k, "Detail", mid, b, [(0, r * 0.6), (1, r * 0.6)], 6)
        spun(k, collar, a.lerp(mid, 0.45) - d * 0.25, a.lerp(mid, 0.45) + d * 0.25, [(0, r * 1.18), (1, r * 1.18)], 6)
        for e in (a, b):
            spun(k, "Hardware", e - Yv * r * 1.1, e + Yv * r * 1.1, [(0, r * 1.15), (1, r * 1.15)], 6)
            for s in (-1, 1):
                self.bolt(e + Yv * s * r * 1.1, Yv * s, r * 0.55, collar)
        for t in (0.16, 0.3, 0.62, 0.76):
            at = a.lerp(mid, t)
            spun(o, "Detail", at - d * 0.1, at + d * 0.1, [(0, r * 1.0), (0.5, r * 1.14), (1, r * 1.0)], 16)
        for t in (0.3, 0.55):
            at = mid.lerp(b, t)
            spun(o, "Hardware", at - d * 0.25, at + d * 0.25, [(0, r * 0.6), (0.5, r * 0.82), (1, r * 0.6)], 12)

    def hose(self, pts, r=0.34, every=2.4, foot=None, ch="Hardware", collar="Accent", smooth=2):
        """A hose with a gold clamp every few studs. `foot(p)` gives the spot that a clamp's strut stands on."""
        k, o = self.k, self.o
        path = pipe(k, ch, pts, r, 4, smooth)
        fine = curve([V(p) for p in pts], 8)
        gone = every * 0.5
        for a, b in zip(fine, fine[1:]):
            gone += (b - a).length
            if gone >= every and (fine[-1] - b).length > 1.2:
                gone = 0.0
                d = (b - a).normalized()
                spun(k, collar, b - d * 0.3, b + d * 0.3, [(0, r * 1.7), (1, r * 1.7)], 4)
                if foot:
                    self.husk(o, "Detail", b, foot(b), [(0, 0.26), (1, 0.26)], 6)
        for a, b in ((path[0], path[1]), (path[-1], path[-2])):
            d = (b - a).normalized()
            spun(k, "Detail", a - d * 0.2, a + d * 0.6, [(0, r * 1.8), (1, r * 1.5)], 6)
        long = sum((b - a).length for a, b in zip(fine, fine[1:]))
        count = int(long / 0.4)
        for i in range(count):
            x = (i + 0.5) / count * (len(fine) - 1)
            a, b = fine[int(x)], fine[min(int(x) + 1, len(fine) - 1)]
            if (b - a).length > 0.01:
                at, d = a.lerp(b, x - int(x)), (b - a).normalized()
                self.husk(o, ch, at - d * 0.09, at + d * 0.09, [(0, r * 0.95), (0.5, r * 1.2), (1, r * 0.95)], 8)

    def barrel(self, at, r, half, sides=10, rim="Accent", hidden=None):
        """A joint along y: a black drum with raised rings, gold bands between them, and fine ribs close up, but none on the side
        that looks to `hidden`, where another piece covers it."""
        k, o, at = self.k, self.o, V(at)
        self.husk(k, "Hardware", at - Yv * half * 0.75, at + Yv * half * 0.75, [(0, r * 0.8), (1, r * 0.8)], sides)
        spun(k, "Hardware", at - Yv * half * 0.18, at + Yv * half * 0.18, [(0, r * 0.95), (1, r * 0.95)], sides)
        for s in (-1, 1):
            spun(k, "Hardware", at + Yv * s * half * 0.68, at + Yv * s * half, [(0, r * 0.97), (0.8, r * 0.97), (1, r * 0.75)], sides)
            spun(k, rim, at + Yv * s * half * 0.32, at + Yv * s * half * 0.56, [(0, r * 0.9), (1, r * 0.9)], sides)
        for i in range(sides):
            a = TAU * (i + 0.5) / sides
            out = V((math.cos(a), 0, math.sin(a)))
            if hidden and out.dot(hidden) > 0.4:
                continue
            for y in (-0.82, 0.0, 0.82):
                o.slab("Detail" if y else "Accent", face(at + Yv * y * half + out * r * (0.94 if y else 0.92), Yv, out.cross(Yv), out), rect(half * 0.16, r * 0.2, 0.05), 0.12, 0.03)

    def eye(self, at, s, r, tone=None, rim="Accent", sides=9):
        """The end of a joint: a gold ring with bolts, a black hub with teeth, and the light in its middle."""
        k, o, e, way = self.k, self.o, V(at), Yv * s
        self.husk(k, rim, e - way * 0.2, e + way * 0.32, [(0, r * 0.94), (1, r * 0.85)], sides, end=True)
        self.husk(k, "Hardware", e + way * 0.25, e + way * 0.62, [(0, r * 0.7), (1, r * 0.64)], sides, end=True)
        self.husk(k, rim, e + way * 0.55, e + way * 0.92, [(0, r * 0.47), (1, r * 0.4)], 7, end=True)
        with self.tint(tone or SKY[1]):
            self.husk(k, "Glow", e + way * 0.85, e + way * 1.12, [(0, r * 0.3), (1, r * 0.2)], 7, end=True)
        for i in range(8):
            a = TAU * i / 8 + 0.2
            u = V((math.cos(a), 0, math.sin(a)))
            self.bolt(e + u * r * 0.58 + way * 0.62, way, r * 0.07)
            self.bolt(e + u * r * 0.82 + way * 0.32, way, r * 0.05, "Hardware")


# ---------------------------------------------------------------- what all three legs share


def mount(g, tone=None):
    """The round black bearing on the mech, with a gold crown wheel around the light in its middle, and the joint of the hip."""
    k, o = g.k, g.o
    a, b = HIP + Xv * 0.02, HIP + Xv * 3.0
    prof = [(0.17, 1.6), (0.17, 2.7), (0, 2.8), (0, 3.15), (0.1, 3.2), (0.1, 4.15), (0, 4.25), (0, 4.5), (0.5, 4.6), (0.7, 3.6), (1, 3.4)]
    g.skin(k, "Hardware", [[along(a, b) @ V((math.cos(TAU * i / 13) * r, math.sin(TAU * i / 13) * r, t * 2.98)) for i in range(13)] for t, r in prof])
    g.husk(k, "Accent", HIP + Xv * 0.62, HIP + Xv * 1.22, [(0, 4.4), (0, 4.8), (1, 4.8), (1, 4.4)], 13)
    g.husk(k, "Accent", HIP + Xv * 0.6, HIP + Xv * 0.12, [(0, 2.45), (1, 2.45), (1, 1.75), (0, 1.75)], 10)
    with g.tint(tone or SKY[1]):
        g.husk(k, "Glow", HIP + Xv * 0.6, HIP + Xv * 0.36, [(0, 1.78), (1, 1.5)], 10, end=True)
    g.husk(k, "Hardware", HIP + Xv * 0.6, HIP + Xv * 0.12, [(0, 0.95), (1, 0.75)], 8, end=True)
    for i in range(6):
        u = V((0, math.cos(TAU * i / 6), math.sin(TAU * i / 6)))
        g.prism(k, "Hardware", face(HIP + Xv * 0.42 + u * 1.35, u, Xv.cross(u), -Xv), rect(1.3, 0.5), 0.24)
        g.husk(k, "Detail", HIP + Xv * 0.34 + u * 3.65, HIP + Xv * 0.02 + u * 3.65, [(0, 0.4), (1, 0.32)], 6, end=True)
    for i in range(24):
        u = V((0, math.cos(TAU * i / 24), math.sin(TAU * i / 24)))
        w = Xv.cross(u)
        o.slab("Accent", face(HIP + Xv * 0.92 + u * 4.74, w, Xv, u), rect(0.5, 0.42, 0.08), 0.2, 0.04)
        if i % 4:
            g.bolt(HIP + Xv * 0.3 + u * 3.65, -Xv, 0.16, "Accent")
    for i in range(8):
        u = V((0, math.cos(TAU * (i + 0.5) / 8), math.sin(TAU * (i + 0.5) / 8)))
        o.slab("Detail", face(HIP + Xv * 2.35 + u * 3.55, Xv, Xv.cross(u), u), rect(1.0, 0.5, 0.1), 0.24, 0.05)


def bone(g, a, b, wide=1.25, high=1.35):
    """The black frame between two joints."""
    a, b = V(a), V(b)
    g.k.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-wide, -high, wide, high, 0.4)] for z in (0, (b - a).length)], caps=True)


def spine(g, a, b, back, n, tone, plate="Primary", cap="Accent", wide=1.8):
    """Vertebrae on the inside of a bend: black blocks with a gold cap, and between them slits of light and grilles by turns."""
    k, o = g.k, g.o
    a, b = V(a), V(b)
    d, back = (b - a).normalized(), V(back)
    step = (b - a).length / n
    for i in range(n):
        c = a + d * step * (i + 0.5)
        side = d.cross(back)
        f = face(c + back * 1.0, side, d, back)
        k.slab(plate, f, [(-wide, -0.75), (wide, -0.75), (wide, 0.55), (0.6, 0.95), (-0.6, 0.95), (-wide, 0.55)], 0.95, 0.2)
        g.prism(k, cap, moved(f, 0, 0, 0.8), [(-0.65, -0.5), (0.65, -0.5), (0.4, 0.75), (-0.4, 0.75)], 0.42)
        for s in (-1, 1):
            g.nut(f, s * (wide - 0.5), -0.1, 0.95, 0.2, cap)
            g.prism(o, cap, face(c + side * s * (wide - 0.05) + back * 0.4, d, back, side * s), rect(0.9, 1.0), 0.22)
        if i < n - 1:
            m = face(c + d * step * 0.5 + back * 1.28, d, side, back)
            if i % 2:
                g.vent(m, step - 1.5, 2.0, 3)
            else:
                with g.tint(tone):
                    g.prism(k, "Glow", m, rect(step - 1.5, 1.0, 0.2), 0.3)
                g.rimmed(k, m, rect(step - 1.2, 1.35, 0.25), 0.0, 0.2, 0.42)


def bracket(g, at, way, long, wide, ch="Hardware"):
    """A black arm from a bone to what it carries."""
    a, b = V(at), V(at) + V(way).normalized() * long
    g.k.loft(ch, along(a, b, (0, 1, 0)), [[(x * q, y * q, z) for x, y in box(-wide[0], -wide[1], wide[0], wide[1])] for z, q in ((0, 1.0), (long, 0.85))])


def under_thigh(g, collar="Accent", wide=1.5):
    """Two rams and two feed hoses under the thigh, on brackets at both ends."""
    a, b = by(4.4, -4.0), by(LONG - 3.2, -3.7)
    for e in (a, b):
        g.k.slab("Hardware", face(e, WAY, Yv, RISE), rect(1.5, wide * 2 + 2.6, 0.3), 3.0, 0.1)
        g.k.slab(collar, face(e + RISE * 1.2, WAY, Yv, RISE), rect(1.8, wide * 2 + 2.9, 0.3), 0.5, 0.1)
    for s in (-1, 1):
        g.ram(a + Yv * s * wide, b + Yv * s * wide, 0.78)
        g.hose([by(4.6, -1.4, s * 2.7), by(8.0, -2.5, s * 3.2), by(12.0, -2.4, s * 3.1), by(LONG - 3.4, -1.3, s * 2.6)], 0.36, 2.6, lambda q: by((q - HIP).dot(WAY), -0.8, q.y * 0.4))
    c = a.lerp(b, 0.36)
    g.k.slab("Primary", face(c - RISE * 0.9, WAY, Yv, -RISE), rect(1.5, wide * 2 + 1.0, 0.3), 0.4, 0.1)
    g.bolt(c - RISE * 1.3, -RISE, 0.3, collar)


def inside(g, tone, n=6, collar="Accent", plate="Primary"):
    """The inside of the bend below the knee: the frame, the vertebrae, two rams and two hoses."""
    a, b = on(1.5), on(23.0)
    bone(g, a, b)
    spine(g, on(5.2), on(23.4), -FRONT, n, tone, plate, collar)
    ra, rb = on(3.4, -4.0), on(16.2, -3.7)
    for e in (ra, rb):
        g.k.slab("Hardware", face(e, SHIN, Yv, FRONT), rect(1.4, 5.0, 0.3), 3.2, 0.1)
    for s in (-1, 1):
        g.ram(ra + Yv * s * 1.6, rb + Yv * s * 1.6, 0.72)
        g.hose([on(2.0, 1.0, s * 2.7), on(6.5, 0.2, s * 3.0), on(14.5, 0.0, s * 2.7), on(21.4, 0.4, s * 2.2)], 0.36, 2.6, lambda q: on((q - KNEE).dot(SHIN), 0.0, q.y * 0.35))
    # Both hoses end in one block on the frame.
    g.prism(g.k, "Hardware", face(on(22.0, -0.5), SHIN, Yv, FRONT), rect(1.3, 5.4), 1.8)


# ---------------------------------------------------------------- the scythe

# From the ankle over the knee to a point behind it.
SWEEP = Line([(12.3, 0, -11.4), (10.9, 0, -7.0), (7.3, 0, 1.6), (1.4, 0, 11.4), (-6.6, 0, 17.0), (-16.4, 0, 18.0)], side=(0, 1, 0))
END = SWEEP.long


def sickle(at):
    """The glass of the blade: sick green, darker in its patches."""
    v = V(at)
    return blend([DEEP, MOSS, SICK, PALE], 0.42 + 0.75 * noise.noise(v * 0.45) + 0.3 * noise.noise(v * 1.5))


# Where the ribs grip the blade, half of a cut through its light (to the side, out) and how bright it is there: the darkest green lies
# against the armor, the white line runs over the middle of the flank, and the honed edge below is dark again.
RIBS = ((4.4, 0.92), (8.1, 0.97), (12.6, 1.0), (17.4, 1.0), (22.5, 1.0), (28.7, 1.0), (32.4, 0.93))
GLASS = [(1.5, 1.4, 0.25), (2.2, 0.75, 0.12), (2.2, 0.1, 0.45), (2.08, -0.45, 0.8), (1.88, -0.92, 0.8), (1.45, -1.5, 0.42), (0.85, -1.95, 0.14), (0, -2.22, 0.02)]
LAMP = [DEEP, MOSS, SICK, PALE, HOT]


def fading(s):
    """How much of the light is left: it dies down before it reaches the collar at each end."""
    return min(1, 0.3 + max(0, s - 1.0) / 3.2) * min(1, 0.22 + max(0, END - 9.6 - s) / 4.4)


def blade_of_light(g):
    """The scythe itself: a rounded blade of green light, dark along its edges and at the ribs, with a thin white line inside that runs its
    whole length and dies down before the collars at both ends."""
    k = g.k
    stops = [(0.7, 0.62), (2.2, 0.8)]
    for (s, grow), after in zip(RIBS, [*RIBS[1:], (END - 10.0, 0.8)]):
        gap = after[0] - s
        stops.append((s, 0.95 * grow, 0.42))
        stops += [(s + gap * u, 1.03 * (grow + (after[1] - grow) * u), 1.0) for u in ((0.3, 0.7) if gap > 5.5 else (0.5,))]
    # It slips into the collar well clear of its rim.
    stops += [(END - 10.0, 0.76, 0.6), (END - 9.1, 0.6, 0.4)]
    halves = GLASS + [(-y, n, lit) for y, n, lit in GLASS[-2::-1]]
    bm = k.mesh["Glow"]
    rows = []
    for s, grow, *near in stops:
        row = []
        for y, n, lit in halves:
            with g.tint(blend(LAMP, 0.76 * lit * fading(s) * (near or [0.8])[0])):
                row.append(bm.verts.new(SWEEP(s, n * grow, y * grow)))
        rows.append(row)
    for low, top in zip(rows, rows[1:]):
        for i in range(len(halves)):
            j = (i + 1) % len(halves)
            bm.faces.new((low[i], top[i], top[j], low[j]))
    # The white line, thin as a wire at both ends.
    for w in (-1, 1):
        with g.tint(lambda at: blend([MOSS, SICK, PALE, HOT, HOT], fading(min((r[0] for r in stops), key=lambda q: (SWEEP(q) - V(at)).length)))):
            line = []
            for s, grow, *_ in stops:
                thick = 0.25 * fading(s) ** 0.7
                line.append([tuple(SWEEP(s, (-0.68 + a) * grow, w * (2.0 + b) * grow)) for a, b in ((thick, -0.02), (0, 0.8 * thick), (-thick, -0.14))])
            g.skin(k, "Glow", [[V(q) for q in (r if w > 0 else r[::-1])] for r in line])


def claw_ring(g, s, grow=1.0):
    """A black claw that grips the light from below, with gold points on its flanks."""
    k = g.k
    shape = [(2.8, 1.3), (2.75, -0.3), (1.9, -1.9), (0, -2.9), (-1.9, -1.9), (-2.75, -0.3), (-2.8, 1.3)]
    inner = [(y * 0.82, n * 0.84 + 0.1) for y, n in reversed(shape)]
    for q, ch, a, b, m in ((k, "Primary", -0.42, 0.42, 1.0), (g.o, "Accent", -0.18, 0.18, 1.06)):
        q.loft(ch, FLAT, [[tuple(SWEEP(s + x, n * grow * m, y * grow * m)) for y, n in shape + inner] for x in (a, b)])
    for w in (-1, 1):
        at = SWEEP(s, 0.5 * grow, w * 2.72 * grow)
        g.husk(g.o, "Accent", at, at + Yv * w * 0.45, [(0, 0.5), (1, 0.3)], 6, end=True)


SEALS = {
    "crown": [[(-0.9, -1.0), (-0.9, 1.0), (0.9, 1.25), (0.1, 0.6), (1.2, 0), (0.1, -0.6), (0.9, -1.25)]],
    "sword": [[(-2.4, 0), (-1.7, 0.42), (0.75, 0.42), (0.6, 1.0), (1.1, 0.85), (1.1, 0.2), (1.7, 0.2), (1.85, 0.42), (2.2, 0), (1.85, -0.42), (1.7, -0.2), (1.1, -0.2), (1.1, -0.85), (0.6, -1.0), (0.75, -0.42), (-1.7, -0.42)]],
    "scales": [
        [(1.3, -0.14), (1.3, 0.14), (-1.2, 0.14), (-1.4, 0.6), (-1.4, -0.6), (-1.2, -0.14)],
        [(0.95, -1.15), (0.95, -0.2), (0.7, -0.2), (0.7, -1.15)], [(0.95, 0.2), (0.95, 1.15), (0.7, 1.15), (0.7, 0.2)],
        [(0.65, -0.95), (-0.2, -1.4), (-0.5, -0.95), (-0.2, -0.45)], [(0.65, 0.95), (-0.2, 0.45), (-0.5, 0.95), (-0.2, 1.4)],
    ],
    "scythe": [[(-2.1, -1.75), (-1.75, -2.0), (1.65, 0.85), (1.4, 1.15)], [(1.75, 0.85), (1.7, 1.35), (0.7, 1.75), (-0.8, 1.55), (-2.1, 0.55), (-0.6, 0.95), (0.6, 1.0), (1.2, 0.7)]],
}


def seal(g, f, name, size=1.0, h=0.3):
    for shape in SEALS[name]:
        g.prism(g.k, "Accent", f, ccw([(x * size, y * size) for x, y in shape]), h + 0.1, -0.1)


def barding(g, stations, point, name, seed, windows=True):
    """One plate of the horse's armor over the light: a seal of gold on its face and windows in its cheeks."""
    place = g.hull(SWEEP, stations, point=point, thick=0.8, deep=0.3)
    s0, s1 = stations[0][0], stations[-1][0]
    mid, long = (s0 + s1) / 2, s1 - s0
    w = number(stations, mid)[0]
    f = place(mid - point * 0.2, 2)
    g.rimmed(g.k, f, fine(ccw([(-long / 2 + 0.2, 0), (-long / 2 + 1.0, -w * 0.38), (long / 2 - 0.8, -w * 0.38), (long / 2 - 0.8, w * 0.38), (-long / 2 + 1.0, w * 0.38)]), 3.5), 0.0, 0.2, 0.22, deep=False)
    seal(g, f, name, min(1.25, w * 0.34))
    for x, y in ((-long / 2 + 1.3, -w * 0.3), (-long / 2 + 1.3, w * 0.3), (long / 2 - 1.2, -w * 0.28), (long / 2 - 1.2, w * 0.28)):
        g.nut(f, x, y, 0.0, 0.17)
    for i in (1, 3):
        c = place(mid, i)
        if windows:
            h = w * 0.28
            g.window(c, [(-long * 0.36, -h * 0.55), (long * 0.28, -h * 0.55), (long * 0.36, 0), (long * 0.28, h * 0.62), (-long * 0.3, h * 0.62)], 0.0, seed=seed + i)
        for x in (-long / 2 + 0.55, long / 2 - 0.55):
            g.nut(c, x, 0, 0.0, 0.18, "Detail")
    for i in (0, 4):
        c = place(mid, i)
        for x in (-0.36, -0.12, 0.12, 0.36):
            g.nut(c, x * long, 0, 0.0, 0.15, "Accent")


# How far from the poll to the muzzle, half width, and the heights of its underside, its cheek, its temple and its brow.
SKULL = [
    (0.0, 1.3, 0.3, 0.9, 1.7, 2.1), (0.08, 2.05, 0.0, 1.0, 2.4, 2.95), (0.22, 2.45, -0.3, 1.2, 2.75, 3.4), (0.37, 2.95, -0.4, 1.5, 2.6, 3.25),
    (0.47, 2.1, -0.4, 1.2, 2.3, 3.05), (0.64, 1.55, -0.2, 1.0, 1.95, 2.65), (0.82, 1.3, -0.1, 0.9, 1.55, 2.15), (0.93, 1.6, 0.1, 0.9, 1.45, 1.85), (1.0, 1.05, 0.4, 0.8, 1.15, 1.35),
]


def skull(g, top, long, lift):
    """The skull of the pale horse, its muzzle down the shin, in a black bridle with gold buckles."""
    k, o = g.k, g.o

    def at(q, y, n):
        return SWEEP(top - q * long, lift + n, y)

    def ring_(q, grow=0.0):
        w, low, cheek, temple, brow = number(SKULL, q)
        pts = [(-w * 0.55, low), (-w, cheek), (-w * 0.82, temple), (-w * 0.3, brow), (w * 0.3, brow), (w * 0.82, temple), (w, cheek), (w * 0.55, low)]
        return [(y + math.copysign(grow, y), n + (grow if n > cheek - 0.01 else 0)) for y, n in pts]

    def skin(q, y, lift_=0.0):
        """A point on top of the skull."""
        w, low, cheek, temple, brow = number(SKULL, q)
        return at(q, y, number([(0, brow), (w * 0.3, brow), (w * 0.82, temple), (w, cheek)], abs(y))[0] + lift_)

    axes = lambda q: SWEEP.axes(top - q * long)
    k.loft("Secondary", FLAT, [[tuple(at(q[0], y, n)) for y, n in ring_(q[0])] for q in SKULL])
    for s in (-1, 1):
        # The jaw, deep at its angle and thin at the chin.
        jaw = [(0.08, 0.7, 0.3), (0.14, 0.2, -1.5), (0.3, -0.2, -1.9), (0.5, -0.3, -1.3), (0.95, 0.2, -0.45)]
        k.loft("Secondary", FLAT, [[tuple(at(q, s * y, n)) for y, n in ((w - 0.55, up), (w, up), (w * 0.94, low), (w * 0.94 - 0.45, low))] for q, up, low in jaw for w in (number([(0, 1.9), (0.3, 2.2), (0.5, 1.75), (0.8, 1.2), (1, 1.05)], q)[0],)])
        # The eye: a black hollow under a sharp brow, with the light far inside it.
        c, a, b = at(0.355, s * 2.72, 2.1), at(0.25, s * 2.5, 2.1), at(0.45, s * 2.3, 1.85)
        out = (at(0.36, s * 2.9, 2.3) - at(0.36, s * 1.9, 1.7)).normalized()
        f = face(c, (b - a), out.cross(b - a), out)
        up = 1 if (f.to_3x3() @ V((0, 1, 0))).dot(at(0.36, 0, 3) - at(0.36, 0, 0)) > 0 else -1
        ahead = 1 if (f.to_3x3() @ V((1, 0, 0))).dot(b - a) > 0 else -1
        eye = [(-1.25, 0.1), (-0.5, -0.8), (0.7, -0.65), (1.35, 0.4), (0.25, 0.85), (-0.8, 0.75)]
        eye = ccw([(x * ahead, y * up) for x, y in eye])
        g.prism(k, "Hardware", f, eye, 0.5, -0.25)
        with g.tint(HOT):
            g.prism(k, "Glow", f, [(x * 0.5, y * 0.42) for x, y in eye], 0.62, -0.2)
        g.rimmed(k, f, inset(eye, -0.24), 0.1, 0.3, 0.32, "Secondary")
        # The brow and the cheekbone, and the hollow of the temple behind them.
        pipe(k, "Secondary", [skin(0.09, s * 1.5, 0.05), skin(0.22, s * 1.95, 0.12), at(0.33, s * 2.6, 3.0), at(0.46, s * 1.75, 2.75), skin(0.62, s * 1.2, 0.0)], lambda t: 0.36 - 0.14 * t, 4, 1)
        pipe(k, "Secondary", [at(0.09, s * 1.95, 1.0), at(0.3, s * 2.65, 0.95), at(0.5, s * 1.98, 1.1), at(0.68, s * 1.45, 0.95)], lambda t: 0.36 - 0.12 * t, 4, 1)
        k.loft("Hardware", FLAT, [[tuple(at(q, s * (y + d), n + d * 0.35)) for q, y, n in ((0.09, 1.95, 1.95), (0.16, 2.2, 2.35), (0.235, 2.42, 1.95), (0.16, 2.3, 1.45))] for d in (-0.3, 0.12)])
        # The nose.
        k.loft("Hardware", FLAT, [[tuple(at(q, s * y, n + d)) for q, y, n in ((0.74, 0.42, 2.45), (0.84, 0.9, 1.86), (0.95, 0.75, 1.62), (0.9, 0.24, 1.9))] for d in (-0.3, 0.14)])
        # Teeth, and the line of the mouth.
        for i in range(4):
            q = 0.72 + i * 0.075
            g.prism(k, "Secondary", face(at(q, s * number([(0.7, 1.32), (1, 1.2)], q)[0], 0.2), axes(q)[1], axes(q)[2], Yv * s), rect(0.5, 0.85), 0.28)
        # Cracks and sutures in the bone.
        for line in (((0.03, 0.2), (0.07, 0.6), (0.11, 0.45)), ((0.37, 0.85), (0.42, 0.55), (0.47, 0.7), (0.53, 0.4)), ((0.63, 0.55), (0.67, 0.35), (0.72, 0.5))):
            pipe(o, "Hardware", [skin(q, s * y, 0.02) for q, y in line], lambda t: 0.075 - 0.05 * t, 4, 1)
        for q, y in ((0.51, 1.25), (0.665, 1.05), (0.7, 1.05)):
            c = skin(q, s * y)
            g.husk(o, "Hardware", c, c + axes(q)[2] * 0.06 + Yv * s * 0.05, [(0, 0.17), (1, 0.15)], 8, end=True)
    # The bridle: a band across the brow and one across the nose, a cheek strap, gold rings where they meet and the fifth seal.
    for q in (0.145, 0.6):
        for ch, a, grow in (("Hardware", 0.36, 0.16), ("Accent", 0.16, 0.26)):
            k.loft(ch, FLAT, [[tuple(at(q + x / long, y, n)) for y, n in [*ring_(q, grow)[1:7], *ring_(q, -0.1)[6:0:-1]]] for x in (-a, a)])
    for s in (-1, 1):
        strap = [at(0.145, s * 2.42, 1.3), at(0.36, s * 3.15, 0.85), at(0.6, s * 1.92, 1.1)]
        pipe(k, "Hardware", strap, 0.27, 4, 1)
        for e in (strap[0], strap[2]):
            spun(k, "Accent", e - Yv * s * 0.1, e + Yv * s * 0.42, [(0, 0.66), (1, 0.5)], 7)
            g.bolt(e + Yv * s * 0.42, Yv * s, 0.24, "Hardware")
    _, d, u, _ = axes(0.25)
    f = face(at(0.25, 0, 3.36), d, Yv, u)
    star = [(1.7, 0), (0.45, 0.42), (0, 0.95), (-0.45, 0.42), (-1.7, 0), (-0.45, -0.42), (0, -0.95), (0.45, -0.42)]
    g.prism(k, "Accent", f, ccw(star), 0.4, -0.15)
    with g.tint(HOT):
        g.prism(k, "Glow", f, ccw([(x * 0.5, y * 0.5) for x, y in star]), 0.52, -0.15)


def reaper(g):
    """The end of the scythe over the thigh: a black blade with a honed edge of bone, a gold collar and a slit of light."""
    k, o = g.k, g.o
    a = END - 9.4
    line = [(a, 1.75, 1.7, -1.7), (a + 2.4, 1.35, 1.75, -1.5), (a + 5.6, 0.8, 1.15, -0.95), (END, 0.1, 0.06, -0.06)]
    k.loft("Primary", FLAT, [[tuple(SWEEP(s, n, y)) for y, n in ((0, up), (w, up * 0.35), (w * 0.8, low * 0.4), (-w * 0.8, low * 0.4), (-w, up * 0.35))] for s, w, up, low in line])
    k.loft("Secondary", FLAT, [[tuple(SWEEP(s, n, y)) for y, n in ((w * 0.62, low * 0.3), (0, low * 1.35 - 0.2), (-w * 0.62, low * 0.3))] for s, w, up, low in line])
    # Rings of growth across the bone, as on the horn of a ram.
    for s in (a + 1.75, a + 4.75, a + 6.4):
        w, _, low = number(line, s)
        edge = [(w * 0.62, low * 0.32), (w * 0.33, low * 0.86), (0, low * 1.35 - 0.2)]
        edge += [(-y, n) for y, n in edge[-2::-1]]
        out = lambda q: [tuple(SWEEP(s + x, n - lift * 0.8, y + math.copysign(lift, y) * (abs(y) > 0.01))) for x, lift in (q,) for y, n in edge]
        k.loft("Secondary", FLAT, [out((x, lift)) for x, lift in ((-0.42, -0.06), (-0.26, 0.24), (0.26, 0.24), (0.42, -0.06))])
    for s in (-1, 1):
        pipe(k, "Accent", [SWEEP(q, up * 0.35, s * w) for q, w, up, low in line], lambda t: 0.2 - 0.1 * t, 4, 1)
    pipe(k, "Accent", [SWEEP(q, up, 0) for q, w, up, low in line], lambda t: 0.26 - 0.16 * t, 4, 1)
    for s, grow in ((a + 0.2, 1.0), (a + 3.2, 0.72)):
        cut = [(2.05, 0.8), (0.9, 2.0), (-0.9, 2.0), (-2.05, 0.8), (-1.5, -1.0), (0, -2.35), (1.5, -1.0)]
        k.loft("Hardware", FLAT, [[tuple(SWEEP(s + x, n * grow, y * grow)) for y, n in cut] for x in (-0.5, 0.5)])
        k.loft("Accent", FLAT, [[tuple(SWEEP(s + x, n * grow * 1.08, y * grow * 1.08)) for y, n in cut] for x in (-0.22, 0.22)])


def pale_sword(g):
    """The thin blade in front of the shin: bone, honed in front, with a black back, gold bands and a slit of light."""
    k, o = g.k, g.o
    # height, back, front, half as thick
    line = [(-9.6, 13.4, 15.2, 0.55), (-7.2, 13.3, 16.1, 0.7), (-2.6, 13.3, 16.4, 0.72), (3.2, 13.4, 15.8, 0.6), (7.4, 13.8, 15.1, 0.42), (11.2, 14.45, 14.6, 0.08)]
    mid = lambda b, f: b + (f - b) * 0.45
    k.loft("Secondary", FLAT, [[(f, 0, z), (mid(b, f), t, z), (mid(b, f) - 0.3, t, z), (mid(b, f) - 0.3, -t, z), (mid(b, f), -t, z)] for z, b, f, t in line])
    k.loft("Primary", FLAT, [[(mid(b, f) - 0.1, t + 0.16, z), (b, t * 0.6, z), (b, -t * 0.6, z), (mid(b, f) - 0.1, -t - 0.16, z)] for z, b, f, t in line[:-1]] + [[(14.55, 0.1, 10.9), (14.4, 0.06, 10.9), (14.4, -0.06, 10.9), (14.55, -0.1, 10.9)]])
    for s in (-1, 1):
        pipe(k, "Accent", [(mid(b, f) - 0.05, s * (t + 0.14), z) for z, b, f, t in line[:-1]] + [(14.55, s * 0.12, 10.8)], 0.15, 4, 1)
    for z in (-7.6, -4.4, -1.2, 2.0, 5.0):
        b, f, t = number(line, z)
        g.prism(k, "Accent", Matrix.Translation((0, 0, z)), ccw([(f + 0.12, 0), (mid(b, f), t + 0.3), (b - 0.18, t * 0.6 + 0.25), (b - 0.18, -t * 0.6 - 0.25), (mid(b, f), -t - 0.3)]), 0.55)
        for s in (-1, 1):
            g.bolt((mid(b, f) - 0.5, s * (t + 0.22), z + 0.28), Yv * s, 0.18, "Detail")
    # What holds it: a socket on the collar of the ankle and two arms on the plates of the shin.
    k.loft("Hardware", FLAT, [[(x, y, z) for x, y in box(11.6, -1.1, 15.6, 1.1, 0.4)] for z in (-10.9, -9.3)])
    k.loft("Accent", FLAT, [[(x, y, z) for x, y in box(12.6, -1.35, 15.85, 1.35, 0.4)] for z in (-10.4, -9.8)])
    for s in (-1, 1):
        for x in (13.4, 14.9):
            g.bolt((x, s * 1.12, -9.65), Yv * s, 0.24, "Detail")
    for z, s in ((-3.0, 6.6), (3.0, 13.0)):
        a, b = SWEEP(s, 2.0), V((13.2, 0, z))
        g.bar(a, b, 0.42)


def shin(g):
    g.barrel(KNEE, 2.8, 3.95)
    inside(g, lambda at: blend([SICK, PALE, HOT], 0.5 + noise.noise(at)))
    blade_of_light(g)
    for s, grow in RIBS:
        claw_ring(g, s, grow)
    for s, t in ((8.1, 15.2), (17.4, 6.8)):
        bracket(g, on(t, 0.6), SWEEP(s, -2.0) - on(t, 0.6), (SWEEP(s, -2.0) - on(t, 0.6)).length, (0.6, 1.0))
    bracket(g, KNEE, SWEEP(25.5, -1.6) - KNEE, (SWEEP(25.5, -1.6) - KNEE).length, (1.2, 1.9))
    barding(g, [(1.6, 3.2, 1.7, 1.2), (4.6, 3.5, 1.8, 1.4), (7.3, 3.2, 1.7, 1.3)], 0.7, "scales", 11)
    barding(g, [(8.9, 4.0, 2.0, 1.5), (12.8, 4.2, 2.1, 1.7), (16.7, 3.8, 1.9, 1.7)], 0.9, "sword", 21)
    # The plate that the skull lies on.
    place = g.hull(SWEEP, [(18.1, 3.9, 1.5, 1.2), (23.0, 4.3, 1.6, 1.3), (28.0, 3.9, 1.5, 1.4)], point=0.6, thick=0.6)
    for i in (1, 3):
        for s in (20.4, 25.6):
            g.window(place(s, i, 0.42), [(-1.9, -0.5), (1.5, -0.5), (2.0, 0), (1.5, 0.5), (-1.9, 0.5)], 0.0, seed=round(s) + i)
        for s in (18.7, 23.0, 27.4):
            g.nut(place(s, i, 0.42), 0, 0, 0, 0.24)
    skull(g, 28.9, 11.2, 2.4)
    barding(g, [(29.4, 3.5, 1.9, 1.7), (32.6, 3.3, 1.9, 1.6), (36.2, 2.5, 1.6, 1.3)], 0.6, "crown", 31)
    reaper(g)
    pale_sword(g)
    collar(g)


def collar(g):
    """The black collar above the ankle, with gold edges and a window on each side."""
    k = g.k
    a, d = V((12.35, 0, -9.7)), V((0.36, 0, -1)).normalized()
    g.husk(k, "Primary", a, a + d * 2.5, [(0, 2.3), (0.1, 2.75), (0.9, 2.75), (1, 2.3)], 8, True, True, TAU / 16)
    for t in (0.25, 1.9):
        g.husk(k, "Accent", a + d * t, a + d * (t + 0.42), [(0, 2.6), (0, 2.96), (1, 2.96), (1, 2.6)], 8, turn=TAU / 16)
    for i in range(8):
        f = along(a, a + d)
        q = f @ Matrix.Rotation(TAU * i / 8, 4, "Z")
        out = q.to_3x3() @ V((1, 0, 0))
        c = q @ V((2.54, 0, 1.28))
        w = face(c, d, out.cross(d), out)
        if i % 2:
            g.window(w, rect(0.75, 1.25), 0.0, seed=i, sparks=2)
        else:
            g.bolt(c, out, 0.42, "Accent", k)


# ---------------------------------------------------------------- the thigh


def cheek(g, s):
    """The side of the thigh: a long black blade with a honed edge that grips the knee, and its tip stands over it."""
    k, o = g.k, g.o
    y = 4.15
    f = face(by(0, 0, s * y), WAY, RISE, Yv * s)
    m = 1 if (f.to_3x3() @ V((1, 0, 0))).dot(WAY) > 0 else -1
    turn = lambda pts: ccw([(a * m, b) for a, b in pts])
    shape = [(2.6, -2.7), (5.2, -2.5), (9.0, -1.6), (14.5, -1.4), (17.6, -2.6), (20.4, -2.6), (22.2, -0.6), (21.9, 1.6), (20.6, 2.9), (21.9, 5.6), (18.4, 4.5), (13.0, 3.4), (7.0, 2.3), (2.8, 1.3), (1.6, 0.0), (1.6, -1.6)]
    g.trimmed(f, turn(shape), 0.75, 0.16, c=0.18)
    # The honed edge of bone on its back.
    edge = [(4.2, 1.85), (8.0, 2.75), (13.0, 3.7), (18.2, 4.8), (22.3, 6.2)]
    k.loft("Secondary", f, [[(a * m, b - 0.35 * q, 0.1), (a * m, b + 0.62 * q, 0.38), (a * m, b - 0.35 * q, 0.66)] for (a, b), q in zip(edge, (0.5, 1, 1, 1, 0.1))])
    for t in (6.4, 10.6, 15.0):
        b = number(edge, t)[0]
        g.prism(k, "Accent", f, turn([(t - 0.35, b - 0.45), (t + 0.35, b - 0.4), (t + 0.35, b + 0.78), (t - 0.35, b + 0.74)]), 0.85, -0.05)
    g.window(moved(f, 0, 0, 0.75), turn([(17.0, 3.1), (18.6, 3.05), (20.2, 3.5), (20.8, 4.7), (18.6, 3.95)]), 0.0, seed=47, sparks=2)
    # A second plate with windows, a vent and the mark of the fourth rider.
    top = moved(f, 0, 0, 0.72)
    second = [(5.4, -1.5), (9.2, -0.7), (15.4, -0.5), (16.3, 1.0), (15.6, 2.9), (9.0, 1.6), (6.2, 1.05), (5.2, -0.1)]
    g.trimmed(top, turn(second), 0.42, 0.13, flat=True)
    up = moved(top, 0, 0, 0.42)
    g.window(up, turn([(5.9, -0.95), (8.5, -0.45), (9.0, 0.25), (8.5, 1.05), (6.45, 0.65), (5.8, -0.1)]), 0.0, seed=41)
    seal(g, moved(up, 11.4 * m, 0.72, 0.0) @ (FLAT if m > 0 else Matrix.Rotation(math.pi, 4, "Z")), "scythe", 0.76, 0.28)
    g.window(up, turn([(13.8, 0.0), (15.1, 0.05), (15.6, 1.0), (15.2, 2.2), (13.8, 1.9)]), 0.0, seed=43, sparks=3)
    for a, b in ((9.5, -0.35), (9.6, 1.35), (13.1, 2.0), (13.1, -0.2)):
        g.nut(up, a * m, b, 0.0, 0.16)
    g.trace(top, [(5.6 * m, 1.45), (9.0 * m, 2.1), (15.8 * m, 3.4)], 0.0)
    g.trace(top, [(5.6 * m, -2.0), (9.2 * m, -1.15), (14.6 * m, -0.95)], 0.0)
    # The hub of the hip, and a horseshoe around the hub of the knee.
    e = by(3.3, -1.1, s * (y + 0.72))
    g.eye(e, s, 1.75)
    e = by(LONG, 0, s * (y + 0.72))
    g.eye(e, s, 2.15)
    shoe, inner = [], []
    for i in range(11):
        a = math.radians(-60 + 300 * i / 10)
        bulge = 1.0 + 0.05 * math.cos(2 * a)
        shoe.append((math.cos(a) * 3.0 * bulge, math.sin(a) * 3.0 * bulge))
        inner.append((math.cos(a) * 2.1 * bulge, math.sin(a) * 2.1 * bulge))
    at = moved(f, LONG * m, 0, 0.7)
    rows = [[(x, z, h) for x, z in shoe + inner[::-1]] for h in (0, 0.42)]
    k.loft("Secondary", at, rows)
    for i in range(8):
        a = math.radians(-45 + 270 * i / 7)
        k.slab("Hardware", moved(at, math.cos(a) * 2.58, math.sin(a) * 2.58, 0.4, a), rect(0.3, 0.6), 0.14, 0.0)


def thigh(g):
    k, o = g.k, g.o
    mount(g)
    g.barrel(by(3.3, -1.1), 2.5, 4.0)
    bone(g, by(2.6), by(LONG - 2.9), 1.6, 1.3)
    under_thigh(g)
    for s in (-1, 1):
        cheek(g, s)
        for t in (8.0, 14.6):
            g.bar(by(t, 0.2, s * 1.2), by(t, 0.2, s * 4.3), 0.7)
    # The light between the two blades, under three black plates.
    line = Line([by(0, 0.3), by(LONG, 1.9)], side=(0, -1, 0))
    with g.tint(sickle):
        k.loft("Glow", FLAT, [[tuple(line(t, n * q, y * q)) for y, n in ((0, 1.6), (2.4, 0.9), (2.6, -0.6), (-2.6, -0.6), (-2.4, 0.9))] for t, q in ((4.6, 0.7), (6.0, 1.0), (10.5, 1.02), (15.4, 1.0), (16.2, 0.8))])
    for i, (t0, t1) in enumerate(((4.4, 7.7), (8.6, 11.9), (12.8, 16.0))):
        place = g.hull(line, [(t0, 3.6, 1.9, 0.5 + 0.2 * i), ((t0 + t1) / 2, 3.65, 2.0, 0.6 + 0.2 * i), (t1, 3.6, 1.9, 0.6 + 0.2 * i)], point=-0.5, back=0.5, thick=0.5)
        mid = (t0 + t1) / 2 + 0.25
        f = place(mid, 2)
        if i == 1:
            g.vent(moved(f, 0, 0, 0, math.pi / 2), 2.4, 2.0, 3)
        else:
            g.window(f, [(-0.8, -1.1), (0.7, -1.1), (1.1, 0), (0.7, 1.1), (-0.8, 1.1), (-0.4, 0)], 0.0, seed=51 + i)
        for j in (1, 3):
            g.trace(place(mid, j), [(-1.0, -0.3), (0.0, 0.3), (1.0, -0.3)], 0.0)
            g.nut(place(mid, j), 0, -0.45, 0, 0.18)


# ---------------------------------------------------------------- the foot


def foot(g):
    """One long talon: a spike of bone in four black petals, with the light in the slits between them."""
    k, o = g.k, g.o
    g.barrel(ANKLE, 1.95, 2.6)
    for s in (-1, 1):
        g.eye(ANKLE + Yv * s * 2.6, s, 1.75)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    at = lambda t, a=0.0, r=0.0: ANKLE + d * t + (out * math.cos(a) + Yv * math.sin(a)) * r
    long = (TIP - ANKLE).length
    # The hoof: a black collar with gold edges.
    g.husk(k, "Hardware", at(1.0), at(1.9), [(0, 1.5), (1, 2.1)], 8, True)
    g.husk(k, "Primary", at(1.8), at(3.3), [(0, 1.7), (0.1, 2.15), (1, 2.45), (1, 1.5)], 8, True)
    for t, r in ((1.72, 2.32), (2.98, 2.58)):
        g.husk(k, "Accent", at(t), at(t + 0.38), [(0, r - 0.4), (0, r), (1, r + 0.06), (1, r - 0.4)], 8)
    with g.tint(lambda p: blend([HOT, PALE, SICK], (p - at(3.0)).length / 4.5)):
        spun(k, "Glow", at(2.9), at(long - 1.9), [(0, 1.5), (0.3, 1.2), (1, 0.45)], 8)
    spun(k, "Secondary", at(long - 4.0), at(long + 0.02), [(0, 0.6), (0.5, 0.9), (1, 0.05)], 4)
    for i in range(4):
        a = TAU * i / 4
        line = Line([at(3.0, a, 1.4), at(4.2, a, 1.2), at(5.6, a, 0.75), at(long - 1.5, a, 0.36)], out=out * math.cos(a) + Yv * math.sin(a))
        L = line.long
        g.hull(line, [(0.0, 1.25, 0.8, 0.1), (1.4, 1.05, 0.75, 0.1), (3.0, 0.66, 0.5, 0.0), (L, 0.1, 0.15, 0.0)], [(-1, -0.1), (0, 1), (1, -0.1)], thick=0.3, lip=0.2)
        pipe(k, "Accent", [line(t, h, 0) for t, h in ((0.1, 0.92), (1.4, 0.87), (3.0, 0.52), (L, 0.2))], 0.14, 4, 1)
        g.bolt(at(2.55, a, 2.2), out * math.cos(a) + Yv * math.sin(a), 0.36, "Accent", k)
        b = a + TAU / 8
        g.bolt(at(2.55, b, 2.25), out * math.cos(b) + Yv * math.sin(b), 0.2)


def make(name, paints, meshes, thigh_, shin_, foot_):
    b = Remake(name, (40, 18, 43), paints, meshes)
    b.shine = dict(Primary=(0.6, 0.35), Secondary=(0.3, 0.5), Accent=(0.9, 0.28), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    b.main.bevel = 0
    TINTS.clear()
    TREE[0] = None
    for (node, _), build_, at in zip(LIMBS, (thigh_, shin_, foot_), (by(3.3, -1.1), KNEE, ANKLE)):
        g = Limb(b, node)
        g.anchor(at)
        build_(g)
    return b


def build():
    return make("ForbiddenQuadLeg", PAINTS, MESHES, thigh, shin, foot)
