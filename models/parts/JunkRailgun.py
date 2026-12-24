"""Rebar Rifle: a long scrap railgun, a ribbed pipe over a longer I-beam, fed by four drum capacitors in a rebar truss.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_junk import V, junk_look, rust

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
PAINTS = {"Primary": "#7e3b1f", "Secondary": "#48626d", "Accent": "#b3862e", "Hardware": "#201d1c", "Detail": "#6b625a", "Red": "#5e2c17"}
MESHES = {c: [("*", (c, "Red") if c == "Primary" else (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9000


class Junk:
    """The pieces that the three scrap railguns share."""

    def __init__(self, name):
        self.b = Remake(name, (10, 48, 10), PAINTS, MESHES)
        self.p = self.b.main
        self.k = self.b.node("keep", soft=0)
        self.p.bevel = 0
        self.r = random.Random(len(name) * 7 + ord(name[-1]))

    def done(self):
        junk_look(self.b)
        return self.b

    def poly(self, q, ch, f, pts, t):
        """A flat sheet with thickness, drawn in the frame f."""
        q.loft(ch, f, [[(u, v, 0) for u, v in pts], [(u, v, t) for u, v in pts]])

    def torn(self, q, ch, f, w, h, t=0.34, studs=2, stain=False):
        """A sheet cut by hand: no corner like the next, a bite out of one edge, bolts where they are not missing."""
        d = self.r.uniform
        a, b = w / 2, h / 2
        c = min(w, h) * 0.24
        pts = [
            (-a + c * d(0.3, 1), -b), (-a * d(0.0, 0.3), -b + d(0, 0.12) * h), (a * d(0.2, 0.45), -b), (a - c * d(0.2, 0.8), -b),
            (a, -b + c * d(0.3, 1)), (a - d(0, 0.1) * w, b * d(-0.1, 0.4)), (a, b - c * d(0.2, 0.9)), (a - c * d(0.3, 1.2), b),
            (-a + c * d(0.2, 0.7), b - d(0, 0.08) * h), (-a, b - c * d(0.3, 1.2)), (-a, -b + c * d(0.3, 0.9)),
        ]  # fmt: skip
        self.poly(q, ch, f, pts, t)
        spots = [(-0.62, -0.55), (0.62, 0.55), (-0.62, 0.55), (0.62, -0.55)]
        for u, v in spots[:studs]:
            self.stud(f @ V((u * a, v * b, t)), f.to_3x3() @ V((0, 0, 1)))
        if stain:
            rust(self.k, lambda u, v: f @ V(((u - 0.5) * w, (v - 0.5) * h, t)), d(0.3, 0.7), d(0.3, 0.6), 0.22, 0.24, self.r.randint(0, 999), lift=0.1)

    def side(self, x, y, z, s=1):
        return face((x, y, z), (0, 1, 0), (0, 0, 1), (s, 0, 0))

    def top(self, x, y, z, s=1):
        return face((x, y, z), (0, 1, 0), (1, 0, 0), (0, 0, s))

    def end(self, x, y, z, s=1):
        return face((x, y, z), (1, 0, 0), (0, 0, 1), (0, s, 0))

    def block(self, q, ch, x, y0, y1, z0, z1, cut=0.3):
        """A bar along y with cut corners."""
        xa, xb = (-x, x) if not isinstance(x, tuple) else x
        pts = box(xa, z0, xb, z1, min(cut, (z1 - z0) * 0.3, (xb - xa) * 0.3) if cut else 0)
        q.loft(ch, FLAT, [[(u, y, v) for u, v in pts] for y in (y0, y1)])

    def stud(self, at, n, r=0.33, ch="Detail", q=None):
        """A bolt head without the face that lies on the plate."""
        at, n = V(at), V(n).normalized()
        f, bm = along(at, at + n), (q or self.k).mesh[ch]
        low, top = ([bm.verts.new(f @ V((math.cos(TAU * i / 5) * r * k, math.sin(TAU * i / 5) * r * k, h))) for i in range(5)] for k, h in ((1.0, -0.06), (0.75, 0.3)))
        for i in range(5):
            bm.faces.new((low[i], low[(i + 1) % 5], top[(i + 1) % 5], top[i]))
        bm.faces.new(top)

    def drum(self, ch, a, b, prof, sides=14, q=None):
        (q or self.k).turned(ch, a, b, prof, sides)

    def band(self, ch, y, x, z, r, w=0.6, sides=14, q=None):
        """A collar round a pipe along y."""
        prof = [(0, r), (1, r)] if w <= 0.75 else [(0, r * 0.9), (0.2, r), (0.8, r), (1, r * 0.9)]
        self.drum(ch, (x, y - w / 2, z), (x, y + w / 2, z), prof, sides, q)

    def wrap(self, c, axis, R, n=3, step=0.42, ch="Detail", lean=0.18):
        """Wire wound by hand: slanted loops with a loose tail."""
        c, axis = V(c), V(axis).normalized()
        f = along(c, c + axis)
        for i in range(n):
            pts = []
            for j in range(8):
                a = TAU * j / 8
                pts.append(f @ V((math.cos(a) * R, math.sin(a) * R, (i - (n - 1) / 2) * step + math.sin(a + i) * lean)))
            self.k.loop(ch, pts, 0.23, 3)
        e = (n - 1) / 2 * step
        pipe(self.k, ch, [f @ V((R, 0, e)), f @ V((R + 0.45, 0.2, e + 0.5)), f @ V((R + 0.4, 0.6, e + 0.9))], 0.17, 4, 1)

    def weld(self, pts, r=0.2, ch="Detail"):
        pipe(self.p, ch, pts, lambda t: r * (1 + 0.3 * math.sin(t * 90)), 4, 2)

    def hose(self, pts, r=0.42, ch="Hardware", every=2.6, collar="Detail"):
        """A hose with a screwed end on both sides and a clamp every few studs."""
        P = pipe(self.k, ch, pts, r, 5, 2)
        far, last = 0.0, P[0]
        for i in range(1, len(P) - 1):
            far += (P[i] - last).length
            last = P[i]
            if far > every and i < len(P) - 2:
                far = 0
                t = (P[i + 1] - P[i - 1]).normalized()
                self.drum(collar, P[i] - t * 0.3, P[i] + t * 0.3, [(0, r * 1.5), (1, r * 1.5)], 8)
        for a, c in ((P[0], P[1]), (P[-1], P[-2])):
            t = (c - a).normalized()
            self.drum("Accent", a - t * 0.2, a + t * 0.9, [(0, r * 1.7), (0.6, r * 1.7), (0.65, r * 1.35), (1, r * 1.35)], 6)

    def jaws(self, y0, y1, x, z0, z1, colors):
        """The root of each rail, with the air gap running on between the two, and a short axle block behind the bearings."""
        for s in (1, -1):
            self.block(self.k, "Hardware", x, y0, y1, min(s * z0, s * z1), max(s * z0, s * z1), 0.6)
            for t in (1, -1):
                f = self.side(t * (x - 0.05), (y0 + y1) / 2, s * (z0 + z1) / 2 + 0.05 * s, t)
                self.torn(self.p, colors[(s > 0) + 2 * (t > 0)], f, y1 - y0 - 0.4, z1 - z0 - 0.1, t=0.4, studs=2, stain=s == t)
        self.block(self.k, "Hardware", 1.65, -1.7, 1.7, -z0 - 0.1, z0 + 0.1, 0.0)

    def bearing(self, hub="Accent", r=2.55):
        """The round black bearing to the mech, the same on both sides."""
        for s in (1, -1):
            self.drum("Hardware", (s * 1.6, 0, 0), (s * 4.75, 0, 0), [(0, r * 0.92), (0.45, r * 0.92), (0.5, r * 0.78), (0.66, r * 0.78), (0.7, r), (0.94, r), (1, r * 0.9)])
            self.drum("Detail", (s * 4.7, 0, 0), (s * 4.95, 0, 0), [(0, r * 0.68), (1, r * 0.62)])
            self.drum(hub, (s * 4.9, 0, 0), (s * 5.0, 0, 0), [(0, r * 0.42), (1, r * 0.38)], 6)
            for i in range(6):
                a = TAU * i / 6 + 0.5
                if i != (2 if s > 0 else 4):  # one bolt is gone
                    self.stud((s * 4.7, math.cos(a) * r * 0.84, math.sin(a) * r * 0.84), (s, 0, 0), 0.32, q=self.k)


def build():
    j = Junk("JunkRailgun")
    p, k = j.p, j.k

    # ---------------- the breech: a dark spine with four drum capacitors through it
    j.block(k, "Hardware", 1.15, -23.0, -4.6, -3.5, 3.5, 0.5)
    for s in (1, -1):
        for n, (y, ch) in enumerate(((-19.8, "Primary"), (-14.0, "Accent"), (-8.0, "Primary"))):
            j.torn(k, ch if s > 0 else ("Secondary", "Primary", "Accent")[n], j.side(s * 1.1, y, 2.45 * (1 if n != 1 else -1), s), 5.4, 2.3, t=0.34, studs=0)
            j.torn(k, "Secondary" if s > 0 else "Primary", j.side(s * 1.1, y + 0.4, -2.45 * (1 if n != 1 else -1), s), 4.6, 2.2, t=0.3, studs=0)
    for i, (y, ch) in enumerate(((-20.0, "Secondary"), (-15.8, "Accent"), (-11.6, "Primary"), (-7.4, "Secondary"))):
        j.drum(ch, (-3.7, y, 0), (3.7, y, 0), [(0, 1.7), (0.05, 2.0), (0.2, 2.0), (0.21, 1.78), (0.79, 1.78), (0.8, 2.0), (0.95, 2.0), (1, 1.7)])
        for s in (1, -1):
            j.drum("Hardware", (s * 3.65, y, 0), (s * 4.05, y, 0), [(0, 1.35), (1, 1.15)], 10)
            j.drum("Detail", (s * 4.0, y, 0), (s * 4.55, y, 0), [(0, 0.55), (0.7, 0.55), (1, 0.4)], 6)
        # each cell is patched and strapped in its own way
        j.torn(k, ("Accent", "Primary", "Secondary", "Accent")[i], j.top(0.4 - 0.3 * i, y, 1.72), 2.5, 2.4, studs=0)
        j.torn(k, ("Primary", "Secondary", "Accent", "Primary")[i], j.top(-0.5 + 0.3 * i, y + 0.15, -1.72, -1), 2.4, 2.2, studs=0)
    # the bus bar from terminal to terminal, bent by hand
    for s, ch in ((1, "Detail"), (-1, "Detail")):
        pts = [(s * 4.45, y, z) for y, z in ((-20.0, 0.2), (-17.9, 1.25), (-15.8, 0.2), (-13.7, -1.1), (-11.6, 0.1), (-9.5, 1.2), (-7.4, 0.1))]
        pipe(k, ch, pts, 0.28, 5, 1)
    # rebar above and below, with a zigzag of the same bar to the cells
    for s in (1, -1):
        for x in (-1.5, 1.5):
            end = -23.7 if x * s > 0 else -22.9
            pipe(k, "Primary", [(x, end, s * 2.9), (x, -21.0, s * 3.75), (x, -6.6, s * 3.75), (x * 0.9, -4.4, s * 2.6)], 0.42, 6, 1)
            for n in range(4):
                j.band("Hardware", -19.6 + n * 4.2 + (0.5 if x > 0 else 0), x, s * 3.75, 0.62, 0.55, 6)
            zig = [(x, -22.0 + n * 2.1 + j.r.uniform(-0.45, 0.45), s * (3.65 if n % 2 else j.r.uniform(1.2, 2.0))) for n in range(9)]
            pipe(k, "Detail" if x > 0 else "Primary", zig, 0.3, 4, 1)
    # guards that are left: low on one flank, high on the other, with holes rusted through
    for s, z, ch in ((1, -2.95, "Accent"), (-1, 2.95, "Primary")):
        j.torn(p, ch, j.side(s * 1.9, -17.6, z, s), 6.8, 2.3, t=0.4, studs=3, stain=True)
        j.torn(p, "Secondary", j.side(s * 2.28, -15.6, z + 0.2, s), 2.6, 2.0, t=0.3, studs=2)
        for y, dz, rr in ((-19.6, 0.1, 0.5), (-18.3, -0.35, 0.3)):
            j.drum("Hardware", (s * 2.2, y, z + dz), (s * 2.36, y, z + dz), [(0, rr), (1, rr * 0.9)], 7)
    # what is left of the covers: two on top, one below, the rest is gone
    j.torn(p, "Primary", j.top(0.1, -18.4, 4.1), 6.0, 4.4, studs=4, stain=True)
    j.torn(p, "Accent", j.top(-0.5, -13.6, 4.5), 3.0, 3.8, studs=3)
    j.torn(p, "Secondary", j.top(0.3, -9.0, -4.15, -1), 5.4, 5.0, studs=4, stain=True)
    j.torn(p, "Primary", j.top(-0.4, -18.0, -4.15, -1), 4.2, 3.6, studs=3)
    j.torn(p, "Accent", j.top(1.0, -17.6, -4.5, -1), 2.4, 2.6, studs=2)
    j.weld([(-2.6, -16.3, 4.35), (-0.5, -16.0, 4.65), (1.0, -16.4, 4.4), (2.8, -16.1, 4.35)])
    j.weld([(-2.2, -11.7, -4.35), (0.2, -11.4, -4.4), (2.6, -11.8, -4.35)])
    # the back: a breech door with a crooked patch and two buffers
    j.poly(p, "Secondary", j.end(0, -22.9, 0, -1), box(-2.6, -3.0, 2.6, 3.0, 1.1), 0.55)
    j.torn(p, "Accent", j.end(0.5, -23.4, 0.7, -1), 3.0, 2.6, t=0.3, studs=3)
    j.drum("Hardware", (-1.9, -23.3, -2.0), (1.9, -23.3, -2.0), [(0, 0.5), (1, 0.5)], 8)
    for x in (-1.3, 1.3):
        j.drum("Hardware", (x, -23.3, -1.4), (x, -23.95, -1.4), [(0, 0.55), (0.6, 0.55), (0.65, 0.9), (1, 0.75)], 8)

    # ---------------- the yoke that holds the bearing and the roots of the rails
    j.jaws(-5.0, 2.3, 1.9, 1.05, 3.2, ("Primary", "Accent", "Secondary", "Primary"))
    for s in (1, -1):
        j.torn(p, "Accent", j.top(0.2 * s, -2.4, s * 3.15, s), 4.2, 3.6, t=0.45, studs=4)
        j.torn(p, "Primary", j.top(-0.3 * s, 0.7, s * 3.3, s), 3.0, 2.6, t=0.4, studs=2)
        j.weld([(-1.9, -0.6, s * 3.65), (0.1, -0.9, s * 3.8), (1.9, -0.5, s * 3.6)])
    j.bearing()

    # ---------------- the upper rail: lengths of pipe, each another one, sleeved
    Z = 2.3
    for y0, y1, r, ch in ((1.8, 7.0, 1.2, "Primary"), (7.0, 12.4, 1.0, "Secondary"), (12.4, 17.0, 1.15, "Accent"), (17.0, 20.6, 0.95, "Primary")):
        j.drum(ch, (0, y0, Z), (0, y1, Z), [(0, r), (1, r)])
    for y, r, ch in ((2.6, 1.35, "Hardware"), (4.3, 1.35, "Detail"), (8.6, 1.25, "Hardware"), (11.0, 1.2, "Detail"), (14.6, 1.35, "Hardware"), (19.0, 1.25, "Hardware")):
        j.band(ch, y, 0, Z, r, 0.7)
    j.drum("Detail", (0, 20.4, Z), (0, 21.6, Z), [(0, 1.2), (0.6, 1.2), (0.65, 0.8), (1, 0.7)], 10)
    j.wrap((0, 6.9, Z), (0, 1, 0), 1.2, 4)
    j.wrap((0, 16.4, Z), (0, 1, 0), 1.2, 3)
    for y, l, ch in ((3.6, 2.4, "Accent"), (9.8, 2.6, "Primary"), (13.4, 2.0, "Secondary")):
        j.torn(p, ch, j.top(0, y, Z + 1.02), l, 1.8, studs=1)

    # ---------------- the lower rail: one long I-beam that reaches further
    j.block(k, "Hardware", 0.45, 1.8, 23.4, -3.2, -1.45, 0.1)
    for y0, y1, ch in ((2.0, 8.6, "Secondary"), (8.6, 15.9, "Primary"), (16.1, 23.4, "Accent")):
        j.block(k, ch, 1.55, y0, y1, -1.7, -1.2, 0.15)
        j.block(k, ch, 1.55 if ch != "Accent" else 1.35, y0 + 0.15, y1, -3.65, -3.1, 0.15)
    for i, y in enumerate((3.4, 8.4, 10.0, 15.0, 19.6, 21.2)):
        for s in (1, -1):
            j.block(k, "Detail", (s * 0.4, s * 1.3) if s > 0 else (s * 1.3, s * 0.4), y - 0.25, y + 0.25, -3.15, -1.65, 0.1)
    for s in (1, -1):
        j.torn(p, "Accent", j.side(s * 0.45, 5.9, -2.4, s), 3.0, 1.9, t=0.4, studs=2)
        j.torn(p, "Secondary", j.side(s * 0.45, 12.6, -2.4, s), 3.4, 2.1, t=0.45, studs=2, stain=True)
        j.torn(p, "Primary", j.side(s * 0.45, 17.4, -2.4, s), 2.8, 1.8, t=0.4, studs=2)
    j.torn(p, "Primary", j.top(0, 5.0, -3.6, -1), 3.6, 2.8, studs=3)
    j.torn(p, "Accent", j.top(0.1, 13.4, -3.6, -1), 2.8, 2.6, studs=2)
    j.torn(p, "Secondary", j.top(0, 19.8, -3.6, -1), 3.2, 2.5, studs=2, stain=True)
    # the tip: a heavy shoe
    j.block(k, "Secondary", 1.45, 22.0, 24.0, -3.9, -1.15, 0.5)
    j.block(k, "Hardware", 1.65, 22.5, 23.1, -4.1, -1.1, 0.3)
    for s in (1, -1):
        j.stud((s * 1.6, 22.8, -2.6), (s, 0, 0), q=k)
    # the bright contacts that face the gap
    j.block(k, "Detail", 0.55, 2.3, 21.2, 1.02, 1.35, 0.1)
    j.block(k, "Detail", 0.55, 2.3, 23.4, -1.3, -1.02, 0.1)

    for s in (1, -1):
        j.weld([(s * 1.6, 8.5, -1.35), (s * 1.68, 8.75, -2.3), (s * 1.6, 8.5, -3.4)], 0.24)
        j.weld([(s * 1.6, 16.0, -1.35), (s * 1.7, 15.7, -2.5), (s * 1.6, 16.1, -3.45)], 0.24)
        j.torn(p, "Secondary" if s > 0 else "Accent", j.side(s * 0.95, 9.4, 2.3 + 0.2 * s, s), 2.4, 1.5, t=0.35, studs=2)
        j.torn(p, "Primary", j.side(s * 0.9, 15.6, 2.3 - 0.2 * s, s), 2.2, 1.4, t=0.35, studs=1)
    j.wrap((0, 20.0, -2.4), (0, 1, 0), 1.7, 3)

    # ---------------- three crooked clamps round both rails
    for y, ch, lean in ((6.0, "Accent", 0.7), (12.0, "Primary", -0.65), (18.2, "Secondary", 0.55)):
        for s in (1, -1):
            f = face((s * 1.55, y, -0.1), (0, 1, 0), (0, 0, 1), (s, 0, 0))
            j.poly(k, ch, f, [(-0.75, -3.6), (0.65, -3.75), (0.6 + lean, 0), (0.8, 3.45), (-0.6, 3.6), (-0.6 + lean, 0)] if f.to_3x3()[1][0] > 0 else
                   [(-0.65, -3.75), (0.75, -3.6), (0.6 - lean, 0), (0.6, 3.6), (-0.8, 3.45), (-0.6 - lean, 0)], 0.45)
            for z in (2.2, -2.5):
                j.stud((s * 2.0, y, z), (s, 0, 0), q=k)
            j.drum("Hardware", (s * 1.55, y, 0), (s * 2.35, y, 0), [(0, 0.6), (0.7, 0.6), (1, 0.4)], 8)
        j.block(k, "Hardware", 2.0, y - 0.5, y + 0.5, 3.2, 3.7, 0.15)
        j.block(k, "Hardware", 2.0, y - 0.5, y + 0.5, -4.1, -3.6, 0.15)
        j.wrap((0, y + 1.1, -2.4), (0, 1, 0), 1.45, 2) if y != 12.0 else None

    # ---------------- cables from the last cells to the roots of the rails
    for s in (1, -1):
        j.hose([(s * 2.8, -7.4, s * 1.8), (s * 3.3, -6.0, s * 3.6), (s * 2.4, -3.2, s * 4.4), (s * 1.0, 0.0, s * 4.45), (s * 0.6, 3.0, s * 3.9), (0, 4.6, s * (2.9 if s > 0 else 3.5))], 0.4)
    return j.done()
