"""Snail Drum: a long army bazooka with one wide flared mouth, railed ribbed barrel and a round drum of fat grenades on top.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
launcher row, photo by manhhai, CC BY (flickr), siege gun, photo by Geoff B, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V

GRADE = "Military"
MUZZLE = (0, 13.9, 0)
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9000

C8 = math.cos(math.pi / 8)


def E(deg):
    a = math.radians(deg)
    return V(math.cos(a), 0, math.sin(a))


class Gear:
    """The Military pieces of the three guns, as clean low shapes. `z` is the bore."""

    def __init__(self, p, z=0.0):
        self.p, self.z = p, z

    def ring8(self, ch, stations, ri):
        """An octagonal thick ring: (y, r) along the outside, ri inside."""
        def o(y, r):
            return [(math.cos(math.radians(22.5 + 45 * i)) * r, y, self.z + math.sin(math.radians(22.5 + 45 * i)) * r) for i in range(8)]

        y0, y1 = stations[0][0], stations[-1][0]
        self.p.loft(ch, FLAT, [o(y, r) for y, r in stations] + [o(y1, ri), o(y0, ri), o(*stations[0])], False)

    def band(self, ch, y0, y1, r, ri, c=0.18):
        self.ring8(ch, [(y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c)], ri)

    def ring(self, ch, y0, y1, r0, r1, c=0.1, sides=16):
        hoop(self.p, ch, y0, y1, r0, r1, c, sides, Matrix.Translation((0, 0, self.z)))

    def lathe(self, ch, prof, sides=16, x=0.0, z=None):
        z = self.z if z is None else z
        self.p.loft(ch, FLAT, [[(x + math.cos(TAU * i / sides) * r, y, z + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    def face_at(self, deg, d, y):
        """A frame on the tube: u goes around, v goes along y."""
        return FR(E(deg) * d + V(0, y, self.z), E(deg), Y)

    def bolt(self, at, n, r=0.31):
        a, n = V(*at), V(*n).normalized()
        spun(self.p, "Detail", a - n * 0.08, a + n * 0.17, [(0, r), (1, r * 0.75)], 6)

    def bolts(self, f, pts, z, r=0.31):
        n = f.to_3x3() @ V(0, 0, 1)
        for u, v in pts:
            self.bolt(f @ V(u, v, z), n, r)

    def plate(self, f, w, length, ch="Primary", t=0.4, pad="Secondary", bolted=True):
        c = min(w, length) * 0.22
        self.p.slab(ch, f, box(-w / 2, -length / 2, w / 2, length / 2, c), t, 0.14)
        if pad:
            self.p.slab(pad, f @ Matrix.Translation((0, 0, t - 0.05)), box(-w * 0.26, -length * 0.3, w * 0.26, length * 0.3, 0.2), 0.22, 0.08)
        if bolted:
            self.bolts(f, [(sx * (w / 2 - 0.4), sy * (length / 2 - 0.55)) for sx in (-1, 1) for sy in (-1, 1)], t)

    def slots(self, f, n, w, step, ch="Hardware", h=0.5):
        """Cooling slots along v."""
        for i in range(n):
            v = (i - (n - 1) / 2) * step
            self.p.slab(ch, f @ Matrix.Translation((0, v, 0)), box(-w / 2, -h / 2, w / 2, h / 2), 0.18, 0.05)

    def latch(self, f, s=1.0):
        """A quick latch: base, lever and hinge pin along v."""
        p = self.p
        p.slab("Hardware", f, box(-0.55 * s, -1.0 * s, 0.55 * s, 1.0 * s, 0.15), 0.22 * s, 0.05)
        p.slab("Detail", f @ Matrix.Translation((0, -0.35 * s, 0.18 * s)), box(-0.3 * s, -0.55 * s, 0.3 * s, 0.65 * s, 0.12), 0.34 * s, 0.1)
        spun(p, "Hardware", f @ V(-0.55 * s, 0.6 * s, 0.34 * s), f @ V(0.55 * s, 0.6 * s, 0.34 * s), [(0, 0.2 * s), (1, 0.2 * s)], 8)

    def eye(self, at, up, s=1.0, turn=(0, 1, 0)):
        at, up, turn = V(*at), V(*up).normalized(), V(*turn).normalized()
        spun(self.p, "Hardware", at - up * 0.15, at + up * 0.35 * s, [(0, 0.55 * s), (0.7, 0.55 * s), (1, 0.4 * s)], 10)
        c = at + up * 0.75 * s
        self.p.loop("Detail", [c + turn * math.cos(TAU * i / 10) * 0.52 * s + up * math.sin(TAU * i / 10) * 0.52 * s for i in range(10)], 0.17 * s, 6)

    def number(self, f, z, size=1.0):
        """A bone white stencil "05"."""
        with self.p.readable(f):
            for x, segments in ((-0.95, "abcdef"), (0.15, "afgcd")):
                bars = dict(
                    a=(0.08, 1.22, 0.72, 1.45), g=(0.08, 0.61, 0.72, 0.84), d=(0.08, 0.0, 0.72, 0.23), f=(0.0, 0.76, 0.23, 1.38),
                    b=(0.57, 0.76, 0.8, 1.38), e=(0.0, 0.07, 0.23, 0.69), c=(0.57, 0.07, 0.8, 0.69),
                )
                for s in segments:
                    x0, y0, x1, y1 = bars[s]
                    pts = box((x + x0) * size, (y0 - 0.72) * size, (x + x1) * size, (y1 - 0.72) * size)
                    self.p.loft("Accent", f, [[(u, v, h) for u, v in pts] for h in (z - 0.04, z + 0.09)])

    def bearings(self, half=7.0, inner=3.5, r=2.8, z=0.0, sides=14):
        """A bracket plate and the round black bearing to the mech, on both sides."""
        p = self.p
        k = r / 2.8
        for s in (-1, 1):
            f = FR((s * inner, 0, z), (s, 0, 0), Z)
            p.slab("Secondary", f, box(-2.95 * k, -3.0 * k, 2.95 * k, 3.0 * k, 1.3 * k), 0.9, 0.25)
            self.bolts(f, [(sx * 2.4 * k, sy * 1.7 * k) for sx in (-1, 1) for sy in (-1, 1)], 0.9)
            a = inner + 0.7
            spun(p, "Hardware", (s * a, 0, z), (s * (half - 0.3), 0, z), [(0, r), (0.3, r), (0.36, r - 0.35), (0.62, r - 0.35), (0.68, r), (0.92, r), (1, r - 0.2)], sides)
            hoop(p, "Detail", half - 0.45, half - 0.12, 1.45 * k, 2.15 * k, 0.08, sides, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Z"))
            spun(p, "Accent", (s * (half - 0.4), 0, z), (s * half, 0, z), [(0, k), (0.7, k), (1, 0.8 * k)], 6)
            for i in range(6):
                t = TAU * i / 6
                self.bolt((s * (half - 0.18), math.cos(t) * 1.8 * k, z + math.sin(t) * 1.8 * k), (s, 0, 0), 0.31 * k)

    def grenade(self, a, b, r, sides=10):
        """A fat grenade from its base a to its tip b: bare metal base, bone case, olive nose."""
        a, b = V(*a), V(*b)
        d = b - a
        at = lambda t: a + d * t
        p = self.p
        spun(p, "Detail", at(0), at(0.13), [(0, r * 0.92), (0.25, r * 1.05), (0.7, r * 1.05), (1, r)], sides)
        spun(p, "Accent", at(0.12), at(0.62), [(0, r), (1, r)], sides)
        spun(p, "Primary", at(0.61), at(1.0), [(0, r * 1.03), (0.28, r), (0.68, r * 0.68), (1, r * 0.2)], sides)
        spun(p, "Hardware", at(0.34), at(0.42), [(0, r * 1.07), (1, r * 1.07)], sides)
        spun(p, "Hardware", at(-0.02), at(0.02), [(0, r * 0.45), (1, r * 0.45)], 8)


def build():
    b = Remake("MilitaryLauncher2", (14, 28, 14), PAINTS, MESHES)
    b.main.bevel = 0
    p = b.node("keep", soft=0)
    g = Gear(p, 0.0)
    T = Matrix.Translation((0, 0, 0))

    # ---- the dark tube, open at both ends, plugged deep inside
    tube(p, "Hardware", [(-11.4, 2.25), (-11.4, 2.85), (11.0, 2.85), (11.0, 2.25)], 14, T)
    g.lathe("Hardware", [(-0.2, 2.35), (0.2, 2.35)], 18)

    # ---- the mouth: a flaring faceted horn, a heavy lip and a bone ring
    g.band("Hardware", 9.3, 10.4, 3.7, 2.8, 0.25)
    g.ring8("Primary", [(10.3, 3.45), (10.8, 3.55), (13.0, 4.1)], 2.9)
    g.band("Secondary", 12.85, 13.75, 4.25, 2.78, 0.22)
    g.ring8("Hardware", [(10.4, 2.98), (13.72, 2.98)], 2.62)
    g.ring("Accent", 13.65, 13.98, 2.9, 3.35, 0.08, 16)
    for i in range(8):
        g.bolt(E(45 * i) * 3.65 + V(0, 13.75, 0), (0, 1, 0), 0.26)
    for a in (0, 90, 180, 270):
        # a gusset on the horn
        n = E(a)
        side = FR(n * 3.2, (-n.z, 0, n.x), n)
        sg = 1 if (side.to_3x3() @ V(1, 0, 0)).y > 0 else -1
        pts = [(sg * 10.45, 0.0), (sg * 12.9, 0.0), (sg * 12.9, 1.2), (sg * 12.3, 1.2), (sg * 10.45, 0.45)]
        p.slab("Secondary", side @ Matrix.Translation((0, 0, -0.28)), pts if sg > 0 else pts[::-1], 0.56, 0.12)

    # ---- front barrel: a ribbed dark cover held by four bolted olive rails
    for i in range(6):
        y = 2.9 + i * 1.08
        g.ring("Hardware", y, y + 0.6, 2.8, 3.25, 0.12, 12)
    g.band("Accent", 5.95, 6.4, 3.45, 2.8, 0.08)
    for a in (0, 90, 180, 270):
        f = g.face_at(a, 3.05, 6.05)
        g.plate(f, 2.25, 6.5, t=0.55, pad=None)
        if a in (0, 180):
            p.slab("Secondary", f @ Matrix.Translation((0, 0.9, 0.5)), box(-0.95, -1.35, 0.95, 1.35, 0.25), 0.2, 0.07)
            g.number(f @ Matrix.Translation((0, 0.9, 0)) @ Matrix.Rotation(math.pi / 2 if a == 0 else -math.pi / 2, 4, "Z"), 0.7, 0.92)
            g.slots(f @ Matrix.Translation((0, -1.75, 0.5)), 3, 1.25, 0.65, h=0.34)
        else:
            g.latch(f @ Matrix.Translation((0, 1.0, 0.5)), 0.85)
            g.slots(f @ Matrix.Translation((0, -1.45, 0.5)), 3, 1.25, 0.7, h=0.36)

    # ---- the receiver: two faceted olive drums with a dark gap, bolted hatches on the facets
    g.band("Primary", -2.3, 2.45, 3.65, 2.8, 0.35)
    g.band("Primary", -7.3, -2.9, 3.6, 2.8, 0.35)
    g.ring("Detail", -2.8, -2.4, 2.8, 3.35)
    for a in (45, 135, 225, 315):
        for y, length in ((0.1, 3.3), (-5.1, 3.0)):
            f = g.face_at(a, 3.62 * C8, y)
            p.slab("Secondary", f, box(-0.95, -length / 2, 0.95, length / 2, 0.35), 0.24, 0.08)
            g.bolts(f, [(0.0, -length / 2 + 0.3)], 0.24, 0.24)
            g.slots(f @ Matrix.Translation((0, 0, 0.2)), 3, 1.0, 0.55, h=0.26)

    # ---- rear: ribbed neck, a clamp collar with latches, and the blast cone
    for i in range(2):
        y = -9.0 + i * 0.6
        g.ring("Detail" if i == 1 else "Hardware", y, y + 0.34, 2.8, 3.3, 0.08, 12)
    g.band("Secondary", -10.4, -9.2, 3.65, 2.8, 0.3)
    g.band("Accent", -7.86, -7.42, 3.45, 2.8, 0.08)
    for a in (0, 180, 270):
        g.latch(g.face_at(a, 3.65 * C8, -9.75), 0.85)
    g.ring8("Primary", [(-13.3, 4.05), (-10.9, 3.15), (-10.4, 3.15)], 2.8)
    g.band("Secondary", -14.0, -13.15, 4.35, 3.1, 0.22)
    g.ring8("Hardware", [(-13.9, 3.15), (-13.1, 3.0), (-11.3, 2.75)], 2.3)
    g.ring("Accent", -13.98, -13.7, 3.25, 3.65, 0.07, 14)
    for i in range(1, 8, 2):
        g.bolt(E(45 * i) * 3.9 + V(0, -14.0, 0), (0, -1, 0), 0.26)
    for a in (0, 90, 180, 270):
        g.slots(FR(E(a) * (3.56 * C8 - 0.1) + V(0, -12.0, 0), E(a) * 2.4 + V(0, 0.9 * C8, 0), Y), 3, 1.2, 0.65, h=0.3)

    # ---- the feed: a round drum on edge above the tube, five fat grenades through each face
    dy, dz = -3.0, 3.7
    turn = lambda s: Matrix.Translation((s * 1.9, dy, dz)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Z")
    spun(p, "Hardware", (-1.9, dy, dz), (1.9, dy, dz), [(0, 2.9), (1, 2.9)], 16)
    for s in (-1, 1):
        hoop(p, "Primary", -0.35, 0.35, 2.85, 3.35, 0.14, 16, turn(s))
    hoop(p, "Secondary", -0.45, 0.45, 2.8, 3.15, 0.1, 16, Matrix.Translation((0, dy, dz)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"))
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        y, z = dy + 1.9 * math.cos(a), dz + 1.9 * math.sin(a)
        for s in (-1, 1):
            # one end of the grenade through each face: a bone case, then its nose or its brass base
            at = lambda x: (s * x, y, z)
            spun(p, "Accent", at(1.8), at(2.6), [(0, 1.12), (1, 1.12)], 12)
            if (i < 2) == (s > 0):
                spun(p, "Primary", at(2.58), at(3.45), [(0, 1.02), (0.3, 0.92), (0.7, 0.6), (1, 0.28)], 12)
                spun(p, "Accent", at(3.4), at(3.62), [(0, 0.34), (1, 0.14)], 8)
                spun(p, "Hardware", at(2.3), at(2.62), [(0, 1.2), (1, 1.2)], 12)
            else:
                spun(p, "Detail", at(2.58), at(3.2), [(0, 1.2), (0.7, 1.2), (1, 1.0)], 12)
                spun(p, "Hardware", at(3.16), at(3.36), [(0, 0.5), (1, 0.5)], 8)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        g.bolt((0, dy + 3.15 * math.cos(a), dz + 3.15 * math.sin(a)), (0, math.cos(a), math.sin(a)), 0.26)
    for s in (-1, 1):
        spun(p, "Primary", (s * 1.8, dy, dz), (s * 2.7, dy, dz), [(0, 0.75), (1, 0.7)], 12)
        spun(p, "Detail", (s * 2.65, dy, dz), (s * 3.1, dy, dz), [(0, 0.55), (0.7, 0.55), (1, 0.4)], 6)
        # the foot that carries the drum, clamped to the tube
        f = FR((s * 2.3, dy, 1.5), (s, 0, 0), Z)
        p.slab("Primary", f, [(-2.0, -0.9), (2.0, -0.9), (1.1, 0.35), (-1.1, 0.35)], 0.6, 0.14)
        g.bolts(f, [(-1.2, -0.45), (1.2, -0.45)], 0.6, 0.27)
    p.slab("Secondary", FR((0, dy, 2.7), Z, Y), box(-2.3, -2.9, 2.3, 2.9, 0.5), 0.9, 0.2)

    # ---- the sight: a short scope on two clamp posts behind the drum
    zs = 5.0
    for y in (-10.0, -7.9):
        p.slab("Secondary", FR((0, y, 3.0), Z, Y), box(-0.7, -0.45, 0.7, 0.45, 0.2), 1.45, 0.12)
        p.slab("Detail", FR((0, y, zs - 1.0), Z, Y), box(-0.95, -0.35, 0.95, 0.35, 0.15), 0.6, 0.1)
    spun(p, "Hardware", (0, -11.6, zs), (0, -6.9, zs), [(0, 0.85), (0.05, 1.0), (0.18, 1.0), (0.22, 0.7), (0.68, 0.7), (0.74, 1.1), (0.98, 1.1), (1, 0.85)], 12)
    spun(p, "Accent", (0, -9.15, zs), (0, -8.75, zs), [(0, 0.82), (1, 0.82)], 12)
    spun(p, "Detail", (0, -6.92, zs), (0, -6.8, zs), [(0, 0.65), (1, 0.58)], 12)

    # ---- the underside: a ribbed cover and a bolted keel plate, no grips
    for y, length in ((-5.1, 3.6), (0.1, 4.2)):
        f = FR((0, y, -3.2), (0, 0, -1), Y)
        p.slab("Secondary", f, box(-1.35, -length / 2, 1.35, length / 2, 0.4), 0.65, 0.15)
        g.slots(f @ Matrix.Translation((0, 0, 0.6)), 4, 1.6, 0.75, h=0.36)
        g.bolts(f, [(sx * 1.05, sy * (length / 2 - 0.45)) for sx in (-1, 1) for sy in (-1, 1)], 0.65, 0.25)

    # ---- the bearings and the lifting eyes
    g.bearings()
    for a in (45, 135):
        g.eye(E(a) * 3.45 + V(0, 1.7, 0), E(a), 0.95)
    return b
