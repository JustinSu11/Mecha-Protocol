"""Throne Bombard: a short siege bombard with an eight-sided crowned mouth of tusks and a belt of grenades slung over its breech.

References: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403
from kit.scatter import case

GRADE = "Warlord"
MUZZLE = (0, 13.9, -0.8)
PAINTS = {
    "Primary": "#98182c",
    "Secondary": "#e3d4ae",
    "Accent": "#dba53a",
    "Hardware": "#19181d",
    "Detail": "#7b828e",
    "Glow": "#ff2430",
}
MESHES = {c: [("*", (c,))] for c in PAINTS}
GLOW = "#ff2430"
PLAIN = 10500
V = Vector
Z0 = -0.8


class Gun:
    """The three layers of a launcher along y: `k` stays as it is far away, `m` too, and `o` only shows close up."""

    def __init__(self, name, colors, z0):
        self.b = Remake(name, (14, 28, 14), colors, {c: [("*", (c,))] for c in colors})
        self.z0 = z0
        self.k = self.b.node("keep", soft=0)
        self.m = self.b.main
        self.m.bevel = 0
        self.o = self.b.node("orn", soft=0, ornament=True)

    def out(self, deg):
        a = math.radians(deg)
        return V((math.cos(a), 0, math.sin(a)))

    def at(self, deg, r, y):
        return self.out(deg) * r + V((0, y, self.z0))

    def face(self, deg, r, y):
        """A frame that lies on the round of the gun: u goes around, v goes along the gun."""
        e = self.out(deg)
        return face(self.at(deg, r, y), (-e.z, 0, e.x), Y, e)

    def lathe(self, q, ch, prof, sides=12, turn=0.0):
        """A closed lathed shape about the bore, from (y, r) points."""
        rings = []
        for y, r in prof:
            rings.append([tuple(self.at(turn + 360 * i / sides, r, y)) for i in range(sides)])
        q.loft(ch, FLAT, rings)

    def ring(self, q, ch, y0, y1, r, ri, sides=8, c=0.2, turn=22.5):
        """A thick ring with cut edges."""
        prof = [(y0, ri), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, ri)]
        rings = [[tuple(self.at(turn + 360 * i / sides, rr, y)) for i in range(sides)] for y, rr in prof]
        q.loft(ch, FLAT, [*rings, rings[0]], caps=False)

    def rod(self, q, ch, a, b, r, sides=6):
        spun(q, ch, a, b, [(0, r), (1, r)], sides)

    def bolt(self, at, way, r=0.3, ch="Detail", q=None):
        at, way = V(at), V(way).normalized()
        spun(q or self.o, ch, at - way * 0.1, at + way * r * 0.7, [(0, r), (0.55, r), (1, r * 0.6)], 8)
        spun(q or self.o, "Hardware", at - way * 0.12, at + way * r * 0.2, [(0, r * 1.45), (0.6, r * 1.45), (1, r * 1.2)], 8)

    def plate(self, deg, r, y0, y1, w, ch="Primary", t=0.45, rim="Accent", q=None, hatch=True, bolts=True):
        """A war plate on the gun with a brass edge, a raised middle and bolts. `r` is where its back lies."""
        q = q or self.k
        long = y1 - y0
        f = self.face(deg, r, (y0 + y1) / 2)
        cut = min(w, long) * 0.24
        shape = box(-w / 2, -long / 2, w / 2, long / 2, cut)
        q.slab(ch, f, shape, t, 0.14)
        if rim:
            q.band(rim, f, shape, 0.04, 0.34, t - 0.08, 0.26)
        out = self.out(deg)
        if hatch:
            self.o.slab("Hardware", f @ Matrix.Translation((0, 0, t - 0.05)), box(-w * 0.22, -long * 0.27, w * 0.22, long * 0.27, 0.2), 0.16, 0.04)
            self.o.slab(ch, f @ Matrix.Translation((0, 0, t + 0.05)), box(-w * 0.16, -long * 0.2, w * 0.16, long * 0.2, 0.18), 0.2, 0.08)
            for v in (-long * 0.11, long * 0.11):
                self.o.slab("Detail", f @ Matrix.Translation((0, v, t + 0.2)), box(-w * 0.12, -0.1, w * 0.12, 0.1, 0.05), 0.12, 0.03)
        if bolts:
            for u in (-1, 1):
                for v in (-1, 1):
                    self.bolt(f @ V((u * (w / 2 - 0.55), v * (long / 2 - 0.55), t)), out, 0.26)

    def horn(self, q, ch, pts, radii, sides=6):
        pipe(q, ch, pts, lambda t: radii[round(t * (len(radii) - 1))], sides, 1)

    def round_(self, a, b, r, sides=10):
        """A fat grenade from a to b: brass case, rim, burning band and a bone nose."""
        a, b = V(a), V(b)
        k = self.k
        spun(k, "Accent", a, a.lerp(b, 0.56), [(0, r), (0.2, r * 1.06), (0.21, r * 0.88), (0.3, r), (1, r)], sides)
        spun(k, "Glow", a.lerp(b, 0.55), a.lerp(b, 0.66), [(0, r * 0.92), (1, r * 0.92)], sides)
        spun(k, "Secondary", a.lerp(b, 0.65), b, [(0, r), (0.4, r * 0.93), (0.75, r * 0.65), (1, r * 0.22)], sides)
        d = (b - a).normalized()
        spun(self.o, "Detail", a - d * 0.14, a + d * 0.1, [(0, r * 0.45), (1, r * 0.5)], 16)
        spun(self.o, "Hardware", a - d * 0.2, a, [(0, r * 0.2), (1, r * 0.22)], 10)
        for t in (0.34, 0.45):
            spun(self.o, "Detail", a.lerp(b, t), a.lerp(b, t + 0.035), [(0, r * 1.0), (0.5, r * 1.06), (1, r * 1.0)], 24)
        spun(self.o, "Accent", a.lerp(b, 0.66), a.lerp(b, 0.7), [(0, r * 1.02), (1, r * 1.02)], 24)

    def chain(self, pts, long=0.8, r=0.13, ch="Accent"):
        """A brass chain along these points, only for close up."""
        path = curve([V(q) for q in pts], 10)
        gone, last, i = 0.0, path[0], 0
        for p in path[1:]:
            gone += (p - last).length
            last = p
            if gone < long * 0.62:
                continue
            gone = 0.0
            d = (path[min(path.index(p) + 1, len(path) - 1)] - p)
            d = d.normalized() if d.length else V((0, 1, 0))
            u = d.orthogonal().normalized()
            if i % 2:
                u = d.cross(u)
            self.o.loop(ch, [p + d * math.cos(TAU * j / 10) * long * 0.5 + u * math.sin(TAU * j / 10) * long * 0.3 for j in range(10)], r, 6)
            i += 1

    def bearings(self, r):
        """The round black bearing on both sides, at z = 0, with a brass cap."""
        k, o = self.k, self.o
        for s in (-1, 1):
            spun(k, "Hardware", (s * r, 0, 0), (s * 5.3, 0, 0), [(0, 2.5), (0.6, 2.2), (1, 2.0)], 12)
            spun(k, "Hardware", (s * 5.2, 0, 0), (s * 6.7, 0, 0), [(0, 2.3), (0.18, 2.75), (0.85, 2.75), (1, 2.45)], 14)
            spun(k, "Accent", (s * 6.62, 0, 0), (s * 6.85, 0, 0), [(0, 1.95), (1, 1.85)], 14)
            spun(k, "Hardware", (s * 6.75, 0, 0), (s * 6.93, 0, 0), [(0, 1.45), (1, 1.4)], 14)
            spun(k, "Accent", (s * 6.85, 0, 0), (s * 7, 0, 0), [(0, 0.95), (1, 0.75)], 6)
            spun(o, "Detail", (s * 4.4, 0, 0), (s * 4.8, 0, 0), [(0, 2.55), (0.5, 2.75), (1, 2.55)], 32)
            for i in range(8):
                t = TAU * i / 8 + 0.39
                self.bolt((s * 6.83, math.cos(t) * 2.3, math.sin(t) * 2.3), (s, 0, 0), 0.24)


def war_horn(g, c):
    """A round, curved bone horn with gold bands. It grows out of a black and gold socket on the mouth ring."""
    k = g.k
    pts = [g.at(c, 4.1, 11.95), g.at(c, 5.3, 11.25), g.at(c, 6.05, 9.9), g.at(c, 6.18, 8.35), g.at(c, 5.75, 6.8)]
    radii = [0.62, 0.58, 0.44, 0.26, 0.05]

    def thick(t):
        i = min(int(t * 4), 3)
        return radii[i] + (radii[i + 1] - radii[i]) * (t * 4 - i)

    path = pipe(k, "Secondary", pts, thick, 12, 1)
    d = (V(pts[1]) - V(pts[0])).normalized()
    root = V(pts[0])
    spun(k, "Hardware", root - d * 0.45, root + d * 0.62, [(0, 1.0), (1, 0.85)], 12)
    spun(k, "Accent", root + d * 0.5, root + d * 0.88, [(0, 0.95), (1, 0.72)], 12)
    for t, wide in ((0.5, 0.55),):
        i = round(t * (len(path) - 1))
        way = (path[i + 1] - path[i - 1]).normalized()
        r = thick(i / (len(path) - 1))
        spun(k, "Accent", path[i] - way * wide / 2, path[i] + way * wide / 2, [(0, r * 0.95), (0.5, r + 0.16), (1, r * 0.95)], 12)


def crisp_box(q, ch, w, low, high, y0, y1, cut, d=0.2, deep=0.27):
    """A box across the gun with cut long edges and cut ends. The ends are steeper than 45 degrees, so every edge shades hard."""
    rings = []
    for y, less in ((y0, d), (y0 + deep, 0), (y1 - deep, 0), (y1, d)):
        x, lo, hi, c = w - less, low + less, high - less, cut - less * 0.586
        rings.append([(c - x, y, lo), (x - c, y, lo), (x, y, lo + c), (x, y, hi - c), (x - c, y, hi), (c - x, y, hi), (-x, y, hi - c), (-x, y, lo + c)])
    q.loft(ch, FLAT, rings)


def breech_box(g):
    """The feed housing under the belt, with a louvered war plate in a gold frame on its front and its rear end."""
    k = g.k
    crisp_box(k, "Primary", 3.55, -6.72, -3.2, -12.0, -5.6, 0.75)
    for y, s, top in ((-5.6, 1, -4.85), (-12.0, -1, -4.8)):
        mid, half = (top - 6.3) / 2, (top + 6.3) / 2
        f = face((0, y, mid), X, Z, (0, s, 0))
        shape = box(-2.5, -half, 2.5, half, 0.4)
        k.slab("Primary", f, shape, 0.3, 0.08)
        k.band("Accent", f, shape, 0.16, 0.44, 0.22, 0.24)
        k.slab("Hardware", f @ Matrix.Translation((0, 0, 0.25)), box(-1.55, -half + 0.36, 1.55, half - 0.36, 0.15), 0.14, 0.04)
        for u in (-0.75, 0.75):
            k.slab("Detail", f @ Matrix.Translation((u, 0, 0.34)), box(-0.22, -half + 0.48, 0.22, half - 0.48, 0.08), 0.16, 0.04)
        for u in (-1.9, 1.9):
            for v in (-half + 0.45, half - 0.45):
                spun(k, "Accent", f @ V((u, v, 0.25)), f @ V((u, v, 0.52)), [(0, 0.25), (1, 0.2)], 6)
        for u in (-2.95, 2.95):
            spun(k, "Detail", f @ V((u, -mid - 5.9, -0.1)), f @ V((u, -mid - 5.9, 0.25)), [(0, 0.3), (1, 0.24)], 6)


def bombard(g):
    k, m, o = g.k, g.m, g.o

    # ---- the mouth: an eight-sided crown, a deep black bore and eight tusks that bite inward
    g.ring(k, "Primary", 10.1, 13.25, 4.65, 3.3, c=0.4)
    g.ring(k, "Accent", 13.1, 13.65, 4.4, 3.1, c=0.15)
    g.ring(k, "Hardware", 9.6, 10.25, 4.3, 3.3, c=0.1)
    g.ring(o, "Accent", 10.5, 10.9, 4.82, 4.4, c=0.1)
    g.ring(k, "Hardware", 3.4, 13.4, 3.12, 2.85, sides=14, c=0.05)
    g.lathe(k, "Hardware", [(5.4, 2.95), (5.9, 2.95)], 14)
    g.round_(g.at(0, 0, 5.8), g.at(0, 0, 10.4), 1.55)
    for i in range(8):
        a = 45 * i
        # a tusk over each flat of the mouth, curving in
        g.horn(k, "Secondary", [g.at(a, 3.9, 13.2), g.at(a, 3.75, 13.6), g.at(a, 3.15, 13.82), g.at(a, 2.55, 13.75)], [0.55, 0.45, 0.28, 0.07])
        spun(o, "Accent", g.at(a, 3.9, 13.35), g.at(a, 3.83, 13.75), [(0, 0.7), (0.6, 0.68), (1, 0.5)], 16)
        # the crown: a curved bone horn from each corner, swept back over the tube, its root deep in a socket
        war_horn(g, a + 22.5)
        g.plate(a, 4.2, 11.05, 12.95, 2.35, "Primary", 0.3, None, q=m, hatch=False, bolts=False)
        o.band("Accent", g.face(a, 4.2, 12.0), box(-0.92, -0.95, 0.92, 0.95, 0.4), 0.04, 0.34, 0.22, 0.26)
        g.bolt(g.at(a, 4.55, 12.45), g.out(a), 0.3)
        g.bolt(g.at(a, 4.55, 11.55), g.out(a), 0.3)

    # ---- the furnace: a burning heart half covered by four plates and four rams
    g.lathe(k, "Glow", [(3.2, 3.3), (9.8, 3.3)], 8, 22.5)
    for y in (3.2, 6.25, 9.15):
        g.ring(k, "Hardware", y, y + 0.6, 4.05, 3.1, c=0.12)
        for i in range(8):
            g.bolt(g.at(45 * i, 3.72, y + 0.3), g.out(45 * i), 0.24)
    for a in (0, 90, 180, 270):
        for y0, y1 in ((3.85, 6.2), (6.9, 9.1)):
            g.plate(a, 3.3, y0, y1, 2.35, "Primary", 0.55, "Accent")
    for a in (45, 135, 225, 315):
        for side in (-7, 7):
            g.rod(k, "Hardware", g.at(a + side, 3.65, 3.5), g.at(a + side, 3.65, 6.6), 0.34)
            g.rod(k, "Detail", g.at(a + side, 3.65, 6.4), g.at(a + side, 3.65, 9.5), 0.22)
            for y in (4.35, 5.45, 7.9):
                spun(o, "Accent", g.at(a + side, 3.65, y - 0.15), g.at(a + side, 3.65, y + 0.15), [(0, 0.36), (0.2, 0.46), (0.8, 0.46), (1, 0.36)], 16)
        k.slab("Hardware", g.face(a, 3.05, 7.85), box(-1.0, -0.3, 1.0, 0.3, 0.1), 0.85, 0.08)
        # brass cage bars across the fire
        for y in (4.9, 7.75):
            o.slab("Accent", g.face(a, 3.3, y), box(-1.2, -0.16, 1.2, 0.16, 0.05), 0.2, 0.05)

    # ---- the middle that carries the bearings
    g.lathe(k, "Hardware", [(-4.0, 3.85), (3.3, 3.85)], 8, 22.5)
    for a in (90, 270):
        g.plate(a, 3.4, -3.5, 2.95, 3.0, "Primary", 0.55)
    for a in (45, 135, 225, 315):
        f = g.face(a, 3.5, -0.3)
        m.slab("Detail", f, box(-1.15, -2.9, 1.15, 2.9, 0.35), 0.3, 0.1)
        for i in range(6):
            o.slab("Hardware", f @ Matrix.Translation((0, -2.1 + i * 0.84, 0.25)), box(-0.85, -0.2, 0.85, 0.2, 0.05), 0.16, 0.04)
        for v in (-2.55, 2.55):
            for u in (-0.75, 0.75):
                g.bolt(f @ V((u, v, 0.3)), g.out(a), 0.2)
    for a in (0, 180):
        for y in (-3.0, 2.55):
            g.plate(a, 3.45, y - 0.5, y + 0.5, 2.4, "Primary", 0.45, "Accent", q=o, hatch=False)
    g.bearings(3.3)

    # ---- the collar between the belt and the middle
    g.ring(k, "Primary", -5.3, -3.8, 4.6, 2.8, c=0.3)
    g.ring(k, "Accent", -4.05, -3.55, 4.35, 3.0, c=0.1)
    g.ring(o, "Accent", -5.45, -5.05, 4.3, 3.0, c=0.1)
    for i in range(8):
        g.plate(45 * i, 4.05, -5.0, -4.1, 1.7, "Hardware", 0.3, None, q=o, hatch=False, bolts=False)
        g.bolt(g.at(45 * i - 0, 4.33, -4.55), g.out(45 * i), 0.3, "Accent")

    # ---- the breech: a black drum with sprockets, and the belt of grenades slung over it
    g.lathe(k, "Hardware", [(-12.4, 2.9), (-5.2, 2.9)], 12)
    for y in (-10.6, -7.3):
        g.ring(o, "Detail", y - 0.35, y + 0.35, 3.75, 2.8, sides=10, c=0.12, turn=0)
        for i in range(9):
            a = -34 + 31 * i + 15.5
            if a < 225:
                o.slab("Detail", g.face(a, 3.55, y), box(-0.35, -0.35, 0.35, 0.35, 0.1), 0.75, 0.12)
    angles = [-34 + 31 * i for i in range(9)]
    for a in angles:
        g.round_(g.at(a, 5.2, -12.0), g.at(a, 5.2, -5.55), 1.15)
        # the link that holds each grenade, and its clasp
        for y in (-10.6, -7.3):
            spun(k, "Hardware", g.at(a, 5.2, y - 0.38), g.at(a, 5.2, y + 0.38), [(0, 1.3), (1, 1.3)], 7)
            g.bolt(g.at(a, 6.45, y), g.out(a), 0.2, "Accent")
    for a, b in zip(angles, angles[1:]):
        for y in (-10.6, -7.3):
            o.slab("Hardware", g.face((a + b) / 2, 4.55, y), box(-0.75, -0.3, 0.75, 0.3, 0.1), 0.6, 0.1)
            o.turned("Detail", g.at((a + b) / 2, 5.15, y - 0.5), g.at((a + b) / 2, 5.15, y + 0.5), [(0, 0.2), (0.2, 0.3), (0.8, 0.3), (1, 0.2)], 14)
    # the feed housing below: the belt runs into its sides
    breech_box(g)
    for s in (-1, 1):
        for y in (-10.6, -7.3):
            case(o, "Accent", [(y - 0.45, 3.85, -5.55, -4.0), (y + 0.45, 3.85, -5.55, -4.0)], corner=0.25)
        f = face((s * 3.55, -8.95, -5.3), Y, Z, (s, 0, 0))
        m.slab("Hardware", f, box(-1.0, -0.9, 1.0, 0.9, 0.25), 0.25, 0.06)
        for i in (-1, 0, 1):
            o.slab("Detail", f @ Matrix.Translation((i * 0.55, 0, 0.2)), box(-0.16, -0.65, 0.16, 0.65, 0.05), 0.14, 0.04)
        for u in (-2.4, 2.4):
            g.bolt(f @ V((u, 0.5, 0.12)), (s, 0, 0), 0.26, "Accent")
            g.bolt(f @ V((u, -0.7, 0.12)), (s, 0, 0), 0.26)
    f = face((0, -8.8, -6.7), X, Y, (0, 0, -1))
    m.slab("Hardware", f, box(-2.6, -2.2, 2.6, 2.2, 0.5), 0.2, 0.06)
    for i in range(5):
        o.slab("Detail", f @ Matrix.Translation((0, -1.6 + i * 0.8, 0.14)), box(-2.0, -0.2, 2.0, 0.2, 0.05), 0.12, 0.03)
    for x in (-2.35, 2.35):
        for y in (-10.6, -8.8, -7.0):
            g.bolt((x, y, -6.85), (0, 0, -1), 0.22, "Accent")

    # ---- the back: a shut breech block with a burning ring and a wheel lock
    g.ring(k, "Primary", -13.55, -12.0, 4.4, 1.6, c=0.4)
    g.ring(m, "Accent", -12.45, -12.05, 4.62, 3.9, c=0.1)
    g.ring(k, "Accent", -13.75, -13.45, 3.7, 2.9, c=0.08)
    g.ring(k, "Glow", -13.65, -13.45, 2.75, 1.9, sides=14, c=0.04, turn=0)
    g.lathe(k, "Hardware", [(-13.75, 1.7), (-13.45, 1.95), (-12.2, 1.95)], 14)
    g.lathe(k, "Accent", [(-14.0, 0.7), (-13.7, 0.85)], 6)
    for i in range(4):
        a = 45 + 90 * i
        m.slab("Detail", face(g.at(a, 1.35, -13.72), tuple(g.out(a + 90)), tuple(g.out(a)), (0, -1, 0)), box(-0.28, -0.9, 0.28, 1.15, 0.12), 0.24, 0.07)
    for i in range(8):
        g.bolt(g.at(45 * i + 22.5, 3.3, -13.8), (0, -1, 0), 0.3)
        g.bolt(g.at(45 * i, 3.9, -13.6), (0, -1, 0), 0.24, "Accent")
        g.plate(45 * i, 3.85, -13.15, -12.55, 1.6, "Hardware", 0.3, None, q=o, hatch=False, bolts=False)

    # ---- pipes and chains along the flanks, clamped every few studs
    for a in (22.5, 157.5, 202.5, 337.5):
        pts = [g.at(a, 3.4, -4.4), g.at(a, 4.15, -3.2), g.at(a, 4.15, 2.6), g.at(a, 3.5, 3.6)]
        pipe(k, "Hardware", pts, 0.34, 6, 1)
        for y in (-2.4, -0.4, 1.7):
            spun(k, "Accent", g.at(a, 4.15, y - 0.22), g.at(a, 4.15, y + 0.22), [(0, 0.52), (1, 0.52)], 6)
        for y in (-3.0, -1.4, 0.6, 2.4):
            spun(o, "Detail", g.at(a, 4.15, y - 0.12), g.at(a, 4.15, y + 0.12), [(0, 0.4), (0.3, 0.46), (0.7, 0.46), (1, 0.4)], 20)
    for a in (58, 122, 238, 302):
        g.chain([g.at(a, 4.5, -4.3), g.at(a, 5.0, -1.0), g.at(a, 4.6, 3.5)])
        for y in (-4.3, 3.5):
            spun(m, "Accent", g.at(a, 3.6, y), g.at(a, 4.65, y), [(0, 0.35), (0.7, 0.3), (0.75, 0.45), (1, 0.4)], 6)
    # fine ribs and rivets for close up
    for y in (-2.9, -1.9, 1.6, 2.6):
        o.loop("Detail", [g.at(360 * i / 32, 3.72, y) for i in range(32)], 0.1, 6)
    for y in (10.2, 13.2):
        for i in range(32):
            g.bolt(g.at(360 * i / 32 + 5.6, 4.36 if y > 11 else 4.25, y), g.out(360 * i / 32 + 5.6), 0.16)


def build():
    g = Gun("WarlordLauncher2", PAINTS, Z0)
    bombard(g)
    return g.b
