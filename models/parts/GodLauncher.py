"""Chorus of Suns: a short barrel with a huge mouth inside a sun of gold rays, fed by five giant grenades in an open drum.

References from the sheet: RPG-7 and M32 MGL in World of Guns (https://store.steampowered.com/app/262410/World_of_Guns_Gun_Disassembly/),
siege gun, photo by Geoff B, CC BY (flickr), launcher row, photo by manhhai, CC BY (flickr)."""

from kit.remake import *  # noqa: F403

GRADE = "God"
MUZZLE = (0, 13.9, 0)
PAINTS = {
    "Primary": "#f4efe2",
    "Secondary": "#0e6e55",
    "Accent": "#cf8c14",
    "Gold": "#f2b52a",
    "Hardware": "#171b24",
    "Detail": "#b9bec8",
    "Glow": "#ffa51e",
}
MESHES = {
    "Primary": [("*", ("Primary",))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail",))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffa51e"
PLAIN = 10500
V = Vector


class Gun:
    """A launcher around the y axis. `k` stays as it is far away, `m` gets lighter there, and `o` only shows close up.
    Angles are in degrees: 0 is to the right, 90 is up."""

    def __init__(self, name, colors, meshes):
        self.b = Remake(name, (14, 28, 14), colors, meshes)
        self.k = self.b.node("keep", soft=0)
        self.m = self.b.main
        self.m.bevel = 0
        self.o = self.b.node("orn", soft=0, ornament=True)

    def out(self, deg):
        a = math.radians(deg)
        return V((math.cos(a), 0, math.sin(a)))

    def at(self, deg, r, y):
        return self.out(deg) * r + V((0, y, 0))

    def face(self, deg, r, y):
        """A plane on the round of the gun: u goes around, v goes forward."""
        e = self.out(deg)
        return face(self.at(deg, r, y), (-e.z, 0, e.x), Y, e)

    def lathe(self, q, ch, prof, sides=14, turn=0.0, at=(0, 0, 0)):
        """A closed lathed shape along y, from (y, r) points."""
        at = V(at)
        rings = [[tuple(at + self.at(turn + 360 * i / sides, r, y)) for i in range(sides)] for y, r in prof]
        q.loft(ch, FLAT, rings)

    def ring(self, q, ch, y0, y1, r, ri, sides=14, c=0.2, turn=0.0, at=(0, 0, 0)):
        """A thick ring with cut edges and a hole."""
        at = V(at)
        c = min(c, (y1 - y0) * 0.4, (r - ri) * 0.6)
        prof = [(y0, ri), (y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c), (y1, ri)]
        rings = [[tuple(at + self.at(turn + 360 * i / sides, rr, y)) for i in range(sides)] for y, rr in prof]
        q.loft(ch, FLAT, [*rings, rings[0]], caps=False)

    def shell(self, q, ch, deg, wide, y0, y1, r0, r1, c=0.18, n=4):
        """A curved plate of armor around the gun, `wide` degrees, with cut edges."""
        a0, a1 = math.radians(deg - wide / 2), math.radians(deg + wide / 2)
        arc(q, ch, frame((0, 0, 0), X, Z), r0, r1, a0, a1, -y1, -y0, c, n, 0.86)

    def rod(self, q, ch, a, b, r, sides=8):
        spun(q, ch, a, b, [(0, r), (1, r)], sides)

    def collar(self, q, ch, at, way, r, long=0.45, sides=10):
        at, way = V(at), V(way).normalized() * long / 2
        spun(q, ch, at - way, at + way, [(0, r * 0.82), (0.25, r), (0.75, r), (1, r * 0.82)], sides)

    def bolt(self, at, way, r=0.24, ch="Detail", q=None):
        at, way = V(at), V(way).normalized()
        spun(q or self.o, "Hardware", at - way * 0.1, at + way * r * 0.35, [(0, r * 1.45), (0.7, r * 1.45), (1, r * 1.2)], 8)
        spun(q or self.o, ch, at, at + way * r * 0.85, [(0, r), (0.6, r), (1, r * 0.6)], 6)

    def blade(self, q, ch, pts, sizes, wide):
        """A crisp blade through points. `sizes` is (half width along `wide`, half thickness) at each one."""
        pts = [V(p) for p in pts]
        wide = V(wide).normalized()
        rings = []
        for i, (p, (w, t)) in enumerate(zip(pts, sizes)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            n = d.cross(wide).normalized()
            u = n.cross(d).normalized()
            rings.append([tuple(p + u * a * w + n * b * t) for a, b in ((-1, 0), (-0.55, -1), (0.55, -1), (1, 0), (0.55, 1), (-0.55, 1))])
        q.loft(ch, FLAT, rings)

    def bearings(self, inner, rim="Primary"):
        """The round black bearing on both sides, at y = 0 and z = 0."""
        k, o = self.k, self.o
        for s in (-1, 1):
            out = lambda x: (s * x, 0, 0)
            spun(k, "Hardware", out(inner), out(5.6), [(0, 2.55), (0.4, 2.55), (0.45, 2.15), (1, 2.15)], 12)
            spun(k, rim, out(5.2), out(5.85), [(0, 2.6), (0.25, 3.0), (0.75, 3.0), (1, 2.7)], 12)
            spun(k, "Hardware", out(5.7), out(6.7), [(0, 2.45), (0.15, 2.6), (0.8, 2.6), (1, 2.35)], 12)
            spun(k, "Accent", out(6.6), out(6.85), [(0, 1.9), (1, 1.8)], 12)
            spun(k, "Hardware", out(6.75), out(6.92), [(0, 1.4), (1, 1.35)], 12)
            spun(k, "Gold", out(6.85), out(7.0), [(0, 0.95), (1, 0.75)], 6)
            for i in range(8):
                t = TAU * i / 8 + 0.39
                self.bolt((s * 6.83, math.cos(t) * 2.18, math.sin(t) * 2.18), (s, 0, 0), 0.22)
                self.bolt((s * 5.83, math.cos(t + 0.39) * 2.78, math.sin(t + 0.39) * 2.78), (s, 0, 0), 0.14, "Gold")

    def grenade(self, a, b, r, case="Accent", body="Secondary", sides=10):
        """A fat grenade from its base at a to its tip at b: gold rim, case, a band of light and a pointed nose."""
        a, b = V(a), V(b)
        k, o = self.k, self.o
        d = (b - a).normalized()
        long = (b - a).length
        at = lambda t: a + d * long * t
        spun(k, "Gold", at(0), at(0.11), [(0, r * 0.86), (0.35, r * 1.08), (1, r * 1.08)], sides)
        spun(k, case, at(0.1), at(0.43), [(0, r * 0.97), (1, r * 0.97)], sides)
        spun(k, "Primary", at(0.42), at(0.48), [(0, r * 1.07), (1, r * 1.07)], sides)
        spun(k, "Glow", at(0.48), at(0.54), [(0, r * 0.9), (1, r * 0.9)], sides)
        spun(k, "Primary", at(0.54), at(0.59), [(0, r * 1.05), (1, r * 1.05)], sides)
        spun(k, body, at(0.59), at(0.9), [(0, r * 0.96), (0.3, r * 0.93), (0.7, r * 0.7), (1, r * 0.36)], sides)
        spun(k, "Gold", at(0.89), b, [(0, r * 0.4), (0.4, r * 0.28), (1, r * 0.06)], sides)
        spun(o, "Detail", at(-0.015), at(0.01), [(0, r * 0.4), (1, r * 0.4)], 14)
        for t in (0.18, 0.37):
            spun(o, "Accent", at(t), at(t + 0.035), [(0, r * 0.98), (0.5, r * 1.04), (1, r * 0.98)], 20)


# ---------------------------------------------------------------- the mouth and the sun


def ray(g, deg, y, r0, r1, back, wide, ch="Gold", thick=0.36):
    """One ray of the sun: it leaves the collar, bends back and ends in a point."""
    e = g.out(deg)
    side = (-e.z, 0, e.x)
    mid = r0 + (r1 - r0) * 0.55
    pts = [g.at(deg, r0 - 0.5, y), g.at(deg, mid, y - back * 0.28), g.at(deg, (mid + r1) / 2, y - back * 0.62), g.at(deg, r1, y - back)]
    g.blade(g.k, ch, pts, [(wide, thick), (wide * 1.12, thick), (wide * 0.6, thick * 0.8), (0.07, 0.15)], side)


def mouth(g):
    k, m, o = g.k, g.m, g.o
    # The mouth: a white ring in a gold lip, and a deep black bore with a light at its bottom.
    g.ring(k, "Primary", 11.3, 13.35, 4.75, 3.2, c=0.45, turn=11.25)
    g.ring(k, "Gold", 13.15, 13.9, 4.95, 3.25, c=0.25, turn=11.25)
    g.ring(k, "Gold", 11.0, 11.55, 4.92, 3.4, c=0.15, turn=11.25)
    g.ring(k, "Hardware", 2.8, 13.45, 3.3, 3.0, c=0.05, turn=11.25)
    g.lathe(k, "Hardware", [(2.6, 3.15), (3.4, 3.15)], 16, 11.25)
    g.ring(k, "Glow", 5.2, 5.7, 3.05, 2.55, c=0.05, turn=11.25)
    g.lathe(k, "Glow", [(3.35, 1.25), (3.65, 0.9)], 12)
    for i in range(16):
        g.shell(o, "Secondary", 22.5 * i + 22.5, 13, 11.75, 12.85, 4.6, 4.92, 0.08, 2)
        g.bolt(g.at(22.5 * i + 11.25, 4.0, 13.9), (0, 1, 0), 0.2)
    # The collar that carries the sun, with light under it.
    g.ring(k, "Glow", 10.45, 11.05, 4.45, 3.2, c=0.08, turn=11.25)
    g.ring(k, "Gold", 9.3, 10.55, 4.85, 3.2, c=0.3, turn=11.25)
    g.ring(k, "Hardware", 8.6, 9.35, 4.3, 3.2, c=0.1, turn=11.25)


def sun(g):
    """The sun itself, big in the outline: it reaches furthest on the diagonals of the block."""
    k, m, o = g.k, g.m, g.o
    g.ring(k, "Gold", 8.9, 9.65, 4.75, 3.0, sides=16, c=0.2, turn=11.25)
    g.ring(k, "Glow", 9.55, 9.95, 4.45, 3.2, sides=16, c=0.06, turn=11.25)
    for i in range(4):
        a = 90 * i
        ray(g, a + 45, 9.3, 4.4, 9.25, 2.4, 1.3, "Gold", 0.42)
        ray(g, a, 9.3, 4.4, 6.95, 1.9, 1.05, "Gold", 0.4)
        for d in (22.5, 67.5):
            ray(g, a + d, 9.5, 4.3, 6.6, 0.9, 0.68, "Primary", 0.3)
    for i in range(8):
        a = 45 * i
        e = g.out(a)
        # a white spine with light on the root of each great ray
        g.blade(m, "Primary", [g.at(a, 4.2, 9.75), g.at(a, 5.6, 9.25)], [(0.45, 0.26), (0.14, 0.14)], (-e.z, 0, e.x))
        g.bolt(g.at(a, 4.25, 10.0), (0, 1, 0), 0.36, "Glow", m)
    # The halo that floats through the rays.
    g.ring(m, "Gold", 8.0, 8.45, 6.2, 5.75, sides=24, c=0.12)
    for i in range(16):
        g.bolt(g.at(22.5 * i + 11.25, 5.97, 8.45), (0, 1, 0), 0.16)


# ---------------------------------------------------------------- the barrel between the sun and the drum


def barrel(g):
    k, m, o = g.k, g.m, g.o
    g.lathe(k, "Hardware", [(-4.6, 3.55), (2.9, 3.55)], 16, 11.25)
    g.ring(k, "Hardware", 2.8, 8.8, 3.55, 3.2, c=0.05, turn=11.25)
    # A core of light, half covered by eight plates of white armor in gold.
    g.ring(k, "Glow", 3.4, 7.9, 3.78, 3.45, sides=16, c=0.05, turn=11.25)
    for i in range(8):
        a = 45 * i + 22.5
        g.shell(m, "Primary", a, 34, 2.9, 8.5, 3.65, 4.4, 0.24)
        g.shell(m, "Gold", a, 36, 7.9, 8.75, 3.6, 4.55, 0.12, 3)
        g.shell(m, "Gold", a, 36, 2.6, 3.3, 3.6, 4.55, 0.12, 3)
        f = g.face(a, 4.38, 5.55)
        shape = [(-0.8, -1.7), (0.8, -1.7), (0.8, 0.9), (0, 2.0), (-0.8, 0.9)]
        m.slab("Secondary", f, shape, 0.28, 0.08)
        m.band("Gold", f, shape, 0.0, 0.22, 0.2, 0.18)
        o.slab("Gold", f @ Matrix.Translation((0, -0.15, 0.25)), [(0, -0.75), (0.34, 0), (0, 0.75), (-0.34, 0)], 0.2, 0.06)
        for u in (-0.5, 0.5):
            g.bolt(f @ V((u, -1.35, 0.3)), g.out(a), 0.15)
        # dark ribs in the gap between two plates
        for y in (3.9, 5.1, 6.3, 7.4):
            o.slab("Detail", g.face(45 * i, 3.8, y), box(-0.3, -0.18, 0.3, 0.18, 0.06), 0.25, 0.05)
    # The saddle of the bearings: two white hoops with gold, and black machinery between.
    for y0, y1 in ((-3.1, -1.9), (1.7, 2.75)):
        g.ring(k, "Primary", y0, y1, 4.55, 3.4, c=0.3, turn=11.25)
        g.ring(o, "Gold", y0 + 0.4, y0 + 0.7, 4.72, 4.3, c=0.07, turn=11.25)
        for i in range(12):
            g.bolt(g.at(30 * i + 15, 4.45, y1 - 0.18), g.out(30 * i + 15), 0.17)
    g.ring(m, "Hardware", -2.0, 1.8, 3.9, 3.4, c=0.15, turn=11.25)
    for a in (60, 90, 120, 240, 270, 300):
        f = g.face(a, 3.8, -0.1)
        m.slab("Detail", f, box(-0.5, -1.65, 0.5, 1.65, 0.2), 0.36, 0.1)
        for v in (-1.15, -0.38, 0.38, 1.15):
            o.slab("Hardware", f @ Matrix.Translation((0, v, 0.3)), box(-0.42, -0.13, 0.42, 0.13, 0.04), 0.18, 0.04)
    for a in (90, 270):
        f = g.face(a, 4.25, -0.1)
        m.slab("Primary", f, box(-1.15, -1.1, 1.15, 1.1, 0.45), 0.42, 0.14)
        m.band("Gold", f, box(-1.15, -1.1, 1.15, 1.1, 0.45), 0.0, 0.28, 0.32, 0.2)
        o.turned("Glow", f @ V((0, 0, 0.3)), f @ V((0, 0, 0.66)), [(0, 0.5), (1, 0.34)], 10)
        o.turned("Gold", f @ V((0, 0, 0.4)), f @ V((0, 0, 0.56)), [(0, 0.66), (1, 0.62)], 12)
    # Four gold pipes from the drum to the sun, clamped all the way.
    for a in (45, 135, 225, 315):
        pts = [g.at(a, 3.25, -4.75), g.at(a, 4.95, -3.7), g.at(a, 4.95, 7.6), g.at(a, 4.4, 9.0)]
        pipe(m, "Detail", pts, 0.34, 8, 1)
        for y in (-3.6, -0.9, 1.9, 4.6, 7.2):
            g.collar(m, "Gold", g.at(a, 4.95, y), (0, 1, 0), 0.54, 0.45, 8)
            o.slab("Hardware", g.face(a, 3.9, y), box(-0.22, -0.2, 0.22, 0.2, 0.05), 0.9, 0.05)


# ---------------------------------------------------------------- the open drum with its five grenades


def drum(g):
    k, m, o = g.k, g.m, g.o
    ry = 4.7
    g.lathe(k, "Hardware", [(-12.6, 2.1), (-4.5, 2.1)], 12)
    for y in (-11.4, -9.7, -8.0, -6.3):
        g.ring(o, "Detail", y, y + 0.4, 2.35, 1.9, c=0.1)
    g.ring(m, "Gold", -9.6, -8.2, 2.75, 1.9, c=0.2)
    # A star of five arms at each end holds the grenades, so the drum stays open.
    for y0, y1, hub in ((-5.0, -4.3, 3.0), (-12.75, -11.95, 3.7)):
        g.ring(k, "Primary", y0, y1, hub, 1.9, sides=20, c=0.25)
        g.ring(m, "Gold", y0 + 0.2, y1 - 0.2, hub + 0.3, hub - 0.3, sides=20, c=0.1)
        g.ring(m, "Glow", y0 - 0.3, y1 + 0.3, hub - 0.8, hub - 1.15, sides=20, c=0.04)
        for i in range(5):
            a = 90 + 72 * i
            c = g.at(a, ry, 0)
            # a cup around the end of each grenade
            if y0 < -10:
                g.ring(k, "Primary", y0 - 0.32, y1 + 0.32, 1.95, 1.3, sides=10, c=0.18, at=c)
                # a primer in the back of the cup
                g.lathe(m, "Hardware", [(-12.85, 1.36), (-12.5, 1.36)], 10, at=c)
                g.lathe(m, "Gold", [(-13.2, 0.45), (-12.8, 0.7)], 8, at=c)
                g.ring(m, "Glow", -12.98, -12.75, 1.05, 0.72, sides=10, c=0.04, at=c)
            f = face((0, y0 if y0 < -10 else y1, 0), X, Z, (0, -1 if y0 < -10 else 1, 0))
            e = g.out(a)
            for q in (hub - 0.45,) if y0 < -10 else ():
                p0, p1 = e * 2.0, e * q
                side = V((-e.z, 0, e.x)) * 0.36
                k.loft("Gold", FLAT, [[tuple(p + V((0, y, 0))) for p in (p0 - side, p1 - side, p1 + side, p0 + side)] for y in (y0 - 0.15, y1 + 0.15)])
            for j in (-20, 20) if y0 < -10 else (-36, 36):
                g.bolt(g.at(a + j, hub - 0.55, y0 if y0 < -10 else y1), (0, -1 if y0 < -10 else 1, 0), 0.2)
    for i in range(5):
        a = 90 + 72 * i
        e = g.out(a)
        c = g.at(a, ry, 0)
        g.grenade(c + V((0, -12.55, 0)), c + V((0, -4.8, 0)), 1.66)
        # a gold strap around each, on a black arm from the spindle
        g.ring(k, "Gold", -9.25, -8.55, 1.92, 1.45, sides=12, c=0.14, at=c)
        g.blade(k, "Hardware", [g.at(a, 1.9, -8.9), g.at(a, 3.2, -8.9)], [(0.55, 0.42), (0.45, 0.34)], (0, 1, 0))
        g.bolt(c + e * 1.9 + V((0, -8.9, 0)), e, 0.3, "Gold")
        # a tie bar between two grenades, from star to star
        b = a + 36
        g.rod(m, "Detail", g.at(b, 2.7, -12.2), g.at(b, 2.7, -4.7), 0.28, 8)
        for y in (-10.6, -8.9, -7.2):
            g.collar(o, "Accent", g.at(b, 2.7, y), (0, 1, 0), 0.46, 0.4)
    # The back: a second, small sun with a burning heart.
    g.ring(k, "Gold", -13.25, -12.65, 3.0, 1.6, c=0.2)
    g.ring(m, "Glow", -13.4, -13.1, 2.3, 1.55, c=0.06)
    g.lathe(k, "Primary", [(-13.6, 1.3), (-13.3, 1.75), (-12.5, 1.75)], 16)
    g.lathe(k, "Glow", [(-13.8, 0.55), (-13.55, 0.8)], 12)
    g.lathe(k, "Gold", [(-14.0, 0.2), (-13.75, 0.36)], 6)
    for i in range(10):
        a = 36 * i + 90
        e = g.out(a)
        side = (-e.z, 0, e.x)
        long = 4.3 if i % 2 == 0 else 3.5
        g.blade(m, "Gold", [g.at(a, 2.5, -13.0), g.at(a, 3.3, -13.15), g.at(a, long, -13.45)], [(0.5, 0.26), (0.34, 0.24), (0.06, 0.12)], side)
        g.bolt(g.at(a + 18, 2.65, -13.25), (0, -1, 0), 0.2)


def slim(g, share):
    """Draws what is built so far closer around the bore."""
    for _, part, _, _ in g.b.nodes:
        for mesh in part.mesh.values():
            for v in mesh.verts:
                v.co.x *= share
                v.co.z *= share


def build():
    g = Gun("GodLauncher", PAINTS, MESHES)
    mouth(g)
    barrel(g)
    slim(g, 0.84)
    sun(g)
    drum(g)
    g.bearings(3.1)
    return g.b
