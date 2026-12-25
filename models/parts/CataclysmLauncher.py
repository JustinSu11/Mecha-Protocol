"""Firebloom: a bazooka whose mouth has burst into eight thick petals around one glowing grenade, fed by a six-grenade drum.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#a3203f",
    "Secondary": "#ece0c4",
    "Accent": "#e8a62c",
    "Hardware": "#1b1920",
    "Detail": "#a9b0bd",
    "Glow": "#ff4a78",
}
GLOW = "#ff4a78"
MESHES = {c: [("*", (c,))] for c in PAINTS}
PLAIN = 10500
V = Vector


def out(deg):
    a = math.radians(deg)
    return V((math.cos(a), 0, math.sin(a)))


def at(deg, r, y):
    return out(deg) * r + V((0, y, 0))


def on(deg, r, y):
    """A frame on the round of the gun: u goes around, v along it, and it looks outwards."""
    e = out(deg)
    return face(at(deg, r, y), (-e.z, 0, e.x), Y, e)


class Gun:
    """`k` holds the clean low shapes that every mech carries, `o` what only shows close up."""

    def __init__(self, name, paints, seed=1):
        self.b = Remake(name, (14, 28, 14), paints, {c: [("*", (c,))] for c in paints})
        self.k = self.b.node("keep", soft=0)
        self.o = self.b.node("orn", soft=0, ornament=True)
        self.dice = random.Random(seed)
        # One small block of each color inside the gun. A mesh with nothing but kept and close-up faces would keep the
        # close-up ones, torn to shards, in the far model.
        q = self.b.node("core", soft=0)
        for i, ch in enumerate(paints):
            y = -3.0 + 0.8 * i
            q.loft(ch, FLAT, [[(x, y + v, z) for x, v in ((-0.32, 0), (0.32, 0), (0.32, 0.65), (-0.32, 0.65))] for z in (-0.32, 0.32)])

    def ring(self, ch, y0, y1, r, ri, sides=12, c=0.2, turn=None, q=None):
        turn = 180 / sides if turn is None else turn
        prof = [(y0, ri), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, ri)]
        rings = [[tuple(at(turn + 360 * i / sides, rr, y)) for i in range(sides)] for y, rr in prof]
        (q or self.k).loft(ch, FLAT, [*rings, rings[0]], caps=False)

    def lathe(self, ch, prof, sides=12, turn=None, q=None):
        turn = 180 / sides if turn is None else turn
        (q or self.k).loft(ch, FLAT, [[tuple(at(turn + 360 * i / sides, r, y)) for i in range(sides)] for y, r in prof])

    def rod(self, ch, a, b, r, sides=6, q=None):
        spun(q or self.k, ch, a, b, [(0, r), (1, r)], sides)

    def collar(self, ch, a, b, t, r, long=0.45, q=None):
        """A clamp around a rod, at the share `t` of its way."""
        a, b = V(a), V(b)
        d = (b - a).normalized()
        c = a.lerp(b, t)
        spun(q or self.k, ch, c - d * long / 2, c + d * long / 2, [(0, r * 0.85), (0.2, r), (0.8, r), (1, r * 0.85)], 6)

    def bolt(self, p, way, r=0.24, ch="Detail"):
        p, way = V(p), V(way).normalized()
        spun(self.o, ch, p - way * 0.1, p + way * r * 0.8, [(0, r), (0.55, r), (1, r * 0.6)], 6)
        spun(self.o, "Hardware", p - way * 0.14, p + way * r * 0.2, [(0, r * 1.45), (0.6, r * 1.45), (1, r * 1.2)], 8)

    def stud(self, p, way, r=0.3, ch="Accent"):
        """A clean stud that the far model keeps too."""
        p, way = V(p), V(way).normalized()
        spun(self.k, ch, p - way * 0.1, p + way * r * 0.8, [(0, r), (0.55, r), (1, r * 0.6)], 6)

    def chunk(self, ch, a0, a1, y0, y1, r0, r1, jag=0.45, c=0.22, q=None):
        """A broken piece of round armor with torn front and back edges, from angle a0 to a1 (radians)."""
        j0 = [self.dice.uniform(-jag, jag) for _ in range(5)]
        j1 = [self.dice.uniform(-jag, jag) for _ in range(5)]
        rings = []
        for i in range(5):
            a = a0 + (a1 - a0) * i / 4
            f, t = y0 + j0[i], y1 + j1[i]
            sec = [(f, r0), (f, r1 - c), (f + c, r1), (t - c, r1), (t, r1 - c), (t, r0)]
            rings.append([tuple(at(math.degrees(a), r, y)) for y, r in sec])
        (q or self.k).loft(ch, FLAT, rings)

    def boss(self, ch, deg, r, y, w, long, t=0.35, rim=None, close=False):
        """A bolted cover plate on top of armor, whose face lies at `r`."""
        f = on(deg, r - 0.25, y)
        shape = box(-w / 2, -long / 2, w / 2, long / 2, min(w, long) * 0.22)
        self.k.slab(ch, f, shape, 0.25 + t, 0.12)
        for i in (-1, 0, 1):
            u, v = w * 0.28, i * long * 0.22
            (self.o if close else self.k).loft(rim or "Hardware", f, [[(x, v + y, h) for x, y in ((-u, -0.13), (u, -0.13), (u, 0.13), (-u, 0.13))] for h in (t + 0.18, t + 0.38)])
        for u in (-1, 1):
            for v in (-1, 1):
                self.bolt(f @ V((u * (w / 2 - 0.3), v * (long / 2 - 0.3), 0.25 + t)), out(deg), 0.17)

    def blade(self, ch, deg, path, widths, thick, lift=0.0, keel=0.0, q=None):
        """A thick pointed plate along (y, r) points at one angle: petals and fins."""
        e = out(deg)
        side = V((-e.z, 0, e.x))
        rings = []
        for i, ((y, r), w) in enumerate(zip(path, widths)):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            d = (V((0, b[0] - a[0], 0)) + e * (b[1] - a[1])).normalized()
            n = side.cross(d)
            if n.dot(e) < 0:
                n = -n
            c = at(deg, r, y) + n * lift
            h = thick / 2
            sec = [(-w / 2, -h * 0.6), (-w / 2, h * 0.5), (-w * 0.2, h + keel), (w * 0.2, h + keel), (w / 2, h * 0.5), (w / 2, -h * 0.6), (w * 0.3, -h), (-w * 0.3, -h)]
            rings.append([tuple(c + side * u + n * v) for u, v in sec])
        (q or self.k).loft(ch, FLAT, rings)

    def strip(self, ch, deg, path, top, under):
        """A flat rib along (y, r, width) points, from `top` to `under` as measured towards the outside."""
        e = out(deg)
        side = V((-e.z, 0, e.x))
        rings = []
        for i, (y, r, w) in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            d = V((0, b[0] - a[0], 0)) + e * (b[1] - a[1])
            n = side.cross(d).normalized()
            if n.dot(e) < 0:
                n = -n
            c = at(deg, r, y)
            rings.append([tuple(c + side * u + n * v) for u, v in ((-w / 2, under), (-w / 2, top), (w / 2, top), (w / 2, under))])
        self.k.loft(ch, FLAT, rings)

    def grenade(self, a, b, r, band="Glow", nose="Secondary", rings=True):
        """A fat grenade from a to b: brass case, black groove, burning band and a blunt nose."""
        a, b = V(a), V(b)
        d = (b - a).normalized()
        spun(self.k, "Accent", a, a.lerp(b, 0.58), [(0, r * 0.92), (0.1, r * 1.05), (0.2, r * 1.05), (0.22, r * 0.9), (0.3, r), (1, r)], 10)
        spun(self.o, "Hardware", a.lerp(b, 0.57), a.lerp(b, 0.62), [(0, r * 0.9), (1, r * 0.9)], 10)
        spun(self.k, band, a.lerp(b, 0.61), a.lerp(b, 0.7), [(0, r * 0.99), (1, r * 0.99)], 10)
        spun(self.k, nose, a.lerp(b, 0.69), b, [(0, r), (0.4, r * 0.9), (0.75, r * 0.62), (1, r * 0.26)], 10)
        spun(self.o, "Hardware", a - d * 0.18, a + d * 0.12, [(0, r * 0.4), (1, r * 0.5)], 8)
        for t in (0.34, 0.46) if rings else ():
            spun(self.o if rings == "close" else self.k, "Detail", a.lerp(b, t), a.lerp(b, t + 0.045), [(0, r * 1.08), (1, r * 1.08)], 10)
        spun(self.o, "Detail", b - d * 0.1, b + d * 0.12, [(0, r * 0.22), (1, r * 0.14)], 10)

    def bearings(self, r0, rim="Primary"):
        """The round black bearing on both flanks, out to the edge of the block."""
        k = self.k
        for s in (-1, 1):
            spun(k, rim, (s * (r0 - 0.5), 0, 0), (s * (r0 + 0.7), 0, 0), [(0, 3.15), (0.7, 3.15), (1, 2.75)], 8)
            spun(k, "Hardware", (s * r0, 0, 0), (s * 6.0, 0, 0), [(0, 2.35), (1, 2.1)], 12)
            spun(k, "Hardware", (s * 5.75, 0, 0), (s * 6.75, 0, 0), [(0, 2.3), (0.2, 2.75), (0.85, 2.75), (1, 2.5)], 14)
            spun(k, "Accent", (s * 6.62, 0, 0), (s * 6.86, 0, 0), [(0, 1.95), (1, 1.85)], 14)
            spun(k, "Hardware", (s * 6.75, 0, 0), (s * 6.93, 0, 0), [(0, 1.45), (1, 1.4)], 14)
            spun(k, "Accent", (s * 6.85, 0, 0), (s * 7, 0, 0), [(0, 0.95), (1, 0.75)], 6)
            spun(self.o, "Detail", (s * 5.2, 0, 0), (s * 5.55, 0, 0), [(0, 2.25), (0.5, 2.5), (1, 2.25)], 32)
            for i in range(8):
                t = TAU * i / 8 + 0.39
                self.bolt((s * 6.74, math.cos(t) * 2.33, math.sin(t) * 2.33), (s, 0, 0), 0.22)

    def shard(self, deg, r, y, size, mark="Secondary"):
        """A broken piece of armor that circles the gun, with light on its torn side."""
        e = out(deg)
        f = face(at(deg, r, y), Y, (-e.z, 0, e.x), e)
        shape = [(-1.4, -0.2), (-0.55, -0.85), (0.4, -0.55), (1.45, -0.15), (0.65, 0.7), (-0.15, 0.45), (-0.9, 0.8)]
        shape = [((x + self.dice.uniform(-0.15, 0.15)) * size, (z + self.dice.uniform(-0.1, 0.1)) * size) for x, z in shape]
        if V((0, 1, 0)).cross(V((-e.z, 0, e.x))).dot(e) < 0:
            shape = [(-x, z) for x, z in shape][::-1]
        self.k.loft("Glow", f, [[(x * 1.04, z * 1.04, h) for x, z in shape] for h in (-0.22, 0.03)])
        self.k.slab("Primary", f, shape, 0.75, 0.13)
        self.k.loft(mark, f, [[(x, z, h) for x, z in ((-0.7 * size, 0), (0, -0.32 * size), (0.6 * size, 0), (0, 0.32 * size))] for h in (0.65, 0.95)])
        for x in (-0.6, 0.55):
            self.bolt(f @ V((x * size, 0.28 * size, 0.75)), e, 0.14)


def petals(g):
    for i in range(8):
        a = 45 * i + 22.5
        path = [(7.4, 4.35), (9.2, 4.75), (11.4, 5.55), (13.85, 6.85)]
        g.blade("Primary" , a, path, [3.0, 3.55, 2.9, 0.4], 0.8)
        g.blade("Secondary", a, [(8.3, 4.55), (9.4, 4.8), (11.4, 5.55), (13.3, 6.55)], [2.0, 2.5, 2.0, 0.3], 0.35, -0.42)
        g.blade("Accent", a, [(8.0, 4.48), (9.4, 4.82), (11.4, 5.55), (13.5, 6.65)], [0.75, 0.7, 0.55, 0.25], 0.35, 0.45)
        g.strip("Primary", a, ((9.0, 4.73, 0.95), (11.4, 5.55, 0.85), (12.75, 6.22, 0.3)), -0.5, -0.82)
        g.strip("Glow", a, ((9.5, 4.85, 0.34), (11.4, 5.55, 0.34), (12.3, 5.99, 0.14)), -0.74, -0.98)
        e = out(a)
        for y, r, u, d in ((9.0, 4.73, 0.85, (0.2, 1)), (10.6, 5.26, 0.9, (0.33, 1)), (12.0, 5.85, 0.66, (0.45, 1))):
            n = (e * d[1] - V((0, d[0], 0))).normalized()
            for s in (-1, 1):
                g.bolt(at(a, r, y) - n * 0.58 + V((-e.z, 0, e.x)) * s * u, -n, 0.19)
        # A hinge at the root, and a ram along the back of the petal.
        e = out(a)
        side = V((-e.z, 0, e.x))
        h = at(a, 4.6, 7.5)
        g.rod("Hardware", h - side * 1.55, h + side * 1.55, 0.55)
        for s in (-1, 1):
            spun(g.k, "Accent", h + side * s * 1.4, h + side * s * 1.8, [(0, 0.45), (0.7, 0.45), (1, 0.3)], 6)
        p0, p1 = at(a, 4.9, 6.6), at(a, 5.85, 10.7)
        g.rod("Detail", p0, p1, 0.24)
        g.rod("Hardware", p0, p0.lerp(p1, 0.55), 0.38)
        g.collar("Accent", p0, p1, 0.55, 0.52)
        g.collar("Hardware", p0, p1, 0.03, 0.55, 0.6)
        g.collar("Hardware", p0, p1, 0.97, 0.55, 0.6, g.o)
        for y, r in ((10.0, 5.6), (11.6, 6.15)):
            for s in (-0.85, 0.85):
                g.bolt(at(a, r - 0.1, y) + side * s, e, 0.19)


def heart(g):
    """The deep dark bore, and the grenade that burns in the middle of it."""
    g.ring("Hardware", 1.0, 8.9, 3.75, 3.15, 12, 0.15)
    g.lathe("Hardware", [(1.0, 3.3), (1.6, 3.3)], 16)
    g.ring("Accent", 6.3, 8.0, 4.65, 3.6, 12, 0.3)
    g.ring("Hardware", 8.0, 9.2, 4.05, 3.15, 12, 0.2)
    for i in range(16):
        g.bolt(at(22.5 * i + 11.25, 4.6, 7.15), out(22.5 * i + 11.25), 0.22)
        g.bolt(at(22.5 * i, 3.6, 9.22), Y, 0.17)
    g.lathe("Hardware", [(1.4, 1.0), (6.2, 1.0), (6.4, 1.9), (8.4, 2.05)], 12)
    g.lathe("Accent", [(8.3, 2.15), (9.0, 2.15)], 12)
    g.lathe("Glow", [(8.9, 1.6), (10.6, 1.65), (11.8, 1.4), (12.8, 0.92), (13.55, 0.35)], 12)
    for i in range(4):
        a = 90 * i + 45
        pipe(g.k, "Hardware", [at(a, 1.85, 8.6), at(a, 1.95, 10.6), at(a, 1.35, 12.4), at(a, 0.4, 13.5)], 0.27, 6, 1)
    g.ring("Accent", 10.1, 10.75, 1.95, 1.4, 12, 0.1)
    g.ring("Accent", 11.7, 12.15, 1.62, 1.1, 12, 0.08)
    for i in range(8):
        g.bolt(at(45 * i, 1.92, 10.42), out(45 * i), 0.17)
    g.lathe("Secondary", [(13.3, 0.55), (13.9, 0.2)], 8)


def barrel(g):
    g.lathe("Glow", [(-4.6, 3.45), (6.4, 3.45)], 16)
    for y in (-4.7, 5.6):
        g.ring("Hardware", y, y + 0.8, 3.9, 3.2, 12, 0.15)
    for y0, y1, turn in ((-4.0, -0.1, 0), (1.8, 5.7, 0)):
        for i in range(4):
            a = 90 * i + turn
            g.chunk("Primary", math.radians(a - 35), math.radians(a + 35), y0, y1, 3.4, 4.25, 0.4)
            g.boss("Secondary" if (i + int(y0)) % 2 else "Primary", a, 4.25, (y0 + y1) / 2, 2.2, 2.7, 0.3, "Accent")
    for i in range(4):
        # Two cracks stay open down to the core, two have a tie rod over them.
        a = 90 * i + 45
        if i % 2:
            for y in (-1.9, 3.6):
                g.chunk("Hardware", math.radians(a) - 0.25, math.radians(a) + 0.25, y - 0.3, y + 0.3, 3.3, 3.9, 0.1, 0.1)
            continue
        p0, p1 = at(a, 4.2, -4.6), at(a, 4.2, 6.6)
        g.rod("Hardware", p0, p1, 0.28)
        for t in (0.1, 0.5, 0.9):
            g.collar("Accent", p0, p1, t, 0.48)
        for t in (0.3, 0.7):
            g.collar("Detail", p0, p1, t, 0.45, 0.3, g.o)
    g.bearings(3.7)


def drum(g):
    """The feed: an open drum around the back of the gun with six fat grenades."""
    g.lathe("Hardware", [(-12.6, 2.6), (-4.4, 2.6)], 12)
    g.ring("Primary", -13.3, -11.7, 5.3, 1.5, 12, 0.4)
    g.ring("Accent", -12.2, -11.5, 5.55, 4.6, 12, 0.15)
    g.ring("Primary", -8.3, -7.1, 4.45, 2.4, 12, 0.3)
    g.ring("Hardware", -5.2, -4.3, 4.3, 2.4, 12, 0.2)
    for i in range(6):
        a = 60 * i + 30
        g.grenade(at(a + 30, 4.45, -11.6), at(a + 30, 4.45, -4.7), 1.5)
        # Between two grenades a tie rod with clamps, and a claw on the front plate.
        g.rod("Detail", at(a, 4.35, -11.8), at(a, 4.35, -7.6), 0.32)
        g.collar("Accent", at(a, 4.35, -11.8), at(a, 4.35, -7.6), 0.55, 0.52, 0.7)
        g.blade("Secondary", a, [(-8.4, 4.55), (-7.0, 4.65), (-5.6, 4.3)], [1.2, 1.1, 0.35], 0.55)
        g.boss("Secondary", a, 5.2, -12.5, 1.6, 1.2, 0.2, "Accent", close=True)
        g.bolt(at(a, 4.5, -7.1), Y, 0.26)
        g.bolt(at(a, 3.3, -4.32), Y, 0.2)
    # The back: a cap with a burning ring.
    g.lathe("Hardware", [(-13.7, 2.9), (-13.3, 3.3), (-13.0, 3.3)], 12)
    g.ring("Glow", -13.85, -13.6, 2.6, 1.8, 12, 0.05)
    g.lathe("Secondary", [(-13.9, 1.65), (-13.5, 1.75)], 12)
    g.lathe("Accent", [(-14.0, 0.7), (-13.85, 0.85)], 6)
    for i in range(8):
        g.stud(at(45 * i, 4.2, -13.32), (0, -1, 0), 0.34)
        g.bolt(at(45 * i + 22.5, 1.2, -13.92), (0, -1, 0), 0.17)


def storm(g):
    for y, a, r, size in ((-2.2, 68, 5.9, 0.95), (2.0, 128, 5.9, 1.15), (4.6, 45, 6.1, 1.0), (-2.1, 225, 6.0, 1.05), (3.4, 292, 5.9, 1.2), (5.0, 205, 6.15, 1.0), (-2.4, 318, 6.2, 1.0)):
        g.shard(a, r - 0.15, y, size * 1.15)


def build():
    g = Gun("CataclysmLauncher", PAINTS, 3)
    heart(g)
    petals(g)
    barrel(g)
    drum(g)
    storm(g)
    return g.b
