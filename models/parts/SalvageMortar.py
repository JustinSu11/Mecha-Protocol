"""Trash Chute: a salvaged mortar of three pipes that don't match, strapped together on an A-frame of old beams, its bombs racked behind.

References: coast gun with trunnion cheeks, photo by Will Bostwick, CC BY (flickr), old gun on its cradle, photo by aydogmus, CC BY
(flickr), garrison gun on its slide, photo by vxla, CC BY (flickr)."""

from kit.mortar import pipe as leaning
from kit.remake import *  # noqa: F403
from kit.tier_salvage import MAT, SEG, V, ratchet, strap

GRADE = "Salvage"
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Ivory": "#868c90", "Detail": "#d9dde0", "Gold": "#3b3d44"}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Gold"))],
    "Detail": [("*", ("Ivory", "Detail"))],
}
PLAIN = 9000
M = leaning("Carpet")  # a pipe drawn lying flat: the mouths at y = 0, +z to the back of the mortar
FLOOR = -8.5


def S(back, x=0.0, z=0.0):
    """A place on the leaning pipes, `back` studs behind their mouths."""
    return M @ V(x, -back, z)


class Rig:
    """What the three salvage mortars share: clean low shapes, all kept whole in the game model."""

    def __init__(self, name):
        self.b = Remake(name, (16, 20, 20), PAINTS, MESHES)
        self.b.shine = dict(**MAT)
        self.p = self.b.node("keep", soft=0)
        self.p.bevel = 0
        self.p.slab = self.cheap

    def cheap(self, ch, place, outline, depth, chamfer=0.09, both=False):
        """A thick plate with one cut edge: two rings."""
        pts = [Vector((x, y)) for x, y in outline]
        mid = sum(pts, Vector((0, 0))) / len(pts)
        small = min(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(2))
        k = 1 - 2 * min(chamfer * 1.6, small * 0.15) / max(small, 0.01)
        top = [mid + (p - mid) * max(k, 0.8) for p in pts]
        self.p.loft(ch, place, [[(p.x, p.y, 0) for p in pts], [(p.x, p.y, depth) for p in top]])

    def bolt(self, at, n, r=0.3, ch="Detail"):
        a, n = Vector(at), Vector(n).normalized()
        f = along(a - n * 0.1, a + n * 0.24)
        bm = self.p.mesh[ch]
        low, top = [
            [bm.verts.new(f @ Vector((math.cos(TAU * i / 4) * r * k * 1.1, math.sin(TAU * i / 4) * r * k * 1.1, h))) for i in range(4)] for k, h in ((1, 0), (0.75, 0.34))
        ]
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
        bm.faces.new(top)

    def block(self, ch, f, w, h, th, cut=0.3, c=0.09):
        """A plate of w by h on the frame f, th thick."""
        if min(w, h) < 1.0:
            self.p.loft(ch, f, [[(x * k, y * k, z) for x, y in box(-w / 2, -h / 2, w / 2, h / 2)] for k, z in ((1, 0), (0.9, th))])
        else:
            self.cheap(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, cut), th, c)

    def adapter(self, f, w, h, th=0.35, slots=True):
        """SIGNATURE. The bare steel adapter plate: cut corners, new bolts, two old slots."""
        self.block("Ivory", f, w, h, th, min(w, h) * 0.18)
        n = f.to_3x3() @ Vector((0, 0, 1))
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.bolt(f @ Vector((sx * (w / 2 - 0.42), sy * (h / 2 - 0.42), th)), n, 0.26)
        if slots:
            for sx in (-1, 1):
                self.block("Hardware", f @ Matrix.Translation((sx * w * 0.13, 0, th - 0.05)), 0.3, h * 0.45, 0.16, 0.1, 0.04)

    def rod(self, ch, a, b, prof, sides=8):
        """A round piece from a to b: (share of the length, radius)."""
        a, b = Vector(a), Vector(b)
        f, long = along(a, b), (b - a).length
        self.p.loft(ch, f, [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, t * long) for i in range(sides)] for t, r in prof])

    def ring(self, ch, y0, y1, ri, ro, x=0.0, z=0.0, c=0.0, sides=12, place=None):
        """A thick ring around a line along y."""
        prof = [(y0, ri), (y0, ro), (y1, ro), (y1, ri)] if c < 0.1 else [(y0, ri), (y0, ro - c), (y0 + c, ro), (y1 - c, ro), (y1, ro - c), (y1, ri)]
        tube(self.p, ch, prof, sides, (place or FLAT) @ Matrix.Translation((x, 0, z)))

    def stencil(self, f, text, h, ch, z=0.0):
        """SIGNATURE. The donor machine's old number, with one scraped gap."""
        w, t = h * 0.58, h * 0.19
        step = w + t * 1.4
        x = -(len(text) * step - t * 1.4) / 2
        with self.p.readable(f):
            for n, digit in enumerate(text):
                bars = dict(
                    a=(0, h / 2 - t, w, h / 2), g=(0, -t / 2, w, t / 2), d=(0, -h / 2, w, -h / 2 + t),
                    f=(0, 0, t, h / 2), b=(w - t, 0, w, h / 2), e=(0, -h / 2, t, 0), c=(w - t, -h / 2, w, 0),
                )
                for i, k in enumerate(SEG[digit]):
                    x0, y0, x1, y1 = bars[k]
                    top = z + 0.16 + 0.012 * i
                    pieces = [(x0, x1)]
                    if n == len(text) - 1 and i == 0 and x1 - x0 > t:
                        pieces = [(x0, x0 + (x1 - x0) * 0.6), (x0 + (x1 - x0) * 0.6 + t * 0.35, x1)]
                    for a, b in pieces:
                        self.p.loft(ch, f, [[(u, v, d) for u, v in box(x + a, y0, x + b, y1)] for d in (z - 0.05, top)])
                x += step

    def brace(self, a, b, side, gap=0.55, w=0.6):
        """SIGNATURE. A doubled bracket: two mismatched struts with a bolt through each end."""
        a, b, s = Vector(a), Vector(b), Vector(side).normalized()
        for k, ch in ((0.5, "Ivory"), (-0.5, "Accent")):
            self.p.bent(ch, [a + s * gap * k, b + s * gap * k], [w, w], 0.34, s)
        for e in (a, b):
            self.bolt(e + s * (gap * 0.5 + w * 0.45), s, 0.32)
            self.bolt(e - s * (gap * 0.5 + w * 0.45), -s, 0.32)

    def hose(self, pts, r=0.34, every=2.0, ch="Hardware"):
        """A hose with a steel sleeve every few studs and a nut at each end."""
        path = pipe(self.p, ch, pts, r, 6, 2)
        run = 0.0
        for a, b in zip(path, path[1:]):
            run += (b - a).length
            if run >= every:
                run = 0.0
                d = (b - a).normalized()
                self.rod("Ivory", b - d * 0.3, b + d * 0.3, [(0, r * 1.45), (1, r * 1.45)], 6)
        for e, d in ((path[0], path[1] - path[0]), (path[-1], path[-2] - path[-1])):
            d = d.normalized()
            self.rod("Ivory", e, e + d * r * 2.0, [(0, r * 1.75), (1, r * 1.5)], 6)

    def ram(self, a, b, r=0.75, at=0.55, sleeve="Primary"):
        """A hydraulic ram with a gland ring and an eye at both ends."""
        a, b = Vector(a), Vector(b)
        m = a.lerp(b, at)
        self.rod("Hardware", a, a.lerp(b, at - 0.03), [(0, r), (1, r)], 10)
        self.rod("Ivory", a.lerp(b, at - 0.06), m, [(0, r * 1.3), (1, r * 1.3)], 10)
        self.rod("Detail", a.lerp(b, at - 0.03), b, [(0, r * 0.6), (1, r * 0.6)], 8)
        self.rod(sleeve, a.lerp(b, at * 0.25), a.lerp(b, at * 0.62), [(0, r * 1.12), (0.12, r * 1.28), (0.88, r * 1.28), (1, r * 1.12)], 10)
        for e in (a, b):
            self.rod("Ivory", e - V(r * 1.2, 0, 0), e + V(r * 1.2, 0, 0), [(0, r * 0.7), (0.15, r), (0.85, r), (1, r * 0.7)], 8)
            for s in (1, -1):
                self.bolt(e + V(s * r * 1.2, 0, 0), (s, 0, 0), r * 0.45)

    def bomb(self, a, b, r, body="Secondary", nose="Primary", band="Accent"):
        """A finned mortar bomb from its tail a to its nose b."""
        a, b = Vector(a), Vector(b)
        self.rod("Ivory", a, a.lerp(b, 0.34), [(0, r * 0.5), (0.2, r * 0.36), (1, r * 0.5)], 8)
        self.rod(body, a.lerp(b, 0.3), a.lerp(b, 0.7), [(0, r * 0.48), (0.4, r), (1, r)], 8)
        self.rod(band, a.lerp(b, 0.69), a.lerp(b, 0.78), [(0, r * 1.05), (1, r * 1.05)], 8)
        self.rod(nose, a.lerp(b, 0.77), b, [(0, r * 0.96), (0.6, r * 0.62), (0.88, r * 0.28), (1, r * 0.2)], 8)
        f, long = along(a, b), (b - a).length
        for i in range(4):
            m = f @ Matrix.Rotation(math.pi * (i + 0.5) / 2, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
            fin = [(r * 0.2, 0.0), (r * 1.0, 0.0), (r * 1.0, 0.18 * long), (r * 0.2, 0.3 * long)]
            self.p.loft("Hardware", m, [[(x, y, z) for x, y in fin] for z in (-0.16, 0.16)])

    def scratch(self, f, n, w, h, seed=3, ch="Ivory", z=0.0):
        """Bare steel where the paint is scraped: thin slanted slivers on the face f."""
        d = random.Random(seed)
        for _ in range(n):
            x, y = d.uniform(-w / 2, w / 2), d.uniform(-h / 2, h / 2)
            long, a = d.uniform(0.7, 1.4), d.uniform(0.5, 0.8)
            u, v = Vector((math.cos(a), math.sin(a))) * long / 2, Vector((-math.sin(a), math.cos(a))) * 0.09
            o = Vector((x, y))
            self.p.loft(ch, f, [[(p.x, p.y, k) for p in (o - u, o - v, o + u, o + v)] for k in (z - 0.05, z + 0.07)])


def build():
    g = Rig("SalvageMortar")
    p = g.p

    # ---------------- the round foot: a dark ring, four deck plates off four machines, bolts round the rim
    up = Matrix.Rotation(math.pi / 2, 4, "X")  # y becomes z
    g.ring("Hardware", -10.0, -9.1, 5.6, 7.6, c=0.25, sides=24, place=up)
    p.slab("Hardware", frame((0, 0, -9.7), (1, 0, 0), (0, 1, 0)), poly(16, 6.0), 0.75, 0.1)
    for i, ch in enumerate(("Primary", "Secondary", "Accent", "Ivory")):
        a0 = i * math.pi / 2 + 0.06
        arc(p, ch, Matrix.Identity(4), 3.0, 7.3 - 0.12 * (i % 2), a0, a0 + math.pi / 2 - 0.12, -9.15, -8.5 - 0.03 * i, 0.18, 5)
        for t in (0.25, 0.75):
            a = a0 + (math.pi / 2 - 0.12) * t
            g.bolt((math.cos(a) * 6.55, math.sin(a) * 6.55, -8.5 - 0.03 * i), (0, 0, 1), 0.38)
        a = a0 - 0.06
        g.adapter(frame((math.cos(a) * 5.1, math.sin(a) * 5.1, -8.55), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)), 2.6, 1.5, 0.3, False)
    # under the deck: a welded cross of donor bars and the old hub
    for turn, ch in ((0.6, "Ivory"), (0.6 + math.pi / 2, "Accent")):
        u = Vector((math.cos(turn), math.sin(turn), 0))
        p.bent(ch, [u * -5.8 + V(0, 0, -9.8), u * 5.8 + V(0, 0, -9.8)], [1.1, 1.1], 0.3 + 0.04 * (ch == "Ivory"), (-u.y, u.x, 0))
        for e in (-5.0, 5.0):
            g.bolt(u * e + V(0, 0, -9.75), (0, 0, -1), 0.34)
    g.rod("Primary", (0, 0, -10.0), (0, 0, -9.6), [(0, 1.5), (1, 1.9)], 8)
    # outriggers under the front feet, with a spade down to the ground
    for s, ch in ((1, "Primary"), (-1, "Accent")):
        p.slab(ch, frame((s * 5.9, 6.0, -9.2), (1, 0, 0), (0, 1, 0)), box(-1.3, -2.0, 1.3, 2.2, 0.6), 0.7, 0.15)
        g.block("Hardware", frame((s * 5.9, 7.6, -10.0), (1, 0, 0), (0, 1, 0)), 2.2, 0.8, 0.85, 0.2)
        for x in (-0.8, 0.8):
            g.bolt((s * 5.9 + x, 7.3, -8.5), (0, 0, 1), 0.3)

    # ---------------- three pipes off three machines, drawn lying flat
    with p.placed(M):
        for x, long in ((-3.5, 14.4), (0.0, 15.4), (3.5, 14.0)):
            g.ring("Hardware", -5.6, -0.12, 1.25, 1.5, x, sides=10)  # the black bore
            g.rod("Hardware", (x, -6.0, 0), (x, -5.5, 0), [(0, 1.4), (1, 1.4)], 8)
            g.rod("Hardware", (x, -long, 0), (x, -5.8, 0), [(0, 1.35), (1, 1.35)], 8)
        # left: a sea green drain pipe with a bell mouth and bolted flanges
        x = -3.5
        tube(p, "Accent", [(-10.6, 1.3), (-10.6, 1.58), (-2.4, 1.58), (-0.9, 1.74), (0.0, 1.74), (0.0, 1.42), (-2.4, 1.42)], 14, Matrix.Translation((x, 0, 0)))
        g.ring("Ivory", -3.0, -2.35, 1.5, 1.76, x)
        g.ring("Ivory", -8.9, -8.2, 1.6, 2.0, x)
        g.ring("Secondary", -13.9, -10.4, 1.3, 1.9, x, c=0.3)
        g.ring("Hardware", -14.4, -13.8, 0.6, 2.0, x)
        for a in (30, 90, 150, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            g.bolt((x + c * 1.58, 0.0, s * 1.58), (0, 1, 0), 0.15)
        # middle: a white exhaust stack, the longest, with a steel coupling and a thick orange muzzle cap
        g.ring("Secondary", -12.0, -1.5, 1.4, 1.66, 0)
        g.ring("Primary", -1.8, 0.15, 1.42, 1.74, 0, c=0.14, sides=14)
        g.ring("Hardware", -2.5, -1.75, 1.5, 1.72, 0)
        for y in (-4.3, -8.0):
            g.ring("Ivory", y - 0.45, y + 0.45, 1.55, 1.95, 0)
            g.ring("Hardware", y - 0.08, y + 0.08, 1.8, 2.02, 0)
        g.ring("Ivory", -15.4, -12.0, 1.3, 1.85, 0, c=0.35)
        # right: an orange hydraulic casing, ribbed, with a square steel collar at the mouth
        x = 3.5
        g.ring("Primary", -9.0, -0.4, 1.35, 1.6, x)
        for y in (-3.9, -3.0, -2.1):
            g.ring("Primary", y - 0.25, y + 0.25, 1.5, 1.82, x, c=0.1)
        g.ring("Ivory", -0.9, 0.0, 1.42, 1.74, x, c=0.14, sides=8)
        g.ring("Accent", -14.0, -9.0, 1.3, 1.95, x, c=0.3, sides=8)
        for y in (-13.2, -9.8):
            g.ring("Hardware", y - 0.3, y + 0.3, 1.8, 2.1, x, sides=8)
        # a clamped inspection hatch on the drain pipe and a valve box on the casing: no long bare runs
        for x, ch, y in ((-3.5, "Secondary", -5.6), (3.5, "Accent", -6.2)):
            sx = 1 if x > 0 else -1
            g.ring("Hardware", y - 1.0, y - 0.55, 1.5, 1.92, x)
            f = face((x + sx * 1.6, y + 0.4, 0), (0, 1, 0), (0, 0, 1), (sx, 0, 0))
            g.block(ch, f, 2.6, 1.7, 0.55, 0.4)
            for u in (-0.85, 0.85):
                g.bolt(f @ Vector((u, 0.45, 0.55)), (sx, 0, 0), 0.24)
            if sx < 0:
                g.stencil(f @ Matrix.Translation((0, -0.2, 0.55)), "4", 1.1, "Hardware")
            else:
                g.block("Hardware", f @ Matrix.Translation((0, -0.2, 0.5)), 1.5, 0.35, 0.25)
        # the breech of each pipe: a dark cap with a steel plug
        for x, long in ((-3.5, 14.4), (3.5, 14.0), (0.0, 15.4)):
            g.rod("Hardware", (x, -long - 0.5, 0), (x, -long + 0.2, 0), [(0, 1.2), (0.5, 1.75), (1, 1.75)], 10)
            g.rod("Primary" if x == 0 else "Ivory", (x, -long - 1.0, 0), (x, -long - 0.4, 0), [(0, 0.6), (1, 0.85)], 6)

        # ---- steel saddles between the pipes, and two ratchet straps round all three
        for x in (-1.75, 1.75):
            for y in (-12.2, -9.2, -6.6):
                g.block("Hardware", frame((x, y, -1.3), (1, 0, 0), (0, 1, 0)), 1.0, 1.0, 2.6, 0.2)
                g.block("Ivory", frame((x, y, 1.25), (1, 0, 0), (0, 1, 0)), 1.6, 1.5, 0.35, 0.3)
        for y, s in ((-11.0, -1), (-5.3, 1)):
            loop = [(-5.45, y, -1.0), (-4.6, y, -2.02), (-2.5, y, -2.12), (2.5, y, -2.12), (4.6, y, -2.02), (5.55, y, -1.0), (5.55, y, 1.0), (4.6, y, 2.14), (2.5, y, 2.2), (-2.5, y, 2.2), (-4.6, y, 2.1), (-5.45, y, 1.0)]
            strap(p, loop, (0, 1, 0), 1.0, 0.24)
            ratchet(p, (s * 2.4, y, 2.35), (1, 0, 0), (0, 0, 1), 1.0)
            for x in (-5.55, 5.65):
                g.block("Ivory", face((x, y, 0), (0, 1, 0), (0, 0, 1), (x, 0, 0)), 1.5, 1.3, 0.3, 0.3)
        # the old number of the white truck on a panel screwed to the middle pipe
        g.block("Secondary", frame((0, -8.9, 1.55), (1, 0, 0), (0, 1, 0)), 3.0, 2.3, 0.5, 0.4)
        g.stencil(frame((0, -8.9, 2.05), (1, 0, 0), (0, 1, 0)), "17", 1.6, "Hardware")
        g.scratch(frame((3.5, -6.6, 1.68), (1, 0, 0), (0, 1, 0)), 4, 1.4, 1.6, 5, "Ivory")
        g.scratch(frame((-3.5, -5.6, 1.66), (1, 0, 0), (0, 1, 0)), 4, 1.2, 2.6, 9, "Ivory")

    # ---------------- the yoke and its two pivots
    mid = S(8.4)
    with p.placed(M):
        for x in (-5.6, 5.6):
            s = 1 if x > 0 else -1
            f = face((x, -8.4, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
            g.adapter(f, 3.0, 3.6, 0.45, False)
        g.block("Hardware", frame((0, -8.4, -2.6), (1, 0, 0), (0, 1, 0)), 10.6, 1.5, 0.7, 0.3)
        g.block("Primary", frame((0, -8.4, -2.95), (1, 0, 0), (0, 1, 0)), 7.0, 2.4, 0.5, 0.5)
    for s in (1, -1):
        g.rod("Hardware", (s * 5.8, mid.y, mid.z), (s * 7.25, mid.y, mid.z), [(0, 1.75), (0.75, 1.75), (1, 1.5)], 14)
        g.rod("Ivory", (s * 7.15, mid.y, mid.z), (s * 7.55, mid.y, mid.z), [(0, 1.3), (1, 1.15)], 14)
        g.rod("Primary" if s > 0 else "Secondary", (s * 7.45, mid.y, mid.z), (s * 7.98, mid.y, mid.z), [(0, 0.75), (0.7, 0.75), (1, 0.55)], 6)
        for i in range(5):
            t = TAU * i / 5
            g.bolt((s * 7.2, mid.y + math.cos(t) * 1.5, mid.z + math.sin(t) * 1.5), (s, 0, 0), 0.22)

    # ---------------- the A-frame: old beams off two machines, with their holes, gussets and foot plates
    for s, front, rear in ((1, "Primary", "Accent"), (-1, "Accent", "Secondary")):
        top = V(s * 6.45, mid.y, mid.z)
        for foot, ch in ((V(s * 6.3, 7.0, FLOOR), front), (V(s * 6.3, -0.2, FLOOR), rear)):
            f, long = along(foot, top), (top - foot).length
            def beam(ch_, x0, x1, y0, y1, z0, z1):
                p.loft(ch_, f, [[(x, y, z) for x, y in box(x0, y0, x1, y1)] for z in (z0, z1)])
            beam("Hardware", -0.28, 0.28, -0.6, 0.6, 0, long)  # the web
            for v in (-0.75, 0.75):
                beam(ch, -0.62, 0.62, v - 0.22, v + 0.22, 0, long)
            # battens across the web, each with two new bolts
            u = f.to_3x3() @ Vector((1, 0, 0))
            out = u if u.x * s > 0 else -u
            for t in (0.24, 0.6):
                c = foot.lerp(top, t) + out * 0.26
                d = (top - foot).normalized()
                side = out.cross(d)
                g.block(ch, face(c, side, d, out), 1.6, 1.3, 0.42, 0.25)
                g.bolt(c + out * 0.4, out, 0.42)
            g.adapter(face(foot + V(s * 0.5, 0, 0.75), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 2.3, 1.5, 0.35, False)
            g.block("Hardware", frame((foot.x, foot.y, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 2.0, 2.2, 0.55, 0.4)
        # the gusset at the head, and the tie that keeps the legs from spreading
        f = face((s * 6.6, mid.y, mid.z - 1.7), (0, s, 0), (0, 0, 1), (s, 0, 0))
        p.slab("Secondary" if s > 0 else "Primary", f, [(-2.3, -1.6), (2.3, -1.6), (1.3, 1.9), (-1.3, 1.9)], 0.5, 0.14)
        for x, y in ((-1.6, -1.1), (1.6, -1.1), (0, -1.1)):
            g.bolt(f @ Vector((x, y, 0.45)), (s, 0, 0), 0.3)
        a, b = V(s * 6.45, 0.45, -5.2), V(s * 6.45, 5.0, -5.2)
        g.brace(a, b, (1, 0, 0), 0.5, 0.7)
        g.rod("Ivory", (-6.2, 5.6, -6.3), (6.2, 5.6, -6.3), [(0, 0.45), (1, 0.45)], 8)
    for x in (-3.6, 0, 3.6):
        g.rod("Primary" if x == 0 else "Hardware", (x - 0.4, 5.6, -6.3), (x + 0.4, 5.6, -6.3), [(0, 0.72), (1, 0.72)], 8)
    # ---------------- what holds the breech: a truck's gear housing on the deck, a ball and two hoses
    heel = S(15.2)
    for y0, y1, z0, z1, w, ch in ((-3.6, 1.6, FLOOR - 0.1, -7.0, 4.4, "Accent"), (-3.0, 0.6, -7.1, -6.0, 3.4, "Hardware")):
        g.block(ch, frame((0, (y0 + y1) / 2, z0), (1, 0, 0), (0, 1, 0)), w * 2, y1 - y0, z1 - z0, 0.8)
    g.rod("Hardware", (0, heel.y, -6.2), (0, heel.y, heel.z), [(0, 1.7), (0.6, 1.2), (1, 1.5)], 12)
    g.rod("Ivory", (0, heel.y, -6.1), (0, heel.y, -5.6), [(0, 2.0), (1, 1.8)], 12)
    for s in (1, -1):
        g.adapter(face((s * 4.3, -1.0, -7.75), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 3.8, 1.3, 0.3, True)
        g.hose([(s * 3.6, -3.4, -7.4), (s * 4.6, -4.2, -5.6), (s * 3.6, -3.6, -3.8), S(13.4, s * 2.7, 1.2)], 0.36, 2.4)
    # the ram that lays the pipes, from the deck in front to the yoke
    g.ram((0, 4.2, FLOOR + 0.3), S(8.4, 0, -2.9), 0.8, 0.6, "Primary")
    g.block("Ivory", frame((0, 4.2, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), 3.2, 2.0, 0.6, 0.4)

    # ---------------- four bombs in a rack behind: no two from the same batch
    looks = (("Secondary", "Primary", "Accent"), ("Primary", "Secondary", "Hardware"), ("Accent", "Ivory", "Primary"), ("Secondary", "Accent", "Primary"))
    for x, y, high, look in zip((-4.5, -1.55, 1.45, 4.5), (-5.4, -6.1, -6.0, -5.3), (5.5, 6.1, 5.7, 6.0), looks):
        g.bomb((x, y - 0.1, FLOOR + 0.1), (x, y - 0.4, FLOOR + high), 1.18, *look)
        g.rod("Hardware", (x, y - 0.02, FLOOR - 0.1), (x, y - 0.05, FLOOR + 0.55), [(0, 0.95), (1, 0.85)], 8)
    rail = [(-6.1, -4.4, -6.3), (-4.5, -4.0, -6.3), (4.5, -4.0, -6.3), (6.1, -4.4, -6.3)]
    p.bent("Ivory", rail, [0.7] * 4, 0.3, (0, 0, 1))
    for x in (-5.9, -3.0, 3.0, 5.9):
        g.rod("Hardware", (x, -4.2, FLOOR - 0.1), (x, -4.2, -6.2), [(0, 0.34), (1, 0.34)], 6)
        g.bolt((x, -4.0, -6.15), (0, 0, 1), 0.3)
    return g.b
