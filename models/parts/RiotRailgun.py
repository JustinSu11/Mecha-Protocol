"""Curfew: a needle of a riot railgun, two thin rails in white guards, four caged cells on each flank, two tail fins and a long scope.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
PAINTS = dict(COL)
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {c: [("*", (c,))] for c in CH}
PLAIN = 9800


def V(x, y, z):
    return Vector((x, y, z))


class Riot:
    """The clean low pieces that the three riot railguns share. All of it goes into one `keep` node: nothing gets reduced."""

    def __init__(self, name):
        self.b = Remake(name, (10, 48, 10), PAINTS, MESHES)
        look(self.b, **LOOK)
        self.k = self.b.node("keep", soft=0)

    # places on a face: the first way is along the gun on flanks and tops, across it at the ends
    def side(self, s, x, y, z):
        return face((s * x, y, z), Y, Z, (s, 0, 0))

    def top(self, s, x, y, z):
        return face((x, y, s * z), Y, X, (0, 0, s))

    def end(self, s, x, y, z):
        return face((x, y, z), X, Z, (0, s, 0))

    def hexa(self, ch, lo, hi):
        """A solid between two faces of the same number of points."""
        self.k.loft(ch, FLAT, [lo, hi])

    def blk(self, ch, x0, x1, y0, y1, z0, z1, cut=0.3):
        """A bar along y with cut corners."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        pts = box(x0, z0, x1, z1, min(cut, (x1 - x0) * 0.3, (z1 - z0) * 0.3) if cut else 0)
        self.k.loft(ch, FLAT, [[(u, y, w) for u, w in pts] for y in (y0, y1)])

    def taper(self, ch, stations, cut=0.25, s=1):
        """A bar along y that changes its section: (y, half width, inner z, outer z). s = -1 puts it under the middle."""
        rings = []
        for y, x, a, b in stations:
            rings.append([(u, y, w) for u, w in box(-x, min(s * a, s * b), x, max(s * a, s * b), min(cut, x * 0.4, abs(b - a) * 0.3))])
        self.k.loft(ch, FLAT, rings)

    def plate(self, ch, f, pts, t=0.3, c=0.09):
        """A thin plate that lies on a face: sloped edges, and no face under it."""
        bm = self.k.mesh[ch]
        mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        wide = max(abs(p[0] - mx) for p in pts) or 1
        high = max(abs(p[1] - my) for p in pts) or 1
        low = [bm.verts.new(f @ V(x, y, -0.03)) for x, y in pts]
        up = [bm.verts.new(f @ V(mx + (x - mx) * (1 - c / wide), my + (y - my) * (1 - c / high), t)) for x, y in pts]
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((low[i], low[j], up[j], up[i]))
        bm.faces.new(up)

    def rect(self, ch, f, w, h, t=0.3, cut=0.3, at=(0, 0, 0)):
        self.plate(ch, f @ Matrix.Translation(at), box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3)), t)

    def stud(self, f, x, y, z=0.0, r=0.26, ch="Detail"):
        """A hex bolt head without the face that lies on the plate."""
        bm = self.k.mesh[ch]
        low, up = (
            [bm.verts.new(f @ V(x + math.cos(TAU * i / 5) * r * k, y + math.sin(TAU * i / 5) * r * k, z + h)) for i in range(5)]
            for k, h in ((1.0, -0.06), (0.75, 0.26))
        )
        for i in range(5):
            bm.faces.new((low[i], low[(i + 1) % 5], up[(i + 1) % 5], up[i]))
        bm.faces.new(up)

    def row(self, f, a, b, n, z=0.0, r=0.26, ch="Detail"):
        for i in range(n):
            t = i / max(1, n - 1)
            self.stud(f, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z, r, ch)

    def warn(self, f, w, h, n, z=0.0):
        """The black and yellow edge of the grade: a yellow bar with slanted black stripes."""
        k = self.k

        def quad(ch, pts, lo, hi):
            k.loft(ch, f, [[(x, y, t) for x, y in pts] for t in (z + lo, z + hi)])

        quad("Accent", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], -0.03, 0.16)
        s = w / n
        for i in range(n):
            x = -w / 2 + s * i + s * 0.04
            quad("Primary", [(x, -h / 2 + 0.02), (x + s * 0.48, -h / 2 + 0.02), (x + s * 0.92, h / 2 - 0.02), (x + s * 0.44, h / 2 - 0.02)], 0.1, 0.24)

    def guard(self, f, w, h, lift, nx, ny, t=0.26):
        """A steel mesh guard: a bar frame and square mesh, on four bolted legs that stand on the face."""
        a, b = w / 2, h / 2

        def bar(ch, x0, y0, x1, y1, z, d):
            self.k.loft(ch, f, [[(x0, y0, q), (x1, y0, q), (x1, y1, q), (x0, y1, q)] for q in (z, z + d)])

        for y in (-b, b - t):
            bar("Hardware", -a, y, a, y + t, lift, 0.3)
        for x in (-a, a - t):
            bar("Hardware", x, -b + t, x + t, b - t, lift + 0.02, 0.26)
        for i in range(1, nx):
            x = -a + i * w / nx
            bar("Detail", x - 0.09, -b + 0.1, x + 0.09, b - 0.1, lift + 0.06, 0.3)
        for i in range(1, ny):
            y = -b + i * h / ny
            bar("Detail", -a + 0.1, y - 0.09, a - 0.1, y + 0.09, lift + 0.14, 0.3)
        for x in (-a + t / 2, a - t / 2):
            for y in (-b + t / 2, b - t / 2):
                bar("Hardware", x - 0.2, y - 0.2, x + 0.2, y + 0.2, -0.05, lift + 0.1)
                self.stud(f, x, y, lift + 0.28, 0.26)

    def drum(self, ch, a, b, prof, sides=14):
        self.k.turned(ch, a, b, prof, sides)

    def can(self, ch, a, b, r, sides=12):
        self.drum(ch, a, b, [(0, r * 0.86), (0.08, r), (0.92, r), (1, r * 0.86)], sides)

    def tube(self, pts, r=0.34, ch="Hardware", every=2.6, cuff="Detail"):
        """A bar or hose with a port on both ends and a clamp every few studs."""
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
            self.drum("Hardware", p - V(0.0, 0.4, 0), p + V(0.0, 0.4, 0), [(0, r * 1.25), (0.5, r * 1.5), (1, r * 1.25)], 8)
        for a, c in ((P[0], P[1]), (P[-1], P[-2])):
            u = (c - a).normalized()
            self.drum("Accent", a - u * 0.1, a + u * 0.6, [(0, r * 1.6), (1, r * 1.45)], 8)

    def hinge(self, f, x, y, w=1.8, r=0.32):
        """Three knuckles on a pin across a face."""
        for i, ch in enumerate(("Hardware", "Detail", "Hardware")):
            a = x - w / 2 + w / 3 * i
            self.drum(ch, f @ V(a + 0.03, y, r * 0.6), f @ V(a + w / 3 - 0.03, y, r * 0.6), [(0, r * 0.75), (0.15, r), (0.85, r), (1, r * 0.75)], 8)

    def bearing(self, x0=1.2, r=2.2):
        """The round black bearing to the mech, the same on both sides, with a yellow hub."""
        for s in (1, -1):
            self.drum("Primary", (s * x0, 0, 0), (s * 4.72, 0, 0), [(0, r * 0.78), (0.55, r * 0.78), (0.58, r * 0.64), (0.72, r * 0.64), (0.76, r), (0.96, r), (1, r * 0.92)], 16)
            self.drum("Detail", (s * 4.68, 0, 0), (s * 4.86, 0, 0), [(0, r * 0.6), (1, r * 0.56)], 16)
            self.drum("Accent", (s * 4.82, 0, 0), (s * 4.96, 0, 0), [(0, r * 0.34), (1, r * 0.28)], 14)
            f = self.side(s, 4.72, 0, 0)
            for i in range(6):
                a = TAU * (i + 0.5) / 6
                self.stud(f, math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, 0.0, 0.2)

    def clamp(self, y, inner, outer, x=1.25, wide=0.55):
        """A clamp that joins the two rails: a post on each flank, a yellow cap over each rail, bolts."""
        for s in (1, -1):
            self.blk("Hardware", s * (x - 0.1), s * (x + 0.42), y - wide, y + wide, -outer - 0.2, outer + 0.2, 0.15)
            f = self.side(s, x + 0.42, y, 0)
            for z in (-(inner + outer) / 2, (inner + outer) / 2):
                self.stud(f, 0, z, 0, 0.3)
        for s in (1, -1):
            self.blk("Accent", -x - 0.6, x + 0.6, y - wide - 0.15, y + wide + 0.15, s * (outer + 0.05), s * (outer + 0.6), 0.2)
            f = self.top(s, 0, y, outer + 0.6)
            for u in (-0.85, 0.85):
                self.stud(f, 0, u, 0, 0.27)


def build():
    j = Riot("RiotRailgun")

    # ------------- the breech: a black core with hinged white shields on top and below
    j.blk("Hardware", -1.9, 1.9, -20.6, -5.6, -2.3, 2.3, 0.5)
    for s in (1, -1):
        j.taper("Secondary", [(-19.6, 1.3, 2.25, 2.9), (-17.6, 2.1, 2.25, 3.2), (-9.0, 2.1, 2.25, 3.2), (-6.8, 1.5, 2.25, 2.8)], 0.35, s)
        f = j.top(s, 0, -16.2, 3.2)
        j.rect("Primary", f, 2.6, 2.9, 0.26, 0.4)
        for u in (-0.6, 0.15, 0.9):
            j.rect("Detail", f, 0.3, 2.0, 0.2, 0.05, (u, 0, 0.24))
        j.warn(j.top(s, 0, -13.3, 3.2) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 3.6, 1.0, 3)
        g = j.top(s, 0, -10.6, 3.2)
        j.rect("Primary", g, 2.6, 2.6, 0.24, 0.4)
        j.rect("Secondary", g, 1.9, 1.9, 0.2, 0.3, (0, 0, 0.22))
        for x in (-0.6, 0.6):
            j.row(g, (-0.6, x), (0.6, x), 2, 0.42, 0.22)
        j.hinge(j.top(s, 0, -7.7, 3.0), 0, 0, 1.0, 0.3)
        for x in (-1.65, 1.65):
            j.row(j.top(s, x, -13.3, 3.2), (-4.0, 0), (4.0, 0), 5, -0.03, 0.24)

    # ------------- four capacitor cells on each flank, under a mesh guard
    for s in (1, -1):
        for i in range(4):
            y = -18.1 + i * 2.75
            j.can("Secondary", (s * 2.85, y, -2.25), (s * 2.85, y, 2.25), 1.2, 10)
            for z in (-1.55, 1.55):
                j.can("Accent", (s * 2.85, y, z - 0.25), (s * 2.85, y, z + 0.25), 1.3, 10)
            for z in (-1, 1):
                j.can("Primary", (s * 2.85, y, z * 2.15), (s * 2.85, y, z * 2.75), 0.95, 8)
                j.drum("Detail", (s * 2.85, y, z * 2.7), (s * 2.85, y, z * 3.1), [(0, 0.4), (1, 0.3)], 6)
        for z in (-3.05, 3.05):  # bus bars that the terminals go into
            j.blk("Hardware", s * 1.7, s * 3.25, -19.0, -8.9, z - 0.22, z + 0.22, 0.1)
            j.blk("Detail", s * 1.55, s * 3.4, -19.35, -18.85, z - 0.37, z + 0.37, 0.1)  # its square bolted end
            for x in (2.0, 2.95):
                j.stud(j.end(-1, s * x, -19.35, z), 0, 0, 0, 0.24)
        f = j.side(s, 3.95, -14.0, 0)
        j.guard(f, 11.2, 3.0, 0.3, 7, 2)
        for x in (-5.45, 5.45):  # the guard's legs stand on two white end posts
            j.blk("Primary", s * 1.8, s * 4.0, -14.0 + s * 0 + x - 0.45, -14.0 + x + 0.45, -1.9, 1.9, 0.2)
        # in front of the cells: a shield plate with a warning edge down to the yoke
        g = j.side(s, 1.9, -7.4, 0)
        u = 1 if s > 0 else -1  # the face on the left looks the other way, so it runs backward
        j.plate("Secondary", g, [(u * y, z) for y, z in ((-1.3, -2.1), (1.5, -1.5), (1.5, 1.5), (-1.3, 2.1))][::u], 0.5, 0.15)
        j.warn(g @ Matrix.Translation((u * 0.55, 0, 0.5)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2.6, 0.8, 3)
        j.row(g, (u * -0.8, -1.4), (u * -0.8, 1.4), 3, 0.48, 0.25)

    # ------------- the tail: a buffer, a tube bumper and two fins that rise
    j.blk("Primary", -2.3, 2.3, -21.4, -19.4, -2.7, 2.7, 0.6)
    f = j.end(-1, 0, -21.4, 0)
    j.rect("Secondary", f, 3.4, 4.0, 0.3, 0.8)
    for x in (-1.25, 1.25):
        j.row(f, (x, -1.5), (x, 1.5), 3, 0.28, 0.27)
    j.can("Hardware", (0, -21.5, 0), (0, -22.5, 0), 1.05, 12)
    j.can("Accent", (0, -22.4, 0), (0, -23.1, 0), 1.25, 12)
    j.can("Primary", (0, -23.0, 0), (0, -23.6, 0), 0.7, 10)
    j.tube([(-1.7, -20.4, -2.6), (-1.7, -18.6, -3.7), (-1.7, -11.0, -3.7), (-1.7, -9.0, -2.9)], 0.36)
    j.tube([(1.7, -20.4, -2.6), (1.7, -18.6, -3.7), (1.7, -11.0, -3.7), (1.7, -9.0, -2.9)], 0.36)
    for y in (-18.2, -11.4):
        j.blk("Detail", -2.2, 2.2, y - 0.35, y + 0.35, -4.05, -3.35, 0.15)
        j.blk("Hardware", -0.5, 0.5, y - 0.3, y + 0.3, -3.5, -2.9, 0.1)
    for s in (1, -1):
        # stations of a fin: y, middle x and z, half height
        st = [(-9.6, 2.45, 3.4, 0.3), (-16.5, 2.45, 3.8, 0.8), (-23.7, 3.75, 3.6, 1.35)]  # it stands on the bus bar, above the cells

        def ring(y, x, z, h, t, grow=0.0, dz=0.0):
            d = V(-s * 0.62, 0, 0.78)  # up the fin
            n = V(s * 0.78, 0, 0.62)
            c = V(s * x, y, z + dz)
            return [c + n * a + d * b for a, b in ((-t, -h - grow), (t, -h - grow), (t, h + grow), (-t, h + grow))]

        j.k.loft("Secondary", FLAT, [ring(y, x, z, h, 0.27) for y, x, z, h in st])

        def on(y):
            a, c = (st[0], st[1]) if y > st[1][0] else (st[1], st[2])
            t = (y - a[0]) / (c[0] - a[0])
            return [a[i] + (c[i] - a[i]) * t for i in range(4)]

        for y0, y1, ch, t in ((-23.75, -21.4, "Accent", 0.36), (-20.6, -19.9, "Primary", 0.36), (-13.4, -12.2, "Primary", 0.4)):
            rows = []
            for y in (y0, y1):
                _, x, z, h = on(y)
                rows.append(ring(y, x, z, h, t, 0.06))
            j.k.loft(ch, FLAT, rows)
        d, n = V(-s * 0.62, 0, 0.78), V(s * 0.78, 0, 0.62)
        for y in (-22.6, -17.4, -11.2):
            _, x, z, h = on(y)
            for m in (1, -1):
                f = face(V(s * x, y, z) + n * m * 0.3, Y, d, n * m)
                j.stud(f, 0, 0, 0.06 if y < -21 else -0.02, 0.27)
        # a short brace from the buffer to the fin, behind the last cell
        _, x, z, h = on(-20.8)
        j.tube([V(s * 1.9, -20.5, 2.4), V(s * x, -20.8, z) - d * (h - 0.15)], 0.28)

    # ------------- the yoke that holds both rails and the bearing
    j.blk("Primary", -1.3, 1.3, -2.3, 2.3, -2.4, 2.4, 0.35)
    j.bearing(1.2, 2.2)
    for s in (1, -1):
        j.blk("Detail", -1.6, 1.6, -1.6, 1.6, s * 2.3, s * 3.05, 0.2)
        f = j.top(s, 0, 0, 3.05)
        for x in (-1.0, 1.0):
            j.row(f, (-1.0, x), (1.0, x), 2, 0, 0.26)

    # ------------- two thin rails: a black bar, a steel conductor to the gap, white guards in three steps
    for s in (1, -1):
        j.blk("Hardware", -0.65, 0.65, -5.8, 23.2, s * 1.1, s * 2.0, 0.15)
        j.blk("Detail", -0.3, 0.3, -5.3, 22.9, s * 0.9, s * 1.2, 0.08)
        for y0, y1, w, z in ((-5.7, 4.6, 1.05, 2.85), (5.6, 12.6, 0.95, 2.6), (13.9, 19.2, 0.88, 2.4)):
            j.taper("Secondary", [(y0, w * 0.8, 1.55, z - 0.35), (y0 + 0.6, w, 1.45, z), (y1 - 0.8, w, 1.45, z), (y1, w * 0.8, 1.55, z - 0.35)], 0.3, s)
            n = max(2, int((y1 - y0) / 3.2))
            for x in (1, -1):
                f = j.side(x, w, (y0 + y1) / 2, s * (1.45 + z) / 2)
                j.row(f, (-(y1 - y0) / 2 + 1.1, 0), ((y1 - y0) / 2 - 1.3, 0), n, -0.02, 0.24)
        # guards over the outside of the rails
        for y0, y1 in ((-4.9, -3.0), (6.6, 8.8), (16.6, 18.6)):
            z = 2.85 if y0 < 0 else (2.6 if y0 < 12 else 2.4)
            j.warn(j.top(s, 0, (y0 + y1) / 2, z), y1 - y0, 1.4, 3)
        g = j.top(s, 0, 10.6, 2.6)
        j.rect("Primary", g, 2.2, 1.2, 0.22, 0.25)
        j.row(g, (-0.6, 0), (0.6, 0), 2, 0.2, 0.22)
        # the tip
        j.taper("Primary", [(19.6, 0.9, 1.0, 2.35), (22.2, 0.75, 1.05, 2.05), (23.9, 0.4, 1.1, 1.5)], 0.2, s)
        j.taper("Accent", [(20.3, 1.02, 1.3, 2.42), (21.0, 0.99, 1.3, 2.35)], 0.2, s)
    for y, outer in ((3.9, 2.85), (13.2, 2.6), (19.5, 2.35)):
        j.clamp(y, 1.4, outer, 1.05, 0.5)

    # ------------- the long scope on two posts
    j.drum("Primary", (0, -12.4, 4.05), (0, 5.8, 4.05), [(0, 0.62), (0.03, 0.8), (0.17, 0.8), (0.2, 0.55), (0.76, 0.55), (0.8, 0.8), (1, 0.8)], 12)
    for y, ch in ((-11.7, "Accent"), (-9.3, "Detail"), (-7.15, "Detail"), (-5.0, "Detail"), (-2.4, "Accent"), (0.2, "Detail"), (3.0, "Detail"), (5.4, "Accent")):
        big = 0.8 if y < -9 or y > 2 else 0.66
        j.can(ch, (0, y - 0.3, 4.05), (0, y + 0.3, 4.05), big + 0.2, 12)
    j.drum("Detail", (0, 5.7, 4.05), (0, 6.05, 4.05), [(0, 0.55), (1, 0.45)], 10)
    for y, z0 in ((-9.3, 3.0), (0.2, 2.6)):
        j.blk("Hardware", -0.4, 0.4, y - 0.55, y + 0.55, z0 - 0.3, 3.75, 0.1)
        j.blk("Detail", -0.85, 0.85, y - 0.7, y + 0.7, z0 - 0.15, z0 + 0.3, 0.12)
        for x in (1, -1):
            j.stud(j.side(x, 0.4, y, (z0 + 3.9) / 2), 0, 0, 0, 0.24)

    # ------------- the knife under the muzzle: a slanted shield on three brackets
    for s in (1, -1):
        g = j.side(s, 0.18, 0, 0)
        u = 1 if s > 0 else -1
        pts = [(u * y, z) for y, z in ((6.6, -3.2), (21.6, -3.0), (17.5, -4.2), (13.6, -4.75), (9.6, -4.1))]
        j.plate("Secondary", g, pts[::u], 0.28, 0.12)
        for y, z in ((8.6, -3.55), (11.2, -3.8), (13.8, -4.1), (16.4, -3.75), (18.8, -3.4)):
            j.stud(g, u * y, z, 0.26, 0.24)
    j.blk("Primary", -0.34, 0.34, 6.4, 21.8, -3.35, -2.8, 0.1)
    for y in (8.0, 13.2, 18.0):
        j.blk("Hardware", -0.55, 0.55, y - 0.4, y + 0.4, -3.0, -1.9, 0.12)
        j.blk("Detail", -0.8, 0.8, y - 0.55, y + 0.55, -2.85, -2.45, 0.1)
    for y0, y1, z0, z1 in ((9.6, 13.6, -4.1, -4.75), (13.6, 17.5, -4.75, -4.2)):
        j.tube([(0, y0, z0), (0, y1, z1)], 0.25, "Accent", 9, "Accent")
    return j.b
