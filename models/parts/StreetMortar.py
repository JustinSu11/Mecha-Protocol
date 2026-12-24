"""Fence Hopper: a garage-built cobalt mortar between two drilled fork cheeks on a round foot, a slanted clip of shells on its side.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.mortar import pipe as leaning
from kit.remake import *  # noqa: F403
from kit.tier_street import STREET, V, look3, twin

GRADE = "Street"
PAINTS = dict(STREET, Detail="#c2c8d0", Ivory="#eceef0", Gold="#646a73")
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Ivory", "Secondary"))],
    "Accent": [("*", ("Copper", "Red", "Foam"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Gold"))],
}
PLAIN = 9000
M = leaning("Quick fuse")  # the pipe drawn lying flat: the mouth at y = 0, +z to the back of the mortar
FLOOR = -8.5
HOLE = 2.15


def S(back, x=0.0, z=0.0):
    """A place on the leaning pipe, `back` studs behind its mouth."""
    return M @ V(x, -back, z)


def ev(d):
    return V(math.cos(math.radians(d)), 0, math.sin(math.radians(d)))


class Rig:
    """What the three street mortars share: clean low shapes, all kept whole in the game model."""

    def __init__(self, name):
        self.b = Remake(name, (16, 20, 20), PAINTS, MESHES)
        look3(self.b)
        self.p = self.b.node("keep", soft=0)
        self.p.bevel = 0
        self.p.slab = self.slab

    # ---- plates, rods, bolts

    def slab(self, ch, place, outline, depth, chamfer=0.09, both=False):
        """A thick plate with one cut edge: two rings."""
        pts = [Vector((x, y)) for x, y in outline]
        mid = sum(pts, Vector((0, 0))) / len(pts)
        small = min(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(2))
        k = max(1 - 2 * min(chamfer * 1.6, small * 0.15) / max(small, 0.01), 0.8)
        top = [mid + (p - mid) * k for p in pts]
        self.p.loft(ch, place, [[(p.x, p.y, 0) for p in pts], [(p.x, p.y, depth) for p in top]])

    def block(self, ch, f, w, h, th, cut=0.3):
        self.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3)), th)

    def rod(self, ch, a, b, prof, sides=8):
        """A round piece from a to b: (share of the length, radius)."""
        a, b = Vector(a), Vector(b)
        f, long = along(a, b), (b - a).length
        self.p.loft(ch, f, [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, t * long) for i in range(sides)] for t, r in prof])

    def bolt(self, at, n, r=0.3):
        """SIGNATURE. A flush bolt: a chrome washer with a dark socket."""
        a, n = Vector(at), Vector(n).normalized()
        f = along(a - n * 0.1, a + n * 0.26)
        for ch, k0, k1, h0, h1, sides in (("Detail", 1.0, 0.82, 0.0, 0.28, 5), ("Hardware", 0.52, 0.44, 0.24, 0.38, 4)):
            bm = self.p.mesh[ch]
            low, top = [[bm.verts.new(f @ Vector((math.cos(TAU * i / sides) * r * k, math.sin(TAU * i / sides) * r * k, h))) for i in range(sides)] for k, h in ((k0, h0), (k1, h1))]
            for i in range(sides):
                bm.faces.new((low[i], low[(i + 1) % sides], top[(i + 1) % sides], top[i]))
            bm.faces.new(top)

    def ring(self, ch, y0, y1, ri, ro, x=0.0, z=0.0, c=0.14, sides=16, place=None):
        """A thick ring around a line along y."""
        c = min(c, (y1 - y0) * 0.35)
        prof = [(y0, ri), (y0, ro - c), (y0 + c, ro), (y1 - c, ro), (y1, ro - c), (y1, ri)]
        if c <= 0.1:
            prof = [(y0, ri), (y0, ro), (y1, ro), (y1, ri)]
        tube(self.p, ch, prof, sides, (place or FLAT) @ Matrix.Translation((x, 0, z)))

    # ---- the signature pieces

    def vband(self, y, r, x=0.0, z=0.0, at=90, wide=0.8, sides=14):
        """SIGNATURE. A V-band clamp around a pipe along y: two chrome flanges and the T-bolt at the angle `at`."""
        h = wide / 2
        prof = [(y - h, r - 0.05), (y - h, r + 0.18), (y - h * 0.35, r + 0.36), (y, r + 0.16), (y + h * 0.35, r + 0.36), (y + h, r + 0.18), (y + h, r - 0.05)]
        tube(self.p, "Detail", prof, sides, Matrix.Translation((x, 0, z)))
        u = ev(at)
        side = V(-u.z, 0, u.x)
        c = V(x, y, z) + u * (r + 0.5)
        for e in (-1, 1):
            self.rod("Gold", c + side * e * 0.25 - u * 0.25, c + side * e * 0.75 - u * 0.25, [(0, 0.34), (1, 0.3)], 6)
        self.rod("Hardware", c - side * 1.05 - u * 0.2, c + side * 1.05 - u * 0.2, [(0, 0.17), (1, 0.17)], 6)

    def mouth(self, inner=2.6, steel=True):
        """The end of the pipe: heat tint, a rolled chrome lip and a deep black bore. Drawn flat, the mouth at y = 0."""
        self.ring("Copper", -1.9, -1.3, HOLE, 2.98, c=0.05)
        self.ring("Foam", -1.3, -0.85, HOLE, 2.96, c=0.05)
        self.ring("Detail", -0.85, 0.0, HOLE + 0.05, 3.25, c=0.25)
        self.ring("Hardware", -6.2, -0.1, HOLE - 0.14, HOLE + 0.08, c=0.02)
        self.rod("Hardware", (0, -6.5, 0), (0, -6.0, 0), [(0, HOLE + 0.05), (1, HOLE + 0.05)], 16)

    def coilover(self, a, b, R=1.0, turns=None, sides=5, per=8):
        """SIGNATURE. A coil-over: dark body, chrome rod, white spring, red adjuster, eyes on both ends."""
        a, b = Vector(a), Vector(b)
        d, long = (b - a).normalized(), (b - a).length
        at = lambda k: a + d * long * k
        self.rod("Hardware", a, at(0.55), [(0, R * 0.55), (1, R * 0.55)], 10)
        self.rod("Detail", at(0.5), b, [(0, R * 0.36), (1, R * 0.36)], 8)
        coil(self.p, "Ivory", at(0.17), at(0.83), R * 0.98, turns or max(4, int(long * 0.62 / (R * 0.85))), R * 0.22, sides, per)
        for k, ch in ((0.14, "Red"), (0.86, "Detail")):
            self.rod(ch, at(k) - d * 0.25, at(k) + d * 0.25, [(0, R * 1.0), (0.2, R * 1.32), (0.8, R * 1.32), (1, R * 1.0)], 14)
        side = d.cross(V(0, 1, 0) if abs(d.y) < 0.9 else V(1, 0, 0)).normalized()
        for e in (a, b):
            self.rod("Detail", e - side * R * 0.75, e + side * R * 0.75, [(0, R * 0.45), (0.2, R * 0.66), (0.8, R * 0.66), (1, R * 0.45)], 10)
            for s in (1, -1):
                self.bolt(e + side * s * R * 0.72, side * s, R * 0.36)

    def pipe(self, pts, r=0.55, tip=1.6, every=2.6):
        """SIGNATURE. A polished pipe with clamps, a flange at its start and a heat-tinted end."""
        path = pipe(self.p, "Detail", pts, r, 7, 2)
        run = 0.0
        for a, c in zip(path, path[1:]):
            run += (c - a).length
            if run >= every:
                run = 0.0
                d = (c - a).normalized()
                self.rod("Gold", c - d * 0.3, c + d * 0.3, [(0, r * 1.3), (1, r * 1.3)], 8)
        d = (path[1] - path[0]).normalized()
        self.rod("Gold", path[0] - d * 0.1, path[0] + d * 0.4, [(0, r * 1.8), (1, r * 1.55)], 8)
        d = (path[-1] - path[-2]).normalized()
        e = path[-1]
        for k0, k1, ch in ((0.0, 0.4, "Copper"), (0.4, 0.62, "Foam"), (0.62, 1.0, "Detail")):
            self.rod(ch, e + d * tip * k0 - d * 0.05, e + d * tip * k1, [(0, r * 1.06), (1, r * 1.06)], 8)
        self.rod("Detail", e + d * (tip - 0.15), e + d * (tip + 0.2), [(0, r * 1.32), (1, r * 1.2)], 8)
        self.rod("Hardware", e + d * (tip + 0.1), e + d * (tip + 0.35), [(0, r * 0.82), (1, r * 0.8)], 8)

    def hose(self, pts, r=0.3):
        """SIGNATURE. A hose with a red fitting on one end and a violet one on the other, and a sleeve between."""
        path = pipe(self.p, "Hardware", pts, r, 6, 3)
        for e, d, ch in ((path[0], path[1] - path[0], "Red"), (path[-1], path[-2] - path[-1], "Foam")):
            d = d.normalized()
            self.rod(ch, e - d * 0.1, e + d * r * 2.2, [(0, r * 1.8), (1, r * 1.65)], 6)
            self.rod("Detail", e + d * r * 2.1, e + d * r * 3.4, [(0, r * 1.45), (1, r * 1.3)], 6)
        i = len(path) // 2
        d = (path[i + 1] - path[i - 1]).normalized()
        self.rod("Detail", path[i] - d * 0.3, path[i] + d * 0.3, [(0, r * 1.55), (1, r * 1.55)], 6)

    def vent(self, f, w, h, n=3, ch="Primary"):
        """SIGNATURE. A louvred cover on the frame f, whose slots run along its x."""
        self.block(ch, f, w, h, 0.34, min(w, h) * 0.16)
        step = (h - 0.7) / n
        for i in range(n):
            y = -h / 2 + 0.35 + step * (i + 0.5)
            self.block("Hardware", f @ Matrix.Translation((0, y - step * 0.12, 0.26)), w - 1.0, step * 0.5, 0.18, 0.1)
            self.block(ch, f @ Matrix.Translation((0, y + step * 0.22, 0.3)), w - 0.8, step * 0.3, 0.3, 0.1)

    def holes(self, f, spots, r, z):
        """SIGNATURE. Drilled holes: a chrome dimple ring with a dark floor, on a face `z` above the frame."""
        n = f.to_3x3() @ V(0, 0, 1)
        for x, y in spots:
            o = f @ V(x, y, z)
            self.rod("Detail", o - n * 0.1, o + n * 0.14, [(0, r * 1.35), (1, r * 1.15)], 8)
            self.rod("Hardware", o, o + n * 0.3, [(0, r * 0.82), (1, r * 0.75)], 8)

    def stripe(self, f, x0, x1, y0, y1, z, w=0.42, gap=0.3):
        """SIGNATURE. The twin white stripe from (x0, y0) to (x1, y1) on a face `z` above the frame."""
        a, b = Vector((x0, y0)), Vector((x1, y1))
        d = (b - a).normalized()
        u = Vector((-d.y, d.x))
        for s in (1, -1):
            off = u * s * (gap + w) / 2
            pts = [a + off - u * w / 2, b + off - u * w / 2, b + off + u * w / 2, a + off + u * w / 2]
            self.p.loft("Ivory", f, [[(p.x, p.y, z - 0.08) for p in pts], [(p.x, p.y, z + 0.17) for p in pts]])

    def shell(self, a, b, r, body="Ivory", nose="Primary", clean=False):
        """A finned mortar bomb from its tail a to its nose b. `clean`: one grey tail, and the body ends in a flat ring."""
        a, b = Vector(a), Vector(b)
        tail = "Gold" if clean else "Detail"
        self.rod(tail, a, a.lerp(b, 0.34), [(0, r * 0.62), (0.2, r * 0.5), (1, r * 0.52)], 8)
        if clean:
            self.rod(body, a.lerp(b, 0.31), a.lerp(b, 0.7), [(0, r * 0.82), (0.3, r), (1, r)], 10)
            self.rod("Hardware", a.lerp(b, 0.28), a.lerp(b, 0.33), [(0, r * 0.93), (1, r * 0.93)], 10)
        else:
            self.rod(body, a.lerp(b, 0.3), a.lerp(b, 0.7), [(0, r * 0.66), (0.35, r), (1, r)], 10)
        self.rod("Red", a.lerp(b, 0.68), a.lerp(b, 0.76), [(0, r * 1.07), (1, r * 1.07)], 10)
        self.rod(nose, a.lerp(b, 0.75), b, [(0, r), (0.6, r * 0.62), (1, r * 0.2)], 10)
        f, long = along(a, b), (b - a).length
        for i in range(4):
            m = f @ Matrix.Rotation(TAU * i / 4 + TAU / 8, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
            fin = [(r * 0.2, 0), (r * 1.0, 0), (r * 1.0, long * 0.15), (r * 0.2, long * (0.24 if clean else 0.28))]
            self.p.loft("Gold", m, [[(x, y, z) for x, y in fin] for z in (-0.16, 0.16)])

    def foot(self, sides=16, r=7.3, skip=()):
        """The round foot: a dark ring, four cobalt deck covers with the twin stripe, chrome bolts and ribs under it."""
        up = Matrix.Rotation(math.pi / 2, 4, "X")  # turns a ring around y into one around z
        self.ring("Hardware", -10.0, -9.15, 5.3, r, c=0.25, sides=sides, place=up)
        self.rod("Hardware", (0, 0, -9.55), (0, 0, -9.05), [(0, 5.5), (1, 5.5)], sides)
        for i in range(4):
            a0, a1 = 90 * i + 6, 90 * i + 84
            angles = [math.radians(a0 + (a1 - a0) * k / 4) for k in range(5)]
            rings = []
            for z, ro, ri in ((-9.2, r + 0.1, 2.9), (-8.75, r + 0.1, 2.9), (FLOOR, r - 0.3, 3.1)):
                rings.append([(math.cos(a) * ro, math.sin(a) * ro, z) for a in angles] + [(math.cos(a) * ri, math.sin(a) * ri, z) for a in reversed(angles)])
            self.p.loft("Primary", FLAT, rings)
            mid = math.radians(90 * i + 45)
            f = frame((0, 0, FLOOR), (math.cos(mid), math.sin(mid), 0), (-math.sin(mid), math.cos(mid), 0))
            self.stripe(f, 3.4, r - 0.55, 0, 0, 0.0, 0.5, 0.34)
            for d in (a0 + 9, (a0 + a1) / 2 - 18, a1 - 9):
                t = math.radians(d)
                self.bolt((math.cos(t) * (r - 0.85), math.sin(t) * (r - 0.85), FLOOR), (0, 0, 1), 0.34)
        # the hub in the middle
        self.rod("Detail", (0, 0, -9.1), (0, 0, FLOOR + 0.25), [(0, 2.75), (0.7, 2.75), (1, 2.45)], 16)
        self.rod("Hardware", (0, 0, FLOOR), (0, 0, FLOOR + 0.55), [(0, 1.7), (1, 1.5)], 12)
        for i in range(6):
            t = TAU * i / 6 + 0.2
            self.bolt((math.cos(t) * 2.15, math.sin(t) * 2.15, FLOOR + 0.25), (0, 0, 1), 0.27)
        # under it: two crossed steel ribs, a red drain plug and bolts
        self.block("Gold", frame((0, 0, -9.35), (1, 0, 0), (0, -1, 0)), 10.4, 1.1, 0.35)
        self.block("Gold", frame((0, 0, -9.35), (0, 1, 0), (1, 0, 0)), 10.4, 1.1, 0.3)
        self.rod("Detail", (0, 0, -9.5), (0, 0, -9.84), [(0, 1.9), (1, 1.6)], 10)
        self.rod("Red", (0, 0, -9.7), (0, 0, -10.0), [(0, 0.8), (1, 0.75)], 6)
        for i in range(4):
            t = TAU * i / 4 + 0.4
            self.bolt((math.cos(t) * 6.3, math.sin(t) * 6.3, -9.68), (0, 0, -1), 0.36)

    def boss(self, x0, x1, y, z, r):
        """A pivot on the side: a dark drum, a chrome flange with bolts and a capped pin. Grows from x0 to x1."""
        s = 1 if x1 > x0 else -1
        long = abs(x1 - x0)
        a = V(x0, y, z)
        e = V(s, 0, 0)
        self.rod("Hardware", a, a + e * long * 0.55, [(0, r), (1, r)], 12)
        self.rod("Detail", a + e * long * 0.5, a + e * long * 0.75, [(0, r * 1.05), (0.6, r * 1.05), (1, r * 0.9)], 12)
        self.rod("Hardware", a + e * long * 0.72, a + e * long * 0.86, [(0, r * 0.55), (1, r * 0.55)], 12)
        self.rod("Detail", a + e * long * 0.83, a + e * long, [(0, r * 0.45), (1, r * 0.36)], 6)
        for i in range(4):
            t = TAU * i / 4 + 0.5
            self.bolt(a + e * long * 0.74 + V(0, math.cos(t) * r * 0.74, math.sin(t) * r * 0.74), e, r * 0.14)


def build():
    g = Rig("StreetMortar")
    p = g.p
    g.foot()

    # ---------------- the pipe: cobalt covers with the twin stripe, V-bands, chrome cooling fins
    with p.placed(M):
        g.ring("Hardware", -14.6, -1.8, HOLE, 2.55, c=0.02, sides=14)
        g.rod("Hardware", (0, -15.6, 0), (0, -14.4, 0), [(0, 1.7), (0.3, 2.9), (1, 3.0)], 16)
        g.ring("Detail", -14.6, -13.9, 2.5, 3.3)
        rear = [(-13.9, 2.9), (-13.4, 3.15), (-10.6, 3.15), (-10.2, 2.9)]
        front = [(-6.3, 2.75), (-5.9, 2.98), (-2.7, 2.98), (-2.3, 2.75)]
        for prof in (rear, front):
            tube(p, "Primary", [(prof[0][0], 2.4)] + prof + [(prof[-1][0], 2.4)], 16)
            for mid in (270, 180, 0):
                twin(p, prof, mid, 0.0, y0=prof[1][0], y1=prof[2][0], w=12)
        g.vband(-9.9, 2.9, at=205)
        g.vband(-6.4, 2.8, at=155)
        g.vband(-2.2, 2.85, at=180)
        for y in (-9.2, -8.4, -7.6):
            g.ring("Detail", y - 0.22, y + 0.22, 2.4, 3.15, c=0.1, sides=16)
        # louvre slots in the sleeve behind the mouth, between the stripes and the sight, one in the middle of a flat each
        for d in (56.25, 123.75):
            out = ev(d)
            along_it = V(out.z, 0, -out.x)
            for y in (-5.15, -4.3, -3.45):
                g.block("Hardware", frame(out * 2.86 + V(0, y, 0), along_it, (0, 1, 0)), 1.15, 0.46, 0.22, 0.1)
        for y in (-13.0, -11.2):
            for d in (232, 308, 50, 130):
                g.bolt(ev(d) * 3.12 + V(0, y, 0), ev(d), 0.27)
        g.mouth()
        for d in (150, 330):
            g.bolt(ev(d) * 2.72 + V(0, 0.0, 0), (0, 1, 0), 0.22)
        # the sight on the back: a small scope on two posts
        g.rod("Detail", (0, -5.4, 3.75), (0, -3.1, 3.75), [(0, 0.55), (0.15, 0.42), (0.85, 0.42), (1, 0.6)], 8)
        for y in (-4.9, -3.6):
            g.block("Hardware", frame((-0.25, y, 2.8), (0, 1, 0), (0, 0, 1)) @ Matrix.Translation((0, 0.35, 0)), 0.5, 0.9, 0.5, 0.1)

    # ---------------- the slanted clip on its side: two brackets, a cobalt back rail and three shells
    with p.placed(M):
        for i in range(3):
            x, z = 4.35 + i * 0.3, 3.0 + i * 2.05
            g.shell((x, -13.8, z), (x, -6.0, z), 1.08)
        side = lambda y: frame((2.5, y, 0), (1, 0, 0), (0, 0, 1))
        for y in (-12.0, -8.3):
            # a bracket from the pipe, behind the shells, with a chrome strap around every one
            g.slab("Hardware", side(y + 0.45), [(0.0, -0.4), (1.2, -0.4), (2.0, 8.4), (0.9, 8.6), (0.2, 2.2), (0.0, 2.2)], 0.9)
            for i in range(3):
                x, z = 4.35 + i * 0.3, 3.0 + i * 2.05
                g.ring("Detail", y - 0.26 - 0.34 * (i % 2), y + 0.26 + 0.34 * (i % 2), 0.95, 1.36, x, z, c=0.05, sides=10)
                g.bolt((x + 1.3, y, z), (1, 0, 0), 0.24)
        # the end stop under the tails
        g.slab("Primary", frame((3.4, -14.05, 2.0), (1, 0, 0), (0, 0, 1)), [(0, 0), (2.3, 0.2), (2.7, 6.4), (0.5, 6.5)], 0.7)
        # the guide plate behind the clip, drilled and striped
        f = frame((3.0, -10.15, 5.4), (0, 1, 0), (0, -0.22, 0.975))
        g.slab("Primary", f, box(-2.6, -3.5, 2.6, 3.5, 0.9), 0.4)
        out = frame((3.0, -10.15, 5.4), (0, -1, 0), (0, -0.0, 1))
        g.holes(out, [(0, -2.2), (0, 0.0), (0, 2.2)], 0.55, 0.0)
        g.rod("Hardware", (3.0, -10.15, 8.6), (3.0, -10.15, 9.6), [(0, 0.45), (1, 0.45)], 8)
        g.rod("Red", (3.0, -10.15, 9.4), (3.0, -10.15, 10.0), [(0, 0.75), (1, 0.62)], 10)

    # ---------------- the forks: two drilled cobalt cheeks with the pivots
    pivot = S(11.6)
    y0, z0 = pivot.y, pivot.z
    for s in (1, -1):
        f = frame((s * 3.55, 0, 0), (0, s, 0), (0, 0, 1))
        pts = [(y0 - 4.6, FLOOR - 0.1), (y0 + 4.4, FLOOR - 0.1), (y0 + 3.6, -6.0), (y0 + 1.7, z0 + 0.6), (y0 + 0.8, z0 + 1.8), (y0 - 0.9, z0 + 1.8), (y0 - 1.9, z0 + 0.4), (y0 - 4.4, -6.4)]
        pts = [(y * s, z) for y, z in pts]
        g.slab("Primary", f, pts if s > 0 else pts[::-1], 0.75, 0.2)
        out = f @ Matrix.Translation((0, 0, 0.75))
        g.stripe(out, (y0 + 2.9) * s, (y0 + 0.9) * s, -7.9, -3.4, 0.0)
        g.holes(out, [((y0 - 2.4) * s, -6.9), ((y0 - 0.3) * s, -6.9), ((y0 - 1.2) * s, -4.9)], 0.62, 0.0)
        for y, z in ((y0 - 3.9, -7.9), (y0 + 3.6, -7.9), (y0 + 1.3, -7.9)):
            g.bolt((s * 4.3, y, z), (s, 0, 0), 0.34)
        # the foot of the cheek: a steel flange with bolts
        g.block("Gold", frame((s * 4.05, y0, FLOOR + 0.2), (0, 1, 0), (1, 0, 0)) @ Matrix.Translation((0, 0, -0.25)), 9.4, 1.9, 0.5)
        for y in (y0 - 3.6, y0, y0 + 3.6):
            g.bolt((s * 4.6, y, FLOOR + 0.42), (0, 0, 1), 0.32)
        # the pivot sits flat on the outer face of the cheek, a short axle runs inside it to the pipe
        g.rod("Hardware", (s * 2.9, y0, z0), (s * 3.6, y0, z0), [(0, 1.0), (1, 1.0)], 8)
        g.boss(s * 4.31, s * 6.7, y0, z0, 1.6)
    g.rod("Detail", (-3.6, y0 - 3.0, -6.6), (3.6, y0 - 3.0, -6.6), [(0, 0.5), (1, 0.5)], 8)
    for x in (-1.8, 1.8):
        g.rod("Gold", (x - 0.35, y0 - 3.0, -6.6), (x + 0.35, y0 - 3.0, -6.6), [(0, 0.72), (1, 0.72)], 8)
    g.rod("Detail", (-3.6, y0 + 2.9, -6.9), (3.6, y0 + 2.9, -6.9), [(0, 0.5), (1, 0.5)], 8)
    for x in (-1.8, 1.8):
        g.rod("Gold", (x - 0.35, y0 + 2.9, -6.9), (x + 0.35, y0 + 2.9, -6.9), [(0, 0.72), (1, 0.72)], 8)

    # ---------------- the front leg: a big coil-over from the foot to a clamp on the pipe
    top = S(5.9, 0, -4.1)
    low = V(0, 6.3, FLOOR + 0.7)
    g.coilover(low, top, 1.05, per=6)
    g.block("Hardware", frame((0, 6.3, FLOOR + 0.35), (1, 0, 0), (0, 1, 0)) @ Matrix.Translation((0, 0, -0.4)), 3.6, 2.0, 0.8)
    for x in (-1.35, 1.35):
        g.bolt((x, 6.3, FLOOR + 0.75), (0, 0, 1), 0.36)
    with p.placed(M):
        g.slab("Hardware", frame((-0.6, -5.9, 0), (0, 1, 0), (0, 0, -1)), [(-1.3, 2.6), (1.3, 2.6), (0.55, 4.4), (-0.55, 4.4)], 1.2)
        for x in (-0.6, 0.6):
            g.bolt((x, -5.9, -3.5), (x, 0, 0), 0.34)

    # ---------------- the polished side pipe with its heat tint, from the breech down the other side
    g.pipe([S(13.0, -2.8, 0.8), S(13.6, -4.9, 2.0), S(14.6, -5.6, 3.4), V(-5.7, -5.9, -5.6), V(-5.5, -6.6, -6.4)], 0.66, 1.7, 2.7)
    g.pipe([S(10.9, -2.6, 1.6), S(11.9, -3.6, 4.2), S(13.3, -3.3, 5.0), V(-3.0, -6.5, -5.4), V(-2.7, -6.8, -6.3)], 0.55, 1.5, 2.4)
    for top, low in ((V(-5.6, -5.95, -5.4), V(-4.95, -3.5, FLOOR)), (V(-2.9, -6.6, -5.2), V(-2.45, -5.45, FLOOR))):
        g.rod("Gold", low + V(0, 0, 0.2), top, [(0, 0.42), (1, 0.36)], 6)
        g.block("Hardware", frame(low + V(0, 0, -0.1), (1, 0, 0), (0, 1, 0)), 1.5, 1.5, 0.5, 0.4)
        for s in (1, -1):
            g.bolt(low + V(s * 0.46, s * 0.46, 0.4), (0, 0, 1), 0.2)

    # ---------------- hoses and two vented boxes on the foot
    g.hose([S(13.4, 2.4, -1.2), S(14.8, 3.9, -2.0), V(5.6, 0.6, -6.4), V(5.7, 2.6, -8.3)], 0.34)
    for x, yy in ((-5.5, 1.9), (5.2, -4.0)):
        g.block("Hardware", frame((x, yy, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 1.9, 2.9, 1.5)
        g.vent(frame((x, yy, FLOOR + 1.35), (0, 1, 0), (-1, 0, 0)), 2.9, 2.1, 2, "Primary")
    return g.b
