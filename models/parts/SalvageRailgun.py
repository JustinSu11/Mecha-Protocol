"""Girder Gun: a capacitor block as big as a truck engine, with two short, square girders in front, built from donor pieces.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_salvage import MAT, V, number, ratchet, strap

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
PAINTS = {"Primary": "#cf6a22", "Secondary": "#d6d2c4", "Accent": "#2f7f78", "Hardware": "#17181a", "Gold": "#3b3d44", "Ivory": "#8f959a", "Detail": "#d9dde0"}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent",))],
    "Hardware": [("*", ("Hardware", "Gold"))],
    "Detail": [("*", ("Ivory", "Detail"))],
}
PLAIN = 9800


class Salvage:
    """The clean low pieces that the three salvage railguns share. All of it goes into one `keep` node: nothing gets reduced."""

    def __init__(self, name):
        self.b = Remake(name, (10, 48, 10), PAINTS, MESHES)
        self.b.shine = dict(**MAT)
        self.k = self.b.node("keep", soft=0)

    # places on a face: the first way is along the gun, or across it on top, at the back
    def side(self, s, x, y, z):
        return face((s * x, y, z), Y, Z, (s, 0, 0))

    def top(self, s, x, y, z):
        return face((x, y, s * z), X, Y, (0, 0, s))

    def end(self, s, x, y, z):
        return face((x, y, z), X, Z, (0, s, 0))

    def blk(self, ch, x0, x1, y0, y1, z0, z1, cut=0.3):
        """A bar along y with cut corners."""
        pts = box(x0, z0, x1, z1, min(cut, (x1 - x0) * 0.3, (z1 - z0) * 0.3) if cut else 0)
        self.k.loft(ch, FLAT, [[(u, y, w) for u, w in pts] for y in (y0, y1)])

    def taper(self, ch, stations, cut=0.3, s=1):
        """A bar along y that changes its section: (y, half width, inner z, outer z). s = -1 puts it under the middle."""
        rings = []
        for y, x, a, b in stations:
            rings.append([(u, y, w) for u, w in box(-x, min(s * a, s * b), x, max(s * a, s * b), min(cut, x * 0.4, abs(b - a) * 0.3))])
        self.k.loft(ch, FLAT, rings)

    def plate(self, ch, f, w, h, t=0.35, cut=0.5, ch_=0.09):
        o = box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3))
        if t > 0.36:
            return self.k.slab(ch, f, o, t, ch_)
        bm = self.k.mesh[ch]  # a thin plate lies on another: sloped edges, and no face under it
        low = [bm.verts.new(f @ V(x, y, -0.02)) for x, y in o]
        top = [bm.verts.new(f @ V(x * (1 - 2 * ch_ / w), y * (1 - 2 * ch_ / h), t)) for x, y in o]
        for i in range(len(o)):
            j = (i + 1) % len(o)
            bm.faces.new((low[i], low[j], top[j], top[i]))
        bm.faces.new(top)

    def stud(self, f, x, y, z, r=0.27, ch="Detail"):
        """A bolt head without the face that lies on the plate."""
        bm = self.k.mesh[ch]
        low, top = (
            [bm.verts.new(f @ V(x + math.cos(TAU * i / 5) * r * k, y + math.sin(TAU * i / 5) * r * k, z + h)) for i in range(5)]
            for k, h in ((1.0, -0.06), (0.75, 0.27))
        )
        for i in range(5):
            bm.faces.new((low[i], low[(i + 1) % 5], top[(i + 1) % 5], top[i]))
        bm.faces.new(top)

    def studs(self, f, w, h, z, r=0.27, ch="Detail"):
        for x in (-w / 2, w / 2):
            for y in (-h / 2, h / 2):
                self.stud(f, x, y, z, r, ch)

    def adapter(self, f, w, h, t=0.3, ch="Ivory"):
        """The bare steel adapter plate of the grade: cut corners, new bolts, two old slots."""
        self.plate(ch, f, w, h, t, min(w, h) * 0.2)
        self.studs(f, w - 0.9, h - 0.9, t, min(0.27, min(w, h) * 0.13))
        if w > 2.6 and h > 1.6:
            for x in (-w * 0.14, w * 0.14):
                self.k.slab("Hardware", f @ Matrix.Translation((x, 0, t - 0.04)), box(-0.18, -h * 0.22, 0.18, h * 0.22, 0.15), 0.1, 0.02)

    def donor(self, ch, f, w, h, t=0.45, ribs=2, holes=True):
        """A plate cut from another machine: keeps its pressed ribs and an old empty bolt hole."""
        self.plate(ch, f, w, h, t, min(w, h) * 0.2, 0.12)
        for i in range(ribs):
            v = (i - (ribs - 1) / 2) * h * 0.27
            self.k.slab(ch, f @ Matrix.Translation((0, v, t - 0.06)), box(-w * 0.34, -h * 0.065, w * 0.34, h * 0.065, h * 0.05), 0.24, 0.09)
        if holes:
            self.studs(f, w - 0.9, h - 0.9, t, 0.25)
            o = f @ V(w / 2 - 0.55, 0, t - 0.03)
            n = f.to_3x3() @ V(0, 0, 1)
            self.k.turned("Hardware", o, o + n * 0.1, [(0, 0.24), (1, 0.18)], 8)

    def vent(self, f, w, h, n, ch="Primary"):
        """A dark frame with slanted slats."""
        self.plate("Hardware", f, w, h, 0.18, 0.3)
        for i in range(n):
            x = -w / 2 + w * (i + 0.5) / n
            g = f @ Matrix.Translation((x, 0, 0.18)) @ Matrix.Rotation(math.radians(-24), 4, "Y")
            self.k.slab(ch, g, box(-w / n * 0.33, -h / 2 + 0.3, w / n * 0.33, h / 2 - 0.3), 0.16, 0.03)

    def drum(self, ch, a, b, prof, sides=14):
        self.k.turned(ch, a, b, prof, sides)

    def rod(self, ch, a, b, r, sides=8):
        self.drum(ch, a, b, [(0, r), (1, r)], sides)

    def flange(self, c, axis, r, w=0.5, n=8, ch="Ivory", sides=14):
        """A bolted flange ring: two halves of a joint."""
        c, a = Vector(c), Vector(axis).normalized()
        self.drum(ch, c - a * w / 2, c + a * w / 2, [(0, r - 0.1), (0.2, r), (0.8, r), (1, r - 0.1)], sides)
        f = along(c, c + a)
        for i in range(n):
            t = TAU * (i + 0.5) / n
            self.stud(f, math.cos(t) * (r - 0.34), math.sin(t) * (r - 0.34), w / 2, 0.22)

    def cable(self, pts, r=0.34, ch="Hardware", every=2.3, cuff="Ivory"):
        """A hose with a screwed end on both sides and a clamp every few studs."""
        P = pipe(self.k, ch, pts, r, 6, 2)
        far, last = 0.0, P[0]
        for i in range(1, len(P) - 2):
            far += (P[i] - last).length
            last = P[i]
            if far > every:
                far = 0
                t = (P[i + 1] - P[i - 1]).normalized()
                self.drum(cuff, P[i] - t * 0.25, P[i] + t * 0.25, [(0, r * 1.45), (1, r * 1.45)], 8)
        for a, c in ((P[0], P[1]), (P[-1], P[-2])):
            t = (c - a).normalized()
            self.drum("Detail", a - t * 0.15, a + t * 0.7, [(0, r * 1.6), (0.6, r * 1.6), (0.65, r * 1.3), (1, r * 1.3)], 6)

    def number(self, f, text, h, ch="Secondary", seed=3):
        number(self.k, f, text, h, ch, seed)

    def bearing(self, x0=1.5, r=2.25):
        """The round black bearing to the mech, the same on both sides."""
        for s in (1, -1):
            self.drum("Hardware", (s * x0, 0, 0), (s * 4.74, 0, 0), [(0, r * 0.8), (0.5, r * 0.8), (0.55, r * 0.68), (0.68, r * 0.68), (0.72, r), (0.95, r), (1, r * 0.92)], 14)
            self.drum("Ivory", (s * 4.7, 0, 0), (s * 4.87, 0, 0), [(0, r * 0.62), (1, r * 0.58)], 14)
            self.drum("Hardware", (s * 4.84, 0, 0), (s * 4.96, 0, 0), [(0, r * 0.34), (1, r * 0.28)], 14)
            f = along((0, 0, 0), (s, 0, 0))
            for i in range(6):
                a = TAU * (i + 0.5) / 6
                self.stud(f, math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, 4.71, 0.2)


def build():
    j = Salvage("SalvageRailgun")
    k = j.k

    # ------------- the capacitor block: dark inside, clad in plates off three machines
    j.blk("Hardware", -3.0, 3.0, -23.0, -5.6, -4.1, 4.1, 0.7)
    # top and bottom: engine covers, an adapter plate over the joint
    for s, (a, c) in ((1, ("Primary", "Secondary")), (-1, ("Accent", "Primary"))):
        j.donor(a, j.top(s, 0, -19.0, 4.05), 6.6, 7.0, 0.6, 3)
        j.donor(c, j.top(s, 0, -10.0, 4.05), 6.6, 7.6, 0.6, 0)
        j.adapter(j.top(s, 0, -14.7, 4.38), 5.4, 2.0, 0.34)
        j.vent(j.top(s, -1.3 * s, -8.8, 4.6), 2.8, 3.6, 4, a)
        j.plate("Ivory", j.top(s, 1.75 * s, -9.0, 4.47), 2.0, 4.6, 0.25, 0.4)
        j.studs(j.top(s, 1.75 * s, -9.0, 4.47), 1.2, 3.8, 0.25, 0.22)
        j.plate("Hardware", j.top(s, 1.75 * s, -9.0, 4.8), 1.0, 2.4, 0.2, 0)
    # an inspection hatch on the rear plates
    for s, ch in ((1, "Secondary"), (-1, "Primary")):
        g = j.top(s, 0, -19.6, 4.43)
        j.plate(ch, g, 3.4, 2.6, 0.3, 0.6)
        j.studs(g, 2.5, 1.7, 0.3, 0.24)
    # the flanks: a rack of five round cells behind, a donor cover in front
    for s, (cap, cover, rim) in ((1, ("Secondary", "Accent", "Primary")), (-1, ("Primary", "Secondary", "Accent"))):
        for i in range(3):
            y = -21.0 + i * 3.25
            j.drum(cap, (s * 3.3, y, -3.1), (s * 3.3, y, 3.1), [(0, 1.0), (0.07, 1.42), (0.93, 1.42), (1, 1.0)], 14)
            j.drum("Hardware", (s * 3.3, y, -0.45), (s * 3.3, y, 0.45), [(0, 1.52), (1, 1.52)], 14)
            for z in (-1, 1):
                j.drum("Ivory", (s * 3.5, y, z * 3.0), (s * 3.5, y, z * 3.55), [(0, 0.55), (1, 0.46)], 6)
        for z in (-3.55, 3.55):  # bus bars over the terminals
            j.blk(rim, *sorted((s * 3.0, s * 4.1)), -22.4, -12.6, z * 1.07 - 0.28, z * 1.07 + 0.28, 0.12)
        g = j.side(s, 4.67, -17.75, 0)
        j.plate("Ivory", g, 9.6, 0.75, 0.16, 0)
        for u in (-4.5, -2.5, 0, 2.5, 4.5):
            j.stud(g, u, 0, 0.16, 0.22)
        f = j.side(s, 2.95, -9.4, 0)
        j.donor(cover, f, 6.2, 8.0, 0.75, 0)
        j.vent(f @ Matrix.Translation((-1.0, 1.0, 0.72)), 2.8, 3.6, 4, cover)
        j.adapter(f @ Matrix.Translation((1.75, 0.3, 0.72)), 1.8, 5.4, 0.3)
        j.plate(rim if s > 0 else "Secondary", f @ Matrix.Translation((-1.0, -2.25, 0.72)), 3.3, 2.3, 0.3, 0.3)
        j.number(f @ Matrix.Translation((-1.0, -2.25, 1.0)), "47" if s > 0 else "13", 1.7, "Hardware", 3)
        k.turned("Hardware", (s * 3.7, -9.1, 3.3), (s * 4.55, -9.1, 3.3), [(0, 0.55), (0.6, 0.55), (0.65, 0.35), (1, 0.35)], 8)
    # the back: a white tailgate, a sea green breech cap and two buffers
    f = j.end(-1, 0, -22.95, 0)
    j.donor("Secondary", f, 7.2, 8.6, 0.45, 0, False)
    j.studs(f, 6.0, 7.4, 0.45, 0.3)
    j.flange((0, -23.45, 0.5), Y, 2.3, 0.4, 8)
    j.drum("Accent", (0, -23.4, 0.5), (0, -24.0, 0.5), [(0, 1.55), (0.7, 1.55), (1, 1.2)])
    j.drum("Hardware", (0, -23.9, 0.5), (0, -23.98, 0.5), [(0, 0.55), (1, 0.55)], 8)
    for x in (-2.0, 2.0):
        j.drum("Hardware", (x, -23.2, -2.6), (x, -23.95, -2.6), [(0, 0.55), (0.55, 0.55), (0.6, 0.85), (1, 0.75)], 10)
    j.adapter(j.end(-1, 0, -23.3, -2.6), 2.2, 1.6, 0.25)
    # two ratchet straps pulled round the block
    for y, lv in ((-23.0 + 0.55, 1), (-6.0 - 0.45, -1)):
        pts = [(-3.2, y, -4.0), (-3.2, y, 4.0), (-2.6, y, 4.6), (2.6, y, 4.6), (3.2, y, 4.0), (3.2, y, -4.0), (2.6, y, -4.6), (-2.6, y, -4.6)]
        if y > -10:
            pts = [(-3.95, y, -4.0), (-3.95, y, 4.0), (-3.2, y, 4.6), (3.2, y, 4.6), (3.95, y, 4.0), (3.95, y, -4.0), (3.2, y, -4.6), (-3.2, y, -4.6)]
        strap(k, pts, Y, 0.8, 0.22, "Gold")
        ratchet(k, (1.6 * lv, y, 4.45), X, Z, 0.45)
    # the collar where the girders leave the block
    j.blk("Ivory", -3.6, 3.6, -5.95, -5.0, -4.7, 4.7, 1.0)
    f = j.end(1, 0, -5.02, 0)
    for x in (-2.75, 2.75):
        for z in (-3.3, -1.1, 1.1, 3.3):
            j.stud(f, x, z, 0.0, 0.3)

    # ------------- the yoke: one short axle block that holds both girders and the bearing
    j.blk("Hardware", -1.55, 1.55, -1.9, 1.9, -1.25, 1.25, 0.2)
    for s, ch in ((1, "Accent"), (-1, "Secondary")):
        j.blk(ch, -2.15, 2.15, -5.1, 2.9, min(s * 3.35, s * 4.15), max(s * 3.35, s * 4.15), 0.45)
        j.adapter(j.top(s, 0, -1.2, 4.1), 3.4, 3.8, 0.3)
        for x in (-1, 1):
            j.blk("Ivory", *sorted((x * 1.5, x * 2.3)), -2.4, 2.4, min(s * 1.0, s * 3.5), max(s * 1.0, s * 3.5), 0.2)
            for y in (-1.6, 1.6):
                j.stud(j.side(x, 2.3, y, s * 2.9), 0, 0, 0, 0.3)
    j.bearing(1.5, 2.3)

    # ------------- two square girders: dark web, four flanges, stiffeners, a steel face to the gap
    for s, (main, other) in ((1, ("Primary", "Secondary")), (-1, ("Primary", "Accent"))):
        low = lambda v: 0.92 + (v - 0.92) * 0.87  # keeps the girders slimmer than the capacitor block
        z = lambda a, c: (min(s * low(a), s * low(c)), max(s * low(a), s * low(c)))
        j.blk("Hardware", -1.05, 1.05, -5.2, 22.6, *z(1.35, 3.2), 0.1)
        for y0, y1, ch, w in ((-5.0, 8.4, main, 1.75), (8.7, 16.4, other, 1.55), (16.7, 22.4, main, 1.55)):
            for x in (-1, 1):
                for a, c in ((1.1, 1.65), (2.95, 3.6)):
                    j.blk(ch, *sorted((x * 0.8, x * w)), y0, y1, *z(a, c), 0)
            j.blk(ch, -0.55, 0.55, y0 + 0.4, y1 - 0.4, *z(3.3, 3.75), 0.12)
        # solid webs with lightening holes, a stiffener between each pair
        for y0, y1, ch in ((3.0, 8.0, other), (9.1, 16.0, main), (17.1, 21.9, other)):
            j.blk(ch, -1.28, 1.28, y0, y1, *z(1.55, 3.05), 0.1)
            for x in (-1, 1):
                for t in (0.27, 0.73):
                    g = j.side(x, 1.26, y0 + (y1 - y0) * t, s * low(2.3))
                    j.plate("Hardware", g, (y1 - y0) * 0.3, 0.95, 0.09, 0, 0.02)
                k.bent("Ivory", [(x * 1.36, (y0 + y1) / 2 - 0.3, s * low(1.55)), (x * 1.36, (y0 + y1) / 2 + 0.3, s * low(3.05))], [0.45, 0.45], 0.22, Y, 0)
        j.blk("Detail", -0.5, 0.5, -5.0, 22.8, *z(0.92, 1.4), 0.1)  # contact strip
        for y in (8.55, 16.55):  # bolted splice
            j.blk("Ivory", -1.9, 1.9, y - 0.45, y + 0.45, *z(3.45, 3.95), 0.15)
            for x in (-1.3, 0, 1.3):
                j.stud(j.top(s, x, y, low(3.95)), 0, 0, 0, 0.24)
        # the tip: a heavy square shoe
        j.blk(other, -1.85, 1.85, 22.1, 23.6, *z(1.05, 4.0), 0.5)
        j.blk("Hardware", -1.3, 1.3, 23.5, 24.0, *z(1.25, 3.5), 0.3)
        for x in (-1, 1):
            g = j.side(x, 1.83, 22.85, s * low(2.55))
            j.plate("Ivory", g, 1.1, 1.9, 0.15, 0.3)
            j.studs(g, 0.5, 1.2, 0.15, 0.18)

    # ------------- three clamps round both girders
    for y, ch in ((7.0, "Secondary"), (13.4, "Accent"), (19.2, "Secondary")):
        for x in (-1, 1):
            j.blk(ch, *sorted((x * 1.6, x * 2.3)), y - 0.55, y + 0.55, -3.6, 3.6, 0.25)
            for zz in (-2.4, 2.4):
                j.stud(j.side(x, 2.3, y, zz), 0, 0, 0, 0.3)
            j.stud(j.side(x, 2.3, y, 0), 0, 0, 0, 0.5, "Hardware")
        for s in (1, -1):
            j.blk("Hardware", -1.9, 1.9, y - 0.4, y + 0.4, min(s * 3.3, s * 3.85), max(s * 3.3, s * 3.85), 0.2)
            for x in (-1.1, 1.1):
                j.stud(j.top(s, x, y, 3.85), 0, 0, 0, 0.24)

    # ------------- power cables from the block to the roots of the girders
    for s in (1, -1):
        x = s
        j.cable([(x * 2.5, -5.5, s * 3.0), (x * 2.75, -3.6, s * 3.3), (x * 2.6, 0.0, s * 3.2), (x * 2.5, 2.6, s * 3.0), (x * 1.4, 4.0, s * 2.5)], 0.42)
    return j.b
