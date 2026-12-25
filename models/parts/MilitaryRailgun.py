"""Overwatch: an army railgun with two armored rails, a flat olive hood over the breech and a row of round capacitor cells on each side.

References: long rifle in Armored Core VI (https://store.steampowered.com/app/1888160/ARMORED_CORE_VI_FIRES_OF_RUBICON/), long gun in
War Thunder (https://store.steampowered.com/app/236390/War_Thunder/), recoil springs on HMCS Haida, photo by Robert Linsdell, CC BY."""

from kit.remake import *  # noqa: F403
from kit.tier_military import FR, V

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {c: [("*", (c,))] for c in ("Primary", "Secondary", "Accent", "Hardware", "Detail")}
PLAIN = 9400


class Army:
    """The pieces that the three army railguns share. All of them are clean low shapes, so the game shows them as they are."""

    def __init__(self, name):
        self.b = Remake(name, (10, 48, 10), PAINTS, MESHES)
        self.b.main.bevel = 0
        self.k = self.b.node("keep", soft=0)

    # ---- shapes

    def bar(self, ch, stations, cut=0.3):
        """A faceted bar along y from (y, x0, x1, z0, z1) stations."""
        rings = []
        for y, x0, x1, z0, z1 in stations:
            c = min(cut, (x1 - x0) * 0.3, (z1 - z0) * 0.3)
            rings.append([(u, y, v) for u, v in box(x0, z0, x1, z1, c)])
        self.k.loft(ch, FLAT, rings)

    def block(self, ch, y0, y1, x, z0, z1, cut=0.3, end=0.25):
        """A bar with both ends cut back. x is its half width, or (x0, x1)."""
        x0, x1 = x if isinstance(x, tuple) else (-x, x)
        z0, z1 = sorted((z0, z1))
        small = (x0 + end, x1 - end, z0 + end, z1 - end)
        big = (x0, x1, z0, z1)
        self.bar(ch, [(y0, *small), (y0 + end, *big), (y1 - end, *big), (y1, *small)] if end else [(y0, *big), (y1, *big)], cut)

    def slab(self, ch, f, w, h, t=0.3, c=0.2, ch_=0.08):
        self.k.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, c if min(w, h) > 1.9 else 0.0), t, ch_)

    def drum(self, ch, a, b, prof, sides=14):
        self.k.turned(ch, a, b, prof, sides)

    def rod(self, ch, a, b, r, sides=8):
        self.k.turned(ch, a, b, [(0, r), (1, r)], sides)

    def bolt(self, at, n, r=0.3):
        """A flush bolt, without the face that lies on the plate."""
        at, n = V(*at), V(*n).normalized()
        f, bm = along(at, at + n), self.k.mesh["Detail"]
        low, top = ([bm.verts.new(f @ Vector((math.cos(TAU * i / 4) * r * q, math.sin(TAU * i / 4) * r * q, h))) for i in range(4)] for q, h in ((1.0, -0.06), (0.72, 0.19)))
        for i in range(4):
            bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
        bm.faces.new(top)

    def row(self, f, u, v0, v1, z, n=2, r=0.28):
        normal = f.to_3x3() @ Vector((0, 0, 1))
        for i in range(n):
            self.bolt(f @ Vector((u, v0 + (v1 - v0) * i / max(1, n - 1), z)), normal, r)

    def corners(self, f, w, h, z, r=0.28):
        normal = f.to_3x3() @ Vector((0, 0, 1))
        for u in (-1, 1):
            for v in (-1, 1):
                self.bolt(f @ Vector((u * w / 2, v * h / 2, z)), normal, r)

    def panel(self, f, w, h, ch="Secondary", t=0.26, bolts=True):
        """A raised plate with a bolt in every corner."""
        self.slab(ch, f, w, h, t, min(w, h) * 0.2)
        if bolts:
            self.corners(f, w - 0.8, h - 0.8, t, 0.24)

    def ribs(self, f, w, h, n=3, ch="Secondary"):
        """A ribbed cover: a dark seat and raised ribs along u."""
        self.slab("Hardware", f, w, h, 0.16, 0.25, 0.03)
        step = (h - 0.3) / n
        for i in range(n):
            self.slab(ch, f @ Matrix.Translation((0, -h / 2 + 0.15 + step * (i + 0.5), 0.1)), w - 0.4, step * 0.62, 0.26, 0.08, 0.07)

    def latch(self, f, s=0.75):
        """A quick latch, lever along v."""
        self.slab("Hardware", f, 1.1 * s, 2.0 * s, 0.22 * s, 0.15 * s, 0.05)
        self.slab("Detail", f @ Matrix.Translation((0, -0.3 * s, 0.18 * s)), 0.6 * s, 1.2 * s, 0.32 * s, 0.12 * s)
        self.rod("Hardware", f @ Vector((-0.55 * s, 0.6 * s, 0.34 * s)), f @ Vector((0.55 * s, 0.6 * s, 0.34 * s)), 0.2 * s, 6)

    def eye(self, at, up, s=0.8):
        """A lifting eye: a collar and a forged ring along y."""
        at, up = V(*at), V(*up).normalized()
        self.drum("Hardware", at - up * 0.12, at + up * 0.35 * s, [(0, 0.55 * s), (1, 0.45 * s)], 6)
        c = at + up * 0.75 * s
        self.k.loop("Detail", [c + Vector((0, 1, 0)) * math.cos(TAU * i / 8) * 0.52 * s + up * math.sin(TAU * i / 8) * 0.52 * s for i in range(8)], 0.19 * s, 4)

    def number(self, f, text, h=1.4, z=0.0):
        """A bone white stencil number of plain bars."""
        SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "9": "abcdfg"}
        w, t = h * 0.55, h * 0.17
        adv = w + h * 0.25
        x0 = -(len(text) * adv - h * 0.25) / 2
        P = dict(
            a=(t * 0.4, h - t, w - t * 0.4, h), g=(t * 0.4, h / 2 - t / 2, w - t * 0.4, h / 2 + t / 2), d=(t * 0.4, 0, w - t * 0.4, t),
            f=(0, h / 2 + t * 0.2, t, h - t * 0.3), b=(w - t, h / 2 + t * 0.2, w, h - t * 0.3), e=(0, t * 0.3, t, h / 2 - t * 0.2),
            c=(w - t, t * 0.3, w, h / 2 - t * 0.2),
        )  # fmt: skip
        with self.k.readable(f):
            for i, c in enumerate(text):
                for s in SEG[c]:
                    a, b, cc, d = P[s]
                    pts = box(x0 + i * adv + a, b - h / 2, x0 + i * adv + cc, d - h / 2)
                    self.k.loft("Accent", f, [[(u, v, q) for u, v in pts] for q in (z - 0.05, z + 0.08)])

    def hose(self, pts, r=0.33, every=2.6):
        """A black cable with a fitting at both ends and clamps on the way."""
        P = pipe(self.k, "Hardware", pts, r, 6, 2)
        far = 0.0
        for i in range(1, len(P) - 1):
            far += (P[i] - P[i - 1]).length
            if far > every and i < len(P) - 2:
                far = 0
                t = (P[i + 1] - P[i - 1]).normalized()
                self.rod("Detail", P[i] - t * 0.3, P[i] + t * 0.3, r * 1.5, 8)
        for a, c in ((P[0], P[1]), (P[-1], P[-2])):
            t = (c - a).normalized()
            self.drum("Detail", a - t * 0.2, a + t * 0.8, [(0, r * 1.7), (0.6, r * 1.7), (0.65, r * 1.35), (1, r * 1.35)], 6)

    # ---- whole pieces that every army railgun has, each in its own place and paint

    def bearing(self, x0=3.0, r=2.5):
        """The round black bearing to the mech, the same on both sides."""
        for s in (1, -1):
            self.drum("Hardware", (s * x0, 0, 0), (s * 4.75, 0, 0), [(0, r * 0.9), (0.4, r * 0.9), (0.45, r * 0.8), (0.62, r * 0.8), (0.67, r), (0.93, r), (1, r * 0.9)], 16)
            self.drum("Detail", (s * 4.7, 0, 0), (s * 4.92, 0, 0), [(0, r * 0.66), (1, r * 0.6)], 16)
            self.drum("Accent", (s * 4.85, 0, 0), (s * 5.0, 0, 0), [(0, r * 0.34), (1, r * 0.3)], 6)
            for i in range(6):
                a = TAU * i / 6
                self.bolt((s * 4.72, math.cos(a) * r * 0.82, math.sin(a) * r * 0.82), (s, 0, 0), 0.3)

    def tip(self, y0, x, z0, z1, ch="Accent"):
        """The end of both rails: a dark muzzle block with a painted ring behind it."""
        for s in (1, -1):
            self.block(ch, y0, y0 + 0.5, x + 0.15, s * (z0 - 0.02), s * (z1 + 0.15), 0.35, 0.08)
            self.block("Hardware", y0 + 0.45, 23.7, x - 0.1, s * (z0 + 0.05), s * (z1 - 0.1), 0.45, 0.3)
            for t in (1, -1):
                self.bolt((t * (x - 0.1), 22.7, s * (z0 + z1) / 2), (t, 0, 0), 0.28)

    def conductors(self, y0, y1, z):
        """A bright strip on the inner face of each rail, held by dark shoes."""
        for s in (1, -1):
            self.block("Detail", y0, y1, 0.55, s * (z - 0.17), s * (z + 0.05), 0.0, 0.0)
            for i in range(4):
                y = y0 + 1.5 + (y1 - y0 - 3.0) * i / 3
                self.block("Hardware", y - 0.35, y + 0.35, 0.85, s * (z - 0.1), s * (z + 0.2), 0.0, 0.0)

    def clamp(self, y, x, z, ch="Secondary", w=1.0):
        """A closed frame that joins the two rails."""
        for s in (1, -1):
            self.block(ch, y - w / 2, y + w / 2, tuple(sorted((s * (x - 0.1), s * (x + 0.45)))), -z, z, 0.0, 0.0)
            self.block(ch, y - w / 2 - 0.02, y + w / 2 + 0.02, x + 0.4, s * (z - 0.45), s * (z + 0.12), 0.0, 0.0)
            f = FR((s * (x + 0.45), y, 0), (s, 0, 0), Z)
            self.slab("Hardware", f, w * 0.75, 1.5, 0.22, 0.2, 0.05)
            for v in (-z + 0.75, z - 0.75):
                self.bolt(f @ Vector((0, v, 0)), (s, 0, 0), 0.3)


def build():
    g = Army("MilitaryRailgun")

    # ---------------- the breech: a dark core, a flat olive hood over it and a keel under it
    g.block("Hardware", -23.0, -6.2, 1.55, -2.5, 2.5, 0.5, 0.2)
    # the hood, in two plates with an exact gap
    for y0, y1 in ((-23.0, -14.9), (-14.6, -6.0)):
        g.bar("Primary", [(y0, -2.6, 2.6, 2.3, 3.9), (y0 + 0.4, -3.0, 3.0, 2.1, 4.35), (y1 - 0.4, -3.0, 3.0, 2.1, 4.35), (y1, -2.6, 2.6, 2.3, 3.9)], 0.9)
        for s in (1, -1):
            f = FR((s * 3.0, (y0 + y1) / 2, 2.8), (s, 0, 0), Z)
            g.slab("Secondary", f, y1 - y0 - 1.0, 0.85, 0.22, 0.2, 0.07)
            g.row(f, -(y1 - y0) / 2 + 1.0, 0, 0, 0.22, 1, 0.3)
            g.row(f, (y1 - y0) / 2 - 1.0, 0, 0, 0.22, 1, 0.3)
    # on the hood: a ribbed cover behind, a number plate and a lifting eye each in front
    g.ribs(FR((0, -18.9, 4.33), Z, Y), 3.4, 5.6, 5)
    g.panel(FR((0, -10.3, 4.33), Z, Y), 3.6, 4.6)
    g.number(FR((0, -10.3, 4.33), Z, (-1, 0, 0)), "05", 1.6, 0.27)
    for y in (-13.6,):
        for x in (-1.6, 1.6):
            g.eye((x, y, 4.05), (0, 0, 1), 0.65)
    for x in (-2.2, 2.2):
        g.bolt((x, -22.0, 4.33), (0, 0, 1))
    # the keel: cooling fins in a tray
    g.bar("Secondary", [(-22.8, -1.9, 1.9, -3.6, -2.2), (-22.2, -2.4, 2.4, -4.2, -2.1), (-7.2, -2.4, 2.4, -4.2, -2.1), (-6.4, -1.9, 1.9, -3.6, -2.2)], 0.6)
    for i in range(8):
        y = -20.6 + i * 1.7
        g.block("Detail" if i % 2 == 0 else "Hardware", y, y + 0.8, 2.6, -4.05, -2.6, 0.0, 0.0)
    g.block("Primary", -21.8, -8.0, 1.25, -4.75, -4.05, 0.3, 0.3)
    for y in (-20.6, -9.2):
        for x in (-0.65, 0.65):
            g.bolt((x, y, -4.75), (0, 0, -1))

    # ---------------- two rows of cells, five on each side, in racks with quick latches
    for s in (1, -1):
        for i in range(5):
            y = -20.0 + i * 2.85
            g.drum("Detail", (s * 1.45, y, -0.15), (s * 3.75, y, -0.15), [(0, 1.3), (1, 1.3)], 14)
            g.drum("Accent", (s * 2.3, y, -0.15), (s * 2.9, y, -0.15), [(0, 1.36), (1, 1.36)], 14)
            g.drum("Secondary", (s * 3.7, y, -0.15), (s * 4.2, y, -0.15), [(0, 0.95), (1, 0.75)], 14)
            g.drum("Hardware", (s * 4.15, y, -0.15), (s * 4.4, y, -0.15), [(0, 0.42), (1, 0.34)], 5)
        for z0, z1 in ((1.15, 1.9), (-2.15, -1.45)):
            g.block("Secondary", -21.7, -6.9, tuple(sorted((s * 1.4, s * 3.5))), z0, z1, 0.2, 0.15)
        for i in range(4):
            y = -18.55 + i * 2.85
            f = FR((s * 3.5, y, 1.5), (s, 0, 0), Z)
            g.latch(f, 0.55)
            g.bolt((s * 3.5, y, -1.8), (s, 0, 0))
        for y in (-22.0, -6.6):
            g.block("Primary", y - 0.45, y + 0.45, tuple(sorted((s * 1.4, s * 3.85))), -2.3, 2.1, 0.3, 0.12)
            for z in (-1.4, 1.2):
                g.bolt((s * 3.85, y, z), (s, 0, 0))

    # ---------------- the back cap, with a cable to each rack
    g.bar("Secondary", [(-23.9, -2.2, 2.2, -2.8, 3.2), (-23.5, -2.7, 2.7, -3.4, 3.8), (-22.6, -2.7, 2.7, -3.4, 3.8)], 0.9)
    f = FR((0, -23.85, 0.2), (0, -1, 0), Z)
    g.ribs(f @ Matrix.Translation((0, 0.9, 0)), 3.0, 2.4, 3, "Detail")
    g.panel(f @ Matrix.Translation((0, -1.7, 0)), 3.0, 1.8, "Primary")
    for s in (1, -1):
        g.hose([(s * 1.6, -23.4, 1.0), (s * 3.2, -23.3, 1.3), (s * 3.5, -22.0, 1.95), (s * 3.3, -20.0, 2.15), (s * 2.6, -19.0, 2.2)], 0.3, 1.8)

    # ---------------- between breech and hub: two recoil springs, the air shows above and below
    for x in (-1.9, 1.9):
        g.rod("Detail", (x, -6.2, 0), (x, -2.4, 0), 0.36)
        for i in range(4):
            y = -5.6 + i * 0.85
            g.drum("Hardware", (x, y, 0), (x, y + 0.45, 0), [(0, 0.68), (1, 0.68)], 8)

    # ---------------- the hub and its bearings
    g.block("Hardware", -2.4, 2.4, 2.0, -1.4, 1.4, 0.2, 0.2)
    for s in (1, -1):
        f = FR((s * 1.9, 0, 0), (s, 0, 0), Z)
        g.slab("Secondary", f, 6.0, 7.2, 1.25, 1.5, 0.25)
        g.corners(f, 4.6, 5.8, 1.25, 0.34)
    g.bearing(3.1, 2.5)

    # ---------------- the two rails: each a dark beam in olive armor that changes thickness, with square cheeks
    for s in (1, -1):
        g.block("Hardware", -6.3, 23.0, 1.35, s * 1.25, s * 2.3, 0.3, 0.1)
        # plates with exact gaps: (from, to, half width, height)
        for y0, y1, x, top in ((-5.8, -3.4, 2.1, 3.9), (-3.1, 3.3, 1.9, 4.2), (3.6, 10.6, 1.85, 3.45), (18.2, 21.6, 1.75, 2.95)):
            g.block("Primary", y0, y1, x, s * 1.7, s * top, 0.55, 0.25)
            f = FR((0, (y0 + y1) / 2, s * top), (0, 0, s), Y)
            if y1 - y0 > 5:
                g.ribs(f, 2.1, y1 - y0 - 1.6, 4)
                g.corners(f, 2.6, y1 - y0 - 0.9, 0.0, 0.26)
            else:
                g.panel(f, 2.2, y1 - y0 - 0.6)
            for t in (1, -1):
                side = FR((t * x, (y0 + y1) / 2, s * (1.7 + top) / 2), (t, 0, 0), Z)
                g.slab("Hardware", side, min(3.4, y1 - y0 - 0.9), 0.75, 0.14, 0.2, 0.04)
                for u in ((-0.6, 0.6) if y1 - y0 > 3 else (0.0,)):
                    g.slab("Detail", side @ Matrix.Translation((u, 0, 0.08)), 0.35, 0.65, 0.16, 0.08, 0.05)
        # the square armored cheek
        g.block("Primary", 11.1, 17.7, 2.75, s * 1.45, s * 4.35, 0.75, 0.4)
        g.block("Accent", 16.0, 16.85, 2.9, s * 1.4, s * 4.5, 0.8, 0.08)
        for t in (1, -1):
            side = FR((t * 2.75, 13.6, s * 2.8), (t, 0, 0), Z)
            g.panel(side, 3.9, 2.1, "Secondary", 0.28)
            g.slab("Hardware", side @ Matrix.Translation((0, 0, 0.25)), 2.2, 0.8, 0.12, 0.2, 0.04)
        top_ = FR((0, 13.6, s * 4.35), (0, 0, s), Y)
        g.ribs(top_, 2.8, 3.8, 3)
        g.eye((0, 11.95, s * 4.1), (0, 0, s), 0.6)
    g.number(FR((3.03, 13.6, 2.8), X, Z), "05", 1.3, 0.14)
    g.number(FR((-3.03, 13.6, 2.8), (-1, 0, 0), Z), "05", 1.3, 0.14)
    g.conductors(-1.8, 20.8, 1.2)
    g.clamp(4.9, 1.85, 2.75)
    g.clamp(10.45, 1.85, 2.75)
    g.clamp(19.2, 1.75, 2.45)
    g.tip(21.5, 1.7, 1.2, 2.65)
    return g.b
