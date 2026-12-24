"""Lamp Post: a garage-built railgun with two slim round rails in cobalt sleeves and a row of four tall cells standing on its back.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_street import V

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
PAINTS = {"Primary": "#1f4fc4", "Secondary": "#eceef0", "Accent": "#a8743e", "Hardware": "#141519", "Gold": "#4a4e57", "Detail": "#c2c8d0"}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Gold"))],
    "Detail": [("*", ("Detail",))],
}
PLAIN = 9800


class Street:
    """The clean low pieces that the three street railguns share. All of it goes into one `keep` node: nothing gets reduced."""

    def __init__(self, name):
        self.b = Remake(name, (10, 48, 10), PAINTS, MESHES)
        self.b.shine = dict(Primary=(0.45, 0.24), Secondary=(0.15, 0.22), Accent=(1.0, 0.2), Hardware=(0.65, 0.42), Gold=(0.7, 0.4), Detail=(1.0, 0.25))
        self.k = self.b.node("keep", soft=0)

    def side(self, s, x, y, z):
        return face((s * x, y, z), Y, Z, (s, 0, 0))

    def top(self, s, x, y, z):
        return face((x, y, s * z), X, Y, (0, 0, s))

    def end(self, s, x, y, z):
        return face((x, y, z), X, Z, (0, s, 0))

    def blk(self, ch, x0, x1, y0, y1, z0, z1, cut=0.3):
        pts = box(x0, z0, x1, z1, min(cut, (x1 - x0) * 0.3, (z1 - z0) * 0.3) if cut else 0)
        self.k.loft(ch, FLAT, [[(u, y, w) for u, w in pts] for y in (y0, y1)])

    def bar(self, ch, stations, cut=0.3):
        """A bar along y that changes: (y, x0, x1, z0, z1)."""
        self.k.loft(ch, FLAT, [[(u, y, w) for u, w in box(x0, z0, x1, z1, min(cut, (x1 - x0) * 0.3, (z1 - z0) * 0.3))] for y, x0, x1, z0, z1 in stations])

    def plate(self, ch, f, w, h, t=0.3, cut=0.4):
        """A plate that lies on something: cut corners, sloped edges, and no face underneath."""
        o = box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3))
        bm = self.k.mesh[ch]
        low = [bm.verts.new(f @ V(x, y, -0.02)) for x, y in o]
        top = [bm.verts.new(f @ V(x * (1 - 0.16 / w), y * (1 - 0.16 / h), t)) for x, y in o]
        for i in range(len(o)):
            j = (i + 1) % len(o)
            bm.faces.new((low[i], low[j], top[j], top[i]))
        bm.faces.new(top)

    def drum(self, ch, a, b, prof, sides=8):
        self.k.turned(ch, a, b, prof, sides)

    def rod(self, ch, a, b, r, sides=8):
        self.drum(ch, a, b, [(0, r), (1, r)], sides)

    def collar(self, ch, c, axis, r, w=0.5, sides=8):
        c, a = Vector(c), Vector(axis).normalized()
        self.drum(ch, c - a * w / 2, c + a * w / 2, [(0, r - 0.08), (0.5, r), (1, r - 0.08)], sides)

    def vband(self, c, axis, r, w=0.6, at=(1, 0, 0), sides=8):
        """A V-band clamp: chrome band with a dark groove and its T-bolt."""
        c, a = Vector(c), Vector(axis).normalized()
        self.drum("Detail", c - a * w / 2, c + a * w / 2, [(0, r), (0.3, r + 0.2), (0.7, r + 0.2), (1, r)], sides)
        u = Vector(at)
        u = (u - a * u.dot(a)).normalized()
        o, t = c + u * (r + 0.28), a.cross(u)
        self.rod("Gold", o - t * 0.55, o + t * 0.55, 0.2, 4)

    def stud(self, f, x, y, z, r=0.24, ch="Detail"):
        bm = self.k.mesh[ch]
        low, top = (
            [bm.verts.new(f @ V(x + math.cos(TAU * i / 4) * r * k, y + math.sin(TAU * i / 4) * r * k, z + h)) for i in range(4)]
            for k, h in ((1.0, -0.06), (0.75, 0.22))
        )
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
        bm.faces.new(top)

    def studs(self, f, w, h, z, r=0.22, ch="Detail"):
        for x in (-w / 2, w / 2):
            for y in (-h / 2, h / 2):
                self.stud(f, x, y, z, r, ch)

    def hole(self, f, x, y, z, r=0.34):
        """A drilled hole: a chrome dimple ring with a dark floor."""
        def ring_(k, h):
            return [f @ V(x + math.cos(TAU * i / 8) * r * k, y + math.sin(TAU * i / 8) * r * k, z + h) for i in range(8)]

        for ch, low, top in (("Detail", ring_(1.45, -0.06), ring_(1.15, 0.14)), ("Hardware", ring_(0.85, 0.1), ring_(0.8, 0.18))):
            bm = self.k.mesh[ch]
            lo, hi = [bm.verts.new(v) for v in low], [bm.verts.new(v) for v in top]
            for i in range(8):
                bm.faces.new((lo[i], lo[(i + 1) % 8], hi[(i + 1) % 8], hi[i]))
            bm.faces.new(hi)

    def louvres(self, f, w, h, n, ch="Primary"):
        """A vented cover; the slots run along u."""
        self.plate(ch, f, w, h, 0.28, 0.45)
        step = (h - 0.5) / n
        x = w / 2 - 0.55
        for i in range(n):
            y = -h / 2 + 0.25 + step * (i + 0.5)
            self.k.slab("Hardware", f @ Matrix.Translation((0, y - step * 0.16, 0.24)), box(-x, -step * 0.22, x, step * 0.2), 0.12, 0.02)
            m = f @ Matrix.Translation((0, y + step * 0.14, 0.3)) @ Matrix.Rotation(math.radians(22), 4, "X")
            self.k.slab(ch, m, box(-x - 0.1, -step * 0.17, x + 0.1, step * 0.19), 0.2, 0.04)
        self.studs(f, w - 0.5, h - 0.5, 0.28, 0.18)

    def drilled(self, f, w, h, spots, r=0.34, ch="Primary", t=0.3):
        self.plate(ch, f, w, h, t, min(w, h) * 0.24)
        for x, y in spots:
            self.hole(f, x, y, t, r)

    def stripes(self, f, length, gap=0.3, w=0.34, z=0.0):
        """The twin racing stripe, running along u."""
        for s in (1, -1):
            self.k.slab("Secondary", f @ Matrix.Translation((0, s * (gap + w) / 2, z - 0.04)), box(-length / 2, -w / 2, length / 2, w / 2), 0.2, 0.03)

    def arcstripes(self, y0, y1, z, r, mid, w=0.36, gap=0.22):
        """The twin stripe lying on a round body along y, centred on the angle `mid`."""
        for s in (1, -1):
            a0 = math.radians(mid) + s * gap / 2 / r
            A = [a0, a0 + s * w / r]
            rings = []
            for y in (y0, y1):
                rings.append(
                    [(math.cos(a) * (r + 0.17), y, z + math.sin(a) * (r + 0.17)) for a in A]
                    + [(math.cos(a) * (r - 0.12), y, z + math.sin(a) * (r - 0.12)) for a in reversed(A)]
                )
            self.k.loft("Secondary", FLAT, rings)

    def tip(self, a, d, L, r):
        """The end of a polished pipe: chrome, heat tint, a rolled lip and a dark mouth."""
        a, d = Vector(a), Vector(d).normalized()
        self.rod("Detail", a, a + d * L * 0.45, r, 8)
        self.rod("Accent", a + d * L * 0.45, a + d * L * 0.78, r + 0.01, 8)
        e = a + d * L
        self.drum("Detail", a + d * L * 0.78, e, [(0, r), (0.5, r * 1.2), (1, r * 1.12)], 8)
        self.rod("Hardware", e - d * 0.1, e + d * 0.06, r * 0.72, 8)

    def pipe(self, pts, r=0.45, ch="Detail", smooth=2, sides=6):
        return pipe(self.k, ch, pts, r, sides, smooth)

    def coilover(self, a, b, R=0.62, turns=4, per=6, sides=3):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        L = (b - a).length
        self.rod("Hardware", a, a + d * L * 0.55, R * 0.55, 8)
        self.rod("Detail", a + d * L * 0.5, b, R * 0.34, 8)
        coil(self.k, "Secondary", a + d * L * 0.16, b - d * L * 0.16, R, turns, R * 0.3, sides, per)
        for e, k in ((a + d * L * 0.12, "Accent"), (b - d * L * 0.12, "Primary")):
            self.collar(k, e, d, R * 1.28, 0.42)
        u = d.orthogonal().normalized()
        if abs(d.x) < 0.5:
            u = Vector(X)
        for e in (a, b):
            self.rod("Gold", e - u * R * 0.8, e + u * R * 0.8, R * 0.55, 6)

    def hose(self, pts, r=0.3, ch="Hardware", every=2.4):
        """A hose with a red-bronze and a blue end fitting and a clamp every few studs."""
        P = pipe(self.k, ch, pts, r, 4, 2)
        far, last = 0.0, P[0]
        for i in range(1, len(P) - 2):
            far += (P[i] - last).length
            last = P[i]
            if far > every:
                far = 0
                t = (P[i + 1] - P[i - 1]).normalized()
                self.rod("Detail", P[i] - t * 0.22, P[i] + t * 0.22, r * 1.5, 6)
        for (a, c), k in (((P[0], P[1]), "Accent"), ((P[-1], P[-2]), "Primary")):
            t = (c - a).normalized()
            self.drum(k, a - t * 0.1, a + t * 0.75, [(0, r * 1.7), (1, r * 1.7)], 6)
            self.rod("Detail", a + t * 0.7, a + t * 1.1, r * 1.35, 8)

    def bearing(self, x0=1.3, r=2.15):
        """The round black bearing to the mech, the same on both sides."""
        for s in (1, -1):
            self.drum("Hardware", (s * x0, 0, 0), (s * 4.74, 0, 0), [(0, r * 0.8), (0.45, r * 0.8), (0.5, r * 0.66), (0.66, r * 0.66), (0.7, r), (0.95, r), (1, r * 0.92)])
            self.collar("Primary", (s * (x0 + 0.55), 0, 0), X, r * 0.96, 0.55)
            self.drum("Detail", (s * 4.7, 0, 0), (s * 4.87, 0, 0), [(0, r * 0.62), (1, r * 0.58)])
            self.drum("Hardware", (s * 4.84, 0, 0), (s * 5.0, 0, 0), [(0, r * 0.34), (1, r * 0.28)])
            f = along((0, 0, 0), (s, 0, 0))
            for i in range(6):
                a = TAU * (i + 0.5) / 6
                self.stud(f, math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, 4.72, 0.2)


def build():
    g = Street("StreetRailgun")
    Z = 1.95

    # ---------------- two slim round rails: chrome core, cobalt sleeves, V-bands, copper contacts facing the gap
    for s in (1, -1):
        z = s * Z
        out = 90 if s > 0 else 270
        g.rod("Gold", (0, -4.6, z), (0, 9.6, z), 0.82, 8)
        g.rod("Gold", (0, 9.4, z), (0, 22.4, z), 0.68, 8)
        for y0, y1, r in ((-4.2, -1.0, 1.15), (0.0, 2.6, 1.15), (3.4, 6.4, 1.08), (9.4, 12.6, 0.9), (15.6, 18.4, 0.85)):
            g.drum("Primary", (0, y0, z), (0, y1, z), [(0, r - 0.14), (0.08, r), (0.92, r), (1, r - 0.14)], 12)
            g.arcstripes(y0 + 0.35, y1 - 0.35, z, r, out)
            g.arcstripes(y0 + 0.35, y1 - 0.35, z, r, 0, 0.26, 0.2)
            g.arcstripes(y0 + 0.35, y1 - 0.35, z, r, 180, 0.26, 0.2)
        for y in (3.0, 9.4, 15.6, 21.4):
            g.vband((0, y, z), Y, 1.0, 0.65, (0, 0, s))
        # the muzzle: a cobalt shoe, then heat tint
        g.drum("Primary", (0, 21.7, z), (0, 22.8, z), [(0, 1.0), (0.15, 1.2), (0.85, 1.2), (1, 1.05)])
        g.tip((0, 22.8, z), Y, 1.15, 0.85)
        g.blk("Accent", -0.3, 0.3, 2.8, 21.6, *sorted((s * 0.98, s * 1.2)), 0.08)

    # ---------------- three clamps: a drilled white plate on each flank and a saddle over each rail
    for y in (8.0, 14.2, 20.2):
        for t in (1, -1):
            f = g.side(t, 1.0, y, 0)
            g.plate("Secondary", f, 1.5, 5.4, 0.36, 0.45)
            for z in (-1.05, 1.05):
                g.hole(f, 0, z, 0.34, 0.3)
            for z in (-2.25, 2.25):
                g.stud(f, 0, z, 0.34, 0.25)
        for s in (1, -1):
            g.blk("Hardware", -1.3, 1.3, y - 0.55, y + 0.55, *sorted((s * 2.65, s * 3.35)), 0.25)
            g.blk("Primary", -0.7, 0.7, y - 0.4, y + 0.4, *sorted((s * 3.25, s * 3.65)), 0.15)

    # ---------------- the gearbox between cells and rails: louvred on the flanks, striped above and below
    g.blk("Hardware", -1.8, 1.8, -9.2, -4.4, -3.3, 3.0, 0.8)
    g.blk("Gold", -2.0, 2.0, -9.3, -8.7, -3.5, 3.2, 0.8)
    g.blk("Detail", -1.95, 1.95, -5.0, -4.22, -3.4, 3.1, 0.8)
    for t in (1, -1):
        g.louvres(g.side(t, 1.8, -6.85, -0.15), 3.5, 5.0, 4)
    for s in (1, -1):
        f = face((0, -6.85, s * 3.0 - (0.3 if s < 0 else 0)), Y, X, (0, 0, s))
        g.plate("Primary", f, 3.6, 2.8, 0.35, 0.4)
        g.stripes(f, 3.6, 0.34, 0.45, 0.35)
    # the middle between the rails at the bearing
    g.blk("Hardware", -1.35, 1.35, -4.4, 2.4, -1.05, 1.05, 0.3)
    g.blk("Detail", -1.5, 1.5, 1.7, 2.6, -1.15, 1.15, 0.3)
    g.bearing()

    # ---------------- the receiver under the cells
    g.blk("Hardware", -1.55, 1.55, -22.8, -9.2, -3.2, 0.0, 0.6)
    g.blk("Secondary", -2.0, 2.0, -23.0, -9.3, -0.1, 0.45, 0.2)
    g.blk("Gold", -1.7, 1.7, -23.0, -9.3, 0.4, 0.65, 0.08)
    for t in (1, -1):
        for y in (-19.7, -12.7):
            f = g.side(t, 1.55, y, -0.95)
            g.plate("Primary", f, 6.2, 2.5, 0.32, 0.55)
            g.stripes(f, 4.4, 0.26, 0.32, 0.32)
            g.studs(f, 5.3, 1.7, 0.32)
        g.blk("Detail", *sorted((t * 1.5, t * 2.1)), -16.6, -15.8, -2.4, 0.5, 0.15)
        # polished side pipe with three headers and heat tint at the back
        x = t * 2.75
        for y in (-12.2, -14.6, -17.0):
            g.pipe([(t * 1.4, y + 0.5, -2.4), (t * 2.6, y, -2.6), (x, y - 1.2, -3.35)], 0.36, "Detail", 2, 6)
            g.collar("Accent", (t * 1.85, y + 0.32, -2.47), (t, -0.35, -0.1), 0.6, 0.35, 6)
        g.drum("Detail", (x, -10.6, -3.45), (x, -21.4, -3.45), [(0, 0.3), (0.05, 0.75), (1, 0.78)])
        for y in (-11.8, -18.0):
            g.vband((x, y, -3.45), Y, 0.78, 0.6, (t, 0, 0))
        g.tip((x, -21.4, -3.45), (0, -1, 0), 2.4, 0.78)
        g.blk("Hardware", *sorted((t * 1.3, t * 2.6)), -20.6, -19.9, -3.4, -2.6, 0.1)
    # belly: drilled cover, two coil-overs
    f = g.top(-1, 0, -16.0, 3.15)
    g.drilled(f, 2.6, 13.0, [(0, y) for y in (-4.4, 0, 4.4)], 0.45)
    for x in (-0.95, 0.95):
        g.coilover((x, -21.8, -4.25), (x, -10.2, -4.25), 0.56, 5, 6, 3)
        for y in (-21.8, -10.2):
            g.blk("Gold", x - 0.4, x + 0.4, y - 0.45, y + 0.45, -4.3, -3.2, 0.15)

    # ---------------- four tall cells standing on its back
    for i, y in enumerate((-21.2, -17.8, -14.4, -11.0)):
        g.drum("Detail", (0, y, 0.55), (0, y, 1.1), [(0, 1.6), (0.6, 1.6), (1, 1.4)], 14)
        g.drum("Primary", (0, y, 1.05), (0, y, 4.0), [(0, 1.35), (0.07, 1.48), (0.93, 1.48), (1, 1.35)], 14)
        for z in (2.85, 3.45):
            g.drum("Secondary", (0, y, z), (0, y, z + 0.3), [(0, 1.62), (1, 1.62)], 14)
        g.drum("Detail", (0, y, 3.9), (0, y, 4.15), [(0, 1.58), (1, 1.58)], 14)
        g.drum("Detail", (0, y, 4.1), (0, y, 4.5), [(0, 1.46), (0.3, 1.42), (1, 0.95)], 14)
        g.rod("Hardware", (0, y, 4.45), (0, y, 4.8), 0.62, 10)
        g.rod("Accent", (0, y, 4.75), (0, y, 5.0), 0.34, 8)
        for t in (1, -1):
            f = g.side(t, 1.42, y, 1.95)
            g.hole(f, 0, 0, 0.0, 0.3)
    # bus bars between the terminals, and two hoses to the gearbox
    for y in (-19.5, -16.1, -12.7):
        g.blk("Gold", -0.22, 0.22, y - 1.4, y + 1.4, 4.45, 4.75, 0.05)
    for t in (1, -1):
        g.hose([(t * 0.5, -10.8, 4.6), (t * 1.4, -9.4, 4.55), (t * 1.5, -7.6, 4.25), (t * 1.2, -6.2, 3.1)], 0.3)
    # the breech door at the back
    g.blk("Detail", -2.0, 2.0, -23.4, -22.7, -3.5, 0.6, 0.7)
    f = g.end(-1, 0, -23.4, -1.45)
    g.drilled(f, 3.0, 3.6, [(x, y) for x in (-0.7, 0.7) for y in (-0.9, 0.9)], 0.34, "Primary", 0.35)
    g.studs(f, 3.4, 3.5, 0.0, 0.2)
    g.vband((0, -23.75, -1.45), Y, 0.3, 0.4, (0, 0, 1))
    return g.b
