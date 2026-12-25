"""Horizon Breach: a siege railgun of two broad flat beams locked by four heavy clamps, three capacitor drums a side and a long scope.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.tier_siege import *  # noqa: F403

GRADE = "Siege"
MUZZLE = (0, 23.4, 0)
PAINTS = dict(PAINT)
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("*", (c,))] for c in CH}
PLAIN = 9800


class Siege:
    """The clean low pieces that the three siege railguns share. All of it goes into one `keep` node: nothing gets reduced."""

    def __init__(self, name):
        self.b = Remake(name, (10, 48, 10), PAINTS, MESHES)
        self.b.shine = dict(**LOOK)
        self.k = self.b.node("keep", soft=0)

    # places on a face: on flanks and tops the first way is along the gun, at the ends across it
    def side(self, s, x, y, z):
        return face((s * x, y, z), Y, Z, (s, 0, 0))

    def top(self, s, x, y, z):
        return face((x, y, s * z), Y, X, (0, 0, s))

    def end(self, s, x, y, z):
        return face((x, y, z), X, Z, (0, s, 0))

    def blk(self, ch, x0, x1, y0, y1, z0, z1, cut=0.3):
        """A bar along y with cut corners."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        pts = box(x0, z0, x1, z1, min(cut, (x1 - x0) * 0.3, (z1 - z0) * 0.3) if cut else 0)
        self.k.loft(ch, FLAT, [[(u, y, w) for u, w in pts] for y in (y0, y1)])

    def plate(self, ch, f, pts, t=0.3, c=0.1):
        """A thick slab that lies on a face: a sloped edge, and no face under it."""
        bm = self.k.mesh[ch]
        low = [bm.verts.new(f @ V(x, y, -0.03)) for x, y in pts]
        mid = [bm.verts.new(f @ V(x, y, t - c)) for x, y in pts]
        up = [bm.verts.new(f @ V(p.x, p.y, t)) for p in inset(pts, c)]
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((low[i], low[j], mid[j], mid[i]))
            bm.faces.new((mid[i], mid[j], up[j], up[i]))
        bm.faces.new(up)

    def rivet(self, f, x, y, z=0.0, r=0.34, ch="Accent"):
        """The huge domed rivet of the grade, without the face that lies on the plate."""
        bm = self.k.mesh[ch]
        n = 8 if r >= 0.46 else 6 if r >= 0.3 else 5
        rings = [
            [bm.verts.new(f @ V(x + math.cos(TAU * i / n) * r * k, y + math.sin(TAU * i / n) * r * k, z + h * r)) for i in range(n)]
            for k, h in ((1.0, -0.15), (0.72, 0.85))
        ]
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(rings[-1])

    def rivets(self, f, pts, z=0.0, r=0.34, ch="Accent"):
        for x, y in pts:
            self.rivet(f, x, y, z, r, ch)

    def stack(self, f, w, h, cut=0.6, t=0.42, step=0.45, r=0.34, spots=None, lower="Primary", upper="Secondary", at=(0, 0, 0)):
        """Two layers of slab with a stepped edge, riveted. Returns the frame on the top face."""
        f = f @ Matrix.Translation(at)
        o = box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3))
        self.plate(lower, f, o, t)
        self.plate(upper, f @ Matrix.Translation((0, 0, t)), [tuple(v) for v in inset(o, step)], t)
        if r:
            if spots is None:
                a, b = w / 2 - step - r * 1.5, h / 2 - step - r * 1.5
                spots = [(x, y) for x in (-a, a) for y in (-b, b)] if b > 0.15 else [(-a, 0), (a, 0)]
            self.rivets(f, spots, 2 * t, r)
        return f @ Matrix.Translation((0, 0, 2 * t))

    def key(self, f, w, h, d=0.4, ch="Accent", rivet=True):
        """A dovetail block that locks two slabs together."""
        a, b = w / 2, h / 2
        pts = [(-a, -b), (-a * 0.35, -b * 0.55), (a * 0.35, -b * 0.55), (a, -b), (a, b), (a * 0.35, b * 0.55), (-a * 0.35, b * 0.55), (-a, b)]
        bm = self.k.mesh[ch]
        low = [bm.verts.new(f @ V(x, y, -0.03)) for x, y in pts]
        up = [bm.verts.new(f @ V(x * 0.94, y * 0.92, d)) for x, y in pts]
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new((low[i], low[j], up[j], up[i]))
        bm.faces.new(up)
        if rivet:
            self.rivet(f, 0, 0, d, min(h * 0.24, 0.34), "Detail")

    def drum(self, ch, a, b, prof, sides=14):
        self.k.turned(ch, a, b, prof, sides)

    def can(self, ch, a, b, r, sides=14):
        self.drum(ch, a, b, [(0, r), (1, r)], sides)

    def ribs(self, ch, a, b, r, n, sides=12):
        """Recoil springs: a stack of thick discs on a core."""
        a, b = Vector(a), Vector(b)
        d = (b - a) / n
        for i in range(n):
            p = a + d * (i + 0.18)
            self.drum(ch, p, p + d * 0.64, [(0, r * 0.75), (0.45, r), (1, r * 0.75)], sides)

    def absorber(self, a, b, r=0.6, n=6):
        """A heavy shock absorber: sleeve, rod, spring discs and two eyes."""
        a, b = Vector(a), Vector(b)
        d = b - a
        u = d.normalized()
        self.drum("Primary", a, a + d * 0.4, [(0, r * 0.75), (0.1, r), (0.82, r), (0.84, r * 1.2), (1, r * 1.2)], 12)
        self.drum("Detail", a + d * 0.38, b, [(0, r * 0.45), (1, r * 0.45)], 8)
        self.ribs("Accent", a + d * 0.42, a + d * 0.86, r * 0.95, n, 10)
        self.drum("Primary", a + d * 0.86, b, [(0, r * 1.2), (0.5, r * 1.2), (1, r * 0.8)], 12)
        for e, k in ((a, -1), (b, 1)):
            self.drum("Hardware", e - u * 0.2, e + u * 0.2, [(0, r * 0.95), (1, r * 0.95)], 10)

    def tube(self, pts, r=0.32, ch="Hardware", every=2.6, cuff="Detail"):
        """A hose with a port on both ends and a clamp every few studs."""
        P = [Vector(p) for p in pts]
        pipe(self.k, ch, P, r, 6, 1)
        for a, c in zip(P, P[1:]):
            d = c - a
            n = int(d.length / every)
            for i in range(n):
                m = a + d * (i + 1) / (n + 1)
                u = d.normalized()
                self.drum(cuff, m - u * 0.25, m + u * 0.25, [(0, r * 1.5), (1, r * 1.5)], 8)
        for p in P[1:-1]:
            self.drum("Hardware", p - V(0.0, 0.4, 0), p + V(0.0, 0.4, 0), [(0, r * 1.25), (0.5, r * 1.55), (1, r * 1.25)], 8)
        for a, c in ((P[0], P[1]), (P[-1], P[-2])):
            u = (c - a).normalized()
            self.drum("Accent", a - u * 0.1, a + u * 0.55, [(0, r * 1.6), (1, r * 1.45)], 8)

    def buttress(self, a, b, out, rise, w=0.6, ch="Primary"):
        """A stepped rib: from a on a wall it rises by `rise`, and falls to the wall at b."""
        a, b, out = Vector(a), Vector(b), Vector(out).normalized()
        u = b - a
        L = u.length
        u.normalize()
        n = u.cross(out).normalized()
        pts = [(0, -0.05), (L, -0.05), (L, rise * 0.22), (L * 0.55, rise * 0.55), (L * 0.36, rise), (0, rise)]
        self.k.loft(ch, FLAT, [[a + u * x + out * y + n * s * w / 2 for x, y in pts] for s in (-1, 1)])
        for s in (-1, 1):
            f = face(a + n * s * w / 2, u, out, n * s)
            x = L * 0.22 if (f.to_3x3() @ V(1, 0, 0)).dot(u) > 0 else -L * 0.22
            y = rise * 0.42 if (f.to_3x3() @ V(0, 1, 0)).dot(out) > 0 else -rise * 0.42
            self.rivet(f, x, y, 0, min(0.26, rise * 0.24))

    def bearing(self, x0=1.2, r=2.3):
        """The round black bearing to the mech, the same on both sides."""
        for s in (1, -1):
            self.drum("Hardware", (s * x0, 0, 0), (s * 4.72, 0, 0), [(0, r * 0.8), (0.55, r * 0.8), (0.58, r * 0.66), (0.72, r * 0.66), (0.76, r), (0.97, r), (1, r * 0.93)], 16)
            self.drum("Primary", (s * 4.66, 0, 0), (s * 4.86, 0, 0), [(0, r * 0.62), (1, r * 0.58)], 14)
            self.drum("Accent", (s * 4.8, 0, 0), (s * 4.98, 0, 0), [(0, r * 0.34), (1, r * 0.27)], 14)
            f = self.side(s, 4.72, 0, 0)
            for i in range(6):
                a = TAU * (i + 0.5) / 6
                self.rivet(f, math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, 0.0, 0.22, "Detail")


def build():
    j = Siege("SiegeRailgun")

    # ------------- the breech: a black core, stepped slabs above and below
    j.blk("Hardware", -2.3, 2.3, -21.6, -6.4, -2.6, 2.6, 0.6)
    for s in (1, -1):
        j.blk("Primary", -3.5, 3.5, -20.4, -7.6, s * 2.5, s * 3.05, 0.2)
        for y, w in ((-17.4, 5.6), (-10.8, 5.6)):
            f = j.top(s, 0, y, 3.05)
            j.stack(f, w, 6.4, 1.1, 0.34, 0.5, 0.42)
        j.key(j.top(s, 0, -14.1, 3.05), 2.6, 1.7, 0.75)
        for x in (-2.0, 2.0):
            j.key(j.top(s, x, -14.1, 3.05) , 2.0, 0.9, 0.45, "Detail", False)

    # ------------- three capacitor drums on each flank, between two armor lintels
    for s in (1, -1):
        for y in (-17.6, -14.1, -10.6):
            x = s * 3.05
            j.can("Secondary", (x, y, -2.2), (x, y, 2.2), 1.4)
            j.can("Accent", (x, y, -0.45), (x, y, 0.45), 1.6)
            for z in (-1.45, 1.45):
                j.can("Hardware", (x, y, z - 0.22), (x, y, z + 0.22), 1.54)
            j.rivet(j.side(s, 4.65, y, 0), 0, 0, -0.02, 0.34, "Detail")
        for k in (1, -1):
            j.blk("Primary", s * 2.0, s * 4.45, -19.4, -8.8, k * 1.95, k * 2.75, 0.25)
            j.blk("Secondary", s * 4.1, s * 4.75, -18.9, -9.3, k * 2.05, k * 2.65, 0.2)
            f = j.side(s, 4.75, -14.1, k * 2.35)
            j.rivets(f, [(x, 0) for x in (-4.0, -1.35, 1.35, 4.0)], -0.02, 0.28)
        # two rods that carry the current to the yoke
        j.tube([(s * 2.2, -8.4, 1.0), (s * 3.3, -7.6, 1.0), (s * 3.3, -5.0, 1.0), (s * 1.7, -2.0, 1.0)], 0.3)
        j.tube([(s * 2.2, -8.4, -1.0), (s * 3.3, -7.6, -1.0), (s * 3.3, -5.0, -1.0), (s * 1.7, -2.0, -1.0)], 0.3)

    # ------------- the front collar of the breech, and the butt with its buffers
    j.blk("Primary", -3.3, 3.3, -8.4, -6.6, -3.7, 3.7, 0.9)
    j.blk("Secondary", -2.7, 2.7, -6.65, -5.7, -3.1, 3.1, 0.8)
    f = j.end(1, 0, -6.6, 0)
    j.rivets(f, [(x, z) for x in (-2.75, 2.75) for z in (-2.6, 2.6)], 0, 0.36)
    j.blk("Primary", -3.6, 3.6, -22.4, -20.4, -4.2, 4.2, 1.2)
    f = j.end(-1, 0, -22.4, 0)
    g = j.stack(f, 6.2, 7.4, 1.4, 0.3, 0.55, 0.45, lower="Secondary", upper="Primary")
    j.key(g, 2.4, 2.0, 0.5)
    for z in (-2.1, 2.1):
        j.drum("Hardware", (0, -22.9, z), (0, -23.5, z), [(0, 0.55), (1, 0.55)], 10)
        j.can("Accent", (0, -23.35, z), (0, -23.98, z), 0.85)
    for k in (1, -1):
        for s in (1, -1):
            j.rivet(j.top(k, s * 1.9, -21.4, 4.2), 0, 0, -0.03, 0.36)

    # ------------- the yoke: the first of the four clamps, with the bearing
    j.blk("Primary", -1.9, 1.9, -2.6, 2.6, -3.0, 3.0, 0.5)
    j.bearing(1.2, 2.3)
    for s in (1, -1):
        g = j.stack(j.top(s, 0, 0, 3.0), 4.2, 4.2, 0.9, 0.24, 0.4, 0.3)
        j.key(g, 1.6, 1.0, 0.3)

    # ------------- buttress ribs that hold the yoke to the beams
    for s in (1, -1):
        for k in (1, -1):
            j.buttress((s * 2.2, 2.5, k * 2.15), (s * 2.2, 5.5, k * 2.15), (s, 0, 0), 1.5, 0.6, "Secondary")

    # ------------- the two flat beams, thick at the root and thinner to the muzzle
    for s in (1, -1):
        j.blk("Detail", -0.55, 0.55, -5.7, 23.0, s * 0.78, s * 1.2, 0.1)
        j.blk("Hardware", -1.5, 1.5, -5.7, 22.4, s * 1.1, s * 1.75, 0.2)
        for y0, y1, w, z in ((-5.7, 6.0, 2.25, 2.8), (7.2, 12.4, 2.05, 2.55), (13.4, 18.2, 1.85, 2.35), (19.4, 22.2, 1.65, 2.15)):
            j.blk("Secondary", -w, w, y0, y1, s * 1.55, s * z, 0.3)
            if y1 - y0 > 4:
                g = j.top(s, 0, (y0 + y1) / 2, z)
                L = (y1 - y0) / 2 - 0.5
                j.plate("Primary", g, box(-L, -w + 0.55, L, w - 0.55, 0.4), 0.3)
                j.rivets(g, [(u, v) for u in (-L + 0.6, L - 0.6) for v in (-w + 1.05, w - 1.05)], 0.3, 0.25, "Detail")
                for x in (1, -1):
                    h = j.side(x, w, (y0 + y1) / 2, s * (1.55 + z) / 2)
                    j.rivets(h, [(-L + 0.6, 0), (L - 0.6, 0)] if L < 3 else [(-L + 0.4, 0), (0, 0), (L - 0.4, 0)], -0.02, 0.3)
        # the muzzle block of a beam
        j.blk("Primary", -2.0, 2.0, 21.6, 23.2, s * 0.95, s * 3.2, 0.5)
        j.blk("Hardware", -1.5, 1.5, 23.15, 23.85, s * 1.1, s * 2.75, 0.4)
        f = j.end(1, 0, 23.2, s * 2.95)
        j.rivets(f, [(-1.2, 0), (1.2, 0)], -0.1, 0.0 + 0.2, "Detail")
        for x in (1, -1):
            h = j.side(x, 2.0, 22.4, s * 2.05)
            j.rivet(h, 0, 0, -0.02, 0.4)

    # ------------- three heavy clamps: posts across the gap, stepped caps, a key on each flank
    for y, x, z in ((6.6, 2.2, 2.9), (12.9, 2.0, 2.65), (18.8, 1.8, 2.45)):
        for s in (1, -1):
            j.blk("Primary", s * (x - 0.15), s * (x + 0.65), y - 0.85, y + 0.85, -z - 0.1, z + 0.1, 0.25)
            j.key(j.side(s, x + 0.65, y, 0), 1.6, 2.5, 0.42)
            j.blk("Primary", -x - 0.85, x + 0.85, y - 1.0, y + 1.0, s * (z - 0.05), s * (z + 0.6), 0.25)
            f = j.top(s, 0, y, z + 0.6)
            j.plate("Secondary", f, box(-0.72, -x - 0.35, 0.72, x + 0.35, 0.3), 0.32)
            j.rivets(f, [(0, v) for v in (-x + 0.3, 0, x - 0.3)], 0.32, 0.34)

    # ------------- the scope, as long as the breech, on three posts
    j.drum("Primary", (0, -19.2, 4.25), (0, -1.6, 4.25), [(0, 0.55), (0.04, 0.72), (0.16, 0.72), (0.18, 0.48), (0.8, 0.48), (0.82, 0.72), (1, 0.72)], 12)
    for y, ch, r in ((-18.3, "Accent", 0.86), (-15.9, "Hardware", 0.75), (-13.4, "Detail", 0.62), (-10.9, "Detail", 0.62), (-8.4, "Detail", 0.62), (-5.0, "Hardware", 0.75), (-2.3, "Accent", 0.9)):
        j.can(ch, (0, y - 0.32, 4.25), (0, y + 0.32, 4.25), r)
    j.drum("Hardware", (0, -1.7, 4.25), (0, -1.2, 4.25), [(0, 0.55), (1, 0.55)], 10)
    for y, z0 in ((-17.4, 3.6), (-10.9, 3.6), (-1.0 - 1.4, 3.8)):
        j.blk("Hardware", -0.34, 0.34, y - 0.5, y + 0.5, z0 - 0.3, 3.95, 0.1)
        j.blk("Detail", -0.7, 0.7, y - 0.65, y + 0.65, z0 - 0.1, z0 + 0.28, 0.1)

    # ------------- under the breech, against the weight of the scope: two recoil springs
    for x in (-1.5, 1.5):
        j.absorber((x, -19.3, -4.25), (x, -8.0, -4.25), 0.66, 7)
        for y in (-19.3, -8.0):
            j.blk("Hardware", x - 0.4, x + 0.4, y - 0.45, y + 0.45, -4.3, -3.0, 0.12)
    return j.b
